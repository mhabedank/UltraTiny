/*
 * UltraTiny question classifier, design B (specs/009-fragen-verstehen/contracts/classifier-format.md).
 * Hashed word, word-pair and character-trigram features of the lexicon's marked line, an int8
 * embedding table (mean) and an int8 output layer; integer math only, no heap, no float.
 * Parity twin: training/src/ultratiny/questions/classifier.py.
 */
#ifndef UTINY_CLASSIFIER_H
#define UTINY_CLASSIFIER_H

#include <stddef.h>
#include <stdint.h>

#include "utiny_knowledge.h"

#ifdef __cplusplus
extern "C" {
#endif

#define UT_QC_HEADER 64
#define UT_QC_MAX_DIM 64
#define UT_QC_MAX_CLASSES 64

typedef enum { UT_QC_OK = 0, UT_QC_MISSING, UT_QC_CORRUPT, UT_QC_WRONG_TOPIC } ut_qc_status;

typedef struct {
    ut_kb_read_fn read;
    void *user;
    ut_qc_status status;
    char topic[16];
    uint32_t codes_crc, n_bytes;
    uint16_t n_buckets, dim, n_classes;
    int32_t threshold;
    uint32_t off_bias, off_w, off_e;
    char letters[UT_QC_MAX_CLASSES]; /* class -> view letter, 0 = text */
    uint32_t buf[16];
} ut_qc;

/* Validates the file in an area of `area_size` bytes; kb (may be NULL) gives the image whose topic
 * and codes CRC must match (else UT_QC_WRONG_TOPIC). */
ut_qc_status ut_qc_open(ut_qc *qc, ut_kb_read_fn read, void *user, uint32_t area_size,
                        const ut_kb *kb);
const char *ut_qc_status_str(ut_qc_status s);
/* Class of a marked line (ut_lex_result.out): returns the class index (-1 on a read error) and
 * sets *letter (0 = text) and *margin (top1 - top2). */
int ut_qc_classify(ut_qc *qc, const char *marked, int n, char *letter, int32_t *margin);

#ifdef __cplusplus
}
#endif

#endif /* UTINY_CLASSIFIER_H */
