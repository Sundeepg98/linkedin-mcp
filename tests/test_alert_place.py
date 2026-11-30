"""A job alert's PLACE -- read, matched, and composed -- lane deletes33's Round T, T4.

The team lead's ROUND_T_T4 note: the live lane measured two limits that block
his alert repoint. The search-alert pair refused any location before anything
loaded, and ``linkedin_job_alerts`` returned each facet's NAME, never its
value. "So no alert with a place can be set, matched before an unset, or
proven by a read-back."

WHAT IS HELD HERE:

1. THE READ (T4.1): each alert's facet VALUES come back as the href holds them,
   and its place's id when that value is LinkedIn's shape for one; the place's
   display text is UNMEASURED and comes back ``None``, never a guess.
2. THE MATCH (T4.3): an unset acts on EXACTLY ONE alert, matched by keyword AND
   place value, exactly; 0 or 2 and more refuse, and the tool refuses before
   any preview.
3. THE PLACE BY ID (T4.2): a ``geo_id`` is composed into the search the way the
   AI route's own links carry it, kept through the landing or refused -- and
   HELD before any load while ``GEO_ID_PENDING`` names the reads that would
   lift it. A place by NAME stays refused: the AI route was measured dropping
   one (live session 13, ``C-SRCH-2``).

EVERY VALUE HERE IS SYNTHETIC: invented keywords, and five-digit place ids under
the identity guard's six-digit line -- never his, and never a real place's.
NOTHING HERE REACHES LINKEDIN.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from linkedin_server import job_alerts_manager as jam
from linkedin_server import search_alert_switch as sas
from linkedin_server import server, writes
from tests.test_writes import browser_page  # noqa: F401 -- fixture

_LIVE11 = Path(__file__).parent / "fixtures" / "live11"
_WORDS = (_LIVE11 / "jobs_alerts_manager_words.html").read_text(encoding="ascii")
_ANCHOR = re.compile(r'href="https://www\.linkedin\.com/jobs/x/\?keywords=x(&amp;[^"]*)"')

#: Synthetic queries and place ids, one per row, in page order.
_QUERIES = ("example role one", "example role two", "example role three",
            "example role four", "example role five")
_PLACES = ("90001", "90002", "90001", "90003", "90004")


def _planted() -> str:
    """The capture with each row's keywords AND every reduced value planted:
    the distance 25, a date code, the place id, a salary code."""
    found = _ANCHOR.findall(_WORDS)
    assert len(found) == 5, len(found)
    rows = iter(zip(_QUERIES, _PLACES))

    def plant(match: "re.Match[str]") -> str:
        words, place = next(rows)
        tail = (match.group(1).replace("distance=x", "distance=25")
                .replace("f_TPR=x", "f_TPR=r604800").replace("geoId=x", f"geoId={place}")
                .replace("f_SAL=x", "f_SAL=f_SA_id_1"))
        return f'href="https://www.linkedin.com/jobs/search/?keywords={words.replace(" ", "+")}{tail}"'

    return _ANCHOR.sub(plant, _WORDS)


async def _refused(route) -> None:
    await route.abort()


async def _read(page, markup: str) -> dict:
    await page.route("**/*", _refused)
    await page.set_content(markup, wait_until="domcontentloaded")
    return await jam.read_alert_manager(page)


# ---------------------------------------------------------------------------
# 1. THE READ (T4.1)
# ---------------------------------------------------------------------------


async def test_each_facets_value_and_the_place_id_come_back_as_the_href_holds_them(browser_page):
    out = await _read(browser_page, _planted())
    alerts = out["alerts"]
    assert [a["search_keywords"] for a in alerts] == list(_QUERIES)
    assert [a["place"]["geo_id"] for a in alerts] == list(_PLACES)
    assert all(a["facet_values"]["distance"] == "25" for a in alerts)
    assert all(a["facet_values"]["geoId"] == a["place"]["geo_id"] for a in alerts)
    # A VALUE THE PAGE HOLDS EMPTY COMES BACK EMPTY: the capture's third row
    # draws ``f_SAL=`` with nothing after it.
    salaries = [a["facet_values"].get("f_SAL") for a in alerts if "f_SAL" in a["facets"]]
    assert "" in salaries and "f_SA_id_1" in salaries, salaries
    # THE PLACE'S DISPLAY TEXT IS NOT READ: unmeasured, said so, never guessed.
    assert all(a["place"]["text"] is None for a in alerts)
    assert out["place_text"] == jam.PLACE_TEXT_UNMEASURED
    # THE HREF ITSELF NEVER LEAVES -- only the values, each under its name.
    assert "geoId=" not in json.dumps(out) and "keywords=" not in json.dumps(out)


async def test_the_reduced_capture_yields_no_place_id(browser_page):
    """THE RED THE REDUCTION GIVES: every value of the tracked copy is ``x``,
    so no row has a place id -- ``x`` is not LinkedIn's shape for one."""
    words = _ANCHOR.sub(lambda m: m.group(0).replace("jobs/x/?keywords=x", "jobs/search/?keywords=a"),
                        _WORDS)
    out = await _read(browser_page, words)
    assert [a["place"]["geo_id"] for a in out["alerts"]] == [None] * 5
    assert all(a["facet_values"]["geoId"] == "x" for a in out["alerts"])


