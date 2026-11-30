"""A hex run that begins a DIGEST of a known-real identity value is refused --
by the shared builder, the pre-commit gate, both shipped sweeps and the
pre-push gate -- shown on a SYNTHETIC key.

WHY (finding M2 of review17c, 2026-11-29). An unkeyed ``sha256(name)[:12]`` of
a real third party reached a ``ci/`` ref of this public repository inside a
tracked record. Both identity guards were armed and both passed it: they match
the key's SPELLINGS, and a digest shares no letter with its value, yet a list
of candidate names reverses a 12-hex prefix in seconds.
``scripts/identity_digests.py`` is the one builder of what such a digest looks
like; every reader below is driven through its real entry point.

THE KEY IS SYNTHETIC. Every value here is invented for this file and names no
one. No digest is written in this file: each is computed at run time from the
invented values, and every assertion that a reader stayed silent about one is
an assertion that the run itself never reached its output.

THE FORMS ARE THIS FILE'S OWN ORACLE. Each form's string is spelled out here by
hand, not asked of the module, and each invented value was chosen so that its
form's string is made by NO other form of any value in the key (pinned by
``test_each_planted_string_is_made_by_exactly_its_own_form``). So dropping one
form from the module FAILS its three cases instead of passing through another
form's digest of the same string, and a mutant run can count it.

RED FIRST. Against master 298eac0e, before lane identity-i8, every gate case
here that plants a digest exits 0 and FAILS, and the builder cases error for
want of the module. The record is ``_audit/2026-11-30-identity-i8.md``.
"""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
ZERO = "0" * 40
CLASS = "synthetic_needles"

#: form -> (an invented value, the string that form makes of it). Spelled by
#: hand: the test's own reading of the module's docstring, never the module's.
PLANTED: dict[str, tuple[str, str]] = {
    "raw": ("  Qelvo\u0308rn  Taskibrand  ", "  Qelvo\u0308rn  Taskibrand  "),
    "strip": ("  Pruvalt  Zo\u0308mmerick  ", "Pruvalt  Zo\u0308mmerick"),
    "collapsed": ("Vrennic  Hollowtaxe", "Vrennic Hollowtaxe"),
    "lower": (" Gru\u00dfvelden  Okkarim ", " gru\u00dfvelden  okkarim "),
    "lower_strip": (" Bri\u00dftamor  Quell ", "bri\u00dftamor  quell"),
    "lower_collapsed": (" Flei\u00dfhorn  Vantu ", "flei\u00dfhorn vantu"),
    "casefold": (" Zorva\u00df  Mintelk ", " zorvass  mintelk "),
    "casefold_collapsed": ("\uff2dorle\u00df  Tavin", "\uff4dorless tavin"),
    "nfc": ("Qo\u0301ndrel Vask\u00b2", "Q\u00f3ndrel Vask\u00b2"),
    "nfkc": ("Wo\u0301lfrinth  Pask\u00b2", "W\u00f3lfrinth  Pask2"),
    "nfkc_casefold": ("\uff34hurlan  V\u00e9sk", "thurlan v\u00e9sk"),
    "phrase": ("K\u00e9lvorin-Dask 7", "kelvorin dask"),
    "joined": ("M\u00e9rrow Quistal", "merrowquistal"),
    "hyphenated": ("P\u00e1rvin Sotheck", "parvin-sotheck"),
    "underscored": ("L\u00fammet Varsh", "lummet_varsh"),
    "word": ("Dr\u00f6xel Fanwick", "droxel"),
    "part": ("Gruv\u00e9 Taskmund", "gruv\u00e9"),
    "spelling": ("Holvast Penquire", "Holvast-Penquire"),
    "line": ("Trenvic Ostal", "Trenvic Ostal\n"),
}
ALGORITHMS = ("sha256", "sha1", "md5")
KEY = {CLASS: [value for value, _s in PLANTED.values()],
       "_prose": "a key's prose field is never a value"}

#: THE MEASURED FLOOR, pinned HERE and never read from the builder. A planted
#: run of exactly this length must be refused. Its first version planted at the
#: builder's own ``MIN_HEX_RUN``, so a mutant raising that floor moved the
#: planted runs with it and survived (0 of 69 failed): an 8-hex digest, the
#: length the orchestrator's key_name_tokens.py prints, would have passed.
FLOOR = 8


