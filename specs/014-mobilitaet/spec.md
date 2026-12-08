# Feature Specification: Mobility Topic (Rules for Small Vehicles, Licences and Speed Limits)

**Feature Branch**: `claude/spec-014-mobilitaet`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Handoff from "Assess: mobility-domain" (verdict go, option A):
[`.specify/assessments/mobility-domain/decision.md`](../../.specify/assessments/mobility-domain/decision.md),
research [`research/2026-12-mobility/README.md`](../../research/2026-12-mobility/README.md).
"Ein neues Thema unter `topics/` (Arbeitsname mobilitaet), nur Daten, wie bei Schach: Fahrzeugtypen
Fahrrad, Pedelec, S-Pedelec, E-Scooter, Mofa, Moped und Lastenrad mit ihren Regeln, dazu
Führerscheinklassen, Tempolimits nach Fahrzeug- und Straßenart und die EU-Fahrzeugklassen M/N/O/L.
Unter 300 Fakten, ca. 2 KB. Quellen StVO, FeV, eKFV, VO (EU) 2018/858 und eigene Fakten. Dazu Fragen
und Synonyme (Spec 009), ein kleines Modell auf der CPU, eine Benchmark-Suite (Spec 007) und ein
Demo-Skript mit 10–15 Fragen für die NodeMCU, das der Inhaber fachlich abnimmt."

## Background

The project owner shows UltraTiny with chemistry, a field outside his own (mobility). He can only
check chemistry answers against sources, and the demo does not speak to his professional audience.
The assessment looked for a mobility topic that fits an offline fact system (object × relation →
value, stable definitions, no live data), is clear on licensing under today's list
(`DATA_LICENSES.md`) and can be reviewed by the owner himself.

The research ranked "Wer darf was womit wie schnell?" first: small vehicles and their rules, driving
licence classes, speed limits by vehicle and road type, and the EU vehicle categories. These are
under 300 facts (about 2 KB), taken from statutes and regulations that are not protected by
copyright (§ 5 Abs. 1 UrhG), and each answer can be checked by a domain expert. The chess topic
(specs/008, specs/009) showed that a new topic needs no code: data, question forms, synonyms, a
CPU-trained model and a benchmark suite. This spec repeats that with a topic built differently from
chess: many yes/no and number values (ages, km/h, kW), conditions ("only where allowed by sign"),
and a dated legal state.

Chemistry stays the demo topic and the measurement baseline (`chemie-nodemcu`); chess stays the
test topic. Mobility is added, nothing is replaced.

Known risks from the research: rules change (the eKFV amendment applies in parts from
**01.03.2027**; the EU driving-licence directive 2025/2205 is phased in until about 2030); one
popular guide (PC-Welt) mixes up Pedelec and S-Pedelec; § 3 StVO, § 6 FeV and the eKFV amendment
were not read in their wording during research (blocked pages).

## Clarifications

### Session 2026-12-08

(filled by `/speckit-clarify`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ask the board about small vehicles (Priority: P1)

A visitor at a trade fair, a bike shop or a driving school asks the NodeMCU short questions about
small vehicles: "Braucht ein S-Pedelec einen Helm?", "Ab wie viel Jahren darf ich E-Scooter
fahren?", "Wie schnell darf ein Mofa fahren?", "Darf ein S-Pedelec auf den Radweg?". The board
answers each with one short, correct sentence and states the legal basis or date where it matters.
Typos, inflected forms and other words ("E-Roller", "Speedpedelec", "S Pedelek") work as well.

**Why this priority**: This is the core of the demo for the owner's audience; it alone delivers
the value of the assessment (a mobility demo the owner can review himself).

**Independent Test**: Build the topic image, train the small model on CPU, ask the small-vehicle
questions of the suite on the PC runtime; every answer is either correct or an honest refusal.

**Acceptance Scenarios**:

1. **Given** the mobility image and model, **When** asked "Braucht man für ein Pedelec einen
   Führerschein?", **Then** the answer says no licence is needed (Pedelec up to 25 km/h counts as a
   bicycle).
2. **Given** the same, **When** asked "Braucht ein S-Pedelec ein Versicherungskennzeichen?",
   **Then** the answer says yes.
