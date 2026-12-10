/*
 * UTLB lab image and one step of the recurrent lab cores (specs/011 research R2, R5, R9).
 * Mirrors training/src/ultratiny/lab/intsim.py IntStepper operation by operation; all float math
 * in float32 with sequential sums (build flags: no FMA contraction, no fast-math).
 */
#include <math.h>
#include <string.h>

#include "mathx.h"
#include "utiny.h"
#include "utlab.h"

static uint32_t rd32(const uint8_t *p) { return ut_ld32(p); }
static float rdf(const uint8_t *p) {
    uint32_t w = ut_ld32(p);
    float f;
    memcpy(&f, &w, 4);
    return f;
}

int utlab_layer_tensors(int core) { return core == UTLB_CORE_R ? 16 : 7; }

utlab_status utlab_open(utlab_image *im, const void *base, uint32_t size) {
    memset(im, 0, sizeof *im);
    const uint8_t *b = (const uint8_t *)base;
    if (size < UTLB_HEADER) return UTLAB_ERR_MAGIC;
    uint32_t magic = rd32(b);
    if (memcmp(&magic, UTLB_MAGIC, 4) != 0) return UTLAB_ERR_MAGIC;
    uint32_t w1 = rd32(b + 4);
    if ((w1 & 0xFFFFu) != UTLB_VERSION) return UTLAB_ERR_VERSION;
    im->core = (int)((w1 >> 16) & 0xFF);
    uint32_t w2 = rd32(b + 8), w3 = rd32(b + 12), w4 = rd32(b + 16);
    im->vocab = (int)(w2 & 0xFFFF);
    im->d = (int)(w2 >> 16);
    im->n_layers = (int)(w3 & 0xFFFF);
    im->d_ff = (int)(w3 >> 16);
    im->head = (int)(w4 & 0xFFFF);
    im->rank = (int)(w4 >> 16);
    im->params = rd32(b + 20);
    im->arena_need = rd32(b + 24);
    uint32_t t_off = rd32(b + 28), n_t = rd32(b + 32);
    im->test_off = rd32(b + 36);
    uint32_t total = rd32(b + 40), crc = rd32(b + 44);
    im->eps = rdf(b + 48);
    if (total > size || total < UTLB_HEADER) return UTLAB_ERR_SHAPE;
    /* CRC over the body with 32-bit loads only (flash) */
    uint32_t st = 0xFFFFFFFFu;
    for (uint32_t o = UTLB_HEADER; o < total; o += 4) {
        uint32_t w = rd32(b + o);
        st = ut_crc32_update(st, &w, 4);
    }
    if ((st ^ 0xFFFFFFFFu) != crc) return UTLAB_ERR_CRC;
    if (n_t > UTLB_MAX_T || t_off + 16 * n_t > total) return UTLAB_ERR_SHAPE;
    im->base = b;
    im->size = total;
    im->n_t = (int)n_t;
    for (uint32_t i = 0; i < n_t; i++) {
        const uint8_t *e = b + t_off + 16 * i;
        uint32_t oq = rd32(e), os = rd32(e + 4), rc = rd32(e + 8), kind = rd32(e + 12);
        utlab_t *t = &im->t[i];
        t->rows = (int)(rc & 0xFFFF);
        t->cols = (int)(rc >> 16);
        t->kind = (int)kind;
        t->q = kind == UTLB_KIND_Q8 ? (const int8_t *)(b + oq) : NULL;
        t->scale = (const float *)(b + os);
        if ((oq & 3u) || (os & 3u) || (kind == UTLB_KIND_Q8 && (t->cols & 3))) return UTLAB_ERR_SHAPE;
    }
    int need = UTLB_T_LAYER0 + im->n_layers * utlab_layer_tensors(im->core) + 1;
    if (im->core < UTLB_CORE_G || im->core > UTLB_CORE_R || im->n_t < need) return UTLAB_ERR_SHAPE;
    return UTLAB_OK;
}

/* ------------------------------------------------------------------ arena */

static size_t a16(size_t n) { return (n + 15u) & ~(size_t)15u; }

static size_t lr_len(const utlab_image *im) {
    size_t hd = (size_t)(im->core == UTLB_CORE_S ? im->d / 4 : im->head);
    size_t n = 4 * hd;
    if ((size_t)im->rank > n) n = (size_t)im->rank;
    return n;
}

