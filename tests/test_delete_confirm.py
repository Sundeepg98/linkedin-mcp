"""The one confirmation a post's or a comment's delete may answer, held on synthetic dialogs.

Lane deletes33, 2026-11-29, on the ruling DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM (the team lead,
on the operator's answer "b" to the lane's Q1): for M C19 and M C31 ONLY, the delete may answer
EXACTLY ONE confirmation, and only a dialog CLASSIFIED as that delete's confirm. Anything
unclassified refuses before any press, and keeps a narrow record of the dialog.

"Red first, on synthetic dialogs: the classified one answers; each unclassified kind refuses;
the press count is exactly one." -- the team lead's note. Every dialog below is SYNTHETIC: no
capture of LinkedIn's confirm exists, which is the whole reason the classifier is closed.
"""
from __future__ import annotations

import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from linkedin_server import delete_confirm as dc  # noqa: E402

POST = "set_post_deleted"
COMMENT = "set_comment_deleted"


def _page(*dialogs: str) -> str:
    """A synthetic page: some furniture, then each dialog given."""
    furniture = (
        "<header><button>Home</button><a href='https://www.linkedin.com/feed/'>Feed</a></header>"
        "<main><div class='post'><button aria-expanded='false'>Open control menu</button></div></main>"
    )
    return "<html><body>" + furniture + "".join(dialogs) + "</body></html>"


def _dialog(*inner: str, role: str = "dialog") -> str:
    return "<div role='%s' class='artdeco-modal'>%s</div>" % (role, "".join(inner))


DISMISS = "<button aria-label='Dismiss' class='artdeco-modal__dismiss'><svg></svg></button>"
CANCEL = "<button>Cancel</button>"


def _confirm(word: str = "Delete", heading: str = "Delete post?") -> str:
    return _dialog(
        DISMISS,
        "<h2>%s</h2>" % heading,
        "<p>Are you sure you want to permanently remove this from LinkedIn?</p>",
        CANCEL,
        "<button>%s</button>" % word,
    )


EMPTY = _page()


# ---------------------------------------------------------------------------
# 1. The reader: what a page draws, counted
# ---------------------------------------------------------------------------


def test_the_reader_counts_one_dialog_and_its_buttons_by_whole_name():
    reading = dc.read_dialogs(_page(_confirm()))
    assert reading.dialogs == 1
    assert sorted(reading.buttons) == ["Cancel", "Delete", "Dismiss"]
    assert reading.unmatched_buttons == 0
    assert (reading.checkboxes, reading.text_fields, reading.links, reading.also_phrases) == (0, 0, 0, 0)


def test_an_unknown_button_word_is_counted_and_never_kept():
    """No page string leaves the reader: a word outside the closed vocabularies
    is a count, so a dialog's own words never travel (review16's finding A)."""
    reading = dc.read_dialogs(_page(_dialog(CANCEL, "<button>Archive instead</button>")))
    assert reading.buttons == ("Cancel",)
    assert reading.unmatched_buttons == 1
    assert "Archive instead" not in repr(reading)


def test_the_reader_sees_no_dialog_on_a_page_without_one():
    reading = dc.read_dialogs(EMPTY)
    assert reading.dialogs == 0 and reading.buttons == ()


def test_the_reader_counts_an_alertdialog_and_a_dialog_element_too():
    assert dc.read_dialogs(_page(_dialog(CANCEL, role="alertdialog"))).dialogs == 1
    assert dc.read_dialogs(_page("<dialog open><button>Cancel</button></dialog>")).dialogs == 1


def test_a_hidden_button_is_not_drawn():
    page = _page(_dialog(CANCEL, "<button>Delete</button>", "<button hidden>Archive</button>",
                         "<button aria-hidden='true'>Report</button>"))
    assert sorted(dc.read_dialogs(page).buttons) == ["Cancel", "Delete"]


# ---------------------------------------------------------------------------
# 2. The classified confirm answers, with exactly one press
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "action, word, heading",
    [
        (POST, "Delete", "Delete post?"),
        (POST, "Delete post", "Delete post?"),
        (COMMENT, "Delete", "Delete comment?"),
        (COMMENT, "Delete comment", "Delete comment?"),
    ],
)
def test_the_classified_confirm_answers_with_one_press(action, word, heading):
    verdict = dc.classify(action, dc.read_dialogs(EMPTY), dc.read_dialogs(_page(_confirm(word, heading))))
    assert verdict["kind"] == "answer", verdict
    assert verdict["press"] == word
    assert verdict["presses"] == 1


def test_no_dialog_after_the_press_answers_nothing():
    """The press may delete at once: nothing is answered, and the receipt decides."""
    verdict = dc.classify(POST, dc.read_dialogs(EMPTY), dc.read_dialogs(EMPTY))
    assert verdict["kind"] == "no_confirm"
    assert verdict["presses"] == 0 and verdict["press"] is None


# ---------------------------------------------------------------------------
# 3. Every unclassified kind refuses, before any press
# ---------------------------------------------------------------------------


