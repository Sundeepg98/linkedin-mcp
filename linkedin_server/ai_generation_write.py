"""THE WRITE HALF of LinkedIn's AI generations on his own account: the gates, the GO and its cap, the preview's readings, and the fire.

## WHAT DECIDED IT

``AI-GENERATION-BUILT-AS-A-WRITE`` (R2, the orchestrator, 2026-11-28): each
generation is a write in the standing shape -- a WriteSpec, the gate, a
preview, and a single-use target-bound grant, default-deny -- its address
composed from tool arguments and a closed table of LinkedIn's own query
strings (``ai_generation``), never a page-minted id; its first fire is its
capture; generated text returns at runtime only, as untrusted text. No read
admission of either overlay.

``AI-GENERATION-FIRST-FIRE-IS-MEASURED`` (the orchestrator, 2026-11-29, under
R2): performable behind the grant from its first build -- the flag off by
default, a single-use grant bound to the feature and its target, a fire only
inside a live session whose GO names both -- and the first fire returns what
it MEASURED (``ai_generation_change``). Quota is read, never assumed; every
fire is a ledger line counted as one load; the GO caps fires at one per
feature and two per session until two captures show the quota model.

And, for lane build31: the class is NON-OUTWARD (a generation on his own
account, toward no person; ``outward_classes.OUTWARD_CLASS_NAMES`` stays the
ruled three), and the act is the composed address opened THROUGH THE WRITE
DOOR with no press.

## THE GATES, IN THE ORDER A CALL MEETS THEM

1. ``writes.WRITES_FLAG`` -- every write's.
2. :data:`FEATURE_FLAG`, ``LINKEDIN_ENABLE_AI_GENERATION`` -- this family's own,
   off unless set: a process with writes on still fires no generation.
3. THE GO, :data:`GO_VARIABLE` -- ``LINKEDIN_AI_GENERATION_GO``, the live
   session's GO as the runner sets it: a comma-separated list of
   ``<feature>:<target>`` entries, the target a posting's job id or ``self``
   for his own profile. A GO that names this feature and this target lets the
   call go on; anything else -- unset, malformed, naming another target, more
   entries than the cap -- refuses the WHOLE GO. It is read at call time.
   And the GO NAMES ITS SITTING, in one ``sitting:<id>`` entry -- the SESSION
   the cap counts in, the GO record's own (lane build31b; review31's G1 bound
   it to the GO, where a variable beside the GO let one GO take a fresh cap
   under a new value). No sitting, two, or one off its closed shape, and the
   whole GO is refused. A grant carries the sitting it was minted under, and
   the fire refuses it under any other.
4. THE CAP, :data:`CAP_PER_FEATURE` and :data:`CAP_PER_SESSION` -- one fire per
   feature and two per sitting, counted on the sitting's PERSISTENT ledger
   (``ai_generation_ledger``), read at every check, so a restarted process
   finds the places already spent (review31's F2); a spent cap refuses before
   anything loads.
5. The preview's live read, the single-use grant (``writes.mint`` and
   ``writes.consume``), and the write door (``writes.assert_write_url`` and
   ``writes.assert_generation_url``) -- the standing shape.

Gates 2 to 4 are asked before any browser session opens (``server._write_tool``
through ``writes.generation_gate``), again by ``writes.mint`` before a grant
exists, and again by :func:`fire` before the act. Gates 1 to 3 -- NOT the cap,
which the fire's own reserve has already spent by then -- are asked once more
by the generation door itself (``writes.assert_generation_url``, through
:func:`go_refusal`; lane build31b, review31's F1), so a grant built by hand
opens nothing while the family is off or no GO names it.

## THE FIRE, IN ORDER

1. THE QUOTA READ BEFORE THE ACT: the reading the preview took, on the grant's
   own observation -- the section of the page that draws the feature's
   control. A matched limit-reached phrase there refuses the act
   (``QUOTA_STATE_SHOWN``). It is the only reading that CAN come before the
   act: the act is a load, and nothing else can be read without a second one.
2. ONE LEDGER LINE, reserved in the sitting's persistent ledger before the
   load -- the cap asked again under the ledger's lock -- and its outcome
   written after it, so a fire that fails half-way still spends its place.
3. THE ACT: one load of the composed address through the generation door
   (``browser.LinkedInBrowser.goto(generation_of=<the grant>)``), with a short
   settle (:data:`FIRST_READ_SETTLE_MS`) so the first reading is taken before a
   generation has had long to draw. Nothing is pressed and nothing is typed.
4. THE MEASUREMENT: the landing held to the composed address
   (``writes._assert_landed_on_target``), the overlay's first reading and its
   quota words, the bounded wait (``ai_generation_change.await_stable``), and
   ``ai_generation_change.measure``. NOTHING RAISES AFTER THE LOAD: every
   outcome is a field, because a raise would hide that the load was made.

## WHAT LEAVES, AND WHAT IS KEPT

The receipt carries the measurement's closed fields, the text-free skeleton
(the capture the live lane's close-out commits after the identity sweep), and
the generated text in a :class:`people_data.GeneratedText` record -- bounded at
4000 characters, sanitised, marked as untrusted. The text is in no grant, no
log, no file and no ledger line; the ledger line holds the feature, a digest
of the target, the time, the load and a closed outcome word. THIS MODULE
WRITES NO FILE: the ledger lines persist through ``ai_generation_ledger``, the
family's one file per sitting, which holds those lines and nothing else.
"""
from __future__ import annotations

import asyncio
import hashlib
import os
import re
import time
from datetime import datetime, timezone
from typing import Any, Optional
from urllib.parse import parse_qs, urljoin, urlsplit

from linkedin_server import ai_generation, ai_generation_ledger, coerce, people_data
from linkedin_server import ai_generation_change as change
from linkedin_server.errors import WriteAttemptError

