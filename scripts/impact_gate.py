"""Run the tests a change can actually break, and say out loud what it did not run.

THE PROPERTY THIS FIXES, which is not slowness.

A full-suite gate is **O(suite)**. Every feature added makes every commit
slower, forever, and the curve only bends the wrong way. Measured on this box
2026-09-20: 6094 tests in 168 files, and merely COLLECTING them -- before one
of them runs -- costs 36.2s cold and 7.0s warm; CI is 1042s wall with the
windows shards at 409-460s. An impact-scoped gate is **O(change)**: what it
runs is a function of the diff and not of the tree, so it stays flat as the
suite grows.

The exponent is visible in this very change. Adding ONE script and ONE test
file took the suite from 6076 tests to 6094 -- eighteen, of which nine are
mine and nine are parametrised meta-tests that sweep ``scripts/*.py`` and
grew because a file appeared. Under a full-suite gate every commit from now
on pays for those nine, forever, including the commits that cannot touch
them.

That is the whole argument. Not "the gate is slow", but "the gate has the
wrong exponent."

THE DEFECT THAT MADE THE OBVIOUS VERSION UNSAFE, and it is why this file is
longer than a one-line pytest invocation.

``scripts/pre_commit_boundary_gate.py`` already computes an impact set. Its
rule is NAME-BASED over python: file B is coupled to staged file A when B
names a module-level constant A defines. Scoping a gate to that rule alone
produces a gate that waves through the exact class of defect this repository
hit on the morning of 2026-09-20:

    staged   _audit/2026-09-03-linkedin-gap-blockers.md   (a CORRECTED BY
             marker inserted between a table header and its first data row)
    impact   ZERO test files -- ``staged_paths()`` keeps only ``*.py``, so a
             ``.md`` never reaches the coupling rule at all
    truth    tests/test_blocker_map_is_derived.py, 2 failed / 5 passed in
             1.16s. The parser read 9 blockers where the ledger has 97.

Measured, not argued: on 2026-09-20 that exact revert was staged in a
worktree and ``pre_commit_boundary_gate.py`` exited **0 with no output at
all**, while the coupled test was red in 3.07s wall.

The reason is structural and it generalises past this one file. **A document
that is also a DATA SOURCE is read by a path, and a path is not a name.**
``scripts/build_blocker_map.py`` opens that ledger as
``ROOT / "_audit" / "2026-09-03-linkedin-gap-blockers.md"`` -- composed from
segments, so even a literal grep for the repo-relative path finds nothing.
And the test never mentions the ledger at all; it imports the script.

So the coupling is TWO HOPS over TWO DIFFERENT KINDS OF EDGE:

    data file  --named by-->     scripts/build_blocker_map.py
               --imported by-->  tests/test_blocker_map_is_derived.py

and the two arrows cannot be found by the same instrument. That is the
central design decision in this file:

  * **A PYTHON DEPENDENCY IS FOUND BY PARSING IMPORTS.** Precise, and it has
    to be: ``linkedin_server/shape.py`` has the module stem ``shape``, and a
    text scan for the word "shape" across 168 test files matches prose in
    docstrings and would couple most of the suite to a one-line edit. An
    import is a structure; read it as one.
  * **A DATA DEPENDENCY IS FOUND BY SCANNING FOR THE PATH.** It has to be:
    the path is assembled from segments at runtime, so there is no import to
    parse and no constant to match. The token that survives assembly is the
    BASENAME, so that is what is matched, bounded so ``jobs.md`` does not
    match ``subjobs.md``.
  * **A SHARED CONSTANT IS FOUND BY THE SHIPPED RULE**, imported from the
    boundary gate rather than copied.

Using one instrument for all three is how the census case got missed. The
boundary gate's own docstring already says its constant rule is deliberately
NOT an import graph, for the symmetric reason. Three couplings, three
readers.

AND THREE MORE, ADDED 2026-09-21, BECAUSE THE BASENAME RULE HAS A BLIND SPOT
THIS REPOSITORY WALKS INTO ELEVEN TIMES.

A recording of an entire suite run, with every file-opening call instrumented,
put a number on what the rules above miss: **2271 observed (data file -> test
file) edges, of which 37 were not in the analyser's plan.** They fell into
three shapes, and each got the instrument its shape requires.

  * **A COMPOSED NAME IS FOUND BY PARSING THE F-STRING.** The basename
    survives ``ROOT / "_audit" / "<name>"``; it does NOT survive
    ``FIXTURES / f"{fixture}.html"``, where the last segment is itself
    assembled. Thirty-eight sites in 24 files build the last segment that way and one
    composes the stem twice. ``f"{x}.html"`` is read as the pattern it is, and
    then told apart from its neighbours by the literals the file holds -- see
    :func:`composed_verdict`, where the narrowing arm is the whole difference
    between a rule and a floor.
  * **A SCRIPT LOADED BY PATH IS FOUND BY ITS FULL PATH.** Thirty-five files
    here reach a script through
    ``importlib.util.spec_from_file_location``, which no import parser can
    see. The full repo-relative path is an ADDRESS, unlike a bare stem, so
    matching it is safe where the text edge in general is not.
  * **WHAT IS READ THROUGH A WALK, OR A CHILD PROCESS, IS NOT FOUND AT ALL --
    IT IS OBSERVED.** ``scripts/build_read_map.py`` records which test file was
    on the stack when each data file was opened, and
    ``impact_gate_read_map.json`` is that recording. It is ADDITIVE and that
    is a law: a test written since the recording is absent from it, so absence
    proves nothing and may never trim a plan. Its stamp is printed beside
    every verdict, and its ABSENCE is printed too.

Cost of all three, measured over 266 tracked data files: the mean plan went
from 25.0 test files to 25.1 of 208, and the maximum did not move.

AND A THIRD CATEGORY THAT IS NOT A COUPLING AT ALL: THE CORPUS-WIDE FLOOR.

A sibling wave shipped red to CI twice on 2026-09-20, both times for one
cause, and its own diagnosis is the requirement: *"a local selection that ran
the files I touched and their neighbours and missed guards whose names
connect to nothing I was working on."* The two it missed were
``test_page_text_is_never_printed.py`` and ``test_no_committed_identity.py``.

**NO WIDENING OF THE RULES ABOVE COULD HAVE CAUGHT THOSE.** They sweep the
whole tracked file set for a property, so they are coupled to EVERYTHING and
therefore to nothing in particular; they name no module and import nothing
from the diff. The relationship is real and maximal and the ANALYSIS has no
handle on it. So the plan is:

    selected     coupled to the diff -- name, import, constant, data path
    + floor      every corpus-wide sweep, run UNCONDITIONALLY
    = plan

The floor is DERIVED (:func:`always_run_files`), not listed, and a control
pins the two proven members so the derivation is checked rather than
believed. It costs 13 files / 1797 tests / 25.6s, and that is the price of
not shipping a real name into served history.

``selected`` and the floor are kept in separate fields for a reason that took
one careful moment to see: the floor is never empty, so if the plan were a
single merged list the "empty impact set" alarm below could never fire
again -- satisfied forever by a guarantee that says nothing at all about
whether the analyser worked.

WHAT IT REFUSES TO SAY.

**A gate that prints PASS after running 12 of 6094 tests has told a dangerous
half-truth.** So this one may not print a bare pass. Every scoped run ends
with what it did NOT run and the fraction that represents, in its own output,
on success as loudly as on failure. Where it cannot derive a number it says
so rather than estimating: the suite-size denominator is cached in
``impact_gate_suite_size.json`` with the commit it was taken at, and a
missing cache downgrades the report to file counts, which are exact and free.

**AN EMPTY IMPACT SET IS A LOUD EVENT, NEVER A SILENT PASS.** This repository
has produced three checks in two days that could not fail -- a control that
could not fire on linux, a guard disarmed in every worktree, a floor guard
that could not run on its own floor. A selector that returns an empty set is
the same disease wearing a different hat, because an empty selection is
indistinguishable from a broken selector from the outside. So it FALLS BACK
TO THE FULL SUITE and says why.

THE ESCAPE HATCH IS PART OF THE DESIGN, not an apology for it. Three
conditions send this to the full suite, and each prints its reason:

    empty          the selector found nothing (see above)
    too wide       the impact set is a large fraction of the suite, where
                   running everything costs about the same and answers more
    unclassified   a staged path changes behaviour this analyser has no model
                   of -- conftest.py, pytest.ini, pyproject.toml,
                   requirements.txt -- so scoping would be a guess

Silently narrowing is the one thing it may never do.

**WHAT THIS DOES NOT REPLACE: CI. KEEP THE MATRIX.**

``.github/workflows/ci.yml`` runs this suite across THREE PLATFORMS. This box
is windows-only, and windows-vs-linux defects are precisely what CI has been
catching -- path separators, encodings, line endings, and guards whose
behaviour differs by filesystem. A green impact gate is a fast LOCAL signal
that a change did not break what it can reach on ONE platform. It is not a
certification, and **nobody should read a 5-second pass here as a reason to
shrink the matrix.** The certifier is CI; this is the thing that tells you
before you push.

USAGE::

    python scripts/impact_gate.py                 # the staged index
    python scripts/impact_gate.py --against HEAD~1
    python scripts/impact_gate.py --paths a/b.md  # explicit, for controls
    python scripts/impact_gate.py --plan-only     # print the set, run nothing
    python scripts/impact_gate.py --recount       # refresh the denominator

Exit 0 = the plan was green, or infrastructure prevented a verdict and said
so. Exit 1 = a test this change can reach is RED.
"""

from __future__ import annotations

import argparse
import ast
import functools
import io
import json
import re
import subprocess
import sys
import threading
import time
import tokenize
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
# THE SHIPPED INSTRUMENT, IMPORTED RATHER THAN REWRITTEN. The boundary gate
# already solved worktree root resolution -- the CONTENT root and the TOOLING
# root are different questions with different answers, and both were found the
# hard way on 2026-09-19. A second copy here would be a second copy to keep
# correct.
import pre_commit_boundary_gate as boundary  # noqa: E402

REPO: Path = boundary.REPO
PYTHON: Path = boundary.PYTHON

TESTS_DIR = REPO / "tests"
SCRIPTS_DIR = REPO / "scripts"
PACKAGE_DIR = REPO / "linkedin_server"

#: A staged path matching any of these changes behaviour the analyser has no
#: model of, so scoping would be a guess. ``tests/conftest.py`` is the sharp
#: one: its fixtures are AUTOUSE, so it is loaded by every test in the suite
#: and named by almost none of them -- exactly the coupling a name-based
#: analyser cannot see. The rest configure the runner itself.
_GLOBAL_TRIGGERS = (
    "tests/conftest.py",
    "pytest.ini",
    "pyproject.toml",
    "setup.cfg",
    "tox.ini",
    "requirements.txt",
    "requirements-dev.txt",
)

#: Above this fraction of the suite's TEST FILES, scoping stops paying: the
#: plan costs about what everything costs, and everything answers more. The
#: denominator is FILES rather than tests because files are exact and free to
#: count, while counting tests means the 36.2s collection this gate exists to
#: avoid.
_FULL_SUITE_AT_FRACTION = 0.45

#: Where the suite-size denominator is cached, with the commit it was taken at
#: so a reader can tell whether it still means anything.
_SUITE_SIZE_CACHE = Path(__file__).resolve().parent / "impact_gate_suite_size.json"

#: The OBSERVED read map: which test file was on the stack when which data
#: file was opened, recorded by ``scripts/build_read_map.py`` over a whole
#: suite run. It answers the one question no parser can: what a test reads
#: through a directory walk, a composed name, or a child process.
_READ_MAP_CACHE = Path(__file__).resolve().parent / "impact_gate_read_map.json"


# --------------------------------------------------------------------------
# Progress: the gate is never silent.
# --------------------------------------------------------------------------

#: At most this many seconds pass with no line from the gate while it works.
#: The heartbeat checks four times as often, so the longest gap is under 10 s.
PROGRESS_SECONDS = 8.0


