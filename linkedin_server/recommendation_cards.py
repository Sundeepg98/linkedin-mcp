"""What LinkedIn RECOMMENDS on his own pages, read as records (lane build32, 2026-11-29).

* Census ``N 162``: the groups LinkedIn SUGGESTS on his Groups page,
  ``/groups/``, each a ``people_data.Group`` record -- its title and its
  canonical link.
* Census ``N 180``: the events LinkedIn RECOMMENDS on his events home,
  ``/events/``, each a ``people_data.Event`` record, grouped by the section
  that drew it (a promoted section, the recommendations).

THE RULING. NAMES-AT-RUNTIME-REACHES-NEWSLETTER-TITLES (the orchestrator,
2026-11-28; registered by lane rejudge29): recommended-group and
recommended-event titles return at RUNTIME. Each is a record marked untrusted
third-party text: sanitised by ``people_data``, its link reduced to the
group's or event's numeric root, never logged, stored or written into a
tracked file. A group named after a person is a group title here, as it is in
the groups search.

THE EVENTS HOME, MEASURED. The 2026-09-20 capture (``events.py`` read the same
page live twice) draws three card sections: his own events (empty on this
account), a promoted section of 3 cards and the recommendations, 15. Each
card is a ``section.events-components-shared-discovery-card`` drawing one
event three times (its image, its title, its View button) and one title
paragraph. His own section is told apart by its heading, matched INSIDE this
process against ``events.EVENTS_HOME_SELF_SCOPED_HEADINGS`` exactly as
``events.py`` matches it, and is not read; no heading leaves. Its tracked copy
is ``tests/fixtures/rc/events_home.html``.

THE PAGE, MEASURED. Session 15's load 10 (``C-GROUPS-ROOT-1``, served exact,
nothing pressed) draws the Groups page as his own groups in ``main`` and the
suggestions in the ``aside``: one ``section.groups-listing__recommendations``
holding ``li.groups-recommendations__item`` cards, five on that load, each
one ``/groups/<id>`` link, one ``.artdeco-entity-lockup__title`` and a Join
button. Its tracked copy is ``tests/fixtures/rc/groups_root.html``.
``linkedin_group_memberships`` keeps answering the membership question in
counts; this module answers the other side of the same page.

WHAT IS READ. Only the title element's own text and the card links' hrefs,
each href reduced at once to the canonical group link. Not the metadata line,
not the button's visually-hidden label (an accessible copy can carry more
than its visible twin), not his own groups. NOTHING IS PRESSED: the Join
button is counted as drawn and never touched.

PURE. Every function here takes the page's serialised markup
(``page.content()``, one snapshot, taken by the tool) and touches no page.
"""
from __future__ import annotations

from collections import Counter
from html.parser import HTMLParser
from typing import Any, Iterable, Optional

from linkedin_server import events, people_data

#: The most suggestions read from one page.
MAX_SUGGESTIONS = 25

#: The most recommended events read from one page.
MAX_EVENTS = 25

#: The events home's card sections and cards, LinkedIn's Ember vocabulary on
#: the 2026-09-20 capture.
EVENT_SECTION_CLASSES: tuple[str, ...] = (
    "events-card-container__container",
    "premium-events-card-container__container--premium",
)
PROMOTED_SECTION_CLASS = "premium-events-card-container__container--premium"
EVENT_CARD_CLASS = "events-components-shared-discovery-card"
EVENT_TITLE_CLASS = "events-components-shared-discovery-card__event-title"

#: The sections an event can come back under, closed and in output order.
EVENT_SECTIONS: tuple[str, ...] = ("promoted", "recommended")

#: Every reason an event card is skipped, closed.
EVENT_SKIP_REASONS: tuple[str, ...] = (
    "no_single_title",
    "no_single_event_link",
    "empty_title",
    "duplicate_event",
    "beyond_the_cap",
)

