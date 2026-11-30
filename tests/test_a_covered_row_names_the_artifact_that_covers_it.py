"""A COVERED census row goes RED when the artifact that covers it leaves.

THE SIBLING OF ``test_a_retired_row_rests_on_a_live_assertion.py``, and the
other half of the same law. That file binds an EXCLUDED-RULED row to the rule
that excluded it. This one binds a COVERED row to the CODE that covers it.

## THE DISEASE THIS TREATS, measured twice in one morning

Two rows in this census read GAP while the code that provides them was already
shipped and tested:

* ``J 10`` -- ``linkedin_server/jobfilter.py`` says in its OWN FIRST PARAGRAPH
  that both halves of its blocker are built *"and the row is still GAP, because
  nothing joined them"*.
* ``K10`` -- read ``no tool, no reason`` while ``dom.py`` had been setting
  ``verified_job`` and ``server.py`` passing it to a tool.

Banking them fixes the count once. **It does not stop the reverse defect**, which
is a row left claiming coverage after somebody deletes the reader. A census that
can drift in one direction can drift in the other, and only the first direction
has ever been looked for here.

## WHY THE ``K10`` CASE NEEDED AN ASSERTION AND NOT A NOTE

``dom.read_job_insight_panels`` returns a dict containing ``verified_job``.
``server.py`` assigns **the whole dict** to ``linkedin_job_detail``'s
``insights``. So the field reaches a caller -- and

    grep -n "verified_job" linkedin_server/server.py

**RETURNS NOTHING**, because a field that travels inside a dict is invisible to
a search for its name. That grep was run during the wave that banked the row and
read, for a minute, as a refutation.

**A PASSTHROUGH IS EXACTLY THE COUPLING A HUMAN CHECK CANNOT SEE**, which makes
it the one most worth asserting: the two ends can be separated by an edit at
either end and nothing in between would notice.

## WHAT IS DELIBERATELY NOT ASSERTED

* **Not that the row's state is CORRECT.** No test can judge that.
* **Not that the capability WORKS.** This file asserts the artifact EXISTS,
  never that it ran. **AMENDED 2026-09-20 AND THE AMENDMENT IS THE POINT:**
  this paragraph used to say the pinned rows are COVERED-UNFIRED *"precisely
  because nothing has seen them return a payload live"*. All three have since
  been fired live and now read COVERED-PROVEN. The sentence was true when it
  was written and became false without anything editing it -- so it is
  corrected here rather than left to describe a world that moved. What this
  file checks is unchanged: it reads the state cell and compares it to a pin,
  and the EVIDENCE for the promotion lives in the census row and in
  ``_audit/2026-09-20-the-unfired-twentyseven.md``, not here.
* **Not that every COVERED row is listed here.** The table holds rows whose
  coverage this repository has written down against a named artifact.

SHOWN FAILING before admission, each against a COPY or a monkeypatch so no
contended file was edited. Recorded in ``_audit/2026-09-19-read-tail.md``.
"""

from __future__ import annotations

import ast
import pathlib
import re

import pytest

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_PKG = _ROOT / "linkedin_server"
_CENSUS = _ROOT / "_audit" / "_census"

#: A census row in any slice: ``| 10 | ...`` or ``| K10 | ...``.
_ROW = re.compile(r"^\|\s*([A-Za-z]{0,2}\s?\d+[a-z]?)\s*\|[^|]*\|(?:[^|]*\|)?\s*\*{0,2}([A-Z-]+)\*{0,2}\s*\|")