def _key_values() -> dict[str, list[str]]:
    """The key's value classes, as ``load_values()`` returns them."""
    return {CLASS: KEY[CLASS]}


_GIT_ENV = {
    "GIT_AUTHOR_NAME": "fixture",
    "GIT_AUTHOR_EMAIL": "fixture@example.com",
    "GIT_COMMITTER_NAME": "fixture",
    "GIT_COMMITTER_EMAIL": "fixture@example.com",
    "GIT_CONFIG_NOSYSTEM": "1",
}


def _digest(algorithm: str, text: str) -> str:
    return hashlib.new(algorithm, text.encode("utf-8")).hexdigest()


def _token(n: int | None = None, form: str = "raw", algorithm: str = "sha256") -> str:
    """A planted run: the first ``n`` digits (the pinned FLOOR by default)."""
    return _digest(algorithm, PLANTED[form][1])[: n or FLOOR]


def _load(name: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, SCRIPTS / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_BUILDER = None


def _builder():
    global _BUILDER
    if _BUILDER is None:
        _BUILDER = _load("identity_digests", "_identity_digests_under_test")
    return _BUILDER


def _tracked_by_name():
    """The module the blob sweep and the pre-push gate import BY NAME."""
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    import sweep_tracked_for_identity  # noqa: PLC0415
    return sweep_tracked_for_identity


@pytest.fixture
def key(tmp_path, monkeypatch):
    path = tmp_path / "synthetic_key.json"
    path.write_text(json.dumps(KEY), encoding="utf-8")
    monkeypatch.setattr(_tracked_by_name(), "KEY_PATH", path)
    for name, value in _GIT_ENV.items():
        monkeypatch.setenv(name, value)
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "LINKEDIN_MCP_ALLOW_ANY_REF"):
        monkeypatch.delenv(name, raising=False)
    return path


class Repo:
    """A throwaway repository; its ``origin/master`` is the first commit."""

    def __init__(self, root: Path, base_files: dict[str, str] | None = None) -> None:
        self.root = root
        root.mkdir()
        self.git("init", "-q", "-b", "master")
        self.base = self.commit(base_files or {"base.txt": "the published history\n"})
        self.git("update-ref", "refs/remotes/origin/master", self.base)

    def git(self, *args: str, check: bool = True) -> str:
        env = dict(os.environ)
        env.update(_GIT_ENV)
        out = subprocess.run(["git", "-c", "commit.gpgsign=false",
                              "-c", "core.hooksPath=.nohooks", *args],
                             cwd=self.root, capture_output=True, text=True, env=env,
                             timeout=60)
        if check:
            assert out.returncode == 0, (args, out.stderr)
        return out.stdout.strip()

    def write(self, name: str, text: str) -> None:
        (self.root / name).write_text(text, encoding="utf-8")
        self.git("add", name)

    def commit(self, files: dict[str, str], message: str = "fixture commit") -> str:
        for name, text in files.items():
            self.write(name, text)
        self.git("commit", "-q", "--no-verify", "-m", message)
        return self.git("rev-parse", "HEAD")


# ---------------------------------------------------------------------------
# A. The builder: every algorithm, every form, and what it must NOT judge
# ---------------------------------------------------------------------------


def test_each_planted_string_is_made_by_exactly_its_own_form():
    """THE PRECONDITION that makes a dropped form a FAILED case, not a pass."""
    builder = _builder()
    assert sorted(PLANTED) == sorted(builder.FORM_NAMES), "a form has no planted case"
    made: dict[str, set[str]] = {}
    for value, _s in PLANTED.values():
        for form, text in builder.value_forms(value):
            made.setdefault(text, set()).add(form)
    for form, (_value, text) in PLANTED.items():
        assert made.get(text) == {form}, (form, sorted(made.get(text, ())))


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize("form", sorted(PLANTED))
def test_a_planted_prefix_at_every_form_and_algorithm_is_found(form, algorithm):
    builder = _builder()
    index = builder.build_index(_key_values())
    token = _token(form=form, algorithm=algorithm)
    assert len(token) == FLOOR
    found = index.lookup(token)
    assert found and {k for k, _a, _f in found} == {CLASS}, (form, algorithm)
    hits = index.scan(f"a first line\na record line citing (`{token}`) here\n")
    assert [(h.line, h.klass) for h in hits] == [(2, CLASS)], (form, algorithm)



