# Measurements: 009-fragen-verstehen

Host values from the development container (4 CPU cores, Linux x86-64, gcc), 2026-11-29. Board
values (🔌) and Spark runs (🖥️) are filled in by tasks T035, T042, T043, T045 and T046.

## Test sets (T001–T004)

| Set | Rows | Kinds |
|-----|------|-------|
| `bench/suites/chemie/sets/robust.tsv` | 149 | typo 35, inflect 31, lower 21, synonym 16, umlaut 14, nopunct 13, unknown 12, fact (edge cases) 7; 28 views |
| `bench/suites/chemie/sets/reverse.tsv` | 66 | all 17 reverse views, `gruppe_nr`, `hauptgruppe`; 6 keys without a value; 13 shortened lists; 11 number words |
| `bench/suites/schach/` | 41 + 17 + 7 | unseen (all 14 views), robust, offtopic |

Drafted independently of the question forms; existing chemistry pins unchanged, suite version 1.
User review (T004) pending.

## Chemistry image with lexicon (T009, T018, T022)

`uv run ut knowledge build --topic ../topics/chemie --out ../models/chemie.utki`

| Item | Value | Target |
|------|-------|--------|
| Format | UTKI v2, 44 views, all with a letter (26 legacy letters unchanged), codes CRC `52ac9dd5` | |
| Compat with spec 006 | 3,169 of 3,169 identical | 100 % |
| Lexicon | 359 entries (336 names incl. synonyms, 23 values; 28 synonyms), 3,652 B incl. language data and vocabulary | |
| Image | 33,392 B (008: 23,420 B) | ≤ 58,982 B |
| R5 | 10.62 B per answerable fact (008: 7.45 B; the lexicon is counted in R3) | |

## Lexicon alone (T025, SC-004)

`uv run ut questions lexcheck --image ../models/chemie.utki --set …`: marks the question and
resolves the expected view without a network; numbers count when they stay in the line.

| Set | Found | Typo + inflect (SC-004) |
|-----|-------|-------------------------|
| robust.tsv (137 fact items) | 135 (98.5 %) | 64 of 66 = **97.0 %** (≥ 95 %) |
| reverse.tsv (66) | 63 (95.5 %) | – |

Remaining misses: a typo inside a multi-word reaction name ("Verbrennung von Magensium"; typos are
matched for single words only), "Verbrennung des Methans" (name is "… von Methan"), "nur eine
Schale" (articles are not numbers), "zweiwertig" (compound number word) and "Kalkwasser" without
"gelöst". Fixes made while measuring, all general (no test-item-specific entries): question words
from the forms are a vocabulary that is never read as a misspelled name; candidates of different
kinds at the same span are kept together and the view decides; a decimal comma between digits
stays; ordinal number words; synonyms for the "-Ionen" tests and the lye values.

## Parity (T012, T023)

| Check | Result |
|-------|--------|
| `test_lexicon` on `kb_mini.utki` | 242 cases, 0 different (normal and alignment-checked build) |
| `test_lexicon` on `chemie.utki` | 1,332 cases (forms, robust, reverse, unseen, short test), 0 different (both builds) |
| `utiny-host --q-cases` (path A, smoke model, 722 questions) | 0 different (printed answer and margin bits) |
| `utiny-host --q-cases` (tiny v3 fixture, 27 questions: marker, number, value, unsure, unknown, wrong class) | 0 different, normal and checked builds |
| Lexicon time on the host (`--q-cases`) | median 11–13 µs, max 264 µs per question |
| CTest | 25 of 25 |

## Pipeline smoke run (T019)

`uv run ut pipeline --config configs/q-smoke.toml --out runs/q-smoke --device cpu --eval-limit 60`
(1 × 32, 300 steps): datagen → train → UTNY v3 export (meta topic, codes, classes, margin) →
evaluation with the Python console reference → threshold on `val` → re-export → question cases →
budget, 40 s on 4 CPU cores. The model is too small to answer (by design); the run checks the chain.
Generator on chemistry (`chemie-009.toml`, seed 1234): 63,061 training lines, every view, held-back
families 1,277, combos 408, validation 1,933; 148 lines dropped as benchmark questions.

## Design change during implementation (research R1)

