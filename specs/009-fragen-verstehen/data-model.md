# Data Model: Understanding Questions

Entities from [spec.md](spec.md) "Key Entities", with fields, rules and states. File syntax is in
[contracts/topic-questions.md](contracts/topic-questions.md), matching and the image sections in
[contracts/lexicon.md](contracts/lexicon.md), the model interface and console in
[contracts/model-io.md](contracts/model-io.md), the classifier in
[contracts/classifier-format.md](contracts/classifier-format.md). Decisions: [research.md](research.md).

## Query code

| Field | Rule |
|-------|------|
| `view` | a view of the topic |
| `letter` | one ASCII letter, unique per topic; from `schema.toml` if set (chemistry: the 26 legacy letters), else assigned by the compiler (first unused, `a…z A…Z`, schema order) |

A topic has ≤ 52 views. The **codes CRC** (CRC-32 over `name\0letter`, schema order) identifies the
assignment; it is stored in the image (v2) and in every model and classifier trained on it.

## Slot marker

| Field | Rule |
|-------|------|
| `kind` | `name`, `key`, or `value` |
| `class` | class index 0–7 (name and key); none for value |
| `token id` | `6 + 2·class` (name), `7 + 2·class` (key), `6 + 2·n_classes` (value) |

## Lexicon entry

| Field | Rule |
|-------|------|
| `form` | normalised text (lexicon.md §1), 1–4 words, ≤ 40 B |
| `kind` | `name` (object name or object synonym) or `value` (value of a relation with a reverse view, or value synonym) |
| `target` | object number (name) or (relation, value id) (value) |
| `class` | the object's class (name) |
| `synonym` | flag |

Rules: forms are not stop words; two entries with the same form and the same kind must have
different targets (both kept as candidates); a synonym must not equal another target's name.
Keys are not entries: they come from the image's key index.

## Language data

| Field | Rule |
|-------|------|
| `fold` | pairs (from, to), applied in order |
| `suffixes` | inflection endings, tried longest first |
| `stopwords` | never start a name/value window, never matched by distance; equal keys are weak |
| `numbers` | number word → integer |

One file per language (`training/data/lang/de.toml`), shared by all topics; copied into each image.

## Mention (runtime state, per question)

| Field | Rule |
|-------|------|
| `start`, `len` | span in the typed line |
| `marker` | token id of the marker that replaced it |
| `rank` | exact / inflected / typo (with edits), key / name / value |
| `candidates` | 1–4 targets with the same best rank |

≤ 4 mentions per line; no heap.

## Query

| Field | Rule |
|-------|------|
| `view` | by letter |
| `key` | resolved from a mention (marker output) or copied characters (digits, 006 keys) |
| `margin` | top1 − top2; A: float logit units, min of the `<fn>` and code steps; B: int32 classifier logit units |
| `outcome` | `fact`, `na`, `unknown` (008), `unsure` (margin < threshold → unknown text), `ambiguous` (two fitting candidates → unknown text), `text` (model writes), `missing` (image, lexicon or codes mismatch) |

## Question form

| Field | Rule |
|-------|------|
| `view` | view name |
| `text` | pattern with exactly one slot `{name}`, `{key}` or `{v}`, allowed by the view's kind |
| `family` | `w`, `imp`, `kurz`, `satz`, `alltag`, `multi` |

≥ 10 forms in ≥ 4 families per view. One family per view (not `multi`) is held back.

## Training example

| Field | Rule |
|-------|------|
| `typed` | form filled with a surface form, then noise (lower case, no punctuation, typo at rate `typo_rate`, inflection) |
| `marked` | design A: the typed characters plus one marker per lexicon mention (contracts/model-io.md §2); design B: the in-place marked line |
| `target` | `<fn>` + letter + marker/digits, or text (unknown, refusal, greeting, explanation) |
| `split` | `train`, `val`, `heldout_family`, `heldout_combo` |

If the lexicon misses the object of a fact example, the target becomes the topic's unknown text and
the miss is counted in `datagen.json`.

## Question-understanding component

| Field | Design A | Design B |
|-------|----------|----------|
| artefact | UTNY v3 model | UTQC v1 file + the A model of the same seed |
| trained on | marked lines → targets | marked lines → letter or `text` |
| threshold | meta `margin` | header `threshold` |
| identity | meta `topic`, `codes`, `classes` | header `topic`, `codes_crc` |
| where | model area | flash `0x110000` |

**Status at boot** (console): `A`, `B`, or `missing` (no lexicon, or codes CRC differs) — see
model-io.md §3.

## Test sets (new)

| Set | Suite | Size | Columns | KPI |
|-----|-------|------|---------|-----|
| `robust.tsv` | chemie | ≥ 120 | `id grade kind question expected` (`expected` = `<view>: <key>`, or empty for `unknown` items: correct = refusal/unknown text) | F8 |
| `reverse.tsv` | chemie | ≥ 60 | same; views of kind reverse and the rule result | F9 |
| `unseen.tsv` | schach | ≥ 30 fact questions | same | F1 |
| `robust.tsv` | schach | ≥ 10 typo/inflection items (with `unseen`: ≥ 40 fact questions, FR-017) | same | F8 |
| `offtopic.tsv` | schach | ≥ 5 | as chemie | F3 |

Frozen and pinned before training; reviewed by the user; excluded from training (007 FR-005).

## Comparison record

| Field | Rule |
|-------|------|
| `design` | A or B |
| `seeds` | 1234, 2345, 3456 |
| `kpis` | F1–F5, F8, F9, T1, T2, R1, R2 per seed, mean and spread |
| `choice` | the winner by FR-012 and the reason, written to `measurements.md` and the report |