# ---------------------------------------------------------------------------
# 1. The closed tables
# ---------------------------------------------------------------------------

#: The feature flag, off unless set: this family's own, beside the writes flag.
FEATURE_FLAG = "LINKEDIN_ENABLE_AI_GENERATION"

#: The GO, as the live session's runner sets it: ``<feature>:<target>`` entries.
GO_VARIABLE = "LINKEDIN_AI_GENERATION_GO"

#: His profile's feature, and the target that names his own profile.
ENHANCE_FEATURE = "enhance_profile"
SELF_TARGET = "self"

#: THE ACTIONS, one per feature, named on a verb the conservation law admits
#: (``tests/test_writes_conservation.py``: a write tool's name may carry only a
#: verb the original forbidden list named). Lane build30's design called them
#: ``generate_*``; "generate" is no such verb, so each is named the way the
#: package names a state brought about on his own account
#: (``set_resume_deleted``, ``set_conversation_archived``).
ACTION_FEATURES: dict[str, str] = {
    "set_match_details_generated": "match_details",
    "set_cover_letter_generated": "cover_letter",
    "set_stand_out_generated": "stand_out",
    "set_profile_enhancement_generated": ENHANCE_FEATURE,
}
ACTIONS: frozenset[str] = frozenset(ACTION_FEATURES)
FEATURE_ACTIONS: dict[str, str] = {feature: action for action, feature in ACTION_FEATURES.items()}
POSTING_ACTIONS: frozenset[str] = frozenset(
    action for action, feature in ACTION_FEATURES.items() if feature in ai_generation.POSTING_FEATURES
)
PROFILE_ACTIONS: frozenset[str] = frozenset({FEATURE_ACTIONS[ENHANCE_FEATURE]})

#: The label each feature's control wears on his own surface: the posting's
#: guide-overlay anchors carry it as their ``query``; his profile draws
#: "Enhance profile" as a button (tests/fixtures/live14/in_me_profile.html).
ENHANCE_LABEL = "Enhance profile"
FEATURE_LABELS: dict[str, str] = {
    **{feature: spec["query"] for feature, spec in ai_generation.POSTING_FEATURES.items()},
    ENHANCE_FEATURE: ENHANCE_LABEL,
}

#: The census rows each feature serves.
FEATURE_ROWS: dict[str, tuple[str, ...]] = {
    **{feature: tuple(spec["rows"]) for feature, spec in ai_generation.POSTING_FEATURES.items()},
    ENHANCE_FEATURE: tuple(ai_generation.compose_profile_enhance()["rows"]),
}

#: The surfaces a preview reads, as ``WriteSpec.state_from``.
POSTING_STATE_FROM = "posting_generation_control"
PROFILE_STATE_FROM = "profile_enhance_control"

#: The states a preview's reading settles, in closed words.
FEATURE_DRAWN = "feature_control_drawn"
FEATURE_NOT_DRAWN = "feature_control_not_drawn"
LIMIT_SHOWN = "limit_reached_phrase_shown"
UNKNOWN = "unknown"
#: What the act leaves, as ``WriteSpec.to_state``: a measurement, not a claim.
GENERATION_MEASURED = "generation_measured"

#: THE GO'S CAP, until two captures show the quota model.
CAP_PER_FEATURE = 1
CAP_PER_SESSION = 2

#: The navigator's settle on the act's one load, in milliseconds. SHORT ON
#: PURPOSE: the first reading is the "before" of the change, and the standard
#: settle (``config.SETTLE_MS``, up to twice 3.5 s) is long enough for a
#: generation to have drawn most of itself. Not zero: Playwright reads a zero
#: timeout as no timeout. A liveness bound and a choice, not a measurement --
#: the first fire's ``first_reading`` counts say whether the overlay had drawn
#: anything by then.
FIRST_READ_SETTLE_MS = 1000

#: The most text segments a preview carries out of a feature's section, for
#: the quota words only.
CARD_SEGMENT_BUDGET = 400

#: The bounded wait's clock and sleep, read at call time so a check runs on a
#: fake clock (``LANE-STANDING-RULES``: no real-time waits in checks).
WAIT: dict[str, Any] = {"sleep": asyncio.sleep, "clock": time.monotonic}


def feature_enabled() -> bool:
    """Is this family's own flag set? Read at call time."""
    return os.environ.get(FEATURE_FLAG, "").strip().lower() in {"1", "true", "yes", "on"}


def canonical_target(action: str, target: Any) -> Optional[str]:
    """The target as a GO entry spells it, or ``None`` if it is not the
    action's shape: a job id of ASCII digits for a posting feature, ``self``
    for his profile's."""
    if action in PROFILE_ACTIONS:
        return SELF_TARGET if target in (None, "", SELF_TARGET) else None
    text = str(target).strip() if isinstance(target, (str, int)) and not isinstance(target, bool) else ""
    if text.isascii() and text.isdigit() and 0 < len(text) <= 20:
        return text
    return None


# ---------------------------------------------------------------------------
# 2. The GO and the cap
# ---------------------------------------------------------------------------


