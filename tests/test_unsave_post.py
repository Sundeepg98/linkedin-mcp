"""``unsave_post`` -- census row ``M C37``, the inverse of ``M C36``'s save -- built to ready-to-fire, unfired.

WHAT THE ACT IS. On the permalink of ONE feed item whose urn he names, the
item's own control menu is opened -- ``feed_curation``'s trigger, LinkedIn's
fixed "Open control menu" prefix -- and its ``Unsave`` item pressed, only if
the gate finds exactly one visible ``Unsave`` in the menu that pressed trigger
owns. Behind the grant, on SAVE-POST-UNDER-OWN-CURATION ("save, read the drawn
Unsave, unsave"), under HIS-OWN-CURATION-NOT-OUTWARD. Lane deletes33's Round
T, T1. The verification is IN PLACE, and reads a CHANGE.

THE PAGES ARE REAL, ``test_save_post``'s: live session 11's tracked permalink
(load 29), closed and open, and session 12's two permalink menus. PLANTED, each
an asserted edit: the trigger's label (LinkedIn's measured prefix and a
SYNTHETIC name); a SAVED item's menu -- its ``Save`` word replaced by the
DERIVED ``Unsave``, because no capture holds a saved item's menu; and, for a
press-answering world, a script that opens the menu as LinkedIn's does and
draws what the press leaves -- a fixture CHOICE named per world, because no
capture holds it.

NOTHING HERE REACHES LINKEDIN: a local headless Chromium, every request the
page starts refused by its own route.
"""
from __future__ import annotations

import json

import pytest

from linkedin_server import feed_curation as fc
from linkedin_server import feed_save as fs
from linkedin_server import feed_unsave as fu
from linkedin_server import readonly, server, writes
from linkedin_server.errors import WriteAttemptError
from linkedin_server.writes import consume, preview, spec_for_action
from tests.test_save_post import (  # noqa: F401 -- the shared harness and its fixtures
    CLOSED,
    CLOSED_COPY,
    LABEL,
    OPEN,
    S12_MENUS,
    URN,
    _SAVE_WORD,
    _labelled_open,
    _plant,
    page,
)
from tests.test_writes import browser_page, writes_on  # noqa: F401 -- fixtures

ACTION = fu.ACTION
SPEC = spec_for_action(ACTION)
URL = SPEC.url_template.format(target=URN)
_UNSAVE_WORD = ">\nUnsave\n<"

#: A SAVED ITEM'S MENU, DERIVED: the open capture with its ``Save`` word
#: replaced by ``Unsave`` -- the shape no capture holds.
SAVED_OPEN = _plant(OPEN, _SAVE_WORD, _UNSAVE_WORD)

_SCRIPT = """<script>
window.__triggerPresses = 0; window.__itemPresses = 0; window.__otherPresses = 0;
document.addEventListener('click', function (e) {
  var trigger = e.target.closest('main button[aria-label^="Open control menu"]');
  var pop = document.querySelector('[data-floating-ui-portal] [popover]');
  if (trigger) {
    window.__triggerPresses += 1;
    trigger.setAttribute('aria-expanded', 'true');
    if (pop && !pop.matches(':popover-open')) pop.showPopover();
    return;
  }
  var item = e.target.closest('[role=menuitem]');
  if (!item) return;
  e.preventDefault();
  if ((item.textContent || '').replace(/\\s+/g, ' ').trim() !== 'Unsave') {
    window.__otherPresses += 1; return;
  }
  window.__itemPresses += 1;
  var leave = '%(leave)s';
  if (leave === 'open') return;
  if (leave === 'flip') { item.textContent = 'Save'; return; }
  if (pop) pop.hidePopover();
  document.querySelector('main button[aria-label^="Open control menu"]').removeAttribute('aria-expanded');
  if (leave === 'unsaved') {
    var d = document.createElement('div');
    d.setAttribute('role', 'status');
    d.innerHTML = '<p>Unsaved</p>';
    document.querySelector('main').appendChild(d);
  }
}, true);
</script>"""

#: A LIVE REGION ALREADY CARRYING THE WORD BEFORE ANY PRESS. PLANTED, a fixture
#: CHOICE: no capture holds one, and it is the shape a real unsave's
#: confirmation is DERIVED to take -- the hardest case for a reading in place.
_STALE_REGION = '<div role="status"><p>Unsaved</p></div>'


