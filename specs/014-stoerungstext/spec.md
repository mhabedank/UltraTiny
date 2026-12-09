# Feature Specification: Disruption Notice Writer on the NodeMCU (Störungstext)

**Feature Branch**: `claude/spec-014-mobilitaet`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Handoff from "Assess: mobility-domain" (verdict go, idea 1, the owner's release of
2026-12-09): [`.specify/assessments/mobility-domain/decision.md`](../../.specify/assessments/mobility-domain/decision.md)
(sections "Freigabe" and "If go"), [`concept.md`](../../.specify/assessments/mobility-domain/concept.md),
research [`research/2026-12-mobility/03-text-auf-dem-chip.md`](../../research/2026-12-mobility/03-text-auf-dem-chip.md)
(idea 1, design rules) and `research/2026-12-mobility/notes/text/`. "Ein Störungs-Anzeiger auf der
NodeMCU. Eingabe ist ein Störungsdatensatz nach dem Schema von VDV 736 bzw. SIRI-SX: Ursache, Linie,
Abschnitt von Halt bis Halt, Auswirkung, Empfehlung. Das Sprachmodell schreibt daraus einen
Fahrgastsatz mit 60–130 Zeichen, auf Wunsch zusätzlich in Leichter Sprache. Linien, Halte und Zahlen
kommen über Platzhalter aus dem Datensatz, nie frei vom Modell. Eine Prüfung vergleicht jede Zahl und
jeden Namen mit dem Datensatz. Schlägt sie fehl, wird eine Vorlage ausgegeben."

## Background

The owner's most successful post showed a language model writing readable German on a
microcontroller, but about chemistry, outside his field (mobility). This feature keeps that core,
a language model writing German text on the ESP8266, and puts it on a real pain point of public
transport: disruption notices for passengers.

Operators describe a disruption as a structured record: cause, affected line, section from stop to
stop, effect (cancelled, reduced frequency, diversion) and advice (alternative line, replacement
bus). In Germany this is VDV 736, the German profile of the European SIRI-SX interface (research,
idea 1). Today these records become passenger text through fixed templates or cloud services
(DB invests 50 M€ until 2027 in better customer communication; DB Regio translates disruption
notices into Leichte Sprache with a web service).

Example:

| | Text |
|---|---|
| Record | cause = Weichenstörung, line = S2, section = Ostbahnhof–Messe, effect = every 20 minutes, advice = U4 |
| Standard | „Wegen einer Weichenstörung fährt die S2 zwischen Ostbahnhof und Messe nur alle 20 Minuten. Bitte nutzen Sie die U4.“ |
| Leichte Sprache | „Die S2 hat eine Störung. Sie fährt nur alle 20 Minuten. Bitte nehmen Sie die U4.“ |

