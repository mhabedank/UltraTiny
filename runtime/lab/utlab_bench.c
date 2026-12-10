/*
 * Benchmark runner of the core lab (specs/011 contracts/lab-serial.md, research R9-R11).
 * Prints one JSON line per benchmark through env->out. Timing through env->micros; host and
 * board run the same code, so the checksums (CRC32 of the outputs) must agree.
 */
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "mathx.h"
#include "utiny.h"
#include "utlab.h"

#define MAX_REPS 64

static ut_model model_view; /* one copy for profile and split (RAM is tight on the ESP8266) */
#define FLASH_LO 0x120000u /* first byte after the classifier area (layout.h) */
#define FLASH_HI 0x300000u /* file system start: mapped 0x40500000 = flash offset 0x300000 (eagle.flash.4m.ultratiny.ld) */

typedef struct {
    uint32_t us[MAX_REPS];
    int n;
} samples;

static int cmp_u32(const void *a, const void *b) {
    uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b;
    return x < y ? -1 : x > y;
}

static void sort_u32(uint32_t *v, int n) { /* insertion sort: tiny n, no qsort on the board */
    for (int i = 1; i < n; i++)
        for (int j = i; j > 0 && cmp_u32(&v[j - 1], &v[j]) > 0; j--) {
            uint32_t t = v[j];
            v[j] = v[j - 1];
            v[j - 1] = t;
        }
}

static void emit(const utlab_env *e, const char *name, samples *s, size_t arena, int has_crc,
                 uint32_t crc, const char *extra) {
    char line[256];
    uint32_t worst = 0;
    for (int i = 0; i < s->n; i++) worst = s->us[i] > worst ? s->us[i] : worst;
    sort_u32(s->us, s->n);
    double med = s->n % 2 ? s->us[s->n / 2] : 0.5 * ((double)s->us[s->n / 2 - 1] + s->us[s->n / 2]);
    int k = snprintf(line, sizeof line,
                     "{\"bench\":\"%s\",\"us_median\":%.1f,\"us_worst\":%lu,\"reps\":%d,\"arena\":%lu",
                     name, med, (unsigned long)worst, s->n, (unsigned long)arena);
    if (has_crc) k += snprintf(line + k, sizeof line - (size_t)k, ",\"checksum\":\"%08lx\"", (unsigned long)crc);
    if (extra) k += snprintf(line + k, sizeof line - (size_t)k, ",%s", extra);
    snprintf(line + k, sizeof line - (size_t)k, "}");
    e->out(line);
}

static void error(const utlab_env *e, const char *bench, const char *msg) {
    char line[160];
    snprintf(line, sizeof line, "{\"error\":\"%s\",\"bench\":\"%s\"}", msg, bench);
    e->out(line);
}

static int reps(const utlab_env *e) { return e->reps < 5 ? 5 : (e->reps > MAX_REPS ? MAX_REPS : e->reps); }

static uint32_t crc_f(const float *v, int n) { return ut_crc32(v, (size_t)n * 4); }

/* Fixed test activation: deterministic, covers both signs. */
static void test_vec(float *x, int n) {
    for (int i = 0; i < n; i++) x[i] = (float)((i * 37) % 23 - 11) / 7.0f;
}

/* ------------------------------------------------------------------ profile (story 1) */

int utlab_bench_profile(const utlab_env *e, const void *model, uint32_t size) {
#define m model_view
    static ut_ctx c;
    if (ut_model_open(&m, model, size) != UT_OK) {
        error(e, "profile", "no UTNY model in the model area");
        return 0;
    }
    if (ut_arena_size(&m) > e->arena_size || ut_ctx_init(&c, &m, e->arena, e->arena_size) != UT_OK) {
        error(e, "profile", "arena too small");
        return 0;
    }
    const int pos_list[3] = {2, 52, m.ctx_len};
    int printed = 0, R = reps(e);
    for (int pi = 0; pi < 3; pi++) {
        int pos = pos_list[pi];
        samples st[UT_PROF_N], tot;
        memset(st, 0, sizeof st);
        tot.n = 0;
        for (int r = 0; r < R; r++) {
            c.clock_us = NULL;
            ut_ctx_reset(&c); /* context holds <bos> */
            while (c.pos < pos - 1) {
                ut_feed(&c, m.n_special + (c.pos % 26));
                if (e->yield) e->yield();
            }
            c.clock_us = e->micros;
            ut_prof_reset(&c);
            uint32_t t0 = e->micros();
            ut_feed(&c, m.n_special + 4);
            uint32_t t1 = e->micros();
            for (int s = 0; s < UT_PROF_N; s++) st[s].us[st[s].n++] = c.prof_us[s];
            tot.us[tot.n++] = t1 - t0;
            if (e->yield) e->yield();
        }
        char name[48];
        for (int s = 0; s < UT_PROF_N; s++) {
            snprintf(name, sizeof name, "stage/%s@%d", ut_prof_name(s), pos);
            emit(e, name, &st[s], 0, 0, 0, NULL);
            printed++;
        }
        snprintf(name, sizeof name, "total@%d", pos);
        emit(e, name, &tot, ut_arena_size(&m), 0, 0, NULL);
        printed++;
    }
    c.clock_us = NULL;
    return printed;
#undef m
}

