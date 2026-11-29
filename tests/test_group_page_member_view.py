"""The group page's POSITIVE BRANCH, keyed on the member view (lane build32, census N 175).

``N 175`` is "reach a private unlisted group through a direct link or an
invitation". ``linkedin_group_page``'s positive branch, ``feed_drawn``, is keyed
on ``/feed/update/`` anchors, and no group page draws that route: fired
2026-09-21 on three groups this account belongs to, it read ``ambiguous`` on
all three. The tracked captures draw a different structure, a link to the
group's OWN member list, ``/groups/<id>/members/``:

    tests/fixtures/live2/group_home.html          a group he belongs to       1
    tests/fixtures/live11/group_member.html       a group he belongs to       1
    tests/fixtures/live11/group_candidate_a.html  a group he does not belong  0

THE SKELETONS WRITE THE GROUP'S ID AS ``x``, so a reader keyed on the id reads
zero on them whatever it does. Each test therefore PLANTS the id first, by an
asserted edit, and shows the count follows the plant.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from linkedin_server import group_page
from tests.plantedpage import PLANT
from tests.test_group_members import readings
from tests.test_member_rosters import GROUP_ID

REPO = Path(__file__).resolve().parent.parent
FIXTURES = REPO / "tests" / "fixtures"
MEMBER_GROUPS = (FIXTURES / "live2" / "group_home.html", FIXTURES / "live11" / "group_member.html")
NOT_A_MEMBER = FIXTURES / "live11" / "group_candidate_a.html"
SKELETON_LINK = 'href="/groups/x/members/"'


def plant(markup: str, old: str, new: str, count: int) -> str:
    """An ASSERTED edit: ``old`` must occur exactly ``count`` times."""
    assert markup.count(old) == count, (old, markup.count(old), count)
    return markup.replace(old, new)


def planted(path: Path, digits: str = GROUP_ID) -> str:
    return plant(path.read_text(encoding="utf-8"), SKELETON_LINK,
                 'href="/groups/%s/members/"' % digits, count=1)


def anchors(href: str) -> str:
    return '<html><body><a href="%s">m</a></body></html>' % href


# ---------------------------------------------------------------------------
# 1. The count, on the three tracked captures
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("path", MEMBER_GROUPS, ids=lambda p: p.name)
def test_a_group_he_belongs_to_draws_its_member_view_once_the_id_is_planted(path):
    assert group_page.member_view_links(path.read_text(encoding="utf-8"), GROUP_ID) == 0
    assert group_page.member_view_links(planted(path), GROUP_ID) == 1


def test_the_group_he_does_not_belong_to_draws_no_member_view():
    html = NOT_A_MEMBER.read_text(encoding="utf-8")
    assert "/members/" not in html
    assert group_page.member_view_links(html, GROUP_ID) == 0


@pytest.mark.parametrize("path", MEMBER_GROUPS, ids=lambda p: p.name)
def test_another_groups_member_list_is_not_this_groups_member_view(path):
    assert group_page.member_view_links(planted(path, "87654321"), GROUP_ID) == 0


@pytest.mark.parametrize("identifier", ["x", "", None, "1234-5678", "12345678 ", PLANT])
def test_an_identifier_that_is_not_digits_counts_nothing(identifier):
    """The skeleton itself draws ``/groups/x/members/``: a caller's ``x`` must
    not match it, so only a bounded run of the ten ASCII digits is compared."""
    html = MEMBER_GROUPS[0].read_text(encoding="utf-8")
    assert group_page.member_view_links(html, identifier) == 0


@pytest.mark.parametrize(
    "href, expected",
    [
        ("/groups/%s/members/" % GROUP_ID, 1),
        ("/groups/%s/members" % GROUP_ID, 1),
        ("https://www.linkedin.com/groups/%s/members/" % GROUP_ID, 1),
        ("/groups/%s/members/?trk=x" % GROUP_ID, 1),
        ("/groups/%s/members-extra/" % GROUP_ID, 0),
        ("/groups/%s/members/requests/" % GROUP_ID, 0),
        ("/x/groups/%s/members/" % GROUP_ID, 0),
        ("/groups/%s1/members/" % GROUP_ID, 0),
        ("/groups/%s/../%s/members/" % (GROUP_ID, GROUP_ID), 0),
        ("/groups/%s/%%6Dembers/" % GROUP_ID, 0),
        ("https://example.invalid/groups/%s/members/" % GROUP_ID, 0),
        # A relative path with no leading slash resolves under the page's own
        # path, so it is not this group's member list.
        ("groups/%s/members/" % GROUP_ID, 0),
        ("//www.linkedin.com/groups/%s/members/" % GROUP_ID, 0),
        ("#", 0),
        ("", 0),
    ],
)
def test_the_path_is_matched_by_whole_segments_never_by_containment(href, expected):
    assert group_page.member_view_links(anchors(href), GROUP_ID) == expected


def test_the_count_never_raises_and_is_an_int():
    for html in (None, 7, "", "<a href=", PLANT, "<a href='/groups/%s/members/'>" % GROUP_ID):
        value = group_page.member_view_links(html, GROUP_ID)
        assert isinstance(value, int) and value >= 0


# ---------------------------------------------------------------------------
# 2. The verdict
# ---------------------------------------------------------------------------

DREW = {"anchors_seen": 122, "feed_update_anchors": 0, "member_profile_anchors": 21}


def test_a_member_view_is_a_reach():
    out = group_page.reachability(DREW, True, 1)
    assert out["state"] == "member_view"
    assert out["reached"] is True
    assert "1 link(s) to this group's own member list" in out["why"]


def test_no_member_view_stays_ambiguous():
    out = group_page.reachability(DREW, True, 0)
    assert out["state"] == "ambiguous" and out["reached"] is None


def test_a_redirect_off_the_group_refuses_a_member_view_too():
    assert group_page.reachability(DREW, False, 1)["state"] == "off_group"


def test_a_blank_page_is_the_reader_whatever_the_count_says():
    assert group_page.reachability({"anchors_seen": 0}, True, 1)["state"] == "reader_blind"


def test_a_feed_that_drew_still_reads_first():
    reading = dict(DREW, feed_update_anchors=3)
    assert group_page.reachability(reading, True, 1)["state"] == "feed_drawn"


@pytest.mark.parametrize("member_view", [PLANT, -4, [1], {"a": 1}, None, 2.5, True])
def test_an_adversarial_count_neither_raises_nor_travels(member_view):
    out = group_page.reachability(DREW, True, member_view)
    assert out["state"] in group_page.emitted_alphabet()
    assert PLANT not in repr(out)


def test_the_member_view_is_in_the_closed_alphabet_and_publishes_the_link():
    assert "member_view" in group_page.REACH_STATES
    assert group_page.REACH_STATES[:4] == ("reader_blind", "off_group", "feed_drawn", "ambiguous"), (
        "appended, so every index a reading was ever taken at keeps its literal")
    assert "member_view" in group_page.LINK_REACH_STATES
    assert group_page.group_link(GROUP_ID, True, "member_view") == (
        "https://www.linkedin.com/groups/%s/" % GROUP_ID)


# ---------------------------------------------------------------------------
# 3. At the tool, in a real engine over the group-home capture
# ---------------------------------------------------------------------------


def test_the_tool_reads_a_member_view_on_the_planted_capture():
    envelope = readings()["page_member_view"]
    assert envelope["ok"] is True and envelope["landed_on_the_same_group"] is True
    assert envelope["member_view_links"] == 1
    assert envelope["reach"]["state"] == "member_view"
    assert envelope["reach"]["reached"] is True
    assert envelope["group_link"] == "https://www.linkedin.com/groups/%s/" % GROUP_ID
    assert envelope["_gotos"] == [envelope["group_link"]], "one navigation, nothing pressed"


def test_the_tool_on_the_unplanted_capture_stays_ambiguous():
    envelope = readings()["page_same"]
    assert envelope["member_view_links"] == 0
    assert envelope["reach"]["state"] == "ambiguous"
