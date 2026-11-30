"""The six deletes his census ask needs: sanctioned, NOT performable, and loading nothing.

Lane deletes33, 2026-11-29, on the team lead's PHASE2 note: "each delete as a
WriteSpec, SANCTIONED but NOT PERFORMABLE until its capture lands. Its
single-use grant is action-bound, bound to its target through the one
normaliser, consumed at both doors, has a 120 s life, is off unless
LINKEDIN_ENABLE_WRITES, and is default-deny."

WHAT IS HELD HERE, each against the live objects:

1. the six specs: sanctioned, outside PERFORMABLE, unaddressed, irreversible,
   and their reversibility unmeasured;
2. the capture-pending table: exactly the six, none performable, each naming
   the capture that lifts it with an address;
3. no grant can exist: ``mint`` refuses at issue, and a capture-pending action
   that somehow entered PERFORMABLE is still refused;
4. a call loads NOTHING and opens no browser: ``preview`` and the tool door
   ``server._write_tool`` answer with the refusal block before either;
5. the target is refused by its SHAPE before any of that, and never repeated.

SHOWN FAILING: :func:`test_without_the_gate_the_preview_reaches_observe`
removes the gate's table and shows the preview falling through to ``observe``
-- so the block above is the gate's doing, not an accident of the specs.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from linkedin_server import delete_receipts, outward_classes, writes  # noqa: E402
from linkedin_server.errors import WriteAttemptError  # noqa: E402


def _deletes() -> dict[str, object]:
    """Each delete's write action, and a well-formed target for it."""
    return {
        "set_post_deleted": "urn:li:activity:12345",
        "set_comment_deleted": {
            "item": "urn:li:activity:12345",
            "comment": "urn:li:comment:(ugcPost:12345,67891)",
        },
        "set_scheduled_post_deleted": {"time": "2027-01-05T10:00Z", "text": "Draft, please ignore"},
        "set_repost_deleted": "urn:li:activity:12347",
        "set_message_deleted": {"thread": "2-placeholder-thread", "text": "Please ignore (2)"},
        "set_post_draft_deleted": "Draft, please ignore",
    }


@pytest.fixture
def writes_on(monkeypatch):
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    yield
    writes.discard_all()


class _NoPage:
    """A navigator and page that fail on ANY use: a delete may load nothing."""

    def __getattr__(self, name):
        raise AssertionError("a capture-pending delete touched the page: %s" % name)


class _NoBrowser:
    """A BROWSER whose session may not be opened."""

    opened = 0

    def session(self):
        type(self).opened += 1
        raise AssertionError("a capture-pending delete opened a browser session")


# ---------------------------------------------------------------------------
# 1. The specs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("action", sorted(_deletes()))
def test_each_delete_is_sanctioned_refusing_and_unaddressed(action):
    spec = writes.spec_for_action(action)
    assert spec.tool_name == "linkedin_" + action
    assert writes.SANCTIONED_WRITES[spec.tool_name] is spec
    assert action not in writes.PERFORMABLE
    assert spec.url_template is None and spec.url_pattern is None
    assert writes.grant_is_possible(spec) is False
    assert spec.irreversible is True
    assert spec.reversibility_measured is False
    assert spec.reversibility_class == "STILL-UNKNOWN"
    assert spec.state_from == writes.CAPTURE_PENDING_STATE_FROM
    assert (spec.from_state, spec.to_state) == (delete_receipts.PRESENT_ONCE, delete_receipts.ABSENT)


def test_each_record_names_its_write_and_each_write_its_record():
    """Both directions: no delete record without its write, no delete write
    without the record that governs it."""
    named = {rec.write_action: key for key, rec in outward_classes.OUTWARD_CLASS_SPECS.items()
             if rec.write_action}
    assert set(named) == set(_deletes())


# ---------------------------------------------------------------------------
# 2. The table
# ---------------------------------------------------------------------------


def test_the_capture_pending_table_is_the_six_and_none_performs():
    # THE SIX AND, SINCE LANE DELETES33'S ROUND T (2026-11-30), THE COMPANY-PAGE
    # JOB ALERT PAIR (census J 32), pending together on their own reads and
    # held in tests/test_company_job_alert.py.
    assert set(writes.CAPTURE_PENDING) == set(_deletes()) | {
        "set_company_job_alert", "unset_company_job_alert"}
    assert not set(writes.CAPTURE_PENDING) & set(writes.PERFORMABLE)
    for action, capture in writes.CAPTURE_PENDING.items():
        assert "/" in capture and len(capture) > 60, action


