# Contract: Question Classifier (UTQC v1)

Design B of spec 009 (research R8, R9). Written by `training/src/ultratiny/questions/classifier.py`
(`export`), read by `runtime/src/classifier.c` (`runtime/include/utiny_classifier.h`) and the same
Python module (`Classifier.from_bytes`). Both MUST compute identical classes and margins.

## Placement

Flash `0x110000`–`0x11FFFF` (64 KB), file ≤ 58,982 B, read through a `read(user, off, buf, n)`
callback (4-byte aligned) as the knowledge image. Flash: `make nodemcu-flash-qc QC=models/<name>.utqc`.
Host: `utiny-host --qc <file>`.

## Features

Input: the marked line as text (lexicon.md §3), markers written as `<n0>`, `<k1>`, `<v>`.

1. Words = space-separated parts; digits inside a word become `#` (`29` → `##`).
2. Features, each as bytes with a one-byte type prefix:
   - `W` + word (every word);
   - `B` + word + ` ` + next word (every neighbour pair);
   - `C` + trigram of `^word$` (every trigram; words of markers excluded).
3. `bucket = fnv1a32(feature) & (n_buckets − 1)`; FNV-1a: offset 2166136261, prime 16777619.
4. A feature may occur several times; each occurrence counts.

## Math

Integer only (Constitution II; no float on the board):

```text
acc[d]   = Σ_features E[bucket][d]                          (int32, E int8)
hq[d]    = round_half_away(acc[d] * 64 / n_features)        (integer division, clamp to int16)
logit[c] = Σ_d W[c][d] * hq[d] + bias[c]                    (int32; bias already in these units)
```

`round_half_away(a / n)` = `(2·a + sign(a)·n) / (2·n)` in integer arithmetic (C truncating
division). `class = argmax(logit)` (lowest index on ties); `margin = logit[top1] − logit[top2]`
(int32). The export computes `bias[c] = round(b_float[c] · 64 / (e_scale · w_scale))` and the
threshold in the same units. With no
features (empty line) the class is `text`.

## File layout (little-endian)

| Offset | Type | Field |
|--------|------|-------|
| 0 | char[4] | magic `"UTQC"` |
| 4 | u16 | version `1` |
| 6 | u16 | header_size `64` |
| 8 | char[16] | topic id |
| 24 | u32 | codes_crc (must equal the image's, R3) |
| 28 | u16 | n_buckets (power of two, ≤ 4096) |
| 30 | u16 | dim (≤ 64) |
| 32 | u16 | n_classes (≤ 64) |
| 34 | u16 | reserved 0 |
| 36 | f32 | e_scale (training and display only; never used by the board) |
| 40 | f32 | w_scale (training and display only) |
| 44 | i32 | threshold (margin, int32 logit units) |
| 48 | u32 | payload_size |
| 52 | u32 | payload_crc (CRC-32 of bytes 64 … end) |
| 56 | u32 | data_sha (training data, display) |
| 60 | u32 | header_crc (bytes 0–59) |
| 64 | u8[n_classes] | class → view letter; `0` = `text` (exactly one) — padded to 4 |
| … | i32[n_classes] | bias (int32 logit units) |
| … | i8[n_classes][dim] | W, padded to 4 |
| … | i8[n_buckets][dim] | E |

Status at boot: `OK`, `MISSING` (no magic), `CORRUPT` (version, CRC, sizes), `WRONG_TOPIC` (topic or
codes CRC differ from the image). Only `OK` enables path B.

## Training

PyTorch: `EmbeddingBag(n_buckets, dim, mode="mean")` + `Linear(dim, C)`, cross-entropy, Adam,
seeded; inputs = the marked lines of the generator's training split; labels = view letter or `text`.
Quantisation after training: per-tensor symmetric int8; the export checks that int8 accuracy on the
validation split is within 1 point of float, else it fails. The threshold is chosen on the
validation split (R7). Default: 512 buckets, dim 24.