static size_t gate_len(const utlab_image *im) {
    return (size_t)im->d * (im->core == UTLB_CORE_S ? 4u : im->core == UTLB_CORE_R ? 5u : 1u);
}

static size_t state_len(const utlab_image *im) {
    size_t d = (size_t)im->d, L = (size_t)im->n_layers;
    if (im->core == UTLB_CORE_G) return L * d;
    if (im->core == UTLB_CORE_S) return 3 * L * d;
    return L * d * (size_t)im->head + 2 * L * d;
}

/* Must equal training/src/ultratiny/lab/costs.py lab_arena(). */
size_t utlab_arena_size(const utlab_image *im) {
    size_t d = (size_t)im->d, ff = (size_t)im->d_ff, V = (size_t)im->vocab;
    size_t n = a16(4 * state_len(im)) + 3 * a16(4 * d) + a16(4 * gate_len(im)) + a16(4 * ff) +
               a16(4 * V) + a16(d > ff ? d : ff) + a16(4 * lr_len(im));
    if (im->core == UTLB_CORE_R) n += a16(4 * 5 * d);
    return n;
}

static void *carve(uint8_t **p, size_t n) {
    void *r = *p;
    *p += a16(n);
    return r;
}

utlab_status utlab_ctx_init(utlab_ctx *c, const utlab_image *im, void *arena, size_t size) {
    memset(c, 0, sizeof *c);
    if (arena == NULL || ((uintptr_t)arena & 15u) || size < utlab_arena_size(im)) return UTLAB_ERR_ARENA;
    size_t d = (size_t)im->d, L = (size_t)im->n_layers, ff = (size_t)im->d_ff;
    uint8_t *p = (uint8_t *)arena;
    c->im = im;
    float *state = carve(&p, 4 * state_len(im));
    c->x = carve(&p, 4 * d);
    c->h = carve(&p, 4 * d);
    c->tmp = carve(&p, 4 * d);
    c->gate = carve(&p, 4 * gate_len(im));
    c->wide = carve(&p, 4 * ff);
    c->logits = carve(&p, 4 * (size_t)im->vocab);
    c->aq = carve(&p, d > ff ? d : ff);
    c->lr = carve(&p, 4 * lr_len(im));
    if (im->core == UTLB_CORE_R) c->mixed = carve(&p, 4 * 5 * d);
    c->st = state;
    if (im->core == UTLB_CORE_S) {
        c->c = state + L * d;
        c->n = state + 2 * L * d;
    }
    if (im->core == UTLB_CORE_R) {
        c->S = state;
        c->hprev = state + L * d * (size_t)im->head;
        c->h2prev = c->hprev + L * d;
    }
    utlab_reset(c);
    return UTLAB_OK;
}

void utlab_reset(utlab_ctx *c) { memset(c->st, 0, 4 * state_len(c->im)); }

/* ------------------------------------------------------------------ step */

float utlab_lut(const float *table, float x) {
    if (x > 9.0f) x = 9.0f;
    if (x < -9.0f) x = -9.0f;
    int i = (int)floorf(x * 16.0f + 0.5f) + 128;
    if (i < 0) i = 0;
    if (i > 255) i = 255;
    return rdf((const uint8_t *)(table + i));
}

static float vec(const utlab_t *t, int i) { return rdf((const uint8_t *)(t->scale + i)); }

static void qmv(utlab_ctx *c, const utlab_t *w, const float *x, float *y) {
    float xs = ut_quantize(x, w->cols, c->aq);
    ut_matvec(w->q, w->scale, w->rows, w->cols, c->aq, xs, y);
}

static void rmsnorm_t(const float *x, const utlab_t *g, int n, float eps, float *y) {
    ut_rmsnorm(x, g->scale, n, eps, y); /* g read with 32-bit loads inside ut_rmsnorm */
}

static void ffn(utlab_ctx *c, const utlab_t *norm, const utlab_t *w1, const utlab_t *w2, int sq) {
    int d = c->im->d, ff = c->im->d_ff;
    rmsnorm_t(c->x, norm, d, c->im->eps, c->h);
    qmv(c, w1, c->h, c->wide);
    for (int i = 0; i < ff; i++) {
        float a = c->wide[i] > 0.0f ? c->wide[i] : 0.0f;
        c->wide[i] = sq ? a * a : a;
    }
    qmv(c, w2, c->wide, c->tmp);
    for (int i = 0; i < d; i++) c->x[i] = c->x[i] + c->tmp[i];
}

