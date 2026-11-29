"""THE FIRST FIRE'S MEASUREMENT of an AI generation: the change the act caused in the overlay, read and never assumed. Unwired, like its address half.

## WHAT DECIDED IT

``AI-GENERATION-FIRST-FIRE-IS-MEASURED`` (the orchestrator, 2026-11-29, ruling
lane build30's three questions under R2, AI-GENERATION-BUILT-AS-A-WRITE). With
no capture to aim a reader, the first fire reads the CHANGE:

* take the overlay's text-bearing structure before the act; act; wait, bounded,
  until the overlay stops changing (a stability window); take the same reading
  after;
* return ``generated`` (true only if new text appeared inside the overlay
  root), ``text`` (the new text, bounded, to the caller at runtime only -- never
  logged, written, committed or quoted in a record), ``skeleton`` (the smallest
  subtree holding the change, every text segment written ``x`` and every
  attribute value off a fixed vocabulary removed), ``waited_ms``, ``stable``
  and ``quota``;
* nothing new within the bound is ``generated: false`` with the reason
  ``NO_CHANGE_WITHIN_BOUND`` and no text. No success wording beyond
  ``generated``;
* THE SKELETON IS THE CAPTURE: the live lane's close-out commits it as a
  fixture after the identity sweep. This module writes no file.

And on quota (Q3): any usage or limit indicator inside the overlay is READ
before and after and returned as what the search MATCHED -- with what it
searched for and where, never a boolean that reads as a limit state; a
limit-reached phrase matched BEFORE the act means NO act -- ``refused:
QUOTA_STATE_SHOWN``, a refusal on a measured state only (the wording since lane
build31, 2026-11-29: the reading said ``limit_reached: False`` about a counter
nobody had read).

## WHAT IS HERE, AND WHAT IS NOT

* :data:`OVERLAY_TREE_JS`, the one page-side reading: the root's elements,
  their attributes and their text segments, as a closed tree. The CALLER runs
  it; nothing here takes a page, imports the browser or navigates.
* Pure functions over two such trees: :func:`new_segments`,
  :func:`changed_subtree`, :func:`skeleton`, :func:`new_text` and
  :func:`measure`.
* :func:`await_stable`, the bounded wait, over an injected ``read``.
* :func:`quota_in_tree` and :func:`quota_refusal`, the page-side quota rule,
  and :func:`quota_after_the_generation`, the reading after the wait with the
  generated text left out (lane build31b).

NOT HERE: the WriteSpecs, the gate, the preview, the grant, the tool, the
ledger line, and the boundary change that lets the write door open the
composed addresses. Nothing in the package imports this module;
``tests/test_every_orphan_module_is_ruled.py`` rules it.

## THE QUOTA WORDS ARE UNMEASURED

No capture draws a Premium generation counter or a limit state. So
:data:`QUOTA_INDICATOR` and :data:`LIMIT_REACHED` are a closed guess at
LinkedIn's interface words, and they are written as one: the first fire's
skeleton is what measures them, and the census cell records what it showed.
A reading that matches neither says it matched ``nothing``, beside the words it
searched for, which claims nothing about a quota.
"""

from __future__ import annotations

import asyncio
import re
import time
from html.parser import HTMLParser
from typing import Any, Awaitable, Callable, Optional

#: The page-side reading, run by the caller with ``{"selector", "nodes",
#: "depth"}``: the first element matching ``selector`` and its subtree, as
#: ``{"t": tag, "a": [[name, value], ...], "c": [child, ...]}``, a text child as
#: ``{"x": text}`` (whitespace folded, empty segments dropped). script, style,
#: template and noscript are not walked. ``null`` when nothing matches.
OVERLAY_TREE_JS = """(cfg) => {
  const root = document.querySelector(cfg.selector);
  if (!root) return null;
  let budget = cfg.nodes;
  const SKIP = new Set(['script', 'style', 'template', 'noscript']);
  const fold = (s) => (s || '').replace(/\\s+/g, ' ').trim();
  const walk = (el, depth) => {
    budget -= 1;
    const out = {t: el.tagName.toLowerCase(), a: [], c: []};
    for (const at of Array.from(el.attributes)) out.a.push([at.name, at.value]);
    if (depth >= cfg.depth) return out;
    for (const ch of Array.from(el.childNodes)) {
      if (budget <= 0) break;
      if (ch.nodeType === 3) {
        const s = fold(ch.nodeValue);
        if (s) out.c.push({x: s});
      } else if (ch.nodeType === 1 && !SKIP.has(ch.tagName.toLowerCase())) {
        out.c.push(walk(ch, depth + 1));
      }
    }
    return out;
  };
  return walk(root, 0);
}"""

