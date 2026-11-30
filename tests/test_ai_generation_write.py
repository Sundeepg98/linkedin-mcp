"""The AI generations' WRITE HALF, offline: its gates, the GO and its cap, the preview's readings, and the fire.

The rulings are AI-GENERATION-BUILT-AS-A-WRITE (R2) and AI-GENERATION-FIRST-FIRE-IS-MEASURED, and
the module is ``linkedin_server/ai_generation_write.py`` (lane build31, 2026-11-29). Nothing here
reaches LinkedIn: the readings run in Chromium on the tracked captures with every request
aborted, the fire runs on a SYNTHETIC overlay page loaded by a fake navigator, and the bounded
wait runs on a fake clock, so a wait without its bound fails rather than hangs. Every planted
word is synthetic, and no generated text exists anywhere in this repository.

1. The closed tables.
2. The flag, the GO and the cap -- pure.
3. The preview's readings, on ``tests/fixtures/job_detail_hydrated.html`` and
   ``tests/fixtures/live14/in_me_profile.html``.
4. The fire: the one load through the generation door, the measurement, the ledger line, and
   nothing raised after the load.
5. The module presses nothing, types nothing, writes no file, and loads one address.
"""
from __future__ import annotations

import ast
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from urllib.parse import quote

import pytest
import pytest_asyncio

from linkedin_server import ai_generation, people_data, readonly, writes
from linkedin_server import ai_generation_change as change
from linkedin_server import ai_generation_write as w
from linkedin_server.errors import WriteAttemptError

async def _fire(navigator, page, grant, **kwargs):
    """``w.fire`` as ``writes.perform`` calls it: on the view it is acting on (lane deletes33,
    W-BIS's W1e). The seam registers ``grant`` for the call, as perform registers its view."""
    with writes._acting(grant):
        return await w.fire(navigator, page, grant, **kwargs)


REPO = Path(__file__).resolve().parent.parent
POSTING = REPO / "tests" / "fixtures" / "job_detail_hydrated.html"
PROFILE = REPO / "tests" / "fixtures" / "live14" / "in_me_profile.html"
MODULE = REPO / "linkedin_server" / "ai_generation_write.py"


#: A posting's id, BUILT AT RUNTIME: a long digit run written out in a tracked
#: file is the shape the identity sweep refuses. Ten digits, the shape the raw
#: capture's posting urn carries (lane build30's record, section 2.2).
JOB = "4" + "0" * 4 + "12345"
OTHER_JOB = "4" + "0" * 4 + "54321"

#: THE TRACKED CAPTURE REDACTS THE POSTING'S URN: each guide-overlay anchor's
#: ``pageContextJobPostingUrns`` reads ``URN-REMOVED`` there, while the raw
#: capture (gitignored) carries ``urn:li:fsd_jobPosting:`` and ten digits. So
#: the "for this posting" count is shown on a CONSTRUCTED page -- the capture
#: with that one value planted back, at all three anchors -- and the capture as
#: it stands is the control: it counts zero for any posting.
_REDACTED = ai_generation.POSTING_KEY + "=URN-REMOVED"
POSTING_AS_TRACKED = POSTING.read_text(encoding="utf-8")
POSTING_WITH_URN = POSTING_AS_TRACKED.replace(
    _REDACTED, ai_generation.POSTING_KEY + "=" + quote(ai_generation.POSTING_URN_PREFIX + JOB, safe="")
)


def test_the_urn_is_planted_back_at_exactly_the_three_anchors():
    assert POSTING_AS_TRACKED.count(_REDACTED) == 3
    assert POSTING_WITH_URN.count(_REDACTED) == 0

#: The synthetic overlay the fake navigator loads, and the lines a "generation" plants.
OVERLAY_HTML = (
    "<!doctype html><html><body><main><h1>Synthetic guide heading</h1>"
    '<section role="log" aria-live="polite"><p>Synthetic prompt line.</p></section>'
    "</main></body></html>"
)
LINES = ("Synthetic generated line one.", "Synthetic generated line two.")
PLANT_JS = """(cfg) => {
  const host = document.querySelector(cfg.selector) || document.body;
  for (const line of cfg.lines) {
    const p = document.createElement('p');
    p.textContent = line;
    host.appendChild(p);
  }
  return true;
}"""


@pytest.fixture(autouse=True)
def _isolated(monkeypatch):
    """No GO, no flag, no sitting and an empty ledger before and after every test."""
    for name in (w.FEATURE_FLAG, w.GO_VARIABLE, writes.WRITES_FLAG, "LINKEDIN_AI_GENERATION_SITTING"):
        monkeypatch.delenv(name, raising=False)
    w.discard_ledger()
    writes.discard_all()
    yield
    w.discard_ledger()
    writes.discard_all()


#: The sitting every GO here is issued for (lane build31b: the cap's session).
SITTING = "s-test"


def _on(monkeypatch, go: str) -> None:
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    monkeypatch.setenv(w.FEATURE_FLAG, "1")
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:{SITTING},{go}")


