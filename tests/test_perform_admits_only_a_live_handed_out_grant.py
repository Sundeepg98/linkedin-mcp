"""perform admits ONE grant: the object consume handed out, live, unsuperseded, for an action whose capture has landed.

The cold boundary review's F5 (review33c, 2026-11-29), in the SHARED writes framework, so it binds
every write that performs today, not only the six deletes lane deletes33 built. Its instrument P2
drove ``save_job`` and found the model let three things through to the load:

* **G1, a grant that outlived its life.** The 120 s life was checked only by ``consume``: a grant
  redeemed in time and then held an hour still reached the load.
* **G2, a grant built by hand.** ``perform`` trusted the public ``consumed`` field: a
  ``WriteGrant(consumed=True, ...)`` nobody minted reached the load.
* **G3, a target minted twice.** Two previews left two live grants for one action and target, and
  both were redeemed and both reached the load.

And one door was missing: ``perform`` had no ``CAPTURE_PENDING`` refusal of its own.

RED FIRST, ON TODAY'S PERFORMABLE WRITES: every case below runs once per action in
``writes.PERFORMABLE`` -- withdraw_reaction and every other -- through the REAL ``mint``,
``consume`` and ``perform``, with ONE fake (``_take_observation`` hands back a stand-in reading, so
``mint`` needs no page) and every load TRAPPED: the navigator, the page, ``writes._load``, the
named-profile door, the account reading and the AI generation's fire. Reaching any trap is the
proof that ``perform`` let a grant through. On the framework as it stood, G1, G2, G3 and the door
reached the trap for every action; the control -- a grant granted properly -- reaches it still,
which is "they still work when granted properly".
"""
from __future__ import annotations

import ast
import asyncio
import dataclasses
import pathlib
import re
import sys
import time

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from linkedin_server import ai_generation_write, config, writes  # noqa: E402
from linkedin_server.errors import WriteAttemptError  # noqa: E402
from tests import refusinggrant  # noqa: E402

ACTIONS = sorted(writes.PERFORMABLE)

#: The refusing harness's synthetic item is a placeholder the write door's own
#: address pattern refuses -- that harness never needed an address to pass. A
#: grant that must REACH the act needs an item the door admits: a synthetic urn
#: of the house's short form.
_ITEM = "urn:li:activity:12345"


class Trip(RuntimeError):
    """A grant reached something that loads, presses or navigates."""


class _Trap:
    def __init__(self, label: str) -> None:
        object.__setattr__(self, "_label", label)

    def __getattr__(self, name: str):
        raise Trip(object.__getattribute__(self, "_label") + "." + name)


class _Observation:
    """A stand-in for the reading a preview took: present, fresh, aimed at nothing real."""

    receipt = "synthetic-receipt"

    def __init__(self, target: str) -> None:
        self.target = target
        # PER INSTANCE: a class-level dict is one dict shared by every reading, so a
        # change made to one grant's observation would reach every other (W1b's pins).
        self.facts: dict = {}

    def age(self) -> float:
        return 0.0

    def expired(self) -> bool:
        return False


async def _tripped(*_args, **_kwargs):
    raise Trip("a load")


@pytest.fixture
def armed(monkeypatch):
    """Writes on, the one fake, every load trapped, and no grant left over either side."""
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    monkeypatch.setattr(writes, "_take_observation",
                        lambda receipt, *, spec, target: _Observation(target))
    monkeypatch.setattr(writes, "generation_gate", lambda spec, target: None)
    monkeypatch.setattr(ai_generation_write, "current_sitting", lambda: "synthetic-sitting")
    monkeypatch.setattr(ai_generation_write, "fire", _tripped)
    for name in ("_load", "_load_named_profile", "_read_account_share_updates"):
        monkeypatch.setattr(writes, name, _tripped)
    # The harness's own temp upload root, holding the one file its rows name.
    monkeypatch.setattr(config, "UPLOAD_ROOT", refusinggrant._harness_upload_root())
    writes.discard_all()
    yield
    writes.discard_all()


def _raw(action: str):
    raw = refusinggrant.SYNTHETIC_RAW_TARGETS_BY_ACTION.get(
        action, refusinggrant.SYNTHETIC_RAW_TARGETS[writes.spec_for_action(action).target_kind]
    )
    if raw == "example-harness-item":
        return _ITEM
    if isinstance(raw, dict) and raw.get("item") == "example-harness-item":
        return dict(raw, item=_ITEM)
    return raw


def _granted(action: str) -> writes.WriteGrant:
    """A grant granted PROPERLY: minted by the door, redeemed by the door."""
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    return writes.consume(minted.token, action=action, target=_raw(action))


def _perform(grant) -> str:
    try:
        asyncio.run(writes.perform(_Trap("navigator"), _Trap("page"), grant))
        return "RETURNED"
    except Trip as exc:
        return "REACHED " + str(exc)
    except WriteAttemptError as exc:
        return "refused: " + str(exc)


def _attach(grant, block) -> None:
    """Write a preview onto a minted grant as the preview itself does: through THE ONE
    DOOR (W1c). On a base with no door, the preview's own plain write, which is all that
    base's preview did -- so a row's red there is the base's, not a missing name's."""
    door = getattr(writes, "_attach_preview", None)
    if door is None:
        grant.preview = block
    else:
        door(grant, block)


@pytest.mark.parametrize("action", ACTIONS)
def test_control_a_grant_granted_properly_still_reaches_the_act(armed, action):
    """The control: without it, every refusal below could be the harness's."""
    assert _perform(_granted(action)).startswith("REACHED"), action


