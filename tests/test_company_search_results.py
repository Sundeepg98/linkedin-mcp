"""THE COMPANIES SEARCH RETURNS WHAT IT FOUND -- each organisation's name and the Page link it drew, as records, each rule shown failing.

THE RULING. ``ORG-SEARCH-RESULT-CARRIES-ITS-DRAWN-LINK`` (the orchestrator,
2026-11-28), amending ``ORG-NAME-AT-RUNTIME-LINK-IF-NUMERIC`` for search results
only: "A companies-search result returns at runtime each organisation's name and
the /company/<segment>/ link LinkedIn drew, in a declared organisation record,
as untrusted third-party text: sanitised, canonicalised to the Page root, never
assembled, stored, logged or navigated, a member address refused; every other
organisation record keeps the numeric-only link." Census row ``N 104``.

THE READER is ``search_vertical_results.read_company_results``, reached by
``linkedin_search_companies``; the record is ``people_data.OrganisationResult``.

THE FIXTURE is the live lane's tracked copy, ``tests/fixtures/live2/n104.html``
(session 2: every text one ``x``, every value segment one ``x``). Its SOURCE
nesting -- a company link wrapping its result's list item -- is what the live
page builds, and HTML's parser cannot keep it (section 1 shows it losing every
card). So the copy is read with ``scripts/_build_named_profile_skeleton.py``'s
parser, which keeps a link inside a link as written, and written as XHTML with
DECLARED SYNTHETIC VALUES planted per result -- a name and a slug no
organisation has -- then loaded through an XML parser. No drawn slug and no
real name is in this file, the fixture or any output: the ruling's reopener is
"a drawn organisation slug in a tracked file, test, CI log or console line".

EVERY BROWSER HERE IS HEADLESS AND LOADS NOTHING: each page aborts every network
request, and no page is ever given an address.

    1  the reader over the capture, and the loader's necessity
    2  the record and the drawn link's canonical form
    3  the rules a card must pass, each shown failing
    4  never stored, never logged, one page, the cap
    5  the tool end to end
"""

from __future__ import annotations

import ast
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import pytest
import pytest_asyncio

from linkedin_server import browser as browser_module
from linkedin_server import people_data, search_vertical_results as svr
from linkedin_server import server as server_module
from linkedin_server.config import logger as package_logger

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import _build_named_profile_skeleton as named  # noqa: E402 -- the source-nesting parser

CAPTURE = REPO / "tests" / "fixtures" / "live2" / "n104.html"
IN_MODULE_LOOP = pytest.mark.asyncio(loop_scope="module")

#: The DECLARED SYNTHETIC VALUES planted per company result, in document order.
#: Nine results on the capture.
SLUGS = tuple(f"example-organisation-{n}" for n in range(1, 10))
NAMES = tuple(f"Synthetic Organisation {word}" for word in (
    "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"))
LINKS = tuple(f"https://www.linkedin.com/company/{slug}/" for slug in SLUGS)
#: The one card whose own link is not a company link: its inner company links
#: get a slug of their own, which must never come back.
OTHER_SLUG = "example-organisation-other"


def _company(node: Any) -> bool:
    return isinstance(node, named.Node) and node.tag == "a" and "/company/" in (node.get("href") or "")


def _xhtml_with_plants() -> str:
    """The capture, in its SOURCE nesting, as XHTML, each result's company
    links and names replaced by the declared synthetic values above."""
    tree = named.Tree()
    tree.feed(CAPTURE.read_text(encoding="utf-8"))
    tree.close()
    nodes = [n for n in named.walk(tree.root) if isinstance(n, named.Node)]
    plant_href: dict[int, str] = {}
    plant_text: dict[int, str] = {}
    results = [a for a in nodes if _company(a)
               and any(n.get("role") == "listitem" for n in named.walk(a) if isinstance(n, named.Node))]
    assert len(results) == len(SLUGS), len(results)
    for card, slug, name in zip(results, SLUGS, NAMES):
        for link in (n for n in named.walk(card) if _company(n)):
            plant_href[id(link)] = f"https://www.linkedin.com/company/{slug}/"
            if any(isinstance(c, named.Text) for c in link.children):
                plant_text[id(link)] = name
    for link in (n for n in nodes if _company(n) and id(n) not in plant_href):
        plant_href[id(link)] = f"https://www.linkedin.com/company/{OTHER_SLUG}/"
    body = next(n for n in nodes if n.tag == "body")
    out: list[str] = []

    def write(node: Any) -> None:
        if isinstance(node, named.Text):
            out.append(named.escape(node.text))
            return
        attrs = []
        for key, value in node.attrs:
            if value is None:
                value = key
            if key == "href" and id(node) in plant_href:
                value = plant_href[id(node)]
            attrs.append(' %s="%s"' % (key, named.escape(value, quote=True)))
        if node.tag in named.VOID:
            out.append("<%s%s />" % (node.tag, "".join(attrs)))
            return
        out.append("<%s%s>" % (node.tag, "".join(attrs)))
        if id(node) in plant_text:
            out.append(named.escape(plant_text[id(node)]))
        elif node.tag != "svg":
            for child in node.children:
                write(child)
        out.append("</%s>" % node.tag)

    write(body)
    return '<html xmlns="http://www.w3.org/1999/xhtml">' + "".join(out) + "</html>"