class Progress:
    """A line at least every :data:`PROGRESS_SECONDS`, naming the phase.

    WHY (lane hygiene31, 2026-11-29). On 2026-11-28 ``--plan-only`` printed
    NOTHING in 115 s, twice, on a busy box, and the lane chose its tests by hand:
    nobody can tell a slow gate from a hung one when both are silent. Every line
    the gate prints while this runs goes through :meth:`say`, under one lock, so
    a heartbeat never splits a line. The heartbeat is a daemon thread: it wakes
    every quarter interval and, when the gate has been quiet a whole interval,
    prints the phase it is in, what it is doing in that phase, and the seconds
    since the start.
    """

    def __init__(self, interval: float | None = None, stream=None) -> None:
        # Read at construction, not bound at definition, so a test can shrink it.
        self.interval = PROGRESS_SECONDS if interval is None else interval
        self.stream = stream
        self.started = time.monotonic()
        self.last = self.started
        self.name = "starting"
        self.detail = ""
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def say(self, text: str) -> None:
        with self._lock:
            print(f"impact-gate: {text}", file=self.stream or sys.stderr, flush=True)
            self.last = time.monotonic()

    def phase(self, name: str, detail: str = "") -> None:
        self.name, self.detail = name, detail

    def __enter__(self) -> "Progress":
        global _PROGRESS
        _PROGRESS = self
        self._thread = threading.Thread(target=self._beat, name="impact-gate-progress",
                                        daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        global _PROGRESS
        self._stop.set()
        if self._thread is not None:
            self._thread.join()
        _PROGRESS = None

    def _beat(self) -> None:
        while not self._stop.wait(self.interval / 4):
            now = time.monotonic()
            if now - self.last >= self.interval:
                detail = f": {self.detail}" if self.detail else ""
                self.say(f"still {self.name}{detail} ({now - self.started:.0f}s so far)")


#: The running :class:`Progress`, or None: the analysis names its phases here
#: through :func:`_phase`, which costs nothing when no one is listening (as in a
#: test that calls :func:`impact_set` directly).
_PROGRESS: Progress | None = None


def _phase(name: str, detail: str = "") -> None:
    if _PROGRESS is not None:
        _PROGRESS.phase(name, detail)


# --------------------------------------------------------------------------
# Tokens: what a path looks like when another file refers to it.
# --------------------------------------------------------------------------

def _rel(path: str) -> str:
    """Repo-relative, forward slashes, no leading ``./``."""
    out = path.replace("\\", "/")
    while out.startswith("./"):
        out = out[2:]
    return out


def code_text(path: Path) -> str | None:
    """Source with COMMENTS AND DOCSTRINGS REMOVED.

    **THIS IS THE DIFFERENCE BETWEEN A DEPENDENCY AND A CITATION, and it was
    measured.** Scanning raw source for the census ledger's name selected 93
    of 170 test files, because ``linkedin_server/readonly.py:2045`` mentions
    it in a ``#`` comment and ``linkedin_server/server.py:185`` quotes it in a
    module docstring. Neither module opens that file; both are prose. Follow a
    prose mention and the walk reaches every test that imports the package,
    which is most of them.

    In this repository that distinction is unusually load-bearing: the house
    style puts long argued docstrings on nearly every file, so raw text is
    mostly ESSAY, and an essay names everything it reasons about. A path that
    survives this strip is one the CODE holds.

    **ON A PARSE FAILURE IT RETURNS THE RAW SOURCE**, which over-couples. A
    parse error must widen the plan, never narrow it -- the whole point of
    this module is that silently checking less is the defect.

    **ON A READ FAILURE IT RETURNS None, NOT ``""``**, and that distinction
    was not mine: ``tests/test_an_outage_is_never_filed_as_an_absence.py``
    refused this file's first version at ``impact_gate.py:225`` for returning
    an empty string out of an ``except OSError``. It was right, and it was
    right about THIS module in particular. An empty string means "this file
    mentions nothing", a file that cannot be read means "unknown" -- and the
    two are the same value to every caller, so an I/O error would have
    silently REMOVED a candidate from the plan. That is the exact failure
    this gate exists to prevent, reproduced inside the gate. None forces the
    caller to decide, and the caller widens.

    **AND IN THE PACKAGE A SENTENCE IS PROSE TOO, which this function keeps.**
    A string literal that is a VALUE survives this strip, deliberately: a
    value can be a path. But in ``linkedin_server/`` those values are mostly
    SENTENCES -- messages, specs, receipts -- and a sentence that names a
    document cites it exactly as a comment does. Measured 2026-09-28 at
    c9277bd: an edit to ``_audit/2026-09-24-lane-l5-messaging.md`` selected
    118 test files, 95 of them through ONE sentence in
    ``linkedin_server/writes.py`` -- the ``reversibility_procedure`` of
    ``SANCTIONED_WRITES["linkedin_send_reply"]`` -- and widened to the full
    suite (a plan of 132 of 271 files, over the 45% line). With package
    sentences read as prose it selects 23 and scopes (41 of 271). That rule is
    :func:`without_sentences`, applied to the package only by
    :meth:`Corpus.data`; this function is unchanged for every caller.
    """
    try:
        src = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    return code_text_of(src)


def code_text_of(src: str) -> str:
    """:func:`code_text` on source already read, so :class:`Corpus` reads each
    file once (lane hygiene31, 2026-11-29: a plan opened every candidate about
    three times, and a first read costs about 20 ms a file on this box's disk)."""
    kept = _kept_tokens(src)
    if kept is None:
        return src
    # One token per line, so nothing is glued into a match that the source
    # does not actually contain.
    return "\n".join(tok.string for tok in kept)


#: Where statements live. An ``Import``, an ``ImportFrom`` and an ``Expr`` (the
#: statement that holds a docstring) are always STATEMENTS, and statements sit
#: only in these lists: a module's, a definition's, a loop's, a branch's, a
#: ``with``'s and a ``try``'s, an ``except`` handler's (inside ``handlers``) and a
#: ``match`` case's (inside ``cases``). No expression can hold a statement, not
#: even a lambda or a comprehension.
_STATEMENT_LISTS = ("body", "orelse", "finalbody", "handlers", "cases")


def _statements(tree: ast.AST):
    """Every statement of a parsed module (and each handler and match case
    holding a body), never an expression.

    WHY (lane hygiene31, 2026-11-29). ``ast.walk`` visited every node of every
    candidate file, expressions included, to find imports and docstrings, which
    can only be statements: two million visits for one plan, the largest
    Python-level cost the profile showed. Following only
    :data:`_STATEMENT_LISTS` reaches every statement a full walk reaches.
    ``tests/test_impact_gate_plans_fast_and_aloud.py`` compares the two
    readings on every python file in the repository.
    """
    stack: list[ast.AST] = list(getattr(tree, "body", None) or [])
    while stack:
        node = stack.pop()
        yield node
        for field_name in _STATEMENT_LISTS:
            held = getattr(node, field_name, None)
            if held:
                stack.extend(held)


@functools.lru_cache(maxsize=16)
def _module_tree(src: str) -> ast.Module:
    """``ast.parse(src)``, kept for the next few calls on the same text.

    The docstring pass, the import pass and the composed-name pass each parse
    the same file, one after another. Nothing here changes a tree, so they can
    share one. A failed parse raises every time: an error is never cached.
    """
    return ast.parse(src)


def _kept_tokens(
    src: str, *, docstrings: bool = True,
) -> list[tokenize.TokenInfo] | None:
    """The tokens :func:`code_text` keeps: all of them but comments and docstrings.

    None when ``src`` cannot be parsed or tokenized, NEVER ``[]``: an empty
    list reads as "holds nothing", and every caller widens on None instead.
    ``docstrings=False`` is for a fragment that is an EXPRESSION rather than a
    module -- there a lone string is a value, not a docstring. See
    :func:`without_sentences`, which reads f-string expressions that way.
    """
    prose: set[tuple[int, int]] = set()
    if docstrings:
        try:
            tree = _module_tree(src)
        except (SyntaxError, ValueError):
            return None
        # An expression statement whose whole value is a string literal is a
        # string that is evaluated and thrown away -- which is precisely what
        # a docstring is, including the ``#:``-style attribute docstrings used
        # throughout this repo.
        for node in _statements(tree):
            if (isinstance(node, ast.Expr)
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)):
                prose.add((node.value.lineno, node.value.col_offset))
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(src).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError, ValueError):
        return None
    return [tok for tok in tokens
            if tok.type != tokenize.COMMENT
            and not (tok.type == tokenize.STRING and tok.start in prose)]


#: WHERE A SENTENCE IS A CITATION: the package, and nowhere else -- a scope
#: that was MEASURED, not assumed (2026-09-28, 0867bda and c9277bd). No
#: package module names any of the 337 tracked data files in a whitespace-free
#: code token, and 14 are named inside package sentences, every one a
#: citation: the package cites documents and never opens one by a name.
#: ``tests/`` and ``scripts/`` are the opposite, and the same rule there cuts
#: REAL reads: they plant data paths inside literals WITH spaces that their
#: checkers resolve against the file at runtime -- ``"_audit/_census/jobs.md
#: row 999"`` in ``tests/test_jobs_directions.py`` and a ``path::phrase``
#: citation of ``_audit/_census/network.md`` in
#: ``scripts/check_write_classes.py``. So everywhere else keeps ``code_text``.
#: The package's premise is HELD, not believed: see
#: ``tests/test_impact_gate_selects_data_dependencies.py``, which fails the
#: day a package module names a tracked data file outside a sentence.
SENTENCE_ROOT = "linkedin_server/"

#: From 3.12 the tokenizer splits an f-string into START/MIDDLE/END tokens with
#: the expression's own tokens between; before 3.12 an f-string is ONE STRING
#: token. Absent on the floor, so read with a default -- as
#: ``scripts/py_baseline_lint.py`` reads them, for the same reason.
_FSTRING_START = getattr(tokenize, "FSTRING_START", None)
_FSTRING_END = getattr(tokenize, "FSTRING_END", None)


def _holds_whitespace(value: object) -> bool:
    """Does a literal's VALUE hold whitespace? ``bytes`` are read as Latin-1."""
    if isinstance(value, bytes):
        value = value.decode("latin-1")
    return isinstance(value, str) and any(ch.isspace() for ch in value)


def _expressions_of(joined: ast.JoinedStr) -> list[str]:
    """The source of every expression an f-string holds, format specs included."""
    out: list[str] = []
    for part in joined.values:
        if isinstance(part, ast.FormattedValue):
            out.append(ast.unparse(part.value))
            if isinstance(part.format_spec, ast.JoinedStr):
                out.extend(_expressions_of(part.format_spec))
    return out


def _source_between(
    lines: list[str], start: tuple[int, int], end: tuple[int, int],
) -> str:
    """The source between two TOKENIZER positions: (row, character column)."""
    (row0, col0), (row1, col1) = start, end
    if row0 == row1:
        return lines[row0 - 1][col0:col1]
    return (lines[row0 - 1][col0:] + "".join(lines[row0:row1 - 1])
            + lines[row1 - 1][:col1])


@functools.lru_cache(maxsize=None)
def _piece_verdict(piece: str) -> tuple[bool, list[str]] | None:
    """``(is it a sentence, the expressions it holds)`` for ONE string literal.

    **READ BY THE PARSER, ON THE LITERAL'S OWN TEXT, which is what makes the
    verdict the same on every Python.** The tokenizers disagree about what an
    f-string is -- one STRING token before 3.12, a START..END run of tokens
    from 3.12 -- but both hand over the same text, and ``ast`` reads that text
    identically on both (measured on 3.13 and 3.10 over fifteen shapes,
    escaped braces and nested f-strings included). Reading the 3.12 middle
    tokens instead would not be: ``f"{a}{{b}}c"`` splits there into three
    middles whose positions skip the doubled braces.

    It judges the VALUE: ``ast`` decodes escapes, so ``"\\t"`` holds
    whitespace. A value with whitespace in it is no tracked path -- see
    :func:`without_sentences` -- whatever its source looks like.

    None when the text does not parse as one literal; the caller then keeps
    today's reading of the whole module rather than guess at this one.
    """
    try:
        node = ast.parse(piece, mode="eval").body
    except (SyntaxError, ValueError):
        return None
    if isinstance(node, ast.Constant):
        return _holds_whitespace(node.value), []
    if isinstance(node, ast.JoinedStr):
        sentence = any(isinstance(part, ast.Constant)
                       and _holds_whitespace(part.value)
                       for part in node.values)
        return sentence, _expressions_of(node)
    return None


def _without_sentence_tokens(
    src: str, *, docstrings: bool = True,
) -> list[str] | None:
    """The token strings :func:`without_sentences` joins. None if unknown."""
    kept = _kept_tokens(src, docstrings=docstrings)
    if kept is None:
        return None
    lines = io.StringIO(src).readlines()
    out: list[str] = []
    i = 0
    while i < len(kept):
        tok = kept[i]
        if _FSTRING_START is not None and tok.type == _FSTRING_START:
            # 3.12+: the piece runs to its MATCHING end, nested ones inside.
            depth, j = 1, i + 1
            while j < len(kept) and depth:
                if kept[j].type == _FSTRING_START:
                    depth += 1
                elif kept[j].type == _FSTRING_END:
                    depth -= 1
                j += 1
            if depth:
                return None
            piece = kept[i:j]
            text = _source_between(lines, tok.start, kept[j - 1].end)
        elif tok.type == tokenize.STRING:
            piece, j, text = [tok], i + 1, tok.string
        else:
            out.append(tok.string)
            i += 1
            continue
        verdict = _piece_verdict(text)
        if verdict is None:
            return None
        sentence, expressions = verdict
        if sentence:
            # THE SENTENCE GOES AND ITS EXPRESSIONS STAY. A sentence can be
            # built around a real path -- f"reading {ROOT / 'x.md'} now" --
            # so each expression is read again, by these same rules.
            for expression in expressions:
                inner = _without_sentence_tokens(expression, docstrings=False)
                if inner is None:
                    return None
                out.extend(inner)
        else:
            out.extend(t.string for t in piece)
        i = j
    return out


