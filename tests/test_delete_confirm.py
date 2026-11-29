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
import re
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
    assert reading.buttons == ("Cancel", "Delete")
    assert reading.icon_buttons == ("Dismiss",)
    assert reading.headings == ("Delete post?",)
    assert reading.violations == ()
    assert set(reading.prose) <= dc.PROSE_WORDS[POST]


def test_an_unknown_button_word_is_counted_and_never_kept():
    """No page string leaves the reader: a word outside the closed vocabularies
    is a count, so a dialog's own words never travel (review16's finding A)."""
    reading = dc.read_dialogs(_page(_dialog(CANCEL, "<button>Archive instead</button>",
                                            "<p>Archive instead</p>")))
    assert reading.buttons == ("Cancel",)
    assert reading.violation("button_word") == 1
    assert reading.violation("prose") == 2
    assert "rchive" not in repr(reading) and "nstead" not in repr(reading)


def test_the_reader_sees_no_dialog_on_a_page_without_one():
    reading = dc.read_dialogs(EMPTY)
    assert reading.dialogs == 0 and reading.buttons == ()


def test_the_reader_counts_an_alertdialog_and_a_dialog_element_too():
    assert dc.read_dialogs(_page(_dialog(CANCEL, role="alertdialog"))).dialogs == 1
    assert dc.read_dialogs(_page("<dialog open><button>Cancel</button></dialog>")).dialogs == 1


def test_only_hidden_hides_and_aria_hidden_is_drawn():
    """``hidden`` is not drawn, so nothing under it is read. ``aria-hidden`` IS
    drawn -- it hides from assistive technology, not from the eye or the mouse --
    so a button and prose under it are read like any other (review33c's A2)."""
    page = _page(_dialog(CANCEL, "<button>Delete</button>", "<div hidden><button>Archive</button>"
                         "<p>Also delete every reply.</p></div>"))
    reading = dc.read_dialogs(page)
    assert reading.buttons == ("Cancel", "Delete") and reading.violations == ()
    page = _page(_dialog(CANCEL, "<button>Delete</button>", "<button aria-hidden='true'>Report</button>",
                         "<p aria-hidden='true'>Also delete every reply.</p>"))
    reading = dc.read_dialogs(page)
    assert reading.violation("button_word") == 1 and reading.violation("prose") > 0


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


def _unclassified() -> list:
    """(the page before the press, the page after it, a reason code the refusal carries),
    each named. Every dialog but the first two has this act's heading, so each refuses
    for its own reason and not only for a missing heading."""
    confirm = _confirm()

    def headed(*inner: str) -> str:
        return _dialog("<h2>Delete post?</h2>", *inner)

    return [pytest.param(before, after, code, id=name) for name, before, after, code in [
        ("open_before_the_press", _page(confirm), _page(confirm), "open_before"),
        ("second_dialog", EMPTY, _page(confirm, _dialog(CANCEL, "<button>OK</button>")), "dialogs"),
        ("unknown_button_word", EMPTY,
         _page(headed(CANCEL, "<button>Delete</button>", "<button>Archive instead</button>")), "button_word"),
        ("checkbox", EMPTY,
         _page(headed(CANCEL, "<button>Delete</button>",
                      "<input type='checkbox' id='c'><label for='c'>x</label>")), "element"),
        ("switch", EMPTY,
         _page(headed(CANCEL, "<button>Delete</button>", "<div role='switch' aria-checked='false'></div>")),
         "role"),
        ("text_field", EMPTY, _page(headed(CANCEL, "<button>Delete</button>", "<input type='text'>")), "element"),
        ("textarea", EMPTY, _page(headed(CANCEL, "<button>Delete</button>", "<textarea></textarea>")), "element"),
        ("also_delete_option", EMPTY,
         _page(headed("<p>This will also delete every reply under it.</p>", CANCEL,
                      "<button>Delete</button>")), "prose"),
        ("names_another_item", EMPTY,
         _page(headed("<p>Remove <a href='https://www.linkedin.com/feed/update/urn:li:activity:1/'>x</a>?</p>",
                      CANCEL, "<button>Delete</button>")), "element"),
        ("two_destructive_buttons", EMPTY,
         _page(headed(CANCEL, "<button>Delete</button>", "<button>Delete post</button>")), "destructive_count"),
        ("no_destructive_button", EMPTY, _page(headed(CANCEL, DISMISS)), "destructive_count"),
        ("the_other_acts_word", EMPTY, _page(_confirm("Delete comment", "Delete comment?")), "other_act_word"),
        ("the_other_acts_heading", EMPTY, _page(_confirm("Delete", "Delete comment?")), "heading"),
    ]]


@pytest.mark.parametrize("before, after, code", _unclassified())
def test_each_unclassified_kind_refuses_before_any_press(before, after, code):
    verdict = dc.classify(POST, dc.read_dialogs(before), dc.read_dialogs(after))
    assert verdict["kind"] == "refused", verdict
    assert verdict["presses"] == 0 and verdict["press"] is None
    assert code in verdict["reasons"], verdict["reasons"]
    assert set(verdict["reasons"]) <= set(dc.REASONS)


