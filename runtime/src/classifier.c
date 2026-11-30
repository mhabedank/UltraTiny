/* Question classifier, design B (specs/009 contracts/classifier-format.md). Mirrors
 * training/src/ultratiny/questions/classifier.py. Integer math only (constitution II). */
#include <string.h>

#include "utiny.h"
#include "utiny_classifier.h"

#define FNV_OFFSET 2166136261u
#define FNV_PRIME 16777619u
#define MARK_LO 0x0E
#define MARK_HI 0x1F
#define WORD_MAX 48

static uint32_t le16(const uint8_t *p) { return (uint32_t)p[0] | ((uint32_t)p[1] << 8); }
static uint32_t le32(const uint8_t *p) {
    return le16(p) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static int read_at(ut_qc *qc, uint32_t off, void *dst, uint32_t n) {
    uint8_t *d = (uint8_t *)dst;
    while (n > 0) {
        uint32_t base = off & ~3u, skip = off - base, len = sizeof qc->buf;
        if (base >= qc->n_bytes) return -1;
        if (base + len > qc->n_bytes) len = (qc->n_bytes - base + 3u) & ~3u;
        if (qc->read(qc->user, base, qc->buf, len) != 0) return -1;
        uint32_t take = len - skip;
        if (take > n) take = n;
        memcpy(d, (const uint8_t *)qc->buf + skip, take);
        d += take;
        off += take;
        n -= take;
    }
    return 0;
}

ut_qc_status ut_qc_open(ut_qc *qc, ut_kb_read_fn read, void *user, uint32_t area_size,
                        const ut_kb *kb) {
    memset(qc, 0, sizeof *qc);
    qc->read = read;
    qc->user = user;
    qc->status = UT_QC_MISSING;
    qc->n_bytes = UT_QC_HEADER;
    uint8_t h[UT_QC_HEADER];
    if (read == NULL || area_size < UT_QC_HEADER || read_at(qc, 0, h, UT_QC_HEADER) != 0)
        return qc->status;
    if (memcmp(h, "UTQC", 4) != 0) return qc->status;
    qc->status = UT_QC_CORRUPT;
    if (le16(h + 4) != 1 || le16(h + 6) != UT_QC_HEADER || ut_crc32(h, 60) != le32(h + 60))
        return qc->status;
    uint32_t nb = le16(h + 28), dim = le16(h + 30), nc = le16(h + 32), psize = le32(h + 48);
    if (nb == 0 || (nb & (nb - 1)) || nb > 4096 || dim == 0 || dim > UT_QC_MAX_DIM || dim % 4 ||
        nc < 2 || nc > UT_QC_MAX_CLASSES || UT_QC_HEADER + psize > area_size)
        return qc->status;
    uint32_t pc = (nc + 3u) & ~3u, pw = (nc * dim + 3u) & ~3u;
    if (pc + 4u * nc + pw + nb * dim != psize) return qc->status;
    qc->n_bytes = UT_QC_HEADER + psize;
    uint32_t crc = 0xFFFFFFFFu;
    for (uint32_t off = UT_QC_HEADER; off < qc->n_bytes; off += sizeof qc->buf) {
        uint32_t len = qc->n_bytes - off < sizeof qc->buf ? qc->n_bytes - off : sizeof qc->buf;
        if (qc->read(qc->user, off, qc->buf, (len + 3u) & ~3u) != 0) return qc->status;
        crc = ut_crc32_update(crc, qc->buf, len);
    }
    if ((crc ^ 0xFFFFFFFFu) != le32(h + 52)) return qc->status;
    if (read_at(qc, UT_QC_HEADER, qc->letters, nc) != 0) return qc->status;
    memcpy(qc->topic, h + 8, 15);
    qc->topic[15] = 0;
    qc->codes_crc = le32(h + 24);
    qc->n_buckets = (uint16_t)nb;
    qc->dim = (uint16_t)dim;
    qc->n_classes = (uint16_t)nc;
    qc->threshold = (int32_t)le32(h + 44);
    qc->off_bias = UT_QC_HEADER + pc;
    qc->off_w = qc->off_bias + 4u * nc;
    qc->off_e = qc->off_w + pw;
    qc->status = UT_QC_OK;
    if (kb && (kb->status != UT_KB_OK || strcmp(kb->topic, qc->topic) != 0 ||
               kb->codes_crc != qc->codes_crc))
        qc->status = UT_QC_WRONG_TOPIC;
    return qc->status;
}

const char *ut_qc_status_str(ut_qc_status s) {
    switch (s) {
    case UT_QC_OK: return "OK";
    case UT_QC_MISSING: return "fehlt";
    case UT_QC_CORRUPT: return "defekt (Version/CRC)";
    case UT_QC_WRONG_TOPIC: return "passt nicht zum Wissen";
    }
    return "?";
}

static uint32_t fnv(uint32_t h, const char *s, size_t n) {
    for (size_t i = 0; i < n; i++) h = (h ^ (uint8_t)s[i]) * FNV_PRIME;
    return h;
}

typedef struct {
    ut_qc *qc;
    int32_t acc[UT_QC_MAX_DIM];
    int n, err;
} feat_t;

static void add_feature(feat_t *f, uint32_t h) {
    int8_t row[UT_QC_MAX_DIM];
    uint32_t b = h & (uint32_t)(f->qc->n_buckets - 1);
    if (read_at(f->qc, f->qc->off_e + b * f->qc->dim, row, f->qc->dim) != 0) {
        f->err = 1;
        return;
    }
    for (int d = 0; d < f->qc->dim; d++) f->acc[d] += row[d];
    f->n++;
}

static int32_t round_div(int32_t a, int32_t n) { /* (2a + sign(a) n) / (2n), C truncation */
    int32_t q = 2 * a + (a >= 0 ? n : -n);
    return q / (2 * n);
}

int ut_qc_classify(ut_qc *qc, const char *marked, int n, char *letter, int32_t *margin) {
    *letter = 0;
    *margin = 0;
    if (qc->status != UT_QC_OK) return -1;
    feat_t f;
    memset(&f, 0, sizeof f);
    f.qc = qc;
    char prev[WORD_MAX], w[WORD_MAX];
    int pl = -1;
    for (int i = 0; i < n;) {
        while (i < n && marked[i] == ' ') i++;
        if (i >= n) break;
        int wl = 0;
        while (i < n && marked[i] != ' ') {
            char c = marked[i++];
            if (wl < WORD_MAX) w[wl++] = (c >= '0' && c <= '9') ? '#' : c;
        }
        uint32_t h = fnv(FNV_OFFSET, "W", 1);
        add_feature(&f, fnv(h, w, (size_t)wl));
        if (pl >= 0) {
            h = fnv(fnv(FNV_OFFSET, "B", 1), prev, (size_t)pl);
            h = fnv(h, " ", 1);
            add_feature(&f, fnv(h, w, (size_t)wl));
        }
        int is_marker = wl == 1 && (uint8_t)w[0] >= MARK_LO && (uint8_t)w[0] < MARK_HI;
        if (!is_marker) {
            char p[WORD_MAX + 2];
            p[0] = '^';
            memcpy(p + 1, w, (size_t)wl);
            p[wl + 1] = '$';
            for (int k = 0; k + 3 <= wl + 2; k++)
                add_feature(&f, fnv(fnv(FNV_OFFSET, "C", 1), p + k, 3));
        }
        memcpy(prev, w, (size_t)wl);
        pl = wl;
    }
    if (f.err) return -1;
    int text = 0;
    for (int c = 0; c < qc->n_classes; c++)
        if (qc->letters[c] == 0) {
            text = c;
            break;
        }
    if (f.n == 0) return text;
    int16_t hq[UT_QC_MAX_DIM];
    for (int d = 0; d < qc->dim; d++) {
        int32_t v = round_div(f.acc[d] * 64, f.n);
        hq[d] = (int16_t)(v > 32767 ? 32767 : (v < -32768 ? -32768 : v));
    }
    int best = -1, second = -1;
    int32_t lb = 0, ls = 0;
    for (int c = 0; c < qc->n_classes; c++) {
        int8_t row[UT_QC_MAX_DIM];
        uint8_t bb[4];
        if (read_at(qc, qc->off_w + (uint32_t)c * qc->dim, row, qc->dim) != 0 ||
            read_at(qc, qc->off_bias + 4u * (uint32_t)c, bb, 4) != 0)
            return -1;
        int32_t z = (int32_t)le32(bb);
        for (int d = 0; d < qc->dim; d++) z += (int32_t)row[d] * hq[d];
        if (best < 0 || z > lb) {
            second = best;
            ls = lb;
            best = c;
            lb = z;
        } else if (second < 0 || z > ls) {
            second = c;
            ls = z;
        }
    }
    *letter = qc->letters[best];
    *margin = second >= 0 ? lb - ls : 0;
    return best;
}
