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
before and after and returned as observed, or ``absent``; a limit-reached state
already shown means NO act -- ``refused: QUOTA_STATE_SHOWN``, a refusal on a
measured state only.

## WHAT IS HERE, AND WHAT IS NOT

* :data:`OVERLAY_TREE_JS`, the one page-side reading: the root's elements,
  their attributes and their text segments, as a closed tree. The CALLER runs
  it; nothing here takes a page, imports the browser or navigates.
* Pure functions over two such trees: :func:`new_segments`,
  :func:`changed_subtree`, :func:`skeleton`, :func:`new_text` and
  :func:`measure`.
* :func:`await_stable`, the bounded wait, over an injected ``read``.
* :func:`quota_in_tree` and :func:`quota_refusal`, the page-side quota rule.

NOT HERE: the WriteSpecs, the gate, the preview, the grant, the tool, the
ledger line, and the boundary change that lets the write door open the
composed addresses. Nothing in the package imports this module;
``tests/test_every_orphan_module_is_ruled.py`` rules it.

## THE QUOTA WORDS ARE UNMEASURED

No capture draws a Premium generation counter or a limit state. So
:data:`QUOTA_INDICATOR` and :data:`LIMIT_REACHED` are a closed guess at
LinkedIn's interface words, and they are written as one: the first fire's
skeleton is what measures them, and the census cell records what it showed.
A reading that matches neither is ``absent``, which claims nothing about a
quota.
"""

from __future__ import annotations

import asyncio
import re
import time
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


def new_segments(before: Any, after: Any) -> list[tuple[tuple[int, ...], str]]:
    """The text segments of ``after`` that ``before`` did not hold, counted as
    a multiset: a second copy of a segment the page already drew is new."""
    held: dict[str, int] = {}
    for _path, text in _texts(before):
        held[text] = held.get(text, 0) + 1
    fresh: list[tuple[tuple[int, ...], str]] = []
    for path, text in _texts(after):
        if held.get(text, 0) > 0:
            held[text] -= 1
        else:
            fresh.append((path, text))
    return fresh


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


def quota_in_tree(tree: Any) -> dict[str, Any]:
    """Any usage or limit indicator the tree draws, in closed words and
    integers: ``{"indicator": "absent" | "shown", "limit_reached": bool,
    "numbers": [int, ...]}``. Never the indicator's text."""
    shown = [text for _path, text in _texts(tree) if QUOTA_INDICATOR.search(text) or LIMIT_REACHED.search(text)]
    if not shown:
        return {"indicator": "absent", "limit_reached": False, "numbers": []}
    numbers = [int(n) for text in shown for n in re.findall(r"\d+", text)][:8]
    return {"indicator": "shown", "limit_reached": any(LIMIT_REACHED.search(t) for t in shown),
            "numbers": numbers}


def quota_refusal(quota_before: dict[str, Any]) -> Optional[dict[str, Any]]:
    """The refusal to act when the overlay ALREADY shows a limit-reached
    state; None otherwise. A refusal on a measured state only."""
    if quota_before.get("limit_reached") is True:
        return {"refused": QUOTA_STATE_SHOWN,
                "why": "the overlay already shows a limit-reached state, so nothing was pressed",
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
    quota = {"before": quota_before, "after": quota_in_tree(after)}
    block: dict[str, Any] = {"waited_ms": int(outcome.get("waited_ms") or 0),
                             "stable": bool(outcome.get("stable")), "quota": quota}
    subtree = changed_subtree(before, after) if after is not None else None
    if subtree is None:
        block.update({"generated": False, "reason": NO_CHANGE_WITHIN_BOUND})
        return block
    block.update({"generated": True, "text": new_text(before, after), "skeleton": skeleton(subtree)})
    return block
