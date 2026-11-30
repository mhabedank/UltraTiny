/* Question lexicon (specs/009-fragen-verstehen/contracts/lexicon.md, research R4–R6).
 * Mirrors training/src/ultratiny/questions/lexicon.py byte for byte. No heap, no float. */
#include <string.h>

#include "utiny_lexicon.h"

#define NONE16 0xFFFFu
#define K_REVERSE 1
#define CAP 160     /* normalised token / window buffer (typed lines are <= 70 characters) */
#define FORM_CAP 80 /* entry forms are <= 79 bytes (the compiler skips longer ones) */

static const char STRIP_TRAIL[] = "?.!,;:\"'";
static const char STRIP_LEAD[] = "\"'";

static uint32_t le16(const uint8_t *p) { return (uint32_t)p[0] | ((uint32_t)p[1] << 8); }

static int cmp_bytes(const char *a, size_t na, const char *b, size_t nb) {
    size_t n = na < nb ? na : nb;
    int c = memcmp(a, b, n);
    if (c != 0) return c;
    return na < nb ? -1 : (na > nb ? 1 : 0);
}

static int is_space(unsigned char c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\v' || c == '\f';
}

static int is_digits(const char *s, size_t n) {
    if (n == 0) return 0;
    for (size_t i = 0; i < n; i++)
        if (s[i] < '0' || s[i] > '9') return 0;
    return 1;
}

static int rd8(ut_lex *lx, uint32_t off, uint32_t *v) {
    uint8_t b;
    if (ut_kb_read(lx->kb, off, &b, 1) != 0) return -1;
    *v = b;
    return 0;
}

static int rd16(ut_lex *lx, uint32_t off, uint32_t *v) {
    uint8_t b[2];
    if (ut_kb_read(lx->kb, off, b, 2) != 0) return -1;
    *v = le16(b);
    return 0;
}

/* ---- entries ---------------------------------------------------------------------------- */

typedef struct {
    uint16_t form, target;
    uint8_t len, kind, cls, rel, words;
} entry_t;

static void parse_entry(const uint8_t b[8], entry_t *e) {
    e->form = (uint16_t)le16(b);
    e->len = b[2];
    e->kind = b[3] & 3u;
    e->cls = (b[3] >> 2) & 7u;
    e->target = (uint16_t)le16(b + 4);
    e->rel = b[6];
    e->words = b[7];
}

static int read_entry(ut_lex *lx, uint32_t i, entry_t *e) {
    uint8_t b[8];
    if (ut_kb_read(lx->kb, lx->kb->off_lexicon + 8u * i, b, 8) != 0) return -1;
    parse_entry(b, e);
    return 0;
}

static int entry_form(ut_lex *lx, uint32_t i, char *dst, entry_t *e) {
    if (read_entry(lx, i, e) != 0) return -1;
    return ut_kb_str(lx->kb, e->form, dst, FORM_CAP);
}

static uint32_t lower_bound(ut_lex *lx, const char *t, size_t tn, int *err) {
    uint32_t lo = 0, hi = lx->kb->n_lexicon;
    char f[FORM_CAP];
    entry_t e;
    while (lo < hi) {
        uint32_t mid = (lo + hi) / 2;
        int n = entry_form(lx, mid, f, &e);
        if (n < 0) {
            *err = 1;
            return 0;
        }
        if (cmp_bytes(f, (size_t)n, t, tn) < 0)
            lo = mid + 1;
        else
            hi = mid;
    }
    return lo;
}

typedef struct {
    uint16_t h[UT_LEX_HITS];
    uint8_t rank[UT_LEX_HITS];
    int n;
    int rank_now; /* rank given to hits added next */
} hits_t;

static void add_hit(hits_t *hs, uint32_t i) {
    for (int k = 0; k < hs->n; k++)
        if (hs->h[k] == i) return;
    if (hs->n < UT_LEX_HITS) {
        hs->rank[hs->n] = (uint8_t)hs->rank_now;
        hs->h[hs->n++] = (uint16_t)i;
    }
}

