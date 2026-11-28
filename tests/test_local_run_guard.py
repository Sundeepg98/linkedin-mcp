"""``tests/local_run_guard.py`` refuses a distributed local run, and any local run
while a live session is on; CI is exempt.

WHY (lane hygiene29, 2026-11-29). The rule "locally: serial, never -n, nothing
during a live session" lived in each lane's own command line. Two lanes broke it
on 2026-11-28, one of them during live session 14c-bis.

THE HARNESS IS A REAL PROJECT IN A REAL REPOSITORY. One temp repository per
module: a main checkout holding ``pytest.ini``, a ``tests/conftest.py`` that
registers the guard the way this repository does, a COPY of the guard under test,
and a probe test module, with a linked worktree NESTED INSIDE it at
``.claude/worktrees/lane`` (this box's layout). Each case runs ``python -m pytest``
in a subprocess, in the main checkout or the worktree, with ``CI``,
``GITHUB_ACTIONS`` and ``RUNNER_OS`` removed from its environment unless the case
sets them, so the LOCAL behaviour is what is tested even when this file itself
runs on CI. Only a real GitHub runner is exempt (lane hygiene30, 2026-11-29):
``GITHUB_ACTIONS=true`` with ``RUNNER_OS`` set; bare ``CI`` is not.

The probe module writes a marker file when it is IMPORTED. A refused run must
leave no marker: the refusal comes before collection imports any test module.
Its first test can also raise the flag, for the case of a run that started
before the flag went up.

SHOWN FAILING against an empty guard module (master has no guard), and each
rule by its own mutant: the record of lane hygiene29 has the counts.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

GUARD = Path(__file__).resolve().parent / "local_run_guard.py"

#: Variables the subprocess must not inherit: the runner markers (each case sets
#: its own, and on CI an inherited RUNNER_OS would turn "GITHUB_ACTIONS alone"
#: into a real runner), pytest's and xdist's environment knobs, a PYTHONPATH that
#: could import this repository's ``tests`` package instead of the temp one, and
#: git's discovery redirects.
_SCRUBBED = ("CI", "GITHUB_ACTIONS", "RUNNER_OS", "PYTEST_ADDOPTS", "PYTHONPATH",
             "PYTEST_XDIST_WORKER", "PYTEST_XDIST_WORKER_COUNT", "PYTEST_XDIST_TESTRUNUID",
             "PYTEST_CURRENT_TEST", "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR",
             "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_CEILING_DIRECTORIES",
             "GIT_DISCOVERY_ACROSS_FILESYSTEM")

_PROBE = '''
import os
import pathlib

_MARKER = os.environ.get("PROBE_MARKER")
if _MARKER:
    pathlib.Path(_MARKER).write_text("imported", encoding="ascii")


def test_one():
    flag = os.environ.get("RAISE_FLAG_AT")
    if flag:
        path = pathlib.Path(flag)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"lane": "probe", "session": "mid-run", "since": "now"}',
                        encoding="ascii")


def test_two():
    pass
'''

#: What the live lane's runner writes into the flag.
_HELD = {"lane": "live-probe", "session": "s0", "since": "2026-11-29 00:00:00"}


def _env(**extra: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k.upper() not in _SCRUBBED}
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTEST_XDIST_AUTO_NUM_WORKERS="2")
    env.update(extra)
    return env


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=str(cwd), env=_env(), check=True,
                   capture_output=True, text=True, errors="replace")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def _project(root: Path) -> None:
    """The files of the temp project, as this repository lays them out."""
    _write(root / "pytest.ini", "[pytest]\ntestpaths = tests\npythonpath = .\n")
    _write(root / "tests" / "conftest.py", 'pytest_plugins = ("tests.local_run_guard",)\n')
    shutil.copyfile(GUARD, root / "tests" / "local_run_guard.py")
    _write(root / "tests" / "test_probe.py", _PROBE)
    _write(root / ".gitignore", "_state/\n.claude/\n")


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> SimpleNamespace:
    root = tmp_path_factory.mktemp("local-run-guard")
    main = root / "main"
    _project(main)
    _git(main, "init", "-q")
    _git(main, "config", "user.email", "nobody@example.invalid")
    _git(main, "config", "user.name", "nobody")
    _git(main, "config", "core.autocrlf", "false")
    _git(main, "add", "-A")
    _git(main, "commit", "-q", "-m", "base")
    wt = main / ".claude" / "worktrees" / "lane"
    _git(main, "worktree", "add", "-q", "-b", "lane", str(wt))
    loose = root / "loose"
    _project(loose)
    other = root / "other"
    other.mkdir()
    _git(other, "init", "-q")
    return SimpleNamespace(root=root, main=main, wt=wt, loose=loose, other=other)


@pytest.fixture
def tree(built, tmp_path) -> SimpleNamespace:
    """No flag anywhere before a case, and none left after it."""
    flags = [built.main / "_state" / "LIVE_SESSION_ON",
             built.wt / "_state" / "LIVE_SESSION_ON",
             built.root / "_state" / "LIVE_SESSION_ON",
             built.loose / "_state" / "LIVE_SESSION_ON"]
    for flag in flags:
        flag.unlink(missing_ok=True)
    built.marker = tmp_path / "imported"
    yield built
    for flag in flags:
        flag.unlink(missing_ok=True)


def _raise(flag: Path) -> None:
    _write(flag, json.dumps(_HELD))


def _run(tree, cwd: Path, *args: str, **env: str):
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:randomly", "-p", "no:cacheprovider",
         *args],
        cwd=str(cwd), env=_env(PROBE_MARKER=str(tree.marker), **env),
        capture_output=True, text=True, errors="replace", timeout=120)
    done.output = done.stdout + done.stderr
    return done


def _refused(done, words: str, tree) -> None:
    assert done.returncode == 4, done.output[-1500:]
    assert words in done.output, done.output[-1500:]
    assert "tests/local_run_guard.py" in done.output, done.output[-1500:]
    assert not tree.marker.exists(), "a test module was imported before the refusal"


def _ran(done, passed: int = 2) -> None:
    assert done.returncode == 0, done.output[-1500:]
    assert f"{passed} passed" in done.output, done.output[-1500:]


# ---------------------------------------------------------------------------
# 1. Distributed runs


def test_a_serial_run_with_no_session_runs(tree):
    _ran(_run(tree, tree.main))
    assert tree.marker.exists(), "the control's probe module was never imported"


@pytest.mark.parametrize("args", [("-n", "2"), ("-n", "auto"), ("--numprocesses=2",),
                                  ("--dist=load", "--tx=popen")],
                         ids=["-n 2", "-n auto", "--numprocesses=2", "--dist load"])
def test_a_distributed_run_is_refused_before_collection(tree, args):
    _refused(_run(tree, tree.main, *args), "LOCAL PYTEST IS SERIAL", tree)


def test_n_0_is_serial_and_runs(tree):
    _ran(_run(tree, tree.main, "-n", "0"))


#: What GitHub Actions sets on every runner (RUNNER_OS is Linux, Windows or macOS).
_A_GITHUB_RUNNER = {"GITHUB_ACTIONS": "true", "RUNNER_OS": "Linux"}

#: Markers short of a real runner (lane hygiene30, 2026-11-29). Bare CI is first:
#: a lane can set CI=1 by habit, and a skip message once told lanes to.
_SHORT_OF_A_RUNNER = {
    "CI=true": {"CI": "true"},
    "CI=1": {"CI": "1"},
    "GITHUB_ACTIONS alone": {"GITHUB_ACTIONS": "true"},
    "RUNNER_OS alone": {"RUNNER_OS": "Linux"},
    "GITHUB_ACTIONS=false with RUNNER_OS": {"GITHUB_ACTIONS": "false", "RUNNER_OS": "Linux"},
}


def test_a_github_runner_lets_a_distributed_run_through(tree):
    _ran(_run(tree, tree.main, "-n", "2", **_A_GITHUB_RUNNER))


@pytest.mark.parametrize("markers", list(_SHORT_OF_A_RUNNER.values()), ids=list(_SHORT_OF_A_RUNNER))
def test_a_marker_short_of_a_github_runner_is_no_exemption(tree, markers):
    _refused(_run(tree, tree.main, "-n", "2", **markers), "LOCAL PYTEST IS SERIAL", tree)


# ---------------------------------------------------------------------------
# 2. The live session's flag, the MAIN checkout's, found from git's common dir


@pytest.mark.parametrize("where", ["main", "wt"], ids=["in-the-main-checkout", "in-a-worktree"])
def test_a_live_session_refuses_a_serial_run(tree, where):
    _raise(tree.main / "_state" / "LIVE_SESSION_ON")
    done = _run(tree, getattr(tree, where))
    _refused(done, "A LIVE SESSION IS ON", tree)
    assert "lane live-probe" in done.output, done.output[-1500:]


@pytest.mark.parametrize("decoy", ["the-worktrees-own", "above-the-main-checkout"])
def test_a_flag_that_is_not_the_main_checkouts_is_not_read(tree, decoy):
    """A walk up from the worktree's tests/ reaches each of these first."""
    if decoy == "the-worktrees-own":
        _raise(tree.wt / "_state" / "LIVE_SESSION_ON")
    else:
        _raise(tree.root / "_state" / "LIVE_SESSION_ON")
    _ran(_run(tree, tree.wt))


