"""The whole-tree navigation complement runs on a GitHub Actions runner or on its
own opt-in, ``LINKEDIN_RUN_NAV_COMPLEMENT=1``, and never on ``CI=1``.

WHY (lane hygiene30, 2026-11-29). The complement in
``tests/test_navigation_is_never_derived.py`` ran wherever ``CI`` was set, and
its skip message told every lane "CI=1 runs it here". Until hygiene30, ``CI=1``
also lifted ``tests/local_run_guard.py``, so the message taught the one habit
that defeated the guard. Now the complement has its own variable, and only a
real runner (``GITHUB_ACTIONS=true`` with ``RUNNER_OS`` set) runs it unasked.

HOW IT IS HELD: END TO END, on the real node. Each case runs pytest on the gated
test in a subprocess, with every runner marker and the opt-in removed from its
environment unless the case sets them, so the LOCAL behaviour is tested even when
this file runs on CI. It runs with ``--setup-only``: pytest decides a ``skipif``
in the setup phase, so a skip reads "1 skipped" with its ``-rs`` reason, and a
gate that lets the test through reads "no tests ran" (its setup passed, and its
body, a whole-tree parse of about 50 seconds on the shared box, is not called).
The body itself runs on CI, where ``scripts/ci_full_run_check.py`` refuses an
undeclared environment skip.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NODE = ("tests/test_navigation_is_never_derived.py"
        "::test_no_navigation_is_derived_through_another_module")
OPT_IN = "LINKEDIN_RUN_NAV_COMPLEMENT"

_SCRUBBED = ("CI", "GITHUB_ACTIONS", "RUNNER_OS", OPT_IN, "PYTEST_ADDOPTS",
             "PYTEST_XDIST_WORKER", "PYTEST_XDIST_WORKER_COUNT", "PYTEST_XDIST_TESTRUNUID",
             "PYTEST_CURRENT_TEST")


def _run(**env: str) -> tuple[int, str]:
    clean = {k: v for k, v in os.environ.items() if k.upper() not in _SCRUBBED}
    clean.update(env)
    done = subprocess.run(
        [sys.executable, "-m", "pytest", NODE, "-q", "-rs", "--setup-only",
         "-p", "no:randomly", "-p", "no:cacheprovider"],
        cwd=str(REPO), env=clean, capture_output=True, text=True, errors="replace",
        timeout=300)
    return done.returncode, done.stdout + done.stderr


def _let_through(code: int, out: str) -> None:
    """The gate let the test through: its setup passed, nothing was skipped."""
    assert code == 0 and "no tests ran" in out and "skipped" not in out, out[-1500:]


def test_ci_1_skips_the_complement_and_the_message_names_its_own_opt_in():
    code, out = _run(CI="1")
    assert code == 0 and "1 skipped" in out, out[-1500:]
    assert f"{OPT_IN}=1 runs it here" in out, out[-1500:]
    assert "CI=1" not in out, ("the skip message still tells lanes to set CI=1",
                               out[-1500:])


def test_the_opt_in_runs_the_complement():
    _let_through(*_run(**{OPT_IN: "1"}))


def test_a_github_runner_runs_the_complement_unasked():
    _let_through(*_run(GITHUB_ACTIONS="true", RUNNER_OS="Linux"))
