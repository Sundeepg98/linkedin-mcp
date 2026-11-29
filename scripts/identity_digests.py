"""Is this hex run a prefix of a DIGEST of a known-real identity value? (I8)

WHY THIS EXISTS, and it is one measured case. On 2026-11-29 an unkeyed
``sha256(name)[:12]`` of a real third party reached a ``ci/`` ref of this
PUBLIC repository, inside a tracked record (review17c, finding M2). Both
identity guards were armed, and both were blind to it: the exact-value sweep
and the pre-commit gate match the key's SPELLINGS, and a digest shares no
letter with the value it was made from. Yet it names the person as surely as
the name does. A 12-hex prefix is 48 bits; review17c reversed one from a list
of candidate names at about 400,000 candidates a second on one core, and the
chance of a false recovery over 1e8 candidates was 3.6e-7.

The gates that hold the key can refuse it, because they can compute what a
digest of each key value looks like. This module is that computation, ONCE,
for every reader: the pre-commit gate, the pre-push gate, both shipped sweeps,
and the visibility tool's open sweep.

WHAT IT ANSWERS. A maximal run of hex digits (``[0-9A-Fa-f]``, matched
case-blind), at least ``MIN_HEX_RUN`` long, that equals the first
``len(run)`` digits of the sha256, sha1 or md5 of any FORM of any key value.
"Maximal" means the run is bounded by characters that are not hex digits, so
the 40-hex commit shas and the file pins this repository is full of are judged
whole: a sha1 commit id is never a prefix of a 64-hex digest, and a 40-hex run
matches a digest only if it IS one.

THE FORMS (``FORMS``). A digest is made of some spelling of the value, and
the spelling is the hasher's choice. Each form below is a spelling a tool in
this repository, or an ordinary one, is known to hash:

    raw                 the value as the key holds it (M2: sha256(entry))
    strip, collapsed    ends stripped; whitespace runs collapsed to one space
    lower, casefold     and their strip/collapse combinations
    nfc, nfkc           Unicode normalised, and NFKC casefolded and collapsed
    phrase              review17c's normalised phrase (NFKD, marks dropped,
                        casefolded, every non-letter a space)
    joined, hyphenated, underscored
                        the phrase's words joined with "", "-" and "_"
    word                each phrase word of 3+ letters (review17c's word forms)
    part                each part split on space, dot, apostrophe or hyphen,
                        casefolded, 3+ characters (the orchestrator's
                        key_name_tokens.py hashes exactly these, as h=...)
    spelling            the exact-value sweep's own url spellings of the value
                        and of its casefold (tests.leakwalk.url_spellings),
                        less the value itself, which ``raw`` already is
    line                the value and a newline: ``echo value | sha256sum``

The same string reached by two forms is ONE digest, kept under the first
form's name.

WHY MIN_HEX_RUN IS 8: MEASURED (identity-i8, 2026-11-30). The census read
every object in the store, 1,833 MB in 12,813 blobs and 3,441 commits, and
classed each as master's tree, reachable from one of the 171 refs, or
unreachable:

    distinct hex runs of 8+:   master 11,345   refs 20,254   store 20,552
    hits at N = 8, 10 and 12:  master 0        refs 0        store 2

The two store hits are M2's own 12-hex token, in the two record versions the
rewrite left unreferenced: the census's control, firing on real history. No
other run matched at any N. With 2,106 digests a run of exactly N digits is a
false prefix with chance 2106 / 16^N: 4.9e-7 at 8, 1.9e-9 at 10, 7.5e-12 at
12. The expected false count over the whole store is 0.005 at N = 8, so 8
costs nothing measurable. It also matters: 8 hex digits are 32 bits, which
still leave about 0.02 wrong names beside the right one in a list of 1e8, and
the orchestrator's own key_name_tokens.py prints ``sha256(casefold)[:8]``.

BASE64 IS NOT HERE, ALSO MEASURED. The same census over maximal base64 and
base64url runs of 8+ (86,905 distinct runs) found 0 base64 digests of any
form, and its reading was shown firing on a planted one in memory. review17c's
method is hex only. Reopener: a tool here that prints a digest as base64.

WHAT IT NEVER DOES: print, return or store a value or a digest beyond this
process. A hit carries its line number, its span and its class, and every
caller masks the span before printing (``mask``). The values themselves come
from the exact-value sweep's ``load_values()``, so there is one parser of the
key, never two.

Standard library only, apart from ``tests.leakwalk.url_spellings``, so the
visibility tool can import it by absolute path the way it imports the sweeps.
"""

