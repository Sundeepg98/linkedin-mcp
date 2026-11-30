"""One field, read at both ends of a write -- pinned, because nobody ruled it.

``WriteSpec.from_state`` is compared against a live reading TWICE, at opposite
ends of a write, and the two readings are not taken off the same thing:

  PREVIEW TIME   ``writes._direction`` compares ``observation.state`` -- what
                 the preview's live read returned, off whichever surface the
                 spec's ``state_from`` names -- against ``spec.from_state``,
                 and raises a wrong-state refusal when they differ.

  CLICK TIME     ``writes.valid_from``, called from ``writes.perform``'s gate
                 5, compares what ``writes._live_control`` returned -- read off
                 THE VERY CONTROL the click will land on, after the write url
                 has been loaded -- against the SAME ``spec.from_state``.

Those are potentially two different surfaces, read minutes apart, compared
against ONE string. For every action shipped today they agree. NOTHING
ANYWHERE REQUIRES THAT. No test asserted it before this file, no comment ruled
it, and the specs carry one field where the design has two questions.

WHY THAT IS WORTH A FILE. This repo has already paid for exactly this shape.
Nine sites assumed that url-presence and performability coincide; nothing had
ruled it; addressing ONE action for a read broke all nine at once. The rule
that came out of it lives in ``tests/test_addressing_is_not_permission.py``,
and it is the reason this file exists: WHEN AN INVARIANT HOLDS, ASK WHETHER
ANYONE RULED IT. IF NOT, IT IS A COINCIDENCE, AND SOMETHING ALREADY DEPENDS ON
IT.

WHAT WAS MEASURED WHILE BUILDING THIS, 2026-09-02, and every number below is a
count off the live objects rather than an estimate:

  11    actions in ``writes.PERFORMABLE``
  10    of them reached, ON THE DAY THIS FILE WAS WRITTEN, through
        ``_live_control``'s SUCCESS path -- the path that also hands back a
        non-empty selector -- over fixtures that already existed in this suite
   1    that could not be reached, ``update_profile_field``, and NOT for want
        of a fixture: its success path was unreachable IN THE SHIPPED CODE,
        because ``dom.read_self_owned_editor_fields`` dropped the ``dom_id``
        its own script produced and the arm aimed from exactly that key
  11    sites in ``linkedin_server/writes.py`` that READ ``.from_state``,
        counted off the AST
   5    functions those sites sit in -- not two. See part 3.

**THE ELEVENTH WAS REPAIRED THE SAME DAY AND THIS FILE NOW REACHES 11 OF 11.**
``CANNOT_REACH`` is empty and kept, because an empty table asserts that nothing
is currently unreachable where a deleted one asserts nothing at all. The
measurement above is left standing rather than rewritten: it is what the
instrument found, and finding it is why the defect was fixed.

THE THREE PARTS.

  PART 1  For every action in ``PERFORMABLE``, drive ``_live_control`` to its
          success path and assert the state it returns is the state the spec
          says the action is valid FROM. For the one multi-state action the
          invariant has a DIFFERENT SHAPE and is asserted differently rather
          than collapsed -- see
          ``test_update_setting_is_checked_against_its_enumeration_instead``.

  PART 2  The check, SHOWN FAILING. A spec's ``from_state`` is mutated so it
          no longer matches what ``_live_control`` reads, on three arms of
          ``_live_control`` that work differently from one another, and the
          part 1 check -- the same function, not a copy of it -- is asserted
          to fire.

  PART 3  Every reader of ``.from_state``, found by AST, pinned by count and
          by enclosing function name. The point is that a future edit adding
          a consumer of this one field fails HERE and has to say what it
          means, rather than inheriting a meaning nobody ever wrote down.

NOTHING HERE REACHES LINKEDIN OR AN ACCOUNT. Every page is frozen markup that
already exists in this suite, served into a local headless Chromium by
``tests/test_apply_modal_fixture.py``'s ``over`` fixture -- one browser, a
FRESH ISOLATED CONTEXT per reading, and ``window.innerWidth`` asserted on every
measurement so no answer is taken at an unrecorded width.

NO FIXTURE MARKUP IS INVENTED IN THIS FILE, deliberately. Inventing a page for
an action that has none would manufacture the coverage this file exists to
count. Every document below is imported from the module that already committed
it, and the source is named in ``REACHED`` so a reader can see at a glance how
wide the instrument really reaches.
"""

from __future__ import annotations

import ast
import dataclasses
from pathlib import Path

import pytest

from linkedin_server import config, dom, writes
from linkedin_server.writes import (
    PERFORMABLE,
    SANCTIONED_WRITES,
    TARGET_JOIN,
    spec_for_action,
)

# THE HARNESS, from the file that already owns it. ``over`` gives one browser
# per test and a fresh isolated context per READING, with innerWidth asserted
# on each -- which is the standard this package holds every measurement to.
from tests.test_a_reaction_can_be_withdrawn import WITHDRAW_MARKUP
from tests.test_apply_modal_fixture import VIEWPORT, over  # noqa: F401
from tests.test_editor_fields import TWO_DIALOG_HTML
from tests.test_similar_jobs_alert import ON_WORLD as ALERT_ON_WORLD  # noqa: E402
from tests.test_search_job_alert import ON_WORLD as SEARCH_ALERT_ON_WORLD  # noqa: E402
from tests.test_search_job_alert import QUERY as SEARCH_ALERT_QUERY  # noqa: E402
from tests.test_follow_company_page import (
    COMPANY_PAGE_FOLLOW_ID,
    COMPANY_PAGE_FOLLOW_MARKUP,
)
from tests.test_messaging_threads import THREAD as MESSAGING_THREAD
from tests.test_messaging_threads import THREAD_ID as MESSAGING_THREAD_ID
from tests.test_send_attachment import CAPTURED as ATTACHMENT_THREAD
from tests.test_leave_group import GROUPS_LEAVE_ID, GROUPS_LEAVE_MARKUP
from tests.test_invitation_acts import MEMBER as INVITATION_MEMBER  # noqa: E402
from tests.test_invitation_acts import WORLD as INVITATION_WORLD  # noqa: E402
from tests.test_mark_not_interested import CLOSED as NOT_INTERESTED_CLOSED  # noqa: E402
from tests.test_mark_not_interested import URN as NOT_INTERESTED_URN  # noqa: E402
from tests.test_save_post import CLOSED as SAVE_POST_CLOSED  # noqa: E402
from tests.test_save_post import URN as SAVE_POST_URN  # noqa: E402
from tests.test_named_profile_route import LINK as NAMED_PROFILE_LINK
from tests.test_named_profile_route import PROFILE as NAMED_PROFILE
from tests.test_result_verification_block import SHAREBOX_MARKUP
from tests.test_selectors_resolve import PAGE as SELECTOR_RESOLUTION_PAGE
from tests.test_set_admitted_setting import SETTINGS_PAGE_MARKUP, SETTINGS_RAW_TARGET
from tests.test_writes import (  # noqa: F401 -- two of these are fixtures
    FOLLOWED_COMPANY,
    JOB,
    REACTED_ITEM,
    SAVED_JOB,
    SAVED_POSTING,
    _bare_grant,
    markup,
    writes_on,
)
from tests.test_writes_nine import (
    DARK_MODE_MARKUP,
    FEED_MARKUP,
    PROFILE_MARKUP,
    TARGETS,
)

WRITES_PY = Path(writes.__file__)

#: The two frozen captures this file serves, read once at import rather than
#: per case. Both are real LinkedIn renders committed in ``tests/fixtures/``.
POSTING = markup("job_detail")
FOLLOWED_PAGES = markup("manage_pages_following_hydrated")

#: THE FIELD DRIVEN INTO THE PROFILE EDITOR, and it is ``City`` rather than
#: ``headline`` on purpose. ``headline`` is refused one branch earlier -- it is
#: named by its own content, so the reader will not aim at it at all -- and a
#: refusal from THAT branch would leave the branch this file is about untouched
#: while looking like it had been reached. ``City`` is a control the live
#: editor draws (``linkedin_server/dom.py`` records it among the names two
#: agreeing 256-control readings found) and it is one of the controls
#: ``TWO_DIALOG_HTML`` draws with an id on it, so it walks the arm all the way
#: to its last check.
EDITOR_FIELD_TARGET = "City" + TARGET_JOIN + "Springfield"


def _canonical(action: str):
    """The target spelling a real grant for ``action`` would carry.

    Taken through ``writes._target_for`` rather than typed, because three arms
    of ``_live_control`` -- unfollow, invitation, setting -- READ
    ``grant.target``, and a loosely typed one would be handing those readers a
    shape no grant can hold.
    """
    return str(writes._target_for(spec_for_action(action), TARGETS[action]))


# ---------------------------------------------------------------------------
# What this instrument reaches, and what it does not
# ---------------------------------------------------------------------------


