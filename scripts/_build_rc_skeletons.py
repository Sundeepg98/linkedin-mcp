"""Write the TRACKED copies of real captures of two recommendation surfaces (lane build32).

Each copy is the live harness's own reduction, the functions every live
session's tracked fixtures are written by (``scripts/_probe_live_lane_session_2.py``):
``skeleton_of`` for a raw capture, then ``tracked_copy``. Every text becomes
``x`` unless it is one of LinkedIn's furniture words, every address keeps only
LinkedIn's own path words, and no keyed hash survives. NOTHING HERE LOADS A
PAGE, and the source is never written anywhere.

    python scripts/_build_rc_skeletons.py groups_root --source <session 15's keyed skeleton of /groups/>
    python scripts/_build_rc_skeletons.py events_home --source <the 2026-09-20 raw capture of /events/>
    python scripts/_build_rc_skeletons.py newsletter_subscriptions --source <the 2026-09-20 raw of the list>

The sources are gitignored -- raw captures and the live lane's keyed
skeletons never ship -- so their paths are ARGUMENTS and no workspace path is
written into this file. It prints each copy's name and byte count, nothing
it read.

IT CHECKS ITS OWN OUTPUT BEFORE WRITING (:func:`verify`), as a positive
alphabet: every text node must be ``x`` or a furniture word, every attribute
value an href's path words and ``x``, and no keyed shape may remain. An
unlisted value cannot pass. ``tests/test_suggested_groups.py`` shows it refusing
planted values.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import _probe_live_lane_session_2 as s2  # noqa: E402  the live harness's own reduction

OUT_DIR = ROOT / "tests" / "fixtures" / "rc"

#: name -> (the kind of source, its provenance as written into the copy, and
#: any of LinkedIn's own path words the copy keeps beyond the harness's).
SPEC: dict[str, tuple[str, str, frozenset[str]]] = {
    "groups_root": (
        "keyed",
        "session 15, load 10 (capture queue C-GROUPS-ROOT-1, 2026-11-29): the live lane's keyed "
        "skeleton of the Groups page, served exact, nothing pressed",
        frozenset(),
    ),
    "events_home": (
        "raw",
        "the 2026-09-20 raw capture of the events home (the capture inventory's events raw), "
        "reduced here by the live harness's skeleton_of under a key generated and discarded",
        frozenset(),
    ),
    # Lane build32, census N 57. ``newsletters`` is LinkedIn's own product word
    # in a newsletter's address, not anybody's: kept so a reader keyed on it can
    # be tested; the slug after it is still ``x``.
    "newsletter_subscriptions": (
        "raw",
        "the 2026-09-20 raw capture of his newsletter subscriptions list (the capture inventory's "
        "newsletters raw), reduced here by the live harness's skeleton_of under a key generated "
        "and discarded",
        frozenset({"newsletters"}),
    ),
}

_KEYED = re.compile(r"\{L\d{1,7}D\d{1,7}n\d{1,7}:[0-9a-f]{8}\}")
_ID_TOKEN = re.compile(r"^k[0-9a-f]{8}$")


def reduce(kind: str, source: str, path_words: frozenset[str] = frozenset()) -> str:
    """The tracked copy of one source. PURE but for the discarded key.

    ``path_words`` join the harness's own for this one reduction and are
    restored after it, so no other caller of the harness ever sees them.
    """
    saved = s2.PATH_WORDS
    s2.PATH_WORDS = saved | path_words
    try:
        if kind == "keyed":
            return s2.tracked_copy(source)
        if kind == "raw":
            return s2.tracked_copy(s2.skeleton_of(source, os.urandom(32)))
        raise ValueError("unknown source kind")
    finally:
        s2.PATH_WORDS = saved


class _Values(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.texts: list[str] = []
        self.attrs: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value is not None:
                self.attrs.append((name, value))

    def handle_data(self, data):
        text = " ".join(data.split())
        if text:
            self.texts.append(text)


def verify(copy: str, path_words: frozenset[str] = frozenset()) -> list[str]:
    """Every way ``copy`` holds a value the reduction should not have left.

    A text must be ``x`` or a furniture word. An attribute value must be a
    code value the harness keeps (``s2.CODE_ATTRIBUTES``), an id token, a
    furniture label, ``x``, or an address whose every segment is a path word
    or ``x``. A keyed shape anywhere refuses. Returns the problems by CLASS,
    never the value.
    """
    problems: list[str] = []
    if _KEYED.search(copy):
        problems.append("a keyed shape survived")
    try:
        copy.encode("ascii")
    except UnicodeEncodeError:
        problems.append("a non-ASCII character")
    parser = _Values()
    parser.feed(copy)
    parser.close()
    for text in parser.texts:
        if text != "x" and text not in s2.FURNITURE:
            problems.append("a text that is neither x nor a furniture word")
    for name, value in parser.attrs:
        if name in s2.CODE_ATTRIBUTES or value in ("", "x") or value in s2.FURNITURE:
            continue
        # The harness's own two keep rules for LinkedIn's code hooks.
        if name == "data-view-name" and s2._VIEW_NAME.match(value):
            continue
        if name.startswith("data-test") and s2._TEST_HOOK_VALUE.match(value):
            continue
        if name in s2.ID_REF_ATTRIBUTES and all(_ID_TOKEN.match(t) for t in value.split()):
            continue
        if name in s2.ADDRESS_ATTRIBUTES:
            base = value.split("?")[0].split("#")[0]
            segments = [seg for seg in base.split("/") if seg]
            if all(seg in s2.PATH_WORDS or seg in path_words or seg == "x" for seg in segments):
                continue
        problems.append("an attribute value outside the alphabet: " + name)
    return problems


def provenance(name: str) -> str:
    return (
        "<!--\ntracked copy, lane build32 (scripts/_build_rc_skeletons.py): "
        + SPEC[name][1]
        + ".\nEvery text is x unless it is a LinkedIn furniture word; every address keeps only "
        "LinkedIn's own path words.\n-->\n"
    )


def build(name: str, source: str) -> str:
    kind, _provenance, path_words = SPEC[name]
    copy = reduce(kind, source, path_words)
    problems = verify(copy, path_words)
    if problems:
        raise SystemExit("refused: " + "; ".join(sorted(set(problems))))
    head, sep, rest = copy.partition("\n")
    return head + sep + provenance(name) + rest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("name", choices=sorted(SPEC))
    ap.add_argument("--source", required=True, type=Path)
    args = ap.parse_args(argv)
    text = build(args.name, args.source.read_text(encoding="utf-8", errors="replace"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / (args.name + ".html")
    target.write_text(text, encoding="ascii", newline="\n")
    print("wrote", "tests/fixtures/rc/" + target.name, len(text.encode("ascii")), "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
