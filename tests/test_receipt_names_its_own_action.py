"""The receipt must name ITS OWN action's evidence, and never another's.

WHAT THIS GUARDS, AND THE MEASUREMENT THAT PUT IT HERE. ``writes.perform``
returns ONE receipt dict. Until 2026-09-02, five of its fields were chosen by
``if``/``elif`` chains over ``spec.action`` or ``spec.target_kind``, and each
chain ended in an ``else`` carrying text written for the ORIGINAL four job and
company actions. Seven more actions were added over the weeks that followed and
every one of them silently inherited that else. Measured across the five chains
before the repair:

    **8 of the 11 performable actions carried at least one field whose text
    was written for a different action.**

The three clean ones -- ``save_job``, ``unsave_job``, ``unfollow_company`` --
are precisely the actions the chains were written for, which is the signature
of an inherited else rather than of a bad row.

THREE COUNTS FROM THAT SAME MEASUREMENT, because they name the shapes:

* **10 of 11** were sent to HIS SAVED JOBS by ``read_this_if_unsure``. An
  apply, a post, a comment, an invitation, a profile edit and a dark-mode
  change were each told to go and look at a jobs list. Sending him to the
  wrong page to check is how a correct instruction becomes useless.
* **6 of 11** printed the save pair's ``verification.surface`` sentence -- "a
  DIFFERENT surface ... LinkedIn's own saved list with its own per-tab count"
  -- which for all six named evidence that does not exist. One of the six was
  ``publish_post``, whose spec DECLARES that nothing can confirm it: the one
  action in the package that must never claim a confirming surface claimed the
  strongest one in it.
* the toggle warning, "a retry on a toggle that did land performs the opposite
  action", was printed on **all 11** and is true of **5**. On ``apply_job`` it
  does not merely fail to apply, it MISDESCRIBES THE DANGER IN THE SAFER
  DIRECTION: a retry there may file a second application rather than undo the
  first.

Live on one real ``publish_post`` receipt, the post's own text also came back
under the key ``company_id``.

EVERY COUNT ABOVE IS OUT OF ELEVEN AND STAYS OUT OF ELEVEN, and that is a
deliberate refusal rather than an oversight. ``send_message`` shipped as the
TWELFTH performable action on 2026-09-02, after the repair; re-writing "8 of
the 11" as "8 of the 12" would be arithmetic performed on a measurement nobody
took, because the chains those numbers describe no longer exist to be measured.
The counts are a reading of a population of eleven at a moment, and a twelfth
action arriving does not retroactively join a population that was already
counted. What the twelfth action DOES demand is the thing the control below
says out loud: its rows had to be written, and the phrase-ownership tables had
to be re-derived to cover the surfaces those rows name.

WHY A GREEN SUITE WAS NOT EVIDENCE OF ANY OF THIS. The suite stood at 2534
tests, passing, on the morning the defect was measured. Not one of them read a
receipt field. The defect was never a broken assertion; it was an ABSENT one.
The repair replaced three of those chains with module-level tables in
``writes.py`` -- ``_WHERE_TO_LOOK``, ``_VERIFIED_FROM``, ``_TOGGLE_ACTIONS`` --
and a table is not inherently safer than an if/elif chain. It is only easier to
ENUMERATE. This file is that enumeration, and without it the tables would be
exactly as untested as the chains they replaced.

WHAT IT ASSERTS, IN THREE LAYERS:

1. **COMPLETENESS**, iterated over ``writes.PERFORMABLE`` rather than over a
   list of action names kept here. That iteration is the whole mechanism: all
   seven of the inheriting actions were added to ``PERFORMABLE`` and to
   nothing else, so any check written against a hand-kept list would have gone
   on passing while the receipt went on lying. A twelfth action fails this
   file until somebody writes its rows.

2. **NO ACTION MAY NAME ANOTHER ACTION'S EVIDENCE.** Surface-specific phrases
   are OWNED, and the owners are stated per phrase. This is the layer that
   catches the real defect, because a borrowed row is COMPLETE: it passes
   every completeness check there is and reads as a confident sentence about
   a surface nothing looked at.

3. **THE MUTATION DEMONSTRATIONS**, below, one per distinct shape of the
   defect. This repo's standing rule is that AN INSTRUMENT ENTERS THE REGISTER
   ONLY IF IT HAS BEEN SHOWN FAILING, and one demonstration proves only that a
   check can fire -- it says nothing about what the check is silent on. So the
   shapes are enumerated and one of each is mutated: a MISSING row, a BLANK
   row, a BORROWED ``_VERIFIED_FROM`` text, an action with NEITHER a row nor a
   declaration, an action with BOTH, a ``_WHERE_TO_LOOK`` value borrowed
   verbatim, the same borrowed as a SUBSTRING of a different sentence, and a
   twelfth action arriving with no rows at all. Every mutation is applied with
   ``monkeypatch`` to a COPY, so the shipped tables are never touched, and
   each asserts that the check fires AND that the message names the offender.

HOW THE PHRASES BELOW WERE DERIVED. By reading the shipped ``_VERIFIED_FROM``
and ``_WHERE_TO_LOOK`` values and measuring which actions each candidate phrase
occurs in -- not by guessing what a surface ought to be called. Five candidates
were measured and REJECTED as non-discriminators, and they are recorded here
because a rejected candidate is the part of this that a future reader would
otherwise re-propose:

* ``"a DIFFERENT surface"`` occurs in THREE rows -- ``save_job``,
  ``unsave_job``, ``apply_job`` -- and legitimately: those are the three
  actions verified from a surface other than the one clicked. It describes the
  STRENGTH CLASS of the evidence, not the surface, so it cannot discriminate
  between actions and is not used as one.
* ``"THE SAME PAGE, RELOADED"`` occurs in three rows for the same reason, one
  strength class down.
* ``"per-tab count"`` occurs in three rows: the saved list has one and the
  tracker's tabs have one. Two different surfaces, one true noun.
* ``"weakest"`` occurs in the save pair's rows and, in upper case, in
  ``follow_company``'s. All three are honestly describing how weak their
  evidence is.
* the bare word ``"saved"`` is NOT a save-family discriminator, and this one is
  a trap worth naming: ``apply_job``'s row contains "the SAVED tab", because
  it tells the story of the 2026-08-31 defect where the apply verification
  read the wrong tab. A check owning ``"saved"`` would fire on a correct row.
  ``"saved list"`` is the discriminator; ``"saved"`` is not.

NOTHING HERE LAUNCHES A BROWSER, READS A FIXTURE, OR REACHES LINKEDIN. It is a
statement about three dictionaries, one function, and one string literal in
``writes.py``, read out of the module and out of its AST. ``linkedin_server/``
is not modified by this file.
"""

from __future__ import annotations

import ast
import dataclasses
from collections import defaultdict
from typing import Iterable, Mapping

import pytest

from linkedin_server import writes

_SOURCE = open(writes.__file__, encoding="utf-8").read()
_TREE = ast.parse(_SOURCE)

#: SNAPSHOTS TAKEN AT IMPORT, and they exist for the mutation tests rather than
#: for the assertions. Every mutation below replaces a module attribute with a
#: COPY; each then asserts against these snapshots that the shipped table still
#: holds the row it deleted or overwrote. A mutation that leaked into the real
#: table would poison every test that ran after it, in an order-dependent way
#: that is very hard to read backwards from a failure.
_REAL_WHERE_TO_LOOK: dict[str, str] = dict(writes._WHERE_TO_LOOK)
_REAL_VERIFIED_FROM: dict[str, str] = dict(writes._VERIFIED_FROM)


# ---------------------------------------------------------------------------
# The ownership tables. Derived by measurement -- see the module docstring.
# ---------------------------------------------------------------------------

