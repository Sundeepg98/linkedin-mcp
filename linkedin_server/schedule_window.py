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

The line must START a line, exactly. A line that starts like one after
markdown marks are taken off -- a bullet, an indent, a quote, a code span, a
table cell, bold, lower case, spaces for the hyphens -- and is not exactly one
is MALFORMED, never skipped: a deadline written slightly wrong is a deadline
nobody is holding. ``scripts/check_scheduled_test_posts.py`` reads the tracked
records for it, refuses a line that breaks a rule, and raises an OVERDUE post.

TIGHTENED 2026-11-29 on the cold boundary review's F2 and F4 (review33c):

* A SLOT CARRIES ITS ZONE, AND HAS ONE CANONICAL FORM. ``YYYY-MM-DDTHH:MM``
  then ``Z`` or a ``+HH:MM`` / ``-HH:MM`` offset, ASCII digits only. The first
  build's ``\\d`` took Unicode digits, so one date and time had two canonical
  spellings; :func:`canonical_slot` now names it once, in UTC.
* THE 30-DAY RULE COMPARES AWARE UTC INSTANTS. A naive date-time has no zone,
  so it is refused (``ValueError``) rather than read in whatever zone the
  machine is in -- a hosted runner's clock is UTC.
* THE RECORD LINE HOLDS UTC CALENDAR DATES, and a date-granular line can hide
  a day: "scheduled the 29th, fires the 29th a month later" can be 29 days and
  a minute. So a dated line needs :data:`MIN_DAYS_ON_A_DATED_LINE` (31).
* A DELETE AFTER THE DELETE-BY DATE IS A PROBLEM, not only one after it fired.

