# Feature Specification: Core Lab (choose the model core before building it)

**Feature Branch**: `claude/spec-011-kern-labor`

**Created**: 2026-12-08

**Status**: Draft

**Input**: User description: "Schritt 6 aus specs/ROADMAP.md (Spec 011: Kern-Labor). Ziel: entscheiden,
welcher Modellkern den Transformer ersetzt, bevor gebaut wird. Inhalt: PC-Vergleich
Transformer/minGRU/sLSTM/RWKV-7 bei 60K/200K/600K Parametern (int8, Ganzzahl simuliert; S1, S2,
Zustandsgröße); Board-Mikrobenchmarks (zufällige 32-Byte-Flash-Zugriffe, int8 gegen 2-Bit-Kernel,
Sigmoid-Tabelle); Kompressions-Hybrid als Vorversuch (PPM/N-Gramm + kleines RNN + Mischer); ternäre
Gewichte (BitNet b1.58) gegen int8 bei gleichem Flash-Budget. Demo: Laborbericht mit Empfehlung,
Mikrobenchmark-Firmware läuft auf dem Board." Handoffs: `.specify/assessments/rekurrenter-kern/`
(go, lab only), `.specify/assessments/flash-ngramm-mischer/` (go as sub-experiment of this spec),
`.specify/assessments/subbit-gewichte/` (kill as own spec; its measuring questions move here).

## Background

The language part of UltraTiny is a 4 × 128 character-level transformer with a 104-character
context. On the NodeMCU it is the largest RAM user and the slowest part of an answer:

- **RAM:** the K/V cache takes 29,952 of the 35,504 bytes of the arena (84 %); free heap after boot
  is about 5 KB. Any feature that needs RAM (spec 010, a flash memory from spec 013) competes with it.
- **Time:** about 200 ms per generated character, T2 = 4.8 characters/s, below the constitution
  budget of 5. T3 (near full context) drops to 3.8. Questions are limited to 70 characters.
- **Flash:** the mapped model area is 672 KB, of which 601 KB are used (87 %). The network cannot
  grow at int8.
- **Unknown split:** nobody has measured how the 200 ms divide into flash wait, int8
  multiply-accumulate and software float on the ESP8266. Every speed idea (smaller weights,
  integer-only math, another core) depends on that split.

Since specs 008 and 009, facts come from the knowledge image and the lexicon finds the object. The
network chooses the view of a question (path A of 009) or only writes greeting, small talk and
refusal (path B). One question is one pass; long context has no consumer today
(`rekurrenter-kern/decision.md`). The value of a new core is therefore mainly RAM and an even
speed, not long memory, and a cheaper alternative exists: a shorter or narrower transformer.

The research behind roadmap step 6:

- Minimal gated RNNs (minGRU/minLSTM) reach transformer loss in character-level LM at small size,
  with a fixed vector state and gates that depend only on the input
  ([04 §1](../../research/2026-11-architektur/04-architekturen.md)). Evidence is from ~5M parameters
  (10× UltraTiny), one data set, no seeds.
- RWKV and xLSTM have constant memory per character. Their matrix states (RWKV-5/6/7, mLSTM) would
  overflow the arena at d = 128 unless heads are small; sLSTM and RWKV-4-like cores have vector
  states ([04 §2–3](../../research/2026-11-architektur/04-architekturen.md)).
- Count models mixed with a neural model by a tiny gate beat the neural model alone, most of all
  in a narrow domain; on small data, context mixing is as good as or better than a neural model
  ([04 §4–5](../../research/2026-11-architektur/04-architekturen.md)).
- Ternary and 2-bit weights cut flash reads 4–5×, but every large speedup comes from SIMD CPUs; on
  an ESP32-S3 ternary was only 1.71× faster than float. At 60K parameters ternary cost +5 % loss for
  a transformer and +28 % for a gated SSM ([01 §3–4](../../research/2026-11-architektur/01-performance-boost.md)).
  Whether memory bandwidth limits the ESP8266 must be profiled
  ([01 §5](../../research/2026-11-architektur/01-performance-boost.md)).
- Method: budget first, a bit-exact integer simulation of the board kernels on the PC, 3 seeds and
  a noise threshold fixed in advance, more than one training budget, because model shape alone
  moved loss by 22.6 % at 60K parameters ([01 §8](../../research/2026-11-architektur/01-performance-boost.md)).