/* Entries whose form equals t (in index order, at most UT_LEX_HITS in total). */
static int exact(ut_lex *lx, const char *t, size_t tn, hits_t *hs) {
    int err = 0;
    uint32_t i = lower_bound(lx, t, tn, &err);
    char f[FORM_CAP];
    entry_t e;
    int added = 0;
    while (!err && i < lx->kb->n_lexicon && added < UT_LEX_HITS) {
        int n = entry_form(lx, i, f, &e);
        if (n < 0) return -1;
        if ((size_t)n != tn || memcmp(f, t, tn) != 0) break;
        add_hit(hs, i);
        added++;
        i++;
    }
    return err ? -1 : 0;
}

/* ---- language data ---------------------------------------------------------------------- */

static int lang_find(ut_lex *lx, uint32_t off, uint32_t count, uint32_t stride, const char *w,
                     size_t wn, uint32_t *second) {
    uint32_t lo = 0, hi = count;
    char s[FORM_CAP];
    while (lo < hi) {
        uint32_t mid = (lo + hi) / 2, so;
        if (rd16(lx, off + stride * mid, &so) != 0) return 0;
        int n = ut_kb_str(lx->kb, so, s, sizeof s);
        if (n < 0) return 0;
        int c = cmp_bytes(s, (size_t)n, w, wn);
        if (c == 0) {
            if (second && rd16(lx, off + stride * mid + 2, second) != 0) return 0;
            return 1;
        }
        if (c < 0)
            lo = mid + 1;
        else
            hi = mid;
    }
    return 0;
}

static int is_stop(ut_lex *lx, const char *w, size_t n) {
    return lang_find(lx, lx->off_stop, lx->n_stop, 2, w, n, NULL);
}

static int is_suffix(const ut_lex *lx, const char *s, size_t n) {
    for (int i = 0; i < lx->n_suffix; i++)
        if (lx->suffix_len[i] == n && memcmp(lx->suffix[i], s, n) == 0) return 1;
    return 0;
}

static int read_small(ut_lex *lx, uint32_t so, char *dst, uint8_t *len, int cap) {
    char s[FORM_CAP];
    int n = ut_kb_str(lx->kb, so, s, sizeof s);
    if (n < 0 || n > cap) return -1;
    memcpy(dst, s, (size_t)n);
    *len = (uint8_t)n;
    return 0;
}

int ut_lex_open(ut_lex *lx, ut_kb *kb) {
    memset(lx, 0, sizeof *lx);
    lx->kb = kb;
    if (kb == NULL || kb->status != UT_KB_OK || kb->version != 2 || kb->off_lexicon == NONE16)
        return 0;
    uint32_t o = kb->off_lang, v, a, b;
    if (rd8(lx, o++, &v) != 0 || v > UT_LEX_FOLD) return 0;
    lx->n_fold = (uint8_t)v;
    for (uint32_t i = 0; i < lx->n_fold; i++, o += 4) {
        if (rd16(lx, o, &a) != 0 || rd16(lx, o + 2, &b) != 0) return 0;
        if (read_small(lx, a, lx->fold_from[i], &lx->fold_from_len[i], UT_LEX_FOLD_LEN) != 0 ||
            read_small(lx, b, lx->fold_to[i], &lx->fold_to_len[i], UT_LEX_FOLD_LEN) != 0)
            return 0;
    }
    if (rd8(lx, o++, &v) != 0 || v > UT_LEX_SUFFIX) return 0;
    lx->n_suffix = (uint8_t)v;
    for (uint32_t i = 0; i < lx->n_suffix; i++, o += 2) {
        if (rd16(lx, o, &a) != 0) return 0;
        if (read_small(lx, a, lx->suffix[i], &lx->suffix_len[i], UT_LEX_SUFFIX_LEN) != 0) return 0;
    }
    if (rd16(lx, o, &v) != 0) return 0;
    lx->n_stop = (uint16_t)v;
    lx->off_stop = (uint16_t)(o + 2);
    o += 2 + 2 * v;
    if (rd8(lx, o++, &v) != 0) return 0;
    lx->n_numbers = (uint8_t)v;
    lx->off_numbers = (uint16_t)o;
    o += 4 * v;
    if (rd8(lx, o++, &v) != 0) return 0;
    lx->n_infl = (uint8_t)v;
    lx->off_infl = (uint16_t)o;
    o += 4 * v;
    if (rd16(lx, o, &v) != 0) return 0;
    lx->n_vocab = (uint16_t)v;
    lx->off_vocab = (uint16_t)(o + 2);
    lx->n_classes = (uint8_t)kb->n_classes;
    lx->ok = 1;
    return 1;
}