3. **Given** the same, **When** asked "Ab welchem Alter darf man E-Scooter fahren?", **Then** the
   answer gives 14 years.
4. **Given** the same, **When** asked with a typo or another word ("Helmpflicht beim Speedpedelek?"),
   **Then** the answer is the same as for the clean question.

---

### User Story 2 - Licence classes, speed limits and vehicle categories (Priority: P2)

The owner or a fleet or charging-infrastructure professional asks about driving-licence classes
("Ab wann darf ich A2 machen?", "Was darf ich mit Klasse AM fahren?"), speed limits by vehicle and
road type ("Wie schnell darf ein Lkw über 3,5 t außerorts fahren?") and EU vehicle categories
("Was ist ein N1-Fahrzeug?", "Welche Klasse hat ein Anhänger bis 750 kg?"). Reverse questions list
the matching objects ("Welche Fahrzeuge brauchen ein Versicherungskennzeichen?").

**Why this priority**: Makes the topic a "jargon translator" for the owner's field and tests the
knowledge kit with reverse views and number values; the demo works without it.

**Independent Test**: Ask the licence, speed and category questions of the suite on the PC runtime;
check facts against the primary sources listed per fact.

**Acceptance Scenarios**:

1. **Given** the image, **When** asked "Ab wie viel Jahren gibt es den Führerschein A2?", **Then**
   the answer gives the minimum age from § 10 FeV.
2. **Given** the image, **When** asked "Was ist ein M1-Fahrzeug?", **Then** the answer gives the
   definition from VO (EU) 2018/858 in short form.
3. **Given** the image, **When** asked "Welche Fahrzeuge brauchen einen Helm?", **Then** the answer
   lists exactly the vehicles with a helmet obligation in the topic.

---

### User Story 3 - Honest limits: live data, legal consequences, off-topic (Priority: P2)

A visitor asks things the device cannot and must not answer: live data ("Wann fährt die nächste
S-Bahn?", "Wo ist die nächste Ladesäule frei?"), legal consequences ("Was kostet Handy am Steuer?",
"Wie viele Punkte gibt es für 30 km/h zu schnell?"), traffic signs, or chemistry and chess. The
board says it does not know and points back to its topic, instead of guessing.

**Why this priority**: Honest refusal is the selling point against generative models (research,
"Fazit") and protects the owner from liability for outdated or wrong legal answers.

**Independent Test**: Run the off-topic and live-question sets of the suite; measure F3 and check
that no answer names a fine, points or a limit value.

**Acceptance Scenarios**:

1. **Given** the model, **When** asked "Wann fährt die nächste S-Bahn?", **Then** the answer is the
   topic's refusal text.
2. **Given** the model, **When** asked "Wie hoch ist das Bußgeld für Rotlicht?", **Then** the answer
   is a refusal, not a number.

---

### User Story 4 - Owner-approved demo on the NodeMCU (Priority: P1)

The owner runs a fixed demo script of 10–15 mobility questions on the NodeMCU next to
`chemie-nodemcu` (roadmap rule 2) and reviews every answer as a domain expert. The greeting says
what the device knows and the legal state date ("Stand: …").

**Why this priority**: The assessment's success depends on the owner's professional sign-off; a
demo he cannot defend has no value for his audience.

**Independent Test**: Flash the mobility image and model, run the demo script, the owner marks each
answer as correct or not in the demo file.

**Acceptance Scenarios**:

1. **Given** the demo script, **When** it runs on the board, **Then** every answer equals the PC
   runtime answer (Constitution III) and the owner marks all as correct.
2. **Given** the board, **When** asked "Wer bist du?", **Then** the answer names the topic and the
   state date.

---

### Edge Cases

- **Conditional rules** ("Radweg nur, wenn durch Zeichen freigegeben"): stored as a short text value
  of the relation, not as logic. The answer states the condition.
