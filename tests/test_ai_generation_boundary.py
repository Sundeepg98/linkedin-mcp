"""THE BOUNDARY CHANGE for LinkedIn's AI generations: the write class, the four specs, the grant table and the generation door -- each refusal shown, red first.

Ruled: AI-GENERATION-IS-A-NON-OUTWARD-WRITE, AI-GENERATION-BUILT-AS-A-WRITE (R2) and
AI-GENERATION-FIRST-FIRE-IS-MEASURED; the orchestrator's brief to lane build31 (2026-11-29): the
act is R2's composed address opened THROUGH THE WRITE DOOR with no press, the class NON-OUTWARD
(``OUTWARD_CLASS_NAMES`` stays the ruled three), the flag off by default, a single-use grant
bound to the feature and its target, default-deny at every mechanism.

WHAT MOVED, AND WHAT DID NOT. Four ``WriteSpec`` rows joined ``writes.SANCTIONED_WRITES`` and
``writes.PERFORMABLE``; the write classes gained the act ``ai-generation`` (R3, non-outward);
the write door gained ``writes.assert_generation_url``, and ``browser.LinkedInBrowser.goto`` one
door swap, ``generation_of=``, which only ``ai_generation_write.fire`` asks for. The READ door
did not move: ``readonly.py`` is byte-identical, every one of its pinned digests unchanged
(``tests/test_readonly_boundary_invariant.py``), and it still refuses every generation address.
No ``SANCTIONED_MUTATIONS`` entry: nothing is pressed.

Nothing here reaches LinkedIn: the navigators are fakes, and every page is a stand-in.
"""
from __future__ import annotations

import ast
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from linkedin_server import ai_generation_write as w
from linkedin_server import outward_classes, readonly, writes
from linkedin_server.errors import WriteAttemptError

async def _fire(navigator, page, grant, **kwargs):
    """``w.fire`` as ``writes.perform`` calls it: on the view it is acting on (lane deletes33,
    W-BIS's W1e). The seam registers ``grant`` for the call, as perform registers its view."""
    with writes._acting(grant):
        return await w.fire(navigator, page, grant, **kwargs)


REPO = Path(__file__).resolve().parent.parent
JOB = "4" + "0" * 4 + "12345"
OTHER_JOB = "4" + "0" * 4 + "54321"

POSTING = sorted(w.POSTING_ACTIONS)
EVERY = sorted(w.ACTIONS)


@pytest.fixture(autouse=True)
def _isolated(monkeypatch):
    for name in (w.FEATURE_FLAG, w.GO_VARIABLE, writes.WRITES_FLAG, "LINKEDIN_AI_GENERATION_SITTING"):
        monkeypatch.delenv(name, raising=False)
    w.discard_ledger()
    writes.discard_all()
    yield
    w.discard_ledger()
    writes.discard_all()


def _on(monkeypatch, go: str) -> None:
    """Every gate the family asks, set: both flags, and the GO naming its sitting."""
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    monkeypatch.setenv(w.FEATURE_FLAG, "1")
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:{SITTING},{go}")


#: The sitting every GO here names (lane build31b: the cap's session, the GO's own).
SITTING = "s-test"


def _no_sitting(monkeypatch, action: str) -> None:
    """The GO's entries alone, naming no sitting."""
    monkeypatch.setenv(w.GO_VARIABLE, _go(action))


def _target(action: str) -> str:
    return w.SELF_TARGET if action in w.PROFILE_ACTIONS else JOB


def _go(action: str) -> str:
    return f"{w.ACTION_FEATURES[action]}:{_target(action)}"


def _url(action: str, target: str = "") -> str:
    return w.address_template(action).format(target=target or _target(action))


def _grant(action: str, *, consumed: bool = True, performed: bool = True, target: str = "") -> Any:
    quota = {"searched_in": "x", "searched_for": "x", "matched": "nothing", "numbers": [],
             "the_words_are": "x"}
    return writes.WriteGrant(action=action, target=target or _target(action), token="not-a-real-token",
                             minted_at=time.monotonic(), consumed=consumed, performed=performed,
                             observation=SimpleNamespace(facts={"quota": quota}), sitting=SITTING)