/* Number word, also with an ending ("dritten" -> "dritt" -> 3); as lexicon.py number(). */
static int number(ut_lex *lx, const char *w, size_t n, uint32_t *v) {
    if (lang_find(lx, lx->off_numbers, lx->n_numbers, 4, w, n, v)) return 1;
    for (int s = 0; s < lx->n_suffix; s++) {
        size_t sl = lx->suffix_len[s];
        if (n >= sl + 3 && memcmp(w + n - sl, lx->suffix[s], sl) == 0 &&
            lang_find(lx, lx->off_numbers, lx->n_numbers, 4, w, n - sl, v))
            return 1;
    }
    return 0;
}

/* ---- normalisation (contracts/lexicon.md §1) -------------------------------------------- */

int ut_lex_norm(const ut_lex *lx, const char *src, size_t n, char *dst, int cap) {
    char a[CAP], b[CAP];
    size_t la = 0;
    for (size_t i = 0; i < n; i++) {
        unsigned char c = (unsigned char)src[i];
        if (la + 2 > sizeof a) return -1;
        if (c >= 'A' && c <= 'Z') {
            a[la++] = (char)(c + 32);
        } else if (c == 0xC3 && i + 1 < n &&
                   ((unsigned char)src[i + 1] == 0x84 || (unsigned char)src[i + 1] == 0x96 ||
                    (unsigned char)src[i + 1] == 0x9C)) {
            a[la++] = (char)0xC3;
            a[la++] = (char)((unsigned char)src[i + 1] + 0x20);
            i++;
        } else {
            a[la++] = (char)c;
        }
    }
    for (int f = 0; f < lx->n_fold; f++) {
        size_t lb = 0, fl = lx->fold_from_len[f], tl = lx->fold_to_len[f];
        for (size_t j = 0; j < la;) {
            if (fl && j + fl <= la && memcmp(a + j, lx->fold_from[f], fl) == 0) {
                if (lb + tl > sizeof b) return -1;
                memcpy(b + lb, lx->fold_to[f], tl);
                lb += tl;
                j += fl;
            } else {
                if (lb + 1 > sizeof b) return -1;
                b[lb++] = a[j++];
            }
        }
        memcpy(a, b, lb);
        la = lb;
    }
    int o = 0, space = 0;
    for (size_t j = 0; j < la; j++) {
        unsigned char c = (unsigned char)a[j];
        int keep = (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c >= 0x80 ||
                   (c == ',' && j > 0 && j + 1 < la && a[j - 1] >= '0' && a[j - 1] <= '9' &&
                    a[j + 1] >= '0' && a[j + 1] <= '9'); /* decimal comma stays */
        if (!keep) {
            space = o > 0;
            continue;
        }
        if (space) {
            if (o + 1 >= cap) return -1;
            dst[o++] = ' ';
            space = 0;
        }
        if (o + 1 >= cap) return -1;
        dst[o++] = (char)c;
    }
    dst[o] = 0;
    return o;
}

/* ---- lookups ---------------------------------------------------------------------------- */

/* Window w[0..n): exact hits (rank 0), then inflected on the last word (rank 1, starting at
 * `last`), unique in the order found. Returns 0, or -1 on a read error. */
static int window(ut_lex *lx, const char *w, size_t n, size_t last, hits_t *hs) {
    hs->n = 0;
    hs->rank_now = 0;
    if (exact(lx, w, n, hs) != 0) return -1;
    hs->rank_now = 1;
    char t[CAP];
    size_t al = n - last;
    for (int s = 0; s < lx->n_suffix; s++) {
        size_t sl = lx->suffix_len[s];
        if (al >= sl + 3 && memcmp(w + n - sl, lx->suffix[s], sl) == 0)
            if (exact(lx, w, n - sl, hs) != 0) return -1;
    }
    uint32_t so;
    if (lx->n_infl && lang_find(lx, lx->off_infl, lx->n_infl, 4, w + last, al, &so)) {
        char e[FORM_CAP];
        int el = ut_kb_str(lx->kb, so, e, sizeof e);
        if (el < 0 || last + (size_t)el > sizeof t) return -1;
        memcpy(t, w, last);
        memcpy(t + last, e, (size_t)el);
        if (exact(lx, t, last + (size_t)el, hs) != 0) return -1;
    }
    if (al >= 3) {
        int err = 0;
        uint32_t i = lower_bound(lx, w, n, &err);
        char f[FORM_CAP];
        entry_t e;
        while (!err && i < lx->kb->n_lexicon) {
            int fl = entry_form(lx, i, f, &e);
            if (fl < 0) return -1;
            if ((size_t)fl < n || memcmp(f, w, n) != 0) break;
            if (is_suffix(lx, f + n, (size_t)fl - n)) add_hit(hs, i);
            i++;
        }
        if (err) return -1;
    }
    return 0;
}

static int typo_limit(size_t n) {
    return (n < 4 || n > UT_LEX_TYPO_WORD) ? 0 : (n <= 7 ? 1 : 2);
}

static int min3(int a, int b, int c) {
    int m = a < b ? a : b;
    return m < c ? m : c;
}

#define OSA_MAX 48 /* words are <= UT_LEX_TYPO_WORD (40) bytes, forms within +-2 of them */

/* Optimal string alignment distance, banded; limit + 1 when larger (as lexicon.py osa). Rows are
 * bytes to keep the stack small on the board. */
static int osa(const char *a, int la, const char *b, int lb, int limit) {
    int big = limit + 1;
    if (la - lb > limit || lb - la > limit) return big;
    if (la >= OSA_MAX || lb >= OSA_MAX) return big;
    uint8_t p2[OSA_MAX], p1[OSA_MAX], cur[OSA_MAX];
    for (int j = 0; j <= lb; j++) p1[j] = (uint8_t)j;
    for (int i = 1; i <= la; i++) {
        for (int j = 0; j <= lb; j++) cur[j] = (uint8_t)big;
        cur[0] = (uint8_t)i;
        int lo = i - limit > 1 ? i - limit : 1, hi = i + limit < lb ? i + limit : lb;
        for (int j = lo; j <= hi; j++) {
            int cost = a[i - 1] == b[j - 1] ? 0 : 1;
            int v = min3(p1[j] + 1, cur[j - 1] + 1, p1[j - 1] + cost);
            if (i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1] && p2[j - 2] + 1 < v)
                v = p2[j - 2] + 1;
            cur[j] = (uint8_t)(v < big ? v : big);
        }
        memcpy(p2, p1, (size_t)(lb + 1));
        memcpy(p1, cur, (size_t)(lb + 1));
    }
    return p1[lb] < big ? p1[lb] : big;
}