def parse_go(raw: Any) -> tuple[Optional[frozenset[tuple[str, str]]], str]:
    """The GO's entries, or ``None`` and why the WHOLE GO is refused.

    A refusal never quotes the GO: it names what is wrong with it.
    """
    text = "" if raw is None else str(raw).strip()
    if not text:
        return None, (
            f"no GO is set: {GO_VARIABLE} is empty in this process. A generation "
            "fires only inside a live session whose GO names its feature and its "
            "target, and the session's runner sets it."
        )
    entries: list[tuple[str, str]] = []
    for part in text.split(","):
        feature, separator, target = part.strip().partition(":")
        feature, target = feature.strip(), target.strip()
        if separator and feature == SITTING_KEY:
            continue  # the GO's sitting: read, and held to its shape, by go_sitting
        if not separator or feature not in FEATURE_LABELS:
            return None, "the GO names a feature that is not one of the four, so none of it is used."
        valid = (
            target == SELF_TARGET
            if feature == ENHANCE_FEATURE
            else canonical_target(FEATURE_ACTIONS[feature], target) == target
        )
        if not valid:
            return None, (
                "the GO names a target that is not its feature's shape (a job id "
                "for a posting feature, self for his profile's), so none of it is used."
            )
        entries.append((feature, target))
    if len(entries) > CAP_PER_SESSION:
        return None, (
            f"the GO names more fires than the cap allows ({CAP_PER_SESSION} per "
            "session), so none of it is used."
        )
    features = [feature for feature, _target in entries]
    if any(features.count(feature) > CAP_PER_FEATURE for feature in features):
        return None, (
            f"the GO names one feature more than the cap allows ({CAP_PER_FEATURE} "
            "per feature), so none of it is used."
        )
    return frozenset(entries), ""


#: THE SITTING (lane build31b, 2026-11-29): the SESSION the cap counts in
#: (review31's F2), and THE GO'S OWN ENTRY, ``sitting:<id>`` -- for example
#: ``sitting:s15,match_details:<job id>`` (review31's G1). Its fires are lines
#: in its own persistent ledger (``ai_generation_ledger``), so the cap outlives
#: a process restart; and because the GO names it, one GO cannot take a fresh
#: cap under another sitting. Until G1 it was a variable beside the GO.
SITTING_KEY = "sitting"

#: A sitting's closed shape: lowercase ASCII letters, digits and inner hyphens,
#: 1 to 40 characters. Also what keeps its ledger's file name a plain name.
_SITTING_SHAPE = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,38}[a-z0-9])?")


def parse_sitting(raw: Any) -> tuple[Optional[str], str]:
    """A sitting VALUE held to its closed shape, or ``None`` and why the WHOLE
    GO is refused. A refusal never quotes the value."""
    text = "" if raw is None else str(raw)
    if not text.strip():
        return None, "the GO's sitting is empty, so none of the GO is used."
    if not _SITTING_SHAPE.fullmatch(text):
        return None, (
            "the GO's sitting is not its shape (lowercase letters, digits and inner hyphens, "
            "at most 40), so none of the GO is used."
        )
    return text, ""


def go_sitting(raw: Any) -> tuple[Optional[str], str]:
    """The sitting the GO names in its one ``sitting:<id>`` entry, or ``None``
    and why the WHOLE GO is refused: no such entry, two, or one off its shape.
    A refusal never quotes the GO."""
    text = "" if raw is None else str(raw).strip()
    named = []
    for part in text.split(","):
        key, separator, value = part.strip().partition(":")
        if separator and key.strip() == SITTING_KEY:
            named.append(value.strip())
    if not named:
        return None, (
            "the GO names no sitting. A GO carries its sitting as one 'sitting:<id>' entry -- "
            "the session its cap counts in -- so a GO without one is not used, and nothing "
            "beside the GO can name it."
        )
    if len(named) > 1:
        return None, "the GO names more than one sitting, so none of it is used."
    return parse_sitting(named[0])


def current_sitting() -> Optional[str]:
    """The sitting the GO in this process names now, or ``None``."""
    return go_sitting(os.environ.get(GO_VARIABLE))[0]


def _sitting() -> Optional[str]:
    return current_sitting()


def ledger_lines() -> list[dict[str, Any]]:
    """Copies of the CURRENT sitting's ledger lines, in order, read from its
    persistent ledger: ``[]`` with no sitting set, no file yet, or a ledger
    that cannot be read (which the cap itself refuses on)."""
    sitting = _sitting()
    if sitting is None:
        return []
    try:
        return [dict(line) for line in ai_generation_ledger.read(sitting)]
    except ai_generation_ledger.LedgerRefusal:
        return []


def discard_ledger() -> None:
    """Delete the sittings' ledgers, for a test's isolation: only in a
    directory a test redirected, never the server's own. Nothing in the
    package calls it."""
    ai_generation_ledger.discard_all()


def target_digest(target: Any) -> str:
    """The first 16 hex characters of the target's SHA-256: what a ledger line
    keeps of the target."""
    return hashlib.sha256(str(target).encode("utf-8")).hexdigest()[:16]


def _cap_spent(lines: list[dict[str, Any]], feature: str) -> Optional[str]:
    if sum(1 for line in lines if line.get("feature") == feature) >= CAP_PER_FEATURE:
        return (
            f"this sitting has already fired this feature; the GO's cap is "
            f"{CAP_PER_FEATURE} fire per feature until two captures show the quota model."
        )
    if len(lines) >= CAP_PER_SESSION:
        return (
            f"this sitting has already fired {CAP_PER_SESSION} generations; the GO's cap "
            f"is {CAP_PER_SESSION} per sitting until two captures show the quota model."
        )
    return None


def cap_refusal(feature: str) -> Optional[str]:
    """Why the cap refuses another fire of ``feature`` in this sitting now, or
    ``None``. Counted on the sitting's PERSISTENT ledger, read now: a process
    restarted under the same sitting finds the places already spent. A ledger
    that cannot be read refuses -- a cap that cannot be counted is spent."""
    sitting, why = go_sitting(os.environ.get(GO_VARIABLE))
    if sitting is None:
        return why
    try:
        lines = ai_generation_ledger.read(sitting)
    except ai_generation_ledger.LedgerRefusal as exc:
        return str(exc) + "."
    return _cap_spent(lines, feature)