#: The overlay document's root, on the guide overlay's own page.
OVERLAY_ROOT_SELECTOR = "body"
TREE_NODE_BUDGET = 20000
TREE_DEPTH_BUDGET = 64

#: Elements whose subtree neither reading walks, and the void elements an
#: HTML serialisation writes without an end tag.
_SKIPPED = frozenset({"script", "style", "template", "noscript"})
_VOID = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "keygen",
                   "link", "meta", "param", "source", "track", "wbr"})


class _Markup(HTMLParser):
    """A serialised document as nested ``[tag, attributes, children]`` lists."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root: list[Any] = ["#document", [], []]
        self._open: list[list[Any]] = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        node = [tag, [[name, "" if value is None else value] for name, value in attrs], []]
        self._open[-1][2].append(node)
        if tag not in _VOID:
            self._open.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        self._open[-1][2].append([tag, [[name, "" if value is None else value] for name, value in attrs], []])

    def handle_endtag(self, tag: str) -> None:
        for depth in range(len(self._open) - 1, 0, -1):
            if self._open[depth][0] == tag:
                del self._open[depth:]
                return

    def handle_data(self, data: str) -> None:
        self._open[-1][2].append(data)


def _first(node: list[Any], tag: str) -> Optional[list[Any]]:
    for child in node[2]:
        if isinstance(child, list):
            if child[0] == tag:
                return child
            found = _first(child, tag)
            if found is not None:
                return found
    return None


def tree_from_html(markup: Any, *, nodes: int = TREE_NODE_BUDGET,
                   depth: int = TREE_DEPTH_BUDGET) -> Optional[dict[str, Any]]:
    """THE OVERLAY'S READING FROM ITS SERIALISED DOCUMENT -- the same closed tree
    :data:`OVERLAY_TREE_JS` returns, built in Python from ``page.content()``:
    the body and its subtree as ``{"t", "a", "c"}``, a text child as ``{"x"}``
    (whitespace folded, empty segments dropped), script, style, template and
    noscript not walked, the same node and depth budgets. ``None`` without a
    body.

    WHY THIS AND NOT THE SCRIPT (lane build31, 2026-11-29). Running a script
    in the page needs an ``evaluate`` waiver, and the package admits those in
    ``dom.py`` alone, capped at 25 by ruling DOM-WAIVER-25-J110 ("a 26th needs
    its own"); ``page.content()`` is Playwright's own read and needs none.
    ``tests/test_ai_generation_write.py`` holds the two readings equal on the
    tracked captures. ONE NAMED DIFFERENCE: the parser lowercases every
    attribute name, so an SVG attribute such as ``viewBox`` reads
    ``viewbox`` here; the skeleton keeps names, and a lowercased name is the
    same shape.
    """
    parser = _Markup()
    try:
        parser.feed("" if markup is None else str(markup))
        parser.close()
    except Exception:  # noqa: BLE001 - a document that will not parse reads as no body
        return None
    body = _first(parser.root, OVERLAY_ROOT_SELECTOR)
    if body is None:
        return None
    budget = [nodes]

    def walk(node: list[Any], level: int) -> dict[str, Any]:
        budget[0] -= 1
        out: dict[str, Any] = {"t": node[0], "a": [list(pair) for pair in node[1]], "c": []}
        if level >= depth:
            return out
        for child in node[2]:
            if budget[0] <= 0:
                break
            if isinstance(child, str):
                folded = re.sub(r"\s+", " ", child).strip()
                if folded:
                    out["c"].append({"x": folded})
            elif child[0] not in _SKIPPED:
                out["c"].append(walk(child, level + 1))
        return out

    return walk(body, 0)

#: The bound on the wait, the stability window, and the poll. The bound is
#: the package's choice, not a measurement: the first fire's ``waited_ms`` is.
GENERATION_BOUND_S = 30.0
STABLE_WINDOW_S = 2.0
POLL_S = 0.25

#: The most characters of new text returned.
TEXT_LIMIT = 4000

#: The reason a fire that changed nothing within the bound gives.
NO_CHANGE_WITHIN_BOUND = "NO_CHANGE_WITHIN_BOUND"
#: The refusal when the overlay already shows a limit-reached state.
QUOTA_STATE_SHOWN = "QUOTA_STATE_SHOWN"

#: The skeleton's fixed vocabulary: an attribute keeps its value only when the
#: value is one of these tokens; every other value is removed (the attribute
#: is kept, empty), and every text segment is written ``x``.
FIXED_VOCABULARY: dict[str, frozenset[str]] = {
    "role": frozenset({"alert", "article", "button", "dialog", "document", "group", "heading",
                       "img", "link", "list", "listitem", "log", "main", "presentation",
                       "progressbar", "region", "status", "textbox"}),
    "aria-live": frozenset({"assertive", "off", "polite"}),
    "aria-busy": frozenset({"false", "true"}),
    "aria-hidden": frozenset({"false", "true"}),
    "aria-expanded": frozenset({"false", "true"}),
    "aria-disabled": frozenset({"false", "true"}),
    "tabindex": frozenset({"-1", "0"}),
    "type": frozenset({"button", "submit", "text"}),
    "dir": frozenset({"auto", "ltr", "rtl"}),
}

#: UNMEASURED (module docstring): a usage or limit indicator, and a
#: limit-reached state, in LinkedIn's interface words as guessed.
QUOTA_INDICATOR = re.compile(
    r"\b(?:remaining|credits?|limit|usage)\b"
    r"|\b\d+\s*(?:of|/)\s*\d+\s+(?:credits?|generations?|uses?)\b", re.IGNORECASE)
LIMIT_REACHED = re.compile(
    r"\b(?:reached\s+(?:your|the)\s+(?:\w+\s+)?limit|limit\s+reached|no\s+(?:more\s+)?"
    r"(?:credits|generations)\s+(?:left|remaining))\b", re.IGNORECASE)

#: WHAT A QUOTA READING SEARCHED FOR, said in every reading it returns (lane
#: build31's brief: "The returned field must say WHAT it searched for and
#: whether anything was found"). The two patterns above, in words.
QUOTA_SEARCHED_FOR = (
    "a text segment holding one of the words 'remaining', 'credit', 'credits', "
    "'limit' or 'usage', or a count written 'N of M' or 'N/M' followed by "
    "'credit(s)', 'generation(s)' or 'use(s)'; and, as a limit-reached state, "
    "'reached your (or the) ... limit', 'limit reached', or 'no (more) credits "
    "or generations left (or remaining)'"
)

#: WHAT A READING CANNOT SAY, in every reading: the words are a guess.
QUOTA_WORDS_ARE = (
    "UNMEASURED: no capture draws a generation counter or a limit state, so the "
    "words searched for are a guess at LinkedIn's. A reading that matched nothing "
    "is silent about any limit: it neither finds one nor rules one out. Only a "
    "matched limit-reached phrase refuses an act, and the first fire's capture "
    "is what measures the words."
)

#: What a reading matched, in closed words, never the page's text.
MATCHED_NOTHING = "nothing"
MATCHED_USAGE_WORD = "a usage or limit word"
MATCHED_LIMIT_STATE = "a limit-reached phrase"

#: WHERE a reading searched, in closed words.
SEARCHED_IN_TREE = "the reading's whole tree"
SEARCHED_IN_FEATURE_CARD = "the section of the page that draws the feature's control"
SEARCHED_IN_FIRST_READING = "the overlay as first read after its page loaded"
#: Since lane build31b (2026-11-29, review31's F3) the reading after the wait
#: LEAVES OUT the generated text -- the new segments, exactly what the receipt
#: returns as text -- so a draft's own words are never read as a quota. Said
#: in the reading itself, because a reading must say where it searched.
SEARCHED_IN_AFTER = "the overlay after the wait, its generated text left out"
SEARCHED_IN: frozenset[str] = frozenset({
    SEARCHED_IN_TREE, SEARCHED_IN_FEATURE_CARD, SEARCHED_IN_FIRST_READING, SEARCHED_IN_AFTER,
})


def _texts(tree: Any, path: tuple[int, ...] = ()) -> list[tuple[tuple[int, ...], str]]:
    """Every text segment in document order, with the path of its parent element."""
    out: list[tuple[tuple[int, ...], str]] = []
    if not isinstance(tree, dict):
        return out
    for index, child in enumerate(tree.get("c") or []):
        if isinstance(child, dict) and "x" in child:
            out.append((path, str(child["x"])))
        else:
            out.extend(_texts(child, path + (index,)))
    return out


def _split_after(before: Any, after: Any) -> tuple[list[tuple[tuple[int, ...], str]],
                                                   list[tuple[tuple[int, ...], str]]]:
    """``after``'s text segments in document order, split into those ``before``
    already held and the NEW ones, counted as a multiset: a second copy of a
    segment the page already drew is new."""
    held: dict[str, int] = {}
    for _path, text in _texts(before):
        held[text] = held.get(text, 0) + 1
    kept: list[tuple[tuple[int, ...], str]] = []
    fresh: list[tuple[tuple[int, ...], str]] = []
    for path, text in _texts(after):
        if held.get(text, 0) > 0:
            held[text] -= 1
            kept.append((path, text))
        else:
            fresh.append((path, text))
    return kept, fresh


def new_segments(before: Any, after: Any) -> list[tuple[tuple[int, ...], str]]:
    """The text segments of ``after`` that ``before`` did not hold, counted as
    a multiset: a second copy of a segment the page already drew is new."""
    return _split_after(before, after)[1]


def _at(tree: Any, path: tuple[int, ...]) -> Any:
    node = tree
    for index in path:
        node = node["c"][index]
    return node


def changed_subtree(before: Any, after: Any) -> Optional[dict[str, Any]]:
    """The smallest subtree of ``after`` holding every new text segment: the
    deepest element that is an ancestor of all of them. None when nothing is new."""
    fresh = new_segments(before, after)
    if not fresh:
        return None
    common = list(fresh[0][0])
    for path, _text in fresh[1:]:
        depth = 0
        while depth < len(common) and depth < len(path) and common[depth] == path[depth]:
            depth += 1
        del common[depth:]
    return _at(after, tuple(common))


def _attribute(name: str, value: Any) -> str:
    kept = str(value) if str(value) in FIXED_VOCABULARY.get(name, frozenset()) else ""
    return f' {name}="{kept}"'


def skeleton(tree: Any) -> str:
    """The subtree as markup with every text segment written ``x`` and every
    attribute value off :data:`FIXED_VOCABULARY` removed. Tags, nesting and
    attribute NAMES are kept: the structure is the capture."""
    if not isinstance(tree, dict):
        return ""
    if "x" in tree:
        return "x"
    tag = re.sub(r"[^a-z0-9-]", "", str(tree.get("t") or "div").lower()) or "div"
    names = "".join(
        _attribute(re.sub(r"[^a-z0-9:_-]", "", str(pair[0]).lower()), pair[1])
        for pair in (tree.get("a") or []) if isinstance(pair, (list, tuple)) and len(pair) == 2
    )
    inner = "".join(skeleton(child) for child in (tree.get("c") or []))
    return f"<{tag}{names}>{inner}</{tag}>"


def new_text(before: Any, after: Any, *, limit: int = TEXT_LIMIT) -> str:
    """The new segments joined one per line, cut at ``limit`` characters."""
    return "\n".join(text for _path, text in new_segments(before, after))[: max(0, int(limit))]


def quota_in_tree(tree: Any, *, searched_in: str = SEARCHED_IN_TREE) -> dict[str, Any]:
    """What a search of the tree for a usage or limit indicator found, in
    closed words and integers. Never the indicator's text.

    Returns ``{"searched_in", "searched_for", "matched", "numbers",
    "the_words_are"}``: WHERE it searched (one of :data:`SEARCHED_IN`), WHAT
    it searched for (:data:`QUOTA_SEARCHED_FOR`), what MATCHED
    (:data:`MATCHED_NOTHING`, :data:`MATCHED_USAGE_WORD` or
    :data:`MATCHED_LIMIT_STATE`), the integers in the matching segments, and
    what no reading can say (:data:`QUOTA_WORDS_ARE`).

    THIS SAID ``{"indicator": "absent", "limit_reached": False}`` UNTIL LANE
    BUILD31 (2026-11-29), and the second key was a claim: a reading that
    matched nothing printed that no limit was reached, about a counter no
    capture has ever drawn. No field here is a boolean, so none can be read as
    a limit state the search did not find.
    """
    where = searched_in if searched_in in SEARCHED_IN else SEARCHED_IN_TREE
    return _quota_over([text for _path, text in _texts(tree)], where)


def quota_after_the_generation(before: Any, after: Any) -> dict[str, Any]:
    """The quota reading of the overlay after the wait, LEAVING OUT the
    generated text: ``after``'s segments that ``before`` already held, and
    none of the new ones (lane build31b, 2026-11-29: review31's F3).

    WHY. A generated draft is LinkedIn's model writing about him, and it can
    say anything -- "you have reached your limit", "4 of 6 credits" -- so read
    with the overlay it was a limit state or a count nobody drew. The new
    segments are exactly the text the receipt returns, so what is left out is
    what the receipt says was generated, and ``searched_in`` says so.

    WHAT IT CANNOT TELL APART, said rather than hidden: a counter whose text
    CHANGES during the wait is new text by this rule, and is left out with the
    draft; the first fire's skeleton shows whether one exists. And the reading
    BEFORE (the overlay's first reading, after its page loaded) is the baseline
    itself: text already drawn by then cannot be told from the page's own."""
    kept, _fresh = _split_after(before, after)
    return _quota_over([text for _path, text in kept], SEARCHED_IN_AFTER)


def _quota_over(texts: list[str], where: str) -> dict[str, Any]:
    """The quota rule over a list of text segments, as :func:`quota_in_tree` reads it."""
    shown = [text for text in texts if QUOTA_INDICATOR.search(text) or LIMIT_REACHED.search(text)]
    if not shown:
        matched = MATCHED_NOTHING
    elif any(LIMIT_REACHED.search(text) for text in shown):
        matched = MATCHED_LIMIT_STATE
    else:
        matched = MATCHED_USAGE_WORD
    numbers = [int(n) for text in shown for n in re.findall(r"\d+", text)][:8]
    return {"searched_in": where, "searched_for": QUOTA_SEARCHED_FOR, "matched": matched,
            "numbers": numbers, "the_words_are": QUOTA_WORDS_ARE}


def quota_refusal(quota_before: dict[str, Any]) -> Optional[dict[str, Any]]:
    """The refusal to act when a reading taken BEFORE the act matched a
    limit-reached phrase; None otherwise. A refusal on a measured state only:
    a usage word, a count that reads full, or a reading that matched nothing
    never refuses, and nothing infers a limit from them."""
    if isinstance(quota_before, dict) and quota_before.get("matched") == MATCHED_LIMIT_STATE:
        return {"refused": QUOTA_STATE_SHOWN,
                "why": ("a reading taken before the act matched a limit-reached phrase, so the "
                        "act was not made; the phrase is not quoted"),
                "quota": {"before": quota_before}}
    return None


async def await_stable(
    read: Callable[[], Awaitable[Any]],
    *,
    bound_s: float = GENERATION_BOUND_S,
    window_s: float = STABLE_WINDOW_S,
    poll_s: float = POLL_S,
    sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> dict[str, Any]:
    """Read until the reading has CHANGED and then held still for
    ``window_s``, or ``bound_s`` has passed. NEVER RAISES on the page's
    account: a read that fails ends the wait, unstable, on the last reading.

    Returns ``{"tree": <last reading>, "stable": bool, "changed": bool,
    "waited_ms": int, "reads": int}``. ``stable`` is true only for a reading
    that changed and then held; a page that never changed is not called
    stable, it is a fire that changed nothing.
    """
    started = clock()
    reads = 0
    try:
        first = await read()
    except Exception:  # noqa: BLE001 - a failed read ends the wait, never quotes the page
        return {"tree": None, "stable": False, "changed": False,
                "waited_ms": max(0, int(round((clock() - started) * 1000))), "reads": reads}
    reads = 1
    last, changed, last_change = first, False, started
    while True:
        now = clock()
        if changed and now - last_change >= window_s:
            stable = True
            break
        if now - started >= bound_s:
            stable = False
            break
        await sleep(max(0.0, min(poll_s, bound_s - (now - started))))
        try:
            current = await read()
        except Exception:  # noqa: BLE001
            stable = False
            break
        reads += 1
        if current != last:
            last, changed, last_change = current, True, clock()
    return {"tree": last, "stable": stable, "changed": changed,
            "waited_ms": max(0, int(round((clock() - started) * 1000))), "reads": reads}


def measure(before: Any, outcome: dict[str, Any], *, quota_before: dict[str, Any]) -> dict[str, Any]:
    """The first fire's return block, from the reading before the act and the
    wait's outcome after it. Prints no claim it did not measure."""
    after = outcome.get("tree")
    quota = {"before": quota_before, "after": quota_after_the_generation(before, after)}
    block: dict[str, Any] = {"waited_ms": int(outcome.get("waited_ms") or 0),
                             "stable": bool(outcome.get("stable")), "quota": quota}
    subtree = changed_subtree(before, after) if after is not None else None
    if subtree is None:
        block.update({"generated": False, "reason": NO_CHANGE_WITHIN_BOUND})
        return block
    block.update({"generated": True, "text": new_text(before, after), "skeleton": skeleton(subtree)})
    return block
