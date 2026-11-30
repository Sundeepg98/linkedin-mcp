"""Marking ONE feed item he names "Not interested" AND UNDOING IT in the same act, on that item's own permalink (``N 154``'s round trip: the inverse ``linkedin_mark_not_interested`` needs before its first live fire).

THE BUILD'S READING HALF -- selectors, locator COUNT readers and pure
verdicts -- the split ``feed_curation`` set: ``writes.py`` holds the spec and
the arms that call in here; this module presses nothing, navigates nowhere and
returns no page text. Lane deletes33's Round T, T2 (the team lead's ROUND_T
note, 2026-11-30).

## WHY ONE COMPOSITE ACT, AND NOT A SEPARATE UNDO

LinkedIn offers the undo ONLY on the hidden card, right after the hide (the
ROUND_T note). A separate undo tool would load the permalink again, and a
fresh load draws no undo -- so an undo can only be the hide page's NEXT STEP.
It is built as exactly that: ONE act under ONE single-use grant, on the
permalink of the urn he names, three presses through the one click site, each
appended only by its own gate --

1. the item's control-menu trigger (``feed_curation.TRIGGER``, strictly);
2. ``Not interested``, only in the menu that trigger owns
   (``feed_curation.menu_item_gate``, unchanged);
3. ``Undo``, only when the hide drew exactly ONE NEW visible undo in the
   page's main, where the gate before the hide counted none
   (:func:`undo_gate`).

The shipped ``linkedin_mark_not_interested`` is NOT changed: it still hides
and leaves the undo to him, by hand.

## THE ACCEPTED RESIDUAL

If the undo is not found after the hide, THE HIDE STANDS: one post hidden from
his own feed, which is private and minor. The ROUND_T note ACCEPTS that
residual for the act's first live fire, and requires the tool to report it as
such, never as success. So every reading in which the hide landed or may have
landed and was not undone opens with a closed word that is not a success --
``hide_stands`` or ``unverified`` -- and carries :data:`RESIDUAL_ACCEPTED`;
``performed`` is true ONLY on ``item_restored``.

## WHAT IS MEASURED, AND WHAT IS DERIVED

* MEASURED, ``feed_curation``'s and unchanged: the permalink, the trigger by
  LinkedIn's fixed prefix, the portal the pressed trigger owns by id, and
  ``Not interested`` in it (live session 11, load 29; session 12, loads 17
  and 39).
* DERIVED, never captured: the undo LinkedIn draws in the hidden item's place,
  its word ``feed_curation.UNDO_WORDS`` (``Undo``), in the page's main. It is
  PRESSED here -- the first press this server makes on a derived undo -- and
  only on the gate's exact condition; any other page presses nothing more.
* DERIVED, never captured: what pressing it draws. Restored only when the new
  undo is gone from the page's main AND the item's one control-menu trigger,
  gone after the hide, is drawn again, visible and closed. A trigger the hide
  never removed is a state, not a change: that shape reads unverified, even on
  a real restore (review33c's T2-1). Anything else is not success.
"""
from __future__ import annotations

from typing import Any, Optional

from linkedin_server import coerce, feed_curation

ACTION = "mark_not_interested_and_undo"
ACTIONS: tuple[str, ...] = (ACTION,)

#: The permalink: the urn HE names, composed into its own address --
#: ``feed_curation``'s, the same page.
URL_TEMPLATE = feed_curation.URL_TEMPLATE

#: THE FIRST TWO PRESSES, ``feed_curation``'s, never re-written.
TRIGGER = feed_curation.TRIGGER
NOT_INTERESTED = feed_curation.NOT_INTERESTED

#: THE THIRD PRESS'S WORD, DERIVED, NEVER CAPTURED: ``feed_curation``'s one undo
#: word. Pressed only when the hide drew it new, once, in the page's main.
UNDO = feed_curation.UNDO_WORDS[0]
#: THE THIRD PRESS'S CLICK SELECTOR, pressed strictly: the one visible control
#: in the page's main whose WHOLE text is the undo word. Main only: on the
#: permalink that is where the one item is drawn, and where its undo is
#: DERIVED to be drawn -- never a toast or another region of the page.
UNDO_IN_MAIN = feed_curation._undo_in_main_selector(UNDO)

