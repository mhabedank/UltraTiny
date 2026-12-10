"""Python reference of the console's question paths (specs/009 contracts/model-io.md §3):
the bytes the board prints for a typed question, the decision and the margin (path A; path B
with a classifier is added by task T038)."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from ..alphabet import BOS, EOS, FN, MARKER0, SEP
from ..export import ModelFile, read_model
from ..knowledge.image import MISSING, Image
from ..reference import Reference
from .lexicon import AMBIGUOUS, Lexicon

UT_ANSWER_RESERVE = 32
KEY_MAX = 12


def margin(logits: np.ndarray) -> np.float32:
    """top1 − top2 in float32 (console.c lg_margin)."""
    s = np.sort(np.asarray(logits, dtype=np.float32))
    return np.float32(s[-1] - s[-2])


class Answerer:
    def __init__(self, model: ModelFile | str | Path | None, image: bytes | None,
                 qc: bytes | None = None, ref=None):  # fmt: skip
        # `ref`: a prebuilt Reference-like object (specs/011 lab cores, lab/stepref.py)
        self.ref = ref or Reference(model if isinstance(model, ModelFile) else read_model(model))
        self.ab = self.ref.m.alphabet
        self.img = Image(image)
        self.lx = Lexicon(self.img)
        meta = self.ref.m.meta
        self.threshold = np.float32(float(meta.get("margin", "0") or 0))
        self.path = "missing"
        if (
            self.ab.markers
            and self.lx.ok
            and meta.get("codes") == f"{self.img.codes_crc:08x}"
            and meta.get("topic", self.img.topic) == self.img.topic
            and self.ab.markers == 2 * self.img.n_classes + 1
        ):
            self.path = "A"
        from .classifier import Classifier

        self.qc = Classifier.from_bytes(qc) if qc else None
        if (
            self.path == "A"
            and self.qc is not None
            and self.qc.topic == self.img.topic
            and self.qc.codes_crc == self.img.codes_crc
        ):
            self.path = "B"

    def prompt_ids(self, question: str):
        max_q = self.ref.cfg.ctx_len - 2 - UT_ANSWER_RESERVE
        typed = [self.ab.encode(ch)[0] for ch in question if ch in self.ab][:max_q]
        m = self.lx.mark(question) if self.lx.ok else None
        markers = [MARKER0 + x.marker for x in m.mentions] if m and self.path in "AB" else []
        return [BOS, *typed, *markers, SEP], m

    def answer_b(self, question: str, ids: list[int], marked, cap: int) -> dict | None:
        """Design B (model-io.md §3): a view answer from the image, or None for a text answer."""
        letter_i, mg = self.qc.classify(marked.encoded())
        letter = self.qc.letters[letter_i]
        out = {"prompt_tokens": ids, "tokens": [], "margin": mg, "path": "B"}
        if not letter:
            return None
        view = self.img.view_by_letter(letter)
        if mg < self.qc.threshold or view is None:
            dec = "unsure" if mg < self.qc.threshold else "unknown"
            return {**out, "printed": self.img.t_unknown, "decision": dec}
        key, found = b"", False
        for x in marked.mentions:
            fits = [c for c in x.cands if self.lx._fits(view, c)]
            if len(fits) > 1:
                found = True
                break
            if fits:
                key, found = self.lx.resolve(view, x.marker, marked.mentions), True
                break
        if not found and view.kind == 1:
            import re

            for w in marked.encoded().split(b" "):
                if re.fullmatch(rb"\d+(,\d+)?", w):
                    key = w
                    break
        return {**out, "printed": self.img.legacy_answer(letter, key), "decision": "fact"}

    def answer(self, question: str, max_len: int | None = None) -> dict:
        cfg = self.ref.cfg
        ids, marked = self.prompt_ids(question)
        cap = min(200, cfg.ctx_len - 3) if max_len is None else max_len
        mask = None
        if self.path == "B":
            b = self.answer_b(question, ids, marked, cap)
            if b is not None:
                return b
            mask = FN
        r = self.ref.generate_ids(ids, max_len=cap, record_logits=True, mask=mask)
        toks, lg = r["tokens"], r["logits"]
        out = {"prompt_tokens": ids, "tokens": toks, "margin": None, "path": self.path}
        if not toks or toks[0] != FN:
            text = "".join(self.ab.symbols[t - self.ab.n_special]
                           for t in toks if t >= self.ab.n_special)  # fmt: skip
            if self.path == "B":
                out["margin"] = self.qc.classify(marked.encoded())[1]
            return {**out, "printed": text.encode(), "decision": "text"}
        if self.path != "A":
            return {**out, "printed": MISSING, "decision": "missing"}
        mg = margin(lg[0])
        if len(toks) > 1 and toks[1] not in (EOS, FN):  # the console scores the code step only
            mg = min(mg, margin(lg[1]))
        out["margin"] = mg
        if mg < self.threshold:
            return {**out, "printed": self.img.t_unknown, "decision": "unsure"}
        letter = None
        if len(toks) > 1 and toks[1] >= self.ab.n_special:
            ch = self.ab.symbols[toks[1] - self.ab.n_special]
            letter = ch if ch.isascii() and ch.isalpha() else None
        if letter is None or self.img.view_by_letter(letter) is None:
            return {**out, "printed": self.img.t_unknown, "decision": "unknown"}
        view = self.img.view_by_letter(letter)
        key, decision = bytearray(), "fact"
        if len(toks) > 2 and self.ab.is_marker(toks[2]):
            k = self.lx.resolve(view, toks[2] - MARKER0, marked.mentions if marked else [])
            if k is AMBIGUOUS:
                decision = "ambiguous"
            elif k is not None:
                key += k
        else:
            for t in toks[2:]:
                if t in (EOS, FN) or len(key) >= 4 * KEY_MAX:
                    break
                if t >= self.ab.n_special:
                    key += self.ab.symbols[t - self.ab.n_special].encode()
        return {**out, "printed": self.img.legacy_answer(letter, bytes(key)), "decision": decision}
