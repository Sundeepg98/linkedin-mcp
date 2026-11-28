"""A value the browser chose never reaches a navigation, and never reaches a print.

TWO SINKS, ONE TAINT ENGINE. The filename names the first, which is the one
this file was built for; the second was added on 2026-09-03 after the same
defect leaked the operator's slug three times in a morning. They share
``_tainted_names`` deliberately -- two implementations of "did this come from
the browser" would drift, and the quieter one would go wrong unnoticed.

    SINK 1   BROWSER.goto        a url the page chose, navigated to
    SINK 2   print and logging   a url the page chose, published

**A LEAK NEEDS A TAINTED VALUE AND A WAY OUT.** This file guarded one way out
for a day. Three leaks went through the other one -- an allowlist refusal
interpolating the url it refused, a disk ruling that pasted its own diagnostic,
and a probe printing a landed path out of a file whose docstring promised it
never printed a url. Each was caught by a DIFFERENT accident: a raised
exception, a tracked-file scan, a human reading output. **None by an
instrument.** That is not three mistakes, it is one missing check that had
already fired three times.

---



THE DEFECT THIS EXISTS FOR, measured on 2026-09-03. Both payload probes did::

    landed = await BROWSER.goto(page, SELF_PROFILE_URL)
    ...
    await BROWSER.goto(page, landed)

``/in/me/`` resolves to a member path that LinkedIn intermittently decorates
with ``?isSelfProfile=true``. The read allowlist admits the member path and
NOT the query, so ``readonly.assert_read_url`` refused -- and its refusal
interpolates the url it is refusing. **The operator's vanity slug went into a
traceback**, out of a script whose own docstring promises it never prints a
url. That promise held for what the script CHOOSES to print and not for an
exception escaping through it.

## The ruling, and why it is this test rather than a redaction

The url STAYS in the refusal. A navigation refusal that will not name what it
refused makes every future boundary bug harder to find, and the boundary is
the thing most worth being able to debug. **The defect is at the CALL SITE** --
handing a landed identity url to the function whose job is to print urls -- and
the fix was to remove the mechanism rather than guard it: nothing derived from
a navigation is passed to ``goto``, so there is no identity url for an error to
interpolate.

**A RULING THAT IS ONLY PROSE IS SECTION 90'S DEFECT** -- prose asserting a
relationship in the code that nothing checks. This is the enforceable form.

## What is tainted, and why the rule is about DERIVATION rather than about names

A url is TAINTED if it came from the browser: the return of a ``goto``, a
``.url`` attribute off a page, a request or a response, or any local bound to
one of those. Taint propagates through assignment, so renaming ``landed``
defeats nothing.

**Untainted is not "any name" -- it is a value this repository authored.** A
module-level constant, a literal, or a template built from them. That is the
whole point: the process must be able to say what it is about to navigate to
WITHOUT having asked the page, because a page that can choose the next url can
choose a stranger's.

**AND, FOR THE NAVIGATION SINK ONLY, A VALUE A READER RETURNED** -- added
2026-09-24 after lane L3's ``J 57`` read job ids off a page and opened each one
while this rule stayed green. See ``reader_derived_navigations``: its sources,
its scoping and what it cannot see are argued there, beside the code. The
output sink's taint is unchanged; page TEXT reaching a print is the sibling
rule's subject.

## It is shown failing in BOTH directions, on synthetic source

A checker that flags everything would pass a red-only demonstration while
making the sanctioned form unwritable, so the green cases are asserted as
carefully as the red ones -- including the exact shape both probes now use.
"""

from __future__ import annotations

import ast
import os
import pathlib
import re

import pytest

from tests.local_run_guard import on_a_github_runner

REPO = pathlib.Path(__file__).resolve().parent.parent
SCANNED = ("scripts", "linkedin_server")

#: Attributes whose value came from the browser rather than from this
#: repository. ``url`` covers ``page.url``, ``response.url`` and
#: ``request.url`` without needing to know which object it was read off --
#: naming the objects would be a list to keep in step, and the attribute is
#: the thing that carries the taint whatever holds it.
_TAINTED_ATTRS = frozenset({"url"})

#: Calls whose RETURN is a url the browser chose.
_TAINTED_CALLS = frozenset({"goto"})


#: THE SECOND SINK. ``print`` and the logging verbs.
#:
#: A LEAK NEEDS A TAINTED VALUE AND A WAY OUT, and until now this rule guarded
#: only one way out. Three slug leaks in one day went through the other one.
_SINK_NAMES = frozenset({"print"})
_SINK_ATTRS = frozenset(
    {"debug", "info", "warning", "warn", "error", "exception", "critical", "log"}
)

#: FUNCTIONS WHOSE RESULT CARRIES NONE OF THEIR INPUT.
#:
#: **WITHOUT THIS THE RULE WOULD FORBID ITS OWN FIX.** ``_shape_of`` takes a
#: landed url and returns the RELATION between it and the address that was
#: asked for -- served, redirected within the member space, or redirected
#: elsewhere. That is the repair for the third leak, and a rule that flagged it
#: would push the next author back to printing the path.
#:
#: AN ENTRY HERE IS A CLAIM ABOUT A FUNCTION'S CONTRACT, so it is deliberately
#: hard to add: the function must take a tainted value and provably return a
#: value that cannot reconstruct it. ``_member_path`` is NOT here and must not
#: be -- it returns a path, and a member path IS an identity. That distinction
#: is the whole of the third leak.
#:
#: ``_redact`` DID NOT MEET THAT BAR WHEN IT WAS ADDED HERE, and this note is
#: the correction rather than a footnote to it. It was entered on the strength
#: of its NAME. Measured 2026-09-03, it had NO SLUG RULE AT ALL: handed
#: ``https://www.linkedin.com/in/<a vanity name>/`` it returned the string
#: byte-identical, while this list told every other check in the package that
#: its result carried nothing. A sanitiser entry is a promise made on a
#: function's behalf, and nothing was verifying the promise.
#:
#: IT QUALIFIES NOW, AND ONLY FOR WHAT THIS RULE ACTUALLY TRACKS. The taint
#: sources here are a ``goto`` return and ``.url`` -- URLS, nothing else -- and
#: for a url ``_redact`` now blanks the thread id, the urn, the vanity slug and
#: any long digit run, which is the complete set of identifying parts a
#: LinkedIn url carries. It is NOT a general-purpose name redactor and must not
#: be trusted as one: a display name sitting beside a lowercase word passes
#: straight through it, which is why that case is handled at the tally in
#: ``_label_shapes`` and not here.
#:
#: **That scoping is the rule, not a caveat.** "This function is safe" was
#: never true; "this function is safe for urls" is, and the short form is what
#: travels between files.
#: ``_relation`` ADDED 2026-09-05, FOR THE TWO GROUPS/EVENTS PROBES, AND IT IS
#: ADMITTED ON A PROOF RATHER THAN ON ITS NAME -- which is the whole lesson of
#: the ``_redact`` paragraph above.
#:
#: The contract is ``_shape_of``'s: it takes a landed url and the address that
#: was asked for, and returns the RELATION between them. Three branches, and
#: every one returns a literal or an integer path depth taken with ``len``. No
#: substring of either input can survive, because no branch interpolates
#: either input.
#:
#: **THE PROOF IS A TEST IN THIS FILE**, not this comment:
#: ``test_the_relation_sanitiser_cannot_reconstruct_its_input`` feeds it urls
#: carrying a vanity slug, a urn, a long digit run and a thread id, exercises
#: all three branches, and asserts none of those fragments appears in any
#: result. An entry here is a promise made on a function's behalf; that test is
#: the thing that verifies the promise, and it is what was missing when
#: ``_redact`` was first listed.
#:
#: ONE FUNCTION, TWO FILES, DELIBERATELY. Both probes define ``_relation`` with
#: identical bodies rather than importing one from the other -- scripts here
#: are standalone by design -- and the test below asserts the two definitions
#: are byte-identical, so a fix or a widening cannot land in one and not the
#: other.
_SANITISERS = frozenset({"_shape_of", "_redact", "_relation"})

#: CALLS WHOSE RESULT IS A NUMBER, whatever went in.
_COUNTING_CALLS = frozenset({"len"})


def _is_sanitiser_call(node: ast.AST) -> bool:
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    if isinstance(func, ast.Name):
        return func.id in _SANITISERS
    if isinstance(func, ast.Attribute):
        return func.attr in _SANITISERS
    return False


def _is_tainted_expr(node: ast.AST, tainted: set[str]) -> bool:
    """Does this expression read anything the browser produced?

    WALKS THE WHOLE SUBTREE, so an f-string, a concatenation or a ``.format``
    that merely CONTAINS a tainted name is tainted too. A rule that only
    matched a bare ``Name`` would be defeated by ``landed + "/"``, which is the
    same url with a slash on it.

    AND IT STOPS AT A SANITISER, which is what makes the output rule usable
    rather than merely strict. ``_shape_of(landed, ASKED)`` reads a tainted
    value and returns a relation; descending into it would flag the very repair
    the third leak was fixed with.
    """
    stack: list[ast.AST] = [node]
    while stack:
        child = stack.pop()
        if _is_sanitiser_call(child):
            # ITS RESULT CARRIES NOTHING, so its arguments are not this rule's
            # business. The claim lives in _SANITISERS and is argued there.
            continue
        if isinstance(child, ast.Compare):
            # A COMPARISON YIELDS A BOOLEAN, whatever it compared. Without this
            # the rule flags `"/login" in landed` -- an auth-wall check every
            # probe here makes and the one thing they must keep doing. It also
            # stops the fixed point tainting `walled = "/login" in landed`,
            # which is a bool wearing a tainted name.
            continue
        if (
            isinstance(child, ast.Call)
            and isinstance(child.func, ast.Name)
            and child.func.id in _COUNTING_CALLS
        ):
            # `len(payload)` is an integer. Counting a thing is the discipline
            # this package uses INSTEAD of printing it, so a rule that flagged
            # it would forbid the safe form.
            continue
        if isinstance(child, ast.Name) and child.id in tainted:
            return True
        if isinstance(child, ast.Attribute) and child.attr in _TAINTED_ATTRS:
            return True
        if (
            isinstance(child, ast.Call)
            and isinstance(child.func, ast.Attribute)
            and child.func.attr in _TAINTED_CALLS
        ):
            return True
        stack.extend(ast.iter_child_nodes(child))
    return False


def _bindings(node: ast.AST):
    """Every ``(value, targets)`` pair in a node that BINDS a name.

    **ITERATION IS A BINDING, AND THIS ENGINE DID NOT KNOW THAT UNTIL
    2026-09-20.** It walked ``Assign`` and ``AnnAssign`` only, so::

        queue = [landed]
        for u in queue:
            await BROWSER.goto(page, u)

    tainted ``queue`` and never ``u``, and the navigation went unseen -- by the
    one rule written to catch exactly that. A list of landed addresses, looped
    over and visited, is the most natural way to walk pages in this codebase.

    **THE FIX ALREADY EXISTED IN THIS REPOSITORY AND HAD NOT COME BACK.** The
    page-text guard forked from this engine, hit the identical hole while
    red-proofing itself, wrote this function, and recorded in its own docstring
    that "the same hole exists in the url rule for a list of landed addresses".
    It sat there. A sibling's fix is not this file's fix until somebody carries
    it, and nothing was checking that the two agreed -- which is what
    ``test_the_two_walkers_bind_the_same_forms`` is now for.

    THE TREATMENT IS PORTED, NOT THE CODE. The two walkers are NOT one engine:
    their taint sources differ (``goto`` and ``.url`` here, sixteen text
    readers there) and their sanitiser sets differ (three entries here, a
    deliberately empty one there). What they share is this -- pure syntax, no
    knowledge of what taint is -- so it is the part that can be identical, and
    the drift test asserts it is.

    FORMS DELIBERATELY NOT HERE, named rather than implied. A 38-row census
    with a positive AND a negative control on every row settled these on
    2026-09-20; the table is in the audit. BLIND, measured: ``except ... as``
    and ``except*`` groups (an ``ExceptHandler``'s ``.type`` is an exception
    CLASS, not the value bound, so a binding here would be an invention -- and
    the leak shape that matters is inter-procedural, which this engine is not),
    ``AugAssign``, every function-parameter form (positional, keyword-only,
    default, ``*args``, ``**kwargs``), lambda parameters, ``match`` capture /
    ``as`` / star patterns, decorator-bound names, and the PEP 695
    ``type X = EXPR`` alias statement. Left blind ON PURPOSE, at parity with the
    sibling: closing one here alone would re-open the divergence this commit
    exists to close.

    **``global`` / ``nonlocal`` ARE NOT ON THAT LIST, AND I PUT THEM THERE
    ONCE.** An earlier version of this docstring called the form blind. It is
    not: ``global LEAK; LEAK = landed`` is TWO statements -- an inert
    ``ast.Global`` plus an ORDINARY ``ast.Assign`` that this function already
    handles -- and taint is tracked by name across the whole module regardless
    of scope, so the rebinding propagates. Deleting the word ``global`` from
    that source produces the byte-identical verdict, which is the proof the
    declaration contributes nothing either way. My probe said "blind" because
    the value reached it through a PARAMETER, and parameters are blind; I filed
    a parameter miss under the global row. ``test_the_two_walkers_bind_the_same
    _forms`` pins the narrower and TRUE claim -- this function never dispatches
    on a bare ``ast.Global`` node -- and that is all it ever claimed.

    STRUCTURALLY INCAPABLE of carrying taint, so not "blind" at all:
    ``import ... as`` and ``from m import ... as`` (the bound name comes from a
    static dotted path, never an evaluated expression, and ``alias.asname`` is a
    plain str), bare ``def`` / ``class`` name binding, and PEP 695 generic
    parameter brackets. There is no value-expression slot for a tainted value to
    arrive through.
    """
    if isinstance(node, ast.Assign):
        yield node.value, node.targets
    elif isinstance(node, ast.AnnAssign):
        yield node.value, [node.target]
    elif isinstance(node, (ast.For, ast.AsyncFor)):
        yield node.iter, [node.target]
    elif isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
        for generator in node.generators:
            yield generator.iter, [generator.target]
    elif isinstance(node, ast.withitem):
        yield node.context_expr, [node.optional_vars] if node.optional_vars else []
    elif isinstance(node, ast.NamedExpr):
        yield node.value, [node.target]


