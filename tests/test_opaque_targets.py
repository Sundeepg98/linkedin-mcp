"""An opaque target may become performable only if something constrains it.

``writes._opaque_target`` DECLINES TO VALIDATE, deliberately and honestly: a
feed item is addressed by a urn and a member by a needle, and this server has
never read either unshaped -- ``linkedin_surface_census`` substitutes ``<urn>``
and ``<member>`` out before anything is counted, so a census cannot publish an
identifier. A normaliser enforcing ``urn:li:activity:<digits>`` would be
asserting a shape nobody has measured, which is what this package refuses to
do with a selector.

THAT WAS SAFE ONLY WHILE NO OPAQUE-KIND ACTION COULD ACT, and the docstring
said so: *"Both actions that use this hold no url_template, so mint refuses
them a grant at ISSUE... If either is ever made performable, THIS FUNCTION IS
THE FIRST THING THAT MUST CHANGE."*

``react_to_item`` became performable on 2026-09-01 and that guarantee stopped
being true the same day. **The function did not have to change**, and the old
warning aimed at the wrong place: the protection is not validation on the way
IN, it is :data:`writes.WriteSpec.url_pattern` on the way OUT, enforced by
``assert_write_url``, which rebuilds the url from the grant and refuses it
unless the whole string matches an anchored pattern. That is strictly stronger
than validating on arrival, because it also catches a target that changed
between the two.

SO THE WARNING BECOMES A CHECK, which is the point of this file. Every
performable action with an opaque target kind must satisfy ONE of two things:

  * its ``url_template`` interpolates ``{target}``, and its ``url_pattern``
    REJECTS a target that is not the measured shape -- proven here by building
    a url from garbage and asserting the pattern refuses it; or
  * its ``url_template`` never interpolates the target at all, so the target
    cannot reach a navigation. ``send_invitation`` WAS this case until
    2026-09-27: its target was a NEEDLE, which had no shape to enforce, and
    its aiming was ``aim_invitation`` refusing anything but exactly one match.
    It left the opaque kinds that day (lane L5): its target is the person's
    profile LINK, parsed by ``named_profile.profile_segment``, and it still
    never reaches a navigation -- the action lands on his own profile.

A prose warning nobody re-reads is how this became stale in the first place.
"""

import dataclasses
import re

import pytest

from linkedin_server import writes

#: Targets a caller could plausibly send that must never reach a navigation.
#: Not exotic: a slug, a path fragment, a full url, and a traversal attempt.
GARBAGE_TARGETS = [
    "not-a-urn",
    "12345",
    "../../../etc/passwd",
    "https://evil.example.com/",
    "urn:li:activity:111/../../feed",
    "urn:li:activity:abc",
]

#: COMPOSITE KINDS WHOSE SUBJECT IS AN OPAQUE ITEM (the cold boundary review's F8, lane
#: deletes33, 2026-11-30). Their subject half is what reaches a url, through
#: ``writes.url_target_of``, and it is exactly as opaque as an ``item_urn``. The rule selected
#: ``_OPAQUE_TARGET_KINDS`` alone, so ``comment_on_item`` was constrained only by its own
#: pattern with nothing here checking it, and nothing would check ``set_comment_deleted``'s
#: pattern the day it gains an address.
_ITEM_SUBJECT_KINDS = frozenset(
    kind for kind, parts in writes._COMPOSITE_TARGET_KINDS.items() if parts[0] == "item"
)

#: A well-formed second half for each composite kind, so only the SUBJECT is garbage.
_SECOND_HALF = {"text": "a synthetic comment", "comment": "urn:li:comment:(ugcPost:12345,67891)"}

_OPAQUE_PERFORMABLE = sorted(
    action
    for action in writes.PERFORMABLE
    if writes.spec_for_action(action).target_kind in writes._OPAQUE_TARGET_KINDS | _ITEM_SUBJECT_KINDS
)


