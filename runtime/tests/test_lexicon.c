/* Host tests for the question lexicon (specs/009-fragen-verstehen, tasks T012/T023).
 *
 *   test_lexicon IMAGE.utki LEXCASES.tsv
 *
 * Expected values come from the Python reference (questions/lexicon.py case_row): the marked
 * line, the mentions and the resolution of every mention for every view must be identical. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "utiny_knowledge.h"
#include "utiny_lexicon.h"

#define AREA 0x10000u
static uint8_t area[AREA];

static int mem_read(void *u, uint32_t off, void *buf, uint32_t n) {
    (void)u;
    if (((off | n) & 3u) != 0 || ((uintptr_t)buf & 3u) != 0) __builtin_trap();
    if (off > AREA || n > AREA - off) return -1;
    memcpy(buf, area + off, n);
    return 0;
}

static void hex(const char *s, int n, char *dst) {
    static const char H[] = "0123456789abcdef";
    for (int i = 0; i < n; i++) {
        dst[2 * i] = H[(unsigned char)s[i] >> 4];
        dst[2 * i + 1] = H[(unsigned char)s[i] & 15];
    }
    dst[2 * n] = 0;
}

static int split(char *line, char **f, int max) {
    int n = 0;
    f[n++] = line;
    for (char *p = line; *p && n < max; p++)
        if (*p == '\t') {
            *p = 0;
            f[n++] = p + 1;
        }
    return n;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "usage: test_lexicon IMAGE.utki LEXCASES.tsv\n");
        return 2;
    }
    FILE *fi = fopen(argv[1], "rb");
    if (!fi) return 2;
    size_t sz = fread(area, 1, AREA, fi);
    fclose(fi);
    (void)sz;
    static ut_kb kb;
    static ut_lex lx;
    if (ut_kb_open(&kb, mem_read, NULL, AREA) != UT_KB_OK || !ut_lex_open(&lx, &kb)) {
        fprintf(stderr, "image or lexicon not OK\n");
        return 1;
    }
    FILE *fc = fopen(argv[2], "r");
    if (!fc) return 2;
    static char line[65536], got[65536], tmp[1024];
    int cases = 0, bad = 0;
    if (!fgets(line, sizeof line, fc)) return 2; /* header */
    while (fgets(line, sizeof line, fc)) {
        line[strcspn(line, "\r\n")] = 0;
        char *f[4];
        if (split(line, f, 4) != 4) continue;
        cases++;
        ut_lex_result r;
        if (ut_lex_mark(&lx, f[0], strlen(f[0]), &r) < 0) {
            fprintf(stderr, "read error: %s\n", f[0]);
            bad++;
            continue;
        }
        hex(r.out, r.out_len, tmp);
        int ok = strcmp(tmp, f[1]) == 0;
        got[0] = 0;
        for (int i = 0; i < r.n; i++) {
            const ut_lex_mention *m = &r.m[i];
            char *g = got + strlen(got);
            g += sprintf(g, "%s%d:%d:%d:%d:", i ? ";" : "", m->start, m->len, m->marker, m->rank);
            for (int c = 0; c < m->n_cand; c++)
                g += sprintf(g, "%s%d.%d.%d.%d", c ? "+" : "", m->cand[c].kind, m->cand[c].cls,
                             m->cand[c].target, m->cand[c].rel);
        }
        if (strcmp(got, f[2]) != 0) ok = 0;
        char *g = got;
        *g = 0;
        for (int i = 0; i < r.n; i++) {
            if (i) *g++ = ';';
            for (uint32_t vi = 0; vi < kb.n_views; vi++) {
                ut_kb_view v;
                char key[128];
                if (vi) *g++ = ',';
                if (!ut_kb_view_at(&kb, vi, &v)) continue;
                int k = ut_lex_resolve(&lx, &v, &r, r.m[i].marker, key, sizeof key);
                if (k == -1)
                    *g++ = '!';
                else if (k > 0) {
                    hex(key, k, g);
                    g += 2 * k;
                }
            }
        }
        *g = 0;
        if (strcmp(got, f[3]) != 0) ok = 0;
        if (!ok) {
            if (bad < 10) {
                hex(r.out, r.out_len, tmp);
                fprintf(stderr, "differs: %s\n  marked %s / want %s\n  got %s\n  want %s | %s\n",
                        f[0], tmp, f[1], got, f[2], f[3]);
            }
            bad++;
        }
    }
    fclose(fc);
    printf("lexicon: %d cases, %d different\n", cases, bad);
    return bad ? 1 : 0;
}