Spec 007 provides the yardstick (F1–F5, T1–T3, R1–R4, S1–S3 and their noise thresholds). This spec
builds no product: no new model format, no product kernel, no firmware with a new core. It ends
with a lab report that says whether spec 012 starts, with which core and which arena, or that a
slimmer transformer is enough, and whether spec 013 (flash memory) and sub-bit weights are worth
building.

Decisions taken from the handoffs (not open questions):

- One spec for core comparison, flash memory and sub-bit weights: group "Features" assigned
  roadmap step 6 as a whole, and the three assessments hand their questions to this spec. Each
  part has its own user story and its own gate in the report.
- Ternary training only after the board kernel comparison shows ≥ 1.5× speed per character at the
  same parameter count (`subbit-gewichte`). The goal is "same parameters, faster", not
  "4× parameters".

## User Scenarios & Testing *(mandatory)*

The users are the project owner and the sessions that build specs 012 and 013. They need a
decision they can trust, backed by numbers from this project's own regime (German, character
level, under 1M parameters, int8, no FPU).

### User Story 1 - Know where the time per character goes on the board (Priority: P1)

The owner flashes a measuring firmware onto the NodeMCU, runs one command on the PC, and gets a
table: how many microseconds of one character of today's transformer go to flash reads, int8
multiply-accumulate, software float and the rest, plus the attention share and its growth with
context length.

**Why this priority**: Every later choice depends on it. If flash wait is small, the speed
argument for sub-bit weights disappears; if attention is a small share, a recurrent core gains
little speed. The `subbit-gewichte` decision names this as step 1.

**Independent Test**: Flash the measuring firmware with today's model `chemie-nodemcu` (or the
repo model), run the collector, check that the stage times add up to the measured time per
character within 5 %.

**Acceptance Scenarios**:

1. **Given** the measuring firmware and a model in the model area, **When** the collector asks
   for the stage profile at context positions 2, 52 and 104 (position 1 is `<bos>`), **Then** it receives per stage
   (embedding, norms, Q/K/V, attention, output projection, FFN, output head, sampling) the time in
   µs, and the sum matches the total per character within 5 %.
2. **Given** the same run, **When** the report is built, **Then** it splits each character into
   flash read time, int8 multiply-accumulate time and software float time, with the method of the
   split stated.
3. **Given** the product firmware, **When** compared with the measuring firmware on the same
   model, **Then** the total time per character differs by at most 5 % (the measuring hooks do not
   distort what they measure).

---

### User Story 2 - Compare candidate cores on the real task, on the PC (Priority: P1)

The owner runs the lab on the PC: each candidate core is trained at three sizes with three seeds
on the chess topic (CPU) and the chemistry topic (Spark), in float and in a simulated integer
version that does exactly what the board would do. For each run the lab measures the task KPIs,
the language KPIs, the state size and the arena a board version would need.

**Why this priority**: This is the core decision of the step. Without it, spec 012 would bet a
format change on numbers from models 10× larger.

**Independent Test**: Run the lab on the chess topic with one candidate and one size; check that
the result file contains every required KPI for float and integer simulation, and that the
integer simulation of the transformer matches today's C runtime bit-exactly on golden cases.

**Acceptance Scenarios**:

1. **Given** the fixed candidate list (FR-005) and sizes of about 60K, 200K and 600K parameters,
   **When** the lab runs on a topic, **Then** each candidate × size × seed produces a result with
   F1, F3, F4 (path A of spec 009), S3, S1 and S2 (only for runs that saw running text), state
   bytes, arena estimate, weight bytes and estimated time per character.
2. **Given** a trained candidate, **When** its integer simulation is evaluated, **Then** the
   report shows the float result, the integer result and the difference; a candidate whose integer
   result is worse than its float result by more than the noise threshold is marked.
3. **Given** two candidates of the same size, **When** their F1 differs by less than the noise
   threshold of spec 007 or by less than twice the seed spread, **Then** the report calls them
   equal and the tie rule (FR-012) decides.
4. **Given** a candidate whose arena estimate exceeds the arena budget, **When** the report is
   built, **Then** that candidate is listed but marked as not eligible.

---

### User Story 3 - Measure candidate kernels on the board (Priority: P1)

