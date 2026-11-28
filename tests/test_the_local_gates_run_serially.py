"""The two local gates ask pytest for ONE SERIAL run: no ``-n``, no ``--dist``, no retry.

WHY (lane hygiene30, 2026-11-29). ``scripts/impact_gate.py`` and
``scripts/pre_commit_boundary_gate.py`` asked for ``-n auto --dist loadfile``
once a plan reached five files, and retried serially on any exit other than 0
or 1. Since hygiene29, ``tests/local_run_guard.py`` refuses every local ``-n``
with exit 4. So their parallel branch could only be refused and then retried,
after a message that blamed a missing plugin. Local runs are serial by the
standing rules, so both gates now ask for a serial run, once.

HOW. Each gate's pytest call is captured by replacing the ``subprocess`` module
the gate calls with a recorder, on a plan of six files (above the old threshold
of five), and on the impact gate's full-suite path. The recorder answers exit 4,
the guard's refusal, so a gate that still retries makes a second call.
"""

from __future__ import annotations

import subprocess
import sys
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import impact_gate  # noqa: E402
import pre_commit_boundary_gate as boundary  # noqa: E402

#: Six files: above the old parallel threshold of five.
PLAN = [f"tests/test_planted_{i}.py" for i in range(6)]

#: Six test files that exist in this tree, for the boundary gate, which drops a
#: planned file that does not.
STAGED = ["tests/test_readonly.py", "tests/test_local_run_guard.py",
          "tests/test_every_ci_job_has_a_timeout.py", "tests/test_ci_fast_lane.py",
          "tests/test_the_nav_complement_has_its_own_opt_in.py",
          "tests/test_resolve_instruments_order.py"]

_DISTRIBUTING = ("-n", "--numprocesses", "--dist", "-d", "--tx")


def _recorder(monkeypatch, module, returncode: int) -> list[list[str]]:
    """Replace the module's ``subprocess`` with one whose ``run`` records and answers."""
    calls: list[list[str]] = []

    def run(argv, *args, **kwargs):
        calls.append([str(a) for a in argv])
        return subprocess.CompletedProcess(argv, returncode, "1 passed in 0.01s\n", "")

    fake = types.SimpleNamespace(**{name: getattr(subprocess, name)
                                    for name in dir(subprocess) if not name.startswith("_")})
    fake.run = run
    monkeypatch.setattr(module, "subprocess", fake)
    return calls


def _pytest_runs(calls: list[list[str]]) -> list[list[str]]:
    return [argv for argv in calls if "pytest" in argv]


def _distributes(argv: list[str]) -> list[str]:
    return [a for a in argv
            if a in _DISTRIBUTING or a.startswith(("--numprocesses=", "--dist=", "--tx="))]


def test_the_boundary_gate_still_has_six_files_to_plan():
    """Control: the staged files exist, so the plan below really has six."""
    missing = [name for name in STAGED if not (boundary.REPO / name).exists()]
    assert missing == [], missing


@pytest.mark.parametrize("full", [False, True], ids=["six-file-plan", "full-suite"])
def test_the_impact_gate_asks_for_one_serial_run(monkeypatch, full):
    calls = _recorder(monkeypatch, impact_gate, returncode=4)
    impact_gate.run_plan([] if full else PLAN, full)
    runs = _pytest_runs(calls)
    assert len(runs) == 1, ("one pytest run, and no retry", runs)
    assert _distributes(runs[0]) == [], runs[0]


def test_the_boundary_gate_asks_for_one_serial_run(monkeypatch):
    monkeypatch.setattr(boundary, "staged_paths", lambda: list(STAGED))
    monkeypatch.setattr(boundary, "coupled_test_files", lambda tests: [])
    monkeypatch.setattr(boundary, "PYTHON", Path(sys.executable))
    calls = _recorder(monkeypatch, boundary, returncode=4)
    boundary.main()
    runs = _pytest_runs(calls)
    assert len(runs) == 1, ("one pytest run, and no retry", runs)
    assert _distributes(runs[0]) == [], runs[0]
    planned = [Path(arg).as_posix() for arg in runs[0]]
    assert all(any(arg.endswith(name) for arg in planned) for name in STAGED), runs[0]
