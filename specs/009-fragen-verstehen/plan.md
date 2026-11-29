# Implementation Plan: Understanding Questions (Topic-Independent)

**Branch**: `claude/adoring-cannon-2dpdv4` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/009-fragen-verstehen/spec.md`

## Summary

Question understanding is split in three (research R1). A **lexicon**, built from the topic data
and stored in the knowledge image (UTKI v2), finds objects and values in the typed line, also
inflected ("des Natriums"), misspelled ("Magnesuim"), in umlaut spelling ("Laeufer") or as a synonym
("Kochsalz"), and replaces each mention by a **slot marker** special token (UTNY v3: a name and a
key marker per class, one value marker; R2). The **network** sees only the marked line and picks
the view by its one-letter **query code** (every view gets a letter at build time; the 26 legacy
letters stay; R3). The console resolves the marker to a key and renders the answer from the image.
A **logit margin** below a per-topic threshold gives "Das weiß ich leider nicht." (R7).

Two designs are compared with three seeds each (FR-011): **A**, the language model writes
`<fn>` + code + marker; **B**, a hashed-n-gram classifier (UTQC v1, ≈ 13.5 KB in its own flash area
at `0x110000`) picks the view and the language model only writes text (R8, R9). B reuses the A
model of the same seed, so the comparison isolates the view choice. Question forms become topic
data per view (`questions.toml`), the generator runs the board's lexicon on every example (R11), and
chess gets a question side without code changes. Two new chemistry test sets measure robustness
(F8) and reverse/list questions (F9) without touching the existing sets (R13).

## Technical Context

**Language/Version**:
- Runtime: C11, no dependencies (`runtime/`)
- Firmware: Arduino core for the ESP8266 (PlatformIO `espressif8266@4.2.1`), C++ glue only
- Training, compiler, reference and tools: Python 3.11+ (`training/`, `tools/`)

**Primary Dependencies**: PyTorch and NumPy (training, classifier), Python standard library for the
lexicon and image writer; no new dependency.

**Storage**:
- Topic sources `topics/<id>/{questions.toml, synonyms.tsv}`, language data `training/data/lang/de.toml`
- `models/<id>.utki` (UTKI v2, committed and rebuilt in CI), `models/<name>.utny` (UTNY v3),
  `models/<name>.utqc` (classifier), `models/<name>_qcases.tsv` (golden question cases)
- Board flash: knowledge `0x100000` (unchanged), classifier `0x110000`–`0x11FFFF` (new), both read
  with `ESP.flashRead`

**Testing**:
- pytest: lexicon rules one by one (normalise, inflection, typo limits, weak keys, numbers, ranking,
  resolution), question-data validation, generator (held-back sets, test exclusion, lexicon misses),
  classifier quantisation and export, UTKI v2 writer/reader, UTNY v3 alphabet, determinism
- CTest: `test_lexicon.c`, `test_classifier.c`, console tests for paths A/B and `/verstehen`,
  `--q-cases` parity (normal and alignment-checked builds); existing 008 knowledge cases unchanged
- Board: `tools/device_questions.py` (cases + lexicon time), 007 board run, demo

**Target Platform**: NodeMCU v2 (ESP8266, 160 MHz, no FPU, 4 MB flash); host Linux for tests;
DGX Spark for the chemistry models.

**Project Type**: embedded ML project (Python training and tools, portable C runtime, board
firmware); this feature adds an on-device lexicon and classifier and a new model interface version.

**Performance Goals**: lexicon ≤ 20 ms per question on the board (estimate ≈ 4 ms, R6); classifier
< 2 ms; first character ≤ 2 s, ≥ 5 chars/s; T1 not worse than the predecessor beyond 5 %.

**Constraints**: model ≤ 619,315 B; arena ≤ 35,840 B (336 B left today); image ≤ 58,982 B;
classifier ≤ 58,982 B in its area; ≤ 1 KB extra static RAM; no heap; integer lexicon; byte-identical
answers C ↔ Python; 006 model and 008 answers unchanged; no topic name, class or text in code.

**Scale/Scope**: chemistry 44 views, 4 classes, 323 objects, ≈ 500 lexicon entries; chess 14 views,
2 classes, 8 objects; ≈ 2,000 lines of new Python, ≈ 900 lines of C (lexicon ≈ 450, classifier
≈ 150, console ≈ 300); 2 new test sets (≥ 180 questions) plus a chess set (≥ 45).

No open NEEDS CLARIFICATION: research R1–R16 decides every open point.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|-----------|-------|--------|
| **I. Hard on-device budget** | Board NodeMCU. Budgets per item in research R15 and SC-007/SC-008: model area, arena, image, the new classifier area (64 KB, 90 %), ≤ 1 KB static RAM, firmware gate, lexicon ≤ 20 ms; `budget_report.py --qc`; board measurement in quickstart §7. The classifier lies outside the mapped window (spec SC-008 updated with this plan, R9). | ✅ |
| **II. Quantized, allocation-free inference** | Classifier int8 (per-tensor scale), int32 accumulation, one float multiply-add per class at the end (justified: margins must compare with the threshold; cost ≤ 64 float ops per question). Lexicon integer only. No heap; state in static buffers (≈ 700 B). Classifier weights read in place from flash through the callback (outside the mapped window, like the image; they are 13.5 KB and read once per question). | ✅ |
| **III. Reference parity** | Python references for lexicon and classifier mirror the C code; golden question cases (marked ids, decision, margin bits, printed answer) for A and B on host (normal and checked builds) and board; LM logits already bit-exact. | ✅ |
| **IV. Reproducible training & export** | Generator, LM training, classifier training and export scripted (`ut pipeline`, `ut questions …`), seeded, data version and held-back sets recorded; UTNY v3, UTKI v2 and UTQC v1 each start with magic and version; exporter, loader, reference and parity vectors change in the same change; synonyms carry licence prefixes, `llm:` refused. | ✅ |
| **V. Simplicity & portability** | Plain C, no dependency. Two designs exist only for the comparison the roadmap requires; after FR-012 the losing design's training path stays (measurement), but the board runs one path per model. No stemmer, no fuzzy index structure beyond a sorted array (R4–R6). | ✅ |

Quality gates: every PR runs host build, unit tests, parity (now incl. question cases), budget report
(incl. classifier), NodeMCU firmware build; CI also builds both topics as UTKI v2 and checks compat.

**Post-design re-check (after Phase 1)**: the contracts keep all five principles. Three formats
change version (UTNY v3, UTKI v2, new UTQC v1); each change updates writer, reader, reference and
parity vectors together; readers keep accepting the older versions so `chemie-hybrid` (v2) and
`nodemcu.utny` (v1) run unchanged. No violations.

## Project Structure

### Documentation (this feature)

```text
specs/009-fragen-verstehen/
├── spec.md
├── plan.md                    # this file
├── research.md                # Phase 0: R1–R16
├── data-model.md              # Phase 1
├── quickstart.md              # Phase 1
├── contracts/
│   ├── topic-questions.md     # questions.toml, synonyms.tsv, language data
│   ├── lexicon.md             # matching rules, UTKI v2 sections, C/Python API
│   ├── model-io.md            # UTNY v3, output grammar, console paths A/B, /verstehen
│   ├── classifier-format.md   # UTQC v1, features, math, training
│   └── cli.md                 # ut questions …, changed tools and make targets
├── checklists/requirements.md
└── tasks.md                   # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
topics/chemie/{topic.toml, questions.toml (new), synonyms.tsv (new)}
topics/schach/{topic.toml, questions.toml (new), synonyms.tsv (new), texts.tsv (new: greetings, refusals)}
training/data/lang/de.toml                       # new: German language data

