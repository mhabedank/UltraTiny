"""Lexicon rules one by one (specs/009 contracts/lexicon.md, FR-003–FR-007, tasks T010/T021)."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from ultratiny.knowledge.compile import build
from ultratiny.knowledge.image import Image
from ultratiny.knowledge.topic import load_topic
from ultratiny.questions.lexicon import AMBIGUOUS, K_NAME, K_VALUE, KIND_KEY, Lexicon, osa

MINI = Path(__file__).parent / "fixtures" / "topics" / "mini"


@pytest.fixture(scope="module")
def lx(tmp_path_factory) -> Lexicon:
    # mini plus a land whose key is a stop word ("Am") and one with a long name
    root = tmp_path_factory.mktemp("t") / "mini"
    shutil.copytree(MINI, root)
    with (root / "objects.tsv").open("a", encoding="utf-8") as f:
        f.write("Am\tAmland\tland\town\nKk\tKonstantinopel\tland\town\n")
    img = Image(build(load_topic(root))[0])
    assert img.ok and img.version == 2
    return Lexicon(img)


def mark(lx, q):
    m = lx.mark(q)
    return m.text(lx.n_classes), m.mentions


def test_exact_name_and_key(lx):
    assert mark(lx, "Was ist der Rang von Aastadt?")[0] == "was ist der rang von <n0>"
    text, ms = mark(lx, "Kürzel von Be?")
    assert text == "kuerzel von <k0>" and ms[0].cands[0].kind == KIND_KEY


def test_keys_are_exact_and_case_sensitive(lx):
    assert mark(lx, "Kürzel von be?")[0] == "kuerzel von be"  # 2 letters: never fuzzy
    assert mark(lx, "Kürzel von BE?")[0] == "kuerzel von be"


def test_weak_key_not_at_position_0(lx):
    assert mark(lx, "Am Ende von Aastadt")[0] == "am ende von <n0>"
    assert mark(lx, "Wo liegt Am?")[0] == "wo liegt <k1>"


def test_inflection(lx):
    text, ms = mark(lx, "Rang des Aastadts")
    assert text == "rang des <n0>" and ms[0].rank == 1
    assert mark(lx, "Rang der Staedter")[0] == "rang der staedter"  # exception maps to "stadt"
    text, ms = mark(lx, "Wer hat die Farbe Blaue?")
    assert text == "wer hat die farbe <v>" and ms[0].cands[0].kind == K_VALUE


@pytest.mark.parametrize(
    "q, edits",
    [
        ("Rang von Aastadtt", 1),  # 7 letters + 1 insert: ≤ 1 edit allowed (4–7) → measured on 8
        ("Rang von Bestdat", 1),  # swap of neighbours
        ("Kontinent von Konstantniopel", 1),
        ("Kontinent von Konstantnopl", 2),  # ≥ 8 letters: 2 edits
    ],
)
def test_typos(lx, q, edits):
    _, ms = mark(lx, q)
    assert ms and ms[0].rank == 2 + edits


def test_typo_limits(lx):
    assert not mark(lx, "Rang von Bestaxx")[1]  # 7 letters, 2 edits: too many
    assert mark(lx, "Rang von Bestadxx")[1][0].rank == 4  # 8 letters: 2 edits allowed
    assert not mark(lx, "Rang von Aas")[1]  # < 4 letters: never by distance
    assert osa(b"abcd", b"abdc", 1) == 1 and osa(b"abcd", b"xyzw", 2) == 3


def test_stop_words_never_fuzzy(lx):
    assert mark(lx, "Welcher Rang")[1] == []  # "welcher" is a stop word, not a typo of anything


def test_umlauts_and_case(lx):
    a = mark(lx, "Gruß in Südland?")[0]
    b = mark(lx, "gruss in suedland")[0]
    assert a == b == "gruss in <n1>"


def test_number_words(lx):
    assert mark(lx, "Wer hat Platz drei?")[0] == "wer hat platz 3"


def test_longest_match_multiword(lx):
    text, ms = mark(lx, "Rang von Langstadt Nummer 05")
    assert text == "rang von <n0>" and ms[0].len == 3


def test_synonyms(lx):
    _, ms = mark(lx, "Rang von Alte Hauptstadt")
    assert lx.cand_key(ms[0].cands[0]) == b"Aa"
    _, ms = mark(lx, "Wer hat Himmelblau?")
    assert lx.cand_key(ms[0].cands[0]) == b"Blau"


def test_at_most_four_mentions(lx):
    _, ms = mark(lx, "Aastadt Bestadt Cestadt Desstadt Zettstadt")
    assert len(ms) == 4


def test_resolution(lx):
    img = lx.img
    _, ms = mark(lx, "Rang von Aastadt")
    assert lx.resolve(img.view("rang"), ms[0].marker, ms) == b"Aa"
    assert lx.resolve(img.view("rang"), ms[0].marker + 1, ms) is None  # no such marker
    # a land (class 1) for a stadt view: no fit → first candidate (the image answers n/a)
    _, ms = mark(lx, "Rang von Nordland")
    assert lx.resolve(img.view("rang"), ms[0].marker, ms) == b"NL"
    # reverse view over a ref relation: the land object is the key
    assert lx.resolve(img.view("land<"), ms[0].marker, ms) == b"NL"
    # value marker for a reverse view
    _, ms = mark(lx, "Wer hat Blau?")
    assert lx.resolve(img.view("farben<"), ms[0].marker, ms) == b"Blau"


def test_ambiguous(lx):
    from ultratiny.questions.lexicon import Cand, Mention

    m = Mention(0, 1, 0, 0, [Cand(K_NAME, 0, 0, 0xFF), Cand(K_NAME, 0, 1, 0xFF)])
    assert lx.resolve(lx.img.view("rang"), 0, [m]) is AMBIGUOUS