def _tainted_names(tree: ast.AST) -> set[str]:
    """Every name in a module bound, however indirectly, to a navigation.

    ONE DEFINITION, SHARED BY BOTH SINKS. The navigation rule and the output
    rule ask the same question -- did this come from the browser -- and two
    implementations of it would drift, with the quieter one going wrong
    unnoticed.

    COLLECTED PER MODULE AND TO A FIXED POINT. Per module because both probes
    read ``landed`` from an enclosing scope inside a closure, so a
    function-scoped analysis would be blind to the exact shape this was written
    for. To a fixed point because an assignment can taint a name that an
    EARLIER line already copied, and one pass in document order would miss it.

    WHAT BINDS IS ``_bindings``' ANSWER, not a test in this loop. Six passes
    rather than four, matching the sibling: more binding forms means longer
    derivation chains, and the loop exits the moment the set stops growing, so
    the cap only ever costs on a chain deeper than six. MEASURED 2026-09-20
    over all 175 files in ``scripts`` and ``linkedin_server``: the deepest
    module converges in 4 passes -- which is the OLD cap exactly, so this
    number was one binding form away from silently truncating. It is
    written down because a cap that under-approximates does not raise; it
    returns a smaller taint set and the rule goes quiet.
    """
    tainted: set[str] = set()
    for _ in range(6):
        before = set(tainted)
        for node in ast.walk(tree):
            for value, targets in _bindings(node):
                if value is None or not _is_tainted_expr(value, tainted):
                    continue
                for target in targets:
                    for name in ast.walk(target):
                        if isinstance(name, ast.Name):
                            tainted.add(name.id)
        if tainted == before:
            break
    return tainted


def _sink_calls(tree: ast.AST):
    """Every ``print(...)`` and logging call in a module."""
    for child in ast.walk(tree):
        if not isinstance(child, ast.Call):
            continue
        func = child.func
        if isinstance(func, ast.Name) and func.id in _SINK_NAMES:
            yield child, func.id
        elif isinstance(func, ast.Attribute) and func.attr in _SINK_ATTRS:
            yield child, func.attr


def _goto_calls(node: ast.AST):
    """Every ``*.goto(...)`` call in a subtree."""
    for child in ast.walk(node):
        if (
            isinstance(child, ast.Call)
            and isinstance(child.func, ast.Attribute)
            and child.func.attr == "goto"
        ):
            yield child


def _url_arg(call: ast.Call):
    """The url argument of a ``goto`` call, positional or keyword.

    ``BROWSER.goto(page, url)`` puts it second; ``page.goto(url)`` puts it
    first. Taking "the last positional that is not the page" would be guessing,
    so both arities are handled explicitly and anything else returns None
    rather than a wrong node.
    """
    for keyword in call.keywords:
        if keyword.arg == "url":
            return keyword.value
    if len(call.args) >= 2:
        return call.args[1]
    if len(call.args) == 1:
        return call.args[0]
    return None


# ---------------------------------------------------------------------------
# THE THIRD SOURCE: A VALUE A READER RETURNED.  Added 2026-09-24, lane G.
#
# The two sources above are a ``goto`` return and a ``.url``. Lane L3's
# ``J 57`` read job ids off the tracker page through a reader and opened one
# posting per id, and this rule was green on it -- the ids never passed
# through either source. Everything below exists to see that route, and is
# held by ``test_it_goes_red_on_a_value_a_reader_returned`` and its green twin.
#
# FOUR DECISIONS, EACH MEASURED ON THIS TREE BEFORE IT WAS MADE:
#
# * SCOPED, NOT PER MODULE BY NAME. Reader output is everywhere -- every tool
#   body builds its answer from readings -- so a name tainted anywhere in a
#   module taints it everywhere. Measured on the withdrawn ``server.py``:
#   per module, 15 findings, 11 of them one ``url`` collision across eleven
#   functions; scoped, 2. A caller-supplied ``job_id`` parameter must not be
#   convicted because another function's loop variable shares its name.
#   Closures still see their enclosing scope, which is the shape the module-
#   wide rule above was written for.
# * A TARGET'S KEY RECEIVES NOTHING. ``out[k] = <reading>`` puts the value in
#   ``out`` and never in ``k``. The walk above adds every name in a target;
#   here that convicted two navigations at HEAD whose address was keyed by the
#   CALLER's own argument (``linkedin_my_profile``'s section, and a probe's
#   loop key).
# * AN ACCUMULATION CARRIES A VALUE. ``ids.append(job_id)`` is how J 57 moved
#   the page's ids into the list it then visited. Rename the visiting loop's
#   variable and nothing else carries them. ``+=`` is the same act.
# * PER FILE, SO THE STAGED GUARD STAYS AN INDUCTION STEP.
#   ``scripts/staged_navigation_guard.py`` is sound only while a file's verdict
#   is a function of that file's text. So a reader in ANOTHER module is known
#   by the package's naming convention (``read_``, ``harvest_``, the
#   ``linkedin_`` tools), and a reader in THIS module by its own return value.
#
# WHAT IT DOES NOT SEE, said rather than implied. A page-returning function in
# another module whose name the convention does not match: an over-approximate
# whole-tree summary counted 89 such call sites across 37 callees under the
# convention as shipped. The first whole-tree complement was built and priced,
# then declined -- 17.4 s per run, and its one extra site on this tree was a
# bare-name collision between two modules' ``_url_for``, i.e. an artifact.
# SINCE THE SAME DAY'S FOLLOW-UP THAT GAP IS COVERED -- IN CI, NOT HERE:
# ``derived_across_modules`` (end of this file) resolves each call through the
# calling file's imports, so that collision cannot recur, and
# ``test_no_navigation_is_derived_through_another_module`` runs it over the
# whole tree wherever ``CI`` is set. This walk stays per file.
# THE CONVENTION IS A NAME, SO IT CUTS BOTH WAYS: a url BUILDER named
# ``linkedin_*`` would be convicted (none exists; the convention adds no
# finding on this tree), and a same-file summary matches its callees by bare
# name, so a page-returning function named like a common method (``get``,
# ``format``) would make every such call a source. Both fail loudly, never
# silently. Sanitisers are NOT honoured here:
# ``_SANITISERS`` were proven against urls, and the sibling page-text rule has
# already ruled that such a proof does not transfer to page text. A
# comprehension's target leaks into its enclosing scope (over-approximate);
# ``global`` and ``nonlocal`` writes are not followed (under-approximate); and
# within a scope the analysis is flow-insensitive.
# ---------------------------------------------------------------------------

#: CALLS WHOSE RETURN IS SOMETHING THE PAGE WROTE. The sibling page-text rule's
#: ``TEXT_CALLS`` exactly -- restated rather than imported because that module
#: imports this one -- and held equal to it by
#: ``test_the_reader_sources_are_the_page_text_rules``.
_PAGE_CALLS = frozenset({
    "inner_text",
    "text_content",
    "all_text_contents",
    "all_inner_texts",
    "input_value",
    "inner_html",
    "get_attribute",
    "get_property",
    "evaluate",
    "eval_on_selector",
    "eval_on_selector_all",
    "content",
    "text",
    "json",
    "accessible_name",
    "aria_snapshot",
})

#: A CALLEE WHOSE NAME SAYS IT READS A PAGE: the package's reader convention
#: (47 ``read_`` and 4 ``harvest_`` functions in ``dom.py`` alone) and the
#: ``linkedin_`` tools, whose return value is always an envelope built from a
#: reading. The last is what makes a SCRIPT composing two tools -- J 57 written
#: outside the server -- visible without reading another file.
_READER_NAME = re.compile(r"_?(?:read|harvest)_|linkedin_")

#: Container mutations that put a value INTO a name without binding it.
_ACCUMULATORS = frozenset({
    "append", "extend", "insert", "add", "update", "setdefault",
    "appendleft", "extendleft",
})

_SCOPE_NODES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)

#: The node classes ``_bindings`` answers for, so the reader walk can skip the
#: rest without asking. Held equal to what ``_bindings`` binds by
#: ``test_the_reader_walker_binds_the_shared_forms_and_two_more``.
_BINDING_NODES = (
    ast.Assign, ast.AnnAssign, ast.For, ast.AsyncFor, ast.ListComp,
    ast.SetComp, ast.GeneratorExp, ast.DictComp, ast.withitem, ast.NamedExpr,
)


class _Facts:
    """One expression, reduced ONCE, so every fixed point is set arithmetic.

    ``direct`` -- it reads the page itself or calls a reader-named function;
    ``names`` -- the names it reads; ``callees`` -- the bare names it calls,
    which become sources when a function of this file turns out to return page
    data. Both sets skip what the carve-outs skip: a comparison and a count.

    ``calls`` -- the same calls with their receiver, ``("", "f")`` for ``f()``
    and ``("m", "f")`` for ``m.f()``. Only the whole-tree complement reads it
    (see :func:`derived_across_modules`): it is what lets a call be resolved
    through the calling file's imports rather than matched by bare name. A call
    on anything but a plain name (``a.b.f()``, ``g().f()``) is not recorded.
    """

    __slots__ = ("direct", "names", "callees", "calls")

    def __init__(
        self, direct: bool, names: frozenset, callees: frozenset,
        calls: frozenset = frozenset(),
    ) -> None:
        self.direct = direct
        self.names = names
        self.callees = callees
        self.calls = calls

    def asks_the_page(
        self, tainted: set[str], returns_page: set[str],
        elsewhere: frozenset = frozenset(),
    ) -> bool:
        return (
            self.direct
            or not self.names.isdisjoint(tainted)
            or not self.callees.isdisjoint(returns_page)
            or not self.calls.isdisjoint(elsewhere)
        )


def _facts(node: ast.AST) -> _Facts:
    direct = False
    names: set[str] = set()
    callees: set[str] = set()
    calls: set[tuple[str, str]] = set()
    stack: list[ast.AST] = [node]
    while stack:
        child = stack.pop()
        if isinstance(child, ast.Compare):
            continue
        if isinstance(child, ast.Call):
            func = child.func
            if isinstance(func, ast.Name) and func.id in _COUNTING_CALLS:
                continue
            name = (
                func.id if isinstance(func, ast.Name)
                else func.attr if isinstance(func, ast.Attribute)
                else None
            )
            if isinstance(func, ast.Attribute) and (
                func.attr in _PAGE_CALLS or func.attr in _TAINTED_CALLS
            ):
                direct = True
            elif name is not None and _READER_NAME.match(name):
                direct = True
            elif name is not None:
                callees.add(name)
                if isinstance(func, ast.Name):
                    calls.add(("", name))
                elif isinstance(func.value, ast.Name):
                    calls.add((func.value.id, name))
        elif isinstance(child, ast.Name):
            names.add(child.id)
        elif isinstance(child, ast.Attribute) and child.attr in _TAINTED_ATTRS:
            direct = True
        stack.extend(ast.iter_child_nodes(child))
    return _Facts(direct, frozenset(names), frozenset(callees), frozenset(calls))


def _receiving(target: ast.AST):
    """The names a target PUTS A VALUE INTO -- never a key or an index."""
    if isinstance(target, ast.Name):
        yield target.id
    elif isinstance(target, (ast.Tuple, ast.List)):
        for element in target.elts:
            yield from _receiving(element)
    elif isinstance(target, ast.Starred):
        yield from _receiving(target.value)
    elif isinstance(target, (ast.Subscript, ast.Attribute)):
        yield from _receiving(target.value)


