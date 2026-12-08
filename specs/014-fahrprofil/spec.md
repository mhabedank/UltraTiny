# Feature Specification: Drive-Cycle Generator on the NodeMCU (Fahrprofil)

**Feature Branch**: `claude/spec-014-mobilitaet`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Handoff from "Assess: mobility-domain" (verdict go, option 3, the owner's choice of
2026-12-08): [`.specify/assessments/mobility-domain/decision.md`](../../.specify/assessments/mobility-domain/decision.md)
(section "If go"), [`concept.md`](../../.specify/assessments/mobility-domain/concept.md) option 3,
research [`research/2026-12-mobility/02-generative-ki.md`](../../research/2026-12-mobility/02-generative-ki.md)
proposal 3. "Ein Fahrprofil-Generator auf der NodeMCU. Der ESP8266 bleibt Pflicht. Das Modell lernt
Geschwindigkeitsverläufe, etwa 1 Token pro Sekunde als Geschwindigkeitsklasse. Auf Konsolenbefehl
erzeugt es einen neuen, plausiblen Fahrzyklus. Optional steuert ein Start-Token die Fahrtart.
Ausgabe: Zahlenfolge und eine Text-Kurve über die serielle Konsole. Die PC-Referenz erzeugt bei
gleichem Seed dieselbe Folge. Daten: nur offene Datensätze, vorgesehen ist comma2k19 (MIT)."

## Background

UltraTiny is shown with chemistry and is seen as "a language model on a chip". The owner works in
mobility and wants a proof of concept that shows generative AI in a wider sense: the model produces
sequences that are not text. The assessment offered seven proposals; the owner chose the drive-cycle
generator as a quick entry, with the ESP8266 as a hard requirement and only open datasets (no own
test drives).

The idea: a driving cycle is a speed trace, one value per second. Cut into speed classes, it is a
token sequence like a sentence is a character sequence. The existing model kernel predicts the next
token; trained on real drives, it samples new, plausible cycles. Drive cycles are generated in the
literature with GANs, normalizing flows, transformers and diffusion on GPUs or PCs; a first-order
Markov chain is the classic baseline (research, proposal 3). On a microcontroller this was not
found.

What already exists in the project and is reused:

- The model file stores one code point per token (the alphabet is inside the file), so any symbol
  set of up to 112 tokens can be trained and run without changing the runtime
  (`UT_MAX_VOCAB = 112`).
- The console has a seeded sampling mode (`/modus zufall [seed] [temp]`, xorshift32), and the host
  tool samples with `--sample SEED TEMP`; parity so far is shown for greedy text answers.
- Benchmark and reporting (specs/007), the budget report and the parity tools (specs/005).

The weak points named by the research: domain experts may see generation alone as a toy, so the
use must be named (test data, privacy: raw drives never leave the vehicle, test-bench cycles); the
quality measure for generated cycles must be fixed in advance; comma2k19 holds almost only highway
commuting in California.

Chemistry stays the demo topic and `chemie-nodemcu` stays the baseline. Nothing is replaced.

## Target Board and Budgets *(constitution Principle I)*

| Item | Budget |
|------|--------|
| Board | NodeMCU v2/v3, ESP8266, ~80 KB data RAM, 4 MB flash, no FPU (as specs/005) |
| Model file | ≤ 700 KB (model area of the flash layout, ≤ 672 KB effective) |
| Firmware + model, readable in place | ≤ 1 MB flash window |
| RAM arena | ≤ 35 KB, ≥ 10 % reserve of 40 KB (roadmap rule 4) |
| Generation speed | measured; expected about 5 tokens/s, i.e. about 12 s for a 60-s cycle |

No budget is raised by this feature.

## Clarifications

### Session 2026-12-08

(filled by `/speckit-clarify`)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Generate a new drive cycle on the board (Priority: P1)

At a trade fair or in a meeting, the owner types a console command on the NodeMCU. The board
generates a new driving cycle second by second and prints it as a number sequence (km/h per second)
and as a simple text curve over the serial console. Each run with a new seed gives a different
cycle; each run with the same seed gives the same cycle. Wi-Fi stays off.

**Why this priority**: This is the PoC itself: a mobility demo that shows a chip generating
something that is not text.

**Independent Test**: Flash firmware and model, type the generate command with three seeds, check
that each output is a complete cycle of the requested length with plausible values, and that
repeating a seed repeats the cycle.

**Acceptance Scenarios**:

