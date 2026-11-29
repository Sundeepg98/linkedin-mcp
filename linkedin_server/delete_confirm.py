"""The ONE confirmation a post's or a comment's delete may answer -- classified, or refused.

Ruling ``DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM`` (the team lead, 2026-11-29, on the operator's
answer "b" to lane deletes33's Q1; registered in ``_audit/2026-11-29-rulings-deletes33.md``). It is
the narrow exception to ``J-163-RECEIPT-ONLY-WRITE``, whose confirmation is reported and never
answered: for census rows ``M C19`` (a post) and ``M C31`` (a comment) ONLY, the delete may answer
EXACTLY ONE confirmation, and only a dialog CLASSIFIED as that delete's confirm:

* it opened AFTER the delete press -- no dialog was drawn before it;
* it is the ONLY dialog on the page;
* it holds exactly ONE destructive button, whose whole accessible name is in this module's closed
  vocabulary for that act (:data:`DESTRUCTIVE_WORDS`), and every other button's whole name is in
  the closed :data:`SAFE_WORDS`;
* it names no other item and offers nothing more: no link, no checkbox or switch, no text field,
  and no "also delete ..." option (:data:`ALSO_PHRASES`).

ANYTHING ELSE REFUSES, BEFORE ANY PRESS: a second dialog, an unknown button word, a checkbox, a
text field, an "also" option, a link. The refusal carries a NARROW record of the dialog -- counts,
and words only where a word is in a closed vocabulary (review16's finding A: no unmatched word, no
length, no hash) -- so the next round builds on real markup without having read a sentence of it.

THE RECEIPT IS UNCHANGED. Whether the item is gone is ``delete_receipts``' differential's to say.
This module decides only whether ONE press may be made inside one dialog, and which.

NOT EXTENDED. ``M C17``, ``M C22``, ``M M12`` and the draft keep their own capture-first routes:
:data:`ACTIONS` is the two, and :func:`classify` refuses any other action outright.

WHERE IT STANDS. No LinkedIn confirm dialog has ever been captured; every dialog this module has
read is SYNTHETIC (``tests/test_delete_confirm.py``). That is why the vocabularies are closed and
why a refusal is the default. It is wired to NO press: the two deletes are sanctioned and NOT
performable until the cold boundary review reads this classifier and a GO names them. Their first
fire is item 4's sitting.

PURE: the standard library's ``html.parser`` over a page's markup; no page, no browser.
"""
from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any, Optional

#: The ruling every verdict here rests on, by its registered id.
RULING = "DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM"

#: The two acts the ruling reaches, by their writes' action names.
ACTIONS: tuple[str, ...] = ("set_post_deleted", "set_comment_deleted")

#: Each act's destructive words: "Delete" and its exact variant for that item. Whole accessible
#: names, compared exactly after whitespace is collapsed. Closed: a word not here is unknown.
DESTRUCTIVE_WORDS: dict[str, frozenset[str]] = {
    "set_post_deleted": frozenset({"Delete", "Delete post"}),
    "set_comment_deleted": frozenset({"Delete", "Delete comment"}),
}

#: The buttons a confirm may draw beside its destructive one, none of which deletes anything.
SAFE_WORDS: frozenset[str] = frozenset({"Cancel", "Dismiss", "Close", "No", "Go back"})

#: Text inside the dialog that offers to delete MORE than the item, in any letter case.
ALSO_PHRASES: tuple[str, ...] = (
    "also delete",
    "also remove",
    "delete all",
    "delete everything",
    "and its comments",
    "and all its",
)

_VOID = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param",
    "source", "track", "wbr",
})
_TEXT_INPUT_TYPES = frozenset({"", "text", "search", "email", "tel", "url", "number", "password"})
_CHOICE_ROLES = frozenset({"checkbox", "switch", "radio"})


#: Every button word this module can know: both acts' destructive words and the safe ones. A drawn
#: button whose whole name is not one of these is COUNTED, never kept -- so a reading carries no
#: page string out (review16's finding A), whatever a dialog says.
CLOSED_WORDS: frozenset[str] = (
    DESTRUCTIVE_WORDS["set_post_deleted"] | DESTRUCTIVE_WORDS["set_comment_deleted"] | SAFE_WORDS
)


@dataclass(frozen=True)
class DialogReading:
    """What one page draws in the way of dialogs, counted.

    ``buttons`` are the drawn buttons inside dialogs whose whole accessible name -- an
    ``aria-label`` when it has one, else the text, whitespace collapsed -- is one of
    :data:`CLOSED_WORDS`; every other drawn button is only counted, in ``unmatched_buttons``.
    A button that is ``hidden`` or ``aria-hidden`` is not drawn. Everything else is a count.
    """

    dialogs: int
    buttons: tuple[str, ...]
    unmatched_buttons: int
    checkboxes: int
    text_fields: int
    links: int
    also_phrases: int