#: action -> (where the markup comes from, the markup, the grant target).
#:
#: EVERY DOCUMENT IS IMPORTED, NEVER WRITTEN HERE. The source string is not
#: decoration: it is what makes the reach of this instrument readable without
#: tracing imports, and ``test_the_reachable_table_names_a_real_source`` checks
#: each one really is a file that exists.
REACHED: dict[str, tuple[str, str, str]] = {
    "save_job": ("tests/fixtures/job_detail.html", POSTING, JOB),
    # DERIVED in tests/test_writes.py, and labelled as such there: no capture
    # in this repo shows a SAVED posting, because every one predates the
    # operator's first save on 2026-08-30.
    "unsave_job": ("tests/test_writes.py", SAVED_POSTING, SAVED_JOB),
    "follow_company": ("tests/fixtures/job_detail.html", POSTING, JOB),
    "unfollow_company": (
        "tests/fixtures/manage_pages_following_hydrated.html",
        FOLLOWED_PAGES,
        FOLLOWED_COMPANY,
    ),
    "apply_job": ("tests/fixtures/job_detail.html", POSTING, JOB),
    "react_to_item": (
        "tests/test_writes_nine.py",
        FEED_MARKUP,
        _canonical("react_to_item"),
    ),
    "send_invitation": (
        "tests/test_writes_nine.py",
        PROFILE_MARKUP,
        _canonical("send_invitation"),
    ),
    "update_setting": (
        "tests/test_writes_nine.py",
        DARK_MODE_MARKUP,
        _canonical("update_setting"),
    ),
    # THE TWO THAT COME FROM OUTSIDE THE WRITE SUITE, and both are reused
    # rather than rebuilt for the reason stated in the module docstring.
    # ``PAGE`` carries one control for every selector builder in ``dom``,
    # which happens to be exactly the shape ``dom.read_comment_surface``
    # requires: exactly one editor named ``dom.COMMENT_EDITOR_LABEL``.
    "comment_on_item": (
        "tests/test_selectors_resolve.py",
        SELECTOR_RESOLUTION_PAGE,
        _canonical("comment_on_item"),
    ),
    # The sharebox, with its submit DISABLED on an empty composer -- which is
    # the state ``_live_control`` requires before it will type anything, and
    # the reason no other page in this suite reaches publish_post's success
    # path. ``tests/test_selectors_resolve.py``'s PAGE draws an ENABLED one and
    # is refused: MEASURED, "the publish control is already ENABLED before
    # anything was typed".
    "publish_post": (
        "tests/test_result_verification_block.py",
        SHAREBOX_MARKUP,
        _canonical("publish_post"),
    ),
    # THE ELEVENTH, MOVED OUT OF ``CANNOT_REACH`` ON 2026-09-02 when the
    # defect that put it there was repaired. It sat in that table for one
    # commit, which is exactly as long as the table was true.
    "update_profile_field": (
        "tests/test_editor_fields.py",
        TWO_DIALOG_HTML,
        EDITOR_FIELD_TARGET,
    ),
    # (THE TWELFTH, ``send_message``, stood here from 2026-09-02 -- the one
    # action whose click-time state was not its preview state, and the reason
    # ``click_from_state`` was added. It was RETIRED on 2026-09-27, lane L5,
    # the orchestrator's order of 23:36: it was aimed by a name. No spec sets
    # ``click_from_state`` now; the check below still reads it for the next.)
    # THE THIRTEENTH, 2026-09-23 (census row ``N 47``). A SYNTHETIC Page root
    # whose STRUCTURE is a measurement -- eight ``Follow <Page>`` controls, one
    # of them in the main column -- and whose content is invented; its source
    # module says which parts are which. The preview and the click call ONE
    # verdict over ONE reading, which is the property this file pins.
    "follow_company_page": (
        "tests/test_follow_company_page.py",
        COMPANY_PAGE_FOLLOW_MARKUP,
        COMPANY_PAGE_FOLLOW_ID,
    ),
    # 2026-09-24 (census row ``P I14``, lane L7). A TRACKED capture: the OFF
    # control is drawn in the About-the-company card of this posting, and the
    # preview and the click read it through ONE verdict,
    # ``company_interest.read_state``.
    "mark_company_interest": (
        "tests/fixtures/job_detail_hydrated.html",
        markup("job_detail_hydrated"),
        JOB,
    ),
    # 2026-10-10 (census row ``J 161``, lane B4). A TRACKED capture, live
    # session 8's posting: the switch reads Off, and the preview and the
    # click read it through ONE verdict, ``job_alert_switch.read_state``.
    # The inverse is reached over the DERIVED On world its own tests read.
    "set_similar_jobs_alert": (
        "tests/fixtures/live8/posting.html",
        markup("live8/posting"),
        JOB,
    ),
    "unset_similar_jobs_alert": (
        "tests/test_similar_jobs_alert.py",
        ALERT_ON_WORLD,
        JOB,
    ),
    # 2026-11-25 (census row ``J 31``, lane build-jmn26). A TRACKED capture,
    # live session 2's classic job search with its toggle word written by
    # keyed shape: the switch reads off, and the preview and the click read it
    # through ONE verdict, ``search_alert_switch.read_state``. The inverse is
    # reached over the DERIVED on world its own tests read.
    "set_search_job_alert": (
        "tests/fixtures/live2/j107_search_alert.html",
        markup("live2/j107_search_alert"),
        SEARCH_ALERT_QUERY,
    ),
    "unset_search_job_alert": (
        "tests/test_search_job_alert.py",
        SEARCH_ALERT_ON_WORLD,
        SEARCH_ALERT_QUERY,
    ),
    # 2026-11-26 (census row ``J 163``, lane build-jobs2). A TRACKED capture,
    # live session 8's recommended jobs with the feedback block's words written
    # by keyed shape: the pair reads asked, and the preview and the click read
    # it through ONE verdict, ``job_feedback.state_of``.
    "send_recommendations_feedback": (
        "tests/fixtures/live8/recommended_words.html",
        markup("live8/recommended_words"),
        "yes",
    ),
    # THE FIFTEENTH, 2026-09-24 (census row ``M M10``; the fourteenth on
    # lane L5's branch, before lane L7's merge landed). A SYNTHETIC
    # conversation whose STRUCTURE is measured -- the composer's own
    # ``msg-form``, its editor empty and Send drawn DISABLED -- and whose
    # content is invented; its source module says which parts are which.
    # The preview and the click read the box through ONE function,
    # ``threads.reply_state``, which is the property this file pins.
    "send_reply": (
        "tests/fixtures/synthetic/messaging_thread.html",
        MESSAGING_THREAD,
        str(
            writes._target_for(
                spec_for_action("send_reply"),
                {"thread": MESSAGING_THREAD_ID, "text": "Thursday works."},
            )
        ),
    ),
    # THE SIXTEENTH, 2026-09-27 (census rows ``M C63`` / ``N 64``, lane L8;
    # the fifteenth on its branch until its merge of master). A SYNTHETIC
    # Groups root whose STRUCTURE is a measurement -- membership rows carrying
    # one row-scoped disclosure each, menus in the DOM and closed -- and whose
    # groups are invented; its source module says which parts are which. The
    # preview and the click read it through ONE verdict,
    # ``group_leave.read_state``, and the click-time selector is the row's
    # disclosure, the first of the action's two presses.
    # THE NINETEENTH, 2026-10-10 (census rows ``M M14`` / ``M15`` / ``M18``,
    # lane U). The synthetic conversation with its two file inputs in the
    # wrappers a REAL capture draws (live3/presence.html), each beside its
    # labelled button; its source module says which parts are which. The
    # preview and the click read the box through ``threads.reply_state`` and
    # the inputs through ``attachments.read_reply_inputs``. THE TARGET IS
    # WRITTEN, NOT COMPUTED, because it is a file in the declared root and
    # this table is built at import: its canonical form is the thread id
    # and the ROOT-RELATIVE name, and the autouse fixture below provides
    # the root and the file when a test runs.
    "send_attachment": (
        "tests/test_send_attachment.py",
        ATTACHMENT_THREAD,
        MESSAGING_THREAD_ID + writes.TARGET_JOIN + "reach-example.png",
    ),
    "withdraw_from_group": (
        "tests/test_leave_group.py",
        GROUPS_LEAVE_MARKUP,
        GROUPS_LEAVE_ID,
    ),
    # 2026-11-26 (census rows ``N 15``, ``N 16``, ``N 10``; lane build-net2).
    # TRACKED captures: live session 11's two invitation tabs with LinkedIn's
    # words put back by keyed shape and a synthetic member planted into each
    # row's own links. The preview and the click read the row through ONE
    # verdict, ``invitation_acts.read_state``.
    "accept_invitation_to_connect": (
        "tests/test_invitation_acts.py",
        INVITATION_WORLD["accept_invitation_to_connect"],
        "https://www.linkedin.com/in/" + INVITATION_MEMBER["accept_invitation_to_connect"] + "/",
    ),
    "ignore_invitation_to_connect": (
        "tests/test_invitation_acts.py",
        INVITATION_WORLD["ignore_invitation_to_connect"],
        "https://www.linkedin.com/in/" + INVITATION_MEMBER["ignore_invitation_to_connect"] + "/",
    ),
    "withdraw_invitation": (
        "tests/test_invitation_acts.py",
        INVITATION_WORLD["withdraw_invitation"],
        "https://www.linkedin.com/in/" + INVITATION_MEMBER["withdraw_invitation"] + "/",
    ),
    # 2026-11-26 (census row ``N 154``; lane build-net2). A TRACKED capture,
    # session 11's permalink of a member's post, its one trigger labelled with
    # LinkedIn's measured prefix and a synthetic name: the preview and the click
    # read it through ONE verdict, ``feed_curation.read_state``.
    "mark_not_interested": (
        "tests/test_mark_not_interested.py",
        NOT_INTERESTED_CLOSED,
        NOT_INTERESTED_URN,
    ),
    # 2026-11-27 (census row ``M C36``; lane msg7). The same TRACKED capture as
    # mark_not_interested's, its one trigger labelled with LinkedIn's measured
    # prefix and a synthetic name: the preview and the click read it through
    # ONE verdict, ``feed_save.read_state``.
    "save_post": (
        "tests/test_save_post.py",
        SAVE_POST_CLOSED,
        SAVE_POST_URN,
    ),
    # 2026-11-30 (census row ``M C37``; lane deletes33, Round T). save_post's
    # inverse, over the same TRACKED capture and the same trigger: the
    # preview and the click read it through ONE verdict,
    # ``feed_unsave.read_state``.
    "unsave_post": (
        "tests/test_save_post.py",
        SAVE_POST_CLOSED,
        SAVE_POST_URN,
    ),
    # 2026-11-30 (lane deletes33, Round T, N 154's round trip). The hide and
    # its undo, over mark_not_interested's TRACKED capture: the preview and
    # the click read it through ONE verdict, ``feed_curation.read_state``.
    "mark_not_interested_and_undo": (
        "tests/test_mark_not_interested.py",
        NOT_INTERESTED_CLOSED,
        NOT_INTERESTED_URN,
    ),
    # THE EIGHTEENTH, 2026-10-10 (census ``P O17``, lane S, settings). THE
    # REAL PAGE: the live lane's capture of "Share profile updates" as a
    # tracked skeleton. The preview and the click read its one switch
    # through ONE reader, ``settings_writer.read_control``, and the
    # click-time selector is the switch by its own name.
    "set_admitted_setting": (
        "tests/fixtures/live2/setting.html",
        SETTINGS_PAGE_MARKUP,
        str(writes._target_for(spec_for_action("set_admitted_setting"), SETTINGS_RAW_TARGET)),
    ),
    # THE SEVENTEENTH AND EIGHTEENTH, 2026-09-27 (census rows ``N 4`` by D6,
    # ``N 2`` and ``M M1``, lane L5's follow-up; the sixteenth and seventeenth
    # on its branch until its merge of master 52b55b6). A SYNTHETIC
    # third-party profile -- no capture of one exists -- whose STRUCTURE
    # borrows his own profile's measured topcard and the people cards'
    # measured Connect and Message labels, and whose content is invented; its
    # header says which parts are which. The preview and the click read the
    # profile through ONE reader, ``dom.read_named_profile``, and ONE verdict
    # per action, which is the property this file pins.
    "connect_from_profile": (
        "tests/fixtures/synthetic/named_profile.html",
        NAMED_PROFILE,
        str(writes._target_for(spec_for_action("connect_from_profile"), NAMED_PROFILE_LINK)),
    ),
    "message_from_profile": (
        "tests/fixtures/synthetic/named_profile.html",
        NAMED_PROFILE,
        str(
            writes._target_for(
                spec_for_action("message_from_profile"),
                {"profile": NAMED_PROFILE_LINK, "text": "Thursday works."},
            )
        ),
    ),
    # THE NINETEENTH, 2026-10-10 (lane NP, the orchestrator's ruling of 14:14):
    # the reaction's inverse. A SYNTHETIC permalink built by the reaction
    # tests' own builder over his own post's measured structure, its one
    # toggle wearing the ON name measured on an item's own permalink. The
    # preview and the click read it through ONE reader and ONE measured-name
    # check, ``dom.measured_on_label``.
    "withdraw_reaction": (
        "tests/test_a_reaction_can_be_withdrawn.py",
        WITHDRAW_MARKUP,
        str(writes._target_for(spec_for_action("withdraw_reaction"), REACTED_ITEM)),
    ),
    # 2026-11-26 (census M M26, M M27, M M29, M M31; lane build-msg2). A
    # TRACKED capture, live session 11's load 40 with the menu CLOSED: the
    # one active row holding its one collapsed trigger. These five declare
    # ``click_from_state`` -- the click-time gate reads the TRIGGER, and the
    # word is re-read inside the menu the press opens -- so the check below
    # compares the click-time reading against that declared field.
    **{
        action: (
            "tests/fixtures/live11/msg_thread.html",
            markup("live11/msg_thread"),
            "2-SYNTHETICTHREADAAAA==",
        )
        for action in (
            "set_conversation_muted", "unset_conversation_muted", "mark_conversation_unread",
            "set_conversation_archived", "set_conversation_deleted",
        )
    },
    # 2026-11-26 (census M C64; lane build-msg2). A TRACKED capture, live
    # session 11's load 36 with LinkedIn's words put back by keyed shape: the
    # group page's one closed share box and its one "Start a public post"
    # trigger -- the one reading the preview and the click-time gate both
    # take; the composer is read only after the press opens it.
    "publish_group_post": (
        "tests/fixtures/live11/group_member_words.html",
        markup("live11/group_member_words"),
        str(writes._target_for(spec_for_action("publish_group_post"),
                               {"group": "10001", "text": "A synthetic group post."})),
    ),
}