The design rule from the research: the model writes only the sentence around the facts. Lines,
stops, numbers and times come from the record through placeholders and are filled in by the
firmware; a check compares every number and name in the finished sentence with the record and
falls back to a fixed template if anything differs. This makes "every number is right" a
guarantee, not a hope, and leaves the model the part a small model does well: short, formulaic
sentences with correct articles and cases (TinyStories, SumTime; research, "Warum nur kurze
Sätze").

What exists and is reused: the character model and runtime of specs/005 (about 0.6 M parameters,
int8, about 5 characters/s, context 104, arena 35.5 KB); slot-marker tokens in the model alphabet
(UTNY v3, specs/009) that can stand for placeholders; the benchmark with the S3 grammar rating
(specs/007); budget report and parity tools.

Main risk named by the research: the objection "a printf template can do that". The demo must show
what a template cannot without much hand work: many combinations, two styles from one record,
correct articles and cases after prepositions ("zwischen dem …", "ab der …").

Chemistry stays the demo topic and `chemie-nodemcu` stays the baseline. Nothing is replaced.

## Target Board and Budgets *(constitution Principle I)*

| Item | Budget |
|------|--------|
| Board | NodeMCU v2/v3, ESP8266, ~80 KB data RAM, 4 MB flash, no FPU (as specs/005) |
| Model file | ≤ 700 KB (model area of the flash layout, ≤ 672 KB effective) |
| Firmware + model + data, readable in place | ≤ 1 MB flash window |
| RAM arena | ≤ 35 KB, ≥ 10 % reserve of 40 KB (roadmap rule 4) |
| Speed | T1 and T2 measured; one sentence expected in about 12–26 s |

No budget is raised by this feature.

## Clarifications

### Session 2026-12-09

(filled by `/speckit-clarify`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Turn a disruption record into a passenger sentence (Priority: P1)

At a trade fair or in a video, the owner enters a disruption record on the NodeMCU console (or
picks one of the stored demo records). The board writes a German passenger sentence of 60–130
characters, character by character, live on the console. Line, stops and numbers in the sentence
are exactly those of the record. Wi-Fi stays off.

**Why this priority**: This is the PoC: readable German text from a chip, in the owner's field,
on a problem every public-transport professional knows.

**Independent Test**: Flash firmware and model, run the command for the demo records, check that
every output is a complete, readable sentence whose lines, stops and numbers equal the record.

**Acceptance Scenarios**:

1. **Given** a flashed NodeMCU with Wi-Fi off, **When** the owner enters the record of the example
   above, **Then** the board writes a sentence that names the cause, S2, Ostbahnhof, Messe, 20
   minutes and U4, and only these values.
2. **Given** a record whose generated sentence fails the check, **When** the command runs, **Then**
   the board prints the fallback template sentence for that record and marks it as fallback.
3. **Given** the same record and seed, **When** the command is repeated, **Then** the sentence is
   identical.

---

### User Story 2 - Same record, Leichte Sprache (Priority: P2)

The owner asks for the same record in Leichte Sprache. The board writes short main clauses without
subordinate clauses, with the same facts.

**Why this priority**: Two styles from one record are the visible answer to "a template can do
that", and Leichte Sprache is a real need (DB Regio uses a cloud service for it); the PoC works
without it.

**Independent Test**: Run the command in both styles for the demo records; the Leichte Sprache
output has no subordinate clause and passes the same fact check.

**Acceptance Scenarios**:

1. **Given** the example record, **When** Leichte Sprache is requested, **Then** the output has
   only main clauses, each short, and names the same line, number and advice.

---

### User Story 3 - Show that it is correct and readable (Priority: P1)

The owner shows a measurement report: on records never seen in training, the share of sentences
rated grammatical (S3), the share of fallbacks, the share of sentences with all facts right after
the check (must be 100 %), sentence lengths, and time per sentence on the board.

**Why this priority**: The numbers make the demo credible to professionals and are the content of
the post ("und jede Zahl stimmt").

**Independent Test**: Run the benchmark suite on the PC; rate the S3 sample; measure T1/T2 on the
board.

**Acceptance Scenarios**:

1. **Given** the suite of unseen records, **When** the evaluation runs, **Then** the report lists
   S3, fallback share, fact accuracy, length distribution, and compares with the template-only
   output.

---

### User Story 4 - Same sentence on PC and board (Priority: P2)

A developer runs the PC reference with the same model, record, style and seed and gets the
identical sentence, including the fallback decision (Constitution III).

**Why this priority**: Core guarantee of the project; makes the PC evaluation valid for the board.

**Independent Test**: Compare PC and board output for the parity and demo records.

**Acceptance Scenarios**:

1. **Given** the parity records, **When** PC and board generate, **Then** all outputs are identical.

---

### Edge Cases

- **Record does not fit the context** (long stop names): placeholders are single tokens, so names
  do not use context; if record plus sentence still exceed the context, the record encoding is
  shortened, never the facts dropped. The limit is reported.
- **Model writes a number or name that is not in the record**: the check fails, the fallback
  template is printed.
- **Model leaves out a fact of the record** (e.g. the advice): counted as failed check; fallback.
- **Placeholder used twice or in the wrong slot** (from-stop and to-stop swapped): failed check;
  fallback.
- **Grammatical gender and case of filled names** ("die S2", "der Bus 100", "am Hauptbahnhof"):
  the record carries the needed grammatical data (e.g. gender of the line type) so the model can
  choose article and case; wrong case after fill counts against S3, not against facts.
- **Record field missing** (no advice, no section): sentence without that part; template covers
  the same subset.
- **Cause or effect not in the closed list**: rejected at input with a clear message.
- **Sentence too long** (over 130 characters or context end): generation stops, the check runs on
  what is complete; an incomplete sentence is a fallback.
- **Several disruptions at once**: out of scope; one record per sentence.

## Requirements *(mandatory)*

### Functional Requirements

**Record and data**

- **FR-001**: A disruption record schema MUST be defined as a subset of VDV 736 / SIRI-SX: cause
  (closed list), line, section (from stop, to stop), effect (closed list with optional number, e.g.
  frequency in minutes, delay, time), advice (closed list with optional line or place, e.g.
  alternative line, replacement bus stop). The schema names which VDV 736 elements it maps.
- **FR-002**: Cause, effect and advice lists (about 30 causes, 10 effects, 8 kinds of advice, as
  the research suggests) MUST be written for this project (`own`).
- **FR-003**: Line and stop names MUST come from a real open timetable feed of one city or region,
  with its licence and attribution entered in `DATA_LICENSES.md` before use (see Clarifications).
- **FR-004**: A reproducible generator MUST produce training, validation and test records by
  combining causes, effects, advice and real names; test records MUST use combinations (and,
  where possible, names) not seen in training.

**Sentence frames and training**

- **FR-005**: Sentence frames with placeholders MUST be produced by a local Apache-2.0 LLM listed in
  `DATA_LICENSES.md`, in two styles (standard, Leichte Sprache), filtered automatically (length,
  placeholders complete, no digits or names outside placeholders, alphabet) and spot-checked by a
  person; no fact value MAY come from the LLM. `DATA_LICENSES.md` MUST be extended to allow such
  frames (today LLM output is allowed only for questions).
- **FR-006**: A model MUST be trained on record → sentence pairs with the existing pipeline (CPU
  for small runs, DGX Spark for real runs) and exported in the board's model format; the corpus
  size MUST be measured at about 1, 3 and 10 MB and the choice documented.
- **FR-007**: Record and sentence MUST fit in the model context of the board (104 characters at
  today's budget); placeholders count as one token.

**Generation, check and fallback**

- **FR-008**: The board MUST offer a console command that takes a record (typed in a documented
  compact form, or one of the stored demo records) and a style, and writes the sentence live,
  filling placeholders with the record's values.
- **FR-009**: Before a sentence is shown as final, a check MUST compare every number and every name
  in it with the record: every value of the record that the style requires appears, no other number
  or name appears, each placeholder is in its slot. On failure the board MUST print the fallback
  template sentence of the record and say that it did.
- **FR-010**: A fallback template MUST exist for every record shape of the schema, in both styles.
- **FR-011**: The PC reference MUST produce the identical output (sentence, fallback decision) for
  the same model, record, style and seed (Constitution III); parity cases MUST be added to the
  parity tests.
- **FR-012**: Runtime and firmware MUST NOT contain anything specific to disruptions (roadmap rule
  6): schema, lists, names and templates are data or configuration; the command, placeholder fill
  and check work for any record schema given as data.
- **FR-013**: If the input path needs a change to the UTNY format, the spec MUST record the reason,
  and the format version, exporter, loader and parity vectors MUST change in the same change
  (Constitution IV).

**Measurement and demo**

- **FR-014**: A benchmark suite (specs/007 format) MUST hold unseen records and measure: fact
  accuracy after check, fallback share, S3 grammar on a sample of at least 20 unseen records per
  style rated by the procedure of specs/007, share of Leichte Sprache sentences without subordinate
  clause, length distribution, T1 and T2 on the board, arena and flash. Results go to
  `bench/results/`, the report to the spec directory.
- **FR-015**: A demo script of 10–15 disruption records MUST run on the NodeMCU next to
  `chemie-nodemcu` (roadmap rule 2), with expected outputs from the PC reference; the owner MUST
  review each case as a domain expert, and the review MUST be recorded.
- **FR-016**: The report MUST compare the model output with the fallback templates alone on the
  same records (variety of wording, S3), so the difference to "printf" is shown with numbers.

**Boundary to spec 010**

- **FR-017**: This spec builds only what the disruption notice needs: the record schema, the
  placeholder fill, the fact check with fallback, and the training data for this text type.
  General grammar templates with inflection rules, several facts per answer for any topic, and
  answers to questions stay with spec 010 ("Antworten bauen"), which may later reuse the
  placeholder fill and the fact check. 010 remains its own spec.

### Key Entities

- **Disruption record** (Störungsdatensatz): cause, line, from stop, to stop, effect (+ number),
  advice (+ line or place); grammatical data for names (e.g. gender of line type).
- **Closed lists**: causes, effects, kinds of advice, each with a code and German word forms.
- **Name list**: lines and stops from the chosen feed, with source and licence.
- **Sentence frame**: a sentence with placeholders, style, source (`llm:<model>`), review status.
- **Fallback template**: per record shape and style, written by the project.
- **Output**: sentence, style, fallback flag, check result, time.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In 100 % of the shown sentences (after the check) all lines, stops and numbers equal
  the record; the fallback share on unseen records is measured and is at most 10 %.
- **SC-002**: At least 90 % of the rated standard sentences and at least 90 % of the rated Leichte
  Sprache sentences on unseen records are "grammar ok" by the S3 procedure (today: 100 % for
  `chemie-nodemcu` on its short answers, 65 % for the general model `nodemcu`; baseline report).
- **SC-003**: 100 % of the Leichte Sprache sentences have no subordinate clause (automatic count),
  and their mean sentence length is shorter than in the standard style.
- **SC-004**: T1 and T2 are measured on the board; a sentence of 60–130 characters is complete in
  about 12–26 s.
- **SC-005**: The budget gate holds: RAM arena ≤ 35 KB with ≥ 10 % reserve; model, firmware and
  data within the flash limits above.
- **SC-006**: PC and board give identical outputs for all parity and demo records.
- **SC-007**: The owner accepts all 10–15 demo cases as correct and fit for passengers.
- **SC-008**: No disruption-specific code in runtime or firmware (reviewed in the diff); every data
  source is in `DATA_LICENSES.md`.

## Assumptions

- The model kernel and size stay those of `chemie-nodemcu` (4 × 128, context 104); a better kernel
  is roadmap steps 6–8 (specs 011–013), not this spec.
- Placeholders use the slot-marker tokens that UTNY v3 already has (up to 17 per model), so the
  input path may need no format change; the plan checks this first (FR-013).
- 104 characters hold a compact record (codes plus placeholders) and a sentence of about 90
  characters written with placeholders; filled names make the printed sentence longer than the
  context use. The plan verifies this with real frames first.
- Grammar is rated by the S3 procedure of specs/007 (one rater, `grammar_ok` yes/no); the research
  suggests two raters on 100 sentences, which the owner may add.
- Board measurements and the owner's review need the owner's hardware and time; the coding session
  prepares everything that runs on the PC and records what is left for the board.
- Out of scope: several disruptions in one text; free dialogue; speech output; real-time link to
  SIRI/VDV interfaces; ESP32-S3; changing the demo topic chemistry or the `chemie-nodemcu`
  baseline; raising budgets; LinkedIn texts. A claim like "smallest documented device writing
  German text" is only made with "to my knowledge" (the research could not rule out predecessors).
