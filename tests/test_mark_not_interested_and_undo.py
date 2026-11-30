"""``mark_not_interested_and_undo`` -- ``N 154``'s round trip, one composite act -- built to ready-to-fire, unfired.

WHAT THE ACT IS. On the permalink of ONE feed item whose urn he names: the
item's own control menu is opened, its ``Not interested`` pressed only in the
menu that trigger owns -- ``linkedin_mark_not_interested``'s two presses,
unchanged -- and then, as the hide page's NEXT STEP, the ``Undo`` LinkedIn
draws in the hidden item's place, pressed only when the hide drew exactly one
NEW visible undo in the page's main. Behind one grant, under
HIS-OWN-CURATION-NOT-OUTWARD. The team lead's Round T note ACCEPTS one
residual -- an undo not found leaves the hide standing -- and requires the
tool to report it as such, never as success.

THE PAGES ARE REAL: ``tests/test_mark_not_interested.py``'s, imported, never
re-written -- live session 11's tracked permalink (load 29), its menu's words
put back by keyed shape, its trigger labelled with LinkedIn's measured prefix
and a SYNTHETIC name. WHAT EACH PRESS LEAVES IS A FIXTURE CHOICE, named per
world: no capture holds the page after the hide, or after its undo.

NOTHING HERE REACHES LINKEDIN: a local headless Chromium, every request the
page starts refused by its own route.
"""
from __future__ import annotations

import json
from typing import Optional

import pytest

from linkedin_server import feed_curation as fc
from linkedin_server import feed_hide_undo as fhu
from linkedin_server import readonly, server, writes
from linkedin_server.errors import WriteAttemptError
from linkedin_server.writes import consume, preview, spec_for_action
from tests.test_mark_not_interested import (  # noqa: F401 -- page is a fixture
    CLOSED,
    CLOSED_COPY,
    LABEL,
    OPEN,
    URN,
    _plant,
    page,
)
from tests.test_writes import browser_page, writes_on  # noqa: F401 -- fixtures

ACTION = fhu.ACTION
SPEC = spec_for_action(ACTION)
URL = SPEC.url_template.format(target=URN)
FORWARD = spec_for_action(fc.ACTION)

#: WHAT EACH PRESS LEAVES, the test's choice. After ``Not interested``:
#: ``undo`` draws one undo in the page's main and hides the item's trigger, as
#: a card replaced by its hidden state is DERIVED to; ``undo_keep`` draws the
#: undo and leaves the trigger drawn; ``undo_keep_expiring`` does too, and its
#: undo vanishes the moment a press reaches for it, an undo EXPIRED before its
#: press; ``two_undos`` draws two in main;
#: ``undo_elsewhere`` draws one outside main, as a toast would be; ``nothing``
#: draws nothing; ``open`` leaves the menu open with its item. After ``Undo``:
#: ``restore`` removes the undo and draws the trigger again; ``stay`` leaves
#: both as they are; ``vanish`` removes the undo and leaves the trigger hidden.
_SCRIPT = """<script>
window.__triggerPresses = 0; window.__itemPresses = 0; window.__undoPresses = 0;
window.__otherPresses = 0;
document.addEventListener('click', function (e) {
  var trigger = e.target.closest('main button[aria-label^="Open control menu"]');
  var pop = document.querySelector('[data-floating-ui-portal] [popover]');
  if (trigger) {
    window.__triggerPresses += 1;
    trigger.setAttribute('aria-expanded', 'true');
    if (pop && !pop.matches(':popover-open')) pop.showPopover();
    return;
  }
  var undo = e.target.closest('button.planted-undo');
  if (undo) {
    window.__undoPresses += 1;
    var after = '%(after)s';
    if (after === 'stay') return;
    undo.parentNode.remove();
    if (after === 'restore') {
      document.querySelector('main button[aria-label^="Open control menu"]').style.display = '';
    }
    return;
  }
  var item = e.target.closest('[role=menuitem]');
  if (!item) { window.__otherPresses += 1; return; }
  e.preventDefault();
  if ((item.textContent || '').replace(/\\s+/g, ' ').trim() !== 'Not interested') {
    window.__otherPresses += 1; return;
  }
  window.__itemPresses += 1;
  var leave = '%(leave)s';
  if (leave === 'open') return;
  if (pop) pop.hidePopover();
  var own = document.querySelector('main button[aria-label^="Open control menu"]');
  own.removeAttribute('aria-expanded');
  function card(where) {
    var d = document.createElement('div');
    d.innerHTML = '<p>x</p><button type="button" class="planted-undo">Undo</button>';
    where.appendChild(d);
  }
  if (leave === 'undo' || leave === 'two_undos') { own.style.display = 'none'; card(document.querySelector('main')); }
  if (leave === 'two_undos') card(document.querySelector('main'));
  if (leave === 'undo_keep') card(document.querySelector('main'));
  if (leave === 'undo_keep_expiring') {
    card(document.querySelector('main'));
    var expiring = document.querySelector('main button.planted-undo');
    ['pointerover', 'pointermove', 'mouseover', 'mousemove', 'pointerdown', 'mousedown'].forEach(function (kind) {
      expiring.addEventListener(kind, function () { if (expiring.parentNode) expiring.parentNode.remove(); }, true);
    });
  }
  if (leave === 'undo_elsewhere') { own.style.display = 'none'; card(document.body); }
}, true);
</script>"""