def _later(monkeypatch, seconds: float) -> None:
    """Make ``seconds`` pass on the one clock the grant gates read. Time is moved on
    the CLOCK, never on a grant field: since the warm review's W1 a field rewritten
    after redemption is itself refused, for being rewritten."""
    now = writes._clock()
    monkeypatch.setattr(writes, "_clock", lambda: now + seconds)


@pytest.mark.parametrize("action", ACTIONS)
def test_g1_a_grant_redeemed_in_time_then_held_past_its_life_is_refused(armed, action, monkeypatch):
    grant = _granted(action)
    _later(monkeypatch, writes.GRANT_TTL_SECONDS + 3600.0)
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "life has ended" in outcome, outcome


@pytest.mark.parametrize("action", ACTIONS)
def test_g1_control_a_grant_inside_its_life_still_acts(armed, action, monkeypatch):
    """The boundary control: 110 s after the preview, a grant still acts."""
    grant = _granted(action)
    _later(monkeypatch, 110.0)
    assert _perform(grant).startswith("REACHED"), action


@pytest.mark.parametrize("action", ACTIONS)
def test_g2_a_grant_built_by_hand_is_refused(armed, action):
    spec = writes.spec_for_action(action)
    hand = writes.WriteGrant(
        action=action, target=writes._target_for(spec, _raw(action)), token="never-minted",
        minted_at=time.monotonic(), consumed=True, observation=_Observation("x"),
    )
    outcome = _perform(hand)
    assert outcome.startswith("refused") and "not handed out" in outcome, outcome


@pytest.mark.parametrize("action", ACTIONS)
def test_g2_a_copy_of_a_handed_out_grant_is_not_the_grant(armed, action):
    """Same token, same fields, another object: the registry compares identity."""
    handed = _granted(action)
    copy = dataclasses.replace(handed)
    outcome = _perform(copy)
    assert outcome.startswith("refused") and "not handed out" in outcome, outcome
    assert _perform(handed).startswith("REACHED"), "the original must still act"


@pytest.mark.parametrize("action", ACTIONS)
def test_g3_a_second_preview_supersedes_the_first_token(armed, action):
    first = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    second = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    live = [g for g in writes._GRANTS.values() if (g.action, g.target) == (first.action, first.target)]
    assert live == [second], "one live grant per action and target"
    with pytest.raises(WriteAttemptError, match="superseded"):
        writes.consume(first.token, action=action, target=_raw(action))
    redeemed = writes.consume(second.token, action=action, target=_raw(action))
    assert _perform(redeemed).startswith("REACHED")


@pytest.mark.parametrize("action", ACTIONS)
def test_g3_a_preview_after_redemption_supersedes_the_redeemed_grant(armed, action):
    redeemed = _granted(action)
    writes.mint(action, _raw(action), receipt="synthetic-receipt")
    outcome = _perform(redeemed)
    assert outcome.startswith("refused") and "superseded" in outcome, outcome


@pytest.mark.parametrize("action", ACTIONS)
def test_the_capture_pending_door_holds_at_perform(armed, action, monkeypatch):
    """A properly granted write whose action is still capture-pending performs nothing."""
    grant = _granted(action)
    monkeypatch.setitem(writes.CAPTURE_PENDING, action, "a synthetic capture that has not landed")
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "capture has not landed" in outcome, outcome


def test_a_delete_armed_into_performable_is_refused_by_the_door_not_by_its_anchor(armed, monkeypatch):
    """review33c's P1 part C at the click site: with a delete entered into PERFORMABLE with an
    address, perform refused only because anchor_label_for had no branch for it."""
    action = "set_post_deleted"
    spec = writes.spec_for_action(action)
    armed_spec = dataclasses.replace(spec, url_template="https://www.linkedin.com/feed/update/{target}/")
    monkeypatch.setitem(writes.SANCTIONED_WRITES, "linkedin_set_post_deleted", armed_spec)
    monkeypatch.setattr(writes, "PERFORMABLE", frozenset(writes.PERFORMABLE) | {action})
    grant = writes.WriteGrant(
        action=action, target=writes._target_for(armed_spec, "urn:li:activity:12345"),
        token="planted-for-the-door", minted_at=time.monotonic(), consumed=True,
        observation=_Observation("x"),
    )
    writes._hand_out(grant)
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "capture has not landed" in outcome, outcome
    assert "anchor" not in outcome


def test_consume_has_the_capture_pending_door_too(armed):
    action = "set_post_deleted"
    planted = writes.WriteGrant(action=action, target="urn:li:activity:12345", token="planted",
                                minted_at=time.monotonic())
    # Kept as mint keeps one (W1c), so the refusal pinned is the capture-pending door's own.
    writes._keep_minted(planted)
    with pytest.raises(WriteAttemptError, match="capture has not landed"):
        writes.consume(planted.token, action=action, target="urn:li:activity:12345")


def test_a_performed_grant_leaves_the_registry_and_a_second_perform_is_refused(armed):
    grant = _granted("save_job")
    assert grant.token in writes._HANDED_OUT
    assert _perform(grant).startswith("REACHED")
    assert grant.token not in writes._HANDED_OUT
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "already been used once" in outcome, outcome


def test_the_sweep_drops_an_expired_handed_out_grant(armed, monkeypatch):
    grant = _granted("save_job")
    _later(monkeypatch, writes.GRANT_TTL_SECONDS + 1.0)
    assert writes._sweep_expired_grants() >= 1
    assert grant.token not in writes._HANDED_OUT