def test_a_full_digest_and_an_upper_case_run_are_found():
    index = _builder().build_index(_key_values())
    full = _digest("sha256", PLANTED["raw"][1])
    assert index.lookup(full)
    assert index.lookup(_token(12).upper()), "the run must be matched case-blind"


def test_hex_that_is_not_a_needle_digest_is_not_refused():
    """THE GREEN CASES: 40-hex commit shas and file pins are everywhere."""
    builder = _builder()
    index = builder.build_index(_key_values())
    pin = hashlib.sha256(b"a synthetic file's bytes\n").hexdigest()
    other = _digest("sha256", "a string in no key")
    commit_sha = hashlib.sha1(b"commit 12\0tree fixture\n").hexdigest()
    text = (f"commit {commit_sha} pinned {pin} short {pin[:12]} {commit_sha[:8]}\n"
            f"and {other[:FLOOR]} {other}\n")
    assert index.scan(text) == []
    for run in (pin, pin[:12], commit_sha, commit_sha[:8], other):
        assert index.lookup(run) == [], run


def test_a_run_below_the_floor_is_not_judged():
    builder = _builder()
    index = builder.build_index(_key_values())
    assert index.lookup(_token(FLOOR - 1)) == []


def test_a_run_glued_to_more_hex_is_judged_whole():
    """A maximal run is the token: a digest prefix with one more hex digit
    after it that the digest does not have is not a prefix."""
    builder = _builder()
    index = builder.build_index(_key_values())
    full = _digest("sha256", PLANTED["raw"][1])
    n = FLOOR
    wrong = "0" if full[n] != "0" else "1"
    assert index.scan(f"x {full[:n]}{wrong} y\n") == []


def test_a_prose_field_of_the_key_is_not_a_value(key):
    """Values come through the exact-value sweep's own reader of the key."""
    values = _tracked_by_name().load_values()
    assert set(values) == {CLASS}
    assert sorted(values[CLASS]) == sorted(KEY[CLASS])


def test_mask_never_shows_the_run():
    builder = _builder()
    tracked = _tracked_by_name()
    index = builder.build_index(_key_values())
    token = _token(12)
    line = f"as its record says (`{token}`) and more"
    spans = [(s, e) for s, e, _k in index.spans(line)]
    shape = builder.mask(line, spans, tracked.redact)
    assert spans and "#" in shape, shape
    assert token not in shape and token.upper() not in shape, shape


# ---------------------------------------------------------------------------
# B. The pre-commit gate
# ---------------------------------------------------------------------------


def _pre_commit(repo: Path, monkeypatch, key_path: Path):
    gate = _load("pre_commit_identity_gate", "_pre_commit_digest")
    monkeypatch.setattr(gate, "REPO", repo)
    monkeypatch.setattr(gate._sweep(), "KEY_PATH", key_path)
    return gate


def test_the_pre_commit_gate_refuses_a_staged_digest(key, tmp_path, monkeypatch, capsys):
    repo = Repo(tmp_path / "work")
    token = _token(12)
    repo.write("notes.md", f"a heading\nas its record says (`{token}`)\n")
    gate = _pre_commit(repo.root, monkeypatch, key)
    assert gate.main() == 1
    err = capsys.readouterr().err
    assert f"notes.md:2  [{CLASS}]" in err, err
    assert "DIGEST PREFIX" in err, err
    assert token not in err and token.upper() not in err, "the gate printed the digest"


def test_the_pre_commit_gate_refuses_a_digest_in_a_staged_path_name(
        key, tmp_path, monkeypatch, capsys):
    repo = Repo(tmp_path / "work")
    token = _token(form="word", algorithm="md5")
    repo.write(f"report-{token}.md", "nothing in here\n")
    gate = _pre_commit(repo.root, monkeypatch, key)
    assert gate.main() == 1
    err = capsys.readouterr().err
    assert f"[{CLASS}]" in err and "path name" in err, err
    assert token not in err, "the gate printed the digest in the path"


def test_the_pre_commit_gate_passes_shas_and_pins(key, tmp_path, monkeypatch, capsys):
    repo = Repo(tmp_path / "work")
    pin = hashlib.sha256(b"a synthetic file's bytes\n").hexdigest()
    repo.write("notes.md", f"commit {repo.base} and {repo.base[:8]}; pin {pin[:12]} {pin}\n")
    gate = _pre_commit(repo.root, monkeypatch, key)
    assert gate.main() == 0
    err = capsys.readouterr().err
    assert "0 hits" in err and "digests" in err, err


