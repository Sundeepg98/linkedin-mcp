"""A module nobody imports must be RULED, not merely unnoticed.

An AST import-graph pass on 2026-09-19 found roughly 90 KB of reader code in
``linkedin_server/`` that nothing in the package imported. Two of those modules
had been sitting there since 2026-09-05. **None of them was wrong; none of them
was reachable either**, and nobody had written down which of those two facts
was intended.

``linkedin_server/jobfilter.py`` says the same thing about a census row in its
own first paragraph -- *"both halves of that blocker are now built and the row
is still GAP, because nothing joined them"* -- and that sentence sat unread for
two weeks. **This file is that sentence turned into an assertion**, one level
up: a module with no importer either becomes reachable or gets a reason, and a
NEW one fails here until somebody chooses.

## WHY THIS IS NOT A STYLE RULE

Wiring something that should not be a tool is WORSE than leaving it orphaned,
because it widens the tool surface permanently and every future reader inherits
it. ``menus.py`` is the worked example: it classifies labels on a surface where
a label is routinely a person's name, it exists so a PROBE could answer one
measurement question, and there is no operator-facing question it answers. It
should stay uncallable, and keeping it so is what makes the boundary obvious.

**So this file does not push anything toward being wired.** It requires only
that the choice is written down where the next import-graph audit finds it.

## THE SCOPE BUG THIS FILE WAS BORN WITH, recorded because it is the point

My first graph walked ``linkedin_server/*.py`` ONLY and reported ``transport``
as an orphan. It is not: the top-level ``linkedin.py`` entry point imports
``serve_http`` from it. **A scan whose scope excludes the caller reports the
callee as dead** -- the same shape as the lead's grep that matched a local
variable and called two orphans wired. The walk below therefore includes the
repository-root entry points, and :func:`_entry_points` is asserted non-empty
so that a rename cannot silently shrink the corpus back.
"""

from __future__ import annotations

import ast
import pathlib

import pytest

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_PKG = _ROOT / "linkedin_server"