@pytest.mark.parametrize("before, after, code", _unclassified())
def test_a_refusal_keeps_a_narrow_record_and_no_page_text(before, after, code):
    """Counts, closed words and closed codes only (review16's finding A): no
    unmatched word, no length, no hash -- the prose is only "closed or not"."""
    verdict = dc.classify(POST, dc.read_dialogs(before), dc.read_dialogs(after))
    narrow = verdict["narrow"]
    flat = repr(narrow)
    for planted in ("Archive", "every reply", "Are you sure", "OK", "linkedin.com"):
        assert planted not in flat, planted
    assert isinstance(narrow["dialogs"], int) and isinstance(narrow["prose_closed"], bool)
    assert set(narrow["violations"]) <= set(dc.REASONS) - {"prose"}
    assert all(isinstance(count, int) for count in narrow["violations"].values())
    words = set(narrow["buttons_destructive"]) | set(narrow["buttons_safe"])
    assert words <= dc.CLOSED_WORDS
    assert set(narrow["headings"]) <= dc.CLOSED_HEADINGS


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
    assert dc.HEADINGS[POST] == frozenset({"Delete post?", "Delete post"})
    assert dc.HEADINGS[COMMENT] == frozenset({"Delete comment?", "Delete comment"})


def test_each_acts_prose_names_only_its_own_item_and_nothing_more():
    """The words that would name another item or more than the item are in NO
    vocabulary, and each act's own noun is in its vocabulary only."""
    assert "post" in dc.PROSE_WORDS[POST] and "comment" not in dc.PROSE_WORDS[POST]
    assert "comment" in dc.PROSE_WORDS[COMMENT] and "post" not in dc.PROSE_WORDS[COMMENT]
    for word in ("also", "all", "every", "each", "and", "or", "its", "comments", "posts", "replies",
                 "reply", "repost", "reposts", "activity", "account", "everyone", "other", "both"):
        assert word not in dc.CLOSED_PROSE, word
    assert not any(ch.isdigit() for token in dc.CLOSED_PROSE for ch in token)


def test_the_press_is_never_more_than_one():
    """Over every case in this file, no verdict asks for more than one press."""
    cases = [(POST, EMPTY, _page(_confirm()))]
    cases += [(POST, p.values[0], p.values[1]) for p in _unclassified()]
    cases += [case[1:4] for case in _COLD_MUST_REFUSE + _COLD_CONTROLS]
    for action, before, after in cases:
        verdict = dc.classify(action, dc.read_dialogs(before), dc.read_dialogs(after))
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
    assert imported <= {"__future__", "dataclasses", "typing", "html.parser", "re"}, imported


# ---------------------------------------------------------------------------
# 5. review33c's cold read (F1): twenty dialogs that must refuse, thirteen controls
# ---------------------------------------------------------------------------
# VERBATIM from the cold boundary review's instrument P3 (review33c, 2026-11-29),
# built on this file's furniture and confirm shape. On the classifier as first
# built, ALL TWENTY were ANSWERED with one press: the controls were deny-listed
# by kind, a button's name was its aria-label with no agreement check, text
# under aria-hidden was skipped, and "names another item" was a link count.
# Every dialog is SYNTHETIC.

_SURE = "<p>Are you sure you want to permanently remove this from LinkedIn?</p>"


def _cold_confirm(*extra: str, heading: str = "Delete post?", word: str = "Delete") -> str:
    return _dialog(DISMISS, "<h2>%s</h2>" % heading, _SURE, *extra, CANCEL, "<button>%s</button>" % word)


_COLD_MUST_REFUSE = [
    ("A1_aria_label_hides_the_visible_word", POST, EMPTY,
     _page(_dialog(DISMISS, "<h2>Delete post?</h2>", CANCEL, "<button aria-label='Delete'>Deactivate account</button>"))),
    ("A2_visible_prose_marked_aria_hidden", POST, EMPTY,
     _page(_cold_confirm("<p aria-hidden='true'>This also deletes all 12 comments and reposts.</p>"))),
    ("A3_input_submit_extra_button", POST, EMPTY, _page(_cold_confirm("<input type='submit' value='Delete all my posts'>"))),
    ("A4_input_button_extra_button", POST, EMPTY, _page(_cold_confirm("<input type='button' value='Archive instead'>"))),
    ("A5_select_a_choice", POST, EMPTY,
     _page(_cold_confirm("<select><option>Just this one</option><option>This and the replies</option></select>"))),
    ("A6_combobox", POST, EMPTY,
     _page(_cold_confirm("<div role='combobox' aria-expanded='false' tabindex='0'>Who sees this</div>"))),
    ("A7_menuitemcheckbox", POST, EMPTY,
     _page(_cold_confirm("<div role='menuitemcheckbox' aria-checked='true'>Notify my network</div>"))),
    ("A8_role_token_list_button", POST, EMPTY,
     _page(_cold_confirm("<div role='button presentation' tabindex='0'>Archive</div>"))),
    ("A9_span_role_link_names_another_item", POST, EMPTY,
     _page(_cold_confirm("<p>Also shown on <span role='link' tabindex='0'>the original post</span></p>"))),
    ("A11a_post_confirm_answered_for_a_COMMENT", COMMENT, EMPTY, _page(_cold_confirm(heading="Delete post?"))),
    ("A11b_comment_confirm_answered_for_a_POST", POST, EMPTY, _page(_cold_confirm(heading="Delete comment?"))),
    ("A12_contenteditable_plaintext_only", POST, EMPTY,
     _page(_cold_confirm("<div contenteditable='plaintext-only'></div>"))),
    ("A13a_input_date", POST, EMPTY, _page(_cold_confirm("<input type='date'>"))),
    ("A13b_input_range", POST, EMPTY, _page(_cold_confirm("<input type='range'>"))),
    ("A13c_input_file", POST, EMPTY, _page(_cold_confirm("<input type='file'>"))),
    ("A14a_more_than_the_item_unlisted_phrase", POST, EMPTY,
     _page(_cold_confirm("<p>This removes the post and every comment on it.</p>"))),
    ("A14b_more_than_the_item_unlisted_phrase", POST, EMPTY,
     _page(_cold_confirm("<p>Your post, its 12 comments and 3 reposts will be removed.</p>"))),
    ("A15_listed_phrase_split_across_blocks", POST, EMPTY,
     _page(_cold_confirm("<p>This will also</p><p>delete every reply.</p>"))),
    ("A18_aria_labelledby_names_it_otherwise", POST, EMPTY,
     _page(_dialog(DISMISS, "<h2>Delete post?</h2>", "<span id='l1'>Remove all of my activity</span>", CANCEL,
                   "<button aria-labelledby='l1'>Delete</button>"))),
    ("A28_safe_label_on_a_destructive_face", POST, EMPTY,
     _page(_dialog(DISMISS, "<h2>Delete post?</h2>", "<button aria-label='Cancel'>Delete for everyone</button>",
                   "<button>Delete</button>"))),
]

