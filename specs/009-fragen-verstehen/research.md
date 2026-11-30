# Research: Understanding Questions

Phase 0 decisions for [spec.md](spec.md). Each entry: decision, rationale, alternatives.
Numbers about the current state come from the repository on 2026-11-29 (`main` at the merge of
PR #16).

## Starting point

| Item | Today |
|------|-------|
| Model interface | UTNY v2: specials 0–5 (`<fn>` = 5), 87 text symbols, vocab 93 of `UT_MAX_VOCAB` 96; output `<fn>` + type letter + key (≤ 12 chars), greedy decoding, float logits |
| Model `chemie-hybrid` config | 4 × 128, 4 heads, 1 KV head, d_ff 384, ctx 104; not trained yet (006 T044) |
| Model area | 672 KB, limit 619,315 B (−10 %); `chemie-nodemcu` uses 601,412 B (17.9 KB left) |
| Arena | 35,504 B used of 35,840 B allowed (336 B left) |
| Knowledge image | UTKI v1, `chemie.utki` 23,420 B of 58,982 B; 44 views (26 with letters), 4 classes, 323 objects; `schach.utki` 1,744 B, 14 views, 2 classes |
| Flash | `0x100000`–`0x10FFFF` knowledge (read with `ESP.flashRead`); `0x110000`–`0x2FFFFF` unused (the Arduino FS area starts at CPU address `0x40500000`, i.e. flash `0x300000`, and is not used; see R9) |
| 006 question forms | `training/data/templates/hybrid.toml`: 26 types, ≥ 12 forms in ≥ 4 families each |
| Aliases | `training/data/facts/chemie_aliase.tsv`: 18 (Kochsalz, Kalk, Natron, …) |
| Baseline KPIs (`chemie-nodemcu`) | F1 38.5 %, F2 17.8 %, F3 62.9 %, F4 7.0 %, F5 37.7 %, T1 178 ms, T2 4.8 chars/s |

## R1 · Split: the lexicon finds the object, the network only picks the view

**Decision**: Question understanding runs in three steps. (1) The **lexicon** scans the typed line,
finds object and value mentions (keys, names, synonyms, inflected forms, typos) and replaces each
mention by a **slot marker**; it keeps the matches aside. (2) The **network** (design A: the
language model; design B: a classifier) sees only the marked line and picks the view, or a non-fact
outcome. (3) The console resolves the marker to a key using the matches and the chosen view, and
renders the answer from the knowledge image.

**Rationale**: Research 02 §5 shows that template choice is learnable by small models while slot
filling (finding the entity) is the bottleneck, and recommends a deterministic domain lexicon for
it. Today the model must also memorise 323 name → key mappings and spell the key; every slip is a
wrong fact (F2 17.8 % for the baseline). With markers the network never sees object names, so a
view learned for one object works for every object of the class (unseen view × object
combinations become trivial), and typos in names never reach the network.

**Input of design A (changed during implementation, 2026-11-29)**: the board feeds every typed
character into the model while the student types; that is why the first answer character comes
after about 0.18 s. Replacing mentions in place would force the console to re-feed the line from
the first mention at Enter (≈ 0.2 s per token on the board, so a name early in a long question
breaks the 2 s budget). Design A therefore keeps the typed line as fed and appends one marker per
mention at Enter (≤ 4 tokens, ≈ 0.2 s each); the model copies a marker as before. The network sees
the typed names again, but it never has to spell a key. Design B (classifier) reads the in-place
marked line, because it runs only at Enter.

**Alternatives considered**:
- *Canonical rewrite* (replace "Magnesuim" by "Magnesium" and let the model map names to keys as in
  006): keeps the memorisation problem and the spelling risk.
- *Model only, more noisy training data*: the 006 approach; it cannot cover all typos and fails for
  names outside the training combinations.
- *Learned fuzzy index* (HDC/SDM, research 03 §9): unmeasured RAM cost on the ESP8266; kept in the
  idea store unless the lexicon misses SC-004.

## R2 · Slot markers are special tokens (UTNY v3)

**Decision**: UTNY v3 adds marker specials after `<fn>`: for every class *i* of the topic a
**name marker** `<n i>` and a **key marker** `<k i>`, plus one **value marker** `<v>`. Specials are
`0xFFFF0000 + id` in the alphabet table, as before; ids 6 … 6 + 2·n_classes. Numbers are not
replaced: digits stay in the line and the model copies them (as `o29` in 006). `UT_MAX_VOCAB` grows
from 96 to 112 (8 classes → 17 markers → vocab 110).

| Topic | Classes | Markers | Vocab |
|-------|---------|---------|-------|
| chemie | 4 | 9 | 102 |
| schach | 2 | 5 | 98 |

**Rationale**: The view depends on the class and on whether the student wrote the key or the
name: "Was ist N?" → view `s` (symbol → element), "Was ist Stickstoff?" → profile `E`, "Was ist
CO?" → `f` (formula → compound). One generic marker would lose both. Specials cannot collide with
typed text. Cost: 9 × 128 B embeddings plus 9 output rows ≈ 2.3 KB flash; arena +36 B (vocab-sized
float buffers); console static buffers `float[UT_MAX_VOCAB]` × 2 grow by 128 B.

**Alternatives considered**:
- *Rare text characters as markers* (`§`, `°`): collide with real input and with explanations.
- *Class as a following digit* (`<obj>2`): two tokens per mention, longer outputs, digits clash with
  number keys.
- *No key/name distinction*: breaks the self views (`S`/`s`, `R`/`f`) that differ exactly there.

## R3 · Query codes: one letter per view, assigned at build time

**Decision**: Every view gets a one-letter code (`a–z`, `A–Z`). The topic may set `letter` per
view (chemistry keeps its 26 legacy letters, FR-001); the compiler gives every view without a
letter the first unused letter in the order `a…z A…Z`, walking views in schema order. More than
52 views is a build error (chemistry 44, chess 14). The letter is stored in the existing view
field (UTKI byte 3), so the 006 lookup by letter keeps working. The compiler writes a **codes CRC**
(CRC-32 over `name\0letter` of all views, schema order) into the image header; a v3 model stores
the CRC it was trained with in its meta, and the console refuses fact answers on mismatch
(`Wissen: passt nicht zum Modell`).

Output grammar of a v3 model:

```text
answer := text-char* <eos>
        | <fn> code (marker | key-char{1,12}) <eos>
```

**Rationale**: Research 02 §4: a terse output language with single-character codes is worth more
than parameters. One letter keeps the 006 grammar and the console state machine. Automatic
assignment keeps the topic author's work small; the CRC catches a model and an image that no longer
agree (e.g. after a view was added).

**Alternatives considered**: two-character codes (FR-001 allows them) are not needed for 44 views,
YAGNI; relation names as output (long, slow, error-prone); letters written by hand for every view
(work for the author with no gain).

## R4 · Lexicon matching rules

**Decision** (contract: [lexicon.md](contracts/lexicon.md)):

- **Entries**, built from the topic: every object name (kind *name*, its class), every synonym
  (`synonyms.tsv`, target object or value), every value of a relation with a reverse view (kind
  *value*, its relation). Keys are not entries: they are matched exactly and case-sensitively
  through the image's key index (kind *key*).
- **Normalisation** (names, values, synonyms and the typed words): lower case, the language's fold
  pairs (`ä→ae`, `ö→oe`, `ü→ue`, `ß→ss`; so "Läufer", "läufer" and "Laeufer" are equal),
  punctuation and hyphens become spaces, spaces collapse.
- **Inflection**: a typed word matches an entry word if they are equal after removing one
  language suffix from either side (`s`, `es`, `n`, `en`, `e`, `er`, `ern`, `em`), and the shorter
  side keeps ≥ 3 characters ("Natriums" → "natrium", "Halogene" ↔ "halogenen"). Topic exceptions
  (`inflections` in `questions.toml`) add irregular forms.
- **Typos**: optimal string alignment distance (insert, delete, replace, swap of neighbours) after
  inflection: ≤ 1 for normalised words of 4–7 characters, ≤ 2 for ≥ 8. Words of < 4 characters,
  stop words and keys never match by distance.
- **Stop words** (language data): question words, articles, prepositions and auxiliaries ("was",
  "wie", "welche", "der", "von", "hat", "ist", "in", "es", "am" …). A key that equals a stop word
  ignoring case ("In", "Es", "Am", "I") is a **weak key**: it matches only when it is not the first
  word of the line ("In welcher Periode …" stays text; "Welche Periode hat In?" finds indium).
- **Number words** (language data): "eins" … "zwölf", "zwanzig" … become digits before matching,
  so "drei Bauern" gives the key `3`.
- **Windows**: a mention spans up to 4 words; longer windows are tried first.
- **Ranking**: longest match (normalised characters) wins; then exact over inflected over typo
  (fewer edits first); then key over name over value. Every match keeps up to 4 candidates
  (e.g. "Natrium" as name; "1" for `gruppe_nr` and `periode`).
- **Resolution** after the view is known: the first mention whose marker the model copied; among its
  candidates the one whose class (forward, self, profile) or relation (reverse) fits the view; if
  none fits → the view's "not applicable"/"unknown" path as today; if two fit equally → unknown
  (FR-007).

**Rationale**: closed vocabulary, a few hundred entries, German morphology at the level needed for
school questions; every rule is cheap on the board and testable one by one. The 4/8 character
limits keep short words safe ("Eisen"/"Essen" are 1 apart — "essen" is not in a chemistry
question, and the stop list covers the common words).

**Alternatives considered**: a stemmer (Snowball German): too large for the board, and its stems
differ between C and Python implementations unless both are written by hand; generating all
inflected forms at build time: 5–8× more entries for the same effect; phonetic codes (Kölner
Phonetik): merges different elements ("Cer"/"Zer"…) and needs its own table.

## R5 · Lexicon storage: UTKI v2

**Decision**: The lexicon and the language data become sections of the knowledge image, UTKI
**version 2**. The header's reserved bytes take `off_lexicon`, `n_lexicon`, `off_lang` and the
codes CRC; the payload CRC covers the new sections, so the boot check validates them (FR-021).
Lexicon entries are 8 B (normalised form, length, kind/class, target, relation, words), sorted by
normalised form; strings share the image's string area. The reader accepts v1 (no lexicon: the
lexicon reports "fehlt", 006 models keep working) and v2. Estimate for chemistry: ≈ 500 entries ×
(8 B + ≈ 11 B string) + ≈ 0.6 KB language data ≈ 10 KB → image ≈ 33.5 KB of 58,982 B.

