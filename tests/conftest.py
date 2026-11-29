"""Fakes for a browser that is never launched.

No test in this suite reaches the network or an account, and the first half is
ENFORCED, not asked: ``tests/network_guard.py``, registered below, refuses
every request a test's browser makes to an address off this machine and fails
that test by name. It was false until 2026-09-27 -- eleven tests sent a fresh
headless Chromium to LinkedIn on every run -- and nothing said so. Nor does
any test connect to the CDP port, where the live lane's Chrome listens:
``tests/cdp_port_guard.py``, registered beside it, refuses that connection
and fails the test by name. One test made it on every run until 2026-09-28
-- the tool-envelope harness, driving ``linkedin_cdp_status`` -- and nothing
said so either. Nearly all
of the tests run with no Chromium either, on the fakes below: they stand in for the three
Playwright objects this server touches -- a page, its browser context, and
its request context -- and they RECORD what was asked of them, so a test can
assert not just the answer but that the question was actually put to
LinkedIn.

The exception is ``test_profile_views_fixture.py``, which launches a LOCAL
headless Chromium over frozen markup and still touches nothing outside this
machine. It has to: the bug it pins lives in a DOM walk, and a fake page
cannot walk a DOM. That module says more about why.

That recording is the point. The failure this suite exists to prevent is a
server that reports a live session without ever asking whether there is one,
and the only way to catch that is to count the requests.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any, Optional

import pytest

#: THE NETWORK GUARD AND THE CDP PORT GUARD, for every test in every run: CI
#: and local, no flag. THE LOCAL RUN GUARD beside them (2026-11-29) refuses a
#: local run that is distributed (-n) or that would compete with a live
#: session; only a GitHub Actions runner is exempt (GITHUB_ACTIONS=true with
#: RUNNER_OS set), never bare CI=1.
pytest_plugins = ("tests.network_guard", "tests.cdp_port_guard", "tests.local_run_guard")


@pytest.fixture(autouse=True)
def _never_write_the_real_session_store(tmp_path, monkeypatch):
    """No test may touch the operator's session file. Enforced, not asked.

    THIS EXISTS BECAUSE IT ALREADY HAPPENED. ``login_via_browser`` harvests
    cookies into a module-level ``SESSION_STORE`` pointed at the real
    ``_state/session.json``. Tests drive that function with a ``FakePage``
    whose cookies are ``{"li_at": "pending"}`` -- so the suite wrote a
    seven-character fake credential into the operator's live state directory,
    and it sat there looking like a real stored session.

    An autouse fixture rather than a convention: the failure was not that
    somebody forgot to patch it, it is that nothing MADE them. Redirecting the
    path for every test means a future harvest added anywhere is caught by
    construction rather than by whoever reviews it noticing.

    Belt and braces -- the store object is redirected AND the module constant,
    because code may resolve either.
    """
    from linkedin_server import browser as browser_module
    from linkedin_server import session_store as store_module

    sandbox = tmp_path / "session.json"
    monkeypatch.setattr(store_module, "SESSION_PATH", sandbox, raising=False)
    monkeypatch.setattr(
        browser_module.SESSION_STORE, "path", sandbox, raising=False
    )
    yield sandbox


@pytest.fixture(autouse=True)
def _never_write_the_real_generation_ledger(tmp_path, monkeypatch):
    """No test may write the AI generations' persistent ledger. Enforced, not asked.

    Since lane build31b (2026-11-29, review31's F2) the generation cap counts
    one file per sitting under the server's own ``_state/ai-generation/``, so
    it outlives a restart. A test that reserved a line there would SPEND a
    real sitting's place -- and a test's ``discard_ledger`` would hand it back.
    The same rule as the session store above: every test's ledger directory is
    its own temporary one, by construction. ``ai_generation_ledger.discard_all``
    refuses the real directory as well.
    """
    from linkedin_server import ai_generation_ledger as ledger_module

    sandbox = tmp_path / "ai-generation"
    monkeypatch.setattr(ledger_module, "LEDGER_DIR", sandbox)
    yield sandbox


class FakeResponse:
    """A Playwright APIResponse stand-in."""

    def __init__(self, status: int, body: Any = ""):
        self.status = status
        self._body = body if isinstance(body, str) else json.dumps(body)

    async def text(self) -> str:
        return self._body


class FakeRequestContext:
    """``page.request`` -- hands back queued responses and logs every call."""

    def __init__(self, responses: Optional[list] = None, default: Any = None):
        self._queue = list(responses or [])
        #: Returned once the queue empties. Lets a test model "LinkedIn keeps
        #: saying no" without guessing how many times the server will ask.
        self.default = default
        self.calls: list[dict[str, Any]] = []

    async def get(self, url: str, headers=None, timeout=None):
        self.calls.append({"url": url, "headers": dict(headers or {})})
        if not self._queue and self.default is not None:
            return self.default
        if not self._queue:
            raise AssertionError(
                f"unexpected request to {url}: the fake has no response left. "
                "A test that runs out of queued responses is usually a server "
                "asking more often than the test expected."
            )
        item = self._queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    def queue(self, *responses) -> None:
        self._queue.extend(responses)


class FakeBrowserContext:
    """``page.context`` -- owns the cookie jar."""

    def __init__(
        self,
        cookies: Optional[dict[str, str]] = None,
        expiries: Optional[dict[str, float]] = None,
    ):
        self.jar = dict(cookies or {})
        #: name -> expiry, seconds since the epoch. Playwright reports -1 for
        #: a cookie that dies with the browser, and that is the default here
        #: because it is what LinkedIn's JSESSIONID actually is.
        self.expiries = dict(expiries or {})
        self.cookie_reads = 0

    async def cookies(self, url: Optional[str] = None) -> list[dict[str, Any]]:
        self.cookie_reads += 1
        return [
            {"name": k, "value": v, "expires": self.expiries.get(k, -1)}
            for k, v in self.jar.items()
        ]


class FakePage:
    """A page that can be navigated, read and closed, and remembers all three."""

    def __init__(
        self,
        *,
        cookies: Optional[dict[str, str]] = None,
        responses: Optional[list] = None,
        url: str = "https://www.linkedin.com/feed/",
        evaluate_result: Any = None,
        default_response: Any = None,
        expiries: Optional[dict[str, float]] = None,
        cookies_after_goto: Optional[dict[str, str]] = None,
    ):
        self.context = FakeBrowserContext(cookies, expiries)
        #: Cookies LinkedIn issues once a page is actually loaded. This is how
        #: a cold browser behaves: the persistent li_at is already in the jar,
        #: and the session cookie the identity call needs only appears after
        #: something has been fetched.
        self.cookies_after_goto = dict(cookies_after_goto or {})
        self.request = FakeRequestContext(responses, default=default_response)
        self.url = url
        self.gotos: list[str] = []
        self.evaluations: list[tuple[str, Any]] = []
        self.evaluate_result = evaluate_result
        self._closed = False
        #: url the next goto should land on, if it differs from the target
        #: (a redirect to the auth wall, for instance).
        self.redirect_to: Optional[str] = None
        #: What ``page.inner_text(selector)`` hands back. The job tracker reads
        #: this to get LinkedIn's own per-tab counts, which is what lets it
        #: tell an empty list from a failed one -- so a test that wants to
        #: model "the tab says 4 but nothing parsed" sets this.
        self.inner_text_result: Any = ""
        self.inner_text_calls: list[str] = []
        #: The ceiling each read was given, in call order. Recorded rather than
        #: swallowed for the same reason every other question here is recorded:
        #: a bound the caller passes is part of what was ASKED, and a fake that
        #: drops it cannot be used to check that a read is bounded at all.
        self.inner_text_timeouts: list[Any] = []

    async def inner_text(self, selector: str, timeout: Any = None, **_kwargs) -> str:
        # ``timeout`` IS PART OF THE REAL SIGNATURE, and leaving it out cost a
        # full suite run to find. Playwright's page reads AUTO-WAIT, so
        # ``read_main_text`` passes a ceiling; this fake accepted only the
        # selector, raised TypeError on the keyword, and the production
        # ``except Exception`` around that read turned the TypeError into
        # "the page drew no main". NINE tests in test_tools.py then failed on
        # a parsed count of None, several layers from the cause, and nothing
        # anywhere reported that the read had not run.
        #
        # THE RULE THIS FAKE NOW CARRIES: a stand-in must accept everything the
        # real API accepts. One that models a NARROWER signature does not fail
        # where the real one would succeed -- it fails where the real one
        # succeeds, and a broad ``except`` turns that into a plausible answer.
        self.inner_text_calls.append(selector)
        self.inner_text_timeouts.append(timeout)
        result = self.inner_text_result
        if isinstance(result, Exception):
            raise result
        return str(result)

    async def goto(self, url: str, **kwargs) -> None:
        self.gotos.append(url)
        self.url = self.redirect_to or url
        if self.cookies_after_goto:
            self.context.jar.update(self.cookies_after_goto)
            self.cookies_after_goto = {}

    async def wait_for_load_state(self, *args, **kwargs) -> None:
        return None

    async def wait_for_timeout(self, *args, **kwargs) -> None:
        return None

    async def evaluate(self, script: str, arg: Any = None) -> Any:
        self.evaluations.append((script, arg))
        result = self.evaluate_result
        if isinstance(result, Exception):
            raise result
        return result

    def is_closed(self) -> bool:
        return self._closed

    def close_window(self) -> None:
        """Simulate the operator closing the login window."""
        self._closed = True

    async def close(self) -> None:
        """Playwright's own page.close(). Used by the attach-mode teardown."""
        self._closed = True


def me_response(
    first: str = "Alex",
    last: str = "R",
    public_id: str = "alex-r",
) -> FakeResponse:
    """A 200 from /voyager/api/me shaped the way LinkedIn shapes it."""
    return FakeResponse(
        200,
        {
            "data": {
                "plainId": 123456,
                "miniProfile": {
                    "firstName": first,
                    "lastName": last,
                    "publicIdentifier": public_id,
                },
            },
            "included": [],
        },
    )


@pytest.fixture
def signed_in_page() -> FakePage:
    """A page whose identity endpoint answers with a member."""
    return FakePage(cookies={"li_at": "live", "JSESSIONID": '"ajax:99"'},
                    responses=[me_response()])


@pytest.fixture
def signed_out_page() -> FakePage:
    """A page holding a cookie that LinkedIn refuses.

    This is the shape of the bug this server was built to avoid: the cookie is
    right there, and the answer is still no.
    """
    return FakePage(cookies={"li_at": "stale", "JSESSIONID": '"ajax:1"'},
                    responses=[FakeResponse(401, "")])


@pytest.fixture
def patched_navigation(monkeypatch):
    """Replace BROWSER.goto with a recorder, so nothing launches Chromium."""
    from linkedin_server import browser as browser_module

    navigations: list[str] = []

    async def fake_goto(page, url, **kwargs):
        navigations.append(url)
        await page.goto(url)
        return page.url

    monkeypatch.setattr(browser_module.BROWSER, "goto", fake_goto)
    return navigations


class FakeRateClock:
    """The rate slot's clock for tests: a sleep moves time on, nothing waits.

    ``LinkedInBrowser.goto`` spaces navigations by
    ``config.MIN_NAVIGATION_INTERVAL_S``, the ruled 20 s by default since
    2026-11-26. On this clock the production code still computes every wait;
    the wait is RECORDED in ``sleeps`` and added to ``now`` instead of slept,
    so a test can assert the 20 s exactly and never spend them.

    IT STARTS FAR FROM ZERO ON PURPOSE. The slot reads a
    ``_last_navigation_at`` of 0.0 as "never navigated", so a clock starting
    at 0.0 would stamp the first load as no load at all and silently skip
    the wait before the second.
    """

    def __init__(self, start: float = 1_000_000.0) -> None:
        self.now = start
        self.sleeps: list[float] = []
        #: The clock and sleeper production had bound before this test
        #: replaced them, for ``real_rate_clock`` to put back.
        self.production: tuple[Any, Any] = (None, None)

    def monotonic(self) -> float:
        return self.now

    async def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds
        await asyncio.sleep(0)  # still a yield point, as the real one is


@pytest.fixture(autouse=True)
def rate_clock(request, monkeypatch):
    """EVERY TEST RUNS THE RATE SLOT ON A FAKE CLOCK, FROM A COLD SLOT.

    Two things this stops, and the default made both expensive: at 20 s
    between navigations (``config.MIN_NAVIGATION_INTERVAL_S`` since
    2026-11-26, the ruled pace; 3 s before),

    * a test that navigates a real ``LinkedInBrowser`` twice would sleep the
      full interval for real, once per extra load; and
    * a stamp one test left on the module singleton ``BROWSER`` would make the
      NEXT test's first load wait -- an order-dependent cost, since xdist's
      ``--dist loadfile`` orders files by the shard plan. Each test starts on
      a cold slot, as a fresh server process does.

    A test that must see the production sleeper asks for ``real_rate_clock``.
    A test that slept on this clock carries the junit property
    ``rate_slot_fake_sleep_s`` -- the seconds it would have slept for real --
    so CI's junit names every test that relies on it.
    """
    from linkedin_server import browser as browser_module

    clock = FakeRateClock()
    clock.production = (browser_module._rate_clock, browser_module._rate_sleep)
    monkeypatch.setattr(browser_module, "_rate_clock", clock.monotonic)
    monkeypatch.setattr(browser_module, "_rate_sleep", clock.sleep)
    browser_module.BROWSER._last_navigation_at = 0.0
    yield clock
    if clock.sleeps:
        request.node.user_properties.append(
            ("rate_slot_fake_sleep_s", round(sum(clock.sleeps), 2))
        )


@pytest.fixture
def real_rate_clock(rate_clock, monkeypatch):
    """Opt OUT of the fake rate clock: this test sleeps the slot for real.

    For the few tests that prove the production sleeper actually sleeps --
    with a small interval of their own, never the ruled 20 s.
    """
    from linkedin_server import browser as browser_module

    clock, sleep = rate_clock.production
    monkeypatch.setattr(browser_module, "_rate_clock", clock)
    monkeypatch.setattr(browser_module, "_rate_sleep", sleep)


@pytest.fixture(autouse=True)
def _caplog_can_hear_the_linkedin_logger(caplog):
    """Let ``caplog`` receive records from the ``linkedin`` logger.

    WITHOUT THIS, EVERY caplog ASSERTION IN THIS SUITE READS AN EMPTY CHANNEL.
    ``linkedin_server/config.py`` sets ``logger.propagate = False``, and that is
    deliberate and load-bearing: this server speaks the MCP stdio protocol, and
    a log record reaching stdout corrupts the transport. So the production
    property must not be weakened to make tests work.

    pytest's ``caplog`` installs its handler on the ROOT logger, which records
    reach only by propagation -- so with propagation off it captured nothing
    from this package, ever.

    **WHAT THAT COST, and it is why this is autouse.**
    ``tests/leakwalk.py::assert_no_leak`` appends ``caplog.text`` and every
    record into the haystack it then asserts is CLEAN. An empty channel
    satisfies an absence check perfectly, so the log half of that guard could
    not fire at 14 call sites. Its own docstring says ``caplog`` "is not
    optional in spirit: a credential that reaches a log file has left the
    process, and a leak test that reads only the return value was measured
    green against exactly that build" -- the hazard was understood and the
    wire was cut.

    Attaching the handler to the named logger, rather than flipping
    ``propagate``, keeps the stdio guarantee exactly as it is in production.

    **MEASURED AGAIN 2026-09-28: THE HANDLER IS HALF, THE LEVEL IS THE OTHER.**
    On pytest 9.1.1 caplog's handler reaches a non-propagating logger by
    itself (a probe with no conftest heard an INFO record), so this fixture is
    now a second route to the same handler, kept. What neither route gives is
    the LEVEL: the ``linkedin`` logger keeps its own INFO, and
    ``caplog.at_level(logging.DEBUG)`` with no ``logger=`` lowers only the
    root, so a DEBUG record is dropped before any handler sees it and an
    absence asserted over the capture passes on a build that logs the value.
    18 sites had that shape; lower the package logger too, and prove a DEBUG
    control record comes back. The rule is held by
    ``tests/test_a_debug_capture_lowers_the_package_logger.py``.
    """
    import logging

    package_logger = logging.getLogger("linkedin")
    package_logger.addHandler(caplog.handler)
    try:
        yield caplog
    finally:
        package_logger.removeHandler(caplog.handler)


def pytest_addoption(parser):
    """THE SYNTHETIC-PEOPLE GUARD'S SCOPED LOCAL MODE (lane infra26, 2026-11-26).

    ``--people-guard-scope=changed`` makes
    ``tests/test_fixtures_hold_only_synthetic_people.py`` read only the tracked
    fixtures changed since the merge base with ``--people-guard-base``
    (default ``origin/master``), so a lane's local gate is O(its change). The
    default, ``all``, is the full sweep, and CI passes neither option, so CI
    keeps sweeping every tracked fixture. That file's "THE SCOPED LOCAL MODE"
    section states what the scoped mode does not run.
    """
    group = parser.getgroup("people-guard", "the synthetic-people fixture guard")
    group.addoption("--people-guard-scope", choices=("all", "changed"), default="all",
                    help="all (default, what CI runs) or changed: only the tracked "
                         "fixtures changed since the merge base with --people-guard-base")
    group.addoption("--people-guard-base", default="origin/master",
                    help="the ref the scoped mode measures change against "
                         "(default origin/master)")