def without_sentences(src: str) -> str | None:
    """:func:`code_text` of ``src`` with its SENTENCES gone as well. None if unknown.

    **A PATH INSIDE A SENTENCE IS A CITATION, NOT A READ.** That is the rule
    ``code_text`` applies to comments and docstrings, carried to the one
    place prose survives it: a string literal that is a VALUE. In the package
    those values are messages, specs and receipts, and they name the
    documents they rest on. Following one is following a citation: measured
    2026-09-28 at c9277bd, ONE sentence in ``linkedin_server/writes.py`` --
    the ``reversibility_procedure`` of
    ``SANCTIONED_WRITES["linkedin_send_reply"]``, "capture spec C6 in <lane
    L5's record>" -- coupled that record to ``writes.py`` and through its
    importers to 95 test files. The record's plan went from 118 selected
    (132 of 271 files, widened to the full suite) to 23 selected (41 files,
    scoped), and nothing a data file is really read
    by moved: the ledger read through composed ``Path`` segments, the census
    TSV, the fixture named by an f-string and the file a script loaded by path
    select exactly the same test files with and without this rule. Over 51
    data files probed -- the six the tests pin, and every file a literal
    with whitespace in it names anywhere in the tree -- 14 plans shrank (746
    test files in all), none grew, and the floor never moved.

    WHAT IS A SENTENCE. A string literal whose value holds whitespace; for an
    f-string, one whose LITERAL PARTS hold whitespace -- and then only those
    parts go. Its expressions are kept and read again by these same rules, so
    ``f"reading {ROOT / 'x.md'} now"`` still shows ``'x.md'``. The unit is one
    literal PIECE, as ``scripts/py_baseline_lint.py`` counts them, so of
    ``"see " "x.md"`` the second piece stays: a piece with no whitespace in it
    is judged a path, which is the direction a gate may err in.

    WHY WHITESPACE. No tracked path in this repository holds any -- 0 of 913
    at c9277bd, and held by the test file -- so no literal a module opens as a
    tracked path can hold any either. A value with whitespace in it is a
    sentence ABOUT a path, never the path.

    WHERE: :data:`SENTENCE_ROOT` only, and why only there is written beside it.

    **None when ``src`` cannot be separated**: it does not parse or tokenize,
    or one of its literals cannot be read alone. Never ``""``. The caller
    keeps today's reading, ``code_text``, and SAYS SO (:meth:`Corpus.data`):
    a reading that could not be taken may widen a plan and never narrow one.
    """
    kept = _without_sentence_tokens(src)
    if kept is None:
        return None
    return "\n".join(kept)


#: Ways a file can read a WHOLE DIRECTORY. The ancestor-directory rule below
#: fires only for a file that shows one of these, because holding a directory
#: and WALKING it are different claims -- see :func:`data_tokens`.
#:
#: ``walk`` is NOT in this list and the omission is deliberate and measured:
#: a bare ``\bwalk\b`` matched ``ast.walk`` in
#: ``tests/test_a_covered_row_names_the_artifact_that_covers_it.py``, which
#: traverses a syntax tree and no directory at all. It is spelled ``os.walk``
#: here so that the two cannot be confused. A verb list assembled by
#: association rather than by checking what it matches is how a selector
#: quietly becomes a rubber stamp in the generous direction.
_SWEEP_VERBS = re.compile(
    r"\b(?:rglob|glob|iterdir|scandir|listdir)\b|os\.walk|ls-files|ls_files"
)


#: THE LITERAL EVERY DATA PATTERN NEEDS (lane hygiene31, 2026-11-29), keyed by
#: the compiled pattern's source and flags. Every pattern :func:`data_tokens`
#: and ``dynamic_loaders_of`` build is ``<guard> + re.escape(LITERAL) + <guard>``,
#: so a text without LITERAL cannot match it, and ``LITERAL in text`` (a plain
#: substring search, many times faster than ``re``) rules it out first.
#: :func:`_found` checks it, then the pattern itself, so every verdict is
#: unchanged: the literal is a NECESSARY condition, never a sufficient one. A
#: pattern with no entry here is simply searched. Measured before this: in an
#: impact set for twenty staged paths, ``re.search`` was 318,157 calls and
#: about half of the gate's CPU, nearly all of them failing scans of whole files.
_LITERAL_OF: dict[tuple[str, int], str] = {}


def _literal_pattern(prefix: str, literal: str, suffix: str) -> re.Pattern[str]:
    """``re.compile(prefix + re.escape(literal) + suffix)``, its literal recorded."""
    pattern = re.compile(prefix + re.escape(literal) + suffix)
    _LITERAL_OF[(pattern.pattern, pattern.flags)] = literal
    return pattern


def _found(pattern: re.Pattern[str], text: str) -> bool:
    """``pattern.search(text)``, after the cheap test its literal allows."""
    literal = _LITERAL_OF.get((pattern.pattern, pattern.flags))
    if literal is not None and literal not in text:
        return False
    return pattern.search(text) is not None


def _with_literals(patterns: list[re.Pattern[str]]) -> list[tuple[str | None, re.Pattern[str]]]:
    """Each pattern with its literal (None if it has none), looked up ONCE, so a
    loop over every candidate file pays a substring test and no lookup."""
    return [(_LITERAL_OF.get((p.pattern, p.flags)), p) for p in patterns]


def data_tokens(rel_path: str) -> tuple[list[re.Pattern[str]], list[re.Pattern[str]]]:
    """``(file_patterns, directory_patterns)`` matching a CODE reference.

    The two are returned separately because they carry different burdens of
    proof, and the caller applies the second only to a file that demonstrably
    sweeps. See below.

    THE BASENAME IS THE LOAD-BEARING ONE, and that is not laziness. A path
    read at runtime is usually composed -- ``ROOT / "_audit" / "<name>"`` --
    so the repo-relative string appears nowhere in the source. The last
    segment is the only token that survives that composition.

    Bounded on both sides so it stays a reference rather than a coincidence:
    ``jobs.md`` matches ``_census/jobs.md`` and ``"jobs.md"`` but not
    ``subjobs.md``. The left guard deliberately ALLOWS ``/`` and ``"``,
    because a reference is normally preceded by exactly those.

    **THE ANCESTOR DIRECTORIES ARE HERE FOR THE SWEEP READERS**, which are
    otherwise invisible to every rule in this file.
    ``tests/test_a_correction_is_findable_from_the_claim.py`` holds
    ``AUDIT = ROOT / "_audit"`` and walks the tree underneath it, so it reads
    every document in there and NAMES NOT ONE OF THEM. A rule matching only a
    file's own name misses it completely, and it is a real reader: it is the
    test that enforces the corrections vocabulary those documents carry.

    **BUT HOLDING A DIRECTORY IS NOT READING IT, and conflating the two cost
    real precision.** Measured: with the directory token applied to anything
    that merely mentions the folder, an edit to one audit document dragged in
    ``tests/test_no_committed_identity.py`` -- because ``tests/repo_paths.py``
    contains ``Path("_audit") / "_sanitisation_key.json"``. That names the
    folder in order to reach ONE named file inside it, and no edit to a
    different document in that folder can touch it. Same shape as
    ``SERVER = REPO / "linkedin_server" / "server.py"``.

    So the directory patterns come back separately and the caller fires them
    only at a file that also shows a SWEEP VERB. The narrowing is sound
    because it touches only this one token class: a file that names the actual
    changed file, or its full path, still couples through the patterns above
    regardless of whether it sweeps.
    """
    rel_path = _rel(rel_path)
    parts = rel_path.split("/")
    base = parts[-1]
    files = [
        _literal_pattern("", rel_path, ""),
        _literal_pattern("", rel_path.replace("/", "\\"), ""),
    ]
    if base and base != rel_path:
        files.append(
            _literal_pattern(r"(?<![A-Za-z0-9_.-])", base, r"(?![A-Za-z0-9])")
        )
    # Each ancestor directory, as a QUOTED segment. Quoted, because after the
    # prose strip a bare identifier is a variable and a quoted one is a path
    # segment, and only the second is evidence that this file addresses that
    # directory at all.
    dirs: list[re.Pattern[str]] = []
    for depth in range(1, len(parts)):
        segment = parts[depth - 1]
        if not segment:
            continue
        dirs.append(_literal_pattern(r"[\"']", segment, r"[\"']"))
        if depth > 1:
            joined = "/".join(parts[:depth])
            dirs.append(_literal_pattern(r"[\"']", joined, r"[\"']"))
    return files, dirs


#: The shortest literal run that may anchor a composed-name pattern. Below
#: this, the pattern stops being about a filename: ``f"{a}-{b}"`` has a
#: one-character anchor and would fullmatch any hyphenated basename in the
#: tree. Three is the length of the shortest extension this repository stores
#: data under (``.md``, ``.py``), which is what the anchor is nearly always
#: made of.
_MIN_LITERAL_ANCHOR = 3

#: A hole in a composed name may not cross a path separator. ``f"{x}.html"``
#: names ONE segment, and a hole that could swallow ``/`` would let that
#: pattern fullmatch a whole repo-relative path and couple the file to every
#: html anywhere in the tree.
_HOLE = r"[^/\\]*"


def _string_shape(node: ast.AST) -> list[str | None] | None:
    """Flatten a name-building expression into literal parts and holes.

    ``None`` entries are the holes. Returns ``None`` when the node is not a
    string-building expression at all, which is most nodes.

    TWO SHAPES, because those are the two this repository uses to build the
    last segment of a path: an f-string, and a ``+`` chain with a literal on
    one side. Both were found by walking the syntax of every file in ``tests/``,
    ``scripts/`` and ``linkedin_server/`` -- 38 such sites in 24 files. A grep
    for the same thing found 11, which is the undercount this rule exists to
    stop trusting -- see ``_audit/2026-09-21-the-gate-that-waves-data-through.md``.
    """
    if isinstance(node, ast.JoinedStr):
        parts: list[str | None] = []
        for value in node.values:
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                parts.append(value.value)
            else:
                parts.append(None)
        return parts
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _string_shape(node.left)
        right = _string_shape(node.right)
        if left is None:
            left = ([node.left.value]
                    if (isinstance(node.left, ast.Constant)
                        and isinstance(node.left.value, str))
                    else [None])
        if right is None:
            right = ([node.right.value]
                     if (isinstance(node.right, ast.Constant)
                         and isinstance(node.right.value, str))
                     else [None])
        joined = left + right
        if all(part is None for part in joined):
            return None
        return joined
    return None


@dataclass(frozen=True)
class Composed:
    """What a file's syntax says about the names it builds at runtime.

    ``patterns`` are the shapes; ``literals`` are every non-docstring string
    constant in the file, which is how the shapes are told apart from one
    another. Both are needed, and separately -- see :func:`composed_verdict`.
    """

    patterns: tuple[re.Pattern[str], ...]
    literals: frozenset[str]


