/*
 * Core lab (specs/011-kern-labor): measuring kernels and candidate core steps. Lab only, not a
 * product path: the product runtime (runtime/src) is unchanged and only linked for its math
 * helpers (mathx.h) and the profile of today's model.
 *
 * - UTLB lab image (contracts/lab-image.md): read in place, 32-bit aligned loads only.
 * - One step of G (minGRU), S (sLSTM, sigmoid gates) or R (RWKV-7 style, head 8), operation by
 *   operation as training/src/ultratiny/lab/intsim.py IntStepper (bit-exact, CTest lab_cores).
 * - Benchmarks print JSON lines (contracts/lab-serial.md) through a platform callback.
 */
#ifndef UTLAB_H
#define UTLAB_H

#include <stddef.h>
#include <stdint.h>

#define UTLB_MAGIC "UTLB"
#define UTLB_VERSION 1
#define UTLB_HEADER 64
#define UTLB_CORE_G 1
#define UTLB_CORE_S 2
#define UTLB_CORE_R 3
#define UTLB_KIND_Q8 0  /* int8 rows (cols % 4 == 0) + f32 scale per row */
#define UTLB_KIND_F32 1 /* f32 vector (rows = 1) */
#define UTLB_MAX_T 96 /* R at 600K needs 3 + 4 · 16 + 1 = 68 */

typedef enum { UTLAB_OK = 0, UTLAB_ERR_MAGIC, UTLAB_ERR_VERSION, UTLAB_ERR_CRC, UTLAB_ERR_SHAPE,
               UTLAB_ERR_ARENA } utlab_status;

typedef struct {
    const int8_t *q;     /* kind Q8: rows × cols int8 */
    const float *scale;  /* kind Q8: per-row scale; kind F32: the vector */
    int rows, cols, kind;
} utlab_t;

typedef struct {
    const uint8_t *base;
    uint32_t size;
    int core, vocab, d, n_layers, d_ff, head, rank;
    uint32_t params, arena_need, test_off;
    float eps;
    int n_t;
    utlab_t t[UTLB_MAX_T];
} utlab_image;

/* One recurrent step context: state and buffers carved from a caller arena. */
typedef struct {
    const utlab_image *im;
    float *x, *h, *tmp, *wide, *gate, *logits, *st, *c, *n, *S, *hprev, *h2prev, *mixed, *lr;
    int8_t *aq;
} utlab_ctx;

/* tensor order (must equal training/src/ultratiny/lab/export.py tensor_order) */
enum { UTLB_T_SIG = 0, UTLB_T_TANH = 1, UTLB_T_EMB = 2, UTLB_T_LAYER0 = 3 };
int utlab_layer_tensors(int core); /* tensors per layer: G 7, S 7, R 16 */

utlab_status utlab_open(utlab_image *im, const void *base, uint32_t size);
size_t utlab_arena_size(const utlab_image *im);
utlab_status utlab_ctx_init(utlab_ctx *c, const utlab_image *im, void *arena, size_t size);
void utlab_reset(utlab_ctx *c);
const float *utlab_feed(utlab_ctx *c, int tok);

/* ---- kernels (research R10, R11) ---- */
float utlab_lut(const float *table, float x); /* table index rule of intsim.lut_index */
void utlab_mv_bit2(const uint32_t *w, const float *ws, int rows, int cols, const int8_t *xq,
                   float xs, float *y);
void utlab_mv_tern(const uint32_t *w, const float *ws, int rows, int cols, const int8_t *xq,
                   float xs, float *y);
void utlab_mv_lut(const uint32_t *w, const float *ws, int rows, int cols, const int8_t *xq,
                  float xs, int16_t *tab, float *y);
void utlab_mv_noscale(const int8_t *w, int rows, int cols, const int8_t *xq, int32_t *acc);

/* ---- benchmark runner ---- */
typedef struct {
    uint32_t (*micros)(void);
    void (*out)(const char *line);
    void (*yield)(void);
    /* random flash reads; NULL on the host */
    int (*flash_read)(uint32_t addr, void *buf, uint32_t n);
    void *arena;
    size_t arena_size;
    int reps;
} utlab_env;

/* Each returns the number of entries printed. `model`/`size`: UTNY in place (profile, split);
 * `image`: UTLB (kernels, cores). */
int utlab_bench_profile(const utlab_env *e, const void *model, uint32_t size);
int utlab_bench_split(const utlab_env *e, const void *model, uint32_t size);
int utlab_bench_kernels(const utlab_env *e, const utlab_image *im);
int utlab_bench_cores(const utlab_env *e, const utlab_image *im);
int utlab_bench_flash(const utlab_env *e);
/* 1 if [lo, hi) lies in the free flash between the classifier area and the file system */
int utlab_flash_range_ok(uint32_t lo, uint32_t hi);

#endif
