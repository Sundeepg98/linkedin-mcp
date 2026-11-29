"""An AI generation's first fire is MEASURED: the overlay's change, a text-free skeleton of it, the bounded wait, and the quota read.

The ruling is AI-GENERATION-FIRST-FIRE-IS-MEASURED (the orchestrator,
2026-11-29, under R2), and the module is ``linkedin_server/ai_generation_change.py``.
It is built red first, offline, on a CONSTRUCTED before/after pair: the shipped
``tests/fixtures/job_detail_hydrated.html`` read as it is (before), and the same
page with SYNTHETIC text planted beside its first guide-overlay anchor (after).
Every planted string is synthetic; nothing here reaches LinkedIn (every request
the page makes is aborted), and no generated text exists anywhere in this
repository.

Section 1 drives the page-side reading in Chromium and the pure functions over
its trees. Section 2 drives the bounded wait on a fake clock, whose read refuses
to be called past a cap, so a wait without its bound FAILS here rather than
hanging. Section 3 holds the module to touching no page.
"""
from __future__ import annotations

import ast
import inspect
from pathlib import Path
from typing import Any

import pytest
import pytest_asyncio

from linkedin_server import ai_generation_change as change

FIXTURE = Path(__file__).parent / "fixtures" / "job_detail_hydrated.html"

#: The synthetic generation planted into the "after" page.
LINES = ("Synthetic generated line one.", "Synthetic generated line two.")

PLANT_JS = """(cfg) => {
  const anchor = document.querySelector('a[href*="/preload/guideOverlay/"]');
  const host = anchor ? anchor.parentElement : document.body;
  const box = document.createElement('div');
  box.setAttribute('role', 'status');
  box.setAttribute('aria-live', 'polite');
  box.setAttribute('class', 'synthetic-generation');
  for (const line of cfg.lines) {
    const p = document.createElement('p');
    p.textContent = line;
    box.appendChild(p);
  }
  host.appendChild(box);
  return !!anchor;
}"""

#: The planted subtree's skeleton, exactly: tags, nesting and attribute names
#: kept; the two vocabulary values kept; the class value removed; text as x.
PLANTED_SKELETON = '<div role="status" aria-live="polite" class=""><p>x</p><p>x</p></div>'


@pytest_asyncio.fixture(scope="module", loop_scope="module")
async def _browser():
    playwright = pytest.importorskip("playwright.async_api")
    async with playwright.async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        try:
            yield browser
        finally:
            await browser.close()


@pytest_asyncio.fixture(loop_scope="module")
async def page(_browser):
    context = await _browser.new_context()
    try:
        page = await context.new_page()

        async def _refuse(route: Any) -> None:
            await route.abort()

        await page.route("**/*", _refuse)
        await page.set_content(FIXTURE.read_text(encoding="utf-8"), wait_until="domcontentloaded")
        yield page
    finally:
        await context.close()


async def _tree(page: Any) -> Any:
    return await page.evaluate(change.OVERLAY_TREE_JS, {
        "selector": change.OVERLAY_ROOT_SELECTOR,
        "nodes": change.TREE_NODE_BUDGET,
        "depth": change.TREE_DEPTH_BUDGET,
    })


async def _plant(page: Any, lines: Any = LINES) -> None:
    assert await page.evaluate(PLANT_JS, {"lines": list(lines)}), "the fixture drew no guide-overlay anchor"


def _first_text(tree: Any) -> str:
    for child in tree.get("c") or []:
        if "x" in child:
            return child["x"]
        found = _first_text(child)
        if found:
            return found
    return ""


def _keys(tree: Any) -> set[str]:
    keys = set(tree)
    for child in tree.get("c") or []:
        keys |= _keys(child)
    return keys


# ---------------------------------------------------------------------------
# 1. The change, on the constructed pair
# ---------------------------------------------------------------------------

IN_MODULE_LOOP = pytest.mark.asyncio(loop_scope="module")


@IN_MODULE_LOOP
async def test_the_reading_is_a_closed_tree_of_tags_attributes_and_text(page):
    before = await _tree(page)
    assert before["t"] == "body"
    assert _keys(before) <= {"t", "a", "c", "x"}, _keys(before)


