"""The ONE confirmation a post's or a comment's delete may answer -- classified, or refused.

Ruling ``DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM`` (the team lead, 2026-11-29, on the operator's
answer "b" to lane deletes33's Q1; registered in ``_audit/2026-11-29-rulings-deletes33.md``). It is
the narrow exception to ``J-163-RECEIPT-ONLY-WRITE``, whose confirmation is reported and never
answered: for census rows ``M C19`` (a post) and ``M C31`` (a comment) ONLY, the delete may answer
EXACTLY ONE confirmation, and only a dialog CLASSIFIED as that delete's confirm.

AN ALLOW-LIST OF THE EXACT SHAPE, NOT A DENY-LIST OF KINDS. Rebuilt 2026-11-29 on the cold boundary
review's F1 (review33c): the first build closed the button WORDS and enumerated the control KINDS it
thought of, and 20 of 20 dialogs the ruling says must refuse were answered -- a label that differs
from the face, visible prose under ``aria-hidden``, an ``<input type=submit>``, a ``<select>``, a
combobox, a ``role=link`` span, a post's confirm met while deleting a comment. Now a dialog is
answered only when EVERY part of it is a part this module names:

* it opened AFTER the delete press (no dialog was DRAWN before it), and it is the ONLY DRAWN
  dialog -- ruling ``DIALOG-COUNTS-WHEN-DRAWN``: a ``<dialog open>``, or a ``role=dialog`` or
  ``role=alertdialog`` element that is visible (not ``hidden``, not ``aria-hidden="true"``, and
  not under display:none or visibility:hidden as the page's own markup states them). A CLOSED
  ``<dialog>`` is not drawn and does not count; a second open or visible dialog refuses;
* every element in it is a structural tag (:data:`STRUCTURAL_TAGS`) carrying no role but a
  structural one (:data:`STRUCTURAL_ROLES`, every token), no ``tabindex`` of 0 or more, no
  ``contenteditable``, no inline handler -- or it is a ``<button>`` ELEMENT; nothing else, of any
  kind, at any depth;
* every button's visible face and every name it carries (``aria-label``, ``title``) are the SAME
  closed word, and no button is named by ``aria-labelledby``. An icon-only button (no face) may
  carry a SAFE word only;
* exactly ONE button is destructive, its word in :data:`DESTRUCTIVE_WORDS` for this act, and every
  other button's word is in :data:`SAFE_WORDS`;
* it has exactly ONE heading, and the heading is this act's (:data:`HEADINGS`): the delete kind is
  BOUND to the confirm, so a post's confirm met while deleting a comment refuses, and the other way;
* its prose -- every drawn word outside the buttons and the heading, ``aria-hidden`` included
  (only ``hidden`` hides), and the names and descriptions its elements carry -- uses only this
  act's closed vocabulary (:data:`PROSE_WORDS`). No item noun but the act's own, no number, no
  "also", "all", "every" or "and": a dialog naming another item, or offering more than the item,
  has no words to do it with. CLOSED BY WORD, NOT BY SENTENCE, because no LinkedIn confirm has
  ever been captured: a sentence list would be a guess at wording, and a word list guesses only at
  vocabulary;
* the dialog's own name (``aria-label``) is this act's heading, its ``aria-labelledby`` names only
  its heading, and every ``aria-describedby`` in it points inside it.

ANYTHING ELSE REFUSES, BEFORE ANY PRESS, and the refusal carries a NARROW record: counts, closed
reason codes, and words only where a word is in a closed vocabulary (review16's finding A: no
unmatched word, no length, no hash) -- so the next round builds on real markup without having read
a sentence of it.

THE RECEIPT IS UNCHANGED. Whether the item is gone is ``delete_receipts``' differential's to say.
This module decides only whether ONE press may be made inside one dialog, and which.

NOT EXTENDED. ``M C17``, ``M C22``, ``M M12`` and the draft keep their own capture-first routes:
:data:`ACTIONS` is the two, and :func:`classify` refuses any other action outright.

WHERE IT STANDS. No LinkedIn confirm dialog has ever been captured; every dialog this module has
read is SYNTHETIC (``tests/test_delete_confirm.py``). That is why the shape is closed and a refusal
is the default: a refusal ends the sitting, and he deletes the item on the website. The one
measured over-refusal is RULED away (review33c's F9, ``DIALOG-COUNTS-WHEN-DRAWN``): 104 of the
279 tracked fixtures carry a closed ``<dialog>``, his own post's new markup carries two, and a
closed dialog counted as drawn refused every fire there before its press.
THE WARM RE-READ'S THREE (review33c, 2026-11-30), each red first on its cases:

* W4, RULED as an amendment to ``DIALOG-COUNTS-WHEN-DRAWN``: a dialog that is ``aria-hidden`` ON
  ITSELF still COUNTS when it holds a heading. ``aria-hidden`` hides from assistive technology,
  not from the eye; the captures' 72 self-hidden dialogs are dormant shells holding none, so his
  posts' permalink pages still draw no dialog before the press.
* W5: a browser keeps the FIRST of two same-named attributes, and so does this reader. Any
  duplicate attribute on or inside a dialog refuses (``duplicate_attribute``): never pick a value.
* W6, RULED: a delete button whose visible face (an ``aria-hidden`` span) is a closed word and
  whose screen-reader twin (a ``visually-hidden`` span) is the SAME word, or that word plus the
  item's own kind, is answered, and pressed by the twin, its accessible name. Every other twin
  text refuses, a twin on any other button refuses, and a face span with no twin, name or other
  text refuses. It leans on the class name ``visually-hidden``: a heuristic, stated so.
* W6a (W-BIS): the twin path is taken ONLY when the button holds a ``visually-hidden`` span.
  Every other button takes the normal path, so an empty ``aria-hidden`` icon span beside visible
  text adds nothing, and a face equal to its ``aria-label`` agrees with it.
* W6b (W-BIS): a label in ``visually-hidden`` spans ALONE is the button's NAME, so the button is
  an icon button, exactly as its ``aria-label`` twin is: a destructive one refuses under
  ``destructive_icon``, and a safe one (Dismiss, Close) stays answerable.

THE WIRING SPEC (review33c's F10, a spec item and no code here). When a press is wired, the
after-reading is taken only after a BOUNDED WAIT for a drawn dialog: press, then poll the page's
drawn dialogs up to a bound, then read. An after-reading taken early reaches ``no_confirm`` by a
race -- nothing pressed, and the receipt reading the item still there: safe, but the act fails for
nothing. The one press is then found by its accessible name (the verdict's ``press``), exactly,
inside the one drawn dialog. The bound is UNMEASURED: the first fire measures how long LinkedIn
takes to draw its confirm.

It is wired to NO press: the two deletes are sanctioned and NOT performable until the cold
boundary review re-reads this classifier and a GO names them. Their first fire is item 4's
sitting.

PURE: the standard library's ``html.parser`` and ``re`` over a page's markup; no page, no browser.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any, Optional

#: The ruling every verdict here rests on, by its registered id.
RULING = "DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM"

#: Which dialogs count toward "the only dialog": the drawn ones (the team lead, 2026-11-29).
DRAWN_RULING = "DIALOG-COUNTS-WHEN-DRAWN"

#: The two acts the ruling reaches, by their writes' action names.
ACTIONS: tuple[str, ...] = ("set_post_deleted", "set_comment_deleted")

#: Each act's destructive words: "Delete" and its exact variant for that item. Whole visible
#: faces, compared exactly after whitespace is collapsed. Closed: a word not here is unknown.
DESTRUCTIVE_WORDS: dict[str, frozenset[str]] = {
    "set_post_deleted": frozenset({"Delete", "Delete post"}),
    "set_comment_deleted": frozenset({"Delete", "Delete comment"}),
}

#: The buttons a confirm may draw beside its destructive one, none of which deletes anything.
SAFE_WORDS: frozenset[str] = frozenset({"Cancel", "Dismiss", "Close", "No", "Go back"})

#: Each act's heading: the one heading its confirm may draw, which binds the delete KIND to the
#: dialog. "Delete" alone names no kind, so it is no heading.
HEADINGS: dict[str, frozenset[str]] = {
    "set_post_deleted": frozenset({"Delete post?", "Delete post"}),
    "set_comment_deleted": frozenset({"Delete comment?", "Delete comment"}),
}

#: The words a confirm's prose may use besides its act's own noun, casefolded. None names an item,
#: a count, or more than one thing.
_COMMON_PROSE: frozenset[str] = frozenset({
    "are", "you", "sure", "want", "to", "permanently", "remove", "delete", "this", "from",
    "linkedin", "it", "can't", "cannot", "be", "undone", "do", "will", "your",
})

#: The punctuation a confirm's prose may use.
_PUNCTUATION: frozenset[str] = frozenset({"?", ".", ",", "!"})

#: Each act's prose vocabulary: the common words, the punctuation, and its OWN noun, singular.
PROSE_WORDS: dict[str, frozenset[str]] = {
    "set_post_deleted": _COMMON_PROSE | _PUNCTUATION | {"post"},
    "set_comment_deleted": _COMMON_PROSE | _PUNCTUATION | {"comment"},
}

#: Every button word this module can know. A drawn button whose words are not one of these is
#: COUNTED, never kept -- so a reading carries no page string out (review16's finding A).
CLOSED_WORDS: frozenset[str] = (
    DESTRUCTIVE_WORDS["set_post_deleted"] | DESTRUCTIVE_WORDS["set_comment_deleted"] | SAFE_WORDS
)

#: Each act's own kind, the one word a screen-reader twin may add to its face (W6).
KINDS: dict[str, str] = {"set_post_deleted": "post", "set_comment_deleted": "comment"}

#: Every twin text this module can know: a closed word, or a closed word plus a kind (W6).
CLOSED_TWINS: frozenset[str] = CLOSED_WORDS | frozenset(
    word + " " + kind for word in CLOSED_WORDS for kind in KINDS.values()
)

#: Every heading word this module can know; any other heading is counted, never kept.
CLOSED_HEADINGS: frozenset[str] = HEADINGS["set_post_deleted"] | HEADINGS["set_comment_deleted"]

#: Every prose token this module can know; any other is counted, never kept.
CLOSED_PROSE: frozenset[str] = PROSE_WORDS["set_post_deleted"] | PROSE_WORDS["set_comment_deleted"]

#: The tags a confirm may be built of, outside its buttons: block and phrasing structure, the
#: inline SVG an icon is drawn with, and LinkedIn's icon element. Every other tag -- a control, a
#: form part, embedded content, a script, an unknown custom element -- refuses.
STRUCTURAL_TAGS: frozenset[str] = frozenset({
    "div", "span", "p", "h1", "h2", "h3", "h4", "h5", "h6", "header", "footer", "section",
    "strong", "b", "em", "i", "small", "br", "hr", "ul", "ol", "li", "img", "li-icon",
    "svg", "path", "g", "use", "circle", "rect", "line", "polyline", "polygon", "ellipse",
    "defs", "symbol", "title", "image", "dialog",
})

#: The tags a BUTTON may hold: its face's phrasing and its icon. A block, a heading or a control
#: inside a button refuses.
BUTTON_CONTENT_TAGS: frozenset[str] = frozenset({
    "span", "strong", "b", "em", "i", "small", "br", "img", "li-icon",
    "svg", "path", "g", "use", "circle", "rect", "line", "polyline", "polygon", "ellipse",
    "defs", "symbol", "title", "image",
})

#: The roles an element in a confirm may carry: WAI-ARIA's window and document-structure roles
#: that take no input. EVERY token of a role attribute must be one; a widget role, a composite,
#: a landmark, a live region or an unknown token refuses.
STRUCTURAL_ROLES: frozenset[str] = frozenset({
    "dialog", "alertdialog", "document", "heading", "img", "presentation", "none", "group",
    "generic", "separator",
})

_HEADING_TAGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})
_VOID = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param",
    "source", "track", "wbr",
})
_TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)?|[^\sa-z]")

#: The closed reason codes a reading or a verdict may carry, and what each means.
REASONS: dict[str, str] = {
    "open_before": "a dialog was already drawn before the press",
    "dialogs": "more than one dialog is drawn after the press",
    "element": "the dialog holds an element its shape does not allow (a control, a form part, "
               "embedded content, or an unknown tag)",
    "role": "an element carries a role that is not structural",
    "focusable": "an element is made focusable (tabindex 0 or more)",
    "editable": "an element is editable (contenteditable)",
    "handler": "an element carries an inline event handler",
    "button_word": "a button's word is in no closed vocabulary",
    "button_names_disagree": "a button's visible face and its name differ",
    "button_labelledby": "a button is named by aria-labelledby",
    "button_role": "a button carries a role other than button",
    "button_content": "a button holds a block, a heading or a control",
    "button_disabled": "a button is disabled",
    "destructive_icon": "a destructive word names a button with no visible face",
    "destructive_count": "the dialog does not draw exactly one destructive button for this act",
    "other_act_word": "a button carries the other act's word",
    "heading": "the dialog does not draw exactly one heading, this act's",
    "heading_word": "a heading's words are in no closed vocabulary",
    "prose": "the dialog's words are not all in this act's closed vocabulary",
    "dialog_name": "the dialog is named otherwise than this act's heading",
    "dialog_labelledby": "the dialog's aria-labelledby names something other than its heading",
    "described_outside": "an aria-describedby points outside the dialog",
    "duplicate_attribute": "an element on or inside the dialog repeats an attribute, which a "
                           "browser and this reader could read differently",
    "twin_word": "a button's screen-reader twin is not the exact pattern: its own face, or that "
                 "face plus the item's kind, on the one destructive button",
}


def _collapse(text: str) -> str:
    return " ".join(text.split())


def _style(attr: dict[str, str]) -> tuple[bool, Optional[str]]:
    """What an element's own inline ``style`` says about drawing it: whether it sets
    display:none, and the visibility it sets (``"hidden"``, ``"visible"`` or ``None``).
    The last declaration of each wins, as in CSS; no stylesheet is read."""
    display_none, visibility = False, None
    for declaration in attr.get("style", "").lower().split(";"):
        name, _, value = declaration.partition(":")
        name, value = name.strip(), value.strip()
        if name == "display":
            display_none = value.split("!")[0].strip() == "none"
        elif name == "visibility":
            word = value.split("!")[0].strip()
            visibility = "visible" if word == "visible" else ("hidden" if word in ("hidden", "collapse") else None)
    return display_none, visibility


@dataclass(frozen=True)
class DialogReading:
    """What one page draws in the way of dialogs: closed words, closed codes and counts only.

    ``buttons`` are the closed words of buttons whose visible face and every name agree;
    ``icon_buttons`` the closed words of buttons with no face, named by ``aria-label`` or
    ``title``; ``headings`` and ``dialog_names`` closed heading words; ``prose`` the dialog's
    prose tokens that are closed-vocabulary words. ``violations`` maps each act-independent
    reason code (:data:`REASONS`) to how many times the shape broke it. Nothing else of the page
    is kept.
    """

    dialogs: int
    buttons: tuple[str, ...]
    icon_buttons: tuple[str, ...]
    headings: tuple[str, ...]
    dialog_names: tuple[str, ...]
    prose: tuple[str, ...]
    violations: tuple[tuple[str, int], ...]
    #: Buttons in the screen-reader twin pattern (W6): (visible face, hidden twin), both
    #: closed words. Which act each may answer for is :func:`classify`'s to say.
    twin_buttons: tuple[tuple[str, str], ...] = ()

    def violation(self, code: str) -> int:
        return dict(self.violations).get(code, 0)


class _Reader(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[dict[str, Any]] = []
        self.dialogs = 0
        self.buttons: list[str] = []
        self.icon_buttons: list[str] = []
        self.twin_buttons: list[tuple[str, str]] = []
        self.headings: list[str] = []
        self.dialog_names: list[str] = []
        self.prose_chunks: list[str] = []
        self.counts: dict[str, int] = {}
        self.inside_ids: set[str] = set()
        self.heading_ids: set[str] = set()
        self.described_by: list[str] = []
        self.dialog_labelled_by: list[str] = []

    # -- state -----------------------------------------------------------
    def _count(self, code: str) -> None:
        self.counts[code] = self.counts.get(code, 0) + 1

    def _in_dialog(self) -> bool:
        return any(entry["dialog"] for entry in self.stack)

    def _hidden(self) -> bool:
        return any(entry["hidden"] for entry in self.stack)

    def _undrawn(self) -> bool:
        """Under something that draws nothing: ``hidden``, display:none, a closed <dialog>."""
        return any(entry["undrawn"] for entry in self.stack)

    def _button(self) -> Optional[dict[str, Any]]:
        for entry in reversed(self.stack):
            if entry["button"]:
                return entry
        return None

    def _twin_part(self, button: dict[str, Any]) -> Optional[str]:
        """Which twin span the current text sits in, inside ``button`` (W6)."""
        for entry in reversed(self.stack):
            if entry is button:
                return None
            if entry["twin"]:
                return entry["twin"]
        return None

    def _heading(self) -> Optional[dict[str, Any]]:
        for entry in reversed(self.stack):
            if entry["heading"]:
                return entry
        return None

    # -- elements --------------------------------------------------------
    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        # W5: a browser keeps the FIRST of two same-named attributes; so does this reader,
        # and it notes the repetition, so a dialog carrying one can refuse.
        attr: dict[str, str] = {}
        duplicated = False
        for name, value in attrs:
            key = name.lower()
            if key in attr:
                duplicated = True
                continue
            attr[key] = value or ""
        tokens = attr.get("role", "").lower().split()
        hidden = "hidden" in attr
        is_dialog = tag == "dialog" or (bool(tokens) and tokens[0] in ("dialog", "alertdialog"))
        # CONTENT is hidden by ``hidden`` only (review33c's F1): prose and buttons under
        # aria-hidden or a style are still drawn as far as a refusal is concerned.
        drawn = not (hidden or self._hidden())
        # A DIALOG counts only when it is DRAWN (DIALOG-COUNTS-WHEN-DRAWN): not a closed
        # <dialog>, not under ``hidden``, display:none, a closed <dialog> or an effective
        # visibility:hidden as the page's own markup states them, and not aria-hidden itself.
        display_none, own_visibility = _style(attr)
        visibility = own_visibility or (self.stack[-1]["visibility"] if self.stack else "visible")
        closed_dialog = tag == "dialog" and "open" not in attr
        undrawn_here = hidden or display_none or closed_dialog
        candidate = (
            is_dialog and drawn and not undrawn_here and not self._undrawn()
            and visibility != "hidden"
        )
        self_hidden = attr.get("aria-hidden", "").strip().lower() == "true"
        dialog_drawn = candidate and not self_hidden
        # W4, RULED: a dialog aria-hidden ON ITSELF is a SHELL, and it counts when it holds a
        # heading -- decided at its end, once its content has been read.
        shell = candidate and self_hidden
        inside = self._in_dialog()
        if dialog_drawn:
            self.dialogs += 1
        if drawn and not undrawn_here and not self._undrawn() and (
            tag in _HEADING_TAGS or "heading" in tokens
        ):
            for held in self.stack:
                if held["shell"]:
                    held["shell_heading"] = True
        if duplicated and (inside or dialog_drawn or shell):
            self._count("duplicate_attribute")
        entry = {"tag": tag, "dialog": dialog_drawn, "hidden": hidden, "undrawn": undrawn_here,
                 "visibility": visibility, "button": False, "shell": shell, "shell_heading": False,
                 "heading": False, "face": [], "label": "", "title": "", "labelledby": False,
                 "role_ok": True, "disabled": False, "content_ok": True,
                 "twin": None, "twin_faces": 0, "twin_hiddens": 0,
                 "twin_face": [], "twin_hidden": [], "twin_other": []}
        # W6: a span inside a button is a twin part -- the visible face when aria-hidden, the
        # screen-reader twin when visually-hidden.
        holder = self._button()
        if holder is not None and tag == "span" and drawn:
            if self_hidden:
                entry["twin"] = "face"
                holder["twin_faces"] += 1
            elif "visually-hidden" in attr.get("class", "").split():
                entry["twin"] = "hidden"
                holder["twin_hiddens"] += 1
        if drawn and (inside or dialog_drawn):
            self._element(tag, attr, tokens, entry, dialog_drawn, inside)
        if tag in _VOID:
            if entry["button"]:
                self._finish_button(entry)
            return
        self.stack.append(entry)

    def _element(self, tag: str, attr: dict[str, str], tokens: list[str], entry: dict[str, Any],
                 is_dialog: bool, inside: bool) -> None:
        element_id = attr.get("id", "").strip()
        if element_id:
            self.inside_ids.add(element_id)
        self.described_by += attr.get("aria-describedby", "").split()
        if is_dialog and not inside:
            label = _collapse(attr.get("aria-label", ""))
            if label:
                if label in CLOSED_HEADINGS:
                    self.dialog_names.append(label)
                else:
                    self._count("dialog_name")
            self.dialog_labelled_by += attr.get("aria-labelledby", "").split()
            return
        button = self._button()
        if button is not None and tag not in BUTTON_CONTENT_TAGS:
            button["content_ok"] = False
        if tag == "input" and attr.get("type", "").strip().lower() == "hidden":
            return
        if tag == "button":
            entry["button"] = True
            entry["label"] = _collapse(attr.get("aria-label", ""))
            entry["title"] = _collapse(attr.get("title", ""))
            entry["labelledby"] = "aria-labelledby" in attr
            entry["role_ok"] = not tokens or tokens == ["button"]
            entry["disabled"] = "disabled" in attr or attr.get("aria-disabled", "").strip().lower() == "true"
            if button is not None:
                button["content_ok"] = False
        elif tag not in STRUCTURAL_TAGS:
            self._count("element")
        elif any(token not in STRUCTURAL_ROLES for token in tokens):
            self._count("role")
        if tag in _HEADING_TAGS or "heading" in tokens:
            entry["heading"] = True
            if element_id:
                self.heading_ids.add(element_id)
        if not entry["button"]:
            tabindex = attr.get("tabindex", "").strip()
            if tabindex and not tabindex.startswith("-"):
                self._count("focusable")
            if "contenteditable" in attr and attr["contenteditable"].strip().lower() != "false":
                self._count("editable")
            if tag == "img" and ("usemap" in attr or "ismap" in attr):
                self._count("element")
        if any(name.startswith("on") for name in attr):
            self._count("handler")
        if not entry["button"] and button is None:
            for name in ("aria-label", "title", "alt", "aria-description"):
                if attr.get(name, "").strip():
                    self.prose_chunks.append(attr[name])

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                for entry in reversed(self.stack[index:]):
                    self._finish(entry)
                del self.stack[index:]
                return

    def finish(self) -> None:
        for entry in reversed(self.stack):
            self._finish(entry)
        self.stack.clear()

    def _finish(self, entry: dict[str, Any]) -> None:
        if entry["shell"] and entry["shell_heading"]:
            self.dialogs += 1  # W4: a self-hidden dialog that holds a heading is drawn
        if entry["button"]:
            self._finish_button(entry)
        elif entry["heading"]:
            face = _collapse("".join(entry["face"]))
            if face in CLOSED_HEADINGS:
                self.headings.append(face)
            else:
                self._count("heading_word")

    def _finish_button(self, entry: dict[str, Any]) -> None:
        face = _collapse("".join(entry["face"]))
        names = [name for name in (entry["label"], entry["title"]) if name]
        if entry["labelledby"]:
            self._count("button_labelledby")
        if not entry["role_ok"]:
            self._count("button_role")
        if not entry["content_ok"]:
            self._count("button_content")
        if entry["disabled"]:
            self._count("button_disabled")
        other = _collapse("".join(entry["twin_other"]))
        if entry["twin_hiddens"] and not entry["twin_faces"] and not other:
            # W6b (W-BIS): a label in visually-hidden spans ALONE is the button's NAME, so the
            # button is an icon button, as its aria-label twin is -- a destructive one refuses
            # under destructive_icon, and Dismiss or Close stays answerable.
            names = names + [_collapse("".join(entry["twin_hidden"]))]
            face = ""
        elif entry["twin_hiddens"]:
            # W6, its trigger narrowed by W6a (W-BIS): the twin path only when the button holds
            # a visually-hidden span. Only the EXACT pattern is read: one face span, one
            # visually-hidden twin, no other text, no other name.
            twin_face = _collapse("".join(entry["twin_face"]))
            twin = _collapse("".join(entry["twin_hidden"]))
            exact = (entry["twin_faces"] == 1 and entry["twin_hiddens"] == 1 and not other and not names)
            if exact and twin_face in CLOSED_WORDS and twin in CLOSED_TWINS:
                self.twin_buttons.append((twin_face, twin))
            else:
                self._count("twin_word")
            return
        elif entry["twin_faces"] and not names and not other:
            # A FACE ONLY (W6's choice (a), kept by W6a): aria-hidden text with no name and no
            # other text, so its accessible name is empty, and it refuses.
            self._count("twin_word")
            return
        # Every other button takes the NORMAL path: an empty icon span adds nothing, and a
        # face equal to its name agrees with it (W6a).
        if face:
            if any(name != face for name in names):
                self._count("button_names_disagree")
            elif face in CLOSED_WORDS:
                self.buttons.append(face)
            else:
                self._count("button_word")
        elif names and all(name == names[0] for name in names) and names[0] in CLOSED_WORDS:
            self.icon_buttons.append(names[0])
        elif names and any(name != names[0] for name in names):
            self._count("button_names_disagree")
        else:
            self._count("button_word")

    # -- text ------------------------------------------------------------
    def handle_data(self, data: str) -> None:
        if not self._in_dialog() or self._hidden():
            return
        button = self._button()
        if button is not None:
            button["face"].append(data)
            part = self._twin_part(button)
            button["twin_" + part if part else "twin_other"].append(data)
            return
        heading = self._heading()
        if heading is not None:
            heading["face"].append(data)
            return
        self.prose_chunks.append(data)


def read_dialogs(html: str) -> DialogReading:
    """The page's dialogs and what they draw, as closed words and codes. PURE."""
    reader = _Reader()
    reader.feed(html or "")
    reader.close()
    reader.finish()
    text = " ".join(reader.prose_chunks).casefold().replace("\u2019", "'")
    kept: list[str] = []
    for token in _TOKEN.findall(text):
        if token in CLOSED_PROSE:
            kept.append(token)
        else:
            reader._count("prose")
    if any(ref not in reader.inside_ids for ref in reader.described_by):
        reader._count("described_outside")
    if any(ref not in reader.heading_ids for ref in reader.dialog_labelled_by):
        reader._count("dialog_labelledby")
    return DialogReading(
        dialogs=reader.dialogs,
        buttons=tuple(reader.buttons),
        icon_buttons=tuple(reader.icon_buttons),
        headings=tuple(reader.headings),
        dialog_names=tuple(reader.dialog_names),
        prose=tuple(kept),
        violations=tuple(sorted(reader.counts.items())),
        twin_buttons=tuple(reader.twin_buttons),
    )


