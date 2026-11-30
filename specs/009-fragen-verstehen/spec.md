# Feature Specification: Understanding Questions (Topic-Independent)

**Feature Branch**: `claude/adoring-cannon-2dpdv4`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "Schritt 4 aus specs/ROADMAP.md (Spec 009: Fragen verstehen). Lies vorher specs/ROADMAP.md (Entscheidungen, Regeln, KPIs), die dort unter „Grundlage“ verlinkten Befunde in research/2026-11-architektur/ (02 §3–5, 03 §9), specs/008-wissens-compiler/ (Wissens-Image UTKI, Ansichten, Kompetenzfragen, Themen chemie und schach) und specs/006-hybrid-chemielehrer/ (Funktionsausgabe, Testmengen). Zweites Testthema bleibt Schach."

## Background

Since spec 006, a factual question is answered in two steps: the model reads the question and
writes a function output (one type letter plus an object key, e.g. `O` + `Cu`), and the board
looks the fact up and prints it in a template. Spec 008 replaced the chemistry-only fact table by
a topic-independent knowledge image with views, reverse lists and rules. The question side has
not changed, and that is now the weak point:

- **The network does everything at once.** It has to recognise the kind of question, find the
  object in the text, and spell its key character by character. A spelling slip gives a wrong key,
  so the board answers a different object or "Das weiß ich leider nicht.". The baseline model
  `chemie-nodemcu` gets **38.5 %** of unseen phrasings right (F1), refuses unknown objects or
  off-topic questions in **62.9 %** of cases (F3) and gives a wrong fact in **17.8 %** (F2)
  ([baseline report](../../bench/results/baseline.md)).
- **Typos and inflected forms are not handled.** "Ordnungszahl des Natriums", "ordnungszahl von
  eisen", "Wieviel Elektronen hat Kalzium?" or "Magnesuim" only work if training happened to
  cover that exact form. Nothing on the board knows that "Natriums" means Natrium.
- **New facts from spec 008 cannot be asked.** The image answers 3,145 facts, among them 17
  reverse views ("Welche Elemente gehören zur Gruppe 1?", "Welche Figuren sind 3 Bauern wert?").
  Only the 26 legacy letters of 006 are reachable through the model; everything else needs the
  direct query command `/wissen`.
- **Question forms are chemistry data inside the training code.** The 006 forms
  (`training/data/templates/hybrid.toml`) are written per type letter for chemistry. A new topic
  (chess, spec 008) has views and competency questions, but no way to get a model that
  understands questions about it.
- **The model never says "not sure".** It always writes some function output; there is no
  threshold below which the board says it does not know.

The research behind roadmap step 4:

- On a narrow schema, a small parser that maps questions onto queries needs little data, and
  extra parameters bring little; it works when the entities are already linked to their IDs
  ([02 §3](../../research/2026-11-architektur/02-domaenenmodell.md)).
- The design of the output language matters more than model size: replacing query keywords by
  single-character codes raised exact match by about 17–18 points
  ([02 §4](../../research/2026-11-architektur/02-domaenenmodell.md)).
- Question answering over a knowledge graph reduces to choosing a template and filling its
  slots. Template choice worked well (82.8 %, 94.5 % in the top two); slot filling (finding the
  entity) was the bottleneck, which points to a deterministic domain lexicon for that step
  ([02 §5](../../research/2026-11-architektur/02-domaenenmodell.md)).
- A fuzzy associative index in front of an exact symbolic store is a promising way to handle
  typos and inflection, but its RAM cost on an ESP8266 is unmeasured
  ([03 §9](../../research/2026-11-architektur/03-baukasten-potenzial.md)).
