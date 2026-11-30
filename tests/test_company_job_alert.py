"""The company-Page job alert pair -- census ``J 32`` -- sanctioned, NOT performable, and loading nothing.

Lane deletes33's Round T, T3, on the team lead's ROUND_T note: "the
company-Page job alert: set and unset, shipped together. The shipped alert
tools take a keyword search or one posting's similar jobs, never a company."

WHAT IS HELD HERE, each against the live objects:

1. the two specs: sanctioned, outside PERFORMABLE, unaddressed, each the
   other's inverse, addressed by one numeric company id;
2. both are capture-pending, each naming the reads that lift it, and neither
   may ever exist without the other;
3. no grant can exist: ``mint`` refuses at issue;
4. a call loads NOTHING and opens no browser, and its block is the pair's own
   -- nothing in it about a delete;
5. the target is refused by its SHAPE before any of that, and never repeated.

SHOWN FAILING: :func:`test_without_the_gate_the_pair_reaches_observe` empties
the gate's table and shows the preview falling through to ``observe``.
"""
from __future__ import annotations

import pytest

from linkedin_server import company_job_alert as cja
from linkedin_server import delete_receipts, readonly, server, writes
from linkedin_server.errors import WriteAttemptError

#: A synthetic numeric company id, five digits -- under the identity guard's
#: six-digit line -- and on no list of his: the pair's target shape.
COMPANY = "40001"
PAIR = {cja.SET: cja.UNSET, cja.UNSET: cja.SET}


@pytest.fixture
def writes_on(monkeypatch):
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    yield
    writes.discard_all()


class _NoPage:
    """A navigator and page that fail on ANY use: the pair may load nothing."""

    def __getattr__(self, name):
        raise AssertionError("a capture-pending alert act touched the page: %s" % name)


class _NoBrowser:
    """A BROWSER whose session may not be opened."""

    opened = 0

    def session(self):
        type(self).opened += 1
        raise AssertionError("a capture-pending alert act opened a browser session")


# ---------------------------------------------------------------------------
# 1. The specs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("action", sorted(PAIR))
def test_each_act_is_sanctioned_refusing_and_unaddressed(action):
    spec = writes.spec_for_action(action)
    assert spec.tool_name == "linkedin_" + action
    assert writes.SANCTIONED_WRITES[spec.tool_name] is spec
    assert action not in writes.PERFORMABLE
    assert spec.url_template is None and spec.url_pattern is None
    assert writes.grant_is_possible(spec) is False
    assert spec.reversibility_measured is False
    assert spec.reversibility_class == "STILL-UNKNOWN"
    assert spec.state_from == writes.CAPTURE_PENDING_STATE_FROM
    assert spec.target_kind == "company_id"
    assert readonly.name_implies_write(spec.tool_name)
    assert callable(getattr(server, spec.tool_name, None))


def test_the_pair_is_each_others_inverse_and_moves_opposite_ways():
    on, off = writes.spec_for_action(cja.SET), writes.spec_for_action(cja.UNSET)
    assert (on.from_state, on.to_state) == (cja.ALERT_OFF, cja.ALERT_ON)
    assert (off.from_state, off.to_state) == (cja.ALERT_ON, cja.ALERT_OFF)
    assert off.tool_name in on.reversible_by
    assert on.tool_name in off.reversible_by


# ---------------------------------------------------------------------------
# 2. The table: both pending, together, each naming its reads
# ---------------------------------------------------------------------------


def test_both_acts_are_capture_pending_and_name_their_reads():
    for action in PAIR:
        assert writes.CAPTURE_PENDING[action] == cja.LIFTED_BY, action
    assert "/company/<numeric id>/jobs/" in " ".join(cja.READS)
    assert "C-SRCH-5" in " ".join(cja.READS)
    assert "/jobs/jam/" in " ".join(cja.READS)
    # THE PAIR SHIPS TOGETHER: neither is pending, performable or sanctioned
    # without the other.
    assert (cja.SET in writes.CAPTURE_PENDING) == (cja.UNSET in writes.CAPTURE_PENDING)
    assert (cja.SET in writes.PERFORMABLE) == (cja.UNSET in writes.PERFORMABLE)
    # AND THE DELETES' RECEIPT PLANS ARE STILL THE DELETES' ALONE.
    assert not set(PAIR) & set(delete_receipts.RECEIPT_PLANS)
    assert set(cja.RECEIPT_ONCE_BUILT) == set(PAIR)