#: Modules that are deliberately not imported by the package, each with the
#: reason. **AN ENTRY HERE IS A CLAIM AND IT IS CHECKED**: the module must
#: exist and must still have no importer, so a stale entry fails as loudly as a
#: missing one. That discipline is copied from
#: ``test_a_correction_is_findable_from_the_claim.NOT_A_CORRECTION``.
DELIBERATELY_UNWIRED: dict[str, str] = {
    "ai_generation": (
        "THE ADDRESS HALF OF A WRITE, ITS WRITE HALF NOT YET BUILT -- ruled by "
        "its author 2026-11-29 (lane build30), on AI-GENERATION-BUILT-AS-A-WRITE. "
        "It composes each AI generation's address from a tool's arguments and "
        "a closed table of LinkedIn's own query strings, and touches no page. "
        "The write that opens those addresses -- one WriteSpec per feature, the "
        "gate, a preview and a single-use target-bound grant -- is the next "
        "build, and it lands with its own red-first tests; wiring the composer "
        "before then would put a generation address one call from the write "
        "door with no gate in front of it. Reached by "
        "tests/test_ai_generation_addresses.py, which is the intended shape "
        "until the write half imports it and this entry is deleted."
    ),
    "ai_generation_change": (
        "THE FIRST FIRE'S MEASUREMENT OF A WRITE, ITS GATE AND TOOL NOT YET "
        "BUILT -- ruled by its author 2026-11-29 (lane build30), on "
        "AI-GENERATION-FIRST-FIRE-IS-MEASURED under R2. It reads the change an "
        "AI generation causes in the overlay (a closed tree before and after, "
        "the smallest changed subtree, a text-free skeleton, the bounded wait, "
        "the page-side quota rule) and touches no page itself. The tool that "
        "runs it after the write door opens a composed address is the next "
        "build, behind the boundary change and its own red-first tests. "
        "Reached by tests/test_ai_generation_first_fire_is_measured.py until "
        "the write half imports it and this entry is deleted."
    ),
    "menus": (
        "AN INSTRUMENT, NOT A CAPABILITY -- ruled by its author 2026-09-19. It "
        "classifies menu labels INSIDE the page on a surface where a label is "
        "routinely a person's name, and it exists so a probe could settle one "
        "measurement question. There is no operator-facing question it "
        "answers: 'classify the labels on this menu into UI verbs' is "
        "something a measuring wave asks on the way to a reading, never "
        "something he calls. It is also load-bearing for the disclosing-press "
        "mechanism, which requires a control be matched by ATTRIBUTE and never "
        "by label text -- so keeping it uncallable keeps that boundary "
        "obvious. Reached by scripts/_probe_messaging_menu_enumeration.py and "
        "tests/test_menus.py, which is the intended shape."
    ),
    "outward_classes": (
        "A RECORD, NOT A CAPABILITY -- ruled by its author 2026-09-24 (lane "
        "L8). It holds the three PERMANENTLY_FORBIDDEN entries that "
        "OUTWARD-CLASSES-BUILT-BEHIND-GRANTS retired, verbatim, so the census "
        "families that cite them still resolve, and one record per act that "
        "ruling built -- BUILT, NEEDS-CAPTURE with the exact capture, or "
        "BLOCKED -- held by tests/test_outward_classes.py against "
        "writes.PERFORMABLE and the census in both directions. No function "
        "in it touches a page and it answers no question he calls a tool "
        "for; wiring it into the package would buy an import and nothing "
        "else. Its readers are the tests, the census cells and exclusion "
        "families that cite it, and the next lane that builds a "
        "NEEDS-CAPTURE act from its record."
    ),
    "feed": (
        "A CAPABILITY WITH A MISSING COMPANION, and the gap is mechanical "
        "rather than a ruling. It answers an operator-facing question -- who "
        "is posting, is one author dominating the feed -- but its functions "
        "take HREFS, not a page, so nothing in the package can reach it "
        "without a page reader in front. That is EXACTLY the state groups.py "
        "was in: groups_page.py's own docstring says groups.py 'shipped "
        "2026-09-05 with no page reader, so nothing in this package could "
        "call it and no tool could reach the one question /groups/ was "
        "admitted to answer'. The same fix applies and has not been written. "
        "NOT PERMANENT: delete this entry when a feed page reader lands."
    ),
    "recommendations": (
        "I FILED THIS AS THE IDENTICAL GAP TO feed AND THE MEASUREMENT SAYS "
        "OTHERWISE. It takes hrefs rather than a page, so it does need a page "
        "reader -- but writing one needs the recommendations section's "
        "structure, and FOUR INSTRUMENTS FAILED THEIR CONTROLS trying to find "
        "it (scripts/_probe_profile_sections_live.py, 2026-09-19): an id "
        "substring, the vocabulary-into-the-page matcher, Playwright "
        "`:has-text`, and a re-read after a settle. Each asked for "
        "`Experience` and `Education` alongside, and each read zero for them "
        "on a profile that has both. The detail address "
        "`/in/me/details/recommendations/` is REFUSED by the boundary and "
        "SCROLL is not sanctioned, so neither is a route. **So this is not a "
        "mechanical gap a page reader closes; the surface is UNMEASURED and "
        "the next attempt needs a different instrument, not more effort.** "
        "NOT PERMANENT, and the remaining hypothesis is written in that "
        "probe's docstring. AMENDED 2026-11-26 (lane admit5-26), the "
        "author's text above left standing: the detail address is "
        "ADMITTED since, by its own line on "
        "RECOMMENDATIONS-DETAIL-PAGE-ADMITTED, so it is a route now; no "
        "capture of it exists yet, so the surface is still unmeasured and "
        "this module still has no caller."
    ),
    "intro_fields": (
        "LANDED 2026-09-19 (2ac9aea) FROM ANOTHER WAVE, and the ruling is its "
        "author's rather than mine. It is a PROJECTION over an existing "
        "reader -- its own docstring says it 'does not re-read' the container "
        "and takes dom.read_self_owned_editor_fields' output -- so it is in "
        "the same shape as feed and recommendations: correct, and with no "
        "caller. It was written to answer a precondition (does the control "
        "exist to be written?) for three profile rows, which reads as "
        "capability-support rather than as a tool in itself. **THIS ENTRY IS A "
        "HOLDING ONE.** It records that the orphan is known and owed, not that "
        "it was ruled unwireable, and the author should replace this reason "
        "with theirs. NOT PERMANENT."
    ),
    # ADDED 2026-11-25 (lane apply-26); the reason is its author's.
    "apply_walk": (
        "PHASE A OF THE MULTI-STEP EASY APPLY WALKER, UNWIRED BECAUSE NOTHING "
        "IT WOULD WALK HAS BEEN SEEN: no step of a multi-step apply flow has "
        "ever been captured, so every step and field shape in its registry "
        "is PROPOSED and its own may_open_flow() is False -- the dismiss and "
        "discard controls of its inverse are unmeasured, and no flow is "
        "opened before its return leg is. Wiring it now would hand "
        "linkedin_apply_job a walker that refuses everything, or one that "
        "walks shapes nobody has watched finish. Its readers are "
        "tests/test_apply_walk.py and the capture C-J68-1 "
        "(_audit/2026-11-25-apply.md section 3). NOT PERMANENT: delete this "
        "entry in the commit that wires it into writes.perform's apply arm, "
        "after C-J68-1 has measured its shapes."
    ),
    # ADDED 2026-11-27 (lane prof7); the reason is its author's.
    "volunteering_route": (
        "A BOUNDARY FOR THE LIVE RUNNER, NOT A CAPABILITY: the ruling "
        "VOLUNTEERING-FALLBACK-BOUNDARY (the orchestrator, 2026-11-27) has it "
        "form his volunteering page's one drawn spelling from HIS argument, "
        "and EXACT-MATCH-REFUSES-ANY-WHITESPACE makes its exact_link_verdict "
        "the ONE matcher every session-14 press on his root is judged by "
        "(queue lines 30, 31, 64, 67, 68 and 69). No shipped tool presses on his "
        "root, and none is ruled to: wiring it into one would widen the tool "
        "surface with a press only the live lane may make, attended. Its "
        "readers are tests/test_volunteering_fallback_boundary.py and that "
        "runner (_audit/2026-11-27-prof7.md, section 2). NOT PERMANENT: delete "
        "this entry in the commit that gives a shipped tool its read of P D24."
    ),
}

