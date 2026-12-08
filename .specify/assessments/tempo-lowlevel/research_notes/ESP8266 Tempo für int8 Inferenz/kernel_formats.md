# Matvec kernel formats for tiny NN inference on non-SIMD 32-bit MCUs (ESP8266 / LX106)

Research limits, read these first:
- Web fetches to arxiv.org, ar5iv, uu.diva-portal.org and schaumont.dyn.wpi.edu were blocked in this session (outside allowed network hosts). Only github.com could be fetched in full. Paper findings below therefore come from **search-result abstracts and snippets**, not full-text reads, and per-table numbers from papers could not be checked. To read the full texts, arxiv.org has to be allowed in the session's network settings.
- Labels: **[measured]** = author reports a hardware measurement; **[claimed]** = headline or abstract claim, setup not verified here; **[inference]** = my reasoning, not sourced.
- Almost all published LUT and ternary speedups come from SIMD-capable CPUs (NEON `tbl`, AVX2 `pshufb`) or RISC-V clusters with custom ISA extensions. None of them transfer directly to LX106. I found **no** published int8 vs ternary vs LUT cycle comparison on a Cortex-M0, RV32IM without P, or LX106. The planned lab benchmark is filling a real gap.

Baseline arithmetic for our case [inference]: 570k MACs in 208 ms at 160 MHz is about 33.3M cycles, or **about 58 cycles per MAC**. A register-resident int8 MAC on a scalar core (load, multiply, add) needs a few cycles. Almost all of the current cost is therefore overhead: flash/cache stalls, byte loads, per-element loop overhead and the float row scale. This is the strongest argument that **layout and memory-traffic changes matter more than the arithmetic format**, and that fewer bytes per weight from flash (2-bit or ternary at about 4x fewer bytes than int8) could pay off on bandwidth alone.

## Ternary / binary / 2-bit weight kernels on non-SIMD cores

### Takeaway
On cores without SIMD, ternary weights turn each MAC into a conditional add/sub (or a skip when the weight is 0) and cut weight bytes by 4–5x vs int8. The only Cortex-M0-specific evidence I found (Neuro-C) claims up to 90% lower latency than conventional MLPs, but cycle-level int8 baselines could not be verified. LX106 has no POPC instruction, so popcount-based binary kernels must emulate popcount in software, which weakens the classic BNN XNOR-popcount argument. LX106 does have MULL, MUL16 and NSA/NSAU.

