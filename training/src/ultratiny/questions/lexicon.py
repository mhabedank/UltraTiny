"""Question lexicon: build the UTKI v2 sections and the Python reference of runtime/src/lexicon.c
(specs/009-fragen-verstehen/contracts/lexicon.md, research R1, R2, R4–R6).

Everything works on bytes so that C and Python give identical results (constitution III).
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field

from ..alphabet import MARKER_CHAR0
from ..knowledge.image import K_REVERSE, NONE16, Image, ViewEntry
from .forms import QuestionData, norm_bytes

K_NAME, K_VALUE = 1, 2  # entry kinds (contracts/lexicon.md §5)
KIND_KEY = 0  # mentions found through the image key index (not an entry kind)
KORD = {K_NAME: 0, KIND_KEY: 1, K_VALUE: 2}  # candidate order at equal rank: name, key, value
MAX_WINDOW = 4
MAX_MENTIONS = 4  # UT_LEX_MENTIONS
MAX_CANDS = 4
FORM_MAX = 79  # lexicon.c FORM_CAP - 1: longer forms are not entries
MAX_HITS = 32  # UT_LEX_HITS: entry hits kept per lookup (first found, then sorted)
MAX_TYPO_WORD = 40  # longer words are never matched by distance
MAX_FOLD, MAX_FOLD_LEN, MAX_SUFFIX, MAX_SUFFIX_LEN = 4, 4, 12, 5  # C caches the language data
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
        if not form or words > MAX_WINDOW or form in stop or _numeric(form) or len(form) > FORM_MAX:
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


def vocabulary(qd: QuestionData, forms: set[bytes] | None = None) -> list[bytes]:
    """Known question words: the normalised words of every form (slots removed), ≥ 4 bytes, not
    stop words or numbers, and not (inflected) entry forms themselves; sorted. A typed word that is
    one of them, or closer to one than to any entry, is never read as a misspelled name (R4)."""
    from .forms import SLOT_RE

    fold = qd.lang.fold_bytes
    stop = {x.encode() for x in qd.lang.stopwords}
    out = set()
    for forms in qd.forms.values():
        for f in forms:
            for w in norm_bytes(SLOT_RE.sub(" ", f.text).encode(), fold).split(b" "):
                if len(w) >= 4 and w not in stop and not w.isdigit():
                    out.add(w)
    if forms:
        suf = [s.encode() for s in qd.lang.suffixes]

        def entry_like(w: bytes) -> bool:
            if w in forms:
                return True
            if any(w.endswith(s) and len(w) - len(s) >= 3 and w[: -len(s)] in forms for s in suf):
                return True
            return any(w + s in forms for s in suf)

        out = {w for w in out if not entry_like(w)}
    return sorted(out)


def pack_entries(entries: list[Entry], strings) -> bytes:
    b = bytearray()
    for e in entries:
        kc = e.kind | (e.cls << 2) | (0x20 if e.synonym else 0)
        b += struct.pack(ENTRY, strings.add(e.form), len(e.form), kc, e.target, e.rel, e.words)
    return bytes(b)


def pack_lang(qd: QuestionData, strings, forms: set[bytes] | None = None) -> bytes:
    """Language section (contracts/lexicon.md §5): fold pairs, suffixes, stop words, numbers,
    topic inflections; strings in the image's string area; padded to 4 bytes."""
    lang = qd.lang
    if len(lang.fold) > MAX_FOLD or any(
        len(a) > MAX_FOLD_LEN or len(r) > MAX_FOLD_LEN for a, r in lang.fold_bytes
    ):
        raise ValueError(f"language data: at most {MAX_FOLD} fold pairs of ≤ {MAX_FOLD_LEN} bytes")
    if len(lang.suffixes) > MAX_SUFFIX or any(
        len(x.encode()) > MAX_SUFFIX_LEN for x in lang.suffixes
    ):
        raise ValueError(
            f"language data: at most {MAX_SUFFIX} suffixes of ≤ {MAX_SUFFIX_LEN} bytes"
        )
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
    voc = vocabulary(qd, forms)
    b += struct.pack("<H", len(voc))
    for w in voc:
        b += struct.pack("<H", strings.add(w))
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

    def encoded(self) -> bytes:
        """Marked line as bytes, markers as MARKER_CHAR0 + m (the form lexicon.c writes)."""
        return b" ".join(
            t if isinstance(t, bytes) else bytes((MARKER_CHAR0 + t,)) for t in self.tokens
        )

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
    """FR-005: ≤ 1 edit for words of 4–7 bytes, ≤ 2 for ≥ 8, none below 4 (or above 40)."""
    return 0 if n < 4 or n > MAX_TYPO_WORD else (1 if n <= 7 else 2)