#: (slice file, row id) -> (required state, why in one line).
COVERED_ROWS: dict[tuple[str, str], tuple[str, str]] = {
    # ALL THREE MOVED UNFIRED -> PROVEN ON 2026-09-20, and the pin is updated
    # DELIBERATELY rather than relaxed. This guard caught the upgrade on the
    # same run that banked it, which is the guard working in the direction
    # nobody designed it for: it was written to catch a banked row silently
    # reverting to GAP, and it also catches a row being promoted without
    # anybody saying so. A pin that only notices downgrades would have let an
    # unannounced upgrade through, and those are the ones that inflate a count.
    #: J 10, J 151 AND J 18 RETURNED TO GAP AT INTEGRATION 6, 2026-11-26, by RETIRED-ROUTE-ROWS-RETURN-ON-CAPTURE
    #: (live session 12, load 3: the classic search redirected to the AI
    #: route). Each pin is MOVED to GAP rather than removed, this table's own
    #: rule: a later wave that re-proves one on the AI route must say so here.
    ("jobs.md", "10"): (
        "GAP",
        "returned to GAP 2026-11-26 (the classic page retired); before that, "
        "the company filter, FIRED 2026-09-20: an id resolved off a real "
        "posting, fed back to the search tool, filtered vs unfiltered "
        "overlapping in only 1 of 7 against a drift floor of 2",
    ),
    ("profile.md", "K10"): (
        "COVERED-PROVEN",
        "the job-posting verification badge, FIRED 2026-09-20 over 11 live "
        "postings: true on 5 and false on 6, so the reader discriminates "
        "rather than defaulting",
    ),
    ("jobs.md", "151"): (
        "GAP",
        "returned to GAP 2026-11-26 (the classic page retired); before that, "
        "multi-location search, FIRED 2026-09-20: 2 searches, 12 rows, 12 "
        "distinct ids, all carrying found_in, attributed to 2 places",
    ),
    # THE FIRST NETWORK ROWS ON THIS TABLE, 2026-09-21, and the first three
    # pinned at UNFIRED rather than PROVEN. That is the state they belong in
    # and pinning it is the point: the wave that built them was forbidden the
    # browser, so nothing has seen either tool return a payload live. This
    # guard was written to catch a banked row reverting to GAP and it also
    # catches an unannounced PROMOTION -- which is the direction that inflates
    # a count, and the one these three are most likely to drift in the moment
    # somebody fires them without writing it down.
    # AND ALL THREE MOVED ON 2026-09-21 -- DOWNWARD, which is the direction
    # the note above did NOT expect. They were fired for the first time and
    # every one of them came back unable to do the thing its row names, so
    # each is re-pinned at COVERED-CANNOT-DELIVER with what the firing
    # measured. **THE PIN IS UPDATED RATHER THAN REMOVED, DELIBERATELY.** The
    # failing message offers removal, and removal would disarm the guard on
    # exactly the three rows now most likely to drift: a later wave that
    # repairs the phrase set or the route table will be tempted to promote
    # them straight back to PROVEN, and an empty table notices nothing. A pin
    # that tracks a row down and then up is worth more than one that lets go
    # the moment the news is bad.
    #: `N 33` AND `N 175` MOVED AGAIN 2026-11-29 (lane rejudge29, on the
    #: orchestrator's rulings of 2026-11-28): `N 33` UP to COVERED-UNFIRED on a
    #: second built route, `J 108`'s People-tab reader, and `N 175` to GAP, its
    #: positive branch buildable over the tracked group skeletons
    #: (BUILDABLE-ROUTE-IS-GAP-NOT-CANNOT-DELIVER). The pins move with them, as
    #: this table asks, and are not removed.
    ("network.md", "33"): (
        "COVERED-UNFIRED",
        "connections at an organization, under D6 on "
        "linkedin_company_people_insights' 1st row (J 108's reader), never "
        "fired for this row; before that, the root reader FIRED 2026-09-21 against six Pages, "
        "count_read on 2 -- and both published 3 where the page says four, "
        "because the shipped phrase matches only the TAIL of LinkedIn's line "
        "and the digit run beside it counts the connections OTHER than the "
        "one named",
    ),
    ("network.md", "54"): (
        "COVERED-CANNOT-DELIVER",
        "connections subscribed to a Page: FIRED 2026-09-21, count_read on 6 "
        "of 6 with six distinct values -- and the phrase occurs 2 to 8 times "
        "per Page, once per recommended organisation, so the reader keeps one "
        "winner by container length and the number is not attributable to the "
        "Page that was opened",
    ),
    #: `N 175` MOVED UP 2026-11-29 (lane build32): its positive branch built,
    #: `member_view`, keyed on the group's own member-list link over the three
    #: tracked group captures. The pin moves with it and is not removed.
    #: `N 175` MOVED UP AGAIN 2026-11-30 (lane bank18): its first fire, the live
    #: lane's session 18, read member_view, the bar its queue line named. The
    #: pin moves with it and is not removed.
    ("network.md", "175"): (
        "COVERED-PROVEN",
        "the direct link to a group, FIRED 2026-11-30 in the live lane's session "
        "18 on a group he belongs to and reading member_view with "
        "member_view_links 1 (lane bank18); before that, its positive branch "
        "member_view keyed on "
        "the link to the group's own member list over the three tracked group "
        "captures (lane build32, 2026-11-29), never fired; before that, "
        "returned to GAP 2026-11-29 on a buildable positive branch, and before "
        "that, FIRED 2026-09-21 against three groups "
        "this account belongs to, ambiguous on all three -- feed_drawn is "
        "gated on the /feed/update/ route and a census of the captures finds "
        "that route zero times, so the positive branch cannot fire at all",
    ),
    # TWO JOBS ROWS, 2026-09-23 (lane L3), pinned at UNFIRED because the lane
    # that built them was offline -- the same reasoning, and the same trap in
    # the other direction, as the network rows above: an unannounced promotion
    # is what inflates a count.
    # BOTH MOVED UNFIRED -> PROVEN ON 2026-09-28 (the live lane's session 2),
    # each on lane L3's bank condition for it, and the pins move with them in
    # the same commit, as this table asks.
    ("jobs.md", "18"): (
        "GAP",
        "returned to GAP 2026-11-26 (its re-run half rode the retired classic "
        "page); before that, recent job searches, read off the jobs home by "
        "linkedin_recent_job_searches; FIRED 2026-09-28: 6 searches, every one "
        "with its keywords, the list's label seen, the page not redirected",
    ),
    ("jobs.md", "39"): (
        "COVERED-PROVEN",
        "job recommendations as posting ids: index 2 of "
        "linkedin_premium_job_collection; FIRED 2026-09-28 at that index: the "
        "list container seen and 24 ids",
    ),
    # PINNED AT UNFIRED, 2026-09-23, by lane L1 -- the state it belongs in,
    # for the reason the network rows above were first pinned there: the
    # wave that built it was offline, so nothing has seen the field return
    # live. It is a PASSTHROUGH, the K10 shape: `per_post` rides inside the
    # dict `linkedin_creator_analytics` returns whole, so a search of
    # server.py for the field name finds nothing. The chain is asserted
    # below. A fire that promotes or demotes it must move this pin in the
    # same commit.
    #
    # MOVED TO PROVEN 2026-09-23 22:14 by the live lane's session 1, on the
    # instruction above: fired once through the shipped tool, per_post
    # readable with 2 items, totals equal to the sums of their lists. The
    # evidence is in the census row and in
    # _audit/2026-09-23-live-lane-session-1.md Entry 2, not here.
    ("profile.md", "G6"): (
        "COVERED-PROVEN",
        "per-post impressions and engagements, read off the post-summary "
        "links /analytics/creator/content/ draws beside his featured items, "
        "by linkedin_creator_analytics's per_post field; fired live once "
        "and returned its documented shape",
    ),
    # THREE MESSAGING ROWS, 2026-10-10 (lane U), pinned at UNFIRED for the
    # reason the network and jobs rows above first were: the lane that built
    # them was offline, and an unannounced promotion is what inflates a count.
    # One tool covers all three, linkedin_send_attachment, each row aimed at
    # its own input on the session-8 composer capture
    # (tests/test_send_attachment.py). A fire that promotes or demotes any of
    # them moves its pin here in the same commit.
    ("messaging-and-content.md", "M14"): (
        "COVERED-UNFIRED",
        "a photo into a conversation he names, by linkedin_send_attachment, "
        "to the input declaring images; built behind the grant, never fired",
    ),
    ("messaging-and-content.md", "M15"): (
        "COVERED-UNFIRED",
        "a video into a conversation he names, by linkedin_send_attachment, "
        "to the input declaring images_and_documents; never fired",
    ),
    ("messaging-and-content.md", "M18"): (
        "COVERED-UNFIRED",
        "a document into a conversation he names, by linkedin_send_attachment, "
        "to the input declaring images_and_documents; one file per call; "
        "never fired",
    ),
    # THREE NETWORK ROWS, 2026-10-10 (lane B5, the groups build), pinned at
    # UNFIRED for the same reason: built offline over the live lane's
    # skeletons, and an unannounced promotion is what inflates a count. The
    # chain they rest on is asserted below (_GROUP_READER_CHAIN). A fire that
    # promotes or demotes any of them moves its pin here in the same commit.
    ("network.md", "165"): (
        "COVERED-UNFIRED",
        "one page of a group's member list as people records, by "
        "linkedin_group_members over group_roster.read_group_members; never "
        "fired",
    ),
    ("network.md", "177"): (
        "COVERED-UNFIRED",
        "the same read: each member's degree as LinkedIn draws it, the people "
        "he knows being the 1st-degree ones; never fired",
    ),
    ("network.md", "197"): (
        "COVERED-UNFIRED",
        "a group's link, by CALLER-COMPOSITION-UNDER-D6: "
        "linkedin_group_memberships for the id, linkedin_group_page's "
        "group_link when the landing is that group; never fired with the field",
    ),
}

