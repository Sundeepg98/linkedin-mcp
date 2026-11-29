"""``scripts/impact_gate.py`` plans fast and aloud, and plans exactly what it did.

WHY (lane hygiene31, 2026-11-29). On 2026-11-28 ``--plan-only`` printed NOTHING in
115 s, twice, on a busy box, and the lane chose its tests by hand. Measured on
master before this lane: a one-file plan held 17-23 CPU seconds, and twenty
staged paths 32-41. Two thirds of that went on two things, by the profile:
``re.search`` (318,157 calls for the twenty-path plan, nearly all failing scans
of whole files) and ``ast.walk`` (about two million node visits to find imports
and docstrings, which are always statements). Every file was also read about
three times.

The gate now names its phase at least every ``PROGRESS_SECONDS``, rules a pattern
out by the literal it must contain before searching, walks statements only, and
reads each file once. None of that may change a verdict, so this file holds the
equivalences, not just the speed:

* the statement walk finds every import and every docstring a full ``ast.walk``
  finds, on every python file in the repository and on a module that nests them
  in every kind of statement body;
* every pattern ``data_tokens`` builds has its literal inside every match it
  makes, so ruling a text out by the literal can never drop a match, and
  ``_found`` answers exactly as ``search`` does;
* the heartbeat names the phase while the gate is quiet, waits for a quiet
  interval, and a whole plan opens with a line and goes on naming its phases.

The heartbeat cases wait in real time, a fraction of a second each: they test
that wait itself, the standing rules' named exception.

SHOWN FAILING against master's gate, and each rule by its own mutant: the record
of lane hygiene31 has the counts.
"""

from __future__ import annotations

import ast
import io
import pathlib
import sys
import threading

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "scripts"))

import impact_gate as G  # noqa: E402


def _need(name: str):
    """The gate's own function by name, or a FAILED (not an ERROR) if it has none."""
    found = getattr(G, name, None)
    assert callable(found), f"scripts/impact_gate.py has no {name}()"
    return found


# ---------------------------------------------------------------------------
# 1. The statement walk reaches every import and docstring a full walk reaches


def _imports_by_full_walk(src: str) -> set[str] | None:
    """Master's import reading, verbatim but for taking text: the oracle."""
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError):
        return None
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name)
                names.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                continue
            if node.module:
                names.add(node.module)
                names.add(node.module.split(".")[0])
                for alias in node.names:
                    names.add(f"{node.module}.{alias.name}")
    return names


def _docstrings(nodes) -> set[tuple[int, int]]:
    return {(node.value.lineno, node.value.col_offset) for node in nodes
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)}


#: Every kind of statement body an import or a docstring can sit in.
_NESTED = '''
"""module docstring"""
import a1
def f():
    """function docstring"""
    import a2
    class C:
        """class docstring"""
        import a3
if x:
    import a4
else:
    import a5
for i in y:
    import a6
else:
    import a7
while z:
    import a8
else:
    import a9
with w:
    import a10
try:
    import a11
except E:
    "a string the except body throws away"
    import a12
else:
    import a13
finally:
    import a14
async def g():
    async with v:
        import a15
    async for j in u:
        from p.q import a16
match q:
    case 1:
        import a17
'''
_NESTED_IMPORTS = {f"a{n}" for n in range(1, 16)} | {"a17", "p.q", "p", "p.q.a16"}

#: ``except*`` parses from Python 3.11.
_TRY_STAR = 'try:\n    pass\nexcept* E:\n    """thrown away"""\n    import a18\n'


def test_the_statement_walk_reaches_every_kind_of_statement_body():
    imports_in, statements = _need("_imports_in"), _need("_statements")
    assert imports_in(_NESTED) == _imports_by_full_walk(_NESTED) == _NESTED_IMPORTS
    tree = ast.parse(_NESTED)
    assert _docstrings(statements(tree)) == _docstrings(ast.walk(tree))
    assert len(_docstrings(ast.walk(tree))) == 4
    if sys.version_info >= (3, 11):
        assert imports_in(_TRY_STAR) == _imports_by_full_walk(_TRY_STAR) == {"a18"}
        star = ast.parse(_TRY_STAR)
        assert _docstrings(statements(star)) == _docstrings(ast.walk(star)) != set()


def test_the_statement_walk_agrees_with_a_full_walk_on_every_python_file():
    imports_in, statements = _need("_imports_in"), _need("_statements")
    files = G.candidate_files() + sorted(p.name for p in _ROOT.glob("*.py"))
    assert len(files) > 500, len(files)
    disagree = []
    for rel in files:
        src = (_ROOT / rel).read_text(encoding="utf-8", errors="replace")
        if imports_in(src) != _imports_by_full_walk(src):
            disagree.append((rel, "imports"))
            continue
        try:
            tree = ast.parse(src)
        except (SyntaxError, ValueError):
            continue
        if _docstrings(statements(tree)) != _docstrings(ast.walk(tree)):
            disagree.append((rel, "docstrings"))
    assert disagree == [], disagree


# ---------------------------------------------------------------------------
# 2. The literal prefilter can never drop a match