# ---------------------------------------------------------------------------
# C. The tracked-file sweep
# ---------------------------------------------------------------------------


def _tracked_sweep(root: Path, files: list[str], monkeypatch, key_path: Path):
    tracked = _load("sweep_tracked_for_identity", "_tracked_digest")
    monkeypatch.setattr(tracked, "REPO", root)
    monkeypatch.setattr(tracked, "KEY_PATH", key_path)
    monkeypatch.setattr(tracked, "tracked", lambda: files)
    return tracked


def test_the_tracked_sweep_finds_a_digest_even_under_show(key, tmp_path, monkeypatch, capsys):
    (tmp_path / "notes.md").write_text(
        f"line one\ncited as {_token(10, 'spelling', 'sha1')} here\n", encoding="utf-8")
    (tmp_path / "clean.md").write_text("nothing\n", encoding="utf-8")
    tracked = _tracked_sweep(tmp_path, ["notes.md", "clean.md"], monkeypatch, key)
    monkeypatch.setattr(sys, "argv", ["prog", "--show"])
    assert tracked.main() == 1
    out = capsys.readouterr().out
    assert f"HIT notes.md:2 [{CLASS}]  digest-prefix" in out, out
    assert _token(10, "spelling", "sha1") not in out, "--show printed the digest"
    assert "clean.md" not in out, out


def test_the_tracked_sweep_passes_a_clean_tree(key, tmp_path, monkeypatch, capsys):
    pin = hashlib.sha256(b"x").hexdigest()
    (tmp_path / "clean.md").write_text(f"pin {pin[:12]} and {pin}\n", encoding="utf-8")
    tracked = _tracked_sweep(tmp_path, ["clean.md"], monkeypatch, key)
    monkeypatch.setattr(sys, "argv", ["prog"])
    assert tracked.main() == 0
    out = capsys.readouterr().out
    assert "PASS: 0 hits" in out and "digests:" in out, out


def test_the_tracked_sweep_masks_a_digest_bearing_path_in_an_exact_hit(
        key, tmp_path, monkeypatch, capsys):
    """A path holding a digest, in a file whose CONTENT holds an exact value:
    the exact half's hit line names the path, and --show prints the line, so
    both must mask the digest."""
    token = _token(12)
    (tmp_path / "notes").mkdir()
    rel = f"notes/{token}.md"
    (tmp_path / rel).write_text(f"a line naming {PLANTED['spelling'][0]} and {token}\n",
                                encoding="utf-8")
    tracked = _tracked_sweep(tmp_path, [rel], monkeypatch, key)
    monkeypatch.setattr(sys, "argv", ["prog", "--show"])
    assert tracked.main() == 1
    out = capsys.readouterr().out
    assert f"[{CLASS}]" in out, out
    assert token not in out and token.upper() not in out, "a digest reached the output"


# ---------------------------------------------------------------------------
# D. The blob sweep, read as its three consumers read it
# ---------------------------------------------------------------------------

#: The hit-line patterns of the sweep's readers, copied as CONTRACTS: the
#: orchestrator's ``sweep_new_only.py`` and the visibility tool's
#: ``_HIT_LINE``, ``_FAIL_LINE``, ``_PASS_LINE`` and ``_NEEDLES_LINE``. A
#: digest hit that either could not read would be a hit nobody counted.
NEW_ONLY_HIT = re.compile(r"^\s+([0-9a-f]{7,40})\s+(\S+?):(\d+)\s+\[(\w+)\]")
VISIBILITY_HIT = re.compile(r"^  ([0-9a-f]{7,64})  (.+):(\d+)  \[([^\]]*)\]  (.*)$")
FAIL_LINE = re.compile(r"^FAIL: (\d+) hit\(s\) in (\d+) distinct path\(s\)\.$", re.M)
PASS_LINE = re.compile(r"^PASS: 0 hits across (\d+) blobs, (\d+) needles\.$", re.M)
NEEDLES_LINE = re.compile(r"^needles: (\d+) spellings across (\d+) classes$", re.M)


def _blob_sweep(root: Path, monkeypatch):
    sweep = _load("sweep_blobs_for_identity", "_blob_digest")
    monkeypatch.setattr(sweep, "REPO", root)
    return sweep