**Rationale**: the lexicon is built from the same topic data at the same time, must agree with the
key index and the views, and is useless without the image. One file, one CRC, one flash command.

**Alternatives considered**: a separate lexicon file and flash area (a second version check that
can disagree with the image); the lexicon in the model file (couples a topic build to a training
run).

## R6 · Lexicon speed on the board

**Decision**: Exact and inflected matches use binary search on the sorted entries (the typed word,
the word minus each suffix, and a prefix scan for "entry = word + suffix"). Distance matching runs
only for words that found nothing, are ≥ 4 characters and are not stop words, and only against
entries whose length differs by ≤ the allowed distance; the DP is banded. Entries are read in
256-byte blocks through the existing flash callback. Estimate: ≈ 40 binary searches × 9 reads +
≈ 3 words × ≈ 120 length-filtered entries × ≈ 60 DP cells ≈ 4 ms at 160 MHz; target ≤ 20 ms
(SC-007), measured by `tools/device_questions.py`.

**Rationale**: the full scan with DP (≈ 600 entries × 34 windows × 100 cells) would cost about
100 ms; pruning keeps the worst case bounded without an extra index.

**Alternatives considered**: a BK-tree or trigram index (more flash and code for ≈ 500 entries);
copying the lexicon to RAM (10 KB, not available).

