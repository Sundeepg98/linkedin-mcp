"""The C17 deadline: a scheduled TEST post's window, held to its two numbers.

Lane deletes33, 2026-11-29 (the team lead's PHASE2 note, item 2, and the
rulings ONE-LINKEDIN-SIDE-SCHEDULE-IS-ONE-WRITE and
ONE-SCHEDULED-TEST-POST-BEFORE-ITS-DELETE): a check refuses a schedule closer
than 30 days, and a scheduled test post must carry a dated "delete by" line at
least 7 days before its date. ``linkedin_server/schedule_window.py`` holds the
rules; ``scripts/check_scheduled_test_posts.py`` reads the records for the
lines.

SHOWN FAILING: every rule below is driven at a planted case that must refuse,
beside the case that must pass, so no rule is seen only passing.
"""
from __future__ import annotations

import datetime as dt
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from linkedin_server import schedule_window as sw  # noqa: E402


def _at(text: str) -> dt.datetime:
    """An AWARE instant in UTC: the rule compares no other kind."""
    return dt.datetime.strptime(text, "%Y-%m-%dT%H:%M").replace(tzinfo=dt.timezone.utc)


def _digits(text: str, zero: int) -> str:
    """``text`` with its digits spelled in another script (review33c's P5)."""
    return "".join(chr(zero + int(c)) if c.isdigit() else c for c in text)


# ---------------------------------------------------------------------------
# 1. The two numbers, and the slot
# ---------------------------------------------------------------------------


def test_the_two_numbers_are_the_ruling_s():
    assert sw.MIN_DAYS_OUT == 30
    assert sw.DELETE_BY_MARGIN_DAYS == 7
    assert sw.MIN_DAYS_ON_A_DATED_LINE == 31


@pytest.mark.parametrize(
    "text, ok",
    [
        ("2027-01-05T10:00Z", True),
        ("2027-01-05T10:00+01:00", True),
        ("2027-01-05T10:00-05:00", True),
        ("2027-01-05T10:00", False),  # no zone: the rule could not compare it
        ("2027-1-5T10:00Z", False),
        ("2027-01-05 10:00Z", False),
        ("2027-01-05T10:00:00Z", False),
        ("2027-02-30T10:00Z", False),
        ("2027-01-05T10:00+15:00", False),
        ("2027-01-05T10:00+01:60", False),
        ("Jane Doe", False),
        ("", False),
    ],
)
def test_a_slot_is_one_strict_date_and_time_with_its_offset(text, ok):
    assert (sw.parse_slot(text) is not None) is ok, text


@pytest.mark.parametrize(
    "text",
    [
        _digits("2027-01-05T10:00Z", 0xFF10),  # fullwidth
        _digits("2027-01-05T10:00Z", 0x0660),  # Arabic-Indic
        _digits("2027-01-05T10:00Z", 0x0966),  # Devanagari
        "2027-01-0" + chr(0xFF15) + "T10:00Z",  # one fullwidth digit
        _digits("2027", 0x0660) + "-01-05T10:00Z",  # review33c: a year that strptime took
        "2027-01-05T10:0" + chr(0x0660) + "Z",  # review33c: a last minute digit it took
    ],
)
def test_a_slot_in_any_digits_but_ascii_is_refused(text):
    """F4: ``\\d`` took Unicode digits, and two of these parsed -- one date and time,
    two canonical targets. A slot is ASCII digits only."""
    assert sw.parse_slot(text) is None
    assert sw.canonical_slot(text) is None


def test_two_spellings_of_one_instant_are_one_canonical_slot():
    spellings = ("2027-01-05T10:00Z", "2027-01-05T11:00+01:00", "2027-01-05T05:00-05:00")
    assert {sw.canonical_slot(text) for text in spellings} == {"2027-01-05T10:00Z"}


