/*
 * utlab-host: the core lab benchmarks and parity checks on the PC (specs/011 contracts/lab-cli.md).
 *   utlab-host [--image F.utlb] [--model F.utny] [--golden F.txt] [--reps N] cmd...
 * cmd: info | split | profile | kernels | cores | all | golden
 * Prints the same JSON lines as the measuring firmware; times are host times, only the checksums
 * are compared with the board. `golden` checks the C step against Python golden logits (bit-exact)
 * and exits 1 on the first difference.
 */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "utlab.h"

static unsigned char arena[64 * 1024] __attribute__((aligned(16)));

static uint32_t host_micros(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint32_t)((uint64_t)ts.tv_sec * 1000000u + (uint64_t)ts.tv_nsec / 1000u);
}
/* --expect FILE: lines "<bench> <checksum>"; every listed bench must print that checksum. */
static char expect_name[64][48], expect_crc[64][12];
static int n_expect, n_matched, n_wrong;
static void host_out(const char *line) {
    puts(line);
    const char *b = strstr(line, "\"bench\":\""), *c = strstr(line, "\"checksum\":\"");
    if (!b || !c) return;
    b += 9;
    c += 12;
    for (int i = 0; i < n_expect; i++) {
        size_t nl = strlen(expect_name[i]);
        if (strncmp(b, expect_name[i], nl) == 0 && b[nl] == '"') {
            if (strncmp(c, expect_crc[i], 8) == 0) n_matched++;
            else {
                fprintf(stderr, "%s: checksum %.8s, expected %s\n", expect_name[i], c, expect_crc[i]);
                n_wrong++;
            }
        }
    }
}

static int load_expect(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) return -1;
    while (n_expect < 64 && fscanf(f, "%47s %11s", expect_name[n_expect], expect_crc[n_expect]) == 2) n_expect++;
    fclose(f);
    return n_expect;
}

static void *slurp(const char *path, uint32_t *size) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    void *buf = aligned_alloc(16, ((size_t)n + 15) & ~(size_t)15);
    if (buf && fread(buf, 1, (size_t)n, f) != (size_t)n) {
        free(buf);
        buf = NULL;
    }
    fclose(f);
    *size = (uint32_t)n;
    return buf;
}

static int golden(const utlab_image *im, const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) {
        fprintf(stderr, "cannot open %s\n", path);
        return 1;
    }
    int steps = 0, vocab = 0;
    if (fscanf(f, "UTLB-GOLDEN 1 %d %d", &steps, &vocab) != 2 || vocab != im->vocab) {
        fprintf(stderr, "%s: bad header\n", path);
        fclose(f);
        return 1;
    }
    static utlab_ctx c;
    if (utlab_ctx_init(&c, im, arena, sizeof arena) != UTLAB_OK) {
        fprintf(stderr, "arena too small\n");
        fclose(f);
        return 1;
    }
    int bad = 0;
    for (int s = 0; s < steps && !bad; s++) {
        int tok;
        if (fscanf(f, "%d", &tok) != 1) break;
        const float *lg = utlab_feed(&c, tok);
        for (int i = 0; i < vocab; i++) {
            unsigned int want;
            if (fscanf(f, "%x", &want) != 1) {
                bad = 1;
                break;
            }
            uint32_t got;
            memcpy(&got, &lg[i], 4);
            if (got != want) {
                fprintf(stderr, "step %d logit %d: got %08x want %08x\n", s, i, got, want);
                bad = 1;
                break;
            }
        }
    }
    fclose(f);
    printf("{\"golden\":\"%s\",\"steps\":%d,\"ok\":%s}\n", path, steps, bad ? "false" : "true");
    return bad;
}

int main(int argc, char **argv) {
    const char *image = NULL, *model = NULL, *gold = NULL, *expect = NULL;
    int reps = 5, rc = 0;
    utlab_env e = {host_micros, host_out, NULL, NULL, arena, sizeof arena, 5};
    static utlab_image im;
    int have_im = 0;
    void *mbuf = NULL;
    uint32_t msize = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--image") && i + 1 < argc) image = argv[++i];
        else if (!strcmp(argv[i], "--model") && i + 1 < argc) model = argv[++i];
        else if (!strcmp(argv[i], "--golden") && i + 1 < argc) gold = argv[++i];
        else if (!strcmp(argv[i], "--reps") && i + 1 < argc) reps = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--expect") && i + 1 < argc) expect = argv[++i];
    }
    if (expect && load_expect(expect) <= 0) {
        fprintf(stderr, "%s: no expected checksums\n", expect);
        return 2;
    }
    e.reps = reps;
    if (image) {
        uint32_t n;
        void *buf = slurp(image, &n);
        utlab_status st = buf ? utlab_open(&im, buf, n) : UTLAB_ERR_MAGIC;
        if (st != UTLAB_OK) {
            fprintf(stderr, "%s: cannot open lab image (status %d)\n", image, (int)st);
            return 2;
        }
        have_im = 1;
    }
    if (model) mbuf = slurp(model, &msize);
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        if (a[0] == '-') {
            i++;
            continue;
        }
        int all = !strcmp(a, "all");
        int n = 0;
        if (!strcmp(a, "info") && have_im)
            printf("{\"core\":%d,\"params\":%lu,\"d\":%d,\"layers\":%d,\"arena\":%lu}\n", im.core,
                   (unsigned long)im.params, im.d, im.n_layers, (unsigned long)utlab_arena_size(&im));
        if ((all || !strcmp(a, "split")) && mbuf) n += utlab_bench_split(&e, mbuf, msize);
        if ((all || !strcmp(a, "profile")) && mbuf) n += utlab_bench_profile(&e, mbuf, msize);
        if ((all || !strcmp(a, "kernels")) && have_im) n += utlab_bench_kernels(&e, &im);
        if ((all || !strcmp(a, "cores")) && have_im) n += utlab_bench_cores(&e, &im);
        if (!strcmp(a, "golden") && have_im && gold) rc |= golden(&im, gold);
        printf("{\"done\":\"%s\",\"n\":%d}\n", a, n);
    }
    if (expect && (n_wrong || n_matched < n_expect)) {
        fprintf(stderr, "expected checksums: %d matched, %d wrong, %d listed\n", n_matched, n_wrong, n_expect);
        rc = 1;
    }
    return rc;
}
