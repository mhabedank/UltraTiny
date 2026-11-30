# Contract: Question Data of a Topic

New topic files for spec 009, next to the 008 files ([topic-format.md](../../008-wissens-compiler/contracts/topic-format.md)).
Read by `ultratiny.questions` (lexicon build, training data) and by the knowledge compiler (the
lexicon goes into the image, [lexicon.md](lexicon.md)). Nothing here is chemistry- or chess-specific;
the examples are.

## Directory

```text
topics/<id>/
├── topic.toml          # gains: language, questions, synonyms
├── schema.toml         # unchanged; views may now set `letter` for every view (R3)
├── questions.toml      # NEW: question forms per view, inflection exceptions
├── synonyms.tsv        # NEW, optional: other words for objects and values
└── …                   # objects, facts, prepare.py, compat as in 008

training/data/lang/de.toml   # NEW: German language data shared by all topics
```

## `topic.toml` additions

```toml
language = "de"                 # selects training/data/lang/<language>.toml
questions = "questions.toml"    # optional; without it the topic has no question side
synonyms = ["synonyms.tsv"]     # optional, read in order
```

## `questions.toml`

```toml
# Irregular inflected forms the suffix rule (lexicon.md) does not cover: typed form -> entry form.
inflections = { "atome" = "atom" }

[views.ordnungszahl]            # key = view name from schema.toml
forms = [
  { text = "Welche Ordnungszahl hat {name}?", family = "w" },
  { text = "Nenne die Ordnungszahl von {name}.", family = "imp" },
  { text = "Ordnungszahl {name}", family = "kurz" },
  { text = "{name} hat die Ordnungszahl ...?", family = "satz" },
  { text = "Welche Nummer hat {name} im Periodensystem?", family = "alltag" },
  { text = "Ordnungszahl und Atommasse von {name}?", family = "multi" },
  # … at least 10 forms in at least 4 families (FR-013)
]

[views."gruppe_nr<"]
forms = [
  { text = "Welche Elemente gehören zur Gruppe {v}?", family = "w" },
  { text = "Nenne alle Elemente der {v}. Gruppe.", family = "imp" },
  # …
]
```

### Slots in forms

| Slot | Filled with | Allowed in views of kind |
|------|-------------|--------------------------|
| `{name}` | the object's name, a synonym, or an inflected/typo variant (generator) | forward, self, profile |
| `{key}` | the object's key, exactly | forward, self, profile |
| `{v}` | a value of the view's relation: number as digits or number word, other values as written or inflected | reverse |

A form has exactly one slot. `multi` forms name two facts; the target is the first (as 006). One
family per view (not `multi`) is held back by the generator.

### Validation (build stops, naming file and view)

- unknown view; a view of the schema without forms when `questions` is set (every view must be
  askable, FR-009);
- fewer than 10 forms or fewer than 4 families for a view (FR-013);
- a slot not allowed for the view's kind, or not exactly one slot;
- a form longer than the suite's `max_question` (70) even when filled with the shortest surface
  (longer fills of a valid form are skipped by the generator);
- a character outside the model alphabet in a form (as 008 keys and names);
- (not a build error) a filled form that equals a benchmark test question after normalisation is
  dropped by the generator (spec 007 FR-005; `datagen.json` counts it).

## `synonyms.tsv`

| Column | Rule |
|--------|------|
| `target` | an object key, or `<relation>=<value>` for a value (e.g. `familie=Halogenen`) |
| `synonym` | the other word(s), ≤ 40 B, model alphabet, ≤ 4 words |
| `source` | allowed prefix as for facts (`DATA_LICENSES.md`); `llm:` is not allowed |

Errors: unknown target; a synonym that normalises to an existing name or synonym of another target;
a synonym that is a stop word.

The chemistry topic takes over the 18 aliases of `training/data/facts/chemie_aliase.tsv`. Chess
adds e.g. `S	Pferd	own`; spelling variants like "Laeufer" need no entry (umlaut folding).

## `training/data/lang/de.toml`

```toml
fold = [["ä", "ae"], ["ö", "oe"], ["ü", "ue"], ["ß", "ss"]]
suffixes = ["s", "es", "n", "en", "e", "er", "ern", "em"]
stopwords = ["was", "wie", "wo", "wer", "welche", "welcher", "welches", "der", "die", "das",
             "des", "dem", "den", "ein", "eine", "einen", "von", "vom", "zu", "zur", "zum", "in",
             "im", "am", "an", "auf", "hat", "haben", "ist", "sind", "es", "und", "oder", "mit",
             "bei", "für", "nenne", "gib", "bestimme", "…"]
numbers = { eins = 1, ein = 1, eine = 1, zwei = 2, drei = 3, vier = 4, fünf = 5, sechs = 6,
            sieben = 7, acht = 8, neun = 9, zehn = 10, elf = 11, zwölf = 12, zwanzig = 20 }
```

Rules: entries are normalised with `fold` before use; stop words and number words are unique;
`suffixes` are tried longest first. The file is shared; a topic cannot change it (topic exceptions go
to `questions.toml`).
