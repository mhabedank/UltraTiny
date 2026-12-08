# Prior art: language models and NN inference on ESP8266 (and ESP32 and other MCUs for comparison)

Research date: 2026-12-08. Our reference point is a ~583k-parameter int8 char transformer (4x128, ctx 104) on a NodeMCU ESP8266 at 160 MHz, weights read from memory-mapped flash, ~4.8 chars/s (~208 ms/char).

Network note: moddable.com, eloquentarduino.github.io and circuitdigest.com could not be reached from this session because they are blocked by the network allowlist. Figures from those sites come only from search-result snippets and are marked that way below.

## 1. Language models / transformers on ESP8266 and comparable tiny MCUs, with reported speed

### Takeaway
I found **no published, measured tokens/s figure for any language model running on an ESP8266**. The only ESP8266-targeting LLM project found (espllm) publishes no speed. Every measured LLM speed is on ESP32/ESP32-S3, usually with PSRAM and SIMD, at 10 to 33 tok/s for models from 260K to 3.3M parameters. Our ~4.8 chars/s for a 583k-int8 model on an ESP8266 reading from flash therefore appears to be the only public-grade data point of its kind (pending further search).

### Cited Findings
**ESP8266 (target class)**
- **espllm (junhuanchen)**: a bare-metal C++ engine for quantized MoE transformers on ESP32-S3, ESP32 and ESP8266. ESP8266 config: L106 at 80/160 MHz, 4 MB flash, embedding dim 64, 4 layers, 2 query heads plus 1 KV head (MQA), MLP hidden 64, 32 experts per layer with top-1 routing, context 28, BPE vocab 2048, about 1.8M total parameters (claimed).
  - Weights sit in SPI flash as `PROGMEM`, 4-byte aligned. Quantization is ternary with INT8 activations; the README conflicts on the packing (1.58-bit "5 weights/byte" vs 2-bit "4 weights/byte").
  - It uses a 40 KB static arena with no heap (KV cache 2x14,336 B, logits 8,192 B). Measured static RAM is ~71.6 KB of 80 KB.
  - Other techniques: Wi-Fi shutdown (claimed to reclaim ~15 KB), and a multiplication-free GEMM using only add/sub (claimed to "dramatically increase execution speed", no numbers).
  - **No tok/s or ms/token reported.** — [junhuanchen/espllm](https://github.com/junhuanchen/espllm)
- An "ESP8266 + ChatGPT" project calls the OpenAI API over HTTPS, so the model is not on the chip and the project is irrelevant here. — [elektroda.com](https://www.elektroda.com/rtvforum/topic3972017.html)

**ESP32-S3 / ESP32 (comparison only, a much stronger chip class: 240 MHz LX7, SIMD/PIE, PSRAM, dual core)**
- **esp32-llm (DaveBben)**: llama2.c with tinyllamas **stories260K** (260K params, float) on an ESP32-S3FH4R2 (2 MB embedded PSRAM). Reports **19.13 tok/s** after three changes: (1) both cores for the matmul-heavy parts, (2) ESP-DSP dot products using S3 SIMD, (3) CPU at 240 MHz, PSRAM at 80 MHz, and a larger instruction cache. **No per-optimization breakdown and no baseline.** The model "requires 1MB of RAM". — [DaveBben/esp32-llm](https://github.com/DaveBben/esp32-llm); context in [Hackaday 2024-09-07](https://hackaday.com/2024/09/07/large-language-models-on-small-computers/)
- **doryiii/esp32-llm** (ESP32-S3, Waveshare ESP32-S3-LCD-1.9):
  - float32 stories260K: **~30 tok/s**. INT8 3.3M model (`runq.c` port): **~12 tok/s**, "very close to the memory bandwidth limit of 13.1 tok/s".
  - The second core is deliberately not used because "we're already hitting memory bandwidth limit".
  - Optimizations, none with an individual measured effect:
    - SIMD PIE instructions for the INT8 matmul, with alignment requirements
    - esp-dsp for the f32 matmul
    - activations (q, k, v, x, xb) kept in on-chip data RAM
    - embeddings dequantized on the fly, which saves ~3.1 MB RAM
    - core, RAM and SPI clocks maxed out, with the full 64 KB data cache
  - Requires 2 MB PSRAM (260K model) or 8 MB (3M model). — [doryiii/esp32-llm](https://github.com/doryiii/esp32-llm)
- Another ESP32-S3 port reports **~32.83 tok/s** with ESP-DSP SIMD (search-snippet figure; the repository was not opened). — search result pointing to [eric-humane/esp32-llm](https://github.com/eric-humane/esp32-llm) / [jstephencorey/esp32-llm](https://github.com/jstephencorey/esp32-llm)
- **slvDev/esp32-ai** (ESP32-S3 N16R8, 2026): 28.9M stored params, of which a 25M-param PLE lookup table sits as int4 in memory-mapped flash. The dense core is only ~559K params, d_model 96, 6 layers, vocab 32768, with a ~3.1M-param output head.
  - End-to-end speed: **~9.5–9.88 tok/s (94.9 ms/token)**.
  - It has the best step-by-step optimization log found; see Section 2. — [RESULTS.md](https://raw.githubusercontent.com/slvDev/esp32-ai/main/RESULTS.md); [CNX Software 2026-08-03](https://cnx-software.com/2026/08/03/28-9m-parameter-llm-runs-locally-on-esp32-s3-at-9-tokens-s)
- **TinytinyLM**: a byte-level, 4-layer decoder-only transformer on ESP32 at **~19–42 tokens/s**. The KV cache, not the weights, is the main RAM cost (search snippet; not opened). — [Hackster](https://www.hackster.io/aditya-ganeshgudi/tinytinylm-running-a-transformer-language-model-on-a-esp32-94a024)
- **a2llm**: a GPT-style transformer with 34,432 params and 33.6 KB of int8 weights, in 257 lines of C, running on ESP32. No speed in the snippet. — [ayushrajdev-dev/a2llm](https://github.com/ayushrajdev-dev/a2llm)
- A Circuit Digest article benchmarks stories260K on several ESP32 variants. Its numbers could not be retrieved (host blocked). — [Circuit Digest](https://circuitdigest.com/articles/running-260K-tiny-llm-on-esp32)

**Other platforms (comparison)**
- stories260K reached **2.08 tok/s on a 486-class PC**, and a 15M INT8 llama2.c port ran at **1.49 tok/s** on its platform. Both figures come from a search summary whose platform details I could not verify. — search result linking [hackaday.com/tag/llama-2c](https://hackaday.com/tag/llama-2c)
- RP2040/RP2350: no measured llama2.c tok/s found. A DEV Community article gives an **estimate** (not a measurement) of 1–5 tok/s for a 28.9M model on an RP2350. — [dev.to](https://dev.to/onsen/running-a-289m-parameter-llm-on-an-8-microcontroller-nd1). Micro-Llama for RP2040+FPGA exists but its page shows no speed. — [HF](https://huggingface.co/weights-and-wires/vicharak-micro-llama)
- llama2.c64 (Commodore 64) exists as a curiosity. — [ytmytm/llama2.c64](https://github.com/ytmytm/llama2.c64)

### Inferences
- Throughput normalized as weights touched per second (rough, ignoring attention and overheads):
  - **Ours**: ~583k int8 weights / 0.208 s ≈ **2.8 M weights/s ≈ 2.8 MB/s from flash**.
  - **doryiii INT8 3.3M** at 12 tok/s ≈ **40 M weights/s (~40 MB/s from PSRAM)** on a 240 MHz S3 with SIMD.
  - **DaveBben** float 260K at 19 tok/s ≈ 5 M weights/s; that model is so small that overhead dominates.
  - **slvDev**: ~2.4 MB of int8 head per token from PSRAM in ~17 ms ≈ 140 MB/s-equivalent work. That is SRAM/PSRAM-bound, not flash.
- So we are roughly 14x below the best S3 INT8 throughput. The S3 has 1.5x the clock, SIMD (16 int8 MACs/instruction) and a much faster weight path (PSRAM 60 MB/s measured, plus a 64 KB D-cache). The ESP8266 has neither SIMD nor a large data cache. A large gap is therefore expected, and these S3 numbers are **not** a realistic target for the ESP8266.
- None of the ESP32 projects reads the whole model from flash per token, except slvDev's table, which uses only 6 random rows per token. Our "stream ~583 KB from flash per char" workload has no direct published analogue.

### Gaps
- No ESP8266 LLM/char-RNN speed measurement found anywhere, including searches for "esp8266 gpt", "llama2.c ESP8266" and "char-rnn esp8266".
- Per-optimization effects for DaveBben and doryiii are not published.
- Circuit Digest's multi-board ESP32 table could not be retrieved.

## 2. Optimizations reported and their measured effects

### Takeaway
The only project with **isolated, measured** per-step gains is slvDev/esp32-ai (ESP32-S3).
- Moving hot weights out of flash into PSRAM gave ~9x.
- Dual core gave ~1.24x.
- int8 head plus int8 activations gave ~1.35x.
- Putting a small hot set in SRAM gave ~1.08x.
- Inlining the int8 matvec made it **1.6x slower**.

Other projects list optimizations (240 MHz, SIMD, dual core, cache size, 80 MHz PSRAM/SPI) without isolating their effects. The memory-bound projects explicitly report that a second core does not help once bandwidth is saturated.

### Cited Findings
- **slvDev/esp32-ai measured progression (ms/step, ESP32-S3)**:
  - first correct port: 1,757.2 ms (0.57 tok/s)
  - head staged from flash into PSRAM plus scalar cleanup: **193.9 ms** (~9x)
  - exact dot/RoPE/attention cleanup: **172.9 ms** (-11%)
  - dual-core head: **139.4 ms** (-19%)
  - int8-staged head plus int8 activations: **102.9 ms** (-26%)
  - staging plus layer parallelism plus SRAM hot set (29 KB): **94.9 ms** (-8%)
  - core staged in PSRAM with norms in internal RAM: 2.0 ms/token (1.4%)
  - **Inlining `matvec_i8_range`: 95.0 → 155.2 ms/token (regression)**, so it "must stay out of line". The likely cause is instruction-cache/register pressure, which is my inference.
  - Explicit SIMD was not yet used; the author estimates it at ≤ ~15% further gain.
  - Other unisolated tricks: `-O3`, skipping padded vocab rows, RoPE computed once per token, cached attention scores, fp16 scales converted once, scale applied after the dot product per group. — [slvDev RESULTS.md](https://raw.githubusercontent.com/slvDev/esp32-ai/main/RESULTS.md)
- **slvDev measured bandwidths (ESP32-S3 N16R8)**:
  - PSRAM sequential read **60.7 MB/s**
  - internal SRAM sequential read **240 MB/s**
  - flash random 512 B row read **20.3 µs**, which works out to ~25 MB/s effective
  - 1.5 MB PSRAM head scan ≈ 17.3 ms/token
  - bandwidth-only ceiling ≈ 58 tok/s, vs ~10 observed — [same](https://raw.githubusercontent.com/slvDev/esp32-ai/main/RESULTS.md)
- **doryiii**: the INT8 3.3M model runs at ~12 tok/s against a computed memory-bandwidth limit of 13.1 tok/s. The second core is not used because bandwidth is already the bottleneck. Other measures: activations in on-chip DRAM, full 64 KB data cache, clocks maxed. — [doryiii/esp32-llm](https://github.com/doryiii/esp32-llm)
- **DaveBben**: dual core, ESP-DSP SIMD dot products, 240 MHz CPU, 80 MHz PSRAM and a larger I-cache together reach 19.13 tok/s. No breakdown. — [DaveBben/esp32-llm](https://github.com/DaveBben/esp32-llm)
- **espllm (ESP8266)**: ternary weights with add/sub-only GEMM, PROGMEM 4-byte-aligned weights, precomputed RoPE tables in flash, Wi-Fi off (~15 KB RAM), static arena. **No measurements.** — [espllm](https://github.com/junhuanchen/espllm)
- **Flash clock and SPI mode (Moddable, ESP8266/ESP32)**: going from 40 to 80 MHz flash clock "doubles SPI flash read speed", and going from 2 to 4 data lines (DIO→QIO) doubles it again. This is a theoretical 4x on raw flash bandwidth; I could not retrieve end-to-end app numbers because the host is blocked, so these are search-snippet figures. — [Moddable "Faster Flash"](https://moddable.com/blog/faster-flash/)
- **LUTs for exp/softmax, vocabulary reduction, KV-cache tricks**: I found no project reporting an isolated measured effect for these on ESP-class chips.
  - espllm and slvDev both precompute RoPE tables, and slvDev caches attention scores; neither isolates the effect.
  - The attention cap in slvDev is 26.4 ms/token, so attention is a non-trivial share there. — [slvDev](https://raw.githubusercontent.com/slvDev/esp32-ai/main/RESULTS.md)

### Inferences
- For a flash-streamed ESP8266 model, the transferable lessons are: (a) the weight path dominates; (b) a second core does not exist on the ESP8266 and would not help a bandwidth-bound loop anyway; (c) keep the hot matvec kernel compact and out of line, since aggressive inlining can hurt on Xtensa with small caches (slvDev's regression).
- The 40→80 MHz plus DIO→QIO 4x applies only if a board currently runs a slower mode. A NodeMCU is typically already QIO-capable. Checking which flash mode and frequency the build actually uses is cheap and potentially large.
- Our measured ~2.8 MB/s effective is far below the theoretical raw QIO/80 MHz SPI rate (~40 MB/s: 80 MHz × 4 bits). That suggests ESP8266 cache-miss overhead (exception or refill per cache line) or compute, not raw SPI, is the limiter. This is an inference and should be checked with a pure flash-stream benchmark on the board.

### Gaps
- No isolated measurement of IRAM placement for matmul loops on ESP8266 or ESP32.
- No isolated measurement of int8 vs float on the same model and chip, apart from slvDev's head change, which mixes in other effects.
- No published LUT-softmax effect.

## 3. Neural-net inference benchmarks on ESP8266 specifically (TFLM, EloquentTinyML, AIfES, NNoM, Edge Impulse)

### Takeaway
I found **no published ms-per-inference benchmark on ESP8266** for TFLM, EloquentTinyML, AIfES, NNoM or Edge Impulse. Official EloquentTinyML supports only Cortex-M and ESP32. ESP8266 support exists only as an unbenchmarked community fork. Academic MCU benchmark sets include ESP32 but not ESP8266.

### Cited Findings
- EloquentTinyML: the official release "currently only supports Cortex-M and ESP32". The community fork epichl25/ESP8266-TinyML-test uses a modified EloquentTinyML 0.0.10 on a D1 Mini, reports no model, size or timing, and "does NOT use the latest version of eloquentTinyML". — [epichl25/ESP8266-TinyML-test](https://github.com/epichl25/ESP8266-TinyML-test)
- AIfES (Fraunhofer IMS) is C, supports F32/Q31/Q7, and beats TFLM on fully connected nets. That comparison ran on a Cortex-M4, not an ESP8266. — [Fraunhofer IMS](https://www.ims.fraunhofer.de/en/Business-Unit/Industry/Industrial-AI/Artificial-Intelligence-for-Embedded-Systems-AIfES.html); [EdgeMark arXiv 2502.01700](https://arxiv.org/html/2502.01700v1)
- The TinyML-Benchmark-NNs-on-MCUs suite (Sudharsan) includes "Generic ESP32" (LX6 @240 MHz) but no ESP8266. Its text-stated timings for small FC nets are Teensy 4.0 at 3.14–18.12 µs and Raspberry Pi Pico at 313.77–2801.82 µs; the ESP32 values appear only in a figure. — [bharathsudharsan/TinyML-Benchmark-NNs-on-MCUs](https://github.com/bharathsudharsan/TinyML-Benchmark-NNs-on-MCUs)
- TFLM on Arduino Nano 33 BLE (Cortex-M4F, 64 MHz): keyword spotting **53.654 ms**, person detection **653.005 ms**. — [guberti/tvm-arduino-profiling](https://github.com/guberti/tvm-arduino-profiling)
- The EloquentArduino "TinyML benchmark table" (2020) exists, but its contents could not be retrieved because the host is blocked. — [eloquentarduino.github.io](https://eloquentarduino.github.io/2020/12/tinyml-benchmark-table)

### Inferences
- The ESP8266 is essentially absent from the published TinyML benchmarking literature, so there is no external ms/MAC reference for its int8 kernels. Our own `bench/results/` is likely the best available data.

### Gaps
- No NNoM or Edge Impulse ESP8266 numbers found.
- I could not open the EloquentArduino benchmark table (blocked).

## 4. Community knowledge on ESP8266 flash bandwidth for large tables (emulators, audio, images)

### Takeaway
Documentation confirms the mechanics:
- Flash data is read through a 16 or 32 KB instruction cache.
- Cache hits run at RAM speed. A miss triggers a slow SPI fetch, quoted as ~12x slower than internal RAM.
- IRAM and flash-cache data must be read as aligned 32-bit words; byte/short access goes through a "very slow" exception handler.

No public ESP8266 emulator or ML project publishes a measured MB/s figure for streaming large tables from flash. ESP8266 NES/GB emulators are rare; most emulator work targets the ESP32.

### Cited Findings
- The ESP8266 Arduino core exposes several MMU options:
  - 32 KB cache + 32 KB IRAM (balanced, legacy default)
  - 16 KB cache + 48 KB IRAM
  - 16 KB cache + 48 KB IRAM with a shared 2nd heap
  - 16 KB cache + 32 KB IRAM + 16 KB non-shared 2nd heap
- The docs warn that with a 16 KB cache, flash execution "may be slowed by more cache misses". — [esp8266/Arduino mmu.rst 3.1.1](https://github.com/esp8266/Arduino/blob/3.1.1/doc/mmu.rst)
- IRAM and ICACHE data must be accessed as aligned 32-bit words. The optional "Byte/Word access to IRAM/PROGMEM (very slow)" handler saves and restores 16+ registers per access and uses ≥256 B of stack. The docs recommend DRAM for high-frequency access, and give no timing numbers. — [same](https://github.com/esp8266/Arduino/blob/3.1.1/doc/mmu.rst)
- On a cache miss, instructions and data are fetched over SPI. Sming docs say a hit runs at RAM speed, a miss raises an internal exception that does the flash read, flash access is ~12x slower than internal RAM on a miss, and `IRAM_ATTR` does not necessarily make frequently used code faster because hot code is cached anyway. — [Sming flash docs](https://sming.readthedocs.io/en/latest/information/flash.html); [Sming memory docs](https://sming.readthedocs.io/en/latest/information/memory.html)
- PROGMEM reads with `pgm_read_*` must be 32-bit aligned, and byte access is slow. — [ESP8266 Arduino PROGMEM guide](https://esp8266-arduino.readthedocs.io/en/stable/PROGMEM.html)
- Flash at 80 MHz instead of 40 MHz doubles read speed, and QIO instead of DIO doubles it again (search snippet). — [Moddable](https://moddable.com/blog/faster-flash/)
- Emulators: Anemoia-ESP32 runs NES at 60 FPS with no PSRAM; ESP32 Game Boy ports trade cache banks for speed (a "use_half_ram" option gives 4 cache banks). These are ESP32, not ESP8266. Hackaday covers an ESP8266 game engine but gives no streaming details. — [Hackaday Anemoia](https://hackaday.com/tag/anemoia/); [rpsubc8/esp32gameboy](https://www.github.com/rpsubc8/esp32gameboy/blob/master/readmeEnglish.md); [Hackaday 2019 ESP8266 engine](https://hackaday.com/2019/03/11/esp8266-gets-its-game-on-with-open-source-engine)

### Inferences
- With a ≤32 KB cache and a ~583 KB weight set streamed every token, practically every cache line of weights is a miss. Throughput is then governed by the per-line refill latency, not by the raw SPI clock. Possible levers, all inferences to be measured:
  - always 32-bit aligned word reads (no byte `pgm_read_byte`)
  - the 32 KB-cache MMU option rather than 16 KB
  - QIO at 80 MHz confirmed in the build
  - a tight matvec kernel in IRAM so code does not compete with weight data for the cache
- An alternative is to read flash directly with `spi_flash_read` / `ESP.flashRead` in large blocks into a DRAM buffer, bypassing the cache. Its speed relative to memory-mapped access on the ESP8266 is undocumented in the sources found, and is worth benchmarking.

### Gaps
- No measured MB/s for ESP8266 memory-mapped flash sequential reads, and none for `spi_flash_read` bulk reads.
- No ESP8266 NES/GB emulator found that documents its ROM-streaming tricks.
