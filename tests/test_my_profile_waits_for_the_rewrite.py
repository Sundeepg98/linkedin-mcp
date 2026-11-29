"""``linkedin_my_profile`` waits, bounded, for LinkedIn's client-side rewrite of ``/in/me/`` before it reads.

THE GAP, as census rows ``P D4`` and ``P D10`` name it (lane rejudge29,
2026-11-29): the tool takes its slug from the landing BEFORE LinkedIn's
client-side ``/in/me/`` rewrite and skips the details load when the slug is
None, and SELF-LOADER-WAITS-FOR-THE-REWRITE reached only the self-profile
loader and the press gate -- "so the rewrite wait goes into this tool first".
The rewrite itself was measured live on 2026-11-26 (the live lane's session
12, E1): LinkedIn serves the self alias as its own document and moves the
address to his member path about a second later. Read at the landing, the
alias is no member, ``shape.profile_slug_from`` answers None, and the second
page -- the experience, education or skills details page this tool exists to
count -- is never loaded.

THE FIX UNDER TEST. The tool calls ``self_profile.await_rewrite`` on a landing
that is still the bare alias (``self_profile.awaits_rewrite``), reads the
address again (``server._landed_after_the_wait``), and runs the signed-out
check on THAT address, exactly as ``server._goto_self_profile_asserted`` does.
Then it reads the page, where it arrived. THE PAGE MAY VETO; IT NEVER
SUPPLIES THE ADDRESS: every navigation is ``/in/me/`` or a literal of
``server.PROFILE_DETAIL_URLS``, before and after.

THE FAKE. ``tests.test_tools.ScriptedPage`` with its address moving by itself:
a load of ``/in/me/`` lands ON the alias, and ``after_s`` later the page names
``tests.test_tools.PROFILE_RESOLVED_URL`` (a synthetic member path). Nothing
here reaches LinkedIn or a browser.

RED BEFORE THE FIX, each on an assertion about the shipped tool: the three
details loads were skipped, the page was read at the alias, an alias that moved
onto the signed-out wall came back as his profile, and no result said what the
wait saw.
"""
from __future__ import annotations

import inspect
import time
from typing import Any, Optional

import pytest

from linkedin_server import self_profile
from linkedin_server import server as server_module
from linkedin_server.server import linkedin_my_profile
from tests.test_free_read_panels import EDUCATION_CARDS, EXPERIENCE_CARDS
from tests.test_tools import (  # noqa: F401 - drive is used by injection
    AUTHWALL_URL,
    PROFILE_FIELDS,
    PROFILE_ME_URL,
    PROFILE_RESOLVED_URL,
    SKILL_CARDS,
    ScriptedPage,
    drive,
)

#: When the fake's address leaves the alias. Shorter than the measured second
#: so the suite stays fast, and longer than one poll, so a tool that read the
#: address once, at once, reads the alias.
REWRITE_AFTER_S = 0.3

#: The wait's bound where a test needs it to run out: short, for the same
#: reason. The shipped bound is ``self_profile.SELF_REWRITE_BOUND_S``.
SHORT_BOUND_S = 0.3

#: Each details section, the cards its page answers with, and the census row
#: the section's count serves (skills is the long-standing default load).
SECTIONS = {
    "experience": (EXPERIENCE_CARDS, "P D4"),
    "education": (EDUCATION_CARDS, "P D10"),
    "skills": (SKILL_CARDS, "skills_listed"),
}


class _RewritingPage(ScriptedPage):
    """``ScriptedPage`` whose address LinkedIn's own script moves: a load of
    ``/in/me/`` lands ON the alias, and ``after_s`` later the page names
    ``then``. Every other load lands where it was sent. Each read records the
    address the page named at that moment."""

    def __init__(self, *, then: Optional[str], after_s: float = REWRITE_AFTER_S, **kwargs: Any):
        self._then = then
        self._after = after_s
        self._alias_landed_at: Optional[float] = None
        self._address = ""
        super().__init__(**kwargs)
        self.addresses_at_each_read: list[str] = []

    @property
    def url(self) -> str:  # type: ignore[override]
        landed = self._alias_landed_at
        if landed is not None and self._then is not None and time.monotonic() - landed >= self._after:
            return self._then
        return self._address

    @url.setter
    def url(self, value: str) -> None:
        self._address = value

    async def goto(self, url: str, **kwargs: Any) -> None:
        self.gotos.append(url)
        self._address = url
        self._alias_landed_at = time.monotonic() if url == PROFILE_ME_URL else None

    async def evaluate(self, script: str, arg: Any = None) -> Any:
        self.addresses_at_each_read.append(self.url)
        return await super().evaluate(script, arg)


def _closed_wait_fields(result: dict[str, Any]) -> None:
    assert result["self_alias_rewrite"] in self_profile.REWRITE_WORDS, result
    waited = result["self_alias_waited_ms"]
    assert isinstance(waited, int) and not isinstance(waited, bool) and waited >= 0, result


# ---------------------------------------------------------------------------
# 1. The details page loads once the alias has moved
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("section", sorted(SECTIONS))
async def test_the_details_page_loads_once_the_alias_has_moved(drive, section):
    cards, _row = SECTIONS[section]
    page = _RewritingPage(then=PROFILE_RESOLVED_URL, evaluate_queue=[PROFILE_FIELDS, cards])
    navigations = drive(page)

    result = await linkedin_my_profile(details=section)

    assert navigations == [PROFILE_ME_URL, server_module.PROFILE_DETAIL_URLS[section]], result
    assert result["pages_loaded"] == 2, result
    assert result["public_identifier"] == "alex-r", result
    field = server_module.PROFILE_DETAIL_FIELD[section]
    assert result["completeness"][field] == len(cards), result
    assert "could not resolve" not in str(result.get("%s_note" % section, "")), result
    assert result["self_alias_rewrite"] == self_profile.REWRITE_ARRIVED, result
    assert result["self_alias_waited_ms"] >= int(REWRITE_AFTER_S * 1000) - 50, result
    _closed_wait_fields(result)
    assert page.evaluate_overrun is False


