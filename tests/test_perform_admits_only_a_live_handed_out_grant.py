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
    writes._GRANTS[planted.token] = planted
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
    assert writes._HANDED_OUT and writes._GRANTS and writes._SUPERSEDED
    writes.discard_all()
    assert not writes._HANDED_OUT and not writes._GRANTS and not writes._SUPERSEDED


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
    # The digest the preview read and printed, carried on the grant as the real preview does.
    minted.preview = {"file": {"sha256_prefix": "a" * 16, "bytes": 25}}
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