#: SURFACE-SPECIFIC PHRASES IN ``_VERIFIED_FROM``, mapped to the ONLY actions
#: entitled to print them. Matching is case-insensitive, and that is safe
#: rather than lax: every phrase here was measured to have the SAME owners
#: case-insensitively as it has exactly, so caselessness costs no precision
#: today and catches a row copied and re-cased tomorrow.
#:
#: A phrase names a SURFACE, or a mechanism unique to one surface. It never
#: names a strength class -- the rejected candidates in the module docstring
#: are all strength classes, and a strength class is shared by construction.
_VERIFIED_FROM_OWNERS: dict[str, frozenset[str]] = {
    # LinkedIn's saved list. The save pair reads it; nothing else may say it
    # did. This is the exact sentence six actions inherited.
    "saved list": frozenset({"save_job", "unsave_job"}),
    # The job tracker's APPLIED tab, and the tracker itself. Only an apply is
    # verified there.
    "APPLIED tab": frozenset({"apply_job"}),
    "tracker": frozenset({"apply_job"}),
    # The one surface on which LinkedIn lists followed Pages.
    # ``follow_company`` is deliberately NOT an owner: its verification reads
    # the control it just clicked and its row says so in words, so a row of
    # its own naming this page would be a claim it did not earn.
    "followed Pages": frozenset({"unfollow_company"}),
    # The dark-mode radio group: LinkedIn's own ``checked`` property read
    # across a group of three inputs.
    "checked property": frozenset({"update_setting"}),
    "group of three": frozenset({"update_setting"}),
    # ADDED 2026-09-02 FOR THE TWELFTH ACTION. ``send_message`` verifies from
    # the COMPOSER, re-read -- a composer still on screen with Send still
    # enabled is what un-dispatched text looks like -- and it is the only
    # action in the package verified from a composer at all. The phrase was
    # derived the way every phrase above was: by measuring which rows contain
    # it, not by deciding what the surface ought to be called. It occurs in
    # exactly one row.
    #
    # TWO CANDIDATES FROM THE SAME ROW WERE MEASURED AND REJECTED, recorded
    # here because a rejected candidate is what a later reader re-proposes.
    # ``"thread"`` occurs only in this row today, but this row names the
    # thread as the surface it MAY NOT read; owning a phrase in order to claim
    # an absence is not what this table means, and a future reply or
    # conversation action would trespass on it while being entirely correct.
    # ``"read receipt"`` is a cost, not a surface, which puts it in the same
    # class as the strength-class candidates rejected in the module docstring.
    #
    # A SECOND OWNER FROM 2026-09-27, entitled rather than borrowing:
    # ``message_from_profile`` reads the COMPOSER its own Message press opened,
    # in place and first -- ``_verify_after``'s branch for it calls
    # ``named_profile.composer_holds`` before it reads the conversation -- so
    # "the composer still holding your words with Send enabled" is a surface
    # it measured, exactly as ``send_message``'s is.
    # (``send_message`` left both owner sets it held when it was RETIRED on
    # 2026-09-27 -- lane L5, the orchestrator's order of 23:36.)
    "composer": frozenset({"message_from_profile"}),
    # ADDED 2026-09-27 FOR ``withdraw_from_group`` (lane L8). It verifies on a fresh
    # render of the Groups root, the one surface that lists his memberships,
    # and no other row names that page. Measured to occur in exactly one row.
    "Groups root": frozenset({"withdraw_from_group"}),
}

#: THE SAME, FOR ``_WHERE_TO_LOOK``. These values are short phrases rather
#: than sentences, so the owned strings are the nouns of the place itself.
#:
#: TWO PAIRS SHARE LEGITIMATELY and are encoded as two-owner phrases rather
#: than by weakening the check. ``save_job``/``unsave_job`` both settle in the
#: saved list. ``follow_company``/``unfollow_company`` both point at the
#: followed-companies page, and that is deliberate: ``_verify_after``'s follow
#: branch already ends "Open your followed companies if you want a second
#: opinion", and this field is that sentence in the place built for it.
#: (THREE GROUPS SINCE 2026-09-27, and the follow pair is three actions since
#: 2026-09-23: ``send_invitation``/``connect_from_profile`` both settle in the
#: Sent list -- see the "My Network" entry.)
#:
#: ``"the post"`` has two owners for a third reason -- ``react_to_item`` and
#: ``comment_on_item`` act on the same class of surface, an item permalink.
#: (THREE OWNERS SINCE 2026-10-10: ``withdraw_reaction``, the reaction's
#: inverse, acts on and verifies off the same permalink -- see its entry.)
#: ``publish_post`` is NOT an owner: its answer is on his profile's activity
#: rail, which is a different page, and a row pointing a publish at a post
#: permalink is the shape this whole file exists to catch.
_WHERE_TO_LOOK_OWNERS: dict[str, frozenset[str]] = {
    "saved jobs": frozenset({"save_job", "unsave_job"}),
    # A THIRD OWNER FROM 2026-09-23, and it is entitled rather than borrowing:
    # ``follow_company_page`` VERIFIES on the followed-companies page -- its
    # ``_verify_after`` branch reads Manage Pages for the row keyed by the id
    # it was granted on -- so the place a human opens is the place this server
    # read. Its ``_VERIFIED_FROM`` row names Manage Pages and owns no phrase
    # of another action's.
    "followed companies": frozenset(
        {"follow_company", "unfollow_company", "follow_company_page"}
    ),
    "Applied tab": frozenset({"apply_job"}),
    "job tracker": frozenset({"apply_job"}),
    "dark-mode": frozenset({"update_setting"}),
    "profile editor": frozenset({"update_profile_field"}),
    "recent activity": frozenset({"publish_post"}),
    # A SECOND OWNER FROM 2026-09-27: ``connect_from_profile`` sends the same
    # thing ``send_invitation`` does -- an invitation -- by a second route,
    # from the named person's own profile. The Sent list is where LinkedIn
    # lists every invitation he has sent, whichever control sent it, and
    # neither action's verification can read it (its address carries a
    # forbidden substring), so for both it is the place a HUMAN settles it.
    "My Network": frozenset({"send_invitation", "connect_from_profile"}),
    # A THIRD OWNER FROM 2026-10-10 (lane NP), entitled rather than borrowing:
    # ``withdraw_reaction`` presses the reaction toggle on the item's own
    # permalink and VERIFIES on a fresh render of that permalink -- its
    # ``_verify_after`` branch reads the same control's accessible name there
    # -- so the post is both the surface it read and the place a human opens.
    # Its ``_VERIFIED_FROM`` row was checked against every owned phrase above
    # and holds none of another action's.
    "the post": frozenset({"react_to_item", "comment_on_item", "withdraw_reaction"}),
    # ADDED 2026-09-02 FOR THE TWELFTH ACTION. ``send_message`` sends him to
    # his own LinkedIn messages, which no other row names. THE PHRASE IS THE
    # TWO-WORD SURFACE AND NOT THE BARE WORD, for the reason the module
    # docstring gives about ``"saved"``: a one-word owner fires on a correct
    # row. ``"message"`` alone is a word any future messaging-adjacent row
    # would legitimately contain -- an InMail, a reply, a request -- and it
    # would be reported as a trespass on a surface those rows never claimed.
    #
    # A SECOND OWNER FROM 2026-09-24, entitled rather than borrowing:
    # ``send_reply`` VERIFIES in the conversation itself -- its
    # ``_verify_after`` branch reloads the conversation he named and reads
    # the delta there -- so the place a human opens is the place this server
    # read. Its ``_VERIFIED_FROM`` row was checked against every owned phrase
    # above and contains none of them.
    #
    # A THIRD OWNER FROM 2026-09-27, entitled for the same reason:
    # ``message_from_profile`` VERIFIES in the conversation its press opened,
    # read in place with a before-count, so the conversation in his LinkedIn
    # messages is the surface it read.
    # A FOURTH OWNER FROM 2026-10-10 (lane U), entitled for the reply's
    # reason: ``send_attachment`` VERIFIES in the conversation itself, by a
    # fresh load of the conversation he named and the count of messages
    # drawing the file's name.
    # FIVE MORE OWNERS FROM 2026-11-26 (lane build-msg2), entitled for the
    # reply's reason: each act on a conversation's own menu reads that
    # conversation's own page -- mute, unmute and archive on a fresh load of
    # it, the unread mark in place on it, the receipt-only delete what the
    # press drew on it -- so the conversation in his LinkedIn messages is the
    # surface each read. Their ``_VERIFIED_FROM`` rows hold no phrase another
    # action owns.
    "LinkedIn messages": frozenset(
        {
            "send_reply", "message_from_profile", "send_attachment",
            "set_conversation_muted", "unset_conversation_muted", "mark_conversation_unread",
            "set_conversation_archived", "set_conversation_deleted",
        }
    ),
    # ADDED 2026-09-27 FOR ``withdraw_from_group`` (lane L8): his Groups page is where
    # his memberships are listed and where the leave is verified, and no other
    # row sends him there. Measured to occur in exactly one row.
    "Groups page": frozenset({"withdraw_from_group"}),
}

