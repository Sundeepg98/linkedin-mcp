"""A local pytest run is serial, and no local run competes with a live session.

THE RULE THIS FILE MAKES STRUCTURAL (lane hygiene29, 2026-11-29). The lane
standing rules (THE BOX) say: locally, only the test files you touched,
SERIALLY, never ``-n``; and nothing runs while the main checkout's
``_state/LIVE_SESSION_ON`` exists, because a live session's presses are
timing-sensitive and several lanes share this 4-core box. On 2026-11-28 two
lanes ran local ``pytest -n 4`` anyway: one at 21:25-21:27, during live
session 14c-bis, and another for its identity test. Each lane's check of the
rule lived in its own command line, so it held only where that lane
remembered it. Here pytest itself refuses:

* (a) a DISTRIBUTED run (``-n``/``--numprocesses`` above 0, or ``--dist``),
  unless it runs on a GitHub Actions runner;
* (b) ANY run while the MAIN checkout's ``_state/LIVE_SESSION_ON`` exists,
  unless it runs on a GitHub Actions runner. A run that started before the flag
  went up stops before its next test.

ONLY A REAL GITHUB RUNNER IS EXEMPT (lane hygiene30, 2026-11-29):
``GITHUB_ACTIONS`` is ``true`` AND ``RUNNER_OS`` is set. GitHub Actions sets
both on every runner (``RUNNER_OS`` is Linux, Windows or macOS), and the suite's
own shards run ``-n auto`` there. Bare ``CI`` is NOT an exemption, whatever its
value. It was until hygiene30, and a lane can set ``CI=1`` by habit: the
navigation complement's skip message told lanes "CI=1 runs it here".

Both refusals come in ``pytest_configure``, before collection imports a single
test module. They raise ``pytest.UsageError``, so pytest prints the reason and
exits 4. A run stopped mid-way exits 2 (interrupted). ``--help`` is not a run
and is let through.

THE MAIN CHECKOUT is the parent of git's common dir (``git rev-parse
--git-common-dir``, asked from this file's own directory), the convention of
the repo's hooks and ``scripts/lane_ci.py``. It is NEVER found by walking up the
tree, which answers with whatever a directory above happens to hold: a planted
marker file once moved another guard's ledger that way. So a run in any
worktree is judged by the MAIN checkout's flag, and a
``_state/LIVE_SESSION_ON`` that sits anywhere else (in a worktree, or above the
checkout) is not read. Git runs with the variables that redirect its discovery
removed, so a hook's ``GIT_DIR`` cannot point it at another repository.

WHEN GIT CANNOT ANSWER. Outside any git work tree there is no main checkout and
no flag to honour, so only rule (a) applies. If git cannot run at all, or fails
for another reason, the flag cannot be checked, and the run is refused: a
guard that cannot see the flag must not report that it is down.

RESIDUALS, named and accepted (lane hygiene30, 2026-11-29):

* GIT MISSING FROM PATH REFUSES EVERY LOCAL RUN. That is the fail-closed branch
  above, by design: on such a machine the suite runs on CI, not locally.
* A BARE REPOSITORY WITH WORKTREES, or one made with ``--separate-git-dir``,
  MISPLACES THE FLAG. There the parent of git's common dir is not the main
  checkout, so the flag is looked for in the wrong place, found absent, and the
  run is let through. This box's layout is a standard clone with its worktrees
  nested inside it, which the tests build.
* A lane that sets ``GITHUB_ACTIONS=true`` and ``RUNNER_OS`` itself gets past the
  guard. That is a deliberate act, not a habit, and the guard does not try to
  stop it.
"""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
from typing import Any, Optional

import pytest

#: Where the live lane's runner raises its flag, under the main checkout.
FLAG = pathlib.PurePosixPath("_state", "LIVE_SESSION_ON")

#: Variables that move git's repository discovery away from the directory it is run in.
_REDIRECTING = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                "GIT_OBJECT_DIRECTORY", "GIT_CEILING_DIRECTORIES",
                "GIT_DISCOVERY_ACROSS_FILESYSTEM")