#: The suggestion side's own classes, LinkedIn's Ember vocabulary on session
#: 15's load: the section, each card, the card's group link and its title.
GROUP_SECTION_CLASS = "groups-listing__recommendations"
GROUP_ITEM_CLASS = "groups-recommendations__item"
TITLE_CLASS = "artdeco-entity-lockup__title"

#: Every reason a card is skipped, closed.
SKIP_REASONS: tuple[str, ...] = (
    "no_single_title",
    "no_single_group_link",
    "empty_title",
    "duplicate_group",
    "beyond_the_cap",
)

_VOID = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
                   "meta", "param", "source", "track", "wbr"})
_UNDRAWN = frozenset({"script", "style", "template", "noscript"})


class _Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag: str, attrs: dict[str, Optional[str]], parent: Optional["_Node"]):
        self.tag = tag
        self.attrs = attrs
        self.children: list[Any] = []
        self.parent = parent


class _Tree(HTMLParser):
    """The document as nested nodes; drawn text kept as ``str`` children."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = _Node("#root", {}, None)
        self._cur = self.root
        self._undrawn = 0

    def handle_starttag(self, tag, attrs):
        node = _Node(tag, dict(attrs), self._cur)
        self._cur.children.append(node)
        if tag in _UNDRAWN:
            self._undrawn += 1
        if tag not in _VOID:
            self._cur = node

    def handle_startendtag(self, tag, attrs):
        self._cur.children.append(_Node(tag, dict(attrs), self._cur))

    def handle_endtag(self, tag):
        walker = self._cur
        while walker is not None and walker.tag != tag:
            walker = walker.parent
        if walker is None or walker.parent is None:
            return
        if tag in _UNDRAWN:
            self._undrawn = max(0, self._undrawn - 1)
        self._cur = walker.parent

    def handle_data(self, data):
        if not self._undrawn and data.strip():
            self._cur.children.append(data)


def _parse(markup: Any) -> _Node:
    tree = _Tree()
    try:
        tree.feed(markup if isinstance(markup, str) else "")
        tree.close()
    except Exception:  # noqa: BLE001 - a document that will not parse reads as empty
        return _Node("#root", {}, None)
    return tree.root


def _walk(node: _Node) -> Iterable[_Node]:
    stack = [node]
    while stack:
        current = stack.pop()
        yield current
        stack.extend(child for child in reversed(current.children) if isinstance(child, _Node))


def _classes(node: _Node) -> list[str]:
    return str(node.attrs.get("class") or "").split()


def _text(node: _Node) -> str:
    out: list[str] = []
    stack: list[Any] = [node]
    while stack:
        current = stack.pop()
        if isinstance(current, str):
            out.append(current)
        else:
            stack.extend(reversed(current.children))
    return " ".join(" ".join(out).split())


def suggested_groups(markup: Any) -> dict[str, Any]:
    """The groups the Groups page SUGGESTS, as Group records. Census ``N 162``.

    A card is an ``li`` of :data:`GROUP_ITEM_CLASS` inside a section of
    :data:`GROUP_SECTION_CLASS`. It is read only when it holds exactly one
    :data:`TITLE_CLASS` element and its links reduce to exactly one group, and
    each group is returned once, in page order, at most
    :data:`MAX_SUGGESTIONS`. Every other card is counted by a closed reason.

    ``section_drawn`` says whether the suggestion section was on the page: a
    page that draws none reads ``False`` with no records, which cannot be told
    apart from a restyle, and says so rather than answering "no suggestions".
    """
    root = _parse(markup)
    sections = [n for n in _walk(root) if n.tag == "section" and GROUP_SECTION_CLASS in _classes(n)]
    cards = [
        n for section in sections for n in _walk(section)
        if n.tag == "li" and GROUP_ITEM_CLASS in _classes(n)
    ]
    records: list[dict[str, Any]] = []
    skipped: Counter[str] = Counter()
    seen: set[str] = set()
    for card in cards:
        if len(records) >= MAX_SUGGESTIONS:
            skipped["beyond_the_cap"] += 1
            continue
        titles = [n for n in _walk(card) if TITLE_CLASS in _classes(n)]
        if len(titles) != 1:
            skipped["no_single_title"] += 1
            continue
        links = {
            people_data.canonical_group_link(n.attrs.get("href"))
            for n in _walk(card) if n.tag == "a" and n.attrs.get("href")
        }
        links.discard(None)
        if len(links) != 1:
            skipped["no_single_group_link"] += 1
            continue
        (link,) = links
        record = people_data.Group.from_page(title=_text(titles[0]), href=link)
        if record is None:
            skipped["empty_title"] += 1
            continue
        if record.link in seen:
            skipped["duplicate_group"] += 1
            continue
        seen.add(str(record.link))
        records.append(record.envelope())
    return {
        "section_drawn": bool(sections),
        "suggestions": records,
        "denominators": {
            "cards_seen": len(cards),
            "returned": len(records),
            "skipped": {reason: skipped.get(reason, 0) for reason in SKIP_REASONS},
        },
    }


def _section_heading(section: _Node) -> str:
    """The first ``h2``'s text in a section, or ``""``. Read in-process only."""
    for node in _walk(section):
        if node.tag == "h2":
            return _text(node)
    return ""


