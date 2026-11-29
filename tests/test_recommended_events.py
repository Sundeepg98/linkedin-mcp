"""The events LinkedIn RECOMMENDS on his events home, as Event records (lane build32, census N 180).

THE MARKUP IS THE 2026-09-20 CAPTURE'S OWN: ``tests/fixtures/rc/events_home.html``,
the tracked copy of the raw capture of ``/events/`` that ``events.py`` was
measured on (its own section, empty; a promoted section of 3 cards; the
recommendations, 15), written by ``scripts/_build_rc_skeletons.py`` through
the live harness's ``skeleton_of`` and ``tracked_copy``. Every text is ``x``
and every event link ``/events/x/``, so each test PLANTS the section headings
and each card's id and title by asserted edits first, and the count follows
the plant.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from linkedin_server import people_data, recommendation_cards as cards
from linkedin_server.server import linkedin_recommended_events
from tests.test_job_search_route import _MarkupPage
from tests.test_tools import drive  # noqa: F401 - drive is used by injection

REPO = Path(__file__).resolve().parent.parent
FIXTURE = REPO / "tests" / "fixtures" / "rc" / "events_home.html"
CARD = '<section class="artdeco-card events-components-shared-discovery-card'
HEADING = '<h2 class="t-sans t-20 t-bold ml2 pb3">\nx\n'
CARD_LINK = 'href="/events/x/"'
CARD_TITLE = 't-black t-bold">\nx\n'
HEADINGS = ["Your events", "Premium events", "Recommended for you"]
IDS = ["71000000%02d" % n for n in range(1, 19)]
TITLES = ["Recommended Event %02d" % n for n in range(1, 19)]


def _html() -> str:
    return FIXTURE.read_text(encoding="ascii")


def with_headings(markup: str, headings=HEADINGS) -> str:
    assert markup.count(HEADING) == 3, markup.count(HEADING)
    for heading in headings:
        markup = markup.replace(HEADING, '<h2 class="t-sans t-20 t-bold ml2 pb3">\n%s\n' % heading, 1)
    return markup


def planted(markup: str = None, *, ids=IDS, titles=TITLES, headings=HEADINGS) -> str:
    parts = (_html() if markup is None else markup).split(CARD)
    assert len(parts) == 19, len(parts)
    out = [parts[0]]
    for part, digits, title in zip(parts[1:], ids, titles):
        assert part.count(CARD_LINK) == 3 and part.count(CARD_TITLE) == 1, (part.count(CARD_LINK), part.count(CARD_TITLE))
        part = part.replace(CARD_LINK, 'href="/events/%s/"' % digits)
        part = part.replace(CARD_TITLE, 't-black t-bold">\n%s\n' % title)
        out.append(part)
    return with_headings(CARD.join(out), headings)


def read(markup: str) -> dict:
    return cards.recommended_events(markup)


def titles_of(records):
    return [r["title"] for r in records]


# ---------------------------------------------------------------------------
# 1. The capture, as it stands and planted
# ---------------------------------------------------------------------------


def test_the_capture_draws_three_sections_and_eighteen_cards_and_no_record_until_planted():
    reading = read(with_headings(_html()))
    assert reading["sections_drawn"] == 3
    assert reading["own_sections_not_read"] == 1
    assert reading["promoted"] == [] and reading["recommended"] == []
    assert reading["denominators"]["cards_seen"] == 18
    assert reading["denominators"]["skipped"]["no_single_event_link"] == 18


def test_each_planted_card_comes_back_under_its_section_in_page_order():
    reading = read(planted())
    assert titles_of(reading["promoted"]) == TITLES[:3]
    assert titles_of(reading["recommended"]) == TITLES[3:]
    assert reading["promoted"][0]["link"] == "https://www.linkedin.com/events/%s/" % IDS[0]
    for record in reading["promoted"] + reading["recommended"]:
        assert set(record) == people_data.TITLE_SHAPE
        assert people_data.as_record(record) is not None
    assert reading["denominators"]["returned"] == 18


def test_his_own_section_is_never_read():
    """Plant a card INTO his own (empty) section: it is not returned."""
    markup = planted()
    own_main = '<main class="events-events-card-container__main'
    assert markup.count(own_main) >= 1
    stray = (CARD + '"><a href="/events/7999999999/"><p class="events-components-shared-'
             'discovery-card__event-title">Planted Own Event</p></a></section>')
    markup = markup.replace(own_main, stray + own_main, 1)
    reading = read(markup)
    assert "Planted Own Event" not in repr(reading)
    assert reading["own_sections_not_read"] == 1


def test_an_unnamed_heading_is_read_as_recommendations_not_as_his_own():
    reading = read(planted(headings=["Something else", "Premium events", "Recommended for you"]))
    assert reading["own_sections_not_read"] == 0


# ---------------------------------------------------------------------------
# 2. Each skip, by its closed reason
# ---------------------------------------------------------------------------


def test_a_card_drawing_two_events_is_skipped():
    parts = planted().split(CARD)
    parts[5] = parts[5].replace("</section>", '<a href="/events/7200000001/">y</a></section>', 1)
    reading = read(CARD.join(parts))
    assert reading["denominators"]["skipped"]["no_single_event_link"] == 1
    assert reading["denominators"]["returned"] == 17


def test_a_card_with_two_titles_is_skipped():
    """Found by a mutant that required only some title."""
    parts = planted().split(CARD)
    parts[7] = parts[7].replace(
        "</section>",
        '<p class="events-components-shared-discovery-card__event-title">Second</p></section>', 1)
    reading = read(CARD.join(parts))
    assert reading["denominators"]["skipped"]["no_single_title"] == 1
    assert "Second" not in titles_of(reading["recommended"])


def test_an_event_drawn_twice_is_returned_once():
    ids = list(IDS)
    ids[10] = ids[9]
    reading = read(planted(ids=ids))
    assert reading["denominators"]["skipped"]["duplicate_event"] == 1


def test_an_empty_title_is_skipped():
    titles = list(TITLES)
    titles[4] = " "
    assert read(planted(titles=titles))["denominators"]["skipped"]["empty_title"] == 1


def test_the_cap_is_counted(monkeypatch):
    monkeypatch.setattr(cards, "MAX_EVENTS", 5)
    reading = read(planted())
    assert reading["denominators"]["returned"] == 5
    assert reading["denominators"]["skipped"]["beyond_the_cap"] == 13


def test_an_event_link_carrying_its_title_keeps_only_the_id():
    parts = planted().split(CARD)
    parts[1] = parts[1].replace('href="/events/%s/"' % IDS[0], 'href="/events/a-planted-title-%s/"' % IDS[0])
    reading = read(CARD.join(parts))
    assert reading["promoted"][0]["link"] == "https://www.linkedin.com/events/%s/" % IDS[0]
    assert "planted-title" not in repr(reading)


@pytest.mark.parametrize("markup", [None, 7, "", "<section class=", "<h2"])
def test_unreadable_markup_never_raises(markup):
    reading = read(markup)
    assert reading["promoted"] == [] and reading["recommended"] == []


def test_every_skip_reason_and_section_is_a_closed_literal():
    reading = read(planted())
    assert tuple(reading["denominators"]["skipped"]) == cards.EVENT_SKIP_REASONS
    assert set(cards.EVENT_SECTIONS) <= set(reading)


# ---------------------------------------------------------------------------
# 3. At the tool: one load, nothing pressed
# ---------------------------------------------------------------------------


async def test_the_tool_reads_the_recommendations_in_one_load(drive):
    page = _MarkupPage(evaluate_result=[], html=planted())
    navigations = drive(page)

    result = await linkedin_recommended_events()

    assert result["ok"] is True, result
    assert navigations == ["https://www.linkedin.com/events/"]
    assert result["pages_loaded"] == 1
    assert titles_of(result["recommended"]) == TITLES[3:]


async def test_the_tool_on_an_unreadable_page_reads_no_section(drive):
    page = _MarkupPage(evaluate_result=[], html=None)
    drive(page)
    result = await linkedin_recommended_events()
    assert result["ok"] is True and result["sections_drawn"] == 0