#: AN UNDO ALREADY IN THE PAGE'S MAIN BEFORE ANY PRESS -- an earlier action's,
#: or another item's. PLANTED: no capture holds one.
_STALE_UNDO = '<div><p>x</p><button type="button" class="planted-undo">Undo</button></div>'


def answering(leave: str, after: str = "restore", *, stale: bool = False) -> str:
    """The OPEN capture made closed -- its trigger's aria-expanded removed --
    with the press-answering script; ``stale`` plants an undo in the page's
    main before any press."""
    closed = _plant(OPEN, f'aria-label="{LABEL}" aria-expanded="true"', f'aria-label="{LABEL}"')
    if stale:
        closed = _plant(closed, "</main>", _STALE_UNDO + "</main>")
    return closed.replace("</body>", _SCRIPT % {"leave": leave, "after": after} + "</body>", 1)


class Navigator:
    def __init__(self, *worlds: str):
        self.worlds = list(worlds)
        self.gotos: list[str] = []

    async def goto(self, page, url: str, **_kwargs) -> str:
        self.gotos.append(url)
        if url != URL:
            raise AssertionError(f"the gate asked for {url!r}, which this test did not freeze")
        html = self.worlds.pop(0) if len(self.worlds) > 1 else self.worlds[0]
        await page.set_content(html, wait_until="domcontentloaded", timeout=60_000)
        return url


async def _witness(page) -> dict[str, int]:
    return await page.evaluate(
        "() => ({trigger: window.__triggerPresses || 0, item: window.__itemPresses || 0,"
        " undo: window.__undoPresses || 0, other: window.__otherPresses || 0})"
    )


@pytest.fixture(autouse=True)
def _no_grants_survive_a_test():
    yield
    writes.discard_all()


@pytest.fixture
def fast_gates(monkeypatch):
    monkeypatch.setattr(fc, "MENU_POLL_MS", 5)
    monkeypatch.setattr(fhu, "UNDO_POLL_MS", 5)


# ---------------------------------------------------------------------------
# 0. Pure: the selectors, the verdicts
# ---------------------------------------------------------------------------


def test_the_selectors_are_feed_curations_and_the_undo_is_whole_in_main():
    assert fhu.TRIGGER == fc.TRIGGER
    assert fhu.NOT_INTERESTED == fc.NOT_INTERESTED
    assert fhu.UNDO == "Undo" and fhu.UNDO in fc.UNDO_WORDS
    assert fhu.UNDO_IN_MAIN.startswith("main ")
    assert ':text-is("Undo")' in fhu.UNDO_IN_MAIN and fhu.UNDO_IN_MAIN.endswith("visible=true")
    assert "Example" not in fhu.TRIGGER + fhu.UNDO_IN_MAIN
    assert fhu.URL_TEMPLATE == fc.URL_TEMPLATE


_BEFORE_HIDE = {"triggers": 1, "triggers_visible": 1, "triggers_expanded": 1,
                "items_visible": 1, "items_in_owned_menu": 1, "undo_in_main": 0}