def narrow_record(reading: DialogReading) -> dict[str, Any]:
    """The dialog as a refusal may keep it: counts, closed words, and closed reason codes. The
    prose is reported only as closed or not -- never its words, never how many."""
    destructive = DESTRUCTIVE_WORDS["set_post_deleted"] | DESTRUCTIVE_WORDS["set_comment_deleted"]
    kept_destructive: dict[str, int] = {}
    kept_safe: dict[str, int] = {}
    for name in reading.buttons + reading.icon_buttons + tuple(face for face, _ in reading.twin_buttons):
        bucket = kept_destructive if name in destructive else kept_safe
        bucket[name] = bucket.get(name, 0) + 1
    violations = dict(reading.violations)
    prose_closed = violations.pop("prose", 0) == 0
    return {
        "dialogs": reading.dialogs,
        "buttons_destructive": kept_destructive,
        "buttons_safe": kept_safe,
        "headings": list(reading.headings),
        "prose_closed": prose_closed,
        "violations": violations,
    }


def _verdict(kind: str, reasons: list[str], after: DialogReading, press: Optional[str] = None) -> dict[str, Any]:
    why = "; ".join(REASONS[code] for code in reasons) if reasons else (
        "no dialog was drawn after the press: nothing is answered, and the differential receipt "
        "says whether the item is gone" if kind == "no_confirm" else
        "one dialog, opened by the press, in the exact shape this act's confirm is allowed: one "
        "destructive button, every other button safe, this act's heading and words, and nothing else")
    return {"kind": kind, "press": press, "presses": 1 if kind == "answer" else 0, "why": why,
            "reasons": tuple(reasons), "ruling": RULING, "narrow": narrow_record(after)}


