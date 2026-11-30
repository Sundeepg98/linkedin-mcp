"""Unsaving ONE feed item he names, from that item's own control menu on its permalink (census ``M C37``, the inverse of ``M C36``'s save).

THE BUILD'S READING HALF -- selectors, locator COUNT readers and pure
verdicts -- the split ``feed_save`` and ``feed_curation`` set: ``writes.py``
holds the spec and the arms that call in here; this module presses nothing,
navigates nowhere and returns no page text. Lane deletes33's Round T, T1
(the team lead's ROUND_T note, 2026-11-30).

## THE RULINGS IT IS BUILT UNDER

* ``SAVE-POST-UNDER-OWN-CURATION``: "M C37 rides M C36's first live fire
  (save, read the drawn Unsave, unsave), attended." This is that unsave, built
  so the round trip can be fired: a forward write's first live fire needs its
  inverse built first (the ROUND_T note's round-trip rule).
* ``HIS-OWN-CURATION-NOT-OUTWARD``: unsaving is curation of his own items, not
  an outward act -- built behind the grant and proven with its inverse in the
  same session, read back.
* ``PAGE-MAY-VETO-NEVER-SUPPLY``: the item is the one whose urn HE names, and
  the only address loaded is that item's own permalink, composed from the urn.
* ``PEOPLE-DATA-MITIGATIONS``: the item's author is never read; the trigger is
  aimed by LinkedIn's fixed prefix only.
* ``SAVE-RECEIPT-NEEDS-A-CHANGE``, applied to the inverse: the receipt reads a
  CHANGE against the reading the gate took just before the press, never a
  presence.

## WHAT IS MEASURED, AND WHERE

The permalink, the TRIGGER and the PORTAL the pressed trigger owns are
``feed_curation``'s, imported through ``feed_save``, never re-written:
measured on live session 11 (load 29) and session 12 (loads 17 and 39), and
pressed live on session 11. ``Save`` is the first of the open menu's seven
``role=menuitem`` items on every captured permalink menu -- every one of them
an UNSAVED item's.

## WHAT IS NOT MEASURED, AND WHICH WAY EACH GAP FAILS

* **A saved item's menu.** It is DERIVED to draw ``Unsave`` in ``Save``'s place
  (``feed_save.UNSAVE``); no capture holds it. So the act presses ``Unsave``
  ONLY when the menu the pressed trigger owns draws exactly one visible item
  whose WHOLE text is that word. Any other menu -- an unsaved item's, which
  draws ``Save``, or one that draws another word -- presses nothing beyond the
  trigger, and the receipt says so in counts. The word's first capture is this
  act's first fire, or session 20's read of an item already saved
  (READY-ROUND-T.md, the reads list).
* **What pressing ``Unsave`` draws.** No capture holds it. DERIVED: a
  confirmation in a live region whose words include ``unsaved``
  (:data:`UNSAVED_WORD`), or the item's own menu drawing ``Save`` where it drew
  ``Unsave``. The verification is IN PLACE and reads a CHANGE: the gate's
  reading, taken just before the ``Unsave`` press, is the baseline. Unsaved
  only when more visible live regions carry the word than the gate counted,
  or when the owned menu now draws ``Save`` where it drew ``Unsave``. The owned
  menu still open with its ``Unsave`` and nothing changed is ``not_landed``;
  anything else is ``unverified`` -- never "not unsaved".
"""
from __future__ import annotations

import re
from typing import Any, Optional

from linkedin_server import coerce, feed_curation, feed_save

ACTION = "unsave_post"
ACTIONS: tuple[str, ...] = (ACTION,)

#: The permalink: the urn HE names, composed into its own address --
#: ``feed_save``'s and ``feed_curation``'s, the same page.
URL_TEMPLATE = feed_save.URL_TEMPLATE

#: THE PRESSED WORD, DERIVED, NEVER CAPTURED: a saved item's menu entry in
#: ``Save``'s place. Pressed only when the owned menu draws it, whole, once.
UNSAVE = feed_save.UNSAVE

#: THE FLIP WORD, MEASURED: an unsaved item's menu entry, verbatim on every
#: captured permalink menu. A reading here, never an aim.
SAVE = feed_save.SAVE

#: DERIVED, NEVER CAPTURED: the word an unsave's confirmation is expected to
#: carry. A reading, never an aim. Narrow on purpose: a toast in other words
#: reads ``unverified``, never ``unsaved``.
UNSAVED_WORD = re.compile(r"\bunsaved\b", re.IGNORECASE)