#: THE ONLY SETS OF ACTIONS ALLOWED TO SHARE A ``_WHERE_TO_LOOK`` VALUE
#: EXACTLY. Encoded as the sharing groups themselves rather than as a count or
#: an exemption flag, so that a THIRD action joining either group fails: the
#: group is compared for equality, not for containment.
_LEGITIMATE_SHARED_PLACES: frozenset[frozenset[str]] = frozenset(
    {
        frozenset({"save_job", "unsave_job"}),
        # THE FOLLOW GROUP GREW TO THREE ON 2026-09-23, deliberately and by
        # this equality edit rather than by loosening the comparison:
        # ``follow_company_page`` settles on the same page, for the reason
        # given on its owner entry above.
        frozenset({"follow_company", "unfollow_company", "follow_company_page"}),
        # THE INVITATION PAIR, 2026-09-27, by the same equality edit: one act
        # by two routes -- the rail on his own profile, and the named person's
        # profile -- settling in the one list LinkedIn keeps of every
        # invitation sent. The argument is on the "My Network" owner entry.
        frozenset({"send_invitation", "connect_from_profile"}),
        # THE CONVERSATION PAIR, 2026-10-10 (lane U), by the same equality
        # edit: a reply and an attachment go into the one conversation he
        # names, and both are read back there.
        frozenset({"send_reply", "send_attachment"}),
        # THE REACTION PAIR, 2026-10-10 (lane NP), by the same equality edit --
        # an act and its inverse on one toggle, settled on the one post that
        # carries the toggle's state -- the save pair's and the follow
        # group's shape exactly. The argument is on the "the post" owner entry.
        frozenset({"react_to_item", "withdraw_reaction"}),
        # THE ALERT PAIR, 2026-10-10 (lane B4, J 161), by the same equality
        # edit: one switch, both directions, settled on the same posting.
        frozenset({"set_similar_jobs_alert", "unset_similar_jobs_alert"}),
        # THE SEARCH-ALERT PAIR, 2026-11-25 (lane build-jmn26, J 31), by the
        # same equality edit: one switch, both directions, settled on the same
        # search's fresh render.
        frozenset({"set_search_job_alert", "unset_search_job_alert"}),
        # THE MUTE PAIR, 2026-11-26 (lane build-msg2), by the same equality
        # edit: one item of one conversation's menu, both directions, settled
        # in that same menu.
        frozenset({"set_conversation_muted", "unset_conversation_muted"}),
    }
)

#: A NAME NO ACTION HAS, for the tests that need to reach a fallback. It is
#: asserted absent from ``PERFORMABLE`` before it is used, so a future action
#: that happened to be called this fails loudly instead of quietly making the
#: fallback tests vacuous.
_SYNTHETIC_ACTION = "an_action_that_was_never_shipped"


# ---------------------------------------------------------------------------
# The checks, factored so the mutation tests can fire the SAME predicate the
# passing tests run. A mutation that fired a different code path would prove
# nothing about the check that guards the tree.
# ---------------------------------------------------------------------------


def declares_unverifiable_map(performable: Iterable[str]) -> dict[str, bool]:
    """``action -> does its spec declare the outcome unconfirmable``.

    Built through the shipped ``writes.spec_for_action`` rather than from a
    list kept here, so that a mutation which swaps ``SANCTIONED_WRITES`` is
    seen by this exactly as the server would see it.
    """
    declares: dict[str, bool] = {}
    for action in sorted(performable):
        try:
            spec = writes.spec_for_action(action)
        except writes.WriteAttemptError as exc:
            raise AssertionError(
                "%r is in writes.PERFORMABLE and has no WriteSpec at all: %s"
                % (action, exc)
            )
        declares[action] = spec.unverifiable is not None
    return declares


def check_every_performable_action_has_a_place_to_look(
    performable: Iterable[str], where_to_look: Mapping[str, str]
) -> None:
    """Every performable action has a NON-EMPTY row in ``_WHERE_TO_LOOK``.

    Two failures, not one, because a row that exists and says nothing passes
    the first check and fails the reader. ``perform`` prints
    ``"Open " + _where_to_look(action) + " and look first."`` whenever the
    lookup is truthy, so a whitespace row ships him the sentence "Open  and
    look first."
    """
    missing = sorted(a for a in performable if a not in where_to_look)
    assert not missing, (
        "no row in writes._WHERE_TO_LOOK for %s. perform() falls back to 'AND "
        "THIS SERVER CANNOT TELL YOU WHERE TO LOOK' for these, which is honest "
        "and useless. Write the row; do NOT let it borrow a neighbour's."
        % missing
    )
    blank = sorted(a for a in performable if not str(where_to_look[a]).strip())
    assert not blank, (
        "the writes._WHERE_TO_LOOK row for %s is empty or whitespace. It is "
        "truthy, so perform() prints 'Open  and look first.' -- worse than the "
        "no-row fallback, which at least says it does not know." % blank
    )


def check_every_performable_action_verifies_or_declares_it_cannot(
    performable: Iterable[str],
    verified_from: Mapping[str, str],
    declares: Mapping[str, bool],
) -> None:
    """EXACTLY ONE of {a ``_VERIFIED_FROM`` row, a declared ``unverifiable``}.

    BOTH DIRECTIONS, because they fail differently and both are live shapes.

    NEITHER is the inheritance defect itself: ``perform`` reaches
    ``_VERIFIED_FROM.get(action, <fallback>)`` for any action whose spec has
    no ``Unverifiable``, so an action with no row prints the NOT RECORDED
    sentence -- honest, but a gap that should be loud at test time rather than
    quiet in a receipt.

    BOTH is dead text that is one edit away from being live. An action
    carrying an ``Unverifiable`` never reaches this table, so a row written for
    it is never printed and never read by anybody checking it -- until the
    branch above it moves, at which point a receipt starts claiming evidence
    for the one class of action that declares it has none. That is the
    ``publish_post`` defect exactly, arriving by a different route.
    """
    actions = sorted(performable)
    uncovered = sorted(a for a in actions if a not in declares)
    assert not uncovered, (
        "no unverifiable declaration could be resolved for %s -- the map "
        "handed to this check does not cover writes.PERFORMABLE." % uncovered
    )
    neither = sorted(
        a for a in actions if a not in verified_from and not declares[a]
    )
    assert not neither, (
        "%s is performable with NO row in writes._VERIFIED_FROM and NO "
        "Unverifiable on its spec. Its receipt will print the NOT RECORDED "
        "fallback: the verification ran and nothing says how strong it is."
        % neither
    )
    both = sorted(a for a in actions if a in verified_from and declares[a])
    assert not both, (
        "%s BOTH declares its outcome unverifiable AND carries a row in "
        "writes._VERIFIED_FROM. perform() takes the declaration branch, so "
        "that row is unreachable text describing evidence that does not "
        "exist -- and it is one branch edit away from being printed." % both
    )
    blank = sorted(
        a
        for a in actions
        if a in verified_from and not str(verified_from[a]).strip()
    )
    assert not blank, (
        "the writes._VERIFIED_FROM row for %s is empty or whitespace, so the "
        "receipt prints an empty 'surface' beside a real verdict." % blank
    )