def _accumulations(node: ast.AST):
    """``(value, [container])`` for the mutations ``_bindings`` does not bind.

    Deliberately OUTSIDE ``_bindings``: that function is held identical to the
    page-text rule's by ``test_the_two_walkers_bind_the_same_forms``, and both
    of those walkers keep ``AugAssign`` blind on purpose. This walker is a third
    one with a different job, and its extra forms are pinned by
    ``test_the_reader_walker_binds_the_shared_forms_and_two_more``.
    """
    if isinstance(node, ast.AugAssign):
        yield node.value, [node.target]
    elif (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in _ACCUMULATORS
    ):
        for argument in list(node.args) + [k.value for k in node.keywords]:
            yield argument, [node.func.value]


def _own_nodes(scope: ast.AST):
    """Every node in ``scope``, stopping at nested scopes but yielding them.

    A nested scope's decorators, defaults and bases are evaluated in THIS
    scope, so they are walked here; its body is not.
    """
    body = [scope.body] if isinstance(scope, ast.Lambda) else list(scope.body)
    stack: list[ast.AST] = body
    while stack:
        node = stack.pop()
        yield node
        if isinstance(node, _SCOPE_NODES):
            if not isinstance(node, ast.Lambda):
                stack.extend(node.decorator_list)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                stack.extend(node.args.defaults)
                stack.extend(d for d in node.args.kw_defaults if d is not None)
            if isinstance(node, ast.ClassDef):
                stack.extend(node.bases)
                stack.extend(k.value for k in node.keywords)
            continue
        stack.extend(ast.iter_child_nodes(node))


def _parameters(scope: ast.AST) -> set[str]:
    if not isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        return set()
    args = scope.args
    out = {a.arg for a in args.posonlyargs + args.args + args.kwonlyargs}
    if args.vararg:
        out.add(args.vararg.arg)
    if args.kwarg:
        out.add(args.kwarg.arg)
    return out


class _ReaderScope:
    """One lexical scope: its bindings, returns, navigations and children."""

    __slots__ = ("node", "binds", "returns", "gotos", "children", "local")

    def __init__(self, node: ast.AST) -> None:
        self.node = node
        self.binds: list[tuple[_Facts, frozenset]] = []
        self.returns: list[_Facts] = []
        self.gotos: list[tuple[int, str, _Facts]] = []
        self.children: list["_ReaderScope"] = []
        local = _parameters(node)
        for child in _own_nodes(node):
            # DISPATCH ON TYPE FIRST. Asking both binding walkers about every
            # node built two generators per node and doubled this file's cost;
            # measured 4.9 s over 276 files before, see the lane G record.
            if isinstance(child, _BINDING_NODES):
                pairs = _bindings(child)
            elif isinstance(child, (ast.AugAssign, ast.Call)):
                pairs = _accumulations(child)
            else:
                pairs = ()
            for value, targets in pairs:
                receivers = frozenset(n for t in targets for n in _receiving(t))
                local |= receivers
                if value is not None:
                    self.binds.append((_facts(value), receivers))
            if isinstance(child, (ast.Return, ast.Yield, ast.YieldFrom)):
                if child.value is not None:
                    self.returns.append(_facts(child.value))
            elif (
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Attribute)
                and child.func.attr == "goto"
            ):
                arg = _url_arg(child)
                if arg is not None:
                    self.gotos.append((child.lineno, ast.unparse(arg), _facts(arg)))
            elif isinstance(child, _SCOPE_NODES):
                if not isinstance(child, ast.Lambda):
                    local.add(child.name)
                self.children.append(_ReaderScope(child))
        self.local = frozenset(local)


def reader_derived_navigations(tree: ast.AST) -> list[tuple[int, str]]:
    """Every ``goto`` whose address carries something a page returned.

    Two fixed points. Inside: a scope's taint, from its bindings, seeded with
    what its enclosing scope tainted minus the names it binds itself. Outside:
    the set of THIS file's functions whose return value asks the page, which
    turns every call to one into a source -- re-run until it stops growing.
    """
    root = _ReaderScope(tree)
    returns_page: set[str] = set()
    found: list[tuple[int, str]] = []
    for _ in range(10):
        before = len(returns_page)
        found, _asking = _reader_pass(root, returns_page)
        if len(returns_page) == before:
            break
    return sorted(set(found))


def _reader_pass(
    root: _ReaderScope, returns_page: set[str], elsewhere: frozenset = frozenset(),
) -> tuple[list[tuple[int, str]], set[int]]:
    """One walk of a file's scopes: the inner fixed point, once per scope.

    Grows ``returns_page`` (this file's page-returning function names) and
    returns the navigations that ask the page, plus the ids of the function
    scopes whose return value does. ``elsewhere`` is the whole-tree
    complement's only way in: the ``(receiver, name)`` calls in this file that
    resolve to a page-returning function in ANOTHER file. Empty, this is the
    per-file walk exactly.
    """
    found: list[tuple[int, str]] = []
    asking: set[int] = set()
    pending: list[tuple[_ReaderScope, frozenset]] = [(root, frozenset())]
    while pending:
        scope, inherited = pending.pop()
        tainted = set(inherited - scope.local)
        grew = True
        while grew:
            grew = False
            for facts, receivers in scope.binds:
                if not receivers <= tainted and facts.asks_the_page(
                    tainted, returns_page, elsewhere
                ):
                    tainted |= receivers
                    grew = True
        if isinstance(scope.node, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(
            r.asks_the_page(tainted, returns_page, elsewhere) for r in scope.returns
        ):
            returns_page.add(scope.node.name)
            asking.add(id(scope))
        for line, text, facts in scope.gotos:
            if facts.asks_the_page(tainted, returns_page, elsewhere):
                found.append((line, text))
        frozen = frozenset(tainted)
        pending.extend((child, frozen) for child in scope.children)
    return found, asking


def violations(source: str, label: str = "<source>") -> list[tuple[int, str]]:
    """Every ``goto`` in this source whose url is derived from a navigation.

    TAINT IS COLLECTED PER MODULE AND IN DOCUMENT ORDER, not per function.
    A closure that reads a ``landed`` from its enclosing scope is the exact
    shape both probes had -- ``_remember`` compared against a name bound
    outside it -- so a function-scoped analysis would have been blind to the
    thing it was written for.

    AND, SINCE 2026-09-24, every ``goto`` whose address carries what a READER
    returned -- see :func:`reader_derived_navigations`. The union, one entry
    per site: the url walk's findings are unchanged, and the reader walk adds
    only what the url walk could not see.
    """
    tree = ast.parse(source, filename=label)
    tainted = _tainted_names(tree)
    found: list[tuple[int, str]] = []
    for call in _goto_calls(tree):
        arg = _url_arg(call)
        if arg is None:
            continue
        if _is_tainted_expr(arg, tainted):
            found.append((call.lineno, ast.unparse(arg)))
    for site in reader_derived_navigations(tree):
        if site not in found:
            found.append(site)
    return sorted(found)


def output_violations(source: str, label: str = "<source>") -> list[tuple[int, str]]:
    """Every ``print`` or logging call handed something a navigation produced.

    THE SINK THAT HAD NO GUARD, AND IT HAD ALREADY FIRED THREE TIMES. On
    2026-09-03 the operator's vanity slug reached a transcript three separate
    ways: an allowlist refusal interpolating the url it refused, a disk ruling
    that pasted its own diagnostic, and a probe printing a landed path out of a
    file whose docstring promised it never printed a url. Each was caught by a
    DIFFERENT accident -- a raised exception, a tracked-file scan, a human
    reading output -- and none by an instrument.

    **A LEAK NEEDS A TAINTED VALUE AND A WAY OUT.** The taint half was already
    computed for the navigation rule; this adds the second way out, and the
    same engine answers both. One taint definition, two sinks, so the two
    cannot drift apart.

    WHAT THIS DOES NOT COVER, SAID PLAINLY RATHER THAN IMPLIED. Taint here
    means NAVIGATION-DERIVED -- a ``goto`` return, a ``.url``, anything bound to
    one. **A response BODY is not tainted by this rule**, so printing
    ``await response.text()`` would pass, and that is the richest identity in
    this package. It is left out deliberately: tainting it would flag
    ``len(payload)`` and every count taken off it, and a rule whose true
    positives arrive buried in false ones gets declared into uselessness. The
    body is guarded by design instead -- the probes hold no output path and
    emit counts -- and naming the gap is the honest alternative to implying it
    is covered.
    """
    tree = ast.parse(source, filename=label)
    tainted = _tainted_names(tree)
    found: list[tuple[int, str]] = []
    for call, sink in _sink_calls(tree):
        for argument in list(call.args) + [k.value for k in call.keywords]:
            if _is_tainted_expr(argument, tainted):
                found.append((call.lineno, "%s(%s)" % (sink, ast.unparse(argument))))
                break
    return sorted(found)


def _python_files() -> list[pathlib.Path]:
    out: list[pathlib.Path] = []
    for folder in SCANNED:
        out.extend(sorted((REPO / folder).glob("*.py")))
    return out


# ---------------------------------------------------------------------------
# The rule, on this repository
# ---------------------------------------------------------------------------


#: THE SITES THAT ARE STILL DERIVED, DECLARED RATHER THAN WAIVED.
#:
#: **EMPTY, AND IT WAS NOT EMPTY WHEN THIS FILE WAS WRITTEN.** The rule found a
#: third site on its first run, in shipped code rather than in a probe:
#: ``linkedin_my_profile(include_skills=True)`` parsed the operator's slug OUT
#: OF A LANDED URL and navigated to an address built from it. Safe -- the
#: allowlist admits ``/in/<member>/details/skills/`` -- and the same class,
#: because the aim came from the page rather than from this package.
#:
#: IT WAS DECLARED HERE FIRST, DELIBERATELY, and the holding position was the
#: right one: the fix was a GUESS until ``scripts/_probe_self_details_url.py``
#: ran live on 2026-09-03 and measured that ``/in/me/details/skills/`` is
#: served, returning 20 skill cards through the same harvest with the same
#: arguments. Then it was fixed, and the entry deleted.
#:
#: **THE DELETION IS THE MECHANISM WORKING.** The set is asserted rather than a
#: count or a skip, so fixing a declared site FAILS this file until its entry
#: goes -- the documentation of a defect cannot outlive the defect. That is
#: section 88's shape applied to an inventory, and it has now been exercised
#: once in each direction: the entry was forced in by a finding and forced out
#: by a fix.
#:
#: Leave it empty. A new derived navigation fails naming itself, and an entry
#: added here has to carry the same argument this one did.
#:
#: **EMPTY AGAIN SINCE 2026-09-24, AND THE SECOND ROUND WENT LIKE THE FIRST:
#: FORCED IN BY A FINDING, FORCED OUT BY A FIX.** The reader source (see
#: ``reader_derived_navigations``) found three routes on its first run, none of
#: them new code, all three reading HIS OWN ACTIVITY RAIL through
#: ``dom.read_own_activity_items`` and opening an item permalink built from a
#: urn the rail returned: ``linkedin_surface_census`` on its ``feed_item`` keys
#: (shipped since 2026-08-31, three days before this rule existed), and two
#: hand-run probes walking every item on the rail. They were declared while two
#: standing rules disagreed -- this file's, and the census's own refusal of a
#: caller-supplied urn as "an identifier this server never read".
#:
#: **THE RULING THAT SETTLED IT, delegated by the orchestrator 2026-09-24:
#: THE PAGE MAY VETO A NAVIGATION, NEVER SUPPLY ONE** (registered as
#: ``PAGE-MAY-VETO-NEVER-SUPPLY``, rulings batch 4). The item now comes from
#: the CALLER -- a tool argument, or a probe's command line -- and a read of his
#: own rail only VERIFIES it: an item that is not on the rail is refused and its
#: page never loaded. The address is built from the caller's value, and the
#: rail's answer reaches the navigation only as a boolean, which this engine
#: already treats as carrying nothing. So the rule is satisfied rather than
#: waived, and the three entries left with the code that needed them.
#:
#: **EMPTY A THIRD TIME, 2026-09-27: THE LAST ENTRY WAS DEBT, AND IT IS PAID.**
#: The live lane declared a fourth file of the same class at its merge of lane
#: G, before the ruling above existed: ``_probe_live_lane_session_1.py``, its
#: hand-run session-1 harness, opened two addresses built from the newest
#: activity id ``linkedin_my_activity_items`` returned for HIS OWN rail (the
#: post-summary capture for lane L1, and his own post's permalink for the
#: post-menu capture). The orchestrator's integration order of 2026-09-24 kept
#: it here as debt, pending its conversion before session 2. Converted in the
#: live lane's session-2 preparation, item (c): the caller names the post with
#: ``--activity``, and the rail only VETOES an id that is not his
#: (``activity_veto``). The entry left with the code that needed it -- the
#: mechanism above, a third time -- and the session-2 harness,
#: ``_probe_live_lane_session_2.py``, was written under the ruling from its
#: first line and never needed one.
KNOWN_DERIVED_NAVIGATIONS: dict[str, list[str]] = {
}


@pytest.mark.parametrize(
    "path", _python_files(), ids=lambda p: p.name
)
def test_no_navigation_is_aimed_at_a_url_the_browser_chose(path):
    """THE RULE. Every ``goto`` argument is a value this repository authored."""
    found = violations(path.read_text(encoding="utf-8"), path.name)
    declared = KNOWN_DERIVED_NAVIGATIONS.get(path.name, [])
    assert [expr for _line, expr in found] == declared, (
        "%s: derived-navigation sites are %s and the declared set is %s. "
        "A url that came from the page is a url the page chose, and handing "
        "one to the read boundary is what put the operator's profile slug in "
        "a traceback. If you ADDED one, navigate a module-level constant "
        "instead. If you FIXED one, delete its entry from "
        "KNOWN_DERIVED_NAVIGATIONS -- this failing is the point."
        % (path.name, found, declared)
    )


def test_every_declared_site_still_exists():
    """A DECLARATION FOR A SITE THAT IS GONE IS A COMMENT PRETENDING TO BE A
    CHECK.

    ``read_settings_surface`` is this repository's standing proof of what a
    stale "known hole" note becomes: dead for ten days with its own comment
    observing it was uncalled. An entry above must name a file that exists and
    a site that is really still there.
    """
    for name in KNOWN_DERIVED_NAVIGATIONS:
        matches = [p for p in _python_files() if p.name == name]
        assert matches, "%s is declared and is not a scanned file" % name
        found = violations(matches[0].read_text(encoding="utf-8"), name)
        assert found, (
            "%s is declared as having a derived navigation and has none. "
            "Delete the entry." % name
        )


def test_there_are_files_to_scan_and_gotos_among_them():
    """THE SWEEP PASSES VACUOUSLY ON AN EMPTY GLOB, so both halves are pinned.

    A rule asserted over zero files, or over files containing zero
    navigations, is a green test that checks nothing -- and this repository
    has already shipped one of those.
    """
    files = _python_files()
    assert len(files) > 10, files
    total = sum(
        len(list(_goto_calls(ast.parse(p.read_text(encoding="utf-8")))))
        for p in files
    )
    assert total >= 3, total


# ---------------------------------------------------------------------------
# Shown failing, and shown NOT failing, on synthetic source
# ---------------------------------------------------------------------------

_HEAD = "async def main(page):\n"


@pytest.mark.parametrize(
    "body, why",
    [
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    await BROWSER.goto(page, landed)\n",
            "the exact shape both probes shipped with",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    here = landed\n"
            "    await BROWSER.goto(page, here)\n",
            "taint survives a rename",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            '    await BROWSER.goto(page, landed + "/")\n',
            "taint survives being concatenated",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            '    await BROWSER.goto(page, f"{landed}?x=1")\n',
            "taint survives an f-string",
        ),
        (
            "    await BROWSER.goto(page, page.url)\n",
            "the address bar, read directly",
        ),
        (
            "    for response in seen:\n"
            "        await BROWSER.goto(page, response.url)\n",
            "a response's url, which is the browser's answer and not a plan",
        ),
        (
            "    await BROWSER.goto(page, await BROWSER.goto(page, X))\n",
            "a goto return passed straight back in",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    queue = [landed]\n"
            "    for u in queue:\n"
            "        await BROWSER.goto(page, u)\n",
            "A FOR TARGET IS A BINDING. Read a list of landed addresses, loop, "
            "navigate each -- and until 2026-09-20 this walker bound Assign and "
            "AnnAssign ONLY, so `u` was never tainted and the navigation was "
            "invisible to the rule written to catch exactly it",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    queue = [landed]\n"
            "    seen = [await BROWSER.goto(page, u) for u in queue]\n",
            "A COMPREHENSION TARGET IS A BINDING TOO, and here the sink is "
            "INSIDE the comprehension -- so `u` is the only route the taint can "
            "take, and a subtree walk of the enclosing assignment cannot reach "
            "the goto argument",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    async for u in following(landed):\n"
            "        await BROWSER.goto(page, u)\n",
            "AsyncFor binds exactly as For does, and every probe in this "
            "package is async -- treating one and not the other would leave the "
            "hole open in the dialect the code is actually written in",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    with holding(landed) as u:\n"
            "        await BROWSER.goto(page, u)\n",
            "`with ... as` binds. Included for PARITY with the sibling walker "
            "rather than on a measured site -- said plainly, because a case "
            "admitted on a shape nobody has seen is still a case, and pretending "
            "otherwise is how a list stops meaning anything",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    if (u := landed):\n"
            "        await BROWSER.goto(page, u)\n",
            "THE WALRUS BINDS, and guard-and-bind is the idiom it exists for -- "
            "`if (u := landed)` reads as a null check and is an assignment",
        ),
    ],
)
def test_it_goes_red_on_a_derived_navigation(body, why):
    found = violations(_HEAD + body)
    assert found, why


