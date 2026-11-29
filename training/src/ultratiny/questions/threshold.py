"""Confidence threshold on the validation split (specs/009 research R7, task T031): the smallest
margin at which the wrong-fact rate among accepted fact answers is at most 1 %."""

from __future__ import annotations

import numpy as np

WRONG_MAX = 0.01


def choose(results: list[dict], wrong_max: float = WRONG_MAX) -> dict:
    """results: {"margin": float | None, "ok": bool, "decision": str} per validation question.
    Returns {"threshold", "accepted", "wrong_rate", "turned_unknown"}."""
    fact = [r for r in results if r.get("margin") is not None]
    if not fact:
        return {"threshold": 0.0, "accepted": 0, "wrong_rate": 0.0, "turned_unknown": 0.0}
    cands = sorted({0.0, *(float(r["margin"]) for r in fact)})
    for t in cands:
        acc = [r for r in fact if np.float32(r["margin"]) >= np.float32(t)]
        wrong = sum(not r["ok"] for r in acc)
        rate = wrong / len(acc) if acc else 0.0
        if rate <= wrong_max:
            return {
                "threshold": float(np.float32(t)),
                "accepted": len(acc),
                "wrong_rate": round(rate, 4),
                "turned_unknown": round(1 - len(acc) / len(fact), 4),
            }
    return {"threshold": cands[-1], "accepted": 0, "wrong_rate": 0.0, "turned_unknown": 1.0}