def test_a_place_id_is_ascii_digits_or_nothing_and_a_value_is_bounded():
    assert jam.place_id("90001") == "90001"
    for value in ("x", "", None, "9000 1", "９０", "1" * 21, 90001):
        assert jam.place_id(value) is None, value
    assert jam.facet_value(["a\x00b\x7fc"]) == "abc"
    assert len(jam.facet_value(["v" * 500])) == jam.MAX_VALUE_CHARS
    assert jam.facet_value([]) == "" and jam.facet_value(None) == ""


# ---------------------------------------------------------------------------
# 2. THE MATCH (T4.3)
# ---------------------------------------------------------------------------


def _alert(position: int, words: str, place: "str | None") -> dict:
    facets = ["distance"] + (["geoId"] if place is not None else [])
    values = {"distance": "25", **({"geoId": place} if place is not None else {})}
    return {"position": position, "search_keywords": words, "facets": facets,
            "facet_values": values, "place": {"geo_id": place, "text": None}}


ALERTS = [
    _alert(0, "example role one", "90001"),
    _alert(1, "example role one", "90002"),
    _alert(2, "example role two", "90001"),
    _alert(3, "example role two", "90001"),
    _alert(4, "example role three", None),
]


def test_exactly_one_alert_by_keyword_and_place_proceeds():
    one = jam.match_alert(ALERTS, keywords="example role one", geo_id="90002")
    assert one["proceed"] is True and one["matched"] == 1 and one["position"] == 1
    none_place = jam.match_alert(ALERTS, keywords="example role three", geo_id=None)
    assert none_place["proceed"] is True and none_place["position"] == 4


def test_zero_or_two_and_more_refuse():
    for words, place, matched in (
        ("example role one", "90009", 0),       # the words, another place
        ("example role two", "90001", 2),       # two alerts, the same place
        ("example role one", None, 0),          # no place asked, both carry one
        ("example role three", "90001", 0),     # a place asked, the alert has none
        ("Example Role One", "90001", 0),       # exact, never case-folded
        ("example role one ", "90001", 0),      # exact, never trimmed here
        ("example role nine", None, 0),
    ):
        verdict = jam.match_alert(ALERTS, keywords=words, geo_id=place)
        assert verdict["proceed"] is False and verdict["matched"] == matched, (words, place, verdict)
        assert verdict["position"] is None
        # COUNTS, NEVER THE WORDS OR THE ID.
        assert words.strip().lower() not in verdict["why"].lower()
        assert (place or "90001") not in verdict["why"]


def test_a_reading_that_is_not_a_list_matches_nothing():
    assert jam.match_alert(None, keywords="a", geo_id=None)["matched"] == 0
    assert jam.match_alert([None, "x"], keywords="a", geo_id=None)["matched"] == 0


class _NoBrowser:
    opened = 0

    def session(self):
        type(self).opened += 1
        raise AssertionError("a refused unset opened a browser session")


