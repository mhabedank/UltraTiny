"""Lab trainer for all candidate cores (research R4; data-model.md LabRun).

Same optimiser, schedule, batch size and loss masking as `train.py`. Tasks:
- `qa`: question → answer pairs of the topic (path A data of spec 009), loss on the answer only;
- `lm`: running text, random windows of `lm_window` characters, loss on every character.
Weights: float training, then `qat_steps` with int8 fake quantization (every core, no trigger, so
the comparison is the same for all); or ternary fake quantization from the first step (R12).
"""

from __future__ import annotations

import json
import platform
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from ..alphabet import Alphabet
from ..config import Config
from ..datagen import read_train
from ..train import encode_pairs, git_commit, lr_at, make_batch, pick_device, seed_everything
from .cores import build_core
from .shapes import Shape

LM_WINDOW = 128


def lm_batch(tokens: np.ndarray, gen: np.random.Generator, batch: int, window: int, device):
    starts = gen.integers(0, len(tokens) - window - 1, size=batch)
    idx = np.stack([tokens[s : s + window + 1] for s in starts])
    t = torch.from_numpy(idx.astype(np.int64))
    return t[:, :-1].to(device), t[:, 1:].to(device)


def train_core(
    cfg: Config,
    shape: Shape,
    task: str,
    data: Path | np.ndarray,
    ab: Alphabet,
    out_dir: Path,
    seed: int,
    device_name: str = "auto",
    budget: float = 1.0,
    weights: str = "int8",
    steps: int | None = None,
    log=print,
) -> dict:
    """Train one core; writes core.pt (+ ckpt.pt for T0/T1 in train.py format) and run.json."""
    t0 = time.time()
    device = pick_device(device_name)
    if device.type == "cpu":
        torch.set_num_threads(cfg.train.num_threads)
    seed_everything(seed, device)
    model = build_core(shape, cfg.train.dropout).to(device)
    if model.n_params() != shape.params:
        raise RuntimeError(f"parameter count {model.n_params()} != shape {shape.params}")
    decay = [p for _, p in model.named_parameters() if p.dim() >= 2]
    no_decay = [p for _, p in model.named_parameters() if p.dim() < 2]
    opt = torch.optim.AdamW(
        [
            {"params": decay, "weight_decay": cfg.train.weight_decay},
            {"params": no_decay, "weight_decay": 0.0},
        ],
        lr=cfg.train.lr,
        betas=(0.9, 0.98),
    )
    gen = np.random.default_rng(seed)
    main_steps = int(round((steps if steps is not None else cfg.train.steps) * budget))
    qat = 0 if weights == "ternary" else int(round(cfg.train.qat_steps * budget))
    if steps is not None:
        qat = min(qat, max(1, steps // 5))
    examples = tokens = None
    if task == "qa":
        examples = encode_pairs(read_train(Path(data) / "train.txt"), ab)
        # a shorter context (T1) cannot see longer examples; the console refuses them anyway
        examples = [e for e in examples if len(e[0]) - 1 <= shape.ctx_len]
        n_train = len(examples)
    else:
        tokens = np.asarray(data, dtype=np.int64)
        n_train = len(tokens)
    total = main_steps + qat
    sched = cfg.__class__(
        **{
            **cfg.__dict__,
            "train": cfg.train.__class__(
                **{**cfg.train.__dict__, "steps": main_steps, "qat_steps": qat}
            ),
        }
    )
    losses: list[float] = []
    model.train()
    model.set_weights("ternary" if weights == "ternary" else "float")
    for step in range(total):
        if step == main_steps and qat:
            model.set_weights("int8")
            log("int8 fake quantization (QAT) from here")
        for g in opt.param_groups:
            g["lr"] = lr_at(step, sched)
        if task == "qa":
            idx = gen.integers(0, len(examples), size=cfg.train.batch_size)
            x, y = make_batch(examples, idx, device)
        else:
            x, y = lm_batch(
                tokens, gen, cfg.train.batch_size, min(LM_WINDOW, shape.ctx_len), device
            )
        logits = model(x)
        loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1))
        if not torch.isfinite(loss):
            raise FloatingPointError(f"loss is {float(loss)} at step {step}")
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.train.grad_clip)
        opt.step()
        losses.append(float(loss.detach()))
        if step % 200 == 0 or step == total - 1:
            log(f"{shape.core}-{shape.size} step {step:6d}  loss {np.mean(losses[-100:]):.4f}")
    model.set_weights("float")
    out_dir.mkdir(parents=True, exist_ok=True)
    state = {k: v.detach().cpu() for k, v in model.state_dict().items()}
    torch.save(
        {"shape": asdict(shape), "state_dict": state, "weights": weights}, out_dir / "core.pt"
    )
    if shape.core in ("T0", "T1"):  # product checkpoint format, for cli.cmd_export (UTNY)
        torch.save(
            {"model_config": shape.model_config().__dict__, "state_dict": state},
            out_dir / "ckpt.pt",
        )
    meta = {
        "config": cfg.to_dict(),
        "seed": seed,
        "core": shape.core,
        "size": shape.size,
        "shape": asdict(shape),
        "task": task,
        "weights": weights,
        "budget": budget,
        "data_sha256": _data_sha(data),
        "git_commit": git_commit(),
        "device": device.type,
        "torch": torch.__version__,
        "host": platform.platform(),
        "threads": torch.get_num_threads(),
        "steps": total,
        "qat_steps": qat,
        "final_loss": float(np.mean(losses[-100:])),
        "wall_time_s": round(time.time() - t0, 1),
        "n_params": model.n_params(),
        "train_examples": n_train,
        "date": time.strftime("%Y-%m-%d"),
    }
    (out_dir / "run.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    return meta


def _data_sha(data) -> str:
    if isinstance(data, Path) or isinstance(data, str):
        p = Path(data) / "dataset.sha256"
        return p.read_text().strip() if p.exists() else ""
    import hashlib

    return hashlib.sha256(np.asarray(data, dtype=np.int16).tobytes()).hexdigest()


def load_core(out_dir: Path):
    """(shape, numpy state dict, torch model in float mode) of a trained lab run."""
    ck = torch.load(Path(out_dir) / "core.pt", map_location="cpu", weights_only=True)
    shape = Shape(**ck["shape"])
    model = build_core(shape)
    model.load_state_dict(ck["state_dict"])
    model.set_weights("float")
    state = {k: v.float().numpy() for k, v in ck["state_dict"].items()}
    return shape, state, model.eval()