# ---------------------------------------------------------------------------
# 1. The closed tables
# ---------------------------------------------------------------------------


def test_one_action_per_feature_and_the_rulings_rows():
    assert w.ACTION_FEATURES == {
        "set_match_details_generated": "match_details",
        "set_cover_letter_generated": "cover_letter",
        "set_stand_out_generated": "stand_out",
        "set_profile_enhancement_generated": "enhance_profile",
    }
    rows = sorted(row for feature in w.FEATURE_ROWS for row in w.FEATURE_ROWS[feature])
    assert rows == sorted(["J 116", "J 117", "J 118", "J 119", "J 120", "J 78", "J 126", "P S2"])
    assert w.FEATURE_LABELS["enhance_profile"] == "Enhance profile"
    for feature, spec in ai_generation.POSTING_FEATURES.items():
        assert w.FEATURE_LABELS[feature] == spec["query"]


def test_the_features_are_the_records_closed_vocabulary():
    assert set(people_data.GENERATED_FOR) == set(w.FEATURE_LABELS)
    assert people_data.GENERATED_CAP == change.TEXT_LIMIT


@pytest.mark.parametrize("action", sorted(w.ACTION_FEATURES))
def test_every_action_is_named_on_a_verb_the_conservation_law_admits(action):
    """``set`` is on the original forbidden list (linkedin_set_open_to_work);
    ``generate``, lane build30's design word, is no write verb at all."""
    assert set(readonly.iter_write_verbs_in("linkedin_" + action)) == {"set"}
    assert not readonly.name_implies_write("linkedin_generate_match_details")


@pytest.mark.parametrize("action", sorted(w.ACTION_FEATURES))
def test_each_spec_address_is_the_composed_address(action):
    template, pattern = w.address_template(action), w.address_pattern(action)
    if action in w.PROFILE_ACTIONS:
        assert template == ai_generation.ENHANCE_OVERLAY_URL and "{target}" not in template
        assert pattern.match(template) and not pattern.match(template + "x")
        return
    url = template.format(target=JOB)
    assert url == ai_generation.compose_posting_generation(w.ACTION_FEATURES[action], job_id=JOB)["url"]
    assert pattern.match(url)
    assert not pattern.match(template.format(target=JOB + "a"))
    assert not pattern.match(url + "&trackingId=x")
    for key in ai_generation.PAGE_MINTED_KEYS:
        assert key not in url


def test_the_generated_text_record_is_bounded_sanitised_and_marked():
    long = "Synthetic generated words " * 400
    record = people_data.GeneratedText.from_page(text=long, generated_for="cover_letter")
    assert len(record.text) <= people_data.GENERATED_CAP and record.truncated is True
    assert people_data.as_record(record.envelope()) == record
    assert record.envelope()[people_data.UNTRUSTED_KEY] == people_data.UNTRUSTED_NOTE
    assert people_data.GeneratedText.from_page(text="x", generated_for="anything_else") is None
    assert people_data.GeneratedText.from_page(text="​ ​", generated_for="stand_out") is None
    with pytest.raises(ValueError):
        people_data.GeneratedText(text="  unsanitised  ", generated_for="stand_out")


_ENHANCE = "set_profile_enhancement_generated"
_MATCH = "set_match_details_generated"


@pytest.mark.parametrize(
    "action, target, landed, expected",
    [
        (_ENHANCE, "self", "https://www.linkedin.com/in/someone-shape-example/overlay/enhance/", (True, "")),
        (_ENHANCE, "self", "https://www.linkedin.com/in/me/overlay/enhance", (True, "")),
        (_ENHANCE, "self", "https://www.linkedin.com/in/someone-shape-example/edit/intro/",
         (False, w.NOT_THE_ENHANCE_TAIL)),
        (_ENHANCE, "self", "https://www.linkedin.com/feed/", (False, w.NOT_A_MEMBER_URL)),
        (_ENHANCE, "self", "https://evil.example/in/me/overlay/enhance/", (False, w.OFF_HOST)),
        (_MATCH, JOB, "https://www.linkedin.com/preload/guideOverlay/", (True, "")),
        (_MATCH, JOB, w.address_template(_MATCH).format(target=JOB), (True, "")),
        (_MATCH, JOB, w.address_template(_MATCH).format(target=OTHER_JOB), (False, w.ANOTHER_POSTING)),
        (_MATCH, JOB, "https://www.linkedin.com/jobs/view/" + JOB + "/", (False, w.NOT_THE_GUIDE_OVERLAY)),
        (_MATCH, JOB, "http://www.linkedin.com/preload/guideOverlay/", (False, w.OFF_HOST)),
    ],
)
def test_the_landing_is_held_to_the_composed_address(action, target, landed, expected):
    assert w.landed_on_generation(action, target, landed) == expected


# ---------------------------------------------------------------------------
# 2. The flag, the GO and the cap
# ---------------------------------------------------------------------------