#: WHAT THIS INSTRUMENT CANNOT REACH, WITH THE REASON -- AND THE REASON IS NOT
#: "NO FIXTURE".
#:
#: An instrument that quietly covers ten of eleven while LOOKING like it covers
#: eleven is the defect this repo keeps finding, so the gap is a table with a
#: test under it rather than an absence.
#: ``test_the_unreachable_table_is_what_was_measured`` DRIVES the arm and
#: asserts the refusal it names, so this entry is a measurement and goes red
#: the day the measurement changes.
#:
#: THE REASON IS A DEFECT IN THE SHIPPED CODE, found while building this file
#: and MEASURED on 2026-09-02, not a hole in the test suite:
#:
#:   ``dom.EDITOR_FIELDS_JS`` reads each control's ``id`` into ``dom_id`` --
#:   MEASURED returning ``'e-city'`` over ``TWO_DIALOG_HTML``.
#:
#:   ``dom.read_self_owned_editor_fields`` then rebuilds every control into a
#:   ``fields`` entry from a TEN-KEY dict literal, and ``dom_id`` is not one
#:   of the ten -- MEASURED: the keys that arrive are ``checked``,
#:   ``checked_source``, ``disabled``, ``has_href``, ``name``, ``name_source``,
#:   ``required``, ``role``, ``tag``, ``type``.
#:
#:   ``_live_control``'s ``update_profile_field`` arm aims from
#:   ``control.get("dom_id")`` off one of those ``fields`` entries. It is
#:   therefore ALWAYS empty, and the arm always takes its "carries no id"
#:   refusal, which returns NO SELECTOR.
#:
#: So that arm's success path could not be entered by any page at all.
#:
#: **REPAIRED THE SAME DAY, AND THE TABLE IS NOW EMPTY.**
#: ``read_self_owned_editor_fields`` gained ``include_dom_id``, defaulting to
#: ``False`` so the TOOL path still publishes no DOM id, and
#: ``_live_control`` -- the one caller that needs a selector and never prints
#: what it builds one from -- passes ``True``. The arm now returns ``#e-city``
#: over ``TWO_DIALOG_HTML``, and ``update_profile_field`` moved into
#: ``REACHED`` above, so this file covers eleven of eleven.
#:
#: THE TABLE STAYS, EMPTY, RATHER THAN BEING DELETED. It is the shape that
#: makes a future gap countable instead of absent, and
#: ``test_every_performable_action_is_either_reached_or_declared_unreachable``
#: reads it. An empty table asserts something -- that nothing is currently
#: unreachable -- where a deleted one asserts nothing and would have to be
#: reinvented by whoever next finds an arm they cannot drive.
#:
#: **FOUR SINCE LANE BUILD31 (2026-11-29), AND NOT FOR WANT OF A FIXTURE.** The
#: AI generations press nothing: ``perform`` hands each to
#: ``ai_generation_write.fire`` BEFORE gate 5, so there is no click-time reading
#: for this file to hold against the preview's. Their preview readings are
#: driven over the tracked captures by ``tests/test_ai_generation_write.py``.
_NO_CLICK = (
    "NO CLICK-TIME READING EXISTS: the act is ONE load of its composed address "
    "and presses nothing, so perform() never calls _live_control or valid_from "
    "for it -- the preview's reading (the feature's control drawn) is the only "
    "one, driven by tests/test_ai_generation_write.py over the tracked captures"
)
CANNOT_REACH: dict[str, str] = {
    "set_match_details_generated": _NO_CLICK,
    "set_cover_letter_generated": _NO_CLICK,
    "set_stand_out_generated": _NO_CLICK,
    "set_profile_enhancement_generated": _NO_CLICK,
}

#: The reached actions whose ``from_state`` is a single named state. DERIVED,
#: never typed: the premise this file was handed named ``update_setting`` as
#: the only multi-state action, and a hardcoded list would have been a second
#: place for that to be true rather than a check that it is.
BINARY = tuple(
    sorted(
        action
        for action in REACHED
        if spec_for_action(action).from_state is not None
    )
)

#: The reached actions with no single origin -- ``from_state`` is ``None``, so
#: the invariant has a different shape and is asserted separately.
MULTI_STATE = tuple(
    sorted(
        action for action in REACHED if spec_for_action(action).from_state is None
    )
)