# TWO FORMER ENTRIES ARE GONE IN THE MERGED TREE, because the two modules they
# ruled are both wired here.
#
# SEARCH_VERTICALS was deleted 2026-10-10 at lane B2's search-verticals merge:
# `search_vertical_results` (the groups and events readers) and server.py's two
# tools, linkedin_search_groups and linkedin_search_events, import it, so it is
# no longer an orphan.
#
# THE member_rosters ENTRY WAS DELETED 2026-10-10, on its own instruction:
# "the reader that wires it ... lands in the same commit, and this entry is
# deleted then." It did -- and it was wired BY TWO READERS, one on each side of
# this merge: lane B5's `group_roster.read_group_members` (built over the live
# lane's skeleton of one member list, tests/fixtures/live2/group_members.html,
# with linkedin_group_members in server.py) and lane B4's J 108
# `company_people_insights.read_people_insights` (built over the session-2
# People-tab capture, tests/fixtures/live2/company_people_insights.html, with
# linkedin_company_people_insights in server.py). The module now has importers,
# so a kept entry would fail on its own. The J 108 reader reads the tab's
# insight cards -- an aggregate -- whose labels leave as people_data.Category
# records; the people listed below the cards (census row N 102) are not read.
# The other three rosters compose() knows -- group members, event attendees, a
# school's People tab -- are still reachable from NO tool: nothing calls
# compose with their names, and each still needs a capture and a reader of its
# own (tests/test_member_rosters.py, section 6).