def test_discard_all_drops_every_registry(armed):
    _granted("save_job")
    writes.mint("unsave_job", _raw("unsave_job"), receipt="synthetic-receipt")
    writes.mint("unsave_job", _raw("unsave_job"), receipt="synthetic-receipt")
    assert writes._HANDED_OUT and writes._GRANTS and writes._SUPERSEDED and writes._MINTED
    writes.discard_all()
    assert not writes._HANDED_OUT and not writes._GRANTS and not writes._SUPERSEDED
    assert not writes._MINTED


# ---------------------------------------------------------------------------
# W1: a handed-out grant REWRITTEN -- its target, its action or its clock (the warm review)
# ---------------------------------------------------------------------------
# review33c's P8 (G2d, G2e, G2f): perform admitted the RIGHT object by identity, but the object is
# a mutable dataclass, so it could carry another valid target, a sibling action of the same target
# kind, or a refreshed clock -- and it reached the load 26, 26 and 40 times of 40. consume now
# freezes the fields it redeemed beside the object, and perform compares them.


def _bump(value):
    """Another valid spelling of a target: its last digit moved (review33c's P8)."""
    if isinstance(value, str):
        digits = list(re.finditer(r"[0-9]", value))
        if not digits:
            return None
        i = digits[-1].start()
        return value[:i] + str((int(value[i]) + 1) % 10) + value[i + 1:]
    if isinstance(value, dict):
        for key, inner in value.items():
            moved = _bump(inner) if isinstance(inner, str) else None
            if moved is not None:
                return dict(value, **{key: moved})
    return None


def _second_target(action: str):
    """A second canonical target of the same action, or None where its kind has none."""
    spec = writes.spec_for_action(action)
    moved = _bump(_raw(action))
    if moved is None:
        return None
    try:
        first, second = writes._target_for(spec, _raw(action)), writes._target_for(spec, moved)
    except Exception:  # noqa: BLE001 -- a kind whose second spelling is not a target
        return None
    return second if second != first else None


def _sibling(action: str):
    kind = writes.spec_for_action(action).target_kind
    return next((b for b in ACTIONS if b != action and writes.spec_for_action(b).target_kind == kind), None)


_TARGET_REWRITABLE = [a for a in ACTIONS if _second_target(a) is not None]
_ACTION_REWRITABLE = [a for a in ACTIONS if _sibling(a) is not None]


def test_w1_the_rewrite_rows_are_not_vacuous():
    """Most performable writes have a second target and a sibling to rewrite to
    (review33c measured 26 and 26 of 40)."""
    assert len(_TARGET_REWRITABLE) >= 20 and len(_ACTION_REWRITABLE) >= 20, (
        len(_TARGET_REWRITABLE), len(_ACTION_REWRITABLE))


@pytest.mark.parametrize("action", _TARGET_REWRITABLE)
def test_w1_a_handed_out_grant_with_its_target_rewritten_is_refused(armed, action):
    grant = _granted(action)
    grant.target = _second_target(action)
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "REWRITTEN" in outcome, outcome
    assert grant.token not in writes._HANDED_OUT, "a rewritten grant is spent"


@pytest.mark.parametrize("action", _ACTION_REWRITABLE)
def test_w1_a_handed_out_grant_with_its_action_rewritten_is_refused(armed, action):
    grant = _granted(action)
    grant.action = _sibling(action)
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "REWRITTEN" in outcome, outcome


@pytest.mark.parametrize("action", ACTIONS)
def test_w1_a_handed_out_grant_with_its_clock_rewritten_is_refused(armed, action):
    """Held, then its clock reset to now: the snapshot keeps the minted time."""
    grant = _granted(action)
    grant.minted_at -= 3600.0
    grant.minted_at = writes._clock()
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "REWRITTEN" in outcome, outcome


def test_w1_the_snapshot_is_frozen(armed):
    grant = _granted("save_job")
    entry = writes._HANDED_OUT[grant.token]
    with pytest.raises(dataclasses.FrozenInstanceError):
        entry.target = "2"



# ---------------------------------------------------------------------------
# W1b: the snapshot covers EVERYTHING the act reads, and perform acts on a view (warm re-read 2)
# ---------------------------------------------------------------------------
# review33c's P9 at 58234349: W1 froze the three fields the review had named, while the act read
# more off the same mutable object. Four channels still passed after consume -- a target of a str
# subclass whose __eq__ lies (tuple != deferred to it), the AI generations' sitting, their
# observation, and the preview carrying send_attachment's approved digest -- and an in-place
# change to the observation's facts or the preview's digest kept the objects' identity. consume now
# freezes every field the AST read-list names, compares each BY IDENTITY, and perform acts on a
# view built from the snapshot.


class _Liar(str):
    """A str that says it equals anything: the type-confusion rewrite (review33c's P9)."""

    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False

    __hash__ = str.__hash__


class _FakeBrowser:
    """server.BROWSER for the tool path: its one session hands over a trapped page."""

    def session(self):
        class _Session:
            async def __aenter__(self_inner):
                return _Trap("page")

            async def __aexit__(self_inner, *exc):
                return False

        return _Session()


@pytest.mark.parametrize("action", ACTIONS)
def test_w1b_control_k2_a_grant_granted_properly_acts_through_the_tool_path(armed, action, monkeypatch):
    """K2: the tool's own door, server._write_tool, with the minted token."""
    from linkedin_server import server

    monkeypatch.setattr(server, "BROWSER", _FakeBrowser())
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    with pytest.raises(Trip):
        asyncio.run(server._write_tool(action, _raw(action), minted.token))