The measuring firmware runs one character step of each candidate core with random weights at
200K and 600K parameters, the matrix-vector product of a 128-row and a 512-row matrix in int8,
2-bit, ternary (add/subtract only) and lookup-table form, a sigmoid/tanh table against software
float, and random 32-byte reads from flash outside the mapped window. The collector writes all
times to a result file that the lab report reads.

**Why this priority**: PC estimates of board time have been wrong before (QEMU on an ESP32 is not
an ESP8266). The decision for 012 and the sub-bit gate need real µs per character.

**Independent Test**: Flash the measuring firmware, run the collector, and check that every
benchmark reports a median of at least 5 repetitions and a checksum that matches the host build
of the same kernel.

**Acceptance Scenarios**:

1. **Given** the measuring firmware, **When** the collector runs the kernel suite, **Then** each
   kernel reports median and worst µs, repetitions, the arena bytes it needed and a checksum of
   its output; the same kernel built on the host prints the same checksum.
2. **Given** int8 and sub-bit versions of the same matrix with the same parameter count, **When**
   both are timed including bit unpacking and table building, **Then** the report states the
   speed ratio and whether it reaches 1.5× (gate for ternary training, FR-020).
3. **Given** 8 random 32-byte reads per character from the flash area above the mapped window,
   **When** they are timed, **Then** the report states their share of the time per character of
   the chosen candidate (gate condition < 5 % for spec 013).
4. **Given** the board after a lab session, **When** the product firmware and model are flashed
   back with the documented command, **Then** the board works as before (the knowledge image was
   never touched).

---

### User Story 4 - Find out whether a flash n-gram memory makes a small core better (Priority: P2)

The owner runs the hybrid pre-experiment on the PC: a candidate core from story 2, trained on
running text, is combined with an n-gram/PPM prediction built from the topic corpus and stored as
a hashed table, mixed by a gate with fewer than 1,000 parameters. The table size is varied. The
report says "build 013" or "drop step 8" by a gate fixed in advance.

**Why this priority**: Spec 013 hangs on this answer, but no current product number gets better
from it; it is cheaper to answer now, next to the core comparison, than in its own spec.

**Independent Test**: Run the experiment with one core, the n-gram model alone and the mix at
three table sizes; check that S1 (topic half) is reported for all, with 3 seeds for the mix.

**Acceptance Scenarios**:

1. **Given** a core trained on running text and the n-gram table, **When** S1 is measured on the
   topic half of the S1 text, **Then** the report shows S1 for the core alone, the n-gram model
   alone and the mix, at table sizes of about 0.25, 1 and 2 MB.
2. **Given** the results, **When** the gate is evaluated, **Then** the report states for each gate
   condition (FR-017) whether it holds, and the overall verdict.
3. **Given** the n-gram table, **When** its build is repeated from the same corpus, **Then** the
   table is identical byte for byte.

---

### User Story 5 - Ternary weights, only if the kernel pays off (Priority: P3)

If the board kernel comparison shows that a ternary or 2-bit kernel is at least 1.5× faster per
character than int8 at the same parameter count, the owner trains the chosen candidate at 200K
and 600K parameters with ternary weights from the start and compares it with its int8 version at
the same parameter count. Otherwise the report records that the gate failed and nothing is trained.

**Why this priority**: The research expects a modest gain at best and a quality loss for
recurrent cores. It only matters if the kernel is fast.

**Independent Test**: With the gate passed (or forced for a test), train one ternary run at 200K;
check that the weights are in {−1, 0, +1} per row with one scale, and that the report compares F1,
S1 and µs per character with the int8 run.

**Acceptance Scenarios**:

1. **Given** the kernel gate failed, **When** the report is built, **Then** it states the
   measured ratio and "ternary: not pursued" with the re-entry condition from `subbit-gewichte`.
2. **Given** the gate passed, **When** the ternary runs are evaluated, **Then** the report shows
   F1/F3/F4, S1 and estimated µs per character against int8 at the same parameter count, with 3
   seeds.

---

### User Story 6 - One lab report with a recommendation (Priority: P1)

The owner opens one report (Markdown and HTML) that collects stories 1–5: the time split, the
core table, the kernel table, the hybrid gate, the sub-bit gate, and a recommendation section
written by the rules of FR-022: start spec 012 with core X at size Y and arena Z, or keep a
slimmer transformer; build 013 or drop step 8; pursue sub-bit weights or not.