# THE cdp_download ENTRY WAS DELETED 2026-09-24, AND NOT ON ITS OWN INSTRUCTION.
#
# It read "NOT PERMANENT: delete this entry when the press lands", and the
# press has not landed. The module gained an importer for a different reason:
# `cdp_bridge.attach` now calls `cdp_download.reset_download_behaviour` right
# after it connects, to hand his downloads back to Chrome's own behaviour
# (lane D's follow-up on the download hazard). So the module is no longer an
# orphan and `test_every_ruling_is_still_about_a_real_orphan` would fail on a
# kept entry. What the entry was really guarding -- that nothing calls the
# CAPTURE -- is held where it always was, by the last test of
# tests/test_profile_pdf_download_is_blocked_on_transport.py.

# THE search_results ENTRY WAS DELETED 2026-09-20, ON ITS OWN INSTRUCTION.
#
# It read "NOT PERMANENT: delete this entry when the admission and a tool land
# together", and they did, in one commit: the `/search/results/people/` pattern
# in readonly._ALLOWED_URL_PATTERNS, the tool `linkedin_people_search_shape` in
# server.py, and the name-freedom proof in
# tests/test_the_search_shaper_emits_no_name.py. The module now has an
# importer, so `test_every_ruling_is_still_about_a_real_orphan` would have
# failed on a kept entry -- a spent ruling fails as loudly as a missing one,
# which is that test working.
#
# **THE CONDITION IT HELD WAS DISCHARGED, NOT WAIVED, AND ONE PART OF IT WAS
# NOT.** The shaper is proven name-free by measurement: hostile payloads driven
# through the real readers, result AND exception walked, shown failing on the
# coercion that shipped until that day -- which was leaking, and is the reason
# the proof exists rather than a formality. What is NOT established is that the
# shaper FITS the live page: no capture of a /search/ surface exists in this
# repository and no browser slot was available, so its selectors have never met
# LinkedIn's rendered dialect. That is a CORRECTNESS gap, not a name-freedom
# gap, it is stated in the tool's own payload under `not_claimed`, and it is
# written up in _audit/2026-09-20-the-search-admission.md. It is deliberately
# NOT held as an orphan ruling here, because the module is no longer an orphan.

# THE press ENTRY WAS DELETED 2026-09-23, ON ITS OWN INSTRUCTION.
#
# It read "NOT PERMANENT: delete this entry when it is wired", and it was
# wired on purpose by the readers-four-rows wave:
# `server._open_profile_views_filter_menus` imports it (commented "the one
# package caller of the gate") and calls `press.disclose`, reachable ONLY
# through `linkedin_who_viewed_me(open_filter_menus=True)` -- default False,
# which is that tool exactly as it was. The tool's own docstring says so.
#
# **WHAT THE WIRING DID NOT CHANGE.** The gate's four conditions and its closed
# tables stand as ruled; the wiring adds a caller, not a permission. Every
# press it makes is one `press.evaluate` permits, scoped to `main` through the
# gate's own PRESS_SCOPES table, and it stops at the first press that is not
# permitted. The run that proved it live, and the three readers it added to
# tests/reader_leak_baseline.json (all three "clean"), are in
# _audit/2026-09-23-readers-four-rows.md, sections 3 and 10. One of them,
# `server:_profile_views_press_counters`, was recorded not_driven on
# 2026-09-27 -- its drive returned before reading the page, and the reader
# guard stopped counting such a drive clean -- and is clean again since
# 2026-09-28, driven to the counters over the analytics capture's headline
# (tests/shipped_drives.py). Another, `server:_open_profile_views_filter_menus`,
# is recorded not_driven since 2026-10-10: its planted drive stops before any
# press with the same answer a page that draws nothing gets, and the reader
# guard now asks for something the page made (lane G2's record, item 2).


def _entry_points() -> list[pathlib.Path]:
    """Repository-root modules that import the package.

    THE SCOPE FIX. Walking only ``linkedin_server/*.py`` reports ``transport``
    as an orphan, and it is not -- ``linkedin.py`` imports ``serve_http`` from
    it. A scan whose scope excludes the caller reports the callee as dead.
    """
    return [p for p in _ROOT.glob("*.py") if p.name != "conftest.py"]