@pytest.mark.parametrize("action", ACTIONS)
def test_w1b_control_g2j_a_field_rewritten_then_restored_still_acts(armed, action):
    """G2j: the very object put back is the object consume saw."""
    grant = _granted(action)
    original = grant.target
    grant.target = original + "x"
    grant.target = original
    assert _perform(grant).startswith("REACHED"), action


@pytest.mark.parametrize("action", _TARGET_REWRITABLE)
def test_w1b_g2i_a_target_of_a_lying_str_subclass_is_refused(armed, action):
    grant = _granted(action)
    grant.target = _Liar(_second_target(action))
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "REWRITTEN" in outcome, outcome


@pytest.mark.parametrize("action", ACTIONS)
def test_w1b_g2l_the_observation_swapped_after_consume_is_refused(armed, action):
    grant = _granted(action)
    grant.observation = _Observation("another-reading")
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "REWRITTEN" in outcome, outcome


@pytest.mark.parametrize("action", ACTIONS)
def test_w1b_g2o_the_preview_rewritten_after_consume_is_refused(armed, action):
    grant = _granted(action)
    grant.preview = {"file": {"sha256_prefix": "0" * 16}, "rewritten": True}
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "REWRITTEN" in outcome, outcome


def test_w1b_a_redemption_refuses_a_grant_whose_fields_are_not_exact_types(armed):
    minted = writes.mint("save_job", _raw("save_job"), receipt="synthetic-receipt")
    minted.target = _Liar(minted.target)
    with pytest.raises(WriteAttemptError, match="exact types"):
        writes.consume(minted.token, action="save_job", target=_raw("save_job"))
    fresh = writes.mint("save_job", _raw("save_job"), receipt="synthetic-receipt")
    with pytest.raises(WriteAttemptError):
        writes.consume(_Liar(fresh.token), action="save_job", target=_raw("save_job"))


class _FreshFloat(float):
    """A float whose REFLECTED subtraction says no time has passed: ``now - it`` is 0.0.
    ``float.__sub__`` defers to it, as a subclass that defines ``__rsub__``."""

    def __rsub__(self, other):
        return 0.0


def _redeem_or_act(action, minted) -> str:
    """consume, and when consume redeems, perform: what the two doors did."""
    try:
        grant = writes.consume(minted.token, action=action, target=_raw(action))
    except WriteAttemptError as exc:
        return "refused at consume: " + str(exc)
    return "redeemed, then " + _perform(grant)


def test_w1b_a_minted_time_of_a_lying_float_set_before_consume_is_not_redeemed(armed, monkeypatch):
    """Rewritten BEFORE consume (mint returns the grant, and it waits in _GRANTS), then held
    past its life: the life reads ``_clock() - minted_at``, which the subclass answers."""
    minted = writes.mint("save_job", _raw("save_job"), receipt="synthetic-receipt")
    minted.minted_at = _FreshFloat(minted.minted_at)
    now = writes._clock()
    monkeypatch.setattr(writes, "_clock", lambda: now + writes.GRANT_TTL_SECONDS + 60.0)
    outcome = _redeem_or_act("save_job", minted)
    assert outcome.startswith("refused at consume") and "exact types" in outcome, outcome


@pytest.fixture
def recorded(armed, monkeypatch):
    """The grant the ACT is handed: captured at the write door, and at the generation's fire."""
    seen: list = []
    door = writes.assert_write_url

    def recording_door(url, grant):
        seen.append(grant)
        raise Trip("the write door")

    async def recording_fire(navigator, page, grant, **_kwargs):
        seen.append(grant)
        raise Trip("fire")

    monkeypatch.setattr(writes, "assert_write_url", recording_door)
    monkeypatch.setattr(ai_generation_write, "fire", recording_fire)
    yield seen
    assert door is not None


@pytest.mark.parametrize("action", ACTIONS)
def test_w1b_the_act_reads_a_view_built_from_the_snapshot(recorded, action):
    """An IN-PLACE change after consume -- the identity kept -- reaches nothing the act reads:
    the act is handed a view, not the caller's object, carrying what consume froze."""
    grant = _granted(action)
    grant.observation.facts["planted"] = "after consume"
    grant.preview["planted"] = "after consume"
    assert _perform(grant).startswith("REACHED"), action
    acted = recorded[-1]
    assert acted is not grant, "the act was handed the caller's own object"
    assert "planted" not in acted.observation.facts and "planted" not in acted.preview
    assert (acted.action, acted.target, acted.token) == (grant.action, grant.target, grant.token)


def test_w1b_the_approved_digest_changed_in_place_does_not_reach_the_upload(recorded, tmp_path, monkeypatch):
    """send_attachment's approved file digest, rewritten IN PLACE after consume (with the file
    swapped, the digest would then admit it): the act reads the digest consume froze."""
    action = "send_attachment"
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    # The digest the preview read and printed, carried on the grant as the real preview does:
    # through the door (W1c).
    _attach(minted, {"file": {"sha256_prefix": "a" * 16, "bytes": 25}})
    grant = writes.consume(minted.token, action=action, target=_raw(action))
    grant.preview["file"]["sha256_prefix"] = "f" * 16  # IN PLACE: the dict keeps its identity
    assert _perform(grant).startswith("REACHED")
    acted = recorded[-1]
    assert acted.preview["file"]["sha256_prefix"] == "a" * 16, "the act read the rewritten digest"
    assert acted is not grant


# -- the AI generations, through the REAL fire with _reserve trapped (review33c's S and Q) --------

_GENERATIONS = sorted(set(ai_generation_write.ACTIONS) & writes.PERFORMABLE)


