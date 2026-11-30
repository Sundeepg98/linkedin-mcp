"""Check every scheduled TEST post on record against the C17 deadline.

Lane deletes33, 2026-11-29 (INSTRUMENTS section 136). A post scheduled on his
account before its delete is proven (ruling
ONE-SCHEDULED-TEST-POST-BEFORE-ITS-DELETE) must carry, in the record of the
lane that scheduled it, one dated line:

    SCHEDULED-TEST-POST scheduled=YYYY-MM-DD fires=YYYY-MM-DD delete_by=YYYY-MM-DD [deleted=YYYY-MM-DD]

This reads every ``*.md`` under ``--records`` (default: the repo's
``_audit/``) for lines that START with that word, and:

* exits 1 when a line is malformed -- including a NEAR-MISS, a line that
  starts like one once its markdown marks are off and is not exactly one --
  or breaks a rule (fires under 31 days after it was scheduled, which a dated
  line needs for the ruling's 30; a delete-by date under 7 days before it
  fires; a delete-by before the scheduling; deleted after its delete-by date,
  or on or after the day it fired);
* exits 2 when a post is still standing after its delete-by date (OVERDUE:
  delete it now, by the tool or by hand), unless ``--no-overdue``;
* exits 0 otherwise, and says how many posts it read -- LOUDLY when it read
  none, because an empty read and a clean read must not look alike.

``--no-overdue`` SKIPS THE OVERDUE CHECK AND SAYS SO. Its summary names every
post it did not raise and reads "overdue NOT CHECKED" -- never "none is
overdue", which the first build printed about an overdue post (the cold
boundary review's F2). The suite's run over the tracked records does not pass
it. "Today" is the UTC date, as the record lines' dates are UTC dates.

It prints dates, counts and file:line, never a post's words. Read-only: it
opens nothing but the records, and writes nothing.

Usage:
    python scripts/check_scheduled_test_posts.py
    python scripts/check_scheduled_test_posts.py --today 2026-12-29
    python scripts/check_scheduled_test_posts.py --records <dir> --no-overdue
"""
from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_rules():
    sys.path.insert(0, str(ROOT))
    from linkedin_server import schedule_window

    return schedule_window


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--records", default=str(ROOT / "_audit"))
    parser.add_argument("--today", default="")
    parser.add_argument("--no-overdue", action="store_true")
    args = parser.parse_args(argv)
    sw = _load_rules()

    folder = pathlib.Path(args.records)
    if not folder.is_dir():
        print("FAIL: no records folder at the path given")
        return 1
    today = (dt.date.fromisoformat(args.today) if args.today
             else dt.datetime.now(dt.timezone.utc).date())

    posts = []
    problems: list[str] = []
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        found, malformed = sw.parse_lines(text, path.name)
        posts += found
        problems += malformed
    for post in posts:
        problems += sw.post_problems(post)
        if sw.deleted_ahead_of_time(post, today):
            problems.append(
                "%s: its deleted date %s is after today (%s, UTC): a deletion is recorded once "
                "it has happened, and a date written ahead of time would silence the overdue "
                "alarm whether or not the post was deleted" % (post.where, post.deleted, today)
            )

    word = "post" if len(posts) == 1 else "posts"
    if not posts and not problems:
        print("0 scheduled test posts on record -- nothing is scheduled, so nothing to check "
              "(%d records read)" % len(list(folder.glob("*.md"))))
        return 0
    print("%d scheduled test %s on record" % (len(posts), word))
    for post in posts:
        state = "deleted %s" % post.deleted if post.deleted else "STANDING"
        print("  %s: scheduled %s, fires %s, delete by %s, %s"
              % (post.where, post.scheduled, post.fires, post.delete_by, state))
    if problems:
        print("FAIL: %d problem(s)" % len(problems))
        for problem in problems:
            print("  " + problem)
        return 1
    late = [post for post in posts if sw.overdue(post, today)]
    if args.no_overdue:
        # THE ALARM IS OFF, AND THE SUMMARY SAYS SO: a skipped check must never
        # print the all-clear of a check that ran.
        for post in late:
            print("  NOT RAISED (--no-overdue): %s: delete by %s, fires %s"
                  % (post.where, post.delete_by, post.fires))
        print("PASS on the line rules only: every line holds them; overdue NOT CHECKED "
              "(--no-overdue), and %d post(s) past their delete-by date on %s (UTC) were "
              "not raised" % (len(late), today))
        return 0
    if late:
        print("OVERDUE on %s (UTC): %d post(s) still standing after their delete-by date -- "
              "delete each now, by the tool or by hand, before it fires" % (today, len(late)))
        for post in late:
            print("  %s: delete by %s, fires %s" % (post.where, post.delete_by, post.fires))
        return 2
    print("PASS: every line holds both rules; none is overdue on %s (UTC)" % today)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
