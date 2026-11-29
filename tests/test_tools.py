"""Driving the tools end to end, with no browser and no LinkedIn.

``tests/test_shape.py`` proves the parsers turn card text into rows. This file
proves the TOOLS do: that a page of harvested records comes back as a shaped
envelope, and -- the part that matters more -- that the three ways a read can
go wrong are reported as three DIFFERENT things. A bounce to the signed-out
wall is ``not_authenticated``. A page that rendered nothing readable is
``extraction_failed``. A limit that trimmed the list says so in ``capped``.

An empty list that is really a failure is the specific lie this suite exists
to make impossible, so several tests below assert on the NAVIGATION LOG as
well as on the answer: a tool can return a perfectly plausible envelope
without ever having asked LinkedIn anything, and only the log tells them
apart.

Nothing here launches Chromium. The ``drive`` fixture replaces both halves of
the browser a tool touches -- ``BROWSER.session``, which hands it a page, and
``BROWSER.goto``, which turns a target url into a FINAL url. That final url is
the whole auth story: LinkedIn answers a signed-out request with a redirect,
so a fake that ignored redirects could not express the failure being tested.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, Optional

import pytest

from linkedin_server import browser as browser_module
from linkedin_server import people_data
from linkedin_server import server as server_module
from linkedin_server import shape
from linkedin_server.config import (
    DEFAULT_LIMIT,
    MAX_LIMIT,
    NOTIFICATIONS_DEFAULT_LIMIT,
    NOTIFICATIONS_MAX_LIMIT,
    SEARCH_DEFAULT_LIMIT,
    SEARCH_MAX_LIMIT,
)
from linkedin_server.server import (
    linkedin_draft_applications,
    linkedin_my_applications,
    linkedin_my_profile,
    linkedin_notifications,
    linkedin_followed_companies,
    linkedin_saved_jobs,
    linkedin_search_jobs,
    linkedin_who_viewed_me,
)
from tests.conftest import FakePage


# ---------------------------------------------------------------------------
# The urls each tool is expected to open, written out so that a test asserts
# on a literal rather than on the same f-string the server built.
# ---------------------------------------------------------------------------

ANALYTICS_VIEWS_URL = "https://www.linkedin.com/analytics/profile-views/"
CLASSIC_VIEWS_URL = "https://www.linkedin.com/me/profile-views/"
#: /my-items/saved-jobs/ now redirects here and drops its query string, and the
#: tracker's tabs are client-side radios with no urls of their own -- ?stage=
#: is the only address a given list has.
APPLIED_URL = "https://www.linkedin.com/jobs-tracker/?stage=applied"
SAVED_URL = "https://www.linkedin.com/jobs-tracker/?stage=saved"
#: The tab LinkedIn LABELS "In Progress" is ADDRESSED as ``?stage=draft``. The
#: token is LinkedIn's own: ``tests/fixtures/jobs_tracker_row.html`` carries
#: href=".../jobs-tracker/?stage=draft" straight out of LinkedIn's markup, and
#: it is TRACKED, so the evidence for that word is in the repo rather than in
#: somebody's memory of a probe. ``?stage=in_progress`` renders no <main> at
#: all, so the word on the tab is the one guess that does not work.
DRAFT_URL = "https://www.linkedin.com/jobs-tracker/?stage=draft"

#: The tracker's tab strip, as ``page.inner_text("main")`` returns it. The
#: counts are what let an empty list be told apart from a failed read, so a
#: test about emptiness sets this and a test about rows mostly need not.
TRACKER_TABS = "\n".join(
    [
        "Job tracker",
        "Saved " + chr(0xB7) + " 3",
        "In Progress " + chr(0xB7) + " 1",
        "Applied " + chr(0xB7) + " 2",
        "Interview " + chr(0xB7) + " 0",
        "Archived",
        "Date posted",
    ]
)
TRACKER_ALL_EMPTY = "\n".join(
    [
        "Job tracker",
        "Saved " + chr(0xB7) + " 0",
        "In Progress " + chr(0xB7) + " 1",
        "Applied " + chr(0xB7) + " 0",
        "Interview " + chr(0xB7) + " 0",
        "Archived",
        "Date posted",
        "No jobs here",
    ]
)
#: The SAME strip, as it renders on ``?stage=draft``: the In Progress tab is
#: RELABELLED "Draft". Measured 2026-08-26 across four captures, two of them
#: tracked: ``jobs_tracker_row.html`` reads "Draft <dot> 1" and contains "In
#: Progress" nowhere, while ``jobs_tracker_empty.html`` reads "In Progress
#: <dot> 1" and contains "Draft" nowhere. The two untracked stage probes agree
#: -- the draft one says "Draft", the saved one says "In Progress".
#:
#: THAT RELABEL IS LOAD-BEARING, not a curiosity, and it is the reason this
#: constant exists rather than reusing TRACKER_TABS. ``_read_tracker`` looks
#: the count up by the STAGE it was handed; ``shape.parse_tracker_tabs`` keys
#: the strip by the LABEL it read. For saved and applied those two words are
#: the same word and nothing notices the difference. For this stage they are
#: not, and the ONLY reason ``tab_counts["draft"]`` resolves is that LinkedIn
#: renames the tab on the url the tool actually opens. If that ever stops, the
#: count comes back None and a genuinely empty draft list turns into a
#: permanent ExtractionFailedError -- which is asserted below rather than left
#: as a coincidence nobody wrote down.
DRAFT_TABS = "\n".join(
    [
        "Job tracker",
        "Saved " + chr(0xB7) + " 3",
        "Draft " + chr(0xB7) + " 1",
        "Applied " + chr(0xB7) + " 2",
        "Interview " + chr(0xB7) + " 0",
        "Archived",
        "Date posted",
    ]
)
DRAFT_TABS_EMPTY = "\n".join(
    [
        "Job tracker",
        "Saved " + chr(0xB7) + " 3",
        "Draft " + chr(0xB7) + " 0",
        "Applied " + chr(0xB7) + " 2",
        "Interview " + chr(0xB7) + " 0",
        "Archived",
        "Date posted",
        # The stage-selected wording, not the default tab's "No jobs here".
        "No matches",
    ]
)
NOTIFICATIONS_URL = "https://www.linkedin.com/notifications/"
PROFILE_ME_URL = "https://www.linkedin.com/in/me/"
PROFILE_RESOLVED_URL = "https://www.linkedin.com/in/alex-r/"
#: THE `/in/me` SPELLING, AND THE CHANGE IS THE POINT OF THE ASSERTION.
#:
#: This was `/in/alex-r/details/skills/` -- built from the slug the profile
#: read had just parsed out of a LANDED URL. That is the derived-navigation
#: class `tests/test_navigation_is_never_derived.py` exists for, and it found
#: this site in shipped code rather than in a probe.
#:
#: The fix was measured before it was made: `scripts/_probe_self_details_url.py`
#: ran live on 2026-09-03 and `/in/me/details/skills/` is served, returning 20
#: skill cards through the same harvest with the same arguments.
#:
#: KEEPING THE SLUG IN `PROFILE_RESOLVED_URL` IS DELIBERATE. The profile read
#: still LANDS on a member path and still reports the slug as
#: `public_identifier` -- reading a landed url was never the defect. Navigating
#: to one was. So the fixture keeps the redirect and changes only the address
#: this tool AIMS AT, which is exactly the distinction the rule draws.
SKILLS_URL = "https://www.linkedin.com/in/me/details/skills/"
AUTHWALL_URL = "https://www.linkedin.com/login?session_redirect=%2Ffeed"


# ---------------------------------------------------------------------------
# Fakes that conftest does not have to carry
# ---------------------------------------------------------------------------


class ScriptedPage(FakePage):
    """A FakePage with a per-call ``evaluate`` queue and per-url redirects.

    Two tools load two pages in one call -- ``linkedin_who_viewed_me`` when it
    falls back, and ``linkedin_my_profile`` when it fetches skills -- so the
    single ``evaluate_result`` in conftest cannot express them: the whole point
    of the fallback is that the two page loads answer DIFFERENTLY.

    ``redirect_map`` is here for the same reason. ``/in/me/`` really does
    redirect to the signed-in member's slug, and the server needs that slug to
    build the skills url, so a fake that returned the requested url unchanged
    would leave the second page load untestable.
    """

    def __init__(
        self,
        *,
        evaluate_queue: Optional[list] = None,
        redirect_map: Optional[dict] = None,
        **kwargs: Any,
    ):
        super().__init__(**kwargs)
        self._queue = list(evaluate_queue or [])
        self.redirect_map = dict(redirect_map or {})
        #: True once the queue ran dry, which means the tool evaluated more
        #: times than the test expected. Recorded rather than raised: the
        #: harvesters wrap every exception out of evaluate() into
        #: ExtractionFailedError, so a raise here would come back disguised as
        #: a server failure and blame the wrong file.
        self.evaluate_overrun = False

    async def goto(self, url: str, **kwargs: Any) -> None:
        self.gotos.append(url)
        self.url = self.redirect_map.get(url, self.redirect_to or url)

    async def evaluate(self, script: str, arg: Any = None) -> Any:
        self.evaluations.append((script, arg))
        if not self._queue:
            self.evaluate_overrun = True
            return []
        item = self._queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


@pytest.fixture
def drive(monkeypatch):
    """Point BROWSER at a FakePage instead of at Chromium.

    Returns a callable: hand it the page, get back the list that will hold
    every url the tool navigates to, in order.
    """
    navigations: list[str] = []

    def install(page: FakePage) -> list[str]:
        @asynccontextmanager
        async def fake_session():
            yield page

        async def fake_goto(target_page, url, **kwargs):
            navigations.append(url)
            await target_page.goto(url)
            return target_page.url

        monkeypatch.setattr(browser_module.BROWSER, "session", fake_session)
        monkeypatch.setattr(browser_module.BROWSER, "goto", fake_goto)
        return navigations

    return install


@pytest.fixture(autouse=True)
def _classic_route_serving_again(monkeypatch):
    """THE REOPENER'S WORLD (lane jobs7, 2026-11-27). Since the orchestrator's
    REFUSE-BEFORE-LOAD-ON-A-RETIRED-ROUTE, the classic route is measured
    retired and a search setting an argument the AI route refuses is refused
    before any load. The tests in this file exercise the CLASSIC composition
    and its reads, which run again only once a capture shows the classic route
    serving -- the ruling's reopener -- so they run with it marked serving.
    The shipped refusal is tested in
    ``tests/test_the_ai_search_is_the_search_route.py``."""
    from linkedin_server import job_search_route as _route

    monkeypatch.setattr(_route, "CLASSIC_ROUTE_RETIRED", False)


async def _call(tool, **kwargs):
    """Call a tool, supplying the one argument search cannot do without."""
    if tool is linkedin_search_jobs:
        kwargs.setdefault("keywords", "node.js engineer")
    return await tool(**kwargs)


# ---------------------------------------------------------------------------
# Card fixtures.
#
# Every text below is shaped like real LinkedIn innerText, duplicated lines
# included: LinkedIn renders most labels twice, once visually and once in a
# screen-reader span, and a fixture without the echo would be testing a page
# that does not exist.
# ---------------------------------------------------------------------------

PERSON_CARD = {
    "href": "/in/priya-raman-123/?miniProfileUrn=urn%3Ali%3Afsd_profile%3AACoAAA",
    "text": (
        "Priya Raman\n"
        "Priya Raman\n"
        "Engineering Manager at Razorpay | Hiring backend engineers\n"
        "Riverton, Fairhaven, United States\n"
        "2 days ago"
    ),
}

ANONYMOUS_PERSON_CARD = {
    "href": "/in/ACoAAB7hidden/",
    "text": (
        "LinkedIn Member\n"
        "LinkedIn Member\n"
        "Someone at a staffing and recruiting company\n"
        "1 week ago"
    ),
}

APPLIED_CARD = {
    "href": "/jobs/view/senior-backend-engineer-at-razorpay-4123456789?refId=xY",
    "text": (
        "Senior Backend Engineer\n"
        "Senior Backend Engineer\n"
        "Razorpay\n"
        "Riverton, Fairhaven, United States (Hybrid)\n"
        "Applied 3 days ago"
    ),
}

SAVED_CARD = {
    "href": "/jobs/view/staff-software-engineer-at-zeta-4098765432?refId=Qp",
    "text": (
        "Staff Software Engineer\n"
        "Staff Software Engineer\n"
        "Zeta\n"
        "Riverton, Fairhaven, United States (Remote)\n"
        "Easy Apply\n"
        "2 weeks ago"
    ),
}

#: A row on the In Progress tab. Synthetic, like every card above it -- what
#: is measured about this surface is the URL TOKEN and the TAB RELABEL, and
#: neither is a property of a card.
DRAFT_CARD = {
    "href": "/jobs/view/platform-engineer-at-acme-4155555555?refId=Dr",
    "text": (
        "Platform Engineer\n"
        "Platform Engineer\n"
        "Acme Corp\n"
        "Riverton, Fairhaven, United States (Remote)\n"
        "3 days ago"
    ),
}

SEARCH_CARD = {
    "href": "/jobs/view/senior-node-js-developer-at-postman-4111222333",
    "text": (
        "Senior Node.js Developer\n"
        "Senior Node.js Developer\n"
        "Postman\n"
        "Riverton, Fairhaven, United States (Remote)\n"
        "Promoted\n"
        "Easy Apply"
    ),
}

NOTIFICATION_CARD = {
    "href": "/jobs/view/senior-backend-engineer-at-razorpay-4123456789/?refId=nT",
    "text": (
        "Razorpay\n"
        "Razorpay\n"
        "Your application was viewed by Razorpay\n"
        "2 hours ago"
    ),
    "selector": "article.nt-card",
}

#: A notification whose body carries its own timestamp INLINE. Dropping that
#: whole line to avoid repeating the time would throw the notification away,
#: which is the distinction shape.is_timestamp_line exists to draw.
NOTIFICATION_CARD_INLINE_TIME = {
    "href": "",
    "text": (
        "Your application to Zeta was viewed today\n"
        "Your application to Zeta was viewed today\n"
        "5 hours ago"
    ),
    "selector": "article.nt-card",
}

#: A card holding nothing but interface chrome. Harvested, unparseable, and so
#: countable -- it has to show up as a dropped row, not as a blank result row.
CHROME_ONLY_CARD = {
    "href": "/jobs/view/ghost-role-at-nowhere-4000111222",
    "text": "Easy Apply\nPromoted\nSave",
}


def saved_job_card(n: int) -> dict:
    """One more saved-job card, distinct from its neighbours."""
    job_id = 4100000000 + n
    title = f"Backend Engineer {n}"
    return {
        "href": f"/jobs/view/backend-engineer-{n}-at-acme-{job_id}?refId=r{n}",
        "text": "\n".join(
            [
                title,
                title,
                "Acme Corp",
                "Riverton, Fairhaven, United States (Remote)",
                "2 weeks ago",
            ]
        ),
    }


#: The profile page as ``READ_PROFILE_JS`` now returns it: a list of sections,
#: each a heading plus its own lines. There is no ``name`` field to read any
#: more, because the page carries no h1 and no section ids -- see that script's
#: note. The topcard lines are in the order LinkedIn draws them, PRONOUNS AND
#: ALL, because the pronoun line sits exactly where a headline would and is the
#: reason the headline is chosen by what a line is rather than where it sits.
PROFILE_FIELDS = {
    "url": PROFILE_RESOLVED_URL,
    "title": "Alex R | LinkedIn",
    "has_main": True,
    "sections": [
        {
            "heading": "Alex R",
            "lines": [
                "Alex R",
                "He/Him",
                "Senior Node.js Engineer | TypeScript | AWS",
                "Riverton, Fairhaven, United States",
                chr(0xB7),
                "Contact info",
                "Indian Institute of Information Technology",
                "268 connections",
                "Open to",
                "Add section",
            ],
            "images": 1,
        },
        {
            "heading": "Analytics",
            "lines": ["Analytics", "Private to you", "27 profile views"],
            "images": 0,
        },
        {
            "heading": "About",
            "lines": [
                "About",
                "I build backend services in Node.js and TypeScript.",
            ],
            "images": 0,
        },
        {"heading": "Featured", "lines": ["Featured", "Link"], "images": 0},
    ],
}

#: The skills page, as the LINK-anchored harvest now returns it. Each entry is
#: keyed on the inline edit affordance LinkedIn hangs off every skill, which is
#: the only per-skill key the page has. The old selector, ``main ul li``, found
#: the three filter pills and this tool reported them as his skills.
SKILL_CARDS = [
    {
        "href": "/in/alex-r/details/skills/edit/forms/11/",
        "text": "Node.js\nNode.js\n15 endorsements",
    },
    {
        "href": "/in/alex-r/details/skills/edit/forms/12/",
        "text": "TypeScript\nTypeScript\nEndorsed by 3 colleagues",
    },
    {
        "href": "/in/alex-r/details/skills/edit/forms/13/",
        "text": "PostgreSQL\nPostgreSQL",
    },
    # The same skill again: the skills page repeats entries across its
    # sections, and a repeat must not become a second row.
    {
        "href": "/in/alex-r/details/skills/edit/forms/14/",
        "text": "Node.js\nNode.js\n15 endorsements",
    },
    # A structural entry holding no text at all.
    {"href": "/in/alex-r/details/skills/edit/forms/15/", "text": "   \n  "},
    {"href": "/in/alex-r/details/skills/edit/forms/16/", "text": "AWS\nAWS"},
    {"href": "/in/alex-r/details/skills/edit/forms/17/", "text": "Docker\nDocker"},
    {"href": "/in/alex-r/details/skills/edit/forms/18/", "text": "Redis\nRedis"},
]


# ---------------------------------------------------------------------------
# 1. Happy path, per list tool
# ---------------------------------------------------------------------------


async def test_profile_views_carry_name_headline_and_when_it_happened(drive):
    page = FakePage(evaluate_result=[PERSON_CARD])
    navigations = drive(page)

    result = await linkedin_who_viewed_me(limit=25)

    assert result["results"] == [
        {
            "person": {
                "name": "Priya Raman",
                "headline": "Engineering Manager at Razorpay | Hiring backend engineers",
                "link": "https://www.linkedin.com/in/priya-raman-123/",
                "degree": None,
                "untrusted_third_party_text": people_data.UNTRUSTED_NOTE,
            },
            "viewed": "2 days ago",
            "anonymous": False,
            # ADDED 2026-09-03 WITH THE MEMBER-ID READ, and None is the
            # RIGHT answer on this page rather than a missing one: the fake
            # draws no Message button, and a row with no button has no id.
            # Asserted as part of the whole-row equality on purpose -- the
            # row shape is what a caller receives, so a new key appearing in
            # it is a change to this tool's output and should have to be
            # written down here.
            "recipient_id": None,
        }
    ]
    assert navigations == [ANALYTICS_VIEWS_URL]
    assert result["source_url"] == ANALYTICS_VIEWS_URL


async def test_an_anonymous_viewer_is_flagged_and_given_no_link(drive):
    """LinkedIn shows private-mode viewers as anonymous rows. So does this."""
    page = FakePage(evaluate_result=[PERSON_CARD, ANONYMOUS_PERSON_CARD])
    drive(page)

    result = await linkedin_who_viewed_me()

    hidden = result["results"][1]
    assert hidden["anonymous"] is True
    assert hidden["person"]["name"] == "LinkedIn Member"
    assert hidden["viewed"] == "1 week ago"
    assert hidden["person"]["link"] is None, "an anonymous viewer must not get a link"
    assert result["results"][0]["anonymous"] is False


async def test_applied_jobs_carry_the_status_linkedin_displays(drive):
    page = FakePage(evaluate_result=[APPLIED_CARD])
    navigations = drive(page)

    result = await linkedin_my_applications(limit=25)

    assert result["results"] == [
        {
            "title": "Senior Backend Engineer",
            "company": "Razorpay",
            "location": "Riverton, Fairhaven, United States (Hybrid)",
            "status": "applied",
            "when": "3 days ago",
            "job_id": "4123456789",
            "url": "https://www.linkedin.com/jobs/view/4123456789",
        }
    ]
    assert navigations == [APPLIED_URL]


async def test_saved_jobs_have_no_status_and_keep_title_company_location(drive):
    page = FakePage(evaluate_result=[SAVED_CARD])
    navigations = drive(page)

    result = await linkedin_saved_jobs(limit=25)

    row = result["results"][0]
    assert row["title"] == "Staff Software Engineer"
    assert row["company"] == "Zeta"
    assert row["location"] == "Riverton, Fairhaven, United States (Remote)"
    assert row["when"] == "2 weeks ago"
    assert row["job_id"] == "4098765432"
    assert "status" not in row, "a saved job was never applied to"
    assert navigations == [SAVED_URL]


# ---------------------------------------------------------------------------
# 1b. The tracker's two kinds of zero
# ---------------------------------------------------------------------------
#
# Both lists were genuinely EMPTY when this surface was first read live
# (Saved 0, Applied 0), so "rows came back" cannot be the success signal here.
# What can be checked is that the two zeros are told apart, and these are the
# tests that check it.


async def test_a_corroborated_empty_list_is_a_result_not_an_error(drive):
    """Nothing saved, and LinkedIn's own tab agrees. That is an answer."""
    page = FakePage(evaluate_result=[])
    page.inner_text_result = TRACKER_ALL_EMPTY
    navigations = drive(page)

    result = await linkedin_saved_jobs(limit=25)

    assert "error" not in result, result
    assert result["results"] == []
    assert result["count"] == 0
    assert result["empty"] is True
    assert result["linkedin_count"] == 0
    assert result["empty_state"] == "No jobs here"
    assert result["tab"] == "Saved"
    assert result["tab_counts"]["in_progress"] == 1
    assert "not a failed read" in result["note"]
    assert navigations == [SAVED_URL]
    assert page.inner_text_calls == ["main"], "the tab strip has to be read"


