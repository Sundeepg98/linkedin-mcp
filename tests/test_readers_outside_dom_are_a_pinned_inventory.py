"""The unwired-reader guard stops at ``dom.py``, and readers no longer live only there.

``tests/test_reader_reachability.py`` refuses a reader nobody can call, its
allowlist is EMPTY, and ``server.py``'s own module docstring cites it as the
reason a reader gets registered rather than left sitting: *"not wired yet" is
not "by design"*. Three instances of that defect in one week are written up in
its docstring.

**IT SCANS ``dom.py`` AND NOTHING ELSE.** Its ``_dom_functions()`` parses one
file, and its reachability walk follows that one file's call graph. That was
the whole package when it was written.

**ON 2026-09-05 THREE NEW MODULES APPEARED IN ``linkedin_server/`` IN ONE
DAY** -- ``events.py``, ``groups.py`` and ``newsletters.py`` -- each created
for the same measured reason: ``dom.py`` is 460 KB with several waves writing
it at once, and ``git commit --only`` does not protect a neighbour's LINES
inside a path you name. That decision was correct. Its side effect was not
noticed by anybody, including the author of this file: **the one guard that
refuses an unwired reader now cannot see where new readers are being put.**

This is not a criticism of that guard. A check is scoped to what existed when
it was written, and this is what it looks like when the codebase moves out
from under one. The lesson is the guard's own: *a thing that exists and cannot
be reached passes every test it has* -- applied one level up, to the guard.

## WHY A PINNED INVENTORY AND NOT A FLAT REFUSAL

A flat "every reader must be wired" is the right end state and cannot be
committed today: a reader is unwired at this moment, for a stated reason, and a
red suite is not a way to communicate that. **It was TWO when this file
landed** -- ``events.read_events_home`` was the other, and it came off the list
in the same commit that wired it, which is the mechanism working rather than a
document being tidied. So this takes the shape this repository already uses for
exactly this situation -- a list of sites KNOWN to be in a state, explicitly
not a list cleared to be in it:

**THE LIST IS EMPTY AS OF 2026-09-05 EVENING, AND THAT IS THE END STATE THE
PARAGRAPH ABOVE SAID COULD NOT BE COMMITTED "TODAY".** It could, by the end of
the same day. The three remaining entries came off in the commit that wired
them -- ``linkedin_premium_status``, ``linkedin_newsletter_subscriptions`` and
``linkedin_notify_cost_precondition`` -- so the count of readers this package
ships that nobody can call is now zero, measured rather than asserted.

**AN EMPTY INVENTORY IS NOT A DISARMED GUARD, AND THE DIFFERENCE MATTERS
BECAUSE THIS FILE IS ABOUT EXACTLY THAT CONFUSION.** Every assertion below
still runs and still has teeth: the detector is shown FAILING on a planted
unwired reader before anything is asserted through it, and
``test_the_unwired_readers_are_exactly_the_pinned_inventory`` compares a
MEASURED set against a pinned one -- so the next reader added with no consumer
turns it red with an empty pin exactly as it would have with three entries.
What changed is that the empty side is now the LEFT one. Do not read the empty
dict as permission to add a line to it; read it as the state a new line would
break.

**AND THE PARAGRAPH ABOVE IS KEPT RATHER THAN REWRITTEN.** It was true when it
was written and the reason it stopped being true is a commit, not an argument.
A document that edits its own history to look prescient is the shape this
repository calls worse than a stale note.

* an entry that is no longer unwired FAILS. Wiring a reader means deleting its
  line here, in the same commit, so the fix and the bookkeeping cannot drift;
* a reader NOT on the list that is unwired FAILS. A new one shows up in a diff
  instead of in an incident;
* every entry carries WHY, so the list cannot quietly become a place where
  readers are parked.

``dom.py`` is excluded because the other guard owns it. Overlapping guards
that disagree are worse than a gap.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
PACKAGE = REPO / "linkedin_server"

#: Owned by ``tests/test_reader_reachability.py``. Not re-checked here.
COVERED_ELSEWHERE = {"dom.py"}

#: THE INVENTORY. Every reader outside ``dom.py`` that no other module calls,
#: with the reason it is in that state. **Not a list of readers cleared to be
#: unwired** -- a list of readers KNOWN to be, so the next one arrives in a
#: diff.
#:
#: IT WAS EMPTY FROM 2026-09-05 TO 2026-09-21 and now holds exactly one line,
#: which is NOT a reader nobody reaches -- see that entry's own reason. The
#: distinction is the whole point of requiring reasons: a count of one here
#: says "something is worth reading", never "something is broken".
#:
#: EMPTIED 2026-09-05 by wiring all three, not by deleting the check. What was
#: here, and where each one went:
#:
#:   newsletters.read_newsletter_subscriptions -> linkedin_newsletter_subscriptions
#:   notify_cost.read_notifications_badge      -> linkedin_notify_cost_precondition
#:   premium.read_premium_surface              -> linkedin_premium_status
#:
#: THE REASON ALL THREE STOPPED ONE STEP SHORT WAS THE SAME ONE and it is
#: worth keeping now that the entries are gone, because it is a fact about
#: this repository rather than about those three modules: wiring a reader
#: moves pinned tool-inventory counts, which is an ENUMERATION class no
#: targeted run can clear -- the guard fires on *somebody added a caller*, a
#: condition that does not exist until the caller is added. Three separate
#: waves each judged that leaving that red in a shared tree at the end of a
#: session was the worse trade, and each was probably right on its own day.
#: The cost of three correct local decisions was three readers nobody could
#: call, which is the case this file was built to make visible.
#:
#: THE ONE ENTRY THAT WAS NEVER HERE, and it belongs in the record rather than
#: in a wave's memory: ``groups.py`` and ``recommendations.py`` shipped the
#: same day with no consumer either, and NEITHER was ever listed -- correctly,
#: because this detector selects functions whose name starts with ``read_``
#: and neither module contains one. They are SHAPERS: they take hrefs somebody
#: else read and both say so in their own docstrings. So a module can be
#: unreachable in exactly the way this file exists to catch and be invisible
#: to it, because the thing it lacks is a page reader rather than a caller.
#: That is not a defect in the detector -- widening it to "any public
#: function" would flag every helper in the package -- it is the boundary of
#: what this instrument can see, written down where somebody counting readers
#: will find it.
#:
#: SUCCESSOR, 2026-09-05 ~22:20 -- APPENDED RATHER THAN EDITED INTO THE
#: PARAGRAPH ABOVE, because that paragraph was true when it was written and a
#: document that rewrites its own history to look prescient is worse than a
#: stale note. **``groups.py`` HAS A CONSUMER NOW.**
#: ``linkedin_server/groups_page.read_group_memberships`` is the page reader
#: it lacked, ``linkedin_group_memberships`` is the tool, and the count moved
#: 41 -> 42 off ``mcp.list_tools()``.
#:
#: NO LINE WAS DELETED FROM THIS DICT FOR IT, AND THAT IS THE POINT THE
#: PARAGRAPH ABOVE MAKES. ``groups.py`` was never listed, because it contains
#: no ``read_`` function -- so the module went from unreachable to wired
#: WITHOUT MOVING ANY NUMBER IN THIS FILE. The new reader IS in scope (it is
#: named ``read_`` and lives outside ``dom.py``) and is absent from the pin
#: only because ``server.py`` calls it, which is the detector working.
#:
#: ``recommendations.py`` is unchanged and still has no consumer: it has no
#: admitted address, and no page behind it has ever been opened. It remains
#: invisible here for the same reason and is NOT a candidate for a line.
#:
#: **BOTH search_results LINES WERE DELETED 2026-09-20, ON THEIR OWN
#: INSTRUCTION.** They read *"delete these two lines in the same commit that
#: wires the reader and admits the address"*, and that commit landed the
#: `/search/results/people/` pattern, the tool `linkedin_people_search_shape`
#: which calls BOTH readers, and the name-freedom proof the admission was held
#: on. `server.py` now calls them, so they are wired and this dict is empty --
#: `test_the_unwired_readers_are_exactly_the_pinned_inventory` compares both
#: directions and would have failed on a kept line.
#:
#: **AN EMPTY DICT IS A REAL STATE HERE, NOT A DISABLED GUARD**, and the
#: distinction matters because an allowlist that has been emptied looks
#: identical to one nobody maintains. The detector is unchanged; there is
#: currently no reader outside `dom.py` that nothing calls. The two controls
#: below (`test_the_detector_fires_on_a_planted_unwired_reader` and its
#: silent-on-a-called-reader twin) are what keep that readable as a
#: measurement rather than as an absence.
#: REFILLED 2026-09-21 WITH ONE ENTRY, AND IT IS NOT AN UNWIRED READER -- it
#: is the detector's own definition meeting a one-hop wiring for the first
#: time. Read the reason before treating the count as a defect count.
KNOWN_UNWIRED: dict[str, str] = {
    "search_results.read_filters": (
        "NOT UNWIRED -- WIRED ONE HOP AWAY, which this detector cannot see by "
        "construction. `linkedin_people_search_shape` stopped calling it "
        "directly on 2026-09-21 and now calls "
        "`search_results.read_filters_when_settled`, which polls it until the "
        "filter panel stops growing (the tool read a page that had drawn 45 "
        "of its 83 controls and reported every filter as zero). The wait lives "
        "in the shaper rather than in `server.py` so that the instrument "
        "measuring readiness is the instrument that takes the reading, and "
        "because a `wait_for_selector` here would be a guess at LinkedIn's "
        "class names that fails SILENTLY when wrong. `_unwired` asks whether "
        "any module OTHER than this one calls the reader, so a caller in the "
        "same file reads as no caller at all. The entry is therefore a record "
        "of a detector boundary, not of a reader nobody reaches: delete it if "
        "and only if some other module calls `read_filters` directly again."
    ),
    # ADDED 2026-09-24 (lane L8), and the same kind of entry as the one above.
    "group_leave.read_menu": (
        "NOT UNWIRED -- WIRED ONE HOP AWAY, the read_filters shape exactly. "
        "`writes.perform` calls `group_leave.menu_item_gate` after the "
        "disclosure press of `linkedin_withdraw_from_group`, and that gate "
        "polls `read_menu` until the target row shows a pressable leave item "
        "or the page shows more than one -- so the reader and the decision "
        "that consumes it stay in one module, and the only caller is in the "
        "same file, which `_unwired` reads as no caller. Delete this line if "
        "and only if some other module calls `read_menu` directly."
    ),
    # ADDED 2026-11-25 (lane apply-26). A real unwired reader, and stated so.
    "apply_walk.read_draft_state": (
        "UNWIRED, AND WITH ITS MODULE: the inverse's verification for the "
        "multi-step Easy Apply walker (does a draft for THIS posting sit in "
        "his tracker's Draft tab), the one part of tests/test_apply_walk.py "
        "built on real markup -- tests/fixtures/jobs_tracker_row.html. Its "
        "caller is the walker's inverse, and the walker is unwired until the "
        "capture C-J68-1 measures the shapes it walks (the apply_walk entry "
        "in tests/test_every_orphan_module_is_ruled.py says why). Delete this "
        "line in the commit that wires the walker, or earlier if "
        "writes.perform's apply arm calls it to report a draft a refused "
        "apply left behind (_audit/2026-11-25-apply.md section 2.7)."
    ),
    # ADDED 2026-11-26 (lane build-msg2, round 2): the first line the
    # qualified match (READER-INVENTORY-BY-QUALIFIED-NAME) found -- the
    # read_filters shape, which the bare-name match had hidden.
    "analytics_hub.read_card": (
        "NOT UNWIRED -- WIRED ONE HOP AWAY, and HIDDEN UNTIL THE MATCH WAS "
        "QUALIFIED. It is a PURE shaper of one card's texts and icons, called "
        "by `analytics_hub.tally`, which `read_analytics_hub` calls, which "
        "`server.py` calls. The bare-name detector read it as wired only "
        "because `search_vertical_results` calls a callback PARAMETER named "
        "`read_card` -- a coincidence of names, not a call. Delete this line "
        "if and only if some other module calls `analytics_hub.read_card` "
        "directly."
    ),
    # ADDED 2026-11-29 (lane deletes33). A real unwired reader, and stated so.
    "delete_confirm.read_dialogs": (
        "UNWIRED BY RULING, NOT BY OVERSIGHT: DELETE-ANSWERS-ONE-CLASSIFIED-"
        "CONFIRM lets set_post_deleted and set_comment_deleted answer one "
        "classified confirm, and both are sanctioned and NOT performable -- "
        "writes.capture_pending_gate refuses them before any page is loaded, "
        "so no press exists for this reader to read around. It is a PURE "
        "parse of markup a caller hands it (closed words and counts only, no "
        "page string), proven on synthetic dialogs in "
        "tests/test_delete_confirm.py. Its caller is writes.perform's click "
        "site, before and after the delete press, once the cold boundary "
        "review reads the classifier and a GO names the sitting. Delete this "
        "line in the commit that wires it."
    ),
}


_PACKAGE_NAME = "linkedin_server"


def _package_module_of(node: ast.ImportFrom) -> str | None:
    """The package module an ``ImportFrom`` names: ``""`` for the package
    itself (``from . import x``, ``from linkedin_server import x``), the stem
    for one of its modules (``from .x import f``,
    ``from linkedin_server.x import f``), None for anything outside it."""
    if node.level == 1:
        return node.module or ""
    if node.level == 0 and node.module:
        if node.module == _PACKAGE_NAME:
            return ""
        if node.module.startswith(_PACKAGE_NAME + "."):
            return node.module[len(_PACKAGE_NAME) + 1:]
    return None


def _called_names(tree: ast.AST) -> set[str]:
    """``module.function`` for every call this module makes into a package
    module, never a name that merely appears.

    The same distinction ``test_reader_reachability`` makes and for the same
    measured reason: a reader named in a docstring is not a reference, and a
    grep cannot tell the difference.

    QUALIFIED SINCE 2026-11-26 (READER-INVENTORY-BY-QUALIFIED-NAME, the
    orchestrator's ruling on lane build-msg2's round 2). Until then this
    returned BARE names -- ``func.attr`` of any attribute call -- so a reader
    no module called read as wired whenever any module called ANOTHER
    module's function of the same name (measured: ``scheduled_posts.read_state``
    hidden by ``conversation_menu.read_state``), and a reader imported under
    an alias read as unwired. Every import is resolved now -- absolute or
    relative, the module or the function, aliased, at any depth in the file --
    and a call counts only for the function it reaches.
    """
    modules: dict[str, str] = {}
    functions: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            base = _package_module_of(node)
            if base is None:
                continue
            for alias in node.names:
                local = alias.asname or alias.name
                if base == "":
                    modules[local] = alias.name
                else:
                    functions[local] = f"{base}.{alias.name}"
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith(_PACKAGE_NAME + ".") and alias.asname:
                    modules[alias.asname] = alias.name[len(_PACKAGE_NAME) + 1:]
    out: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            stem = modules.get(func.value.id)
            if stem is not None:
                out.add(f"{stem}.{func.attr}")
        elif (
            isinstance(func, ast.Attribute)
            and isinstance(func.value, ast.Attribute)
            and isinstance(func.value.value, ast.Name)
            and func.value.value.id == _PACKAGE_NAME
        ):
            out.add(f"{func.value.attr}.{func.attr}")
        elif isinstance(func, ast.Name) and func.id in functions:
            out.add(functions[func.id])
    return out


def _readers_in(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name.startswith("read_")
    ]


def _unwired(modules: dict[str, str]) -> set[str]:
    """``module.reader`` for every reader no OTHER module calls.

    Takes the sources as a mapping so the detector can be run over a planted
    module and SHOWN FAILING, which is the only thing that makes its green
    worth reading.
    """
    parsed = {name: ast.parse(source) for name, source in modules.items()}

    # WHO CALLS WHAT, BUILT ONCE. This loop used to live inside the per-module
    # loop below, so ``_called_names`` -- a full ``ast.walk`` -- ran once per
    # ORDERED PAIR of modules: 40 modules meant about 1,560 traversals for an
    # answer that needs 40. The file was 8.72s and five of its six tests each
    # paid the whole thing again (measured 2026-09-20), which made it the
    # third most expensive guard in ``scripts/impact_gate.py``'s unconditional
    # floor.
    #
    # **EXACTLY EQUIVALENT, NOT MERELY SIMILAR.** The old test was
    # ``reader not in (union of called names over every module except this
    # one)``. A reader is in that union exactly when some module OTHER than
    # this one calls it, which is ``callers[reader] - {name}`` being
    # non-empty. Same verdict on every input, including the planted ones the
    # three detector controls above feed in.
    callers: dict[str, set[str]] = {}
    for module_name, module_tree in parsed.items():
        for called in _called_names(module_tree):
            callers.setdefault(called, set()).add(module_name)

    unwired: set[str] = set()
    for name, tree in parsed.items():
        if name in COVERED_ELSEWHERE:
            continue
        readers = [
            node.name
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("read_")
        ]
        if not readers:
            continue
        stem = name[:-3] if name.endswith(".py") else name
        for reader in readers:
            # BY QUALIFIED NAME (READER-INVENTORY-BY-QUALIFIED-NAME): the
            # callers of THIS module's reader, never of a same-named one.
            if not (callers.get(f"{stem}.{reader}", frozenset()) - {name}):
                unwired.add(f"{stem}.{reader}")
    return unwired


def _package_sources() -> dict[str, str]:
    return {
        path.name: path.read_text(encoding="utf-8")
        for path in sorted(PACKAGE.glob("*.py"))
    }


# ---------------------------------------------------------------------------
# The detector, shown failing, before anything is asserted through it
# ---------------------------------------------------------------------------

def test_the_detector_fires_on_a_planted_unwired_reader():
    """A CHECK THAT CANNOT FAIL CERTIFIES NOTHING.

    Two plants, because the detector has two ways to be wrong and only one of
    them is "misses a real one".
    """
    sources = _package_sources()
    sources["_planted.py"] = "async def read_planted_surface(page):\n    return {}\n"
    assert "_planted.read_planted_surface" in _unwired(sources)


def test_the_detector_stays_silent_on_a_planted_reader_that_is_called():
    """The other direction. A detector that flags everything is not one."""
    sources = _package_sources()
    sources["_planted.py"] = "async def read_planted_surface(page):\n    return {}\n"
    sources["_caller.py"] = (
        "from linkedin_server import _planted\n\n"
        "async def go(page):\n"
        "    return await _planted.read_planted_surface(page)\n"
    )
    assert "_planted.read_planted_surface" not in _unwired(sources)


def test_a_same_named_reader_in_another_module_does_not_wire_it():
    """READER-INVENTORY-BY-QUALIFIED-NAME (the orchestrator, 2026-11-26, round 2
    of lane build-msg2): a reader is wired only when some OTHER module calls
    THAT module's function -- ``module.function``, never the bare name.

    MEASURED, the reason this exists: ``scheduled_posts.read_state`` passed
    while no module called it, because ``writes`` calls
    ``conversation_menu.read_state`` and the detector matched the bare name.
    The plant reproduces exactly that: an unwired ``read_state`` beside a
    module that calls another module's ``read_state``.
    """
    sources = _package_sources()
    sources["_planted.py"] = "async def read_state(page):\n    return {}\n"
    sources["_caller.py"] = (
        "from linkedin_server import conversation_menu\n\n"
        "async def go(page):\n"
        "    return await conversation_menu.read_state(page, 'x')\n"
    )
    assert "_planted.read_state" in _unwired(sources)


@pytest.mark.parametrize(
    "caller",
    [
        "from linkedin_server import _planted\n\nasync def go(page):\n"
        "    return await _planted.read_planted_surface(page)\n",
        "from . import _planted as planted\n\nasync def go(page):\n"
        "    return await planted.read_planted_surface(page)\n",
        "from linkedin_server._planted import read_planted_surface\n\nasync def go(page):\n"
        "    return await read_planted_surface(page)\n",
        "from ._planted import read_planted_surface as reader\n\nasync def go(page):\n"
        "    return await reader(page)\n",
        "async def go(page):\n"
        "    from linkedin_server import _planted\n"
        "    return await _planted.read_planted_surface(page)\n",
    ],
    ids=["module-import", "relative-alias", "name-import", "relative-name-alias", "lazy-import"],
)
def test_every_import_spelling_the_package_uses_still_wires_a_reader(caller):
    """The other direction for the qualified match: each spelling of an import
    this package actually uses -- absolute or relative, the module or the
    function, aliased, inside a function body -- still counts as a call."""
    sources = _package_sources()
    sources["_planted.py"] = "async def read_planted_surface(page):\n    return {}\n"
    sources["_caller.py"] = caller
    assert "_planted.read_planted_surface" not in _unwired(sources)


def test_a_docstring_mention_is_not_a_call():
    """The exact confusion the sibling guard measured, reproduced here.

    Without this the detector could be a grep wearing an AST's costume.
    """
    sources = _package_sources()
    sources["_planted.py"] = "async def read_planted_surface(page):\n    return {}\n"
    sources["_caller.py"] = (
        '"""See _planted.read_planted_surface for details."""\n'
    )
    assert "_planted.read_planted_surface" in _unwired(sources)


# ---------------------------------------------------------------------------
# The scope gap this file exists for, asserted rather than described
# ---------------------------------------------------------------------------

def test_the_sibling_guard_scans_only_dom_and_readers_now_live_elsewhere():
    """THE PREMISE. If either half stops holding, this file should be deleted.

    Half one: the sibling guard parses one file. Half two: there are readers
    outside it. The day the sibling widens its scope, this goes red and the
    right response is to delete this file rather than to adjust it.
    """
    sibling = (REPO / "tests" / "test_reader_reachability.py").read_text(
        encoding="utf-8"
    )
    assert 'DOM = ' in sibling or "dom.py" in sibling
    tree = ast.parse(sibling)
    parses_one_file = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "_dom_functions"
    ]
    assert parses_one_file, (
        "the sibling guard no longer has _dom_functions; re-read its scope "
        "before trusting this file's premise"
    )

    outside = {
        name: _readers_in(PACKAGE / name)
        for name in _package_sources()
        if name not in COVERED_ELSEWHERE
    }
    assert any(outside.values()), (
        "no reader lives outside dom.py any more -- delete this file"
    )


def test_the_unwired_readers_are_exactly_the_pinned_inventory():
    """(A) THE ASSERTION. Both directions, so neither half can rot alone."""
    measured = _unwired(_package_sources())
    pinned = set(KNOWN_UNWIRED)
    assert measured == pinned, (
        "unwired readers have changed.\n"
        f"  newly unwired (add with a reason, or wire it): "
        f"{sorted(measured - pinned)}\n"
        f"  no longer unwired (delete its line here, in the same commit as "
        f"the wiring): {sorted(pinned - measured)}"
    )


def test_every_pinned_entry_carries_a_reason():
    """A list of names is a silencer. A list of reasons is a record."""
    thin = [
        name for name, reason in KNOWN_UNWIRED.items() if len(reason) < 80
    ]
    assert not thin, thin