def test_the_feature_flag_is_off_by_default_even_with_writes_on(monkeypatch):
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    monkeypatch.setenv(w.GO_VARIABLE, f"match_details:{JOB}")
    refused = w.gate_refusal("set_match_details_generated", JOB)
    assert refused["error"] == "ai_generation_disabled" and refused["pages_loaded"] == 0
    assert w.FEATURE_FLAG in refused["message"]


def test_no_go_is_no_fire(monkeypatch):
    monkeypatch.setenv(w.FEATURE_FLAG, "1")
    assert w.gate_refusal("set_match_details_generated", JOB)["error"] == "no_go"


def test_a_go_naming_the_feature_and_target_lets_it_through(monkeypatch):
    _on(monkeypatch, f"match_details:{JOB}")
    assert w.gate_refusal("set_match_details_generated", JOB) is None


@pytest.mark.parametrize(
    "go, action, target",
    [
        (lambda: f"match_details:{OTHER_JOB}", "set_match_details_generated", JOB),
        (lambda: f"cover_letter:{JOB}", "set_match_details_generated", JOB),
        (lambda: "enhance_profile:self", "set_cover_letter_generated", JOB),
        (lambda: f"match_details:{JOB}", "set_profile_enhancement_generated", "self"),
    ],
)
def test_a_go_naming_anything_else_refuses_without_quoting_it(monkeypatch, go, action, target):
    _on(monkeypatch, go())
    refused = w.gate_refusal(action, target)
    assert refused["error"] == "go_does_not_name_this"
    assert JOB not in refused["message"] and OTHER_JOB not in refused["message"]


@pytest.mark.parametrize(
    "go",
    [
        lambda: f"match_details:{JOB},cover_letter:{JOB},stand_out:{JOB}",
        lambda: f"match_details:{JOB},match_details:{OTHER_JOB}",
        lambda: f"summarise_everything:{JOB}",
        lambda: "match_details:not-digits",
        lambda: "enhance_profile:me",
        lambda: f"match_details{JOB}",
    ],
)
def test_a_go_past_the_cap_or_off_its_shapes_is_refused_whole(monkeypatch, go):
    _on(monkeypatch, go())
    refused = w.gate_refusal("set_match_details_generated", JOB)
    assert refused["error"] == "no_go", refused
    assert JOB not in refused["message"]


def test_the_cap_is_one_fire_per_feature(monkeypatch):
    _on(monkeypatch, f"match_details:{JOB},cover_letter:{JOB}")
    w._reserve("match_details", JOB)
    assert w.gate_refusal("set_match_details_generated", JOB)["error"] == "cap_spent"
    assert w.gate_refusal("set_cover_letter_generated", JOB) is None


def test_the_cap_is_two_fires_per_session(monkeypatch):
    _on(monkeypatch, "enhance_profile:self")
    w._reserve("match_details", JOB)
    w._reserve("cover_letter", JOB)
    assert w.gate_refusal("set_profile_enhancement_generated", "self")["error"] == "cap_spent"


def test_a_ledger_line_keeps_a_digest_of_the_target_and_no_text(monkeypatch):
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:{SITTING},cover_letter:{JOB}")
    line = w._reserve("cover_letter", JOB)
    assert set(line) == {"n", "feature", "target_sha256_16", "at", "loads", "outcome"}
    assert line["loads"] == 1 and line["target_sha256_16"] == w.target_digest(JOB)
    assert JOB not in repr(w.ledger_lines())


# ---------------------------------------------------------------------------
# 3. The preview's readings
# ---------------------------------------------------------------------------


@pytest_asyncio.fixture(scope="module", loop_scope="module")
async def _browser():
    playwright = pytest.importorskip("playwright.async_api")
    async with playwright.async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        try:
            yield browser
        finally:
            await browser.close()


async def _page(browser, content: str):
    context = await browser.new_context()
    page = await context.new_page()

    async def _refuse(route: Any) -> None:
        await route.abort()

    await page.route("**/*", _refuse)
    await page.set_content(content, wait_until="domcontentloaded")
    return context, page


IN_MODULE_LOOP = pytest.mark.asyncio(loop_scope="module")


@IN_MODULE_LOOP
@pytest.mark.parametrize("feature", sorted(ai_generation.POSTING_FEATURES))
async def test_the_posting_draws_each_features_own_control_for_this_posting(_browser, feature):
    context, page = await _page(_browser, POSTING_WITH_URN)
    try:
        reading = await w.posting_control_reading(page, feature=feature, job_id=JOB)
    finally:
        await context.close()
    assert reading["guide_overlay_controls"] == 3
    assert reading["controls_naming_this_feature"] == 1
    assert reading["of_them_for_this_posting"] == 1
    assert reading["quota"]["matched"] == change.MATCHED_NOTHING
    assert reading["quota"]["searched_in"] == change.SEARCHED_IN_FEATURE_CARD
    assert w.posting_control_state(reading)[0] == w.FEATURE_DRAWN