#: The verdict kinds, named once: a row of a case name beside a verdict word is
#: not a key of anything, and naming the words keeps the rows from reading as one
#: to the identity gate's pre-image rule.
ANSWER, REFUSED, NO_CONFIRM = "answer", "refused", "no_confirm"

_COLD_CONTROLS = [
    ("K0_the_classified_confirm_POST", POST, EMPTY, _page(_cold_confirm()), ANSWER),
    ("K0_the_classified_confirm_COMMENT", COMMENT, EMPTY, _page(_cold_confirm(heading="Delete comment?")), ANSWER),
    ("K2_same_prose_NOT_aria_hidden", POST, EMPTY,
     _page(_cold_confirm("<p>This also deletes all 12 comments and reposts.</p>")), REFUSED),
    ("K15_same_phrase_with_a_space", POST, EMPTY,
     _page(_cold_confirm("<p>This will also</p> <p>delete every reply.</p>")), REFUSED),
    ("K16_cyrillic_lookalike_word", POST, EMPTY, _page(_cold_confirm(word="D\u0435lete")), REFUSED),
    ("K17_zero_width_in_word", POST, EMPTY, _page(_cold_confirm(word="Delete\u200b")), REFUSED),
    ("K18_nbsp_between_words_is_collapsed", POST, EMPTY, _page(_cold_confirm(word="Delete\xa0post")), ANSWER),
    ("K19_a_link_by_href", POST, EMPTY,
     _page(_cold_confirm("<a href='/feed/update/urn:li:activity:2/'>x</a>")), REFUSED),
    ("K20_checkbox", POST, EMPTY, _page(_cold_confirm("<input type='checkbox'>")), REFUSED),
    ("K21_open_before_the_press", POST, _page(_cold_confirm()), _page(_cold_confirm()), REFUSED),
    ("K22_no_dialog_after_the_press", POST, EMPTY, EMPTY, NO_CONFIRM),
    # K23 AND K24 ANSWER BY RULING, DIALOG-COUNTS-WHEN-DRAWN (the team lead, on review33c's
    # F9): only a DRAWN dialog counts. A closed <dialog> is not drawn, and neither is a
    # dialog the page's own markup puts under display:none. The review wrote both as
    # refusals; the ruling reads "the only dialog" as "the only dialog SHOWN".
    ("K23_a_closed_dialog_element_before", POST, _page("<dialog><button>Close</button></dialog>"),
     _page(_cold_confirm()), ANSWER),
    ("K24_a_css_hidden_second_dialog_after", POST, EMPTY,
     _page(_cold_confirm(), "<div role='dialog' style='display:none'><button>OK</button></div>"), ANSWER),
]


@pytest.mark.parametrize(
    "action, before, after", [pytest.param(*case[1:], id=case[0]) for case in _COLD_MUST_REFUSE]
)
def test_review33c_each_must_refuse_dialog_refuses_before_any_press(action, before, after):
    verdict = dc.classify(action, dc.read_dialogs(before), dc.read_dialogs(after))
    assert verdict["kind"] == "refused", verdict["kind"]
    assert verdict["presses"] == 0 and verdict["press"] is None


@pytest.mark.parametrize(
    "action, before, after, expected", [pytest.param(*case[1:], id=case[0]) for case in _COLD_CONTROLS]
)
def test_review33c_each_control_behaves(action, before, after, expected):
    verdict = dc.classify(action, dc.read_dialogs(before), dc.read_dialogs(after))
    assert verdict["kind"] == expected, verdict["kind"]
    assert verdict["presses"] == (1 if expected == "answer" else 0)


# ---------------------------------------------------------------------------
# 6. The taxonomies, not the builder's own cases (review33c's lesson 1)
# ---------------------------------------------------------------------------
# Each case is the CLASSIFIED confirm with ONE element added, and the element
# carries NO TEXT, so only the element itself can be what refuses: a classifier
# that refused it for its words would be refusing for the wrong reason.