async def test_an_uncorroborated_empty_list_is_still_an_error(drive):
    """LinkedIn says two. Nothing parsed. Reporting [] would be the lie."""
    page = FakePage(evaluate_result=[])
    page.inner_text_result = TRACKER_TABS
    drive(page)

    result = await linkedin_my_applications(limit=25)

    assert result["error"] == "extraction_failed", result
    assert "Applied tab says 2" in result["message"]
    assert "results" not in result
    assert "count" not in result


async def test_followed_companies_reports_a_failed_read_as_a_failure(drive):
    """THE SAME RULE ON A SECOND SURFACE, and the half the first cut got wrong.

    The first version of this tool raised when LinkedIn's heading said a
    positive number and no row parsed -- and returned a cheerful empty list
    when the page drew NOTHING AT ALL, no rows and no heading either. That is
    the more likely failure of the two, because a page that never rendered has
    no count left to contradict. An empty list there is indistinguishable from
    him following nobody, which is the exact confusion `_read_tracker` exists
    to prevent one surface over.
    """
    page = FakePage(evaluate_result=[])
    page.inner_text_result = ""
    drive(page)

    result = await linkedin_followed_companies()

    assert result["error"] == "extraction_failed", result
    assert "NOR its own" in result["message"]
    assert "pages" not in result