@IN_MODULE_LOOP
async def test_control_the_capture_as_tracked_counts_zero_for_any_posting(_browser):
    """THE COUNT FOLLOWS THE PLANT: on the capture as it stands, with the urn
    redacted, no anchor names this posting, so the feature is not drawn here."""
    context, page = await _page(_browser, POSTING_AS_TRACKED)
    try:
        reading = await w.posting_control_reading(page, feature="match_details", job_id=JOB)
    finally:
        await context.close()
    assert reading["controls_naming_this_feature"] == 1 and reading["of_them_for_this_posting"] == 0
    assert w.posting_control_state(reading)[0] == w.FEATURE_NOT_DRAWN


@IN_MODULE_LOOP
async def test_a_control_for_another_posting_vetoes(_browser):
    context, page = await _page(_browser, POSTING_WITH_URN)
    try:
        reading = await w.posting_control_reading(page, feature="cover_letter", job_id=OTHER_JOB)
    finally:
        await context.close()
    assert reading["controls_naming_this_feature"] == 1 and reading["of_them_for_this_posting"] == 0
    state, why = w.posting_control_state(reading)
    assert state == w.FEATURE_NOT_DRAWN and "different posting" in why


@IN_MODULE_LOOP
async def test_a_limit_phrase_in_the_features_section_refuses(_browser):
    context, page = await _page(_browser, POSTING_WITH_URN)
    try:
        await page.evaluate(PLANT_JS, {"selector": 'a[href*="/preload/guideOverlay/"]',
                                       "lines": ["You have reached your monthly limit"]})
        reading = await w.posting_control_reading(page, feature="match_details", job_id=JOB)
    finally:
        await context.close()
    assert reading["quota"]["matched"] == change.MATCHED_LIMIT_STATE
    assert w.posting_control_state(reading)[0] == w.LIMIT_SHOWN
    assert "monthly limit" not in repr(reading)


@IN_MODULE_LOOP
async def test_his_profile_draws_the_enhance_control(_browser):
    context, page = await _page(_browser, PROFILE.read_text(encoding="utf-8"))
    try:
        reading = await w.profile_control_reading(page)
    finally:
        await context.close()
    # THREE IN THE MARKUP, TWO EXPOSED: the first sits inside an aria-hidden,
    # inert container (measured 2026-11-29), which Playwright's role engine
    # does not expose -- an inert copy is not the control he would press.
    assert PROFILE.read_text(encoding="utf-8").count("Enhance profile") == 3
    assert reading["enhance_controls"] == 2 and reading["of_them_visible"] == 2
    assert w.profile_control_state(reading)[0] == w.FEATURE_DRAWN


@IN_MODULE_LOOP
async def test_a_page_without_the_controls_is_not_drawn(_browser):
    context, page = await _page(_browser, OVERLAY_HTML)
    try:
        posting = await w.posting_control_reading(page, feature="stand_out", job_id=JOB)
        profile = await w.profile_control_reading(page)
    finally:
        await context.close()
    assert w.posting_control_state(posting)[0] == w.FEATURE_NOT_DRAWN
    assert w.profile_control_state(profile)[0] == w.FEATURE_NOT_DRAWN


def test_an_unreadable_page_settles_nothing():
    class _Broken:
        def locator(self, *_args: Any, **_kwargs: Any) -> Any:
            raise RuntimeError("a page string: Someone Example")

        def get_by_role(self, *_args: Any, **_kwargs: Any) -> Any:
            raise RuntimeError("a page string: Someone Example")

    import asyncio

    posting = asyncio.run(w.posting_control_reading(_Broken(), feature="stand_out", job_id=JOB))
    profile = asyncio.run(w.profile_control_reading(_Broken()))
    assert w.posting_control_state(posting)[0] == w.UNKNOWN
    assert w.profile_control_state(profile)[0] == w.UNKNOWN
    assert "Someone" not in repr((posting, profile))


# ---------------------------------------------------------------------------
# 4. The fire
# ---------------------------------------------------------------------------


class _Clock:
    """A fake clock whose sleep plants the synthetic generation on one tick."""

    def __init__(self, page: Any = None, plant_on: int = 0, cap: int = 400) -> None:
        self.now = 1000.0
        self.page, self.plant_on, self.cap, self.sleeps = page, plant_on, cap, 0

    def __call__(self) -> float:
        return self.now

    async def sleep(self, seconds: float) -> None:
        self.sleeps += 1
        assert self.sleeps <= self.cap, "the wait slept past its bound"
        self.now += max(seconds, 0.001)
        if self.plant_on and self.sleeps == self.plant_on:
            await self.page.evaluate(PLANT_JS, {"selector": 'section[role="log"]', "lines": list(LINES)})


class _Navigator:
    def __init__(self, landing: str = "", error: Any = None) -> None:
        self.landing, self.error, self.calls = landing, error, []

    async def goto(self, page: Any, url: str, **kwargs: Any) -> str:
        self.calls.append((url, kwargs))
        if self.error is not None:
            raise self.error
        await page.set_content(OVERLAY_HTML, wait_until="domcontentloaded")
        return self.landing or url


