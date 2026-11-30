# Topics

A topic is **data only** (specs/008-wissens-compiler FR-001): the knowledge compiler turns a topic
directory into a knowledge image (`models/<id>.utki`) that the NodeMCU answers from. Nothing in the
compiler, the image format, the query engine or the firmware names a topic, a class or a relation.

```text
topics/<id>/
├── topic.toml      id, schema version, file list, budget
├── schema.toml     classes, relations, rules, views (answer templates), texts, competency questions
├── objects.tsv     key, name, class, source
├── facts/*.tsv     subject, relation, value, source   (one fact per line)
├── prepare.py      optional, reproducible: writes objects.tsv and facts/generated/*.tsv
├── compat/         optional: frozen answers of a predecessor and the reviewed changes
├── questions.toml  optional (specs/009): question forms per view, inflection exceptions
├── synonyms.tsv    optional (specs/009): other words for objects and values, with a source
└── texts.tsv       optional (specs/009): greetings, persona and refusals for a topic's own model
```

With `questions` in `topic.toml` the image is UTKI v2: every view gets a query letter, and the
image carries the topic's lexicon (names, values, synonyms, German language data from
`training/data/lang/de.toml`). A model trained on the topic (`ut pipeline` with `questions = true`)
then understands questions with typos, inflected forms and other words; see
[specs/009-fragen-verstehen](../specs/009-fragen-verstehen/spec.md).

Build and check (from `training/`):

```bash
uv run ut knowledge build --topic ../topics/<id> --out ../models/<id>.utki
uv run ut knowledge check --topic ../topics/<id> --image ../models/<id>.utki
```

Formats: [specs/008-wissens-compiler/contracts/topic-format.md](../specs/008-wissens-compiler/contracts/topic-format.md),
question data: [specs/009-fragen-verstehen/contracts/topic-questions.md](../specs/009-fragen-verstehen/contracts/topic-questions.md).

Check how the lexicon reads a question (no model needed):

```bash
uv run ut questions mark --image ../models/<id>.utki "Welche Ordnungszahl hat Magnesuim?"
```