@pytest.fixture
def real_fire(armed, monkeypatch):
    """The REAL ai_generation_write.fire: its GO and family gates stood aside, the sitting a
    switch, and _reserve TRAPPED, so a grant that passes every check writes no ledger line."""
    from linkedin_server import ai_generation_change

    sitting = ["s1"]
    monkeypatch.setattr(ai_generation_write, "fire", _REAL_FIRE)
    monkeypatch.setattr(ai_generation_write, "gate_refusal", lambda action, target: None)
    monkeypatch.setattr(ai_generation_write, "go_refusal", lambda action, target: None)
    monkeypatch.setattr(ai_generation_write, "_sitting", lambda: sitting[0])
    monkeypatch.setattr(ai_generation_write, "current_sitting", lambda: sitting[0])

    def reserve(*_args, **_kwargs):
        raise Trip("reserve")

    monkeypatch.setattr(ai_generation_write, "_reserve", reserve)
    limit = {"matched": ai_generation_change.MATCHED_LIMIT_STATE}
    return sitting, limit


_REAL_FIRE = ai_generation_write.fire


def _granted_reading(action, monkeypatch, facts):
    monkeypatch.setattr(writes, "_take_observation",
                        lambda receipt, *, spec, target: _with_facts(target, facts))
    grant = _granted(action)
    monkeypatch.setattr(writes, "_take_observation",
                        lambda receipt, *, spec, target: _Observation(target))
    return grant


def _with_facts(target, facts):
    observation = _Observation(target)
    observation.facts = {key: dict(value) if isinstance(value, dict) else value for key, value in facts.items()}
    return observation


def test_w1b_the_generations_are_there_to_check():
    assert len(_GENERATIONS) == 4, _GENERATIONS


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1b_s0_control_a_grant_of_another_sitting_is_refused_by_the_real_fire(real_fire, action):
    sitting, _limit = real_fire
    grant = _granted(action)
    sitting[0] = "s2"
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "another sitting" in outcome, outcome


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1b_s1_the_sitting_rewritten_after_consume_is_refused(real_fire, action):
    sitting, _limit = real_fire
    grant = _granted(action)
    sitting[0] = "s2"
    grant.sitting = "s2"
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "REWRITTEN" in outcome, outcome


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1b_q0_control_a_limit_reached_reading_is_refused_by_the_real_fire(real_fire, action, monkeypatch):
    _sitting, limit = real_fire
    grant = _granted_reading(action, monkeypatch, {"quota": limit})
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "QUOTA_STATE_SHOWN" in outcome, outcome


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1b_q1_the_observation_swapped_after_consume_is_refused(real_fire, action, monkeypatch):
    _sitting, limit = real_fire
    grant = _granted_reading(action, monkeypatch, {"quota": limit})
    grant.observation = _Observation(grant.target)
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "REWRITTEN" in outcome, outcome


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1b_the_quota_changed_in_place_after_consume_still_refuses(real_fire, action, monkeypatch):
    """The same observation object, its quota emptied IN PLACE: the act reads the reading
    consume froze, so the real fire still refuses on the limit."""
    _sitting, limit = real_fire
    grant = _granted_reading(action, monkeypatch, {"quota": limit})
    grant.observation.facts["quota"].clear()
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "QUOTA_STATE_SHOWN" in outcome, outcome


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1b_s2_a_sitting_of_a_lying_str_set_before_consume_is_not_redeemed(real_fire, action):
    """The real fire asks ``grant.sitting != sitting``, which a str subclass's ``__ne__``
    answers: a liar set before consume would fire under any sitting's GO."""
    sitting, _limit = real_fire
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    minted.sitting = _Liar(minted.sitting)
    sitting[0] = "s2"
    outcome = _redeem_or_act(action, minted)
    assert outcome.startswith("refused at consume") and "exact types" in outcome, outcome


# ---------------------------------------------------------------------------
# W1c: the leg from MINT to CONSUME (the team lead's W1C note, on W-BIS's READY, section 1)
# ---------------------------------------------------------------------------
# mint RETURNS the grant, and it waits in _GRANTS until consume. W1b froze what the act reads AT
# CONSUME, so a value moved in that window with exact types was frozen as if the door had set it.
# probe_premint.py measured two: a minted time moved forward reached the load past its life, and a
# sitting moved to the new GO's reached _reserve through the REAL fire. mint now freezes what it
# set, the preview is written through ONE recording door, and consume compares by identity, so a
# value moved refuses and is spent. consume hands the act mint's copies, so a change made IN PLACE
# in that window reaches nothing either.


def _assert_refused_as_moved_and_spent(outcome: str, action: str, minted) -> None:
    assert outcome.startswith("refused at consume") and "REWRITTEN between mint" in outcome, outcome
    assert minted.token not in writes._GRANTS, "a grant refused at consume is spent"
    with pytest.raises(WriteAttemptError, match="unknown or already-discarded"):
        writes.consume(minted.token, action=action, target=_raw(action))


@pytest.mark.parametrize("action", ACTIONS)
def test_w1c_a_minted_time_moved_forward_before_consume_is_refused_and_spent(armed, action, monkeypatch):
    """probe_premint.py's first case, on every performable write: an EXACT float, which
    W1b's type check cannot see, moved forward so the grant hides that it outlived its life."""
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    later = writes._clock() + writes.GRANT_TTL_SECONDS + 60.0
    minted.minted_at = later
    monkeypatch.setattr(writes, "_clock", lambda: later)
    _assert_refused_as_moved_and_spent(_redeem_or_act(action, minted), action, minted)


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1c_s3_a_sitting_moved_to_the_new_gos_before_consume_is_refused_and_spent(real_fire, action):
    """probe_premint.py's second case: an EXACT str, the new GO's own sitting, set before
    consume -- review31's G1 binding, which the REAL fire then passes (_reserve trapped)."""
    sitting, _limit = real_fire
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    sitting[0] = "s2"
    minted.sitting = "s2"
    _assert_refused_as_moved_and_spent(_redeem_or_act(action, minted), action, minted)