async def test_followed_companies_reports_a_corroborated_zero_as_an_answer(drive):
    """THE CONTROL. Without it the refusal above passes on a tool that has
    simply lost the ability to return an empty list at all -- and following
    nobody is a real state, not an error."""
    page = FakePage(evaluate_result=[])
    page.inner_text_result = "Manage Pages 0 Pages"
    drive(page)

    result = await linkedin_followed_companies(company="Ashgrove Systems")

    assert "error" not in result, result
    assert result["pages"] == []
    assert result["rendered"] == 0
    assert result["total_followed"] == 0
    # A zero LinkedIn itself STATES is a complete list, so a question about any
    # Page can now be answered "no" rather than "unknown". This is the only
    # shape of empty result in which that is true, which is why the two tests
    # around it are worth having separately.
    assert result["complete"] is True
    assert result["follow_state"]["state"] == "not_following"
    assert "why_incomplete" not in result


async def test_followed_companies_says_unknown_not_no_off_a_partial_list(drive):
    """The partial-list hazard, at the TOOL boundary rather than the parser's.

    LinkedIn renders twenty rows under a heading saying 58. Asking about a Page
    that is not among the twenty must come back `unknown`: he may well follow
    them, on a row this read was never shown.
    """
    page = FakePage(evaluate_result=[])
    page.inner_text_result = "Manage Pages 58 Pages"
    drive(page)

    # No rows parse off a FakePage, so this exercises the strictest case: a
    # heading that says 58 with nothing under it is a FAILED read, not a "no".
    result = await linkedin_followed_companies(company="Ashgrove Systems")

    assert result["error"] == "extraction_failed", result
    assert "58 Pages" in result["message"] or "58" in result["message"]


async def test_an_empty_list_with_no_readable_tab_strip_is_an_error(drive):
    """No count to corroborate with, so the zero cannot be believed."""
    page = FakePage(evaluate_result=[])
    page.inner_text_result = ""
    drive(page)

    result = await linkedin_saved_jobs(limit=25)

    assert result["error"] == "extraction_failed", result
    assert "count could not be read" in result["message"]


async def test_rows_are_reported_alongside_linkedins_own_count(drive):
    page = FakePage(evaluate_result=[SAVED_CARD])
    page.inner_text_result = TRACKER_TABS
    drive(page)

    result = await linkedin_saved_jobs(limit=25)

    assert result["empty"] is False
    assert result["count"] == 1
    assert result["linkedin_count"] == 3
    assert result["tab_counts"] == {
        "saved": 3,
        "in_progress": 1,
        "applied": 2,
        "interview": 0,
    }
    # One page load, no scrolling: the shortfall is explained, not hidden.
    assert "does not scroll" in result["note"]


async def test_a_full_read_is_not_annotated_with_a_shortfall(drive):
    """The shortfall note, shown NOT firing. A note that always fires is noise."""
    page = FakePage(evaluate_result=[saved_job_card(n) for n in range(3)])
    page.inner_text_result = TRACKER_TABS
    drive(page)

    result = await linkedin_saved_jobs(limit=25)

    assert result["count"] == 3
    assert result["linkedin_count"] == 3
    assert "note" not in result


async def test_more_rows_than_linkedin_counts_is_flagged_as_a_disagreement(drive):
    """The mirror of the empty case, and the same symptom.

    The reconciliation was one-sided at first: it raised on too FEW rows and
    said nothing about too many. But a walk that overshoots its row does not
    return nothing -- it returns page furniture wearing a job's shape, which is
    exactly how this surface broke. Five rows where LinkedIn counts two is that
    symptom.
    """
    page = FakePage(evaluate_result=[saved_job_card(n) for n in range(5)])
    page.inner_text_result = TRACKER_TABS.replace(
        "Saved " + chr(0xB7) + " 3", "Saved " + chr(0xB7) + " 2"
    )
    drive(page)

    result = await linkedin_saved_jobs(limit=25)

    assert result["count"] == 5
    assert result["linkedin_count"] == 2
    assert "DISAGREEMENT" in result["note"]
    assert "with suspicion" in result["note"]


async def test_a_search_result_is_shaped_like_the_other_job_rows(drive):
    page = FakePage(evaluate_result=[SEARCH_CARD])
    # Since lane jobs7 a keyword search asks for the AI address; this page is
    # LinkedIn serving its classic one there, read by the classic reader.
    page.redirect_to = "https://www.linkedin.com/jobs/search/?keywords=node.js+engineer"
    navigations = drive(page)

    result = await linkedin_search_jobs(keywords="node.js engineer", limit=25)

    assert result["results"] == [
        {
            "title": "Senior Node.js Developer",
            "company": "Postman",
            "location": "Riverton, Fairhaven, United States (Remote)",
            "job_id": "4111222333",
            "url": "https://www.linkedin.com/jobs/view/4111222333",
        }
    ]
    assert navigations == [
        "https://www.linkedin.com/jobs/search-results/?keywords=node.js+engineer"
    ]


