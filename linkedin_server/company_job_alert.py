"""A job alert for ONE company he names, from that company Page's own jobs -- set and unset, a pair shipped together (census ``J 32``), REFUSING until its capture lands.

Lane deletes33's Round T, T3 (the team lead's ROUND_T note, 2026-11-30): "The
shipped alert tools take a keyword search or one posting's similar jobs, never
a company." This module holds the pair's words, its reads and its receipt
plan; ``writes.py`` holds the two specs and refuses both before any page opens
(``writes.capture_pending_gate``). Nothing here presses, navigates or reads a
page.

## WHY THE PAIR REFUSES, MEASURED ON DISK

* **The company Page's jobs tab is not admitted.** ``readonly.py`` names
  ``/company/<x>/jobs/`` among the Page tabs it deliberately does not admit,
  and no capture holds it. Its alert control -- the one census ``J 32``'s Help
  article (``a554166``) documents -- has never been drawn on any page this
  server holds.
* **The route that could stand in for it is not measured.** A job search
  scoped to one employer (``f_C=<id>``) drew the classic alert switch on live
  session 2 (``tests/fixtures/live2/j107_search_alert.html``), but the classic
  search no longer serves (live session 12's load 3, ``C-SRCH-1``), and an
  employer scope on the AI route is unmeasured
  (``job_search_route.AI_ROUTE_UNMEASURED["company_id"]``).

So each act is SANCTIONED and NOT PERFORMABLE: a call checks that its target
is one numeric company id and loads nothing, opens no browser and issues no
token. Both ship together, so neither can ever exist without its inverse
(the ROUND_T note's round-trip rule: "T3's set and unset ship as a pair").

## WHAT LIFTS IT

The reads below, listed for the live lane (``READY-ROUND-T.md``). Each is
read-only, reduced, by address template, and carries no value. A press is
never a read.
"""
from __future__ import annotations

from typing import Any, Optional

SET: str = "set_company_job_alert"
UNSET: str = "unset_company_job_alert"
ACTIONS: tuple[str, str] = (SET, UNSET)

#: The states the pair names; neither has ever been read on a page.
ALERT_OFF: str = "company_alert_off"
ALERT_ON: str = "company_alert_on"

#: THE SURFACE THE PAIR WOULD ACT ON, by template, never loaded: the company
#: Page's own jobs tab, for the numeric id he names.
INTENDED_SURFACE: str = "https://www.linkedin.com/company/<numeric id>/jobs/"

#: THE READS THAT LIFT IT, in the order they would be taken. Ids are this
#: round's own (``R-T3-<n>``); the capture-queue line is the live lane's.
READS: tuple[str, ...] = (
    # THE D6 ROUTE FIRST, on the team lead's rulings of 2026-11-30: no new
    # admission is sought unless it fails.
    "R-T3-3 (FIRST, the D6 route): capture queue line C-SRCH-5, the AI route's "
    "keyword-less employer search on the admitted /jobs/search-results/ -- "
    "whether the AI route honours an employer scope, and whether it draws its "
    "alert switch ('Get job alerts for this search') on such a search; "
    "read-only, nothing pressed.",
    "R-T3-1 (ONLY IF R-T3-3 FAILS, and then by a separate ruling, not a load): "
    "admission of /company/<numeric id>/jobs/ for reads -- readonly.py refuses "
    "it by name today.",
    "R-T3-2 (only after R-T3-1): that tab, loaded once, read-only, for a company "
    "the orchestrator picks from his own job-search records, with no page load "
    "to pick it and the company kept only in the gitignored key: its landing "
    "(the numeric id is expected to canonicalise to a slug), and its job-alert "
    "control by closed words -- the control's word, its role, and the attribute "
    "its on or off state is drawn in -- counted, drawn closed, nothing pressed.",
    "R-T3-4: his alert manager on the jobs home (/jobs/jam/, admitted), read "
    "as linkedin_job_alerts reads it, before and after the pair's first round "
    "trip: whether an alert set for one company is listed there, and how its "
    "row names the company (a facet key, a word, or nothing).",
)