@pytest.mark.parametrize(
    "body, why",
    [
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    await BROWSER.goto(page, SELF_PROFILE_URL)\n",
            "THE SANCTIONED FORM, and the one both probes now use: pass 1 keeps "
            "its landed url for the auth-wall check and pass 2 navigates the "
            "constant again",
        ),
        (
            '    await BROWSER.goto(page, BASE_URL + "/in/me/")\n',
            "a template built from a module constant",
        ),
        (
            '    await BROWSER.goto(page, f"{BASE_URL}/jobs/view/{job_id}/")\n',
            "a job id is a caller's argument, not a url the browser chose",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            '    if "/login" in landed:\n'
            "        return\n",
            "READING a landed url is fine -- the rule is about navigating to "
            "one, and the auth-wall check must stay possible",
        ),
        (
            '    for u in (BASE_URL + "/in/me/", BASE_URL + "/jobs/"):\n'
            "        await BROWSER.goto(page, u)\n",
            "THE PAIR TO THE LOOP RED, and the reason binding a for target is "
            "not the same as flagging every loop: a sweep over urls this "
            "repository authored is the sanctioned way to visit several pages",
        ),
        (
            "    landed = await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "    for i in range(len(landed)):\n"
            '        await BROWSER.goto(page, f"{BASE_URL}/x/{i}/")\n',
            "len() IS A COUNT, so an index derived from one carries nothing. The "
            "counting carve-out has to survive the new bindings or the rule "
            "starts forbidding its own remedy",
        ),
        (
            "    async for u in planned(SEARCH_URL):\n"
            "        await BROWSER.goto(page, u)\n",
            "the async pair: iterating a plan this repository built is the "
            "sanctioned shape and must stay writable",
        ),
        (
            "    with holding(SEARCH_URL) as u:\n"
            "        await BROWSER.goto(page, u)\n",
            "the `with` pair, over a module constant",
        ),
        (
            "    if (u := SEARCH_URL):\n"
            "        await BROWSER.goto(page, u)\n",
            "the walrus pair -- binding is not derivation, and a walrus over a "
            "constant is a constant",
        ),
    ],
)
def test_it_stays_green_on_a_url_this_repository_authored(body, why):
    """THE OTHER DIRECTION, and it is the half that keeps the rule usable.

    A checker that flagged every ``goto`` would pass every red case above
    while making the sanctioned form unwritable -- a guard that forbids the
    fix is worse than no guard, because the next author deletes it.
    """
    assert violations(_HEAD + body) == [], why


#: OUTPUT SITES THAT HAND A NAVIGATION-DERIVED VALUE TO A PRINT.
#:
#: **EIGHT, ALL FOUND BY THIS RULE'S FIRST RUN, NONE PREVIOUSLY KNOWN.** Every
#: one is a hand-run diagnostic probe printing the url it landed on, and every
#: one is the shape of the third slug leak: a value the browser chose, handed
#: to an output sink, in a file that never claimed to be careful about it.
#:
#: WHY THEY ARE DECLARED AND NOT FIXED. The tempting argument is that these
#: probes land on RESOURCE paths -- /feed/following/, a job url, a preferences
#: page -- so their urls carry no identity. **That is the exact argument that
#: produced the third leak.** "Paths are safe" was never the rule; "these paths
#: are safe" was, and not one of these eight has been checked. Fixing them on
#: the assumption would be repeating this morning's mistake across more files.
#:
#: So they are declared, which states the truth: a rule now sees them, nobody
#: has measured what they emit, and the declaration makes that visible instead
#: of latent. Fixing one -- print a RELATION, or route it through a proven
#: redactor as ``_probe_messaging`` already does -- forces its entry out.
#: THE NINTH ENTRY IS NOT A NINTH LEAK, AND SAYING SO IS THE POINT.
#:
#: ``_probe_job_search_filter_params.py`` line 1295 is ``print(text)`` inside
#: a nested ``emit`` helper whose PARAMETER is called ``text``. It became
#: visible on 2026-09-20 when this walker learned that a ``for`` target
#: binds, because line 964 of the same module does::
#:
#:     for text in _key_kept_lines(parameter, kept_reading):
#:
#: and ``kept_reading`` was already tainted. Taint here is BY NAME AND PER
#: MODULE -- a deliberate over-approximation, argued in ``_tainted_names``
#: -- so one module-level ``text`` taints every ``text``, including an
#: unrelated parameter three hundred lines away.
#:
#: **WHAT THE SITE ACTUALLY EMITS WAS MEASURED, NOT ASSUMED**, which is the
#: difference between this entry and the eight below it. ``_key_kept_lines``
#: returns the parameter literal this file asked for, two integers
#: (``asked_chars``, ``landed_chars``, both ``len``), two booleans rendered
#: as YES/NO and IS/IS NOT, and an occurrence count. ``_key_kept`` builds
#: ``raw_values`` and ``decoded`` off the landed query and returns NEITHER.
#: No landed value leaves it.
#:
#: **SO WHY DECLARE IT RATHER THAN CALL IT CLEAN?** Because the clean route
#: is ``_SANITISERS``, and that list has a bar: a function must SHIP WITH
#: THE TEST THAT PROVES ITS CONTRACT. ``_redact`` was admitted on the
#: strength of its name and turned out to have no rule at all. My reading
#: of ``_key_kept_lines`` is a reading, not an instrument, and a reading is
#: exactly what ``_redact`` had. The declaration states the truth available
#: today: a rule sees this site, its emission has been read and looks
#: clean, and nothing yet PROVES it. Admitting it to ``_SANITISERS`` with
#: its own both-directions proof is the follow-up, and it is a silencing
#: change, so it goes through the pin test rather than through here.
#:
#: THE ONE REPAIR THAT IS NOT ALLOWED is renaming the loop variable at line
#: 964 to clear the red. That tunes the instrument's input until it agrees
#: with the holder, and the leak class would be back the next time two
#: scopes happened to pick the same word.
KNOWN_TAINTED_OUTPUT: dict[str, list[str]] = {
    "_capture_toggle_states.py": [
        "print(f'    final url : {page.url}')",
    ],
    "_probe_apply_flow.py": [
        "print(f'    landed  {page.url}')",
    ],
    "_probe_apply_route_screen.py": [
        "print(f'  {job_id}  EXPIRED (redirected to {landed[:70]})')",
    ],
    "_probe_follow_on_posting.py": [
        "print(f'    final url: {page.url}   pre {len(pre)}  hyd {len(hyd)}')",
    ],
    "_probe_following.py": [
        "print(f'    final url: {page.url}')",
    ],
    "_probe_in_progress.py": [
        "print(f'    landed {page.url}')",
    ],
    "_probe_interests.py": [
        "print(f'    final url: {page.url}')",
    ],
    "_probe_job_search_filter_params.py": [
        "print(text)",
    ],
    "_probe_manage_pages_both.py": [
        "print(f'    final url: {page.url}')",
    ],
}


@pytest.mark.parametrize("path", _python_files(), ids=lambda p: p.name)
def test_no_navigation_derived_value_reaches_an_output_sink(path):
    """THE SECOND SINK, AND THE ONE THAT HAD NO GUARD AT ALL.

    Three slug leaks in one day, each found by a different accident and none by
    an instrument. A leak needs a tainted value AND a way out; the taint half
    was already computed for the navigation rule, and this is the other way
    out. The same engine answers both, so the two cannot drift.
    """
    found = output_violations(path.read_text(encoding="utf-8"), path.name)
    declared = KNOWN_TAINTED_OUTPUT.get(path.name, [])
    assert [what for _line, what in found] == declared, (
        "%s: tainted output sites are %s and the declared set is %s. A value "
        "the browser chose, handed to a print, is how the operator's slug "
        "reached a transcript three times. If you ADDED one, emit a RELATION "
        "or a count instead. If you FIXED one, delete its entry -- this "
        "failing is the point." % (path.name, found, declared)
    )