static void block_g(utlab_ctx *c, int li, const utlab_t *t) {
    const utlab_image *im = c->im;
    int d = im->d;
    const float *sig = im->t[UTLB_T_SIG].scale;
    float *s = c->st + (size_t)li * d;
    rmsnorm_t(c->x, &t[0], d, im->eps, c->h);
    qmv(c, &t[1], c->h, c->gate); /* z pre-activation */
    qmv(c, &t[2], c->h, c->tmp);  /* candidate c */
    for (int i = 0; i < d; i++) {
        float z = utlab_lut(sig, c->gate[i]);
        float t1 = (1.0f - z) * s[i];
        float t2 = z * c->tmp[i];
        s[i] = t1 + t2;
    }
    qmv(c, &t[3], s, c->tmp);
    for (int i = 0; i < d; i++) c->x[i] = c->x[i] + c->tmp[i];
    ffn(c, &t[4], &t[5], &t[6], 0);
}

static void block_s(utlab_ctx *c, int li, const utlab_t *t) {
    const utlab_image *im = c->im;
    int d = im->d, H = 4, hd = d / 4;
    const float *sig = im->t[UTLB_T_SIG].scale, *th = im->t[UTLB_T_TANH].scale;
    float *s = c->st + (size_t)li * d, *cc = c->c + (size_t)li * d, *nn = c->n + (size_t)li * d;
    rmsnorm_t(c->x, &t[0], d, im->eps, c->h);
    qmv(c, &t[1], c->h, c->gate); /* pre, 4d: i, f, z, o */
    float ss = ut_quantize(s, d, c->aq);
    const utlab_t *R = &t[2];
    for (int hh = 0; hh < H; hh++) {
        int r0 = hh * 4 * hd;
        ut_matvec(R->q + (size_t)r0 * hd, R->scale + r0, 4 * hd, hd, c->aq + hh * hd, ss, c->lr);
        for (int j = 0; j < 4; j++)
            for (int e = 0; e < hd; e++) {
                int gi = j * d + hh * hd + e;
                c->gate[gi] = c->gate[gi] + c->lr[j * hd + e];
            }
    }
    for (int i = 0; i < d; i++) {
        float ig = utlab_lut(sig, c->gate[i]);
        float fg = utlab_lut(sig, c->gate[d + i]);
        float zg = utlab_lut(th, c->gate[2 * d + i]);
        float og = utlab_lut(sig, c->gate[3 * d + i]);
        float t1 = fg * cc[i], t2 = ig * zg;
        cc[i] = t1 + t2;
        nn[i] = fg * nn[i] + ig;
        float den = nn[i] > 1e-6f ? nn[i] : 1e-6f;
        s[i] = (og * cc[i]) / den;
    }
    qmv(c, &t[3], s, c->tmp);
    for (int i = 0; i < d; i++) c->x[i] = c->x[i] + c->tmp[i];
    ffn(c, &t[4], &t[5], &t[6], 0);
}