#: What each act's capture-pending block names as lifting it.
LIFTED_BY: str = (
    "R-T3-3 first: the AI route's employer-scoped search (capture C-SRCH-5, on "
    "the admitted /jobs/search-results/) drawing its own alert switch with the "
    "scope honoured; only if that fails, R-T3-1 and R-T3-2: the company Page's "
    "jobs tab, /company/<numeric id>/jobs/, admitted by a separate ruling and "
    "read once. Then the pair is built on that capture and proven together, "
    "set then unset, in one sitting, read back on his alert manager (R-T3-4)."
)

#: THE RECEIPT, ONCE BUILT, by differential on his alert manager.
RECEIPT_ONCE_BUILT: dict[str, dict[str, str]] = {
    SET: {
        "reads": "his alert manager on the jobs home (/jobs/jam/), before and after the press",
        "present_means": (
            "exactly one alert MORE than before, scoped to the company he named, "
            "is the set's reading; nothing else is"
        ),
        "absent_state": ALERT_OFF,
    },
    UNSET: {
        "reads": "his alert manager on the jobs home (/jobs/jam/), before and after the press",
        "present_means": (
            "the one alert scoped to the company he named, gone and nothing else "
            "changed, is the unset's reading; nothing else is"
        ),
        "absent_state": ALERT_OFF,
    },
}

#: What a call is told happens next, word for word.
WHAT_HAPPENS_NEXT: str = (
    "NOTHING has been done, and nothing can be: NO CONFIRM TOKEN IS ISSUED for "
    "this action, and no page was loaded. Its capture has not landed -- see "
    "lifted_by -- so there is no measured control to press. Until it lands this "
    "server sets and unsets no company job alert; LinkedIn's own company Page "
    "is where an alert can be set by hand."
)


#: Why a company id is refused, by its SHAPE only. The value is never repeated:
#: the commonest wrong value is a company's NAME, and a company named after a
#: person makes that a person's name.
BAD_COMPANY_ID: str = (
    "a company is named by its numeric LinkedIn company id -- 4 to 20 digits, "
    "as linkedin_followed_companies returns it -- and the value given is not "
    "one. It is not repeated here."
)


def checked_company_id(value: Any) -> tuple[Optional[str], str]:
    """``(digits, "")`` for one numeric company id, else ``(None, why)``. PURE.

    ASCII digits only, 4 to 20 of them -- the shape the Page-root follow's own
    write door admits -- so a full-width or superscript digit is refused too."""
    raw = value.strip() if isinstance(value, str) else ""
    if not (raw.isascii() and raw.isdigit() and 4 <= len(raw) <= 20):
        return (None, BAD_COMPANY_ID)
    return (raw, "")


def pending_block(spec: Any, lifted_by: str) -> dict[str, Any]:
    """The pair's refusal, as a block that LOADS NOTHING. PURE.

    The shape the deletes' block has (``writes.capture_pending_gate``), with
    this pair's own receipt plan and words; nothing about a delete."""
    return {
        "action": spec.action,
        "what": spec.summary,
        "refused": "capture_pending",
        "lifted_by": lifted_by,
        "where": {
            "url": (
                "UNMEASURED -- this act's capture has not landed, so it cannot "
                "name the page it would act on. Intended: " + INTENDED_SURFACE
            ),
        },
        "receipt_once_built": dict(RECEIPT_ONCE_BUILT[spec.action]),
        "reads_that_lift_it": list(READS),
        "reversibility": spec.reversibility,
        "reversible_by": spec.reversible_by,
        "pages_loaded": 0,
        "to_confirm": None,
        "performed": False,
        "what_happens_next": WHAT_HAPPENS_NEXT,
    }