def answering(leave: str, *, not_saved: bool = False, stale: bool = False) -> str:
    """The OPEN capture made closed, its menu a SAVED item's (DERIVED: ``Unsave``
    in ``Save``'s place), with the press-answering script. What the press leaves
    is the test's choice (``unsaved``, ``nothing``, ``open``, or ``flip``: the
    menu stays open and the item's word becomes ``Save``). ``not_saved`` keeps
    the captured ``Save``: an unsaved item. ``stale`` plants an 'unsaved' live
    region before any press."""
    closed = _plant(OPEN, f'aria-label="{LABEL}" aria-expanded="true"', f'aria-label="{LABEL}"')
    if not not_saved:
        closed = _plant(closed, _SAVE_WORD, _UNSAVE_WORD)
    extra = (_STALE_REGION if stale else "") + _SCRIPT % {"leave": leave}
    return closed.replace("</body>", extra + "</body>", 1)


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
        " other: window.__otherPresses || 0})"
    )


@pytest.fixture(autouse=True)
def _no_grants_survive_a_test():
    yield
    writes.discard_all()


@pytest.fixture
def fast_menu(monkeypatch):
    monkeypatch.setattr(fu, "MENU_POLL_MS", 5)


# ---------------------------------------------------------------------------
# 0. Pure: the selectors, the verdicts
# ---------------------------------------------------------------------------


def test_the_selectors_are_feed_curations_trigger_and_owned_portal_never_a_name():
    assert fu.TRIGGER == fs.TRIGGER == fc.TRIGGER
    assert fu.URL_TEMPLATE == fs.URL_TEMPLATE == fc.URL_TEMPLATE
    assert "data-menu-portal-anchor" in fu.ITEM_IN_OWNED_MENU
    assert "@aria-owns" in fu.ITEM_IN_OWNED_MENU and "@id" in fu.ITEM_IN_OWNED_MENU
    assert "normalize-space(.)='Unsave'" in fu.ITEM_IN_OWNED_MENU
    assert "normalize-space(.)='Save'" in fu.SAVE_IN_OWNED_MENU_VISIBLE
    assert fu.UNSAVE == fs.UNSAVE and fu.SAVE == fs.SAVE
    assert "Example" not in fu.TRIGGER + fu.ITEM_IN_OWNED_MENU


def test_the_verdicts_say_what_they_saw_in_counts():
    one = {"triggers": 1, "triggers_visible": 1}
    assert fu.item_verdict(one)[1] == fu.SHOWN
    assert fu.item_verdict({"triggers": 2, "triggers_visible": 2})[1] == fu.UNKNOWN
    assert fu.item_verdict(dict(one, triggers_expanded=1))[1] == fu.UNKNOWN
    owned = {"triggers_expanded": 1, "items_visible": 1, "items_in_owned_menu": 1}
    assert fu.menu_verdict(owned)["proceed"] is True
    assert fu.menu_verdict(owned)["selector"] == fu.ITEM_IN_OWNED_MENU
    # AN ITEM THAT IS NOT SAVED draws Save, never Unsave: refused as not unique,
    # and the why says the owned menu drew Save.
    not_saved = fu.menu_verdict(dict(owned, items_visible=0, items_in_owned_menu=0,
                                     save_in_owned_menu=1))
    assert not_saved["refused_condition"] == "item_not_unique"
    assert "draws 1 visible 'Save'" in not_saved["why"]
    assert fu.menu_verdict(dict(owned, items_in_owned_menu=0))["refused_condition"] == "item_outside_the_owned_menu"
    assert fu.menu_verdict(dict(owned, triggers_expanded=0))["refused_condition"] == "menu_not_open"
    assert fu.menu_verdict({"error": "TimeoutError"})["refused_condition"] == "unreadable"


