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
    def __init__(self, model: ModelFile | str | Path, image: bytes | None):
        self.ref = Reference(model if isinstance(model, ModelFile) else read_model(model))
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

    def prompt_ids(self, question: str):
        max_q = self.ref.cfg.ctx_len - 2 - UT_ANSWER_RESERVE
        typed = [self.ab.encode(ch)[0] for ch in question if ch in self.ab][:max_q]
        m = self.lx.mark(question) if self.lx.ok else None
        markers = [MARKER0 + x.marker for x in m.mentions] if m and self.path == "A" else []
        return [BOS, *typed, *markers, SEP], m

    def answer(self, question: str, max_len: int | None = None) -> dict:
        cfg = self.ref.cfg
        ids, marked = self.prompt_ids(question)
        cap = min(200, cfg.ctx_len - 3) if max_len is None else max_len
        r = self.ref.generate_ids(ids, max_len=cap, record_logits=True)
        toks, lg = r["tokens"], r["logits"]
        out = {"prompt_tokens": ids, "tokens": toks, "margin": None, "path": self.path}
        if not toks or toks[0] != FN:
            text = "".join(self.ab.symbols[t - self.ab.n_special]
                           for t in toks if t >= self.ab.n_special)  # fmt: skip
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
