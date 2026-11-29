"""Fixed character alphabet (data-model.md Alphabet, research.md R2).

Token IDs 0-4 are reserved special tokens; the remaining IDs map to Unicode code points.
The alphabet is stored inside every model file, so device and reference always agree.

Hybrid models (UTNY v2, specs/006-hybrid-chemielehrer/contracts/function-output.md) add a sixth
special token `<fn>` (id 5): the model emits `<fn>` + type letter + object key for factual
questions. In training text files `<fn>` is written as the control character `\x01` (FN_CHAR).
"""

from __future__ import annotations

PAD, BOS, SEP, EOS, UNK, FN = 0, 1, 2, 3, 4, 5
SPECIAL_NAMES = ["<pad>", "<bos>", "<sep>", "<eos>", "<unk>", "<fn>"]
N_SPECIAL = 5  # specials of a v1 alphabet (without <fn>)
FN_CHAR = "\x01"  # <fn> in training text files
MARKER0 = 6  # UTNY v3 (specs/009): slot markers <n0> <k0> <n1> <k1> … <v> follow <fn>
MARKER_CHAR0 = 0x0E  # marker j in training files and marked lines: chr(0x0E + j), ≤ 0x1E
MAX_MARKERS = 17
SPECIAL_CODE_BASE = 0xFFFF0000  # how specials are encoded in the model file
MAX_VOCAB = 112

_LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
_DIGITS = "0123456789"
_UMLAUTS = "äöüÄÖÜß"
_PUNCT = ".,;:!?-'\"()/%+=&°"

DEFAULT_SYMBOLS = " " + _LETTERS + _DIGITS + _UMLAUTS + _PUNCT


class Alphabet:
    def __init__(self, symbols: str = DEFAULT_SYMBOLS, fn: bool = False, markers: int = 0):
        if len(set(symbols)) != len(symbols):
            raise ValueError("alphabet symbols must be unique")
        if markers and (not fn or markers % 2 != 1 or not 3 <= markers <= MAX_MARKERS):
            raise ValueError("markers need <fn> and an odd count 3..17 (2 x classes + 1)")
        self.fn = fn
        self.markers = markers
        self.n_special = N_SPECIAL + (1 if fn else 0) + markers
        if self.n_special + len(symbols) > MAX_VOCAB:
            raise ValueError(f"vocab too large: {self.n_special + len(symbols)} > {MAX_VOCAB}")
        self.symbols = symbols
        self._to_id = {ch: self.n_special + i for i, ch in enumerate(symbols)}

    @classmethod
    def for_vocab(cls, vocab_size: int) -> Alphabet:
        """Default alphabet matching a model's vocab size (with or without <fn>, or with slot
        markers, specs/009)."""
        for fn in (False, True):
            ab = cls(fn=fn)
            if ab.vocab_size == vocab_size:
                return ab
        for m in range(3, MAX_MARKERS + 1, 2):
            ab = cls(fn=True, markers=m)
            if ab.vocab_size == vocab_size:
                return ab
        raise ValueError(f"no default alphabet with vocab size {vocab_size}")

    @property
    def vocab_size(self) -> int:
        return self.n_special + len(self.symbols)

    def __contains__(self, ch: str) -> bool:
        return ch in self._to_id

    def invalid_chars(self, text: str) -> set[str]:
        return {ch for ch in text if ch not in self._to_id}

    def encode(self, text: str) -> list[int]:
        fn = FN if self.fn else UNK
        out = []
        for ch in text:
            j = ord(ch) - MARKER_CHAR0
            if ch == FN_CHAR:
                out.append(fn)
            elif 0 <= j < self.markers:
                out.append(MARKER0 + j)
            else:
                out.append(self._to_id.get(ch, UNK))
        return out

    def decode(self, ids) -> str:
        out = []
        for i in ids:
            i = int(i)
            if i >= self.n_special:
                out.append(self.symbols[i - self.n_special])
            elif self.fn and i == FN:
                out.append(FN_CHAR)
            elif MARKER0 <= i < MARKER0 + self.markers:
                out.append(chr(MARKER_CHAR0 + i - MARKER0))
        return "".join(out)

    def prompt_ids(self, question: str) -> list[int]:
        """Token sequence fed before generation: <bos> question <sep>."""
        return [BOS, *self.encode(question), SEP]

    def code_points(self) -> list[int]:
        """Alphabet table as stored in the model file (index = token ID)."""
        specials = [SPECIAL_CODE_BASE + k for k in range(self.n_special)]
        return specials + [ord(c) for c in self.symbols]

    @classmethod
    def from_code_points(cls, cps: list[int]) -> Alphabet:
        n = 0
        while n < len(cps) and n < MARKER0 + MAX_MARKERS and cps[n] == SPECIAL_CODE_BASE + n:
            n += 1
        markers = n - MARKER0 if n > MARKER0 else 0
        if n not in (N_SPECIAL, N_SPECIAL + 1) and not (markers >= 3 and markers % 2 == 1):
            raise ValueError("invalid special token table")
        return cls("".join(chr(c) for c in cps[n:]), fn=(n > N_SPECIAL), markers=markers)

    def is_marker(self, i: int) -> bool:
        return MARKER0 <= int(i) < MARKER0 + self.markers
