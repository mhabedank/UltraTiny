/*
 * Sub-bit matvec kernels of the core lab (specs/011 research R11). Every kernel computes
 * y[r] = ((float)acc_r * w_scale[r]) * x_scale like ut_matvec, so equal integer sums give
 * bit-identical outputs (checked through the checksums of utlab_bench.c).
 *
 * 2-bit:   16 weights per u32, 2 bits each, code c → level {-2, -1, +1, +2}[c].
 * ternary: per 32 columns two u32 bit planes (plus, minus); add / subtract only.
 * LUT:     2-bit weights in pairs → a 16-entry int16 table of partial sums per activation pair,
 *          built once per input vector (cols / 2 · 16 entries), one table read per pair.
 */
#include <stdint.h>

#include "mathx.h"
#include "utlab.h"

static const int8_t LV[4] = {-2, -1, 1, 2};

void utlab_mv_bit2(const uint32_t *w, const float *ws, int rows, int cols, const int8_t *xq,
                   float xs, float *y) {
    int words = cols / 16;
    for (int r = 0; r < rows; r++) {
        const uint32_t *row = w + (size_t)r * words;
        int32_t acc = 0;
        for (int g = 0; g < words; g++) {
            uint32_t v = ut_ld32(row + g);
            const int8_t *x = xq + g * 16;
            for (int k = 0; k < 16; k++) acc += LV[(v >> (2 * k)) & 3u] * x[k];
        }
        y[r] = ((float)acc * ws[r]) * xs;
    }
}

void utlab_mv_tern(const uint32_t *w, const float *ws, int rows, int cols, const int8_t *xq,
                   float xs, float *y) {
    int groups = cols / 32;
    for (int r = 0; r < rows; r++) {
        const uint32_t *row = w + (size_t)r * groups * 2;
        int32_t acc = 0;
        for (int g = 0; g < groups; g++) {
            uint32_t p = ut_ld32(row + 2 * g), m = ut_ld32(row + 2 * g + 1);
            const int8_t *x = xq + g * 32;
            while (p) {
                acc += x[__builtin_ctz(p)];
                p &= p - 1;
            }
            while (m) {
                acc -= x[__builtin_ctz(m)];
                m &= m - 1;
            }
        }
        y[r] = ((float)acc * ws[r]) * xs;
    }
}

void utlab_mv_lut(const uint32_t *w, const float *ws, int rows, int cols, const int8_t *xq,
                  float xs, int16_t *tab, float *y) {
    int pairs = cols / 2, words = cols / 16;
    for (int j = 0; j < pairs; j++) {
        int16_t a = xq[2 * j], b = xq[2 * j + 1];
        for (int code = 0; code < 16; code++)
            tab[j * 16 + code] = (int16_t)(LV[code & 3] * a + LV[code >> 2] * b);
    }
    for (int r = 0; r < rows; r++) {
        const uint32_t *row = w + (size_t)r * words;
        int32_t acc = 0;
        for (int g = 0; g < words; g++) {
            uint32_t v = ut_ld32(row + g);
            const int16_t *t = tab + g * 8 * 16;
            for (int k = 0; k < 8; k++) acc += t[k * 16 + ((v >> (4 * k)) & 15u)];
        }
        y[r] = ((float)acc * ws[r]) * xs;
    }
}

void utlab_mv_noscale(const int8_t *w, int rows, int cols, const int8_t *xq, int32_t *acc) {
    for (int r = 0; r < rows; r++) acc[r] = ut_dot_i8(w + (size_t)r * cols, xq, cols);
}