def classify(action: str, before: DialogReading, after: DialogReading) -> dict[str, Any]:
    """Whether ONE press may answer the dialog the delete press drew, and which.

    ``kind`` is ``"answer"`` (press exactly ``press``, once), ``"no_confirm"`` (nothing was
    drawn: nothing is pressed, and the receipt decides) or ``"refused"`` (press NOTHING;
    ``reasons`` holds every closed code the shape broke, ``why`` says them in words, and
    ``narrow`` is the dialog's narrow record).
    """
    if action not in ACTIONS:
        raise ValueError(
            "%r is not one of the two deletes ruling %s reaches; it keeps its own capture-first "
            "route and answers no confirmation" % (action, RULING)
        )
    if before.dialogs:
        return _verdict("refused", ["open_before"], after)
    if after.dialogs == 0:
        return _verdict("no_confirm", [], after)
    if after.dialogs > 1:
        return _verdict("refused", ["dialogs"], after)
    reasons = [code for code, count in after.violations if count]
    other = next(a for a in ACTIONS if a != action)
    if len(after.headings) != 1 or after.headings[0] not in HEADINGS[action] or (
        after.violation("heading_word")
    ):
        reasons.append("heading")
    if any(name not in HEADINGS[action] for name in after.dialog_names):
        reasons.append("dialog_name")
    if any(token not in PROSE_WORDS[action] for token in after.prose):
        reasons.append("prose")
    allowed = DESTRUCTIVE_WORDS[action] | SAFE_WORDS
    if any(name not in allowed for name in after.buttons + after.icon_buttons):
        reasons.append("other_act_word" if any(
            name in DESTRUCTIVE_WORDS[other] for name in after.buttons + after.icon_buttons
        ) else "button_word")
    if any(name in DESTRUCTIVE_WORDS[action] for name in after.icon_buttons):
        reasons.append("destructive_icon")
    # W6: a twin answers only as THIS act's destructive button, its twin the face itself or
    # the face plus this act's kind; the press is the twin, the button's accessible name.
    twins = [twin for face, twin in after.twin_buttons
             if face in DESTRUCTIVE_WORDS[action] and twin in (face, face + " " + KINDS[action])]
    if len(twins) != len(after.twin_buttons):
        reasons.append("twin_word")
    destructive = [name for name in after.buttons if name in DESTRUCTIVE_WORDS[action]] + twins
    if len(destructive) != 1:
        reasons.append("destructive_count")
    if reasons:
        return _verdict("refused", sorted(set(reasons)), after)
    return _verdict("answer", [], after, press=destructive[0])