def test_the_one_normaliser_binds_one_target_per_instant_and_refuses_other_digits():
    from linkedin_server import writes
    from linkedin_server.errors import WriteAttemptError

    spec = writes.spec_for_action("set_scheduled_post_deleted")
    words = "Draft, please ignore"
    one = writes._target_for(spec, {"time": "2027-01-05T10:00Z", "text": words})
    two = writes._target_for(spec, {"time": "2027-01-05T11:00+01:00", "text": words})
    assert one == two == "2027-01-05T10:00Z" + writes.TARGET_JOIN + words
    assert writes._target_for(spec, one) == one  # idempotent on its own output
    for text in (_digits("2027", 0x0660) + "-01-05T10:00Z", "2027-01-05T10:00"):
        with pytest.raises(WriteAttemptError):
            writes._target_for(spec, {"time": text, "text": words})


# ---------------------------------------------------------------------------
# 2. A schedule closer than 30 days is refused
# ---------------------------------------------------------------------------


def test_a_schedule_thirty_days_out_passes():
    now = _at("2026-11-30T09:00")
    assert sw.schedule_refusal(_at("2026-12-30T09:00"), now) is None
    assert sw.schedule_refusal(_at("2027-01-05T10:00"), now) is None


@pytest.mark.parametrize(
    "fires",
    ["2026-12-30T08:59", "2026-12-01T09:00", "2026-11-30T09:00", "2026-11-29T09:00"],
)
def test_a_schedule_closer_than_thirty_days_is_refused(fires):
    refusal = sw.schedule_refusal(_at(fires), _at("2026-11-30T09:00"))
    assert refusal is not None and "30" in refusal, fires


def test_the_rule_compares_aware_instants_and_refuses_a_naive_one():
    """F4: naive date-times carry no zone. A hosted runner's clock is UTC, so a
    naive "now" read there let a post 29.854 days out pass."""
    zone = dt.timezone(dt.timedelta(hours=9))  # a synthetic zone
    now_local = dt.datetime(2026, 11, 29, 23, 30, tzinfo=zone)
    fires_local = dt.datetime(2026, 12, 29, 20, 0, tzinfo=zone)
    assert round((fires_local - now_local).total_seconds() / 86400, 3) == 29.854
    assert sw.schedule_refusal(fires_local, now_local) is not None
    assert sw.schedule_refusal(fires_local, now_local.astimezone(dt.timezone.utc)) is not None
    for fires, now in ((fires_local.replace(tzinfo=None), now_local),
                       (fires_local, now_local.replace(tzinfo=None))):
        with pytest.raises(ValueError):
            sw.schedule_refusal(fires, now)


def test_the_delete_by_date_is_seven_days_before_the_post_fires():
    assert sw.delete_by(dt.date(2027, 1, 5)) == dt.date(2026, 12, 29)


@pytest.mark.parametrize(
    "delete_by, ok",
    [("2026-12-29", True), ("2026-12-01", True), ("2026-12-30", False), ("2027-01-05", False)],
)
def test_a_delete_by_closer_than_seven_days_is_refused(delete_by, ok):
    refusal = sw.delete_by_refusal(dt.date(2027, 1, 5), dt.date.fromisoformat(delete_by))
    assert (refusal is None) is ok, delete_by


# ---------------------------------------------------------------------------
# 3. The record line, and its problems
# ---------------------------------------------------------------------------

GOOD = "SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05 delete_by=2026-12-29"


def _problems(line: str) -> list[str]:
    posts, malformed = sw.parse_lines(line + "\n", "plant.md")
    problems = list(malformed)
    for post in posts:
        problems += sw.post_problems(post)
    return problems


def test_a_good_line_parses_and_has_no_problem():
    posts, malformed = sw.parse_lines("prose\n" + GOOD + "\nmore prose\n", "plant.md")
    assert malformed == []
    assert len(posts) == 1
    post = posts[0]
    assert (post.scheduled, post.fires, post.delete_by, post.deleted) == (
        dt.date(2026, 11, 30), dt.date(2027, 1, 5), dt.date(2026, 12, 29), None,
    )
    assert sw.post_problems(post) == []


