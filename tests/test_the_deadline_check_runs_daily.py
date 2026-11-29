"""The C17 deadline check runs DAILY, on master, with its alarm on (ruling DEADLINE-CHECK-RUNS-DAILY).

The team lead's answer to the cold boundary review's F2 (b), 2026-11-29: a daily scheduled CI run of
``scripts/check_scheduled_test_posts.py``, failing loudly on any overdue or near-miss line, and
shown red on a seeded overdue line BEFORE S-1 ever schedules a post. The suite's own run over the
tracked records fails on an overdue post too, but only when somebody pushes: a push is not a
clock, and on a quiet day an overdue post would publish on its date with nothing raised.

What a test on this side of GitHub can show, and this file does:

* the workflow exists, is scheduled DAILY, runs on master only, has a timeout, and only reads;
* its check step is the script with NO ``--no-overdue`` -- the alarm is the job -- and it runs on
  every trigger;
* each line its seed step plants turns the SAME check red: the overdue seed exits 2 and the
  near-miss seed exits 1, run here over a folder holding only that line; and the check over the
  tracked records is green today.

What it cannot show is a red run ON GITHUB: a dispatch needs the workflow on the default branch.
That run is owed once this lands and before S-1: dispatch it on master with ``seed=overdue``.

RED FIRST: on the branch before this lane's F2 (b) commit, no such workflow existed, and every
test below failed.
"""
from __future__ import annotations

import pathlib
import re
import subprocess
import sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "deadline-check.yml"
SCRIPT = ROOT / "scripts" / "check_scheduled_test_posts.py"
CHECK = "python scripts/check_scheduled_test_posts.py"


def _workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _on(workflow: dict) -> dict:
    """The triggers. YAML 1.1 reads a bare ``on`` key as the boolean True."""
    return workflow.get("on", workflow.get(True))


def _job() -> dict:
    return _workflow()["jobs"]["deadline"]


def _seed_step() -> tuple[dict, dict[str, str]]:
    steps = [s for s in _job()["steps"] if "SEED" in s.get("env", {})]
    assert len(steps) == 1, "one seed step"
    lines = dict(re.findall(r"^\s*(\w+)\)\s+line='([^']*)'", steps[0]["run"], re.M))
    return steps[0], lines


def test_the_workflow_exists_and_is_scheduled_daily():
    assert WORKFLOW.is_file(), "no daily deadline workflow"
    crons = [entry["cron"] for entry in _on(_workflow())["schedule"]]
    assert len(crons) == 1, crons
    minute, hour, day, month, weekday = crons[0].split()
    assert (day, month, weekday) == ("*", "*", "*"), "every day: " + crons[0]
    assert minute.isdigit() and hour.isdigit(), crons[0]


def test_it_runs_on_master_only_and_never_on_a_ci_ref():
    """MASTER ONLY: ``scripts/lane_ci.py`` reads a lane's verdict by sha and event with no
    workflow filter, so a second workflow on a ci/ ref is a run that reader could take."""
    workflow = _workflow()
    on = _on(workflow)
    assert on["push"]["branches"] == ["master"]
    assert set(on) == {"push", "schedule", "workflow_dispatch"}, set(on)
    job = _job()
    assert job["if"] == "github.ref == 'refs/heads/master'"
    assert isinstance(job["timeout-minutes"], int) and job["timeout-minutes"] <= 10
    assert workflow["permissions"] == {"contents": "read"}


def test_its_check_step_is_the_script_with_the_alarm_on():
    steps = [s for s in _job()["steps"] if "check_scheduled_test_posts.py" in s.get("run", "")]
    assert len(steps) == 1, "one check step"
    step = steps[0]
    assert step["run"].strip() == CHECK, step["run"]
    assert "--no-overdue" not in step["run"]
    assert "if" not in step and "continue-on-error" not in step, "it runs, and fails, on every trigger"


def test_the_seed_step_plants_only_on_a_dispatch_and_only_in_the_runner():
    step, lines = _seed_step()
    assert step["if"] == "github.event_name == 'workflow_dispatch' && inputs.seed != 'none'"
    assert set(lines) == {"overdue", "near_miss"}, lines
    assert "> _audit/" in step["run"] and "git " not in step["run"], "written in the runner, never committed"
    seed = _on(_workflow())["workflow_dispatch"]["inputs"]["seed"]
    assert seed["default"] == "none" and set(seed["options"]) == {"none", "overdue", "near_miss"}
    order = [s.get("name", "") for s in _job()["steps"]]
    assert order.index(step["name"]) < next(i for i, s in enumerate(_job()["steps"])
                                            if CHECK in s.get("run", "")), "the seed is planted first"


@pytest.mark.parametrize("seed, code", [("overdue", 2), ("near_miss", 1)])
def test_each_seed_turns_the_same_check_red(tmp_path, seed, code):
    _step, lines = _seed_step()
    (tmp_path / "9999-12-31-seeded-demonstration.md").write_text(
        "# A SEEDED DEMONSTRATION\n\n" + lines[seed] + "\n", encoding="utf-8")
    run = subprocess.run([sys.executable, str(SCRIPT), "--records", str(tmp_path)],
                         capture_output=True, text=True, timeout=60)
    assert run.returncode == code, run.stdout + run.stderr


def test_the_same_check_over_the_tracked_records_is_green_today():
    run = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True,
                         timeout=60, cwd=ROOT)
    assert run.returncode == 0, run.stdout + run.stderr