/* Distance of w, or of w without its ending when within the limit of that shorter length. */
static int min_dist(const char *w, int wl, int wsl, const char *f, int fl, int k) {
    int d = osa(w, wl, f, fl, k);
    if (wsl >= 0) {
        int k2 = typo_limit((size_t)wsl);
        int d2 = osa(w, wsl, f, fl, k2);
        if (d2 <= k2 && d2 < d) d = d2;
    }
    return d;
}

/* One-word entries within the typo limit of w (or of w without its longest suffix, if ≥ 4 bytes
 * remain), rank 2 + edits. Nothing when w is a known question word or closer to one than to any
 * entry (lexicon.py _typo). Returns 0, or -1 on a read error. */
static int typo(ut_lex *lx, const char *w, int wl, hits_t *hs) {
    hs->n = 0;
    int k = typo_limit((size_t)wl);
    if (!k || (lx->n_vocab && lang_find(lx, lx->off_vocab, lx->n_vocab, 2, w, (size_t)wl, NULL)))
        return 0;
    int wsl = -1;
    for (int s = 0; s < lx->n_suffix; s++) {
        int sl = lx->suffix_len[s];
        if (wl >= sl + 4 && memcmp(w + wl - sl, lx->suffix[s], (size_t)sl) == 0) {
            wsl = wl - sl;
            break;
        }
    }
    int best = k + 1;
    uint8_t chunk[128];
    char f[FORM_CAP];
    uint32_t n = lx->kb->n_lexicon;
    for (uint32_t i0 = 0; i0 < n; i0 += 16) {
        uint32_t cnt = n - i0 < 16 ? n - i0 : 16;
        if (ut_kb_read(lx->kb, lx->kb->off_lexicon + 8u * i0, chunk, 8u * cnt) != 0) return -1;
        for (uint32_t j = 0; j < cnt; j++) {
            entry_t e;
            parse_entry(chunk + 8 * j, &e);
            if (e.words != 1) continue;
            int el = e.len;
            int near = (el - wl <= k && wl - el <= k) ||
                       (wsl >= 0 && el - wsl <= k && wsl - el <= k);
            if (!near) continue;
            int fl = ut_kb_str(lx->kb, e.form, f, sizeof f);
            if (fl < 0) return -1;
            int d = min_dist(w, wl, wsl, f, fl, k);
            if (d < best) {
                best = d;
                hs->n = 0;
                hs->h[hs->n++] = (uint16_t)(i0 + j);
            } else if (d == best && d <= k && hs->n < UT_LEX_HITS) {
                hs->h[hs->n++] = (uint16_t)(i0 + j);
            }
        }
    }
    if (best > k) {
        hs->n = 0;
        return 0;
    }
    for (uint32_t i = 0; i < lx->n_vocab; i++) {
        uint32_t so;
        if (rd16(lx, lx->off_vocab + 2u * i, &so) != 0) return -1;
        int fl = ut_kb_str(lx->kb, so, f, sizeof f);
        if (fl < 0) return -1;
        if (min_dist(w, wl, wsl, f, fl, k) < best) { /* a tie goes to the name */
            hs->n = 0;
            return 0;
        }
    }
    for (int i = 0; i < hs->n; i++) hs->rank[i] = (uint8_t)(2 + best);
    return 0;
}