def test_every_capture_pending_action_has_a_receipt_plan():
    # The deletes' plans are the deletes' alone; the alert pair carries its own
    # (company_job_alert.RECEIPT_ONCE_BUILT, since Round T). Together they cover
    # the table, and neither reaches into the other.
    from linkedin_server import company_job_alert

    assert set(delete_receipts.RECEIPT_PLANS) == set(_deletes())
    assert set(delete_receipts.RECEIPT_PLANS) | set(company_job_alert.RECEIPT_ONCE_BUILT) == set(
        writes.CAPTURE_PENDING)
    assert not set(delete_receipts.RECEIPT_PLANS) & set(company_job_alert.RECEIPT_ONCE_BUILT)


# ---------------------------------------------------------------------------
# 3. No grant
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("action", sorted(_deletes()))
def test_no_grant_is_minted(writes_on, action):
    with pytest.raises(WriteAttemptError) as excinfo:
        writes.mint(action, _deletes()[action], receipt="anything")
    assert "no grant is minted for" in str(excinfo.value)


def test_a_capture_pending_action_in_performable_is_still_refused(writes_on, monkeypatch):
    """THE SECOND DOOR. Entering PERFORMABLE with an address is not enough;
    the capture must land, which is the action leaving CAPTURE_PENDING."""
    import dataclasses
    import re

    action = "set_post_deleted"
    spec = writes.spec_for_action(action)
    armed = dataclasses.replace(
        spec,
        url_template="https://www.linkedin.com/feed/update/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/feed/update/urn:li:[A-Za-z]+:[0-9]+/$"),
    )
    monkeypatch.setitem(writes.SANCTIONED_WRITES, spec.tool_name, armed)
    monkeypatch.setattr(writes, "PERFORMABLE", writes.PERFORMABLE | {action})
    with pytest.raises(WriteAttemptError) as excinfo:
        writes.mint(action, _deletes()[action], receipt="anything")
    assert "its capture has not landed" in str(excinfo.value)


def test_a_made_up_token_is_refused_at_the_other_door(writes_on):
    with pytest.raises(WriteAttemptError):
        writes.consume("not-a-token", action="set_post_deleted", target=_deletes()["set_post_deleted"])


# ---------------------------------------------------------------------------
# 4. A call loads nothing
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("action", sorted(_deletes()))
async def test_the_preview_loads_nothing_and_issues_no_token(writes_on, action):
    spec = writes.spec_for_action(action)
    block = await writes.preview(spec, target=_deletes()[action], navigator=_NoPage(), page=_NoPage())
    assert block["refused"] == "capture_pending"
    assert block["to_confirm"] is None
    assert block["performed"] is False
    assert block["pages_loaded"] == 0
    assert "NO CONFIRM TOKEN IS ISSUED" in block["what_happens_next"]
    assert "UNMEASURED" in block["where"]["url"]
    assert block["lifted_by"] == writes.CAPTURE_PENDING[action]
    assert block["receipt_once_built"]["ruling"] == delete_receipts.RULING


async def test_the_post_and_comment_deletes_print_the_one_confirm_they_will_answer(writes_on):
    """DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM reaches M C19 and M C31 only: their
    blocks print the closed list, the other four print no confirm rule at all."""
    from linkedin_server import delete_confirm

    for action, target in _deletes().items():
        spec = writes.spec_for_action(action)
        block = await writes.preview(spec, target=target, navigator=_NoPage(), page=_NoPage())
        if action in ("set_post_deleted", "set_comment_deleted"):
            rule = block["confirm_once_built"]
            assert rule["ruling"] == delete_confirm.RULING
            assert rule["answers_exactly_one_of"] == sorted(delete_confirm.DESTRUCTIVE_WORDS[action])
        else:
            assert "confirm_once_built" not in block, action


