# ESP8266 (Xtensa LX106) compute: int8 dot products and software float

Labels used throughout: **[primary]** = vendor header / source code read in this session; **[measured]** = third-party measurement on real hardware; **[claimed]** = statement by vendor PR or forum without published method; **[estimate]** = my own derivation (method stated). Network note: `bbs.espressif.com`, `forum.arduino.cc`, `arduino-esp8266.readthedocs.io`, `instructables.com` were not reachable from this session; their content is only known via search snippets and is marked as such.

Project context checked: `firmware-nodemcu/platformio.ini` builds with `-O2 -ffp-contract=off -fno-fast-math -fsingle-precision-constant`, `f_cpu=160000000L`, model in flash area 0x58000-0xFFFFF (custom ld script). No MMU option flag is set, so the default 32 KB IRAM / 32 KB ICACHE split applies (see Q3).

## Q1: LX106 core configuration, pipeline, latencies

### Takeaway
The ESP8266 core is a Tensilica Diamond 106Micro (LX3.0.1) with MUL16S/MUL16U and 32-bit MULL, NSA, ADDX, ABS, but **no** MAC16, no FPU, no zero-overhead LOOP, no SEXT, no MIN/MAX, no CLAMPS, no MULSH/MULUH, no integer divide, no caches in the core sense (flash goes through a SoC-level ICACHE), 16 non-windowed AR registers (CALL0 ABI). The multiplier is documented as iterative/non-pipelined; exact per-instruction cycle counts are not published and must be measured with CCOUNT.

