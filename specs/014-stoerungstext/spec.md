# Feature Specification: Personal Disruption Notice on the NodeMCU (Störungstext)

**Feature Branch**: `claude/spec-014-mobilitaet`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Handoff from "Assess: mobility-domain" (verdict go, idea 1 sharpened to the personal
disruption notice, the owner's release of 2026-12-09, commit 43521b1):
[`.specify/assessments/mobility-domain/decision.md`](../../.specify/assessments/mobility-domain/decision.md)
(sections "Freigabe" and "If go"), [`concept.md`](../../.specify/assessments/mobility-domain/concept.md),
research [`research/2026-12-mobility/03-text-auf-dem-chip.md`](../../research/2026-12-mobility/03-text-auf-dem-chip.md)
(idea 1, design rules) and `research/2026-12-mobility/notes/text/`. "Persönliche Störungsauskunft
auf der NodeMCU: Das Gerät kennt eine Fahrt (Linien, Einstieg, Umstieg, Ziel), hat eine Liste
aktueller Störungen nach VDV 736 / SIRI-SX, deterministischer Code wählt die betroffenen Störungen
aus (höchstens 2–3) und markiert, was betroffen ist; das Sprachmodell schreibt daraus eine
persönliche Nachricht – es wählt aus, ordnet, fasst zusammen und stellt den Bezug zur Fahrt her,
optional in Leichter Sprache. Namen und Zahlen über Platzhalter, Prüfung gegen die Eingabe, sonst
Vorlage."

## Background

The owner's most successful post showed a language model writing readable German on a
microcontroller, but about chemistry, outside his field (mobility). This feature keeps that core and
puts it on a real pain point of public transport: what does today's disruption situation mean for
*my* trip?

A first version of the handoff (one record → one sentence) was too close to a template filler, in
the owner's words. The sharpened version gives the model a job a template cannot do without a
large hand-written table: from a trip and up to three disruptions, decide what matters for this
passenger, in which order, what to merge, and how it relates to the trip.

Example (trip S2 Ostbahnhof → Messe, change to U4 → Zoo; disruptions on S2 and U6):

> „Ihre S2 fährt heute nur bis Messe. Dort fällt auch Ihr Umstieg weg – nehmen Sie ab Messe die U4.
> Die Störung auf der U6 betrifft Sie nicht.“

Division of work (design rule from the research):

| Step | Done by |
|------|---------|
| Trip and disruption list as structured input (VDV 736 / SIRI-SX subset) | data |
| Which disruptions affect the trip, and where (boarding, change, part of the route, destination) | deterministic code, C on the board and Python reference |
| Choice of what to say, order, merging, relation to the trip, style | language model |
| Lines, stops, numbers | placeholders filled from the input, never generated |
| Check of every name and number against the input, fallback template on failure | deterministic code |

The device computes no alternative routes; advice comes only from the disruption records.

What exists and is reused: the character model and runtime of specs/005 (about 0.6 M parameters,
int8, about 5 characters/s, context 104, arena 35.5 KB); slot-marker tokens in the model alphabet
(UTNY v3, specs/009); the benchmark with the S3 grammar rating (specs/007); budget report and parity
tools.

**The bottleneck is the context of 104 tokens.** Trip, 2–3 disruptions and a message of 150–200
characters do not fit into one window. The runtime uses absolute positions and stops at the end of
the context; it has no sliding window. This spec must work with today's kernel and context: specs
011/012 (longer context) are not started and are no dependency. The approach is fixed in FR-008 and
measured first (User Story 5); if it provably does not work, the full version is recorded as a later
stage and reported to "Features" before the scope changes.

Chemistry stays the demo topic and `chemie-nodemcu` stays the baseline. Nothing is replaced.

## Target Board and Budgets *(constitution Principle I)*

| Item | Budget |
|------|--------|
| Board | NodeMCU v2/v3, ESP8266, ~80 KB data RAM, 4 MB flash, no FPU (as specs/005) |
| Model file | ≤ 700 KB (model area of the flash layout, ≤ 672 KB effective) |
| Firmware + model + data, readable in place | ≤ 1 MB flash window |
| RAM arena | ≤ 35 KB, ≥ 10 % reserve of 40 KB (roadmap rule 4); context stays 104 |
| Speed | T1 and T2 measured; a message of 150–200 characters expected in about 30–40 s |

No budget is raised by this feature.

## Clarifications

### Session 2026-12-09

(filled by `/speckit-clarify`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Personal message for a known trip (Priority: P1)

At a trade fair or in a video, the owner selects a trip and a disruption situation on the NodeMCU
console (one of the stored demo situations, or typed in a compact form). The board writes a personal
message of 150–200 characters, live, character by character: which disruptions affect this trip,
where, what to do (advice from the record), and, if useful, that another disruption does not affect
the passenger. Wi-Fi stays off.

**Why this priority**: This is the PoC: readable German text from a chip that selects, orders and
relates facts, in the owner's field.

**Independent Test**: Flash firmware and model, run the command for the demo situations, check that
each message mentions every affected disruption, presents no unaffected one as affected, and that
all lines, stops and numbers equal the input.

**Acceptance Scenarios**:

1. **Given** the example trip and situation, **When** the command runs, **Then** the message says
   that the S2 ends at Messe, that the change is affected, advises the U4 from Messe, and does not
   present the U6 disruption as affecting the trip.
2. **Given** a situation with no affected disruption, **When** the command runs, **Then** the
   message says the trip is not affected (and may name the unaffected disruptions).
3. **Given** a generated message that fails the check, **When** the command runs, **Then** the board
   prints the fallback template message for the situation and says that it did.
4. **Given** the same situation and seed, **When** the command is repeated, **Then** the message is
   identical.

---

### User Story 2 - Prove it is not a template (Priority: P1)

The owner shows a report that answers the objection "that is a template with printf": correct
messages for situation combinations never seen in training, the number of different correct
wordings per situation, and the comparison with a template baseline that would need N hand-written
templates for the same coverage.

**Why this priority**: The owner's own objection led to this version; without the proof the demo
loses its point.

**Independent Test**: Run the benchmark suite on the PC on held-out combinations; count distinct
correct messages per situation over several seeds; count the templates of the baseline.

**Acceptance Scenarios**:

1. **Given** situation combinations held out of training, **When** the evaluation runs, **Then**
   the report gives the share of correct messages on them.
2. **Given** each test situation and several seeds, **When** the evaluation runs, **Then** the report
   gives the number of distinct correct wordings per situation and the template count of the
   baseline.

---

### User Story 3 - Leichte Sprache (Priority: P2)

The owner requests the same situation in Leichte Sprache. The board writes short main clauses
without subordinate clauses, with the same facts.

**Why this priority**: Two styles from one input are visible added value and a real need; the PoC
works without it.

**Independent Test**: Run both styles for the demo situations; the Leichte Sprache output has no
subordinate clause and passes the same checks.

**Acceptance Scenarios**:

1. **Given** the example situation, **When** Leichte Sprache is requested, **Then** the output has
   only short main clauses and the same affected disruptions, line names and advice.

---

### User Story 4 - Same message on PC and board (Priority: P2)

A developer runs the PC reference with the same model, situation, style and seed and gets the
identical output, including the affected-filter result and the fallback decision (Constitution III).

**Why this priority**: Core guarantee; makes the PC evaluation valid for the board.

**Independent Test**: Compare PC and board output for the parity and demo situations.

**Acceptance Scenarios**:

1. **Given** the parity situations, **When** PC and board run, **Then** filter result, message and
   fallback flag are identical.

---

### User Story 5 - Context probe before the full build (Priority: P1)

Before the full data and training work, a small probe shows that trip, 2–3 disruptions and a
150–200-character message work within today's context of 104 tokens with the approach of FR-008:
input length in tokens, tokens per message part, and correctness of a small model on a small
corpus.

**Why this priority**: The handoff names the context as the largest open question; everything else
depends on it.

**Independent Test**: Encode the demo situations and a sample of generated ones; measure the token
budget per window; train a quick CPU model and check the share of complete, correct messages.

**Acceptance Scenarios**:

1. **Given** the encoding, **When** the probe runs, **Then** every window (input plus generated part)
   of every sample situation fits in 104 tokens, and the report gives the distribution.
2. **Given** the probe result, **When** it shows the approach cannot work, **Then** the full version
   is recorded as a later stage and "Features" is told before the scope changes.

---

### Edge Cases

- **No affected disruption**: a short "your trip is not affected" message; unaffected disruptions
  may be named as such.
- **More than 3 disruptions in the list**: the filter passes at most 3 affected ones (ordered by a
  fixed rule, e.g. position on the trip); the others are not mentioned; the message may say that
  there are more.
- **Two disruptions on the same line or section**: the model may merge them; the check still
  requires each affected one to be mentioned (by its line/section or cause).
- **Disruption affects the change stop but not the lines**: marked as "change affected" by the
  filter; the message must relate it to the change.
- **Advice missing in the record**: no advice in the message; the device never invents a route.
- **Model writes a name or number not in the input, swaps from/to stops, or drops an affected
  disruption**: check fails; fallback.
- **Message would exceed the context or 200 characters**: generation of the current part stops; an
  incomplete message is a fallback.
- **Grammatical gender and case of filled names** ("die S2", "der Bus 100", "am Hauptbahnhof"): the
  input carries the needed grammatical data so the model can choose article and case.
- **Cause or effect not in the closed list**: rejected at input with a clear message.

## Requirements *(mandatory)*

### Functional Requirements

**Input and data**

- **FR-001**: A trip schema MUST be defined: line(s), boarding stop, change stop(s), destination.
  A disruption schema MUST be defined as a subset of VDV 736 / SIRI-SX: cause (closed list), line,
  section (from stop, to stop), effect (closed list with optional number), advice (closed list with
  optional line or place). The schema names the VDV 736 elements it maps.
- **FR-002**: Cause, effect and advice lists (about 30 causes, 10 effects, 8 kinds of advice) MUST be
  written for this project (`own`).
- **FR-003**: Line and stop names MUST come from a real open timetable feed of one city or region,
  with its licence and attribution entered in `DATA_LICENSES.md` before use (see Clarifications).
- **FR-004**: A reproducible generator MUST produce situations (trip × 1–3 disruptions from a list
  that also holds unaffected ones) with real names, split into training, validation and test; a set
  of situation combinations (kinds of affectedness × number of disruptions × effects) MUST be held
  out of training entirely.

**Affected filter**

- **FR-005**: Deterministic code MUST select the disruptions that affect the trip (match of line and
  section with the trip), at most 3, and mark what is affected (boarding, change, part of the route,
  destination) and which listed disruptions are not affected; implemented in C for the board and in
  Python as reference, with identical results (parity cases).
- **FR-006**: The language model MUST NOT decide whether a disruption affects the trip; it receives
  the filter result.

**Message frames and training**

- **FR-007**: Target messages MUST be built from frames with placeholders produced by a local
  Apache-2.0 LLM listed in `DATA_LICENSES.md`, in two styles (standard, Leichte Sprache), filtered
  automatically (placeholders complete and in their slots, no digits or names outside placeholders,
  every affected disruption covered, alphabet, length) and spot-checked by a person; no fact value
  MAY come from the LLM. `DATA_LICENSES.md` MUST be extended to allow such frames (today LLM output
  is allowed only for questions). Frames MUST show selection, ordering and merging, not one fixed
  sentence per disruption.
- **FR-008**: Context approach (decided here, verified by User Story 5 first): the input is encoded
  very compactly, one token per line, stop, cause, effect and affectedness mark (placeholder tokens
  for names and numbers); the message is written **part by part** (one sentence or clause per
  window), each window holding the compact input, a short mark of what the previous parts already
  covered, and the new part. The model chooses which affected item the next part covers and when the
  message ends; the code only keeps the record of what was covered. Each window MUST fit in 104
  tokens.
- **FR-009**: A model MUST be trained with the existing pipeline (CPU for small runs, DGX Spark for
  real runs) and exported in the board's model format; the corpus size MUST be measured at about 1, 3
  and 10 MB and the choice documented.

**Generation, check and fallback**

- **FR-010**: The board MUST offer a console command that takes a trip and a disruption list (a
  stored demo situation or a documented compact typed form) and a style, runs the filter, and writes
  the message live, filling placeholders from the input.
- **FR-011**: Before a message is shown as final, a check MUST verify: every affected disruption is
  mentioned; no unaffected disruption is presented as affected; every name and number equals the
  input and stands in its slot; no other name or number appears. On failure the board MUST print the
  fallback template message for the situation and say that it did.
- **FR-012**: A template baseline MUST exist that produces a correct message for every situation
  shape of the schema, in both styles; it is the fallback and the comparison in SC-003. The number of
  templates it needs is reported.
- **FR-013**: The PC reference MUST produce the identical output (filter result, message, fallback
  flag) for the same model, situation, style and seed (Constitution III); parity cases MUST be added
  to the parity tests.
- **FR-014**: Runtime and firmware MUST NOT contain anything specific to disruptions (roadmap rule
  6) beyond what is given as data: schemas, lists, names, templates and the matching rules of the
  filter are data or configuration; the command, the part-by-part generation, placeholder fill and
  check work for any input schema given as data.
- **FR-015**: If the input path needs a change to the UTNY format, the spec MUST record the reason,
  and format version, exporter, loader and parity vectors MUST change in the same change
  (Constitution IV).

**Measurement and demo**

- **FR-016**: A benchmark suite (specs/007 format) MUST hold unseen situations, including the
  held-out combinations, and measure: fact accuracy after check, fallback share, content correctness
  (affected all mentioned, none unaffected presented as affected) before the check, correctness on
  held-out combinations, distinct correct wordings per situation, S3 grammar on a sample of at least
  20 unseen situations per style rated by the procedure of specs/007, share of Leichte Sprache
  sentences without subordinate clause, message lengths, tokens per window, T1 and T2 and time per
  message on the board, arena and flash. Results go to `bench/results/`, the report to the spec
  directory.
- **FR-017**: A demo script of 10–15 situations (trips × 1–3 disruptions, including at least one
  unaffected disruption and one "not affected" case) MUST run on the NodeMCU next to `chemie-nodemcu`
  (roadmap rule 2), with expected outputs from the PC reference; the owner MUST review each case as a
  domain expert, and the review MUST be recorded.

**Boundaries**

- **FR-018**: Boundary to spec 010 ("Antworten bauen"): this spec builds only what the disruption
  notice needs (schemas, filter, part-by-part generation, placeholder fill, check with template
  fallback, training data for this text type). General grammar templates with inflection rules and
  multi-fact answers to questions for any topic stay with spec 010, which may later reuse the
  placeholder fill, the check and the part-by-part generation. 010 remains its own spec.
- **FR-019**: If the context probe (User Story 5) shows the approach cannot meet the success
  criteria with today's context, the full version MUST be recorded as a later stage (tied to the
  longer context of specs 011/012) and reported to "Features" before any scope change.

### Key Entities

- **Trip** (Fahrt): lines, boarding stop, change stop(s), destination; names from the feed with
  grammatical data.
- **Disruption** (Störung): cause, line, section, effect (+ number), advice (+ line or place).
- **Situation** (Lage): one trip and a disruption list of 1–3 (plus unaffected ones); the unit of
  generation, test and demo.
- **Filter result**: affected disruptions (≤ 3) with what is affected, unaffected disruptions.
- **Message frame**: target text with placeholders, style, source (`llm:<model>`), review status.
- **Template baseline**: per situation shape and style, written by the project.
- **Output**: message, style, fallback flag, check result, parts, time.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In 100 % of the shown messages (after the check) all lines, stops and numbers equal the
  input, every affected disruption is mentioned and no unaffected one is presented as affected; the
  fallback share on unseen situations is measured and is at most 20 %.
- **SC-002**: On held-out situation combinations, the share of messages that pass the check without
  fallback is at most 10 percentage points below that on seen combinations.
- **SC-003**: Per test situation, the model produces at least 3 distinct correct wordings over 5
  seeds on average, and the report compares this with the number of templates the baseline needs for
  the same coverage.
- **SC-004**: At least 85 % of the rated standard messages and at least 85 % of the rated Leichte
  Sprache messages on unseen situations are "grammar ok" by the S3 procedure (today: 100 % for
  `chemie-nodemcu` on short answers, 65 % for the general model `nodemcu`; baseline report).
- **SC-005**: 100 % of the Leichte Sprache sentences have no subordinate clause (automatic count),
  and their mean sentence length is shorter than in the standard style.
- **SC-006**: Every window fits in 104 tokens; a message of 150–200 characters is complete on the
  board in a measured time, expected about 30–40 s; T1 and T2 are reported.
- **SC-007**: The budget gate holds: RAM arena ≤ 35 KB with ≥ 10 % reserve; model, firmware and data
  within the flash limits above.
- **SC-008**: PC and board give identical outputs (filter, message, fallback flag) for all parity and
  demo situations.
- **SC-009**: The owner accepts all 10–15 demo situations as correct and fit for passengers.
- **SC-010**: No disruption-specific code in runtime or firmware (reviewed in the diff); every data
  source is in `DATA_LICENSES.md`.

## Assumptions

- The model kernel and size stay those of `chemie-nodemcu` (4 × 128, context 104); specs 011/012 are
  no dependency.
- Placeholders use the slot-marker tokens that UTNY v3 already has (up to 17 per model); a compact
  situation (trip plus 3 disruptions) needs fewer distinct names per window than that, so the input
  path may need no format change; the probe checks this first (FR-015).
- Re-reading the compact input for each part costs prefill time on the board; this is part of the
  measured time per message (SC-006).
- Target values (fallback ≤ 20 %, S3 ≥ 85 %, ≥ 3 wordings) are proposals for the first PoC with
  today's kernel and are confirmed or changed in Clarifications.
- Grammar is rated by the S3 procedure of specs/007 (one rater, `grammar_ok` yes/no); the research
  suggests two raters on 100 sentences, which the owner may add.
- Board measurements and the owner's review need the owner's hardware and time; the coding session
  prepares everything that runs on the PC and records what is left for the board.
- Out of scope: more than 3 disruptions per message; route computation; free dialogue; speech output;
  real-time link to SIRI/VDV interfaces; ESP32-S3; changing the demo topic chemistry or the
  `chemie-nodemcu` baseline; raising budgets; LinkedIn texts. A claim like "smallest documented
  device writing German text" is only made with "to my knowledge".
