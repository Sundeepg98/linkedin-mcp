"""The READ-direction GAP rows of `profile.md` and `network.md`, by REMAINING COST.

WHY THIS EXISTS, AND WHY IT IS NOT THE MESSAGING TRIAGE AGAIN.
`scripts/triage_messaging_gap_rows.py` splits a slice by DIRECTION and by
BLOCKER. Both of those are columns somebody else wrote; that script joins and
does not judge, which is why it can refuse on an unjoined row and stop. This
one answers a different question -- **what is the remaining cost of each read
row** -- and the answer is a JUDGEMENT, taken row by row in
`_audit/2026-09-21-the-read-triage.md` and written down here so it can be
checked against the census instead of quoted from prose.

A verdict in a document is a number nobody can re-derive. A verdict in a table
whose KEY SET is re-computed from the shipped census on every run goes RED the
moment the census moves underneath it -- a row leaving GAP, a row entering it,
a direction cell edited from W to R. That tripwire is the whole point of the
file; the tally is a by-product.

## THE CLOSED ALPHABET, AND WHY EACH VERDICT NAMES A COST AND NOT A FEELING

    BUILDABLE      a shipped @mcp.tool() already reaches the payload, or a
                   reader over an ALREADY-ADMITTED address would. No boundary
                   edit, no ruling, no press.
    ADDRESS        the surface exists and nothing admits it. Sub-labelled
                   REFUSED (a forbidden substring names it, which fires BEFORE
                   the allowlist and therefore needs a pattern AND an
                   exemption) or ABSENT (no pattern names it; nothing refuses
                   it either). Those are different costs and the census has
                   repeatedly recorded one as the other.
    RULING         somebody has to decide something first. The decision is
                   named in the deliverable, never the row.
    PRESS          behind a control this package does not sanction clicking --
                   off `press.SANCTIONED_SHAPES`, or a submit/navigate that
                   `_audit/2026-09-19-the-disclosing-press-ruling.md` refuses
                   outright.
    SERVED         the payload is reachable today. The row's recorded reason is
                   stale. **NO STATE IS MOVED BY THIS FILE OR BY THE DOCUMENT
                   THAT QUOTES IT** -- a state move needs a fire or a ruling,
                   and this script has neither.
    RETURNED       returned from EXCLUDED-RULED by lane R on 2026-09-23, and
                   its OWN CLASS rather than a cost read here: the row's cell
                   names its blocker after the marker
                   ``RETURNED TO GAP ... BY LANE R ... BLOCKER, NAMED:`` and
                   its address is measured in ``read-addresses.tsv``. CONTROL
                   9 refuses the verdict on a row whose cell lacks the marker,
                   so it cannot be typed onto an arbitrary row.

**THE VERDICT IS THE BINDING GATE, NOT EVERY GATE.** Several rows carry two:
`P C8` needed a press AND a transport this package did not have on the triage
day. The verdict names the EARLIEST one, because that is the one a wave would
hit first, and the row's line says so. (The transport was built on 2026-09-24,
lane D, and the row is now held on the press alone -- see DECIDED_SINCE_TRIAGE.)

## WHAT IT IMPORTS RATHER THAN REIMPLEMENTS

`count_census_states` for the parse, `enumerate_gap_rows` for the counter
control, `reader_closable_blockers.direction_of` for the R/W column -- which is
VALUE-based because a positional reader read a Help Center reference as a
direction. Four waves on 2026-09-05 wrote a second copy of a shipped instrument
and three of the copies had a bug. The standing rule is to import.

## IT SWEEPS NO CORPUS, AND CONTROL 6 PROVES IT

`_audit/INDEX.md` is a DERIVED view of `_audit/`, and three sweeping
instruments have already needed an explicit exclusion for it (INSTRUMENTS.md
45.9) because a derived view of a corpus must not be an input to the
instruments that measure that corpus. This script reads the TWO census slices
of its `SCOPE` (`profile.md`, `network.md`), taken from
`count_census_states.SLICES`, and nothing else. Control 6 prints the
census files the module opens and refuses if any of them is an index file, so
the exclusion is a measured property rather than a promise: if a future edit
points this file at `_audit/` it goes red rather than quiet.

USAGE

    python scripts/triage_read_gap_rows.py
    python scripts/triage_read_gap_rows.py --verdict BUILDABLE
    python scripts/triage_read_gap_rows.py --plant drop-a-row
    python scripts/triage_read_gap_rows.py --plant bad-verdict
    python scripts/triage_read_gap_rows.py --plant stale-annotation
    python scripts/triage_read_gap_rows.py --plant undecided-annotation

`--plant` is how this file is SHOWN FAILING. An instrument that has only ever
been seen passing certifies nothing, and a triage table is exactly the shape
that passes forever by accident.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import count_census_states as ccs  # noqa: E402
import enumerate_gap_rows as egr  # noqa: E402
import reader_closable_blockers as rcb  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]

#: The two slices this triage covers. `messaging-and-content.md` was triaged by
#: `_audit/2026-09-20-the-messaging-gap.md` and `jobs.md` carries no per-row
#: direction column at all, so neither is in scope here and neither is silently
#: folded in.
SCOPE = ("P", "N")

#: The closed verdict alphabet. Control 4 refuses anything off it.
VERDICTS = ("BUILDABLE", "ADDRESS", "RULING", "PRESS", "SERVED", "RETURNED")

#: The census's convention for a row lane R returned (see RETURNED above);
#: the same marker ``triage_messaging_gap_rows.RETURNED_MARKER`` reads.
RETURNED_MARKER = re.compile(
    r"\*\*RETURNED TO GAP\b[^*]*\bBY LANE R\b.*?BLOCKER, NAMED:", re.S)

#: row key -> (verdict, sub-label or '', the binding gate in one line).
#: Taken row by row in `_audit/2026-09-21-the-read-triage.md`, which carries the
#: evidence for every line. No identifier of any person, employer, campus or
#: profile appears here or there: every address is written with a placeholder.
TRIAGE: dict[str, tuple[str, str, str]] = {
    # ---- profile.md ----
    "P A25": ("PRESS", "", "entry control declares neither aria-expanded nor "
                          "aria-haspopup, so it is OFF press.SANCTIONED_SHAPES; "
                          "the overlay address is unadmitted as well"),
    "P C8": ("RULING", "", "blocked on TRANSPORT: in ATTACH mode the package "
                           "never creates a context and accept_downloads is a "
                           "context-creation option"),
    "P D25": ("ADDRESS", "ABSENT", "the add-section anchors measure "
                                   "is_read_url False with zero forbidden "
                                   "tokens; the operator must name the address"),
    "P D28": ("PRESS", "", "measured distinct_langs 1, and the measuring "
                           "document states it pressed nothing and does not "
                           "prove a pressable control exists"),
    "P F1": ("ADDRESS", "ABSENT", "the /in/me/details/ admission is restricted "
                                  "to experience, education and skills; "
                                  "recommendations.py ships and is UNWIRED"),
    "P H11": ("ADDRESS", "ABSENT", "the services detail address is unadmitted; "
                                   "the phrase is in an EXCLUSION set on the "
                                   "topcard path, discarded before parsing"),
    # `P J4` (the #Hiring state, PRESS) LEFT GAP 2026-10-10: EXCLUDED-RULED on
    # OUTSIDE-THE-PRODUCT-PURPOSE (lane K, `_audit/2026-09-28-lane-k-ledger.md`
    # s12), so its line goes, as a line whose row left GAP must.
    "P K8": ("SERVED", "", "measured live at allowlist +0 on an instrument "
                           "shown able to disagree with itself: no such badge "
                           "is drawn on this account"),
    # "P L1" LEFT 2026-10-10: lane B1 built its reader over the tracked skeleton
    # of session 1's capture (COVERED-UNFIRED), so its line goes, as a line
    # whose row left GAP must.
    # "P L2b" LEFT 2026-11-25: lane build-p26 merged lane B1's child reader of
    # his follower list over the tracked skeleton of session 2's capture
    # (COVERED-UNFIRED), so its line goes, as a line whose row left GAP must.
    "P L4": ("ADDRESS", "ABSENT", "the newsletter analytics address is named "
                                  "in readonly.py among those NOT admitted"),
    # "P L7" LEFT 2026-11-29 (lane bank15): MEASURED-ABSENT on the orchestrator's
    # CREATOR-IDEAS-MEASURED-ON-TWO-SURFACES, its feature drawn on neither surface
    # measured; its line goes, as a line whose row left GAP must.
    # "P L8" LEFT 2026-10-10: lane B1 built its reader over the tracked skeleton
    # of session 1's capture of /dashboard/ (COVERED-UNFIRED); its line goes.
    "P M12": ("ADDRESS", "REFUSED", "the application-settings address carries "
                                    "the FIRST entry on the forbidden tuple; "
                                    "reopening it is the operator's"),
    # "P O3" LEFT 2026-09-24: proven live by the live lane (the view switch and
    # the decided reveal with its reader), so it is no longer a read GAP row.
    "P O23":("RULING", "", "measurable only by firing a profile write and "
                            "observing another account; writes_enabled is "
                            "False"),
    # Admitted at GAP 2026-09-24 by lane Y2 and triaged in the same pass; the
    # evidence is each row's own line and _audit/_census/read-addresses.tsv,
    # recorded in _audit/2026-09-24-lane-y2-admission.md.
    "P S1": ("ADDRESS", "ABSENT", "the featured detail page is drawn and no "
                                  "pattern names it, while its sibling "
                                  "details pages are read"),
    "P S3": ("ADDRESS", "ABSENT", "the skill-insights page is linked from "
                                  "every skill card and no pattern names it"),
    # Itemized 2026-09-24 from the P-R settings block (lane Y2, the follow-up
    # order); each row's address, or its absence, is in
    # _audit/_census/read-addresses.tsv. RULING, not ADDRESS, for both: the
    # EARLIEST gate is the operator naming the page, because the settings
    # ruling admits a settings page only by name; the boundary is the second.
    "P P3": ("RULING", "", "the operator names the page first: the settings "
                           "ruling admits a settings page only by name, and "
                           "no committed source spells this one; the archive "
                           "then needs the download transport "
                           "D4-NO-OWN-BROWSER-CONTEXT names for P C8"),
    # "P P15" LEFT 2026-11-26: lane readers-net26 built its reader over live
    # session 11's capture of its page (COVERED-UNFIRED), so its line goes,
    # as a line whose row left GAP must.
    # P S5 LEFT 2026-09-28 (lane S's offline frontier) -- see LEFT THE
    # READ-GAP SET below.
    # ---- network.md ----
    # N 30, N 31, N 65 AND N 103 ENTERED 2026-09-28 (lane L5, the
    # orchestrator's call of 12:32): EXCLUDED-RULED on R4 until
    # NAMED-PROFILE-READ-BEHIND-A-GRANT narrowed it, each blocker named in
    # its own cell. Not RETURNED: that class is lane R's, and its marker says
    # so. Each carries the cost its cell measured.
    # N 30 AND N 31 LEFT THE SAME DAY (lane S, the orchestrator's order of
    # 15:10) -- see LEFT THE READ-GAP SET below.
    "N 65": ("RULING", "", "the Interests section is on another member's "
                           "profile, R4's refusal until 2026-09-28"),
    "N 103": ("RULING", "", "the similar-profiles rail is on another "
                            "member's profile, R4's refusal until 2026-09-28"),
    # N 61 LEFT 2026-11-28 (lane census-calls28): MEASURED-ABSENT on
    # N61-FOLLOWED-HASHTAGS-MEASURED-ABSENT -- see LEFT THE READ-GAP SET below.
    "N 76": ("PRESS", "", "named by the disclosing-press ruling as a consumer; "
                          "nothing has pressed the control and no tool builds "
                          "a personal follow link"),
    # N 79 LEFT 2026-09-27: lane S's names adoption -- the people search
    # returns WHO as people records (COVERED-UNFIRED); see the note below.
    # N 80 LEFT 2026-10-10 (lane B2): discharged under D6-CAPABILITY-OVER-
    # AFFORDANCE, COVERED-PROVEN on the people search's live proofs (N 79,
    # N 194); _audit/2026-10-10-lane-b2-network-build.md section 3.
    # N 81 LEFT 2026-09-28 (lane S, the orchestrator's call of 17:02) -- see
    # LEFT THE READ-GAP SET below.
    # N 82 LEFT 2026-11-27 (lane net7): the actively-hiring facet, see LEFT
    # THE READ-GAP SET below.
    # N 84, N 85 and N 87 LEFT 2026-09-24: lane S built their facet readers
    # (COVERED-UNFIRED), and the WHO rule keeps them there -- each is a FILTER.
    # N 86 LEFT 2026-11-27 (lane net7): the followers-of facet, see LEFT THE
    # READ-GAP SET below.
    # N 88 LEFT 2026-11-27 (lane net7): the school facet, see LEFT THE
    # READ-GAP SET below.
    # N 89 LEFT 2026-11-27 (lane net7): the industry facet, see LEFT THE
    # READ-GAP SET below.
    "N 90": ("BUILDABLE", "", "served by the shipped people-search tool's "
                              "filter vocabulary"),
    "N 91": ("BUILDABLE", "", "served by the shipped people-search tool's "
                              "filter vocabulary"),
    "N 92": ("BUILDABLE", "", "served by the shipped people-search tool's "
                              "filter vocabulary"),
    # N 93 LEFT 2026-11-27 (lane net7's round 2): MEASURED-ABSENT on
    # KEYWORD-FIELDS-MEASURED-ABSENT -- see LEFT THE READ-GAP SET below.
    # N 94 LEFT 2026-09-24: lane S composes several locations into one
    # search from the tool's arguments (COVERED-UNFIRED, a FILTER row).
    # N 95 LEFT 2026-11-26: lane build-net2 built its read on
    # SEARCH-BOX-TYPEAHEAD-DISCLOSURE over live session 11's capture of the
    # box open (COVERED-UNFIRED), so its line goes, as a line whose row left
    # GAP must.
    "N 99": ("RULING", "", "the school root is admitted and the alumni tab is "
                           "refused by the member-roster cause; overturning "
                           "that is a decision"),
    "N 100": ("RULING", "", "same tab, same cause, same decision"),
    # "N 102" LEFT 2026-11-26 (integration 3): the orchestrator's ruling
    # N-102-MOVES-WITH-J-108 of 2026-11-25 moved it with its sibling `J 108`
    # to COVERED-UNFIRED on linkedin_company_people_insights, so its line
    # goes, as a line whose row left GAP must.
    # `N 104` LEFT THE READ-GAP SET 2026-11-29 (lane build30): COVERED-UNFIRED
    # on linkedin_search_companies, over live session 2's capture of the
    # companies search, so its line goes, as a line whose row left GAP must --
    # and its DECIDED_SINCE_TRIAGE entry with it.
    # N 133 LEFT 2026-10-10 (lane B2): discharged under D6, COVERED-PROVEN on
    # N 134's live view-switch fire, which filtered his viewer data and
    # restored it; _audit/2026-10-10-lane-b2-network-build.md section 4.
    # "N 134" LEFT 2026-09-24: proven live by the live lane's view switch, so
    # it is no longer a read GAP row.
    # N 161 LEFT 2026-10-10 (lane B2, its TRIAGE entry): the groups search's
    # reader and tool were built over session 2's capture
    # (search_vertical_results, linkedin_search_groups) and the row is
    # COVERED-UNFIRED; _audit/2026-10-10-lane-b2-network-build.md.
    # N 172 LEFT 2026-09-27 with N 79: the connections of a member named by
    # token, returned as people records (COVERED-UNFIRED).
    # N 57, N 162, N 175 AND N 180 ENTERED 2026-11-29 (lane rejudge29), each
    # from COVERED-CANNOT-DELIVER on the orchestrator's rulings of 2026-11-28
    # (NAMES-AT-RUNTIME-REACHES-NEWSLETTER-TITLES for the three titles rows,
    # BUILDABLE-ROUTE-IS-GAP-NOT-CANNOT-DELIVER for N 175), with the evidence
    # in each cell and _audit/2026-11-29-rejudge29.md section 2. Not RETURNED:
    # that class is lane R's, and its marker says so.
    # `N 57` LEFT THE READ-GAP SET 2026-11-29 (lane build32): COVERED-UNFIRED
    # on linkedin_newsletter_titles, over the tracked copy of the 2026-09-20
    # raw its cell names, so its line goes, as a line whose row left GAP must.
    # `N 162` LEFT THE READ-GAP SET 2026-11-29 (lane build32): COVERED-UNFIRED
    # on linkedin_suggested_groups, over the tracked copy of session 15's
    # capture, so its line goes, as a line whose row left GAP must.
    # `N 175` LEFT THE READ-GAP SET 2026-11-29 (lane build32): COVERED-UNFIRED
    # on linkedin_group_page's member view, over the three tracked group
    # captures, so its line goes, as a line whose row left GAP must.
    # `N 180` LEFT THE READ-GAP SET 2026-11-29 (lane build32): COVERED-UNFIRED
    # on linkedin_recommended_events, over the tracked copy of the 2026-09-20
    # capture, so its line goes, as a line whose row left GAP must.
    # `N 180` ENTERED THE READ-GAP SET AGAIN 2026-11-30 (lane bank18): its first
    # fire, live session 18, read no section of the 2026-09-20 card classes, and
    # the row went back to GAP by its queue line's own rule
    # (_audit/2026-11-30-bank18.md section 4). Not RETURNED: that class is lane R's.
    "N 180": ("BUILDABLE", "", "the events home's recommendation sections "
                              "re-keyed red first on a fresh capture of it"),
    "N 174": ("RULING", "", "the surface is unobservable until a pending "
                            "request exists, and creating one is a WRITE at a "
                            "real group"),
    # N 177 LEFT 2026-10-10 (lane B5) -- see LEFT THE READ-GAP SET below.
    "N 178": ("RULING", "", "needs another member's profile, the boundary's "
                            "sharpest refusal"),
    # N 179 LEFT 2026-10-10 (lane B2, its TRIAGE entry): the events search's
    # reader and tool were built over session 3's capture
    # (search_vertical_results, linkedin_search_events) and the row is
    # COVERED-UNFIRED; _audit/2026-10-10-lane-b2-network-build.md.
    "N 184": ("ADDRESS", "ABSENT", "the events family admits the root only -- "
                                   "one segment narrower than the groups "
                                   "family, which admits the id"),
    # N 194 LEFT 2026-09-27 with N 79: a hashtag is a keyword, and the people
    # it finds come back as people records (COVERED-UNFIRED).
    "N A3": ("ADDRESS", "REFUSED", "carries /follow, which fires before the "
                                   "allowlist, so it needs a pattern AND an "
                                   "exemption; and admin rights are unmeasured"),
    "N A5": ("ADDRESS", "REFUSED", "carries /invite, same double cost, same "
                                   "unmeasured precondition"),
    # N 195 LEFT 2026-09-28 (lane S's offline frontier) -- see LEFT THE
    # READ-GAP SET below. It had stayed BUILDABLE under
    # WHO-WHICH-COUNTS-ARE-NOT-DELIVERY (2026-09-24): the page names no member.
    # N 197 LEFT 2026-10-10 (lane B5) -- see LEFT THE READ-GAP SET below.
    # N 199 LEFT 2026-11-27 (lane net7): his Premium networking matches as
    # people records -- see LEFT THE READ-GAP SET below.
    # ---- RETURNED by lane R, 2026-09-23 (its own class; see VERDICTS) ----
    # N 9 LEFT 2026-11-26: lane readers-net26 built its reader over live
    # session 11's capture of its page (COVERED-UNFIRED), so its line goes,
    # as a line whose row left GAP must.
    "N 11": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    # N 13 LEFT 2026-11-26: lane readers-net26 built its reader over live
    # session 11's capture of its page (COVERED-UNFIRED), so its line goes,
    # as a line whose row left GAP must.
    "N 14": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    "N 19": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    "N 22": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    "N 24": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    # N 25 AND N 26 LEFT 2026-09-28 (lane S, the orchestrator's call of
    # 17:46) -- see LEFT THE READ-GAP SET below. N 26b, split from N 26 the
    # same day, ENTERED:
    # N 26b LEFT 2026-11-27 (lane net7): the school and industry facets
    # beside the degree filter, see LEFT THE READ-GAP SET below.
    # N 27 LEFT 2026-11-27 (lane net7's round 2): MEASURED-ABSENT on
    # CONNECTIONS-CONTROLS-MEASURED-ABSENT -- see LEFT THE READ-GAP SET below.
    "N 28": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    "N 32": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    # N 38 LEFT 2026-11-26: lane readers-net26 built its reader over live
    # session 11's capture of its page (COVERED-UNFIRED), so its line goes,
    # as a line whose row left GAP must.
    # N 39 LEFT 2026-11-26: lane readers-net26 built its reader over live
    # session 11's capture of its page (COVERED-UNFIRED), so its line goes,
    # as a line whose row left GAP must.
    "N 97": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    "N 143": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    # N 165 LEFT 2026-10-10 (lane B5) -- see LEFT THE READ-GAP SET below.
    "N 188": ("RETURNED", "", "returned by lane R 2026-09-23; a member roster, admitted as a bounded read by MEMBER-ROSTERS-AS-BOUNDED-READS -- needs an admission and a reader; blocker named in its cell"),
    "N 189": ("RETURNED", "", "returned by lane R 2026-09-23; a member roster, admitted as a bounded read by MEMBER-ROSTERS-AS-BOUNDED-READS -- needs an admission and a reader; blocker named in its cell"),
    # `P K1` LEFT THE READ-GAP SET 2026-11-27 (lane settings7): COVERED-UNFIRED
    # on linkedin_my_verifications over live session 12's capture of his
    # Verifications page, so its line goes, as a line whose row left GAP must.
    # `P M2` LEFT THE READ-GAP SET 2026-11-26 (lane readers-jobs26):
    # COVERED-UNFIRED on linkedin_application_settings over session 11's
    # capture of his application settings page.
    # `P M4` LEFT THE READ-GAP SET 2026-11-28 (lane build28): COVERED-UNFIRED
    # on linkedin_download_resume over live session 12's capture of the resume
    # card's open menu, so its line goes, as a line whose row left GAP must --
    # see LEFT THE READ-GAP SET below.
    "P M5": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    "P N9": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    # `P N13` LEFT GAP 2026-10-10: EXCLUDED-RULED on SIGN-IN-CHALLENGES-ARE-HIS
    # (lane K, `_audit/2026-09-28-lane-k-ledger.md` s12).
    # `P N22` LEFT THE READ-GAP SET 2026-11-27 (lane settings7): split under
    # COMPOUND-ROW-SPLITS-ONLY-ON-STATE (the orchestrator's answer to
    # Q-P-N22-SPLITS), its subscription half COVERED-UNFIRED on
    # linkedin_my_premium_account. Its payments half ENTERED as `P N32`:
    "P N32": ("ADDRESS", "ABSENT", "split from P N22 2026-11-27: its page is the static "
                                  "/manage/purchases-payments/purchases/, drawn, refused by "
                                  "allowlist silence; next step its admission by name"),
    "P O22": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
    "P D26": ("RETURNED", "", "returned by lane R 2026-09-23 from EXCLUDED-RULED; its blocker is named in its own cell and its address is measured in read-addresses.tsv"),
}

#: LEFT GAP SINCE THE 2026-09-21 TRIAGE, measured 2026-09-23 with
#: census_completion.walk():
#:
#:     N 33   COVERED-CANNOT-DELIVER   (its triage verdict was BUILDABLE)
#:     N 53   COVERED-PROVEN           (was SERVED)
#:     N 54   COVERED-CANNOT-DELIVER   (was BUILDABLE)
#:     N 83   COVERED-PROVEN           (was BUILDABLE)
#:     N 175  COVERED-CANNOT-DELIVER   (was BUILDABLE) -- RE-ENTERED 2026-11-29
#:            (lane rejudge29) at BUILDABLE; see its TRIAGE line. N 33 moved on
#:            the same day to COVERED-UNFIRED, still not a read-GAP row.
#:
#: and on 2026-09-24, lane D, under D6-CAPABILITY-OVER-AFFORDANCE:
#:
#:     N 132  COVERED-UNFIRED          (was RULING -- the D6 question itself)
#:
#: They were removed rather than kept because CONTROL 4 refuses a verdict for
#: a row that is not a read-GAP row, and that refusal is the tripwire this
#: file exists to carry.
#:
#: LEFT THE READ-GAP SET 2026-09-24, on rulings batch 3 (lane R at its merge):
#:
#:     N 171  EXCLUDED-RULED as NOT-AN-ACT  (was RULING) -- D5-PASSIVE-COST-IS-NOT-A-ROW
#:     N 183  still GAP, direction W        (was RULING) -- the same ruling
#:            names it a setting, so it is a write row admitted by name
#:
#: LEFT THE READ-GAP SET 2026-09-27, on lane S's names adoption: the people
#: search returns WHO as people records when its caller passes include_names
#: (people_results.read_result_people, NAMES-AT-RUNTIME and the six
#: PEOPLE-DATA-MITIGATIONS), built over the one captured results page and
#: never fired. Their DECIDED_SINCE_TRIAGE entries left with them, since
#: CONTROL 4 refuses an entry for a row that is not a read-GAP row:
#:
#:     N 79   COVERED-UNFIRED  (was RULING) -- search for a person by keyword
#:     N 172  COVERED-UNFIRED  (was RULING) -- a member's connections
#:     N 194  COVERED-UNFIRED  (was RULING) -- the people a hashtag search finds
#:
#: LEFT THE READ-GAP SET 2026-09-28, on lane S's offline frontier: each built
#: offline over a capture and never fired.
#:
#:     P S5   COVERED-UNFIRED  (was BUILDABLE) -- the two engagement cards, read
#:            by dom.read_search_appearances, the employer kept in the page
#:     N 195  COVERED-UNFIRED  (was BUILDABLE) -- recruiter insights, the
#:            viewers as people records (recruiter_views.read_recruiter_views)
#:
#: LEFT THE READ-GAP SET 2026-11-27, on lane net7's reader: built offline over
#: live session 12's capture of the page and never fired.
#:
#:     N 199  COVERED-UNFIRED  (was ADDRESS) -- his Premium networking matches,
#:            each a people record beside a job id (premium_matches.read_matches)
#:
#: LEFT THE READ-GAP SET 2026-11-27, on lane net7's round 2 (the orchestrator's
#: rulings of 13:25): two readings retired.
#:
#:     N 93   MEASURED-ABSENT  (was BUILDABLE) -- the open panel draws no
#:            keyword field (KEYWORD-FIELDS-MEASURED-ABSENT)
#:     N 27   MEASURED-ABSENT  (was RETURNED) -- no Talks-about filter on three
#:            surfaces (CONNECTIONS-CONTROLS-MEASURED-ABSENT)
#:
#: LEFT THE READ-GAP SET 2026-11-27, on lane net7's build (wave 7): four
#: people-search facets, each a section live session 12's open All-filters
#: panel draws, sent as the address LinkedIn writes for it; never fired.
#:
#:     N 82   COVERED-UNFIRED  (was BUILDABLE) -- activelyHiring, the JSON
#:            string LinkedIn writes
#:     N 86   COVERED-UNFIRED  (was BUILDABLE) -- followerOf, one member token
#:     N 88   COVERED-UNFIRED  (was BUILDABLE) -- schoolFilter
#:     N 89   COVERED-UNFIRED  (was BUILDABLE) -- industry
#:     N 26b  COVERED-UNFIRED  (was BUILDABLE) -- the school and industry
#:            facets beside network F
#:
#: LEFT THE READ-GAP SET 2026-09-28, on the orchestrator's order of 15:10
#: (lane S): each the people search a first-degree profile's topcard links
#: to, composed from the tool's arguments and never fired.
#:
#:     N 30   COVERED-UNFIRED  (was SERVED) -- a connection's own connections,
#:            by D6 on the orchestrator's ruling, as N 4's was
#:     N 31   COVERED-UNFIRED  (was BUILDABLE) -- the shared connections: the
#:            people search gained LinkedIn's network facet beside connectionOf
#:
#: LEFT THE READ-GAP SET 2026-09-28, on the orchestrator's call of 17:02
#: (lane S): the same facet alone, as the connections page writes it.
#:
#:     N 81   COVERED-UNFIRED  (was BUILDABLE) -- a people search filtered by
#:            degree: network alone, F or S, no member
#:
#: LEFT THE READ-GAP SET 2026-09-28, on the orchestrator's call of 17:46
#: (lane S): by D6, the degree filter delivering what the connections page's
#: refused query variants would have.
#:
#:     N 25   COVERED-UNFIRED  (was RETURNED) -- a name search of his first
#:            degree: network F beside a keyword
#:     N 26   COVERED-UNFIRED  (was RETURNED) -- its location and company
#:            halves; school and industry split to N 26b, which ENTERED GAP
#:
#: LEFT THE READ-GAP SET 2026-10-10, on lane B5's groups build: built offline
#: over the live lane's skeletons and never fired. N 177's DECIDED_SINCE_TRIAGE
#: entry left with it, since CONTROL 4 refuses an entry for a row that is not
#: a read-GAP row.
#:
#:     N 165  COVERED-UNFIRED  (was RETURNED) -- one page of a group's member
#:            list as people records (group_roster.read_group_members)
#:     N 177  COVERED-UNFIRED  (was RULING) -- the same read: each member's
#:            degree as LinkedIn draws it; he knows the 1st-degree ones
#:     N 197  COVERED-UNFIRED  (was PRESS) -- the group's link, composed from
#:            the caller's id and returned by linkedin_group_page when the
#:            landing is that group (CALLER-COMPOSITION-UNDER-D6)
#:
#: LEFT THE READ-GAP SET 2026-11-28, on lane census-calls28 (the orchestrator's
#: ruling N61-FOLLOWED-HASHTAGS-MEASURED-ABSENT): one reading retired. Its
#: MEASURED_PAST_BY_BUCKET3 entry left with it, since that table's keys must
#: stay TRIAGE keys.
#:
#:     N 61   MEASURED-ABSENT  (was ADDRESS) -- the network manager's nav draws
#:            no followed-hashtags entry, and a hashtag's results draw no
#:            follow control and no hashtag feed
#:
#: LEFT THE READ-GAP SET 2026-11-28, on lane build28's download (the
#: orchestrator's ruling RESUME-MENU-DOWNLOAD-SANCTIONED): built offline over
#: live session 12's capture of the resume card's open menu and never fired.
#:
#:     P M4   COVERED-UNFIRED  (was RETURNED) -- one stored resume he names,
#:            downloaded through its own card's Download item by the C8
#:            transport (resume_files.download_resume)

#: THREE SINCE 2026-11-28: `N 61` left the read-GAP set (MEASURED-ABSENT, lane
#: census-calls28), and its entry left with it, as a TRIAGE key must.
#: These four 2026-09-21 verdicts were measured past by the bucket-3 address
#: table (`_audit/_census/read-addresses.tsv`, audit
#: `_audit/2026-09-23-bucket3-addresses.md`, whose CORRECTS line names exactly
#: these four); this triage's closed alphabet has no class for MEASURE or
#: NEEDS-SESSION, so the verdict letters are kept as that day's reading and
#: the table that measured past them is named instead of being overwritten.
MEASURED_PAST_BY_BUCKET3: dict[str, str] = {
    "P F1": "the section sits on the ADMITTED /in/me/; bucket-3 gate MEASURE "
            "(render unmeasured), not ADDRESS/ABSENT",
    "P H11": "the section sits on the ADMITTED /in/me/; bucket-3 gate "
             "MEASURE (render unmeasured), not ADDRESS/ABSENT",
    "P L4": "waits on a LIVE READ of which address serves newsletter "
            "analytics (bucket-3 NEEDS-SESSION), not on a refused address "
            "anybody has seen served",
    # FOUR SINCE 2026-11-29: `P N32`'s ADDRESS verdict (2026-11-27) is measured
    # past the same way. Lane admit29 admitted its static purchases address
    # by name, on P-N22-SPLITS, and bucket 3 now reads it ADMITTED.
    "P N32": "its static /manage/purchases-payments/purchases/ is ADMITTED by "
             "name since 2026-11-29 (lane admit29); bucket-3 gate MEASURE "
             "(never loaded), not ADDRESS/ABSENT",
}

#: RULING verdicts whose decision a REGISTERED ruling has since made -- the
#: calls registered on master 4a57b75, 2026-09-23. A RULING verdict says
#: "somebody has to decide something first", and for these four somebody has;
#: kept as that day's reading, like the four above, with the ruling named
#: instead of the verdict overwritten. The bucket-3 table re-gated each row
#: READER the same evening (`_audit/2026-09-23-census-cleanup.md` section 12).
#: CONTROL 8 refuses an entry whose row does not carry RULING: a decision can
#: only have been made for a row that was waiting on one.
DECIDED_SINCE_TRIAGE: dict[str, str] = {
    # N 79, N 172 AND N 194 LEFT 2026-09-27 (lane S's names adoption): the
    # name-returning reader their three entries here waited on was built,
    # and each row is COVERED-UNFIRED -- see LEFT THE READ-GAP SET above.
    # ---- decided by the calls registered at master 9c219c8 and 001f70b,
    # annotated by lane R at its merge (2026-09-24), ruling by ruling ----
    "N 99": "D3-UNREGISTERED-REFUSAL-IS-NOT-A-RULING and "
            "MEMBER-ROSTERS-AS-BOUNDED-READS: the alumni tab is a roster he "
            "can open; GAP, blocked on an admission and a reader -- the "
            "admission made in lane S's follow-up (2026-09-24, bucket-3 gate "
            "MEASURE), so a capture and a reader remain",
    "N 100": "MEMBER-ROSTERS-AS-BOUNDED-READS: the same school People tab; "
             "an admission and a reader -- admitted in lane S's follow-up "
             "(2026-09-24); finding alumni is WHO, a doctrine question since "
             "answered by NAMES-AT-RUNTIME, so it now waits on a "
             "name-returning reader held to PEOPLE-DATA-MITIGATIONS on lane "
             "G's people-record foundation, and a capture; bucket-3 gate "
             "MEASURE (the foundation landed 2026-09-27; the cell names the capture it waits on)",
    # "N 102" LEFT 2026-11-26 (integration 3), with its TRIAGE entry: moved
    # with `J 108` to COVERED-UNFIRED by N-102-MOVES-WITH-J-108.
    # "N 104" LEFT 2026-11-29 (lane build30), with its TRIAGE entry:
    # COVERED-UNFIRED on linkedin_search_companies.
    # N 174 ADDED 2026-11-29 (lane rejudge29): ANSWERED-QUESTION-IS-NOT-AN-
    # OPEN-RULING applied to its bucket-3 gate, on the orchestrator's note of
    # 2026-11-28 that it showed the same answered-but-RULING pattern.
    "N 174": "EVERY-OUTWARD-CLASS-BUILT-BEHIND-GRANTS: the join request is "
             "built behind the grant and fired only at a group he names, so "
             "the pending list is observable once he names one; bucket-3 "
             "gate MEASURE since 2026-11-29 (lane rejudge29)",
    # N 132 WAS HERE ON MASTER AND IS NOT: lane D applied D6 on 2026-09-24
    # and moved the row GAP -> COVERED-UNFIRED, so it left TRIAGE (see the
    # LEFT GAP list above) and CONTROL 8 would refuse a decided entry for it.
    # N 161 LEFT 2026-10-10 (lane B2, its DECIDED_SINCE_TRIAGE entry): the
    # groups search's reader and tool were built over session 2's capture
    # (search_vertical_results, linkedin_search_groups) and the row is
    # COVERED-UNFIRED; _audit/2026-10-10-lane-b2-network-build.md.
    # N 177 LEFT 2026-10-10 (lane B5): the name-returning reader and the
    # capture its entry here waited on both exist -- see LEFT THE READ-GAP SET.
    "N 178": "D3-UNREGISTERED-REFUSAL-IS-NOT-A-RULING: GAP on an admission "
             "and a reader; its live proof loads another member's profile, "
             "so the operator names that member "
             "(THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET); which groups is "
             "WHICH, a doctrine question since answered by NAMES-AT-RUNTIME, "
             "so its reader must return names held to "
             "PEOPLE-DATA-MITIGATIONS on lane G's people-record foundation; "
             "NEEDS-TARGET (the foundation landed 2026-09-27; the cell names the capture it waits on)",
    # N 179 LEFT 2026-10-10 (lane B2, its DECIDED_SINCE_TRIAGE entry): the
    # events search's reader and tool were built over session 3's capture
    # (search_vertical_results, linkedin_search_events) and the row is
    # COVERED-UNFIRED; _audit/2026-10-10-lane-b2-network-build.md.
    # ---- decided 2026-09-28: the orchestrator's call of 12:32 applied
    # NAMED-PROFILE-READ-BEHIND-A-GRANT to these two (lane L5) ----
    "N 65": "NAMED-PROFILE-READ-BEHIND-A-GRANT: the read of a profile he names "
            "is ruled and built (linkedin_read_named_profile); the row waits on "
            "a capture of the section -- the save C-P7 specifies for N 178 -- "
            "and a reader extension over it; NEEDS-TARGET",
    "N 103": "NAMED-PROFILE-READ-BEHIND-A-GRANT: the read of a profile he names "
             "is ruled and built (linkedin_read_named_profile); the row waits "
             "on a capture showing the rail, which the first-degree capture "
             "does not, and a reader extension over it; NEEDS-TARGET",
    "P C8": "D4-NO-OWN-BROWSER-CONTEXT (registered 2026-09-24): no context "
            "of its own; the download transport is built on the attached "
            "browser (cdp_download.py), and what holds the row now is the "
            "Save to PDF press; bucket-3 gate PRESS",
}


def read_rows() -> dict[str, str]:
    """Row key -> direction, for every stated GAP row in the two scoped slices.

    The filter is the SHIPPED one, copied from
    `reader_closable_blockers.main` rather than re-invented, including the
    admin-only forcing that lives inside the counter's `main()` and has no seam.
    """
    out: dict[str, str] = {}
    for letter, name in ccs.SLICES.items():
        if letter not in SCOPE:
            continue
        path = ccs.CENSUS / name
        for line in path.read_text(encoding="utf-8",
                                   errors="replace").splitlines():
            if not line.startswith("|"):
                continue
            c = ccs.cells(line)
            if len(c) < 3:
                continue
            if c[0] and set(c[0]) <= set("-: "):
                continue
            if not ccs.ROW.match(line) or c[0].lower() in ccs.HEADERS:
                continue
            st = ccs.state_of(c)
            if not st and letter == "N" and egr.ADMIN_ONLY.fullmatch(c[0]):
                st = "GAP"
            if st != "GAP":
                continue
            out[f"{letter} {c[0]}"] = rcb.direction_of(c)
    return out


def files_read() -> set[str]:
    """Every census file this module opens. Control 6 prints it and refuses
    if any member is an index file."""
    return {name for letter, name in ccs.SLICES.items() if letter in SCOPE}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verdict", default="",
                    help="list only the rows carrying this verdict")
    ap.add_argument("--plant", default="", choices=["", "drop-a-row",
                                                    "bad-verdict",
                                                    "stale-census",
                                                    "stale-annotation",
                                                    "undecided-annotation",
                                                    "unmarked-returned"],
                    help="SHOW THIS INSTRUMENT FAILING on a planted defect")
    args = ap.parse_args(argv)

    triage = dict(TRIAGE)
    if args.plant == "drop-a-row":
        victim = sorted(triage)[0]
        del triage[victim]
        print(f"PLANTED: {victim} removed from the verdict table. "
              f"Control 4 must refuse.\n")
    if args.plant == "bad-verdict":  # noqa: SIM114 -- distinct planted defect
        victim = sorted(triage)[0]
        triage[victim] = ("PROBABLY-FINE", "", "a verdict off the alphabet")
        print(f"PLANTED: {victim} given a verdict off the closed alphabet. "
              f"Control 5 must refuse.\n")

    # A COPY, NEVER THE MODULE DICT -- CONTROL 7 reads this, and the
    # stale-annotation plant must not be able to touch MEASURED_PAST_BY_BUCKET3
    # itself, or a planted defect would outlive the process that planted it.
    annotations = dict(MEASURED_PAST_BY_BUCKET3)
    if args.plant == "stale-annotation":
        annotations["N 99999"] = "planted: no row carries this key"
        print("PLANTED: an annotation for a row with no verdict. "
              "Control 7 must refuse.\n")
    decided = dict(DECIDED_SINCE_TRIAGE)
    if args.plant == "undecided-annotation":
        victim = next(k for k in sorted(triage) if triage[k][0] != "RULING")
        decided[victim] = "planted: a decision for a row that awaited none"
        print(f"PLANTED: {victim} annotated as decided, and its verdict is "
              f"not RULING. Control 8 must refuse.\n")

    returned_cells = _returned_cells(triage)
    if args.plant == "unmarked-returned":
        victim = next(k for k in sorted(triage) if triage[k][0] == "ADDRESS")
        triage[victim] = ("RETURNED", "", "planted: a returned verdict on a "
                                          "row whose cell has no marker")
        returned_cells[victim] = ""
        print(f"PLANTED: {victim} given RETURNED, and its cell carries no "
              f"returned-row marker. Control 9 must refuse.\n")

    failures = 0

    print("  CONTROL 1 -- the shipped enumerator agrees with the shipped counter")
    if egr.control(None):
        print("  REFUSING: the enumerator disagrees with the counter.")
        return 1

    if rcb.control_negative():
        print("  REFUSING: the direction reader could not be shown refusing.")
        return 1

    gap = read_rows()
    reads = {k for k, d in gap.items() if d == "R"}
    if args.plant == "stale-census":
        # THE OTHER DIRECTION, AND IT IS THE ONE THIS FILE EXISTS FOR. A row
        # LEAVING the read-GAP set -- banked, re-ruled, or its direction cell
        # corrected from R to W -- leaves a verdict behind pointing at nothing.
        # A control that only catches a MISSING verdict cannot see that, and a
        # stale verdict is the failure a triage table decays into.
        victim = sorted(reads)[0]
        reads.discard(victim)
        print(f"PLANTED: {victim} removed from the census-derived read-GAP "
              f"set, as a bank or a direction correction would. Control 4 "
              f"must refuse.\n")

    # CONTROLS 1-3 ARE IMPORTED AND PRINT THEIR OWN LABELS -- the counter
    # agreement from `enumerate_gap_rows.control` and the direction reader
    # shown refusing from `reader_closable_blockers.control_negative`. This
    # file's own controls start at 4 so a reader can tell whose is whose.
    print("\n  CONTROL 4 -- the verdict table's key set IS the read-GAP set")
    missing = sorted(reads - set(triage))
    extra = sorted(set(triage) - reads)
    print(f"      read-direction GAP rows in {'+'.join(SCOPE)}  {len(reads):3d}")
    print(f"      rows carrying a verdict                 {len(triage):3d}")
    if missing or extra:
        failures += 1
        for key in missing:
            print(f"      NO VERDICT for {key} -- it is a read GAP row today")
        for key in extra:
            print(f"      VERDICT for {key}, which is NOT a read GAP row today")
    else:
        print("      identical -- OK")

    print("\n  CONTROL 5 -- every verdict is on the closed alphabet")
    off = sorted(k for k, v in triage.items() if v[0] not in VERDICTS)
    if off:
        failures += 1
        for key in off:
            print(f"      {key} carries {triage[key][0]!r}, which is not one "
                  f"of {VERDICTS}")
    else:
        print(f"      {len(triage)} verdicts, all on {VERDICTS} -- OK")

    print("\n  CONTROL 6 -- this instrument sweeps no corpus")
    want = files_read()
    print(f"      census files read: {sorted(want)}")
    if "INDEX.md" in want or any("INDEX" in n for n in want):
        failures += 1
        print("      REFUSING: a derived view is an input to this instrument.")
    else:
        print("      _audit/INDEX.md is NOT among them -- OK")

    print("\n  CONTROL 7 -- every MEASURED_PAST_BY_BUCKET3 key still carries "
          "a verdict")
    orphaned = sorted(k for k in annotations if k not in triage)
    if orphaned:
        failures += 1
        for key in orphaned:
            print(f"      {key} carries an annotation but NO VERDICT in the "
                  f"triage table -- an annotation for a row that has left "
                  f"must not outlive the row")
    else:
        print(f"      {len(annotations)} annotations, every key carries a "
              f"verdict -- OK")

    print("\n  CONTROL 8 -- every DECIDED_SINCE_TRIAGE key carries the verdict "
          "RULING")
    undecidable = sorted(k for k in decided
                         if triage.get(k, ("",))[0] != "RULING")
    if undecidable:
        failures += 1
        for key in undecidable:
            have = triage[key][0] if key in triage else "NO VERDICT"
            print(f"      {key} is annotated as decided, and carries {have}, "
                  f"not RULING -- only a row waiting on a decision can have "
                  f"had one made")
    else:
        print(f"      {len(decided)} decided since the triage, each a RULING "
              f"verdict -- OK")

    print("\n  CONTROL 9 -- every RETURNED verdict's row names its blocker in "
          "its own cell")
    unmarked = sorted(k for k, v in triage.items() if v[0] == "RETURNED"
                      and not RETURNED_MARKER.search(returned_cells.get(k, "")))
    if unmarked:
        failures += 1
        for key in unmarked:
            print(f"      {key} carries RETURNED and its cell has no "
                  f"returned-row marker -- the class is read off the cell, "
                  f"never typed onto a row")
    else:
        n_ret = sum(1 for v in triage.values() if v[0] == "RETURNED")
        print(f"      {n_ret} RETURNED verdicts, every row's cell carries the "
              f"marker -- OK")

    if failures:
        print(f"\n  REFUSING TO REPORT: {failures} control failure(s). A triage "
              f"that cannot be shown to cover every row should not print a "
              f"tally at all.")
        return 1

    counts: dict[str, int] = {v: 0 for v in VERDICTS}
    per_slice: dict[str, dict[str, int]] = {
        s: {v: 0 for v in VERDICTS} for s in SCOPE}
    for key, (verdict, _sub, _why) in triage.items():
        counts[verdict] += 1
        per_slice[key.split(" ")[0]][verdict] += 1

    print("\n" + "=" * 74)
    print("  THE READ-GAP TRIAGE, BY REMAINING COST")
    print("=" * 74)
    print(f"  {'verdict':12s} {'P':>4s} {'N':>4s} {'total':>7s}")
    for v in VERDICTS:
        print(f"  {v:12s} {per_slice['P'][v]:4d} {per_slice['N'][v]:4d} "
              f"{counts[v]:7d}")
    print(f"  {'TOTAL':12s} {sum(per_slice['P'].values()):4d} "
          f"{sum(per_slice['N'].values()):4d} {sum(counts.values()):7d}")

    print(f"\n  {len(MEASURED_PAST_BY_BUCKET3)} OF THESE VERDICTS WERE "
          f"MEASURED PAST BY THE BUCKET-3 ADDRESS TABLE "
          f"(_audit/_census/read-addresses.tsv):")
    for key in sorted(MEASURED_PAST_BY_BUCKET3):
        verdict = triage[key][0]
        note = MEASURED_PAST_BY_BUCKET3[key]
        print(f"    {key}  {verdict}  -- {note}")

    print(f"\n  {len(DECIDED_SINCE_TRIAGE)} OF THE RULING VERDICTS WERE DECIDED "
          f"SINCE, BY A REGISTERED RULING:")
    for key in sorted(DECIDED_SINCE_TRIAGE, key=_sort_key):
        print(f"    {key}  RULING  -- {DECIDED_SINCE_TRIAGE[key]}")

    if args.verdict:
        want_v = args.verdict.upper()
        print(f"\n  ROWS CARRYING {want_v}")
        for key in sorted(triage, key=_sort_key):
            verdict, sub, why = triage[key]
            if verdict != want_v:
                continue
            label = f"{verdict}{'/' + sub if sub else ''}"
            print(f"    {key:8s} {label:18s} {why}")

    print("\n  NO STATE IS MOVED BY THIS FILE. SERVED means the payload is "
          "reachable and the\n  row's recorded reason is stale; banking it "
          "needs a fire or a ruling, and this\n  script has neither.")
    return 0


def _returned_cells(triage: dict) -> dict[str, str]:
    """RETURNED key -> its census cell text, read with the shipped parser."""
    want = {k for k, v in triage.items() if v[0] == "RETURNED"}
    out: dict[str, str] = {}
    for letter, name in ccs.SLICES.items():
        if letter not in SCOPE:
            continue
        for line in (ccs.CENSUS / name).read_text(encoding="utf-8",
                                                  errors="replace").splitlines():
            if not line.startswith("|"):
                continue
            c = ccs.cells(line)
            if len(c) < 3 or not ccs.ROW.match(line):
                continue
            key = f"{letter} {c[0]}"
            if key in want:
                out[key] = " | ".join(c)
    return out


def _sort_key(key: str) -> tuple[str, int, str]:
    letter, _sep, rid = key.partition(" ")
    digits = "".join(ch for ch in rid if ch.isdigit())
    return (letter, int(digits) if digits else 0, rid)


if __name__ == "__main__":
    sys.exit(main())