@pytest.mark.parametrize(
    "line, expect",
    [
        # 29 days out: the 30-day rule.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2026-12-29 delete_by=2026-12-22", "30"),
        # 6 days of margin: the 7-day rule.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05 delete_by=2026-12-30", "7"),
        # a delete-by before the post was even scheduled.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05 delete_by=2026-11-29", "before"),
        # deleted after it fired: it was published.
        (GOOD + " deleted=2027-01-06", "fired"),
        # F2: deleted AFTER its delete-by date, a day before it fired (review33c's case).
        (GOOD + " deleted=2027-01-04", "after its delete-by"),
        (GOOD + " deleted=2026-12-30", "after its delete-by"),
        # F4: a dated line 30 days apart can be 29 days and a minute.
        ("SCHEDULED-TEST-POST scheduled=2026-11-29 fires=2026-12-29 delete_by=2026-12-22", "31"),
        # a deleted date before it was even scheduled.
        (GOOD + " deleted=2026-11-29", "before it was scheduled"),
        # a date in another script's digits is no date.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=" + _digits("2027-01-05", 0x0660)
         + " delete_by=2026-12-29", "malformed"),
        # no delete_by at all: the line is malformed, not silently skipped.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05", "malformed"),
        # a date that is not a date.
        ("SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-02-30 delete_by=2026-12-29", "malformed"),
    ],
)
def test_each_line_rule_is_shown_failing(line, expect):
    problems = _problems(line)
    assert any(expect in p for p in problems), (line, problems)


def test_a_dated_line_thirty_one_days_apart_passes():
    line = "SCHEDULED-TEST-POST scheduled=2026-11-29 fires=2026-12-30 delete_by=2026-12-23"
    assert _problems(line) == []


#: review33c's P5: an OVERDUE post's line, and eight near-misses of it. Each was
#: SILENT on the first build -- "0 scheduled test posts on record".
OVERDUE = "SCHEDULED-TEST-POST scheduled=2026-10-01 fires=2026-11-15 delete_by=2026-11-08"
NEAR_MISSES = {
    "bullet": "- " + OVERDUE,
    "indented": "  " + OVERDUE,
    "code_span": "`" + OVERDUE + "`",
    "bold_word": OVERDUE.replace("SCHEDULED-TEST-POST", "**SCHEDULED-TEST-POST**", 1),
    "quote": "> " + OVERDUE,
    "lowercase": OVERDUE.lower(),
    "spaces_for_hyphens": OVERDUE.replace("SCHEDULED-TEST-POST", "SCHEDULED TEST POST", 1),
    "table_cell": "| " + OVERDUE + " |",
}


@pytest.mark.parametrize("line", [pytest.param(v, id=k) for k, v in NEAR_MISSES.items()])
def test_each_near_miss_line_is_malformed_never_silent(line):
    posts, malformed = sw.parse_lines("# a lane record\n\n" + line + "\n", "plant.md")
    assert posts == [] and len(malformed) == 1, (posts, malformed)
    assert "plant.md:3" in malformed[0]


def test_prose_that_mentions_the_line_mid_sentence_is_not_read():
    text = "The record carries a SCHEDULED-TEST-POST line per post.\nIt is `checked` daily.\n"
    assert sw.parse_lines(text, "plant.md") == ([], [])


def test_an_open_post_is_overdue_only_after_its_delete_by_date():
    posts, _ = sw.parse_lines(GOOD, "plant.md")
    post = posts[0]
    assert sw.overdue(post, dt.date(2026, 12, 29)) is False
    assert sw.overdue(post, dt.date(2026, 12, 30)) is True
    closed, _ = sw.parse_lines(GOOD + " deleted=2026-12-10", "plant.md")
    assert sw.overdue(closed[0], dt.date(2027, 3, 1)) is False


# ---------------------------------------------------------------------------
# 4. The script over the records
# ---------------------------------------------------------------------------

SCRIPT = ROOT / "scripts" / "check_scheduled_test_posts.py"


def _run(folder: pathlib.Path, today: str, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--records", str(folder), "--today", today, *extra],
        capture_output=True, text=True, timeout=60,
    )


def test_the_script_is_loud_on_an_empty_record_set(tmp_path):
    (tmp_path / "a.md").write_text("no scheduled post here\n", encoding="utf-8")
    run = _run(tmp_path, "2026-11-30")
    assert run.returncode == 0, run.stderr
    assert "0 scheduled test post" in run.stdout