**Why this priority**: The report is the deliverable of the step (roadmap demo).

**Independent Test**: Build the report from the committed result files on a machine without
board or GPU; check that each recommendation cites the numbers and the rule it follows.

**Acceptance Scenarios**:

1. **Given** the committed result files, **When** the report is built, **Then** it is identical
   on every rebuild and needs neither board nor trained models.
2. **Given** missing results (e.g. Spark runs not done yet), **When** the report is built,
   **Then** the affected cells say "not measured" and the recommendation says which result is
   still needed; it never guesses.

### Edge Cases

- A candidate diverges or produces NaN for one seed: the seed is reported as failed, rerun once
  with the same seed; if it fails again, the candidate × size is marked unstable and counts as
  not eligible at that size.
- A candidate cannot be built at exactly 60K/200K/600K: the nearest shape within ±10 % is used
  and its exact count reported.
- Integer simulation overflows a 32-bit accumulator: the simulation saturates exactly as the
  board kernel would, and the count of saturations is reported.
- The sLSTM exponential gate has no cheap integer form: the lab uses its sigmoid-gated variant and
  says so; the variant is named in the report.
- The board loses the serial connection during the kernel suite: the collector resumes with the
  next benchmark and marks the lost one as not measured.
- The flash area chosen for random reads overlaps the knowledge image or file system: the
  measuring firmware refuses to run that benchmark and says why.
- The S1 text contains characters outside a candidate's alphabet: they are removed as in spec 007
  and the count is reported.
- The PC lab is run on CPU without the Spark: the chess topic runs; chemistry cells stay "not
  measured".

## Requirements *(mandatory)*

### Functional Requirements

**Budgets and target**

- **FR-001**: Target is the NodeMCU (ESP8266, 160 MHz, no FPU). A candidate is eligible only if a
  board version would keep the product budgets: weights ≤ the mapped model area minus 10 %
  (619,315 B), arena ≤ 35,840 B (≤ 35 KB and ≥ 10 % reserve, spec 007 budget rule), estimated
  generation ≥ 5 characters/s, first character ≤ 2 s. Budgets are not raised by this spec.
- **FR-002**: The measuring firmware is a separate build target. It MUST NOT change the product
  firmware, the flash layout or the knowledge image, and MUST fit the firmware area of the
  existing layout. For candidate steps it MAY put a lab weight image into the model area (the only
  free memory-mapped flash); putting the product model back MUST be one documented command.

**Time split (story 1)**

- **FR-003**: The measuring firmware MUST time each stage of one character of today's transformer
  on the board at context positions 2, 52 and 104, with at least 5 repetitions, and report median
  and worst µs per stage and in total.
- **FR-004**: The report MUST split the time per character into flash read, int8
  multiply-accumulate, software float and rest, by a stated method (for example the same stage
  with weights copied to RAM against read from flash, and the float operations timed alone).

**Core comparison on the PC (story 2)**