def test_the_blob_sweep_reports_a_digest_its_readers_can_count(
        key, tmp_path, monkeypatch, capsys):
    repo = Repo(tmp_path / "work")
    token = _token(16, "nfkc_casefold", "sha256")
    tip = repo.commit({"notes.md": f"one\ntwo cites {token}\n"})
    sweep = _blob_sweep(repo.root, monkeypatch)
    assert sweep.main(["prog", f"{repo.base}..{tip}"]) == 1
    out = capsys.readouterr().out
    assert token not in out, "the blob sweep printed the digest"
    lines = out.splitlines()
    visible = [m for m in map(VISIBILITY_HIT.match, lines) if m]
    counted = [m for m in map(NEW_ONLY_HIT.match, lines) if m]
    failed = FAIL_LINE.search(out)
    assert failed and int(failed.group(1)) == len(visible) == len(counted) == 1, out
    assert (visible[0].group(2), visible[0].group(3), visible[0].group(4)) == (
        "notes.md", "2", CLASS), out
    assert counted[0].group(4) == CLASS, out


def test_the_blob_sweep_pass_line_is_unchanged_on_a_clean_range(
        key, tmp_path, monkeypatch, capsys):
    """Its readers match these lines EXACTLY; a reworded PASS line would void
    every visibility-tool open the day this lands."""
    repo = Repo(tmp_path / "work")
    tip = repo.commit({"notes.md": f"cites {repo.base} only\n"})
    sweep = _blob_sweep(repo.root, monkeypatch)
    assert sweep.main(["prog", f"{repo.base}..{tip}"]) == 0
    out = capsys.readouterr().out
    assert PASS_LINE.search(out) and NEEDLES_LINE.search(out), out
    assert "digests:" in out, out


def test_the_blob_sweep_leaves_digests_to_a_caller_that_asks(
        key, tmp_path, monkeypatch, capsys):
    """``digests=False`` is the pre-push gate's clause 2, whose digest clause
    judges the same content once, against what the remote already has."""
    repo = Repo(tmp_path / "work")
    tip = repo.commit({"notes.md": f"cites {_token(12)}\n"})
    sweep = _blob_sweep(repo.root, monkeypatch)
    assert sweep.main(["prog", f"{repo.base}..{tip}"], digests=False) == 0
    assert "digests: not run here" in capsys.readouterr().out


def test_the_blob_sweep_masks_a_digest_bearing_path_in_an_exact_hit(
        key, tmp_path, monkeypatch, capsys):
    """The exact half's hit line names the blob's path; a digest in that path
    is published text, so the line must carry it only as '#'."""
    repo = Repo(tmp_path / "work")
    token = _token(12)
    tip = repo.commit({f"notes-{token}.md": f"a line naming {PLANTED['spelling'][0]}\n"})
    sweep = _blob_sweep(repo.root, monkeypatch)
    assert sweep.main(["prog", f"{repo.base}..{tip}"]) == 1
    out = capsys.readouterr().out
    visible = [m for m in map(VISIBILITY_HIT.match, out.splitlines()) if m]
    failed = FAIL_LINE.search(out)
    assert failed and int(failed.group(1)) == len(visible) == 1, out
    assert token not in out, "the exact half's hit line printed the digest in its path"


# ---------------------------------------------------------------------------
# E. The pre-push gate: what a push would NEWLY publish
# ---------------------------------------------------------------------------


def _push(repo: Repo, lines: list[str], monkeypatch, capsys, remote: str = "origin"):
    gate = _load("pre_push_ref_gate", "_pre_push_digest")
    monkeypatch.chdir(repo.root)
    monkeypatch.setattr(sys, "stdin", io.StringIO("".join(f"{x}\n" for x in lines)))
    rc = gate.main(["pre-push", remote, "fixture-remote-url"])
    captured = capsys.readouterr()
    return rc, captured.out + captured.err


def _line(local_ref: str, sha: str, remote_ref: str, remote_sha: str = ZERO) -> str:
    return f"{local_ref} {sha} {remote_ref} {remote_sha}"


def test_a_master_push_carrying_a_digest_is_refused(key, tmp_path, monkeypatch, capsys):
    """Made with --no-verify, as a commit made elsewhere would be."""
    repo = Repo(tmp_path / "work")
    token = _token(12)
    sha = repo.commit({"notes.md": f"as its record says (`{token}`)\n"})
    rc, said = _push(repo, [_line("refs/heads/master", sha, "refs/heads/master", repo.base)],
                     monkeypatch, capsys)
    assert rc == 1, said
    assert "DIGEST PREFIX" in said and f"notes.md:1  [{CLASS}]" in said, said
    assert token not in said, "the gate printed the digest"


