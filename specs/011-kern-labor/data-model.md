# Data Model: Core Lab (Spec 011)

## CoreShape

One candidate at one size (research R2, R3).

| Field | Type | Rule |
|-------|------|------|
| `core` | `T0` \| `T1` \| `G` \| `S` \| `R` | fixed list (FR-005) |
| `size` | `60k` \| `200k` \| `600k` | target 60,000 / 200,000 / 600,000 |
| `d_model`, `n_layers`, `d_ff` | int | layers 2/3/4 by size, `d_ff = 3·d` (± steps of 8) |
| `n_heads`, `ctx_len` | int | T0: 4 heads, ctx 104; T1: head 16, ctx from the arena rule; recurrent: ctx 104 (console limit only) |
| `head` | int | S: 4 heads; R: head size 8; R low rank 16 |
| `vocab` | int | from the topic alphabet (009 v3 with markers) |
| `params` | int | counted, within ±10 % of the target |

Stored in `training/configs/lab/shapes.toml` (generated, committed; keyed `core.size.vocab`).

## LabRun

One training + evaluation (spec Key Entities).

| Field | Notes |
|-------|-------|
| `topic` | `schach` \| `chemie` |
| `task` | `qa` (path A questions) \| `lm` (running text) |
| `core`, `size`, `seed` | seed ∈ {1, 2, 3} |
| `budget` | `1` (config steps) or `0.5` / `2` (second training budget, FR-010) |
| `weights` | `int8` \| `ternary` (FR-020) |
| `status` | `ok` \| `failed` \| `unstable` (failed twice, edge case) |

State: planned → trained (`ckpt.pt`, `run.json`) → evaluated (`result.json`) → committed result.
A failed seed is rerun once with the same seed; a second failure sets `unstable`.

## LabResult (file)

`bench/results/lab/runs/<topic>/<task>/<core>-<size>-s<seed>[-b<budget>][-tern].json`;
format in contracts/lab-result.md. Holds: run identity, shape, `run.json` subset, `costs`,
`float` and `int` KPI blocks (each: the spec 007 KPIs F1–F4 and S1/S2 when measured), the threshold
chosen on validation, saturation count, and for `int` the embedded spec 007 result (items included).

## Costs

Per CoreShape (research R13): `weight_bytes`, `state_bytes`, `arena_bytes`, `macs`,
`flash_bytes_per_char`, `table_lookups`, `float_ops` (by kind), `max_question` (int or
`"state"`), `us_per_char` (`{value, source: board|estimate}` or not measured), eligibility
`{flash, arena, time}` each `ok` / `over` / `pending`.

## BoardResult (file)

`bench/results/lab/board/<date>-<command>.json`; contracts/lab-result.md. Holds board info
(MHz, free heap, firmware commit), the flashed image (UTNY or UTLB identity), and a list of
**KernelBenchmark** entries.

## KernelBenchmark

| Field | Notes |
|-------|-------|
| `name` | e.g. `stage/attn@52`, `split/matvec128_flash`, `matvec/int8/512x128`, `matvec/tern/128x128`, `table/sigmoid`, `float/sigmoid`, `core/G/200k`, `flash/rand32x8` |
| `us_median`, `us_worst`, `reps` | reps ≥ 5 |
| `arena` | bytes the kernel used from the lab arena |
| `checksum` | CRC32 of the output (absent for flash reads) |
| `host_checksum_ok` | filled by the collector against `utlab-host` |

## NgramTable

| Field | Notes |
|-------|-------|
| `size_bytes` | 262,144 / 1,048,576 / 2,097,152 |
| `rows` | size / 32 |
| `orders` | 1–8 |
| `corpus_sha256`, `settings` | FR-018 |
| `sha256` | of the table bytes (identical on rebuild) |

Row layout (32 B): `u16 tag`, 15 × (`u8 symbol`, `u8 count`).

## Gate

| Field | Notes |
|-------|-------|
| `name` | `012`, `013`, `ternary` |
| `conditions` | list of `{id, text, value, limit, state: met | not_met | not_measured}` |
| `verdict` | `go` / `no` / `open` (any condition not measured) |
| `recommendation` | text with cited numbers (FR-022) |

## LabReport

`bench/results/lab/report.md` and `.html`, built from LabResult, BoardResult and the hybrid
results only; sections: time split, core table (per topic/task, eligibility, ties), second budget,
kernels, hybrid gate, sub-bit gate, recommendations, open measurements.
