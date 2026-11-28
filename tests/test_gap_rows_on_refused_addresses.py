"""The refused-address check must RUN, and must still be able to FAIL.

WHY THE SCRIPT ALONE IS NOT ENOUGH. `scripts/check_gap_rows_on_refused_addresses.py`
was shown failing on the real pre-edit census -- it convicts the eight rows the
write-partition wave moved -- but a check that runs only when somebody
remembers to run it is a check that has already stopped working and nobody has
noticed yet. This is the house pattern, copied from
`tests/test_contingent_writeoffs_carry_a_reopener.py`.

THREE TESTS, AND THE LAST TWO ARE THE ONES THAT WILL SAVE SOMEBODY. The first
asserts the pinned property. The second re-runs the script's own
`--demonstrate-red`, which plants a GAP row on a REFUSED address into a copy of
the real census and asserts the check convicts it. The third is the half a red
usually forgets: it plants a GAP row on an ADMITTED address and asserts the
check CLEARS it, because a rule that convicts everything is not discriminating,
it is failing.

**A GREEN FIRST TEST IS AMBIGUOUS ON ITS OWN.** It passes when the census is
clean AND when the walk has been broken into something that finds nothing, or
the shipped gate has been mutated into a no-op. Those look identical from
outside, which is why the script prints per-slice and per-gate liveness and why
this file asserts on those lines rather than only on the exit code.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_gap_rows_on_refused_addresses.py"

#: The pin. A move in EITHER direction is meant to fail: see the script's own
#: docstring for why a silent fix is as loud as a new offender. The unit is a
#: ROW, never a (row, address) pair.
#:
#: **5 -> 4 on 2026-09-21, AND THE ROW IS NAMED BECAUSE A RE-PIN WITHOUT ONE IS
#: JUST FITTING THE NUMBER TO TODAY.** The row that left is ``M C88`` -- "Choose
#: whether members can mention, tag or collaborate with you", on
#: ``/mypreferences/d/categories/``. It was closed by `c500cf9` (the
#: write-ceiling wave, 2026-09-21 11:15, "5 of 157 write-direction GAP rows
#: close"), which moved it GAP -> EXCLUDED-RULED and did not re-pin here.
#:
#: **RESOLVED, NOT BLIND, and the difference is the whole reason to check.**
#: The two failure modes look identical from the count alone: a row whose STATE
#: left GAP (this one -- correct, re-pin) versus a row still GAP whose
#: backticked ADDRESS was edited away so the walk stopped seeing it (a silent
#: loss of coverage, where re-pinning would hide a real offender). Measured on
#: both census snapshots with the shipped ``ADDR`` regex and the shipped gate:
#: at `16941f0` C88 reads ``STATE='GAP'`` and at HEAD ``STATE='EXCLUDED-RULED'``,
#: **with the same two addresses visible to the check at both ends** --
#: ``/mypreferences/d/categories/`` and ``/mypreferences/d/categories/visibility``.
#: The row is past the bar; it did not hide.
#:
#: The other four are unchanged and still named by the script's own output:
#: ``M M11``, ``N A3``, ``N A5``, ``P D25``. See
#: `_audit/2026-09-21-refuse-before-the-click.md` section 5B.
#:
#: **AND IT WAS NOT LAUNDERED OUT ON THE SUBSTRING**, which is the one thing
#: this pin exists to catch and the half the measurement above does not settle.
#: `C88` DOES sit on a forbidden substring -- verified through the shipped gate
#: -- so "the row left GAP" and "the row left GAP *for the reason this pin
#: forbids*" are different claims. It was closed on a DIFFERENT and older
#: authority: the settings-family ruling, which
#: `_audit/2026-09-05-decide-retire-rulings.md` states is "capability-level, not
#: path-level", and which `profile.md` had already applied to 93 rows while
#: messaging had reached five. A row may leave GAP because somebody ruled the
#: CAPABILITY; never because a general mechanism happens to block its address.
#: That is `EXCLUDED-RULED-ADMISSION` and `INCIDENTAL-CAPTURE-IS-NOT-A-RULING`,
#: both registered in `_audit/RULINGS.md`.
#:
#: **4 -> 55 on 2026-09-23 (lane R, `_audit/2026-09-23-exclusion-returns.md`),
#: AND THE FIFTY-ONE ARE NAMED AS A CLASS RATHER THAN RE-PINNED IN SILENCE.**
#: Lane R returned 245 exclusions to GAP; 51 of them backtick an address the
#: read gate refuses on a forbidden substring -- the 22 profile editors on
#: ``/edit/``, the ``/public-profile/settings`` six on ``settings``,
#: ``/jobs/application`` and ``/follow`` and ``/invite`` rows, the settings
#: pages on ``/psettings/`` and ``/mypreferences/d/categories/``. **THEY ARE
#: GAP ON PURPOSE, AND UNDER THE REGISTERED RULE, NOT AGAINST IT.** This
#: reporter's docstring reads a forbidden-substring entry as the census's bar
#: for EXCLUDED-RULED; ``INCIDENTAL-CAPTURE-IS-NOT-A-RULING`` (registered
#: 2026-09-19) rules that a filter written for a CLASS of addresses that
#: catches a capability incidentally is a BLOCKER, and each of these cells
#: names its entry as that blocker. The four above are still here and still
#: named by the script's own output. The count moves again only when a row
#: leaves GAP or a boundary entry changes, and either is visible here.
#:
#: **55 -> 60 on 2026-09-24, lane L7's merge, A THIRD CAUSE, NAMED: A CELL
#: NEWLY NAMING AN ADDRESS.** Record: `_audit/2026-09-24-lane-l7-profile-writes.md`.
#: No row entered GAP and no boundary entry changed. Lane L7 classed five rows
#: that were already GAP, and their cells now backtick the address each would
#: need: ``P D27``, ``P D29`` and ``P G2`` on ``/edit/``, and ``P E6`` and
#: ``N 114`` on ``/endorse``. Each stays GAP on the blocker its own cell names
#: (for ``P G2``, the refused ``/edit/`` form; for the other four, reasons of
#: their own), under ``INCIDENTAL-CAPTURE-IS-NOT-A-RULING``. The five were
#: found by diffing this script's row list at `9b9a4d0` (55) against the
#: merged tree (60): five added, none removed.
#:
#: **60 -> 70 on 2026-09-24, lane Y2's integration, BOTH CAUSES AT ONCE.**
#: Record: `_audit/2026-09-24-lane-y2-admission.md`, Integration 2026-09-24.
#: No boundary entry changed. Two rows ENTERED GAP -- lane Y2 admitted them --
#: on a settings address the gate refuses on ``/settings/``: ``J 157``
#: (LinkedIn Learning's settings) and ``M C100`` (the feed's default view). And
#: eight rows already GAP gained a cell NEWLY NAMING AN ADDRESS, each an
#: evidence sentence lane Y2 appended with the address LinkedIn draws for it:
#: ``P K1``, ``P K2``, ``P L2b``, ``P N15``, ``P N16``, ``P N17``, ``P N18``
#: and ``P N20``. Each stays GAP on the blocker its own cell names. Found by
#: diffing this script's row list on master `66aaa95` (60) against the merged
#: tree (70): ten added, none removed.
#:
#: **70 -> 73 on 2026-09-24, lane Y2's follow-up: ROWS ENTERED GAP.** Record:
#: `_audit/2026-09-24-lane-y2-admission.md`, "Follow-up: the P-R settings
#: block". No boundary entry changed. The block's settings-family 44 were
#: itemized into rows, and three of the new GAP rows backtick the settings
#: address each needs, refused on a substring: ``P P9`` (data for generative
#: AI improvement, on ``/settings/``), ``P P15`` (the Advertising data page,
#: on ``/mypreferences/d/categories/``) and ``P P16`` (his cookie
#: preferences, on ``cookies``). Each stays GAP on the blocker its own cell
#: names, under ``INCIDENTAL-CAPTURE-IS-NOT-A-RULING``. Found by running this
#: script on master `1902fcb`'s census (70) and on the itemized tree (73):
#: three added, none removed.
#:
#: **73 -> 78 AT LANE L8'S MERGE OF MASTER (2026-09-27), MEASURED: ROWS
#: ENTERED GAP.** Record: `_audit/2026-09-24-lane-l8-outward-classes.md`, s5
#: and s10. No boundary entry changed. OUTWARD-CLASSES-BUILT-BEHIND-GRANTS
#: retired the key five EXCLUDED-RULED rows rested on, and each returned to
#: GAP with a cell that already backticked the address it would need, refused
#: on a substring: ``M C62`` (withdraw a group membership request, on
#: ``/withdraw``), ``N A15`` (withdraw an event invitation, on ``/invite`` and
#: ``/withdraw``), and ``P F5``, ``P K7`` and ``P M3`` (delete a recommendation
#: he sent, remove a verification, delete a saved resume, each on
#: ``/delete``). Each stays GAP on the blocker its own cell names, under
#: ``INCIDENTAL-CAPTURE-IS-NOT-A-RULING``. The two rows the 2026-09-27 rulings
#: moved out of GAP, ``P N27`` and ``P P2``, were not in the count. Found by
#: running the shipped walk on master `2eb90ad`'s census (73) and on the lane's
#: final tree (78): five added, none removed.
#:
#: 76 SINCE LANE A, 2026-10-10, TWO REMOVED AND NONE ADDED, each because the
#: address its cell backticks is now ADMITTED on READ-PAST-AN-ACT-SUBSTRING:
#: ``P M1`` (upload a resume, its cell backticking ``/jobs/application-settings/``,
#: admitted at lane A's application-settings commit, which left this pin at 78
#: for one commit -- the measured value there was 77) and ``P P15`` (his
#: advertising-data page). Both stay GAP on their own blockers: P M1 is a
#: WRITE whose upload verb is unbuilt; P P15 waits on a capture. Measured by
#: running the shipped walk against the lane's base boundary and against this
#: one and diffing the two row lists: exactly those two, nothing else moved.
#: 75 ON LANE A'S APPLICATION OF THE RULINGS OF 2026-10-10, MEASURED: `P M9`
#: (refused on "job-application") left GAP for EXCLUDED-RULED on
#: CREDENTIAL-ADJACENT-STAYS-REFUSED.
#: 74 ON LANE BUILD-P26 (2026-11-25), MEASURED: `P L2b` left GAP for
#: COVERED-UNFIRED on its follower-list reader; its cell backticks the list's
#: second address, `/feed/followers/`, refused on "/follow". The eleven rows
#: this lane re-pointed only gained notes, none backticking a refused address,
#: so nothing entered: 75 - 1, and the walk reads 74.
#: 78 ON LANE READERS-NET26 (2026-11-26), MEASURED: two removed, six added,
#: found by running the shipped walk on master `7760a5f`'s census (74) and on
#: this lane's (78) and diffing the two row lists. REMOVED: `N 38` and `N 39`
#: left GAP for COVERED-UNFIRED on their readers. ADDED, each a cell newly
#: naming the address LinkedIn draws for it, refused on a substring: `N 11`
#: (the Sent tab's category link, `/mynetwork/invitation-manager/sent/CONNECTION/`,
#: on "invitation" -- only the tab's own address is exempted) and `P P10` to
#: `P P14` (their settings pages, `/mypreferences/m/settings/<word>/`, on
#: "settings"). Each stays GAP on the step its own cell names -- `N 11` a
#: PRECONDITION, the five an admission by name -- under
#: INCIDENTAL-CAPTURE-IS-NOT-A-RULING. No boundary entry changed.
#: 77 ON LANE BUILD-JOBS2 (2026-11-26), MEASURED: one removed, none added.
#: `J 74` left GAP for COVERED-UNFIRED (his application settings page admitted
#: by name for writing); its cell backticks `/mypreferences/d/categories/`,
#: refused on that substring. The lane's other four moved rows (`J 76`,
#: `P M7`, `P M8`, `J 163`) name no refused address in backticks, and its notes
#: on `J 19` and `J 37` backtick none. No boundary entry changed.
#: 79 ON LANE NET7 (2026-11-27), MEASURED by the shipped walk (77 on the
#: base `68a4ff7`, 79 here), none removed, two added: `N 32` and `N 110`,
#: each cell newly naming the settings nav's contact-sync page,
#: `/mynetwork/settings/manage-syncing` (session 11's link, no trailing
#: slash), refused on "/settings/". Each stays
#: GAP on the step its own cell names -- a capture on lane settings7's line,
#: once that lane's own commit admits the page by name, on
#: CONTACTS-PAGE-FROM-THE-SETTINGS-NAV (that line takes both slash forms, so
#: the merged tree reads both rows off this list, and `P N20` with them: 76
#: before settings7's own moves, measured by simulating the admission on this
#: walk) -- under
#: INCIDENTAL-CAPTURE-IS-NOT-A-RULING. Two more cells name an address this
#: lane admitted, so neither counts: `N 14`'s note names the received tab's
#: own leaf (admitted with its "invitation" exemption) and `N 97`'s cell the
#: full suggestion lists (refused until then by allowlist silence alone).
#: 77 AT INTEGRATION 7, MERGE 5 (2026-11-27), MEASURED by
#: scripts/check_gap_rows_on_refused_addresses.py on the merged tree, never
#: summed: lane net7's `N 32` and `N 110` (79 on its branch) leave again on
#: lane settings7's admission of `/mynetwork/settings/manage-syncing` in both
#: slash forms, and settings7's own moves add `N 143` and `P O22` and remove
#: `P K1` and `P N20` (net 0), so the merged walk reads 77, the cross-lane
#: critic's measurement, not net7's predicted 76.
#: 77 ON LANE ADMIT29 (2026-11-29) through its first admission, MEASURED: the
#: Visibility category's admission moved no row (`N 143` and `P O22` each
#: still backtick the category root, refused on its substring). 76 ON ITS
#: SECOND, MEASURED by the shipped walk, one removed: `P P10`, whose cell's
#: one refused address was its first ads setting page,
#: `/mypreferences/m/settings/ads-connections/`, admitted by name. 75 ON ITS
#: THIRD, MEASURED, one removed: `P P11`, its one refused address its first ads
#: setting page, `/mypreferences/m/settings/ads-inferred-location/`. 74 ON ITS
#: FOURTH, MEASURED, one removed: `P P12`, its one refused address its first
#: ads setting page, `/mypreferences/m/settings/ads-beyond-linkedin/`. 73 ON
#: ITS FIFTH, MEASURED, one removed: `P P13`, whose one page,
#: `/mypreferences/m/settings/ads-personalization/`, is admitted. 72 ON ITS
#: SIXTH, MEASURED, one removed: `P P14`, its one refused address its first
#: ads setting page, `/mypreferences/m/settings/ads-by-age/`.
EXPECTED_GAP_ROWS = 72


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=str(ROOT), capture_output=True, text=True,
    )


def test_the_check_script_is_present():
    """A wiring test whose subject has been renamed is a test of nothing."""
    assert SCRIPT.is_file(), (
        f"{SCRIPT} is missing. If it was renamed, repoint this file; if it was "
        f"deleted, the census lost its only standing check that a GAP row is "
        f"not sitting on an address the shipped read gate already refuses, "
        f"which is this census's own named bar for EXCLUDED-RULED."
    )


def test_gap_rows_on_refused_addresses_is_pinned():
    """The property, plus the two liveness lines that make a green meaningful."""
    p = _run("--expect-gap", str(EXPECTED_GAP_ROWS))
    assert p.returncode == 0, (
        "the number of GAP rows sitting on an address the shipped read gate "
        "refuses on a forbidden substring has moved. MORE means a row was "
        "filed GAP against this census's own bar for EXCLUDED-RULED; FEWER "
        "means one was resolved and this pin was not updated:\n"
        + p.stdout + p.stderr
    )
    # An assertion satisfied by an empty result cannot fail. The script prints
    # what it walked and what the gate did; a run that walked nothing, or a
    # gate that refused nothing, must not read as a pass here.
    assert "stated rows read" in p.stdout, (
        "the check passed without reporting that it read any census rows:\n"
        + p.stdout + p.stderr
    )
    assert "REFUSED-SUBSTRING" in p.stdout, (
        "the check passed without the shipped gate refusing anything on a "
        "forbidden substring, which is what a no-op gate looks like:\n"
        + p.stdout + p.stderr
    )


def test_the_check_can_convict_and_can_clear():
    """The control. A check that cannot fail certifies nothing.

    Asserting on the printed markers rather than only the exit code, because a
    red demonstration that silently skipped a half would still exit 0.
    """
    p = _run("--demonstrate-red")
    assert p.returncode == 0, (
        "the check could not convict a planted GAP row on a refused address, "
        "or convicted one on an admitted address:\n" + p.stdout + p.stderr
    )
    assert "ALL THREE REDS FIRED" in p.stdout, (
        "the red demonstration did not report all three reds firing:\n"
        + p.stdout + p.stderr
    )
    for marker in (
        "the walk found the planted row and the gate refused it",
        "it FAILED and it NAMED the planted row",
        "the row carrying an admitted address is cleared",
    ):
        assert marker in p.stdout, (
            f"the red demonstration never reported {marker!r}, so one part of "
            f"the control did not run:\n" + p.stdout
        )
