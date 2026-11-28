"""Every job in ``.github/workflows/ci.yml`` names its own ``timeout-minutes``.

WHY (lane hygiene29, 2026-11-29). With no ``timeout-minutes`` a job may hold a
runner for GitHub's default of 360 minutes. In run 46159946074 (attempt 1) a
Windows shard held one for 31.33 minutes, until it was cancelled by hand: its
Chromium download took 14.98 minutes and its test step was still running at
9.82. A green Windows shard takes at most 4.23 and 7.12 minutes for those two
steps, over all 40 full-matrix runs read for this lane.

WHAT IS HELD, from durations read by run id (``completedAt - startedAt``, the
time a job holds a runner, which is what ``timeout-minutes`` bounds):

* the shard job's bound is at least twice the slowest shard of the last five
  full-matrix runs, 9.73 minutes (run 46178148500, Windows shard 3), so a
  healthy shard is never cut;
* no job's bound exceeds an hour, so none is the 6-hour default in disguise.

The record of lane hygiene29, section 2, lists every run read, the lane fast
path's and the read-map recording's shards, and the three small jobs.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "ci.yml"

#: The slowest shard of the last five full-matrix runs before this lane
#: (46178148500, 46176755925, 46175065408, 46170709637, 46169157987), in minutes.
SLOWEST_MEASURED_SHARD = 9.73

#: No job may be bounded above this, in minutes: the default is 360.
CEILING = 60

#: THE CHROMIUM INSTALL STEP'S OWN BOUND (lane hygiene30, 2026-11-29). Its worst
#: healthy time over every green shard of 49 runs read by id is 4.23 minutes
#: (run 46030101439, Windows shard 4; ubuntu at most 0.80). The hung shard of run
#: 46159946074, attempt 1, spent 14.98 minutes in it.
CHROMIUM_STEP = "Install the Chromium binary"
WORST_HEALTHY_CHROMIUM_INSTALL = 4.23


def _jobs() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]


def test_the_workflow_has_the_jobs_this_file_expects():
    """Control: the shard job is found by its key, so a rename fails here
    rather than leaving the room check below reading nothing."""
    assert "test" in _jobs(), sorted(_jobs())


@pytest.mark.parametrize("job", sorted(_jobs()))
def test_every_job_names_a_timeout(job):
    bound = _jobs()[job].get("timeout-minutes")
    assert isinstance(bound, int) and not isinstance(bound, bool), (
        f"ci.yml job {job!r} has timeout-minutes {bound!r}; without one it may "
        f"hold a runner for GitHub's default of 360 minutes")
    assert 1 <= bound <= CEILING, (job, bound)


def test_the_shard_job_has_room_for_its_slowest_measured_shard():
    bound = _jobs()["test"].get("timeout-minutes")
    assert isinstance(bound, int) and bound >= 2 * SLOWEST_MEASURED_SHARD, (
        f"the shard job's timeout-minutes is {bound!r}; the slowest measured shard "
        f"took {SLOWEST_MEASURED_SHARD} minutes, so the bound must be at least twice "
        f"that. Re-measure (lane hygiene29's record, section 2) before lowering it.")


def test_the_chromium_install_step_names_its_own_timeout():
    """A stuck download fails at its own step, inside the shard's bound, rather
    than taking the whole shard's 20 minutes with it."""
    steps = [step for step in _jobs()["test"]["steps"] if step.get("name") == CHROMIUM_STEP]
    assert len(steps) == 1, [step.get("name") for step in _jobs()["test"]["steps"]]
    bound = steps[0].get("timeout-minutes")
    job_bound = _jobs()["test"].get("timeout-minutes")
    assert isinstance(bound, int) and not isinstance(bound, bool), (
        f"the {CHROMIUM_STEP!r} step has timeout-minutes {bound!r}")
    assert 2 * WORST_HEALTHY_CHROMIUM_INSTALL <= bound < job_bound, (
        f"the step's bound is {bound}; it must be at least twice its worst healthy "
        f"time, {WORST_HEALTHY_CHROMIUM_INSTALL} minutes, and below the shard's own "
        f"bound, {job_bound}")