def check_no_action_names_another_actions_phrase(
    table: Mapping[str, str],
    owners: Mapping[str, frozenset[str]],
    table_name: str,
) -> None:
    """No action's text contains a phrase another action owns.

    THIS IS THE LAYER THAT CATCHES THE ACTUAL DEFECT. A borrowed row is
    COMPLETE -- it is present, non-empty, well written, and confident. Every
    completeness check in this file passes on it. The only thing wrong with it
    is that it describes somebody else's surface, and the only way to detect
    that is to know which surfaces belong to whom.
    """
    trespass: list[tuple[str, str, list[str]]] = []
    for phrase, entitled in sorted(owners.items()):
        for action, text in sorted(table.items()):
            if action in entitled:
                continue
            if phrase.lower() in str(text).lower():
                trespass.append((phrase, action, sorted(entitled)))
    assert not trespass, (
        "writes.%s names another action's evidence. Each entry below is "
        "(phrase, the action printing it, the actions entitled to it): %s. If "
        "the new row is CORRECT and the phrase genuinely applies to it, add "
        "that action to the owner set in this file and say why -- do not "
        "delete the phrase." % (table_name, trespass)
    )


def check_every_owned_phrase_is_still_present(
    table: Mapping[str, str],
    owners: Mapping[str, frozenset[str]],
    table_name: str,
) -> None:
    """The control for the check above: the phrases still exist to be found.

    WITHOUT THIS, A REWRITE EMPTIES THE INSTRUMENT IN SILENCE. If somebody
    rephrases ``save_job``'s row and "saved list" stops appearing anywhere,
    ``check_no_action_names_another_actions_phrase`` keeps passing -- it is
    then searching for a string that no longer exists, which is a check that
    cannot fail. A library of checks that cannot fail manufactures confidence
    at scale, which is the thing this suite is most afraid of.
    """
    absent: list[tuple[str, str]] = []
    for phrase, entitled in sorted(owners.items()):
        for action in sorted(entitled):
            if action not in table:
                absent.append((phrase, "%s (no row at all)" % action))
            elif phrase.lower() not in str(table[action]).lower():
                absent.append((phrase, action))
    assert not absent, (
        "a phrase this file claims is owned no longer appears in its owner's "
        "writes.%s row: %s. The trespass check is now searching for a string "
        "that does not exist and cannot fail. Re-derive the phrase from the "
        "rewritten row." % (table_name, absent)
    )


def check_no_two_actions_share_a_place_by_accident(
    where_to_look: Mapping[str, str],
    legitimate: frozenset[frozenset[str]],
) -> None:
    """Actions sharing a ``_WHERE_TO_LOOK`` value must be a sanctioned group.

    THIS IS THE ORIGINAL DEFECT'S OWN SHAPE. Before the repair, ten of the
    eleven actions carried the identical string "your saved jobs" -- one group
    of ten, which this reports as one line naming all ten.

    Grouping is by EQUALITY of the value, so it says nothing about a borrowed
    phrase inside a longer sentence; that is
    ``check_no_action_names_another_actions_phrase``'s job, and the two are
    demonstrated to be non-redundant below.
    """
    groups: dict[str, set[str]] = defaultdict(set)
    for action, text in where_to_look.items():
        groups[str(text).strip()].add(action)
    unsanctioned = sorted(
        (text, sorted(actions))
        for text, actions in groups.items()
        if len(actions) > 1 and frozenset(actions) not in legitimate
    )
    assert not unsanctioned, (
        "these actions print the IDENTICAL place to look and are not one of "
        "the groups sanctioned to: %s. The sanctioned groups are the save "
        "pair, the follow group, (since 2026-09-27) the invitation pair and "
        "(since 2026-10-10) the conversation pair and the reaction pair, and "
        "they are compared by "
        "equality -- an action joining any one of them fails here too."
        % unsanctioned
    )


def check_the_tables_name_no_unperformable_action(
    performable: Iterable[str], tables: Mapping[str, Iterable[str]]
) -> None:
    """No table holds a row for an action that cannot be performed.

    The mirror of the completeness check, and it fails on the OTHER edit: an
    action removed from ``PERFORMABLE`` leaves its rows behind, and a stale row
    is how a table starts describing a capability the server no longer has.
    """
    known = set(performable)
    orphans = sorted(
        (name, sorted(set(keys) - known))
        for name, keys in tables.items()
        if set(keys) - known
    )
    assert not orphans, (
        "these tables in writes.py carry rows for actions absent from "
        "writes.PERFORMABLE: %s. Either the action was removed and its rows "
        "were not, or the row is a typo that will never be read." % orphans
    )


def fallback_surface_sentence() -> str:
    """The default argument of ``_VERIFIED_FROM.get`` inside ``perform``.

    READ OUT OF THE AST rather than copied into this file. A copy would be a
    second spelling of a string whose exact wording is the thing under test,
    and the two would drift the first time somebody improved one of them.
    """
    perform_node = None
    for node in ast.walk(_TREE):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name == "perform":
                perform_node = node
                break
    assert perform_node is not None, "perform() not found in writes.py"

    calls = [
        node
        for node in ast.walk(perform_node)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "get"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "_VERIFIED_FROM"
    ]
    assert len(calls) == 1, (
        "expected exactly one _VERIFIED_FROM.get(...) inside perform(); found "
        "%d. If the lookup moved, this test is reading the wrong string."
        % len(calls)
    )
    args = calls[0].args
    assert len(args) == 2, (
        "_VERIFIED_FROM.get(...) inside perform() no longer passes a default. "
        "Without one a missing row raises KeyError in the middle of a receipt."
    )
    default = args[1]
    assert isinstance(default, ast.Constant) and isinstance(
        default.value, str
    ), (
        "the _VERIFIED_FROM.get default is no longer a plain string literal "
        "(%s), so this test can no longer read what a caller would be told."
        % type(default).__name__
    )
    return default.value


# ---------------------------------------------------------------------------
# Part 1 -- completeness, over writes.PERFORMABLE
# ---------------------------------------------------------------------------