def composed_name_patterns(source: str) -> Composed | None:
    """Patterns for the names this source builds at RUNTIME. None if unknown.

    **THE TOKEN THE BASENAME RULE RELIES ON IS THE ONE SHAPE THIS REPOSITORY
    ROUTINELY DESTROYS.** ``data_tokens`` matches the last path segment because
    it is what survives ``ROOT / "_audit" / "<name>"``. It does not survive
    ``FIXTURES / f"{fixture}.html"``, where the segment ITSELF is assembled --
    and the assembled form is how 38 sites in 24 files build the last segment
    of a path, 11 of them in fixture readers.
    ``tests/test_free_read_panels.py`` holds
    ``HYDRATED = "job_detail_hydrated"`` and reads that fixture at eleven call
    sites through that one constant; before this function existed, the
    analyser's selection for ``tests/fixtures/job_detail_hydrated.html`` was
    twenty-two test files and that one was not among them.

    **AN F-STRING IS A PATTERN, SO READ IT AS ONE.** ``f"{fixture}.html"``
    becomes ``([^/\\\\]*)\\.html`` and ``f"jobs_tracker_{which}"`` becomes
    ``jobs_tracker_([^/\\\\]*)``, matched with ``fullmatch`` so the anchors
    do not need writing. The second is the only handle that exists on
    ``tests/test_tracker_readiness.py:170``, where the stem is composed a
    SECOND time before the extension is added.

    **AND THE ANCHOR FLOOR IS WHAT KEEPS IT A COUPLING.** A pattern whose
    longest literal is shorter than :data:`_MIN_LITERAL_ANCHOR` is discarded,
    because ``f"{a}-{b}"`` fullmatches a great many basenames and means
    nothing about any of them. The caller adds a second, independent
    requirement -- that the file also names an ANCESTOR DIRECTORY of the
    changed path as a quoted segment -- for the same reason the directory
    rule already requires a sweep verb: a token class this generous needs
    structural evidence beside it or it becomes a rubber stamp.

    Returns None when the source cannot be parsed, and the caller widens on
    None as it does everywhere else in this module.
    """
    try:
        tree = _module_tree(source)
    except (SyntaxError, ValueError):
        return None
    # DOCSTRINGS ARE EXCLUDED FROM THE LITERAL SET, and the reason is that the
    # set is used to NARROW. A prose mention is not an enumeration, and
    # letting one block a coupling would make an essay load-bearing -- the
    # exact distinction ``code_text`` was written for, applied to a different
    # token.
    prose: set[int] = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)):
            prose.add(id(node.value))
    out: list[re.Pattern[str]] = []
    seen: set[str] = set()
    literals: set[str] = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                and id(node) not in prose):
            literals.add(node.value)
        shape = _string_shape(node)
        if not shape:
            continue
        if not any(part is not None and len(part) >= _MIN_LITERAL_ANCHOR
                   for part in shape):
            continue
        # THE HOLES ARE CAPTURED, because the caller needs to read what fell
        # into them -- a pattern that merely matches says a great deal less
        # than a pattern that matches with a hole this file demonstrably
        # fills.
        body = "".join("(" + _HOLE + ")" if part is None else re.escape(part)
                       for part in shape)
        if body in seen:
            continue
        seen.add(body)
        try:
            out.append(re.compile(body))
        except re.error:
            continue
    return Composed(patterns=tuple(out), literals=frozenset(literals))


#: The three verdicts :func:`composed_verdict` can return. They are kept
#: distinct rather than collapsed to a boolean because the REPORT says which
#: one fired, and a plan the reader cannot audit is a plan nobody should
#: trust.
_COMPOSED_EXACT = "exact"
_COMPOSED_SHAPE = "shape"
_COMPOSED_NO = None


def composed_verdict(comp: Composed, targets: list[str]) -> tuple[str, str] | None:
    """``(verdict, pattern)`` for a file against one changed path, or None.

    **TWO TIERS, AND THE SECOND ONE IS THE HONEST ONE.**

    ``f"{fixture}.html"`` fullmatches every html basename in the tree. Coupling
    on that alone is safe but not a selection: measured on this repository it
    added the same seven test files to EVERY fixture change, which is a floor
    wearing a selector's clothes. So the shape is tested against what the file
    actually holds:

    ``EXACT`` -- the pattern matches AND every hole is filled by a string
    literal this file contains. ``tests/test_free_read_panels.py`` holds
    ``HYDRATED = "job_detail_hydrated"`` and composes ``f"{HYDRATED}.html"``;
    the hole is filled by a literal three lines up, so that is not a shape
    coincidence, it is the name.

    ``SHAPE`` -- the pattern matches, no literal fills the hole, AND the file
    contains NO literal that fills this pattern's holes for anything. That is
    the "I cannot tell" case: the names come from somewhere this analyser
    cannot see, so it couples. Widening on unknown, as everywhere else here.

    ``None`` -- the pattern matches, and the file DOES enumerate names of this
    shape as literals, and this is not one of them. That is the only narrowing
    in this function and it is bounded: a file that sweeps its directory was
    already coupled by the branch above this one, so by the time control
    reaches here the file does not glob -- its names are the ones it names.
    """
    fallback: str | None = None
    for pat in comp.patterns:
        for target in targets:
            match = pat.fullmatch(target)
            if match is None:
                continue
            holes = list(match.groups())
            if holes and all(h and h in comp.literals for h in holes):
                return _COMPOSED_EXACT, pat.pattern
            enumerated = any(
                lit != target
                and (m := pat.fullmatch(lit)) is not None
                and all(m.groups())
                for lit in comp.literals
            )
            if not enumerated and fallback is None:
                fallback = pat.pattern
    if fallback is not None:
        return _COMPOSED_SHAPE, fallback
    return _COMPOSED_NO


def composed_targets(rel_path: str) -> list[str]:
    """The strings a composed-name pattern is tested against, for one path.

    THREE, and each earns its place: the BASENAME for ``f"{x}.html"``, the
    STEM for a name that is composed before its extension is appended, and the
    whole repo-relative PATH for a literal that carries a directory --
    ``f"_audit/{name}.md"``. Testing only the first would have missed
    ``tests/test_tracker_readiness.py``, which is the case that made the stem
    necessary.
    """
    rel_path = _rel(rel_path)
    base = rel_path.rsplit("/", 1)[-1]
    stem = base.rsplit(".", 1)[0] if "." in base else base
    return [base, stem, rel_path]


def _head_sha() -> str | None:
    """This checkout's short HEAD, or None. NEVER ``""``.

    None because the caller PRINTS this: an empty string would render as a
    blank where a commit should be, which reads as "current" to a skimming
    eye. The absence has to be sayable.
    """
    try:
        proc = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                              cwd=REPO, capture_output=True, text=True,
                              encoding="utf-8")
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def read_map() -> dict | None:
    """The observed read map, or None when there is not one. NEVER ``{}``.

    None and an empty map are different findings and this repository has been
    bitten by collapsing that distinction three times in two days. A caller
    that gets None must SAY the map is missing; a caller that gets an empty
    one has been told the recording found nothing, which is a claim.
    """
    try:
        payload = json.loads(_READ_MAP_CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict) or "edges" not in payload:
        return None
    return payload


def observed_readers(paths: list[str]) -> tuple[dict[str, list[str]], dict | None]:
    """``(test file -> the changed paths it was SEEN reading, stamp)``.

    **THIS IS THE ONLY RULE HERE THAT IS NOT A GUESS, AND IT IS ALSO THE ONLY
    ONE THAT CAN GO STALE.** Both halves matter, so both are reported: the
    caller prints when the recording was taken and at which commit, beside a
    plan that also contains the static rules' answers.

    It is ADDITIVE and that is a law, not a default. A test written since the
    recording is simply absent from it, and reading absence as "nothing reads
    this file" would be the very defect the gate exists to refuse, rebuilt
    inside the gate out of a cache. So the map may only ever ADD test files to
    a plan the static rules already produced.
    """
    payload = read_map()
    if payload is None:
        return {}, None
    wanted = {_rel(p) for p in paths}
    out: dict[str, list[str]] = {}
    for test_file, read_paths in payload.get("edges", {}).items():
        if not is_test_target(test_file) or not (REPO / test_file).exists():
            continue
        hit = sorted(wanted.intersection(read_paths))
        if hit:
            out[test_file] = hit
    return out, payload


def import_names(rel_path: str) -> set[str]:
    """The dotted names under which a staged ``.py`` file can be imported.

    ``scripts/`` gets a BARE name as well as a dotted one because test files
    reach it by ``sys.path.insert(0, str(ROOT / "scripts"))`` and then a plain
    ``import build_blocker_map``. That is precisely the hop the census case
    needs, and a dotted-only index would miss it.
    """
    rel_path = _rel(rel_path)
    if not rel_path.endswith(".py"):
        return set()
    parts = rel_path[:-3].split("/")
    names = {".".join(parts)}
    if parts[0] in ("scripts", "tests"):
        # Both are put on sys.path by files in this repo, so the bare module
        # name is a real import target.
        names.add(parts[-1])
    if parts[-1] == "__init__":
        names.add(".".join(parts[:-1]))
    return {n for n in names if n}


# --------------------------------------------------------------------------
# The import index, built by parsing rather than grepping.
# --------------------------------------------------------------------------

def _imports_of(path: Path) -> set[str] | None:
    """Every dotted module name a file imports, off the AST. None if unknown.

    ``from linkedin_server import readonly`` yields BOTH ``linkedin_server``
    and ``linkedin_server.readonly``, because the alias in a ``from X import
    Y`` may be a submodule and the syntax alone cannot say which. Recording
    both over-couples slightly and under-couples never, which is the correct
    direction of error for a gate.

    **UNREADABLE OR UNPARSEABLE RETURNS None, NOT AN EMPTY SET.** An empty set
    says "this file imports nothing", which is an answer; failing to read the
    file is the ABSENCE of an answer, and collapsing the two would let an I/O
    error quietly drop a candidate out of the plan. The caller widens on None.
    """
    try:
        src = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    return _imports_in(src)


def _imports_in(src: str) -> set[str] | None:
    """:func:`_imports_of` on source text. None if it does not parse.

    WALKS STATEMENTS ONLY (lane hygiene31, 2026-11-29). ``ast.walk`` visited every
    node of every candidate file, expressions included, to find the few that can
    be imports: 2.1 million visits for one plan, the largest Python-level cost the
    profile showed. Following only :data:`_STATEMENT_LISTS` reaches every import a
    full walk reaches, because an import can only be a statement.
    ``tests/test_impact_gate_plans_fast_and_aloud.py`` compares the two readings on
    every python file in the repository.
    """
    try:
        tree = _module_tree(src)
    except (SyntaxError, ValueError):
        return None
    names: set[str] = set()
    for node in _statements(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name)
                names.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level:  # relative import; not used across these roots
                continue
            if node.module:
                names.add(node.module)
                names.add(node.module.split(".")[0])
                for alias in node.names:
                    names.add(f"{node.module}.{alias.name}")
    return names


def candidate_files() -> list[str]:
    """Every python file that can participate in a coupling, repo-relative."""
    out: list[str] = []
    for directory, prefix in (
        (TESTS_DIR, "tests/"),
        (SCRIPTS_DIR, "scripts/"),
        (PACKAGE_DIR, "linkedin_server/"),
    ):
        if directory.is_dir():
            out.extend(prefix + p.name for p in sorted(directory.glob("*.py")))
    return out


class Corpus:
    """The python files, read once and analysed only where it matters.

    THE LATENCY ARGUMENT APPLIES TO THE ANALYSER TOO, and it nearly did not.
    Stripping prose from all ~400 python files costs a tokenize and an AST
    parse each: 5.2s measured, against roughly 3s for the tests the census
    case actually needs to run. **An analyser that costs more than the suite
    it scopes has moved the latency rather than removed it** -- the same
    O(suite) shape this module exists to escape, wearing the costume of the
    fix.

    So the expensive readings are LAZY and guarded by a cheap, SOUND reject: a
    match in stripped source is necessarily a match in raw source, and a file
    that imports ``X`` necessarily contains the substring ``X``. Raw text
    rules out almost everything for the price of a read; only the survivors
    are parsed. Soundness is what makes it a filter rather than a narrowing --
    it can only produce FALSE candidates for the oracle to reject, never hide
    a true one.
    """

    def __init__(self) -> None:
        self.files = candidate_files()
        self._raw: dict[str, str | None] = {}
        self._code: dict[str, str | None] = {}
        self._imports: dict[str, set[str] | None] = {}
        self._composed: dict[str, "Composed | None"] = {}
        #: :meth:`data`'s readings, and the package modules whose sentences it
        #: could not separate -- kept so the report can SAY a module was read
        #: whole, rather than let a fallback pass as a reading.
        self._data: dict[str, str | None] = {}
        self.unseparated: set[str] = set()
        #: The corpus-wide floor, memoised -- it takes no input from the diff,
        #: so deriving it twice in one run is pure cost.
        self.floor: list[tuple[str, str]] | None = None

    def raw(self, rel: str) -> str | None:
        """Raw source, or None if it could not be read. NEVER ``""``."""
        if rel not in self._raw:
            try:
                self._raw[rel] = (REPO / rel).read_text(
                    encoding="utf-8", errors="replace")
            except OSError:
                self._raw[rel] = None
        return self._raw[rel]

    def prefetch(self) -> None:
        """Read every candidate file now, on a few threads.

        Every candidate's raw text is read anyway: the data rule's raw-text test
        reads each of them for each staged path. On this box's disk a cold first
        read costs about 20 ms a file, so reading them one after another made a
        cold plan wait out several hundred seeks in a row. Several reads in flight
        let the disk order them. The text kept is exactly what :meth:`raw` keeps,
        a failed read included (None).
        """
        todo = [rel for rel in self.files if rel not in self._raw]

        def read(rel: str) -> tuple[str, str | None]:
            try:
                return rel, (REPO / rel).read_text(encoding="utf-8", errors="replace")
            except OSError:
                return rel, None

        with ThreadPoolExecutor(max_workers=8) as pool:
            for rel, text in pool.map(read, todo):
                self._raw[rel] = text

    def code(self, rel: str) -> str | None:
        if rel not in self._code:
            raw = self.raw(rel)
            self._code[rel] = None if raw is None else code_text_of(raw)
        return self._code[rel]

    def data(self, rel: str) -> str | None:
        """The text a DATA READ is matched against. None = could not be read.

        :func:`code_text` everywhere but :data:`SENTENCE_ROOT`, where
        :func:`without_sentences` takes the sentences out as well. A package
        module whose sentences cannot be separated keeps today's reading, its
        whole ``code_text``, and joins :attr:`unseparated`: a fallback may
        widen a plan, and it may never pass silently as a reading.
        """
        if rel not in self._data:
            text: str | None = None
            if rel.startswith(SENTENCE_ROOT):
                raw = self.raw(rel)
                if raw is not None:
                    text = without_sentences(raw)
                    if text is None:
                        self.unseparated.add(rel)
            self._data[rel] = text if text is not None else self.code(rel)
        return self._data[rel]

    def imports(self, rel: str) -> set[str] | None:
        if rel not in self._imports:
            raw = self.raw(rel)
            self._imports[rel] = None if raw is None else _imports_in(raw)
        return self._imports[rel]

    def composed(self, rel: str) -> "Composed | None":
        """Runtime-composed name patterns. None = could not be read or parsed.

        Memoised for the reason every reading here is: this is an AST parse,
        and the analyser paying more than the tests it scopes is the failure
        mode this module was built to escape. It is also LAZY at the call
        site -- only files that already passed the directory prefilter are
        ever parsed for it.
        """
        if rel not in self._composed:
            raw = self.raw(rel)
            self._composed[rel] = (None if raw is None
                                   else composed_name_patterns(raw))
        return self._composed[rel]