def _reserve(feature: str, target: str, *, sitting: Optional[str] = None) -> dict[str, Any]:
    """Reserve this fire's ONE ledger line in the sitting's persistent ledger,
    BEFORE the load -- the cap asked again under the ledger's lock, so two
    processes cannot both take the last place -- and return it live. RAISES
    ``WriteAttemptError``, with nothing written and nothing loaded, when no
    sitting is set, the cap is spent, or the ledger is held or unreadable."""
    if sitting is None:
        sitting, why = go_sitting(os.environ.get(GO_VARIABLE))
        if sitting is None:
            raise WriteAttemptError(why)
    line: dict[str, Any] = {
        "n": 0,
        "feature": feature,
        "target_sha256_16": target_digest(target),
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "loads": 1,
        "outcome": "started",
    }
    try:
        return ai_generation_ledger.reserve(sitting, line, refusal=lambda lines: _cap_spent(lines, feature))
    except ai_generation_ledger.LedgerRefusal as exc:
        raise WriteAttemptError(f"{exc}; nothing was loaded.") from None


def _finish(sitting: str, line: dict[str, Any]) -> None:
    """Write the line's final outcome and loads to its sitting's ledger. Never raises."""
    ai_generation_ledger.finish(sitting, line)


def _refusal(action: str, code: str, message: str) -> dict[str, Any]:
    return {"error": code, "action": action, "message": message, "performed": False,
            "pages_loaded": 0}


def gate_refusal(action: str, target: Any) -> Optional[dict[str, Any]]:
    """``None`` when gates 2 to 4 pass for this action and target; else the
    refusal block, which loads nothing. ``None`` for an action off the closed
    table: it is not this family's to refuse."""
    refused = go_refusal(action, target)
    if refused is not None:
        return refused
    feature = ACTION_FEATURES.get(action) if isinstance(action, str) else None
    if feature is None:
        return None
    spent = cap_refusal(feature)
    if spent is not None:
        return _refusal(action, "cap_spent", spent)
    return None


def go_refusal(action: str, target: Any) -> Optional[dict[str, Any]]:
    """Gates 2 and 3 alone -- this family's flag, and a GO naming this feature
    at this target -- as the refusal block, or ``None``. ``None`` for an action
    off the closed table.

    THE BROWSER'S GENERATION DOOR ASKS THIS (``writes.assert_generation_url``,
    lane build31b, 2026-11-29: review31's F1, ruled required), so a grant built
    by hand cannot open the door with the family off or no GO naming it. NOT
    THE CAP: the fire reserves its ledger line before the browser asks the
    door, so a cap asked there would refuse every fire. The cap stays in
    :func:`gate_refusal`, asked before any session opens, by ``writes.mint``
    and by :func:`fire` before its reserve."""
    feature = ACTION_FEATURES.get(action) if isinstance(action, str) else None
    if feature is None:
        return None
    if not feature_enabled():
        return _refusal(action, "ai_generation_disabled", (
            f"{action} performs nothing: AI generations are off in this process. Set "
            f"{FEATURE_FLAG}=1 beside the writes flag and restart the server. It is off "
            "by default, so a process with writes on still fires no generation."
        ))
    entries, why = parse_go(os.environ.get(GO_VARIABLE))
    if entries is None:
        return _refusal(action, "no_go", why)
    canonical = canonical_target(action, target)
    if canonical is None or (feature, canonical) not in entries:
        return _refusal(action, "go_does_not_name_this", (
            "the GO in this process does not name this feature with this target, so "
            "nothing was loaded. A generation fires only at the feature and the target "
            "the live session's GO names."
        ))
    sitting, why = go_sitting(os.environ.get(GO_VARIABLE))
    if sitting is None:
        return _refusal(action, "no_sitting", why)
    return None


# ---------------------------------------------------------------------------
# 3. The preview's readings
# ---------------------------------------------------------------------------
#
# PLAYWRIGHT'S OWN READS, AND NO SCRIPT. A script run in the page needs an
# ``evaluate`` waiver, and the package admits those in ``dom.py`` alone, capped
# at 25 by ruling DOM-WAIVER-25-J110 ("a 26th needs its own"). Every reading
# here is a locator read instead -- a count, an attribute, a visibility, a
# section's rendered text -- and the overlay is read from its serialised
# document (``ai_generation_change.tree_from_html`` over ``page.content()``).

#: The posting's guide-overlay anchors, by the address family they draw.
GUIDE_ANCHORS_SELECTOR = 'a[href*="/preload/guideOverlay/"]'

#: The nearest section around a control: where its card's words are read for
#: the quota words, and nowhere wider. Its parent element when no section
#: holds it.
SECTION_OF_CONTROL = "xpath=ancestor::section[1]"
PARENT_OF_CONTROL = "xpath=.."

#: The most guide-overlay anchors a posting reading examines.
GUIDE_ANCHOR_BUDGET = 50


def _segments_tree(segments: Any) -> Optional[dict[str, Any]]:
    """Text segments as the closed tree the quota rule reads."""
    if not isinstance(segments, list):
        return None
    return {"t": "section", "a": [], "c": [{"x": s} for s in segments if isinstance(s, str)]}


async def _section_segments(control: Any) -> Optional[list[str]]:
    """The rendered text of the section that holds ``control``, as at most
    :data:`CARD_SEGMENT_BUDGET` lines -- read into this process for the quota
    words ALONE, matched there and never returned, logged or kept. ``None``
    when it cannot be read."""
    try:
        section = control.locator(SECTION_OF_CONTROL)
        if not await section.count():
            section = control.locator(PARENT_OF_CONTROL)
        text = await section.first.inner_text()
    except Exception:  # noqa: BLE001 - an unreadable section reads as none, never quoted
        return None
    if not isinstance(text, str):
        return None
    return [line.strip() for line in text.splitlines() if line.strip()][:CARD_SEGMENT_BUDGET]


def _card_quota(segments: Optional[list[str]]) -> Optional[dict[str, Any]]:
    tree = _segments_tree(segments)
    if tree is None:
        return None
    return change.quota_in_tree(tree, searched_in=change.SEARCHED_IN_FEATURE_CARD)


