"""A page's serialised markup as nested nodes, for the pure readers (lane build32, 2026-11-29).

``recommendation_cards`` and ``newsletters`` read one ``page.content()``
snapshot each, never the live page twice, and they share this one parser
rather than each carrying a copy. Drawn text only: ``script``, ``style``,
``template`` and ``noscript`` contribute nothing, and a document that will not
parse reads as an empty one, never as a raise.

Nothing here reads, logs or returns a value by itself: it hands nodes to the
reader that asked, which decides what may leave.
"""
from __future__ import annotations

from html.parser import HTMLParser
from typing import Any, Iterable, Optional

_VOID = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
                   "meta", "param", "source", "track", "wbr"})
_UNDRAWN = frozenset({"script", "style", "template", "noscript"})


class Node:
    """One element: its tag, its attributes, its children (nodes and drawn text)."""

    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag: str, attrs: dict[str, Optional[str]], parent: Optional["Node"]):
        self.tag = tag
        self.attrs = attrs
        self.children: list[Any] = []
        self.parent = parent


class _Tree(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None)
        self._cur = self.root
        self._undrawn = 0

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self._cur)
        self._cur.children.append(node)
        if tag in _UNDRAWN:
            self._undrawn += 1
        if tag not in _VOID:
            self._cur = node

    def handle_startendtag(self, tag, attrs):
        self._cur.children.append(Node(tag, dict(attrs), self._cur))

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


def parse(markup: Any) -> Node:
    """The document's root node. Never raises: an unreadable document is empty."""
    tree = _Tree()
    try:
        tree.feed(markup if isinstance(markup, str) else "")
        tree.close()
    except Exception:  # noqa: BLE001 - a document that will not parse reads as empty
        return Node("#root", {}, None)
    return tree.root


def walk(node: Node) -> Iterable[Node]:
    """Every element under ``node``, ``node`` first, in document order."""
    stack = [node]
    while stack:
        current = stack.pop()
        yield current
        stack.extend(child for child in reversed(current.children) if isinstance(child, Node))


def classes(node: Node) -> list[str]:
    return str(node.attrs.get("class") or "").split()


def text(node: Node) -> str:
    """Every drawn text under ``node``, joined and whitespace-folded."""
    out: list[str] = []
    stack: list[Any] = [node]
    while stack:
        current = stack.pop()
        if isinstance(current, str):
            out.append(current)
        else:
            stack.extend(reversed(current.children))
    return " ".join(" ".join(out).split())
