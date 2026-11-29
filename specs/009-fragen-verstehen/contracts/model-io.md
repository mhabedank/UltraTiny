# Contract: Model Input/Output (UTNY v3) and Console

Extends [function-output.md](../../006-hybrid-chemielehrer/contracts/function-output.md) (UTNY v2)
for markers, query codes and confidence (research R2, R3, R7, R10). v1 and v2 models behave exactly
as before.

## 1. UTNY v3

- Header `version = 3`; layout as v2.
- Alphabet table: entries `0 … n_special−1` are `0xFFFF0000 + k`; `n_special = 6 + 2·n_classes + 1`
  (`<pad> <bos> <sep> <eos> <unk> <fn>`, then `<n0> <k0> <n1> <k1> …`, then `<v>`). Text symbols
  follow (default alphabet, unchanged).
- `UT_MAX_VOCAB` = 112 (C and Python); `vocab_size ≤ 112`.
- Loader: `ut_model` gains `int n_markers` (0 for v1/v2) and `int marker_base` (= 6). A v3 file
  whose special count is not `7 + 2k` with `k ≤ 8` is `UT_ERR_DIMS`.
- Python: `Alphabet(markers=n_classes)`; `encode` maps marker placeholders of training files
  (`\x0E + j`, ≤ `\x1E`, control characters never typed) to marker ids; `decode` maps them back.

### Model meta (key–value strings, as `topic` in 008)

| Key | Example | Meaning |
|-----|---------|---------|
| `topic` | `chemie` | topic id (008) |
| `codes` | `9f3a0c11` | codes CRC of the image the model was trained with (hex, R3) |
| `classes` | `4` | number of classes = markers / 2 |
| `margin` | `1.80` | confidence threshold for design A (R7) |
| `data` | `…` | data version, held-back sets (as 006) |

## 2. Output grammar (v3)

Path A input (changed during implementation, see research R1 "Input of design A"): the typed line
as the console feeds it while typing (alphabet characters only), followed by one marker token per
lexicon mention, in order. Only the markers are fed at Enter, so the first character still comes
within the 2 s budget.

```text
<bos> typed-line marker* <sep> answer
answer := text-char* <eos>
        | <fn> code (marker | key-char{1,12}) <eos>
code   := one ASCII letter (a view's letter in the image)
```

Examples (chemistry; class 0 = element, 1 = compound):

| Typed | Model input | Output | Printed |
|-------|-------------|--------|---------|
| Welche Ordnungszahl hat Magnesuim? | `Welche Ordnungszahl hat Magnesuim?<n0>` | `<fn>O<n0>` | Die Ordnungszahl von Magnesium ist 12. |
| Was ist N? | `Was ist N?<k0>` | `<fn>s<k0>` | Das Symbol N steht für Stickstoff. |
| Welches Element hat die Ordnungszahl 29? | `Welches Element hat die Ordnungszahl 29?` | `<fn>o29` | Die Ordnungszahl 29 hat Kupfer. |
| Welche Elemente sind Halogene? | `Welche Elemente sind Halogene?<v>` | `<fn>x<v>` | Zu den Halogenen gehören: Fluor, Chlor, Brom, Iod und Astat. |
| Welche Ordnungszahl hat Zypherium? | `Welche Ordnungszahl hat Zypherium?` | `Das weiß ich leider nicht.` | (model text) |
| Hi | `Hi` | greeting | (model text) |

(`x` stands for whatever letter the compiler assigned to `familie<`.)

## 3. Console paths

On Enter the console decides the path once (R10):

| Model | Lexicon (`ut_lex_ok`) | Codes CRC model = image | Classifier (`ut_qc_ok`) | Path |
|-------|-----------------------|-------------------------|-------------------------|------|
| v1 | – | – | – | text only (unchanged) |
| v2 | – | – | – | 006 path, raw line (unchanged) |
| v3 | no | – | – | marked line not possible: raw normalised line is fed; a `<fn>` answer prints the missing text |
| v3 | yes | no | – | as above, but `Wissen: passt nicht zum Modell` in `/info`; fact answers print the missing text |
| v3 | yes | yes | no | **A** |
| v3 | yes | yes | yes (topic and codes CRC match) | **B** |

### Path A

1. The typed characters are already in the context (fed while typing, as in 006). At Enter,
   `ut_lex_mark` runs on the whole line and one marker token per mention is fed, then `<sep>`. The
   typed line is limited to `ctx_len − UT_ANSWER_RESERVE − 2` characters as before; at most
   `UT_LEX_MENTIONS` (4) markers follow, inside the answer reserve.
2. Generation as in 006. At the first answer token: if `<fn>` is the argmax, remember
   `m1 = top1 − top2`. At the code token: `m2 = top1 − top2`; `margin = min(m1, m2)`.
3. If `margin < threshold` (meta `margin`): print the topic's unknown text, keep generating
   silently until `<eos>`/limit (tokens stay identical with and without image), print nothing more.
4. Otherwise print the view prefix (as 006), then at the key position: a marker token →
   `ut_lex_resolve`; key characters → as 006. At `<eos>`: `ut_kb_finish` with the resolved key;
   `-1` (ambiguous) prints `fallback_sep` + unknown text after the prefix.

### Path B

1. `ut_lex_mark`, then `ut_qc_classify` on the marked line → class, margin.
2. Class = view and `margin ≥ threshold`: resolve the key from the mention whose marker fits the
   view (the first mention whose candidates fit; a number token in the line for reverse views over
   numbers); print the answer with `ut_kb_query`-style rendering. No model tokens are generated.
   No fitting mention → unknown text.
3. Class = view and `margin < threshold`: unknown text.
4. Class = `text`: generation as usual with `<fn>`'s logit set to −∞ at every step.

Statistics: path B fact answers report `0 tok` and the time from Enter to the last printed byte;
`/trace` shows the decision line.

## 4. Console commands

| Command | Output |
|---------|--------|
| `/verstehen <Frage>` | `Lexikon: <n0>=Natrium (Na, genau) …` / `Zeile: wie viele elektronen hat <n0>` / `Entscheidung: Ansicht elektronen (e), Abstand 3,42, Schwelle 1,80` (or `Text`, `unsicher`) / `Antwort: …` (FR-022) |
| `/info` | adds `Lexikon: OK, 512 Einträge` or `fehlt`, and `Klassifikator: OK (Design B), 45 Klassen, Schwelle 412` or `fehlt (Design A)` |
| `/wissen` | unchanged (008) |

`/verstehen` is not part of the normal answer and not part of parity of printed answers; it is part
of the host tests.

## 5. Host and reference

- `utiny-host --model M --facts F [--qc Q] [--console] [--q-cases CASES]`.
- `Reference.answer(question) -> (printed_bytes, trace)` runs the same path selection with the
  Python lexicon, classifier and model reference.
- `--q-cases` (TSV: question, marked ids, decision, margin bits, printed) compares C with Python.