_AFTER_HIDE = {"triggers": 1, "triggers_visible": 0, "undo_controls": 1, "undo_in_main": 1}


def test_the_undo_is_queued_only_on_the_one_new_undo_this_hide_drew():
    go = fhu.undo_verdict(_AFTER_HIDE, before=_BEFORE_HIDE)
    assert go["proceed"] is True and go["selector"] == fhu.UNDO_IN_MAIN
    cases = {
        "no_baseline": fhu.undo_verdict(_AFTER_HIDE, before=None),
        "undo_before_the_hide": fhu.undo_verdict(
            dict(_AFTER_HIDE, undo_in_main=2), before=dict(_BEFORE_HIDE, undo_in_main=1)),
        "undo_not_found": fhu.undo_verdict(dict(_AFTER_HIDE, undo_in_main=0), before=_BEFORE_HIDE),
        "undo_not_unique": fhu.undo_verdict(dict(_AFTER_HIDE, undo_in_main=2), before=_BEFORE_HIDE),
        "menu_still_open": fhu.undo_verdict(
            dict(_AFTER_HIDE, triggers_expanded=1, items_in_owned_menu=1), before=_BEFORE_HIDE),
        "unreadable": fhu.undo_verdict({"error": "TimeoutError"}, before=_BEFORE_HIDE),
    }
    for condition, verdict in cases.items():
        assert verdict["proceed"] is False and verdict["selector"] == "", condition
        assert verdict["refused_condition"] == condition, (condition, verdict["refused_condition"])
        # EVERY REFUSAL SAYS THE RESIDUAL, because the hide was already pressed.
        assert fhu.RESIDUAL_ACCEPTED in verdict["why"], condition