XHTML = _xhtml_with_plants()

#: Imports XHTML through an XML parser, keeping each link-in-a-link.
LOADER = """(xml) => {
  const doc = new DOMParser().parseFromString(xml, 'application/xhtml+xml');
  if (doc.getElementsByTagName('parsererror').length) return -1;
  const body = doc.getElementsByTagName('body')[0];
  document.body.replaceChildren(
    ...Array.from(body.childNodes).map((node) => document.importNode(node, true)));
  return document.querySelectorAll('a a').length;
}"""


@pytest_asyncio.fixture(scope="module", loop_scope="module")
async def _browser():
    playwright = pytest.importorskip("playwright.async_api")
    async with playwright.async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        try:
            yield browser
        finally:
            await browser.close()


@pytest_asyncio.fixture(loop_scope="module")
async def browser_page(_browser):
    context = await _browser.new_context()
    try:
        yield await context.new_page()
    finally:
        await context.close()


async def _load(page: Any, *, mutate: str = "", via_html_parser: bool = False) -> None:
    async def _refuse(route: Any) -> None:
        await route.abort()

    await page.route("**/*", _refuse)
    if via_html_parser:
        await page.set_content(CAPTURE.read_text(encoding="utf-8"), wait_until="domcontentloaded")
    else:
        await page.set_content("<html><body></body></html>")
        nested = await page.evaluate(LOADER, XHTML)
        assert nested > 0, "the XML loader could not keep the nesting"
    if mutate:
        await page.evaluate(mutate)


async def _read(page: Any, **load: Any) -> dict[str, Any]:
    await _load(page, **load)
    return await svr.read_company_results(page)


def _zero_skips() -> dict[str, int]:
    return {reason: 0 for reason in svr.COMPANY_SKIP_REASONS}


#: The first company result's card, its name link, and the card's list item.
_FIRST_CARD = (
    "document.querySelectorAll('a[href*=\"/company/example-organisation-1/\"]')[0]"
)
_FIRST_NAME = (
    "document.querySelector('[role=\"listitem\"] p a[href*=\"/company/example-organisation-1/\"]')"
)


# ---------------------------------------------------------------------------
# 1. The reader over the capture, and the loader's necessity
# ---------------------------------------------------------------------------


@IN_MODULE_LOOP
async def test_the_reader_returns_each_company_result_as_a_record(browser_page):
    result = await _read(browser_page)
    assert set(result) == {"organisations", "organisations_denominators"}
    assert [r["drawn_link"] for r in result["organisations"]] == list(LINKS)
    assert [r["organisation"] for r in result["organisations"]] == list(NAMES)
    assert result["organisations_denominators"] == {
        "result_cards_seen": 9,
        "result_cards_attempted": 9,
        "returned": 9,
        "skipped": _zero_skips(),
        "failed": {},
        # The tenth list item: a card whose own link is not a company link.
        "list_items_outside_a_company_result": 1,
    }
    assert OTHER_SLUG not in repr(result)


@IN_MODULE_LOOP
async def test_THIS_CONTROL_CAN_FAIL_the_html_parser_loses_every_card(browser_page):
    """What ``set_content`` makes of the capture: each wrapping company link
    closed at the link inside it, so no company link holds a list item and the
    reader finds no card -- as it must on a page drawn differently."""
    result = await _read(browser_page, via_html_parser=True)
    assert result["organisations"] == []
    assert result["organisations_denominators"]["result_cards_seen"] == 0
    assert result["organisations_denominators"]["list_items_outside_a_company_result"] == 10


# ---------------------------------------------------------------------------
# 2. The record and the drawn link's canonical form
# ---------------------------------------------------------------------------