class _Reader(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[dict[str, Any]] = []
        self.dialogs = 0
        self.buttons: list[str] = []
        self.unmatched = 0
        self.checkboxes = 0
        self.text_fields = 0
        self.links = 0
        self.dialog_text: list[str] = []

    def _in_dialog(self) -> bool:
        return any(entry["dialog"] for entry in self.stack)

    def _hidden(self) -> bool:
        return any(entry["hidden"] for entry in self.stack)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        attr = {name: (value or "") for name, value in attrs}
        role = attr.get("role", "").strip().lower()
        hidden = "hidden" in attr or attr.get("aria-hidden", "").strip().lower() == "true"
        is_dialog = tag == "dialog" or role in ("dialog", "alertdialog")
        inside = self._in_dialog() or is_dialog
        if is_dialog and not (hidden or self._hidden()):
            self.dialogs += 1
        drawn = inside and not (hidden or self._hidden())
        if drawn:
            kind = attr.get("type", "").strip().lower()
            if tag == "input" and kind in ("checkbox", "radio") or role in _CHOICE_ROLES:
                self.checkboxes += 1
            elif (tag == "input" and kind in _TEXT_INPUT_TYPES) or tag == "textarea" or role == "textbox" or (
                attr.get("contenteditable", "false").strip().lower() in ("", "true")
                and "contenteditable" in attr
            ):
                self.text_fields += 1
            if tag == "a" and "href" in attr:
                self.links += 1
        is_button = drawn and (tag == "button" or role == "button")
        if tag in _VOID:
            return
        self.stack.append({
            "tag": tag,
            "dialog": is_dialog,
            "hidden": hidden,
            "button": is_button,
            "label": attr.get("aria-label", "").strip() if is_button else "",
            "text": [] if is_button else None,
        })

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                for entry in reversed(self.stack[index:]):
                    if entry["button"]:
                        name = entry["label"] or " ".join("".join(entry["text"]).split())
                        if name in CLOSED_WORDS:
                            self.buttons.append(name)
                        else:
                            self.unmatched += 1
                del self.stack[index:]
                return

    def handle_data(self, data: str) -> None:
        if self._in_dialog() and not self._hidden():
            self.dialog_text.append(data)
            for entry in self.stack:
                if entry["button"]:
                    entry["text"].append(data)


def read_dialogs(html: str) -> DialogReading:
    """The page's dialogs and what they draw. PURE."""
    reader = _Reader()
    reader.feed(html or "")
    reader.close()
    text = " ".join("".join(reader.dialog_text).split()).casefold()
    also = sum(text.count(phrase) for phrase in ALSO_PHRASES)
    return DialogReading(
        dialogs=reader.dialogs,
        buttons=tuple(reader.buttons),
        unmatched_buttons=reader.unmatched,
        checkboxes=reader.checkboxes,
        text_fields=reader.text_fields,
        links=reader.links,
        also_phrases=also,
    )


def narrow_record(reading: DialogReading) -> dict[str, Any]:
    """The dialog as a refusal may keep it: counts, and closed words only."""
    destructive = DESTRUCTIVE_WORDS["set_post_deleted"] | DESTRUCTIVE_WORDS["set_comment_deleted"]
    kept_destructive: dict[str, int] = {}
    kept_safe: dict[str, int] = {}
    unmatched = reading.unmatched_buttons
    for name in reading.buttons:
        if name in destructive:
            kept_destructive[name] = kept_destructive.get(name, 0) + 1
        elif name in SAFE_WORDS:
            kept_safe[name] = kept_safe.get(name, 0) + 1
        else:
            unmatched += 1
    return {
        "dialogs": reading.dialogs,
        "buttons_destructive": kept_destructive,
        "buttons_safe": kept_safe,
        "buttons_unmatched": unmatched,
        "checkboxes": reading.checkboxes,
        "text_fields": reading.text_fields,
        "links": reading.links,
        "also_phrases": reading.also_phrases,
    }


def _refused(why: str, after: DialogReading) -> dict[str, Any]:
    return {"kind": "refused", "press": None, "presses": 0, "why": why, "ruling": RULING,
            "narrow": narrow_record(after)}


def classify(action: str, before: DialogReading, after: DialogReading) -> dict[str, Any]:
    """Whether ONE press may answer the dialog the delete press drew, and which.

    ``kind`` is ``"answer"`` (press exactly ``press``, once), ``"no_confirm"`` (nothing was
    drawn: nothing is pressed, and the receipt decides) or ``"refused"`` (press NOTHING; ``why``
    says what was not classified, and ``narrow`` is the dialog's narrow record).
    """
    if action not in ACTIONS:
        raise ValueError(
            "%r is not one of the two deletes ruling %s reaches; it keeps its own capture-first "
            "route and answers no confirmation" % (action, RULING)
        )
    if before.dialogs:
        return _refused(
            "a dialog was already open before the press, so the one drawn after it is not this "
            "delete's confirm", after)
    if after.dialogs == 0:
        return {"kind": "no_confirm", "press": None, "presses": 0, "ruling": RULING,
                "why": "no dialog was drawn after the press: nothing is answered, and the "
                       "differential receipt says whether the item is gone",
                "narrow": narrow_record(after)}
    if after.dialogs > 1:
        return _refused("%d dialogs are drawn after the press; only one may be" % after.dialogs, after)
    if after.checkboxes:
        return _refused("the dialog draws a checkbox or switch, a choice beyond the delete", after)
    if after.text_fields:
        return _refused("the dialog draws a text field, which no delete's confirm needs", after)
    if after.links:
        return _refused("the dialog names another item: it draws %d link(s)" % after.links, after)
    if after.also_phrases:
        return _refused("the dialog offers to delete more than the item (an 'also' option)", after)
    destructive_words = DESTRUCTIVE_WORDS[action]
    unknown = after.unmatched_buttons + sum(
        1 for name in after.buttons if name not in destructive_words | SAFE_WORDS
    )
    if unknown:
        return _refused("%d button(s) carry an unknown word" % unknown, after)
    destructive = [name for name in after.buttons if name in destructive_words]
    if len(destructive) != 1:
        return _refused(
            "the dialog draws %d destructive buttons; exactly one may be answered" % len(destructive),
            after)
    return {"kind": "answer", "press": destructive[0], "presses": 1, "ruling": RULING,
            "why": "one dialog, opened by the press, its one destructive button in the closed "
                   "vocabulary and every other button safe",
            "narrow": narrow_record(after)}