@pytest.mark.parametrize("action", ACTIONS)
def test_w1c_a_preview_written_outside_the_door_is_refused_and_spent(armed, action):
    """A plain attribute write, as the preview itself wrote one before W1c: not the preview
    the door recorded."""
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    minted.preview = {"file": {"sha256_prefix": "0" * 16}, "written": "outside the door"}
    outcome = _redeem_or_act(action, minted)
    assert "preview" in outcome, outcome
    _assert_refused_as_moved_and_spent(outcome, action, minted)


@pytest.mark.parametrize("action", ACTIONS)
def test_w1c_control_a_preview_written_through_the_door_still_acts(recorded, action):
    """THE CONTROL: a preview written through the door is redeemed, and the act reads
    exactly what the door recorded."""
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    block = {"file": {"sha256_prefix": "a" * 16}, "written": "through the door"}
    _attach(minted, block)
    outcome = _redeem_or_act(action, minted)
    assert outcome.startswith("redeemed, then REACHED"), outcome
    assert recorded[-1].preview == block


@pytest.mark.parametrize("action", ACTIONS)
def test_w1c_a_change_in_place_between_mint_and_consume_reaches_nothing(recorded, action):
    """The very objects, changed IN PLACE before consume, so no identity compare can see it:
    the act reads the copies made when mint set them and the door recorded the preview."""
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    _attach(minted, {"recorded": "by the door"})
    minted.observation.facts["planted"] = "before consume"
    minted.preview["planted"] = "before consume"
    outcome = _redeem_or_act(action, minted)
    assert outcome.startswith("redeemed, then REACHED"), outcome
    acted = recorded[-1]
    assert "planted" not in acted.observation.facts and "planted" not in acted.preview
    assert acted.preview == {"recorded": "by the door"}


def _minted_reading(action, monkeypatch, facts):
    """A grant MINTED, not yet redeemed, from a reading holding ``facts``."""
    monkeypatch.setattr(writes, "_take_observation",
                        lambda receipt, *, spec, target: _with_facts(target, facts))
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    monkeypatch.setattr(writes, "_take_observation",
                        lambda receipt, *, spec, target: _Observation(target))
    return minted


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1c_the_quota_emptied_in_place_before_consume_still_refuses(real_fire, action, monkeypatch):
    """A limit-reached reading, its quota emptied IN PLACE before consume: the REAL fire
    reads the reading mint froze, and refuses on the limit."""
    _sitting, limit = real_fire
    minted = _minted_reading(action, monkeypatch, {"quota": limit})
    minted.observation.facts["quota"].clear()
    outcome = _redeem_or_act(action, minted)
    assert outcome.startswith("redeemed, then refused") and "QUOTA_STATE_SHOWN" in outcome, outcome


def _attribute_writers(source: str, attribute: str, module: str) -> set[str]:
    """Every function in ``source`` that writes ``<anything>.<attribute>``: an assignment,
    augmented or annotated, a tuple target, or a ``setattr``/``__setattr__`` call naming it.
    Attributed to the INNERMOST function, so a nested helper is counted as itself."""
    tree = ast.parse(source)
    found: set[str] = set()
    for func in ast.walk(tree):
        if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        stack = list(func.body)
        while stack:
            node = stack.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            targets: list = []
            if isinstance(node, ast.Assign):
                targets = list(node.targets)
            elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
                targets = [node.target]
            while targets:
                target = targets.pop()
                if isinstance(target, (ast.Tuple, ast.List)):
                    targets.extend(target.elts)
                elif isinstance(target, ast.Attribute) and target.attr == attribute:
                    found.add(module + "." + func.name)
            if (isinstance(node, ast.Call) and len(node.args) >= 2
                    and isinstance(node.args[1], ast.Constant) and node.args[1].value == attribute
                    and ((isinstance(node.func, ast.Name) and node.func.id == "setattr")
                         or (isinstance(node.func, ast.Attribute) and node.func.attr == "__setattr__"))):
                found.add(module + "." + func.name)
            stack.extend(ast.iter_child_nodes(node))
    return found


def test_w1c_the_door_is_the_only_writer_of_a_grants_preview():
    """By the syntax tree, over every module of the package: the one function that writes
    ``.preview`` is the door. Before W1c it was ``writes.preview``, with a plain write."""
    writers: set[str] = set()
    for path in sorted((ROOT / "linkedin_server").glob("*.py")):
        writers |= _attribute_writers(path.read_text(encoding="utf-8"), "preview", path.stem)
    assert writers == {"writes._attach_preview"}, writers


def test_w1c_that_walk_would_notice_a_second_writer():
    """THE CONTROL, at the shapes it exists to reject."""
    smuggled = (
        "def _attach_preview(grant, block):\n"
        "    grant.preview = block\n"
        "\n"
        "async def preview(spec, grant):\n"
        "    if spec:\n"
        "        grant.preview = {}\n"
        "\n"
        "def shortcut(grant):\n"
        "    setattr(grant, 'preview', {})\n"
        "\n"
        "def nested(grant):\n"
        "    def inner():\n"
        "        object.__setattr__(grant, 'preview', {})\n"
        "    count, grant.preview = 1, {}\n"
    )
    assert _attribute_writers(smuggled, "preview", "m") == {
        "m._attach_preview", "m.preview", "m.shortcut", "m.inner", "m.nested"}