/* ------------------------------------------------------------------ split (story 1, R10) */

int utlab_bench_split(const utlab_env *e, const void *model, uint32_t size) {
#define m model_view
    if (ut_model_open(&m, model, size) != UT_OK) {
        error(e, "split", "no UTNY model in the model area");
        return 0;
    }
    const ut_qmat *w = &m.layers[0].wq;
    int rows = w->rows, cols = w->cols, R = reps(e), printed = 0;
    size_t wbytes = (size_t)rows * cols, need = wbytes + 4 * (size_t)rows + 4 * 4 * (size_t)cols + 64;
    if (need > e->arena_size) {
        error(e, "split", "arena too small");
        return 0;
    }
    uint8_t *p = (uint8_t *)e->arena;
    int8_t *wr = (int8_t *)p;
    float *sr = (float *)(p + wbytes);
    float *x = sr + rows, *y = x + cols, *tmp = y + cols;
    int8_t *xq = (int8_t *)(tmp + cols);
    int32_t *acc = (int32_t *)tmp; /* rows ≤ cols for wq */
    ut_copy_words(wr, w->w, wbytes);
    ut_copy_words(sr, w->scale, 4 * (size_t)rows);
    test_vec(x, cols);
    float xs = ut_quantize(x, cols, xq);
    samples s;
    uint32_t crc;
    char nm[48];
    const int8_t *src[2] = {w->w, wr};
    const float *ssrc[2] = {w->scale, sr};
    const char *where[2] = {"flash", "ram"};
    for (int k = 0; k < 2; k++) {
        s.n = 0;
        for (int r = 0; r < R; r++) {
            uint32_t t0 = e->micros();
            ut_matvec(src[k], ssrc[k], rows, cols, xq, xs, y);
            s.us[s.n++] = e->micros() - t0;
        }
        crc = crc_f(y, rows);
        snprintf(nm, sizeof nm, "split/matvec%d_%s", rows, where[k]);
        emit(e, nm, &s, k ? need : 0, 1, crc, NULL);
        printed++;
    }
    s.n = 0;
    for (int r = 0; r < R; r++) {
        uint32_t t0 = e->micros();
        utlab_mv_noscale(w->w, rows, cols, xq, acc);
        s.us[s.n++] = e->micros() - t0;
    }
    snprintf(nm, sizeof nm, "split/matvec%d_noscale", rows);
    emit(e, nm, &s, 0, 1, ut_crc32(acc, 4 * (size_t)rows), NULL);
    printed++;
    s.n = 0;
    for (int r = 0; r < R; r++) {
        uint32_t t0 = e->micros();
        xs = ut_quantize(x, cols, xq);
        s.us[s.n++] = e->micros() - t0;
    }
    emit(e, "split/quantize", &s, 0, 1, ut_crc32(xq, (size_t)cols), NULL);
    printed++;
    s.n = 0;
    for (int r = 0; r < R; r++) {
        uint32_t t0 = e->micros();
        ut_rmsnorm(x, m.layers[0].attn_norm, cols, m.norm_eps, y);
        s.us[s.n++] = e->micros() - t0;
    }
    emit(e, "split/rmsnorm", &s, 0, 1, crc_f(y, cols), NULL);
    printed++;
    s.n = 0;
    int n = m.ctx_len < cols ? m.ctx_len : cols;
    for (int r = 0; r < R; r++) {
        test_vec(y, n);
        uint32_t t0 = e->micros();
        ut_softmax(y, n);
        s.us[s.n++] = e->micros() - t0;
    }
    snprintf(nm, sizeof nm, "split/softmax%d", n);
    emit(e, nm, &s, 0, 1, crc_f(y, n), NULL);
    printed++;
    return printed;
#undef m
}