@pytest.mark.parametrize("action", sorted(PAIR))
def test_no_grant_is_minted(writes_on, action):
    with pytest.raises(WriteAttemptError) as excinfo:
        writes.mint(action, COMPANY, receipt="anything")
    assert "no grant is minted for" in str(excinfo.value)


# ---------------------------------------------------------------------------
# 3. A call loads nothing, and its block is the pair's own
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("action", sorted(PAIR))
async def test_the_preview_loads_nothing_and_issues_no_token(writes_on, action):
    spec = writes.spec_for_action(action)
    block = await writes.preview(spec, target=COMPANY, navigator=_NoPage(), page=_NoPage())
    assert block["refused"] == "capture_pending"
    assert block["to_confirm"] is None
    assert block["performed"] is False
    assert block["pages_loaded"] == 0
    assert "NO CONFIRM TOKEN IS ISSUED" in block["what_happens_next"]
    assert "UNMEASURED" in block["where"]["url"]
    assert cja.INTENDED_SURFACE in block["where"]["url"]
    assert block["lifted_by"] == writes.CAPTURE_PENDING[action]
    assert block["receipt_once_built"] == cja.RECEIPT_ONCE_BUILT[action]
    assert block["reads_that_lift_it"] == list(cja.READS)
    # NOTHING ABOUT A DELETE: the deletes' ruling, words and confirm rule are
    # theirs alone.
    assert "ruling" not in block["receipt_once_built"]
    assert "confirm_once_built" not in block
    assert "delet" not in block["what_happens_next"].lower()


@pytest.mark.parametrize("action", sorted(PAIR))
async def test_the_tool_door_opens_no_browser(writes_on, monkeypatch, action):
    _NoBrowser.opened = 0
    monkeypatch.setattr(server, "BROWSER", _NoBrowser())
    block = await getattr(server, "linkedin_" + action)(COMPANY)
    assert block["refused"] == "capture_pending", block
    assert _NoBrowser.opened == 0


@pytest.mark.parametrize("action", sorted(PAIR))
async def test_a_confirm_token_changes_nothing(writes_on, monkeypatch, action):
    monkeypatch.setattr(server, "BROWSER", _NoBrowser())
    block = await getattr(server, "linkedin_" + action)(COMPANY, confirm_token="some-token")
    assert block["refused"] == "capture_pending"
    assert block["performed"] is False


async def test_writes_off_says_writes_off_first(monkeypatch):
    monkeypatch.delenv(writes.WRITES_FLAG, raising=False)
    monkeypatch.setattr(server, "BROWSER", _NoBrowser())
    block = await server.linkedin_set_company_job_alert(COMPANY)
    assert block["error"] == "writes_disabled"


@pytest.mark.parametrize("action", sorted(PAIR))
#: Each the wrong SHAPE: a slug, a name, too short, empty, spaced, and full-width
#: digits, which ``str.isdigit`` accepts and the write door must not.
@pytest.mark.parametrize("target", ["acme-corp", "Example Company", "12", "", "400 01",
                                    "４０００１"])
async def test_a_target_of_the_wrong_shape_is_refused_and_not_repeated(writes_on, monkeypatch, action, target):
    monkeypatch.setattr(server, "BROWSER", _NoBrowser())
    block = await getattr(server, "linkedin_" + action)(target)
    assert block.get("refused") != "capture_pending", "a malformed id reached the gate's block"
    assert block.get("performed") in (False, None)
    if target.strip():
        assert target not in str(block)


async def test_without_the_gate_the_pair_reaches_observe(writes_on, monkeypatch):
    """SHOWN FAILING: the gate's table emptied, the same preview falls through
    to ``observe``, which refuses the spec's state_from with nothing loaded."""
    monkeypatch.setattr(writes, "CAPTURE_PENDING", {})
    spec = writes.spec_for_action(cja.SET)
    with pytest.raises(Exception) as excinfo:
        await writes.preview(spec, target=COMPANY, navigator=_NoPage(), page=_NoPage())
    assert "touched the page" not in str(excinfo.value)
