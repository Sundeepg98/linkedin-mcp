"""The receipt of a delete, read by DIFFERENTIAL: present before, absent after, on a fresh re-read.

Lane deletes33, 2026-11-29, on the team lead's ruling
``DELETE-RECEIPTS-BY-DIFFERENTIAL`` (his READY-PLAN's Q6): "the first fire
measures each absent state, and every receipt reads by differential only."
Registered in ``_audit/2026-11-29-rulings-deletes33.md``.

WHY NOTHING LESS THAN A DIFFERENTIAL. A deleted item draws NOTHING, and so
does a page that has not rendered, a list that drew its first page without
it, a redirect to another surface, and a reader pointed at the wrong element.
"Absent after" is a deletion only when the SAME reader saw the item present
EXACTLY ONCE before the act, on a FRESH load of a surface it read WHOLE --
and, after it, re-read THE SAME SURFACE on a fresh load, read it whole, saw
the surface itself (its positive control), and found the item gone. Every
other pair is "unknown", never a success:

    before                                 after                                   performed
    present once, fresh, whole, seen       absent, fresh, whole, seen, same surface True
    present once, fresh, whole, seen       present once, fresh, seen, same surface  False
    present once, fresh, whole, seen       anything else                            "unknown"
    absent / doubled / blind / stale /     (the act is not aimed)                   "refused"
    partial

TIGHTENED 2026-11-29 on the cold boundary review's F3 (review33c): the first
build's reading had three fields, so it could say neither "the whole surface
was read" nor "the same surface was read", and four non-deletions read True --
the item slid off a first page, a redirect drew another surface, flags handed
over as strings, and a stale before-reading. A reading now carries
``complete`` and ``surface``, its flags must be real booleans, and the
before-reading must be fresh and whole.

THE REFUSAL COMES FIRST. :func:`before_refusal` is asked BEFORE any press: a
target drawn zero times, twice or more, on a surface the reader could not see
or did not read whole, or on a reading that is not fresh, is not aimed at
all. A doubled target is the dangerous one -- two elements carrying the words
of two identical test messages, say -- because a delete aimed at "the one with
these words" would then pick by position, which no write here may do; and
only a whole reading can say a target is not doubled.

THE PLANS. :data:`RECEIPT_PLANS` holds one per delete his census ask needs:
where its presence is read, what counts as present, the reader that counts it
(or the capture it waits on), the positive control, and its absent state --
UNMEASURED for all six today, because none of the six has ever fired; the
first fire of each is that measurement. Nothing here performs, presses or
loads: the deletes are sanctioned and NOT performable (``writes``), and the
reader each plan names is built with the delete it serves.

PURE: dataclasses, typing and re only.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Optional

#: The ruling every receipt here rests on, by its registered id.
RULING = "DELETE-RECEIPTS-BY-DIFFERENTIAL"

#: The two states every delete here is written FROM and TO, as its gate prints
#: them: the target drawn exactly once, then drawn nowhere.
PRESENT_ONCE = "present_once"
ABSENT = "absent"

#: A surface is named by a KEY the reader sets from the address it LANDED on -- the
#: landed address, not the one it asked for, so a redirect shows as another surface --
#: never by anything read off the page, so a surface name carries no page string.
SURFACE_KEY = re.compile(r"[a-z][a-z0-9_]{0,63}")


@dataclass(frozen=True)
class Reading:
    """One reading of a target's presence on its own surface.

    ``count`` -- how many elements carry the target; ``None`` when the reader
    could not count. ``surface_drawn`` -- the positive control: the surface the
    reader reads was itself drawn (a list rendered, the thread opened), so a
    zero is a zero and not a page that never arrived. ``fresh`` -- taken on a
    fresh load, not on the page the act was performed on. ``complete`` -- the
    reader read the WHOLE surface: it reached the list's end, or it read the
    target's own address, where there is nothing to page. ``surface`` -- the
    key of the surface the reader landed on and read (:data:`SURFACE_KEY`).

    STRICT TYPES, because a page script hands back strings: ``"false"`` is a
    true value in Python, so a flag that is not a real ``bool`` is refused here,
    at construction, rather than read as a yes.
    """

    count: Optional[int]
    surface_drawn: bool
    fresh: bool
    complete: bool
    surface: str

    def __post_init__(self) -> None:
        if self.count is not None and (isinstance(self.count, bool) or not isinstance(self.count, int)):
            raise ValueError("a presence count is an int or None, never a bool")
        if self.count is not None and self.count < 0:
            raise ValueError("a presence count is never negative")
        for name in ("surface_drawn", "fresh", "complete"):
            if type(getattr(self, name)) is not bool:
                raise ValueError("a reading's %s is a bool, never a string or a number" % name)
        if type(self.surface) is not str or not SURFACE_KEY.fullmatch(self.surface):
            raise ValueError(
                "a reading's surface is the key of the address the reader loaded "
                "(lower case, digits and underscores), never text read off a page"
            )


def before_refusal(before: Reading) -> Optional[str]:
    """``None`` when the act may be aimed; else why it may not. Asked BEFORE any press."""
    if not before.fresh:
        return (
            "the before-reading was not taken on a fresh load, so it may describe a "
            "page the target has already left; the target was not aimed"
        )
    if not before.surface_drawn:
        return "the reader could not see the surface, so the target was not aimed"
    if not before.complete:
        return (
            "the before-reading did not read the whole surface, so a second copy of "
            "the target could not be ruled out; the target was not aimed"
        )
    if before.count is None:
        return "the reader could not count the target, so the target was not aimed"
    if before.count == 0:
        return "the target is absent before the act: there is nothing of his to delete"
    if before.count > 1:
        return (
            "the target is doubled before the act (%d elements carry it): a delete "
            "would have to pick one by position, which no write here does" % before.count
        )
    return None


def verdict(before: Reading, after: Reading) -> dict[str, Any]:
    """The receipt: ``performed`` True, False, ``"unknown"`` or ``"refused"``,
    and ``why`` in words. True ONLY on the differential."""
    refused = before_refusal(before)
    if refused is not None:
        return {"performed": "refused", "why": refused, "ruling": RULING}
    if not after.fresh:
        return {
            "performed": "unknown",
            "why": "the after-reading was taken on the page the act ran on, not a fresh load",
            "ruling": RULING,
        }
    if after.surface != before.surface:
        return {
            "performed": "unknown",
            "why": "the after-reading landed on another surface than the before-reading, "
                   "so an absence there says nothing about the target",
            "ruling": RULING,
        }
    if not after.surface_drawn:
        return {
            "performed": "unknown",
            "why": "the reader could not see the surface after the act, so an absence means nothing",
            "ruling": RULING,
        }
    if after.count is None:
        return {"performed": "unknown", "why": "the reader could not count the target after the act", "ruling": RULING}
    if after.count == 0 and not after.complete:
        return {
            "performed": "unknown",
            "why": "the after-reading did not read the whole surface, so the target may "
                   "sit beyond what it read",
            "ruling": RULING,
        }
    if after.count == 0:
        return {
            "performed": True,
            "why": "present exactly once before, absent after on a fresh, whole re-read of "
                   "the same drawn surface",
            "ruling": RULING,
        }
    if after.count == 1:
        return {"performed": False, "why": "the target is still drawn once after the act", "ruling": RULING}
    return {
        "performed": "unknown",
        "why": "the target is drawn %d times after the act, more than before it" % after.count,
        "ruling": RULING,
    }


@dataclass(frozen=True)
class ReceiptPlan:
    """Where and how one delete's receipt will be read, once the delete is built."""

    action: str
    surface: str
    present_means: str
    reader: str
    positive_control: str
    absent_state: str
    #: The key its reader reports as ``Reading.surface``, before and after alike.
    surface_key: str = ""
    #: What "read whole" means on that surface, so ``Reading.complete`` is earned.
    complete_means: str = ""