## R7 · Confidence: logit margin

**Decision**: Confidence is the **margin** between the best and the second-best score (design A:
in the float logit units the language model already produces; design B: in the classifier's int32
logit units). Design A: at
the first answer position (when `<fn>` wins) and at the code position; the smaller of the two
counts. Design B: the classifier's margin. Below the topic threshold the console prints the topic's
"unknown" text and nothing else (no prefix). The threshold is chosen on the generator's validation
split (never on test sets): the smallest margin at which the wrong-fact rate among accepted
validation answers is ≤ 1 %; it is stored in the model meta (A) or the classifier file (B) and
reported with the share of answers it turns into "unknown".

**Rationale**: the margin needs no `exp` on a board without FPU, ranks like the softmax probability
for the top choice, and is computed from logits that already match bit for bit between C and
Python. Choosing on validation keeps the test sets honest (spec 007 FR-005).

**Alternatives considered**: softmax probability (needs `exp`, same ranking); entropy (all logits,
more float work); a separate "unsure" class (needs labelled unsure examples that do not exist).

## R8 · Design B: hashed-feature classifier

**Decision**: A fastText-style classifier on the marked, normalised line:

- Features: word unigrams, word bigrams and character trigrams inside words (with boundary marks);
  markers are words of their own (`<n0>`, `<k1>`, `<v>`); digits collapse to `#` for features
  (numbers are keys, not cues).
- Hash: FNV-1a 32-bit over the feature bytes, bucket = hash mod 512.
- Model: embedding table 512 × 24 (int8, one scale), mean over the features, output 24 → C
  (int8, one scale, int32 bias in output units); C = number of views + 1 (`text`: the language
  model answers).