def _redeemed(action: str) -> Any:
    """A generation grant REDEEMED THROUGH THE REAL ``consume``, as the tool's
    confirming call produces one. Since the cold boundary review's F5,
    ``perform`` admits only the grant object ``consume`` handed out, so a grant
    built here and handed straight to ``perform`` is refused for being built by
    hand -- before any of the gates these tests are about."""
    grant = _grant(action, consumed=False, performed=False)
    # Kept as mint keeps one (lane deletes33, W1c): consume compares against mint's record.
    writes._keep_minted(grant)
    return writes.consume(grant.token, action=action, target=grant.target)


# ---------------------------------------------------------------------------
# 1. The grant table: four specs, performable, each its own tool
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("action", EVERY)
def test_each_generation_is_a_sanctioned_performable_write_with_its_own_tool(action):
    spec = writes.SANCTIONED_WRITES["linkedin_" + action]
    assert spec.action == action and spec.tool_name == "linkedin_" + action
    assert action in writes.PERFORMABLE and writes.grant_is_possible(spec)


@pytest.mark.parametrize("action", EVERY)
def test_each_spec_addresses_the_composed_address_and_excuses_no_forbidden_word(action):
    spec = writes.spec_for_action(action)
    assert spec.url_template == w.address_template(action)
    assert spec.url_pattern.pattern == w.address_pattern(action).pattern
    assert spec.exempt_substring is None and spec.exempt_substrings == () and spec.exempt_substrings_at == ()
    assert spec.target_kind == ("self" if action in w.PROFILE_ACTIONS else "job_id")
    assert spec.state_from == (w.PROFILE_STATE_FROM if action in w.PROFILE_ACTIONS else w.POSTING_STATE_FROM)
    assert spec.from_state == w.FEATURE_DRAWN and spec.to_state == w.GENERATION_MEASURED


@pytest.mark.parametrize("action", EVERY)
def test_each_spec_claims_no_reversibility_and_declares_its_outcome_unverifiable(action):
    spec = writes.spec_for_action(action)
    assert spec.reversibility_measured is False and spec.reversibility_class == "STILL-UNKNOWN"
    assert spec.unverifiable is not None
    assert spec.spends is None, "a cost no capture shows is not claimed"


def test_the_grant_table_grew_by_exactly_the_four():
    generation = {spec.action for spec in writes.SANCTIONED_WRITES.values()} & w.ACTIONS
    assert generation == w.ACTIONS


# ---------------------------------------------------------------------------
# 2. The class: non-outward; the outward set stays the ruled three
# ---------------------------------------------------------------------------


def test_the_class_is_non_outward_and_the_outward_set_is_unchanged():
    import sys

    sys.path.insert(0, str(REPO / "scripts"))
    import check_write_classes as wc

    assert wc.WRITE_CLASS_ACTS["ai-generation"] == "R3"
    assert outward_classes.OUTWARD_CLASS_NAMES == (
        "repost_or_share", "endorse_or_recommend", "delete_or_withdraw_own",
    )
    assert not w.ACTIONS & {spec.action for spec in outward_classes.OUTWARD_CLASS_SPECS.values()}


def test_no_press_is_sanctioned_for_a_generation():
    assert not [entry for entry in readonly.SANCTIONED_MUTATIONS if "ai_generation" in str(entry)]


# ---------------------------------------------------------------------------
# 3. The read door did not move
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("action", EVERY)
def test_the_read_door_still_refuses_every_generation_address(action):
    assert readonly.is_read_url(_url(action)) is False
    with pytest.raises(WriteAttemptError):
        readonly.assert_read_url(_url(action))


# ---------------------------------------------------------------------------
# 4. The generation door
# ---------------------------------------------------------------------------


#: EVERY REFUSAL BELOW RUNS WITH THE DOOR'S OWN GATES SET (lane build31b): the
#: door now asks the flags and the GO itself, so a case with them unset would
#: refuse for that reason and prove nothing about the reason it names.