def test_restored_is_two_changes_and_the_residual_is_never_success():
    after_restore = {"triggers": 1, "triggers_visible": 1, "undo_in_main": 0}
    _f, state, why = fhu.verification_verdict(
        after_restore, hide_before=_BEFORE_HIDE, undo_before=_AFTER_HIDE,
        hide_pressed=True, undo_pressed=True)
    assert state == fhu.RESTORED and why.startswith(fhu.RESTORED_BY_THE_UNDO + ":"), why
    assert fhu.RESIDUAL_ACCEPTED not in why
    # THE TRIGGER NEVER LEFT (review33c's T2-1): drawn before the undo and after
    # it is a state, not a change -- unverified, the residual named.
    _f, state, why = fhu.verification_verdict(
        after_restore, hide_before=_BEFORE_HIDE, undo_before=dict(_AFTER_HIDE, triggers_visible=1),
        hide_pressed=True, undo_pressed=True)
    assert state == fhu.UNKNOWN and fhu.RESIDUAL_ACCEPTED in why, why
    # THE UNDO PRESSED AND STILL DRAWN, THE ITEM NOT BACK: the hide stands.
    _f, state, why = fhu.verification_verdict(
        _AFTER_HIDE, hide_before=_BEFORE_HIDE, undo_before=_AFTER_HIDE,
        hide_pressed=True, undo_pressed=True)
    assert state == fhu.HIDDEN and why.startswith(fhu.HIDE_STANDS + ":"), why
    assert fhu.RESIDUAL_ACCEPTED in why
    # THE UNDO GONE AND THE ITEM NOT BACK: neither reading is taken.
    _f, state, why = fhu.verification_verdict(
        {"triggers": 1, "triggers_visible": 0, "undo_in_main": 0}, hide_before=_BEFORE_HIDE,
        undo_before=_AFTER_HIDE, hide_pressed=True, undo_pressed=True)
    assert state == fhu.UNKNOWN and why.startswith(fhu.UNVERIFIED + ":"), why
    assert fhu.RESIDUAL_ACCEPTED in why
    # THE ITEM BACK AND THE UNDO STILL DRAWN: contradictory, not restored.
    _f, state, why = fhu.verification_verdict(
        dict(after_restore, undo_in_main=1), hide_before=_BEFORE_HIDE,
        undo_before=_AFTER_HIDE, hide_pressed=True, undo_pressed=True)
    assert state == fhu.UNKNOWN, why
    # THE UNDO NEVER PRESSED, THE HIDE LANDED (a new undo beside the item).
    _f, state, why = fhu.verification_verdict(
        _AFTER_HIDE, hide_before=_BEFORE_HIDE, hide_pressed=True, undo_pressed=False)
    assert state == fhu.HIDDEN and why.startswith(fhu.HIDE_STANDS + ":"), why
    assert fhu.RESIDUAL_ACCEPTED in why
    # THE UNDO NEVER PRESSED AND NOTHING DRAWN: the hide may stand.
    _f, state, why = fhu.verification_verdict(
        {"triggers": 1, "triggers_visible": 1}, hide_before=_BEFORE_HIDE,
        hide_pressed=True, undo_pressed=False)
    assert state == fhu.UNKNOWN and why.startswith(fhu.UNVERIFIED + ":"), why
    assert fhu.RESIDUAL_ACCEPTED in why
    # THE HIDE NOT LANDED: the menu still open with its item -- nothing hidden.
    _f, state, why = fhu.verification_verdict(
        _BEFORE_HIDE, hide_before=_BEFORE_HIDE, hide_pressed=True, undo_pressed=False)
    assert state == fhu.SHOWN and why.startswith(fhu.NOT_LANDED + ":"), why
    assert fhu.RESIDUAL_ACCEPTED not in why
    # NOTHING PRESSED PAST THE TRIGGER.
    _f, state, why = fhu.verification_verdict({}, hide_pressed=False)
    assert state == fhu.SHOWN and why.startswith(fhu.NOT_PRESSED + ":"), why
    # A READING THAT FAILED, AFTER A HIDE.
    _f, state, why = fhu.verification_verdict(
        {"error": "TimeoutError"}, hide_before=_BEFORE_HIDE, hide_pressed=True)
    assert state == fhu.UNKNOWN and fhu.RESIDUAL_ACCEPTED in why
    # A MISSING BASELINE WITH BOTH PRESSED: no change can be shown.
    _f, state, why = fhu.verification_verdict(
        after_restore, hide_before=None, undo_before=_AFTER_HIDE,
        hide_pressed=True, undo_pressed=True)
    assert state == fhu.UNKNOWN and fhu.RESIDUAL_ACCEPTED in why
    assert set(fhu.OUTCOMES) == {fhu.RESTORED_BY_THE_UNDO, fhu.HIDE_STANDS, fhu.NOT_LANDED,
                                 fhu.NOT_PRESSED, fhu.UNVERIFIED}


def test_the_residual_line_names_only_the_states_a_hide_can_leave():
    assert fhu.residual_for(fhu.RESTORED, hide_pressed=True) is None
    assert fhu.residual_for(fhu.SHOWN, hide_pressed=True) is None
    assert fhu.residual_for(fhu.HIDDEN, hide_pressed=False) is None
    assert fhu.residual_for(fhu.HIDDEN, hide_pressed=True) == fhu.RESIDUAL_ACCEPTED
    assert fhu.residual_for(fhu.UNKNOWN, hide_pressed=True) == fhu.RESIDUAL_ACCEPTED
    assert "not success" in fhu.RESIDUAL_ACCEPTED.lower()


# ---------------------------------------------------------------------------
# 1. The captures draw what the readers read
# ---------------------------------------------------------------------------


async def test_the_undo_gate_over_the_planted_pages(page, fast_gates):
    # THE CLOSED CAPTURE: the item shown, no undo anywhere -- the hide's baseline.
    await page.set_content(CLOSED, wait_until="domcontentloaded", timeout=60_000)
    reading = await fc.read_item(page)
    assert fc.item_verdict(reading)[1] == fc.SHOWN
    assert reading["undo_in_main"] == 0
    # A PAGE DRAWING ONE UNDO IN MAIN AND NONE BEFORE: the gate proceeds.
    one = _plant(CLOSED, "</main>", _STALE_UNDO + "</main>")
    await page.set_content(one, wait_until="domcontentloaded", timeout=60_000)
    verdict = await fhu.undo_gate(page, before=reading)
    assert verdict["proceed"] is True, verdict["why"]
    # THE SAME PAGE, BUT THE BASELINE ALREADY COUNTED ONE: refused.
    refused = await fhu.undo_gate(page, before=dict(reading, undo_in_main=1))
    assert refused["refused_condition"] == "undo_before_the_hide"
    # AN UNDO OUTSIDE MAIN IS NEVER THE ITEM'S: refused, after its polls.
    elsewhere = _plant(CLOSED, "</body>", _STALE_UNDO + "</body>")
    await page.set_content(elsewhere, wait_until="domcontentloaded", timeout=60_000)
    refused = await fhu.undo_gate(page, before=reading)
    assert refused["refused_condition"] == "undo_not_found"
    assert refused["polls"] == fhu.UNDO_POLLS