/* ---- marking ---------------------------------------------------------------------------- */

typedef struct {
    uint16_t off;
    uint8_t len, tok;
} word_t;

typedef struct {
    uint8_t rank, kord;
    int16_t idx; /* entry index, -1 for a key */
    ut_lex_cand c;
} item_t;

/* The UT_LEX_CANDS best distinct candidates in (rank, kind order, entry) order: the same result
 * as sorting every candidate, dropping repeats and taking the first four (lexicon.py mark). */
typedef struct {
    item_t it[UT_LEX_CANDS];
    int n;
} top_t;

static int kord(int kind) { return kind == UT_LEX_NAME ? 0 : (kind == UT_LEX_KEY ? 1 : 2); }

static int item_before(const item_t *a, const item_t *b) {
    if (a->rank != b->rank) return a->rank < b->rank;
    if (a->kord != b->kord) return a->kord < b->kord;
    return a->idx < b->idx;
}

static int same_cand(const ut_lex_cand *a, const ut_lex_cand *b) {
    return a->kind == b->kind && a->target == b->target && a->rel == b->rel;
}

static void top_sort(top_t *t) {
    for (int a = 1; a < t->n; a++) {
        item_t x = t->it[a];
        int b = a - 1;
        while (b >= 0 && item_before(&x, &t->it[b])) {
            t->it[b + 1] = t->it[b];
            b--;
        }
        t->it[b + 1] = x;
    }
}

static void top_add(top_t *t, const item_t *x) {
    for (int i = 0; i < t->n; i++)
        if (same_cand(&t->it[i].c, &x->c)) {
            if (item_before(x, &t->it[i])) {
                t->it[i] = *x;
                top_sort(t);
            }
            return;
        }
    if (t->n < UT_LEX_CANDS) {
        t->it[t->n++] = *x;
    } else if (item_before(x, &t->it[t->n - 1])) {
        t->it[t->n - 1] = *x;
    } else {
        return;
    }
    top_sort(t);
}

/* Adds the hits of hs to the top list; 0 or -1 on a read error. */
static int top_hits(ut_lex *lx, const hits_t *hs, top_t *t) {
    entry_t e;
    for (int i = 0; i < hs->n; i++) {
        if (read_entry(lx, hs->h[i], &e) != 0) return -1;
        item_t x;
        x.rank = hs->rank[i];
        x.kord = (uint8_t)kord(e.kind);
        x.idx = (int16_t)hs->h[i];
        x.c.kind = e.kind;
        x.c.cls = e.cls;
        x.c.target = e.target;
        x.c.rel = e.rel;
        top_add(t, &x);
    }
    return 0;
}

