"""The C17 deadline: a scheduled TEST post's window, held to its two numbers.

Lane deletes33, 2026-11-29 (the team lead's PHASE2 note, item 2, and the
rulings ONE-LINKEDIN-SIDE-SCHEDULE-IS-ONE-WRITE and
ONE-SCHEDULED-TEST-POST-BEFORE-ITS-DELETE): a check refuses a schedule closer
than 30 days, and a scheduled test post must carry a dated "delete by" line at
least 7 days before its date. ``linkedin_server/schedule_window.py`` holds the
rules; ``scripts/check_scheduled_test_posts.py`` reads the records for the
lines.

SHOWN FAILING: every rule below is driven at a planted case that must refuse,
beside the case that must pass, so no rule is seen only passing.
"""
from __future__ import annotations

import datetime as dt
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from linkedin_server import schedule_window as sw  # noqa: E402


def _at(text: str) -> dt.datetime:
    return dt.datetime.strptime(text, "%Y-%m-%dT%H:%M")


# ---------------------------------------------------------------------------
# 1. The two numbers, and the slot
# ---------------------------------------------------------------------------


def test_the_two_numbers_are_the_ruling_s():
    assert sw.MIN_DAYS_OUT == 30
    assert sw.DELETE_BY_MARGIN_DAYS == 7


@pytest.mark.parametrize(
    "text, ok",
    [
        ("2027-01-05T10:00", True),
        ("2027-1-5T10:00", False),
        ("2027-01-05 10:00", False),
        ("2027-01-05T10:00:00", False),
        ("2027-02-30T10:00", False),
        ("Jane Doe", False),
        ("", False),
    ],
)
def test_a_slot_is_one_strict_local_date_and_time(text, ok):
    assert (sw.parse_slot(text) is not None) is ok, text


# ---------------------------------------------------------------------------
# 2. A schedule closer than 30 days is refused
# ---------------------------------------------------------------------------


def test_a_schedule_thirty_days_out_passes():
    now = _at("2026-11-30T09:00")
    assert sw.schedule_refusal(_at("2026-12-30T09:00"), now) is None
    assert sw.schedule_refusal(_at("2027-01-05T10:00"), now) is None


@pytest.mark.parametrize(
    "fires",
    ["2026-12-30T08:59", "2026-12-01T09:00", "2026-11-30T09:00", "2026-11-29T09:00"],
)
def test_a_schedule_closer_than_thirty_days_is_refused(fires):
    refusal = sw.schedule_refusal(_at(fires), _at("2026-11-30T09:00"))
    assert refusal is not None and "30" in refusal, fires


def test_the_delete_by_date_is_seven_days_before_the_post_fires():
    assert sw.delete_by(dt.date(2027, 1, 5)) == dt.date(2026, 12, 29)


@pytest.mark.parametrize(
    "delete_by, ok",
    [("2026-12-29", True), ("2026-12-01", True), ("2026-12-30", False), ("2027-01-05", False)],
)
def test_a_delete_by_closer_than_seven_days_is_refused(delete_by, ok):
    refusal = sw.delete_by_refusal(dt.date(2027, 1, 5), dt.date.fromisoformat(delete_by))
    assert (refusal is None) is ok, delete_by


# ---------------------------------------------------------------------------
# 3. The record line, and its problems
# ---------------------------------------------------------------------------

GOOD = "SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05 delete_by=2026-12-29"


def _problems(line: str) -> list[str]:
    posts, malformed = sw.parse_lines(line + "\n", "plant.md")
    problems = list(malformed)
    for post in posts:
        problems += sw.post_problems(post)
    return problems


def test_a_good_line_parses_and_has_no_problem():
    posts, malformed = sw.parse_lines("prose\n" + GOOD + "\nmore prose\n", "plant.md")
    assert malformed == []
    assert len(posts) == 1
    post = posts[0]
    assert (post.scheduled, post.fires, post.delete_by, post.deleted) == (
        dt.date(2026, 11, 30), dt.date(2027, 1, 5), dt.date(2026, 12, 29), None,
    )
    assert sw.post_problems(post) == []


@pytest.mark.parametrize(
    "line, expect",
    [
        # 29 days out: the 30-day rule.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2026-12-29 delete_by=2026-12-22", "30"),
        # 6 days of margin: the 7-day rule.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05 delete_by=2026-12-30", "7"),
        # a delete-by before the post was even scheduled.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05 delete_by=2026-11-29", "before"),
        # deleted after it fired: it was published.
        (GOOD + " deleted=2027-01-06", "fired"),
        # no delete_by at all: the line is malformed, not silently skipped.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05", "malformed"),
        # a date that is not a date.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-02-30 delete_by=2026-12-29", "malformed"),
    ],
)
def test_each_line_rule_is_shown_failing(line, expect):
    problems = _problems(line)
    assert any(expect in p for p in problems), (line, problems)


def test_an_open_post_is_overdue_only_after_its_delete_by_date():
    posts, _ = sw.parse_lines(GOOD, "plant.md")
    post = posts[0]
    assert sw.overdue(post, dt.date(2026, 12, 29)) is False
    assert sw.overdue(post, dt.date(2026, 12, 30)) is True
    closed, _ = sw.parse_lines(GOOD + " deleted=2026-12-10", "plant.md")
    assert sw.overdue(closed[0], dt.date(2027, 3, 1)) is False


# ---------------------------------------------------------------------------
# 4. The script over the records
# ---------------------------------------------------------------------------

SCRIPT = ROOT / "scripts" / "check_scheduled_test_posts.py"


def _run(folder: pathlib.Path, today: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--records", str(folder), "--today", today],
        capture_output=True, text=True, timeout=60,
    )


def test_the_script_is_loud_on_an_empty_record_set(tmp_path):
    (tmp_path / "a.md").write_text("no scheduled post here\n", encoding="utf-8")
    run = _run(tmp_path, "2026-11-30")
    assert run.returncode == 0, run.stderr
    assert "0 scheduled test post" in run.stdout


def test_the_script_passes_a_good_line(tmp_path):
    (tmp_path / "a.md").write_text(GOOD + "\n", encoding="utf-8")
    run = _run(tmp_path, "2026-12-01")
    assert run.returncode == 0, run.stdout + run.stderr
    assert "1 scheduled test post" in run.stdout


def test_the_script_refuses_a_bad_line(tmp_path):
    (tmp_path / "a.md").write_text(
        "SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2026-12-29 delete_by=2026-12-22\n",
        encoding="utf-8",
    )
    run = _run(tmp_path, "2026-12-01")
    assert run.returncode == 1, run.stdout + run.stderr


def test_the_script_raises_an_overdue_post(tmp_path):
    (tmp_path / "a.md").write_text(GOOD + "\n", encoding="utf-8")
    run = _run(tmp_path, "2026-12-30")
    assert run.returncode == 2, run.stdout + run.stderr
    assert "OVERDUE" in run.stdout


def test_the_tracked_records_hold_no_bad_line():
    """The live check: every SCHEDULED-TEST-POST line in the tracked records.
    Today none exists (nothing is scheduled), and the script says so."""
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "--records", str(ROOT / "_audit"), "--no-overdue"],
        capture_output=True, text=True, timeout=60,
    )
    assert run.returncode == 0, run.stdout + run.stderr