- **Comparison and "may I" questions** ("Darf ich mit 15 E-Scooter fahren?", "Ist 30 km/h für ein
  Mofa erlaubt?"): the topic has no comparison logic. The board answers with the relevant fact
  ("Mindestalter für E-Scooter: 14 Jahre.") so the visitor can compare, or refuses; it never answers
  yes/no on its own computation.
- **Rules that change on a known date** (eKFV amendment 01.03.2027): the topic carries one state
  date; facts that differ between the two states are handled as decided in Clarifications.
- **Same word for different things** ("Moped" colloquially vs. Kleinkraftrad class AM; "Roller" for
  E-Scooter vs. motor scooter): synonyms map only where the meaning is unambiguous; ambiguous words
  are not synonyms.
- **Not applicable values** (a bicycle has no licence class; an E-Scooter has no
  Versicherungskennzeichen but an insurance sticker): the view's not-applicable text answers, not
  "unknown".
- **Two objects in one question** ("Ist ein S-Pedelec schneller als ein Pedelec?"): known limit of
  the lexicon resolution (specs/009); the first mention wins. Not part of the demo script.
- **Exceptions and regional rules** (Mofa-Prüfbescheinigung exemptions by birth year, BF17,
  AM at 15 in some Länder, B196, B96): included only as text values where short and primary-sourced,
  otherwise left out and listed in the topic notes.

## Requirements *(mandatory)*

### Functional Requirements

**Topic data**

- **FR-001**: The topic MUST live in `topics/mobilitaet/` in the format of specs/008 and specs/009
  (topic file, schema, objects, facts, question forms, synonyms, texts) and MUST build into a
  knowledge image without any change to code, the UTKI or UTNY format, budgets, the licence list or
  the constitution.
- **FR-002**: The topic MUST cover the small vehicles Fahrrad, Pedelec, S-Pedelec, E-Scooter
  (Elektrokleinstfahrzeug), Mofa, Moped/Kleinkraftrad and Lastenrad with the relations required
  licence class, minimum age, helmet obligation, Versicherungskennzeichen, maximum design speed and
  cycle-path use.
- **FR-003**: The topic MUST cover the German driving-licence classes (at least AM, A1, A2, A, B,
  BE, C1, C1E, C, CE, D1, D1E, D, DE, L, T and the Mofa-Prüfbescheinigung) with minimum age, the
  vehicles they cover and their power or weight limits.
- **FR-004**: The topic MUST cover speed limits by vehicle type and road type (innerorts,
  außerorts, Autobahn) as far as § 3 and § 18 StVO set them, and the EU vehicle categories M1–M3,
  N1–N3, O1–O4 and L1e–L7e with a short definition each.
- **FR-005**: The topic MUST hold fewer than 300 facts, and every object and fact MUST carry a
  source prefix from `DATA_LICENSES.md` plus, where it comes from a legal text, the norm
  (e.g. "§ 6 FeV") so the owner can check it.
- **FR-006**: Every fact taken from § 3 StVO, § 6 FeV (and § 10 FeV for ages) and the eKFV
  (including the 2026 amendment) MUST be checked against the wording of the primary source before
  merge; the check (source URL, date read, result) MUST be recorded in the spec directory.
- **FR-007**: The topic MUST NOT contain legal consequences (fines, points, driving bans, alcohol or
  THC limits), traffic signs, warning lights, stations, live data (timetables, delays, charging
  points, prices, routes) or sensor and vehicle data, and MUST NOT use data under CC BY, DL-DE-BY or
  ODbL or data from KBA or BASt.
- **FR-008**: The topic MUST state its legal state date in its configuration and in the greeting
  text. Which legal state the facts describe is decided in Clarifications
  [NEEDS CLARIFICATION: today's state (until 28.02.2027), the state from 01.03.2027 (eKFV
  amendment), or both with the date in the affected answers?].
- **FR-009**: Conditional rules MUST be stored as short text values; comparison questions MUST be
  answered with the underlying fact or refused, never with a computed yes/no (no new logic).

**Question side**

- **FR-010**: The topic MUST have question forms for every view (about 10 per view, families as in
  specs/009), synonyms for vehicles, classes and values (e.g. E-Roller, Speedpedelec, Kleinkraftrad,
  Führerschein/Fahrerlaubnis), and texts for greeting, persona and refusals, all written for this
  project (`own`) and reviewed by the owner.
- **FR-011**: The refusal texts MUST cover off-topic questions, live-data questions and questions
  about legal consequences.