@IN_MODULE_LOOP
async def test_a_planted_generation_is_the_smallest_changed_subtree_and_its_skeleton_holds_no_text(page):
    before = await _tree(page)
    await _plant(page)
    after = await _tree(page)

    block = change.measure(before, {"tree": after, "stable": True, "waited_ms": 2100},
                           quota_before=change.quota_in_tree(before))

    assert block["generated"] is True, block
    assert block["text"] == "\n".join(LINES)
    assert block["skeleton"] == PLANTED_SKELETON
    assert not any(word in block["skeleton"] for word in ("Synthetic", "generated", "synthetic-generation"))
    assert block["stable"] is True and block["waited_ms"] == 2100
    assert "reason" not in block


@IN_MODULE_LOOP
async def test_nothing_new_is_no_change_within_bound_and_carries_no_text(page):
    before = await _tree(page)
    again = await _tree(page)

    block = change.measure(before, {"tree": again, "stable": False, "waited_ms": 30000},
                           quota_before=change.quota_in_tree(before))

    assert block["generated"] is False, block
    assert block["reason"] == change.NO_CHANGE_WITHIN_BOUND
    assert "text" not in block and "skeleton" not in block


@IN_MODULE_LOOP
async def test_a_second_copy_of_text_the_page_already_drew_is_new(page):
    before = await _tree(page)
    existing = _first_text(before)
    assert existing
    await _plant(page, [existing])
    after = await _tree(page)

    fresh = change.new_segments(before, after)

    assert [text for _path, text in fresh] == [existing]


@IN_MODULE_LOOP
async def test_the_new_text_is_bounded(page):
    before = await _tree(page)
    await _plant(page, ["Synthetic " * 1000])
    after = await _tree(page)

    assert len(change.new_text(before, after)) == change.TEXT_LIMIT


#: THE QUOTA READING'S KEYS, exactly (lane build31): what was searched, where,
#: what matched, the integers beside a match, and what a reading cannot say.
QUOTA_KEYS = {"searched_in", "searched_for", "matched", "numbers", "the_words_are"}


def _quota_words(quota: Any) -> str:
    return repr(quota).casefold()


@IN_MODULE_LOOP
async def test_the_posting_draws_no_quota_indicator(page):
    quota = change.quota_in_tree(await _tree(page), searched_in=change.SEARCHED_IN_FEATURE_CARD)

    assert set(quota) == QUOTA_KEYS, quota
    assert quota["matched"] == change.MATCHED_NOTHING and quota["numbers"] == []
    assert quota["searched_in"] == change.SEARCHED_IN_FEATURE_CARD
    assert quota["searched_for"] == change.QUOTA_SEARCHED_FOR


@IN_MODULE_LOOP
async def test_a_reading_that_matched_nothing_claims_no_limit_and_no_absence_of_one(page):
    """THE QUOTA WORDING (lane build31's brief): the reading says WHAT it
    searched for and whether anything matched. It never says "no limit", and
    a reading that matched nothing carries no field that reads as a limit
    state -- the old ``limit_reached: False`` did, about a counter nobody had
    read."""
    quota = change.quota_in_tree(await _tree(page))

    assert "limit_reached" not in quota, quota
    assert quota["matched"] == change.MATCHED_NOTHING
    assert quota["searched_for"] and "unmeasured" in quota["the_words_are"].casefold()
    assert "no limit" not in _quota_words(quota)
    assert False not in quota.values() and True not in quota.values(), quota


@IN_MODULE_LOOP
async def test_a_usage_indicator_is_read_as_closed_words_and_integers(page):
    await _plant(page, ["3 of 5 credits used this month"])
    quota = change.quota_in_tree(await _tree(page))

    assert set(quota) == QUOTA_KEYS
    assert quota["matched"] == change.MATCHED_USAGE_WORD and quota["numbers"] == [3, 5]
    assert "credits used" not in _quota_words(quota)
    assert change.quota_refusal(quota) is None


@IN_MODULE_LOOP
async def test_a_full_count_is_not_read_as_a_limit_state(page):
    """QUOTA_STATE_SHOWN REFUSES ONLY ON A FOUND LIMIT STATE: a count that
    reads full is a usage word and two integers, and nothing infers a limit
    from them."""
    await _plant(page, ["5 of 5 credits used"])
    quota = change.quota_in_tree(await _tree(page))

    assert quota["matched"] == change.MATCHED_USAGE_WORD and quota["numbers"] == [5, 5]
    assert change.quota_refusal(quota) is None