async def test_a_notification_keeps_a_body_that_contains_its_own_timestamp(drive):
    page = FakePage(evaluate_result=[NOTIFICATION_CARD, NOTIFICATION_CARD_INLINE_TIME])
    navigations = drive(page)

    result = await linkedin_notifications(limit=20)

    assert result["results"][0] == {
        "text": "Razorpay Your application was viewed by Razorpay",
        "when": "2 hours ago",
        "link": (
            "https://www.linkedin.com/jobs/view/"
            "senior-backend-engineer-at-razorpay-4123456789/"
        ),
    }
    inline = result["results"][1]
    # The line that IS the timestamp is dropped; the line that merely contains
    # one is kept whole. find_time_ago returns the first relative time it sees
    # scanning top down, which here is the inline "today".
    assert inline["text"] == "Your application to Zeta was viewed today"
    assert inline["when"] == "today"
    assert "link" not in inline, "a notification with no anchor gets no link"
    assert navigations == [NOTIFICATIONS_URL]


async def test_the_envelope_reports_every_honesty_field(drive):
    """count, page_had, capped, limit, pages_loaded, source_url, results."""
    page = FakePage(evaluate_result=[SAVED_CARD])
    drive(page)

    result = await linkedin_saved_jobs(limit=25)

    assert result["count"] == 1
    assert result["page_had"] == 1
    assert result["capped"] is False
    assert result["limit"] == 25
    assert result["pages_loaded"] == 1
    assert result["source_url"] == SAVED_URL
    assert len(result["results"]) == 1
    assert "unparsed_rows" not in result, "nothing was dropped, so say nothing"
    assert "error" not in result


async def test_cards_that_could_not_be_parsed_are_counted_not_hidden(drive):
    page = FakePage(evaluate_result=[SAVED_CARD, CHROME_ONLY_CARD, saved_job_card(7)])
    drive(page)

    result = await linkedin_saved_jobs(limit=25)

    assert result["count"] == 2
    assert result["unparsed_rows"] == 1
    # page_had counts the CARDS the page held (3), not just the ones that
    # parsed (2). Counting only the parsed ones would let a full page report
    # capped: false and read as "you have reached the end of the list".
    assert result["page_had"] == 3


# ---------------------------------------------------------------------------
# 1c. The third stage, and the word it is addressed by
# ---------------------------------------------------------------------------
#
# The tracker's In Progress list had no tool until 2026-08-26 and could not
# have had one: the navigation allowlist enumerated ``saved`` and ``applied``,
# so any url for a third stage was refused before Chromium saw it. What made
# the third stage awkward is not the allowlist, it is that this tab is the one
# place on the surface where LinkedIn's LABEL and LinkedIn's TOKEN are
# different words -- "In Progress" against ``?stage=draft`` -- and every layer
# below has to agree about which of the two it is using.


async def test_the_draft_list_is_read_from_the_stage_draft_url(drive):
    """The token is ``draft``, and the tool has to build exactly that url."""
    page = FakePage(evaluate_result=[DRAFT_CARD])
    page.inner_text_result = DRAFT_TABS
    navigations = drive(page)

    result = await linkedin_draft_applications(limit=25)

    assert "error" not in result, result
    assert navigations == [DRAFT_URL]
    assert result["count"] == 1
    assert result["tab"] == "Draft"
    assert result["linkedin_count"] == 1
    row = result["results"][0]
    assert row["title"] == "Platform Engineer"
    assert row["job_id"] == "4155555555"


async def test_a_corroborated_empty_draft_list_is_a_result_not_an_error(drive):
    """No drafts, and LinkedIn's own relabelled tab agrees. That is an answer.

    The operator's real tracker held ONE row here when this shipped, so the
    empty case is the one that would otherwise never be exercised until the
    day he cleared it -- which is exactly the day an error would be worst.
    """
    page = FakePage(evaluate_result=[])
    page.inner_text_result = DRAFT_TABS_EMPTY
    drive(page)

    result = await linkedin_draft_applications(limit=25)

    assert "error" not in result, result
    assert result["results"] == []
    assert result["empty"] is True
    assert result["linkedin_count"] == 0
    assert result["empty_state"] == "No matches"
    assert "not a failed read" in result["note"]


async def test_the_draft_count_resolves_only_because_linkedin_relabels_the_tab(
    drive,
):
    """THE MECHANISM, PINNED, AND SHOWN FAILING WITHOUT IT.

    ``_read_tracker`` looks the count up by the STAGE string it was handed --
    ``tab_counts.get("draft")`` -- while ``shape.parse_tracker_tabs`` keys the
    strip by the LABEL it read off the page. Those two agree for ``saved`` and
    ``applied`` because the tab and the token are the same word there, and the
    coincidence is invisible until a stage arrives where they differ.

    This one does. It works ONLY because LinkedIn renames the tab to "Draft"
    on the ``?stage=draft`` url, which is measured rather than assumed. So the
    counterfactual is asserted too: hand the tool the DEFAULT strip, the one
    saying "In Progress", and the count no longer resolves -- and because an
    unresolvable count cannot corroborate a zero, an empty list stops being an
    answer and becomes an error.

    That is the conservative direction, and it is worth knowing it is the
    behaviour: if LinkedIn ever stops relabelling, this tool goes loud rather
    than reporting "you have no drafts" to somebody who has some.
    """
    # The strip as the DEFAULT view draws it: "In Progress", not "Draft".
    assert "In Progress" in TRACKER_TABS and "Draft" not in TRACKER_TABS
    assert "Draft" in DRAFT_TABS and "In Progress" not in DRAFT_TABS

    page = FakePage(evaluate_result=[])
    page.inner_text_result = TRACKER_ALL_EMPTY
    drive(page)

    result = await linkedin_draft_applications(limit=25)

    assert result["error"] == "extraction_failed", result
    assert "count could not be read" in result["message"]
    # And the count IS there under the other key, which is what makes this a
    # naming mismatch rather than a page that failed to render.
    assert shape.parse_tracker_tabs(TRACKER_ALL_EMPTY)["in_progress"] == 1


# ---------------------------------------------------------------------------
# 2. The cap is reported, never silent
# ---------------------------------------------------------------------------


async def test_a_cap_is_always_reported_never_silent(drive):
    """Five results must never be mistakable for "five results exist"."""
    page = FakePage(evaluate_result=[saved_job_card(n) for n in range(40)])
    drive(page)

    result = await linkedin_saved_jobs(limit=5)

    assert result["count"] == 5
    assert result["page_had"] == 40
    assert result["capped"] is True
    assert result["limit"] == 5
    assert len(result["results"]) == 5


async def test_a_list_that_fits_under_the_limit_is_not_reported_as_capped(drive):
    """capped, shown NOT firing. A flag that is always true says nothing."""
    page = FakePage(evaluate_result=[saved_job_card(n) for n in range(4)])
    drive(page)

    result = await linkedin_saved_jobs(limit=5)

    assert result["count"] == 4
    assert result["page_had"] == 4
    assert result["capped"] is False


async def test_a_page_holding_exactly_the_limit_is_not_capped(drive):
    page = FakePage(evaluate_result=[saved_job_card(n) for n in range(5)])
    drive(page)

    result = await linkedin_saved_jobs(limit=5)

    assert result["count"] == 5
    assert result["capped"] is False


async def test_the_notification_cap_is_reported_too(drive):
    page = FakePage(evaluate_result=[NOTIFICATION_CARD] * 30)
    drive(page)

    result = await linkedin_notifications(limit=4)

    assert result["count"] == 4
    assert result["page_had"] == 30
    assert result["capped"] is True


# ---------------------------------------------------------------------------
# 3. An auth-wall bounce is a refusal, not an empty list
# ---------------------------------------------------------------------------

AUTHWALL_TOOLS = {
    "who_viewed_me": linkedin_who_viewed_me,
    "my_applications": linkedin_my_applications,
    "saved_jobs": linkedin_saved_jobs,
    "search_jobs": linkedin_search_jobs,
    "notifications": linkedin_notifications,
    "my_profile": linkedin_my_profile,
}