def _names_the_feature(href: Any, *, label: str, urn: str) -> tuple[bool, bool]:
    """``(names this feature, and for this posting)`` for one anchor's address,
    compared in this process and never returned: the address carries the
    page-minted keys (a mailbox naming his account among them), so only the two
    answers leave this function."""
    try:
        params = parse_qs(urlsplit(urljoin("https://www.linkedin.com/", str(href or ""))).query)
    except ValueError:
        return False, False
    if params.get("query") != [label]:
        return False, False
    return True, params.get(ai_generation.POSTING_KEY) == [urn]


async def posting_control_reading(page: Any, *, feature: str, job_id: str) -> dict[str, Any]:
    """What the loaded posting draws for one feature, in counts and the quota's
    closed words. Reads; never navigates or presses. A failed read is ``None``
    counts, which settles nothing."""
    out: dict[str, Any] = {"guide_overlay_controls": None, "controls_naming_this_feature": None,
                           "of_them_for_this_posting": None, "quota": None}
    label = FEATURE_LABELS.get(feature) if isinstance(feature, str) else None
    if label is None or feature == ENHANCE_FEATURE:
        # A FEATURE OFF THE POSTING'S TABLE SETTLES NOTHING, and is never quoted.
        return out
    urn = ai_generation.POSTING_URN_PREFIX + str(job_id)
    try:
        anchors = page.locator(GUIDE_ANCHORS_SELECTOR)
        total = coerce.as_int(await anchors.count())
        if total is None:
            return out
        named = for_posting = 0
        segments: Optional[list[str]] = None
        for index in range(min(total, GUIDE_ANCHOR_BUDGET)):
            anchor = anchors.nth(index)
            names, for_this = _names_the_feature(await anchor.get_attribute("href"), label=label, urn=urn)
            named += int(names)
            if names and for_this:
                for_posting += 1
                if segments is None:
                    segments = await _section_segments(anchor)
    except Exception:  # noqa: BLE001 - an unreadable page settles nothing, and is not quoted
        return out
    out.update(guide_overlay_controls=total, controls_naming_this_feature=named,
               of_them_for_this_posting=for_posting, quota=_card_quota(segments))
    return out


async def profile_control_reading(page: Any) -> dict[str, Any]:
    """What his loaded profile draws for the enhance feature, in counts and the
    quota's closed words: the buttons whose accessible name is exactly
    'Enhance profile' -- matched by Playwright's engine, so no other control's
    name enters this process -- how many are visible, and the quota words in
    the first visible one's section. Reads; never navigates or presses."""
    out: dict[str, Any] = {"enhance_controls": None, "of_them_visible": None, "quota": None}
    try:
        controls = page.get_by_role("button", name=ENHANCE_LABEL, exact=True)
        total = coerce.as_int(await controls.count())
        if total is None:
            return out
        visible = 0
        segments: Optional[list[str]] = None
        for index in range(min(total, GUIDE_ANCHOR_BUDGET)):
            control = controls.nth(index)
            if await control.is_visible() is True:
                visible += 1
                if segments is None:
                    segments = await _section_segments(control)
    except Exception:  # noqa: BLE001 - an unreadable page settles nothing, and is not quoted
        return out
    out.update(enhance_controls=total, of_them_visible=visible, quota=_card_quota(segments))
    return out


def _limit_shown(reading: dict[str, Any]) -> bool:
    quota = reading.get("quota")
    return isinstance(quota, dict) and change.quota_refusal(quota) is not None


def posting_control_state(reading: Any) -> tuple[str, str]:
    """The state a posting's reading settles, and why. The page may VETO --
    no control for this feature, a control for another posting, a limit
    phrase -- and never SUPPLY: the address is composed, never the anchor's."""
    if not isinstance(reading, dict) or reading.get("of_them_for_this_posting") is None:
        return UNKNOWN, (
            "the posting's guide-overlay controls could not be read, so whether it "
            "offers this feature is not known and nothing is minted."
        )
    if reading["of_them_for_this_posting"] >= 1:
        if _limit_shown(reading):
            return LIMIT_SHOWN, (
                "the section that draws this feature's control matched a "
                "limit-reached phrase (the phrase is not quoted), so the act is "
                "refused: QUOTA_STATE_SHOWN."
            )
        return FEATURE_DRAWN, (
            "the posting draws this feature's own control, under LinkedIn's own "
            "label, for this posting. Its address is NOT used: the act's address "
            "is composed from your job id and LinkedIn's words."
        )
    if (reading.get("controls_naming_this_feature") or 0) >= 1:
        return FEATURE_NOT_DRAWN, (
            "the page draws this feature's control only for a different posting, "
            "so this posting does not offer it here."
        )
    return FEATURE_NOT_DRAWN, "the posting draws no control for this feature."


def profile_control_state(reading: Any) -> tuple[str, str]:
    """The state his profile's reading settles, and why."""
    if not isinstance(reading, dict) or reading.get("of_them_visible") is None:
        return UNKNOWN, (
            "his profile's Enhance control could not be read, so whether it is "
            "offered is not known and nothing is minted."
        )
    if reading["of_them_visible"] >= 1:
        if _limit_shown(reading):
            return LIMIT_SHOWN, (
                "the section that draws the Enhance control matched a limit-reached "
                "phrase (the phrase is not quoted), so the act is refused: "
                "QUOTA_STATE_SHOWN."
            )
        return FEATURE_DRAWN, (
            "his profile draws a visible control named 'Enhance profile'. It is NOT "
            "pressed: the act loads the enhance overlay's own address, in the "
            "/in/me/ form."
        )
    return FEATURE_NOT_DRAWN, "his profile draws no visible control named 'Enhance profile'."


# ---------------------------------------------------------------------------
# 4. The landing
# ---------------------------------------------------------------------------