def _tool_name(action: str) -> str:
    """The ``SANCTIONED_WRITES`` key for an action.

    Derived, so part 2's ``monkeypatch.setitem`` cannot be aimed at a key that
    stopped existing -- ``setitem`` on a missing key would install a spec
    nothing reads and every mutation below would silently do nothing.
    """
    names = [
        name for name, spec in SANCTIONED_WRITES.items() if spec.action == action
    ]
    assert len(names) == 1, (action, names)
    return names[0]


async def _live(over, action, *, spec=None, anchor=None):
    """Drive ``_live_control`` for one action. Returns ``(state, why, selector)``.

    THE GRANT IS BUILT DIRECTLY rather than minted, and that is a deliberate
    narrowing rather than a shortcut round the gate. ``_live_control`` reads
    exactly one thing off a grant -- its ``target`` -- and the whole subject of
    this file is the relationship between ONE SPEC FIELD and ONE READER'S
    ANSWER. Driving eleven full preview-mint-consume chains to settle that
    would put a row of unrelated gates between the question and the answer, and
    each of those is already tested where it lives. ``tests/test_writes.py``
    uses ``_bare_grant`` for the same reason and says so.

    ``spec`` and ``anchor`` are overridable because part 2 needs to vary ONE of
    them at a time; see the note on the save family there.
    """
    spec = spec or spec_for_action(action)
    _source, html, target = REACHED[action]
    grant = _bare_grant(action=action, target=target)
    if anchor is None:
        anchor = writes.anchor_label_for(spec, target)

    async def work(page):
        return await writes._live_control(page, spec, grant, anchor or "")

    # A STAR, because one arm returns a fourth element naming its mutation
    # kind. Unpacking three positionally would break the day a second arm has
    # something to say.
    if action in _WORLDS_THAT_REACH_OUT:
        state, why, selector, *_rest = await _over_refusing_every_request(html, work)
        return state, why, selector
    state, why, selector, *_rest = await over(html, work)
    return state, why, selector


#: THE WORLDS THAT ARE LIVE SKELETONS, 2026-10-10 (lane B4). A tracked copy of a
#: live capture keeps the page's stylesheet, image and frame addresses (reduced
#: to ``https://x/...``), and a page given one by ``set_content`` starts nine
#: requests the network guard refuses -- MEASURED: CI run 38057068066 failed
#: both alert cases on exactly that report and on nothing else. Served here
#: the way ``tests/test_similar_jobs_alert.py`` serves them: every request the
#: page starts is aborted by the page's own route, before the guard has to.
_WORLDS_THAT_REACH_OUT = frozenset({"set_similar_jobs_alert", "unset_similar_jobs_alert",
                                    # 2026-11-25, lane build-jmn26: session 2's search
                                    # is a tracked copy too, its addresses https://x/...
                                    "set_search_job_alert", "unset_search_job_alert",
                                    # 2026-11-26, lane build-jobs2: session 8's
                                    # recommended jobs, a tracked copy too.
                                    "send_recommendations_feedback",
                                    # 2026-11-26, lane build-net2: session 11's two
                                    # invitation tabs are tracked copies too.
                                    "accept_invitation_to_connect",
                                    "ignore_invitation_to_connect",
                                    "withdraw_invitation",
                                    "mark_not_interested",
                                    "save_post",
                                    # 2026-11-30, lane deletes33: its inverse.
                                    "unsave_post",
                                    # the same round: the hide and its undo.
                                    "mark_not_interested_and_undo",
                                    # 2026-11-26, lane build-msg2: session 11's thread
                                    # page is a tracked copy too.
                                    "set_conversation_muted", "unset_conversation_muted",
                                    "mark_conversation_unread", "set_conversation_archived",
                                    "set_conversation_deleted",
                                    # the same lane: session 11's group page.
                                    "publish_group_post"})


async def _over_refusing_every_request(html: str, work):
    playwright = pytest.importorskip("playwright.async_api")
    async with playwright.async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        try:
            page = await browser.new_page(viewport=dict(VIEWPORT))

            async def _refuse(route):
                await route.abort()

            await page.route("**/*", _refuse)
            await page.set_content(html, wait_until="domcontentloaded", timeout=60_000)
            return await work(page)
        finally:
            await browser.close()


def _assert_the_two_ends_agree(spec, state: str, selector: str, why: str) -> None:
    """THE CHECK ITSELF, in one place, so part 2 can fire IT and not a copy.

    A "shown failing" that re-implements the assertion it is demonstrating
    proves only that the copy fires. This is the function part 1 calls and the
    function part 2 wraps in ``pytest.raises``, so what is shown failing is the
    check that ships.

    TWO SHAPES, AND THEY ARE NOT COLLAPSED, for the same reason
    ``writes.valid_from`` does not collapse them: a binary toggle is valid from
    exactly ONE named state, while a multi-state action has ``from_state`` of
    ``None`` and is checked against ``spec.audiences`` -- the enumeration of
    states this server has actually seen LinkedIn render. Comparing a
    multi-state reading against ``None`` is not a strict check, it is a check
    that can never pass; that exact collapse is what made ``update_setting``
    unperformable until 2026-08-31, and it is recorded in ``valid_from``'s own
    docstring.
    """
    assert selector != "", (
        f"{spec.action!r} handed back no selector, so this reading never "
        "reached _live_control's success path and the invariant below was not "
        f"exercised at all. why={why!r}"
    )
    # THE CLICK-TIME FIELD, WHICH IS NOT ALWAYS ``from_state`` -- AND THAT
    # SENTENCE IS WHY THIS FILE EXISTS.
    #
    # WHEN THIS FILE WAS WRITTEN the check was ``state == spec.from_state``,
    # because all eleven actions then shipped had a click-time reading equal
    # to their preview reading. THE FILE'S OWN FAILURE MESSAGE NAMED WHAT WAS
    # MISSING: "those two ends have now disagreed, and NOTHING IN THIS PACKAGE
    # RULES WHICH OF THEM OWNS THE FIELD."
    #
    # ``send_message`` shipped the next hour and disagreed, exactly as
    # predicted -- its preview reads the NAV BADGE and must not open
    # messaging, so it reports ``composer_unmeasured``; its click-time reading
    # is taken on the composer, which by then is open. Something now DOES rule
    # it: ``WriteSpec.click_from_state``, read by ``writes.valid_from`` and by
    # nothing else.
    #
    # SO THE INVARIANT IS STRONGER THAN IT WAS, NOT WEAKER. It was "the two
    # readings are equal", which was a coincidence. It is now "the click-time
    # reading equals the field the CLICK-TIME GATE compares against, AND any
    # action whose two ends differ has DECLARED that in a field rather than
    # diverging by accident". A silent divergence still fails here; a declared
    # one is now sayable.
    click_state = spec.click_from_state or spec.from_state
    if click_state is not None:
        assert state == click_state, (
            f"{spec.action!r}: the control _live_control read at CLICK time "
            f"reports {state!r}, and writes.valid_from will compare that "
            f"against {click_state!r}. They disagree, so gate 5 refuses every "
            "reading this action can take -- which is not a gate refusing "
            "something, it is a gate that cannot pass. why=" + repr(why)
        )
        if spec.click_from_state is not None:
            # AND A DIVERGENCE MUST BE DELIBERATE. Declaring the field is the
            # act that turns "these two readings happen to differ" into "these
            # two readings are of different things, and here is which".
            assert spec.click_from_state != spec.from_state, (
                f"{spec.action!r} declares click_from_state identical to "
                "from_state, which declares nothing. Either the two ends read "
                "the same thing -- in which case drop the field -- or they do "
                "not, in which case say what the click-time one is."
            )
        return
    assert state.strip().casefold() in spec.audiences, (
        f"{spec.action!r} has no single from_state, so writes.valid_from "
        "checks the click-time reading against spec.audiences instead. It "
        f"read {state!r}, which is not in {sorted(spec.audiences)} -- a state "
        "that cannot be named cannot be moved from. why=" + repr(why)
    )


@pytest.fixture(autouse=True)
def _the_attachment_rows_file_in_a_declared_root(tmp_path, monkeypatch):
    """``send_attachment``'s target names a FILE in the declared upload root
    (lane U): a temp root holding ``reach-example.png``, for every test here.
    No other action reads it."""
    root = tmp_path / "uploads"
    root.mkdir()
    (root / "reach-example.png").write_bytes(bytes([0x89]) + b"PNG-reach-example")
    monkeypatch.setattr(config, "UPLOAD_ROOT", root)


# ---------------------------------------------------------------------------
# Part 0. The instrument declares its own reach before it claims anything
# ---------------------------------------------------------------------------


