"""Read the GROUPS, the EVENTS and the COMPANIES a vertical search results page draws, as records.

The COMPANIES reader (lane build30, 2026-11-29, census ``N 104``) is the
section of the same name at the end of this module, with its own ruling,
capture and record type; everything below until then is the groups and
events readers' account.

## WHAT DECIDED IT

``D2-SEARCH-VERTICALS-WIDENED`` (2026-09-24) admitted the groups and events
search verticals, composed by ``search_verticals.compose`` from a tool's
arguments only, and said of each: "Each then needs a reader."
``NAMES-AT-RUNTIME`` (the operator's, 2026-09-24 08:11) lets a read whose
capability IS the items it finds return them -- a group or an event as its
title and its link -- and ``PEOPLE-DATA-MITIGATIONS`` (the orchestrator's)
holds every such reader to six mitigations, each enforced below by code and
held by ``tests/test_search_vertical_results.py``. These readers serve census
rows ``N 161`` (search for groups by name or keyword) and ``N 179`` (search
for events by keyword, on the Events tab -- which IS the vertical).

## THE CAPTURES THIS IS BUILT OVER, AND NOTHING ELSE

One results page of each vertical exists: the live lane's session 2 (groups)
and session 3 (events), 2026-09-28, kept as gitignored keyed skeletons and as
the tracked copies ``tests/fixtures/live2/n161.html`` and
``tests/fixtures/live3/n179.html``; measured OFFLINE, by shape only, on
2026-10-10 (tags, attribute names, text shapes -- never a text). The readers'
fixtures are ``tests/fixtures/synthetic/search_groups_live.html`` and
``search_events_live.html``, built from the same skeletons by
``scripts/_build_search_vertical_fixtures.py`` and tied to the tracked copies
by a structure digest. What they draw, measured on every result:

GROUPS -- NINE RESULTS, each a group link ``/groups/<digits>/`` (relative,
5 to 8 digits) that WRAPS one ``[role="listitem"]``; each group linked ONCE.
Inside the list item: a picture, then a column whose FIRST paragraph is the
TITLE (one text node, no child element, on all nine), then a second short
line, a member count and a description with the keyword in ``strong``; then a
Join button whose label repeats the title. No other link in any card.

EVENTS -- THIRTEEN RESULTS, each a ``[role="listitem"]`` holding an event link
``/events/<19 digits>/`` (relative) that HOLDS A SECOND LINK TO THE SAME EVENT:
the TITLE, the inner link's own text (one text node, no child element, on all
thirteen). After it a date line, a second line, sometimes a description, and
an attendee count. No button and no other link in any card. An anchor inside
an anchor: the page builds it with DOM calls, and HTML's parser would never
produce it, which is why the tests load the fixture through an XML parser.

The class names are generated hashes. Nothing here reads a class.

## HOW IT READS: EVERY CARD PINNED BEFORE ANY TEXT IS READ

A search page re-renders while it lazy-loads and re-ranks, and a reader that
re-finds its elements for every read can take a TITLE off one result and a
LINK off another. So the cards are resolved ONCE, to handles, before any text
is read; every read goes through a handle; and the links are read AGAIN after
the text, a card whose link moved meanwhile being skipped and counted rather
than returned. A group or an event is returned once, however many cards carry
its link. Handles act at once and never wait.

## WHAT IS READ, AND ALL THAT IS READ

    link   the card's own href, reduced by people_data.canonical_group_link or
           canonical_event_link (an event's title run into its address is
           dropped; the query is dropped)
    title  GROUPS: the text of the first paragraph inside the card's list
           item. EVENTS: the text of the first event link inside the card,
           required to point at the card's own event. Either way required to
           be visible and to hold no nested element carrying text (the
           captures' title nodes hold none, so nested text is a drawing
           nothing here can split)

NEVER READ: the second line, the member count, the description and its
highlighted keyword, the date, the attendee count; any ``aria-label`` -- the
Join control's names the group -- ``alt`` or ``title``; any control, which is
never pressed either. The only attribute read is ``href``: of the card, and of
an event's title link.

## THE SIX MITIGATIONS, WHERE EACH LIVES

1. DECLARED FIELDS ONLY -- a :class:`people_data.Group` or
   :class:`people_data.Event` envelope per result, and nothing else.
2. SANITISED AND MARKED -- ``Group.from_page`` and ``Event.from_page``: every
   string sanitised, the untrusted-third-party-text marker on every record.
3. NEVER STORED -- this module writes to nothing: no file, no log, no cache,
   no module-level container. A failure is counted by its exception's TYPE
   NAME, never its message, because a message can quote a page.
4. ONE PAGE -- it reads the page it is handed and loads none; the tool loads
   one. At most :data:`MAX_RESULTS_READ` results per call, above the nine and
   thirteen the captures drew.
5. VISIBLE ONLY -- a card or a title the page does not show is not read.
6. NOT A TARGET BY ITSELF -- no write path in this package reaches this
   module, and a write takes a link or an id its caller names.

## WHAT IT DOES NOT CLAIM

That these are all the groups or events the search matched (one page, as
drawn, and a search page lazy-loads); that a title is unique (the link says
which); or that the rules fit a page drawn differently from the captures.
Every rule above refuses rather than guesses, and each refusal is counted in
the denominators. ONE LIMIT NO STRUCTURE CLOSES: a group link holding a list
item is a result wherever the page draws it -- on the capture that selects
exactly the nine results, and a page that drew recommended groups the same
way would have them read as results.
"""