- **FR-005**: The candidate list is fixed: (T0) today's transformer 4 × 128, context 104;
  (T1) a slimmer transformer (shorter context and/or narrower, chosen so its arena is at most half
  of T0's); (G) minGRU; (S) sLSTM with vector state; (R) RWKV-7 with small heads, head size chosen
  so the state fits the arena. New candidates need a new spec or a change of this list in a
  reviewed pull request.
- **FR-006**: Each candidate MUST be built at about 60K, 200K and 600K parameters (±10 %), counting
  all weights including embedding and output head, with the same data, steps and schedule per
  topic. The decision runs (owner decision 2026-12-09, "kleiner Plan") are chemistry at 600K: all
  five candidates with 1 seed, then the two best and T0 with 3 seeds. Other sizes and topics are
  optional cross-checks (one seed is enough).
- **FR-007**: Each candidate MUST have an integer simulation of its per-character step on the PC
  that uses only what the board kernel would use: int8 weights with one scale per row, int8
  activations, 32-bit integer accumulators, sigmoid/tanh/exp from lookup tables, and float only
  where today's runtime uses float. For T0 the simulation MUST match today's C runtime bit-exactly
  on golden cases.
- **FR-008**: The lab MUST measure, per candidate × size × seed and per topic: F1, F3, F4 on the
  question sets of spec 009 (path A: the network writes the view), S3 on the small-talk set, and
  for runs that saw running text S1 (topic half and general half) and S2, all with the scoring and
  suites of spec 007 unchanged.
- **FR-009**: The lab MUST report per candidate × size: weight bytes, state bytes per character
  step, arena estimate computed the same way as the runtime computes its arena, operations per
  character (multiply-accumulates, table lookups, float operations) and estimated µs per character
  from the board kernel timings (story 3).
- **FR-010**: The two best eligible candidates at 600K (chemistry) MUST also be trained at a second
  training budget (half or double the steps, one seed), and the report MUST say whether their
  order holds.
- **FR-011**: The chess topic MUST be runnable on a CPU-only machine; the chemistry topic MUST be
  runnable on the Spark with the same command and a config switch.
- **FR-012**: Comparisons MUST use the noise thresholds of spec 007 (F1/F3/F4 ± 3 points, S1
  ± 0.02 bits per character, S2 one distance step, S3 ± 2 answers) and twice the seed spread,
  whichever is larger. Tie rule: higher F1 wins; on a tie, lower arena, then faster estimated µs
  per character, then fewer weight bytes.

**Board kernels (story 3)**

- **FR-013**: The measuring firmware MUST time one character step of G, S and R at 200K and
  600K parameters with weights read in place from the model area, and report median and worst µs
  and arena bytes per step. T1 is a transformer in today's format and is timed with the product
  firmware and the board mode of spec 007. Each candidate step MUST give the same logits as its
  integer simulation on the PC (bit-exact on golden cases), so that the timed code is the
  simulated code.
- **FR-014**: The measuring firmware MUST time the matrix-vector product of a 128 × 128 and a
  512 × 128 (rows × columns) matrix in int8, 2-bit, ternary (add/subtract only) and a
  lookup-table kernel, with the same parameter count, including unpacking and table building, and
  report the arena each needs.
- **FR-015**: The measuring firmware MUST time sigmoid and tanh by lookup table against the
  software float version over the same inputs, and report the largest difference.
- **FR-016**: The measuring firmware MUST time random 32-byte reads (8 per simulated character)
  from the flash area between the end of the mapped window and the file system, and refuse
  addresses that overlap used areas. Every kernel MUST also build on the host and print the same
  output checksum as on the board.

**Hybrid pre-experiment (story 4)**

- **FR-017**: The lab MUST build an n-gram/PPM prediction from the topic training corpus as a
  hashed table at about 0.25, 1 and 2 MB, mix it with the core's prediction through a gate of
  fewer than 1,000 parameters fed by count features, and report S1 (topic half) for core alone,
  table alone and mix. The test text MUST NOT be in the table's corpus. Gate for building spec 013,
  all must hold: S1 of the mix lower than the core alone by more than the noise threshold with 3
  seeds at equal arena; the gain grows with table size; measured flash reads (FR-016) < 5 % of the
  time per character of the partner core; S3 not worse. The S1 value of today's question-answer
  transformer (13.3) MUST NOT serve as comparison.
- **FR-018**: The table build MUST be deterministic (same corpus and settings → identical bytes)
  and record its corpus version and settings.

**Sub-bit weights (story 5)**

- **FR-019**: Sub-bit kernels are judged at the same parameter count as int8, not at the same
  flash.
- **FR-020**: Ternary training runs only if a ternary or 2-bit kernel reaches ≥ 1.5× speed per
  character against int8 at the same parameter count in FR-014. Then the chosen candidate MUST be
  trained ternary (weights in {−1, 0, +1}, one scale per row) from the start at 200K and 600K with
  3 seeds and compared with its int8 runs by F1/F3/F4, S1 and estimated µs per character.

**Results and report (story 6)**

- **FR-021**: Every PC run and board run MUST write a result file with the code version, config,
  data/suite version, seed, hardware and date; result files are committed, trained models are not.
- **FR-022**: The lab report MUST be built from result files alone (Markdown and HTML, like spec
  007's report) and contain: the time split, the core table with eligibility, the kernel table,
  the hybrid gate, the sub-bit gate, and the recommendation by these rules: (a) spec 012 starts with
  the best eligible recurrent candidate if it is not worse than T0 on F1/F3/F4 and needs less than
  half of T0's arena, or is faster per character by more than 5 %; (b) if T1 meets the same
  conditions and is not worse than that recurrent candidate, the report recommends T1 instead
  (no format change); (c) otherwise the transformer stays. Each recommendation names its numbers.
- **FR-023**: Missing results MUST appear as "not measured"; the report MUST NOT extrapolate them.

### Key Entities

- **Candidate**: a core type (T0, T1, G, S, R) at a size, with its shape, parameter count, state
  layout and integer simulation.
- **Lab run**: one candidate × size × seed × topic × training budget, with its config, the trained
  model (not committed) and its result file.
- **Kernel benchmark**: one timed routine on the board (stage, step, matvec variant, table,
  flash read) with median, worst, repetitions, arena bytes and checksum.
- **N-gram table**: the hashed count table built from a topic corpus at a given size, with its
  build settings and checksum.
- **Gate**: a named rule with conditions fixed in this spec (spec 012, spec 013, ternary), its
  measured inputs and verdict.
- **Lab report**: the Markdown/HTML document built from all result files, with recommendations.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The time per character of today's model on the board is split into stages that add
  up to the measured total within 5 %, and into flash/MAC/float/rest.
- **SC-002**: The chemistry core table at 600K is measured for all five candidates (1 seed) and for
  the two best plus T0 with 3 seeds; every other cell is measured or marked "not measured".
- **SC-003**: The integer simulation of T0 matches the C runtime on 100 % of the golden cases;
  every other candidate's integer result is reported next to its float result.
- **SC-004**: Every board benchmark reports a median of at least 5 repetitions and a checksum
  equal to its host build.
- **SC-005**: The hybrid gate and the sub-bit gate each have a verdict with every condition shown
  as met, not met or not measured.
- **SC-006**: The lab report is rebuilt from the committed result files in under 1 minute on a
  laptop, byte-identical on repeat, without board, GPU or trained models.
- **SC-007**: The report gives one recommendation for spec 012 (core, size, arena) or "transformer
  stays", one for spec 013 and one for sub-bit weights, each citing the numbers and rule it follows.
- **SC-008**: The product firmware and its tests are unchanged in behaviour: host tests, parity
  tests and the product firmware build pass as before.
- **SC-009**: A chess-topic lab run of one candidate at 200K and one seed finishes on a 4-core CPU
  in under 30 minutes (measured: T0 9, G 13, T1 16, S 32, R 48 minutes; R misses it, see
  measurements.md).

## Assumptions

- Board runs (stories 1, 3, 5) are done by the owner with a NodeMCU on USB; the cloud container
  has no board. Until then, board cells are "not measured" and the measuring firmware is checked
  by its host build and a firmware build.
- Chemistry runs need the Spark (as in specs 006 and 009); chess runs on CPU.
- The question sets, suites and scoring of specs 007 and 009 are used unchanged. Path A of spec
  009 is the task for the core comparison because it asks the most of the network; path B (only
  small talk and refusal) is covered by S3 and F3. Which path the product uses stays the decision
  of spec 009.
- "Running text" for S1/S2 and the hybrid experiment is the generated training corpus of the
  topic (about 1 MB, synthetic, licensed as recorded in `DATA_LICENSES.md`); no new external text
  is added.
- RWKV variant: the roadmap and the session assignment name RWKV-7 with small heads;
  `rekurrenter-kern` names an RWKV-4-like core and rules out a full matrix state. The lab keeps
  RWKV-7 with head 8: its matrix state is 8 × 8 per head (d · 8 values per layer, not d × d), so it
  fits the arena, and RWKV-4's per-channel `exp` would need a second table. RWKV-4 is not a
  separate candidate (fixed list, FR-005).
- Multi-turn dialogue and questions over 70 characters are not a goal of this step, so S2 is
  reported (running-text runs) but is no gate condition; the maximum question length is reported
  per candidate.
- The sLSTM uses sigmoid gates instead of exponential gates when the exponential has no cheap
  integer form; RWKV-7 uses a small head size so its matrix state fits the arena.
- A recurrent candidate's arena estimate includes its state, activation buffers and output
  logits, computed by the same rules as the runtime arena; it is an estimate until spec 012
  builds the kernel.
- Out of scope: new model format, product kernels, firmware with a new core (spec 012), board
  format or firmware for the n-gram memory (spec 013), constitution amendment on whether a table
  outside the mapped window counts as weights (spec 013), knowledge path changes, budget increases,
  cores with full matrix state (mLSTM, large-head RWKV-5/6/7), unproven architectures
  (`unbelegte-architekturen`).