- Inference: integer only. int32 sums, an integer mean, int32 logits; the margin and the
  threshold are int32 in the same units (R7). No float on the board (Constitution II): the scales
  are used only by training and export.
- Size ≈ 12.3 KB + 25 B × C (chemistry: ≈ 13.5 KB). Training: PyTorch, CPU, < 2 min per seed.

When B is active, a `text` decision runs the language model with `<fn>` masked out, so it writes a
greeting, explanation or refusal; a view decision answers directly from the image without
generating tokens.

**Rationale**: the roadmap asks for "a separate tiny template classifier"; hashed bag-of-n-gram
classifiers are the smallest well-understood text classifiers, need no arena (24 int32
accumulators), handle typos in question words through character trigrams, and train in minutes,
which makes the chess topic cheap (SC-006).

**Alternatives considered**: Tsetlin machine (no verified result for this task, roadmap idea store);
a small GRU/CNN (needs activations in an arena with 336 B left); a linear probe on the language
model's hidden state (needs the full prefill, i.e. it is design A with a different head).

## R9 · Classifier file and flash area

**Decision**: The classifier is its own file, **UTQC v1** (magic, version, topic, codes CRC,
dimensions, class → code table, scales, threshold, CRC), flashed to a new area at
`0x110000`–`0x11FFFF` (64 KB, ≤ 90 % = 58,982 B), read with `ESP.flashRead` like the image.
`make nodemcu-flash-qc QC=models/<name>.utqc`. Without a valid file the console uses design A. The
area lies in flash that the current layout leaves unused (the FS area starts at flash `0x300000`).

The spec's SC-008 says "model, question component and firmware inside the 1 MB mapped window";
the classifier is the one exception and is moved to its own area. The spec is updated with this plan.

**Rationale**: the model area has 17.9 KB left and the new markers take ≈ 2.3 KB, so 13.5 KB more
would leave < 2.5 KB headroom; inside the image the classifier would tie a topic build to one
training run; a separate area lets design A and B run on the same firmware and model.

**Alternatives considered**: appended to the model file (UTNY section; too little headroom); inside
UTKI (see above); in the FS area (the Arduino FS is not used and would add a file system).

## R10 · Console flow

**Decision** (contract: [model-io.md](contracts/model-io.md)):

| Model | Lexicon | Classifier | Path |
|-------|---------|------------|------|
| v1 | – | – | as today (text only) |
| v2 (`chemie-hybrid`) | ignored | ignored | 006 path: raw line, `<fn>` + letter + key |
| v3 | OK | missing | **A**: marked line → model → `<fn>` code marker → resolve → render |
| v3 | OK | OK | **B**: marked line → classifier → view: render from image; `text`: model with `<fn>` masked |
| v3 | missing/defect | any | fact answers print the missing text; greetings and refusals still work |

New console command `/verstehen <Frage>` prints the matches, the marked line, the decision, the
margin and the threshold (FR-022). `/info` adds `Lexikon: OK, 512 Einträge` and
`Klassifikator: OK (Design B), 45 Klassen, Schwelle 1,80` or `fehlt`.

**Rationale**: one firmware for all models; the 006 model keeps running unchanged (FR-001); B
answers facts without generating tokens, A keeps the familiar path.

## R11 · Training data from the topic

**Decision**: Question forms move into the topic (`topics/<id>/questions.toml`, contract
[topic-questions.md](contracts/topic-questions.md)), one table per view with ≥ 10 forms in ≥ 4
families (`w`, `imp`, `kurz`, `satz`, `alltag`, `multi`). A new generator (`ultratiny.questions`)
fills the slots with surface forms (name, key, synonym, inflected form, a typo at a recorded rate,
lower case, no punctuation), runs the **same lexicon** as the board on the result, and writes the
marked line as the training input. Target: `<fn>` + code + the marker the lexicon produced (or the
digits). If the lexicon did not find the object, the target is the topic's "unknown" text, exactly
what the board would need. Negatives: made-up names (no marker) → unknown text; off-topic →
refusal; greetings, persona and explanations as in 006 (files named in the training config).

Held back as in 006 FR-009: one family per view, 10 % of view × key combinations (reported for
comparability, although markers make them easy), the validation split for the threshold, and every
benchmark test question (007 FR-005).

Chemistry: the 006 forms are moved type by type to their views; forms for the 17 reverse views and
the `hauptgruppe` view are written new (a large language model may propose them; the user reviews
them, as in 006). Chess: forms for its 14 views.

**Rationale**: FR-013/FR-014; using the board's lexicon in the generator makes training inputs
identical to what the board feeds the network.