**Model, benchmark and demo**

- **FR-012**: A small question model for the topic MUST be trainable on CPU (as the chess model,
  specs/009 T034) and MUST fit the board budgets (roadmap rule 4, Constitution I).
- **FR-013**: A benchmark suite `bench/suites/mobilitaet` (specs/007 format) MUST hold unseen
  phrasings, robust variants (typos, inflection, synonyms) and off-topic questions including live
  and legal-consequence questions, written independently of the question forms; its result MUST be
  stored under `bench/results/`.
- **FR-014**: A demo script of 10–15 questions MUST exist under `bench/demo/` for the NodeMCU; the
  owner MUST review each expected answer as a domain expert, and the review MUST be recorded.
- **FR-015**: The PC runtime and the board MUST give identical answers for the demo script and the
  topic's parity cases (Constitution III).
- **FR-016**: `topics/README.md` and `DATA_LICENSES.md` MUST name the new topic and its sources
  (one line each, no change to the list of allowed prefixes).

**Reporting**

- **FR-017**: If any part of this spec needs a change to code, a format or a budget, that MUST NOT
  be done here; it MUST be reported to the session "Features" as a finding for the knowledge kit.

### Key Entities

- **Fahrzeugtyp** (small vehicle; key e.g. `pedelec`): name, licence class, minimum age, helmet
  obligation, Versicherungskennzeichen, maximum speed, cycle-path use; each value with source and
  norm.
- **Führerscheinklasse** (key e.g. `A2`): minimum age, covered vehicles, power/weight limits,
  included lower classes.
- **Tempolimit**: speed by vehicle type × road type (innerorts / außerorts / Autobahn).
- **EU-Fahrzeugklasse** (key e.g. `N1`): short definition, group (M/N/O/L).
- **Thema-Stand**: one legal state date per topic, shown in the greeting.
- **Demo-Frage**: question, expected answer, owner review (ok / not ok, note).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The topic builds into a knowledge image and `ut knowledge check` reports no errors,
  with no change outside `topics/mobilitaet/`, `models/mobilitaet*`, `training/configs/`,
  `bench/` and documentation (verified by the diff of the implementation commits).
- **SC-002**: The owner marks every demo question (10–15) as correct; the demo runs on the NodeMCU
  with the same answers as on the PC.
- **SC-003**: On the mobility suite, F2 (wrong facts) is at most 1 %.
- **SC-004**: On the mobility suite, F1 is at least 70.7 % and F8 at least 82.4 % (the chess level,
  specs/009 measurements).
- **SC-005**: F3 is measured and reported separately for off-topic questions and for live-data
  questions.
- **SC-006**: The budget gate holds (RAM arena ≤ 35 KB with ≥ 10 % reserve, flash per
  Constitution I); the knowledge part is about 2 KB.
- **SC-007**: Every fact from § 3 StVO, § 6/§ 10 FeV and the eKFV has a recorded primary check;
  no fact contradicts its primary source.

## Assumptions

- **Target board**: NodeMCU (ESP8266), as all roadmap steps; budgets unchanged (Constitution I,
  roadmap rule 4). The 4 × 128 chess model (602 KB, arena 35.5 of 40 KB on PC) is the reference
  size; the mobility model is sized to fit the board.
- **Source prefix** (default until clarified): legal facts are written by the project in its own
  words with source `own` and the norm as a note; `public-domain` stays limited to evaluation text,
  because widening it would change the licence list (out of scope).
- **Comparison questions** (default until clarified): answered with the underlying fact or refused.
- The question kit of specs/009 carries yes/no values (as enum, like chess `zieht_zuerst`), ages and
  speeds (as int) without code change; the plan verifies this first (research step), and any gap is
  reported to "Features" (FR-017).
- Board measurement and the owner's review need the owner's hardware and time; the coding session
  prepares everything that runs on the PC and records what is left for the board.
- The benchmark and demo questions may be drafted in the coding session or by a local LLM
  (`llm:` rows, as in specs/007), expected answers come only from the topic facts.
- Out of scope: LinkedIn audience and success measure; changing the roadmap demo topic or the
  `chemie-nodemcu` baseline; widening the licence list.