def test_an_unsaved_reading_must_be_a_change_this_press_made():
    """SAVE-RECEIPT-NEEDS-A-CHANGE, applied to the inverse: a region drawn
    before the press, or a reading with no count before it, is no
    confirmation."""
    gate = {"triggers_expanded": 1, "items_visible": 1, "items_in_owned_menu": 1}
    stale = dict(gate, unsaved_regions=1)
    closed = {"triggers": 1}
    _facts, state, why = fu.verification_verdict(dict(closed, unsaved_regions=1), before=stale)
    assert state == fu.UNKNOWN and why.startswith(fu.UNVERIFIED + ":"), why
    _facts, state, why = fu.verification_verdict(dict(gate, unsaved_regions=1), before=stale)
    assert state == fu.SHOWN and why.startswith(fu.NOT_LANDED + ":"), why
    assert fu.verification_verdict(dict(closed, unsaved_regions=1),
                                   before=dict(gate, unsaved_regions=0))[1] == fu.UNSAVED
    assert fu.verification_verdict(dict(closed, unsaved_regions=2), before=stale)[1] == fu.UNSAVED
    flipped = {"triggers_expanded": 1, "items_in_owned_menu": 0, "save_in_owned_menu": 1}
    _facts, state, why = fu.verification_verdict(flipped, before=gate)
    assert state == fu.UNSAVED and why.startswith(fu.UNSAVED_BY_THE_PRESS + ":"), why
    # A Save already drawn before the press is no flip.
    assert fu.verification_verdict(flipped, before=dict(gate, save_in_owned_menu=1))[1] == fu.UNKNOWN
    assert fu.verification_verdict(dict(closed, unsaved_regions=1))[1] == fu.UNKNOWN
    assert fu.verification_verdict(dict(gate, unsaved_regions=1),
                                   before=dict(gate, unsaved_regions=0))[1] == fu.UNKNOWN
    _facts, state, why = fu.verification_verdict({}, before=None, pressed=False)
    assert state == fu.SHOWN and why.startswith(fu.NOT_PRESSED + ":"), why
    assert fu.verification_verdict({"error": "TimeoutError"}, before=stale)[1] == fu.UNKNOWN
    assert set(fu.OUTCOMES) == {fu.UNSAVED_BY_THE_PRESS, fu.NOT_LANDED, fu.NOT_PRESSED, fu.UNVERIFIED}


def test_the_confirmation_word_is_narrow():
    """DERIVED and narrow: 'saved' alone, or another toast's words, never reads
    as an unsave."""
    assert fu.UNSAVED_WORD.search("Unsaved") and fu.UNSAVED_WORD.search("Post unsaved.")
    assert not fu.UNSAVED_WORD.search("Saved")
    assert not fu.UNSAVED_WORD.search("Removed")


# ---------------------------------------------------------------------------
# 1. The captures draw what the readers read
# ---------------------------------------------------------------------------


async def test_the_readers_over_the_captures(page):
    async def read(html: str, show: bool = False):
        await page.set_content(html, wait_until="domcontentloaded", timeout=60_000)
        if show:
            await page.evaluate(
                "() => document.querySelector('[data-floating-ui-portal] [popover]').showPopover()"
            )
        return await fu.read_item(page)

    facts, state, why = fu.item_verdict(await read(CLOSED))
    assert state == fu.SHOWN, why
    assert (facts["triggers"], facts["triggers_expanded"], facts["items_visible"]) == (1, 0, 0)
    assert fu.item_verdict(await read(CLOSED_COPY))[1] == fu.UNKNOWN
    # THE OPEN CAPTURE AS CAPTURED -- an UNSAVED item's menu: Save, no Unsave.
    reading = await read(OPEN, show=True)
    assert (reading["triggers_expanded"], reading["items_visible"],
            reading["items_in_owned_menu"], reading["save_in_owned_menu"]) == (1, 0, 0, 1)
    assert fu.menu_verdict(reading)["refused_condition"] == "item_not_unique"
    # A SAVED ITEM'S MENU (DERIVED): Unsave is in the menu the trigger owns.
    reading = await read(SAVED_OPEN, show=True)
    assert (reading["triggers_expanded"], reading["items_visible"],
            reading["items_in_owned_menu"], reading["save_in_owned_menu"]) == (1, 1, 1, 0)
    assert fu.menu_verdict(reading)["proceed"] is True
    # SESSION 12's two permalink menus, each made a saved item's: the same.
    for kind, markup in S12_MENUS.items():
        reading = await read(_plant(_labelled_open(markup), _SAVE_WORD, _UNSAVE_WORD), show=True)
        assert (reading["triggers_expanded"], reading["items_visible"],
                reading["items_in_owned_menu"]) == (1, 1, 1), kind
        assert fu.menu_verdict(reading)["proceed"] is True, kind
    # THE PORTAL NOT OWNED: refused.
    stranger = _plant(SAVED_OPEN, 'aria-owns="k2c1ddb96"', 'aria-owns="kffffffff"')
    reading = await read(stranger, show=True)
    assert reading["items_visible"] == 1 and reading["items_in_owned_menu"] == 0
    assert fu.menu_verdict(reading)["refused_condition"] == "item_outside_the_owned_menu"