@pytest.mark.parametrize("action", EVERY)
def test_the_door_admits_the_composed_address_for_a_redeemed_and_entered_grant(monkeypatch, action):
    _on(monkeypatch, _go(action))
    assert writes.assert_generation_url(_url(action), _grant(action)) == _url(action)


@pytest.mark.parametrize("unredeemed", [{"consumed": False}, {"performed": False}])
def test_the_door_refuses_a_grant_perform_has_not_entered(monkeypatch, unredeemed):
    _on(monkeypatch, _go(POSTING[0]))
    with pytest.raises(WriteAttemptError):
        writes.assert_generation_url(_url(POSTING[0]), _grant(POSTING[0], **unredeemed))


def test_the_door_refuses_every_other_writes_grant(monkeypatch):
    _on(monkeypatch, _go(POSTING[0]))
    save = writes.WriteGrant(action="save_job", target=JOB, token="t", minted_at=time.monotonic(),
                             consumed=True, performed=True)
    with pytest.raises(WriteAttemptError):
        writes.assert_generation_url("https://www.linkedin.com/jobs/view/" + JOB + "/", save)
    with pytest.raises(WriteAttemptError):
        writes.assert_generation_url(_url(POSTING[0]), save)


@pytest.mark.parametrize("action", POSTING)
def test_the_door_refuses_another_postings_or_another_features_address(monkeypatch, action):
    _on(monkeypatch, _go(action))
    with pytest.raises(WriteAttemptError):
        writes.assert_generation_url(_url(action, OTHER_JOB), _grant(action))
    other = next(a for a in POSTING if a != action)
    with pytest.raises(WriteAttemptError):
        writes.assert_generation_url(_url(other), _grant(action))


def test_the_door_refuses_a_page_minted_key_riding_on_the_address(monkeypatch):
    action = POSTING[0]
    _on(monkeypatch, _go(action))
    with pytest.raises(WriteAttemptError):
        writes.assert_generation_url(_url(action) + "&trackingId=x", _grant(action))


# ---------------------------------------------------------------------------
# 4b. The door asks the flags and the GO itself, not the grant alone
#     (lane build31b, 2026-11-29: review31's F1, RULED REQUIRED)
# ---------------------------------------------------------------------------
#
# review31's ``Q1.goto-swap-forged``: a ``WriteGrant`` built by hand, consumed
# and entered, opened the browser's generation door with the writes flag, the
# family's flag and the GO all unset, and the page loaded. The door now asks
# each of the three itself. NOT THE CAP: the fire reserves its ledger line
# before the browser asks this door, so a door that asked the cap would refuse
# every fire (``test_the_door_does_not_ask_the_cap``).

#: And the GO's sitting entry: ``go_refusal`` asks it, so the door does (lane build31b).
_DOOR_VARIABLES = (writes.WRITES_FLAG, w.FEATURE_FLAG, w.GO_VARIABLE)
_NO_SITTING = "the GO's sitting entry"


@pytest.mark.parametrize("action", EVERY)
@pytest.mark.parametrize("missing", ("every one",) + _DOOR_VARIABLES + (_NO_SITTING,))
def test_the_door_refuses_a_hand_built_grant_without_the_flags_or_the_go(monkeypatch, action, missing):
    _on(monkeypatch, _go(action))
    if missing == _NO_SITTING:
        _no_sitting(monkeypatch, action)
    for name in (_DOOR_VARIABLES if missing == "every one" else ()):
        monkeypatch.delenv(name)
    if missing in _DOOR_VARIABLES:
        monkeypatch.delenv(missing)
    with pytest.raises(WriteAttemptError):
        writes.assert_generation_url(_url(action), _grant(action))


@pytest.mark.parametrize("action", POSTING)
def test_the_door_refuses_a_go_that_names_another_target_or_another_feature(monkeypatch, action):
    other = next(a for a in POSTING if a != action)
    for go in (f"{w.ACTION_FEATURES[action]}:{OTHER_JOB}", f"{w.ACTION_FEATURES[other]}:{JOB}",
               f"{w.ENHANCE_FEATURE}:{w.SELF_TARGET}"):
        _on(monkeypatch, go)
        with pytest.raises(WriteAttemptError):
            writes.assert_generation_url(_url(action), _grant(action))


