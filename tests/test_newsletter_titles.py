"""WHICH newsletters he subscribes to, each a NewsletterResult (lane build32, census N 57).

THE MARKUP IS THE 2026-09-20 CAPTURE'S OWN: ``tests/fixtures/rc/newsletter_subscriptions.html``,
the tracked copy of the raw capture of his subscriptions list, written by
``scripts/_build_rc_skeletons.py`` through the live harness's ``skeleton_of`` and
``tracked_copy``, with LinkedIn's own path word ``newsletters`` kept. Every text is
``x`` and every newsletter link ``/newsletters/x/``: so each row is PLANTED with a
synthetic slug, a nineteen-digit id and a title by asserted edits first, and the
count follows the plant. LinkedIn draws each row twice (an illustration, then the
title) and a third link to its author, which is never read.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from linkedin_server import dom, newsletters, people_data, shape
from linkedin_server.server import linkedin_newsletter_titles
from tests.test_job_search_route import _MarkupPage
from tests.test_tools import drive  # noqa: F401 - drive is used by injection

REPO = Path(__file__).resolve().parent.parent
FIXTURE = REPO / "tests" / "fixtures" / "rc" / "newsletter_subscriptions.html"
LINK = 'href="https://www.linkedin.com/newsletters/x/"'
AUTHOR = 'href="/in/x/"'
TITLES = ["Synthetic Letter %d" % n for n in range(1, 6)]
IDS = ["%d" % (7444444444444444400 + n) for n in range(1, 6)]
SLUGS = ["synthetic-letter-%d-%s" % (n, digits) for n, digits in zip(range(1, 6), IDS)]
#: A paragraph's opening tag and nothing else: ``<p`` alone also opens an SVG
#: ``<path``, which the author's illustration draws before its paragraph.
PARAGRAPH = re.compile(r"<p[ >]")


def _html() -> str:
    return FIXTURE.read_text(encoding="ascii")


def planted(markup: str = None, *, slugs=SLUGS, titles=TITLES, heading=True) -> str:
    """Each row's two links and its title planted, asserted per row."""
    text = _html() if markup is None else markup
    assert text.count(LINK) == 10, text.count(LINK)
    out, at = [], 0
    for row in range(5):
        for half in range(2):
            i = text.index(LINK, at)
            out.append(text[at:i])
            out.append('href="https://www.linkedin.com/newsletters/%s/"' % slugs[row])
            at = i + len(LINK)
            if half == 1:
                # the title anchor's first paragraph
                p = PARAGRAPH.search(text, at).start()
                close = text.index(">", p) + 1
                assert text[close:close + 3] == "\nx\n", text[close:close + 12]
                out.append(text[at:close] + "\n%s\n" % titles[row])
                at = close + 3
    out.append(text[at:])
    planted_text = "".join(out)
    if heading:
        first = planted_text.index('href="https://www.linkedin.com/newsletters/')
        h2 = planted_text.rindex("<h2", 0, first)
        close = planted_text.index(">", h2) + 1
        assert planted_text[close:close + 3] == "\nx\n"
        planted_text = planted_text[:close] + "\nNewsletters\n" + planted_text[close + 3:]
    return planted_text


def read(markup: str) -> dict:
    return newsletters.subscription_titles(markup)


def titles_of(reading):
    return [r["newsletter"] for r in reading["newsletters"]]


# ---------------------------------------------------------------------------
# 1. The capture, as it stands and planted
# ---------------------------------------------------------------------------


def test_the_capture_draws_ten_links_and_no_record_until_planted():
    reading = read(_html())
    assert reading["newsletters"] == []
    assert reading["heading_seen"] == 0, "the heading word is x on the copy"
    assert reading["denominators"]["anchors_seen"] == 10
    assert reading["denominators"]["anchors_not_in_the_admitted_shape"] == 10


def test_each_planted_row_comes_back_once_as_a_newsletter_record_in_page_order():
    reading = read(planted())
    assert titles_of(reading) == TITLES
    assert [r["drawn_link"] for r in reading["newsletters"]] == [
        "https://www.linkedin.com/newsletters/%s/" % slug for slug in SLUGS]
    for record in reading["newsletters"]:
        assert set(record) == people_data.NEWSLETTER_SHAPE
        assert type(people_data.as_record(record)) is people_data.NewsletterResult
        assert people_data.text_fields(record) == {"newsletter", "drawn_link"}
    denominators = reading["denominators"]
    assert denominators["distinct_links"] == 5 and denominators["returned"] == 5
    assert denominators["titles_matching_slug"] == 5
    assert reading["heading_seen"] == 1


def test_the_author_link_is_never_read():
    markup = planted()
    assert markup.count(AUTHOR) == 3
    i = markup.index(AUTHOR)
    p = PARAGRAPH.search(markup, i).start()
    close = markup.index(">", p) + 1
    assert markup[close:close + 3] == "\nx\n"
    markup = markup[:close] + "\nPlanted Author Person\n" + markup[close + 3:]
    reading = read(markup)
    assert "Planted Author Person" not in repr(reading)
    assert titles_of(reading) == TITLES


def test_a_tracking_query_leaves_only_the_root():
    markup = planted().replace(
        'href="https://www.linkedin.com/newsletters/%s/"' % SLUGS[0],
        'href="https://www.linkedin.com/newsletters/%s/?trk=planted#x"' % SLUGS[0])
    assert read(markup)["newsletters"][0]["drawn_link"] == (
        "https://www.linkedin.com/newsletters/%s/" % SLUGS[0])