from __future__ import annotations

import hashlib
import re
import sys
import unicodedata
from pathlib import Path
from typing import Callable, Iterable, Mapping, NamedTuple

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from tests.leakwalk import url_spellings  # noqa: E402

#: The digests a value is checked under. Each is a choice a hasher makes, and
#: each one a test plants a prefix of.
ALGORITHMS: tuple[str, ...] = ("sha256", "sha1", "md5")

#: The shortest hex run judged. See the module docstring for the measurement.
MIN_HEX_RUN = 8

#: The parts the orchestrator's key_name_tokens.py splits a name into.
_PART = re.compile(r"[ .'\-]")


def _collapse(text: str) -> str:
    return " ".join(text.split())


def _words(text: str) -> list[str]:
    """review17c's normalised words: NFKD, marks dropped, casefolded, every
    non-letter a word break."""
    s = unicodedata.normalize("NFKD", text)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).casefold()
    return "".join(ch if ch.isalpha() else " " for ch in s).split()


def _joined(sep: str) -> Callable[[str], list[str]]:
    def form(value: str) -> list[str]:
        words = _words(value)
        return [sep.join(words)] if len(words) > 1 else []
    return form


def _spellings(value: str) -> list[str]:
    out = (url_spellings(value) - {value}) | (url_spellings(value.casefold()) - {value.casefold()})
    return sorted(out)


#: (name, function of one value -> its strings). The ORDER is the order a
#: string that two forms reach is credited in: the first name keeps it.
FORMS: tuple[tuple[str, Callable[[str], list[str]]], ...] = (
    ("raw", lambda v: [v]),
    ("strip", lambda v: [v.strip()]),
    ("collapsed", lambda v: [_collapse(v)]),
    ("lower", lambda v: [v.lower()]),
    ("lower_strip", lambda v: [v.strip().lower()]),
    ("lower_collapsed", lambda v: [_collapse(v.lower())]),
    ("casefold", lambda v: [v.casefold()]),
    ("casefold_collapsed", lambda v: [_collapse(v.casefold())]),
    ("nfc", lambda v: [unicodedata.normalize("NFC", v)]),
    ("nfkc", lambda v: [unicodedata.normalize("NFKC", v)]),
    ("nfkc_casefold", lambda v: [_collapse(unicodedata.normalize("NFKC", v).casefold())]),
    ("phrase", lambda v: [" ".join(_words(v))]),
    ("joined", _joined("")),
    ("hyphenated", _joined("-")),
    ("underscored", _joined("_")),
    ("word", lambda v: [w for w in _words(v) if len(w) >= 3]),
    ("part", lambda v: [p.casefold() for p in _PART.split(v) if len(p) >= 3]),
    ("spelling", _spellings),
    ("line", lambda v: [v + "\n"]),
)

FORM_NAMES: tuple[str, ...] = tuple(name for name, _f in FORMS)


def value_forms(value: str, forms=FORMS) -> list[tuple[str, str]]:
    """(form name, string) for every non-empty string ``value`` is spelled as.
    Duplicates are kept here; the index keeps one digest per string."""
    out: list[tuple[str, str]] = []
    for name, function in forms:
        for text in function(value):
            if text:
                out.append((name, text))
    return out