def test_the_profile_door_refuses_a_go_that_names_only_a_posting(monkeypatch):
    action = sorted(w.PROFILE_ACTIONS)[0]
    _on(monkeypatch, f"match_details:{JOB}")
    with pytest.raises(WriteAttemptError):
        writes.assert_generation_url(_url(action), _grant(action))


def test_a_door_refusal_quotes_no_go_and_no_target(monkeypatch):
    action = POSTING[0]
    _on(monkeypatch, f"{w.ACTION_FEATURES[action]}:{OTHER_JOB}")
    with pytest.raises(WriteAttemptError) as refused:
        writes.assert_generation_url(_url(action), _grant(action))
    assert OTHER_JOB not in str(refused.value) and JOB not in str(refused.value)


@pytest.mark.parametrize("action", EVERY)
def test_the_door_does_not_ask_the_cap(monkeypatch, action):
    _on(monkeypatch, _go(action))
    w._reserve(w.ACTION_FEATURES[action], _target(action))
    assert w.gate_refusal(action, _target(action))["error"] == "cap_spent"
    assert writes.assert_generation_url(_url(action), _grant(action)) == _url(action)


# ---------------------------------------------------------------------------
# 5. The browser swaps the door only when asked, and one function asks
# ---------------------------------------------------------------------------


class _Page:
    def __init__(self) -> None:
        self.visited: list[str] = []
        self.url = ""

    async def goto(self, url, **_kwargs):
        self.visited.append(url)
        self.url = url

    async def wait_for_load_state(self, *_args, **_kwargs):
        return None

    async def wait_for_timeout(self, *_args, **_kwargs):
        return None


def _navigator(monkeypatch):
    from linkedin_server import browser as browser_module

    nav = browser_module.LinkedInBrowser()

    async def _no_wait(*_args, **_kwargs):
        return 0.0

    monkeypatch.setattr(nav, "wait_for_rate_slot", _no_wait)
    return nav


async def test_the_read_door_refuses_and_the_generation_door_admits(monkeypatch):
    nav, page, action = _navigator(monkeypatch), _Page(), POSTING[0]
    _on(monkeypatch, _go(action))
    with pytest.raises(WriteAttemptError):
        await nav.goto(page, _url(action))
    assert page.visited == [], "the read door let a generation address through"
    await nav.goto(page, _url(action), settle_ms=1, generation_of=_grant(action))
    assert page.visited == [_url(action)]


@pytest.mark.parametrize("action", EVERY)
async def test_the_browser_loads_nothing_on_a_hand_built_grant_with_every_gate_unset(monkeypatch, action):
    """review31's ``Q1.goto-swap-forged``, through the browser itself: the
    flags and the GO unset (the autouse isolation), a grant built by hand."""
    nav, page = _navigator(monkeypatch), _Page()
    with pytest.raises(WriteAttemptError):
        await nav.goto(page, _url(action), settle_ms=1, generation_of=_grant(action))
    assert page.visited == [], "the browser loaded a generation on a hand-built grant"


async def test_a_fire_through_the_real_browser_still_makes_its_one_load(monkeypatch):
    """THE DOOR'S NEW CHECKS PASS INSIDE A FIRE: by the time the browser asks
    the door the fire has reserved its ledger line, and the door, which does
    not ask the cap, admits the load. The stand-in page draws no document, so
    the fire reports its measurement failed -- after the one load, counted."""
    action = POSTING[0]
    _on(monkeypatch, _go(action))
    nav, page = _navigator(monkeypatch), _Page()
    receipt = await _fire(nav, page, _grant(action), spec=writes.spec_for_action(action), url=_url(action))
    assert page.visited == [_url(action)]
    assert receipt["pages_loaded"] == 1 and len(w.ledger_lines()) == 1


async def test_the_generation_door_lets_no_read_address_through(monkeypatch):
    nav, page, action = _navigator(monkeypatch), _Page(), POSTING[0]
    _on(monkeypatch, _go(action))
    with pytest.raises(WriteAttemptError):
        await nav.goto(page, "https://www.linkedin.com/feed/", settle_ms=1, generation_of=_grant(action))
    with pytest.raises(WriteAttemptError):
        await nav.goto(page, _url(action), settle_ms=1, generation_of=_grant(action), named_profile=True)
    assert page.visited == []