# ---------------------------------------------------------------------------
# 2. Each skip, by its closed reason, and the shape the boundary admits
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("slug", [
    "synthetic-letter-1",                       # no id
    "synthetic-letter-1-744444444444444401",    # an 18-digit id
    "Synthetic-Letter-1-7444444444444444401",   # upper case
    "-synthetic-7444444444444444401",           # a leading hyphen
    "planted.dotted-7222222222222222222",       # a dot
])
def test_a_link_not_in_the_admitted_shape_is_counted_and_not_read(slug):
    slugs = [slug] + SLUGS[1:]
    reading = read(planted(slugs=slugs))
    assert reading["denominators"]["anchors_not_in_the_admitted_shape"] == 2
    assert len(reading["newsletters"]) == 4


def test_a_row_whose_links_hold_no_paragraph_is_skipped():
    """Every paragraph in row 2's title anchor turned into a span: the row
    draws its links and no title, so it is skipped, never read off the
    illustration."""
    markup = planted()
    link = 'href="https://www.linkedin.com/newsletters/%s/"' % SLUGS[1]
    start = markup.index(link, markup.index(link) + 5)
    end = markup.index("</a>", start)
    anchor = markup[start:end]
    assert len(PARAGRAPH.findall(anchor)) == 2
    anchor = PARAGRAPH.sub(lambda m: "<span" + m.group(0)[2:], anchor).replace("</p>", "</span>")
    markup = markup[:start] + anchor + markup[end:]
    reading = read(markup)
    assert reading["denominators"]["skipped"]["no_title"] == 1
    assert "Synthetic Letter 2" not in titles_of(reading)


def test_an_empty_title_is_skipped():
    titles = list(TITLES)
    titles[2] = " "
    assert read(planted(titles=titles))["denominators"]["skipped"]["empty_title"] == 1


def test_the_cap_is_counted(monkeypatch):
    monkeypatch.setattr(newsletters, "MAX_TITLES", 2)
    reading = read(planted())
    assert len(reading["newsletters"]) == 2
    assert reading["denominators"]["skipped"]["beyond_the_cap"] == 3


@pytest.mark.parametrize("markup", [None, 7, "", "<a href=", "<p"])
def test_unreadable_markup_never_raises(markup):
    assert read(markup)["newsletters"] == []


def test_every_skip_reason_is_a_closed_literal():
    assert tuple(read(planted())["denominators"]["skipped"]) == newsletters.TITLE_SKIP_REASONS


def test_the_record_refuses_a_link_the_boundary_would_not_admit():
    with pytest.raises(ValueError):
        people_data.NewsletterResult(title="Synthetic Letter 1", drawn_link="https://www.linkedin.com/in/x/")
    assert people_data.NewsletterResult.from_page(title="Synthetic Letter 1", href="/newsletters/x/") is None


# ---------------------------------------------------------------------------
# 3. At the tool: the count tool's badge gate, and records only, even refusing
# ---------------------------------------------------------------------------

FEED = "https://www.linkedin.com/feed/"
READ = {"pending": 3, "state": "read"}
UNREAD = {"pending": None, "state": "unreadable"}


@pytest.fixture
def badge(monkeypatch):
    """The badge's shaped readings, in call order. The reader under them is a
    stub: what is tested is the gate's decision, never the badge parse."""
    async def fake_read(page):
        return {}

    monkeypatch.setattr(dom, "read_invitation_badge", fake_read)

    def install(*states):
        queue = [dict(state) for state in states]
        monkeypatch.setattr(shape, "invitation_badge", lambda reading: queue.pop(0))

    return install


async def test_the_tool_returns_the_titles_through_the_badge_gate(drive, badge):
    badge(READ, READ)
    page = _MarkupPage(evaluate_result=[], html=planted())
    navigations = drive(page)
    result = await linkedin_newsletter_titles()
    assert result["ok"] is True, result
    assert titles_of(result) == TITLES
    assert navigations == [FEED, newsletters.SUBSCRIPTIONS_URL]
    assert result["pages_loaded"] == 2 and result["pending_invitations"] == 3
    assert page.content_calls == 1, "one snapshot of the newsletters page"


@pytest.mark.parametrize(
    "states, reason, loads",
    [
        ((UNREAD,), "badge_unreadable_before", 1),
        ((READ, UNREAD), "badge_unreadable_after", 2),
        ((READ, {"pending": 4, "state": "read"}), "badge_moved", 2),
    ],
)
async def test_the_badge_gate_refuses_and_its_refusal_holds_no_page_string(
    drive, badge, states, reason, loads
):
    badge(*states)
    page = _MarkupPage(evaluate_result=[], html=planted())
    navigations = drive(page)
    result = await linkedin_newsletter_titles()
    assert result["ok"] is False and result["refused"] == reason
    assert result["pages_loaded"] == loads and len(navigations) == loads
    assert "newsletters" not in result
    assert page.content_calls == 0, "nothing is read past a refusal"
    assert "Synthetic Letter" not in repr(result)
    for value in result.values():
        assert value is None or isinstance(value, (bool, int)) or value in (reason, result["why"])