#: Real paths of every kind the data rule sees: census tables and slices, a
#: script, a package module, a fixture.
_DATA_PATHS = ["_audit/_census/next-step.tsv", "_audit/_census/jobs.md",
               "scripts/build_blocker_map.py", "linkedin_server/readonly.py",
               "tests/fixtures/synthetic/net7_people_search_facet_links.html"]


@pytest.fixture(scope="module")
def corpus_texts() -> list[str]:
    corpus = G.Corpus()
    return [text for text in (corpus.raw(rel) for rel in corpus.files) if text is not None]


@pytest.mark.parametrize("path", _DATA_PATHS)
def test_every_data_pattern_holds_its_literal_inside_every_match(path, corpus_texts):
    found = _need("_found")
    literal_of = getattr(G, "_LITERAL_OF", None)
    assert isinstance(literal_of, dict), "scripts/impact_gate.py has no _LITERAL_OF"
    files, dirs = G.data_tokens(path)
    matches = 0
    for pattern in files + dirs:
        literal = literal_of.get((pattern.pattern, pattern.flags))
        assert literal, ("a data pattern with no literal recorded", pattern.pattern)
        for text in corpus_texts:
            match = pattern.search(text)
            if match is not None:
                matches += 1
                assert literal in match.group(0), (pattern.pattern, literal, match.group(0))
            assert found(pattern, text) is (match is not None), (pattern.pattern, literal)
    assert matches > 0, f"no pattern for {path} matched anything, so nothing was checked"


def test_a_pattern_with_no_literal_is_simply_searched():
    """Control: an unregistered pattern is searched, never ruled out."""
    found = _need("_found")
    import re
    unregistered = re.compile(r"[0-9]{3}-planted")
    assert found(unregistered, "x 123-planted y") is True
    assert found(unregistered, "nothing here") is False


# ---------------------------------------------------------------------------
# 3. The gate is never silent


def test_the_heartbeat_names_the_phase_while_the_gate_is_quiet():
    progress_type = _need("Progress")
    out = io.StringIO()
    with progress_type(interval=0.05, stream=out) as progress:
        progress.phase("a planted phase", "item 3 of 9")
        threading.Event().wait(0.4)  # REAL TIME, on purpose: the heartbeat's own wait
    lines = [line for line in out.getvalue().splitlines() if line]
    assert len(lines) >= 3, lines
    assert all(line.startswith("impact-gate: still a planted phase: item 3 of 9 (")
               for line in lines), lines


def test_the_heartbeat_waits_for_a_quiet_interval():
    """Control: a gate that keeps talking gets no heartbeat in between."""
    progress_type = _need("Progress")
    out = io.StringIO()
    with progress_type(interval=0.3, stream=out) as progress:
        for _ in range(6):
            progress.say("working")
            threading.Event().wait(0.05)  # REAL TIME, on purpose
    lines = [line for line in out.getvalue().splitlines() if line]
    assert lines == ["impact-gate: working"] * 6, lines


def _plant(tmp_path, monkeypatch) -> str:
    """Four files: a package module, its ``__init__``, a data file, and one test
    importing the module, pointed at by the analyser's own roots."""
    (tmp_path / "_audit").mkdir()
    (tmp_path / "_audit" / "planted.tsv").write_text("a\tb\n", encoding="ascii")
    package = tmp_path / "linkedin_server"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="ascii")
    (package / "planted.py").write_text("VALUE = 1\n", encoding="ascii")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_planted.py").write_text(
        "from linkedin_server import planted\n", encoding="ascii")
    (tmp_path / "scripts").mkdir()
    monkeypatch.setattr(G, "REPO", tmp_path)
    monkeypatch.setattr(G, "TESTS_DIR", tmp_path / "tests")
    monkeypatch.setattr(G, "SCRIPTS_DIR", tmp_path / "scripts")
    monkeypatch.setattr(G, "PACKAGE_DIR", tmp_path / "linkedin_server")
    monkeypatch.setattr(G, "_READ_MAP_CACHE", tmp_path / "no-read-map.json")
    return "linkedin_server/planted.py"


def test_a_plan_opens_with_a_line_and_names_its_phases(tmp_path, monkeypatch, capsys):
    """A whole plan through ``main``: its first line comes before any analysis,
    and while one phase is slow the heartbeat names that phase."""
    changed = _plant(tmp_path, monkeypatch)
    monkeypatch.setattr(G, "PROGRESS_SECONDS", 0.02, raising=False)
    floor = G.always_run_files

    def slow_floor(corpus):
        threading.Event().wait(0.3)  # REAL TIME, on purpose: a slow phase to beat through
        return floor(corpus)

    monkeypatch.setattr(G, "always_run_files", slow_floor)
    code = G.main(["--plan-only", "--paths", changed])
    err = capsys.readouterr().err.splitlines()
    assert code == 0, err
    assert err and err[0].startswith("impact-gate: planning 1 changed path(s)"), err[:3]
    assert any(line.startswith("impact-gate: still deriving the corpus-wide floor")
               for line in err), err[:12]
    assert any("tests/test_planted.py" in line for line in err), err