# ---------------------------------------------------------------------------
# 2. The preview, the controls
# ---------------------------------------------------------------------------


async def test_the_preview_mints_on_the_permalink_and_refuses_every_other_world(writes_on, page):
    nav = Navigator(CLOSED)
    block = await preview(SPEC, target=URN, navigator=nav, page=page)
    assert nav.gotos == [URL]
    assert block["direction"]["currently"] == fu.SHOWN
    assert block["direction"]["after"] == fu.UNSAVED
    assert block["where"]["url"] == URL
    assert "Example Member" not in json.dumps(block)
    writes.discard_all()
    two = _plant(CLOSED, f'aria-label="{LABEL}">',
                 f'aria-label="{LABEL}"></button><button type="button" aria-label="{LABEL}">')
    for label, html in (("the-reduced-copy", CLOSED_COPY), ("two-triggers", two)):
        with pytest.raises(WriteAttemptError) as raised:
            await preview(SPEC, target=URN, navigator=Navigator(html), page=page)
        assert not writes._GRANTS, label
        assert "Example Member" not in str(raised.value), label
    words = "a saved post about hiring"
    nav = Navigator(CLOSED)
    with pytest.raises(WriteAttemptError):
        await preview(SPEC, target=words, navigator=nav, page=page)
    assert nav.gotos == [] and not writes._GRANTS


async def test_the_controls_writes_off_another_item_and_a_second_use(monkeypatch, page, fast_menu):
    monkeypatch.delenv(writes.WRITES_FLAG, raising=False)
    off = await server.linkedin_unsave_post(URN)
    assert off["error"] == "writes_disabled" and off["performed"] is False
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    block = await preview(SPEC, target=URN, navigator=Navigator(CLOSED), page=page)
    with pytest.raises(WriteAttemptError, match="minted for target"):
        consume(block["to_confirm"], action=ACTION, target="urn:li:activity:7400000000000000002")
    block = await preview(SPEC, target=URN, navigator=Navigator(CLOSED), page=page)
    grant = consume(block["to_confirm"], action=ACTION, target=URN)
    await writes.perform(Navigator(answering("unsaved")), page, grant)
    with pytest.raises(WriteAttemptError, match="already been used once"):
        await writes.perform(Navigator(CLOSED), page, grant)


# ---------------------------------------------------------------------------
# 3. End to end: two presses, an in-place reading decides
# ---------------------------------------------------------------------------


async def _run(page, world: str) -> dict:
    block = await preview(SPEC, target=URN, navigator=Navigator(CLOSED), page=page)
    grant = consume(block["to_confirm"], action=ACTION, target=URN)
    act = Navigator(world)
    receipt = await writes.perform(act, page, grant)
    assert act.gotos == [URL], "one load for the press; the verification is in place"
    return receipt


async def test_two_presses_and_an_unsaved_confirmation_is_unsaved(writes_on, page, fast_menu):
    receipt = await _run(page, answering("unsaved"))
    assert receipt["clicked"]["clicks_made"] == 2
    assert receipt["clicked"]["selector"] == fu.TRIGGER
    assert receipt["clicked"]["error"] is None
    assert await _witness(page) == {"trigger": 1, "item": 1, "other": 0}
    gate = receipt["curation_gate"]
    assert gate["proceeded"] is True
    assert gate["after_the_item_press"]["unsaved_regions"] == 1
    assert receipt["verification"]["observed_state"] == fu.UNSAVED
    assert receipt["performed"] is True
    assert "Example Member" not in json.dumps(receipt)


async def test_an_item_that_is_not_saved_is_pressed_no_further(writes_on, page, fast_menu):
    """The menu draws the MEASURED Save, so the item is not saved: the trigger
    and nothing more -- Save is never pressed by the unsave."""
    receipt = await _run(page, answering("unsaved", not_saved=True))
    assert receipt["clicked"]["clicks_made"] == 1, "the trigger and nothing more"
    assert await _witness(page) == {"trigger": 1, "item": 0, "other": 0}
    assert receipt["curation_gate"]["refused_condition"] == "item_not_unique"
    assert receipt["performed"] is False
    assert receipt["verification"]["why"].startswith(fu.NOT_PRESSED + ":")