def _package_sources():
    for folder in ("linkedin_server", "scripts"):
        for path in sorted((REPO / folder).rglob("*.py")):
            yield path, ast.parse(path.read_text(encoding="utf-8"))


def test_exactly_one_function_in_the_package_asks_for_the_generation_door():
    callers = []
    for path, tree in _package_sources():
        for function in ast.walk(tree):
            if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(function):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr == "goto"
                        and any(kw.arg == "generation_of" for kw in node.keywords)):
                    callers.append((path.name, function.name))
    assert sorted(set(callers)) == [("ai_generation_write.py", "fire")]


def test_the_generation_door_is_called_by_the_browser_and_the_fire_alone():
    """The browser swaps the door in; the fire checks it before its one load,
    as ``writes._load`` checks the read door before the navigator does."""
    users = set()
    for path, tree in _package_sources():
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr == "assert_generation_url":
                users.add(path.name)
    assert users == {"browser.py", "ai_generation_write.py"}, users


# ---------------------------------------------------------------------------
# 6. Default deny, at every mechanism
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("missing", [w.FEATURE_FLAG, w.GO_VARIABLE, "the GO's sitting entry"])
async def test_the_tool_refuses_before_any_browser_session_opens(monkeypatch, missing):
    from linkedin_server import server

    _on(monkeypatch, _go(POSTING[0]))
    if missing.startswith("LINKEDIN_"):
        monkeypatch.delenv(missing)
    else:
        _no_sitting(monkeypatch, POSTING[0])

    class _NoSession:
        def session(self):
            raise AssertionError("a browser session was opened for a refused generation")

    monkeypatch.setattr(server, "BROWSER", _NoSession())
    refused = await server._write_tool(POSTING[0], JOB, "")
    assert refused["performed"] is False and refused["pages_loaded"] == 0


class _NoNavigator:
    async def goto(self, *_args: Any, **_kwargs: Any) -> str:
        raise AssertionError("a refused generation loaded a page")


@pytest.mark.parametrize("missing", [w.FEATURE_FLAG, w.GO_VARIABLE, "the GO's sitting entry"])
async def test_the_preview_refuses_before_it_reads_anything(monkeypatch, missing):
    action = POSTING[0]
    _on(monkeypatch, _go(action))
    if missing.startswith("LINKEDIN_"):
        monkeypatch.delenv(missing)
    else:
        _no_sitting(monkeypatch, action)
    refused = await writes.preview(writes.spec_for_action(action), target=JOB,
                                   navigator=_NoNavigator(), page=None)
    assert refused["performed"] is False and refused["pages_loaded"] == 0
    assert "to_confirm" not in refused and not writes._GRANTS


@pytest.mark.parametrize("action", EVERY)
def test_mint_refuses_a_generation_grant_without_its_go(monkeypatch, action):
    _on(monkeypatch, f"{w.ACTION_FEATURES[action]}:{OTHER_JOB if action in w.POSTING_ACTIONS else JOB}")
    spec = writes.spec_for_action(action)
    observation = writes._record(spec, target=_target(action), facts={}, facts_url="x",
                                 state=w.FEATURE_DRAWN, state_why="x", state_url="x",
                                 same_page_as_action=False)
    with pytest.raises(WriteAttemptError):
        writes.mint(action, _target(action), receipt=observation.receipt)
    assert not writes._GRANTS


@pytest.mark.parametrize("action", EVERY)
def test_mint_issues_one_single_use_grant_bound_to_the_feature_and_target(monkeypatch, action):
    _on(monkeypatch, _go(action))
    spec = writes.spec_for_action(action)
    observation = writes._record(spec, target=_target(action), facts={}, facts_url="x",
                                 state=w.FEATURE_DRAWN, state_why="x", state_url="x",
                                 same_page_as_action=False)
    grant = writes.mint(action, _target(action), receipt=observation.receipt)
    assert grant.action == action and grant.target == _target(action)
    other = next(a for a in EVERY if a != action)
    with pytest.raises(WriteAttemptError):
        writes.consume(grant.token, action=other, target=_target(action))
    redeemed = writes.consume(grant.token, action=action, target=_target(action))
    assert redeemed.consumed is True
    with pytest.raises(WriteAttemptError):
        writes.consume(grant.token, action=action, target=_target(action))