def test_a_github_runner_lets_a_run_through_a_live_session(tree):
    _raise(tree.main / "_state" / "LIVE_SESSION_ON")
    _ran(_run(tree, tree.wt, **_A_GITHUB_RUNNER))


def test_ci_1_does_not_lift_the_live_session_rule(tree):
    _raise(tree.main / "_state" / "LIVE_SESSION_ON")
    _refused(_run(tree, tree.wt, CI="1"), "A LIVE SESSION IS ON", tree)


def test_a_run_stops_before_its_next_test_when_the_flag_goes_up(tree):
    """Its first test raises the flag; the second, collected, must never run."""
    flag = tree.main / "_state" / "LIVE_SESSION_ON"
    done = _run(tree, tree.main, RAISE_FLAG_AT=str(flag))
    assert done.returncode == 2, done.output[-1500:]
    assert "A LIVE SESSION IS ON" in done.output, done.output[-1500:]
    assert "1 passed" in done.output and "2 passed" not in done.output, done.output[-1500:]


def test_a_redirecting_git_environment_cannot_hide_the_flag(tree):
    """GIT_DIR names another repository, the way a hook's environment names its
    own; asked with it, git would place the run there, where no flag is up."""
    _raise(tree.main / "_state" / "LIVE_SESSION_ON")
    _refused(_run(tree, tree.wt, GIT_DIR=str(tree.other / ".git")), "A LIVE SESSION IS ON", tree)


# ---------------------------------------------------------------------------
# 3. When git cannot answer


def test_outside_any_git_work_tree_only_the_serial_rule_applies(tree):
    """No checkout, so no flag to honour, even one a walk up would find."""
    _raise(tree.loose / "_state" / "LIVE_SESSION_ON")
    _ran(_run(tree, tree.loose))
    tree.marker.unlink()  # the serial run above imported the probe, as it should
    _refused(_run(tree, tree.loose, "-n", "2"), "LOCAL PYTEST IS SERIAL", tree)


def test_when_git_cannot_run_the_run_is_refused(tree):
    """A guard that cannot see the flag must not report that it is down."""
    done = _run(tree, tree.main, PATH=str(Path(sys.executable).parent))
    _refused(done, "THE LIVE-SESSION FLAG CANNOT BE CHECKED", tree)


def test_help_is_not_a_run(tree):
    _raise(tree.main / "_state" / "LIVE_SESSION_ON")
    done = _run(tree, tree.main, "--help")
    assert done.returncode == 0, done.output[-1500:]
    assert not tree.marker.exists()