@pytest.mark.parametrize("name", sorted(AUTHWALL_TOOLS))
async def test_an_auth_wall_bounce_is_not_authenticated_not_an_empty_list(drive, name):
    page = FakePage(evaluate_result=[])
    page.redirect_to = AUTHWALL_URL
    navigations = drive(page)

    result = await _call(AUTHWALL_TOOLS[name])

    assert result["error"] == "not_authenticated", result
    # THE NAME IN THAT REFUSAL CHANGED ON 2026-08-25, from
    # ``linkedin_login_browser`` to ``linkedin_login``. The old spelling is
    # still a registered tool -- a deprecated alias that forwards, covered in
    # ``test_server_surface.py`` -- so this is not a dead name; it is the wrong
    # one to print. A refusal is the moment a caller is most likely to copy a
    # tool name straight out of the message, which is why the six read tools
    # above are all held to naming the canonical one.
    #
    # Asserted in both directions because ``linkedin_login`` is a substring of
    # ``linkedin_login_browser``: the positive check alone cannot fail on the
    # pre-rename message and would certify nothing.
    assert "linkedin_login" in result["message"]
    assert "linkedin_login_browser" not in result["message"]
    # **INVERTED 2026-09-21, AND IT USED TO READ ``AUTHWALL_URL in ...``.**
    #
    # That assertion was correct and load-bearing for three weeks: it held the
    # refusal to naming the address it bounced off, so a caller could open it.
    # It is now the opposite assertion for one reason -- **the landing is a
    # string LINKEDIN chose, and ``config.scrub`` substitutes this server's own
    # FILESYSTEM PATHS and nothing else.** LinkedIn's authwall carries the
    # address it bounced inside its own query (MEASURED 2026-09-21 against
    # Chrome's history, 14 predecessor agreements of 14), and the canonical
    # form of an organisation address is a slug, which is a name. See
    # ``linkedin_server/landing.py`` and
    # ``_audit/2026-09-21-the-landed-url.md``.
    #
    # NOT DELETED, INVERTED. Deleting it would remove the only assertion in
    # this file that ever demonstrated the refusal carrying its landing.
    #
    # AND IT IS NOT SATISFIABLE BY AN EMPTY MESSAGE, which is the whole risk of
    # flipping an assertion to an absence: the refusal must still say an
    # authwall happened and describe what it may.
    assert AUTHWALL_URL not in result["message"]
    assert "session_redirect=" not in result["message"]
    assert "signed-out wall" in result["message"]
    assert "/login" in result["message"], "the matched marker is still named"
    assert "characters, containing" in result["message"], (
        "the refusal must still carry the describe_shape reading; an absence "
        "check on its own passes on a refusal that says nothing"
    )
    assert "results" not in result, "a refusal must not look like a result set"
    assert len(navigations) == 1, "the bounce must stop the call, not retry it"


async def test_the_authwall_check_does_not_fire_on_an_ordinary_page(drive):
    """The auth check, shown NOT firing -- otherwise it could be a constant."""
    page = FakePage(evaluate_result=[SAVED_CARD])
    drive(page)

    result = await linkedin_saved_jobs()

    assert "error" not in result


# ---------------------------------------------------------------------------
# 4. An empty page is a failure, except where it legitimately is not
# ---------------------------------------------------------------------------

EMPTY_IS_AN_ERROR = {
    "who_viewed_me": (linkedin_who_viewed_me, CLASSIC_VIEWS_URL),
    "my_applications": (linkedin_my_applications, APPLIED_URL),
    "saved_jobs": (linkedin_saved_jobs, SAVED_URL),
    "notifications": (linkedin_notifications, NOTIFICATIONS_URL),
}


@pytest.mark.parametrize("name", sorted(EMPTY_IS_AN_ERROR))
async def test_an_empty_page_is_extraction_failed_not_a_fake_empty_success(drive, name):
    """The lie this server was built to refuse to tell.

    An empty list because the page did not render is indistinguishable from an
    empty list because the operator has none, so the first is never allowed to
    be reported as the second.
    """
    tool, expected_url = EMPTY_IS_AN_ERROR[name]
    page = FakePage(evaluate_result=[])
    drive(page)

    result = await _call(tool)

    assert result["error"] == "extraction_failed", result
    assert result["url"] == expected_url, "the operator must be able to look himself"
    assert "results" not in result
    assert "count" not in result


async def test_the_notification_failure_names_the_selector_list_to_update(drive):
    """Notifications is the surface with the least dependable markup."""
    page = FakePage(evaluate_result=[])
    drive(page)

    result = await linkedin_notifications()

    assert result["error"] == "extraction_failed"
    assert "NOTIFICATION_SELECTORS" in result["hint"]


async def test_an_empty_search_page_is_refused_until_linkedin_says_it_is_empty(drive):
    """INVERTED 2026-11-26 (lane search-fix26), AND IT USED TO PIN THE DEFECT.

    This test was ``test_an_empty_search_page_is_a_legitimate_result_not_an_error``
    and asserted ``results == []`` with a note saying "the filters matched
    nothing". That note was written over a page nobody had looked at: the
    harvest keys ``/jobs/view/`` links, LinkedIn's AI job search draws none,
    and an emulation of the harvest keyed 0 of its 25 cards (lane search26).
    So a redirect off the classic page read exactly like an empty search.

    A filter matching nothing IS a real answer -- and it is believed only when
    the page drew LinkedIn's own no-results state, which no capture has shown
    yet. Until one does, every zero is a refusal that says what the page drew.
    ``tests/test_job_search_route.py`` holds the rest, including the control
    that shows a declared wording WOULD be believed.
    """
    page = FakePage(evaluate_result=[])
    drive(page)

    result = await linkedin_search_jobs(keywords="cobol architect", start=500)

    assert result["error"] == "extraction_failed", result
    assert "results" not in result
    assert "count" not in result
    assert "no job card this reader could read" in result["message"]
    assert "filters matched nothing" not in result["message"]


# ---------------------------------------------------------------------------
# 5. who_viewed_me falls back exactly once
# ---------------------------------------------------------------------------

#: Records the harvester really returns and the parser really rejects: cards
#: whose every line is interface chrome. This exercises "no parseable ROWS",
#: which is a strictly harder case than "no records at all".
UNPARSEABLE_VIEWER_CARDS = [
    {"href": "/in/somebody/", "text": "Follow\nFollow"},
    {"href": "/in/another-person/", "text": "Message\nConnect"},
]


#: What ``dom.PROFILE_VIEWS_INSIGHTS_JS`` returns off the analytics page.
#:
#: THE VALUES ARE THE MEASURED ONES. 27 profile viewers, up 50% on the prior
#: 7 days, a 13-point line chart and LinkedIn's three filters -- all read off
#: ``tests/fixtures/profile_views_analytics_hydrated.html`` and confirmed on
#: the live page 2026-09-03. Inventing numbers here would make the assertion
#: below prove only that a dict survives a function call.
VIEWS_INSIGHTS_SCRIPT_RESULT = {
    "metrics": [
        {"value": "27", "label": "Profile viewers"},
        {"value": "50%", "label": "vs. prior 7 days"},
    ],
    "filters": ["Past 90 days", "Interesting viewers", "Company"],
    "view_names": ["viewer-list", "viewer-list-item", "line-chart"],
    "view_name_counts": {"viewer-list-item": 11, "line-chart": 1},
    "viewer_rows": 11,
    "chart_present": True,
    "chart_description": "Line chart with 13 data points.",
    "main_present": True,
    "main_chars": 2130,
}


async def test_who_viewed_me_falls_back_to_the_classic_page_once(drive):
    page = ScriptedPage(
        evaluate_queue=[
            UNPARSEABLE_VIEWER_CARDS,
            # THE MEMBER-ID READ runs only once rows have parsed, so the
            # first page -- whose cards are all chrome -- never reaches it.
            [PERSON_CARD],
            [],
            VIEWS_INSIGHTS_SCRIPT_RESULT,
        ]
    )
    navigations = drive(page)

    result = await linkedin_who_viewed_me(limit=25)

    assert result["pages_loaded"] == 2
    assert navigations == [ANALYTICS_VIEWS_URL, CLASSIC_VIEWS_URL]
    assert result["source_url"] == CLASSIC_VIEWS_URL
    assert result["results"][0]["person"]["name"] == "Priya Raman"
    assert page.evaluate_overrun is False


async def test_who_viewed_me_loads_one_page_when_the_first_one_answers(drive):
    """The fallback must be a fallback, not a second page load on every call."""
    page = ScriptedPage(
        evaluate_queue=[[PERSON_CARD], [], VIEWS_INSIGHTS_SCRIPT_RESULT]
    )
    navigations = drive(page)

    result = await linkedin_who_viewed_me(limit=25)

    assert result["pages_loaded"] == 1
    assert navigations == [ANALYTICS_VIEWS_URL]
    # THREE EVALUATES, ONE PAGE, AND THE DISTINCTION IS THE POINT OF THIS PIN.
    # It was 1 until 2026-09-03, then 2 when the viewer list began also reading
    # the member id off each row's Message button, then 3 when it began reading
    # the aggregates around the list. All three are values already drawn on
    # this page that the person-anchored harvest was discarding.
    #
    # WHAT THIS ASSERTION IS ACTUALLY GUARDING is the line above it:
    # `navigations` is still ONE url. A second READ of a page already open
    # costs nothing; a second NAVIGATION would cost a page load, and on the
    # profile-views surface it would also be a second chance to land somewhere
    # that leaves a record. The two numbers move independently on purpose.
    assert len(page.evaluations) == 3
    assert page.evaluate_overrun is False

    # AND THE AGGREGATES REACH THE CALLER. Counting the evaluates proves a
    # read happened; only this proves the answer was plumbed through, which is
    # the exact gap tests/test_job_detail_wiring.py exists for -- a field
    # computed correctly, tested correctly, and never wired.
    insights = result["insights"]
    assert insights["headline"] == {"value": "27", "label": "Profile viewers"}
    assert insights["delta"] == {"value": "50%", "label": "vs. prior 7 days"}
    assert insights["trend"]["present"] is True
    assert "13 data points" in insights["trend"]["description"]
    assert insights["filters"] == ["Past 90 days", "Interesting viewers", "Company"]
    assert insights["observed"]["viewer_rows"] == 11

    # NO top_companies AND NO top_locations, and this asserts their ABSENCE
    # rather than that they are null. The capability census described this
    # tool as discarding "the trend graph, top companies and top locations";
    # the trend graph is real and the other two are not on the page, measured
    # on the committed capture and again live. A key that is always null is a
    # claim the page does not support.
    assert "top_companies" not in insights
    assert "top_locations" not in insights


