/*
 * UltraTiny measuring firmware for the NodeMCU (specs/011-kern-labor, PlatformIO env nodemcu-lab).
 * Not the product: no console, no knowledge image. Serial protocol in
 * specs/011-kern-labor/contracts/lab-serial.md; collector tools/lab_board.py.
 *
 * - The model area (0x40258000, memory-mapped) holds either the product model (UTNY: commands
 *   profile, split) or a lab image (UTLB: kernels, cores). make nodemcu-restore puts the product
 *   firmware and model back (FR-002). The knowledge and classifier areas are never written.
 * - flash: random 32-byte ESP.flashRead from 0x120000-0x4FFFFF only (utlab_flash_range_ok).
 */
#include <Arduino.h>
#include <ESP8266WiFi.h>

extern "C" {
#include "utiny.h"
#include "utlab.h"
}

#include "layout.h"

static uint8_t arena[UT_ARENA_MAX] __attribute__((aligned(16)));
static utlab_image image;
static char line[64];
static int line_len = 0;

static uint32_t lab_micros(void) { return micros(); }
static void lab_out(const char *s) {
    Serial.print(s);
    Serial.print("\r\n");
}
static void lab_yield(void) { yield(); }
static int lab_flash_read(uint32_t addr, void *buf, uint32_t n) {
    if (!utlab_flash_range_ok(addr, addr + n)) return -1;
    return ESP.flashRead(addr, (uint32_t *)buf, n) ? 0 : -1;
}

static const char *area_kind(void) {
    uint32_t w = *(const volatile uint32_t *)UT_MODEL_ADDR;
    if (memcmp(&w, "UTNY", 4) == 0) return "utny";
    if (memcmp(&w, "UTLB", 4) == 0) return "utlb";
    return "none";
}

static void ready(void) {
    char s[192];
    snprintf(s, sizeof s,
             "{\"lab\":1,\"ready\":true,\"mhz\":%d,\"heap\":%lu,\"area\":\"%s\",\"arena\":%u,"
             "\"sdk\":\"%s\"}",
             (int)ESP.getCpuFreqMHz(), (unsigned long)ESP.getFreeHeap(), area_kind(),
             (unsigned)sizeof arena, ESP.getSdkVersion());
    lab_out(s);
}

static void run(const char *cmd) {
    utlab_env e = {lab_micros, lab_out, lab_yield, lab_flash_read, arena, sizeof arena, 5};
    int all = strcmp(cmd, "all") == 0, n = 0;
    const void *area = (const void *)UT_MODEL_ADDR;
    bool utny = strcmp(area_kind(), "utny") == 0, utlb = false;
    if (!utny && strcmp(area_kind(), "utlb") == 0)
        utlb = utlab_open(&image, area, UT_MODEL_AREA_SIZE) == UTLAB_OK;
    if (strcmp(cmd, "info") == 0) {
        ready();
        if (utlb) {
            char s[128];
            snprintf(s, sizeof s, "{\"core\":%d,\"params\":%lu,\"d\":%d,\"layers\":%d,\"arena\":%u}",
                     image.core, (unsigned long)image.params, image.d, image.n_layers,
                     (unsigned)utlab_arena_size(&image));
            lab_out(s);
        }
    }
    if ((all || !strcmp(cmd, "profile")) && utny) n += utlab_bench_profile(&e, area, UT_MODEL_AREA_SIZE);
    if ((all || !strcmp(cmd, "split")) && utny) n += utlab_bench_split(&e, area, UT_MODEL_AREA_SIZE);
    if ((all || !strcmp(cmd, "kernels")) && utlb) n += utlab_bench_kernels(&e, &image);
    if ((all || !strcmp(cmd, "cores")) && utlb) n += utlab_bench_cores(&e, &image);
    if (all || !strcmp(cmd, "flash")) n += utlab_bench_flash(&e);
    if (!all && strcmp(cmd, "info") && n == 0) {
        char s[160];
        snprintf(s, sizeof s, "{\"error\":\"command needs another model area (%s)\",\"bench\":\"%s\"}",
                 area_kind(), cmd);
        lab_out(s);
    }
    char s[96];
    snprintf(s, sizeof s, "{\"done\":\"%s\",\"n\":%d}", cmd, n);
    lab_out(s);
}

void setup() {
    WiFi.mode(WIFI_OFF);
    WiFi.forceSleepBegin();
    Serial.begin(115200);
    delay(50);
    Serial.print("\r\n");
    ready();
}

void loop() {
    while (Serial.available()) {
        int c = Serial.read();
        if (c == '\r') continue;
        if (c == '\n') {
            line[line_len] = 0;
            if (line_len) run(line);
            line_len = 0;
        } else if (line_len < (int)sizeof line - 1) {
            line[line_len++] = (char)c;
        }
    }
    yield();
}