# ---------------------------------------------------------------------------
# 2. The preview, the controls
# ---------------------------------------------------------------------------


async def test_the_preview_mints_on_the_permalink_and_names_the_round_trip(writes_on, page):
    nav = Navigator(CLOSED)
    block = await preview(SPEC, target=URN, navigator=nav, page=page)
    assert nav.gotos == [URL]
    assert block["direction"]["currently"] == fhu.SHOWN
    assert block["direction"]["after"] == fhu.RESTORED
    assert block["reversibility_class"] == "STILL-UNKNOWN"
    assert block["where"]["url"] == URL
    assert "Example Member" not in json.dumps(block)
    writes.discard_all()
    with pytest.raises(WriteAttemptError):
        await preview(SPEC, target=URN, navigator=Navigator(CLOSED_COPY), page=page)
    assert not writes._GRANTS


async def test_the_controls_writes_off_another_item_and_a_second_use(monkeypatch, page, fast_gates):
    monkeypatch.delenv(writes.WRITES_FLAG, raising=False)
    off = await server.linkedin_mark_not_interested_and_undo(URN)
    assert off["error"] == "writes_disabled" and off["performed"] is False
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    block = await preview(SPEC, target=URN, navigator=Navigator(CLOSED), page=page)
    with pytest.raises(WriteAttemptError, match="minted for target"):
        consume(block["to_confirm"], action=ACTION, target="urn:li:activity:7400000000000000002")
    # A GRANT FOR THE HIDE ALONE IS NOT A GRANT FOR THE ROUND TRIP, nor back.
    block = await preview(SPEC, target=URN, navigator=Navigator(CLOSED), page=page)
    with pytest.raises(WriteAttemptError):
        consume(block["to_confirm"], action=fc.ACTION, target=URN)
    block = await preview(SPEC, target=URN, navigator=Navigator(CLOSED), page=page)
    grant = consume(block["to_confirm"], action=ACTION, target=URN)
    await writes.perform(Navigator(answering("undo")), page, grant)
    with pytest.raises(WriteAttemptError, match="already been used once"):
        await writes.perform(Navigator(CLOSED), page, grant)


# ---------------------------------------------------------------------------
# 3. End to end: three presses, each appended by its gate
# ---------------------------------------------------------------------------


async def _run(page, world: str) -> dict:
    block = await preview(SPEC, target=URN, navigator=Navigator(CLOSED), page=page)
    grant = consume(block["to_confirm"], action=ACTION, target=URN)
    act = Navigator(world)
    receipt = await writes.perform(act, page, grant)
    assert act.gotos == [URL], "one load for the presses; the verification is in place"
    return receipt


async def test_the_hide_then_its_undo_is_restored(writes_on, page, fast_gates):
    receipt = await _run(page, answering("undo", "restore"))
    assert receipt["clicked"]["clicks_made"] == 3
    assert receipt["clicked"]["selector"] == fc.TRIGGER
    assert receipt["clicked"]["error"] is None
    assert await _witness(page) == {"trigger": 1, "item": 1, "undo": 1, "other": 0}
    assert receipt["curation_gate"]["proceeded"] is True
    undo = receipt["undo_gate"]
    assert undo["proceeded"] is True and undo["observed"]["undo_in_main"] == 1
    assert undo["after_the_undo_press"]["undo_in_main"] == 0
    assert undo["residual"] is None
    assert receipt["verification"]["observed_state"] == fhu.RESTORED
    assert receipt["performed"] is True
    assert "Example Member" not in json.dumps(receipt)