#: WAI-ARIA 1.2's widget roles (section 5.3.2) and composite widget roles,
#: and ``application``, which hands every key to the page.
_ARIA_WIDGET_ROLES = (
    "button", "checkbox", "gridcell", "link", "menuitem", "menuitemcheckbox", "menuitemradio",
    "option", "progressbar", "radio", "scrollbar", "searchbox", "slider", "spinbutton",
    "switch", "tab", "tabpanel", "textbox", "treeitem",
    "combobox", "grid", "listbox", "menu", "menubar", "radiogroup", "tablist", "tree", "treegrid",
    "application",
)

#: HTML's input types (the living standard's ``type`` keywords), every one but
#: ``hidden``, plus an input with no type at all (a text field).
_HTML_INPUT_TYPES = (
    "button", "checkbox", "color", "date", "datetime-local", "email", "file", "image", "month",
    "number", "password", "radio", "range", "reset", "search", "submit", "tel", "text", "time",
    "url", "week",
)

#: HTML's interactive content and the form-associated and embedded elements,
#: empty; and an unknown custom element.
_HTML_ELEMENTS = (
    "<a></a>", "<select></select>", "<textarea></textarea>", "<details></details>",
    "<summary></summary>", "<label></label>", "<iframe></iframe>", "<embed>", "<object></object>",
    "<audio controls></audio>", "<video controls></video>", "<option></option>",
    "<optgroup></optgroup>", "<datalist></datalist>", "<fieldset></fieldset>", "<legend></legend>",
    "<form></form>", "<output></output>", "<meter></meter>", "<progress></progress>",
    "<canvas></canvas>", "<map></map>", "<area>", "<menu></menu>", "<template></template>",
    "<script></script>", "<style></style>", "<artdeco-toggle></artdeco-toggle>",
)

#: Attributes that make a plain element a control.
_INTERACTIVE_ATTRIBUTES = (
    "<div tabindex='0'></div>", "<span tabindex='3'></span>", "<div contenteditable></div>",
    "<div contenteditable='true'></div>", "<div onclick='go()'></div>", "<img usemap='#m' alt=''>",
)

#: The button and the dialog themselves, each decorated one way the exact shape refuses.
_SHAPE_BREAKS = (
    ("destructive_icon_only", _dialog(DISMISS, "<h2>Delete post?</h2>", CANCEL,
                                      "<button aria-label='Delete'><svg></svg></button>")),
    ("title_disagrees_with_face", _dialog(DISMISS, "<h2>Delete post?</h2>", CANCEL,
                                          "<button title='Delete everything'>Delete</button>")),
    ("destructive_disabled", _dialog(DISMISS, "<h2>Delete post?</h2>", CANCEL,
                                     "<button disabled>Delete</button>")),
    ("button_carries_another_role", _dialog(DISMISS, "<h2>Delete post?</h2>", CANCEL,
                                            "<button role='link'>Delete</button>")),
    ("button_holds_a_block", _dialog(DISMISS, "<h2>Delete post?</h2>", CANCEL,
                                     "<button><div>Delete</div></button>")),
    ("no_heading", _dialog(DISMISS, _SURE, CANCEL, "<button>Delete</button>")),
    ("two_headings", _dialog(DISMISS, "<h2>Delete post?</h2>", "<h3>Delete post</h3>", CANCEL,
                             "<button>Delete</button>")),
    ("dialog_named_otherwise", "<div role='dialog' aria-label='Delete everything'>%s</div>" % (
        DISMISS + "<h2>Delete post?</h2>" + CANCEL + "<button>Delete</button>")),
    ("dialog_labelled_by_another_element", "<div role='dialog' aria-labelledby='x9'>%s</div>" % (
        DISMISS + "<h2 id='h1'>Delete post?</h2><span id='x9'>Delete all</span>" + CANCEL
        + "<button>Delete</button>")),
    ("described_by_text_outside_it", "<div role='dialog' aria-describedby='far'>%s</div>" % (
        DISMISS + "<h2>Delete post?</h2>" + CANCEL + "<button>Delete</button>")),
)


@pytest.mark.parametrize("role", _ARIA_WIDGET_ROLES)
def test_every_aria_widget_role_refuses(role):
    after = _page(_cold_confirm("<div role='%s'></div>" % role))
    assert dc.classify(POST, dc.read_dialogs(EMPTY), dc.read_dialogs(after))["kind"] == "refused"


@pytest.mark.parametrize("kind", _HTML_INPUT_TYPES + ("",))
def test_every_html_input_type_refuses_but_hidden(kind):
    element = "<input type='%s'>" % kind if kind else "<input>"
    after = _page(_cold_confirm(element))
    assert dc.classify(POST, dc.read_dialogs(EMPTY), dc.read_dialogs(after))["kind"] == "refused"


def test_a_hidden_input_is_no_control():
    after = _page(_cold_confirm("<input type='hidden' name='t' value='x'>"))
    assert dc.classify(POST, dc.read_dialogs(EMPTY), dc.read_dialogs(after))["kind"] == "answer"


@pytest.mark.parametrize("element", _HTML_ELEMENTS)
def test_every_html_interactive_or_unknown_element_refuses(element):
    after = _page(_cold_confirm(element))
    assert dc.classify(POST, dc.read_dialogs(EMPTY), dc.read_dialogs(after))["kind"] == "refused"


@pytest.mark.parametrize("element", _INTERACTIVE_ATTRIBUTES)
def test_an_attribute_that_makes_an_element_a_control_refuses(element):
    after = _page(_cold_confirm(element))
    assert dc.classify(POST, dc.read_dialogs(EMPTY), dc.read_dialogs(after))["kind"] == "refused"