### Cited Findings
- [primary] Espressif `core-isa.h` for the ESP8266 (ESP8266_RTOS_SDK, components/esp8266/include/xtensa/config/core-isa.h): `XCHAL_CORE_ID "lx106"`, `XCHAL_HW_VERSION_NAME "LX3.0.1"`, `XCHAL_HAVE_WINDOWED 0`, `XCHAL_NUM_AREGS 16`, `XCHAL_HAVE_DENSITY 1` (16-bit narrow instructions), `XCHAL_HAVE_LOOPS 0`, `XCHAL_HAVE_NSA 1`, `XCHAL_HAVE_MINMAX 0`, `XCHAL_HAVE_SEXT 0`, `XCHAL_HAVE_CLAMPS 0`, `XCHAL_HAVE_MUL16 1`, `XCHAL_HAVE_MUL32 1`, `XCHAL_HAVE_MUL32_HIGH 0`, `XCHAL_HAVE_DIV32 0`, `XCHAL_HAVE_MAC16 0`, `XCHAL_HAVE_FP 0`, `XCHAL_HAVE_BOOLEANS 0`, `XCHAL_HAVE_ADDX 1`, `XCHAL_HAVE_ABS 1`, `XCHAL_HAVE_L32R 1`, `XCHAL_HAVE_CONST16 0`, `XCHAL_HAVE_PREDICTED_BRANCHES 0`, `XCHAL_HAVE_SPECULATION 0`, `XCHAL_HAVE_PREFETCH 0`, `XCHAL_ICACHE_SIZE 0`, `XCHAL_DCACHE_SIZE 0`, `XCHAL_INST_FETCH_WIDTH 4`, `XCHAL_DATA_WIDTH 4`, `XCHAL_UNALIGNED_LOAD_EXCEPTION 1` (unaligned loads trap; no HW unaligned), `XCHAL_HAVE_CCOUNT 1`. Data RAM at 0x3FFC0000/0x3FF80000, instr RAM at 0x40100000, instr "ROM" (flash map) at 0x40200000. — [core-isa.h](https://raw.githubusercontent.com/espressif/ESP8266_RTOS_SDK/master/components/esp8266/include/xtensa/config/core-isa.h)
- [claimed] Tensilica (2010 3rd-gen announcement) describes the Diamond 106Micro as having an "iterative 32x32 multiplier"; a 2007 article says "32-bit iterative multiplier"; the Nov 2007 update added a *single-cycle pipelined* 32x32 multiplier to the 108Mini/212GP/232L but not to the 106Micro. — [design-reuse 2007](https://www.design-reuse.com/news/17069/tensilica-diamond-standard-106micro-processor-licensable-32-bit-core.html), [design-reuse 2010](https://design-reuse.com/news/22935/diamond-standard-controller.html) (via search snippets)
- [claimed] FastLED issue citing a Cadence note: "The Diamond 106Micro has an iterative, multi-cycle (non-pipelined) 32x32 multiplier"; also confirms no zero-overhead loop, MUL16 + MULL present, no MULUH/MULSH/DIV32. — [FastLED #119](https://github.com/FastLED/FastLED/issues/119)
- [claimed] Pipeline: the 2007 106Micro launch says "5-stage pipeline"; a reposted comparison table is ambiguous (lists 3/5/3 for ARM7TDMI-S / 106Micro / Cortex-M3). — [design-reuse 2007](https://us.design-reuse.com/news/17069/tensilica-diamond-standard-106micro-processor-licensable-32-bit-core.html), [legitreviews repost](https://forums.legitreviews.com/viewtopic.php?p=86803)
- [measured, snippet only] Espressif forum (CCOUNT): loading from memory and using the register in the very next instruction "results in a pipeline stall, where you lose 1 cycle" (i.e. load-use latency 2, 1 bubble). — [bbs.espressif.com t=407](https://bbs.espressif.com/viewtopic.php?t=407) (not fetchable here; via search snippet)
- [measured] Peripheral (I/O register) load ≈ 17 CPU cycles at 160 MHz, writes ≈ 13 cycles; poster attributes it to a single-entry write buffer and no read buffer. — [esp8266.com p=53034](https://www.esp8266.com/viewtopic.php?p=53034)
- [measured, ESP32 analogue, not LX106] micro-flac PR measured on ESP32 (LX6, 7-stage) and ESP32-S3 (LX7, 5-stage): mull/mulsh result stalls 1 cycle if consumed by the next instruction; load-use 1 stall at distance 1 on S3, 2 stalls at distance 1 + 1 at distance 2 on ESP32. — [esphome-libs/micro-flac PR #65](https://github.com/esphome-libs/micro-flac/pull/65)

### Inferences
- [estimate] Without SEXT, sign-extending a byte costs 2 ALU ops (`slli 24` + `srai 24`) or `l8ui` + 2 ops; `l16si` (signed halfword load) exists in base ISA, so storing activations as int16 avoids extension work entirely (1 load per activation, no ALU). Extracting the top byte of a word is 1 op (`srai 24`); the other three bytes need 2 ops each (`slli`/`srai`), or 1 op with `extui` if the value can be treated as unsigned and corrected later (see Q2 offset trick).
- [estimate] Without MIN/MAX/CLAMPS, every saturating clamp in requantization costs compare-and-branch (taken branch penalty on a 5-stage Xtensa without branch prediction is typically ~2 bubbles — not verified for LX106). Branch-free clamps via arithmetic are possible but cost ~4-6 ops.
- [estimate] Without LOOPS, each loop iteration pays `addi` + `bnez`/`bne` + taken-branch penalty (~3-4 cycles). Unrolling ×4-×8 amortizes this.
- NSA/NSAU is present: useful for integer normalization (leading-zero count) in integer rsqrt / log2 / dynamic-range scaling, 1 instruction.
- No MULUH/MULSH: a 32×32→64 product (needed for CMSIS/gemmlowp-style `SQRDMULH` requantization with a Q31 multiplier) must be synthesized from 4× MUL16U plus adds (~12-15 ops); prefer Q15 multipliers (one MUL16S, or MULL with ≤16-bit operand) for requant.
- The multiplier being "iterative" makes MULL latency the single most important unknown; MUL16S/MUL16U may be faster than MULL if the iterative unit early-terminates or if 16-bit products take a different path. Must be measured.

### Gaps
- No published per-instruction cycle table for LX106 (MULL, MUL16S, taken branch, L32R, loads from DRAM vs IRAM). Recommended microbenchmark: run each instruction in a 64× unrolled IRAM block between `rsr.ccount` reads, with/without a dependent consumer, at 160 MHz with interrupts disabled.
- Whether DRAM (0x3FFE8000 region) loads are single-cycle (beyond the load-use bubble) is not documented; the I/O-register 17-cycle number does NOT apply to DRAM.

## Q2: Best achievable cycles per int8 MAC (C and assembly), SWAR tricks, existing kernels

### Takeaway
No published, optimized int8 dot-product kernel for the ESP8266 was found (ESP-NN and ESP-DSP target ESP32/S3/P4/C3). From the ISA, a well-unrolled IRAM loop should reach roughly 3-5 cycles per int8 MAC [estimate], i.e. 570k MACs ≈ 1.7-2.9 M cycles ≈ 11-18 ms at 160 MHz — an order of magnitude below the measured 208 ms per character, so the bulk of the current time is very likely elsewhere (flash-cache misses on weight streaming, soft-float, or a poorly compiled inner loop).

### Cited Findings
- [primary] Espressif ESP-NN: assembly kernels auto-selected only for ESP32-S3, ESP32-P4, ESP32-S31; "generic optimisations" for ESP32, ESP32-C3. ESP8266 not listed. — [esp-nn readme](https://components.espressif.com/components/espressif/esp-nn/versions/1.3.2/readme)
- [claimed] ESP8266 NN libraries found (diwa, GiorgosXou/NeuralNetworks) list ESP8266 support but show no ESP8266-specific asm; GiorgosXou's optimizations target ESP32-S3 DSP dot-product. — [diwa](https://github.com/nthnn/diwa), [NeuralNetworks](https://github.com/GiorgosXou/NeuralNetworks)
- [primary] ISA facts relevant to kernels (see Q1): MUL16S/MUL16U ignore the upper 16 bits of operands (stated in libgcc's Xtensa soft-float comment: "This does not matter for MUL16 because the high bits are ignored"). — [libgcc ieee754-sf.S, GCC 10.3](https://raw.githubusercontent.com/gcc-mirror/gcc/releases/gcc-10.3.0/libgcc/config/xtensa/ieee754-sf.S)

### Inferences
Instruction budget per MAC [estimate, assumes 1 cycle per ALU/MUL16 op, 1 cycle per load with consumer ≥1 instr away, code in IRAM, data in DRAM]:

| Variant | Ops per MAC | Est. cycles/MAC |
|---|---|---|
| Naive C: `acc += (int8)w[i] * (int8)x[i]` with `l8ui`+sext both sides, loop overhead per MAC | l8ui×2, slli/srai×4, mul16s, add, addi×2, branch | ~11-13 |
| Weights as packed word (1 `l32i` per 4), activations pre-expanded to int16 (`l16si`), unroll 4 | ¼ l32i, 2 (byte extract; 1 for top byte), l16si, mul16s, add, ¼ loop overhead | ~5-6 |
| Same, but byte extract via MUL16S ignoring high bits | e.g. `srai t, w, 8*k` then `mul16s` uses low 16 bits only — **wrong** for int8 (bits 8..15 contaminate), so a sext is still needed | — |
| Pre-sign-extended weight layout (store weights as int16 or as two int8 in a word with offset, see below) | l16si (or ½ l32i + 1 op), l16si, mul16s, add | ~3-4 |
| "Offset/unsigned" trick: store weights as u8 = w+128; `extui` (1 op) per byte; compute Σ(u·x) and subtract 128·Σx (Σx computed once per activation vector, shared by all rows) | ¼ l32i, extui, l16si, mul16s, add | ~4 |

- The offset trick is exact in int32: Σ w·x = Σ (w+128)·x − 128·Σx; Σx is computed once per input vector and amortized across all output rows (cheap for GEMV with many rows). This removes the 2-op sign extension per weight byte; it costs one extra multiply-add per row. Product range u∈[0,255], x∈[-128,127] fits MUL16S. [estimate]
- Even better: `extui` can be avoided for the top byte (`srli 24`) and the bottom byte if MUL16 ignores high bits — for the bottom byte `mul16u/s` on the raw word uses bits 0..15, so bits 8..15 still contaminate; no free lunch except if weights are stored as 16-bit lanes (2 per word): then `mul16s w_word, x` uses the low lane directly and `srai 16` gives the high lane → 1.5 ops per weight extraction-free, but doubles weight memory/flash bandwidth. Whether that pays depends on whether the loop is memory-bound (flash) or ALU-bound. [estimate]
- "Two MACs in one MULL" SWAR: pack two different rows' weights for the same activation as W = w0 + (w1<<16) and compute MULL(W, x) = w0·x + (w1·x)<<16. With exact int8 (|w·x| ≤ 16384), the low 16-bit field overflows after 2 accumulations (2·16384 = 32768 > 32767; with weights restricted to [-127,127], 2·16129 fits). So the packed accumulator must be split every 2 MACs (≈3-4 ops: low-half sign extension + subtract borrow from high half), i.e. ~2 multiplies + 2 extractions per 4 MACs — at best break-even with a plain MUL16S loop, and a loss if MULL is iterative/multi-cycle on the 106Micro. **Not recommended** unless MULL is measured single-cycle and the operand domain is narrowed (e.g. int4 weights or |x| ≤ 63, which changes the format → Feature, not bugfix, per CLAUDE.md threshold). [estimate]
- Register budget: 16 ARs minus a0 (return), a1 (sp) leaves ~13-14 for pointers, accumulators, temporaries. A 4-row × 1-column register-blocked GEMV (4 accumulators, 4 weight pointers or one interleaved pointer, 1 activation, 2-3 temps) fits; 8 rows does not without spilling. Row-blocking lets each loaded activation (l16si) be reused 4× → activation load cost ¼ per MAC. [estimate]
- Realistic hand-asm target: interleaved weight layout (4 rows' bytes in one 32-bit word, offset-encoded), one `l32i` gives one byte for each of 4 rows → per 4 MACs: 1 l32i, 1 l16si, 3 extui + 1 srli, 4 mul16s, 4 add ≈ 14 ops ≈ 3.5 cycles/MAC; plus loop overhead amortized by unroll ×2-×4. GCC at -O2 is unlikely to find this schedule on its own but will typically emit mul16s if both operands are visibly 16-bit (`(int16_t)a * (int16_t)b`); verify with `xtensa-lx106-elf-objdump -d`. [estimate]
- Sanity check against measurement: 208 ms × 160 MHz = 33.3 M cycles/char. Even at a pessimistic 12 cycles/MAC the 570k MACs would be 6.8 M cycles (≈43 ms). The remaining ≥26 M cycles must come from (a) flash-cache misses for weights streamed from the flash-mapped model area (0x58000-0xFFFFF → read via 0x402xxxxx through the shared 32 KB cache), (b) soft-float, (c) loop code itself executing from flash with cache misses. Profiling with CCOUNT per stage is the first step. [estimate]

### Gaps
- No published LX106 int8 GEMV/dot-product kernel or cycle measurement was found; numbers above are ISA-derived estimates assuming 1-cycle MUL16S, which is unverified (the multiplier is described as iterative).
- No primary source found on whether MUL16S and MULL share the iterative unit or differ in latency.

## Q3: IRAM placement, free IRAM, flash-cache cost and eviction

### Takeaway
ESP8266 has 64 KB instruction memory: 32 KB fixed IRAM + 2×16 KB that serve as flash ICACHE (default: 32 KB IRAM + 32 KB cache). Cache hits run at IRAM speed; uncached flash runs ~12-13× slower and every miss costs an SPI transaction. Because model weights in flash are read through the same cache as code, streaming hundreds of KB of weights per character will evict hot code; putting the hot kernels (and soft-float helpers) in IRAM removes code misses entirely.

### Cited Findings
- [primary] Arduino core doc: "The ESP8266 has a total of 64K of instruction memory, IRAM ... one dedicated 32K block of IRAM and two 16K blocks ... can either be used for IRAM or an instruction cache for executing code out of flash, ICACHE." "IRAM offers faster execution ... On a cache miss, a delay occurs as the instructions are read from flash via the SPI bus." Options: (1) 32KB cache + 32KB IRAM (balanced, default; `MMU_IRAM_SIZE 0x8000`, `MMU_ICACHE_SIZE 0x8000`), (2) 16KB cache + 48KB IRAM (`0xC000`/`0x4000`), (3) 16KB cache + 48KB IRAM and 2nd heap (shared), (4) 16KB cache + 32KB IRAM + 16KB 2nd heap. "With just 16KB cache, execution of code out of flash may be slowed by more cache misses." IRAM/ICACHE data access "must always be a full 32-bit word and aligned". DRAM: 98 KB. — [esp8266/Arduino doc/mmu.rst](https://raw.githubusercontent.com/esp8266/Arduino/master/doc/mmu.rst)
- [claimed] esp8266-wiki memory map: IRAM 0x40100000 32 KB; two 16 KB IRAM/cache regions at 0x40108000 and 0x4010C000; flash mapped at 0x40200000; "Cached code runs about as fast as IRAM. Non-cached code runs 12...13 times slower." — [esp8266-wiki Memory Map](https://github.com/esp8266/esp8266-wiki/wiki/Memory-Map)
- [measured, user report] Typical balanced build summary: "IRAM : 27456 / 32768 - code in IRAM (ICACHE_RAM_ATTR, ISRs...)", i.e. ~5 KB free in that sketch; another user on the 48 KB option reported 62827 / 65536 (95 %). — [Arduino forum compile summary](https://forum.arduino.cc/t/compile-summary-question/1322948) (via search snippet)
- [primary] Interrupt handlers must be in IRAM (`IRAM_ATTR`), since flash may be busy. — [Arduino reference](https://arduino-esp8266.readthedocs.io/en/stable/reference.html) (via search snippet); flash cannot be reliably accessed from an ISR because a cache miss creates demand on the SPI bus — [mhightower83 notes](https://github.com/mhightower83/Arduino-ESP8266-misc/wiki/Notes,-Misc)
- [measured, ESP32 analogue] ESP32 forum: a cache hit is as fast as IRAM; a miss fills a 32-byte line; micro-benchmarks are misleading because of layout-dependent misses. — [esp32.com t=8492](https://esp32.com/viewtopic.php?t=8492)

### Inferences
- [estimate] The NodeMCU firmware here has a 0x58000-byte firmware area and a model area up to 0xFFFFF (~688 KB). If weights are read via the memory-mapped flash window per character, each 32-byte miss costs an SPI burst (order of 1-2 µs, i.e. 160-320 cycles per 32 bytes ≈ 5-10 cycles per weight byte) and also evicts code lines. This alone could explain a large share of the 208 ms (570 KB × ~5-10 cycles/B ≈ 2.9-5.7 M cycles ≈ 18-36 ms, before code-refetch penalties). Detailed flash bandwidth belongs to the memory-side research.
- [estimate] Practical recipe: mark the GEMV kernel, softmax/RMSNorm loops and quantization loop `IRAM_ATTR` (in Arduino core, `ICACHE_RAM_ATTR` is the deprecated alias). Kernels are small (a hand-unrolled GEMV ≈ 200-600 bytes), so they fit in the ~5 KB typically free; if not, select the 48 KB IRAM MMU option (PlatformIO build flag `-D PIO_FRAMEWORK_ARDUINO_MMU_CACHE16_IRAM48` — flag name from memory, verify against the platform's builder script) at the cost of halving the cache.
- [estimate] libgcc soft-float routines (`__mulsf3`, `__addsf3`, `__divsf3`) and newlib `sqrtf` live in flash by default; when called inside hot loops with weight streaming in between, they are likely to miss repeatedly. Moving them to IRAM needs linker-script placement (e.g. `*libgcc.a:*sf3.o(.literal .text)` into `.iram.text`) — the Arduino core's ld script already places some libgcc objects in IRAM; check `eagle.app.v6.common.ld.h` in the platform package.

### Gaps
- No ESP8266-specific measurement of cache-miss cost (cycles per 32-byte line at 40/80 MHz QIO/DIO) was found in this session.
- Exact free IRAM of this project's build not checked (read `pio run -v` output or the `.map` file).

## Q4: Software float cost and fixed-point alternatives

### Takeaway
The ESP8266 uses GCC libgcc's hand-written Xtensa assembly soft-float: `__mulsf3` is 4× MUL16U plus ~40 ops for unpack/round/pack, `__addsf3` is shift/align/normalize code, and `__divsf3` is a **bit-serial 23-iteration restoring loop** (no LOOP instruction, no DIV32), and newlib `sqrtf` is a 25-iteration bit-by-bit integer loop plus soft-float rounding checks. Rough costs [estimate]: add/mul ~50-100 cycles, div ~150-250, sqrtf ~300-500. Measured aggregate: Linpack 0.77 MFLOPS (float) at 80 MHz ≈ 100 cycles per flop including loads/loop. Replacing divisions and sqrt with integer formulations (as CMSIS-NN / integer-only inference do) is the big lever, and is legal here if the PC reference is changed identically.

### Cited Findings
- [primary] libgcc `ieee754-sf.S` (GCC 10.3): `__mulsf3` on cores without MUL32_HIGH breaks operands into 16-bit halves and computes 4 partial products with `mul16u` (MUL16 preferred over MULL when present), then adds with carry fix-ups and shifts. — [ieee754-sf.S](https://raw.githubusercontent.com/gcc-mirror/gcc/releases/gcc-10.3.0/libgcc/config/xtensa/ieee754-sf.S)
- [primary] Same file, `__divsf3` (non-FP-DIV path): "Divide one bit at a time for 23 bits" — loop body `slli`, `bltu`, (`addi`, `sub`), `slli`, and without `XCHAL_HAVE_LOOPS` an extra `addi`/`bnez` per iteration. — [ieee754-sf.S](https://raw.githubusercontent.com/gcc-mirror/gcc/releases/gcc-10.3.0/libgcc/config/xtensa/ieee754-sf.S)
- [primary] newlib `ef_sqrt.c` (also in Earle Philhower's newlib-xtensa fork used by the Arduino core): "generate sqrt(x) bit by bit", `while(r!=0)` with r starting at 0x01000000 (25 iterations), then "use floating add to find out rounding direction" (`one-tiny`, `one+tiny` comparisons → extra soft-float calls). — [newlib-xtensa ef_sqrt.c](https://raw.githubusercontent.com/earlephilhower/newlib-xtensa/xtensa-4_0_0-lock-arduino/newlib/libm/math/ef_sqrt.c), [newlib ef_sqrt.c](https://raw.githubusercontent.com/mirror/newlib-cygwin/master/newlib/libm/math/ef_sqrt.c)
- [measured] EmbeddedLinpack: ESP8266 (NodeMCU V3) @ 80 MHz: 0.77 MFLOPS float, 0.46 MFLOPS double; ESP32 @ 160 MHz (hardware FPU): 13.4 / 1.98. — [EmbeddedLinpack](https://github.com/VioletGiraffe/EmbeddedLinpack)
- [measured, snippet only] SparkFun-style SpeedTest on ESP8266 @ 80 MHz: "multiply single float: 0.735 us" (≈59 cycles), "divide double float: 9.997 us". — [Instructables SpeedTest](https://www.instructables.com/SpeedTest-Arduinos-ESP32-8266s-STM32/) (not fetchable; via search snippet)
- [measured, snippet only] Arduino forum benchmark: float loop 431 ms @ 80 MHz vs 216 ms @ 160 MHz (linear scaling). — [Arduino forum benchmark thread](https://forum.arduino.cc/t/benchmark-esp32-esp8266-arduino-due-teensy3-6/325526)
- [prior knowledge, not re-fetched] CMSIS-NN (Lai, Suda, Chandra 2018) — int8/q7 kernels with fixed-point requantization on Cortex-M. — [arXiv:1801.06601](https://arxiv.org/abs/1801.06601)
- [prior knowledge, not re-fetched] Jacob et al. 2018, integer-only inference: real multiplier M = 2^-n · M0 with M0 ∈ [0.5,1) as int32 fixed point, applied with rounding high-mul + rounding shift. — [arXiv:1712.05877](https://arxiv.org/abs/1712.05877)
- [prior knowledge, not re-fetched] I-BERT (Kim et al. 2021): integer-only softmax via second-order polynomial i-exp with range reduction by ln2, integer LayerNorm with iterative integer sqrt (Newton). — [arXiv:2101.01321](https://arxiv.org/abs/2101.01321)

### Inferences
- [estimate] `__divsf3` ≈ 23 iterations × ~6-8 cycles (5-6 ops + taken-branch bubbles) ≈ 140-185 cycles + ~40-60 for unpack/round/pack ≈ 180-250 cycles. Per-element division in absmax quantization (`x / scale`) should be replaced by one reciprocal per row and multiplication — but that is *not* bit-exact vs division in float; exact alternative: integer formulation on both PC and board (e.g. compute scale as int, quantize with `q = (x_fixed * inv_scale_q + round) >> shift`, identical C code on PC).
- [estimate] `__mulsf3`: 4 mul16u + ~35-45 other ops ≈ 45-70 cycles (consistent with the 0.735 µs @80 MHz ≈ 59 cycles snippet). `__addsf3` similar magnitude (≈40-70 cycles, depends on alignment shift and normalization). Plus call overhead (`call0`, arg moves) and, if executing from flash, cache-miss risk.
- [estimate] `sqrtf` via newlib: 25 iterations × ~7-9 cycles ≈ 200 cycles + rounding checks via 2-3 soft-float ops + wrapper (`w_sqrtf` errno check unless `-fno-math-errno`) ≈ 300-500 cycles. Only once per RMSNorm row, so minor unless many rows.
- [estimate] Tens of thousands of float ops per character × ~60-100 cycles ≈ 2-6 M cycles ≈ 12-38 ms of the 208 ms. Value mixing in attention (float mul+add per element) is the largest float consumer; converting probabilities to Q15 / int16 and values to int8 with an int32 accumulator turns it into MUL16S loops (~3-5 cycles/MAC).
- Exact integer replacements suitable for bit-exact PC/board parity (all pure int32 C, identical on both): requant with Q15 or Q31 multiplier + rounding shift (Q31 needs 32×32→64 emulation on LX106 → prefer Q15 multiplier with ≤16-bit operand, 1 MULL); softmax via max-subtract + 2^x LUT (e.g. 256-entry Q15 table indexed by fractional bits, integer part as shift) and integer normalization with one integer division per row (software `__divsi3`, no DIV32 → ~tens-hundreds of cycles, once per row); RMSNorm via Σx² in int32/int64 and integer rsqrt (NSA for initial exponent, 2-3 Newton steps in Q-format, or 256-entry LUT + 1 Newton step). These change the PC reference and the numerics (format/parity decision → Feature per CLAUDE.md threshold).
- `floorf`/`ldexpf` in newlib are bit-manipulation routines (no loops) — cheap-ish (~20-40 cycles est.), but `ldexpf` handles subnormals/overflow paths; an exp polynomial with range reduction can be done fully in integer by constructing the IEEE exponent field directly (`(k+127)<<23`) if staying in float.

### Gaps
- No primary cycle measurement of `__mulsf3`/`__addsf3`/`__divsf3`/`sqrtf` on ESP8266 at 160 MHz found; the 0.735 µs figure is a search snippet only. Recommended: CCOUNT microbenchmark with volatile operands, routines in IRAM vs flash.
- Whether the Arduino core 3.x toolchain links libgcc's asm soft-float unchanged (vs. a custom/faster variant) was not verified in this session.

## Q5: Compiler options and code-generation quality

### Takeaway
No ESP8266-specific measurements comparing -O2/-O3/-Os/-funroll-loops for int8 kernels were found. GCC Xtensa backend facts that matter: CALL0 ABI with 16 registers (spills come early), large constants via L32R from literal pools (one extra load each; literals must lie before the code within 256 KB), no zero-overhead loops so unrolling pays directly.

### Cited Findings
- [primary] `XCHAL_HAVE_L32R 1`, `XCHAL_HAVE_CONST16 0`, `XCHAL_HAVE_ABSOLUTE_LITERALS 1`, `XCHAL_HAVE_WINDOWED 0` (CALL0 ABI), `XCHAL_HAVE_LOOPS 0`. — [core-isa.h](https://raw.githubusercontent.com/espressif/ESP8266_RTOS_SDK/master/components/esp8266/include/xtensa/config/core-isa.h)
- [primary] Project flags: `-O2 -ffp-contract=off -fno-fast-math -fsingle-precision-constant`. — `/home/user/UltraTiny/firmware-nodemcu/platformio.ini`

### Inferences
- [estimate] For the GEMV inner loop, write it so GCC sees 16-bit operands (`int16_t` casts) → `mul16s` instead of `mull`; use `__restrict` on weight/activation pointers so loads can be hoisted; manual ×4 unroll with 4 independent accumulators (avoids load-use and multiply-use stalls); keep loop constants out of the loop (each `movi` of >12-bit constant becomes an `l32r`). Apply `__attribute__((optimize("O3,unroll-loops")))` per function rather than globally to keep flash/IRAM size in check.
- [estimate] `-ffp-contract=off` is a no-op on LX106 (no FMA, no FPU) but harmless; it matters for the PC reference.
- [estimate] `__builtin_expect` has little effect (no branch prediction hardware, `XCHAL_HAVE_PREDICTED_BRANCHES 0`) beyond block layout (fall-through on the likely path avoids the taken-branch penalty).
- Literal-pool loads (`l32r`) from IRAM are fine; from flash code they go through the cache like any instruction fetch. `-mtext-section-literals` places literals in the text section (needed for very large functions); not needed here.

### Gaps
- No published comparison of GCC 10.3 xtensa-lx106 -O2 vs -O3 output quality for int8 loops; must be checked by disassembly (`objdump -d` on the kernel) and CCOUNT timing.

## Q6: 80 vs 160 MHz scaling and overclocking

### Takeaway
Compute scales ~linearly from 80 to 160 MHz for code/data in IRAM/DRAM or cache hits (measured float loop 431 → 216 ms); flash-miss-bound parts scale less because the SPI flash clock does not double. 160 MHz is the official maximum; 320/346 MHz hacks exist, are unofficial, reported unreliable and incompatible with Wi-Fi.

### Cited Findings
- [measured, snippet only] Float benchmark 431 ms @ 80 MHz vs 216 ms @ 160 MHz. — [Arduino forum benchmark thread](https://forum.arduino.cc/t/benchmark-esp32-esp8266-arduino-due-teensy3-6/325526)
- [measured] Logic analyzer: at 160 MHz the toggle period is about half of the 80 MHz value. — [mhightower83 notes, quoting Don Kinzer](https://github.com/mhightower83/Arduino-ESP8266-misc/wiki/Notes,-Misc)
- [primary] Espressif datasheet: Tensilica L106, max clock 160 MHz. — [ESP8266EX datasheet](https://espressif.com/sites/default/files/documentation/0a-esp8266ex_datasheet_en.pdf) (via search snippet)
- [claimed] Overclocking to 346 MHz "may not work reliably"; works only with Wi-Fi disabled; clock-doubling bit `DPORT_BASEADDR[0x14/4] |= 0x01`; one forum member: safest to stay at ~2× (320 MHz) because PLL changes can push flash clock too high. — [Hackaday 2016](https://hackaday.com/2016/11/30/the-esp-a-new-1kb-contender-appears), [esp8266.com p=85145](https://www.esp8266.com/viewtopic.php?p=85145), [esp8266.com p=92245](https://www.esp8266.com/viewtopic.php?p=92245)

### Inferences
- [estimate] Overclocking is not a viable product lever (Wi-Fi off, unstable, out of spec); 160 MHz is the ceiling to plan for.
- [estimate] Because flash/SPI clock is independent of CPU clock, any part of the 208 ms that is cache-miss bound will not halve when going 80→160 MHz; comparing timings at 80 vs 160 MHz is a cheap way to estimate the compute-bound vs flash-bound fraction of the current per-character time.

### Gaps
- No stability data (error rates, temperature) for 320/346 MHz operation found beyond anecdotal forum posts.