int ut_lex_mark(ut_lex *lx, const char *line, size_t n, ut_lex_result *r) {
    memset(r, 0, sizeof *r);
    if (!lx->ok) return -1;
    uint16_t rs[UT_LEX_WORDS], rl[UT_LEX_WORDS]; /* stripped raw tokens */
    int nt = 0;
    char wb[224];
    char buf[CAP]; /* normalised token, then window text */
    size_t wbl = 0;
    word_t W[UT_LEX_WORDS];
    int nw = 0;
    size_t i = 0;
    while (i < n && nt < UT_LEX_WORDS) {
        while (i < n && is_space((unsigned char)line[i])) i++;
        if (i >= n) break;
        size_t s = i;
        while (i < n && !is_space((unsigned char)line[i])) i++;
        size_t e = i;
        while (e > s && line[e - 1] && strchr(STRIP_TRAIL, line[e - 1])) e--;
        while (s < e && line[s] && strchr(STRIP_LEAD, line[s])) s++;
        rs[nt] = (uint16_t)s;
        rl[nt] = (uint16_t)(e - s);
        char *t = buf;
        int tl = ut_lex_norm(lx, line + s, e - s, t, sizeof buf);
        for (int a = 0; a < tl;) {
            int b = a;
            while (b < tl && t[b] != ' ') b++;
            if (nw < UT_LEX_WORDS) {
                uint32_t num;
                char digits[8];
                const char *src = t + a;
                size_t len = (size_t)(b - a);
                if (lx->n_numbers && number(lx, t + a, len, &num)) {
                    int dl = 0;
                    char rev[8];
                    do {
                        rev[dl++] = (char)('0' + num % 10);
                        num /= 10;
                    } while (num && dl < 7);
                    for (int k = 0; k < dl; k++) digits[k] = rev[dl - 1 - k];
                    src = digits;
                    len = (size_t)dl;
                }
                if (wbl + len <= sizeof wb && len <= 255) {
                    memcpy(wb + wbl, src, len);
                    W[nw].off = (uint16_t)wbl;
                    W[nw].len = (uint8_t)len;
                    W[nw].tok = (uint8_t)nt;
                    nw++;
                    wbl += len;
                }
            }
            a = b + 1;
        }
        nt++;
    }

    int pos = 0;
    while (pos < nw) {
        const char *w = wb + W[pos].off;
        int wl = W[pos].len, ti = W[pos].tok;
        if (r->n >= UT_LEX_MENTIONS) goto plain;
        /* groups: key (rank 0), window hits, or typo hits; the longest span wins, equal spans
         * merge (lexicon.py mark) */
        int key_ok = 0, key_sb = 0, key_sw = 0;
        item_t key_item;
        int first_sub = pos == 0 || W[pos - 1].tok != ti;
        if (first_sub && rl[ti] && !is_digits(line + rs[ti], rl[ti])) {
            uint32_t obj;
            if (ut_kb_find_object(lx->kb, line + rs[ti], rl[ti], &obj)) {
                int tl = ut_lex_norm(lx, line + rs[ti], rl[ti], buf, sizeof buf);
                int weak = tl >= 0 && is_stop(lx, buf, (size_t)tl);
                if (!(weak && ti == 0)) {
                    key_sw = 1;
                    key_sb = W[pos].len;
                    while (pos + key_sw < nw && W[pos + key_sw].tok == ti) {
                        key_sb += 1 + W[pos + key_sw].len;
                        key_sw++;
                    }
                    key_item.rank = 0;
                    key_item.kord = (uint8_t)kord(UT_LEX_KEY);
                    key_item.idx = -1;
                    key_item.c.kind = UT_LEX_KEY;
                    key_item.c.cls = (uint8_t)ut_kb_obj_class(lx->kb, obj);
                    key_item.c.target = (uint16_t)obj;
                    key_item.c.rel = 0xFF;
                    key_ok = 1;
                }
            }
        }
        hits_t hs;
        hs.n = 0;
        int hs_sb = 0, hs_sw = 0;
        if (!is_stop(lx, w, (size_t)wl) && !is_digits(w, (size_t)wl)) {
            int maxm = nw - pos < 4 ? nw - pos : 4;
            for (int m = maxm; m >= 1; m--) {
                size_t wn = 0, last = 0;
                int fit = 1;
                for (int k = 0; k < m; k++) {
                    size_t l = W[pos + k].len;
                    if (wn + l + 1 > sizeof buf) {
                        fit = 0;
                        break;
                    }
                    if (k) buf[wn++] = ' ';
                    last = wn;
                    memcpy(buf + wn, wb + W[pos + k].off, l);
                    wn += l;
                }
                if (!fit) continue;
                if (window(lx, buf, wn, last, &hs) != 0) return -1;
                if (hs.n) {
                    hs_sb = (int)wn;
                    hs_sw = m;
                    break;
                }
            }
            if (!hs.n && !key_ok) {
                if (typo(lx, w, wl, &hs) != 0) return -1;
                if (hs.n) {
                    hs_sb = wl;
                    hs_sw = 1;
                }
            }
        }
        if (!key_ok && !hs.n) goto plain;
        {
            int span_b = key_ok ? key_sb : hs_sb, span_w = key_ok ? key_sw : hs_sw;
            if (hs.n && hs_sb > span_b) {
                span_b = hs_sb;
                span_w = hs_sw;
            }
            top_t top;
            top.n = 0;
            if (key_ok && key_sb == span_b) top_add(&top, &key_item);
            if (hs.n && hs_sb == span_b && top_hits(lx, &hs, &top) != 0) return -1;
            ut_lex_mention *mm = &r->m[r->n++];
            mm->n_cand = (uint8_t)top.n;
            for (int a = 0; a < top.n; a++) mm->cand[a] = top.it[a].c;
            const ut_lex_cand *c0 = &mm->cand[0];
            mm->start = (uint8_t)pos;
            mm->len = (uint8_t)span_w;
            mm->rank = top.it[0].rank;
            mm->marker = (uint8_t)(c0->kind == UT_LEX_VALUE
                                       ? 2 * lx->n_classes
                                       : 2 * c0->cls + (c0->kind == UT_LEX_KEY ? 1 : 0));
            if (r->out_len + 2 > UT_LEX_OUT) return r->n;
            if (r->out_len) r->out[r->out_len++] = ' ';
            r->out[r->out_len++] = (char)(UT_LEX_MARK0 + mm->marker);
            pos += span_w;
            continue;
        }
    plain:
        if (r->out_len + wl + 1 > UT_LEX_OUT) return r->n;
        if (r->out_len) r->out[r->out_len++] = ' ';
        memcpy(r->out + r->out_len, w, (size_t)wl);
        r->out_len += wl;
        pos++;
    }
    return r->n;
}