def test_every_performable_action_is_either_reached_or_declared_unreachable():
    """THE COVERAGE LEDGER, and it is the first test in the file on purpose.

    Everything below asserts something about the actions in ``REACHED``. That
    is worth nothing unless ``REACHED`` is known to be the whole of
    ``PERFORMABLE`` minus a declared, reasoned gap -- otherwise a twelfth
    action could ship tomorrow, be covered by nothing here, and this file would
    stay green while looking like the thing that checks it.

    THE FAILURE THIS PREVENTS HAS A NAME IN THIS REPO. Three parametrised
    checks in ``tests/test_writes_nine.py`` silently stopped running on
    2026-09-01 when their corpus emptied; pytest reported them SKIPPED with
    "got empty parameter set", which in a run of 2361 passing tests reads
    exactly like a pass. A table that is not asserted against the registry is
    the same failure one step earlier.
    """
    covered = set(REACHED) | set(CANNOT_REACH)
    assert covered == set(PERFORMABLE), {
        "in PERFORMABLE and covered by nothing here": sorted(
            set(PERFORMABLE) - covered
        ),
        "claimed here and not performable": sorted(covered - set(PERFORMABLE)),
    }
    assert not (set(REACHED) & set(CANNOT_REACH)), sorted(
        set(REACHED) & set(CANNOT_REACH)
    )
    # THE NUMBERS THIS FILE REPORTS, pinned so the report and the code cannot
    # drift.
    #
    # THEY MOVED ON 2026-09-02, WITHIN A DAY OF BEING WRITTEN, and the reason
    # is the point: they read ELEVEN PERFORMABLE, TEN REACHED, ONE NOT, and
    # that one -- ``update_profile_field`` -- was unreachable because of a
    # DEFECT rather than a missing fixture. The defect was repaired in the same
    # commit that moved these numbers, so the count is now eleven of eleven and
    # ``CANNOT_REACH`` is empty.
    #
    # An empty ``CANNOT_REACH`` still asserts something -- that nothing is
    # currently unreachable -- which is why it is a table and not a deletion.
    # 12 -> 13 on 2026-09-23: ``follow_company_page`` shipped, and it is
    # reached over its own committed fixture rather than declared unreachable.
    # 13 -> 14 on 2026-09-24 (lane L7's merge): ``mark_company_interest``
    # shipped, reached over the tracked ``job_detail_hydrated`` capture.
    # 14 -> 15 the same day (lane L5's merge of master 66aaa95):
    # ``send_reply`` shipped, and it is reached over the synthetic
    # conversation its own tests read, not declared unreachable.
    # 15 -> 16 on 2026-09-27 (lane L8's merge of master; 14 -> 15 on its
    # branch): ``withdraw_from_group`` shipped, reached over its own committed
    # synthetic Groups root rather than declared unreachable.
    # 16 -> 18 the same day (lane L5's merge of master 52b55b6; 15 -> 17 on
    # its follow-up branch): ``connect_from_profile`` and
    # ``message_from_profile`` shipped, both reached over the synthetic named
    # profile their own tests read. MEASURED on the merged tree, not summed.
    # 18 -> 17 later the same day (lane L5, the orchestrator's order of 23:36):
    # ``send_message`` RETIRED -- it was aimed by a name -- and its row left
    # ``REACHED`` with it. MEASURED.
    # 17 -> 18 on 2026-10-10 (lane U's branch): ``send_attachment`` shipped,
    # reached over the conversation its own tests read, its file in a
    # temp upload root. MEASURED on the branch.
    # 18 -> 19 at lane S's merge of master 0103810 (2026-10-10): ``set_admitted_setting``
    # shipped, reached over the real capture of the one admitted page.
    # 18 -> 19 AT LANE NP'S MERGE OF MASTER 0103810, 2026-10-10:
    # ``withdraw_reaction`` (the orchestrator's ruling of 14:14) beside lane
    # U's ``send_attachment``, reached over the synthetic permalink its own
    # tests read, not declared unreachable; lane NP's branch had counted it
    # 17 -> 18. MEASURED on the merged tree.
    # 19 -> 20 AT THE INTEGRATION MERGE OF LANE NP ONTO LANES S AND B5 (2026-10-10): both
    # writes, each reached over its own tests' surface. MEASURED.
    # 19 -> 21 at lane B4's merge of master a457819: the similar-jobs alert
    # pair, reached over session 8's tracked posting. MEASURED on the merged tree.
    # 20 -> 22 AT THE INTEGRATION MERGE OF LANE B4 ONTO LANE B3 (2026-10-10): the alert
    # pair beside the reaction pair's inverse, each reached over its own tests' surface. MEASURED.
    # 22 -> 24 ON LANE BUILD-JMN26 (2026-11-25): the search-alert pair, reached
    # over session 2's tracked search and its derived on world. MEASURED.
    # 24 -> 25 ON LANE BUILD-JOBS2 (2026-11-26): the receipt-only feedback press
    # (J 163), reached over session 8's tracked recommended jobs. MEASURED.
    # 24 -> 27 ON LANE BUILD-NET2 (2026-11-26): the three invitation answers,
    # reached over session 11's two tracked tabs. MEASURED.
    # 27 -> 28 ON THE SAME LANE: ``mark_not_interested``, reached over session
    # 11's tracked permalink. MEASURED.
    # 29 AT INTEGRATION 6'S MERGE OF LANE BUILD-NET2 ONTO LANE BUILD-JOBS2 (2026-11-26): the
    # feedback press beside the four, each reached over its own tracked copy.
    # MEASURED.
    # 24 -> 29 ON LANE BUILD-MSG2 (2026-11-26): the five acts on one
    # conversation's own menu, reached over session 11's tracked thread page,
    # menu closed. MEASURED.
    # 29 -> 30 ON THE SAME LANE: the group post, reached over session 11's
    # tracked group page with its share box closed. MEASURED.
    # 35 AT INTEGRATION 6'S MERGE OF LANE BUILD-MSG2 (2026-11-26): build-msg2's
    # six beside the twenty-nine, each reached over its own tracked copy.
    # MEASURED.
    # 35 -> 36 ON LANE MSG7 (2026-11-27): ``save_post``, reached over session
    # 11's tracked permalink. MEASURED.
    # 36 -> 40 PERFORMABLE ON LANE BUILD31 (2026-11-29): the four AI
    # generations, each declared in CANNOT_REACH -- they press nothing, so no
    # click-time reading exists. REACHED unchanged.
    # 40 -> 41 AND 36 -> 37 ON LANE DELETES33'S ROUND T (2026-11-30):
    # ``unsave_post``, reached over session 11's tracked permalink. MEASURED.
    # 41 -> 42 AND 37 -> 38 LATER IN THE SAME ROUND: the hide and its undo,
    # reached over session 11's tracked permalink. MEASURED.
    assert len(PERFORMABLE) == 42, sorted(PERFORMABLE)
    assert len(REACHED) == 38, sorted(REACHED)
    assert len(CANNOT_REACH) == 4, sorted(CANNOT_REACH)


def test_no_corpus_this_file_fans_out_over_is_empty():
    """A parametrised test over an empty tuple SKIPS, and a skip reads as a pass.

    Both corpora below are DERIVED from ``REACHED`` by asking each spec whether
    ``from_state`` is None, so either could empty without anybody typing
    anything -- which is precisely how the 2026-09-01 gap happened.
    """
    for name, corpus in (("BINARY", BINARY), ("MULTI_STATE", MULTI_STATE)):
        assert corpus, (
            "%s is empty, so every test parametrised over it now SKIPS "
            "instead of running. That is not coverage." % name
        )


def test_the_multi_state_actions_are_the_two_this_file_names():
    """The premise the two-shaped check rests on, asserted rather than assumed.

    ``_assert_the_two_ends_agree`` branches on ``from_state is None``. If a
    second multi-state action shipped, the ``audiences`` branch would start
    covering it silently -- and ``audiences`` is a WEAKER check than a named
    origin, so coverage would quietly soften. That should be a decision, so it
    fails here first.

    THE DECISION, 2026-10-10 (lane S, settings): the second is
    ``set_admitted_setting``, and its coverage does NOT soften to the
    audiences branch. Its own arms in ``writes._direction`` and
    ``writes.valid_from`` check the reading against ITS control's closed set
    of values (``settings_writer``), which is per control and so stronger than
    a spec-wide enumeration; its ``audiences`` is the union of the admitted
    controls' values, held equal to the registry below so the generic branch
    stays truthful if it is ever reached. Renamed from
    ``test_exactly_one_performable_action_is_multi_state``.
    """
    multi = sorted(
        action
        for action in PERFORMABLE
        if spec_for_action(action).from_state is None
    )
    assert multi == ["set_admitted_setting", "update_setting"], multi
    # And each enumeration is not empty, or the audiences branch is vacuous.
    assert spec_for_action("update_setting").audiences
    # KEYED BY THE WHOLE TARGET SINCE 2026-11-26 (lane build-jobs2), where it
    # was the bare values: two admitted pages hold "on" and "off" on three
    # switches. Its own arms never reach the generic branch, which a bare
    # reading would now find no key in and refuse.
    admitted_values = {
        writes.settings_writer.audience_key(page, control, value)
        for page in writes.settings_writer.ADMITTED_PAGES
        for control in page.controls
        for value in control.values
    }
    assert set(spec_for_action("set_admitted_setting").audiences) == admitted_values


def test_the_reachable_table_names_a_real_source_for_every_document():
    """An entry's ``source`` is a CLAIM, so it is checked like one.

    A stale source string is worse than none: it tells a reader the instrument
    reaches further into the committed fixtures than it does. Each is asserted
    to name a file that exists, and the two frozen captures are asserted to be
    the documents actually being served.
    """
    root = WRITES_PY.parent.parent
    for action, (source, html, _target) in REACHED.items():
        assert (root / source).exists(), (action, source)
        assert html, action
    assert REACHED["save_job"][1] is POSTING
    assert REACHED["unfollow_company"][1] is FOLLOWED_PAGES
    # SAVED_POSTING is job_detail with ONE attribute rewritten. If that
    # derivation ever silently no-ops, save_job and unsave_job would be driven
    # over the same document and asserted to read two different states off it.
    # One of them would fail, but for a reason nobody could read.
    # tests/test_writes.py asserts the derivation at import; this asserts the
    # consequence this file depends on.
    assert SAVED_POSTING != POSTING