#: THE CLOSED WORDS the verification's sentence opens with, ``feed_save``'s
#: four, for the inverse. ``unsaved``: a change this press made. ``not_landed``:
#: the press was made and the menu still draws its ``Unsave``, with nothing
#: changed. ``not_pressed``: the gate refused, so nothing past the trigger was
#: pressed. ``unverified``: anything else.
UNSAVED_BY_THE_PRESS = "unsaved"
NOT_LANDED = feed_save.NOT_LANDED
NOT_PRESSED = feed_save.NOT_PRESSED
UNVERIFIED = feed_save.UNVERIFIED
OUTCOMES: tuple[str, ...] = (UNSAVED_BY_THE_PRESS, NOT_LANDED, NOT_PRESSED, UNVERIFIED)

#: The states this module knows. ``SHOWN`` is the closed item the act starts
#: from -- the closed permalink draws no save state -- and ``UNSAVED`` the
#: state a change this press made reads as.
SHOWN = feed_save.SHOWN
UNSAVED = "item_unsaved"
UNKNOWN = feed_save.UNKNOWN

#: THE TRIGGER, the first press, pressed strictly: ``feed_curation``'s.
TRIGGER = feed_save.TRIGGER
TRIGGER_VISIBLE = feed_save.TRIGGER_VISIBLE
OPEN_TRIGGERS = feed_save.OPEN_TRIGGERS

#: The ``Unsave`` item IN THE MENU THE PRESSED TRIGGER OWNS: the click selector
#: for the second press, appended only by :func:`menu_item_gate`.
ITEM_IN_OWNED_MENU = feed_save.UNSAVE_IN_OWNED_MENU
ITEM_IN_OWNED_MENU_VISIBLE = feed_save.UNSAVE_IN_OWNED_MENU_VISIBLE
#: ``Save`` IN THE SAME OWNED MENU: the flip a press could draw, read and never
#: pressed. Whole word, so ``Save`` and ``Unsave`` never count as each other.
SAVE_IN_OWNED_MENU_VISIBLE = feed_save.ITEM_IN_OWNED_MENU_VISIBLE
#: The ``Unsave`` item anywhere on the page, visible: the denominator.
ITEMS_VISIBLE = f'role=menuitem[name="{UNSAVE}"s] >> visible=true'
#: The live regions a confirmation could be drawn in: ``feed_save``'s.
LIVE_REGIONS = feed_save.LIVE_REGIONS
DIALOGS = feed_curation.DIALOGS

#: The menu is POLLED briefly: a menu still opening reads as absent.
MENU_POLLS: int = 8
MENU_POLL_MS: int = 250

_KEYS = (
    "triggers", "triggers_visible", "triggers_expanded", "items_visible",
    "items_in_owned_menu", "save_in_owned_menu", "unsaved_regions", "dialogs",
)


async def _count(page: Any, selector: str) -> int:
    return coerce.as_count(await page.locator(selector).count())


async def read_item(page: Any) -> dict[str, Any]:
    """COUNTS ONLY, off the permalink already open. Never raises.

    ``error`` is an exception TYPE name, never its message.
    """
    out: dict[str, Any] = {key: 0 for key in _KEYS}
    out["error"] = None
    try:
        out["triggers"] = await _count(page, TRIGGER)
        out["triggers_visible"] = await _count(page, TRIGGER_VISIBLE)
        out["triggers_expanded"] = await _count(page, OPEN_TRIGGERS)
        out["items_visible"] = await _count(page, ITEMS_VISIBLE)
        out["items_in_owned_menu"] = await _count(page, ITEM_IN_OWNED_MENU_VISIBLE)
        out["save_in_owned_menu"] = await _count(page, SAVE_IN_OWNED_MENU_VISIBLE)
        out["unsaved_regions"] = coerce.as_count(
            await page.locator(LIVE_REGIONS).filter(has_text=UNSAVED_WORD).count()
        )
        out["dialogs"] = await _count(page, DIALOGS)
    except Exception as exc:  # noqa: BLE001 - the TYPE is the whole report
        out["error"] = type(exc).__name__
    return out


def _error_kind(value: Any) -> str:
    return feed_curation._error_kind(value)


def _facts(reading: dict[str, Any]) -> dict[str, Any]:
    reading = reading if isinstance(reading, dict) else {}
    facts = {key: coerce.as_count(reading.get(key)) for key in _KEYS}
    facts["author_read"] = False
    return facts


