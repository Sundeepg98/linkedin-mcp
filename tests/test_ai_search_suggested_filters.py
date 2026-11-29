"""The AI job search's SUGGESTED FILTERS, read off its own filter bar (lane build32, census J 16).

``J 16`` is "Suggested filters (adaptive, on AI search)". The AI search
(``/jobs/search-results/``) draws its filters as one bar, LinkedIn's own
``componentkey="JobsSearchFilters"``, and every control in it is named
``Filter by <name>``. Five dropdowns and four or five toggles are the same on
every load; FIVE more toggles change with the query. Those five are the
suggested filters.

MEASURED, by keyed shape over the live lane's preserved skeletons (gitignored,
so it does not ship): LinkedIn's filter names were hashed with each session's
own key and matched, and no label was read.

- On all six AI loads on record (session 11's one, session 12's two,
  session 13's three), the bar draws the same five dropdowns (Date posted,
  Company, Workplace type, Experience level, Employment type).
- It draws the toggles Jobs, Easy Apply, In my network and Verified, plus
  Under 10 applicants on four of the five later loads.
- It draws FIVE toggles that no fixed name matches.
- Session 12's two different queries share one of their five. Session 13's
  three loads of one query share all five.

THE MARKUP IS SESSION 11'S OWN: ``tests/fixtures/ai_search/jobs_search_ai.html``
(lane search-fix26's builder; the five chips' structure kept, each label
written ``Topic 1`` to ``Topic 5``). Every rule below is shown by an ASSERTED
plant into that markup, never by markup written from scratch.
"""
from __future__ import annotations

from pathlib import Path

from linkedin_server import job_search_route as route
from linkedin_server.server import linkedin_search_jobs
from tests.test_job_search_route import _MarkupPage
from tests.test_tools import drive  # noqa: F401 - drive is used by injection

REPO = Path(__file__).resolve().parent.parent
AI_FIXTURE = REPO / "tests" / "fixtures" / "ai_search" / "jobs_search_ai.html"
KEYWORDS = "synthetic role"
AI_LANDING = "https://www.linkedin.com/jobs/search-results/?keywords=synthetic+role"

TOPICS = ["Topic %d" % n for n in range(1, 6)]
#: The fixed filters the capture draws, in the closed list's own order.
FIXED_ON_THE_CAPTURE = [
    "Jobs", "Date posted", "Company", "Easy Apply", "Workplace type",
    "Experience level", "Employment type", "In my network", "Verified",
]


def _html() -> str:
    return AI_FIXTURE.read_text(encoding="ascii")


def plant(markup: str, old: str, new: str, count: int) -> str:
    """An ASSERTED edit: ``old`` must occur exactly ``count`` times."""
    assert markup.count(old) == count, (old, markup.count(old), count)
    return markup.replace(old, new)


def suggested(markup: str) -> dict:
    return route.read_ai_search(markup)["suggested_filters"]


def labels(reading: dict) -> list[str]:
    return [entry["label"] for entry in reading["suggested"]]


# ---------------------------------------------------------------------------
# 1. On the capture
# ---------------------------------------------------------------------------


def test_the_capture_draws_five_suggestions_and_none_is_applied():
    reading = suggested(_html())
    assert reading["drawn"] is True
    assert labels(reading) == TOPICS
    assert [entry["applied"] for entry in reading["suggested"]] == [False] * 5
    assert reading["unparsed"] == 0
    assert reading["other_dropdowns"] == 0


def test_the_bar_is_drawn_twice_and_read_as_one():
    html = _html()
    assert html.count('componentkey="JobsSearchFilters"') == 2
    reading = suggested(html)
    assert reading["bars"] == 2
    assert len(reading["suggested"]) == 5, "the two copies are one bar"


def test_the_fixed_filters_are_literals_of_the_closed_list():
    reading = suggested(_html())
    assert reading["fixed"] == FIXED_ON_THE_CAPTURE
    assert set(reading["fixed"]) <= set(route.AI_SEARCH_FIXED_FILTERS)


def test_every_string_out_is_a_closed_literal_or_a_bar_label():
    reading = suggested(_html())
    strings = set(reading["fixed"]) | set(labels(reading))
    assert strings <= set(route.AI_SEARCH_FIXED_FILTERS) | set(TOPICS)