# ---------------------------------------------------------------------------
# Part 1. The invariant, for every performable action
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("action", BINARY)
async def test_the_preview_state_and_the_click_state_are_the_same_string(
    writes_on, over, action
):
    """THE UNRULED INVARIANT, pinned for one action per case.

    ``writes._direction`` compares the PREVIEW's reading against
    ``spec.from_state``. ``writes.valid_from``, from gate 5, compares
    ``_live_control``'s CLICK-TIME reading against the same field. This asserts
    the second half: the state ``_live_control`` returns on the path that also
    yields a selector IS ``spec.from_state``.

    WHY THE SELECTOR IS ASSERTED FIRST. Several arms return a state that
    happens to equal ``from_state`` while REFUSING -- ``update_profile_field``
    returns ``editor_addressed`` from four different places, only one of which
    is a success -- so a check that looked only at the state would pass on a
    refusal and certify nothing. The non-empty selector is what makes this the
    SUCCESS path rather than a coincidence about a string.

    THE ARMS ARE NOT ONE MECHANISM, which is the whole reason this is
    parametrised over the registry rather than written once. ``save_job`` and
    ``unsave_job`` fall through to a shared save-family reader and take their
    state from ``shape.save_state``; ``follow_company`` reads its own control
    and compares against ``spec.from_state`` INSIDE the arm; ``apply_job``
    classifies a route; ``react_to_item``, ``send_invitation``,
    ``comment_on_item`` and ``publish_post`` each return a CONSTANT written
    into the function body, which their readers never compare against the spec
    at all. Four ways of arriving at one string, and nothing makes them arrive
    at the same one.
    """
    spec = spec_for_action(action)
    state, why, selector = await _live(over, action)
    _assert_the_two_ends_agree(spec, state, selector, why)


async def test_update_setting_is_checked_against_its_enumeration_instead(
    writes_on, over
):
    """THE OTHER SHAPE, asserted as a different thing rather than folded in.

    ``update_setting`` is a MULTI-STATE action: dark mode has three states and
    there is no single origin, so its ``from_state`` is ``None``. Asserting
    ``state == spec.from_state`` here would be asserting ``state is None``,
    which no real reading can satisfy -- a check that cannot pass rather than a
    strict one.

    WHY THE TWO ARE NOT COLLAPSED INTO ONE ASSERTION. That exact collapse
    already shipped once. ``perform``'s gate 5 read ``live_state !=
    spec.from_state`` directly, which refused EVERY reading a multi-state
    action could ever take, and it stayed invisible for as long as no such
    action was performable. ``writes.valid_from`` exists to hold the two shapes
    apart and says so in its own docstring. A test that flattened them would be
    asserting that a distinction the shipped code makes does not matter.

    So what is checked here is what ``valid_from`` checks: the click-time
    reading is a member of ``spec.audiences``, the closed set of states this
    server has actually seen LinkedIn render. ``audiences`` is casefolded, so
    the comparison is too -- ``valid_from`` casefolds, and a test comparing raw
    would pass or fail on a detail the gate does not care about.
    """
    spec = spec_for_action("update_setting")
    assert spec.from_state is None
    state, why, selector = await _live(over, "update_setting")

    _assert_the_two_ends_agree(spec, state, selector, why)

    # And the same reading, put through the SHIPPED gate rather than through
    # this file's copy of the question. Without this, the assertion above could
    # drift away from what gate 5 actually asks.
    _source, _html, target = REACHED["update_setting"]
    ok, refusal = writes.valid_from(spec, state, target)
    assert ok, refusal
    # MEASURED, and named so a fixture that stopped drawing what it draws fails
    # here rather than passing on some other state.
    assert state == "Always off", state


async def test_the_editor_id_reaches_the_aimer_and_never_the_tool(writes_on, over):
    """THE REPAIRED BLOCKER, AND ITS PRIVACY PROPERTY, ASSERTED TOGETHER.

    THIS TEST REPLACED ``test_the_unreachable_table_is_what_was_measured`` on
    2026-09-02, which is the day the defect it pinned was repaired. That test
    drove ``_live_control``'s ``update_profile_field`` arm and asserted the arm
    returned NO SELECTOR, because ``dom.read_self_owned_editor_fields``
    rebuilt every control into a ten-key dict that dropped the ``dom_id`` its
    own script produced. The arm's success path could not be entered by any
    page at all -- which is why the eleventh capability shipped unable to act.

    **IT WENT RED THE INSTANT THE FIX LANDED**, naming the selector it had just
    started returning and telling the fixer to move the row into ``REACHED``.
    That is a known defect recorded in a form that FAILS when the defect is
    fixed, and it worked: the repair could not land quietly.

    WHAT IS ASSERTED NOW IS THE SHAPE OF THE FIX, and both halves matter
    because either alone would be a different design:

      the AIMER gets the id       -- ``_live_control`` passes
                                     ``include_dom_id=True`` and builds a real
                                     selector. Without this the capability is
                                     back where it started.
      the TOOL never does         -- the default projection still has no
                                     ``dom_id`` key, so
                                     ``server.linkedin_profile_editor_fields``
                                     cannot publish one.

    WHY THAT SPLIT RATHER THAN A SUBSTITUTION. This projection is a PRIVACY
    BOUNDARY -- rebuilding each control into a fixed key set is what makes it
    one. A DOM id is not identity IN THE IDS THAT HAVE BEEN SEEN (``e-city``),
    which is not the same statement as "is not identity"; LinkedIn also writes
    ids of the form ``ember-view-urn:li:fsd_profile:<id>``. Publishing the id
    and then shaping it would make the substitution's correctness load-bearing.
    Not publishing it means NO SUBSTITUTION HAS TO BE CORRECT -- the exposure
    is removed rather than guarded, and a guard is one edit from being an
    absent guard.

    The arm still REFUSES rather than sanitising an id that looks like
    identity or would break the selector's quoting; that pair is asserted in
    ``tests/test_a_performable_action_can_reach_its_control.py``, beside the
    rest of the reachability chain.
    """
    spec = spec_for_action("update_profile_field")
    grant = _bare_grant(action="update_profile_field", target=EDITOR_FIELD_TARGET)

    async def work(page):
        return await writes._live_control(page, spec, grant, "")

    state, why, selector, *_rest = await over(TWO_DIALOG_HTML, work)

    assert state == spec.from_state == "editor_addressed", (state, why)
    # THE AIMER GETS A REAL SELECTOR, built from the id the reader used to
    # drop. ``e-city`` is the id the fixture draws and the script was always
    # producing; what changed is that it now survives the rebuild.
    assert selector == "#e-city", (selector, why)
    assert "carries no id" not in why, why

    # AND THE TOOL PATH STILL SEES NO ID AT ALL. Default arguments, which is
    # what ``server.linkedin_profile_editor_fields`` calls with.
    async def read_default(page):
        return await dom.read_self_owned_editor_fields(page)

    reading = await over(TWO_DIALOG_HTML, read_default)
    fields = list(reading.get("fields") or [])
    assert fields, reading
    assert all("dom_id" not in field for field in fields), [
        sorted(field) for field in fields
    ]

    # ... and the flag is what makes the difference, rather than some other
    # change having quietly made the id available everywhere.
    async def read_flagged(page):
        return await dom.read_self_owned_editor_fields(page, include_dom_id=True)

    flagged = list((await over(TWO_DIALOG_HTML, read_flagged)).get("fields") or [])
    assert flagged, "the flagged read returned no fields"
    assert any(field.get("dom_id") for field in flagged), [
        sorted(field) for field in flagged
    ]