def item_verdict(
    reading: dict[str, Any], *, landed_elsewhere: bool = False
) -> tuple[dict[str, Any], str, str]:
    """The preview's and the click's reading of the CLOSED item. PURE.

    ``item_shown``: exactly one control-menu trigger in the page's main,
    visible, none of it expanded -- ``feed_curation``'s reading. Whether the
    item is saved is NOT readable closed: the gate after the trigger press
    decides that, by whether the owned menu draws ``Unsave``.
    """
    _their_facts, state, why = feed_curation.item_verdict(
        reading, landed_elsewhere=landed_elsewhere
    )
    return _facts(reading), state, why


async def read_state(page: Any, *, landed_elsewhere: bool = False) -> tuple[dict[str, Any], str, str]:
    return item_verdict(await read_item(page), landed_elsewhere=landed_elsewhere)


def menu_verdict(reading: dict[str, Any]) -> dict[str, Any]:
    """Whether the SECOND press -- ``Unsave`` -- may be queued. PURE.

    Exactly one trigger reads expanded, exactly one visible ``Unsave`` item is
    on the page, and it is inside the menu that trigger owns. Anything else --
    an unsaved item's menu, which draws ``Save`` -- queues NOTHING; the trigger
    press stays the only press.
    """
    facts = _facts(reading)
    error = (_error_kind(reading.get("error"))
             if isinstance(reading, dict) and reading.get("error") else None)

    def refuse(condition: str, why: str) -> dict[str, Any]:
        return {"proceed": False, "selector": "", "refused_condition": condition,
                "why": why + " NOTHING further was pressed: the menu's trigger is the "
                "only press this call made.", "observed": facts}

    if error:
        return refuse("unreadable", f"the menu could not be read after the press ({error}).")
    if facts["triggers_expanded"] != 1:
        return refuse("menu_not_open",
                      f"{facts['triggers_expanded']} control-menu trigger(s) read open "
                      "after the press, where exactly one is required.")
    if facts["items_visible"] != 1:
        unsaved = (f" The owned menu draws {facts['save_in_owned_menu']} visible "
                   f"{SAVE!r} item(s): an item that is not saved draws {SAVE!r}, "
                   f"never {UNSAVE!r}, so this is also how that state refuses."
                   if facts["save_in_owned_menu"] else "")
        return refuse("item_not_unique",
                      f"{facts['items_visible']} visible {UNSAVE!r} item(s) are on the page, "
                      f"where exactly one is required.{unsaved} The word is DERIVED, never "
                      "captured: a saved item's menu drawing another word is refused "
                      "here too.")
    if facts["items_in_owned_menu"] != 1:
        return refuse("item_outside_the_owned_menu",
                      f"the one visible {UNSAVE!r} item is not inside the menu the pressed "
                      "trigger owns by id, so it is not provably this item's.")
    return {"proceed": True, "selector": ITEM_IN_OWNED_MENU, "refused_condition": None,
            "why": (f"exactly one visible {UNSAVE!r} item is on the page and it is inside "
                    "the menu the pressed trigger owns, by the portal id its anchor "
                    "names. That word is DERIVED: this is its first reading."),
            "observed": facts}


async def menu_item_gate(page: Any) -> dict[str, Any]:
    """Read the menu after the trigger press, briefly polled, and decide."""
    reading = await read_item(page)
    polls = 1
    while (
        polls < MENU_POLLS
        and not reading.get("error")
        and coerce.as_count(reading.get("items_in_owned_menu")) == 0
        and coerce.as_count(reading.get("save_in_owned_menu")) == 0
        and coerce.as_count(reading.get("items_visible")) <= 1
    ):
        await page.wait_for_timeout(MENU_POLL_MS)
        reading = await read_item(page)
        polls += 1
    verdict = menu_verdict(reading)
    verdict["polls"] = polls
    return verdict


def after_press_note(
    reading: dict[str, Any], *, before: Optional[dict[str, Any]] = None
) -> dict[str, Any]:
    """What the ``Unsave`` press left, as the receipt prints it, beside the
    count the gate took just before the press (``before``), so a region that
    was already there is never read as one the press drew."""
    facts = _facts(reading)
    prior = (f"{_facts(before)['unsaved_regions']} just before the press"
             if isinstance(before, dict) else "none counted before the press")
    error = (_error_kind(reading.get("error"))
             if isinstance(reading, dict) and reading.get("error") else None)
    if error:
        sentence = (f"the page could not be read after the {UNSAVE!r} press ({error}), so "
                    "what it drew is not known.")
    elif facts["dialogs"]:
        sentence = (f"A FURTHER STEP OPENED AND WAS NOT TAKEN: {facts['dialogs']} visible "
                    f"dialog(s) after {UNSAVE!r} was pressed, and nothing in them was "
                    "pressed.")
    else:
        sentence = (f"no dialog was visible after {UNSAVE!r} was pressed; "
                    f"{facts['unsaved_regions']} visible live region(s) carried the DERIVED "
                    f"word 'unsaved' ({prior}), {facts['save_in_owned_menu']} visible "
                    f"{SAVE!r} item(s) are in the owned menu, and the trigger is drawn "
                    f"{facts['triggers']} time(s).")
    return {**facts, "error": error, "what_this_means": sentence}