def _url_from(spec, subject: str) -> str:
    """The url ``spec`` builds when its opaque item is ``subject``: through
    ``url_target_of`` for a composite, as ``perform`` builds it."""
    if spec.target_kind in _ITEM_SUBJECT_KINDS:
        second = writes._COMPOSITE_TARGET_KINDS[spec.target_kind][1]
        canonical = subject + writes.TARGET_JOIN + _SECOND_HALF[second]
        return spec.url_template.format(target=writes.url_target_of(spec, canonical))
    return spec.url_template.format(target=subject)


def _admitted_garbage(spec) -> list[str]:
    """Every garbage target whose url the spec's own pattern ACCEPTS (route one), or
    that reaches a url at all (route two). Empty is compliant."""
    if "{target}" not in spec.url_template:
        return [garbage for garbage in GARBAGE_TARGETS if garbage in _url_from(spec, garbage)]
    return [garbage for garbage in GARBAGE_TARGETS
            if spec.url_pattern is None or spec.url_pattern.match(_url_from(spec, garbage))]


def test_there_is_something_to_check():
    """A parametrized loop over an empty set passes silently.

    If every opaque-kind action stopped being performable this file would go
    green while checking nothing, and the next one to arrive would meet no
    rule at all.
    """
    assert _OPAQUE_PERFORMABLE, (
        "no performable action has an opaque target kind -- if that is "
        "genuinely true this file is dormant, and the assertion is here so "
        "that it is dormant LOUDLY rather than passing as coverage"
    )


@pytest.mark.parametrize("action", _OPAQUE_PERFORMABLE)
def test_an_opaque_target_is_constrained_before_it_can_reach_a_url(action):
    """One of the two protections must hold, and which one is reported."""
    spec = writes.spec_for_action(action)
    assert spec.url_template is not None, action

    # (A ``member`` branch stood here until 2026-09-27: a NEEDLE had no shape
    # to enforce, so it was asserted never to reach a url at all. The kind
    # left with the needle; the invitation's link is held to the same rule in
    # ``tests/test_an_invitation_is_aimed_by_a_link.py``.)

    if "{target}" not in spec.url_template:
        # ROUTE TWO: the target never reaches a navigation. Assert that
        # positively rather than treating it as the absence of route one --
        # a template that silently stopped interpolating would otherwise look
        # like compliance.
        for garbage in GARBAGE_TARGETS:
            built = spec.url_template.format(target=garbage)
            assert garbage not in built, (action, garbage)
        # AND THE CONSTANT URL MUST STILL MATCH ITS OWN PATTERN. Route two
        # skips the garbage-rejection check, which left nothing here asserting
        # the pattern is usable at all -- a pattern of ``^$`` would have
        # passed while making the action permanently unable to build a url.
        # FOUND BY MUTATION.
        assert spec.url_pattern is not None, action
        assert spec.url_pattern.match(spec.url_template), (
            "%s cannot match its own constant url against its own pattern, so "
            "assert_write_url would refuse every call it ever makes."
            % action
        )
        return

    # ROUTE ONE: the pattern must actually refuse what the normaliser accepts.
    assert spec.url_pattern is not None, action
    admitted = _admitted_garbage(spec)
    assert not admitted, (
        "%s builds a url from garbage targets %r and its own url_pattern "
        "ACCEPTS them. _opaque_target declines to validate on the way in, "
        "so this pattern is the only thing between a caller's string and "
        "a navigation." % (action, admitted)
    )