/* ---- resolution (contracts/lexicon.md §4) ----------------------------------------------- */

static int fits(ut_lex *lx, const ut_kb_view *v, const ut_lex_cand *c) {
    if (v->kind == K_REVERSE) {
        if (c->kind == UT_LEX_VALUE) return c->rel == v->rel;
        uint8_t type, target;
        if (ut_kb_rel_type(lx->kb, v->rel, &type, &target) != 0) return 0;
        return type == 4 && c->cls == target;
    }
    return c->kind != UT_LEX_VALUE && ((v->mask >> c->cls) & 1u);
}

int ut_lex_resolve(ut_lex *lx, const ut_kb_view *v, const ut_lex_result *r, int marker, char *key,
                   int cap) {
    const ut_lex_cand *pick = NULL, *first = NULL;
    for (int i = 0; i < r->n && !pick; i++) {
        const ut_lex_mention *m = &r->m[i];
        if (m->marker != marker || m->n_cand == 0) continue;
        if (!first) first = &m->cand[0];
        int nf = 0;
        for (int c = 0; c < m->n_cand; c++)
            if (fits(lx, v, &m->cand[c])) {
                if (!pick) pick = &m->cand[c];
                nf++;
            }
        if (nf > 1) return -1;
    }
    if (!first) return 0;
    if (!pick) pick = first;
    int n = pick->kind == UT_LEX_VALUE ? ut_kb_value_key(lx->kb, pick->rel, pick->target, key, cap)
                                       : ut_kb_obj_key(lx->kb, pick->target, key, cap);
    return n > 0 ? n : -2;
}

int ut_lex_mention_fits(ut_lex *lx, const ut_kb_view *v, const ut_lex_mention *m) {
    int nf = 0;
    for (int c = 0; c < m->n_cand; c++) nf += fits(lx, v, &m->cand[c]);
    return nf;
}