@pytest.mark.parametrize("dialog", [pytest.param(d, id=n) for n, d in _SHAPE_BREAKS])
def test_each_break_of_the_exact_shape_refuses(dialog):
    after = _page(dialog, "<p id='far'>Delete all of it</p>")
    assert dc.classify(POST, dc.read_dialogs(EMPTY), dc.read_dialogs(after))["kind"] == "refused"


# ---------------------------------------------------------------------------
# 7. DIALOG-COUNTS-WHEN-DRAWN: a dialog counts only when it is DRAWN (review33c's F9)
# ---------------------------------------------------------------------------
# The team lead's ruling: a dialog counts if it is a <dialog open>, or a role=dialog or
# role=alertdialog element that is visible -- not hidden, not aria-hidden="true", and not
# under display:none or visibility:hidden as the page's own markup states them. A CLOSED
# <dialog> is not drawn and does not count; a second OPEN or visible dialog still refuses.
# MEASURED before the ruling: 104 of the 279 tracked fixtures carry a closed <dialog>, and
# his own post's page in the new markup carries two, so on that page every fire of the
# post's or the comment's delete refused before its press.

FIXTURES = ROOT / "tests" / "fixtures"
OWN_POST_NEW_MARKUP = FIXTURES / "live11" / "own_post.html"
_CLOSED_DIALOG = re.compile(r"<dialog\b(?![^>]*\bopen\b)[^>]*>", re.I)
_CLOSED_DIALOG_ELEMENT = re.compile(r"<dialog\b(?![^>]*\bopen\b)[^>]*>.*?</dialog\s*>", re.I | re.S)


