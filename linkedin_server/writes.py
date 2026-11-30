"""The write boundary: a grant, not a mode.

THIS MODULE CAN CHANGE LINKEDIN, and the list has only ever grown. It could
change nothing until 2026-08-23; then it could save a job posting; since
2026-08-30 it can also unsave one, follow a company, unfollow one, and submit
an application. Every one of those sentences stood here in its turn, and each
was true when written. A boundary module that keeps the most comfortable of
its past sentences is the exact failure this design exists to refuse, so this
paragraph is rewritten whenever the answer changes rather than softened. The
count itself is NOT pinned by a test and the prose here has been wrong about
it before -- ``writes.PERFORMABLE`` is the authority. See "WHAT IS HERE, AND
WHAT STILL IS NOT"
at the bottom.

WHY A GRANT AND NOT A FLAG
--------------------------
``readonly.py`` answers one question: *is this a read?* A server that can write
has to answer a strictly HARDER one:

    is this the ONE write he confirmed, on the ONE target he was shown, RIGHT
    NOW?

That is a NARROWER gate than the read-only one, not a weaker one, and the
distinction is the whole design. A mode ("writes are on") answers none of those
three. A grant answers all three by construction: it names one action, it names
one target, it is consumed on first use, and it dies in
:data:`GRANT_TTL_SECONDS`.

Every mechanism in ``readonly.py`` keeps its default-deny posture. None is
relaxed here:

1. **Navigation.** ``assert_read_url`` is untouched -- a zero-line diff, still
   the only door to ``page.goto`` for every read. Writes get a SEPARATE door,
   :func:`assert_write_url`, which is stricter: the url must match the pattern
   for the grant's own action with the target id interpolated FROM THE GRANT,
   not from the caller.
2. **The forbidden list is never shortened.** Each action names exactly ONE
   substring it needs exempted and the exemption is compared with ``==``. A
   grant for ``save`` exempts nothing at all; a future ``apply`` grant would
   exempt ``/jobs/application`` and would still be refused ``/messaging``.
3. **The tool surface.** A name may leave ``FORBIDDEN_TOOLS`` only by ARRIVING
   in :data:`SANCTIONED_WRITES`. ``tests/test_writes.py`` asserts the union
   still covers the original frozen set, so a future edit cannot quietly delete
   a boundary -- only move a name across it, visibly.
4. **The launch boundary is untouched, permanently.** Writes need no third
   Chromium flag. Performing an action the operator confirmed and evading
   automation detection are different activities, and the second is not on the
   table at any point in this design.

THE READ-IT-YOURSELF RULE
-------------------------
Ratified 2026-08-23, and the newest of the three because it closes the hole
the other two were resting on:

    A GATE MAY NOT PRINT A STATE IT WAS TOLD. IT PRINTS ONE IT READ.

The two rules below both end in "the gate refuses unless it is HANDED the
measured state", and for one day that sentence had nobody behind it: the
renderer took ``state`` and ``facts`` as arguments, so every guarantee under
them rested on a not-yet-written caller remembering to read first. It does not
any more. :func:`preview` performs the reads itself, there is no parameter
left through which a state or a fact can arrive, and a grant is mintable only
against a receipt that a real page load produced. See section 5.

THE MEASURED-REVERSIBILITY RULE
-------------------------------
Ratified 2026-08-23 and enforced by :func:`_render`:

    A GATE MAY NOT PRINT A REVERSIBILITY CLAIM THAT HAS NOT BEEN MEASURED.

On the day it was written all four specs printed ``UNMEASURED``. They no
longer do, because the measurement was performed on 2026-08-23 rather than the
rule being relaxed -- and it was performed entirely through READS, which is the
part worth remembering. Reversibility was treated as something only a write
could establish; it is not. LinkedIn STATES the inverse action in the
accessible name of its own controls, and reading that costs one page load and
changes nothing.

What each spec now carries, and why four fields rather than one:

``reversibility_class``
    REVERSIBLE / IRREVERSIBLE / STILL-UNKNOWN. One word, so it cannot be
    skimmed past.
``reversibility_evidence``
    WHAT WAS OBSERVED, on which surface, on which date. A verdict with no
    evidence line is the confident string this rule exists to stop.
``reversible_by``
    WHO can undo it. This is the field that nearly went missing, and it is the
    one most likely to mislead: "reversible" reads as "this tool can undo it"
    and for ``follow_company`` that is FALSE. No unfollow is sanctioned, so a
    follow this server performs is one only he can reverse, by hand, in
    LinkedIn's own interface.
``residue``
    What stays unknown GIVEN the verdict. Membership in a list can be restored
    while its ordering cannot; a badge can be taken down and cannot be un-seen.
    A verdict that swallows its own residue is worse than an honest UNMEASURED.

THE TOGGLE-DIRECTION RULE
-------------------------
Also enforced here, and it is the harder half:

    A GATE THAT CANNOT SAY WHICH WAY IT MOVES A TOGGLE IS NOT A GATE.

Both controls the writes act on are toggles, and until 2026-08-23 every frozen
capture showed only their OFF state -- so nothing could tell Save from Unsave,
or Follow from Unfollow. That was recorded as a blocker on the write. It was
not one: it was a READ nobody had performed. Both ON states are now measured
(see :data:`shape.FOLLOW_LABELS` and the fixtures named there), and
:func:`_direction` REFUSES to render at all unless the read the gate just
performed settled the state, and that state is the one its action is valid
from. Confirming a save on an already-saved posting is not a smaller mistake
than confirming the wrong posting.

The two toggles do NOT read the same way, and the gate says which it used.
Follow is read off the posting page -- the same page the action would act on,
at no extra load. Save takes its DIRECTION from ``linkedin_saved_jobs``, a
different surface, and its ANCHOR from the control on the posting. A different
source, not a weaker one; and the second can answer "I could not tell", which
the first never has to.

THE ORIGINAL REASON FOR THE SPLIT IS GONE AND THE SPLIT IS NOT. Save read off
the list because the control's ON state could not be photographed on this
account; that stopped being true on 2026-08-30 when the ON label was measured
four times. The list read stays because it answers a question the control
cannot: membership of the list is what an unsave acts on, and a control tells
you what the button will do rather than what the list contains. It is now
also, measurably, the weaker of the two -- the Saved tab's rows draw and the
harvest returns none of them, which blocks the save-family previews at
``_direction`` while the control beside them reads perfectly well.

WHAT IS HERE, AND WHAT STILL IS NOT
-----------------------------------
**THE COUNT IS NOT WRITTEN HERE. Read ``readonly.SANCTIONED_MUTATIONS``.**

This paragraph opened with a number for weeks and the number went stale twice
-- most recently on 2026-09-19, when the disclosing-press ruling added a pair
of entries in ``press.disclose`` and nothing here noticed. What is stable and
worth stating is the SHAPE rather than the size: most of the package's
mutating calls are in :func:`perform`, draining queues at single call sites,
and the rest are named read-path clicks that argued for themselves in
``readonly.py``. ``readonly.scan_source_for_mutations``
still finds every one of them -- the scanner was not taught to stop looking --
and each is admitted by name, path and kind in
``readonly.SANCTIONED_MUTATIONS``, which ``tests/test_readonly.py`` fails if it
widens or goes stale. Every other module in the package scans clean.

THIS PARAGRAPH SAID "ONE mutating call ... a single anchored click" UNTIL
2026-09-04, and it had been false since 2026-08-26. Three widenings landed
against it -- the filter click, the fill, the select_option -- each correcting
the count where it was ASSERTED and none correcting it here, where it was
merely stated. That is the exact failure mode this file's own tests exist to
catch one layer down, and it is recorded rather than quietly patched: a number
in prose has no test, so the only thing keeping it true is somebody looking.

THE FIFTH IS NOT LIKE THE OTHER FOUR. A click presses what is already drawn; a
fill and a select put a string the operator approved into a control on the
page. ``set_input_files`` hands a FILE FROM THIS MACHINE to a remote party,
which is a direction nothing else in this package goes. What bounds it is not
the sanction but :mod:`linkedin_server.uploads` -- a declared root, no link
anywhere on the chain, a regular-file check, and a digest read at preview and
re-read immediately before the browser is handed anything. NO ACTION USES IT
YET: :data:`UPLOAD_ACTIONS` is empty, and each composer joins it only once its
own file input has been measured.

WHAT A CALLER CAN DO: preview a save, read the block, and confirm it. That is
two round trips through this module, and between them sit the flag, the live
read, the single-use receipt, the 30-second observation TTL, the 120-second
grant, the rebuilt url, the unrelaxed forbidden list, and a re-read of the very
control about to be pressed.

WHAT STILL CANNOT HAPPEN WITHOUT THE OPERATOR PRESENT: anything at all. The
flag is off in a fresh process; a grant exists only after a human has been
shown a gate built from a live read; the grant dies in two minutes and works
once, which makes an unattended or scheduled write structurally impossible
rather than merely discouraged.

WHAT WAS STILL NOT HERE, until 2026-08-30, and it was one row of a table
rather than a code path: ``unsave_job`` was built, gated and tested on exactly
the same path as ``save_job``, and it REFUSED, because the accessible name
LinkedIn gives the save control when a posting IS saved had never been
observed -- there was nothing saved on the account to observe it on. The first
supervised save was the measurement that lifted it, exactly as this paragraph
predicted, and three read-only re-measurements confirmed the label before the
row was written. See :data:`shape.SAVE_LABELS` and :func:`anchor_label_for`.

WHAT WAS STILL NOT HERE, until 2026-08-31, and it is recorded rather than
silently fixed in place. This paragraph used to open "WHAT IS STILL NOT
HERE is now one surface rather than one row, and it is not in this
module," and go on to say that ``unsave_job`` had its anchor and could not
be PREVIEWED because :func:`_direction` refuses on an ``unknown`` origin,
and the Saved tab that supplies that origin drew its rows while the
harvest returned none of them. It closed: "The capability is real; the
route to it runs through a broken list read." True then.

WHAT IS HERE NOW: the Saved-tab harvest was fixed on 2026-08-31, and on
2026-09-03 ``unsave_job`` was previewed and confirmed against the real
account -- ``performed: true``, ``verified: true``, ``clicks_made: 1`` --
with :func:`linkedin_saved_jobs` corroborating the row both before and
after. The capability and the route to it are both real now.
"""

from __future__ import annotations

import contextlib
import copy
import dataclasses
import os
import re
import secrets
import time
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Optional, Union
from urllib.parse import urlsplit

from linkedin_server import (
    ai_generation_write,
    attachments,
    coerce,
    company_interest,
    conversation_menu,
    delete_confirm,
    delete_receipts,
    dom,
    endorse_skill,
    feed_curation,
    feed_hide_undo,
    feed_save,
    feed_unsave,
    field_restore,
    group_composer,
    group_leave,
    group_page,
    invitation_acts,
    item_author,
    job_alert_switch,
    job_feedback,
    landing,
    named_profile,
    people_data,
    people_seam,
    profile_editor,
    recent_searches_clear,
    resume_files,
    schedule_window,
    search_alert_switch,
    settings_writer,
    shape,
    threads,
    uploads,
)
# THE PACKAGE'S LOGGER, as ``dom`` imports it. Missing until 2026-09-28: the
# one ``logger.debug`` here -- the invitation namer's handler for a label that
# did not read, whose comment says "never raised" -- raised ``NameError``
# instead (lane G, the order of 04:25, found by its log-capture census).
from linkedin_server.config import logger
from linkedin_server.errors import WriteAttemptError

# ---------------------------------------------------------------------------
# 0. Off by default
# ---------------------------------------------------------------------------

#: Writes are opt-in per process. A fresh clone, and this repo today, is
#: read-only: nothing registers a write tool and nothing can mint a grant.
#: The flag is read at call time rather than import time so a test can set it
#: without reloading the package.
WRITES_FLAG = "LINKEDIN_ENABLE_WRITES"


def writes_enabled() -> bool:
    return os.environ.get(WRITES_FLAG, "").strip().lower() in {"1", "true", "yes", "on"}


# ---------------------------------------------------------------------------
# 1. The sanctioned set
# ---------------------------------------------------------------------------

#: How long a confirm token stays usable. Two minutes is long enough for a
#: human to read a preview and answer, and short enough that an unattended
#: caller cannot hold one: a scheduler that wakes hourly can never present a
#: live token, which is the point rather than a side effect.
GRANT_TTL_SECONDS = 120.0


@dataclass(frozen=True)
class Unverifiable:
    """THE DECLARATION THAT AN OUTCOME CANNOT BE CONFIRMED, in three parts.

    Added 2026-09-01 on the operator's ruling that an unverifiable outcome is a
    shippable outcome PROVIDED IT SAYS SO. He was shown what he was accepting
    -- a write that fires and cannot tell him whether it worked, and that for
    an invitation or a message he would be checking after the fact, on a person
    -- and took it. This class is the "provided it says so".

    WHY A STRUCTURE AND NOT A SENTENCE. Three separate things have to reach
    him, and a paragraph that carries all three is a paragraph that can lose
    one without anything noticing. The field that goes missing is always the
    third, because the first two are about the software and only the third is
    about him:

    * ``surface_that_would_confirm`` -- WHAT would settle it, named.
    * ``why_it_cannot`` -- why this server cannot read that surface. The
      MEASUREMENT, not a shrug.
    * ``what_he_must_do`` -- the instruction he can act on. "Open your Sent
      Invitations and look" is the shape.

    THE DISTINCTION THIS EXISTS TO PROTECT, and it is the whole content of the
    ruling: A CHECK THAT CANNOT PASS MAY NEVER SHIP AS THOUGH IT MIGHT. That
    was ``apply_job``'s defect -- a ``to_state`` compared against a reader that
    could never return it, presented as a verification. What is permitted now
    is the opposite: a write that declares up front that its outcome is
    unverifiable and names why. Never compare against a reader that cannot
    return the value. If there is no surface, say there is none.

    ``tests/test_unverifiable_outcomes.py`` enforces that an action has EXACTLY
    ONE of {a verification branch in ``_verify_after``, one of these} -- never
    neither, and never both. Both would be the ``apply_job`` shape wearing a
    disclosure as cover.
    """

    surface_that_would_confirm: str
    why_it_cannot: str
    what_he_must_do: str

    def as_block(self) -> dict[str, str]:
        """The three parts, for the preview AND for the result.

        Both, deliberately. He reads the preview before deciding and the
        result after acting, and the sentence he needs after acting is the one
        telling him what to go and look at.
        """
        return {
            "outcome_is_verifiable": "NO",
            "what_would_confirm_it": self.surface_that_would_confirm,
            "why_this_server_cannot": self.why_it_cannot,
            "what_you_must_do_to_find_out": self.what_he_must_do,
        }


@dataclass(frozen=True)
class WriteSpec:
    """One sanctioned action, described completely enough to gate it."""

    action: str
    tool_name: str
    #: What the url must look like, with ``{target}`` filled from the GRANT.
    #: ``None`` where the surface has NEVER BEEN LOADED -- see
    #: :func:`assert_write_url`, which refuses outright rather than guessing a
    #: path. A gate may not name a target surface nobody has opened, for the
    #: same reason it may not print an unmeasured reversibility claim.
    url_template: Optional[str]
    url_pattern: Optional[re.Pattern[str]]
    #: The single forbidden substring this action is allowed to contain, or
    #: None. Compared with ``==`` against the entry in the forbidden list --
    #: never as a shape, because a loose exemption is how a real write hides.
    exempt_substring: Optional[str]
    summary: str

    # -- direction ---------------------------------------------------------
    #: The state this action is valid FROM, and the state it leaves behind.
    #: ``from_state`` of ``None`` means the action is not a binary toggle and
    #: the caller must name its destination (Open To Work, which has three
    #: states rather than two).
    from_state: Optional[str]
    to_state: Optional[str]
    #: WHERE the current state is read. Named in the gate so the operator can
    #: check the reading himself rather than trusting it.
    direction_source: str

    # -- what the gate must read FOR ITSELF ---------------------------------
    #: What ``target`` identifies for this action. A job posting is addressed
    #: by a numeric id; Open To Work is a setting on HIS OWN profile and has
    #: no id at all, so it is ``"self"``. Before this field existed the only
    #: grant Open To Work could hold was a job-id grant for a profile setting,
    #: and the confirm gate printed a ``job_id`` for it.
    target_kind: str
    #: WHICH live read establishes this action's current state. The gate runs
    #: it ITSELF -- see :func:`observe` -- so the state can never arrive as an
    #: argument. Two shapes, and they are NOT the same:
    #:
    #: ``posting_page``
    #:     the state is on the very page the action would act on, so one load
    #:     yields both the facts and the direction. Follow is this shape.
    #: ``saved_list`` / ``profile_topcard``
    #:     the state lives on a DIFFERENT surface and costs a second load.
    #:     Save is this shape because the save control's ON state does not
    #:     exist on this account to read.
    #:
    #: The gate prints which shape it used rather than flattening the two,
    #: because "read off the button I am about to press" and "read off a list
    #: somewhere else" are different promises.
    state_from: str

    # -- reversibility, measured --------------------------------------------
    reversibility: str
    reversibility_measured: bool
    #: What would settle the question. Printed while it is open, so the gap
    #: names its own fix instead of sitting as a caveat.
    reversibility_procedure: str
    reversibility_class: str = "STILL-UNKNOWN"
    #: What to say when the live read lands on a state this action is NOT
    #: valid from. Empty means the TOGGLE sentence, which is the right one for
    #: save, unsave and follow and is FALSE for apply: applying from the wrong
    #: state does not perform the opposite action, it performs an irreversible
    #: one somewhere nobody meant. A generic refusal that misdescribes the
    #: danger is the same species of confident string as an unmeasured
    #: reversibility claim, so each action gets to say its own.
    wrong_state_note: str = ""
    reversibility_evidence: str = ""
    #: WHO can undo it. "this server" and "him, by hand" are not the same
    #: promise and a gate that blurs them is lying by omission.
    reversible_by: str = ""
    #: What stays unknown even given the verdict.
    residue: str = ""
    #: THE DESTINATIONS A MULTI-STATE ACTION MAY TAKE, mapped to who can see
    #: each. Empty for a binary toggle.
    #:
    #: THAT FIRST LINE SAID "For a setting with an audience: who can see each
    #: destination" UNTIL 2026-08-31, and it under-described the field's real
    #: job in a way that mattered. ``_direction`` validates BOTH the requested
    #: destination AND the measured origin against ``sorted(spec.audiences)``
    #: and refuses anything absent from it -- so THE KEYS ARE THE ENUMERATION
    #: OF LEGAL STATES, and the audience text is what hangs off them. A reader
    #: who took the old sentence literally would conclude that an action with
    #: no audience should leave this empty, which for a multi-state action
    #: makes ``_direction`` refuse every destination there is.
    #:
    #: The correction is not cosmetic: ``update_setting`` covers dark mode,
    #: which HAS no audience and still needs its three states enumerated here.
    #: Its values say "NOBODY" in words rather than being left blank, because
    #: a blank would be indistinguishable from nobody having filled it in.
    audiences: dict[str, str] = field(default_factory=dict)
    irreversible: bool = False
    spends: Optional[str] = None
    #: THE STATE THAT MEANS "IT DID NOT HAPPEN", when that is not the state
    #: the action is valid FROM. Added 2026-08-31 for apply.
    #:
    #: ``perform`` decides between False and "unknown" by comparing the
    #: verification against ``from_state``, which works for a TOGGLE because a
    #: toggle that did not move is still in the state it was valid from. Apply
    #: is not a toggle: its ``from_state`` is ``"linkedin_apply"``, a claim
    #: about which ROUTE the posting's control takes, and the surface that
    #: verifies an apply -- the tracker's Applied tab -- establishes nothing
    #: about a control on a posting. It can say an application exists or,
    #: when LinkedIn's own count corroborates the whole list was drawn, that
    #: none does. That second answer is what this names.
    #:
    #: Without it, "no application exists" fell through to ``"unknown"``, and
    #: ``"unknown"`` on this action is the one answer a caller cannot resolve
    #: by retrying -- the docstring forbids the retry, because a retry on an
    #: act that may have half-landed is the failure being guarded against.
    not_performed_state: Optional[str] = None
    #: THE STATE THE CLICK-TIME READING MUST REPORT, when that is NOT the state
    #: the PREVIEW's reading reports. ``None`` means they are the same string,
    #: which is true of every action but one.
    #:
    #: ADDED 2026-09-02, AND IT IS THE TENTH INSTANCE OF ONE PATTERN.
    #: ``from_state`` is compared against a live reading TWICE, at opposite
    #: ends of a write, and the two readings are not taken off the same thing:
    #:
    #:   PREVIEW    ``_direction`` compares ``observation.state`` -- read off
    #:              whichever surface ``state_from`` names -- against this
    #:              spec's ``from_state``.
    #:   CLICK      ``valid_from``, from ``perform``'s gate 5, compares what
    #:              ``_live_control`` returned -- read off THE VERY CONTROL the
    #:              click will land on -- against the SAME field.
    #:
    #: For all ten binary toggles those produce the same string. NOTHING
    #: ANYWHERE REQUIRED THAT. It is the same unruled coincidence that cost
    #: nine sites when url-presence and performability turned out not to
    #: coincide, and like those it is exposed by the first action to violate
    #: it. ``tests/test_preview_state_and_click_state.py`` is the instrument.
    #:
    #: ``send_message`` VIOLATED IT BY DESIGN, which is why this field exists
    #: rather than being avoidable -- and since that action was RETIRED on
    #: 2026-09-27 no spec sets it; the mismatch it names is a property of
    #: any action whose preview and click read different surfaces, so the
    #: field stays for the next one. Its preview read the NAV BADGE off a page
    #: already open and deliberately does NOT load messaging -- looking costs a
    #: stranger's thread -- so its preview state is ``composer_unmeasured``,
    #: which is CORRECT and must not be "fixed": see the long note on that
    #: field in its own spec, and the wrong-state refusal that overwriting it
    #: produced once. Its click-time reading is taken on the composer, which by
    #: then is open in front of it. The two cannot be one string without one of
    #: them lying.
    #:
    #: READ BY ``valid_from`` AND BY NOTHING ELSE. ``_direction`` still reads
    #: ``from_state``, so the preview is untouched; ``anchor_label_for`` and
    #: ``perform``'s ``unchanged_state`` read it too. Naming this field for the
    #: ONE question it answers is what stops it becoming a fifth meaning
    #: stacked on the four that field already carries.
    click_from_state: Optional[str] = None
    #: OTHER STATES THIS ACTION MAY BE PERFORMED FROM, beside ``from_state``,
    #: each with its own route through ``perform`` -- added 2026-09-28 (lane
    #: L5, the orchestrator's order of 21:08) for ONE meaning: a reply box that
    #: already holds exactly the grant's words, which is sent without typing
    #: them again. It is not ``from_state`` widened: that field keeps its four
    #: readers and their meanings, and a state here is one the spec DECLARES
    #: it can act from, read by ``_direction`` and ``valid_from`` and by
    #: nothing else (``tests/test_preview_state_and_click_state.py`` counts
    #: them). Empty for every other action.
    also_from_states: tuple[str, ...] = ()
    #: DECLARED WHEN NOTHING CAN CONFIRM THIS ACTION'S OUTCOME. See
    #: :class:`Unverifiable`. ``None`` means this action HAS a verification,
    #: and ``_verify_after`` must carry a branch that can actually return the
    #: value it compares against -- the pairing is enforced, in both
    #: directions, by ``tests/test_unverifiable_outcomes.py``.
    unverifiable: Optional[Unverifiable] = None
    #: MORE THAN ONE forbidden substring this action's address carries, each
    #: excused by EQUALITY, for the one action whose address needs it (lane S,
    #: 2026-10-10): an admitted settings page lives under
    #: ``/mypreferences/d/settings/``, which the forbidden list refuses twice
    #: -- ``"/settings/"`` and ``"settings"`` -- exactly as the read door's own
    #: exemption for that address excuses both. ``exempt_substring`` stays the
    #: one-entry form for every other action; this adds to it, it does not
    #: replace it, and :func:`assert_write_url` still refuses every entry not
    #: named here, by equality.
    exempt_substrings: tuple[str, ...] = ()
    #: A FORBIDDEN SUBSTRING EXCUSED AT ONE ADDRESS ONLY: ``(address,
    #: substrings)`` pairs, each set excused for a url EQUAL to its address and
    #: for no other (lane build-jobs2, 2026-11-26, APPLICATION-SETTINGS-WRITE).
    #: The settings writer's second admitted page lives at
    #: ``/jobs/application-settings/``, which carries ``/jobs/application`` --
    #: the first commit's fence against applying -- and a spec-wide excusal of
    #: that word would follow the action to any address its pattern ever
    #: admits. Keyed by the address, it cannot. Empty for every other action.
    exempt_substrings_at: tuple[tuple[str, frozenset[str]], ...] = ()


# ---------------------------------------------------------------------------
# THE AI GENERATIONS' SHARED WORDS (lane build31, 2026-11-29, the boundary
# change). Four specs below -- one per feature -- carry these; what differs is
# the feature, its label and its rows, which ``ai_generation_write`` holds.
# ---------------------------------------------------------------------------

_GENERATION_REVERSIBILITY = (
    "STILL-UNKNOWN whether a generation leaves anything he can see or remove"
)
_GENERATION_EVIDENCE = (
    "NOT MEASURED: no generation has been fired or watched. Under "
    "AI-GENERATION-FIRST-FIRE-IS-MEASURED the first fire per feature is its "
    "capture; whether LinkedIn keeps a conversation in his history, and whether "
    "a generation spends a metered allowance, are that capture's to say."
)
_GENERATION_REVERSIBLE_BY = (
    "NOT this server: nothing it builds removes a generation. Whether LinkedIn "
    "offers a way -- deleting a guide conversation, say -- is unmeasured."
)
_GENERATION_RESIDUE = (
    "The text is returned to you once, in the receipt, and kept nowhere by this "
    "server. UNMEASURED: whether LinkedIn keeps the generation, whether it counts "
    "against a Premium allowance (no capture draws a counter; the quota words are "
    "searched for and reported, never assumed), and whether the composed address "
    "starts a generation at all -- the reopener of AI-GENERATION-BUILT-AS-A-WRITE."
)
_GENERATION_PROCEDURE = (
    "The first fire, ONCE, inside a live session whose GO names this feature and "
    "its target (AI-GENERATION-FIRST-FIRE-IS-MEASURED): its text-free skeleton is "
    "the capture, and the census cell records what it showed."
)
_GENERATION_UNVERIFIABLE = Unverifiable(
    surface_that_would_confirm=(
        "wherever LinkedIn keeps a generation once it is drawn -- a guide "
        "conversation in his history, or the overlay drawing it again -- which no "
        "capture shows"
    ),
    why_it_cannot=(
        "no capture shows a generation at all, so no reader knows where one is "
        "kept; the fire's own measurement reads the overlay it opened, which is "
        "the receipt, not a second surface"
    ),
    what_he_must_do=(
        "Read the receipt: generated, the text and the skeleton are what the "
        "overlay drew within the bound. To see whether LinkedIn kept it, open the "
        "posting's AI guide, or your profile's Enhance, yourself."
    ),
)
_POSTING_GENERATION_NOTE = (
    "This act starts from the feature's own control drawn on the posting, for "
    "this posting, with no limit-reached phrase in its section. A posting that "
    "draws no such control, draws it only for another posting, or shows a limit "
    "phrase there is not acted on: nothing is loaded and no generation is asked for."
)


def _posting_generation_source(label: str) -> str:
    """Where a posting feature's state is read, in the gate's own words."""
    return (
        "the posting /jobs/view/<id>/, read by this gate: its guide-overlay "
        f"anchors, one carrying LinkedIn's own label '{label}' as its query and "
        "naming THIS posting, and the quota words in that anchor's section. The "
        "anchor's address is NOT used: the act loads the address composed from "
        "your job id and LinkedIn's words (measured on the tracked hydrated "
        "posting capture, its posting urn planted back)."
    )


#: The complete set of writes this server may ever perform without a new,
#: deliberate edit here. Three, all chosen for being REVERSIBLE.
#:
#: Cut by the operator on 2026-08-23 after review, and the reasoning is kept
#: because an omission that does not explain itself reads as an oversight:
#: apply, connect and message/InMail were removed from the round as the three
#: least reversible actions, none of them measured, on the least
#: automation-tolerant platform in the family, on his only account. They return
#: only with reversibility measured rather than assumed.
#: The ``state_from`` of a delete whose capture has not landed (lane deletes33,
#: 2026-11-29): it names NO live read, so :func:`observe` would refuse it with
#: nothing loaded -- and :func:`capture_pending_gate` answers before observe is
#: ever asked. See :data:`CAPTURE_PENDING`.
CAPTURE_PENDING_STATE_FROM = "capture_pending"

SANCTIONED_WRITES: dict[str, WriteSpec] = {
    "linkedin_save_job": WriteSpec(
        action="save_job",
        tool_name="linkedin_save_job",
        url_template="https://www.linkedin.com/jobs/view/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/jobs/view/(\d{6,})/$"),
        exempt_substring=None,
        summary="Bookmark one job posting on LinkedIn.",
        from_state="not_saved",
        to_state="saved",
        target_kind="job_id",
        state_from="saved_list",
        direction_source=(
            "linkedin_saved_jobs, which reads /jobs-tracker/?stage=saved. The "
            "direction for save comes from the LIST rather than from the "
            "button. That began as a necessity -- the save control's ON state "
            "had never been observed, so the button could not answer -- and "
            "since 2026-08-30 it is a CHOICE: the ON label is measured, and "
            "the list is still the right source because membership of the "
            "list is what a save changes, while the button reports what a "
            "click would do. The list read is corroborated -- it reports "
            "LinkedIn's own per-tab count and its empty state, and raises "
            "rather than returning [] when the two disagree. "
            "IT WAS MEASURED FAILING THAT WAY ON 2026-08-30 -- the Saved "
            "tab's rows drew and the harvest returned none, so this direction "
            "source reported 'unknown' and the gate refused -- AND IT WAS "
            "FIXED ON 2026-08-31. Both dates, rather than the present tense "
            "this sentence carried for four days after it stopped being "
            "true: nothing in this gate re-measures its own prose."
        ),
        reversibility="reversible by unsaving the same posting",
        reversibility_measured=True,
        reversibility_class="REVERSIBLE",
        reversibility_evidence=(
            "MEASURED 2026-08-23 by observation, not by experiment. His own "
            "saved-jobs surface renders an Unsave control in the bulk-action "
            "bar of /jobs-tracker/?stage=saved, and that control is ABSENT "
            "from ?stage=applied -- so it is bound to the saved stage rather "
            "than being page furniture that appears everywhere. LinkedIn "
            "offers the inverse action on the same surface that holds the "
            "thing."
        ),
        reversible_by=(
            "this server: linkedin_unsave_job is sanctioned alongside this "
            "one AND performable since 2026-08-30, so the undo is inside the "
            "same boundary rather than promised by it. "
            "THE CAVEAT THAT USED TO CLOSE THIS FIELD IS DISCHARGED, and it "
            "is quoted rather than deleted: \"the undo's own preview reads "
            "the Saved tab for its direction, and that read is currently "
            "failing, so the undo may have to be done by hand until it is "
            "fixed.\" MEASURED FAILING 2026-08-30, FIXED 2026-08-31 -- the "
            "harvest was subtracting a duplicate innerText it had never "
            "carried, and rows hidden with visibility:hidden were what broke "
            "the block walk. The dates are here because a present-tense "
            "\"currently failing\" is a claim NOTHING IN THIS GATE "
            "RE-MEASURES: it was true for one day and printed for four."
        ),
        residue=(
            "STILL-UNKNOWN: whether re-saving restores the original saved "
            "DATE, and therefore the list's order. Reversible in membership "
            "is not reversible in ordering, and only a round trip settles the "
            "second. Nothing readable distinguishes them."
        ),
        reversibility_procedure=(
            "save one posting, then call linkedin_saved_jobs and confirm it "
            "appears; unsave it and confirm it leaves. Both directions read "
            "through an EXISTING read tool, so the measurement needs no new "
            "surface -- only a supervised round trip the harness currently "
            "refuses to allow. That round trip is what would settle the "
            "ordering residue above; it is not needed for the verdict."
        ),
    ),
    "linkedin_unsave_job": WriteSpec(
        action="unsave_job",
        tool_name="linkedin_unsave_job",
        url_template="https://www.linkedin.com/jobs/view/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/jobs/view/(\d{6,})/$"),
        exempt_substring=None,
        summary="Remove one job posting from your saved list.",
        from_state="saved",
        to_state="not_saved",
        target_kind="job_id",
        state_from="saved_list",
        direction_source="linkedin_saved_jobs, exactly as for save_job",
        reversibility="reversible by saving the same posting again",
        reversibility_measured=True,
        reversibility_class="REVERSIBLE",
        reversibility_evidence=(
            "MEASURED 2026-08-23. The state an unsave returns the posting to "
            "is the state in which the posting page renders "
            'aria-label=\"Save the job\" -- present on every posting captured '
            "at both hydration states, including the live one loaded that day. "
            "The inverse control is not merely offered somewhere; it is on the "
            "posting itself."
        ),
        reversible_by=(
            "this server: linkedin_save_job is sanctioned and performable."
        ),
        residue=(
            "the same ordering question as save_job. The second residue this "
            "field used to carry is DISCHARGED: it read 'the ON state of the "
            "save control has never been seen', and on 2026-08-30 it was "
            "seen -- once by the write path on his first save, then three "
            "times by a read-only route that costs no write. So moving the "
            "direction off the list and onto the button is no longer an "
            "unmeasured step. It is simply not the right question to ask a "
            "button, which is why the list read stays."
        ),
        reversibility_procedure=(
            "the same round trip as save_job, driven in the other order. Note "
            "the asymmetry worth measuring: re-saving restores the bookmark "
            "but NOT its original saved-date, so 'reversible' may be true of "
            "the list and false of its ordering."
        ),
    ),
    "linkedin_unfollow_company": WriteSpec(
        action="unfollow_company",
        tool_name="linkedin_unfollow_company",
        # NO ``{target}`` IN THE URL, and that is not an oversight. This action
        # is performed on a LIST, and the list has one address; the target
        # selects a ROW within it. ``str.format`` ignores an unused keyword, so
        # ``assert_write_url`` rebuilds this constant from the grant exactly as
        # it rebuilds an interpolated one, and the target is enforced instead
        # at the only place it can be -- the row the click is anchored to.
        url_template="https://www.linkedin.com/mynetwork/network-manager/company/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/mynetwork/network-manager/company/$"
        ),
        exempt_substring=None,
        summary="Stop following one company Page.",
        from_state="following",
        to_state="not_following",
        target_kind="company_id",
        state_from="followed_pages",
        direction_source=(
            "linkedin_followed_companies, which reads LinkedIn's Manage Pages "
            "list at /mynetwork/network-manager/company/. The direction is "
            "read off the SAME page the click lands on, at no extra page load "
            "-- the ideal shape, and the second action in this design to have "
            "it. The reading is reconciled against LinkedIn's own stated total "
            "and answers 'unknown' rather than 'not following' whenever the "
            "rendered rows are a fraction of that total, which on this surface "
            "is the usual case."
        ),
        reversibility="reversible by following the company again",
        reversibility_measured=True,
        reversibility_class="REVERSIBLE",
        reversibility_evidence=(
            "MEASURED 2026-08-24 by observation. LinkedIn writes the inverse "
            'action into this control\'s own accessible name -- "Click to stop '
            'following <Page>" -- across 80 rows in five independent captures '
            "at both hydration states. The undo direction is corroborated on a "
            "second surface: a company he does NOT follow renders "
            'aria-label="Follow" on its job postings, which is the state an '
            "unfollow returns him to."
        ),
        reversible_by=(
            "HIM, by hand, in LinkedIn's own interface. NOT this server -- "
            "and the REASON changed on 2026-08-30 without the answer "
            "changing. This field used to say linkedin_follow_company \"is "
            "sanctioned but is not performed\". It IS performed, since that "
            "day, and the verdict stands on the better ground stated inside "
            "that action's own reversible_by: A RE-FOLLOW CANNOT BE AIMED AT "
            "WHAT AN UNFOLLOW REMOVED. This surface addresses rows by NUMERIC "
            "COMPANY ID; linkedin_follow_company acts from a JOB POSTING, "
            "which names its employer by SLUG; and nothing resolves one to "
            "the other -- a census of every capture in this repo found zero "
            "postings carrying a numeric id and zero Manage-Pages rows "
            "carrying a slug. So the pair is still deliberately ASYMMETRIC "
            "and neither half pretends the other covers it: this server can "
            "stop a follow, and cannot point a follow back at the one it "
            "stopped. Read that before reading the word 'reversible' above."
        ),
        residue=(
            "STILL-UNKNOWN, and unmeasurable by reading: whether the company "
            "is told. A Page's admin sees a follower count, so the number "
            "moves; nothing on any readable surface reports whether an "
            "individual departure is surfaced to anyone. Second, smaller: "
            "LinkedIn may or may not restore the original follow DATE on a "
            "re-follow, and nothing distinguishes that from a fresh one."
        ),
        reversibility_procedure=(
            "SETTLED 2026-08-24 by reading rather than by a round trip: the "
            "control names its own inverse. What a supervised round trip would "
            "add is only the residue above, which no read can reach."
        ),
    ),
    "linkedin_apply_job": WriteSpec(
        action="apply_job",
        tool_name="linkedin_apply_job",
        # ADDRESSED FROM 2026-08-25, and the address is the POSTING page
        # rather than the apply url. That is not a workaround; it is what the
        # measurement showed. Navigating to
        # /jobs/view/<id>/apply/?openSDUIApplyFlow=true LANDS BACK ON
        # /jobs/view/<id>/ with the flow drawn as a modal over the posting --
        # so the posting page IS the apply surface. This is why apply needs no
        # new allowlist entry and no shortening of any denylist: the four
        # frozen denylists are byte-identical across this change.
        #
        # WHAT THIS COMMENT USED TO SAY, kept because the reversal is the
        # point: "NEVER LOADED ... thirteen job captures contain the apply
        # CONTROL and not one contains what appears after it is activated."
        # True when written, false now. The flow was captured on 2026-08-24:
        # 2 forms, 1 file input, 1 dialog, 43 buttons, and one enabled
        # "Submit application" with no Next beside it.
        url_template="https://www.linkedin.com/jobs/view/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/jobs/view/(\d{6,})/$"),
        exempt_substring=None,
        summary="Submit an application to one job posting.",
        from_state="linkedin_apply",
        to_state="applied",
        # THE VERIFICATION'S "it did not happen" ANSWER. See the field's own
        # comment: a tracker read cannot report ``linkedin_apply``, so without
        # this every apply that did NOT submit reported "unknown" -- on the
        # one action where "unknown" is unresolvable by retrying.
        not_performed_state="not_applied",
        target_kind="job_id",
        state_from="apply_control",
        wrong_state_note=(
            "This is not a toggle and the danger is not that it would do the "
            "opposite. THE OFF-SITE ROUTE IS NOT THIS SERVER'S TO PERFORM: the "
            "application would be filled in and submitted on a third party's "
            "applicant-tracking system, on their domain, under their terms, "
            "with their fields -- and this server has no business driving a "
            "form it has never seen on a site it was not built for. An "
            "'unknown' route is refused for the plainer reason that nobody "
            "could say where the application would go."
        ),
        direction_source=(
            "linkedin_job_detail's apply_path, read off the SAME posting page "
            "the action would act on, at no extra page load. LinkedIn draws "
            "the apply control as an ANCHOR, so its destination is readable "
            "before anything is activated -- which is why the route can be "
            "identified without touching it. Two routes have been measured: "
            'aria-label="LinkedIn Apply to this job" pointing at the posting\'s '
            'own apply url, and aria-label="Apply on company website" wrapping '
            "a third-party ATS in LinkedIn's outbound interstitial. Neither "
            "the label nor the href classifies alone; both must agree."
        ),
        reversibility="STILL-UNKNOWN whether an application can be withdrawn",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED, and it cannot be measured by reading on this "
            "account. The surface that would show a withdraw affordance is his "
            "applied list, and that list is EMPTY -- both captures of "
            "/jobs-tracker/?stage=applied read a count of zero with no job "
            "rows at all. The absence of a withdraw control in an empty list "
            "is not evidence about anything. What IS certain is narrower and "
            "is stated in reversible_by."
        ),
        reversible_by=(
            "NOBODY -- and since 2026-09-24 the ground is LinkedIn's, not this "
            "server's. This field used to say \"Withdrawing is in "
            "PERMANENTLY_FORBIDDEN ('destruction is not a write this design "
            "covers, at any confirm level')\"; that entry was retired by "
            "OUTWARD-CLASSES-BUILT-BEHIND-GRANTS, which builds withdrawing his "
            "own items behind the grant. What stands is LinkedIn's own Help "
            "Center (a512388), quoted in _audit/_census/jobs.md: 'You cannot "
            "edit or withdraw an application once submitted through "
            "LinkedIn.' So outward_classes records withdraw_application as "
            "BLOCKED, not a LinkedIn capability, and an application this "
            "server sends is one nobody can take back."
        ),
        residue=(
            "IRREVERSIBLE IN AUDIENCE, and that half is certain even though "
            "the state half is not. An application is READ BY A HUMAN at the "
            "employer, usually within a day. Withdrawing it later -- if "
            "LinkedIn even permits it -- removes a row from a list; it does "
            "not un-read what a recruiter has already read, and it does not "
            "un-send the notification that told them it arrived. There is no "
            "readable surface anywhere that reports whether it was seen."
        ),
        irreversible=True,
        reversibility_procedure=(
            "LINKEDIN OFFERS NO WITHDRAW OF AN APPLICATION SUBMITTED THROUGH "
            "IT, and it says so itself: its Help Center (a512388, quoted in "
            "_audit/_census/jobs.md) reads 'You cannot edit or withdraw an "
            "application once submitted through LinkedIn.' This field used to "
            "open \"NOBODY HAS ESTABLISHED THAT LINKEDIN OFFERS A WITHDRAW AT "
            "ALL ... It might. It has not been measured\" and proposed "
            "settling it on an applied row of /jobs-tracker/?stage=applied, "
            "which needed an application to exist first. LinkedIn's own "
            "documentation settles it without one, so there is no control to "
            "look for and nothing to build (outward_classes "
            "withdraw_application, BLOCKED). "
            "THE FLOW ITSELF IS NO LONGER A GAP, and this sentence used to "
            "say the opposite -- 'no capture in this repo shows the LinkedIn "
            "apply form at all'. It was captured on 2026-08-24 by "
            "scripts/_probe_apply_flow.py, which reaches the flow by "
            "NAVIGATION rather than by a click and contains no mutating "
            "call: 2 forms, 1 file input, 1 dialog, 43 buttons, and one "
            "enabled 'Submit application' with no Next beside it. That same "
            "run also metered LinkedIn's own tracker before and after and "
            "saw NO counter move, which contradicted the expectation that "
            "opening a flow creates a draft -- read as 'nothing COUNTED "
            "changed' on one posting, not as proof that nothing was created."
        ),
    ),
    "linkedin_follow_company": WriteSpec(
        action="follow_company",
        tool_name="linkedin_follow_company",
        url_template="https://www.linkedin.com/jobs/view/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/jobs/view/(\d{6,})/$"),
        exempt_substring=None,
        summary=(
            "Follow the company that posted one job, from the posting page "
            "itself."
        ),
        from_state="not_following",
        to_state="following",
        target_kind="job_id",
        state_from="posting_page",
        direction_source=(
            "linkedin_job_detail's company_follow_state, read off the SAME "
            "page the action would be performed on, at no extra page load. "
            'The control is aria-label=\"Follow\" when not following and '
            'aria-label=\"Following\" when following -- measured 2026-08-23 '
            "on his live account by loading a posting from a company he "
            "already follows. The class attributes of the two states are "
            "BYTE-IDENTICAL and aria-pressed appears nowhere on the page, so "
            "the accessible name is the whole of the signal. "
            "linkedin_followed_companies reads the same fact standalone, but "
            "it is the weaker source: LinkedIn renders 20 rows under a "
            "heading saying 58, so it answers 'unknown' more often than it "
            "answers 'no'."
        ),
        reversibility="reversible by unfollowing",
        reversibility_measured=True,
        reversibility_class="REVERSIBLE",
        reversibility_evidence=(
            "MEASURED 2026-08-23 on THREE independent surfaces, and it is the "
            "strongest evidence of the four because LinkedIn writes the "
            "inverse action into the control's own accessible name: "
            '\"Click to stop following <Page>\" on Manage Pages, '
            '\"Following, click to unfollow <Name>\" in the profile Interests '
            'list, and \"Following\" on the job posting. The undo affordance '
            "is not somewhere else in the product; it is the same button."
        ),
        reversible_by=(
            "HIM, by hand, in LinkedIn's own interface. NOT this server -- and "
            "the reason changed on 2026-08-24 without the answer changing. An "
            "unfollow IS sanctioned and performable now, so the old reason "
            "('nothing here can unfollow') is gone. The new one is that the "
            "undo CANNOT BE AIMED at what a follow creates: a posting names "
            "its employer by slug, the unfollow surface addresses rows by "
            "numeric company id, and nothing resolves one to the other. Read "
            "that before reading the word 'reversible' above; see the residue "
            "below for the measurement."
        ),
        residue=(
            "STILL-UNKNOWN, and unmeasurable by reading: WHO SAW IT. A follow "
            "can surface in his network's feed, so the data is restorable and "
            "the impression is not. Nothing on any readable surface reports "
            "whether it was shown to anyone. "
            "SECOND, AND IT IS WHAT HE IS ACCEPTING WHEN HE CONFIRMS ONE: THE "
            "UNDO CANNOT BE AIMED. This clause used to read \"AND IT IS WHY "
            "THIS ACTION IS STILL NOT PERFORMED\", and it went false on "
            "2026-08-30 when follow_company entered PERFORMABLE -- the "
            "blocker was NOT lifted, the action shipped with it open, and a "
            "residue that describes itself as the reason for a refusal is "
            "unreadable once the refusal is gone. "
            "A posting identifies its employer by SLUG "
            "(/company/<slug>/); the unfollow surface identifies rows by "
            "NUMERIC ID (/company/<digits>/); and a census of every capture in "
            "this repo on 2026-08-24 found zero postings carrying a numeric id "
            "and zero Manage-Pages rows carrying a slug, with no in-page "
            "resolution between them anywhere. THIRD: even given the id, "
            "Manage Pages renders 20 rows of a stated 58 with no pagination "
            "control of any kind in five captures, so roughly two thirds of "
            "the list cannot be reached in one page load. A follow performed "
            "here could therefore be one this server cannot point its own "
            "unfollow at."
        ),
        reversibility_procedure=(
            "SETTLED 2026-08-23, and it was settled by a read rather than the "
            "round trip this line used to demand. What remains open is only "
            "the residue above, which no read can reach: a follow that has "
            "already appeared in somebody's feed cannot be un-appeared, and "
            "no supervised round trip would show that either."
        ),
    ),
    # THE FOLLOW FROM THE PAGE ITSELF, 2026-09-23 (census row ``N 47``), and
    # the first follow in this design whose undo is AIMABLE BY CONSTRUCTION.
    #
    # ``follow_company`` acts from a posting, which names its employer by
    # SLUG, while ``unfollow_company`` acts on Manage Pages rows addressed by
    # NUMERIC id -- the asymmetry both specs above spend paragraphs on. This
    # action is addressed by the SAME numeric id the unfollow is, so a follow
    # made here is one ``linkedin_unfollow_company`` can be pointed straight
    # back at, whenever Manage Pages draws its row.
    #
    # BUILT UNDER THE STANDING SHAPE AND NOTHING WIDER: a spec, a live read of
    # the page the click lands on, a measured anchor, a verification on a
    # DIFFERENT surface, and the same two calls behind a single-use,
    # action-bound, target-bound grant. The address was admitted on 2026-09-20
    # (``/company/<id>/`` is on the read allowlist and the write door
    # rebuilds it from the grant); no boundary moved to build this.
    "linkedin_follow_company_page": WriteSpec(
        action="follow_company_page",
        tool_name="linkedin_follow_company_page",
        # The NUMERIC form only. LinkedIn redirects it to the Page's canonical
        # address, which is a slug and may carry a name -- so the landing is
        # never compared as a url; the Page's own people-search link is what
        # ties the landed page back to this id (see _company_page_follow_verdict
        # and _assert_landed_on_target).
        url_template="https://www.linkedin.com/company/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/company/([0-9]{4,20})/$"
        ),
        exempt_substring=None,
        summary=(
            "Follow one organisation Page, from the Page itself, addressed by "
            "its numeric id."
        ),
        from_state="not_following",
        to_state="following",
        target_kind="company_id",
        state_from="company_page",
        wrong_state_note=(
            "This gate acts only from the OFF label it has measured -- "
            "'Follow ' followed by the Page's own name -- and a Page whose "
            "control reads anything else is refused rather than pressed. That "
            "includes a Page you ALREADY follow: the label LinkedIn draws on "
            "that control once a Page is followed was read live only once, as a "
            "shape (2026-10-10), and this server does not read it, so it cannot "
            "recognise it -- and pressing a follow control in its other state is "
            "how a follow becomes an unfollow."
        ),
        direction_source=(
            "the Page's OWN follow control, read off the Page root this action "
            "clicks on, at no extra page load. MEASURED 2026-09-20 on one "
            "Page-root capture: eight controls on that page open 'Follow ' and "
            "every one reads 'Follow <that Page's name>' -- one outside <main>, "
            "one in <main>, six in <aside>, where LinkedIn recommends OTHER "
            "Pages -- and MEASURED 2026-10-10, another entity's in the main "
            "column too. So the gate requires, among the controls in the main "
            "column outside every aside, exactly one whose name is 'Follow ' "
            "followed by a heading the Page prints in that same column -- as "
            "this server compares them and as the page's own engine does, the "
            "press being that engine's selector -- and requires the Page's own "
            "people-search link to name the numeric id this action was asked "
            "about. Every agreement is read on the page; none is typed here."
        ),
        reversibility="reversible by unfollowing the same Page",
        reversibility_measured=True,
        reversibility_class="REVERSIBLE",
        reversibility_evidence=(
            "MEASURED 2026-08-24 by observation, on the one surface that lists "
            "followed Pages: LinkedIn writes the inverse action into every "
            "row's own accessible name -- 'Click to stop following <Page>' -- "
            "across 80 rows in five independent captures, and "
            "linkedin_unfollow_company performs exactly that inverse, keyed by "
            "the numeric id this action is addressed by. A follow is a "
            "membership LinkedIn itself offers to reverse, on a control this "
            "server already presses."
        ),
        reversible_by=(
            "THIS SERVER, WHEN THE ROW RENDERS: linkedin_unfollow_company is "
            "addressed by the SAME numeric id this action is granted on, which "
            "makes this the first follow in the design whose undo can be aimed "
            "without a resolver. What still stands between a follow made here "
            "and that undo is COVERAGE, not identity: Manage Pages renders "
            "about twenty rows of however many he follows and offers no "
            "pagination, so a Page whose row is not drawn cannot be unfollowed "
            "here -- then it is him, by hand, in LinkedIn's own interface."
        ),
        residue=(
            "STILL-UNKNOWN, and unmeasurable by reading: WHO SAW IT. A follow "
            "can surface in his network's feed and a Page's admins see their "
            "follower count move; the data is restorable and the impression "
            "is not. SECOND: the label the Page's control wears ONCE FOLLOWED "
            "was read live only once, as a shape (2026-10-10), and is not read "
            "here, so a Page he already follows reads UNKNOWN at preview rather "
            "than 'following'. THIRD: whether Manage "
            "Pages draws a freshly followed Page among the rows it renders is "
            "unmeasured, so the verification may honestly answer UNKNOWN on a "
            "follow that landed."
        ),
        reversibility_procedure=(
            "SETTLED for the verdict by reading, 2026-08-24: every followed "
            "Page carries its own unfollow control. What a supervised round "
            "trip would add is the residue above -- the Page-root ON label and "
            "whether Manage Pages draws a fresh follow -- and neither is "
            "needed for the verdict."
        ),
    ),
    # "I'M INTERESTED", 2026-09-24 (census row ``P I14``, lane L7): privately
    # telling ONE employer's recruiters he is interested in working there,
    # pressed in the About-the-company card of one of their postings. The OFF
    # control is on record in three tracked posting captures and
    # ``linkedin_job_detail`` has reported it drawn since it shipped; nothing
    # pressed it. The verdicts live in ``company_interest``; this entry and
    # the arms below delegate to it.
    #
    # BUILT UNDER THE STANDING SHAPE AND NOTHING WIDER: the posting address is
    # the one save and follow already use, the click is ``perform``'s one
    # click, and no boundary moved. OFF BY DEFAULT and behind the same
    # single-use, action-bound, target-bound grant. Its LIVE proof is the
    # operator's to aim: the act is FOR other people (that employer's
    # recruiters), so ``OPERATOR-NAMES-THE-TARGET`` picks the posting.
    "linkedin_mark_company_interest": WriteSpec(
        action="mark_company_interest",
        tool_name="linkedin_mark_company_interest",
        url_template="https://www.linkedin.com/jobs/view/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/jobs/view/(\d{6,})/$"),
        exempt_substring=None,
        summary=(
            "Privately tell the recruiters at one posting's employer that you "
            "are interested in working there, from the posting itself."
        ),
        from_state="not_signalled",
        to_state="interest_signalled",
        target_kind="job_id",
        state_from="posting_interest",
        direction_source=(
            "the posting's own About-the-company card, read off the page this "
            "action clicks on, at no extra page load. MEASURED on three tracked "
            "posting captures: the card draws one plain button whose only name "
            "is its text, 'I<apostrophe>m interested' (U+2019), under the "
            "heading 'Interested in working with us in the future?' beside "
            "LinkedIn's Help article a1380509. The gate requires the card to "
            "open by naming the posting's own employer and exactly one control "
            "in it to wear that label."
        ),
        wrong_state_note=(
            "This gate acts only from the OFF label it has measured. A card "
            "whose interest section draws any other control is refused, not "
            "pressed: that is the shape an interest you ALREADY signalled "
            "would take, and the label LinkedIn draws then has never been "
            "captured -- so this server cannot recognise it, and pressing it "
            "could withdraw the interest instead."
        ),
        reversibility="STILL-UNKNOWN whether this server can take it back",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. LinkedIn's Help article for the feature (a1380509, "
            "cited by census row J 86) describes removing an interest, and "
            "census row P I15 is that removal -- but the control it would "
            "press is the ON-state control, which no capture holds."
        ),
        reversible_by=(
            "HIM, by hand, in LinkedIn's own interface, for now. Census row "
            "P I15 is the removal; it waits on the label this action's first "
            "supervised press will draw."
        ),
        residue=(
            "WHO SAW IT. The signal is for that employer's recruiters, and a "
            "removal later takes it off their list; it does not un-show it to "
            "anyone who already looked. SECOND: whether ONE press completes the "
            "act is unmeasured -- LinkedIn may ask for a further step, and this "
            "server takes none; the fresh render after the press says whether "
            "the interest landed. THIRD: an employer he has already signalled "
            "reads UNKNOWN at preview, not 'signalled'."
        ),
        spends=(
            "one of the interest signals LinkedIn allows at a time -- census "
            "row J 86 quotes its Help article as 'max 50, expires 1 year'. "
            "Not measured here."
        ),
        reversibility_procedure=(
            "One supervised press on a posting HE names: the receipt's "
            "after-press reading and the fresh render record the label the "
            "section's control wears once signalled, which is the anchor the "
            "removal (P I15) needs and the only evidence that a removal exists "
            "on this surface at all."
        ),
    ),
    # LEAVING ONE GROUP, 2026-09-27 (census rows ``M C63`` and ``N 64``, one
    # capability counted twice; lane L8, whose child wrote it on 2026-09-24
    # and whose lead landed it three days later). Specified field by field on
    # 2026-09-05 (``_audit/2026-09-05-leave-group-writespec.md``) and built
    # now under ``OUTWARD-CLASSES-BUILT-BEHIND-GRANTS``: withdrawing one of HIS
    # OWN items is built behind the single-use grant, off by default, and fired
    # only at a group he names by numeric id in that call. The selectors and
    # verdicts live in ``group_leave``; this entry and the arms below delegate.
    #
    # THE ADDRESS IS A CONSTANT, the admitted ``/groups/`` root, so the id
    # never enters a navigation -- ``PAGE-MAY-VETO-NEVER-SUPPLY`` by
    # construction. The page can refuse the id (it is not one of his rows);
    # it cannot supply one. And the group's NAME is read nowhere: it is in the
    # disclosure's own label, which no selector here names.
    #
    # NAMED ``withdraw_from_group``, NOT ``leave_group`` AS THE 2026-09-05 SPEC
    # PROPOSED: a sanctioned write's tool name must carry a write verb
    # (``readonly.name_implies_write``; ``tests/test_writes.py``'s naming
    # law), and "leave" is not one. Adding it to ``readonly.WRITE_VERBS`` was
    # measured and refused: the whole word appears in six READ tools'
    # descriptions, which the docstring check would then read as write claims.
    # "withdraw" is on the list and is the ruling's own verb for this class.
    "linkedin_withdraw_from_group": WriteSpec(
        action="withdraw_from_group",
        tool_name="linkedin_withdraw_from_group",
        url_template=group_leave.GROUPS_URL,
        url_pattern=re.compile(r"^https://www\.linkedin\.com/groups/$"),
        exempt_substring=None,
        summary=(
            "Leave one LinkedIn group you belong to, named by its numeric id."
        ),
        from_state=group_leave.MEMBER,
        to_state=group_leave.NOT_MEMBER,
        target_kind="group_id",
        state_from="groups_memberships",
        direction_source=(
            "the Groups page itself, /groups/ -- the page this action clicks "
            "on, at one page load. MEASURED 2026-09-05 by "
            "scripts/_probe_groups_menu.py, which opened all five per-row "
            "menus and pressed nothing inside them: 'Leave this group' is on "
            "the menu of every membership row and on no suggestion row. The "
            "row is found FROM THE CONTROL: from each button declaring "
            "aria-expanded, the first ancestor holding a numeric group anchor "
            "is its row, and the gate requires exactly one such disclosure "
            "whose row carries the numeric id you named and no other id. The "
            "group's name is in that button's label and is never read."
        ),
        wrong_state_note=(
            "A row that is not one of your memberships draws no leave control "
            "at all. Aiming this action at one does not join it; it aims at a "
            "control that is not there -- so a group that does not read as a "
            "membership is refused, never pressed."
        ),
        reversibility="STILL-UNKNOWN whether a group left can be rejoined",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. Nobody has left a group through this server or "
            "watched LinkedIn complete a leave, and nothing here joins a group, "
            "so no rejoin has ever been observed. What IS measured is "
            "narrower: the wave that read the Groups root observed no "
            "entry-rule or privacy marker on any row, so nothing on the page "
            "this action acts on says which of his groups are open and which "
            "need a manager's approval (groups-surface, 2026-09-05)."
        ),
        reversible_by=(
            "NOT through this server: no join write is built (census M C61 is "
            "GAP). Rejoining a group that requires approval needs a MANAGER to "
            "act, and an unlisted group may not be findable again without a "
            "link you still hold (census N 175) -- so treat leaving as "
            "irreversible."
        ),
        residue=(
            "WHAT PRESSING 'Leave this group' DOES IS UNMEASURED: LinkedIn may "
            "leave at once or open a confirmation. This server presses nothing "
            "past that item -- a dialog left open is counted, reported and "
            "discarded by the fresh render that decides whether the leave "
            "landed. SECOND: whether the group's managers are told is "
            "unreadable here. THIRD: what becomes of your own posts and "
            "comments inside the group is unmeasured."
        ),
        irreversible=True,
        reversibility_procedure=(
            "Read the TARGET group's entry rule BEFORE the act. /groups/<id>/ "
            "IS on the read allowlist (readonly, admitted 2026-09-19, "
            "[0-9]{1,20}) and linkedin_group_page opens it -- but that reader "
            "reports anchor-class counts only and reads no join or privacy "
            "control, so the entry rule is still unread by this server. Until "
            "a name-free reader of that control exists, open the group's own "
            "page yourself before confirming: an open group can be rejoined by "
            "joining; one that requires approval cannot be without a manager."
        ),
    ),
    # LANE BUILD-NET2, 2026-11-26: ONE PENDING INVITATION HE NAMES, ANSWERED ON
    # HIS OWN INVITATION MANAGER -- accept it (census ``N 15``), ignore it
    # (``N 16``), or withdraw one he sent (``N 10``). The selectors, readings
    # and verdicts live in ``invitation_acts``; these three entries and the
    # arms below delegate, as ``withdraw_from_group`` delegates to
    # ``group_leave``. Each address is one of the two CONSTANTS
    # ``invitation_manager`` admits (lane A, READ-PAST-AN-ACT-SUBSTRING), whose
    # one forbidden substring, ``invitation``, is the one each excuses -- by
    # equality, at the write door. The member is the caller's PROFILE LINK,
    # compared in the page against the row's own member links and never a
    # name (PEOPLE-DATA-MITIGATIONS item 6); the page may only refuse it.
    # MEASURED on live session 11's two tabs (loads 14 and 15), with
    # LinkedIn's words put back by keyed shape. What each press DRAWS is in no
    # capture: a dialog is counted and never answered, and a fresh render of
    # the same tab decides.
    "linkedin_accept_invitation_to_connect": WriteSpec(
        action="accept_invitation_to_connect",
        tool_name="linkedin_accept_invitation_to_connect",
        url_template=invitation_acts.RECEIVED_URL,
        url_pattern=re.compile(r"^https://www\.linkedin\.com/mynetwork/invitation-manager/$"),
        exempt_substring="invitation",
        summary=(
            "Accept one pending invitation to connect, from the member you name "
            "by profile link, on your invitation manager."
        ),
        from_state=invitation_acts.PENDING,
        to_state=invitation_acts.NOT_PENDING,
        target_kind="invitation_profile",
        state_from="invitation_manager",
        direction_source=(
            "your invitation manager's received tab, /mynetwork/invitation-manager/ "
            "-- the page this action presses on, at one page load. MEASURED on "
            "live session 11 (load 14): each pending invitation is a list item "
            "holding exactly two buttons whose whole words are 'Ignore' and "
            "'Accept', and a member's holds one line ending with LinkedIn's "
            "'wants to connect', the member's link inside it. The gate requires "
            "exactly ONE such row whose member links all name the profile you "
            "linked, compared in the page and returned as a count; no name, "
            "label or link crosses into this server."
        ),
        wrong_state_note=(
            "Not a toggle. No row carrying the member you linked means the "
            "invitation is answered already, sits below the first render (all "
            "this reads), was sent as something other than an invitation to "
            "connect, or the link names somebody else -- so nothing is pressed."
        ),
        reversibility="STILL-UNKNOWN whether an accepted connection is removed cleanly",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. The census reads the act REV in part -- a connection "
            "can be removed afterwards -- but nobody has accepted an invitation "
            "through this server or removed a connection through it, and the "
            "inviter is told of an acceptance either way."
        ),
        reversible_by=(
            "NOT through this server: removing a connection (census N 29, under "
            "RELATION-REMOVALS-BUILT-BEHIND-GRANTS) waits on its own capture of "
            "the connections list's row menu. By hand he can remove the "
            "connection in LinkedIn's own interface; the acceptance the inviter "
            "was told of is not recalled."
        ),
        residue=(
            "WHAT PRESSING 'Accept' DRAWS IS UNMEASURED: LinkedIn may accept at "
            "once, or draw a further step. This server presses nothing past the "
            "Accept -- a dialog left open is counted, reported and discarded by "
            "the fresh render that decides. AN ACCEPT IS AN ACT TOWARD A REAL "
            "PERSON: the inviter is told, and the two of you become first-degree "
            "connections. Loading the received tab clears its pending-invitation "
            "badge, the read's own cost (RECEIVED-BADGE-IS-THE-READS-COST), and "
            "the act loads it twice more (the press, the fresh render)."
        ),
        irreversible=True,
        reversibility_procedure=(
            "One supervised accept of an invitation HE NAMES by the inviter's "
            "profile link: the receipt's after-press reading records what the "
            "press drew, the fresh render reads the row gone, and "
            "linkedin_connections re-read shows the inviter among his "
            "connections (the write-class census's proof for N 15)."
        ),
    ),
    "linkedin_ignore_invitation_to_connect": WriteSpec(
        action="ignore_invitation_to_connect",
        tool_name="linkedin_ignore_invitation_to_connect",
        url_template=invitation_acts.RECEIVED_URL,
        url_pattern=re.compile(r"^https://www\.linkedin\.com/mynetwork/invitation-manager/$"),
        exempt_substring="invitation",
        summary=(
            "Ignore one pending invitation to connect, from the member you name "
            "by profile link, on your invitation manager."
        ),
        from_state=invitation_acts.PENDING,
        to_state=invitation_acts.NOT_PENDING,
        target_kind="invitation_profile",
        state_from="invitation_manager",
        direction_source=(
            "the same received tab and the same row as "
            "linkedin_accept_invitation_to_connect, read the same way: exactly "
            "ONE invitation row whose member links all name the profile you "
            "linked, its 'Ignore' button drawn once. MEASURED on live session "
            "11 (load 14)."
        ),
        wrong_state_note=(
            "Not a toggle. No row carrying the member you linked means the "
            "invitation is answered already, sits below the first render, or the "
            "link names somebody else -- so nothing is pressed."
        ),
        reversibility="STILL-UNKNOWN: LinkedIn draws no inverse of an ignore on any capture",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. No capture holds the page after an Ignore, and no "
            "surface this server reads lists ignored invitations."
        ),
        reversible_by=(
            "NOBODY known: no undo of an ignore is drawn anywhere this server "
            "has read. The member may invite him again; this server never asks "
            "them to."
        ),
        residue=(
            "WHAT PRESSING 'Ignore' DRAWS IS UNMEASURED -- whether it offers the "
            "report census row N 17 names, a confirmation, or nothing. This "
            "server presses nothing past the Ignore: a dialog left open is "
            "counted, reported and discarded by the fresh render that decides. "
            "Whether the member can tell is unmeasured. The received tab's "
            "pending badge is cleared by the load (RECEIVED-BADGE-IS-THE-READS-COST)."
        ),
        irreversible=True,
        reversibility_procedure=(
            "One supervised ignore of an invitation HE NAMES: the after-press "
            "reading records what the press drew (and whether a report step "
            "opened, for N 17), and the fresh render reads the row gone."
        ),
    ),
    "linkedin_withdraw_invitation": WriteSpec(
        action="withdraw_invitation",
        tool_name="linkedin_withdraw_invitation",
        url_template=invitation_acts.SENT_URL,
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/mynetwork/invitation-manager/sent/$"
        ),
        exempt_substring="invitation",
        summary=(
            "Withdraw one pending invitation you sent, to the member you name by "
            "profile link, from your invitation manager's Sent tab."
        ),
        from_state=invitation_acts.PENDING,
        to_state=invitation_acts.NOT_PENDING,
        target_kind="invitation_profile",
        state_from="invitation_manager",
        direction_source=(
            "your invitation manager's Sent tab, "
            "/mynetwork/invitation-manager/sent/ -- the page this action presses "
            "on, at one page load. MEASURED on live session 11 (load 15): each "
            "pending invitation is a list item holding exactly one link whose "
            "whole word is 'Withdraw' beside the member's link. The gate requires "
            "exactly ONE such row whose member links all name the profile you "
            "linked, compared in the page."
        ),
        wrong_state_note=(
            "Not a toggle. No row carrying the member you linked means the "
            "invitation was answered or withdrawn already, sits below the first "
            "render, or the link names somebody else -- so nothing is pressed."
        ),
        reversibility=(
            "STILL-UNKNOWN here; by LinkedIn's own account a new invitation to "
            "the same member is refused for up to three weeks"
        ),
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED here. LinkedIn's Help Center (a568295, quoted in "
            "_audit/_census/network.md s8.5): 'You won't be able to send a new "
            "invitation to the same member for up to three weeks.'"
        ),
        reversible_by=(
            "NOBODY: a withdrawn invitation is re-sent only as a new invitation, "
            "which LinkedIn refuses for up to three weeks (Help Center a568295); "
            "outward_classes' withdraw_invitation record."
        ),
        residue=(
            "THE FIRST PRESS IS EXPECTED TO STOP AT A CONFIRMATION. LinkedIn "
            "documents one (a568295: Withdraw, then Withdraw again in a pop-up); "
            "no capture holds it, and this server presses NOTHING in any dialog "
            "(J-19-BUILT-BEHIND-THE-GRANT: refusing until its confirm dialog is "
            "captured). The after-press reading counts the pop-up's buttons by a "
            "closed list of words and the fresh render decides -- so a first "
            "supervised withdraw is expected to find the invitation still "
            "pending, and its receipt is the pop-up's capture. If no pop-up is "
            "drawn, the one "
            "press withdraws: the act he ordered. The Withdraw control is a LINK "
            "whose address is the site root; a press that navigates is recorded "
            "as the address having moved. The Sent tab load's effect on the "
            "pending-invitation badge is unmeasured for this write."
        ),
        irreversible=True,
        reversibility_procedure=(
            "One supervised withdraw of an invitation HE NAMES for withdrawal: the "
            "after-press reading is the confirmation's capture, and the confirm "
            "press is built on it in a later change. Nothing past the Withdraw "
            "link is pressed before then."
        ),
    ),
    # LANE BUILD-NET2, 2026-11-26: ONE FEED ITEM HE NAMES MARKED "NOT
    # INTERESTED" (census ``N 154``; ``N 153`` rides it), from the item's own
    # control menu on its PERMALINK -- the urn he names IS the address, the aim
    # lane B2 found missing on /feed/. Under HIS-OWN-CURATION-NOT-OUTWARD. The
    # selectors and verdicts live in ``feed_curation``; this entry and the
    # arms below delegate. MEASURED on live session 11's permalink of a
    # member's post (load 29), the menu's words put back by keyed shape. Two
    # presses through the one click site -- the trigger, then the item, the
    # second appended only by a gate that finds it in the menu the pressed
    # trigger owns -- and the verification is IN PLACE, because the undo
    # LinkedIn draws is drawn once.
    "linkedin_mark_not_interested": WriteSpec(
        action="mark_not_interested",
        tool_name="linkedin_mark_not_interested",
        url_template=feed_curation.URL_TEMPLATE,
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/feed/update/urn:li:[A-Za-z]+:[0-9]+/$"
        ),
        exempt_substring=None,
        summary=(
            "Mark one feed item you name by its urn 'Not interested', from that "
            "item's own control menu on its permalink."
        ),
        from_state=feed_curation.SHOWN,
        to_state=feed_curation.HIDDEN,
        target_kind="item_urn",
        state_from="feed_item_menu",
        direction_source=(
            "the item's own permalink, /feed/update/<the urn you name>/ -- the "
            "page this action presses on, at one page load. MEASURED on live "
            "session 11 (load 29): one control-menu trigger in the page's main, "
            "found by LinkedIn's fixed 'Open control menu' prefix (the rest of "
            "its label names the author and is never read); pressed, it owns, "
            "by id, a portal whose menu draws 'Not interested' as one of seven "
            "items. The gate requires exactly one such trigger, closed."
        ),
        wrong_state_note=(
            "Not a toggle. A permalink drawing no control menu, or more than "
            "one, or one already open, is not the item you named in the state "
            "this act starts from -- so nothing is pressed."
        ),
        reversibility="STILL-UNKNOWN whether the undo LinkedIn draws restores the item",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. No capture holds the page after 'Not interested'; the "
            "undo LinkedIn is expected to draw in the item's place has never "
            "been seen."
        ),
        reversible_by=(
            "LinkedIn's own Undo, drawn once in the item's place right after the "
            "press -- by him, by hand, while it is drawn; this act does not "
            "press it. linkedin_mark_not_interested_and_undo presses it, inside "
            "its own act, right after its own hide (lane deletes33's Round T). "
            "After that, NOT through this server."
        ),
        residue=(
            "WHAT PRESSING 'Not interested' DRAWS IS UNMEASURED: the undo's word "
            "is DERIVED ('Undo'), and whether LinkedIn hides an item on its own "
            "permalink at all is unseen. The verification reads the page IN "
            "PLACE, AND AS A CHANGE (FEED-CURATION-RECEIPT-NEEDS-A-CHANGE): a NEW "
            "Undo in the page's main, beside the item, against the count the "
            "gate took just before the press, is the act's only proof; an Undo "
            "already there counts for nothing. The menu still open with its item "
            "and nothing changed is not landed; anything else is unverified -- "
            "never 'not done'. A dialog is counted and "
            "never answered. What the mark changes in his feed's ranking is "
            "LinkedIn's. HIS-OWN-CURATION-NOT-OUTWARD proves the act with its "
            "inverse; the inverse, pressing that undo, waits on the undo's "
            "capture -- the first supervised press records it."
        ),
        reversibility_procedure=(
            "One supervised press on an item HE NAMES by urn: the after-press "
            "reading records the undo LinkedIn draws, by closed words; the undo "
            "press is then built on that capture and the two proven together in "
            "one session, read back."
        ),
    ),
    # LANE MSG7, 2026-11-27: ONE FEED ITEM HE NAMES SAVED to his Saved items
    # (census ``M C36``; ``M C37`` rides it), from the item's own control menu
    # on its PERMALINK -- mark_not_interested's route and gates, on
    # SAVE-POST-UNDER-OWN-CURATION (the orchestrator, 2026-11-27; registration
    # owed at integration 7), under HIS-OWN-CURATION-NOT-OUTWARD. The selectors
    # and verdicts live in ``feed_save``; this entry and the arms below
    # delegate. MEASURED: ``Save`` is the first item of every permalink menu
    # captured (sessions 11 and 12). Two presses through the one click site --
    # the trigger, then ``Save``, the second appended only by a gate that finds
    # exactly one visible ``Save`` in the menu the pressed trigger owns -- and
    # the verification is IN PLACE.
    "linkedin_save_post": WriteSpec(
        action="save_post",
        tool_name="linkedin_save_post",
        url_template=feed_save.URL_TEMPLATE,
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/feed/update/urn:li:[A-Za-z]+:[0-9]+/$"
        ),
        exempt_substring=None,
        summary=(
            "Save one feed item you name by its urn to your Saved items, from "
            "that item's own control menu on its permalink."
        ),
        from_state=feed_save.SHOWN,
        to_state=feed_save.SAVED,
        target_kind="item_urn",
        state_from="feed_item_save_menu",
        direction_source=(
            "the item's own permalink, /feed/update/<the urn you name>/ -- the "
            "page this action presses on, at one page load. MEASURED on live "
            "sessions 11 (load 29) and 12 (loads 17 and 39): one control-menu "
            "trigger in the page's main, found by LinkedIn's fixed 'Open control "
            "menu' prefix (the rest of its label names the author and is never "
            "read); pressed, it owns, by id, a portal whose menu draws 'Save' as "
            "the first of seven items. The gate requires exactly one such "
            "trigger, closed."
        ),
        wrong_state_note=(
            "Not readable closed: the permalink draws no save state, so an item "
            "already saved is refused AFTER the trigger press -- its menu draws "
            "no 'Save' (DERIVED: 'Unsave' in its place, never captured) -- and "
            "nothing more is pressed."
        ),
        reversibility="STILL-UNKNOWN whether the item's menu draws Unsave once saved",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. No capture holds a saved item's menu or the page "
            "after 'Save'; the inverse LinkedIn is expected to draw, 'Unsave' in "
            "the item's own menu, has never been seen."
        ),
        reversible_by=(
            "linkedin_unsave_post (census M C37, lane deletes33's Round T), which "
            "presses LinkedIn's own 'Unsave' in the same item's menu -- a word "
            "DERIVED, never captured, so it presses only when that menu draws it "
            "whole, once; or LinkedIn's Unsave on his Saved items list, by him, "
            "by hand."
        ),
        residue=(
            "WHAT PRESSING 'Save' DRAWS IS UNMEASURED: the confirmation's word is "
            "DERIVED ('saved'), never captured. The verification reads the page "
            "IN PLACE, AND AS A CHANGE (SAVE-RECEIPT-NEEDS-A-CHANGE): saved only "
            "when more visible live regions carry the word than the gate counted "
            "just before the press, or when the item's own menu draws 'Unsave' "
            "where it drew 'Save'; a region already there counts for nothing. "
            "The menu still open with 'Save' and nothing changed is not landed; "
            "anything else is unverified -- never 'not saved'. A dialog is counted "
            "and never answered. HIS-OWN-CURATION-NOT-OUTWARD proves the act with "
            "its inverse, and the inverse rides the first supervised fire "
            "(SAVE-POST-UNDER-OWN-CURATION: save, read the drawn Unsave, unsave)."
        ),
        reversibility_procedure=(
            "One supervised press on an item HE NAMES by urn, attended, in "
            "session 14: the after-press reading records what LinkedIn draws, "
            "by counts; the item's menu re-opened shows whether 'Unsave' is "
            "drawn; the unsave is then built on that capture and the two proven "
            "together in one session, read back on his Saved items list."
        ),
    ),
    # LANE DELETES33'S ROUND T, T1, 2026-11-30: ONE FEED ITEM HE NAMES UNSAVED
    # (census ``M C37``), from the item's own control menu on its PERMALINK --
    # save_post's inverse, its route and gates, on SAVE-POST-UNDER-OWN-CURATION
    # ("M C37 rides M C36's first live fire: save, read the drawn Unsave,
    # unsave") under HIS-OWN-CURATION-NOT-OUTWARD. The selectors and verdicts
    # live in ``feed_unsave``; this entry and the arms below delegate. The
    # PRESSED WORD, 'Unsave', is DERIVED: no capture holds a saved item's menu,
    # so the second press is appended only by a gate that finds exactly one
    # visible 'Unsave', whole, in the menu the pressed trigger owns; any other
    # menu -- an unsaved item's, which draws the MEASURED 'Save' -- is pressed
    # no further than its trigger. The closed permalink draws no save state,
    # so the preview reads the same closed item save_post's does, by the same
    # state_from; the verification is IN PLACE, read as a CHANGE.
    "linkedin_unsave_post": WriteSpec(
        action="unsave_post",
        tool_name="linkedin_unsave_post",
        url_template=feed_unsave.URL_TEMPLATE,
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/feed/update/urn:li:[A-Za-z]+:[0-9]+/$"
        ),
        exempt_substring=None,
        summary=(
            "Unsave one feed item you name by its urn from your Saved items, from "
            "that item's own control menu on its permalink."
        ),
        from_state=feed_unsave.SHOWN,
        to_state=feed_unsave.UNSAVED,
        target_kind="item_urn",
        state_from="feed_item_save_menu",
        direction_source=(
            "the item's own permalink, /feed/update/<the urn you name>/ -- the "
            "page this action presses on, at one page load, read as "
            "linkedin_save_post reads it: one control-menu trigger in the page's "
            "main, found by LinkedIn's fixed 'Open control menu' prefix (the rest "
            "of its label names the author and is never read), required exactly "
            "once, closed. Whether the item is SAVED is not drawn closed: the "
            "menu the pressed trigger owns decides it."
        ),
        wrong_state_note=(
            "Not readable closed: an item that is not saved is refused AFTER the "
            "trigger press -- its menu draws the MEASURED 'Save', never 'Unsave' "
            "-- and nothing more is pressed."
        ),
        reversibility="STILL-UNKNOWN whether the item's menu draws Save again once unsaved",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. No capture holds a saved item's menu, the 'Unsave' this "
            "act presses, or the page after it; the inverse, linkedin_save_post, "
            "is built on the measured 'Save' and has never fired either."
        ),
        reversible_by=(
            "linkedin_save_post on the same item (census M C36), which presses the "
            "item's MEASURED 'Save' once the menu draws it again; or LinkedIn's "
            "Save on the item, by him, by hand."
        ),
        residue=(
            "WHAT A SAVED ITEM'S MENU DRAWS, AND WHAT PRESSING 'Unsave' DRAWS, ARE "
            "UNMEASURED: the pressed word is DERIVED ('Unsave'), and so is the "
            "confirmation's ('unsaved'). The verification reads the page IN "
            "PLACE, AND AS A CHANGE (SAVE-RECEIPT-NEEDS-A-CHANGE's shape): unsaved "
            "only when more visible live regions carry the word than the gate "
            "counted just before the press, or when the item's own menu draws "
            "'Save' where it drew 'Unsave'; a region already there counts for "
            "nothing. The menu still open with 'Unsave' and nothing changed is "
            "not landed; anything else is unverified -- never 'not unsaved'. A "
            "dialog is counted and never answered. HIS-OWN-CURATION-NOT-OUTWARD "
            "proves it with its inverse in the same session, read back."
        ),
        reversibility_procedure=(
            "One supervised round trip on an item HE NAMES by urn, attended, in "
            "one session (SAVE-POST-UNDER-OWN-CURATION): an item already saved -- "
            "his Saved items list read first -- unsaved by this act and re-saved "
            "by linkedin_save_post, inverse first; or, with none saved, saved by "
            "linkedin_save_post and unsaved here. Each press's after-press "
            "reading records what LinkedIn drew, by counts, and the saved list "
            "is read back."
        ),
    ),
    # LANE DELETES33'S ROUND T, T2, 2026-11-30: ONE FEED ITEM HE NAMES MARKED
    # 'Not interested' AND UNDONE IN THE SAME ACT (census ``N 154``'s round
    # trip), on the item's own PERMALINK -- mark_not_interested's route and
    # first two gates, unchanged, then a THIRD press, 'Undo', the hide page's
    # NEXT STEP: LinkedIn draws the undo only on the hidden card, right after
    # the hide, so a separate tool's fresh load could never reach it. Under
    # HIS-OWN-CURATION-NOT-OUTWARD. The selectors and verdicts live in
    # ``feed_hide_undo`` (and ``feed_curation``, unchanged); this entry and the
    # arms below delegate. The undo's word is DERIVED ('Undo'): it is pressed
    # only when the hide drew exactly one NEW visible one in the page's main.
    # THE RESIDUAL IS ACCEPTED by the team lead's Round T note: an undo not
    # found leaves the hide standing -- one post hidden from his own feed,
    # private and minor -- and the receipt says so, never success.
    "linkedin_mark_not_interested_and_undo": WriteSpec(
        action="mark_not_interested_and_undo",
        tool_name="linkedin_mark_not_interested_and_undo",
        url_template=feed_hide_undo.URL_TEMPLATE,
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/feed/update/urn:li:[A-Za-z]+:[0-9]+/$"
        ),
        exempt_substring=None,
        summary=(
            "Mark one feed item you name by its urn 'Not interested' and undo it "
            "at once, on that item's own permalink: the hide, then the undo "
            "LinkedIn draws in its place."
        ),
        from_state=feed_hide_undo.SHOWN,
        to_state=feed_hide_undo.RESTORED,
        target_kind="item_urn",
        state_from="feed_item_menu",
        direction_source=(
            "the item's own permalink, /feed/update/<the urn you name>/ -- the "
            "page this action presses on, at one page load, read as "
            "linkedin_mark_not_interested reads it: one control-menu trigger in "
            "the page's main, found by LinkedIn's fixed 'Open control menu' "
            "prefix (the rest of its label names the author and is never read), "
            "required exactly once, closed."
        ),
        wrong_state_note=(
            "Not a toggle. A permalink drawing no control menu, or more than one, "
            "or one already open, is not the item you named in the state this act "
            "starts from -- so nothing is pressed."
        ),
        reversibility=(
            "SELF-REVERSING BY DESIGN: the act is the hide and its undo; whether "
            "the undo restores the item is STILL-UNKNOWN"
        ),
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. No capture holds the page after 'Not interested', the "
            "undo LinkedIn is expected to draw in the item's place, or the page "
            "after that undo is pressed."
        ),
        reversible_by=(
            "itself: its third press is LinkedIn's own Undo, pressed right after "
            "the hide, on the same page. If that undo is not found or does not "
            "land, the hide stands (the ACCEPTED residual): then LinkedIn's Undo "
            "by him, by hand, while it is drawn; after that, NOT through this "
            "server."
        ),
        residue=(
            "WHAT PRESSING 'Not interested' DRAWS, AND WHAT PRESSING ITS UNDO "
            "DRAWS, ARE UNMEASURED: the undo's word is DERIVED ('Undo'), pressed "
            "only when the gate before the hide counted no undo in the page's "
            "main and the hide drew exactly one there; restored only when that "
            "undo is gone and the item's one control-menu trigger is drawn again, "
            "closed. THE RESIDUAL, ACCEPTED by the team lead's Round T note: an "
            "undo not found, refused or unlanded leaves the hide standing -- one "
            "post hidden from his own feed, private and minor -- and the receipt "
            "reports it as such (hide_stands, or unverified with the residual "
            "named), never as success. A dialog is counted and never answered. "
            "What the mark and its undo change in his feed's ranking is "
            "LinkedIn's."
        ),
        reversibility_procedure=(
            "One supervised fire on a company Page's post HE NAMES by urn, "
            "attended: the after-hide reading records the undo LinkedIn draws, "
            "by counts, the undo is pressed on it, and the after-undo reading "
            "records the restore. A restored reading proves the hide through its "
            "undo, the proof HIS-OWN-CURATION-NOT-OUTWARD asks of "
            "linkedin_mark_not_interested."
        ),
    ),
    "linkedin_set_open_to_work": WriteSpec(
        action="set_open_to_work",
        tool_name="linkedin_set_open_to_work",
        # NEVER LOADED. The state is read off the profile topcard, which is on
        # the read allowlist; the EDITOR is a modal opened from that card and
        # no capture of it exists at any hydration state. So there is no url
        # here, and assert_write_url refuses this action outright. Specced
        # rather than left out, because the previous pass left it unspecced and
        # the omission read as an oversight instead of as a missing capture.
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Change who your Open To Work signal is shared with, or turn it "
            "off."
        ),
        from_state=None,
        to_state=None,
        target_kind="self",
        state_from="profile_topcard",
        direction_source=(
            "linkedin_my_profile's open_to_work, read off the profile topcard "
            "at no extra page load. LinkedIn prints the CURRENT AUDIENCE "
            "verbatim next to the label -- 'Open to work <dot> Recruiters "
            "only' -- and it does so at BOTH hydration states, confirmed "
            "against the frozen topcard fixtures and again live on "
            "2026-08-23. So the gate never has to describe the state he is in; "
            "it can quote it."
        ),
        reversibility="reversible: the setting can be changed back or turned off",
        reversibility_measured=True,
        reversibility_class="REVERSIBLE",
        reversibility_evidence=(
            "MEASURED 2026-08-23: the current setting is readable before a "
            "change and would be readable after, off the same card, at both "
            "hydration states -- which is what makes a change checkable at "
            "all. "
            "CORRECTION, 2026-08-24, AND THE OLD SENTENCE IS QUOTED SO THE "
            "MISTAKE IS LEGIBLE. This field used to end: \"The control that "
            "edits it sits on that card and is present in both frozen renders "
            "as aria-label=\\\"Open to\\\".\" THAT WAS FALSE. A census of all "
            "five profile captures measured the \"Open to\" button's menu "
            "resolving to exactly three items -- Hiring, Providing services, "
            "Finding volunteer opportunities -- and NONE of them is the "
            "audience editor; the entry LinkedIn would have used is absent "
            "precisely BECAUSE the setting is already on. The real entry point "
            "is a control whose accessible name is \"Edit\", on the "
            "open-to-work card itself, and it is pinned in both frozen renders "
            "-- so the evidence survives, attached to the right control. A "
            "capture attempt that had started from \"Open to\" would have "
            "failed silently, which is what a gate printing an unverified "
            "evidence line buys."
        ),
        reversible_by=(
            "HIM, in LinkedIn's own interface. Not this server: the editor's "
            "surface has never been loaded, so nothing here can reach it in "
            "either direction."
        ),
        residue=(
            "IRREVERSIBLE IN AUDIENCE, and this is the field that matters "
            "more than the verdict. Switching to All LinkedIn members draws a "
            "green #OpenToWork frame on the photo that a current employer and his "
            "colleagues can see. Taking it down later removes the frame; it "
            "does not un-see it. Second gap: only ONE of the three states has "
            "ever been observed on this account -- 'Recruiters only'. Neither "
            "the all-members state nor the off state has been seen, so the "
            "reader recognises the audience string it has met and refuses to "
            "interpret one it has not."
        ),
        audiences={
            "recruiters only": (
                "visible only to recruiters using LinkedIn Recruiter. No "
                "badge is drawn on your photo. YOUR CURRENT EMPLOYER DOES NOT "
                "SEE IT -- though LinkedIn itself declines to guarantee that "
                "recruiters at your own company are excluded, so this is "
                "quieter rather than secret."
            ),
            "all linkedin members": (
                "PUBLIC. A green #OpenToWork frame is drawn on your profile "
                "photo and everyone who can see your profile can see it, "
                "INCLUDING A CURRENT EMPLOYER AND COLLEAGUES. If you are "
                "job-hunting while employed, this is the one setting in this "
                "whole design an employer can read."
            ),
            "off": (
                "no signal is shared with anyone, and recruiters filtering "
                "for open-to-work candidates stop finding you."
            ),
        },
        reversibility_procedure=(
            "SETTLED for the setting on 2026-08-23 by reading the profile "
            "card. What is NOT settled and cannot be: whether the badge was "
            "seen while it was up. What would have to be measured before this "
            "action could ever be performed is the SURFACE -- the editor has "
            "never been loaded, so there is no url, no anchor, and no capture "
            "of the audience control at any hydration state. "
            "THE ABSENCE OF A URL IS NOW A MEASUREMENT RATHER THAN AN "
            "ADMISSION, taken 2026-08-24: 237 distinct urls and 37 payload "
            "paths were enumerated across all five profile captures and ZERO "
            "reach an open-to-work editor, a job-preferences page or a "
            "career-interests page; the strings 'opentowork' and "
            "'open-to-work' occur zero times anywhere. The editor is not "
            "url-addressed AT ALL -- its screens are addressed by an internal "
            "screen id, and its entry control fires a request whose own name "
            "is saveAndFetchNextStep. So the one click that would first REVEAL "
            "the editor is also the first click that could CHANGE it, which is "
            "why no capture of it may be taken except with him watching."
        ),
    ),
    # -----------------------------------------------------------------
    # THE SEVEN ADDED 2026-08-30, on the standing ruling that whatever is
    # technically possible should be achieved. Each is SANCTIONED -- it may
    # hold a spec, render a gate and refuse in its own words -- and NONE is
    # in PERFORMABLE. That is not a soft version of building them. A spec is
    # what makes an action expressible at all: without one there is no
    # target normalisation, no live read, no reversibility verdict and no
    # place for a refusal to be written down, which is the state all seven
    # were in this morning and is why the server's own instructions said
    # they did not exist.
    #
    # EVERY ONE PERFORMS A REAL LIVE READ. Not a stored sentence: the
    # preview loads a page that is ALREADY on the read allowlist, counts the
    # controls that bear on the capability, and refuses with what it just
    # saw. No boundary was widened to build these -- the four frozen
    # denylists are byte-identical across this change, and that is checkable
    # rather than asserted.
    #
    # WHY NONE OF THEM CARRIES A ``url_template``. Every one of the seven
    # would act on an address that ``readonly._FORBIDDEN_URL_SUBSTRINGS``
    # refuses, or on a control nobody has photographed, or both. ``mint``
    # refuses a grant at ISSUE for a spec with no url, so these cannot hold
    # a confirm token at all -- the operator reads a WARNING rather than an
    # offer, which is exactly what ``set_open_to_work`` has done since
    # August. The blockers are itemised per action in ``_NINE_REFUSALS``.
    #
    # SUCCESSOR, 2026-09-05, appended rather than substituted because the
    # paragraph above is TRUE OF THE DAY IT DESCRIBES and only its last
    # sentence has been overtaken. ALL SEVEN HAVE SINCE SHIPPED, every one
    # of them carries a ``url_template`` now, and ``_NINE_REFUSALS``
    # ITEMISES NOTHING -- it is empty, and ``tests/test_writes.py`` asserts
    # that it is. A reader who follows that sentence reaches an empty dict.
    #
    # TWO WAVES DID FOLLOW IT, which is why this is a correction and not a
    # tidy-up. Both were filing census rows whose SURFACE NOBODY HAS OPENED
    # -- the job-alerts, premium-apply, tracker-menu, job-card-menu and
    # found-a-job rows -- and both read the table's two blocker shapes (NO
    # CONTROL, NO SURFACE) as an invitation to file such a row here at no
    # cost, since a full spec cannot name a surface nobody has photographed.
    #
    # IT IS NOT THAT DOOR, AND THE PRECONDITION WAS NOWHERE IN WRITING:
    # ``_refuse_unperformable`` takes a ``WriteSpec``, ``spec_for_action``
    # raises for an unregistered action, so A KEY FOR AN ACTION WITH NO SPEC
    # IS UNREACHABLE. This table is the home for a SANCTIONED action that
    # cannot perform -- registration is the cost and the table does not
    # avoid it. ``tests/test_the_refusal_table_needs_a_spec.py`` asserts the
    # precondition with both plants, because the check is vacuous over an
    # empty table and a vacuous check is how three siblings stopped running.
    "linkedin_publish_post": WriteSpec(
        action="publish_post",
        tool_name="linkedin_publish_post",
        # THE SHAREBOX, and the url carries NO ``{target}`` -- his text is the
        # target here, and text never enters a navigation. Measured on three
        # settle-agreeing readings of 31 controls, the third carrying the
        # census's own "consistent" verdict.
        #
        # THE ARTICLE ROUTE IS DELIBERATELY NOT USED. /article/new/ is on the
        # allowlist too and is WORSE measured: its publish control comes back
        # <redacted>, blanked as a singleton, so that route has no measured
        # anchor where this one does. Two routes was never a requirement.
        url_template="https://www.linkedin.com/preload/sharebox/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/preload/sharebox/$"
        ),
        exempt_substring=None,
        summary="Publish a post to your LinkedIn feed, under your own name.",
        from_state="composer_present",
        to_state="post_published",
        target_kind="post_text",
        state_from="feed_composer",
        # RULING 1, 2026-09-01. This one is UNRELIABLE rather than absent, and
        # the declaration says which -- a surface that answers on some
        # readings and not others is not a verification, and calling it one is
        # the apply_job defect wearing better clothes.
        unverifiable=Unverifiable(
            surface_that_would_confirm=(
                "your own activity rail, which lists what you have posted and "
                "is the only surface that would show a new post exists"
            ),
            why_it_cannot=(
                "that rail RENDERS INTERMITTENTLY and this server has the "
                "measurements: 233 controls with LinkedIn's own "
                "isSelfProfile=true assertion on one reading, and 67 controls "
                "with no redirect on another, in the same session minutes "
                "apart. A check that answers nothing on some readings it can "
                "take is not a verification, and shipping one as though it "
                "were is exactly the defect apply_job carried until "
                "2026-08-31. THE SCHEDULED-POSTS SURFACE WOULD HAVE FIXED "
                "THIS and does not exist for this server: measured 2026-09-01 "
                "on a settle-CONFIRMED composer render, the whole page draws "
                "seven links and none reaches a scheduled or posted list -- "
                "'Schedule post' is a BUTTON opening a modal, and a modal is "
                "not an address"
            ),
            what_he_must_do=(
                "open your profile and look at your recent activity. If the "
                "post is there it published; this server cannot tell you "
                "reliably either way"
            ),
        ),
        direction_source=(
            "linkedin_surface_census(feed), taken live by this gate. It reads "
            "three things off the feed and none of them from memory: how many "
            "controls named 'Start a post' are drawn, how many contenteditable "
            "nodes exist, and whether the two url-addressed publish routes are "
            "present. MEASURED 2026-08-30: one composer control, ZERO "
            "contenteditable, and both routes present as real anchors -- "
            "'Write article' pointing at /article/new/ and 'Create a post' at "
            "/preload/sharebox/. The zero is the load-bearing number: the "
            "editor is inside a modal and has never been seen."
        ),
        wrong_state_note=(
            "This is not a toggle and the danger is not the opposite action. "
            "If the composer control is not on the feed, the page either did "
            "not hydrate or LinkedIn has moved it -- and in both cases the "
            "honest answer is that nothing here knows where a post would go."
        ),
        reversibility="STILL-UNKNOWN whether a published post can be deleted",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED as a reversal, and the half that was unmeasured has "
            "moved. Each post draws an overflow control that renders "
            "aria-expanded='false', and this field used to say \"Its ITEMS "
            "have never been read\". On 2026-09-23 and 2026-09-24 the live "
            "lane opened that menu on his own post's permalink "
            "(linkedin_server/share_link.py): its items include 'delete post' "
            "and 'edit post', which are absent on another member's item. So "
            "LinkedIn draws a delete on his own post. What pressing it draws "
            "-- a confirmation, or the deletion itself -- has never been "
            "observed, and this server has deleted nothing."
        ),
        reversible_by=(
            "NOT YET through this server; by hand, he can. This field used to "
            "say \"NOBODY, through this server. Deleting is in "
            "PERMANENTLY_FORBIDDEN\"; that entry was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), and deleting his own post "
            "is a class built behind the grant -- outward_classes records "
            "delete_own_post as NEEDS-CAPTURE, because the step after "
            "'delete post' has never been captured. Until that is built, "
            "nobody takes a post down through this server. And a deletion "
            "removes the post, not what its audience has already read."
        ),
        residue=(
            "IRREVERSIBLE IN AUDIENCE, and this half is certain even though "
            "the state half is not. A post is BROADCAST: his profile reports "
            "275 followers and LinkedIn's own analytics on that page show "
            "past posts reaching 103, 308 and 1,284 impressions. Deleting a "
            "post -- if it can be deleted -- removes a row; it does not "
            "un-read what several hundred people have already read, and it "
            "does not recall the notification that told them it existed. "
            "SECOND, AND IT IS THE ONE A JOB HUNT SHOULD WEIGH: a post is the "
            "one artefact here a CURRENT EMPLOYER sees without looking."
        ),
        irreversible=True,
        reversibility_procedure=(
            "The first half is DONE: the live lane opened the control menu on "
            "his own post's permalink (linkedin_server/share_link.py) and read "
            "'delete post' in it, so a delete affordance exists. This field "
            "used to end \"It has not been taken because this wave performed "
            "nothing\". What remains is what pressing 'delete post' draws -- "
            "capture C6 in _audit/2026-09-24-lane-l8-outward-classes.md, "
            "taken only on a post he names for deletion (outward_classes "
            "delete_own_post, NEEDS-CAPTURE)."
        ),
    ),
    "linkedin_comment_on_item": WriteSpec(
        action="comment_on_item",
        tool_name="linkedin_comment_on_item",
        # THE ITEM PERMALINK. The target is composite -- item AND text -- and
        # only the ITEM half reaches this url, because every site that formats
        # it goes through ``url_target_of``. His prose never enters a
        # navigation.
        #
        # THAT SENTENCE WAS FALSE FROM 2026-09-01 TO 2026-09-05 and it is the
        # most load-bearing false claim this spec carried. It read "because
        # assert_write_url formats the SUBJECT"; assert_write_url formatted
        # ``grant.target``, the CANONICAL string, so the address it rebuilt
        # was ".../feed/update/<urn> :: <his comment>/" -- which the pattern
        # two lines below then refused. MEASURED: perform raised "fails its
        # own pattern" with ZERO navigations, and the confirm block printed
        # that string as ``where.url``. The spec described the behaviour it
        # needed rather than the behaviour it had, and nothing compared the
        # two, because this action has never been fired.
        url_template="https://www.linkedin.com/feed/update/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/feed/update/"
            r"urn:li:[A-Za-z]+:[0-9]+/$"
        ),
        exempt_substring=None,
        summary=(
            "Publish a comment under one feed item, under your own name."
        ),
        from_state="comment_control_present",
        to_state="comment_published",
        target_kind="item_and_text",
        # THE PAGE THE FILL LANDS ON, since 2026-09-05. It was "feed_item" --
        # which loads /feed/ -- from 2026-08-30, when this action REFUSED and
        # the read existed only to put a fresh measurement inside a refusal.
        # It shipped 2026-09-01 with that unchanged, so the confirm block
        # described whatever the FEED had drawn. MEASURED over frozen worlds:
        # an item drawing a comment box and an item drawing NOTHING produced
        # byte-identical output, token issued in both.
        state_from="item_comment_box",
        # RULING 1, 2026-09-01, and this declaration carries TWO things no
        # other does: no count exists to verify against, and the ACT ITSELF
        # may leave something behind that cannot be found.
        unverifiable=Unverifiable(
            surface_that_would_confirm=(
                "the item permalink itself -- the page the comment would be "
                "posted on, which is also the page this acts on"
            ),
            why_it_cannot=(
                "NOTHING ON THAT PAGE COUNTS COMMENTS. Measured 2026-09-01: "
                "91 controls enumerated, and the complete numeric inventory "
                "is four '0' controls (one per rendered comment row, paired "
                "1:1 with four 'Reply' buttons, so per-comment and not a post "
                "total), '33 reactions 33', two impressions links, a profile "
                "viewers link and five nav badges. THE INSTRUMENT HAS ITS OWN "
                "CONTROL ON THAT READING: '33 reactions 33' is lowercase, "
                "numeric and seen exactly once -- the precise shape "
                "shape.census_redact_rare would blank if it blanked anything "
                "-- and it came through INTACT, so this is an absence on the "
                "page and not one in the reader. AND THE FALLBACK FAILS ON "
                "THE SAME CAPTURE: counting rendered comment rows is not a "
                "total, because the list sits under a 'Most relevant' control "
                "and the reader takes a first render without scrolling -- a "
                "comment posted seconds ago with no engagement has no "
                "guaranteed place in a relevance-ordered first page"
            ),
            what_he_must_do=(
                "open the post and look at the comments. Yours will be "
                "attributed to you. AND IF THIS REFUSES AFTER TYPING: a "
                "comment draft may be left in the box, and whether that draft "
                "is local to this browser or saved to your account is "
                "UNMEASURED -- 17 candidate draft-listing addresses are all "
                "refused by the read boundary, so there is no surface on "
                "which one could be found or removed. Open the post and clear "
                "the box yourself if you do not want it there"
            ),
        ),
        direction_source=(
            "THE COMMENT EDITOR ON THIS ITEM'S OWN PERMALINK -- the very "
            "control the text would be typed into, on the page it would be "
            "typed on. The gate requires EXACTLY ONE control named "
            "'Text editor for creating comment', which is the shape measured "
            "on that permalink 2026-08-31 and which every previous census of "
            "every readable surface reported as ZERO. Absent is not empty: a "
            "page drawing no editor had not arrived, and that is UNKNOWN "
            "rather than a state. "
            "UNTIL 2026-09-05 THIS READ /feed/ AND COUNTED SOMETHING ELSE. It "
            "was linkedin_surface_census(feed), counting controls NAMED "
            "'Comment' -- measured 2026-08-30 as a text-named button on "
            "/feed/ (count 3) opening an inline composer, and as an ANCHOR on "
            "his profile (count 8) pointing at /feed/update/<urn>/. Both "
            "readings are real and neither is this item: the feed's three "
            "belong to other people's posts, and the count of an affordance "
            "is not the count of an editor, which is the property the fill "
            "actually needs. The anchor remains the only place a target key "
            "has been seen, and that is what linkedin_my_activity_items is "
            "for."
        ),
        wrong_state_note=(
            "Not a toggle. A comment is added, never flipped -- so a wrong "
            "reading here does not mean the opposite would happen, it means "
            "nothing on the page tells this gate where the comment would go."
        ),
        reversibility="STILL-UNKNOWN whether a published comment can be deleted",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED as a reversal. This field used to say \"no comment's "
            "own overflow menu has been read\"; one was read on 2026-09-04 "
            "(_audit/INSTRUMENTS.md, the census-delta entry): three "
            "[role=menuitem] nodes -- 'Copy link to comment', 'Edit', "
            "'Delete'. So LinkedIn draws a delete on a comment's own menu. "
            "What pressing it draws has never been observed, and this server "
            "has deleted nothing."
        ),
        reversible_by=(
            "NOT YET through this server; by hand, he can. This field used to "
            "say \"NOBODY, through this server: deletion is permanently "
            "forbidden here\"; that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), and deleting his own "
            "comment is a class built behind the grant -- outward_classes "
            "records delete_own_comment as NEEDS-CAPTURE: what 'Delete' draws "
            "has never been captured, and aiming one comment by its id is "
            "measured on one page only. A deletion does not recall the "
            "notification the item's author received."
        ),
        residue=(
            "IRREVERSIBLE IN AUDIENCE, and worse than a post's in one "
            "specific way: A COMMENT SITS UNDER SOMEBODY ELSE'S ITEM. It is "
            "published to that item's audience rather than to his followers, "
            "it notifies the author, and it stays attached to their content. "
            "Deleting it later -- if that is even possible -- removes it from "
            "the thread and not from the notification the author already "
            "received."
        ),
        irreversible=True,
        reversibility_procedure=(
            "Both halves this field used to prescribe are DONE. It said \"Two "
            "things, and the first is the cheap one: open the overflow menu on "
            "one of his OWN existing comments and read its items\" -- read on "
            "2026-09-04, and it draws 'Delete' (_audit/INSTRUMENTS.md) -- and "
            "named a boundary question, whether this server may load "
            "/feed/update/<urn>/ at all, which the read allowlist answers yes. "
            "What remains is what pressing 'Delete' draws -- capture C7 in "
            "_audit/2026-09-24-lane-l8-outward-classes.md, taken only on a "
            "comment he names for deletion (outward_classes "
            "delete_own_comment, NEEDS-CAPTURE)."
        ),
    ),
    "linkedin_react_to_item": WriteSpec(
        action="react_to_item",
        tool_name="linkedin_react_to_item",
        # THE ITEM PERMALINK, admitted to the read allowlist 2026-08-31 and
        # given a write surface 2026-09-01. The pattern is the urn shape
        # dom.ACTIVITY_ITEMS_JS emits and nothing wider -- a target that is
        # not a urn cannot build a url at all.
        url_template="https://www.linkedin.com/feed/update/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/feed/update/"
            r"urn:li:[A-Za-z]+:[0-9]+/$"
        ),
        exempt_substring=None,
        summary="React to one feed item, under your own name.",
        from_state="no_reaction",
        to_state="reacted",
        target_kind="item_urn",
        # THE PAGE THE CLICK LANDS ON, since 2026-09-05. It was "feed_item"
        # -- which loads /feed/ -- from 2026-08-30, when this action REFUSED
        # and the read existed only to put a fresh measurement inside a
        # refusal. It shipped on 2026-09-01 with that unchanged, so for four
        # days the confirm block's direction came off up to eight controls on
        # OTHER PEOPLE'S posts while the click pressed the one control on this
        # item's permalink. Measured 2026-09-05: the gate offered
        # 'no_reaction -> reacted' for an item that already carried a reaction.
        state_from="item_permalink",
        direction_source=(
            "The CONTROL'S OWN ACCESSIBLE NAME, ON THIS ITEM'S OWN PERMALINK "
            "-- the page this action acts on and the control it presses. "
            "LinkedIn writes the toggle state into that name: "
            "aria-label='Reaction button state: no reaction' is the OFF "
            "state, MEASURED 2026-08-30 across eleven controls (3 on /feed/, "
            "8 on his profile) and on the permalink itself; 'Reaction button "
            "state: Like' is the ON state, MEASURED 2026-09-04 on his profile "
            "rail, 1 of 8. That is the same convention as the follow control "
            "and the unfollow row, and it is the strongest direction source "
            "in the design: the state and the button are the same object. "
            "THE GATE REQUIRES EXACTLY ONE CONTROL and reads its label live. "
            "The permalink drew ONE on 2026-08-31, where the same census read "
            "3 on the feed and 8 on his profile -- so more than one means "
            "this is not that render and pressing either would be picking by "
            "position; zero means the page had not drawn the item, which is "
            "UNKNOWN and never 'no reaction'. UNTIL 2026-09-05 THIS WAS READ "
            "ON /feed/ INSTEAD, "
            "over controls belonging to other people's posts -- a direction "
            "for the wrong page, on a toggle."
        ),
        # ADDED 2026-09-05 WITH THE DIRECTION FIX, because the fix is what
        # makes this refusal REACHABLE. While the direction came off /feed/,
        # a reacted target read 'no_reaction' and the wrong-state arm was
        # effectively dead; reading the target's own control is what turns it
        # into the sentence the operator will actually meet. It was inheriting
        # the default, which is a TOGGLE sentence -- right in kind here, since
        # this is one -- illustrated entirely with SAVING A JOB. A refusal
        # about a reaction that explains itself with an example from another
        # action is the same species of misdescription the field's own
        # docstring names on apply_job.
        wrong_state_note=(
            "A TOGGLE, so performing this from the wrong state performs its "
            "OPPOSITE: confirming a reaction on an item that already carries "
            "one would TAKE IT BACK. That is not a harmless no-op and it is "
            "not what was asked for -- and it is worse than the same mistake "
            "on a save, because the reaction it would remove is one that has "
            "already notified the author. It is refused here; the inverse is "
            "its own action since 2026-10-10, linkedin_withdraw_reaction, aimed "
            "only at a MEASURED ON name."
        ),
        reversibility="STILL-UNKNOWN whether a reaction can be taken back here",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "STILL NOT MEASURED, AND THE REASON CHANGED ON 2026-09-04. This "
            "field said 'THE ON-STATE LABEL HAS NEVER BEEN SEEN' from "
            "2026-08-30 until 2026-09-05, and by then it was false: the label "
            "was measured on 2026-09-04 off his own profile rail -- 8 "
            "controls, 7 wearing the OFF name and 1 wearing 'Reaction button "
            "state: Like'. So the toggle does rename itself, exactly as this "
            "field guessed it almost certainly would, and 'almost certainly' "
            "has become a reading. WHAT IS STILL UNMEASURED IS THE UNDO "
            "ITSELF: nobody has pressed a control wearing the ON name and "
            "read what it becomes, so whether LinkedIn takes a reaction back "
            "on this surface is observed nowhere. A label is an ANCHOR, not "
            "an outcome -- knowing where to aim is not evidence that firing "
            "there undoes anything -- and the class stays STILL-UNKNOWN on "
            "that ground rather than on the one it used to stand on."
        ),
        reversible_by=(
            "UNKNOWN, and not this server. THE SELECTOR OBJECTION IS GONE: "
            "this field said 'with the ON label unmeasured there is no "
            "selector for the inverse' until 2026-09-05, and the ON name is "
            "now measured, so an inverse IS aimable. What stands in its place "
            "is smaller and firmer -- NO INVERSE ACTION EXISTS HERE. There is "
            "no un-react spec, it is in no table, and PERFORMABLE is "
            "hand-written, so nothing in this server can be pointed at that "
            "control however well it can now be found. Building one is a "
            "decision, not a consequence of the measurement. THE DECISION WAS "
            "MADE 2026-10-10 (the orchestrator's ruling of 14:14, lane NP): "
            "linkedin_withdraw_reaction is the inverse, named on the verb the "
            "conservation law already admits, and aimed only at the two "
            "measured ON names. Whether pressing them gives the reaction back "
            "is still UNMEASURED live."
        ),
        residue=(
            "A reaction NOTIFIES THE AUTHOR and can surface in his own "
            "network's feed. Removing it later -- if that is possible -- "
            "takes back the row and not the notification, and not whatever "
            "was shown to whoever saw it. The data is restorable; the "
            "impression is not. That is the same residue the follow action "
            "carries, and it is the reason 'reversible' would be a "
            "half-truth here even once the ON label is known. "
            "AND THE THING THE VERDICT ITSELF CANNOT SETTLE, which the "
            "operator ruled on 2026-09-01 and which must be read before "
            "confirming: PRESSING THIS CONTROL APPLIES WHATEVER LINKEDIN'S "
            "DEFAULT REACTION IS, AND NOBODY HAS MEASURED WHICH ONE THAT IS. "
            "'Open reactions menu' is a SEPARATE control beside this toggle "
            "and its contents have never been opened, so whether the toggle "
            "applies a default Like immediately or opens that picker is "
            "unestablished. If it opens a picker, this gate REPORTS THAT and "
            "chooses nothing from it -- a gate that cannot say what it is "
            "about to express under his name does not get to guess. "
            "AND THE ON LABEL HAS NOW BEEN SEEN, which this sentence denied "
            "until 2026-09-05: it was measured 2026-09-04 as 'Reaction button "
            "state: Like', 1 of 8 controls on his own profile rail. The check "
            "after the click still says only that the control MOVED, because "
            "'reacted' is the only to_state this spec declares -- but the "
            "names it wears on that re-read are reported beside the verdict "
            "as newly_observed_reaction_labels, so what it moved TO is "
            "readable even where the verdict does not assert it. THE TENSION "
            "WITH THE PARAGRAPH ABOVE IS LEFT STANDING RATHER THAN RESOLVED: "
            "that same reading bears on WHICH reaction this toggle applies, "
            "and retiring a disclosure the operator ruled is his call and not "
            "this file's. "
            "AND A SECOND ON NAME, 2026-09-23/24: 'Unreact Like', on the "
            "permalink of his own post that carries a reaction, in a label "
            "family the state prefix does not match. The direction reads and "
            "the verification recognise both families since 2026-09-24; "
            "before that a reacted item read as NO control at all -- UNKNOWN, "
            "never 'reacted' -- and a reaction that landed would have been "
            "verified UNKNOWN."
        ),
        reversibility_procedure=(
            "PRESS A CONTROL WEARING THE ON NAME AND READ WHAT IT BECOMES. "
            "That is the whole of what is left, and it is a WRITE on one of "
            "his own posts, so it needs his ruling and not a wave's decision. "
            "THIS FIELD USED TO SAY SOMETHING ELSE, and the difference is the "
            "correction. It said: 'React to one item and READ THE LABEL THE "
            "CONTROL CHANGES INTO. That single string settles both halves at "
            "once -- it is the anchor for the inverse action and the evidence "
            "that an inverse exists.' THE PROCEDURE WAS PERFORMED on "
            "2026-09-03 and the label was read on 2026-09-04 -- 'Reaction "
            "button state: Like'. It settled ONE half. A label is where to "
            "aim; it is not evidence that firing there gives anything back, "
            "and the field promising both was the same over-reach it was "
            "written to prevent. Note also what the fire left behind: a "
            "reaction now sits on one of his items that this server has no "
            "action to remove. SINCE 2026-10-10 THERE IS ONE: "
            "linkedin_withdraw_reaction (lane NP, the orchestrator's ruling of "
            "14:14), aimed at the two MEASURED ON labels only. What it gives "
            "back is still UNMEASURED live -- nobody has fired it -- and the "
            "procedure is now: react to a post he names, withdraw it, and read "
            "what the toggle becomes (lane NP's record, F)."
        ),
    ),
    # THE INVERSE OF THE REACTION (lane NP, 2026-10-10; the orchestrator's
    # ruling of 14:14). NAMED ON THE VERB THE CONSERVATION LAW ALREADY ADMITS:
    # withdrawing HIS OWN reaction is "delete or withdraw one of his own items"
    # (OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), and ``_VERBS_ADMITTED_BY_RULING``
    # is NOT widened -- "unreact" stays refused by name. The same address, the
    # same permalink reading and the same strictness as ``react_to_item``; the
    # aim is the ONE toggle on the item's own permalink wearing one of the two
    # MEASURED ON labels (``dom.REACTION_MEASURED_ON_LABELS``), and nothing
    # else -- an unmeasured ON kind is never aimed at. Verified by a fresh
    # render reading the MEASURED OFF label.
    "linkedin_withdraw_reaction": WriteSpec(
        action="withdraw_reaction",
        tool_name="linkedin_withdraw_reaction",
        url_template="https://www.linkedin.com/feed/update/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/feed/update/"
            r"urn:li:[A-Za-z]+:[0-9]+/$"
        ),
        exempt_substring=None,
        summary="Withdraw your reaction from one feed item.",
        from_state="reacted",
        to_state="no_reaction",
        target_kind="item_urn",
        state_from="item_permalink",
        direction_source=(
            "The CONTROL'S OWN ACCESSIBLE NAME, ON THIS ITEM'S OWN PERMALINK "
            "-- the page this action acts on and the control it presses -- "
            "read by the same pure reader the reaction uses "
            "(dom.reaction_toggle_state). THE GATE REQUIRES EXACTLY ONE "
            "toggle, wearing exactly one of the two MEASURED ON labels: "
            "'Reaction button state: Like' (his profile rail, 2026-09-04) and "
            "'Unreact Like' (his own liked post's permalink, 2026-09-23 and "
            "2026-09-24). Any other ON name is refused as unmeasured, and an "
            "OFF toggle is the wrong state."
        ),
        wrong_state_note=(
            "A TOGGLE, so performing this from the wrong state performs its "
            "OPPOSITE: withdrawing a reaction the item does not carry would "
            "REACT, under your name, and notify the author. So it is refused "
            "unless the one toggle on the item's own permalink wears one of "
            "the two MEASURED ON labels."
        ),
        reversibility=(
            "the reaction can be put back by linkedin_react_to_item -- "
            "LinkedIn's DEFAULT reaction, which is not necessarily the kind "
            "withdrawn"
        ),
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: nobody has withdrawn a reaction through this "
            "server. The aim rests on two measured ON labels and the "
            "verification on the measured OFF label; what LinkedIn does when "
            "the ON toggle is pressed is read for the first time on the live "
            "proof (lane NP's record, F)."
        ),
        reversible_by=(
            "linkedin_react_to_item, which re-applies LinkedIn's DEFAULT "
            "reaction -- the measured ON name is 'Like' -- and not "
            "necessarily the kind that was withdrawn."
        ),
        residue=(
            "The author was notified of the original reaction. Withdrawing "
            "it takes back the row and not the notification, and not "
            "whatever was shown to whoever saw it."
        ),
        reversibility_procedure=(
            "React to a post he names (linkedin_react_to_item), withdraw it "
            "with this action, and read what the toggle becomes on a fresh "
            "render; then react again only if he wants the reaction back."
        ),
    ),
    "linkedin_update_profile_field": WriteSpec(
        action="update_profile_field",
        tool_name="linkedin_update_profile_field",
        # ADDRESSED 2026-09-02, and this spec carried NO URL AT ALL until
        # then -- which the refusal never said. It named "/edit/ is on
        # _FORBIDDEN_URL_SUBSTRINGS", a real obstacle, while omitting the
        # larger one: there was nothing to refuse, because nothing was
        # addressed. Two entries in this table were caught OVERSTATING their
        # blockers; this one UNDERSTATED, by naming the smaller of two.
        #
        # THE URL IS A CONSTANT, not a template with a target: the target of
        # this action is a FIELD AND A VALUE, not a page. So the pattern is
        # exact and anchored, on the same address the reads already use --
        # readonly._FORBIDDEN_SUBSTRING_EXEMPTIONS has held it as an equality
        # key since the editor became readable.
        #
        # ADDRESSING IS NOT PERMISSION. PERFORMABLE is a hand-written
        # frozenset and this action is not in it, so _refuse_unperformable
        # raises before any url is used. That ordering is asserted rather
        # than assumed: a NEGATIVE CONTROL in tests/test_writes.py adds this
        # action to PERFORMABLE and shows the refusal stop firing. The day
        # somebody flips that frozenset for real, it goes red and names what
        # they just turned on.
        url_template="https://www.linkedin.com/in/me/edit/intro/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/in/me/edit/intro/$"
        ),
        # THE ONE FORBIDDEN SUBSTRING THIS EXACT URL MAY CARRY. Per-substring
        # by design: a url exempted for "/edit/" that also contained
        # "/delete" is still refused by "/delete". And the exemption is
        # deliberately NARROWER than the pattern -- the slashless spelling
        # /in/me/edit/intro stays refused, the conservative direction and the
        # one already chosen for the reads.
        exempt_substring="/edit/",
        summary="Change one field on your own LinkedIn profile.",
        from_state="editor_addressed",
        to_state="field_changed",
        # WHAT PROVES IT DID NOT HAPPEN. The field still holding exactly what
        # it held before the write is the unchanged state, and unlike
        # send_message's equivalent (retired 2026-09-27) this action can ALSO
        # prove the positive:
        # the value reads back as the one that was asked for. Both arms are
        # reachable, which makes this the best-verified write here.
        not_performed_state="value_unchanged",
        target_kind="field_and_value",
        state_from="profile_editors",
        direction_source=(
            "His own profile, read live by this gate, counting the editor "
            "ANCHORS on it and the forms the page carries. MEASURED "
            "2026-08-30: three editors addressed by ordinary hrefs -- "
            "/in/<member>/edit/intro/, "
            "/in/<member>/edit/forms/summary/new/ and "
            "/in/<member>/overlay/contact-info/ -- and 2 forms where every "
            "tracked profile fixture carries 0. The gate refuses unless at "
            "least one editor anchor is actually on the page, because a "
            "profile that drew no editor is one this server cannot describe "
            "an edit to."
        ),
        wrong_state_note=(
            "Not a toggle. If no editor anchor rendered, either the page did "
            "not hydrate or LinkedIn has moved the editors again -- and the "
            "second is exactly what happened between the fixtures and the "
            "live page, which is why this reads rather than remembers."
        ),
        reversibility="STILL-UNKNOWN whether an edit made here could be undone",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED, AND THE GAP IS NARROWER THAN THIS FIELD CLAIMED "
            "UNTIL 2026-09-03. The old sentence is quoted so the mistake is "
            "legible: \"The editors have never been OPENED, so no field, no "
            "save control and no previous-value affordance has been "
            "observed.\" All three clauses were false by then. The intro "
            "editor was opened and censused on 2026-08-31 -- 23 controls "
            "inside its dialog, with LinkedIn's own self-ownership assertion "
            "-- and dom.read_self_owned_editor_values reads the CURRENT VALUE "
            "of a named control out of it, which IS the previous-value "
            "affordance and is wired into this write's own path. "
            "WHAT IS STILL UNMEASURED IS THE ACTUAL QUESTION: whether "
            "LINKEDIN offers an undo of its own -- a version history, an edit "
            "log, a revert -- has never been looked for. Reading the old "
            "value back is not LinkedIn restoring it, and putting that string "
            "back through this server is A SECOND EDIT rather than an undo: "
            "whatever the field's history records, it records both changes."
        ),
        reversible_by=(
            "HIM, by hand -- but NOT FROM MEMORY, and that is the half this "
            "field had backwards until 2026-09-03. It said the previous value "
            "was one \"nothing here records\". This server records it: perform "
            "reads the field BEFORE it types, and the result carries a "
            "'restore' block with the previous value verbatim, how it was "
            "read, and the exact linkedin_update_profile_field call that puts "
            "it back. "
            "NOT THIS SERVER, IN THE ONE SENSE THAT IS STILL TRUE: it will "
            "not RUN that call. Restoring is a write and gets its own "
            "preview, its own token and his own confirmation -- a ruling, not "
            "a missing capability. "
            "AND THE SECOND CLAUSE WAS FALSE TOO -- it read \"'/edit/' is on "
            "the read boundary's forbidden list, so it cannot reach the "
            "editor in either direction.\" The SUBSTRING is forbidden in "
            "general; THIS EXACT URL is an exemption, and it is this action's "
            "own address, which is how the editor is read at all. "
            "THE ONE CASE WHERE HAND-RESTORING IS ALL HE HAS: a "
            "'previous_value' of null means it could not be read, which is "
            "not the same as it having been empty."
        ),
        residue=(
            "HIS PROFILE IS WHAT RECRUITERS READ, and it is read continuously "
            "rather than at a moment he chooses -- his own profile reports 29 "
            "profile views. An edit that is reverted an hour later was still "
            "live for an hour. And LinkedIn notifies a network about some "
            "profile changes, which is a broadcast this server has not "
            "measured and would not control."
        ),
        reversibility_procedure=(
            "One supervised round trip: change a field, read it back on a "
            "fresh render, put the previous value back through this same "
            "action, and read it again. The two facts this sentence used to "
            "list as unmeasured are measured -- the editor renders the CURRENT "
            "value (dom.read_self_owned_editor_values reads it), and its commit "
            "control is 'Save' (2026-08-31), which this write presses since "
            "2026-09-24 -- and its address is admitted by an exact exemption. "
            "What only the round trip can show is whether LinkedIn keeps any "
            "history of the edit, which no read has looked for."
        ),
    ),
    "linkedin_update_setting": WriteSpec(
        action="update_setting",
        tool_name="linkedin_update_setting",
        # A REAL SURFACE, 2026-08-31, and it is the FIRST of the eight
        # surface-less actions to get one. Every clause of that sentence was
        # earned by a measurement rather than by a ruling alone:
        #
        # * THE PAGE LOADS AND DOES NOT REDIRECT. Six readings across two days
        #   and three builds, every one landing on this exact url and every
        #   one reporting 20 controls, 0 forms, 1 button, 16 links, 0 dialogs.
        #   That matters twice over: ``_assert_landed_on_target`` compares the
        #   whole url for a non-posting target, so a surface that redirected
        #   could not be performed on at all.
        # * THE ANCHOR IS READ, NOT GUESSED. Three inputs named through
        #   aria-labelledby, of which exactly one reports ``checked`` -- and
        #   since ``input_type`` joined the census the ROLE those inputs carry
        #   is read too, so the click selector is built from what the page
        #   says rather than from an assumed ``radio``.
        # * THERE IS NOTHING TO TYPE. This is the whole reason it is first:
        #   the click is the entire action, and ``perform`` already holds the
        #   only sanctioned click in this package. Nothing new was permitted
        #   to make it performable -- ``readonly.SANCTIONED_MUTATIONS`` is the
        #   two entries it has been since 2026-08-26.
        #
        # NO ``{target}`` IN THE TEMPLATE, deliberately. The target names a
        # setting and a value, and NEITHER belongs in a url: the page is one
        # fixed address and the destination is chosen by which control is
        # clicked on it. ``.format(target=...)`` over a string with no
        # placeholder returns it unchanged, so ``assert_write_url``'s
        # rebuild-and-compare still runs and still refuses any url a caller
        # could influence -- there is simply nothing for the target to
        # influence.
        url_template="https://www.linkedin.com/mypreferences/d/dark-mode",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/mypreferences/d/dark-mode/?$"
        ),
        exempt_substring=None,
        summary="Change one LinkedIn account setting.",
        # NOT A BINARY TOGGLE, changed 2026-08-31. Dark mode has THREE
        # destinations, so the caller names one and it cannot be derived --
        # the same shape as set_open_to_work.
        from_state=None,
        to_state=None,
        target_kind="setting_and_value",
        # MOVED OFF THE INDEX, 2026-08-31, and this is the whole of what the
        # census's new ``checked`` reading bought. It read ``settings_index``
        # until today: a page that hands out ADDRESSES and switches nothing,
        # so the "state" it produced was "this surface addresses 33 settings"
        # -- true, and not a fact about any setting's VALUE. ``_direction``
        # then refused to render, correctly, because a gate that cannot say
        # which way it moves a control is not a gate.
        state_from="setting_dark_mode",
        direction_source=(
            "The dark-mode page itself -- /mypreferences/d/dark-mode -- read "
            "live by this gate, reporting WHICH of its three radios is "
            "checked. MEASURED on six readings across two days and three "
            "builds, every one agreeing: 20 controls, ZERO forms, one button, "
            "16 links, no dialogs, no redirect, and three inputs named "
            "through aria-labelledby of which exactly one reports checked. "
            "That is read off the very control a change would move, which is "
            "the strongest direction source in this design -- and it replaced "
            "a reading of the settings INDEX, which could only ever say how "
            "many settings exist."
        ),
        wrong_state_note=(
            "Not a toggle. This setting has three destinations and the gate "
            "refuses unless exactly one radio reports checked: at zero the "
            "group drew with nothing selected, which is a page nobody has "
            "seen, and at two or more choosing between them would be choosing "
            "by position."
        ),
        # THE THREE DESTINATIONS, and the field is doing the job its docstring
        # now admits it does: it is the ENUMERATION ``_direction`` validates
        # both the origin and the destination against, and only incidentally a
        # map of audiences. Dark mode HAS no audience, and each value says so
        # rather than leaving a caller to infer it from silence.
        audiences={
            "always off": (
                "NOBODY. Dark mode is a per-account display preference: no "
                "other member can observe it, it is broadcast nowhere, and it "
                "appears in no feed and no notification."
            ),
            "always on": (
                "NOBODY, for the same reason -- this setting has no audience "
                "at all, which is why it was the one settings page admitted."
            ),
            "device settings": (
                "NOBODY. This destination defers to the operating system's "
                "own light/dark preference rather than pinning a value."
            ),
        },
        reversibility=(
            "STILL-UNKNOWN as a VERDICT, and the structure is as good as it "
            "gets short of one: the inverse of this action IS this action, "
            "with a different destination named. The three states are all "
            "measured to exist, all readable, and all reachable from each "
            "other through the same three controls on the same page."
        ),
        # STILL FALSE, AND DELIBERATELY. Nobody has performed a dark-mode
        # change and read it back, so the round trip is UNPERFORMED -- and
        # ``_reversibility_disagreement`` enforces that an unmeasured claim
        # may not wear a measured class. The structural argument above is
        # strong and it is not a measurement, and this package's whole
        # discipline is that the second does not become the first by being
        # convincing.
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "THE ROUND TRIP HAS NOT BEEN PERFORMED, which is what would make "
            "this MEASURED. What IS measured: the page renders three radios, "
            "exactly one reports checked, and this server can read which -- "
            "six agreeing readings across two days and three builds. So the "
            "state before and the state after are both readable, which is the "
            "precondition for ever measuring reversibility here and is more "
            "than follow_company has. What is NOT measured is whether "
            "LinkedIn accepts the change, whether it confirms it, and whether "
            "setting it back lands -- and none of those is knowable without "
            "performing one, which is his call and not this server's. NOTE "
            "the evidence for the FAMILY is unchanged and still governs any "
            "future ruling: the 33 addresses on that index are not one kind "
            "of thing, and two of them end the account."
        ),
        reversible_by=(
            "THIS SERVER, by calling this same tool with a different "
            "destination -- and that sentence is new on 2026-08-31. It read "
            "'NOT this server: the pages carrying the values are unreachable "
            "in either direction', which was true of every settings page when "
            "it was written and is false of THIS one now: /mypreferences/d/"
            "dark-mode is on the read allowlist and is this action's write "
            "surface. The forbidden entries it cited -- "
            "'/mypreferences/d/categories/' and '/settings/' -- are both "
            "still there and still make every OTHER setting unreachable in "
            "both directions, so the old sentence is narrowed rather than "
            "deleted."
        ),
        residue=(
            "TWO OF THE THIRTY-THREE ADDRESSES ARE ACCOUNT DESTRUCTION -- "
            "'Close and delete account' and 'Hibernate account' -- and they "
            "sit in the same url family as 'Dark mode'. That is the fact that "
            "should govern any future ruling here: a permission written for "
            "the family would carry those two with it, so a setting has to be "
            "admitted BY NAME or not at all. Separately: some settings "
            "(profile visibility, open-to-work) have an AUDIENCE, and an "
            "audience once shown is not un-shown."
        ),
        reversibility_procedure=(
            "ONE ROUND TRIP, WATCHED. Read the state, change it to one of the "
            "other two, read it back, change it back, read it again. Every "
            "one of those five steps is available now -- the page is on the "
            "read allowlist and this tool performs the change -- so what "
            "stands between this claim and a MEASURED verdict is a decision "
            "to spend one cosmetic, self-observable setting on his own "
            "account. That is his to make and nothing here will make it for "
            "him. The procedure used to read 'census one named setting page, "
            "which needs a boundary ruling first'; the ruling was made and "
            "the census was taken, so the procedure has moved on to what is "
            "actually left."
        ),
    ),
    # LANE S, 2026-10-10: THE GENERIC SETTINGS WRITER, under
    # HIS-OWN-SETTINGS-NOT-OUTWARD (``_audit/2026-09-28-rulings-build-classes.md``
    # section 2). ONE admitted settings page, ONE control on it, named by the
    # label LinkedIn draws. The registry is ``settings_writer.ADMITTED_PAGES``
    # and a page enters it only BY NAME, from a real capture of it
    # (ONE-NAMED-SETTINGS-PAGE-AT-A-TIME); every verdict about the page and the
    # control is that module's, and this spec is the door. Dark mode keeps its
    # own spec above, unchanged.
    "linkedin_set_admitted_setting": WriteSpec(
        action="set_admitted_setting",
        tool_name="linkedin_set_admitted_setting",
        # THE PAGE IS CHOSEN BY ITS NAME; ITS ADDRESS IS THE REGISTRY'S
        # CONSTANT for that name, through ``url_target_of`` -- a caller never
        # supplies an address and a page never does either. The pattern admits
        # the admitted addresses and nothing beside them.
        url_template=settings_writer.HOST_PREFIX + "{target}",
        url_pattern=settings_writer.admitted_address_pattern(),
        exempt_substring=None,
        # The admitted address lives under ``/mypreferences/d/settings/``,
        # which trips two forbidden entries; both are excused by equality, as
        # the read door's own exemption for that address excuses both.
        exempt_substrings=("/settings/", "settings"),
        # THE SECOND ADMITTED PAGE (lane build-jobs2, 2026-11-26,
        # APPLICATION-SETTINGS-WRITE), /jobs/application-settings/, also trips
        # "/jobs/application"; the registry excuses it for THAT address alone.
        exempt_substrings_at=settings_writer.write_door_excusals(),
        summary="Change ONE control on ONE admitted settings page of his own account.",
        from_state=None,
        to_state=None,
        target_kind="setting_and_value",
        state_from=settings_writer.STATE_FROM,
        direction_source=(
            "The admitted settings page itself, loaded by this gate and read "
            "through the role engine: the ONE control named exactly as "
            "admitted, as one of the values its capture drew -- a switch's "
            "checked state, the one checked radio of the group, the one "
            "selected option. Read off the very control a change would move."
        ),
        wrong_state_note=(
            "Not a toggle. The destination is named, and the gate refuses a "
            "control that cannot be read as exactly one of its values, or one "
            "that already reads the destination."
        ),
        # THE VALUES OF EVERY ADMITTED CONTROL, keyed as the generic branches
        # expect. This action's own arms in ``_direction`` and ``valid_from``
        # check the value against ITS control; this enumeration only keeps the
        # generic branches truthful if they are ever reached -- and the builder
        # REFUSES two controls sharing a value word with different meanings,
        # which a dict keyed by the bare value would overwrite in silence.
        audiences=settings_writer.audiences(),
        reversibility=(
            "STILL-UNKNOWN as a VERDICT. Structurally the inverse of this "
            "action IS this action with the value the preview read: every "
            "admitted control holds one of a closed set of values, readable "
            "before and after, on the page that sets it."
        ),
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "THE ROUND TRIP HAS NOT BEEN PERFORMED LIVE on any admitted page. "
            "What is measured: each admitted page's capture draws its switches "
            "readable -- Share profile updates one, off; Resumes and application "
            "data two, on -- and neither page draws a Save (the press stores). "
            "The live proof the ruling prescribes -- read, benign value, read "
            "back, restore the exact original, read back -- is planned in "
            "_audit/2026-09-28-lane-s-settings.md and run by the live lane."
        ),
        reversible_by=(
            "THIS SERVER, by calling this same tool with the value the preview "
            "read -- the receipt's restore block prints that exact call. "
            "Nothing restores on its own: a restore is a write with its own "
            "preview and its own token."
        ),
        residue=(
            "A control that also changes what OTHER members see is restored "
            "inside the same minute in its live proof. A page that stores on "
            "the press has nothing to discard: if the check after the press "
            "did not pass -- another control moved, the control did not "
            "move, the page redrew, or the press raised -- whatever it did is "
            "already stored and the receipt says STOP. The ruling's "
            "exclusions -- credential settings, a setting that cannot be put "
            "back exactly, a sensitive personal attribute -- are carried per "
            "control and printed in the preview."
        ),
        reversibility_procedure=(
            "ONE ROUND TRIP PER SETTING, WATCHED, one setting at a time: read "
            "it, write a benign value, read it back, restore the exact "
            "original, read it back. Any failed restore is STOP-ALL."
        ),
    ),
    "linkedin_send_invitation": WriteSpec(
        action="send_invitation",
        tool_name="linkedin_send_invitation",
        # HIS OWN PROFILE, and the url carries NO ``{target}``. The target is
        # the PROFILE LINK of the person he names, since 2026-09-27 (lane L5,
        # the orchestrator's order of 23:36; PEOPLE-DATA-MITIGATIONS,
        # mitigation 6). It was his WORD for the person until then -- a name,
        # compared in the page against the controls' labels, which are names.
        # The link reaches no navigation either: the controls live on a page
        # addressed by a constant, and the aim is each rail card's OWN link
        # compared with his, in the page (``dom.rail_invite_control_selector``),
        # refusing anything but exactly one card.
        #
        # This surface costs NO BADGE. /mynetwork/ would consume the
        # pending-invitation counter, which is why no tool here loads it; his
        # own profile draws the same controls and carries no such counter.
        url_template="https://www.linkedin.com/in/me/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/in/me/$"),
        exempt_substring=None,
        summary=(
            "Send one connection invitation to a person you name by their "
            "profile link, from the suggestion rail on your own profile."
        ),
        from_state="invite_control_present",
        to_state="invitation_sent",
        target_kind="rail_profile",
        state_from="profile_invitations",
        # RULING 1, 2026-09-01. Nothing can confirm this, and the gate says so
        # in three parts rather than one paragraph -- the third is the only
        # one that is about HIM, and a paragraph is what loses it.
        unverifiable=Unverifiable(
            surface_that_would_confirm=(
                "your Sent Invitations manager, under My Network > Manage > "
                "Sent, which is the one surface that lists invitations you "
                "have sent and would show this one as pending"
            ),
            why_it_cannot=(
                "this server cannot open it, for two separate measured "
                "reasons and either would be enough. Its address contains "
                "'invitation', which is on readonly._FORBIDDEN_URL_SUBSTRINGS "
                "and is checked before the allowlist is consulted. And "
                "reaching it goes through /mynetwork/, whose load CONSUMES "
                "the pending-invitation badge -- a cost measured twice, paid "
                "by you, and spent on somebody else's notification rather "
                "than on anything this call needs. NOR IS THERE A POST-CLICK "
                "STATE ON THE PAGE IT DOES ACT ON: no invitation control has "
                "ever been observed after being pressed, so this server "
                "cannot even report that the control changed"
            ),
            what_he_must_do=(
                "open My Network, then Manage, then Sent, and look for the "
                "person. That is the only way to know whether this landed"
            ),
        ),
        direction_source=(
            "HIS OWN PROFILE, and choosing that surface is the finding rather "
            "than a detail. The obvious surface for this is /mynetwork/, "
            "which is REFUSED because loading it consumes the "
            "pending-invitation badge -- a cost measured twice in this "
            "package on the two sibling badges. MEASURED 2026-08-30 instead: "
            "9 invitation controls on his own profile, a page this server "
            "already loads and which carries no such counter. So the "
            "capability has a route that costs no badge, and this gate uses "
            "it. THE AIM IS A LINK, NOT A NAME (since 2026-09-27): the one "
            "control pressed is the one whose card -- the nearest element "
            "holding a profile link -- links to the profile YOU gave, and to "
            "nobody else, and holds exactly one invitation control. The "
            "comparison runs in the page and comes back as a count; no label "
            "is read to aim."
        ),
        wrong_state_note=(
            "Not a toggle. No invitation control on the page means the rail "
            "did not render, not that there is nobody to invite; and no card "
            "carrying your link means that person is not on the rail right "
            "now -- linkedin_connect_from_profile reaches them on their own "
            "profile."
        ),
        reversibility=(
            "STILL-UNKNOWN through this server whether an invitation it sent "
            "can be withdrawn; LinkedIn documents a withdraw (a568295) that "
            "nothing here has observed"
        ),
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED here, and it cannot be measured from here. The "
            "surface that would show the withdraw is the sent-invitations "
            "manager, whose address contains 'invitation' and is on the read "
            "boundary's forbidden list, so this server has never seen it. "
            "This field used to end \"and holds no evidence either way\"; the "
            "evidence is LinkedIn's own. Its Help Center documents the "
            "withdraw (a568295, quoted in _audit/_census/network.md section "
            "8.5), with a wait of up to three weeks before the same person "
            "can be invited again. Never observed here, and never pressed."
        ),
        reversible_by=(
            "NOT YET through this server; by hand, he can. This field used to "
            "say \"Withdrawing is destruction, which is in "
            "PERMANENTLY_FORBIDDEN\"; that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), and withdrawing his own "
            "invitation is a class built behind the grant -- outward_classes "
            "records withdraw_invitation as BLOCKED: the Sent Invitations "
            "manager is refused by the read boundary ('invitation' and "
            "'/withdraw' are both on its forbidden list) and the badge cost "
            "of that /mynetwork/ sub-page is unmeasured. LinkedIn does offer "
            "the withdraw (Help Center a568295, quoted in "
            "_audit/_census/network.md s8.5), with a three-week wait before "
            "the same member can be invited again; a withdraw does not "
            "un-notify."
        ),
        residue=(
            "AN INVITATION IS A REQUEST TO A REAL PERSON, and it lands as a "
            "notification with his name on it. Withdrawing one later -- if "
            "LinkedIn permits it, which is unestablished -- removes it from a "
            "pending list; it does not un-notify. There is a second, quieter "
            "cost: LinkedIn restricts accounts whose invitations are "
            "frequently ignored or marked 'I don't know this person', so this "
            "is the one action here whose repetition has a consequence for "
            "the account itself. Nothing readable reports that limit."
        ),
        irreversible=True,
        reversibility_procedure=(
            "Load the sent-invitations manager and look for a withdraw "
            "control on a pending row. That address is forbidden here, so it "
            "is a boundary ruling first; and it needs a pending invitation to "
            "exist, which means the question resolves in one direction only, "
            "exactly as it does for apply."
        ),
    ),
    # ``"linkedin_send_message"`` STOOD HERE, 2026-09-02 TO 2026-09-27: a
    # message or InMail to a member named by a WORD typed into the composer's
    # recipient typeahead (target kind ``member_and_text``). RETIRED, NOT
    # RE-AIMED, on the orchestrator's order of 2026-09-27 23:36 (lane L5;
    # PEOPLE-DATA-MITIGATIONS, mitigation 6: no write is aimed by a name). Its
    # aim was measured to commit nobody, and ``message_from_profile`` below
    # reaches a person by their profile link. The argument stands in
    # ``server.py``, where its tool stood.
    # THE FIFTEENTH, 2026-09-24, census row ``M M10`` (the fourteenth on lane
    # L5's branch, before lane L7's merge landed): a reply inside ONE
    # existing conversation, named by the thread id HE supplies. The first
    # outward act in this design that can confirm it happened.
    #
    # WHY A REPLY AND NOT A NEW MESSAGE. ``send_message`` (retired
    # 2026-09-27) stopped at the recipient: a name typed into a typeahead
    # commits nobody (measured
    # 2026-09-03), and the chip selectors that would observe a committed
    # recipient have never matched anything. A conversation FIXES who
    # receives the words, so that whole question does not arise. What
    # replaces it is a question an id inside an admitted address CAN answer:
    # is the browser on the conversation he named? ``_assert_landed_on_target``
    # asks it before the click and ``_verify_after`` again after.
    #
    # WHAT IS MEASURED AND WHAT IS DERIVED, per ``linkedin_server.threads``:
    # the reply form is measured on the COMPOSER (the same ``msg-form``
    # component, class ``msg-form--thread-footer-feature``) -- that a
    # conversation draws the same form is derived, and the first live preview
    # measures it. "His" message is the absence of the measured ``--other``
    # modifier -- derived, and the first confirmed reply is the reading that
    # settles it. The preview refuses on anything but exactly one empty editor
    # and one disabled Send, so a wrong derivation refuses rather than types.
    "linkedin_send_reply": WriteSpec(
        action="send_reply",
        tool_name="linkedin_send_reply",
        # THE THREAD ID IS THE URL'S ONLY VARIABLE PART, and it is the
        # subject half of the target, taken by ``url_target_of``. The pattern
        # is the read allowlist's own thread shape with this module's length
        # cap, so a target that is not a thread id cannot rebuild an address
        # that passes the write door.
        url_template="https://www.linkedin.com/messaging/thread/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/messaging/thread/"
            r"[0-9][A-Za-z0-9%\-_=]{0,199}/$"
        ),
        exempt_substring=None,
        summary=(
            "Reply inside one existing LinkedIn conversation, named by its "
            "thread id."
        ),
        from_state="reply_box_empty",
        # AND FROM A BOX ALREADY HOLDING EXACTLY HIS WORDS (2026-09-28 21:08):
        # nothing is typed; the Send wait and the last-moment check run.
        also_from_states=(threads.REPLY_WORDS_IN_PLACE,),
        to_state=threads.REPLY_SENT,
        not_performed_state=threads.REPLY_HELD,
        target_kind="thread_and_text",
        state_from="thread_page",
        direction_source=(
            "THE CONVERSATION YOU NAMED, loaded by its thread id, and the "
            "state is read off the very reply box this action types into: "
            "exactly one editor, empty, and exactly one Send control drawn "
            "DISABLED. Before anything is read, the page must be on that "
            "thread id -- LinkedIn redirects an id it does not recognise into "
            "a conversation of its own choosing, and a reply typed there would "
            "reach somebody else. After the send, the same conversation is "
            "loaded FRESH and read back."
        ),
        wrong_state_note=(
            "Not a toggle. A reply box that is not empty holds words this "
            "server did not type and cannot read back, and a fill replaces "
            "them -- so it refuses rather than typing over a draft."
        ),
        reversibility="STILL-UNKNOWN whether a sent reply can be recalled",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED by this server. LinkedIn's Help Center describes "
            "deleting a sent message within 60 minutes (census row M M12), "
            "and no message control has ever been read here. This field used "
            "to add \"and deletion is permanently forbidden in this design "
            "whatever LinkedIn offers\"; that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), and the 60-minute delete "
            "is unbuilt: the per-message menu has never been opened."
        ),
        reversible_by=(
            "NOBODY: a delivered reply cannot be recalled. The verdict is "
            "unchanged and its ground moved. This field used to say "
            "\"Deletion is permanently forbidden here at any confirm level "
            "(delete_or_withdraw_anything), so an un-send does not exist in "
            "this design\"; that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), so the ground is the "
            "reply's own nature: it is delivered to a person and arrives as "
            "an email and a notification too. LinkedIn documents a delete "
            "within 60 minutes (census M M12, a550661); what it removes, and "
            "from whom, is unestablished here, it is unbuilt, and no delete "
            "reaches the email copy or un-reads what was read."
        ),
        residue=(
            "A REPLY IS READ BY A PERSON, and it usually arrives as an email "
            "and a notification too. Even where LinkedIn lets a sender delete "
            "a message, that does not un-send the email or un-read what was "
            "read. Opening the conversation to preview this reply can also "
            "show its sender a 'seen' if the conversation holds a message you "
            "have not read -- replying shows them more than that."
        ),
        irreversible=True,
        spends=(
            "UNMEASURED, and stated rather than denied: a reply inside an "
            "existing conversation is not a new InMail. Whether LinkedIn "
            "meters a follow-up in a conversation you opened by InMail before "
            "the recipient answered is unmeasured -- such a conversation may "
            "draw no reply box, which this gate refuses."
        ),
        reversibility_procedure=(
            "Open the per-message menu on one of your own messages under 60 "
            "minutes old and read its items WITHOUT pressing one (capture "
            "spec C6 in _audit/2026-09-24-lane-l5-messaging.md). This field "
            "used to end \"Deleting stays forbidden here whatever the menu "
            "offers\"; that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS). No delete is built here, "
            "and building one would not recall a reply already read."
        ),
    ),
    # ---------------------------------------------------------------- lane U
    # ONE FILE, AS AN ATTACHMENT, INTO ONE CONVERSATION HE NAMES -- lane U,
    # 2026-10-10, on ruling FILE-UPLOAD-OPENED (the operator's decision of
    # 2026-09-04: profile photo, post media and message attachments). Census
    # rows M M14 (a photo), M M15 (a video) and M M18 (files).
    #
    # THE CONVERSATION FIRST, because it removes the recipient problem: the
    # thread id is the whole address, exactly as ``send_reply``'s is, and the
    # same landing check holds the page to it. THE FILE is the other half of
    # the target, canonical as its path relative to the upload root, checked
    # by every property of ``uploads`` before a token exists for it.
    #
    # WHAT IS AIMED AT A CAPTURE AND WHAT IS NOT. The two file inputs are
    # measured on a real capture of a conversation's reply form (the live
    # lane's session 3): each shares a wrapper with ONE labelled button, and
    # :mod:`linkedin_server.attachments` aims by that label and cross-checks
    # the input's own ``accept`` declaration. How the form draws a pending
    # attachment, and how a sent one draws, are NOT captured: the read-back
    # before Send and the verification after it read whether the file's
    # NAME is drawn, and refuse rather than send where it is not.
    #
    # NO WORDS GO WITH THE FILE. A message carrying both needs a three-part
    # target this vocabulary does not express (see :func:`_file_component_of`)
    # and a composer holding both has never been captured. The words go first,
    # through ``linkedin_send_reply``, if he wants any.
    "linkedin_send_attachment": WriteSpec(
        action="send_attachment",
        tool_name="linkedin_send_attachment",
        url_template="https://www.linkedin.com/messaging/thread/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/messaging/thread/"
            r"[0-9][A-Za-z0-9%\-_=]{0,199}/$"
        ),
        exempt_substring=None,
        summary=(
            "Send one file from your upload directory as an attachment inside "
            "one existing LinkedIn conversation, named by its thread id."
        ),
        # THE BOX EMPTY AND SEND DISABLED -- the reply's own state, and it is
        # what proves no earlier attachment is pending: Send is measured
        # DISABLED on an empty form and turns on for anything sendable.
        from_state="reply_box_empty",
        to_state=attachments.ATTACHMENT_SENT,
        not_performed_state=attachments.ATTACHMENT_HELD,
        target_kind="thread_and_file",
        state_from="thread_page",
        direction_source=(
            "THE CONVERSATION YOU NAMED, loaded by its thread id, and the state "
            "is read off its own reply form: exactly one editor, empty, exactly "
            "one Send control drawn DISABLED -- so nothing, words or an earlier "
            "attachment, is waiting to go with the file -- and exactly one file "
            "input beside the button LinkedIn labels for this file's kind. "
            "After the file is handed over, Send is pressed only if the form "
            "draws the file's name exactly once with Send enabled; after the "
            "send, the same conversation is loaded FRESH and read back."
        ),
        wrong_state_note=(
            "Not a toggle. A reply box holding words, or a Send already "
            "enabled, means something is waiting in the composer that this "
            "server did not put there; sending the file would send that too, "
            "so it refuses."
        ),
        reversibility="STILL-UNKNOWN whether a sent attachment can be recalled",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED by this server. LinkedIn's Help Center describes "
            "deleting a sent message within 60 minutes (census row M M12); no "
            "message control has been read here and no delete is built."
        ),
        reversible_by=(
            "NOBODY: a delivered attachment cannot be recalled. It is a FILE "
            "FROM THIS MACHINE in another person's conversation; they can "
            "download it, and a notification or an email can carry it before "
            "anything could be deleted."
        ),
        residue=(
            "THE FILE LEAVES THIS MACHINE. LinkedIn receives the bytes when "
            "they are handed to the composer -- before Send -- and the person "
            "you are writing to receives them when it is sent. Nothing here "
            "can withdraw a file LinkedIn or the recipient already holds."
        ),
        irreversible=True,
        spends=(
            "UNMEASURED, and stated rather than denied: an attachment inside "
            "an existing conversation is not a new InMail. Whether LinkedIn "
            "meters attachments, or caps their size below this server's own "
            "25 MB, is unmeasured -- the census's 'max 5, 20 MB total' has no "
            "source this repository can reproduce."
        ),
        reversibility_procedure=(
            "Open the per-message menu on one of your own messages under 60 "
            "minutes old and read its items WITHOUT pressing one (capture "
            "spec C6 in _audit/2026-09-24-lane-l5-messaging.md). No delete is "
            "built here, and one would not recall a file already downloaded."
        ),
    ),
    # ------------------------------------------------------------ end lane U
    # A PERSON HE NAMES, THROUGH THAT PERSON'S OWN PROFILE -- 2026-09-27,
    # lane L5's follow-up, on ruling THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET.
    # The two acts the ruling unblocks as builds: Connect (census N 1's route
    # through the profile, and N 4 by D6-CAPABILITY-OVER-AFFORDANCE) and
    # Message (M M1; for anyone who is not a first-degree connection it
    # presses, records what opened, and stops before typing -- M M6's
    # capture). N 5, the note on an invitation, is NOT built: pressing
    # Connect can send at once, so a note-bearing act could send without the
    # note, and the dialog it would need has never been captured. See
    # ``_audit/2026-09-24-lane-l5-messaging.md``, "Follow-up: the named-person
    # route", for the NEEDS-CAPTURE specs C-P1 to C-P6.
    #
    # THE PROFILE IS LOADED THROUGH A SECOND DOOR, never the read door, which
    # still refuses it: ``readonly.assert_named_profile_url``, reached by
    # :func:`_load_named_profile` for these acts (and, since 2026-09-28, by
    # ``named_profile.load_the_confirmed_profile`` for the one read he
    # confirms). And the page may only VETO: the landing is
    # compared and withheld, and each control is addressed by the topcard's
    # own scope and NO position -- ``dom.topcard_invite_control_selector`` and
    # ``dom.topcard_message_control_selector`` -- pressed STRICTLY, after the
    # page's own script has compared, without letting a name leave it, that
    # the topcard holds exactly one such control and that it is the owner's.
    # (This comment said "addressed by a position the page's own script
    # computes" until lane L5's merge of master 52b55b6; the position was
    # removed by the follow-up's second re-check, and the comment was not.)
    "linkedin_connect_from_profile": WriteSpec(
        action="connect_from_profile",
        tool_name="linkedin_connect_from_profile",
        url_template="https://www.linkedin.com/in/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/in/"
            r"(?:[A-Za-z0-9]|%[89A-Fa-f][0-9A-Fa-f])(?:[A-Za-z0-9_\-]|%[89A-Fa-f][0-9A-Fa-f]){2,99}/$"
        ),
        exempt_substring=None,
        summary=(
            "Send one connection invitation to a person you name, from that "
            "person's own profile."
        ),
        from_state=named_profile.CONNECT_FROM,
        to_state=named_profile.INVITATION_SENT,
        not_performed_state=named_profile.CONNECT_STILL_DRAWN,
        target_kind="profile",
        state_from="named_profile",
        direction_source=(
            "THE PROFILE YOU NAMED, loaded from your link or member id through "
            "the named-profile door and nothing else. Before anything is read "
            "the browser must be on that profile; then the page must name its "
            "own owner -- its title, and its topcard's first heading, compared "
            "in the page -- and draw exactly ONE control named 'Invite <that "
            "person> to connect', the label measured 44 times on other "
            "surfaces, and it must be the ONLY Connect control in that "
            "person's topcard. No label, name or id crosses into this server: "
            "the press names the topcard and nothing else, and it is STRICT, "
            "so a page redrawn mid-press that draws a second such control "
            "stops the press rather than handing it to somebody else."
        ),
        wrong_state_note=(
            "Not a toggle. No Connect control naming this person means you may "
            "already be connected, an invitation may be pending, or Connect "
            "sits in the 'More' menu, which has never been captured and which "
            "this act does not open."
        ),
        reversibility="STILL-UNKNOWN whether an invitation can be withdrawn",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED here. What a pressed Connect turns into on a profile "
            "has never been captured, so neither has a withdraw control on it. "
            "LinkedIn's own Help Center documents withdrawing a sent "
            "invitation (a568295, quoted in _audit/_census/network.md section "
            "8.5), with a wait of up to three weeks before the same person can "
            "be invited again. Never observed here, and never pressed. This "
            "field used to end \"and withdrawing is destruction, permanently "
            "forbidden in this design\"; that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS) and this field restated at "
            "lane L5's merge of master 52b55b6."
        ),
        reversible_by=(
            "NOT YET through this server; by hand, he can. This field used to "
            "say \"Withdrawing an invitation is destruction, which is in "
            "PERMANENTLY_FORBIDDEN\"; that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), and withdrawing his own "
            "invitation is a class built behind the grant -- outward_classes "
            "records withdraw_invitation as BLOCKED: the Sent Invitations "
            "manager is refused by the read boundary ('invitation' and "
            "'/withdraw' are both on its forbidden list) and the badge cost "
            "of that /mynetwork/ sub-page is unmeasured. An invitation sent "
            "from a profile lands in the same Sent list as one sent by "
            "linkedin_send_invitation, so the same record governs its undo. "
            "LinkedIn does offer the withdraw (Help Center a568295, quoted in "
            "_audit/_census/network.md s8.5), with a three-week wait before "
            "the same member can be invited again; a withdraw does not "
            "un-notify."
        ),
        residue=(
            "AN INVITATION IS A REQUEST TO A REAL PERSON, and it lands as a "
            "notification with your name on it. PRESSING CONNECT MAY SEND IT "
            "AT ONCE, with no dialog. THE PREVIEW ITSELF COSTS SOMETHING TOO: "
            "loading their profile shows you as a viewer on it, in the way "
            "your own profile-viewing setting presents you, and the act loads "
            "it twice more (the press, and a fresh render to verify). "
            "LinkedIn restricts accounts whose invitations are often ignored."
        ),
        irreversible=True,
        reversibility_procedure=(
            "One supervised press on a person he names: the receipt's "
            "in-place reading and the fresh render record, as closed tokens, "
            "what the Connect control turns into (NEEDS-CAPTURE C-P2) and "
            "whether a dialog opens (C-P3). The withdraw itself is "
            "outward_classes' withdraw_invitation, BLOCKED behind the read "
            "boundary and an unmeasured badge cost. This field used to end "
            "\"Withdrawing stays forbidden here whatever the page offers\"; "
            "that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS)."
        ),
    ),
    "linkedin_message_from_profile": WriteSpec(
        action="message_from_profile",
        tool_name="linkedin_message_from_profile",
        url_template="https://www.linkedin.com/in/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/in/"
            r"(?:[A-Za-z0-9]|%[89A-Fa-f][0-9A-Fa-f])(?:[A-Za-z0-9_\-]|%[89A-Fa-f][0-9A-Fa-f]){2,99}/$"
        ),
        exempt_substring=None,
        summary=(
            "Send one message to a first-degree connection you name, from the "
            "Message control on that person's own profile."
        ),
        from_state=named_profile.MESSAGE_FROM,
        to_state=named_profile.MESSAGE_SENT,
        not_performed_state=named_profile.MESSAGE_NOT_SENT,
        target_kind="profile_and_text",
        state_from="named_profile",
        direction_source=(
            "THE PROFILE YOU NAMED, loaded from your link or member id through "
            "the named-profile door. The page must name its own owner, and "
            "draw exactly ONE control named 'Message <that person>' -- a "
            "button, or a link to the composer (the destination measured on "
            "16 of the 18 Message controls captured), the only Message control "
            "in their topcard -- with no conversation composer already open. "
            "The words are typed only when the profile reads '1st' and exactly "
            "ONE empty composer is on the page after the press, in the one "
            "conversation whose title reads exactly that person's name "
            "(compared in the page), and Send is pressed only when the box "
            "holds exactly your words and that title still reads their name. "
            "Every press and the fill are STRICT: a second match drawn "
            "mid-press stops it."
        ),
        wrong_state_note=(
            "Not a toggle. A Message control that is a link anywhere but the "
            "composer, or a composer already open, is refused before anything "
            "is pressed."
        ),
        reversibility="STILL-UNKNOWN whether a sent message can be recalled",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED by this server. LinkedIn's Help Center describes "
            "deleting a sent message within 60 minutes (census row M M12), "
            "and no message control has ever been read here. This field used "
            "to add \"and deletion is permanently forbidden in this design "
            "whatever LinkedIn offers\"; that refusal was retired 2026-09-24 "
            "(OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), and the 60-minute delete "
            "is unbuilt: the per-message menu has never been opened."
        ),
        reversible_by=(
            "NOBODY: a delivered message cannot be recalled. This field used "
            "to say \"Deletion is permanently forbidden here at any confirm "
            "level (delete_or_withdraw_anything)\"; that refusal was retired "
            "2026-09-24 (OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), so the ground "
            "is the message's own nature: it is delivered to a person and "
            "arrives as an email and a notification too. LinkedIn documents "
            "a delete within 60 minutes (census M M12, a550661); what it "
            "removes, and from whom, is unestablished here, it is unbuilt, "
            "and no delete reaches the email copy or un-reads what was read."
        ),
        residue=(
            "A MESSAGE IS READ BY A PERSON and usually arrives as an email and "
            "a notification too. THE PREVIEW ITSELF COSTS SOMETHING: loading "
            "their profile shows you as a viewer on it, in the way your own "
            "profile-viewing setting presents you, and the act loads it once "
            "more. For anyone who is not a first-degree connection the act "
            "presses Message and stops before typing -- such a message may be "
            "an InMail that spends a credit, and that composer has never been "
            "captured."
        ),
        irreversible=True,
        spends=(
            "NOTHING for a first-degree connection, which is the only case in "
            "which this act types. For anyone else it stops before typing, "
            "because a message there may be an InMail that spends one of your "
            "credits, and the composer that would say so has never been "
            "captured."
        ),
        reversibility_procedure=(
            "Open the per-message menu on one of your own messages under 60 "
            "minutes old and read its items WITHOUT pressing one (capture "
            "spec C6 in the lane L5 record). This field used to end "
            "\"Deleting stays forbidden here\"; that refusal was retired "
            "2026-09-24 (OUTWARD-CLASSES-BUILT-BEHIND-GRANTS). No delete is "
            "built here, and building one would not recall a message already "
            "read."
        ),
    ),
    # LAST IN THE TABLE ON PURPOSE: ``tests/test_leave_group.py`` pins the
    # leave directly after "I'm interested", the order its lane landed in.
    # THE SIMILAR-JOBS ALERT, ON AND OFF, 2026-10-10 (lane B4, census row
    # ``J 161``), each the other's inverse and built in ONE change, under
    # ``HIS-OWN-CURATION-NOT-OUTWARD``: a job alert is his own saved query,
    # sent to nobody. The switch, its readings and its verdicts live in
    # ``job_alert_switch``; these entries and the arms below delegate. MEASURED
    # on live session 8's posting (tests/fixtures/live8/posting.html): one block
    # headed "Set alert for similar jobs", one ``input[role=switch]`` in it
    # labelled with ``dom.JOB_ALERT_HEADING_PREFIX``, the word "Off" beside it.
    # The ON shape is DERIVED, and so is whether a click on the toggle reaches
    # it -- the preview measures that with a trial press. Named on ``set``,
    # LinkedIn's own verb here ("Set alert"), which the naming law admits, and
    # its inverse on ``unset`` (un + an original verb).
    "linkedin_set_similar_jobs_alert": WriteSpec(
        action="set_similar_jobs_alert",
        tool_name="linkedin_set_similar_jobs_alert",
        url_template="https://www.linkedin.com/jobs/view/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/jobs/view/(\d{6,})/$"),
        exempt_substring=None,
        summary=(
            "Turn on LinkedIn's alert for jobs similar to one posting, from the "
            "posting's own switch."
        ),
        from_state="alert_off",
        to_state="alert_on",
        target_kind="job_id",
        state_from="posting_alert_switch",
        direction_source=(
            "the posting's own 'Set alert for similar jobs' switch, read off the "
            "page this action clicks on, at no extra page load: exactly one "
            "block with that heading, exactly one input switch in it and on the "
            "page wearing LinkedIn's label prefix, and the word beside it (Off) "
            "agreeing with the switch's checked property. MEASURED on live "
            "session 8's posting, 2026-10-10."
        ),
        wrong_state_note=(
            "This acts only from the OFF reading. A switch already reading On is "
            "refused, not pressed: pressing it would turn the alert OFF, which "
            "is linkedin_unset_similar_jobs_alert's act, not this one's."
        ),
        reversibility="STILL-UNKNOWN whether the same switch turns it off again: the inverse is built, the On shape is not measured",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "DERIVED, NOT MEASURED. One control carries both states -- an input "
            "switch, its state its checked property and the word beside it -- "
            "and linkedin_unset_similar_jobs_alert presses the same control "
            "from On. The On shape has never been captured."
        ),
        reversible_by=(
            "this server: linkedin_unset_similar_jobs_alert, built in the same "
            "change, presses the same switch from On."
        ),
        residue=(
            "WHETHER ONE PRESS COMPLETES THE ACT is unmeasured -- LinkedIn may "
            "draw a further step -- and whether a click on the toggle reaches "
            "the switch at all: the same LinkedIn toggle in his profile editor "
            "drew an input no click could reach (P B9, session 8). The preview "
            "runs a trial press, and the fresh render after the press says "
            "whether the alert landed."
        ),
        reversibility_procedure=(
            "One supervised round trip on a posting HE names: set (preview, "
            "press, fresh render reading On), then unset (preview, press, fresh "
            "render reading Off) in the same session; a failed unset is STOP-ALL."
        ),
    ),
    "linkedin_unset_similar_jobs_alert": WriteSpec(
        action="unset_similar_jobs_alert",
        tool_name="linkedin_unset_similar_jobs_alert",
        url_template="https://www.linkedin.com/jobs/view/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/jobs/view/(\d{6,})/$"),
        exempt_substring=None,
        summary=(
            "Turn off LinkedIn's alert for jobs similar to one posting, from the "
            "posting's own switch."
        ),
        from_state="alert_on",
        to_state="alert_off",
        target_kind="job_id",
        state_from="posting_alert_switch",
        direction_source=(
            "the same switch as linkedin_set_similar_jobs_alert, read the same "
            "way; this acts only from the On reading, which is DERIVED (no "
            "capture holds the switch on)."
        ),
        wrong_state_note=(
            "This acts only from the On reading. A switch reading Off is "
            "refused, not pressed: pressing it would turn the alert ON, which "
            "is linkedin_set_similar_jobs_alert's act."
        ),
        reversibility="STILL-UNKNOWN whether the same switch turns it on again: the inverse is built, the On shape is not measured",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "DERIVED, NOT MEASURED: the same control, the other direction."
        ),
        reversible_by=(
            "this server: linkedin_set_similar_jobs_alert presses the same "
            "switch from Off."
        ),
        residue=(
            "the same as linkedin_set_similar_jobs_alert's: one press, and "
            "whether the toggle can be reached, are measured on the first "
            "supervised round trip."
        ),
        reversibility_procedure=(
            "the same round trip as linkedin_set_similar_jobs_alert, this half "
            "second."
        ),
    ),
    # THE SEARCH'S JOB ALERT, ON AND OFF, 2026-11-25 (lane build-jmn26, census
    # row ``J 31``), each the other's inverse and built in ONE change, under
    # ``HIS-OWN-CURATION-NOT-OUTWARD``: an alert is his own saved search, sent
    # to nobody. The address, the switch, its readings and its verdicts live in
    # ``search_alert_switch``; these entries and the arms below delegate.
    # THE AI ARM SINCE LANE JOBS7 (2026-11-27): the classic search no longer
    # serves (live session 12, load 3), so the address is the AI search's own
    # and the switch pressed is the AI page's -- the page's one
    # ``input[role=switch]`` inside the component keyed
    # ``JobSearchAlertToggleRef_``, captioned "Get job alerts for this
    # search", MEASURED off on session 11's raw page and on both of session
    # 12's AI loads (tests/fixtures/live12/c_srch_1_words.html,
    # c_srch_0b_words.html). The classic arm -- session 2's
    # (tests/fixtures/live2/j107_search_alert.html): one toggle wearing
    # LinkedIn's class ``jobs-search-create-alert__artdeco-toggle``, its word
    # "Set alert" -- is still read wherever LinkedIn serves the classic page.
    # The target is a QUERY the caller's own keywords compose -- the first
    # write addressed by a search rather than an id; a place is refused until
    # the AI route's place is measured (C-SRCH-2). Named on LinkedIn's own
    # verb here ("Set alert"), as the J 161 pair is.
    "linkedin_set_search_job_alert": WriteSpec(
        action="set_search_job_alert",
        tool_name="linkedin_set_search_job_alert",
        url_template=search_alert_switch.URL_TEMPLATE,
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/jobs/search-results/\?keywords=[A-Za-z0-9%+._~-]{1,600}$"
        ),
        exempt_substring=None,
        summary=(
            "Turn on LinkedIn's job alert for one job search, from the switch at "
            "the head of that search's results."
        ),
        from_state="alert_off",
        to_state="alert_on",
        target_kind="job_search",
        state_from="search_alert_switch",
        direction_source=(
            "the search's own job-alert switch, read off the page this action "
            "clicks on, at no extra page load. On LinkedIn's AI job search: the "
            "page's one input switch, inside the component keyed for the alert "
            "toggle, captioned 'Get job alerts for this search', its checked "
            "property its state and no aria-checked drawn -- MEASURED off on live "
            "sessions 11 and 12, 2026-11-26. On the classic page, should LinkedIn "
            "serve it: exactly one toggle wearing LinkedIn's class for it, its "
            "word 'Set alert', its aria-checked agreeing with its checked property "
            "-- MEASURED on live session 2, 2026-09-28."
        ),
        wrong_state_note=(
            "This acts only from the OFF reading. A switch already reading on is "
            "refused, not pressed: pressing it would turn the alert OFF, which is "
            "linkedin_unset_search_job_alert's act, not this one's."
        ),
        reversibility="STILL-UNKNOWN whether the same switch turns it off again: the inverse is built, the On shape is not measured",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "DERIVED, NOT MEASURED. One control carries both states -- an input "
            "switch, its state its aria-checked and its checked property -- and "
            "linkedin_unset_search_job_alert presses the same control from on. "
            "The On shape has never been captured."
        ),
        reversible_by=(
            "this server: linkedin_unset_search_job_alert, built in the same "
            "change, presses the same switch from on."
        ),
        residue=(
            "WHETHER ONE PRESS COMPLETES THE ACT is unmeasured -- LinkedIn may "
            "draw a further step, or change the switch's caption once the alert "
            "is on -- and so is whether a click reaches the switch: no trial press "
            "is taken, so an unreachable switch throws inside the click and the "
            "receipt says so. The fresh render after the press says whether the "
            "alert landed. The page is LinkedIn's AI job search; a place is not "
            "taken until that route's place is measured (capture C-SRCH-2)."
        ),
        reversibility_procedure=(
            "One supervised round trip on a search HE names: set (preview, press, "
            "fresh render reading on), then unset (preview, press, fresh render "
            "reading off) in the same session; a failed unset is STOP-ALL."
        ),
    ),
    "linkedin_unset_search_job_alert": WriteSpec(
        action="unset_search_job_alert",
        tool_name="linkedin_unset_search_job_alert",
        url_template=search_alert_switch.URL_TEMPLATE,
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/jobs/search-results/\?keywords=[A-Za-z0-9%+._~-]{1,600}$"
        ),
        exempt_substring=None,
        summary=(
            "Turn off LinkedIn's job alert for one job search, from the switch at "
            "the head of that search's results."
        ),
        from_state="alert_on",
        to_state="alert_off",
        target_kind="job_search",
        state_from="search_alert_switch",
        direction_source=(
            "the same switch as linkedin_set_search_job_alert, read the same way; "
            "this acts only from the on reading, which is DERIVED (no capture "
            "holds the switch on)."
        ),
        wrong_state_note=(
            "This acts only from the on reading. A switch reading off is refused, "
            "not pressed: pressing it would turn the alert ON, which is "
            "linkedin_set_search_job_alert's act."
        ),
        reversibility="STILL-UNKNOWN whether the same switch turns it on again: the inverse is built, the On shape is not measured",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "DERIVED, NOT MEASURED: the same control, the other direction."
        ),
        reversible_by=(
            "this server: linkedin_set_search_job_alert presses the same switch "
            "from off."
        ),
        residue=(
            "the same as linkedin_set_search_job_alert's: one press, the switch's "
            "caption once on, and whether the switch can be reached, are measured "
            "on the first supervised round trip."
        ),
        reversibility_procedure=(
            "the same round trip as linkedin_set_search_job_alert, this half "
            "second."
        ),
    ),
    # LANE BUILDS-26, 2026-11-24 (census row ``J 54``): moving one tracked job
    # to another stage. SANCTIONED AND NOT PERFORMABLE -- the shape
    # ``set_open_to_work`` stands in, for the reason that action first stood
    # there: the control it would press has never been captured. Its preview
    # reads the Saved tab for itself (``_read_tracker_stage_row``) and prints
    # what it saw; ``mint`` refuses it a grant at issue, and its own refusal in
    # ``_NINE_REFUSALS`` names the capture that would lift it.
    "linkedin_set_tracker_stage": WriteSpec(
        action="set_tracker_stage",
        tool_name="linkedin_set_tracker_stage",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Move one job on your Saved tab to another stage of your job "
            "tracker (census J 54)."
        ),
        from_state="saved",
        to_state="stage_changed",
        target_kind="job_id",
        state_from="tracker_saved_row",
        direction_source=(
            "the Saved tab of your own job tracker, /jobs-tracker/?stage=saved, "
            "read by the reconciled reader linkedin_save_job's gate uses: the "
            "job's row must be drawn there and LinkedIn's own per-tab count "
            "must agree the whole list was drawn, or the reading is 'unknown'. "
            "THE STAGE CONTROL IS NOT READ: it sits behind the row's 'Overflow "
            "menu', whose items are not in the document while it is closed "
            "(measured on tests/fixtures/jobs_tracker_row.html: two row copies, "
            "each drawing one closed 'Overflow menu' and an empty item slot), "
            "and no capture of an OPENED row menu exists."
        ),
        wrong_state_note=(
            "This act starts from a job on your Saved tab. A job the tab does "
            "not list is refused rather than looked for elsewhere: its row is "
            "on another tab or on none, and this preview reads one tab."
        ),
        reversibility="STILL-UNKNOWN whether a stage change can be moved back",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no stage change has been made or watched, and the "
            "menu that would make one has never been opened on a capture."
        ),
        reversible_by=(
            "NOT this server: nothing here moves a job between stages in either "
            "direction. By hand, in LinkedIn's own job tracker."
        ),
        residue=(
            "UNMEASURED: whether moving a job out of Saved keeps it bookmarked, "
            "whether anyone is told, and whether the move can be reversed. The "
            "tracker is his own list, but no capture says what a moved row shows."
        ),
        reversibility_procedure=(
            "Open one saved row's 'Overflow menu' on the Saved tab and read its "
            "items WITHOUT pressing one -- the capture this act waits on. Then "
            "one supervised move of a job he names, read back on the "
            "destination tab, and moved back."
        ),
    ),
    # LANE BUILD-JOBS2, 2026-11-26 (census row ``J 19``, ruled
    # J-19-BUILT-BEHIND-THE-GRANT): clearing his recent job searches on the
    # jobs home. SANCTIONED AND NOT PERFORMABLE -- the ``set_tracker_stage``
    # shape -- because what the Clear press opens has never been captured.
    # Its preview reads the jobs home for itself
    # (``_read_recent_searches_clear``) and prints what it saw; ``mint``
    # refuses it a grant at issue, and its own refusal in ``_NINE_REFUSALS``
    # names the capture that would lift it.
    "linkedin_set_recent_job_searches_cleared": WriteSpec(
        action="set_recent_job_searches_cleared",
        tool_name="linkedin_set_recent_job_searches_cleared",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Clear the recent job searches listed on your jobs home "
            "(census J 19)."
        ),
        from_state=recent_searches_clear.SEARCHES_LISTED,
        to_state="searches_cleared",
        target_kind="self",
        state_from="jobs_home_recent_searches",
        direction_source=(
            "your jobs home, /jobs/jam/, read by this gate: the one card "
            "headed 'Recent job searches', the one button in it whose own text "
            "reads 'Clear', and the searches its list draws -- counted, never "
            "read out. WHAT THE PRESS OPENS IS NOT READ: no capture shows it "
            "(measured on tests/fixtures/live2/j18_words.html, session 2's "
            "jobs home with LinkedIn's words written by keyed shape)."
        ),
        wrong_state_note=(
            "This act starts from a jobs home whose recent-searches card draws "
            "its Clear button and at least one search. A card that cannot be "
            "found, a second Clear button, or an empty list is not read as "
            "anything to clear: an empty card has never been captured."
        ),
        reversibility="STILL-UNKNOWN whether anything restores a cleared search history",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no clear has been made or watched, and what the "
            "Clear press opens has never been captured. No control that puts "
            "a cleared search back is drawn on the captured jobs home."
        ),
        reversible_by=(
            "NOT this server: nothing here restores a search. By hand, he can "
            "run each search again, which re-enters it in the history; whether "
            "its alert badge returns with it is unmeasured."
        ),
        residue=(
            "UNMEASURED: whether clearing the history also touches the job "
            "alerts the searches carry (three of six carried the alert badge "
            "on the J 18 fire), and whether LinkedIn asks to confirm. Treated "
            "as having no inverse until a capture says otherwise."
        ),
        irreversible=True,
        reversibility_procedure=(
            "The press, ONCE, AT HIS ORDER -- the capture this act waits on: "
            "press Clear on the jobs home and read whatever it opens WITHOUT "
            "confirming it, then close it on Escape and read the card again. "
            "Then a reader requiring exactly that dialog's confirm control, and "
            "a verification reading the card after it."
        ),
    ),
    # LANE BUILD28, 2026-11-28 (census rows ``P M3`` and ``P M1``, the
    # orchestrator's order in the lane's brief: "each built REFUSING, in the
    # J-19 shape ... P M1 stays GAP, because its inverse P M3 can only be
    # built refusing and the rule is inverse-proven-first"). Deleting one of
    # his stored resumes, and uploading one. SANCTIONED AND NOT PERFORMABLE,
    # each: its preview reads his application settings page for itself
    # (``_read_resume_delete`` / ``_read_resume_upload``) and prints what it
    # saw; ``mint`` refuses a grant at issue; its own refusal in
    # ``_NINE_REFUSALS`` names the capture that would lift it. Built so that
    # one attended session can run the upload, then the delete, on a file he
    # names. The upload is NOT in :data:`UPLOAD_ACTIONS`: that set is the one
    # place an upload becomes possible, and this one cannot perform.
    "linkedin_set_resume_deleted": WriteSpec(
        action="set_resume_deleted",
        tool_name="linkedin_set_resume_deleted",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Delete ONE of your stored resumes, named by its file name, from "
            "your application settings page (census P M3)."
        ),
        from_state=resume_files.RESUME_LISTED,
        to_state="resume_deleted",
        target_kind="resume_file",
        state_from="application_settings_resume_delete",
        direction_source=(
            "your application settings page, /jobs/application-settings/, read "
            "by this gate: the one resume card whose name reads the name you "
            "gave, its one options trigger reading closed, and no menu open -- "
            "counted, never read out. The menu holding Delete is NOT opened by "
            "this preview, and WHAT THE DELETE ITEM OPENS IS NOT READ: no "
            "capture shows it (measured on "
            "tests/fixtures/live12/c_rj26_3_resume_menu-open_words.html, session "
            "12's load 9, where the first card's menu draws Delete and Download)."
        ),
        wrong_state_note=(
            "This act starts from a page that draws exactly one card of the "
            "name you gave, its options trigger closed. A name no card reads, "
            "two cards of one name, or a menu already open is not read as "
            "anything to delete."
        ),
        reversibility="STILL-UNKNOWN whether anything restores a deleted resume",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no resume has been deleted or watched being deleted, "
            "and what the Delete item opens -- a confirm dialog, likely -- has "
            "never been captured. The page draws an Upload resume control, so "
            "the same FILE can be put back if he holds a copy; what else a "
            "delete takes with it is unmeasured."
        ),
        reversible_by=(
            "NOT this server today: its upload refuses too. By hand, he can "
            "upload the same file again from his own copy -- "
            "linkedin_download_resume takes one first. Whether its dates come "
            "back with it is unmeasured."
        ),
        residue=(
            "UNMEASURED: whether a deleted resume is also taken from the "
            "applications that sent it, whether its last-used date or its share "
            "with hirers survives a re-upload, and whether LinkedIn asks to "
            "confirm. Treated as having no inverse until a capture says "
            "otherwise."
        ),
        irreversible=True,
        reversibility_procedure=(
            "The press, ONCE, AT HIS ORDER, on a resume he names -- the capture "
            "this act waits on: open the card's menu, press Delete, read "
            "whatever it opens WITHOUT confirming it, close it on Escape and "
            "read the card again. Then a reader requiring exactly that "
            "dialog's confirm control, and a verification reading the card "
            "gone. Run after the upload (P M1) of a file he names, so the "
            "resume deleted is the one just put there."
        ),
    ),
    "linkedin_set_resume_uploaded": WriteSpec(
        action="set_resume_uploaded",
        tool_name="linkedin_set_resume_uploaded",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Upload ONE resume file of yours, from this server's declared "
            "upload folder, to your application settings page (census P M1)."
        ),
        from_state=resume_files.UPLOAD_OFFERED,
        to_state="resume_uploaded",
        target_kind="resume_upload",
        state_from="application_settings_upload",
        direction_source=(
            "your application settings page, /jobs/application-settings/, read "
            "by this gate: its one 'Upload resume' label bound by for to its "
            "one file input, its rule ('DOC, DOCX, PDF (5MB)' measured), and "
            "the file you named checked against that rule, its type and its "
            "size -- the page vetoes, it never chooses. WHAT THE PAGE DOES "
            "WITH A FILE HANDED TO ITS INPUT IS NOT READ: no capture shows it "
            "(measured on tests/fixtures/live11/application_settings_words.html "
            "and tests/fixtures/live12/c_rj26_3_resume_menu-open_words.html)."
        ),
        wrong_state_note=(
            "This act starts from a page that draws its one Upload resume "
            "control, bound to one file input, and a rule the file you named "
            "passes. A file whose type the rule does not list, or over its "
            "size, is refused by the page's own words."
        ),
        reversibility="STILL-UNKNOWN whether an uploaded resume can be taken back",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no resume has been uploaded or watched being "
            "uploaded. Its inverse is the delete (P M3), whose own press opens "
            "a step no capture shows, so neither half of the round trip is "
            "proven -- the rule is inverse-proven-first."
        ),
        reversible_by=(
            "NOT this server today: its delete refuses too. By hand, from the "
            "card's own options menu on the same page."
        ),
        residue=(
            "UNMEASURED: what LinkedIn draws after the file is taken (a "
            "progress state, a dialog, a new card), whether a fifth resume "
            "pushes the oldest out (the page lists four), and whether hirers "
            "can see it at once while his share-resume-data switch reads on."
        ),
        reversibility_procedure=(
            "The upload, ONCE, AT HIS ORDER, of a file he names from the "
            "declared folder -- the capture this act waits on: hand the file "
            "to the input and read what the page draws WITHOUT pressing "
            "anything it offers, then the cards again. Then the delete (P M3) "
            "of that same resume, captured the same way, to prove the inverse "
            "first."
        ),
    ),
    # LANE BUILD-JOBS2, 2026-11-26 (census row ``J 163``, ruled
    # J-163-RECEIPT-ONLY-WRITE): answering the question LinkedIn draws under
    # his recommended jobs, yes or no. PERFORMABLE, behind writes_enabled()
    # and the single-use grant, fired only on his order. RECEIPT-ONLY: no
    # inverse exists and no capture shows what an answer leaves, so the
    # outcome is DECLARED unverifiable and the receipt records what the page
    # draws after the press. The readings live in ``job_feedback``.
    "linkedin_send_recommendations_feedback": WriteSpec(
        action="send_recommendations_feedback",
        tool_name="linkedin_send_recommendations_feedback",
        url_template=job_feedback.PAGE_URL,
        url_pattern=job_feedback.URL_PATTERN,
        exempt_substring=None,
        summary=(
            "Answer the question LinkedIn draws under your recommended jobs -- "
            "are you finding what you're looking for? -- yes or no "
            "(census J 163)."
        ),
        from_state=job_feedback.ASKED,
        to_state=job_feedback.ANSWERED,
        target_kind="recommendations_feedback",
        state_from="recommendations_feedback",
        direction_source=(
            "your recommended jobs, /jobs/collections/recommended/, read by "
            "this gate on the page the press lands on: the one feedback block "
            "LinkedIn names jobs-search-list-feedback, its heading 'Are these "
            "results helpful?' and its sentence once each, and its two buttons "
            "-- 'Are you finding what you're looking for? No', then '... Yes' "
            "-- once each (measured on tests/fixtures/live8/recommended_words.html, "
            "session 8's recommended jobs with LinkedIn's words written by "
            "keyed shape)."
        ),
        wrong_state_note=(
            "This act starts from the question drawn and unanswered: the one "
            "block, its heading, its sentence and its two buttons once each. "
            "A page that draws anything else is not answered -- a block "
            "already answered, or redrawn, is not read as the question."
        ),
        reversibility="IRREVERSIBLE as far as anything measured shows: no control withdraws an answer",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no answer has been sent or watched. The capture "
            "draws the two buttons and nothing that withdraws an answer; what "
            "the block draws after one is unmeasured, so whether LinkedIn "
            "offers an undo there is unknown."
        ),
        reversible_by=(
            "NOBODY, as far as is measured: no control that withdraws an "
            "answer is drawn, and this server builds none "
            "(J-163-RECEIPT-ONLY-WRITE: no inverse exists)."
        ),
        residue=(
            "The answer tunes his own recommendations; no other member is "
            "told. UNMEASURED: what the block draws after the press, and "
            "whether LinkedIn asks again later. The receipt records the "
            "block's counts right after the press -- the record the ruling "
            "calls this row's proof."
        ),
        irreversible=True,
        unverifiable=Unverifiable(
            surface_that_would_confirm=(
                "the feedback block on /jobs/collections/recommended/ after an "
                "answer -- what LinkedIn draws there once the question is "
                "answered, which no capture shows"
            ),
            why_it_cannot=(
                "nothing has ever been seen to show an answered block, so no "
                "reader knows what an answer leaves, and a comparison against "
                "a state no reader can return would be a check that cannot "
                "pass."
            ),
            what_he_must_do=(
                "Open your recommended jobs and look at the block under the "
                "list. The receipt's after_press block records its counts right "
                "after the press: whether the question is still drawn, and how "
                "many of each button."
            ),
        ),
        reversibility_procedure=(
            "None is possible: the act has no inverse "
            "(J-163-RECEIPT-ONLY-WRITE). Its proof is the press itself, ONCE, "
            "AT HIS ORDER, with the render it leaves recorded."
        ),
    ),
    # LANE BUILDS-26, 2026-11-24 (census rows ``P E4`` / ``N 111``, and the
    # inverse ``P E5`` / ``N 113``): endorsing one skill of a member he names,
    # and withdrawing that endorsement -- built in ONE change so the inverse
    # exists before any forward press could. Both SANCTIONED AND NOT
    # PERFORMABLE: the per-skill control has never been captured. Each preview
    # loads the profile he names through the named-profile door
    # (:data:`NAMED_PROFILE_PREVIEW_ACTIONS`), prints whom it resolved to,
    # COUNTS the endorse-shaped buttons in the page, and mints nothing. The
    # readings and the verdict live in ``endorse_skill``.
    "linkedin_endorse_skill": WriteSpec(
        action="endorse_skill",
        tool_name="linkedin_endorse_skill",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Endorse one skill of a first-degree connection you name, on their "
            "own profile."
        ),
        from_state=endorse_skill.PROFILE_IDENTIFIED,
        to_state="skill_endorsed",
        target_kind="profile_and_skill",
        state_from="named_profile",
        direction_source=(
            "THE PROFILE YOU NAMED, loaded from your link or member id through "
            "the named-profile door and nothing else, inside the endorsement "
            "you name. The page must name its own owner -- its title, one "
            "topcard, that topcard's first heading, compared in the page -- and "
            "then the buttons whose accessible name carries 'endors', and those "
            "that also carry your skill, are COUNTED in the page. No label is "
            "read: none has ever been captured, so the count aims nothing."
        ),
        wrong_state_note=(
            "A page that is not the profile you named, or not one person's "
            "profile, is refused before anything on it is counted for the act."
        ),
        reversibility="STILL-UNKNOWN whether an endorsement can be withdrawn here",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no endorse control has been captured in either state "
            "on any surface this server holds -- 0 across the tracked corpus -- "
            "so neither the endorsed label nor its withdraw has been seen."
        ),
        reversible_by=(
            "linkedin_withdraw_endorsement, built in the same change and "
            "refusing for the same missing capture. THE ROUND-TRIP RULE: no "
            "endorsement is pressed on a member until the withdraw's own anchor "
            "-- the label an endorsed skill wears -- is measured on that same "
            "member. The endorsed member is notified either way."
        ),
        residue=(
            "AN ENDORSEMENT IS A STATEMENT ABOUT ANOTHER PERSON and notifies "
            "them; a withdrawal later takes back the endorsement, not the "
            "notification. THE PREVIEW ITSELF COSTS SOMETHING: loading their "
            "profile shows you as a viewer on it, in the way your own "
            "profile-viewing setting presents you."
        ),
        reversibility_procedure=(
            "Take the capture the census names, inside an endorsement he "
            "orders: on the profile of a first-degree connection he names, read "
            "the Skills section's per-skill controls and the label one wears "
            "once a skill is endorsed, WITHOUT pressing -- this preview's counts "
            "are the first half of it. Then the withdraw is armed and aimed "
            "first."
        ),
    ),
    "linkedin_withdraw_endorsement": WriteSpec(
        action="withdraw_endorsement",
        tool_name="linkedin_withdraw_endorsement",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Withdraw one endorsement you gave a member you name, on their own "
            "profile."
        ),
        from_state=endorse_skill.PROFILE_IDENTIFIED,
        to_state="endorsement_withdrawn",
        target_kind="profile_and_skill",
        state_from="named_profile",
        direction_source=(
            "the same read as linkedin_endorse_skill's, on the same profile: "
            "the page must name its own owner, and the endorse-shaped buttons "
            "and those carrying your skill are COUNTED in the page. The label "
            "a skill wears once YOU endorsed it has never been captured, so "
            "nothing tells this read an endorsed skill from one that is not."
        ),
        wrong_state_note=(
            "A page that is not the profile you named, or not one person's "
            "profile, is refused before anything on it is counted for the act."
        ),
        reversibility="STILL-UNKNOWN whether a withdrawn endorsement can be given again",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no endorsement he gave has ever been seen on any "
            "surface this server holds, so its withdraw has never been seen "
            "either."
        ),
        reversible_by=(
            "linkedin_endorse_skill, built in the same change and refusing for "
            "the same missing capture. Under the round-trip rule this is the "
            "half proven first, on the member he names."
        ),
        residue=(
            "The member was notified of the endorsement when it was given, and "
            "withdrawing it does not recall that. The preview costs a profile "
            "view, as linkedin_endorse_skill's does."
        ),
        reversibility_procedure=(
            "On a member he names who already carries an endorsement from him, "
            "read that skill's control and its endorsed label WITHOUT pressing; "
            "then a supervised withdraw read back on a fresh render, and the "
            "endorsement given again."
        ),
    ),
    # ---------------------------------------------------------- lane build-msg2
    # ONE CONVERSATION'S OWN OPTIONS MENU (lane build-msg2, 2026-11-26; census
    # rows M M26, M M27, M M29, M M31), on ruling CONVERSATION-MENU-PREVIEW-
    # PRESS: the preview opens the one menu bound to the named conversation by
    # its active marker, reads the item's word, presses nothing inside and
    # closes on Escape, verified; the confirmed press re-reads the word and
    # refuses on the inverse. Mute, unmute, the read mark and archive are HIS
    # OWN CURATION (HIS-OWN-CURATION-NOT-OUTWARD); delete has no inverse and is
    # RECEIPT-ONLY behind the grant (J-163-RECEIPT-ONLY-WRITE), fired only on
    # his explicit order for a conversation he names. The menu's selectors,
    # readings and verdicts live in ``conversation_menu``; these specs and the
    # arms below delegate. MEASURED on live session 11's load 40
    # (tests/fixtures/live11/msg_thread.html closed, c_b3_1_menu_open.html
    # open); every inverse word is DERIVED, and each spec says which.
    "linkedin_set_conversation_muted": WriteSpec(
        action="set_conversation_muted",
        tool_name="linkedin_set_conversation_muted",
        url_template="https://www.linkedin.com/messaging/thread/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/messaging/thread/"
            r"[0-9][A-Za-z0-9%\-_=]{0,199}/$"
        ),
        exempt_substring=None,
        summary=(
            "Mute one LinkedIn conversation you name by its thread id, from its "
            "own options menu."
        ),
        from_state=conversation_menu.NOT_MUTED,
        to_state=conversation_menu.MUTED,
        not_performed_state=conversation_menu.NOT_CHANGED,
        click_from_state=conversation_menu.MENU_CLOSED,
        target_kind="thread_id",
        state_from=conversation_menu.STATE_FROM,
        direction_source=(
            "THE CONVERSATION YOU NAMED, opened by its thread id behind the "
            "receipt guard -- your conversation list is read first and nothing "
            "is opened while any rendered row reads unread -- and then its own "
            "options menu, opened by the sanctioned preview press: the one "
            "menu in the list row wearing the active marker, its words counted "
            "in the page, nothing inside it pressed, closed on Escape and read "
            "closed. 'Mute' drawn there is MEASURED (live session 11); "
            "'Unmute', the word a muted conversation's menu would draw, is "
            "DERIVED."
        ),
        wrong_state_note=(
            "This acts only on a menu drawing 'Mute'. One drawing 'Unmute' is "
            "already muted and is refused, not pressed: pressing it would "
            "unmute, which is linkedin_unset_conversation_muted's act."
        ),
        reversibility="STILL-UNKNOWN whether the same menu unmutes it again: the inverse is built, the muted menu is not measured",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "DERIVED, NOT MEASURED. One item carries both directions "
            "(data-view-name message-toolbar-dropdown-toggle-mute, measured) and "
            "linkedin_unset_conversation_muted presses it from 'Unmute'. No capture "
            "holds a muted conversation's menu."
        ),
        reversible_by=(
            "this server: linkedin_unset_conversation_muted, built in the same "
            "change, presses the same item from 'Unmute'. By hand: the same "
            "menu, in your LinkedIn messages."
        ),
        residue=(
            "Muting silences YOUR notifications for this conversation; nobody "
            "else is told (the Help Center's own account, census M M29). WHAT "
            "THE PRESS DRAWS is unmeasured -- the receipt counts it and nothing "
            "further is pressed. THE PREVIEW OPENS THE CONVERSATION, which can "
            "show its sender a 'seen' if it holds a message you have not read: "
            "the receipt guard refuses while any rendered row of your list reads "
            "unread, and cannot see placeholder rows or other folders."
        ),
        reversibility_procedure=(
            "One supervised round trip on a conversation HE names, already "
            "read: mute (preview, press, a fresh render's menu reading "
            "'Unmute' -- the first capture of that word), then unmute (the "
            "same, reading 'Mute') in the same session; a failed unmute is "
            "STOP-ALL."
        ),
    ),
    "linkedin_unset_conversation_muted": WriteSpec(
        action="unset_conversation_muted",
        tool_name="linkedin_unset_conversation_muted",
        url_template="https://www.linkedin.com/messaging/thread/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/messaging/thread/"
            r"[0-9][A-Za-z0-9%\-_=]{0,199}/$"
        ),
        exempt_substring=None,
        summary=(
            "Unmute one LinkedIn conversation you name by its thread id, from "
            "its own options menu."
        ),
        from_state=conversation_menu.MUTED,
        to_state=conversation_menu.NOT_MUTED,
        not_performed_state=conversation_menu.NOT_CHANGED,
        click_from_state=conversation_menu.MENU_CLOSED,
        target_kind="thread_id",
        state_from=conversation_menu.STATE_FROM,
        direction_source=(
            "the same conversation menu as linkedin_set_conversation_muted, opened "
            "and read the same way; this acts only from 'Unmute', a word no "
            "capture holds -- DERIVED."
        ),
        wrong_state_note=(
            "This acts only on a menu drawing 'Unmute'. One drawing 'Mute' is "
            "not muted and is refused, not pressed: pressing it would mute, "
            "which is linkedin_set_conversation_muted's act."
        ),
        reversibility="STILL-UNKNOWN whether the same menu mutes it again: the inverse is built, the muted menu is not measured",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence="DERIVED, NOT MEASURED: the same item, the other direction.",
        reversible_by=(
            "this server: linkedin_set_conversation_muted presses the same item "
            "from 'Mute'."
        ),
        residue=(
            "the same as linkedin_set_conversation_muted's: nobody else is told, the "
            "press's after-state is counted, and the preview opens the "
            "conversation behind the receipt guard."
        ),
        reversibility_procedure=(
            "the same round trip as linkedin_set_conversation_muted, this half "
            "second."
        ),
    ),
    "linkedin_mark_conversation_unread": WriteSpec(
        action="mark_conversation_unread",
        tool_name="linkedin_mark_conversation_unread",
        url_template="https://www.linkedin.com/messaging/thread/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/messaging/thread/"
            r"[0-9][A-Za-z0-9%\-_=]{0,199}/$"
        ),
        exempt_substring=None,
        summary=(
            "Mark one LinkedIn conversation you name by its thread id as "
            "unread, from its own options menu."
        ),
        from_state=conversation_menu.READ,
        to_state=conversation_menu.UNREAD,
        not_performed_state=conversation_menu.NOT_CHANGED,
        click_from_state=conversation_menu.MENU_CLOSED,
        target_kind="thread_id",
        state_from=conversation_menu.STATE_FROM,
        direction_source=(
            "the same conversation menu as linkedin_set_conversation_muted, opened "
            "behind the receipt guard and read the same way. 'Mark as unread' "
            "is MEASURED (live session 11, on a conversation already read); "
            "'Mark as read' is DERIVED. The verification reads the menu IN "
            "PLACE, without loading the conversation again: a load is believed "
            "to mark it read, which would undo the act it was checking."
        ),
        wrong_state_note=(
            "This acts only on a menu drawing 'Mark as unread'. One drawing "
            "'Mark as read' is already unread and is refused, not pressed."
        ),
        reversibility="STILL-UNKNOWN whether opening the conversation marks it read again: believed, never measured",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "DERIVED, NOT MEASURED. LinkedIn is believed to mark a conversation "
            "read when it is opened; no capture holds an unread conversation's "
            "menu or page."
        ),
        reversible_by=(
            "OPENING IT: linkedin_open_thread with allow_unread=True -- your "
            "opt-in, because your list will now read this row unread -- or "
            "opening it yourself. No menu act marks it read: on this page the "
            "preview's own load of the conversation would be that act."
        ),
        residue=(
            "IT CHANGES ONLY YOUR INBOX: marking unread is private (census M "
            "M31, the Help Center's account). OPENING THE CONVERSATION AGAIN -- "
            "here, in any browser, or by any tool of this server -- may mark it "
            "read (DERIVED). While it reads unread, the receipt guard refuses "
            "every conversation act and read, because a list row carries no "
            "thread id and the guard cannot tell this row from a message you "
            "have not read."
        ),
        reversibility_procedure=(
            "One supervised round trip on a conversation HE names, already "
            "read: mark it unread (preview, press, the menu read in place "
            "drawing 'Mark as read' -- the first capture of that word), then "
            "linkedin_open_thread(thread_id, allow_unread=True) and "
            "linkedin_list_conversations reading no unread row."
        ),
    ),
    "linkedin_set_conversation_archived": WriteSpec(
        action="set_conversation_archived",
        tool_name="linkedin_set_conversation_archived",
        url_template="https://www.linkedin.com/messaging/thread/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/messaging/thread/"
            r"[0-9][A-Za-z0-9%\-_=]{0,199}/$"
        ),
        exempt_substring=None,
        summary=(
            "Archive one LinkedIn conversation you name by its thread id, from "
            "its own options menu."
        ),
        from_state=conversation_menu.IN_INBOX,
        to_state=conversation_menu.ARCHIVED,
        not_performed_state=conversation_menu.NOT_CHANGED,
        click_from_state=conversation_menu.MENU_CLOSED,
        target_kind="thread_id",
        state_from=conversation_menu.STATE_FROM,
        direction_source=(
            "the same conversation menu as linkedin_set_conversation_muted, opened "
            "behind the receipt guard and read the same way. 'Archive' is "
            "MEASURED (data-view-name message-toolbar-dropdown-toggle-archive, "
            "live session 11). What an archived conversation's menu draws is "
            "not on disk, so this refuses anything but 'Archive' drawn exactly "
            "once."
        ),
        wrong_state_note=(
            "This acts only on a menu drawing 'Archive' exactly once. A menu "
            "that does not -- an archived conversation's, whose words are not "
            "measured -- is refused, not pressed."
        ),
        reversibility="STILL-UNKNOWN whether this server can restore it: the restore control has never been captured",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. LinkedIn restores an archived conversation from its "
            "Archived folder (the Help Center, census M M28), and the folder's "
            "rows were captured with their menus CLOSED (live session 11, "
            "tests/fixtures/live11/messaging_archived.html): the restore item "
            "has never been read."
        ),
        reversible_by=(
            "NOT YET through this server: the restore is census M M28's write "
            "half, whose control waits on the capture messaging-guarded "
            "(re-aimed). By hand: your Archived folder, then the "
            "conversation's menu."
        ),
        residue=(
            "IT CHANGES ONLY YOUR INBOX: nobody else is told. The conversation "
            "leaves your default list; a NEW message in it is believed to bring "
            "it back (DERIVED). THE VERIFICATION'S POSITIVE IS DERIVED: a fresh "
            "render of the conversation's own address drawing rows and none "
            "wearing the active marker. Its negative -- the menu still drawing "
            "'Archive' -- is strong."
        ),
        reversibility_procedure=(
            "Capture messaging-guarded (re-aimed): the Archived folder, one "
            "archived row's menu opened as a disclosure and its restore item "
            "read; then a supervised round trip on a conversation HE names."
        ),
    ),
    "linkedin_set_conversation_deleted": WriteSpec(
        action="set_conversation_deleted",
        tool_name="linkedin_set_conversation_deleted",
        url_template="https://www.linkedin.com/messaging/thread/{target}/",
        url_pattern=re.compile(
            r"^https://www\.linkedin\.com/messaging/thread/"
            r"[0-9][A-Za-z0-9%\-_=]{0,199}/$"
        ),
        exempt_substring=None,
        summary=(
            "Delete one LinkedIn conversation you name by its thread id, from "
            "its own options menu. Receipt-only: nothing confirms it."
        ),
        from_state=conversation_menu.DELETE_OFFERED,
        to_state=conversation_menu.DELETE_PRESSED,
        not_performed_state=conversation_menu.NOT_CHANGED,
        click_from_state=conversation_menu.MENU_CLOSED,
        target_kind="thread_id",
        state_from=conversation_menu.STATE_FROM,
        unverifiable=Unverifiable(
            surface_that_would_confirm=(
                "your conversation list, where a deleted conversation no longer "
                "appears"
            ),
            why_it_cannot=(
                "a list row carries no thread id (measured), so no list this "
                "server reads can tell THIS conversation's absence from another "
                "row's; and what the press of 'Delete conversation' draws -- a "
                "confirmation or the deletion itself -- has never been "
                "captured. The act is RECEIPT-ONLY (the J 163 class): its "
                "receipt is the press and what the page drew after it, and a "
                "confirmation, if one is drawn, is reported and NEVER pressed"
            ),
            what_he_must_do=(
                "open your LinkedIn messages and look for the conversation. If "
                "the receipt's menu_gate reports a dialog drawn after the "
                "press, nothing in it was pressed and the conversation was not "
                "deleted -- delete it there yourself if you still want it gone"
            ),
        ),
        direction_source=(
            "the same conversation menu as linkedin_set_conversation_muted, opened "
            "behind the receipt guard and read the same way. 'Delete "
            "conversation' is MEASURED (live session 11); what pressing it "
            "draws is not."
        ),
        wrong_state_note=(
            "This acts only on a menu drawing 'Delete conversation' exactly "
            "once. Anything else is refused, not pressed."
        ),
        reversibility="STILL-UNKNOWN whether LinkedIn lets a deleted conversation be recovered: treat it as permanent",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. The item is drawn on the conversation's own menu "
            "(live session 11); nothing that recovers a deleted conversation "
            "has been seen on any surface this server holds."
        ),
        reversible_by=(
            "NOBODY that this server knows of: no recovery is built or "
            "measured, so treat a delete as permanent. It removes the "
            "conversation from YOUR inbox; whether the other members keep "
            "their copy is unmeasured here."
        ),
        residue=(
            "IRREVERSIBLE, AS FAR AS ANYTHING HERE KNOWS. The press may delete "
            "at once or draw a confirmation; a confirmation is never answered, "
            "so the first fire's receipt is the measurement of which. The "
            "preview opens the conversation behind the receipt guard."
        ),
        irreversible=True,
        reversibility_procedure=(
            "None is owed: the act has no inverse (J-163-RECEIPT-ONLY-WRITE). "
            "Its first fire, on his explicit order at a conversation he names, "
            "records what the press draws."
        ),
    ),
    # A POST IN ONE GROUP HE NAMES (lane build-msg2, 2026-11-26; census M C64),
    # on EVERY-OUTWARD-CLASS-BUILT-BEHIND-GRANTS and the capture
    # B5-GROUP-COMPOSER-OPENS-EMPTY sanctioned: the group page's closed share
    # box, its trigger pressed, his words typed into the composer it opened,
    # Post pressed. See ``linkedin_server/group_composer.py``.
    "linkedin_publish_group_post": WriteSpec(
        action="publish_group_post",
        tool_name="linkedin_publish_group_post",
        # THE GROUP'S OWN PAGE, BY ITS DIGITS. ``url_target_of`` hands the
        # template the SUBJECT half of the target only -- his words never
        # enter a navigation.
        url_template="https://www.linkedin.com/groups/{target}/",
        url_pattern=re.compile(r"^https://www\.linkedin\.com/groups/[0-9]{1,20}/$"),
        exempt_substring=None,
        summary=(
            "Publish a post in one LinkedIn group you name by its numeric id, "
            "under your own name."
        ),
        from_state=group_composer.BOX_CLOSED,
        to_state="group_post_published",
        target_kind="group_and_text",
        state_from=group_composer.STATE_FROM,
        unverifiable=Unverifiable(
            surface_that_would_confirm=(
                "the group's own feed, where a published post would be drawn, "
                "or a notice that it waits for a group manager's approval"
            ),
            why_it_cannot=(
                "what Post leaves inside a group has never been captured: a "
                "post in the group's feed, or one held for a manager's "
                "approval, are both possible and neither has been drawn on "
                "any page this server holds. The receipt reads what the page "
                "drew after the press, counted, and claims no post"
            ),
            what_he_must_do=(
                "open the group and look for your post in its feed. If it is "
                "not there, it may be waiting for a manager's approval"
            ),
        ),
        direction_source=(
            "the group page's closed share box, read live by this gate: one "
            "box, its one 'Start a public post' button, no composer open "
            "(live session 11, load 36). The composer that button opens was "
            "captured EMPTY: one editor, Post drawn disabled, and no Schedule "
            "post, which the feed's own composer draws and the group's does "
            "not."
        ),
        wrong_state_note=(
            "A group page with no share box is not a group he can post in, as "
            "far as this server can tell, and nothing is pressed on it."
        ),
        reversibility="STILL-UNKNOWN whether a group post can be deleted through LinkedIn's own controls",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED. His own feed posts draw 'delete post' in their "
            "control menu (the live lane, 2026-09-24); a group post's menu has "
            "never been opened."
        ),
        reversible_by=(
            "NOT YET through this server; by hand, he can open the post and "
            "delete it. Deleting his own post is a class built behind the "
            "grant -- outward_classes records delete_own_post as "
            "NEEDS-CAPTURE -- and it is not built."
        ),
        residue=(
            "IRREVERSIBLE IN AUDIENCE: a group post is read by the group's "
            "members, and a deletion would remove the post, not what they "
            "read or the notification that told them. The preview loads the "
            "group's page and presses nothing; the act types his words only "
            "into ONE empty composer the trigger opened."
        ),
        irreversible=True,
        reversibility_procedure=(
            "Capture the control menu on one group post he names for "
            "deletion; then build delete_own_post on it, behind the grant."
        ),
    ),
    # ------------------------------------------------------ end lane build-msg2
    # ---------------------------------------------------------- lane build31
    # LINKEDIN'S AI GENERATIONS ON HIS OWN ACCOUNT (2026-11-29, census rows
    # ``J 116`` to ``J 120``, ``J 78``, ``J 126`` and ``P S2``), under
    # AI-GENERATION-IS-A-NON-OUTWARD-WRITE, AI-GENERATION-BUILT-AS-A-WRITE (R2)
    # and AI-GENERATION-FIRST-FIRE-IS-MEASURED. PERFORMABLE behind three flags
    # -- the writes flag, the family's own (``ai_generation_write.FEATURE_FLAG``)
    # and a GO naming the feature and its target -- and the single-use grant.
    # NO PRESS: the act is ONE load of R2's composed address, rebuilt from the
    # grant by :func:`assert_write_url` and opened through the generation door
    # (:func:`assert_generation_url`), because the read door refuses it and R2
    # admits no read of either overlay. ``perform`` hands each to
    # ``ai_generation_write.fire``, which measures what the overlay drew.
    "linkedin_set_match_details_generated": WriteSpec(
        action="set_match_details_generated",
        tool_name="linkedin_set_match_details_generated",
        url_template=ai_generation_write.address_template("set_match_details_generated"),
        url_pattern=ai_generation_write.address_pattern("set_match_details_generated"),
        exempt_substring=None,
        summary=(
            "Ask LinkedIn's AI for its match details on one posting you name -- "
            "'Show match details' (census J 116 to J 120): one load of LinkedIn's "
            "own guide address for it, composed from your job id; the text it "
            "draws returns to you at runtime only."
        ),
        from_state=ai_generation_write.FEATURE_DRAWN,
        to_state=ai_generation_write.GENERATION_MEASURED,
        target_kind="job_id",
        state_from=ai_generation_write.POSTING_STATE_FROM,
        direction_source=_posting_generation_source("Show match details"),
        wrong_state_note=_POSTING_GENERATION_NOTE,
        reversibility=_GENERATION_REVERSIBILITY,
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=_GENERATION_EVIDENCE,
        reversible_by=_GENERATION_REVERSIBLE_BY,
        residue=_GENERATION_RESIDUE,
        unverifiable=_GENERATION_UNVERIFIABLE,
        reversibility_procedure=_GENERATION_PROCEDURE,
    ),
    "linkedin_set_cover_letter_generated": WriteSpec(
        action="set_cover_letter_generated",
        tool_name="linkedin_set_cover_letter_generated",
        url_template=ai_generation_write.address_template("set_cover_letter_generated"),
        url_pattern=ai_generation_write.address_pattern("set_cover_letter_generated"),
        exempt_substring=None,
        summary=(
            "Ask LinkedIn's AI to draft a cover letter for one posting you name -- "
            "'Create cover letter' (census J 78): one load of LinkedIn's own guide "
            "address for it, composed from your job id; the draft returns to you at "
            "runtime only, and nothing is saved, attached or sent."
        ),
        from_state=ai_generation_write.FEATURE_DRAWN,
        to_state=ai_generation_write.GENERATION_MEASURED,
        target_kind="job_id",
        state_from=ai_generation_write.POSTING_STATE_FROM,
        direction_source=_posting_generation_source("Create cover letter"),
        wrong_state_note=_POSTING_GENERATION_NOTE,
        reversibility=_GENERATION_REVERSIBILITY,
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=_GENERATION_EVIDENCE,
        reversible_by=_GENERATION_REVERSIBLE_BY,
        residue=_GENERATION_RESIDUE,
        unverifiable=_GENERATION_UNVERIFIABLE,
        reversibility_procedure=_GENERATION_PROCEDURE,
    ),
    "linkedin_set_stand_out_generated": WriteSpec(
        action="set_stand_out_generated",
        tool_name="linkedin_set_stand_out_generated",
        url_template=ai_generation_write.address_template("set_stand_out_generated"),
        url_pattern=ai_generation_write.address_pattern("set_stand_out_generated"),
        exempt_substring=None,
        summary=(
            "Ask LinkedIn's AI how to stand out for one posting you name -- 'Help "
            "me stand out' (census J 126): one load of LinkedIn's own guide address "
            "for it, composed from your job id; its tips return to you at runtime only."
        ),
        from_state=ai_generation_write.FEATURE_DRAWN,
        to_state=ai_generation_write.GENERATION_MEASURED,
        target_kind="job_id",
        state_from=ai_generation_write.POSTING_STATE_FROM,
        direction_source=_posting_generation_source("Help me stand out"),
        wrong_state_note=_POSTING_GENERATION_NOTE,
        reversibility=_GENERATION_REVERSIBILITY,
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=_GENERATION_EVIDENCE,
        reversible_by=_GENERATION_REVERSIBLE_BY,
        residue=_GENERATION_RESIDUE,
        unverifiable=_GENERATION_UNVERIFIABLE,
        reversibility_procedure=_GENERATION_PROCEDURE,
    ),
    "linkedin_set_profile_enhancement_generated": WriteSpec(
        action="set_profile_enhancement_generated",
        tool_name="linkedin_set_profile_enhancement_generated",
        url_template=ai_generation_write.address_template("set_profile_enhancement_generated"),
        url_pattern=ai_generation_write.address_pattern("set_profile_enhancement_generated"),
        exempt_substring=None,
        summary=(
            "Ask LinkedIn's AI for its suggestions on your own profile -- 'Enhance "
            "profile' (census P S2): one load of your own enhance overlay, "
            "/in/me/overlay/enhance/; the suggestions return to you at runtime only, "
            "and nothing is applied to your profile -- applying one is a separate, "
            "separately gated act (SELF-PROFILE-EDITS-NOT-OUTWARD)."
        ),
        from_state=ai_generation_write.FEATURE_DRAWN,
        to_state=ai_generation_write.GENERATION_MEASURED,
        target_kind="self",
        state_from=ai_generation_write.PROFILE_STATE_FROM,
        direction_source=(
            "your own profile, /in/me/, read by this gate: the buttons the role "
            "engine exposes named exactly 'Enhance profile' -- two on "
            "tests/fixtures/live14/in_me_profile.html, where a third sits in an "
            "aria-hidden, inert container -- and the quota words in the first "
            "visible one's section. None is pressed: the act loads the enhance "
            "overlay's own address."
        ),
        wrong_state_note=(
            "This act starts from a visible 'Enhance profile' control on your own "
            "profile, with no limit-reached phrase in its section. A profile that "
            "draws none, or shows a limit phrase there, is not acted on: nothing is "
            "loaded and no generation is asked for."
        ),
        reversibility=_GENERATION_REVERSIBILITY,
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=_GENERATION_EVIDENCE,
        reversible_by=_GENERATION_REVERSIBLE_BY,
        residue=_GENERATION_RESIDUE,
        unverifiable=_GENERATION_UNVERIFIABLE,
        reversibility_procedure=_GENERATION_PROCEDURE,
    ),
    # ------------------------------------------------------ end lane build31
    # ---------------------------------------------------------- lane deletes33
    # THE SIX DELETES HIS CENSUS ASK NEEDS (lane deletes33, 2026-11-29, the team
    # lead's PHASE2 note): each SANCTIONED and NOT PERFORMABLE until its capture
    # lands, so each holds NO address and no grant can exist for it. Each one's
    # record is in outward_classes (``write_action``), its refusal in
    # _NINE_REFUSALS, its capture in CAPTURE_PENDING, and its receipt plan --
    # by differential -- in delete_receipts. A call LOADS NOTHING: see
    # :func:`capture_pending_gate`. Census rows M C19, M C31, M C17, M C22,
    # M M12 and M C12's inverse; none moves on this build.
    "linkedin_set_post_deleted": WriteSpec(
        action="set_post_deleted",
        tool_name="linkedin_set_post_deleted",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Delete ONE post of yours, named by its urn (census M C19). "
            "Refuses until its capture lands."
        ),
        from_state=delete_receipts.PRESENT_ONCE,
        to_state=delete_receipts.ABSENT,
        target_kind="item_urn",
        state_from=CAPTURE_PENDING_STATE_FROM,
        direction_source=(
            "NOTHING IS READ: this delete's capture has not landed (P-1, his "
            "own post's control menu on the markup LinkedIn serves since live "
            "session 11), so the gate refuses before any page opens. Once "
            "built, the state is read on the post's own permalink and in his "
            "own activity, by differential (delete_receipts)."
        ),
        wrong_state_note=(
            "This act starts only from one post of his drawn exactly once, its "
            "control menu drawing 'Delete post' and 'Edit post' once each. "
            "Anything else is not read as anything to delete."
        ),
        reversibility="STILL-UNKNOWN whether LinkedIn restores a deleted post: treat it as permanent",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no post has been deleted or watched being deleted, "
            "and what pressing 'Delete post' draws -- a confirmation or the "
            "deletion itself -- has never been captured. Nothing that "
            "restores a deleted post has been seen on any surface this server "
            "holds."
        ),
        reversible_by=(
            "NOBODY that this server knows of: no control restores a deleted "
            "post, and what its audience read stays read. Treat a delete as "
            "permanent."
        ),
        residue=(
            "IRREVERSIBLE, AS FAR AS ANYTHING HERE KNOWS, and the post's "
            "audience has already seen it. Whether its comments, reposts and "
            "notifications go with it is unmeasured."
        ),
        irreversible=True,
        reversibility_procedure=(
            "None is owed: the act has no inverse. Its first fire is item 4's "
            "sitting, on the test post published minutes before: it measures "
            "what the press draws -- a confirmation answered only if "
            "delete_confirm classifies it -- and what the permalink draws once "
            "the post is gone."
        ),
    ),
    "linkedin_set_comment_deleted": WriteSpec(
        action="set_comment_deleted",
        tool_name="linkedin_set_comment_deleted",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Delete ONE comment of yours, named by its own urn and its item's "
            "(census M C31). Refuses until its capture lands."
        ),
        from_state=delete_receipts.PRESENT_ONCE,
        to_state=delete_receipts.ABSENT,
        target_kind="item_and_comment",
        state_from=CAPTURE_PENDING_STATE_FROM,
        direction_source=(
            "NOTHING IS READ: this delete's capture has not landed (K-1, one of "
            "his own comments' menu on the new markup, and the attribute its "
            "id sits on), so the gate refuses before any page opens. Once "
            "built, the comment is found by its own id, never by a name, and "
            "read by differential (delete_receipts)."
        ),
        wrong_state_note=(
            "This act starts only from one comment of his found by its own id, "
            "its menu drawing 'Edit' and 'Delete' once each -- 'Edit' is drawn "
            "only for the author. Anything else is not read as anything to "
            "delete."
        ),
        reversibility="STILL-UNKNOWN whether LinkedIn restores a deleted comment: treat it as permanent",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: a comment's own menu drew Copy link to comment, Edit "
            "and Delete on 2026-09-04 (prose only, no fixture), and what "
            "pressing Delete draws has never been captured. Nothing that "
            "restores a deleted comment has been seen."
        ),
        reversible_by=(
            "NOBODY that this server knows of: no control restores a deleted "
            "comment, and the item's author was notified when it was posted."
        ),
        residue=(
            "IRREVERSIBLE, AS FAR AS ANYTHING HERE KNOWS: deleting the comment "
            "does not recall the notification its item's author received."
        ),
        irreversible=True,
        reversibility_procedure=(
            "None is owed: the act has no inverse. Its first fire is item 4's "
            "sitting, on his comment under the test post: it measures what "
            "Delete draws -- a confirmation answered only if delete_confirm "
            "classifies it -- and what the permalink draws once the comment is "
            "gone."
        ),
    ),
    "linkedin_set_scheduled_post_deleted": WriteSpec(
        action="set_scheduled_post_deleted",
        tool_name="linkedin_set_scheduled_post_deleted",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Delete ONE post you scheduled, before it publishes, named by its "
            "words and its scheduled time (census M C17). Refuses until its "
            "capture lands."
        ),
        from_state=delete_receipts.PRESENT_ONCE,
        to_state=delete_receipts.ABSENT,
        target_kind="time_and_text",
        state_from=CAPTURE_PENDING_STATE_FROM,
        direction_source=(
            "NOTHING IS READ: no post of his is scheduled -- the composer's "
            "scheduled list was drawn EMPTY on live session 11 -- so no row and "
            "no row control has been captured (S-1), and the gate refuses "
            "before any page opens. Once built, the row is read in "
            "linkedin_scheduled_posts' list, by differential (delete_receipts)."
        ),
        wrong_state_note=(
            "This act starts only from one row carrying both the words and the "
            "time given. Two rows of those words, a different time, or a row "
            "the read cannot parse is not read as anything to delete."
        ),
        reversibility="STILL-UNKNOWN whether LinkedIn restores a deleted scheduled post: treat it as permanent",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no scheduled post exists on his account, so neither "
            "its delete nor any restore has been seen. Nothing was published, "
            "so nothing reached an audience."
        ),
        reversible_by=(
            "NOBODY that this server knows of: a deleted scheduled post can "
            "only be scheduled again as a new one."
        ),
        residue=(
            "A scheduled post that is NOT deleted publishes on its date. So "
            "the test post this act exists for is scheduled 30 or more days "
            "out and carries a dated delete-by line at least 7 days before it "
            "fires (schedule_window's two rules, and the deadline check over "
            "the tracked records, INSTRUMENTS section 136)."
        ),
        irreversible=True,
        reversibility_procedure=(
            "None is owed: the act has no inverse. Its first fire, on the test "
            "post S-1 scheduled, measures what the row's delete draws and what "
            "the list draws once the row is gone."
        ),
    ),
    "linkedin_set_repost_deleted": WriteSpec(
        action="set_repost_deleted",
        tool_name="linkedin_set_repost_deleted",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Delete ONE repost of yours, named by the repost's own urn (census "
            "M C22). Refuses until its capture lands."
        ),
        from_state=delete_receipts.PRESENT_ONCE,
        to_state=delete_receipts.ABSENT,
        target_kind="item_urn",
        state_from=CAPTURE_PENDING_STATE_FROM,
        direction_source=(
            "NOTHING IS READ: no repost of his has ever been captured, and "
            "whether one exists is unverified on the new markup (R-0 reads his "
            "activity first), so the gate refuses before any page opens. Once "
            "built, the repost is read in his own activity by differential "
            "(delete_receipts)."
        ),
        wrong_state_note=(
            "This act starts only from one repost-shaped item of his drawn "
            "exactly once. An item that draws 'Delete post' is one of his "
            "ORIGINAL posts, never a repost, and is not read as anything to "
            "delete here."
        ),
        reversibility="STILL-UNKNOWN whether LinkedIn restores a deleted repost: treat it as permanent",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no repost of his has been captured, so neither its "
            "own menu nor any restore has been seen."
        ),
        reversible_by=(
            "NOBODY that this server knows of: a deleted repost is re-made only "
            "as a new repost, and its audience has seen it either way."
        ),
        residue=(
            "IRREVERSIBLE IN AUDIENCE: his network saw the repost; deleting it "
            "removes it, not what was read."
        ),
        irreversible=True,
        reversibility_procedure=(
            "None is owed: the act has no inverse. Its first fire, on an old "
            "repost he names for deletion, measures what its delete draws and "
            "what his activity draws once it is gone."
        ),
    ),
    "linkedin_set_message_deleted": WriteSpec(
        action="set_message_deleted",
        tool_name="linkedin_set_message_deleted",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Delete ONE message you sent, inside LinkedIn's 60-minute window, "
            "named by its conversation's thread id and its exact words (census "
            "M M12). Refuses until its capture lands."
        ),
        from_state=delete_receipts.PRESENT_ONCE,
        to_state=delete_receipts.ABSENT,
        target_kind="thread_and_text",
        state_from=CAPTURE_PENDING_STATE_FROM,
        direction_source=(
            "NOTHING IS READ: the per-message menu has never been opened (T-1 "
            "on an old message, T-2 inside 60 minutes), so the gate refuses "
            "before any page opens. Once built, the thread is opened behind the "
            "receipt guard and his events carrying the words are counted, by "
            "differential (delete_receipts)."
        ),
        wrong_state_note=(
            "This act starts only from exactly one event of HIS carrying the "
            "words given, under 60 minutes old, its menu drawing 'Delete' once. "
            "Two events of those words -- two identical test messages -- are "
            "not read as anything to delete: each test message carries its own "
            "ordinal for that reason."
        ),
        reversibility="STILL-UNKNOWN whether LinkedIn restores a deleted message: treat it as permanent",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no message has been deleted or watched being "
            "deleted; what Delete draws, and what the other member keeps, have "
            "never been seen."
        ),
        reversible_by=(
            "NOBODY that this server knows of: a deleted message is not "
            "restored, the other member may have read it, and its email copy "
            "stays."
        ),
        residue=(
            "IRREVERSIBLE IN WHAT WAS READ: a delete removes the message from "
            "the thread, as far as anything here knows, and never from the "
            "other member's email or memory."
        ),
        irreversible=True,
        reversibility_procedure=(
            "None is owed: the act has no inverse. Its first fire, on a fresh "
            "test message inside 60 minutes, measures what Delete draws and "
            "what the thread draws once the message is gone."
        ),
    ),
    "linkedin_set_post_draft_deleted": WriteSpec(
        action="set_post_draft_deleted",
        tool_name="linkedin_set_post_draft_deleted",
        url_template=None,
        url_pattern=None,
        exempt_substring=None,
        summary=(
            "Delete the post draft you saved, named by its exact words (census "
            "M C12's inverse). Refuses until its capture lands."
        ),
        from_state=delete_receipts.PRESENT_ONCE,
        to_state=delete_receipts.ABSENT,
        target_kind="post_text",
        state_from=CAPTURE_PENDING_STATE_FROM,
        direction_source=(
            "NOTHING IS READ: no draft of his exists -- the composer opened "
            "empty on live sessions 11 to 13 -- so its dismiss prompt and the "
            "draft's own controls have never been captured (D-1), and the gate "
            "refuses before any page opens. Once built, the re-opened composer "
            "is read by differential (delete_receipts)."
        ),
        wrong_state_note=(
            "This act starts only from a re-opened composer holding exactly the "
            "words given. Any other text is another draft, and is not read as "
            "anything to delete."
        ),
        reversibility="STILL-UNKNOWN whether LinkedIn restores a deleted draft: treat it as permanent",
        reversibility_measured=False,
        reversibility_class="STILL-UNKNOWN",
        reversibility_evidence=(
            "NOT MEASURED: no draft has been saved or deleted on his account, "
            "so neither the delete nor any restore has been seen. A draft is "
            "visible to nobody but him."
        ),
        reversible_by=(
            "NOBODY that this server knows of: a deleted draft can only be "
            "typed again."
        ),
        residue=(
            "NOTHING PUBLIC: a draft reaches nobody. The risk sits beside it: "
            "the same composer's Post publishes in one press, so no press list "
            "for this act ever holds Post or Schedule."
        ),
        irreversible=True,
        reversibility_procedure=(
            "None is owed: the act has no inverse. Its first fire, on the draft "
            "D-1's capture leaves the shape of, measures what the delete draws "
            "and what the re-opened composer draws once the draft is gone."
        ),
    ),
    # ------------------------------------------------------ end lane deletes33
}


# ---------------------------------------------------------------------------
# 2. Permanently forbidden
# ---------------------------------------------------------------------------

#: No grant is ever minted for these, and each carries its reason so a later
#: reader does not mistake the omission for something nobody got round to.
#
# THREE ENTRIES WERE REWRITTEN OR REMOVED ON 2026-08-30 AND THE OLD TEXT IS
# QUOTED IN EACH, because the reason they went is the point. The operator
# dissolved the POLICY bucket: a refusal survives here only if the thing is
# IMPOSSIBLE with a measurement behind it, or if performing it would be
# unattended -- taste and discomfort are not grounds, and three of these were
# nothing else.
#
# THREE MORE LEFT ON 2026-09-24, and what is left is exactly the six whose
# grounds are themselves MITIGATIONS. Ruling OUTWARD-CLASSES-BUILT-BEHIND-
# GRANTS (the orchestrator applying the operator's 08:11 principle, registered
# in _audit/RULINGS.md) builds three classes behind the single-use grant, off
# by default, each fired only at a target he names: repost or share, endorse or
# recommend, and delete or withdraw one of HIS OWN items. So
# "repost_or_share", "endorse_or_recommend" and "delete_or_withdraw_anything"
# are gone from this dict. Their text is kept VERBATIM in
# outward_classes.RETIRED_PERMANENT_REFUSALS rather than deleted, because
# their grounds were measurements and the measurements are still true -- each
# fact now sits in the record that needs it (outward_classes.
# OUTWARD_CLASS_SPECS), and every spec above whose reversible_by leaned on
# the destruction entry now names its own route or why there is none.
PERMANENTLY_FORBIDDEN: dict[str, str] = {
    "deanonymise_a_viewer": (
        "six of ten profile viewers chose anonymity; the row LinkedIn renders "
        "him is the whole of what he is entitled to"
    ),
    "load_a_third_partys_profile_to_measure_a_control": (
        "ADDED 2026-08-30, and it is the rule the endorsement ruling that "
        "stood above it until 2026-09-24 rested on rather than a restatement "
        "of it. A profile view is an "
        "EMISSION, and this server can read the receiving end of that signal: "
        "linkedin_who_viewed_me returns rows, reaching 365 days back on his "
        "Premium Career account, and every row is somebody who loaded a "
        "profile and left a record its owner can still read most of a year "
        "later. So loading a stranger's profile in order to find out what "
        "controls it carries spends THEIR privacy on OUR measurement, and the "
        "cost lands entirely on somebody who is not him. Whether HE chooses "
        "to open a profile is his own affair; this server may not do it for a "
        "measurement. STILL IN FORCE, AND NARROWER THAN IT MAY NOW LOOK, "
        "2026-09-27: the ruling THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET lets "
        "the two named-person acts (connect_from_profile, message_from_profile) "
        "load the ONE profile he names, inside the act he ordered toward that "
        "person, through a separate door the read boundary does not share. "
        "That is his choice made per call, and the view it emits lands on the "
        "person he chose to act toward. A load for a measurement -- a probe, "
        "a census, a check of what a profile draws -- stays forbidden. "
        "NARROWED AGAIN 2026-09-28, BY THE OPERATOR HIMSELF: ruling "
        "NAMED-PROFILE-READ-BEHIND-A-GRANT takes exactly ONE read out of this "
        "entry -- linkedin_read_named_profile, which loads the profile of a "
        "member he names in that call, by link or member id and never a name "
        "read off a page, once, behind the single-use grant, its preview "
        "loading nothing and saying that the member may be shown the view. "
        "It reaches the same door by one function, with a token its own "
        "preview minted. Everything else stays forbidden on the ground above, "
        "which is unchanged -- the view spends the member's privacy, and only "
        "his confirmation of that one read may spend it -- so no probe, "
        "census, instrument or unconfirmed read loads a third party's profile. "
        "THAT READ INCLUDES ITS PROFILE'S OWN DETAIL PAGES SINCE 2026-10-10 "
        "(lane NP, ruling NAMED-PROFILE-DETAIL-PAGES, an application of the "
        "operator's): one detail page of the SAME profile per call, behind the "
        "same single-use grant and the same preview warning, through a third "
        "check that takes the segment he named; still never for a measurement"
    ),
    "mark_notifications_read": (
        "clearing his unread badge destroys signal he has not seen, and the "
        "act is server-side on page serve so it cannot even be confirmed "
        "first. SECOND GROUND, MEASURED 2026-08-24 and independent of the "
        "first: THERE IS NOTHING TO CLICK AND NOTHING TO AIM AT. A census of "
        "the notifications surface found 34 activatable controls across 6 "
        "cards and not one of them changes read state; the per-card overflow "
        "menu is present in the DOM before activation and holds exactly three "
        "distinct items (change preferences, delete, show less like this). No "
        "notification carries an id of any kind, so even a hypothetical "
        "control would have no target. THIRD: the read tool ALREADY has the "
        "full effect -- opening the page clears the badge -- so a write here "
        "could only ever run after its own consequence had landed"
    ),
    "auto_accept_or_auto_reply": (
        "a reply in his name that he did not read is a message from a stranger "
        "wearing his face"
    ),
    "any_loop_sweep_or_scheduled_write": (
        "one write per invocation, always. The grant TTL makes an unattended "
        "write structurally impossible and that is the intended consequence"
    ),
    "any_anti_detection_technique": (
        "performing a confirmed action and evading detection are different "
        "activities; the launch boundary never moves for a write"
    ),
    # REMOVED 2026-08-30: "profile_edit_beyond_open_to_work: his profile is a
    # document he owns; silently editing it is a category error, not a
    # feature." Every word of that is about TASTE, and the word doing the work
    # is "silently" -- which describes an unattended edit, not this design. An
    # edit here is two calls, the second carrying a single-use token minted
    # from a preview that printed the field and the value. It is the opposite
    # of silent. So the entry was not merely dissolved along with the policy
    # bucket; it was arguing against something this server does not do.
    #
    # The capability is now the ``update_profile_field`` spec above, sanctioned
    # and NOT performable, refusing on two measured blockers: '/edit/' is on
    # the read boundary's forbidden list, and no field inside any editor has
    # ever been observed. That is a refusal with a fix attached, which the
    # entry it replaced was not.
}


# ---------------------------------------------------------------------------
# 3. The grant
# ---------------------------------------------------------------------------


@dataclass
class WriteGrant:
    """Permission to perform ONE action, on ONE target, ONCE, soon.

    Held in memory only and never written to disk: a grant that outlived the
    process would be a grant a scheduler could pick up, and no scheduler may
    ever hold one.
    """

    action: str
    target: str
    token: str
    minted_at: float
    consumed: bool = False
    #: SET BY :func:`perform` ON ENTRY, and refused on a second entry. Added
    #: 2026-09-23. ``consume`` has always burned the TOKEN, so a token cannot
    #: be redeemed twice -- but it hands back the grant OBJECT, and nothing
    #: stopped a caller holding that object from handing it to ``perform``
    #: again. The tool path never does; the guarantee now does not depend on
    #: that. Single-use at both doors.
    performed: bool = False
    preview: dict[str, Any] = field(default_factory=dict)
    #: The reading this grant was minted from. Not decoration: it is the only
    #: durable evidence that a grant came from a preview that looked, and the
    #: future :func:`perform` reads it to refuse a grant whose reading has
    #: gone stale even though the grant itself has not.
    observation: Optional["Observation"] = None
    #: THE SITTING AN AI GENERATION'S GRANT WAS MINTED UNDER (lane build31b,
    #: 2026-11-29: review31's G1): the one its GO named at :func:`mint`. The
    #: fire refuses the grant under any other sitting, so a GO re-issued for
    #: another sitting neither inherits a grant nor hands it a fresh cap.
    #: ``None`` for every other write.
    sitting: Optional[str] = None

    def age(self) -> float:
        return _clock() - self.minted_at

    def expired(self) -> bool:
        return self.age() > GRANT_TTL_SECONDS


def _clock() -> float:
    """THE ONE CLOCK the grant gates read (lane deletes33, W1). A seam a test may
    move to make time pass; never a grant field, which a caller holding the
    grant can rewrite."""
    return time.monotonic()


#: Live grants by token. Process-local by construction.
_GRANTS: dict[str, WriteGrant] = {}

class _FrozenList(tuple):
    """A list, frozen as a tuple, so it thaws back into a list (W1b)."""

    __slots__ = ()


def _freeze(value: Any) -> Any:
    """An IMMUTABLE deep copy of ``value`` (W1b): a mapping becomes a read-only proxy
    over a private copy, a list a tuple, a set a frozenset, and a scalar of a
    subclass an exact copy of its base type -- so a ``str`` subclass's ``__eq__``
    can never reach a frozen value.

    A CLOSED SET, and anything outside it is REFUSED (W-BIS's B): a deep copy is
    only as private as the object's own ``__deepcopy__``, and one that returns
    itself is the caller's object still, shared with the act. A reading's facts
    and a preview block are built of these types, so nothing real is refused."""
    if isinstance(value, (dict, MappingProxyType)):
        return MappingProxyType({_freeze(k): _freeze(v) for k, v in value.items()})
    if isinstance(value, (list, _FrozenList)):
        return _FrozenList(_freeze(v) for v in value)
    if isinstance(value, tuple):
        return tuple(_freeze(v) for v in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(_freeze(v) for v in value)
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, str):
        return str.__str__(value)
    if isinstance(value, int):
        return int.__int__(value)
    if isinstance(value, float):
        return float.__float__(value)
    if isinstance(value, bytes):
        return value if type(value) is bytes else bytes(memoryview(value))
    raise WriteAttemptError(
        "a value of a type the grant's freeze does not know (%s) is in what the act "
        "would read, so nothing is granted: a reading and a preview hold mappings, "
        "lists, tuples, sets, strings, numbers, booleans and None only."
        % type(value).__name__
    )


def _thaw(value: Any) -> Any:
    """A fresh mutable copy of a frozen value, for the act alone (W1b). Only what
    :func:`_freeze` makes ever reaches it."""
    if isinstance(value, MappingProxyType):
        return {_thaw(k): _thaw(v) for k, v in value.items()}
    if isinstance(value, _FrozenList):
        return [_thaw(v) for v in value]
    if isinstance(value, tuple):
        return tuple(_thaw(v) for v in value)
    if isinstance(value, (str, int, float, bool, bytes, frozenset)) or value is None:
        return value
    raise WriteAttemptError("a frozen value of an unknown type (%s)" % type(value).__name__)


def _freeze_observation(observation: Any) -> Any:
    """The observation the act will read, frozen (W1b). An :class:`Observation` is a
    frozen dataclass whose ``facts`` dict is not, so its facts are frozen too; a
    stand-in of any other kind is deep-copied and kept private."""
    if isinstance(observation, Observation):
        return dataclasses.replace(observation, facts=_freeze(observation.facts))
    return copy.deepcopy(observation)


def _thaw_observation(frozen: Any) -> Any:
    if isinstance(frozen, Observation):
        return dataclasses.replace(frozen, facts=_thaw(frozen.facts))
    return copy.deepcopy(frozen)


@dataclass(frozen=True)
class _Redeemed:
    """What :func:`consume` handed out, FROZEN at the moment it did (lane deletes33,
    the warm review's W1, widened by W1b to EVERYTHING the act reads).

    ``WriteGrant`` is a mutable dataclass, so the RIGHT object could carry a target
    consume never checked, a sibling action, a refreshed clock -- and, W1b found,
    a target of a ``str`` subclass whose ``__eq__`` lies, another sitting, another
    observation, another preview, or the same observation and preview changed in
    place. So the snapshot holds the very objects consume saw, compared BY
    IDENTITY, and IMMUTABLE COPIES of the two containers the act reads. ``perform``
    then acts on a VIEW built from this snapshot, so nothing done to the caller's
    object after consume reaches the act.

    The fields are the AST read-list from ``perform`` down (READY_W_BIS.md): action,
    target, token, the minted time, sitting, the observation (its facts and their
    keys, its address, its age) and the preview (its approved file digest).
    """

    grant: WriteGrant
    token: str
    action: str
    target: str
    minted_at: float
    redeemed_at: float
    sitting: Optional[str]
    observation_held: Any
    preview_held: Any
    observation: Any
    preview: Any


#: Grants :func:`consume` HAS HANDED OUT and :func:`perform` has not yet spent,
#: by token -- the OBJECT itself, so ``perform`` can tell the grant the door
#: issued from one built by hand with ``consumed=True`` (the cold boundary
#: review's F5, G2: before this, ``perform`` trusted that public field, and a
#: grant nobody minted reached the load), beside a FROZEN snapshot of the
#: fields the door redeemed it for (W1). Process-local, swept with the rest.
_HANDED_OUT: dict[str, _Redeemed] = {}

#: Tokens a NEWER preview of the same action and target superseded, kept for
#: their life only, so :func:`consume` can say why a token stopped working
#: (F5, G3: two previews used to leave two live grants, both redeemable).
_SUPERSEDED: dict[str, float] = {}


@dataclass(frozen=True)
class _Minted:
    """What :func:`mint` set, FROZEN when it set it, and the preview the ONE door
    recorded since (lane deletes33, W-BIS's W1c).

    ``mint`` RETURNS the grant, and it waits, caller-held, in ``_GRANTS`` until
    ``consume``: the leg W1b left open. A value moved in that window with exact types
    -- a minted time moved forward, a sitting moved to the new GO's -- was frozen by
    ``consume`` as if the door had set it, and acted. So ``mint`` keeps the very
    objects it set, which ``consume`` compares BY IDENTITY, and IMMUTABLE COPIES of
    the two containers the act reads. The preview is written after ``mint``, by the
    preview itself, so the door that writes it (:func:`_attach_preview`) records it
    here. ``consume`` hands the act the copies made HERE, so a change made in place
    in that window reaches nothing either.
    """

    grant: WriteGrant
    token: str
    action: str
    target: str
    minted_at: float
    sitting: Optional[str]
    observation_held: Any
    preview_held: Any
    observation: Any
    preview: Any
    #: Whether THE DOOR has recorded this grant's preview (W1c-1, review33c's W1c
    #: re-check): it does so ONCE, as the preview that minted the grant does.
    attached: bool = False


#: Grants :func:`mint` issued and :func:`consume` has not yet redeemed, by token,
#: each with what mint set frozen beside it (W1c). Every token here is in
#: ``_GRANTS``; a grant in ``_GRANTS`` with no record here was not minted, and
#: ``consume`` refuses it.
_MINTED: dict[str, _Minted] = {}


def _minted_record(grant: WriteGrant) -> _Minted:
    """``grant`` frozen as it stands: the very objects, and immutable copies of its
    observation and its preview (W1c)."""
    return _Minted(
        grant=grant, token=grant.token, action=grant.action, target=grant.target,
        minted_at=grant.minted_at, sitting=grant.sitting,
        observation_held=grant.observation, preview_held=grant.preview,
        observation=_freeze_observation(grant.observation), preview=_freeze(grant.preview),
    )


def _keep_minted(grant: WriteGrant, record: Optional[_Minted] = None) -> None:
    """Keep ``grant`` as MINTED: live in ``_GRANTS``, and frozen as mint set it in
    ``_MINTED`` (W1c). Called by :func:`mint`; the suite's seams that stand in for a
    mint call it too, rather than write the two registries' shapes themselves. The
    record is made BEFORE either registry is written, so a freeze that refuses (B)
    leaves neither holding the grant."""
    record = record if record is not None else _minted_record(grant)
    _GRANTS[grant.token] = grant
    _MINTED[grant.token] = record


def _attach_preview(grant: WriteGrant, block: dict[str, Any]) -> None:
    """THE ONE DOOR a grant's preview is written through (W1c). It writes ``block``
    onto the grant and records it, frozen, beside what mint set. A preview written any
    other way is not the one recorded, so :func:`consume` refuses the grant. It records
    ONCE (W1c-1): a second call would replace the preview the operator was shown."""
    minted = _MINTED.get(grant.token) if type(grant.token) is str else None
    if minted is None or minted.grant is not grant or _GRANTS.get(grant.token) is not grant:
        raise WriteAttemptError(
            "no preview is attached to a grant that mint() did not issue, or that "
            "was already redeemed: a preview is recorded only on a live, minted grant."
        )
    if minted.attached:
        raise WriteAttemptError(
            "a preview is recorded on a grant ONCE, by the preview that minted it, and "
            "this grant already holds one, so nothing was attached. Run the preview again."
        )
    frozen = _freeze(block)  # first: a block the freeze refuses changes nothing
    grant.preview = block
    _MINTED[grant.token] = dataclasses.replace(
        minted, preview_held=block, preview=frozen, attached=True
    )


def _moved_since_mint(grant: WriteGrant, minted: _Minted) -> list[str]:
    """The fields of ``grant`` that are not, BY IDENTITY, what mint set -- or, for
    the preview, what the door recorded (W1c)."""
    return [name for name, held in _HELD_FIELDS
            if getattr(grant, name) is not getattr(minted, held)]


def _pending_expired(token: str, grant: WriteGrant) -> bool:
    """A pending grant past its life, measured from the minted time MINT set (W1c),
    never a field a holder may since have moved forward."""
    minted = _MINTED.get(token)
    if minted is not None and minted.grant is grant:
        return _clock() - minted.minted_at > GRANT_TTL_SECONDS
    return grant.expired()


def _pending_pair(token: str, grant: WriteGrant) -> tuple[Any, Any]:
    """The action and target a pending grant was MINTED for (W1c)."""
    minted = _MINTED.get(token)
    if minted is not None and minted.grant is grant:
        return minted.action, minted.target
    return grant.action, grant.target


#: The VIEWS :func:`perform` is acting on right now, by ``id`` (W-BIS's W1e): an act
#: that is called directly rather than by ``perform`` -- the generation ``fire`` --
#: asks this, so the caller's own object, even consumed and marked performed, is
#: never what it acts on. A view is registered for the act's duration only.
_ACTING: dict[int, WriteGrant] = {}


@contextlib.contextmanager
def _acting(view: WriteGrant):
    """Register ``view`` as the grant :func:`perform` is acting on, for the act's
    duration (W1e). ``perform`` holds it around the act; the suite's seams that call an
    act directly hold it too, rather than write the registry's shape themselves."""
    _ACTING[id(view)] = view
    try:
        yield view
    finally:
        _ACTING.pop(id(view), None)


def _is_acting(grant: Any) -> bool:
    """``grant`` is the very view :func:`perform` is acting on now (W1e)."""
    return _ACTING.get(id(grant)) is grant


def _sweep_expired_grants() -> int:
    """Drop every grant past its TTL. Returns how many went.

    THE TTL BOUNDED WHEN A GRANT COULD BE USED AND NOT HOW LONG IT WAS HELD,
    which is a different property and the one that was missing. A grant was
    written at :func:`mint` and removed only by :func:`consume` or
    :func:`discard_all` -- no timer, no task, no ``atexit`` -- so a
    minted-but-never-confirmed grant kept its target in process memory for the
    life of the process, long after the token itself had stopped working.

    WHY IT MATTERS MORE FROM 2026-08-31 THAN IT DID BEFORE. Until today no
    composite action could be granted at all, so every held target was a job
    id or a company id. ``update_setting`` is performable now, so a PREVIEW
    mints -- and previews are the common case, while confirmations are the
    rare one. Held targets are about to be the normal state rather than the
    exception, and the specs whose targets carry CONTENT (a comment, a post, a
    message) are the ones a future wave would add next.

    SWEPT ON EVERY MINT AND EVERY CONSUME rather than on a timer. A timer is a
    background task, and a background task holding write grants is exactly the
    thing ``GRANT_TTL_SECONDS`` exists to make impossible; sweeping on the
    paths that already run keeps this synchronous and gives it no schedule of
    its own. The cost is bounded by how many grants a process can hold, which
    is small by construction.
    """
    dead = [token for token, grant in _GRANTS.items() if _pending_expired(token, grant)]
    for token in dead:
        _GRANTS.pop(token, None)
    # A MINT RECORD GOES WITH ITS GRANT (W1c), and none outlives one.
    for token in [t for t in _MINTED if t not in _GRANTS]:
        _MINTED.pop(token, None)
    # A HANDED-OUT grant past its life is dead too: ``perform`` refuses it, so
    # holding it buys a caller nothing, and holding it here buys nobody anything.
    now = _clock()
    spent = [token for token, entry in _HANDED_OUT.items()
             if now - entry.minted_at > GRANT_TTL_SECONDS]
    for token in spent:
        _HANDED_OUT.pop(token, None)
    for token in [t for t, at in _SUPERSEDED.items() if now - at > GRANT_TTL_SECONDS]:
        _SUPERSEDED.pop(token, None)
    return len(dead) + len(spent)


def _hand_out(grant: WriteGrant, minted: Optional[_Minted] = None) -> None:
    """Record ``grant`` as handed out, every field the act reads FROZEN beside it
    (W1, W1b). Called by :func:`consume`; the suite's seams that stand in for a
    redemption call it too, rather than write the registry's shape themselves.

    ``consume`` hands it the mint record (W1c), and then EVERY field is taken from
    that record -- the server's own -- never by re-reading the caller's object, so
    a grant whose reads change between two readers cannot hand the snapshot a
    sibling (W-BIS's C), and a change made in place between mint and consume
    reaches nothing. A seam, with no mint record, freezes the grant as it stands."""
    source = minted if minted is not None else _minted_record(grant)
    _HANDED_OUT[source.token] = _Redeemed(
        grant=grant, token=source.token, action=source.action, target=source.target,
        minted_at=source.minted_at, redeemed_at=_clock(), sitting=source.sitting,
        observation_held=source.observation_held, preview_held=source.preview_held,
        observation=source.observation, preview=source.preview,
    )


#: The grant's fields the act reads, each compared BY IDENTITY with the object
#: consume saw (W1b): no equality over a value the caller holds, since a subclass's
#: ``__eq__`` can lie.
_HELD_FIELDS: tuple[tuple[str, str], ...] = (
    ("token", "token"), ("action", "action"), ("target", "target"), ("minted_at", "minted_at"),
    ("sitting", "sitting"), ("observation", "observation_held"), ("preview", "preview_held"),
)


def _rewritten_fields(grant: WriteGrant, redeemed: _Redeemed) -> list[str]:
    """The fields of ``grant`` that are not, BY IDENTITY, what consume handed out."""
    return [name for name, held in _HELD_FIELDS
            if getattr(grant, name) is not getattr(redeemed, held)]


def _view_of(redeemed: _Redeemed) -> WriteGrant:
    """The grant the ACT reads: built from the snapshot alone, its containers thawed
    from the frozen copies -- so the caller's object, whatever is done to it after
    consume, never reaches the act (W1b)."""
    return WriteGrant(
        action=redeemed.action, target=redeemed.target, token=redeemed.token,
        minted_at=redeemed.minted_at, consumed=True, performed=True,
        preview=_thaw(redeemed.preview), observation=_thaw_observation(redeemed.observation),
        sitting=redeemed.sitting,
    )


def _supersede(action: str, target: str) -> int:
    """ONE LIVE GRANT PER (action, target): drop every grant for this pair,
    minted or handed out, before a newer one is inserted. Returns how many went.

    The cold boundary review's F5 (G3): two previews minted two live grants for
    one action and one target, both were redeemed and both reached the load --
    the press's own live check, and for a delete the differential's
    before-refusal, were all that would have stopped the second. A preview is
    the operator reading the CURRENT state, so the newest preview's token is
    the one that confirms, and an older one is not a second permission.
    """
    gone = 0
    # A pending grant is matched by what it was MINTED for (W1c), never by fields a
    # holder may since have moved.
    for token in [t for t, g in _GRANTS.items() if _pending_pair(t, g) == (action, target)]:
        _GRANTS.pop(token, None)
        _MINTED.pop(token, None)
        _SUPERSEDED[token] = _clock()
        gone += 1
    # A handed-out grant is matched by its SNAPSHOT (W1), the fields the door
    # redeemed it for, never by fields a holder may since have rewritten.
    for token in [t for t, e in _HANDED_OUT.items() if e.action == action and e.target == target]:
        _HANDED_OUT.pop(token, None)
        _SUPERSEDED[token] = _clock()
        gone += 1
    return gone


def grant_is_possible(spec: WriteSpec) -> bool:
    """Could a grant for this action ever be permission to do anything?

    ONE PREDICATE, BECAUSE THE ALTERNATIVE IS HOW THIS WENT WRONG. Three
    places needed this answer and all three computed it from ``url_template``
    alone: ``mint``'s refusal, ``preview``'s decision whether to mint at all,
    and ``linkedin_server_info``'s ``can_hold_a_grant``. That agreed with
    reality only while no unperformable action carried a url, which nothing
    ever required.

    Addressing ``update_profile_field`` on 2026-09-02 broke all three at once
    and in different ways -- a live confirm token from ``mint``, an exception
    escaping ``preview`` instead of a refusal block, and a field reporting the
    opposite of the truth. Each was a separate site of one accident, and
    fixing them separately would have left a fourth copy to drift.

    BOTH HALVES ARE REAL AND THEY ARE DIFFERENT QUESTIONS. Membership is
    PERMISSION -- the write door refuses a non-member however the grant was
    obtained. The url is ADDRESSING -- there is no page for the grant to be
    permission to act on. ``mint`` raises separately for each because the
    REASON is what a reader needs; this returns only whether either applies.
    """
    return spec.action in PERFORMABLE and spec.url_template is not None


def mint(action: str, target: str, *, receipt: str) -> WriteGrant:
    """Issue a single-use grant, and ONLY against a live read receipt.

    "Only a PREVIEW may call this" used to be the whole of the enforcement,
    written in this docstring. It is now the signature: there is no way in
    without a ``receipt``, receipts exist only in :data:`_OBSERVED`, and the
    only function that puts one there is :func:`observe`, which loads pages.

    TWO REFUSALS THAT WERE NOT HERE BEFORE, both found by a cold review on
    2026-08-23:

    * **A SURFACE-LESS ACTION GETS NO GRANT AT ALL.** ``set_open_to_work`` has
      no ``url_template`` -- its editor has never been loaded -- and yet a
      grant for it could be minted and consumed, with ``assert_write_url`` the
      single thing standing between it and a navigation. An invariant enforced
      only at the point of use is one a future click has to remember; this
      enforces it at issue. A grant is permission to ACT, and there is nothing
      to act on.
    * **THE TARGET IS CHECKED AGAINST THE ACTION'S OWN SHAPE**, not against
      ``isdigit`` alone. That check read "a grant needs a numeric target id",
      which for a profile setting was simply false, so the only grant Open To
      Work could ever hold was a job-id grant for something that is not a job.
    """
    if not writes_enabled():
        raise WriteAttemptError(
            f"writes are disabled: set {WRITES_FLAG}=1 to enable them. This "
            "server is read-only unless that flag is set deliberately."
        )
    if action not in {spec.action for spec in SANCTIONED_WRITES.values()}:
        raise WriteAttemptError(
            f"{action!r} is not a sanctioned write. The complete set is "
            f"{sorted(spec.action for spec in SANCTIONED_WRITES.values())}."
        )
    spec = spec_for_action(action)
    # THE REASON IS PERMISSION, AND UNTIL 2026-09-02 THIS ASKED ABOUT ADDRESS.
    #
    # The check below used to be `url_template is None` alone, reasoned as "a
    # grant is permission to ACT and there is nothing to act on". That stopped
    # the unperformable actions -- and it stopped them BY ACCIDENT, because
    # none of them happened to carry a url. Nothing ever required that.
    #
    # Addressing update_profile_field broke it immediately and silently: the
    # action still could not perform, but mint() no longer refused it, and a
    # LIVE CONFIRM TOKEN existed in the process for an action the write door
    # would always reject. The only thing left between that token and a
    # navigation was a check a future click has to remember to run, which is
    # the exact condition this refusal was written to prevent.
    #
    # It was caught by a test asserting the TOKEN. The field this server
    # publishes about the layer -- can_hold_a_grant -- had already been
    # "fixed" to say url AND membership, so the description was right while
    # the layer stayed removed. A property is not tested by asserting what the
    # system says about it.
    if spec.action not in PERFORMABLE:
        raise WriteAttemptError(
            f"no grant is minted for {action!r}: it is sanctioned but NOT "
            "PERFORMABLE, so the write door would refuse it however the grant "
            "were used. Refused at ISSUE rather than only at use, because an "
            "invariant a future click has to remember to check is not an "
            "invariant -- and a live token for an action that cannot act is "
            "the thing this refusal exists to keep out of the process. The "
            "reason is MEMBERSHIP, not the url: an address is not permission, "
            "and this check asked about the address until 2026-09-02."
        )
    # AND THE SECOND QUESTION, WHICH IS GENUINELY ABOUT THE ADDRESS. Kept as a
    # separate refusal because it is not the same fact: a performable action
    # with no surface has nothing to navigate to. No such action exists today
    # -- that is site five of the same coincidence -- and this fires BEFORE the
    # click, where _verify_after's equivalent guard can only fire after it.
    if spec.url_template is None:
        raise WriteAttemptError(
            f"no grant is minted for {action!r}: it is performable and its "
            "surface has never been loaded by this server, so there is no "
            "page for a grant to be permission to act on. Give it a measured "
            "surface before making it performable, not after."
        )
    # AN AI GENERATION'S OWN GATES, AT ISSUE (lane build31, 2026-11-29): the
    # family's flag, a GO naming this feature and this target, and the cap.
    # Asked again here although the tool asked before it opened a browser:
    # a grant that exists is a grant a caller holds, so none is issued for a
    # generation the GO does not name.
    generation_refused = generation_gate(spec, target)
    if generation_refused is not None:
        raise WriteAttemptError(
            f"no grant is minted for {action!r}: " + generation_refused["message"]
        )
    # A DELETE WHOSE CAPTURE HAS NOT LANDED (lane deletes33). Unreachable
    # while every such action is outside PERFORMABLE -- the refusal above fires
    # first -- and kept so that entering PERFORMABLE alone is not enough: the
    # action must also leave CAPTURE_PENDING, which is the capture landing.
    if spec.action in CAPTURE_PENDING:
        raise WriteAttemptError(
            f"no grant is minted for {action!r}: its capture has not landed ("
            + CAPTURE_PENDING[spec.action]
            + "), so there is no measured control a grant could permit pressing."
        )
    target = _target_for(spec, target)
    observation = _take_observation(receipt, spec=spec, target=target)
    grant = WriteGrant(
        action=action,
        target=target,
        token=secrets.token_urlsafe(24),
        minted_at=_clock(),
        observation=observation,
        sitting=(
            ai_generation_write.current_sitting()
            if action in ai_generation_write.ACTIONS else None
        ),
    )
    # WHAT MINT SET, FROZEN (W1c), before anything is superseded: a reading the
    # freeze refuses (B) mints nothing and leaves the older grant standing.
    record = _minted_record(grant)
    # THE NEWEST PREVIEW SUPERSEDES (F5, G3), and only once this grant exists:
    # a mint that failed above leaves the older grant standing.
    _supersede(action, target)
    # KEPT WITH THAT RECORD BESIDE IT (W1c): consume compares against it.
    _keep_minted(grant, record)
    # AFTER the insert, never before: sweeping first would leave this grant
    # unswept for its whole life and make the sweep one call behind forever.
    _sweep_expired_grants()
    return grant


def consume(token: str, *, action: str, target: str) -> WriteGrant:
    """Redeem a token for the ONE action and target it was minted against.

    Every refusal below is a way a write could otherwise happen that the
    operator did not confirm: a stale token, a replayed one, a token minted for
    a different posting, a token minted for a different verb, or a caller
    passing something that was never a token at all.
    """
    if not writes_enabled():
        raise WriteAttemptError("writes are disabled")
    if type(token) is not str or not token:
        raise WriteAttemptError(
            "no confirm token. A write performs nothing until it is handed the "
            "token from its own preview -- a boolean cannot stand in, because "
            "a boolean can be set by a caller that never saw a preview."
        )
    grant = _GRANTS.get(token)
    if grant is None and token in _SUPERSEDED:
        raise WriteAttemptError(
            "this confirm token was superseded: a newer preview of the same action "
            "and target was run after it, and only the newest preview's token "
            "confirms. One live grant per target, so an older token is not a "
            "second permission."
        )
    if grant is None:
        raise WriteAttemptError("unknown or already-discarded confirm token")
    # EXACT TYPES, BEFORE ANY COMPARISON (W1b): a subclass says what it likes in its
    # ``__eq__``, ``__ne__`` or ``__rsub__``, and Python tries a subclass's REFLECTED
    # operator first. So the action asked for, and the grant's own action, target,
    # token, minted time and sitting, are the exact types the door mints, or nothing is
    # redeemed -- before the life is measured or a single field is compared. Each is
    # caller-held from mint to here: mint returns the grant, and it waits in _GRANTS.
    exact = (
        # The HOLDER first (W-BIS's W1d and C): a subclass of the grant can hand each
        # reader the exact value that reader checks for, through a property.
        type(grant) is WriteGrant
        and type(action) is str
        and all(type(getattr(grant, name)) is str for name in ("action", "target", "token"))
        and type(grant.minted_at) is float
        and (grant.sitting is None or type(grant.sitting) is str)
    )
    if not exact:
        raise WriteAttemptError(
            "this grant is not of the exact types the door mints, so nothing is "
            "redeemed. Run the preview again."
        )
    # NOTHING MOVED SINCE MINT (W1c). Every field the act will read is compared BY
    # IDENTITY with what mint set, and the preview with what the ONE door recorded.
    # A grant mint never recorded, or one with a value moved in that window, is
    # SPENT and redeems nothing -- before its life is measured or a field compared.
    minted = _MINTED.get(token)
    if minted is None or minted.grant is not grant:
        _GRANTS.pop(token, None)
        _MINTED.pop(token, None)
        raise WriteAttemptError(
            "this grant was not issued by mint(), so nothing is redeemed, and it is "
            "spent. Run the preview again."
        )
    moved = _moved_since_mint(grant, minted)
    if moved:
        _GRANTS.pop(token, None)
        _MINTED.pop(token, None)
        raise WriteAttemptError(
            "this grant was REWRITTEN between mint() and consume(): its "
            + ", ".join(moved)
            + " is not what the door minted it with (a preview counts only as the "
            "door wrote it). A grant is permission for what the operator was shown, "
            "so it is spent and nothing is redeemed. Run the preview again."
        )
    if grant.consumed:
        raise WriteAttemptError(
            "this confirm token has already been used. Grants are single-use, "
            "so a replayed confirmation performs nothing."
        )
    if grant.expired():
        _GRANTS.pop(token, None)
        _MINTED.pop(token, None)
        raise WriteAttemptError(
            f"this confirm token expired after {GRANT_TTL_SECONDS:.0f}s. Run "
            "the preview again and read it before confirming."
        )
    if grant.action != action:
        raise WriteAttemptError(
            f"token was minted for {grant.action!r}, not {action!r}"
        )
    # NORMALISED THE SAME WAY ``mint`` NORMALISED IT, and this line closes a
    # defect that would have gone live the moment any composite-target action
    # became performable.
    #
    # It read ``grant.target != str(target)`` -- a RAW comparison against a
    # value ``mint`` had put through :func:`_target_for` first. For a job id
    # and a company id the two agree, because normalising those is a strip;
    # for a COMPOSITE target they never can. ``mint`` stores
    # ``"dark_mode :: Always on"`` and the tool layer handed ``consume`` a
    # mapping, whose ``str()`` is its repr. So every composite action's token
    # was unredeemable BY CONSTRUCTION -- not refused for a reason, just
    # never equal -- and nothing caught it because no such action could reach
    # ``mint`` either.
    #
    # ONE NORMALISER, BOTH DOORS. That is the property worth having rather
    # than the bug worth fixing: a second spelling of "what this target is"
    # is a second thing that can disagree with the first, and the whole job
    # of a canonical target is to be the ONE string a token is bound to.
    spec = spec_for_action(action)
    # THE CAPTURE-PENDING DOOR HERE TOO (F5, P1): no grant for such an action
    # can exist -- mint refuses it -- and if one ever did, it is not redeemed.
    if spec.action in CAPTURE_PENDING:
        raise WriteAttemptError(
            f"no grant for {action!r} is redeemed: its capture has not landed ("
            + CAPTURE_PENDING[spec.action] + ")."
        )
    wanted = _target_for(spec, target)
    # The caller's target is compared only as the door's normaliser spells it, an
    # exact str (W1b): the reflected ``__ne__`` of a subclass never answers here.
    if type(wanted) is not str or grant.target != wanted:
        raise WriteAttemptError(
            f"token was minted for target {grant.target!r}, not {wanted!r}"
        )
    grant.consumed = True
    _GRANTS.pop(token, None)
    _MINTED.pop(token, None)
    # HANDED OUT, AND RECORDED AS SUCH (F5, G2): the one registry ``perform``
    # admits a grant from, with the fields redeemed frozen beside it (W1). A
    # grant built by hand is never here. The act's copies are mint's (W1c).
    _hand_out(grant, minted)
    # SWEPT LAST, AND THAT PLACEMENT IS A CORRECTION. Sweeping before the
    # lookup was the obvious spot and it cost something real: an expired token
    # stopped getting "this confirm token expired after 120s -- run the
    # preview again and read it before confirming" and started getting
    # "unknown or already-discarded confirm token". Both refuse; only one
    # tells him what to do, and the difference lands on somebody who has just
    # taken too long reading a block this design asked him to read carefully.
    # So THIS token keeps its own specific answer and every OTHER expired
    # grant is dropped here.
    _sweep_expired_grants()
    return grant


def discard_all() -> None:
    """Drop every live grant, every live reading, AND every restore record.

    The first two because they are two halves of the same permission: a
    receipt that outlived a kill switch is a grant waiting to be minted. The
    third since 2026-10-10 (census row P A8) for the same reason one step
    earlier: a restore record is what ADMITS an empty value to be minted at
    all (``field_restore``), and a reset that left it would leave an admission
    standing.
    """
    _GRANTS.clear()
    _MINTED.clear()
    _ACTING.clear()
    _HANDED_OUT.clear()
    _SUPERSEDED.clear()
    _OBSERVED.clear()
    field_restore.discard_all()


# ---------------------------------------------------------------------------
# 4. The separate door
# ---------------------------------------------------------------------------


def assert_write_url(url: str, grant: WriteGrant) -> str:
    """Return ``url`` only if it is THIS grant's own target. Else raise.

    Deliberately not a relaxation of :func:`readonly.assert_read_url`, which is
    untouched. This is a second, narrower door: the url is REBUILT from the
    grant and compared, so a caller cannot hand in a url at all -- there is
    nothing for a caller to influence.
    """
    from linkedin_server import readonly

    spec = spec_for_action(grant.action)
    if spec.url_template is None or spec.url_pattern is None:
        raise WriteAttemptError(
            f"write blocked: {grant.action!r} has no measured surface. Its "
            "editor has never been loaded by this server, so there is no url "
            "to rebuild and no anchor to aim at. A gate may not name a target "
            "surface nobody has opened, for the same reason it may not print "
            "an unmeasured reversibility claim -- and inventing a plausible "
            "path here is exactly the confident string that rule exists to "
            "stop. Capture the surface first."
        )
    # THE SUBJECT HALF, for a target that has two. See :func:`url_target_of`:
    # this line formatted the CANONICAL string until 2026-09-05, so
    # ``comment_on_item`` rebuilt an address with his comment text inside it,
    # the pattern below refused it, and the action could not navigate at all.
    expected = spec.url_template.format(target=url_target_of(spec, grant.target))
    if url != expected:
        raise WriteAttemptError(
            f"write blocked: {url!r} is not this grant's target. A write url "
            f"is rebuilt from the grant ({expected!r}), never accepted from a "
            "caller."
        )
    if not spec.url_pattern.match(url):
        raise WriteAttemptError(f"write blocked: {url!r} fails its own pattern")

    # The forbidden list is NOT shortened for writes. Each action may exempt
    # exactly one entry, by equality, and everything else still refuses.
    # A PER-ADDRESS EXCUSAL (lane build-jobs2, 2026-11-26) is looked up by the
    # url's EQUALITY with its address -- the url was rebuilt from the grant two
    # checks above -- so it excuses nothing at any other address.
    excused_here: frozenset[str] = frozenset()
    for address, substrings in spec.exempt_substrings_at:
        if url == address:
            excused_here = substrings
    lowered = url.lower()
    for bad in readonly._FORBIDDEN_URL_SUBSTRINGS:
        if (
            bad in lowered
            and bad != spec.exempt_substring
            and bad not in spec.exempt_substrings
            and bad not in excused_here
        ):
            raise WriteAttemptError(
                f"write blocked: {url!r} contains {bad!r}, which this action "
                f"does not exempt (it exempts {spec.exempt_substring!r}"
                + (f" and {list(spec.exempt_substrings)!r}" if spec.exempt_substrings else "")
                + ")"
            )
    return url


def assert_generation_url(url: str, grant: WriteGrant) -> str:
    """THE GENERATION DOOR: return ``url`` only if it is THIS AI generation
    grant's own composed address, the grant redeemed and its write entered.
    Else raise. (Lane build31, 2026-11-29: the boundary change.)

    WHY A DOOR OF ITS OWN. Every other write's address is a page the READ door
    admits, and ``browser.LinkedInBrowser.goto`` checks the read door on each
    navigation. R2 (AI-GENERATION-BUILT-AS-A-WRITE) admits NO read of the guide
    overlay or the enhance overlay, so the read door refuses these addresses --
    it is untouched, and still does. This is the second door a navigation may
    take instead, as ``named_profile=`` swaps in the named-profile door: the
    browser takes it only when handed ``generation_of=<the grant>``, and one
    function in the package hands it one (``ai_generation_write.fire``).

    IT IS NARROWER THAN THE WRITE DOOR IT WRAPS, never wider:

    * the grant is a ``WriteGrant`` for one of the four generation actions
      (``ai_generation_write.ACTIONS``) -- no other write's grant opens it;
    * ``consume`` redeemed it and ``perform`` entered it -- a minted, unredeemed
      or re-presented grant opens nothing;
    * the writes flag is on, the family's own flag is on, and the GO names this
      grant's feature at this grant's target -- asked HERE, not trusted to the
      grant (lane build31b: review31's F1, ruled required; a grant built by
      hand opened this door with all three unset). Not the cap: the fire has
      reserved its ledger line by the time the browser asks this door;
    * and then :func:`assert_write_url` in full: the address REBUILT from the
      grant and compared whole, its own anchored pattern, and the forbidden
      list unshortened (no generation spec excuses any entry).
    """
    if not isinstance(grant, WriteGrant) or grant.action not in ai_generation_write.ACTIONS:
        raise WriteAttemptError(
            "navigation blocked: the generation door opens only for an AI "
            "generation's own grant."
        )
    if not grant.consumed or not grant.performed:
        raise WriteAttemptError(
            "navigation blocked: the generation door opens only for a grant that "
            "consume() redeemed and perform() entered."
        )
    if not writes_enabled():
        raise WriteAttemptError(
            "navigation blocked: the generation door opens only while writes are on."
        )
    refused = ai_generation_write.go_refusal(grant.action, grant.target)
    if refused is not None:
        raise WriteAttemptError(
            "navigation blocked: the generation door opens only while AI generations "
            "are on and the GO names this feature at this target ("
            + str(refused["error"]) + ")."
        )
    return assert_write_url(url, grant)


def _generation_address(spec: WriteSpec, grant: WriteGrant) -> str:
    """An AI generation's address, REBUILT from its grant through the write
    door (:func:`assert_write_url`), for ``perform``'s generation path. A
    function of its own so that ``perform``'s one direct call of the write door
    stays the press path's, which ``tests/test_writes_perform.py`` holds by
    structure."""
    return assert_write_url(
        str(spec.url_template or "").format(target=url_target_of(spec, grant.target)),
        grant,
    )


def generation_gate(spec: WriteSpec, target: Any) -> Optional[dict[str, Any]]:
    """For an AI generation: the family's own refusal -- its flag off, no GO
    naming this feature and target, or the cap spent -- as a block that loads
    nothing; ``None`` when it may go on. ``None`` for every other action.

    Asked by ``server._write_tool`` BEFORE a browser session opens, by
    :func:`preview` before it reads, by :func:`mint` before a grant exists,
    and by ``ai_generation_write.fire`` before the load."""
    if spec.action not in ai_generation_write.ACTIONS:
        return None
    return ai_generation_write.gate_refusal(spec.action, target)


#: THE DELETES WHOSE CAPTURE HAS NOT LANDED (lane deletes33, 2026-11-29, on the
#: team lead's PHASE2 note: "each delete as a WriteSpec, SANCTIONED but NOT
#: PERFORMABLE until its capture lands"). Each value names the capture that
#: lifts it, by its id in the lane's record (sections 2 to 7, and section 15's
#: r8 phase specs for sitting 1).
#:
#: A CAPTURE-PENDING WRITE LOADS NOTHING AND OPENS NO BROWSER. The surface it
#: would read has never been captured in the state the act needs, so a preview
#: reading it would measure nothing the act could use and spend a load of the
#: shared 40-load meter for it. That is the departure from the refusing writes
#: before it, each of which reads its own surface: the departure is pinned by
#: name in ``tests/test_writes_nine.py`` rather than left to a skip.
#:
#: An action leaves this table the day its capture lands, and while it is here
#: it may not be in PERFORMABLE (``tests/test_delete_writes.py``).
CAPTURE_PENDING: dict[str, str] = {
    "set_post_deleted": (
        "P-1: his own post's control menu opened, read and closed on the new "
        "markup at /feed/update/<urn>/ (sitting 1); then the act built on it, "
        "which answers at most one CLASSIFIED confirmation (delete_confirm), "
        "reviewed cold and named by a GO before it can perform"
    ),
    "set_comment_deleted": (
        "K-1: one of his own comments' menu opened, read and closed at its "
        "item's /feed/update/<urn>/, and the attribute its id sits on "
        "(sitting 1); then the act built on it, which answers at most one "
        "CLASSIFIED confirmation (delete_confirm), reviewed cold and named by "
        "a GO before it can perform"
    ),
    "set_scheduled_post_deleted": (
        "S-1: one test post scheduled 30 or more days out, and its row and the "
        "row's delete read in the composer's scheduled list at "
        "/preload/sharebox/ (sitting 2)"
    ),
    "set_repost_deleted": (
        "R-0 and R-2: an old repost of his found on "
        "/in/me/recent-activity/all/ and its menu read (sitting 1); with none, "
        "the act is held"
    ),
    "set_message_deleted": (
        "T-1 and T-2: the per-message menu read on an old message of his and on "
        "one under 60 minutes old, at /messaging/thread/<id>/ (sitting 1, and "
        "item 5's first test message)"
    ),
    "set_post_draft_deleted": (
        "D-1: the approved default typed, saved as a draft, re-read and "
        "deleted at /preload/sharebox/ (sitting 2), so the prompt and the "
        "draft's own controls are captured"
    ),
}


def capture_pending_gate(spec: WriteSpec, target: Any) -> Optional[dict[str, Any]]:
    """For a delete whose capture has not landed: its refusal, as a block that
    loads NOTHING; ``None`` for every other action.

    Asked by ``server._write_tool`` BEFORE a browser session opens, by
    :func:`preview` before it reads, and by :func:`mint` before a grant exists
    -- the three places :func:`generation_gate` is asked, for the same reason:
    a refusal that opened a page first would have spent the page.

    THE TARGET IS NORMALISED FIRST, through :func:`_target_for`, so a target of
    the wrong shape -- a word where a comment's urn belongs, a time that is not
    one slot, a thread id that is not one -- is refused for its shape and never
    repeated. A well-formed target then gets the block: no token, nothing
    performed, no page loaded, and the capture that would lift it.
    """
    if spec.action not in CAPTURE_PENDING:
        return None
    canonical = _target_for(spec, target)
    if spec.target_kind == "thread_and_text":
        thread = canonical.partition(TARGET_JOIN)[0]
        if not threads.valid_thread_id(thread):
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by one conversation's thread id -- "
                "the part of its address after /messaging/thread/: a digit "
                "first, then letters, digits, '-', '_', '=' and '%' -- and the "
                "value given is not one. It is not repeated here."
            )
    plan = delete_receipts.RECEIPT_PLANS[spec.action]
    block: dict[str, Any] = {
        "action": spec.action,
        "what": spec.summary,
        "refused": "capture_pending",
        "lifted_by": CAPTURE_PENDING[spec.action],
        "where": {
            "url": (
                "UNMEASURED -- this delete's capture has not landed, so it "
                "cannot name the page it would act on."
            ),
        },
        "receipt_once_built": {
            "ruling": delete_receipts.RULING,
            "reads": plan.surface,
            "present_means": plan.present_means,
            "absent_state": plan.absent_state,
        },
        "reversibility": spec.reversibility,
        "reversible_by": spec.reversible_by,
        "pages_loaded": 0,
        "to_confirm": None,
        "performed": False,
        "what_happens_next": (
            "NOTHING has been done, and nothing can be: NO CONFIRM TOKEN IS "
            "ISSUED for this action, and no page was loaded. Its capture has "
            "not landed -- see lifted_by -- so there is no measured control to "
            "press. Until it lands this server deletes nothing; deleting it in "
            "LinkedIn yourself is the backstop, never the plan."
        ),
    }
    if spec.action in delete_confirm.ACTIONS:
        # THE ONE CONFIRMATION THIS DELETE WILL ANSWER, once it is built
        # (DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM): printed so the rule is read
        # before the act exists, never applied here -- nothing is pressed.
        block["confirm_once_built"] = {
            "ruling": delete_confirm.RULING,
            "answers_exactly_one_of": sorted(delete_confirm.DESTRUCTIVE_WORDS[spec.action]),
            "and_nothing_else": (
                "one dialog, opened by the delete press, its one destructive "
                "button from that closed list and every other button safe; any "
                "other dialog is refused before any press"
            ),
        }
    return block


def spec_for_action(action: str) -> WriteSpec:
    for spec in SANCTIONED_WRITES.values():
        if spec.action == action:
            return spec
    raise WriteAttemptError(f"{action!r} is not a sanctioned write")


# ---------------------------------------------------------------------------
# 5. The read the gate performs FOR ITSELF
# ---------------------------------------------------------------------------
#
# THE RULE THIS SECTION EXISTS FOR is one the design already stated and did
# not enforce:
#
#     A GRANT IS MINTED ONLY BY A PREVIEW THAT RE-READ THE TARGET LIVE.
#
# Until 2026-08-23 that sentence was a docstring. The renderer took the
# measured ``state`` and the target's ``facts`` as ARGUMENTS, so a caller
# could hand it a direction nobody had read and get back a confident gate
# naming a posting that does not exist. Measured at oldsha14, before the fix:
#
#     render_preview(follow_company,
#                    facts={"title": "a title I made up",
#                           "company": "a company I made up"},
#                    state="not_following")
#         -> where    : a title I made up / a company I made up
#            direction: not_following -> following
#            reversibility: reversible by unfollowing
#
# That is the SAME failure as a boolean standing in for a confirm token, one
# level down, and it takes the same fix. A boolean can be set by a caller that
# never saw a preview; A STATE STRING CAN BE TYPED BY A CALLER THAT NEVER
# PERFORMED A READ. So the state now arrives as a RECEIPT that only a real
# read can mint, and :func:`preview` performs that read itself -- there is no
# parameter left through which a caller can supply either half.
#
# TWO SHAPES, AND THE GATE PRINTS WHICH ONE IT USED. They are different
# promises, and flattening them would be the same species of confident string
# this module keeps refusing to print:
#
#   FOLLOW  -- the state is on the VERY PAGE the action would act on, read
#              from the control's own accessible name at no extra page load.
#              The state and the action share a rendering. That is the ideal
#              shape and it is available for exactly one of the four.
#   SAVE    -- the state comes from ``linkedin_saved_jobs``, a DIFFERENT
#              surface. Originally because the save control's ON state did not
#              exist on this account to read; since 2026-08-30 both labels are
#              measured and the split is a choice -- LIST MEMBERSHIP is what a
#              save changes, and the button reports what a click would do. It
#              costs a second page load and it can answer "I could not tell",
#              which the button never needs to. Measured 2026-08-30, that is
#              no longer hypothetical: the list read is the failing half while
#              the button reads cleanly.
#   OPEN TO WORK -- a third surface again, his own profile topcard.

#: How long an observation stays redeemable. Much shorter than the grant TTL,
#: and deliberately so: a grant is a HUMAN holding a confirmation and is
#: allowed to be two minutes old, while an observation is a READING OF
#: LINKEDIN and a reading goes stale the moment anything else touches the
#: account. Nothing today holds one across a call -- :func:`preview` mints and
#: redeems it in the same breath -- so this is a ceiling on a future edit that
#: tries to, not a live constraint.
OBSERVATION_TTL_SECONDS = 30.0

#: What a read says when it will not answer. Spelled once, because three
#: layers have to agree that "could not tell" is a real answer rather than a
#: falsy stand-in for "no".
UNKNOWN = "unknown"

#: Where each state is read. Built from these constants and from the SPEC's
#: own url template -- never from anything a caller passed -- which is the
#: same discipline :func:`assert_write_url` applies to a write url.
SAVED_LIST_URL = "https://www.linkedin.com/jobs-tracker/?stage=saved"

#: The tracker tab that answers "did an application submit". Added 2026-08-31,
#: after an apply was performed live and its verification read the SAVED tab.
#:
#: THE DEFECT WAS NOT A WRONG STRING, IT WAS A CHECK THAT COULD NOT PASS.
#: ``apply_job``'s ``to_state`` is ``"applied"`` and ``_read_saved_state``
#: returns ``"saved"``, ``"not_saved"`` or ``"unknown"`` -- so the comparison
#: ``verified_state == "applied"`` was FALSE on every possible reading, and
#: every apply this server can ever perform was going to report
#: ``performed: "unknown"``. It reported that the posting is still in his
#: Saved list, which was true and is not evidence about an application.
#:
#: WHY THAT MATTERS MORE HERE THAN ANYWHERE ELSE. The verification block is
#: what a human reads to decide whether an IRREVERSIBLE act landed, and
#: ``"unknown"`` on this action is the one answer he cannot resolve by
#: retrying -- the docstring forbids it, because a retry on something that may
#: have half-landed is the failure being guarded against. Pointing the read at
#: the tab that carries the answer makes ``"unknown"`` mean what it says.
APPLIED_LIST_URL = "https://www.linkedin.com/jobs-tracker/?stage=applied"
PROFILE_URL = "https://www.linkedin.com/in/me/"
#: Manage Pages. The one surface in this design where the state is read off the
#: SAME page the click lands on AND the click is anchored to a row rather than
#: to the whole page.
FOLLOWED_PAGES_URL = "https://www.linkedin.com/mynetwork/network-manager/company/"

#: The two surfaces the seven sanctioned-and-refusing actions read, both
#: ALREADY on the read allowlist before this wave and neither widened for it.
#: The feed is loaded here for the same reason ``linkedin_auth_status`` loads
#: it -- it is the cheapest signed-in page -- and the settings index is the one
#: admitted on 2026-08-30's side-effect ruling.
#:
#: WHAT THE SETTINGS URL ACTUALLY REACHES, measured 2026-08-30 and recorded
#: because it surprised the ruling that admitted it: LinkedIn REDIRECTS
#: ``/mypreferences/d/`` to ``/mypreferences/d/categories/account``, which is a
#: url ``readonly._FORBIDDEN_URL_SUBSTRINGS`` refuses. ``assert_read_url``
#: gates the REQUESTED url and the landed url is never re-checked, so the
#: forbidden entry added that same day does not stop this. That is the same
#: shape as the ``/messaging/`` redirect this package already documents, and
#: it is reported rather than papered over: the second gate is a gate on what
#: is ASKED FOR, not on where LinkedIn takes you.
FEED_URL = "https://www.linkedin.com/feed/"
SETTINGS_URL = "https://www.linkedin.com/mypreferences/d/"

#: ONE NAMED SETTINGS PAGE, and the only one below the index this server may
#: reach. Admitted to ``readonly._ALLOWED_URL_PATTERNS`` on 2026-08-31 by an
#: anchored pattern naming this page and nothing else, on the operator's ruling
#: that a setting is admitted BY NAME or not at all -- ``Close and delete
#: account`` and ``Hibernate account`` live in the same address family.
#:
#: WHY THIS IS A SEPARATE CONSTANT FROM :data:`SETTINGS_URL` rather than a
#: format string over it. A template would make the family addressable from one
#: place, which is exactly the shape the ruling refused; two literals cannot be
#: pointed at a third page without somebody writing that page's name down.
#:
#: WHAT IT RENDERS, measured FOUR TIMES across two days -- twice on 2026-08-31
#: in the previous wave, and twice today, the second of those the first reading
#: ever taken with a ``checked`` field to read. All four agree: 20 controls,
#: ``forms: 0``, ``buttons: 1``, ``links: 16``, ``dialogs: 0``, and NO
#: REDIRECT. Three radios named through ``aria-labelledby``, none of them
#: inside a container.
DARK_MODE_URL = "https://www.linkedin.com/mypreferences/d/dark-mode"

#: The three destinations dark mode has, EXACTLY as LinkedIn renders them and
#: in the case it renders them in. Read off the live page rather than typed
#: from memory, which is why they are here rather than inline: a destination
#: this server has never seen rendered is one its gate may not offer.
DARK_MODE_STATES: tuple[str, ...] = ("Always off", "Always on", "Device settings")

#: ONE job posting, as a READ. Named separately from any spec's
#: ``url_template`` and used by exactly one action -- ``apply_job``, which has
#: NO write surface at all and must still be able to look at the posting in
#: order to say why it will not act. Keeping it distinct is the whole point: a
#: read url borrowed as a write template is how an action with no measured
#: surface acquires one by accident.
JOB_POSTING_URL = "https://www.linkedin.com/jobs/view/{target}/"

#: Rows to harvest from the saved list. Generous on purpose: this is not a
#: display limit, it is how much of the list the reconciliation gets to see,
#: and a harvest capped below LinkedIn's own count would MANUFACTURE the
#: "partial list" answer instead of measuring it.
SAVED_LIST_MAX_ROWS = 150


@dataclass(frozen=True)
class Observation:
    """What ONE live read actually saw, and the receipt proving it happened.

    An Observation a caller builds by hand is INERT: it is redeemable only
    while its ``receipt`` is live in :data:`_OBSERVED`, and the only function
    that puts one there is :func:`observe`, which loads pages. That is the
    whole mechanism. It is not a strong claim about a hostile caller -- one
    that fakes the browser is faking the world, and no gate defends against
    that -- it is a claim about the failure that actually happened here: a
    plausible state string, typed by a caller that never looked.
    """

    target: str
    target_kind: str
    #: What the operator can actually CHECK. An id is not something a person
    #: can verify; a job title and an employer are, and so is his own name.
    facts: dict[str, Any]
    #: The url the facts were read from. RECORDED rather than assumed, because
    #: "the page I loaded" and "the page I meant to load" differ exactly when
    #: it matters.
    facts_url: str
    state: str
    #: WHY the state is what it is, including why it is ``unknown``. The read
    #: layer already returns a reason, and dropping it here would collapse
    #: several distinguishable failures back into one word.
    state_why: str
    state_url: str
    #: True only when the state was read off the very page the action would
    #: act on.
    same_page_as_action: bool
    receipt: str
    observed_at: float

    def age(self) -> float:
        return time.monotonic() - self.observed_at

    def expired(self) -> bool:
        return self.age() > OBSERVATION_TTL_SECONDS


#: Live observations by receipt. Process-local, never written to disk, and
#: written to by exactly ONE function -- ``tests/test_writes.py`` asserts that
#: by walking this module's own syntax tree.
_OBSERVED: dict[str, Observation] = {}


#: The longest target string this module will normalise. THIS SERVER'S cap and
#: not LinkedIn's -- LinkedIn's own limits on a post, a comment and an InMail
#: have never been measured here, and citing one would be inventing a number.
#: What the ceiling is actually for is bounding a string that ends up inside a
#: grant, a confirm block and several error messages.
MAX_TARGET_CHARS = 3000

#: How a two-part target is spelled once it is canonical. The separator has to
#: be stable, printable and the same on both calls, because the WHOLE canonical
#: string is what ``consume`` compares -- which is how content gets bound to a
#: token without a second mechanism being invented for it. Change this and
#: every live grant stops matching, which is the correct failure.
TARGET_JOIN = " :: "

#: Targets that are ONE opaque string this server has never measured the shape
#: of, and says so rather than validating a guessed one.
#: ``"member"`` LEFT THIS SET ON 2026-09-27 (lane L5): it was
#: ``send_invitation``'s kind, his word for a person, and that action is
#: now addressed by the person's profile link (``"rail_profile"``).
_OPAQUE_TARGET_KINDS: frozenset[str] = frozenset({"item_urn"})

#: Targets made of a SUBJECT and the CONTENT that would be published or set.
#: Mapped to the two argument names each takes, so the error a caller reads
#: names its own fields rather than a generic pair.
_COMPOSITE_TARGET_KINDS: dict[str, tuple[str, str]] = {
    "post_text": ("text", ""),
    "item_and_text": ("item", "text"),
    "field_and_value": ("field", "value"),
    "setting_and_value": ("setting", "value"),
    # ``"member_and_text"`` -- a NAME and the words -- left with
    # ``send_message`` on 2026-09-27.
    # 2026-09-24, ``send_reply``. The SUBJECT is a thread id and it is the
    # only part that reaches a url; the content is the reply, typed and never
    # composed here.
    "thread_and_text": ("thread", "text"),
    # 2026-09-27, ``message_from_profile``. The SUBJECT is the profile of the
    # person he names -- canonical as the profile LINK, so re-normalising a
    # canonical target is idempotent -- and only its segment reaches a url.
    "profile_and_text": ("profile", "text"),
    # 2026-10-10, lane U, ``send_attachment``. The SUBJECT is a thread id, as
    # ``send_reply``'s is; the CONTENT is a FILE, canonical as its path
    # relative to the upload root (:func:`attachments.canonical_file`), so no
    # absolute path -- which carries a username -- is bound, printed or kept.
    "thread_and_file": ("thread", "file"),
    # 2026-11-24, lane builds-26, ``endorse_skill`` / ``withdraw_endorsement``.
    # The SUBJECT is the profile of the person he names, canonical as its LINK
    # exactly as ``profile_and_text``'s is; the CONTENT is the skill, in his
    # own words, compared in the page and never typed.
    "profile_and_skill": ("profile", "skill"),
    # 2026-11-26, lane build-msg2, ``publish_group_post`` (census M C64). The
    # SUBJECT is the numeric id of the group he names -- checked by
    # ``group_leave.checked_group_id``, whose refusal reports a SHAPE and never
    # the value -- and only it reaches a url; the CONTENT is his post, typed
    # and never composed here.
    "group_and_text": ("group", "text"),
    # 2026-11-29, lane deletes33, ``set_comment_deleted`` (census M C31). The
    # SUBJECT is the urn of the item the comment sits under, opaque as
    # ``react_to_item``'s is; the CONTENT is the comment's OWN urn, which must
    # read as a ``urn:li:comment:`` urn -- a word, and so a name, is refused
    # by shape and never repeated.
    "item_and_comment": ("item", "comment"),
    # 2026-11-29, lane deletes33, ``set_scheduled_post_deleted`` (census
    # M C17). The SUBJECT is the date and time his post is scheduled for, one
    # strict slot with its UTC offset, kept in its ONE canonical UTC spelling
    # (``schedule_window.canonical_slot``, review33c's F4); the
    # CONTENT is the post's words. The pair names one row of HIS scheduled
    # list, and neither part names a person.
    "time_and_text": ("time", "text"),
}

#: A comment's own urn, as the shape a reader would return it. The parenthesised
#: part is LinkedIn's (the item and the comment's number) and is held to a
#: closed alphabet, so no word -- and so no name -- passes (lane deletes33).
_COMMENT_URN = re.compile(r"urn:li:comment:\([A-Za-z0-9:,_-]{3,200}\)")

#: THE TARGET KINDS OF A NAMED PERSON'S PROFILE (2026-09-27). The one-part
#: kind is Connect's; the two-part kind is Message's. Both are CANONICAL AS
#: THE PROFILE LINK -- ``https://www.linkedin.com/in/<segment>/`` -- composed
#: by the named-profile door from the caller's own argument, and both reach a
#: url only through :func:`url_target_of`, which hands the template the
#: SEGMENT. A name is never a target: :func:`named_profile.profile_segment`
#: refuses anything that is not a link or a member id.
_PROFILE_TARGET_KINDS: frozenset[str] = frozenset(
    {"profile", "profile_and_text", "profile_and_skill"}
)


def _canonical_profile(value: Any) -> str:
    """The canonical profile LINK for a caller's link or member id, or raise."""
    return named_profile.profile_url(named_profile.profile_segment(value))


def _clean_target_part(spec: WriteSpec, name: str, value: Any) -> str:
    """One component of a target, checked for the things that ARE checkable."""
    text = str(value if value is not None else "").strip()
    if not text:
        raise WriteAttemptError(
            f"{spec.action!r} needs {name!r} and got {value!r}. An empty "
            "component would make two different targets canonicalise to the "
            "same string, and the whole canonical string is what binds a "
            "confirm token to what it was minted for."
        )
    if len(text) > MAX_TARGET_CHARS:
        raise WriteAttemptError(
            f"{spec.action!r} was given {len(text)} characters for {name!r} "
            f"and this server normalises at most {MAX_TARGET_CHARS}. The cap "
            "is this server's, not LinkedIn's -- nobody here has measured "
            "LinkedIn's."
        )
    if TARGET_JOIN in text:
        raise WriteAttemptError(
            f"{spec.action!r} was given {TARGET_JOIN!r} inside {name!r}. That "
            "is the separator a two-part target is canonicalised with, so a "
            "component containing it could make two different targets produce "
            "one canonical string -- and a token bound to an ambiguous target "
            "is bound to nothing."
        )
    if any(character in text for character in "\r\n\t"):
        raise WriteAttemptError(
            f"{spec.action!r} was given a control character inside {name!r}. A "
            "target ends up inside a confirm block a human reads and inside "
            "an error message, and a newline in either is how a reader is "
            "shown one thing while another is bound."
        )
    return text


def _text_component_of(spec: WriteSpec, target: str) -> str:
    """The part of a canonical target that would be TYPED. Never composed here.

    A composite target is ``subject :: content`` and a ``post_text`` target is
    content alone. This returns the content half and nothing else, so the
    string handed to the one fill site is provably a slice of the very target
    the preview printed and the token was minted against.

    IT REFUSES RATHER THAN GUESSING. An action that types must declare a
    target kind this function knows how to split; anything else raises, which
    is a refusal before a fill rather than a fill of the wrong string.
    """
    kind = spec.target_kind
    if kind not in _COMPOSITE_TARGET_KINDS:
        raise WriteAttemptError(
            f"{spec.action!r} is in TYPING_ACTIONS and its target_kind "
            f"{kind!r} has no content component, so there is nothing measured "
            "to type. A fill will not be built from a target this module "
            "cannot split."
        )
    first, second = _COMPOSITE_TARGET_KINDS[kind]
    if not second:
        return target
    if target.count(TARGET_JOIN) != 1:
        raise WriteAttemptError(
            f"{spec.action!r} holds a target that is not the canonical "
            "two-part form, so its content half cannot be identified. "
            "Refusing to type any part of it."
        )
    return target.split(TARGET_JOIN, 1)[1]


# ``_subject_component_of`` STOOD HERE until 2026-09-27: the mirror of
# :func:`_text_component_of`, which split off the half of a two-part target
# that names WHO, for the one action that typed a recipient --
# ``send_message``. It left with that action (lane L5, the orchestrator's
# order of 23:36), so every fill in this module now types a bare
# ``_text_component_of`` slice, which ``tests/test_typed_bytes.py`` asserts.


def url_target_of(spec: WriteSpec, target: str) -> str:
    """The part of a target that goes INTO A URL. Never the part he typed.

    ADDED 2026-09-05, AND IT IS A REPAIR RATHER THAN A TIDY-UP.
    ``comment_on_item``'s target is ``item :: text`` and every
    ``url_template.format(target=...)`` site was handed the canonical string
    WHOLE, so the address it built was::

        https://www.linkedin.com/feed/update/<urn> :: Congratulations on the
        launch./

    Two things came out of that, both measured by driving the real gate over
    frozen worlds rather than read off this source:

    * the confirm block printed THAT as ``where.url`` -- the field naming the
      page the action would act on, which is the one thing he can check the
      target against. It is not a page. It is his own sentence wearing an
      address's shape, in the place a reader trusts most.
    * ``assert_write_url`` rebuilt the same string and its own ``url_pattern``
      refused it, so ``perform`` raised ``fails its own pattern`` with ZERO
      navigations. The action was in ``PERFORMABLE``, was minting real confirm
      tokens, and could not act -- the shape ``update_profile_field`` shipped
      in on 2026-09-02.

    NOBODY RULED THAT A URL GETS THE WHOLE TARGET, and nothing required it.
    Counted off the live specs the day this was written: FIVE actions carry a
    composite target and ``comment_on_item`` is the ONLY one whose
    ``url_template`` also carries a ``{target}`` placeholder -- ``publish_post``,
    ``update_profile_field``, ``update_setting`` and ``send_message`` all
    address CONSTANTS, so ``format`` had nothing to substitute and the defect
    could not show on any of them. The invariant held by coincidence across
    four actions and broke on the first one to test it, which is the same
    shape as the nine sites that assumed url-presence and performability
    coincide.

    IT DOES NOT RAISE, and that is the difference from its neighbour.
    :func:`_text_component_of` refuses a non-composite target -- as its
    subject twin did until 2026-09-27 -- because it exists to feed a FILL,
    where guessing types the wrong string under his name. This feeds a url that is then
    checked against an anchored pattern, and every simple-target action
    passes its whole target through here unchanged -- so a refusal would break
    ten working actions to describe one. A composite target that is not in
    canonical two-part form also falls through unchanged, and the pattern
    refuses it downstream, where the refusal can name the url.

    ONE SPELLING, USED AT EVERY SITE. The split is written once here and
    ``tests/test_comment_gate_reads_the_item_it_acts_on.py`` drives the real
    door; a second spelling of it would be a second way to disagree with it,
    which is the rule this module already applies to the two functions above.
    """
    kind = spec.target_kind
    if spec.action == "set_admitted_setting":
        # THE ADMITTED PAGE'S ADDRESS, BY ITS NAME (lane S, 2026-10-10): the
        # target names a page and a control, and the registry holds the page's
        # CONSTANT address. The path after the host is returned -- never
        # raising -- and the anchored pattern refuses anything else.
        return settings_writer.page_path_for_target(target, TARGET_JOIN)
    if kind == "profile":
        # THE SEGMENT OF THE CANONICAL LINK, 2026-09-27: the template is
        # ``https://www.linkedin.com/in/{target}/`` and the grant holds the
        # link, so the segment is re-derived here through the same parser
        # that canonicalised it -- never sliced out of a string by position.
        return named_profile.profile_segment(target)
    if kind not in _COMPOSITE_TARGET_KINDS:
        return target
    _first, second = _COMPOSITE_TARGET_KINDS[kind]
    if not second:
        # A one-component composite -- ``publish_post``, whose whole target IS
        # the text. There is no subject to take, and its url is a constant, so
        # what is returned here reaches no placeholder.
        return target
    if target.count(TARGET_JOIN) != 1:
        return target
    subject = target.split(TARGET_JOIN, 1)[0]
    if kind in _PROFILE_TARGET_KINDS:
        return named_profile.profile_segment(subject)
    return subject


#: THE ACTIONS THAT PUT A FILE FROM THIS MACHINE INTO A COMPOSER.
#:
#: **IT IS EMPTY, AND THAT IS THE DESIGN RATHER THAN AN UNFINISHED EDIT.**
#:
#: The operator opened file upload on 2026-09-04 -- profile photo, post media
#: and message attachments, all three -- and that ruling is what
#: ``readonly.SANCTIONED_MUTATIONS``'s fifth entry records. A ruling is not a
#: surface. Each of those three composers still needs its own file-input
#: measured, its own submit gate, and its own target shape, and every one of
#: those is work with a live page in it. What landed here is the MECHANISM and
#: its guard: the path check, the digest, the drain point, the block he reads.
#:
#: SO WHAT DOES THIS SET BUY WHILE IT IS EMPTY. It is the ONE place an upload
#: becomes possible for an action, so wiring the first composer is a one-line
#: diff a reviewer can see, sitting next to this paragraph -- rather than an
#: upload appearing as a side effect of some other change to ``perform``. The
#: same order this package already used for its confinement rule, written and
#: driven at synthetic code long before ``perform`` had a body, so that the
#: day it did the rule was already load-bearing rather than remembered.
#:
#: WHAT AN ACTION MUST BRING WITH IT TO JOIN. A ``target_kind`` in
#: :data:`_COMPOSITE_TARGET_KINDS` whose CONTENT component is the file path,
#: and a selector for the file input from ``_live_control``. See
#: :func:`_file_component_of` for the one shape this vocabulary does NOT yet
#: express -- an action carrying text AND a file -- and why that is left to
#: the wave that first needs it rather than invented here.
#:
#: ONE ACTION SINCE 2026-10-10 (lane U): ``send_attachment``, a file into one
#: conversation he names. It brings what the paragraph above asks for: a
#: ``target_kind`` whose content component is the file (``thread_and_file``),
#: and an arm in ``_live_control`` that measured the input and returns
#: :data:`UPLOAD_CONTROL_KIND` -- aimed by the label of the button the input
#: shares its wrapper with, on a real capture. Post media and the profile
#: photo stay unwired: neither surface has a captured file input.
UPLOAD_ACTIONS: frozenset[str] = frozenset({"send_attachment"})

#: THE CONTROL CLASSIFICATION AN UPLOADING ACTION'S ARM MUST RETURN, and the
#: half of the paragraph above that used to be prose only.
#:
#: ``_live_control`` returns ``(state, why, selector)`` and, from the one arm
#: with something more to say, a FOURTH element naming what KIND of mutation
#: the control it measured takes -- ``"select_option"`` for a ``select`` tag,
#: ``"fill"`` for anything else in that editor. ``perform`` defaults the
#: missing element to ``"click"``.
#:
#: THE UPLOAD QUEUE WAS THE ONE QUEUE THAT NEVER CONSULTED IT. It was loaded
#: on ``spec.action in UPLOAD_ACTIONS`` alone, so it inherited whatever
#: selector that action's arm had built for its own purpose -- measured
#: 2026-09-04 with ``publish_post`` forced into the set: the post EDITOR, a
#: contenteditable div. Nothing in this package refused it; Chromium did.
#:
#: SO THIS CONSTANT IS THE CONTRACT A WIRING WAVE SATISFIES. An arm that has
#: read a control and established it is a file input returns this as its
#: fourth element; ``perform`` refuses to hand a file to anything else. The
#: derivation belongs in the arm, beside the reading, exactly as the
#: ``select`` tag's does -- never at the call site from a selector string.
#:
#: IT IS DELIBERATELY THE PLAYWRIGHT METHOD NAME. The other kinds are
#: (``fill``, ``select_option``), the sanction is keyed on the same vocabulary
#: (``readonly.SANCTIONED_MUTATIONS``'s fifth entry is
#: ``("linkedin_server/writes.py", "perform", "set_input_files")``), and one
#: word meaning one thing in both places is what stops a future reader
#: inventing a mapping between two spellings of the same idea.
UPLOAD_CONTROL_KIND: str = "set_input_files"


def _file_component_of(spec: WriteSpec, target: str) -> uploads.UploadFile:
    """The FILE named by a canonical target, resolved and checked. Never composed.

    THE THIRD MEMBER OF A FAMILY, and it exists for the reason the others
    did. ``_text_component_of`` returns the half that would be TYPED;
    ``_subject_component_of`` returned the half that names WHO, until it left
    with ``send_message`` on 2026-09-27; this returns the half that names a
    FILE, and each takes a slice of the very target the preview printed and
    the token was minted against.

    **THE PATH IS NEVER BUILT HERE.** That is the whole property. Every other
    act this package performs works on something already on the page; an
    upload takes a path naming a file on this machine, and a path this server
    composed would be a file the operator never saw named. So the path arrives
    as a component of the grant, ``consume`` has already refused any token
    whose target did not match, and what is opened is provably what he read.

    AND THE PATH ALONE IS NOT ENOUGH, which is why this returns a resolved
    :class:`uploads.UploadFile` rather than a string. A path is not a file: it
    can point outside the declared root, name a symlink, name a directory, or
    name nothing at all, and none of those is visible in the string. Every one
    of them is refused by ``uploads.resolve_upload_file``, by name.

    IT REFUSES RATHER THAN GUESSING, on the same rule as its two siblings: an
    action that uploads must declare a target kind this module knows how to
    split, and anything else raises before a file is opened.

    THE SHAPE THIS VOCABULARY DOES NOT YET EXPRESS, named rather than left to
    be discovered: an action carrying BOTH text and a file -- a post with an
    image and a caption -- needs a THREE-part target, and
    :data:`_COMPOSITE_TARGET_KINDS` maps a kind to exactly two components. It
    is not invented here. Nothing has measured a composer that needs it, and
    this package's own rule is that a shape nobody has seen does not get
    asserted; the wave that wires the first such composer owns that decision
    and will have a live surface to take it against.
    """
    kind = spec.target_kind
    if kind not in _COMPOSITE_TARGET_KINDS:
        raise WriteAttemptError(
            f"{spec.action!r} is in UPLOAD_ACTIONS and its target_kind "
            f"{kind!r} has no content component, so there is nothing measured "
            "to upload. A file will not be chosen from a target this module "
            "cannot split."
        )
    return uploads.resolve_upload_file(_text_component_of(spec, target))


def _opaque_target(spec: WriteSpec, raw: str) -> str:
    """A single-component target whose SHAPE this server has never measured.

    THIS DECLINES TO VALIDATE, AND THAT IS THE HONEST ANSWER RATHER THAN A
    GAP. A feed item is addressed by a urn and a member by a slug, and this
    server has read NEITHER unshaped: ``linkedin_surface_census`` substitutes
    ``<urn>`` and ``<member>`` out before anything is counted, deliberately,
    so that a census cannot publish an identifier. So the exact form is
    unmeasured, and a normaliser that enforced ``urn:li:activity:<digits>``
    would be doing precisely what this package refuses to do with a selector:
    asserting a shape nobody has seen.

    WHY ACCEPTING IT WAS SAFE UNTIL 2026-09-01, AND WHERE THE PROTECTION LIVES
    NOW. This paragraph used to read: *"Both actions that use this hold no
    ``url_template``, so mint refuses them a grant at ISSUE... If either is
    ever made performable, THIS FUNCTION IS THE FIRST THING THAT MUST
    CHANGE."* ``react_to_item`` became performable on 2026-09-01 and that
    sentence stopped being true the same day, so it is corrected here rather
    than left as a guarantee nobody re-read.

    THIS FUNCTION DID NOT HAVE TO CHANGE, and the reason is worth stating
    because the old warning aimed at the wrong place. The protection is not
    validation here; it is :data:`WriteSpec.url_pattern`, enforced by
    :func:`assert_write_url`, which REBUILDS the url from the grant and
    refuses it unless the whole thing matches an anchored pattern. For
    ``react_to_item`` that pattern is ``urn:li:[A-Za-z]+:[0-9]+``, so a target
    that is not a urn cannot produce a url that passes the write door -- the
    shape is enforced where the string is USED rather than where it arrives,
    which is strictly stronger because it also covers a target that changed
    shape in between.

    SO THE RULE FOR THE NEXT ONE, stated as a check rather than a warning: an
    opaque-kind action that becomes performable must carry a ``url_pattern``
    that CONSTRAINS its target, and
    ``tests/test_opaque_targets.py`` fails if one does not.
    ``send_invitation`` WAS the case that showed why the rule is about the
    pattern and not about this function: its target was a NEEDLE, which has no
    shape to enforce at all. Since 2026-09-27 it is addressed by a profile LINK
    (``"rail_profile"``), parsed by the named-profile parser, and is no longer
    opaque; its url_template is still a constant carrying no ``{target}``.
    """
    return _clean_target_part(spec, spec.target_kind, raw)


def _composite_target(spec: WriteSpec, target: Any) -> str:
    """A target made of a subject and the content that would be published.

    CONTENT IS PART OF THE TARGET, and that is the whole mechanism by which a
    confirm token is bound to the words it was shown for. There is no second
    gate: :func:`consume` already refuses a token whose ``target`` does not
    match, and the tool rebuilds the same canonical string from the same
    arguments on both calls -- so changing the text between the preview and
    the confirmation produces "token was minted for target X, not Y" for free.

    Without this, a caller could read a preview of one comment and confirm a
    different one, which is the same class of hole as a boolean standing in
    for a token: the thing the human approved and the thing that happens would
    be joined by nothing but good intentions.
    """
    first, second = _COMPOSITE_TARGET_KINDS[spec.target_kind]
    if not second:
        value = target
        if isinstance(target, dict):
            value = target.get(first)
        return _clean_target_part(spec, first, value)
    if spec.target_kind == "thread_and_file":
        # THE FILE HALF, CANONICAL AS ITS PATH RELATIVE TO THE UPLOAD ROOT
        # (lane U, 2026-10-10). The caller's spelling -- absolute or relative
        # -- goes through every property of ``uploads`` and comes back as the
        # root-relative name, which re-normalises to itself; an absolute path
        # carries a username and would otherwise be bound, printed and kept.
        if isinstance(target, str) and target.count(TARGET_JOIN) == 1:
            subject, _, content = target.partition(TARGET_JOIN)
        elif isinstance(target, dict):
            subject, content = target.get(first), target.get(second)
        else:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by {first!r} AND {second!r} "
                "together: the conversation's thread id and the file, as a "
                "mapping of the two."
            )
        return (
            _clean_target_part(spec, first, subject)
            + TARGET_JOIN
            + attachments.canonical_file(_clean_target_part(spec, second, content))
        )
    if spec.target_kind in _PROFILE_TARGET_KINDS:
        # THE SUBJECT IS A PROFILE, CANONICAL AS ITS LINK (2026-09-27). The
        # caller's link or member id goes through the named-profile parser, so
        # a bare word -- a name -- is refused here, before a token exists, and
        # the canonical link re-parses to itself on the second normalisation.
        if isinstance(target, str) and target.count(TARGET_JOIN) == 1:
            subject, _, content = target.partition(TARGET_JOIN)
        elif isinstance(target, dict):
            subject, content = target.get(first), target.get(second)
        else:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by {first!r} AND {second!r} "
                "together: the profile of the person you name and the exact "
                "words, as a mapping of the two."
            )
        return (
            _canonical_profile(_clean_target_part(spec, first, subject))
            + TARGET_JOIN
            + _clean_target_part(spec, second, content)
        )
    if spec.target_kind == "group_and_text":
        # THE SUBJECT IS A GROUP, CANONICAL AS ITS DIGITS (lane build-msg2,
        # 2026-11-26). A group's NAME or slug is refused here, before a token
        # exists, and the refusal never repeats it: a group named after a
        # person makes it a person's name (``group_leave.checked_group_id``).
        if isinstance(target, str) and target.count(TARGET_JOIN) == 1:
            subject, _, content = target.partition(TARGET_JOIN)
        elif isinstance(target, dict):
            subject, content = target.get(first), target.get(second)
        else:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by {first!r} AND {second!r} "
                "together: the numeric id of the group you name and the exact "
                "words, as a mapping of the two."
            )
        # THE COMPONENT RULES EVERY COMPOSITE KIND KEEPS COME FIRST -- empty,
        # over the cap, the separator, a control character -- so this kind
        # refuses exactly as its siblings do; only then the group's shape.
        digits, why = group_leave.checked_group_id(_clean_target_part(spec, first, subject))
        if digits is None:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by the numeric LinkedIn group id "
                "-- as linkedin_group_memberships returns it -- and the value "
                f"given is not one: {why} A name is not accepted here, and it "
                "is not repeated here either."
            )
        return digits + TARGET_JOIN + _clean_target_part(spec, second, content)
    if spec.target_kind in ("item_and_comment", "time_and_text"):
        # LANE DELETES33, 2026-11-29: the two deletes whose second part is not
        # his words. Each part is checked by SHAPE before anything else, and a
        # refusal names the shape, never the value -- a word here could be a
        # person's name, and an error message is a page string like any other.
        if isinstance(target, str) and target.count(TARGET_JOIN) == 1:
            subject, _, content = target.partition(TARGET_JOIN)
        elif isinstance(target, dict):
            subject, content = target.get(first), target.get(second)
        else:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by {first!r} AND {second!r} "
                "together, as a mapping of the two."
            )
        head = _clean_target_part(spec, first, subject)
        tail = _clean_target_part(spec, second, content)
        if spec.target_kind == "item_and_comment" and not _COMMENT_URN.fullmatch(tail):
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by the item's urn and the "
                "COMMENT's own urn -- 'urn:li:comment:(...)', as a reader "
                "returns it -- and the comment value given is not one. A name "
                "is not accepted, and it is not repeated here."
            )
        if spec.target_kind == "time_and_text":
            # ONE CANONICAL FORM PER SLOT (the cold boundary review's F4): the
            # head is replaced by its UTC spelling, so two spellings of one
            # instant -- another offset, or digits from another script, which
            # the slot no longer accepts -- bind ONE target, never two.
            canonical = schedule_window.canonical_slot(head)
            if canonical is None:
                raise WriteAttemptError(
                    f"{spec.action!r} is addressed by the date and time the post is "
                    "scheduled for, as one slot YYYY-MM-DDTHH:MM with its UTC offset "
                    "(Z, or +HH:MM / -HH:MM), ASCII digits, to the minute, and the "
                    "value given is not one. It is not repeated here."
                )
            head = canonical
        return head + TARGET_JOIN + tail
    if isinstance(target, str) and target.count(TARGET_JOIN) == 1:
        # THE CANONICAL FORM IS A VALID SPELLING OF THE TARGET, and accepting
        # it is what makes this function IDEMPOTENT. It was not, and the
        # consequence was structural rather than cosmetic: ``preview`` mints
        # with ``observation.target``, which ``observe`` had already
        # canonicalised, so ``mint`` re-normalised its own output -- and for a
        # two-part kind that raised "its target is a mapping of the two, not
        # str". THE FIRST COMPOSITE ACTION TO GET A URL_TEMPLATE COULD NOT BE
        # PREVIEWED AT ALL, and nothing had caught it because until then
        # ``mint`` refused every composite action one line earlier, on the
        # missing surface.
        #
        # EXACTLY ONE SEPARATOR, and that is not a formality. Two would make
        # the split ambiguous, and a target that can be read two ways is bound
        # to neither -- which is the same property ``_clean_target_part``
        # protects by refusing a component that CONTAINS the separator. A
        # string with no separator stays refused by the message below, because
        # for a two-part kind it names only half of what is being confirmed.
        subject, _, content = target.partition(TARGET_JOIN)
        return (
            _clean_target_part(spec, first, subject)
            + TARGET_JOIN
            + _clean_target_part(spec, second, content)
        )
    if not isinstance(target, dict):
        raise WriteAttemptError(
            f"{spec.action!r} is addressed by {first!r} AND {second!r} "
            f"together, so its target is a mapping of the two, not "
            f"{type(target).__name__}. The content is part of the target on "
            "purpose: it is what binds a confirm token to the exact words the "
            "preview showed."
        )
    return (
        _clean_target_part(spec, first, target.get(first))
        + TARGET_JOIN
        + _clean_target_part(spec, second, target.get(second))
    )


def _is_clear_target(spec: WriteSpec, target: Any) -> bool:
    """Whether a CANONICAL target is a CLEAR: ``update_profile_field``'s
    ``<field> :: `` -- one separator, and nothing after it. Only
    :func:`_clear_target` can produce one; see :mod:`field_restore`."""
    return (
        spec.action == "update_profile_field"
        and isinstance(target, str)
        and target.count(TARGET_JOIN) == 1
        and target.endswith(TARGET_JOIN)
    )


def _clear_target(spec: WriteSpec, target: Any) -> Optional[str]:
    """THE ONE ADMISSION OF AN EMPTY VALUE (2026-10-10, census row P A8).

    ``update_profile_field`` asking for EXACTLY ``""`` -- a string, empty
    after the strip every value gets -- for a field whose live restore record
    (:mod:`field_restore`) says this server's own verified write read the
    field's prior value as ``""`` before typing. Then, and only then, the
    canonical target is ``<field> :: ``: the field, the separator, and an
    EMPTY second half.

    WHY THAT SPELLING IS NOT THE AMBIGUITY ``_clean_target_part`` REFUSES.
    Neither half may contain the separator and the field half is never empty,
    so ``<field> :: `` partitions one way only -- into that field and the
    empty string -- and no other field or value canonicalises to it. The
    token binds it exactly as it binds any other target.

    THREE ANSWERS. None when this is not that request at all -- another
    action, a value that is not empty, a value that is not a string (None is
    "absent", never "empty") -- so the ordinary path canonicalises it and
    refuses an empty component exactly as it always has. The clear target when
    a record admits it. And a REFUSAL when it IS that request and nothing
    admits it: the ordinary refusal verbatim, then why the one exception does
    not apply -- no record for this field, used, expired, or the field is the
    Premium badge switch, which takes 'on' or 'off' and is never cleared.
    """
    if spec.action != "update_profile_field" or spec.target_kind != "field_and_value":
        return None
    first, second = _COMPOSITE_TARGET_KINDS[spec.target_kind]
    if isinstance(target, str) and target.count(TARGET_JOIN) == 1:
        subject, _, value = target.partition(TARGET_JOIN)
    elif isinstance(target, dict):
        subject, value = target.get(first), target.get(second)
    else:
        return None
    if not isinstance(value, str) or value.strip():
        return None
    field_name = _clean_target_part(spec, first, subject)
    if field_name == profile_editor.PREMIUM_BADGE_TITLE:
        why: Optional[str] = (
            repr(profile_editor.PREMIUM_BADGE_TITLE) + " is a switch and takes "
            "'on' or 'off'; a clear empties a typed field and never a switch."
        )
    else:
        why = field_restore.why_no_clear(field_name)
    if why is not None:
        # FAIL-CLOSED: the ordinary refusal's own words lead, in the raise --
        # the one place this module renders an exception's text -- and the
        # refusal is raised whether or not the ordinary check gave any.
        try:
            _clean_target_part(spec, second, value)
        except WriteAttemptError as exc:
            raise WriteAttemptError(str(exc) + " " + why) from None
        raise WriteAttemptError(why)
    return field_name + TARGET_JOIN


def _target_for(spec: WriteSpec, target: Any) -> str:
    """Normalise ``target`` to the shape THIS action is addressed by, or raise.

    Two kinds, because the four actions are not all addressed the same way and
    pretending they were produced a real defect: before this existed, the only
    grant ``set_open_to_work`` could hold was a JOB-ID grant for a profile
    setting, and the block the operator read printed a ``job_id`` for it.
    """
    raw = str(target if target is not None else "").strip()
    if spec.target_kind == "job_id":
        if not raw.isdigit() or len(raw) < 6:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by a numeric LinkedIn job id, "
                f"got {target!r}. The read url is built from that integer, "
                "which is why it may not be a string a caller chose."
            )
        return raw
    if spec.target_kind == "company_id":
        # THE NUMERIC ID AND NOT THE NAME, though the name is what the control
        # this acts on says out loud. A display name is chosen by somebody
        # else, collides, and changes; the id is the only stable key the
        # surface offers, and the row must carry it for the click to be
        # anchored at all. The gate still PRINTS the name -- an id is not
        # something a person can check.
        if not raw.isdigit() or len(raw) < 4:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by the numeric LinkedIn company "
                f"id, got {target!r}. Call linkedin_followed_companies to read "
                "the id beside each Page you follow. A name is not accepted "
                "here: names collide and are not yours to rely on, and the "
                "click is anchored to the row carrying the id."
            )
        return raw
    if spec.target_kind == "group_id":
        # THE NUMERIC GROUP ID, AND THE REFUSAL NEVER REPEATS WHAT IT GOT. The
        # commonest wrong value is the group's NAME or slug, and a group named
        # after a person makes that a person's name -- so, unlike the two
        # kinds above, this refusal reports a SHAPE, through the builder
        # ``group_page`` already ships for this very id (``group_leave``).
        digits, why = group_leave.checked_group_id(raw)
        if digits is None:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by the numeric LinkedIn group id "
                "-- as linkedin_group_memberships returns it -- and the value "
                f"given is not one: {why} A name is not accepted here, and it "
                "is not repeated here either."
            )
        return digits
    if spec.target_kind == "invitation_profile":
        # THE MEMBER ON THE OTHER END OF ONE PENDING INVITATION (lane
        # build-net2, 2026-11-26: N 15, N 16, N 10), canonical as the profile
        # LINK -- the named-profile parser, a link or a member id, never a name,
        # refused before a token exists -- exactly as ``rail_profile`` is. NOT a
        # named-profile kind: nothing loads it. The invitation manager's rows
        # are compared against its segment, in the page.
        return _canonical_profile(raw)
    if spec.target_kind == "job_search":
        # ONE JOB SEARCH, AS THE QUERY ITS OWN KEYWORDS COMPOSE (2026-11-25,
        # lane build-jmn26, J 31; keywords alone since lane jobs7's AI arm, a
        # place refused until the AI route's place is measured) --
        # ``search_alert_switch``'s one spelling, which the tool composes from
        # its arguments and this re-derives, so a hand-written query never
        # reaches a url. The refusal describes the shape and never repeats the
        # value.
        query, why = search_alert_switch.canonical(raw)
        if query is None:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by one job search -- its keywords, "
                f"composed by its tool -- and the value given is not one: {why}"
            )
        return query
    if spec.target_kind == "recommendations_feedback":
        # HIS ANSWER, YES OR NO (2026-11-26, lane build-jobs2, J 163): one of
        # the two buttons the feedback block draws, from his own argument --
        # the press is chosen by it from a closed table, never built from it.
        # The refusal describes the shape and never repeats the value.
        answer, why = job_feedback.canonical_answer(raw)
        if answer is None:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by his answer to the question "
                f"under his recommended jobs, and the value given is not one: {why}"
            )
        return answer
    if spec.target_kind == "thread_id":
        # ONE CONVERSATION, BY THE ID HE COPIED FROM HIS OWN BROWSER (lane
        # build-msg2, 2026-11-26, the conversation menu's acts): the shape the
        # read boundary admits for a thread, checked by ``threads``' own
        # validator. The refusal names the shape and never repeats the value.
        if not threads.valid_thread_id(raw):
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by one conversation's thread id -- "
                "the part of its address after /messaging/thread/, copied from "
                "your own browser: a digit first, then letters, digits, '-', "
                "'_', '=' and '%' -- and the value given is not one. It is not "
                "repeated here."
            )
        return raw
    if spec.target_kind == "resume_file":
        # ONE OF HIS OWN STORED RESUMES, BY ITS FILE NAME (lane build28,
        # 2026-11-28, P M3): exactly as linkedin_application_settings returns
        # it -- his own text, HIS-OWN-TEXT-AT-RUNTIME -- compared in the page,
        # never typed and never a person. The refusal never repeats the value.
        name, why = resume_files.checked_file_name(target if isinstance(target, str) else raw)
        if name is None:
            raise WriteAttemptError(
                f"{spec.action!r} is addressed by one stored resume's file name, "
                f"exactly as linkedin_application_settings returns it: {why}"
            )
        return name
    if spec.target_kind == "resume_upload":
        # ONE FILE OF HIS, FROM THE DECLARED UPLOAD ROOT (lane build28,
        # 2026-11-28, P M1), canonical as its path relative to that root --
        # the attachment's own spelling (``attachments.canonical_file``), so
        # every check on the path runs before a preview loads anything and
        # no absolute path, which carries a username, is bound or printed.
        return attachments.canonical_file(raw)
    if spec.target_kind == "self":
        if raw.casefold() not in {"self", "me", ""}:
            raise WriteAttemptError(
                f"{spec.action!r} acts on YOUR OWN PROFILE and takes no id, so "
                f"{target!r} names nothing. Pass 'self'."
            )
        return "self"
    if spec.target_kind == "profile":
        # A NAMED PERSON'S PROFILE, canonical as its link (2026-09-27). See
        # :data:`_PROFILE_TARGET_KINDS`: a link or a member id, never a name.
        return _canonical_profile(raw)
    if spec.target_kind == "rail_profile":
        # ``send_invitation``'s, 2026-09-27: the same parser -- a link or a
        # member id, never a name, refused before a token exists -- and the
        # same canonical link. NOT a named-profile kind: nothing loads it; the
        # rail on his own profile is compared against it, in the page.
        return _canonical_profile(raw)
    if spec.target_kind in _OPAQUE_TARGET_KINDS:
        return _opaque_target(spec, raw)
    if spec.target_kind in _COMPOSITE_TARGET_KINDS:
        # THE CLEAR, ASKED FIRST (2026-10-10, census row P A8): the one place
        # an empty value is admitted, and it answers None for everything that
        # is not that request -- so every other target, and every empty value
        # it does not admit, takes the ordinary path below unchanged.
        cleared = _clear_target(spec, target)
        if cleared is not None:
            return cleared
        canonical = _composite_target(spec, target)
        if spec.action == "update_profile_field":
            # THE PREMIUM BADGE IS A SWITCH (P B9), so it takes one of two
            # values and nothing else. Refused HERE, where ``observe`` and
            # ``mint`` both pass, so no token is ever minted for a value the
            # switch cannot take. See ``profile_editor.PREMIUM_BADGE_TITLE``.
            badge_field, _, badge_value = canonical.partition(TARGET_JOIN)
            if (
                badge_field == profile_editor.PREMIUM_BADGE_TITLE
                and badge_value not in profile_editor.PREMIUM_BADGE_STATES
            ):
                raise WriteAttemptError(
                    repr(profile_editor.PREMIUM_BADGE_TITLE)
                    + " is a switch and takes 'on' or 'off'; "
                    + repr(badge_value)
                    + " is neither. Refused before any token exists for it."
                )
        if spec.action == "set_admitted_setting":
            # ONE ADMITTED PAGE, ONE ADMITTED CONTROL, ONE OF ITS VALUES (lane
            # S, 2026-10-10), respelled in LinkedIn's own words -- or refused
            # HERE, where ``observe`` and ``mint`` both pass, so no page is
            # loaded and no token is minted for anything the registry does not
            # admit. See ``settings_writer.canonical_target``.
            canonical = settings_writer.canonical_target(canonical, TARGET_JOIN)
        if spec.action in UPLOAD_ACTIONS:
            # THE FILE IS CHECKED WHERE THE TARGET IS MADE, so that BOTH doors
            # get it. ``observe`` canonicalises and ``mint`` canonicalises
            # again, and this is the only point both of them pass through --
            # so an unusable path is refused before a token exists for it,
            # rather than at render time with a live grant already in the
            # process bound to a file that cannot be opened.
            #
            # THE RESULT IS DISCARDED ON PURPOSE. What is wanted here is the
            # REFUSAL, not the facts: an UploadFile carries a size and a
            # digest that were true a moment ago, and caching either of them
            # on the target would be storing a reading where a string belongs.
            # The preview reads the file for itself and so does the drain
            # point, which is what makes the digest comparison mean anything.
            _file_component_of(spec, canonical)
        return canonical
    raise WriteAttemptError(
        f"{spec.action!r} declares target_kind {spec.target_kind!r}, which "
        "this module has no way to address."
    )


async def _load(navigator: Any, page: Any, url: str, *, surface: str) -> str:
    """Open one allowlisted READ url and return where we actually landed.

    THE PREVIEW IS A READ, so it goes through the READ door -- the same
    ``assert_read_url`` every read tool uses, unrelaxed and still a zero-line
    diff. It is checked HERE as well as inside the navigator so that a
    navigator which skipped it (a test's, a future refactor's) still cannot
    point this module at a surface the allowlist refuses.
    """
    from linkedin_server import readonly
    from linkedin_server.auth import assert_not_authwall

    readonly.assert_read_url(url)
    landed = str(await navigator.goto(page, url) or url)
    assert_not_authwall(landed, surface=surface)
    return landed


#: THE ACTIONS THAT LOAD A NAMED PERSON'S PROFILE, 2026-09-27. A closed set,
#: and :func:`_load_named_profile` refuses every spec outside it -- so the
#: second door is reachable from these two write specs and, since
#: 2026-09-28, from the one read he confirms
#: (``named_profile.load_the_confirmed_profile``), and from nothing else.
NAMED_PROFILE_ACTIONS: frozenset[str] = frozenset(
    {"connect_from_profile", "message_from_profile"}
)

#: THE REFUSING ACTS WHOSE PREVIEW LOADS A NAMED PERSON'S PROFILE, 2026-11-24
#: (lane builds-26). A SEPARATE closed set, and it has to be:
#: :data:`STRICT_PRESS_ACTIONS` contains :data:`NAMED_PROFILE_ACTIONS` and may
#: contain nothing that cannot perform, and these two perform nothing -- the
#: per-skill control has never been captured. :func:`_load_named_profile`
#: admits both sets, so the door is reached from the same one function; the
#: profile is loaded inside the endorsement he names
#: (THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET), never as a measurement.
NAMED_PROFILE_PREVIEW_ACTIONS: frozenset[str] = frozenset(endorse_skill.ACTIONS)

#: THE ACTIONS ``perform`` PRESSES STRICTLY: ``page.click(..., strict=True)``,
#: so a selector matching two elements at the moment of the press THROWS
#: instead of taking the first. Playwright's page-level click is NOT strict
#: unless asked (measured 2026-09-27: two matching buttons, the first was
#: pressed).
#:
#: FIVE BESIDE THE NAMED-PERSON ACTS SINCE LANE L5'S MERGE OF MASTER 52b55b6
#: (2026-09-27, the orchestrator's call (b)). Eight sentences in this package
#: said Playwright's strict mode held a click to one element, of presses that
#: ``perform`` made with no ``strict=`` at all -- so the claim was false and
#: the property it described did not exist. The code was moved to match the
#: claims, action by action, where each action's fixtures MEASURED exactly
#: one match at the moment of every press (a recording run over their tests,
#: every press counted before it was made; the lane L5 record, "Integration:
#: lane L5's merge of master 52b55b6"). The sentences are pinned to this set
#: by ``tests/test_a_strict_mode_claim_is_a_strict_press.py``:
#:
#:   mark_company_interest  company_interest.OFF_CONTROL_IN_CARD   6 presses, 1 each
#:   follow_company_page    dom.COMPANY_PAGE_FOLLOW_CONTROL        6 presses, 1 each
#:                          (its press is dom.COMPANY_PAGE_TOPCARD_FOLLOW_CONTROL
#:                          since 2026-10-26 and BOUND_FOLLOW_CONTROL before it,
#:                          from 2026-10-10, required by the gate to match 1;
#:                          the fixes lane added a 7th press, also matching 1)
#:   update_profile_field   profile_editor.SAVE_SELECTOR          12 presses, 1 each
#:                          and the Premium badge switch           8 presses, 1 each
#:   withdraw_from_group    group_leave.disclosure_selector       16 presses, 1 each
#:                          and the leave item in its row          9 presses, 1 each
#:   follow_company         NEVER PRESSED IN ANY TEST; its label-form control
#:                          counts exactly 1 on each of the three captured
#:                          postings ("Follow" on two, "Following" on the
#:                          third), and its prefixed form 0 on every fixture
#:
#: No press counted 0 or 2+. ``follow_company`` is here on its captures'
#: static count, not on a press, and ``dom.POSTING_FOLLOW_IN_CARD``'s comment
#: says so. FILLS ARE NOT IN THIS: the claims were about presses, and only the
#: named-person acts' fill was measured strict (``perform``'s own note).
#:
#: ``send_invitation`` JOINED LATER THE SAME DAY (the orchestrator's order of
#: 23:36), with its aim: the press is the selector the gate counted --
#: ``dom.rail_invite_control_selector``, the card linking to the profile he
#: gave -- measured to match exactly one control on each of 44 invitation
#: controls in 16 captures, so a second match at press time throws.
STRICT_PRESS_ACTIONS: frozenset[str] = NAMED_PROFILE_ACTIONS | frozenset(
    {
        # 2026-10-10 (lane B4, J 161): the toggle container of the one switch
        # the reader counted in its block; a second match at press time throws.
        "set_similar_jobs_alert",
        "unset_similar_jobs_alert",
        # 2026-11-25 (lane build-jmn26, J 31): the one switch the reader
        # counted in the one alert toggle; a second match at press time throws.
        "set_search_job_alert",
        "unset_search_job_alert",
        # 2026-11-26 (lane build-jobs2, J 163): the one button naming his
        # answer inside the one feedback block; a second match throws.
        "send_recommendations_feedback",
        "mark_company_interest",
        "follow_company_page",
        "update_profile_field",
        "withdraw_from_group",
        # 2026-11-26 (lane build-net2, N 15, N 16, N 10): the one control in the
        # one invitation row the member's link names, counted by the gate as
        # exactly one; strict mode holds the press to that row's control.
        "accept_invitation_to_connect",
        "ignore_invitation_to_connect",
        "withdraw_invitation",
        # 2026-11-26 (lane build-net2, N 154): the one trigger in the
        # permalink's main, then the one item in the menu it owns, each
        # counted as exactly one; a second match at press time throws.
        "mark_not_interested",
        "follow_company",
        # 2026-11-27 (lane msg7, M C36): the same trigger, then the one "Save"
        # in the menu it owns, each counted as exactly one.
        "save_post",
        # 2026-11-30 (lane deletes33's Round T, M C37): the same trigger, then
        # the one "Unsave" in the menu it owns, each counted as exactly one.
        "unsave_post",
        # 2026-11-30 (lane deletes33's Round T, N 154's round trip): the same
        # trigger and "Not interested", then the one "Undo" in the page's
        # main the hide drew, each counted as exactly one.
        "mark_not_interested_and_undo",
        "send_invitation",
        # Lane S, 2026-10-10: the generic settings writer's press is aimed by
        # the control's exact name, which the gate required to be drawn once;
        # a second match at press time can only be something drawn since.
        "set_admitted_setting",
        # LANE U, 2026-10-10: the attachment's Send, the reply form's own --
        # its gate required exactly one form and one Send, so a second match
        # at the press is something drawn since, and it throws.
        "send_attachment",
        # LANE BUILD-MSG2, 2026-11-26 (census M M26, M M27, M M29, M M31): the
        # active row's one options trigger, then the one item named exactly
        # the act's word inside that row's menu -- each counted once by its
        # gate, so a second match at press time is something drawn since.
        "set_conversation_muted",
        "unset_conversation_muted",
        "mark_conversation_unread",
        "set_conversation_archived",
        "set_conversation_deleted",
        # 2026-11-26 (lane build-msg2, census M C64): the group's share-box
        # trigger, then Post inside the one modal it opened -- each counted
        # once by its gate before it is pressed.
        "publish_group_post",
    }
)


async def _load_named_profile(
    navigator: Any, page: Any, spec: WriteSpec, target: str
) -> str:
    """Open the ONE profile a named act's caller named, and return the landing.

    NOT THE READ DOOR, and deliberately not :func:`_load`. Ruling
    THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET admits a third party's profile ONLY
    inside an outward act whose target the operator names in that call; the
    read door still refuses every such address. So this is one of the TWO
    functions in the package that ask the navigator for ``named_profile=True``
    -- the other is ``named_profile.load_the_confirmed_profile``, the read he
    confirms (2026-09-28) -- and it asks only for a spec in
    :data:`NAMED_PROFILE_ACTIONS`, with the address
    COMPOSED by the boundary from the segment of the caller's own target --
    never a landing, never a link read off a page.
    """
    from linkedin_server import readonly
    from linkedin_server.auth import assert_not_authwall

    if (
        spec.action not in NAMED_PROFILE_ACTIONS | NAMED_PROFILE_PREVIEW_ACTIONS
        or spec.target_kind not in _PROFILE_TARGET_KINDS
    ):
        raise WriteAttemptError(
            f"{spec.action!r} is not a named-person act, and a third party's "
            "profile is loaded for nothing else -- not a read, not a "
            "measurement."
        )
    url = readonly.assert_named_profile_url(
        readonly.named_profile_url(url_target_of(spec, target))
    )
    landed = str(await navigator.goto(page, url, named_profile=True) or url)
    assert_not_authwall(landed, surface="profile")
    return landed


async def _read_account_share_updates(navigator: Any, page: Any) -> dict[str, Any]:
    """Load his "Sharing profile edits" page and read the switch. Never raises.

    THE AMENDED CONDITION 1'S READING (``profile_editor.ACCOUNT_READINGS``),
    taken by :func:`perform` before an editor write opens the editor. One
    load, through :func:`_load` -- the read door, unrelaxed: the address is
    admitted for READING ONLY -- then counts; nothing is pressed. Returns:

        reading   'off' | 'on' | 'unknown', or None when no reading could be
                  taken at all -- never 'off' for either
        read      True once the page loaded
        served    True when the page kept its own address; a redirect makes
                  the reading 'unknown' (an admitted address is not a served
                  one: the other candidate needs its own admission first)
        named / input / aria   the reader's counts
        why       constants and counts only
        error     an exception's TYPE when the load or the read failed

    A NAVIGATION THAT FAILS IS NOT A REFUSAL HERE, and that is deliberate: a
    dialog that draws its own notify control can still establish condition 1,
    so the editor is still opened and the save gate decides -- on None, which
    it refuses wherever the dialog draws no control of its own.
    """
    from linkedin_server import profile_editor

    # THE LOCALS ARE NAMED FOR THIS FUNCTION, and that is not cosmetic: the
    # navigation guard tracks a tainted name ACROSS THE WHOLE MODULE, and
    # ``landed`` is one here -- binding this function's booleans from it
    # spread the taint through ``value`` and ``reading`` to every
    # ``goto(page, url)`` in the file. Measured, not supposed.
    try:
        setting_landed = await _load(
            navigator, page, profile_editor.ACCOUNT_SETTING_URL, surface="settings"
        )
    except Exception as exc:  # noqa: BLE001 - its TYPE is the whole report
        return {
            "reading": None,
            "read": False,
            "served": None,
            "named": None,
            "input": None,
            "aria": None,
            "why": (
                "his 'Sharing profile edits' page could not be loaded, so the "
                "account-level setting was not read."
            ),
            "error": type(exc).__name__,
        }
    setting_served = profile_editor.served_at_account_setting(setting_landed)
    setting_reading = await profile_editor.read_account_share_updates(page)
    setting_value = setting_reading.get("reading") if setting_served else "unknown"
    setting_why = str(setting_reading.get("why") or "")
    if not setting_served:
        setting_why = (
            "the settings page did not keep its own address -- LinkedIn "
            "redirected it -- so what it drew is not the page admitted, and the "
            "setting counts as unread. " + setting_why
        )
    return {
        "reading": setting_value,
        "read": True,
        "served": setting_served,
        "named": setting_reading.get("named"),
        "input": setting_reading.get("input"),
        "aria": setting_reading.get("aria"),
        "why": setting_why,
        "error": setting_reading.get("error"),
    }


async def _read_posting_facts(
    page: Any, target: str, *, navigator: Any = None
) -> dict[str, Any]:
    """The title and employer of one posting, off the posting itself.

    Held to the SAME believability standard as ``linkedin_job_detail``: a
    shell that never drew the job still carries a server-rendered document
    title, so a title with no body is not a posting. A gate built on one would
    name a job that was not on the page.
    """
    reading = await dom.read_job_posting(page)
    detail = reading["detail"]

    # THE SAME READER AS ``linkedin_job_detail``, and that is now enforced by
    # there being one of it. What differs here is the REQUIREMENT, declared as
    # data: this gate additionally needs the employer, because a confirm block
    # that cannot name the company is a block he cannot check the job against.
    #
    # That extra requirement is currently IMPLIED rather than independent --
    # see shape.JOB_DETAIL_REQUIRED_FOR_GATE -- and it used to be written here
    # as ``or not detail.get("company")``, a clause that could never decide
    # anything and was twice mistaken for evidence that the two read paths had
    # different strictness. Declaring it is honest; the dead clause was not.
    missing = shape.job_detail_missing(
        detail, require=shape.JOB_DETAIL_REQUIRED_FOR_GATE
    )
    if missing:
        raise WriteAttemptError(
            f"refusing to render a confirm gate for job {target}: the posting "
            "page loaded but no posting could be read from it. A gate naming a "
            "job it did not actually read is the failure this section exists "
            "to stop. "
            + shape.job_detail_failure_note(
                missing,
                main_present=reading["main_present"],
                main_chars=reading["main_chars"],
                # THE GATE INHERITS THE READINESS FIX FOR FREE, which is the
                # half of it that matters most: the apply and save confirm
                # gates read the SAME page through the SAME reader, so a gate
                # refusing here now says whether it looked too early or
                # whether the page really never drew. ``navigator`` is
                # optional only so a test may drive this without a browser;
                # in production it is BROWSER and it is always passed.
                description_wait=reading["description_wait"],
                settle=dict(getattr(navigator, "last_settle", None) or {}),
            )
        )
    return {"title": detail.get("title"), "company": detail.get("company")}


async def _read_follow_state(page: Any) -> tuple[str, str]:
    """The follow direction, off the control on the page already open."""
    control = await dom.read_follow_control(page)
    # BOTH CONVENTIONS, the bare labels measured 2026-08-23 and the relabelled
    # control measured 2026-09-19 -- see ``dom.POSTING_FOLLOW_IN_CARD``.
    verdict = shape.posting_follow_state(control)
    return str(verdict.get("state") or UNKNOWN), str(verdict.get("why") or "")


async def _read_followed_state(
    page: Any, target: str
) -> tuple[dict[str, Any], str, str]:
    """Does he follow company ``target``, and what is that company CALLED?

    Returns the facts as well as the state because on this surface they come
    from the same read: the row's own button says ``Click to stop following
    <Page>``, so the name a human can check arrives attached to the id the
    click is anchored to, and neither can be another row's.

    THE RECONCILIATION IS THE POINT, and it is inherited rather than
    reimplemented -- ``shape.parse_followed_pages`` already refuses to call a
    partial list complete, and this surface is never complete: measured across
    five captures, LinkedIn renders 20 rows under a heading stating 58, with
    no pagination control of any kind. So "his Page is not in the rows that
    drew" is ``unknown`` and not ``not_following``, which for an UNFOLLOW is
    the safe direction twice over -- it refuses rather than clicking, and it
    refuses rather than telling him he does not follow somebody he does.
    """
    rows = await dom.harvest_followed_pages(page)
    parsed, verdict = _followed_verdict(rows, await dom.read_main_text(page), target)
    matched = verdict.get("matched") or {}
    # THE PAGE'S NAME LEAVES ONLY AS A RECORD (the orchestrator's ruling of
    # 2026-10-10 14:56 IST): LinkedIn writes it into the row's own button, so
    # it is a string the page chose. It travels as a ``people_data``
    # organisation record -- sanitised, bounded, marked -- with the Page's
    # numeric address (never its slug, which can be a name), and the preview
    # and the receipt print that record where they printed the bare name.
    organisation = (
        people_data.Organisation.from_page(
            name=matched.get("name"),
            href="/company/" + str(matched["id"]) + "/" if matched.get("id") else None,
        )
        if matched
        else None
    )
    facts = {
        "company": organisation.envelope() if organisation is not None else None,
        "company_id": matched.get("id"),
        "rendered": parsed.get("rendered"),
        "total_followed": parsed.get("total_followed"),
    }
    return facts, str(verdict.get("state") or UNKNOWN), str(verdict.get("why") or "")


def _followed_verdict(
    rows: Any, main_text: Any, target: str
) -> tuple[dict[str, Any], dict[str, Any]]:
    """The Manage Pages parse and the three-valued verdict, from the two
    readings. Pure, and the one place both reads below make it."""
    parsed = shape.parse_followed_pages(rows, main_text)
    return parsed, shape.followed_page_state(target, parsed)


async def _read_followed_counts(
    page: Any, target: str
) -> tuple[dict[str, Any], str, str]:
    """The same read as :func:`_read_followed_state` WITHOUT the Page's name:
    the state, its sentence, the matched id and LinkedIn's counts.

    FOR THE VERIFICATION AFTER A CLICK (2026-10-10, lane G2), which decides
    from the state and the totals and prints neither name. Kept apart so the
    verification builds no organisation record: a function that reaches a
    record builder is a people reader to the guards, and ``_verify_after``
    answers for every write, not only this one.
    """
    rows = await dom.harvest_followed_pages(page)
    parsed, verdict = _followed_verdict(rows, await dom.read_main_text(page), target)
    matched = verdict.get("matched") or {}
    counts = {
        "company_id": matched.get("id"),
        "rendered": parsed.get("rendered"),
        "total_followed": parsed.get("total_followed"),
    }
    return counts, str(verdict.get("state") or UNKNOWN), str(verdict.get("why") or "")


#: A reader-reported exception TYPE is echoed only if it is spelled like one.
_EXCEPTION_TYPE_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")

#: THE WORDS LINKEDIN USES ON ITS OWN FOLLOW AND SAVE CONTROLS, and the only
#: words :func:`_label_shape` repeats verbatim. A CLOSED vocabulary on purpose:
#: a word is repeated because it is known to be LinkedIn's furniture, never
#: because it failed to look like a name -- ``shape.looks_name_shaped`` calls
#: ``Following`` name-shaped, and a heuristic that cannot tell a verb from a
#: surname is not what stands between a refusal and an exception.
_LABEL_WORDS: frozenset[str] = frozenset(
    {
        "click", "to", "stop", "follow", "following", "unfollow", "save",
        "saved", "unsave", "unsaved", "the", "job", "page", "subscribe",
        "subscribed", "unsubscribe",
    }
)


def _label_shape(label: Any) -> str:
    """An accessible name with every word outside :data:`_LABEL_WORDS` reduced
    to ``W<length>``.

    FOR A REFUSAL THAT MUST NAME WHAT IT SAW AND MAY NOT QUOTE IT. The two
    rules meet on the unfollow arm: a refusal that reports only what it did not
    match is half a measurement, and the refusal is raised, so a Page's or a
    person's name inside it would leave the process in an exception. The
    shape keeps the half a reader needs -- which of LinkedIn's words were
    there, and where -- and drops the half nobody may print.
    """
    words = str(label or "").split()
    return " ".join(
        word if word.casefold() in _LABEL_WORDS else f"W{len(word)}"
        for word in words
    )


def company_page_follow_verdict(
    reading: dict[str, Any], target: str
) -> tuple[dict[str, Any], str, str]:
    """``(facts, state, why)`` for ``follow_company_page``, from ONE reading.

    PURE, and shared by the preview and the click on purpose: ``from_state``
    is compared against a live reading at BOTH ends of a write, and two
    readers of one page are two places for those readings to disagree --
    ``tests/test_preview_state_and_click_state.py`` exists because they once
    did. Both ends call ``dom.read_company_page_follow`` and then THIS.

    EVERY ``why`` IS BUILT FROM COUNTS AND THE CALLER'S OWN TARGET, NEVER FROM
    THE PAGE. That is not tidiness: ``_direction`` and ``_take_observation``
    raise with ``state_why`` appended, and ``perform`` raises with the
    click-time ``why``, so anything a ``why`` quotes can leave the process
    inside an exception -- and ``ERROR-MESSAGE-RULED-AT-THE-RAISE`` forbids a
    value the page chose inside any exception. The Page's name travels only in
    ``facts``, which the confirm block prints and nothing raises.

    ONE STATE IS REACHABLE BESIDES ``unknown``: ``not_following``. The label a
    followed Page's control wears has never been captured, so this cannot say
    ``following``, and it does not pretend to. For a follow that is the safe
    direction twice over -- the gate acts only from the measured OFF shape,
    and anything else refuses rather than pressing a control whose other
    state is an unfollow.
    """
    controls = coerce.as_count(reading.get("follow_controls"))
    anywhere = coerce.as_count(reading.get("follow_controls_anywhere"))
    bound = coerce.as_count(reading.get("bound_controls"))
    # MISSING READS AS ZERO, WHICH REFUSES: a reading taken before the fixes
    # lane's N 47 repair carries neither field, and zero distinct headings or
    # zero top-card matches is UNKNOWN below -- the safe direction.
    bound_headings = coerce.as_count(reading.get("bound_headings"))
    bound_in_page = coerce.as_count(reading.get("bound_in_page"))
    topcard = coerce.as_count(reading.get("topcard_in_page"))
    links = coerce.as_count(reading.get("identity_links"))
    malformed = coerce.as_count(reading.get("identity_malformed"))
    ids = [
        value
        for value in (reading.get("identity_ids") or [])
        if isinstance(value, str) and value and set(value) <= set("0123456789")
    ]
    subject = reading.get("subject")
    subject = subject if isinstance(subject, str) and subject else None
    facts: dict[str, Any] = {
        "company": subject,
        "company_id": target,
        "follow_controls_in_main_column": controls,
        "follow_controls_on_the_page": anywhere,
        "controls_bound_to_the_pages_own_heading": bound,
        "distinct_headings_the_bound_controls_name": bound_headings,
        "controls_bound_in_the_pages_own_engine": bound_in_page,
        "bound_controls_alone_in_their_heading_card": topcard,
        "identity_links": links,
        "identity_ids_named": len(ids),
    }
    error = reading.get("error")
    if error:
        kind = str(error)
        kind = kind if _EXCEPTION_TYPE_NAME.match(kind) else "an exception"
        return (
            facts,
            UNKNOWN,
            f"the Page's controls could not be read on this load ({kind} was "
            "raised inside the reader, and its message is not repeated here). "
            "A gate whose read failed reports the failure rather than a state.",
        )
    if len(ids) != 1:
        return (
            facts,
            UNKNOWN,
            f"the Page's own people-search link(s) in its main column -- "
            f"{links} read, {malformed} unreadable -- name {len(ids)} distinct "
            "organisation id(s), where exactly one is what ties the page the "
            "browser landed on to the numeric id this action was asked about. "
            "LinkedIn redirects the numeric address to the Page's canonical "
            "one, so the url cannot answer that; without the link, nothing "
            "here can.",
        )
    if ids[0] != target:
        return (
            facts,
            UNKNOWN,
            f"the page the browser is on names a DIFFERENT organisation id in "
            f"its own people-search link than {target}, the id this action was "
            "asked about. The id it names is not repeated here. Whatever the "
            "redirect did, this is not the Page the grant would be for.",
        )
    if controls == 0:
        return (
            facts,
            UNKNOWN,
            f"no control whose name opens {dom.COMPANY_PAGE_FOLLOW_PREFIX!r} is "
            f"in the Page's main column ({anywhere} on the page in all). Either "
            "the Page had not drawn its controls, or its own control wears a "
            "label this server has not measured -- and the label a Page he "
            "ALREADY follows draws, read live once as a shape, does not open "
            "it, so that is where a followed Page lands. UNKNOWN, never "
            "'following' and never 'not following'.",
        )
    if controls > 1 and (bound_headings != 1 or subject is None):
        # SEVERAL ARE ADMITTED ONLY THROUGH THE BINDING (2026-10-10, the live
        # lane's sessions 8 and 9: another entity's control in the main
        # column). SINCE 2026-10-26 (the fixes lane's N 47 repair) several
        # BOUND controls are admitted too, when every one of them names the
        # SAME heading: an unfollowed Page draws its OWN control twice in the
        # main column (session 10), and two copies of one Page's control are
        # one control. Bound controls naming DIFFERENT headings are several
        # logical controls, and which to press would be position.
        return (
            facts,
            UNKNOWN,
            f"{controls} controls whose name opens "
            f"{dom.COMPANY_PAGE_FOLLOW_PREFIX!r} are in the Page's main column; "
            f"{bound} of them read it followed by a heading the Page prints "
            f"there, naming {bound_headings} distinct heading(s), where they "
            "must all name exactly one -- the Page's own, which an unfollowed "
            "Page draws more than once; LinkedIn draws OTHER entities' follow "
            "controls beside the Page's, so pressing one of several without "
            "that binding would be picking by position.",
        )
    if bound_headings != 1 or subject is None:
        return (
            facts,
            UNKNOWN,
            "the one follow control in the Page's main column does not read "
            f"{dom.COMPANY_PAGE_FOLLOW_PREFIX!r} followed by any heading the "
            "Page prints in that column, so it cannot be shown to be THIS "
            "Page's control rather than a recommended one. Neither the name it "
            "wears nor the headings are repeated here.",
        )
    if bound_in_page != bound:
        return (
            facts,
            UNKNOWN,
            f"{bound} control(s) in the Page's main column read "
            f"{dom.COMPANY_PAGE_FOLLOW_PREFIX!r} followed by the Page's own "
            "heading as this server compares them, whitespace folded, but the "
            f"page's own engine, comparing them exactly, singles out {bound_in_page}; "
            "the press is aimed by that engine, so it would not land on exactly "
            "the control(s) this server read.",
        )
    if topcard != 1:
        # THE PRESS AMONG COPIES OF ONE PAGE'S CONTROL (the fixes lane's N 47
        # repair): the copy alone among bound controls in its own heading
        # card -- the top card. None, or several, and which copy is pressed
        # would be position.
        return (
            facts,
            UNKNOWN,
            f"the {bound} control(s) bound to the Page's own heading are one "
            f"Page's control, but {topcard} of them sit alone among bound "
            "controls in their own heading card, where exactly one must; the "
            "Page's top card is what singles out the copy to press, and "
            "without it the choice would be by position.",
        )
    return (
        facts,
        "not_following",
        f"the {bound} control(s) in the Page's main column whose name opens "
        f"{dom.COMPANY_PAGE_FOLLOW_PREFIX!r} and reads, after it, a heading the "
        "Page prints all name ONE heading, the Page's own -- as this server "
        "compares them and as the page's own engine does -- so they are one "
        "Page's control, which an unfollowed Page draws more than once: the "
        f"control stating what a click will do, of {anywhere} such controls on "
        "the page. The press is the copy alone in its own heading card, the "
        "Page's top card. The Page's own people-search link names "
        f"{target}, the id this action was asked about, which is what ties the "
        "page LinkedIn redirected to back to the grant. Read off the very "
        "control the click would land on.",
    )


async def _read_company_page_follow(
    page: Any, spec: WriteSpec, *, target: str = ""
) -> tuple[dict[str, Any], str, str]:
    """The Page root's own follow control, read for ``follow_company_page``.

    A THIN READER OVER TWO PIECES THAT ARE TESTED APART: the locator reading
    in ``dom.read_company_page_follow``, driven over a fixture in a real
    browser, and the pure verdict above, driven over hand-built readings.
    """
    reading = await dom.read_company_page_follow(page)
    return company_page_follow_verdict(reading, target)


async def _read_apply_route(page: Any, target: str) -> tuple[str, str]:
    """Which way this posting is applied to, off the posting already open.

    Not a toggle state -- a ROUTE. The gate's ``from_state`` for apply is the
    route it is willing to act on, so the same machinery that refuses to save
    an already-saved posting refuses to apply through a path nobody has
    identified. See ``shape.apply_route`` for why the classification demands
    several fields agreeing rather than the one obvious one.
    """
    control = await dom.read_apply_control(page)
    verdict = shape.apply_route(
        control.get("label"),
        control.get("href"),
        count=coerce.as_count(control.get("count")),
        job_id=target,
        link_target=control.get("link_target"),
    )
    return str(verdict.get("route") or UNKNOWN), str(verdict.get("why") or "")


@dataclass(frozen=True)
class _TrackerStage:
    """One tab of the jobs tracker, described completely enough to read it.

    ADDED 2026-08-31 SO THAT A SECOND TAB COULD BE READ WITHOUT A SECOND COPY
    OF THE RECONCILIATION. That reconciliation is the subtle part -- absence
    from a partial list is not absence, and it refuses in BOTH directions --
    and two copies of it are two things that can drift. The alternative was
    duplicating ninety lines for the Applied tab, which is how the two would
    have ended up disagreeing about what an empty list means.
    """

    url: str
    #: The key ``shape.parse_tracker_tabs`` returns this tab's count under.
    tab_key: str
    #: What LinkedIn calls the tab, for the sentences a human reads.
    tab_label: str
    #: The state when the posting IS one of the rows.
    present: str
    #: The state when the list is READ WHOLE and the posting is not in it.
    absent: str


SAVED_STAGE = _TrackerStage(
    url=SAVED_LIST_URL,
    tab_key="saved",
    tab_label="Saved",
    present="saved",
    absent="not_saved",
)

#: THE ABSENT STATE HERE IS NOT ``apply_job``'s ``from_state``, and that is
#: deliberate rather than an oversight. ``from_state`` is ``"linkedin_apply"``,
#: which is a claim about the CONTROL on the posting -- which route the apply
#: takes -- and a tracker read establishes nothing about that. What a
#: corroborated absence from this tab establishes is narrower and is exactly
#: what the caller needs: no application exists. It gets its own name, and
#: ``WriteSpec.not_performed_state`` is what tells ``perform`` to read it as
#: "it did not happen" rather than as "nobody could tell".
APPLIED_STAGE = _TrackerStage(
    url=APPLIED_LIST_URL,
    tab_key="applied",
    tab_label="Applied",
    present="applied",
    absent="not_applied",
)


async def _read_saved_state(
    page: Any, target: str, *, navigator: Any = None
) -> tuple[str, str]:
    """Is THIS posting in his saved list? Three answers, and the third is real.

    This is the Manage-Pages discipline applied to a second surface, and it is
    the half of the save gate most likely to be loosened later. ABSENCE FROM A
    PARTIAL LIST IS NOT ABSENCE. The tracker loads one page and does not
    scroll, so "I did not see it" is only "it is not there" when LinkedIn's own
    per-tab count agrees the whole list was drawn.

    The reconciliation refuses in BOTH directions. Fewer rows than the stated
    count means the rest are below the fold; MORE rows than the stated count
    means something that is not a saved job is being read as one, and a list
    that disagrees with itself cannot settle a direction either way.

    THE GATE INHERITS THE TRACKER'S READINESS WAIT, and on this surface it
    matters more than on the read tool: ``unsave_job`` takes its DIRECTION from
    this function, so a list read before it drew does not merely produce an
    empty answer, it produces ``unknown`` and the gate refuses. Measured
    2026-08-30, that is exactly what the operator met.

    A THIN WRAPPER SINCE 2026-08-31, and the name is kept because it is what
    every caller and every test already says. The reconciliation moved to
    :func:`_read_tracker_membership` so the Applied tab could be read by the
    same rules rather than by a second copy of them.
    """
    return await _read_tracker_membership(
        page, target, SAVED_STAGE, navigator=navigator
    )


async def _read_applied_state(
    page: Any, target: str, *, navigator: Any = None
) -> tuple[str, str]:
    """Does an application for THIS posting exist? Same rules, other tab.

    IT IS THE SAME QUESTION AS THE SAVED READ AND IT CARRIES MORE WEIGHT.
    Absence from a partial Saved list means a save cannot be confirmed;
    absence from a partial APPLIED list, read as an answer, would mean telling
    him an irreversible act did not happen when the row may simply be below
    the fold. So the same refusal applies and it is the more important
    instance of it: this returns ``"not_applied"`` only when LinkedIn's own
    count for the tab corroborates that the whole list was drawn.
    """
    return await _read_tracker_membership(
        page, target, APPLIED_STAGE, navigator=navigator
    )


async def _read_tracker_membership(
    page: Any, target: str, stage: _TrackerStage, *, navigator: Any = None
) -> tuple[str, str]:
    """Is ``target`` one of the rows in this tracker tab? See the two wrappers
    above for what the question means on each of them."""
    list_wait = await dom.wait_for_tracker_list(page)
    main_text = await dom.read_main_text(page)
    stated = shape.parse_tracker_tabs(main_text).get(stage.tab_key)
    empty_state = shape.tracker_empty_state(main_text)

    records = await dom.harvest_linked_cards(
        page, href_pattern=dom.JOB_HREF, max_items=SAVED_LIST_MAX_ROWS
    )
    rows, dropped = dom.parse_all(records, shape.parse_job_card)
    ids = {str(row.get("job_id")) for row in rows if row.get("job_id")}

    if stated is None:
        return (
            UNKNOWN,
            f"LinkedIn's own {stage.tab_label} tab count could not be read, "
            "so the rows that did render have nothing to be reconciled "
            "against and a posting absent from them may simply be one that "
            "was not drawn.",
        )
    if len(rows) > stated:
        return (
            UNKNOWN,
            f"{len(rows)} rows were read while LinkedIn's own "
            f"{stage.tab_label} tab says {stated}. More rows than the page "
            "claims means something that is not a job row is being parsed as "
            "one, and a list that disagrees with itself cannot settle a "
            "direction.",
        )
    if target in ids:
        return (
            stage.present,
            f"this posting is one of the {len(rows)} rows LinkedIn rendered in "
            f"the {stage.tab_label} tab, whose own count for that tab is "
            f"{stated}.",
        )
    if not rows:
        if shape.empty_is_believable(
            linkedin_count=stated, empty_state=empty_state
        ):
            return (
                stage.absent,
                f"the {stage.tab_label} tab is EMPTY and corroborated empty: "
                f"LinkedIn's own count for it reads {stated} and the page drew "
                f"its empty state ({empty_state!r}). An empty list contains "
                "nothing, so this posting is not in it.",
            )
        return (
            UNKNOWN,
            "no rows could be read AND the page does not corroborate an "
            f"empty list: the {stage.tab_label} tab count reads {stated!r} "
            "and the empty "
            f"state ({empty_state!r}) is what would have to show. Nothing here "
            "distinguishes an empty list from a read that failed. "
            + shape.tracker_read_note(
                await dom.read_tracker_evidence(page),
                list_wait,
                dict(getattr(navigator, "last_settle", None) or {}),
                records=len(records),
                dropped=dropped,
                census=await dom.harvest_census(
                    page, href_pattern=dom.JOB_HREF, max_items=SAVED_LIST_MAX_ROWS
                ),
                row_shape=await dom.read_tracker_row_shape(page),
                traces=[
                    shape.parse_job_card_trace(rec) for rec in records[:3]
                ],
            ),
        )
    if len(rows) == stated:
        return (
            stage.absent,
            f"all {stated} rows LinkedIn counts in the {stage.tab_label} tab "
            "were read, and this posting is not among them.",
        )
    return (
        UNKNOWN,
        f"{len(rows)} of the {stated} rows LinkedIn counts in the "
        f"{stage.tab_label} tab were read -- this loads one page and does not "
        "scroll, so the rest are below the fold rather than missing. Absence "
        "from a list that is a fraction of itself is not absence.",
    )


async def _read_profile_state(
    page: Any, spec: WriteSpec
) -> tuple[dict[str, Any], str, str]:
    """His own name, and the Open To Work audience LinkedIn prints beside it.

    The ORIGIN is validated here, not only the destination. An audience string
    this server has never seen LinkedIn render comes back ``unknown`` rather
    than being echoed into a gate: a setting whose current audience cannot be
    named is one whose change cannot be described, and this is the single
    action in the design a current employer can see.
    """
    fields = await dom.read_profile_fields(page)
    sections = [s for s in (fields.get("sections") or []) if s]
    topcard = shape.pick_topcard(sections, fields.get("title"))
    lines = (topcard or {}).get("lines") or []

    identity = shape.parse_profile_topcard(lines)
    if not identity.get("name"):
        raise WriteAttemptError(
            "refusing to render a confirm gate for a profile setting without "
            "reading the profile: the topcard drew no name, so this gate "
            "cannot show him WHOSE setting it is about."
        )
    facts = {"name": identity.get("name"), "headline": identity.get("headline")}

    open_to_work = shape.parse_open_to_work(lines)
    if open_to_work.get("on") is not True:
        return (
            facts,
            UNKNOWN,
            "no 'Open to work' line rendered on the topcard. That is NOT the "
            "same as the setting being off -- the off state has never been "
            "observed on this account, so nothing here can tell 'switched off' "
            "from 'the card did not draw'. "
            + str(open_to_work.get("who_can_see_it") or ""),
        )
    audience = str(open_to_work.get("audience") or "").strip()
    if audience.casefold() not in spec.audiences:
        return (
            facts,
            UNKNOWN,
            f"LinkedIn reports the audience as {audience!r}, which is not one "
            "of the settings this server has seen it render "
            f"({sorted(spec.audiences)}). A gate that cannot say who can "
            "currently see a setting must not offer to change it.",
        )
    return (
        facts,
        audience,
        f"LinkedIn prints the audience verbatim beside the label: {audience!r}",
    )


# ---------------------------------------------------------------------------
# 5b. The live reads the SEVEN refusing actions perform for themselves
# ---------------------------------------------------------------------------
#
# EACH OF THESE EXISTS SO A REFUSAL CAN BE A MEASUREMENT RATHER THAN A MEMORY.
# The seven capabilities added on 2026-08-30 are sanctioned and not
# performable, and the lazy way to build that is a constant string saying so.
# The failure mode of the lazy way is already documented three times in this
# package: a stored "cannot" outlives the reason for it and is then read as
# current. So each of these loads the surface, counts what bears on the
# capability, and hands the gate a state it read seconds ago.
#
# EVERY URL BELOW WAS ALREADY ON THE READ ALLOWLIST. No pattern was added and
# no forbidden substring was shortened to make these possible; the four frozen
# denylists are byte-identical across the change that introduced them.
#
# NONE OF THEM READS A THIRD PARTY'S NAME. The invitation reader is the one
# that could -- LinkedIn writes a member's name into that control's accessible
# name -- and it returns a count and nothing else. See
# ``dom.read_invitation_rail`` (``dom.read_invitation_surface`` until
# 2026-09-27, when the aim became the person's profile link).


async def _read_feed_composer(
    page: Any, spec: WriteSpec, *, target: str = ""
) -> tuple[dict[str, Any], str, str]:
    """Is there a composer on this page, and is its editor rendered?"""
    reading = await dom.read_composer_surface(page)
    controls = coerce.as_count(reading.get("composer_controls"))
    editors = coerce.as_count(reading.get("editors"))
    facts = dict(reading)
    if controls < 1:
        return (
            facts,
            UNKNOWN,
            "no control named "
            f"{dom.COMPOSER_CONTROL_NAME!r} rendered on the feed. That is NOT "
            "evidence that publishing is unavailable -- this loads one page "
            "and does not scroll, and the feed hydrates after it lands -- so "
            "nothing here can tell 'LinkedIn moved it' from 'it had not drawn "
            "yet'.",
        )
    return (
        facts,
        "composer_present",
        f"{controls} composer control(s) named {dom.COMPOSER_CONTROL_NAME!r} "
        f"and {editors} contenteditable node(s) on the page. The second "
        "number is the one that decides this: a composer's EDITOR is a "
        "contenteditable node, and at zero the editor is behind a modal that "
        "has never been opened. "
        f"{reading.get('article_routes')} anchor(s) to "
        f"{dom.ARTICLE_COMPOSER_HREF} and "
        f"{reading.get('sharebox_routes')} to {dom.SHAREBOX_COMPOSER_HREF} "
        "were also counted -- publishing IS url-addressed, on two addresses "
        "the read boundary does not permit.",
    )


# ``_read_feed_item`` LIVED HERE AND WAS DELETED 2026-09-05, in the commit
# that moved ``comment_on_item`` onto the item permalink. It was the last
# caller of the ``feed_item`` entry below, and an orphan reader is the
# thing this package has a standing rule about: a reader kept for a state
# nobody consults is a reader that goes stale unread. ``read_settings_
# surface`` went the same way on 2026-09-02 for the same reason, and
# ``tests/test_writes_nine.py`` is what refuses an orphan rather than a
# reviewer noticing.
#
# WHAT WENT WITH IT, so the next reader does not hunt for it: a corrected
# sentence about the read boundary, written 2026-09-05, saying the bare
# permalink family is ADMITTED and that a count of anchors by fragment
# cannot say whether the hrefs it counted are bare. That correction is
# preserved in ``tests/test_writes_nine.py``'s boundary test, which asserts
# the pattern accepts a bare permalink and REFUSES one carrying a query
# string. It is 88 lines, recoverable from history at 5046a3b.


async def _read_item_permalink(
    page: Any, spec: WriteSpec, *, target: str = ""
) -> tuple[dict[str, Any], str, str]:
    """The ONE reaction control on one item's own permalink, and its state.

    THE PAGE THE CLICK LANDS ON. That is the whole of why this exists: the
    direction printed in the confirm block and the control the action presses
    are the same object, so ``same_page_as_action`` is True and the two cannot
    drift. It replaced a branch of ``_read_feed_item``, which read ``/feed/``
    and was deleted on 2026-09-05 once nothing claimed it -- see the note where
    that function was defined.

    IT MIRRORS ``_live_control``'s REACT ARM DELIBERATELY, condition for
    condition, and that pairing is asserted in
    ``tests/test_react_direction_is_read_where_it_acts.py`` rather than left
    as a resemblance. ``from_state`` is compared against a live reading TWICE
    -- here at preview and there at click -- and until 2026-09-05 those two
    readings came off DIFFERENT PAGES, so agreement between them was a
    property of nothing. A preview that mints on a state the click will refuse
    is a gate that spends the operator's confirmation to learn what it could
    have read first.

    EXACTLY ONE CONTROL, and the count is the aim. The permalink was measured
    2026-08-31 drawing ONE, where the same census read 3 on the feed and 8 on
    his profile; more than one means this is not that render and pressing
    either would be picking by position, which is the objection that kept this
    action refusing until the permalink was admitted. Zero is a page that had
    not arrived -- UNKNOWN, never 'no reaction'.
    """
    reading = await dom.read_reaction_surface(page)
    facts = dict(reading)
    # BOTH LABEL FAMILIES, since 2026-09-24 (see dom.REACTION_UNREACT_PREFIX):
    # his own liked post's permalink draws its toggle as "Unreact Like", which
    # the state family's prefix does not match, so a reacted item used to
    # read as ZERO controls -- UNKNOWN, never "reacted". The state and the
    # count come from one pure reader, the same one _live_control uses.
    state, drawn = dom.reaction_toggle_state(reading)

    if state == "unknown":
        return (
            facts,
            UNKNOWN,
            f"{drawn} reaction control(s) rendered on this permalink and "
            "exactly one is the only shape this gate can act on. Zero means "
            "the page had not drawn the item -- an absent control is UNKNOWN "
            "and never 'no reaction' -- and more than one means this is not "
            "the single-item render it was measured to be, so pressing either "
            f"would be picking by position. The labels found were "
            f"{reading.get('labels')}.",
        )
    if state == "unmeasured_off":
        return (
            facts,
            UNKNOWN,
            "the one reaction control on this permalink wears an OFF label "
            "this server has never MEASURED (the 'React' family that "
            "'Unreact' implies), and a click is never aimed at an inferred "
            f"label. The labels found were {reading.get('labels')}.",
        )
    if state == "reacted" and spec.action == "withdraw_reaction":
        # THE INVERSE AIMS ONLY AT A MEASURED ON NAME (lane NP, 2026-10-10),
        # and says so at the preview as well as at the click, so no token is
        # minted for a toggle the press would refuse.
        measured = dom.measured_on_label(reading, await dom.read_measured_on_labels(page))
        if measured is None:
            return (
                facts,
                UNKNOWN,
                "the one reaction control on this permalink is ON, and it "
                "wears an ON name this server has not MEASURED -- only "
                f"{list(dom.REACTION_MEASURED_ON_LABELS)} are -- so a "
                "withdrawal is never aimed at it. The labels found were "
                f"{reading.get('labels')}.",
            )
        facts["measured_on_label"] = measured
        return (
            facts,
            "reacted",
            f"the one reaction control on this permalink wears {measured!r}, "
            "one of the two MEASURED ON names, so this item carries a reaction "
            "a withdrawal may aim at -- read off the very control the press "
            "would land on.",
        )
    if state == "reacted":
        return (
            facts,
            "reacted",
            "the one reaction control on this permalink wears an ON label, "
            f"so this item ALREADY CARRIES A REACTION. The labels found were "
            f"{reading.get('labels')}. LinkedIn writes the toggle state into "
            "the accessible name, in either of two measured families, so this "
            "is the control stating its own state rather than an inference "
            "from anything around it.",
        )
    return (
        facts,
        "no_reaction",
        "the one reaction control on this permalink reads "
        f"{dom.REACTION_OFF_LABEL!r}, read off the very control the click "
        "would land on, on the page the click would land on. LinkedIn writes "
        "the toggle state into this name, so this is the control stating its "
        "own state -- the strongest direction source in this design, and now "
        "taken from the target rather than from the feed's neighbours.",
    )


async def _read_item_comment_box(
    page: Any, spec: WriteSpec, *, target: str = ""
) -> tuple[dict[str, Any], str, str]:
    """The comment editor on one item's own permalink. THE FILL TARGET.

    THE SECOND INSTANCE OF THE SAME DEFECT, fixed 2026-09-05 the day after the
    reaction's. ``comment_on_item`` read ``/feed/`` at preview and fills on
    ``/feed/update/<urn>/``, so the block the operator confirmed described
    somebody else's posts. MEASURED over frozen worlds: an item drawing a
    comment box and an item drawing NOTHING produced byte-identical output,
    with a confirm token issued in both. A gate whose output does not move
    when the target moves is not misreading the target; it is not reading it.

    AND IT MEASURES WHAT THE CLICK MEASURES, which is the half the surface fix
    alone would not have bought. The old preview counted controls NAMED
    ``Comment``; ``_live_control``'s comment arm counts EDITORS named
    :data:`dom.COMMENT_EDITOR_LABEL` and requires exactly one. Two different
    properties compared against ONE ``from_state`` string -- the same
    unruled-coincidence shape ``tests/test_preview_state_and_click_state.py``
    exists for, one level down: that file asks whether the two ends compare
    the same FIELD, this asks whether they measure the same THING. So this
    mirrors that arm condition for condition, and
    ``tests/test_comment_gate_reads_the_item_it_acts_on.py`` drives both over
    one frozen world and asserts one string comes back.

    ZERO EDITORS IS UNKNOWN AND NEVER AN EMPTY BOX. The permalink was measured
    2026-08-31 drawing exactly one editor, where every previous census of every
    readable surface reported zero; an absent editor is a page that had not
    arrived. Nothing on this surface changes state with content, so this
    reader cannot tell a full box from an empty one either -- which is not a
    gap here, it is the measured fact that forces the delta gate after the
    fill, and it is said rather than glossed.

    THE NAME CENSUS IS NOT RETURNED. ``read_comment_surface`` reads a whole-page
    census -- 91 controls on the measured permalink, including shapes carrying
    other members' names -- because the delta gate needs a baseline. That
    baseline is taken at CLICK time by ``_live_control``; nothing here depends
    on it, so this projects counts only. A confirm block is not the place to
    print a page's name inventory.
    """
    reading = await dom.read_comment_surface(page)
    editors = coerce.as_count(reading.get("editors"))
    names = dict(reading.get("names") or {})
    affordances = coerce.as_count(names.get(dom.COMMENT_CONTROL_NAME, 0))
    facts: dict[str, Any] = {
        "editors": editors,
        "comment_affordances": affordances,
        "controls_read": coerce.as_count(reading.get("controls_read")),
        "unnamed_controls": coerce.as_count(reading.get("unnamed")),
        "menus": coerce.as_count(reading.get("menus")),
    }

    if reading.get("error"):
        return (
            facts,
            UNKNOWN,
            "the comment surface could not be read on this permalink: "
            f"{reading['error']}. A gate whose read failed reports the "
            "failure rather than a state.",
        )
    if editors != 1:
        return (
            facts,
            UNKNOWN,
            f"{editors} comment editor(s) rendered on this permalink, where "
            "exactly one is the shape measured on 2026-09-01. Zero is a page "
            "that had not arrived -- an absent editor is UNKNOWN and never an "
            "empty comment box -- and more than one means this is not the "
            "single-item render it was measured to be, so typing into either "
            "would be picking by position. "
            f"{affordances} control(s) named {dom.COMMENT_CONTROL_NAME!r} "
            "were counted beside it; that count is NOT this verdict, and "
            "reading it as one is the defect this reader replaced.",
        )
    return (
        facts,
        "comment_control_present",
        "this permalink drew exactly one editor named "
        f"{dom.COMMENT_EDITOR_LABEL!r} -- the very control the text would be "
        "typed into, on the page it would be typed on -- beside "
        f"{affordances} control(s) named {dom.COMMENT_CONTROL_NAME!r}. "
        "NOTHING HERE SAYS THE BOX IS EMPTY: on this surface nothing changes "
        "state with content, which is the same measured fact that forces the "
        "delta gate to run after the fill rather than a name-and-enabled "
        "check before it.",
    )


async def _read_profile_editors(
    page: Any, spec: WriteSpec, *, target: str = ""
) -> tuple[dict[str, Any], str, str]:
    """Which profile editors this page addresses by url."""
    reading = await dom.read_profile_editor_surface(page)
    editors = reading.get("editors") or {}
    found = sorted(key for key, count in editors.items()
                   if coerce.as_count(count) > 0)
    facts = dict(reading)
    if not found:
        return (
            facts,
            UNKNOWN,
            "none of the three measured editor addresses "
            f"({list(dom.PROFILE_EDITOR_HREFS)}) is anchored on the page. "
            "Either it had not hydrated or LinkedIn has moved the editors "
            "again -- and the second is what happened between this repo's "
            "profile fixtures and the live page, which is the reason this "
            "reads instead of remembering.",
        )
    return (
        facts,
        "editor_addressed",
        f"{len(found)} of the three measured editor addresses are anchored on "
        f"the page ({found}), and it carries {reading.get('forms')} form(s). "
        "Both numbers contradict the fixtures, which carry no editor anchor "
        "and no form at all: a profile editor IS url-addressed. What stops "
        "this action is the boundary, not the address -- '/edit/' is on the "
        "read boundary's forbidden list -- and the fact that no field inside "
        "any editor has ever been observed.",
    )


async def _read_dark_mode(
    page: Any, spec: WriteSpec, *, target: str = ""
) -> tuple[dict[str, Any], str, str]:
    """WHICH dark-mode setting is selected, off the page that carries it.

    THE ONE READER HERE THAT REPORTS A VALUE RATHER THAN A COUNT, and the
    difference is the whole point of it. Its six siblings answer "is the
    control there", because for their capabilities that was the open question.
    For this one the control was never in doubt -- three radios, measured four
    times across two days -- and what was missing was WHICH of them is on.

    NO NEW SCRIPT AND NO NEW ``evaluate`` WAIVER. This calls
    ``dom.read_surface_census``, which already reads ``checked`` and
    ``checked_source`` off every control and shapes every name before
    returning it. A purpose-built reader here would have been a second
    implementation of a chain that already exists, declared and scanned, to
    answer a question the existing one answers.

    THE SHAPES ARE SAFE TO COMPARE AGAINST LITERALS, which is not true of
    every surface: these three names pass the census's own character and
    length gate, so they arrive readable rather than as ``<opaque>``. That is
    a property of THIS page and is why :data:`DARK_MODE_STATES` may be a tuple
    of literals at all.

    EXACTLY ONE CHECKED IS THE ONLY READABLE STATE, and the two refusals
    either side of it refuse different things:

    * ZERO checked -- the group rendered and nothing is selected. That is a
      page this server has never seen and cannot describe, not a default.
    * TWO OR MORE -- impossible for a radio group, reachable the moment
      LinkedIn rebuilds these as checkboxes, and it must not be resolved by
      picking the first. Picking one would be picking by position.

    The state is also checked against :data:`DARK_MODE_STATES` HERE, one layer
    above ``_direction``'s own check of it. That duplication is deliberate and
    follows ``_read_profile_state``, which casefold-checks the audience itself
    and returns ``unknown`` on a miss: the reader refusing a name it has never
    seen rendered is what keeps the gate's backstop a backstop instead of the
    only thing standing there.
    """
    census = await dom.read_surface_census(page)
    rows = [row for row in census["controls"] if row.get("checked") is not None]
    on = [str(row.get("shape") or "") for row in rows if row.get("checked") is True]
    off = [str(row.get("shape") or "") for row in rows if row.get("checked") is False]
    facts: dict[str, Any] = {
        "checkable_controls": len(rows),
        # THE ROWS THEMSELVES, reduced to four fields, added 2026-08-31 when
        # this action became performable. Two things need them and neither is
        # decoration:
        #
        # * ``_live_control`` builds the click selector from the ROLE the
        #   destination control actually carries, which is decided by
        #   ``input_type``. Reading it here rather than taking a second census
        #   in that function means the selector is built from the same reading
        #   the direction was.
        # * ``_render`` puts the whole facts dict in the confirm block under
        #   ``what_the_page_showed`` for a composite target, so the operator
        #   sees the three radios and which one is on before he confirms --
        #   which is the thing he is actually being asked about.
        #
        # SHAPES, NOT NAMES: every ``shape`` here came through
        # ``census_shape`` like any other census row. This page's three names
        # pass its gate, which is a property of this page and is the same
        # property that lets DARK_MODE_STATES be literals at all.
        # ``role`` IS IN THIS LIST BECAUSE IT WAS LEFT OUT OF IT FIRST, and
        # the omission is the third instance of one defect in this package:
        # an enumerated projection that drops a field the next reader needs.
        # ``container`` was lost that way on the day it was added, the census
        # row was mislabelled by index, and this dropped ``role`` --
        # ``dom.aria_role_of`` consults it FIRST, so every control here was
        # answered as though it carried no role attribute at all. It produced
        # the right refusal for a ``button[role=switch]`` by accident and
        # would have refused a legitimate ``div[role=radio]`` for the wrong
        # reason. Caught by a mutation, not by reading.
        "rows": [
            {
                "shape": str(row.get("shape") or ""),
                "tag": row.get("tag"),
                "role": row.get("role"),
                "input_type": row.get("input_type"),
                "checked": row.get("checked"),
            }
            for row in rows
        ],
        "checked": sorted(on),
        "unchecked": sorted(off),
        "checked_sources": sorted(
            {str(row.get("checked_source") or "none") for row in rows}
        ),
        "controls_read": coerce.as_count(census.get("controls_read")),
        "forms": coerce.as_count((census.get("counts") or {}).get("forms")),
    }

    if not rows:
        return (
            facts,
            UNKNOWN,
            "no checkable control rendered on the settings page at all, so "
            "there is no state to read. Absence on a first render is unknown "
            "rather than off -- and note that a control built as a div with "
            "role=radio produces NO CENSUS ROW at all rather than a row with "
            "no state, which is a limit of the control selector and is pinned "
            "in tests/test_surface_census.py.",
        )
    if len(on) != 1:
        return (
            facts,
            UNKNOWN,
            f"{len(rows)} checkable control(s) rendered and {len(on)} of them "
            "report checked. Exactly one is the only state this reader can "
            "describe: at zero the group drew with nothing selected, which is "
            "a page nobody has seen, and at two or more the group is not "
            "behaving as radios and choosing between them would be choosing "
            f"by position. The unchecked ones read {sorted(off)}.",
        )

    state = on[0]
    if state not in DARK_MODE_STATES:
        return (
            facts,
            UNKNOWN,
            f"the selected control reads {state!r}, which is not one of the "
            f"three this server has seen LinkedIn render ({list(DARK_MODE_STATES)}). "
            "A relabelled, translated or reshaped setting is refused rather "
            "than passed on, because a gate that cannot name the state it is "
            "in must not offer to change it.",
        )
    return (
        facts,
        state,
        f"the setting reads {state!r}, read off the radio group on "
        f"{DARK_MODE_URL} -- the very control a change would move. "
        f"{len(rows)} checkable control(s) were found and exactly one is "
        f"selected; the other {len(off)} read {sorted(off)}. The page carries "
        f"{facts['forms']} form(s) and {facts['controls_read']} control(s) in "
        "total, which is the shape it has rendered on all four readings taken "
        "across two days -- so this is not a half-rendered page reporting a "
        "state it had not drawn yet.",
    )


#: THE ANSWERS THE LINK AIM CAN PRODUCE, and only the last is aimable. Written
#: as constants because two of them are REFUSALS and a refusal compared against
#: a typo'd string literal is a refusal that stops refusing.
#:
#: THEY WERE FOUR UNTIL 2026-09-27, answers to a NEEDLE -- his word for the
#: person, compared against the controls' labels -- and ``aim_invitation``
#: returned a POSITION in the suffix-matched list. The needle, the position and
#: that function are gone (lane L5, the orchestrator's order of 23:36): the aim
#: is the card's own profile link, and the press is the selector the gate
#: counted, so there is no position to carry between them.
INVITE_NO_MATCH = "no_match"
INVITE_AMBIGUOUS = "ambiguous"
INVITE_AIMED = "aimed"


def aim_invitation_by_link(reading: dict[str, Any], segment: str) -> tuple[str, str]:
    """Which ONE rail card is the profile he linked, or why none. ``(aim, why)``.

    EXACTLY ONE MATCH IS THE ONLY AIMABLE STATE. ``reading`` is
    :func:`dom.read_invitation_rail`'s: ``controls`` counts the invitation
    controls drawn, ``matches`` how many sit in a card that links to
    ``segment`` and to nobody else, holding one control.

    * **none** -- no card on this rail is that profile's. The rail is a
      suggestion rail and draws whom LinkedIn chooses; and its cards carry
      VANITY links (measured: 32 of 32 on his own profile's captures), so a
      member id never matches one.
    * **two or more** -- two cards link to the same profile. Nothing tells
      them apart, so this refuses rather than choosing.
    * **one** -- aimable; the press is the selector that counted it.

    THE WHY STRINGS CARRY COUNTS AND NEVER THE LINK: a refusal is printed where
    his argument is not, and a link names a person.
    """
    controls = coerce.as_count(reading.get("controls"))
    matches = coerce.as_int(reading.get("matches"))
    if matches is None or matches < 1:
        member_id = bool(named_profile.MEMBER_ID.fullmatch(str(segment or "")))
        return (
            INVITE_NO_MATCH,
            f"none of the {controls} invitation control(s) on your profile's "
            "suggestion rail sits in a card linking to the profile you gave. "
            + (
                "You gave a MEMBER ID, and the rail's cards carry each person's "
                "VANITY link -- measured on 32 of 32 rail controls across the "
                "captures of your own profile, none carrying an id -- so an id "
                "matches no card here. "
                if member_id
                else "The rail draws whom LinkedIn chooses, and that person is "
                "not on it right now. "
            )
            + "linkedin_connect_from_profile reaches the person on their own "
            "profile, by link or member id.",
        )
    if matches > 1:
        return (
            INVITE_AMBIGUOUS,
            f"AMBIGUOUS: {matches} of the {controls} invitation control(s) sit "
            "in cards linking to the profile you gave, and nothing tells them "
            "apart. That is a refusal rather than a choice: choosing either "
            "would be choosing by position.",
        )
    return (
        INVITE_AIMED,
        f"exactly 1 of the {controls} invitation control(s) on your profile's "
        "suggestion rail sits in the card of the profile you gave: that card "
        "links to that profile and to nobody else, and holds that one control. "
        "The comparison ran in the page and came back as a count.",
    )


async def _read_profile_invitations(
    page: Any, spec: WriteSpec, *, target: str = ""
) -> tuple[dict[str, Any], str, str]:
    """Which ONE invitation control is the card of the profile he linked.

    A COUNT ONLY UNTIL 2026-08-31, then a NEEDLE -- his word for the person,
    compared against the controls' labels -- and since 2026-09-27 (lane L5,
    the orchestrator's order of 23:36) the person's PROFILE LINK, compared
    against each rail card's own link. What comes back is counts, whichever
    it is.

    THE LABEL IS NOT READ HERE, and that is structural rather than tidy. This
    reader's answer becomes ``Observation.facts``, and an Observation is
    RETAINED on the grant -- so anything it returns is held for the life of
    that grant. The one label the preview prints is read by
    :func:`_name_the_invitation_recipient` instead, off the page this call
    already opened, into the confirm block and nothing else.
    """
    segment = named_profile.profile_segment(target) if target else ""
    reading = await dom.read_invitation_rail(page, segment or None)
    controls = coerce.as_count(reading.get("controls"))
    facts = {key: reading.get(key) for key in ("controls", "matches", "error")}
    if controls < 1:
        return (
            facts,
            UNKNOWN,
            "no control whose accessible name ends "
            f"{dom.INVITE_CONTROL_SUFFIX!r} rendered on this page. The rail "
            "that carries them is a suggestion rail and need not be drawn, so "
            "this is unknown rather than zero.",
        )
    aim, aim_why = aim_invitation_by_link(reading, segment)
    facts["aim"] = aim
    if aim != INVITE_AIMED:
        return (facts, UNKNOWN, aim_why)
    return (
        facts,
        "invite_control_present",
        aim_why + " That page is one this server already loads and it carries "
        "no pending-invitation counter, so this route costs no badge -- which "
        "is the finding /mynetwork/ was refused for.",
    )


# ``_read_messaging_badge`` STOOD HERE until 2026-09-27: ``send_message``'s
# preview reader, which read the messaging nav badge off a page already open
# rather than open messaging. It left with that action; the badge itself is
# still read by ``dom.read_messaging_badge``.


async def _read_thread_reply_box(
    page: Any, spec: WriteSpec, *, target: str
) -> tuple[dict[str, Any], str, str]:
    """The named conversation's reply box, read live. ``(facts, state, why)``.

    Called only AFTER ``observe`` has held the landing to the named thread id.

    THE FACTS ARE COUNTS. ``events_with_text`` is how many messages ALREADY
    carry exactly the words about to be sent, compared inside the page; it is
    the BEFORE half of the delta ``_verify_after`` reads, so an identical
    earlier message can never stand in for this reply.

    LANE U, ``send_attachment``: no words are compared -- the content half is
    a FILE. The before-count is of messages drawing the file's NAME, and the
    facts carry the reading of the input the file would go to, as counts and
    closed tokens. An empty box whose input cannot be aimed reads UNKNOWN, so
    no token is minted for a file with nowhere to go.
    """
    if spec.action in ATTACHMENT_SEND_ACTIONS:
        reading = await threads.read_thread(page)
        upload = _file_component_of(spec, target)
        family = attachments.read_once(upload).family
        inputs = await attachments.read_reply_inputs(page, family)
        sent = await attachments.read_sent_attachment(page, upload.name)
        facts = {
            "landed_on_the_named_thread": True,
            **threads.thread_facts(reading),
            "events_with_the_name": sent.get("events_with_the_name"),
            "the_input_this_file_goes_to": {
                key: inputs.get(key)
                for key in (
                    "input_label", "declaration_wanted", "labelled_wrappers",
                    "inputs", "declaration", "error",
                )
            },
        }
        state, why = threads.reply_state(reading)
        if state == "reply_box_empty":
            aimed, aim_why = attachments.aim_verdict(inputs)
            if not aimed:
                return facts, UNKNOWN, aim_why
            why = f"{why} And {aim_why}"
        return facts, state, why
    reading = await threads.read_thread(page, text=_text_component_of(spec, target))
    facts = {"landed_on_the_named_thread": True, **threads.thread_facts(reading)}
    state, why = threads.reply_state(reading)
    return facts, state, why


async def _read_tracker_stage_row(
    page: Any, spec: WriteSpec, *, target: str
) -> tuple[dict[str, Any], str, str]:
    """``set_tracker_stage``'s preview read: is THIS job's row on the Saved tab?

    LANE BUILDS-26, 2026-11-24 (census ``J 54``). NO NEW READER: the answer is
    the one ``save_job``'s gate already takes -- :func:`_read_saved_state`,
    which reconciles the rows it drew against LinkedIn's own per-tab count and
    answers ``unknown`` rather than ``not_saved`` off a partial list. Called
    without the navigator: the navigator only supplies a settle diagnostic,
    and this read must cost exactly the one load ``observe`` made.

    THE STAGE CONTROL IS NOT READ, and ``stage_control_read`` says so in the
    facts rather than leaving it to be inferred: it sits behind the row's
    closed ``Overflow menu``, whose items are not in the document, and no
    capture of the opened menu exists. That is the refusal's ground.
    """
    state, why = await _read_saved_state(page, target)
    facts = {
        "job_id": target,
        "on_the_saved_tab": state == "saved",
        "stage_control_read": False,
    }
    return facts, state, why


async def _read_recent_searches_clear(
    page: Any, spec: WriteSpec, *, target: str
) -> tuple[dict[str, Any], str, str]:
    """``set_recent_job_searches_cleared``' preview read: the jobs home's Clear.

    LANE BUILD-JOBS2, 2026-11-26 (census ``J 19``). Counts only, off the one
    load ``observe`` made: the card headed 'Recent job searches', its one
    Clear button, and how many searches it lists
    (``recent_searches_clear.read_clear_control``). ``confirm_dialog_read`` is
    ``False`` in the facts rather than left to be inferred: what the press
    opens has never been captured, and that is the refusal's ground.
    """
    reading = await recent_searches_clear.read_clear_control(page)
    state, why = recent_searches_clear.state_of(reading)
    return dict(reading), state, why


async def _read_resume_delete(
    page: Any, spec: WriteSpec, *, target: str
) -> tuple[dict[str, Any], str, str]:
    """``set_resume_deleted``' preview read: the named resume's card.

    LANE BUILD28, 2026-11-28 (census ``P M3``). Counts only, off the one load
    ``observe`` made (``resume_files.read_delete_control``): the heading, the
    cards, the ONE card whose name reads the target and its one options
    trigger, closed. The menu is NOT opened, and ``delete_dialog_read`` is
    ``False`` in the facts: what the Delete item opens has never been
    captured, and that is the refusal's ground.
    """
    reading = await resume_files.read_delete_control(page, target)
    state, why = resume_files.delete_state_of(reading)
    return dict(reading), state, why


async def _read_resume_upload(
    page: Any, spec: WriteSpec, *, target: str
) -> tuple[dict[str, Any], str, str]:
    """``set_resume_uploaded``' preview read: the page's upload control and rule.

    LANE BUILD28, 2026-11-28 (census ``P M1``). Counts and the page's own rule
    (``resume_files.read_upload_control``), and the file the target names,
    checked against that rule -- its type and size, never its name or bytes.
    The page VETOES the file; it never chooses one. Nothing is handed to the
    input: what the page does with a file has never been captured, and that
    is the refusal's ground.
    """
    reading = await resume_files.read_upload_control(page)
    upload = uploads.resolve_upload_file(target)
    state, why = resume_files.upload_state_of(
        reading, suffix=upload.suffix, size_bytes=upload.size_bytes
    )
    facts = dict(reading)
    facts["file_suffix"] = upload.suffix.lower()
    facts["file_size"] = upload.size_note
    facts["file_handed_over"] = False
    return facts, state, why


#: WHICH SURFACE EACH REFUSING ACTION READS, and it is chosen by the SPEC's own
#: ``state_from`` rather than by anything a caller passes -- the same rule the
#: four original actions follow. Each entry is (url, surface name for the
#: auth-wall message, reader).
_SURFACE_READS: dict[str, tuple[str, str, Any]] = {
    "feed_composer": (FEED_URL, "feed", _read_feed_composer),
    # ``"feed_item"`` WAS HERE AND LEFT 2026-09-05 WITH ITS LAST CLAIMANT.
    # It pointed two actions at ``/feed/`` -- ``react_to_item`` until
    # 2026-09-05 and ``comment_on_item`` until the same day -- while both act
    # on ``/feed/update/<urn>/``, and both now read that page through
    # :data:`_PERMALINK_READS`. Its reader went with it: see the note where
    # ``_read_feed_item`` was defined. An entry kept for a state no spec
    # declares is an orphan, and ``tests/test_writes_nine.py`` refuses one.
    "profile_editors": (PROFILE_URL, "profile", _read_profile_editors),
    "profile_invitations": (PROFILE_URL, "profile", _read_profile_invitations),
    # THE ONE ENTRY HERE THAT READS A VALUE RATHER THAN COUNTING CONTROLS,
    # added 2026-08-31 when the census gained a ``checked`` reading and "which
    # of the three is selected" became answerable for the first time.
    #
    # IT REPLACES ``settings_index`` RATHER THAN JOINING IT, and the swap is
    # the point: that entry pointed at a page which hands out ADDRESSES and
    # switches nothing, so the only state it could ever report was how many
    # settings exist. ``_read_settings_index`` went with it -- this spec was
    # its only caller, and a reader kept for a state nobody consults is a
    # reader that goes stale unread.
    #
    # AND ``dom.read_settings_surface`` WENT WITH IT TOO, on 2026-09-02,
    # eighteen months of nothing later in reading time and two days later in
    # real time. This comment used to end: "remains available and is now
    # uncalled from this module" -- one sentence after stating the rule that
    # condemns it. THE FACT WAS OBSERVED AND THE RULE WAS STATED AND THE TWO
    # WERE NEVER CONNECTED, which is a different failure from every silent
    # one this package has caught: nothing was hidden, nothing failed to
    # fire, and the conclusion simply was not drawn.
    #
    # It was found by ``tests/test_reader_reachability.py``, whose call graph
    # cannot be talked out of a conclusion the way a reader of this paragraph
    # was. The reader is recoverable from history: 21 lines, deleted in the
    # commit that added this note, uncalled since 2026-08-31.
    "setting_dark_mode": (DARK_MODE_URL, "settings_dark_mode", _read_dark_mode),
    # LANE BUILDS-26, 2026-11-24: the Saved tab, for ``set_tracker_stage`` --
    # a refusing action, so its preview reads and prints and mints nothing.
    "tracker_saved_row": (SAVED_LIST_URL, "saved jobs", _read_tracker_stage_row),
    # LANE BUILD-JOBS2, 2026-11-26: the jobs home, for the refusing
    # ``set_recent_job_searches_cleared`` (census J 19) -- it reads, prints and
    # mints nothing.
    "jobs_home_recent_searches": (
        recent_searches_clear.HOME_URL, "jobs home", _read_recent_searches_clear,
    ),
    # LANE BUILD28, 2026-11-28: his application settings page, for the
    # refusing ``set_resume_deleted`` (census P M3) and ``set_resume_uploaded``
    # (census P M1) -- each reads, prints and mints nothing.
    "application_settings_resume_delete": (
        resume_files.PAGE_URL, "application settings", _read_resume_delete,
    ),
    "application_settings_upload": (
        resume_files.PAGE_URL, "application settings", _read_resume_upload,
    ),
}


#: THE SURFACES WHOSE URL IS THE SPEC'S OWN TEMPLATE, filled from the target.
#: A SEPARATE TABLE FROM :data:`_SURFACE_READS`, and it has to be: that one
#: holds a CONSTANT url per entry and these addresses carry the target's own
#: urn, so there is nothing constant to put in it. Only the reader is named
#: here; the url comes from ``spec.url_template`` through
#: :func:`url_target_of`, which is the same derivation the write door uses.
#:
#: BOTH MEMBERS ARRIVED BY BEING WRONG THE SAME WAY. Each declared
#: ``state_from="feed_item"`` -- correct while it REFUSED, when the read
#: existed only to put a fresh measurement inside a refusal and there was no
#: url to aim at -- and each was made performable without that being revisited
#: (``d74178f`` and ``1fb3c15``, both 2026-09-01, neither diff containing a
#: ``state_from`` line). The consequence was the same in both: a confirm block
#: that came back identical whatever the target's own page said.
#:
#: ``same_page_as_action`` IS TRUE FOR EVERY MEMBER, by construction rather
#: than by declaration -- the branch that reads this table records it, because
#: the url it loads IS the url the action acts on.
_PERMALINK_READS: dict[str, Any] = {
    "item_permalink": _read_item_permalink,
    "item_comment_box": _read_item_comment_box,
}


def _record(
    spec: WriteSpec,
    *,
    target: str,
    facts: dict[str, Any],
    facts_url: str,
    state: str,
    state_why: str,
    state_url: str,
    same_page_as_action: bool,
) -> Observation:
    """Mint the receipt. THE ONLY WRITER of :data:`_OBSERVED`."""
    observation = Observation(
        target=target,
        target_kind=spec.target_kind,
        facts=dict(facts),
        facts_url=facts_url,
        state=state,
        state_why=state_why,
        state_url=state_url,
        same_page_as_action=same_page_as_action,
        receipt=secrets.token_urlsafe(24),
        observed_at=time.monotonic(),
    )
    _OBSERVED[observation.receipt] = observation
    return observation


async def observe(
    navigator: Any, page: Any, spec: WriteSpec, target: Any
) -> Observation:
    """Read the target LIVE, and mint the receipt that lets a grant exist.

    One or two page loads, all of them READS through the read door, none of
    them clicking anything. WHICH surfaces are opened is decided by the SPEC's
    own ``state_from``, never by an argument -- so a caller chooses which
    sanctioned action to preview and nothing else about it.
    """
    if not writes_enabled():
        raise WriteAttemptError(
            f"writes are disabled: set {WRITES_FLAG}=1 to enable them. This "
            "server is read-only unless that flag is set deliberately."
        )
    target = _target_for(spec, target)

    if spec.state_from == ai_generation_write.POSTING_STATE_FROM:
        # AN AI GENERATION ON A POSTING (lane build31, 2026-11-29). ONE load,
        # of the posting the feature is drawn on, through the READ door. It is
        # NOT the act's page: the act loads the composed guide-overlay address,
        # which the read door refuses (R2), so this reading is a different
        # surface and says so. The posting is identified as every posting write
        # identifies it; then the feature's own control is counted -- for THIS
        # posting -- and the quota words in its section are read.
        url = JOB_POSTING_URL.format(target=target)
        landed = await _load(navigator, page, url, surface="job posting")
        facts = await _read_posting_facts(page, target, navigator=navigator)
        reading = await ai_generation_write.posting_control_reading(
            page, feature=ai_generation_write.ACTION_FEATURES[spec.action], job_id=target
        )
        state, why = ai_generation_write.posting_control_state(reading)
        facts.update(reading)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=False,
        )

    if spec.state_from == ai_generation_write.PROFILE_STATE_FROM:
        # HIS PROFILE'S AI GENERATION (lane build31, 2026-11-29, census P S2).
        # ONE load, of his own profile in the /in/me/ form, through the READ
        # door; the act's page is the enhance overlay, which it refuses (R2).
        landed = await _load(navigator, page, PROFILE_URL, surface="profile")
        reading = await ai_generation_write.profile_control_reading(page)
        state, why = ai_generation_write.profile_control_state(reading)
        return _record(
            spec,
            target=target,
            facts=dict(reading),
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=False,
        )

    if spec.state_from == "posting_page":
        # ONE load. The state and the action share a page, which is the only
        # shape where the thing being described and the thing being acted on
        # cannot drift apart.
        url = str(spec.url_template or "").format(target=target)
        landed = await _load(navigator, page, url, surface="job posting")
        facts = await _read_posting_facts(page, target, navigator=navigator)
        state, why = await _read_follow_state(page)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=True,
        )

    if spec.state_from == "posting_interest":
        # ONE load, of the posting the click lands on -- the ``posting_page``
        # shape, with the interest control read instead of the follow control.
        # The employer the posting names is what the card must open with; see
        # ``company_interest.read_state``.
        url = str(spec.url_template or "").format(target=target)
        landed = await _load(navigator, page, url, surface="job posting")
        facts = await _read_posting_facts(page, target, navigator=navigator)
        interest, state, why = await company_interest.read_state(
            page, company=facts.get("company")
        )
        facts["interest"] = interest
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=True,
        )

    if spec.state_from == "posting_alert_switch":
        # ONE load, of the posting the click lands on -- the ``posting_page``
        # shape, with the similar-jobs alert switch read instead of the follow
        # control (lane B4, J 161). The posting is identified first, as every
        # posting write does; the switch is then read in its own block, and a
        # TRIAL press on the toggle container -- Playwright's actionability
        # checks, nothing dispatched -- is recorded beside the state, because
        # the same LinkedIn toggle drew an unreachable input elsewhere (P B9).
        url = str(spec.url_template or "").format(target=target)
        landed = await _load(navigator, page, url, surface="job posting")
        facts = await _read_posting_facts(page, target, navigator=navigator)
        switch, state, why = await job_alert_switch.read_state(page)
        trial = await job_alert_switch.trial_press(page)
        facts["alert_switch"] = switch
        facts["alert_switch_press"] = trial
        if state in (job_alert_switch.ALERT_OFF, job_alert_switch.ALERT_ON) and not trial.get(
            "actionable"
        ):
            state, why = (
                UNKNOWN,
                "the switch reads "
                f"{state}, but its toggle did not pass a trial press "
                f"({trial.get('toggles')} toggle(s), {trial.get('error') or 'not actionable'}): "
                "a click could not reach it, so nothing would be pressed.",
            )
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=True,
        )

    if spec.state_from == "search_alert_switch":
        # ONE load, of the search the click lands on -- the ``posting_page``
        # shape again, with the search's job-alert switch read (lane
        # build-jmn26, J 31). The landing is compared with the search the
        # caller's own arguments named FIRST: LinkedIn may serve another search
        # (its AI search, a rewritten query), and a switch on any other search
        # would set somebody's idea of his alert, not his.
        #
        # THE LANDING VETOES BY RAISING, AND NOTHING DERIVED FROM IT IS BOUND
        # TO A NAME: a name bound from the landing is tainted module-wide for
        # ``tests/test_navigation_is_never_derived.py``, whose walk is per
        # module and in document order -- measured on this lane's first CI
        # run, where one such binding tainted ``url`` in ``_load``.
        url = str(spec.url_template or "").format(target=target)
        landed = await _load(navigator, page, url, surface="job search")
        if not search_alert_switch.landed_on_search(landed, target):
            raise WriteAttemptError(
                "the page that loaded is not the job search these keywords and "
                "this location name, so its switch is not his alert for it and "
                "nothing was minted. THE LANDING IS WITHHELD rather than named; "
                f"what is safe to say about it -- {landing.withheld(landed)}."
            )
        switch, state, why = await search_alert_switch.read_state(page)
        facts = {"alert_switch": switch}
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=True,
        )

    if spec.state_from == "recommendations_feedback":
        # ONE load, of the page the press lands on (lane build-jobs2, J 163):
        # his recommended jobs, a constant address. The landing vetoes by
        # raising, and nothing derived from it is bound to a name (the
        # navigation guard's rule, measured by lane build-jmn26).
        url = str(spec.url_template or "").format(target=url_target_of(spec, target))
        landed = await _load(navigator, page, url, surface="recommended jobs")
        if not job_feedback.landed_on_page(landed):
            raise WriteAttemptError(
                "the page that loaded is not your recommended jobs, so the "
                "question under its list is not read and nothing was minted. "
                "THE LANDING IS WITHHELD rather than named; what is safe to "
                f"say about it -- {landing.withheld(landed)}."
            )
        reading = await job_feedback.read_block(page)
        state, why = job_feedback.state_of(reading)
        facts = {"feedback_block": reading, "press": job_feedback.ANSWERS[target]}
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=True,
        )

    if spec.state_from == "groups_memberships":
        # ONE load, of the page the click lands on, and the url is the spec's
        # CONSTANT -- the group id never enters a navigation. The reading is
        # COUNTS ONLY, off selectors built from constants and the caller's own
        # digits (``group_leave.read_rows``); the group's name is not read. A
        # landing anywhere but the Groups root reads ``unknown`` and is not
        # recorded as a string: what was asked for is.
        url = str(spec.url_template or "")
        landed = await _load(navigator, page, url, surface="groups")
        reading = await group_leave.read_rows(page, target)
        facts, state, why = group_leave.membership_verdict(
            reading,
            target,
            landed_elsewhere=str(landed).rstrip("/") != url.rstrip("/"),
        )
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == "invitation_manager":
        # ONE load, of the tab the press lands on, and the url is the spec's
        # CONSTANT -- the member never enters a navigation (lane build-net2,
        # 2026-11-26: N 15, N 16, N 10). The reading is COUNTS ONLY, off
        # selectors built from constants and the segment of the link he gave
        # (``invitation_acts.read_rows``); no name is read. A landing off the
        # tab reads ``unknown`` and the landing is not recorded: what was
        # asked for is.
        url = str(spec.url_template or "")
        landed = await _load(navigator, page, url, surface="invitation manager")
        facts, state, why = await invitation_acts.read_state(
            page,
            spec.action,
            named_profile.profile_segment(target),
            # A COMPARISON, NOT ``not``: tests/test_navigation_is_never_derived.py
            # reads a call over ``landed`` as carrying the landing into every
            # name bound from it -- module-wide, so ``not landed_on_tab(...)``
            # here tainted 222 names in this file, ``url`` among them, and every
            # navigation through ``_load``. A comparison is a boolean to it; and
            # ``is not True`` refuses anything but an exact True.
            landed_elsewhere=invitation_acts.landed_on_tab(spec.action, landed) is not True,
        )
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == "feed_item_menu":
        # ONE load, of the permalink the urn he names composes (lane
        # build-net2, 2026-11-26, N 154): the item's own page, where the urn
        # IS the address. The reading is COUNTS ONLY, by LinkedIn's fixed
        # trigger prefix (``feed_curation.read_state``); the author is never
        # read. A landing off that permalink reads ``unknown``.
        url = str(spec.url_template or "").format(target=target)
        landed = await _load(navigator, page, url, surface="feed item")
        facts, state, why = await feed_curation.read_state(
            page, landed_elsewhere=str(landed).rstrip("/") != url.rstrip("/")
        )
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == "feed_item_save_menu":
        # ONE load, of the permalink the urn he names composes (lane msg7,
        # 2026-11-27, M C36): the item's own page, where the urn IS the
        # address -- mark_not_interested's page, read by
        # ``feed_save.read_state``. COUNTS ONLY; the author is never read. A
        # landing off that permalink reads ``unknown``.
        url = str(spec.url_template or "").format(target=target)
        landed = await _load(navigator, page, url, surface="feed item")
        facts, state, why = await feed_save.read_state(
            page, landed_elsewhere=str(landed).rstrip("/") != url.rstrip("/")
        )
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == settings_writer.STATE_FROM:
        # ONE load, of the admitted page the click lands on (lane S,
        # 2026-10-10). The address is the registry's CONSTANT for the page's
        # name; the control is read by its exact label, counts only
        # (``settings_writer.read_control``). A landing that did not keep the
        # admitted address reads ``unknown`` whatever it drew.
        admitted, control, _destination = settings_writer.resolve_target(target, TARGET_JOIN)
        # THE ADDRESS THROUGH THE SPEC'S OWN TEMPLATE, the derivation the write
        # door rebuilds with -- never an attribute read off a record, which the
        # navigation guard (rightly) cannot tell from one read off a page.
        url = str(spec.url_template or "").format(target=url_target_of(spec, target))
        landed = await _load(navigator, page, url, surface="settings")
        reading = await settings_writer.read_control(page, control)
        # A COMPARISON, NOT A CALL ON THE LANDING: see
        # ``settings_writer.landed_path`` for why the navigation guard needs
        # the landing compared rather than handed to a function.
        state, why = settings_writer.state_of(
            reading,
            control,
            served=settings_writer.landed_path(landed) == settings_writer.landed_path(url),
        )
        return _record(
            spec,
            target=target,
            facts=settings_writer.preview_facts(admitted, control, reading),
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == "apply_control":
        # ONE load, and the facts and the route come off the same page. The
        # route is read from the CONTROL rather than from the payload, which
        # is not a stylistic choice: an off-site posting was measured carrying
        # the on-site apply flow's own marker inside its pre-hydration payload,
        # for the same job id, so a payload search classifies nothing.
        url = str(spec.url_template or JOB_POSTING_URL).format(target=target)
        landed = await _load(navigator, page, url, surface="job posting")
        facts = await _read_posting_facts(page, target, navigator=navigator)
        state, why = await _read_apply_route(page, target)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=True,
        )

    if spec.state_from == "followed_pages":
        # ONE load, and the click lands on this very page. The facts come from
        # the row's own button, so the name printed in the gate and the row the
        # click is anchored to are the same DOM element by construction.
        landed = await _load(
            navigator, page, FOLLOWED_PAGES_URL, surface="followed companies"
        )
        facts, state, why = await _read_followed_state(page, target)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=True,
        )

    if spec.state_from == "company_page":
        # ONE load, OF THE PAGE THE CLICK LANDS ON, and the url is the spec's
        # own template filled from the target -- the numeric id -- through the
        # read door like every other preview load. LinkedIn redirects it to the
        # Page's canonical address; the reader establishes WHICH Page that is
        # from the Page's own people-search link, never from the landed url.
        #
        # THE URL RECORDED IS THE ONE ASKED FOR, AND THE LANDING IS A BOOLEAN.
        # Every other branch records where it landed, and on a posting or a
        # list that is an address this package composed. Here the landing is
        # the Page's canonical address -- a slug, which is a name, and for a
        # sole trader or an eponymous firm a person's -- so it is published the
        # way ``linkedin_company_page_counts`` publishes it: as ``redirected``,
        # never as a string. What was READ is still the page the browser is on;
        # the Page's own people-search link is what says which Page that is.
        url = str(spec.url_template or "").format(
            target=url_target_of(spec, target)
        )
        landed = await _load(navigator, page, url, surface="organisation Page")
        facts, state, why = await _read_company_page_follow(
            page, spec, target=target
        )
        facts["redirected"] = str(landed).rstrip("/") != url.rstrip("/")
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == "saved_list":
        # TWO loads, and the gate says so. The facts come off the posting; the
        # direction comes off his saved list, because the save control's ON
        # state does not exist on this account to be read.
        url = str(spec.url_template or "").format(target=target)
        landed = await _load(navigator, page, url, surface="job posting")
        facts = await _read_posting_facts(page, target, navigator=navigator)
        state_landed = await _load(
            navigator, page, SAVED_LIST_URL, surface="saved jobs"
        )
        state, why = await _read_saved_state(page, target, navigator=navigator)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=state_landed,
            same_page_as_action=False,
        )

    if spec.state_from == "profile_topcard":
        landed = await _load(navigator, page, PROFILE_URL, surface="profile")
        facts, state, why = await _read_profile_state(page, spec)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=False,
        )

    if spec.state_from == "named_profile":
        # ONE load, OF THE PROFILE HE NAMED, through the named-profile door --
        # never the read door, which still refuses it. The landing is compared
        # in a condition and bound to nothing, as on a thread page: LinkedIn
        # may send a member id to a vanity address, and an act aimed at an
        # address the page chose is the thing PAGE-MAY-VETO-NEVER-SUPPLY
        # forbids. So a landing that is not the named profile reads UNKNOWN,
        # mints nothing, and is described without being quoted.
        #
        # WHAT IS RECORDED IS INTEGERS, BOOLEANS AND CLOSED TOKENS. WHO the
        # profile belongs to is printed in the confirm block by
        # ``named_profile.name_the_profile_target`` and never enters the
        # observation, which a grant retains.
        url = named_profile.profile_url(url_target_of(spec, target))
        landed = await _load_named_profile(navigator, page, spec, target)
        if not named_profile.landed_on_profile(landed, url_target_of(spec, target)):
            return _record(
                spec,
                target=target,
                facts={"landed_on_the_named_profile": False},
                facts_url=url,
                state=UNKNOWN,
                state_why=(
                    "the browser did not land on the profile you named -- "
                    "LinkedIn can send an address to another one, and an act "
                    "aimed there could reach somebody else. Nothing on that "
                    "page was read. THE LANDING IS WITHHELD; what is safe to "
                    f"say about it -- {landing.withheld(landed)}. If you gave "
                    "a member id, give the profile's link instead (NEEDS-"
                    "CAPTURE C-P6: whether an id redirects is unmeasured)."
                ),
                state_url=url,
                same_page_as_action=True,
            )
        reading = await dom.read_named_profile(page)
        facts = named_profile.profile_facts(reading)
        facts["landed_on_the_named_profile"] = True
        if spec.action == "connect_from_profile":
            state, why = named_profile.connect_state(reading)
        elif spec.action in NAMED_PROFILE_PREVIEW_ACTIONS:
            # LANE BUILDS-26: COUNTS in the page, then a verdict that never
            # depends on them -- no label is measured, so nothing is aimed.
            counts = await endorse_skill.read_skill_controls(
                page, _text_component_of(spec, target)
            )
            facts.update(endorse_skill.control_facts(counts))
            state, why = endorse_skill.preview_state(reading, counts, action=spec.action)
        else:
            state, why = named_profile.message_state(reading)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == group_composer.STATE_FROM:
        # ONE LOAD, OF THE GROUP HE NAMED, AND NO PRESS (lane build-msg2,
        # 2026-11-26; census M C64). The address is the spec's own template
        # filled with the SUBJECT half of the target -- the digits -- so his
        # words never enter a navigation. THE LANDING VETOES BY RAISING,
        # through a comparison's boolean: an id LinkedIn does not show him
        # lands somewhere else, and a share box there is not his group's.
        url = str(spec.url_template or "").format(target=url_target_of(spec, target))
        landed = await _load(navigator, page, url, surface="group page")
        if group_page.landed_on_the_same_group(landed, url_target_of(spec, target)) is not True:
            raise WriteAttemptError(
                "the browser did not land on the group you named, so its share "
                "box was not read and nothing was minted. THE LANDING IS "
                f"WITHHELD; what is safe to say about it -- {landing.withheld(landed)}."
            )
        box_reading = await group_composer.read_box(page)
        state, why = group_composer.box_state(box_reading)
        facts = {
            "landed_on_the_named_group": True,
            "share_box": {
                key: box_reading.get(key) for key in ("boxes", "triggers", "modals", "error")
            },
            # WHO WOULD SEE IT, in LinkedIn's own words and nobody else's: the
            # trigger is matched by its EXACT name, so a page whose trigger
            # does not say "public" reads unknown and nothing is pressed. The
            # composer's own audience entry is not read.
            "audience": {
                "trigger_words": group_composer.TRIGGER_WORDS,
                "says": "public" if state == group_composer.BOX_CLOSED else "unknown",
                "how": (
                    "the share box's trigger, matched by its exact words; a "
                    "trigger saying anything else is not pressed"
                ),
            },
        }
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == conversation_menu.STATE_FROM:
        # TWO LOADS AND ONE SANCTIONED PREVIEW PRESS (lane build-msg2,
        # 2026-11-26; CONVERSATION-MENU-PREVIEW-PRESS).
        #
        # FIRST THE RECEIPT GUARD, before the conversation is asked for: the
        # composer's own list, which opens nothing (measured), read for unread
        # rows. A list row carries no thread id, so an unread rendered row
        # anywhere refuses -- the conversation about to be opened could be it.
        # The landing reaches the guard only as a COMPARISON's boolean, so
        # nothing derived from it is bound to a name here (the navigation
        # guard's taint walk is per module and by name).
        landed = await _load(navigator, page, threads.COMPOSE_URL, surface="messaging list")
        on_the_list = threads.is_the_compose_address(landed) is True
        listing = await threads.read_conversation_list(page)
        guard = threads.receipt_guard(
            listing,
            allow_unread=False,
            landed=threads.COMPOSE_URL if on_the_list else "",
        )
        if not guard["proceed"]:
            raise WriteAttemptError(
                "the receipt guard refused, so the conversation was not opened "
                "and nothing was minted: " + str(guard["why"])
            )
        # THEN THE CONVERSATION HE NAMED, by the spec's own template and his
        # id, through the read door. THE LANDING VETOES BY RAISING: LinkedIn
        # sends an id it does not recognise into a conversation of its own
        # choosing, whose menu would be somebody else's.
        url = str(spec.url_template or "").format(target=url_target_of(spec, target))
        landed = await _load(navigator, page, url, surface="messaging thread")
        if not threads.landed_on_thread(landed, url_target_of(spec, target)):
            raise WriteAttemptError(
                "the browser did not land on the conversation you named -- "
                "LinkedIn sends an id it does not recognise into a conversation "
                "of its own choosing, and that menu would be somebody else's. "
                "Nothing was pressed and nothing was minted. THE LANDING IS "
                f"WITHHELD; what is safe to say about it -- {landing.withheld(landed)}."
            )
        # THE CONVERSATION, AS COUNTS (the reply's own reader, no words
        # compared), and then ITS MENU, BY THE PREVIEW PRESS: the one menu in
        # the row wearing the active marker, opened, read, nothing pressed
        # inside it, closed on Escape and read closed.
        thread_reading = await threads.read_thread(page)
        menu_facts, state, why = await conversation_menu.read_state(page, spec.action)
        facts = {
            "landed_on_the_named_thread": True,
            **threads.thread_facts(thread_reading),
            "receipt_guard": {
                key: guard.get(key)
                for key in ("rows_rendered", "rows_placeholder", "unread_positions", "residue")
            },
            "menu": menu_facts,
            "ruling": conversation_menu.RULING,
        }
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from == "thread_page":
        # ONE load, OF THE CONVERSATION HE NAMED, and the url is the spec's
        # own template filled with the SUBJECT half of the target -- the
        # thread id, a tool argument, through the read door like every other
        # preview load. The state is read off the reply box the action types
        # into, so the state and the action share a rendering.
        #
        # THE LANDING IS CHECKED BEFORE ANYTHING IS READ. An id LinkedIn does
        # not recognise can be redirected into a conversation of its own
        # choosing; a reading of THAT page would describe the wrong person's
        # conversation, and a token minted from it would aim a reply there.
        # So a landing that is not the named thread reads UNKNOWN, mints
        # nothing, and is described without being quoted.
        url = str(spec.url_template or "").format(
            target=url_target_of(spec, target)
        )
        landed = await _load(navigator, page, url, surface="messaging thread")
        # THE LANDING IS COMPARED IN A CONDITION AND BOUND TO NOTHING. A
        # landing is a string the browser chose, and
        # ``tests/test_navigation_is_never_derived.py`` taints every name bound
        # from an expression carrying one -- module-wide, by name. Passing it
        # into the reader's call bound three names to it and the taint spread
        # to ``url``; so the comparison happens here, and the reader never sees
        # the landing at all.
        if not threads.landed_on_thread(landed, url_target_of(spec, target)):
            return _record(
                spec,
                target=target,
                facts={"landed_on_the_named_thread": False},
                facts_url=url,
                state=UNKNOWN,
                state_why=(
                    "the browser did not land on the conversation you named -- "
                    "LinkedIn sends an id it does not recognise into a "
                    "conversation of its own choosing, and a reply typed there "
                    "would reach somebody else. Nothing on that page was read. "
                    "THE LANDING IS WITHHELD; what is safe to say about it -- "
                    f"{landing.withheld(landed)}."
                ),
                state_url=url,
                same_page_as_action=True,
            )
        facts, state, why = await _read_thread_reply_box(page, spec, target=target)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=url,
            state=state,
            state_why=why,
            state_url=url,
            same_page_as_action=True,
        )

    if spec.state_from in _PERMALINK_READS:
        # ONE load, OF THE PAGE THE ACTION ACTS ON, and that is the whole
        # point of the branch existing. Both members read ``/feed/`` until
        # 2026-09-05 -- controls belonging to other people's posts standing in
        # for the target's own -- and in both cases the block came back the
        # same whatever the target's page said. See
        # :func:`_read_item_permalink` and :func:`_read_item_comment_box`.
        #
        # A TABLE RATHER THAN A ``_SURFACE_READS`` ENTRY, because that table
        # holds CONSTANT urls and these addresses carry the target's own urn.
        # Adding them there would mean inventing a url for a table with
        # nowhere to put one -- the same reason ``posting_page``,
        # ``apply_control`` and ``saved_list`` are branches. It is a table
        # rather than an if-chain because there are two of them now, and
        # WHICH READER is a fact about the spec rather than about this
        # function.
        #
        # THE URL GOES THROUGH THE READ DOOR like every other preview load:
        # ``_load`` calls ``readonly.assert_read_url``, which holds the
        # anchored ``/feed/update/urn:li:<type>:<digits>/`` pattern admitted
        # 2026-08-31. No new permission was needed for either fix, and the
        # write door is untouched -- ``assert_write_url`` re-derives this same
        # url from the spec at click time, through the same
        # :func:`url_target_of` this line uses.
        url = str(spec.url_template or "").format(
            target=url_target_of(spec, target)
        )
        landed = await _load(navigator, page, url, surface="feed item")
        reader = _PERMALINK_READS[spec.state_from]
        facts, state, why = await reader(page, spec, target=target)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=True,
        )

    if spec.state_from in _SURFACE_READS:
        # ONE LOAD EACH, of a page ALREADY on the read allowlist, and the
        # state is whatever the page says right now -- which is the difference
        # between a refusal that looked and a refusal that remembers.
        #
        # THIS COMMENT SAID "THE SEVEN ... none holds a url_template" UNTIL
        # 2026-09-05, and by then it was false of two of them: ``react_to_item``
        # and ``comment_on_item`` both hold one, both are in ``PERFORMABLE``,
        # and both therefore MINT. The sentence was written when every member
        # of this family refused, and it is the reason ``react_to_item``'s
        # ``state_from`` was never migrated when it shipped -- the routing
        # table went on describing a population that had stopped existing.
        #
        # ``comment_on_item`` STILL READS ``/feed/`` HERE, deliberately left
        # alone by the 2026-09-05 fix and recorded rather than fixed in
        # passing. Its verdict is a PRESENCE check on an affordance, not a
        # toggle direction, and its own ``wrong_state_note`` already says a
        # wrong reading there means "nothing on the page tells this gate where
        # the comment would go" rather than "the opposite would happen". It is
        # the same surface mismatch and a different consequence, and it wants
        # its own decision rather than a ride on this one.
        url, surface, reader = _SURFACE_READS[spec.state_from]
        landed = await _load(navigator, page, url, surface=surface)
        # THE TARGET REACHES THE READER, added 2026-08-31, and it closes a gap
        # that made a whole mechanism dead code.
        #
        # ``aim_invitation`` -- the needle matcher the previous wave built,
        # with its exactly-one rule, its ambiguous refusal and its
        # three-integer return (retired 2026-09-27 for the link aim,
        # ``aim_invitation_by_link``) -- HAD NO CALLER IN THIS PACKAGE. Only tests
        # called it. ``_read_profile_invitations`` counted controls and never
        # saw a needle, because this line handed the reader no target, so the
        # aiming this design is built around had never run against a page.
        #
        # That is the same shape as ``_direction``'s multi-state branch, which
        # was hardened in August against a KeyError nothing could reach: a
        # mechanism can be built, tested and argued about at length while
        # being unreachable from production, and the only thing that shows it
        # is following the value.
        #
        # A KEYWORD WITH A DEFAULT, so a reader that has no use for it says so
        # by ignoring it rather than by having a different signature. Five of
        # the six do exactly that.
        facts, state, why = await reader(page, spec, target=target)
        return _record(
            spec,
            target=target,
            facts=facts,
            facts_url=landed,
            state=state,
            state_why=why,
            state_url=landed,
            same_page_as_action=False,
        )

    raise WriteAttemptError(
        f"{spec.action!r} declares state_from {spec.state_from!r}, which names "
        "no live read. A gate whose state has no measured source may not "
        "render at all -- that is the same rule as refusing to name a target "
        "surface nobody has opened."
    )


def _take_observation(receipt: Any, *, spec: WriteSpec, target: str) -> Observation:
    """Redeem a receipt for the ONE read it was minted by. Single use."""
    if not isinstance(receipt, str) or not receipt:
        raise WriteAttemptError(
            "no read receipt. A grant is minted only by a preview that re-read "
            "the target live, and a state string cannot stand in -- a state "
            "string can be typed by a caller that never performed a read."
        )
    observation = _OBSERVED.pop(receipt, None)
    if observation is None:
        raise WriteAttemptError(
            "unknown or already-redeemed read receipt. Observations are "
            "single-use, so a replayed reading mints nothing."
        )
    if observation.expired():
        raise WriteAttemptError(
            f"this reading is older than {OBSERVATION_TTL_SECONDS:.0f}s and "
            "will not be used. Read the target again."
        )
    if observation.target != target or observation.target_kind != spec.target_kind:
        raise WriteAttemptError(
            f"this reading is of {observation.target!r}, not {target!r}"
        )
    if not observation.state or observation.state == UNKNOWN:
        raise WriteAttemptError(
            f"this reading did not settle the state of {target!r}, so no grant "
            "is minted from it. " + observation.state_why
        )
    return observation


# ---------------------------------------------------------------------------
# 6. The gate the operator actually reads
# ---------------------------------------------------------------------------


def _direction(
    spec: WriteSpec, observation: Observation, to_state: Optional[str]
) -> dict[str, Any]:
    """Say which way this action moves the toggle, or refuse to render at all.

    THE TOGGLE-DIRECTION RULE, enforced. Three separate refusals, and each of
    them is a real way a confirm gate could otherwise mislead him:

    1. **No state at all.** Unreachable through :func:`preview`, which always
       observes first, and kept because it is the guard that would catch a
       future edit routing round the read.
    2. **State unknown.** The read ran and came back ``unknown`` -- the control
       had not rendered, or several did, or the saved list was a fraction of
       itself, or LinkedIn labelled something a name this server has never
       seen. Proceeding on ``unknown`` is proceeding on a guess wearing a
       measurement's clothes.
    3. **Wrong state.** The posting is already saved and the action is save.
       This is the refusal most likely to be argued with, because the outcome
       looks harmless -- and it is not: on a TOGGLE, performing the action from
       the wrong state performs its OPPOSITE. A save confirmed on a saved
       posting unsaves it.

    THE FIRST TWO NOW RUN BEFORE THE BRANCH, and that is a fix rather than a
    tidy-up. Until 2026-08-23 the multi-state branch returned BEFORE the
    unknown check, so ``set_open_to_work`` -- the one action whose residue is
    IRREVERSIBLE IN AUDIENCE -- would render a gate on an origin nobody had
    read, describe the current audience as "UNRECOGNISED", and offer to change
    it anyway. Found by a cold review on the day the branch shipped.
    """
    state = observation.state
    if not state:
        raise WriteAttemptError(
            f"refusing to render a confirm gate for {spec.action!r} without "
            "the target's measured current state. Both controls this design "
            "touches are TOGGLES, and a gate that cannot say which way it "
            "moves one is not a gate. " + spec.direction_source
        )
    if state == UNKNOWN:
        raise WriteAttemptError(
            "the current state of this target came back 'unknown', so "
            f"{spec.action!r} cannot say which way it would move. That is a "
            "refusal, not a delay -- proceeding here would be guessing. "
            + observation.state_why
        )

    read_from: dict[str, Any] = {
        "read_from": spec.direction_source,
        "read_from_url": observation.state_url,
        "read_by": "this gate, on this call",
        "why": observation.state_why,
        "same_page_as_the_action": observation.same_page_as_action,
        "what_that_means": (
            "the direction was read off the very control this action would "
            "move, at no extra page load"
            if observation.same_page_as_action
            else (
                "the direction came from a DIFFERENT surface ("
                + observation.state_url
                + "), which costs a second page load. A different source, not "
                "a weaker one."
            )
        ),
    }

    if spec.action == "set_admitted_setting":
        # ITS OWN CONTROL'S VALUES, NOT A SPEC-WIDE ENUMERATION (lane S,
        # 2026-10-10): each admitted control holds its own closed set, so the
        # current value and the destination are checked against THAT set, and
        # the destination is the grant's own canonical value -- never the
        # caller's spelling. The block names the page and the control.
        admitted, control, destination = settings_writer.resolve_target(
            observation.target, TARGET_JOIN
        )
        out = dict(read_from)
        out.update(settings_writer.direction_block(control, state, destination))
        out["page"] = admitted.name
        out["control"] = control.label
        return out

    if spec.from_state is None:
        # Not a binary toggle. Open To Work has three states, so the
        # destination cannot be derived and the caller has to name it.
        if not to_state:
            raise WriteAttemptError(
                f"{spec.action!r} has more than two states, so the "
                "destination must be named rather than derived. Choose one of "
                f"{sorted(spec.audiences)}."
            )
        if to_state.strip().casefold() not in spec.audiences:
            raise WriteAttemptError(
                f"{to_state!r} is not a setting this server has ever seen "
                f"LinkedIn render. The known ones are {sorted(spec.audiences)}, "
                "and a gate that cannot say who can see a setting must not "
                "offer it."
            )
        if state.strip().casefold() == to_state.strip().casefold():
            raise WriteAttemptError(
                f"the setting is already {state!r}. Nothing to change."
            )
        if state.strip().casefold() not in spec.audiences:
            # THE ORIGIN GETS THE SAME CHECK THE DESTINATION ALREADY HAD.
            # Above this line the state has only been tested for emptiness and
            # for ``unknown``; the block below then subscripts
            # ``spec.audiences[...]`` with it. A relabelled or translated
            # audience -- anything LinkedIn renders that this spec has not met
            # -- came out of that subscript as a raw KeyError rather than a
            # sentence, on the one action whose residue is IRREVERSIBLE IN
            # AUDIENCE. Measured 2026-08-31: state 'Anyone on LinkedIn' raised
            # ``KeyError: 'anyone on linkedin'`` at writes.py:2722.
            #
            # It refuses rather than defaulting, and that is the load-bearing
            # half. A fallback string would let the gate print WHO CAN SEE IT
            # NOW for a setting it cannot identify, which is the exact claim
            # ``_read_profile_state`` already declines to make one layer up.
            #
            # UNREACHABLE THROUGH ``preview`` TODAY, like refusal 1 above:
            # ``_read_profile_state`` casefold-checks the audience itself and
            # returns ``unknown`` on a miss. Kept for the same reason -- it is
            # the guard that catches a future edit routing round that read.
            raise WriteAttemptError(
                f"the current setting reads {state!r}, which is not one this "
                f"server has seen LinkedIn render. The known ones are "
                f"{sorted(spec.audiences)}, and a gate that cannot say who "
                "can see the setting he is in must not offer to change it. "
                + observation.state_why
            )
        out = dict(read_from)
        out.update(
            {
                "currently": state,
                "after": to_state,
                "who_can_see_it_now": spec.audiences[state.strip().casefold()],
                "who_will_see_it_after": spec.audiences[
                    to_state.strip().casefold()
                ],
            }
        )
        return out

    if state != spec.from_state and state not in spec.also_from_states:
        raise WriteAttemptError(
            f"{spec.action!r} is valid only from {spec.from_state!r} and this "
            f"target reads {state!r}. "
            + (
                spec.wrong_state_note
                or (
                    "On a toggle, performing an action from the wrong state "
                    "performs its OPPOSITE -- confirming a save on an "
                    "already-saved posting would UNSAVE it -- so this is "
                    "refused rather than treated as a harmless no-op. You may "
                    "have wanted the inverse action."
                )
            )
            + " "
            + observation.state_why
        )
    out = dict(read_from)
    out.update({"currently": state, "after": spec.to_state})
    return out


def _reversibility_disagreement(spec: WriteSpec) -> Optional[str]:
    """Do the one-word verdict and the sentence beside it say the same thing?

    A late addition, and it earns its place. The class field was asserted only
    against the set of values that EXIST, so all four specs could be flipped to
    IRREVERSIBLE with the whole suite green -- and the gate would then print
    ``reversibility_class: IRREVERSIBLE`` beside ``reversibility: "reversible
    by unsaving the same posting"``. Two fields contradicting each other inside
    one block is worse than either being wrong alone: the reader cannot tell
    which half to believe, and the block is the only thing he has.
    """
    verdict = spec.reversibility_class.strip().upper()
    prose = spec.reversibility.strip().casefold()
    if verdict not in {"REVERSIBLE", "IRREVERSIBLE", "STILL-UNKNOWN"}:
        return (
            f"reversibility_class is {spec.reversibility_class!r}, which is "
            "not one of the three verdicts"
        )
    if not spec.reversibility_measured:
        if verdict != "STILL-UNKNOWN":
            return (
                f"reversibility_class says {verdict} while the claim itself is "
                "UNMEASURED. An unmeasured verdict may not wear a measured "
                "class -- that is the confident string this rule exists to stop"
            )
        return None
    if verdict == "REVERSIBLE" and not prose.startswith("reversible"):
        return (
            "reversibility_class says REVERSIBLE while the sentence beside it "
            f"reads {spec.reversibility!r}"
        )
    if verdict == "IRREVERSIBLE" and prose.startswith("reversible"):
        return (
            "reversibility_class says IRREVERSIBLE while the sentence beside "
            f"it reads {spec.reversibility!r}"
        )
    return None


def _render(
    spec: WriteSpec,
    observation: Observation,
    direction: dict[str, Any],
    token: Optional[str],
    *,
    generation_block: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Build the block a human reads before confirming.

    Every fact in here came from the read this gate performed. There is no
    parameter carrying a title, an employer or a state, which is the whole
    point of the section above.
    """
    disagreement = _reversibility_disagreement(spec)
    if disagreement is not None:
        raise WriteAttemptError(
            f"refusing to render a confirm gate for {spec.action!r}: "
            + disagreement
            + ". A block whose two reversibility fields contradict each other "
            "tells the reader less than one that says nothing."
        )

    if spec.reversibility_measured:
        # THE MEASURED-REVERSIBILITY RULE. A measured verdict prints, and it
        # prints WITH its evidence, its owner and its residue -- a bare
        # "reversible" is the confident string the rule exists to stop, and it
        # stays that whether or not somebody has since done the measuring.
        reversibility = spec.reversibility
    else:
        reversibility = (
            "UNMEASURED -- this server has not verified that this action can "
            "be undone, so it will not claim it. What would settle it: "
            + spec.reversibility_procedure
        )

    where: dict[str, Any] = {"read_from_url": observation.facts_url}
    if spec.target_kind == "job_id":
        where["job_id"] = observation.target
        where["title"] = observation.facts.get("title")
        where["company"] = observation.facts.get("company")
    elif spec.target_kind == "company_id" and spec.state_from == "company_page":
        # THE PAGE ROOT, NOT A LIST. Two actions share this target kind and
        # read different surfaces, and until 2026-09-23 there was one of them,
        # so this branch keyed on the kind alone and printed Manage Pages'
        # coverage sentence. A follow read off the Page itself has no list to
        # cover; what it has instead is the identity check, and that is what
        # the block says.
        where["company_id"] = observation.target
        where["company"] = observation.facts.get("company")
        where["read_from_the_pages_own_control"] = True
        where["identity"] = (
            "the Page's own people-search link names this numeric id. LinkedIn "
            "redirects the numeric address to the Page's canonical one, and "
            "that link is what ties the page the browser landed on back to "
            "the id you asked about. The canonical address is not printed: it "
            "is a slug, and a slug can be a name."
        )
        where["redirected"] = observation.facts.get("redirected")
    elif spec.target_kind == "company_id":
        # THE NAME IS THE FIELD HE CAN CHECK; the id is what the click is
        # anchored to. Both are printed, and the coverage numbers with them --
        # this list is never complete, so the block says how much of it was
        # actually seen rather than leaving him to assume all of it.
        where["company_id"] = observation.target
        where["company"] = observation.facts.get("company")
        where["read_from_the_rows_own_button"] = True
        where["list_coverage"] = (
            f"{observation.facts.get('rendered')} rows rendered of "
            f"{observation.facts.get('total_followed')} LinkedIn says you "
            "follow. This surface has no pagination control, so the rest were "
            "not shown and could not have been."
        )
    elif spec.state_from == ai_generation_write.PROFILE_STATE_FROM:
        # HIS OWN PROFILE'S ENHANCE CONTROL (lane build31, P S2): the "self"
        # kind's branch below prints a name and a headline this reading never
        # takes. What the page showed is counts and the quota's closed words.
        where["whose"] = "your own profile: its 'Enhance profile' control"
        where["what_the_page_showed"] = observation.facts
    elif spec.target_kind == "self" and spec.state_from == "jobs_home_recent_searches":
        # HIS OWN JOBS HOME, NOT HIS PROFILE (lane build-jobs2, J 19): the
        # "self" kind's branch below names his profile, which this act never
        # touches. What the page showed is counts only.
        where["whose"] = "your own jobs home: the recent job searches card"
        where["what_the_page_showed"] = observation.facts
    elif spec.target_kind in ("resume_file", "resume_upload"):
        # HIS OWN APPLICATION SETTINGS PAGE (lane build28, P M3 / P M1): the
        # resume he named by its file name, or the file from the declared
        # folder by its root-relative path, printed back as he gave it -- his
        # own text; what the page showed is counts, the rule and closed words.
        where["whose"] = "your own application settings page: your stored resumes"
        where["resume" if spec.target_kind == "resume_file" else "file"] = observation.target
        where["what_the_page_showed"] = observation.facts
    elif spec.target_kind == "self":
        where["whose"] = "your own LinkedIn profile"
        where["name"] = observation.facts.get("name")
        where["headline"] = observation.facts.get("headline")
    elif spec.target_kind == "job_search":
        # THE SEARCH HE NAMED, IN HIS OWN TWO VALUES (2026-11-25, lane
        # build-jmn26, J 31): the keywords and the location he passed are the
        # fields he checks; the canonical query beside them is what the token
        # binds to. What the page showed is counts and closed words only.
        where["search"] = search_alert_switch.describe(observation.target)
        where["target"] = observation.target
        where["what_the_page_showed"] = observation.facts
    elif spec.target_kind == "recommendations_feedback":
        # HIS ANSWER AND THE BUTTON IT PRESSES (lane build-jobs2, J 163): the
        # words are LinkedIn's, from the module's closed table; what the page
        # showed is counts only.
        where["whose"] = "your own recommended jobs: the question under the list"
        where["answer"] = observation.target
        where["press"] = observation.facts.get("press")
        where["what_the_page_showed"] = observation.facts.get("feedback_block")
    elif spec.target_kind == "group_id":
        # THE ID YOU NAMED AND THE COUNTS THE PAGE GAVE -- AND NO NAME. Every
        # other block names its target in words he can check; this one cannot,
        # because a group's name can be a person's and the rulings forbid
        # returning it from a write. What he checks instead is the id against
        # the identifiers ``linkedin_group_memberships`` returns.
        where["group_id"] = observation.target
        where["what_the_page_showed"] = observation.facts
        where["the_name_is_not_read"] = (
            "this block does not print the group's name: this server never "
            "reads it. You named the group by its numeric id, and the page "
            "only confirmed that exactly one of your membership rows carries "
            "that id. Check the id against linkedin_group_memberships before "
            "confirming."
        )
    elif spec.target_kind == "invitation_profile":
        # THE LINK YOU GAVE AND THE COUNTS THE TAB GAVE -- AND NO NAME (lane
        # build-net2, 2026-11-26). The row's member is identified by his own
        # argument, compared in the page; the name the row draws is never read,
        # so what he checks is the link against the readers that list the tab.
        where["profile"] = observation.target
        where["what_the_page_showed"] = observation.facts
        where["the_invitation"] = invitation_acts.describe_target(spec.action)
    else:
        # THE REST -- TEN target kinds, counted 2026-09-27. This line said
        # "THE SEVEN", which was true until lane L5's thread_and_text made it
        # eight on 2026-09-24 without the word moving; the named-person route
        # added profile and profile_and_text. Their target is a subject, or a
        # subject AND the content
        # that would be published, and the content is PRINTED IN FULL rather
        # than summarised or truncated. That is the point of showing him a
        # block at all: a comment, a post and a message are published under
        # his name, and "he approved a post" means nothing unless he was shown
        # the words. The canonical string is printed beside them because it is
        # what a confirm token binds to -- if the two ever disagree, the
        # canonical one is what would act.
        where["target_kind"] = spec.target_kind
        where["target"] = observation.target
        if TARGET_JOIN in observation.target:
            first, second = _COMPOSITE_TARGET_KINDS[spec.target_kind]
            subject, _, content = observation.target.partition(TARGET_JOIN)
            where[first] = subject
            where[second] = content
        where["what_the_page_showed"] = observation.facts
    where["url"] = (
        # THE SUBJECT HALF. This printed the whole canonical target until
        # 2026-09-05, so the field naming THE PAGE THIS ACTS ON read
        # ".../feed/update/<urn> :: <his comment>/" -- his own words inside an
        # address, in the one field he checks the target against. The two
        # halves are still printed, above, as themselves.
        spec.url_template.format(target=url_target_of(spec, observation.target))
        if spec.url_template
        else (
            "UNMEASURED -- this action's surface has never been loaded by "
            "this server, so it cannot name the page it would act on."
        )
    )

    out: dict[str, Any] = {
        "action": spec.action,
        "what": spec.summary,
        "where": where,
        "read": {
            "performed_by": "this gate, on this call, before anything was shown",
            "facts_url": observation.facts_url,
            "state_url": observation.state_url,
            "same_page_as_the_action": observation.same_page_as_action,
            "page_loads": 1 if observation.facts_url == observation.state_url else 2,
            "age_seconds": round(observation.age(), 3),
        },
        "direction": direction,
        "reversibility": reversibility,
        "reversibility_measured": spec.reversibility_measured,
        "reversibility_class": spec.reversibility_class,
        "reversibility_evidence": spec.reversibility_evidence
        or spec.reversibility_procedure,
        "reversible_by": spec.reversible_by,
        "what_it_cannot_undo": spec.residue,
        "irreversible": spec.irreversible,
        "spends": spec.spends,
        "performed": False,
    }

    # AN AI GENERATION SAYS WHAT IT IS (lane build31): the feature, the one
    # load and no press, the counts the page showed, the cap, and what comes
    # back -- closed words and integers only.
    if spec.action in ai_generation_write.ACTIONS:
        # BUILT BEFORE mint BY preview (lane build31b, review31's B1), and
        # passed in; built here only for a caller that did not.
        out["generation"] = (
            generation_block if generation_block is not None
            else ai_generation_write.preview_block(spec.action, observation.facts)
        )

    # A CLEAR SAYS IT IS ONE (2026-10-10, census row P A8). The value printed
    # above is the empty string, and an empty value next to a field reads as
    # nothing at all -- so the block says it twice, as ``clear: True`` and in
    # a sentence, with the terms it is admitted on. See ``field_restore``.
    if _is_clear_target(spec, observation.target):
        out.update(field_restore.clear_preview(observation.target.partition(TARGET_JOIN)[0]))

    # THE FILE BLOCK, for an action that would upload one.
    #
    # HE IS APPROVING AN UPLOAD, AND "A FILE" IS NOT SOMETHING A PERSON CAN
    # APPROVE. The name, the extension and the exact size go in the block for
    # the same reason a post's words do: the canonical target is what the
    # token binds to, and a target that reads as a path tells him where the
    # bytes are, not what they are. A filename is also frequently identifying
    # in its own right, and it goes to LinkedIn with the file.
    #
    # THE DIGEST IS READ HERE AND COMPARED AT THE DRAIN POINT. The grant binds
    # the PATH; a path is not a file, and GRANT_TTL_SECONDS is long enough for
    # the bytes under it to change. Reading it now is what makes "the bytes
    # uploaded are the bytes he saw" a property rather than a hope.
    #
    # NOTHING IS SWALLOWED. ``uploads`` refuses by raising, and the raise is
    # allowed out of here: a preview that could not read the file must not
    # render a block offering to upload it, and _target_for has already made
    # the same check, so reaching this line with an unusable file means the
    # file changed between the two -- which is exactly the news worth having.
    if spec.action in UPLOAD_ACTIONS:
        upload = _file_component_of(spec, observation.target)
        # ONE READ FOR THE BLOCK (lane U, 2026-10-10): the digest printed and
        # the type read from the bytes come from the same bytes, through the
        # function the drain point reads with. The digest is the path
        # guard's own algorithm, so it equals ``uploads.digest_of``.
        previewed = attachments.read_once(upload)
        out["file"] = upload.as_block(digest=previewed.digest)
        # WHAT THE FILE IS, READ FROM ITS BYTES, beside the extension its
        # name claims -- the type the hand-off declares to the browser. A
        # disagreement is said, never refused.
        out["file"].update(attachments.facts_of(upload, previewed))

    # THE VERIFICATION DISCLOSURE, printed in the preview and again in the
    # result. Ruling 1, 2026-09-01: an unverifiable outcome may ship PROVIDED
    # IT SAYS SO, and this is the saying.
    #
    # NOTE WHICH SIDE IS THE DEFAULT. An action with no declaration gets the
    # affirmative "YES", because the pairing test refuses a performable action
    # that has neither a declaration nor a real branch -- so reaching this
    # line without a declaration MEANS a branch exists. The block is never
    # silent about verifiability: a preview that simply omitted the question
    # is how "nobody checked" and "it checks out" become the same reading.
    if spec.unverifiable is not None:
        out["verification"] = spec.unverifiable.as_block()
    else:
        out["verification"] = {
            "outcome_is_verifiable": "YES",
            "what_would_confirm_it": spec.direction_source,
            "read_after_the_act": (
                "this server re-reads that surface after acting and reports "
                "what it found, rather than reporting that it clicked."
            ),
        }

    if token is None:
        # No surface, so no grant at all. See :func:`mint`.
        out["to_confirm"] = None
        # WRITTEN FOR BOTH SURFACE-LESS ACTIONS, which it was not until
        # 2026-08-24: it said "its EDITOR has never been loaded" and closed
        # with "change it yourself if you want it changed". True of Open To
        # Work, which is a setting behind an editor; nonsense on an APPLY,
        # which has no editor and is not a change. A block whose prose fits
        # one of the two actions it serves is the same defect as an unknown
        # unfollow telling him to open his saved jobs -- correct advice
        # pointed at the wrong thing.
        out["what_happens_next"] = (
            "NOTHING has been done, and nothing can be: NO CONFIRM TOKEN IS "
            "ISSUED for this action. The surface it would have to act on has "
            "never been loaded by this server, so there is no page to act on "
            "and a grant would be permission to do something unreachable. "
            "What you are reading is the WARNING, not an offer -- do it "
            "yourself in LinkedIn if you want it done."
        )
    else:
        out["to_confirm"] = token
        out["what_happens_next"] = (
            "NOTHING has been done. To perform this, call the same tool again "
            "with confirm_token set to the value below. The token is good for "
            f"{GRANT_TTL_SECONDS:.0f} seconds, works once, and only for this "
            "action on this target."
        )
    if spec.audiences:
        out["who_can_see_it"] = direction.get("who_will_see_it_after")
    return out


async def preview(
    spec: WriteSpec,
    *,
    target: Any,
    navigator: Any,
    page: Any,
    to_state: Optional[str] = None,
) -> dict[str, Any]:
    """Read the target live, then render the block he reads. THE ONLY MINTER.

    WHAT A CALLER CAN NO LONGER DO: supply the state, supply the facts, or
    obtain a grant without this function having loaded the pages itself. The
    SIGNATURE is the enforcement -- there is no ``facts`` and no ``state`` to
    pass.

    The receipt never leaves this function. It is minted by :func:`observe`,
    redeemed by :func:`mint`, and discarded in the ``finally`` below whatever
    happens, so no reading survives the call that made it.
    """
    # AN AI GENERATION'S OWN GATES BEFORE ANYTHING IS READ (lane build31): a
    # refused generation loads nothing, here as at the tool.
    generation_refused = generation_gate(spec, target)
    if generation_refused is not None:
        return generation_refused
    # A DELETE WHOSE CAPTURE HAS NOT LANDED READS NOTHING (lane deletes33): its
    # block is the refusal, with no page loaded and no token.
    capture_pending = capture_pending_gate(spec, target)
    if capture_pending is not None:
        return capture_pending
    # AND WHAT ITS BLOCK NEEDS THAT NO PAGE HOLDS, RESOLVED BEFORE THE LOAD
    # (lane build31b, 2026-11-29: review31's B1). The block once read a
    # deleted name and raised after the load and after mint; resolved here,
    # anything it cannot resolve raises with nothing loaded and nothing minted.
    generation_preflight = (
        ai_generation_write.preview_preflight(spec.action)
        if spec.action in ai_generation_write.ACTIONS else None
    )
    observation = await observe(navigator, page, spec, target)
    try:
        direction = _direction(spec, observation, to_state)
        token: Optional[str] = None
        grant: Optional[WriteGrant] = None
        # AND THE WHOLE GENERATION BLOCK BEFORE mint: its page half is a filter
        # of what the load read, and a block that cannot be built leaves no
        # grant behind with a token nobody was handed.
        generation_block = (
            ai_generation_write.preview_block(
                spec.action, observation.facts, preflight=generation_preflight
            )
            if generation_preflight is not None else None
        )
        # ASKED THE SAME WAY mint ANSWERS IT, rather than by a proxy.
        # This used to test `url_template is not None`, so an addressed
        # but unperformable action reached mint and its refusal escaped
        # as an exception where a refusal BLOCK belongs -- the caller
        # got a traceback instead of a gate explaining itself.
        if grant_is_possible(spec):
            grant = mint(
                spec.action, observation.target, receipt=observation.receipt
            )
            token = grant.token
        block = _render(spec, observation, direction, token, generation_block=generation_block)
        if grant is not None:
            # THE STORED BLOCK IS ASSIGNED BEFORE THE LABEL EXISTS, and the
            # order is the enforcement rather than a convention. See
            # :func:`_name_the_invitation_recipient` below: the label is added
            # to a NEW dict afterwards, so the object retained on the grant
            # provably never held it -- there is no scrubbing step to get
            # wrong and no copy to forget. Written through THE ONE DOOR, which
            # records it beside what mint set (W1c): a preview written any
            # other way is refused at consume.
            _attach_preview(grant, block)
        block = await _name_the_invitation_recipient(page, spec, observation, block)
        # THE SAME ORDER FOR A REPLY: the conversation's title is added to a
        # NEW dict after ``grant.preview`` was assigned, so the retained block
        # never held it. Returns the block unchanged for every other action.
        block = await threads.name_the_reply_recipient(page, spec, observation, block)
        # AND FOR A NAMED PERSON (2026-09-27): WHOM the act resolved to --
        # PEOPLE-DATA-MITIGATIONS item 6 -- in a NEW dict after
        # ``grant.preview`` was assigned, so the retained block never held it.
        if spec.action in NAMED_PROFILE_ACTIONS | NAMED_PROFILE_PREVIEW_ACTIONS:
            block = await named_profile.name_the_profile_target(
                page,
                spec,
                observation,
                block,
                segment=url_target_of(spec, observation.target),
            )
        # AND FOR A REACTION (lane NP, 2026-10-10): WHOSE POST the act lands
        # on -- its author, read off the permalink this preview loaded, as a
        # people record and an ``author_kind`` -- in a NEW dict after
        # ``grant.preview`` was assigned, so the retained block never held it.
        # The reader is called HERE rather than inside the namer, so it is
        # wired from another module where the reader inventory can see it;
        # the namer is pure. See ``linkedin_server/item_author.py`` for what
        # is measured and what is derived.
        if spec.action in item_author.REACTION_ACTIONS:
            block = item_author.name_the_item_author(
                observation, await item_author.read_item_author(page), block
            )
        return block
    finally:
        _OBSERVED.pop(observation.receipt, None)


async def _name_the_invitation_recipient(
    page: Any,
    spec: WriteSpec,
    observation: Observation,
    block: dict[str, Any],
) -> dict[str, Any]:
    """Print WHO one invitation would reach, in the confirm block and nowhere
    else. Returns the block to hand back.

    WHY IT EXISTS. The aim is a comparison in the page that comes back as a
    count, so without this the block could say "exactly one card on your rail
    links to the profile you gave" and could not say WHO -- a confirm prompt
    for an irreversible, third-party-visible act with the important word
    missing. PREVIEW-NAMES-THE-RESOLVED-TARGET: the preview names whom it
    resolved, in a people record, and a receipt carries only his target.

    READ OFF HIS OWN PROFILE, and that emits nothing (the ruling of
    2026-08-31): the rail is already rendered on his page; nobody is notified,
    no record is created. The label is the ONE control the link aim selected
    -- ``"Invite <name> to connect"`` -- read through the very selector the
    gate counted, and the record's link is HIS link, not the page's.

    WHERE IT GOES AND WHERE IT MUST NOT, by construction and not by care:

    * INTO the returned block, as a people record he reads.
    * NOT into ``grant.preview`` -- assigned before this runs, so the retained
      object never held it -- and NOT into ``grant.target``, which is his link.
    * NOT into the ``Observation``: :func:`_read_profile_invitations` reads
      counts only, because an Observation is retained on a grant.
    * NOT into a log line: a failure here is logged by its TYPE.

    NO SECOND PAGE LOAD, and the page is CHECKED rather than assumed: the
    re-read must find the same number of invitation controls the observation
    recorded, and the link must still select exactly one.

    UNTIL 2026-09-27 (lane L5, the orchestrator's order of 23:36) the control
    was the one HIS WORD selected -- a name compared against labels -- and the
    label was revealed by the script that compared it. The word is gone; the
    aim is his link, and nothing here compares a name.
    """
    if spec.action != "send_invitation":
        return block
    try:
        segment = named_profile.profile_segment(observation.target)
        reading = await dom.read_invitation_rail(page, segment)
        # THE SAME RAIL, STILL AIMING AT ONE. Either half failing means the
        # page is not the one the observation describes, and a name read off
        # some other page is a name his link did not select.
        if coerce.as_count(reading.get("controls")) != (
            coerce.as_count((observation.facts or {}).get("controls")) or -1
        ):
            return block
        if coerce.as_int(reading.get("matches")) != 1:
            return block
        label = await page.locator(dom.rail_invite_control_selector(segment)).first.get_attribute(
            "aria-label"
        )
    except Exception as exc:  # noqa: BLE001 - a read for a human, never raised
        logger.debug("invitation label unreadable: %s", type(exc).__name__)
        return block
    if not isinstance(label, str) or not label.strip():
        return block
    # THE PERSON THE LABEL NAMES, AS A PEOPLE RECORD: the control reads
    # "Invite <name> to connect", and the record holds the name -- sanitised,
    # capped and marked as another member's words -- or the whole label if it
    # is drawn otherwise. The headline is ABSENT: the rail card's headline has
    # never been captured, so it is not read.
    name = label.strip()
    prefix, suffix = "Invite ", dom.INVITE_CONTROL_SUFFIX
    if name.startswith(prefix) and name.endswith(suffix) and len(name) > len(prefix + suffix):
        name = name[len(prefix):-len(suffix)]
    person = people_seam.person(name=name, href=observation.target)
    if person is None:
        return block
    # A NEW DICT. The one on the grant is not touched, and this adds
    # top-level keys only -- so nothing nested is shared into.
    out = dict(block)
    out["who_this_would_reach"] = person
    out["who_this_would_reach_check"] = (
        "who_this_would_reach is the person LinkedIn labels on the ONE "
        "invitation control whose card on your profile's suggestion rail links "
        "to the profile you gave, and to nobody else. It is read off your own "
        "profile, where it was already rendered -- nobody is notified, no "
        "record is created, and this server keeps no copy: it is returned here "
        "for you to check and is in no grant, no log and no file. CHECK IT: a "
        "link to the WRONG person is the one failure this gate cannot catch "
        "for you."
    )
    return out

# ---------------------------------------------------------------------------
# 7. The click
# ---------------------------------------------------------------------------

#: The two actions :func:`perform` will act on. NOT the sanctioned set: the
#: sanctioned set is what may hold a grant, this is what may be executed, and
#: they differ by two on purpose.
#:
#: ``follow_company`` IS HERE SINCE 2026-08-30, and this paragraph said the
#: opposite. Quoted, because the reversal is the point: "``follow_company`` is
#: sanctioned and is NOT here ... An action whose undo is hand-only does not go
#: first, and the operator cut it from this round on that ground rather than on
#: a technical one."
#:
#: Every FACT in that sentence still holds. A follow performed here is still
#: one this server cannot aim its own unfollow at -- the posting names its
#: employer by SLUG and the unfollow surface addresses rows by NUMERIC ID, and
#: that gap was RE-MEASURED on 2026-08-30 by the cheapest route the previous
#: audit named: ``linkedin_job_detail`` on a live posting returned
#: ``company_url: https://www.linkedin.com/company/<slug>/``, a slug and not an
#: id. So route one is now settled and it fails.
#:
#: WHAT CHANGED IS WHO DECIDES. "The undo is hand-only" is a REVERSIBILITY
#: FACT, and this design already has a place for a reversibility fact: the
#: ``reversible_by`` field, which the gate prints in full before he confirms
#: anything. Holding the action back as well amounts to deciding for him on a
#: ground he can read for himself -- and the standing ruling is that a refusal
#: survives only where the thing is IMPOSSIBLE with a measurement, or where the
#: gate is what defers the decision to him. This one is neither impossible nor
#: undeferrable. The anchor is measured (``aria-label="Follow"``), the surface
#: is already on the read allowlist, and the gate refuses on an unhydrated page
#: rather than clicking, which is the failure mode that actually mattered.
#:
#: THE PREREQUISITE THAT WAS MISSING AND IS NOW SUPPLIED. Adding this action to
#: this set alone would have been a defect, not a feature: ``_live_control``
#: had no branch for it, so gate 5 would have fallen through to the SAVE branch
#: and corroborated the wrong element -- the identical bug apply carried until
#: 2026-08-26. A branch was written for it first.
#:
#: ``set_open_to_work`` is not here either, and could not be: its editor is a
#: modal that has never loaded in any capture, it holds no ``url_template``, and
#: :func:`mint` already refuses it a grant at issue. Its residue is also the one
#: irreversibility in this design that is measured in AUDIENCE rather than in
#: state -- a badge taken down is not a badge un-seen.
#:
#: ``apply_job`` IS HERE, since 2026-08-25, and this paragraph said the exact
#: opposite until 2026-08-26 -- every clause of it overtaken and none of them
#: corrected: "its FLOW is not [measured]" (captured 2026-08-24), "thirteen job
#: captures contain zero forms" (true of those captures, irrelevant once the
#: flow itself was opened), "it holds no ``url_template``, so :func:`mint`
#: refuses it a grant" (it holds one, and mint issues grants for it). A comment
#: describing a capability as absent, sitting beside the set that contains it,
#: is the going-stale defect this wave keeps finding -- so the correction is
#: recorded rather than the sentences quietly swapped.
#:
#: What is TRUE, and is the part worth carrying: an apply cannot be taken back
#: by this server under any circumstances, and nobody has established that
#: LINKEDIN offers a withdraw at all. That makes it the last action in the
#: design that should ever be performed on a guessed selector -- which is why
#: it is the only member of :data:`TWO_CLICK_ACTIONS`, why the gate between
#: those clicks re-reads the modal live rather than trusting the preview, and
#: why an unfinished scan for advance controls refuses instead of proceeding.
#: The actions whose control is the SAVE button, and therefore the only ones
#: the save-specific "no measured anchor" refusal in :func:`perform` describes.
#: Named here rather than tested inline so that the guard and the message it
#: guards cannot drift apart.
_SAVE_FAMILY: frozenset[str] = frozenset({"save_job", "unsave_job"})

#: A FEED ITEM'S SAVE AND UNSAVE (lane msg7's M C36; lane deletes33's Round T,
#: M C37): one trigger, then one item in the menu it owns, and the receipt's
#: baseline -- the reading the gate took just before the item press -- serves
#: both, as ``save_before``.
_ITEM_SAVE_ACTIONS: frozenset[str] = frozenset({"save_post", "unsave_post"})
#: THE ACTIONS WHOSE SECOND PRESS IS "Not interested" (lane deletes33's Round
#: T): the hide alone, and the hide with its undo. Both hand the verification
#: the reading the first gate took just before the hide.
_HIDE_ACTIONS: frozenset[str] = frozenset({"mark_not_interested", "mark_not_interested_and_undo"})

PERFORMABLE: frozenset[str] = frozenset(
    {
        # LANE S, 2026-10-10, under HIS-OWN-SETTINGS-NOT-OUTWARD: ONE control
        # on ONE admitted settings page, by its exact label. One page is
        # admitted ("Share profile updates", measured on its capture); its
        # press drains this module's one click site, or its one select_option
        # site for a select, and nothing new is sanctioned.
        "set_admitted_setting",
        # THE SIXTEENTH AND SEVENTEENTH, 2026-09-27 (lane L5's follow-up, on
        # ruling THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET): Connect and Message
        # on the profile of a person he names. Every clause the others needed,
        # and where each rests:
        #
        #   a measured surface   the profile TEMPLATE (his own, 6 captures);
        #                        a third party's copy of it has never been
        #                        captured, so identity is a VETO -- title,
        #                        one topcard, first heading, compared in page
        #   a measured anchor    'Invite <name> to connect' (a button, 44
        #                        times) and 'Message <name>' (18 times, a
        #                        link to the composer 16 of them), both
        #                        compared whole, in the page
        #   an aimable target    the caller's link or member id -- never a
        #                        name -- through the named-profile door, the
        #                        landing held to it
        #   a real verification  Connect: a fresh render, whose negative is
        #                        strong; Message: the opened conversation in
        #                        place, with a before-count
        #   no new permission    perform()'s existing click and fill; the new
        #                        door is a NAVIGATION, and the read door
        #                        still refuses the address
        #
        # ENABLING IS NOT FIRING, and nothing in the lane that built them
        # issued a grant. OPERATOR-NAMES-THE-TARGET governs their first live
        # proofs, which are also their captures (C-P1 to C-P6).
        "connect_from_profile",
        "message_from_profile",
        # "I'M INTERESTED", 2026-09-24, census row ``P I14`` (lane L7). Every
        # clause the others needed is true of it:
        #
        #   a measured surface   /jobs/view/<id>/, the address save and follow
        #                        already act on
        #   a measured anchor    the OFF label, a plain button in the
        #                        About-the-company card, on three tracked
        #                        posting captures
        #   an aimable target    exactly one such control in a card that opens
        #                        by naming the posting's own employer
        #   a real verification  a fresh render of the posting: the OFF label
        #                        still drawn means NOT signalled
        #   no new permission    the click is perform()'s existing one
        #
        # WHAT IT CANNOT SAY is the ON label -- never captured -- so an
        # employer already signalled reads UNKNOWN and is refused. ENABLING IS
        # NOT FIRING: its live proof is aimed by the operator.
        "mark_company_interest",
        # THE FIFTEENTH, 2026-09-24, census row ``M M10`` (the fourteenth on
        # lane L5's branch, before lane L7's merge landed): a reply inside ONE
        # existing conversation he names by thread id. Every clause the
        # others needed is true of it, and the one ``send_message`` lacks --
        # an aimable recipient -- does not arise, because a conversation
        # already fixes who receives the words:
        #
        #   a measured surface   /messaging/thread/<id>/, on the read
        #                        allowlist since 2026-08-26 under the digit-
        #                        first shape of 2026-09-03
        #   a measured anchor    the reply editor 'Write a message...' and a
        #                        Send drawn DISABLED while empty -- measured on
        #                        the composer's form, the same component a
        #                        conversation's footer draws (derived for the
        #                        conversation; the preview refuses otherwise)
        #   an aimable target    the thread id HE supplies, compared against
        #                        the landing before the click
        #   a real verification  a FRESH LOAD of the same conversation: his
        #                        words as the last message, and the count of
        #                        messages carrying them up by exactly one
        #   no new permission    perform()'s existing fill and click;
        #                        readonly.SANCTIONED_MUTATIONS is unchanged
        #
        # ENABLING IS NOT FIRING, and nothing in the lane that built it issued
        # a grant. OPERATOR-NAMES-THE-TARGET governs its first live proof.
        "send_reply",
        # THE SIXTEENTH, 2026-09-27, census rows ``M C63`` / ``N 64`` (lane L8;
        # the fifteenth on its branch until its merge of master brought
        # ``send_reply``): LEAVING ONE GROUP, under
        # ``OUTWARD-CLASSES-BUILT-BEHIND-GRANTS``. Every clause the others
        # needed is true of it:
        #
        #   a measured surface   /groups/, on the read allowlist since
        #                        2026-09-05 and loaded live there; the one
        #                        address this action ever loads, a CONSTANT
        #   a measured anchor    'Leave this group', on the per-row menu of
        #                        all five membership rows and no suggestion
        #                        row (scripts/_probe_groups_menu.py)
        #   an aimable target    exactly one row-scoped disclosure whose row
        #                        carries the numeric id he named and no other
        #                        -- walked up from the control, never from the
        #                        anchor, and never by the group's name
        #   a real verification  a fresh render of /groups/: a row still
        #                        carrying the id means NOT left
        #   no new permission    TWO presses through perform()'s ONE click
        #                        site: the disclosure, then -- appended only by
        #                        a gate that re-reads the menu -- the item.
        #                        readonly.SANCTIONED_MUTATIONS is unchanged
        #
        # WHAT IT CANNOT SAY is what the leave press does: a confirmation, if
        # one opens, is counted and never answered, and the fresh render
        # decides. ENABLING IS NOT FIRING: its live proof is aimed by him.
        "withdraw_from_group",
        # THREE ANSWERS TO ONE PENDING INVITATION HE NAMES, 2026-11-26 (lane
        # build-net2, census rows N 15, N 16 and N 10), each fired only at an
        # invitation he names by the member's profile link:
        #
        #   a measured surface   the two tabs of his invitation manager, each
        #                        an exact address the read boundary admits
        #                        (lane A), loaded live in session 11
        #   a measured anchor    the row's 'Accept' / 'Ignore' button or its
        #                        'Withdraw' link, LinkedIn's whole words,
        #                        verified by keyed shape on that capture
        #   an aimable target    the ONE row whose member links all name the
        #                        profile he linked -- compared in the page, a
        #                        count -- and its one control, strict at the press
        #   a real verification  a fresh render of the same tab: the row gone
        #                        and exactly one invitation row fewer
        #   no new permission    ONE press through perform()'s one click site;
        #                        readonly.SANCTIONED_MUTATIONS is unchanged
        #
        # WHAT THEY CANNOT SAY is what each press draws: a dialog is counted by
        # closed words and never answered, and the fresh render decides. The
        # withdraw's confirmation is DOCUMENTED (Help Center a568295), so its
        # first supervised press is expected to stop there, withdrawing
        # nothing, and that receipt is the capture its confirm press waits on
        # (J-19-BUILT-BEHIND-THE-GRANT). ENABLING IS NOT FIRING.
        "accept_invitation_to_connect",
        "ignore_invitation_to_connect",
        "withdraw_invitation",
        # ONE FEED ITEM HE NAMES MARKED "NOT INTERESTED", 2026-11-26 (lane
        # build-net2, census row N 154; N 153 rides it), under
        # HIS-OWN-CURATION-NOT-OUTWARD:
        #
        #   a measured surface   the item's own permalink, /feed/update/<urn>/,
        #                        on the read allowlist and loaded live in
        #                        session 11 (load 29) by the urn its menu carried
        #   a measured anchor    LinkedIn's "Open control menu" trigger prefix,
        #                        pressed there live; the menu's own
        #                        "Not interested", verified by keyed shape
        #   an aimable target    the one trigger in the page's main, then the
        #                        one item inside the portal that trigger owns
        #                        by id -- each strict at its press
        #   a real verification  IN PLACE, as a CHANGE: a NEW undo in the
        #                        page's main, beside the item (DERIVED);
        #                        else unverified, never "not done"
        #   no new permission    TWO presses through perform()'s one click
        #                        site, the second appended only by a gate
        #
        # WHAT IT CANNOT SAY is the undo's word (DERIVED: "Undo"); its
        # first supervised press records it. ENABLING IS NOT FIRING.
        "mark_not_interested",
        # ONE FEED ITEM HE NAMES SAVED, 2026-11-27 (lane msg7, census row
        # M C36; M C37 rides it), on SAVE-POST-UNDER-OWN-CURATION, under
        # HIS-OWN-CURATION-NOT-OUTWARD:
        #
        #   a measured surface   the item's own permalink, mark_not_interested's,
        #                        loaded live in sessions 11 and 12
        #   a measured anchor    the same "Open control menu" trigger; the
        #                        menu's own "Save", verbatim on every capture
        #   an aimable target    the one trigger, then the one "Save" inside
        #                        the portal that trigger owns -- each strict
        #   a real verification  IN PLACE, as a CHANGE: a NEW live region
        #                        carrying "saved", or the menu flipping to
        #                        "Unsave" (both DERIVED); else unverified
        #   no new permission    TWO presses through perform()'s one click
        #                        site, the second appended only by a gate
        #
        # WHAT IT CANNOT SAY is what a save draws, and whether the item was
        # saved before the press; its first supervised fire records both.
        # ENABLING IS NOT FIRING.
        "save_post",
        # ONE FEED ITEM HE NAMES UNSAVED, 2026-11-30 (lane deletes33's Round
        # T, T1, census row M C37), save_post's inverse, on
        # SAVE-POST-UNDER-OWN-CURATION, under HIS-OWN-CURATION-NOT-OUTWARD:
        #
        #   a measured surface   the same permalink, loaded live in sessions
        #                        11 and 12
        #   an anchor            the same measured trigger; then the menu's
        #                        "Unsave" -- DERIVED, never captured, the ONE
        #                        clause that is not measured -- pressed only
        #                        when the owned menu draws it whole, once, so
        #                        a menu drawing anything else presses nothing
        #                        past the trigger
        #   an aimable target    the one trigger, then the one "Unsave" inside
        #                        the portal that trigger owns -- each strict
        #   a real verification  IN PLACE, as a CHANGE: a NEW live region
        #                        carrying "unsaved", or the menu flipping to
        #                        the MEASURED "Save"; else unverified
        #   no new permission    TWO presses through perform()'s one click
        #                        site, the second appended only by a gate
        #
        # WHY PERFORMABLE ON A DERIVED WORD: the round trip needs it in the
        # same sitting as the save (SAVE-POST-UNDER-OWN-CURATION: "save, read
        # the drawn Unsave, unsave"), the act is his own reversible curation,
        # and the gate's whole-word match in the item's own menu leaves no
        # other control it could press. Removing this one line makes it a
        # sanctioned write that cannot perform. ENABLING IS NOT FIRING.
        "unsave_post",
        # LANE DELETES33'S ROUND T, T2, 2026-11-30 (N 154's round trip):
        # mark_not_interested_and_undo. Every clause, as mark_not_interested
        # meets them, plus a third press:
        #
        #   a measured surface   the item's own permalink, the urn he names
        #   a measured anchor    the trigger by LinkedIn's fixed prefix and
        #                        "Not interested", MEASURED; the "Undo" is
        #                        DERIVED -- pressed only when the hide drew
        #                        exactly one NEW visible one in the page's
        #                        main, where none was before
        #   an aimable target    each press strict, the menu item inside the
        #                        portal the pressed trigger owns
        #   a real verification  IN PLACE, as two CHANGES: the new undo gone
        #                        and the item's trigger drawn again
        #   no new permission    THREE presses through perform()'s one click
        #                        site, the second and third appended by gates
        #
        # WHY PERFORMABLE ON A DERIVED UNDO: LinkedIn draws it only right
        # after the hide, so no read can capture it first, and the team
        # lead's Round T note ACCEPTS the residual -- an undo not found
        # leaves one post hidden from his own feed -- provided the receipt
        # says so. It does: performed is true only on item_restored.
        "mark_not_interested_and_undo",
        # THE THIRTEENTH, 2026-09-23, census row ``N 47``, and the first write
        # added under the operator's reversible-first-round class since the
        # round's own three. Every clause the others needed is true of it:
        #
        #   a measured surface   /company/<numeric id>/, on the read allowlist
        #                        since 2026-09-20 and loaded live on six Pages
        #                        on 2026-09-21 by linkedin_company_page_counts
        #   a measured anchor    'Follow ' + the Page's own name, measured on a
        #                        Page-root capture: one such control in the
        #                        main column, six more in the recommended
        #                        <aside>, one in a header outside <main>
        #   an aimable target    exactly one control in <main> outside <aside>,
        #                        bound to the Page's own heading, on a page
        #                        whose people-search link names the grant's id
        #   a real verification  a DIFFERENT surface -- Manage Pages, where
        #                        the row for this numeric id must render
        #   no new permission    the click is perform()'s existing one;
        #                        readonly.SANCTIONED_MUTATIONS is unchanged,
        #                        and no boundary moved
        #
        # WHAT IT CANNOT SAY is the label a FOLLOWED Page's control wears --
        # never captured -- so a Page he already follows reads UNKNOWN and is
        # refused rather than pressed. That is disclosed in ``residue`` and in
        # ``wrong_state_note``, and it fails in the safe direction.
        #
        # ENABLING IS NOT FIRING. It is behind the same flag and the same
        # two-call gate as every other write, and nothing in this lane issued
        # a grant for it.
        "follow_company_page",
        # THE TWELFTH, ``send_message`` (2026-09-02), LEFT THIS SET ON
        # 2026-09-27: RETIRED, not re-aimed -- it was aimed by a NAME typed
        # into the composer's typeahead (lane L5, the orchestrator's order of
        # 23:36; PEOPLE-DATA-MITIGATIONS, mitigation 6). ``message_from_profile``
        # reaches a person by their profile link.
        # THE ELEVENTH, 2026-09-02, on the operator's ruling "I want all
        # capabilities". Everything the earlier refusal named as missing was
        # built for it rather than around it: an exact-url exemption for the
        # editor, an aiming branch that reads the live control list and
        # refuses unless EXACTLY ONE control is named as asked, a fourth
        # sanctioned mutation kind that can only choose an option the page
        # already defines, an empty-into-required refusal, a verification that
        # reads the field back, and a restore path that hands him the previous
        # value and the call that puts it back WITHOUT this server ever
        # restoring anything itself.
        #
        # ENABLING IS NOT FIRING. It stays behind the same two-call gate as
        # every other write; what changed is that a token he confirms would
        # now reach a working action instead of a refusal.
        "update_profile_field",
        "save_job",
        "unsave_job",
        "unfollow_company",
        "apply_job",
        "follow_company",
        # THE SEVENTH, 2026-09-01, and the first admitted under the operator's
        # ruling that a write may apply something this server cannot name.
        # Every clause the other six needed is true of it:
        #
        #   a measured surface   /feed/update/<urn>/, the item permalink, on
        #                        the read allowlist since 2026-08-31 and
        #                        loaded four times since with no redirect
        #   a measured anchor    'Reaction button state: no reaction', read on
        #                        the feed, on his profile, and on the
        #                        permalink itself -- LinkedIn writes the
        #                        toggle state into the accessible name
        #   an aimable target    the permalink draws EXACTLY ONE reaction
        #                        control where the feed and profile draw
        #                        eight, so the picking-by-position objection
        #                        that blocked this action does not arise here
        #   a real verification  a fresh render of the permalink; the control
        #                        present and no longer wearing the OFF label
        #                        returns to_state, which is the property
        #                        apply_job lacked
        #   no new permission    the click is perform()'s existing one;
        #                        readonly.SANCTIONED_MUTATIONS is unchanged
        #
        # WHAT IT STILL CANNOT SAY is WHICH reaction, and that is disclosed in
        # `residue` rather than fixed: the picker has never been opened. (This
        # comment said the ON label had never been observed; it has been, in
        # two families -- 2026-09-04 and 2026-09-23, see
        # dom.REACTION_UNREACT_PREFIX -- and the kind it names is the default
        # the toggle applied, not a choice anybody read.) The operator ruled explicitly
        # that this may ship with that stated. It is NOT the apply_job shape
        # -- the check answers WHETHER and answers it honestly; what is
        # unknown is a different question, and it is named.
        "react_to_item",
        # THE EIGHTH, 2026-09-01, and the FIRST that reaches another person.
        # It ships under Ruling 1 -- nothing can confirm it -- with the
        # declaration in `unverifiable` naming the Sent Invitations manager,
        # why this server cannot open it, and what he must do himself.
        #
        # WHAT PROTECTS THE THIRD PARTY, unchanged and load-bearing:
        #
        #   the RECIPIENT is supplied by him per call and never DISCOVERED.
        #   The needle is his own word; the LABEL is LinkedIn's string, and
        #   the comparison happens INSIDE THE PAGE, which is what makes
        #   "never stored" enforceable rather than promised.
        #
        #   the AIM refuses anything but exactly one match. Two matches erase
        #   the index rather than shortlisting -- an invitation that reaches
        #   whoever was drawn first is the failure this exists to refuse.
        #
        #   NO THIRD PARTY'S PROFILE IS LOADED. The controls are on HIS OWN
        #   profile, which costs no badge, where /mynetwork/ would consume
        #   the pending-invitation counter. This line said the profile
        #   "draws nine of them" until 2026-09-04; the nine were MEASURED
        #   2026-08-30 and the same page drew ZERO twice on 2026-09-03 and
        #   nine again later. The rail need not be drawn, so the count is a
        #   reading rather than a property -- see wrong_state_note, which
        #   has always said the right thing about an empty page.
        "send_invitation",
        # THE NINTH, 2026-09-01, AND THE FIRST THAT TYPES. Everything above
        # it presses a control that already exists; this one puts his words on
        # a page. That is a different kind of capability and it cost the
        # package its "it types nothing" guarantee, which was true, was
        # printed in three places, and was corrected in the same commit.
        #
        #   a measured surface   /preload/sharebox/, three settle-agreeing
        #                        readings at 31 controls, the third carrying
        #                        the census's own "consistent" verdict
        #   a measured anchor    'Text editor for creating content', and
        #                        'Post' -- observed DISABLED on an empty
        #                        composer, which is what makes a post-fill
        #                        gate possible at all
        #   the text             a slice of the GRANT, never composed here.
        #                        One fill site, draining a queue, asserted by
        #                        tests/test_typed_bytes.py on the AST NODE
        #                        rather than on a substring -- because the
        #                        substring version passed a mutation that
        #                        appended a hashtag
        #   a post-fill gate     four conditions, and the load-bearing one is
        #                        the TRANSITION: disabled to enabled. A fill
        #                        that did not land leaves the control disabled
        #                        and this refuses
        #   an empty-box guard   an ALREADY-enabled control means the composer
        #                        is not empty, and page.fill replaces. It
        #                        refuses rather than typing over a draft it
        #                        cannot read back
        #
        # AND ITS OUTCOME IS UNVERIFIABLE, declared: the activity rail renders
        # intermittently (233 controls once, 67 another, same session), and a
        # check that answers nothing on some readings is not a check. The
        # scheduled-posts surface that would have fixed this was measured on
        # 2026-09-01 not to exist for this server.
        "publish_post",
        # THE TENTH, 2026-09-01, and the one that ships EXPECTING TO REFUSE.
        #
        # Its surface, its editor and its aim are all measured. What is NOT
        # measured is the accessible name of the control that posts a comment,
        # because that control does not exist until the box has content -- and
        # putting content in the box is the act this gate authorises. So the
        # submit is identified by ARRIVAL (_comment_submit_gate), and when two
        # controls end up sharing the name 'Comment', which his own screenshot
        # suggests, THE GATE REFUSES AND REPORTS WHAT IT SAW.
        #
        # That refusal is the instrument rather than a failure: the first
        # supervised run produces the measurement nobody could take any other
        # way. Exactly the shape unsave_job took when its ON label could not
        # be observed until one write produced it.
        "comment_on_item",
        # THE SIXTH, 2026-08-31, and the FIRST that is not about a job or a
        # company Page. It is here because every clause the other five needed
        # is now true of it and not because a rule was relaxed:
        #
        #   a measured surface   /mypreferences/d/dark-mode, six readings
        #                        across two days and three builds, no redirect
        #   a measured anchor    three inputs named through aria-labelledby,
        #                        exactly one checked, the role read off the row
        #   a readable origin    which of the three is on, in one call
        #   a real verification  a fresh navigation and a re-read of the
        #                        group's own checked property
        #   no new permission    the click is perform()'s existing one;
        #                        readonly.SANCTIONED_MUTATIONS is unchanged
        #
        # AND NOTHING TO TYPE, which is why this one and not another. Four of
        # the seven capabilities beside it need TEXT ENTRY, and ``fill``,
        # ``type``, ``press`` and ``keyboard`` are on
        # readonly._MUTATION_CALL_PATTERNS and on no entry of
        # readonly.SANCTIONED_MUTATIONS -- so for those the missing thing is a
        # mutation class nobody has sanctioned, not a url.
        "update_setting",
        # LANE U, 2026-10-10: ONE FILE INTO ONE CONVERSATION HE NAMES, census
        # rows ``M M14`` / ``M M15`` / ``M M18``, on ruling FILE-UPLOAD-OPENED.
        #
        #   a measured surface   /messaging/thread/<id>/, the reply's own
        #                        address, on the read allowlist
        #   a measured anchor    the two file inputs of a conversation's reply
        #                        form, each sharing a wrapper with ONE labelled
        #                        button -- a real capture, the live lane's
        #                        session 3 (tests/fixtures/live3/presence.html)
        #   an aimable target    the thread id HE supplies, held to the landing,
        #                        and the input beside the label for the file's
        #                        kind, its accept declaration cross-checked
        #   a verification       a FRESH LOAD of the conversation, counting the
        #                        messages that draw the file's name -- aimed at
        #                        a property, not at markup: no sent attachment
        #                        has been captured, so a nameless one reads
        #                        UNKNOWN, never SENT
        #   no new permission    perform()'s ONE set_input_files and ONE click;
        #                        readonly.SANCTIONED_MUTATIONS is unchanged
        #
        # ENABLING IS NOT FIRING. OPERATOR-NAMES-THE-TARGET governs its first
        # live proof, and the lane's record (section 7) specifies it.
        "send_attachment",
        # LANE NP, 2026-10-10 (the orchestrator's ruling of 14:14; it arrived
        # on master beside lane U's, at the lane's merge of 0103810): the
        # reaction's inverse, on the reaction's own address and
        # reader. NOTHING WAS PERMITTED TO LET IT CROSS: the click is
        # perform()'s existing one, aimed at a measured ON label.
        "withdraw_reaction",
        # THE SIMILAR-JOBS ALERT PAIR, 2026-10-10 (lane B4, census row J 161),
        # under HIS-OWN-CURATION-NOT-OUTWARD, each the other's inverse:
        #
        #   a measured surface   /jobs/view/<id>/, the address save, follow and
        #                        "I'm interested" already act on
        #   a measured anchor    one input[role=switch] labelled with
        #                        dom.JOB_ALERT_HEADING_PREFIX in the one block
        #                        headed "Set alert for similar jobs", the word
        #                        "Off" beside it (live session 8)
        #   an aimable target    the toggle container that holds that one
        #                        switch, trial-pressed at preview and click
        #   a real verification  a fresh render of the posting, re-reading the
        #                        switch: one control carries both states
        #   no new permission    the click is perform()'s existing one
        #
        # WHAT IT CANNOT SAY is the ON shape -- never captured -- so unset's
        # origin is DERIVED. ENABLING IS NOT FIRING: no grant was issued.
        "set_similar_jobs_alert",
        "unset_similar_jobs_alert",
        # THE SEARCH'S JOB-ALERT PAIR, 2026-11-25 (lane build-jmn26, census
        # row J 31), under HIS-OWN-CURATION-NOT-OUTWARD, each the other's
        # inverse; ITS AI ARM 2026-11-27 (lane jobs7), the classic search no
        # longer serving:
        #
        #   a measured surface   /jobs/search-results/ with the query the
        #                        caller's own keywords compose -- the read
        #                        boundary admits it, as linkedin_search_jobs
        #                        loads it (live session 12, loads 3 and 4)
        #   a measured anchor    the page's one input[role=switch] inside the
        #                        component keyed JobSearchAlertToggleRef_,
        #                        captioned "Get job alerts for this search"
        #                        (sessions 11 and 12); on a classic page, the
        #                        one toggle wearing LinkedIn's class
        #                        jobs-search-create-alert__artdeco-toggle, its
        #                        word "Set alert" (live session 2)
        #   an aimable target    that one switch, strict at the press
        #   a real verification  a fresh render of the same search, re-reading
        #                        the switch: one control carries both states
        #   no new permission    the click is perform()'s existing one; no
        #                        trial press, so no new sanctioned mutation
        #
        # WHAT IT CANNOT SAY is the ON shape -- never captured -- so unset's
        # origin is DERIVED. ENABLING IS NOT FIRING: no grant was issued.
        "set_search_job_alert",
        "unset_search_job_alert",
        # THE RECOMMENDATIONS FEEDBACK, 2026-11-26 (lane build-jobs2, census
        # row J 163), RECEIPT-ONLY under J-163-RECEIPT-ONLY-WRITE:
        #
        #   a measured surface   /jobs/collections/recommended/, which the
        #                        read boundary admits
        #   a measured anchor    the block LinkedIn names
        #                        jobs-search-list-feedback, its heading, its
        #                        sentence and its two buttons (session 8)
        #   an aimable target    the one button naming his answer, strict
        #   NO verification      declared unverifiable: no capture shows an
        #                        answered block; the receipt records what the
        #                        page draws after the press
        #   no new permission    the click is perform()'s existing one
        #
        # ENABLING IS NOT FIRING: it fires only on his order.
        "send_recommendations_feedback",
        # ONE CONVERSATION'S OWN OPTIONS MENU, 2026-11-26 (lane build-msg2,
        # census M M26, M M27, M M29, M M31), on CONVERSATION-MENU-PREVIEW-PRESS:
        #
        #   a measured surface   /messaging/thread/<id>/, the reply's own
        #                        address, opened behind the receipt guard
        #   a measured anchor    the item's own word in the menu of the row
        #                        wearing the active marker (live session 11,
        #                        load 40): Mute, Mark as unread, Archive,
        #                        Delete conversation; Unmute DERIVED
        #   an aimable target    the thread id HE supplies, held to the
        #                        landing; the one active row, its one trigger
        #   a verification       the menu read again by the sanctioned preview
        #                        press -- on a fresh render, or IN PLACE for the
        #                        read mark; delete is RECEIPT-ONLY, declared
        #   no new permission    perform()'s one click site, twice: the
        #                        trigger, then the item its gate re-read. The
        #                        preview press is two declared mutations in
        #                        conversation_menu, never reached by a write
        #
        # ENABLING IS NOT FIRING: no grant was issued. Delete fires only on his
        # explicit order for a conversation he names.
        "set_conversation_muted",
        "unset_conversation_muted",
        "mark_conversation_unread",
        "set_conversation_archived",
        "set_conversation_deleted",
        # 2026-11-26 (lane build-msg2, census M C64), on
        # EVERY-OUTWARD-CLASS-BUILT-BEHIND-GRANTS: a post in one group he
        # names, its composer opened by the group page's own trigger.
        #
        #   target               the group's digits and his words, one
        #                        canonical string; only the digits reach a url
        #   no new permission    perform()'s one click site twice (the
        #                        trigger, then Post) and its fill site once
        #   receipt-only         Unverifiable: what Post leaves in a group has
        #                        never been drawn
        #
        # ENABLING IS NOT FIRING: no grant was issued.
        "publish_group_post",
        # 2026-11-29 (lane build31, census J 116 to J 120, J 78, J 126, P S2),
        # on AI-GENERATION-FIRST-FIRE-IS-MEASURED: "each generation is
        # PERFORMABLE behind the grant from its first build". Three flags (the
        # writes flag, the family's own, a GO naming the feature and its
        # target), the cap, and the single-use grant.
        #
        #   a measured surface   the posting's guide-overlay anchors (the
        #                        hydrated capture) and his profile's Enhance
        #                        control (session 14's capture)
        #   a measured anchor    LinkedIn's own label for the feature, which the
        #                        preview reads drawn; nothing is pressed
        #   an aimable target    the job id HE supplies, or his own profile
        #   a measurement        ai_generation_write.fire: the overlay's change,
        #                        its text runtime only; the outcome DECLARED
        #                        unverifiable
        #   a new door           assert_generation_url, the read door untouched
        #
        # ENABLING IS NOT FIRING: no grant was issued, and no fire is made before
        # the cold boundary review passes.
        *sorted(ai_generation_write.ACTIONS),
    }
)

#: Actions whose flow takes TWO clicks with a GATE between them. Only apply,
#: and it is named here rather than special-cased inside perform() so the
#: exception is visible from the top of the file instead of buried in a
#: branch. See :func:`_apply_submit_gate` for what the gate requires.
TWO_CLICK_ACTIONS: frozenset[str] = frozenset({"apply_job"})

#: Actions whose control is an ITEM IN A MENU the first press opens: the first
#: click is the row's disclosure, and the item is appended to the one click
#: queue only by a gate that re-reads the page after that press. Named for the
#: same reason ``TWO_CLICK_ACTIONS`` is, and kept SEPARATE from it on purpose:
#: that set is apply's, pinned, and its gate reads a modal rather than a menu.
#: See ``group_leave.menu_item_gate`` for what the gate requires.
MENU_ITEM_ACTIONS: frozenset[str] = frozenset({"withdraw_from_group"})

#: THE ACTS THROUGH ONE CONVERSATION'S OWN MENU (lane build-msg2, 2026-11-26):
#: the same two-press shape as ``MENU_ITEM_ACTIONS`` -- the active row's
#: trigger, then an item appended by a gate that re-reads the menu -- and a
#: SEPARATE set, because their gate is ``conversation_menu.menu_item_gate``,
#: which refuses on the inverse word and closes a menu it will not act in.
CONVERSATION_MENU_ACTIONS: frozenset[str] = frozenset(conversation_menu.ACTIONS)

#: How long to wait for the anchor to be actionable. Generous, because the
#: alternative to waiting is clicking early, and a click that lands on a
#: control that has not settled is the failure mode with no error message.
CLICK_TIMEOUT_MS = 10_000

#: THE APPLY MODAL IS POLLED RATHER THAN WAITED FOR, and these are the two
#: numbers that were bare literals until 2026-09-05.
#:
#: The gate re-reads because a modal still opening reads as ABSENT, and one
#: read would refuse a posting that was about to be fine. The loop is real
#: behaviour, not a workaround; what it lacked was a NAME, which is the whole
#: difference between a bound somebody chose and a bound nobody can find.
#:
#: WHAT IT COSTS WHEN THE MODAL NEVER COMES is the full product, and that is
#: correct against LinkedIn and wrong against a frozen capture, where the page
#: cannot change and the fifteenth read is guaranteed to equal the first.
#: MEASURED 2026-09-05 -- ``tests/test_verification_that_could_not_read.py``
#: spent 60.97 s of its 74 s inside ``page.wait_for_timeout``, over 60 calls
#: across four tests, every one of them pacing a page that was already final.
#:
#: SPLIT IN TWO ON PURPOSE. The COUNT is the safety property -- fifteen
#: independent looks before the gate gives up -- and a test over a static page
#: must keep all fifteen. The INTERVAL is pacing for a live browser and means
#: nothing to a document that cannot change, so that is the one a test pushes
#: down. Collapsing them into a single "timeout" would have made the cheap
#: half unreachable without also weakening the half that matters.
APPLY_MODAL_POLLS = 15
APPLY_MODAL_POLL_MS = 1_000


#: The accessible-name PREFIX the unfollow control wears. A prefix rather than
#: an exact label because LinkedIn writes the Page's own name into it, which is
#: the same property that makes it the best anchor in this package and an
#: unusable dictionary key.
UNFOLLOW_ANCHOR_PREFIX = "Click to stop following "

#: THE CONFIRMATION AN UNFOLLOW MAY RAISE (2026-10-10, the live lane's session
#: 7). ONE press on a followed Page's row control, through this tool, left the
#: row reading ``following`` on the fresh reload: ``performed`` false. Two
#: causes fit and nothing measured either -- a confirmation LinkedIn drew and
#: nothing pressed, or a press on a control that was not yet ready -- so the
#: gate below MEASURES which on every press, and acts only on the first.
#:
#: The dialog a confirmation is drawn in, by element and role only.
UNFOLLOW_CONFIRM_DIALOG: str = ':is(dialog[open], [role="dialog"], [role="alertdialog"])'

#: The confirm control's accessible names this gate may press: a CLOSED
#: vocabulary of ONE word, LinkedIn's own word for the inverse action. A
#: confirmation whose control wears any other name is reported by shape and
#: not pressed: pressing a guessed word is how a confirm becomes a cancel.
UNFOLLOW_CONFIRM_NAMES: tuple[str, ...] = ("Unfollow",)

#: How long, after the press, a confirmation is given to be drawn: a LIVENESS
#: BOUND that decides nothing -- the reading at its end decides.
UNFOLLOW_CONFIRM_POLLS = 15
UNFOLLOW_CONFIRM_POLL_MS = 200


async def _unfollow_confirm_gate(page: Any, target: str) -> dict[str, Any]:
    """After the unfollow press, before anything navigates: did the press raise
    a confirmation, and may its confirm control be pressed? Never raises.

    Polls, bounded, until a confirmation dialog is drawn or the row's own
    inverse-action control is gone (the press took effect in place, as the
    capture of 2026-08-24 assumed). Counts and closed words only; a button
    whose name is not a confirm word is reported SHAPED, never quoted.

        proceed             True only when exactly one confirmation dialog is
                            drawn and exactly one button in it is named,
                            exactly, a word of :data:`UNFOLLOW_CONFIRM_NAMES`
        selector            that button, inside the dialog, when it may be
                            pressed -- through the same click call site
        dialogs             confirmation dialogs drawn at the last poll
        confirm_controls    buttons in them named a confirm word
        other_buttons       buttons in them named anything else
        other_button_names  those names, shaped by :func:`_label_shape`
        row_control         'still_following' while the row's control still
                            wears the inverse-action prefix; 'gone' when it
                            does not; None when unread
        polls               polls taken
        code                None on proceed; else 'no_dialog_drawn',
                            'dialogs_not_one', 'confirm_not_exactly_one' or
                            'unreadable'
        error               an exception's TYPE if the reading failed
    """
    out: dict[str, Any] = {
        "proceed": False,
        "selector": "",
        "dialogs": 0,
        "confirm_controls": 0,
        "other_buttons": 0,
        "other_button_names": [],
        "row_control": None,
        "polls": 0,
        "code": None,
        "why": "",
        "error": None,
    }
    try:
        dialogs = page.locator("css=" + UNFOLLOW_CONFIRM_DIALOG)
        row = page.locator(dom.unfollow_control_selector(target))
        for poll in range(1, UNFOLLOW_CONFIRM_POLLS + 1):
            out["polls"] = poll
            out["dialogs"] = coerce.as_count(await dialogs.count())
            if out["dialogs"] or coerce.as_count(await row.count()) == 0:
                break
            await page.wait_for_timeout(UNFOLLOW_CONFIRM_POLL_MS)
        out["row_control"] = (
            "still_following" if coerce.as_count(await row.count()) == 1 else "gone"
        )
        if out["dialogs"] == 0:
            out["code"] = "no_dialog_drawn"
            out["why"] = (
                "no confirmation was drawn after the press; the row's control "
                + (
                    "still wears the inverse-action prefix, so the press drew "
                    "nothing at all -- a control that was not yet ready fits."
                    if out["row_control"] == "still_following"
                    else "no longer wears the inverse-action prefix."
                )
                + " Nothing further is pressed; the reload decides."
            )
            return out
        if out["dialogs"] != 1:
            out["code"] = "dialogs_not_one"
            out["why"] = (
                f"{out['dialogs']} confirmation dialogs were drawn, where one is "
                "required; pressing inside one of several would be choosing by "
                "position. Nothing further is pressed."
            )
            return out
        dialog = dialogs.first
        named = {
            word: coerce.as_count(
                await dialog.get_by_role("button", name=word, exact=True).count()
            )
            for word in UNFOLLOW_CONFIRM_NAMES
        }
        buttons = dialog.get_by_role("button")
        total = coerce.as_count(await buttons.count())
        out["confirm_controls"] = sum(named.values())
        out["other_buttons"] = max(0, total - out["confirm_controls"])
        others: list[str] = []
        for index in range(min(total, 8)):
            name = str(await buttons.nth(index).get_attribute("aria-label") or "").strip()
            if not name:
                name = str(await buttons.nth(index).inner_text() or "").strip()
            if name not in UNFOLLOW_CONFIRM_NAMES:
                others.append(_label_shape(name))
        out["other_button_names"] = others
        if out["confirm_controls"] != 1:
            out["code"] = "confirm_not_exactly_one"
            out["why"] = (
                f"the confirmation draws {out['confirm_controls']} buttons named "
                f"{list(UNFOLLOW_CONFIRM_NAMES)!r}, where exactly one is required, "
                f"and {out['other_buttons']} others. Nothing in it is pressed."
            )
            return out
        word = next(w for w, n in named.items() if n == 1)
        out["proceed"] = True
        out["selector"] = (
            "css=" + UNFOLLOW_CONFIRM_DIALOG + ' >> role=button[name="' + word + '"s]'
        )
        out["why"] = (
            "the press drew exactly one confirmation, and exactly one button in "
            f"it is named {word!r}: it is pressed, through the same click call "
            "site, and the reload decides."
        )
    except Exception as exc:  # noqa: BLE001 - the TYPE is the whole report
        out["error"] = type(exc).__name__
        out["code"] = out["code"] or "unreadable"
        out["proceed"] = False
        out["selector"] = ""
        out["why"] = "the confirmation could not be read; nothing further is pressed."
    return out


def destination_of(spec: WriteSpec, target: str) -> str:
    """The VALUE half of a two-part target, or ``""``.

    A composite target is ``"<subject> :: <value>"`` and the value is the
    destination a multi-state action moves to -- the setting's new value, the
    field's new content. Split here rather than in three call sites, because
    the separator is what binds a token to what the preview showed and a
    second spelling of the split is a second way to disagree with it.
    """
    if spec.target_kind not in _COMPOSITE_TARGET_KINDS:
        return ""
    _first, second = _COMPOSITE_TARGET_KINDS[spec.target_kind]
    if not second:
        return ""
    parts = str(target).split(TARGET_JOIN)
    return parts[1] if len(parts) == 2 else ""


def valid_from(spec: WriteSpec, state: str, target: str) -> tuple[bool, str]:
    """Is ``state`` a state this action may be performed FROM? And why not.

    TWO SHAPES, because the specs have two and collapsing them made one of
    them unperformable. A BINARY TOGGLE is valid from exactly one named
    state, and ``perform``'s gate 5 has always compared against
    ``spec.from_state`` directly. A MULTI-STATE action has ``from_state`` of
    ``None`` -- there is no single origin -- so that same comparison refuses
    EVERY real reading it could ever take, which is not a gate refusing
    something, it is a gate that cannot pass.

    For a multi-state action the question is the one ``_direction`` already
    asks at preview: is the live state one this server has seen LinkedIn
    render, and is it something OTHER than where we are going. Asked again
    here because gate 5's whole job is that the reading at click time is the
    one that counts -- the preview's reading is up to two minutes old, and on
    a setting he may have changed in another tab in between.
    """
    # THE CLICK-TIME STATE, WHICH IS NOT ALWAYS THE PREVIEW'S. See
    # ``WriteSpec.click_from_state``: this is the ONLY reader of that field,
    # and it defaults to ``from_state`` so the ten actions whose two readings
    # coincide are unchanged. What the field buys is that the coincidence is
    # now RULED rather than relied on.
    if spec.action == "set_admitted_setting":
        # THE CLICK-TIME READING AGAINST ITS OWN CONTROL (lane S, 2026-10-10),
        # the question ``_direction`` asked at preview: one of the control's
        # values, and not already the destination.
        try:
            _admitted, control, destination = settings_writer.resolve_target(
                target, TARGET_JOIN
            )
        except WriteAttemptError:
            # A REASON THIS PACKAGE COMPOSES, never the exception's text (the
            # receipt rule ``tests/test_a_write_receipt_carries_no_library_
            # message.py`` holds for every return of this module).
            return False, (
                "this grant's target no longer names an admitted settings page, "
                "control and value, so there is nothing to move from."
            )
        if state not in control.values:
            return False, (
                f"the control on the page reads {state!r}, which is not one of "
                f"its values {list(control.values)}; a state that cannot be "
                "named cannot be moved from."
            )
        if state == destination:
            return False, (
                f"the setting already reads {state!r}, which is where this grant "
                "was going. Nothing to change -- and this reading is fresher than "
                "the preview's, so it may have been changed elsewhere since."
            )
        return True, ""
    wanted_here = spec.click_from_state or spec.from_state
    if wanted_here is not None:
        if state == wanted_here or state in spec.also_from_states:
            return True, ""
        return False, (
            f"{spec.action!r} is valid only from {wanted_here!r} at click time "
            f"and the control on the page reads {state!r}."
        )
    destination = destination_of(spec, target)
    if not destination:
        return False, (
            f"{spec.action!r} has more than two states and this grant names "
            "no destination, so there is no direction to move in."
        )
    if state.strip().casefold() not in spec.audiences:
        return False, (
            f"the control on the page reads {state!r}, which is not a state "
            f"this server has seen LinkedIn render. The known ones are "
            f"{sorted(spec.audiences)}, and a state that cannot be named "
            "cannot be moved from."
        )
    if state.strip().casefold() == destination.strip().casefold():
        return False, (
            f"the setting already reads {state!r}, which is where this grant "
            "was going. Nothing to change -- and this reading is fresher than "
            "the preview's, so it may have been changed elsewhere since."
        )
    return True, ""


def anchor_label_for(
    spec: WriteSpec, target: Optional[str] = None
) -> Optional[str]:
    """The label the control must be wearing before this action may click it.

    Derived from :data:`shape.SAVE_LABELS` rather than written down twice, and
    that indirection did exactly what it was built to do. The table maps a
    measured accessible name to the state it means; this reads it backwards,
    from the state an action is valid FROM to the name it would have to see.

        save_job    valid from ``not_saved`` -> "Save the job"    (MEASURED)
        unsave_job  valid from ``saved``     -> "Unsave the job"  (MEASURED)

    THE SECOND ROW ARRIVED ON 2026-08-30 AND NO CODE CHANGED. This docstring
    used to read "unsave_job valid from saved -> nothing (NEVER SEEN)" and
    promised that adding the observed label would give unsave its anchor
    WITHOUT A CODE EDIT. That is what happened: one row in ``shape.SAVE_LABELS``
    plus its mirror in ``dom.SAVE_LABELS_SEEN``, and this function started
    returning a real label. The indirection is left exactly as it was, because
    the same property applies to the next state nobody has photographed.

    It returns ``None`` when the table maps nothing to ``spec.from_state``, and
    :func:`perform` refuses on that -- still the correct behaviour, and still
    not a limitation to be worked around by picking a plausible string.

    TWO FAMILIES, AND THE DIFFERENCE IS STATED RATHER THAN FLATTENED. The
    save pair is anchored on an EXACT accessible name. ``unfollow_company``
    is anchored on a PREFIX, because LinkedIn writes the Page's own name into
    the label -- ``Click to stop following <Page>``. That is what makes it the
    strongest anchor in this package (the control states its own inverse
    action) and simultaneously unusable as a table key, so it does not live in
    a table. The row is pinned separately, by company id; see
    ``dom.unfollow_control_selector``.
    """
    if spec.action in ai_generation_write.ACTIONS:
        # AN AI GENERATION AIMS AT ITS FEATURE BY LINKEDIN'S OWN WORD (lane
        # build31) -- the label the preview reads drawn ('Show match details',
        # 'Enhance profile') -- and PRESSES NOTHING: ``perform`` hands it to
        # ``ai_generation_write.fire`` before any control is read, and the act
        # is the load of its composed address.
        return ai_generation_write.FEATURE_LABELS[ai_generation_write.ACTION_FEATURES[spec.action]]
    if spec.action == "comment_on_item":
        # THE EDITOR, and there is no submit to name. Unlike publish_post,
        # whose submit is drawn from the start, this action's submit does not
        # exist until the fill lands -- _comment_submit_gate finds it by
        # ARRIVAL afterwards, or refuses.
        return dom.COMMENT_EDITOR_LABEL

    if spec.action == "publish_post":
        # THE EDITOR, NOT THE SUBMIT, and that is the whole difference a
        # typing action makes to this function. For a click action the anchor
        # names the control that will be PRESSED. For a typing action it names
        # the control that will be FILLED -- the submit is not addressed here
        # at all, because it is not addressable until there is something to
        # submit. _publish_submit_gate finds it after the fill, or refuses.
        return dom.POST_EDITOR_LABEL

    if spec.action == "send_invitation":
        # THE SUFFIX, NOT A NAME, and this is the one anchor in the package
        # that is deliberately PARTIAL. LinkedIn labels these controls with
        # another person's name plus " to connect". The name half is a third
        # party's identity and this server does not read it; the suffix half
        # is the part that establishes the control is an invitation, and it is
        # the only part an anchor needs.
        return dom.INVITE_CONTROL_SUFFIX

    if spec.action == "connect_from_profile":
        # THE SAME SUFFIX (2026-09-27). The whole label -- ``Invite <owner> to
        # connect`` -- is compared inside the page against the profile's own
        # owner; what an anchor names here is the part that makes the control
        # an invitation.
        return dom.INVITE_CONTROL_SUFFIX

    if spec.action == "message_from_profile":
        # THE PREFIX, measured on all 18 Message controls captured
        # (2026-09-27). The name half is compared inside the page.
        return dom.MESSAGE_CONTROL_PREFIX

    if spec.action == "react_to_item":
        # THE OFF LABEL, MEASURED ON THREE SURFACES -- the feed, his profile,
        # and the item permalink itself. LinkedIn writes the toggle state into
        # the accessible name, which makes this the most self-describing
        # anchor in the package: the control says which state it is in.
        #
        # THE ON LABEL WAS MEASURED 2026-09-04 -- 'Reaction button state:
        # Like' -- and this comment said it had never been seen until
        # 2026-09-05. It changes nothing HERE: the anchor is the state this
        # action is valid FROM, so what it may press is still the OFF control
        # and only that. What the ON name buys is an aimable inverse, which no
        # spec in this package declares; see `reversible_by`.
        #
        # A SECOND ON NAME, 2026-09-23/24: "Unreact Like", on his own liked
        # post's permalink, in a label family the state prefix does not match.
        # It changes nothing here either -- the anchor stays the MEASURED OFF
        # label, and the unmeasured "React" OFF form is never aimed at -- but
        # the direction reads and the verification now recognise it
        # (dom.reaction_toggle_state), where they used to read it as no
        # control at all.
        return dom.REACTION_OFF_LABEL

    if spec.action == "withdraw_reaction":
        # THE INVERSE'S ANCHOR (lane NP, 2026-10-10): an ON name MEASURED on an
        # item's own permalink. The press aims at whichever of the two measured
        # ON names the one toggle wears (``_live_control``); this names the
        # permalink-measured one, which is what perform needs to know an
        # anchor exists at all.
        return dom.REACTION_UNREACT_PREFIX + "Like"

    if spec.action == "update_setting":
        # THE ANCHOR IS PER-CALL, WHICH NO OTHER ACTION'S IS, and that is why
        # this function grew a ``target`` parameter rather than a table entry.
        # The control to be clicked is the one named for the DESTINATION --
        # click ``Always on`` to get Always on -- so the label cannot be
        # derived from the spec alone the way ``Save the job`` can.
        #
        # IT IS STILL NOT A CALLER'S STRING. The destination came through
        # ``_target_for``, is bound into the grant the operator confirmed, and
        # is checked HERE against the closed set of three states this server
        # has actually seen rendered. Anything else returns None and
        # ``perform`` refuses rather than building a selector from it.
        destination = destination_of(spec, str(target or ""))
        for known in DARK_MODE_STATES:
            if destination.strip().casefold() == known.casefold():
                return known
        return None
    if spec.action == "set_admitted_setting":
        # THE CANONICAL DESTINATION, per call (lane S, 2026-10-10): the value
        # the admitted control will read once the press lands, in the
        # control's own spelling -- which is also what ``perform`` compares
        # the verification against. ``None`` when the target does not resolve,
        # and ``perform`` refuses on that.
        try:
            return settings_writer.resolve_target(str(target or ""), TARGET_JOIN)[2]
        except WriteAttemptError:
            return None
    if spec.action == "send_attachment":
        # LANE U: THE LABEL OF THE BUTTON THE FILE'S INPUT SHARES ITS WRAPPER
        # WITH -- 'Attach an image ...' for an image, 'Attach a file ...' for
        # anything else -- chosen by the family read from the file's own
        # bytes. A file that cannot be read has no anchor, and ``perform``
        # refuses on that.
        if not target:
            return None
        try:
            family = attachments.read_once(_file_component_of(spec, target)).family
        except WriteAttemptError:
            return None
        return attachments.input_for(family)[0]
    if spec.action == "send_reply":
        # THE REPLY EDITOR, the control that will be FILLED -- the same
        # distinction every typing action's arm makes. Send is reached only
        # through ``threads.reply_send_gate``, after the words have landed.
        # MEASURED: ``div.msg-form__contenteditable`` named 'Write a message'
        # plus U+2026, on the composer's form (the conversation footer's own
        # component); the selector ``_live_control`` builds is scoped to it.
        return threads.REPLY_EDITOR_LABEL
    if spec.action == "update_profile_field":
        # THE FIELD NAME, PER CALL, and this arm was MISSING when the action
        # shipped in a540461 on 2026-09-02. Its absence was not a subtlety and
        # it is the second time this exact function has had it:
        #
        #     'update_profile_field' has no measured anchor and will not be
        #     performed. ... anchor_label_for has no branch for it ...
        #     NAVIGATIONS ATTEMPTED: []
        #
        # Zero. It raised at ``perform``'s FIRST guard -- before the write
        # door, before the navigation, before any control was read -- while
        # ``grant_is_possible`` still returned True, so ``mint`` handed out a
        # live confirm token, he read a real preview off a real read of his
        # profile, he confirmed, and the second call died. A capability that
        # asks for authorisation and then refuses is worse than one that
        # refuses, because it spends his judgement rather than his time.
        #
        # SEE THE COMMENT ON THE apply_job ARM BELOW. It records the identical
        # defect, in this function, on 2026-08-26 -- "registered, listed in
        # PERFORMABLE, and reported by server_info as performable and
        # irreversible -- and could not run". Seven days apart, and the prose
        # naming the first was on screen when the second was written. That is
        # why ``tests/test_a_performable_action_can_reach_its_control.py``
        # exists and why it fans out over PERFORMABLE rather than listing
        # actions: a comment describing a defect does not prevent its
        # recurrence in the function it is written in.
        #
        # IT IS NOT CHECKED AGAINST A TABLE, and ``update_setting``'s is, and
        # that difference is a fact about the two surfaces rather than a
        # relaxation. Dark mode has THREE STATES THIS SERVER HAS SEEN
        # RENDERED, so a closed set exists to check a destination against. The
        # editor's field list is whatever that container draws today -- the
        # "six approved fields" is prose in a comment, not a measured
        # constant -- and ``_live_control`` checks this name against THE LIVE
        # CONTROL LIST, requiring exactly one match, on the very page the
        # write will act on. That is strictly stronger than any table written
        # at spec time, and it is taken at the moment that counts.
        #
        # AND IT DISCLOSES NOTHING NEW. The field name is already in the
        # grant, already in the canonical target ``consume`` binds the token
        # to, and already printed in the preview he confirms.
        field, _, _ = str(target or "").partition(TARGET_JOIN)
        return field.strip() or None
    if spec.action == "mark_company_interest":
        # THE OFF LABEL, EXACT, measured on three tracked posting captures. The
        # control's name carries no company; identity comes from the card it
        # sits in, checked at preview and again at click time.
        return company_interest.OFF_LABEL
    if spec.action in ("set_similar_jobs_alert", "unset_similar_jobs_alert"):
        # A PREFIX, as the Page follow's: LinkedIn writes the posting's title
        # into the switch's label. The switch is found by that prefix INSIDE
        # its one block, in the page; the title never reaches this process.
        return dom.JOB_ALERT_HEADING_PREFIX
    if spec.action in search_alert_switch.ACTIONS:
        # THE SWITCH'S OWN CAPTION, exact, MEASURED on session 11's raw page and
        # by keyed shape on both of session 12's AI loads (lane jobs7, J 31's
        # AI arm; the classic arm's word ``search_alert_switch.WORD`` was lane
        # build-jmn26's). The switch's accessible name is its label, which no
        # candidate matched and this server never reads, so the switch is found
        # STRUCTURALLY -- the page's one input switch inside the keyed toggle --
        # and the reader requires this caption beside it before it reads any
        # state. The reader holds the classic arm's word to the classic toggle.
        return search_alert_switch.CAPTION
    if spec.action == "send_recommendations_feedback":
        # THE BUTTON'S OWN WORDS, exact, MEASURED by keyed shape on session 8's
        # recommended jobs (lane build-jobs2, J 163), chosen by his answer from
        # the module's closed table.
        return job_feedback.ANSWERS.get(str(target or "").strip())
    if spec.action == "withdraw_from_group":
        # THE ITEM THAT PERFORMS THE LEAVE, exact, measured on all five
        # membership rows' menus. The FIRST press is the row's disclosure, and
        # it is aimed STRUCTURALLY -- by the row carrying the numeric id --
        # never by its label, which carries the group's name.
        return group_leave.LEAVE_LABEL
    if spec.action in invitation_acts.ACTIONS:
        # THE CONTROL'S WHOLE VISIBLE WORD, exact -- 'Accept', 'Ignore' or
        # 'Withdraw' -- verified by keyed shape on live session 11's two tabs
        # (lane build-net2, 2026-11-26). The control is aimed STRUCTURALLY, by
        # the row whose member links name the profile he gave; its aria-label
        # carries the member's name and is never read.
        return invitation_acts.CONTROL[spec.action][1]
    if spec.action == "mark_not_interested":
        # THE ITEM THAT MARKS IT, exact, LinkedIn's whole word in the item's
        # own menu, verified by keyed shape (lane build-net2, N 154). The
        # FIRST press is the menu's trigger, aimed by LinkedIn's fixed
        # prefix; the rest of its label names the author and is never read.
        return feed_curation.NOT_INTERESTED
    if spec.action == "save_post":
        # THE ITEM THAT SAVES IT, exact, LinkedIn's whole word in the item's
        # own menu, verbatim on every captured permalink menu (lane msg7,
        # M C36). The FIRST press is the menu's trigger, aimed by LinkedIn's
        # fixed prefix; the rest of its label names the author, never read.
        return feed_save.SAVE
    if spec.action == "unsave_post":
        # THE ITEM THAT UNSAVES IT, exact, LinkedIn's whole word in a saved
        # item's own menu -- DERIVED, never captured (lane deletes33's Round
        # T, M C37). The FIRST press is the menu's trigger, aimed by LinkedIn's
        # fixed prefix; the item is pressed only if the owned menu draws it.
        return feed_unsave.UNSAVE
    if spec.action == "mark_not_interested_and_undo":
        # THE ITEM THAT HIDES IT, exact, as mark_not_interested's (lane
        # deletes33's Round T). Its undo, the third press, is DERIVED and
        # appended only by ``feed_hide_undo.undo_gate``.
        return feed_hide_undo.NOT_INTERESTED
    if spec.action in conversation_menu.ACTIONS:
        # THE ITEM'S OWN WORD, exact (lane build-msg2): 'Mute', 'Mark as
        # unread', 'Archive' and 'Delete conversation' are MEASURED on live
        # session 11's open menu; 'Unmute' is DERIVED. The FIRST press is the
        # active row's trigger, aimed STRUCTURALLY; the item is pressed only
        # after ``conversation_menu.menu_item_gate`` re-reads this word.
        return conversation_menu.act_for(spec.action).word
    if spec.action in GROUP_COMPOSER_ACTIONS:
        # THE TRIGGER'S OWN WORDS, exact (lane build-msg2): 'Start a public
        # post', MEASURED by keyed shape on live session 11's group page. The
        # editor and Post are reached only through their gates afterwards.
        return group_composer.TRIGGER_WORDS
    if spec.action == "follow_company_page":
        # A PREFIX, like the unfollow's, and for the same reason: LinkedIn
        # writes the Page's own name into the label, which makes it a strong
        # anchor and an unusable table key. The rest of the name is checked
        # against the Page's own heading on the page itself, at preview and
        # again at click time -- see ``company_page_follow_verdict``.
        return dom.COMPANY_PAGE_FOLLOW_PREFIX
    if spec.action == "unfollow_company":
        return UNFOLLOW_ANCHOR_PREFIX
    if spec.action == "follow_company":
        # READ BACKWARDS OUT OF ``shape.FOLLOW_LABELS``, exactly as the save
        # pair is read backwards out of ``shape.SAVE_LABELS``, rather than the
        # string "Follow" being written here a third time. The table maps a
        # measured accessible name to the state it means; this asks it which
        # name the state this action is valid FROM would be wearing.
        #
        # Unlike the save pair, BOTH halves of this table have been measured
        # -- ``Follow`` and ``Following``, on a live posting from a company he
        # already follows -- so there is no missing state here and no refusal
        # waiting on a capture.
        for label, state in shape.FOLLOW_LABELS.items():
            if state == spec.from_state:
                return label
        return None
    if spec.action == "apply_job":
        # ADDED 2026-08-26, and its absence was not a subtlety: apply fell
        # through to the SAVE_LABELS lookup below, matched nothing, and
        # perform refused every apply with a sentence about the save
        # control's unphotographed ON state. The action was registered,
        # listed in PERFORMABLE, and reported by server_info as performable
        # and irreversible -- and could not run.
        #
        # The apply control's accessible name is a PREFIX because LinkedIn
        # writes the posting's title and employer into it. Measured, not
        # guessed: shape.LINKEDIN_APPLY_PREFIX is the same constant
        # dom.APPLY_CONTROL and shape.apply_route are built from, so the
        # anchor, the classifier and the selector cannot drift apart.
        return shape.LINKEDIN_APPLY_PREFIX
    for label, state in shape.SAVE_LABELS.items():
        if state == spec.from_state:
            return label
    return None


#: WHY EACH OF THE SEVEN IS SANCTIONED AND STILL WILL NOT RUN, in the words a
#: caller meets when it refuses. Added 2026-08-30, when the seven capabilities
#: the operator asked for were BUILT -- built as specs behind the existing
#: gate, with a live read each, and none of them performable.
#:
#: EVERY ENTRY ENDS WITH THE ONE MEASUREMENT THAT WOULD LIFT IT. That is the
#: format rather than a preference: a refusal that does not name its own fix is
#: indistinguishable from a refusal nobody intends to lift, and this package
#: has now twice found a stale "cannot" sitting beside a capability that could.
#:
#: TWO SHAPES OF BLOCKER APPEAR BELOW AND THEY ARE NOT THE SAME, so neither is
#: allowed to stand in for the other:
#:
#:   NO CONTROL     -- the thing that would be clicked has never been observed.
#:                     A capture lifts it.
#:   NO SURFACE     -- the address the action would act on is refused by
#:                     ``readonly._FORBIDDEN_URL_SUBSTRINGS``, which is checked
#:                     before the allowlist and is NOT shortened for a write.
#:                     Only a deliberate boundary ruling lifts it, and this
#:                     wave did not take one.
_NINE_REFUSALS: dict[str, str] = {
    # ``"publish_post"`` LEFT THIS TABLE ON 2026-09-01. Its refusal named two
    # blockers and BOTH were real; they resolved differently.
    #
    # TYPING was a permission, and the operator granted it -- one page.fill,
    # one drain point, text taken from the grant and never composed here.
    #
    # THE VERIFICATION did not close and was RULED ON. The activity rail is
    # still intermittent and this action still cannot confirm itself; the
    # difference is that the gate now DECLARES that in three parts instead of
    # refusing over it. The declaration also records the thing that would have
    # fixed it and does not exist: a scheduled-posts surface, measured absent
    # on a settle-confirmed composer render the same day.
    # ``"comment_on_item"`` LEFT THIS TABLE ON 2026-09-01, and it is the only
    # action that left while one of its blockers was still OPEN AND NOT RULED
    # ON. Typing was granted and the verification was declared -- but the
    # SUBMIT CONTROL is still unobserved, and no ruling can measure a control.
    # What changed is that the gate now finds it by ARRIVAL after the fill,
    # and REFUSES WITH THE OBSERVATION when it cannot. Shipping a gate that
    # expects to refuse is only honest because the refusal is what produces
    # the missing measurement.
    # ``"update_profile_field"`` LEFT THIS TABLE ON 2026-09-02 by SHIPPING,
    # which is the only way anything is meant to leave it. Its refusal named
    # two blockers and both were real; both were BUILT AWAY rather than ruled
    # around or measured away. The url boundary became an exact-url exemption
    # for one address, and "no field inside any editor has ever been observed"
    # stopped being true when the editor's controls and their values became
    # readable.
    #
    # The three items that refusal listed as remaining -- a select_option
    # sanction, an empty-into-required refusal, and a restore path -- were
    # built WITH the call site rather than before it, which is why they are no
    # longer validators nothing calls.
    # ``"update_setting"`` WAS HERE UNTIL 2026-08-31 AND IS GONE BECAUSE THE
    # ACTION SHIPS. It is removed rather than reworded, on this function's own
    # standing rule: ``_refuse_unperformable`` is for actions that are
    # sanctioned and NOT performed, and ``follow_company`` and ``apply_job``
    # were each removed from it on the day they entered PERFORMABLE. Text left
    # behind for a shipped action is unreachable AND false, which is the pair
    # this package has twice paid for.
    #
    # WHAT IT SAID AND WHY THAT STOPPED BEING TRUE, kept because the entry was
    # specific and whoever comes looking for it deserves the answer rather
    # than a silence. It said: this action holds NO url_template, so
    # writes.mint refuses it a grant AT ISSUE and no confirm_token can exist
    # for it, for anyone; performing it would need a measured write surface
    # AND a new entry in SANCTIONED_MUTATIONS.
    #
    # THE FIRST HALF WAS TRUE AND IS NOW CLOSED: it holds a url_template, on a
    # surface measured six times across two days and three builds.
    #
    # THE SECOND HALF WAS WRONG, and the error is worth carrying because it
    # shaped a whole wave's conclusions. A NEW ENTRY IN SANCTIONED_MUTATIONS
    # WAS NEVER REQUIRED. That list is keyed by (path, function, kind) and
    # already carries ``("linkedin_server/writes.py", "perform", "click")``,
    # so ``perform`` may click any control it can NAME -- what the list
    # refuses is a click somewhere else, or a mutation of another KIND. The
    # sentence read a permission scoped to a CALL SITE as though it were
    # scoped to an ACTION. The audit that quoted it concluded that none of the
    # seven capabilities could have been lifted by any measurement or ruling
    # reachable from here; for this one, and for the two beside it that also
    # need only a click, that was false.
    #
    # WHAT THE LIST DOES STILL REFUSE, and it is the real blocker for four of
    # the remaining seven: ``fill``, ``type``, ``press`` and ``keyboard`` are
    # all on ``readonly._MUTATION_CALL_PATTERNS`` and NONE of them is on
    # ``SANCTIONED_MUTATIONS`` for any function in this package. So an action
    # that has to TYPE something -- publish_post, comment_on_item,
    # update_profile_field, send_message -- needs a mutation CLASS sanctioned,
    # which is a different and larger decision than a url.
    # ``"send_invitation"`` LEFT THIS TABLE ON 2026-09-01, and its two
    # blockers resolved in two different ways worth telling apart.
    #
    # THE AIM CLOSED. It refused because the label is another person's NAME,
    # which this server will not read, so the measurable suffix selected all
    # nine controls. ``aim_invitation`` then resolved HIS OWN needle to exactly
    # one control, with the comparison run inside the page, and refused two
    # matches rather than shortlisting them. SINCE 2026-09-27 the aim is the
    # person's profile LINK, compared against each rail card's own link --
    # still in the page, still exactly one or refuse -- and no name is
    # compared at all (lane L5, the orchestrator's order of 23:36).
    #
    # THE VERIFICATION DID NOT CLOSE. It was RULED ON instead: nothing this
    # server may read can confirm a sent invitation, and that is now a
    # declaration the gate prints -- ``unverifiable`` on the spec, naming the
    # Sent Invitations manager, both reasons it is unreachable, and what he
    # must do himself -- rather than a reason to refuse.
    # ``"send_message"`` LEFT THIS TABLE ON 2026-09-02 BY SHIPPING, which is
    # the only way anything is meant to leave it, and it left with one of its
    # three blockers still open -- the same terms comment_on_item shipped on.
    #
    # TYPING was solved on 2026-09-01 and this entry already said so.
    #
    # THE COST was measured and stays UNMEASURABLE: no countable InMail
    # balance exists on either surface this server MAY read -- the composer's
    # `InMail` is a conversation FILTER PILL with aria-checked=false, and
    # /premium/my-premium/ carries no numeric balance of any kind. The gate
    # now DISCLOSES that instead of refusing over it.
    #
    # THE VERIFICATION did not close and was RULED ON, exactly as this entry
    # predicted: nothing can prove a send happened, so the spec names
    # not_performed_state and the action reports NOT SENT or UNKNOWN and never
    # SENT.
    #
    # WHAT THIS ENTRY NEVER NAMED, AND IT IS THE ONE THAT SHAPED THE BUILD:
    # THE RECIPIENT. It listed a surface, a cost and a verification and said
    # nothing about how a message gets ADDRESSED. The recipient control is a
    # typeahead nobody has typed into, and "Send became enabled" is not an
    # aiming fact. That is why the shipped gate requires a committed recipient
    # whose name carries his own needle rather than a count, and why the
    # action ships expecting to refuse.
    #
    # LANE BUILDS-26, 2026-11-24: THE TABLE REFILLS, by the route its own
    # paragraphs name -- a SANCTIONED action that cannot perform, registered
    # first. Each entry names what was measured and what would lift it.
    "set_tracker_stage": (
        "set_tracker_stage is sanctioned and cannot be performed: the control "
        "it would press has never been captured. MEASURED on "
        "tests/fixtures/jobs_tracker_row.html, the one populated tracker "
        "capture in this repository (its own links address "
        "/jobs-tracker/?stage=draft): the row is drawn twice, and each copy "
        "draws exactly 1 control named 'Overflow menu', aria-expanded false, "
        "then an EMPTY item slot -- 0 menu items are in the document while the "
        "menu is closed, so neither whether a stage move exists nor its name "
        "has ever been read. WHAT WOULD LIFT IT: a capture of one saved row's "
        "OPENED overflow menu on /jobs-tracker/?stage=saved, its items read "
        "and none pressed; then a reader requiring exactly one visible item "
        "naming the destination inside that row, and a verification reading "
        "the destination tab -- the interview and archived tabs are not "
        "admitted for reading yet (census J 50, J 51), so a move to either "
        "could not be verified until they are."
    ),
    "endorse_skill": (
        "endorse_skill is sanctioned and cannot be performed: the per-skill "
        "control it would press has never been captured. MEASURED: 0 endorse "
        "controls across the tracked fixture corpus (re-taken 2026-10-26 over "
        "tests/fixtures/), and 0 on his own skills surface and among the 222 "
        "controls read live on his own profile (2026-08-30); the named-person "
        "acts' live third-party skeleton draws no skill card at all. You cannot "
        "endorse yourself, so the control lives only on the named member's own "
        "profile, /in/<segment>/. WHAT WOULD LIFT IT: a capture of that "
        "profile's Skills section inside an endorsement he names -- the "
        "per-skill controls, the label one wears once endorsed, and where the "
        "skill's name sits relative to its control -- of which this preview's "
        "counts are the first reading; then an anchor on the measured label, a "
        "press aimed at the one control naming his skill, and a fresh render "
        "reading the endorsed label. The inverse, withdraw_endorsement, is "
        "armed by the same capture and is aimed first."
    ),
    "withdraw_endorsement": (
        "withdraw_endorsement is sanctioned and cannot be performed: the label "
        "a skill wears once he endorsed it has never been captured -- no "
        "endorsement he gave has been seen on any surface this server holds "
        "(MEASURED: 0 endorse controls across the tracked corpus, and 0 among "
        "his own profile's 222 controls on 2026-08-30). It is endorse_skill's "
        "inverse, on the same profile, /in/<segment>/. WHAT WOULD LIFT IT: the "
        "same capture of the Skills section, on a member he names who carries an "
        "endorsement from him, the endorsed label read without pressing; then "
        "an anchor on that label and a fresh render reading it gone. Under the "
        "round-trip rule this is the half proven first."
    ),
    # LANE BUILD-JOBS2, 2026-11-26 (census J 19, J-19-BUILT-BEHIND-THE-GRANT):
    # refusing until its confirm dialog is captured, as the ruling says.
    "set_recent_job_searches_cleared": (
        "set_recent_job_searches_cleared is sanctioned and cannot be performed: what "
        "its press opens has never been captured. MEASURED on "
        "tests/fixtures/live2/j18_words.html, session 2's jobs home with "
        "LinkedIn's words written by keyed shape: exactly 1 card headed "
        "'Recent job searches', exactly 1 button in it whose own text reads "
        "'Clear', and 6 searches listed under it. Whether the press asks to "
        "confirm, and with what control, has never been read, and the act has "
        "no inverse. WHAT WOULD LIFT IT: the press, ONCE, AT HIS ORDER, with "
        "whatever it opens read and closed on Escape and nothing confirmed "
        "(J-19-BUILT-BEHIND-THE-GRANT: it fires only on his order); then a "
        "reader requiring exactly that dialog's confirm control, and a "
        "verification reading the card after it."
    ),
    # LANE BUILD28, 2026-11-28 (census P M3 and P M1, the orchestrator's order
    # in the lane's brief): refusing until each one's step after the press is
    # captured; the upload's inverse is the delete, proven first.
    "set_resume_deleted": (
        "set_resume_deleted is sanctioned and cannot be performed: what its "
        "press opens has never been captured. MEASURED on "
        "tests/fixtures/live12/c_rj26_3_resume_menu-open_words.html, session "
        "12's load 9: each resume card draws one options trigger, and its menu "
        "draws two items, Delete and Download. What the Delete item opens -- a "
        "confirm dialog, likely, and with what control -- has never been read, "
        "and no capture shows a deleted resume put back. WHAT WOULD LIFT IT: "
        "the press, ONCE, AT HIS ORDER, on a resume he names, with whatever it "
        "opens read and closed on Escape and nothing confirmed; then a reader "
        "requiring exactly that dialog's confirm control, and a verification "
        "reading the card gone."
    ),
    "set_resume_uploaded": (
        "set_resume_uploaded is sanctioned and cannot be performed: what the "
        "page does with a file handed to its input has never been captured, "
        "and its inverse, set_resume_deleted, cannot be performed either -- "
        "the rule is inverse-proven-first. MEASURED on "
        "tests/fixtures/live11/application_settings_words.html: one 'Upload "
        "resume' label bound by for to one file input, and the rule 'DOC, "
        "DOCX, PDF (5MB)'. WHAT WOULD LIFT IT: the delete's capture first; "
        "then the upload, ONCE, AT HIS ORDER, of a file he names from the "
        "declared folder, with what the page draws after it read and nothing "
        "it offers pressed; then a verification reading the new card, and the "
        "delete of that same resume."
    ),
    # LANE DELETES33, 2026-11-29 (the team lead's PHASE2 note): the six deletes
    # his census ask needs, each sanctioned and refusing until its capture
    # lands (CAPTURE_PENDING). None loads a page; see capture_pending_gate.
    "set_post_deleted": (
        "set_post_deleted is sanctioned and cannot be performed: what it would "
        "press has not been captured on the markup LinkedIn serves now. "
        "MEASURED: his own post's control menu was read on the OLD markup on "
        "2026-09-23 and 2026-09-24 -- eight items, 'delete post' and 'edit "
        "post' among them, absent on another member's item -- and his post at "
        "/feed/update/<urn>/ has drawn the NEW markup since live session 11 "
        "(load 30), where its one control-menu trigger was found and could not "
        "be clicked. WHAT WOULD LIFT IT: capture P-1, that menu opened, read "
        "and closed on the new markup; then the act built on it, which may "
        "answer exactly ONE confirmation, and only one delete_confirm "
        "classifies as this delete's (DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM), "
        "refusing anything else before any press; then a receipt by "
        "differential (delete_receipts), a cold review and a GO."
    ),
    "set_comment_deleted": (
        "set_comment_deleted is sanctioned and cannot be performed: what it "
        "would press has not been captured on the markup LinkedIn serves now. "
        "MEASURED: a comment's own menu drew 3 items on 2026-09-04 -- Copy link "
        "to comment, Edit, Delete -- read as prose and kept in no fixture, and "
        "his post on live session 2 (2026-09-28) drew 7 closed comment option "
        "triggers; no comment menu has been opened on the new markup, and a "
        "comment's own id has been read on one page only. WHAT WOULD LIFT IT: "
        "capture K-1 at the item's /feed/update/<urn>/, the comment found by "
        "his author link and its menu read; then the act built on it, which "
        "may answer exactly ONE confirmation delete_confirm classifies as this "
        "delete's, refusing anything else before any press; then a receipt by "
        "differential, a cold review and a GO."
    ),
    "set_scheduled_post_deleted": (
        "set_scheduled_post_deleted is sanctioned and cannot be performed: no "
        "post of his is scheduled, so no row of the scheduled list, and no "
        "control on one, has ever been drawn. MEASURED: the composer's "
        "scheduled list at /preload/sharebox/ was drawn EMPTY on live session "
        "11 (load 25), its headline 'No scheduled posts yet'. WHAT WOULD LIFT "
        "IT: capture S-1 -- ONE test post with item 2's default text, "
        "scheduled 30 or more days out (schedule_window), its row and the "
        "row's delete read -- then the build on that capture, and the post "
        "deleted at least 7 days before it fires."
    ),
    "set_repost_deleted": (
        "set_repost_deleted is sanctioned and cannot be performed: no repost of "
        "his has ever been captured, and whether one exists is unverified on "
        "the new markup. MEASURED: his all-activity list at "
        "/in/me/recent-activity/all/ (live session 2, 2026-09-28) read 0 "
        "activity permalinks, by selectors the new markup no longer carries. "
        "WHAT WOULD LIFT IT: R-0, that list read for a repost-shaped item of "
        "his, and R-2, its menu read with nothing pressed; with no repost of "
        "his, this act and the repost acts stay held."
    ),
    "set_message_deleted": (
        "set_message_deleted is sanctioned and cannot be performed: the menu it "
        "would press has never been opened. MEASURED: the conversation he "
        "named, at /messaging/thread/<id>/ on live session 11 (load 40), draws "
        "2 events of his, each with ONE closed options trigger and an empty "
        "menu container; its Edit and Delete are expected only inside 60 "
        "minutes of sending (help a550661, by its title). WHAT WOULD LIFT IT: "
        "T-1, that menu read on an old message of his, and T-2, on one under 60 "
        "minutes old; then the build, and a fresh test message deleted inside "
        "the window."
    ),
    "set_post_draft_deleted": (
        "set_post_draft_deleted is sanctioned and cannot be performed: no draft "
        "of his exists, so its controls have never been drawn. MEASURED: the "
        "post composer at /preload/sharebox/ opened EMPTY on live sessions 11 "
        "to 13, and 17 candidate draft addresses were refused by the read "
        "boundary on 2026-08-31. WHAT WOULD LIFT IT: capture D-1 -- the "
        "approved default typed, saved as a draft, re-read and deleted in one "
        "sitting, Post and Schedule never pressed -- then the build on what it "
        "read."
    ),
}


def _refuse_unperformable(spec: WriteSpec) -> None:
    """Raise unless this action is one :func:`perform` may execute at all.

    Each refusal names its OWN reason. The generic sentence at the bottom is a
    backstop for a future spec, not the answer for any action that exists
    today: "not performable" is true of all three and explains none of them,
    and three different gaps that print the same sentence teach a reader that
    the sentence carries no information.
    """
    if spec.action in PERFORMABLE:
        return
    if spec.action in _NINE_REFUSALS:
        raise WriteAttemptError(_NINE_REFUSALS[spec.action])
    # follow_company WAS HERE UNTIL 2026-08-30 and is now DEAD as well as
    # superseded -- follow entered PERFORMABLE, so the guard at the top of this
    # function returns before reaching it. Its argument was that THE UNDO
    # CANNOT BE AIMED: a posting names its employer by slug, the unfollow
    # surface addresses rows by numeric id, and nothing resolves one to the
    # other. THAT REMAINS TRUE and was re-measured the day it was removed --
    # linkedin_job_detail on a live posting returned a slug company_url, which
    # settles the cheapest of the two routes the previous audit named. What
    # changed is that the fact belongs on the SPEC, in reversible_by, where the
    # gate reads it out to him before he confirms, rather than here where it
    # decided for him. Removed rather than reworded, because this function is
    # for actions that are sanctioned and NOT performed.
    #
    # apply_job WAS HERE UNTIL 2026-08-26, and it was DEAD as well as false.
    # Dead because apply entered PERFORMABLE and the guard at the top of this
    # function returns before reaching it. False because its two load-bearing
    # sentences had both been overtaken: "THE APPLY FLOW IS NOT MEASURED AT
    # ALL" (it was captured 2026-08-24) and "It has NOT been run" (it was run
    # that same day). Twenty-eight unreachable lines asserting two things that
    # had stopped being true.
    #
    # Removed rather than reworded, because this function is for actions that
    # are sanctioned and NOT performed, and apply is performed. The half that
    # SURVIVES any better capture -- that the off-site route submits on a third
    # party's applicant-tracking system and is none of this server's business
    # -- lives on the spec, in wrong_state_note, where the gate reads it out.
    if spec.action == "set_open_to_work":
        raise WriteAttemptError(
            "set_open_to_work is sanctioned and cannot be performed, and the "
            "ground CHANGED on 2026-09-01 -- it is no longer the absence of a "
            "url. WHAT WAS ALREADY MEASURED, 2026-08-24: its editor is not "
            "addressed by a url at all. 237 distinct urls and 37 payload "
            "paths across five profile captures, zero of which reach it. It "
            "opens as a MODAL from a control on his own profile, and the "
            "single click that would first SHOW that editor is also the first "
            "that could CHANGE it -- the request that click fires is named, "
            "by LinkedIn, saveAndFetchNextStep, and it writes two optimistic "
            "SetState values before the request even leaves. "
            "THE OPERATOR THEN RULED, 2026-09-01, that a click MEASURED to "
            "issue no ServerRequest is by effect a READ -- which is a real "
            "route to a modal, and it is the route this action needed. The "
            "same census nominates the safe first click: a Show details "
            "control whose action list holds one Navigate and NO "
            "ServerRequest. "
            "WHAT REFUSES IT NOW IS THAT THE RULING'S PRECONDITION CANNOT BE "
            "SATISFIED THROUGH THIS TRANSPORT. Those action lists live in the "
            "React flight payload, and the payload is GONE by the time this "
            "server is able to look at the page. Measured live on 2026-09-01, "
            "on a SETTLE-CONFIRMED reading of his profile -- verdict "
            "'consistent', 233 controls expected and 233 read, so the page "
            "had fully arrived: 2 script blocks and 2,146 payload characters, "
            "against 17 blocks and 1,091,238 characters measured "
            "pre-hydration on 2026-08-24. Zero occurrences of every SDUI "
            "action token. Zero needle hits. dom.read_sdui_actions returned "
            "readable=false with error=null -- so the reader RAN and the "
            "payload was ABSENT, which are different diagnoses and this is "
            "the second. "
            "THE DOM CONTROLS ARE ALL STILL THERE -- 'Open to' with "
            "aria-expanded='false', and 'Edit' at count 1. What is gone is "
            "the EVIDENCE ABOUT WHAT THEY DO, and the ruling turns on that "
            "evidence rather than on the controls. A click this server cannot "
            "first measure is not covered by the ruling, and the ruling is "
            "not stretched to cover a control it was not measured for. "
            "WHAT WOULD LIFT IT, and it is HIS decision rather than an "
            "engineering task: the payload exists PRE-HYDRATION. Reaching it "
            "means capturing the document response before the page hydrates, "
            "which is request interception -- 'route' is on "
            "readonly._MUTATION_CALL_PATTERNS -- and that is a materially "
            "LARGER capability than the click this would have authorised: it "
            "lets this server see raw traffic rather than one measured "
            "control. AND IT MAY NOT BE WORTH IT EVEN THEN: the Edit control "
            "still fires saveAndFetchNextStep, so the editor stays behind a "
            "click that saves, and the payload would only settle whether the "
            "AUDIENCE control happens to sit one level shallower. "
            "AND THE OBVIOUS CHEAPER ROUTE WAS CHECKED AND IS FORECLOSED, "
            "recorded here so nobody re-opens it. A plain authenticated HTTP "
            "GET of the profile never hydrates, so it WOULD return the flight "
            "payload intact and restore exactly the measurement this "
            "precondition needs -- with no interception at all. It is "
            "rejected because it is the LARGER change of the two, not the "
            "smaller: 'route' stays inside Playwright, which this server "
            "already is, whereas an HTTP client is a NEW DATA PATH in a "
            "server whose defining property is not having one. pyproject.toml "
            "says so in its own words -- dependencies are exactly "
            "['fastmcp', 'playwright'], and the comment beside them reads "
            "'This server has no HTTP data path at all: every tool drives a "
            "real signed-in Chrome, so an install without playwright is an "
            "install that cannot answer a single call.' Giving a browser-only "
            "server a raw HTTP path to fetch one payload is a louder change "
            "than the interception it would replace. "
            "AND NOTE WHY EVEN THE SAFE CLICK IS UNREACHABLE, which is the "
            "cleanest statement of why this action is stuck: the census rates "
            "steps 1-6 PROVABLY SAFE, and that proof is drawn from the same "
            "flight payload that is absent from a live load. So the safe "
            "first click is blocked by the IDENTICAL missing evidence rather "
            "than by permission. There is nothing to click, because there is "
            "nothing to measure. "
            "This is the one action in the design a current employer can see."
        )
    raise WriteAttemptError(
        f"{spec.action!r} is not performable. The complete performable set is "
        f"{sorted(PERFORMABLE)}, and it is deliberately smaller than the "
        "sanctioned set."
    )


#: Which surface each target kind's write lands on. Named for the auth-wall
#: check's message, which is read by a human at the worst possible moment.
_WRITE_SURFACE: dict[str, str] = {
    "job_id": "job posting",
    "company_id": "followed companies",
    # Added 2026-08-31 with update_setting. It is read by a human at the
    # moment a write hit an auth wall, so "linkedin" -- the default this would
    # otherwise fall back to -- tells him nothing about where to go and look.
    "setting_and_value": "settings",
}

#: THE SAME QUESTION, ANSWERED PER ACTION where two actions share a target
#: kind and land on different surfaces. Consulted before :data:`_WRITE_SURFACE`.
#: Added 2026-09-23 with ``follow_company_page``: it is addressed by a company
#: id, as the unfollow is, and it lands on the Page root rather than on Manage
#: Pages -- so the kind-keyed table would have named the wrong page in the one
#: message he reads when a write meets an auth wall.
_WRITE_SURFACE_FOR_ACTION: dict[str, str] = {
    "follow_company_page": "organisation Page",
    # 2026-09-24. Its target kind is new, so the kind-keyed table has no row
    # for it and would fall back to "linkedin" -- the least useful word in
    # the one message he reads when a write meets an auth wall.
    "send_reply": "messaging thread",
    # LANE U, 2026-10-10: the same conversation page as the reply.
    "send_attachment": "messaging thread",
    # 2026-09-27: the profile of the person he names.
    "connect_from_profile": "the named person's profile",
    "message_from_profile": "the named person's profile",
    # A group id is a kind no other action uses; named per action anyway, so
    # the auth-wall message names the page the click was going to land on.
    "withdraw_from_group": "groups",
    # 2026-11-26 (lane build-net2): the tab each press lands on.
    "accept_invitation_to_connect": "your invitation manager's received tab",
    "ignore_invitation_to_connect": "your invitation manager's received tab",
    "withdraw_invitation": "your invitation manager's Sent tab",
    # 2026-11-26 (lane build-net2, N 154): the item's own permalink.
    "mark_not_interested": "the feed item's own permalink",
    # 2026-11-27 (lane msg7, M C36): the same permalink.
    "save_post": "the feed item's own permalink",
    # 2026-11-30 (lane deletes33's Round T, M C37): the same permalink.
    "unsave_post": "the feed item's own permalink",
    # 2026-11-30 (lane deletes33's Round T, N 154's round trip): the same.
    "mark_not_interested_and_undo": "the feed item's own permalink",
    # 2026-09-27: addressed by a person's link, acting on HIS OWN profile's
    # suggestion rail -- the page the press lands on, not the linked one.
    "send_invitation": "your own profile's suggestion rail",
    # Lane S, 2026-10-10: the admitted settings page the target names.
    "set_admitted_setting": "the admitted settings page",
    # Lane build-msg2, 2026-11-26: the conversation he names, whose own menu
    # the act presses.
    "set_conversation_muted": "messaging thread",
    "unset_conversation_muted": "messaging thread",
    "mark_conversation_unread": "messaging thread",
    "set_conversation_archived": "messaging thread",
    "set_conversation_deleted": "messaging thread",
    # 2026-11-26 (lane build-msg2, census M C64): the group page he names.
    "publish_group_post": "group page",
}


#: WHERE HE GOES TO SETTLE AN OUTCOME THIS SERVER COULD NOT, per action, as
#: ``(url, what to call it in a sentence)``.
#:
#: WHY A TABLE RATHER THAN THE THREE IF/ELSE CHAINS IT REPLACES. Those chains
#: were written when this package performed four actions, all of them about a
#: job or a company Page, and every one of them ended in an ``else`` carrying
#: THE SAVE PAIR'S OWN TEXT. Seven more actions arrived and inherited it
#: silently, because inheriting an ``else`` looks exactly like being handled --
#: which is the same thing ``_verify_after``'s no-catch-all raise exists to
#: stop, one layer further out, in the block that REPORTS the verification
#: rather than in the one that takes it.
#:
#: MEASURED BEFORE IT WAS BUILT, on 2026-09-02, across the five action-keyed
#: chains in ``perform``'s receipt: **8 of the 11 performable actions carried
#: at least one field whose text was written for a different action.** The
#: three clean ones -- ``save_job``, ``unsave_job``, ``unfollow_company`` --
#: are precisely the actions the chains were written for. Live on a
#: ``publish_post`` receipt: the post's own text came back under the key
#: ``company_id``; ``read_this_if_unsure`` called a post a toggle and sent him
#: to his saved jobs; and ``verification.surface`` told him LinkedIn's saved
#: list had confirmed it, on the one action whose spec DECLARES that nothing
#: can confirm it.
#:
#: A MISSING ROW DOES NOT BORROW A NEIGHBOUR'S. :func:`_where_to_look` returns
#: ``None`` and every caller says so in words, because "nobody wrote this for
#: your action" and "open your saved jobs" are different sentences and only one
#: of them can be true. ``tests/test_receipt_names_its_own_action.py`` fails on
#: any performable action absent from this table, so the gap is loud at test
#: time rather than quiet at read time.
#:
#: IT IS A PHRASE AND NOT A URL, deliberately. Three of these places have no
#: address this server may print at all -- ``send_invitation``'s Sent
#: Invitations manager is behind ``/mynetwork/`` and its address contains
#: ``invitation``, which is on ``readonly._FORBIDDEN_URL_SUBSTRINGS`` -- and
#: two more are the acted-on page, whose url is per-target rather than
#: constant. The url the verification ACTUALLY read is already reported, in
#: ``verification.read_from``; this field answers the different question of
#: where a HUMAN goes, and he can open a page this server may not.
_WHERE_TO_LOOK: dict[str, str] = {
    # LANE BUILD31, 2026-11-29: the AI generations. Where a generation could be
    # seen again is unmeasured (each spec declares its outcome unverifiable),
    # so the place named is the one he opens himself to ask again: the
    # feature's own control on the posting, or his profile's Enhance.
    "set_match_details_generated": "LinkedIn's own AI guide for this job, its 'Show match details', opened by hand from the job's page",
    "set_cover_letter_generated": "LinkedIn's own AI guide for this job, its 'Create cover letter', opened by hand from the job's page",
    "set_stand_out_generated": "LinkedIn's own AI guide for this job, its 'Help me stand out', opened by hand from the job's page",
    "set_profile_enhancement_generated": "the 'Enhance profile' overlay of your own profile, opened by hand",
    "save_job": "your saved jobs",
    "unsave_job": "your saved jobs",
    "apply_job": "the Applied tab of your job tracker",
    "unfollow_company": "your followed companies",
    # THE FOLLOW'S SECOND OPINION, and it is the one ``_verify_after`` already
    # tells him to take: that branch verifies from the control it just
    # clicked, names itself the weakest witness in this design, and ends
    # "Open your followed companies if you want a second opinion." This is
    # that sentence, in the field built for it.
    "follow_company": "your followed companies",
    # The same list the verification reads, and the same list the undo acts
    # on: the row for this numeric id is the whole of the evidence either way.
    "follow_company_page": "your followed companies",
    "update_setting": "your dark-mode setting",
    "update_profile_field": "the profile editor for that field",
    # The card the press was made in, on the posting he named. No other
    # surface this server may read lists his interest signals.
    "mark_company_interest": "the About-the-company card on that posting",
    # The page the leave is pressed on and verified off: his memberships are
    # listed there and nowhere else this server may read.
    "withdraw_from_group": "your LinkedIn Groups page",
    # 2026-11-26 (lane build-net2): the tab each press is made on and
    # verified off; an accepted inviter also shows in his connections list.
    "accept_invitation_to_connect": "your invitation manager's received tab, and your connections list",
    "ignore_invitation_to_connect": "your invitation manager's received tab",
    "withdraw_invitation": "your invitation manager's Sent tab",
    # 2026-11-26 (lane build-net2, N 154): where a hidden item stops showing.
    "mark_not_interested": "your LinkedIn feed, where that item stops being shown",
    # 2026-11-27 (lane msg7, M C36): where a saved post is listed.
    "save_post": "your Saved items, where a saved post is listed",
    # 2026-11-30 (lane deletes33's Round T, M C37): where an unsaved post leaves.
    "unsave_post": "your Saved items, where an unsaved post is no longer listed",
    # 2026-11-30 (lane deletes33's Round T): where a restored item shows again.
    "mark_not_interested_and_undo": (
        "your LinkedIn feed, where a restored item shows again and a hidden one does not"
    ),
    # Lane S, 2026-10-10: the one page that renders the value is the page that
    # sets it, under Settings and Privacy, named in the preview.
    "set_admitted_setting": "that page under Settings and Privacy, named in the preview",
    # THE FOUR WHOSE ANSWER IS NOT ON A SURFACE THIS SERVER MAY READ, and each
    # names the place a HUMAN would look rather than the place this server
    # would. That distinction is the whole value of the field: it is read
    # after an act that may not be repeatable, by somebody who can open any
    # page he likes and is not bound by this server's read boundary.
    "react_to_item": "the post itself",
    # 2026-10-10 (lane NP): the inverse is settled on the same post.
    "withdraw_reaction": "the post itself",
    "comment_on_item": "the post you commented on",
    "publish_post": "your profile's recent activity",
    "send_invitation": "My Network, then Manage, then Sent",
    # 2026-09-24. The conversation he named, which is also the surface this
    # action's own verification re-reads.
    "send_reply": "the conversation itself, in your LinkedIn messages",
    "send_attachment": "the conversation itself, in your LinkedIn messages",
    # 2026-09-27, the named-person acts. The Sent list settles an invitation
    # (this server may not open it); the conversation settles a message.
    "connect_from_profile": "My Network, then Manage, then Sent",
    "message_from_profile": "your conversation with them, in your LinkedIn messages",
    # 2026-10-10 (lane B4, J 161). The switch on the posting he named, which is
    # also the surface the verification re-reads; his job alerts are listed on
    # LinkedIn's alerts page too, which he can open himself.
    "set_similar_jobs_alert": "the 'Set alert for similar jobs' switch on that posting, or your job alerts",
    "unset_similar_jobs_alert": "the 'Set alert for similar jobs' switch on that posting, or your job alerts",
    # 2026-11-25 (lane build-jmn26, J 31). The switch at the head of the search
    # he named, which the verification re-reads; his job alerts are listed on
    # LinkedIn's alerts page too, which he can open himself.
    "set_search_job_alert": "the 'Get job alerts for this search' switch at the head of that search's results, or your job alerts",
    "unset_search_job_alert": "the 'Get job alerts for this search' switch at the head of that search's results, or your job alerts",
    # 2026-11-26 (lane build-jobs2, J 163). The block under the list on his
    # recommended jobs: the one place the answer could show.
    "send_recommendations_feedback": "the question under the list on your recommended jobs",
    # 2026-11-26 (lane build-msg2). The conversation's own menu in your
    # messages, which the verification re-reads -- or, for an archive and a
    # delete, the folder lists where a conversation goes.
    "set_conversation_muted": "that conversation's own menu, in your LinkedIn messages",
    "unset_conversation_muted": "that conversation's own menu, in your LinkedIn messages",
    "mark_conversation_unread": "your LinkedIn messages list, without opening the conversation",
    "set_conversation_archived": "your LinkedIn messages' Archived folder",
    "set_conversation_deleted": "your LinkedIn messages, for the conversation itself",
    # 2026-11-26 (lane build-msg2, census M C64).
    "publish_group_post": "the group's own feed, or its notice of a post awaiting approval",
}

#: THE ACTIONS THAT ARE ACTUAL TOGGLES, for the one sentence that is only true
#: of a toggle.
#:
#: ``read_this_if_unsure`` has warned since August that "a retry on a toggle
#: that did land performs the opposite action". TRUE, and it was printed on
#: all eleven -- including ``apply_job``, where the danger is the opposite
#: shape and worse: a retry does not undo an application, it may file a second
#: one. A generic warning that misdescribes the danger is the same species of
#: confident string as an unmeasured reversibility claim, which is why
#: ``WriteSpec.wrong_state_note`` exists one layer up. This is that rule
#: applied to the receipt.
_TOGGLE_ACTIONS: frozenset[str] = frozenset(
    {"save_job", "unsave_job", "follow_company", "unfollow_company",
     "react_to_item", "follow_company_page", "withdraw_reaction",
     # 2026-10-10, lane B4: one switch, both states -- a retry on a press that
     # did land turns the alert back the other way.
     "set_similar_jobs_alert", "unset_similar_jobs_alert",
     # 2026-11-25, lane build-jmn26 (J 31): the same, for a search's alert.
     "set_search_job_alert", "unset_search_job_alert"}
)


def _where_to_look(action: str) -> Optional[str]:
    """The place a human opens to settle this action, or ``None``.

    ``None`` is returned rather than a default, and that is the whole point of
    the function existing. A default here is a sentence sending him to a page
    that cannot answer his question, which is strictly worse than no sentence:
    he reads it, opens it, sees nothing, and concludes something about the
    write from the silence of a surface that was never going to speak.
    """
    return _WHERE_TO_LOOK.get(action)


#: WHAT THE VERIFICATION'S EVIDENCE ACTUALLY IS, per action, in the words the
#: receipt prints beside the verdict.
#:
#: THESE ARE THREE DIFFERENT PROMISES AND THE RECEIPT SAYS WHICH IT MADE. A
#: DIFFERENT surface from the one clicked is the ideal shape; the SAME page
#: reloaded is a fresh render from LinkedIn and is weaker; reading back the
#: control that was just pressed is the weakest, because it is testifying about
#: its own effect. Flattening them would be the same species of confident
#: string this module keeps refusing to print -- and until 2026-09-02 the
#: flattening was in the other direction: six actions printed the save pair's
#: "a DIFFERENT surface ... LinkedIn's own saved list", which for all six named
#: evidence that does not exist.
_VERIFIED_FROM: dict[str, str] = {
    "save_job": (
        "a DIFFERENT surface from the one clicked. A control that redraws "
        "itself is the weakest possible witness to its own effect, so the "
        "confirmation comes from LinkedIn's own saved list with its own "
        "per-tab count."
    ),
    "apply_job": (
        "a DIFFERENT surface from the one clicked -- the tracker's APPLIED "
        "tab, with LinkedIn's own per-tab count reconciling it. Until "
        "2026-08-31 this read the SAVED tab, whose three answers do not "
        "include 'applied', so the comparison could not pass and every apply "
        "reported 'unknown'."
    ),
    "unfollow_company": (
        "THE SAME PAGE, RELOADED, and there is no other: LinkedIn lists "
        "followed Pages on exactly one surface. A fresh navigation is a fresh "
        "render from LinkedIn rather than a control that redrew itself in "
        "place -- stronger than reading the button just pressed, weaker than "
        "an independent surface, and said plainly rather than implied. The "
        "verdict rests on LinkedIn's own stated total, not on the row's "
        "absence."
    ),
    "update_setting": (
        "THE SAME PAGE, RELOADED, and read through LinkedIn's own checked "
        "property on a group of three rather than through a label the control "
        "chose to draw. There is no second surface for a setting -- the page "
        "that renders the value is the page that sets it -- so this is a "
        "fresh render from LinkedIn rather than an independent witness, and "
        "saying which is the point. It is stronger than reading back the "
        "button just pressed: a control that redrew wrongly would have to "
        "report itself checked AND the other two report themselves unchecked "
        "to pass this."
    ),
    "react_to_item": (
        "THE SAME PAGE, RELOADED -- and since 2026-09-05 the same page the "
        "PREVIEW read too, which it was not before: the direction used to "
        "come off /feed/. There is only one surface carrying this item's "
        "reaction state, so this is a fresh RENDER from LinkedIn rather than "
        "a second source. What it reads is the control's own accessible name, "
        "which LinkedIn writes the toggle state into. THE VERDICT says the "
        "reaction MOVED and does not say what to, because 'reacted' is the "
        "only to_state this spec declares -- not because the ON label is "
        "unknown, which this sentence claimed until 2026-09-05 and which was "
        "false from 2026-09-04. The names the control wears are reported "
        "beside the verdict as newly_observed_reaction_labels."
    ),
    "update_profile_field": (
        "A FRESH NAVIGATION TO THE EDITOR after the Save press, so the value "
        "read is the one LinkedIn STORED and not the one typed into the "
        "dialog. Until 2026-09-24 this read the same, still-open dialog and "
        "could report a change nobody had saved. It is still the same surface "
        "-- the editor is the only place this value lives -- so this is a new "
        "render from LinkedIn rather than an independent corroboration, and "
        "the difference is stated rather than implied."
    ),
    "follow_company": (
        "THE CONTROL THAT WAS JUST CLICKED, on the page it was clicked on. "
        "That is the WEAKEST verification in this design and it is labelled "
        "as such rather than presented as equal to the other two: the control "
        "is testifying about its own effect. The stronger read is not "
        "available here because this action's direction came from the posting "
        "rather than from a list that could be counted before and after."
    ),
}
_VERIFIED_FROM["unsave_job"] = _VERIFIED_FROM["save_job"]
# 2026-10-10 (lane NP): the reaction's inverse, read where the reaction is.
_VERIFIED_FROM["withdraw_reaction"] = (
    "THE SAME PAGE, RELOADED -- the item's own permalink, the one surface "
    "carrying its reaction state -- and read off the control's own accessible "
    "name. The verdict is 'no_reaction' ONLY off the MEASURED OFF name; an "
    "OFF name in the unmeasured family, or a page that drew no single toggle, "
    "is UNKNOWN rather than a success."
)
_VERIFIED_FROM["mark_company_interest"] = (
    "THE SAME POSTING, RE-RENDERED by a fresh navigation, and read in the "
    "employer's own card. No other surface this server may read lists his "
    "interest signals, so this is a new render from LinkedIn rather than an "
    "independent witness. Its NEGATIVE is strong -- the OFF label still drawn "
    "means the interest was not signalled -- and its positive says only that "
    "the control moved, because the label it moves to has never been captured."
)
_VERIFIED_FROM["set_similar_jobs_alert"] = (
    "THE SAME POSTING, RE-RENDERED by a fresh navigation, and the same switch "
    "read again: one control carries both states, so its reading after the "
    "press is strong both ways -- On means the alert was stored, Off that it "
    "was not. It is a new render from LinkedIn rather than an independent "
    "witness; his job alerts page would be one, and he can open it himself."
)
_VERIFIED_FROM["unset_similar_jobs_alert"] = _VERIFIED_FROM["set_similar_jobs_alert"]
_VERIFIED_FROM["set_search_job_alert"] = (
    "THE SAME SEARCH, RE-RENDERED by a fresh navigation, and the same switch "
    "read again: one control carries both states, so its reading after the "
    "press is strong both ways -- on means the alert was stored, off that it "
    "was not. It is a new render from LinkedIn rather than an independent "
    "witness; his job alerts page would be one, and he can open it himself."
)
_VERIFIED_FROM["unset_search_job_alert"] = _VERIFIED_FROM["set_search_job_alert"]
_VERIFIED_FROM["send_reply"] = (
    "THE SAME CONVERSATION, LOADED FRESH, and there is no other surface: the "
    "conversation is the only place a reply lives. What makes it evidence "
    "rather than a control redrawing itself is the DELTA -- the number of "
    "messages carrying exactly your words must rise by exactly one against "
    "the preview's reading of the same conversation, and your words must be "
    "its last message. The NOT-SENT answer is read in place first: the reply "
    "box still holding your words with Send enabled."
)
_VERIFIED_FROM["send_attachment"] = (
    "THE SAME CONVERSATION, LOADED FRESH (lane U), as for a reply. The DELTA "
    "is the number of messages drawing the file's NAME, which must rise by "
    "exactly one against the preview's count, with the last message yours "
    "and one of them. The NOT-SENT answer is read in place first: the form "
    "still drawing the file's name with Send enabled. A sent attachment drawn "
    "without its name -- never captured -- reads UNKNOWN, not either answer."
)
_VERIFIED_FROM["connect_from_profile"] = (
    "THE SAME PROFILE, RENDERED FRESH by a new load of the address your link "
    "composed. Its NEGATIVE is strong: the Connect control for this person "
    "drawn again means no invitation went. Its positive is never claimed, "
    "because what a pressed Connect turns into on a profile has never been "
    "captured -- the closed tokens it now reads are reported instead."
)
_VERIFIED_FROM["message_from_profile"] = (
    "THE CONVERSATION THE PRESS OPENED, READ IN PLACE -- not reloaded, because "
    "its address is page-supplied and this route never navigates to one. What "
    "makes it evidence is the DELTA against the count taken when it opened: "
    "the number of messages carrying exactly your words must rise by exactly "
    "one, and your words must be its last message. The NOT-SENT answer is "
    "read first: the composer still holding your words with Send enabled."
)
_VERIFIED_FROM["withdraw_from_group"] = (
    "THE SAME PAGE, RE-RENDERED by a fresh navigation to the Groups root: his "
    "memberships are listed there and on no other surface this server may "
    "read, so this is a new render from LinkedIn rather than an independent "
    "witness. Its NEGATIVE is strong -- a row still carrying the id means the "
    "leave did not land. Its positive needs the page to draw EXACTLY ONE "
    "membership row fewer than the preview counted, every other row still "
    "there; any other count -- a page still drawing, a list that changed in "
    "between, or no row at all -- answers unknown."
)
# 2026-11-26 (lane build-net2): the three invitation answers, one sentence.
_VERIFIED_FROM["accept_invitation_to_connect"] = (
    "THE SAME TAB OF HIS INVITATION MANAGER, RE-RENDERED by a fresh navigation, "
    "which also discards any dialog the press left open and this server did "
    "not answer. A new render from LinkedIn rather than an independent "
    "witness. Its NEGATIVE is strong -- the member's row still drawn means the "
    "press did not answer the invitation. Its positive needs the tab to draw "
    "EXACTLY ONE invitation row fewer than the preview counted and none "
    "carrying the member; any other count answers unknown."
)
_VERIFIED_FROM["ignore_invitation_to_connect"] = _VERIFIED_FROM["accept_invitation_to_connect"]
_VERIFIED_FROM["withdraw_invitation"] = _VERIFIED_FROM["accept_invitation_to_connect"]
# 2026-11-26 (lane build-net2, N 154).
_VERIFIED_FROM["mark_not_interested"] = (
    "IN PLACE, on the permalink the press was made on, before any "
    "navigation: the undo LinkedIn draws in a hidden item's place is drawn "
    "once, and HIS-OWN-CURATION-NOT-OUTWARD proves the act only through it. "
    "Read as a CHANGE against the counts the gate took just before the press "
    "(FEED-CURATION-RECEIPT-NEEDS-A-CHANGE): a NEW undo in the page's main, "
    "beside the item, is the act's reading. Its word is DERIVED ('Undo'), "
    "never captured, so a reading is its first. An undo already on the page "
    "counts for nothing; the menu still open with its item and nothing "
    "changed answers not landed; anything else answers unverified -- never "
    "'not done'."
)
# 2026-11-27 (lane msg7, M C36).
_VERIFIED_FROM["save_post"] = (
    "IN PLACE, on the permalink the press was made on, before any "
    "navigation, and read as a CHANGE against the count the gate took just "
    "before the press: more visible live regions carrying the DERIVED word "
    "'saved', or the item's own menu drawing 'Unsave' where it drew 'Save', "
    "is the save's reading, never captured, so a reading is its first. A "
    "region already on the page counts for nothing; the menu still open "
    "with its 'Save' and nothing changed answers not landed; anything else "
    "answers unverified -- never 'not saved'."
)
# 2026-11-30 (lane deletes33's Round T, M C37).
_VERIFIED_FROM["unsave_post"] = (
    "IN PLACE, on the permalink the press was made on, before any "
    "navigation, and read as a CHANGE against the count the gate took just "
    "before the press: more visible live regions carrying the DERIVED word "
    "'unsaved', or the item's own menu drawing the MEASURED 'Save' where it "
    "drew 'Unsave', is the unsave's reading; neither has been captured, so a "
    "reading is its first. A region already on the page counts for nothing; "
    "the menu still open with its 'Unsave' and nothing changed answers not "
    "landed; anything else answers unverified -- never 'not unsaved'."
)
# 2026-11-30 (lane deletes33's Round T, N 154's round trip).
_VERIFIED_FROM["mark_not_interested_and_undo"] = (
    "IN PLACE, on the permalink the presses were made on, before any "
    "navigation, read as CHANGES: the hide by a NEW undo in the page's main "
    "against the count taken just before it, then the restore by that undo "
    "gone and the item's own control-menu trigger drawn again, closed. Both "
    "words are DERIVED, never captured, so a reading is their first. An undo "
    "not found, refused or unlanded answers hide_stands or unverified, with "
    "the ACCEPTED residual named -- never success."
)
_VERIFIED_FROM["follow_company_page"] = (
    "a DIFFERENT surface from the one clicked: Manage Pages, where a followed "
    "Page is a row keyed by the same numeric id this action was granted on. "
    "The click happens on the Page root and the confirmation is read off the "
    "list, which is the shape the save pair has and follow_company lacks. "
    "What the list cannot give is COVERAGE: it renders about twenty rows of "
    "however many Pages he follows, so a follow that landed but whose row is "
    "not drawn is reported UNKNOWN, never as not having happened."
)
_VERIFIED_FROM["set_conversation_muted"] = (
    "THE CONVERSATION'S OWN MENU, READ AGAIN on a FRESH render of its address "
    "(lane build-msg2), by the same sanctioned preview press that read it "
    "before: opened, its words counted, nothing pressed inside it, closed on "
    "Escape. One item carries both directions, so the reading is strong both "
    "ways -- 'Unmute' means muted, 'Mute' means it did not land. 'Unmute' is "
    "DERIVED: the first fire is its first capture."
)
_VERIFIED_FROM["unset_conversation_muted"] = _VERIFIED_FROM["set_conversation_muted"]
_VERIFIED_FROM["mark_conversation_unread"] = (
    "THE CONVERSATION'S OWN MENU, READ AGAIN IN PLACE (lane build-msg2) -- on "
    "the page the press was made on, with no new load, because a load is "
    "believed to mark a conversation read and would undo the act it checked. "
    "'Mark as read' drawn means unread; 'Mark as unread' still drawn means it "
    "did not land. 'Mark as read' is DERIVED: the first fire is its first "
    "capture."
)
_VERIFIED_FROM["set_conversation_archived"] = (
    "A FRESH RENDER OF THE CONVERSATION'S OWN ADDRESS (lane build-msg2). Its "
    "NEGATIVE is strong: the row still wearing the active marker and its menu "
    "still drawing 'Archive' means it did not land. Its positive is DERIVED: "
    "the list drawing rows and NONE wearing the active marker -- the "
    "conversation left the list it was drawn in. No capture holds an archived "
    "conversation's page, and the Archived folder's rows carry no thread id."
)
_VERIFIED_FROM["set_admitted_setting"] = (
    "THE ADMITTED SETTINGS PAGE, RE-RENDERED by a fresh navigation to its "
    "constant address, the one control read again by its exact label: there "
    "is no second surface for a setting, so this is a new render from "
    "LinkedIn rather than an independent witness. A page that did not keep "
    "its address, a control drawn twice, or a value outside the control's "
    "closed set answers unknown."
)


#: A landed profile path, split into the MEMBER SEGMENT and everything after
#: it. Used only by :func:`_assert_landed_on_target`, and only to allow the
#: segment to differ while holding the rest exact.
#:
#: NOT IMPORTED FROM ``server.py``, which has ``_MEMBER_SEGMENT`` and
#: ``_path_without_member`` for its own self-ownership block. ``server``
#: imports ``writes``, so the dependency only runs one way, and a second
#: spelling here is the cost of that. It is a THREE-LINE regex whose job is
#: different from theirs -- they redact a segment for printing, this compares
#: the path around one -- so the two are not a rule with two implementations.
_MEMBER_PATH = re.compile(r"^(?:/in/)([^/?#]+)(/.*)?$")


def _path_of(url: str) -> str:
    """The path of a url, with no scheme, host, query or fragment."""
    return urlsplit(str(url or "")).path


#: An organisation Page ROOT: one segment under ``/company/``, nothing below.
#: The segment is a slug or an id and is never read -- it is only required to
#: be ONE segment, so a tab (``/people/``, ``/jobs/``) or a nested page is not
#: mistaken for the root.
_ORGANISATION_ROOT_PATH = re.compile(r"^/company/[^/?#]+/?$")


def _is_an_organisation_root(url: str) -> bool:
    """Is ``url`` an organisation Page root on LinkedIn's own host?"""
    parts = urlsplit(str(url or ""))
    return (
        parts.scheme == "https"
        and parts.netloc == "www.linkedin.com"
        and bool(_ORGANISATION_ROOT_PATH.match(parts.path))
    )


def _publishable_landing(spec: "WriteSpec", url: str, landed: str) -> str:
    """The address a RECEIPT may print for where the click happened.

    An organisation Page root lands on the Page's canonical address, which is
    a slug -- a name, and for a sole trader a person's -- so the receipt prints
    the address this server ASKED FOR, as the preview already does. Every
    other surface lands on an address this package composed, and prints it.

    A NAMED PERSON'S PROFILE PRINTS THE ADDRESS ASKED FOR TOO (2026-09-27):
    the landing was held to the caller's segment with case folded, and any
    query LinkedIn appended to it is the page's, not the caller's.
    """
    if spec.state_from in ("company_page", "named_profile", settings_writer.STATE_FROM):
        return url
    return landed


def _assert_landed_on_target(
    spec: WriteSpec, grant: WriteGrant, landed: str
) -> None:
    """Refuse unless the browser is on the page this grant is permission for.

    Two shapes, because the two surfaces are identified differently and
    pretending otherwise would make one of the checks vacuous. A POSTING is
    identified by the id inside its url, and LinkedIn also serves a slug form
    of the same posting, so the id is compared rather than the whole string. A
    LIST has one address and no id at all; the target selects a row, so the url
    is compared whole and the row is enforced by the selector the click is
    built from -- which is the only place it can be.

    **EVERY REFUSAL BELOW DESCRIBES THE LANDING AND NONE OF THEM QUOTES IT**,
    repaired 2026-09-21. Until then each said ``landed on {landed!r}`` -- and
    the message reaches ``server._error``, which renders it through
    ``config.scrub``, which substitutes this server's own filesystem paths and
    nothing else. It is the ``assert_not_authwall`` defect on the write path,
    and it is REACHED EXACTLY WHEN THE LANDING IS NOT WHAT WAS ASKED FOR: the
    branch that quoted the landing is the branch where LinkedIn sent the
    browser somewhere this server did not choose, which is the one case where
    the string is certainly not ours. A signed-out bounce lands here as an
    authwall url carrying the address it bounced, and the canonical form of an
    organisation address is a slug, which is a name.

    ``expected``, ``want`` and ``got`` are still quoted and that is deliberate.
    ``expected`` is assembled by this package from a template and a grant
    target. ``want`` and ``got`` are the path AFTER the member segment, so
    neither can be the member: they are route tails, and they are the actual
    diagnosis of the one failure this branch exists to describe.

    **THE MESSAGE IS ALL THAT CHANGED.** No branch, no comparison and no
    refusal moved, which is why this repair was safe to make in a wave that
    could not drive a write gate -- the distinction the coercion wave drew when
    it refused to convert a gate's ``raise`` into a substituted zero.
    """
    if spec.action in ai_generation_write.POSTING_ACTIONS:
        # A POSTING'S AI GENERATION (lane build31) lands on the guide overlay,
        # not on the posting, so the job id is not in a /jobs/view/ path to
        # compare: ``ai_generation_write.landed_on_generation`` holds the path
        # and, while the landing carries it, the posting key. ASKED BEFORE the
        # job-id branch below, which would refuse every correct landing. (His
        # profile's generation lands on /in/<member>/overlay/enhance/ and takes
        # the self-profile shape further down, unchanged.)
        on_target, where_it_is = ai_generation_write.landed_on_generation(
            spec.action, grant.target, landed
        )
        if not on_target:
            raise WriteAttemptError(
                "refusing to measure: this generation is for the guide overlay its "
                f"grant composed, and the browser landed somewhere that is {where_it_is}. "
                "THE LANDING IS WITHHELD rather than named; what is safe to say about "
                f"it -- {landing.withheld(landed)}."
            )
        return
    if spec.target_kind == "job_id":
        landed_id = re.search(dom.JOB_HREF, str(landed))
        if not landed_id or landed_id.group(1) != grant.target:
            raise WriteAttemptError(
                f"refusing to click: the grant is for job {grant.target} and "
                "the browser landed somewhere that is not that posting. THE "
                "LANDING IS WITHHELD rather than named -- see "
                f"linkedin_server/landing.py. What is safe to say about it -- "
                f"{landing.withheld(landed)}."
            )
        return
    if spec.state_from == "search_alert_switch":
        # THE SEARCH HIS ARGUMENTS NAMED (2026-11-25, lane build-jmn26, J 31):
        # the classic search's path, his keywords, and his location when he
        # gave one, read off the landing's own query; LinkedIn's additions to
        # it do not re-address the search. Anywhere else VETOES the press.
        if not search_alert_switch.landed_on_search(landed, grant.target):
            raise WriteAttemptError(
                "refusing to click: this alert is for the job search your "
                "keywords and location name, and the browser landed somewhere "
                "that is not that search. THE LANDING IS WITHHELD rather than "
                f"named; what is safe to say about it -- {landing.withheld(landed)}."
            )
        return
    if spec.state_from == "recommendations_feedback":
        # HIS RECOMMENDED JOBS, BY THEIR PATH (lane build-jobs2, J 163).
        # Anywhere else VETOES the press.
        if not job_feedback.landed_on_page(landed):
            raise WriteAttemptError(
                "refusing to click: this answer is for the question under your "
                "recommended jobs, and the browser landed somewhere that is not "
                "that page. THE LANDING IS WITHHELD rather than named; what is "
                f"safe to say about it -- {landing.withheld(landed)}."
            )
        return
    if spec.state_from == "company_page":
        # THE ORGANISATION PAGE ROOT, WHICH REDIRECTS, AND THE URL CANNOT SAY
        # WHICH PAGE IT IS. ``/company/<id>/`` lands on the Page's canonical
        # address -- a slug -- so a whole-url comparison would refuse every
        # correct landing, and a slug-to-id resolution does not exist in this
        # package. What this checks is the SHAPE: an organisation Page root on
        # LinkedIn's own host, one path segment, nothing below it. WHICH Page
        # is established next, by ``_live_control``, off the Page's own
        # people-search link -- the same check the preview made.
        if not _is_an_organisation_root(landed):
            raise WriteAttemptError(
                "refusing to click: this action is performed on the "
                "organisation Page its grant names, and the browser landed "
                "somewhere that is not an organisation Page root. THE LANDING "
                "IS WITHHELD rather than named; what is safe to say about it "
                f"-- {landing.withheld(landed)}."
            )
        return
    if spec.state_from == "named_profile":
        # ONE PERSON'S PROFILE, by the segment of the caller's own link,
        # compared with case and percent-encoding folded (2026-09-27). A
        # landing anywhere else -- a member id redirected to a vanity address,
        # a removed profile, a sign-in wall -- VETOES the act: the page may
        # refuse a navigation, never supply one.
        if not named_profile.landed_on_profile(landed, url_target_of(spec, grant.target)):
            raise WriteAttemptError(
                "refusing to act: this act is for the profile your link names, "
                "and the browser landed somewhere that is not that profile. An "
                "invitation or a message pressed on any other page would reach "
                "somebody else. THE LANDING IS WITHHELD rather than named; what "
                f"is safe to say about it -- {landing.withheld(landed)}."
            )
        return
    if spec.state_from == settings_writer.STATE_FROM:
        # THE ADMITTED SETTINGS PAGE, BY ITS PATH (lane S, 2026-10-10): host
        # fixed, trailing slash and query ignored -- the rule the read of the
        # same page set (``profile_editor.served_at_account_setting``). A
        # redirect to the category page that lists it, or anywhere else,
        # VETOES the press.
        admitted, _control, _value = settings_writer.resolve_target(grant.target, TARGET_JOIN)
        if not settings_writer.served_at(admitted, landed):
            raise WriteAttemptError(
                "refusing to press: this setting lives on the admitted page its "
                "grant names, and the browser landed somewhere that is not that "
                "page. THE LANDING IS WITHHELD rather than named; what is safe to "
                f"say about it -- {landing.withheld(landed)}."
            )
        return
    if spec.state_from == "thread_page":
        # ONE CONVERSATION, BY ITS THREAD ID, compared on the path -- the id
        # is the path, and a query is LinkedIn's view state, which cannot
        # re-address a conversation. The stakes are the highest on this
        # surface: LinkedIn sends an unrecognised id into a conversation of
        # its own choosing, so "landed somewhere" can mean "landed in
        # somebody else's conversation, reply box and all".
        if not threads.landed_on_thread(landed, url_target_of(spec, grant.target)):
            raise WriteAttemptError(
                "refusing to type: this reply is for the conversation your "
                "grant names, and the browser landed somewhere that is not "
                "that conversation. A reply box on any other page would reach "
                "somebody else. THE LANDING IS WITHHELD rather than named; "
                f"what is safe to say about it -- {landing.withheld(landed)}."
            )
        return
    if spec.state_from == "invitation_manager":
        # THE TAB THIS ACT ANSWERS ON (lane build-net2, 2026-11-26), on the
        # path alone, as ``invitation_manager`` reads a landing: the received
        # tab's admitted address, or the Sent tab's. LinkedIn's own strip
        # links the received tab as ``.../received``, which the boundary does
        # not admit, so a landing there VETOES the press.
        if not invitation_acts.landed_on_tab(spec.action, landed):
            raise WriteAttemptError(
                "refusing to click: this act answers an invitation on your "
                "invitation manager's own tab, and the browser landed somewhere "
                "that is not that tab. THE LANDING IS WITHHELD rather than "
                f"named; what is safe to say about it -- {landing.withheld(landed)}."
            )
        return
    if spec.state_from == group_composer.STATE_FROM:
        # ONE GROUP, BY ITS DIGITS (lane build-msg2): the share box pressed is
        # the box on the page on screen, so that page must be the group the
        # grant names -- compared as two digit runs, the landing never quoted.
        if group_page.landed_on_the_same_group(landed, url_target_of(spec, grant.target)) is not True:
            raise WriteAttemptError(
                "refusing to press: this post is for the group your grant names, "
                "and the browser landed somewhere that is not that group. A share "
                "box on any other page would publish somewhere else. THE LANDING "
                f"IS WITHHELD rather than named; what is safe to say about it -- "
                f"{landing.withheld(landed)}."
            )
        return
    if spec.state_from == conversation_menu.STATE_FROM:
        # ONE CONVERSATION, BY ITS THREAD ID, compared on the path exactly as
        # a reply's is (lane build-msg2): the menu pressed is the menu of the
        # row the active marker binds to the conversation on screen, so the
        # conversation on screen must be the one the grant names.
        if not threads.landed_on_thread(landed, url_target_of(spec, grant.target)):
            raise WriteAttemptError(
                "refusing to press: this act is for the conversation your grant "
                "names, and the browser landed somewhere that is not that "
                "conversation. Its menu would be somebody else's. THE LANDING "
                f"IS WITHHELD rather than named; what is safe to say about it -- "
                f"{landing.withheld(landed)}."
            )
        return
    # THE SUBJECT HALF, through the same derivation every other site uses --
    # see :func:`url_target_of`. This was the FOURTH and last site formatting
    # the canonical target, and it was found the way the other three were:
    # by driving ``perform`` over a frozen world after each fix and reading
    # where it raised NEXT. Fixing the door alone moved the refusal from
    # "fails its own pattern" to "is not this grant's target"; fixing the
    # caller too moved it here, to "landed on ... and that is not it", with
    # the browser sitting on the correct page. THREE REFUSALS IN A ROW, each
    # locally accurate, each about the same one defect -- which is why the
    # measurement was repeated after every edit instead of stopping at the
    # first green.
    expected = str(spec.url_template or "").format(
        target=url_target_of(spec, grant.target)
    )

    # THE SELF-PROFILE SHAPE, ADDED 2026-09-02, AND WITHOUT IT NO ``/in/me/``
    # ACTION COULD EVER HAVE PASSED THIS GUARD.
    #
    # ``/in/me/`` REDIRECTS. That is not an edge case -- it is the entire
    # reason that spelling is the only profile form on the read allowlist, and
    # ``readonly``'s own comment beside the pattern says so: "Own profile.
    # /in/me/ redirects to whoever is signed in." A whole-url comparison was
    # never going to hold against it, and it held only because nothing had
    # ever navigated there to WRITE. Measured live 2026-09-01 and recorded in
    # _audit/2026-08-31-linkedin-perform.md:
    #
    #     requested  /in/me/edit/intro/
    #     landed     /in/<member>/edit/intro     (and no trailing slash)
    #
    # TWO ACTIONS ARE AFFECTED, not one: ``update_profile_field`` and
    # ``send_invitation``, whose surface is ``/in/me/``. The second resolves
    # its anchor cleanly and failed HERE, which is why it looked healthy.
    #
    # WHAT MAKES THE RELAXATION SAFE, and it is a property of the REQUEST
    # rather than of the landing. The member segment is allowed to differ; the
    # path after it is not. And the reason a differing segment cannot be a
    # stranger is that the url was not chosen by a caller -- ``assert_write_url``
    # REBUILDS it from the grant, ``readonly`` admits only the ``/in/me/``
    # spelling, and ``/in/me/`` can resolve to exactly one member: the one
    # signed in. So this accepts "LinkedIn told us who you are" and refuses
    # everything else.
    #
    # IT IS NOT ``census_substitute`` ON BOTH SIDES, which was the first thing
    # tried and is WRONG. That reduces EVERY member segment to the same
    # ``<member>`` token, so HIS editor path and A STRANGER'S editor path
    # normalise to one identical string and compare EQUAL -- measured before
    # it was rejected. A comparison that cannot tell those two apart is not a
    # landing check. The exactly-one-member-can-answer argument above is what
    # does the work, and it needs the REQUESTED segment to be literally ``me``.
    #
    # (The two example paths are described rather than written out. They were
    # written out in the first draft of this comment and
    # ``test_no_committed_identity`` refused the file for two SLUG-SHAPED
    # strings -- invented ones, which is no defence, because the rule is on
    # the shape and a reviewer cannot tell an invented vanity slug from a real
    # one. Same guard, same lesson, as the urn literal it caught an hour
    # earlier in a test file.)
    expected_member = _MEMBER_PATH.match(_path_of(expected))
    if expected_member is not None and expected_member.group(1) == "me":
        landed_member = _MEMBER_PATH.match(_path_of(landed))
        if landed_member is None:
            raise WriteAttemptError(
                f"refusing to click: this action is performed on his own "
                f"profile at {expected!r} and the browser landed somewhere "
                "that is not a /in/<member>/ url at all. A redirect that "
                "leaves the profile family is not the redirect this action "
                "expects. THE LANDING IS WITHHELD rather than named. What is "
                f"safe to say about it -- {landing.withheld(landed)}."
            )
        want = (expected_member.group(2) or "").rstrip("/")
        got = (landed_member.group(2) or "").rstrip("/")
        if want != got:
            raise WriteAttemptError(
                f"refusing to click: this action is performed on {expected!r} "
                "and the browser landed on a different profile path. The "
                "member segment is allowed to differ -- /in/me/ redirects to "
                "whoever is signed in -- but the path after it is not: this "
                f"expects {want!r} and the page is showing {got!r}. THE "
                "LANDING ITSELF IS WITHHELD; what is safe to say about it -- "
                f"{landing.withheld(landed)}."
            )
        return

    if str(landed).rstrip("/") != expected.rstrip("/"):
        # THE SENTENCE IS THE ACTION'S OWN, and until 2026-09-02 it was the
        # unfollow's, printed on everything that reached here. A profile field
        # edit was told "a list write is anchored to a row on one page", which
        # is the borrowed-prose defect commit 3742a2d removed from the
        # RECEIPT -- arriving here in a GATE. A refusal is the worse place for
        # it: a receipt describes what happened, a refusal is what he reads
        # while the server is STOPPING him, and a wrong explanation there
        # teaches him the wrong model of what is safe.
        raise WriteAttemptError(
            f"refusing to click: this action is performed on {expected!r} and "
            "the browser landed elsewhere. THE LANDING IS WITHHELD rather than "
            f"named; what is safe to say about it -- {landing.withheld(landed)}. "
            + (
                "A list write is anchored to a row on one page, so landing "
                "anywhere else means the row this grant names is not on the "
                "screen."
                if spec.target_kind == "company_id"
                else "This action acts on one measured surface and that is "
                "not it, so nothing here is the control this grant names."
            )
        )


#: Said at the end of every save diagnostic, because a filtered list that does
#: not say it is filtered reads as a complete one -- and a reader who believes
#: he has seen every control will conclude the save control is absent when it
#: is merely differently worded.
_SAVE_FILTER_NOTE = (
    "Filtered, and deliberately: only controls under <main> whose accessible "
    "name carries the whole word save/saved/unsave/unsaved are reported, and "
    "each is reduced by shape.census_shape. A job posting names its hiring "
    "team and a 'people also viewed' rail, so the full control list is never "
    "printed. A rename to a word outside that set therefore shows up here as "
    "zero candidates against a non-zero scan, which is itself the finding."
)


def _save_readiness_note(
    reading: dict[str, Any], waited: dict[str, Any]
) -> str:
    """WHICH OF THE TWO FAILURES THIS IS, said before anything is enumerated.

    A refusal that lists what it found is an improvement on one that does not,
    and it is still not a diagnosis: "no save control here" is produced BOTH by
    a control that was renamed and by a page whose button layer had not
    attached when the reader looked. Those want opposite responses -- one is a
    vocabulary problem, the other is a timing problem, and widening the
    vocabulary to cure a timing problem points a click at a guess.

    THE DISCRIMINATOR IS ``main_buttons_total`` AND IT IS MEASURED, not argued:
    the un-hydrated shell capture draws ZERO buttons under ``<main>`` while
    every posting capture that actually rendered draws between two and twelve.
    So no buttons at all is a page that has not attached, and buttons without a
    save control among them is a page that has.

    ``waited`` has NO DEFAULT on purpose. It is the outcome of the wait, it
    cannot be inferred from the reading, and a caller that forgot it would
    otherwise print a confident diagnosis built on a default nobody chose.
    """
    buttons = reading.get("main_buttons_total")
    # THE NUMBERS THAT HAPPENED, not the constant that was supposed to. A
    # refusal quoting a timeout it did not actually spend is a small lie that
    # costs a reader an afternoon.
    spent = f"{waited.get('waited_ms')}ms of a {waited.get('timeout_ms')}ms wait"

    if waited.get("ready"):
        # The control attached, so this is not a timing failure at all. Reached
        # when more than one save control resolved -- ``save_state`` refuses a
        # count it cannot scope, and that refusal is not about hydration.
        return (
            f"THE CONTROL LAYER IS READY: the save control attached after "
            f"{spent}, so nothing below is a timing artefact and re-running "
            "will not change it."
        )

    # A LOCATOR THAT COULD NOT BE ASKED IS NOT A PAGE THAT SAID NO. Playwright
    # reports a genuine expiry as TimeoutError; anything else means the
    # question never reached the page, and reading it as "not ready" would
    # invent a hydration finding out of a broken instrument.
    failure = waited.get("failure")
    if failure and failure != "TimeoutError":
        return (
            f"THE READINESS CHECK ITSELF FAILED after {spent}, with "
            f"{failure}. That is not evidence the page was unready and not "
            "evidence it was ready -- the question never got an answer. "
            "Nothing below should be read as a finding about LinkedIn."
        )

    if buttons is None:
        return (
            f"WHETHER THE PAGE WAS READY IS UNKNOWN: the save control did not "
            f"attach in {spent}, and the button count that would say whether "
            "ANY control layer had rendered could not be taken either. Do not "
            "read the list below as evidence about LinkedIn's vocabulary; it "
            "is not established that the page had finished drawing."
        )

    if buttons == 0:
        return (
            f"THE PAGE NEVER BECAME READY: the save control did not attach in "
            f"{spent} and <main> carries ZERO buttons of any kind. Measured "
            "across every capture in this repo, an un-hydrated shell draws "
            "zero and a posting that rendered draws between two and twelve -- "
            "so this is a page whose interactive layer had not attached, NOT a "
            "control that was renamed. DO NOT WIDEN shape.SAVE_LABELS on this "
            "reading: there is no label here to widen it with. Any text that "
            "WAS read (a title, an employer) arrives in the server-rendered "
            "document and says nothing about whether the controls had drawn."
        )

    return (
        f"THE PAGE WAS READY AND THE CONTROL WAS NOT THERE: <main> carries "
        f"{buttons} buttons, so the interactive layer HAD attached, and the "
        f"save control still did not appear in {spent}. "
        # THE COUNT TRAVELS WITH THE VERDICT, because "ready" is a threshold
        # answer and a threshold answer hides how close it came. Flagged on
        # 2026-08-30 by a live reading of THREE buttons, which passes and sits
        # far below the 8-12 that fully drawn captures carry.
        f"CAUTION ON HOW STRONG THAT IS: the captures in this repo draw "
        f"{dom.SAVE_CAPTURE_BUTTONS_FULL} buttons when fully drawn and "
        f"{dom.SAVE_CAPTURE_BUTTONS_MIN} on the one partially drawn capture -- "
        f"and ALL FOUR carried exactly one save control regardless of count. A "
        f"page drawing {buttons} buttons and NO save control therefore matches "
        "no capture on record, so 'ready' here is the button test passing, not "
        "a page anybody has seen behave this way. That makes this a vocabulary "
        "finding rather than a timing one, and a weakly evidenced one. It is "
        "not licence to guess a label; see below for what was actually read."
    )


def _save_candidates_note(
    reading: dict[str, Any], *, waited: dict[str, Any]
) -> str:
    """Turn the wider reading into the sentence the refusal used to lack.

    FOUR OUTCOMES, KEPT FOUR. The distinction this function exists to protect
    is the one the apply scan already pays for: an empty list and an unfinished
    scan are not the same answer, and a reader handed ``[]`` for both learns
    the opposite of the truth in one of the two cases.

    Defensive about its input on purpose -- ``.get`` with a refusing default,
    so a payload that predates a field reads as "did not finish" rather than as
    "finished and found nothing".

    THE READINESS VERDICT LEADS, because it decides how everything after it
    should be read: the same candidate list means "LinkedIn renamed the
    control" on a page that had drawn and means nothing at all on one that had
    not. See :func:`_save_readiness_note`.
    """
    lead = _save_readiness_note(reading, waited)
    total = reading.get("buttons_total")
    candidates = list(reading.get("candidates") or [])
    # NOT DEFAULTED TO len(candidates), which is the tempting wrong answer:
    # the candidate list is a SET of shapes, so two controls both labelled
    # "Saved" collapse to one entry -- and "the page drew two save controls"
    # is the fact that separates a rename from a page this reader cannot
    # scope. A count that is missing says so rather than being reconstructed.
    matched = reading.get("matched_total", None)
    matched = "unreported" if matched is None else matched

    # The split, printed everywhere the total is printed. A page whose button
    # layer has not attached still draws its ANCHORS, so "2 labelled controls"
    # means something entirely different depending on which kind they were --
    # and it was the undifferentiated total that made the live 2-then-1 reading
    # ambiguous in the first place.
    split = (
        f"{reading.get('labelled_buttons')} button(s) and "
        f"{reading.get('labelled_links')} link(s), with "
        f"{reading.get('main_buttons_total')} button(s) of any kind under "
        "<main>"
    )

    if not reading.get("scan_complete"):
        if isinstance(total, int) and total > dom.SAVE_SCAN_LIMIT:
            head = (
                f"WHAT WAS ON THE PAGE IS UNKNOWN: it drew {total} labelled "
                f"controls, past the {dom.SAVE_SCAN_LIMIT} this reader will "
                "walk, so the sweep was not run at all. That count is itself "
                "unlike any posting this repo has captured."
            )
        else:
            head = (
                f"WHAT WAS ON THE PAGE IS ONLY PARTLY KNOWN: the sweep over "
                f"{total} labelled controls DID NOT FINISH, so the list below "
                f"is a floor and not an inventory -- {candidates}. The part "
                f"that WAS counted: {split}."
            )
        return f"{lead} {head} {_SAVE_FILTER_NOTE}"

    if not candidates:
        return (
            f"{lead} WHAT WAS ON THE PAGE: {total} labelled controls -- "
            f"{split} -- ALL of them read, and NOT ONE carries a save word. "
            f"{_SAVE_FILTER_NOTE}"
        )

    return (
        f"{lead} WHAT WAS ON THE PAGE: {total} labelled controls -- {split} "
        f"-- ALL of them read. Save-worded controls: {matched}, reading "
        f"{candidates}. THAT IS THE MEASUREMENT THIS REFUSAL EXISTS TO "
        "PRODUCE -- and it is not yet the fix. Which state such a label MEANS "
        "has to be established before it is written into shape.SAVE_LABELS, "
        "because a label mapped to the wrong state points a click at the "
        "opposite action; a name that does not say its own direction is not a "
        f"measurement. {_SAVE_FILTER_NOTE}"
    )


#: THE MARKS OF AN AUTOCOMPLETE FIELD, appended to the one control's own id
#: selector (2026-09-28, the live lane's session 4): ``aria-autocomplete``
#: other than ``none``, a combobox role, or a ``list`` attribute naming a
#: datalist. An editor field carrying any of them stores the entry picked from
#: a list, which a typed value is not, so the write refuses it. See
#: :func:`_live_control`.
_AUTOCOMPLETE_MARKS = (
    ':is([aria-autocomplete]:not([aria-autocomplete="none"]), [role="combobox"], [list])'
)


async def _live_control(
    page: Any, spec: WriteSpec, grant: WriteGrant, anchor: str
) -> Union[tuple[str, str, str], tuple[str, str, str, str]]:
    """GATE 5, per family: re-read the very control, and build its selector.

    Returns ``(state, why, selector)``. The state comes from the CONTROL, on
    the page, right now -- never from the preview -- and the selector is built
    from a label this reader has measured rather than from anything a caller
    supplied.

    For the save pair this is an INDEPENDENT corroboration, because the preview
    took its direction from the saved list and this takes it from the button.
    For ``unfollow_company`` it is not independent -- the preview read the same
    page -- and saying so matters: what it adds there is FRESHNESS and ROW
    IDENTITY, confirming that the row keyed to this company id still exists and
    still carries exactly one unfollow button, which is the precondition a
    click needs and a list read does not.
    """
    if spec.action in NAMED_PROFILE_ACTIONS:
        # THE SAME READER THE PREVIEW USED, ON THE PROFILE ABOUT TO BE PRESSED
        # ON (2026-09-27). ``perform`` has loaded it again through the
        # named-profile door and held the landing to the named segment; this
        # re-reads who the page names and which control is theirs, and the
        # selector is built from the POSITION the page's own script returned
        # -- no name, label or id reaches this process.
        #
        # NO POSITION, AND A STRICT PRESS (the re-checks of 2026-09-27). A
        # ``control >> nth=K`` is re-resolved by Playwright when the element
        # it found is re-rendered while the press waits: page-wide, a
        # stranger's control drawn earlier in the page took position K; scoped
        # to the topcard, one drawn inside the topcard, or a second element
        # whose id ends ``Topcard``, still did. So the state functions require
        # the topcard to hold exactly ONE control of the kind -- the owner's --
        # and the selector is that scope alone, which ``perform`` presses with
        # ``strict=True``: a second match at press time throws, and nothing
        # else is ever pressed in its place.
        reading = await dom.read_named_profile(page)
        if spec.action == "connect_from_profile":
            state, why = named_profile.connect_state(reading)
            if state != named_profile.CONNECT_FROM:
                return (state, why, "")
            return (state, why, dom.topcard_invite_control_selector())
        state, why = named_profile.message_state(reading)
        if state != named_profile.MESSAGE_FROM:
            return (state, why, "")
        return (state, why, dom.topcard_message_control_selector())

    if spec.action == "mark_company_interest":
        # THE SAME READER THE PREVIEW USED, ON THE SAME PAGE: freshness, not a
        # second source. The posting is re-identified first, because the card
        # must open by naming the employer the posting itself names, and the
        # click selector is the module's CONSTANT -- strict mode holds it to
        # the one OFF control in the card (true since lane L5's merge of
        # master 52b55b6: STRICT_PRESS_ACTIONS; the press passed no
        # ``strict=`` before).
        facts = await _read_posting_facts(page, grant.target)
        _interest, state, why = await company_interest.read_state(
            page, company=facts.get("company")
        )
        # THE VERDICT'S OWN STATE DECIDES WHETHER A SELECTOR IS BUILT, not
        # ``spec.from_state``: the origin check against the spec is
        # ``valid_from``'s, in ``perform``, and a second reader of that field
        # here would be one more meaning nobody ruled.
        if state != company_interest.NOT_SIGNALLED:
            return (state, why, "")
        return (state, why, company_interest.OFF_CONTROL_IN_CARD)

    if spec.action in ("set_similar_jobs_alert", "unset_similar_jobs_alert"):
        # THE SAME READER THE PREVIEW USED, ON THE SAME PAGE: freshness, not a
        # second source. The posting is re-identified, the switch re-read in
        # its block, and the toggle trial-pressed again; the selector is the
        # module's CONSTANT, which strict mode holds to the one toggle.
        await _read_posting_facts(page, grant.target)
        _switch, state, why = await job_alert_switch.read_state(page)
        if state not in (job_alert_switch.ALERT_OFF, job_alert_switch.ALERT_ON):
            return (state, why, "")
        trial = await job_alert_switch.trial_press(page)
        if not trial.get("actionable"):
            return (
                UNKNOWN,
                "the switch's toggle did not pass a trial press at click time "
                f"({trial.get('toggles')} toggle(s), {trial.get('error') or 'not actionable'}).",
                "",
            )
        return (state, why, job_alert_switch.TOGGLE)

    if spec.action in search_alert_switch.ACTIONS:
        # THE SAME READER THE PREVIEW USED, ON THE SAME PAGE: freshness, not a
        # second source (lane build-jmn26, J 31). The landing was checked
        # against his search by ``_assert_landed_on_target`` before this ran;
        # the switch is re-read in its one toggle, and the selector is the
        # module's CONSTANT for the arm the reading was taken on (lane jobs7:
        # the AI search's switch, or the classic toggle's), which strict mode
        # holds to the one switch.
        switch, state, why = await search_alert_switch.read_state(page)
        if state not in (search_alert_switch.ALERT_OFF, search_alert_switch.ALERT_ON):
            return (state, why, "")
        return (state, why, search_alert_switch.switch_for(switch))

    if spec.action == "send_recommendations_feedback":
        # THE SAME READER THE PREVIEW USED, ON THE SAME PAGE: freshness, not a
        # second source (lane build-jobs2, J 163). The landing was checked by
        # ``_assert_landed_on_target``; the block is re-read, and the selector
        # is the one button naming his answer inside it, strict at the press.
        reading = await job_feedback.read_block(page)
        state, why = job_feedback.state_of(reading)
        if state != job_feedback.ASKED:
            return (state, why, "")
        return (state, why, job_feedback.press_selector(grant.target))

    if spec.state_from == group_composer.STATE_FROM:
        # THE CLOSED SHARE BOX AND ITS ONE TRIGGER (lane build-msg2, census
        # M C64): the same reading the preview took, on the page the press is
        # about to land on. The selector is the FIRST press only -- the
        # trigger; his words go in only after ``group_composer.opened_gate``
        # finds one empty group composer, and Post only after
        # ``group_composer.post_gate`` reads exactly his words in it.
        box_reading = await group_composer.read_box(page)
        state, why = group_composer.box_state(box_reading)
        if state != group_composer.BOX_CLOSED:
            return (state, why, "")
        return (state, why, group_composer.TRIGGER)

    if spec.state_from == conversation_menu.STATE_FROM:
        # THE TRIGGER, COLLAPSED, IN THE ONE ACTIVE ROW (lane build-msg2): the
        # word cannot be read without opening the menu, and the press below
        # opens it -- then ``conversation_menu.menu_item_gate`` re-reads the
        # word inside it and refuses on the inverse before the item is
        # pressed. So the click-time state is the trigger's own
        # (``click_from_state``), and the selector is the first press only.
        structure = await conversation_menu.read_structure(page)
        state, why = conversation_menu.closed_menu_state(structure)
        if state != conversation_menu.MENU_CLOSED:
            return (state, why, "")
        return (state, why, conversation_menu.ACTIVE_TRIGGER)

    if spec.action == "withdraw_from_group":
        # THE SAME READING AND THE SAME VERDICT THE PREVIEW TOOK, on the Groups
        # page the click is about to land on: freshness, not a second source.
        # The selector returned is the FIRST press only -- the row's
        # disclosure, built from constants and the grant's own digits, which
        # the verdict has just required to match exactly one element; strict
        # mode refuses the click if that stops being true (since lane L5's
        # merge of master 52b55b6: STRICT_PRESS_ACTIONS, both presses; the
        # press passed no ``strict=`` before). The leave item is
        # appended later, by ``group_leave.menu_item_gate``, or not at all.
        # The verdict's own state decides, not ``spec.from_state`` (see the
        # ``mark_company_interest`` arm above for why).
        _facts, state, why = await group_leave.read_state(page, grant.target)
        if state != group_leave.MEMBER:
            return (state, why, "")
        return (state, why, group_leave.disclosure_selector(grant.target))

    if spec.action in invitation_acts.ACTIONS:
        # THE SAME READING AND THE SAME VERDICT THE PREVIEW TOOK, on the tab
        # the press is about to land on: freshness, not a second source (lane
        # build-net2, 2026-11-26). The selector is the one control in the one
        # row the member's link names, built from constants and the grant's
        # own segment, which the verdict has just required to match exactly
        # one element; strict mode refuses the press if that stops being true
        # (STRICT_PRESS_ACTIONS). It is the ONLY press: nothing is appended
        # after it, so nothing in any dialog it draws is ever pressed.
        segment = named_profile.profile_segment(grant.target)
        _facts, state, why = await invitation_acts.read_state(page, spec.action, segment)
        if state != invitation_acts.PENDING:
            return (state, why, "")
        return (state, why, invitation_acts.control_selector(spec.action, segment))

    if spec.action == "mark_not_interested":
        # THE SAME READING AND VERDICT THE PREVIEW TOOK, on the permalink the
        # press is about to land on (lane build-net2, N 154). The selector is
        # the FIRST press only -- the one trigger by LinkedIn's fixed prefix,
        # pressed strictly; "Not interested" is appended later by
        # ``feed_curation.menu_item_gate``, or not at all.
        _facts, state, why = await feed_curation.read_state(page)
        if state != feed_curation.SHOWN:
            return (state, why, "")
        return (state, why, feed_curation.TRIGGER)

    if spec.action == "save_post":
        # THE SAME READING AND VERDICT THE PREVIEW TOOK, on the permalink the
        # press is about to land on (lane msg7, M C36). The selector is the
        # FIRST press only -- the one trigger by LinkedIn's fixed prefix,
        # pressed strictly; "Save" is appended later by
        # ``feed_save.menu_item_gate``, or not at all.
        _facts, state, why = await feed_save.read_state(page)
        if state != feed_save.SHOWN:
            return (state, why, "")
        return (state, why, feed_save.TRIGGER)

    if spec.action == "unsave_post":
        # THE SAME READING AND VERDICT THE PREVIEW TOOK, on the permalink the
        # press is about to land on (lane deletes33's Round T, M C37). The
        # selector is the FIRST press only -- the one trigger, pressed
        # strictly; "Unsave" is appended later by
        # ``feed_unsave.menu_item_gate``, or not at all.
        _facts, state, why = await feed_unsave.read_state(page)
        if state != feed_unsave.SHOWN:
            return (state, why, "")
        return (state, why, feed_unsave.TRIGGER)

    if spec.action == "mark_not_interested_and_undo":
        # THE SAME READING AND VERDICT THE PREVIEW TOOK, mark_not_interested's
        # (lane deletes33's Round T). The selector is the FIRST press only;
        # "Not interested" and "Undo" are appended later by their gates, or
        # not at all.
        _facts, state, why = await feed_curation.read_state(page)
        if state != feed_curation.SHOWN:
            return (state, why, "")
        return (state, why, feed_hide_undo.TRIGGER)

    if spec.action == "update_profile_field":
        # THE ONE SWITCH IN THIS FAMILY, P B9 (2026-09-24): the Premium
        # badge. The fields reader below cannot aim it -- the switch has no
        # accessible name -- so it is aimed by its BLOCK'S TITLE, compared in
        # the page, on the ruling and five conditions recorded at
        # ``profile_editor.PREMIUM_BADGE_TITLE``. Its kind is ``switch``: a
        # click through the one click call site, never a fill.
        badge_field, _, badge_value = grant.target.partition(TARGET_JOIN)
        if badge_field.strip() == profile_editor.PREMIUM_BADGE_TITLE:
            badge = await profile_editor.read_premium_badge(page)
            aim = profile_editor.premium_badge_aim(badge, badge_value.strip())
            if not aim["proceed"]:
                return ("editor_addressed", aim["why"], "")
            return ("editor_addressed", aim["why"], aim["selector"], "switch")

        # AIM FROM THE LIVE CONTROL LIST, never from a remembered selector.
        # ``perform`` has already navigated to the editor, so this reads the
        # controls that are on the page RIGHT NOW and matches the requested
        # field against them. The surface moved once in thirty-six hours; a
        # selector baked at design time would have aimed at whatever replaced
        # it.
        # ``include_dom_id=True`` IS THE ONLY PLACE THIS FLAG IS PASSED, and
        # it is what makes the arm below able to aim at all. The reader's
        # default projection deliberately omits the id so the TOOL path never
        # publishes one; this call is the write path, which needs a selector
        # and never prints what it builds it from.
        reading = await dom.read_self_owned_editor_fields(
            page, include_dom_id=True
        )
        if reading.get("refused"):
            return (UNKNOWN, str(reading.get("reason") or ""), "")

        controls = list(reading.get("fields") or [])
        wanted, _, new_value = grant.target.partition(TARGET_JOIN)
        wanted = wanted.strip()

        matches = [c for c in controls if str(c.get("name") or "") == wanted]
        if len(matches) != 1:
            # NAMING WHAT IT SAW, BUT NOT RAW. This reader returns accessible
            # names UNGATED -- that is its documented nature and the reason it
            # is safe only inside a container measured to be his own. One of
            # the controls in this editor is named by its OWN CONTENT (the
            # headline), which is why that field is refused outright, and a
            # refusal that echoed the list verbatim would publish it while
            # explaining why it would not.
            #
            # So the list is shaped before it is printed: a label route keeps
            # its name, anything named by its own text becomes <opaque>, and
            # the guard gets the last word on either.
            seen = []
            for control in controls:
                name = str(control.get("name") or "")
                source = str(control.get("name_source") or "")
                if source in ("aria-label", "aria-labelledby", "label-for",
                              "label-ancestor") and not shape.looks_name_shaped(name):
                    seen.append(name)
                else:
                    seen.append(shape.CENSUS_OPAQUE)
            return (
                UNKNOWN,
                f"{len(matches)} controls in this editor are named {wanted!r}, "
                f"where exactly one is required. What the editor drew: {seen}. "
                "Aiming at one of several, or at none, would be aiming by "
                "document order -- which is the thing this gate exists not to "
                "do. Nothing was typed.",
                "",
            )

        control = matches[0]

        # THE EMPTY-INTO-REQUIRED REFUSAL. It reads the ``required`` flag the
        # label reader returns, which is a tri-state: True, False, or None for
        # a control that cannot be required at all.
        #
        # IT GUARDS AN EMPTY SET TODAY, and saying so is the point rather than
        # a hedge -- none of the six approved fields has been observed
        # required. It is here because the page moved once in thirty-six hours
        # and because clearing a required field is the one edit whose failure
        # mode is a profile LinkedIn will not let him save, discovered after
        # the value is already gone.
        if control.get("required") is True and not new_value.strip():
            return (
                "editor_addressed",
                f"{wanted!r} is drawn REQUIRED and the requested value is "
                "empty. Emptying a required field is refused rather than "
                "attempted: the old value is gone either way, and what comes "
                "back is a form that will not save.",
                "",
            )

        # THE ADDRESSABLE HANDLE. `dom_id` was added to EDITOR_FIELDS_JS for
        # exactly this: the six editable fields are `label-for` named, so the
        # name is what a human reads and the id is what a write can aim at.
        # NO FALLBACK. A control with no id is refused rather than addressed
        # by position or by text -- both of those are the aiming this gate
        # exists to refuse.
        dom_id = str(control.get("dom_id") or "").strip()
        if not dom_id:
            return (
                "editor_addressed",
                f"{wanted!r} was found exactly once and carries no id, so "
                "there is no way to aim at it that is not positional. "
                "Refused rather than addressed by document order.",
                "",
            )
        # REFUSE, DO NOT SANITISE. An id carrying a member token is one this
        # server does not aim with, and there are two independent ways to be
        # unusable:
        #
        #   IT LOOKS LIKE IDENTITY  -- ``census_substitute`` CHANGES it, which
        #       means it matched a urn, a member path, a company path or a
        #       long digit run. LinkedIn does write ids of that shape
        #       (``ember-view-urn:li:fsd_profile:<id>``).
        #   IT WOULD BREAK THE SELECTOR -- a character that ends the quoting.
        #
        # SANITISING IS NOT THE ALTERNATIVE and would be worse in both cases:
        # a substituted id addresses nothing, so the write would aim at a
        # control that does not exist while reporting success on the fill. A
        # refusal states the situation; a scrubbed id hides it. This is the
        # rule ``dom.comment_submit_selector`` already applies to a shaped
        # name carrying ``<``.
        #
        # NEITHER BRANCH ECHOES THE ID. The one on the left is the thing being
        # refused for possibly carrying identity, so printing it to explain
        # the refusal would be the disclosure the refusal exists to prevent --
        # the same rule ``_comment_submit_gate`` follows when it declines to
        # quote a shaped label.
        if shape.census_substitute(dom_id) != dom_id:
            return (
                "editor_addressed",
                f"the control named {wanted!r} carries a dom id that this "
                "server's own identity substitution CHANGES -- so it matched a "
                "urn, a member or company path, or a long digit run. It is "
                "refused rather than scrubbed, and it is NOT printed here: an "
                "id that failed this check is the one string on this path most "
                "likely to name somebody. Nothing was typed.",
                "",
            )
        if any(bad in dom_id for bad in dom._SELECTOR_UNSAFE):
            return (
                "editor_addressed",
                f"the control named {wanted!r} carries a dom id containing a "
                "character that would end the selector's own quoting, so no "
                "safe selector can be built from it. Refused rather than "
                "escaped: an escaping rule is a second predicate nobody has "
                "reviewed. Nothing was typed.",
                "",
            )
        if control.get("disabled") is True:
            return (
                "editor_addressed",
                f"{wanted!r} is drawn disabled. A disabled control is not "
                "typed into to find out what happens.",
                "",
            )
        # AN AUTOCOMPLETE FIELD IS REFUSED, NEVER TYPED INTO (2026-09-28, the
        # live lane's session 4). His editor draws Country/Region, City and
        # Industry as inputs carrying ``aria-autocomplete`` (measured live):
        # what LinkedIn STORES is the entry picked from its list, and this
        # write types text -- what LinkedIn would store from typed text is not
        # measured. So a control carrying ``aria-autocomplete`` (other than
        # ``none``), a combobox role or a ``list`` attribute is refused before
        # anything is typed. Counted in the page, on the one control the id
        # names; nothing is read out.
        if coerce.as_count(await page.locator("#" + dom_id + _AUTOCOMPLETE_MARKS).count()):
            return (
                "editor_addressed",
                f"{wanted!r} is drawn as an AUTOCOMPLETE field: LinkedIn stores "
                "the entry picked from its list, and this write only types "
                "text, so what it would store is not measured. Refused rather "
                "than typed into. Nothing was typed.",
                "",
            )

        # WHICH MUTATION THIS CONTROL TAKES, decided HERE because this is where
        # the control was read. ``dom.aria_role_of`` sets the pattern: a kind
        # is derived from the row that was measured, never guessed at the call
        # site from a selector string.
        #
        # A FOURTH ELEMENT RATHER THAN A WIDER TUPLE EVERYWHERE. The other
        # eight arms answer a question that has one answer -- their control is
        # clicked -- and rewriting all of them to say "click" would be eight
        # chances to typo inside the function that presses things. ``perform``
        # unpacks with a star and defaults to a click, so only the arm that
        # has something new to say says it.
        tag = str(control.get("tag") or "").lower()
        kind = "select_option" if tag == "select" else "fill"
        # THE CLEAR'S OWN PRECONDITION (2026-10-10, census row P A8), read
        # HERE because this is where the control was read, on the page about
        # to be typed into -- never at the preview. A clear types the empty
        # string, so its control must be a typed one; its record must still
        # be live; and the field must hold EXACTLY what this server's own
        # write typed into it. THIS SERVER ONLY CLEARS WHAT IT WROTE: a field
        # changed since is refused with nothing typed, and the refusal names
        # no value. See ``field_restore.clear_verdict``.
        cleared = ""
        if _is_clear_target(spec, grant.target):
            try:
                current, _how = await _editor_value_of(page, wanted, when="before the clear")
            except Exception:  # noqa: BLE001 - an unread field is refused, below
                current = None
            proceed, cleared = field_restore.clear_verdict(wanted, current, kind)
            if not proceed:
                return ("editor_addressed", cleared, "")
            cleared = " " + cleared
        return (
            "editor_addressed",
            f"the editor drew exactly one control named {wanted!r}, it is "
            f"enabled, it carries an id to aim at, and it is a {tag!r} so this "
            f"write would {kind}. Read live from the page this write would act "
            f"on, not from the preview.{cleared}",
            "#" + dom_id,
            kind,
        )

    if spec.action == "set_admitted_setting":
        # THE SAME READER THE PREVIEW USED, ON THE SAME PAGE (lane S,
        # 2026-10-10): freshness, not a second source. The control is re-read
        # by its exact label, the origin checked by ``valid_from``, and the
        # press built from the ROLE the reading found -- a switch by its own
        # name, a radio group on the radio named for the destination, a
        # select through ``perform``'s one select_option site. The kind
        # returned is "click" or "select_option", NEVER "switch": that kind
        # routes a press into the profile editor's save gate.
        _admitted, control, destination = settings_writer.resolve_target(
            grant.target, TARGET_JOIN
        )
        reading = await settings_writer.read_control(page, control)
        state, why = settings_writer.state_of(reading, control, served=True)
        if state == UNKNOWN:
            return (UNKNOWN, why, "")
        ok, refusal = valid_from(spec, state, grant.target)
        if not ok:
            return (state, refusal + " " + why, "")
        selector, kind = settings_writer.press_for(control, destination, reading)
        if control.kind == settings_writer.RADIO_GROUP:
            # THE LABEL IS PRESSED ONLY IF IT IS BOUND to the radio named for
            # the destination -- ``<label for>`` equal to that radio's id, one
            # such label -- read here, immediately before the press, as
            # ``update_setting`` reads it (``dom.read_radio_label_binding``).
            # The input itself is covered on LinkedIn's settings radios
            # (measured, ``dom.settings_radio_label_selector``).
            binding = await dom.read_radio_label_binding(page, "radio", destination)
            if binding.get("bound") is not True:
                return (
                    state,
                    "the radio named for the destination has no single label "
                    "bound to it by its id, and LinkedIn covers a settings "
                    "radio's input, so there is nothing this writer may press. "
                    + why,
                    "",
                )
        return (state, why, selector, kind)

    if spec.action == "update_setting":
        # THE SAME READER THE PREVIEW USED, ON THE SAME PAGE -- so this is
        # FRESHNESS rather than a second source, and it is labelled that way
        # here for the reason ``follow_company``'s branch is: a gate that
        # implied two independent readings when it took one would be
        # overstating its own evidence.
        #
        # NO NEW SCRIPT AND NO NEW WAIVER. ``_read_dark_mode`` calls
        # ``dom.read_surface_census``, which is declared and scanned, and this
        # calls ``_read_dark_mode``.
        facts, state, why = await _read_dark_mode(page, spec)
        if state == UNKNOWN:
            return (UNKNOWN, why, "")
        ok, refusal = valid_from(spec, state, grant.target)
        if not ok:
            # No selector, so ``perform`` stops. Returning the state and the
            # reason rather than raising keeps the refusal in one place.
            return (state, refusal + " " + why, "")
        # THE ROLE IS READ, NOT ASSUMED, and this is what ``input_type`` was
        # added to the census for. An ``<input>``'s ARIA role is decided by
        # its type -- ``radio`` and ``checkbox`` are two different roles
        # wearing one tag -- and the accessible-name selector engine needs the
        # role spelled correctly or it matches nothing. Six readings of this
        # page establish three checkable inputs; NONE of them establishes
        # which of the two types they are, because the census's ``checked``
        # gate admits both. So it is read here, off the row about to be
        # clicked, and an unexpected type refuses rather than guessing.
        rows = [
            row
            for row in facts.get("rows", [])
            if str(row.get("shape") or "").strip().casefold()
            == anchor.strip().casefold()
        ]
        if len(rows) != 1:
            return (
                state,
                f"{len(rows)} controls on this page are named {anchor!r} and "
                "exactly one is required: at zero the destination is not "
                "rendered and at two or more choosing between them would be "
                "choosing by position. " + why,
                "",
            )
        role = dom.aria_role_of(rows[0])
        # CHECKED AGAINST THE MAPPED SET, not merely against ``None``, and the
        # difference is whether this branch can fire at all. ``_read_dark_mode``
        # only ever yields rows whose ``checked`` is not ``None``, and an
        # ``<input>`` gets one only when its type is radio or checkbox -- both
        # mapped -- so a ``None`` role cannot arrive from an input and the
        # branch would have been unreachable. WHAT CAN ARRIVE is an element
        # carrying ``aria-checked``: a ``div[role=switch]`` named for the
        # destination is a checkable row whose role this package maps nothing
        # from. Without this it reaches ``named_role_selector``, which RAISES
        # rather than refusing -- a safe failure wearing the wrong shape, and
        # one that skips ``wrong_state_note``.
        if role not in set(dom.INPUT_TYPE_ROLES.values()):
            return (
                state,
                f"the control named {anchor!r} is a "
                f"{str(rows[0].get('tag') or '?')!r} carrying role {role!r}, "
                "which is not a shape this server has seen this setting "
                "rendered as. Six readings of this page found three checkable "
                "INPUTS; a control that is something else -- a switch, a "
                "div wearing aria-checked -- is refused rather than clicked, "
                "because what a wrong role produces here is a selector that "
                "matches nothing or matches something else. " + why,
                "",
            )
        # AIM AT THE LABEL, NOT THE INPUT -- measured 2026-09-03, after the
        # first live fire came back clicks_made: 0 with the input resolved
        # correctly and every click intercepted by a decorative div. The role
        # check above still runs and still refuses an unmeasured shape: what
        # changed is only WHICH element carrying that name gets pressed. See
        # dom.settings_radio_label_selector for the two candidates measured
        # and why a direct label[for=] query refuted the inference drawn from
        # the census's name_source.
        # AND THE BINDING IS VERIFIED BEFORE THE SELECTOR IS HANDED BACK.
        #
        # The builder matches a label by its TEXT, which is a naming relation.
        # What moves a radio is <label for=X> binding to the control with id X,
        # which is an ACTIVATION relation. They look identical on a page and
        # only one of them does anything -- confusing them is what cost this
        # round, so the second is read rather than inferred.
        #
        # IT PASSES TODAY, measured on all three radios. It is here because
        # nothing in the markup requires it to keep passing, and because the
        # failure it catches is the one that looks like success: a label with
        # the right text and no 'for' would click cleanly and set nothing.
        # THE LABEL AIM APPLIES TO RADIOS ONLY, because a radio is the only
        # shape whose input was MEASURED unclickable. On 2026-09-03 the live
        # dark-mode page covered its three radio inputs with a decorative div
        # and every click was intercepted; that is the defect this route
        # exists for. NOTHING HAS MEASURED A CHECKBOX ON THIS SURFACE, and
        # applying a radio's remedy to a shape nobody has read would be the
        # same guess this arm refuses everywhere else -- it was applied to
        # every checkable role for about an hour and three tests said so.
        if role != "radio":
            return (state, why, dom.named_role_selector(role, anchor))

        binding = await dom.read_radio_label_binding(page, role, anchor)
        if not binding["bound"]:
            return (
                state,
                "the control is in the right state and this server will not "
                "press its label: " + str(binding["why"]) + " " + why,
                "",
            )
        return (
            state,
            why + " " + str(binding["why"]),
            dom.settings_radio_label_selector(anchor),
        )

    if spec.action == "comment_on_item":
        # THE FILL TARGET. There is no emptiness check to make here and the
        # absence is deliberate: publish_post can tell an empty composer from
        # a full one because its submit is DISABLED while empty, and this
        # surface has no such signal -- which is the same measured fact that
        # forces the delta gate. So this checks what it can (exactly one
        # editor, on a page drawing the comment affordance) and leaves the
        # submit question to the gate that runs after the fill.
        reading = await dom.read_comment_surface(page)
        if reading.get("error"):
            return (UNKNOWN, str(reading["error"]), "")
        editors = coerce.as_count(reading.get("editors"))
        if editors != 1:
            return (
                UNKNOWN,
                f"{editors} comment editor(s) rendered on this permalink, "
                "where exactly one is the shape measured on 2026-09-01. Zero "
                "is a page that had not arrived -- an absent editor is "
                "UNKNOWN and never an empty comment box.",
                "",
            )
        names = dict(reading.get("names") or {})
        affordances = coerce.as_count(names.get(dom.COMMENT_CONTROL_NAME, 0))
        return (
            "comment_control_present",
            "the permalink drew exactly one editor named "
            f"{dom.COMMENT_EDITOR_LABEL!r}, and "
            f"{affordances} control(s) named {dom.COMMENT_CONTROL_NAME!r} "
            "were counted BEFORE anything was typed -- which is the baseline "
            "the delta gate will diff against after the fill. Note this "
            "server cannot tell whether the box is already empty: on this "
            "surface nothing changes state with content, which is the whole "
            "reason a delta is needed.",
            dom.comment_editor_selector(),
        )

    if spec.action == "send_attachment":
        # LANE U: THE FILE INPUT, MEASURED ON THE PAGE ABOUT TO RECEIVE IT.
        # The landing was held to the named thread id before this; first the
        # reply box must read EMPTY with Send DISABLED -- nothing, words or an
        # earlier attachment, waiting to go with the file -- then exactly one
        # input must sit beside the label for the file's kind, declaring what
        # that input was measured to declare. The fourth element says this
        # control was READ and is a file input, which is what perform's
        # control check requires before it hands anything over.
        reading = await threads.read_thread(page)
        state, why = threads.reply_state(reading)
        if state != "reply_box_empty":
            return (UNKNOWN, why, "")
        upload = _file_component_of(spec, grant.target)
        family = attachments.read_once(upload).family
        inputs = await attachments.read_reply_inputs(page, family)
        aimed, aim_why = attachments.aim_verdict(inputs)
        if not aimed:
            return (UNKNOWN, aim_why, "")
        return (
            "reply_box_empty",
            f"{why} And {aim_why}",
            attachments.input_selector(inputs["input_label"]),
            UPLOAD_CONTROL_KIND,
        )

    if spec.action == "send_reply":
        # THE REPLY BOX, RE-READ ON THE PAGE ABOUT TO BE TYPED INTO. The
        # landing was already held to the named thread id by
        # ``_assert_landed_on_target``; this is the box itself, by the same
        # verdict the preview used, so the two readings cannot disagree about
        # what "empty" means. HIS WORDS ARE PASSED SINCE 2026-09-28 21:08: the
        # draft rule asks whether the box already holds exactly them, compared
        # in this process as the send gate compares them; a boolean crosses.
        reading = await threads.read_thread(page, text=_text_component_of(spec, grant.target))
        state, why = threads.reply_state(reading)
        if state not in ("reply_box_empty", threads.REPLY_WORDS_IN_PLACE):
            return (UNKNOWN, why, "")
        return (state, why, threads.REPLY_EDITOR_SELECTOR)

    if spec.action == "publish_post":
        # THIS RETURNS THE FILL TARGET, not a click target. perform routes it
        # into fill_plan rather than click_plan for anything in
        # TYPING_ACTIONS, and the publish control is reached only through
        # _publish_submit_gate afterwards.
        reading = await dom.read_post_composer(page)
        if reading.get("error"):
            return (UNKNOWN, str(reading["error"]), "")
        editors = coerce.as_count(reading.get("editors"))
        submits = coerce.as_count(reading.get("submits"))
        if editors != 1 or submits != 1:
            return (
                UNKNOWN,
                f"the composer drew {editors} editor(s) and {submits} publish "
                "control(s), where exactly one of each is the shape measured "
                "on three agreeing readings. Zero of either is a page that "
                "had not arrived, which is UNKNOWN and never an empty "
                "composer.",
                "",
            )
        if reading.get("submit_enabled") is not False:
            # THE COMPOSER IS NOT EMPTY, AND THIS REFUSES RATHER THAN TYPING.
            #
            # page.fill REPLACES a field's contents. The publish control is
            # measured DISABLED on an empty composer, so an ENABLED one means
            # something is already in the box -- a draft LinkedIn restored,
            # most likely his. Filling over it would destroy text this server
            # never saw and cannot recover, and it would do so silently.
            #
            # There is no reachable surface on which such a draft could be
            # inspected first: 17 candidate draft-listing addresses were run
            # against the read boundary on 2026-08-31 and all 17 refused.
            return (
                UNKNOWN,
                "the publish control is already ENABLED before anything was "
                "typed, which on this surface means the composer is NOT "
                "empty -- it is measured disabled when it is. Something is in "
                "that box, most likely a draft LinkedIn restored, and this "
                "gate will not type over content it cannot read back or "
                "restore. Open the composer yourself and clear it.",
                "",
            )
        return (
            "composer_present",
            "the composer drew exactly one editor named "
            f"{dom.POST_EDITOR_LABEL!r} and exactly one publish control named "
            f"{dom.POST_SUBMIT_NAME!r}, and that control is DISABLED -- which "
            "on this surface is what an empty composer looks like, so there "
            "is nothing here to type over.",
            dom.post_editor_selector(),
        )

    if spec.action == "send_invitation":
        # THE LINK AIM, RE-TAKEN ON THE PAGE ABOUT TO BE PRESSED (2026-09-27,
        # lane L5): the card linking to his profile, and to nobody else, holding
        # one invitation control -- counted in the page by the selector below,
        # which is then the press, strictly (STRICT_PRESS_ACTIONS). No label
        # is read here: the label is the preview's alone. Until 2026-09-27 this
        # was his WORD compared against labels, and the press a position.
        segment = named_profile.profile_segment(grant.target)
        reading = await dom.read_invitation_rail(page, segment)
        if coerce.as_count(reading.get("controls")) < 1:
            return (
                UNKNOWN,
                "no invitation control rendered on the page about to be "
                "pressed; the rail need not be drawn, so nothing is pressed.",
                "",
            )
        verdict, why = aim_invitation_by_link(reading, segment)
        if verdict != INVITE_AIMED:
            return (UNKNOWN, why, "")
        return (
            "invite_control_present",
            why,
            dom.rail_invite_control_selector(segment),
        )

    if spec.action == "react_to_item":
        # THE PERMALINK DRAWS EXACTLY ONE, which is the whole reason this
        # action is aimed at a permalink and not at the feed. The feed and his
        # profile draw eight, and choosing among eight would be choosing by
        # position -- the objection that blocked this action until the
        # permalink was admitted.
        reading = await dom.read_reaction_surface(page)
        # THE SAME PURE READER AS THE PREVIEW (_read_item_permalink), so the
        # two ends of this write cannot read one page two ways.
        state, drawn = dom.reaction_toggle_state(reading)
        if state == "unknown":
            return (
                UNKNOWN,
                f"{drawn} reaction control(s) rendered on this permalink "
                "and exactly one is the only shape this gate can act on. Zero "
                "means the page had not drawn the item -- an absent control "
                "is UNKNOWN and never 'no reaction' -- and more than one means "
                "this is not the single-item render it was measured to be, so "
                "pressing either would be picking by position.",
                "",
            )
        if state == "unmeasured_off":
            return (
                UNKNOWN,
                "the one reaction control wears an OFF label this server has "
                "never measured (the 'React' family), and a click is never "
                "aimed at an inferred label.",
                "",
            )
        if state == "reacted":
            return (
                "reacted",
                "the one reaction control on this permalink wears an ON "
                "label, so this item already carries a reaction. This action "
                "is valid only from the un-reacted state. The ON label names "
                "the kind (measured: 'Reaction button state: Like', 'Unreact "
                "Like'), but this action has no reading of which kind it "
                "would be declining to overwrite beyond that name.",
                "",
            )
        return (
            "no_reaction",
            "the one reaction control on this permalink reads "
            f"{dom.REACTION_OFF_LABEL!r}, read off the very control the click "
            "will land on, after the click url was loaded. LinkedIn writes "
            "the toggle state into this name, so this is the control stating "
            "its own state rather than an inference from anything around it.",
            dom.reaction_control_selector(),
        )

    if spec.action == "withdraw_reaction":
        # THE INVERSE (lane NP, 2026-10-10). The same one-toggle reading as
        # the reaction, and the press aimed at the EXACT measured ON name the
        # toggle wears -- built from the module's constant, never from a
        # string the page wrote. An OFF toggle is the wrong state (pressing it
        # would REACT); an ON toggle of a kind nobody measured is refused.
        reading = await dom.read_reaction_surface(page)
        state, drawn = dom.reaction_toggle_state(reading)
        if state != "reacted":
            return (
                state if state in ("no_reaction",) else UNKNOWN,
                f"{drawn} reaction control(s) on this permalink, reading "
                f"{state!r}: a withdrawal presses only the one ON toggle, and "
                "pressing an OFF one would REACT under his name.",
                "",
            )
        measured = dom.measured_on_label(reading, await dom.read_measured_on_labels(page))
        if measured is None:
            return (
                UNKNOWN,
                "the one reaction control is ON in a name this server has not "
                "measured, and a click is never aimed at an inferred label.",
                "",
            )
        return (
            "reacted",
            f"the one reaction control on this permalink wears {measured!r}, a "
            "MEASURED ON name, read off the very control the click will land "
            "on, after the click url was loaded.",
            'button[aria-label="' + measured + '"]',
        )

    if spec.action == "follow_company_page":
        # THE SAME READING AND THE SAME VERDICT THE PREVIEW TOOK, on the page
        # the click is about to land on -- so this is FRESHNESS, not a second
        # source, and it says so for the reason ``follow_company``'s arm does.
        # It is also where the IDENTITY is re-established after the redirect:
        # the verdict refuses unless the Page's own people-search link names
        # ``grant.target``, so a page LinkedIn redirected somewhere else is not
        # pressed on the strength of the url it was asked for.
        #
        # THE SELECTOR IS A CONSTANT. The verdict has just required it to match
        # exactly one element, and nothing the page wrote is spliced into it --
        # Playwright's strict mode refuses the click if that stops being true
        # between here and the press (since lane L5's merge of master 52b55b6:
        # STRICT_PRESS_ACTIONS; the press passed no ``strict=`` before).
        #
        # SINCE 2026-10-10 IT IS THE BOUND CONTROL'S SELECTOR, not "the one
        # follow control in the main column": the live lane measured another
        # entity's control there (sessions 8 and 9). SINCE 2026-10-26 (the
        # fixes lane's N 47 repair) IT IS THE TOP CARD'S: an unfollowed Page
        # draws its OWN control twice, both bound (session 10), and the
        # verdict now requires exactly one match of
        # ``COMPANY_PAGE_TOPCARD_FOLLOW_CONTROL`` -- the bound control alone
        # in its own heading card.
        reading = await dom.read_company_page_follow(page)
        _facts, state, why = company_page_follow_verdict(reading, grant.target)
        if state != spec.from_state:
            return (state, why, "")
        return (state, why, dom.COMPANY_PAGE_TOPCARD_FOLLOW_CONTROL)

    if spec.action == "unfollow_company":
        control = await dom.read_unfollow_control(page, grant.target)
        count = coerce.as_count(control.get("count"))
        label = str(control.get("label") or "")
        if count == 0:
            return (
                UNKNOWN,
                f"no unfollow control for company {grant.target} is on this "
                "page. That is NOT evidence he has stopped following them: "
                "this surface renders part of the list and has no pagination "
                "control, so a row that is not drawn and a Page that is not "
                "followed look identical from here.",
                "",
            )
        if count > 1:
            return (
                UNKNOWN,
                f"{count} unfollow controls resolved for company "
                f"{grant.target}. A company id must select exactly one row; "
                "more than one means the row scoping matched across rows, and "
                "picking either would be picking by position.",
                "",
            )
        # ON THE REFUSAL PATH THE LABEL IS SHAPED, NEVER QUOTED, since
        # 2026-09-23. This ``why`` is the one ``perform`` raises with when the
        # click is refused, and it used to print the control's whole
        # accessible name -- ``Click to stop following <Page>`` on the real
        # surface -- inside a WriteAttemptError bound for ``server._error``. A
        # value the page chose is not allowed into an exception
        # (ERROR-MESSAGE-RULED-AT-THE-RAISE). It still NAMES WHAT IT SAW, the
        # way a refusal here must: LinkedIn's own UI words verbatim, every
        # other word reduced to its length -- see :func:`_label_shape`.
        #
        # THE SUCCESS PATH STILL QUOTES IT, and that is not an oversight: on
        # that branch the state is ``following`` and a selector is built, so
        # ``perform``'s refusal cannot fire and the sentence is never raised.
        if not label.startswith(anchor):
            return (
                UNKNOWN,
                f"the control's accessible name reads {_label_shape(label)!r} "
                "(LinkedIn's own UI words kept, every other word reduced to its "
                f"length), which does not begin {anchor!r}. That prefix is the "
                "whole of the evidence that pressing it stops a follow rather "
                "than starting one, so an unrecognised label is refused rather "
                "than interpreted.",
                "",
            )
        return (
            "following",
            f"the row for company {grant.target} draws exactly one control and "
            f"it is labelled {label!r}, which states the inverse action.",
            dom.unfollow_control_selector(grant.target),
        )

    if spec.action == "follow_company":
        # WITHOUT THIS BRANCH FOLLOW WOULD READ THE SAVE BUTTON, which is the
        # exact defect apply carried until 2026-08-26 and the reason this was
        # written BEFORE follow_company was added to PERFORMABLE rather than
        # after. Gate 5 exists to re-read THE VERY CONTROL the click will land
        # on; corroborating a different button on the same page is not a
        # weaker version of that, it is a different check wearing its name.
        #
        # NOT INDEPENDENT of the preview, and saying so matters. The preview
        # read this same control on this same page -- ``state_from`` is
        # ``posting_page`` -- so what this adds is FRESHNESS, not a second
        # source. It is still worth taking: a posting hydrates after it lands,
        # and the follow control is measured to be absent before it settles
        # and present after, so the reading at click time is the one that
        # describes the button about to be pressed.
        control = await dom.read_follow_control(page)
        verdict = shape.posting_follow_state(control)
        state = str(verdict.get("state") or UNKNOWN)
        why = str(verdict.get("why") or "")
        if state != spec.from_state:
            # No selector, so the caller stops. Returning the state and the
            # reason rather than raising keeps the refusal in one place --
            # perform() prints spec.wrong_state_note beside it.
            return (state, why, "")
        if control.get("form") == "prefixed":
            # THE RELABELLED CONTROL, pressed through a CONSTANT selector. The
            # verdict accepted exactly one bound control in the card, and
            # Playwright's strict mode refuses a click whose selector matches
            # more -- so no page string is spliced into what is pressed.
            # CORRECTED AT LANE L5'S MERGE OF MASTER 52b55b6 (2026-09-27), in
            # what it rests on: the press passed no ``strict=`` until then, so
            # the strict half was not so; it is now (STRICT_PRESS_ACTIONS) BY
            # CONSTRUCTION, not by a measured press. NO FIXTURE DRAWS THIS
            # FORM -- ``dom.POSTING_FOLLOW_IN_CARD`` counts 0 on every one of
            # the 33 fixture files -- and no test has ever pressed it.
            return (state, why, dom.POSTING_FOLLOW_IN_CARD)
        label = anchor_label_for(spec) or ""
        return (state, why, dom.follow_control_selector(label))

    if spec.action == "apply_job":
        # WITHOUT THIS BRANCH APPLY READ THE SAVE BUTTON. The fall-through
        # below is the save family's, and gate 5 is supposed to re-read THE
        # VERY CONTROL the click will land on -- so for apply it has to be the
        # apply control or the gate is corroborating the wrong element.
        control = await dom.read_apply_control(page)
        verdict = shape.apply_route(
            control.get("label"),
            control.get("href"),
            count=coerce.as_count(control.get("count")),
            job_id=grant.target,
            link_target=control.get("link_target"),
        )
        route = str(verdict.get("route") or UNKNOWN)
        why = str(verdict.get("why") or "")
        if route != "linkedin_apply":
            # Includes the OFF-SITE route, and that refusal is the important
            # one: an off-site posting hands the application to a third party
            # on their domain under their terms. Returning no selector is what
            # stops it, since the caller requires one.
            return (route, why, "")
        return ("linkedin_apply", why, dom.LINKEDIN_APPLY_CONTROL)

    # GATE 5a: WAIT FOR THE CONTROL, DO NOT BET ON A DURATION.
    #
    # Until 2026-08-30 this read fired whenever the navigation's flat settle
    # happened to end, and two live redemptions ninety seconds apart read
    # 2 then 1 labelled controls on a posting that renders seven -- a count
    # that MOVED, which a renamed control cannot do. Costs nothing on a page
    # that is already drawn: an attached element satisfies the wait at once.
    waited = await dom.wait_for_save_control(page, dom.SAVE_READY_TIMEOUT_MS)

    control = await dom.read_save_control(page)
    verdict = shape.save_state(
        control.get("label"), count=coerce.as_count(control.get("count"))
    )
    state = str(verdict.get("state") or UNKNOWN)
    why = str(verdict.get("why") or "")
    if state == UNKNOWN:
        # A REFUSAL THAT REPORTS NOTHING IT SAW MAKES GUESSING THE ONLY WAY
        # FORWARD, and on a toggle a guessed label performs the opposite
        # action -- which is the failure this whole gate exists to prevent.
        # So the reading that is about to refuse goes and looks again, wider,
        # and prints what is there. See dom.read_save_candidates for why a
        # second read is required rather than a better print of the first.
        #
        # ON THE UNKNOWN BRANCH ONLY. A state that came back KNOWN and merely
        # wrong was read off a label the message already names, and paying for
        # a second sweep to repeat it would be spending round trips on prose.
        reading = await dom.read_save_candidates(page)
        why = f"{why} {_save_candidates_note(reading, waited=waited)}"
    return (state, why, dom.save_control_selector(anchor))


async def _editor_values_or_refusal(page: Any) -> dict[str, Any]:
    """The open editor's values reading, or a refusal that names only the
    exception's TYPE -- so a wait that polls it never raises (2026-09-28)."""
    try:
        return await dom.read_self_owned_editor_values(page)
    except Exception as exc:  # noqa: BLE001 - the TYPE is the whole report
        return {"refused": "read_failed", "reason": type(exc).__name__}


async def _editor_value_of(
    page: Any, field: str, *, when: str = "after the write"
) -> tuple[Optional[str], str]:
    """The current value of ONE named control in the open editor.

    ``when`` IS PART OF THE ANSWER, added 2026-09-24. Both readings -- the
    prior value, taken BEFORE the change, and the verification, taken after it
    -- came back saying "read live from the editor after the write", so the
    restore block described the value it was protecting as having been read
    after it was overwritten.

    Returns ``(value, why)``; ``value`` is None when it could not be read, and
    None is never collapsed into an empty string -- "I could not read it" and
    "it is empty" are the two answers this package refuses to conflate, and
    they are the two that matter most on a restore.

    NOT A SECOND SURFACE, AND IT SAYS SO. The editor is the only place this
    value lives, so this is a FRESH READ of the same page rather than an
    independent corroboration. ``update_setting``'s branch makes the same
    distinction for the same reason: a gate that implied two readings when it
    took one would be overstating its own evidence.

    FOR A SELECT IT RETURNS THE OPTION'S RENDERED TEXT, not the value
    attribute -- which is what makes the restore exact. The same string is
    what ``select_option(label=...)`` matches, what the preview printed, and
    what he agreed to.
    """
    reading = await dom.read_self_owned_editor_values(page)
    if reading.get("refused"):
        return (None, str(reading.get("reason") or "the editor could not be read."))
    records = [
        record
        for record in (reading.get("fields") or [])
        if str(record.get("name") or "") == field
    ]
    if len(records) != 1:
        return (
            None,
            f"{len(records)} controls named {field!r} carry a value, where "
            "exactly one is required.",
        )
    value = records[0].get("value")
    if value is None:
        return (None, f"{field!r} was found but its value could not be read.")
    return (str(value), f"read live from the editor {when}.")


async def _verify_after(
    navigator: Any,
    page: Any,
    spec: WriteSpec,
    grant: WriteGrant,
    observation: Observation,
    prior_value: Optional[str] = None,
    opened: Optional[dict[str, Any]] = None,
    typed: bool = False,
    badge_before: Optional[dict[str, Any]] = None,
    curation_before: Optional[dict[str, Any]] = None,
    curation_attempted: Optional[bool] = None,
    witness: Optional[dict[str, Any]] = None,
    first_contact_after: Optional[dict[str, Any]] = None,
    send_attempted: Optional[bool] = None,
    menu_item_attempted: Optional[bool] = None,
    save_before: Optional[dict[str, Any]] = None,
    save_attempted: Optional[bool] = None,
    undo_before: Optional[dict[str, Any]] = None,
    undo_attempted: Optional[bool] = None,
) -> tuple[str, str, str]:
    """Read whether it landed, and read it somewhere the click did not reach.

    Returns ``(state, why, read_from_url)``.

    ``opened`` and ``typed`` (2026-09-27) carry what a named-person Message
    press opened and whether his words were entered: that action's SENT
    verdict diffs against the count taken when the composer opened, and
    "nothing was typed" is its strongest negative.

    THE SAVE PAIR gets the ideal shape: the click happens on the posting and
    the confirmation is read off the saved list, a different surface entirely,
    carrying LinkedIn's own per-tab count.

    APPLY GETS THE SAME SHAPE ON A DIFFERENT TAB, since 2026-08-31, and until
    then it got the saved one. That was not a wrong string but a check that
    could not pass: apply's ``to_state`` is ``"applied"`` and the saved read
    returns ``saved`` / ``not_saved`` / ``unknown``, so the comparison was
    false on every reading it could take. It reads ``?stage=applied`` now, by
    the same reconciliation -- absence counts only when LinkedIn's own tab
    count says the whole list was drawn, which matters more here than on the
    saved tab: reporting an unreconciled absence would be telling him an
    IRREVERSIBLE act did not happen when the row is merely below the fold.

    THE UNFOLLOW DOES NOT, AND THIS SAYS SO INSTEAD OF IMPLYING OTHERWISE.
    There is exactly one surface that lists followed Pages, so the
    confirmation comes from RELOADING it -- a fresh navigation and a fresh
    render from LinkedIn, which is materially stronger than reading a button
    that redrew itself in place, and weaker than an independent surface. To
    stop the row's mere absence from carrying the verdict on a list that is
    never complete, the evidence is LINKEDIN'S OWN STATED TOTAL: the row must
    be gone AND the count must have dropped by exactly one. A row that vanished
    while the total held is a row that scrolled out of a partial list, and it
    is reported as unknown.

    A DECLARED-UNVERIFIABLE ACTION RETURNS BEFORE ANY OF THAT, added
    2026-09-01. It does not navigate, does not read, and does not compare --
    it returns ``UNKNOWN`` carrying the declaration's own words. THAT ORDER IS
    THE SAFETY PROPERTY, not a shortcut: the failure this replaces was a
    comparison that ran, could not pass, and reported its own failure as
    though it were a finding. An action that has nothing to check must reach
    NO comparison at all, because a comparison that exists is a comparison
    somebody will later read as evidence.
    """
    if spec.unverifiable is not None:
        return (
            UNKNOWN,
            spec.unverifiable.why_it_cannot
            + " This is a DECLARED unverifiable outcome, not a check that "
            "failed: nothing was read and nothing was compared, because there "
            "is nothing that could answer it. "
            + spec.unverifiable.what_he_must_do,
            "",
        )
    # EVERY BRANCH BELOW THAT RE-NAVIGATES FORMATS ``spec.url_template``, and
    # until 2026-09-02 none of them checked it first. That was safe, and it was
    # safe BY COINCIDENCE: all ten performable actions happen to carry a url,
    # and nothing anywhere requires that. It is the same accident found four
    # times elsewhere the same day -- three assertions and one derived safety
    # property encoding "unperformable implies unaddressed" -- running in the
    # OPPOSITE direction here: "performable implies addressed".
    #
    # An action made performable without a url would not have been refused. It
    # would have raised AttributeError on ``None.format`` from inside the
    # verification step, AFTER the click had already happened -- reporting a
    # crash where a boundary belongs, on the one code path where the operator
    # most needs to know what did and did not occur.
    if spec.url_template is None:
        raise WriteAttemptError(
            f"{spec.action!r} is performable and has no url_template, so the "
            "outcome cannot be verified: there is no surface to re-read. This "
            "is refused rather than attempted because the alternative is an "
            "AttributeError raised after the write has already landed. Give "
            "the action a measured surface, or declare the outcome "
            "unverifiable on its spec and say why."
        )
    if spec.action in (
        "set_conversation_muted",
        "unset_conversation_muted",
        "mark_conversation_unread",
        "set_conversation_archived",
    ):
        # THE FOUR NAMES ARE WRITTEN OUT, as every branch here writes its own:
        # ``tests/test_unverifiable_outcomes.py`` reads this function for
        # literal action names (lane build-msg2, 2026-11-26). Delete is not
        # here: it is RECEIPT-ONLY and declares so on its spec.
        #
        # THE MENU, READ AGAIN BY THE SANCTIONED PREVIEW PRESS -- on a FRESH
        # render of the conversation's own address, except for the read mark,
        # which is read IN PLACE: a load is believed to mark a conversation
        # read, which would undo the act being checked. An item the gate
        # refused was never pressed, and that answer needs no reading at all.
        url = str(spec.url_template).format(target=url_target_of(spec, grant.target))
        if not menu_item_attempted:
            state, why = conversation_menu.verification_verdict(
                {}, spec.action, item_pressed=False
            )
            return (state, why, "")
        if not conversation_menu.act_for(spec.action).fresh_load:
            reading = await conversation_menu.preview_press(page)
            state, why = conversation_menu.verification_verdict(
                reading, spec.action, item_pressed=True
            )
            return (
                state,
                why + " Read IN PLACE, on the page the press was made on, with no "
                "new load of the conversation.",
                url,
            )
        landed = await _load(navigator, page, url, surface="messaging thread")
        if not threads.landed_on_thread(landed, url_target_of(spec, grant.target)):
            return (
                UNKNOWN,
                "the fresh render did not land on the conversation this grant "
                "names; the landing is withheld, and what is safe to say about it "
                f"is {landing.withheld(landed)}. So it says nothing about this act.",
                url,
            )
        reading = await conversation_menu.preview_press(page)
        state, why = conversation_menu.verification_verdict(
            reading, spec.action, item_pressed=True
        )
        return (state, why + " Read on a FRESH render of the conversation's own address.", url)
    if spec.action in ("set_similar_jobs_alert", "unset_similar_jobs_alert"):
        # FIRST, WHAT THE PRESS LEFT IN PLACE -- counts, the closed word and the
        # property only, and it decides nothing; then A FRESH RENDER of the
        # same posting, whose switch carries both states, so its reading is
        # strong both ways (lane B4, J 161).
        in_place = await job_alert_switch.read_switch(page)
        left = (
            " Before the fresh render, the switch read "
            f"{in_place.get('state_word')!r} beside a checked property of "
            f"{in_place.get('checked')!r}, with "
            f"{coerce.as_count(in_place.get('prefixed_in_block'))} switch(es) in its block."
        )
        url = str(spec.url_template).format(target=url_target_of(spec, grant.target))
        landed = await _load(navigator, page, url, surface="job posting")
        try:
            _assert_landed_on_target(spec, grant, landed)
        except WriteAttemptError as exc:
            return (
                UNKNOWN,
                "the fresh render did not land on the posting this grant names "
                f"({type(exc).__name__}); the landing is withheld, and what is "
                f"safe to say about it is {landing.withheld(landed)}. So it says "
                "nothing about this alert." + left,
                url,
            )
        try:
            await _read_posting_facts(page, grant.target, navigator=navigator)
        except WriteAttemptError as exc:
            return (
                UNKNOWN,
                "the posting could not be read back after the press "
                f"({type(exc).__name__}), so its switch says nothing about this "
                "alert." + left,
                url,
            )
        reading = await job_alert_switch.read_switch(page)
        state, why = job_alert_switch.verification_verdict(reading, str(spec.to_state))
        return (state, why + left, url)
    if spec.action in ("set_search_job_alert", "unset_search_job_alert"):
        # THE TWO NAMES ARE WRITTEN OUT, as every branch here writes its
        # own: ``tests/test_unverifiable_outcomes.py`` reads this function
        # for literal action names, and a branch keyed on a module constant
        # is one it cannot see (measured on this lane's first CI run).
        # FIRST, WHAT THE PRESS LEFT IN PLACE -- counts and the two closed
        # words only, and it decides nothing; then A FRESH RENDER of the same
        # search, whose switch carries both states, so its reading is strong
        # both ways (lane build-jmn26, J 31).
        in_place = await search_alert_switch.read_switch(page)
        left = (
            " Before the fresh render, the switch read aria-checked "
            f"{in_place.get('aria_checked')!r} beside a checked property of "
            f"{in_place.get('checked')!r}, with "
            f"{coerce.as_count(in_place.get('switches_in_toggle'))} switch(es) in its toggle."
        )
        url = str(spec.url_template).format(target=url_target_of(spec, grant.target))
        landed = await _load(navigator, page, url, surface="job search")
        if not search_alert_switch.landed_on_search(landed, grant.target):
            return (
                UNKNOWN,
                "the fresh render did not land on the search this grant names; the "
                "landing is withheld, and what is safe to say about it is "
                f"{landing.withheld(landed)}. So it says nothing about this "
                "alert." + left,
                url,
            )
        reading = await search_alert_switch.read_switch(page)
        state, why = search_alert_switch.verification_verdict(reading, str(spec.to_state))
        return (state, why + left, url)
    if spec.action == "mark_company_interest":
        # FIRST, WHAT THE PRESS LEFT IN PLACE -- counts only, and it decides
        # nothing. It is the one reading that can say a further step OPENED (a
        # dialog appeared) rather than only that the interest did not land,
        # and taking that measurement is what a first supervised press is for.
        in_place = await company_interest.read_after_press(page)
        left = (
            f" Before the fresh render, the press had left the card drawing "
            f"{coerce.as_count(in_place.get('off_in_card'))} OFF control(s) and "
            f"{coerce.as_count(in_place.get('section_buttons'))} section "
            f"control(s), with {in_place.get('dialogs')} dialog(s) open."
        )
        # THEN A FRESH RENDER OF THE SAME POSTING. Not a second surface --
        # nothing else this server may read lists his interest signals -- but
        # a new render from LinkedIn rather than the control that redrew in
        # place, and the NEGATIVE it can give (the OFF label still drawn) is a
        # strong answer.
        url = str(spec.url_template).format(target=url_target_of(spec, grant.target))
        landed = await _load(navigator, page, url, surface="job posting")
        try:
            _assert_landed_on_target(spec, grant, landed)
        except WriteAttemptError as exc:
            # COMPOSED HERE, NOT QUOTED FROM THE RAISE: a receipt carries no
            # exception's text (tests/test_a_write_receipt_carries_no_library_
            # message.py), and the gate's own words -- "refusing to click" --
            # are wrong after the click. What the landing may say is the same.
            return (
                UNKNOWN,
                "the fresh render did not land on the posting this grant names "
                f"({type(exc).__name__}); the landing is withheld, and what is "
                f"safe to say about it is {landing.withheld(landed)}. So it says "
                "nothing about this signal." + left,
                url,
            )
        try:
            facts = await _read_posting_facts(page, grant.target, navigator=navigator)
        except WriteAttemptError as exc:
            return (
                UNKNOWN,
                "the posting could not be read back after the press "
                f"({type(exc).__name__}), so its card says nothing about this "
                "signal." + left,
                url,
            )
        observation_card = await dom.read_company_about_card(page)
        card = shape.company_about_card(observation_card, company=facts.get("company"))
        reading = await company_interest.read_interest_control(page)
        state, why = company_interest.verification_verdict(reading, card)
        return (state, why + left, url)

    if spec.action == "update_profile_field":
        # A FRESH RENDER OF THE STORED VALUE, NOT THE DIALOG THAT WAS TYPED
        # INTO -- and until 2026-09-24 it was the dialog. This branch read the
        # field back on the SAME page, without navigating, so it saw the value
        # the fill had just put into an editor nobody had saved, and reported
        # ``field_changed``. With Save never pressed (see EDITOR_SAVE_ACTIONS)
        # that was a success reported for an edit LinkedIn never stored:
        # measured by lane L7 over a frozen world whose value persists only if
        # Save is pressed -- ``performed: true``, ``clicks_made: 0``, the
        # stored value unchanged.
        #
        # SO IT NAVIGATES. The editor's own address, through the read door,
        # renders what LinkedIn STORED; a dialog left open unsaved is discarded
        # by the navigation, and then this reads the old value and says
        # ``value_unchanged``. It is still the same SURFACE -- the editor is
        # the only place this value lives -- but it is a new render from
        # LinkedIn rather than the page this write typed into, and those are
        # different witnesses.
        wanted, _, requested = grant.target.partition(TARGET_JOIN)
        wanted = wanted.strip()
        editor_url = str(spec.url_template)
        landed = await _load(navigator, page, editor_url, surface="profile editor")
        try:
            _assert_landed_on_target(spec, grant, landed)
        except WriteAttemptError as exc:
            # Composed here for the reason given at the posting branch above.
            return (
                UNKNOWN,
                "the fresh render of the editor did not land where this write "
                f"asked ({type(exc).__name__}); the landing is withheld, and "
                f"what is safe to say about it is {landing.withheld(landed)}. "
                "So it says nothing about whether the value was stored.",
                editor_url,
            )
        # THE FRESH RENDER'S DIALOG, WAITED FOR TOO (2026-09-28, the live
        # lane's session 4): read at once, a dialog LinkedIn draws a moment
        # later reads as no value at all, and a clean save came back
        # ``unknown``. The same bounded wait the write took; it decides nothing.
        await profile_editor.wait_for_editor_dialog(page)
        if badge_before is not None:
            # THE PREMIUM BADGE: both switches on the fresh render, against
            # the reading taken before the write -- condition 4 of its ruling.
            fresh = await profile_editor.read_premium_badge(page)
            if witness is not None:
                witness.update(fresh)
            badge_state, badge_why = profile_editor.badge_verification(
                badge_before, fresh, requested.strip()
            )
            return (
                UNKNOWN if badge_state is None else badge_state,
                badge_why + " Read by the block's title, compared in the page.",
                editor_url,
            )
        current, why = await _editor_value_of(
            page, wanted, when="after the write, on a fresh render of the editor"
        )
        # ``read_from`` IS THE ADDRESS ASKED FOR, the ``/in/me/`` spelling,
        # never the landing: the landing carries his member slug, and the
        # question this field answers -- which surface was read -- is answered
        # by the address this package composed.
        if current is None:
            return (UNKNOWN, why, editor_url)
        if current == requested:
            return (
                "field_changed",
                f"{wanted!r} now reads back as the value this write asked "
                f"for. {why}",
                editor_url,
            )
        if prior_value is not None and current == prior_value:
            return (
                "value_unchanged",
                f"{wanted!r} still holds exactly what it held before this "
                f"write, so nothing was changed. {why}",
                editor_url,
            )
        # NEITHER THE REQUESTED VALUE NOR THE OLD ONE. Reported as unknown
        # rather than guessed at: LinkedIn may normalise what it stores, and a
        # gate that called a normalised value a failure would be wrong in the
        # direction that makes him undo a change that worked.
        return (
            UNKNOWN,
            f"{wanted!r} reads back as neither the requested value nor the "
            f"previous one. LinkedIn may have normalised it, or something "
            f"else may have changed it. {why} The exact strings are in this "
            "block for you to compare.",
            editor_url,
        )

    if spec.action == "react_to_item":
        # A FRESH NAVIGATION AND A RE-READ OF THE CONTROL. Not an independent
        # surface -- there is only one page that carries this item's reaction
        # state -- so this is a fresh RENDER from LinkedIn rather than a
        # second source, and it says so instead of implying otherwise.
        #
        # THIS BRANCH CAN RETURN ``to_state``, which is the property
        # tests/test_unverifiable_outcomes.py exists to enforce and the one
        # apply_job lacked. ``to_state`` is "reacted" and the reading below
        # produces exactly that when the one toggle wears an ON label.
        #
        # SINCE 2026-09-24 IN EITHER LABEL FAMILY (dom.REACTION_UNREACT_
        # PREFIX). Until then this branch counted only the state family, and
        # his own post's permalink -- the very item this action last reacted
        # to -- draws its reacted toggle as "Unreact Like": zero controls in
        # that count, so a reaction that LANDED would have been verified
        # UNKNOWN. The kind is in the ON label's name and reaches the receipt
        # through newly_observed_reaction_labels; the verdict asserts only
        # the state.
        landed = await _load(
            navigator,
            page,
            # ``url_target_of`` is a NO-OP for this action -- react's target is
            # a bare urn -- and it is used anyway, so the split has ONE
            # spelling across every site that builds a write url. A second
            # spelling is a second way to disagree with it.
            spec.url_template.format(target=url_target_of(spec, grant.target)),
            surface="the item permalink",
        )
        reading = await dom.read_reaction_surface(page)
        state, drawn = dom.reaction_toggle_state(reading)
        if state == "unknown":
            return (
                UNKNOWN,
                f"{drawn} reaction control(s) rendered on the re-read, "
                "where the permalink is measured to draw exactly one. An "
                "absent control is a page that had not arrived, NOT a "
                "reaction: reporting it as either outcome would be reading a "
                "half-rendered page as a result.",
                landed,
            )
        if state == "reacted":
            return (
                "reacted",
                "the one reaction control on this permalink wears an ON "
                "label after the click, in one of the two measured families. "
                "LinkedIn writes the toggle state into that name, so a control "
                "that is present and says it is on is the strongest statement "
                f"this surface makes. Its name: {reading.get('labels')}.",
                landed,
            )
        # EITHER OFF FAMILY IS "NOT REACTED" AFTER A CLICK. Only the aim needs
        # the measured label; a verification reading an OFF toggle in the
        # unmeasured family still reads a toggle that is off.
        return (
            "no_reaction",
            "the one reaction control still wears an OFF label after the "
            "click, so the reaction did not take effect.",
            landed,
        )

    if spec.action == "set_admitted_setting":
        # A FRESH NAVIGATION TO THE ADMITTED PAGE AND A RE-READ OF THE ONE
        # CONTROL (lane S, 2026-10-10): the page that renders the value is the
        # page that sets it, so this is a new render rather than an
        # independent witness. A landing elsewhere, a control drawn twice or a
        # value outside its closed set answers unknown.
        _admitted, control, _destination = settings_writer.resolve_target(
            grant.target, TARGET_JOIN
        )
        url = str(spec.url_template or "").format(target=url_target_of(spec, grant.target))
        landed = await _load(navigator, page, url, surface="settings")
        reading = await settings_writer.read_control(page, control)
        state, why = settings_writer.state_of(
            reading,
            control,
            served=settings_writer.landed_path(landed) == settings_writer.landed_path(url),
        )
        # THE ADDRESS ASKED FOR, never the landing (a cold review's finding):
        # LinkedIn may append a query to a page that kept its path, and a
        # landing that did not keep it reads unknown above. The admitted
        # constant is what a human opens; the landing stays here.
        return state, why, url
    if spec.action == "withdraw_reaction":
        # THE INVERSE'S VERIFICATION (lane NP, 2026-10-10): a fresh render of
        # the same permalink, and "no_reaction" -- its to_state -- ONLY off the
        # MEASURED OFF name. Here the unmeasured "React" family is NOT a
        # success: for a withdrawal, OFF is the outcome claimed, and an OFF
        # name nobody has read is not evidence of it.
        landed = await _load(
            navigator,
            page,
            spec.url_template.format(target=url_target_of(spec, grant.target)),
            surface="the item permalink",
        )
        reading = await dom.read_reaction_surface(page)
        state, drawn = dom.reaction_toggle_state(reading)
        if state == "no_reaction":
            return (
                "no_reaction",
                f"the one reaction control reads {dom.REACTION_OFF_LABEL!r} "
                "on a fresh render after the press: the reaction is withdrawn.",
                landed,
            )
        if state == "reacted":
            return (
                "reacted",
                "the one reaction control still wears an ON name on a fresh "
                "render after the press, so the withdrawal did not take effect. "
                f"Its name: {reading.get('labels')}.",
                landed,
            )
        return (
            UNKNOWN,
            f"{drawn} reaction control(s) on the re-read, reading {state!r}: "
            "only the measured OFF name verifies a withdrawal, and an absent "
            "or unmeasured toggle is not one.",
            landed,
        )

    if spec.action == "update_setting":
        # A FRESH NAVIGATION AND A RE-READ OF THE GROUP, which is the
        # strongest verification available to any action in this package and
        # is worth saying plainly rather than leaving to be inferred.
        #
        # The save pair is confirmed from a DIFFERENT surface, which is the
        # ideal shape and costs a second load of a list that renders part of
        # itself. This is confirmed from the SAME surface -- there is only one
        # -- but from a fresh render by LinkedIn, and what it reads is not a
        # label the control chose to draw: it is the browser's own ``checked``
        # property on a group of three, where exactly one being on is a
        # structural fact rather than a string. A control that redrew itself
        # wrongly would have to also report itself checked to fool this, and
        # the other two would have to report themselves unchecked.
        #
        # AND IT REUSES ``_read_dark_mode``'s REFUSALS. Zero checked or two
        # checked comes back ``unknown`` here exactly as it does at preview,
        # so a group that stopped behaving as radios after the click is
        # reported as unknown rather than resolved by position.
        landed = await _load(
            navigator, page, DARK_MODE_URL, surface="settings"
        )
        _facts, state, why = await _read_dark_mode(page, spec)
        return state, why, landed

    if spec.action == "follow_company_page":
        # A DIFFERENT SURFACE FROM THE ONE CLICKED, which is the shape
        # ``follow_company`` could not have: that action's direction came off
        # a posting that names its employer by slug, so no list keyed by the
        # same identity existed to read. This one is addressed by the numeric
        # id Manage Pages keys its rows by, so the confirmation is the row
        # itself, read through the same reconciliation the unfollow uses.
        #
        # THREE ANSWERS AND ALL THREE ARE REAL. ``following`` -- the row for
        # this id is drawn. ``not_following`` -- LinkedIn's own count says the
        # whole list was drawn and the row is not in it, so the follow did not
        # land. ``unknown`` -- the row is not among the rows that rendered on
        # a list that renders part of itself, which is NOT evidence either
        # way, and is said as such rather than read as a failure.
        landed = await _load(
            navigator, page, FOLLOWED_PAGES_URL, surface="followed companies"
        )
        _facts, state, why = await _read_followed_counts(page, grant.target)
        return (
            state,
            why
            + " Read off Manage Pages, a different surface from the Page root "
            "that was clicked, keyed by the same numeric id the grant names.",
            landed,
        )

    if spec.action == "withdraw_from_group":
        # A FRESH RENDER OF THE GROUPS ROOT, and the navigation is also what
        # discards a menu or a confirmation the press left open -- the one
        # this server counted after the press and did not answer. Three
        # answers, all real: ``member`` (a row still carries the id: NOT
        # left), ``not_member`` (none carries it AND the page drew exactly one
        # membership row fewer than the preview counted), ``unknown``
        # (anything else -- no membership row drawn at all, which a finished
        # leave of his only group and a page that has not arrived share, or a
        # count that says the page is still drawing). The count half is
        # ``group_leave.verification_verdict``, added 2026-09-27 for finding
        # F-6 of lane L8's cold verification: one other row drawn used to be
        # enough, and a half-drawn page satisfies that.
        url = str(spec.url_template)
        landed = await _load(navigator, page, url, surface="groups")
        try:
            _assert_landed_on_target(spec, grant, landed)
        except WriteAttemptError as exc:
            # Composed here for the reason given at the posting branch above
            # (lane G's merge of master 7986ae3: its receipt guard convicted
            # the exception's text in this return).
            return (
                UNKNOWN,
                "the fresh render of the groups root did not land where this "
                f"write asked ({type(exc).__name__}); the landing is withheld, "
                f"and what is safe to say about it is {landing.withheld(landed)}. "
                "So it says nothing about whether he left the group.",
                url,
            )
        _facts, state, why = group_leave.verification_verdict(
            observation.facts,
            await group_leave.read_rows(page, grant.target),
            grant.target,
        )
        return (
            state,
            why
            + " Read off a FRESH render of the Groups page, after the press "
            "and by a new navigation, so a menu or dialog the press left open "
            "is not what was read.",
            url,
        )

    if spec.action == "mark_not_interested":
        # IN PLACE (lane build-net2, N 154): the undo LinkedIn draws is drawn
        # once, so the page the press was made on is read again where it is,
        # with no navigation -- and read as a CHANGE
        # (FEED-CURATION-RECEIPT-NEEDS-A-CHANGE, the orchestrator, 2026-11-27,
        # lane net7). ``curation_before`` is the reading the gate took just
        # before the 'Not interested' press: hidden only when the page's main
        # draws more undo controls than it counted there, a new undo beside
        # the item. An item the gate never let through was never pressed, and
        # that answer needs no reading at all.
        url = str(spec.url_template).format(target=url_target_of(spec, grant.target))
        if not curation_attempted:
            _facts, state, why = feed_curation.verification_verdict(
                {}, before=curation_before, pressed=False
            )
            return (state, why, "")
        _facts, state, why = feed_curation.verification_verdict(
            await feed_curation.read_item(page), before=curation_before, pressed=True
        )
        return (state, why, url)

    if spec.action == "save_post":
        # IN PLACE (lane msg7, M C36): the page the press was made on is read
        # again where it is, with no navigation -- and read as a CHANGE
        # (SAVE-RECEIPT-NEEDS-A-CHANGE, the orchestrator, 2026-11-27, on the
        # cold verification of 5beac57). ``save_before`` is the reading the
        # gate took just before the Save press: saved only when more live
        # regions carry 'saved' than it counted, or the item's own menu draws
        # 'Unsave' where it drew 'Save'. A Save the gate never let through
        # was never pressed, and that answer needs no reading at all.
        url = str(spec.url_template).format(target=url_target_of(spec, grant.target))
        if not save_attempted:
            _facts, state, why = feed_save.verification_verdict(
                {}, before=save_before, pressed=False
            )
            return (state, why, "")
        _facts, state, why = feed_save.verification_verdict(
            await feed_save.read_item(page), before=save_before, pressed=True
        )
        return (state, why, url)

    if spec.action == "unsave_post":
        # IN PLACE (lane deletes33's Round T, M C37), save_post's reading for
        # the inverse: the page the press was made on, read again where it is,
        # as a CHANGE against ``save_before``, the reading the gate took just
        # before the Unsave press. An Unsave the gate never let through was
        # never pressed, and that answer needs no reading at all.
        url = str(spec.url_template).format(target=url_target_of(spec, grant.target))
        if not save_attempted:
            _facts, state, why = feed_unsave.verification_verdict(
                {}, before=save_before, pressed=False
            )
            return (state, why, "")
        _facts, state, why = feed_unsave.verification_verdict(
            await feed_unsave.read_item(page), before=save_before, pressed=True
        )
        return (state, why, url)

    if spec.action == "mark_not_interested_and_undo":
        # IN PLACE (lane deletes33's Round T): the page the presses were made
        # on, read again where it is, as CHANGES -- ``curation_before`` the
        # reading just before "Not interested", ``undo_before`` the reading
        # just before "Undo". A hide the first gate never let through was
        # never pressed, and that answer needs no reading at all.
        url = str(spec.url_template).format(target=url_target_of(spec, grant.target))
        if not curation_attempted:
            _facts, state, why = feed_hide_undo.verification_verdict(
                {}, hide_before=curation_before, hide_pressed=False
            )
            return (state, why, "")
        _facts, state, why = feed_hide_undo.verification_verdict(
            await feed_curation.read_item(page),
            hide_before=curation_before,
            undo_before=undo_before,
            hide_pressed=True,
            undo_pressed=bool(undo_attempted),
        )
        return (state, why, url)

    if spec.action in (
        "accept_invitation_to_connect",
        "ignore_invitation_to_connect",
        "withdraw_invitation",
    ):
        # A FRESH RENDER OF THE SAME TAB (lane build-net2, 2026-11-26), and the
        # navigation is also what discards a dialog the press left open -- the
        # one this server counted after the press and did not answer. Three
        # answers, all real: ``invitation_pending`` (the member's row still
        # drawn: NOT answered), ``invitation_not_pending`` (no row carries the
        # member AND the tab drew exactly one invitation row fewer than the
        # preview counted), ``unknown`` (anything else). The count half is
        # ``invitation_acts.verification_verdict``, group_leave's rule.
        url = str(spec.url_template)
        landed = await _load(navigator, page, url, surface="invitation manager")
        _facts, state, why = invitation_acts.verification_verdict(
            observation.facts,
            await invitation_acts.read_rows(
                page, spec.action, named_profile.profile_segment(grant.target)
            ),
            spec.action,
            # A COMPARISON, NOT ``not``: tests/test_navigation_is_never_derived.py
            # reads a call over ``landed`` as carrying the landing into every
            # name bound from it -- module-wide, so ``not landed_on_tab(...)``
            # here tainted 222 names in this file, ``url`` among them, and every
            # navigation through ``_load``. A comparison is a boolean to it; and
            # ``is not True`` refuses anything but an exact True.
            landed_elsewhere=invitation_acts.landed_on_tab(spec.action, landed) is not True,
        )
        return (
            state,
            why
            + " Read off a FRESH render of the tab, after the press and by a new "
            "navigation, so a dialog the press left open is not what was read.",
            url,
        )

    if spec.action == "follow_company":
        # THE WEAKEST WITNESS CLASS IN THIS DESIGN, and it is labelled as such
        # in the text it returns rather than quietly presented as equal to the
        # other two. The control redraws itself in place, so it is testifying
        # about its own effect.
        #
        # WHY THE STRONGER READ IS NOT AVAILABLE HERE, which is a fact about
        # this action and not a shortcut. The unfollow's verification works
        # because its preview read Manage Pages and therefore holds a BEFORE
        # count to compare against. A follow's preview reads the POSTING -- one
        # page load, the state and the action sharing a rendering, which is the
        # better shape for a gate -- so no before-count exists. Loading Manage
        # Pages now would produce an after-count with nothing to subtract from,
        # and that surface renders about 20 rows of a stated 58 with no
        # pagination, so a newly followed Page may not appear in it at all.
        # An absent row on a partial list is not evidence, which is the same
        # rule the unfollow path already applies in the other direction.
        control = await dom.read_follow_control(page)
        verdict = shape.posting_follow_state(control)
        state = str(verdict.get("state") or UNKNOWN)
        why = (
            str(verdict.get("why") or "")
            + " READ OFF THE CONTROL THAT WAS JUST CLICKED, on the page it was "
            "clicked on. That is the weakest verification in this design -- "
            "the save pair is confirmed from a different surface and the "
            "unfollow from a reloaded list with LinkedIn's own total -- and it "
            "is what this action has, because its direction came from the "
            "posting rather than from a list that could be counted before and "
            "after. Open your followed companies if you want a second opinion."
        )
        return state, why, str(observation.facts_url or "")

    if spec.action == "apply_job":
        # THE TAB THAT CARRIES THE ANSWER, and until 2026-08-31 this fell
        # through to the SAVED read below.
        #
        # THAT WAS NOT A WRONG STRING, IT WAS A CHECK THAT COULD NOT PASS.
        # ``to_state`` is ``"applied"`` and the saved read returns ``saved`` /
        # ``not_saved`` / ``unknown``, so ``verified_state == "applied"`` was
        # FALSE on every reading it could ever take -- every apply this server
        # performs was going to report ``performed: "unknown"``. Measured on a
        # live apply: it reported the posting is still in his Saved list,
        # which was true and is not evidence about an application.
        #
        # A DIFFERENT SURFACE FROM THE ONE CLICKED, which is the ideal shape
        # and the one the save pair already has: the click happens on the
        # posting and the confirmation comes off the tracker, with LinkedIn's
        # own per-tab count reconciling it.
        landed = await _load(
            navigator, page, APPLIED_LIST_URL, surface="applied jobs"
        )
        state, why = await _read_applied_state(
            page, grant.target, navigator=navigator
        )
        return state, why, landed

    if spec.action == "connect_from_profile":
        # IN PLACE FIRST, THEN A FRESH RENDER (2026-09-27). The in-place read
        # is taken before any reload because a reload erases the one thing it
        # can see -- whether a dialog opened after the press -- and the fresh
        # render is LinkedIn's own answer to whether the Connect control for
        # this person is still drawn. Both are integers and closed tokens.
        in_place = await dom.read_named_profile(page)
        profile = named_profile.profile_url(url_target_of(spec, grant.target))
        landed = await _load_named_profile(navigator, page, spec, grant.target)
        if not named_profile.landed_on_profile(landed, url_target_of(spec, grant.target)):
            return (
                UNKNOWN,
                "the fresh render did not land on the profile you named, so it "
                "says nothing about the invitation. THE LANDING IS WITHHELD; "
                f"what is safe to say about it -- {landing.withheld(landed)}. "
                "Look at My Network > Manage > Sent before doing anything else.",
                "",
            )
        fresh = await dom.read_named_profile(page)
        state, why = named_profile.connect_verdict(
            observation.facts, in_place, fresh
        )
        return state, why, profile

    if spec.action == "message_from_profile":
        # IN PLACE, WITH THE BEFORE-COUNT THE OPENED GATE TOOK (2026-09-27).
        # The conversation's address is on the page and this route never
        # navigates to a page-supplied address, so there is no fresh load to
        # take -- see ``named_profile.message_verdict`` for what that costs.
        text = _text_component_of(spec, grant.target)
        if first_contact_after is not None:
            # A FIRST CONTACT, READ IN PLACE RIGHT AFTER ITS SEND (2026-09-28)
            # and before the close step took the bubble away: a conversation
            # must now exist, headed by exactly that person's name (the
            # piercing reading, a token), holding his words as its last
            # message -- the before-count the opened gate took was 0.
            # NAMES OF THEIR OWN: the navigation guard's taint is by name and
            # module-wide, and ``first_contact_after`` carries the opened gate,
            # which read ``page.url``; bound to ``after``/``state``/``why`` it
            # reached two navigations' ``url`` (measured red, 2026-09-28).
            sent_reading = first_contact_after["after"]
            sent_state, sent_why = named_profile.message_verdict(
                opened,
                sent_reading,
                held_in_place=first_contact_after["held"],
                typed=typed,
                conversation_is_theirs=sent_reading.get("holding_title_kind") == "owner",
                # Read only after the press: Send WAS pressed.
                send_attempted=True,
            )
            return sent_state, sent_why, ""
        held = await named_profile.composer_holds(page, text) if typed else None
        after = await named_profile.read_opened_conversation(page, text=text)
        # AND WHOSE CONVERSATION IT IS NOW -- the page's own comparison, one
        # boolean (the second warm re-check, 2026-09-27): a conversation swapped
        # in place during the Send press would otherwise be read as his.
        theirs = await dom.read_named_profile(page)
        state, why = named_profile.message_verdict(
            opened,
            after,
            held_in_place=held,
            typed=typed,
            conversation_is_theirs=(
                not theirs.get("error") and theirs.get("bubble_title_names_owner") is True
            ),
            # A SEND NEVER PRESSED READS "NOT SENT" (the call of 2026-09-28
            # 19:48): nothing can have left, and a retry is safe.
            send_attempted=send_attempted,
        )
        return state, why, ""

    if spec.action == "send_attachment":
        # LANE U: SENT, READ BACK, the reply's two reads in the reply's order.
        # IN PLACE first -- does the form still draw the file with Send on? --
        # because a reload would erase that NOT-SENT evidence; then a FRESH
        # LOAD of the conversation he named, held to its thread id, counting
        # the messages that draw the file's name against the preview's count.
        # A sent attachment drawn without its name reads UNKNOWN, never SENT
        # and never NOT SENT: no sent attachment has been captured.
        attached = _file_component_of(spec, grant.target).name
        held = await attachments.held_in_place(page, attached)
        landed = await _load(
            navigator,
            page,
            spec.url_template.format(target=url_target_of(spec, grant.target)),
            surface="messaging thread",
        )
        if not threads.landed_on_thread(landed, url_target_of(spec, grant.target)):
            return (
                UNKNOWN,
                "the re-read did not land on the conversation you named, so it "
                "says nothing about whether the file was sent. THE LANDING IS "
                "WITHHELD; what is safe to say about it -- "
                f"{landing.withheld(landed)}. Open the conversation yourself "
                "and look before retrying.",
                "",
            )
        after = await attachments.read_sent_attachment(page, attached)
        state, why = attachments.sent_verdict(
            observation.facts,
            after,
            held_in_place=held,
            send_attempted=send_attempted,
        )
        return state, why, str(spec.url_template).format(
            target=url_target_of(spec, grant.target)
        )

    if spec.action == "send_reply":
        # SENT, READ BACK -- the confirmation ``send_message`` (retired
        # 2026-09-27) could never have while the thread was forbidden. Two
        # reads, in this order:
        #
        #   IN PLACE, BEFORE ANY RELOAD: does the reply box still hold his
        #   words with Send enabled? That is the NOT-SENT evidence, and a
        #   reload would erase it.
        #   A FRESH LOAD of the conversation he named, by the grant's own
        #   thread id: is his exact text now the LAST message, and did the
        #   count of messages carrying it rise by EXACTLY ONE against the
        #   preview's reading? That is the SENT evidence.
        #
        # A FRESH LOAD RATHER THAN THE PAGE IN FRONT OF US, because a page
        # that just took a click redraws optimistically: a message LinkedIn
        # has not accepted can still be drawn where it was typed. A new render
        # of the conversation is LinkedIn's own answer.
        text = _text_component_of(spec, grant.target)
        held = await threads.composer_holds(page, text)
        landed = await _load(
            navigator,
            page,
            spec.url_template.format(target=url_target_of(spec, grant.target)),
            surface="messaging thread",
        )
        if not threads.landed_on_thread(landed, url_target_of(spec, grant.target)):
            return (
                UNKNOWN,
                "the re-read did not land on the conversation you named, so it "
                "says nothing about whether the reply landed. THE LANDING IS "
                "WITHHELD; what is safe to say about it -- "
                f"{landing.withheld(landed)}. Open the conversation "
                "yourself and look before retrying.",
                "",
            )
        after = await threads.read_thread(page, text=text)
        state, why = threads.reply_verdict(
            observation.facts,
            after,
            held_in_place=held,
            # A SEND NEVER PRESSED READS "NOT SENT" (2026-09-28 21:08).
            send_attempted=send_attempted,
        )
        return state, why, str(spec.url_template).format(
            target=url_target_of(spec, grant.target)
        )

    if spec.action in ("save_job", "unsave_job"):
        landed = await _load(navigator, page, SAVED_LIST_URL, surface="saved jobs")
        state, why = await _read_saved_state(page, grant.target)
        return state, why, landed

    if spec.action != "unfollow_company":
        # NO CATCH-ALL. THIS LINE USED TO READ THE SAVED TAB FOR EVERY ACTION
        # THAT WAS NOT AN UNFOLLOW, and that is precisely how apply_job spent
        # months comparing "applied" against a reader that could only ever say
        # saved / not_saved / unknown. The fallthrough was invisible because
        # falling through LOOKED like being handled.
        #
        # An action that reaches here now is one somebody made performable
        # without giving it either a branch or an ``unverifiable``
        # declaration, and it RAISES rather than borrowing somebody else's
        # reader. The raise is the point: a loud failure on an action nobody
        # finished is strictly better than a quiet verification that cannot
        # pass, because the quiet one gets read as evidence.
        #
        # tests/test_unverifiable_outcomes.py asserts the pairing statically
        # so this raise should be unreachable; it exists because "should be
        # unreachable" is what the last fallthrough was too.
        raise WriteAttemptError(
            f"{spec.action!r} is performable but _verify_after has no branch "
            "for it and its spec declares no `unverifiable`. Refusing to "
            "verify it with another action's reader -- that is the defect "
            "apply_job carried until 2026-08-31. Give it a branch, or declare "
            "the outcome unverifiable and say why."
        )

    if spec.action == "unfollow_company":
        # AN EXPLICIT POSITIVE BRANCH, 2026-09-01. This body used to be
        # reached by FALLING PAST a negative test, which made it invisible
        # to any check asking "which actions does _verify_after handle?" --
        # and that question is the one that would have caught apply_job.
        # Being handled and being seen to be handled are different things,
        # and only the second one survives somebody adding a seventh write.
        landed = await _load(
            navigator, page, FOLLOWED_PAGES_URL, surface="followed companies"
        )
        facts, state, why = await _read_followed_counts(page, grant.target)
        if state == "following":
            return (
                "following",
                "the row for this company is still on the page after the click, so "
                "the unfollow did not take effect. " + why,
                landed,
            )
        before = observation.facts.get("total_followed")
        after = facts.get("total_followed")
        if isinstance(before, int) and isinstance(after, int) and after == before - 1:
            return (
                "not_following",
                f"the row is gone AND LinkedIn's own total dropped from {before} "
                f"to {after}. The count is the evidence here; on a list that "
                "renders part of itself, an absent row alone would not be.",
                landed,
            )
        return (
            UNKNOWN,
            "the row is not on the page, but LinkedIn's own total does not "
            f"corroborate a departure (it read {before!r} before and {after!r} "
            "after). This surface renders part of the list, so an absent row is "
            "not by itself evidence of anything. Open your followed companies and "
            "look. " + why,
            landed,
        )

    # THE TWO GUARDS ABOVE AGREE, AND THIS ASSERTS THAT THEY DO. The negative
    # test raises for every action that is not ``unfollow_company``, so the
    # positive block below it always runs -- but they are two separate ``if``
    # statements, so nothing checks that the pair stays exhaustive. Without
    # this, the declared ``tuple[str, str, str]`` is a lie on a path a reader
    # can see: falling off the end returns None, and the caller unpacks it
    # somewhere far from where the mistake was made.
    #
    # NOT COLLAPSED INTO AN ``else``. The positive branch is written positively
    # on purpose -- being handled and being SEEN to be handled are different
    # things, and that distinction is what would have caught apply_job. So the
    # shape is kept and the gap is closed with a raise instead.
    raise WriteAttemptError(
        f"unreachable: {spec.action!r} passed the not-unfollow_company raise "
        "and then failed the is-unfollow_company test. The two guards in this "
        "function have stopped being exhaustive."
    )


#: THE ACTIONS THAT TYPE BEFORE THEY CLICK. Kept as a set rather than tested
#: by target_kind, because "has a text component" and "types it into the page"
#: are different claims -- ``update_setting``'s target has a value component
#: and that value is a RADIO DESTINATION, clicked and never typed.
TYPING_ACTIONS: frozenset[str] = frozenset(
    {
        "publish_post",
        "comment_on_item",
        "send_reply",
        # 2026-09-27. It types AFTER a click rather than before one -- see
        # OPEN_THEN_TYPE_ACTIONS -- and it is here because it types his words
        # into a composer, which is the claim this set makes.
        "message_from_profile",
        # 2026-11-26 (lane build-msg2, census M C64): a post in one group he
        # names. It types AFTER the trigger press opens the composer -- see
        # GROUP_COMPOSER_ACTIONS -- and is here for the same reason.
        "publish_group_post",
    }
)


#: THE ACTIONS WHOSE COMPOSER DOES NOT EXIST UNTIL A CLICK OPENS IT
#: (2026-09-27). ``message_from_profile`` presses the Message control on a
#: named person's profile, and only then is there anything to type into. So
#: its words are queued INSIDE the click loop, after
#: :func:`named_profile.opened_conversation_gate` confirms that exactly one
#: conversation composer opened, empty, for a first-degree connection -- the
#: append-on-proceed shape ``send_message`` used after its typeahead click
#: until it was retired (2026-09-27), so forgetting a branch fails closed:
#: the default is "do not type".
OPEN_THEN_TYPE_ACTIONS: frozenset[str] = frozenset({"message_from_profile"})

#: THE GROUP POST (lane build-msg2, 2026-11-26; census M C64): the same
#: open-then-type shape as the set above, on its own gates. The group page's
#: closed share box is pressed first; his words are queued INSIDE the click
#: loop only when :func:`group_composer.opened_gate` finds exactly one EMPTY
#: group composer (no Schedule post, the feed composer's mark), and Post only
#: when :func:`group_composer.post_gate` reads exactly his words in it with
#: Post turned on. A set of its own, so none of the named-profile gates the
#: set above carries can reach it -- and forgetting a branch fails closed.
GROUP_COMPOSER_ACTIONS: frozenset[str] = frozenset({"publish_group_post"})


async def _first_contact_after_send(
    page: Any, spec: WriteSpec, grant: WriteGrant, opened: Optional[dict[str, Any]]
) -> dict[str, Any]:
    """What a FIRST CONTACT'S Send left, read IN PLACE, right after the press
    (2026-09-28): a bounded wait for his words to be drawn (it decides
    nothing), whether the composer still holds them, the conversation as the
    opened gate read it, and the verdict those give. Taken HERE because the
    close step that follows a sent message takes the bubble off the screen,
    and the verification reads this rather than an empty page."""
    sent_text = _text_component_of(spec, grant.target)
    sent_wait = await named_profile.wait_for_sent_words(page, text=sent_text)
    sent_held = await named_profile.composer_holds(page, sent_text)
    sent_reading = await named_profile.read_opened_conversation(page, text=sent_text)
    sent_state, _sent_why = named_profile.message_verdict(
        opened,
        sent_reading,
        held_in_place=sent_held,
        typed=True,
        conversation_is_theirs=sent_reading.get("holding_title_kind") == "owner",
        send_attempted=True,
    )
    return {"wait": sent_wait, "held": sent_held, "after": sent_reading, "state": sent_state}


async def _first_contact_send_check(
    page: Any, spec: WriteSpec, grant: WriteGrant
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A FIRST CONTACT, HIS WORDS IN THE BOX -- typed now, or already there as a
    draft: the bounded wait for its Send to turn on, then the whole
    last-moment check, as for every message (the order of 2026-09-28 17:37;
    session 4 measured Send turning on after the words land, and a check
    read straight after the fill refused a message every link of the chain
    had cleared). The wait decides nothing; the check decides."""
    waited = await named_profile.wait_for_send_enabled(page)
    checked = await named_profile.composer_send_gate(
        page, text=_text_component_of(spec, grant.target), first_contact=True
    )
    return waited, checked


async def _reply_send_check(
    page: Any, spec: WriteSpec, grant: WriteGrant
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A REPLY, HIS WORDS IN THE BOX -- typed now, or already there as a draft:
    the bounded wait for the reply form's Send to turn on, then the whole
    last-moment check as before (the order of 2026-09-28 21:08; session 5
    measured the reply's Send still disabled straight after the fill, the
    race session 4 met on a first contact). The wait decides nothing."""
    waited = await threads.wait_for_reply_send_enabled(page)
    checked = await threads.reply_send_gate(
        page, text=_text_component_of(spec, grant.target)
    )
    return waited, checked


async def _opened_conversation_gate(
    page: Any, spec: WriteSpec, grant: WriteGrant, *, address_before_press: Optional[str]
) -> dict[str, Any]:
    """After the Message press and BEFORE a word is typed: may they go in?

    A BOUNDED WAIT for a composer to be drawn (it decides nothing -- see
    :func:`named_profile.wait_for_opened_composer`), then three reads, none
    of them a navigation: WHETHER the press moved the browser (the address
    after it, compared in a condition with the one before it -- the landing
    was already held to the named profile before the press, so an unchanged
    address is still that profile), what the profile now names and whose
    conversation the one composer sits in (the page's own comparisons), and
    the conversation the press opened, with his words compared in the page
    for the before-count. Neither address is bound to anything a navigation
    could take. The decision is :func:`named_profile.opened_conversation_gate`'s.

    THE WAIT COMES FIRST so the address is read after it: a press that
    navigates may not have moved ``page.url`` the instant it returned.
    """
    composer_wait = await named_profile.wait_for_opened_composer(page)
    try:
        still_on_the_profile = (
            address_before_press is not None and str(page.url) == address_before_press
        )
    except Exception:  # noqa: BLE001 - an unreadable address is not the profile
        still_on_the_profile = False
    profile_after = await dom.read_named_profile(page)
    conversation = await named_profile.read_opened_conversation(
        page, text=_text_component_of(spec, grant.target)
    )
    return named_profile.opened_conversation_gate(
        profile_after,
        conversation,
        still_on_the_profile=still_on_the_profile,
        composer_wait=composer_wait,
    )


#: THE ACTIONS THAT TYPE INTO A CONVERSATION'S OWN REPLY BOX, and whose submit
#: is therefore gated by :func:`threads.reply_send_gate` rather than by the
#: publish gate the plain typing branch would otherwise fall into. A set rather
#: than a test on the action name for the reason the two sets above give.
REPLY_ACTIONS: frozenset[str] = frozenset({"send_reply"})

#: LANE U, 2026-10-10: the uploads whose Send is appended by
#: :func:`attachments.attachment_send_gate` after the file is handed over --
#: a set beside ``REPLY_ACTIONS`` rather than in it, because nothing is typed
#: and the reply's draft rule and words check do not apply.
ATTACHMENT_SEND_ACTIONS: frozenset[str] = frozenset({"send_attachment"})

#: WHICH FIELD EACH WAIT FOR SEND RETURNS, read into the receipt's
#: ``send_enabled_wait.enabled`` (2026-11-28, lane ci8). The first contact's and
#: the reply's waits return ``enabled``. The attachment's,
#: ``attachments.wait_for_attachment_drawn``, returns ``drawn``: the file's
#: name drew in the form AND Send turned on. Reading ``enabled`` from it read a
#: field it never returns, so every attachment send's receipt said Send had
#: never turned on, a claim the tool had not derived.
SEND_WAIT_FIELD: dict[str, str] = {action: "drawn" for action in ATTACHMENT_SEND_ACTIONS}


#: ``ADDRESSED_TYPING_ACTIONS`` STOOD HERE until 2026-09-27: the actions that
#: typed TWO things, a subject into one control and the content into another.
#: Its one member was ``send_message``, which typed a NAME as the subject;
#: the set left with that action (lane L5, the orchestrator's order of 23:36).


#: ACTIONS WHOSE SUBMIT CONTROL DOES NOT EXIST UNTIL THE FILL LANDS, so it
#: cannot be named in advance and must be identified by ARRIVAL.
#:
#: WHY THIS IS A SEPARATE SET FROM TYPING_ACTIONS. ``publish_post`` types too
#: and needs no delta: its submit is drawn from the start and merely DISABLED,
#: so the fill produces a state change on a control that was already there.
#: The comment surface draws a control named ``Comment`` that is ENABLED while
#: the box is empty -- so "present and enabled" is true before anything is
#: typed, and a gate keyed on it would press the FOCUS AFFORDANCE and return
#: something indistinguishable from success. One measured boolean separates
#: the two surfaces and it changes which instrument works.
DELTA_SUBMIT_ACTIONS: frozenset[str] = frozenset({"comment_on_item"})


#: ACTIONS THAT CHANGE A FIELD IN AN EDITOR AND THEN COMMIT IT WITH ``Save``.
#: Added 2026-09-24 (lane L7), because ``update_profile_field`` never pressed
#: Save: after its fill it fell through to the POST composer's gate, which
#: found no post editor on the intro editor and pressed nothing, and the
#: verification then read the unsaved dialog back as a success. The gate that
#: decides this action's press is ``profile_editor.read_save_gate``, and it is
#: reached after a fill AND after a select -- a select drains before the click
#: loop, so it has to be asked for there too.
EDITOR_SAVE_ACTIONS: frozenset[str] = frozenset({"update_profile_field"})


async def _comment_submit_gate(
    page: Any, before: dict[str, int]
) -> dict[str, Any]:
    """THE DELTA GATE: identify the submit by the fact that it ARRIVED.

    A name is shared by two controls here and a position is not a property, so
    neither can identify the submit. What identifies it is that IT DID NOT
    EXIST until there was something to submit.

    THE RULE, and every branch of it refuses rather than guessing:

    * exactly ONE name that was absent before is present after -> that name is
      the submit, and the click is aimed at it;
    * a name's COUNT merely grew (``Comment`` 1 -> 2) -> REFUSED. Two controls
      share a name and only position separates them, which is the thing this
      package will not do;
    * nothing new, or several new -> REFUSED.

    IT IS EXPECTED TO REFUSE ON FIRST USE, and that is the design rather than a
    defect. His screenshot shows a blue button reading ``Comment`` beside an
    existing control named ``Comment``, which is the second branch. Nobody has
    MEASURED the submit's accessible name -- measuring it requires the fill,
    and the fill is the act this gate exists to authorise. So the refusal
    carries the observation, and the first supervised run is what settles it:
    exactly the shape ``unsave_job`` took when its ON label could not be
    observed until one write produced it.

    THE NEW NAME MUST ALSO BE SELECTOR-SAFE. ``read_comment_surface`` returns
    SHAPES, so a control whose label carried a member's name comes back with
    the identity substituted out -- and therefore unusable to build a selector
    from. That is the correct outcome: a control this server cannot name
    without naming a person is a control it does not press.

    "NOTHING ARRIVED" IS NOT ONE CLAIM, AND THIS GATE NOW SAYS SO. Added
    2026-09-04: LinkedIn draws menu roles this census counts but cannot name
    -- opening a comment's own overflow menu measures three
    ``[role="menuitem"]`` nodes (``Copy link to comment``, ``Edit``,
    ``Delete``), and ``dom.CENSUS_CONTROL_SELECTOR`` carries no menu role at
    all, so a change routed through one would not show up in ``names``
    either way. A gate that reported that the same way it reports a page that
    truly held still would be certifying a measurement it never took. See
    ``2b_menu_items_present`` below: it fires only when arrival is empty AND
    the page carries menu items, and it says the absence is UNKNOWN rather
    than clean -- distinct from ``2_nothing_arrived``, which is the reading
    this gate is actually equipped to vouch for.
    """
    reading = await dom.read_comment_surface(page)
    out: dict[str, Any] = {
        "proceed": False,
        "selector": "",
        "observed": {
            "editors": reading.get("editors"),
            "controls_read": reading.get("controls_read"),
            "menus": reading.get("menus"),
            "menu_items": reading.get("menu_items"),
        },
        "why": "",
        "refused_condition": None,
        # WHAT ARRIVED, reported whether or not it is usable. This is the
        # measurement the first refusal exists to produce.
        "arrived": [],
        "grew": [],
    }
    if reading.get("error"):
        out["refused_condition"] = "0_read_failed"
        out["why"] = (
            "the permalink could not be read after the fill, so nothing is "
            f"known about what appeared: {reading['error']}"
        )
        return out
    editors = coerce.as_count(reading.get("editors"))
    if editors != 1:
        out["refused_condition"] = "1_editor_absent"
        out["why"] = (
            f"{editors} comment editor(s) after the fill, "
            "where exactly one is the shape measured. Zero means the page "
            "changed under the gate, not that the comment is ready."
        )
        return out

    after = dict(reading.get("names") or {})
    arrived = sorted(name for name in after if name not in before)
    grew = sorted(
        name
        for name, count in after.items()
        if name in before and count > before[name]
    )
    out["arrived"] = arrived
    out["grew"] = grew

    # THE MENU CASE, CHECKED BEFORE THE ORDINARY "NOTHING ARRIVED" READING,
    # because it is a different claim and must not be reported as the same
    # one. ``2_nothing_arrived`` below means this reader looked at the whole
    # page and can vouch that nothing new is there. It cannot vouch for that
    # here: the census counts menu items but names none of them (see
    # ``dom.CENSUS_CONTROL_SELECTOR`` and the 2026-09-04 correction on
    # ``read_comment_surface``), so if the page now carries menu items, a
    # fill routed into one would leave ``arrived`` exactly this empty without
    # the page actually having held still. Gated on ``not arrived`` alone --
    # ``arrived`` growing to one or several is still decided the ordinary way
    # below, menu items or not, because those branches do not depend on this
    # reader's blind spot.
    if not arrived:
        menu_items = coerce.as_count(reading.get("menu_items"))
        if menu_items > 0:
            out["refused_condition"] = "2b_menu_items_present"
            out["why"] = (
                f"nothing arrived, but the page carries {menu_items} menu "
                "item(s) that this census does not enumerate -- opening a "
                "comment's own overflow menu draws role=menuitem nodes "
                "(Copy link to comment, Edit, Delete measured), and no "
                "member of the control selector this reader names sees one. "
                "So this is NOT the same claim as '2_nothing_arrived': "
                "whether the fill landed on a menu item this census cannot "
                "see is UNKNOWN, not clean, and this refusal says so rather "
                "than reporting the absence the ordinary case reports."
            )
            return out

    if len(arrived) != 1:
        out["refused_condition"] = (
            "2_nothing_arrived" if not arrived else "3_several_arrived"
        )
        out["why"] = (
            f"{len(arrived)} control name(s) appeared after the fill that were "
            f"not there before, where exactly one is aimable. Names whose "
            f"COUNT grew instead: {grew or 'none'}. A count growing means two "
            "controls now share one name -- most likely the submit wearing "
            f"the same name as the {dom.COMMENT_CONTROL_NAME!r} affordance "
            "already on the page -- and only position separates them, which "
            "is what this refuses. THIS IS THE MEASUREMENT: the submit's real "
            "accessible name has never been observed, and observing it needs "
            "the fill that just happened. Report these lists."
        )
        return out

    name = arrived[0]
    try:
        selector = dom.comment_submit_selector(name)
    except Exception as exc:  # noqa: BLE001 - a refusal, not a failure
        out["refused_condition"] = "4_name_not_selector_safe"
        out["why"] = (
            f"exactly one control arrived and its shaped name cannot build a "
            f"selector: {type(exc).__name__}. That happens when the name "
            "carried somebody's identity and was substituted out, which is "
            "the correct outcome -- a control this server cannot name without "
            "naming a person is one it does not press."
        )
        return out
    out["proceed"] = True
    out["selector"] = selector
    out["why"] = (
        f"exactly one control name appeared after the fill -- {name!r} -- "
        "that was not on the page before it. It is identified by ARRIVAL "
        "rather than by a name two controls share or a position that is not a "
        "property, and it is the first observation of this control anywhere."
    )
    return out


async def _publish_submit_gate(page: Any) -> dict[str, Any]:
    """THE GATE BETWEEN THE FILL AND THE CLICK, and the reason typing is safe.

    The fill puts text in the composer and publishes nothing. This decides
    whether the publish control may be pressed, by READING the composer that
    the fill just changed rather than assuming it now looks the way it did in
    a capture.

    WHY A TRANSITION IS THE EVIDENCE, and why this action has one when its
    nearest neighbour does not. ``Post`` is measured **disabled on an empty
    composer**, on three settle-agreeing readings. So a fill that worked
    produces something this server can SEE: the control becomes enabled. That
    is not an inference about what the fill did to LinkedIn -- it is a reading
    of the page after it.

    THE COMMENT SURFACE HAS NO SUCH TRANSITION, which is why this gate is not
    reusable there and why ``comment_on_item`` is not shipping on this
    machinery. Its control is named ``Comment`` and is measured ENABLED while
    the box is empty, count 1, on the same permalink. A gate asking "is a
    control named Comment present and enabled" is satisfied by the page
    BEFORE anything is typed, so it would press the focus affordance and
    produce something indistinguishable from success. Same family, opposite
    outcome, one measured boolean apart.

    FOUR CONDITIONS, all required:

    1. the editor is still there -- exactly one, so the fill landed somewhere
       this gate can account for;
    2. exactly one publish control is drawn;
    3. it is ENABLED, which on this surface means the composer has content;
    4. the read itself did not error.

    An abort here is cheap and the cost is stated rather than implied: the
    composer holds typed text that was never published, and whether LinkedIn
    saves that as a draft is UNMEASURED -- 17 candidate draft-listing
    addresses were run against the read boundary on 2026-08-31 and all 17 were
    refused, so there is no surface on which one could be found or removed.
    """
    reading = await dom.read_post_composer(page)
    out: dict[str, Any] = {
        "proceed": False,
        "selector": dom.post_submit_selector(),
        "observed": reading,
        "why": "",
        "refused_condition": None,
    }
    if reading.get("error"):
        out["refused_condition"] = "0_read_failed"
        out["why"] = (
            "the composer could not be read after the fill, so nothing is "
            f"known about whether it is ready to publish: {reading['error']}"
        )
        return out
    editors = coerce.as_count(reading.get("editors"))
    if editors != 1:
        out["refused_condition"] = "1_editor_absent"
        out["why"] = (
            f"{editors} post editor(s) are on the page after "
            "the fill, where exactly one is the shape this was measured on. "
            "Zero means the composer is gone, which is a page that changed "
            "under the gate rather than a composer declining to publish."
        )
        return out
    submits = coerce.as_count(reading.get("submits"))
    if submits != 1:
        out["refused_condition"] = "2_no_submit_control"
        out["why"] = (
            f"{submits} publish control(s) named {dom.POST_SUBMIT_NAME!r} are "
            "drawn, where exactly one is required. More than one and pressing "
            "either would be picking by position."
        )
        return out
    if reading.get("submit_enabled") is not True:
        out["refused_condition"] = "3_submit_disabled"
        out["why"] = (
            "the publish control is drawn and NOT enabled after the fill. On "
            "this surface it is measured disabled while the composer is "
            "empty, so this reads as the text not having landed -- and a "
            "disabled control is not pressed to find out."
        )
        return out
    out["proceed"] = True
    out["why"] = (
        "the editor is present and the publish control went from the "
        "disabled state this surface draws when empty to enabled, which is "
        "the observable transition a fill produces here."
    )
    return out


# ``_typeahead_gate``, ``_recipient_gate`` AND ``_send_gate`` STOOD HERE until
# 2026-09-27: the gates between ``send_message``'s two fills. The first two
# compared HIS WORD for a person against the typeahead's suggestions and the
# committed recipient's label -- a name as the aim -- and the third gated the
# composer's Send. All three left with that action (lane L5, the
# orchestrator's order of 23:36; PEOPLE-DATA-MITIGATIONS, mitigation 6). The
# sends that remain are gated by ``threads.reply_send_gate`` and
# ``named_profile.composer_send_gate``.


async def _apply_submit_gate(page: Any) -> dict[str, Any]:
    """THE GATE BETWEEN THE TWO CLICKS, and the reason apply may be performed.

    The first click opens the modal and submits nothing. This decides whether
    the second one may happen, by READING the modal that just opened rather
    than trusting that it resembles the one that was measured.

    WHY THIS IS THE WHOLE SAFETY ARGUMENT. Exactly ONE posting's apply flow has
    ever been observed: a single screen, one enabled "Submit application", no
    Next. Generalising from one observation to every posting on LinkedIn would
    be a guess, and the thing guessed about cannot be taken back. So the
    generalisation is not made -- the shape is re-checked live, and anything
    that is not the measured shape STOPS.

    An abort here is cheap, which is why this is the right place to stop: the
    first click opened a modal and may leave a draft in his job tracker, and a
    draft is not an application. Stopping costs a draft. Being wrong costs an
    application nobody can withdraw.

    FIVE CONDITIONS, all required:

    1. the modal rendered at all;
    2. exactly one control carries LinkedIn's own submit test hook;
    3. that control is visible and not disabled;
    4. its accessible name corroborates the hook -- both fields must agree,
       because the hook still says "easy-apply" while the name says "Submit",
       and each has its own way of being wrong;
    5. **ZERO advance controls are visible.** This is the condition that
       catches the case nobody has measured -- a multi-step posting. A flow
       with a Next in it is a shape this package has never seen finish, and it
       will not be walked on the assumption that it resembles the one that was.
    """
    modal: dict[str, Any] = {}
    for _ in range(APPLY_MODAL_POLLS):
        modal = await dom.read_apply_modal(page)
        if modal.get("modal_present") and modal.get("submit_present"):
            break
        await page.wait_for_timeout(APPLY_MODAL_POLL_MS)

    out: dict[str, Any] = {
        "proceed": False,
        "selector": dom.APPLY_SUBMIT_SELECTOR,
        "modal": modal,
        "why": "",
        # WHICH OF THE FIVE REFUSED, as a code rather than only as prose.
        # ``None`` on the proceed path.
        #
        # ADDED 2026-08-31, AFTER AN APPLY WAS PERFORMED LIVE AND STOPPED
        # HERE. The gate held, on an irreversible action, on a real posting
        # with a real employer at the other end -- that is the design working.
        # What it could not do is say WHICH condition stopped it: this dict
        # was assigned inside ``perform`` and never read again, so every
        # sentence below reached nobody.
        #
        # It is the same defect this package has fixed three times elsewhere
        # -- ``save_job``'s refusal that would not say what it saw,
        # ``_read_tracker`` discarding its own counts, ``parse_job_card``'s
        # two indistinguishable ``None``s -- and APPLY IS WHERE IT MATTERS
        # MOST, because the caller cannot re-run to learn more: a retry on an
        # action that may have half-landed is what the docstring forbids.
        "refused_condition": None,
    }
    if not modal.get("modal_present"):
        out["refused_condition"] = "1_modal_absent"
        out["why"] = (
            "the apply modal never rendered after the control was clicked, so "
            "nothing was submitted. This is the same non-hydration that makes "
            "postings read as having no apply control at all."
        )
        return out
    if not modal.get("submit_present"):
        out["refused_condition"] = "2_no_submit_control"
        out["why"] = modal.get("why") or (
            "the modal rendered but carries no submit control this reader "
            "recognises."
        )
        return out
    if not modal.get("advance_scan_complete"):
        out["refused_condition"] = "5_advance_scan_incomplete"
        out["why"] = (
            "THE SCAN FOR ADVANCE CONTROLS DID NOT FINISH, so the empty list "
            "beside it means UNKNOWN and not none. This modal draws "
            f"{modal.get('buttons_total')} buttons and the reader walks at "
            f"most {dom.APPLY_ADVANCE_SCAN_LIMIT} of them, refusing rather "
            "than sampling; a control it could not read, or a locator that "
            "raised, lands here too. Condition 5 asks whether this flow has a "
            "Next in it, and an unfinished scan cannot answer that -- so the "
            "answer is no submit, on the same rule this server applies to a "
            "badge that did not render: absent is not zero."
        )
        return out
    if modal.get("advance_names"):
        out["refused_condition"] = "5_multi_step_flow"
        out["why"] = (
            "THIS FLOW HAS MORE THAN ONE STEP -- it draws "
            f"{modal['advance_names']} alongside its submit. Only a "
            "single-screen flow has ever been measured, so a multi-step one "
            "is refused rather than walked: filling in steps nobody has seen, "
            "to reach a submit that cannot be withdrawn, is exactly the guess "
            "this server does not make. Apply on the posting yourself."
        )
        return out
    if not modal.get("submit_enabled"):
        out["refused_condition"] = "3_submit_disabled"
        out["why"] = (
            "the submit control is present but disabled, which means the form "
            "wants something it has not got. What that something is has never "
            "been measured, and supplying it would be guessing at required "
            "fields on an irreversible action."
        )
        return out
    name = str(modal.get("submit_name") or "")
    if "submit" not in name.lower():
        out["refused_condition"] = "4_name_does_not_corroborate"
        out["why"] = (
            f"the control carrying {dom.APPLY_SUBMIT_HOOK} is named {name!r}, "
            "which does not corroborate the hook. Both fields have to agree "
            "before an irreversible control is pressed."
        )
        return out

    out["proceed"] = True
    out["why"] = (
        f"single-screen flow: one enabled control named {name!r} carrying "
        f"{dom.APPLY_SUBMIT_HOOK}, and zero advance controls out of "
        f"{modal.get('buttons_total')} buttons ALL of which were read. The "
        "count is here because 'none found' is only worth anything alongside "
        "'and the search finished'."
    )
    return out


def typed_text_residue(
    spec: WriteSpec,
    *,
    fills_made: int,
    submit_clicks: int,
    click_error: Optional[str],
    words_already_in_place: bool = False,
) -> Optional[dict[str, Any]]:
    """What is left IN HIS COMPOSER after a typing action, said out loud.

    ``submit_clicks`` IS NOT THE NUMBER OF CLICKS, and the rename is the
    fix rather than the decoration. This parameter was ``clicks_made`` and
    it was handed ``perform``'s raw click counter, which was sound while
    every click a typing action made WAS a submit. ``send_message`` broke
    that on 2026-09-03 (it was retired on 2026-09-27; ``message_from_profile``'s
    Message press is the non-submit click that remains): it pressed a
    TYPEAHEAD SUGGESTION between its two
    fills, and that click dispatches nothing. Fed the raw count, this
    function would have reported ``submit_was_pressed: True`` and
    ``left_in_the_composer: False`` on a run that pressed a name in a
    dropdown and then REFUSED at the recipient gate -- both false, on the
    action where a false receipt costs the most, and it would have told
    him there was nothing on his screen while his composer held somebody's
    name.

    So the caller subtracts, and the parameter is NAMED for the claim it
    makes. A click that is not a submit must not move the submit count,
    and a parameter called ``clicks_made`` invites the next caller to make
    the same substitution for the same reason.

    THE FAILURE THIS EXISTS FOR, found 2026-09-02. ``publish_post`` and
    ``comment_on_item`` FILL and then CLICK, and for a day and a half the
    click could not resolve at all -- so the text landed in his composer, the
    submit raised, ``perform`` caught it into ``click_error``, and the receipt
    reported a failure. It failed SAFE. **It did not fail CLEANLY.**

    A draft sitting in his UI that he did not put there is a side effect he
    did not consent to, even though nothing published. Nothing in the old
    receipt said the text was there; a reader saw an error and would
    reasonably conclude nothing had happened.

    IT IS NOT A CLEARING MUTATION AND MUST NOT BECOME ONE. The operator's
    ruling is to TELL HIM and let him decide. Clearing would mean a second
    write to undo a failed write, which is more machinery pointed at his
    account, taken on this server's own judgement, at exactly the moment this
    server has just demonstrated it cannot reliably press a button.

    ALWAYS PRESENT FOR A TYPING ACTION, never omitted on the happy path. An
    absent block would make "no text was left" and "nobody checked" the same
    answer, which is the absent-is-not-zero rule on the field where the wrong
    reading leaves his words on screen.
    """
    if spec.action not in TYPING_ACTIONS:
        return None
    if fills_made < 1 and words_already_in_place:
        # THE DRAFT RULE (the order of 2026-09-28 17:37): nothing was typed
        # because his words were ALREADY in the box -- a draft LinkedIn kept.
        # "Nothing was typed, no draft to clear" would be half true, and the
        # half it drops is the one on his screen.
        pressed = submit_clicks > 0
        return {
            "text_was_entered": False,
            "words_were_already_in_the_box": True,
            "submit_was_pressed": pressed,
            "left_in_the_composer": not pressed,
            "click_error": click_error,
            "what_to_do": (
                "NOTHING WAS TYPED: the box already held exactly the words you "
                "confirmed -- a draft LinkedIn kept from an earlier attempt -- and "
                "Send was never pressed, so they are still in the composer on "
                "LinkedIn. Clear them yourself if you do not want them there."
                if not pressed
                else
                "Nothing was typed: the box already held exactly the words you "
                "confirmed -- a draft LinkedIn kept -- and Send WAS pressed. "
                "Whether it went is 'verification''s answer, not this one."
            ),
        }
    if fills_made < 1:
        return {
            "text_was_entered": False,
            "left_in_the_composer": False,
            "what_to_do": (
                "Nothing was typed. The action stopped before the fill, so "
                "there is no draft to clear."
            ),
        }
    submitted = submit_clicks > 0
    return {
        "text_was_entered": True,
        # WHETHER THE SUBMIT WAS PRESSED, which is NOT whether it posted.
        # ``verification`` answers the second question and this one does not
        # pretend to.
        "submit_was_pressed": submitted,
        "left_in_the_composer": not submitted,
        "click_error": click_error,
        "what_to_do": (
            "THE TEXT WAS TYPED AND THE SUBMIT WAS NEVER PRESSED, so it is "
            "still sitting in the composer on LinkedIn where anyone using "
            "this browser would see it. Nothing was published. GO AND CLEAR "
            "IT YOURSELF if you do not want it there -- this server will not "
            "type again to undo a failed write, and it is telling you rather "
            "than deciding for you."
            if not submitted
            else
            "The text was typed and the submit WAS pressed. Whether it "
            "actually posted is a different question and is answered by "
            "'verification', not here."
        ),
    }


def _typed_text_with_the_box(
    block: Optional[dict[str, Any]], spec: WriteSpec, words_left: Optional[bool]
) -> Optional[dict[str, Any]]:
    """A Message from a profile's typed-text block, with WHERE HIS WORDS ARE
    read in place as the verdict is written (``words_left_in_the_box``: True,
    False, or None when it could not be told) -- beside the counts' inference,
    so a caller told "not sent" knows a draft may be there (the call of
    2026-09-28 19:48). Every other action's block is as it was."""
    if block is None or spec.action not in (OPEN_THEN_TYPE_ACTIONS | REPLY_ACTIONS):
        return block
    return {**block, "words_left_in_the_box": words_left}


async def _settings_after_press(
    page: Any, settings_target: Any, settings_before: Optional[dict[str, Any]]
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """After the generic settings writer's press (lane S, 2026-10-10).

    The bounded wait for the control to read the destination
    (``profile_editor.wait_for_state``, deciding nothing), then whether ONLY
    that control moved (``settings_writer.only_that_control_moved``), then
    the page's Save gate -- asked only if it did. READS ONLY; ``perform``
    appends a Save press to its one click queue on ``save["proceed"]``.
    Returns ``(wait, check, save)``.
    """
    admitted, control, destination = settings_target
    _reading, wait = await profile_editor.wait_for_state(
        page,
        lambda: settings_writer.read_control(page, control),
        lambda reading: settings_writer.reads(reading, destination),
    )
    after = await settings_writer.snapshot(page)
    check = settings_writer.only_that_control_moved(
        settings_before, after, control, reached=bool(wait.get("reached"))
    )
    if check["proceed"]:
        save = await settings_writer.save_gate(page, admitted)
    else:
        save = {
            "needed": admitted.save_label is not None,
            "proceed": False,
            "selector": "",
            "why": "not asked: " + str(check.get("why") or ""),
        }
    return wait, check, save


def _settings_press_block(
    settings_target: Any,
    settings_before: Optional[dict[str, Any]],
    wait: Optional[dict[str, Any]],
    check: Optional[dict[str, Any]],
    save: Optional[dict[str, Any]],
    *,
    attempted: bool,
) -> dict[str, Any]:
    """The receipt's account of a settings press (lane S, 2026-10-10). PURE.

    Counts and verdicts only: what the page drew before (``snapshot_counts``,
    never a value), the wait, the only-it-moved verdict and the Save gate. A
    check of ``None`` means the post-press step never ran -- the press did not
    land or raised -- and is said as such, never as a pass.
    """
    admitted, control, destination = settings_target or (None, None, "")
    block: dict[str, Any] = {
        "page": getattr(admitted, "name", None),
        "control": getattr(control, "label", None),
        "kind": getattr(control, "kind", None),
        "requested": destination or None,
        "controls_before": settings_writer.snapshot_counts(settings_before),
        "wait": wait,
        "check": check
        or {"proceed": False, "code": "not_run", "why": "the post-press step did not run.", "moved": None},
        "save": save
        or {"needed": None, "proceed": False, "selector": "", "why": "the post-press step did not run."},
    }
    # STOP ON EVERY PRESS THAT DID NOT PASS, on a page that stores on the
    # press (``settings_writer.press_stop``). Until a cold review read it, this
    # was set for ``another_control_moved`` alone -- one shape of five -- and
    # no test read it.
    stop = settings_writer.press_stop(admitted, check, attempted=attempted)
    if stop is not None:
        block["stop"] = stop
    return block


class _PerformRefused(WriteAttemptError):
    """A refusal ``perform`` composed itself, inside its dispatch block.

    Its message names the action, a digest prefix or a control KIND -- never a
    selector and never a library's text -- and it IS the reason the write
    stopped, so ``click_error`` keeps it. Everything else raised in that block
    keeps only its type (ERROR-MESSAGE-RULED-AT-THE-RAISE). What each message
    may interpolate is pinned by
    ``tests/test_a_write_receipt_carries_no_library_message.py``.
    """


async def perform(
    navigator: Any, page: Any, grant: WriteGrant
) -> dict[str, Any]:
    """Perform the ONE action this grant is permission for. THE ONLY WRITER.

    This is the only function in this package that changes anything on
    LinkedIn, and the only one named in ``readonly.SANCTIONED_MUTATIONS``. The
    scanner still reports its click; what changed on 2026-08-23 is that the
    report is now expected, by path and function and kind, and a second one
    anywhere would fail ``tests/test_readonly.py``.

    FIVE GATES BEFORE ANYTHING MOVES, and they are not redundant -- each
    refuses something the others let through:

    1. **The flag.** Writes are off per process unless deliberately enabled.
    2. **The grant, REDEEMED.** ``perform`` does not redeem its own permission;
       it requires a grant that :func:`consume` has already burned. So the
       token check -- single use, right action, right target, not expired --
       has provably happened before this function is entered, and a caller
       cannot skip it by handing over a fresh grant object: since 2026-11-29
       (the cold boundary review's F5) ``perform`` admits only the grant OBJECT
       ``consume`` handed out (:data:`_HANDED_OUT`), not superseded by a newer
       preview of the same target, and still inside its 120 s life.
    3. **The write door**, :func:`assert_write_url`: the url is REBUILT from
       the grant, never accepted, and the forbidden list is not shortened.
    4. **The read door**, ``readonly.assert_read_url``, on the same navigation,
       plus the auth-wall check. The grant is permission; the url check is the
       door; a navigation passes both or it does not happen.
    5. **THE LIVE LABEL.** The control about to be clicked is re-read ON THE
       PAGE, and must be wearing exactly the accessible name that means the
       state this action is valid from.

    WHY GATE 5 REPLACED THE THING THIS DOCSTRING USED TO PROMISE. It said the
    click would "re-check the observation's age before it moves anything". That
    cannot work as stated, and the arithmetic says so: an observation dies in
    30 seconds while a grant lives for 120, because one is a reading of
    LinkedIn and the other is a human deciding. Enforcing the 30 would refuse
    every confirmation a person actually took time over; enforcing the 120
    would be the grant check wearing a second name. So the age is REPORTED --
    the operator sees how stale the preview he read was -- and the real
    precondition is a fresh read of the very control, which is strictly
    stronger than an age bound and costs nothing, since the page has to be open
    to be clicked. For ``save_job`` it is also an INDEPENDENT corroboration: the
    preview took its direction from the saved LIST, and this takes it from the
    BUTTON.

    NOTHING RAISES AFTER THE CLICK, and that is deliberate rather than sloppy.
    Once the button has been pressed, the single most important fact in the
    world is that it was pressed; an exception thrown on the way home would
    replace that fact with a stack trace, and the operator would retry and
    toggle it back. Every post-click outcome comes back as a field.

    VERIFICATION IS FROM A DIFFERENT SURFACE WHERE ONE EXISTS. The click
    happens on the posting; the confirmation is read off the tracker, because
    a control that redraws itself is the weakest possible witness to its own
    effect. WHICH TAB depends on the action, and this sentence named only one
    of them until 2026-08-31: the save pair is confirmed from
    ``?stage=saved`` and an APPLY from ``?stage=applied``. Apply fell through
    to the saved read, whose three answers do not include ``"applied"``, so
    the comparison could not pass and every apply this server performed was
    going to report ``"unknown"``. ``update_setting`` has no second surface at
    all and says so rather than implying one.

    Returns a block whose ``performed`` field has THREE values, not two:
    ``True``, ``False``, and ``"unknown"``. The third is for a click whose
    effect nobody could establish -- a verification read that raised, or a
    list too partial to settle it. IT IS NOT THE ANSWER FOR "it did not
    happen": that is ``False``, and an action whose "did not happen" state is
    not the state it was valid FROM names it in
    ``WriteSpec.not_performed_state``. Apply is the one that needs it, and it
    is the one where the distinction matters most, because the docstring
    forbids retrying to find out.
    """
    # ORDER MATTERS HERE, and it is the order of how fundamental each refusal
    # is rather than the order they were written in. The flag governs whether
    # this process may write AT ALL, so it answers before anything about which
    # action was asked for -- otherwise an unperformable action with writes off
    # reports "not performable", which is true and is not the reason.
    if not writes_enabled():
        raise WriteAttemptError(
            f"writes are disabled: set {WRITES_FLAG}=1 to enable them."
        )
    # EXACTLY A WriteGrant (W-BIS's W1d): a subclass can answer two reads of one
    # field two ways through a property, so the spec taken here and the value the
    # identity check reads below could name two different actions.
    if type(grant) is not WriteGrant:
        raise WriteAttemptError(
            "perform takes a WriteGrant, exactly -- not a subclass -- and nothing else"
        )
    spec = spec_for_action(grant.action)
    _refuse_unperformable(spec)
    # THE CAPTURE-PENDING DOOR AT THE CLICK SITE (the cold boundary review's
    # F5): an action entered into PERFORMABLE while its capture has not landed
    # was refused here only because ``anchor_label_for`` happened to have no
    # branch for it. Membership is not enough at THIS door either: the action
    # must leave CAPTURE_PENDING, which is the capture landing.
    if spec.action in CAPTURE_PENDING:
        raise WriteAttemptError(
            f"{spec.action!r} is not performed: its capture has not landed ("
            + CAPTURE_PENDING[spec.action]
            + "), so there is no measured control to press. Entering PERFORMABLE "
            "alone is not enough at any door."
        )
    if not grant.consumed:
        raise WriteAttemptError(
            "this grant has not been redeemed. A write is performed against a "
            "grant that consume() has already burned, so the token checks -- "
            "single use, this action, this target, not expired -- have "
            "provably run. perform does not redeem its own permission."
        )
    # SINGLE USE AT THIS DOOR TOO, 2026-09-23. ``consume`` burns the TOKEN and
    # returns the grant OBJECT; before this line, a caller holding that object
    # could hand it here twice and be clicked twice. Marked on ENTRY rather
    # than after the click, so a perform that refuses part-way still spends the
    # grant: a refused write is re-attempted from a fresh preview, never from a
    # grant that has already been to the page once.
    if grant.performed:
        raise WriteAttemptError(
            "this grant has already been used once. A grant is permission to "
            "perform ONE action ONE time: its token was burned when it was "
            "redeemed, and the redeemed grant is refused a second perform, so "
            "holding on to it buys nothing. Run the preview again."
        )
    # ONLY A GRANT THE DOOR HANDED OUT (F5, G2). ``consumed`` is a public field,
    # so a grant built by hand with ``consumed=True`` passed every line above
    # and reached the load, and the sentence in this docstring -- "a caller
    # cannot skip it by handing over a fresh grant object" -- was not so. The
    # registry holds the OBJECT consume returned, compared by identity: a copy
    # with the same token is not it, and a grant a newer preview superseded is
    # gone from it.
    redeemed = _HANDED_OUT.get(grant.token) if type(grant.token) is str else None
    if redeemed is None or redeemed.grant is not grant:
        raise WriteAttemptError(
            "this grant was not handed out by consume(), or a newer preview of the "
            "same action and target superseded it. perform acts only on the grant "
            "object the door redeemed from a live token; one built by hand, or "
            "one replaced by a later preview, performs nothing. Run the preview "
            "again."
        )
    # THE FIELDS THE DOOR REDEEMED, COMPARED (the warm review's W1). Identity
    # guards the object against FORGERY, not against REWRITING: the right object
    # could carry another target, a sibling action or a refreshed clock, and it
    # reached the load 26, 26 and 40 times of 40. A rewritten grant is spent.
    # W1b: EVERY field the act reads, BY IDENTITY -- the token, action, target and
    # clock, the sitting, and the observation and preview objects themselves. A
    # tuple ``!=`` deferred to a lying subclass's own ``__eq__``, and the sitting,
    # observation and preview were not compared at all.
    if _rewritten_fields(grant, redeemed):
        _HANDED_OUT.pop(grant.token, None)
        raise WriteAttemptError(
            "this grant was REWRITTEN after consume() handed it out: its action, "
            "its target or its clock is not the one the door redeemed it for. A "
            "grant is permission for what was confirmed, and a changed one "
            "performs nothing. Run the preview again."
        )
    # THE 120 SECOND LIFE, AT THIS DOOR TOO (F5, G1), read from the SNAPSHOT (W1).
    # It was checked only by ``consume``, so a grant redeemed in time and then
    # held for an hour still reached the load. A grant is permission to act SOON.
    age = _clock() - redeemed.minted_at
    if age > GRANT_TTL_SECONDS:
        _HANDED_OUT.pop(grant.token, None)
        raise WriteAttemptError(
            f"this grant's {GRANT_TTL_SECONDS:.0f}s life has ended: it was minted "
            f"{age:.0f}s ago. Redeeming it in time does not extend it -- a grant is "
            "permission to act soon after a preview that looked. Run the preview "
            "again."
        )
    grant.performed = True
    _HANDED_OUT.pop(grant.token, None)
    # FROM HERE ON THE ACT READS A VIEW BUILT FROM THE SNAPSHOT (W1b), never the
    # caller's object: an in-place change to its observation's facts or its
    # preview's approved digest, made after consume, reaches nothing below.
    grant = _view_of(redeemed)
    # AND THE SPEC IS THE VIEW'S (W-BIS's W1d). The one above was taken from the
    # caller's object before the identity check; nothing derived from that object
    # is read past this line, so its two doors are asked again of the view.
    spec = spec_for_action(grant.action)
    _refuse_unperformable(spec)
    if spec.action in CAPTURE_PENDING:
        raise WriteAttemptError(
            f"{spec.action!r} is not performed: its capture has not landed ("
            + CAPTURE_PENDING[spec.action] + ")."
        )

    observation = grant.observation
    if observation is None:
        raise WriteAttemptError(
            "this grant carries no reading. A grant is minted only by a "
            "preview that re-read the target live, so one without an "
            "observation was not built by preview and will not be acted on."
        )

    if spec.action in ai_generation_write.ACTIONS:
        # AN AI GENERATION TAKES ITS OWN PATH FROM HERE (lane build31,
        # 2026-11-29, the boundary change). The four gates above have run --
        # the flag, the grant redeemed, single use at this door, the reading.
        # Gate 5, the live label, has nothing to read: NOTHING IS PRESSED. The
        # act is ONE load of the composed address, rebuilt from the grant by
        # the write door (gate 3) and opened through the generation door
        # INSTEAD of the read door (gate 4), which refuses it (R2: no read
        # admission of either overlay). ``ai_generation_write.fire`` asks the
        # family's own gates again, takes the preview's quota reading, writes
        # the one ledger line, loads once and measures; nothing raises after
        # the load. The VIEW is registered as the one being acted on for the
        # fire's duration (W-BIS's W1e), and fire refuses any other object.
        with _acting(grant):
            generation_receipt = await ai_generation_write.fire(
                navigator, page, grant, spec=spec, url=_generation_address(spec, grant)
            )
        generation_receipt["where_to_look"] = _where_to_look(spec.action)
        return generation_receipt

    anchor = anchor_label_for(spec, grant.target)
    if anchor is None and spec.action not in _SAVE_FAMILY:
        # A WRONG ERROR IS WORSE THAN NO ERROR. The message below is written
        # for the save family and names the save control by name; it fired on
        # an APPLY until 2026-08-26 and sent its reader off to photograph a
        # save label while the real gap was a missing branch in
        # anchor_label_for. Guarded rather than reworded, so the accurate,
        # specific text survives where it is accurate and cannot be borrowed
        # by an action it does not describe.
        raise WriteAttemptError(
            f"{spec.action!r} has no measured anchor and will not be "
            "performed. Every action perform can execute names the accessible "
            "name its control must be wearing before it may be clicked, and "
            f"anchor_label_for has no branch for {spec.action!r} -- so there "
            "is no measured label to match and a selector would have to be "
            "guessed. That is not a thing this function does on a write. Add "
            "the branch, with the label a capture actually shows."
        )
    if anchor is None:
        # UNREACHABLE THROUGH ANY SHIPPED ACTION SINCE 2026-08-30, and kept
        # DELIBERATELY rather than by inertia -- this repo's own rule is that a
        # check which cannot fail certifies nothing, so the call has to be made
        # out loud. Both save-family actions now resolve an anchor because
        # shape.SAVE_LABELS holds both states; every other performable action
        # returns from its own branch in anchor_label_for above the table
        # lookup. So nothing in PERFORMABLE can arrive here today.
        #
        # It stays because what it now catches is a REGRESSION rather than a
        # missing measurement: a save-family action lands here if and only if
        # shape.SAVE_LABELS loses the row for the state that action is valid
        # from. That is a real way to break this package -- an edit to the
        # table, a bad merge -- and the failure it would otherwise produce is a
        # None anchor reaching save_control_selector.
        #
        # It is REACHABLE ON PURPOSE from the suite, with a synthetic spec
        # whose from_state is in no table, so it is a guard that has been shown
        # failing rather than an assertion nobody has ever fired.
        raise WriteAttemptError(
            f"{spec.action!r} has no measured anchor and will not be "
            f"performed. It is valid from {spec.from_state!r}, and "
            f"shape.SAVE_LABELS maps no accessible name to that state -- it "
            f"currently holds {sorted(shape.SAVE_LABELS)}. THIS DOES NOT MEAN "
            "THE LABEL IS UNMEASURED, and it did until 2026-08-30, when the "
            "ON state was observed four times and written down. It means the "
            "table no longer carries the row this action needs, which for a "
            "shipped action is a regression rather than a gap: check what "
            "removed it. A selector is not guessed here under either reading."
        )

    # Gates 3 and 4: the write door, then the read door, on the same url.
    #
    # THE SUBJECT HALF, through the SAME derivation the door rebuilds with.
    # This line formatted the canonical target until 2026-09-05, which for
    # ``comment_on_item`` produced an address with his comment text inside it;
    # fixing only ``assert_write_url`` would have moved the refusal from
    # "fails its own pattern" to "is not this grant's target" without making
    # the action reachable, because a door that rebuilds correctly still
    # refuses a caller that built it wrongly. MEASURED in exactly that
    # intermediate state before this line was changed too.
    url = assert_write_url(
        str(spec.url_template or "").format(
            target=url_target_of(spec, grant.target)
        ),
        grant,
    )

    # THE AMENDED CONDITION 1'S ACCOUNT-LEVEL READING, for an editor write
    # only, and TAKEN BEFORE THE CHANGE IS ENTERED -- the amendment's own word
    # (SELF-PROFILE-EDIT-NOTIFY-CONDITION-AMENDED) -- which here means before
    # the editor is even opened: the setting lives on another page. Wired
    # 2026-09-27 by the live lane at the seam ``profile_editor.ACCOUNT_READINGS``
    # describes. A READ of his own settings page, admitted for reading only;
    # nothing is pressed there.
    #
    # IT DECIDES NOTHING HERE. It is handed to every save-gate call below and
    # the gate decides: a dialog that draws its own notify control is governed
    # by that control whatever this reads. A reading that could not be taken
    # is None -- never 'off' -- and the gate refuses on it like any other.
    account_setting: Optional[dict[str, Any]] = None
    account_share_updates: Optional[str] = None
    if spec.action in EDITOR_SAVE_ACTIONS:
        account_setting = await _read_account_share_updates(navigator, page)
        account_share_updates = account_setting.get("reading")

    if spec.action in NAMED_PROFILE_ACTIONS:
        # THE NAMED-PROFILE DOOR, NOT THE READ DOOR (2026-09-27). The write
        # door above has rebuilt the address from the grant; this loads it
        # through the only door that admits a third party's profile, which
        # rebuilds it again from the same segment.
        landed = await _load_named_profile(navigator, page, spec, grant.target)
    else:
        landed = await _load(
            navigator,
            page,
            url,
            surface=_WRITE_SURFACE_FOR_ACTION.get(spec.action)
            or _WRITE_SURFACE.get(spec.target_kind, "linkedin"),
        )

    # We must be on the page the grant names -- compared by job id for a
    # posting, and whole for a list. See :func:`_assert_landed_on_target`.
    _assert_landed_on_target(spec, grant, landed)

    # THE EDITOR'S DIALOG, WAITED FOR BEFORE ANYTHING READS IT (2026-09-28, the
    # live lane's session 4). LinkedIn draws the intro editor's dialog on its
    # own schedule after the address loads: live, P B9's write read it at once
    # and refused ``0_editor_not_found`` with nothing pressed, and another load
    # found it drawn at the landing. A LIVENESS BOUND THAT DECIDES NOTHING --
    # ``profile_editor.wait_for_editor_dialog`` -- so the gate below still reads
    # the page for itself and refuses a dialog never drawn, or drawn twice,
    # exactly as it did. Its reading is on the receipt.
    editor_dialog_wait: Optional[dict[str, Any]] = None
    if spec.action in EDITOR_SAVE_ACTIONS:
        editor_dialog_wait = await profile_editor.wait_for_editor_dialog(page)

    # Gate 5: the control itself, read live, on the page about to be clicked.
    # A STAR SO THE OTHER EIGHT ARMS NEED NO EDIT. Only the arm with a choice
    # to report returns a fourth element; everything else is a click, which is
    # what this defaults to.
    live_state, live_why, selector, *live_kind = await _live_control(
        page, spec, grant, anchor
    )
    control_kind = live_kind[0] if live_kind else "click"
    # THE ORIGIN CHECK GOES THROUGH ``valid_from`` NOW, and that is what makes
    # a multi-state action performable at all. It was ``live_state !=
    # spec.from_state``, which for an action whose ``from_state`` is ``None``
    # -- there is no single origin -- refuses EVERY reading it could ever
    # take. That is not a gate refusing something; it is a gate that cannot
    # pass, and it was invisible while no such action was in PERFORMABLE.
    origin_ok, origin_why = valid_from(spec, live_state, grant.target)
    if not origin_ok or not selector:
        raise WriteAttemptError(
            f"refusing to click: {origin_why or 'no selector was built.'} "
            f"{live_why} "
            + (
                spec.wrong_state_note
                or (
                    "On a toggle, acting from the wrong state performs the "
                    "OPPOSITE action, so this stops rather than treating it "
                    "as a no-op."
                )
            )
            + " This reading is fresher than the one in the preview and it "
            "wins."
        )

    # ---- everything above may raise; nothing below does --------------------
    #
    # THIS ONE CALL SITE FIRES TWICE FOR APPLY, stated in capitals because
    # readonly.SANCTIONED_MUTATIONS says "one click in writes.perform" and a
    # reader would otherwise reasonably conclude that one click HAPPENS.
    #
    # The allowlist is keyed by (path, function, kind) and the scanner counts
    # CALL SITES, so draining a queue keeps exactly the guarantee that list was
    # written to give -- there is one place in this package that clicks, and a
    # reviewer reads it -- where a second literal page.click would create a
    # second place to audit. The queue is also what makes the SECOND GATE
    # possible: the follow-up click is appended only if a fresh read of the
    # modal says it should be, so the decision to submit is taken AFTER the
    # modal exists rather than planned before it does.
    click_error: Optional[str] = None
    clicks_made = 0
    # HOW MANY OF THOSE CLICKS SUBMITTED NOTHING, counted separately
    # because the two numbers stopped being the same one on 2026-09-03.
    # It is INCREMENTED WHERE THE CLICK IS RECOGNISED rather than derived
    # afterwards from the action and the count: a derivation would have to
    # re-decide which click this was, and that decision already exists
    # below. See ``typed_text_residue``. THE PRESS THAT ONLY OPENS A COMPOSER
    # (2026-09-27): a named-person Message press dispatches nothing. (A
    # typeahead click was counted here too until ``send_message`` was
    # retired the same day.)
    opener_clicks = 0
    opened_gate: Optional[dict[str, Any]] = None
    fills_made = 0
    apply_gate: Optional[dict[str, Any]] = None
    publish_gate: Optional[dict[str, Any]] = None
    send_gate: Optional[dict[str, Any]] = None
    # A FIRST CONTACT'S LAST TWO READINGS (2026-09-28, the addendum of 13:03):
    # what its Send left, read in place right after the press, and the gate
    # of the close step that follows a sent one. ``closer_clicks`` counts the
    # press that only closed the bubble -- it dispatched nothing either.
    first_contact_after: Optional[dict[str, Any]] = None
    close_gate: Optional[dict[str, Any]] = None
    closer_clicks = 0
    # AND THE ORDER OF 17:37's TWO: how long a first contact's Send took to
    # turn on after his words were in the box, and whether those words were
    # already there -- a draft LinkedIn kept -- so that nothing was typed.
    send_enabled_wait: Optional[dict[str, Any]] = None
    drafts_used = 0
    # THE EDITOR'S COMMIT GATE, for EDITOR_SAVE_ACTIONS only, and the poll
    # that follows its press. See ``profile_editor``.
    editor_save_gate: Optional[dict[str, Any]] = None
    editor_close: Optional[dict[str, Any]] = None
    # THE SWITCH'S OWN READINGS, for the one control_kind that is a switch
    # (the Premium badge, P B9): condition 1 read BEFORE the press, the
    # switches read after it, and whether only the badge moved.
    switch_gate: Optional[dict[str, Any]] = None
    switch_after_press: Optional[dict[str, Any]] = None
    switch_check: Optional[dict[str, Any]] = None
    switch_fresh: dict[str, Any] = {}
    # THE MENU GATE, for MENU_ITEM_ACTIONS only: what the page drew after the
    # disclosure press, and what the item press left behind. See group_leave.
    menu_gate: Optional[dict[str, Any]] = None
    menu_after_press: Optional[dict[str, Any]] = None
    # WHAT AN INVITATION ANSWER'S ONE PRESS DREW (lane build-net2, 2026-11-26),
    # for ``invitation_acts.ACTIONS`` only: counts and closed words, read
    # before anything navigates. See ``invitation_acts.read_after_press``.
    invitation_after_press: Optional[dict[str, Any]] = None
    # THE CURATION GATE (lane build-net2, 2026-11-26, N 154): what the menu
    # drew after the trigger press, and what "Not interested" left.
    curation_gate: Optional[dict[str, Any]] = None
    curation_after_press: Optional[dict[str, Any]] = None
    # THE UNDO GATE (lane deletes33's Round T, N 154's round trip), for
    # ``mark_not_interested_and_undo`` only: what the hide drew, whether its
    # undo may be pressed, and what the undo left.
    undo_gate: Optional[dict[str, Any]] = None
    undo_after_press: Optional[dict[str, Any]] = None
    # THE UNFOLLOW'S CONFIRMATION GATE (2026-10-10), read after its press: what
    # the press drew, and whether the confirm control may be pressed.
    unfollow_confirm_gate: Optional[dict[str, Any]] = None
    # THE GROUP COMPOSER'S OPENED GATE and what Post left, for
    # GROUP_COMPOSER_ACTIONS only (lane build-msg2). Its Post gate is
    # ``publish_gate``, the composer's own block.
    group_opened: Optional[dict[str, Any]] = None
    group_after_post: Optional[dict[str, Any]] = None

    # THE TYPING PLAN, and it is a QUEUE FOR THE SAME REASON THE CLICK PLAN IS.
    #
    # readonly.SANCTIONED_MUTATIONS is keyed by (path, function, kind) and the
    # scanner counts CALL SITES, so draining a queue keeps the guarantee that
    # list exists to give: there is ONE place in this package that types, and a
    # reviewer reads it. A second literal page.fill anywhere would be a second
    # place to audit and a second entry to justify.
    #
    # THE TEXT IS NEVER COMPOSED HERE. It comes out of the GRANT, which is the
    # canonical target the preview printed and the token was minted against --
    # so the bytes typed are the bytes he read, and consume() already refused
    # any token whose target did not match. That is the operator's "exact text
    # verbatim in the preview" condition enforced by construction rather than
    # by care, and tests/test_typed_bytes.py asserts the identity.
    fill_plan: list[tuple[str, str]] = []
    # THE THIRD MUTATION KIND, 2026-09-02. A profile field is either typed into
    # or CHOSEN FROM, and which one is a property of the CONTROL rather than of
    # the action -- ``City`` is an input and ``Country/Region`` is a select, in
    # the same editor, behind the same tool.
    #
    # STILL EXACTLY ONE ``fill_plan.append``, and that is deliberate rather
    # than tidy. ``test_the_fill_types_the_grants_own_text_and_nothing_else``
    # asserts on the AST that this module has ONE fill site, so that the string
    # typed is provably a slice of the very target the token was minted
    # against. A second append would have satisfied the same behaviour while
    # dissolving that proof, so the branch chooses a PLAN and the append
    # happens once.
    select_plan: list[tuple[str, str]] = []
    if control_kind == "select_option":
        select_plan.append((selector, _text_component_of(spec, grant.target)))
    elif spec.action in GROUP_COMPOSER_ACTIONS:
        # NOTHING IS QUEUED BEFORE THE CLICK (lane build-msg2): the group's
        # composer does not exist until its trigger is pressed, so the queue
        # starts with that press alone, and his words are appended inside the
        # loop only when ``group_composer.opened_gate`` proceeds.
        pass
    elif spec.action in OPEN_THEN_TYPE_ACTIONS:
        # NOTHING IS QUEUED BEFORE THE CLICK (2026-09-27). The composer this
        # action types into does not exist until the Message press opens it,
        # so the queue starts empty, the press is the first click, and his
        # words are appended inside the loop only when
        # ``_opened_conversation_gate`` says exactly one empty composer opened.
        pass
    elif spec.action in REPLY_ACTIONS and live_state == threads.REPLY_WORDS_IN_PLACE:
        # THE DRAFT RULE ON THE REPLY PATH (2026-09-28 21:08): his words are
        # already in the box, whole and nothing else. Nothing is queued to
        # type, and nothing to press: the wait and the check run below,
        # before the loop, and queue Send only if every condition holds.
        pass
    elif spec.action in TYPING_ACTIONS or control_kind == "fill":
        fill_plan.append((selector, _text_component_of(spec, grant.target)))
    # THE ADDRESS BEFORE THE PRESS, for OPEN_THEN_TYPE_ACTIONS only (2026-09-27):
    # what the gate after the press compares against, in a condition, to tell
    # a press that opened a composer from one that navigated. It is taken
    # after the landing was held to the named profile and before any click,
    # and it is never navigated to.
    address_before_press: Optional[str] = None
    # AND FOR AN INVITATION ANSWER (lane build-net2, 2026-11-26): the Withdraw
    # control is a LINK whose address is the site root, so the after-press
    # reading says, in a condition, whether a press moved the address.
    if spec.action in OPEN_THEN_TYPE_ACTIONS or spec.action in invitation_acts.ACTIONS:
        try:
            address_before_press = str(page.url)
        except Exception:  # noqa: BLE001 - absent means "cannot tell": refuses
            address_before_press = None
    # THE FOURTH QUEUE, 2026-09-04, AND IT IS A QUEUE FOR THE REASON THE OTHER
    # THREE ARE. ``readonly.SANCTIONED_MUTATIONS`` is keyed by
    # ``(path, function, kind)`` and the scanner counts CALL SITES, so
    # draining a queue keeps exactly the guarantee that list exists to give:
    # there is ONE place in this package that hands a file to a browser, and a
    # reviewer reads it. A second literal ``page.set_input_files`` anywhere
    # would be a second place to audit and a second entry to justify.
    #
    # THE PATH IS NEVER COMPOSED HERE. It is a component of the GRANT --
    # the canonical target the preview printed and the token was minted
    # against -- resolved and checked by ``uploads.resolve_upload_file``. See
    # :func:`_file_component_of`.
    upload_plan: list[tuple[str, uploads.UploadFile]] = []
    if spec.action in UPLOAD_ACTIONS:
        upload_plan.append((selector, _file_component_of(spec, grant.target)))
    reply_words_in_place = (
        spec.action in REPLY_ACTIONS and live_state == threads.REPLY_WORDS_IN_PLACE
    )
    click_plan: list[str] = (
        [] if (fill_plan or select_plan or upload_plan or reply_words_in_place) else [selector]
    )

    # THE BEFORE-READING FOR A DELTA ACTION, taken here because it must happen
    # BEFORE the fill and nowhere else. It is a READ -- a census of shaped
    # control names -- so it adds no mutation and no call site.
    comment_gate: Optional[dict[str, Any]] = None
    before_names: dict[str, int] = {}
    if spec.action in DELTA_SUBMIT_ACTIONS:
        before_names = dict(
            (await dom.read_comment_surface(page)).get("names") or {}
        )

    # THE PRIOR VALUE, READ BEFORE ANYTHING IS TYPED and on a page already
    # open. It is the whole of the restore path: this server will not put a
    # value back, so the ONE thing it owes him is the exact string it is about
    # to overwrite, verbatim, while it still exists to be read.
    #
    # A READ, ON THE SAME PAGE, THROUGH A DECLARED SCRIPT. No navigation, no
    # new waiver, and it happens here rather than in the preview because the
    # preview reads his profile and the value lives in the editor.
    prior_value: Optional[str] = None
    prior_why = ""
    badge_before: Optional[dict[str, Any]] = None
    # THE SELECT PATH'S PRESS READINGS (2026-09-28, the live lane's session 5):
    # every field's value before the change, the bounded wait after it, and
    # whether only the chosen field moved -- which Save now waits on.
    editor_values_before: Optional[dict[str, Any]] = None
    field_wait: Optional[dict[str, Any]] = None
    field_check: Optional[dict[str, Any]] = None
    switch_wait: Optional[dict[str, Any]] = None
    badge_value = grant.target.partition(TARGET_JOIN)[2].strip()
    if spec.action == "update_profile_field" and control_kind == "switch":
        # THE PREMIUM BADGE: the prior value is the switch's state, read by
        # its title in the page -- and the same reading holds the OTHER
        # switch's state, which is what later proves only this one moved.
        badge_before = await profile_editor.read_premium_badge(page)
        prior_value, prior_why = profile_editor.premium_badge_value(badge_before)
    elif spec.action == "update_profile_field":
        prior_field, _, _ = grant.target.partition(TARGET_JOIN)
        prior_value, prior_why = await _editor_value_of(
            page, prior_field.strip(), when="before the write"
        )
        if control_kind in ("select_option", "fill"):
            # EVERY FIELD'S VALUE BEFORE THE CHANGE (2026-09-28, the live
            # lane's session 5; the fill path since the orchestrator's
            # follow-up of 21:57): what ``profile_editor.only_the_field_moved``
            # compares against after it, so Save is pressed only when the
            # chosen or typed field, and no other, moved.
            editor_values_before = await _editor_values_or_refusal(page)

    # THE SETTINGS WRITER'S BEFORE-READINGS (lane S, 2026-10-10), taken on the
    # page already open and before anything is pressed: every switch,
    # checkbox, radio and select on it, position by position -- what
    # ``settings_writer.only_that_control_moved`` compares against after the
    # press -- and the control's value, which is the whole of the restore path.
    settings_target: Optional[tuple[Any, Any, str]] = None
    settings_before: Optional[dict[str, Any]] = None
    settings_wait: Optional[dict[str, Any]] = None
    settings_check: Optional[dict[str, Any]] = None
    settings_save: Optional[dict[str, Any]] = None
    if spec.action == "set_admitted_setting":
        settings_target = settings_writer.resolve_target(grant.target, TARGET_JOIN)
        settings_before = await settings_writer.snapshot(page)
        prior_value = live_state
        prior_why = live_why

    selects_made = 0
    uploads_made = 0
    uploaded: Optional[dict[str, Any]] = None
    # The name of the file handed over, for the read-back after it (lane U).
    attached_name = ""
    # STRICT PRESSES AND FILLS FOR THE NAMED-PERSON ACTS (2026-09-27): a
    # selector that matches two elements at the moment of the call THROWS
    # instead of taking the first. Their controls carry no position -- the
    # gate required exactly one of each kind where it presses -- so a second
    # match can only be something drawn since the gate read the page: a
    # stranger's control in the topcard, a second topcard, another
    # conversation's composer or Send. MEASURED 2026-09-27 on a local page:
    # ``page.click`` is NOT strict unless asked (two matching buttons, the
    # first was pressed); with ``strict=True`` it raised a strict mode
    # violation.
    #
    # THE PRESSES OF FIVE MORE ACTIONS SINCE LANE L5'S MERGE OF MASTER
    # 52b55b6 -- see STRICT_PRESS_ACTIONS, where each is listed with the
    # measurement that put it there. Their FILLS are not: only the named-person
    # acts' fill was measured strict, so every other fill keeps the call it has
    # always made. A strict violation's message quotes every matched element's
    # outer HTML (scripts/_census_strict_mode_call_sites.py); the except clauses
    # below keep only the exception's TYPE, so none of it reaches a receipt.
    press_strictly = spec.action in STRICT_PRESS_ACTIONS
    fill_strictly = spec.action in NAMED_PROFILE_ACTIONS
    # THE SETTINGS WRITER'S CHOICE IS STRICT TOO (lane S, 2026-10-10, a cold
    # review's finding): its select is aimed by the control's exact name,
    # which the reader required drawn once page-wide, so a second match at
    # the moment of the choice can only be something drawn since. Every other
    # action's select keeps the call it has always made.
    select_strictly = spec.action == "set_admitted_setting"
    settings_refused_before_press = False
    try:
        # A SETTINGS PRESS THE CHECK AFTER IT COULD NOT JUDGE IS NOT MADE
        # (lane S, 2026-10-10, a cold review's HIGH finding). The before
        # snapshot is what ``settings_writer.only_that_control_moved``
        # compares against; one that failed, or drew more controls than this
        # writer reads, can never pass -- and on a page that stores on the
        # press, a press then could only be reported, never checked.
        if spec.action == "set_admitted_setting" and not settings_writer.snapshot_readable(
            settings_before
        ):
            settings_refused_before_press = True
            raise _PerformRefused(
                "refusing to press for 'set_admitted_setting': the page's "
                "switches, checkboxes, radios and selects could not all be read "
                "before the press, so nothing could say afterwards that only "
                "this control moved -- and a page that stores on the press "
                "keeps whatever a press did. Nothing was pressed."
            )
        # THE UPLOAD DRAINS FIRST, AND THE ORDER IS AN ARGUMENT RATHER THAN A
        # PREFERENCE.
        #
        # Every submit gate in this function -- ``_publish_submit_gate``,
        # ``_comment_submit_gate``, ``threads.reply_send_gate`` and
        # ``named_profile.composer_send_gate`` -- decides whether to press
        # submit by READING THE COMPOSER AFTER the content lands. That is the
        # whole design: the decision to submit is taken after there is
        # something to submit rather than planned before it. An upload that
        # ran AFTER those gates would mean the gate approved a submit of a
        # composer that did not yet hold the file, and the thing submitted
        # would not be the thing measured. So the file goes in before any gate
        # looks, and every gate downstream sees the composer he is actually
        # sending.
        #
        # AND IT IS BEFORE ANY CLICK, which is what makes a refusal here
        # harmless: nothing has been dispatched, so stopping costs nothing and
        # leaves nothing half-done.
        while upload_plan:
            upload_selector, upload_file = upload_plan.pop(0)
            # THE BYTES, CHECKED AGAINST THE BYTES HE WAS SHOWN.
            #
            # The grant binds the PATH and ``consume`` has already refused any
            # token whose target did not match -- so the FILE NAMED is
            # provably the file named in the preview. That is not the same
            # claim as the file being the same file: a path is not its
            # contents, and GRANT_TTL_SECONDS is long enough for whatever sits
            # under it to be replaced, edited, or to finish being written.
            #
            # So the digest read when the preview was rendered is carried on
            # the grant and compared here, immediately before the browser is
            # handed anything. A mismatch is a REFUSAL, not a warning: he
            # approved a file he saw the size and the digest of, and this is
            # no longer that file.
            approved = (grant.preview.get("file") or {}).get("sha256_prefix")
            if not approved:
                raise _PerformRefused(
                    f"refusing to upload for {spec.action!r}: this grant "
                    "carries no file digest, so there is nothing to compare "
                    "the file on disk against. A grant reaches here only "
                    "through a preview, and a preview for an uploading "
                    "action reads and prints one -- so this means the grant "
                    "was made some other way. Nothing was uploaded."
                )
            # ONE READ, COMPARED AND HANDED OVER (lane U, 2026-10-10). This
            # read ``uploads.digest_of`` here and then handed the browser the
            # PATH, so a file swapped after the comparison uploaded bytes
            # nobody compared -- measured on the node by
            # ``tests/test_upload_hands_over_verified_bytes.py``. Now the
            # bytes are read ONCE, with every property of the path guard
            # re-run, and the digest compared below is of exactly the bytes
            # the call at the bottom hands over. A refusal by the path guard
            # here leaves in this function's OWN words, interpolating only the
            # action: an exception's text is not carried into a receipt
            # (``tests/test_a_write_receipt_carries_no_library_message.py``),
            # and the preview, run again, prints the guard's exact reason.
            try:
                verified_bytes = attachments.read_once(upload_file)
            except WriteAttemptError as exc:
                raise _PerformRefused(
                    f"refusing to upload for {spec.action!r}: the file no "
                    "longer passes the path guard it passed at the preview -- "
                    "it was moved, replaced, emptied, grown past the cap, or "
                    "is no longer a regular file inside the upload directory. "
                    "Preview it again to read which. Nothing was uploaded and "
                    "nothing was clicked."
                ) from exc
            current = verified_bytes.digest
            if current != approved:
                raise _PerformRefused(
                    f"refusing to upload for {spec.action!r}: the file at "
                    "that path has changed since you were shown it. The "
                    f"preview read {approved!r} and it now reads {current!r}. "
                    "The token binds the PATH; this comparison is what binds "
                    "the BYTES, and they no longer match. Nothing was "
                    "uploaded and nothing was clicked."
                )
            # THE CONTROL, NOT THE BYTES. Both checks above are about the
            # FILE. This one is about the thing about to receive it, and it is
            # the last thing between a grant and a browser -- deliberately
            # immediately above the call it protects, so a reader sees the
            # check and the handover in one breath and no later edit slips
            # between them.
            #
            # WHAT IT ENFORCES IS NOT A NEW BAR. It is the precondition the
            # sanction itself already states in prose.
            # ``readonly.SANCTIONED_MUTATIONS``'s fifth entry says
            # ``UPLOAD_ACTIONS`` ships empty because "each of the three
            # composers still needs its own file input measured before it can
            # join", and then says wiring the first one "is a one-line diff".
            # Both are true, and together they are the hole: a one-line diff
            # satisfies no comment. This makes the stated requirement
            # executable, so an action added to that set without an arm that
            # MEASURED a file input refuses here, by name, having uploaded
            # nothing.
            #
            # WHY THE CHECK IS ON THE KIND AND NOT ON THE SELECTOR. The kind
            # is derived by ``_live_control`` from the control it actually
            # read -- the same rule ``select_option`` follows, where a tag of
            # ``select`` is what produces that kind. A selector string is a
            # thing this function was handed; a kind is a thing the reader
            # measured. Aiming a file by re-parsing a selector here would be
            # deciding at the call site what the reader was supposed to decide
            # at the page.
            #
            # AND THE SELECTOR IS NOT IN THE MESSAGE, which is not an
            # oversight. ``_live_control`` builds selectors from dom ids, and
            # a dom id on this site can carry an entity identifier. The kind
            # answers the question and carries nothing.
            #
            # MEASURED 2026-09-04 BY THE WAVE THAT BUILT THIS QUEUE, which is
            # why this is a defect and not a hypothetical: with
            # ``publish_post`` forced into ``UPLOAD_ACTIONS``, the selector
            # that arrives here resolves to the POST EDITOR -- a
            # contenteditable div -- and the only thing that refused was
            # Chromium's own type error. That refusal is somebody else's
            # check: it fires on a div, and it would NOT fire on a file input
            # that is simply the wrong one.
            if control_kind != UPLOAD_CONTROL_KIND:
                raise _PerformRefused(
                    f"refusing to upload for {spec.action!r}: the live reader "
                    f"resolved a control it classified as {control_kind!r}, "
                    f"and a file may only be handed to one classified "
                    f"{UPLOAD_CONTROL_KIND!r}. That classification comes from "
                    "the control that was READ on the page, so this says no "
                    "arm of the gate measured a file input for this action -- "
                    "which is exactly what UPLOAD_ACTIONS being empty is "
                    "waiting on. Adding an action to that set does not build "
                    "the arm. Nothing was uploaded and nothing was clicked."
                )
            # THE ONE CALL SITE, and the fifth entry on
            # readonly.SANCTIONED_MUTATIONS. WHAT IS HANDED OVER IS THE
            # VERIFIED BYTES, not a path (lane U, 2026-10-10): the payload
            # carries the bytes ``read_once`` digested above, under the file's
            # own name and the type read from those bytes. The file they came
            # from is ``UploadFile.path`` -- absolute, real, inside the
            # declared root with no link on its chain, re-checked at the read
            # -- and never the string a caller supplied.
            await page.set_input_files(
                upload_selector, verified_bytes.as_payload(), timeout=CLICK_TIMEOUT_MS
            )
            uploads_made += 1
            uploaded = {**upload_file.as_block(digest=current), **verified_bytes.as_block()}
            attached_name = upload_file.name
        # LANE U: THE READ-BACK BEFORE SEND, for the one upload that sends.
        # After the hand-off, a bounded wait -- deciding nothing -- for the
        # form to draw the file's name and turn Send on; then the gate reads
        # the form and appends Send to the ONE click queue only if it draws
        # the file's name EXACTLY ONCE, holds no words, carries no recipient
        # box and shows Send enabled. Reported in the receipt's ``send_gate``
        # block, the field every send already reports in.
        if spec.action in ATTACHMENT_SEND_ACTIONS and uploads_made:
            send_enabled_wait = await attachments.wait_for_attachment_drawn(
                page, attached_name
            )
            send_gate = await attachments.attachment_send_gate(
                page, file_name=attached_name
            )
            if send_gate["proceed"]:
                click_plan.append(send_gate["selector"])
        while select_plan:
            select_selector, select_text = select_plan.pop(0)
            # BY THE OPTION'S OWN LABEL, never by value and never by index.
            # ``label=`` matches the text the page itself renders, which is the
            # same string the value reader observed and the same one the
            # preview printed. An index would be position-aiming; ``value=``
            # would be a submission token the page chose, and neither is the
            # thing he agreed to.
            await page.select_option(
                select_selector,
                label=select_text,
                timeout=CLICK_TIMEOUT_MS,
                strict=select_strictly,
            )
            selects_made += 1
        # THE COMMIT, FOR A CHANGE MADE BY CHOOSING. A select drains before
        # the click loop below, so an editor action asks its save gate HERE;
        # one that changed its field by typing asks inside the loop, after the
        # fill. Either way the press joins the ONE click queue -- no new click
        # call site is bought. Until 2026-09-24 neither path asked at all.
        # EVERY SAVE-GATE CALL PASSES ``account_share_updates`` since
        # 2026-09-27: the account-level reading taken above, BEFORE the change
        # was entered. Until then none did, and the gate refused wherever the
        # dialog drew no notify control. See ``profile_editor.ACCOUNT_READINGS``.
        if spec.action in EDITOR_SAVE_ACTIONS and selects_made:
            # THE CHOSEN FIELD, WAITED FOR, AND ONLY IT MOVED (2026-09-28, the
            # live lane's session 5). A choice can land in the form a moment
            # after the DOM event, as the switch's press did live; Save used to
            # follow the choice at once and ask nothing of the field. Now a
            # bounded wait -- deciding nothing -- lets the field read the
            # requested option, and Save is asked for only if it does and no
            # other field's value moved.
            select_field = grant.target.partition(TARGET_JOIN)[0].strip()
            select_wanted = _text_component_of(spec, grant.target)
            field_after, field_wait = await profile_editor.wait_for_state(
                page,
                lambda: _editor_values_or_refusal(page),
                lambda reading: profile_editor.field_reads(reading, select_field, select_wanted),
            )
            field_check = profile_editor.only_the_field_moved(
                editor_values_before, field_after, select_field, select_wanted
            )
            if field_check["proceed"]:
                editor_save_gate = await profile_editor.read_save_gate(
                    page, account_share_updates=account_share_updates
                )
                if editor_save_gate["proceed"]:
                    click_plan.append(editor_save_gate["selector"])
        # A SETTING CHANGED BY CHOOSING (lane S, 2026-10-10): the select has
        # drained, so its wait, its only-it-moved check and its Save gate run
        # here; a Save joins the one click queue only on the gate's word.
        if spec.action == "set_admitted_setting" and selects_made:
            settings_wait, settings_check, settings_save = await _settings_after_press(
                page, settings_target, settings_before
            )
            if settings_save.get("proceed"):
                click_plan.append(settings_save["selector"])
        # ONE LOOP OVER TWO QUEUES, AND CLICKS DRAIN FIRST.
        #
        # THIS WAS TWO SEQUENTIAL LOOPS -- every fill, then every click -- and
        # ``send_message`` could not be expressed that way: its order was fill
        # the recipient, CLICK a suggestion, then fill the body. It was retired
        # on 2026-09-27; ``message_from_profile`` cannot be expressed that way
        # either -- CLICK the Message control, then fill the body -- nor can a
        # leave, whose second click is appended by a gate after the first.
        #
        # THE ALTERNATIVE WAS A SECOND ``page.click`` CALL SITE, AND IT WAS
        # REFUSED. ``readonly.SANCTIONED_MUTATIONS`` grants
        # ``(writes.py, perform, click)`` once, and the boundary is policed by
        # COUNTED LITERAL CALL SITES, not by the triple -- a second literal
        # ``.click(`` here fails ``test_the_package_contains_exactly_as_many_
        # mutating_calls_as_are_listed`` and its writes.py twin, and the suite
        # already carries ``test_a_second_click_inside_perform_is_still_caught``
        # as the shown-failing control for exactly this. So the Message press
        # drains the SAME queue through the SAME call site that apply's second
        # click, the comment submit, the publish submit and the send all
        # already use. **No new exemption is bought, and none is needed.**
        #
        # NOTHING ELSE REORDERS. ``click_plan`` starts non-empty only when
        # there is no fill and no select to do (see its construction above), so
        # for every other action the queues are never both loaded and
        # click-first is the same sequence it always was.
        # A SWITCH MAY STORE ITSELF THE MOMENT IT IS PRESSED -- whether this
        # one does is not measured -- so its condition 1 is read BEFORE the
        # press, not only before Save. Refused, nothing is pressed at all.
        if control_kind == "switch":
            switch_gate = await profile_editor.read_save_gate(
                page,
                require_save=False,
                account_share_updates=account_share_updates,
            )
            if not switch_gate["proceed"]:
                click_plan.clear()
        if reply_words_in_place:
            # HIS WORDS ARE ALREADY IN THE REPLY BOX (the draft rule): the
            # same wait and the same last-moment check a fill gets, and Send
            # is the one press queued, only if they pass.
            drafts_used += 1
            send_enabled_wait, send_gate = await _reply_send_check(page, spec, grant)
            if send_gate["proceed"]:
                click_plan.append(send_gate["selector"])
        while fill_plan or click_plan:
            if click_plan:
                await page.click(click_plan.pop(0), timeout=CLICK_TIMEOUT_MS, strict=press_strictly)
                clicks_made += 1
                if spec.action in TWO_CLICK_ACTIONS and clicks_made == 1:
                    apply_gate = await _apply_submit_gate(page)
                    if apply_gate["proceed"]:
                        click_plan.append(apply_gate["selector"])
                elif spec.action in OPEN_THEN_TYPE_ACTIONS and clicks_made == 1:
                    # THE MESSAGE PRESS JUST LANDED, AND IT PROVES NOTHING
                    # (2026-09-27). It dispatched nothing -- it opens a
                    # composer -- so it is counted apart from the submits, and
                    # his words are queued ONLY if the gate finds exactly one
                    # empty composer that the press opened, on the named
                    # profile, for a first-degree connection.
                    opener_clicks += 1
                    opened_gate = await _opened_conversation_gate(
                        page, spec, grant, address_before_press=address_before_press
                    )
                    if opened_gate["proceed"] and opened_gate.get("words_in_place"):
                        # THE DRAFT RULE (2026-09-28 17:37): his words are
                        # already in the box, whole and nothing else, so nothing
                        # is typed -- straight to the wait and the check a fill
                        # gets, and Send only if every condition holds again.
                        drafts_used += 1
                        send_enabled_wait, send_gate = await _first_contact_send_check(
                            page, spec, grant
                        )
                        if send_gate["proceed"]:
                            click_plan.append(send_gate["selector"])
                    elif opened_gate["proceed"]:
                        fill_plan.append(
                            (
                                named_profile.COMPOSER_EDITOR_SELECTOR,
                                _text_component_of(spec, grant.target),
                            )
                        )
                elif (
                    spec.action in OPEN_THEN_TYPE_ACTIONS
                    and clicks_made == 2
                    and opened_gate is not None
                    and opened_gate.get("path") == "first_contact"
                ):
                    # A FIRST CONTACT'S SEND JUST LANDED (2026-09-28). What it
                    # left is read IN PLACE now, and the bubble's close control
                    # is queued -- through this same queue -- ONLY if that
                    # reading is a sent message: a conversation headed by the
                    # name, holding his words, the box empty. Escape does not
                    # close it (measured), and nothing else is pressed.
                    first_contact_after = await _first_contact_after_send(
                        page, spec, grant, opened_gate
                    )
                    if first_contact_after["state"] == named_profile.MESSAGE_SENT:
                        close_gate = await named_profile.bubble_close_gate(page)
                        if close_gate["proceed"]:
                            click_plan.append(close_gate["selector"])
                elif (
                    spec.action in OPEN_THEN_TYPE_ACTIONS
                    and clicks_made == 3
                    and close_gate is not None
                    and close_gate.get("proceed")
                ):
                    # THE CLOSE PRESS. It dispatched nothing.
                    closer_clicks += 1
                elif (
                    spec.action == "set_admitted_setting"
                    and clicks_made == 1
                    and not selects_made
                ):
                    # A SETTING CHANGED BY A PRESS (lane S, 2026-10-10): a
                    # switch or a radio was just pressed. The bounded wait,
                    # the only-it-moved check and the Save gate -- and a Save
                    # joins this same queue only on the gate's word. A page
                    # whose capture drew no Save stored on the press.
                    settings_wait, settings_check, settings_save = await _settings_after_press(
                        page, settings_target, settings_before
                    )
                    if settings_save.get("proceed"):
                        click_plan.append(settings_save["selector"])
                elif control_kind == "switch" and clicks_made == 1:
                    # THE SWITCH WAS PRESSED; SAVE IS PRESSED ONLY IF THE
                    # BADGE, AND NOTHING ELSE, MOVED. Read in the dialog,
                    # before Save, against the reading taken before the
                    # press. Otherwise the change sits unsaved and the
                    # verification's fresh navigation discards it.
                    # THE SWITCH, WAITED FOR (2026-09-28, the live lane's
                    # session 5): live, a restore's press did not show in the
                    # read taken straight after it, and the same press flipped
                    # minutes later. A bounded wait for the requested state,
                    # deciding nothing; the rule below decides as it did.
                    switch_after_press, switch_wait = await profile_editor.wait_for_state(
                        page,
                        lambda: profile_editor.read_premium_badge(page),
                        lambda reading: profile_editor.badge_reads(reading, badge_value),
                    )
                    switch_check = profile_editor.badge_moved_alone(
                        badge_before, switch_after_press, badge_value
                    )
                    if switch_check["proceed"]:
                        editor_save_gate = await profile_editor.read_save_gate(
                            page, account_share_updates=account_share_updates
                        )
                        if editor_save_gate["proceed"]:
                            click_plan.append(editor_save_gate["selector"])
                elif spec.action in MENU_ITEM_ACTIONS and clicks_made == 1:
                    # THE DISCLOSURE JUST OPENED A MENU, AND THAT PROVES
                    # NOTHING ABOUT WHOSE. The item is appended to this same
                    # queue only if a fresh read finds exactly one pressable
                    # item on the page and it is inside the row carrying the
                    # grant's id -- through the SAME call site, no second one.
                    menu_gate = await group_leave.menu_item_gate(page, grant.target)
                    if menu_gate["proceed"]:
                        click_plan.append(menu_gate["selector"])
                elif spec.action in MENU_ITEM_ACTIONS and clicks_made == 2:
                    # THE ITEM WAS PRESSED. Read what it left BEFORE anything
                    # navigates -- counts only, and it presses nothing: a
                    # dialog here is a further step that opened and is NOT
                    # taken. The verification's fresh render decides.
                    menu_after_press = group_leave.after_press_note(
                        await group_leave.read_after_press(page, grant.target)
                    )
                elif spec.action == "mark_not_interested" and clicks_made == 1:
                    # THE TRIGGER OPENED A MENU (lane build-net2, N 154): the item
                    # is appended to this same queue only if a fresh read finds
                    # exactly one visible "Not interested" and it is inside the
                    # menu this trigger owns, by id.
                    curation_gate = await feed_curation.menu_item_gate(page)
                    if curation_gate["proceed"]:
                        click_plan.append(curation_gate["selector"])
                elif spec.action == "mark_not_interested" and clicks_made == 2:
                    # THE ITEM WAS PRESSED. What it left, read before anything
                    # else -- counts only; nothing more is pressed.
                    curation_after_press = feed_curation.after_press_note(
                        await feed_curation.read_item(page),
                        before=(curation_gate or {}).get("observed"),
                    )
                elif spec.action == "save_post" and clicks_made == 1:
                    # THE TRIGGER OPENED A MENU (lane msg7, M C36): "Save" is
                    # appended to this same queue only if a fresh read finds
                    # exactly one visible "Save" inside the menu this trigger
                    # owns, by id -- an item already saved draws none.
                    curation_gate = await feed_save.menu_item_gate(page)
                    if curation_gate["proceed"]:
                        click_plan.append(curation_gate["selector"])
                elif spec.action == "save_post" and clicks_made == 2:
                    # THE ITEM WAS PRESSED. What it left, read before anything
                    # else -- counts only; nothing more is pressed -- beside
                    # the count the gate took just before the press.
                    curation_after_press = feed_save.after_press_note(
                        await feed_save.read_item(page),
                        before=(curation_gate or {}).get("observed"),
                    )
                elif spec.action == "unsave_post" and clicks_made == 1:
                    # THE TRIGGER OPENED A MENU (lane deletes33's Round T,
                    # M C37): "Unsave" is appended to this same queue only if a
                    # fresh read finds exactly one visible "Unsave" inside the
                    # menu this trigger owns, by id -- an unsaved item draws
                    # "Save" instead, and is pressed no further.
                    curation_gate = await feed_unsave.menu_item_gate(page)
                    if curation_gate["proceed"]:
                        click_plan.append(curation_gate["selector"])
                elif spec.action == "unsave_post" and clicks_made == 2:
                    # THE ITEM WAS PRESSED. What it left, read before anything
                    # else -- counts only; nothing more is pressed.
                    curation_after_press = feed_unsave.after_press_note(
                        await feed_unsave.read_item(page),
                        before=(curation_gate or {}).get("observed"),
                    )
                elif spec.action == "mark_not_interested_and_undo" and clicks_made == 1:
                    # THE TRIGGER OPENED A MENU (lane deletes33's Round T):
                    # mark_not_interested's gate, unchanged.
                    curation_gate = await feed_curation.menu_item_gate(page)
                    if curation_gate["proceed"]:
                        click_plan.append(curation_gate["selector"])
                elif spec.action == "mark_not_interested_and_undo" and clicks_made == 2:
                    # THE HIDE WAS PRESSED. What it left, then the undo gate:
                    # "Undo" is appended to this same queue only if the hide
                    # drew exactly one NEW visible undo in the page's main,
                    # where the gate before the hide counted none.
                    hide_before = (curation_gate or {}).get("observed")
                    curation_after_press = feed_curation.after_press_note(
                        await feed_curation.read_item(page), before=hide_before
                    )
                    undo_gate = await feed_hide_undo.undo_gate(page, before=hide_before)
                    if undo_gate["proceed"]:
                        click_plan.append(undo_gate["selector"])
                elif spec.action == "mark_not_interested_and_undo" and clicks_made == 3:
                    # THE UNDO WAS PRESSED. What it left, counts only; nothing
                    # more is pressed.
                    undo_after_press = feed_hide_undo.after_undo_note(
                        await feed_curation.read_item(page),
                        before=(undo_gate or {}).get("observed"),
                    )
                elif spec.action in invitation_acts.ACTIONS and clicks_made == 1:
                    # THE ONE PRESS WAS MADE (lane build-net2, 2026-11-26).
                    # Read what it drew BEFORE anything navigates -- counts and
                    # closed words, and it presses nothing: a dialog here is a
                    # further step that opened and is NOT taken (for the
                    # withdraw, LinkedIn's documented confirmation, whose
                    # reading this is). The verification's fresh render decides.
                    invitation_after_press = invitation_acts.after_press_note(
                        await invitation_acts.read_after_press(
                            page,
                            spec.action,
                            named_profile.profile_segment(grant.target),
                            address_before=address_before_press,
                        ),
                        spec.action,
                    )
                elif spec.action in CONVERSATION_MENU_ACTIONS and clicks_made == 1:
                    # THE TRIGGER OPENED THE CONVERSATION'S MENU, AND THAT
                    # DISPATCHED NOTHING (lane build-msg2). The word is re-read
                    # in the menu that opened, and the item is appended to this
                    # same queue only when it is drawn exactly once and its
                    # inverse not at all; otherwise the same trigger is
                    # appended to CLOSE the menu, while it reads expanded, and
                    # nothing inside the menu is ever pressed.
                    opener_clicks += 1
                    menu_gate = await conversation_menu.menu_item_gate(page, spec.action)
                    if menu_gate["proceed"]:
                        click_plan.append(menu_gate["selector"])
                    elif menu_gate.get("close_selector"):
                        click_plan.append(menu_gate["close_selector"])
                elif spec.action in CONVERSATION_MENU_ACTIONS and clicks_made == 2:
                    if menu_gate is not None and menu_gate.get("proceed"):
                        # THE ITEM WAS PRESSED. What it drew is read BEFORE
                        # anything else -- counts and closed words, and nothing
                        # in a dialog it drew is pressed (delete's receipt).
                        menu_after_press = conversation_menu.after_press_note(
                            await conversation_menu.read_after_press(page)
                        )
                    else:
                        # THE CLOSE PRESS of a menu the gate would not act in.
                        closer_clicks += 1
                elif spec.action in GROUP_COMPOSER_ACTIONS and clicks_made == 1:
                    # THE TRIGGER OPENED THE GROUP'S COMPOSER, AND THAT
                    # DISPATCHED NOTHING (lane build-msg2). His words are
                    # queued only if exactly one EMPTY group composer opened.
                    opener_clicks += 1
                    await group_composer.wait_for_composer(page)
                    group_opened = group_composer.opened_gate(
                        await group_composer.read_composer(page)
                    )
                    if group_opened["proceed"]:
                        fill_plan.append(
                            (group_composer.EDITOR, _text_component_of(spec, grant.target))
                        )
                elif spec.action in GROUP_COMPOSER_ACTIONS and clicks_made == 2:
                    # POST WAS PRESSED. What it left is read IN PLACE, counted,
                    # before anything else; nothing it drew is pressed.
                    group_after_post = await group_composer.read_after_post(page)
                elif spec.action == "unfollow_company" and clicks_made == 1:
                    # THE UNFOLLOW WAS PRESSED, AND THAT PROVED NOTHING LIVE
                    # (2026-10-10, the live lane's session 7: one press, and the
                    # reload read the row still following). Read what the press
                    # drew BEFORE anything navigates; its confirmation's own
                    # confirm control is appended to this same queue only if a
                    # fresh read finds exactly one dialog and exactly one
                    # control in it named the inverse action.
                    unfollow_confirm_gate = await _unfollow_confirm_gate(page, grant.target)
                    if unfollow_confirm_gate["proceed"]:
                        click_plan.append(unfollow_confirm_gate["selector"])
                continue
            fill_selector, fill_text = fill_plan.pop(0)
            await page.fill(fill_selector, fill_text, timeout=CLICK_TIMEOUT_MS, strict=fill_strictly)
            fills_made += 1
            # THE GATE BETWEEN THE FILL AND THE CLICK. The submit selector is
            # appended only if a fresh read says it should be, so the decision
            # to submit is taken AFTER the text is in the box rather than
            # planned before it.
            #
            # TWO GATES BECAUSE THE TWO SURFACES ANSWER DIFFERENT QUESTIONS. A
            # composer's submit is already drawn and merely disabled, so the
            # fill produces a STATE CHANGE. A comment's submit does not exist
            # until the fill lands, so it is identified by ARRIVAL. Same act,
            # two instruments, and using either on the other's surface would
            # press the wrong control.
            if spec.action in DELTA_SUBMIT_ACTIONS:
                comment_gate = await _comment_submit_gate(page, before_names)
                if comment_gate["proceed"]:
                    click_plan.append(comment_gate["selector"])
            elif spec.action in EDITOR_SAVE_ACTIONS:
                # THE EDITOR'S OWN COMMIT, AND NOT THE COMPOSER'S. This action
                # reached the ``else`` below until 2026-09-24, where the POST
                # composer's gate looked for a post editor on the intro editor,
                # found none, and pressed nothing -- so Save was never pressed.
                # THE TYPED FIELD, WAITED FOR, AND ONLY IT MOVED (the
                # orchestrator's follow-up of 2026-09-28 21:57): the select
                # path's rule on the fill path. A bounded wait, deciding
                # nothing, for the field to read EXACTLY the typed value; Save
                # is asked for only if it does and no other field moved.
                fill_field = grant.target.partition(TARGET_JOIN)[0].strip()
                field_after, field_wait = await profile_editor.wait_for_state(
                    page,
                    lambda: _editor_values_or_refusal(page),
                    lambda reading: profile_editor.field_reads(reading, fill_field, fill_text),
                )
                field_check = profile_editor.only_the_field_moved(
                    editor_values_before, field_after, fill_field, fill_text
                )
                if field_check["proceed"]:
                    editor_save_gate = await profile_editor.read_save_gate(
                        page, account_share_updates=account_share_updates
                    )
                    if editor_save_gate["proceed"]:
                        click_plan.append(editor_save_gate["selector"])
            elif spec.action in GROUP_COMPOSER_ACTIONS:
                # THE GROUP COMPOSER, held to the reply's bar (lane build-msg2):
                # one composer, one editor holding EXACTLY his words, Post now
                # on, and still no Schedule post. Reported as ``publish_gate``.
                # A bounded wait for Post to turn on comes first; it decides
                # nothing.
                await group_composer.wait_for_post_enabled(page)
                publish_gate = group_composer.post_gate(
                    await group_composer.read_composer(
                        page, text=_text_component_of(spec, grant.target)
                    )
                )
                if publish_gate["proceed"]:
                    click_plan.append(publish_gate["selector"])
            elif spec.action in OPEN_THEN_TYPE_ACTIONS:
                # THE COMPOSER THE PRESS OPENED, held to the reply's bar
                # (2026-09-27): no recipient box, one editor, one Send, the
                # fill landed, and the box holds EXACTLY the grant's words.
                # A FIRST CONTACT waits, bounded, for its Send to turn on
                # first (2026-09-28 17:37); the conversation path is as it was.
                if opened_gate is not None and opened_gate.get("path") == "first_contact":
                    send_enabled_wait, send_gate = await _first_contact_send_check(
                        page, spec, grant
                    )
                else:
                    send_gate = await named_profile.composer_send_gate(
                        page,
                        text=_text_component_of(spec, grant.target),
                        first_contact=False,
                    )
                if send_gate["proceed"]:
                    click_plan.append(send_gate["selector"])
            elif spec.action in REPLY_ACTIONS:
                # A CONVERSATION'S OWN SEND, gated on the transition its form
                # draws (disabled while empty, enabled once the words land),
                # on no recipient box having appeared, and on the box holding
                # EXACTLY the grant's words -- a message is irreversible, so
                # words changed as they were typed are not sent. Reported in
                # the receipt's ``send_gate`` block, which is the field a
                # reader of any send already looks at. SINCE 2026-09-28 21:08
                # it first waits, bounded, for Send to turn on: session 5 read
                # it disabled straight after the fill.
                send_enabled_wait, send_gate = await _reply_send_check(page, spec, grant)
                if send_gate["proceed"]:
                    click_plan.append(send_gate["selector"])
            else:
                publish_gate = await _publish_submit_gate(page)
                if publish_gate["proceed"]:
                    click_plan.append(publish_gate["selector"])
    except _PerformRefused as exc:
        # A REFUSAL THIS FUNCTION COMPOSED, and its message is the reason.
        click_error = str(exc)
    except Exception as exc:  # noqa: BLE001 - reported, never re-raised
        # THE TYPE ONLY, for every action: a failed press quotes the selector
        # it waited on, and a selector can carry his target -- the rail's
        # carries the profile segment he gave, and the typeahead's carried his
        # needle until ``send_message`` was retired
        # (ERROR-MESSAGE-RULED-AT-THE-RAISE). Lane L8 reached the same rule for
        # its menu item actions from the other side -- the one disclosure a
        # leave presses is labelled with the group's NAME, which may be a
        # person's and may not leave in a receipt (PEOPLE-DATA-MITIGATIONS
        # item 3) -- and the merge of 2026-09-27 keeps lane G's wider form,
        # which already covers it.
        click_error = type(exc).__name__

    # THE EDITOR CLOSING, polled after the Save press so the verification's
    # fresh navigation does not race LinkedIn's own save request -- navigating
    # away mid-request can abort it. A measurement, never a gate: the
    # verification reads the STORED value on a new render whatever this says.
    if (
        editor_save_gate is not None
        and editor_save_gate.get("proceed")
        and clicks_made
    ):
        try:
            editor_close = await profile_editor.wait_for_editor_to_close(page)
        except Exception:  # noqa: BLE001 - a measurement, not a gate
            editor_close = {"closed": None, "polls": 0}

    # The label the control changed INTO. Read for a human, never branched on.
    # This settled the missing half of shape.SAVE_LABELS on 2026-08-30 -- it
    # reported "Unsave the job" on the operator's first save -- and it is kept
    # because the NEXT rename lands the same way: the anchored reader goes to
    # count 0 and says nothing, and this says what the page drew. Note it is no
    # longer the ONLY route to that label: server._read_save_control_state
    # reports it off any posting already open, for no write, which is how the
    # row was corroborated three times before being written. SAVE FAMILY ONLY
    # -- an unfollow's row is
    # expected to LEAVE the page, so there is no control left to read back and
    # sweeping for one would report whichever neighbouring row redrew first.
    became: Optional[str] = None
    if spec.target_kind == "job_id":
        try:
            became = await dom.read_any_save_control_label(page)
        except Exception:  # noqa: BLE001 - a measurement, not a gate
            became = None

    verified_state = UNKNOWN
    verified_why = ""
    try:
        verified_state, verified_why, state_landed = await _verify_after(
            navigator,
            page,
            spec,
            grant,
            observation,
            prior_value=prior_value,
            opened=opened_gate,
            # HIS WORDS WERE IN THE BOX by a fill, or already, by the draft rule.
            typed=fills_made > 0 or drafts_used > 0,
            badge_before=badge_before,
            # WHAT THE PAGE DREW JUST BEFORE THE 'Not interested' PRESS, and
            # whether that press was ever let through (lane net7,
            # FEED-CURATION-RECEIPT-NEEDS-A-CHANGE): a hidden reading must be a
            # change this press made.
            curation_before=(
                curation_gate.get("observed")
                if spec.action in _HIDE_ACTIONS and curation_gate is not None
                else None
            ),
            curation_attempted=(
                spec.action in _HIDE_ACTIONS
                and curation_gate is not None
                and curation_gate.get("proceed") is True
            ),
            # WHAT THE HIDE LEFT JUST BEFORE THE UNDO PRESS, and whether that
            # press was ever let through (lane deletes33's Round T).
            undo_before=(undo_gate or {}).get("observed"),
            undo_attempted=undo_gate is not None and undo_gate.get("proceed") is True,
            witness=switch_fresh,
            first_contact_after=first_contact_after,
            # WHETHER SEND WAS EVER LET THROUGH (the call of 2026-09-28 19:48):
            # a Send the last-moment check never passed was never pressed,
            # and nothing can have left. A Send it passed was pressed, or its
            # press raised -- either may have landed, and keeps "unknown".
            send_attempted=send_gate is not None and send_gate.get("proceed") is True,
            # WHETHER A CONVERSATION MENU'S ITEM WAS EVER LET THROUGH (lane
            # build-msg2): an item its gate refused was never pressed.
            menu_item_attempted=menu_gate is not None and menu_gate.get("proceed") is True,
            # WHAT THE PAGE DREW JUST BEFORE THE SAVE PRESS, and whether that
            # press was ever let through (lane msg7, SAVE-RECEIPT-NEEDS-A-CHANGE):
            # a saved reading must be a change this press made.
            save_before=(
                curation_gate.get("observed")
                if spec.action in _ITEM_SAVE_ACTIONS and curation_gate is not None
                else None
            ),
            save_attempted=(
                spec.action in _ITEM_SAVE_ACTIONS
                and curation_gate is not None
                and curation_gate.get("proceed") is True
            ),
        )
    except Exception as exc:  # noqa: BLE001 - the click already happened
        # WHERE TO GO AND LOOK, when the verification read itself failed.
        # This is the sentence a human follows after an irreversible act, so
        # it must name the surface that carries the answer -- it said SAVED
        # for an apply until 2026-08-31, sending him to a tab that cannot
        # settle it, and it said SAVED for seven more actions until
        # 2026-09-02, by falling out of the same else.
        #
        # ``state_landed`` IS NOW EMPTY HERE, AND THAT IS THE CORRECTION
        # RATHER THAN A LOSS. This block runs when the verification read
        # RAISED, which means it landed NOWHERE -- so the url this field held
        # was a page the verification never reached, printed under the key
        # ``verification.read_from``, whose entire job is saying where the
        # answer was read from. A url in that field is a claim that a read
        # happened there. Empty says no read happened, which is the fact.
        #
        # The place a HUMAN goes is a different question and is answered
        # separately, by ``_where_to_look``, in words rather than in an
        # address -- three of the eleven have no address this server may
        # print at all.
        state_landed = ""
        where = _where_to_look(spec.action)
        verified_why = (
            f"the verification read itself failed ({type(exc).__name__}; its "
            "message is not repeated -- a failed read can render the address "
            "or the selector it was reading), so this says nothing about "
            "whether the click landed, "
            "and nothing was read anywhere -- this is not a reading that came "
            "back empty. "
            + (
                f"Open {where} and look."
                if where
                else (
                    "AND THIS SERVER CANNOT TELL YOU WHERE TO LOOK: no "
                    f"surface is recorded for {spec.action!r}. That is a gap "
                    "in this package, not a statement that no surface exists."
                )
            )
        )

    # WHERE HIS WORDS ARE NOW, read in place as the verdict is written (the
    # call of 2026-09-28 19:48): whether the one composer holds exactly them.
    # A Message from a profile only; a measurement, never a gate.
    words_left_in_the_box: Optional[bool] = None
    if spec.action in OPEN_THEN_TYPE_ACTIONS:
        words_left_in_the_box = await named_profile.words_in_the_box(
            page, _text_component_of(spec, grant.target)
        )
    elif spec.action in REPLY_ACTIONS:
        # A REPLY's box, after the verdict's FRESH LOAD: whether LinkedIn
        # kept his words (2026-09-28 21:08).
        words_left_in_the_box = await threads.words_in_the_box(
            page, _text_component_of(spec, grant.target)
        )

    # THE LABELS THE RE-READ CONTROL WEARS, taken AFTER ``_verify_after`` has
    # already returned rather than by a navigation of this function's own.
    # Its react branch RE-NAVIGATES to the item permalink and reads a fresh
    # render; by the time it is back -- whichever way it came back -- the
    # page is already sitting on that render, so this reads the current DOM
    # for free rather than paying for a second load. Gated on the action and
    # wrapped in the SAME except-Exception -> None shape ``became`` uses
    # above: this is a MEASUREMENT, not a gate, so a failed read here must
    # never reach ``verified_state`` or anything decided from it -- and
    # nothing below this point reads the variable to decide anything.
    #
    # SAFE TO SURFACE: dom.read_reaction_surface shapes every label through
    # shape.census_shape before it leaves that module, which is the same
    # guard that keeps a member's name out of this block on the day LinkedIn
    # writes one into the neighbouring "Hide post by <name>" control.
    newly_observed_reaction_labels: Optional[list[str]] = None
    if spec.action in ("react_to_item", "withdraw_reaction"):
        try:
            reaction_reading = await dom.read_reaction_surface(page)
            newly_observed_reaction_labels = reaction_reading.get("labels")
        except Exception:  # noqa: BLE001 - a measurement, not a gate
            newly_observed_reaction_labels = None

    # WHAT THE PRESS LEFT ON THE PAGE, for the one RECEIPT-ONLY write (lane
    # build-jobs2, J 163, J-163-RECEIPT-ONLY-WRITE: "proven by that press").
    # Its outcome is declared unverifiable, so ``_verify_after`` read nothing
    # and the page is still the render the press left; this reads it in
    # place -- counts and booleans only -- for the receipt. A MEASUREMENT,
    # NEVER A GATE: nothing below reads it to decide anything, and a failed
    # read is ``None``.
    feedback_after_press: Optional[dict[str, Any]] = None
    if spec.action == "send_recommendations_feedback":
        try:
            feedback_after_press = job_feedback.after_press(
                await job_feedback.read_block(page)
            )
        except Exception:  # noqa: BLE001 - a measurement, not a gate
            feedback_after_press = None

    # THREE OUTCOMES, DECIDED BY THE VERIFICATION AND NOT BY THE CLICK.
    #
    # An earlier draft of this branched on ``click_error`` as well, and both of
    # its last two arms returned UNKNOWN -- a distinction that read as
    # meaningful and computed nothing. Worse than redundant: it implied the
    # click's own success was evidence, and it is not. A click that raised on
    # the way out may still have dispatched, and a click that returned cleanly
    # may still have changed nothing. The saved list is the witness; the click
    # is the thing being witnessed. ``click_error`` is REPORTED, in the
    # ``clicked`` block, where a reader can weigh it -- it just does not get a
    # vote here.
    # THE EXPECTED-AFTER AND THE UNCHANGED STATE, both of which a multi-state
    # action carries on the GRANT rather than on the spec. ``spec.to_state``
    # and ``spec.from_state`` are ``None`` for one, so this branch used to
    # compare every outcome against ``None``: a change that landed perfectly
    # reported ``performed: "unknown"``, which is the worst answer available
    # here -- the operator is told to go and look at something that worked.
    #
    # ``anchor`` is the CANONICAL destination for a multi-state action, not
    # the caller's spelling of it: ``anchor_label_for`` matched what was asked
    # for against the closed set of states this server has seen rendered and
    # returned that. So this compares two strings LinkedIn produced rather
    # than one of LinkedIn's and one of a caller's.
    expected_after = spec.to_state or anchor
    unchanged_state = spec.not_performed_state or spec.from_state or live_state
    verified = bool(expected_after) and verified_state == expected_after
    if verified:
        performed: Any = True
    elif verified_state == unchanged_state:
        performed = False
    else:
        performed = UNKNOWN

    # THE RESTORE RECORD, WRITTEN OR SPENT, AFTER THE VERDICT AND NEVER BEFORE
    # IT (2026-10-10, census row P A8). ``field_restore``'s two mutations, and
    # this is the one place in the package that makes either -- a test walks
    # every module for a second caller.
    #
    # WRITTEN only on the FILL path, only for a write VERIFIED stored, and only
    # when the value it overwrote was read as EXACTLY the empty string: a
    # string, never None -- an unread prior admits nothing. What it records is
    # the field and what the fill typed, the slice of the grant's own target.
    #
    # SPENT only by a clear that was VERIFIED: its fresh render read the field
    # empty. A clear that did not land leaves its record live, and the
    # click-time check still holds any retry to the field holding exactly what
    # this server typed.
    restore_record: Optional[field_restore.RestoreRecord] = None
    clear_spent: Optional[bool] = None
    if spec.action == "update_profile_field" and control_kind == "fill":
        written_field = grant.target.partition(TARGET_JOIN)[0].strip()
        if _is_clear_target(spec, grant.target):
            clear_spent = performed is True and field_restore.spend(written_field)
        elif (
            performed is True
            and fills_made > 0
            and isinstance(prior_value, str)
            and prior_value == ""
        ):
            restore_record = field_restore.record_empty_prior(
                written_field, _text_component_of(spec, grant.target)
            )

    # WHAT THIS WRITE ACTED ON, KEYED BY ITS OWN TARGET KIND.
    #
    # THIS WAS ``job_id`` OR ELSE ``company_id`` UNTIL 2026-09-02, and the
    # else was not a default -- it was ``unfollow_company``'s branch with no
    # name on it. Six actions whose target is neither fell into it, so the
    # receipt reported a company id for something that is not a company. Live
    # on a ``publish_post`` receipt the same day:
    #
    #     "target": {"company_id": "Shipping a small thing today.", ...}
    #
    # HIS POST, UNDER THE KEY ``company_id``. Not a cosmetic mislabel: the
    # receipt is what he reads to find out what this server just did, and this
    # field is the part that says to WHAT.
    #
    # THE KIND IS NAMED WHATEVER HAPPENS, so an unmapped target kind produces
    # a field that says which kind it was rather than borrowing a key from a
    # kind it is not. Absent is not zero, applied to the receipt.
    target_block: dict[str, Any] = {"url": url, "kind": spec.target_kind}
    if spec.target_kind == "job_id":
        target_block["job_id"] = grant.target
        target_block["title"] = observation.facts.get("title")
        target_block["company"] = observation.facts.get("company")
    elif spec.target_kind == "company_id":
        target_block["company_id"] = grant.target
        target_block["company"] = observation.facts.get("company")
    elif spec.target_kind == "group_id":
        # THE ID ALONE. The group's name is never read, so there is none to
        # print -- and a one-part target is not the composite split below.
        target_block["group_id"] = grant.target
    else:
        # THE SUBJECT AND THE VALUE, SPLIT, for every composite kind -- and
        # ``subject`` is EMPTY for a one-component target rather than being
        # filled with the content a second time. ``destination_of`` already
        # owns the split; a second spelling of it here would be a second way
        # to disagree with the separator that binds a token to what the
        # preview showed.
        #
        # TWO-PART IS ASKED OF THE KIND AND THE SEPARATOR, NOT OF THE VALUE
        # (2026-10-10, census row P A8). This read ``if value else ""`` and
        # ``value or grant.target``, which took an EMPTY value for a one-part
        # target: a clear's receipt printed subject "" and value
        # "<field> :: ". ``destination_of`` still owns the value; whether
        # there is a subject is a property of the kind.
        value = destination_of(spec, grant.target)
        two_part = bool(_COMPOSITE_TARGET_KINDS.get(spec.target_kind, ("", ""))[1]) and (
            grant.target.count(TARGET_JOIN) == 1
        )
        target_block["subject"] = (
            grant.target[: -(len(value) + len(TARGET_JOIN))] if two_part else ""
        )
        target_block["value"] = value if two_part else grant.target
        target_block["what_these_are"] = (
            "the two halves of this action's canonical target, split on the "
            "separator the confirm token was bound across. For a one-part "
            "target 'subject' is empty and 'value' is the whole of it. "
            "Neither is a job id or a company id, and this block no longer "
            "calls them one."
        )

    # THE RESTORE PATH, AND IT IS NOT AN UNDO BUTTON. Ruling, 2026-09-02.
    #
    # THIS SERVER RESTORES NOTHING ON ITS OWN. What it owes him is the exact
    # string it overwrote and the exact call that puts it back -- both here,
    # both copy-pasteable, so the act of restoring is HIS and goes through the
    # same two-call gate as any other write.
    #
    # WHY NOT AN UNDO. An undo that this server could fire would be a second
    # write authorised by the first, and there is no such permission. It would
    # also be wrong the moment LinkedIn normalises what it stored -- the value
    # to put back is the one that was READ, and he is the one who can see
    # whether that is still the right answer.
    #
    # `previous_value` IS VERBATIM AND MAY BE None. None means it could not be
    # read, never that it was empty; the two are not collapsed, because on a
    # restore that difference is the whole message.
    #
    # AN EMPTY ORIGINAL IS PUT BACK BY A CLEAR (2026-10-10, census row P A8).
    # This printed ``value=''`` for one until then: a call ``_target_for``
    # refused, offered as the way back. Now the call is offered only when a
    # clear was RECORDED above, it says it is a CLEAR and on what terms, and
    # where none was recorded the field is None and ``clear`` says why.
    restore_block: Optional[dict[str, Any]] = None
    if spec.action == "update_profile_field":
        restore_field, _, _ = grant.target.partition(TARGET_JOIN)
        restore_field = restore_field.strip()
        if prior_value is None:
            put_back: Optional[str] = None
        elif prior_value == "":
            put_back = (
                None if restore_record is None else field_restore.clear_call(restore_field)
            )
        else:
            put_back = (
                "linkedin_update_profile_field(field="
                + repr(restore_field)
                + ", value="
                + repr(prior_value)
                + ")  # then confirm the token it returns"
            )
        restore_block = {
            "previous_value": prior_value,
            "how_it_was_read": prior_why,
            "to_put_it_back": put_back,
            "this_server_will_not_do_it_for_you": (
                "Restoring is a WRITE and gets its own preview, its own token "
                "and its own confirmation. Nothing here is queued or "
                "scheduled; the one thing held, when the previous value was "
                "empty, is the admission of ONE clear -- see 'clear' -- and it "
                "acts only through that same preview, token and confirmation. "
                "If the previous value reads as null it could not be read "
                "before the change -- which is not the same as it having been "
                "empty, and on a restore that difference is the message."
            ),
        }
        if clear_spent is not None:
            restore_block["clear"] = field_restore.spent_note(clear_spent, performed)
        elif prior_value == "":
            restore_block["clear"] = field_restore.recorded_note(
                restore_record, performed, control_kind
            )
    if spec.action == "set_admitted_setting" and settings_target is not None:
        # THE SETTING'S RESTORE PATH (lane S, 2026-10-10): the value the
        # click-time read found, verbatim, and the exact call that puts it
        # back -- his to run, through its own preview and token. The live
        # proof's restore step is that call.
        restore_admitted, restore_control, _restore_dest = settings_target
        restore_block = {
            "previous_value": prior_value,
            "how_it_was_read": prior_why,
            "to_put_it_back": settings_writer.restore_call(
                restore_admitted, restore_control, prior_value
            ),
            "this_server_will_not_do_it_for_you": (
                "Restoring is a WRITE and gets its own preview, its own token "
                "and its own confirmation. Nothing here is queued, scheduled "
                "or held."
            ),
        }

    return {
        "action": spec.action,
        "what": spec.summary,
        "target": target_block,
        "performed": performed,
        **({"restore": restore_block} if restore_block is not None else {}),
        # THE RECEIPT-ONLY RECORD (lane build-jobs2, J 163): what the page drew
        # right after the press, the record the ruling calls the row's proof.
        **(
            {"after_press": feedback_after_press}
            if spec.action == "send_recommendations_feedback"
            else {}
        ),
        # THE SETTINGS WRITER'S PRESS, read around it (lane S, 2026-10-10):
        # the wait, whether only that control moved, the Save gate, and STOP
        # on any press a page that stores on the press did not pass.
        **(
            {
                "setting_press": _settings_press_block(
                    settings_target, settings_before, settings_wait,
                    settings_check, settings_save,
                    # A PRESS WAS ATTEMPTED if one was made, or if the press
                    # itself raised -- it may have dispatched. Not if this
                    # function refused before it.
                    attempted=(clicks_made + selects_made) > 0
                    or (click_error is not None and not settings_refused_before_press),
                )
            }
            if spec.action == "set_admitted_setting"
            else {}
        ),
        # WHAT IS LEFT IN HIS COMPOSER. Beside "clicked" rather than inside
        # it, because it is a fact about HIS SCREEN rather than about this
        # server's click, and a reader looking for consequences should not
        # have to find it under a diagnostic.
        "typed_text": _typed_text_with_the_box(typed_text_residue(
            spec,
            fills_made=fills_made,
            # THE SUBMITS, NOT THE CLICKS. A named-person Message press only
            # OPENS a composer and dispatches nothing, so counting it here
            # would tell him his words had gone out when what happened was a
            # composer opening (2026-09-27). A typeahead suggestion was
            # subtracted for the same reason until ``send_message`` retired.
            submit_clicks=clicks_made - opener_clicks - closer_clicks,
            click_error=click_error,
            words_already_in_place=drafts_used > 0,
        ), spec, words_left_in_the_box),
        # WHAT WAS PUT INTO THE COMPOSER FROM THIS MACHINE, and it sits beside
        # "clicked" rather than inside it for the same reason "typed_text"
        # does: it is a fact about WHAT LEFT THIS MACHINE, not a diagnostic
        # about a click. ``None`` means no file was handed over -- which is
        # every action that ships today, and it says so rather than being
        # absent, because a missing key and "nothing was uploaded" are the
        # same reading to anybody scanning the payload.
        "uploaded": (
            None
            if uploaded is None
            else {**uploaded, "files_handed_to_the_browser": uploads_made}
        ),
        "clicked": {
            "selector": selector,
            "on": _publishable_landing(spec, url, landed),
            "state_before": live_state,
            "read_from": "the control itself, immediately before the click",
            "error": click_error,
            # HOW MANY CLICKS ACTUALLY HAPPENED, which for a two-click action
            # is the difference between "the flow opened" and "it submitted".
            "clicks_made": clicks_made,
            # AND HOW MANY OF THEM SUBMITTED NOTHING. Reported rather than
            # left to be inferred from the action name, because the whole
            # defect this field exists to close was a reader -- this
            # server's own -- inferring "a click happened" meant "it was
            # sent". THE PRESSES THAT ONLY OPENED A COMPOSER (2026-09-27): a
            # named-person Message press. For that action a lone click is
            # the Message control, and nothing has been dispatched. (A
            # ``typeahead_clicks`` field sat beside it until ``send_message``,
            # the one action that could fill it, was retired the same day.)
            "opener_clicks": opener_clicks,
            # AND THE PRESS THAT ONLY CLOSED A FIRST CONTACT'S BUBBLE after
            # its message was read sent (2026-09-28). It dispatched nothing.
            "closer_clicks": closer_clicks,
        },
        # WHAT THE COMPOSER A NAMED-PERSON MESSAGE PRESS OPENED LOOKED LIKE,
        # BEFORE A WORD WAS TYPED (2026-09-27). Null for every other action.
        # On its first supervised use this block IS the capture of what a
        # profile's Message press opens (NEEDS-CAPTURE C-P4) -- and, for a
        # person who is not a first-degree connection, of the composer that
        # opens for them (C-P5), where the act stops having typed nothing.
        "opened_conversation_gate": (
            None
            if opened_gate is None
            else {
                "proceeded": bool(opened_gate.get("proceed")),
                "refused_condition": opened_gate.get("refused_condition"),
                "why": opened_gate.get("why"),
                "observed": opened_gate.get("observed"),
            }
        ),
        # WHAT THE DELTA GATE SAW, and this block is the POINT of the action
        # rather than a diagnostic. comment_on_item is expected to refuse on
        # its first use -- the submit's accessible name has never been
        # observed and observing it requires the fill -- so `arrived` and
        # `grew` ARE the measurement that first run exists to produce.
        "delta_gate": (
            None
            if comment_gate is None
            else {
                "proceeded": bool(comment_gate.get("proceed")),
                "refused_condition": comment_gate.get("refused_condition"),
                "why": comment_gate.get("why"),
                "arrived": comment_gate.get("arrived"),
                "grew": comment_gate.get("grew"),
                "observed": comment_gate.get("observed"),
            }
        ),
        # ``typeahead_gate`` AND ``recipient_gate`` STOOD HERE until 2026-09-27:
        # what ``send_message``'s two name-aimed gates saw. They left with that
        # action (lane L5, the orchestrator's order of 23:36).
        # WHAT THE SEND GATE SAW, for an action that types into a
        # conversation -- a reply's, or a named-person message's -- after its
        # words landed. Null for every other action, and null on one of those
        # that stopped before its words were typed.
        "send_gate": (
            None
            if send_gate is None
            else {
                "proceeded": bool(send_gate.get("proceed")),
                "refused_condition": send_gate.get("refused_condition"),
                "why": send_gate.get("why"),
                "observed": send_gate.get("observed"),
            }
        ),
        # WHAT THE CLOSE STEP SAW, for a first contact whose message read
        # sent in place (2026-09-28). Null for every other action and path.
        "close_gate": (
            None
            if close_gate is None
            else {
                "proceeded": bool(close_gate.get("proceed")),
                "refused_condition": close_gate.get("refused_condition"),
                "why": close_gate.get("why"),
                "observed": close_gate.get("observed"),
            }
        ),
        # WHICH COMPOSER THE MESSAGE PRESS OPENED, for message_from_profile:
        # "conversation" or "first_contact" (2026-09-28). Null otherwise.
        "message_path": None if opened_gate is None else opened_gate.get("path"),
        # HOW LONG A FIRST CONTACT'S SEND TOOK TO BE DRAWN as a message in its
        # bubble, read before the verdict (2026-09-28): whether it appeared
        # inside the bound, and the milliseconds waited. Null for every other
        # action and path.
        # HOW LONG A FIRST CONTACT'S, OR A REPLY'S, SEND TOOK TO TURN ON after
        # his words were in the box (2026-09-28 17:37 and 21:08), or an
        # attachment's after its file was handed over: whether it did inside
        # the bound, read from the field THAT wait returns (SEND_WAIT_FIELD),
        # and the milliseconds waited. Null for every other action and path.
        "send_enabled_wait": (
            None
            if send_enabled_wait is None
            else {
                "enabled": send_enabled_wait.get(
                    SEND_WAIT_FIELD.get(spec.action, "enabled")
                ) is True,
                "waited_ms": coerce.as_count(send_enabled_wait.get("waited_ms")),
            }
        ),
        "sent_words_wait": (
            None
            if first_contact_after is None
            else {
                "appeared": first_contact_after["wait"].get("appeared") is True,
                "waited_ms": coerce.as_count(first_contact_after["wait"].get("waited_ms")),
            }
        ),
        # WHAT THE PUBLISH GATE SAW, for the composer.
        "publish_gate": (
            None
            if publish_gate is None
            else {
                "proceeded": bool(publish_gate.get("proceed")),
                "refused_condition": publish_gate.get("refused_condition"),
                "why": publish_gate.get("why"),
                "observed": publish_gate.get("observed"),
            }
        ),
        # WHAT THE EDITOR'S SAVE GATE SAW, for EDITOR_SAVE_ACTIONS. Null for
        # every other action, and null on an editor action that never reached
        # it (the change could not be entered). ``notify_network`` is the
        # reading condition 1 of SELF-PROFILE-EDITS-NOT-OUTWARD turns on,
        # ``condition_1`` names what ESTABLISHED it when the gate pressed, and
        # the sentence says the same in words. The gate refuses before the
        # press when neither route establishes it (see profile_editor).
        "editor_save_gate": (
            None
            if editor_save_gate is None
            else {
                "proceeded": bool(editor_save_gate.get("proceed")),
                "refused_condition": editor_save_gate.get("refused_condition"),
                "why": editor_save_gate.get("why"),
                "save_controls": editor_save_gate.get("save_controls"),
                "notify_network": editor_save_gate.get("notify_network"),
                "condition_1": editor_save_gate.get("condition_1"),
                "unnamed_switches": editor_save_gate.get("unnamed_switches"),
                # The capture-identified switches among them, by identity from
                # a closed tuple, and what code 6 counts: unnamed and not
                # recognised. See profile_editor.recognise_intro_editor_switches.
                "recognised_switches": editor_save_gate.get("recognised_switches"),
                "unresolved_switches": editor_save_gate.get("unresolved_switches"),
                "notify_network_means": profile_editor.notify_network_note(
                    editor_save_gate
                ),
                "editor_closed_after_save": (
                    None if editor_close is None else editor_close.get("closed")
                ),
            }
        ),
        # THE FIELD'S PRESS READINGS, for a field changed by choosing
        # (2026-09-28, the live lane's session 5) or by typing (the
        # orchestrator's follow-up of 21:57): whether the field read the
        # requested value inside the bound, and whether only it moved -- which
        # Save waited on. Null for the switch and every other action.
        "field_press": (
            None
            if field_check is None
            else {
                "waited_for_the_requested_state": field_wait,
                "only_the_field_moved": {
                    "proceed": bool(field_check.get("proceed")),
                    "code": field_check.get("code"),
                    "why": field_check.get("why"),
                },
            }
        ),
        # HOW LONG THE EDITOR'S DIALOG TOOK TO BE DRAWN, for EDITOR_SAVE_ACTIONS
        # (null otherwise): whether one dialog holding the one Save control was
        # drawn inside the bound, the polls taken, and the last count -- counts
        # only (2026-09-28, the live lane's session 4).
        "editor_dialog_wait": editor_dialog_wait,
        # HIS ACCOUNT-LEVEL "SHARING PROFILE EDITS" SETTING, as read BEFORE the
        # change was entered, for EDITOR_SAVE_ACTIONS only (null otherwise):
        # the amended condition 1's input. 'off' | 'on' | 'unknown', or null
        # when no reading could be taken -- counts and constants, never page
        # text. See ``_read_account_share_updates``.
        "account_setting": account_setting,
        # THE SWITCH PRESS, for the Premium badge (P B9) and nothing else:
        # the two switches before, after the press, and on a fresh render --
        # booleans and one position, never page text -- with condition 1 as
        # read BEFORE the press and the in-dialog verdict Save waited on.
        "switch_press": (
            None
            if badge_before is None
            else {
                "field": profile_editor.PREMIUM_BADGE_TITLE,
                "aimed_by": (
                    "the block's title, compared in the page; the other switch "
                    "in the row -- Open Profile, by the capture -- is read by "
                    "structure to prove it did not move"
                ),
                "before": {
                    "badge_on": badge_before.get("badge_checked"),
                    "other_on": badge_before.get("other_checked"),
                    "badge_position": badge_before.get("badge_position"),
                },
                "condition_1_before_the_press": (
                    None
                    if switch_gate is None
                    else {
                        "proceeded": bool(switch_gate.get("proceed")),
                        "refused_condition": switch_gate.get("refused_condition"),
                        "condition_1": switch_gate.get("condition_1"),
                        "why": switch_gate.get("why"),
                    }
                ),
                "after_the_press": (
                    None
                    if switch_after_press is None
                    else {
                        "badge_on": switch_after_press.get("badge_checked"),
                        "other_on": switch_after_press.get("other_checked"),
                    }
                ),
                "only_the_badge_moved": switch_check,
                # HOW LONG THE SWITCH TOOK TO READ THE REQUESTED STATE after
                # the press, polled and bounded (2026-09-28): whether it did,
                # and the polls taken. Null if the switch was not pressed.
                "waited_for_the_requested_state": switch_wait,
                "after_a_fresh_render": (
                    None
                    if not switch_fresh
                    else {
                        "badge_on": switch_fresh.get("badge_checked"),
                        "other_on": switch_fresh.get("other_checked"),
                    }
                ),
            }
        ),
        # WHAT THE APPLY SUBMIT GATE SAW, for the one action that has one.
        #
        # THIS BLOCK IS THE FIX FOR A DEFECT MEASURED ON A LIVE APPLY. The
        # gate produced a specific sentence for whichever of its five
        # conditions refused, and ``perform`` assigned it to a local and NEVER
        # READ IT AGAIN -- so the caller got ``performed: "unknown"`` with no
        # way to learn why, on the single action where re-running to find out
        # is exactly what the docstring forbids.
        #
        # It reports the READING rather than a verdict about the posting: how
        # many buttons the modal drew, whether the advance scan finished,
        # which advance controls it found. An unfinished scan is why=UNKNOWN
        # and not why=none, and the field says which.
        "submit_gate": (
            None
            if apply_gate is None
            else {
                "proceeded": bool(apply_gate.get("proceed")),
                "refused_condition": apply_gate.get("refused_condition"),
                "why": apply_gate.get("why"),
                "observed": {
                    key: (apply_gate.get("modal") or {}).get(key)
                    for key in (
                        "modal_present",
                        "submit_present",
                        "submit_enabled",
                        "submit_name",
                        "advance_names",
                        "advance_scan_complete",
                        "buttons_total",
                    )
                },
                "scan_limit": dom.APPLY_ADVANCE_SCAN_LIMIT,
                "what_this_is_not": (
                    "a verdict about the posting. It says which condition "
                    "stopped this attempt and what was on the screen when it "
                    "did. One reading of a modal is not evidence that this "
                    "posting cannot be applied to -- establish which "
                    "condition failed before concluding anything about the "
                    "job."
                ),
            }
        ),
        # WHAT THE MENU GATE SAW, for MENU_ITEM_ACTIONS, and what the item
        # press left on the page. Null for every other action. COUNTS AND
        # SENTENCES BUILT FROM THEM: nothing here was read as text, and the
        # group's name is not in it. ``after_the_item_press`` is null when the
        # item was never pressed; when it was, it says in words whether a
        # further step opened -- which, if it did, was not taken.
        "menu_gate": (
            None
            if menu_gate is None
            else {
                "proceeded": bool(menu_gate.get("proceed")),
                "refused_condition": menu_gate.get("refused_condition"),
                "why": menu_gate.get("why"),
                "observed": menu_gate.get("observed"),
                "polls": menu_gate.get("polls"),
                "after_the_item_press": menu_after_press,
            }
        ),
        # WHAT AN INVITATION ANSWER'S ONE PRESS DREW (lane build-net2,
        # 2026-11-26), for ``invitation_acts.ACTIONS``; null for every other
        # action, and null when the press was never made. Counts, closed words
        # and one sentence -- no name. For the withdraw, its first supervised
        # use makes this block the capture of LinkedIn's confirmation.
        "invitation_after_press": invitation_after_press,
        # WHAT THE CURATION GATE SAW (lane build-net2, N 154), for
        # ``mark_not_interested``, ``save_post`` (lane msg7, M C36) and
        # ``unsave_post`` (lane deletes33's Round T, M C37) only: counts and
        # sentences, no author.
        "curation_gate": (
            None
            if curation_gate is None
            else {
                "proceeded": bool(curation_gate.get("proceed")),
                "refused_condition": curation_gate.get("refused_condition"),
                "why": curation_gate.get("why"),
                "observed": curation_gate.get("observed"),
                "polls": curation_gate.get("polls"),
                "after_the_item_press": curation_after_press,
            }
        ),
        # WHAT THE UNDO GATE SAW (lane deletes33's Round T), for
        # ``mark_not_interested_and_undo`` only, and null when the hide was
        # never pressed: counts and sentences, no author. ``residual`` names
        # the ACCEPTED residual whenever the hide may stand -- never success.
        "undo_gate": (
            None
            if undo_gate is None
            else {
                "proceeded": bool(undo_gate.get("proceed")),
                "refused_condition": undo_gate.get("refused_condition"),
                "why": undo_gate.get("why"),
                "observed": undo_gate.get("observed"),
                "polls": undo_gate.get("polls"),
                "after_the_undo_press": undo_after_press,
                "residual": feed_hide_undo.residual_for(
                    verified_state,
                    hide_pressed=curation_gate is not None
                    and curation_gate.get("proceed") is True,
                ),
            }
        ),
        # WHAT THE GROUP COMPOSER'S OPENED GATE SAW, and what Post left, for
        # GROUP_COMPOSER_ACTIONS only (lane build-msg2). COUNTS AND BOOLEANS;
        # his words are compared in the page and never come back. Null for
        # every other action. The Post gate is ``publish_gate`` above.
        "group_composer_gate": (
            None
            if group_opened is None
            else {
                "proceeded": bool(group_opened.get("proceed")),
                "refused_condition": group_opened.get("refused_condition"),
                "why": group_opened.get("why"),
                "observed": group_opened.get("observed"),
                "after_post": group_after_post,
            }
        ),
        # WHAT THE UNFOLLOW'S PRESS DREW (2026-10-10), for that action only:
        # counts, closed words and shaped names, never a Page's name. Null for
        # every other action.
        "unfollow_confirm_gate": (
            None
            if unfollow_confirm_gate is None
            else {
                k: unfollow_confirm_gate.get(k)
                for k in (
                    "proceed", "code", "why", "dialogs", "confirm_controls",
                    "other_buttons", "other_button_names", "row_control",
                    "polls", "error",
                )
            }
        ),
        "verified": verified,
        # ONE ``verification`` KEY. THERE WERE TWO UNTIL 2026-09-02, IN THIS
        # DICT LITERAL, AND THE LATER ONE SILENTLY WON.
        #
        # The first was built from ``spec.unverifiable.as_block()`` with a
        # comment above it saying it was REPEATED ON PURPOSE, because he reads
        # the preview to decide and the result to find out what happened, and
        # the sentence he needs AFTER acting is the third one -- what to go
        # and look at. Python evaluates both keys and keeps the last, so that
        # block was constructed and discarded inside the expression that
        # returns it. Ruling 1 reached the preview and never reached the
        # result, for the whole of its life.
        #
        # AND WHAT THE SURVIVOR PRINTED IN ITS PLACE WAS WORSE THAN THE GAP.
        # Its ``surface`` fell out of an if/elif chain with no arm for
        # ``publish_post``, so the one action whose spec DECLARES that nothing
        # can confirm it told him: "the confirmation comes from LinkedIn's own
        # saved list with its own per-tab count." Nothing read that list. It
        # is a jobs tab. That is ``apply_job``'s defect one layer further out
        # -- not in the check, in the block that reports it -- which is the
        # exact thing ``Unverifiable``'s docstring forbids: A CHECK THAT
        # CANNOT PASS MAY NEVER SHIP AS THOUGH IT MIGHT.
        #
        # NOTHING CAUGHT IT BECAUSE NOTHING RAN IT.
        # ``tests/test_unverifiable_outcomes.py`` asserts the pairing between
        # the spec and ``_verify_after``, which is a statement about those two
        # and says nothing about what ``perform`` hands back; and the only
        # end-to-end ``perform`` test in the suite drove ``update_setting``,
        # which is verifiable and therefore took the surviving branch. There
        # had never been an end-to-end run of either action carrying an
        # ``Unverifiable``. See ``tests/test_result_verification_block.py``,
        # which is that run.
        #
        # THE BRANCH IS EXCLUSIVE BY THE SAME RULE THE PAIRING TEST ENFORCES:
        # an action has EXACTLY ONE of {a branch in ``_verify_after``, an
        # ``Unverifiable`` on its spec}. So a declaration and a comparison can
        # never both be true of one action, and one key can carry either.
        "verification": (
            spec.unverifiable.as_block()
            if spec.unverifiable is not None
            else {
                # THE DESTINATION AS IT WAS COMPARED, which for a multi-state
                # action is on the grant and not on the spec. Printing
                # ``spec.to_state`` here would print ``None`` beside a verdict
                # that was reached against a real string.
                "expected_state": expected_after,
                "observed_state": verified_state,
                "read_from": state_landed,
                "why": verified_why,
                # WHAT THE EVIDENCE ACTUALLY IS, read out of a table keyed by
                # this action rather than fallen out of an else written for
                # the save pair. Six of the eleven inherited that else until
                # 2026-09-02 and named evidence that does not exist for them.
                #
                # A MISSING ROW SAYS SO. It does not borrow the nearest
                # sentence, because a receipt that describes another action's
                # evidence is worse than one that admits it has none: the
                # first is read and believed.
                "surface": _VERIFIED_FROM.get(
                    spec.action,
                    "NOT RECORDED for this action. That is a gap in this "
                    "package rather than a statement about the evidence -- "
                    "the verification above ran and its reading is reported; "
                    "what is missing is the sentence saying how strong it is. "
                    "Do not read this as 'a different surface': six actions "
                    "printed that sentence by inheritance until 2026-09-02 "
                    "and for all six it was false.",
                ),
            }
        ),
        "preview_age_seconds": round(observation.age(), 3),
        "to_undo": spec.reversible_by,
        "newly_observed_save_label": became,
        "what_that_label_is_for": (
            (
                "the accessible name the save control wears NOW. It is "
                "recorded for a human and nothing branches on it. Both states "
                "are in shape.SAVE_LABELS since 2026-08-30, so the expected "
                "reading is the OTHER one from " + repr(anchor) + " -- this "
                "field said 'write it into shape.SAVE_LABELS and unsave_job "
                "acquires its anchor' while that row was missing, and this is "
                "the field that produced it. A name in NEITHER state is now a "
                "rename on LinkedIn's side and wants the selector re-measured, "
                "not the table widened to whatever turned up here."
            )
            if spec.target_kind == "job_id"
            else (
                "not applicable to this action: an unfollow removes its own "
                "row, so there is no control left to read back and sweeping "
                "for one would report a neighbouring row's."
            )
            if spec.action == "unfollow_company"
            # AND THE SIX THAT ARE NEITHER, which read the unfollow's sentence
            # until 2026-09-02 and were told an unfollow had removed its own
            # row. ``became`` is a SAVE-FAMILY sweep -- ``perform`` only takes
            # it when ``target_kind`` is ``job_id`` -- so for these it is
            # ``None``, and the field beside a null has to explain the null
            # rather than describe somebody else's action.
            else (
                "not applicable to this action: the label above it is a sweep "
                "for a SAVE control, taken only on a job posting, so it is "
                "null here and means 'not looked for' rather than 'not "
                "found'. Nothing on this action's surface is read back this "
                "way."
            )
        ),
        "newly_observed_reaction_labels": newly_observed_reaction_labels,
        "what_those_labels_are_for": (
            (
                "the distinct accessible names the reaction controls on this "
                "re-read wear, taken from the same fresh render the "
                "verification above already read. It is recorded for a human "
                "and nothing branches on it. The ON label was measured "
                "2026-09-04 as 'Reaction button state: Like', which is the "
                "anchor reversible_by calls missing on this action's spec. A "
                "name in NEITHER that label nor " + repr(dom.REACTION_OFF_LABEL)
                + " means LinkedIn renamed something and wants the selector "
                "RE-MEASURED, not this table widened to whatever turned up "
                "here."
            )
            if spec.action in ("react_to_item", "withdraw_reaction")
            else (
                "not applicable to this action: the list above it is a sweep "
                "for REACTION controls, taken only on the item permalink "
                "react_to_item's own verification re-reads, so it is null "
                "here and means 'not looked for' rather than 'not found'. "
                "Nothing on this action's surface is read back this way."
            )
        ),
        # THE SURFACE IS NAMED PER ACTION, and it was not until a test caught
        # it: an unfollow whose outcome was unknown told him to go and look at
        # his SAVED JOBS. Sending him to the wrong page to check is how a
        # correct instruction becomes useless.
        #
        # TEN OF THE ELEVEN WERE STILL DOING IT ON 2026-09-02, because the fix
        # that caught the unfollow added ONE arm and left the else. Every
        # other action -- an apply, a post, a comment, an invitation, a
        # profile edit, a dark-mode change -- was sent to his saved jobs.
        #
        # AND THE TOGGLE SENTENCE WAS PRINTED ON ALL ELEVEN, which is true of
        # five. On ``apply_job`` it is not merely inapplicable, it
        # MISDESCRIBES THE DANGER IN THE SAFER DIRECTION: a retry there does
        # not perform the opposite action, it may file a second application to
        # the same employer. A generic warning that gets the danger wrong is
        # the same species of confident string as an unmeasured reversibility
        # claim, and ``WriteSpec.wrong_state_note`` exists one layer up for
        # exactly this reason.
        "read_this_if_unsure": (
            "performed is 'unknown' when the click may or may not have "
            "dispatched. Do NOT retry on 'unknown': "
            + (
                "a retry on a toggle that did land performs the opposite "
                "action."
                if spec.action in _TOGGLE_ACTIONS
                # A SETTING IS AIMED AT A VALUE (lane S, 2026-10-10, a cold
                # review's finding: it was told it might act twice "to the
                # same person or the same employer").
                else "this action names the VALUE it sets, so a retry reads the "
                "control first and refuses if it already reads that value -- "
                "but on a page that stores on the press, read the page before "
                "any retry."
                if spec.action == "set_admitted_setting"
                # A CONVERSATION'S MENU ACT (lane build-msg2): a retry opens the
                # menu and re-reads the word first, refusing on the inverse --
                # but a delete has no inverse, and a second one is never safe.
                else "a retry opens the conversation's menu and re-reads its word "
                "first, refusing if it already reads the other way -- except a "
                "delete, which has no inverse: look before any retry of it."
                if spec.action in CONVERSATION_MENU_ACTIONS
                else "this action is NOT a toggle, so a retry does not undo a "
                "first attempt that landed -- it may do the same thing twice, "
                "to the same person or the same employer."
            )
            + (
                " Open " + str(_where_to_look(spec.action)) + " and look first."
                if _where_to_look(spec.action)
                else " AND THIS SERVER CANNOT TELL YOU WHERE TO LOOK: no "
                f"surface is recorded for {spec.action!r}, which is a gap in "
                "this package rather than a claim that none exists. Do not "
                "retry to find out."
            )
        ),
    }


# ---------------------------------------------------------------------------
# 7b. The history of this seam, kept because the reasoning is the deliverable
# ---------------------------------------------------------------------------


TOGGLE_MEASUREMENT_RECORD = """The toggle problem IS SOLVED, and it was solved by reading.

WHAT THIS RECORD REPLACED. Until 2026-08-23 :func:`perform` was a ``raise`` and
this text was its docstring, explaining why the refusal was the deliverable: the
operator's permission classifier refused LinkedIn writes, so a click authored
then could not have been exercised even once -- against the least
automation-tolerant platform in the family, on his only account. The classifier
now permits it. The click exists. This is kept as a module constant rather than
deleted because the REASONING is the deliverable and a docstring on a function
that no longer refuses would read as a description of what it does.

THE ANCHORS, frozen at BOTH hydration states in ``tests/fixtures/job_detail*.html``:

    button[aria-label="Save the job"]   -- present pre- and post-hydration
    button[aria-label="Follow"]         -- present pre- and post-hydration

Anchored on the accessible name, never on ``data-view-name`` (absent before
hydration, and GONE ENTIRELY from a posting captured one day later) and never on
a class (a build hash, byte-identical between the two follow states).

THE TOGGLE PROBLEM, WHICH WAS THE STATED BLOCKER. Both anchors are TOGGLES and
every capture frozen before 2026-08-23 showed only their OFF state, so nothing
could tell Save from Unsave or Follow from Unfollow. That was recorded as
something a write would have to establish. It was not: it was a READ nobody had
performed.

    follow, MEASURED 2026-08-23 by loading a posting from a company he
    already follows:
        not following -> button[aria-label="Follow"]
        following     -> button[aria-label="Following"]
    The two carry BYTE-IDENTICAL class attributes and the page has no
    aria-pressed anywhere, so the accessible name is the entire signal.
    Frozen at both renders in ``job_detail_following*.html``.

    save, MEASURED 2026-08-30 and the last of the four to fall:
        not saved -> button[aria-label="Save the job"]
        saved     -> button[aria-label="Unsave the job"]
    The ON label could NOT be reached by reading, and that is the one place
    this record's own thesis did not hold: there was no saved posting on the
    account to read it off, so no read anybody had failed to perform would
    have produced it. It took the write. The operator authorised a save on
    2026-08-30 and :func:`perform`'s post-click sweep reported the new name.
    NO FIXTURE CARRIES IT -- every capture predates the save -- so offline
    tests DERIVE a saved posting by relabelling the control.

    Direction for save still comes from ``linkedin_saved_jobs``, the list
    read, corroborated by LinkedIn's own per-tab count. That is a different
    source, not a weaker one, and it is named in the spec.

THE ROUND TRIP IS CLOSED, AND THE LESSON REVERSED ITSELF ONCE MORE ON THE WAY.
This section used to end: "unsave_job is built on the same path and refuses at
one named point -- anchor_label_for returns None ... 'Saved' and 'Unsave the
job' are both plausible and this server has seen neither." Every clause was
true. The measurement arrived by write, as predicted, and read "Unsave the
job".

But ONE READING FROM THE WRITE PATH WAS NOT ENOUGH TO WRITE IT DOWN, and that
is the part worth carrying. A label reached by performing its own inverse can
only be re-measured by performing it again, which is a measurement nobody can
afford to repeat and therefore one nobody can check. So the row waited for a
READ-ONLY route -- ``server._read_save_control_state``, reporting the control
off a posting already open -- and was written only after three further
observations through it agreed. Four readings, two independent routes, zero
extra writes. THE GENERAL FORM: when a measurement can only be bought with an
irreversible act, the next thing to build is not the row, it is the cheap way
to take that measurement again.
"""