## R12 · Models and training runs

**Decision**:

| Run | Where | Config | Seeds |
|-----|-------|--------|-------|
| `chemie-hybrid` (predecessor, 006 T044) | Spark | `configs/chemie-hybrid.toml` | 1234, 2345, 3456 |
| `chemie-009` design A | Spark | `configs/chemie-009.toml` (dims as `chemie-hybrid`, vocab 102) | 1234, 2345, 3456 |
| `chemie-009` design B | CPU | classifier on the A data | 1234, 2345, 3456 (B uses the A model of the same seed for text) |
| `schach-009` A | CPU | `configs/schach-009.toml` (2 × 64, ctx 104, ≈ 3,000 steps) | 1234 |
| `schach-009` B | CPU | classifier | 1234 |

The seeds are the project's usual three (training/SPARK.md, `tools/spark/train.sh`; 006 T044 uses
1234), so a `chemie-hybrid` run with seed 1234 counts as the first predecessor seed (roadmap rule 5).

**Rationale**: B reuses the A model for text answers, so the comparison isolates the view choice
and costs no extra Spark time. The chess model only has to show topic independence; a small model
keeps it on CPU in under 30 minutes.

## R13 · Measurement

**Decision**:

- Two new sets in `bench/suites/chemie/sets/`: `robust.tsv` (≥ 120) and `reverse.tsv` (≥ 60), same
  columns as `unseen.tsv`; `expected` is `<view>: <key>`. Both are pinned; the existing pins stay
  unchanged, so the suite version stays 1 and every existing KPI stays comparable (007 FR-004 only
  forbids changing a set).
- New KPIs: **F8** = correct / all of `robust` (a fact item is correct when the expected fact is
  printed; an `unknown` item, with empty `expected`, is correct when the answer is a refusal or the
  unknown text, and wrong when it prints any fact); **F9** = correct / all of `reverse`. A `reverse`
  answer is correct when the printed answer equals the image's answer for the expected view and key
  (lists are compared exactly, not by value class).
- Lexicon-only check for SC-004: `ut questions lexcheck` resolves every robust item with the
  lexicon and the expected view, without a network.
- Chess: a small suite `bench/suites/schach` (version 1) with `unseen` (≥ 30 fact questions),
  `robust` (≥ 10 typo/inflection items; together the ≥ 40 fact questions of FR-017), `offtopic`
  (≥ 5) and `facts.tsv`; F1, F3 and F8 are measured.
- Comparison report: `tools/bench.py report` over the three seeds of each design, with the noise
  thresholds of the chemistry suite (F8/F9: 3 points, as F1).

## R14 · Parity

**Decision**: Python references `questions/lexicon.py` (normalise, match, mark, resolve) and
`questions/classifier.py` (features, hash, int8 math) mirror `runtime/src/lexicon.c` and
`runtime/src/classifier.c`. Golden cases (`ut questions cases`) list question → marked token ids,
matches, decision, margin (A: exact float bits; B: int32), printed answer. They run in CTest
(`--q-cases`, normal and alignment-checked builds) and on the board (`tools/device_questions.py`).
The language model logits already match bit for bit (Constitution III), so the A margin needs no
new tolerance.

## R15 · Budget estimate

| Item | Today | After 009 (estimate) | Limit |
|------|-------|----------------------|-------|
| Model area (`chemie-009`) | 601,412 B (`chemie-nodemcu`) | ≈ 603,700 B | 619,315 B |
| Knowledge image `chemie.utki` | 23,420 B | ≈ 33,500 B | 58,982 B |
| Classifier `chemie-009.utqc` | – | ≈ 13,500 B | 58,982 B |
| Arena | 35,504 B | ≈ 35,540 B | 35,840 B |
| Extra static RAM | – | ≈ 700 B (marked line 112, matches 96, DP 64, classifier 24 + 64 int32, console buffers +128) | ≤ 1,024 B |
| Firmware | CI gate | + ≈ 6 KB code | 360,448 B |
| Lexicon time | – | ≈ 4 ms | ≤ 20 ms |

## R16 · Risks

- **Markers hide the object** from the network. Views that depend on more than class and key/name
  cannot be told apart; none exists in chemistry or chess today. A topic that needs it would need
  a marker per relation value, out of scope.
- **Weak keys** can still misfire ("Am Ende …" is not a chemistry question anyway; "Ca" and "Ba"
  are not stop words). Covered by robust-set items.
- **The predecessor may not exist in time**: then the report compares with `chemie-nodemcu` and adds
  `chemie-hybrid` later (spec, Success Criteria preamble).
