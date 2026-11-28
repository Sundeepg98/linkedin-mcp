"""The hashtag page stays HELD: the press-gate tests its admission waits on (lane admit29).

HASHTAG-ADMISSION-WAITS-FOR-A-REFUSING-BASIS (the orchestrator, 2026-11-27
13:30; registered): the hashtag page ``/feed/hashtag/`` is not admitted, because
READ-PAST-AN-ACT-SUBSTRING's condition -- the press gate still refusing every
control -- is unmet: ``press.SENSITIVITY_BASES`` matches ``/feed/`` by
containment and gives the page the feed's press basis. N 59 and N 60 keep their
ADMIT step. Reopener: a refusing press basis for the page, a wave-8 design item.

MEASURED, and re-measured by the control below: with the candidate line
installed in memory, ``press.sensitivity_basis`` gives the page the feed's
``sensitive`` basis by containment, and ``press.evaluate`` PERMITS a pre-press
attempt on BOTH sanctioned shapes. Before this file, no shipped test caught an
admission made in spite of the hold: lane admit-prep28 installed the line in
memory over the boundary's pure tests, and only prose counts and the next-step
ledger turned red (its plan, section 6.2). The orchestrator's decision of
2026-11-28 (20:5x) on that plan: add the missing test BEFORE any hashtag
admission is ever proposed again, and keep the page held.

FOUR TESTS:

1. THE HOLD: the shipped boundary refuses the page, in both slash forms.
2. THE GUARD, green today and red on any admission made in spite of the hold:
   wherever the shipped boundary admits a hashtag page, the press gate must
   refuse a pre-press attempt there on every sanctioned shape.
3. ITS CONTROL, shown failing: plant the line and a permitting basis, and the
   guard reports every spelling on every shape. The basis is planted so the
   control does not depend on today's containment: it keeps proving the guard
   can fail after wave 8 changes the table.
4. THE WAVE-8 RED-FIRST TEST, RED TODAY and so marked ``strict`` xfail: with
   the line installed, the press gate refuses every sanctioned shape. The day a
   refusing basis lands, it passes, strict turns that pass into a failure, and
   the marker comes off in the same commit. Only then may an admission be
   proposed, on the ruling's reopener.

Nothing here opens a page.
"""

from __future__ import annotations

import re

import pytest

from linkedin_server import press, readonly

B = "https://www.linkedin.com"

RULING = "HASHTAG-ADMISSION-WAITS-FOR-A-REFUSING-BASIS"

#: NAMED only: no tracked capture draws a ``/feed/hashtag/`` link (session 11's
#: hashtags in posts link to the search; session 12's hashtag results draw none).
PAGE = f"{B}/feed/hashtag/placeholder/"
SPELLINGS = (PAGE, PAGE.rstrip("/"))

#: The candidate line lane admit-prep28 measured: the class a tool's tag
#: argument would fill, both slash forms.
CANDIDATE = re.compile(r"^https://www\.linkedin\.com/feed/hashtag/[a-z0-9]{1,100}/?$")

#: A basis that permits a pre-press attempt, planted only by the control.
PERMITTING = (
    "/feed/hashtag/",
    {"kind": "sensitive", "counters": ("toggles_off",), "why": "planted by this test"},
)


def _install_line(monkeypatch) -> None:
    monkeypatch.setattr(
        readonly, "_ALLOWED_URL_PATTERNS", readonly._ALLOWED_URL_PATTERNS + (CANDIDATE,)
    )


def violations() -> list[tuple[str, str]]:
    """Every (spelling, shape) where the boundary admits a hashtag page AND the
    press gate's pre-press half would permit an attempt there."""
    found = []
    for url in SPELLINGS:
        if not readonly.is_read_url(url):
            continue
        for shape in press.SANCTIONED_SHAPES:
            verdict = press.evaluate(url=url, shape=shape)
            if verdict.get("permitted_to_attempt"):
                found.append((url, shape))
    return found


def test_the_hashtag_page_is_refused_today():
    for url in SPELLINGS:
        assert not readonly.is_read_url(url), (
            f"{url} is admitted. {RULING} holds it until a refusing press basis "
            "exists; the guard below says whether one does."
        )


def test_no_hashtag_page_is_admitted_where_the_press_gate_would_permit_an_attempt():
    assert violations() == [], (
        f"{RULING}: a hashtag page is admitted while the press gate would permit a "
        f"pre-press attempt there: {violations()}. Revert the admission, or land the "
        "refusing basis first."
    )


def test_control_a_planted_admission_with_a_permitting_basis_is_caught(monkeypatch):
    _install_line(monkeypatch)
    monkeypatch.setattr(press, "SENSITIVITY_BASES", (PERMITTING,) + tuple(press.SENSITIVITY_BASES))
    assert all(readonly.is_read_url(url) for url in SPELLINGS)
    assert sorted(violations()) == sorted(
        (url, shape) for url in SPELLINGS for shape in press.SANCTIONED_SHAPES
    )


@pytest.mark.xfail(
    strict=True,
    reason=(
        f"{RULING}: with the line installed, press.evaluate PERMITS a pre-press "
        "attempt on both sanctioned shapes (the feed's basis, by containment). "
        "Wave 8's refusing basis makes this pass; then remove this marker."
    ),
)
def test_with_the_line_installed_the_press_gate_refuses_every_sanctioned_shape(monkeypatch):
    _install_line(monkeypatch)
    assert readonly.is_read_url(PAGE)
    for url in SPELLINGS:
        for shape in press.SANCTIONED_SHAPES:
            verdict = press.evaluate(url=url, shape=shape)
            assert verdict.get("refused"), (url, shape, verdict)