@IN_MODULE_LOOP
async def test_every_record_is_exactly_the_search_organisation_shape(browser_page):
    result = await _read(browser_page)
    for record in result["organisations"]:
        assert frozenset(record) == people_data.SEARCH_ORGANISATION_SHAPE
        assert record[people_data.UNTRUSTED_KEY] == people_data.UNTRUSTED_NOTE
        assert type(people_data.as_record(record)) is people_data.OrganisationResult
        assert people_data.text_fields(record) == frozenset({"organisation", "drawn_link"})


def test_every_other_organisation_record_keeps_the_numeric_only_link():
    with pytest.raises(ValueError):
        people_data.Organisation(name="Synthetic Organisation One", link=LINKS[0])
    assert people_data.canonical_organisation_link(LINKS[0]) is None
    # The organisation shape with a slug link is not a record, so a guard reads
    # it as an ordinary dict whose page text is a leak.
    assert people_data.as_record({
        "organisation": "Synthetic Organisation One", "link": LINKS[0],
        people_data.UNTRUSTED_KEY: people_data.UNTRUSTED_NOTE,
    }) is None


@pytest.mark.parametrize("drawn, root", [
    ("https://www.linkedin.com/company/example-organisation-1/", LINKS[0]),
    ("https://www.linkedin.com/company/example-organisation-1", LINKS[0]),
    ("/company/example-organisation-1/", LINKS[0]),
    ("https://www.linkedin.com/company/example-organisation-1/life/", LINKS[0]),
    ("https://www.linkedin.com/company/example-organisation-1/?trk=x#y", LINKS[0]),
    ("https://linkedin.com/company/example-organisation-1/", LINKS[0]),
    # A numeric segment is a drawn segment too: one of the invented ids the
    # identity guard declares (tests/test_no_committed_identity.py).
    ("https://www.linkedin.com/company/5417062/", "https://www.linkedin.com/company/5417062/"),
])
def test_a_drawn_link_is_reduced_to_its_page_root(drawn, root):
    assert people_data.canonical_drawn_organisation_link(drawn) == root


@pytest.mark.parametrize("drawn", [
    "https://www.linkedin.com/in/example-member/",
    "/in/example-member/",
    "https://www.linkedin.com/company/",
    "https://www.linkedin.com/company/../in/example-member/",
    "https://www.linkedin.com/company/%2e%2e/in/example-member/",
    "https://www.linkedin.com/company/example.organisation/",
    "https://www.linkedin.com/companyx/example-organisation-1/",
    "https://www.linkedin.com/school/example-organisation-1/",
    "https://example.com/company/example-organisation-1/",
    "javascript:alert(1)",
    "",
    None,
])
def test_a_drawn_link_that_is_not_a_company_page_is_refused(drawn):
    assert people_data.canonical_drawn_organisation_link(drawn) is None


def test_the_record_refuses_an_unsanitised_name_and_a_raw_link():
    with pytest.raises(ValueError):
        people_data.OrganisationResult(name="Synthetic​ Organisation", drawn_link=LINKS[0])
    with pytest.raises(ValueError):
        people_data.OrganisationResult(name="Synthetic Organisation One", drawn_link=LINKS[0] + "life/")
    assert people_data.OrganisationResult.from_page(name="  ", href=LINKS[0]) is None
    assert people_data.OrganisationResult.from_page(name="Synthetic", href="/in/example-member/") is None


# ---------------------------------------------------------------------------
# 3. The rules a card must pass, each shown failing
# ---------------------------------------------------------------------------


@IN_MODULE_LOOP
async def test_a_card_drawing_a_member_address_is_refused_whole(browser_page):
    """A MEMBER ADDRESS IS REFUSED (the ruling): a card with a member's link in
    it is not read, so no person's address can ride an organisation record."""
    mutate = (
        f"(() => {{ const a = document.createElement('a'); a.href = '/in/example-member/';"
        f" a.textContent = 'x'; {_FIRST_CARD}.querySelector('[role=\"listitem\"]').appendChild(a); }})()"
    )
    result = await _read(browser_page, mutate=mutate)
    assert [r["drawn_link"] for r in result["organisations"]] == list(LINKS[1:])
    assert result["organisations_denominators"]["skipped"]["member_address_in_card"] == 1
    assert "example-member" not in repr(result)


@IN_MODULE_LOOP
async def test_a_name_link_to_another_organisation_is_skipped(browser_page):
    mutate = f"{_FIRST_NAME}.setAttribute('href', '/company/example-organisation-elsewhere/')"
    result = await _read(browser_page, mutate=mutate)
    assert result["organisations_denominators"]["skipped"]["name_is_another_organisation"] == 1
    assert "example-organisation-elsewhere" not in repr(result)
    assert len(result["organisations"]) == 8


