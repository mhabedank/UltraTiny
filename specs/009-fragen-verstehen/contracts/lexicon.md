# Contract: Lexicon (Matching and UTKI v2 Sections)

The lexicon finds object and value mentions in a typed line and replaces them by slot markers
(research R1, R2, R4–R6). Implemented in `runtime/src/lexicon.c` (`runtime/include/utiny_lexicon.h`)
and in the Python reference `training/src/ultratiny/questions/lexicon.py`; both MUST produce the
same marked line, matches and resolutions for every input (FR-020).

## 1. Normalisation

`norm(s)`: apply in this order:
1. Lower case for ASCII letters and `ÄÖÜ` → `äöü`.
2. Fold pairs of the language data (`ä→ae`, `ö→oe`, `ü→ue`, `ß→ss`).
3. Every byte that is not `a–z`, `0–9` or a byte ≥ 0x80 becomes a space.
4. Collapse runs of spaces; trim.

Words are the space-separated parts of `norm(line)`. Number words are replaced by their digits
before matching.

**Raw tokens** for keys: the line split on whitespace only, each token stripped of leading
`"'(` only if unbalanced, and of trailing `?.!,;:"'`. Keys keep case and inner punctuation
(`Ca(OH)2`, `CO2`, `e1`).

## 2. Entries

| Kind | Source | Target | Marker |
|------|--------|--------|--------|
| key | image key index (exact bytes, case-sensitive) | object | `<k c>`, c = class of the object |
| name | object names, synonyms of objects | object | `<n c>` |
| value | values of relations that have a reverse view, synonyms of values | (relation, value id) | `<v>` |

Numbers (`[0-9]+([,][0-9]+)?` as a whole raw token) are never replaced; they stay in the line.

## 3. Matching a line

Positions are walked left to right over words. At each position:

1. **Key**: if the raw token at this position is a key of the image → candidate (kind key). A
   *weak key* (equal to a stop word ignoring case) counts only if the position is not 0.
2. **Windows**: for n = 4, 3, 2, 1 words starting here, the window string `w` (words joined by one
   space) is looked up:
   - exact: an entry with form `w`;
   - inflected: the first n − 1 words exact, the last word equal after removing one suffix from
     either side (the shorter side keeps ≥ 3 bytes), or mapped by the topic's `inflections`;
   - typo (only for n = 1, a word of ≥ 4 bytes that is not a stop word or a number, and only if
     1 and 2 found nothing at this position): the smaller OSA distance of `w` and of `w` without
     its longest matching suffix to a one-word entry form, ≤ 1 (4–7 bytes of `w`) or ≤ 2
     (≥ 8 bytes); only the entries with the smallest distance are candidates.
3. **Pick**: the candidate with the longest normalised span; ties, earlier wins: exact, inflected, typo
   (fewer edits first), then key, name, value. Up to 4 candidates with the same best rank are kept
   (same span, different targets).
4. The span is replaced by the marker of the best candidate's kind and class (value: `<v>`);
   matching continues after the span. A stop word never starts a name or value window.

Up to 4 mentions per line are kept (UT_LEX_MENTIONS); later ones stay as text.

**Marked line** (input of the network): the normalised words with each mention replaced by its
marker token, words separated by one space, then `<sep>`. Example:

| Typed | Marked line |
|-------|-------------|
| `Welche Ordnungszahl hat Magnesuim?` | `welche ordnungszahl hat <n0>` |
| `Wie viele Elektronen hat das Atom des Natriums?` | `wie viele elektronen hat das atom des <n0>` |
| `Was ist CO?` | `was ist <k1>` |
| `Welche Elemente sind Halogene?` | `welche elemente sind <v>` |
| `Welche Figuren sind drei Bauern wert?` | `welche figuren sind 3 <n0> wert` |
| `In welcher Periode steht Eisen?` | `in welcher periode steht <n0>` |

## 4. Resolution

Given the chosen view and the marker the network output (or digits):

- digits/key characters (006 style): used as the key unchanged;
- a marker: the mentions with that marker, in order; a candidate fits when its class is in the
  view's class mask (forward, self, profile; target object) or its relation is the view's relation
  (reverse; target value). The first mention with exactly one fitting candidate gives its key
  (object key, or the value's text as the reverse key); a mention with two or more → outcome
  `unknown`. No fitting candidate in any mention → the first candidate of the first mention (the
  image then answers "not applicable" or "unknown" as in 008).

## 5. UTKI v2

Version 2 of [image-format.md](../../008-wissens-compiler/contracts/image-format.md). Changes only:

| Offset | Type | Field | Rule |
|--------|------|-------|------|
| 4 | u16 | version | `2` (readers accept 1 and 2) |
| 64 | u16 | off_lexicon | `NONE` if the topic has no question side |
| 66 | u16 | n_lexicon | entries |
| 68 | u16 | off_lang | language section |
| 70 | u32 | codes_crc | CRC-32 over `name\0letter` of all views in schema order (R3) |
| 74 | u16 | reserved | 0 |

In v2 every view has a letter (byte 3 of the view record, never 0).

### Lexicon entries (8 B each, sorted by form in `memcmp` order)

| Offset | Type | Field |
|--------|------|-------|
| 0 | u16 | form (string, normalised) |
| 2 | u8 | form length in bytes |
| 3 | u8 | kind (bits 0–1: 1 name, 2 value) · class (bits 2–4) · synonym flag (bit 5) |
| 4 | u16 | target: object number (name) or value id (value) |
| 6 | u8 | relation index (value), `0xFF` otherwise |
| 7 | u8 | number of words (1–4) |

Two entries may share a form (e.g. a value of two relations); they are adjacent.

### Language section

| Offset | Type | Field |
|--------|------|-------|
| 0 | u8 | n_fold, then n_fold × (u16 from, u16 to) strings |
| … | u8 | n_suffix, then u16 strings (longest first) |
| … | u16 | n_stop, then u16 strings (sorted) |
| … | u8 | n_numbers, then (u16 word, u16 value) pairs (sorted by word) |
| … | u8 | n_inflections (topic), then (u16 typed, u16 entry) pairs (sorted) |

All strings live in the image's string area. The payload CRC covers both sections.

## 6. API (C)

```c
typedef struct { uint8_t start, len, marker, n_cand; uint16_t cand[4]; uint8_t rel[4]; uint8_t rank; } ut_lex_mention;
typedef struct { ut_lex_mention m[UT_LEX_MENTIONS]; int n; } ut_lex_result;

int ut_lex_ok(const ut_kb *kb);                                   /* v2 image with a lexicon */
/* Marks `line` (typed bytes). Writes marker/text token ids via the model alphabet into ids. */
int ut_lex_mark(const ut_kb *kb, const ut_model *m, const char *line, size_t n,
                int *ids, int max_ids, ut_lex_result *r);
/* Resolves a marker token (or 0 = use key bytes) for a view; writes the key, returns its length,
 * 0 = not applicable/first candidate used, -1 = unknown (ambiguous). */
int ut_lex_resolve(const ut_kb *kb, const ut_kb_view *v, const ut_lex_result *r, int marker,
                   char *key, size_t cap);
```

No heap, no float; ≤ 400 B of state including the mentions; entries read through the image's flash
callback in 256-byte blocks.

## 7. Python reference

`ultratiny.questions.lexicon.Lexicon.from_image(img)`: `mark(line) -> (marked_text, ids, mentions)`,
`resolve(view, marker, mentions) -> key | None | AMBIGUOUS`. The generator, the classifier trainer,
the benchmark subject and the golden-case writer all use this class.