1. **Given** a flashed NodeMCU with Wi-Fi off, **When** the owner types the generate command,
   **Then** the board prints a 60-s cycle as 60 speed values and a text curve, and reports the time
   it took.
2. **Given** the same board, **When** the command is repeated with the same seed, **Then** the
   output is identical.
3. **Given** the same board, **When** the command runs with a different seed, **Then** the cycle is
   different.

---

### User Story 2 - Show that the cycles are realistic, not random (Priority: P1)

The owner shows his audience a measurement report: generated cycles compared with real test drives
(not used for training) and with a first-order Markov chain trained on the same data. The report
lists speed and acceleration distributions, share of standstill, mean v·a, stop durations, and the
share of physically implausible accelerations.

**Why this priority**: Without the comparison the demo is a toy; the report is what makes it
credible to domain experts (research: main risk "Spielerei").

**Independent Test**: Run the evaluation on the PC with 3 seeds; it produces the report with the
model, the Markov chain and the real test drives side by side.

**Acceptance Scenarios**:

1. **Given** the trained model and the held-out test drives, **When** the evaluation runs, **Then**
   the report gives each characteristic value for real drives, model and Markov chain, with the
   relative deviation from the real drives.
2. **Given** 3 seeds, **When** the evaluation runs, **Then** the model's distance to the real
   drives is smaller than the Markov chain's by more than the noise threshold, or the report states
   that it is not.

---

### User Story 3 - Same cycle on PC and board (Priority: P2)

A developer runs the PC reference with the same model, seed and settings as the board and gets the
identical sequence (Constitution III). This makes every generated cycle reproducible and lets the
evaluation run on the PC instead of the board.

**Why this priority**: The project's core guarantee; the evaluation on the PC is only valid for the
board if both give the same sequences.

**Independent Test**: Generate cycles for a fixed list of seeds on the host runtime and on the
board; compare token by token.

**Acceptance Scenarios**:

1. **Given** a fixed list of seeds, **When** the PC reference and the board generate cycles,
   **Then** all sequences are identical.

---

### User Story 4 - Choose the kind of drive (Priority: P3)

The owner chooses the kind of drive with a start token (for example city, rural road, highway, if
the data allows such a split) and the generated cycle shows the typical pattern of that kind (many
stops in town, steady speed on the highway).

**Why this priority**: Makes the demo richer and is the advantage over a plain Markov chain, which
cannot be conditioned (research); the PoC works without it.

**Independent Test**: Generate cycles per kind; their characteristic values differ in the expected
direction (standstill share, mean speed).

**Acceptance Scenarios**:

1. **Given** a model trained with kinds of drive, **When** cycles of two kinds are generated,
   **Then** their mean speed and standstill share differ in the direction of the real drives of
   those kinds.

---

### Edge Cases

- **Cycle longer than the model context** (context 104 tokens at the board budget): the length the
  board can generate in one window is the limit; longer cycles are either cut or continued with a
  sliding window, and the report says which.
- **Implausible jumps** (e.g. 0 → 80 km/h in one second): counted against the plausibility limit;
  the output is not corrected after the fact, so the measurement stays honest.
- **Speeds above the highest class**: clipped to the highest class during data preparation; the
  share of clipped seconds is reported.
- **Gaps or noise in the source data** (missing CAN samples, GNSS jumps): segments with gaps are
  dropped or split during preparation; the number of dropped seconds is reported.
- **Kind of drive not present in the data** (comma2k19 is mostly highway): the start token for that
  kind is not offered rather than trained on too little data.
- **Temperature**: too low gives monotone cycles, too high gives jumps; one fixed temperature is
  chosen on validation data and used for the report and the demo.
- **Unknown or missing start token / seed**: the command uses documented defaults.

## Requirements *(mandatory)*

### Functional Requirements

**Data**

- **FR-001**: Training and test data MUST come only from open datasets whose licence is entered in
  `DATA_LICENSES.md` before use; comma2k19 (MIT) is the intended source. No own test drives.
- **FR-002**: A reproducible preparation step MUST turn drives into token sequences: resampled to a
  fixed time step, speed quantised into fixed classes, segmented into cycles, split into training,
  validation and test drives by whole drives (no drive in two splits).
- **FR-003**: Time step and class width are set in clarification; the class set MUST fit the
  existing vocabulary limit of the model file unless the spec explicitly justifies a format change
  (see FR-010).

**Model and generation**