#: His profile's address family, and the enhance overlay's path after the
#: member segment.
_MEMBER_PATH = re.compile(r"^/in/([^/?#]+)(/.*)?$")
_ENHANCE_TAIL = "/overlay/enhance"

#: The closed reasons a landing is elsewhere. The two profile reasons carry the
#: words the package's self-profile landing check uses for the same two cases
#: (``writes._assert_landed_on_target``), so a refusal reads the same either way.
OFF_HOST = "not LinkedIn's own host"
NOT_THE_GUIDE_OVERLAY = "not the guide overlay's path"
ANOTHER_POSTING = "the guide overlay for a different posting"
NOT_A_MEMBER_URL = "not a /in/<member>/ url"
NOT_THE_ENHANCE_TAIL = "a /in/<member>/ url, but the path after it is not the enhance overlay's"


def landed_on_generation(action: str, target: Any, landed: Any) -> tuple[bool, str]:
    """Is ``landed`` the address this action composed? ``(True, "")`` or
    ``(False, <closed reason>)``; the landing itself is never returned.

    A POSTING FEATURE lands on the guide overlay's path on LinkedIn's own host,
    and -- while the landing still carries the posting key -- for THIS posting:
    a landing naming another posting is elsewhere, and one that dropped the
    key keeps the overlay's path and nothing more is inferred from it.

    HIS PROFILE'S lands on ``/in/<member>/overlay/enhance/``: the member segment
    may differ from the ``me`` that was asked for, because ``/in/me/`` resolves
    to the one member signed in (the package's measured self-profile redirect),
    and the path after it may not.
    """
    parts = urlsplit(str(landed or ""))
    if parts.scheme != "https" or parts.netloc != "www.linkedin.com":
        return False, OFF_HOST
    if action in PROFILE_ACTIONS:
        member = _MEMBER_PATH.match(parts.path)
        if member is None:
            return False, NOT_A_MEMBER_URL
        if (member.group(2) or "").rstrip("/") != _ENHANCE_TAIL:
            return False, NOT_THE_ENHANCE_TAIL
        return True, ""
    if parts.path.rstrip("/") != urlsplit(ai_generation.GUIDE_OVERLAY_URL).path.rstrip("/"):
        return False, NOT_THE_GUIDE_OVERLAY
    named = parse_qs(parts.query).get(ai_generation.POSTING_KEY)
    if named is not None and named != [ai_generation.POSTING_URN_PREFIX + str(target)]:
        return False, ANOTHER_POSTING
    return True, ""


def landing_carries_the_posting(landed: Any) -> bool:
    """Whether the landing still names a posting at all (said in the receipt)."""
    return ai_generation.POSTING_KEY in parse_qs(urlsplit(str(landed or "")).query)


# ---------------------------------------------------------------------------
# 5. The address each spec carries
# ---------------------------------------------------------------------------


def address_template(action: str) -> str:
    """The spec's ``url_template``: the composed address, ``{target}`` where the
    job id goes, or his enhance overlay's fixed address. One composer for both
    the write door and this module (``ai_generation``)."""
    feature = ACTION_FEATURES[action]
    if feature == ENHANCE_FEATURE:
        return ai_generation.ENHANCE_OVERLAY_URL
    return ai_generation.posting_generation_template(feature)


def address_pattern(action: str) -> "re.Pattern[str]":
    """The spec's ``url_pattern``, anchored at both ends."""
    feature = ACTION_FEATURES[action]
    if feature == ENHANCE_FEATURE:
        return ai_generation.ENHANCE_OVERLAY_PATTERN
    return ai_generation.posting_generation_pattern(feature)


# ---------------------------------------------------------------------------
# 6. The fire
# ---------------------------------------------------------------------------

#: What the act is, said in every receipt.
ACT_SENTENCE = (
    "one load of LinkedIn's own AI address for this feature, composed from your "
    "argument and LinkedIn's own words, through the write door; nothing pressed "
    "and nothing typed"
)

#: What is kept, said in every receipt.
KEPT_SENTENCE = (
    "nothing of the text: the generated text is in no grant, no log, no file and no "
    "ledger line of this server's. The ledger line keeps the feature, a digest of "
    "the target, the time and the one load; the skeleton is text-free."
)

#: The receipt's word for a load whose effect nobody could establish.
PERFORMED_UNKNOWN = "unknown"

#: What comes back on confirm, said in every preview.
ON_CONFIRM_SENTENCE = (
    "one load of the address above, nothing pressed, then what the overlay drew "
    "within the bound: generated (true only if new text appeared), the new text in "
    "an untrusted-text record bounded at 4000 characters, a text-free skeleton of "
    "what changed, the quota words searched for and what matched, and the one "
    "ledger line -- or NO_CHANGE_WITHIN_BOUND and no text"
)


#: The facts of a preview's reading that its block shows: counts and the
#: quota's closed words, never text.
_SHOWN_FACTS = frozenset({"guide_overlay_controls", "controls_naming_this_feature",
                          "of_them_for_this_posting", "enhance_controls", "of_them_visible", "quota"})