PURE. Standard library only; it reads no page and opens no file.
"""
from __future__ import annotations

import datetime as dt
import re
import unicodedata
from dataclasses import dataclass
from typing import Optional

#: A scheduled test post fires no sooner than this many days after it is
#: scheduled (the ruling's "30 or more days out").
MIN_DAYS_OUT = 30

#: It is deleted no later than this many days before it fires (the ruling's
#: "at least 7 days before its date").
DELETE_BY_MARGIN_DAYS = 7

#: The gap a DATED record line needs for its post to be 30 or more days out
#: whatever the times within the two days: one more than :data:`MIN_DAYS_OUT`.
MIN_DAYS_ON_A_DATED_LINE = MIN_DAYS_OUT + 1

#: The date and time part of a slot: to the minute, no seconds.
SLOT_FORMAT = "%Y-%m-%dT%H:%M"

#: THE ONE canonical spelling of a slot: the same date and time, in UTC.
CANONICAL_SLOT_FORMAT = "%Y-%m-%dT%H:%MZ"

#: The furthest a UTC offset reaches (the real zones run from -12:00 to +14:00).
_MAX_OFFSET = dt.timedelta(hours=14)

_SLOT = re.compile(
    r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2})(Z|([+-])([0-9]{2}):([0-9]{2}))"
)

#: The record line. Anchored at the start of a line, every field named.
LINE_PREFIX = "SCHEDULED-TEST-POST"
_DATE = r"([0-9]{4}-[0-9]{2}-[0-9]{2})"
_LINE = re.compile(
    r"^" + LINE_PREFIX
    + r" scheduled=" + _DATE
    + r" fires=" + _DATE
    + r" delete_by=" + _DATE
    + r"(?: deleted=" + _DATE + r")?\s*$"
)

#: What a NEAR-MISS starts with once its markdown marks are off, casefolded.
_NEAR_MISS_PREFIXES = ("scheduled-test-post", "scheduled test post")
_MARKS = " \t-*>|`_"

#: NEAR-MISSES BY CONTENT (the warm review's W2): the record line's words anywhere in a
#: line, AND a dated key (made lenient by W2b, below). A list of marks to strip is a
#: deny-list, and it caught 8 of 8 old spellings and 0 of 10 new ones -- a numbered item, a + bullet,
#: a leading no-break space, underscores, an HTML comment, strikethrough, mixed separators,
#: Unicode hyphens, a mid-line prefix, a checkbox item. Priced on the tracked records at 0
#: false positives: every mention of the words there is a format with placeholders.
#: W2b (W-BIS, on review33c's P5x): the KEY half is LENIENT. W2's conjunction needed a known
#: key, ``=`` and an ISO date, so a numbered line with slash or day-first dates, a mistyped key
#: (``schedule=``, ``delete-by=``), colons, or a zero-width character inside a word read as
#: nothing. Now any key WORD (``schedul``, ``fire``, ``delete``), then ``=`` or ``:``, then any
#: date-LIKE value is a dated key, and every format character (Unicode category Cf) is folded
#: OUT of the line before either half is matched. Priced on the tracked records at 0 false
#: positives. The price the content rule accepts, W2 and W2b alike: a real line QUOTED in a
#: record's prose fails the check, so a record quotes the line only with placeholders.
_DASH_CODES = (0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2015, 0x2212, 0xFE58, 0xFE63, 0xFF0D)
_SPACE_CODES = (0x00A0, 0x2002, 0x2003, 0x2007, 0x2009, 0x200A, 0x202F)
_FOLD = {**{code: "-" for code in _DASH_CODES}, **{code: " " for code in _SPACE_CODES}}
_NEAR_WORDS = re.compile(r"scheduled[\W_]{0,3}test[\W_]{0,3}post", re.IGNORECASE)
_NEAR_KEY = re.compile(
    r"(?<![A-Za-z])(?:schedul|fire|delete)[A-Za-z_-]*\s*[=:]\s*[0-9]{1,4}[-/.][0-9]{1,2}[-/.][0-9]{1,4}",
    re.IGNORECASE,
)


def parse_slot(text: object) -> Optional[dt.datetime]:
    """The AWARE date-time ``text`` names, or ``None`` when it is not one strict
    slot: ``YYYY-MM-DDTHH:MM`` and ``Z`` or ``+HH:MM`` / ``-HH:MM``, ASCII digits."""
    if not isinstance(text, str):
        return None
    match = _SLOT.fullmatch(text)
    if match is None:
        return None
    try:
        local = dt.datetime.strptime(match.group(1), SLOT_FORMAT)
    except ValueError:
        return None
    if match.group(2) == "Z":
        zone = dt.timezone.utc
    else:
        hours, minutes = int(match.group(4)), int(match.group(5))
        if minutes > 59:
            return None
        offset = dt.timedelta(hours=hours, minutes=minutes)
        if offset > _MAX_OFFSET:
            return None
        zone = dt.timezone(offset if match.group(3) == "+" else -offset)
    return local.replace(tzinfo=zone)


def canonical_slot(text: object) -> Optional[str]:
    """THE one spelling of the slot ``text`` names -- UTC, to the minute -- or
    ``None``. Two spellings of one instant canonicalise to the same string."""
    when = parse_slot(text)
    if when is None:
        return None
    return when.astimezone(dt.timezone.utc).strftime(CANONICAL_SLOT_FORMAT)


def _aware(value: dt.datetime, name: str) -> dt.datetime:
    if not isinstance(value, dt.datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(
            "%s must be an AWARE date-time: the 30-day rule compares UTC instants, and a "
            "date-time with no zone names none" % name
        )
    return value.astimezone(dt.timezone.utc)


def schedule_refusal(fires_at: dt.datetime, now: dt.datetime) -> Optional[str]:
    """``None`` when a post firing at ``fires_at`` is far enough out; else why not.

    "30 or more days out" is measured in whole elapsed time between two AWARE
    instants, compared in UTC: a post scheduled at 09:00 for 08:59 thirty days
    later is refused, and so is one whose zones were taken for each other.
    Raises ``ValueError`` on a naive date-time rather than guess its zone.
    """
    if _aware(fires_at, "fires_at") - _aware(now, "now") >= dt.timedelta(days=MIN_DAYS_OUT):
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


def _starts_like_a_line(line: str) -> bool:
    """The line, with its markdown marks off, starts like a record line."""
    return line.lstrip(_MARKS).casefold().startswith(_NEAR_MISS_PREFIXES)


def _fold(line: str) -> str:
    """The line with every format character (category Cf: the zero-width space, non-joiner
    and joiner, the word joiner, the soft hyphen, a direction mark, a byte-order mark) taken
    OUT, and its Unicode dashes and spaces folded to ASCII (W2, W2b)."""
    if line.isascii():
        return line
    return "".join(ch for ch in line if unicodedata.category(ch) != "Cf").translate(_FOLD)


def _carries_a_line(line: str) -> bool:
    """The line holds the record line's words ANYWHERE, and a key word holds a date-like
    value: it is a record line however it is dressed (W2, made lenient by W2b)."""
    folded = _fold(line)
    return bool(_NEAR_WORDS.search(folded)) and _NEAR_KEY.search(folded) is not None


def parse_lines(text: str, where: str) -> tuple[list[ScheduledTestPost], list[str]]:
    """Every record line in ``text``, and every line that STARTS like one --
    with its markdown marks off, in any letter case -- and is not exactly one.
    A malformed line is a problem, never a skip: a deadline that cannot be read
    is a deadline nobody is holding."""
    posts: list[ScheduledTestPost] = []
    malformed: list[str] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if not (_starts_like_a_line(line) or _carries_a_line(line)):
            continue
        match = _LINE.match(line)
        dates = [_date(g) if g else None for g in match.groups()] if match else []
        if match is None or any(d is None for d in dates[:3]) or (
            match.group(4) and dates[3] is None
        ):
            malformed.append(
                "%s:%d: a %s line is malformed -- it must START a line and read exactly "
                "%s scheduled=YYYY-MM-DD fires=YYYY-MM-DD delete_by=YYYY-MM-DD, optionally "
                "deleted=YYYY-MM-DD, each a real UTC date: no bullet, indent, quote, code "
                "span, table cell or bold" % (where, number, LINE_PREFIX, LINE_PREFIX)
            )
            continue
        posts.append(ScheduledTestPost(dates[0], dates[1], dates[2], dates[3], "%s:%d" % (where, number)))
    return posts, malformed


def post_problems(post: ScheduledTestPost) -> list[str]:
    """Every rule a parsed line breaks, each naming the line."""
    problems: list[str] = []
    if post.fires - post.scheduled < dt.timedelta(days=MIN_DAYS_ON_A_DATED_LINE):
        problems.append(
            "%s: it fires %d days after it was scheduled, under the %d a dated line needs "
            "for the ruling's %d (the line holds days, so %d days can be %d and a minute)"
            % (post.where, (post.fires - post.scheduled).days, MIN_DAYS_ON_A_DATED_LINE,
               MIN_DAYS_OUT, MIN_DAYS_OUT, MIN_DAYS_OUT - 1)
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
    elif post.deleted is not None and post.deleted > post.delete_by:
        problems.append(
            "%s: it was deleted after its delete-by date, later than the %d days before it "
            "fires that the ruling sets" % (post.where, DELETE_BY_MARGIN_DAYS)
        )
    if post.deleted is not None and post.deleted < post.scheduled:
        problems.append("%s: its deleted date is before it was scheduled" % post.where)
    return problems


def deleted_ahead_of_time(post: ScheduledTestPost, today: dt.date) -> bool:
    """Its deleted date is after ``today`` (UTC): written before the delete happened
    (the warm review's W3). A deleted date is a record of a deletion, so one written
    ahead of time would end the overdue alarm for good, deleted or not."""
    return post.deleted is not None and post.deleted > today


def overdue(post: ScheduledTestPost, today: dt.date) -> bool:
    """Still standing after its delete-by date."""
    return post.deleted is None and today > post.delete_by