async def test_a_restore_beside_a_trigger_the_hide_never_removed_reads_unverified(writes_on, page, fast_gates):
    """REVIEW33C'S T2-1, THE ACCEPTED COST (the team lead's fix note). When the
    hide leaves the item's trigger drawn, a trigger drawn after the undo is a
    STATE, not a change, so even a genuine restore reads unverified -- never
    success -- with the residual named. Until the fix this read restored."""
    receipt = await _run(page, answering("undo_keep", "restore"))
    assert await _witness(page) == {"trigger": 1, "item": 1, "undo": 1, "other": 0}
    assert receipt["verification"]["observed_state"] == fhu.UNKNOWN
    assert receipt["performed"] is not True
    assert receipt["undo_gate"]["residual"] == fhu.RESIDUAL_ACCEPTED


async def test_an_undo_that_vanishes_beside_a_kept_trigger_is_never_restored(writes_on, page, fast_gates):
    """REVIEW33C'S T2-1, measured through the real preview, consume and perform:
    an undo that vanished, the item's trigger never having left, read
    item_restored with performed true."""
    receipt = await _run(page, answering("undo_keep", "vanish"))
    assert receipt["verification"]["observed_state"] != fhu.RESTORED
    assert receipt["performed"] is not True
    assert receipt["undo_gate"]["residual"] == fhu.RESIDUAL_ACCEPTED


async def test_an_undo_that_expired_before_its_press_is_never_restored(writes_on, page, fast_gates, monkeypatch):
    """REVIEW33C'S T2-1, the second shape: the undo the gate read is gone when
    the press reaches for it. It was never pressed, and it read item_restored
    with performed true while the receipt carried the click's error."""
    monkeypatch.setattr(writes, "CLICK_TIMEOUT_MS", 1_000)
    receipt = await _run(page, answering("undo_keep_expiring"))
    assert (await _witness(page))["undo"] == 0, "the expired undo was never pressed"
    assert receipt["verification"]["observed_state"] != fhu.RESTORED
    assert receipt["performed"] is not True
    assert receipt["undo_gate"]["residual"] == fhu.RESIDUAL_ACCEPTED


async def test_an_undo_that_does_not_land_leaves_the_hide_standing(writes_on, page, fast_gates):
    receipt = await _run(page, answering("undo", "stay"))
    assert receipt["clicked"]["clicks_made"] == 3
    assert receipt["verification"]["observed_state"] == fhu.HIDDEN
    assert receipt["verification"]["why"].startswith(fhu.HIDE_STANDS + ":")
    assert receipt["performed"] is not True
    assert receipt["undo_gate"]["residual"] == fhu.RESIDUAL_ACCEPTED


async def test_an_undo_that_vanishes_without_the_item_is_unverified(writes_on, page, fast_gates):
    receipt = await _run(page, answering("undo", "vanish"))
    assert receipt["verification"]["observed_state"] == fhu.UNKNOWN
    assert receipt["performed"] is not True
    assert receipt["undo_gate"]["residual"] == fhu.RESIDUAL_ACCEPTED


async def test_no_undo_found_is_the_accepted_residual_never_success(writes_on, page, fast_gates):
    """THE RESIDUAL THE NOTE ACCEPTS: the hide pressed, no undo drawn where
    the item is. Nothing more is pressed, and the receipt names it."""
    receipt = await _run(page, answering("nothing"))
    assert receipt["clicked"]["clicks_made"] == 2, "the trigger and the hide; never an undo"
    assert await _witness(page) == {"trigger": 1, "item": 1, "undo": 0, "other": 0}
    assert receipt["undo_gate"]["refused_condition"] == "undo_not_found"
    assert receipt["verification"]["observed_state"] == fhu.UNKNOWN
    assert receipt["performed"] is not True
    assert fhu.RESIDUAL_ACCEPTED in receipt["verification"]["why"]
    assert receipt["undo_gate"]["residual"] == fhu.RESIDUAL_ACCEPTED