class DigestHit(NamedTuple):
    """One hex run that is a digest prefix. ``line`` is 1-based, numbered as
    ``str.splitlines()`` numbers lines (the shipped sweeps' numbering);
    ``start`` and ``end`` are offsets within that line. Never the token.

    A NamedTuple, not a dataclass: the gates load this file by path without
    registering it in ``sys.modules``, and a dataclass with string
    annotations looks its module up there while the class is being made."""

    line: int
    start: int
    end: int
    klass: str


class DigestIndex:
    """Every digest of every form of every value, keyed by its first
    ``min_run`` hex digits, so one hex run costs one dict lookup."""

    def __init__(self, values_by_class: Mapping[str, Iterable[str]], *,
                 min_run: int = MIN_HEX_RUN,
                 algorithms: Iterable[str] = ALGORITHMS,
                 forms=FORMS) -> None:
        if min_run < 1:
            raise ValueError("min_run must be at least 1")
        self.min_run = min_run
        self.algorithms = tuple(algorithms)
        self.forms = tuple(name for name, _f in forms)
        self.values = 0
        self.classes = 0
        self._by_prefix: dict[str, list[tuple[str, str, str, str]]] = {}
        seen: set[tuple[str, str]] = set()
        for klass, values in values_by_class.items():
            self.classes += 1
            for value in values:
                if not isinstance(value, str):
                    continue
                self.values += 1
                credited: set[str] = set()
                for form, text in value_forms(value, forms):
                    if text in credited:
                        continue
                    credited.add(text)
                    data = text.encode("utf-8")
                    for algorithm in self.algorithms:
                        full = hashlib.new(algorithm, data).hexdigest()
                        if (full, klass) in seen:
                            continue
                        seen.add((full, klass))
                        self._by_prefix.setdefault(full[:min_run], []).append(
                            (full, klass, algorithm, form))
        self.digests = len({full for full, _k in seen})
        self._run = re.compile(
            r"(?<![0-9A-Fa-f])[0-9A-Fa-f]{%d,}(?![0-9A-Fa-f])" % min_run)

    def lookup(self, token: str) -> list[tuple[str, str, str]]:
        """(class, algorithm, form) for every digest ``token`` is a prefix of,
        case-blind. Empty for a token shorter than ``min_run``."""
        if len(token) < self.min_run:
            return []
        low = token.lower()
        return [(klass, algorithm, form)
                for full, klass, algorithm, form in self._by_prefix.get(low[:self.min_run], ())
                if full.startswith(low)]

    def spans(self, line: str) -> list[tuple[int, int, str]]:
        """(start, end, first class) for every digest-prefix run in one line."""
        out: list[tuple[int, int, str]] = []
        for match in self._run.finditer(line):
            found = self.lookup(match.group(0))
            if found:
                out.append((match.start(), match.end(), sorted(k for k, _a, _f in found)[0]))
        return out

    def scan(self, text: str) -> list[DigestHit]:
        """Every digest-prefix run in ``text``. The whole text is searched once
        first; lines are numbered only when something matched."""
        if not any(self.lookup(m.group(0)) for m in self._run.finditer(text)):
            return []
        hits: list[DigestHit] = []
        for number, line in enumerate(text.splitlines(), 1):
            for start, end, klass in self.spans(line):
                hits.append(DigestHit(number, start, end, klass))
        return hits


def mask(line: str, spans: Iterable[tuple[int, int]], redact: Callable[[str], str]) -> str:
    """The line's SHAPE with each digest span shown as ``#``: the shipped
    ``redact`` after the span's characters are replaced, so neither the value
    nor the digest can reach a terminal, a log or a CI transcript."""
    chars = list(line)
    for start, end in spans:
        for i in range(max(start, 0), min(end, len(chars))):
            chars[i] = "#"
    return redact("".join(chars))


def build_index(values_by_class: Mapping[str, Iterable[str]], **kwargs) -> DigestIndex:
    """The index every reader uses. A named entry point, so a caller that
    built its own would show up as not calling this."""
    return DigestIndex(values_by_class, **kwargs)
