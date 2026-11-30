# Quickstart: Understanding Questions

Validation scenarios for spec 009. Commands run from `training/` unless noted. Markers: 🖥️ DGX
Spark, 🔌 board (NodeMCU at `/dev/cu.usbserial-0001` on the user's Mac).

## 1. Build the topics with lexicon

```bash
uv run ut knowledge build --topic ../topics/chemie --out ../models/chemie.utki
uv run ut knowledge build --topic ../topics/schach --out ../models/schach.utki
uv run ut knowledge check --topic ../topics/chemie --image ../models/chemie.utki --compat
```

Expected: UTKI v2, every view with a letter (legacy letters unchanged), compat 3,169 of 3,169
identical, image ≤ 58,982 B (estimate ≈ 33.5 KB), summary line `Lexikon: … Einträge`.

## 2. Lexicon alone (US1, SC-004)

```bash
uv run ut questions mark --image ../models/chemie.utki "Welche Ordnungszahl hat Magnesuim?"
uv run ut questions mark --image ../models/chemie.utki "In welcher Periode steht Eisen?"
uv run ut questions lexcheck --image ../models/chemie.utki --set ../bench/suites/chemie/sets/robust.tsv
```

Expected: `welche ordnungszahl hat <n0>` with candidate Mg (typo, 1 edit); `In` not taken as indium;
lexcheck ≥ 95 % of typo and inflection items.

## 3. Training data and a CPU smoke run

```bash
uv run ut questions datagen --config configs/chemie-009.toml --out runs/q-smoke/data --seed 1
uv run ut pipeline --config configs/q-smoke.toml --out runs/q-smoke --device cpu
uv run ut questions train-qc --data runs/q-smoke/data --image runs/q-smoke/knowledge.utki \
    --seed 1 --out runs/q-smoke/q-smoke.utqc
```

Expected: `datagen.json` lists every view with examples and its held-back family; no test question
in the training data; the smoke model exports as UTNY v3 with meta `codes`, `margin`; the
classifier exports with int8 accuracy within 1 point of float.

## 4. Parity on the host

```bash
cmake -S ../runtime -B ../build && cmake --build ../build -j && ctest --test-dir ../build --output-on-failure
../build/utiny-host --model runs/q-smoke/model.utny --facts ../models/chemie.utki --q-cases ../models/q-smoke_qcases.tsv
../build/utiny-host --model runs/q-smoke/model.utny --facts ../models/chemie.utki --qc runs/q-smoke/q-smoke.utqc --q-cases ../models/q-smoke_qcases_b.tsv
```

Expected: all cases identical (marked ids, decision, margin bits, printed answer) for A and B,
normal and alignment-checked builds; `test_lexicon` and `test_classifier` pass.

## 5. Chess without code change (US4, SC-006)

```bash
git diff --stat main -- . ':!topics/schach' ':!models/schach*'   # after the chess commit: empty
uv run ut pipeline --config configs/schach-009.toml --out runs/schach-009 --device cpu
uv run python ../tools/bench.py pc --suite ../bench/suites/schach --model runs/schach-009/model.utny \
    --facts ../models/schach.utki
```

Expected: pipeline < 30 min on CPU; chess question set ≥ 85 % correct.

## 6. Chemistry models 🖥️

```bash
NAME=chemie-hybrid ../tools/spark/train.sh configs/chemie-hybrid.toml 1234 2345 3456   # 006 T044
NAME=chemie-009 ../tools/spark/train.sh configs/chemie-009.toml 1234 2345 3456
uv run ut questions train-qc --data runs/chemie-009-s1234/data --image ../models/chemie.utki --seed 1234 \
    --out ../models/chemie-009-s1234.utqc                                # also 2345, 3456 (CPU)
```

Then the benchmark for every run (A and B per seed) and the comparison report:

```bash
uv run python ../tools/bench.py pc --suite ../bench/suites/chemie --model ../models/chemie-009-s1234.utny \
    --facts ../models/chemie.utki [--qc ../models/chemie-009-s1234.utqc]
uv run python ../tools/bench.py report bench/results/chemie-009-*.json --out ../bench/results/009.md
```

Expected: SC-001 to SC-005 and SC-010 readable from the report; the chosen design recorded by the
FR-012 rule.

## 7. On the board 🔌

```bash
make -C .. nodemcu-flash PORT=/dev/cu.usbserial-0001
make -C .. nodemcu-flash-model PORT=/dev/cu.usbserial-0001 MODEL=models/chemie-009.utny
make -C .. nodemcu-flash-facts PORT=/dev/cu.usbserial-0001 FACTS=models/chemie.utki
make -C .. nodemcu-flash-qc PORT=/dev/cu.usbserial-0001 QC=models/chemie-009.utqc   # only if B wins
uv run python ../tools/device_questions.py --port /dev/cu.usbserial-0001 --cases ../models/chemie-009_qcases.tsv
uv run python ../tools/bench.py board --suite ../bench/suites/chemie --model ../models/chemie-009.utny --port /dev/cu.usbserial-0001
uv run python ../tools/bench_demo.py --script ../bench/demo/009.tsv --port /dev/cu.usbserial-0001
```

Expected: boot lines `Wissen: OK v2 …`, `Lexikon: OK …`, `Klassifikator: …`; all question cases
identical; lexicon ≤ 20 ms; first character ≤ 2 s, ≥ 5 chars/s; demo next to `chemie-nodemcu`.
Then chess: flash `schach-009` model and `schach.utki`, run its cases.

## 8. Budgets

```bash
uv run python ../tools/budget_report.py --board nodemcu --model ../models/chemie-009.utny \
    --facts ../models/chemie.utki --qc ../models/chemie-009.utqc
```

Expected: model ≤ 619,315 B, arena ≤ 35,840 B, image ≤ 58,982 B, classifier ≤ 58,982 B, extra
static RAM ≤ 1 KB (CI `firmware-nodemcu` gate).
