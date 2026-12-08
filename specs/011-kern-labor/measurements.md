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
| `pio run -e nodemcu-lab` | not built here: the PlatformIO registry is blocked by this container's network policy (HTTP 403); CI builds it (`firmware-nodemcu` job) |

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

## Hybrid pre-experiment, smoke

Corpus (R7): 999,949 characters, 13,768 lines, no line overlapping the S1 text by 40 characters;
5 % held out for the mixer. n-gram table build: 0.4 / 0.8 / 0.9 s for 0.25 / 1 / 2 MB, identical
bytes on rebuild; 7.99 row reads per character on S1 text (8 once the history is 8 tokens long).

## Open

- 🔌 `lab_board.py profile`, `split` with the product model; `kernels`, `cores` for G/S/R at 200K
  and 600K (lab images from `ut lab export --random`), `flash`; T1 board speed through spec 007 board
  mode. Until then, time eligibility of every candidate is "offen (Zeit)" and the sub-bit and 013
  gates are open.
- 🖥️ Chemistry path-A sweep (`configs/lab/chemie.toml --device cuda`).
- S3 rating of the two best candidates per size (spec 007 rating sheet).
