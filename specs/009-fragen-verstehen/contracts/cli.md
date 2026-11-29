# Contract: Commands

Commands added or changed by spec 009. Training-side commands run from `training/` with `uv run`.

## `ut knowledge build` / `check` (changed)

Unchanged call. When the topic sets `questions`, the build also validates `questions.toml` and
`synonyms.tsv` ([topic-questions.md](topic-questions.md)), assigns letters to every view (R3), and
writes UTKI v2 with the lexicon and language sections ([lexicon.md](lexicon.md) §5). The summary
adds: `Lexikon: 512 Einträge (323 Namen, 18 Synonyme, 171 Werte), 9.810 B`, the codes CRC, and the
letters assigned. Without `questions` the build writes UTKI v1 as today.

## `ut questions datagen`

```bash
uv run ut questions datagen --config configs/chemie-009.toml --out runs/chemie-009/data --seed 1
```

Builds the image in memory, generates training, validation and held-back data (R11) as marked lines
with targets, and writes `train.txt`, `val.jsonl`, `heldout_*.jsonl`, `datagen.json` (counts per
view and family, typo and inflection rates, held-back lists, test-set exclusions, lexicon misses).
Exit 1 if a view has no generated example or a test question would enter the training data.

## `ut pipeline` (changed)

A config with `[data] questions = true` runs: `questions datagen` → train (language model) →
quantise → export UTNY v3 (meta `topic`, `codes`, `classes`, `margin`) → threshold choice on `val` →
golden cases → evaluation. Existing `hybrid = true` configs run the 006 pipeline unchanged.

## `ut questions train-qc`

```bash
uv run ut questions train-qc --data runs/chemie-009/data --image runs/chemie-009/knowledge.utki \
    --seed 1 --out runs/chemie-009/chemie-009.utqc
```

Trains and exports the design-B classifier ([classifier-format.md](classifier-format.md)); prints
float and int8 validation accuracy, the threshold and its effect (share turned into "unknown"),
file size. CPU only; < 2 min.

## `ut questions lexcheck`

```bash
uv run ut questions lexcheck --image ../models/chemie.utki --set ../bench/suites/chemie/sets/robust.tsv
```

For every item, marks the question and resolves the expected view without a network. Prints the
share of items whose expected key is found (SC-004: ≥ 95 % of the typo and inflection items) and
lists the misses.

## `ut questions mark`

```bash
uv run ut questions mark --image ../models/chemie.utki "Wie viele Elektronen hat das Atom des Natriums?"
```

Prints what `/verstehen` prints on the board, without a model (matches and marked line).

## `ut questions cases`

```bash
uv run ut questions cases --model runs/chemie-009/model.utny --image ../models/chemie.utki \
    [--qc runs/chemie-009/chemie-009.utqc] --out ../models/chemie-009_qcases.tsv
```

Writes the golden question cases (R14) from the Python reference: the chemistry robust and reverse
sets, the competency questions of every view, and the 006 golden prompts.

## Tools and make targets

| Command | Change |
|---------|--------|
| `make nodemcu-flash-qc PORT=… QC=models/<name>.utqc` | new: writes the classifier to `0x110000` |
| `make nodemcu-erase-qc PORT=…` | new: erases the classifier area (switches the board to design A) |
| `tools/device_questions.py --port … --cases models/<name>_qcases.tsv` | new: runs the question cases on the board, compares printed answers, reports lexicon and total time per question |
| `tools/bench.py pc|board` | subject runs path A or B (from `--qc`), KPIs F8/F9 |
| `tools/bench.py report` | three seeds per design, F8/F9 rows |
| `tools/budget_report.py --qc …` | new: classifier area check |
| `utiny-host --qc … --q-cases …` | new flags ([model-io.md](model-io.md) §5) |