@pytest.mark.parametrize("action", sorted(_deletes()))
async def test_the_tool_door_opens_no_browser(writes_on, monkeypatch, action):
    from linkedin_server import server

    _NoBrowser.opened = 0
    monkeypatch.setattr(server, "BROWSER", _NoBrowser())
    block = await server._write_tool(action, _deletes()[action], "")
    assert block["refused"] == "capture_pending", block
    assert _NoBrowser.opened == 0


@pytest.mark.parametrize("action", sorted(_deletes()))
async def test_a_confirm_token_changes_nothing(writes_on, monkeypatch, action):
    """A token handed in anyway is not even looked at: the gate answers first."""
    from linkedin_server import server

    monkeypatch.setattr(server, "BROWSER", _NoBrowser())
    block = await server._write_tool(action, _deletes()[action], "some-token")
    assert block["refused"] == "capture_pending"
    assert block["performed"] is False


async def test_writes_off_says_writes_off_first(monkeypatch):
    from linkedin_server import server

    monkeypatch.delenv(writes.WRITES_FLAG, raising=False)
    monkeypatch.setattr(server, "BROWSER", _NoBrowser())
    block = await server._write_tool("set_post_deleted", _deletes()["set_post_deleted"], "")
    assert block["error"] == "writes_disabled"


async def test_without_the_gate_the_preview_reaches_observe(writes_on, monkeypatch):
    """SHOWN FAILING: the gate's table emptied, the same preview falls through
    to ``observe``, which refuses the spec's state_from with nothing loaded.
    The refusal block above is therefore the gate's, not the spec's."""
    monkeypatch.setattr(writes, "CAPTURE_PENDING", {})
    spec = writes.spec_for_action("set_post_deleted")
    with pytest.raises(WriteAttemptError) as excinfo:
        await writes.preview(spec, target=_deletes()["set_post_deleted"], navigator=_NoPage(), page=_NoPage())
    assert "names no live read" in str(excinfo.value)


# ---------------------------------------------------------------------------
# 5. The target, by shape, never repeated
# ---------------------------------------------------------------------------

PLANTED_NAME = "Jordan Example"


@pytest.mark.parametrize(
    "action, target, says",
    [
        ("set_comment_deleted",
         {"item": "urn:li:activity:12345", "comment": PLANTED_NAME},
         "COMMENT's own urn"),
        ("set_scheduled_post_deleted", {"time": PLANTED_NAME, "text": "Draft, please ignore"},
         "one slot YYYY-MM-DDTHH:MM"),
        ("set_scheduled_post_deleted", {"time": "2027-02-30T10:00Z", "text": "Draft, please ignore"},
         "one slot YYYY-MM-DDTHH:MM"),
        ("set_message_deleted", {"thread": PLANTED_NAME, "text": "Please ignore (2)"},
         "thread id"),
        ("set_comment_deleted", {"item": "urn:li:activity:12345", "comment": ""},
         "needs 'comment'"),
    ],
)
async def test_a_target_of_the_wrong_shape_is_refused_and_not_repeated(writes_on, action, target, says):
    spec = writes.spec_for_action(action)
    with pytest.raises(WriteAttemptError) as excinfo:
        await writes.preview(spec, target=target, navigator=_NoPage(), page=_NoPage())
    message = str(excinfo.value)
    assert says in message, message
    assert PLANTED_NAME not in message


def test_the_one_normaliser_binds_the_same_target_at_both_doors():
    """mint and consume share ``_target_for``: a mapping and its canonical
    string normalise to ONE string, and a different comment or time to another."""
    for action, target in _deletes().items():
        spec = writes.spec_for_action(action)
        once = writes._target_for(spec, target)
        assert writes._target_for(spec, once) == once, action
    comment = writes.spec_for_action("set_comment_deleted")
    other = dict(_deletes()["set_comment_deleted"])
    other["comment"] = "urn:li:comment:(ugcPost:12345,67899)"
    assert writes._target_for(comment, other) != writes._target_for(comment, _deletes()["set_comment_deleted"])
    sched = writes.spec_for_action("set_scheduled_post_deleted")
    later = dict(_deletes()["set_scheduled_post_deleted"], time="2027-01-06T10:00Z")
    assert writes._target_for(sched, later) != writes._target_for(sched, _deletes()["set_scheduled_post_deleted"])