async def test_an_undo_outside_the_main_is_never_pressed(writes_on, page, fast_gates):
    receipt = await _run(page, answering("undo_elsewhere"))
    assert receipt["clicked"]["clicks_made"] == 2
    assert await _witness(page) == {"trigger": 1, "item": 1, "undo": 0, "other": 0}
    assert receipt["undo_gate"]["refused_condition"] == "undo_not_found"
    assert receipt["performed"] is not True
    assert receipt["undo_gate"]["residual"] == fhu.RESIDUAL_ACCEPTED


async def test_two_undos_in_main_are_never_chosen_between(writes_on, page, fast_gates):
    receipt = await _run(page, answering("two_undos"))
    assert receipt["clicked"]["clicks_made"] == 2
    assert await _witness(page) == {"trigger": 1, "item": 1, "undo": 0, "other": 0}
    assert receipt["undo_gate"]["refused_condition"] == "undo_not_unique"
    assert receipt["verification"]["observed_state"] == fhu.HIDDEN
    assert receipt["verification"]["why"].startswith(fhu.HIDE_STANDS + ":")
    assert receipt["performed"] is not True


async def test_a_stale_undo_before_the_hide_is_never_pressed(writes_on, page, fast_gates):
    receipt = await _run(page, answering("undo", stale=True))
    assert receipt["clicked"]["clicks_made"] == 2
    assert await _witness(page) == {"trigger": 1, "item": 1, "undo": 0, "other": 0}
    assert receipt["curation_gate"]["observed"]["undo_in_main"] == 1
    assert receipt["undo_gate"]["refused_condition"] == "undo_before_the_hide"
    assert receipt["verification"]["observed_state"] == fhu.HIDDEN
    assert receipt["performed"] is not True
    assert receipt["undo_gate"]["residual"] == fhu.RESIDUAL_ACCEPTED


async def test_the_menu_left_open_is_not_landed_and_nothing_stands(writes_on, page, fast_gates):
    receipt = await _run(page, answering("open"))
    assert receipt["clicked"]["clicks_made"] == 2
    assert receipt["undo_gate"]["refused_condition"] == "menu_still_open"
    assert receipt["verification"]["observed_state"] == fhu.SHOWN
    assert receipt["verification"]["why"].startswith(fhu.NOT_LANDED + ":")
    assert receipt["performed"] is False
    assert receipt["undo_gate"]["residual"] is None


async def test_an_unowned_menu_is_never_pressed(writes_on, page, fast_gates):
    world = _plant(answering("undo"), 'aria-owns="k2c1ddb96"', 'aria-owns="kffffffff"')
    receipt = await _run(page, world)
    assert receipt["clicked"]["clicks_made"] == 1, "the trigger and nothing more"
    assert await _witness(page) == {"trigger": 1, "item": 0, "undo": 0, "other": 0}
    assert receipt["curation_gate"]["refused_condition"] == "item_outside_the_owned_menu"
    assert receipt["undo_gate"] is None
    assert receipt["performed"] is False
    assert receipt["verification"]["why"].startswith(fhu.NOT_PRESSED + ":")


# ---------------------------------------------------------------------------
# 4. The tables, the tool, and the pair
# ---------------------------------------------------------------------------


def test_the_tables_name_the_act():
    assert ACTION in writes.PERFORMABLE
    assert ACTION in writes.STRICT_PRESS_ACTIONS
    assert ACTION not in writes._TOGGLE_ACTIONS
    assert "IN PLACE" in writes._VERIFIED_FROM[ACTION]
    assert writes.anchor_label_for(SPEC) == fc.NOT_INTERESTED
    assert SPEC.target_kind == "item_urn" and SPEC.url_pattern.match(URL)
    assert SPEC.state_from == FORWARD.state_from
    assert (SPEC.from_state, SPEC.to_state) == (fhu.SHOWN, fhu.RESTORED)
    assert readonly.name_implies_write(SPEC.tool_name)
    assert callable(getattr(server, SPEC.tool_name, None))


def test_the_forward_tool_names_its_round_trip_and_is_unchanged():
    assert SPEC.tool_name in FORWARD.reversible_by
    assert (FORWARD.from_state, FORWARD.to_state) == (fc.SHOWN, fc.HIDDEN)
    assert "itself" in SPEC.reversible_by
    assert "ACCEPTED" in SPEC.residue