class _Navigator:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    async def goto(self, page: Any, url: str, **kwargs: Any) -> str:
        self.calls.append((url, kwargs))
        return "https://www.linkedin.com/feed/"


async def test_perform_hands_a_generation_to_the_fire_for_one_load(monkeypatch):
    action = POSTING[0]
    _on(monkeypatch, _go(action))
    grant = _redeemed(action)
    navigator = _Navigator()
    receipt = await writes.perform(navigator, object(), grant)
    assert grant.performed is True
    assert navigator.calls == [(_url(action), {"settle_ms": w.FIRST_READ_SETTLE_MS, "generation_of": grant})]
    assert receipt["presses"] == 0 and receipt["pages_loaded"] == 1
    assert receipt["reason"] == "landed_elsewhere" and receipt["action"] == action
    with pytest.raises(WriteAttemptError):
        await writes.perform(navigator, object(), grant)
    assert len(navigator.calls) == 1


async def test_the_fire_checks_the_door_before_its_one_load(monkeypatch):
    """The fire checks the generation door itself, before the load, as
    ``writes._load`` checks the read door: handed an address its grant did not
    compose, it loads nothing and writes no ledger line."""
    action = POSTING[0]
    _on(monkeypatch, _go(action))
    navigator = _Navigator()
    with pytest.raises(WriteAttemptError):
        await _fire(navigator, object(), _grant(action), spec=writes.spec_for_action(action),
                     url=_url(action, OTHER_JOB))
    assert navigator.calls == [] and w.ledger_lines() == []


async def test_perform_refuses_a_generation_with_no_go_before_any_load(monkeypatch):
    action = POSTING[0]
    _on(monkeypatch, _go(action))
    grant = _redeemed(action)  # redeemed while the GO stood, so the GO is what refuses
    monkeypatch.delenv(w.GO_VARIABLE)
    navigator = _Navigator()
    with pytest.raises(WriteAttemptError) as excinfo:
        await writes.perform(navigator, object(), grant)
    assert "not handed out" not in str(excinfo.value)
    assert navigator.calls == [] and w.ledger_lines() == []


# ---------------------------------------------------------------------------
# 7. The surface says what the code does about the GO and the cap (lane
#    build31b, review31's third pass, D1)
# ---------------------------------------------------------------------------


def test_the_surface_says_what_the_code_does_about_the_go_and_the_cap():
    """review31's D1: the four tools' docstring and the server's instructions
    still described build31's GO and cap -- "TWO per process", no
    ``sitting:<id>`` entry -- after the cap became two per SITTING on a
    persistent ledger and the GO came to name its sitting. A GO built from
    those words is refused (``no_sitting``): it fails closed, but the surface
    printed a claim it cannot derive. Both now say what the code does."""
    from linkedin_server.server import mcp

    tree = ast.parse((REPO / "linkedin_server" / "server.py").read_text(encoding="utf-8"))
    docstrings = {node.name: ast.get_docstring(node) or "" for node in ast.walk(tree)
                  if isinstance(node, ast.AsyncFunctionDef) and node.name.startswith("linkedin_set_")
                  and node.name.endswith("_generated")}
    assert sorted(docstrings) == sorted(f"linkedin_{action}" for action in EVERY)
    for where, text in (("the server's instructions", mcp.instructions or ""),
                        ("the match-details docstring, which speaks for all four",
                         docstrings["linkedin_set_match_details_generated"])):
        flat = " ".join(text.split())
        assert "per process" not in flat, where
        assert "sitting:<id>" in flat, where
        assert "per sitting" in flat, where
    for name, text in docstrings.items():
        assert "per process" not in " ".join(text.split()), name