async def test_the_default_skills_load_waits_too(drive):
    """``include_skills=True`` is the default call, and its second load sits
    behind the same slug. After the wait it reads exactly what the
    long-standing server-side redirect reads (the control, called first)."""
    control = ScriptedPage(
        evaluate_queue=[PROFILE_FIELDS, SKILL_CARDS],
        redirect_map={PROFILE_ME_URL: PROFILE_RESOLVED_URL},
    )
    navigations = drive(control)
    expected = await linkedin_my_profile()
    assert expected["skills"], expected

    page = _RewritingPage(then=PROFILE_RESOLVED_URL, evaluate_queue=[PROFILE_FIELDS, SKILL_CARDS])
    drive(page)
    result = await linkedin_my_profile()

    skills_url = server_module.PROFILE_DETAIL_URLS["skills"]
    assert navigations == [PROFILE_ME_URL, skills_url, PROFILE_ME_URL, skills_url], result
    assert result["skills"] == expected["skills"], result
    assert result["skills_count"] == expected["skills_count"], result


async def test_the_profile_is_read_where_it_arrived(drive):
    """The page is read AFTER the wait, at the member path: the fields of a
    page still naming the alias are a page that had not settled."""
    page = _RewritingPage(then=PROFILE_RESOLVED_URL, evaluate_queue=[PROFILE_FIELDS, EXPERIENCE_CARDS])
    drive(page)

    await linkedin_my_profile(details="experience")

    assert page.addresses_at_each_read[0] == PROFILE_RESOLVED_URL, page.addresses_at_each_read


# ---------------------------------------------------------------------------
# 2. What does not move, or moves somewhere else
# ---------------------------------------------------------------------------


async def test_an_alias_that_never_moves_loads_nothing_more_and_says_so(drive, monkeypatch):
    monkeypatch.setattr(self_profile, "SELF_REWRITE_BOUND_S", SHORT_BOUND_S)
    page = _RewritingPage(then=None, evaluate_queue=[PROFILE_FIELDS, EXPERIENCE_CARDS])
    navigations = drive(page)

    started = time.monotonic()
    result = await linkedin_my_profile(details="experience")
    elapsed = time.monotonic() - started

    assert navigations == [PROFILE_ME_URL], result
    assert result["pages_loaded"] == 1, result
    assert result["public_identifier"] is None, result
    assert "could not resolve" in result["experience_note"], result
    assert result.get("self_alias_rewrite") == self_profile.REWRITE_NOT_WITHIN_BOUND, result
    _closed_wait_fields(result)
    assert elapsed < SHORT_BOUND_S + 2.0, elapsed


async def test_an_alias_that_moves_onto_the_signed_out_wall_is_the_wall(drive):
    page = _RewritingPage(then=AUTHWALL_URL, evaluate_queue=[PROFILE_FIELDS, EXPERIENCE_CARDS])
    navigations = drive(page)

    result = await linkedin_my_profile(details="experience")

    assert result.get("error") == "not_authenticated", result
    assert navigations == [PROFILE_ME_URL], result
    assert page.evaluations == [], "the page was read after it had moved onto the wall"


async def test_a_landing_on_his_member_path_is_not_waited_on(drive):
    """The long-standing server-side redirect: nothing to wait for, and the
    result says so in its own word."""
    page = ScriptedPage(
        evaluate_queue=[PROFILE_FIELDS, EXPERIENCE_CARDS],
        redirect_map={PROFILE_ME_URL: PROFILE_RESOLVED_URL},
    )
    navigations = drive(page)

    result = await linkedin_my_profile(details="experience")

    assert navigations == [PROFILE_ME_URL, server_module.PROFILE_DETAIL_URLS["experience"]]
    assert result.get("self_alias_rewrite") == self_profile.REWRITE_NOT_NEEDED, result
    assert result.get("self_alias_waited_ms") == 0, result


# ---------------------------------------------------------------------------
# 3. One wait, shared, and the page never supplies an address
# ---------------------------------------------------------------------------


def test_the_tool_waits_with_the_shared_wait_and_sleeps_on_nothing_of_its_own():
    source = inspect.getsource(linkedin_my_profile)
    assert "self_profile.awaits_rewrite(" in source
    assert "self_profile.await_rewrite(" in source
    assert "_landed_after_the_wait(" in source
    assert "asyncio.sleep" not in source and "wait_for_timeout" not in source


@pytest.mark.parametrize("then", [PROFILE_RESOLVED_URL, "https://www.linkedin.com/in/y/"])
async def test_wherever_the_alias_moves_every_navigation_is_a_constant(drive, then):
    page = _RewritingPage(then=then, evaluate_queue=[PROFILE_FIELDS, EXPERIENCE_CARDS])
    navigations = drive(page)

    await linkedin_my_profile(details="experience")

    constants = {PROFILE_ME_URL, *server_module.PROFILE_DETAIL_URLS.values()}
    assert navigations and set(navigations) <= constants, navigations
    assert then not in navigations