Path A appends the lexicon's markers to the typed line instead of replacing mentions in place: the
console feeds typed characters while typing, and an in-place rewrite would re-feed the line at
Enter (≈ 0.2 s per token on the board), which breaks the 2 s first-character budget for questions
with an early name. Design B keeps the in-place marked line (it runs only at Enter).

## Design B classifier (T036–T040)

`uv run ut questions train-qc --data runs/q-chemie/data --out …` on the chemistry generator output
(`chemie-009.toml`, seed 1234), CPU only, about 1 min.

| Item | Value | Target |
|------|-------|--------|
| UTQC v1 size | 13,660 B (512 buckets × 24 int8 embedding, class weights, int32 bias, header) | ≤ 58,982 B |
| Accuracy on `val` | 97.2 % | |
| int8 export against float | same class on every `val` question | within 1 point |
| Held-back question families | 62 % | – (the families never appear in training) |

Parity of path B: 390 question cases from the chemistry classifier (`utiny-host --qc --q-cases`)
and the tiny B fixture (`q_tiny_b_qcases.tsv`): 0 different, normal and checked builds. CTest:
27 of 27 (committed `models/<model>_bqcases.tsv` run with `models/<model>.utqc`).

## Chess (T033, T034, T041, SC-006)

Topic data only (`topics/schach/questions.toml`: 14 views, 10–11 forms each; `synonyms.tsv`: 4
synonyms; `texts.tsv`), `models/schach.utki` v2 (3,832 B, codes CRC `1e9dd6fa`), no code change in
the chess commits (95f9a0b, 3016fec touch only `topics/schach/`, `models/schach*`,
`training/configs/schach-009.toml`). Generator: 7,580 training lines, 345 validation, 69 held-back
family questions; 54 lines dropped as benchmark questions.

| Model | CPU (4 cores) | val | held-back families | Size / arena |
|-------|---------------|-----|--------------------|--------------|
| 2 × 64, 3,000 steps (R12) | 2 min 39 s | 88.1 % | 39.1 % | 88,664 B / 11.5 KB |
| **4 × 128, 6,000 steps (committed)** | 15 min 56 s | 95.9 % | 68.1 % | 602,328 B / 35.5 of 40 KB |

Threshold of the committed model 5.11 (1.2 % of `val` answers turned into unknown). Classifier
(design B): 12,788 B, the same file for both models (same data).

`tools/bench.py pc --suite ../bench/suites/schach` (41 unseen, 17 robust, 7 off-topic):

| Model | Design | F1 | F2 | F3 | F4 | F8 |
|-------|--------|----|----|----|----|----|
| 2 × 64 | A | 43.9 | 2.4 | 85.7 | 51.2 | 35.3 |
| 2 × 64 | B | 70.7 | 4.9 | 100.0 | 7.3 | 76.5 |
| 4 × 128 | A | **70.7** | 7.3 | 85.7 | 17.1 | **82.4** |
| 4 × 128 | B | 68.3 | 2.4 | 100.0 | 7.3 | 76.5 |

**SC-006 (≥ 85 % of the chess acceptance questions) is not met**: 70.7 % with either design.
Lexicon alone finds 38 of 41 unseen questions and 15 of 15 robust fact items, so the gap is the
view choice. Remaining misses of the committed model (A): "Wie bewegt sich …?" / "In welche
Richtungen zieht …?" refused (move view, phrasings outside the forms), start-square questions with
"Wo steht/starten …" refused, profile questions ("Was weißt du über …?") answered with another
view, "Gehört der Turm zu den Leichtfiguren?" answered with the list view, and two objects of the
same class in one question ("Wie viele Bauern ist ein Turm wert?": the first mention wins, a known
limit of the lexicon resolution). More forms per view (written without looking at the test sets,
user review T027) are the next step; they need no code change.

Scoring fix found while measuring (94d2888, before any result was committed): the chess suite
expected only the first value of list answers (`art< Leichtfigur` → "Läufer"), so the full answer
"Läufer und Springer" counted as a wrong fact. `facts.tsv` now has one row per list value and an
answer is correct only with the whole list; chemistry and allgemein are unchanged (one row per fact).

Parity: `q_cases_schach-009` (65 cases, A) and `qb_cases_schach-009` (65 cases, B), 0 different;
`lexicon_schach` 265 cases, 0 different (normal and checked builds). CTest: 31 of 31.
