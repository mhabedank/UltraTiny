# Quickstart: Core Lab (Spec 011)

Validation guide. Commands from the repo root unless noted; Python commands from `training/`.

## 0. Prerequisites

- `cd training && uv sync`; C toolchain + CMake for `make lab-host`
- PlatformIO for the measuring firmware (`pip install platformio`)
- Board steps: NodeMCU on USB (`PORT=/dev/ttyUSB0`)
- Chemistry `qa` runs: DGX Spark (`training/SPARK.md`)

## 1. Smoke (CPU, < 5 min) — what CI runs

```bash
make lab-smoke          # one tiny run per core on chess, result files in a temp dir
make lab-host           # utlab-host + CTest lab_kernels, lab_cores
cd training && uv run ut lab report --check
```

Expected: every core trains, both float and int KPI blocks exist, CTest passes (checksums and
bit-exact G/S/R steps), the committed report is current.

## 2. Shapes

```bash
cd training && uv run ut lab shapes --vocab 101
```

Expected: 15 rows (5 cores × 3 sizes), every deviation within ±10 %, T1 arena ≤ ½ T0 arena.

## 3. Core comparison on chess (story 2, CPU)

```bash
cd training
uv run ut lab run --config configs/lab/schach.toml --core G --size 200k --seed 1 --device cpu
uv run ut lab sweep --config configs/lab/schach.toml --seeds 1,2,3 --device cpu   # full grid, resumable
```

Expected: one run < 30 min on 4 cores (SC-009); result in
`bench/results/lab/runs/schach/qa/G-200k-s1.json` with F1/F3/F4 for float and int.

Chemistry on the Spark: same commands with `configs/lab/chemie.toml --device cuda`.

## 4. Running text and hybrid (story 4, CPU)

```bash
cd training
uv run ut lab sweep --config configs/lab/lm.toml --sizes 200k --seeds 1,2,3
uv run ut lab hybrid --config configs/lab/lm.toml --core G --seeds 1,2,3
```

Expected: S1 topic/general and S2 for each core; `bench/results/lab/hybrid/G.json` with S1 of core,
PPM and mix at 0.25/1/2 MB; table SHA-256 identical when run twice.

## 5. Board (stories 1 and 3)

```bash
make nodemcu-lab-build && make nodemcu-lab-flash PORT=$PORT
make nodemcu-flash-model PORT=$PORT                      # product model in the model area
cd training && uv run python ../tools/lab_board.py --port $PORT profile
uv run python ../tools/lab_board.py --port $PORT split
uv run ut lab export --random --core G --size 200k --vocab 101 --seed 1 --out ../build/G-200k.utlb
cd .. && make nodemcu-lab-flash-image IMAGE=build/G-200k.utlb PORT=$PORT
cd training && uv run python ../tools/lab_board.py --port $PORT all --image ../build/G-200k.utlb
# … repeat export/flash/all for G, S, R at 200k and 600k
cd .. && make nodemcu-restore PORT=$PORT                 # product firmware + model back
```

Expected: stage sums within 5 % of the total (SC-001); every kernel entry with ≥ 5 reps and
`host_checksum_ok: true` (SC-004); after `nodemcu-restore` the product console answers as before.
T0/T1 board speed: spec 007 board mode with the exported T1 UTNY (`tools/bench.py board`).

## 6. Ternary (story 5, only after the kernel gate)

```bash
cd training && uv run ut lab run --config configs/lab/schach.toml --core G --size 200k --seed 1 --weights ternary
```

Expected without a passing board result: exit 1 with "kernel gate not met (best ratio …)".

## 7. Report (story 6)

```bash
cd training && uv run ut lab report
```

Expected: `bench/results/lab/report.md/.html`, identical on rebuild, "not measured" where results
are missing, three recommendations (012, 013, sub-bit) with cited numbers and rules.