#: ``module -> the names census rows N 165, N 177 and N 197 rest on`` (lane
#: B5). A row left claiming coverage after one of these is deleted is the
#: defect this file exists to catch.
_GROUP_READER_CHAIN: dict[str, tuple[str, ...]] = {
    "group_roster.py": ("read_group_members", "landed_on_the_members_page"),
    "member_rosters.py": ("compose",),
    "group_page.py": ("group_link", "landed_on_the_same_group", "group_page_url"),
    "server.py": ("linkedin_group_members", "linkedin_group_page"),
}


def test_the_group_reader_chain_behind_n165_n177_n197_is_whole() -> None:
    for module, names in _GROUP_READER_CHAIN.items():
        defined = _defined_names(_source(module))
        for name in names:
            assert name in defined, (
                f"{module} no longer defines {name}. Census rows N 165, N 177 "
                "and N 197 claim COVERED-UNFIRED against this chain."
            )


def test_control_the_group_chain_check_convicts_a_renamed_reader() -> None:
    """SHOWN FAILING on a mutated copy: one name extended per module."""
    for module, names in _GROUP_READER_CHAIN.items():
        source = _source(module)
        target = names[0]
        mutated = source.replace(f"def {target}(", f"def {target}_renamed(")
        assert mutated != source, (module, target)
        assert target not in _defined_names(mutated), (module, target)


def _states(slice_name: str) -> dict[str, str]:
    """Every row id in one census slice and the state cell it carries."""
    out: dict[str, str] = {}
    path = _CENSUS / slice_name
    for line in path.read_text(encoding="utf-8").splitlines():
        found = _ROW.match(line)
        if found is not None:
            out.setdefault(found.group(1).replace(" ", ""), found.group(2))
    return out


def _source(name: str) -> str:
    return (_PKG / name).read_text(encoding="utf-8")


def test_both_census_slices_are_readable_at_all() -> None:
    """The control. A guard that reads an empty corpus refuses nothing.

    EXTENDED 2026-09-21 TO network.md, because the table above now pins rows
    in it. A pin over a slice this control does not read would pass on a walk
    that had been broken into finding nothing, which is the exact ambiguity
    this function exists to remove.
    """
    jobs, profile = _states("jobs.md"), _states("profile.md")
    network = _states("network.md")
    assert len(jobs) >= 100, f"only {len(jobs)} rows parsed out of jobs.md"
    assert len(profile) >= 100, f"only {len(profile)} rows parsed out of profile.md"
    assert len(network) >= 100, f"only {len(network)} rows parsed out of network.md"
    assert "10" in jobs and "K10" in profile, "the two banked rows are not being read"
    assert {"33", "54", "175"} <= set(network), (
        "the three network rows banked 2026-09-21 are not being parsed out of "
        "network.md, so their pins above are asserting nothing"
    )


