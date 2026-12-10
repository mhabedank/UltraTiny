# Contract: `ut lab` commands and make targets

All commands run from `training/` with `uv run ut lab …`. Exit 0 on success, 1 on a failed check,
2 on bad input. Nothing here names a topic in code; topics come from configs.

## `ut lab shapes [--vocab N …] [--write]`

Prints the shape table (core × size → shape, params, deviation) for the given vocabulary sizes;
`--write` updates `configs/lab/shapes.toml`. Fails if a shape misses ±10 %.

## `ut lab run --config configs/lab/<topic>.toml --core C --size S --seed N [options]`

One LabRun end to end: data (cached per topic and seed under `runs/lab/<topic>/data-s<seed>`),
training, threshold on validation (`qa`), float and int evaluation, costs, result file.

| Option | Default | Meaning |
|--------|---------|---------|
| `--task qa\|lm` | from config | question task (path A) or running text |
| `--budget F` | 1 | multiply training steps (second budget: 0.5 or 2) |
| `--weights int8\|ternary` | int8 | ternary needs the kernel gate (R12) |
| `--force-gate` | off | tests only; recorded in the result |
| `--device cpu\|cuda\|auto` | auto | |
| `--steps N` | config | override (smoke runs) |
| `--eval-limit N` | none | evaluate only N items per set (smoke) |
| `--out DIR` | `runs/lab/…` | model directory |
| `--results DIR` | `../bench/results/lab/runs` | result root |

## `ut lab sweep --config … [--cores …] [--sizes …] [--seeds 1,2,3] [--jobs N]`

Runs `run` for the product of the lists, skipping cells whose result file exists (resume).

## `ut lab hybrid --config configs/lab/lm.toml --core C [--size 200k] [--seeds 1,2,3] [--sizes 0.25,1,2] [--steps N]`

Needs the `lm` runs of the core (G, S or R) at `--size`. Builds the n-gram tables in memory from the
training part of the corpus (SHA-256 recorded), trains the mixer per seed and table size, measures S1 (topic half) for core, PPM and mix, writes
`bench/results/lab/hybrid/<core>.json`.

## `ut lab export --run DIR --out FILE.utlb [--golden FILE.txt]`

Writes the lab weight image of a G/S/R run (contracts/lab-image.md) and optionally golden logits
for the C parity test. `--random --core C --size S --vocab N --seed K` writes an image with random
weights (timing only).

## `ut lab report [--results ../bench/results/lab] [--check]`

Builds `report.md` and `report.html`. `--check` rebuilds in memory and fails if the committed files
differ (CI).

## Make targets (repo root)

| Target | Does |
|--------|------|
| `make lab-smoke` | tiny shapes, 50 steps, one core each, chess; CI |
| `make lab-host` | builds `utlab-host`, runs CTest `lab_*` |
| `make nodemcu-lab-build` | `pio run -e nodemcu-lab` |
| `make nodemcu-lab-flash PORT=…` | flashes the measuring firmware |
| `make nodemcu-lab-flash-image IMAGE=… PORT=…` | writes a UTLB image to the model area |
| `make nodemcu-restore PORT=…` | product firmware + `NODEMCU_MODEL` back (FR-002) |

## `tools/lab_board.py`

`uv run python ../tools/lab_board.py --port /dev/ttyUSB0 <command> [--image FILE] [--out DIR]`
with `command` ∈ `info`, `profile`, `split`, `kernels`, `cores`, `flash`, `all`. Sends the command,
collects JSON lines, compares checksums with `utlab-host` (path via `--host-exe`, default
`../build/utlab-host`), writes `bench/results/lab/board/<date>-<command>.json`. On a lost
connection it resends from the next benchmark and marks the lost one `not_measured`.