def _imported_submodules(path: pathlib.Path) -> set[str]:
    """Every ``linkedin_server`` submodule this file imports, off the AST.

    PARSED, NEVER GREPPED. A module name is exactly the kind of token that
    also appears as a local variable, and a grep for it reported two orphans
    as wired on 2026-09-19.
    """
    out: set[str] = set()
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                parts = alias.name.split(".")
                if parts[0] == "linkedin_server" and len(parts) > 1:
                    out.add(parts[1])
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if module == "linkedin_server":
                out.update(alias.name for alias in node.names)
            elif module.startswith("linkedin_server."):
                out.add(module.split(".")[1])
            elif node.level:
                if module:
                    out.add(module.split(".")[0])
                else:
                    out.update(alias.name for alias in node.names)
    return out


def _orphans() -> set[str]:
    modules = [p for p in _PKG.glob("*.py")
               if p.name not in {"__init__.py", "__main__.py"}]
    names = {p.stem for p in modules}
    imported: set[str] = set()
    for path in modules + _entry_points():
        imported |= {n for n in _imported_submodules(path) if n != path.stem}
    return {name for name in names if name not in imported}


def test_the_graph_is_readable_at_all() -> None:
    """The control. A walk that imports nothing reports every module orphaned.

    Without this, a rename of the package or a change to the import forms
    would make :func:`_orphans` return EVERYTHING and the parametrised test
    below would report a catastrophe that is really a broken reader.
    """
    modules = {p.stem for p in _PKG.glob("*.py")}
    assert len(modules) >= 25, f"only {len(modules)} package modules found"
    assert "server" in modules and "dom" in modules
    assert _entry_points(), (
        "no repository-root entry point found. transport is imported ONLY "
        "from there, so an empty list here would report it orphaned."
    )
    orphans = _orphans()
    assert len(orphans) < len(modules) / 2, (
        f"{len(orphans)} of {len(modules)} modules look orphaned, which is a "
        "reading about this walk rather than about the package"
    )


def test_transport_is_not_an_orphan_because_the_entry_point_imports_it() -> None:
    """The specific case that convicted the first version of this walk."""
    assert "transport" not in _orphans(), (
        "transport is being reported as an orphan again, which means the "
        "entry-point scope has been lost. linkedin.py imports serve_http."
    )


def test_every_orphan_is_ruled() -> None:
    """A module with no importer must carry a written reason."""
    unruled = sorted(_orphans() - set(DELIBERATELY_UNWIRED))
    assert not unruled, (
        f"{unruled} are imported by nothing and nobody has ruled on them. "
        "Either wire the module, or add it to DELIBERATELY_UNWIRED with the "
        "reason. An orphan nobody has ruled on is how a backlog grows: the "
        "code is not wrong and it is not reachable, and nothing records which "
        "of those was intended."
    )


@pytest.mark.parametrize("name", sorted(DELIBERATELY_UNWIRED))
def test_every_ruling_is_still_about_a_real_orphan(name: str) -> None:
    """A STALE ENTRY FAILS AS LOUDLY AS A MISSING ONE.

    An allowlist nobody re-checks is a silencer. If a module named here has
    since been wired, the ruling is spent and must be deleted -- otherwise the
    next reader believes a deliberate decision is still in force when the
    thing it decided has moved.
    """
    assert (_PKG / f"{name}.py").exists(), (
        f"{name} is ruled deliberately unwired and the module is gone. "
        "Delete the entry."
    )
    assert name in _orphans(), (
        f"{name} is listed as deliberately unwired and something now imports "
        "it. The ruling is spent: delete the entry, and if the wiring was "
        "deliberate say so where the tool is."
    )


@pytest.mark.parametrize("name", sorted(DELIBERATELY_UNWIRED))
def test_every_ruling_gives_an_actual_reason(name: str) -> None:
    """A one-word reason is how this table becomes a rubber stamp."""
    reason = DELIBERATELY_UNWIRED[name]
    assert len(reason) >= 120, (
        f"the ruling for {name} is {len(reason)} characters. It has to say "
        "WHY -- instrument versus capability, or what is missing -- because a "
        "table of bare names is an allowlist wearing a decision's clothes."
    )