def is_test_target(rel: str) -> bool:
    """Is this a file pytest would actually run?

    ``tests/conftest.py``, ``tests/leakwalk.py`` and ``tests/repo_paths.py``
    live in ``tests/`` and are NOT targets -- they are helpers other tests
    import. Handing one to pytest collects nothing, so a plan that contains
    one is a plan that silently checks less than its own file count claims.
    They stay in the graph as things to expand THROUGH, which is what they
    are.
    """
    return rel.startswith("tests/") and rel.rsplit("/", 1)[-1].startswith("test_")


def test_files_on_disk() -> list[str]:
    """``tests/test_*.py``. The exact, free denominator."""
    if not TESTS_DIR.is_dir():
        return []
    return ["tests/" + p.name for p in sorted(TESTS_DIR.glob("test_*.py"))]


# --------------------------------------------------------------------------
# The impact set.
# --------------------------------------------------------------------------

#: A test is CORPUS-WIDE when its file enumeration takes no input from the
#: diff: it walks the tracked set, or the repository root, or two or more
#: top-level source folders. Such a test is coupled to EVERYTHING and
#: therefore to nothing in particular, so no name-based or import-based
#: analysis will ever select it -- and these are exactly the guards whose
#: silence is most expensive, because one of them is the identity gate's test
#: half.
_TOPLEVEL_FOLDERS = ("scripts", "linkedin_server", "tests", "_audit")
_TRACKED_SET = re.compile(r"ls-files|ls_files")
_ROOT_WALK = re.compile(r"(?:REPO|_ROOT|ROOT)\s*\.\s*rglob")

#: CORPUS-WIDE BY WHAT THEIR SCRIPTS READ, which the detectors below cannot see
#: -- declared, each with the measured reason, and held so a declaration can
#: never outlive the blind spot that made it necessary
#: (``tests/test_impact_gate_selects_data_dependencies.py``: every entry must
#: exist, and none may be one the derivation already finds).
#:
#: WHY NOT WIDEN THE DERIVATION INSTEAD, measured 2026-09-24: applying the same
#: three detectors to every script a test names or imports adds EIGHT files,
#: one of them ``tests/test_sdui_surfaces_fixture.py`` at 716 s of test time,
#: pulled in by a HELPER it imports from the identity sweep script rather than
#: by the sweep. The floor runs on every gate; a rule that cannot tell a sweep
#: from a helper import would have made every gate twelve minutes longer. And it
#: would still miss the census entry below, whose enumeration is a fixed slice
#: table two imports away.
ALWAYS_RUN_DECLARED: dict[str, str] = {
    "tests/test_the_package_compiles_on_its_oldest_python.py": (
        "its script, scripts/py_baseline_lint.py, enumerates every tracked .py "
        "(git ls-files) and parses each under the floor's rules, so an edit "
        "anywhere can break it; CI went red on 603f4d3 with no selection "
        "having run it"
    ),
    "tests/test_gap_rows_on_refused_addresses.py": (
        "its script reads EVERY census slice (count_census_states' slice "
        "table) and the read boundary, so any census edit can move its pin; "
        "it moved twice unselected, 55 -> 60 on 603f4d3 and 60 -> 70 at lane "
        "Y2's merge"
    ),
    "tests/test_a_literal_repeats_no_member.py": (
        "it parses EVERY committable .py (committable_files, imported from the "
        "credential sweep, which runs git ls-files), so a set or dict literal "
        "written anywhere can trip it while this file imports nothing the "
        "change touches; declared the day it was written, 2026-09-28 (lane L5)"
    ),
}


def always_run_files(corpus: "Corpus") -> list[tuple[str, str]]:
    """``(path, why)`` for every corpus-wide sweep. DERIVED, never listed.

    **THIS CATEGORY EXISTS BECAUSE A SIBLING WAVE SHIPPED RED TWICE IN ONE
    DAY WITHOUT IT.** Its own diagnosis, 2026-09-20: *"a local selection that
    ran the files I touched and their neighbours and missed guards whose
    names connect to nothing I was working on --
    ``test_page_text_is_never_printed.py``, ``test_no_committed_identity.py``."*

    That is not a coupling bug and widening the coupling rules cannot fix it.
    ``test_no_committed_identity.py`` sweeps every tracked file INCLUDING
    ``.md`` and ``.tsv``, so a census edit can trip it -- while the file names
    no census document and imports no module, which is precisely why an
    impact analysis cannot see it. The relationship is real and maximal; it
    is the ANALYSIS that has no handle on it.

    So these run unconditionally, and the cost is the argument for it: 13
    files, 1797 tests, 25.6s (measured 2026-09-20, ``-n auto``). Omitting
    them to save that is how a fast gate ships a real name into published
    history, and a name in served history is the least reversible thing this
    repository can do.

    DERIVED RATHER THAN LISTED, for the reason the boundary gate already
    gives about its own coupling: a hand-written pair is correct for the
    instance that produced it and blind to the next one. The two proven
    members are pinned by a control in
    ``tests/test_impact_gate_selects_data_dependencies.py``, which FAILS if
    this detector ever stops finding them -- so the derivation is checked
    rather than believed.
    """
    if corpus.floor is not None:
        return corpus.floor
    out: list[tuple[str, str]] = []
    for rel in test_files_on_disk():
        # SOUND PREFILTER, same trick as everywhere else in this module: each
        # condition below implies its own weakened form over RAW source, so a
        # file failing all three weakened forms cannot satisfy any strict one,
        # and the expensive prose strip is skipped for it.
        raw = corpus.raw(rel)
        if raw is not None:
            folders_raw = sum(
                1 for f in _TOPLEVEL_FOLDERS
                if re.search(r"[\"']" + f + r"[\"']", raw)
            )
            if not (_TRACKED_SET.search(raw)
                    or _ROOT_WALK.search(raw)
                    or (_SWEEP_VERBS.search(raw) and folders_raw >= 2)):
                continue
        code = corpus.code(rel)
        if code is None:
            # Unreadable: cannot rule it out, so it joins the floor. Widening
            # on an unknown, as everywhere else in this module.
            out.append((rel, "UNREADABLE, treated as corpus-wide"))
            continue
        why: list[str] = []
        if _TRACKED_SET.search(code):
            why.append("enumerates the tracked file set")
        if _ROOT_WALK.search(code):
            why.append("walks the repository root")
        if _SWEEP_VERBS.search(code):
            folders = [f for f in _TOPLEVEL_FOLDERS
                       if re.search(r"[\"']" + f + r"[\"']", code)]
            if len(folders) >= 2:
                why.append("sweeps " + " + ".join(folders))
        if why:
            out.append((rel, "; ".join(why)))
    derived = {rel for rel, _why in out}
    for rel, reason in ALWAYS_RUN_DECLARED.items():
        if rel not in derived and (REPO / rel).exists():
            out.append((rel, "DECLARED: " + reason))
    corpus.floor = out
    return out


@dataclass(frozen=True)
class Pairing:
    """One corpus-wide SWEEP and the script that answers it on the change.

    The unit is a SWEEP, not a file, and that distinction is the whole design.
    ``tests/test_no_committed_identity.py`` is 18.0s and MIXED: 546
    parametrised per-file shape cases, a control that shells the exact-value
    sweep over the whole tree, a genuinely SET-SHAPED cross-file pairing test,
    and forty small controls. Substituting the FILE would move the set-shaped
    half and every control to CI as collateral. Substituting the two SWEEPS
    leaves the file in the plan with ``--deselect`` and moves nothing else.
    """

    #: The pytest node id whose whole-tree enumeration the script replaces.
    #: Deselecting the bare name of a parametrised test removes the whole
    #: group, which is what makes this cheap to express.
    node: str
    #: The incremental script. Contract: 0 clean, 1 refused, anything else
    #: CANNOT ANSWER -- and see ``fails_open_token``.
    script: str
    #: A literal this script prints when it has DECLINED to check rather than
    #: checked and found nothing. ``pre_commit_identity_gate.py`` exits 0 and
    #: says ALLOWING when its gitignored wordlist is absent, which is a
    #: documented deliberate fail-open, and a fail-open is not an answer. A
    #: sibling that says this word gets its sweep restored to the plan.
    fails_open_token: str | None = None


#: **THE PAIRING REGISTER: corpus-wide sweep -> the script that checks THE SAME
#: PROPERTY on the change set instead of on the tree.**
#:
#: A corpus-wide guard is expensive because its denominator is the corpus. Some
#: of them do not need that denominator to be useful LOCALLY, because the
#: property is PER-FILE: "no committable file carries X" is preserved by
#: checking only the files this commit writes, PROVIDED it already held on the
#: tree they are landing on.
#:
#: **THAT PROVISO IS A BASE CASE AND IT IS NOT OPTIONAL.** A paired sweep is an
#: INDUCTION STEP. Its base case is the WHOLE-TREE form, which is not deleted
#: and does not move: it stays in ``tests/`` and runs on every push, on three
#: platforms, in ``.github/workflows/ci.yml``. Local gets the fast signal; CI
#: remains the certifier. Nothing local guarantees the previous tree was clean
#: -- a ``--no-verify`` commit, a guard disarmed in a worktree, a merge from a
#: branch that never ran it -- so a reader who deletes a swept guard because
#: its paired script is green has removed the base case from an induction and
#: will not find out until it matters.
#:
#:     base case        the whole-tree sweep, in CI, on every push
#:     induction step   the script below, locally, on every commit
#:
#: A pair is admitted only when BOTH halves exist and the fast half has been
#: SHOWN FAILING on content the slow half catches -- see
#: ``tests/test_staged_identity_shapes.py``, which plants three shapes at
#: runtime in a throwaway repository and asserts both halves see each one. A
#: fast check that has never been seen red certifies nothing, and a register
#: of such checks manufactures confidence at scale.
#:
#: WHAT IS NOT IN HERE IS ALSO A RESULT. A sweep whose property is about the
#: SET -- a uniqueness, a total, a pairing between two files, an inventory that
#: must match exactly -- cannot be answered from staged content, because
#: staging file A can break an invariant about (A, B) where B was never
#: staged. Those stay whole-tree and stay in the floor. They are named in
#: ``_audit/2026-09-20-the-flat-gate.md`` with the reason, rather than worked
#: around.
_INCREMENTAL_SIBLINGS: dict[str, tuple[Pairing, ...]] = {
    # BOTH parametrised families come off ONE script: each is a per-file rule
    # over the same 170-file glob, and the script answers both in one pass. Two
    # entries rather than one because the unit of substitution is a SWEEP -- the
    # file's other 31 cases, including its own shown-failing controls, keep
    # running here.
    "tests/test_navigation_is_never_derived.py": (
        Pairing(
            node="tests/test_navigation_is_never_derived.py"
                 "::test_no_navigation_is_aimed_at_a_url_the_browser_chose",
            script="scripts/staged_navigation_guard.py",
        ),
        Pairing(
            node="tests/test_navigation_is_never_derived.py"
                 "::test_no_navigation_derived_value_reaches_an_output_sink",
            script="scripts/staged_navigation_guard.py",
        ),
    ),
    "tests/test_no_committed_identity.py": (
        # The SHAPE sweep: one assertion parametrised over 545 committable
        # files. 17,996 ms for the file whole; 446 ms for the change set.
        Pairing(
            node="tests/test_no_committed_identity.py"
                 "::test_no_tracked_file_carries_a_real_identifier",
            script="scripts/staged_identity_shapes.py",
        ),
        # The EXACT-VALUE sweep, hiding inside a control that shells
        # scripts/sweep_tracked_for_identity.py over the whole tree: 7,820 ms
        # of the file's time in one test. **ITS INCREMENTAL HALF ALREADY
        # EXISTED** -- scripts/pre_commit_identity_gate.py, 208 ms, shipped as
        # a git hook and never joined up to the gate. This line is the join.
        Pairing(
            node="tests/test_no_committed_identity.py"
                 "::test_the_exact_value_sweep_actually_runs",
            script="scripts/pre_commit_identity_gate.py",
            fails_open_token="ALLOWING",
        ),
    ),
}