from __future__ import annotations

from typing import Any, Awaitable, Callable

from linkedin_server import people_data

_GROUP_HREFS = 'a[href^="/groups/"], a[href^="https://www.linkedin.com/groups/"]'
_EVENT_HREFS = 'a[href^="/events/"], a[href^="https://www.linkedin.com/events/"]'

#: A GROUP RESULT: a group link that HOLDS a list item. On the capture that
#: selects exactly the nine results -- the aside's "More" link goes to the
#: search, not to a group, and nothing else on the page is a group link.
GROUP_RESULT_CARD = (
    ':is(a[href^="/groups/"], a[href^="https://www.linkedin.com/groups/"])'
    ':has([role="listitem"])'
)

#: AN EVENT RESULT: an event link that HOLDS an event link. On the capture
#: that selects exactly the thirteen card links -- a title link holds none.
EVENT_RESULT_CARD = (
    ':is(a[href^="/events/"], a[href^="https://www.linkedin.com/events/"])'
    ':has(a[href^="/events/"], a[href^="https://www.linkedin.com/events/"])'
)

#: An event's TITLE LINK: the first event link inside the card.
EVENT_TITLE_LINK = _EVENT_HREFS

#: A group's TITLE PARAGRAPH: the first paragraph inside the card's list item,
#: in document order.
GROUP_TITLE_PARAGRAPH = '[role="listitem"] p'

#: A result link ENCLOSING a card: a card nested in another result is not one.
GROUP_ENCLOSING_RESULT = (
    "xpath=ancestor::a[starts-with(@href, '/groups/') "
    "or starts-with(@href, 'https://www.linkedin.com/groups/')]"
)
EVENT_ENCLOSING_RESULT = (
    "xpath=ancestor::a[starts-with(@href, '/events/') "
    "or starts-with(@href, 'https://www.linkedin.com/events/')]"
)

#: The title node's child elements.
NESTED = "xpath=./*"

#: The most results one call reads. The captures drew nine groups and
#: thirteen events; the ceiling is a budget above that, not a measurement of
#: anything LinkedIn does.
MAX_RESULTS_READ = 25

#: The closed reasons a group card is not returned, in the order they are
#: checked.
GROUP_SKIP_REASONS: tuple[str, ...] = (
    "no_group_link",
    "inside_another_result",
    "not_visible",
    "no_title_paragraph",
    "title_has_nested_text",
    "changed_while_read",
    "no_title",
    "already_returned",
)

#: The closed reasons an event card is not returned, in the order they are
#: checked.
EVENT_SKIP_REASONS: tuple[str, ...] = (
    "no_event_link",
    "inside_another_result",
    "not_visible",
    "title_is_another_event",
    "title_has_nested_text",
    "changed_while_read",
    "no_title",
    "already_returned",
)


async def _nested_text(title: Any) -> bool:
    """Does any child element of the title node carry text?"""
    for child in await title.query_selector_all(NESTED):
        if str(await child.text_content() or "").strip():
            return True
    return False