_RULE = ("The lane standing rules (THE BOX): locally, only the test files you "
         "touched, SERIALLY, never -n, and nothing while a live session is on. "
         "Everything else runs on your lane CI (scripts/lane_ci.py push, then "
         "wait <sha>). Only a GitHub Actions runner (GITHUB_ACTIONS=true with "
         "RUNNER_OS set) is exempt; CI=1 is not. "
         "Refused by tests/local_run_guard.py.")

_FLAG_KEY = pytest.StashKey[Optional[pathlib.Path]]()


def on_a_github_runner(environ: Any = None) -> bool:
    """True on a GitHub Actions runner: ``GITHUB_ACTIONS`` is ``true`` and
    ``RUNNER_OS`` is set. Bare ``CI`` never counts."""
    environ = os.environ if environ is None else environ
    return ((environ.get("GITHUB_ACTIONS") or "").strip().lower() == "true"
            and bool((environ.get("RUNNER_OS") or "").strip()))


def distribution(option: Any) -> Optional[str]:
    """How this run is distributed, as the user would spell it, or None.

    Read after xdist's own ``pytest_cmdline_main`` (``tryfirst``), which turns
    ``-n auto`` into a count and sets ``--dist load`` for any ``-n`` above 0.
    Without xdist neither option exists, and the run is serial.
    """
    workers = getattr(option, "numprocesses", None)
    if workers not in (None, 0, "0"):
        return f"-n {workers}"
    dist = getattr(option, "dist", None)
    if dist not in (None, "no"):
        return f"--dist {dist}"
    return None


def main_checkout(start: pathlib.Path) -> tuple[Optional[pathlib.Path], str]:
    """(the main checkout, or None, and an account of how it was found).

    None with the account "not in a git work tree" means there is no checkout
    to judge; None with any other account means git could not answer.
    """
    env = {k: v for k, v in os.environ.items() if k.upper() not in _REDIRECTING}
    env.update(LC_ALL="C", LANGUAGE="C")  # git's own words, so they can be read
    try:
        done = subprocess.run(["git", "-C", str(start), "rev-parse", "--git-common-dir"],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=env, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"git could not run ({type(exc).__name__}: {exc})"
    if done.returncode:
        said = done.stderr.strip()
        if "not a git repository" in said.lower():
            return None, "not in a git work tree"
        return None, f"git failed (exit {done.returncode}): {said[:300]}"
    common = (start / done.stdout.strip()).resolve()
    return common.parent, f"the parent of git's common dir {common}"


def _holder(flag: pathlib.Path) -> str:
    """Who raised the flag, from the live runner's JSON, or that it cannot say."""
    try:
        held = json.loads(flag.read_text(encoding="utf-8"))
        return "lane {lane}, session {session}, since {since}".format(
            lane=held.get("lane", "?"), session=held.get("session", "?"),
            since=held.get("since", "?"))
    except (OSError, ValueError, AttributeError):
        return "its contents are not the live runner's JSON"


def _live_refusal(flag: pathlib.Path) -> str:
    return (f"A LIVE SESSION IS ON: {flag} exists ({_holder(flag)}). No local test "
            f"run competes with a live session's presses; wait for the flag to come "
            f"down, or run on your lane CI. {_RULE}")


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: Any) -> None:
    config.stash[_FLAG_KEY] = None
    if on_a_github_runner() or getattr(config.option, "help", False):
        return
    asked = distribution(config.option)
    if asked:
        raise pytest.UsageError(
            f"LOCAL PYTEST IS SERIAL: this run asked for {asked}. {_RULE}")
    main, how = main_checkout(pathlib.Path(__file__).resolve().parent)
    if main is None:
        if how == "not in a git work tree":
            return
        raise pytest.UsageError(
            f"THE LIVE-SESSION FLAG CANNOT BE CHECKED: the main checkout could not "
            f"be found ({how}). {_RULE}")
    flag = main.joinpath(*FLAG.parts)
    if flag.exists():
        raise pytest.UsageError(_live_refusal(flag))
    config.stash[_FLAG_KEY] = flag


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_protocol(item: Any, nextitem: Any) -> None:
    """A run that started before the flag went up stops before its next test."""
    flag = item.config.stash.get(_FLAG_KEY, None)
    if flag is not None and flag.exists():
        pytest.exit(_live_refusal(flag), returncode=pytest.ExitCode.INTERRUPTED)