def test_every_declared_output_site_still_exists():
    """A declaration for a site that is gone is a comment pretending to check."""
    for name in KNOWN_TAINTED_OUTPUT:
        matches = [p for p in _python_files() if p.name == name]
        assert matches, "%s is declared and is not a scanned file" % name
        found = output_violations(matches[0].read_text(encoding="utf-8"), name)
        assert found, "%s is declared and has no tainted output. Delete it." % name


@pytest.mark.parametrize(
    "body, why",
    [
        ("    print(page.url)\n", "the address bar, printed bare"),
        (
            "    landed = await BROWSER.goto(page, X)\n    print(landed)\n",
            "a goto return, printed",
        ),
        (
            "    landed = await BROWSER.goto(page, X)\n"
            '    print(f"landed at {landed}")\n',
            "and inside an f-string",
        ),
        (
            "    landed = await BROWSER.goto(page, X)\n    logger.info(landed)\n",
            "a logging call is a sink too",
        ),
        (
            "    landed = await BROWSER.goto(page, X)\n    print(landed[:70])\n",
            "a SLICE of a url is still a url",
        ),
        (
            "    landed = await BROWSER.goto(page, X)\n"
            "    print(_member_path(landed))\n",
            "A MEMBER PATH IS AN IDENTITY. _member_path is deliberately not a "
            "sanitiser, and this is the third leak's exact shape",
        ),
        (
            "    landed = await BROWSER.goto(page, X)\n"
            "    for u in [landed]:\n"
            "        print(u)\n",
            "THE SAME HOLE AT THE OTHER SINK, because both sinks read ONE taint "
            "set: a loop variable carrying a landed url into a print",
        ),
        (
            "    landed = await BROWSER.goto(page, X)\n"
            "    queue = [landed]\n"
            "    [logger.info(u) for u in queue]\n",
            "A COMPREHENSION TARGET AT THIS SINK, and the shape matters: the "
            "sink is INSIDE the comprehension. `print(next(u for u in [landed]))` "
            "was tried first and was ALREADY red -- the iterable sits in the "
            "same expression as the sink, so the subtree walk reached `landed` "
            "without ever needing the binding. A red that passes for the wrong "
            "reason proves nothing",
        ),
    ],
)
def test_output_goes_red_on_a_navigation_derived_value(body, why):
    assert output_violations(_HEAD + body), why


@pytest.mark.parametrize(
    "body, why",
    [
        (
            "    landed = await BROWSER.goto(page, X)\n"
            "    print(_shape_of(landed, X))\n",
            "THE REPAIR MUST STAY WRITABLE -- a relation between the address "
            "asked for and the one returned carries neither",
        ),
        (
            "    landed = await BROWSER.goto(page, X)\n"
            '    print("/login" in landed)\n',
            "an auth-wall check yields a BOOLEAN, and every probe here makes one",
        ),
        (
            "    landed = await BROWSER.goto(page, X)\n"
            '    walled = "/login" in landed\n'
            "    print(walled)\n",
            "and the boolean does not become tainted by being named",
        ),
        (
            "    print(len(payload))\n",
            "a COUNT is the discipline this package uses instead of printing",
        ),
        (
            "    print(needle)\n",
            "THE OPERATOR'S OWN NEEDLE. He supplied it, it was in this process "
            "before any page loaded, and a rule that forbade echoing it would "
            "forbid telling him what he asked for",
        ),
        ("    print(response.status)\n", "a status code is not a url"),
        (
            '    for u in (BASE_URL + "/a/", BASE_URL + "/b/"):\n'
            "        print(u)\n",
            "THE PAIR TO THE LOOP RED AT THIS SINK. A loop over constants this "
            "repository wrote is not a leak, and reporting one must stay "
            "writable after the bindings widen",
        ),
    ],
)
def test_output_stays_green_on_a_value_that_carries_nothing(body, why):
    """THE OTHER DIRECTION, and it is what keeps the rule from being deleted.

    A checker that flagged every print would pass all six red cases above while
    making the repair, the auth-wall check and the counts unwritable. A guard
    that forbids the fix does not survive its first inconvenient morning.
    """
    assert output_violations(_HEAD + body) == [], why


def test_a_sanitiser_entry_is_a_claim_about_a_contract():
    """PINNED, because the set is the one place this rule can be defeated.

    Adding a name to ``_SANITISERS`` silences every site that calls it. THREE
    entries today, each earned: ``_shape_of`` returns a relation, ``_redact``
    has its own both-directions test file, ``_relation`` was admitted WITH the
    test that proves it, and ``_why_refused`` follows that precedent rather
    than ``_redact``'s original one -- see
    ``test_why_refused_returns_only_its_own_literals``, which runs it over
    urls carrying every identifying fragment and asserts none survives, plus a
    control that it DISCRIMINATES rather than returning one literal for
    everything.

    **THE FOURTH ENTRY EXISTS SO A PROBE CAN SAY WHY A LANDING WAS REFUSED
    WITHOUT PRINTING THE LANDED ADDRESS** -- and a landed address on that
    surface can carry his vanity slug, which is the one string this whole
    apparatus exists to keep out of files.

    ``_member_path`` is NOT there and must not be -- it returns a path, and a
    member path is an identity. That single distinction is the whole of the
    third leak.

    **THIS PIN IS THE REVIEW MOMENT AND IT WORKED:** adding the entry turned
    this test red, which is how a silencing change gets looked at instead of
    landing quietly.
    """
    assert _SANITISERS == frozenset(
        {"_shape_of", "_redact", "_relation"}
    ), _SANITISERS
    assert "_member_path" not in _SANITISERS
    assert "_path_of" not in _SANITISERS


def test_the_two_walkers_bind_the_same_forms():
    """THE CHECK THAT DID NOT EXIST, AND ITS ABSENCE IS WHY THIS WAS A BUG.

    The page-text guard forked from this engine, found the loop-binding hole
    while red-proofing itself, fixed it, and WROTE IN ITS OWN DOCSTRING that
    "the same hole exists in the url rule for a list of landed addresses".
    That sentence sat in the repository, true and unenforced, while this
    file went on missing every ``for`` target. **A ruling that is only prose
    is section 90's defect** -- this file says so at the top about its own
    subject -- and a sibling's finding written only in a sibling's docstring
    is the same failure between two files.

    WHAT IS ASSERTED IS SYNTAX ONLY. The two walkers are NOT one engine and
    must not be made one: their taint sources differ (``goto`` and ``.url``
    here, sixteen text readers there), and their sanitiser sets differ
    (three entries here, a deliberately EMPTY one there, which is that
    file's finding rather than a gap). ``_bindings`` knows nothing about
    taint -- it answers "does this node bind a name", which has one correct
    answer -- so it is the part that CAN be identical, and this is where
    that is enforced instead of hoped for.

    THE NEGATIVE HALF IS THE HONEST HALF. Four forms neither walker binds
    are pinned ABSENT by name, so "we do not handle ``except ... as``" is a
    statement this file makes out loud rather than a silence a reader has to
    infer. The fixture is asserted to CONTAIN all four first -- otherwise
    the four absences are four assertions that cannot fail.
    """
    import test_page_text_is_never_printed as text_rule

    fixture = (
        "a = SRC\n"
        "b: str = SRC\n"
        "for c in SRC:\n    pass\n"
        "async def go():\n    async for d in SRC:\n        pass\n"
        "e = [f for f in SRC]\n"
        "g = {h for h in SRC}\n"
        "i = (j for j in SRC)\n"
        "k = {m: n for m, n in SRC}\n"
        "with SRC as o:\n    pass\n"
        "if (p := SRC):\n    pass\n"
        "try:\n    pass\nexcept SRC as q:\n    pass\n"
        "r = SRC\nr += SRC\n"
        "def s(t, u=SRC):\n    global v\n    v = t\n"
    )
    tree = ast.parse(fixture)

    def bound(fn):
        out = set()
        for node in ast.walk(tree):
            for _value, targets in fn(node):
                for target in targets:
                    for name in ast.walk(target):
                        if isinstance(name, ast.Name):
                            out.add((type(node).__name__, name.id))
        return out

    def classes(fn):
        return {
            type(node).__name__
            for node in ast.walk(tree)
            for _ in fn(node)
        }

    mine, theirs = bound(_bindings), bound(text_rule._bindings)
    assert mine == theirs, (
        "the two walkers no longer bind the same names. only in the url "
        "rule: %s ; only in the page-text rule: %s. Whichever gained a "
        "form, the other is now blind to it -- carry it across rather than "
        "widening this assertion." % (sorted(mine - theirs), sorted(theirs - mine))
    )
    assert len(mine) >= 12, (
        "TWO EMPTY SETS AGREE. The fixture stopped exercising the walkers, "
        "so the equality above proves nothing: %s" % sorted(mine)
    )
    assert classes(_bindings) == {
        "Assign",
        "AnnAssign",
        "For",
        "AsyncFor",
        "ListComp",
        "SetComp",
        "GeneratorExp",
        "DictComp",
        "withitem",
        "NamedExpr",
    }, sorted(classes(_bindings))

    present = {type(node).__name__ for node in ast.walk(tree)}
    for form in ("ExceptHandler", "AugAssign", "Global", "arg"):
        assert form in present, (
            "the fixture no longer contains a %s, so asserting that neither "
            "walker binds one is an assertion that cannot fail" % form
        )
        assert form not in classes(_bindings), (
            "%s is now bound here and not in the sibling -- that is the "
            "divergence this test exists to stop. Carry it across, update "
            "this list, and say in the commit what it can now see" % form
        )


def test_the_checker_reads_both_goto_arities():
    """``BROWSER.goto(page, url)`` and ``page.goto(url)`` both carry a url.

    Pinned because the argument POSITION differs between them, and a checker
    that only understood one would be silently blind to half the call sites
    while reporting a clean scan.
    """
    assert violations(_HEAD + "    await page.goto(page.url)\n")
    assert violations(_HEAD + "    await BROWSER.goto(page, page.url)\n")
    assert violations(_HEAD + "    await BROWSER.goto(page, url=page.url)\n")


# ---------------------------------------------------------------------------
# THE PROOF BEHIND THE THIRD SANITISER ENTRY.
#
# _redact was admitted to _SANITISERS on the strength of its NAME and turned
# out to have no slug rule at all -- it returned a vanity url byte-identical
# while this list told every other check that its result carried nothing. So a
# new entry ships with the test that verifies the promise.
# ---------------------------------------------------------------------------

#: Urls carrying every identifying part a LinkedIn address can hold. All
#: invented: the slug is two words nobody is called, the token is not a real
#: member token prefix, and the digit runs are sequential.
_IDENTIFYING_FRAGMENTS = (
    "a-made-up-slug",
    # A URN WITH A FIVE-DIGIT ID, RESHAPED RATHER THAN DECLARED, per the
    # standing order in test_no_committed_identity.py: an entry in
    # DECLARED_PLANTS tolerates a shape in a file forever, so reach for it
    # last. The first spelling here was urn:li:fsd_profile:<a word>, which
    # fires the opaque-urn class. This one carries no identifier shape at all
    # -- URN_ID_SHAPE reads six digits or more -- and it exercises the
    # identical branch of _relation, which splits paths and never inspects a
    # urn's contents.
    "urn:li:activity:12345",
    "123456789012345",
    "2-abcdefabcdef",
)


def _relation_sources() -> list[tuple[str, str, str]]:
    """Every ``_relation`` in ``scripts/``: file name, source text, body dump.

    Read off disk with the AST rather than imported, because importing a probe
    would pull in the browser module for a test that only wants one pure
    function.
    """
    found: list[tuple[str, str, str]] = []
    for path in sorted((REPO / "scripts").glob("*.py")):
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "_relation":
                body = [
                    child for child in node.body
                    if not (
                        isinstance(child, ast.Expr)
                        and isinstance(child.value, ast.Constant)
                    )
                ]
                found.append(
                    (
                        path.name,
                        ast.get_source_segment(text, node) or "",
                        "\n".join(ast.dump(c) for c in body),
                    )
                )
    return found


def test_the_relation_sanitiser_cannot_reconstruct_its_input():
    """ALL THREE BRANCHES, against every fragment a url can carry.

    The entry in :data:`_SANITISERS` is a claim that nothing of either input
    survives into the result. This is the thing that checks it, and it fails
    the moment somebody widens ``_relation`` to interpolate a path, a host or
    a query -- which is exactly the widening that would look harmless.
    """
    sources = _relation_sources()
    assert sources, "no _relation found in scripts/ -- the entry is dead"

    namespace: dict[str, object] = {}
    exec(
        compile(
            "from urllib.parse import urlsplit\n" + sources[0][1],
            "<relation>",
            "exec",
        ),
        namespace,
    )
    relation = namespace["_relation"]

    base = "https://www.linkedin.com"
    slug, urn, digits, thread = _IDENTIFYING_FRAGMENTS
    cases = [
        (f"{base}/in/{slug}/", f"{base}/in/{slug}/"),
        (f"{base}/messaging/thread/{thread}/", f"{base}/messaging/"),
        (f"{base}/in/{slug}/", f"{base}/in/me/"),
        (f"{base}/feed/update/{urn}/", f"{base}/feed/?q={digits}"),
    ]
    branches = set()
    for landed, asked in cases:
        result = relation(landed, asked)
        branches.add(result.split(",")[0])
        for fragment in _IDENTIFYING_FRAGMENTS:
            assert fragment not in result, (result, fragment)
        assert "linkedin.com" not in result, result
        assert "/in/" not in result, result

    assert branches == {"SERVED", "REDIRECTED"}, branches