@IN_MODULE_LOOP
async def test_a_name_holding_nested_text_is_skipped(browser_page):
    mutate = (
        f"(() => {{ const s = document.createElement('span'); s.textContent = 'x';"
        f" {_FIRST_NAME}.appendChild(s); }})()"
    )
    result = await _read(browser_page, mutate=mutate)
    assert result["organisations_denominators"]["skipped"]["name_has_nested_text"] == 1
    assert len(result["organisations"]) == 8


@IN_MODULE_LOOP
async def test_a_hidden_card_is_not_read(browser_page):
    mutate = f"{_FIRST_CARD}.style.display = 'none'"
    result = await _read(browser_page, mutate=mutate)
    assert result["organisations_denominators"]["skipped"]["not_visible"] == 1
    assert NAMES[0] not in repr(result)


@IN_MODULE_LOOP
async def test_a_card_hidden_while_its_name_shows_is_not_read(browser_page):
    """THE CARD'S OWN VISIBILITY, apart from its name's: a hidden card whose
    name is styled back into view is still a card the page does not show."""
    mutate = (
        f"(() => {{ {_FIRST_CARD}.style.visibility = 'hidden';"
        f" {_FIRST_NAME}.style.visibility = 'visible'; }})()"
    )
    result = await _read(browser_page, mutate=mutate)
    assert result["organisations_denominators"]["skipped"]["not_visible"] == 1
    assert NAMES[0] not in repr(result)


@IN_MODULE_LOOP
async def test_a_card_with_no_name_link_is_skipped(browser_page):
    mutate = f"{_FIRST_NAME}.remove()"
    result = await _read(browser_page, mutate=mutate)
    assert result["organisations_denominators"]["skipped"]["no_name_link"] == 1


@IN_MODULE_LOOP
async def test_two_cards_drawing_one_page_return_it_once(browser_page):
    mutate = (
        "document.querySelectorAll('a[href*=\"/company/example-organisation-2/\"]')"
        ".forEach((a) => a.setAttribute('href', '/company/example-organisation-1/'))"
    )
    result = await _read(browser_page, mutate=mutate)
    assert result["organisations_denominators"]["skipped"]["already_returned"] == 1
    assert [r["drawn_link"] for r in result["organisations"]].count(LINKS[0]) == 1


class _Handle:
    """A card handle whose href answers differently on successive reads."""

    def __init__(self, hrefs: list[str], name: Any = None) -> None:
        self._hrefs = list(hrefs)
        self._name = name

    async def get_attribute(self, key: str) -> Any:
        assert key == "href"
        return self._hrefs.pop(0) if len(self._hrefs) > 1 else self._hrefs[0]

    async def query_selector(self, selector: str) -> Any:
        return self._name if selector == svr.COMPANY_NAME_LINK else None

    async def query_selector_all(self, selector: str) -> list:
        return []

    async def is_visible(self) -> bool:
        return True

    async def inner_text(self) -> str:
        return NAMES[0]


@IN_MODULE_LOOP
async def test_a_card_whose_link_moved_while_it_was_read_is_skipped():
    # The card answers its own page first, and another after the name's text.
    name = _Handle([LINKS[0]])
    card = _Handle([LINKS[0], LINKS[1]], name=name)
    assert await svr._read_company_card(card) == "changed_while_read"
    # CONTROL: the same card whose link holds still is read.
    steady = _Handle([LINKS[0]], name=_Handle([LINKS[0]]))
    assert type(await svr._read_company_card(steady)) is people_data.OrganisationResult


# ---------------------------------------------------------------------------
# 4. Never stored, never logged, one page, the cap
# ---------------------------------------------------------------------------


@IN_MODULE_LOOP
async def test_nothing_the_page_drew_reaches_a_log(browser_page, caplog):
    caplog.set_level(logging.DEBUG)
    package_logger.setLevel(logging.DEBUG)
    result = await _read(browser_page)
    assert len(result["organisations"]) == 9
    logged = "\n".join(record.getMessage() for record in caplog.records)
    for planted in (*NAMES, *SLUGS):
        assert planted not in logged


@IN_MODULE_LOOP
async def test_the_cap_bounds_the_cards_read(browser_page, monkeypatch):
    monkeypatch.setattr(svr, "MAX_RESULTS_READ", 3)
    result = await _read(browser_page)
    denominators = result["organisations_denominators"]
    assert denominators["result_cards_seen"] == 9
    assert denominators["result_cards_attempted"] == 3
    assert [r["drawn_link"] for r in result["organisations"]] == list(LINKS[:3])


