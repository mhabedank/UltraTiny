/*
 * UltraTiny question lexicon (specs/009-fragen-verstehen/contracts/lexicon.md).
 *
 * Finds object keys, names, synonyms and values in a typed line (exact, inflected, misspelled,
 * umlaut spellings) and replaces each mention by a slot marker; resolves a marker to a key for a
 * view. Reads the lexicon and language sections of a UTKI v2 image through the image callback.
 * Plain C11, no heap, no float. Parity twin: training/src/ultratiny/questions/lexicon.py.
 */
#ifndef UTINY_LEXICON_H
#define UTINY_LEXICON_H

#include <stddef.h>
#include <stdint.h>

#include "utiny_knowledge.h"

#ifdef __cplusplus
extern "C" {
#endif

#define UT_LEX_MENTIONS 4  /* mentions kept per line */
#define UT_LEX_CANDS 4     /* candidates per mention */
#define UT_LEX_HITS 32     /* entry hits per lookup */
#define UT_LEX_WORDS 48    /* normalised words per line */
#define UT_LEX_OUT 256     /* marked line bytes */
#define UT_LEX_TYPO_WORD 40
#define UT_LEX_FOLD 4
#define UT_LEX_FOLD_LEN 4
#define UT_LEX_SUFFIX 12
#define UT_LEX_SUFFIX_LEN 5
#define UT_LEX_MARK0 0x0E /* marker m is byte 0x0E + m in the marked line (≤ 0x1E, never a space) */

enum { UT_LEX_KEY = 0, UT_LEX_NAME = 1, UT_LEX_VALUE = 2 };

typedef struct {
    uint8_t kind, cls, rel; /* kind UT_LEX_*, class (key/name), relation (value) */
    uint16_t target;        /* object number, or value id */
} ut_lex_cand;

typedef struct {
    uint8_t start, len, marker, rank, n_cand; /* start/len in words; marker relative */
    ut_lex_cand cand[UT_LEX_CANDS];
} ut_lex_mention;

typedef struct {
    ut_lex_mention m[UT_LEX_MENTIONS];
    int n;
    char out[UT_LEX_OUT]; /* marked line: normalised words, markers as UT_LEX_MARK0 + m */
    int out_len;
} ut_lex_result;

typedef struct {
    ut_kb *kb;
    int ok;
    uint8_t n_classes, n_fold, n_suffix, n_numbers, n_infl;
    char fold_from[UT_LEX_FOLD][UT_LEX_FOLD_LEN], fold_to[UT_LEX_FOLD][UT_LEX_FOLD_LEN];
    uint8_t fold_from_len[UT_LEX_FOLD], fold_to_len[UT_LEX_FOLD];
    char suffix[UT_LEX_SUFFIX][UT_LEX_SUFFIX_LEN];
    uint8_t suffix_len[UT_LEX_SUFFIX];
    uint16_t n_stop, off_stop, off_numbers, off_infl, n_vocab, off_vocab;
} ut_lex;

/* 1 if the image is OK, version 2 and has a lexicon (then lx is ready), else 0. */
int ut_lex_open(ut_lex *lx, ut_kb *kb);
/* Marks a typed line (UTF-8 bytes). Returns the number of mentions, or -1 on a read error. */
int ut_lex_mark(ut_lex *lx, const char *line, size_t n, ut_lex_result *r);
/* Key for view v from the first mention with relative marker `marker`: key length (> 0),
 * 0 = no such mention, -1 = ambiguous (two fitting candidates), -2 = read error. */
int ut_lex_resolve(ut_lex *lx, const ut_kb_view *v, const ut_lex_result *r, int marker, char *key,
                   int cap);
/* Number of candidates of mention m that fit view v (contracts/lexicon.md §4). */
int ut_lex_mention_fits(ut_lex *lx, const ut_kb_view *v, const ut_lex_mention *m);
/* Normalisation of contracts/lexicon.md §1 (exposed for tests and the console). */
int ut_lex_norm(const ut_lex *lx, const char *src, size_t n, char *dst, int cap);

#ifdef __cplusplus
}
#endif

#endif /* UTINY_LEXICON_H */