_FIRST_FIRE = (
    "UNMEASURED -- this delete has never fired, so what its surface draws "
    "once the item is gone has never been seen; its first fire's after-reading "
    "is that measurement (DELETE-RECEIPTS-BY-DIFFERENTIAL)"
)

#: One plan per delete his census ask needs (lane deletes33's record,
#: sections 2 to 7). Keyed by the WRITE's action, as ``writes`` registers it.
RECEIPT_PLANS: dict[str, ReceiptPlan] = {
    "set_post_deleted": ReceiptPlan(
        action="set_post_deleted",
        surface="his own activity, /in/me/ (linkedin_my_activity_items), then the post's permalink",
        present_means=(
            "the post's urn among the items his own activity reader returns, "
            "with authorship established"
        ),
        reader=(
            "linkedin_my_activity_items (fired live, returned his posts' keys on "
            "2026-09-23); the permalink's own reading waits on capture P-1"
        ),
        positive_control=(
            "the reader's authorship established and at least one item listed; "
            "his activity rail renders intermittently, so a non-render is unknown"
        ),
        absent_state=_FIRST_FIRE,
        surface_key="own_activity",
        complete_means=(
            "UNMEASURED: whether his activity reader reaches the end of the list is not "
            "yet measured; until it is, a reading there is not whole, and the receipt "
            "reads unknown"
        ),
    ),
    "set_comment_deleted": ReceiptPlan(
        action="set_comment_deleted",
        surface="the item's permalink, /feed/update/<urn>/, the comment aimed by its own id",
        present_means="exactly one comment element carrying the comment's own id",
        reader="NEEDS-CAPTURE: K-1 reads the attribute a comment's id sits on, on the new markup",
        positive_control=(
            "the item's own comment list drawn; a comment can sit outside a Most "
            "relevant first render, so absence is read by id, never by a first-page scan"
        ),
        absent_state=_FIRST_FIRE,
        surface_key="item_permalink",
        complete_means=(
            "the item's own address, its comment list expanded to the end; NEEDS-CAPTURE K-1 measures how the end of the list is drawn"
        ),
    ),
    "set_scheduled_post_deleted": ReceiptPlan(
        action="set_scheduled_post_deleted",
        surface="the composer's scheduled list, /preload/sharebox/ (linkedin_scheduled_posts' presses)",
        present_means="exactly one row carrying both the post's words and its scheduled date and time",
        reader=(
            "linkedin_scheduled_posts reads the EMPTY list today (ZERO only on its "
            "drawn headline); a populated row waits on capture S-1"
        ),
        positive_control=(
            "the dialog headed Scheduled posts drawn, and, when it is the only row, "
            "the empty headline No scheduled posts yet drawn after"
        ),
        absent_state=_FIRST_FIRE,
        surface_key="scheduled_list",
        complete_means=(
            "every row of the Scheduled posts dialog read, its headline count equal to "
            "the rows read; NEEDS-CAPTURE S-1 measures a populated list"
        ),
    ),
    "set_repost_deleted": ReceiptPlan(
        action="set_repost_deleted",
        surface="his own activity, /in/me/recent-activity/all/",
        present_means="exactly one repost-shaped item carrying the repost's own urn",
        reader="NEEDS-CAPTURE: R-0 reads whether a repost of his exists, and R-2 its menu",
        positive_control="the activity list drawn with at least one item of his",
        absent_state=_FIRST_FIRE,
        surface_key="own_activity_all",
        complete_means=(
            "his whole activity list, scrolled until no further item is drawn; "
            "NEEDS-CAPTURE R-0 measures how its end is drawn"
        ),
    ),
    "set_message_deleted": ReceiptPlan(
        action="set_message_deleted",
        surface="the conversation he names, /messaging/thread/<id>/, behind the receipt guard",
        present_means=(
            "exactly one event of HIS (no --other modifier) carrying the message's "
            "exact words -- each fresh test message carries its own ordinal"
        ),
        reader=(
            "the count send_reply's verification takes of his messages carrying "
            "the words, down by exactly one; the menu waits on capture T-2"
        ),
        positive_control="the thread opened on the id he named, its message list drawn",
        absent_state=_FIRST_FIRE,
        surface_key="message_thread",
        complete_means=(
            "the named thread loaded back to his first message in it; NEEDS-CAPTURE T-2 "
            "measures how the start of a thread is drawn"
        ),
    ),
    "set_post_draft_deleted": ReceiptPlan(
        action="set_post_draft_deleted",
        surface="the post composer, /preload/sharebox/, loaded again after the delete",
        present_means="the re-opened composer holding exactly the draft's words",
        reader=(
            "the composer readings linkedin_scheduled_posts takes (its editor blank, "
            "Post drawn disabled); where a kept draft shows waits on capture D-1"
        ),
        positive_control="the composer's own dialog drawn with its one editor",
        absent_state=_FIRST_FIRE,
        surface_key="post_composer",
        complete_means=(
            "the composer's one editor: one field, nothing to page, so its reading is whole once the dialog is drawn"
        ),
    ),
}