_SIBLING_CLEAN, _SIBLING_REFUSED = 0, 1


def pairings_for(floor: list[str]) -> list[Pairing]:
    """Every registered pairing whose sweep is in this run's floor.

    A pairing whose SCRIPT is missing from disk is skipped, so the sweep stays
    in the plan. A register entry that silently dropped a guard because
    somebody renamed a file would be this repository's own "check that cannot
    fail", with the check missing altogether.
    """
    out: list[Pairing] = []
    for rel in floor:
        for pair in _INCREMENTAL_SIBLINGS.get(rel, ()):
            if (REPO / pair.script).exists():
                out.append(pair)
            else:
                print(f"impact-gate: {pair.script} is registered as the fast "
                      f"half of {pair.node} and is NOT ON DISK. Keeping the "
                      "whole-tree sweep.", file=sys.stderr)
    return out


def run_siblings(
    pairings: list[Pairing],
) -> tuple[list[tuple[Pairing, str]], list[Pairing], list[Pairing], float]:
    """``(refusals, answered, fell_back, seconds)``.

    ``fell_back`` are the pairings whose script could not answer -- a bad exit
    code, or a documented fail-open. Their sweeps go back in the pytest plan,
    which is the entire reason a third outcome exists. Every other gate in this
    repository fails OPEN because there is nowhere better to fail to; a paired
    sweep HAS somewhere better, so it fails to the SLOW PATH.
    """
    refusals: list[tuple[Pairing, str]] = []
    answered: list[Pairing] = []
    fell_back: list[Pairing] = []
    started = time.monotonic()
    # ONE RUN PER SCRIPT, NOT PER SWEEP. A script can answer several sweeps --
    # the navigation one answers two -- and running it twice would pay its
    # interpreter twice to compute the same verdict, which is the cost this
    # whole mechanism exists to remove.
    verdicts: dict[str, tuple[int, str]] = {}
    for pair in pairings:
        if pair.script not in verdicts:
            proc = subprocess.run(
                [str(PYTHON), str(REPO / pair.script)],
                cwd=REPO, capture_output=True, text=True,
                encoding="utf-8", errors="replace",
            )
            verdicts[pair.script] = (
                proc.returncode, (proc.stderr or "") + (proc.stdout or ""))
        code, output = verdicts[pair.script]
        if code == _SIBLING_REFUSED:
            refusals.append((pair, output))
        elif code != _SIBLING_CLEAN:
            fell_back.append(pair)
            print(f"impact-gate: {pair.script} could not answer (exit "
                  f"{code}); RESTORING its whole-tree sweep.",
                  file=sys.stderr)
            for line in output.strip().splitlines()[:4]:
                print("      " + line, file=sys.stderr)
        elif pair.fails_open_token and pair.fails_open_token in output:
            # EXIT 0 IS NOT ALWAYS AN ANSWER. This one declined.
            fell_back.append(pair)
            print(f"impact-gate: {pair.script} exited 0 but FAILED OPEN "
                  f"(said {pair.fails_open_token!r}), which is a decline, not "
                  "a clean answer; RESTORING its whole-tree sweep.",
                  file=sys.stderr)
        else:
            answered.append(pair)
    return refusals, answered, fell_back, time.monotonic() - started


@dataclass
class Impact:
    """What a change can reach, and the trail that says how it got there.

    ``selected`` and ``always_run`` are kept APART on purpose. Merging them
    would make the union non-empty on every invocation, and the loud-empty
    law -- an empty selection must never read as a pass -- would be silently
    satisfied by the floor for the rest of this gate's life. The floor is a
    guarantee about the corpus; it is not evidence that the analyser worked.
    """

    #: Coupled to the diff by name, import, constant or data path.
    selected: list[str] = field(default_factory=list)
    #: The corpus-wide floor, which takes no input from the diff at all.
    always_run: list[str] = field(default_factory=list)
    #: ``(from, to, why)`` -- the provenance, so the report can EXPLAIN itself
    #: rather than assert a set. A selector nobody can audit is a selector
    #: nobody should trust.
    edges: list[tuple[str, str, str]] = field(default_factory=list)
    #: Staged paths that force the full suite, each with its reason.
    triggers: list[tuple[str, str]] = field(default_factory=list)
    #: The observed read map's stamp, or None when there is no map on disk.
    #: None is REPORTED, never treated as an empty recording.
    read_map_stamp: dict | None = None
    #: How many test files the observed map added that no static rule found.
    observed_only: int = 0
    #: Package modules read WHOLE because their sentences could not be
    #: separated from their code (:meth:`Corpus.data`). Empty is the normal
    #: case; anything here is REPORTED, because a fallback is not a reading.
    unseparated: list[str] = field(default_factory=list)

    @property
    def test_files(self) -> list[str]:
        """Everything that will actually be handed to pytest."""
        return sorted(set(self.selected) | set(self.always_run))

    def explain(self, target: str) -> list[str]:
        return [f"{a} -> {b} ({why})" for a, b, why in self.edges if b == target]


def impact_set(
    paths: list[str],
    *,
    data_coupling: bool = True,
    composed_coupling: bool = True,
    observed_coupling: bool = True,
    import_coupling: bool = True,
    constant_coupling: bool = True,
    always_run: bool = True,
    sentences_are_prose: bool = True,
    max_hops: int = 4,
) -> Impact:
    """Test files a change to ``paths`` can break.

    The keyword switches exist so a CONTROL can turn one rule OFF and watch
    the selector stop finding what it must find. A check that cannot be shown
    failing certifies nothing, and a selector whose rules cannot be disarmed
    individually cannot be shown failing at all. See
    ``tests/test_impact_gate_selects_data_dependencies.py``, which asserts
    both arms for each of them.

    ``sentences_are_prose`` is the one switch that NARROWS rather than finds.
    On, a sentence in a package module is a citation
    (:func:`without_sentences`); off, it couples again, as every sentence did
    before 2026-09-28. Its control is lane L5's record: 118 selected with it
    off, 23 with it on, and the four real reads that file pins unmoved.
    """
    impact = Impact()
    paths = [_rel(p) for p in paths]

    for rel in paths:
        if rel in _GLOBAL_TRIGGERS:
            impact.triggers.append(
                (rel, "changes runner-wide behaviour no name can express")
            )

    corpus = Corpus()
    _phase("reading the python files", f"{len(corpus.files)} candidates")
    corpus.prefetch()
    candidates = corpus.files

    found: set[str] = set()
    frontier: list[str] = []
    seen: set[str] = set(paths)

    def reached(source: str, rel: str, why: str, nxt: list[str]) -> None:
        impact.edges.append((source, rel, why))
        if is_test_target(rel):
            found.add(rel)
        elif rel not in seen:
            seen.add(rel)
            nxt.append(rel)

    def importers_of(source: str, nxt: list[str]) -> None:
        names = import_names(source)
        if not names:
            return
        # CHEAP REJECT FIRST. A file that imports ``X`` must contain the
        # literal ``X`` somewhere in its raw source, so a substring test over
        # text already in memory rules out almost every candidate before any
        # of them is parsed. The AST is the ORACLE, not the filter.
        needles = names | {n.rsplit(".", 1)[-1] for n in names}
        for rel in candidates:
            if rel == source or rel in found:
                continue
            raw = corpus.raw(rel)
            if raw is None:
                reached(source, rel, "UNREADABLE, coupled defensively", nxt)
                continue
            if not any(needle in raw for needle in needles):
                continue
            imported = corpus.imports(rel)
            if imported is None:
                reached(source, rel, "UNPARSEABLE, coupled defensively", nxt)
            elif names & imported:
                reached(source, rel, "imports it", nxt)

    # --- HOP 0: from what was actually changed. --------------------------
    # BOTH kinds of edge fire here, and the text edge fires ONLY here. See
    # the comment on the loop below for why that asymmetry is the whole
    # difference between a selector and a rubber stamp in the other
    # direction.
    for index, source in enumerate(paths, 1):
        _phase("matching each staged path against every file",
               f"path {index} of {len(paths)}: {source}")
        if data_coupling:
            file_pats, dir_pats = data_tokens(source)
            every = _with_literals(file_pats + dir_pats)
            targets = composed_targets(source)
            for rel in candidates:
                if rel == source or rel in found:
                    continue
                # CHEAP REJECT FIRST, then the expensive, correct answer.
                # Stripping prose costs a tokenize plus an AST parse, and over
                # the whole corpus that is 5.2s -- more than the tests it
                # saves, which would make the analyser the new latency. But a
                # match in the STRIPPED text is always also a match in the raw
                # text, so the raw scan is a sound filter and the strip runs
                # only on the handful that survive it.
                raw = corpus.raw(rel)
                if raw is None:
                    # UNKNOWN IS NOT ABSENT. A file that cannot be read might
                    # name this path; dropping it here would narrow the plan
                    # on an I/O error, which is the failure this whole module
                    # is about.
                    reached(source, rel, "UNREADABLE, coupled defensively",
                            frontier)
                    continue
                if not any((lit is None or lit in raw) and pat.search(raw) is not None
                           for lit, pat in every):
                    continue
                # A SENTENCE IN THE PACKAGE IS A CITATION (without_sentences):
                # there the data read is matched on the code with its
                # sentences out as well, and nowhere else does anything change.
                code = (corpus.data(rel) if sentences_are_prose
                        else corpus.code(rel))
                # A package module whose sentences could not be separated was
                # read whole -- wider, never narrower -- and its edge says so.
                whole = (" -- read WHOLE: its sentences could not be "
                         "separated from its code"
                         if sentences_are_prose and rel in corpus.unseparated
                         else "")
                if code is None:
                    reached(source, rel, "UNREADABLE, coupled defensively",
                            frontier)
                elif any(_found(pat, code) for pat in file_pats):
                    reached(source, rel, "names the path" + whole, frontier)
                elif (_SWEEP_VERBS.search(code)
                        and any(_found(pat, code) for pat in dir_pats)):
                    reached(source, rel, "sweeps the directory" + whole,
                            frontier)
                elif composed_coupling and any(_found(pat, code)
                                               for pat in dir_pats):
                    # THE FILE ADDRESSES THE DIRECTORY BUT NAMES NO FILE IN
                    # IT, and does not sweep. That is the shape of a reader
                    # that BUILDS the last segment, so ask its syntax whether
                    # it builds one that this path could be.
                    #
                    # The directory match is the second requirement and it is
                    # not decoration: ``f"{x}.html"`` on its own fullmatches
                    # every html in the tree, and pairing a generous pattern
                    # with a piece of structural evidence is the same
                    # discipline the sweep branch above already applies.
                    shapes = corpus.composed(rel)
                    if shapes is None:
                        reached(source, rel, "UNPARSEABLE, coupled "
                                "defensively", frontier)
                    else:
                        verdict = composed_verdict(shapes, targets)
                        if verdict is not None:
                            kind, pattern = verdict
                            why = ("composes this exact name"
                                   if kind == _COMPOSED_EXACT
                                   else "composes names of this shape and "
                                        "enumerates none of them")
                            reached(source, rel,
                                    f"{why} (/{pattern}/){whole}", frontier)
        if import_coupling and source.endswith(".py"):
            importers_of(source, frontier)

    # --- HOPS 1..N: IMPORTS ONLY. ----------------------------------------
    # **THE TEXT EDGE IS DELIBERATELY NOT TRANSITIVE, and this was MEASURED
    # rather than reasoned.** The first version followed text matches at every
    # hop. On the census ledger it selected 158 of 170 test files in 14.7s --
    # a "selector" that returns 93% of the suite is not selecting, it is
    # laundering a full run through a narrowing story, which is worse than an
    # honest full run because it claims to have reasoned.
    #
    # The mechanism: a probe script MENTIONS the ledger in a docstring, so it
    # joins the frontier; its own basename then matches prose in dozens of
    # unrelated files, and two hops later everything names everything. Prose
    # mentions are not dependencies.
    #
    # The asymmetry is principled, not a tuning knob. "Who READS this data
    # file" is answerable only by looking for the path, because the path is
    # composed at runtime and there is nothing else to look for. "Who DEPENDS
    # on this module" is answerable exactly, by reading its importers. Once
    # the walk is in python-land the precise instrument exists, so using the
    # blunt one there buys nothing and costs the whole property.
    # ONE EXCEPTION, AND IT IS THE NARROWEST FORM OF THE TEXT EDGE, NOT THE
    # BLUNT ONE. ``importlib.util.spec_from_file_location(name, ROOT / rel)``
    # is how TWENTY-FIVE test files in this suite load a script, and an AST
    # import parser sees nothing at all: there is no ``import`` statement to
    # read. What those files DO hold is the script's FULL repo-relative path
    # as a literal -- ``"scripts/drawn_route_corpus.py"``.
    #
    # Matching that full path is a different instrument from matching a
    # basename, which is what the paragraph above ruled out. A bare stem
    # (``shape``) matches prose across the tree; a path with its directory and
    # its extension is an ADDRESS, and a file that writes one out is reaching
    # for that file. Measured: making the full-path edge transitive adds the
    # edges the dynamic loaders need without the 158-of-170 blow-up, because
    # the token is not one a docstring uses in passing.
    def dynamic_loaders_of(source: str, nxt: list[str]) -> None:
        # **SCOPED TO ``scripts/``, AND THE SCOPE WAS MEASURED, NOT ASSUMED.**
        # Every one of the ``spec_from_file_location`` sites in this
        # repository -- 35 files -- loads a SCRIPT, for the structural reason that
        # ``scripts/`` is not a package: a test cannot ``import`` it without
        # first editing ``sys.path``, so it reaches for the file instead.
        # ``linkedin_server/`` IS a package and is imported normally, so the
        # rule buys nothing there -- and it costs plenty: run over package
        # modules as well, ``linkedin_server/shape.py`` went from 123 selected
        # to 159 of 208, and the analyser from 7s to 18s, for zero recovered
        # edges.
        if not source.startswith("scripts/") or not source.endswith(".py"):
            return
        pats = [_literal_pattern("", source, ""),
                _literal_pattern("", source.replace("/", "\\"), "")]
        paired = _with_literals(pats)
        for rel in candidates:
            if rel == source or rel in found:
                continue
            raw = corpus.raw(rel)
            if raw is None or not any((lit is None or lit in raw)
                                      and p.search(raw) is not None
                                      for lit, p in paired):
                continue
            code = corpus.code(rel)
            if code is None:
                reached(source, rel, "UNREADABLE, coupled defensively", nxt)
            elif any(_found(p, code) for p in pats):
                reached(source, rel, "loads it by path", nxt)

    if import_coupling:
        for hop in range(max_hops):
            if not frontier:
                break
            nxt: list[str] = []
            _phase("following imports and path loaders",
                   f"hop {hop + 1} of {max_hops}, {len(frontier)} file(s) to follow")
            for source in frontier:
                importers_of(source, nxt)
                dynamic_loaders_of(source, nxt)
            frontier = nxt


    # --- THE STAGED TESTS THEMSELVES, and the shipped constant rule --------
    _phase("staged tests and the constants they share")
    staged_tests = [p for p in paths if p.startswith("tests/") and p.endswith(".py")]
    for rel in staged_tests:
        if is_test_target(rel) and (REPO / rel).exists():
            found.add(rel)
            impact.edges.append((rel, rel, "staged"))

    if constant_coupling and staged_tests:
        # THE SHIPPED RULE, CALLED NOT COPIED. It catches a class neither rule
        # above can see: a structure defined in one test file and pinned by a
        # LITERAL COPY in another, with no import between them.
        for rel in boundary.coupled_test_files(staged_tests):
            if rel not in found:
                found.add(rel)
                impact.edges.append(
                    (staged_tests[0], rel, "pins a shared module-level constant")
                )

    # --- THE PACKAGE INVARIANT ---------------------------------------------
    # Carried over from the boundary gate because its receipt still holds:
    # when a file is ADDED to linkedin_server/, the package-level invariants
    # are the tests most likely to be broken by it, and tests/test_readonly.py
    # auto-includes new modules by GLOB -- so nothing names the new file and
    # neither an import rule nor a text rule can reach it.
    if any(p.startswith("linkedin_server/") and p.endswith(".py") for p in paths):
        if (REPO / "tests/test_readonly.py").exists():
            found.add("tests/test_readonly.py")
            impact.edges.append(
                ("linkedin_server/", "tests/test_readonly.py",
                 "package-level invariant, auto-globs new modules")
            )

    # --- WHAT WAS SEEN, added to what was inferred. ------------------------
    #
    # **THE STATIC RULES ANSWER "WHO COULD READ THIS"; THIS ANSWERS "WHO WAS
    # SEEN READING IT".** They are different questions and the second one has
    # no parser. Three shapes in this suite produce a real read with nothing
    # to match on: a fixture borrowed across test modules by pytest INJECTION
    # (``from tests.test_writes import ...  # fixtures are used by
    # injection``, 37 such imports), a walk over a directory that
    # names no document in it, and a read that happens inside a child process.
    #
    # Measured: unioning the recording moved the mean plan over 266 tracked
    # data files from 25.0 test files to 25.1, changed the maximum not at all,
    # and added nothing to 261 of them. The five it touched are fixtures, at
    # most +3 each. That is the cheapest edge in this module.
    #
    # ADDITIVE ONLY. A test written since the recording is absent from it, so
    # absence proves nothing and may never narrow a plan.
    _phase("reading the observed read map")
    if observed_coupling:
        seen_reading, stamp = observed_readers(paths)
        impact.read_map_stamp = stamp
        for rel, hit in seen_reading.items():
            if rel not in found:
                impact.observed_only += 1
            found.add(rel)
            impact.edges.append(
                (hit[0], rel, "OBSERVED reading it in the recorded suite run"))

    impact.selected = sorted(f for f in found if (REPO / f).exists())
    impact.unseparated = sorted(corpus.unseparated)

    # THE FLOOR, added LAST and kept in its own field. It is not a selection
    # and must never be counted as one.
    _phase("deriving the corpus-wide floor")
    if always_run:
        for rel, why in always_run_files(corpus):
            if (REPO / rel).exists():
                impact.always_run.append(rel)
                impact.edges.append(("<corpus-wide>", rel, why))
    return impact