# ---------------------------------------------------------------------------
# 2. Each rule, shown by a plant into the capture
# ---------------------------------------------------------------------------


def test_an_applied_suggestion_reads_applied():
    html = plant(
        _html(),
        '<input type="checkbox" aria-label="Filter by Topic 2" id="id22" tabindex="0">',
        '<input type="checkbox" aria-label="Filter by Topic 2" id="id22" tabindex="0" checked>',
        count=1,
    )
    reading = suggested(html)
    assert [entry["applied"] for entry in reading["suggested"]] == [False, True, False, False, False]


def test_under_ten_applicants_is_fixed_never_a_suggestion():
    """Measured fixed on four of the five later loads, so it is on the list."""
    html = _html()
    html = plant(html, 'aria-label="Filter by Topic 3"', 'aria-label="Filter by Under 10 applicants"', count=4)
    html = plant(html, "\nTopic 3\n", "\nUnder 10 applicants\n", count=2)
    reading = suggested(html)
    assert labels(reading) == ["Topic 1", "Topic 2", "Topic 4", "Topic 5"]
    assert "Under 10 applicants" in reading["fixed"]


def test_a_dropdown_is_never_a_suggestion():
    html = _html()
    html = plant(html, 'aria-label="Filter by Company"', 'aria-label="Filter by Planted Facet"', count=2)
    html = plant(html, "\nCompany\n<span>", "\nPlanted Facet\n<span>", count=2)
    reading = suggested(html)
    assert labels(reading) == TOPICS
    assert "Planted Facet" not in labels(reading)
    assert reading["other_dropdowns"] == 1, "counted once, though both bars draw it"
    assert "Company" not in reading["fixed"]


def test_a_label_that_disagrees_with_its_name_is_not_read():
    html = plant(_html(), "\nTopic 4\n", "\nTopic Four\n", count=2)
    reading = suggested(html)
    assert labels(reading) == ["Topic 1", "Topic 2", "Topic 3", "Topic 5"]
    assert reading["unparsed"] == 2


def test_a_control_outside_the_bar_is_not_read():
    stray = (
        '<div componentkey="k99" aria-label="Filter by Planted Stray">\n'
        '<input type="checkbox" aria-label="Filter by Planted Stray" id="id99" tabindex="0">\n'
        '<label for="id99">\nPlanted Stray\n</label>\n</div>\n'
    )
    html = plant(_html(), "</body>", stray + "</body>", count=1)
    assert "Planted Stray" not in labels(suggested(html))


def test_a_page_with_no_bar_reads_not_drawn():
    html = plant(_html(), 'componentkey="JobsSearchFilters"', 'componentkey="k98"', count=2)
    reading = suggested(html)
    assert reading == {
        "drawn": False, "bars": 0, "fixed": [], "suggested": [],
        "other_dropdowns": 0, "unparsed": 0,
    }


def test_a_long_label_is_trimmed():
    long_name = "Planted " + "y" * 120
    html = _html()
    html = plant(html, 'aria-label="Filter by Topic 5"', 'aria-label="Filter by %s"' % long_name, count=4)
    html = plant(html, "\nTopic 5\n", "\n%s\n" % long_name, count=2)
    entry = suggested(html)["suggested"][-1]
    assert len(entry["label"]) <= route.SUGGESTION_LABEL_MAX
    assert entry["label"].startswith("Planted ")


# ---------------------------------------------------------------------------
# 3. At the tool: the search's own envelope carries them, at no extra load
# ---------------------------------------------------------------------------


async def test_the_search_returns_the_suggested_filters_in_its_one_load(drive):
    page = _MarkupPage(evaluate_result=[], html=_html())
    page.redirect_to = AI_LANDING
    navigations = drive(page)

    result = await linkedin_search_jobs(keywords=KEYWORDS, limit=25)

    assert "error" not in result, result
    assert result["route"] == route.AI
    assert [entry["label"] for entry in result["suggested_filters"]["suggested"]] == TOPICS
    assert navigations == [AI_LANDING], "the same one load; nothing pressed or re-queried"
    assert "suggested_filters" in result["note"]