/* ------------------------------------------------------------------ kernels (story 3, R11) */

static float sig_f(float x) {
    if (x >= 0.0f) return 1.0f / (1.0f + ut_expf(-x));
    float t = ut_expf(x);
    return t / (1.0f + t);
}

static float tanh_f(float x) {
    float t = ut_expf(-2.0f * fabsf(x));
    float v = (1.0f - t) / (1.0f + t);
    return x < 0.0f ? -v : v;
}

int utlab_bench_kernels(const utlab_env *e, const utlab_image *im) {
    if (!im->test_off) {
        error(e, "kernels", "image has no matvec test section");
        return 0;
    }
    const uint8_t *b = im->base + im->test_off;
    uint32_t n_mats = ut_ld32(b);
    const float *xf = (const float *)(im->base + ut_ld32(b + 4));
    int R = reps(e), printed = 0;
    uint8_t *p = (uint8_t *)e->arena;
    float *x = (float *)p;
    int8_t *xq = (int8_t *)(p + 512);
    float *y = (float *)(p + 1024);          /* up to 512 rows */
    int16_t *tab = (int16_t *)(p + 1024 + 2048); /* cols/2 · 16 · 2 B = 2 KB at 128 columns */
    if (e->arena_size < 1024 + 2048 + 2048) {
        error(e, "kernels", "arena too small");
        return 0;
    }
    for (uint32_t mi = 0; mi < n_mats; mi++) {
        const uint8_t *h = b + 8 + 32 * mi;
        int rows = (int)ut_ld32(h), cols = (int)ut_ld32(h + 4);
        const int8_t *q8 = (const int8_t *)(im->base + ut_ld32(h + 8));
        const float *s8 = (const float *)(im->base + ut_ld32(h + 12));
        const uint32_t *b2 = (const uint32_t *)(im->base + ut_ld32(h + 16));
        const float *s2 = (const float *)(im->base + ut_ld32(h + 20));
        const uint32_t *tp = (const uint32_t *)(im->base + ut_ld32(h + 24));
        const float *st = (const float *)(im->base + ut_ld32(h + 28));
        if (rows > 512 || cols > 128) {
            error(e, "kernels", "test matrix too large");
            continue;
        }
        for (int i = 0; i < cols; i++) x[i] = xf[i];
        float xs = ut_quantize(x, cols, xq);
        char nm[48];
        for (int kind = 0; kind < 4; kind++) {
            static const char *names[4] = {"int8", "bit2", "tern", "lut"};
            samples s;
            s.n = 0;
            for (int r = 0; r < R; r++) {
                uint32_t t0 = e->micros();
                if (kind == 0) ut_matvec(q8, s8, rows, cols, xq, xs, y);
                else if (kind == 1) utlab_mv_bit2(b2, s2, rows, cols, xq, xs, y);
                else if (kind == 2) utlab_mv_tern(tp, st, rows, cols, xq, xs, y);
                else utlab_mv_lut(b2, s2, rows, cols, xq, xs, tab, y);
                s.us[s.n++] = e->micros() - t0;
                if (e->yield) e->yield();
            }
            snprintf(nm, sizeof nm, "matvec/%s/%dx%d", names[kind], rows, cols);
            size_t arena = 4 * (size_t)rows + (size_t)cols + (kind == 3 ? (size_t)cols / 2 * 16 * 2 : 0);
            emit(e, nm, &s, arena, 1, crc_f(y, rows), NULL);
            printed++;
        }
    }
    /* sigmoid / tanh: table against software float over the same 256 inputs */
    const float *tabs[2] = {im->t[UTLB_T_SIG].scale, im->t[UTLB_T_TANH].scale};
    for (int fn = 0; fn < 2; fn++) {
        float *tv = y, *fv = y + 256;
        samples s1, s2;
        s1.n = s2.n = 0;
        for (int r = 0; r < R; r++) {
            uint32_t t0 = e->micros();
            for (int i = 0; i < 256; i++) tv[i] = utlab_lut(tabs[fn], -8.0f + ((float)i + 0.5f) / 16.0f);
            uint32_t t1 = e->micros();
            for (int i = 0; i < 256; i++) {
                float v = -8.0f + ((float)i + 0.5f) / 16.0f;
                fv[i] = fn == 0 ? sig_f(v) : tanh_f(v);
            }
            uint32_t t2 = e->micros();
            s1.us[s1.n++] = t1 - t0;
            s2.us[s2.n++] = t2 - t1;
        }
        float md = 0.0f;
        for (int i = 0; i < 256; i++) {
            float dd = fabsf(tv[i] - fv[i]);
            md = dd > md ? dd : md;
        }
        char extra[48];
        snprintf(extra, sizeof extra, "\"maxdiff\":%.6f,\"n\":256", (double)md);
        emit(e, fn == 0 ? "table/sigmoid" : "table/tanh", &s1, 0, 1, crc_f(tv, 256), extra);
        emit(e, fn == 0 ? "float/sigmoid" : "float/tanh", &s2, 0, 1, crc_f(fv, 256), "\"n\":256");
        printed += 2;
    }
    return printed;
}