@IN_MODULE_LOOP
async def test_a_limit_already_shown_refuses_before_the_act(page):
    await _plant(page, ["You have reached your monthly limit"])
    quota = change.quota_in_tree(await _tree(page))

    refusal = change.quota_refusal(quota)

    assert quota["matched"] == change.MATCHED_LIMIT_STATE
    assert refusal is not None and refusal["refused"] == change.QUOTA_STATE_SHOWN
    assert "reached your monthly limit" not in repr(refusal)


def test_the_refusal_reads_the_matched_word_and_nothing_else():
    """Only the closed limit-state word refuses: a hand-built reading that
    carries the old key, or any other word, does not."""
    assert change.quota_refusal({"limit_reached": True}) is None
    assert change.quota_refusal({"matched": change.MATCHED_USAGE_WORD}) is None
    assert change.quota_refusal({"matched": change.MATCHED_NOTHING}) is None
    assert change.quota_refusal({"matched": change.MATCHED_LIMIT_STATE})["refused"] == change.QUOTA_STATE_SHOWN


# ---------------------------------------------------------------------------
# 1b. The after-quota leaves the generated text out (lane build31b, 2026-11-29:
#     review31's F3)
# ---------------------------------------------------------------------------
#
# review31 (``Q6.quota-after``): ``measure`` searched the WHOLE after-tree, so a
# generated draft saying "...reached your limit..." came back as
# ``matched: "a limit-reached phrase"`` with ``numbers`` taken from the draft's
# own words, though no counter was drawn. The census cell is to record what
# the first fire showed about quota, and "nothing claims a limit that was not
# read". The reading after the wait now skips the generated segments -- the
# new ones, counted as a multiset, exactly what the receipt returns as text.
# Constructed trees, no page: the case is the draft, not LinkedIn.

HEADING = "Synthetic guide heading"
COUNTER = "3 of 5 credits remaining"
DRAFT_SAYING_A_LIMIT = "Synthetic draft: you have reached your limit of what one summary can hold."
DRAFT_WITH_NUMBERS = ("Synthetic draft: I cut usage costs by 30 percent, led 12 engineers, "
                      "and 4 of 6 credits went to the team.")


def _overlay(*texts: str) -> dict[str, Any]:
    return {"t": "body", "a": [], "c": [{"t": "main", "a": [], "c": [
        {"t": "p", "a": [], "c": [{"x": text}]} for text in texts]}]}