def test_the_script_passes_a_good_line(tmp_path):
    (tmp_path / "a.md").write_text(GOOD + "\n", encoding="utf-8")
    run = _run(tmp_path, "2026-12-01")
    assert run.returncode == 0, run.stdout + run.stderr
    assert "1 scheduled test post" in run.stdout


def test_the_script_refuses_a_bad_line(tmp_path):
    (tmp_path / "a.md").write_text(
        "SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2026-12-29 delete_by=2026-12-22\n",
        encoding="utf-8",
    )
    run = _run(tmp_path, "2026-12-01")
    assert run.returncode == 1, run.stdout + run.stderr


def test_the_script_raises_an_overdue_post(tmp_path):
    (tmp_path / "a.md").write_text(GOOD + "\n", encoding="utf-8")
    run = _run(tmp_path, "2026-12-30")
    assert run.returncode == 2, run.stdout + run.stderr
    assert "OVERDUE" in run.stdout


@pytest.mark.parametrize("name", sorted(NEAR_MISSES))
def test_the_script_refuses_each_near_miss(tmp_path, name):
    (tmp_path / "2026-12-01-lane.md").write_text("# a lane record\n\n" + NEAR_MISSES[name] + "\n",
                                                 encoding="utf-8")
    run = _run(tmp_path, "2026-11-29")
    assert run.returncode == 1, run.stdout + run.stderr
    assert "malformed" in run.stdout


def test_the_script_refuses_a_late_delete(tmp_path):
    (tmp_path / "a.md").write_text(
        "SCHEDULED-TEST-POST scheduled=2026-11-30 fires=2027-01-05 delete_by=2026-12-29 "
        "deleted=2027-01-04\n", encoding="utf-8")
    run = _run(tmp_path, "2027-01-04")
    assert run.returncode == 1, run.stdout + run.stderr
    assert "after its delete-by" in run.stdout


def test_no_overdue_never_prints_the_all_clear_and_names_what_it_did_not_raise(tmp_path):
    """F2: with the alarm off, the first build printed "none is overdue" about an
    overdue post. The flag may skip the check; it may not say the check passed."""
    (tmp_path / "a.md").write_text(OVERDUE + "\n", encoding="utf-8")
    off = _run(tmp_path, "2026-11-29", "--no-overdue")
    assert off.returncode == 0, off.stdout + off.stderr
    assert "none is overdue" not in off.stdout
    assert "overdue NOT CHECKED" in off.stdout.splitlines()[-1]
    assert "NOT RAISED" in off.stdout and "a.md:1" in off.stdout
    on = _run(tmp_path, "2026-11-29")
    assert on.returncode == 2 and "OVERDUE" in on.stdout, on.stdout


def test_the_tracked_records_hold_no_bad_line_and_no_overdue_post():
    """The live check, WITHOUT ``--no-overdue`` (F2): every SCHEDULED-TEST-POST
    line in the tracked records, its rules AND its deadline. A post still
    standing after its delete-by date fails this test LOUDLY, with the script's
    own words, on every run until the record says it was deleted. Today none
    exists (nothing is scheduled), and the script says so."""
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "--records", str(ROOT / "_audit")],
        capture_output=True, text=True, timeout=60,
    )
    assert run.returncode == 0, run.stdout + run.stderr



# ---------------------------------------------------------------------------
# W2 and W3, the warm re-read's two holes before S-1 (review33c's P5w)
# ---------------------------------------------------------------------------

#: review33c's TEN further spellings, each silent on the landed check (exit 0, "nothing is
#: scheduled"). Built from ASCII escapes: a no-break space and a Unicode hyphen.
NBSP, HYPHEN = chr(0x00A0), chr(0x2010)
NEW_NEAR_MISSES = {
    "numbered_list": "1. " + OVERDUE,
    "plus_bullet": "+ " + OVERDUE,
    "nbsp_led": NBSP + OVERDUE,
    "underscores": OVERDUE.replace("SCHEDULED-TEST-POST", "SCHEDULED_TEST_POST", 1),
    "html_comment": "<!-- " + OVERDUE + " -->",
    "strikethrough": "~~" + OVERDUE + "~~",
    "mixed_separators": OVERDUE.replace("SCHEDULED-TEST-POST", "SCHEDULED-TEST POST", 1),
    "unicode_hyphens": OVERDUE.replace("-TEST-", HYPHEN + "TEST" + HYPHEN, 1),
    "mid_line_prefix": "Deadline: " + OVERDUE,
    "checkbox_item": "- [ ] " + OVERDUE,
}