- All neural results come from models 100–10,000× larger than UltraTiny, so the effect at this
  size has to be measured here ([02 Vorbehalte](../../research/2026-11-architektur/02-domaenenmodell.md#vorbehalte)).

Spec 007 provides the yardstick (F1–F5, T1–T3, R1–R5), spec 008 the knowledge image whose views
define what can be asked.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ask with typos, inflected forms and other words, still get the right fact (Priority: P1)

A student types a factual question the way students really type: lower case, no punctuation, a
typo in the object name, an inflected form ("des Natriums", "dem Kupfer"), a common other name
("Kochsalz" for Natriumchlorid, "Pferd" for the knight), or "ae/oe/ue/ss" instead of umlauts and
ß. The board finds the right object and answers with the verified fact.

**Why this priority**: This is where the current model fails most in free use, and the fix is
mostly deterministic, so it gives the largest gain per byte. Every later step depends on the
object being found reliably.

**Independent Test**: Run the new robustness set (FR-016) on the PC reference and on the board;
compare each answer with the expected fact.

**Acceptance Scenarios**:

1. **Given** the board with the chemistry topic, **When** the student asks "ordnungszahl von eisen",
   **Then** the answer states 26.
2. **Given** the board, **When** the student asks "Welche Ordnungszahl hat Magnesuim?" (two letters
   swapped), **Then** the answer states 12.
3. **Given** the board, **When** the student asks "Wie viele Elektronen hat das Atom des Natriums?",
   **Then** the answer states 11.
4. **Given** the board, **When** the student asks "Welche Formel hat Kochsalz?", **Then** the answer
   states NaCl.
5. **Given** the board, **When** the student asks "Was ist Co?" and then "Was ist CO?", **Then** the
   first answer names cobalt and the second carbon monoxide: short keys are matched exactly,
   including case, and never by a fuzzy match.
6. **Given** the board, **When** the student asks about a made-up element ("Welche Ordnungszahl hat
   Zypherium?"), **Then** the board says it does not know; a name that is far from every known
   name is never mapped onto one.

---

### User Story 2 - Ask about everything the knowledge image can answer, including lists (Priority: P1)

A student asks questions in both directions and questions whose answer is a list: "Welche
Elemente gehören zur 1. Gruppe?", "Welches Element hat 6 Außenelektronen?", "Welche Elemente sind
Halogene?", "Welche Elemente sind bei Raumtemperatur flüssig?". The board recognises which view
of the knowledge image is meant and prints the answer from the image.

**Why this priority**: Spec 008 made 3,145 facts answerable, but only the 26 legacy types are
reachable by question. Without this, the knowledge compiler shows nothing to a student.

**Independent Test**: Ask the competency questions of every view, plus the reverse-and-list set
(FR-016), on the PC reference and on the board.

**Acceptance Scenarios**:

1. **Given** the board, **When** the student asks "Welche Elemente gehören zur Gruppe 1?",
   **Then** the board prints the list from the image ("Zur Gruppe 1 gehören: Wasserstoff, Lithium,
   …").
2. **Given** the board, **When** the student asks "Welches Element hat die Ordnungszahl 29?",
   **Then** the answer names copper, as in 006.
3. **Given** a question for a view whose value does not exist for that key ("Welche Elemente
   gehören zur Gruppe 19?"), **Then** the board prints the view's "unknown" text and no invented
   list.
4. **Given** every view of the chemistry topic, **Then** at least one competency question per view
   is answered correctly when typed on the board.

---

### User Story 3 - When the board is not sure, it says so (Priority: P2)

When a question is outside the topic, names an unknown object, or is too unclear to tell which
fact is meant, the board says that it does not know, instead of guessing a fact. Greetings,
short explanations and refusals are still written by the language model as before.

**Why this priority**: The roadmap puts correct facts before free language. A guessed fact is
worse than an honest "Das weiß ich nicht".

**Independent Test**: Run the unknown-object, off-topic and explanation sets of the chemistry
suite (spec 007) and the threshold check (FR-010).

**Acceptance Scenarios**:

1. **Given** the board, **When** the student asks "Wer hat die WM 2026 gewonnen?", **Then** it
   politely refuses (model text) and prints no fact.
2. **Given** a factual question whose confidence is below the topic's threshold, **Then** the board
   prints the topic's "unknown" text.
3. **Given** the board, **When** the student writes "Hi" or asks "Was ist eine chemische Reaktion?",
   **Then** the language model answers as in 006 (greeting, short explanation).
4. **Given** a question that names two objects of the same class with equal fit ("Ordnungszahl von
   Natrium oder Kalium?"), **Then** the board answers for one of them correctly or says it does not
   know; it never mixes values of different objects.

---

### User Story 4 - A new topic gets question understanding from its data alone (Priority: P2)

The developer adds question forms to the chess topic (a data file next to its schema), runs one
command, and gets everything the board needs to understand chess questions: the lexicon, the
training data, and a trained question-understanding component. No code, format or firmware
changes are needed.

**Why this priority**: Roadmap rule 6 (topic independence). Spec 008 proved it for the knowledge
side; this step must prove it for the question side.

**Independent Test**: The chess change set touches only `topics/schach/` and generated model
files; the chess question set (FR-017) passes on the PC and on the board.

**Acceptance Scenarios**:

1. **Given** the chess topic with question forms, **When** the developer runs the build and training
   command on a CPU, **Then** it finishes without code changes and reports coverage per view.
2. **Given** the board with the chess knowledge image and the chess question-understanding component, **When** the
   student asks "Wie viel ist ein Pferd wert?", **Then** the answer states the knight's value.
3. **Given** the board with chess, **When** the student asks "Welche Figuren sind drei Bauern wert?",
   **Then** the answer lists bishop and knight.

---

### User Story 5 - Two ways to recognise the question, measured honestly (Priority: P3)

The developer compares two designs on the same test sets with three seeds: (A) the language model
itself writes the short query, as in 006 but with the new query language and lexicon, and (B) a
separate tiny classifier picks the view, while the language model only writes greetings,
explanations and refusals. The report shows which design wins on facts, speed and memory, and
the winner goes to the board.

**Why this priority**: The roadmap asks for this comparison; it decides the design of specs 010
and 012. It only makes sense once US1–US4 exist.

**Independent Test**: The comparison report lists F1–F5, F8, F9, T1, T2, R1, R2 and the bytes of
both designs, each with three seeds and the noise thresholds of spec 007.

**Acceptance Scenarios**:

1. **Given** both designs trained with seeds 1, 2 and 3, **When** the benchmark runs, **Then** the
   report shows mean and spread per KPI and marks differences below the noise threshold as
   unchanged.
2. **Given** the comparison, **Then** the chosen design and the reason are recorded, and only that
   design is measured fully on the board.

---

### Edge Cases

- **Short keys and case.** Symbols and formulas (`N`, `Na`, `Co`, `CO`, `K` in chess) are matched
  exactly and case-sensitively, as in 006 (FR-012 of 006). Fuzzy matching only applies to names
  and other words of at least 4 characters.
- **An object name inside a longer word.** "Kupferoxid" contains "Kupfer", "Natriumchlorid"
  contains "Natrium": the longest match wins.
- **Two candidates within the same typo distance.** If two different objects are equally close
  ("Calcium"/"Cadmium" for a garbled word), the object whose class fits the recognised view wins;
  if that does not decide, the board says it does not know.
- **No object, but a value.** Reverse questions name a value, not an object ("Gruppe 1", "6
  Außenelektronen", "Halogene", "e1"). Numbers, enum values and other reverse keys are found the
  same way as objects, including inflected forms ("Halogene" → value "Halogenen", "Leichtfiguren"
  → "Leichtfigur").
- **The view needs a key that the question does not contain** ("Welche Ordnungszahl hat es?"):
  every question stands alone; the answer is "unknown".
- **Several facts asked at once** ("Symbol und Ordnungszahl von Gold?"): as in 006, the first named
  fact is answered correctly; combined answers are spec 010.
- **Words that look like objects but are question words** ("Was", "Wie", "Ion" vs. "Iod"): the
  lexicon has a stop list from the topic language data; question words are never matched as
  objects by typo distance.
- **Question longer than the model context** (104 characters): as today, the input is cut to the
  context; the lexicon still sees the whole line.
- **No knowledge image, or an image for another topic**: as in 008, fact questions print the
  missing or wrong-topic text; greetings and refusals keep working.
- **A model trained for chess running with the chemistry image** (or the other way round): the
  topic check of 008 (`WRONG_TOPIC`) applies to the new question-understanding component as well.

## Requirements *(mandatory)*

### Functional Requirements

**Query language**

- **FR-001**: Every view of a topic's knowledge image MUST get a short query code (one or two
  characters; this step uses one letter, so a topic has at most 52 views), assigned at build time
  from the topic data. The 26 legacy letters of the chemistry
  topic MUST keep their meaning so that the 006 model `chemie-hybrid` keeps working unchanged.
- **FR-002**: The output of question understanding MUST be a query of the form view code plus
  key, or one of the non-fact outcomes (model text, unknown). A query MUST be answered only from
  the knowledge image, so every printed fact value still comes from verified data (006 FR-002).

**Lexicon**

- **FR-003**: Each topic MUST get a lexicon built from its data: every object key and name, every
  reverse key (values of reverse views), and the synonyms listed in the topic data. Nothing
  topic-specific MUST be in code.
- **FR-004**: The lexicon MUST find a word in its inflected forms (genitive, dative, plural) using
  a German inflection rule list shared by all topics, plus per-topic exceptions in the topic data.
- **FR-005**: The lexicon MUST tolerate typos in names and other words: at most one edit (insert,
  delete, replace, swap of two neighbours) for words of 4–7 characters and at most two for words
  of 8 characters or more. Words under 4 characters, symbols and formulas MUST match exactly and
  case-sensitively.
- **FR-006**: The lexicon MUST treat "ae", "oe", "ue" and "ss" as equal to "ä", "ö", "ü" and "ß",
  and MUST ignore case for names (not for keys), punctuation and extra spaces.
- **FR-007**: When several lexicon entries match, the longest match MUST win; between equal
  matches, the entry whose class fits the recognised view MUST win; if that does not decide, the
  outcome MUST be unknown.
- **FR-008**: The lexicon MUST run on the board with the knowledge image, use no heap, and answer
  within the time budget of SC-007.

**Recognising the view**

- **FR-009**: The question-understanding component MUST choose the view (or a non-fact outcome)
  for a question, with the object or value found by the lexicon. It MUST cover every view of the
  topic, including reverse and list views, and the non-fact outcomes greeting, explanation and
  refusal.
- **FR-010**: Each fact query MUST carry a confidence. Below a per-topic threshold, the board MUST
  print the topic's "unknown" text instead of a fact. The threshold MUST be chosen on a validation
  set (never on a test set), stored with the trained component, and reported.
- **FR-011**: Two designs MUST be built and compared on identical data and test sets: (A) the
  language model writes the query in its output, as in 006, with the new query codes and the
  lexicon; (B) a separate classifier chooses the view, and the language model writes only
  non-fact answers. Each design MUST be trained with 3 seeds; differences count only above the
  noise thresholds of spec 007.
- **FR-012**: After the comparison, one design MUST be chosen by the rule "higher F1 wins; on a tie
  within the noise threshold, lower F2, then smaller flash, then faster T1", and only the chosen
  design MUST go to the board as the step's model.

**Training data from the topic**

- **FR-013**: Question forms MUST be topic data, written per view (not per legacy letter), with at
  least 10 structurally different forms per view in at least 4 families (as 006 FR-007), including
  short forms, lower case and missing punctuation. The chemistry forms of 006 MUST move into the
  chemistry topic, and forms for the 17 reverse views and the rule result of 008 MUST be added.
- **FR-014**: Training data MUST be generated from the question forms, the lexicon and the
  knowledge image, including inflected forms, synonyms and typos at a fixed, recorded rate. The
  generator MUST hold back whole view × key combinations and whole phrasing families per view, as
  006 FR-009, and record them with the run.
- **FR-015**: Training MUST run with one command, on CPU for the chess topic and for small trial
  runs, and on the DGX Spark for the chemistry models (006 FR-015).

**Measurement**

- **FR-016**: The chemistry benchmark suite MUST get two new frozen test sets, written
  independently of the question forms and reviewed by the user before training: a **robustness
  set** of at least 120 questions (typos, inflected forms, synonyms, umlaut spellings, lower case,
  no punctuation; KPI **F8** = share answered correctly) and a **reverse-and-list set** of at least
  60 questions over the reverse views and the rule result (KPI **F9** = share answered correctly).
  The existing sets MUST stay unchanged, so F1–F7 remain comparable with the baseline.
- **FR-017**: The chess topic MUST get a frozen question set written independently of its question
  forms: at least 40 fact questions covering every chess view, at least 10 of them typo or
  inflection cases kept as a separate robustness set, plus at least 5 off-topic questions.
- **FR-018**: The benchmark (spec 007) MUST measure the chosen design against the baseline
  `chemie-nodemcu` and the predecessor `chemie-hybrid` (spec 006), with all KPIs, and store the
  results under `bench/results/`.
- **FR-019**: A fixed demo script of 10–15 items MUST run on the board next to `chemie-nodemcu`,
  including at least two typo or inflection questions, two reverse or list questions, one
  synonym, one unknown object and one off-topic question (roadmap rule 2).

**Board and parity**

- **FR-020**: The PC reference MUST produce byte-identical answers to the board for the same
  model, knowledge image, lexicon and question, including confidence decisions (Constitution III).
- **FR-021**: The lexicon and the query codes MUST be versioned and validated at boot together
  with the knowledge image; a missing or corrupt part MUST give a clear status line, and greetings
  and refusals MUST keep working (as 008 FR-013).
- **FR-022**: The console MUST show, on request, how a question was understood: the lexicon
  matches, the chosen view and key, and the confidence (a debug command, not shown in normal
  answers).

### Key Entities

- **Query code**: A one- or two-character code per view of a topic's knowledge image, assigned at
  build time; the chemistry legacy views keep their 006 letters.
- **Query**: What question understanding produces: view code + key + confidence, or a non-fact
  outcome (model text, unknown).
- **Lexicon**: Per topic: every key, name, reverse key and synonym, with inflected forms, mapped to
  an object or value. Built at build time, stored on the board with the knowledge image.
- **Synonym list**: Topic data: other words for objects and values ("Kochsalz" → NaCl, "Pferd" →
  Springer), each with a source as for facts.
- **Inflection rules**: Shared German rules for genitive, dative and plural endings, plus per-topic
  exceptions.
- **Question form**: A question pattern per view, with slots for name, key or value, a family
  (w, imp, kurz, satz, alltag, multi) and topic-independent placeholders.
- **Question-understanding component**: Design A (the language model's query output) or design B
  (a separate classifier); trained per topic with recorded seeds, held-back sets and threshold.
- **Confidence threshold**: Per topic, chosen on a validation set, stored with the component.
- **Robustness set, reverse-and-list set, chess question set**: Frozen test sets (FR-016, FR-017).

## Success Criteria *(mandatory)*

### Measurable Outcomes

Predecessor values come from `chemie-hybrid` (spec 006 T044). If a predecessor value is not
measured yet when this step is measured, the step is compared with the baseline `chemie-nodemcu`
and the predecessor run is added as soon as it exists.

- **SC-001**: Unseen phrasings (F1): the chosen design answers at least **90 %** correctly, and at
  least the noise threshold (3 points) more than the predecessor (baseline: 38.5 %).
- **SC-002**: Correct refusals (F3) reach at least **90 %**, and false refusals (F4) stay at most
  **5 %** and not worse than the predecessor beyond the noise threshold (baseline: 62.9 % and 7.0 %).
- **SC-003**: Wrong facts (F2) stay at most **1 %** across the unseen-phrasings and short-test sets
  (roadmap target; baseline 17.8 %).
- **SC-004**: Robustness (F8): at least **85 %** of the robustness set is answered correctly; at
  least **95 %** of its typo and inflection cases find the intended object (lexicon alone, measured
  without the network).
- **SC-005**: Reverse and list questions (F9): at least **80 %** of the reverse-and-list set is
  answered correctly, and every view of the chemistry topic answers at least one competency
  question correctly when typed.
- **SC-006**: Chess, without a code change: the chess change set touches only topic data and
  generated model files; the chess question set is answered at least **85 %** correctly on the PC
  and identically on the board; training the chess question-understanding component on a CPU takes under **30 minutes**.
- **SC-007**: Speed on the board: first character within **2 s** and at least **5 characters/s**
  (Constitution); T1 not worse than the predecessor beyond its noise threshold (5 %); lexicon
  lookup at most **20 ms** per question.
- **SC-008**: Budgets hold with at least 10 % headroom: RAM arena ≤ 35 KB including the
  question-understanding component, at most 1 KB extra static RAM; model and firmware inside the 1 MB mapped window;
  knowledge image plus lexicon ≤ 58,982 B in the 64 KB knowledge area; a separate question
  classifier (design B) ≤ 58,982 B in its own 64 KB flash area (changed with the plan, research R9).
- **SC-009**: The board's answers, including "unknown" decisions, are identical to the PC reference
  for 100 % of the golden cases.
- **SC-010**: The comparison report (US5) shows both designs with three seeds each on F1–F5, F8,
  F9, T1, T2, R1 and R2, and records the chosen design with the reason.

## Assumptions

- **Predecessor first.** `chemie-hybrid` (spec 006 T044) is trained on the Spark before this step
  is measured; it is the predecessor in the report and the reference for "not worse". Its 006
  letters stay valid (FR-001), so it also runs with the 008 image unchanged.
- **Board and budgets** stay as in specs 005–008: NodeMCU, model about 0.58 M parameters, context
  104, arena ≤ 35 KB, knowledge area 64 KB outside the mapped window. A new model core is spec 012.
- **Object and value finding is deterministic** (lexicon), following research 02 §5; the network
  only chooses the view. A learned fuzzy index (HDC/SDM, research 03 §9) is not built in this step;
  it stays in the idea store unless the lexicon misses SC-004.
- **German only.** The inflection rules are German and shared by all topics; a topic in another
  language is out of scope.
- **One fact per answer.** Combined answers, grammar templates and definitions are spec 010.
- **No conversation memory**: every question stands alone (as in 006).
- **Test sets** are drafted (a large language model may propose phrasings, as in 007) and reviewed
  by the user before training; they are never used for training or for choosing the threshold.
- **Synonyms** come from the topic author or from proposals a person accepts (008 US4 flow); a
  language model never adds a synonym on its own.
- **Spark time**: design A and B for chemistry, 3 seeds each, fit in the Spark budget of earlier
  steps; chess and trial runs run on CPU.