def test_a_ci_push_carrying_a_digest_is_refused(key, tmp_path, monkeypatch, capsys):
    repo = Repo(tmp_path / "work")
    repo.git("checkout", "-q", "-B", "lane", repo.base)
    token = _token(form="part", algorithm="sha1")
    sha = repo.commit({"notes.md": f"x {token} y\n"})
    rc, said = _push(repo, [_line("refs/heads/lane", sha, "refs/heads/ci/lane")],
                     monkeypatch, capsys)
    assert rc == 1, said
    assert "DIGEST PREFIX" in said, said
    assert token not in said, said


def test_a_digest_only_in_a_commit_message_is_refused(key, tmp_path, monkeypatch, capsys):
    repo = Repo(tmp_path / "work")
    token = _token(12, "line", "sha256")
    sha = repo.commit({"notes.md": "a clean line\n"}, message=f"record: pinned {token}")
    rc, said = _push(repo, [_line("refs/heads/master", sha, "refs/heads/master", repo.base)],
                     monkeypatch, capsys)
    assert rc == 1, said
    assert "(commit)" in said, said
    assert token not in said, said


def test_a_digest_only_in_a_new_path_name_is_refused(key, tmp_path, monkeypatch, capsys):
    """An IDENTICAL blob under a new name makes no new blob, only a new tree."""
    repo = Repo(tmp_path / "work")
    token = _token(12, "joined", "md5")
    repo.git("mv", "base.txt", f"base-{token}.txt")
    repo.git("commit", "-q", "--no-verify", "-m", "rename")
    sha = repo.git("rev-parse", "HEAD")
    rc, said = _push(repo, [_line("refs/heads/master", sha, "refs/heads/master", repo.base)],
                     monkeypatch, capsys)
    assert rc == 1, said
    assert "(a name in this tree)" in said, said
    assert token not in said, said


def test_a_digest_the_remote_already_has_is_not_refused_again(
        key, tmp_path, monkeypatch, capsys):
    """Judged against what the remote already has: an unchanged old blob is
    not newly published by a push that carries it forward."""
    token = _token(12)
    repo = Repo(tmp_path / "work", {"old.md": f"already public: {token}\n"})
    sha = repo.commit({"new.md": "a clean new line\n"})
    rc, said = _push(repo, [_line("refs/heads/master", sha, "refs/heads/master", repo.base)],
                     monkeypatch, capsys)
    assert rc == 0, said
    assert "0 hits" in said, said


def test_the_ref_override_does_not_lift_a_digest_refusal(key, tmp_path, monkeypatch, capsys):
    repo = Repo(tmp_path / "work")
    sha = repo.commit({"notes.md": f"x {_token(12)}\n"})
    monkeypatch.setenv("LINKEDIN_MCP_ALLOW_ANY_REF", "1")
    rc, said = _push(repo, [_line("refs/heads/master", sha, "refs/heads/master", repo.base)],
                     monkeypatch, capsys)
    assert rc == 1, said
    assert "does not lift" in said, said


def test_a_clean_master_push_is_allowed_and_says_what_it_read(
        key, tmp_path, monkeypatch, capsys):
    repo = Repo(tmp_path / "work")
    sha = repo.commit({"notes.md": f"cites {repo.base}\n"})
    rc, said = _push(repo, [_line("refs/heads/master", sha, "refs/heads/master", repo.base)],
                     monkeypatch, capsys)
    assert rc == 0, said
    assert "new object(s) read" in said and "0 hits" in said, said


def test_with_no_key_a_master_push_is_allowed_and_says_so(key, tmp_path, monkeypatch, capsys):
    """The master path must never DEPEND on the key: a fresh clone or a CI
    runner has none, and the orchestrator pushes master."""
    monkeypatch.setattr(_tracked_by_name(), "KEY_PATH", tmp_path / "no_such_key.json")
    repo = Repo(tmp_path / "work")
    sha = repo.commit({"notes.md": "clean\n"})
    rc, said = _push(repo, [_line("refs/heads/master", sha, "refs/heads/master", repo.base)],
                     monkeypatch, capsys)
    assert rc == 0, said
    assert "key is absent" in said, said