def verification_verdict(
    reading: dict[str, Any],
    *,
    before: Optional[dict[str, Any]] = None,
    pressed: bool = True,
) -> tuple[dict[str, Any], str, str]:
    """IN PLACE, on the page the press was made on, read as a CHANGE. PURE.

    ``before`` is the reading the gate took just before the ``Unsave`` press;
    ``pressed`` says whether the gate let that press through at all. Every
    sentence opens with one of :data:`OUTCOMES`.

    * ``item_unsaved`` ONLY on a change this press can explain: more visible
      live regions carry the DERIVED word than ``before`` counted, or the
      item's own menu draws ``Save`` where, before the press, it drew
      ``Unsave``.
    * ``item_shown``, ``not_pressed``: the gate refused, so nothing was pressed
      past the trigger and this call unsaved nothing.
    * ``item_shown``, ``not_landed``: the owned menu is still open with its
      ``Unsave`` visible and nothing changed.
    * ``unknown``, ``unverified``: everything else, never "not unsaved". That
      includes a reading with no ``before``, and a new region while the menu
      still draws ``Unsave`` unpressed.
    """
    facts = _facts(reading)
    if not pressed:
        return (facts, SHOWN,
                f"{NOT_PRESSED}: the gate refused the {UNSAVE!r} item, so nothing past the "
                "item's menu trigger was pressed and this call unsaved nothing. It says "
                "nothing about whether the item is saved.")
    if isinstance(reading, dict) and reading.get("error"):
        return (facts, UNKNOWN,
                f"{UNVERIFIED}: the page could not be read after the press "
                f"({_error_kind(reading.get('error'))}).")
    still_open = facts["items_in_owned_menu"] == 1 and facts["triggers_expanded"] == 1
    if not isinstance(before, dict):
        if still_open:
            return (facts, SHOWN,
                    f"{NOT_LANDED}: the item's menu is still open with its {UNSAVE!r} item "
                    "visible, so the press did not land and this call unsaved nothing. No "
                    "reading was taken just before the press.")
        return (facts, UNKNOWN,
                f"{UNVERIFIED}: no reading was taken just before the press, so nothing "
                "on the page can be shown to be a change this press made. Open your "
                "Saved items and look; do not retry.")
    prior = _facts(before)
    new_regions = facts["unsaved_regions"] - prior["unsaved_regions"]
    flipped = (
        prior["items_in_owned_menu"] == 1 and prior["save_in_owned_menu"] == 0
        and facts["save_in_owned_menu"] == 1 and facts["items_in_owned_menu"] == 0
    )
    counts = (f"{prior['unsaved_regions']} visible live region(s) carried the word 'unsaved' "
              f"just before the press and {facts['unsaved_regions']} after it")
    if still_open and new_regions <= 0:
        return (facts, SHOWN,
                f"{NOT_LANDED}: the item's menu is still open with its {UNSAVE!r} item "
                f"visible and nothing changed ({counts}), so the press did not land and "
                "this call unsaved nothing.")
    if still_open:
        return (facts, UNKNOWN,
                f"{UNVERIFIED}: {counts}, but the item's menu still draws its {UNSAVE!r} "
                "unpressed. The two readings disagree, so neither is taken. Open your "
                "Saved items and look; do not retry.")
    if new_regions > 0:
        return (facts, UNSAVED,
                f"{UNSAVED_BY_THE_PRESS}: {counts}. The word is DERIVED, never captured: "
                "this is its first reading.")
    if flipped:
        return (facts, UNSAVED,
                f"{UNSAVED_BY_THE_PRESS}: the item's own menu draws {SAVE!r} where, just "
                f"before the press, it drew {UNSAVE!r}. {SAVE!r} is MEASURED in an unsaved "
                f"item's menu; {UNSAVE!r} is DERIVED: this is its first reading.")
    return (facts, UNKNOWN,
            f"{UNVERIFIED}: no live region carrying 'unsaved' was added ({counts}) and the "
            f"item's menu draws no {SAVE!r} in its {UNSAVE!r}'s place. The press may have "
            "landed with LinkedIn drawing something this server has never seen, or not "
            "at all. Open your Saved items and look; do not retry.")