def test_the_action_set_is_the_one_this_file_was_measured_against():
    """A control on the corpus, before anything is asserted about it.

    ELEVEN ACTIONS were performable when the 8-of-11 measurement was taken. If
    that number moves, the counts in this file's docstring are stale AND the
    checks below are covering a different population than the one they were
    written for -- so the number is asserted rather than assumed. A twelfth
    action is not an error in itself; it means the docstring's arithmetic and
    the phrase-ownership tables both want re-deriving, and this is the line
    that says so.

    IT SAID SO ON 2026-09-02 AND THE WORK IT DEMANDED WAS DONE, which is the
    only reason the number moved to TWELVE. ``send_message`` shipped as the
    twelfth performable action that day, this line failed, and both things it
    names were then re-derived rather than assumed:

    * THE DOCSTRING'S ARITHMETIC was NOT restated as "of 12". Those counts
      describe five if/elif chains that were deleted in the repair, measured
      on the population that existed when they were deleted. There is nothing
      left to re-measure, so the docstring now says out loud that its counts
      are out of eleven and stay out of eleven.
    * THE PHRASE-OWNERSHIP TABLES WERE re-derived, by the measurement the
      module docstring describes rather than by guessing: ``"composer"`` in
      ``_VERIFIED_FROM`` and ``"LinkedIn messages"`` in ``_WHERE_TO_LOOK``,
      each measured to occur in exactly one row, each with the candidates from
      the same rows that were rejected recorded beside it.

    THE CHECK IS DELIBERATELY NOT DERIVED FROM ``len(writes.PERFORMABLE)``,
    and this is the one place in this wave where retyping a number is the
    correct answer. A self-deriving count is trivially true and would let a
    thirteenth action arrive with borrowed rows in silence -- which is exactly
    the defect this whole file was written to catch, since a borrowed row is
    complete, confident and passes every completeness check there is. The
    number is a HUMAN ACKNOWLEDGEMENT that somebody looked at the new action's
    rows, and it is worth nothing if the machine can supply it.
    """
    # THIRTEEN FROM 2026-09-23, and the acknowledgement was earned the way
    # this docstring asks: ``follow_company_page``'s two rows were read, its
    # ``_WHERE_TO_LOOK`` value was measured to be the follow group's own
    # phrase (and the group and the owner entry were widened to say so), and
    # its ``_VERIFIED_FROM`` row was checked against every owned phrase above
    # and found to contain none of them.
    # FOURTEEN FROM 2026-09-24 (lane L7's merge): ``mark_company_interest``'s
    # two rows were read. Its ``_WHERE_TO_LOOK`` value ("the About-the-company
    # card on that posting") and its ``_VERIFIED_FROM`` row were checked by the
    # rest of this file with the rows in place -- every other test here passed,
    # so neither prints a phrase another action owns -- and no owner entry was
    # needed. ``update_profile_field``'s ``_VERIFIED_FROM`` row was rewritten
    # the same day (a fresh navigation after Save) and passed the same checks.
    # FIFTEEN FROM LANE L5'S MERGE OF MASTER 66aaa95, the same day, and the
    # acknowledgement was earned the same way: ``send_reply``'s two rows
    # were read (on the lane's branch, where it was the fourteenth). Its
    # ``_WHERE_TO_LOOK`` value is the conversation in his LinkedIn
    # messages -- the surface it VERIFIES on, reloaded -- so it was added as
    # a second owner of "LinkedIn messages" rather than stripped of the
    # phrase; its ``_VERIFIED_FROM`` row was checked against every owned
    # phrase above and holds none. On the merged tree the rest of this file
    # passed with both new actions' rows in place.
    # SIXTEEN FROM LANE L8'S MERGE OF MASTER, 2026-09-27 (fifteen on the
    # lane's branch): ``withdraw_from_group``'s two rows were read. Its
    # ``_WHERE_TO_LOOK`` value ("your LinkedIn Groups page") and its
    # ``_VERIFIED_FROM`` row (a fresh render of the Groups root) were checked
    # against every owned phrase above -- lane L5's second owner of "LinkedIn
    # messages" included -- and contain none of another action's; each gained
    # an owner entry of its own ("Groups page", "Groups root"), measured to
    # occur in exactly its own row. On the merged tree the rest of this file
    # passed with both lanes' rows in place.
    # EIGHTEEN FROM LANE L5'S MERGE OF MASTER 52b55b6, the same day
    # (seventeen on its follow-up branch), earned the same way:
    # ``connect_from_profile``'s and ``message_from_profile``'s four rows were
    # read, and this file went red on exactly the three places they share with
    # an older action. Each was decided on the surface each action MEASURES:
    # ``message_from_profile`` became an owner of "composer" and of "LinkedIn
    # messages" (it reads the composer its press opened, then the conversation,
    # both in place); ``connect_from_profile`` an owner of "My Network", and
    # the invitation pair a third sanctioned shared place -- one act by two
    # routes, one Sent list. No row was reworded to dodge a phrase. At the
    # merge their four rows and ``withdraw_from_group``'s two were read against
    # each other's owned phrases ("Groups page", "Groups root"; "composer",
    # "LinkedIn messages", "My Network") and hold none of the other lane's.
    # SEVENTEEN SINCE LANE L5'S ORDER OF 2026-09-27 23:36: ``send_message``
    # RETIRED (aimed by a name). No row was re-derived for it -- an action
    # leaving takes its rows with it -- and its two owner entries above went.
    # EIGHTEEN FROM LANE U'S BRANCH, 2026-10-10: ``send_attachment``'s rows
    # were read against every owned phrase, and the file went red on exactly
    # the two it shares with the reply -- "LinkedIn messages", and the
    # identical place to look. Each was decided on the surface it MEASURES: it
    # verifies in the conversation itself, so it is a fourth owner of
    # "LinkedIn messages", and the reply pair is a fourth sanctioned shared
    # place. No row was reworded to dodge a phrase.
    # NINETEEN AT LANE S'S MERGE OF MASTER 0103810 (2026-10-10): ``set_admitted_setting``'s
    # two rows were read. Its ``_WHERE_TO_LOOK`` value ("that page under
    # Settings and Privacy, named in the preview") and its ``_VERIFIED_FROM``
    # row (the admitted page re-rendered, its one control read again by its
    # exact label) were checked by the rest of this file with the rows in
    # place -- every other test here passed, so neither prints a phrase
    # another action owns -- and no owner entry was needed.
    # EIGHTEEN FROM 2026-10-10 (lane NP, the orchestrator's ruling of 14:14):
    # ``withdraw_reaction``'s two rows were read, and this file went red on
    # exactly the two places it shares with ``react_to_item``: the phrase
    # "the post" and the identical value "the post itself". Each was decided
    # on the surface the action MEASURES -- it presses and verifies on the
    # item's own permalink -- so it became a third owner of "the post" and
    # the reaction pair a fifth sanctioned shared place (the fourth on the
    # lane's branch), an act and its inverse on one toggle like the save
    # pair. No row was reworded to dodge
    # a phrase. Its ``_VERIFIED_FROM`` row holds no phrase another action owns.
    # NINETEEN AT LANE NP'S MERGE OF MASTER 0103810, 2026-10-10: the two
    # lanes' rows, each decided on its own branch, were read against each
    # other's owned phrases on the merged tree -- "the post" and "LinkedIn
    # messages" each keep their own owners -- and the rest of this file
    # passed with both actions' rows in place.
    # TWENTY AT THE INTEGRATION MERGE OF LANE NP ONTO LANES S AND B5 (2026-10-10): both lanes' rows
    # were read against each other's owned phrases with the rest of this file.
    # TWENTY-ONE AT LANE B4'S MERGE OF MASTER a457819 (nineteen on its branch): ``set_similar_jobs_alert`` and its
    # inverse ``unset_similar_jobs_alert``. Their four rows were read: the
    # two ``_WHERE_TO_LOOK`` values are one place (the switch on the posting,
    # or his job alerts), a third sanctioned shared pair above; the two
    # ``_VERIFIED_FROM`` rows are one row (a fresh render of the posting).
    # TWENTY-TWO AT THE INTEGRATION MERGE OF LANE B4 ONTO LANE B3 (2026-10-10): both lanes'
    # rows were read against each other's owned phrases with the rest of this file.
    # TWENTY-FOUR ON LANE BUILD-JMN26 (2026-11-25): ``set_search_job_alert`` and
    # its inverse ``unset_search_job_alert``. Their four rows were read: the two
    # ``_WHERE_TO_LOOK`` values are one place (the switch at the head of the
    # search, or his job alerts), a sanctioned shared pair above; the two
    # ``_VERIFIED_FROM`` rows are one row (a fresh render of the search). Neither
    # holds a phrase another action owns.
    # TWENTY-FIVE ON LANE BUILD-JOBS2 (2026-11-26): ``send_recommendations_
    # feedback`` (J 163). Its one ``_WHERE_TO_LOOK`` row was read against
    # every owned phrase -- 'the question under the list on your recommended
    # jobs' holds none -- and it has no ``_VERIFIED_FROM`` row: its outcome is
    # declared unverifiable, so the receipt prints the declaration instead.
    # TWENTY-SEVEN ON LANE BUILD-NET2 (2026-11-26): the three invitation answers.
    # Their six rows were read: the three ``_WHERE_TO_LOOK`` values are three
    # different places (the received tab and his connections list; the received
    # tab; the Sent tab), worded without "My Network", which the invitation
    # pair owns; the three ``_VERIFIED_FROM`` rows are one row (a fresh render of
    # the same tab). None holds a phrase another action owns.
    # TWENTY-EIGHT ON THE SAME LANE: ``mark_not_interested``. Its two rows were
    # read: its ``_WHERE_TO_LOOK`` value is his feed, which no other row names,
    # and its ``_VERIFIED_FROM`` row reads the permalink IN PLACE; neither holds
    # a phrase another action owns.
    # TWENTY-NINE AT INTEGRATION 6'S MERGE OF LANE BUILD-NET2 ONTO LANE BUILD-JOBS2 (2026-11-26):
    # the twenty-fifth beside the twenty-sixth to twenty-ninth. Each lane read
    # its rows against the actions of its own base; across the two lanes the
    # rows name the recommended jobs, the received and Sent tabs, his
    # connections list and his feed, so none holds a phrase the other owns.
    # The phrase-owner checks in this file re-derive that on the merged tree.
    # TWENTY-NINE ON LANE BUILD-MSG2 (2026-11-26): the five acts on one
    # conversation's own menu. Their ten rows were read: every
    # ``_WHERE_TO_LOOK`` value names his LinkedIn messages, the conversation
    # family's owned phrase, and the five join its owners on the reply's
    # ground (each reads the named conversation's own page); the mute pair
    # shares one value, a sanctioned pair above. The four ``_VERIFIED_FROM``
    # rows (mute's shared by unmute; delete declares itself unverifiable)
    # hold no phrase another action owns.
    # THIRTY ON THE SAME LANE: ``publish_group_post`` (census M C64). Its one
    # row was read: ``_WHERE_TO_LOOK`` names the group's own feed, a place no
    # other action owns; it declares itself unverifiable and carries no
    # ``_VERIFIED_FROM`` row (this file's own rule, which refused the first
    # version of it for carrying one).
    # THIRTY-FIVE AT INTEGRATION 6'S MERGE OF LANE BUILD-MSG2 (2026-11-26): the
    # conversation family's five and the group post beside the twenty-nine.
    # build-msg2 read its rows against its own base: its five name his
    # LinkedIn messages and the group post the group's own feed, none of them
    # a phrase build-jobs2's or build-net2's rows hold (recommended jobs, the
    # invitation tabs, his connections list, his feed). The phrase-owner
    # checks in this file re-derive that on the merged tree.
    # THIRTY-SIX ON LANE MSG7 (2026-11-27): ``save_post``. Its two rows were
    # read: its ``_WHERE_TO_LOOK`` value is his Saved items and its
    # ``_VERIFIED_FROM`` row reads the permalink IN PLACE; the phrase-owner
    # checks in this file re-derive that neither holds a phrase another
    # action owns.
    # FORTY ON LANE BUILD31 (2026-11-29): the four AI generations. Each has
    # its own ``_WHERE_TO_LOOK`` row -- the feature's own control on the
    # posting, or his profile's Enhance, opened by hand -- which
    # ``perform``'s generation path puts on the fire's receipt, and no
    # ``_VERIFIED_FROM`` row: each outcome is declared unverifiable. The
    # phrase-owner checks in this file re-derive that none holds a phrase
    # another action owns.
    # FORTY-ONE ON LANE DELETES33'S ROUND T (2026-11-30): ``unsave_post``. Its
    # two rows were read: its ``_WHERE_TO_LOOK`` value is his Saved items,
    # where an unsaved post is no longer listed, and its ``_VERIFIED_FROM``
    # row reads the permalink IN PLACE; the phrase-owner checks in this file
    # re-derive that neither holds a phrase another action owns.
    # FORTY-TWO LATER IN THE SAME ROUND: ``mark_not_interested_and_undo``.
    # Its ``_WHERE_TO_LOOK`` value is his feed, where a restored item shows
    # again, and its ``_VERIFIED_FROM`` row reads the permalink IN PLACE;
    # the phrase-owner checks re-derive that neither holds an owned phrase.
    assert len(writes.PERFORMABLE) == 42, (
        "writes.PERFORMABLE holds %d actions, not the 42 this file was "
        "measured against: %s. Re-derive the phrase owners in this file for "
        "the new action, then update this count."
        % (len(writes.PERFORMABLE), sorted(writes.PERFORMABLE))
    )
    assert _SYNTHETIC_ACTION not in writes.PERFORMABLE