#: The states this module knows. ``SHOWN`` and ``HIDDEN`` are
#: ``feed_curation``'s; ``RESTORED`` is the composite's success -- the item
#: hidden by this act and shown again by its undo.
SHOWN = feed_curation.SHOWN
HIDDEN = feed_curation.HIDDEN
RESTORED = "item_restored"
UNKNOWN = feed_curation.UNKNOWN

#: THE CLOSED WORDS the verification's sentence opens with. ``restored``: the
#: round trip, read as two changes this act made. ``hide_stands``: the hide is
#: read landed and its undo was not pressed or did not land -- the ACCEPTED
#: residual. ``not_landed``: the hide's press was made and the menu still draws
#: its item, nothing changed, nothing hidden. ``not_pressed``: the first gate
#: refused, so nothing past the trigger was pressed. ``unverified``: anything
#: else -- and where the hide was pressed, the residual may stand.
RESTORED_BY_THE_UNDO = "restored"
HIDE_STANDS = "hide_stands"
NOT_LANDED = feed_curation.NOT_LANDED
NOT_PRESSED = feed_curation.NOT_PRESSED
UNVERIFIED = feed_curation.UNVERIFIED
OUTCOMES: tuple[str, ...] = (RESTORED_BY_THE_UNDO, HIDE_STANDS, NOT_LANDED, NOT_PRESSED, UNVERIFIED)

#: THE RESIDUAL, in the words every not-undone reading carries.
RESIDUAL_ACCEPTED = (
    "RESIDUAL ACCEPTED (the team lead's Round T note): the hide stands -- one "
    "post hidden from your own feed, which is private and minor. This is not "
    "success."
)

#: The undo is POLLED briefly after the hide: an undo still drawing reads as
#: absent.
UNDO_POLLS: int = 8
UNDO_POLL_MS: int = 250


def _facts(reading: dict[str, Any]) -> dict[str, Any]:
    return feed_curation._facts(reading)


def _error(reading: Any) -> Optional[str]:
    if isinstance(reading, dict) and reading.get("error"):
        return feed_curation._error_kind(reading.get("error"))
    return None


def undo_verdict(reading: dict[str, Any], *, before: Optional[dict[str, Any]]) -> dict[str, Any]:
    """Whether the THIRD press -- ``Undo`` -- may be queued. PURE.

    ``reading`` is taken after the ``Not interested`` press; ``before`` is the
    reading the first gate took just before it. Proceeds ONLY when the gate
    before the hide counted NO undo in the page's main and the page now draws
    EXACTLY ONE visible undo there, with the item's menu no longer drawing its
    ``Not interested``. So the one undo pressed is the one this hide drew, and
    the strict press can match nothing else. Every refusal says the residual.
    """
    facts = _facts(reading)

    def refuse(condition: str, why: str) -> dict[str, Any]:
        return {"proceed": False, "selector": "", "refused_condition": condition,
                "why": why + " NOTHING further was pressed: the undo is not pressed. "
                + RESIDUAL_ACCEPTED + " If the hide did not land, nothing was hidden.",
                "observed": facts}

    error = _error(reading)
    if error:
        return refuse("unreadable", f"the page could not be read after the hide ({error}).")
    if not isinstance(before, dict):
        return refuse("no_baseline",
                      "no reading was taken just before the hide, so no undo on the page "
                      "can be shown to be the one it drew.")
    prior = _facts(before)
    if prior["undo_in_main"] != 0:
        return refuse("undo_before_the_hide",
                      f"{prior['undo_in_main']} undo control(s) were already in the page's main "
                      "before the hide, so the strict press could not tell this hide's from "
                      "them.")
    if facts["items_in_owned_menu"] or facts["triggers_expanded"]:
        return refuse("menu_still_open",
                      f"the item's menu still reads open ({facts['triggers_expanded']} trigger(s) "
                      f"expanded, {facts['items_in_owned_menu']} {NOT_INTERESTED!r} item(s) in "
                      "the owned menu), so the hide is not read as landed.")
    if facts["undo_in_main"] == 0:
        return refuse("undo_not_found",
                      "no visible control whose whole word is 'Undo' is in the page's main "
                      "after the hide. The word is DERIVED, never captured: LinkedIn may draw "
                      "its undo in other words, elsewhere, or not at all.")
    if facts["undo_in_main"] != 1:
        return refuse("undo_not_unique",
                      f"{facts['undo_in_main']} visible undo controls are in the page's main "
                      "after the hide, where exactly one is required.")
    return {"proceed": True, "selector": UNDO_IN_MAIN, "refused_condition": None,
            "why": ("the gate before the hide counted no undo in the page's main, and after "
                    "it exactly one visible control whose whole word is 'Undo' is there, with "
                    "the item's menu closed: the undo this hide drew. That word is DERIVED: "
                    "this is its first reading."),
            "observed": facts}