async def test_a_press_that_leaves_nothing_is_unknown_never_not_unsaved(writes_on, page, fast_menu):
    receipt = await _run(page, answering("nothing"))
    assert await _witness(page) == {"trigger": 1, "item": 1, "other": 0}
    assert receipt["verification"]["observed_state"] == fu.UNKNOWN
    assert receipt["performed"] == writes.UNKNOWN


async def test_the_menu_left_open_with_its_item_is_not_done(writes_on, page, fast_menu):
    receipt = await _run(page, answering("open"))
    assert receipt["verification"]["observed_state"] == fu.SHOWN
    assert receipt["performed"] is False


async def test_an_unowned_menu_is_never_pressed(writes_on, page, fast_menu):
    world = _plant(answering("unsaved"), 'aria-owns="k2c1ddb96"', 'aria-owns="kffffffff"')
    receipt = await _run(page, world)
    assert receipt["clicked"]["clicks_made"] == 1, "the trigger and nothing more"
    assert await _witness(page) == {"trigger": 1, "item": 0, "other": 0}
    assert receipt["curation_gate"]["refused_condition"] == "item_outside_the_owned_menu"
    assert receipt["performed"] != True  # noqa: E712 -- never claimed done


async def test_an_unsaved_region_drawn_before_the_press_is_no_confirmation(writes_on, page, fast_menu):
    receipt = await _run(page, answering("nothing", stale=True))
    assert await _witness(page) == {"trigger": 1, "item": 1, "other": 0}
    gate = receipt["curation_gate"]
    assert gate["observed"]["unsaved_regions"] == 1, "the stale region, counted before the press"
    assert receipt["verification"]["observed_state"] == fu.UNKNOWN
    assert receipt["performed"] == writes.UNKNOWN
    assert receipt["verification"]["why"].startswith(fu.UNVERIFIED + ":")


async def test_control_a_new_unsaved_region_beside_a_stale_one_is_unsaved(writes_on, page, fast_menu):
    receipt = await _run(page, answering("unsaved", stale=True))
    gate = receipt["curation_gate"]
    assert (gate["observed"]["unsaved_regions"], gate["after_the_item_press"]["unsaved_regions"]) == (1, 2)
    assert receipt["verification"]["observed_state"] == fu.UNSAVED
    assert receipt["performed"] is True


async def test_the_items_own_menu_flipping_to_save_is_unsaved(writes_on, page, fast_menu):
    receipt = await _run(page, answering("flip"))
    assert await _witness(page) == {"trigger": 1, "item": 1, "other": 0}
    assert receipt["verification"]["observed_state"] == fu.UNSAVED
    assert receipt["performed"] is True
    assert receipt["curation_gate"]["after_the_item_press"]["save_in_owned_menu"] == 1


# ---------------------------------------------------------------------------
# 4. The tables and the tool
# ---------------------------------------------------------------------------


def test_the_tables_name_the_act():
    assert ACTION in writes.PERFORMABLE
    assert ACTION in writes.STRICT_PRESS_ACTIONS
    assert ACTION not in writes._TOGGLE_ACTIONS
    assert "IN PLACE" in writes._VERIFIED_FROM[ACTION]
    assert writes.anchor_label_for(SPEC) == fu.UNSAVE
    assert SPEC.target_kind == "item_urn" and SPEC.url_pattern.match(URL)
    assert SPEC.state_from == "feed_item_save_menu"
    assert SPEC.from_state == fu.SHOWN and SPEC.to_state == fu.UNSAVED
    assert readonly.name_implies_write(SPEC.tool_name)
    assert callable(getattr(server, SPEC.tool_name, None))


def test_the_pair_is_each_others_inverse():
    """The save and the unsave name each other: one press each, the same
    permalink and trigger, each the word the other's menu flips to."""
    save = spec_for_action(fs.ACTION)
    assert save.url_template == SPEC.url_template and save.target_kind == SPEC.target_kind
    assert writes.anchor_label_for(save) == fs.SAVE == fu.SAVE
    assert writes.anchor_label_for(SPEC) == fs.UNSAVE == fu.UNSAVE
    assert "linkedin_save_post" in SPEC.reversible_by
    assert "linkedin_unsave_post" in save.reversible_by