def _relation_arity(filename: str) -> int:
    """How many arguments that file's ``_relation`` takes. Parsed, not read."""
    path = REPO / "scripts" / filename
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "_relation":
            args = node.args
            return len(args.posonlyargs) + len(args.args)
    return -1


def test_every_relation_definition_is_byte_identical():
    """Two standalone probes, one contract. They cannot drift apart.

    Both groups/events probes define ``_relation`` rather than importing it --
    scripts here are standalone by design -- so the risk this replaces is a
    fix landing in one copy and not the other while the sanitiser entry
    vouches for both.
    """
    sources = _relation_sources()
    assert len(sources) >= 2, sources
    bodies = {body for _name, _text, body in sources}

    # THE MESSAGE DISTINGUISHES DRIFT FROM IMPERSONATION, and it did not until
    # 2026-09-19. It said the copies had DRIFTED and listed every file holding
    # one -- which points the reader at making them identical. That was the
    # WRONG REPAIR for the case that actually fired: a probe had defined a
    # DIFFERENT FUNCTION under this name, one argument instead of two, its own
    # return vocabulary. Different arity is not drift, and "make them
    # identical" would have rewritten somebody's working function to satisfy a
    # test.
    #
    # **A GUARD WHOSE SUGGESTED FIX WOULD LAND AND CLEAR THE RED IS WORSE THAN
    # A SILENT ONE**, because the red goes away and the defect does not. So
    # the arities are reported alongside the bodies: a split in ARITY says
    # impersonation and the repair is a RENAME; a split with matching arity
    # says drift and the repair is to reconcile them.
    if len(bodies) != 1:
        by_arity = {}
        for name, _text, body in sources:
            by_arity.setdefault(_relation_arity(name), []).append(name)
        assert len(bodies) == 1, (
            "`_relation` has %d distinct bodies. Grouped by ARITY: %s. "
            "SAME arity in more than one group means the copies have DRIFTED "
            "and the repair is to reconcile them. A group with a DIFFERENT "
            "arity is not a copy at all -- it is a different function wearing "
            "a guarded name, and the repair is a RENAME, not reconciliation. "
            "Renaming vouches for nothing, which is why it is available to "
            "anyone; enrolling asserts the contract and belongs to its author."
            % (len(bodies), {k: sorted(v) for k, v in by_arity.items()})
        )


# ---------------------------------------------------------------------------
# ``_why_refused`` -- admitted to _SANITISERS 2026-09-19, WITH ITS CONTRACT.
#
# ``_redact`` was once admitted to this list on the strength of its NAME and
# turned out to carry no slug rule at all. ``_relation`` was then admitted with
# the test that proves it. This follows that precedent rather than the first
# one: the entry above is worth nothing without the assertion below.
# ---------------------------------------------------------------------------


def _why_refused_source() -> str:
    """The one definition, lifted from the sweep probe."""
    path = REPO / "scripts" / "_probe_landed_address_sweep.py"
    text = path.read_text(encoding="utf-8")
    start = text.index("def _why_refused(")
    end = text.index("\nasync def ", start)
    return text[start:end]


def test_why_refused_returns_only_its_own_literals() -> None:
    """It reads a url and returns a RULE. No part of the url may survive.

    The function exists so a probe can say WHY a landing was refused without
    printing the landed address -- and a landed address on this surface can
    carry his vanity slug, which is the single string the identity apparatus
    exists to keep out of files and transcripts.

    **SO THE CLAIM IS NOT "it usually returns a constant".** It is that NO
    INPUT produces a return carrying any part of that input, and this runs the
    adversarial ones.
    """
    from linkedin_server import readonly  # imported here: the rest of
    # this file is pure AST work and must not need the package.
    namespace: dict[str, object] = {"readonly": readonly}
    exec(compile(_why_refused_source(), "<why_refused>", "exec"), namespace)
    why_refused = namespace["_why_refused"]

    base = "https://www.linkedin.com"
    slug, urn, digits, thread = _IDENTIFYING_FRAGMENTS
    cases = [
        base + "/in/" + slug + "/",
        base + "/in/" + slug + "/details/recommendations/",
        base + "/feed/update/" + urn + "/",
        base + "/messaging/thread/" + thread + "/",
        base + "/jobs/view/" + digits + "/",
        base + "/jobs/collections/recommended",
        base + "/feed/",
        base + "/in/me/edit/",
        "",
        "not-a-url-at-all",
    ]
    seen = set()
    for url in cases:
        result = why_refused(url)
        seen.add(result.split(" ")[0])
        assert isinstance(result, str)
        for fragment in _IDENTIFYING_FRAGMENTS:
            assert fragment not in result, (result, fragment)
        assert "linkedin.com" not in result, result
        assert "/in/" not in result, result
        assert slug not in result, result

    # THE CONTROL: it must actually DISCRIMINATE. A function that returned one
    # literal for everything would pass every assertion above and be useless,
    # which is the shape ``_redact`` was admitted in.
    assert len(seen) >= 2, (
        "_why_refused returned the same verdict for every case, including an "
        "admitted address and a substring-banned one. A sanitiser that cannot "
        "tell them apart is not reporting a rule."
    )


# ---------------------------------------------------------------------------
# THE THIRD SOURCE: A VALUE A READER RETURNED -- shown failing, then fixed.
#
# Added 2026-09-24 (lane G). Until then the engine tainted a ``goto`` return
# and a ``.url`` and nothing else, and its own docstring named page content as
# a deliberate gap. Lane L3 built ``J 57`` on exactly that gap: one tracker
# load, the job ids read off it, then one ``/jobs/view/<id>`` load per id. The
# guard was green on it and would have stayed green; a human reading the diff
# against this file's text withdrew it (``_audit/2026-09-23-lane-l3-jobs.md``
# section 2.3). The plants below are that route, taken from the withdrawn
# commit and trimmed, and the shapes it could have been written in instead.
# ---------------------------------------------------------------------------

#: The withdrawn ``J 57`` route, trimmed to its flow and otherwise VERBATIM --
#: including the comment its author wrote above the navigation, which is the
#: argument this rule exists to refuse. Digits proven by ``isdigit`` are still
#: digits the PAGE chose.
_J57_ROUTE = (
    "async def linkedin_tracked_job_proximity(stage: int = 0, limit: int = 5):\n"
    "    token, label, surface = _TRACKED_STAGES[stage]\n"
    "    try:\n"
    "        tracker = await _read_tracker(\n"
    "            token, tab_label=label, limit=limit, surface=surface\n"
    "        )\n"
    "    except Exception as exc:\n"
    "        return _error(exc)\n"
    "    rows = tracker.get('results') or []\n"
    "    ids: list[str] = []\n"
    "    for row in rows:\n"
    "        job_id = str(row.get('job_id') or '')\n"
    "        if job_id.isdigit() and len(job_id) >= 6 and job_id not in ids:\n"
    "            ids.append(job_id)\n"
    "    jobs = []\n"
    "    for job_id in ids[:limit]:\n"
    "        entry = {'job_id': job_id, 'state': 'posting_unread'}\n"
    "        try:\n"
    "            # Built from digits proven above, exactly as linkedin_job_detail\n"
    "            # builds it: nothing the page chose reaches the url.\n"
    "            async with BROWSER.session() as page:\n"
    "                final_url = await BROWSER.goto(page, f'{BASE_URL}/jobs/view/{job_id}')  # J57\n"
    "                assert_not_authwall(final_url, surface='job posting')\n"
    "                reading = await dom.read_job_posting(page)\n"
    "            entry['proximity'] = reading['detail'].get('proximity')\n"
    "        except Exception as exc:\n"
    "            entry['error'] = type(exc).__name__\n"
    "        jobs.append(entry)\n"
    "    return {'ok': True, 'jobs': jobs}\n"
)

#: The legitimate twin, in the SAME module, with a parameter of the SAME name.
#: This is what the J 57 route's comment claimed to be: an address built from
#: an id the CALLER supplied. It must stay green beside the route it resembles.
_CALLER_SUPPLIED = (
    "async def linkedin_job_detail(job_id: str):\n"
    "    async with BROWSER.session() as page:\n"
    "        final_url = await BROWSER.goto(page, f'{BASE_URL}/jobs/view/{job_id}')  # CALLER\n"
    "        assert_not_authwall(final_url, surface='job posting')\n"
    "        reading = await dom.read_job_posting(page)\n"
    "    return {'detail': reading['detail']}\n"
)


def _marked_line(source: str, marker: str) -> int:
    lines = [i for i, text in enumerate(source.splitlines(), 1) if text.endswith(marker)]
    assert len(lines) == 1, (marker, lines)
    return lines[0]


@pytest.mark.parametrize(
    "source, why",
    [
        (
            _J57_ROUTE,
            "THE WITHDRAWN ROUTE. Ids read off the tracker through a reader, then "
            "one navigation per id. Green under the url-only engine",
        ),
        (
            _J57_ROUTE.replace("for job_id in ids[:limit]:", "for jid in ids[:limit]:")
            .replace("{'job_id': job_id,", "{'job_id': jid,")
            .replace("/jobs/view/{job_id}'", "/jobs/view/{jid}'"),
            "THE SAME ROUTE WITH THE VISITING LOOP RENAMED. Now the only thing "
            "carrying the page's ids to the navigation is `ids.append(job_id)`, "
            "a mutation rather than a binding",
        ),
        (
            _J57_ROUTE.replace("_read_tracker(", "_tracker_rows(")
            + "\nasync def _tracker_rows(stage, *, tab_label, limit, surface):\n"
            "    async with BROWSER.session() as page:\n"
            "        await BROWSER.goto(page, TRACKER_URL)\n"
            "        records = await page.evaluate(CARDS_JS)\n"
            "    return {'results': records}\n",
            "THE READER RENAMED OUT OF THE CONVENTION. Only the helper's own "
            "return value says it came from a page",
        ),
        (
            _HEAD + "    reading = await dom.read_own_activity_items(page)\n"
            "    for urn in reading['items']:\n"
            "        await BROWSER.goto(page, ITEM_PERMALINK_URL.format(urn=urn))\n",
            "a package reader's output, one navigation per identifier it returned",
        ),
        (
            _HEAD + "    hrefs = await page.evaluate(HREFS_JS)\n"
            "    for href in hrefs:\n"
            "        await BROWSER.goto(page, href)\n",
            "evaluate returns whatever the page's own script produced",
        ),
        (
            _HEAD + "    href = await page.locator(NEXT).get_attribute('href')\n"
            "    await BROWSER.goto(page, BASE_URL + href)\n",
            "an attribute the page wrote, concatenated onto a constant",
        ),
        (
            _HEAD + "    result = await server.linkedin_saved_jobs()\n"
            "    for row in result['results']:\n"
            "        await BROWSER.goto(page, f\"{BASE_URL}/jobs/view/{row['job_id']}/\")\n",
            "A SCRIPT COMPOSING TWO TOOLS -- J 57 written outside the server, "
            "the shape a probe would take",
        ),
        (
            _HEAD + "    rows = await dom.harvest_linked_cards(page, href_pattern=dom.JOB_HREF)\n"
            "    async def visit():\n"
            "        for row in rows:\n"
            "            await BROWSER.goto(page, row['href'])\n"
            "    await visit()\n",
            "a closure visiting what its enclosing scope read",
        ),
        (
            _HEAD + "    reading = await dom.read_own_activity_items(page)\n"
            "    urns = []\n"
            "    for item in reading['items']:\n"
            "        urns += [item]\n"
            "    for u in urns:\n"
            "        await BROWSER.goto(page, ITEM_PERMALINK_URL.format(urn=u))\n",
            "an augmented assignment accumulating what a reader returned",
        ),
        (
            "async def _land(page):\n"
            "    return await BROWSER.goto(page, SELF_PROFILE_URL)\n"
            "\n" + _HEAD + "    landed = await _land(page)\n"
            "    await BROWSER.goto(page, landed)\n",
            "A LANDED URL RETURNED THROUGH A HELPER. The url-only engine taints a "
            "goto's return only where the goto is written, so one function "
            "boundary hid the exact shape the rule was built for",
        ),
    ],
    ids=[
        "j57-verbatim",
        "j57-visit-loop-renamed",
        "j57-reader-renamed",
        "dom-reader-per-urn",
        "evaluate-hrefs",
        "get-attribute-href",
        "script-composes-two-tools",
        "closure-over-a-reading",
        "augassign-accumulation",
        "landed-url-through-a-helper",
    ],
)
def test_it_goes_red_on_a_value_a_reader_returned(source, why):
    assert violations(source), why