def _grant(action: str, target: str, quota: Any = None) -> writes.WriteGrant:
    facts = {"quota": quota if quota is not None else change.quota_in_tree({"c": []})}
    return writes.WriteGrant(action=action, target=target, token="not-a-real-token",
                             minted_at=time.monotonic(), consumed=True, performed=True,
                             observation=SimpleNamespace(facts=facts), sitting=SITTING)


def _spec(action: str) -> Any:
    return SimpleNamespace(action=action, unverifiable=None)


def _url(action: str, target: str) -> str:
    return w.address_template(action).format(target=target)


@IN_MODULE_LOOP
async def test_the_fire_loads_once_and_returns_what_the_overlay_drew(_browser, monkeypatch):
    action = "set_cover_letter_generated"
    _on(monkeypatch, f"cover_letter:{JOB}")
    context, page = await _page(_browser, "<html><body></body></html>")
    clock = _Clock(page, plant_on=3)
    monkeypatch.setitem(w.WAIT, "sleep", clock.sleep)
    monkeypatch.setitem(w.WAIT, "clock", clock)
    navigator, grant = _Navigator(), _grant(action, JOB)
    try:
        receipt = await _fire(navigator, page, grant, spec=_spec(action), url=_url(action, JOB))
    finally:
        await context.close()

    assert navigator.calls == [(_url(action, JOB), {"settle_ms": w.FIRST_READ_SETTLE_MS, "generation_of": grant})]
    assert receipt["performed"] is True and receipt["generated"] is True, receipt
    assert receipt["pages_loaded"] == 1 and receipt["presses"] == 0
    record = people_data.as_record(receipt["generated_text"])
    assert isinstance(record, people_data.GeneratedText) and record.generated_for == "cover_letter"
    assert record.text == " ".join(LINES)
    assert receipt["skeleton"] == '<section role="log" aria-live="polite"><p>x</p><p>x</p><p>x</p></section>'
    assert "Synthetic" not in receipt["skeleton"]
    assert receipt["ledger_line"]["outcome"] == "generated" and receipt["ledger_line"]["loads"] == 1
    assert "Synthetic" not in repr(w.ledger_lines()) and JOB not in repr(w.ledger_lines())
    assert receipt["quota"]["first_reading"]["matched"] == change.MATCHED_NOTHING
    assert receipt["first_reading"]["segments"] == 2


@IN_MODULE_LOOP
async def test_a_fire_that_changed_nothing_says_so_and_carries_no_text(_browser, monkeypatch):
    action = "set_profile_enhancement_generated"
    _on(monkeypatch, "enhance_profile:self")
    context, page = await _page(_browser, "<html><body></body></html>")
    clock = _Clock()
    monkeypatch.setitem(w.WAIT, "sleep", clock.sleep)
    monkeypatch.setitem(w.WAIT, "clock", clock)
    navigator = _Navigator(landing="https://www.linkedin.com/in/someone-shape-example/overlay/enhance/")
    try:
        receipt = await _fire(navigator, page, _grant(action, "self"), spec=_spec(action),
                               url=_url(action, "self"))
    finally:
        await context.close()
    assert receipt["performed"] is True and receipt["generated"] is False
    assert receipt["reason"] == change.NO_CHANGE_WITHIN_BOUND
    assert "generated_text" not in receipt and "skeleton" not in receipt
    assert receipt["waited_ms"] >= int(change.GENERATION_BOUND_S * 1000)
    assert receipt["ledger_line"]["outcome"] == change.NO_CHANGE_WITHIN_BOUND


@IN_MODULE_LOOP
async def test_a_landing_elsewhere_is_withheld_and_nothing_is_read(_browser, monkeypatch):
    action = "set_stand_out_generated"
    _on(monkeypatch, f"stand_out:{JOB}")
    context, page = await _page(_browser, "<html><body></body></html>")
    navigator = _Navigator(landing="https://www.linkedin.com/feed/?member=someone-shape-example")
    try:
        receipt = await _fire(navigator, page, _grant(action, JOB), spec=_spec(action), url=_url(action, JOB))
    finally:
        await context.close()
    assert receipt["performed"] == w.PERFORMED_UNKNOWN and receipt["reason"] == "landed_elsewhere"
    assert receipt["landed_where"] == w.NOT_THE_GUIDE_OVERLAY
    assert "someone-shape-example" not in repr(receipt)
    assert "generated" not in receipt and receipt["ledger_line"]["outcome"] == "landed_elsewhere"


async def test_a_load_that_failed_is_unknown_and_quotes_nothing(monkeypatch):
    action = "set_match_details_generated"
    _on(monkeypatch, f"match_details:{JOB}")
    navigator = _Navigator(error=RuntimeError("a page string: Someone Example"))
    receipt = await _fire(navigator, None, _grant(action, JOB), spec=_spec(action), url=_url(action, JOB))
    assert receipt["performed"] == w.PERFORMED_UNKNOWN and receipt["reason"] == "load_failed"
    assert receipt["load_error"] == "RuntimeError" and "Someone" not in repr(receipt)
    assert w.ledger_lines()[0]["loads"] == 1


