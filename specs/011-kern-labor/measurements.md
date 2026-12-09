# Measurements: 011-kern-labor

Host values from the development container (4 CPU cores, Linux x86-64, gcc, PyTorch 2.15 CPU),
2026-12-08. 🔌 = needs the owner's NodeMCU, 🖥️ = needs the Spark. The lab report
[`bench/results/lab/report.md`](../../bench/results/lab/report.md) is the summary; this file says
what ran where and what is still open.

## Code and tests

| Check | Result |
|-------|--------|
| `pytest -q tests/test_lab_*.py` | 53 passed (shapes, cores, export, n-gram, gates/report, smoke run per core, ternary gate) |
| Float stepper vs PyTorch forward (G, S, R at 60K) | max. difference ≤ 8.4e-7 per logit |
| Int stepper vs float (G, S, R at 60K, random weights) | max. difference 0.042–0.048 per logit (scale ≈ 1.5) |
| CTest `lab_cores_{G,S,R}` (C step vs Python int stepper, 40 tokens) | bit-exact, also in the alignment-checked build |
| CTest `lab_kernels` (int8/bit2/tern/LUT matvec, σ/tanh tables, G step checksums vs Python) | 12 of 12 checksums equal |
| Whole CTest | 38 of 38 |
| `pio run -e nodemcu-lab` | builds (after allowing the PlatformIO registry in the environment): RAM 85.7 % (70,168 B), flash 79.5 %; product env unchanged (RAM 94.5 %) |

## Shapes (vocabulary 98, chess path A)

`uv run ut lab shapes --vocab 98`; committed in `training/configs/lab/shapes.toml`.

| Size | T0 | T1 | G | S | R |
|------|----|----|---|---|---|
| 60K | 2 × 48, ff 176, 55,248 | 2 × 48 (head 8), ff 192, ctx 44, 54,672 | 2 × 56, ff 168, 62,216 | 2 × 48, ff 144, 60,240 | 2 × 48, ff 144, 57,936 |
| 200K | 3 × 80, ff 248, 183,760 | 3 × 80 (head 8), ff 264, ctx 78, 183,600 | 3 × 88, ff 264, 218,328 | 3 × 80, ff 200, 219,600 | 3 × 80, ff 240, 217,680 |
| 600K | 4 × 128, ff 384, 584,064 | 4 × 128 (head 8), ff 384, ctx 104, 559,488 | 4 × 128, ff 384, 603,520 | 4 × 112, ff 312, 592,592 | 4 × 112, ff 336, 546,000 |

Arena (B): T0 9,424 / 18,832 / 35,536; T1 4,688 / 9,360 / 15,360; G 2,416 / 3,920 / 6,032;
S 3,088 / 5,840 / 9,360; R 6,672 / 13,968 / 23,824. Finding: at 60K and 200K the arena rule
"T1 ≤ ½ T0" forces T1's context to 44 and 78 characters (questions up to 10 and 44 characters);
only at 600K does a head of 8 keep the full context of 104.

## Training time (CPU, 4 threads, chess, 6,000 + 600 QAT steps)

| Run | Wall time |
|-----|-----------|
| T0 200K seed 1 | 524 s |
| G 200K seed 1 | 790 s |
| T1 200K seed 1 | 979 s (shared CPU) |
| S 200K seed 1 | 1,930 s |
| R 200K seed 1 | 2,866 s (misses SC-009: the RWKV state loop runs in Python) |

Spark (GB10, Docker `ultratiny-train`, 33,000 steps, chemistry 200K, 5 runs in parallel):
T0 4,719 s, T1 5,026 s, G 9,979 s, S 16,434 s, R 17,302 s. The recurrent cores are
launch-bound on the GPU (one small kernel per time step).

## Results so far (seed 1, int simulation)

| Core | Chess 200K F1 / F3 / F4 | Chemistry 200K F1 / F3 / F4 / F8 / F9 | Arena (chem.) |
|------|------------------------|----------------------------------------|---------------|
| T0 | 78.0 / 71.4 / 4.9 | 80.9 / 71.4 / 7.8 / 79.9 / 65.2 | 18,800 B |
| T1 | 61.0 / 71.4 / 4.9 (7 questions too long) | 70.4 / 56.2 / 12.5 / 71.1 / 51.5 (95 too long) | 9,328 B |
| G | 70.7 / 100 / 0.0 | 83.3 / 76.2 / 5.4 / 81.9 / 66.7 | 3,856 B |
| S | 80.5 / 100 / 2.4 | 80.2 / 72.4 / 5.4 / 83.9 / 66.7 | 6,864 B |
| R | 70.7 / 85.7 / 4.9 (float 73.2) | 82.1 / 81.0 / 2.3 / 87.2 / 71.2 | 15,504 B |