async def undo_gate(page: Any, *, before: Optional[dict[str, Any]]) -> dict[str, Any]:
    """Read the page after the hide, briefly polled, and decide on the undo."""
    reading = await feed_curation.read_item(page)
    polls = 1
    while (
        polls < UNDO_POLLS
        and not reading.get("error")
        and coerce.as_count(reading.get("undo_in_main")) == 0
    ):
        await page.wait_for_timeout(UNDO_POLL_MS)
        reading = await feed_curation.read_item(page)
        polls += 1
    verdict = undo_verdict(reading, before=before)
    verdict["polls"] = polls
    return verdict


def after_undo_note(
    reading: dict[str, Any], *, before: Optional[dict[str, Any]] = None
) -> dict[str, Any]:
    """What the ``Undo`` press left, as the receipt prints it, beside the counts
    the undo gate took just before it (``before``). Counts only."""
    facts = _facts(reading)
    prior = (f"{_facts(before)['undo_in_main']} just before the undo press"
             if isinstance(before, dict) else "none counted before the undo press")
    error = _error(reading)
    if error:
        sentence = (f"the page could not be read after the {UNDO!r} press ({error}), so what "
                    "it drew is not known.")
    elif facts["dialogs"]:
        sentence = (f"A FURTHER STEP OPENED AND WAS NOT TAKEN: {facts['dialogs']} visible "
                    f"dialog(s) after {UNDO!r} was pressed, and nothing in them was pressed.")
    else:
        sentence = (f"no dialog was visible after {UNDO!r} was pressed; {facts['undo_in_main']} "
                    f"undo control(s) are in the page's main ({prior}), and the item's trigger "
                    f"is drawn {facts['triggers_visible']} time(s) visible, "
                    f"{facts['triggers_expanded']} of them open.")
    return {**facts, "error": error, "what_this_means": sentence}