training/src/ultratiny/questions/                # new package
├── __init__.py
├── forms.py          # load + validate questions.toml, synonyms.tsv, language data
├── lexicon.py        # Python reference: normalise, match, mark, resolve (+ UTKI v2 section writer helpers)
├── datagen.py        # training/validation/held-back data from forms + lexicon + image
├── classifier.py     # design B: features, training, int8 export (UTQC), reference inference
├── threshold.py      # margin threshold on the validation split
└── commands.py       # ut questions datagen|train-qc|lexcheck|mark|cases
training/src/ultratiny/knowledge/{compile.py, image.py}   # UTKI v2: letters, codes CRC, lexicon + lang sections
training/src/ultratiny/{alphabet.py, export.py, reference.py, cli.py, config.py, golden.py}  # UTNY v3, markers, meta, pipeline
training/src/ultratiny/bench/{subject.py, suite.py, report.py, pc.py, board.py}            # paths A/B, F8/F9
training/configs/{chemie-009.toml, schach-009.toml, q-smoke.toml}
training/tests/test_questions_{forms,lexicon,datagen,classifier}.py, test_alphabet_v3.py, fixtures/topics/mini (+questions)

runtime/include/{utiny_lexicon.h, utiny_classifier.h}, utiny.h (UT_MAX_VOCAB 112, markers)
runtime/src/{lexicon.c, classifier.c}             # new
runtime/src/{model.c, knowledge.c, console.c}     # v3 loader, UTKI v2 reader, paths A/B, /verstehen, /info
runtime/host/utiny_host.c                         # --qc, --q-cases
runtime/tests/{test_lexicon.c, test_classifier.c}, test_console_logic.c, fixtures/*
runtime/CMakeLists.txt

firmware-nodemcu/include/layout.h                 # UT_QC_FLASH_OFFSET 0x110000, area 64 KB
firmware-nodemcu/src/main.cpp                     # qc read callback, ut_qc_open, boot lines
Makefile                                          # nodemcu-flash-qc, nodemcu-erase-qc
tools/{device_questions.py (new), budget_report.py, bench.py, devlib.py, bench_demo.py}
bench/suites/chemie/{suite.toml, sets/robust.tsv (new), sets/reverse.tsv (new)}
bench/suites/schach/ (new)
bench/demo/009.tsv
.github/workflows/ci.yml                          # question cases, classifier budget
specs/ROADMAP.md, README.md, training/README.md, DATA_LICENSES.md
```

**Structure Decision**: the three-part layout stays. The question side is a new sub-package
`ultratiny.questions` next to `ultratiny.knowledge`, because it reads the compiled image and the
topic; the runtime gets two small modules (`lexicon.c`, `classifier.c`) beside `knowledge.c`; topic
question data lives in `topics/` with the rest of the topic (FR-003, FR-013).

## Order of work

1. **Test sets first** (FR-016, FR-017): draft robust, reverse and chess sets, user review, pin.
   They must be frozen before any training data is generated.
2. **Lexicon** in Python (rules, tests), question data for chemistry and chess, UTKI v2 writer and
   reader, view letters and codes CRC; `lexcheck` on the robust set (SC-004 early signal).
3. **C lexicon** and parity cases (host), UTKI v2 in `knowledge.c`, console `/verstehen`.
4. **UTNY v3** (alphabet, export, loader, reference), generator, console path A; CPU smoke model;
   question cases A.
5. **Classifier** (train, export, C inference, console path B); question cases B.
6. **Chess** end to end on CPU in its own change set (SC-006).
7. 🖥️ **Spark runs**: `chemie-hybrid` seeds 1–3 (006 T044), `chemie-009` seeds 1–3; classifiers;
   benchmark, comparison report, choice (FR-012).
8. 🔌 **Board**: cases, lexicon time, 007 board run, demo, budgets; `measurements.md`, roadmap.

## Complexity Tracking

No constitution violation. Recorded deviations:

| Deviation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Two question-understanding designs are built | The roadmap and FR-011 require a measured comparison; it decides specs 010 and 012 | Building only one leaves the roadmap question open; B reuses A's model, so the extra cost is one small classifier and ≈ 150 lines of C |
| Classifier in a new flash area outside the mapped window (spec SC-008 changed) | Model area has ≈ 15 KB left after the markers; inside the image the classifier would tie a topic build to one training run (R9) | Appending to the model leaves < 2.5 KB headroom (Principle I) |
| Float multiply-add at the end of the classifier | Margins are compared with a threshold chosen in float; ≤ 64 ops per question | Fixed-point logits would need a second scale convention and a different threshold unit with no measurable gain |
