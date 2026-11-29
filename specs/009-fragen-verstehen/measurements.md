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
| CTest | 23 of 23 |