def verification_verdict(
    reading: dict[str, Any],
    *,
    hide_before: Optional[dict[str, Any]] = None,
    undo_before: Optional[dict[str, Any]] = None,
    hide_pressed: bool = True,
    undo_pressed: bool = False,
) -> tuple[dict[str, Any], str, str]:
    """IN PLACE, on the page the presses were made on, read as CHANGES. PURE.

    ``hide_before`` is the first gate's reading, just before ``Not
    interested``; ``undo_before`` the undo gate's, just before ``Undo``;
    ``hide_pressed`` and ``undo_pressed`` say whether each gate let its press
    through. Every sentence opens with one of :data:`OUTCOMES`.

    * ``item_restored``, ``restored`` ONLY when both presses were let through,
      the undo gate read the undo this hide drew (so the hide is read landed),
      and now the undo is gone from the page's main and the item's one
      trigger -- NOT drawn when the undo gate read the hide -- is drawn again,
      visible and closed. A trigger the hide never removed proves nothing, so
      that shape reads ``unverified`` even on a real restore.
    * ``item_shown``, ``not_pressed``: the first gate refused; nothing past the
      trigger was pressed, nothing hidden.
    * ``item_shown``, ``not_landed``: the hide's press was made and the menu
      still draws its item with nothing changed -- nothing hidden.
    * ``item_hidden``, ``hide_stands``: the hide is read landed -- a new undo
      beside the item -- and its undo was refused or did not land. The
      residual, ACCEPTED, never success.
    * ``unknown``, ``unverified``: everything else, never "not done", and
      where the hide was pressed it says the residual may stand.
    """
    facts = _facts(reading)
    if not hide_pressed:
        return (facts, SHOWN,
                f"{NOT_PRESSED}: the gate refused the {NOT_INTERESTED!r} item, so nothing past "
                "the item's menu trigger was pressed: nothing was hidden and nothing undone.")
    error = _error(reading)
    if error:
        return (facts, UNKNOWN,
                f"{UNVERIFIED}: the page could not be read after the presses ({error}). "
                "The hide may stand. " + RESIDUAL_ACCEPTED + " Open your feed and look; do "
                "not retry.")
    if not undo_pressed:
        # THE UNDO WAS NEVER PRESSED: the hide's own reading decides what stands.
        _their, state, why = feed_curation.verification_verdict(
            reading, before=hide_before, pressed=True
        )
        if state == feed_curation.HIDDEN:
            return (facts, HIDDEN,
                    f"{HIDE_STANDS}: the hide landed -- {why.split(': ', 1)[-1]} -- and its "
                    "undo was not pressed (the undo gate's reason is in the receipt). "
                    + RESIDUAL_ACCEPTED)
        if state == feed_curation.SHOWN:
            return (facts, SHOWN,
                    f"{NOT_LANDED}: the hide's press did not land -- "
                    f"{why.split(': ', 1)[-1]} -- so nothing was hidden and there was "
                    "nothing to undo.")
        return (facts, UNKNOWN,
                f"{UNVERIFIED}: the hide was pressed and its undo was not, and whether the "
                f"hide landed is not read -- {why.split(': ', 1)[-1]} "
                + RESIDUAL_ACCEPTED + " (if it landed).")
    # BOTH PRESSES WERE MADE. The undo gate let the undo through only on the one
    # new undo this hide drew, so the hide is read landed by its own rule; the
    # restore is read against the undo gate's counts.
    if not isinstance(undo_before, dict) or not isinstance(hide_before, dict):
        return (facts, UNKNOWN,
                f"{UNVERIFIED}: a reading before a press is missing, so no change can be "
                "shown. The hide may stand. " + RESIDUAL_ACCEPTED + " Open your feed and "
                "look; do not retry.")
    prior = _facts(undo_before)
    base = _facts(hide_before)
    undo_gone = facts["undo_in_main"] <= base["undo_in_main"] < prior["undo_in_main"]
    undo_still = facts["undo_in_main"] >= prior["undo_in_main"] > base["undo_in_main"]
    # THE ITEM BACK IS A CHANGE, NOT A STATE (review33c's T2-1, the team lead's
    # fix note): its trigger must have been GONE when the undo gate read the
    # hide, and be drawn again now. A trigger the hide never removed is drawn
    # either way, so in that shape even a real restore reads unverified --
    # never success -- the accepted cost.
    item_back = (prior["triggers_visible"] == 0
                 and facts["triggers"] == 1 and facts["triggers_visible"] == 1
                 and facts["triggers_expanded"] == 0)
    counts = (f"{base['undo_in_main']} undo control(s) in the page's main before the hide, "
              f"{prior['undo_in_main']} after it, {facts['undo_in_main']} after the undo; the "
              f"item's trigger drawn {facts['triggers_visible']} time(s) visible after the undo")
    if undo_gone and item_back:
        return (facts, RESTORED,
                f"{RESTORED_BY_THE_UNDO}: {counts}. The hide drew one new undo beside the item "
                "and the undo removed it, and the item's own control menu is drawn again, "
                "closed. Both words are DERIVED: this is their first reading.")
    if undo_still and not item_back:
        return (facts, HIDDEN,
                f"{HIDE_STANDS}: the undo was pressed and did not land -- {counts}. "
                + RESIDUAL_ACCEPTED)
    return (facts, UNKNOWN,
            f"{UNVERIFIED}: {counts}. The readings do not show the item restored, nor the "
            "undo plainly unlanded. The hide may stand. " + RESIDUAL_ACCEPTED + " Open your "
            "feed and look; do not retry.")


def residual_for(state: str, *, hide_pressed: bool) -> Optional[str]:
    """The residual line the receipt carries, or ``None`` when none can stand:
    nothing pressed past the trigger, a hide that did not land, or a restore."""
    if not hide_pressed or state in (SHOWN, RESTORED):
        return None
    return RESIDUAL_ACCEPTED