def preview_preflight(action: str) -> dict[str, Any]:
    """EVERYTHING THE PREVIEW'S GENERATION BLOCK NEEDS THAT NO PAGE HOLDS,
    resolved BEFORE the preview loads anything (lane build31b, 2026-11-29:
    review31's B1): the feature, its label and rows, the act's sentences, and
    the cap as this sitting has spent it, read from its persistent ledger.

    WHY BEFORE. B1: the block read a module list lane build31b had deleted,
    and every generation preview raised -- after its one load and after
    ``mint``, a grant left behind with a token nobody was handed. Resolved
    here, anything the block cannot resolve RAISES before the load and before
    any grant; ``writes.preview`` calls this first."""
    feature = ACTION_FEATURES[action]
    sitting = _sitting()
    if sitting is None:
        raise WriteAttemptError("no sitting is set, so the preview loaded nothing.")
    try:
        fired = len(ai_generation_ledger.read(sitting))
    except ai_generation_ledger.LedgerRefusal as exc:
        raise WriteAttemptError(f"{exc}; the preview loaded nothing.") from None
    return {
        "feature": feature,
        "label": FEATURE_LABELS[feature],
        "rows": list(FEATURE_ROWS[feature]),
        "the_act": ACT_SENTENCE,
        "cap": {
            "per_feature": CAP_PER_FEATURE,
            "per_sitting": CAP_PER_SESSION,
            "sitting": sitting,
            "fired_in_this_sitting": fired,
        },
        "on_confirm": ON_CONFIRM_SENTENCE,
        "first_fire": (
            "the first fire of a feature is its capture (AI-GENERATION-FIRST-FIRE-IS-MEASURED): "
            "it measures whether this address starts a generation at all"
        ),
    }