### Cited Findings
- **Neuro-C (Cortex-M0)**: says Cortex-M0 has no SIMD-style hardware support and needs fully software kernels. It runs ternary-weight inference on Cortex-M0-class MCUs without a custom engine and claims "inference latency and program memory usage reduced by up to 90% compared to conventional MLPs with similar accuracy". Against conventional ternary networks it claims better convergence and accuracy with "negligible impact on inference latency". [claimed, abstract only; full text blocked] — [Neuro-C PDF](https://uu.diva-portal.org/smash/get/diva2:2111938/FULLTEXT01.pdf); [DOI](https://doi.org/10.1145/3767295.3769380); [author copy](https://mottola.neslab.it/wp-content/uploads/2025/10/romano26neuroc.pdf)
- Neuro-C also says CMSIS-NN shrinks latency and memory "significantly on a Cortex-M4 core, but yields limited performance on Cortex-M0 devices" — [Neuro-C](https://uu.diva-portal.org/smash/get/diva2:2111938/FULLTEXT01.pdf)
- **xTern (RISC-V)**: ternary kernels give about 67% higher throughput on ternary convolutions than optimized 2-bit kernels. This uses an 8-core RISC-V cluster **with custom ternary ISA extensions**, so it does not transfer to LX106. [measured on their platform/sim] — [xTern arXiv 2405.19065](https://arxiv.org/html/2405.19065); [ResearchGate](https://www.researchgate.net/publication/383341115_xTern_Energy-Efficient_Ternary_Neural_Network_Inference_on_RISC-V-Based_Edge_Systems)
- **FATNN**: claims a ternary inner product up to about 2x faster than prior implementations. Its comparisons are on Qualcomm/Nvidia hardware, not MCUs. [claimed] — [arXiv 2008.05101](https://arxiv.org/pdf/2008.05101)
- **Ultra-compact BNNs on RISC-V**: library reports up to 41–44% fewer clock cycles per inference than an existing BNN implementation in some configurations. The baseline is another BNN, not int8. [measured] — [arXiv 2205.12781](https://arxiv.org/pdf/2205.12781)
- **PULP-NN**: sub-byte QNN kernels, up to 15.5 MACs/cycle int8 and 63x over sequential RV32IMC. This depends on a multicore cluster plus DSP extensions and **does not transfer**. It is useful only as an upper bound: one plain RV32IMC core is far below 1 MAC/cycle. — [PULP-NN](https://cris.unibo.it/retrieve/e1dcb335-17d9-7715-e053-1705fe0a6cc9/Binder1.pdf); [arXiv 1908.11263](https://arxiv.org/pdf/1908.11263.pdf)
- **xTensa LX106 ISA facts (ESP8266 core-isa.h)**: `XCHAL_HAVE_MUL32 1` (MULL, low 32 bits), `XCHAL_HAVE_MUL32_HIGH 0` (no MULUH/MULSH), MUL16 present, `XCHAL_HAVE_NSA 1` (NSA/NSAU present), POPC not enabled. No per-instruction cycle counts were found. — [esp8266/Arduino core-isa.h](https://github.com/esp8266/Arduino/blob/master/libraries/GDBStub/src/xtensa/config/core-isa.h); [cholla.mmto.org xtensa notes](http://cholla.mmto.org/esp8266/xtensa.html); [FastLED issue #119](https://github.com/FastLED/FastLED/issues/119)
- **Survey context**: an MCU quantization survey covers binary/ternary vs INT8 on MCUs (background only) — [arXiv 2508.15008](https://arxiv.org/pdf/2508.15008)

### Inferences
- [inference] **Add/sub-only ternary kernel on LX106**: store each row as two bitmasks (pos, neg), 2 bits per weight; or store sparse index lists of +1 and −1 positions. For each set bit, `acc += x[i]` or `acc -= x[i]`. Without popcount, the natural loop is a bit-test or branch per weight, or `NSAU`-based "find next set bit" iteration, which costs time only for non-zero weights. With about 1/3 zeros typical for absmean ternarization, that saves about a third of the adds.
- [inference] **Branchless ternary trick**: decode 2 bits into w in {-1, 0, +1} and use `acc += (x ^ m) - m` style sign-masking, or a 3-way small table. This avoids MUL entirely, but LX106 single-cycle MULL may make "decode to int and MULL" about as cheap. Benchmark both.
- [inference] **Popcount emulation on LX106** (no POPC): the classic SWAR bit-count is `v - ((v>>1)&0x55555555)`, then 2-bit and 4-bit sums, then either a multiply by `0x01010101` with `>>24` (MULL exists) or shift-adds. That is about 12 ALU ops per 32 bits, or a 256-entry byte table (4 loads + adds per word, table in DRAM/IRAM). Bit-plane activation kernels (xnor/and + popcount over activation bit-planes) need 8 popcounts per weight word for 8-bit activations. On LX106 that is likely **not** competitive with an add/sub ternary kernel for int8 activations. Popcount only wins for binary or low-bit activations.
- [inference] **Bandwidth argument**: int8 = 1 byte/weight; 2-bit/ternary = 0.25 byte/weight (TL2-style 1.67 bit = 0.21 byte). With weights streamed through the flash cache, the miss rate per MAC drops about 4x. If the current 58 cycles/MAC is dominated by cache misses, this alone could give a large fraction of 4x. If it is dominated by loop/ALU overhead, the gain is smaller.

### Gaps
- No published cycle counts for ternary vs int8 on Cortex-M0/M0+, RV32IM, or LX106 in the same table. The Neuro-C baseline is "conventional MLP", and its numeric type (float or int8) is unverified.
- No LX106 instruction latency table (MULL, MUL16, load-use stalls from flash-mapped memory) found.

## Lookup-table matvec (T-MAC, LUT-GEMM, bitnet.cpp TL1/TL2)

### Takeaway
LUT kernels precompute, per input vector, all partial sums of small activation groups (g = 2–4) and replace MACs with table lookups indexed by weight bit patterns plus adds. Published speedups (T-MAC up to 6.6x kernel, about 3.6x average vs llama.cpp; bitnet.cpp 1.37–5.07x ARM, 2.37–6.17x x86) rely on SIMD in-register table lookups (`tbl`/`pshufb`) and are **not** directly transferable to LX106. In scalar form, each lookup is a memory load, and the table-build cost is amortized over many output rows. That makes the approach plausible for matvec with many rows, which fits our case.

### Cited Findings
- **T-MAC mechanism**: transforms low-bit-weight × activation mpGEMM into table lookups indexed by the weight bit pattern (bit-serial, one bit-plane at a time, then shift-and-accumulate across planes, so one kernel covers 1–4 bits). No multiplications, fewer additions. Table built per activation group, example group size 4. Sign-bit symmetry halves the table from 2^g to 2^(g-1) entries. Lookups use `tbl`/`pshuf`. — [T-MAC GitHub](https://github.com/microsoft/T-MAC); [arXiv 2407.00088](https://arxiv.org/abs/2407.00088)
- **T-MAC speed** [measured by authors, SIMD CPUs]: kernel up to 6.6x, average 3.6x vs llama.cpp. BitNet-b1.58-3B: 30 tok/s on 1 core and 71 tok/s on 8 cores (M2 Ultra), 11 tok/s on Raspberry Pi 5. Llama-2-7B W2 single-thread 9.3 tok/s. Jetson AGX Orin W2: 15.62 tok/s at 0.66 J/token vs llama.cpp CPU 7.08 tok/s at 2.12 J/token. Supported formats int1/2/3/4 × int8/fp16/fp32. — [T-MAC GitHub](https://github.com/microsoft/T-MAC); [MSR blog](https://www.microsoft.com/en-us/research/blog/advances-to-low-bit-quantization-enable-llms-on-edge-devices/)
- **bitnet.cpp TL1**: packs 2 ternary weights into a 4-bit index; precomputes 3^2 = 9 activation combinations per pair, 2 bits/weight. **TL2**: 3 weights become a 1-bit sign + 4-bit index, so 5 bits per 3 weights, about 1.67 bits/weight, and 1/6 smaller than TL1 (mirror consolidation: the sign bit covers the negated half of the table). **I2_S**: plain 2-bit packing, described as lossless for ternary. A blog claims TL2 uses groups of 2. That conflicts with the paper; trust the paper. — [Bitnet.cpp paper arXiv 2502.11880](https://arxiv.org/pdf/2502.11880); [1-bit AI Infra arXiv 2410.16144](https://arxiv.org/pdf/2410.16144); [microsoft/BitNet](https://github.com/microsoft/BitNet)
- **bitnet.cpp speed** [measured by authors]: 1.37–5.07x on ARM and 2.37–6.17x on x86 vs full-precision. Energy reduction 55.4–70.0% (ARM) and 71.9–82.2% (x86). Larger models gain more. Small embedding models (270M) gain only 1.32–1.74x. — [microsoft/BitNet](https://github.com/microsoft/BitNet)
- TL1/TL2 do not batch tokens, so prefill cost grows about linearly with N. That is irrelevant for our batch-1 decode. — [RegLUT arXiv 2612.08817](https://arxiv.org/html/2612.08817)
- **LUT-GEMM**: weight-only quantization in binary-coding quantization (BCQ: weight = Σ α_i·b_i, b_i ∈ {−1,+1}). Partial sums over μ-wide activation sub-vectors are precomputed, and binary weight patterns index them. Complexity reduction is about q/μ vs O(mn) (q bits, μ LUT width). Uniform quantization can be rewritten as BCQ. 2.1x lower latency vs OPTQ for OPT-175B 3-bit on GPU. — [arXiv 2206.09557](https://arxiv.org/html/2206.09557v4); [alphaXiv overview](https://alphaxiv.org/overview/2206.09557v4); [code](https://github.com/naver-aics/lut-gemm)
- Hardware follow-ups (LUT Tensor Core, FIGLUT) confirm that software LUT on existing CPUs/GPUs cannot match dedicated LUT hardware. Context only. — [LUT Tensor Core](https://www.microsoft.com/en-us/research/publication/lut-tensor-core-lookup-table-enables-efficient-low-bit-llm-inference-acceleration/); [FIGLUT arXiv 2503.06862](https://arxiv.org/html/2503.06862v1)

### Inferences
- [inference] **Scalar LUT cost model for LX106 (binary/bit-serial, group g)**: table build per input vector = (K/g)·2^(g−1) entries, each built incrementally with 1 add. For g=4 that is 8 entries per 4 activations, about 2 adds per activation, done once per input vector and shared by all rows. Per row: K/g lookups per bit-plane. Each lookup = extract nibble (shift+mask) + indexed load + conditional negate (sign bit) + add. That is about 4–5 ops per 4 weights per plane, so about 1.2 ops/weight for 1-bit and about 2.5 for 2-bit, vs about 3+ ops/weight for a scalar int8 MAC with byte loads. The ratio looks favorable on paper, but the lookups are loads from DRAM. LX106 DRAM loads are single-cycle if not stalled. This needs measurement.
- [inference] **Table RAM**: int16 entries, g=4, sign-folded: K/4 · 8 · 2 B = 4K bytes per input vector. For K = 256 that is 1 KB; K = 512 is 2 KB. For a TL1-style ternary pair table (9 entries, or 5 with sign folding) with int16: K/2 · 9 · 2 = 9K bytes (K=256 gives 2.3 KB). Tables fit a small arena easily but must be rebuilt for every new activation vector, i.e. every layer of every token. Amortization requires rows ≫ g-ish. For a 256×256 layer, build ≈ 512 adds vs 65k weights, which is negligible.
- [inference] Using int8 tables (T-MAC quantizes tables) halves RAM but risks accumulation error. Int16 is safer for int8 activations with g ≤ 4 (sum of 4 int8 fits in 10 bits).
- [inference] TL2's 1.67 bit/weight packing (3 ternary weights in 5 bits, 27 states → 4-bit index + sign) is the densest practical ternary flash format. Decoding 5-bit fields across word boundaries on a scalar core costs shifts. Base-3 packing of 5 trits/byte (243 < 256, 1.6 bit) with a 256-entry decode or LUT index is an alternative.

### Gaps
- No published LUT-matvec results on any non-SIMD MCU. All T-MAC/bitnet.cpp numbers rely on vector table-lookup instructions.
- Table-build vs lookup cycle split for scalar code not found.

## SWAR tricks for int8/int4 dot products on plain 32-bit ALUs

### Takeaway
I found no peer-reviewed MCU source for "two int8 products in one 32-bit multiply". The documented version of the trick is Xilinx DSP48E2 packing (two int8 operands sharing a third operand in a 27×18 multiplier, with correction). On LX106 MULL returns only the low 32 bits (no MULUH/MULSH), which limits packing to products whose sum fits in 32 bits. The packed-add SWAR approach (several narrow accumulators in one 32-bit register) is simpler and more promising.

### Cited Findings
- Xilinx WP487/INT8 optimization: two INT8 operands packed into the 27-bit port are multiplied by one shared INT8 operand in the 18-bit port, giving two products per DSP. This needs a sign-correction term. — [Edge AI Vision / Xilinx](https://www.edge-ai-vision.com/2016/11/deep-learning-with-int8-optimization-on-xilinx-devices/); [AMD WP487](https://docs.amd.com/api/khub/documents/Wr7TqDp2Zv68IugmRp9hwg/content)
- Accumulator overflow is the constraint: int8×int8 = 16-bit, and hundreds of accumulations overflow 16-bit lanes. — [ecrionix FPGA notes](https://ecrionix.org/fpga-neural-network/day-02/)
- **Software-only MCU work**: "Variable Precision Multiplication for Software-Based Neural Networks" (HPEC 2020, Schaumont group) targets a small MCU using **bit-sliced matrix multiplication**, purely software. Details and speedups could not be read (host blocked). — [HPEC 2020 PDF](https://schaumont.dyn.wpi.edu/schaum/pdf/papers/2020hpec.pdf)
- Asymmetric bit-width packed matmul (related packing ideas) — [arXiv 2008.00638](https://arxiv.org/pdf/2008.00638)
- LX106 has MULL (low 32 bits) and MUL16 but no high-word multiply — [core-isa.h](https://github.com/esp8266/Arduino/blob/master/libraries/GDBStub/src/xtensa/config/core-isa.h)

### Inferences
- [inference] **Shared-activation packing on LX106**: if one activation x (int8) multiplies two weights from two rows, pack W = w1 + (w2 << 16) using offset-binary/unsigned weights to avoid sign borrow. `MULL(W, x)` then gives w1·x in the low 16 bits and w2·x in the high 16 bits. Accumulating packed products is possible only for a few steps before a 16-bit lane overflows (|w·x| ≤ 16384, so 1–2 accumulations for signed int8; more for 4-bit or 2-bit weights). With 2-bit weights (|w| ≤ 2) and int8 x, |w·x| ≤ 256, so you can accumulate about 64 products in a 16-bit lane before spilling. **SWAR packing pays off more with low-bit weights than with int8.**
- [inference] **Packed-add SWAR for ternary**: with sign-masked activations, keep two 16-bit accumulators per 32-bit register (pos-sum and neg-sum, or two rows). Spill every N steps. This halves add count.
- [inference] Bias correction: with offset encoding w' = w + 128, Σ w·x = Σ w'·x − 128·Σx. Σx is computed once per input vector and shared by all rows (the same trick as zero-point handling in CMSIS-NN/TFLM).

### Gaps
- No measured SWAR-multiply speedups on any MCU found. This is a good lab candidate, but expect modest gains for int8 weights.

## Weight layout tricks (interleaving, multi-row, blocking, sparsity)

### Takeaway
No MCU paper with numbers for this exact (flash-cache-streamed matvec) setting was found. CMSIS-NN's Cortex-M0/M3 path is pure C, so even Arm's library has no special non-DSP kernel. Layout work (32-bit aligned weight loads, multi-row processing to reuse each loaded activation, sequential flash access) is the lowest-risk lever given the 58 cycles/MAC baseline.

### Cited Findings
- CMSIS-NN: "There is always a pure C implementation for an operator. This is used for processors like Arm Cortex-M0 or Cortex-M3". The Ambiq fork says the same. — [ARM-software/CMSIS-NN](https://github.com/ARM-software/CMSIS-NN); [AmbiqAI/ns-cmsis-nn](https://github.com/AmbiqAI/ns-cmsis-nn)
- The original CMSIS-NN paper targets cores with SIMD 16-bit MAC (SMLAD) and reports a 4.6x runtime / 4.9x energy improvement on M7-class parts. These numbers do not transfer. — [arXiv 1801.06601](https://arxiv.org/pdf/1801.06601v1)
- TFLite Micro on RP2040 (Cortex-M0+) with CMSIS-NN is faster than the alternatives for int8 LeNet-5 but not for float. — [Deep Microcompression arXiv 2609.05081](https://arxiv.org/html/2609.05081)
- Deep Microcompression combines structured pruning and bit-packed quantization for MCUs (RP2040). The exact speed numbers could not be read. — [arXiv 2609.05081](https://arxiv.org/pdf/2609.05081)
- RegLUT: register-blocked lookup for batched ternary inference on edge CPUs (a register-blocking idea for LUT kernels). — [arXiv 2612.08817](https://arxiv.org/html/2612.08817)

### Inferences
- [inference] **Row interleaving**: store 4 rows' int8 weights interleaved (w0[k], w1[k], w2[k], w3[k]) so one aligned 32-bit `l32i` from flash feeds 4 accumulators with the same x[k]. This cuts loads of x by 4x and makes weight loads word-aligned. Flash-mapped memory on ESP8266 requires 32-bit aligned access, so byte loads from flash are either illegal or emulated through exception handlers. Check how the current kernel reads weights. If it uses byte access via an exception handler or `pgm_read_byte`, that alone could explain much of the 58 cycles/MAC.
- [inference] **Blocking**: process R rows at a time with the activation vector in DRAM/registers. Weights are read strictly sequentially, which is good for cache line prefetch. Choose R so accumulators stay in registers (LX106 has 16 visible ARs in the call0 ABI; about 4–8 accumulators are realistic).
- [inference] **Sparsity**: ternary weights give about 30–50% zeros for free. Index-list or run-length formats skip them, but irregular access costs on a scalar core. Structured (block) pruning, which skips whole 4- or 8-weight blocks, is cheaper to exploit than unstructured sparsity.
- [inference] Move the per-row float scale out of the inner loop. Accumulate in int32 and apply the scale once per row, ideally as a fixed-point multiplier (no FPU, so soft-float costs tens to hundreds of cycles). This is likely already done, but verify.

### Gaps
- No published cycle numbers for interleaved vs plain layouts on a flash-XIP MCU.

## Accuracy cost of ternary / 2-bit for very small (char-level) LMs

### Takeaway
Ternary weights at small scale need quantization-aware training from scratch (post-training ternarization is not what BitNet does). Small-model work reports that roughly **2x hidden width** is needed for 1.58-bit to match 16-bit. Char-level and tiny-LM evidence (personal repos) shows modest but non-zero loss: TinyStories 15.7M ternary PPL 3.82 vs bf16 3.42, about +0.11 nats/token. For a tiny UTKI-sized model, expect a measurable quality drop unless width grows, which eats part of the memory gain (2x width is about 4x params, still about 1/2 the bytes of int8 at 2 bit, but 4x the MACs).

### Cited Findings
- **BitNet b1.58 Reloaded** (Nielsen & Schneider-Kamp, 2024): 1.58-bit QAT on models from 100K to 48M params. A 1.58-bit network needs roughly **double the hidden size** to match 16-bit. Proposes a median-based (absmedian) quantization variant. Also notes that the original BitNet b1.58 reported parity with 16-bit only above about 3B params when trained from scratch. [measured by authors; abstract] — [arXiv 2407.09527](https://arxiv.org/html/2407.09527v1); [PDF](https://arxiv.org/pdf/2407.09527)
- **When are 1.58 bits enough?** (Nielsen et al.): 1.58-bit matches 16/32-bit across tested settings. MLPs and encoder-decoder models sometimes slightly outperform (regularization effect). Encoder-only models need larger hidden size. — [arXiv 2411.05882](https://arxiv.org/html/2411.05882v1); [SciTePress](https://scitepress.org/Papers/2025/133824/133824.pdf)
- **BitNet b1.58 2B4T**: 2B native ternary model on par with full-precision open models of similar size. Large-scale context only. — [arXiv 2504.12285](https://arxiv.org/html/2504.12285v1)
- **trit (community, TinyStoriesV2)**: 15.7M params (8 layers, width 384), QAT. Ternary PPL **3.82 vs bf16 3.42** (about +0.113 nats/token). Ternary training is slower per token because of re-quantization in each forward pass. Ships packed ternary kernels in Rust/WASM (4.6 MB model). [measured, unreviewed] — [AutumnTrace/trit](https://github.com/AutumnTrace/trit)
- **TernaryAI (community, char-level TinyShakespeare)**: 3.25M-param ternary model, absmean, loss 1.500. Smaller train/val gap than the full-precision baseline. FP loss is not given in the snippet. [measured, unreviewed] — [Vedant-Sood/TernaryAI](https://github.com/Vedant-Sood/TernaryAI)
- **TernaryLM** (132M, native ternary): val PPL 58.42 on TinyStories vs TinyStories-33M 62.40. Its own FP baseline reaches 28.25 but overfits, so the comparison is muddy. [claimed, preprint] — [arXiv 2602.07374](https://arxiv.org/html/2602.07374v2)
- **TernaryLLM**: 1.58 average bits beats prior 2-bit QAT methods on LLaMA-scale models. Not tiny. — [arXiv 2406.07177](https://arxiv.org/html/2406.07177)
- BitNet b1.58 uses QAT from scratch: weights are constrained to {−1,0,+1} via absmean during training, with 8-bit activations (absmax per token). — [emergentmind summary](https://www.emergentmind.com/topics/bitnet-b1-58-model); [arXiv 2407.09527](https://arxiv.org/html/2407.09527v1)

### Inferences
- [inference] For a sub-1M-param char-level model, expect the ternary penalty to be **larger** than at 15M (the trend is that quantization gaps shrink with scale). Plan QAT plus a width sweep, not post-training ternarization. 2-bit (4 levels, e.g. {−2,−1,1,2}·α or uniform) via QAT is a middle ground with less loss than ternary at the same 2-bit storage cost, if the kernel uses 2-bit packing anyway.
- [inference] Bandwidth vs MACs trade-off: if 2x width is needed for parity, MACs go up 4x while bytes go down only 2x vs int8. A ternary model is a net win only if the kernel is bandwidth-bound or the per-MAC cost of add/sub is ≤ about 1/4 of the int8 MAC cost. At equal width (accepting quality loss), bytes drop 4x and MACs stay the same.

### Gaps
- No peer-reviewed char-level ternary result below 10M params with an FP baseline in the same table. The best evidence is community repos.

## Existing MCU frameworks with low-bit kernels and cycle counts

### Takeaway
Mainstream MCU frameworks (CMSIS-NN/TFLM, TinyEngine/MCUNet) are int8-centric. Their speed comes from SIMD/DSP on M4/M7; on M0/M3 they fall back to plain C. Sub-byte or ternary kernels exist in research libraries (PULP-NN, xTern, Neuro-C, BNN-RISC-V), but on hardware with extensions or with unverified baselines. No framework publishes cycles/MAC for int8 FC on Cortex-M0.

### Cited Findings
- CMSIS-NN: pure-C fallback on M0/M3. No published M0 cycles/MAC found. — [ARM-software/CMSIS-NN](https://github.com/ARM-software/CMSIS-NN); [CMSIS-NN docs](https://arm-software.github.io/CMSIS_6/latest/NN/index.html)
- Not comparable: an Ambiq FC f32 example, 1024→12, 12,288 MACs, 20,077 cycles = 1.6 cyc/MAC on an Apollo (M4F/M55-class) core — [ns-cmsis-nn issue #417](https://github.com/AmbiqAI/ns-cmsis-nn/issues/417)
- PULP-NN: sub-byte kernels; large cycle reductions vs CMSIS-NN on STM32L4/H7 (SIMD cores) — [arXiv 1908.11263](https://arxiv.org/pdf/1908.11263.pdf)
- Neuro-C: ternary on Cortex-M0, up to 90% latency reduction vs conventional MLPs [claimed] — [Neuro-C](https://doi.org/10.1145/3767295.3769380)
- Benchmark surveys of TinyML platforms and compilers (context, not re-read here) — [TinyML Platforms Benchmarking arXiv 2112.01319](https://arxiv.org/pdf/2112.01319); [Compiler Toolchains arXiv 2104.04576](https://arxiv.org/pdf/2104.04576)

### Inferences
- [inference] Because no published non-SIMD baseline exists, the lab's own measurements on LX106 will be the primary evidence. Suggested ordering by expected value: (1) aligned 32-bit weight loads plus 4-row interleave on the int8 kernel (no accuracy cost); (2) a 2-bit/ternary add/sub kernel with the same interleave (bandwidth 4x lower; needs QAT); (3) a scalar LUT kernel with g=4 and int16 tables (only worthwhile if (2) is ALU-bound rather than bandwidth-bound); (4) SWAR packed-multiply, mainly as an add-on for low-bit weights.

### Gaps
- TinyEngine/MCUNet, NNoM, uTensor and X-CUBE-AI were not covered by the searches. Within the tool-call budget I found no published low-bit or non-SIMD cycle counts for them. X-CUBE-AI's 1-bit support (STM32, M4/M7) is known from vendor docs but was not verified here.
