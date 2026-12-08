# Contract: UTLB lab weight image (lab only, not a product format)

Little-endian, every section 4-byte aligned (the ESP8266 maps flash for aligned 32-bit loads only).
Written by `ut lab export`, read in place by `runtime/lab/utlab_cores.c` from the model area.

## Header (64 bytes)

| Offset | Type | Field |
|--------|------|-------|
| 0 | `char[4]` | magic `UTLB` |
| 4 | `u16` | version = 1 |
| 6 | `u8` | core: 1 = G, 2 = S, 3 = R |
| 7 | `u8` | flags (bit 0: random weights) |
| 8 | `u16` | vocab |
| 10 | `u16` | d_model |
| 12 | `u16` | n_layers |
| 14 | `u16` | d_ff |
| 16 | `u16` | head (S: heads; R: head size) |
| 18 | `u16` | rank (R low rank; else 0) |
| 20 | `u32` | params |
| 24 | `u32` | arena bytes needed by one step |
| 28 | `u32` | offset of the tensor table |
| 32 | `u32` | number of tensors |
| 36 | `u32` | offset of the matvec test section (0 = none) |
| 40 | `u32` | total size |
| 44 | `u32` | CRC32 of bytes 64 … size |
| 48 | `f32` | norm eps |
| 52 | 12 bytes | reserved (0) |

## Tensor table

Per tensor, 16 bytes: `u32 offset_q`, `u32 offset_scale`, `u16 rows`, `u16 cols`, `u32 kind`
(0 = int8 rows + f32 scale per row, 1 = f32 vector, e.g. norm gains, token-shift mix).
Tensor order is the step order listed per core in `runtime/lab/utlab.h` and `lab/export.py`
(the same list in both, checked by the parity test).

## Matvec test section

For the kernel benchmarks (R11): for each of 128 × 128 and 512 × 128: int8 rows + scales,
2-bit packed rows (16 per `u32`), ternary bit planes (`plus`, `minus`, 32 per `u32` each), all
derived from the same float matrix (seeded), so all kernels compute on the same parameter count.

## Tables and test section

Tensors 0 and 1 are the σ and tanh tables (kind F32, 256 entries, `lut[i] = f((i − 128) / 16)`),
tensor 2 the embedding/head, then the layers, last the final norm (order in `export.tensor_order`).

Test section at `test_off`: `u32 n_mats`, `u32 off_x` (f32 input, 128 values), then per matrix 8 × u32:
`rows, cols, off_int8, off_scale8, off_bit2, off_scale2, off_tern, off_scale_tern`. bit2: 16 codes per
u32, code → level {−2, −1, +1, +2}, scale = max|row| / 2. Ternary: per 32 columns two u32 (`plus`,
`minus`), scale = mean|row|. All from one seeded float matrix.

## Golden file (text, host test only)

`UTLB-GOLDEN 1 <steps> <vocab>`, then one line per step: the token, then the logits after it as
`vocab` hex words (float32 bit patterns) from the Python int stepper. `utlab-host … golden` must match
bit for bit. `lab_kernels_expected.txt`: one line `<bench> <crc32>` per kernel/table/core benchmark,
computed by `export.expected_checksums`.