def _defined_names(source: str) -> set[str]:
    """Function names DEFINED in a source, as AST definitions.

    Matched as definitions rather than as substrings for the reason the
    multi-location chain below earned on its first mutation run: an old name
    that is a PREFIX of its replacement survives a substring check while every
    call site points at nothing.
    """
    return {
        node.name
        for node in ast.walk(ast.parse(source))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


#: ``module -> the names census rows 33, 54 and 175 rest on``. Kept as data so
#: the chain test and the control below drive the SAME predicate over the same
#: list -- a control that checks a hand-copied subset proves the copy.
_THREE_READER_CHAIN: dict[str, tuple[str, ...]] = {
    "company_root.py": (
        "read_company_root",
        "connection_counts",
        "phrases_shipped",
        "control_fixture",
    ),
    "group_page.py": (
        "read_group_page",
        "reachability",
        "group_page_url",
        "landed_on_the_same_group",
        # lane build32 (2026-11-29): `N 175`'s positive branch rests on it.
        "member_view_links",
    ),
    "dom.py": ("read_count_lines",),
    "server.py": ("linkedin_company_page_counts", "linkedin_group_page"),
}


def test_the_two_readers_behind_the_three_network_rows_are_still_whole() -> None:
    """``N 33``, ``N 54`` and ``N 175``: shaper -> reader -> tool.

    THE ROWS ARE COVERED ONLY IF EVERY LINK HOLDS. Each of the two chains ends
    at a registered tool, and the failure this asserts against is the one the
    file's docstring names in the other direction: a row left claiming
    coverage after somebody deletes the reader. Both of these modules are new,
    which makes them the likeliest in the package to be moved or folded into a
    neighbour by a later tidy-up.
    """
    for module, names in _THREE_READER_CHAIN.items():
        defined = _defined_names(_source(module))
        for name in names:
            assert name in defined, (
                f"{module} no longer defines {name}. Census rows 33, 54 and "
                "175 in network.md claim COVERED-UNFIRED against these two "
                "readers, and a chain with a link missing is a row claiming a "
                "capability nobody provides."
            )
    # THE SCRIPT IS PART OF THE CHAIN AND IT IS NOT A DEF, so it is asserted
    # separately rather than being left out because it did not fit the loop.
    assert "COUNT_LINES_JS" in _source("dom.py"), (
        "dom.COUNT_LINES_JS is gone; rows 33 and 54 rest on a reader whose "
        "in-page half no longer exists"
    )


def test_control_the_chain_check_convicts_a_renamed_reader() -> None:
    """SHOWN FAILING, against a MUTATED COPY so no tracked file is edited.

    A rename is the likeliest way one of these links breaks, and it is the
    shape a substring check cannot see when the old name is a prefix of the
    new one. This drives the SAME predicate the test above drives, over a copy
    of each module with one name extended.
    """
    for module, names in _THREE_READER_CHAIN.items():
        source = _source(module)
        target = names[0]
        mutated = source.replace(f"def {target}(", f"def {target}_renamed(")
        assert mutated != source, (module, target)
        assert target not in _defined_names(mutated), (
            f"the chain check cannot see {target} disappearing from {module}, "
            "so its green above certifies nothing"
        )


@pytest.mark.parametrize("key", sorted(COVERED_ROWS))
def test_the_row_still_claims_the_coverage_it_was_banked_with(key: tuple[str, str]) -> None:
    """A banked row silently reverting to GAP fails here, naming the row."""
    slice_name, row = key
    required, why = COVERED_ROWS[key]
    states = _states(slice_name)
    assert row in states, (
        f"census row {row} has left {slice_name}. It was banked as {required} "
        f"because {why}. Re-numbering is fine; vanishing is not."
    )
    assert states[row] == required, (
        f"census row {row} in {slice_name} reads {states[row]!r}, not "
        f"{required!r}. It was banked because {why}. If the coverage claim has "
        "been withdrawn, remove it from COVERED_ROWS here with the reason -- a "
        "row and a table that disagree is how a count starts lying."
    )


def test_the_company_filter_chain_is_still_whole() -> None:
    """``J 10``'s coverage: resolver -> verdict -> tool parameter -> query key.

    Asserted as a CHAIN rather than as four independent names, because the row
    is covered only if every link holds. Any one of them removed leaves a
    census row claiming a capability nobody provides.
    """
    shape_src, server_src, filter_src = (
        _source("shape.py"), _source("server.py"), _source("jobfilter.py")
    )
    assert "def company_id_from_insight_cards" in shape_src, (
        "shape.company_id_from_insight_cards is gone; census row J 10 claims "
        "COVERED and the resolver behind it no longer exists"
    )
    assert "company_id_from_insight_cards" in server_src, (
        "server.py no longer consumes the resolver; J 10's chain is broken at "
        "the verdict step"
    )
    assert "company_id" in server_src, "the tool parameter J 10 rests on is gone"
    assert 'COMPANY_FILTER_KEY = "f_C"' in filter_src, (
        "jobfilter.COMPANY_FILTER_KEY is no longer f_C; J 10 claims a company "
        "filter and the query key it is built from has changed"
    )


def test_the_multi_location_chain_is_still_whole() -> None:
    """``J 151``'s coverage, and the link that is NOT a name anyone would grep.

    The chain is plan -> merge -> tool -> url. Three of the four links are
    ordinary names. The fourth is the one worth asserting: the capability is
    only safe because EVERY location reaches a url through ONE function that
    takes ONE place, so the two spellings measured wrong on 2026-09-05 -- a
    comma-joined pair, and ``location`` appended twice -- are unreachable by
    construction rather than by care. A fan-out that grew a second url builder
    would break nothing a name check can see, and would break exactly that.

    ``tests/test_job_search_multiple_locations.py`` asserts the BEHAVIOUR
    against a driven page. This asserts the row's claim against the tree, which
    is the direction that survives somebody deleting the behaviour test.
    """
    server_src, filter_src = _source("server.py"), _source("jobfilter.py")

    # NAMES MATCHED AS AST DEFINITIONS, NOT AS SUBSTRINGS, and that is a
    # correction this guard earned on its first mutation run rather than a
    # style preference. Written as ``"def merge_location_reads" in filter_src``
    # it survived the function being RENAMED to
    # ``merge_location_reads_renamed`` -- the old name is a PREFIX of the new
    # one, so the substring was still there while ``server.py``'s call site
    # pointed at nothing. A rename is the likeliest way this link breaks and it
    # was the one shape the check could not see.
    defined = {
        node.name
        for node in ast.walk(ast.parse(filter_src))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    assert "locations_plan" in defined, (
        "jobfilter.locations_plan is gone; census row J 151 claims COVERED "
        "and the verdict that decides which places a call visits no longer "
        "exists"
    )
    assert "merge_location_reads" in defined, (
        "jobfilter.merge_location_reads is gone; J 151's chain is broken at "
        "the merge step and a fan-out would return only its last place"
    )
    assert "locations_plan(" in server_src, (
        "server.py no longer consults the plan; J 151's chain is broken "
        "between the tool and the verdict"
    )
    assert "locations: str" in server_src, (
        "the tool parameter J 151 rests on is gone"
    )

    # THE URL FUNNEL. One builder, and the location it appends is the argument
    # it was given -- not a list, not a join.
    tree = ast.parse(server_src)
    builders = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "_search_url"
    ]
    assert len(builders) == 1, (
        "expected exactly one _search_url; found %d. Every location must "
        "reach a url through ONE function taking ONE place, or the spellings "
        "measured wrong on 2026-09-05 become reachable again" % len(builders)
    )
    body = ast.unparse(builders[0])
    assert body.count("'location'") + body.count('"location"') == 1, (
        "the url builder names the location key more than once, which is the "
        "shape LinkedIn was measured to strip down to the last city: %s" % body
    )


def test_the_verified_badge_passthrough_is_still_whole() -> None:
    """``K10``'s coverage, and the one a grep provably cannot check.

    ``verified_job`` is set inside ``dom.read_job_insight_panels``'s returned
    dict and reaches a caller only because ``server.py`` assigns THAT WHOLE
    DICT to ``insights``. Searching ``server.py`` for the field name returns
    nothing. Both ends are asserted here, and the join between them.
    """
    dom_src, server_src = _source("dom.py"), _source("server.py")

    assert '"verified_job"' in dom_src, (
        "dom.py no longer produces verified_job; census row K10 claims "
        "COVERED on a field that is gone"
    )

    # The FAR END: the function must still be the thing assigned to insights.
    tree = ast.parse(server_src)
    joined = False
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        target = ast.unparse(node.targets[0]) if node.targets else ""
        # ``ast.unparse`` renders string subscripts with SINGLE quotes, so a
        # check written as ``["insights"]`` never matches and the guard fails
        # for a reason that has nothing to do with the code under test. That
        # was this file's own first-run bug, and it is the reason the
        # shown-failing demo below plants a real mutation rather than trusting
        # a green.
        if not (target.endswith("['insights']") or target.endswith('["insights"]')):
            continue
        if "read_job_insight_panels" in ast.unparse(node.value):
            joined = True
    assert joined, (
        "server.py no longer assigns dom.read_job_insight_panels to an "
        "\"insights\" key. THAT ASSIGNMENT IS THE ONLY THING CARRYING "
        "verified_job to a caller -- the field name appears nowhere in "
        "server.py, so nothing else in this repository would notice it had "
        "stopped. Census row K10 claims COVERED on exactly this join."
    )


#: ``module -> the names census rows J 18 and J 39 rest on``. Data, so the
#: chain test and its control drive ONE predicate over ONE list.
_JOBS_L3_CHAIN: dict[str, tuple[str, ...]] = {
    "job_home.py": ("read_recent_searches", "recent_search_entry"),
    "job_collections.py": ("read_job_collection", "collection_url"),
    "server.py": (
        "linkedin_recent_job_searches",
        "linkedin_premium_job_collection",
    ),
}


def test_the_two_jobs_rows_banked_by_lane_l3_are_still_whole() -> None:
    """``J 18`` and ``J 39``: reader -> tool, and the one VALUE J 39 is.

    ``J 39`` rests on a VALUE rather than a name -- ``recommended`` in
    ``job_collections.COLLECTIONS`` -- which the tool-surface pin cannot see by
    construction, so it is asserted here by importing the tuple and by pinning
    the address it builds to the page the counts tool already opens.
    """
    for module, names in _JOBS_L3_CHAIN.items():
        defined = _defined_names(_source(module))
        for name in names:
            assert name in defined, (
                f"{module} no longer defines {name}. Census rows J 18 and J 39 "
                "claim COVERED-UNFIRED against this chain."
            )
    from linkedin_server import collections_page, job_collections

    assert "recommended" in job_collections.COLLECTIONS, (
        "job_collections.COLLECTIONS lost 'recommended'; census row J 39 claims "
        "COVERED on exactly that entry"
    )
    index = job_collections.COLLECTIONS.index("recommended")
    assert job_collections.collection_url(index) == collections_page.COLLECTIONS_URL
    server_src = _source("server.py")
    assert "job_home.read_recent_searches(" in server_src, (
        "no tool calls job_home.read_recent_searches; J 18's reader is orphaned")


def test_control_the_jobs_chain_convicts_a_renamed_link() -> None:
    """SHOWN FAILING against a MUTATED COPY: each chain's first link renamed."""
    for module, names in _JOBS_L3_CHAIN.items():
        source = _source(module)
        target = names[0]
        mutated = source.replace(f"def {target}(", f"def {target}_renamed(")
        assert mutated != source, (module, target)
        assert target not in _defined_names(mutated), (module, target)


def _per_post_join(creator_src: str) -> bool:
    """Does ``read_content_analytics`` assign the per-post reader to ``per_post``?"""
    tree = ast.parse(creator_src)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.name != "read_content_analytics":
            continue
        for inner in ast.walk(node):
            if not isinstance(inner, ast.Assign) or not inner.targets:
                continue
            target = ast.unparse(inner.targets[0])
            if target.endswith("['per_post']") or target.endswith('["per_post"]'):
                if "read_post_summary_counts" in ast.unparse(inner.value):
                    return True
    return False


def _returns_the_whole_reading(server_src: str) -> bool:
    """Does ``linkedin_creator_analytics`` return ``read_content_analytics`` WHOLE?"""
    tree = ast.parse(server_src)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.name != "linkedin_creator_analytics":
            continue
        for inner in ast.walk(node):
            if isinstance(inner, ast.Return) and inner.value is not None:
                if "read_content_analytics" in ast.unparse(inner.value):
                    return True
    return False


def test_the_per_post_passthrough_is_still_whole() -> None:
    """``P G6``'s coverage: reader -> ``per_post`` key -> the tool's whole dict.

    The K10 shape again. ``per_post`` is assigned inside
    ``creator_analytics.read_content_analytics`` and reaches a caller only
    because ``linkedin_creator_analytics`` returns that dict WHOLE, so the
    field name appears nowhere in server.py. All three links are asserted.
    """
    counts_src = _source("post_summary_counts.py")
    assert "async def read_post_summary_counts" in counts_src, (
        "post_summary_counts.read_post_summary_counts is gone; census row P G6 "
        "claims COVERED on a reader that no longer exists"
    )
    assert _per_post_join(_source("creator_analytics.py")), (
        "creator_analytics.read_content_analytics no longer assigns the "
        "per-post reader to a 'per_post' key; P G6's chain is broken"
    )
    assert _returns_the_whole_reading(_source("server.py")), (
        "linkedin_creator_analytics no longer returns read_content_analytics "
        "whole. THAT RETURN IS THE ONLY THING CARRYING per_post to a caller; "
        "census row P G6 claims COVERED on exactly this join"
    )


def test_control_the_per_post_join_checks_can_fail() -> None:
    """SHOWN FAILING: each join check must see its link removed."""
    creator = _source("creator_analytics.py")
    renamed = creator.replace('reading["per_post"]', 'reading["per_item"]')
    assert renamed != creator
    assert _per_post_join(creator) is True
    assert _per_post_join(renamed) is False, (
        "the per-post join check cannot see the key renamed, so its green "
        "above certifies nothing"
    )
    server = _source("server.py")
    unjoined = server.replace(
        "return await creator_analytics.read_content_analytics(page)",
        "return {}",
    )
    assert unjoined != server
    assert _returns_the_whole_reading(server) is True
    assert _returns_the_whole_reading(unjoined) is False
def test_the_alert_landing_chain_is_still_whole() -> None:
    """``J 38``'s coverage (lane A, 2026-10-10): link -> handle -> row -> tool.

    ``shape.alert_job_ids`` reads the ids an alert link's query lists;
    ``notification_handles`` carries them as ``alert_job_ids``;
    ``parse_notification`` merges the handles into the row
    ``linkedin_notifications`` returns; ``linkedin_job_detail`` takes each id.
    Driven end to end through the one caller, so a link dropped anywhere on
    the way goes red here.
    """
    from linkedin_server import shape

    defined = _defined_names(_source("shape.py"))
    for name in ("alert_job_ids", "notification_handles", "parse_notification"):
        assert name in defined, (
            f"shape.{name} is gone; census row J 38 claims COVERED-UNFIRED "
            "against this chain")
    row = shape.parse_notification({
        "text": "Your job alert: 1 new job", "time": "1h", "unread": False,
        "href": "/jobs/search-results/?keywords=a"
                "&originToLandingJobPostings=4300000001",
    })
    assert row.get("alert_job_ids") == ["4300000001"], (
        "the landing ids no longer reach the notification row; J 38's first "
        "route is broken")
    server_src = _source("server.py")
    assert "async def linkedin_job_detail(job_id" in server_src, (
        "linkedin_job_detail no longer takes a job id; J 38's second route "
        "is gone")
    assert "alert_job_ids" in server_src, (
        "the notifications tool no longer tells a caller about alert_job_ids")


def test_control_the_alert_landing_chain_convicts_a_dropped_handle() -> None:
    """SHOWN FAILING against a MUTATED COPY: the handle's assignment removed,
    which is the one edit that would orphan the reader while every name the
    chain test checks stayed defined."""
    source = _source("shape.py")
    assignment = 'out["alert_job_ids"] = landed'
    assert source.count(assignment) == 1
    mutated = source.replace(assignment, "pass")
    assert assignment not in mutated
    namespace: dict = {}
    exec(compile(mutated, "shape_mutated", "exec"), namespace)
    row = namespace["parse_notification"]({
        "text": "Your job alert: 1 new job", "time": "1h", "unread": False,
        "href": "/jobs/search-results/?keywords=a"
                "&originToLandingJobPostings=4300000001",
    })
    assert "alert_job_ids" not in row
def _tracker_stage_calls_the_reader(server_src: str) -> bool:
    """Does ``linkedin_tracker_stage`` hand its stage to ``_read_tracker``?"""
    tree = ast.parse(server_src)
    for node in ast.walk(tree):
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "linkedin_tracker_stage":
            return any(
                isinstance(inner, ast.Call)
                and ast.unparse(inner.func) == "_read_tracker"
                for inner in ast.walk(node)
            )
    return False


def test_the_tracker_stage_chain_is_still_whole() -> None:
    """``J 50`` and ``J 51`` (lane A, 2026-10-10) and ``J 52`` (lane
    readers-jobs26, 2026-11-26): tool -> stage table -> the tracker's own
    reader. All three rows claim COVERED-UNFIRED on it."""
    from linkedin_server import server

    stages = getattr(server, "TRACKER_STAGES_LANE_A", {})
    for stage in ("interview", "archived", "clicked_apply"):
        assert stage in stages, (
            f"the tool no longer reads the {stage} stage; census J 50/J 51/J 52 "
            "claim COVERED-UNFIRED on it")
    assert _tracker_stage_calls_the_reader(_source("server.py")), (
        "linkedin_tracker_stage no longer hands its stage to _read_tracker; "
        "J 50 and J 51's chain is broken")


def test_control_the_tracker_stage_chain_convicts_a_dropped_reader() -> None:
    """SHOWN FAILING against a MUTATED COPY: the reader call renamed away."""
    source = _source("server.py")
    assert _tracker_stage_calls_the_reader(source)
    start = source.index("async def linkedin_tracker_stage(")
    mutated = (source[:start]
               + source[start:].replace("await _read_tracker(",
                                        "await _read_tracker_gone(", 1))
    assert not _tracker_stage_calls_the_reader(mutated)


def _page_tab_calls(server_src: str) -> set[str]:
    """The ``company_tabs`` readers ``linkedin_company_page_tab`` calls by name."""
    tree = ast.parse(server_src)
    for node in ast.walk(tree):
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "linkedin_company_page_tab":
            return {
                inner.func.attr
                for inner in ast.walk(node)
                if isinstance(inner, ast.Call)
                and isinstance(inner.func, ast.Attribute)
                and ast.unparse(inner.func.value) == "company_tabs"
                and inner.func.attr.startswith("read_")
            }
    return set()


def test_the_page_tab_chain_is_still_whole() -> None:
    """``J 106``, ``J 113``, ``J 165`` and ``J 168`` (lane readers-jobs26,
    2026-11-26) and ``J 109`` (lane build-jobs2, the same day): the tool ->
    each tab's own reader. The five rows claim COVERED-UNFIRED on it, and
    so do ``J 114`` (re-based) and ``J 174`` (lane jobs7, 2026-11-27, on
    J114-READS-ITS-OWN-TABLE): the Insights reader's two function tables;
    and ``J 169`` (the same lane, on J169-BY-ITS-OWN-WORDS): its headcount
    summary and notable alumni. The Products tab's reader joined the chain
    the same day (``J 111``'s products half; the row itself stays GAP)."""
    from linkedin_server import company_tabs

    assert _page_tab_calls(_source("server.py")) == {
        "read_about_tab", "read_events_tab", "read_insights_tab", "read_life_tab",
        "read_posts_tab", "read_products_tab",
    }, ("linkedin_company_page_tab no longer calls every tab's reader; "
        "J 106/J 109/J 113/J 165/J 168's chain is broken")
    for name in ("read_about_tab", "read_events_tab", "read_insights_tab",
                 "read_life_tab", "read_posts_tab", "read_products_tab"):
        assert callable(getattr(company_tabs, name, None)), name


def test_control_the_page_tab_chain_convicts_a_dropped_reader() -> None:
    """SHOWN FAILING against a MUTATED COPY: one reader call renamed away."""
    source = _source("server.py")
    start = source.index("async def linkedin_company_page_tab(")
    mutated = source[:start] + source[start:].replace(
        "company_tabs.read_events_tab(", "company_tabs.read_events_gone(", 1)
    assert _page_tab_calls(source) == {
        "read_about_tab", "read_events_tab", "read_insights_tab", "read_life_tab",
        "read_posts_tab", "read_products_tab"}
    assert _page_tab_calls(mutated) == {
        "read_about_tab", "read_insights_tab", "read_life_tab", "read_posts_tab",
        "read_products_tab", "read_events_gone"}


def test_the_application_settings_chain_is_still_whole() -> None:
    """``P M2`` (lane readers-jobs26, 2026-11-26): the tool -> the page's
    reader. The row claims COVERED-UNFIRED on it."""
    tree = ast.parse(_source("server.py"))
    calls = {
        ast.unparse(inner.func)
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "linkedin_application_settings"
        for inner in ast.walk(node)
        if isinstance(inner, ast.Call)
    }
    assert "application_settings.read_application_settings" in calls, (
        "linkedin_application_settings no longer calls its reader; P M2's chain is broken")


#: The census rows the settings writer's second admitted page carries, by the
#: label of the switch each row's cell names (lane build-jobs2, 2026-11-26).
_APPLICATION_SETTINGS_ROWS: dict[str, tuple[str, ...]] = {
    "Allow LinkedIn to save your resumes and answers": ("J 76", "P M7"),
    "Allow recruiters to view your resumes": ("J 74", "P M8"),
}


def _settings_rows(pages) -> dict[str, tuple[str, ...]]:
    """``{control label: rows}`` for the page named "Resumes and application
    data" in ``pages``, or ``{}`` when no such page is admitted."""
    for page in pages:
        if page.name == "Resumes and application data":
            return {control.label: tuple(control.rows) for control in page.controls}
    return {}


def test_the_application_settings_write_chain_is_still_whole() -> None:
    """``J 74``, ``J 76``, ``P M7`` and ``P M8`` (lane build-jobs2, 2026-11-26,
    APPLICATION-SETTINGS-WRITE): the tool -> the settings writer -> the
    admitted page -> each switch, naming its rows. The four rows claim
    COVERED-UNFIRED on it."""
    from linkedin_server import server, settings_writer, writes

    assert _settings_rows(settings_writer.ADMITTED_PAGES) == _APPLICATION_SETTINGS_ROWS, (
        "the application settings page is no longer admitted with its two "
        "switches; J 74/J 76/P M7/P M8's chain is broken")
    assert callable(getattr(server, "linkedin_set_admitted_setting", None))
    assert "set_admitted_setting" in writes.PERFORMABLE
    for key in (("jobs.md", "74"), ("jobs.md", "76"), ("profile.md", "M7"), ("profile.md", "M8")):
        slice_name, row = key
        assert _states(slice_name).get(row) == "COVERED-UNFIRED", key


def test_control_the_application_settings_chain_convicts_a_dropped_page() -> None:
    """SHOWN FAILING against a MUTATED REGISTRY: the page removed, and one
    switch's rows dropped."""
    import dataclasses

    from linkedin_server import settings_writer

    pages = settings_writer.ADMITTED_PAGES
    assert _settings_rows(pages) == _APPLICATION_SETTINGS_ROWS
    assert _settings_rows(pages[:1]) != _APPLICATION_SETTINGS_ROWS
    page = settings_writer.APPLICATION_SETTINGS
    thinned = dataclasses.replace(
        page, controls=(page.controls[0], dataclasses.replace(page.controls[1], rows=())))
    assert _settings_rows((pages[0], thinned)) != _APPLICATION_SETTINGS_ROWS


#: LANE BUILD28 (2026-11-28): each tool -> the reader it calls, and the census
#: rows that claim COVERED-UNFIRED on it.
_BUILD28_CHAINS: dict[str, tuple[str, tuple[tuple[str, str], ...]]] = {
    "linkedin_download_resume": (
        "resume_files.download_resume", (("jobs.md", "72"), ("profile.md", "M4"))),
    "linkedin_learning_home": ("learning.read_learning_home", (("jobs.md", "152"),)),
    "linkedin_learning_in_progress": ("learning.read_in_progress", (("jobs.md", "154"),)),
    "linkedin_learning_career_goal": ("learning.read_career_goal", (("jobs.md", "156"),)),
}


#: LANE BUILD30 (2026-11-29): the companies search tool -> its reader, and the
#: census row that claims coverage on it -- COVERED-UNFIRED when built, and
#: COVERED-PROVEN since lane bank15 (2026-11-29) banked its first fire, the
#: live lane's session 15 (load 5), on its cell's bar.
_BUILD30_CHAINS: dict[str, tuple[str, tuple[tuple[str, str], ...]]] = {
    "linkedin_search_companies": (
        "search_vertical_results.read_company_results", (("network.md", "104"),)),
}


def _tool_calls(source: str, tool: str) -> set[str]:
    tree = ast.parse(source)
    return {
        ast.unparse(inner.func)
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == tool
        for inner in ast.walk(node)
        if isinstance(inner, ast.Call)
    }


def test_the_build28_chains_are_still_whole() -> None:
    """``J 72`` / ``P M4``, ``J 152``, ``J 154``, ``J 156`` (lane build28,
    2026-11-28): each tool still calls its reader, and each row still claims
    COVERED-UNFIRED on it."""
    source = _source("server.py")
    for tool, (reader, rows) in _BUILD28_CHAINS.items():
        assert reader in _tool_calls(source, tool), f"{tool} no longer calls {reader}"
        for slice_name, row in rows:
            assert _states(slice_name).get(row) == "COVERED-UNFIRED", (tool, slice_name, row)


def test_control_the_build28_chain_convicts_a_dropped_reader() -> None:
    """SHOWN FAILING against a MUTATED SOURCE: the download tool's reader renamed."""
    source = _source("server.py")
    start = source.index("async def linkedin_download_resume(")
    mutated = source[:start] + source[start:].replace(
        "resume_files.download_resume(", "resume_files.download_gone(", 1)
    assert "resume_files.download_resume" in _tool_calls(source, "linkedin_download_resume")
    assert "resume_files.download_resume" not in _tool_calls(mutated, "linkedin_download_resume")


def test_the_build30_chain_is_still_whole() -> None:
    """``N 104`` (lane build30, 2026-11-29): the companies search tool still
    calls its reader, and the row still claims coverage on it. The pin moved
    COVERED-UNFIRED -> COVERED-PROVEN with the row (lane bank15, 2026-11-29:
    its first fire, the live lane's session 15, banked on its cell's bar), as
    a fire that promotes a pinned row moves its pin in the same commit."""
    source = _source("server.py")
    for tool, (reader, rows) in _BUILD30_CHAINS.items():
        assert reader in _tool_calls(source, tool), f"{tool} no longer calls {reader}"
        for slice_name, row in rows:
            assert _states(slice_name).get(row) == "COVERED-PROVEN", (tool, slice_name, row)


def test_control_the_build30_chain_convicts_a_dropped_reader() -> None:
    """SHOWN FAILING against a MUTATED SOURCE: the companies tool's reader renamed."""
    source = _source("server.py")
    start = source.index("async def linkedin_search_companies(")
    mutated = source[:start] + source[start:].replace(
        "search_vertical_results.read_company_results(", "search_vertical_results.read_gone(", 1)
    reader = "search_vertical_results.read_company_results"
    assert reader in _tool_calls(source, "linkedin_search_companies")
    assert reader not in _tool_calls(mutated, "linkedin_search_companies")


# ---------------------------------------------------------------------------
# lane build32 (2026-11-29): each read row it banked, the tool to its reader
# ---------------------------------------------------------------------------

#: An ``async def`` in ``server.py`` -> (the reader call it makes, the rows
#: banked COVERED-UNFIRED on it).
_BUILD32_CHAINS: dict[str, tuple[str, tuple[tuple[str, str], ...]]] = {
    # ``J 16``: the search tool reads its AI route through this helper.
    "_read_job_search": ("job_search_route.read_ai_search", (("jobs.md", "16"),)),
    # ``N 175``: the group page's member view, its positive branch.
    "linkedin_group_page": ("group_page.member_view_links", (("network.md", "175"),)),
    # ``N 162`` and ``N 180``: the groups and events LinkedIn recommends.
    "linkedin_suggested_groups": (
        "recommendation_cards.suggested_groups", (("network.md", "162"),)),
    "linkedin_recommended_events": (
        "recommendation_cards.recommended_events", (("network.md", "180"),)),
    # ``N 57``: which newsletters he subscribes to.
    "linkedin_newsletter_titles": (
        "newsletters.subscription_titles", (("network.md", "57"),)),
}

#: The rows of those chains that have moved since lane build32 banked them,
#: each with the state it moved to. The chain still holds for every one of
#: them; only the state each row claims on it changed.
#: `N 175` MOVED UP 2026-11-30 (lane bank18): fired live in the live lane's
#: session 18 and banked COVERED-PROVEN on member_view.
#: `N 57` MOVED UP 2026-11-30 (lane bank18): fired live in the same session and
#: banked COVERED-PROVEN, 5 newsletters returned as title-and-link records.
#: `N 180` MOVED BACK TO GAP 2026-11-30 (lane bank18): its first fire in the same
#: session read 0 sections drawn, the reading its queue line named for a return
#: to GAP. The tool still calls its reader; the row no longer claims coverage.
_BUILD32_MOVED: dict[tuple[str, str], str] = {
    ("network.md", "175"): "COVERED-PROVEN",
    ("network.md", "57"): "COVERED-PROVEN",
    ("network.md", "180"): "GAP",
}


def _function_calls(source: str, name: str) -> set[str]:
    """Every call made inside the function ``name``, plain or async."""
    tree = ast.parse(source)
    return {
        ast.unparse(inner.func)
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name
        for inner in ast.walk(node)
        if isinstance(inner, ast.Call)
    }


def test_the_build32_chains_are_still_whole() -> None:
    """``J 16`` and ``N 175`` (lane build32, 2026-11-29): ``linkedin_search_jobs``
    reaches the AI reader through ``_read_job_search``, the reader still reads
    the suggested filters, ``linkedin_group_page`` still counts the member view,
    and each row still claims COVERED-UNFIRED on its chain -- or the state it
    moved to since, as :data:`_BUILD32_MOVED` records it."""
    source = _source("server.py")
    assert "_read_job_search" in _tool_calls(source, "linkedin_search_jobs")
    route_source = _source("job_search_route.py")
    assert "_suggested_filters" in _function_calls(route_source, "read_ai_search")
    for tool, (reader, rows) in _BUILD32_CHAINS.items():
        assert reader in _tool_calls(source, tool), f"{tool} no longer calls {reader}"
        for slice_name, row in rows:
            want = _BUILD32_MOVED.get((slice_name, row), "COVERED-UNFIRED")
            assert _states(slice_name).get(row) == want, (tool, slice_name, row, want)


def test_control_the_build32_chain_convicts_a_dropped_reader() -> None:
    """SHOWN FAILING against a MUTATED SOURCE: the AI reader's suggestion read removed."""
    source = _source("job_search_route.py")
    old = '"suggested_filters": _suggested_filters(root),'
    assert source.count(old) == 1
    mutated = source.replace(old, '"suggested_filters": {},', 1)
    assert "_suggested_filters" in _function_calls(source, "read_ai_search")
    assert "_suggested_filters" not in _function_calls(mutated, "read_ai_search")