async def test_both_profile_view_pages_failing_is_reported_as_a_failure(drive):
    page = ScriptedPage(evaluate_queue=[[], []])
    navigations = drive(page)

    result = await linkedin_who_viewed_me()

    assert result["error"] == "extraction_failed"
    assert result["url"] == CLASSIC_VIEWS_URL
    assert len(navigations) == 2, "two urls tried, and no more than two"


# ---------------------------------------------------------------------------
# 6. Search argument validation, and the url it builds
# ---------------------------------------------------------------------------

#: DELIBERATELY WRONG VALUES, all of them strings, unpacked into the tool.
#: Annotated `dict[str, Any]` for the reason on the boolean cases below: the
#: literal infers as `dict[str, str]`, a checker cannot tell which keyword
#: each unpacking fills, and it therefore reports a `str` reaching `start`
#: and `limit`, which are `int` and which no row here ever sets.
BAD_SEARCH_ARGS: dict[str, dict[str, Any]] = {
    "empty_keywords": {"keywords": ""},
    "whitespace_keywords": {"keywords": "   "},
    "unknown_remote": {"keywords": "node.js", "remote": "anywhere"},
    "unknown_date_posted": {"keywords": "node.js", "date_posted": "past_year"},
    "unknown_experience": {"keywords": "node.js", "experience_level": "principal"},
    "unknown_sort_by": {"keywords": "node.js", "sort_by": "salary"},
}


@pytest.mark.parametrize("name", sorted(BAD_SEARCH_ARGS))
async def test_a_bad_search_argument_is_refused_before_any_page_load(drive, name):
    page = FakePage(evaluate_result=[SEARCH_CARD])
    navigations = drive(page)

    result = await linkedin_search_jobs(**BAD_SEARCH_ARGS[name])

    assert result["error"] == "bad_argument", result
    assert result["message"]
    assert navigations == [], "a rejected argument must not cost a page load"
    assert page.evaluations == []


async def test_the_search_url_carries_the_linkedin_filter_parameters(drive):
    page = FakePage(evaluate_result=[SEARCH_CARD])
    navigations = drive(page)

    result = await linkedin_search_jobs(
        keywords="senior node.js engineer",
        location="Riverton",
        remote="remote",
        date_posted="past_24h",
        experience_level="mid_senior",
        sort_by="date",
        start=25,
    )

    assert "error" not in result, result
    url = navigations[0]
    assert url.startswith("https://www.linkedin.com/jobs/search/?")
    assert "keywords=senior+node.js+engineer" in url
    assert "location=Riverton" in url
    assert "f_WT=2" in url, "remote"
    assert "f_TPR=r86400" in url, "past 24 hours"
    assert "f_E=4" in url, "mid-senior"
    assert "sortBy=DD" in url, "sort by date"
    assert "start=25" in url


async def test_several_experience_levels_become_one_comma_joined_parameter(drive):
    page = FakePage(evaluate_result=[SEARCH_CARD])
    navigations = drive(page)

    result = await linkedin_search_jobs(
        keywords="engineering manager",
        experience_level="mid_senior, director",
    )

    assert "error" not in result, result
    assert "f_E=4%2C5" in navigations[0]
    assert result["query"]["experience_level"] == ["mid_senior", "director"]


async def test_an_unfiltered_search_adds_no_filter_parameters(drive):
    """"any" has to mean no parameter, or every search is silently filtered."""
    page = FakePage(evaluate_result=[SEARCH_CARD])
    page.redirect_to = "https://www.linkedin.com/jobs/search/?keywords=node.js+engineer"
    navigations = drive(page)

    await linkedin_search_jobs(keywords="node.js engineer")

    # Since lane jobs7 an unfiltered keyword search asks for the AI address
    # itself, which carries the keywords and nothing else.
    url = navigations[0]
    assert url == "https://www.linkedin.com/jobs/search-results/?keywords=node.js+engineer"
    for absent in (
        "f_WT",
        "f_TPR",
        "f_E",
        "sortBy",
        "start",
        "location",
        # THE FIVE ADDED 2026-09-04. This is the assertion that decides
        # whether a new filter is safe to add at all: an OFF checkbox must
        # emit NOTHING, never `f_AL=false`. A default that leaked a parameter
        # would silently narrow every unfiltered search this server runs, and
        # the equality above is what catches it -- the loop below only names
        # the suspects.
        "f_JT",
        "f_AL",
        "f_EA",
        "f_JIYN",
        "f_FCE",
    ):
        assert absent not in url


async def test_a_classic_composition_with_one_filter_emits_no_other_parameter(drive):
    """The guarantee above, on the CLASSIC composition: since lane jobs7 that
    address is composed only for a call setting an argument the AI route
    refuses, so one filter is set here and every OFF filter must emit nothing."""
    page = FakePage(evaluate_result=[SEARCH_CARD])
    navigations = drive(page)

    await linkedin_search_jobs(keywords="node.js engineer", job_type="full_time")

    assert navigations[0] == "https://www.linkedin.com/jobs/search/?keywords=node.js+engineer&f_JT=F"
    for absent in ("f_WT", "f_TPR", "f_E=", "sortBy", "start", "location",
                   "f_AL", "f_EA", "f_JIYN", "f_FCE"):
        assert absent not in navigations[0], absent


async def test_the_search_echoes_back_the_query_it_actually_ran(drive):
    page = FakePage(evaluate_result=[SEARCH_CARD])
    drive(page)

    result = await linkedin_search_jobs(
        keywords="  node.js engineer  ", location="  Riverton  ", start=50
    )

    assert result["query"] == {
        "keywords": "node.js engineer",
        "location": "Riverton",
        # NULL ON A ONE-PLACE CALL, and present rather than omitted for the
        # same reason the four booleans are echoed when off: a missing key is
        # a question about whether this build has the fan-out at all, where a
        # null is an answer about what this call did.
        "locations": None,
        "remote": "any",
        "date_posted": "any",
        "experience_level": None,
        "job_type": None,
        "easy_apply": False,
        "under_ten_applicants": False,
        "in_your_network": False,
        "fair_chance_employer": False,
        "sort_by": "relevance",
        "start": 50,
    }


# ---------------------------------------------------------------------------
# 6b. The five filters added 2026-09-04, and the table they are driven from
#
# `_audit/2026-09-03-linkedin-gap-blockers.md` ranks JOB-SEARCH-PARAMS second
# of the twelve blockers worth doing and first among the ones needing no
# ruling: six census rows, one tool, no new surface, no capture, no
# permission. Five of the six are here. The sixth -- searching several
# locations at once -- shipped on 2026-09-20 as `locations`, and it was NOT
# parameter work: both url spellings LinkedIn might have accepted were
# measured WRONG on 2026-09-05, so it is one page load per place. Its guards
# live in `tests/test_job_search_multiple_locations.py`;
# `test_the_tool_says_how_it_reaches_several_locations` below is the docstring
# half, and it replaced `test_the_tool_says_it_takes_one_location`, which fired
# on the day the capability landed exactly as its own docstring promised.
#
# THE PARAMETER SPELLINGS WERE MEASURED, and the negative control is the
# half that matters: `f_ZZQQX=true` was STRIPPED from the landed url and
# moved no pill, so "behaves like baseline" is a reading that means IGNORED,
# and none of these read that way. The evidence sits beside the table it
# justifies, at `server._BOOLEAN_FILTERS`.
# ---------------------------------------------------------------------------

#: One row per boolean filter: the argument, the parameter it must emit, and
#: the accessible name of the LinkedIn control the live probe watched change.
#: The third column is not decoration -- it is what lets a future reader check
#: the claim against the page instead of against this file.
BOOLEAN_FILTER_CASES = (
    ("easy_apply", "f_AL", "LinkedIn Apply filter."),
    ("under_ten_applicants", "f_EA", "Under 10 applicants filter."),
    ("in_your_network", "f_JIYN", "In your network filter."),
    ("fair_chance_employer", "f_FCE", "Fair Chance Employer filter."),
)