def test_every_performable_action_has_a_place_to_look():
    """Part 1.1 -- ``_WHERE_TO_LOOK`` covers ``PERFORMABLE``, non-empty.

    ITERATED OVER THE FROZENSET, deliberately, so the seventh through eleventh
    actions could not have been added the way they were: to ``PERFORMABLE`` and
    to nothing else. A hand-kept list here would have gone on passing while ten
    of the eleven receipts sent him to his saved jobs.
    """
    check_every_performable_action_has_a_place_to_look(
        writes.PERFORMABLE, writes._WHERE_TO_LOOK
    )


def test_every_performable_action_verifies_or_declares_that_it_cannot():
    """Part 1.2 -- a ``_VERIFIED_FROM`` row XOR a declared ``unverifiable``.

    The pairing between ``_verify_after`` and the spec is asserted next door in
    ``tests/test_unverifiable_outcomes.py``. This is the third leg of the same
    triangle and it was the missing one: whether the RECEIPT can describe the
    evidence for the action it just performed.
    """
    check_every_performable_action_verifies_or_declares_it_cannot(
        writes.PERFORMABLE,
        writes._VERIFIED_FROM,
        declares_unverifiable_map(writes.PERFORMABLE),
    )


def test_the_tables_carry_no_row_for_an_unperformable_action():
    """Part 1.3 -- the mirror direction, over all three new tables.

    ``_TOGGLE_ACTIONS`` is included here and nowhere else in this file. Its
    membership is a claim about REVERSIBILITY rather than about a surface, so
    the phrase machinery has nothing to say about it -- but a stale toggle row
    is the same class of defect as a stale surface row, and the receipt's retry
    warning is built from it.
    """
    check_the_tables_name_no_unperformable_action(
        writes.PERFORMABLE,
        {
            "_WHERE_TO_LOOK": writes._WHERE_TO_LOOK,
            "_VERIFIED_FROM": writes._VERIFIED_FROM,
            "_TOGGLE_ACTIONS": writes._TOGGLE_ACTIONS,
        },
    )


# ---------------------------------------------------------------------------
# Part 2 -- no action may name another action's evidence
# ---------------------------------------------------------------------------