def _cap(found: list[int]) -> list[int]:
    """Unique hits in the order found, at most MAX_HITS, then sorted (as lexicon.c)."""
    out: list[int] = []
    for h in found:
        if h not in out:
            if len(out) == MAX_HITS:
                break
            out.append(h)
    return sorted(out)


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
        self.vocab = [img.str(u16()) for _ in range(u16())]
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
        while i < len(self.forms) and self.forms[i] == form and len(out) < MAX_HITS:
            out.append(i)
            i += 1
        return out

    def _window(self, words: list[bytes]) -> list[tuple[int, int]]:
        """(rank, entry index) hits of a window: exact (rank 0), then inflected on the last word
        (rank 1); unique in the order found, at most MAX_HITS."""
        prefix = b" ".join(words[:-1]) + (b" " if len(words) > 1 else b"")
        a = words[-1]
        found = [(0, h) for h in self._exact(prefix + a)]
        for s in self.suffixes:
            if a.endswith(s) and len(a) - len(s) >= 3:
                found += [(1, h) for h in self._exact(prefix + a[: -len(s)])]
        if a in self.infl:
            found += [(1, h) for h in self._exact(prefix + self.infl[a])]
        if len(a) >= 3:
            base = prefix + a
            i = self._lower(base)
            while i < len(self.forms) and self.forms[i].startswith(base):
                if self.forms[i][len(base) :] in self.suffixes:
                    found.append((1, i))
                i += 1
        out, seen = [], set()
        for r, h in found:
            if h not in seen:
                if len(out) == MAX_HITS:
                    break
                seen.add(h)
                out.append((r, h))
        return out

    def _min_dist(self, w: bytes, ws: bytes | None, form: bytes, k: int) -> int:
        """Distance of w, or of w without its ending when that is within the limit of its own
        (shorter) length ("zauberer" -> "zauber" may be 1 edit from a name, not 2)."""
        d = osa(w, form, k)
        if ws is not None:
            k2 = typo_limit(len(ws))
            d2 = osa(ws, form, k2)
            if d2 <= k2:
                d = min(d, d2)
        return d

    def _typo(self, w: bytes) -> list[tuple[int, int]]:
        """(2 + edits, entry index) hits within the typo limit; none when w is a known question
        word or closer to one than to any entry (data-model.md Language data, vocabulary)."""
        k = typo_limit(len(w))
        if not k or w in self.vocab:
            return []
        ws = None
        for s in self.suffixes:  # longest first
            if w.endswith(s) and len(w) - len(s) >= 4:
                ws = w[: -len(s)]
                break
        best, hits = k + 1, []
        for i, (form, _kind, _cls, _t, _r, words) in enumerate(self.entries):
            if words != 1:
                continue
            d = self._min_dist(w, ws, form, k)
            if d < best:
                best, hits = d, [i]
            elif d == best and d <= k and len(hits) < MAX_HITS:
                hits.append(i)
        if best > k:
            return []
        if any(self._min_dist(w, ws, v, k) < best for v in self.vocab):  # a tie goes to the name
            return []
        return [(2 + best, h) for h in hits]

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
                    num = self.number(w)
                    if num is not None:
                        w = str(num).encode()
                    words.append((w, ti))
        return words, raw

    def number(self, w: bytes) -> int | None:
        """Number word, also with an ending ("dritten" -> stem "dritt" -> 3)."""
        if w in self.numbers:
            return self.numbers[w]
        for s in self.suffixes:
            if w.endswith(s) and len(w) - len(s) >= 3 and w[: -len(s)] in self.numbers:
                return self.numbers[w[: -len(s)]]
        return None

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
            # (span bytes, span words, [(rank, kind order, entry index, cand)])
            groups: list[tuple[int, int, list]] = []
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
                    groups.append((sb, span, [(0, KORD[KIND_KEY], -1, key)]))
            if w not in self.stop and not w.isdigit():
                for m in range(min(MAX_WINDOW, n - i), 0, -1):
                    win = [x for x, _ in words[i : i + m]]
                    hits = self._window(win)
                    if hits:
                        groups.append((len(b" ".join(win)), m, self._cands(hits)))
                        break
                if not groups:
                    hits = self._typo(w)
                    if hits:
                        groups.append((len(w), 1, self._cands(hits)))
            if not groups:
                tokens.append(w)
                i += 1
                continue
            sb = max(g[0] for g in groups)
            span = next(g[1] for g in groups if g[0] == sb)
            merged = sorted(
                (c for g in groups if g[0] == sb for c in g[2]), key=lambda c: (c[0], c[1], c[2])
            )
            cl, seen = [], set()
            for _r, _k, _h, c in merged:
                if (c.kind, c.target, c.rel) not in seen and len(cl) < MAX_CANDS:
                    seen.add((c.kind, c.target, c.rel))
                    cl.append(c)
            rank = merged[0][0]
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

    def _cands(self, hits: list[tuple[int, int]]) -> list:
        out = []
        for r, h in hits:
            _f, kind, cls, tgt, rel, _w = self.entries[h]
            out.append((r, KORD[kind], h, Cand(kind, cls, tgt, rel)))
        return out

    # ---- resolution

    def resolve(self, view: ViewEntry, marker: int, mentions: list[Mention]):
        """Key for a view (contracts/lexicon.md §4): the first mention with this marker that has a
        candidate fitting the view (two fitting candidates: AMBIGUOUS); if none fits, the first
        candidate of the first such mention; None when no mention has this marker."""
        ms = [x for x in mentions if x.marker == marker]
        if not ms:
            return None
        for m in ms:
            fits = [c for c in m.cands if self._fits(view, c)]
            if len(fits) > 1:
                return AMBIGUOUS
            if fits:
                return self.cand_key(fits[0])
        return self.cand_key(ms[0].cands[0])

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