@pytest.mark.parametrize("action", _OPAQUE_PERFORMABLE)
def test_the_constraint_still_admits_a_real_target(action):
    """The other half: a rule that refuses everything protects nothing.

    A pattern of ``^$`` would pass the test above and make the action
    unusable, which is a different failure and an invisible one -- nobody
    reports a write that silently never works.
    """
    spec = writes.spec_for_action(action)
    if "{target}" not in spec.url_template:
        # NOT A SKIP, for the reason the sibling file records: a greyed-out
        # line reads like a pass. Route two has the same "still usable" claim
        # in a different shape -- the CONSTANT url must match its own
        # pattern, or assert_write_url refuses every call this action could
        # ever make. Asserted rather than skipped, so both routes leave a
        # green line that means something.
        assert spec.url_pattern.match(spec.url_template), (
            action,
            spec.url_template,
        )
        return
    # BUILT RATHER THAN WRITTEN OUT. It must have the measured SHAPE, and
    # test_no_committed_identity greps tracked SOURCE for urn-shaped
    # literals -- it caught the real one here, correctly, on a public repo
    # under his real name. Constructing it keeps the shape and puts no
    # urn literal in the file.
    real = "urn:li:" + "activity:" + ("1234567890" * 2)[:19]
    built = _url_from(spec, real)
    assert spec.url_pattern.match(built), (action, built)


def test_the_rule_reaches_every_item_subject_composite_that_performs():
    """F8: the selection holds every performable action whose item is opaque, a
    composite's subject included -- ``comment_on_item`` among them today."""
    assert _ITEM_SUBJECT_KINDS >= {"item_and_text", "item_and_comment"}, _ITEM_SUBJECT_KINDS
    assert "comment_on_item" in _OPAQUE_PERFORMABLE
    for action in writes.PERFORMABLE:
        if writes.spec_for_action(action).target_kind in _ITEM_SUBJECT_KINDS:
            assert action in _OPAQUE_PERFORMABLE, action


def _armed_comment_delete(pattern: str):
    """``set_comment_deleted`` as it will be the day it gains an address: the
    item's permalink, with ``pattern`` as its url_pattern. Never registered."""
    spec = writes.spec_for_action("set_comment_deleted")
    return dataclasses.replace(
        spec, url_template="https://www.linkedin.com/feed/update/{target}/",
        url_pattern=re.compile(pattern))


def test_the_rule_will_check_the_comment_delete_when_it_gains_an_address():
    """SHOWN FAILING on a planted hole. Armed with a strict pattern, the comment
    delete admits no garbage; armed with a permissive one, the rule names it --
    where the selection before F8 never looked at an item-subject composite."""
    strict = _armed_comment_delete(r"^https://www\.linkedin\.com/feed/update/urn:li:activity:[0-9]{6,25}/$")
    assert _admitted_garbage(strict) == []
    assert strict.url_pattern.match(_url_from(strict, "urn:li:" + "activity:" + "1234567"))
    loose = _armed_comment_delete(r"^https://www\.linkedin\.com/feed/update/.+/$")
    assert _admitted_garbage(loose), "a permissive pattern must be caught"


def test_a_planted_hole_in_the_comment_writes_pattern_is_caught():
    """SHOWN FAILING on today's performable composite: ``comment_on_item`` with a
    permissive pattern admits garbage, and the rule says so."""
    spec = writes.spec_for_action("comment_on_item")
    assert _admitted_garbage(spec) == []
    holed = dataclasses.replace(spec, url_pattern=re.compile(r"^https://www\.linkedin\.com/.*$"))
    assert _admitted_garbage(holed)


def test_the_opaque_docstring_records_the_guarantee_it_lost():
    """The correction must stay recorded, so nobody reinstates the warning.

    A PROSE PIN, and a weak instrument -- which is exactly why the two
    executable tests above exist. This guards one thing only: that the
    docstring still says the old guarantee STOPPED BEING TRUE and still names
    where the protection actually lives. The old sentence is quoted inside the
    correction on purpose, so asserting its absence would be wrong.
    """
    doc = (writes._opaque_target.__doc__ or "").upper()
    assert "DECLINES TO VALIDATE" in doc
    assert "URL_PATTERN" in doc
    assert "STOPPED BEING TRUE" in doc
    assert "ASSERT_WRITE_URL" in doc