/* ------------------------------------------------------------------ candidate steps */

int utlab_bench_cores(const utlab_env *e, const utlab_image *im) {
    static utlab_ctx c;
    size_t need = utlab_arena_size(im);
    if (utlab_ctx_init(&c, im, e->arena, e->arena_size) != UTLAB_OK) {
        error(e, "cores", "arena too small");
        return 0;
    }
    static const char core_name[4] = {'?', 'G', 'S', 'R'};
    int R = reps(e), printed = 0;
    const int at[2] = {1, 50};
    for (int k = 0; k < 2; k++) {
        samples s;
        s.n = 0;
        uint32_t crc = 0;
        for (int r = 0; r < R; r++) {
            utlab_reset(&c);
            for (int i = 1; i < at[k]; i++) {
                utlab_feed(&c, 6 + (i * 7) % (im->vocab - 6));
                if (e->yield) e->yield();
            }
            uint32_t t0 = e->micros();
            const float *lg = utlab_feed(&c, 6 + (at[k] * 7) % (im->vocab - 6));
            s.us[s.n++] = e->micros() - t0;
            crc = crc_f(lg, im->vocab);
            if (e->yield) e->yield();
        }
        char nm[48], extra[64];
        snprintf(nm, sizeof nm, "core/%c/%lu@%d", core_name[im->core], (unsigned long)im->params, at[k]);
        snprintf(extra, sizeof extra, "\"params\":%lu,\"pos\":%d", (unsigned long)im->params, at[k]);
        emit(e, nm, &s, need, 1, crc, extra);
        printed++;
    }
    return printed;
}

/* ------------------------------------------------------------------ flash reads (story 4) */

int utlab_flash_range_ok(uint32_t lo, uint32_t hi) { return lo >= FLASH_LO && hi <= FLASH_HI && lo < hi; }

int utlab_bench_flash(const utlab_env *e) {
    if (!e->flash_read) {
        error(e, "flash/rand32x8", "no flash on this platform");
        return 0;
    }
    if (!utlab_flash_range_ok(FLASH_LO, FLASH_HI)) {
        error(e, "flash/rand32x8", "range overlaps a used area");
        return 0;
    }
    uint32_t rows = (FLASH_HI - FLASH_LO) / 32, xs = 2463534242u;
    uint32_t *buf = (uint32_t *)e->arena;
    samples s;
    s.n = 0;
    int R = reps(e) < 50 ? 50 : MAX_REPS;
    uint32_t sum = 0;
    for (int r = 0; r < R; r++) {
        uint32_t t0 = e->micros();
        for (int k = 0; k < 8; k++) {
            xs ^= xs << 13;
            xs ^= xs >> 17;
            xs ^= xs << 5;
            uint32_t addr = FLASH_LO + (xs % rows) * 32;
            if (e->flash_read(addr, buf, 32) != 0) {
                error(e, "flash/rand32x8", "flash read failed");
                return 0;
            }
            sum += buf[0];
        }
        s.us[s.n++] = e->micros() - t0;
        if (e->yield) e->yield();
    }
    (void)sum;
    emit(e, "flash/rand32x8", &s, 32, 0, 0, "\"reads\":8,\"bytes\":32");
    return 1;
}
