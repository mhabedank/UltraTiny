---
description: "Task list for Spec 011 Core Lab"
---

# Tasks: Core Lab (choose the model core before building it)

**Input**: Design documents from `specs/011-kern-labor/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: The spec requires parity (FR-007, FR-013, FR-016), determinism (FR-018, SC-006) and
size checks (FR-006); those tests are listed. Other tests follow the repo habit (pytest per module).

**Legend**: 🔌 needs the owner's NodeMCU; 🖥️ needs the Spark. Such tasks stay open in this PR if
the hardware is not reachable, and `measurements.md` says so.

## Format: `[ID] [P?] [Story] Description`

User stories (spec.md): US1 time split (P1), US2 core comparison (P1), US3 board kernels (P1),
US4 hybrid (P2), US5 ternary (P3), US6 report (P1).

---

## Phase 1: Setup

- [ ] T001 Create the package skeleton `training/src/ultratiny/lab/__init__.py` and wire a `lab` subcommand group into `training/src/ultratiny/cli.py` that dispatches to `training/src/ultratiny/lab/commands.py` (contracts/lab-cli.md)
- [ ] T002 [P] Add lab configs `training/configs/lab/schach.toml` (chess `qa`, base settings of `configs/schach-009.toml`), `training/configs/lab/chemie.toml` (chemistry `qa`, base `configs/chemie-009.toml`), `training/configs/lab/lm.toml` (chemistry running text) and `training/configs/lab/smoke.toml` (tiny, 50 steps); a `[lab]` table holds task, sizes, seeds
- [ ] T003 [P] Create `runtime/lab/utlab.h` and empty `runtime/lab/utlab_kernels.c`, `runtime/lab/utlab_cores.c`, `runtime/lab/utlab_bench.c`, `runtime/lab/host/utlab_host.c`; add library `utlab`, executable `utlab-host` and CTest entries `lab_kernels`, `lab_cores` to `runtime/CMakeLists.txt`
- [ ] T004 [P] Add env `nodemcu-lab` to `firmware-nodemcu/platformio.ini` (`build_src_filter` with `lab_main.cpp`; default env excludes it), `firmware-nodemcu/lib/utlab/library.json` (→ `../../../runtime/lab`), stub `firmware-nodemcu/src/lab_main.cpp`
- [ ] T005 [P] Add make targets `lab-smoke`, `lab-host`, `nodemcu-lab-build`, `nodemcu-lab-flash`, `nodemcu-lab-flash-image`, `nodemcu-restore` to `Makefile` (contracts/lab-cli.md)

---

## Phase 2: Foundational (blocks all stories)

- [ ] T006 Implement the size rule and shape finder in `training/src/ultratiny/lab/shapes.py` (data-model.md CoreShape.size, CoreShape.d_model, CoreShape.n_layers, CoreShape.d_ff, CoreShape.n_heads, CoreShape.ctx_len, CoreShape.head, CoreShape.params; research R3) and `ut lab shapes` in `training/src/ultratiny/lab/commands.py`; write `training/configs/lab/shapes.toml`
- [ ] T007 Implement PyTorch cores G, S, R (research R2) with int8 fake quantization (`fq_rows`/`fq_vec`) in `training/src/ultratiny/lab/cores.py`; T0/T1 built as `model.TinyLM`; one `build_core(shape)` factory; parameter count equals `shapes.py`
- [ ] T008 Implement float and int steppers for G, S, R and the sigmoid/tanh tables in `training/src/ultratiny/lab/intsim.py` (research R5); T0/T1 via `reference.Reference` on an exported UTNY; count accumulator saturations
- [ ] T009 Implement `training/src/ultratiny/lab/stepref.py`: a `Reference`-like adapter (`feed`, `reset`, `generate_ids`, `cfg.ctx_len`, `m.alphabet`, `m.meta`) for `questions.answer.Answerer` (research R6); let `Answerer` accept a prebuilt ref object without changing its behaviour for UTNY files in `training/src/ultratiny/questions/answer.py`
- [ ] T010 Implement `training/src/ultratiny/lab/costs.py` (data-model.md Costs.weight_bytes, Costs.state_bytes, Costs.arena_bytes, Costs.macs, Costs.flash_bytes_per_char, Costs.table_lookups, Costs.float_ops, Costs.max_question, Costs.us_per_char, Costs.eligible; research R13), T0/T1 arena via `reference.arena_size`, eligibility limits from FR-001
- [ ] T011 [P] Tests `training/tests/test_lab_shapes.py`: every core × size within ±10 % (FR-006), T1 arena ≤ ½ T0 arena, table file current
- [ ] T012 [P] Tests `training/tests/test_lab_cores.py`: float stepper logits equal the PyTorch forward at every position (tolerance 1e-4) for G, S, R; table index rule and rounding; int stepper close to float on a random tiny model; StepRef + Answerer answer a question on a tiny core

**Checkpoint**: candidates exist, can be stepped in float and int, and plugged into the console reference.

---

## Phase 3: User Story 2 — Compare candidate cores on the PC (P1) 🎯 MVP

**Goal**: one command trains and measures a candidate (float and int) with spec 007 KPIs and costs.

**Independent Test**: `ut lab run --config configs/lab/smoke.toml --core G --size 60k --seed 1` writes a result file with F1/F3/F4 for float and int.

- [ ] T013 [US2] Implement the lab trainer `training/src/ultratiny/lab/train.py` (research R4): reuse `train.encode_pairs`, `make_batch`, `lr_at`, `seed_everything`; budget factor; QAT trigger; `run.json` with core and shape (data-model.md LabRun.topic, LabRun.task, LabRun.core, LabRun.size, LabRun.seed, LabRun.budget, LabRun.weights, LabRun.status)
- [ ] T014 [US2] Add `LabSubject` to `training/src/ultratiny/bench/subject.py` (answers through Answerer + StepRef, `reset`/`feed` from the stepper, identity with `arch`) and let `bench.pc.run_pc` accept a prebuilt subject
- [ ] T015 [US2] Implement `training/src/ultratiny/lab/run.py`: data per topic/seed via `questions.datagen.generate` (cached), train, export T0/T1 to UTNY, threshold via `questions.threshold.choose` on val, float and int evaluation with `run_pc`, costs, rerun-once on failure, result file per contracts/lab-result.md (data-model.md LabResult)
- [ ] T016 [US2] Implement `ut lab run` and `ut lab sweep` (resume, cores/sizes/seeds lists, budget) in `training/src/ultratiny/lab/commands.py`
- [ ] T017 [P] [US2] Tests `training/tests/test_lab_run.py`: smoke run per core on a tiny suite fixture writes a valid result (float and int blocks, costs, not-measured fields are not numbers)
- [ ] T018 [US2] Run `ut lab shapes` for the chess and chemistry vocabularies and commit `training/configs/lab/shapes.toml`; time one chess run per core at 200k on CPU (SC-009) and note it in `specs/011-kern-labor/measurements.md`
- [ ] T019 [US2] Run the chess `qa` sweep on CPU as far as the container allows (at least all cores at 200k, seed 1) and commit results under `bench/results/lab/runs/schach/qa/`
- [ ] T020 [US2] Complete the chess sweep: 5 cores × 3 sizes × 3 seeds (`ut lab sweep --config configs/lab/schach.toml`), plus the second budget for the two best eligible cores at 200k (FR-010)
- [ ] T021 [US2] 🖥️ Chemistry `qa` sweep on the Spark (`configs/lab/chemie.toml --device cuda`), results under `bench/results/lab/runs/chemie/qa/`

**Checkpoint**: core table cells exist for chess; chemistry cells exist or are open.

---

## Phase 4: User Story 1 — Time split on the board (P1)

**Goal**: stage profile at positions 1/52/104 and flash/MAC/float/rest split for today's model.

**Independent Test**: `lab_board.py profile` + `split` on the board; stage sums within 5 % of the total.

- [ ] T022 [US1] Implement split benchmarks in `runtime/lab/utlab_kernels.c` and `runtime/lab/utlab_bench.c`: int8 matvec 128 × 128 from a weight pointer (flash or RAM copy), with and without per-row rescale, `quantize`, `rmsnorm`, `softmax104` (research R10; contracts/lab-serial.md)
- [ ] T023 [US1] Implement `profile` and `split` in `firmware-nodemcu/src/lab_main.cpp`: open the UTNY in the model area with the product runtime, `ut_forward` with `clock_us`, positions 1/52/104, ≥ 5 reps, JSON lines; ready line with board info (data-model.md KernelBenchmark.name, KernelBenchmark.us_median, KernelBenchmark.us_worst, KernelBenchmark.reps, KernelBenchmark.arena, KernelBenchmark.checksum)
- [ ] T024 [US1] Implement the collector `tools/lab_board.py` (serial via `tools/devlib.py`, commands, resume after loss, host checksum comparison with `utlab-host`, board result file per contracts/lab-result.md; data-model.md KernelBenchmark.host_checksum_ok)
- [ ] T025 [US1] Build `nodemcu-lab` (`pio run -e nodemcu-lab`) and the default env; record sizes in `specs/011-kern-labor/measurements.md`
- [ ] T026 [US1] 🔌 Run `profile` and `split` with `chemie-nodemcu` (or `models/nodemcu.utny`), commit `bench/results/lab/board/*-profile.json` and `*-split.json`; check stage sum vs total (SC-001) and product vs lab firmware total (story 1 scenario 3)

---

## Phase 5: User Story 3 — Candidate kernels on the board (P1)

**Goal**: one step of G/S/R and the matvec/table/flash benchmarks, host-identical checksums.

**Independent Test**: `utlab-host` prints all kernel and core lines; CTest `lab_kernels` and `lab_cores` pass; on the board the checksums agree.

- [ ] T027 [US3] Implement the UTLB writer and golden logits in `training/src/ultratiny/lab/export.py` and `ut lab export` (trained run or `--random`) per contracts/lab-image.md
- [ ] T028 [US3] Implement matvec kernels int8 / 2-bit / ternary / LUT and sigmoid/tanh table vs float in `runtime/lab/utlab_kernels.c` (research R11), CRC32 checksums, arena accounting
- [ ] T029 [US3] Implement the G, S, R step from a UTLB image in `runtime/lab/utlab_cores.c` (static arena, no heap, aligned 32-bit reads only), bit-exact with `lab/intsim.py`
- [ ] T030 [US3] Implement the benchmark runner and `runtime/lab/host/utlab_host.c` (`--image`, `--golden`, commands `kernels`, `cores`, `split`), and tests `runtime/lab/tests/test_lab.c` with fixtures `runtime/lab/tests/fixtures/` (kernel checksums; G/S/R logits vs golden, bit-exact)
- [ ] T031 [US3] Implement `kernels`, `cores`, `flash` (0x120000–0x4FFFFF only, refuses overlaps) and `all` in `firmware-nodemcu/src/lab_main.cpp`
- [ ] T032 [P] [US3] Tests `training/tests/test_lab_export.py`: UTLB header/CRC, tensor order equals the C list, golden file round trip
- [ ] T033 [US3] 🔌 Run `all` for G, S, R at 200k and 600k (random lab images), and T1 board speed via `tools/bench.py board` with the exported T1 UTNY; commit board results; `make nodemcu-restore` afterwards

---

## Phase 6: User Story 6 — Lab report with recommendation (P1)

**Goal**: one deterministic report from result files with the three gates and recommendations.

**Independent Test**: `ut lab report --check` passes on the committed results; missing cells say "not measured".

- [ ] T034 [US6] Implement `training/src/ultratiny/lab/gates.py`: noise rule max(007 threshold, 2 × seed SD) and tie rule (FR-012), eligibility, gate 012 (FR-022), gate 013 (FR-017), ternary gate (FR-020) (data-model.md Gate.name, Gate.conditions, Gate.verdict, Gate.recommendation)
- [ ] T035 [US6] Implement `training/src/ultratiny/lab/report.py` and `ut lab report [--check]`: sections per data-model.md LabReport; Markdown + HTML; deterministic
- [ ] T036 [P] [US6] Tests `training/tests/test_lab_report.py`: gate rules on synthetic results (better/equal/worse, not measured → open), deterministic output, unknown format warning
- [ ] T037 [US6] Add CI steps in `.github/workflows/ci.yml`: `make lab-smoke`, `make lab-host`, `ut lab report --check`, `pio run -e nodemcu-lab`
- [ ] T038 [US6] Build and commit `bench/results/lab/report.md` and `bench/results/lab/report.html` from the committed results

---

## Phase 7: User Story 4 — Flash n-gram memory pre-experiment (P2)

**Goal**: S1 of core, PPM and mix at 0.25/1/2 MB with the 013 gate.

**Independent Test**: `ut lab hybrid` on one core writes a hybrid result; table SHA identical on rebuild.

- [ ] T039 [US4] Implement the running-text corpus in `training/src/ultratiny/lab/corpus.py` (research R7; 40-character overlap guard against the S1 text) and the `lm` task in `training/src/ultratiny/lab/train.py` / `run.py` (S1/S2 via spec 007)
- [ ] T040 [US4] Implement the hashed 8-order table and PPM prediction in `training/src/ultratiny/lab/ngram.py` (research R8; data-model.md NgramTable.size_bytes, NgramTable.rows, NgramTable.orders, NgramTable.corpus_sha256, NgramTable.settings, NgramTable.sha256)
- [ ] T041 [US4] Implement the mixer (243 parameters), its training on the held-out slice and S1 of the mix in `training/src/ultratiny/lab/mixer.py`; `ut lab hybrid` in `training/src/ultratiny/lab/commands.py`; hybrid result per contracts/lab-result.md
- [ ] T042 [P] [US4] Tests `training/tests/test_lab_ngram.py`: deterministic table bytes, PPM distribution sums to 1, exactly 8 row reads per character, mixer < 1,000 parameters, corpus guard
- [ ] T043 [US4] Run the `lm` task for all cores at 200k (seeds 1–3 as far as the CPU allows) and `ut lab hybrid` for the best LM core; commit results under `bench/results/lab/runs/chemie/lm/` and `bench/results/lab/hybrid/`

---

## Phase 8: User Story 5 — Ternary weights behind the kernel gate (P3)

**Goal**: ternary training exists but only starts after a positive kernel result.

**Independent Test**: `ut lab run … --weights ternary` exits 1 without a passing board result; with `--force-gate` a tiny run has weights in {−1, 0, +1}.

- [ ] T044 [US5] Implement BitNet b1.58 fake quantization (absmean per row, STE) in `training/src/ultratiny/lab/cores.py` and the gate check before training in `training/src/ultratiny/lab/run.py` (research R12)
- [ ] T045 [P] [US5] Tests `training/tests/test_lab_ternary.py`: quantized weights in {−1, 0, +1}, refusal without board result, `force_gate` recorded
- [ ] T046 [US5] 🔌 After T033: if the gate passes, ternary runs for the chosen core at 200k/600k with 3 seeds; else record the failed gate in the report

---

## Phase 9: Polish

- [ ] T047 [P] Write `specs/011-kern-labor/measurements.md` (what ran where, times, open 🔌/🖥️ steps)
- [ ] T048 [P] Add a short note on lab results to `bench/README.md` and on `ut lab` to `training/README.md` (the roadmap status line belongs to the Release session, CLAUDE.md)
- [ ] T049 Run `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest -q`, CTest and both firmware builds; fix findings
- [ ] T050 Run quickstart sections 1, 2, 3 (one run), 6 and 7 and fix deviations in `specs/011-kern-labor/quickstart.md`

---

## Dependencies & Execution Order

- Phase 1 → Phase 2 → stories.
- US2 (Phase 3) needs Phase 2. US6 needs result files from US2 (and reads US1/3/4/5 if present).
- US1 and US3 share the C library and firmware; US3's T029 needs T008 (intsim) for parity.
- US4 needs the `lm` task (T039) and Phase 2 cores. US5 needs T033's board result to run (T046);
  its code (T044, T045) does not.
- Hardware tasks (T021, T026, T033, T046) can stay open; the report shows "not measured".

## Parallel Opportunities

- Setup: T002, T003, T004, T005 in parallel.
- Foundation: T011 and T012 after T006–T009.
- C work (T022, T028, T029, T030) in parallel with Python US2 work (T013–T016).
- Tests T017, T032, T036, T042, T045 in parallel with each other.

## Implementation Strategy

MVP = Phases 1–3 (chess core table on CPU) + Phase 6 (report). Then the C library and firmware
(Phases 4–5, board runs by the owner), then the hybrid (Phase 7), then the ternary gate (Phase 8).