async def test_a_door_refusal_loads_nothing_and_still_spends_the_cap(monkeypatch):
    action = "set_match_details_generated"
    _on(monkeypatch, f"match_details:{JOB}")
    navigator = _Navigator(error=WriteAttemptError("write blocked"))
    with pytest.raises(WriteAttemptError):
        await _fire(navigator, None, _grant(action, JOB), spec=_spec(action), url=_url(action, JOB))
    assert w.ledger_lines()[0]["loads"] == 0
    assert w.ledger_lines()[0]["outcome"] == "refused_before_the_load"
    assert w.gate_refusal(action, JOB)["error"] == "cap_spent"


async def test_a_limit_the_preview_read_refuses_before_the_act(monkeypatch):
    action = "set_match_details_generated"
    _on(monkeypatch, f"match_details:{JOB}")
    limited = change.quota_in_tree({"c": [{"x": "You have reached your monthly limit"}]},
                                   searched_in=change.SEARCHED_IN_FEATURE_CARD)
    navigator = _Navigator()
    with pytest.raises(WriteAttemptError) as caught:
        await _fire(navigator, None, _grant(action, JOB, quota=limited), spec=_spec(action),
                     url=_url(action, JOB))
    assert change.QUOTA_STATE_SHOWN in str(caught.value) and "monthly limit" not in str(caught.value)
    assert navigator.calls == [] and w.ledger_lines() == []


@IN_MODULE_LOOP
async def test_a_limit_the_overlay_draws_first_stops_the_wait(_browser, monkeypatch):
    action = "set_cover_letter_generated"
    _on(monkeypatch, f"cover_letter:{JOB}")
    context, page = await _page(_browser, "<html><body></body></html>")
    clock = _Clock()
    monkeypatch.setitem(w.WAIT, "sleep", clock.sleep)
    monkeypatch.setitem(w.WAIT, "clock", clock)

    class _LimitNavigator(_Navigator):
        async def goto(self, page: Any, url: str, **kwargs: Any) -> str:
            landed = await super().goto(page, url, **kwargs)
            await page.evaluate(PLANT_JS, {"selector": "main", "lines": ["Limit reached for this month"]})
            return landed

    try:
        receipt = await _fire(_LimitNavigator(), page, _grant(action, JOB), spec=_spec(action),
                               url=_url(action, JOB))
    finally:
        await context.close()
    assert receipt["stopped"] == change.QUOTA_STATE_SHOWN and receipt["performed"] is True
    assert clock.sleeps == 0 and "Limit reached" not in repr(receipt)


async def test_nothing_raises_after_the_load(monkeypatch):
    action = "set_cover_letter_generated"
    _on(monkeypatch, f"cover_letter:{JOB}")

    class _Closing:
        async def content(self) -> Any:
            raise RuntimeError("a page string: Someone Example")

        async def set_content(self, *_args: Any, **_kwargs: Any) -> None:
            return None

    receipt = await _fire(_Navigator(), _Closing(), _grant(action, JOB), spec=_spec(action),
                           url=_url(action, JOB))
    assert receipt["reason"] == "measurement_failed" and receipt["performed"] == w.PERFORMED_UNKNOWN
    assert receipt["measurement_error"] == "RuntimeError" and "Someone" not in repr(receipt)


@pytest.mark.parametrize("unredeemed", ["consumed", "performed"])
async def test_the_fire_refuses_a_grant_perform_did_not_hand_it(monkeypatch, unredeemed):
    action = "set_cover_letter_generated"
    _on(monkeypatch, f"cover_letter:{JOB}")
    grant = _grant(action, JOB)
    setattr(grant, unredeemed, False)
    navigator = _Navigator()
    with pytest.raises(WriteAttemptError):
        await _fire(navigator, None, grant, spec=_spec(action), url=_url(action, JOB))
    assert navigator.calls == [] and w.ledger_lines() == []


@pytest.mark.parametrize("missing", [w.FEATURE_FLAG, w.GO_VARIABLE, writes.WRITES_FLAG])
async def test_the_fire_rechecks_every_gate_before_the_act(monkeypatch, missing):
    action = "set_cover_letter_generated"
    _on(monkeypatch, f"cover_letter:{JOB}")
    monkeypatch.delenv(missing)
    navigator = _Navigator()
    with pytest.raises(WriteAttemptError):
        await _fire(navigator, None, _grant(action, JOB), spec=_spec(action), url=_url(action, JOB))
    assert navigator.calls == [] and w.ledger_lines() == []


async def test_the_fire_rechecks_the_cap_before_the_act(monkeypatch):
    action = "set_cover_letter_generated"
    _on(monkeypatch, f"cover_letter:{JOB}")
    w._reserve("cover_letter", JOB)
    navigator = _Navigator()
    with pytest.raises(WriteAttemptError):
        await _fire(navigator, None, _grant(action, JOB), spec=_spec(action), url=_url(action, JOB))
    assert navigator.calls == []


