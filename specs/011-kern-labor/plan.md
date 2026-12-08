# Implementation Plan: Core Lab (choose the model core before building it)

**Branch**: `claude/spec-011-kern-labor` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/011-kern-labor/spec.md`

## Summary

A lab, not a product. On the PC, five candidate cores (T0 today's transformer, T1 slim
transformer, G minGRU, S sLSTM with sigmoid gates, R RWKV-7 style with head 8; research R2) are
trained at 60K/200K/600K parameters with 3 seeds on the chess question task (path A of spec 009)
and, at 200K, on running chemistry text. Each is evaluated in float and in an integer simulation
that mirrors the board conventions of `reference.py` plus sigmoid/tanh tables (R5), through the
existing console reference and the spec 007 benchmark (R6). A hybrid pre-experiment mixes the LM
cores with a hashed 8-order n-gram/PPM table of 0.25/1/2 MB through a 243-parameter gate (R8). On
the board, a separate measuring firmware (`nodemcu-lab`) times the stage profile of today's model
and splits it into flash/MAC/float/rest (R10), runs one step of G/S/R from a lab weight image in
the model area, the int8/2-bit/ternary/LUT matvec kernels, the sigmoid table and random 32-byte
flash reads (R9, R11), with host-identical checksums. A report built only from committed result
files applies the gates of FR-017, FR-020 and FR-022 and writes the recommendation. Ternary
training exists behind the kernel gate (R12).

## Technical Context

**Language/Version**:
- Lab, training, simulation, report: Python 3.11+ (`training/src/ultratiny/lab/`, `tools/`)
- Lab kernels: C11 (`runtime/lab/`), same float flags as the runtime
- Measuring firmware: Arduino core for the ESP8266 (PlatformIO `espressif8266@4.2.1`), env
  `nodemcu-lab`, C++ glue only

**Primary Dependencies**: PyTorch, NumPy (already used); no new dependency. pyserial for the
collector (already a dev dependency).

**Storage**:
- Configs `training/configs/lab/{schach,chemie,lm,smoke}.toml`, shape table
  `training/configs/lab/shapes.toml`
- Results `bench/results/lab/runs/…/*.json`, `bench/results/lab/board/*.json`, report
  `bench/results/lab/report.{md,html}` (committed); trained models and n-gram tables under
  `training/runs/lab/` (not committed)
- Lab weight image `*.utlb` (contracts/lab-image.md), flashed to the model area for story 3 only

**Testing**:
- pytest: shapes ±10 %, each core's float stepper equals its PyTorch forward (last position),
  int stepper conventions (table index, rounding), StepRef + Answerer on a tiny core, n-gram build
  determinism and PPM normalisation, mixer parameter count < 1,000, gate rules on synthetic
  results, report determinism, ternary fake-quant values in {−1, 0, +1}, ternary gate refusal
- CTest: `lab_kernels` (checksums of every kernel against a committed fixture),
  `lab_cores` (C step of G/S/R vs Python golden logits from a fixture image, bit-exact)
- Firmware: `pio run -e nodemcu-lab` builds; default env unchanged
- Board: `tools/lab_board.py` with the owner's NodeMCU

**Target Platform**: NodeMCU v2 (ESP8266, 160 MHz, no FPU, 4 MB flash); host Linux; DGX Spark for
chemistry `qa` runs.

**Project Type**: embedded ML project; this feature adds a measuring lab beside the product.

**Performance Goals**: one chess `qa` run at one size and seed < 30 min on 4 CPU cores (SC-009);
report rebuild < 1 min (SC-006); board kernel suite < 10 min per lab image.

**Constraints**: product budgets unchanged and used as eligibility limits (FR-001): weights
≤ 619,315 B, arena ≤ 35,840 B, ≥ 5 chars/s, first character ≤ 2 s. Measuring firmware fits the
firmware area (0x000000–0x057FFF). Knowledge image area and the classifier area are never written.
Random flash reads only in 0x120000–0x4FFFFF.

**Scale/Scope**: 5 cores × 3 sizes × 3 seeds × 2 topics (`qa`) + 5 cores × 3 seeds (`lm`) + second
budget for 2 cores × 3 seeds + hybrid 3 seeds × 3 sizes; 8 lab images on the board.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| I. Hard on-device budget | Target NodeMCU named; budgets restated in FR-001 and used as eligibility; product budgets not raised. The measuring firmware is a separate image that fits the firmware area; its size is reported by the budget report. | Pass |
| II. Quantized, allocation-free inference | Lab cores are simulated and timed with int8 weights per row and int8 activations, float only where today's runtime uses float (R5). Sub-bit kernels (≤ 2 bit) are measured, not shipped; ternary training is gated (R12). Lab C kernels use a static arena, no heap; weights are read in place from the mapped model area. | Pass |
| III. Reference parity | No product math changes. Lab C steps are checked bit-exactly against the Python integer simulation (CTest `lab_cores`) and kernel checksums host = board (FR-016). T0/T1 use the existing reference with its CTest parity. | Pass |
| IV. Reproducible training & export | Seeds fixed, `run.json` with config, data hash, git commit; result files committed; n-gram table build deterministic with recorded corpus hash (FR-018); lab image has magic and version. No new data source (R7). | Pass |
| V. Simplicity & portability | This spec is the measurement Principle V demands before a new core. Lab code is kept out of `runtime/src` and the product firmware; one fixed candidate list (FR-005). | Pass |

Post-design re-check (after data-model and contracts): unchanged, all pass. The lab C library is
a second C library in `runtime/` (see Complexity Tracking).

## Project Structure

### Documentation (this feature)

```text
specs/011-kern-labor/
├── plan.md              # This file
├── research.md          # Phase 0 (R1–R15)
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   ├── lab-cli.md       # `ut lab …` commands, make targets
│   ├── lab-result.md    # result file formats (PC runs, board runs)
│   ├── lab-image.md     # UTLB lab weight image
│   └── lab-serial.md    # measuring firmware serial protocol
├── checklists/requirements.md
├── measurements.md      # filled during implement
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
training/src/ultratiny/lab/
├── __init__.py
├── shapes.py        # size rule, shape table, parameter count (R3)
├── cores.py         # PyTorch G, S, R (+ T0/T1 via model.TinyLM); fake quant int8/ternary
├── intsim.py        # NumPy steppers (float / int), tables (R5)
├── stepref.py       # Reference-like adapter for questions.Answerer (R6)
├── train.py         # lab trainer (qa and lm tasks), run.json
├── corpus.py        # running-text corpus for the lm task (R7)
├── ngram.py         # hashed 8-order table, PPM prediction (R8)
├── mixer.py         # 243-parameter gate, training, S1 of the mix (R8)
├── costs.py         # ops, bytes, arena, µs estimate (R13)
├── export.py        # UTLB lab image + golden logits (R9)
├── run.py           # one lab run end to end → result JSON
├── gates.py         # FR-012 noise rule, FR-017/020/022 gates
├── report.py        # report.md / report.html
└── commands.py      # `ut lab` argparse wiring
training/src/ultratiny/bench/subject.py   # + LabSubject
training/src/ultratiny/cli.py             # + `lab` group
training/configs/lab/*.toml
training/tests/test_lab_*.py

runtime/lab/
├── utlab.h
├── utlab_kernels.c  # matvec variants, tables, checksums (R11)
├── utlab_cores.c    # G/S/R step from a UTLB image (R9)
├── utlab_bench.c    # benchmark list + runner (platform callbacks)
├── host/utlab_host.c
└── tests/{fixtures/, test_lab.c}
runtime/CMakeLists.txt                    # + utlab, utlab-host, CTest lab_*

firmware-nodemcu/
├── platformio.ini                        # + env nodemcu-lab; default env excludes lab_main.cpp
├── src/lab_main.cpp
└── lib/utlab/library.json

tools/lab_board.py                        # collector → bench/results/lab/board/*.json
Makefile                                  # lab-*, nodemcu-lab-* targets
bench/results/lab/                        # results + report
```

**Structure Decision**: Lab code beside the product in each layer (Python package, C library,
firmware env), so the product build and its tests are unchanged and spec 012 can promote one core.

## Phases (implementation order)

1. **Setup**: package skeleton, configs, CMake/PlatformIO wiring, `ut lab` group.
2. **Foundation**: shapes, cores, steppers, StepRef, costs; tests for float = torch and table rules.
3. **Story 2 (P1)**: lab trainer, `ut lab run` for the `qa` task, LabSubject, result files; smoke in
   CI; chess runs in the container as far as the CPU budget allows.
4. **Story 1 + 3 (P1)**: lab C kernels, lab image export, host parity, measuring firmware,
   collector; firmware build.
5. **Story 6 (P1)**: gates and report from result files; CI rebuild check.
6. **Story 4 (P2)**: `lm` corpus and task, n-gram table, mixer, hybrid gate.
7. **Story 5 (P3)**: ternary fake quant and gate refusal; runs only after the board gate.
8. **Polish**: measurements.md, roadmap status line, quickstart run-through.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Second C library `runtime/lab/` and second firmware env | Board timing of cores that the product runtime does not have, with host-identical checksums | Putting lab cores into `runtime/src` would add four architectures to the product path before one is chosen (Principle V) |
| Python loop recurrence in training | Simplicity across three recurrent cores | Parallel scans per core: more code, only G profits, CPU budget is met without |