# --------------------------------------------------------------------------
# Staged paths, and the denominator.
# --------------------------------------------------------------------------

def changed_paths(
    against: str | None = None,
) -> tuple[list[str], list[str]] | None:
    """``(present, deleted)`` repo-relative paths for this change.

    Reads the INDEX by default, for the boundary gate's reason: the thing
    being judged is what this commit would write, and in a tree with several
    concurrent writers the working tree is a different object.

    **DELETIONS ARE RETURNED, NOT DROPPED.** A vanished file is the one case
    where the name-based rules are at their most useful and any content-based
    rule is useless: nothing can be read out of a file that is gone, but
    everything that NAMES it is about to break. So a deletion contributes its
    tokens and is simply never expanded.

    **AND IT RETURNS None WHEN GIT COULD NOT ANSWER**, rather than an empty
    pair. "Nothing is staged" and "I could not find out what is staged" are
    different findings that an empty list renders identical, and the second
    one silently becomes a pass. Same law as :func:`code_text`; the caller
    reports the outage instead of reading it as an all-clear.
    """
    argv = ["git", "diff", "--cached", "--name-status"]
    if against:
        argv = ["git", "diff", "--name-status", against]
    try:
        proc = subprocess.run(argv, cwd=REPO, capture_output=True, text=True,
                              encoding="utf-8")
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    present: list[str] = []
    deleted: list[str] = []
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0]
        path = parts[-1]
        (deleted if status.startswith("D") else present).append(_rel(path))
    return present, deleted


def suite_size() -> dict | None:
    """The cached test-count denominator, or None. NEVER a guess.

    Cached because deriving it costs a 36.2s collection, which is most of the
    latency this gate exists to remove. Stamped with the commit it was taken
    at so the report can say how old the number is instead of implying it is
    current.
    """
    try:
        return json.loads(_SUITE_SIZE_CACHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def recount_suite() -> dict:
    """Re-derive the denominator by collecting the suite. Slow on purpose."""
    started = time.monotonic()
    proc = subprocess.run(
        [str(PYTHON), "-m", "pytest", "tests/", "-q", "-p", "no:randomly",
         "--collect-only"],
        cwd=REPO, capture_output=True, text=True, encoding="utf-8",
    )
    match = re.search(r"(\d+) tests? collected", proc.stdout)
    if not match:
        raise SystemExit("impact-gate: could not read a collected count from "
                         "pytest; NOT writing a number I cannot derive.")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO,
                          capture_output=True, text=True, encoding="utf-8")
    payload = {
        "tests": int(match.group(1)),
        "files": len(test_files_on_disk()),
        "taken_at": time.strftime("%Y-%m-%d"),
        "head": head.stdout.strip() or "unknown",
        "collect_seconds": round(time.monotonic() - started, 1),
    }
    _SUITE_SIZE_CACHE.write_text(json.dumps(payload, indent=2) + "\n",
                                 encoding="utf-8")
    return payload


# --------------------------------------------------------------------------
# Running, and reporting honestly.
# --------------------------------------------------------------------------

def run_plan(
    plan: list[str], full: bool, deselect: list[str] | None = None,
) -> tuple[int, str, float]:
    """Run the plan. Returns ``(returncode, stdout, seconds)``.

    ``deselect`` holds node ids whose whole-tree sweep a paired script has
    already answered on the change set -- see :data:`_INCREMENTAL_SIBLINGS`.
    Deselecting a NODE rather than dropping the FILE is deliberate: these files
    are mixed, and every control and every set-shaped assertion beside the
    sweep keeps running locally. It is also empty whenever ``full`` is set, so
    a widened run stays exhaustive.
    """
    targets = ["tests/"] if full else [str(REPO / name) for name in plan]
    skips: list[str] = []
    for node in (deselect or ()):
        skips += ["--deselect", node]
    # SERIAL, ONCE (lane hygiene30, 2026-11-29). This asked for ``-n auto --dist
    # loadfile`` from five files, and retried serially on a failed start. Local
    # runs are serial by the standing rules, and tests/local_run_guard.py refuses
    # every local -n with exit 4, so the parallel attempt could only be refused
    # and then retried, after a message blaming a missing plugin. The full suite
    # and every parallel run belong on lane CI. Held by
    # tests/test_the_local_gates_run_serially.py.
    started = time.monotonic()
    proc = subprocess.run(
        [str(PYTHON), "-m", "pytest", *targets, "-q", "-p", "no:randomly",
         "--tb=line", *skips],
        cwd=REPO, capture_output=True, text=True, encoding="utf-8",
    )
    return proc.returncode, proc.stdout, time.monotonic() - started


_COUNT_RE = re.compile(r"(\d+) (passed|failed|xfailed|xpassed|skipped|error)")


def tests_run(stdout: str) -> int | None:
    """How many tests the run actually executed, off pytest's own summary.

    Returns None when the summary cannot be read, and the caller then prints
    that it does not know rather than an estimate. **The surface may not print
    a claim it cannot derive.**
    """
    tail = stdout.strip().splitlines()
    for line in reversed(tail[-6:]):
        hits = _COUNT_RE.findall(line)
        if hits:
            return sum(int(n) for n, _ in hits)
    return None