@pytest.mark.parametrize("line", [pytest.param(v, id=k) for k, v in NEW_NEAR_MISSES.items()])
def test_w2_each_further_near_miss_is_caught_by_its_content(line):
    """The record line's words anywhere, and a key holding a real date: malformed."""
    posts, malformed = sw.parse_lines("# a lane record\n\n" + line + "\n", "plant.md")
    assert posts == [] and len(malformed) == 1, (posts, malformed)


@pytest.mark.parametrize("name", sorted(NEW_NEAR_MISSES))
def test_w2_the_script_refuses_each_further_near_miss(tmp_path, name):
    (tmp_path / "2026-12-01-lane.md").write_text(
        "# a lane record\n\n" + NEW_NEAR_MISSES[name] + "\n", encoding="utf-8")
    run = _run(tmp_path, "2026-11-29")
    assert run.returncode == 1, run.stdout + run.stderr


@pytest.mark.parametrize(
    "line",
    [
        "The record carries a SCHEDULED-TEST-POST line per post: scheduled=YYYY-MM-DD and so on.",
        "Lines of the SCHEDULED-TEST-POST kind are read by the check.",
        "A post scheduled=2026-12-01 is not a record line without the words.",
    ],
)
def test_w2_a_mention_without_both_the_words_and_a_dated_key_is_not_read(line):
    """The content rule needs BOTH: a format mention with placeholders, the words
    without a dated key, and a dated key without the words are prose."""
    assert sw.parse_lines(line + "\n", "plant.md") == ([], [])


def test_w3_a_deleted_date_ahead_of_today_is_a_problem(tmp_path):
    """review33c's case: deleted=2026-11-05 on a post whose delete-by is 2026-11-08,
    read on 2026-11-01. The landed check passed it, and the alarm never rang."""
    line = "SCHEDULED-TEST-POST scheduled=2026-10-01 fires=2026-11-15 delete_by=2026-11-08 deleted=2026-11-05"
    (tmp_path / "2026-12-01-lane.md").write_text(line + "\n", encoding="utf-8")
    early = _run(tmp_path, "2026-11-01")
    assert early.returncode == 1, early.stdout + early.stderr
    assert "after today" in early.stdout
    on_the_day = _run(tmp_path, "2026-11-05")
    assert on_the_day.returncode == 0, on_the_day.stdout + on_the_day.stderr
    post = sw.parse_lines(line, "plant.md")[0][0]
    assert sw.deleted_ahead_of_time(post, dt.date(2026, 11, 4)) is True
    assert sw.deleted_ahead_of_time(post, dt.date(2026, 11, 5)) is False


# ---------------------------------------------------------------------------
# W2b (W-BIS): the content rule's KEY half made lenient (review33c's P5x)
# ---------------------------------------------------------------------------

#: review33c's FIVE dressed spellings whose key or date half is off: each was SILENT at
#: 58234349 (exit 0, "nothing is scheduled"). The numbered item defeats the prefix rule, so
#: only the content rule can catch them. Built from ASCII escapes: a zero-width space.
ZWSP = chr(0x200B)
W2B_NEAR_MISSES = {
    "numbered_and_slash_dates": "1. " + OVERDUE.replace("-10-01", "/10/01").replace("-11-15", "/11/15")
    .replace("-11-08", "/11/08"),
    "numbered_and_day_first_dates": "1. SCHEDULED-TEST-POST scheduled=01-10-2026 fires=15-11-2026 "
                                    "delete_by=08-11-2026",
    "numbered_and_typo_keys": "1. " + OVERDUE.replace("scheduled=", "schedule=").replace("fires=", "fire=")
    .replace("delete_by=", "delete-by="),
    "numbered_and_colon_separators": "1. " + OVERDUE.replace("=", ": "),
    "numbered_and_a_zero_width_inside_a_word": "1. " + OVERDUE.replace("SCHEDULED", "SCHED" + ZWSP + "ULED", 1),
}