@pytest.mark.parametrize(
    "source, why",
    [
        (
            _CALLER_SUPPLIED,
            "THE LEGITIMATE TWIN. The caller supplied the id, and the reader "
            "runs only after the navigation it could not have chosen",
        ),
        (
            _HEAD + "    reading = await dom.read_own_activity_items(page)\n"
            "    if reading.get('items'):\n"
            "        await BROWSER.goto(page, FEED_URL)\n",
            "a reading may GATE a navigation to an address this package wrote",
        ),
        (
            _HEAD + "    reading = await dom.read_own_activity_items(page)\n"
            "    seen = len(reading['items'])\n"
            "    await BROWSER.goto(page, f'{SEARCH_URL}&start={seen}')\n",
            "a COUNT of what the page drew is the package's own arithmetic -- the "
            "len() carve-out holds for this source exactly as for a url",
        ),
        (
            "async def my_profile(details: str = ''):\n"
            "    section = str(details or '').strip().lower()\n"
            "    out = {}\n"
            "    async with BROWSER.session() as page:\n"
            "        reading = await dom.read_profile_detail_entries(page, section=section)\n"
            "        out['%s_evidence' % section] = reading['evidence']\n"
            "        await BROWSER.goto(page, PROFILE_DETAIL_URLS[section])\n",
            "A KEY IS NOT A RECEIVER. `out[k] = <page value>` puts the value in "
            "`out`, never in `k` -- measured: an engine that tainted every name "
            "in a subscript target convicted linkedin_my_profile's detail read "
            "for using its caller's section as a dict key",
        ),
        (
            _HEAD + "    await BROWSER.goto(page, f'{BASE_URL}/jobs/view/{job_id}/')\n"
            "    reading = await dom.read_job_posting(page)\n"
            "    if reading['detail'].get('job_id') == job_id:\n"
            "        return reading\n",
            "comparing what the page said against the caller's id is a boolean",
        ),
    ],
    ids=[
        "caller-supplied-id",
        "reading-gates-a-constant",
        "count-as-offset",
        "key-is-not-a-receiver",
        "comparison-against-caller-id",
    ],
)
def test_it_stays_green_on_an_address_the_caller_supplied(source, why):
    assert violations(source) == [], why


def test_one_module_holding_both_routes_convicts_only_the_derived_one():
    """THE PAIR IN ONE FILE, because that is where they lived.

    Both functions name their id ``job_id`` and both navigate to the SAME
    template. A rule that collected reader taint per module by name would
    convict the caller-supplied one for sharing a name with the derived one --
    measured on the withdrawn ``server.py``: fifteen findings, eleven of them a
    module-wide ``url`` collision, against two with scoping.
    """
    source = _J57_ROUTE + "\n" + _CALLER_SUPPLIED
    found = violations(source)
    assert [line for line, _expr in found] == [_marked_line(source, "# J57")], found


def test_the_url_walk_alone_is_blind_to_the_withdrawn_route():
    """WHAT THE READER SOURCE IS FOR, asserted rather than recounted.

    The url walk -- the whole of this rule until 2026-09-24 -- must still find
    NOTHING in the withdrawn route, and the reader walk must find it. If the
    url walk ever learns to see it, this fails and the reader source should be
    re-examined rather than kept on this file's say-so.
    """
    tree = ast.parse(_J57_ROUTE)
    tainted = _tainted_names(tree)
    url_walk = [
        call.lineno
        for call in _goto_calls(tree)
        if _url_arg(call) is not None and _is_tainted_expr(_url_arg(call), tainted)
    ]
    assert url_walk == [], url_walk
    assert [line for line, _ in reader_derived_navigations(tree)] == [
        _marked_line(_J57_ROUTE, "# J57")
    ]


def test_the_reader_sources_are_the_page_text_rules():
    """ONE LIST OF PAGE READS, HELD IN TWO FILES.

    Restated here because the page-text rule imports this module and a module
    cannot import back into its importer at load time. A read one rule learns
    and the other does not is a read the other is blind to.
    """
    import test_page_text_is_never_printed as text_rule

    assert _PAGE_CALLS == text_rule.TEXT_CALLS, (
        "only here: %s ; only in the page-text rule: %s"
        % (sorted(_PAGE_CALLS - text_rule.TEXT_CALLS),
           sorted(text_rule.TEXT_CALLS - _PAGE_CALLS))
    )


def test_the_reader_walker_binds_the_shared_forms_and_two_more():
    """The reader walk binds what ``_bindings`` binds, plus exactly two forms.

    ``_bindings`` itself is NOT widened -- it is held identical to the page-text
    rule's by ``test_the_two_walkers_bind_the_same_forms``, and both keep
    ``AugAssign`` blind on purpose. The reader walk's extra forms are named here
    so a third one cannot arrive unannounced: an augmented assignment, and a
    call to one of ``_ACCUMULATORS`` on a container.
    """
    fixture = (
        "a = SRC\n"
        "b: str = SRC\n"
        "for c in SRC:\n    pass\n"
        "e = [f for f in SRC]\n"
        "with SRC as o:\n    pass\n"
        "if (p := SRC):\n    pass\n"
        "r = []\nr += SRC\n"
        "s = []\ns.append(SRC)\n"
        "t = {}\nt.update(SRC)\n"
        "u = []\nu.count(SRC)\n"
    )
    tree = ast.parse(fixture)
    shared = {
        type(node).__name__
        for node in ast.walk(tree)
        for _ in _bindings(node)
    }
    assert shared == {cls.__name__ for cls in _BINDING_NODES} - {
        "AsyncFor", "SetComp", "GeneratorExp", "DictComp"
    }, sorted(shared)
    assert set(_BINDING_NODES) >= {
        ast.Assign, ast.AnnAssign, ast.For, ast.AsyncFor, ast.ListComp,
        ast.SetComp, ast.GeneratorExp, ast.DictComp, ast.withitem, ast.NamedExpr,
    }
    extra = {
        (type(node).__name__, getattr(getattr(node, "func", None), "attr", ""))
        for node in ast.walk(tree)
        for _ in _accumulations(node)
    }
    assert extra == {("AugAssign", ""), ("Call", "append"), ("Call", "update")}, extra
    assert not any(True for node in ast.walk(tree) if isinstance(node, ast.AugAssign)
                   for _ in _bindings(node)), "_bindings must stay blind to AugAssign"
    # And a method that is not an accumulation carries nothing: ``u.count(SRC)``.
    assert ("Call", "count") not in extra


# ---------------------------------------------------------------------------
# THE WHOLE-TREE COMPLEMENT.  Added 2026-09-24, lane G follow-up, item 10.
#
# The reader walk is PER FILE, and must stay so: the staged guard is an
# induction step only while a file's verdict is a function of that file's own
# text. What that costs is written beside the walk -- a page-returning function
# in ANOTHER module whose name misses the reader convention is invisible to it.
#
# THIS SECTION SEES THOSE CALLS FROM THE OTHER SIDE: one fixed point over every
# scanned file at once, where a call is resolved THROUGH THE CALLING FILE'S
# IMPORTS to the function it names -- ``from m import f``, ``import m as x``,
# ``from pkg import m``, relative imports inside the package, and re-exports
# followed to their definition. NEVER BY BARE NAME: the first complement, built
# and declined earlier the same day, matched callees by name alone and
# convicted a probe for another script's ``_url_for``. That pair is a green
# plant below.
#
# WHERE IT RUNS, AND WHY THERE. It is O(tree): parsing and scoping every
# scanned file is most of its cost, so it runs where walking the tree is free
# -- on a GitHub Actions runner, where ``scripts/ci_full_run_check.py`` refuses
# an undeclared environment skip, so it cannot quietly skip THERE. Locally it
# skips and says so, and ``LINKEDIN_RUN_NAV_COMPLEMENT=1`` runs it. Until lane
# hygiene30 (2026-11-29) it keyed on ``CI`` and said "``CI=1`` runs it"; that
# taught lanes the one variable that also lifted ``tests/local_run_guard.py``.
# Its plants are a few lines each and run everywhere.
#
# WHAT IT SAW ON THIS TREE, 2026-09-24: 275 files, 2306 module-level
# functions, 476 of them page-returning under the convention; 435 distinct
# calls resolve into another file, 65 of them into a page-returning function
# (38 functions) -- and no navigation anywhere carries one. Cost on a shared,
# loaded box: 6.7 s to parse and scope, 0.14 s per fixed point.
#
# WHAT IT STILL DOES NOT SEE. A method on an instance (``store.items()``):
# resolving one needs the receiver's type, and matching methods by bare name
# is the collision this section exists to avoid -- a prototype that did match
# them found the page-returning methods on this tree to be ``code composed
# describe evaluate goto imports raw read restore_into_context``, and the two
# that reach a page, ``goto`` and ``evaluate``, are direct sources already. A
# dotted receiver (``linkedin_server.dom.f()``), ``import *``, a module loaded
# through ``importlib``, and anything outside ``SCANNED``. And it inherits the
# per-file walk's over-approximations: ``read_text`` matches the reader
# convention, so 181 of those 476 functions are "page-returning" only because
# they read a FILE (measured by re-running without ``read_text`` and
# ``read_bytes`` as readers: 295).
# ---------------------------------------------------------------------------


def _module_name(path: pathlib.Path) -> str:
    """The name the rest of the tree imports ``path`` by.

    The package's modules by their dotted name; a script by its stem, because
    scripts run with ``scripts/`` on ``sys.path`` and import one another bare
    (``import count_census_states``).
    """
    if path.parent.name == "linkedin_server":
        return "linkedin_server" if path.stem == "__init__" else "linkedin_server." + path.stem
    return path.stem