async def _read_group_card(card: Any) -> Any:
    """One group card: a :class:`people_data.Group`, or the
    GROUP_SKIP_REASONS entry that stopped it."""
    link = people_data.canonical_group_link(await card.get_attribute("href"))
    if link is None:
        return "no_group_link"
    if await card.query_selector(GROUP_ENCLOSING_RESULT) is not None:
        return "inside_another_result"
    if not await card.is_visible():
        return "not_visible"
    title = await card.query_selector(GROUP_TITLE_PARAGRAPH)
    if title is None:
        return "no_title_paragraph"
    if not await title.is_visible():
        return "not_visible"
    if await _nested_text(title):
        return "title_has_nested_text"
    text = await title.inner_text()
    # THE LINK AGAIN, AFTER THE TEXT READ. A node the page reused for another
    # group meanwhile would pair one group's title with another's link.
    if people_data.canonical_group_link(await card.get_attribute("href")) != link:
        return "changed_while_read"
    group = people_data.Group.from_page(title=text, href=link)
    if group is None:
        return "no_title"
    return group


async def _read_event_card(card: Any) -> Any:
    """One event card: a :class:`people_data.Event`, or the
    EVENT_SKIP_REASONS entry that stopped it."""
    link = people_data.canonical_event_link(await card.get_attribute("href"))
    if link is None:
        return "no_event_link"
    if await card.query_selector(EVENT_ENCLOSING_RESULT) is not None:
        return "inside_another_result"
    if not await card.is_visible():
        return "not_visible"
    title = await card.query_selector(EVENT_TITLE_LINK)
    if title is None or people_data.canonical_event_link(await title.get_attribute("href")) != link:
        return "title_is_another_event"
    if not await title.is_visible():
        return "not_visible"
    if await _nested_text(title):
        return "title_has_nested_text"
    text = await title.inner_text()
    # BOTH LINKS AGAIN, AFTER THE TEXT READ.
    if (
        people_data.canonical_event_link(await card.get_attribute("href")) != link
        or people_data.canonical_event_link(await title.get_attribute("href")) != link
    ):
        return "changed_while_read"
    event = people_data.Event.from_page(title=text, href=link)
    if event is None:
        return "no_title"
    return event


