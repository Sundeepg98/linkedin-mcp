"""The C17 deadline: a scheduled TEST post's window, checked before it is scheduled and while it waits.

Census row ``M C17`` (delete a scheduled post) cannot have its control
captured until a post of his is scheduled: his scheduled list is drawn EMPTY
(live session 11, load 25). So the team lead ruled, on 2026-11-29, two things
this module turns into numbers (registered in
``_audit/2026-11-29-rulings-deletes33.md``):

* ``ONE-LINKEDIN-SIDE-SCHEDULE-IS-ONE-WRITE`` -- one post he schedules on
  LinkedIn is ONE write of his, not a Claude-side
  ``any_loop_sweep_or_scheduled_write``;
* ``ONE-SCHEDULED-TEST-POST-BEFORE-ITS-DELETE`` -- ONE test post, with item
  2's approved default text, may be scheduled 30 or more days out BEFORE the
  delete is built; the tool deletes it, or he does as the backstop, at least
  7 days before its date, and the record carries that deadline as a dated
  line.

WHAT IS HERE: the two numbers, the strict date-time a scheduled post is named
by, the refusal of a schedule closer than :data:`MIN_DAYS_OUT`, the delete-by
date and its refusal, and the RECORD LINE -- one machine-read line per
scheduled test post, written in the lane record that schedules it::

    SCHEDULED-TEST-POST scheduled=YYYY-MM-DD fires=YYYY-MM-DD delete_by=YYYY-MM-DD [deleted=YYYY-MM-DD]

The line must START a line: a mention of the format inside prose is not a
post. ``scripts/check_scheduled_test_posts.py`` reads the tracked records for
it, refuses a line that breaks a rule, and raises an OVERDUE post.

PURE. Standard library only; it reads no page and opens no file.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from typing import Optional

#: A scheduled test post fires no sooner than this many days after it is
#: scheduled (the ruling's "30 or more days out").
MIN_DAYS_OUT = 30

#: It is deleted no later than this many days before it fires (the ruling's
#: "at least 7 days before its date").
DELETE_BY_MARGIN_DAYS = 7

#: The one spelling a scheduled post's date and time is named by: local time,
#: to the minute, no seconds and no zone -- what the composer's Date and Time
#: inputs hold (live session 11's Schedule post dialog).
SLOT_FORMAT = "%Y-%m-%dT%H:%M"
_SLOT = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")

#: The record line. Anchored at the start of a line, every field named.
LINE_PREFIX = "SCHEDULED-TEST-POST"
_DATE = r"(\d{4}-\d{2}-\d{2})"
_LINE = re.compile(
    r"^" + LINE_PREFIX
    + r" scheduled=" + _DATE
    + r" fires=" + _DATE
    + r" delete_by=" + _DATE
    + r"(?: deleted=" + _DATE + r")?\s*$"
)


def parse_slot(text: object) -> Optional[dt.datetime]:
    """The date-time ``text`` names, or ``None`` when it is not one strict slot."""
    if not isinstance(text, str) or not _SLOT.fullmatch(text):
        return None
    try:
        return dt.datetime.strptime(text, SLOT_FORMAT)
    except ValueError:
        return None


def schedule_refusal(fires_at: dt.datetime, now: dt.datetime) -> Optional[str]:
    """``None`` when a post firing at ``fires_at`` is far enough out; else why not.

    "30 or more days out" is measured in whole elapsed time, not calendar
    days: a post scheduled at 09:00 for 08:59 thirty days later is refused.
    """
    if fires_at - now >= dt.timedelta(days=MIN_DAYS_OUT):
        return None
    return (
        "a scheduled test post fires at least %d days after it is scheduled "
        "(ONE-SCHEDULED-TEST-POST-BEFORE-ITS-DELETE), so that its delete can "
        "be built and proven, and backstopped, before anybody can see it; this "
        "one would fire sooner. Nothing was scheduled." % MIN_DAYS_OUT
    )


def delete_by(fires_on: dt.date) -> dt.date:
    """The last day the scheduled test post may still be standing."""
    return fires_on - dt.timedelta(days=DELETE_BY_MARGIN_DAYS)


def delete_by_refusal(fires_on: dt.date, delete_by_on: dt.date) -> Optional[str]:
    """``None`` when ``delete_by_on`` leaves the margin; else why not."""
    if delete_by_on <= delete_by(fires_on):
        return None
    return (
        "a scheduled test post's delete-by date is at least %d days before it "
        "fires; this one leaves less." % DELETE_BY_MARGIN_DAYS
    )


@dataclass(frozen=True)
class ScheduledTestPost:
    """One record line, parsed. ``where`` names the record it came from."""

    scheduled: dt.date
    fires: dt.date
    delete_by: dt.date
    deleted: Optional[dt.date]
    where: str


def _date(text: str) -> Optional[dt.date]:
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        return None


def parse_lines(text: str, where: str) -> tuple[list[ScheduledTestPost], list[str]]:
    """Every record line in ``text``, and every line that STARTS like one and
    is not one. A malformed line is a problem, never a skip: a deadline that
    cannot be read is a deadline nobody is holding."""
    posts: list[ScheduledTestPost] = []
    malformed: list[str] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.startswith(LINE_PREFIX):
            continue
        match = _LINE.match(line)
        dates = [_date(g) if g else None for g in match.groups()] if match else []
        if match is None or any(d is None for d in dates[:3]) or (
            match.group(4) and dates[3] is None
        ):
            malformed.append(
                "%s:%d: a %s line is malformed -- it must read %s scheduled=YYYY-MM-DD "
                "fires=YYYY-MM-DD delete_by=YYYY-MM-DD, optionally deleted=YYYY-MM-DD, "
                "each a real date" % (where, number, LINE_PREFIX, LINE_PREFIX)
            )
            continue
        posts.append(ScheduledTestPost(dates[0], dates[1], dates[2], dates[3], "%s:%d" % (where, number)))
    return posts, malformed


def post_problems(post: ScheduledTestPost) -> list[str]:
    """Every rule a parsed line breaks, each naming the line."""
    problems: list[str] = []
    if post.fires - post.scheduled < dt.timedelta(days=MIN_DAYS_OUT):
        problems.append(
            "%s: it fires %d days after it was scheduled, under the %d the ruling sets"
            % (post.where, (post.fires - post.scheduled).days, MIN_DAYS_OUT)
        )
    margin = delete_by_refusal(post.fires, post.delete_by)
    if margin is not None:
        problems.append("%s: %s (%d days)" % (post.where, margin, DELETE_BY_MARGIN_DAYS))
    if post.delete_by < post.scheduled:
        problems.append("%s: its delete-by date is before it was scheduled" % post.where)
    if post.deleted is not None and post.deleted >= post.fires:
        problems.append(
            "%s: it was deleted on or after the day it fired, so it was published" % post.where
        )
    return problems


def overdue(post: ScheduledTestPost, today: dt.date) -> bool:
    """Still standing after its delete-by date."""
    return post.deleted is None and today > post.delete_by
