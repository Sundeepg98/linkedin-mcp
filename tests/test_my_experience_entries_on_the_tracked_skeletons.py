"""The shipped experience reader, run over the two tracked experience skeletons with the stripped path words put back.

``P D4``'s cell (lane rejudge29, 2026-11-29) asks, before the row's first fire,
for "an offline check over ``tests/fixtures/live11/in_me_experience.html`` and
``live12/in_me_experience.html``". Both are SKELETONS of his own
``/in/me/details/experience/`` page (live sessions 11 and 12): every path
segment the skeleton writer does not keep is ``x`` and every text node is
``x``. So the entry links read ``/in/me/details/x/edit/x/x/``, and the shipped
entry pattern, ``dom.PROFILE_DETAIL_ENTRY_HREF["experience"]``
(``/details/experience/edit/forms/(\\d+)``), counts NOTHING on them as they are
(section 1 holds that). A check that ran the reader over the skeleton as it
stands would pass for any reader that also read zero.

THE PLANT, AND WHAT IT FOLLOWS (read by shape on both skeletons, section 1):
each entry is drawn as TWO links, the entry's own (``tabindex="0"``, carrying
the card's text) and, after it, its pencil (``aria-disabled``, an
``aria-label`` and no text). ``dom.HARVEST_LINKED_CARDS_JS`` keys a card by the
pattern's captured form id, so the plant gives BOTH links of one entry ONE
synthetic form id, writes back the section word, and writes a synthetic role
into the entry link's first text node. Nothing else in the page changes, and
every value planted is synthetic.

WHAT IS CHECKED (section 2): the shipped reader counts the four entries the
skeleton draws, on both captures, and reads each card's own first line; the
count FOLLOWS THE PLANT (two entries planted, two counted; the education word
planted, nothing counted by the experience reader).

NOTHING HERE REACHES LINKEDIN: each page is ``set_content`` from a tracked
file, and every request it makes is aborted.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
import pytest_asyncio

from linkedin_server import dom

FIXTURES = Path(__file__).parent / "fixtures"
CAPTURES = ("live11", "live12")

#: The entry links as the skeleton writer left them.
SKELETON_HREF = "https://www.linkedin.com/in/me/details/x/edit/x/x/"

#: What each skeleton draws, read by shape (section 1 asserts it).
ENTRIES = 4

#: Synthetic form ids and roles. Nothing here is his.
FORM_ID_BASE = 9000
ROLE = "Synthetic Role {k}"

PLANT = """(cfg) => {
  const links = Array.from(document.querySelectorAll('a[href="' + cfg.href + '"]'));
  let k = 0;
  for (const a of links) {
    if (a.getAttribute('tabindex') === '0') {
      k += 1;
      if (k <= cfg.entries && cfg.role) {
        const walker = document.createTreeWalker(a, NodeFilter.SHOW_TEXT);
        let node;
        while ((node = walker.nextNode())) {
          if (node.nodeValue.trim()) { node.nodeValue = cfg.role.replace('{k}', String(k)); break; }
        }
      }
    }
    if (k >= 1 && k <= cfg.entries) {
      a.setAttribute('href', 'https://www.linkedin.com/in/me/details/' + cfg.section
        + '/edit/forms/' + String(cfg.base + k) + '/');
    }
  }
  return k;
}"""

SHAPES = """(href) => Array.from(document.querySelectorAll('a[href="' + href + '"]')).map((a) => ({
  entry: a.getAttribute('tabindex') === '0',
  pencil: a.getAttribute('aria-disabled') !== null && a.getAttribute('aria-label') !== null,
  has_text: !!a.innerText.trim(),
}))"""


def _markup(capture: str) -> str:
    return (FIXTURES / capture / "in_me_experience.html").read_text(encoding="utf-8")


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


async def _load(page: Any, capture: str) -> None:
    async def _refuse(route: Any) -> None:
        await route.abort()

    await page.route("**/*", _refuse)
    await page.set_content(_markup(capture), wait_until="domcontentloaded")


async def _planted(page: Any, capture: str, *, entries: int = ENTRIES, section: str = "experience",
                   role: str = ROLE) -> int:
    await _load(page, capture)
    return await page.evaluate(PLANT, {"href": SKELETON_HREF, "entries": entries, "section": section,
                                       "base": FORM_ID_BASE, "role": role})


# ---------------------------------------------------------------------------
# 1. The skeletons, as tracked
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("capture", CAPTURES)
def test_the_shipped_entry_pattern_matches_no_link_in_the_skeleton_file(capture):
    markup = _markup(capture)
    assert not re.search(dom.PROFILE_DETAIL_ENTRY_HREF["experience"], markup)
    assert markup.count(SKELETON_HREF) == 2 * ENTRIES


@pytest.mark.parametrize("capture", CAPTURES)
@pytest.mark.asyncio(loop_scope="module")
async def test_each_entry_is_drawn_twice_its_link_then_its_pencil(browser_page, capture):
    await _load(browser_page, capture)
    shapes = await browser_page.evaluate(SHAPES, SKELETON_HREF)
    assert len(shapes) == 2 * ENTRIES, shapes
    for entry, pencil in zip(shapes[0::2], shapes[1::2]):
        assert entry == {"entry": True, "pencil": False, "has_text": True}, shapes
        assert pencil == {"entry": False, "pencil": True, "has_text": False}, shapes


@pytest.mark.parametrize("capture", CAPTURES)
@pytest.mark.asyncio(loop_scope="module")
async def test_as_tracked_the_reader_counts_nothing_and_says_what_it_looked_at(browser_page, capture):
    await _load(browser_page, capture)
    reading = await dom.read_profile_detail_entries(browser_page, section="experience")
    assert reading["count"] == 0, reading["observed"]
    assert reading["observed"]["cards"] == 0
    assert reading["observed"]["main_chars"] > 0


# ---------------------------------------------------------------------------
# 2. Planted: the reader counts what the skeleton draws, and the count follows the plant
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("capture", CAPTURES)
@pytest.mark.asyncio(loop_scope="module")
async def test_planted_the_reader_counts_the_four_entries_and_reads_each_cards_own_line(browser_page, capture):
    assert await _planted(browser_page, capture) == ENTRIES
    reading = await dom.read_profile_detail_entries(browser_page, section="experience")
    assert reading["count"] == ENTRIES, reading["observed"]
    assert reading["entries"] == [ROLE.format(k=k) for k in range(1, ENTRIES + 1)]
    assert reading["observed"]["cards"] == ENTRIES
    assert reading["observed"]["cards_with_text"] == ENTRIES


@pytest.mark.parametrize("capture", CAPTURES)
@pytest.mark.asyncio(loop_scope="module")
async def test_the_count_follows_the_plant(browser_page, capture):
    await _planted(browser_page, capture, entries=2)
    reading = await dom.read_profile_detail_entries(browser_page, section="experience")
    assert reading["count"] == 2, reading["observed"]
    assert reading["entries"] == [ROLE.format(k=1), ROLE.format(k=2)]


@pytest.mark.parametrize("capture", CAPTURES)
@pytest.mark.asyncio(loop_scope="module")
async def test_another_sections_word_is_not_counted_as_experience(browser_page, capture):
    await _planted(browser_page, capture, section="education")
    reading = await dom.read_profile_detail_entries(browser_page, section="experience")
    assert reading["count"] == 0, reading["observed"]


@pytest.mark.parametrize("capture", CAPTURES)
@pytest.mark.asyncio(loop_scope="module")
async def test_the_count_does_not_wait_on_readable_text(browser_page, capture):
    """``count`` IS THE ANSWER AND ``entries`` IS THE EVIDENCE (the reader's
    own docstring). With the ids planted and the skeleton's own text left as
    it is -- one character, the same in every card -- the four cards are still
    four, while their names collapse to one."""
    await _planted(browser_page, capture, role="")
    reading = await dom.read_profile_detail_entries(browser_page, section="experience")
    assert reading["count"] == ENTRIES, reading["observed"]
    assert reading["observed"]["cards"] == ENTRIES
    assert len(reading["entries"]) == 1, reading["observed"]