def report_scope(plan: list[str], ran: int | None, seconds: float) -> None:
    """Say what was NOT checked. Printed on PASS as loudly as on FAIL.

    THE REASON THIS FUNCTION EXISTS. A gate that prints "PASS" after running
    12 of 6094 tests has told a dangerous half-truth: the word means
    "everything I check is green" to the writer and "this change is fine" to
    the reader, and the gap between those is where a scoped gate does its
    damage. So the scope is not a footnote, it is part of the verdict.
    """
    all_files = test_files_on_disk()
    n_files, n_plan = len(all_files), len(plan)
    print("", file=sys.stderr)
    if n_files:
        pct = 100.0 * (n_files - n_plan) / n_files
        print(f"  NOT CHECKED: {n_files - n_plan} of {n_files} test files "
              f"({pct:.1f}% of the suite by file).", file=sys.stderr)
        print("  The corpus-wide guards DID run, so the identity, credential "
              "and page-text", file=sys.stderr)
        print("  sweeps cover the whole tree. Everything else above is "
              "unexamined.", file=sys.stderr)
    size = suite_size()
    if size and isinstance(size.get("tests"), int) and ran is not None:
        total = size["tests"]
        skipped = max(total - ran, 0)
        print(f"  That is roughly {skipped} of {total} tests unrun "
              f"({100.0 * skipped / total:.1f}%), against a suite count taken "
              f"{size.get('taken_at', '?')} at {size.get('head', '?')}.",
              file=sys.stderr)
    elif ran is None:
        print("  Tests executed: UNKNOWN -- pytest's summary could not be "
              "read, so no fraction is claimed here.", file=sys.stderr)
    else:
        print(f"  Tests executed: {ran}. The suite-wide denominator is NOT "
              "cached, so no percentage is claimed. Run --recount for it.",
              file=sys.stderr)
    print(f"  Wall clock: {seconds:.1f}s.", file=sys.stderr)
    print("  THIS IS A LOCAL, WINDOWS-ONLY SIGNAL. CI runs three platforms "
          "and is the", file=sys.stderr)
    print("  certifier; a green gate here is not a reason to shrink that "
          "matrix.", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--paths", nargs="*", default=None,
                        help="explicit repo-relative paths instead of the index")
    parser.add_argument("--against", default=None,
                        help="diff against this ref instead of the index")
    parser.add_argument("--plan-only", action="store_true",
                        help="print the impact set and its provenance; run nothing")
    parser.add_argument("--recount", action="store_true",
                        help="re-derive the suite-size denominator (slow)")
    args = parser.parse_args(argv)

    if args.recount:
        payload = recount_suite()
        print(f"impact-gate: suite is {payload['tests']} tests in "
              f"{payload['files']} files, collected in "
              f"{payload['collect_seconds']}s at {payload['head']}.")
        return 0

    if args.paths is not None:
        present, deleted = list(args.paths), []
    else:
        answer = changed_paths(args.against)
        if answer is None:
            # AN OUTAGE, NOT AN ALL-CLEAR. Fail open, as every gate in this
            # repo does, but never silently: a gate that goes quiet when its
            # own input is unavailable is a gate that has stopped running
            # while still appearing installed.
            print("impact-gate: git could not report what changed, so the "
                  "impact set is UNKNOWN -- not empty. ALLOWING, but nothing "
                  "here has been checked.", file=sys.stderr)
            return 0
        present, deleted = answer
    changed = present + deleted

    if not changed:
        # THIS IS NOT A PASS, AND THE EXIT CODE CANNOT SAY SO. A caller that
        # reads the code sees 0 and a human skimming sees "nothing to check",
        # and both are one short step from "the gate was green". The subject of
        # this gate is the INDEX, so after a commit there is nothing left in it
        # to read -- the same shape that let the identity gate be recorded as
        # passing four times in one session while examining zero bytes
        # (2026-09-21). Found here by a wave that hit it, not by a control.
        print("impact-gate: NOTHING WAS STAGED, SO NOTHING WAS CHECKED. "
              "This is not a pass. Stage the change first, or pass --against "
              "<ref> to measure a range instead of the index.", file=sys.stderr)
        return 0

    if not PYTHON.exists() and not args.plan_only:
        print(f"impact-gate: {PYTHON.name} not found; ALLOWING. The guards "
              "still apply -- run them yourself.", file=sys.stderr)
        return 0

    # NEVER SILENT (lane hygiene31): a line at least every PROGRESS_SECONDS while the
    # analysis runs, naming its phase; stopped before the plan prints, so no line splits.
    with Progress() as progress:
        progress.say(f"planning {len(changed)} changed path(s); a line at least every "
                     f"{PROGRESS_SECONDS:.0f}s until the plan prints.")
        impact = impact_set(changed)
        plan = impact.test_files
        progress.phase("listing the test files")
        all_files = test_files_on_disk()

        # --- THE ESCAPE HATCH. Three ways to widen, each one spoken aloud. -----
        full = False
        why_full = ""
        if impact.triggers:
            full = True
            names = ", ".join(f"{p} ({why})" for p, why in impact.triggers)
            why_full = ("a staged path this analyser has NO MODEL OF: " + names +
                        ". Scoping would be a guess, so it does not scope.")
        elif not impact.selected:
            # **ON `selected`, NOT ON `plan`.** The corpus-wide floor is never
            # empty, so testing the union here would have made this branch
            # unreachable forever -- the loud-empty law quietly satisfied by a
            # guarantee that says nothing about whether the analyser worked. That
            # is the same "check that cannot fail" this gate was built to avoid,
            # and adding the floor is exactly the change that would have
            # introduced it.
            full = True
            why_full = (
                f"the selector returned an EMPTY impact set for {len(changed)} "
                "changed path(s). An empty selection is indistinguishable from a "
                "broken selector from the outside, so this is never a pass. (The "
                f"{len(impact.always_run)} corpus-wide guards would have run "
                "either way; they are a floor, not a finding.)"
            )
        elif all_files and len(plan) / len(all_files) >= _FULL_SUITE_AT_FRACTION:
            full = True
            why_full = (
                f"the impact set is {len(plan)} of {len(all_files)} test files "
                f"({100.0 * len(plan) / len(all_files):.0f}%), at or above the "
                f"{_FULL_SUITE_AT_FRACTION:.0%} line where running everything "
                "costs about the same and answers more."
            )

        # --- PAIRED GUARDS. The floor's own O(suite) term, answered on the change.
        #
        # DELIBERATELY NOT DONE WHEN WIDENING: a full-suite run already contains
        # every whole-tree form, so substituting there would buy nothing and would
        # remove the certifier from the one run that was asked to be exhaustive.
        progress.phase("pairing the corpus-wide guards")
        candidates = [] if full else pairings_for(impact.always_run)
        answered: list[Pairing] = []
        sibling_seconds = 0.0
        sibling_refusals: list[tuple[Pairing, str]] = []
        if candidates and not args.plan_only:
            progress.phase("running the paired guards' fast halves")
            sibling_refusals, answered, _fell_back, sibling_seconds = run_siblings(
                candidates)
        elif candidates:
            # --plan-only does not RUN anything, so it reports what WOULD be
            # substituted rather than what was. Saying "answered" about a script
            # that never ran is the kind of claim this gate exists to refuse.
            answered = []
        deselect = [pair.node for pair in answered]

    print(f"impact-gate: {len(changed)} changed path(s) -> "
          f"{len(impact.selected)} SELECTED + {len(impact.always_run)} "
          f"corpus-wide = {len(plan)} test file(s).",
          file=sys.stderr)
    for name in impact.selected[:40]:
        print(f"    {name}", file=sys.stderr)
        for step in impact.explain(name)[:3]:
            print(f"        via {step}", file=sys.stderr)
    if len(impact.selected) > 40:
        print(f"    ... and {len(impact.selected) - 40} more selected",
              file=sys.stderr)
    # THE RECORDING'S AGE IS PART OF THE VERDICT. A plan that leaned on a
    # measurement taken at another commit has to say so, and a plan that had
    # no measurement at all has to say THAT -- the absence is a fact about
    # this run, not a quiet default.
    if impact.read_map_stamp is None:
        print("  NO OBSERVED READ MAP on disk, so every edge above is "
              "INFERRED from source. Build one with "
              "scripts/build_read_map.py.", file=sys.stderr)
    else:
        stamp = impact.read_map_stamp
        print(f"  observed read map: {stamp.get('test_files', '?')} test "
              f"files recorded {stamp.get('taken_at', '?')} at "
              f"{stamp.get('head', '?')}; it added {impact.observed_only} "
              "file(s) here that no static rule found.", file=sys.stderr)
        print("    A test written since that recording is ABSENT from it, so "
              "it can only ever ADD to this plan, never trim it.",
              file=sys.stderr)
        # THE READER SHOULD NOT HAVE TO COMPARE TWO SHORT SHAS BY EYE. A
        # recording taken at another commit is the normal case, not an alarm
        # -- but "it is out of date" is a fact about THIS run and belongs in
        # the report, not in the reader's head.
        head = _head_sha()
        recorded = stamp.get("head")
        if head is None:
            print("    (this checkout's HEAD could not be read, so the "
                  "recording's age is UNKNOWN rather than current.)",
                  file=sys.stderr)
        elif recorded and recorded != head:
            print(f"    IT WAS NOT TAKEN AT THIS COMMIT: recorded at "
                  f"{recorded}, HEAD is {head}. Rebuild with "
                  "scripts/build_read_map.py if a data reader has been added "
                  "since.", file=sys.stderr)
    # A MODULE READ WHOLE IS A FALLBACK, NOT A READING. The plan above may be
    # wider for it and is never narrower, and the reader is told which.
    if impact.unseparated:
        print(f"  {len(impact.unseparated)} package module(s) could not be "
              "separated into code and sentences, so they were read WHOLE "
              "(wider, never narrower):", file=sys.stderr)
        for name in impact.unseparated[:10]:
            print(f"      {name}", file=sys.stderr)
    if impact.always_run:
        print(f"  + {len(impact.always_run)} CORPUS-WIDE guard(s), run "
              "unconditionally -- they sweep the tracked set and take no "
              "input from the diff,", file=sys.stderr)
        print("    so no impact analysis can ever select them. Omitting "
              "them is how a fast gate ships a real name.", file=sys.stderr)
    if candidates and args.plan_only:
        print(f"  {len(candidates)} corpus-wide SWEEP(s) inside them have a "
              "registered incremental half and WOULD be deselected:",
              file=sys.stderr)
        for pair in candidates:
            print(f"      {pair.node}", file=sys.stderr)
            print(f"        -> {pair.script}", file=sys.stderr)
    if answered:
        print(f"  {len(answered)} corpus-wide SWEEP(s) inside them answered "
              f"on the CHANGE rather than the tree, in "
              f"{sibling_seconds * 1000:.0f} ms:", file=sys.stderr)
        for pair in answered:
            print(f"      {pair.node}", file=sys.stderr)
            print(f"        -> {pair.script} (same property, staged content)",
                  file=sys.stderr)
        print("    Their FILES stay in the plan; only the sweeps are "
              "deselected, so every control and every set-shaped assertion "
              "beside them still runs here.", file=sys.stderr)
        print("    THIS IS AN INDUCTION STEP. Its base case is the whole-tree "
              "form, which still runs on every push in CI, on three "
              "platforms.", file=sys.stderr)
        print("    Delete the sweep and this stops being a fast check and "
              "becomes a fast guess.", file=sys.stderr)
    if full:
        print("", file=sys.stderr)
        print(f"  WIDENING TO THE FULL SUITE, because {why_full}",
              file=sys.stderr)

    if args.plan_only:
        return 0

    if sibling_refusals:
        # A PAIRED GUARD IS RED. Reported BEFORE pytest runs, because the
        # committer does not need to wait out a test plan to be told the thing
        # that already decided the answer.
        print("", file=sys.stderr)
        print("REFUSED: a corpus-wide guard is RED on this change, answered "
              "by its incremental half.", file=sys.stderr)
        for pair, output in sibling_refusals:
            print(f"    {pair.script}  (the fast half of {pair.node})",
                  file=sys.stderr)
            for line in output.strip().splitlines():
                print("      " + line, file=sys.stderr)
        print("", file=sys.stderr)
        print("  The whole-tree form is " + ", ".join(
            pair.node for pair, _o in sibling_refusals) +
            " -- run it if you want the full picture.", file=sys.stderr)
        print("  Bypass, if you truly mean to: git commit --no-verify",
              file=sys.stderr)
        return 1

    with Progress() as progress:
        scope = "the full suite" if full else f"{len(plan)} test file(s)"
        progress.say(f"running {scope}; a line at least every "
                     f"{PROGRESS_SECONDS:.0f}s until it reports.")
        progress.phase("running the plan", scope)
        code, stdout, seconds = run_plan(plan, full, deselect)
    ran = tests_run(stdout)

    if code not in (0, 1):
        # EXIT CODES ABOVE 1 ARE PYTEST FAILING TO RUN -- a collection error,
        # a missing plugin, an internal error. That is infrastructure, not a
        # red guard, and refusing on it is how a gate earns a bypass habit.
        print(f"impact-gate: pytest could not run (exit {code}); ALLOWING. "
              "Output follows.", file=sys.stderr)
        print(stdout[-2000:], file=sys.stderr)
        return 0

    if code == 1:
        print("", file=sys.stderr)
        print("REFUSED: a test this change can reach is RED.", file=sys.stderr)
        for line in stdout.splitlines():
            if line.startswith("FAILED") or " failed" in line:
                print("    " + line, file=sys.stderr)
        print("", file=sys.stderr)
        print("  changed:", file=sys.stderr)
        for name in changed[:20]:
            print("    " + name, file=sys.stderr)
        if not full:
            report_scope(plan, ran, seconds)
        print("  Bypass, if you truly mean to: git commit --no-verify",
              file=sys.stderr)
        return 1

    if full:
        print("", file=sys.stderr)
        print(f"  PASS over the FULL SUITE ({ran if ran is not None else '?'} "
              f"tests) in {seconds:.1f}s.", file=sys.stderr)
        print("  Still windows-only. CI runs three platforms and remains the "
              "certifier.", file=sys.stderr)
        return 0

    print("", file=sys.stderr)
    print(f"  PASS over the {len(plan)} file(s) above"
          f"{'' if ran is None else f' ({ran} tests)'}"
          " -- AND OVER NOTHING ELSE.", file=sys.stderr)
    report_scope(plan, ran, seconds)
    return 0


if __name__ == "__main__":
    sys.exit(main())