@pytest.fixture
def writes_on(monkeypatch):
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    yield
    writes.discard_all()


async def test_the_unset_refuses_before_any_preview_unless_exactly_one_matches(writes_on, monkeypatch):
    calls: list = []

    async def alerts():
        return ALERTS

    async def write_tool(action, target, token, **_kw):
        calls.append((action, target, token))
        return {"previewed": True}

    monkeypatch.setattr(server, "_alerts_for_match", alerts)
    monkeypatch.setattr(server, "_write_tool", write_tool)
    monkeypatch.setattr(server, "BROWSER", _NoBrowser())
    # NO PLACE ASKED, AND BOTH ALERTS WITH THESE WORDS CARRY ONE: refused.
    refused = await server.linkedin_unset_search_job_alert("example role one")
    assert refused["error"] == "alert_not_matched" and refused["performed"] is False
    assert "example role one" not in json.dumps(refused)
    # THE ONE ALERT WITH THESE WORDS AND NO PLACE: the preview proceeds.
    block = await server.linkedin_unset_search_job_alert("example role three")
    assert block["previewed"] is True and block["alert_matched"]["position"] == 4
    assert calls == [("unset_search_job_alert", "keywords=example+role+three", "")]


async def test_a_manager_that_did_not_land_matches_nothing_and_does_nothing(writes_on, monkeypatch):
    """The jobs home not kept: answered as linkedin_job_alerts answers it, with
    no preview, and the landing never published."""
    async def alerts():
        return None

    async def write_tool(*_a, **_kw):  # pragma: no cover - must not be called
        raise AssertionError("a preview ran after the manager did not land")

    monkeypatch.setattr(server, "_alerts_for_match", alerts)
    monkeypatch.setattr(server, "_write_tool", write_tool)
    out = await server.linkedin_unset_search_job_alert("example role three")
    assert out["error"] == "landed_elsewhere" and out["performed"] is False
    assert "url" not in out


async def test_writes_off_is_said_before_the_manager_is_read(monkeypatch):
    """The order ``_write_tool`` keeps: an act that could not happen spends no
    load on its match."""
    async def alerts():  # pragma: no cover - must not be called
        raise AssertionError("the manager was read with writes off")

    monkeypatch.delenv(writes.WRITES_FLAG, raising=False)
    monkeypatch.setattr(server, "_alerts_for_match", alerts)
    out = await server.linkedin_unset_search_job_alert("example role three")
    assert out["error"] == "writes_disabled" and out["performed"] is False


async def test_a_confirm_token_goes_straight_to_the_act(writes_on, monkeypatch):
    """The match is the PREVIEW's: a token was minted only on one, and the act
    re-reads the switch itself at the press."""
    async def alerts():  # pragma: no cover - must not be called
        raise AssertionError("the manager was read again at the confirm")

    async def write_tool(action, target, token, **_kw):
        return {"confirmed": token}

    monkeypatch.setattr(server, "_alerts_for_match", alerts)
    monkeypatch.setattr(server, "_write_tool", write_tool)
    out = await server.linkedin_unset_search_job_alert("example role three", confirm_token="t")
    assert out == {"confirmed": "t"}


# ---------------------------------------------------------------------------
# 3. THE PLACE BY ID (T4.2)
# ---------------------------------------------------------------------------


def test_a_place_id_is_checked_by_shape_and_never_repeated():
    assert sas.checked_geo_id("90001") == ("90001", "")
    assert sas.checked_geo_id("") == ("", "") and sas.checked_geo_id(None) == ("", "")
    for value in ("Bengal", "90 001", "９０", "1" * 21, 90001):
        digits, why = sas.checked_geo_id(value)
        assert digits is None and str(value) not in why, value


def test_a_place_id_is_held_before_any_load_while_its_reads_are_owed():
    query, why = sas.query_for("example role one", geo_id="90001")
    assert query is None and why == sas.GEO_ID_PENDING
    assert "R-T4-2" in why and "R-T4-3" in why
    # A PLACE BY NAME stays refused, on session 13's measurement.
    assert sas.query_for("example role one", location="a place")[1] == sas.PLACE_UNMEASURED
    # NO PLACE: the keyword search, as shipped.
    assert sas.query_for("example role one") == ("keywords=example+role+one", "")