def test_w2b_the_spellings_are_what_they_say():
    """Each spelling is dressed (no exact line), and none was rewritten into a control."""
    assert len(W2B_NEAR_MISSES) == 5
    assert all(sw._LINE.match(line) is None and not sw._starts_like_a_line(line)
               for line in W2B_NEAR_MISSES.values())
    assert "2026/10/01" in W2B_NEAR_MISSES["numbered_and_slash_dates"]
    assert " delete-by=" in W2B_NEAR_MISSES["numbered_and_typo_keys"]
    assert "scheduled: 2026" in W2B_NEAR_MISSES["numbered_and_colon_separators"]
    assert ZWSP in W2B_NEAR_MISSES["numbered_and_a_zero_width_inside_a_word"]


@pytest.mark.parametrize("line", [pytest.param(v, id=k) for k, v in W2B_NEAR_MISSES.items()])
def test_w2b_a_dressed_line_with_its_key_or_date_half_off_is_malformed(line):
    """Any key WORD (schedul, fire, delete), then = or :, then a date-LIKE value."""
    posts, malformed = sw.parse_lines("# a lane record\n\n" + line + "\n", "plant.md")
    assert posts == [] and len(malformed) == 1, (posts, malformed)
    assert "plant.md:3" in malformed[0]


@pytest.mark.parametrize("name", sorted(W2B_NEAR_MISSES))
def test_w2b_the_script_exits_non_zero_on_each(tmp_path, name):
    (tmp_path / "2026-12-01-lane.md").write_text(
        "# a lane record\n\n" + W2B_NEAR_MISSES[name] + "\n", encoding="utf-8")
    run = _run(tmp_path, "2026-11-29")
    assert run.returncode == 1, run.stdout + run.stderr
    assert "malformed" in run.stdout


#: Format characters (Unicode category Cf) a writer's editor or a paste can carry into a word:
#: the soft hyphen, the zero-width space, non-joiner and joiner, the left-to-right mark, the word
#: joiner and the byte-order mark.
_CF_CODES = (0x00AD, 0x200B, 0x200C, 0x200D, 0x200E, 0x2060, 0xFEFF)


@pytest.mark.parametrize("code", _CF_CODES, ids=["U+%04X" % code for code in _CF_CODES])
def test_w2b_any_format_character_inside_the_words_or_a_key_is_folded_out(code):
    import unicodedata

    assert unicodedata.category(chr(code)) == "Cf"
    for line in ("1. " + OVERDUE.replace("TEST", "TE" + chr(code) + "ST", 1),
                 "1. " + OVERDUE.replace("delete_by", "dele" + chr(code) + "te_by", 1).replace(
                     "scheduled=", "scheduled=x").replace("fires=", "fires=x")):
        posts, malformed = sw.parse_lines(line + "\n", "plant.md")
        assert posts == [] and len(malformed) == 1, (code, posts, malformed)


@pytest.mark.parametrize(
    "line",
    [
        "Each post's SCHEDULED-TEST-POST line reads scheduled=YYYY-MM-DD, fires=YYYY-MM-DD and "
        "delete_by=YYYY-MM-DD.",
        "The SCHEDULED-TEST-POST check deleted: 3 lines, and fires: daily.",
        "The SCHEDULED-TEST-POST rows dated 2026/11/30 carry no key word.",
        "A post scheduled: 2026/12/01 is not a record line without the words.",
    ],
)
def test_w2b_the_lenient_key_still_needs_the_words_a_key_word_and_a_date_like_value(line):
    """The controls: placeholders, a key holding a count, a date with no key word, and a dated
    key without the words all stay prose, as at 58234349."""
    assert sw.parse_lines(line + "\n", "plant.md") == ([], [])
