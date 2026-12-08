"""Running-text corpus for the `lm` task and the hybrid pre-experiment (research R7).

Lines "Frage Antwort" from the topic's existing generated training data (datagen of the lab config's
[data] section, seed 1) plus reviewed explanations, deduplicated, in a fixed hash order, capped at
`max_chars`. No new data source; licences as recorded in DATA_LICENSES.md. Lines that share a
40-character span with the S1 test text are dropped (same rule as
test_s1_texts_not_in_training_data). The last 5 % of the tokens are held out from LM training and
from the n-gram table: the mixer is trained there.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from ..alphabet import Alphabet
from ..datagen import generate, read_train

TRAINING = Path(__file__).resolve().parents[3]
SPAN = 40
MAX_CHARS = 1_000_000
HOLDOUT = 0.05


def _spans(text: str) -> set[str]:
    t = " ".join(text.split())
    return {t[i : i + SPAN] for i in range(0, max(0, len(t) - SPAN + 1))}


def corpus_lines(lc, work: Path) -> list[str]:
    data = work / "corpus-data"
    if not (data / "train.txt").exists():
        generate(lc.cfg, data, 1)
    lines = {f"{q} {a}" for q, a in read_train(data / "train.txt")}
    for path in lc.cfg.data.explanations:
        p = Path(path) if Path(path).is_absolute() else TRAINING / path
        with p.open(encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                if row.get("reviewed", "yes") != "yes":
                    continue
                for q in (row.get("questions") or "").split("|"):
                    if q.strip():
                        lines.add(f"{q.strip()} {row['answer'].strip()}")
    return sorted(lines, key=lambda s: hashlib.sha256(s.encode()).hexdigest())


def build_corpus(lc, out_root: Path, max_chars: int = MAX_CHARS):
    """(alphabet, tokens, info); cached under <out_root>/<topic>/corpus.txt."""
    from ..bench.suite import load_suite

    work = Path(out_root) / lc.topic
    work.mkdir(parents=True, exist_ok=True)
    ab = Alphabet()
    cache = work / "corpus.txt"
    meta = work / "corpus.json"
    if cache.exists() and meta.exists():
        text = cache.read_text(encoding="utf-8")
        info = json.loads(meta.read_text(encoding="utf-8"))
    else:
        suite = load_suite(lc.suite)
        banned = set().union(*(_spans(t) for t in suite.s1.values()))
        kept, dropped, n = [], 0, 0
        for line in corpus_lines(lc, work):
            line = "".join(ch for ch in line if ch in ab)
            if banned & _spans(line):
                dropped += 1
                continue
            if n + len(line) + 1 > max_chars:
                break
            kept.append(line)
            n += len(line) + 1
        text = " ".join(kept)
        cache.write_text(text, encoding="utf-8")
        info = {
            "chars": len(text),
            "lines": len(kept),
            "dropped_s1_overlap": dropped,
            "sha256": hashlib.sha256(text.encode()).hexdigest(),
            "holdout": HOLDOUT,
        }
        meta.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    tokens = np.array(ab.encode(text), dtype=np.int16)
    cut = int(len(tokens) * (1 - HOLDOUT))
    info = {**info, "train_tokens": cut, "holdout_tokens": len(tokens) - cut}
    return ab, tokens[:cut], info


def holdout_tokens(lc, out_root: Path) -> np.ndarray:
    ab = Alphabet()
    text = (Path(out_root) / lc.topic / "corpus.txt").read_text(encoding="utf-8")
    tokens = np.array(ab.encode(text), dtype=np.int16)
    return tokens[int(len(tokens) * (1 - HOLDOUT)) :]