def test_once_lifted_a_place_id_is_composed_and_must_survive_the_landing(monkeypatch):
    monkeypatch.setattr(sas, "GEO_ID_PENDING", None)
    query, why = sas.query_for("example role one", geo_id="90001")
    assert query == "keywords=example+role+one&geoId=90001", why
    assert sas.canonical(query) == (query, "")
    assert sas.describe(query)["geo_id"] == "90001"
    base = "https://www.linkedin.com/jobs/search-results/?"
    assert sas.landed_on_search(base + "keywords=example+role+one&geoId=90001&origin=x", query)
    # DROPPED OR CHANGED, the landing is another search.
    assert not sas.landed_on_search(base + "keywords=example+role+one", query)
    assert not sas.landed_on_search(base + "keywords=example+role+one&geoId=90002", query)


def test_a_placeless_search_that_gains_a_place_is_another_search():
    """REVIEW33C'S T4-1: a keywords-only target landing on a search that GAINED
    a geoId was accepted, so a placeless match could press the switch of the
    placed alert with the same keywords. Not reachable today -- none of his
    alerts is placeless -- and refused now."""
    query = "keywords=example+role+one"
    base = "https://www.linkedin.com/jobs/search-results/?"
    assert sas.landed_on_search(base + query + "&origin=x", query)
    assert not sas.landed_on_search(base + query + "&geoId=90001", query)
    # A target spelled by hand, or carrying a name AND an id, is refused.
    assert sas.canonical("geoId=90001&keywords=example+role+one")[0] is None
    assert sas.canonical("keywords=a&location=b&geoId=90001")[0] is None


def test_a_placeless_search_that_gains_a_place_by_name_is_another_search():
    """REVIEW33C'S NOTE ON THE T4-1 FIX, ordered before landing: on the CLASSIC
    path a place is a text ``location``, and a keywords-only target landing on
    a search that GAINED one, with no geoId, was accepted. A place gained by
    name is another search too, and is refused."""
    query = "keywords=example+role+one"
    classic = "https://www.linkedin.com/jobs/search/?"
    assert sas.landed_on_search(classic + query + "&origin=x", query)
    assert not sas.landed_on_search(classic + query + "&location=Example+Place", query)
    # The AI path is read by the same rule.
    ai = "https://www.linkedin.com/jobs/search-results/?"
    assert not sas.landed_on_search(ai + query + "&location=Example+Place", query)
    # FAIL-CLOSED, BY THE LINE AS ORDERED: a blank location refuses too, and so
    # does a place's text beside the id a placed target asked for. No target the
    # tools compose carries a location (a place by name is refused before any
    # load), so no landing that carries one is accepted.
    assert not sas.landed_on_search(classic + query + "&location=", query)
    placed = "keywords=example+role+one&geoId=90001"
    assert sas.landed_on_search(classic + placed, placed)
    assert not sas.landed_on_search(classic + placed + "&location=Example+Place", placed)


async def test_the_tools_hold_a_place_id_before_opening_anything(writes_on, monkeypatch):
    _NoBrowser.opened = 0
    monkeypatch.setattr(server, "BROWSER", _NoBrowser())

    async def alerts():  # pragma: no cover - must not be called
        raise AssertionError("a held place id read the manager")

    monkeypatch.setattr(server, "_alerts_for_match", alerts)
    for tool in (server.linkedin_set_search_job_alert, server.linkedin_unset_search_job_alert):
        out = await tool("example role one", geo_id="90001")
        assert out["error"] == "bad_argument" and out["performed"] is False
        assert sas.GEO_ID_PENDING in out["message"]
        # ONE closing sentence: the wrapper says it, the refusal does not.
        assert out["message"].count("Nothing was loaded") == 1
        # A PLACE BY NAME: refused on session 13's measurement, said once.
        named = await tool("example role one", location="Example City")
        assert "DROPPING" in named["message"] and "Example City" not in named["message"]
        assert named["message"].count("Nothing was loaded") == 1
        assert "keywords only" not in named["message"]
    assert _NoBrowser.opened == 0
