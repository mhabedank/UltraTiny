---

description: "Task list for 009-fragen-verstehen"
---

# Tasks: Understanding Questions (Topic-Independent)

**Input**: Design documents from `specs/009-fragen-verstehen/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Included where the constitution or the spec requires them:
- Parity of lexicon, classifier and console decisions, Python vs. C, host and board (Principle III, FR-020)
- Validation of question data (FR-013, contracts/topic-questions.md)
- The lexicon rules one by one (FR-003–FR-007), because their limits are success criteria (SC-004)
- Compat of the 008 answers and the 006 model path after the format changes (FR-001)
- The budget gate (Principle I, SC-008)

No other test tasks.

**Organization**: Tasks are grouped by user story:
- US1 = typos, inflected forms, synonyms, umlaut spellings (P1, MVP)
- US2 = every view askable, including reverse and list questions (P1)
- US3 = "not sure" → unknown text, ambiguity, topic and code checks (P2)
- US4 = chess gets a question side without code changes (P2)
- US5 = design B classifier and the three-seed comparison (P3)

Board steps are marked 🔌, Spark steps 🖥️, steps that need the user's review 👤.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: US1–US5 as above; Setup, Foundational and Polish tasks have no story label

## Path Conventions

- Topics: `topics/<id>/`; language data: `training/data/lang/de.toml`
- Python: `training/src/ultratiny/questions/` (new), `training/src/ultratiny/knowledge/`, tests in `training/tests/`
- C: `runtime/src/{lexicon,classifier,knowledge,model,console}.c`, headers in `runtime/include/`, tests in `runtime/tests/`
- Firmware: `firmware-nodemcu/`; tools in `tools/`; models, images and cases in `models/`; benchmark in `bench/`

---

## Phase 1: Setup (test sets first, language data, KPI plumbing)

**Purpose**: The new test sets must be frozen before any training data exists (plan "Order of work" 1,
spec 007 FR-005).

- [X] T001 Draft bench/suites/chemie/sets/robust.tsv as in `data-model.md` "Test sets (new)" (robust row; columns `id grade kind question expected`, ids `rb/001…`): at least 120 chemistry fact questions written independently of the 006 forms, with kinds `typo` (1 or 2 edits in a name), `inflect` (genitive/dative/plural), `synonym` (from the 18 aliases), `umlaut` (ae/oe/ue/ss), `lower`, `nopunct`, plus ≥ 10 `unknown` items (made-up names close to real ones, empty `expected`). Spread over at least 20 views. A large language model may propose wording (training/tools/bench_propose_llm.py); expected values come only from `ut knowledge query`.
- [X] T002 [P] Draft bench/suites/chemie/sets/reverse.tsv as in `data-model.md` "Test sets (new)" (reverse row): at least 60 questions over the 17 reverse views and the `hauptgruppe` view (at least 2 per view), `expected` = `<view>: <key>`, including list answers that are shortened and ≥ 4 keys without a value ("Gruppe 19").
- [X] T003 [P] Create bench/suites/schach/ (suite.toml version 1, `facts.tsv` via `tools/bench_export_facts.py --topic ../topics/schach`, sets/unseen.tsv, sets/robust.tsv and sets/offtopic.tsv) as in `data-model.md` "Test sets (new)" (schach rows) and research R13: ≥ 30 fact questions in unseen.tsv and ≥ 10 typo/inflection items in robust.tsv (together ≥ 40 over all 14 chess views, FR-017), ≥ 5 off-topic questions; value classes and properties for chess in suite.toml.
- [ ] T004 👤 Review of T001–T003 by the user (wording, expected answers, kinds). After approval pin all files with `tools/bench.py pin --suite ../bench/suites/chemie` and `--suite ../bench/suites/schach`; the chemistry suite keeps `version = 1`, and every existing pin must stay byte-identical (check with `git diff bench/suites/chemie/suite.toml`).
- [X] T005 [P] Write training/data/lang/de.toml per contracts/topic-questions.md "`training/data/lang/de.toml`" (`data-model.md` Language data.fold, Language data.suffixes, Language data.stopwords, Language data.numbers).
- [X] T006 [P] Add KPIs F8 and F9 to the benchmark: `KPI_IDS` in training/src/ultratiny/bench/suite.py, `NAMES`/`KPI_SETS` (`F8: ("robust",)`, `F9: ("reverse",)`) and formatting in training/src/ultratiny/bench/report.py, scoring in training/src/ultratiny/bench/pc.py (F8: a fact item is correct when the expected fact is printed, an `unknown` item with empty `expected` is correct when the answer is a refusal or the unknown text and wrong when it prints any fact; F9 correct only if the printed answer equals the image answer of the expected view and key, research R13), noise thresholds F8/F9 = 3.0 in bench/suites/chemie/suite.toml (pinned in T004), and the KPI table in specs/007-benchmark-kpi-bericht/contracts/result-format.md. Extend training/tests/test_bench_pc.py and test_budget_report.py for the new rows.

**Checkpoint**: test sets frozen and pinned; F8/F9 measurable for any model.

---

## Phase 2: Foundational (formats, basic lexicon, path A end to end)

**Purpose**: UTKI v2 with letters and an exact-match lexicon, UTNY v3 with markers, the question
generator and console path A. Every story builds on them.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T007 Create the package training/src/ultratiny/questions/ with forms.py: load and validate `questions.toml`, `synonyms.tsv` and the language file per contracts/topic-questions.md (every validation rule listed there, each error naming file and view; `data-model.md` Question form.view, Question form.text, Question form.family, Lexicon entry.form for synonym length and word count). `topic.toml` keys `language`, `questions`, `synonyms` in training/src/ultratiny/knowledge/topic.py.
- [X] T008 [P] Extend the fixture topic training/tests/fixtures/topics/mini/ with questions.toml (forms for every view, every slot kind, one `multi` form), synonyms.tsv (an object and a value synonym) and an inflection exception, and add `bad_q_*` fixtures for each validation rule of T007 (done as temporary copies of `mini` with one defect each); tests in training/tests/test_questions_forms.py.
- [X] T009 UTKI v2 writer in training/src/ultratiny/knowledge/compile.py: letters for every view (`data-model.md` Query code.view, Query code.letter), codes CRC (`data-model.md` Query code), header fields `off_lexicon`, `n_lexicon`, `off_lang`, `codes_crc` per contracts/lexicon.md §5; v1 is still written for topics without `questions`. Reader in training/src/ultratiny/knowledge/image.py accepts v1 and v2. Build summary prints letters and the codes CRC (contracts/cli.md). Tests in training/tests/test_knowledge_image.py (letters, CRC, v1/v2 round trip, determinism).
- [X] T010 Basic lexicon in training/src/ultratiny/questions/lexicon.py and the lexicon/language sections in compile.py: normalisation steps 1, 3, 4 of contracts/lexicon.md §1 (fold comes in US1), name and value entries (`data-model.md` Lexicon entry.form, Lexicon entry.kind, Lexicon entry.target, Lexicon entry.class), exact key matching through the key index, exact windows of 1–4 words, marker ids (`data-model.md` Slot marker.kind, Slot marker.class, Slot marker.token id), mentions (`data-model.md` Mention.start, Mention.len, Mention.marker), marked line, and resolution by class mask or relation (contracts/lexicon.md §4). Tests in training/tests/test_questions_lexicon.py on the mini topic.
- [X] T011 [P] UTKI v2 in the C reader: runtime/src/knowledge.c and runtime/include/utiny_knowledge.h accept versions 1 and 2, expose letters for all views and the codes CRC; regenerate runtime/tests/fixtures/kb_mini.utki (v2) with training/tools/make_runtime_fixtures.py; the 008 cases (`test_knowledge`, `--kb-cases`) stay identical; a console test runs runtime/tests/fixtures/tiny_v2.utny with the v2 chemistry image unchanged (FR-001).
- [X] T012 C lexicon, basic part: runtime/include/utiny_lexicon.h and runtime/src/lexicon.c with the API of contracts/lexicon.md §6 (normalise, key match, exact windows, mark, resolve; entries read in 256-byte blocks through the image callback; no heap, no float). make_runtime_fixtures.py writes runtime/tests/fixtures/kb_mini_lex_cases.tsv from the Python lexicon; runtime/tests/test_lexicon.c compares marked ids, mentions and resolutions; add to runtime/CMakeLists.txt incl. the alignment-checked build.
- [X] T013 UTNY v3: markers in training/src/ultratiny/alphabet.py (`Alphabet(markers=n)`, placeholders `\x0E + j`, `MAX_VOCAB = 112`), training/src/ultratiny/export.py (version 3, meta `topic`, `codes`, `classes`, `margin`), training/src/ultratiny/reference.py; runtime/include/utiny.h (`UT_MAX_VOCAB 112`, `UT_FORMAT_VERSION 3`), runtime/src/model.c (`n_markers`, `marker_base`, special-count check) per contracts/model-io.md §1. Tests: training/tests/test_alphabet_v3.py, runtime/tests/test_runtime.c (v1, v2 and v3 load; golden parity unchanged for starter and nodemcu).
- [X] T014 Question generator training/src/ultratiny/questions/datagen.py per research R11: fill forms with names and keys, mark with the Python lexicon, targets `<fn>` + letter + marker or digits, text examples (greetings, persona, refusals, explanations from the files named in the config), made-up-name negatives, splits `train`, `val`, `heldout_family`, `heldout_combo` (`data-model.md` Training example.split, Training example.target), test-set exclusion (007 FR-005), `datagen.json` (contracts/cli.md `ut questions datagen`). Tests in training/tests/test_questions_datagen.py (every view generated, held-back family absent from train, no test question in train, determinism).
- [X] T015 Commands and pipeline: training/src/ultratiny/questions/commands.py (`ut questions datagen|mark|cases`), registration in training/src/ultratiny/cli.py, `[data] questions = true` branch of `ut pipeline` (contracts/cli.md) using config fields in training/src/ultratiny/config.py (`questions_topic`, `typo_rate`, `text_files`); the `hybrid = true` pipeline stays as it is.
- [X] T016 Console path A in runtime/src/console.c and runtime/include/utiny_console.h per contracts/model-io.md §3 (path table; marked line fed as ids; a marker token at the key position resolved with `ut_lex_resolve`; `/verstehen`; `/info` lines `Lexikon: …`; `Wissen: passt nicht zum Modell` on a codes CRC mismatch; the lexicon reads the whole line, the marked ids are cut to `ctx_len − UT_ANSWER_RESERVE − 2` tokens, with a test for an over-long question); static state ≤ 1 KB including the lexicon (`data-model.md` Query.view, Query.key). runtime/host/utiny_host.c `--q-cases`; tests in runtime/tests/test_console_logic.c.
- [X] T017 Golden question cases: `ut questions cases` writes question → marked ids, decision, margin bits, printed answer (research R14) from `Reference.answer`; CTest runs `utiny-host --q-cases` on every `models/*_qcases.tsv` and on a fixture case file, normal and checked builds (runtime/CMakeLists.txt).
- [X] T018 Chemistry question data, legacy views: topics/chemie/questions.toml with the 006 forms of training/data/templates/hybrid.toml moved to their 26 views (placeholders `{name}`/`{key}` as in contracts/topic-questions.md), topics/chemie/synonyms.tsv from training/data/facts/chemie_aliase.tsv, `language`/`questions`/`synonyms` in topics/chemie/topic.toml; rebuild models/chemie.utki (v2) and models/chemie_cases.tsv; `ut knowledge check --compat` still 3,169 of 3,169.
- [X] T019 CPU smoke run per quickstart §3–4: training/configs/q-smoke.toml (small dims, few steps, chemistry legacy views only), `ut pipeline` exports UTNY v3, cases A pass on the host; commit runtime/tests/fixtures/q_smoke.utny and its case file for CTest.
- [X] T020 [P] tools/device_questions.py (contracts/cli.md) on top of tools/devlib.py: runs a question case file on the board through `/verstehen` and normal answers, compares printed answers, reports lexicon time and total time per question.

**Checkpoint**: an exact-match question round trip works on the host: typed question → lexicon → v3 model → `<fn>` letter marker → resolved key → answer, identical in C and Python.

---

## Phase 3: User Story 1 - Typos, inflected forms, synonyms (Priority: P1) 🎯 MVP

**Goal**: The lexicon finds the intended object for misspelled, inflected, lower-case, umlaut-spelled and synonym mentions; short keys stay exact.

**Independent Test**: `ut questions lexcheck` on robust.tsv (≥ 95 % of typo and inflection items, SC-004), lexicon cases identical in C and Python; with a trained model, F8 on robust.tsv.

- [X] T021 [US1] Robust matching in training/src/ultratiny/questions/lexicon.py per contracts/lexicon.md §1–§3: fold pairs, suffix inflection with the ≥ 3-character rule and topic `inflections`, OSA typo limits (≤ 1 for 4–7, ≤ 2 for ≥ 8 characters, never for < 4, stop words or keys), stop words, weak keys (not at position 0), number words, ranking and up to 4 candidates (`data-model.md` Language data.fold, Language data.suffixes, Language data.stopwords, Language data.numbers, Mention.rank, Mention.candidates). One test per rule in training/tests/test_questions_lexicon.py, incl. the examples of contracts/lexicon.md §3 and spec edge cases (`Co`/`CO`, `Kupferoxid` vs. `Kupfer`, `In welcher …`, `Zypherium`).
- [X] T022 [US1] Synonym entries and the language section in training/src/ultratiny/knowledge/compile.py (contracts/lexicon.md §5 language section incl. topic inflections; `data-model.md` Lexicon entry.synonym); build summary line `Lexikon: … Einträge (… Namen, … Synonyme, … Werte), … B`; rebuild models/chemie.utki and check the size against 58,982 B.
- [X] T023 [US1] Same rules in runtime/src/lexicon.c: fold, inflection, banded OSA DP, stop words, weak keys, numbers, ranking (research R6 pruning: binary search for exact/inflected, distance only for unmatched words ≥ 4 characters with length filter). Regenerate the lexicon case files (mini and chemistry, incl. every robust.tsv question) and make runtime/tests/test_lexicon.c pass in normal and checked builds.
- [X] T024 [US1] Surface noise in training/src/ultratiny/questions/datagen.py: synonyms, inflected forms, umlaut spellings, typos at `typo_rate`, lower case, no punctuation; a lexicon miss turns the target into the unknown text and is counted in `datagen.json` (`data-model.md` Training example.typed, Training example.marked).
- [X] T025 [US1] `ut questions lexcheck` in training/src/ultratiny/questions/commands.py (contracts/cli.md); run it on robust.tsv and record the result per kind in specs/009-fragen-verstehen/measurements.md (new file, sections as in 008); fix misses by rules or synonyms only if they are general (no test-item-specific entries).
- [X] T026 [US1] Host timing of the lexicon: `utiny-host --q-cases` prints lexicon microseconds per question; record median/max for the chemistry cases in measurements.md as the input for the board check (SC-007).

**Checkpoint**: SC-004 lexicon part measurable and met on the PC; C = Python on all lexicon cases.

---

## Phase 4: User Story 2 - Every view askable, incl. reverse and list questions (Priority: P1)

**Goal**: The network can choose all 44 chemistry views; values are found as reverse keys.

**Independent Test**: every view's competency question resolves through the lexicon to its key; reverse.tsv through `lexcheck`; with a trained model, F9 on reverse.tsv.

- [ ] T027 [US2] 👤 Forms for the 17 reverse views and the `hauptgruppe` view in topics/chemie/questions.toml (≥ 10 forms in ≥ 4 families each, `{v}` slot; `data-model.md` Question form.text, Question form.family); a large language model may propose forms, the user reviews them; `ut knowledge build` must accept the topic (every view has forms).
- [X] T028 [US2] Value entries for every relation with a reverse view (enum, text and ref values, number values stay literal) and value-marker resolution by the view's relation in training/src/ultratiny/questions/lexicon.py and runtime/src/lexicon.c (contracts/lexicon.md §2, §4); value surface forms (inflected, number words) in training/src/ultratiny/questions/datagen.py; lexicon cases for reverse.tsv.
- [X] T029 [US2] Competency check through the lexicon: `ut knowledge check` additionally marks every competency question and resolves it with its view; it must yield the competency key (fails the build otherwise). Run for chemistry and the mini topic; add to the CI knowledge step in .github/workflows/ci.yml.

**Checkpoint**: training data covers all views; reverse questions resolve to the right value keys.

---

## Phase 5: User Story 3 - Unsure → unknown, ambiguity, topic checks (Priority: P2)

**Goal**: The board says it does not know instead of guessing.

**Independent Test**: threshold chosen on `val` and stored; F3/F4 on the chemistry suite; console tests for `unsure`, `ambiguous`, codes mismatch and missing lexicon.

- [X] T030 [US3] Margin in path A: `min(top1 − top2 at the <fn> step, at the code step)` in training/src/ultratiny/reference.py and runtime/src/console.c; below meta `margin` print the unknown text only and keep generating silently (contracts/model-io.md §3 path A; `data-model.md` Query.margin, Query.outcome). Console tests and question cases for `unsure`.
- [X] T031 [US3] training/src/ultratiny/questions/threshold.py: choose the threshold on the `val` split (smallest margin with ≤ 1 % wrong facts among accepted answers, research R7), write it into the model meta during `ut pipeline`, report it and the share of answers it turns into unknown in `eval.json`.
- [X] T032 [US3] Outcomes `ambiguous` (two fitting candidates → `fallback_sep` + unknown after the prefix) and `missing` (no lexicon, codes CRC mismatch, wrong topic) in runtime/src/console.c and reference.py, with `/info` and boot texts per contracts/model-io.md §3–§4 (`data-model.md` Query.outcome). Tests in runtime/tests/test_console_logic.c and training/tests/test_questions_lexicon.py.

**Checkpoint**: every non-fact outcome of `data-model.md` Query.outcome is reachable and tested on both sides.

---

## Phase 6: User Story 4 - Chess without code change (Priority: P2)

**Goal**: The chess topic gets a question side from data alone.

**Independent Test**: the chess change set touches only `topics/schach/`, `training/configs/schach-009.toml` and generated files; chess set ≥ 85 % on the PC (SC-006).

- [ ] T033 [US4] Chess question data: topics/schach/questions.toml (14 views, ≥ 10 forms in ≥ 4 families each), topics/schach/synonyms.tsv (`S Pferd own`, …), topics/schach/texts.tsv (greetings, persona, refusals for the chess model), `language`/`questions`/`synonyms` in topics/schach/topic.toml; rebuild models/schach.utki (v2) and models/schach_cases.tsv. Commit separately; no file outside topics/schach/, models/schach* and training/configs/schach-009.toml may change (SC-006).
- [ ] T034 [US4] training/configs/schach-009.toml (2 × 64, ctx 104, ≈ 3,000 steps, research R12); run `ut pipeline` on CPU, record wall time (< 30 min), commit models/schach-009.utny and models/schach-009_qcases.tsv; run `tools/bench.py pc --suite ../bench/suites/schach` and record F1/F3/F8 in measurements.md.
- [ ] T035 [US4] 🔌 Chess on the board: flash models/schach-009.utny and models/schach.utki, run `tools/device_questions.py` with models/schach-009_qcases.tsv (all identical), ask the US4 acceptance questions by hand; record in measurements.md; flash the chemistry files back.

**Checkpoint**: SC-006 met (PC and board).

---

## Phase 7: User Story 5 - Design B and the three-seed comparison (Priority: P3)

**Goal**: A separate classifier picks the view; both designs are measured with three seeds and one is chosen.

**Independent Test**: classifier cases C = Python; comparison report bench/results/009.md with both designs, three seeds each (SC-010).

- [X] T036 [US5] training/src/ultratiny/questions/classifier.py per contracts/classifier-format.md: features, FNV-1a buckets, `EmbeddingBag` + `Linear` training (seeded, CPU), int8 export to UTQC v1 with integer bias and threshold (no float on the board) and the int8-within-1-point check, threshold on `val`, reference inference (`Classifier.from_bytes`, class and margin); `ut questions train-qc` (contracts/cli.md; `data-model.md` Question-understanding component, design B column). Tests in training/tests/test_questions_classifier.py (determinism, header, CRC, int8 check, `text` class unique).
- [X] T037 [US5] runtime/include/utiny_classifier.h and runtime/src/classifier.c (`ut_qc_open` with status OK/MISSING/CORRUPT/WRONG_TOPIC, `ut_qc_classify`, integer only), runtime/tests/test_classifier.c with cases written by the Python reference; CMake incl. checked build.
- [X] T038 [US5] Console path B in runtime/src/console.c per contracts/model-io.md §3 path B (direct render for a view, `<fn>` masked for `text`, `0 tok` statistics, `/info` `Klassifikator: …`, `/verstehen` decision line); runtime/host/utiny_host.c `--qc`; reference.py path B; question cases for B (`ut questions cases --qc`).
- [X] T039 [P] [US5] Firmware and tools: `UT_QC_FLASH_OFFSET 0x110000`, `UT_QC_AREA_SIZE 0x10000`, `UT_QC_MAX 58982` in firmware-nodemcu/include/layout.h; read callback and `ut_qc_open` in firmware-nodemcu/src/main.cpp (boot line); `nodemcu-flash-qc` and `nodemcu-erase-qc` in Makefile; `--qc` in tools/budget_report.py and the CI budget step in .github/workflows/ci.yml.
- [X] T040 [P] [US5] Benchmark subject for path B: `--qc` in training/src/ultratiny/bench/subject.py, tools/bench.py (pc and board) and training/src/ultratiny/bench/board.py; `tools/bench.py report` groups seeds per design and shows mean and spread (`data-model.md` Comparison record.design, Comparison record.seeds, Comparison record.kpis).
- [ ] T041 [US5] Chess design B: `ut questions train-qc` for chess, bench run on bench/suites/schach, record next to design A in measurements.md.
- [ ] T042 [US5] 🖥️ Predecessor: train `chemie-hybrid` with seeds 1234, 2345, 3456 (spec 006 T020, configs/chemie-hybrid.toml, `../tools/spark/train.sh`), copy to models/chemie-hybrid-s{1234,2345,3456}.*, run `tools/bench.py pc` on the chemistry suite for each, commit the results; record 006 SC-001–SC-006 in specs/006-hybrid-chemielehrer/measurements.md.
- [ ] T043 [US5] 🖥️ training/configs/chemie-009.toml (dims as `chemie-hybrid`, `questions = true`); train seeds 1234, 2345, 3456 on the Spark; train the three classifiers on CPU; run `tools/bench.py pc` for A and B per seed (6 results under bench/results/).
- [ ] T044 [US5] Comparison: `tools/bench.py report` → bench/results/009.md/.html against `chemie-nodemcu` and `chemie-hybrid`; apply the FR-012 rule and evaluate every competency question of every chemistry view with the chosen design (SC-005, second part: ≥ 1 correct per view); record the chosen design, the reason and SC-001–SC-005, SC-010 in measurements.md (`data-model.md` Comparison record.choice); copy the chosen seed's files to models/chemie-009.utny (and models/chemie-009.utqc if B), with models/chemie-009_qcases.tsv.

**Checkpoint**: design chosen; chemistry model, image and (if B) classifier committed with cases.

---

## Phase 8: Polish & Cross-Cutting Concerns

- [ ] T045 🔌 Board run of the chosen design: firmware, model, image, classifier (if B); boot lines; `device_questions.py` with models/chemie-009_qcases.tsv (all identical, SC-009); lexicon ≤ 20 ms; `tools/bench.py board` on the chemistry suite (T1 ≤ 2 s, T2 ≥ 5 chars/s, SC-007); budgets with `budget_report.py --qc` (SC-008); record in measurements.md.
- [ ] T046 🔌 Demo bench/demo/009.tsv (FR-019: 10–15 items, ≥ 2 typo/inflection, ≥ 2 reverse/list, 1 synonym, 1 unknown object, 1 off-topic) next to `chemie-nodemcu` with tools/bench_demo.py; commit bench/results/demo_009.md.
- [X] T047 [P] CI: question cases of committed models in the runtime-host job, competency check through the lexicon (T029), classifier budget (T039) in .github/workflows/ci.yml; Makefile target `questions` (build topics, cases).
- [ ] T048 [P] Docs: specs/ROADMAP.md (step 4 status, KPIs F8/F9, decision A/B), README.md, training/README.md, training/SPARK.md (chemie-009 runs), DATA_LICENSES.md (synonym sources), topics/README.md (questions.toml, synonyms.tsv).
- [ ] T049 Final check: `make budget BOARD=nodemcu`, full CTest suite (incl. checked builds), pytest, ruff; CI green; walk through quickstart.md; tick specs/009-fragen-verstehen/checklists/requirements.md and the spec's success criteria in measurements.md.

---

## Dependencies & Execution Order

### Phase dependencies

- **Setup (T001–T006)**: T001–T003 [P]; T004 needs T001–T003 and blocks every task that generates training data (T014 onward may be written, but not run on real data, before T004). T005 and T006 are [P].
- **Foundational (T007–T020)**: T007 → T009 → T010 → T012; T008 alongside T009; T011 after T009; T013 independent of T007–T012; T014 needs T010 and T013; T015 needs T014; T016 needs T011, T012, T013; T017 needs T015 and T016; T018 needs T007 and T009; T019 needs T017 and T018; T020 [P] after T016.
- **US1 (T021–T026)**: after Foundational. T021 → T022 → T023; T024 needs T021; T025 needs T021, T022 and T004; T026 needs T023.
- **US2 (T027–T029)**: after Foundational; T028 builds on T021 (normalisation); T029 needs T027 and T028.
- **US3 (T030–T032)**: after Foundational; T031 needs T030; T032 alongside T030.
- **US4 (T033–T035)**: needs US1–US3 (its commit must come after every code change it relies on, SC-006); T034 needs T033; T035 needs T034 and T020.
- **US5 (T036–T044)**: T036 → T037 → T038; T039 and T040 [P] after T037; T041 needs T036 and T034; T042 can run on the Spark at any time (needs only spec 006 code); T043 needs US1–US3 and T004; T044 needs T040, T042 and T043.
- **Polish (T045–T049)**: T045 needs T044 and T020; T046 needs T045; T047 needs T029, T039; T048 after T044; T049 last.

### User story dependencies

- **US1** is the MVP: robust object finding, measurable without a trained model (lexcheck) and with one.
- **US2** adds views and value matching; independent of US1 except the shared normalisation.
- **US3** needs a v3 model path (Foundational) but no other story.
- **US4** reuses everything; its data commit comes last to prove "no code change".
- **US5** needs US1–US3 for meaningful numbers; its predecessor run (T042) can start now.

## Parallel Examples

```text
Setup:        T001 | T002 | T003 | T005 | T006, then T004
Foundational: (T007→T009→T010→T012) | T013 | T008; T011 after T009; T020 after T016
US1:          T021→T022→T023, with T024 after T021
US2/US3:      T027 (user review) | T030→T031 | T032
US5:          T039 | T040 after T037; T042 on the Spark any time
Polish:       T047 | T048
```

## Implementation Strategy

### MVP first (User Story 1)

1. Setup: test sets drafted, reviewed by the user, pinned.
2. Foundational: UTKI v2, basic lexicon, UTNY v3, generator, console path A, smoke model.
3. US1: robust lexicon in Python and C; lexcheck on robust.tsv.
4. **Stop and validate**: SC-004 lexicon part, C = Python cases (quickstart §2, §4).

### Incremental delivery

1. MVP (US1): robust object finding.
2. US2: all 44 views askable.
3. US3: threshold and honest unknowns.
4. US4: chess proves topic independence.
5. US5: classifier, Spark runs, comparison and choice.
6. Polish: board run, demo, CI, docs.

### Notes

- Spark runs (T042, T043) and board runs (T035, T045, T046) are done by or with the user.
- T042 (`chemie-hybrid` three seeds) is spec 006 T020 with two more seeds; it can start immediately.
- Commit after each task or logical group; the chess data (T033) is its own commit.