def test_only_the_write_path_asks_for_the_editor_id(writes_on):
    """ONE CALLER PASSES THE FLAG, read off the source rather than promised.

    The whole privacy argument for ``include_dom_id`` is that the tool path
    never passes it. That is a claim about CALL SITES, so it is checked as one:
    a second ``include_dom_id=True`` anywhere in the package fails here and has
    to argue for itself, exactly as a second ``page.fill`` would.

    Read off the AST rather than by substring, because ``include_dom_id=True``
    inside a comment or a docstring is not a call and should not count -- and a
    substring check would have counted the paragraph above.
    """
    import ast
    import pathlib as _pathlib

    package = _pathlib.Path(writes.__file__).parent
    sites = []
    for path in sorted(package.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            for keyword in node.keywords:
                if keyword.arg != "include_dom_id":
                    continue
                value = keyword.value
                if isinstance(value, ast.Constant) and value.value is True:
                    sites.append((path.name, node.lineno))

    assert sites == [("writes.py", sites[0][1] if sites else 0)], sites


# ---------------------------------------------------------------------------
# Part 2. The check, SHOWN FAILING -- three arms, three mechanisms
# ---------------------------------------------------------------------------
#
# THE RULE THIS SECTION SERVES: an instrument enters this repo's register only
# if it has been SHOWN FAILING. A check that cannot fail certifies nothing, and
# a suite of such checks is worse than none, because it manufactures confidence
# at scale.
#
# WHAT IS MUTATED AND WHAT IS NOT. ``SANCTIONED_WRITES`` holds FROZEN
# dataclasses, so a spec cannot be edited in place; a replacement is built with
# ``dataclasses.replace`` and installed with ``monkeypatch.setitem``, which is
# the pattern ``tests/test_writes_nine.py``'s ``_grantable_invitation`` already
# uses. ``linkedin_server/writes.py`` is not touched, and the substitution is
# undone by monkeypatch at the end of each test.
#
# THREE ARMS, CHOSEN BECAUSE THEY WORK DIFFERENTLY. ``_live_control`` is not
# one mechanism wearing nine names:
#
#   save_job          FALLS THROUGH to the shared save-family reader at the
#                     bottom of the function. Its state comes from
#                     ``shape.save_state`` reading an accessible name, and that
#                     reader has never heard of ``spec.from_state``.
#   react_to_item     ITS OWN BRANCH, returning a hardcoded constant after
#                     counting controls. Nothing in it consults the spec.
#   unfollow_company  ITS OWN BRANCH, over a different reader again
#                     (``dom.read_unfollow_control``, keyed by company id and
#                     anchored on a label PREFIX rather than an exact name).
#
# All three mutations were run and all three fired. Where a mutation did
# something OTHER than fire the check, it is recorded below rather than tuned
# away -- see the save family's anchor note.


def _mutated(monkeypatch, action: str, new_from_state):
    """Install a spec whose ``from_state`` is a state nothing on the page says.

    Returns the replacement so a test can pass it to ``_live`` explicitly.
    ``spec_for_action`` would find it anyway; passing it makes the substitution
    visible at the call site rather than implied by a fixture two screens up.
    """
    spec = spec_for_action(action)
    assert new_from_state != spec.from_state, new_from_state
    replacement = dataclasses.replace(spec, from_state=new_from_state)
    monkeypatch.setitem(SANCTIONED_WRITES, _tool_name(action), replacement)
    # The substitution really is what the registry now serves. Without this a
    # mis-keyed setitem would leave every mutation below inert and green.
    assert spec_for_action(action).from_state == new_from_state
    return replacement


async def test_the_check_fires_on_the_save_familys_shared_fall_through(
    writes_on, over, monkeypatch
):
    """MUTATION 1 of 3: ``save_job``, whose arm is the fall-through.

    ``save_job`` has no branch of its own. It drops past all nine to the
    save-family reader at the bottom of ``_live_control``, which waits for the
    control, reads its accessible name and hands it to ``shape.save_state``.
    Nothing on that path has ever seen ``spec.from_state``, so a spec claiming
    a different origin changes NOTHING about what is read -- which is exactly
    the shape the invariant is about, and exactly what makes it a coincidence
    rather than a consequence.

    THE ANCHOR IS HELD FIXED, and that is not a convenience. ``save_job``'s
    anchor is DERIVED from ``from_state``: ``anchor_label_for`` reads
    ``shape.SAVE_LABELS`` backwards, from the state the action is valid from to
    the accessible name that state wears. Mutating ``from_state`` therefore
    ALSO destroys the anchor, and a naive mutation does not fire this check at
    all -- MEASURED: it raises out of ``dom.save_control_selector``, which
    refuses to build a selector for a ``None`` label one frame deeper. That is
    a safe failure and it is the WRONG one: it would demonstrate that the
    selector builder holds, not that this check does.

    So the anchor is computed from the REAL spec and passed in, which isolates
    the single variable this file is about: one field, two ends, nothing else
    moved.
    """
    real = spec_for_action("save_job")
    anchor = writes.anchor_label_for(real, JOB)
    assert anchor == "Save the job", anchor

    replacement = _mutated(monkeypatch, "save_job", "bookmarked")
    # The anchor really did collapse -- stated here so the paragraph above is a
    # measurement rather than a claim.
    assert writes.anchor_label_for(replacement, JOB) is None

    state, why, selector = await _live(
        over, "save_job", spec=replacement, anchor=anchor
    )
    # The reader is untouched by the mutation: it still reads the button.
    assert state == "not_saved", (state, why)
    assert selector != "", why

    with pytest.raises(AssertionError) as caught:
        _assert_the_two_ends_agree(replacement, state, selector, why)
    assert "'bookmarked'" in str(caught.value), str(caught.value)
    assert "not_saved" in str(caught.value), str(caught.value)


async def test_the_check_fires_on_react_to_items_own_arm(
    writes_on, over, monkeypatch
):
    """MUTATION 2 of 3: ``react_to_item``, whose arm returns a CONSTANT.

    A different mechanism from mutation 1 in the way that matters here. The
    save family derives its state from a label lookup; this arm counts the
    reaction controls on the permalink, checks that exactly one is wearing the
    OFF label, and then returns the string ``"no_reaction"`` written into the
    function body. Nothing connects that literal to the spec field the gate
    will compare it against -- they are two independent spellings of one
    string, in two places, and the only thing keeping them equal is that
    somebody typed them the same.

    THE ANCHOR IS NOT AT RISK HERE, which is why none is passed:
    ``anchor_label_for`` answers ``react_to_item`` from
    ``dom.REACTION_OFF_LABEL``, a constant, without consulting ``from_state``
    at all. So the mutation moves exactly one thing.
    """
    replacement = _mutated(monkeypatch, "react_to_item", "already_reacted")
    # Asserted, not assumed: the anchor is untouched, so the arm runs exactly
    # as it does in production and the only difference is the field compared.
    assert (
        writes.anchor_label_for(replacement, REACHED["react_to_item"][2])
        == dom.REACTION_OFF_LABEL
    )

    state, why, selector = await _live(over, "react_to_item", spec=replacement)
    assert state == "no_reaction", (state, why)
    assert selector != "", why

    with pytest.raises(AssertionError) as caught:
        _assert_the_two_ends_agree(replacement, state, selector, why)
    assert "'already_reacted'" in str(caught.value), str(caught.value)


async def test_the_check_fires_on_unfollows_own_arm(writes_on, over, monkeypatch):
    """MUTATION 3 of 3: ``unfollow_company``, over a third reader again.

    Chosen because its arm differs from both of the others in the two ways that
    could plausibly matter. It READS ``grant.target`` -- the numeric company id
    -- and scopes to ONE ROW of a list rather than to a control on a posting;
    and it is anchored on a PREFIX (``Click to stop following ``) rather than
    an exact accessible name, because LinkedIn writes the Page's own name into
    the label. Neither of those touches ``from_state``, and the state it
    returns is again a constant in the function body.

    THREE ARMS IS THE POINT, not three tests. If ``_live_control`` were one
    mechanism, one mutation would be evidence about all of it. It is nine
    branches plus a fall-through over six different readers, so a mutation on
    one says nothing about the next, and part 1's claim is a claim about all of
    them.
    """
    replacement = _mutated(monkeypatch, "unfollow_company", "subscribed")
    assert (
        writes.anchor_label_for(replacement, FOLLOWED_COMPANY)
        == writes.UNFOLLOW_ANCHOR_PREFIX
    )

    state, why, selector = await _live(over, "unfollow_company", spec=replacement)
    assert state == "following", (state, why)
    assert selector != "", why

    with pytest.raises(AssertionError) as caught:
        _assert_the_two_ends_agree(replacement, state, selector, why)
    assert "'subscribed'" in str(caught.value), str(caught.value)


async def test_the_unmutated_specs_still_pass_the_same_check(writes_on, over):
    """THE CONTROL FOR ALL THREE MUTATIONS ABOVE.

    Without it, the three tests above pass perfectly against an
    ``_assert_the_two_ends_agree`` that raises unconditionally. That would make
    every case in part 1 fail too -- but a reader meeting only this section
    would have no way to tell a working check from a broken one, and a control
    is what proves the instrument can still say YES.
    """
    for action in ("save_job", "react_to_item", "unfollow_company"):
        spec = spec_for_action(action)
        state, why, selector = await _live(over, action)
        _assert_the_two_ends_agree(spec, state, selector, why)


# ---------------------------------------------------------------------------
# Part 3. Who reads this field, by name, off the AST
# ---------------------------------------------------------------------------
#
# THE TWO CONSUMERS THIS FILE WAS WRITTEN ABOUT:
#
#   writes._direction   reads ``observation.state`` -- the PREVIEW's reading,
#                       taken off whichever surface ``spec.state_from`` names,
#                       before any write url has been loaded -- and refuses
#                       when it is not ``spec.from_state``.
#
#   writes.valid_from   reads the state ``_live_control`` returned -- taken off
#                       THE CONTROL the click will land on, after the write url
#                       has been loaded -- and refuses when it is not
#                       ``spec.from_state``. Called from ``perform``'s gate 5.
#
# AND THE THREE MORE THE AST FOUND, which is the finding rather than the
# preamble. The premise this file was built on was that there are two. There
# are FIVE functions and ELEVEN sites, MEASURED 2026-09-02:
#
#   writes.anchor_label_for   does not COMPARE against ``from_state`` at all.
#                             It reads ``shape.FOLLOW_LABELS`` and
#                             ``shape.SAVE_LABELS`` BACKWARDS -- from the state
#                             an action is valid from, to the accessible name
#                             that state wears -- and returns it as the anchor a
#                             selector is then built from. So this one field
#                             does not merely gate the write; for the save pair
#                             and for follow it SELECTS THE CONTROL. That is a
#                             third meaning, and it is why part 2's save-family
#                             mutation has to hold the anchor fixed.
#
#   writes._live_control      ``follow_company``'s arm compares its own reading
#                             against ``spec.from_state`` INSIDE the reader and
#                             returns no selector when they differ. For that one
#                             action the comparison therefore happens TWICE --
#                             once here and again in ``valid_from``, on the same
#                             value.
#
#   writes.perform            twice. One is the anchor refusal's message text.
#                             The other is ``unchanged_state =
#                             spec.not_performed_state or spec.from_state or
#                             live_state``, which uses the field as "the state
#                             the target would still read if the write did NOT
#                             happen" -- a fourth meaning, and the one deciding
#                             whether the receipt says ``performed: False`` or
#                             ``performed: "unknown"``.
#
# So the field already carries at least four meanings across five functions,
# and not one of them is ruled anywhere. The pin below is what makes a fifth
# arrive loudly.

#: MEASURED off the AST of ``linkedin_server/writes.py`` on 2026-09-02:
#: function name -> how many times it READS ``.from_state``.
#:
#: A PER-FUNCTION COUNT RATHER THAN A BARE TOTAL, and the tradeoff is stated
#: rather than hidden. A total alone is satisfied by a read MOVING between
#: functions, which is exactly the change worth catching. The cost is that
#: rewording a refusal message inside one of these functions also fires this
#: check -- and when it does, the right response is to read the change and
#: update the number, never to loosen the assertion.
#:
#: WRITES ARE NOT COUNTED HERE. ``from_state=`` in a spec literal or in a
#: ``dataclasses.replace`` is an ``ast.keyword``, and the dataclass field
#: declaration is an ``ast.AnnAssign`` over a bare name; neither is an attribute
#: read. Both are counted separately below, so the distinction is asserted
#: rather than assumed.
#: MOVED 2026-09-02, FROM 3 TO 1 IN ``valid_from``, AND THAT DROP IS THE
#: POINT OF THIS WHOLE FILE LANDING.
#:
#: ``valid_from`` read ``.from_state`` three times: once to test whether the
#: action is a binary toggle, once to compare, once to name the state in its
#: refusal. It now reads ``spec.click_from_state or spec.from_state`` ONCE
#: into a local and uses that. **A meaning was split off the field rather than
#: stacked on it.**
#:
#: THIS PIN IS WHAT MADE THE CHANGE VISIBLE. The number moved the moment the
#: split landed, and a reviewer reading only the diff of ``valid_from`` would
#: have seen a tidy-up. What it actually is: the field stopped answering the
#: click-time question, which was the tenth instance of an unruled coincidence
#: in this package.
#: ``_live_control`` MOVED 1 -> 2 ON 2026-09-23, and the new read carries NO
#: new meaning: ``follow_company_page``'s arm compares its verdict against
#: ``spec.from_state`` and returns no selector when they differ, which is the
#: meaning ``follow_company``'s arm already had (see the block above). Both
#: arms therefore compare TWICE -- there and again in ``valid_from``.
FROM_STATE_READERS: dict[str, int] = {
    "_direction": 3,
    "valid_from": 1,
    "anchor_label_for": 2,
    "_live_control": 2,
    "perform": 2,
}

#: AND ITS SIBLING, pinned beside it so the split cannot be quietly undone.
#: ``click_from_state`` has exactly ONE reader, and if a second appears it is a
#: second meaning arriving on a field that exists because one field carrying
#: four meanings is how this went wrong.
CLICK_FROM_STATE_READERS: dict[str, int] = {"valid_from": 1}

#: AND THE SECOND-ORIGIN FIELD, added 2026-09-28 (lane L5, the orchestrator's
#: order of 21:08): ``also_from_states`` names the OTHER states an action may
#: act from -- one today, a reply box already holding exactly the grant's
#: words -- and it is read by the two ends and nothing else. A third reader is
#: a third meaning arriving, which is what this file exists to make loud.
ALSO_FROM_STATES_READERS: dict[str, int] = {"_direction": 1, "valid_from": 1}


def _attribute_reads(attr: str, source: str) -> dict[str, int]:
    """Every ``<something>.<attr>`` READ in ``source``, by innermost enclosing
    function -- :func:`_from_state_reads`'s method, for any one field."""
    tree = ast.parse(source)
    parents: dict[ast.AST, ast.AST] = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node

    def enclosing(node: ast.AST) -> str:
        cur = parents.get(node)
        while cur is not None:
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return cur.name
            cur = parents.get(cur)
        return "<module>"

    found: dict[str, int] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr == attr and isinstance(node.ctx, ast.Load):
            name = enclosing(node)
            found[name] = found.get(name, 0) + 1
    return found


def test_the_click_time_and_second_origin_fields_have_only_their_readers():
    """``CLICK_FROM_STATE_READERS`` was pinned and never checked until
    2026-09-28 -- a pin that could not fail. It is checked here, beside the
    field that joined it that day."""
    source = WRITES_PY.read_text(encoding="utf-8")
    assert _attribute_reads("click_from_state", source) == CLICK_FROM_STATE_READERS
    assert _attribute_reads("also_from_states", source) == ALSO_FROM_STATES_READERS


def test_THIS_CONTROL_CAN_FAIL_a_third_reader_is_counted():
    planted = (
        "def valid_from(spec):\n    return spec.also_from_states\n"
        "def _direction(spec):\n    return spec.also_from_states\n"
        "def perform(spec):\n    return spec.also_from_states\n"
    )
    assert _attribute_reads("also_from_states", planted) != ALSO_FROM_STATES_READERS

#: The two ends the design is written around, named so the test can assert they
#: are still here even if the counts move.
THE_TWO_ENDS = ("_direction", "valid_from")


def _from_state_reads() -> dict[str, int]:
    """Every ``<something>.from_state`` READ in writes.py, by enclosing function.

    AST, NOT GREP, and the difference is the whole reason this can be trusted:
    the text ``from_state`` occurs 40 times in that file, of which 13 are spec
    literals, 1 is the dataclass field declaration, and the rest are prose in
    docstrings and comments. A count off text would be counting the
    documentation of the field alongside its use.

    Attributed to the INNERMOST enclosing function, following
    ``tests/test_writes.py``'s ``_functions_assigning_into``: a read hidden in a
    nested helper is counted as itself rather than as its parent, so moving one
    scope down does not make it disappear.
    """
    tree = ast.parse(WRITES_PY.read_text(encoding="utf-8"))
    parents: dict[ast.AST, ast.AST] = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node

    def enclosing(node: ast.AST) -> str:
        cur = parents.get(node)
        while cur is not None:
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return cur.name
            cur = parents.get(cur)
        return "<module>"

    found: dict[str, int] = {}
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and node.attr == "from_state"
            and isinstance(node.ctx, ast.Load)
        ):
            name = enclosing(node)
            found[name] = found.get(name, 0) + 1
    return found


