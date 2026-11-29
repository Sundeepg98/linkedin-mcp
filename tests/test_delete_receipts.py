"""A delete's receipt reads by DIFFERENTIAL, and refuses an ambiguous target.

Lane deletes33, 2026-11-29, on the ruling DELETE-RECEIPTS-BY-DIFFERENTIAL (the
team lead's Q6): the first fire measures each absent state, and every receipt
reads by differential only. ``linkedin_server/delete_receipts.py`` is the
rule: the target present EXACTLY ONCE before the act, on a surface the reader
could see; then ABSENT after it, on a FRESH re-read by the same reader. Any
other pair is not a deletion, whatever it looks like.

SHOWN FAILING: :func:`test_each_weaker_receipt_is_caught` plants the receipts a
reviewer would be tempted by -- absence alone, absence on the same page, a
blind reader read as absence, a doubled target -- and each must disagree with
the shipped verdict on at least one case below.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from linkedin_server import delete_receipts as dr  # noqa: E402

R = dr.Reading


def _cases() -> list[tuple[str, "dr.Reading", "dr.Reading", object]]:
    """(name, before, after, the performed value the receipt must report)."""
    return [
        ("deleted", R(1, True, True), R(0, True, True), True),
        ("still_there", R(1, True, True), R(1, True, True), False),
        ("absent_on_the_same_page", R(1, True, True), R(0, True, False), "unknown"),
        ("blind_after", R(1, True, True), R(0, False, True), "unknown"),
        ("unread_after", R(1, True, True), R(None, True, True), "unknown"),
        ("doubled_after", R(1, True, True), R(2, True, True), "unknown"),
        ("absent_before", R(0, True, True), R(0, True, True), "refused"),
        ("doubled_before", R(2, True, True), R(0, True, True), "refused"),
        ("blind_before", R(1, False, True), R(0, True, True), "refused"),
        ("unread_before", R(None, True, True), R(0, True, True), "refused"),
    ]


@pytest.mark.parametrize("name, before, after, performed", _cases())
def test_the_verdict_is_the_differential(name, before, after, performed):
    got = dr.verdict(before, after)
    assert got["performed"] == performed, (name, got)
    assert got["why"], name


@pytest.mark.parametrize(
    "before, reason",
    [
        (R(0, True, True), "absent"),
        (R(2, True, True), "doubled"),
        (R(3, True, True), "doubled"),
        (R(1, False, True), "could not see"),
        (R(None, True, True), "could not count"),
    ],
)
def test_the_act_is_refused_on_an_ambiguous_or_doubled_target(before, reason):
    """Before ANY press: a target that is not there exactly once is not aimed."""
    refusal = dr.before_refusal(before)
    assert refusal is not None and reason in refusal, (before, refusal)


def test_exactly_one_target_on_a_drawn_surface_may_be_aimed():
    assert dr.before_refusal(R(1, True, True)) is None


def test_a_reading_refuses_a_count_that_is_not_a_count():
    with pytest.raises(ValueError):
        R(-1, True, True)
    with pytest.raises(ValueError):
        R(True, True, True)  # a bool is not a count


# ---------------------------------------------------------------------------
# Shown failing: the weaker receipts
# ---------------------------------------------------------------------------


def _absence_alone(before, after):
    return {"performed": True if after.count == 0 else False, "why": "absent"}


def _ignores_freshness(before, after):
    if before.count != 1 or not before.surface_drawn:
        return {"performed": "refused", "why": "x"}
    if after.count == 0:
        return {"performed": True, "why": "x"}
    return {"performed": False if after.count == 1 else "unknown", "why": "x"}


def _blind_reads_as_absent(before, after):
    if before.count != 1 or not before.surface_drawn:
        return {"performed": "refused", "why": "x"}
    if not after.fresh:
        return {"performed": "unknown", "why": "x"}
    if after.count in (0, None):
        return {"performed": True, "why": "x"}
    return {"performed": False if after.count == 1 else "unknown", "why": "x"}


def _accepts_a_doubled_target(before, after):
    if before.count is None or before.count < 1 or not before.surface_drawn:
        return {"performed": "refused", "why": "x"}
    if not (after.fresh and after.surface_drawn) or after.count is None:
        return {"performed": "unknown", "why": "x"}
    return {"performed": after.count < before.count, "why": "x"}


@pytest.mark.parametrize(
    "weaker",
    [_absence_alone, _ignores_freshness, _blind_reads_as_absent, _accepts_a_doubled_target],
)
def test_each_weaker_receipt_is_caught(weaker):
    disagreements = [
        name for name, before, after, performed in _cases()
        if weaker(before, after)["performed"] != performed
    ]
    assert disagreements, weaker.__name__


# ---------------------------------------------------------------------------
# The plans: one per delete, each naming its reader or the capture it waits on
# ---------------------------------------------------------------------------


def _deletes() -> set[str]:
    return {
        "set_post_deleted",
        "set_comment_deleted",
        "set_scheduled_post_deleted",
        "set_repost_deleted",
        "set_message_deleted",
        "set_post_draft_deleted",
    }


def test_every_delete_has_a_receipt_plan_and_no_other_action_does():
    assert set(dr.RECEIPT_PLANS) == _deletes()


@pytest.mark.parametrize("action", sorted(_deletes()))
def test_each_plan_says_where_it_reads_and_what_proves_it_could_see(action):
    plan = dr.RECEIPT_PLANS[action]
    assert plan.action == action
    for field in ("surface", "present_means", "reader", "positive_control", "absent_state"):
        assert len(getattr(plan, field).strip()) >= 30, (action, field)
    plan.surface.encode("ascii")


def test_a_plan_waiting_on_a_capture_says_so_in_one_word():
    """Every plan's absent state is unmeasured today -- the first fire
    measures it (DELETE-RECEIPTS-BY-DIFFERENTIAL) -- so each says so."""
    for action, plan in dr.RECEIPT_PLANS.items():
        assert "UNMEASURED" in plan.absent_state, action


def test_the_module_is_pure():
    """A receipt rule with a page in it would be a reader nobody declared."""
    import ast

    tree = ast.parse(pathlib.Path(dr.__file__).read_text(encoding="ascii"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module or "")
    assert imported <= {"__future__", "dataclasses", "typing"}, imported
