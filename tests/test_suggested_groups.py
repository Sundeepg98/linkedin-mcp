"""The groups LinkedIn SUGGESTS on his Groups page, as Group records (lane build32, census N 162).

THE MARKUP IS SESSION 15'S OWN: ``tests/fixtures/rc/groups_root.html``, the
tracked copy of load 10's keyed skeleton (capture queue ``C-GROUPS-ROOT-1``),
written by ``scripts/_build_rc_skeletons.py`` through the live harness's own
``tracked_copy``. Every text is ``x`` unless it is a furniture word, and every
group link reads ``/groups/x``: so each card is PLANTED with a synthetic id
and title by an asserted edit before a record can come back, and the count
follows the plant.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from linkedin_server import people_data, recommendation_cards as cards
from linkedin_server.server import linkedin_suggested_groups
from tests.test_job_search_route import _MarkupPage
from tests.test_tools import drive  # noqa: F401 - drive is used by injection

REPO = Path(__file__).resolve().parent.parent
FIXTURE = REPO / "tests" / "fixtures" / "rc" / "groups_root.html"
BUILDER = REPO / "scripts" / "_build_rc_skeletons.py"
CARD = '<li class="artdeco-list__item groups-recommendations__item">'
CARD_LINK = 'href="https://www.linkedin.com/groups/x"'
CARD_TITLE = 'class="artdeco-entity-lockup__title ember-view">\nx\n'
OWN_LINK = 'href="/groups/x/"'
IDS = ["7000000%d" % n for n in range(1, 6)]
TITLES = ["Suggested Group %d" % n for n in range(1, 6)]


def _html() -> str:
    return FIXTURE.read_text(encoding="ascii")


def _split(markup: str) -> list[str]:
    head, *rest = markup.split(CARD)
    assert len(rest) == 5, len(rest)
    return [head] + rest


def planted(markup: str = None, *, ids=IDS, titles=TITLES) -> str:
    """Each card's link and title planted, asserted once per card."""
    parts = _split(_html() if markup is None else markup)
    out = [parts[0]]
    for part, digits, title in zip(parts[1:], ids, titles):
        assert part.count(CARD_LINK) == 1 and part.count(CARD_TITLE) == 1
        part = part.replace(CARD_LINK, 'href="https://www.linkedin.com/groups/%s/?trk=x"' % digits)
        part = part.replace(CARD_TITLE, 'class="artdeco-entity-lockup__title ember-view">\n%s\n' % title)
        out.append(part)
    return CARD.join(out)


def read(markup: str) -> dict:
    return cards.suggested_groups(markup)


# ---------------------------------------------------------------------------
# 1. The capture, as it stands and planted
# ---------------------------------------------------------------------------


def test_the_capture_draws_five_suggestion_cards_and_no_record_until_planted():
    reading = read(_html())
    assert reading["section_drawn"] is True
    assert reading["suggestions"] == []
    assert reading["denominators"]["cards_seen"] == 5
    assert reading["denominators"]["skipped"]["no_single_group_link"] == 5


def test_each_planted_card_comes_back_as_a_group_record_in_page_order():
    reading = read(planted())
    assert [r["title"] for r in reading["suggestions"]] == TITLES
    assert [r["link"] for r in reading["suggestions"]] == [
        "https://www.linkedin.com/groups/%s/" % digits for digits in IDS]
    for record in reading["suggestions"]:
        assert set(record) == people_data.TITLE_SHAPE
        assert people_data.as_record(record) is not None
    assert reading["denominators"]["returned"] == 5


def test_his_own_groups_are_never_returned():
    markup = planted()
    assert markup.count(OWN_LINK) == 5
    markup = markup.replace(OWN_LINK, 'href="/groups/6000000%d/"' % 9)
    links = [r["link"] for r in read(markup)["suggestions"]]
    assert all("6000000" not in link for link in links)
    assert len(links) == 5


def test_a_suggestion_card_outside_the_suggestion_section_is_not_read():
    """Found by a mutant that walked the whole page: a card of the same class
    anywhere else (here, planted into his own groups' list) is not a
    suggestion."""
    stray = (CARD + '<a href="/groups/79999999/">y</a>'
             '<div class="artdeco-entity-lockup__title">Planted Stray Group</div></li>')
    markup = planted()
    main_list = '<ul class="artdeco-list artdeco-list--offset-2">'
    assert markup.count(main_list) == 1
    markup = markup.replace(main_list, main_list + stray, 1)
    reading = read(markup)
    assert "Planted Stray Group" not in repr(reading)
    assert reading["denominators"]["cards_seen"] == 5


def test_the_hidden_label_is_never_read():
    markup = planted()
    hidden = '<span class="visually-hidden">\nx\n'
    assert markup.count(hidden) >= 5
    markup = markup.replace(hidden, '<span class="visually-hidden">\nPlanted Hidden Label\n')
    assert "Planted Hidden Label" not in repr(read(markup))


# ---------------------------------------------------------------------------
# 2. Each skip, by its closed reason
# ---------------------------------------------------------------------------


def test_a_card_with_two_titles_is_skipped():
    parts = _split(planted())
    parts[2] = parts[2].replace("</li>", '<div class="artdeco-entity-lockup__title">Second</div></li>', 1)
    reading = read(CARD.join(parts))
    assert reading["denominators"]["skipped"]["no_single_title"] == 1
    assert len(reading["suggestions"]) == 4