def test_every_reader_of_from_state_is_named_and_counted():
    """A NEW CONSUMER OF THIS FIELD CANNOT ARRIVE QUIETLY.

    That is the whole purpose. ``from_state`` is one string that already means
    at least four different things across five functions (see the block above),
    and not one of those meanings is ruled anywhere in the package. The next
    edit that reads it will inherit whichever meaning its neighbours happen to
    have -- which is exactly how nine call sites came to share an assumption
    nobody had made, and how addressing one action broke all nine.

    So the set is pinned. Adding a read fails here, and whoever adds it has to
    come to the comment above and say which of the four meanings they meant.
    That is a cheap conversation to force and an expensive one to skip.

    WHAT A FAILURE HERE MEANS, in order of likelihood: a refusal message was
    reworded (update the number); a read moved between functions (say why); a
    new function started reading the field (say WHICH MEANING it is using, in
    the block above, before changing the number).
    """
    measured = _from_state_reads()
    assert measured == FROM_STATE_READERS, {
        "measured": dict(sorted(measured.items())),
        "pinned": dict(sorted(FROM_STATE_READERS.items())),
    }
    assert sum(measured.values()) == 10, sum(measured.values())
    # The two ends this file is about must be among them, whatever else moves.
    for name in THE_TWO_ENDS:
        assert name in measured, (name, sorted(measured))
    # And every pinned name must be a REAL function in the module, not one that
    # survived a rename in this table only.
    for name in FROM_STATE_READERS:
        assert callable(getattr(writes, name, None)), name


def test_the_field_is_written_only_where_specs_are_declared():
    """The other half of the count, so "reads" is a claim about reads.

    One ``from_state=`` keyword per entry in ``SANCTIONED_WRITES``, plus one
    dataclass field declaration. Asserting this is what makes the read count
    above meaningful: without it, a read silently reclassified as a write would
    shrink the pinned set with nothing going red.

    COUNTED AGAINST THE REGISTRY, not typed, so adding a fourteenth spec updates
    both sides at once while a fourteenth ``from_state=`` anywhere else does
    not.
    """
    tree = ast.parse(WRITES_PY.read_text(encoding="utf-8"))
    keywords = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.keyword) and node.arg == "from_state"
    ]
    declarations = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.target.id == "from_state"
    ]
    assert len(keywords) == len(SANCTIONED_WRITES), (
        len(keywords),
        len(SANCTIONED_WRITES),
    )
    assert len(declarations) == 1, len(declarations)