async def _read_cards(
    cards: list[Any],
    failed: dict[str, int],
    read_card: Callable[[Any], Awaitable[Any]],
    reasons: tuple[str, ...],
    key: Callable[[Any], str] = lambda record: record.link,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The records the cards hold, and the counts of what was not read.

    Takes the cards ALREADY RESOLVED to handles, and the failures met
    resolving them. Never raises: each card's failure is counted by its
    exception's TYPE NAME. ``key`` names the record's link, by which a
    result is returned once."""
    skipped = {reason: 0 for reason in reasons}
    records: list[dict[str, Any]] = []
    returned: set[str] = set()
    to_read = min(len(cards), MAX_RESULTS_READ)
    for card in cards[:to_read]:
        try:
            verdict = await read_card(card)
        except Exception as exc:  # noqa: BLE001 -- counted by TYPE, never quoted
            kind = type(exc).__name__
            failed[kind] = failed.get(kind, 0) + 1
            continue
        if isinstance(verdict, str):
            skipped[verdict] += 1
            continue
        if key(verdict) in returned:
            skipped["already_returned"] += 1
            continue
        returned.add(key(verdict))
        records.append(verdict.envelope())
    denominators = {
        "result_cards_seen": len(cards),
        "result_cards_attempted": to_read,
        "returned": len(records),
        "skipped": skipped,
        "failed": failed,
    }
    return records, denominators


async def read_group_results(page: Any) -> dict[str, Any]:
    """The groups a groups-search results page draws, as group records.

    Returns ``{"groups": [<envelope>, ...], "groups_denominators": {...}}``.
    Every string in ``groups`` sits inside a :class:`people_data.Group`
    envelope; ``groups_denominators`` holds integers, closed literals and
    exception TYPE names only. ``result_cards_attempted`` counts the cards the
    call TRIED, at most :data:`MAX_RESULTS_READ`; each one tried is returned,
    skipped for a counted reason, or counted as failed. Reads the page it is
    handed; loads nothing, presses nothing, scrolls nothing, and never raises.
    """
    failed: dict[str, int] = {}
    try:
        cards = list(await page.locator(GROUP_RESULT_CARD).element_handles())
    except Exception as exc:  # noqa: BLE001 -- counted by TYPE, never quoted
        failed[type(exc).__name__] = 1
        cards = []
    groups, denominators = await _read_cards(
        cards, failed, _read_group_card, GROUP_SKIP_REASONS
    )
    return {"groups": groups, "groups_denominators": denominators}


async def read_event_results(page: Any) -> dict[str, Any]:
    """The events an events-search results page draws, as event records.

    Returns ``{"events": [<envelope>, ...], "events_denominators": {...}}``,
    on the same terms as :func:`read_group_results`.
    """
    failed: dict[str, int] = {}
    try:
        cards = list(await page.locator(EVENT_RESULT_CARD).element_handles())
    except Exception as exc:  # noqa: BLE001 -- counted by TYPE, never quoted
        failed[type(exc).__name__] = 1
        cards = []
    events, denominators = await _read_cards(
        cards, failed, _read_event_card, EVENT_SKIP_REASONS
    )
    return {"events": events, "events_denominators": denominators}


# ---------------------------------------------------------------------------
# COMPANIES (lane build30, 2026-11-29, census N 104)
# ---------------------------------------------------------------------------
#
# WHAT DECIDED IT. ORG-SEARCH-RESULT-CARRIES-ITS-DRAWN-LINK (the orchestrator,
# 2026-11-28), which amends ORG-NAME-AT-RUNTIME-LINK-IF-NUMERIC for search
# results only: each result returns at runtime the organisation's name and the
# /company/<segment>/ link LinkedIn drew, in a declared organisation record
# (people_data.OrganisationResult), as untrusted third-party text --
# sanitised, canonicalised to the Page root, never assembled, stored, logged
# or navigated, a member address refused. Every other organisation record
# keeps the numeric-only link.
#
# THE CAPTURE. The live lane's session 2 (2026-09-28) loaded one companies
# search; its tracked copy is tests/fixtures/live2/n104.html (every text one
# x, every address segment that was a value one x). Read OFFLINE, in its
# SOURCE nesting (scripts/_build_named_profile_skeleton.py's parser, which
# keeps a link inside a link as written), it draws TEN list items in ONE
# list in main:
#
#   NINE company results, each a /company/<segment>/ link that WRAPS a block
#   holding a second company link (the list item's aria-labelledby target)
#   and the [role=listitem] itself, whose FIRST company link inside a
#   paragraph is the NAME (one text node, no child element, on all nine);
#   then two detail lines and one button (Follow), never read.
#
#   ONE card whose wrapping link is NOT a company link, holding two company
#   links (a logo and a name in a span): another kind of result naming an
#   organisation inside it. Its own link is not a company link, so it is not
#   a company result here: it is counted, as list_items_outside_a_company_result,
#   and never read.
#
# THE SAME DISCIPLINE AS THE GROUPS AND EVENTS: every card resolved ONCE to a
# handle before any text is read; the links read AGAIN after the text; one
# record per drawn Page link; visible only; at most MAX_RESULTS_READ cards;
# failures counted by exception type; every skip a closed literal; nothing
# loaded, pressed, logged or stored. The only attribute read is href.

_COMPANY_HREFS = 'a[href^="/company/"], a[href^="https://www.linkedin.com/company/"]'
_MEMBER_HREFS = 'a[href^="/in/"], a[href^="https://www.linkedin.com/in/"]'

#: A COMPANY RESULT: a company link that HOLDS a list item. On the capture
#: that selects exactly the nine results.
COMPANY_RESULT_CARD = (
    ':is(a[href^="/company/"], a[href^="https://www.linkedin.com/company/"])'
    ':has([role="listitem"])'
)

#: A company's NAME LINK: the first company link inside a paragraph of the
#: card's list item, in document order.
COMPANY_NAME_LINK = (
    '[role="listitem"] p a[href^="/company/"], '
    '[role="listitem"] p a[href^="https://www.linkedin.com/company/"]'
)

#: A company link ENCLOSING a card: a card nested in another result is not one.
COMPANY_ENCLOSING_RESULT = (
    "xpath=ancestor::a[starts-with(@href, '/company/') "
    "or starts-with(@href, 'https://www.linkedin.com/company/')]"
)

#: Every list item main draws, and those a company result holds: the
#: difference is counted, so a result of another kind is never silent.
LIST_ITEMS = 'main [role="listitem"]'
LIST_ITEMS_IN_A_COMPANY_RESULT = (
    'main :is(a[href^="/company/"], a[href^="https://www.linkedin.com/company/"]) '
    '[role="listitem"]'
)

#: The closed reasons a company card is not returned, in the order they are
#: checked.
COMPANY_SKIP_REASONS: tuple[str, ...] = (
    "no_company_link",
    "inside_another_result",
    "not_visible",
    "member_address_in_card",
    "no_name_link",
    "name_is_another_organisation",
    "name_has_nested_text",
    "changed_while_read",
    "no_name",
    "already_returned",
)


async def _read_company_card(card: Any) -> Any:
    """One company card: a :class:`people_data.OrganisationResult`, or the
    COMPANY_SKIP_REASONS entry that stopped it."""
    link = people_data.canonical_drawn_organisation_link(await card.get_attribute("href"))
    if link is None:
        return "no_company_link"
    if await card.query_selector(COMPANY_ENCLOSING_RESULT) is not None:
        return "inside_another_result"
    if not await card.is_visible():
        return "not_visible"
    # A MEMBER ADDRESS IS REFUSED, the ruling's own words: a card drawing one
    # is not read at all, so no person's link can ride an organisation record.
    if await card.query_selector(_MEMBER_HREFS) is not None:
        return "member_address_in_card"
    name = await card.query_selector(COMPANY_NAME_LINK)
    if name is None:
        return "no_name_link"
    if people_data.canonical_drawn_organisation_link(await name.get_attribute("href")) != link:
        return "name_is_another_organisation"
    if not await name.is_visible():
        return "not_visible"
    if await _nested_text(name):
        return "name_has_nested_text"
    text = await name.inner_text()
    # BOTH LINKS AGAIN, AFTER THE TEXT READ.
    if (
        people_data.canonical_drawn_organisation_link(await card.get_attribute("href")) != link
        or people_data.canonical_drawn_organisation_link(await name.get_attribute("href")) != link
    ):
        return "changed_while_read"
    organisation = people_data.OrganisationResult.from_page(name=text, href=link)
    if organisation is None:
        return "no_name"
    return organisation


async def read_company_results(page: Any) -> dict[str, Any]:
    """The organisations a companies-search results page draws, as records.

    Returns ``{"organisations": [<envelope>, ...], "organisations_denominators":
    {...}}``. Every string in ``organisations`` sits inside a
    :class:`people_data.OrganisationResult` envelope -- the name and the Page
    link LinkedIn drew, canonicalised to the Page root, both untrusted
    third-party text, never opened by this package. The denominators hold
    integers, closed literals and exception TYPE names only, on the terms of
    :func:`read_group_results`, plus ``list_items_outside_a_company_result``:
    the list items main draws that no company result holds. Reads the page it
    is handed; loads nothing, presses nothing, scrolls nothing, never raises.
    """
    failed: dict[str, int] = {}
    try:
        cards = list(await page.locator(COMPANY_RESULT_CARD).element_handles())
    except Exception as exc:  # noqa: BLE001 -- counted by TYPE, never quoted
        failed[type(exc).__name__] = 1
        cards = []
    organisations, denominators = await _read_cards(
        cards, failed, _read_company_card, COMPANY_SKIP_REASONS,
        key=lambda record: record.drawn_link,
    )
    try:
        outside = (
            await page.locator(LIST_ITEMS).count()
            - await page.locator(LIST_ITEMS_IN_A_COMPANY_RESULT).count()
        )
    except Exception as exc:  # noqa: BLE001 -- counted by TYPE, never quoted
        failed[type(exc).__name__] = failed.get(type(exc).__name__, 0) + 1
        outside = 0
    denominators["list_items_outside_a_company_result"] = outside
    return {"organisations": organisations, "organisations_denominators": denominators}