@pytest.mark.parametrize(
    "argument,parameter", [(a, p) for a, p, _ in BOOLEAN_FILTER_CASES]
)
async def test_a_checkbox_filter_emits_its_parameter_only_when_it_is_on(
    drive, argument, parameter
):
    """On emits `<param>=true`; off emits nothing at all.

    BOTH DIRECTIONS IN ONE TEST ON PURPOSE. A test that only checked the ON
    case would pass just as well against code that emitted the parameter
    unconditionally -- which is the defect that would quietly filter every
    search in the package.
    """
    page = FakePage(evaluate_result=[SEARCH_CARD])
    navigations = drive(page)

    # ONE `drive` INSTALL, TWO CALLS, AND THE LIST IS SHARED ON PURPOSE.
    # `drive` closes over a SINGLE list, so calling it twice hands back the
    # same accumulating list rather than a fresh one -- which is how the
    # first draft of this test read the ON url as the OFF url and passed
    # itself while asserting nothing. Indexing 0 and 1 off one install says
    # what is actually meant: two navigations happened, in this order.
    # TYPED `dict[str, Any]` SO A CHECKER STOPS GUESSING. Without the
    # annotation these literals infer as `dict[str, bool]`, and a type checker
    # cannot know WHICH keyword the unpacking will fill -- so it reports a
    # bool reaching `location`, `remote`, `date_posted`, `job_type` and
    # `sort_by`, none of which happens. Five false positives per call site is
    # how a checker's output stops being read, which is the same failure as a
    # test that cannot fail.
    # ``job_type`` RIDES BOTH CALLS SINCE LANE JOBS7 (2026-11-27): a keyword
    # search setting only arguments the AI route honours asks for the AI
    # address, which carries no filter, so ``easy_apply`` alone would never
    # reach the classic composition this test is about. One refused argument
    # keeps all four flags on it, on and off alike.
    on_kwargs: dict[str, Any] = {argument: True, "job_type": "full_time"}
    off_kwargs: dict[str, Any] = {argument: False, "job_type": "full_time"}
    await linkedin_search_jobs(keywords="node.js engineer", **on_kwargs)
    await linkedin_search_jobs(keywords="node.js engineer", **off_kwargs)

    assert len(navigations) == 2, navigations
    on_url, off_url = navigations

    assert f"{parameter}=true" in on_url, on_url
    assert parameter not in off_url, off_url


async def test_the_boolean_table_and_the_signature_cannot_drift_apart():
    """The table's argument names ARE the tool's arguments, checked by AST.

    ``linkedin_search_jobs`` binds the four flags into a dict and reads
    ``server._BOOLEAN_FILTERS`` to decide which parameter each one emits. If a
    name in the table stopped matching an argument, the dict lookup would
    raise -- but only on the call that used it, at runtime, in front of the
    operator. This catches it at import time instead.

    DERIVED FROM THE SIGNATURE, NOT FROM A LIST WRITTEN HERE. A hand-kept
    copy of the argument names would be a third place to drift, and the point
    of the check is that there are only two.
    """
    import ast
    import pathlib

    source = pathlib.Path(server_module.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    function = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == "linkedin_search_jobs"
    )
    arguments = function.args
    defaults = dict(
        zip(
            [a.arg for a in arguments.args][-len(arguments.defaults) :],
            arguments.defaults,
        )
    )
    boolean_arguments = {
        name
        for name, default in defaults.items()
        if isinstance(default, ast.Constant) and default.value is False
    }

    assert boolean_arguments == {a for a, _ in server_module._BOOLEAN_FILTERS}, (
        "every False-defaulting argument of linkedin_search_jobs must appear "
        "in _BOOLEAN_FILTERS, and nothing else may. Found %r against a table "
        "of %r" % (sorted(boolean_arguments), sorted(server_module._BOOLEAN_FILTERS))
    )


async def test_several_job_types_become_one_comma_joined_parameter(drive):
    """The same shape as `f_E`, because LinkedIn's control is a multi-select."""
    page = FakePage(evaluate_result=[SEARCH_CARD])
    navigations = drive(page)

    result = await linkedin_search_jobs(
        keywords="node.js engineer", job_type="full_time, contract"
    )

    assert "error" not in result, result
    assert "f_JT=F%2CC" in navigations[0], navigations[0]
    assert result["query"]["job_type"] == ["full_time", "contract"]


async def test_an_unknown_job_type_names_the_values_it_actually_got(drive):
    """A refusal has to say what it SAW, not only that it did not match.

    ``job_type`` is comma-joined, so "unknown job_type" on its own leaves the
    caller to work out which of four values was the bad one. The rejected
    values are named back, and so is the accepted set.
    """
    page = FakePage(evaluate_result=[SEARCH_CARD])
    navigations = drive(page)

    result = await linkedin_search_jobs(
        keywords="node.js engineer", job_type="full_time, freelance, contract"
    )

    assert result["error"] == "bad_argument", result
    assert "freelance" in result["message"], result["message"]
    assert "full_time" in result["message"], "the accepted set has to be named"
    assert "contract" not in result["message"].split("choose from")[0], (
        "only the value that failed belongs in the complaint"
    )
    assert navigations == [], "a rejected argument must not cost a page load"


async def test_the_tool_says_how_it_reaches_several_locations(drive):
    """Census row J 151 IS built now, and the docstring has to say how.

    THIS TEST REPLACES ``test_the_tool_says_it_takes_one_location``, WHICH
    FIRED ON 2026-09-20 EXACTLY AS DESIGNED. Its own docstring said it was
    "the part that cannot rot -- a test that reads the docstring fails the
    moment the argument becomes a list and nobody updated the prose", and that
    is what happened: ``locations`` shipped, the prose moved, and the old
    assertion (``"one location; see the note above" in text``) went red in the
    same run. The guard is not being deleted for being inconvenient; its claim
    was retired by the capability landing, and this is the successor claim.

    WHAT THE SUCCESSOR HAS TO HOLD, and it is MORE than the old one:

    1. The two url spellings measured wrong on 2026-09-05 are still named as
       measured. That reading is the reason this is several loads rather than
       one parameter, and a docstring that dropped it would leave the next
       person free to "simplify" the fan-out back into a comma-joined url.
    2. The docstring says the fan-out is SEVERAL LOADS. A reader who thinks
       one call is one request will misread both the cost and the ranking.
    3. The ``Args:`` block carries it too, on BOTH lines -- the old guard's
       own red-proof found that a paragraph high up in a docstring does not
       reach a caller who reads ``Args:`` and stops.
    """
    text = (linkedin_search_jobs.__doc__ or "").lower()
    flat = " ".join(text.split())

    assert "measured" in text, (
        "the reason has to be the reason -- measured -- rather than a bare "
        "'not supported'"
    )
    for spelling in ("location=a%2c%20b", "location=a&location=b"):
        assert spelling in flat, (
            "the docstring stopped naming the url spelling %r that was "
            "measured WRONG on 2026-09-05; without it nothing explains why "
            "this tool loads one page per place" % spelling
        )
    assert "several loads" in flat, (
        "the docstring has to say the fan-out costs several page loads -- a "
        "reader who thinks one call is one request misreads both the cost "
        "and the ranking"
    )

    # THE ARGS BLOCK, both lines, for the reason the old guard discovered.
    assert "one location. for several, use `locations`" in flat, (
        "the `location:` arg line no longer points a caller at `locations`"
    )
    assert "locations: several places, semicolon-separated" in flat, (
        "the `locations:` arg line no longer names the separator, which is "
        "the one thing a caller gets wrong silently"
    )


# ---------------------------------------------------------------------------
# 7. The profile reader
# ---------------------------------------------------------------------------


async def test_the_profile_loads_one_page_when_skills_are_not_asked_for(drive):
    page = ScriptedPage(
        evaluate_queue=[PROFILE_FIELDS],
        redirect_map={PROFILE_ME_URL: PROFILE_RESOLVED_URL},
    )
    navigations = drive(page)

    result = await linkedin_my_profile(include_skills=False)

    assert result["pages_loaded"] == 1
    assert navigations == [PROFILE_ME_URL]
    assert len(page.evaluations) == 1
    assert "skills" not in result
    assert result["name"] == "Alex R"
    assert result["headline"] == "Senior Node.js Engineer | TypeScript | AWS"
    assert result["location"] == "Riverton, Fairhaven, United States"
    assert result["public_identifier"] == "alex-r"
    assert result["profile_url"] == PROFILE_RESOLVED_URL


async def test_the_profile_loads_the_skills_page_second_when_asked(drive):
    page = ScriptedPage(
        evaluate_queue=[PROFILE_FIELDS, SKILL_CARDS],
        redirect_map={PROFILE_ME_URL: PROFILE_RESOLVED_URL},
    )
    navigations = drive(page)

    result = await linkedin_my_profile(include_skills=True)

    assert result["pages_loaded"] == 2
    assert navigations == [PROFILE_ME_URL, SKILLS_URL]
    assert result["skills"] == [
        "Node.js",
        "TypeScript",
        "PostgreSQL",
        "AWS",
        "Docker",
        "Redis",
    ]
    assert result["skills_count"] == 6
    assert page.evaluate_overrun is False


async def test_the_completeness_block_is_labelled_derived_and_invents_no_score(drive):
    """LinkedIn's profile-strength meter is not exposed, so none is reported."""
    page = ScriptedPage(
        evaluate_queue=[PROFILE_FIELDS],
        redirect_map={PROFILE_ME_URL: PROFILE_RESOLVED_URL},
    )
    drive(page)

    result = await linkedin_my_profile(include_skills=False)
    completeness = result["completeness"]

    derived_by = completeness["derived_by"]
    assert "this server" in derived_by
    assert "profile-strength meter" in derived_by

    assert completeness["has_photo"] is True
    assert completeness["has_about"] is True
    # Only LinkedIn's own profile SECTIONS. "Analytics" rendered too, but it is
    # page furniture and is reported under headings_seen, not as a section.
    assert completeness["sections_present"] == ["About", "Featured"]
    assert "Analytics" in completeness["headings_seen"]
    # The sections LinkedIn defers until the page is scrolled. They are null,
    # never zero, and the result says out loud that null means unknown.
    assert completeness["sections_not_rendered"] == [
        "Experience",
        "Education",
        "Skills",
    ]
    assert completeness["experience_entries"] is None
    assert completeness["education_entries"] is None
    assert completeness["skills_listed"] is None
    assert "UNKNOWN, not zero" in completeness["not_rendered_means"]

    invented = ("score", "strength", "percent", "rating", "grade", "out_of")
    offenders = [
        key
        for key in list(completeness) + list(result)
        if any(word in key.lower() for word in invented)
    ]
    assert offenders == [], offenders