class _Module:
    """One file, parsed once: its scopes, its top-level functions, its imports."""

    __slots__ = ("name", "label", "root", "tops", "aliases", "imported", "calls")

    def __init__(
        self, name: str, source: str, label: str = "", package: str | None = None,
    ) -> None:
        self.name = name
        self.label = label or name + ".py"
        self.root = _ReaderScope(ast.parse(source, filename=self.label))
        #: this file's own module-level functions, by name
        self.tops = {
            child.node.name: child
            for child in self.root.children
            if isinstance(child.node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        #: ``import m as x`` -> ``{x: m}``; ``from p import n as y`` -> ``{y: (p, n)}``.
        #: An import anywhere in the file counts, including a function's lazy one.
        self.aliases: dict[str, str] = {}
        self.imported: dict[str, tuple[str, str]] = {}
        if package is None:
            package = name.rpartition(".")[0]
        for node in ast.walk(self.root.node):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.asname:
                        self.aliases[alias.asname] = alias.name
                    else:
                        head = alias.name.partition(".")[0]
                        self.aliases[head] = head
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    parts = package.split(".") if package else []
                    if node.level - 1 > len(parts):
                        continue
                    anchor = ".".join(parts[: len(parts) - (node.level - 1)])
                    base = ".".join(part for part in (anchor, base) if part)
                for alias in node.names:
                    if alias.name != "*":
                        self.imported[alias.asname or alias.name] = (base, alias.name)
        #: every ``(receiver, name)`` call any of this file's facts makes
        calls: set[tuple[str, str]] = set()
        stack = [self.root]
        while stack:
            scope = stack.pop()
            for facts, _receivers in scope.binds:
                calls |= facts.calls
            for facts in scope.returns:
                calls |= facts.calls
            for _line, _text, facts in scope.gotos:
                calls |= facts.calls
            stack.extend(scope.children)
        self.calls = frozenset(calls)


def _resolve(
    module: _Module, call: tuple[str, str], modules: dict[str, _Module],
) -> tuple[str, str] | None:
    """The ``(module, function)`` a call in ``module`` names -- if another file's.

    ``None`` for a function this file defines itself (the per-file walk's job),
    a name nothing imported, and anything that does not end at a module-level
    function of a scanned file.
    """
    receiver, name = call
    if receiver == "":
        if name in module.tops or name not in module.imported:
            return None
        target = module.imported[name]
    else:
        home = module.aliases.get(receiver)
        if home is None and receiver in module.imported:
            home = ".".join(part for part in module.imported[receiver] if part)
        if home is None or home not in modules:
            return None
        target = (home, name)
    for _hop in range(8):  # a re-export is followed to the definition
        home, name = target
        owner = modules.get(home)
        if owner is None:
            return None
        if name in owner.tops:
            return None if home == module.name else target
        if name not in owner.imported:
            return None
        target = owner.imported[name]
    return None


def derived_across_modules(
    modules: list[_Module], *, across: bool = True,
) -> tuple[dict[str, list[tuple[int, str]]], int]:
    """Every navigation whose address carries a reading, calls resolved tree-wide.

    Returns ``(found, reach)``: the findings by file label, and how many
    distinct ``(file, call)`` pairs resolved to a page-returning function in
    ANOTHER file -- the premise, since a resolver that resolved nothing would
    report nothing and look exactly like a clean tree. ``across=False`` is the
    per-file walk over the same parse, which is what the complement is
    measured against.
    """
    by_name = {m.name: m for m in modules}
    routes: dict[str, dict[tuple[str, str], tuple[str, str]]] = {}
    for m in modules:
        routes[m.name] = {}
        if not across:
            continue
        for call in m.calls:
            target = _resolve(m, call, by_name)
            if target is not None:
                routes[m.name][call] = target
    local: dict[str, set[str]] = {m.name: set() for m in modules}
    page_functions: set[tuple[str, str]] = set()
    for _round in range(50):
        before = len(page_functions) + sum(len(names) for names in local.values())
        found: dict[str, list[tuple[int, str]]] = {}
        for m in modules:
            elsewhere = frozenset(
                call for call, target in routes[m.name].items() if target in page_functions
            )
            sites, asking = _reader_pass(m.root, local[m.name], elsewhere)
            page_functions.update(
                (m.name, name) for name, scope in m.tops.items() if id(scope) in asking
            )
            if sites:
                found[m.label] = sorted(set(sites))
        if len(page_functions) + sum(len(names) for names in local.values()) == before:
            reach = sum(
                1 for m in modules for target in routes[m.name].values()
                if target in page_functions
            )
            return found, reach
    raise AssertionError("the whole-tree fixed point did not settle in 50 rounds")


def _plant(*modules: tuple[str, str]) -> list[_Module]:
    return [_Module(name, source) for name, source in modules]


#: A page-returning helper whose name is outside the reader convention -- the
#: exact thing the per-file walk cannot see from another file.
_RAIL_HELPER = (
    "rail_helper",
    "async def rail_urns(page):\n"
    "    return await page.evaluate(RAIL_JS)\n",
)

_NAVIGATE = "        await BROWSER.goto(page, ITEM_PERMALINK_URL.format(urn=urn))  # DERIVED\n"

#: ``(modules, label of the file holding the navigation, why)``. Every route
#: navigates once, on the line marked ``# DERIVED``.
_ACROSS_RED = {
    "from-import": (
        (_RAIL_HELPER, (
            "route",
            "from rail_helper import rail_urns\n"
            "async def main(page):\n"
            "    for urn in await rail_urns(page):\n" + _NAVIGATE,
        )),
        "route.py",
        "a page-returning function imported by name from another script",
    ),
    "module-alias": (
        (_RAIL_HELPER, (
            "route",
            "import rail_helper as rail\n"
            "async def main(page):\n"
            "    urns = await rail.rail_urns(page)\n"
            "    for urn in urns:\n" + _NAVIGATE,
        )),
        "route.py",
        "the same function reached through a module alias",
    ),
    "package-relative-module": (
        (
            ("linkedin_server.rail", _RAIL_HELPER[1]),
            (
                "linkedin_server.tool",
                "from . import rail\n"
                "async def open_items(page):\n"
                "    for urn in await rail.rail_urns(page):\n" + _NAVIGATE,
            ),
        ),
        "linkedin_server.tool.py",
        "inside the package, a relative import of the module",
    ),
    "package-relative-name": (
        (
            ("linkedin_server.rail", _RAIL_HELPER[1]),
            (
                "linkedin_server.tool",
                "from .rail import rail_urns as items_on_rail\n"
                "async def open_items(page):\n"
                "    for urn in await items_on_rail(page):\n" + _NAVIGATE,
            ),
        ),
        "linkedin_server.tool.py",
        "inside the package, a relative import of the name, renamed",
    ),
    "two-hops": (
        (
            ("rail_source", "async def fetch(page):\n    return await page.evaluate(RAIL_JS)\n"),
            (
                "rail_helper",
                "import rail_source\n"
                "async def rail_urns(page):\n"
                "    return await rail_source.fetch(page)\n",
            ),
            (
                "route",
                "from rail_helper import rail_urns\n"
                "async def main(page):\n"
                "    for urn in await rail_urns(page):\n" + _NAVIGATE,
            ),
        ),
        "route.py",
        "the reading travels two files before it reaches the navigation",
    ),
    "re-export": (
        (
            _RAIL_HELPER,
            ("rail_facade", "from rail_helper import rail_urns\n"),
            (
                "route",
                "from rail_facade import rail_urns\n"
                "async def main(page):\n"
                "    for urn in await rail_urns(page):\n" + _NAVIGATE,
            ),
        ),
        "route.py",
        "a facade re-exports the reader; resolution follows it to the definition",
    ),
    "accumulated": (
        (_RAIL_HELPER, (
            "route",
            "from rail_helper import rail_urns\n"
            "async def main(page):\n"
            "    urns = []\n"
            "    for item in await rail_urns(page):\n"
            "        urns.append(item)\n"
            "    for urn in urns:\n" + _NAVIGATE,
        )),
        "route.py",
        "the J 57 accumulation, fed from another file",
    ),
}

_ACROSS_GREEN = {
    "same-name-collision": (
        (
            (
                "reads_live",
                "async def _url_for(page):\n"
                "    return await page.evaluate(HREF_JS)\n",
            ),
            (
                "route",
                "def _url_for(key):\n"
                "    return BASE_URL + PATHS[key]\n"
                "async def main(page, key):\n"
                "    await BROWSER.goto(page, _url_for(key))\n",
            ),
        ),
        "THE ARTIFACT THE FIRST COMPLEMENT PRODUCED: two files each define "
        "`_url_for`, one of them page-returning. The route calls its OWN",
    ),
    "same-name-other-module": (
        (
            _RAIL_HELPER,
            ("fixtures", "def rail_urns(page):\n    return ['urn:li:activity:1']\n"),
            (
                "route",
                "from fixtures import rail_urns\n"
                "async def main(page):\n"
                "    for urn in rail_urns(page):\n"
                "        await BROWSER.goto(page, ITEM_PERMALINK_URL.format(urn=urn))\n",
            ),
        ),
        "the name matches the page-returning helper, the IMPORT names another "
        "module's constant -- resolution follows the import, not the name",
    ),
    "imported-builder": (
        (
            (
                "rail_helper",
                "def permalink(urn):\n    return ITEM_PERMALINK_URL.format(urn=urn)\n",
            ),
            (
                "route",
                "from rail_helper import permalink\n"
                "async def main(page, urn):\n"
                "    await BROWSER.goto(page, permalink(urn))\n",
            ),
        ),
        "an imported url BUILDER fed the caller's value carries nothing",
    ),
    "veto-across-modules": (
        (
            (
                "rail_helper",
                "async def on_his_rail(page, urn):\n"
                "    items = await page.evaluate(RAIL_JS)\n"
                "    return urn in items\n",
            ),
            (
                "route",
                "from rail_helper import on_his_rail\n"
                "async def open_item(page, urn):\n"
                "    if await on_his_rail(page, urn):\n"
                "        await BROWSER.goto(page, ITEM_PERMALINK_URL.format(urn=urn))\n",
            ),
        ),
        "THE RULING'S SHAPE ACROSS FILES: the page may veto a navigation "
        "(a membership test is a boolean), never supply one",
    ),
}


@pytest.mark.parametrize("key", sorted(_ACROSS_RED))
def test_the_complement_goes_red_on_a_reading_from_another_module(key):
    pairs, label, why = _ACROSS_RED[key]
    found, reach = derived_across_modules(_plant(*pairs))
    route = next(source for name, source in pairs if name + ".py" == label)
    assert found == {label: [(_marked_line(route, "# DERIVED"), "ITEM_PERMALINK_URL.format(urn=urn)")]}, (
        "%s: %s. %s" % (key, found, why)
    )
    assert reach >= 1, (key, reach)


@pytest.mark.parametrize("key", sorted(_ACROSS_GREEN))
def test_the_complement_stays_green_on_a_route_that_carries_no_reading(key):
    pairs, why = _ACROSS_GREEN[key]
    found, _reach = derived_across_modules(_plant(*pairs))
    assert found == {}, "%s: %s. %s" % (key, found, why)


@pytest.mark.parametrize("key", sorted(_ACROSS_RED))
def test_the_per_file_walk_is_blind_to_every_red_plant(key):
    """WHAT THE COMPLEMENT IS FOR, asserted rather than recounted.

    Each red plant's navigation must be INVISIBLE to the per-file walk -- the
    rule every commit is held to, run here both as the shipped ``violations``
    and as the complement with resolution switched off. If the per-file walk
    ever learns to see a plant, this fails and the complement should be
    re-examined rather than kept on this file's say-so.
    """
    pairs, _label, _why = _ACROSS_RED[key]
    assert [violations(source, name) for name, source in pairs] == [[] for _ in pairs], key
    per_file, reach = derived_across_modules(_plant(*pairs), across=False)
    assert per_file == {} and reach == 0, (key, per_file, reach)


#: SITES THE WHOLE-TREE COMPLEMENT FINDS AND THE PER-FILE WALK DOES NOT,
#: declared rather than waived -- the contract of ``KNOWN_DERIVED_NAVIGATIONS``,
#: keyed by path from the repository root. Empty: the one site the first
#: complement found was a name collision, which import resolution cannot make.
KNOWN_DERIVED_ACROSS_MODULES: dict[str, list[str]] = {}

#: THE COMPLEMENT'S OWN OPT-IN (lane hygiene30, 2026-11-29), held end to end by
#: ``tests/test_the_nav_complement_has_its_own_opt_in.py``.
NAV_COMPLEMENT_OPT_IN = "LINKEDIN_RUN_NAV_COMPLEMENT"


def complement_runs(environ=None) -> bool:
    """On a GitHub Actions runner (the local run guard's own test of one), or
    locally when ``LINKEDIN_RUN_NAV_COMPLEMENT`` is ``1``. Bare ``CI`` never."""
    environ = os.environ if environ is None else environ
    return on_a_github_runner(environ) or (environ.get(NAV_COMPLEMENT_OPT_IN) or "").strip() == "1"


_WHOLE_TREE = pytest.mark.skipif(
    not complement_runs(),
    reason=(
        "whole-tree complement: parses and scopes every scanned file at once, so "
        "it runs on a GitHub Actions runner; "
        f"{NAV_COMPLEMENT_OPT_IN}=1 runs it here"
    ),
)


def _tree_modules() -> list[_Module]:
    return [
        _Module(
            _module_name(path),
            path.read_text(encoding="utf-8"),
            path.relative_to(REPO).as_posix(),
            package="linkedin_server" if _module_name(path) == "linkedin_server" else None,
        )
        for path in _python_files()
    ]


#: THE CONTROL, BUILT RATHER THAN FOUND: a pair of modules added to the real
#: tree, whose names nothing in the tree uses.
_CONTROL = (
    ("_whole_tree_control_rail", _RAIL_HELPER[1]),
    (
        "_whole_tree_control_route",
        "from _whole_tree_control_rail import rail_urns\n"
        "async def main(page):\n"
        "    for urn in await rail_urns(page):\n" + _NAVIGATE,
    ),
)


@_WHOLE_TREE
def test_no_navigation_is_derived_through_another_module():
    """THE COMPLEMENT ON THIS TREE: nothing beyond what the per-file walk sees.

    Three assertions, each able to fail on its own. (1) The complement's extra
    sites are exactly the declared set. (2) THE CONTROL: the same tree plus one
    planted pair convicts the planted navigation and nothing else, so the
    machinery is live at tree scale and not only on the plants above. (3) THE
    PREMISE: calls on this tree do resolve into page-returning functions in
    other files -- a resolver that resolved nothing would make (1) green for
    the wrong reason.
    """
    modules = _tree_modules()
    per_file, _ = derived_across_modules(modules, across=False)
    whole, reach = derived_across_modules(modules)
    extra = {}
    for label, sites in whole.items():
        new = [expr for site in sites if site not in per_file.get(label, []) for expr in [site[1]]]
        if new:
            extra[label] = new
    assert extra == KNOWN_DERIVED_ACROSS_MODULES, (
        "navigations whose address carries what a page-returning function in "
        "ANOTHER file returned: %s. The per-file rule cannot see these by design "
        "(the staged guard is an induction step only while a verdict is one "
        "file's). Build the address from what the CALLER supplied and let the "
        "page only veto it -- see KNOWN_DERIVED_NAVIGATIONS for the ruling." % extra
    )
    planted, _ = derived_across_modules(modules + _plant(*_CONTROL))
    assert [expr for _line, expr in planted.get("_whole_tree_control_route.py", [])] == [
        "ITEM_PERMALINK_URL.format(urn=urn)"
    ], planted.get("_whole_tree_control_route.py")
    assert {k: v for k, v in planted.items() if k != "_whole_tree_control_route.py"} == whole
    assert reach > 0, "no call on this tree resolved into another file: the resolver is dead"