# ---------------------------------------------------------------------------
# 5. It presses nothing, types nothing, writes no file, and loads one address
# ---------------------------------------------------------------------------

_TREE = ast.parse(MODULE.read_text(encoding="utf-8"))
_PRESS_CALLS = {"click", "dblclick", "fill", "type", "press", "check", "uncheck", "tap",
                "select_option", "set_input_files", "dispatch_event", "hover", "focus"}


def test_the_module_presses_and_types_nothing():
    called = {node.func.attr for node in ast.walk(_TREE)
              if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)}
    assert not called & _PRESS_CALLS, sorted(called & _PRESS_CALLS)


def test_the_module_writes_no_file():
    names = {node.id for node in ast.walk(_TREE) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(_TREE) if isinstance(node, ast.Attribute)}
    assert "open" not in names
    assert not attributes & {"write_text", "write_bytes", "mkdir", "unlink", "dump"}, attributes


def test_the_module_runs_no_script_in_the_page():
    """NO EVALUATE: the package admits evaluate waivers in dom.py alone, capped by
    ruling DOM-WAIVER-25-J110, so every reading here is Playwright's own read."""
    called = {node.func.attr for node in ast.walk(_TREE)
              if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)}
    assert not {name for name in called if name.startswith("evaluate")}, called
    assert not readonly.scan_source_for_mutations(MODULE.read_text(encoding="utf-8"))


def _lowered_names(tree: Any) -> Any:
    """The script's reading with attribute names lowercased -- the one named
    difference of the document parse (an SVG ``viewBox`` reads ``viewbox``)."""
    if not isinstance(tree, dict) or "x" in tree:
        return tree
    return {"t": tree["t"], "a": [[name.lower(), value] for name, value in tree["a"]],
            "c": [_lowered_names(child) for child in tree["c"]]}


#: The synthetic overlay with one of each element neither reading walks --
#: neither tracked capture carries a script or a style, so the skip rule is
#: exercised here (a mutant that walked them survived until this case).
SKIPPED_KINDS_HTML = OVERLAY_HTML.replace(
    "</main>",
    "<script>var syntheticCounter = 1;</script><style>.synthetic { color: red; }</style>"
    "<template><p>Synthetic template words</p></template>"
    "<noscript>Synthetic noscript words</noscript></main>",
)


@IN_MODULE_LOOP
@pytest.mark.parametrize("content", ["posting", "profile", "overlay", "planted", "skipped_kinds"])
async def test_the_document_reading_is_the_scripts_reading(_browser, content):
    """THE PIN: ``tree_from_html(page.content())``, which the fire reads, equals
    ``OVERLAY_TREE_JS``, lane build30's script, on the same page -- the two
    tracked captures, the synthetic overlay, that overlay after a plant, and
    that overlay carrying a script, a style, a template and a noscript."""
    markup = {"posting": POSTING_WITH_URN, "profile": PROFILE.read_text(encoding="utf-8"),
              "overlay": OVERLAY_HTML, "planted": OVERLAY_HTML,
              "skipped_kinds": SKIPPED_KINDS_HTML}[content]
    context, page = await _page(_browser, markup)
    try:
        if content == "planted":
            await page.evaluate(PLANT_JS, {"selector": 'section[role="log"]', "lines": list(LINES)})
        scripted = await page.evaluate(change.OVERLAY_TREE_JS, {
            "selector": change.OVERLAY_ROOT_SELECTOR, "nodes": change.TREE_NODE_BUDGET,
            "depth": change.TREE_DEPTH_BUDGET,
        })
        parsed = change.tree_from_html(await page.content())
    finally:
        await context.close()
    assert parsed == _lowered_names(scripted)


def test_a_document_without_a_body_reads_as_none():
    assert change.tree_from_html("") is None
    assert change.tree_from_html(None) is None


def test_one_load_and_it_asks_for_the_generation_door():
    gotos = [node for node in ast.walk(_TREE)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and node.func.attr == "goto"]
    assert len(gotos) == 1
    assert {kw.arg for kw in gotos[0].keywords} == {"settle_ms", "generation_of"}
    owner = [fn.name for fn in ast.walk(_TREE) if isinstance(fn, ast.AsyncFunctionDef)
             and any(node is gotos[0] for node in ast.walk(fn))]
    assert owner == ["fire"]


def test_the_quota_wording_holds_in_every_receipt_field():
    """No receipt sentence claims a limit or its absence."""
    for sentence in (w.ACT_SENTENCE, w.KEPT_SENTENCE):
        assert "no limit" not in sentence.casefold() and "unlimited" not in sentence.casefold()
    keys = {node.value for node in ast.walk(_TREE) if isinstance(node, ast.Constant)
            and isinstance(node.value, str)}
    assert "limit_reached" not in keys and "indicator" not in keys