def preview_block(action: str, facts: Any, *, preflight: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    """The generation's own lines in the block he reads before confirming:
    the feature, what the act is, what the page showed (counts and the quota's
    closed words, never text), the GO's cap as this sitting has spent it, and
    what comes back. ``preflight`` is what :func:`preview_preflight` resolved
    before the load; without it, it is resolved now. The page's half is a
    filter of the reading's facts, and nothing else."""
    resolved = preflight if preflight is not None else preview_preflight(action)
    shown = ({key: value for key, value in facts.items() if key in _SHOWN_FACTS}
             if isinstance(facts, dict) else {})
    return {
        "feature": resolved["feature"],
        "label": resolved["label"],
        "rows": list(resolved["rows"]),
        "the_act": resolved["the_act"],
        "what_the_page_showed": shown,
        "cap": dict(resolved["cap"]),
        "on_confirm": resolved["on_confirm"],
        "first_fire": resolved["first_fire"],
    }


def _tree_counts(tree: Any) -> dict[str, int]:
    """Elements and text segments in a closed tree: counts, never text."""
    counts = {"elements": 0, "segments": 0}

    def walk(node: Any) -> None:
        if not isinstance(node, dict):
            return
        if "x" in node:
            counts["segments"] += 1
            return
        counts["elements"] += 1
        for child in node.get("c") or []:
            walk(child)

    walk(tree)
    return counts


def _preview_quota(grant: Any) -> Optional[dict[str, Any]]:
    """The quota reading the preview took, off the grant's own observation."""
    observation = getattr(grant, "observation", None)
    facts = getattr(observation, "facts", None)
    quota = facts.get("quota") if isinstance(facts, dict) else None
    return quota if isinstance(quota, dict) else None


def _receipt(spec: Any, feature: str, line: dict[str, Any], *, performed: Any,
             **fields: Any) -> dict[str, Any]:
    out: dict[str, Any] = {
        "action": spec.action,
        "feature": feature,
        "label": FEATURE_LABELS[feature],
        "rows": list(FEATURE_ROWS[feature]),
        "performed": performed,
        "what_the_act_was": ACT_SENTENCE,
        "pages_loaded": line.get("loads", 0),
        "presses": 0,
        "ledger_line": dict(line),
        "kept": KEPT_SENTENCE,
    }
    if getattr(spec, "unverifiable", None) is not None:
        out["verification"] = spec.unverifiable.as_block()
    out.update(fields)
    return out


async def fire(navigator: Any, page: Any, grant: Any, *, spec: Any, url: str) -> dict[str, Any]:
    """THE ACT AND ITS MEASUREMENT, for ONE redeemed generation grant.

    Called by ``writes.perform`` and by nothing else, after its first gates:
    the writes flag, a ``WriteGrant`` that ``consume`` burned and ``perform``
    marked, its observation, and ``url`` rebuilt from the grant by
    ``writes.assert_write_url``. Re-checked here, so this cannot be called
    round them. Everything before the load may raise; NOTHING AFTER IT DOES.
    """
    from linkedin_server import writes  # writes imports this module: resolved at call time

    if not writes.writes_enabled():
        raise WriteAttemptError(f"writes are disabled: set {writes.WRITES_FLAG}=1 to enable them.")
    if not isinstance(grant, writes.WriteGrant) or not grant.consumed or not grant.performed:
        raise WriteAttemptError(
            "a generation fires only on a grant that consume() redeemed and perform() "
            "entered; this one is not that, and nothing was loaded."
        )
    # THE SAME QUESTION AS EVERY OTHER DOOR (lane deletes33, W-BIS's W1e): is this the
    # very view perform() built and is acting on? The caller's own object, consumed
    # and marked performed by hand, is not, so calling this directly acts on nothing.
    if not writes._is_acting(grant):
        raise WriteAttemptError(
            "a generation fires only on the view perform() is acting on; this object "
            "is not that view, and nothing was loaded."
        )
    feature = ACTION_FEATURES.get(grant.action)
    if feature is None or getattr(spec, "action", None) != grant.action:
        raise WriteAttemptError("this grant is not an AI generation's, and nothing was loaded.")
    refused = gate_refusal(grant.action, grant.target)
    if refused is not None:
        raise WriteAttemptError(refused["message"])
    # 1. THE QUOTA READ BEFORE THE ACT: the preview's, on the grant's observation.
    before_the_act = _preview_quota(grant)
    if before_the_act is not None and change.quota_refusal(before_the_act) is not None:
        raise WriteAttemptError(
            "QUOTA_STATE_SHOWN: the preview's reading matched a limit-reached phrase in "
            "the section that draws this feature's control, so the act is refused and "
            "nothing was loaded. The phrase is not quoted."
        )
    # THE GENERATION DOOR, CHECKED HERE BEFORE THE LOAD as well as inside the
    # navigator, as ``writes._load`` checks the read door: a navigator that
    # skipped it still cannot load an address this grant did not compose.
    writes.assert_generation_url(url, grant)
    # 2. THE ONE LEDGER LINE, before the load, in the sitting's PERSISTENT
    # ledger (gate_refusal above has already held the sitting to its shape).
    sitting = _sitting()
    if sitting is None:
        raise WriteAttemptError("no sitting is set, and nothing was loaded.")
    # THE GRANT'S SITTING (review31's G1): a grant fires in the sitting its
    # preview minted it under, and in no other -- a GO re-issued for another
    # sitting does not inherit a grant, nor hand it a fresh cap.
    if getattr(grant, "sitting", None) != sitting:
        raise WriteAttemptError(
            "this grant was minted under another sitting's GO, so nothing was loaded: a "
            "grant fires only in the sitting it was minted in."
        )
    line = _reserve(feature, str(grant.target), sitting=sitting)
    try:
        clock = WAIT["clock"]
        started = clock()
        # 3. THE ACT.
        try:
            generation_landing = str(
                await navigator.goto(page, url, settle_ms=FIRST_READ_SETTLE_MS, generation_of=grant) or ""
            )
        except WriteAttemptError:
            # A DOOR'S REFUSAL COMES BEFORE THE PAGE: nothing was loaded. The
            # line stays, at zero loads, so the cap is still spent in this sitting.
            line.update(loads=0, outcome="refused_before_the_load")
            raise
        except Exception as exc:  # noqa: BLE001 - the navigation may have reached LinkedIn
            line["outcome"] = "load_failed"
            return _receipt(spec, feature, line, performed=PERFORMED_UNKNOWN, reason="load_failed",
                            load_error=type(exc).__name__)
        # ---- the load was made: everything below is a field, never a raise ----
        try:
            return await _measure_after_the_load(page, grant, spec, feature, line, generation_landing,
                                                 started=started, before_the_act=before_the_act)
        except Exception as exc:  # noqa: BLE001 - a measurement that failed is reported, not raised
            line["outcome"] = "measurement_failed"
            return _receipt(spec, feature, line, performed=PERFORMED_UNKNOWN,
                            reason="measurement_failed", measurement_error=type(exc).__name__)
    finally:
        # THE LINE'S OUTCOME, written to the sitting's ledger whatever happened
        # -- the door refused, the load failed, the measurement failed, or a
        # generation was measured. Never raises: the reserved line has already
        # spent its place.
        _finish(sitting, line)


async def _measure_after_the_load(
    page: Any, grant: Any, spec: Any, feature: str, line: dict[str, Any], generation_landing: str,
    *, started: float, before_the_act: Optional[dict[str, Any]],
) -> dict[str, Any]:
    """Step 4 of the fire. Called by :func:`fire` only, inside its catch-all."""
    from linkedin_server import landing

    on_target, where = landed_on_generation(grant.action, grant.target, generation_landing)
    if not on_target:
        line["outcome"] = "landed_elsewhere"
        return _receipt(spec, feature, line, performed=PERFORMED_UNKNOWN, reason="landed_elsewhere",
                        landing=landing.withheld(generation_landing), landed_where=where,
                        why=("the browser did not land on the composed address, so nothing "
                             "is read off that page: a landing this server did not compose "
                             "names nothing it can vouch for. The load was made and counted."))

    async def overlay_reading() -> Any:
        return change.tree_from_html(await page.content())

    first = await overlay_reading()
    clock = WAIT["clock"]
    first_reading = dict(_tree_counts(first), taken_after_ms=max(0, int(round((clock() - started) * 1000))))
    quota_first = change.quota_in_tree(first, searched_in=change.SEARCHED_IN_FIRST_READING)
    extra: dict[str, Any] = {}
    if spec.action in POSTING_ACTIONS:
        extra["landing_carried_the_posting"] = landing_carries_the_posting(generation_landing)
    if change.quota_refusal(quota_first) is not None:
        line["outcome"] = change.QUOTA_STATE_SHOWN
        return _receipt(spec, feature, line, performed=True, stopped=change.QUOTA_STATE_SHOWN,
                        why=("the overlay's first reading matched a limit-reached phrase (not "
                             "quoted), so nothing was waited for. The load was made and counted."),
                        first_reading=first_reading,
                        quota={"before_the_act": before_the_act, "first_reading": quota_first},
                        **extra)
    outcome = await change.await_stable(
        overlay_reading,
        bound_s=change.GENERATION_BOUND_S,
        window_s=change.STABLE_WINDOW_S,
        poll_s=change.POLL_S,
        sleep=WAIT["sleep"],
        clock=WAIT["clock"],
    )
    block = change.measure(first, outcome, quota_before=quota_first)
    quota = {"before_the_act": before_the_act, "first_reading": quota_first,
             "after": block.get("quota", {}).get("after")}
    measured: dict[str, Any] = {
        "generated": block["generated"],
        "waited_ms": block["waited_ms"],
        "stable": block["stable"],
        "first_reading": first_reading,
        "quota": quota,
        **extra,
    }
    if not block["generated"]:
        line["outcome"] = change.NO_CHANGE_WITHIN_BOUND
        measured["reason"] = block.get("reason", change.NO_CHANGE_WITHIN_BOUND)
        return _receipt(spec, feature, line, performed=True, **measured)
    after = outcome.get("tree")
    drawn = "\n".join(text for _path, text in change.new_segments(first, after))
    record = people_data.GeneratedText.from_page(
        text=block.get("text", ""), generated_for=feature, cut_before=len(drawn) > change.TEXT_LIMIT,
    )
    line["outcome"] = "generated"
    measured["generated_text"] = record.envelope() if record is not None else None
    if record is None:
        measured["generated_text_why"] = "the new segments held no words once made inert in form"
    measured["skeleton"] = block["skeleton"]
    return _receipt(spec, feature, line, performed=True, **measured)
