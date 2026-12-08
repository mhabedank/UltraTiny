"""Reference-like adapter for the console reference (research R6).

`questions.answer.Answerer` talks to `Reference` through `generate_ids`, `feed`, `reset`,
`cfg.ctx_len`, `m.alphabet` and `m.meta`. `StepRef` offers the same over any lab stepper, so a
lab core answers questions exactly like the console would, with the same stop rules.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ..alphabet import EOS, Alphabet
from ..reference import fn_done, sample


@dataclass
class _Cfg:
    ctx_len: int


@dataclass
class _Model:
    alphabet: Alphabet
    meta: dict = field(default_factory=dict)
    n_params: int = 0


class StepRef:
    def __init__(self, stepper, alphabet: Alphabet, ctx_len: int, meta: dict | None = None,
                 n_params: int = 0):  # fmt: skip
        self.stepper = stepper
        self.cfg = _Cfg(ctx_len)
        self.m = _Model(alphabet, dict(meta or {}), n_params)
        self.pos = 0

    def reset(self) -> None:
        self.stepper.reset()
        self.pos = 0

    def feed(self, token: int) -> np.ndarray:
        if self.pos >= self.cfg.ctx_len:
            raise RuntimeError("context full")
        self.pos += 1
        return self.stepper.feed(token)

    def generate_ids(self, prompt_ids, max_len=200, temperature=None, seed=1,
                     record_logits=False, mask=None) -> dict:  # fmt: skip
        """Same loop and stop rules as reference.Reference.generate_ids."""
        self.reset()
        ab = self.m.alphabet
        if len(prompt_ids) >= self.cfg.ctx_len:
            raise ValueError("prompt too long")
        for tok in prompt_ids:
            logits = self.feed(tok)
        out, all_logits, state = [], [], seed
        while True:
            if record_logits:
                all_logits.append(logits.copy())
            if mask is not None:
                logits = logits.copy()
                logits[mask] = -np.inf
            if temperature is None:
                tok = int(np.argmax(logits))
            else:
                tok, state = sample(logits, temperature, state)
            out.append(tok)
            if tok == EOS or len(out) >= max_len or self.pos >= self.cfg.ctx_len:
                break
            if ab.fn and fn_done(out):
                break
            logits = self.feed(tok)
        return {"prompt_tokens": prompt_ids, "tokens": out,
                "text": ab.decode([t for t in out if t != EOS]), "logits": all_logits}  # fmt: skip