def recommended_events(markup: Any) -> dict[str, Any]:
    """The events the events home RECOMMENDS, as Event records. Census ``N 180``.

    A section is one of :data:`EVENT_SECTION_CLASSES`. The one whose heading
    is his own (``events.EVENTS_HOME_SELF_SCOPED_HEADINGS``, matched as
    ``events.py`` matches it) is COUNTED and not read. Every other section's
    cards come back under ``promoted`` (the section of
    :data:`PROMOTED_SECTION_CLASS`) or ``recommended``. A card is read only
    when it holds exactly one :data:`EVENT_TITLE_CLASS` element and its links
    reduce to exactly one event; each event is returned once, in page order,
    at most :data:`MAX_EVENTS`. Every other card is counted by a closed reason.
    """
    root = _parse(markup)
    sections = [
        n for n in _walk(root)
        if n.tag == "section" and any(c in _classes(n) for c in EVENT_SECTION_CLASSES)
    ]
    grouped: dict[str, list[dict[str, Any]]] = {name: [] for name in EVENT_SECTIONS}
    skipped: Counter[str] = Counter()
    seen: set[str] = set()
    cards_seen = 0
    own_sections = 0
    returned = 0
    for section in sections:
        if _section_heading(section).strip().lower() in events.EVENTS_HOME_SELF_SCOPED_HEADINGS:
            own_sections += 1
            continue
        kind = "promoted" if PROMOTED_SECTION_CLASS in _classes(section) else "recommended"
        for card in _walk(section):
            if card.tag != "section" or EVENT_CARD_CLASS not in _classes(card):
                continue
            cards_seen += 1
            if returned >= MAX_EVENTS:
                skipped["beyond_the_cap"] += 1
                continue
            titles = [n for n in _walk(card) if EVENT_TITLE_CLASS in _classes(n)]
            if len(titles) != 1:
                skipped["no_single_title"] += 1
                continue
            links = {
                people_data.canonical_event_link(n.attrs.get("href"))
                for n in _walk(card) if n.tag == "a" and n.attrs.get("href")
            }
            links.discard(None)
            if len(links) != 1:
                skipped["no_single_event_link"] += 1
                continue
            (link,) = links
            record = people_data.Event.from_page(title=_text(titles[0]), href=link)
            if record is None:
                skipped["empty_title"] += 1
                continue
            if record.link in seen:
                skipped["duplicate_event"] += 1
                continue
            seen.add(str(record.link))
            grouped[kind].append(record.envelope())
            returned += 1
    return {
        "sections_drawn": len(sections),
        "own_sections_not_read": own_sections,
        **grouped,
        "denominators": {
            "cards_seen": cards_seen,
            "returned": returned,
            "skipped": {reason: skipped.get(reason, 0) for reason in EVENT_SKIP_REASONS},
        },
    }
