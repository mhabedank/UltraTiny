"""Question lexicon: build the UTKI v2 sections and the Python reference of runtime/src/lexicon.c
(specs/009-fragen-verstehen/contracts/lexicon.md, research R1, R2, R4–R6).

Everything works on bytes so that C and Python give identical results (constitution III).
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field

from ..knowledge.image import K_REVERSE, NONE16, Image, ViewEntry
from .forms import QuestionData, norm_bytes

K_NAME, K_VALUE = 1, 2  # entry kinds (contracts/lexicon.md §5)
KIND_KEY = 0  # mentions found through the image key index (not an entry kind)
MAX_WINDOW = 4
MAX_MENTIONS = 4  # UT_LEX_MENTIONS
MAX_CANDS = 4
ENTRY = "<HBBHBB"
STRIP_TRAIL = b"?.!,;:\"'"
STRIP_LEAD = b"\"'"
AMBIGUOUS = object()


# ---------------------------------------------------------------- build (compiler side)


@dataclass(frozen=True)
class Entry:
    """data-model.md Lexicon entry (form, kind, target, class, synonym)."""

    form: bytes
    kind: int
    cls: int
    target: int
    rel: int
    words: int
    synonym: bool


def _numeric(b: bytes) -> bool:
    return bool(b) and all(48 <= c <= 57 or c in b", " for c in b)


def build_entries(topic, qd: QuestionData, lay, rel_vids: dict[str, dict[str, int]]) -> list[Entry]:
    """Object names, object synonyms, values of relations with a reverse view (non-numeric,
    non-ref), value synonyms; sorted by form (memcmp), then kind, relation, target."""
    fold = qd.lang.fold_bytes
    stop = {s.encode() for s in qd.lang.stopwords}
    rel_index = {r: i for i, r in enumerate(topic.relations)}
    reverse_rels = {v.relation for v in topic.views.values() if v.kind == "reverse"}
    out: set[Entry] = set()

    def add(text: str, kind: int, cls: int, target: int, rel: int, syn: bool) -> None:
        form = norm_bytes(text.encode(), fold)
        words = form.count(b" ") + 1
        if not form or words > MAX_WINDOW or form in stop or _numeric(form) or len(form) > 255:
            return
        out.add(Entry(form, kind, cls, target, rel, words, syn))

    for o in topic.objects:
        add(o.name, K_NAME, lay.class_index[o.cls], lay.number[o.key], 0xFF, False)
    for rname in topic.relations:
        rel = topic.relations[rname]
        if rname not in reverse_rels or rel.type in ("int", "dec", "ref"):
            continue
        for value, vid in rel_vids[rname].items():
            add(value, K_VALUE, 0, vid, rel_index[rname], False)
    objs = {o.key: o for o in topic.objects}
    for s in qd.synonyms:
        if s.key is not None:
            o = objs[s.key]
            add(s.synonym, K_NAME, lay.class_index[o.cls], lay.number[o.key], 0xFF, True)
        elif s.relation in rel_vids and s.value in rel_vids[s.relation]:
            add(s.synonym, K_VALUE, 0, rel_vids[s.relation][s.value], rel_index[s.relation], True)
    return sorted(out, key=lambda e: (e.form, e.kind, e.rel, e.target, e.synonym))


def pack_entries(entries: list[Entry], strings) -> bytes:
    b = bytearray()
    for e in entries:
        kc = e.kind | (e.cls << 2) | (0x20 if e.synonym else 0)
        b += struct.pack(ENTRY, strings.add(e.form), len(e.form), kc, e.target, e.rel, e.words)
    return bytes(b)


def pack_lang(qd: QuestionData, strings) -> bytes:
    """Language section (contracts/lexicon.md §5): fold pairs, suffixes, stop words, numbers,
    topic inflections; strings in the image's string area; padded to 4 bytes."""
    lang = qd.lang
    b = bytearray()
    b.append(len(lang.fold))
    for a, r in lang.fold_bytes:
        b += struct.pack("<HH", strings.add(a), strings.add(r))
    b.append(len(lang.suffixes))
    for s in lang.suffixes:
        b += struct.pack("<H", strings.add(s.encode()))
    stop = sorted(s.encode() for s in lang.stopwords)
    b += struct.pack("<H", len(stop))
    for s in stop:
        b += struct.pack("<H", strings.add(s))
    nums = sorted((k.encode(), v) for k, v in lang.numbers.items())
    b.append(len(nums))
    for k, v in nums:
        b += struct.pack("<HH", strings.add(k), v)
    infl = sorted((t.encode(), e.encode()) for t, e in qd.inflections.items())
    b.append(len(infl))
    for t, e in infl:
        b += struct.pack("<HH", strings.add(t), strings.add(e))
    while len(b) % 4:
        b.append(0)
    return bytes(b)


# ---------------------------------------------------------------- reference (board side)