async def test_a_profile_page_with_no_readable_name_is_a_failure(drive):
    """Not a dict of Nones. A shape full of nulls reads like data.

    INVERTED 2026-09-21, AND THE INVERSION IS THE POINT OF THE TEST NOW.
    Until then this asserted ``result["url"] == PROFILE_RESOLVED_URL`` -- that
    the ``/in/<vanity>/`` address ``/in/me/`` REDIRECTED TO reached the caller.
    It passed for as long as it existed, which is what the leak looked like
    from inside the suite: ``server._error`` publishes an
    ``ExtractionFailedError``'s ``url`` with NO scrubber, and a vanity slug is
    a name.

    IT IS NOT DELETED, BECAUSE IT IS THE ONLY TEST THAT EVER DEMONSTRATED THAT
    DEFECT. It is turned round: the refusal must publish the address this
    server ASKED FOR, which is a constant, and must not carry the one it
    landed on. The per-site ruling is
    ``_audit/2026-09-21-the-field-beside-the-message.md`` and its executable
    half is ``tests/test_the_error_url_is_ruled_per_site.py``.
    """
    page = ScriptedPage(
        evaluate_queue=[{"url": PROFILE_RESOLVED_URL, "sections": []}],
        redirect_map={PROFILE_ME_URL: PROFILE_RESOLVED_URL},
    )
    drive(page)

    result = await linkedin_my_profile(include_skills=True)

    assert result["error"] == "extraction_failed", result
    # THE REQUESTED ADDRESS, POSITIVELY. Not an absence assertion: the field
    # is this tool's reproduction instruction and a refusal that published
    # nothing would satisfy "the slug is gone" while helping nobody. Opening
    # /in/me/ by hand travels the same redirect the server travelled.
    assert result["url"] == PROFILE_ME_URL, result
    # AND THE LANDING IS NOWHERE IN THE PAYLOAD, not merely out of $.url.
    assert PROFILE_RESOLVED_URL not in repr(result), result
    assert "alex-r" not in repr(result), result
    assert "name" not in result
    assert "completeness" not in result


def test_that_assertion_convicts_the_payload_that_actually_shipped():
    """THE ANTI-VACUITY HALF, and it is not optional.

    Flipping an assertion to an absence is exactly where a vacuous test gets
    written: ``the slug is not in the payload`` passes on an empty dict. So the
    same two assertions are handed the payload the code produced BEFORE the
    repair -- the landed url in ``$.url`` -- and are required to convict it.
    """
    before_the_repair = {
        "error": "extraction_failed",
        "message": "the profile page rendered but no name could be read",
        "url": PROFILE_RESOLVED_URL,
        "hint": "headings seen: []",
    }

    assert before_the_repair["url"] != PROFILE_ME_URL
    assert PROFILE_RESOLVED_URL in repr(before_the_repair)
    assert "alex-r" in repr(before_the_repair)


async def test_a_profile_whose_slug_cannot_be_resolved_says_so(drive, monkeypatch):
    """/in/me/ that never redirects leaves no slug to build a skills url from.

    Since 2026-11-29 (lane build30) the tool first waits, bounded, for
    LinkedIn's client-side rewrite of the alias; this page never rewrites, so
    the wait runs out -- shortened here, the shipped bound is
    ``self_profile.SELF_REWRITE_BOUND_S`` -- and the result says so. The wait
    itself is tested in ``tests/test_my_profile_waits_for_the_rewrite.py``."""
    from linkedin_server import self_profile

    monkeypatch.setattr(self_profile, "SELF_REWRITE_BOUND_S", 0.05)
    page = ScriptedPage(evaluate_queue=[PROFILE_FIELDS])
    navigations = drive(page)

    result = await linkedin_my_profile(include_skills=True)

    assert result["public_identifier"] is None
    assert result["pages_loaded"] == 1
    assert navigations == [PROFILE_ME_URL]
    assert "skills" not in result
    assert "could not resolve" in result["skills_note"]
    assert result["self_alias_rewrite"] == self_profile.REWRITE_NOT_WITHIN_BOUND


# ---------------------------------------------------------------------------
# 8. The notification side effect is disclosed in the RESULT
# ---------------------------------------------------------------------------


async def test_the_notification_side_effect_is_disclosed_in_the_result(drive):
    """A docstring is read once. The result is read every call."""
    page = FakePage(evaluate_result=[NOTIFICATION_CARD])
    drive(page)

    result = await linkedin_notifications()

    assert "badge" in result["side_effect"]
    assert "cleared" in result["side_effect"]


@pytest.mark.parametrize(
    "name", ["who_viewed_me", "my_applications", "saved_jobs", "search_jobs"]
)
async def test_no_other_tool_claims_a_side_effect_it_does_not_have(drive, name):
    records = {
        "who_viewed_me": [PERSON_CARD],
        "my_applications": [APPLIED_CARD],
        "saved_jobs": [SAVED_CARD],
        "search_jobs": [SEARCH_CARD],
    }[name]
    page = FakePage(evaluate_result=records)
    drive(page)

    result = await _call(AUTHWALL_TOOLS[name])

    assert "side_effect" not in result


# ---------------------------------------------------------------------------
# 9. Limits are clamped, not trusted
# ---------------------------------------------------------------------------

#: (tool, default, maximum) taken from config, never guessed at the call site.
LIMIT_TOOLS = {
    "who_viewed_me": (linkedin_who_viewed_me, DEFAULT_LIMIT, MAX_LIMIT),
    "my_applications": (linkedin_my_applications, DEFAULT_LIMIT, MAX_LIMIT),
    "saved_jobs": (linkedin_saved_jobs, DEFAULT_LIMIT, MAX_LIMIT),
    "search_jobs": (linkedin_search_jobs, SEARCH_DEFAULT_LIMIT, SEARCH_MAX_LIMIT),
    "notifications": (
        linkedin_notifications,
        NOTIFICATIONS_DEFAULT_LIMIT,
        NOTIFICATIONS_MAX_LIMIT,
    ),
}

ONE_ROW = {
    "who_viewed_me": [PERSON_CARD],
    "my_applications": [APPLIED_CARD],
    "saved_jobs": [SAVED_CARD],
    "search_jobs": [SEARCH_CARD],
    "notifications": [NOTIFICATION_CARD],
}


#: Where LinkedIn serves its CLASSIC search for the search tool's call: since
#: lane jobs7 (2026-11-27) a keyword search asks for the AI address, and these
#: classic-shaped rows are read only where the classic page answers there.
_CLASSIC_SEARCH_LANDING = "https://www.linkedin.com/jobs/search/?keywords=node.js+engineer"


def _one_row_page(name: str) -> FakePage:
    """One tool's one-row page; for the search, the classic page at the AI address."""
    page = FakePage(evaluate_result=list(ONE_ROW[name]))
    if name == "search_jobs":
        page.redirect_to = _CLASSIC_SEARCH_LANDING
    return page


@pytest.mark.parametrize("asked", [99999, 10**9, 101])
@pytest.mark.parametrize("name", sorted(LIMIT_TOOLS))
async def test_an_oversized_limit_is_clamped_to_the_tools_own_maximum(
    drive, name, asked
):
    tool, _default, maximum = LIMIT_TOOLS[name]
    page = _one_row_page(name)
    drive(page)

    result = await _call(tool, limit=asked)

    assert result["limit"] == maximum, result


@pytest.mark.parametrize("asked", [0, -1, -9999])
@pytest.mark.parametrize("name", sorted(LIMIT_TOOLS))
async def test_a_zero_or_negative_limit_is_clamped_to_at_least_one(drive, name, asked):
    tool, _default, _maximum = LIMIT_TOOLS[name]
    page = _one_row_page(name)
    drive(page)

    result = await _call(tool, limit=asked)

    assert result["limit"] == 1, result
    assert result["count"] <= 1


@pytest.mark.parametrize("asked", ["twelve", None, [], {"n": 5}])
@pytest.mark.parametrize("name", sorted(LIMIT_TOOLS))
async def test_a_limit_that_is_not_a_number_falls_back_to_the_default(
    drive, name, asked
):
    tool, default, _maximum = LIMIT_TOOLS[name]
    page = _one_row_page(name)
    drive(page)

    result = await _call(tool, limit=asked)

    assert result["limit"] == default, result


@pytest.mark.parametrize("name", sorted(LIMIT_TOOLS))
async def test_a_numeric_string_limit_is_honoured_rather_than_discarded(drive, name):
    tool, _default, _maximum = LIMIT_TOOLS[name]
    page = _one_row_page(name)
    drive(page)

    result = await _call(tool, limit="3")

    assert result["limit"] == 3, result


def test_the_documented_limits_are_the_configured_limits():
    """The docstrings quote these numbers at the caller. They have to be true."""
    assert (DEFAULT_LIMIT, MAX_LIMIT) == (25, 100)
    assert (SEARCH_DEFAULT_LIMIT, SEARCH_MAX_LIMIT) == (25, 50)
    assert (NOTIFICATIONS_DEFAULT_LIMIT, NOTIFICATIONS_MAX_LIMIT) == (20, 50)