def _unclassified() -> list[tuple[str, str, str, str]]:
    """(name, the page before the press, the page after it, a word the refusal says)."""
    confirm = _confirm()
    return [
        ("open_before_the_press", _page(confirm), _page(confirm), "before the press"),
        ("second_dialog", EMPTY, _page(confirm, _dialog(CANCEL, "<button>OK</button>")), "dialogs"),
        ("unknown_button_word", EMPTY,
         _page(_dialog(CANCEL, "<button>Delete</button>", "<button>Archive instead</button>")), "unknown"),
        ("checkbox", EMPTY,
         _page(_dialog(CANCEL, "<button>Delete</button>",
                       "<input type='checkbox' id='c'><label for='c'>x</label>")), "checkbox"),
        ("switch", EMPTY,
         _page(_dialog(CANCEL, "<button>Delete</button>", "<div role='switch' aria-checked='false'></div>")),
         "checkbox"),
        ("text_field", EMPTY,
         _page(_dialog(CANCEL, "<button>Delete</button>", "<input type='text'>")), "text field"),
        ("textarea", EMPTY,
         _page(_dialog(CANCEL, "<button>Delete</button>", "<textarea></textarea>")), "text field"),
        ("also_delete_option", EMPTY,
         _page(_dialog("<p>This will also delete every reply under it.</p>", CANCEL,
                       "<button>Delete</button>")), "also"),
        ("names_another_item", EMPTY,
         _page(_dialog("<p>Remove <a href='https://www.linkedin.com/feed/update/urn:li:activity:1/'>x</a>?</p>",
                       CANCEL, "<button>Delete</button>")), "names another item"),
        ("two_destructive_buttons", EMPTY,
         _page(_dialog(CANCEL, "<button>Delete</button>", "<button>Delete post</button>")), "destructive"),
        ("no_destructive_button", EMPTY, _page(_dialog(CANCEL, DISMISS)), "destructive"),
        ("the_other_acts_word", EMPTY, _page(_confirm("Delete comment", "Delete comment?")), "unknown"),
    ]


@pytest.mark.parametrize("name, before, after, says", _unclassified())
def test_each_unclassified_kind_refuses_before_any_press(name, before, after, says):
    verdict = dc.classify(POST, dc.read_dialogs(before), dc.read_dialogs(after))
    assert verdict["kind"] == "refused", (name, verdict)
    assert verdict["presses"] == 0 and verdict["press"] is None, name
    assert says in verdict["why"], (name, verdict["why"])


@pytest.mark.parametrize("name, before, after, says", _unclassified())
def test_a_refusal_keeps_a_narrow_record_and_no_page_text(name, before, after, says):
    """Counts and closed words only (review16's finding A): no unmatched word, no
    length, no hash -- so the next round builds on real markup without reading text."""
    verdict = dc.classify(POST, dc.read_dialogs(before), dc.read_dialogs(after))
    narrow = verdict["narrow"]
    flat = repr(narrow)
    for planted in ("Archive instead", "every reply", "Are you sure", "OK"):
        assert planted not in flat, (name, planted)
    for key in ("dialogs", "checkboxes", "text_fields", "links", "also_phrases", "buttons_unmatched"):
        assert isinstance(narrow[key], int), (name, key)
    words = set(narrow["buttons_destructive"]) | set(narrow["buttons_safe"])
    assert words <= set(dc.DESTRUCTIVE_WORDS[POST]) | set(dc.DESTRUCTIVE_WORDS[COMMENT]) | set(dc.SAFE_WORDS)


# ---------------------------------------------------------------------------
# 4. The bounds of the ruling
# ---------------------------------------------------------------------------


def test_the_ruling_reaches_the_post_and_the_comment_only():
    assert set(dc.ACTIONS) == {POST, COMMENT}
    for other in ("set_scheduled_post_deleted", "set_repost_deleted", "set_message_deleted",
                  "set_post_draft_deleted", "set_conversation_deleted"):
        with pytest.raises(ValueError):
            dc.classify(other, dc.read_dialogs(EMPTY), dc.read_dialogs(_page(_confirm())))


def test_the_vocabularies_are_closed_and_hold_the_named_words():
    assert dc.DESTRUCTIVE_WORDS[POST] == frozenset({"Delete", "Delete post"})
    assert dc.DESTRUCTIVE_WORDS[COMMENT] == frozenset({"Delete", "Delete comment"})
    assert not dc.SAFE_WORDS & (dc.DESTRUCTIVE_WORDS[POST] | dc.DESTRUCTIVE_WORDS[COMMENT])
    assert "Delete" not in dc.SAFE_WORDS


def test_the_press_is_never_more_than_one():
    """Over every case in this file, no verdict asks for more than one press."""
    cases = [(EMPTY, _page(_confirm()))] + [(b, a) for _n, b, a, _s in _unclassified()]
    for before, after in cases:
        verdict = dc.classify(POST, dc.read_dialogs(before), dc.read_dialogs(after))
        assert verdict["presses"] in (0, 1)
        assert (verdict["presses"] == 1) == (verdict["kind"] == "answer")


def test_the_module_is_pure():
    import ast

    tree = ast.parse(pathlib.Path(dc.__file__).read_text(encoding="ascii"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module or "")
    assert imported <= {"__future__", "dataclasses", "typing", "html.parser"}, imported