Chess has 41 unseen and 7 off-topic questions (one question = 2.4 / 14 points), chemistry 257 and
105: chemistry decides (owner decision 2026-12-09), chess is a cross-check.

## Board (NodeMCU, 160 MHz, measuring firmware `nodemcu-lab`, 2026-12-09)

Stage profile of today's model shape (`models/nodemcu.utny`, 4 × 128, ctx 104), median of 5:

| Position | embed | norm | qkv | attn | wo | ffn | head | total | stages / total |
|----------|-------|------|-----|------|----|-----|------|-------|----------------|
| 2 | 0.3 | 4.0 | 24.4 | 5.0 | 16.2 | 86.0 | 3.1 | 139.1 ms | 100.0 % |
| 52 | 0.3 | 4.0 | 24.5 | 66.9 | 16.3 | 86.1 | 3.1 | 201.3 ms | 100.0 % |
| 104 | 0.3 | 4.0 | 24.6 | 130.7 | 16.3 | 86.3 | 3.1 | 265.4 ms | 100.0 % |

Split at position 52 (method corrected, research R10): flash wait 33.5 %, int8 MAC 20.7 %,
attention 33.2 %, quantization 8.0 %, rescale 2.4 %, norms 2.0 %. Finding: a 128 × 128 matvec stays
in the flash cache (flash 1,377 µs, RAM 1,219 µs), so the first method (flash − RAM per byte)
underestimated the flash share; the model's matvec stages stream 600 KB per character at
~223 ns per weight against 73 ns from the cache.

Kernels (same parameter count, µs, checksums equal to the host build):

| Matrix | int8 | 2-bit | ternary | LUT |
|--------|------|-------|---------|-----|
| 128 × 128 (in cache) | 1,375 | 2,860 | 1,293 | 1,265 |
| 512 × 128 (streamed) | 13,844 | 11,441 | 5,150 (2.7×) | 4,473 (3.1×) |

σ/tanh: table 3.5 µs, software float 14.7 / 15.7 µs per value (4.2×); table error ≤ 0.0078 (σ),
≤ 0.031 (tanh).

Candidate steps (random weights, read in place from the model area; checksums equal to the Python
int stepper on the same image):

| Core | 200K | 600K |
|------|------|------|
| G | 57.9 ms (17.3 chars/s) | 145.7 ms (6.9 chars/s) |
| S | 62.7 ms (15.9) | 152.1 ms (6.6) |
| R | 74.8 ms (13.4) | 165.6 ms (6.0) |
| T0 (today, product firmware shape) | – | 201.3 ms at position 52 (5.0), 265.4 ms at 104 (3.8) |

Flash random reads: 8 × 32 bytes per character from 0x120000–0x2FFFFF take 83 µs (median of 50,
worst 122 µs), 0.06 % of G's 146 ms per character at 600K (gate for spec 013: < 5 %). The first
run failed because the upper bound 0x500000 was a mapped address; the free flash is
0x120000–0x2FFFFF (1.875 MB, file system from 0x300000). Consequence for spec 013: a 2 MB table
does not fit next to the file system; 0.25 and 1 MB do.

After the lab session the product firmware and `chemie-nodemcu` were flashed back
(`make nodemcu-restore`); the knowledge image was never written.

## Hybrid pre-experiment, smoke

Corpus (R7): 999,949 characters, 13,768 lines, no line overlapping the S1 text by 40 characters;
5 % held out for the mixer. n-gram table build: 0.4 / 0.8 / 0.9 s for 0.25 / 1 / 2 MB, identical
bytes on rebuild; 7.99 row reads per character on S1 text (8 once the history is 8 tokens long).

## Open

- 🖥️ Chemistry 600K seed 1 (running), then seeds 2–3 for the two best and T0 and the second budget.
- Lab images from `ut lab export --random` differ between Mac and Linux (torch random numbers);
  board checksums were compared on the Mac against the Python int stepper of the same image.
- S3 rating of the two best candidates per size (spec 007 rating sheet).