def test_the_companies_reader_keeps_no_module_level_container():
    """NEVER STORED: no list, dict or set at module level, the companies
    section included, so nothing a page drew can outlive the call."""
    tree = ast.parse((REPO / "linkedin_server" / "search_vertical_results.py").read_text(encoding="utf-8"))
    for node in tree.body:
        value = getattr(node, "value", None)
        assert not isinstance(value, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp)), (
            ast.dump(node)[:120])


def test_the_reader_presses_and_navigates_nothing():
    source = (REPO / "linkedin_server" / "search_vertical_results.py").read_text(encoding="utf-8")
    section = source.split("# COMPANIES (lane build30", 1)[1]
    for verb in (".click(", ".press(", ".fill(", ".goto(", ".evaluate(", ".hover(", ".tap(", "set_input_files"):
        assert verb not in section, verb


# ---------------------------------------------------------------------------
# 5. The tool end to end
# ---------------------------------------------------------------------------


async def _drive_tool(page: Any, keywords: str) -> dict[str, Any]:
    calls: list[str] = []

    @asynccontextmanager
    async def fake_session(*args: Any, **more: Any):
        yield page

    async def fake_goto(target: Any, url: str, **more: Any) -> str:
        calls.append(url)
        return url

    original = browser_module.BROWSER.session, browser_module.BROWSER.goto
    browser_module.BROWSER.session = fake_session
    browser_module.BROWSER.goto = fake_goto
    try:
        envelope = await server_module.linkedin_search_companies(keywords)
    finally:
        browser_module.BROWSER.session, browser_module.BROWSER.goto = original
    envelope["_gotos"] = list(calls)
    return envelope


@IN_MODULE_LOOP
async def test_the_tool_loads_one_composed_page_and_returns_the_records(browser_page):
    await _load(browser_page)
    envelope = await _drive_tool(browser_page, "example keyword")
    assert envelope["ok"] is True, envelope
    # ONE navigation, the composed search: no result link is ever opened.
    assert envelope["_gotos"] == [
        "https://www.linkedin.com/search/results/companies/?keywords=example+keyword"
    ]
    assert envelope["pages_loaded"] == 1
    assert envelope["landed_where_it_was_sent"] is True
    assert envelope["landed_on_the_vertical"] is True
    assert envelope["query_applied"] == {"keywords": 1}
    assert [r["drawn_link"] for r in envelope["organisations"]] == list(LINKS)
    assert "example keyword" not in repr({k: v for k, v in envelope.items() if k != "_gotos"})


async def _refused_without_a_session(keywords: str) -> tuple[dict[str, Any], list]:
    calls: list[str] = []

    @asynccontextmanager
    async def no_session(*args: Any, **kwargs: Any):  # pragma: no cover - must not run
        calls.append("session")
        raise AssertionError("a refused search opened a session")
        yield None

    async def no_goto(*args: Any, **kwargs: Any) -> str:  # pragma: no cover - must not run
        calls.append("goto")
        raise AssertionError("a refused search navigated")

    original = browser_module.BROWSER.session, browser_module.BROWSER.goto
    browser_module.BROWSER.session, browser_module.BROWSER.goto = no_session, no_goto
    try:
        envelope = await server_module.linkedin_search_companies(keywords)
    finally:
        browser_module.BROWSER.session, browser_module.BROWSER.goto = original
    return envelope, calls


@IN_MODULE_LOOP
@pytest.mark.parametrize("keywords", ["", "   "])
async def test_the_tool_refuses_a_missing_keyword_before_any_page(keywords):
    envelope, calls = await _refused_without_a_session(keywords)
    assert envelope["ok"] is False and envelope["refused"] == "keywords_required"
    assert envelope["pages_loaded"] == 0 and calls == []


@IN_MODULE_LOOP
async def test_a_keyword_the_read_boundary_refuses_loads_nothing():
    envelope, calls = await _refused_without_a_session("password reset")
    assert envelope["ok"] is False
    assert envelope["error"] == "refused_by_the_read_boundary"
    assert envelope["pages_loaded"] == 0 and calls == []
    assert "password reset" not in repr(envelope)


def test_the_landing_verdict_takes_the_companies_word():
    settled = server_module._settled_on_the_vertical
    assert settled("https://www.linkedin.com/search/results/companies/?keywords=x", "companies")
    assert not settled("https://www.linkedin.com/search/results/people/?keywords=x", "companies")
    assert not settled("https://www.linkedin.com/company/example-organisation-1/", "companies")