- **FR-004**: A model MUST be trained on the token sequences with the existing training pipeline
  (CPU for small runs, DGX Spark for real runs) and exported in the board's model format.
- **FR-005**: The board MUST generate a cycle on a console command, with optional seed, length and
  start token, and print the speed values and a text curve; it MUST report the time taken.
- **FR-006**: The PC reference MUST generate the identical token sequence for the same model, seed,
  temperature and start token (Constitution III); parity cases for sampling MUST be added to the
  parity tests.
- **FR-007**: Runtime and firmware MUST NOT contain anything specific to drive cycles (roadmap rule
  6): the meaning of tokens (km/h per class, names of kinds of drive) comes from the model file or
  configuration, and the command and curve output work for any numeric token set.

**Quality measurement**

- **FR-008**: An evaluation MUST compare generated cycles with real test drives and with a
  first-order Markov chain trained on the same training data, on: speed distribution, acceleration
  distribution, standstill share, mean v·a (positive part), stop durations; each as a distance or
  relative deviation from the real test drives, with 3 seeds and a noise threshold fixed before the
  first run.
- **FR-009**: The evaluation MUST count physically implausible accelerations against a fixed limit
  set before the first run (e.g. |a| above a stated m/s² value) and report their share.
- **FR-010**: If the token representation needs a change to the UTNY format, the spec MUST record
  the reason; the change MUST raise the format version, keep older models loadable, and update the
  parity vectors in the same change (Constitution IV, Development Workflow).
- **FR-011**: Results MUST be stored under `bench/results/` and tied to the benchmark of specs/007
  as decided in clarification; a measurement report MUST be written in the spec directory.

**Demo**

- **FR-012**: A fixed demo script MUST generate cycles with fixed seeds (and kinds of drive, if
  available) on the NodeMCU, with expected outputs from the PC reference, and run next to
  `chemie-nodemcu` as roadmap rule 2 asks.
- **FR-013**: The demo text MUST name the use of the generator (synthetic test data, privacy:
  no raw drive leaves the vehicle, test-bench cycles), so the demo is not shown as a toy.

### Key Entities

- **Drive** (Fahrt): one recorded trip of the source dataset with speed per time; belongs to exactly
  one split.
- **Cycle** (Fahrzyklus): a segment of a drive or a generated sequence; speed classes per time step,
  optionally a kind of drive.
- **Speed class**: a fixed km/h range mapped to one token; its km/h value is part of the model's
  data, not of the code.
- **Kind of drive**: optional start token (e.g. city, rural road, highway), only if the data
  supports it.
- **Baseline**: first-order Markov chain over the same classes and splits.
- **Characteristic values** (Kennwerte): the statistics of FR-008 and FR-009.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On held-out test drives, the generated cycles are closer to the real drives than the
  Markov chain's cycles on the characteristic values of FR-008, by more than the noise threshold,
  with 3 seeds. Orientation from the literature: below 10 % relative deviation per value.
- **SC-002**: At most 1 % of the generated one-second steps have a physically implausible
  acceleration.
- **SC-003**: The budget gate holds: RAM arena ≤ 35 KB with ≥ 10 % reserve, model and firmware
  within the flash limits of the table above.
- **SC-004**: A 60-s cycle is generated on the board in a measured time (expected about 12 s); the
  time is in the report.
- **SC-005**: PC and board give identical sequences for all seeds of the parity and demo lists.
- **SC-006**: The demo runs on the NodeMCU, and the owner accepts it for his audience.
- **SC-007**: No drive-cycle-specific code in runtime or firmware (reviewed in the diff); every
  data source is listed in `DATA_LICENSES.md`.

## Assumptions

- comma2k19 is about 33 hours of highway commuting in California with CAN speed, GNSS and IMU
  (research). The CAN speed is used; GNSS and IMU only if they help to clean the data.
- A 60-s cycle at 1 token per second fits the board context (104 tokens).
- The existing seeded sampling is the starting point for parity; whether its float math is
  identical on host and ESP8266 is checked first in the plan, and an integer sampling path is added
  if it is not.
- Board measurements need the owner's hardware; the coding session prepares everything that runs on
  the PC and records what is left for the board.
- Out of scope: own test drives; ESP32-S3; real-time sensors; compression and surprise alarm
  (options 1/2, possible later on the same model); charging point, free text to command, rule
  knowledge; changing the demo topic chemistry or the `chemie-nodemcu` baseline; raising budgets;
  LinkedIn audience.