def test_the_owned_phrases_are_still_findable_in_both_tables():
    """The instrument's control, run BEFORE the assertions that use it.

    Both trespass checks below search for fixed strings. If a row is rewritten
    and a phrase disappears, those checks silently become searches for nothing.
    This is what makes them fail loudly instead.
    """
    check_every_owned_phrase_is_still_present(
        writes._VERIFIED_FROM, _VERIFIED_FROM_OWNERS, "_VERIFIED_FROM"
    )
    check_every_owned_phrase_is_still_present(
        writes._WHERE_TO_LOOK, _WHERE_TO_LOOK_OWNERS, "_WHERE_TO_LOOK"
    )


def test_no_action_claims_another_actions_verification_surface():
    """Part 2.1 -- the real check, over ``_VERIFIED_FROM``.

    SIX ACTIONS PRINTED THE SAVE PAIR'S SENTENCE until 2026-09-02 and this is
    the assertion that would have said so: "saved list" is owned by two
    actions, and six others were printing it.
    """
    check_no_action_names_another_actions_phrase(
        writes._VERIFIED_FROM, _VERIFIED_FROM_OWNERS, "_VERIFIED_FROM"
    )


def test_no_action_sends_him_to_another_actions_page():
    """Part 2.2 -- the same check over ``_WHERE_TO_LOOK``.

    TEN OF ELEVEN were sending him to "your saved jobs", which this would have
    reported as eight separate trespasses on a phrase owned by the save pair.
    """
    check_no_action_names_another_actions_phrase(
        writes._WHERE_TO_LOOK, _WHERE_TO_LOOK_OWNERS, "_WHERE_TO_LOOK"
    )


def test_the_only_actions_sharing_a_place_are_the_sanctioned_groups():
    """Part 2.3 -- exact-value sharing, with the legitimate pairs encoded.

    ENCODED RATHER THAN EXEMPTED. "Two actions may share" would pass the
    ten-way collision that started this. The sanctioned groups are compared for
    EQUALITY, so the check still fires if a third action joins one of them.
    """
    check_no_two_actions_share_a_place_by_accident(
        writes._WHERE_TO_LOOK, _LEGITIMATE_SHARED_PLACES
    )


# ---------------------------------------------------------------------------
# Part 3 -- the mutation demonstrations
#
# THE RULE: an instrument enters the register only if it has been SHOWN
# FAILING. One demonstration would prove that one check can fire and would say
# nothing about the rest, so the shapes are enumerated and one of each is
# mutated. Every mutation is applied to a COPY through monkeypatch; each test
# also asserts, against the import-time snapshot, that the shipped table is
# untouched.
# ---------------------------------------------------------------------------


def test_mutation_a_missing_place_to_look_is_caught(monkeypatch):
    """SHAPE 1 of 8 -- a row deleted from ``_WHERE_TO_LOOK``.

    This is what every one of the seven late actions looked like before the
    repair, and it is the shape ``writes.py``'s own comment promises this file
    catches: "fails on any performable action absent from this table".

    It also asserts what the deletion does to the SHIPPED reader --
    ``writes._where_to_look`` returns ``None`` under the mutation -- so the
    demonstration covers the code path and not merely the dictionary.
    """
    mutated = dict(_REAL_WHERE_TO_LOOK)
    del mutated["publish_post"]
    monkeypatch.setattr(writes, "_WHERE_TO_LOOK", mutated)

    assert "publish_post" in _REAL_WHERE_TO_LOOK, "the snapshot was mutated"
    assert writes._where_to_look("publish_post") is None

    with pytest.raises(AssertionError) as caught:
        check_every_performable_action_has_a_place_to_look(
            writes.PERFORMABLE, writes._WHERE_TO_LOOK
        )
    assert "publish_post" in str(caught.value)
    assert "_WHERE_TO_LOOK" in str(caught.value)


def test_mutation_a_blank_place_to_look_is_caught(monkeypatch):
    """SHAPE 2 of 8 -- a row that EXISTS and says nothing.

    Distinct from shape 1 and not covered by it: the key is present, so the
    membership half of the check passes. ``perform`` guards on truthiness, and
    "   " is truthy, so this is the mutation that ships him "Open  and look
    first."
    """
    mutated = dict(_REAL_WHERE_TO_LOOK)
    mutated["apply_job"] = "   "
    monkeypatch.setattr(writes, "_WHERE_TO_LOOK", mutated)

    assert _REAL_WHERE_TO_LOOK["apply_job"].strip(), "the snapshot was mutated"
    assert writes._where_to_look("apply_job") == "   "

    with pytest.raises(AssertionError) as caught:
        check_every_performable_action_has_a_place_to_look(
            writes.PERFORMABLE, writes._WHERE_TO_LOOK
        )
    assert "apply_job" in str(caught.value)
    assert "empty or whitespace" in str(caught.value)


def test_mutation_a_borrowed_verification_sentence_is_caught(monkeypatch):
    """SHAPE 3 of 8 -- THE ORIGINAL DEFECT, reproduced exactly.

    ``react_to_item`` is pointed at ``save_job``'s row, which is what the
    inherited ``else`` did to six actions. The row is present, non-empty, and
    beautifully written; the ONLY thing wrong with it is that it names
    LinkedIn's saved list on an action that read a post permalink.

    A verifiable action is chosen on purpose. Pointing ``publish_post`` at the
    save row would reproduce the live defect more literally but would trip TWO
    checks at once -- it also declares ``unverifiable`` -- and a mutation that
    fires two checks demonstrates neither cleanly. So this asserts, in the same
    test, that the exclusivity check STILL PASSES under this mutation: the
    trespass check is the only thing standing between a borrowed row and a
    receipt.
    """
    mutated = dict(_REAL_VERIFIED_FROM)
    mutated["react_to_item"] = _REAL_VERIFIED_FROM["save_job"]
    monkeypatch.setattr(writes, "_VERIFIED_FROM", mutated)

    assert (
        "saved list" not in _REAL_VERIFIED_FROM["react_to_item"]
    ), "the snapshot was mutated"

    check_every_performable_action_verifies_or_declares_it_cannot(
        writes.PERFORMABLE,
        writes._VERIFIED_FROM,
        declares_unverifiable_map(writes.PERFORMABLE),
    )

    with pytest.raises(AssertionError) as caught:
        check_no_action_names_another_actions_phrase(
            writes._VERIFIED_FROM, _VERIFIED_FROM_OWNERS, "_VERIFIED_FROM"
        )
    message = str(caught.value)
    assert "react_to_item" in message
    assert "saved list" in message


def test_mutation_an_action_with_neither_a_row_nor_a_declaration_is_caught(
    monkeypatch,
):
    """SHAPE 4 of 8 -- performable, no ``_VERIFIED_FROM`` row, no declaration.

    ``publish_post``'s spec is rebuilt with ``unverifiable=None`` and swapped
    into a COPY of ``SANCTIONED_WRITES``, so the shipped
    ``writes.spec_for_action`` resolves the mutated spec exactly as the server
    would. The action keeps its (absent) row, so it now has neither -- the
    state in which its receipt prints the NOT RECORDED fallback.
    """
    real_spec = writes.spec_for_action("publish_post")
    assert real_spec.unverifiable is not None

    stripped = dataclasses.replace(real_spec, unverifiable=None)
    mutated_specs = dict(writes.SANCTIONED_WRITES)
    mutated_specs["linkedin_publish_post"] = stripped
    monkeypatch.setattr(writes, "SANCTIONED_WRITES", mutated_specs)

    assert writes.spec_for_action("publish_post").unverifiable is None
    assert "publish_post" not in writes._VERIFIED_FROM

    with pytest.raises(AssertionError) as caught:
        check_every_performable_action_verifies_or_declares_it_cannot(
            writes.PERFORMABLE,
            writes._VERIFIED_FROM,
            declares_unverifiable_map(writes.PERFORMABLE),
        )
    message = str(caught.value)
    assert "publish_post" in message
    assert "NO row" in message


