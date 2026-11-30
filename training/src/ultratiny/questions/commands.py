"""`ut questions …` commands (specs/009-fragen-verstehen/contracts/cli.md)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from ..bench.suite import read_tsv
from ..knowledge.image import Image
from ..knowledge.topic import TopicError, load_topic
from .forms import load_questions
from .lexicon import AMBIGUOUS, Lexicon, sample_questions, write_cases

ROBUST_KINDS = ("typo", "inflect", "synonym", "umlaut", "lower", "nopunct", "fact", "reverse")


def _lexicon(image: str) -> Lexicon:
    lx = Lexicon(Image(Path(image).read_bytes()))
    if not lx.ok:
        raise SystemExit(f"{image}: no UTKI v2 image with a lexicon")
    return lx


def cmd_mark(a) -> int:
    lx = _lexicon(a.image)
    for q in a.question:
        m = lx.mark(q)
        print(f"Zeile: {m.text(lx.n_classes)}")
        for x in m.mentions:
            cands = ", ".join(
                lx.cand_key(c).decode() + f" ({['Schlüssel', 'Name', 'Wert'][c.kind]})"
                for c in x.cands
            )
            rank = ["genau", "gebeugt"][x.rank] if x.rank < 2 else f"Tippfehler {x.rank - 2}"
            print(f"  {x.marker}: {cands} [{rank}]")
    return 0


def lexcheck(lx: Lexicon, rows: list[dict]) -> dict:
    """SC-004: share of items whose expected key is found by the lexicon for the expected view."""
    per: dict[str, list[int]] = {}
    misses = []
    for r in rows:
        exp = r.get("expected", "").strip()
        if not exp:
            continue
        view, _, key = (s.strip() for s in exp.partition(":"))
        v = lx.img.view(view)
        if v is None:
            raise SystemExit(f"{r['id']}: unknown view {view!r}")
        m = lx.mark(r["question"])
        ok = False
        for x in m.mentions:
            k = lx.resolve(v, x.marker, m.mentions)
            if k is not AMBIGUOUS and k == key.encode():
                ok = True
                break
        if not ok and re.fullmatch(r"\d+(,\d+)?", key):  # numbers stay; the model copies them
            ok = key in m.text(lx.n_classes).split()
        per.setdefault(r["kind"], [0, 0])
        per[r["kind"]][0] += ok
        per[r["kind"]][1] += 1
        if not ok:
            misses.append((r["id"], r["question"], exp, m.text(lx.n_classes)))
    return {"per_kind": per, "misses": misses}


def cmd_lexcheck(a) -> int:
    lx = _lexicon(a.image)
    res = lexcheck(lx, read_tsv(Path(a.set)))
    tot = [0, 0]
    for kind, (ok, n) in sorted(res["per_kind"].items()):
        print(f"{kind:8s} {ok:4d} / {n:4d}  {100 * ok / n:5.1f} %")
        tot[0] += ok
        tot[1] += n
    ti = [sum(res["per_kind"].get(k, [0, 0])[i] for k in ("typo", "inflect")) for i in (0, 1)]
    if tot[1]:
        print(f"all      {tot[0]:4d} / {tot[1]:4d}  {100 * tot[0] / tot[1]:5.1f} %")
    if ti[1]:
        print(f"typo+inflect {ti[0]} / {ti[1]} = {100 * ti[0] / ti[1]:.1f} % (SC-004: ≥ 95 %)")
    for mid, q, exp, marked in res["misses"]:
        print(f"  miss {mid}: {q!r} want {exp} | {marked}")
    return 0


def cmd_lexcases(a) -> int:
    lx = _lexicon(a.image)
    try:
        topic = load_topic(a.topic)
        qd = load_questions(topic, test_questions=set())
    except TopicError as e:
        print("\n".join(e.errors), file=sys.stderr)
        return 1
    qs = sample_questions(qd, topic)
    for s in a.set or []:
        qs += [r["question"] for r in read_tsv(Path(s))]
    n = write_cases(lx, qs, a.out)
    print(f"questions: wrote {n} lexicon cases to {a.out}")
    return 0


def cmd_datagen(a) -> int:
    import json

    from ..config import load_config
    from .datagen import generate

    s = generate(load_config(a.config), Path(a.out), a.seed)
    print(json.dumps({k: v for k, v in s.items() if k != "per_view"}, indent=1, ensure_ascii=False))
    return 0


def cmd_cases(a) -> int:
    from .pipeline import write_cases

    qs: list[str] = []
    for s in a.set or []:
        qs += [r["question"] for r in read_tsv(Path(s))]
    qc = Path(a.qc).read_bytes() if getattr(a, "qc", None) else None
    n = write_cases(Path(a.model), Path(a.image).read_bytes(), qs, Path(a.out), qc)
    print(f"questions: wrote {n} question cases to {a.out}")
    return 0


def cmd_train_qc(a) -> int:
    import json

    from ..datagen import read_jsonl
    from .classifier import read_pairs, train_classifier

    data = Path(a.data)
    pairs = read_pairs(data / "train_b.tsv")
    val = [(r["prompt"], r["letter"]) for r in read_jsonl(data / "val.jsonl")]
    image = Path(a.image).read_bytes() if a.image else (data / "knowledge.utki").read_bytes()
    qc, rep = train_classifier(pairs, val, image, a.seed, a.buckets, a.dim)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(qc.to_bytes())
    print(json.dumps(rep, indent=1))
    print(f"questions: wrote {out} ({rep['size']} B of 58,982 B)")
    return 0


def add_parser(sub) -> None:
    p = sub.add_parser("questions", help="question understanding (specs/009)")
    qs = p.add_subparsers(dest="qcmd", required=True)
    m = qs.add_parser("mark", help="show how the lexicon marks a question")
    m.add_argument("--image", required=True)
    m.add_argument("question", nargs="+")
    m.set_defaults(func=cmd_mark)
    c = qs.add_parser("lexcheck", help="lexicon-only check of a robust/reverse set (SC-004)")
    c.add_argument("--image", required=True)
    c.add_argument("--set", required=True)
    c.set_defaults(func=cmd_lexcheck)
    lc = qs.add_parser("lexcases", help="golden lexicon cases for runtime/tests/test_lexicon.c")
    lc.add_argument("--topic", required=True)
    lc.add_argument("--image", required=True)
    lc.add_argument("--set", action="append", help="extra question sets (TSV with `question`)")
    lc.add_argument("--out", required=True)
    lc.set_defaults(func=cmd_lexcases)
    dg = qs.add_parser("datagen", help="training data from the topic's question forms")
    dg.add_argument("--config", required=True)
    dg.add_argument("--out", required=True)
    dg.add_argument("--seed", type=int, default=1234)
    dg.set_defaults(func=cmd_datagen)
    cs = qs.add_parser("cases", help="golden question cases for utiny-host --q-cases")
    cs.add_argument("--model", required=True)
    cs.add_argument("--image", required=True)
    cs.add_argument("--set", action="append", help="question sets (TSV with `question`)")
    cs.add_argument("--out", required=True)
    cs.add_argument("--qc", help="design-B classifier (UTQC)")
    cs.set_defaults(func=cmd_cases)
    tq = qs.add_parser("train-qc", help="train and export the design-B classifier (UTQC)")
    tq.add_argument("--data", required=True, help="datagen output (train_b.tsv, val.jsonl)")
    tq.add_argument("--image", help="knowledge image (default: DATA/knowledge.utki)")
    tq.add_argument("--seed", type=int, default=1234)
    tq.add_argument("--buckets", type=int, default=512)
    tq.add_argument("--dim", type=int, default=24)
    tq.add_argument("--out", required=True)
    tq.set_defaults(func=cmd_train_qc)