static void block_r(utlab_ctx *c, int li, const utlab_t *t) {
    const utlab_image *im = c->im;
    int d = im->d, hd = im->head, H = d / hd, rk = im->rank;
    const float *sig = im->t[UTLB_T_SIG].scale, *th = im->t[UTLB_T_TANH].scale;
    float *hprev = c->hprev + (size_t)li * d, *h2prev = c->h2prev + (size_t)li * d;
    float *Sl = c->S + (size_t)li * d * hd;
    /* t: 0 norm, 1 mix, 2 wr, 3 wk, 4 wv, 5 aw, 6 bw, 7 bias_w, 8 aa, 9 ba, 10 bias_a, 11 wo,
     *    12 cnorm, 13 cmix, 14 w1, 15 w2 */
    rmsnorm_t(c->x, &t[0], d, im->eps, c->h);
    for (int i = 0; i < d; i++) {
        float xx = hprev[i] - c->h[i];
        hprev[i] = c->h[i];
        for (int m = 0; m < 5; m++) c->mixed[m * d + i] = c->h[i] + xx * vec(&t[1], m * d + i);
    }
    float *r = c->gate, *k = c->gate + d, *v = c->gate + 2 * d, *w = c->gate + 3 * d,
          *a = c->gate + 4 * d;
    qmv(c, &t[2], c->mixed, r);
    qmv(c, &t[3], c->mixed + d, k);
    qmv(c, &t[4], c->mixed + 2 * d, v);
    qmv(c, &t[5], c->mixed + 3 * d, c->lr);
    for (int i = 0; i < rk; i++) c->lr[i] = utlab_lut(th, c->lr[i]);
    qmv(c, &t[6], c->lr, w);
    for (int i = 0; i < d; i++) w[i] = utlab_lut(sig, w[i] + vec(&t[7], i));
    qmv(c, &t[8], c->mixed + 4 * d, c->lr);
    qmv(c, &t[9], c->lr, a);
    for (int i = 0; i < d; i++) a[i] = utlab_lut(sig, a[i] + vec(&t[10], i));
    float *kk = c->lr, *sk = c->lr + hd, *akk = c->lr + 2 * hd; /* lr holds ≥ 4·head floats */
    for (int hh = 0; hh < H; hh++) {
        const float *kh = k + hh * hd, *vh = v + hh * hd, *rh = r + hh * hd;
        const float *wh = w + hh * hd, *ah = a + hh * hd;
        float *S = Sl + (size_t)hh * hd * hd;
        float ss = 0.0f;
        for (int j = 0; j < hd; j++) ss += kh[j] * kh[j];
        float inv = 1.0f / sqrtf(ss + 1e-6f);
        for (int j = 0; j < hd; j++) kk[j] = kh[j] * inv;
        for (int i = 0; i < hd; i++) {
            float acc = 0.0f;
            for (int j = 0; j < hd; j++) acc += S[i * hd + j] * kk[j];
            sk[i] = acc;
        }
        for (int j = 0; j < hd; j++) akk[j] = ah[j] * kk[j];
        for (int i = 0; i < hd; i++) {
            float acc = 0.0f;
            for (int j = 0; j < hd; j++) {
                float t1 = S[i * hd + j] * wh[j];
                float t2 = sk[i] * akk[j];
                float t3 = vh[i] * kh[j];
                S[i * hd + j] = (t1 - t2) + t3;
            }
            for (int j = 0; j < hd; j++) acc += S[i * hd + j] * rh[j];
            c->tmp[hh * hd + i] = acc;
        }
    }
    qmv(c, &t[11], c->tmp, c->h); /* h is free here */
    for (int i = 0; i < d; i++) c->x[i] = c->x[i] + c->h[i];
    rmsnorm_t(c->x, &t[12], d, im->eps, c->h);
    for (int i = 0; i < d; i++) {
        float xx2 = h2prev[i] - c->h[i];
        h2prev[i] = c->h[i];
        c->h[i] = c->h[i] + xx2 * vec(&t[13], i);
    }
    qmv(c, &t[14], c->h, c->wide);
    for (int i = 0; i < im->d_ff; i++) {
        float a2 = c->wide[i] > 0.0f ? c->wide[i] : 0.0f;
        c->wide[i] = a2 * a2;
    }
    qmv(c, &t[15], c->wide, c->tmp);
    for (int i = 0; i < d; i++) c->x[i] = c->x[i] + c->tmp[i];
}

const float *utlab_feed(utlab_ctx *c, int tok) {
    const utlab_image *im = c->im;
    const utlab_t *emb = &im->t[UTLB_T_EMB];
    int d = im->d;
    float es = vec(emb, tok);
    const uint8_t *row = (const uint8_t *)(emb->q + (size_t)tok * d);
    for (int i = 0; i < d; i += 4) {
        uint32_t wv = rd32(row + i);
        for (int k = 0; k < 4; k++) c->x[i + k] = (float)ut_i8_of(wv, k) * es;
    }
    int per = utlab_layer_tensors(im->core);
    for (int li = 0; li < im->n_layers; li++) {
        const utlab_t *t = &im->t[UTLB_T_LAYER0 + li * per];
        if (im->core == UTLB_CORE_G) block_g(c, li, t);
        else if (im->core == UTLB_CORE_S) block_s(c, li, t);
        else block_r(c, li, t);
    }
    const utlab_t *fin = &im->t[UTLB_T_LAYER0 + im->n_layers * per];
    rmsnorm_t(c->x, fin, d, im->eps, c->h);
    qmv(c, emb, c->h, c->logits);
    return c->logits;
}