def _measured_after(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    first = change.quota_in_tree(before, searched_in=change.SEARCHED_IN_FIRST_READING)
    return change.measure(before, {"tree": after, "stable": True, "waited_ms": 5}, quota_before=first)


def test_a_draft_saying_a_limit_was_reached_never_reads_as_a_limit_state():
    block = _measured_after(_overlay(HEADING), _overlay(HEADING, DRAFT_SAYING_A_LIMIT))

    assert block["generated"] is True and DRAFT_SAYING_A_LIMIT in block["text"], \
        "the draft itself is still returned: only the quota reading leaves it out"
    after = block["quota"]["after"]
    assert after["matched"] == change.MATCHED_NOTHING, after
    assert after["numbers"] == []
    assert change.quota_refusal(after) is None


def test_numbers_inside_a_draft_never_read_as_quota_figures():
    block = _measured_after(_overlay(HEADING), _overlay(HEADING, DRAFT_WITH_NUMBERS))

    after = block["quota"]["after"]
    assert after["matched"] == change.MATCHED_NOTHING and after["numbers"] == [], after


def test_the_after_reading_says_the_generated_text_was_left_out():
    block = _measured_after(_overlay(HEADING), _overlay(HEADING, DRAFT_WITH_NUMBERS))

    assert block["quota"]["after"]["searched_in"] == change.SEARCHED_IN_AFTER
    assert "generated text left out" in change.SEARCHED_IN_AFTER
    assert set(block["quota"]["after"]) == QUOTA_KEYS


def test_a_counter_drawn_before_the_generation_is_still_read_after_it():
    """THE OTHER HALF: leaving the draft out is not reading nothing. A counter
    the overlay drew before the generation, still drawn after it, is read."""
    block = _measured_after(_overlay(HEADING, COUNTER),
                            _overlay(HEADING, COUNTER, "Synthetic generated line one."))

    after = block["quota"]["after"]
    assert after["matched"] == change.MATCHED_USAGE_WORD and after["numbers"] == [3, 5], after


def test_a_limit_drawn_before_the_generation_is_still_read_after_it():
    shown = "You have reached your monthly limit"
    block = _measured_after(_overlay(HEADING, shown), _overlay(HEADING, shown, DRAFT_WITH_NUMBERS))

    assert block["quota"]["after"]["matched"] == change.MATCHED_LIMIT_STATE
    assert block["quota"]["after"]["numbers"] == []


def test_a_draft_repeating_the_counter_is_left_out_and_the_counter_is_not():
    """A multiset, as ``new_segments`` counts: a second copy of a segment the
    page already drew is new, so it is the draft's, and the first is not."""
    block = _measured_after(_overlay(HEADING, COUNTER), _overlay(HEADING, COUNTER, COUNTER))

    assert block["quota"]["after"]["numbers"] == [3, 5]


# ---------------------------------------------------------------------------
# 2. The bounded wait, on a fake clock
# ---------------------------------------------------------------------------


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    async def sleep(self, seconds: float) -> None:
        self.now += max(seconds, 0.001)


def _reader(sequence: list[Any], cap: int = 400):
    """Readings in order, the last repeated; refuses a read past ``cap``."""
    state = {"reads": 0}

    async def read() -> Any:
        state["reads"] += 1
        assert state["reads"] <= cap, "the wait read past its bound"
        index = min(state["reads"] - 1, len(sequence) - 1)
        return sequence[index]

    return read, state


async def test_the_wait_ends_once_the_overlay_changed_and_held_still():
    clock = _Clock()
    read, state = _reader(["a", "a", "b", "c"])

    outcome = await change.await_stable(read, bound_s=30.0, window_s=2.0, poll_s=0.25,
                                        sleep=clock.sleep, clock=clock)

    assert outcome["stable"] is True and outcome["changed"] is True, outcome
    assert outcome["tree"] == "c"
    assert 2000 <= outcome["waited_ms"] < 30000, outcome


async def test_the_wait_gives_up_at_its_bound_when_nothing_changes():
    clock = _Clock()
    read, state = _reader(["a"])

    outcome = await change.await_stable(read, bound_s=5.0, window_s=2.0, poll_s=0.25,
                                        sleep=clock.sleep, clock=clock)

    assert outcome["stable"] is False and outcome["changed"] is False, outcome
    assert 5000 <= outcome["waited_ms"] <= 5300, outcome
    assert state["reads"] <= 5.0 / 0.25 + 2


async def test_the_wait_gives_up_at_its_bound_when_the_overlay_never_settles():
    clock = _Clock()
    read, _state = _reader([str(n) for n in range(400)])

    outcome = await change.await_stable(read, bound_s=5.0, window_s=2.0, poll_s=0.25,
                                        sleep=clock.sleep, clock=clock)

    assert outcome["stable"] is False and outcome["changed"] is True, outcome


async def test_a_failed_read_ends_the_wait_unstable_and_quotes_nothing():
    clock = _Clock()

    async def read() -> Any:
        raise RuntimeError("a page string: Someone Example")

    outcome = await change.await_stable(read, sleep=clock.sleep, clock=clock)

    assert outcome["stable"] is False and outcome["tree"] is None
    assert "Someone" not in repr(outcome)


# ---------------------------------------------------------------------------
# 3. It touches no page
# ---------------------------------------------------------------------------


def test_the_module_takes_no_page_and_imports_no_browser():
    tree = ast.parse(inspect.getsource(change))
    imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    imported |= {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert not any(name.split(".")[-1] in {"browser", "dom", "press", "writes", "playwright"} or
                   name.startswith("playwright") for name in imported), imported
    arguments = {arg.arg for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                 for arg in node.args.args + node.args.kwonlyargs}
    assert "page" not in arguments, arguments