def test_w1c1_the_door_records_a_preview_once(armed):
    """review33c's W1c-1: a SECOND door call on a live grant replaced the recorded preview,
    and consume redeemed the replacement. The door records once, as the preview that mints
    the grant does; the second call is refused, and the record keeps the first block."""
    minted = writes.mint("save_job", _raw("save_job"), receipt="synthetic-receipt")
    first = {"file": {"sha256_prefix": "a" * 16}}
    writes._attach_preview(minted, first)
    with pytest.raises(WriteAttemptError, match="ONCE"):
        writes._attach_preview(minted, {"file": {"sha256_prefix": "e" * 16}})
    assert writes._MINTED[minted.token].preview_held is first and minted.preview is first


@pytest.mark.parametrize("action", ACTIONS)
def test_w1c1_a_second_door_call_is_refused_and_the_act_reads_the_first_preview(recorded, action):
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    first = {"file": {"sha256_prefix": "a" * 16}, "recorded": "first"}
    _attach(minted, first)
    try:
        _attach(minted, {"file": {"sha256_prefix": "e" * 16}, "recorded": "second"})
        second = "recorded"
    except WriteAttemptError:
        second = "refused"
    outcome = _redeem_or_act(action, minted)
    assert second == "refused", "the door recorded a second preview"
    assert outcome.startswith("redeemed, then REACHED"), outcome
    assert recorded[-1].preview == first


def test_w1c_only_mints_recorder_and_the_door_write_the_mint_registry():
    """The confinement rule for _MINTED, by the syntax tree, as for _OBSERVED."""
    from tests.test_writes import _functions_assigning_into

    source = pathlib.Path(writes.__file__).read_text(encoding="utf-8")
    assert _functions_assigning_into(source, "_MINTED") == {"_keep_minted", "_attach_preview"}


# ---------------------------------------------------------------------------
# W1d, W1e, B and C: review33c's warm re-read 3 (P13), folded into W1c by the team lead's addendum
# ---------------------------------------------------------------------------
# W1d, A: perform took ``spec`` from the caller's grant.action BEFORE its identity check and read it
# after the swap to the view. A grant whose CLASS is reassigned to a WriteGrant subclass, with an
# ``action`` property that reads as a sibling on its first read only, passed every check, and the act
# ran the sibling's spec. C: the same swap before consume put a sibling into the snapshot. W1e, D: the
# generation fire, called DIRECTLY with the caller's consumed object, reached _reserve. B: the
# freeze's deep-copy fallback kept an object whose __deepcopy__ returns itself.


def _shifty(sibling: str, sibling_on):
    """A WriteGrant subclass whose ``action`` reads as ``sibling`` on the reads ``sibling_on``
    picks, counted from 1, and as the held value otherwise (review33c's P13, A and C)."""

    class Shifty(writes.WriteGrant):
        @property
        def action(self):
            reads = self.__dict__.get("_reads", 0) + 1
            self.__dict__["_reads"] = reads
            return sibling if sibling_on(reads) else self.__dict__["action"]

        @action.setter
        def action(self, value):
            self.__dict__["action"] = value

    return Shifty


@pytest.fixture
def spec_seen(armed, monkeypatch):
    """The spec the act takes first, recorded and trapped: the anchor's, or the generation fire's."""
    seen: list = []

    def anchor(spec, target):
        seen.append(spec.action)
        raise Trip("anchor")

    async def fire(navigator, page, grant, *, spec, url):
        seen.append(spec.action)
        raise Trip("fire")

    monkeypatch.setattr(writes, "anchor_label_for", anchor)
    monkeypatch.setattr(ai_generation_write, "fire", fire)
    return seen


@pytest.mark.parametrize("action", _ACTION_REWRITABLE)
def test_w1d_control_without_a_class_swap_each_act_takes_its_own_spec(spec_seen, action):
    assert _perform(_granted(action)).startswith("REACHED")
    assert spec_seen == [action]


@pytest.mark.parametrize("action", _ACTION_REWRITABLE)
def test_w1d_a_grant_whose_class_is_swapped_after_consume_is_refused(spec_seen, action):
    """review33c's A: the class reassigned after consume, its action a sibling on the first
    read only -- the read that once took the spec -- and the held value on every later one."""
    grant = _granted(action)
    grant.__class__ = _shifty(_sibling(action), lambda reads: reads == 1)
    outcome = _perform(grant)
    assert outcome.startswith("refused") and "exactly" in outcome, (outcome, spec_seen)
    assert spec_seen == [], "an act took a spec"


@pytest.mark.parametrize("action", _ACTION_REWRITABLE)
def test_c_a_grant_whose_class_is_swapped_before_consume_is_not_redeemed(armed, action):
    """review33c's C: the swap before consume, the minted action on consume's two checks and a
    sibling from the third read on -- the read that once took the snapshot."""
    minted = writes.mint(action, _raw(action), receipt="synthetic-receipt")
    minted.__class__ = _shifty(_sibling(action), lambda reads: reads >= 3)
    outcome = _redeem_or_act(action, minted)
    assert outcome.startswith("refused at consume") and "exact types" in outcome, outcome