# ---------------------------------------------------------------------------
# 6. The preview's success path, for every action (lane build31b, 2026-11-29:
#    review31's B1)
# ---------------------------------------------------------------------------
#
# B1, VERIFIED by review31: ``preview_block`` still read ``_LEDGER``, which
# 6952066a deleted, so EVERY generation preview raised NameError -- after its
# one load and after ``mint``, a grant left in memory whose token never
# reached the caller. CI stayed green because no test rendered a generation
# preview's success path. These do, end to end through ``writes.preview``:
# the real ``observe`` reading a tracked capture through the read door, the
# real ``mint``, the real ``_render``. And the work is ordered so a failure
# costs nothing: the generation block's page-independent half is resolved
# BEFORE the load, and the whole block before ``mint``.


class _ReadNavigator:
    """The preview's ONE load, served from a tracked capture: it records the
    address, puts the capture on the page, and lands where it was sent."""

    def __init__(self, markup: str) -> None:
        self.markup, self.calls = markup, []

    async def goto(self, page: Any, url: str, **kwargs: Any) -> str:
        self.calls.append(url)
        await page.set_content(self.markup, wait_until="domcontentloaded")
        return url


PREVIEW_CASES = [(action, w.SELF_TARGET if action in w.PROFILE_ACTIONS else JOB)
                 for action in sorted(w.ACTIONS)]


def _capture(action: str) -> str:
    return PROFILE.read_text(encoding="utf-8") if action in w.PROFILE_ACTIONS else POSTING_WITH_URN


async def _preview(browser: Any, action: str, target: str) -> tuple[dict[str, Any], _ReadNavigator]:
    context, page = await _page(browser, "<html><body></body></html>")
    navigator = _ReadNavigator(_capture(action))
    try:
        block = await writes.preview(writes.spec_for_action(action), target=target,
                                     navigator=navigator, page=page)
    finally:
        await context.close()
    return block, navigator


@IN_MODULE_LOOP
@pytest.mark.parametrize("action, target", PREVIEW_CASES)
async def test_the_preview_renders_its_confirm_block_for_every_action(_browser, monkeypatch, action, target):
    """THE SUCCESS PATH B1 broke: one load, one grant, its token handed back,
    and the generation's own block, the cap counted for this sitting."""
    _on(monkeypatch, f"{w.ACTION_FEATURES[action]}:{target}")
    block, navigator = await _preview(_browser, action, target)

    assert len(navigator.calls) == 1, "a preview makes exactly one load"
    token = block.get("to_confirm")
    assert token, block.get("error") or sorted(block)
    assert list(writes._GRANTS) == [token], "exactly one grant, and it is the one handed back"
    generation = block["generation"]
    assert generation["feature"] == w.ACTION_FEATURES[action]
    assert generation["cap"] == {"per_feature": w.CAP_PER_FEATURE, "per_sitting": w.CAP_PER_SESSION,
                                 "sitting": SITTING, "fired_in_this_sitting": 0}
    assert generation["what_the_page_showed"], "the reading's counts reach the block he reads"


@IN_MODULE_LOOP
async def test_the_preview_counts_the_places_this_sitting_has_spent(_browser, monkeypatch):
    _on(monkeypatch, f"match_details:{JOB},cover_letter:{JOB}")
    w._reserve("match_details", JOB)
    block, _navigator = await _preview(_browser, "set_cover_letter_generated", JOB)

    assert block["generation"]["cap"]["fired_in_this_sitting"] == 1


async def test_a_preview_whose_generation_block_cannot_resolve_loads_nothing(monkeypatch):
    """ORDERED SO A FAILURE COSTS NO LOAD: what the block needs that no page
    holds is resolved before the preview's one load."""
    action = "set_cover_letter_generated"
    _on(monkeypatch, f"cover_letter:{JOB}")

    def _cannot(_action: str) -> Any:
        raise RuntimeError("planted: the block cannot be resolved")

    monkeypatch.setattr(w, "preview_preflight", _cannot)
    navigator = _ReadNavigator(POSTING_WITH_URN)
    with pytest.raises(RuntimeError):
        await writes.preview(writes.spec_for_action(action), target=JOB, navigator=navigator, page=object())
    assert navigator.calls == [] and not writes._GRANTS


@IN_MODULE_LOOP
async def test_a_preview_whose_generation_block_fails_after_the_load_mints_nothing(_browser, monkeypatch):
    """AND NO GRANT BEFORE THE BLOCK IS BUILT: the page's counts can only come
    after the load, so the load is spent -- but no grant is left behind with
    a token nobody was handed."""
    action = "set_cover_letter_generated"
    _on(monkeypatch, f"cover_letter:{JOB}")

    def _fails(*_args: Any, **_kwargs: Any) -> Any:
        raise RuntimeError("planted: the block failed after the load")

    monkeypatch.setattr(w, "preview_block", _fails)
    with pytest.raises(RuntimeError):
        await _preview(_browser, action, JOB)
    assert not writes._GRANTS, "a grant was minted before its block could be built"
