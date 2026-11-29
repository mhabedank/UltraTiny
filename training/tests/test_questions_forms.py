"""Question data of a topic (specs/009 contracts/topic-questions.md, tasks T007/T008).

Each validation rule is tested on a copy of the fixture topic `mini` with one defect."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from ultratiny.knowledge.topic import TopicError, load_topic
from ultratiny.questions.forms import load_lang, load_questions, norm_bytes

MINI = Path(__file__).parent / "fixtures" / "topics" / "mini"


def test_mini_loads():
    qd = load_questions(load_topic(MINI), test_questions=set())
    assert set(qd.forms) == set(load_topic(MINI).views)
    assert all(len(f) >= 10 for f in qd.forms.values())
    assert {s.synonym for s in qd.synonyms} == {"Alte Hauptstadt", "Himmelblau"}
    assert qd.inflections == {"staedter": "stadt"}


def test_no_question_side():
    topic = load_topic(MINI)
    topic.questions_file = None
    assert load_questions(topic) is None


def test_lang_de():
    lang = load_lang("de")
    assert lang.suffixes[0] == "ern" and lang.suffixes[-1] in ("n", "s")
    assert "welche" in lang.stopwords and lang.numbers["drei"] == 3
    assert "ein" not in lang.numbers  # articles are stop words, not numbers
    assert lang.norm("Läufer? Ãœ ÄÖÜß-x  Natriums!") == "laeufer Ãœ aeoeuess x natriums"


def test_norm_bytes_is_byte_based():
    fold = [(b"\xc3\xa4", b"ae")]
    assert norm_bytes("ÄÉ".encode(), fold) == "aeÉ".encode()  # É is not lower-cased (as in C)


def _copy(tmp_path: Path) -> Path:
    root = tmp_path / "mini"
    shutil.copytree(MINI, root)
    return root


def _edit(root: Path, name: str, old: str, new: str) -> None:
    p = root / name
    s = p.read_text(encoding="utf-8")
    assert old in s, old
    p.write_text(s.replace(old, new, 1), encoding="utf-8")


def _errors(root: Path) -> str:
    with pytest.raises(TopicError) as e:
        load_questions(load_topic(root), test_questions=set())
    return str(e.value)


@pytest.mark.parametrize(
    "old, new, message",
    [
        ('[views."rang"]', '[views."nirgends"]\nforms = []\n\n[views."rang"]', "unknown view"),
        ('{ text = "Was ist der Rang von {name}?", family = "w" },', "", "9 forms"),
        ('family = "satz"', 'family = "quatsch"', "family 'quatsch'"),
        ("Was ist der Rang von {name}?", "Was ist der Rang von {name} {key}?", "exactly one slot"),
        ("Was ist der Rang von {name}?", "Was ist der Rang von {v}?", "not allowed"),
        ("Was ist der Rang von {name}?", "Was ist der Rang von {name} €?", "alphabet"),
        ("Was ist der Rang von {name}?", "Was ist der Rang " + "x" * 60 + " {name}?", "longer"),
    ],
)
def test_form_validation(tmp_path, old, new, message):
    root = _copy(tmp_path)
    _edit(root, "questions.toml", old, new)
    assert message in _errors(root)


def test_too_few_families(tmp_path):
    root = _copy(tmp_path)
    p = root / "questions.toml"
    s = p.read_text(encoding="utf-8")
    head, rest = s.split('[views."rang<"]', 1)
    for fam in ("imp", "satz", "alltag", "multi"):
        head = head.replace(f'family = "{fam}"', 'family = "w"')
    p.write_text(head + '[views."rang<"]' + rest, encoding="utf-8")
    assert "2 families" in _errors(root)


def test_view_without_forms(tmp_path):
    root = _copy(tmp_path)
    p = root / "questions.toml"
    s = p.read_text(encoding="utf-8")
    p.write_text(s[: s.index('[views."profil"]')], encoding="utf-8")
    assert "no forms" in _errors(root)


def test_form_equal_to_a_test_question():
    with pytest.raises(TopicError, match="benchmark test question"):
        load_questions(load_topic(MINI), test_questions={"was ist der rang von aastadt"})


@pytest.mark.parametrize(
    "row, message",
    [
        ("Xx\tIrgendwas\town", "not an object key"),
        ("farben=Lila\tLila\town", "no such value"),
        ("Be\taastadt\town", "already names"),
        ("Be\tWelche\town", "stop word"),
        ("Be\tBeststadt\tllm:qwen", "llm"),
        ("Be\teins zwei drei vier fuenf\town", "more than 4 words"),
    ],
)
def test_synonym_validation(tmp_path, row, message):
    root = _copy(tmp_path)
    with (root / "synonyms.tsv").open("a", encoding="utf-8") as f:
        f.write(row + "\n")
    assert message in _errors(root)


def test_language_required(tmp_path):
    root = _copy(tmp_path)
    _edit(root, "topic.toml", 'language = "de"\n', "")
    with pytest.raises(TopicError, match="language"):
        load_topic(root)