# ---------------------------------------------------------------- golden lexicon cases (T012)


def case_row(lx: Lexicon, question: str) -> str:
    """question, marked line (hex), mentions, resolutions of every mention for every view (hex
    key, `!` ambiguous): the C test (runtime/tests/test_lexicon.c) must reproduce all four."""
    m = lx.mark(question)
    mentions = ";".join(
        f"{x.start}:{x.len}:{x.marker}:{x.rank}:"
        + "+".join(f"{c.kind}.{c.cls}.{c.target}.{c.rel}" for c in x.cands)
        for x in m.mentions
    )
    res = []
    for x in m.mentions:
        keys = []
        for v in lx.img.views:
            k = lx.resolve(v, x.marker, m.mentions)
            keys.append("!" if k is AMBIGUOUS else (k or b"").hex())
        res.append(",".join(keys))
    return "\t".join([question, m.encoded().hex(), mentions, ";".join(res)])


def write_cases(lx: Lexicon, questions: list[str], path) -> int:
    from pathlib import Path

    rows = ["question\tmarked\tmentions\tresolves"]
    seen = set()
    for q in questions:
        q = q.replace("\t", " ").strip()
        if q and q not in seen:
            seen.add(q)
            rows.append(case_row(lx, q))
    Path(path).write_text("\n".join(rows) + "\n", encoding="utf-8")
    return len(rows) - 1


def sample_questions(qd: QuestionData, topic, per_view: int = 12) -> list[str]:
    """Deterministic questions from the topic's forms: every form once with a rotating surface,
    plus lower-case and typo variants (for lexicon cases, not for training)."""
    from .forms import fill, slot_values

    out = []
    for vname, forms in qd.forms.items():
        surf = slot_values(topic, topic.views[vname])
        for i, f in enumerate(forms[:per_view]):
            vals = surf[f.slot]
            if not vals:
                continue
            s = vals[(7 * i) % len(vals)]
            q = fill(f.text, s)
            out.append(q)
            if i % 3 == 0:
                out.append(q.lower())
            if i % 3 == 1 and len(s) >= 5 and f.slot == "name":
                out.append(fill(f.text, s[:2] + s[3] + s[2] + s[4:]))  # swap of neighbours
    return out