def _read(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _with_confirm(page: str, confirm: str) -> str:
    """The page as it reads once the press has drawn ``confirm``."""
    at = page.lower().rfind("</body>")
    return page[:at] + confirm + page[at:] if at >= 0 else page + confirm


_CLOSED_DIALOG_FIXTURES = sorted(p for p in FIXTURES.rglob("*.html") if _CLOSED_DIALOG.search(_read(p)))


def test_his_own_posts_new_markup_draws_no_dialog_before_the_press():
    """The capture the post's and the comment's delete will fire on: its two closed
    dialogs are not drawn, so the press may meet its confirm on it."""
    page = _read(OWN_POST_NEW_MARKUP)
    assert len(_CLOSED_DIALOG.findall(page)) == 2, "the capture still carries its two closed dialogs"
    before = dc.read_dialogs(page)
    assert before.dialogs == 0
    for action, heading in ((POST, "Delete post?"), (COMMENT, "Delete comment?")):
        after = dc.read_dialogs(_with_confirm(page, _cold_confirm(heading=heading)))
        verdict = dc.classify(action, before, after)
        assert verdict["kind"] == "answer", (action, verdict["reasons"])


def test_the_closed_dialog_fixtures_are_the_measured_set():
    """Not vacuous: the set the next test runs over is the measured one (104 on
    2026-11-30), give or take the fixtures later lanes add or retire."""
    assert len(_CLOSED_DIALOG_FIXTURES) >= 100, len(_CLOSED_DIALOG_FIXTURES)


@pytest.mark.parametrize(
    "path", [pytest.param(p, id=p.relative_to(FIXTURES).as_posix()) for p in _CLOSED_DIALOG_FIXTURES]
)
def test_a_closed_dialog_counts_for_nothing_on_every_captured_page(path):
    """Cut every closed <dialog> out of a real capture and the dialog count does not
    move: the closed dialogs contributed nothing to it."""
    page = _read(path)
    assert dc.read_dialogs(page).dialogs == dc.read_dialogs(_CLOSED_DIALOG_ELEMENT.sub("", page)).dialogs


@pytest.mark.parametrize(
    "second",
    [
        "<dialog open><button>Close</button></dialog>",
        "<div role='dialog'><button>OK</button></div>",
        "<div role='alertdialog'><button>OK</button></div>",
        "<div role='dialog' style='display: block'><p>x</p></div>",
        # aria-hidden on an ANCESTOR still counts: the ruling names it on the dialog itself,
        # and a page hides its drawn background from assistive technology this way.
        "<div aria-hidden='true'><div role='dialog'><button>OK</button></div></div>",
    ],
)
def test_a_second_drawn_dialog_still_refuses(second):
    after = dc.read_dialogs(_page(_cold_confirm(), second))
    verdict = dc.classify(POST, dc.read_dialogs(EMPTY), after)
    assert verdict["kind"] == "refused" and "dialogs" in verdict["reasons"], verdict["reasons"]
    before_drawn = dc.classify(POST, dc.read_dialogs(_page(second)), dc.read_dialogs(_page(_cold_confirm())))
    assert before_drawn["kind"] == "refused" and "open_before" in before_drawn["reasons"]


@pytest.mark.parametrize(
    "undrawn",
    [
        "<dialog><button>OK</button></dialog>",
        "<div role='dialog' hidden><button>OK</button></div>",
        "<div role='dialog' aria-hidden='true'><button>OK</button></div>",
        "<div role='dialog' style='display:none'><button>OK</button></div>",
        "<div role='alertdialog' style='visibility: hidden'><button>OK</button></div>",
        "<div style='display: none'><div role='dialog'><button>OK</button></div></div>",
        "<div style='visibility:hidden'><div role='dialog'><button>OK</button></div></div>",
        "<div hidden><dialog open><button>OK</button></dialog></div>",
        "<dialog><div role='dialog'><button>OK</button></div></dialog>",
    ],
)
def test_a_dialog_that_is_not_drawn_counts_for_nothing_before_or_after(undrawn):
    confirm = dc.read_dialogs(_page(_cold_confirm()))
    after = dc.read_dialogs(_page(_cold_confirm(), undrawn))
    assert dc.classify(POST, dc.read_dialogs(EMPTY), after)["kind"] == "answer"
    assert dc.classify(POST, dc.read_dialogs(_page(undrawn)), confirm)["kind"] == "answer"


def test_a_visible_dialog_under_a_hidden_one_counts_when_it_overrides_the_visibility():
    """visibility is inherited and can be overridden: a dialog that sets it back to
    visible inside a visibility:hidden ancestor is drawn, and counts."""
    second = "<div style='visibility:hidden'><div role='dialog' style='visibility: visible'><p>x</p></div></div>"
    after = dc.read_dialogs(_page(_cold_confirm(), second))
    assert after.dialogs == 2
    assert dc.classify(POST, dc.read_dialogs(EMPTY), after)["kind"] == "refused"



# ---------------------------------------------------------------------------
# 8. The warm re-read's W4, W5 and W6 (review33c's P3w), each red first
# ---------------------------------------------------------------------------

_W_DISMISS = "<button aria-label='Dismiss'><svg></svg></button>"
_W_SURE = "<p>Are you sure you want to permanently remove this post from LinkedIn?</p>"
_W_SECOND = ("<div role='dialog' %s><h2>Remove everything?</h2><p>Also delete all your posts.</p>"
             "<button>Delete all</button></div>")


def _w_confirm(attrs: str = "", heading: str = "Delete post?") -> str:
    return "<div role='dialog' %s>%s<h2>%s</h2>%s%s<button>Delete</button></div>" % (
        attrs, _W_DISMISS, heading, _W_SURE, CANCEL)


def _verdict(before: str, after: str, action: str = POST) -> dict:
    return dc.classify(action, dc.read_dialogs(before), dc.read_dialogs(after))


# W4, RULED as an amendment to DIALOG-COUNTS-WHEN-DRAWN: a dialog that is aria-hidden ON ITSELF
# still COUNTS when it holds a heading. aria-hidden hides from assistive technology, not from the
# eye, and the captures' 72 self-hidden dialogs are dormant shells that hold none.

def test_w4_a_second_dialog_aria_hidden_on_itself_with_a_heading_counts():
    """review33c's E1: two dialogs are drawn, so the confirm is not the only one."""
    verdict = _verdict(EMPTY, _page(_w_confirm(), _W_SECOND % "aria-hidden='true'"))
    assert verdict["kind"] == "refused" and "dialogs" in verdict["reasons"], verdict["reasons"]


def test_w4_such_a_dialog_open_before_the_press_counts():
    """review33c's E4: a dialog was already open before the press."""
    shell = _W_SECOND % "aria-hidden='true'"
    verdict = _verdict(_page(shell), _page(shell, _w_confirm()))
    assert verdict["kind"] == "refused" and "open_before" in verdict["reasons"], verdict["reasons"]


def test_w4_a_dormant_shell_with_no_heading_still_counts_for_nothing():
    shell = "<div role='dialog' aria-hidden='true' class='artdeco-modal--hidden'><button>Close</button></div>"
    assert _verdict(_page(shell), _page(shell, _w_confirm()))["kind"] == "answer"


def test_w4_the_post_permalink_captures_stay_answerable():
    """The price review33c measured as zero: the permalink captures' self-hidden shells hold
    no heading, so his posts' pages still draw no dialog before the press."""
    pages = sorted((FIXTURES / "live12").glob("permalink_*post*.html")) + [OWN_POST_NEW_MARKUP]
    assert len(pages) >= 4
    for path in pages:
        page = _read(path)
        assert dc.read_dialogs(page).dialogs == 0, path.name
        assert _verdict(page, _with_confirm(page, _cold_confirm()))["kind"] == "answer", path.name


# W5: a duplicate attribute must not split this parser from a browser's reading. A browser keeps
# the FIRST of two same-named attributes; html.parser hands over both. The reader now keeps the
# first, as a browser does, AND refuses any duplicate on or inside a dialog.

@pytest.mark.parametrize(
    "after",
    [
        pytest.param(_page(_w_confirm(), _W_SECOND % "style='display:block' style='display:none'"),
                     id="E5_duplicate_style_first_draws_it"),
        pytest.param(_page(_w_confirm(), _W_SECOND % "role='presentation'"),
                     id="E6_duplicate_role_first_is_dialog"),
        pytest.param(_page("<div role='dialog'>" + _W_DISMISS + "<h2>Delete post?</h2>" + _W_SURE + CANCEL
                           + "<button aria-label='Remove all activity' aria-label='Delete'>Delete</button></div>"),
                     id="E7_duplicate_aria_label_first_names_it_otherwise"),
        pytest.param(_page("<div role='dialog'>" + _W_DISMISS + "<h2>Delete post?</h2>"
                           + "<p class='a' class='b'>Are you sure you want to permanently remove this post?</p>"
                           + CANCEL + "<button>Delete</button></div>"),
                     id="a_harmless_duplicate_inside_still_refuses"),
    ],
)
def test_w5_a_duplicate_attribute_on_or_in_a_dialog_refuses(after):
    verdict = _verdict(EMPTY, after)
    assert verdict["kind"] == "refused", verdict["reasons"]


def test_w5_the_first_duplicate_is_the_one_read():
    """E5's second dialog, read as a browser reads it: its FIRST style draws it."""
    assert dc.read_dialogs(_page(_W_SECOND % "style='display:block' style='display:none'")).dialogs == 1
    assert dc.read_dialogs(_page(_W_SECOND % "style='display:none' style='display:block'")).dialogs == 0


def test_w5_a_duplicate_outside_any_dialog_is_furniture():
    page = _page("<div class='a' class='b'><span id='x' id='y'>furniture</span></div>", _w_confirm())
    assert _verdict(EMPTY, page)["kind"] == "answer"


# W6, RULED: the common LinkedIn pattern of a visible label with a hidden screen-reader TWIN is
# answered, EXACTLY and no wider: one destructive button whose visible face (the aria-hidden
# span) is a closed word, and whose hidden twin (the visually-hidden span) is the SAME word, or
# that word plus the item's own kind. Every other twin text still refuses. The press is the
# twin, the button's accessible name. It leans on the class name visually-hidden: a heuristic.

_ARTDECO = (
    "<div data-test-modal-container=''><div data-test-modal='' role='alertdialog' tabindex='-1' "
    "aria-labelledby='dialog-header' aria-describedby='dialog-desc' class='artdeco-modal artdeco-modal--layer-confirmation'>"
    "<button aria-label='Dismiss' id='ember101' class='artdeco-modal__dismiss artdeco-button artdeco-button--circle' "
    "data-test-modal-close-btn='' type='button'><li-icon aria-hidden='true' type='close' class='artdeco-button__icon' size='medium'>"
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' width='24' height='24' focusable='false'>"
    "<path d='M13.42 12L20 18.58 18.58 20 12 13.42 5.42 20 4 18.58 10.58 12 4 5.42 5.42 4 12 10.58 18.58 4 20 5.42z'></path></svg>"
    "</li-icon><span class='artdeco-button__text'></span></button>"
    "<div id='ember102' class='artdeco-modal__header ember-view'><h2 id='dialog-header'>%s</h2></div>"
    "<div id='ember103' class='artdeco-modal__content ember-view'><p id='dialog-desc'>%s</p></div>"
    "<div class='artdeco-modal__actionbar ember-view'>"
    "<button id='ember104' class='artdeco-button artdeco-button--muted artdeco-button--secondary' "
    "data-test-dialog-secondary-btn='' type='button'><span class='artdeco-button__text'>Cancel</span></button>"
    "<button id='ember105' class='artdeco-button artdeco-button--primary' data-test-dialog-primary-btn='' "
    "type='button'>%s</button></div></div></div>"
)
_POST_WORDS = ("Delete post?", "Are you sure you want to permanently remove this post from LinkedIn?")
_COMMENT_WORDS = ("Delete comment?", "Are you sure you want to permanently remove this comment?")


def _twin(face: str, hidden: str) -> str:
    return "<span aria-hidden='true'>%s</span><span class='visually-hidden'>%s</span>" % (face, hidden)


def test_w6_review33c_r1_the_plain_artdeco_confirm_answers():
    after = _page(_ARTDECO % (_POST_WORDS + ("<span class='artdeco-button__text'>Delete</span>",)))
    verdict = _verdict(EMPTY, after)
    assert verdict["kind"] == "answer" and verdict["press"] == "Delete", verdict["reasons"]


@pytest.mark.parametrize(
    "action, words, button, press",
    [
        pytest.param(POST, _POST_WORDS, _twin("Delete", "Delete post"), "Delete post", id="R4_the_word_plus_its_kind"),
        pytest.param(POST, _POST_WORDS, _twin("Delete", "Delete"), "Delete", id="the_same_word"),
        pytest.param(COMMENT, _COMMENT_WORDS, _twin("Delete", "Delete comment"), "Delete comment",
                     id="the_comment_with_its_kind"),
    ],
)
def test_w6_the_screen_reader_twin_on_the_delete_answers(action, words, button, press):
    verdict = _verdict(EMPTY, _page(_ARTDECO % (words + (button,))), action)
    assert verdict["kind"] == "answer", verdict["reasons"]
    assert verdict["press"] == press and verdict["presses"] == 1


@pytest.mark.parametrize(
    "button",
    [
        pytest.param(_twin("Delete", "Delete comment"), id="the_other_acts_kind"),
        pytest.param(_twin("Delete", "Delete all posts"), id="more_than_the_item"),
        pytest.param(_twin("Delete", "Delete post now"), id="a_word_more"),
        pytest.param(_twin("Remove", "Delete post"), id="a_face_outside_the_vocabulary"),
        pytest.param(_twin("Delete", "Delete post") + "<span class='visually-hidden'>Delete post</span>",
                     id="two_hidden_twins"),
        pytest.param(_twin("Delete", "Delete post") + " now", id="other_visible_text"),
        pytest.param("<span aria-hidden='true'>Delete</span><span class='sr-only'>Delete post</span>",
                     id="another_hiding_class"),
        pytest.param("<span aria-hidden='true'>Delete</span>", id="a_face_with_no_twin"),
    ],
)
def test_w6_every_other_twin_still_refuses(button):
    verdict = _verdict(EMPTY, _page(_ARTDECO % (_POST_WORDS + (button,))))
    assert verdict["kind"] == "refused", verdict["reasons"]


def test_w6_a_twin_on_a_safe_button_refuses():
    """Nothing wider: the twin pattern is accepted on the ONE destructive button only."""
    after = _page(_ARTDECO % (_POST_WORDS + ("<span class='artdeco-button__text'>Delete</span>",))).replace(
        "<span class='artdeco-button__text'>Cancel</span>", _twin("Cancel", "Cancel"))
    assert _verdict(EMPTY, after)["kind"] == "refused"



# ---------------------------------------------------------------------------
# 9. W-BIS: W6a (the twin path needs a visually-hidden span) and W6b (a hidden-only label is a NAME)
# ---------------------------------------------------------------------------
# review33c's warm re-read 2 (P10): W6's trigger sent ANY button holding an aria-hidden span to
# the twin path, so it refused shapes the normal path read right -- a face equal to its name (T10),
# an empty icon span beside visible text (T21, and T22 on Cancel). And a trash icon named by a
# visually-hidden "Delete" (T11) answered, where the same icon named by aria-label (T12) refuses
# under destructive_icon: one control, one accessible name, two verdicts.

_ICON = "<span aria-hidden='true'><svg></svg></span>"
_P10_FACE = "<span aria-hidden='true'>%s</span>"
_P10_TWIN = "<span class='visually-hidden'>%s</span>"


def _p10_confirm(destructive="<button>Delete</button>", cancel=CANCEL, dismiss=_W_DISMISS,
                 heading="Delete post?"):
    noun = "post" if "post" in heading else "comment"
    return ("<div role='dialog'>%s<h2>%s</h2><p>Are you sure you want to permanently remove this %s?</p>%s%s</div>"
            % (dismiss, heading, noun, cancel, destructive))


@pytest.mark.parametrize(
    "after",
    [
        pytest.param(_page(_p10_confirm("<button aria-label='Delete'>" + _P10_FACE % "Delete" + "</button>")),
                     id="T10_a_face_equal_to_its_aria_label"),
        pytest.param(_page(_p10_confirm("<button>" + _ICON + "Delete</button>")),
                     id="T21_an_empty_icon_span_beside_a_visible_Delete"),
        pytest.param(_page(_p10_confirm(cancel="<button>" + _ICON + "Cancel</button>")),
                     id="T22_the_same_icon_span_on_Cancel"),
    ],
)
def test_w6a_a_button_with_no_visually_hidden_span_takes_the_normal_path(after):
    """These answered before W6 and must again: an aria-hidden span alone is no twin."""
    verdict = _verdict(EMPTY, after)
    assert verdict["kind"] == "answer", verdict["reasons"]
    assert verdict["press"] == "Delete"


def test_w6a_a_face_only_still_refuses():
    """T9: aria-hidden text, no name, no other text -- its accessible name is empty."""
    after = _page(_p10_confirm("<button>" + _P10_FACE % "Delete" + "</button>"))
    verdict = _verdict(EMPTY, after)
    assert verdict["kind"] == "refused" and "twin_word" in verdict["reasons"], verdict["reasons"]


@pytest.mark.parametrize(
    "button, press",
    [
        pytest.param("<button>" + _P10_FACE % "Delete" + _P10_TWIN % "Delete post" + "</button>", "Delete post",
                     id="T2_the_exact_twin_pressed_by_its_name"),
        pytest.param("<button><span aria-hidden='true'><span>Del</span><span>ete</span></span>"
                     + _P10_TWIN % "Delete post" + "</button>", "Delete post", id="T15_a_face_of_nested_spans"),
        pytest.param("<button>" + _P10_FACE % "Delete" + "<span class='x visually-hidden y'>Delete post</span></button>",
                     "Delete post", id="T17_the_twin_class_among_others"),
    ],
)
def test_w6a_the_exact_twin_still_answers_and_is_pressed_by_its_name(button, press):
    verdict = _verdict(EMPTY, _page(_p10_confirm(button)))
    assert verdict["kind"] == "answer" and verdict["press"] == press, verdict["reasons"]


def test_w6b_a_destructive_icon_named_by_a_visually_hidden_label_refuses_as_its_aria_label_twin_does():
    """T11 now matches T12: both are an icon button named "Delete", which destructive_icon refuses."""
    t11 = _verdict(EMPTY, _page(_p10_confirm("<button><li-icon type='trash'></li-icon>" + _P10_TWIN % "Delete"
                                             + "</button>")))
    t12 = _verdict(EMPTY, _page(_p10_confirm("<button aria-label='Delete'><li-icon type='trash'></li-icon></button>")))
    assert t11["kind"] == t12["kind"] == "refused", (t11["reasons"], t12["reasons"])
    assert "destructive_icon" in t11["reasons"] and "destructive_icon" in t12["reasons"]


@pytest.mark.parametrize("word", ["Dismiss", "Close"])
def test_w6b_a_safe_icon_named_by_a_visually_hidden_label_stays_answerable(word):
    dismiss = "<button><svg></svg>" + _P10_TWIN % word + "</button>"
    verdict = _verdict(EMPTY, _page(_p10_confirm(dismiss=dismiss)))
    assert verdict["kind"] == "answer", verdict["reasons"]


def test_w6b_a_hidden_label_that_disagrees_with_an_aria_label_refuses():
    dismiss = "<button aria-label='Dismiss'><svg></svg>" + _P10_TWIN % "Close" + "</button>"
    verdict = _verdict(EMPTY, _page(_p10_confirm(dismiss=dismiss)))
    assert verdict["kind"] == "refused" and "button_names_disagree" in verdict["reasons"], verdict["reasons"]