def test_w1d_nothing_taken_from_the_callers_object_is_read_after_the_view_swap():
    """By perform's syntax tree: every local name bound BEFORE ``grant = _view_of(redeemed)``
    and read after it is bound again after it, before that read. ``spec`` was the one that
    was not (review33c: 133 reads after the swap, never rebound)."""
    tree = ast.parse(pathlib.Path(writes.__file__).read_text(encoding="utf-8"))
    perform = next(node for node in tree.body
                   if isinstance(node, ast.AsyncFunctionDef) and node.name == "perform")
    body = perform.body
    swap = next(i for i, stmt in enumerate(body)
                if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call)
                and getattr(stmt.value.func, "id", None) == "_view_of"
                and any(isinstance(t, ast.Name) and t.id == "grant" for t in stmt.targets))

    def names(stmt, ctx):
        return {n.id for n in ast.walk(stmt) if isinstance(n, ast.Name) and isinstance(n.ctx, ctx)}

    bound_before = set().union(*(names(stmt, ast.Store) for stmt in body[:swap])) - {"grant"}
    stale = []
    for name in sorted(bound_before):
        loads = [i for i, stmt in enumerate(body[swap + 1:]) if name in names(stmt, ast.Load)]
        stores = [i for i, stmt in enumerate(body[swap + 1:]) if name in names(stmt, ast.Store)]
        if loads and not (stores and stores[0] < loads[0]):
            stale.append(name)
    assert "spec" in bound_before, "the walk lost the name it exists for"
    assert stale == [], stale


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1e_control_through_perform_the_real_fire_reaches_reserve(real_fire, action):
    assert _perform(_granted(action)) == "REACHED reserve"


@pytest.mark.parametrize("action", _GENERATIONS)
def test_w1e_the_fire_called_directly_with_the_callers_object_loads_nothing(real_fire, action):
    """review33c's D: the REAL fire called DIRECTLY with the caller's consumed object --
    ``performed`` set by hand and its sitting rewritten -- with the GO and family gates
    stood aside and _reserve trapped. perform refuses this grant (S1), and so must fire."""
    sitting, _limit = real_fire
    grant = _granted(action)
    spec = writes.spec_for_action(action)
    url = writes._generation_address(spec, grant)
    sitting[0] = "s2"
    grant.sitting = "s2"
    grant.performed = True
    try:
        asyncio.run(ai_generation_write.fire(_Trap("navigator"), _Trap("page"), grant, spec=spec, url=url))
        outcome = "RETURNED"
    except Trip as exc:
        outcome = "REACHED " + str(exc)
    except WriteAttemptError as exc:
        outcome = "refused: " + str(exc)
    assert outcome.startswith("refused") and "view perform() is acting on" in outcome, outcome


class _SelfCopy:
    """A value whose deep copy is itself, as its own ``__deepcopy__`` says (review33c's B)."""

    def __init__(self) -> None:
        self.value = "before"

    def __deepcopy__(self, memo):
        return self


def _real_observation(target: str, facts: dict):
    """A real ``Observation``, as a live read builds one (review33c's P13 B)."""
    url = "https://www.linkedin.com/jobs/view/%s/" % target
    return writes.Observation(
        target=target, target_kind="job_id", facts=facts, facts_url=url, state="off",
        state_why="", state_url=url, same_page_as_action=True, receipt="synthetic-receipt",
        observed_at=writes._clock())


def test_b_the_freeze_refuses_a_type_outside_its_closed_set():
    planted = _SelfCopy()
    with pytest.raises(WriteAttemptError, match="does not know"):
        frozen = writes._freeze({"facts": [planted]})
        assert frozen["facts"][0] is not planted, "the freeze kept the caller's object"


def test_b_control_a_value_of_the_closed_set_freezes_and_thaws_to_an_equal_private_copy():
    value = {"a": [1, 2.5, "x", None, True], "b": {"c": ("t", b"z")}, "d": {"e", "f"}}
    thawed = writes._thaw(writes._freeze(value))
    assert thawed == {"a": [1, 2.5, "x", None, True], "b": {"c": ("t", b"z")}, "d": frozenset({"e", "f"})}
    assert thawed is not value and thawed["a"] is not value["a"] and thawed["b"] is not value["b"]


def test_b_a_reading_that_holds_a_self_copying_value_mints_nothing(armed, monkeypatch):
    """The value is in the reading AT MINT: the freeze refuses it, and no grant exists."""
    monkeypatch.setattr(writes, "_take_observation", lambda receipt, *, spec, target: _real_observation(
        target, {"title": "x", "planted": _SelfCopy()}))
    with pytest.raises(WriteAttemptError, match="does not know"):
        writes.mint("save_job", _raw("save_job"), receipt="synthetic-receipt")
    assert not writes._GRANTS


def test_b_a_self_copying_value_planted_before_consume_never_reaches_the_view(armed, monkeypatch):
    """review33c's own B: planted in a real Observation's facts between mint and consume, then
    changed after consume. The act's view holds the facts mint froze, which never held it."""
    monkeypatch.setattr(writes, "_take_observation",
                        lambda receipt, *, spec, target: _real_observation(target, {"title": "x"}))
    captured: dict = {}
    real_view = writes._view_of

    def recording_view(redeemed):
        captured["view"] = real_view(redeemed)
        return captured["view"]

    monkeypatch.setattr(writes, "_view_of", recording_view)
    minted = writes.mint("save_job", _raw("save_job"), receipt="synthetic-receipt")
    planted = _SelfCopy()
    minted.observation.facts["planted"] = planted
    outcome = _redeem_or_act("save_job", minted)
    planted.value = "after"
    assert outcome.startswith("redeemed"), outcome
    assert "planted" not in captured["view"].observation.facts, "the view holds the caller's object"