def test_mutation_an_action_with_both_a_row_and_a_declaration_is_caught(
    monkeypatch,
):
    """SHAPE 5 of 8 -- the other direction of the exclusivity rule.

    ``publish_post`` keeps its ``Unverifiable`` and GAINS a row. Nothing prints
    that row today, which is exactly why it is dangerous: it is unreachable
    text asserting a confirming surface for the one action that declares none
    can exist, sitting one branch edit away from being printed.
    """
    mutated = dict(_REAL_VERIFIED_FROM)
    mutated["publish_post"] = "your profile's activity rail, re-read."
    monkeypatch.setattr(writes, "_VERIFIED_FROM", mutated)

    assert "publish_post" not in _REAL_VERIFIED_FROM, "the snapshot was mutated"
    assert writes.spec_for_action("publish_post").unverifiable is not None

    with pytest.raises(AssertionError) as caught:
        check_every_performable_action_verifies_or_declares_it_cannot(
            writes.PERFORMABLE,
            writes._VERIFIED_FROM,
            declares_unverifiable_map(writes.PERFORMABLE),
        )
    message = str(caught.value)
    assert "publish_post" in message
    assert "BOTH" in message


def test_mutation_a_place_borrowed_verbatim_is_caught(monkeypatch):
    """SHAPE 6 of 8 -- an identical ``_WHERE_TO_LOOK`` value on a third action.

    This is the ten-of-eleven collision in miniature: ``publish_post`` is given
    the save pair's exact string, making a group of three where only the pair
    is sanctioned. The group is compared for EQUALITY, which is what makes the
    third member fail rather than pass as "a sanctioned pair plus one".
    """
    mutated = dict(_REAL_WHERE_TO_LOOK)
    mutated["publish_post"] = _REAL_WHERE_TO_LOOK["save_job"]
    monkeypatch.setattr(writes, "_WHERE_TO_LOOK", mutated)

    assert (
        _REAL_WHERE_TO_LOOK["publish_post"] != _REAL_WHERE_TO_LOOK["save_job"]
    ), "the snapshot was mutated"

    with pytest.raises(AssertionError) as caught:
        check_no_two_actions_share_a_place_by_accident(
            writes._WHERE_TO_LOOK, _LEGITIMATE_SHARED_PLACES
        )
    message = str(caught.value)
    assert "publish_post" in message
    assert "save_job" in message


def test_mutation_a_place_borrowed_as_a_substring_is_caught(monkeypatch):
    """SHAPE 7 of 8 -- the borrow that exact-value grouping CANNOT see.

    ``publish_post`` is given "open your saved jobs first", which is a distinct
    string, so every value in the table is still unique and shape 6's check
    passes. The phrase check fires. Both facts are asserted here, because the
    point of this mutation is that the two ``_WHERE_TO_LOOK`` checks are NOT
    redundant -- dropping either one leaves a live hole.
    """
    mutated = dict(_REAL_WHERE_TO_LOOK)
    mutated["publish_post"] = "open your saved jobs first"
    monkeypatch.setattr(writes, "_WHERE_TO_LOOK", mutated)

    assert "saved jobs" not in _REAL_WHERE_TO_LOOK["publish_post"]

    check_no_two_actions_share_a_place_by_accident(
        writes._WHERE_TO_LOOK, _LEGITIMATE_SHARED_PLACES
    )

    with pytest.raises(AssertionError) as caught:
        check_no_action_names_another_actions_phrase(
            writes._WHERE_TO_LOOK, _WHERE_TO_LOOK_OWNERS, "_WHERE_TO_LOOK"
        )
    message = str(caught.value)
    assert "publish_post" in message
    assert "saved jobs" in message


def test_mutation_a_twelfth_action_with_no_rows_is_caught(monkeypatch):
    """SHAPE 8 of 8 -- the action added to ``PERFORMABLE`` and nowhere else.

    THE SHAPE THAT PRODUCED THE WHOLE DEFECT. Seven actions arrived this way
    between August and September, each inheriting somebody else's else. The
    mutation adds a twelfth to the frozenset and touches no table, which is the
    exact edit those seven were.

    ``PERFORMABLE`` is mutated rather than a table, so this fires on the
    iteration itself: it is the one check in this file that could not be
    satisfied by a hand-kept list of actions.
    """
    mutated = frozenset(writes.PERFORMABLE | {_SYNTHETIC_ACTION})
    monkeypatch.setattr(writes, "PERFORMABLE", mutated)

    assert _SYNTHETIC_ACTION not in _REAL_WHERE_TO_LOOK

    with pytest.raises(AssertionError) as caught:
        check_every_performable_action_has_a_place_to_look(
            writes.PERFORMABLE, writes._WHERE_TO_LOOK
        )
    assert _SYNTHETIC_ACTION in str(caught.value)


# ---------------------------------------------------------------------------
# Part 4 -- the unreachable fallback, made reachable
# ---------------------------------------------------------------------------


def test_the_not_recorded_fallback_says_so_and_claims_nothing():
    """The default nobody reaches, read anyway -- with a synthetic action.

    PART 1 ASSERTS THIS SENTENCE IS UNREACHABLE through any shipped action:
    every performable action either has a ``_VERIFIED_FROM`` row or declares
    ``unverifiable`` and never reaches the lookup. Under the same standing rule
    that produced Part 3, an unreachable string still has to be READ, because
    the sentence sitting there is what a future twelfth action will print on
    the day somebody adds it -- and the sentence that USED to sit there, the
    save pair's inherited else, is the entire defect this file is about.

    WHAT IS ASSERTED, against the literal read out of ``perform``'s AST:

    * it says NOT RECORDED, so the gap reads as a gap in the package rather
      than as a finding about the evidence;
    * it does not CLAIM a different surface. The phrase "a different surface"
      does occur, exactly once, inside the clause "Do not read this as 'a
      different surface'" -- a negation naming the false sentence in order to
      forbid it. Removing that clause must leave the phrase gone entirely,
      which is the difference between disclaiming a claim and making one;
    * it is nobody's real row, so a receipt carrying it cannot be mistaken for
      a receipt carrying evidence.

    THE LOOKUP IS EXERCISED, not just the string: the shipped
    ``_VERIFIED_FROM`` is queried with an action name no spec has, and the
    fallback is what comes back. It does not drive ``perform`` end to end --
    that would need a synthetic spec, a grant and a navigator, and the thing
    under test is which string the lookup yields.

    ``writes._where_to_look`` is asked the same question in the same breath:
    its documented contract is to return ``None`` rather than a default, and
    Part 1 makes that branch unreachable too.
    """
    fallback = fallback_surface_sentence()

    assert "NOT RECORDED" in fallback

    negation = "Do not read this as 'a different surface'"
    assert negation in fallback, (
        "the fallback no longer disclaims the inherited sentence. That clause "
        "is what stops this string being read as the claim six actions used "
        "to print."
    )
    remainder = fallback.replace(negation, "")
    assert "a different surface" not in remainder.lower(), (
        "the fallback names 'a different surface' outside the clause that "
        "forbids it, so it can be read as a claim: %r" % remainder
    )

    assert fallback not in _REAL_VERIFIED_FROM.values()

    assert _SYNTHETIC_ACTION not in writes.PERFORMABLE
    assert _SYNTHETIC_ACTION not in writes._VERIFIED_FROM
    assert writes._VERIFIED_FROM.get(_SYNTHETIC_ACTION, fallback) == fallback
    assert writes._where_to_look(_SYNTHETIC_ACTION) is None