def test_a_card_linking_two_groups_is_skipped():
    parts = _split(planted())
    parts[3] = parts[3].replace("</li>", '<a href="/groups/80000001/">y</a></li>', 1)
    reading = read(CARD.join(parts))
    assert reading["denominators"]["skipped"]["no_single_group_link"] == 1


def test_a_slug_link_is_no_group_link():
    markup = planted(ids=["7000000a", "70000002", "70000003", "70000004", "70000005"])
    reading = read(markup)
    assert reading["denominators"]["skipped"]["no_single_group_link"] == 1
    assert len(reading["suggestions"]) == 4


def test_a_group_drawn_twice_is_returned_once():
    markup = planted(ids=["70000001", "70000001", "70000003", "70000004", "70000005"])
    reading = read(markup)
    assert reading["denominators"]["skipped"]["duplicate_group"] == 1
    assert len(reading["suggestions"]) == 4


def test_an_empty_title_is_skipped():
    markup = planted(titles=["Suggested Group 1", " ", "Suggested Group 3", "Suggested Group 4", "Suggested Group 5"])
    assert read(markup)["denominators"]["skipped"]["empty_title"] == 1


def test_the_cap_is_counted(monkeypatch):
    monkeypatch.setattr(cards, "MAX_SUGGESTIONS", 2)
    reading = read(planted())
    assert len(reading["suggestions"]) == 2
    assert reading["denominators"]["skipped"]["beyond_the_cap"] == 3


def test_no_section_reads_not_drawn():
    markup = _html().replace("groups-listing__recommendations", "x-restyled")
    reading = read(markup)
    assert reading["section_drawn"] is False and reading["suggestions"] == []


@pytest.mark.parametrize("markup", [None, 7, "", "<li class=", "<section"])
def test_unreadable_markup_never_raises(markup):
    assert read(markup)["suggestions"] == []


def test_every_skip_reason_is_a_closed_literal():
    reading = read(planted())
    assert tuple(reading["denominators"]["skipped"]) == cards.SKIP_REASONS


# ---------------------------------------------------------------------------
# 3. The fixture: the builder's alphabet, and the repository's privacy patterns
# ---------------------------------------------------------------------------


def _builder():
    spec = importlib.util.spec_from_file_location("_build_rc_skeletons", BUILDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_committed_copies_pass_the_builders_alphabet():
    builder = _builder()
    for name in builder.SPEC:
        copy = (REPO / "tests" / "fixtures" / "rc" / (name + ".html")).read_text(encoding="ascii")
        assert builder.verify(copy, builder.SPEC[name][2]) == [], name


@pytest.mark.parametrize(
    "old, new",
    [
        (CARD_TITLE, 'class="artdeco-entity-lockup__title ember-view">\nPlanted Person\n'),
        (CARD_LINK, 'href="https://www.linkedin.com/groups/planted-slug-group"'),
        (CARD_TITLE, 'class="artdeco-entity-lockup__title ember-view">\n{L5D0n5:0123abcd}\n'),
        ('aria-labelledby="', 'data-planted="Planted Person" aria-labelledby="'),
    ],
)
def test_the_alphabet_check_refuses_a_planted_value(old, new):
    markup = _html()
    assert old in markup
    assert _builder().verify(markup.replace(old, new, 1)) != []


def test_the_fixture_passes_the_repositorys_fixture_privacy_patterns():
    """The top-level guards' patterns, applied by NAME: their glob does not reach ``rc/``."""
    from tests.test_sdui_surfaces_fixture import _ALLOWED_OPAQUE_IDS, _OPAQUE_ID_PATTERNS

    for path in sorted((REPO / "tests" / "fixtures" / "rc").glob("*.html")):
        html = path.read_text(encoding="ascii")
        for token in ("li_at", "JSESSIONID", "csrfToken", "Bearer "):
            assert token not in html, (path.name, token)
        for label, pattern in _OPAQUE_ID_PATTERNS:
            for match in pattern.finditer(html):
                tail = html[match.start(): match.start() + 120]
                assert _ALLOWED_OPAQUE_IDS.search(tail), (path.name, label, tail[:90])
    planted_id = "urn" + ":li:" + "fsd_profile:" + "ACo" + "AA" + "PLANTED" * 4 + "0001"
    assert any(
        not _ALLOWED_OPAQUE_IDS.search(planted_id[m.start(): m.start() + 120])
        for _label, pattern in _OPAQUE_ID_PATTERNS for m in pattern.finditer(planted_id)
    )


# ---------------------------------------------------------------------------
# 4. At the tool: one load, nothing pressed
# ---------------------------------------------------------------------------


async def test_the_tool_reads_the_suggestions_in_one_load(drive):
    page = _MarkupPage(evaluate_result=[], html=planted())
    navigations = drive(page)

    result = await linkedin_suggested_groups()

    assert result["ok"] is True, result
    assert navigations == ["https://www.linkedin.com/groups/"]
    assert result["pages_loaded"] == 1
    assert [r["title"] for r in result["suggestions"]] == TITLES


async def test_the_tool_on_an_unreadable_page_reads_no_section(drive):
    page = _MarkupPage(evaluate_result=[], html=None)
    drive(page)
    result = await linkedin_suggested_groups()
    assert result["ok"] is True and result["section_drawn"] is False