@dataclass
class Cand:
    kind: int  # KIND_KEY, K_NAME, K_VALUE
    cls: int
    target: int  # object number, or value id
    rel: int  # relation index for values, 0xFF otherwise


@dataclass
class Mention:
    """data-model.md Mention (start, len, marker, rank, candidates); start/len in words."""

    start: int
    len: int
    marker: int  # relative marker index: 2c name, 2c+1 key, 2·n_classes value
    rank: int  # 0 exact, 1 inflected, 2 + edits typo
    cands: list[Cand] = field(default_factory=list)


@dataclass
class Marked:
    tokens: list  # bytes (a word) or int (relative marker index)
    mentions: list[Mention]

    def text(self, n_classes: int) -> str:
        return " ".join(
            t.decode("utf-8", "replace") if isinstance(t, bytes) else marker_name(t, n_classes)
            for t in self.tokens
        )


def marker_name(m: int, n_classes: int) -> str:
    if m == 2 * n_classes:
        return "<v>"
    return f"<{'k' if m % 2 else 'n'}{m // 2}>"


def osa(a: bytes, b: bytes, limit: int) -> int:
    """Optimal string alignment distance, banded: returns limit + 1 when larger than limit."""
    la, lb = len(a), len(b)
    if abs(la - lb) > limit:
        return limit + 1
    big = limit + 1
    prev2 = None
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [big] * (lb + 1)
        cur[0] = i
        lo, hi = max(1, i - limit), min(lb, i + limit)
        for j in range(lo, hi + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            v = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                v = min(v, prev2[j - 2] + 1)
            cur[j] = min(v, big)
        prev2, prev = prev, cur
    return min(prev[lb], big)


def typo_limit(n: int) -> int:
    """FR-005: ≤ 1 edit for words of 4–7 bytes, ≤ 2 for ≥ 8, none below 4."""
    return 0 if n < 4 else (1 if n <= 7 else 2)


class Lexicon:
    """Reads the lexicon and language sections of a UTKI v2 image."""

    def __init__(self, img: Image):
        self.img = img
        self.ok = bool(img.ok and getattr(img, "version", 1) == 2 and img.off_lexicon != NONE16)
        self.entries: list[tuple[bytes, int, int, int, int, int]] = []
        if not self.ok:
            return
        d = img.data
        for i in range(img.n_lexicon):
            fo, ln, kc, tgt, rel, words = struct.unpack_from(ENTRY, d, img.off_lexicon + 8 * i)
            self.entries.append((img.str(fo), kc & 3, (kc >> 2) & 7, tgt, rel, words))
        self.forms = [e[0] for e in self.entries]
        o = img.off_lang

        def u8() -> int:
            nonlocal o
            o += 1
            return d[o - 1]

        def u16() -> int:
            nonlocal o
            o += 2
            return struct.unpack_from("<H", d, o - 2)[0]

        self.fold = [(img.str(u16()), img.str(u16())) for _ in range(u8())]
        self.suffixes = [img.str(u16()) for _ in range(u8())]
        self.stop = {img.str(u16()) for _ in range(u16())}
        self.numbers = {}
        for _ in range(u8()):
            w = img.str(u16())
            self.numbers[w] = u16()
        self.infl = {}
        for _ in range(u8()):
            t = img.str(u16())
            self.infl[t] = img.str(u16())
        self.n_classes = img.n_classes

    # ---- lookups on the sorted entries

    def _lower(self, form: bytes) -> int:
        lo, hi = 0, len(self.forms)
        while lo < hi:
            mid = (lo + hi) // 2
            if self.forms[mid] < form:
                lo = mid + 1
            else:
                hi = mid
        return lo

    def _exact(self, form: bytes) -> list[int]:
        i, out = self._lower(form), []
        while i < len(self.forms) and self.forms[i] == form:
            out.append(i)
            i += 1
        return out

    def _window(self, words: list[bytes]) -> tuple[int, list[int]]:
        """(rank, entry indices) for a window: exact, else inflected on the last word."""
        prefix = b" ".join(words[:-1]) + (b" " if len(words) > 1 else b"")
        a = words[-1]
        hits = self._exact(prefix + a)
        if hits:
            return 0, hits
        found: list[int] = []
        for s in self.suffixes:
            if a.endswith(s) and len(a) - len(s) >= 3:
                found += self._exact(prefix + a[: -len(s)])
        if a in self.infl:
            found += self._exact(prefix + self.infl[a])
        if len(a) >= 3:
            base = prefix + a
            i = self._lower(base)
            while i < len(self.forms) and self.forms[i].startswith(base):
                if self.forms[i][len(base) :] in self.suffixes:
                    found.append(i)
                i += 1
        return 1, sorted(set(found))

    def _typo(self, w: bytes) -> tuple[int, list[int]]:
        k = typo_limit(len(w))
        if not k:
            return 0, []
        ws = None
        for s in self.suffixes:  # longest first
            if w.endswith(s) and len(w) - len(s) >= 3:
                ws = w[: -len(s)]
                break
        best, hits = k + 1, []
        for i, (form, _kind, _cls, _t, _r, words) in enumerate(self.entries):
            if words != 1:
                continue
            d = osa(w, form, k)
            if ws is not None:
                d = min(d, osa(ws, form, k))
            if d < best:
                best, hits = d, [i]
            elif d == best and d <= k:
                hits.append(i)
        return (2 + best, hits) if best <= k else (0, [])

    # ---- marking

    def words(self, line: str) -> tuple[list[tuple[bytes, int]], list[bytes]]:
        """Normalised words with their raw-token index, and the stripped raw tokens."""
        raw = []
        for t in line.encode("utf-8").split():
            t = t.rstrip(STRIP_TRAIL).lstrip(STRIP_LEAD)
            raw.append(t)
        words = []
        for ti, t in enumerate(raw):
            for w in norm_bytes(t, self.fold).split(b" "):
                if w:
                    if w in self.numbers:
                        w = str(self.numbers[w]).encode()
                    words.append((w, ti))
        return words, raw

    def mark(self, line: str) -> Marked:
        words, raw = self.words(line)
        tokens: list = []
        mentions: list[Mention] = []
        i = 0
        n = len(words)
        while i < n:
            w, ti = words[i]
            if len(mentions) >= MAX_MENTIONS:
                tokens.append(w)
                i += 1
                continue
            # candidates: (span bytes, rank, kind order, span words, cands)
            cands: list[tuple[int, int, int, int, list[Cand]]] = []
            first_sub = i == 0 or words[i - 1][1] != ti
            if first_sub and raw[ti] and not raw[ti].isdigit():
                obj = self.img.find_object(raw[ti])
                weak = norm_bytes(raw[ti], self.fold) in self.stop
                if obj is not None and not (weak and ti == 0):
                    span = 1
                    while i + span < n and words[i + span][1] == ti:
                        span += 1
                    sb = len(b" ".join(x for x, _ in words[i : i + span]))
                    key = Cand(KIND_KEY, self.img.obj_class(obj), obj, 0xFF)
                    cands.append((sb, 0, KIND_KEY, span, [key]))
            if w not in self.stop and not w.isdigit():
                for m in range(min(MAX_WINDOW, n - i), 0, -1):
                    win = [x for x, _ in words[i : i + m]]
                    rank, hits = self._window(win)
                    if hits:
                        kord, cl = self._kindord(hits)
                        cands.append((len(b" ".join(win)), rank, kord, m, cl))
                        break
                if not cands:
                    rank, hits = self._typo(w)
                    if hits:
                        kord, cl = self._kindord(hits)
                        cands.append((len(w), rank, kord, 1, cl))
            if not cands:
                tokens.append(w)
                i += 1
                continue
            cands.sort(key=lambda c: (-c[0], c[1], c[2]))
            _sb, rank, _kord, span, cl = cands[0]
            c0 = cl[0]
            marker = (
                2 * self.n_classes
                if c0.kind == K_VALUE
                else 2 * c0.cls + (1 if c0.kind == KIND_KEY else 0)
            )
            mentions.append(Mention(i, span, marker, rank, cl[:MAX_CANDS]))
            tokens.append(marker)
            i += span
        return Marked(tokens, mentions)

    def _kindord(self, hits: list[int]) -> tuple[int, list[Cand]]:
        """Best kind among the hits (name before value) and its candidates (deduplicated)."""
        best = min(self.entries[h][1] for h in hits)
        out: list[Cand] = []
        seen = set()
        for h in hits:
            _f, kind, cls, tgt, rel, _w = self.entries[h]
            if kind != best or (kind, tgt, rel) in seen:
                continue
            seen.add((kind, tgt, rel))
            out.append(Cand(kind, cls, tgt, rel))
        return best, out

    # ---- resolution

    def resolve(self, view: ViewEntry, marker: int, mentions: list[Mention]):
        """Key for a view from the first mention with this marker (contracts/lexicon.md §4):
        bytes, AMBIGUOUS, or None (no such mention)."""
        m = next((x for x in mentions if x.marker == marker), None)
        if m is None:
            return None
        fits = [c for c in m.cands if self._fits(view, c)]
        if len(fits) > 1:
            return AMBIGUOUS
        c = fits[0] if fits else m.cands[0]
        return self.cand_key(c)

    def cand_key(self, c: Cand) -> bytes:
        if c.kind == K_VALUE:
            return self.img.value_key(self.img.rels[c.rel], c.target)
        return self.img.obj_key(c.target)

    def _fits(self, view: ViewEntry, c: Cand) -> bool:
        if view.kind == K_REVERSE:
            if c.kind == K_VALUE:
                return c.rel == view.relation
            rel = self.img.rels[view.relation]
            return rel.type == 4 and c.cls == rel.target
        return c.kind != K_VALUE and bool(view.mask >> c.cls & 1)
