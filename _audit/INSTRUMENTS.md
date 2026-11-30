# The instrument register

**An instrument enters this file only if it has been SHOWN FAILING.** A check
that cannot fail certifies nothing, and a register of such checks is worse than
no register: it manufactures confidence at scale. Every entry below names the
mutation that killed the guard and where the guard lives, so a reader can
re-plant it rather than trust this file.

This register was created on 2026-09-04 because a session found THREE checks
that could not fire, in one wave, and filing them in a scratch progress file
would have taught nobody anything durable. The three are section 1. The
method that found them is section 2.

**THIS FILE IS APPEND-ORDERED. FIND ENTRIES BY NAME, NEVER BY SCROLLING TO A
SECTION.** A number records which SECTION an entry belongs to; it says nothing
about where the entry SITS. Several waves wrote this file at once and every one
of them appended, which is the correct behaviour under contention -- an
in-place insert into a contended file loses somebody's work. So 2.5, 2.6, 2.7
and 2.7a sit physically after section 4, and later additions will do the same.

This is stated rather than fixed on purpose. Renumbering would break the
citations already written against these names in `linkedin_server/readonly.py`
and `linkedin_server/shape.py`, and it would have to be redone after the next
append. **A reader who cannot find an entry treats it as absent -- and an
absent entry in a register of failing-proofs is exactly the confidence-at-scale
this file exists to prevent**, so knowing how to look is load-bearing rather
than cosmetic. Grep for the entry NAME.

**How a red-proof is run here.** Never in the live tree -- several agents write
`linkedin_server/` concurrently and mutating a shared file even briefly can be
picked up or clobbered. Copy `linkedin_server`, `tests`, `scripts` and
`pytest.ini` to a scratch directory, **print `linkedin_server.__file__` and
confirm it resolves under the copy before touching anything**, plant ONE
mutation, run ONLY the selector that should die, restore by re-copying that one
file, repeat. Finish on a clean control run.

> **THIS RULE WAS ALREADY HERE ON 2026-09-04 AND WAS VIOLATED THE SAME DAY,
> BY THE WAVE THAT WROTE MOST OF SECTIONS 2 AND 3 BELOW.** The upload wave
> proved its three digest gates by mutating the REAL `linkedin_server/writes.py`
> three times -- the file another agent was holding uncommitted work in at that
> moment. Each mutation opened a window of roughly five seconds in which a
> byte-exact restore would have silently reverted anything they wrote. Nothing
> was lost, and that is LUCK RATHER THAN DESIGN: a restore verified by sha256
> against the pre-mutation bytes cannot tell a clobbered edit from a clean one,
> because both produce the hash it is checking for. **The verification I ran
> was incapable of detecting the failure I was risking**, which is the same
> shape as every entry in section 1.
>
> It was disclosed unprompted with the window measured rather than found in
> review, which is the only reason it is a receipt and not an incident. The
> rule needed no strengthening; it needed reading. **Read this preamble before
> planting a mutation, not after.**

**THE PROOF STEP, tightened 2026-09-04 in the same wave as the receipt above,
and BE PRECISE ABOUT WHAT CHANGED because most of it was already written.**
The rule already said to print `linkedin_server.__file__` and CONFIRM it
resolves under the copy. Two narrow things were missing, and both are the
difference between an instruction and a control:

* **ASSERT, do not confirm.** "Confirm" is a thing a person does with their
  eyes, between the copy and the mutation, at the exact moment they are keen
  to get on with it -- and it is skippable in silence. An `assert` that halts
  BEFORE the first write is not. The check that catches you must be the one
  that runs whether or not you remember it.
* **ASSERT THE NEGATIVE TOO.** "Resolves under the copy" is a substring test
  and passes on a path that contains BOTH roots; the repo path must also be
  asserted ABSENT. One of those two checks alone is a check that can be
  satisfied by the wrong tree.

The shape, run before anything is mutated:

    resolved = <subprocess: import linkedin_server.dom; print(dom.__file__)>
    assert str(COPY) in resolved   # it IS the copy
    assert str(REPO) not in resolved   # and it is NOT the live tree

**"Run against a copy" is an intention. That is a measurement.** Everything
after it -- the mutation, the selector, the restore -- is only as good as the
answer to "which tree am I actually importing", and that question has a
cheap, checkable answer that no amount of care substitutes for.

---

## 1. THE THREE GUARDS THAT COULD NOT FIRE

### 1.1 `NEVER-EXECUTED-BUT-REPORTED-GREEN`

**The most expensive shape in this codebase, and it was found in the work
written to avoid it.**

`tests/test_tools.py::test_a_checkbox_filter_emits_its_parameter_only_when_it_is_on`
was written, run, and reported green. It had never executed: the `-k` selector
used to "verify" it (`search or boolean or job_type or location`) matched none
of its name or its parametrize ids. Run for real it failed 4 of 4.

**The defect underneath.** The `drive` fixture (`tests/test_tools.py:216`)
closes over ONE list. Calling `drive()` a second time returns that same
accumulating list, not a fresh one -- so a test that installed twice read the
FIRST call's url as the second call's, and the ON url was compared against
itself. The test asserted its own tautology.

    THE FIX      one install, two calls, `assert len(navigations) == 2`
                 first, then `on_url, off_url = navigations`
    THE CONTROL  `if True:` in the emit loop  -> dies on the OFF assertion
                 `if False:` in the emit loop -> dies on the ON assertion
                 Both must die. One direction alone leaves the word ONLY
                 in the test's name untested.

**THE STANDING RULE THIS PRODUCES: a `-k` run is not evidence a test ran.**
Confirm with `--collect-only` and count the ids, or run the file. A selector
that matches nothing exits 0 and prints "deselected", which reads like success.

### 1.2 `STRUCTURALLY-BLIND-GUARD` -- the fixture cannot reach the branch

`tests/test_sdui_surfaces_fixture.py::test_reading_the_count_did_not_cost_the_headline`
is named for the `_COUNT_LINE` exclusion in `shape.parse_profile_topcard`.
Deleting that exclusion left it PASSING on both committed renders.

**Why, measured by differential run rather than reasoned about.** On both
fixtures the count line sits BELOW `Contact info`. `parse_profile_topcard`
takes headline and location from the lines ABOVE that link and returns; the
count is never a candidate, so adding it to `eligible` changes nothing. Three
shapes were run against a mutated module and a pristine one:

    count below "Contact info"   identical output   clause DEAD
    count above "Contact info"   identical output   clause DEAD
    NO "Contact info" line       differs            clause LOAD-BEARING

    THE FIX      `test_the_count_exclusion_is_load_bearing_without_a_contact_line`
                 -- line input, not a fixture, because the shape is defined by
                 what it LACKS and a capture cannot be trusted to go on lacking
                 something
    THE CONTROL  delete `and not _COUNT_LINE.match(line)` from the `eligible`
                 comprehension -> the new test fails, `location` comes back as
                 "268 connections"

**THE STANDING RULE: a guard named after a branch must be shown to REACH that
branch.** The old test still passes and is still worth having; its docstring
now says in its own words that it cannot fail from the mutation its name
implies.

### 1.3 `GUARDS-ITS-OWN-COPY` -- the test re-implements the code it names

**NAMED DEFECT, not a note.** The name claims coverage the test does not have,
and the next reader will believe the name.

`tests/test_sdui_surfaces_fixture.py::test_a_skill_keeps_only_its_name_not_its_evidence_lines`
reads as the guard on skill-evidence separation. It cannot catch a defect in
`dom.read_profile_detail_entries` AT ALL. Its helper `_skills()` calls
`dom.harvest_linked_cards` directly and re-implements the name-selection loop
INSIDE the test file, so it exercises the test's own copy of the logic.

    THE CONTROL  add `entries.extend(rest)` to `read_profile_detail_entries`
                 -- the reader now returns evidence lines as skills, which is
                 exactly the defect this test is named for.
                 test_a_skill_keeps_only_its_name...   PASSES
                 test_the_evidence_lines_never_rejoin_the_skills_list  FAILS

The reader is covered by the second test. The first is left alone
deliberately -- it is another wave's, and it is not WRONG, only narrower than
its name. What is corrected is the claim, not the coverage.

**THE STANDING RULE: a test that re-implements production logic tests the
copy.** If a helper in a test file duplicates a function under test, the
guard's subject is the duplicate. Call the real function or rename the test.

### 1.4 `MOCKS-THE-READER-IT-DEPENDS-ON` -- and the refusal that agreed with the docstring

**The worst-placed blind check found in two days, because its false result was
the one the documentation told you to expect.**

`dom.read_comment_surface` harvested control names with
`census.get("control_shapes", [])`. `read_surface_census` has never returned
that key -- its keys are `counts`, `controls`, `controls_read`, `truncated` --
so the loop iterated an empty list on every page. A second bug sat in the same
line: the shaped records carry no `count` field, so `row.get("count") or 0`
would have summed zeros even with the key corrected.

`writes._comment_submit_gate` builds its before/after maps from that reader.
With `names` permanently `{}`, `arrived` was permanently empty, so the gate
refused `2_nothing_arrived` **on every page, forever, for a reason with
nothing to do with LinkedIn** -- and `controls_read` uses a key that DOES
exist, so the refusal reported a plausible non-zero count beside the empty
map and looked alive.

**WHY IT SHIPPED:** `tests/test_comment_delta_gate.py` monkeypatches
`dom.read_comment_surface` with a stand-in returning a fixed census. The gate
is thoroughly tested, against a fake reader, so the real one's dead key was
invisible to its own suite. That is 1.3 one level up: 1.3 re-implements the
logic, this MOCKS it, and both leave the named subject unexercised.

**WHY IT WAS EXPENSIVE:** `comment_on_item`'s docstring instructs the reader
that it is "EXPECTED TO REFUSE ON FIRST USE, and that is the design rather
than a defect". A fire would have typed his words into the box, refused,
left a draft this package has no surface to find or remove, and handed back
a refusal indistinguishable from the designed one -- and it would have been
written up as a measurement. **A false result that agrees with the
documentation's own prediction is the most expensive shape available.** It
did not land only because a harness classifier refused the call.

    THE CONTROL  swap the reader's census key back: in
                 `dom.read_comment_surface`, iterate
                 `census.get("control_shapes", [])` instead of
                 `census.get("controls", [])`.
                 tests/test_comment_delta_gate.py
                   test_the_real_reader_harvests_names_off_a_census_payload
                     FAILS -- {} where three names are expected
                 Offline, no browser: the test feeds a page fake whose
                 `evaluate` returns three named controls and reads `names`.
                 Every test added with this entry drives the REAL reader --
                 a stand-in is what hid the defect, so a stand-in cannot be
                 what certifies the repair.

    THE CONTROLS test_an_unnamed_control_is_counted_rather_than_dropped_silently
                 -- an arrival with no accessible name must be REPORTED, or a
                 nameless control arriving reads as nothing arriving.
                 test_the_gate_still_reports_the_ordinary_absence_with_no_menu_open
                 -- `2b_menu_items_present` must NOT fire when no menu is
                 open. Without this, a branch that always fired would look
                 like a branch that works.

**THE SECOND HALF, and it is the same disease in the other direction.**
`dom.CENSUS_CONTROL_SELECTOR` carries no menu role, so a delta pointed at a
menu reports a clean absence. Measured 2026-09-04: a comment's own overflow
menu draws three `[role="menuitem"]` nodes (`Copy link to comment`, `Edit`,
`Delete`). The repair is 2.2's law -- a blind channel may not print a bare
absence -- and it is a COUNT (`menus`, `menu_items`, appended last to the
`counts` block beside `dialogs`) rather than a widened selector: widening
shifts `controls_read` and the shaped-name distribution across all 19
fixtures the boundary freeze hashes, and menu items on a comment menu sit
beside people's names, so enumerating them would add a name-bearing class to
a structure many consumers read.

**AND THE COUNT IS CONSUMED.** `_comment_submit_gate` refuses
`2b_menu_items_present`, distinct from `2_nothing_arrived`, when arrival is
empty and menu items are present. *Adding an unread count while fixing an
unread `labels` field would have been absurd* -- the same wave had just found
`writes.py` discarding `read_reaction_surface`'s `labels`, the string its own
fire was supposed to measure, from the dict it had already built.

---

## 2. THE MEASUREMENT PATTERNS WORTH REUSING

### 2.1 `A-NEGATIVE-CONTROL-MAKES-A-ZERO-MEAN-SOMETHING`

Established while measuring LinkedIn's job-search filter parameters
(`scripts/_probe_job_search_filter_params.py`).

The question was whether `f_AL`, `f_EA`, `f_JIYN`, `f_FCE` and `f_JT` are
honoured. A pill reading "checked" proves nothing on its own. The instrument
is the control: a parameter LinkedIn has never had, `f_ZZQQX=true`, loaded
under identical conditions.

    f_ZZQQX=true   0 pills moved, count identical, and the parameter was
                   STRIPPED from the landed url

**That is what makes "behaves like baseline" MEAN ignored** -- and no candidate
read that way. Without the control the same numbers are a screenshot.

**Its second law, learned the same day: a control at the KEY level does not
settle the VALUE.** `f_JT=ZZ` survived into the landed url verbatim while being
demonstrably inert. So url survival measures whether LinkedIn recognises the
KEY and says nothing about whether the VALUE was applied. A value-level control
(`f_JT=ZZ` against `f_JT=F`) is a different instrument and had to be built
separately.

### 2.2 `A-BLIND-CHANNEL-MUST-NOT-REPORT-A-CLEAN-ABSENCE`

Same probe, and the same disease as section 1.

Pass one filtered controls to those carrying `aria-pressed`, `aria-checked` or
`aria-expanded`, then reported which differed. It reported `(none)` for
`f_JT=F`. The control that proves `f_JT` applies is `Reset selected Job type`,
and it carries **no aria state at all** -- so the gate had structurally excluded
the one thing that could answer, and printed a zero.

**A zero from a gate that cannot see the thing is not a negative reading.** The
repair is not a wider gate; it is that a channel which dropped candidates may
not print a bare absence. It must carry its denominator:

    (none on the aria channel; N controls carry no aria state and are
     invisible to it)

### 2.3 `A-NUMBER-SHIPS-WITH-THE-DENOMINATOR-IT-WAS-TAKEN-OVER`

**The pattern this session most wants reused.** A number that ships with its
denominator cannot be quoted onward as a property.

`dom.read_profile_detail_entries` answers census row `N 118` -- endorsement
counts on the operator's own skills -- and the answer is "LinkedIn draws none".
It does not ship that as a constant. It ships a READING, re-taken on every
call, carrying what it looked at: cards searched, card lines searched,
characters of main text, and whether the body mentions one at all.

Two reasons, and the second is the general one:

* **Two worlds fit the evidence and nothing on his own account separates
  them** -- LinkedIn draws the line only for a skill someone endorsed, or
  LinkedIn stopped drawing it. A hardcoded answer would go on denying the count
  on the day one appears.
* **A "no" with no denominator is indistinguishable from a page that never
  loaded.** That confusion has cost this repository more than one round.

    THE CONTROL, and it is the entry condition for the whole reading:
    `test_the_endorsement_reader_can_say_yes` hands the same reader a card that
    DOES carry the line. Hardcoding `"drawn": False` kills that test and
    nothing else -- every other endorsement assertion is a negative taken on a
    page that draws none, so all of them would survive it.

### 2.4 `TWO-INSTRUMENTS-DISAGREEING-MAY-BE-TWO-MOMENTS`

Three instances in one day, all initially read as somebody's error:

* a `server_module` NameError reported against line numbers exactly one higher
  than any commit's -- the checker read the file in the seconds between a test
  being appended and its import being added
* a report that `tests/test_a_sanitiser_earns_its_entry.py` did not exist,
  accurate when taken; the docstring naming it was written ahead of the file
* a phone number reported in `scripts/_probe_interests_entity_shaping.py`
  against a scan finding zero -- the number existed in a PRE-COMMIT draft, was
  refused by `test_no_committed_identity`, and was replaced before the first
  commit

**Before treating a disagreement as an error, ask whether the two readings
share a moment.** A reading carries a timestamp its reader cannot see.

---

### 2.5 `TRIAGE-THE-CANDIDATES-INSTEAD-OF-CLASSIFYING-THEM`

**The move to reach for whenever the task is "detect X in prose" and X cannot
be detected.** Named at the team lead's direction because it generalises past
the check that produced it.

**THE SITUATION.** A defect was found in `_audit/`: a correction can name what
it corrects, and a corrected document cannot name its corrector, so the arrow
points one way and every reader who starts at the claim reaches the wrong
document first. The obvious fix is a check that FINDS corrections and demands
a back-pointer for each.

**THE OBVIOUS FIX CANNOT BE BUILT, and that was measured before anything was
written rather than discovered afterwards:**

    94 documents under _audit/
    27 candidate (corrector, target) pairs under a loose vocabulary
    26 of the 27 are MENTIONS, not corrections
     1 is a genuine document-corrects-document pair

The 26 are not near-misses. They are structurally different things that no
vocabulary separates: a markdown table row whose NEIGHBOUR carries a verdict
(tables have no blank lines, so proximity is meaningless); a correction of a
HYPOTHESIS rather than of the cited document; a later document QUOTING the
original correction; a self-correction about the author's own arithmetic; an
open question explicitly DECLINING to rule. A tighter vocabulary at a one-line
window reproduces 6, of which the same 1 is genuine.

**So a classifier would either miss corrections or cry wolf, and a check that
cries wolf gets an allowlist bolted on until it is a silencer.**

**THE MOVE: STOP CLASSIFYING. MAKE THE NOISE DO THE WORK.**

    1. ASSERT the contract only where it is DECLARED. A corrector writes a
       `CORRECTS:` marker; the named target must carry `CORRECTED BY:`. Zero
       false positives, because the assertion is over markers and not prose.

    2. ASSERT that every CANDIDATE the loose scan finds is either declared
       under (1) or listed on a `NOT_A_CORRECTION` dict with a written reason.

Step 2 is what makes step 1 more than an honour system. A new correction
written into `_audit/` turns the suite RED until somebody either declares it or
says why it is not one. **The precision problem, which is unsolvable, becomes a
bookkeeping obligation, which is bounded** -- 27 entries, and a wave writing a
genuine correction pays one line.

**THE ENTRIES ARE THEMSELVES CHECKED.** A `NOT_A_CORRECTION` entry for a pair
the scan no longer produces FAILS as loudly as a missing one -- the discipline
`test_reader_reachability.UNREACHABLE_BY_DESIGN` and
`test_selectors_resolve.NOT_RESOLVED_HERE` already keep. Without that, the dict
is a silencer with extra steps.

**WHEN TO REACH FOR IT.** Any check whose subject is a JUDGEMENT a regex cannot
make -- is this a correction, is this a real TODO, is this comment stale, does
this docstring describe this function. Do not tune the detector. Let it
over-report, then require every report to be resolved. The detector's job stops
being "be right" and becomes "miss nothing", which a loose pattern is actually
good at.

**AND IT MUST BE ABLE TO GO RED ON ITS AUTHOR.** It did, within the hour:
retiring census row `N 118` quoted both documents in the correction chain, and
the check stopped the suite until both were triaged. **A check whose first
real-world firing is against the person who wrote it is the cheapest available
proof that it is not a silencer** -- cheaper than any mutation, because nobody
arranged it.

    THE INSTRUMENT  tests/test_a_correction_is_findable_from_the_claim.py
    THE CONTROLS    delete the back-pointer   -> 1 test fails
                    delete the marker         -> 2 fail (orphaned pointer AND
                                                 untriaged candidate)
                    plant a stale triage entry-> 1 fails
                    All three shown failing in a scratch copy before the
                    check was trusted.

**ONE DEPLOYMENT DETAIL THAT DECIDES WHETHER IT IS ADOPTABLE.** The corrected
claim is NOT rewritten. `2026-08-22-parity-linkedin.md` line 18 is
byte-identical to what it always said -- verified by diff, so every existing
`:18` citation still resolves -- and the back-pointer is a NEW line beneath it.
The record still shows what was believed; it just cannot be read without
meeting its refutation. A check that required editing the claim would have been
refused by everyone holding a citation to it.

---

## 3. GUARDS THAT MEASURED A NAME INSTEAD OF A CONTRACT

Section added 2026-09-04 by a cold verifier. APPENDED rather than merged,
because this file had been written two minutes earlier and a full rewrite would
have clobbered whatever was in flight -- 2.4 is the same lesson from the other
side.

### 3.1 `A-GUARD-THAT-MATCHES-A-NAME-CERTIFIES-A-NAME`

`tests/test_navigation_is_never_derived.py` stops its taint walk at a call to
any function whose NAME is in `_SANITISERS`. The whole test is
`func.id in _SANITISERS`. Nothing checked the contract behind the name.

**SHOWN FAILING BY MUTATION** -- seven versions of the real source of
`scripts/_probe_job_search_filter_params.py`, through the guard's own
`output_violations`:

    1  real source, unmodified                             GREEN
    2  the sanitiser's body gutted to return its input      GREEN   <-- defect
    3  the sanitiser renamed, body intact                   GREEN
    4  a synthetic module with its own no-op `_redact`      GREEN
    5  a synthetic module with no sanitiser at all          RED
    6  the sanitiser call DELETED, value emitted anyway     GREEN
    7  arm 6 with that one `emit(...)` made `print(...)`    RED

Arm 2 against arm 5: a body returning its input verbatim passes the check that
the same code without the name fails. Arm 4: any module may define the name and
inherit the trust. **Arms 6 and 7 differ by ONE IDENTIFIER** -- `emit` against
`print` -- and that was the entire difference between green and red, because
the probe routes its output through a closure the sink list does not know.

    THE INSTRUMENT   tests/test_a_sanitiser_earns_its_entry.py
                     ENROLMENT: every function in the scanned tree whose name
                     is in _SANITISERS must be declared, which is what makes
                     the name non-transferable. DEMONSTRATION: each is run
                     against four needled urls and must change all four, and
                     must still DISCRIMINATE, so a constant-returner fails too.
    THE CONTROL      the same two tables through an identity function and
                     through a constant function; both must be caught. In the
                     file as test_the_table_would_catch_a_do_nothing_sanitiser
                     and ..._a_constant_returning_sanitiser.
    THE MUTATION     _audit/_scratch/_control_guard_is_name_only.py replants
                     all seven arms against the live source.

**IT CAUGHT A SEVENTH CLAIMANT ON ITS FIRST RUN.** The enrolment list was
written with six entries; twenty minutes later, before the test was committed,
another agent added `scripts/_probe_search_render_timeline.py` carrying its own
`_redact`, which inherited the guard's trust the moment it was typed. It holds
all four needles and was enrolled. The drift this guards against happened
during the writing of the guard.

**AND THE DRIFT WAS ALREADY THERE.** `test_a_sanitiser_entry_is_a_claim_about_a_contract`
justifies its `_redact` entry with "`_redact` has its own both-directions test
file". Six functions claimed a guarded name; exactly one had that file. True of
one, false of five.

### 3.2 `THE-SINK-IS-THE-PROCESS-BOUNDARY-NOT-THE-PRINT`

`_SINK_NAMES = frozenset({"print"})` models ONE way out. Counted over all 52
scanned files, with the sanitiser set both honoured and emptied:

    P       print + logging (the shipped model)            8 / 17
    +W      a local closure wrapping print (an `emit`)      1 /  2
    +R      return <tainted>, any function                 58 / 58
    +Rtool  return <tainted> from an @mcp.tool()           18 / 18
    +F      file write                                      0 /  0
    +X      raise Error(<tainted>)                         10 / 10

**COUNT BEFORE WIDENING.** 58 was never the right number: a `return` inside an
internal helper hands a value to more of the same process, where a return from
an `@mcp.tool()` hands it OUT to a caller this package does not control. THE
RULED BOUNDARY IS THE TOOL -- +Rtool (18) plus +X (10), because a refusal
message crosses the same boundary a return does, and this package's refusal
doctrine (a refusal must name what it saw) is exactly what puts urls into
exception text.

    THE INSTRUMENT   _audit/_scratch/_control_sink_model_blast_radius.py
    THE COLUMN       the SECOND column is the number that matters: 10 sites
    THAT MATTERS     across 5 files are held green ONLY by a sanitiser trusted
                     by name. Fixing the sink model RAISES the stakes on 3.1
                     rather than lowering them.

**A RAW COUNT IS NOT A DEFECT COUNT.** Of the 18, triage gave 7 REACHES, 10
SANITISED, 1 FALSE POSITIVE -- the checker taints by NAME across a subtree, so
a dict called `out` that once touched a url stays tainted forever.

### 3.3 `DECLARE-THE-ANSWER-NOT-THE-CURRENT-STATE`

`source_url` was shaped in six places, raw in seven, relayed verbatim in one.
Nothing decided which; a new site inherited whichever neighbour it sat beside.

**THE FIX WAS NOT TO WRAP THE SEVEN.** Wrapping a deliberate publication is as
much a defect as leaking an accidental one: it breaks a tool's contract
silently, and afterwards nobody can tell a reasoned shaper from a reflexive
one. `linkedin_my_profile` is the worked example and its own source comment
already said so -- shaping `source_url` there "DOES NOT MAKE THIS PAYLOAD
SLUG-FREE AND MUST NOT BE READ THAT WAY", because three fields above it publish
his identity on purpose.

    THE INSTRUMENT   tests/test_the_source_url_split_was_never_ruled.py
                     Per site: PUBLISHES, SHAPED, UNMEASURED or PASSTHROUGH,
                     each with its reason and its count.
    BOTH DIRECTIONS  a shaper REMOVED from a SHAPED site fails; a shaper ADDED
                     to an UNMEASURED one fails too. The second is the half
                     nobody guards, and it is what stops the reflexive wrap.
    THE CONTROL      four, on synthetic source: removal caught, addition
                     caught, all three spellings of the field read (keyword
                     argument, dict literal, subscript assignment), and
                     `shape.envelope` asserted NOT to be a shaper.

**MOST RAW SITES ARE `UNMEASURED`, NOT "FINE".** The tempting argument is that
they land on resource paths and so carry no identity. That is the argument that
produced the third slug leak: "paths are safe" was never the rule, "these paths
are safe" was. A constant start is not a measured finish. **Close a row by
MEASURING the surface, never by reasoning about what the path ought to be.**

**`shape.envelope` IS NEUTRAL** -- it writes `source_url` into its result
verbatim, so it neither shapes nor leaks and the verdict belongs entirely to
its caller. Treating it as a shaper would mark four call sites safe on the
strength of the function they call. Declared PASSTHROUGH and pinned, because a
shaper added INSIDE it would silently double-shape all four
`linkedin_connections` sites from one edit nobody would think of as touching
those tools.

### 3.4 `A-DENOMINATOR-IS-SITES-OR-OCCURRENCES-AND-THEY-DIFFER`

Two readers counted `source_url` and got 13 and 19. Neither was wrong: 19 is
every line the string appears on, six of which are comments ABOUT the field,
and 13 is the places it is WRITTEN. Nothing was contradicted -- a denominator
had gone unstated. **Say which you counted.**

An earlier grep here also used `grep -v "^.*#"` intending to drop comment
lines. It drops any line containing a `#` ANYWHERE. A filter that silently
shrinks a count is worse than no filter. Parse, do not line-filter.

### 3.5 `A-LINE-NUMBER-IS-NOT-AN-ANCHOR-IN-A-LIVE-TREE`

One citation in this session was given as `server.py:4232`, re-checked by a
second reader as `4201`, then by a third as `4322` -- three numbers, one site,
inside an hour, because other agents were writing the file between reads. The
function name `linkedin_compose_fields` was correct at every reading.

**CITE BY ANCHOR: the enclosing function name plus the quoted source line.** In
a tree with concurrent writers a line number is a reading carrying a timestamp
its reader cannot see, and it is the one part of a citation guaranteed to rot.

### 2.5 `A-REDACTION-THAT-ERASES-ITS-OWN-MARKER`

**A redaction that erases its own marker is more dangerous than no redaction,
because it buys the reader's trust.**

`shape._CENSUS_ENTITY_HREFS` had TWO members -- `/in/<member>` and
`/company/<company>` -- while the profile Interests tab enumerates FIVE entity
kinds. Groups, newsletters and schools shipped their names VERBATIM at
`count == 2`, and a newsletter shipped its slug -- routinely its author's name
-- in the `href_shape` field of every record at ANY count. On surfaces the
census ALREADY reads. `census_redact_rare` could not see it: it returns the
shape unchanged for `count != 1`, in its first line, deliberately.

**THE NEAR-MISS IS THE ENTRY, NOT THE LEAK.** The first fix added the path
substitutions and the markers and NOT the placeholders. `_CENSUS_SAFE_CHARS`
admits no angle brackets, so every new shape failed the gate and became
`<opaque>`. That reads as a redaction and is strictly worse than the leak it
replaced: `<opaque>` carries no marker, so `census_href_identifies_entity`
returns False and the NAME BESIDE IT SHIPS. Nothing raises, no count moves, and
the output looks more careful than before.

    THE INSTRUMENT  scripts/_probe_interests_entity_shaping.py -- one
                    adversarial table, five entity kinds, run at count 1 AND
                    count 2, over BOTH leak paths (`shape` and `href_shape`)
    THE RED         run against the PRE-FIX shaper: 3 name leaks, 1 href leak
    THE GREEN       run against the repository's own shaper: 0 and 0
    THE CONTROLS    both must behave in BOTH runs --
                      MUST-REDACT   a person behind /in/<slug>. If this
                                    survives the guard is broken and every
                                    other row is uninterpretable.
                      MUST-SURVIVE  the furniture label `Show more`, with no
                                    href. If this is redacted the shaper is
                                    blanking its own vocabulary, and a table
                                    of redactions proves nothing.
    HOW IT RUNS     it takes a CANDIDATE PACKAGE ROOT as argv[1], so the pair
                    is taken against the same table with only the shaper
                    differing, without editing a file another wave holds. It
                    REFUSES a root with no `linkedin_server/shape.py` rather
                    than falling back to the repository's own and reporting a
                    pass for a file it never loaded -- caught when a typo'd
                    path produced a confident GREEN.

**THE STANDING RULE: a GREEN alone would have passed the broken fix.** Every
needle was gone from the field being checked. Only running the same table
against the pre-fix code, and requiring the leak count to MOVE with both
controls behaving in both runs, distinguishes "the hole is closed" from "the
hole moved to the field I stopped looking at".

### 2.6 `BOTH-BRANCHES-OF-A-TWO-BRANCH-MESSAGE`

**A message that can only ever say one of two things is printing a constant,
not reporting a fact.**

`readonly.assert_read_url` checks forbidden substrings BEFORE the allowlist and
raises on the first hit, so its refusal named a substring and stopped. Readers
took the substring for the wall. It is usually not the wall -- the allowlist is
closed by default, and every address measured on 2026-09-04 that tripped a
forbidden substring ALSO had no pattern admitting it.

**IT MISLED THREE READERS**, which is what promoted it from a wording nit to a
defect: the blockers ledger's section 2 filed `/invite` and `/follow` as the
blocker for rows they do not gate; a measurement wave reported the same two the
next morning as "the defect"; and the team lead relayed that upward as an
instruction to narrow the guards. All three read a refusal telling them half of
what it knew.

    THE FIX        the refusal now also says whether any allowlist pattern
                   would have matched. No refusal is removed; the raise is
                   unconditional either way and only the sentence differs.
    THE INSTRUMENT tests/test_refusal_names_both_gates.py
    THE CONTROL    BOTH branches are exercised. The second needs an address a
                   pattern ADMITS and a substring still REFUSES -- which the
                   shipped boundary deliberately has none of, since the
                   exemption tables exist to remove them -- so it is
                   CONSTRUCTED by emptying those tables for one test, the
                   technique tests/test_readonly.py already uses to reach its
                   own hard branch.
    AND THE FACT   each branch asserts its claim INDEPENDENTLY against
                   `_ALLOWED_URL_PATTERNS`, so the test pins a measurement
                   rather than a string.

**A WORDING CONSTRAINT PINNED BESIDE THE CODE THAT COULD BREAK IT.** Two tests
in `tests/test_readonly.py` tell the two gates apart BY THE MESSAGE -- the
forbidden sentence must contain "not a read surface" and must NOT contain the
allowlist's own sentence. A later edit phrasing the new clause with the
allowlist's words would pass its own test and silently break theirs from
another file, so the prohibition is asserted in the new file too.

### 3.6 `A-REWRITE-THAT-REPLACES-A-FUNCTION-LEAVES-ITS-PROSE-BEHIND`

`_redact` was replaced by `_shape_of` in one commit. Two blocks of prose about
`_redact` survived it -- a module docstring paragraph and a constant's comment
-- and between them made three claims that were no longer true:

    ":func:`_redact` below carries that name"    no such function
    "a pair prints its value verbatim if ..."    no value prints at all
    "NOTHING OUTSIDE THIS FILE VERIFIES IT"      something now does

**THE THIRD IS THE ONE WORTH THE ENTRY.** That sentence was an HONEST
DISCLOSURE when it was written. The hour it stopped being true it became a
false claim that UNDERSTATED the file's safety and POINTED AWAY FROM THE
INSTRUMENT THAT FIXED IT. An auditor reading top-down meets "nothing verifies
this" and stops -- so the fix existed and was unreachable from where the reader
stood. That is the corrector and the corrected drifting apart inside a single
file, and a stale honest disclosure is more dangerous than a stale boast
because nobody re-reads a sentence that flatters nothing.

**THIS IS THE SHAPE OF THE EDIT, NOT CARELESSNESS.** Replacing a function
changes code the compiler checks and prose nothing checks. Expect the residue
by default and schedule a pass for it; a glance will not find it, because the
stale paragraph reads as fluent and self-consistent -- it was true once.

    THE SWEEP        after any function replacement, grep the file's prose for
                     the vocabulary of the OLD design -- here: raw, verbatim,
                     printed, survived, allowlist, redact -- and check each
                     hit against what the code now does.
    THE CHEAP CHECK  resolve every `:func:` cross-reference against a `def`
                     that exists. Four in that file, all resolved after the
                     pass; one had been dangling.
    THE DISTINCTION  a HISTORICAL mention of the old name in double backticks
                     is correct and worth keeping -- it says what was replaced
                     and why. A `:func:` CROSS-REFERENCE to it is a broken
                     pointer. Same string, different claim.

**AND A DANGLING REFERENCE IS SOMETIMES A COLLISION, NOT A TYPO.** The first
dangling `:func:` in that file pointed at `_key_kept`, a channel another agent
was writing when a third-party edit landed on top of it. It was left standing
deliberately rather than deleted, because deleting it would have hidden the
collision from the person who held the body. **Do not tidy away a broken
reference until you know whether it is residue or a receipt.**


---

## 4. THE UPLOAD WAVE, 2026-09-04

Four entries. The first three are patterns; the fourth is a defect class the
grant model could not see.

### 4.1 `A-SKIP-IS-NOT-A-RED`

**A suite green because three tests never ran certifies nothing, and the report
looks identical either way.**

`tests/test_uploads.py` guards a path against symbolic links -- a symlink is a
path that names one file and reads another, which is the one shape every other
check in that module is blind to: the name sits inside the declared root and
the bytes do not. Three tests plant a real symlink and assert the refusal.

MEASURED on the development box: Windows refuses symlink creation without
Developer Mode or elevation, `WinError 1314: A required privilege is not held
by the client`. All three SKIPPED. The link guard -- the most important one in
the file -- sat entirely unexercised while the run reported green, and would
have gone on doing so on every developer box with the same privileges.

    THE FIX      drive the branch DIRECTLY as well: monkeypatch
                 `Path.is_symlink` to answer True for exactly ONE component of
                 an otherwise ordinary file, and assert the refusal. Done for
                 the leaf, for a parent, and shown NOT firing above the root.
    THE CONTROL  each of those tests lifts the patch and re-runs the identical
                 call, which must resolve. Without that half, a guard that
                 refused everything would pass all three.

**THE STANDING RULE: a platform-conditional skip is a HOLE in the suite until
the property is also reached by a route that cannot skip.** Skipping loudly is
correct -- swallowing the OSError would be worse -- but a loud skip is a
request for a second route, not a discharge of the obligation. Count the skips
in any run you are about to call green, and ask what each one was carrying.

### 4.2 `TWO-GUARDS-ARE-NOT-REDUNDANT-UNTIL-ONE-IS-SHOWN-BLIND`

**A docstring claiming "belt and braces" is a claim about two mechanisms that
nobody has separated. Separate them, or delete one.**

`linkedin_server/uploads.py` refuses a path two ways: a per-component symlink
scan over the whole chain, and a containment check comparing the REAL path
against the REAL root. The docstring asserted the second was not redundant
because a Windows directory junction is not reported as a link. That was an
argument, not a measurement.

MEASURED 2026-09-04 on this box, and every clause of it matters:

    mklink /J <inside-root> <outside>   succeeds with NO elevation
    Path.is_symlink() on the junction   False
    os.path.realpath follows it         straight out of the root

So a junction planted inside the declared root passes a per-component link scan
cleanly and serves bytes from anywhere on the disk. The link check provably
cannot see it; containment provably catches it. Neither is redundant, and that
is now `test_a_windows_junction_out_of_the_root_is_caught_by_containment`.

    THE CONTROL  the test ASSERTS ITS OWN PREMISE first --
                 `assert junction.is_symlink() is False` -- so that if a future
                 Python starts reporting junctions as links, the test goes red
                 instead of quietly passing while testing the OTHER guard and
                 leaving the gap it documents unmeasured.

**THE STANDING RULE: when two checks are said to cover each other, find the
input that exactly one of them catches and pin it.** If no such input exists,
one of the checks is decoration. If it does, the test that pins it must assert
the premise that makes it that input.

### 4.3 `A-SHARED-PAGE-CARRIES-THE-LAST-SUBJECTS-POLICY`

**A survey reused one browser page across thirty captures and reported nine of
them as unrenderable. All thirty render.**

The file-input survey rendered every committed capture and measured it. Nine
came back `RENDER FAILED`, all of them late in alphabetical order -- which is
the tell, because a property of a CAPTURE does not correlate with its position
in a list. Rendered individually every one of the nine succeeded.

The discarded exception said it exactly:

    Page.set_content: TypeError: Failed to execute 'write' on 'Document':
    This document requires 'TrustedHTML' assignment.

One earlier capture carries a Trusted Types Content-Security-Policy. Once
loaded, that policy governs the PAGE, so every later `set_content` on the same
page throws -- and the failures are attributed to the innocent captures that
happened to come after it.

    THE FIX      a fresh `browser.new_page()` per subject, closed after.
    THE MISTAKE  the handler recorded `type(exc).__name__` and DROPPED the
                 message. "Error" is what a nine-capture hole looked like for
                 two runs; the message named the cause on the first.

**TWO STANDING RULES.** A subject may leave state on the harness -- a CSP, a
service worker, an init script, a cookie -- so **reuse the harness only where
you can show the subject cannot alter it**, and prefer a fresh one. And **an
exception handler in a measurement instrument records the MESSAGE**: a survey
that reports its own failures as a bare class name cannot distinguish a broken
subject from a broken harness, which is the distinction the survey exists to
make.

### 4.4 `A-TOKEN-BINDS-A-PATH-AND-A-PATH-IS-NOT-A-FILE`

**The two-call grant model proves the caller confirmed the same TARGET. Where
the target names something outside the process, that is strictly weaker than it
reads, and the gap is invisible.**

`writes.consume` refuses any token whose canonical target does not match the
one it was minted for. For every write this package had before 2026-09-04 that
was the whole story: the target WAS the content -- a post's words, a setting's
value -- so binding the string bound the act.

An upload's target is a PATH. The path is stable and the token matches and the
preview showed him a file, and in between -- `GRANT_TTL_SECONDS`, long enough
for a person to read a block and decide -- whatever sits at that path can be
replaced, edited, or finish being written. Every check in the chain passes and
different bytes leave the machine.

    THE FIX      `uploads.digest_of` -- a sha256 prefix read when the preview
                 is rendered, PRINTED in the block beside the size and the
                 extension, and re-read immediately before the browser is
                 handed the file. A mismatch is a refusal, naming both
                 readings so the person reading it can check.
    THE CONTROLS three mutations, each shown RED against a driven
                 `preview -> consume -> perform` on headless Chromium:
                 the comparison removed, the missing-digest check removed
                 (it must fail CLOSED), and the queue never populated.
                 Plus the positive control: an untouched file gets PAST the
                 gate and fails elsewhere, which is what proves the gate was
                 passed rather than skipped.

**THE STANDING RULE, and it generalises well past uploads: when a consent token
binds a NAME for something the process does not own, bind its CONTENT too.** A
path, a url, a row id, a file handle -- each is a reference whose referent can
change under a live grant. Ask of any new target kind: is the thing he approved
the thing the string names, or only where it lives? If the latter, the token is
one indirection short and something has to close it.

### 4.5 `BUILT-BUT-INERT` -- and this repo already had the guard

**`tests/test_reader_reachability.py::test_every_reader_is_reachable_from_the_tool_surface`.
Cite it. It is the check, and it is older than the argument.**

A reader added to `dom.py` that nothing calls -- directly or transitively from
`server.py` -- fails immediately, with:

    read_file_inputs is defined in dom.py and NOTHING calls it, directly or
    transitively, from outside dom.py. It cannot be exercised by any tool, so
    its tests certify a thing no caller can reach.

**IT FIRED ON `read_file_inputs` THE MOMENT THE FUNCTION EXISTED, before any
of its tests were written.** The wave that added it had just spent two
messages arguing the same objection in prose -- that a capability built and
left unreachable is not built -- and had not known a test already enforced it.
The fix was not to weaken the check: the reader was wired into
`linkedin_surface_census`, which is where it belonged and where it now makes
the file-input measurement one call wide.

**THE STANDING RULE: a reader is not finished when it works, but when a tool
can reach it.** Prose arguing that built-but-inert is a defect is weaker than
the check that says so on the same day. Before writing tests for a new reader,
run this file -- it costs a second and it fires before the tests it would
otherwise certify.

**AND THE GENERAL FORM, which is what earns this an entry rather than a note:
when you are about to argue a standard in review, look for the test first.**
It is faster, it does not depend on the reviewer being present, and where it
exists it has already decided.

### 4.6 `A-REDACTION-APPLIED-AT-ONE-SITE-AND-NOT-AT-ITS-TWIN`

**One tool payload blanked a member's name in one block and printed it in the
block beside it, because the two blocks took different paths to the same
records.**

`linkedin_surface_census` reports `control_shapes` (aggregated) and, from
2026-09-04, `file_inputs` (per-control). Both start from
`dom.read_surface_census`. Only the first went through
`shape.census_aggregate`, and the singleton redaction lives inside it:

    control_shapes   'Message Tamsin Stubworth'  ->  <redacted>
    file_inputs      'Message Tamsin Stubworth'  ->  'Message Tamsin Stubworth'

**THE TRAP IS THE NAME OF THE FUNCTION THAT LOOKS LIKE IT COVERS THIS.**
`census_shape` sounds like the redactor and is not -- it is a character and
length gate that returns anything short and plain VERBATIM, correctly, because
opaquing `Send` would cost the census its use. What catches a member name is
`census_href_identifies_entity` (any control linking to a person) and
`census_redact_rare` (a capitalised run in a shape seen exactly once). The new
block inherited the gate and missed both.

    THE FIX      call `shape.census_redact_rare(shape, 1)` on each emitted
                 record -- CALL it, never re-derive the rule, or the copy
                 drifts (see 1.3)
    THE CONTROL  two halves, and the second is the one that matters:
                 'Message Tamsin Stubworth' must become <redacted>, AND
                 'Attach a file for your draft conversation' must SURVIVE.
                 A fix that redacted every file-input name would pass the
                 first assertion and destroy the reader's only purpose.
    RED-PROOF    the redaction line replaced with `pass`, run AGAINST A COPY
                 with `dom.__file__` confirmed resolving under the copy first:
                 control PASS, mutant RED, restored PASS, live tree untouched.

**THE STANDING RULE: when you add a second way out of a data structure, list
every transform the FIRST way applies and show your path applying each one.**
Not "it goes through the shaper too" -- name them and check them off. A new
emission path inherits the transforms it happens to call and silently drops
every one it routes around, and the payload will contain both answers side by
side for anyone who looks.

**AND THE DOCUMENTATION HALF, because the code fix alone leaves the trap
armed for the next caller.** The fact now sits where a payload reader meets
it: `dom.read_surface_census`'s docstring names the two functions and says in
so many words that a caller emitting its records WITHOUT aggregating them must
apply `census_redact_rare` itself, and `linkedin_surface_census`'s docstring
says the same to a tool consumer. The sentence that had to go was
"the raw strings are discarded inside it" -- true of the unshaped value,
and read by everyone as redaction.

### 2.7 `A-CENSUS-ANSWERS-WHAT-BUILDS-A-URL-NOT-WHAT-OPENS-ONE`

**A construction site and a navigation site are different questions, and only
one of them is the boundary's.**

A read allowlist governs what the process may OPEN. So "does anything build
this url?" is the wrong question by one step -- it is answerable, it is
cheaper, and it is not the one the decision rests on. A url can be built and
never opened (an output field handed to a human), and a url can be opened
without being built anywhere visible (picked from a table, or a landed
redirect).

**BOTH TIMES THIS WAS ASKED ON 2026-09-04, THE TWO QUESTIONS GAVE DIFFERENT
ANSWERS, AND THE SECOND IS THE ONE THAT MATTERED:**

| narrowing | the census said | the navigation site said |
|---|---|---|
| `/in/<not-me>/details/` | 2 interpolated sites BUILD such urls | `linkedin_my_profile` navigates from `PROFILE_DETAIL_URLS`, a table of `/in/me/` literals -- **zero open it** |
| `/in/<not-me>/` | 5 interpolated sites BUILD such urls | every `goto` carrying `/in/` is `/in/me/` -- **zero open it** |

In both cases a ruling taken on the census alone would have been RIGHT BY
ACCIDENT: the builders were all output fields, and the navigation had already
been moved onto literal tables by an earlier wave. The reason was not
sufficient for the conclusion, and nobody would have known.

    THE INSTRUMENT   scripts/_probe_details_url_breadth.py, parsed not
                     grepped -- the allowlist entry it is about is a two-line
                     implicit string concatenation, and a grep over it
                     returned only the first line and misled a reviewer the
                     same day
    THE SECOND PASS  read the NAVIGATION site by hand: which table does the
                     tool pick from, and does `goto` re-check the landed url?
                     (It does not -- it asserts the REQUESTED url before
                     navigating, which is what lets `/in/me/` survive a
                     narrowing that removes the slug form it redirects to.)
    THE CONTROL      the census reports the total literals examined and how
                     many mention the marker, so a zero is legible: "0 hits
                     across 10854 literals in 55 files" is a finding, "0 hits"
                     alone is a broken parse

**AND A THIRD QUESTION HIDES BEHIND THE SECOND: what does the process assert,
the requested url or the landed one?** A narrowing is safe for a redirecting
address only if the answer is "the requested one". That was checked at both
assert sites (`browser.goto`, `writes._load`) rather than assumed, and it is
the difference between removing a dead pattern and breaking every self-profile
read in the package.

**THE STANDING RULE: before narrowing a boundary, ask all three -- what BUILDS
it, what OPENS it, and WHICH url the door is shown.** The first is a grep-like
question, the second needs a reader, and the third is a property of the door.

#### 2.7a The door's blindness is a LIABILITY in one place and LOAD-BEARING in another

`assert_read_url` sees the REQUESTED url and never the landed one. That single
property has opposite signs in two places in the same file, and a reader who
"fixes" it in one will break the other.

**LOAD-BEARING, here.** `/in/me/` redirects to his vanity slug -- the exact
shape the removed pattern was the only thing admitting. The narrowing is safe
ONLY because the door never sees where the navigation ended up.

**A LIABILITY, on `/messaging/`.** LinkedIn redirects `/messaging/` into one
conversation thread of its own choosing, measured twice. `readonly.py` records
what that forced, in its own words:

> leaving "/messaging/thread" forbidden while permitting "/messaging/" would
> have produced **a guard that forbids a destination it knowingly delivers you
> to -- a fiction, and a worse one than an honest permission, because the next
> reader would trust it.**

So BOTH forms had to go on the list. The blindness is why an honest boundary
there costs two entries instead of one.

**AND THE FILE ALREADY NAMES THE TRAP,** which is the part worth carrying: the
messaging entry says listing only the root would mean the server "routinely
sitting on a url its own allowlist does not cover -- **true today because the
landed url is not re-checked, and a trap the moment anybody adds that
check.**"

**THE STANDING RULE: adding a landed-url check is not a hardening, it is a
THIRD decision.** It would make `/messaging/` honest and would simultaneously
break every self-profile read, because `/in/me/` no longer has a pattern for
what it lands on. Anyone proposing it must re-answer the boundary for every
redirecting address at once -- and this register entry exists so they find that
out before writing the check rather than after.

### 4.7 `AIM-BY-THE-PROPERTY-NOT-BY-THE-LABEL`

**"The only file input in this dialog" is a PROPERTY. "The input labelled
`Resume`" is a GUESS. They look equally concrete in a report and only one of
them survives contact with the page.**

A survey of every committed capture found exactly one file input, in
`tests/fixtures/apply_modal_derived.html`, and read its accessible name as
`'Resume'`. Handing that string upward would have looked like a measurement.
It is not one: the fixture is DERIVED, its own header separates what was
measured from what was invented, and the name came from a
`<label for="resume">Resume</label>` the fixture author wrote so the file would
"answer to the recorded counts".

What IS measured about that modal is the COUNT -- 1 file input, page-level,
2026-08-24. So the two halves of the same record have different standing:

    the count       MEASURED   -> "the only file input in this dialog" holds
    the label       INVENTED   -> "the input named Resume" asserts a shape
                                  nobody has seen

**AND THE PROPERTY IS THE CHEAPER AIM ANYWAY**, which is what makes this a
pattern rather than a caution. A count of exactly one addresses the control
with no string at all, so it cannot be wrong about a name, cannot rot when
LinkedIn relabels the control, and needs no in-page comparison. The measured
half was the more useful half.

**THE CONTRAST CASE, from the same wave, so the rule does not read as "never
trust a name".** The post composer, read live on 2026-09-04, draws an
`Add media` button whose name came off LinkedIn itself and survives the census
shaping intact. That name is evidence. The difference is not the string; it is
where it was read.

**THE STANDING RULE: before aiming at a value, ask which half of the record
was measured.** A capture, a fixture and a docstring all present measured and
invented fields in the same typeface, and a derived fixture is BUILT to be
consistent with the counts -- so it will hand you a plausible value for
anything you ask it. Prefer the relation ("exactly one", "the only one named
as asked", "the one whose href matches") over the literal, and where you must
use a literal, cite where it was read.

**IT IS THE SAME MOVE AS EMITTING THE RELATION RATHER THAN THE VALUE**, which
this package already does for disclosure -- `_typeahead_gate` compares a needle
INSIDE the page and returns integers, and `census_aggregate` reports shapes and
counts instead of names. 4.7 is that discipline applied to AIMING instead of to
what is emitted, and the two reinforce: a server that will not emit a name is
a server that had better not need one to find a control.

---

### 4.8 `A-CARD-THAT-NAMES-TWO-PARTIES-NEEDS-A-POSITION-NOT-A-MENTION`

**Where:** `linkedin_server/shape.py`
`company_id_from_insight_cards`; `tests/test_company_id_resolver.py`.

**The guard:** the employer's numeric Page id is read off the canned
people-search link in a posting's Premium insights panel, and it is accepted
only if the card carrying it NAMES the employer the posting already
identified.

**Shown failing, on real markup, on the first run.** The name check was
written first as a MENTION -- "is the employer's name in this card's text".
LinkedIn's own sentence is

    <Employer> hired 6 people from <Other>. See all

and its href carries BOTH organisations, `currentCompany=<employer>` and
`pastCompany=<other>`. So "does this card mention X" is TRUE FOR BOTH, and the
resolver asked about `<Other>` returned `<Employer>`'s id -- with a `why`
string stating, correctly by its own lights, that the card named the company
asked about. Against the tracked fixture, not a constructed case.

**The mutation that kills it:** revert `startswith` to `in`:

    -    if not _WS.sub(" ", text).strip().casefold().startswith(wanted.casefold()):
    +    if wanted.casefold() not in _WS.sub(" ", text).casefold():

`test_the_other_company_named_on_the_same_card_resolves_to_nothing` reds.
Three further mutations were planted and all four were killed by their named
test, zero survivors, run in an isolated copy with
`linkedin_server.__file__` printed and asserted under it:
`_audit/_scratch/_mutate_company_id_resolver.py`, output beside it.

**THE LESSON, WHICH IS NOT ABOUT COMPANIES.** When one string names two
parties, a MENTION cannot attribute and a POSITION can. The fix is not a
cleverer matcher; it is noticing that the SOURCE already encodes the
attribution -- LinkedIn made the employer the subject of its sentence -- and
anchoring on that rather than on containment. Ask of any name check: *could
this text name somebody else too?* If yes, containment is measuring the wrong
thing, and it will be confidently wrong rather than silent.

**Its companion, and the reason both are here.** A related failure has the
same shape one level up: `dom.harvest_linked_cards` defaults to EIGHT
ancestor hops, and at eight this card's text becomes the whole insights panel
-- every organisation named anywhere on it. A containment check over that text
would pass for almost any name on the page. Measured at five depths and pinned
at three (`shape.COMPANY_ID_CARD_HOPS`), with the reading written on the
constant. This is `a-budget-is-not-a-containment-rule` again: a cap on how far
a walk climbs is not a rule about what it is allowed to absorb.

### 4.9 `A-GUARD-THAT-NEEDS-ADJACENCY-IS-DEFEATED-BY-INTERPOLATION`

**Where:** `tests/test_no_committed_identity.py`, `COMPANY_ID_SHAPE` --
`(?:/company/|currentCompany=|companyId=)(\d{3,})`.

**Shown failing.** A new test module was written with its urls built the
obvious way::

    HREF = f"...?currentCompany={EMPLOYER_ID}&pastCompany=26105338"

The identity guard swept the file -- it sweeps tracked PLUS
untracked-not-ignored, so the file was genuinely in scope -- and passed. It
passed because it found NOTHING TO CHECK: its pattern needs the parameter name
and the digits ADJACENT IN THE SOURCE TEXT, and the f-string had put an
expression between them. **A green that means "no match" is indistinguishable
from a green that means "declared and verified", and this file's whole job is
to tell those apart.**

**The control that proves it now speaks.** Append a comment carrying the
parameter name and six digits with nothing between them -- the literal is NOT
written out here, for a reason two paragraphs down -- and re-run: the guard
reds on
`test_no_tracked_file_carries_a_real_identifier[tests/test_company_id_resolver.py]`
with `assert 1 <= 0`. Before the url was spelled out as a literal, planting a
bare `31415926` and a bare `9876543210` in the same file changed NOTHING --
which is the measurement that found this, and it is worth repeating that the
plant that finds a blind spot is the one that looks like the real thing rather
than the one that looks alarming.

**AND THIS ENTRY WENT RED ON ITSELF, WHICH IS THE BEST EVIDENCE IN IT.** The
first draft quoted the control verbatim. `_audit/INSTRUMENTS.md` is a tracked
file, the guard sweeps it like any other, and the quoted control is a real
match with an undeclared value -- so the paragraph explaining the check FAILED
the check, inside the same test run that was meant to certify it. Nothing was
wrong with the guard; the documentation was a live instance of what it hunts.
Declaring the throwaway in `SYNTHETIC_IDS` would have "fixed" it by making the
register a place where identifiers get waved through, so the literal is
described instead. **A register of failing-proofs has to be sweepable on the
same terms as the code it describes.**

**The fix is in the TEST, not the guard, and deliberately.** The url is now a
literal and the id is parsed back out of it (`EMPLOYER_ID = parse_qs(...)`),
with `test_the_pinned_href_is_the_fixtures_own` holding the literal to the
tracked capture so it cannot go stale. Widening `COMPANY_ID_SHAPE` to chase
interpolations would make it match `currentCompany={` and start reporting
variable names as identifiers.

**WHAT WAS NOT DONE, stated so nobody reads this entry as closed.** A census of
the same shape found EIGHT tracked sites putting a value next to `/company/`
through a variable. Six interpolate a SLUG, which this digits-only pattern
would never match anyway and which are therefore not instances. **Two are
numeric ids and are real instances:**

    tests/test_unfollow_fixture.py:250   f"/company/{ANCHOR_ID}/"    ANCHOR_ID = "902611"
    tests/test_writes.py:4157            "/company/" + FOLLOWED_COMPANY + "/"

Neither is a live red -- both values are declared in `SYNTHETIC_IDS` and both
appear adjacent to `/company/` inside a tracked fixture, so the guard checks
them THERE. But it does not check them at these sites, and it cannot tell you
which of the two situations you are in.

**One value in the same neighbourhood is invented and undeclared and nothing
can see it:** `tests/test_writes.py:83` `UNFOLLOWED_COMPANY = "7777777"`. Seven
sevens is self-evidently constructed, so this is not an incident -- it is a
demonstration that the guard's coverage is decided by ADJACENCY rather than by
what a file contains.

The general check that would catch the class: **for each declared synthetic id,
assert the guard actually MATCHES it somewhere.** A declaration nothing matches
is either a stale entry or a blind spot, and both are worth knowing. Its
mirror, harder and more valuable: **for each id-shaped literal in a tracked
file, assert some pattern binds it.**

---

## 6. The search-appearances reader, and the two rules that are not one rule

Added 2026-09-05 by the search-appearances wave. **APPENDED, not inserted** --
see this file's preamble; find these by NAME.

The instrument is `dom.read_search_appearances` plus its pure helper
`dom._search_appearance_labels`, both in `linkedin_server/dom.py`, over
`tests/fixtures/search_appearances_synthetic.html`. The selectors live in
`tests/test_search_appearances.py`.

**THE HONEST LIMIT GOES FIRST, because it changes what these entries certify.**
The fixture is SYNTHETIC. Nobody in this repository has opened a
search-appearances page. These eight proofs establish that the reader REFUSES
what is put in front of it; they establish NOTHING about whether it reads the
real surface. A refusal proven over an invented page is in the same family as
an instrument that returns zero because it cannot see the thing -- if it is
ever quoted as evidence about the live page, that is the defect, and this
paragraph is where a reader is told so.

Eight mutations were planted, one at a time, in a scratch copy of
`linkedin_server`, `tests` and `pytest.ini`, with a guard asserting
`linkedin_server.__file__` resolved under the copy before every pytest run --
ten runs, zero WRONG TREE. Each was restored by re-copying that one file from
the live tree, and the live `dom.py` and `readonly.py` were diffed
byte-identical against the restored copies at the end. Baseline and final
control both 24 passed.

The run's own `RESULTS.md` was written to a session scratch directory outside
this repository and **is not durable** -- its path is deliberately not quoted
here, because `test_no_committed_identity` refuses a user path in a tracked
file and it is right to: an absolute path under a home directory carries the
account name. The table below is the record. If it disagrees with anything,
re-plant the mutations rather than hunting for that file.

| # | mutation | selector that died | what came back |
|---|---|---|---|
| M1 | `SEARCH_APPEARANCES_LABELLED_PAIRS = 2` -> `40` | `test_no_third_party_string_reaches_the_output` | RED -- leaked `Rivermouth` |
| M2 | the entity gate -> `if False:` | `test_an_entity_linked_label_is_refused_whatever_it_says` | RED -- got `['Hillcrest']` |
| M3 | `census_redact_rare(value, counts[value])` -> `value` | `test_a_singleton_two_capital_word_label_is_redacted` | RED -- got `['Northgate Analytics']` |
| M4 | `!= "no"` -> `== "yes"` | `test_an_unwalked_row_is_treated_as_linked_and_not_as_unlinked` | RED -- got `['Hillcrest']` |
| M5 | `const PERSON = /\/in\//` -> `/\/nobodyhere\//` | `test_the_person_anchor_count_is_non_zero_on_a_page_with_a_member` | RED -- `0 >= 1` |
| M6 | `SEARCH_APPEARANCES_LABELLED_PAIRS = 2` -> `0` | `test_the_headline_and_delta_are_readable` | RED -- headline went blank |
| M7 | delete the allowlist pattern | `test_the_address_this_reader_names_is_the_one_the_boundary_admits` | RED -- `is_read_url` False |
| M8 | that pattern -> `/analytics/[a-z-]+/?$` | `test_the_neighbours_of_that_address_are_still_refused` | RED -- 1 of 7, on `/analytics/creator/` |

### 6.1 What M1 and M3 prove that neither proves alone

`Rivermouth` is why the fixture has a keyword panel at all. It is ONE
capitalised word, seen ONCE, in a row carrying no anchor -- so
`census_redact_rare` cannot touch it (its own docstring puts the run length at
two) and `census_href_identifies_entity`'s sibling rule has no link to key on.
**Neither redaction rule can reach it.** Only the in-page withholding does.

Before that row existed, every breakdown row in the fixture was inside a
company link, so killing ONE guard still left the other holding and the
mutation came back green. **A fixture on which two guards overlap on every row
cannot show either of them failing** -- it certifies the pair and says nothing
about the members, which is the confidence-at-scale this register exists to
prevent. The row was added for that reason and is documented in the fixture's
own header.

### 6.2 M4 and the extra check: two states of one field, kept apart

M4 was run with a SECOND selector,
`test_an_entity_linked_label_is_refused_whatever_it_says`, which **stayed
GREEN**. That is the point of the pair. `entity_linked` has three values, and
`unwalked` means the ancestor walk ran out of hops rather than reaching the
page root having found nothing.

* M2 (`if False:`) breaks the `yes` case; the `unwalked` selector also dies.
* M4 (`== "yes"`) leaves `yes` correct and breaks `unwalked` alone.

Two mutations, two different deaths, one green cross-check. Without it, two
tests that both go red under every mutation are one test with two names. **A
budget on how far a search goes is not a rule about where it may stop**, and
this is the check that keeps the difference real rather than commented.

### 6.3 M6 is the control-for-the-control, and it is the one worth copying

Every other entry here proves a guard can REFUSE. M6 proves the suite notices
when the reader goes BLANK: the labelled-pair budget is set to zero, the
reader emits no labels at all, and every redaction test in the module still
passes -- because a reader that says nothing leaks nothing.

`test_the_headline_and_delta_are_readable` is the only thing standing between
that state and a green suite, and under M6 it went RED. **A privacy test suite
with no positive-reading control is satisfied by an instrument that has
stopped working**, which is this project's most expensive recurring defect
wearing its most flattering costume. Any future reader shaped by subtraction
needs one of these.

### 6.4 M8, and why the near-miss list is parametrised

`/analytics/[a-z-]+/?$` is the widening a future reader is most likely to
write -- it looks like tidying and it admits `/analytics/creator/` and every
other page in that tree. It failed exactly ONE of seven parametrised
neighbours while the other six still refused, which is what tells a real
narrowing from a test that would have gone red at anything.

The seventh case is `/search/results/people/?keywords=x`, and it is in that
list on purpose rather than for symmetry: this whole reading exists to inform
a ruling on people search, and the gate in
`_audit/2026-08-30-linkedin-nine.md` forbids one load of the page under
consideration being the evidence that authorises it. The test asserts the
surface stayed shut.

### 6.5 The attribution probe, which is an instrument and shipped with a control

`_audit/_scratch/_probe_which_refreeze_carries_my_line.py` answers "does this
frozen digest cover this line" by removing the line from the source text IN
MEMORY -- `readonly.py` is never written, so a concurrent writer cannot be
clobbered -- and recomputing. It found that the 2026-09-05 re-freeze
`9d21c894b13316f7 -> 6f82ef147356ce5d` covers THREE allowlist additions while
its written entry names two.

**Its control is the entry condition:** removing a substring that appears
nowhere drops zero lines and moves no digest. Without that line, "the digest
changed" would be a fact about the removal machinery rather than about the
line, and three matching moves would prove nothing. Declared DISPOSABLE as a
one-off; the method -- *delete-and-recompute to ask what a digest covers, with
an absent-needle control* -- is the part worth keeping.

## 7. The groups/events wave, 2026-09-05

Added by the groups-events wave. **APPENDED, not inserted** -- see this file's
preamble; find these by NAME.

Two instruments, both shown failing before they were believed. The transcripts
are `_audit/_scratch/_redproof-corpus-sweep.txt` and
`_audit/_scratch/_redproof-membership-row.txt`. Both runs asserted
`linkedin_server.__file__` under the scratch copy AND the repo path absent
before any mutation was planted, and both finished on a clean control run.

### 7.1 `scripts/_probe_membership_signal_in_corpus.py` -- a NEGATIVE reading with two controls

Sweeps every HTML document this repository holds for six group and event route
needles. Its answer -- ZERO across 30 documents and 2522736 characters -- is
what established that no offline route to the groups/events precondition
exists, and it is worth having only because of the controls.

**THE MUST-FIRE CONTROL IS `/company/`, and it is not decoration.** It has to
be non-zero somewhere, because `linkedin_followed_companies` ships and reads
exactly that data and `manage_pages_following.html` is a tracked capture of the
surface it reads. A sweep reporting zero groups AND zero companies has measured
its own blindness. The second control runs the other way: a needle nobody has
ever written must find nothing, or the matcher is wrong rather than the corpus
rich.

| # | mutation | what came back |
|---|---|---|
| M1 | the must-fire control's regex -> a string that cannot match | RED -- MUST FIRE 0, FAIL, exit 1, and the verdict says the target counts are not a reading about memberships |
| M2 | `CORPUS_DIRS` -> a directory that does not exist | RED -- "NO DOCUMENTS FOUND", exit 1 |
| M3 | the must-stay-silent control's regex -> `a` | RED -- 30583 hits, FAIL, exit 1 |
| M4 | ONE synthetic file added to the corpus carrying a group href | GREEN AND DIFFERENT -- groups-href 1, groups-path 1, both controls still PASS, verdict switches to the "an offline route MAY exist" branch |
| -- | final clean control run | groups/events 0, company-href non-zero, needle 0, both controls PASS |

**M4 IS THE ONE THAT MAKES THE ZERO READABLE.** M1 to M3 prove the instrument
can DIE. Only M4 proves it can SEE -- that a real group signal in the corpus
would change the answer. A sweep proven only to fail is still consistent with
one that never finds anything, and "zero from an instrument that cannot see the
thing" is the class this register exists to keep out.

**A CORROBORATION THAT WAS NOT PLANNED.** The proof ran in a copy of
`linkedin_server`, `tests`, `scripts` and `pytest.ini` -- and NOT `_audit`. Its
control read 82 where the live tree reads 90. The difference is exactly the 8
company anchors in the one raw `_audit` capture that survives on disk, so two
independently-derived numbers reconcile to the document. The gap was a fact
about the copy's scope, and it is recorded because a number that differs
between two runs is normally the first sign of a stale reading.

### 7.2 `shape.membership_row` -- and the mutation that UNDER-KILLED

The per-record emission gate for a groups reader, over
`tests/test_membership_row.py`. It exists because a per-record path inherits
NEITHER census protection: `census_shape` is a length-and-charset gate, and
`census_redact_rare` needs a COUNT so it lives inside aggregation.

| # | mutation | what came back |
|---|---|---|
| M1 | delete the `if foreign:` branch | RED -- 5 failed |
| M2 | delete the name substitution check | RED -- 5 failed |
| M3 | gate on `census_href_identifies_entity` instead of on which entity kind | RED -- 14 failed |
| M4 | hard-code the foreign set to 2 of the 4 markers | RED -- 3 failed, exactly the newsletter and school rows plus the derivation test |
| -- | final clean control run | 24 passed |

**M1 UNDER-KILLED ONE NAMED TEST, AND THAT IS THE ENTRY WORTH READING.**
`test_a_refusal_returns_no_fragment_of_what_it_refused` was expected to die
with the branch and did not. Diagnosis, taken by reading the test rather than
by adjusting the mutation: its input was a plain `/in/` href, which with the
foreign branch deleted STILL refuses -- it falls through to the group-marker
check. **So the test passed against a guard with its first branch removed. It
was asserting the refusal SHAPE and nothing at all about the branch it appeared
to protect.**

The remedy is the input, not the assertion. It now uses a url where the foreign
branch is the ONLY thing refusing -- a group url carrying a member path in its
query -- with the old input kept as a second case, because the two prove
different refusal paths. Verified sensitive afterwards: with the branch
neutralised, that input publishes a name verbatim.

**THE GENERAL FORM, which is the part to carry away.** A mutation that fails to
kill a test is not a weaker result than one that kills it -- it is a DIFFERENT
result, and it is about the TEST. The instinct is to conclude the mutation was
too small. Here the mutation was exactly right and the test's INPUT was chosen
from its author's model of the risk rather than from the branch structure. That
is the third time this project has caught a probe set that agreed with its
author.

### 7.3 M3 is a control for a failure mode, not just a mutation

`census_href_identifies_entity` returns True for a group href -- the marker was
added to that tuple on 2026-09-04 -- so a reader gated on the shared predicate
refuses EVERY membership row and returns an empty list. **That empty list is
indistinguishable from "he belongs to no groups"**, which is the exact question
the whole wave exists to answer.

M3 is therefore not testing a typo. It is testing that the suite can tell a
correct empty answer from a blind one, and its blast radius says it can: 14 of
24 tests died, including two of the suite's own mutation-proofs, because they
depend on a group row publishing as their precondition. A suite where that
mutation killed only one or two tests would be a suite that could ship the
blind zero.

### 7.4 A design decision a test forced, recorded because the test is the reason

`membership_row` first published `census_substitute(href)` as its `href_shape`.
`test_the_consumers_of_this_predicate_are_the_ones_that_were_considered` went
red on the new caller, and the entry it already carries is fatal to that
design: **a bare member token in a query survives those substitutions**, since
`/in/` is the only member shape they know. So
`/groups/<id>/?invitedBy=<token>` would have shaped to
`/groups/<group>/?invitedBy=<that same token>` and published it.

The fix is the closed-vocabulary conclusion `linkedin_connections` reached
after two filters that each looked right: the href DECIDES and is never
EMITTED; what is published is a module literal. An arbitrary string that never
crosses cannot carry an identifier.

**THE INSTRUMENT HERE IS THE ENUMERATION TEST, and this is its fifth catch.**
It is not a boundary and it publishes nothing; its whole function is to make a
new caller be CONSIDERED rather than inherited. On this occasion the
consideration changed the code. `tests/test_membership_row.py` now rebuilds the
leaky first version from the shared predicate and asserts it still leaks, so if
that predicate ever learns the bare-token shape the decision is revisited
deliberately instead of outliving its reason.

## 8. The groups/events precondition wave, 2026-09-05 (second entry)

**APPENDED, not inserted.** Three instruments from the run that answered the
precondition. Section 7 above holds the two written before the browser freed;
these are the three the live read produced, and each is here for a different
reason.

### 8.1 A FAILED CHEAP ROUTE, KEPT RATHER THAN DELETED

`read_surface_census` returns a CONTAINER per control. If a member's own groups
and LinkedIn's suggestions sat in different containers, the split would fall out
with no name ever crossing -- the cheapest possible answer, and the first thing
to try.

**MEASURED: it does not.** 10 of 10 group-marked controls and 54 of 54
event-marked controls report `container: none`, one distinct container each.

**THIS IS AN INSTRUMENT AND NOT A NOTE.** It is in
`scripts/_probe_groups_events_capture.py`, it runs on every invocation, and it
prints the container tally whether or not it separates anything. A negative that
saves the next person the same hour is worth its lines, and a negative kept only
in prose is one somebody re-derives.

Its control is the dark-mode surface at 20 controls, read in the same session.
A container tally from a page that had not arrived would be a fact about the
run.

**AND IT REFUSES TO RUN IN LAUNCH MODE.** `LINKEDIN_CDP_ATTACH=1` is asserted
before any session is opened, because a launch-mode session would open a second
Chrome on the operator's real profile. The refusal was SHOWN FIRING before the
real run rather than assumed to work.

### 8.2 THE RELATIVE-HREF DEFECT, AND WHY IT IS THE THIRD OF ITS KIND THIS WEEK

`scripts/_probe_membership_sections.py` first matched anchors with an ABSOLUTE
pattern -- `linkedin\.com/groups/...`. On the real captures that found **5 of
the 10 group links and ZERO of the 54 event links**, because both pages write
RELATIVE hrefs.

**THAT EXACT HAZARD IS DOCUMENTED IN THIS PACKAGE, AT ITS OWN SITE.**
`census_href_identifies_entity` explains in its body why it uses CONTAINMENT
rather than `startswith`, and names the measurement behind it: LinkedIn writes
member links both ways on one page, so an anchored check caught the relative
form and let the absolute one through.

**Reading that comment did not prevent the same mistake on two more surfaces.**
What caught it was the control. This is the third instance this week of
documentation losing to a control -- the others being the `<opaque>`
half-applied-fix note, which failed to prevent the same error on two consecutive
days, and the `--stat` warning in the push-freeze file.

**THE ENTRY IS THEREFORE NOT "USE CONTAINMENT".** It is: a hazard that has
already been measured once and written down at its own site will still arrive in
the next instrument, so the next instrument needs a CONTROL rather than a
reader who has read the comment.

### 8.3 THE CROSS-INSTRUMENT CONTROL, WHICH IS THE PATTERN TO COPY

`_probe_membership_sections.py` parses HTML with regex. `read_surface_census`
walks the live DOM. **Two different instruments over one page**, so their
anchor totals must agree:

    groups   parsed 10, census measured 10   AGREE
    events   parsed 54, census measured 54   AGREE

On the first run they did not agree -- 5 against 10, and 0 against 54 -- and the
probe printed **THE TALLIES ABOVE ARE VOID** and returned 1, rather than
printing a plausible section split that happened to be built from half the data.

**THAT IS THE PART WORTH COPYING.** A 5-of-10 result is not obviously wrong: it
would have produced a clean-looking table with two sections and a sensible
story. The only thing standing between that table and this register was a number
taken by a different instrument in the same session.

**THE SECOND CONTROL RUNS THE OTHER WAY** -- an `<h9>` heading pattern that
cannot match anything must find nothing, or the matcher is over-broad rather
than the page rich. Both directions, both on every run.

**AND ITS REDACTIONS ARE FED A REAL COUNT.** Headings and control labels pass
`census_shape` and then `census_redact_rare` with the number of times that
string occurs in the document -- not a guess, not 1. That is the shipped rule
applied where it is correct, on a path that emits per record, which is the gap
`shape.membership_row` exists to close elsewhere. It is visible working in the
output: one events heading came back `<redacted>` and every group name in the
control labels did.

### 8.4 WHAT THE THREE OF THEM ANSWERED

Two independent signals agreeing: five distinct group identifiers under a
non-suggestion heading, disjoint from five under a suggestion heading, each
carrying a per-row management control the suggestion rows lack -- measured at
two window sizes with the same split.

Recorded in full, with what is MEASURED separated from what is READ, in
`_audit/2026-09-05-groups-events-precondition.md`.

## 9. The newsletter-surface wave, 2026-09-05

Added by the newsletter-surface wave. **APPENDED, not inserted** -- see this
file's preamble; find these by NAME.

Three instruments. The RED/GREEN transcript for the two guards is
`_audit/_scratch/_redproof-newsletter-guards.txt`: four guards, each shown
GREEN and then shown RED under a planted mutation, in memory, with nothing on
disk written.

### 9.1 `scripts/_probe_newsletter_routes.py` -- the route table for a blocker whose surfaces are all dead

Twelve candidate addresses through `readonly.assert_read_url`, with three
must-allow and four must-refuse controls, one of the four refused by a
SUBSTRING rather than by a missing pattern. **The substring control is the one
that earns its place**: without it a gate that refuses everything and a gate
that refuses this family in particular produce the same clean table.

**WHAT IT FOUND THAT THE CENSUS COULD NOT.** Two of the thirteen newsletter
rows resolve to the SAME address as two others, which is how `M C80` was found
to duplicate `N 55` + `N 56` and `P L4` to duplicate `M C83`. Neither slice
flags either pair. **A route table is a duplicate detector; a capability census
is not, because two rows written from two help articles look different until
you ask where each one goes.**

**AND IT FOUND A ROW COSTED AGAINST AN ADDRESS IT MAY NOT USE.**
`/article/new/` is ALLOWED at HEAD and `/article/new/?isNewsletter=true` is
refused FOR THE QUERY STRING ALONE. So `M C50` "create a newsletter" may need
no boundary change at all. That is reported as a hypothesis with the read that
settles it, not as a move -- the same discipline the fourteen-row route audit
used.

**CORRECTED BY:** `_audit/2026-09-05-the-newsletter-create-route.md` -- the hypothesis above, that `M C50` may need no boundary change because `/article/new/` is already allowed, is refuted by a third address the live page draws.

The live newsletters
page draws `/article/newsletter/new/`, which
`readonly.is_read_url` refuses. The measurement in that paragraph stands and
only its inference falls, which is why this is a back-pointer rather than a
rewrite. The prescribed settling read -- re-censusing `/article/new/` with its
menus pressed -- is also superseded: it costs a composer load that may autosave
a draft, and the page answered the question from the outside for nothing.

**THE STANDING TRAP IT PRINTS IN ITS OWN OUTPUT: ALLOWED IS NOT SERVED.**
`/in/me/details/interests/` is on the allowlist, was admitted for this
blocker's precondition, and REDIRECTS. A route table that did not say so would
be read as a list of pages.

### 9.2 `linkedin_server.shape.subscription_row` -- the gate that must NOT reuse its sibling's rule

`tests/test_subscription_row.py`, 11 tests, three of them planted mutations.

**THE MUTATION THAT MATTERS IS NOT A DELETION.** It is
`membership_row`'s own rule -- publish the name as written when the identity
substitutions leave it unchanged -- applied here. That rule is correct for a
group and unsafe for a newsletter, and the difference is MEASURED::

    census_substitute("Weekly Notes by Savita Krishnan")
        -> "Weekly Notes by Savita Krishnan"     UNCHANGED

A person's name carries no urn, no `/in/` path, no possessive and no six-digit
run, so nothing in that check can see one -- while a newsletter's title and
slug routinely ARE one. A reader generalising the group gate would write
exactly this mutation and it would look like a gate doing its job.

**EACH MUTATION'S INPUT WAS CHOSEN FROM THE BRANCH STRUCTURE, NOT FROM THE
MODEL OF THE RISK**, which is this project's 2026-09-05 law one level down:

* the foreign-marker branch is NOT testable with a bare `/in/<member>/` href --
  with the branch deleted that input falls through to the newsletter-marker
  check and is refused THERE, same verdict, different reason, mutation
  survives. What needs the branch is
  `/in/<member>/recent-activity/newsletters/<newsletter>/`, a MEMBER'S OWN
  newsletter tab, which carries both markers at once;
* the constant-href rule is NOT testable with a plain newsletter href -- it
  shapes to the constant and the mutation is byte-identical. What needs it is
  `?authorProfile=<a bare member token>`, which survives the substitutions
  because `/in/` is the only member shape they know.

**AND THE FINDING IS BIGGER THAN THE GUARD. The same hole is in the group
gate**: a group named after a person passes `membership_row`'s name check for
the identical reason. The base rate is lower; the mechanism is the same. Owner
by artifact -- `shape.membership_row`, `tests/test_membership_row.py` -- is the
groups-events wave, so it is reported rather than fixed here.

**THE LIMIT IS ASSERTED IN THE SUITE RATHER THAN CONFESSED IN A DOCSTRING.**
`census_redact_rare` is a CAPITALISED-RUN rule, not a name detector:
`notes by alex` survives it.
`test_the_redactor_is_a_caps_run_rule_and_NOT_a_name_detector` pins that, and
tells a future reader to re-measure and rewrite rather than delete if the floor
ever rises. This package has no instrument that can decide whether a string is
a person's name, and that is a finding, not a TODO.

### 9.3 `_audit/_scratch/_probe_newsletter_refreeze_attribution.py` -- a stronger attribution than "it moved"

The variant of the search-appearances removal control that handles the
MULTI-LINE `re.compile` construct: the sibling probe filters on the call and
the needle appearing on ONE line, and dropping only the pattern line would
leave a bare `re.compile()` behind -- a different edit, not a removal. This one
walks out to the enclosing construct and ASSERTS the shape before deleting
anything, so a layout change cannot make it silently delete the wrong lines.

**IT PRODUCED THE STRONGEST FORM OF THIS EVIDENCE THIS PROJECT HAS RECORDED:**

    pinned, and live on disk                     a8ea5dcf4f8b3d52
    without the newsletters root                 6f82ef147356ce5d   COVERED
    without the Pages sibling                    052961dfb7a8ed83   COVERED
    CONTROL: without a needle no line carries    a8ea5dcf4f8b3d52   0 lines

The tree MINUS this wave's line hashes to EXACTLY THE PREVIOUSLY PINNED VALUE.
"A digest that moves when a line is removed covers that line" proves the line
is in there; this proves it is the ONLY allowlist change in the tree, so no
neighbour's uncommitted work is riding inside the re-pin. **In a tree several
waves are writing, that is the difference between an attribution and a
coincidence.**

### 9.4 A claim NOT made, recorded because the omission is the instrument

Every earlier re-freeze in `tests/test_readonly_boundary_invariant.py` verifies
its digest under Python 3.13 AND 3.10 before writing it down. **This box has no
3.10** -- measured, not assumed: the four sibling venvs under `mcp-servers/`
are all 3.13.14 and there is no `py` launcher. The 3.10 reading exists and is
CI's (`ubuntu-latest` x 3.10 is a matrix cell), so the entry says ONE
interpreter and names where the second lives.

Writing "verified under both" would have cost nothing, matched every
neighbouring entry, and been false. A register whose entries are shown failing
is worth nothing if its prose is not held to the same bar.

---

## 10. The LOAD A probe, and the failure it was caught in

Added 2026-09-05 by the search-appearances wave. **APPENDED, not inserted.**

`scripts/_probe_search_appearances_live.py` -- two loads of his own
search-appearances page through `dom.read_search_appearances`, attach mode, no
profile lock. Record: `_audit/2026-09-05-search-appearances-load-a.md`.

**DECLARED DISPOSABLE AS A PROBE.** It answered one question once and the
answer is written down. What is NOT disposable is the shape of its defect.

### 10.1 A verdict function is an instrument, and this one failed on live data

Its `verdict()` printed, on reading 5 member links: *"the record does not
merely count, it NAMES. The emission is identifying."*

`anchors.person` counts `/in/` hrefs inside `main`. Five is a true count of
member links. It does not establish what they point at -- the searchers, a
"people also viewed" rail, and **his own nav link** all produce that number.
An integer answering *"are there member links here"* was read as answering
*"does the record name the searchers"*.

**IT WAS NOT CAUGHT BY A MUTATION. It was caught by reading the output against
the question.** Every guard in section 6 was red-proofed; this function was
not, because it emits prose rather than a value an assertion could pin. That
is the gap worth carrying forward: **the reading half of a probe gets the same
scrutiny as the measuring half, and it is the half no mutation test reaches.**

The pattern that would have prevented it, and it is already this repository's
own: a count is not the property. `linkedin_send_message`'s own documentation
says *"A COUNT IS NOT THE PROPERTY"* about committed recipients. The same
sentence was true here one surface over and nobody carried it across.

### 10.2 The two-readings rule earned its keep

Both loads returned identical values in every field -- 108, 13, 5, 0, 18,
2005 chars. That is what makes them a measurement rather than a sample, and it
answered a second question for free: **the badge question the census key's own
comment leaves open.** Nothing observable was spent between the loads.

Had the two disagreed, the probe says so and claims nothing -- the branch
exists and is the reason the numbers above can be quoted.

### 10.3 What the reader's conservative branch cost, measured

Both metric labels returned `<redacted>` because `entity_linked` came back
`unwalked`: the six-hop ancestor walk did not reach a page root, and anything
but a flat `no` costs the label. The numbers are proven and their captions are
not.

**This is the failure the constant's docstring predicted in advance** -- *"a
visible miss, which is the failure to have"* -- and it fired on the first live
run. Recorded because the obvious repair is wrong: raising the hop budget
makes the walk reach `main`, which contains every link on the page, and then
EVERY label is redacted. The fix is a capture of the real DOM shape.

And one thing the live run did NOT exercise: `pairs_withheld` was 0. Only two
numberish pairs exist on that render, so **the primary defence -- withholding
the label in the page -- was never exercised against live markup** and remains
proven only against the synthetic fixture.

### 9.5 The enumeration guard caught this wave too, and it changed the code

Added after 9.2 rather than folded into it, because the entry above was written
before the catch and rewriting it would erase the sequence.

`tests/test_urn_substitution_covers_the_class.py::test_the_consumers_of_this
_predicate_are_the_ones_that_were_considered` went RED on
`shape.subscription_row`. **Second catch in two days, and the second time the
consideration it forces changed the function** rather than being written down
and waved through.

**WHAT IT FOUND.** `subscription_row` called `census_substitute` twice and the
second call was a PUBLISHER -- the first caller in this package to emit that
predicate's raw output from a per-record path. The href call was already safe:
it decides only, and the emitted href is a module literal, for the reason the
same file records -- a bare member token in a query survives these
substitutions, measured on this very shape,
`/newsletters/<slug>/?authorProfile=<token>` shaping to
`/newsletters/<newsletter>/?authorProfile=<that same token>`.

**THE FIX** is `census_shape`: the same substitutions PLUS the length and
charset gate, so an uncertifiable title comes back `<opaque>` -- a refusal that
keeps its marker -- instead of being emitted. Measured identical on every
title the module's tests carry and different exactly where it should be. Both
uses are now REFUSAL TESTS, so a widening of the urn pattern cannot move what
the function publishes: structural rather than argued.

**AND THE PART WORTH KEEPING IS WHY A TARGETED RUN COULD NOT HAVE FOUND IT.**
This wave ran `test_shape.py`'s neighbours and `test_membership_row.py` -- which
NAMES this guard in its own docstring -- and still missed it, because the guard
lives in a third file and fires on *somebody added a caller*.

> **A guard that fires on a NEW CALLER cannot be found by running the tests of
> the thing you added.** It is not in your file, not in your feature's file,
> and not reachable from either by reading. Only the full suite reaches it.

So a targeted set is a sound check for what a change BREAKS and an unsound one
for what a change JOINS. Anything adding a caller to a shared predicate,
registering a tool, or extending an enumerated family owes the suite a full
run before it commits -- or it is relying on the next wave's run to find it.

### 9.6 A shared-tree suite run over-reported the red count by 150 percent

The push-freeze file already requires the gate to be a
`git clone --no-hardlinks` rather than a worktree. **What was not on the record
is the size of the error, and it is bigger than "a bit noisy".** Measured today,
three runs of the same suite:

    SHARED TREE, HEAD moving under the run   10 failed, 4040 passed  29:37
    CLEAN CLONE at that HEAD                  4 failed, 4043 passed  25:33
    CLEAN CLONE one commit later, targeted    3 failed,  261 passed

**SIX OF THE TEN DID NOT EXIST.** Four waves committed during the 30-minute run;
pytest imports from the WORKING TREE, and the working tree moved. The six named
real files with real-sounding assertions -- a publish-post audience guard, a
server-surface registration, three staleness tests, an emission-point
declaration -- and every one of them passed when its file was run directly.

**THE COST IS NOT THE NOISE, IT IS THE ROUTING.** A wave clearing that queue
would have sent six owners to look at nothing, and the push-freeze file's own
rule -- sort a red queue by WHAT THE ASSERTION IS ABOUT before clearing it --
does not help here, because the assertions are about exactly what they say. The
only thing that separates a phantom from a red is WHERE the suite ran.

**THE TELL, so it can be caught without a 25-minute clone:** a failure that
passes when its file is run alone, in a tree with live writers, is a phantom
until a clone says otherwise. Run the file directly FIRST -- it costs seconds --
and only clone for the ones that survive that.

**AND THE COROLLARY FOR REPORTING:** a shared-tree run's count is not a gate
reading and must never be relayed as one. State the tree, not the SHA; and if
the tree had writers, state that too, because the number is about them as much
as about the code.

### 9.7 The same hole, and NOT the same remedy -- groups-events measured it

Appended because 9.2 above is a STANDING INSTRUCTION and is one inference away
from being wrong. It reports that `membership_row` has the same defect as the
newsletter case -- true, confirmed by its owner -- and a reader will infer that
the newsletter fix transfers. **It does not, and the counter-measurement is
theirs rather than mine:**

    "Node.js Developers"     -> <redacted>
    "Node Developers India"  -> <redacted>
    "Savita Krishnan"        -> <redacted>

Every plausible GROUP name is a run of two or more capitalised words, so
unconditional `census_redact_rare` blanks the payload along with the leak and
the reader degenerates into a count. A newsletter TITLE keeps a readable shape
through the identical rule -- `<redacted> by <redacted>` still says the thing is
authored -- which is why redact-always is right for `subscription_row` and wrong
for `membership_row`.

**SO THE SHARED FINDING IS THE MECHANISM, NOT THE FIX.** They declared the
limit instead: the docstring records it with the measurement, one test publishes
the person-named group and asserts it ships (a known defect recorded so that
FIXING it turns a test red rather than passing in silence), and a second
measures the unconditional redaction blanking three real group names so the
trade gets revisited if it changes. Nothing consumes `membership_row` yet, so
the hole is real and not live, and both halves are in one sentence. What would
close it is a name-free reader, which is a ruling and is on the lead's desk.

**THE GENERAL FORM, which is why this is in the register and not only in a
commit:** two functions can share a defect and not share a remedy, because a
remedy is judged against what the payload is FOR. Handing a peer your fix along
with your finding invites them to adopt a trade they never measured. Hand over
the measurement and let them take their own -- and when they decline it, that is
a result, not a disagreement.

**AND ONE ROOT CAUSE OF THEIRS WORTH STEALING.** Three of the four
`test_navigation_is_never_derived` findings against their files had a SINGLE
cause: `_relation` had locals named `before` and `after`, and that guard tracks
tainted names ACROSS A MODULE rather than per scope, so those names were tainted
everywhere in the file -- including three prints that tally shaped control names
and touch no url. Renaming cleared all three. Assigning to a variable does not
help, because the fixed point follows the binding; the sanctioned route is
`_SANITISERS`. Before editing a print that guard flags, check whether the taint
came from a NAME COLLISION somewhere else in the file.

### 9.8 The guard flagged the right line for the wrong value, and that decided the remedy

`test_navigation_is_never_derived` went red on `scripts/mcp_probe.py`, two
sites. 9.7 above invited the reader to check for a NAME COLLISION first, so
that was checked first, and the answer was no: the cause there was locals
tainted module-wide by an assignment elsewhere, and the cause here is the
hard-coded `_TAINTED_ATTRS = {"url"}` firing on an Attribute literally spelled
`.url`. **Same guard, same red, different cause -- the remedy did not carry
over, which is 9.7's own point applied back to it.**

MEASURED: exactly two `.url` sites exist in that file, both `options.url`, and
they are the whole root cause. Simulating the rename alone takes the tainted-name
set from ten names to zero and both violations to none; the second site was
tainted only transitively through `result = probe(options.url, ...)`.

**WHY IT WAS NOT DECLARED, and this is the transferable part.** A
`KNOWN_TAINTED_OUTPUT` entry is keyed on the WHOLE SINK EXPRESSION. Declaring
`print(json.dumps(result, indent=2))` tolerates that line forever, whatever
`result` later holds -- and `result` holds `call_result`, the verbatim payload
of any tool `--call` names. `mcp_probe.py --call linkedin_my_profile` would have
put the operator's profile into whatever transcript ran it, which is the channel
all three 2026-09-03 slug leaks used.

So the guard was RIGHT ABOUT THE LINE AND WRONG ABOUT THE VALUE, and a
declaration would have permanently blessed the real risk while arguing about the
false one. `options.url` is an argparse Namespace holding a caller-typed address;
that file's imports are exactly `argparse, json, os, sys, time, urllib` and no
browser exists in it.

The fix was therefore three things and only the first is about the guard:
a `_PRINTABLE_IN_FULL` allowlist so a payload prints in full only for tools
measured to carry no identity (one entry) and everything else reports keys and
TYPE names; `dest="endpoint"` so the attribute stops claiming to be a browser
url while the FLAG stays `--url` and callers are untouched; and
`test_mcp_probe_has_no_browser_surface`, an exact import allowlist that pins the
claim the rename rests on. **The third is what makes the rename not a dodge** --
without it, a browser arriving in that file later goes unseen, because the guard
is now looking for an attribute the file no longer has.

**AND A DECLARATION THAT WOULD HAVE BEEN VACUOUS, caught by measuring it.** The
slug-shaped fixture first fired `test_no_committed_identity`; a `DECLARED_PLANTS`
entry was written, and then the replacement value was measured and found NOT TO
BE COUNTED AT ALL -- `synthetic-not-a-real-person` contains `a-real-person`,
already in that guard's `SYNTHETIC_SLUG_TOKENS`. The entry was withdrawn and the
neighbour's file reverted untouched. **The token is strictly safer than the
declaration: it exempts one VALUE, where a pinned count exempts any one slug in
the file.** Measured both ways -- the file reads clean, and the same file plus
one real-looking slug goes red. Before writing a declaration, measure that the
guard actually counts the thing you are declaring.

**ON WHETHER THE GUARD IS OVER-BROAD: it is, and it should stay that way.**
`_TAINTED_ATTRS` taints any `.url` whatever holds it, and its own comment says
naming the holder objects "would be a list to keep in step". That generalisation
is true of `linkedin_server/`; `scripts/mcp_probe.py` is its first counterexample
and `scripts/` will accumulate more. Narrowing it costs a list that goes stale
silently; the coarseness costs a rename. It found a real leak here BY being
coarse, which settles the trade.

---

## 11. The retire-rulings wave, 2026-09-05

### 11.1 `scripts/_probe_retire_ruling_boundary.py` -- the two gates, reported separately

**WHAT IT IS FOR.** Deciding whether "the boundary refuses this" is EVIDENCE or
merely TRUE. `readonly.assert_read_url` runs the forbidden-substring loop first
and raises on the first hit, so every refusal names a substring and stops. This
probe asks the two questions independently -- does any forbidden substring hit,
and would any allowlist pattern admit it -- and prints a CLASS per address:

    FORBIDDEN xN  N substrings somebody wrote, each with an argument beside it
    NO-PATTERN    the default-closed allowlist, which decided nothing here

**WHY THE CLASS IS THE WHOLE INSTRUMENT.** This repository's own rule is that a
general mechanism which merely happens to block something is a GAP WITH A NAMED
BLOCKER and may not be laundered into a decision. A verdict of REFUSED cannot
tell those apart; the class can. Measured over the twelve DECIDE-RETIRE
capability families: **exactly ONE meets a written substring. Eleven meet
NO-PATTERN.** So eleven retirement rulings had to stand on the capability rather
than on the boundary, and the probe is what made that visible instead of
tempting.

**SHOWN FAILING THREE WAYS** before being leaned on --
`_audit/_scratch/_redproof_retire_boundary.py`, all three killed:

* empty allowlist -> the must-allow controls fail and the run aborts, exit 1;
* the substrings covering the settings family removed -> the class falls from
  FORBIDDEN to NO-PATTERN while the VERDICT stays REFUSED, which is exactly the
  discrimination claimed;
* empty forbidden list -> the classifications go from 8 to 0.

**AND IT PRINTS EVERY HIT, NOT THE FIRST, BECAUSE THE MUTATION THAT SURVIVED
SAID TO.** Mutation 2 originally removed only `/psettings/` and did NOT change
the classification. The instinct is to enlarge the mutation; the rule is to ask
which input makes that entry the only thing standing. **None does** -- the bare
`settings` substring, one of the ten added in the class fix, covers every
`/psettings/` address too, so the settings family is refused TWICE by two
independently written entries and no single-entry narrowing frees it. Reporting
only the first hit is precisely the defect `readonly.py` records having misled
three readers, committed by the probe written to avoid it. **"Covered twice" is
a different fact from "covered once" and a first-hit verdict cannot say it.**

**EVERY ADDRESS IS MARKED CITED OR ASSUMED IN THE OUTPUT.** Where no census row
names a url the probe invents one and says so, because an assumed address proves
what the boundary does with a SHAPE and cannot prove LinkedIn serves the
capability at that shape. The blockers ledger declined to invent an address for
this same family; the marking is how the invention is kept honest rather than
avoided.

### 11.2 A ruling written against a FAMILY survives a wrong row id; one written against ids does not

Not a script -- a technique, and it is the one that made a whole queue rulable.

The blockers ledger assigned all 409 GAP rows to blockers and published only the
COUNTS; the row-to-blocker map was never written down and the classifier is not
on disk. So eleven of twelve row sets had to be reconstructed, and **a wrong row
id retires the wrong capability silently, into the one state nobody re-opens to
check.**

The containment: **write the ruling against the capability FAMILY, and carry the
id list as a marked reconstruction.** Two rulings whose membership was soft were
written to state their outcome under BOTH readings, and the arithmetic was shown
identical either way. A blind second reconstruction -- handed the counts and the
R/W splits and not the answer -- reproduced all twelve sets and named the same
three one-row substitution risks.

**THE DEFLATION IS PART OF THE ENTRY, and the blind reader wrote it: two readers
agreeing rules out idiosyncrasy and NOT a shared misreading, because both read
the same census. And on a one-row blocker an R/W split is a two-bit check**, so
six of the twelve rest on their capability text being unique in the corpus
rather than on arithmetic.

### 11.3 A retirement must name the fact that reopens it, or it is a wall

The standing form this wave used, and it is cheap enough to be mandatory: every
retired row carries a REOPENER concrete enough to check, and each is attributed
to who can establish it -- LinkedIn shipping something, one capture, one probe
run, or the operator. Thirteen rulings produced thirteen reopeners, of which
**three are one capture each and two of those three are the SAME capture**.

The corollary that does the real work: a ruling is scoped to an ACT and states
what it does NOT reach. Retiring "broadcast a Live" must not retire "read a Live
event page"; retiring "boost a post" must not retire "read a post's analytics" --
which in that case is the best value-per-risk read left in its slice. **A
retirement that quietly walls off its neighbours is the failure mode, and the
only defence is writing the neighbour down.**

## 12. The groups-surface wave, 2026-09-05

### 12.1 `scripts/_probe_groups_menu.py` -- opening a menu without reading a name

**WHAT IT IS FOR.** Reading the contents of a per-row overflow menu on a
surface where every row is named after something, and where the name might be a
person's. It presses each disclosure, reads the menu, presses Escape, and
publishes labels that have been through `census_shape` AND `census_redact_rare`
with a REAL tally.

**THE REUSABLE IDEA IS WHY IT OPENS ALL FIVE.** The count rule --
furniture repeats and a name does not -- is the only thing separating a menu
verb from an entity's name, and **one menu has no tally.** Opened across five
rows, a verb LinkedIn draws on every row appears five times and survives; a
label carrying one row's own name is a singleton and is redacted with no
special case. Pressing ONE menu would have produced a payload in which every
capitalised label is redacted, which is the degenerate answer this surface was
already warned about. **If the count rule is your only protection, take the
measurement at the window where a count exists.**

**AIMED STRUCTURALLY BECAUSE THE LABELS COULD NOT DO IT.** The measured per-row
control labels were `More` five times and one label carrying an entity name, so
a name-based aim reaches four rows of five or reaches a name. The rule used
instead: from each button declaring `aria-expanded`, walk up; the FIRST
ancestor holding at least one group anchor is the row, and the control
qualifies only if that ancestor holds EXACTLY ONE. No budget and no depth
limit.

**SHOWN FAILING.** The attach refusal fires with the flag unset (exit 2). The
taint guard was shown firing on a planted `print` of a landed url in a sibling
file and green on this one.

**THREE DEFECTS IT FOUND IN ITSELF, each from its own output:**

* **Run 1 read menu ROLES alone** and reported "nothing drew" while
  `aria-expanded` went true on all five presses. This surface draws NO
  `[role=menu]` content at all. The sibling `_probe_comment_overflow_menu.py`
  learned the exact opposite on its surface -- there the census delta was blind
  and the roles were visible. **WHICH READER IS BLIND IS A PROPERTY OF THE
  SURFACE, NOT OF THE READER**, so neither alone may report an empty menu.
* **Run 2 double-shaped the arrived names.** They come out of
  `read_surface_census` already shaped; shaping them again opaqued three
  distinct labels into one identical string. **A double-shaped string and a
  redacted one are indistinguishable**, so the reader cannot tell "LinkedIn's
  label is unshapeable" from "this probe shaped it twice".
* **Run 3 printed its badge diagnostic only on the failing branch.** The
  comparison that mattered was between two PAGES and needed both sides. **A
  diagnostic available only on failure cannot support a diagnosis that needs
  both readings.**

### 12.2 `linkedin_server/groups.py` -- the absent parameter as a safety property

**WHAT IT IS FOR.** Counting group memberships without ever touching a name.
`shape.membership_row` publishes a name under a stated, tested limit -- a group
named after a person ships that person's name -- and its own docstring says the
fix is a ruling rather than a refactor. This is the ruling: **no name is a
parameter of any function in the module.**

**THE PATTERN WORTH COPYING IS THE TEST, NOT THE CODE.** The safety claim is an
ABSENCE, so it is asserted on `inspect.signature` rather than on behaviour. A
future edit adding a `name` parameter would look reasonable in a diff and
silently reintroduce the class; the signature test is what makes it red.
**A filter has to keep up. An absent parameter does not.**

**TWO STRUCTURAL REFUSALS, both measured rather than tuned:**

* the query and fragment are DROPPED before any check runs, which closes the
  escape `membership_row` measured -- a member token in a query survives the
  census substitutions intact;
* a NON-NUMERIC segment is refused, **because a slug is a name**. Measured over
  a live capture: 10 of 10 group segments are pure digits at lengths 5-8, zero
  non-numeric, zero carrying a query. The rule refuses nothing real.

**A DIGEST WAS CONSIDERED AND REJECTED**, and the reasoning generalises: group
ids run to eight digits, so a digest over that domain is brute-forceable end to
end. **A digest over a small domain is a lookup table wearing a redaction's
costume** -- worse than publishing the value, because it buys the reader's
trust.

**SHOWN FAILING.** Both refusal branches killed by planted mutation, on inputs
where the branch under test is the ONLY thing standing. The obvious inputs
prove neither: a bare member path still refuses with the foreign branch
deleted, because it falls through to "not a group href". The sharp inputs are a
group href whose segment is a person's name, and a group path that also carries
a member segment.

### 12.3 A CONTAINMENT RULE IS NOT SYMMETRIC

**The finding, and it cost a wrong answer that was caught by its own control.**
`_probe_membership_tally_live.py` ran the SAME stopping rule as 12.1 -- the
first ancestor holding exactly one group anchor -- but from the ANCHOR instead
of from the BUTTON. It found ZERO membership rows against FIVE, on the same
page, in the same hour.

> "The first ancestor holding exactly one X" does not name a ROW. It names THE
> SMALLEST ELEMENT CONTAINING WHAT YOU STARTED FROM, and the two coincide only
> when the start point is outside X's own subtree.

From the button you must climb past the button's branch to reach the anchor, so
you land on their common parent. From the anchor you stop at its own tight
wrapper, which contains no control, and every row reads as having none.

This project already knows that **a budget on how FAR a walk goes is not a rule
about where it stops**. This is the other half: **a rule about where it stops
is not complete until it says where it STARTS.**

**AND THE PROBE REFUSED TO PUBLISH THE ZERO**, on the stated grounds that three
instruments disagreeing is the finding and not a count. That refusal is what
surfaced it. A reader that had printed "0 memberships" would have been believed
-- it is a plausible number for an account that might have none.

### 12.4 THE SECOND SPELLING OF THE IDENTIFIER RULE: prose is not exempt

**Measured twice in ten minutes on one file.** The identity guard fired on a
member path written as `/in/` plus a sixteen-character hyphenated run. It was
RENAMED rather than declared -- a declaration permanently widens what the guard
tolerates for that file and a rename widens nothing.

**Then the comment explaining the rename quoted the removed string verbatim,
and the file stayed red at exactly the same count**, with the defect now living
in the explanation. The guard could not tell the difference and was right not
to.

> **A NOTE ABOUT A REMOVED VALUE MUST DESCRIBE ITS SHAPE, NEVER REPRODUCE IT.**

Prose feels exempt from the identifier rule because it is only prose. It is
not. And the ordering is the third instance recorded on this project: reading
the rule beforehand prevented nothing; running the pair caught it in a minute.

**THE PAIR THAT PROVES A RENAME IS NOT VACUOUS**, and it is cheap enough to be
mandatory: red with the value, green after the fix, **red again with a fresh
value of the same class that carries no synthetic token**. Without the third
step a "fix" that exempts nothing looks identical to one that works.

### 12.5 A GUARD FIRING IS AN INVITATION TO LOOK, NOT ONLY TO DECLARE

`groups.py` first shaped the path with `census_substitute`, which made it a new
consumer of that predicate and turned the pinned-consumer guard red -- a consent
guard that exists so a new caller "shows up in a diff instead of in an
INCIDENT". **Declaring was available and looking was better.** The function
already split the path, so an exact SEGMENT match was available and is strictly
tighter than a substring search over a shaped string; and the coupling was
backwards anyway, since `census_substitute` blanks six-digit runs, which is the
exact shape of the identifier being published.

**The guard improved the design rather than being satisfied.** That is the
outcome a consent guard is for, and it is only available to somebody who treats
the red as a question.

### 12.6 PROVISIONAL-UNSMOKED: `scripts/_probe_group_row_affordances.py`

**ADMITTED IN THE UNSMOKED STATE, DELIBERATELY, WITH ITS CONTROL WRITTEN OUT.**
It would settle the four JOIN rows by reading what LinkedIn draws on a
SUGGESTION row -- the rows that have no overflow menu and are therefore
invisible to 12.1. It has never produced a reading: three attach attempts
aborted in the CDP handshake while port 9224 answered `/json/version` normally
and the browser process stayed alive. **Contention, measured rather than
assumed, and nothing was killed or restarted to get around it.**

**THE CONTROL IT MUST PASS ON ITS FIRST REAL RUN IS STATED IN THE FILE so a
successor cannot grade it after the fact: it must resolve exactly FIVE rows
carrying a disclosure**, because it uses a THIRD stopping rule and the other
two both measured five. The file prints AGREE/DISAGREE on that comparison
rather than leaving it to a reader.

The register's law is that an instrument enters only if it has been SHOWN
FAILING. This one has -- its refusal path and its abort path both fire. What it
has not done is produce a number, and the entry says so in its first line
rather than in a footnote.

---

## 13. The newsletter-build wave, 2026-09-05

Appended, not inserted. Two instruments and one law. The law is the part that
travels: the other two are its receipts.

### 13.1 A GUARD'S SCOPE IS NOT ITS NAME, and this one was doing duty it could not do

`tests/test_navigation_is_never_derived.py` is the consent guard this package
reaches for. Four mutations were planted in a live probe:

    print the landed url directly                      RED
    navigate to a url the page chose                   RED
    smuggle the landed url through an f-string         RED
    print a raw accessible name off an anchor          GREEN

**The fourth is the only one of the four that puts a PERSON in a transcript,
and it is the one that passed.** Its taint sources are a `goto` return and a
`.url` attribute -- urls, and nothing else -- so a title read with `inner_text`
is invisible to it.

**That file is not wrong and it says so itself**: *"'This function is safe' was
never true; 'this function is safe for urls' is."* What nobody had written down
is that the uncovered half is the half with the names in it, and that three
waves were relying on the covered half while reading rendered text.

**THE TRANSFERABLE FORM.** A guard named for one leak accrues authority over
the whole class it seems to be about. Nothing in this repository said "the
consent guard" was a url guard -- the name did, quietly, and only a mutation
that a reader expected to fail said it out loud.

### 13.2 `tests/test_page_text_is_never_printed.py` -- the sibling rule

Fourteen tests. Five synthetic RED cases, five GREEN, an inventory pinned per
file, and that inventory demonstrated red three ways -- an entry one too low, one
too high, and absent for a file that has sites.

**IT IS A SEPARATE FILE BECAUSE THE SANITISERS DO NOT TRANSFER.** `_relation`
provably carries no substring of its input -- FOR A URL. Hand it a person's name
and it returns `SERVED, exact`, which discards the question rather than
answering it. Adding page text to the same taint set would credit every entry on
`_SANITISERS` with cleaning text on an argument only ever made about addresses.
**A shared taint set with unshared sanitisers is one rule that is wrong half the
time and says so nowhere.** The engine -- fixed point, sink list, counting and
comparison carve-outs -- is IMPORTED rather than copied, which is that file's own
principle about two implementations drifting.

**THE OBJECTION WAS MET WITH A NUMBER, NOT AN ARGUMENT.** That file declines to
taint response bodies because *"a rule whose true positives arrive buried in
false ones gets declared into uselessness."* The same objection applies to page
text, so it was measured::

    sanitisers as they stand                                    81 sites
    + census_shape, census_redact_rare, census_substitute       79
    + subscription_row, membership_row, invitation_badge        79

**Crediting every shaping function in the package removes 2 of 81.** These sites
are not printing shaped text through a shaper the rule cannot see; they are
printing text that never met a shaper. The feared flood is 2.5 percent, because
the machinery that would have caused it already exists -- `_COUNTING_CALLS`
absorbs `len(text)` and the `Compare` carve-out absorbs `"x" in text`.

**AND ITS SANITISER LIST IS DELIBERATELY EMPTY**, which is a finding rather than
a gap: `census_substitute` returns a plain human name unchanged, `census_shape`
is a length and charset gate that returns a short plain name verbatim, and
`census_redact_rare` is a capitalised-run rule. This package has no instrument
that can decide whether a string is a person's name, and an empty list is where
that finding becomes structural instead of documentary.

### 13.3 A PLANTED RED CASE FOUND A HOLE IN THE ENGINE IT INHERITED

`_tainted_names` walks `Assign` and `AnnAssign` only. So::

    rows = await page.evaluate(JS)
    for row in rows:
        print(row["title"])

taints `rows` and never `row`. **Iteration is a binding and the engine did not
know it.** That is the most natural way to handle page data in this codebase,
and **the same hole exists in the url rule** for a list of landed addresses.

Adding `For`, `AsyncFor`, comprehensions, `with ... as` and the walrus moved the
measurement from **81 sites in 22 files to 111 in 25** -- so **30 sites, 27
percent of the class, were hidden by that one omission.**

**IT WAS FOUND BY A CASE FAILING, NOT BY READING THE ENGINE.** The case was
written because it is the shape a reader takes; the engine disagreed with it. A
green-only run would have passed the version that could not see a third of the
class -- which is the whole argument for showing a rule failing before trusting
its greens.

### 13.4 `linkedin_server.newsletters` -- a reader whose AIMING RULE CAN FAIL

`tests/test_newsletter_reader.py`, 15 tests, in a real headless page so the
selector is actually executed. Five planted mutations, five killed.

**THE COUNT IS `distinct`, NOT `anchors`.** Measured live: ten anchors, five
newsletters -- every row drawn twice, once around an illustration with no text
and once around the title. A reader publishing the anchor count answers **ten**
to the one question the surface was opened to settle, and looks entirely correct
doing it.

**THE AIMING RULE SHIPS WITH ITS OWN REFUTATION, and that is the reusable part.**
The first paragraph is the title because its normalised text is a PREFIX OF THE
SLUG in five rows of five and the second paragraph's is in none -- the slug being
an independent witness, derived by LinkedIn from the title, that names nobody.
**That comparison is not discarded once the measurement is taken.** It ships as a
per-row boolean, so a page that reorders the paragraphs makes the reader SAY SO
instead of publishing a description as a title.

> **A reader whose aiming rule cannot fail is not aimed. It is guessing, and
> reporting the guess as data.**

Its limit is stated rather than guarded against: the rule is a STRICT prefix and
assumes the slug is not truncated, which five titles of 11 to 26 characters
could not have shown either way. Widening it to "either is a prefix of the other"
would absorb that case and make the control much harder to fail, which is the
property it exists for.

### 13.5 A SURVIVING MUTATION SENT ME TO THE FIXTURE, NOT TO THE MUTATION

Of the five planted mutations, "drop the deduplication" first came back GREEN.
The instinct is that the mutation was too small. Measured, it was the fixture:
the illustration anchors are dropped by the paragraph check BEFORE the dedup is
reached, so on the live page the ten-becomes-five collapse is done by that check
alone and **the dedup branch had no reaching input at all.** My own docstring had
credited the dedup with the collapse; the mutation said otherwise.

The fixture now draws an ELEVENTH anchor -- two text anchors on one href -- so
that row is where the dedup is the only thing standing. **A fixture that only
mirrors the page leaves a live branch unexercised**, and a branch no input
reaches is untested however many times the suite runs. That is this project's
2026-09-05 law -- when a mutation survives, ask which input would make that
branch the only thing standing -- arriving on a fixture rather than on a test.

### 13.6 The obligation this surface inherits, and why a zero discharged half of it

`/mynetwork/` is refused on the belief that opening it consumes the pending
invitation badge, so any read under it reads `dom.read_invitation_badge` before
and after. Both loads: 0 to 0, `state=read` at all four ends, no other nav badge
moved, two of six badges non-zero at every end so the reader is proven to resolve
real values.

**THE SIBLING PROBE STOPS ON A ZERO BEFORE, AND IS RIGHT TO. THIS ONE MUST NOT,
AND THE DIFFERENCE IS THE QUESTION.** `_probe_connections_badge_cost.py` asks
what the address COSTS, and a zero cannot decrement, so an "unchanged" would
agree with a story it had no power to refute. This probe asks whether the read
SPENT something it passed, and a zero answers that by absence.

    SAFETY   discharged -- nothing pending was consumed, because nothing was pending
    COST     UNMEASURED, and it stays unmeasured until a day the badge is not zero

Both lines are printed together so neither can be read as the other. **Copying
the sibling's gate unexamined would have refused to take the read at all** --
blocked by a proxy whose zero is the very thing that proves the read harmless.
Same instrument, same reading, opposite verdicts.

### 12.7 `scripts/_probe_group_settings_route.py` -- classify an href without following it

**WHAT IT IS FOR.** Deciding whether a control that is DRAWN on an admitted
page is also a ROUTE this server may take. It reads the control's href and
classifies it against the two gates INDEPENDENTLY -- forbidden substrings, and
the allowlist -- navigating nowhere and printing no address.

**THE REUSABLE SENTENCE:**

> **A CONTROL BEING DRAWN IS NOT A ROUTE.**

Two census rows were filed as "one press away on an address we already open"
because `Update your settings` appears on every membership row. Measured: all
five are `<a>` elements whose href meets **two** forbidden substrings,
`/psettings/` and `settings`. They are DOUBLE-refused and need a denylist
exemption, which is a heavier act than an allowlist addition.

It cost nothing to find out only because an href can be classified without
being followed. **Costing a row off "the control is right there" would have
filed two rows one boundary change from reachable when they are two** -- and
nothing downstream would have contradicted it until somebody tried.

**THE CLASS IS THE INSTRUMENT, NOT THE VERDICT.** Inherited from 11.1 and
worth restating because it generalises past retirement rulings: a verdict of
REFUSED cannot separate "somebody wrote a substring against this" from "the
default-closed allowlist decided nothing", and this repository's rule is that
a general mechanism which merely happens to block something is a GAP WITH A
NAMED BLOCKER rather than a decision.

**AIMED BY A LABEL, AND THE LABEL IS FURNITURE BY MEASUREMENT.** `Update your
settings` tallied 5 across the rows and 10 across the menus, so the same count
rule that redacts a singleton keeps it -- which is what makes it safe to write
into a tracked file and safe to match on. A label appearing once would be a
name.

### 12.8 THE CONTROL EXPERIMENT THAT PROVED A TAB CLOSE, AND WHY A PAIR COULD NOT

**The problem in one line: on a browser a dozen waves share, a before-and-after
pair around your own action measures the FLEET, not your action.**

Three runs of a real probe with the close in place gave `+1, -1, +1`. That is
consistent with a working close and with a broken one, because neighbours open
and close tabs in the same seconds.

What settled it was a MINIMAL script run three times each way, with the close as
the only difference:

    WITHOUT close   deltas [1, 0, 2]   sum +3
    WITH close      deltas [0, 1, -1]  sum  0

**A DIFFERENCE MEASURED AGAINST A CONTROL SURVIVES NOISE THAT A DIFFERENCE
MEASURED AGAINST ZERO CANNOT.** The noise did not go away; it stopped being
confounded with the effect. Reach for this shape whenever the thing you are
measuring shares its instrument with other actors -- which on this project is
the browser, the git index, and the test tree.

**THE UNDERLYING DEFECT, root-caused and NOT fixed centrally on purpose:** in
attach mode `BROWSER._page()` calls `ctx.new_page()` and caches it, and
`session()`'s `finally` only touches an idle timer, so **the tab outlives the
process.** 42 scripts call `session()`; 5 closed their page. The fix went in
the PROBES and not in `browser.py`, and the reason is LIFETIME rather than
code: the MCP server reuses that cached page across tool calls on purpose, so a
per-session close there churns tabs for a different caller. **The same line of
code is correct in one caller and wrong in another, which is why it is not a
drive-by.**

Close the PAGE, never the CONTEXT -- the context is the operator's signed-in
session.

### 12.9 A CONSTANT SIZED FOR ONE SESSION IS A FLEET-WIDE OUTAGE WAITING

`cdp_bridge.ATTACH_TIMEOUT_MS` was a hardcoded 15s, chosen when the browser
belonged to one session. Shared by a dozen waves that each leak a tab, the
handshake -- which enumerates every CDP target -- crossed it, and **every
wave's live work became a coin flip.** Five consecutive refusals on this
surface alone.

**AND THE REFUSAL TEXT POINTED AT THE ONE THING THAT WAS NOT WRONG:** it
explains at length that Chrome must be running and how to start it, while port
9224 was LISTENING, `/json/version` answered in 0.07s and the process was
alive. That is this project's own scar in a new place -- a refusal naming what
it did NOT match instead of what it SAW.

The remedy was an env override with the DEFAULT UNCHANGED, so nobody who does
not set it sees a difference. **The knob is not the fix and the comment at the
site says so**: raising a timeout buys time against unbounded growth, and 12.8
is the actual repair. What the knob buys is that a wave which cannot get a slot
has something to try OTHER than killing a browser it does not own -- and five
refusals in a row is exactly when somebody reaches for that.

### 12.10 CLEARING A NEW GUARD: count it out, do not declare it in

**The situation is going to recur, because a guard extended today catches
yesterday's files.** The page-text rule extended the taint engine from URLs to
text-extraction sinks and caught this wave's newest probe at three sites: a
count, a dict of HTML tag names, and a class string made entirely of this
repository's own vocabulary.

**EVERY ONE WAS SAFE IN SUBSTANCE AND THE GUARD WAS STILL RIGHT.** None of that
safety is visible to it, and a later edit to any of those expressions could
carry a name past a review that had already happened. The surface makes it
concrete: `census_substitute` returns a plain human name UNCHANGED -- measured
on this project, this week -- so a group page's text can carry a member's name
that neither the url rule nor the shaper would catch.

**THREE REMEDIES EXIST AND THEY ARE NOT EQUAL:**

| remedy | what it tolerates afterwards |
|---|---|
| bump the pin | the sites, forever, unreviewed. **The bulk re-baseline this register already records as where a real guard goes to die** |
| declare the site | that whole SINK EXPRESSION forever, whatever it later holds |
| **remove the site** | nothing |

The third was taken: the tainted values are read ONLY inside `len()` and inside
comparisons, so what reaches a print is an integer or a string the file
authored. **Counting a thing is what this package does instead of printing it**
-- the guard's safe exits are not a loophole, they are the discipline written
as a rule.

**AND THE OUTPUT GOT BETTER, WHICH IS THE PART NOBODY EXPECTS.** "Emit a count"
reads as a loss of information. It was not: the rewrite replaced one class
string per control with a per-needle tally, so the report now says WHICH
forbidden substrings were met and how many controls met each, where before it
said only that some were met.

**NOTE FOR WHOEVER CLEARS A GUARD ON THEIR OWN INSTRUMENT.** The author of this
guard left these sites RED rather than folding them into its own baseline on
the day it was built. That is the correct move and it is worth copying: a guard
whose first act is to absolve the files its author could see is a guard that
has never refused anything.

### 12.11 `scripts/count_census_states.py` -- the census count, reproducible from a clone

Counts the state of every capability row in `_audit/_census/` and reports the
totals. It exists because **the number it produces is this repository's most
quoted figure and could not be re-derived by anybody with a clone.** Every count
behind 409 was taken with a script under `_audit/_scratch/`, which `.gitignore`
excludes deliberately, so the instrument and the headline lived on one disk.

    ./venv/Scripts/python.exe scripts/count_census_states.py
    ./venv/Scripts/python.exe scripts/count_census_states.py --expect J=99,P=79,M=109,N=122
    ./venv/Scripts/python.exe scripts/count_census_states.py --unstated

**SHOWN FAILING, IN BOTH DIRECTIONS, 2026-09-05.** The `--expect` control is the
thing that can be wrong, so it is the thing demonstrated:

    --expect J=84,P=73,M=99,N=113   (the true counts)     rc=0   MATCH
    --expect J=99,P=79,M=109,N=122  (the frozen counts)   rc=1   MISMATCH

An `--expect` that could only pass would certify nothing. Note the exit code is
the assertion -- piping the run through `tail` swallows it, which is how a
MISMATCH can print and still look green in a terminal.

**THE THING IT REPORTS THAT NO PREVIOUS COUNTER DID: `--unstated`.** It lists
rows sitting in a capability table that carry NO recognised state at all.
Measured the day it was written: **`N 132` is GAP, says so in its own note, and
is invisible to every counter in this repository**, because its state cell was
replaced with a sentence -- a live-read result written where the state belongs.
So a GAP row left the numerator with no ruling, no amendment, and no diff that
looks like a state change.

**AND THE WARNING THAT COMES WITH IT.** This counter and the older scratch one
were written by different authors and BOTH return the same figure, because both
share the same assumption about where a state lives. **Agreement between two
instruments sharing a defect is not corroboration.** `N 132` was found by a git
diff of the census against a dated commit -- a different instrument asking a
different question. A counter that cannot report what it could not see
under-reports in silence, which is what `--unstated` is for.

**WHAT IT DELIBERATELY DOES NOT DO: compute a denominator.** Rows are not
capabilities. `profile.md` collapses two blocks -- `O6-O20` is one line standing
for 15 capabilities, the `P-R` block one line standing for 45 -- so the published
761 is 705 table rows + 59 expansions - 2 stateless rows, while the GAP numerator
is a plain row count over the same 705. Correcting a capability total from a row
parse is an error this corpus has already refused once, at `93ff6ae`, for exactly
this reason. **An instrument that reports only what it measures is worth more
than one that derives a second number it cannot check.**

Companion record: `_audit/2026-09-05-census-recounted.md`.

### 12.12 `scripts/enumerate_gap_rows.py` -- the census count, by ID and at any ref

12.11 says how MANY rows carry each state. It does not say WHICH, and that gap
is why the ledger that split 409 GAP rows across 97 blockers was unauditable for
two days: the classifier was never committed, so a per-blocker count could not
be distinguished from a per-blocker guess, and a re-cost could not be told from a
miscount.

    ./venv/Scripts/python.exe scripts/enumerate_gap_rows.py --control
    ./venv/Scripts/python.exe scripts/enumerate_gap_rows.py --ref 1c08e5f --count-only

**IT IMPORTS 12.11 RATHER THAN REPARSING**, and states the price in its own
docstring rather than leaving it to be discovered: **it inherits that parse's
blind spots exactly.** A row whose state cell is prose is invisible to both, for
the same reason and at the same moment. A shared parse is not a second opinion
and this file does not pretend to be one.

**`--control` GUARDS A REPLICATION AND NOTHING MORE.** One behaviour could not be
imported because it lives inside 12.11's `main()` with no seam -- the network
slice's admin-only table has no state column, so `N A<digits>` is forced to GAP.
The control re-runs 12.11 as a subprocess and fails on any per-slice
disagreement. **It cannot detect a defect the two share, because they share the
parse by design**, and 12.11's own entry is the receipt for why that distinction
must be written down rather than assumed.

**`--ref` IS THE HALF THAT PAID.** It reads the four slices out of a git object,
so a frozen row set is recoverable rather than merely remembered. Measured with
it, 2026-09-05: the census at `1c08e5f` enumerates **99 / 79 / 109 / 122 = 409**,
reproducing the ledger's four per-slice figures and not merely their total --
**two errors of opposite sign cancel in a total and cannot cancel in four
figures at once.** And the frozen set diffs to today's row by row: 40 rows have
left GAP, 1 has entered (`P L2b`), 409 - 40 + 1 = 370, which is what 12.11
returns. Before this, 409 and 370 were two numbers from two passes.

**A TWO-POINT DIFF CANNOT SEE A ROUND TRIP.** `N 132` was countable at
`1c08e5f`, invisible by `990bbd3^`, and countable again after `083a872`. Both
endpoints agree and the middle does not. Sample a third ref before claiming a
row never moved.

### 12.13 `scripts/build_blocker_map.py` + `tests/test_blocker_map_is_derived.py` -- a map that cannot silently stop being derived

Joins `_audit/_census/blocker-assignments.tsv` (the evidence, one line per
assignment with its committed source) to the row set from 12.12, and diffs the
recount against the ledger's published per-blocker counts. Emits
`_audit/_census/blocker-map.tsv`.

**THE HEADLINE IT PRODUCES IS THE UNASSIGNED COUNT**, currently 287 of 409, and
that is deliberate. A map that silently mixes derived and inferred assignments
**manufactures auditability, which is worse than the honest silence it replaces**
-- so a row no committed source names is `UNASSIGNED`, and there is no `INFERRED`
class because there are no inferred rows. The strongest single candidate found
(`N 132` completing `ANALYTICS-CONTROLS-UNPRESSED` by elimination over its
family) was deliberately LEFT unassigned for exactly this reason.

**SHOWN FAILING IN FIVE DIRECTIONS**, four planted and one that arrived by
itself:

    delete one evidence line             ratchet + map-drift red
    double-assign an already-mapped row  DOUBLE-ASSIGNED
    plant an id matching no census row   UNRESOLVED
    plant a 2nd row on a 1-row blocker   over-count + map-drift red
    break the ledger table header anchor "blockers the parse does not know"

**THE FIFTH IS THE ENTRY'S WHOLE ARGUMENT, because it was not planted.** One
hour after the guard was written, a neighbouring wave appended 19 lines to the
ledger (`f7594c0`, 1546 -> 1565 lines); both its tables slid 28 rows down, and
`ledger_counts()` -- which read them out of a HARDCODED LINE WINDOW -- lost the
cost-0 table entirely. Nine blockers parsed as absent, `.get(b, 0)` turned absent
into zero, and four legitimate blockers read as over-counted.

**A reading pinned to a POSITION in a file other waves are appending to.** Both
tables are now found by their HEADER ROW.

**AND THE DEFECT IN THE MESSAGE WAS WORSE THAN THE DEFECT IN THE PARSE.** The
assertion reported *"a committed source and the ledger disagree about which rows
are in a set"* -- a cause it had never observed. It had SEEN four blockers
missing from a lookup and REPORTED a data disagreement, sending its reader
hunting something that did not exist. **`refusals-must-name-what-they-saw`,
inside a guard written to enforce exactly that discipline.** It is now two
assertions that cannot be confused: *does the parse know this blocker at all*
comes first, and says to check the parse before treating anything as a
disagreement.

**THE RATCHET IS A CEILING, NOT A PIN.** `UNASSIGNED` may fall freely --
somebody finding a committed source that names more rows is the point of the
artifact and must not need permission. It may not rise. And the dangerous
direction is asserted separately and never merged: a blocker holding MORE rows
than the ledger published is two committed sources disagreeing about set
membership, which is a finding for a person, not a number to absorb. That
assertion has already caught one -- `M C52` is claimed by `HASHTAG-EXISTENCE`
(the ledger's own Amendment A13) and by `FEED-PREFERENCES`
(`2026-09-05-settings-tail.md`), and the row's text supports both.

Companion record: `_audit/2026-09-05-blocker-map.md`.

## The jobs-requeue wave, 2026-09-05

Four instruments, and one of them answers a question no probe in this
repository was asking.

### 14.1 THE LANDED-ADDRESS CHECK -- the one to copy

    scripts/_probe_job_alerts_live.py

`assert_read_url` gates the REQUESTED url and NEVER re-checks the LANDED one.
`tests/test_readonly_boundary_invariant.py` has recorded this about
`/messaging/` since August and calls it *"harmless today ... and a trap the
moment anyone adds that check."*

**THE CHECK IS ONE LINE AND IT FIRED ON THE FIRST ADMITTED ADDRESS IT WAS
POINTED AT:** ask the shipped predicate about the address the browser actually
came to rest on.

    landed = await BROWSER.goto(page, url)
    landed_admitted = readonly.is_read_url(str(landed))

An admitted address frozen nine minutes earlier redirected to a path the
allowlist REFUSES. **This repository has 32 allowlist patterns and, before
this, none of them had been asked the question.** It costs nothing on top of a
page load a probe is already taking.

**SHOWN FAILING:** the control (`/jobs/search/?keywords=...`) answers YES on
the same run the subject answers NO, so the check is shown discriminating
rather than shown refusing.

### 14.2 The boundary line-attribution probe, and why this one is TRACKED

    scripts/_probe_boundary_line_attribution.py <needle> <expected-old-digest>

Drops the lines carrying a needle, re-runs the SHIPPED `ast_digest`, and
compares against the previously pinned value: if the tree minus your line
hashes to the old pin, nothing else rode in on your re-freeze.

**IT IMPORTS `ast_digest` FROM `tests/test_readonly_boundary_invariant.py`
RATHER THAN REBUILDING IT.** Four waves reimplemented a shipped instrument in
one day and three got a broken one.

**TWO CONTROLS RUN BEFORE IT WILL PRINT A MEASUREMENT.** A needle NO line
carries must drop 0 lines and move 0 digests; dropping a DIFFERENT,
pre-existing entry must land on a digest that is neither pin. Without the
second, a check that returned the pinned value for any deletion would look
like it worked.

**AND IT IS TRACKED, WHICH ITS PREDECESSOR WAS NOT.** The previous re-freeze
recorded that its attribution probe lived under `_audit/_scratch/`, is
gitignored, and **does not survive a clone** -- so the evidence had to live in
a comment. This one can be re-run.

### 14.3 The family-pattern planter

    scripts/_probe_alerts_family_pattern.py

Compiles the family pattern a wave would naturally reach for, applies it to a
COPY of the roster, and reports per address: does a forbidden substring bite,
does anything admit it today, would the family admit it.

**THE NUMBER THAT MATTERS IS THE INTERSECTION:** addresses the family admits
where NO substring bites are refused today by nothing but the absence of a
rule. On `/jobs/alerts/` that set is FOUR and one of them is a `pause` VERB --
a write nothing defends. Generalises to any root: point it at a new namespace
before writing an allowlist entry there.

### 14.4 The refusal-table precondition guard

    tests/test_the_refusal_table_needs_a_spec.py

`writes._NINE_REFUSALS` is keyed by action and its only consumer takes a
`WriteSpec`, so a key for an action not in `SANCTIONED_WRITES` is unreachable.
Two waves read the table's two blocker shapes as an invitation to file an
unopened-surface row there at no cost. It is not that door.

**THE VACUITY IS THE WHOLE DIFFICULTY.** The table is EMPTY, so "every key is
registered" passes over zero keys. Every assertion is PAIRED with a plant --
an unregistered key that must be flagged, a registered one that must not be,
and a test that the two plants are genuinely different cases so a fixture that
was secretly registered cannot make the pair agree for the wrong reason.

### 14.5 Two instrument failures worth the register more than the instruments

**A TALLY OVER THE WRONG DICTIONARY KEY.** `control["name"]` returned ZERO for
every word on every page -- including `on`, across 185 controls of a page
LinkedIn certainly labels in English. The census publishes `shape`. Reported
as-is it would have been *"no alert controls are drawn"*: a finding about a
key, wearing a finding about LinkedIn.

**A CONTAINMENT TEST THAT FAILED ON ITS OWN CONTROL.** Comparing whole URLs
read False for a page that certainly served, because LinkedIn reorders a query
string. It was measuring the query, not the route. Comparing PATHS fixed it --
and only then did the subject's False mean anything.

Both ran in the flattering direction and neither was caught by reasoning.
**Both were caught by the control disagreeing**, which is the argument for
paying for a control on every probe rather than on the ones that feel risky.

### 14.6 The taint guard shapes probe code, and the shape is worth knowing

`tests/test_navigation_is_never_derived.py` is a fixed point over BINDINGS, not
over types. It refused `print(f"...{kept}")` for two BOOLEANS that structurally
cannot carry an address, and it refused a helper that RETURNED a literal label
because the helper was called with a tainted argument.

**THE TWO ROUTES THAT NEED NO `_SANITISERS` ENTRY**, and a declaration
permanently widens what the guard tolerates:

* **branch to literals at the print site** -- `if kept: print("...yes")`;
* **print INSIDE the loop**, so the print expression is bound to a label that
  came from a module constant rather than from the browser;
* and `len()` of a tainted value is a form the guard already recognises, which
  `_relation` documents about itself.

Companion record: `_audit/2026-09-05-jobs-requeue.md`.

## 15. The profile version-skew gate, 2026-09-19

    linkedin_server/profile_version.py      the gate
    tests/test_profile_version_gate.py      its control, 36 tests

Refuses a Playwright launch when the persistent profile's `Last Version` stamp
is NEWER than the chromium about to open it. Commits `27aa37e`, `7b26c00`,
`3f6235e`.

### 15.1 A NET IS NOT A GATE, and the difference is where it runs

`session_store.restore_into_context` had stood for three weeks as the answer to
the downgrade that cost the signed-in session on 2026-08-25. It is not an
answer, and reading its own docstring says why: it runs AFTER
`launch_persistent_context`, it is "additive and conditional", and "every
failure path returns restored: False". By the time it is asked anything,
Chromium has already migrated the profile and moved it aside.

**THE TEST THAT SEPARATES THE TWO, and it is two questions, not one:**

* does it run BEFORE or AFTER the step that cannot be undone?
* when it fails, does anything go red -- or does it return a falsey field into
  a log line nobody reads?

A mechanism that answers "after" and "returns falsey" is a net. Nets are worth
having and this one is; what it must not do is occupy the slot where a gate
was never built, which is what it had been doing.

The rule it was standing in for existed only as PROSE -- a comment in
`browser.py`, a docstring in `start_chrome.ps1`, a paragraph in the handoff
file. Three statements of a rule and no consequence.

### 15.2 WHEN A GATE FAILS OPEN, AUDIT THE READ, NOT THE COMPARE

This gate allows on every uncertainty: no stamp file, unparseable stamp,
unresolvable chromium version. That is correct -- you cannot prove a downgrade
you cannot read, and failing closed would let one corrupt byte block every tool
in the server.

**But it means no input problem ever surfaces as an error. It surfaces as a
silent pass on exactly the input the gate exists to refuse.** A leading BOM
leaves the stamp as `\ufeff153.0.8010.48`, misses the version pattern, and the
downgrade proceeds -- reported as `stamp_unparseable`, which reads like a
diagnosis and is actually the failure. Fixed by reading `utf-8-sig`.

**GENERALISES:** for any fail-open check, the decode and the parse are part of
the attack surface and the comparison is not. Review effort goes where the
silence is.

### 15.3 A VERSION COMPARISON IS NEVER A STRING COMPARISON, and the data hides it

`"152.0.7977.77" > "151.0.7922.34"` is True as text and would have passed
review. `"9.0.1.0" > "10.0.1.0"` is also True as text, and wrong.

**The live skew on this box sorts correctly either way**, so the bug could not
have been found on the data anyone was looking at. It needs its own case,
asserted in the direction the real data cannot exercise, with a control in the
opposite direction so the case is not passing because the gate stopped
refusing anything.

### 15.4 Verifying a `.ps1` you must NOT run

`scripts/start_chrome.ps1` starts Chrome. Its skew warning was misstating a
version and could not be tested by running the script.

**THE INSTRUMENT:** parse the shipped file with
`[System.Management.Automation.Language.Parser]::ParseFile`, assert zero parse
errors, `Find` the `FunctionDefinitionAst` by name, and `Invoke-Expression` its
`.Extent.Text` -- the function's OWN shipped source, not a copy retyped into
the harness. Then call it with arguments that exercise each arm. Reusable for
any script whose side effects make a live run unacceptable, and the parse
check alone is worth having: it is a syntax gate over the whole file for free.

### 15.5 THE POWERSHELL NATIVE-STDERR TRAP -- latent in every script here

Under `$ErrorActionPreference = 'Stop'`, Windows PowerShell 5.1 wraps each line
of a NATIVE command's REDIRECTED stderr in an ErrorRecord, and Stop makes the
first one TERMINATING. Measured:

    CAUGHT:  System.Management.Automation.RemoteException
    MESSAGE: Task was destroyed but it is pending!

That is playwright's ordinary teardown noise becoming a control-flow event.
Adding `2>$null` to hide it is what broke the function, on a box where it
resolves perfectly. It failed CLOSED -- no number rather than a wrong one --
so nothing was misreported, but the warning would have been permanently
numberless with no visible cause.

**Every `.ps1` in `scripts/` that sets Stop at file level and redirects a
python or node child's stderr has this, whether or not anyone has noticed.**
The fix is to scope `$ErrorActionPreference = 'Continue'` inside the function
that owns its own try/catch, not to drop the redirect.

### 15.6 `python -` puts the CURRENT DIRECTORY on `sys.path`

An arm of the harness deliberately passed a WRONG module root and passed
anyway, because cwd happened to be the repo. **Any check of an import path, run
from inside the repo, is measuring cwd and not the argument.** Run those arms
from `C:\`.

Same family as the 2026-09-05 finding that a targeted run clears SHAPE
violations but never ENUMERATION ones: what the check can see is decided by
where it runs, not only by what it asserts.

### 15.7 A GATE'S WORTH IS ITS CALL-SITE CENSUS, and it is one grep

    grep -rn 'launch_persistent_context' --include='*.py' linkedin_server/ scripts/
      linkedin_server/browser.py:239      <- the call site, gated
      linkedin_server/preflight.py:5      <- a docstring quoting the error text

    grep -rn 'user_data_dir' --include='*.py' linkedin_server/ scripts/
      linkedin_server/browser.py:240      <- the same call

One call site, so the gate is THE door and not one of several. **State the
census, not the intent**: "nothing else launches" is a claim, and the two greps
are the measurement. A gate on one of four doors and a gate on the only door
are different objects that read identically in a commit message.

### 15.8 An assumption you cannot discharge becomes a test, not a comment

In HEADLESS mode this gate reads the version of a binary that is NOT the one
about to run: Playwright publishes one executable path and it is the HEADFUL
chromium, while a headless launch uses a separate `chrome-headless-shell` whose
path the Python API does not expose (`preflight` measured that on 2026-08-22).
The gate is right headless only because Playwright rolls both at one revision
and one version.

That is an assumption about somebody else's release process -- the kind that
stops being true silently, in the direction of PASSING. It is now asserted
against the installed package's own `browsers.json`, as AGREEMENT rather than
as a number, so a routine browser roll needs no edit and a decoupling turns it
red.

**GENERALISES:** when a check rests on an upstream invariant you did not
choose, the cheap move is not a comment. It is one assertion against the
upstream artifact that already states it.

### 15.9 Where the version came from, and why not the obvious places

NOT a constant (`151` would be wrong after the next upgrade, silently, in the
direction of passing) and NOT by running the binary (a launch is the thing
being gated). Read off the path Playwright itself published, which `preflight`
had already resolved -- so no second query and no reimplementation of the
locating machinery:

    <browsers>/chromium-1234/chrome-win64/151.0.7922.34.manifest

**The version is the NAME of a file beside the executable.** Fallback for a
layout without it (every Linux cell): the revision is in the path and the
package ships `driver/package/browsers.json` mapping revision to
`browserVersion`. Both routes are live -- the CI matrix runs two ubuntu cells
and one windows, so the matrix exercises them rather than an argument.

### 15.10 THE FULL SUITE EARNED ITS 21 MINUTES, and a clean clone did not

This wave ran, in increasing order of cost and apparent authority: the new
test file; the four affected files; the same five files IN A CLEAN CLONE. All
green. The full suite then found a red that is this wave's:

    FAILED tests/test_readers_outside_dom_are_a_pinned_inventory.py
      newly unwired: ['profile_version.read_profile_stamp']

**A CLEAN CLONE IS NOT A STRONGER VERSION OF A TARGETED RUN. It is the same
SCOPE with less contamination.** It answers "does my slice depend on somebody's
uncommitted file", which is worth knowing and is what it was run for. It cannot
answer "did adding a module change a fact about the PACKAGE", because that
question is not inside the files I named -- and I named the files.

This is 2026-09-05's law arriving from a new direction. That entry said a
targeted run clears SHAPE violations and never ENUMERATION ones, because an
enumeration guard fires on *somebody added one* and that condition does not
exist until it is added. The new half: **isolating the tree does not convert a
targeted run into a whole-package one.** Sorting reds by what the assertion is
ABOUT has a companion question -- what is the assertion QUANTIFIED OVER? A
guard whose subject is "every module in the package" is only ever answered by
running it over every module in the package.

Practical form: **adding a FILE to `linkedin_server/` is an enumeration event.**
Whatever else a wave runs, it owes the package-scope guards -- this one,
`test_reader_reachability`, `test_page_text_is_never_printed`,
`test_a_person_name_is_never_a_literal` -- which together take about 30 seconds
and would have caught this before the commit rather than after it.

### 15.11 The guard was right about the NAME, which is the rarer outcome

The remedy was NOT a line in `KNOWN_UNWIRED`. That dict is empty and its own
docstring says why: *"Do not read the empty dict as permission to add a line to
it; read it as the state a new line would break."*

The detector selects `read_*` functions no OTHER module calls. Every other
`read_*` in the package is an entry point somebody calls; this one was a step
inside `check()`, and the module IS wired -- `browser.start()` calls
`assert_no_downgrade`. So the function was reachable and was claiming a
vocabulary it did not belong to. Renamed `_read_profile_stamp`, matching the
three private helpers already beside it.

**Declaring would have moved "readers nobody can call" from a measured ZERO to
a declared ONE, permanently**, to avoid a rename. When a guard fires on
something you just wrote, the first question is not how to declare it -- it is
whether the guard has just told you something true about your own code.

## 16. The content tail, 2026-09-19

### 16.1 `tests/test_a_retired_row_rests_on_a_live_assertion.py`

**A CENSUS ROW RETIRED ON A SHIPPED ASSERTION GOES RED WHEN THAT ASSERTION
LEAVES.** For each retired row the guard reads the census STATE and the SHIPPED
ASSERTION together, so deleting a name from
`test_no_write_tool_names_a_third_party.FORBIDDEN_PARAMETER_NAMES` turns the
rows resting on it red rather than leaving three retirements standing on a rule
nobody ships any more.

`scripts/count_census_states.py` cannot do this and is not failing to: it counts
STATES, so a row retired on a live rule and a row retired on a rule deleted last
week are the same green to it. **That gap is the entire subject.**

**SHOWN FAILING THREE WAYS, each against a COPY so no contended file was
edited, and two of the three carry a discrimination case:**

    natural, before the census edit   RED   3 failed / 5 passed -- the STATE
                                            check red on all three rows while
                                            the ASSERTION check was GREEN on all
                                            three
    MUT-1  a row deleted from a copy   RED   named MISSING rather than passed over
           discrimination C10          PASS  the mutation is row-specific
           control: census readable    PASS  so the red is about the row
    MUT-2  'collaborators' removed
           from the forbidden set      RED   named the assertion
           discrimination C10          PASS  C10 rests on 'mentions'

**THE NATURAL RED IS THE ONE WORTH COPYING AND IT COST NOTHING.** Written
BEFORE the census was edited, the guard failed on exactly the property that was
not yet true and passed on the property that already was. That is a
discrimination proof obtained from the tree as it stood, with no mutation at
all -- and it is only available if you write the guard before you make the
change it will assert. Written afterwards it would have gone green on the first
run and proved nothing.

**TWO CONTROLS, because a guard that reads an empty corpus refuses nothing:**
the census must parse >= 80 `C` rows and contain `C1`, and the imported
forbidden set must hold >= 10 names. A slice rename or a table reformat would
otherwise leave every assertion passing over zero rows and reading as coverage.

**WHAT IT DOES NOT ASSERT, stated so it is not read as wider than it is:** it
does not claim any row is CORRECTLY retired -- that is a judgement no test makes
-- and it does not require a row to retire because a rule exists. It asserts
only that a retirement and its stated reason cannot be separated.

### 16.2 The law it discharges, and why prose could not

The article-publish wave closed with this and could do nothing else with it:

> **A RULING NOT ATTACHED TO THE ROW IT DECIDES GETS RE-DERIVED.** Four of this
> wave's six blockers were answerable from documents already in the tree --
> the operator's typing ruling living in a TEST DOCSTRING, A9's
> closed-vocabulary decision, the ledger's own merge rule, and an existing
> EXCLUDED-RULED note. Nobody had joined any of them to the rows they settle.

It wrote the law into an audit document, which is asserted by nothing. **Two
weeks later its own two ruled rows still read GAP**, because the same wave had
correctly declined to edit the ledger in the time it had and nobody picked the
intention up. The law described its own future accurately and could not prevent
it.

**THIS IS SECTION 3'S DISEASE ONE LEVEL UP.** There, a guard measured a NAME
instead of a CONTRACT. Here, a finding was recorded as PROSE instead of as an
assertion -- and prose is the guard that can never fire. The remedy is the same
shape both times: bind the claim to something a test can read.

### 16.3 A NEW INSTANCE OF THE STAGING WINDOW, and the reading that failed was the good one

Recorded because the register already holds two instances and this one narrows
the rule rather than repeating it.

Commit `ccbc62f` carries 12 insertions where 11 were staged. The twelfth is
another wave's census row, written in the seconds between the check and the
commit. The wave had staged by name, run the identity sweep AFTER staging, and
read **`git diff --cached` LINE BY LINE** -- eleven rows, all its own.

**`--only` WAS WORKING EXACTLY AS DESIGNED AND COULD NOT HELP.** It kept two
other waves' dirty census slices out of the commit, which is the failure it
exists to prevent. The neighbour's line was inside a path this wave legitimately
named.

**THE NARROWING:** the register's existing entries record that `--numstat` is
the file-level check wearing the line-level check's costume. True, and
insufficient as a remedy. **A line-level `git diff --cached` is the correct
check and it still loses, because the window is not between the flag and the
commit -- it is between the READ and the commit, and no flag moves that.**
Reading the staged lines narrows it to seconds. It does not close it.

Handled per the sanctioned protocol: adopt-commit, credit in a follow-up
(`aecec70`), the swept content checked for disclosure (shipped identity sweep,
PASS, 0 hits), the neighbour's line left byte-identical, and the author NOT
guessed -- a send to a guessed idle name forks that agent, so it was routed to
the lead who holds the roster.

### 16.4 A MEASUREMENT I WATCHED GO STALE INSIDE THE PARAGRAPH WRITTEN TO RECORD IT

The same wave wrote `GAP 366 / EXCLUDED-RULED 233` into an audit section, and
the counter run **in the same minute** read `GAP 362 / EXCLUDED-RULED 234`.
Neither reading was wrong: three census slices were dirty and other waves were
retiring rows while the sentence was being typed.

**SO A CENSUS TOTAL IN A MULTI-WRITER TREE IS A READING WITH A TIMESTAMP AND
NEVER A STATE.** What a wave can honestly publish is its own DELTA, named row by
row. This is `relayed-measurements-go-stale` arriving at a distance of about
forty seconds, which is shorter than anybody had previously measured it.

---

## 14. The article-publish wave, 2026-09-05 -- LIFTED FROM WHERE IT WAS STRANDED

**THIS ENTRY IS NOT THIS WAVE'S WORK AND I DO NOT VOUCH FOR IT.** It is lifted
VERBATIM from `_audit/2026-09-05-article-publish.md` section 10, where its
author parked it with the instruction *"Whoever holds `INSTRUMENTS.md` can lift
the block below verbatim; it is written as a register section and needs no
editing."*

**IT HAD BEEN STRANDED FOR TWO WEEKS.** Its author staged it into this file and
found the staged diff carried 118 lines of which 49 were another wave's, backed
their own 69 lines out, left the neighbour's byte-identical, and moved the entry
to their audit document -- exactly the behaviour this register prescribes. The
register then went 13 -> 15 and neither instrument below appears anywhere in it.
**The correct move under contention left the entry unreachable, and nobody
noticed for a fortnight.** That is the cost of the append-only hazard stated as
a number rather than as a risk.

**ITS NUMBER IS OUT OF ORDER ON PURPOSE.** Section 14 is the slot its author
predicted would be taken; it was not taken, it was left empty. This file is
APPEND-ORDERED by its own header rule -- *an in-place insert into a contended
file loses somebody's work* -- so the entry is appended here and numbered 14,
which is what that rule costs and what the header already warns a reader to
expect.

### 14.1 `tests/test_no_write_tool_names_a_third_party.py`

Parses `server.py` with `ast`, enumerates every `linkedin_*` function, and
refuses a parameter whose VALUE would be another member carried into published
content -- `mention(s)`, `tag(s)`, `collaborator(s)`, `invitee(s)`, `celebrant`,
`honoree`. Shown failing under a planted `mentions` parameter; a `tag` case
stays green under that mutation, which is the discrimination proof. Carries a
control pinning >= 30 tools parsed, because a rename of the `linkedin_` prefix
would otherwise leave every case passing over an empty corpus.

**THE PATTERN WORTH REUSING: EXEMPT BY NAME, NEVER BY SILENCE.**
`audience`/`visibility` are ADMISSIBLE under Amendment A9's closed-vocabulary
ruling and are listed in a `RULED_ADMISSIBLE` constant with A9 cited, plus a
third test asserting the two sets stay disjoint. A guard that forbade them by
omission would read, six weeks from now, as forbidding the very parameter a
written ruling permits -- and nobody would be able to tell the omission from a
decision.

### 14.2 `tests/test_the_audience_reader_arrives_with_its_contract.py`

`server._composer_audience_is_readable()` lifts `linkedin_publish_post`'s
refusal by FEATURE DETECTION -- `callable(getattr(dom, _COMPOSER_AUDIENCE_READER,
None))`. The reasoning beside it is sound: keying on the capability beats a
boolean that must be flipped by hand and goes stale.

**THE PROPERTY NOBODY WROTE DOWN: the act that re-arms an IRREVERSIBLE broadcast
under his own name is DEFINING A FUNCTION WITH THAT NAME.** A stub sketching the
interface satisfies `callable()` and opens the gate.

**That is section 3 of this register, arriving where it costs the most.**
`_redact` entered `_SANITISERS` on the strength of its name and carried no slug
rule at all; `_relation` was later admitted WITH the test that proves its
contract. This writes the same requirement BEFORE the reader exists, which is
the only order in which it is free.

The guard: if `dom.read_post_composer_audience` exists, a contract test for it
must exist too. Two controls -- the exact keyed string, and that the live
refusal still returns `audience_unread` -- so a rename fails there with a reason
instead of leaving the guard watching an attribute nothing consults.

**SHOWN FAILING IN-SUITE RATHER THAN IN A SIDE SCRIPT**, by monkeypatching the
name onto `dom` and asserting the guard turns red. Two details worth copying:
the demo **branches** and states which branch it took, so it cannot silently
invert into a vacuous pass once a contract test lands; and the main assertion
**skips** today with its reason rather than passing, because a test that passes
because its subject is absent is the worst green available.

### 14.3 Verified at lift time, 2026-09-19, rather than taken on trust

The entry above is the author's text. These are re-measurements of its two
load-bearing claims, taken by the lifting wave because a register entry is a
STANDING INSTRUCTION and a stale one is worse than an absent one:

    grep -n _composer_audience_is_readable linkedin_server/*.py
      server.py:6871  def _composer_audience_is_readable
      server.py:7031  if not _composer_audience_is_readable():

**One definition, one call site, both inside `linkedin_publish_post`** -- so
14.2's gate is still exactly as narrow as it describes. And both files still
pass at this tree, run together with the three surfaces they guard: **63 passed**.

### 16.5 SUCCESSOR TO 16.3 -- "no git-level fix" is wrong. It is a TRADE.

**Appended rather than edited into 16.3, under this register's own law: an entry
that is TRUE but one inference from being WRONG gets a successor, never a
charitable reading.** 16.3 is accurate about the window it measured and its
closing sentence overstates the conclusion. The correction came from the lead,
within the hour, and it is the useful half.

16.3 says the window is between the READ and the COMMIT and that no flag moves
it. True. It then implies there is nothing to choose between the two commit
forms. **There is, and it is a choice about WHICH NEIGHBOUR BEHAVIOUR YOU ARE
EXPOSED TO:**

    git commit --only <paths>   commits the WORKING TREE for those paths
                                PROTECTS from a neighbour's STAGED files
                                EXPOSES to their UNSTAGED edits inside yours

    git commit (plain)          commits the INDEX exactly as staged
                                PROTECTS from a neighbour's working-tree edits
                                EXPOSES to anything they STAGED

Neither is airtight. **So the form is chosen by what the neighbours around that
file actually DO, not by which flag is safer in general:**

* **A shared census slice or register -- several waves EDITING, rarely staging
  -- takes the INDEX form.** That is the case 16.3 lost: the neighbour's line
  arrived in the working tree, which is precisely the side `--only` exposes.
* **Your own new module while others stage freely takes `--only`.** That is the
  case it WON in the same commit, keeping two other waves' dirty census slices
  out.

**THE REFUSAL THAT MAKES THE INDEX FORM SAFE, and it is the transferable part:**
stage by name, then require

    git diff --cached --name-only

to equal EXACTLY your one path, and abandon-and-reset the path if it does not.
That does not close the window either -- it narrows it to the check-to-commit
gap. **What it changes is the FAILURE MODE: a rider becomes an ABORT instead of
a surprise**, and an abort is recoverable where a mis-attributed commit is
something you must then credit rather than undo.

**WHAT DOES NOT CHANGE, and it is the part that actually holds:** when you lose
the race anyway, adopt and credit, never rewrite. Rewriting HEAD in a tree
several waves are writing trades a mis-attributed line for something genuinely
hard to undo. 16.3's resolution stands; only its last sentence needed this.

**AND NOTE HOW THIS ENTRY CAME TO EXIST.** 16.3 was committed as a register
section -- a standing instruction -- roughly four minutes before it was
corrected. It was not caught by its author re-reading it. **A peer who had been
running the other form behind a refusal read the claim and knew it was a trade
from having paid for both sides.** That is the register's own section 3 disease
in the mildest possible form: an entry that measured its own instance correctly
and generalised one step too far, which is exactly the class a second reader
catches and the author cannot.

### 16.6 16.5's REFUSAL FIRED ON ITS FIRST USE, and the same run named the other form

Not a demonstration this wave constructed. It is what happened when 16.5 was
committed, four minutes after being written, against this file.

    git add _audit/INSTRUMENTS.md
    git diff --cached --name-only
      _audit/2026-09-19-hashtag-surface-live-evidence.md     <-- not mine
      _audit/INSTRUMENTS.md
      _audit/_census/messaging-and-content.md                <-- not mine

    -> REFUSAL. git reset HEAD _audit/INSTRUMENTS.md

**A plain commit would have swept two of another wave's files into a register
commit about not sweeping other waves' files.** The refusal turned that into an
abort, which is exactly the failure-mode change 16.5 claims and the only thing
it claims.

**AND THE SAME READING THEN CHOSE THE OTHER FORM, which is 16.5's actual
point.** The neighbour was STAGING, not merely editing -- so by 16.5's own table
this file was no longer the index-form case, and `--only` was correct for this
commit. It committed 56 insertions, **zero of theirs**, and **left their staged
index intact** (re-checked after: the same three paths, now grown to three,
still staged and untouched).

    the form is not a habit. it is a reading of what the
    neighbours are doing AT THAT MOMENT, and the reading is
    one command.

**By the time of the second check the neighbour's staged set had grown from two
paths to three** -- inside the span of a single commit. That is the window 16.3
measured, seen from the other side, and it is why the refusal is worth more than
the flag: the flag is a standing choice, and the window is a moving fact.

**WHY THIS IS ADMITTED AS A DEMONSTRATION AND NOT AS AN ANECDOTE.** This
register's bar is that an instrument enters only if it has been SHOWN FAILING. A
refusal is shown failing when it REFUSES something real, and this one did, on a
live tree, on its first use, with the thing it refused named. A planted version
would have been weaker evidence: this one did not know it was being tested.

## 17. The read tail, 2026-09-19

### 17.1 `tests/test_a_covered_row_names_the_artifact_that_covers_it.py`

**A COVERED census row goes RED when the artifact covering it leaves.** The
sibling of 16.1 and the other half of the same law: that one binds an
EXCLUDED-RULED row to the RULE that excluded it, this one binds a COVERED row
to the CODE that covers it. A census that can drift one way can drift the
other, and only the first direction had ever been looked for here.

**THE ASSERTION THAT EARNS ITS PLACE IS A PASSTHROUGH.** `verified_job` is set
inside `dom.read_job_insight_panels`'s returned dict and reaches a caller ONLY
because `server.py` assigns that WHOLE dict to `insights`. So

    grep -n "verified_job" linkedin_server/server.py     -> nothing

and a field set in `dom.py` and named nowhere else looks exactly like a dead
field. **A FIELD-NAME GREP CANNOT SEE A DICT THAT PASSES THROUGH BY REFERENCE**,
which makes a passthrough the coupling most worth asserting: either end can be
edited away and nothing in between notices. Both ends and the join are
asserted, the join off the AST.

Shown failing three ways against copies, each with a discrimination case that
stays green: `insights` assigned something else (RED, J10 chain still passes);
`COMPANY_FILTER_KEY` renamed (RED, K10 join still passes); a banked row reverted
to GAP (RED naming the row, K10 still passes). Plus a control that both slices
are readable.

**FIRST-RUN BUG, recorded because this register has measured that every fresh
instrument has one:** `ast.unparse` renders string subscripts with SINGLE
quotes, so a target check written `["insights"]` never matched and the guard
failed for a reason unrelated to the code under test.

### 17.2 `scripts/_probe_job_collections_live.py`, and the control that fired TWICE

**ADMITTED AS AN INSTRUMENT BECAUSE ITS CONTROL REFUTED ITS OWN AUTHOR TWICE,
on live inputs, without being planted.** That is a stronger demonstration than
a mutation: it did not know it was being tested.

    marker 1  "/jobs/view/" hrefs        0 on the target page
              SAME MARKER on /jobs/search/, which certainly lists jobs
                                         0  -> the zero measured the MARKER
    marker 2  control["href"]            "(no href)" on 147 of 147 controls
                                         -> looks exactly like a page with no
                                            links, and is the boundary working

**THE MEASUREMENT THAT MATTERS TO EVERY FUTURE READER ON THESE SURFACES:**
`dom.read_surface_census` carries **`has_href`** and **`href_shape`** and
**never hands out a raw href by construction.** Asking it for `href` returns a
shape indistinguishable from absence. It is a CENSUS -- it counts and shapes --
and shaping is exactly what makes it unusable as a parser. That is the shaper
doing its job, not a defect, and it is worth one sentence in a brief rather than
an hour per wave.

**THE OTHER DISCIPLINES IT CARRIES**, all copied rather than invented: the
boundary is asked BEFORE any navigation; `_relation` is byte-identical to the
groups/events copy that was admitted to `_SANITISERS` WITH the test proving its
contract; the invitation badge is read before and after (**identical**, so the
load consumed nothing -- a counter that must NOT move and does not is the only
evidence the instrument can tell the difference); it REFUSES to run without
`LINKEDIN_CDP_ATTACH=1`; and it closes the tab it opened -- **the page, never
the context.**

**AND ONE INSTABILITY IT RECORDED RATHER THAN SMOOTHED:** the same address read
75 controls on one run and 93 about five minutes later. A count off that surface
is a reading with a timestamp.

### 17.3 `linkedin_server/collections_page.py` -- the vocabulary travels INTO the page

**THE THIRD AND STRICTEST POINT ON A LINE THIS REGISTER ALREADY HOLDS.**
`groups.py` is structurally name-free because no name is a PARAMETER; `menus.py`
is structurally name-free because `classify` is pure and returns only its own
literals. Both still let a page string enter the process.

**This one does not.** The vocabulary is shipped INTO the page, the comparison
happens in the document, and what crosses the CDP boundary is a POSITION IN A
TUPLE defined in the module. A label is not redacted, not shaped, and not
present -- which needs no argument about what a shaper can recognise.

Out-of-range REFUSES rather than clamps, because a clamp silently renames one
grouping to another. A zero card count is kept distinct from an absent one.

**ADMITTED ON A CONTROL THAT SHIPS WITH IT, and the reason is the transferable
part.** Its first live read matched ZERO of five, and **a matcher that returns
zero everywhere is indistinguishable from a broken one**. The same in-page code
therefore runs against a DETACHED container built from a synthetic fixture --
no navigation, no page load -- and matched **5 of 5 plus 1 decoy unmatched**, so
it matches AND discriminates.

    THE RULE: a reader whose answer is a COUNT must ship the input that
    makes its count non-zero. Otherwise "nothing found" and "nothing
    works" are the same output, and only one of them is a finding.

With that control firing, the live zero became a measurement: 79 nodes scanned
across headings, tabs and buttons, none of the five matched, identical across
two reads, on a page carrying 53 cards. Shown failing besides: a clamping
`term_for` and an alphabet leak, each with a discrimination case, plus an
in-suite reorder demo asserting the SPECIFIC harm -- that the same index
resolves to a different term.

## 18. The anchor reader, 2026-09-19

### 18.1 `linkedin_server/anchors.py` -- route SHAPE, and the hazard class is counted

The fourth and strictest point on section 17's line. `groups.py` takes hrefs
somebody else read; `menus.py` is handed a label and returns only its own
literals; `collections_page.py` ships a vocabulary in and gets an index back.
**This does the same for ROUTES, and the reason it had to is sharper: an anchor
reader that can see hrefs can see `/in/<slug>`, and a slug is a name.**

Closed alphabet of 13 route classes. `member_profile` is index 0 and is
COUNTED, NEVER DESCRIBED. `term_for` REFUSES out of range rather than clamping,
**because a clamp at the low end renames anything into the hazard class.**

### 18.2 THE LAW: A PREDICTED HARM IS NOT A MEASURED ONE, AND MINE WAS BACKWARDS

The segment rule -- a route term must be a whole path segment at a fixed
position -- is `menus.py`'s `Star Anise` scar generalised. Writing it, I also
wrote down the harm I expected from the containment version: *a name-bearing
anchor moves OUT of `member_profile`.*

**Run in a page against the control fixture, it did the reverse:**

    member_profile   1 -> 4       help_article  1 -> 0
                                  messaging     1 -> 0
                                  school_page   1 -> 0

`in` is a substring of `linkedin`, `messaging` and `institute`. **Three
non-member routes were swept INTO the hazard class.** Over-reporting it is not
the safe direction: it makes the one count a caller must never publish
per-record wrong by 4x.

**AND THE DEMONSTRATION UNDERSTATED ITS OWN RESULT.** Its branch tested only
whether the count FELL, and printed *"member_profile held; the harm landed on
other classes"* -- while the hazard count had quadrupled. **A harm check written
from the author's model of the risk reads the measurement through that model.**
Section 14's law one level on: there the probe INPUT came from the author's
model; here the probe's INTERPRETATION did.

    Practical form: when a mutation demo reports "no harm on the axis I
    watched", diff EVERY class before believing it. The axis you did not
    watch is where a prediction that was wrong shows up.

### 18.3 A CONTROL WITHOUT A WRITTEN EXPECTATION CANNOT FAIL

`CONTROL_EXPECTATION` is a dict in the module covering all 13 classes, and the
probe ABORTS unless the fixture reproduces it exactly. The fixture carries the
two anchors a containment design gets wrong -- a COMPANY slug containing the
`school` term, and a MEMBER slug containing the `company` term. **Synthetic and
deliberately not people**, for the reason `menus.py` uses a spice.

### 18.4 A SINGLE RUN OF A COMPARISON IS NOT A COMPARISON

Interleaved live reads gave, in run 1: premium repeats, collections does not --
which reads as *the reader is deterministic and the surface is not*. **Run 2,
minutes later, flipped both.**

> A control proves an instrument CAN speak; only REPETITION proves what it said
> was stable. That applies to a DISCRIMINATION exactly as it applies to a
> reading, and a discrimination is the more tempting one to publish because it
> arrives sounding like a conclusion.

**Where determinism is actually readable: the DETACHED fixture**, which holds
the input constant and reproduced its expectation on every run. A live repeat
varies the DOM and the reader together and can separate neither.

### 18.5 Found by reading the stream, not the exit code

`_badge` printed the invitation badge's raw `label`, which came back as a nav
element's accessible name -- a raw page string, in a wave whose whole subject is
not marshalling those. It carries no member name today, **and that is a fact
about what LinkedIn happens to put there rather than a property anything
enforces**; the navigation taint guard does not cover it, because a badge is not
navigation-derived. Now counted with a `label_present` flag, not shown.

## 19. The verdict certifier, 2026-09-19

`tests/test_a_verdict_earns_its_entry.py`. Built from the brief at
`_audit/2026-09-19-the-sanitiser-list-holds-two-kinds.md`; the wave's own
close is `_audit/2026-09-19-verdict-certifier.md`.

`_SANITISERS` holds two kinds of function and its certifier understands one.
SHAPERS map input to a derived output and are safe iff no input survives AND
they discriminate. VERDICT FUNCTIONS map input to one of a closed enumerated
set and are safe iff no input survives AND the alphabet is closed. **Four
proofs, every one shown failing in BOTH directions.**

    non_constant_returns   every return is a bare ast.Constant
    falls_off_the_end      no implicit None escapes a fallthrough
    measured_alphabet      the constant set, read off the AST
    members_spoken         two DIFFERENT members actually returned

### 19.1 THE INVERSION IS A MEASUREMENT HERE, NOT A PARAGRAPH

The brief's central claim is that the shaper table does not merely misfit a
verdict function, it **scores it backwards**. That shipped as prose, and prose
is what a later tidier overrules. It now runs as a control against the
sibling's **real** `MUST_DISCRIMINATE`, imported rather than copied so it
cannot drift away from the table it names:

    honest(url) -> one closed verdict for both halves   FAILS the arm
    leaky(url)  -> "landed on " + url                   PASSES the arm

Both directions asserted, so a table that separated nothing would also fail
this. **The shaper table is not blind, it is MIS-AIMED** -- its needle arm
still refuses the leak its discrimination arm rewards, and the two are welded
together over there. That is why widening the shaper table was never a
loosening, and the argument is now re-runnable rather than re-readable.

### 19.2 THE MUTATIONS, AND THE BOTH-DIRECTIONS RULE

Nine planted, nine died, zero survivors. Every proof is broken BOTH ways --
accept-everything and reject-everything -- because a check that refuses
everything certifies nothing and fails in the direction that looks like
diligence.

    M1  non_constant_returns -> []              6 derived-return arms die
    M2  non_constant_returns -> ['no']          both accept arms die
    M3  measured_alphabet -> frozenset()        the gained-member arm dies
    M4  members_spoken -> {'a','b'}             the mute-verdict arm dies
    M5  _returns_of -> naive ast.walk           the nested-return arm dies
    M6  falls_off_the_end -> False              the fallthrough arm dies
    M7  falls_off_the_end -> True               the fallthrough arm dies
    M8  _always_exits -> True                   the fallthrough arm dies
    M9  members_spoken -> one member            the mute-verdict arm dies

M5 earns its own line: it proves the false-red arm was MEASURED and not
assumed. The naive `ast.walk` really does count a nested helper's `return x`
as the outer function's alphabet, which would fail an honest verdict function
for a reason its author cannot fix -- and a false red is how a check gets
deleted.

### 19.3 THE PROTOCOL ABOVE WAS VIOLATED, AND THE WINDOW IS MEASURED

**Disclosed unprompted rather than found in review.** The first run of this
study planted its mutants in the LIVE `tests/` directory, writing
`test_zzz_mutant_scratch.py` and deleting it in a `finally`. The preamble of
this file says to copy the tree to a scratch directory first, and it says to
read it BEFORE planting a mutation. It was read after.

**The window, and why it differs from section 0's receipt.** Eight runs, each
leaving a collectable test file in a shared `tests/` for roughly one to two
seconds -- call it twelve seconds total. **No existing file was modified, so
there was no clobber risk**, which is the material difference from the wave
that mutated a real `writes.py`. The realistic failure was another wave's
`pytest tests/` picking up a file that then vanished, producing unexplained
reds in somebody else's run and costing them a triage. Non-destructive, and
still not mine to spend.

It was then **re-run under the protocol in full**: tree copied, resolution
under the copy ASSERTED rather than confirmed, one mutation at a time, only
the selector that should die, the file restored after each, and a clean
control run at both ends. Both compliant control runs report `16 passed,
4 skipped`. The numbers in 19.2 are from the compliant run.

### 19.4 A CONTROL THAT SELECTED NOTHING, IN THE HARNESS THAT ENFORCES CONTROLS

The compliant harness's own control step built its pytest node id by appending
`"::"` unconditionally, so both the before and after control runs selected
**zero tests** and printed `no tests ran` -- a control that could not fail,
inside the study whose entire purpose is proving that checks can. It reported
`final control passed: False` and was caught by READING THE OUTPUT rather than
the exit code.

The repair is a guard rather than a fix: `run_selector` now asserts that
`"no tests ran"` is not in the summary line, so a selector that matches nothing
raises instead of reading as a pass.

> **A HARNESS THAT PROVES CONTROLS IS NOT EXEMPT FROM NEEDING ONE.** This is
> the third time in one wave that the instrument caught its own author: the
> no-discrimination test matched its own assertion text, the AST walk compared
> nodes with `==` instead of identity, and the first mutation harness's regex
> missed every target because they carry return annotations -- reading text
> where it should have read structure, which is this file's whole subject
> arriving in the tool that measures it.

### 19.5 WHY THE ENROLMENT TABLE IS EMPTY, AND WHY THAT IS THE ENTRY

`VERDICTS` ships with no real rows. Three candidates were measured against all
four proofs -- `_landing_class` (5-member alphabet) and `is_read_url`
(`True`/`False`) certify today; `_why_refused` is refused on one
`%`-interpolated return whose token comes from a runtime module attribute.
**None was enrolled, because this wave wrote none of them.** Enrolment ASSERTS
a contract is safe and that is the author's claim to make; a measurement is not
an enrolment.

An empty table makes every parametrized arm SKIP, which is why the controls
above are not decoration -- they are the only thing holding the file up until a
first row lands. `test_the_enrolment_table_is_empty_by_design` pins the
emptiness so the first enrolment is a deliberate act and not a quiet one, the
same handshake as the `_SANITISERS` pin in the sibling file.

### 19.6 THE HARNESS IS DISPOSABLE, AND THE MEASUREMENT IS NOT

The mutation harness is **declared disposable** rather than harvested: it
rewrites a tree and plants mutants, which is a thing to do deliberately under
the protocol above and not a thing to leave lying in `scripts/`. What is
durable is this entry plus the four proof functions, which are importable from
the test module and were used exactly that way to measure the three candidate
sites without enrolling any of them.

## 20. The CI instruments, 2026-09-19

CI had been red since 2026-09-05 and unrun since. These three are what recovered
it. Each is entered because it was **shown failing** — the register's own second
law — and each names the control that showed it.

### 20.1 THE LAW: A PROBE THAT CANNOT REACH THE DEFECT RETURNS THE SAME GREEN AS HEALTH

The inherited premise was *"history-dependent tests cannot resolve SHAs on an
orphan branch."* It was TRUE. It was "refuted" by grepping
`rev-list|rev-parse|log|cat-file|merge-base`, finding two files, running them
against a shallow clone, and getting **27 passed in 19.42 s**.

**That grep cannot match `git show <sha>:<path>`**, which is the shape that
actually breaks. The measurement was real; the instrument was blind; the
conclusion was wrong for 8.5 hours, during which the whole suite was paid for
locally.

**Before trusting a clean probe, show it going RED on a known-bad input.** A
green from an instrument that cannot see the defect is indistinguishable from a
green from a healthy system, and it is the more dangerous of the two because it
closes the question.

### 20.2 The shallow-vs-full clone control — does this suite need history?

```bash
git clone --quiet --depth 1 --single-branch --branch <b> "file://$PWD" /tmp/shallow
git clone --quiet           --single-branch --branch <b> "file://$PWD" /tmp/full
# run the same file in each
```

**SHOWN FAILING, same commit, same tests:** shallow **1 passed, 6 errors**; full
**6 passed, 1 failed**. Both arms bite — the shallow arm reproduces CI's
`ERROR at setup`, and the full arm's single failure was a real defect the errors
had been hiding (a census map with 427 data lines against 409 frozen GAP rows).

**What it settled:** `actions/checkout` defaults to `fetch-depth: 1`, and this
suite pins frozen baselines by literal SHA (`build_blocker_map.FROZEN_REF =
"1c08e5f"`, `test_connections_reader` pins `84dccba`). Fix is one line per
checkout step. **This control is the cheapest way to answer "is a shallow
checkout enough" for any repo, and it answers in seconds.**

### 20.3 `uv run --python <floor>` — run a CI matrix cell on a box that has no such cell

```bash
uv run --quiet --python 3.10 --with pytest --no-project -- \
    python -m pytest tests/<file>.py -q -p no:cacheprovider
```

The build box is **windows py3.13 only**; the matrix is ubuntu 3.10, ubuntu
3.13, windows 3.13. Two of three cells had never been exercised here.

**SHOWN FAILING:** `test_the_package_compiles_on_its_oldest_python.py` reported
**4 failed** on a real 3.10 while passing on 3.13. After the fix, the same
command **immediately surfaced a SECOND instance of the identical bug**. An
8-minute CI round trip surfaces those one at a time.

**The bug class it catches: A GUARD WRITTEN TO POLICE A LOWER BOUND, ONLY EVER
EXECUTED ABOVE THAT BOUND.** `lint.violations()` calls `ast.parse`, and its
fixtures are PEP 701 constructs — legal from 3.12, a `SyntaxError` before it —
so on the floor the PARSER refused the fixture before the rule could fire. The
guard for the 3.10 floor could not itself run on 3.10.

**LIMIT, stated because it matters:** this does NOT cover the ubuntu-vs-windows
axis. Path separators, drive letters, junctions, symlink privileges and POSIX
absolute paths still need a real Linux runner — and that axis produced its own
defect the same day (20.4). For those, CI is the only instrument.

### 20.4 THE LAW, SECOND FORM: A CONTROL THAT CANNOT FIRE ON A PLATFORM CERTIFIES NOTHING THERE

`test_that_forced_failure_can_actually_fail` exists to prove the path-scrubbing
assertion CAN fail. It did that by asserting the unscrubbed message carries a
**DRIVE LETTER** — which is only how "absolute" looks on Windows. On ubuntu the
message read a POSIX path and the control failed **in its own words**: *"the
unscrubbed message carried no drive letter, so the assertion above proves
nothing on this platform."*

**It was right about itself.** The repair is `ABSOLUTE_PATH = DRIVE_LETTER if
os.name == "nt" else POSIX_ABSOLUTE`, verified in BOTH directions: it matches
CI's real unscrubbed message and does NOT match the scrubbed relative one, so it
cannot go inert either way.

**THREE VARIANTS OF THIS ONE LAW LANDED ON 2026-09-19**, and all three looked
green: a control that could not fire on Linux; an identity guard silently
disarmed in every worktree (gitignored wordlist, and git does not carry ignored
files into a linked worktree); and a floor guard that could not run on its floor.

### 20.5 The two-root resolver probe — which tree is being gated?

```python
spec = importlib.util.spec_from_file_location("bg", "<gate>.py")
m = ...; spec.loader.exec_module(m)
print(m._tree_being_committed(), m._tooling_root())   # run from main AND from a worktree
```

**SHOWN DISCRIMINATING:** from the main checkout both roots are the same; from a
linked worktree content=worktree, tooling=main, venv still reachable. The
unfixed copy collapses both to the script's own checkout.

**What it settled:** the boundary gate read one tree's INDEX and ran the other
tree's FILES, because `REPO = Path(__file__).resolve().parent.parent` and
`.git/hooks` is shared. Both directions were live and the dangerous one is
silent — a guard a worktree commit BREAKS was checked against main's clean copy
and ALLOWED.

**The distinction the probe makes visible: GIT QUERIES RIDE `GIT_INDEX_FILE`;
FILESYSTEM READS FOLLOW `REPO`.** Measured from a probe hook: git exports
`GIT_DIR` and `GIT_INDEX_FILE` absolute into every hook, so `git diff --cached`
answers for the worktree even with `cwd` forced to main — which is why the
identity gate was correct by construction and must NOT be "fixed" the same way.
Pointing its `REPO` at the worktree would lose the gitignored wordlist and hit
`if not wordlist: ... ALLOWING`.

### 20.6 DISPOSABLE, declared

`scripts/purge_denied_term.py` is **not** disposable and already shipped; it is
the tool that unblocked a 14-day push freeze in four minutes. The ad-hoc probe
hook used in 20.5 (`core.hooksPath` pointed at a scratch dir for one commit) IS
disposable — its finding is recorded above and the technique is one line.

## 21. The blocker-map instruments, 2026-09-19

Four checks built while closing the eight blockers still PARTIAL. Two of them
caught their own author before they caught anything else, which is why they are
here rather than in a progress file.

### 21.1 `scripts/_check_jobs_range_directions.py` -- the 19 blockers nobody was watching

`_check_published_split.py` compares each blocker's held R/W split against the
ledger's published split, and SKIPS any blocker holding a jobs-slice row. Its
docstring says why: `jobs.md` keys direction by RANGE, not by row id. **That
was 19 of 88 published splits unwatched, including `COMPANY-PAGE-SURFACE`, the
largest PARTIAL in the map.** The ranges are machine-readable -- section 2 is a
table `| rows | gap | shape | R/W | REV |` whose first cell is a range spec --
so this expands them. 19 skipped -> 14 readable, 5 still blind.

**THE LAW IT ADDS: THE SAME NOTATION MEANS DIFFERENT THINGS IN A PER-ROW TABLE
AND IN A RANGE TABLE.** In `messaging-and-content.md` an `R/W` cell means THAT
ROW both reads and writes. In `jobs.md` section 2 a `R + W` cell means the
BLOCK contains both -- `70-73` is "resume upload, list, delete, download", four
rows of mixed direction, not four rows that each do both.

**SHOWN FAILING, AND IT FAILED IN THE DIRECTION THAT LOOKS LIKE A FINDING.**
The first draft mapped `R + W` to `RW`. That put 5 phantom `RW` rows into
`FILE-UPLOAD-UNSANCTIONED` and 7 into `OPEN-TO-WORK-MODAL`, and both then
reported **OVER on a direction no row in them carries** -- two new over-runs
that would have been argued rather than doubted. Compound cells now resolve
nothing and the unresolved count is printed, so the reading's coverage is
visible instead of implied.

**CONTROLS.** `--control-blind` blanks one range's direction cell and requires
its rows to move into UNRESOLVED rather than keep a stale reading.
`--control-overrun` inflates one blocker's held writes and requires the printed
table to NAME it -- **and it injects into a blocker the report calls "within
split" on the real data.** The first version injected into
`COMPANY-PAGE-SURFACE`, which the report already names for a different
direction, so the control passed whether or not the injection did anything: it
was measuring the baseline, not the instrument.

### 21.2 `scripts/_check_refile_destination_credit.py` -- COMPLETE over a blocker that is short

`RE_FILED` fixed the SOURCE side of a re-file: a blocker short a row that now
lives elsewhere reads ACCOUNTED rather than PARTIAL. **Nothing fixes the
DESTINATION side.** The moved row still counts toward the receiving blocker's
published total, so an incoming re-file pays for one of ITS OWN published rows
that nobody recovered, and the verdict prints *"COMPLETE -- every published row
recovered"* over a blocker that has not recovered them.

    SEARCH-RESULTS-SURFACE   publishes 21, holds 21, 4 incoming -> 17 of 21
    FEED-PREFERENCES         publishes  1, holds  1, 1 incoming ->  0 of 1

**THE LAW: A COUNT-NEUTRAL MOVE IS INVISIBLE TO EVERY COUNT ASSERTION, BY
CONSTRUCTION.** That is the same structural blindness `_check_published_split`
exists for, one level up -- and the split caught one of these as "+1R on
`SEARCH-RESULTS-SURFACE`" when the real figure is four rows.

**CONTROL.** `--control` adds a synthetic incoming re-file at a blocker the
real data does not name, and requires the report to name it.

### 21.3 `scripts/_sweep_frozen_rows.py` -- the sweep every "family exhausted" verdict was run by hand

Telling a MISSED ROW from an OVER-COUNT means answering one question: does any
UNASSIGNED row belong to this family? Every such verdict in this repository has
rested on somebody running that sweep by hand and committing only the
conclusion, so the next wave re-ran it from memory and the one after took the
conclusion on trust.

**IT IS EVIDENCE FOR THE NEGATIVE ONLY, and the docstring says so.** A name
match is not evidence for an assignment. But if a word naming a blocker's
family returns rows and every one is already filed, the family is closed.

**CONTROL, BOTH ARMS, BECAUSE ONE ARM PROVES NOTHING.** A word the frozen set
certainly contains must return hits; a word it cannot contain must return none.
A sweep that only ever confirms cannot be shown to discriminate; one that only
ever misses cannot be shown to see.

### 21.4 `scripts/_check_duplicate_rows_share_a_blocker.py` -- and a shape pairwise similarity cannot see

Built to test one premise: `blocker-assignments.tsv` admits `P B7` to
`BADGES-SURFACE` on an arithmetic requiring that `B8` and `K9` *"collapse to
one slot"* -- that one blocker cannot hold two frozen rows of one capability.
Measured: **15 near-duplicate pairs are filed to ONE blocker, 6 of them
intra-slice.** The premise is false.

**THE SECOND ARM IS THE ENTRY.** A compound row split across a slice boundary
into halves is INVISIBLE to pairwise similarity: `M C79` *"Follow or unfollow
member articles"* scores **0.50** against each of `N 41` and `N 42`, under any
useful threshold, while its token set is wholly CONTAINED in their union. A
wave running only the pairwise arm reports the two halves as unrelated to a row
sitting in the very blocker they are candidates for.

**SHOWN FAILING AS A COINCIDENCE GENERATOR.** Bare containment returned **1217
hits** -- nearly all a row plus an unrelated bystander carrying the one missing
word. Three STRUCTURAL constraints cut it, each describing the shape rather
than tuning the output: the two halves live in one slice and the compound in
another; neither half may cover less than half the compound's tokens; neither
may already contain the whole. **A detector tuned until it agrees with the
reader is the reader wearing an instrument's clothes**, which is why the fix is
stated as three shape rules and not as a threshold.

**CONTROLS, ONE PER ARM.** Pairwise must find `M C83`/`P L4`, which
`2026-09-19-the-five-requests-ruled.md` names by hand. Containment must find
`M C79` inside `N 41` + `N 42`, which `2026-09-19-partial-blockers-closed.md`
names by hand. An arm that misses its known pair is blind and its silence means
nothing.

### 21.5 THE METHOD THAT PAID BEST: CHECK THE CLAIMS YOU DO NOT NEED

`network.md:590` is a table of eight family claims and one verdict needed
exactly one of them. Checking the other seven:

    5 of 8 direction counts reconcile.  3 are wrong, each by exactly one.
    8 of 8 id lists are right.

So the table is reliable for WHICH ROWS are in a family and only 5-of-8
reliable for HOW MANY read and write -- and the verdict happened to need the id
list for its exclusion and a direction count that was among the five. **Leaning
on the direction count alone would have been one wrong claim from a wrong
verdict, with nothing to signal it.** The same method priced two other sources
the same hour: `scripts/_probe_jobs_tail_boundary.py` transcribes three row
ranges, the two checkable ones land on the published count exactly and the
third -- the contested one -- over-names by one; and `linkedin_server/menus.py`
groups menu terms under blocker-named headings whose sizes are 10/7/2/1 against
published 10/2/1/4, which is why membership there was reported as necessary and
not sufficient.

### 21.6 DISPOSABLE, declared

Nothing from this wave is disposable. All four scripts are committed under
`scripts/` and all four carry controls.

## 22 THE IMPACT GATE, AND THE THREE MUTATIONS THAT KILL IT

`scripts/impact_gate.py` -- selects the tests a change can break, runs exactly
those plus a corpus-wide floor, and prints what it did NOT run.
Control: `tests/test_impact_gate_selects_data_dependencies.py`, 13 tests.

**WHY IT IS ADMITTED.** A selector is the hardest thing in this repository to
red-proof, because the two ways it can be broken look identical from outside:
one that returns EVERYTHING never refuses, one that returns NOTHING never
fires, and both print calmly. So every rule in it is disarmable by keyword and
the control asserts BOTH arms of each.

### 22.1 THE MUTATION THAT KILLS IT, run 2026-09-20

    scripts/impact_gate.py   data_coupling: bool = True  ->  False

    3 failed, 10 passed in 4.37s
      test_the_census_ledger_selects_the_test_that_caught_it
      test_the_census_evidence_table_selects_it_too
      test_the_selection_travels_the_two_hop_chain_and_not_a_coincidence

Restored, `diff -q` clean, 13 passed in 10.9s. The negative arm
(`test_reverting_the_data_rule_loses_the_test_again`) runs the disarmed
selector on every CI cycle and asserts it reaches NOTHING -- so a selector
rewritten to return the whole suite reddens the negative arm, and one rewritten
to return nothing reddens the positive arms. There is no broken selector that
passes both.

### 22.2 THE DEFECT IT EXISTS FOR, reproduced before it was built

Staging the reverse of `5d0efb5` -- the `**CORRECTED BY:**` marker that split a
table `scripts/build_blocker_map.py` parses -- and putting it to the existing
`scripts/pre_commit_boundary_gate.py`:

    boundary gate:  exit 0, ZERO bytes of output, ZERO tests run
    truth:          tests/test_blocker_map_is_derived.py, 2 failed in 1.16s

`staged_paths()` keeps only `*.py`, so a `.md` never reaches the coupling rule;
and a data file defines no module-level constants, so reaching it would not
help. **A document that is also a DATA SOURCE is read by a PATH, and a path is
not a name.** The finished gate refuses the same tree in 25.7s, naming three
failures. `test_the_shipped_constant_rule_is_still_blind_to_this` pins the old
rule's blindness so a later simplification back onto it cannot be quiet.

### 22.3 PROSE IS NOT DEPENDENCY -- the calibration, with its numbers

Scanning RAW source for the ledger's name selected **158 of 170** test files;
making the text edge non-transitive took it to 93; three precision fixes took
it to 4, each found by checking a sample rather than by reasoning:

    strip comments + docstrings (tokenize + AST)      93 -> 9
      cause: readonly.py:2045 cites it in a # comment,
             server.py:185 quotes it in a docstring. Neither opens it.
    directory token requires a SWEEP VERB              9 -> 5
      cause: repo_paths.py holds Path("_audit") / "_sanitisation_key.json",
             naming the folder to reach ONE file in it.
    drop bare \bwalk\b, spell it os.walk               5 -> 4
      cause: it matched ast.walk, which traverses a syntax tree
             and no directory at all.

A selector returning 93% of the tree is not selecting; it is laundering a full
run through a narrowing story, which is worse than an honest full run because
it claims to have reasoned.

### 22.4 THE CORPUS-WIDE FLOOR, and the check it nearly disarmed

`always_run_files()` derives the tests whose file enumeration takes no input
from the diff -- `git ls-files`, a repo-root walk, or a sweep spanning two or
more top-level folders. 13 files, 1797 tests, 25.6s. They are coupled to
EVERYTHING and therefore selectable by nothing, so they run unconditionally.
Derived rather than listed, and
`test_the_floor_is_derived_and_still_finds_the_two_proven_guards` fails by name
if the detector ever narrows past `test_no_committed_identity.py` or
`test_page_text_is_never_printed.py`.

**THE TRAP, RECORDED BECAUSE IT IS THIS REGISTER'S OWN DISEASE.** The floor is
never empty. Had the plan been one merged list, the gate's "empty impact set"
alarm could never have fired again -- permanently satisfied by a guarantee that
says nothing about whether the analyser worked. A check that cannot fail,
introduced by the change meant to make the gate safer, and invisible because
everything stays green. `Impact.selected` and `Impact.always_run` are separate
fields, the alarm tests `selected`, and
`test_the_floor_does_not_mask_an_empty_selection` asserts it.

### 22.5 THE GUARD THAT CONVICTED THE GATE'S OWN AUTHOR

First dogfood run -- the gate applied to its own staged change -- came back RED:

    tests/test_an_outage_is_never_filed_as_an_absence.py
      ::test_no_probe_returns_a_falsy_datum_from_an_exception_handler
      impact_gate.py:225

`code_text()` returned `""` from an `except OSError`. Empty string means "this
file mentions nothing"; unreadable means "unknown" -- the same value to every
caller, so an I/O error would have silently REMOVED a candidate from the plan.
That is the exact failure the gate exists to prevent, reproduced inside the
gate, found by the suite rather than by its author. Repaired by taking the
remedy the guard itself named -- `None`, and widen at the call site -- rather
than the one that clears the red.

### 22.6 DISPOSABLE, declared

Nothing. `scripts/impact_gate.py` is committed with its control, and
`scripts/impact_gate_suite_size.json` is a cached denominator stamped with the
commit it was taken at, so its staleness is visible rather than assumed. The
probe used to size the floor was a scratch file and IS disposable; its result
is the derivation in `always_run_files()`, which is checked by 22.4.

## 23. THE NEWSLETTER BUILD WAVE, 2026-09-20

### 23.1 `scripts/_probe_newsletter_surface_shape.py` -- READ THE CAPTURE AGAIN

**THE PATTERN, AND IT IS THE ENTRY'S REAL SUBJECT: A LIVE RUN'S CAPTURE
ANSWERS MORE QUESTIONS THAN THE RUN ASKED, AND RE-READING IT COSTS NOTHING.**

`scripts/_probe_newsletter_subscriptions_live.py` opened the newsletters
manager on 2026-09-05, wrote FOUR questions into its own header, answered two,
and left two open. Those two sat open for fifteen days -- behind a page load
that had already been paid for, on an account where the load is the expensive
part. This probe answers both offline, in seconds, with no browser, no network
and no counter of anybody's spent.

Generalised: **before costing a live read, ask whether a capture on disk
already holds the answer.** This repository gitignores its captures precisely
because they are made of other people's publications, which makes them easy to
forget and cheap to re-interrogate.

### 23.2 THE PATH REDUCER THAT INVERTS THE ALLOWLIST

The sibling `_probe_events_surface_shape.py` reduces a path by replacing the
segment AFTER a known keyword. That leaves a segment somewhere the author did
not anticipate surviving verbatim.

This one inverts it: `shape.census_substitute` runs first (so the placeholders
this repository authors survive as themselves), then **EVERY segment outside a
closed product vocabulary becomes `<seg>`.** A surviving identifier stops being
unlikely and becomes impossible. Cost: an unfamiliar product word reads as
`<seg>` until somebody adds it, which is the safe direction.

### 23.3 THE CONTROLS, AND ONE OF THEM IS THE WHOLE FINDING

The findings here are ZEROS -- no analytics route, no subscribe control, no
unsubscribe control -- and **a zero out of a broken matcher is
indistinguishable from a zero out of a page.** So:

* `--control` runs the identical word census over a synthetic document that
  DOES carry every finding word and requires each to be NAMED. Without it a
  zero here is not a measurement, and the script says so in its own output:
  *"A zero above is a measurement ONLY if --control passes."*
* The reducer is shown CHANGING a person-shaped slug. The needle is READ OUT
  OF THE TRACKED FIXTURE at run time rather than pasted, so no new invented
  person enters the tree and the control follows the corpus. A missing needle
  is a VOID, not a skip.
* CROSS-INSTRUMENT AGREEMENT: the newsletter-anchor total must equal the 10
  that `newsletters.read_newsletter_subscriptions` measured through Playwright
  on the same page. A regex and a DOM walk are different instruments, so
  agreement is evidence and disagreement VOIDS every tally below it.
* An impossible attribute must stay at zero -- **AND VOIDS THE RUN WHEN IT
  DOES NOT, which the first draft did not do.** That draft printed `FAIL` and
  then printed every tally below it with exit 0: a check that announces its
  own failure and certifies anyway, which is WORSE than not having it, because
  the word FAIL ends up four screens above a table that reads as data. Found
  by planting a matcher that cannot stay silent and running it, not by reading
  the code. **`scripts/_probe_events_surface_shape.py` has the identical shape
  and the identical gap** -- measured, its `silent` result is printed and never
  branched on -- and it is NAMED here rather than edited, because it is another
  wave's instrument and a one-line fix with the evidence attached is cheaper
  for its owner than a surprise in their diff.
* **AN ABSENT CAPTURE RETURNS 2 AND PRINTS NOTHING READABLE AS A TALLY.** A
  linked worktree carries no gitignored files, so this script run from one
  finds nothing, and an absence reported as a zero would have said *the page
  draws no analytics* about a file that was not there.

### 23.4 PRESENCE IS NOT A SIGNAL; THE ENCLOSING CONTAINER IS

Every needle is reported with its LANDMARK STACK -- tag names only, which name
nobody. That is what separated a create route that is the section's own header
action from one that would have been global chrome, and it is the difference
between an account-specific eligibility fact and a string every member sees.
The shipped reader inherits it: `newsletters.CREATE_SELECTOR` is scoped to
`main` and the document-wide count ships BESIDE it so the two can be seen
diverging.

**AND THE FIXTURE CARRIES THE DECOY THAT MAKES THAT ASSERTION REAL.** A second
create route outside `main`, which the live page does not draw -- the same
deliberate divergence as its eleventh anchor. `test_the_naive_document_wide_
selector_is_shown_getting_it_wrong` installs the obvious wrong implementation
by monkeypatch and measures it reporting 2/0 against the shipped 1/1. The
mutation is planted and fired, not described in a comment.

### 23.5 A LOCATOR THAT CAN MATCH DOCUMENTATION IS NOT LOCATING MARKUP

Caught on its own first run. `test_the_fixture_draws_the_create_route_twice_
and_only_one_is_in_main` located `<main>` with a bare `find` over the fixture
source -- and the fixture's own HEADER COMMENT, amended in the same commit,
names the `<main>` wrapper in prose. The locator hit the explanation, put the
decoy on the wrong side of the tag, and the test went red with a coordinate
triple that made no sense until the comment was read. Fixed by stripping HTML
comments before locating. **Any assertion that searches a fixture's SOURCE
rather than its DOM is searching its documentation too.**

### 23.6 DISPOSABLE, declared

Three scratch scripts in the session scratchpad -- an href tally, an element
and vocabulary census, and a landmark-stack locator for one word. All three are
superseded by the committed probe, which does what they did with controls.
Their results are the numbers in `_audit/2026-09-20-newsletter-built.md` and in
the probe's own output.

## 24 · THE LIVE-CAPTURE WAVE, 2026-09-20

`scripts/_probe_premium_surfaces_shape.py`. Six Premium-bearing surfaces,
captured live to `_state/` once and re-readable offline for ever. Five
controls, **each driven into its failing state in-process and each returning
non-zero**, then passing again afterwards.

### 24.1 A NEEDLE IN THE SOURCE IS NOT A NEEDLE ON THE PAGE

**The finding that would have inverted this wave's headline answer.** Three of
the six captures are about 1.4 MB and over 99 percent of that is the Ember
bundle, the i18n dictionaries and the lix blob -- rendered text is 0.2 to 2.5
percent of the document. Counting `inmail` over the RAW document returns 16 to
21 on three surfaces and **0 on all six** once `<script>`, `<style>` and
LinkedIn's `<code>` model payloads are stripped.

The first census here counted raw, and would have reported an InMail balance
present on three surfaces -- the exact opposite of the truth, on the one census
row the operator had asked about directly, with a number attached to make it
look measured. **Both counts now ship side by side, because the gap between
them is the finding.** The control: a needle repeated 400 times inside a
`<script>`, plus a drawn word that must survive; disarming `STRIPPED_TAGS`
voids the run.

### 24.2 A BUDGET-SHAPED REDUCER RULE LETS A PROFILE SLUG THROUGH

**Found by reading my own stdout, not my own code.** The reducer's first
version replaced a path segment only when it was LONG or DIGIT-BEARING. A
profile slug is neither, so `/in/<a real person>` printed verbatim -- a third
party's, and the operator's own -- into a terminal, off captures of his own
pages.

**A length-and-digit rule is a budget, and a budget is not a rule about WHERE
a match may land.** The rule that works is positional and unconditional: the
segment AFTER a member-bearing prefix (`in`, `company`, `school`,
`newsletters`, `pub`, `profile`, `organization`, `groups`, `showcase`) is
replaced whatever it looks like. Control 3 is built from that failure and
reproduces it on demand: reverting to the old rule reports **3 of 4 inputs
leaked** and voids the run. Nothing reached a tracked file; the captures that
carry names are gitignored and stayed there.

### 24.3 A ZERO NEEDS A NON-ZERO BESIDE IT, AND A VERDICT NEEDS A SECOND VERDICT

Two controls of the same shape. The census control names 19 needles on a
synthetic document carrying all of them, so a zero on a real page is a
reading; blinding `visible_text` voids it. The lix control puts a two-flag
blob carrying `enabled` and `control` to the treatment parser and requires it
to distinguish them -- because the wave's headline flag reads `control`, and a
parser that can only ever emit one value would say exactly that on any input.
Across the real capture it parses **376 flags spanning 26 distinct
treatments**, which is what makes the one `control` a measurement.

### 24.4 AN ABSENCE IS NOT A ZERO, AND IT EXITS 2

`_state/` carries no files in a linked worktree. A run that cannot find the
captures prints what is missing and **exits 2 without tallying anything** --
driven by pointing it at a nonexistent directory. These documents embed a
member urn inside the lix `trackingInfo` blob, measured, which is the concrete
reason they may never be committed rather than a general caution.

### 24.5 A GUARD THAT READS A DIRECTORY AS A FILE

Not this wave's instrument, and found by running the gate rather than reading
it. `committable_files()` in `tests/test_no_committed_credential.py` sweeps
tracked PLUS untracked-not-ignored, which is right. But git reports an
embedded repository as a single DIRECTORY entry, and 23 Claude Code agent
worktrees under `.claude/worktrees/` therefore arrived as 22 directories that
were handed to `read_text()`. **22 reds on a tree whose own diff was clean,
blocking every wave on the box.** Repaired at the INPUT -- `.claude/worktrees/`
ignored and declared `LOCAL_STATE` -- rather than by teaching the guard to
tolerate a directory, because the directory never belonged in the swept set.

### 24.6 STILL CANNOT FAIL, AND IT IS NOT MINE

**SUPERSEDED BY SECTION 27, AND THE SUPERSESSION IS THE LESSON.** I wrote
that `scripts/_probe_events_surface_shape.py`'s must-stay-silent control was
printed and never branched on, still unfixed at `8b58dcb`, and noted this was
**the second register entry to name it by hand**.

It was fixed in `2fba253`, and section 27 then did the thing neither naming
did: it COUNTED the shape. **56 of 88 probe files, 129 of 762 control-like
readings never branched.** Two hand-written paragraphs found one instance;
one census found 129. **When a defect turns up a second time, that is the
signal to count it, not to report it again.**

### 24.7 DISPOSABLE, declared

Four scratchpad scripts: a banking MCP client that writes a tool's payload to
`_state/` and prints only a shape, a six-page capture driver, and two
role-play probes (the second re-reading the first's address at three settle
depths). Their results are the numbers in
`_audit/2026-09-20-the-live-capture.md`. The capture driver's job is done --
the captures it wrote are on disk and the committed probe reads them.

## 25. THE SURFACE-CLASS ADJUDICATION, 2026-09-20

Appended, not inserted -- see this file's preamble; find these by NAME.

One instrument, `scripts/classify_surface_blockers.py`, with
`tests/test_surface_class_is_derived.py` (13 tests). Full write-up in
`_audit/2026-09-20-the-surface-class.md`.

### 25.1 `classify_surface_blockers` -- a membership rule that RUNS

**WHY IT EXISTS.** `_audit/2026-09-20-the-contingent-writeoffs.md` s3.1
published a class named `SURFACE?` at 22 blockers / 139 rows / 108 GAP. The
classifier was never committed and its three inputs are gitignored and gone,
so the membership survives only as three integers -- and **186,629,988,917,605
distinct 22-blocker subsets of the residual pool fit them exactly.** The same
defect `build_blocker_map.py` exists to end, one level up.

**SHOWN FAILING in five directions**, each planted against a COPY of the ledger
in the scratchpad with the module's `LEDGER`/`MAP` constants repointed, so
nothing tracked was touched:

    ranked table header broken        every boundary cell reads as absent
    cost-0 table header broken        its blockers read as missing entirely
    one ranked row deleted            97/409 stops closing
    SURFACE blocker in neither table  a map/ledger membership disagreement
    boundary cell IS a surface fact   headline count must move 0 -> 1

### 25.2 `A-ZERO-FROM-A-BRANCH-THAT-CANNOT-FIRE` -- the mutation that matters

The wave's headline is a ZERO: none of the 26 blockers is blocked by a surface
fact. **A zero is the most dangerous shape a finding can take**, because a
branch that never fires and a branch that fires and finds nothing print the
same character. `test_the_surface_fact_branch_can_fire` plants a boundary cell
reading "LinkedIn draws no such page" and REQUIRES the count to become 1 and
the blocker to be named.

It earned its place twice over: the red-proof harness itself reported
`*** DEAD BRANCH` on its first run because it built the planted ledger and
never passed it, then failed again asserting `"surface fact: 1"` against a
program that prints `"SURFACE fact: 1"`. **Both defects were in the checker,
not the checked.** A mutation of the classifier (`return "SURFACE-FACT"` ->
`"NONE-STATED"`) turns exactly this one test red and leaves the other twelve
green, which is what a discriminating guard looks like.

### 25.3 `A-HAND-WRITTEN-LOOKUP-NEEDS-A-DUPLICATE-CONTROL`

`SURFACE_ADDRESSES` maps each blocker to a candidate base address, checked
against the live boundary. It is hand-written, so a copy-paste puts one
blocker's address on another and the report then prints a verdict for a page
that blocker has nothing to do with. **That is not hypothetical: it shipped.**
`CREATOR-HUB-SURFACE` was given the identical address as its sibling
`CONTENT-ANALYTICS-SURFACE` and was counted into a headline on the strength of
it -- caught by an evidence sweep reading a 2026-09-19 document, not by the
author.

`test_no_two_blockers_share_a_base_address_undeclared`. A shared address is not
banned -- `/messaging/` genuinely draws three of these surfaces -- it must be
DECLARED, which turns a silent copy-paste into a statement somebody wrote down.
The guard ALSO fails when the declaration drifts from the table, because a
stale declaration launders a real duplicate. **SHOWN FAILING** by re-inserting
the original bug:

    AssertionError: these base addresses are shared by more than one blocker
    without being declared in DELIBERATE_SHARES, so at least one of them is
    reporting a verdict for a page it does not own:
    {'/analytics/creator/content/': ['CONTENT-ANALYTICS-SURFACE',
                                     'CREATOR-HUB-SURFACE']}

**The general form, worth copying:** any lookup table a human types, whose
entries are compared against a live system, needs a control that the entries
are DISTINCT unless distinctness was deliberately waived. Without it a
duplicate is indistinguishable from a measurement.

### 25.4 `REFUSED-IS-NOT-ABSENT`, and its sharper twin `ALLOWED-AND-STILL-WRONG`

The converse of s9.1's standing ALLOWED IS NOT SERVED, and the reason this
wave banked zero rows. A probe that runs candidate URLs through
`readonly.assert_read_url` and reports them refused has measured OUR GATE, not
LinkedIn. Filing such a refusal as a surface absence writes a fact about this
repository into the census as a fact about the world.

**And the twin, measured in-class on `JOB-ALERTS-SURFACE`:** `/jobs/alerts/` is
ALLOWED by the boundary and LinkedIn **redirects away from it, twice
reproducibly with a control serving correctly at both ends of the session**. So
a pattern can be ALLOWED-AND-STILL-WRONG -- matching nothing LinkedIn resolves
to -- and a naive `is_read_url` check reports the row addressable when the one
live test on record says the address does not serve.

**THE CROSS-INSTRUMENT CONTROL THIS IMPLIES**, and it is cheap:
`test_the_two_boundary_entry_points_agree_on_every_candidate` asserts
`is_read_url` and `assert_read_url` return the same verdict for all 26
addresses (measured: 0 disagreements). The classifier asks the predicate; a
capture calls the asserting form. If they ever diverge, "reachable for a
capture" stops being well defined and every number built on it is ambiguous.

### 25.5 A TOOL THIS WAVE MEASURED AND DID NOT WRITE -- `find_blocker_reason`

Not an entry for this register's usual purpose; a WARNING about one already in
it. Measured across the 26 SURFACE blockers: **286 mentions, 93 ranked, 193
blind (67.5%)**. A fixed-seed sample of 51 blind mentions read in context came
back **42 substantive / 9 incidental**.

**THE MECHANISM: a document that argues by CENSUS ROW ID -- this campaign's own
convention -- instead of repeating the blocker's compound name is nearly
invisible to a same-line co-occurrence test.** All three flagship
`SEARCH-RESULTS-SURFACE` admission documents and both 2026-09-20 build-wave
reports are blind for their own blocker. Precision is fine (18 of 19 top-ranked
non-census documents substantive); **recall is the defect**. Its silence is
UNKNOWN, never absence, and no `reason_doc` column may be derived from it.

### 25.6 DISPOSABLE, declared

A subset-counting script (the 1.87e14 figure), a fixture-corpus path-family
tally, and the standalone red-proof harness. The first two produced numbers now
quoted in the wave document; the third is superseded by the committed test
file, which plants the same five defects and is re-runnable in CI.

### 25.7 `A-WATCHER-THAT-EXITS-ZERO-WHEN-IT-NEVER-SAW-A-VERDICT`

**Found 2026-09-20 in the CI-reporting path every wave uses.** Not a test: the
command waves run to decide whether to report a run green.

`gh run watch <id> --exit-status` is documented to exit non-zero when the run
fails. **It also exits ZERO when it never learns the run's conclusion at all.**
Four watches in this wave returned exit code 0 and their transcripts end:

    * every shard reported (ID 106027531906)
    failed to get run: HTTP 403: API rate limit exceeded for user ID ...
    [exited with code 0]

The watcher polled, lost the API to a fleet-wide 403 (5,000/hr is shared across
every tool and agent, and several waves were pushing at once), gave up, and
**reported success by exiting 0**. Four background tasks then notified
"completed (exit code 0)", which reads exactly like four green runs.

**THE SHAPE IS THIS REPOSITORY'S OWN STANDING RULE, arriving from outside the
codebase:** verify by ARTIFACT, never by exit code, because a loop that
exhausts its attempts exits 0. It has been written here about retry loops. It
is equally true of a WATCHER, and a watcher is more dangerous because its exit
code is the only thing a notification carries.

**THE CHECK, and it costs one command.** Never report a conclusion from the
watcher's exit code. Read the conclusion back:

    gh run view <id> --json status,conclusion,headSha

and if THAT call fails, the run's state is UNKNOWN -- which is a different
answer from green and must be reported as such. A rate-limited query is an
outage, not a measurement: this is the same law as
`A-BLIND-CHANNEL-MUST-NOT-REPORT-A-CLEAN-ABSENCE` (s2.2), and the same one a
memory in this project already records -- a probe with no `except` turns an
infrastructure outage into a finding about the platform.

**WHAT IT COST HERE: nothing, because the exit codes were disbelieved** and the
run list had already been read as an artifact for the two commits that matter.
Recorded so the next wave does not spend the discovery again, and so that
"exit code 0" never again appears in a wave report as evidence of a green CI.

**A SECOND-ORDER NOTE WORTH HAVING.** `gh api rate_limit` reported
`core: 5000/5000, used 0` while `gh run list` and `gh run view` both returned
403 in the same minute. **The bucket that is exhausted is not the bucket that
endpoint reports**, so "rate_limit says we are fine" does not license a retry.
Treat the 403 itself as the measurement.

## 26. THE THIRD CAUSE, AND A CONTROL THAT PASSED WHILE ITS REPORT LIED, 2026-09-20

### 26.1 `scripts/_check_published_split.py` -- it printed two words for two unrelated situations

The report classified nothing. It printed `OVER on R` for a blocker whose
surplus was four rows that ARRIVED on committed re-files, and `OVER on R` for a
blocker where nothing had arrived, nothing was missing, and the count closed
exactly. Its docstring named two causes -- a row LOST, a row RE-FILED OUT --
and both describe movement AFTER publication. **The third is an error AT
publication, and a report that cannot show it will have its one instance read
as one of the other two.**

**THE LAW: A CAUSE THE INSTRUMENT CANNOT NAME GETS ATTRIBUTED TO THE NEAREST
CAUSE IT CAN.** That is not a gap in coverage, it is a manufactured wrong
answer, and it is the same shape as a line-number citation rotting into a
plausible one rather than a dangling one.

**THE DISCRIMINATOR WAS ALREADY WRITTEN, ONE FILE AWAY, AND NOBODY CALLED IT.**
`_check_refile_destination_credit.publishers()` (register 21.2) knows which
rows arrived from elsewhere. Subtracting their directions from `held` separates
the causes in three lines:

    RE-FILED-IN   the over-run vanishes once arrivals are subtracted
    LOST          own rows fall short of the published total
    AT-BIRTH      count COMPLETE, nothing incoming, and STILL over

No new instrument was written. The import was the whole fix, which is the
second time in this register that the answer was to call a shipped tool rather
than build a cousin of it.

**WHAT IT CONVICTED, and the arithmetic is the conviction rather than the
verdict:** `NEWSLETTER-SURFACE` published `1R/11W` over twelve rows while the
whole newsletter family in the frozen 409 holds **ten** writes. Eleven writes
do not exist, so no subset, no re-file and no lost row could ever have produced
that cell. The read-side version of the same argument -- every 12-subset of the
thirteen holds at least two reads -- is weaker, because it depends on which
twelve were chosen. **A supply argument beats a subset argument: one of them
has to know which rows were picked and the other does not.**

### 26.2 THE CONTROL WAS SHOWN FAILING, AND ONE OF THE MUTATIONS CONVICTED THE CONTROL

Three mutations, each applied in-process and reverted, each required to turn a
control red:

| mutation | `--control` (pre-existing) | `--control-causes` (new) |
|---|---|---|
| classifier returns one word always | exit 0, BLIND | exit 1, 2 of 3 WRONG |
| `_incoming()` stubbed to `{}` | n/a | exit 1, `DEAD, the subtraction reaches nothing` |
| clean-victim pool starved | n/a | exit 2, REFUSES to inject |

**THE SECOND ROW IS THIS ENTRY'S REASON FOR EXISTING, BECAUSE ON ITS FIRST
VERSION IT READ EXIT 0.** With the incoming derivation stubbed dead, all three
injected cases still classified correctly -- while the report four lines above
called `SEARCH-RESULTS-SURFACE` AT-BIRTH, the one verdict reserved for a
published figure that was wrong when written, handed to a blocker whose surplus
is four documented arrivals.

**THE LAW: A CONTROL THAT SUPPLIES THE INPUT WHOSE DERIVATION IT PROTECTS
CERTIFIES AN INSTRUMENT THAT IS ALREADY LYING.** The RE-FILED-IN injection
planted its own arrival into the table, so it exercised the classifier's LOGIC
and never its INPUT. Repaired with a derivation-liveness assertion -- arrivals
derived from `publishers()` must equal the `RE_FILED` row count and must not be
zero:

    HEALTHY            arrivals 5 against 5 RE_FILED rows -- LIVE       exit 0
    _incoming STUBBED  arrivals 0 against 5 RE_FILED rows -- DEAD       exit 1

The victim-selection guard is register 21.1's lesson applied with the sign
flipped: injecting a CLASS into a blocker the report already names would
compare the injected class against the real one and read as a
misclassification, so the victims are chosen from an asserted-clean pool and
the control REFUSES rather than injecting anywhere when fewer than three exist.

### 26.3 `scripts/_check_jobs_range_directions.py` -- it widened the COVERAGE and dropped the READING

This file exists to show the twenty blockers the split check SKIPS. It already
imported that check. It still printed a bare `OVER on R` for
`COMPANY-PAGE-SURFACE` -- the third known over-run and the ONLY one the narrow
report cannot see at all -- while the sibling one import away had just learned
to say which of three causes it was.

**THE LAW: WIDENING WHAT AN INSTRUMENT CAN SEE IS NOT THE SAME AS WIDENING
WHAT IT CAN SAY, AND THE SECOND IS THE ONE A READER USES.** A report that
reaches further and reports more coarsely has moved a blind spot rather than
closed one -- and the blocker only this report can see was the one getting the
coarsest verdict available.

One import later the whole known set is named, and the third answer is new:

    SEARCH-RESULTS-SURFACE   RE-FILED-IN   four rows arrived on committed re-files
    NEWSLETTER-SURFACE       AT-BIRTH      corrected in the ledger, 24.1
    COMPANY-PAGE-SURFACE     LOST          own 16 against a published 18

**AND TWO INSTRUMENTS THAT DO NOT KNOW ABOUT EACH OTHER AGREE ON IT.**
`_check_open_slots.py` independently lists `COMPANY-PAGE-SURFACE` with 2
FILLABLE slots -- slots whose row is neither re-filed nor a ruled phantom, i.e.
rows genuinely missing. `LOST` is the same fact reached from the direction
column instead of the slot table. A verdict two unrelated parses produce is
worth more than a verdict one produces twice.

**THE NEW ASSERTION, SHOWN FAILING.** `--control-overrun` already required the
table to NAME an injected over-run; it now also requires the CAUSE to read
`OVER-COUNT`, which is the only honest verdict for a blocker holding 99 more
rows than it published. Stub the classifier to one word and it reads
`expected OVER-COUNT, got RE-FILED-IN -- WRONG`, exit 1. Healthy: plain,
`--control-blind` and `--control-overrun` all exit 0.

**AND THE GAP IN IT IS STATED HERE RATHER THAN DISCOVERED LATER.** Dropping
the incoming subtraction does NOT move this control: its victim has no
incoming rows and neither does `COMPANY-PAGE-SURFACE`. That mutation is caught
by the sibling's derivation-liveness assertion (24.2), where the derivation
lives. **A control that cannot fail for a given defect should say which file
catches that defect, not imply it catches everything beside it.** Building a
second copy here would have been the cheaper-feeling move and would have
produced two controls testing one thing.

### 26.4 DISPOSABLE, declared

Five scratch scripts in the session scratchpad: the 13/3R-10W re-measurement at
three refs, the whole-line needle widener, the partition-closure arithmetic,
the incoming-subtraction prototype, and the ledger red-reproduction that
repoints `build_blocker_map.LEDGER` at an edited copy. The first two are
superseded by the shipped `scripts/_sweep_frozen_rows.py newsletter`, which was
used as the cross-instrument control and agrees exactly. The third is
superseded by the shipped `scripts/_check_open_slots.py`, whose open-slot table
answers the same question directly. The fourth shipped, as the import in 24.1.
**The fifth is the only one worth re-deriving and the technique is two lines**
-- `bbm.LEDGER = <a copy>` prices a ledger edit against every shipped assertion
without touching a tracked file, and it is how the option of ruling the two
handed-over defects together was costed before it was declined. Their results
are in `_audit/2026-09-20-the-split-ruling.md`.

## 27. `scripts/detect_unbranched_probe_controls.py` -- 129 controls that print FAIL and certify anyway, 2026-09-20

### 27.1 THE CENSUS, AND WHY IT IS A DIFFERENT CLASS FROM A SINGLE FIX

Section 23.3 already named one instance of this defect by hand:
`scripts/_probe_events_surface_shape.py`'s `silent` control, printed and never
branched on, fixed in commit `2fba253`. This entry is what happened when the
same shape was asked to be COUNTED rather than described: an AST-based census
over every `scripts/_probe_*.py` file, run under a wave lead by an implementer
who reported the number rather than the feeling. Full write-up:
`_audit/2026-09-20-control-census.md`.

**56 of 88 probe files carried at least one never-branched control. At the
instance level: 129 of 762 control-like readings never branch (17%), 630
branch correctly, and 13 more are assigned and never even read.** Both
denominators matter and neither alone is honest: the file count alone reads
as "most of the corpus is broken" (it repeats a claim the census's own author
first put to the operator before re-deriving the instance share), and the
instance count alone hides that the defect concentrates rather than
spreading evenly (distribution is in the write-up).

**Independently replicated**, same detector, main tree, by the wave lead:
`with_finding=56` exactly. The one-file, one-instance delta (89 files, 130
instances there against 88/129 here) is `scripts/_probe_premium_surfaces_
shape.py`, an untracked probe a live browser wave was writing at the moment
of the run -- the tool's own drift check named it.

### 27.2 THE CONTROL PAIR: SAME FILE, TWO SHAS, OPPOSITE VERDICTS

A single calibration file is a check that cannot fail if nobody re-derives it
against what actually changed. `scripts/_probe_events_surface_shape.py` was
the working calibration target mid-census -- until it was independently fixed
(the same repair section 23.3 had already named) WHILE the census was
running, in the SAME shared worktree. That turned the textbook positive into
a negative between one read and the next, which is precisely the shown-
failing proof this register asks for, arriving uninvited: the wave lead's
ruling was to keep the ORIGINAL committed shape as a frozen synthetic
positive and pair it with the repaired shape as a discrimination control --
same file, same variable, two shas, opposite verdicts, proving the detector
reads content rather than asserting a fixed answer. That pair is now
permanent, as inline fixtures (not a git reference, which would eventually
stop meaning anything once the real file changes again) in
`tests/test_probe_controls_are_never_decorative.py`.

Receipt, `scripts/_check_unbranched_control_detector_can_fail.py`, run
2026-09-20:

```
A/B. same shape, one branch apart -- must flip verdict
PASS   A: broken fixture flags `silent`
PASS   B: fixed fixture does NOT flag `silent`
PASS   B: fixed fixture's `silent` reads as correctly branched

C. an `if` beside the print that tests a DIFFERENT variable
PASS   C: `hits` is still flagged despite the nearby `if needle == ...`

D. the ratchet itself must be able to go RED
PASS   D: removing one real baseline entry (('_probe_add_section_menu.py', 'main', 'controls')) from view makes the ratchet report it as new
PASS   D control: with the FULL baseline, that entry is NOT reported

all demonstrations behaved as stated
```

Demonstration C is the sharper of the two shapes this instrument has to
tell apart, and it is the one a cheaper check would get wrong: an `if`
sits in the SAME loop body as the print, one line away, and it is still not
a branch on the printed variable, because it tests `needle` rather than
`hits`. A detector that credits any nearby `if` as covering any nearby
variable would have cleared this and every row like it.

### 27.3 A RATCHET, NOT AN EXACT PIN -- AND WHY THIS REPO'S OWN IDIOM WAS REJECTED

`scripts/_check_tool_count_pin_control.py` (section unlisted, but its
receipt is the model this entry followed most closely) pins an EXACT
count and forces a review moment on every bump. That idiom was considered
and rejected here on purpose: this corpus gains new probe files from
unrelated waves most days (24.1's replication found one mid-flight), so an
exact global count would fail as often on someone else's unrelated
addition as on a real regression, and a guard that cries wolf gets
`--no-verify`d. Instead, `scripts/probe_controls_known_decorative_
baseline.json` pins the 129 findings by `(file, function, variable)` and
`tests/test_probe_controls_are_never_decorative.py::
test_probe_corpus_has_no_new_decorative_control` fails ONLY on a finding
outside that set. Shrinking the baseline as the backlog gets fixed is
invited, not required -- demonstration D above proves the mechanism can
still go red with the real baseline missing a real entry, which is what
makes "not required" different from "cannot detect."

### 27.4 THE FALSE-POSITIVE MECHANISM THIS ENTRY DISCLOSES RATHER THAN HIDES

The marker list (`PASS`, `FAIL`, `CONTROL`, `VOID`, ...) is matched as a
bare case-insensitive substring, exactly as specified when this was built.
Bare `pass` and `void` can embed inside an unrelated word. Measured, not
assumed: a corpus-wide sweep for known embeddings (`passes`, `password`,
`bypass`, `avoid`, ...) found exactly ONE site where this fires --
`scripts/_probe_messaging_menu_enumeration.py`, function
`_report_overlaps`, variables `one` and `overlap_label`, whose only marker
hit is `pass` sitting inside the parameter name `passes: dict` -- **2 of the
129 findings (1.6%), both at this one site, nowhere else in the corpus.** A
stricter word-boundary regex was tried and rejected: it also rejects
legitimate inflections with a trailing letter (plural `controls`), which
would have thrown away a hand-verified TRUE positive
(`scripts/_probe_groups_menu.py`'s `stuck`) to fix a problem that affects
1.6% of findings. Documented in the detector module's own docstring so the
next person who re-tightens the marker rule re-runs the comparison rather
than assuming a boundary regex is free.

### 27.5 WHAT IS SHIPPED, WHAT IS NOT

Shipped (tracked, not disposable): `scripts/detect_unbranched_probe_
controls.py` (the detector, importable), `scripts/probe_controls_known_
decorative_baseline.json` (the 129-entry ratchet baseline),
`tests/test_probe_controls_are_never_decorative.py` (the guard, run on
every test pass), `scripts/_check_unbranched_control_detector_can_fail.py`
(this entry's receipt generator, re-run whenever the detector's marker or
sink logic changes).

DISPOSABLE, declared: the census run's scratch materialization of a frozen
`git stash create` snapshot, its per-file JSON dump, and the cost-ranking
cross-reference script -- all session-scratchpad only, never committed.
Their numbers live on in `_audit/2026-09-20-control-census.md`, which is
the durable artifact; the scratch scripts that produced it are not.

### 27.6 WHAT THE CENSUS COST, RANKED -- FOR THE FIXER, NOT AS A VERDICT

The census does not itself say which of the 129 findings matter. Cross-
referenced against `_audit/_census/*.md`: 5 of the 56 flagged files sit
directly under a census row that is BANKED (moved off GAP on a state such
as `COVERED-PROVEN`), meaning that row's claim was concluded using this
exact probe's output while the probe's own self-check on itself was
decorative. Ranked by that fact, not by finding count alone:

* `scripts/_probe_small_measures_live.py` (5 findings) -- underlies
  `_audit/_census/jobs.md` row 15 (`COVERED-PROVEN`), the "All filters"
  panel, where the row's own evidence text calls this probe "shown failing
  before admission." The irony is the finding: a probe vetted for ITS
  addition can still carry a decorative control on a DIFFERENT variable
  than the one it was vetted on.
* `scripts/_probe_job_collections_live.py` (3 findings) -- underlies
  `_audit/_census/jobs.md` row 42 (`COVERED-PROVEN`), job collections and
  their five groupings.
* `scripts/_probe_creator_content_analytics.py` (2 findings) -- underlies
  `_audit/_census/messaging-and-content.md` row C40 (`COVERED-PROVEN`),
  creator analytics.
* `scripts/_probe_job_search_result_sets.py` (1 finding) -- underlies FIVE
  `_audit/_census/jobs.md` rows at once (9, 11, 12, 13, 14, all
  `COVERED-PROVEN`), the job-search filter parameters, all five citing the
  same instrument and evidence block.
* `scripts/_probe_membership_sections.py` (1 finding, `silent`, the same
  must-stay-silent shape as this entry's own calibration positive) --
  underlies `_audit/_census/network.md` row 162 (`COVERED-CANNOT-DELIVER`).

The other 51 flagged files either sit under a row still marked `GAP` or
`EXCLUDED-RULED` (2 files -- no live claim is banked on them yet), are
named only in a journal write-up rather than a census row (43 files), or
were not found cited anywhere searched (6 files). Full per-file breakdown:
`triage-by-cost.json`, referenced from `_audit/2026-09-20-control-census.md`.
This is not a claim that the 5 banked rows are WRONG -- a decorative
control does not mean the probe's finding was false, only that the probe
never checked whether it could have been. The fixer's cheapest next step is
those 5, because they are the only ones where something already rests on
the answer.

## 28. THE BLOCKER-REASON LOCATOR, MEASURED BEFORE IT WAS BUILT ON, 2026-09-20

### 28.1 `tests/test_the_blocker_reason_locator_states_its_recall.py` -- a recall number, pinned

ADMITTED. Shown failing 10 of 10 against `scripts/find_blocker_reason.py` as of
`8b58dcb`, loaded out of git into a temp file and re-run through the same
assertions. It pins four properties: the one miss a human found by hand, two
recall floors, the exclusion of generated artifacts from candidacy, and -- the
unusual one -- a CEILING on at-rank-1 accuracy that fails if the locator ever
gets good enough that the column's shape should be re-decided.

**THE VALIDATION SET IS THE INSTRUMENT'S WHOLE VALUE, AND IT IS NOT THE TOOL'S
OWN OUTPUT.** It is six blockers a sibling wave's child researched by hand, with
the documents it named in its deliverable before this work began. A tool
evaluated on the cases it found is measuring itself, and every recall number
this repository has published for a locator before now was of that shape.

### 28.2 THE FALSE RED I ALMOST BANKED, and the assertion that now prevents it

The first run of the red harness reported `candidates()` returning **0**
documents for every blocker, which looked like a spectacular confirmation. It
was a harness defect: the old module computes `ROOT` from `__file__`, the
harness had written it to a temp directory, and it was scanning an empty tree.
A zero from a real corpus and a zero from no corpus are the same integer.

The harness now asserts its corpus size before it trusts any result --
`assert len(list(old.AUDIT.rglob("*.md"))) > 100`. **A red is a measurement and
has to be defended exactly as hard as a green**, and a red that agrees with your
hypothesis is the one you will not check.

### 28.3 FOUR DEFECTS IN ONE WORD LIST, AND ONLY ONE WAS "ADD MORE WORDS"

Diagnosed and measured SEPARATELY, because each has a different fix and three of
them are invisible to the obvious remedy:

* **A STEM WRAPPED IN `\b(...)\b` MATCHES NOTHING.** The list was written with
  stems -- `refus`, `measur`, `admit` -- and every one was dead. `measur` matched
  zero occurrences in a corpus carrying "measured" 1910 times. The comment above
  the regex read "deliberately broad"; the regex was the opposite. **A vocabulary
  can be silently empty and still look carefully chosen.**
* **A PHYSICAL LINE IS NOT A UNIT OF ARGUMENT.** Scoring required the needle and
  an argue-word on one line, over a corpus hard-wrapped at 76 columns (mean
  non-blank line 70.6 chars, median 75). It was measuring typography -- and
  DIRECTIONALLY, because a `.tsv` record is one line (mean 544.5) and carried
  every word of a record on the needle's own line.
* **THE GENERATED INDEX WON 59 OF 97 RACES.** The top-ranked "document that
  argues this blocker's reason" was `blocker-map.tsv`, which restates
  assignments and argues nothing -- and is the file the proposed column would be
  written into, making the derivation a fixpoint on its own content. The
  hand-written evidence TSV beside it is deliberately NOT excluded, and the test
  asserts that distinction rather than banning a file extension.
* **THE JOIN KEY WAS WRONG.** The needle was the blocker NAME; this corpus
  argues by census ROW ID. A build report argues at length about `J 40` and
  names its blocker twice in the whole file.

Recall against the hand-built set, 1 of 8 -> 8 of 8 found, 0 of 8 -> 4 of 8 at
rank 1. **The fixes were measured one at a time, and the known-miss case passes
as a CONSEQUENCE of the vocabulary repair rather than as its target** -- which
is the difference between a repair and a tool tuned to its own test.

### 28.4 THE SHAPE A MEASURED RECALL FORCED ON A DERIVED COLUMN

`reason_doc` ships, but it may not carry a bare path: at 4-of-8 at rank 1 a path
in a table cell is a coin flip wearing a fact's clothes, and a table reads as
data rather than as a claim. Every populated cell begins
`CANDIDATE-<rank>-OF-<n> SCORE-<n>`, and a test asserts that no cell is ever a
bare path. **The measurement did not just qualify the column, it specified its
format.**

The fixpoint was verified rather than argued: `--write` twice, byte-identical.

### 28.5 A ROW THAT LOSES ITS ASSIGNMENT IS NOT A ROW THAT WAS DELETED

A control was commissioned on the premise that a union merge had resurrected a
deleted census row. The pickaxe refuted it: exactly one commit ever touched
those row texts and it is the one that created them, and the repository has no
`.gitattributes`, so no union driver was ever configured. What had actually been
removed was the rows' BLOCKER ASSIGNMENT, in a different file, on a different
object. **Two different deletions wearing one sentence.** The refutation was
worth more than the confirmation would have been: it established that no census
row has ever been deleted in this tree, which turned a bookkeeping chore into a
ruling.

### 28.6 DISPOSABLE, declared

Five scratch scripts in the session scratchpad -- a reproduction of the reported
miss, a corpus-geometry and top-candidate census, a three-way mechanism
isolator, a five-variant recall harness, and a row-join A/B. All five are
retired in favour of the committed test, which pins the properties they
discovered. Their numbers are recorded in this wave's own audit document,
`_audit/2026-09-20-the-three-held-defects.md` section 2.

### 28.7 A SAME-DAY PEER REVIEW CAUGHT A REAL GAP: THE RATCHET WAS ONE-WAY

Commit `94e4601` landed on a branch another wave (`_audit/2026-09-20-the-
floor-again.md`) was also writing to, and that wave reviewed it because it
was now theirs to have reviewed. Two findings, addressed here rather than
left standing:

**1. The baseline was a ONE-WAY ratchet; this repository's established
pattern for the identical shape is TWO-WAY.** `tests/test_page_text_is_
never_printed.py`'s `KNOWN_TEXT_SINKS` states its own rule: "asserted as an
EXACT MAPPING, so it cannot rot in either direction: a file that gains a
site fails, and a file that is FIXED also fails until its entry is
corrected. The documentation of a defect may not outlive the defect." The
first cut of `test_probe_corpus_has_no_new_decorative_control` only failed
on GAINED (a new finding outside the baseline); it stayed green forever on
LOST (a baseline entry the detector no longer finds), so a fixed control
could sit in the tracked baseline indefinitely with nothing prompting its
removal. FIXED: the test is renamed `test_probe_corpus_baseline_is_an_
exact_mapping` and now fails on either direction, with GAINED and LOST
reported separately (same message shape as `KNOWN_TEXT_SINKS`'s own test,
deliberately). The corpus-churn concern that motivated the one-way version
in the first place still holds and did not require abandoning the
two-way check: matching is on `(file, function, variable)`, not a global
count, so an unrelated wave's brand-new probe file cannot trip either
direction -- only a change to one of the 129 pinned sites can. Demonstration
E in `scripts/_check_unbranched_control_detector_can_fail.py` now proves the
LOST direction can go red (a fabricated baseline entry is correctly
reported lost), alongside D's original proof that GAINED can. Receipt,
re-run after the fix:

```
D. the ratchet's GAINED direction must be able to go RED
PASS   D: removing one real baseline entry (('_probe_add_section_menu.py', 'main', 'controls')) from view makes the ratchet report it as GAINED
PASS   D control: with the FULL baseline, that entry is NOT reported

E. the ratchet's LOST direction must be able to go RED
PASS   E: adding one FABRICATED baseline entry makes the ratchet report it as LOST
PASS   E control: no REAL baseline entry is reported lost at this moment (if this fails, the corpus moved under this check -- see [])
```

**2. Three of the 129 pinned entries are a live dispute, not a settled
false positive, and this entry does not resolve it.** The review named
`_probe_events_surface_shape.py`'s `rows_with_any` and `note` as "display
values, not controls," and `hits` as "correctly not branched, because the
must-fire control was hoisted above it and IS branched" -- a semantically
equivalent sibling variable already gates the same condition the census's
marker-only rule cannot see. Checked directly rather than taken on trust:
the file's code is UNCHANGED since commit `2fba253` (`git status` clean),
and re-running the detector against it live still returns exactly these
three, mechanically correct under the rule as written (section 24 above and
the census's own section 6 already named "control" as domain-overloaded
vocabulary in this exact corpus -- LinkedIn UI controls and self-check
controls share the one word). Left alone rather than resolved unilaterally:
narrowing the marker vocabulary to tell the two apart is a real, separable
piece of work with its own false-positive/false-negative tradeoff, it was
not this task's brief, and the two-way ratchet built for point 1 means it
is no longer possible for this dispute to be forgotten by default -- it
sits in the baseline, live, until someone with the standing to adjudicate
the marker question does.


## 29 · RECORD THE LANDING URL, NOT THE EXIT CODE (live-capture, 2026-09-20)

Not a new script -- a rule that two measurements forced, and the scratchpad
probes that produced them are declared disposable at the end.

### 29.1 ALLOWED-AND-STILL-WRONG: two specimens in one session

**A load that succeeds at a DIFFERENT ADDRESS is indistinguishable from a load
that succeeded**, to every check that does not compare the landing url against
the requested one.

    requested /jobs/alerts/   ALLOWED by our own gate   ->  landed /jobs/jam
    requested /messaging/     ALLOWED by our own gate   ->  landed /messaging/thread/<id>

Both returned pages. Both would have been scored PASS by anything watching for
an exception or a status code. `/jobs/alerts/` had been admitted since
2026-09-05 with a comment stating in capitals that nobody had opened it, and
its redirect had been measured that day and then **left unnamed for fifteen
days** -- the landing was narrowed to `/jobs/<three characters>` and SIXTEEN
three-letter spellings were enumerated against it. `jam` was not among them.

**ENUMERATING CANDIDATES IS NOT A SUBSTITUTE FOR READING WHERE THE BROWSER
WENT.** The search space looked small enough to guess, which is exactly the
condition under which guessing replaces measuring.

**AND "OUR LIST ADMITS IT" IS A FACT ABOUT OUR LIST.** Whether LinkedIn serves
an address is a fact about LinkedIn, and no amount of reading `readonly.py`
can answer it. Any wave that concludes a surface is reachable because the gate
says ALLOWED has measured its own configuration.

### 29.2 A NEEDLE SET THAT SCORES 0 ON ONE PAGE AND 7 ON ITS SIBLING IS A CONTROL

The compose-toolbar question was put to a ten-word vocabulary -- emoji, gif,
attach, photo, image, file, video, sticker, record, audio -- read off
aria-labels rather than text.

    /messaging/           0 of 10
    /messaging/compose/   7 present, 3 absent, plus 2 file inputs

**The discrimination IS the proof the instrument works**, and it costs nothing
extra because the second page was being loaded anyway. A vocabulary that
returns zero everywhere and a vocabulary that returns hits everywhere are both
broken; one that splits between two sibling pages in the same session is
neither. Prefer a paired reading to a synthetic control whenever a natural
negative page is already in the batch.

### 29.3 SAMPLING THE PAGE LINKEDIN CHOSE IS NOT SEARCHING FOR A STATE

`/messaging/` lands inside one thread. So a row asking *can this server read a
GROUP thread* cannot be answered there at all: what is available is *is the
thread LinkedIn opened a group thread*, which is a different question with a
different denominator. Three conversations were drawn out of an unknown N.

**THREE ANSWERS MUST NOT COLLAPSE INTO EACH OTHER**, and only the third was
true here:

    the surface is absent                      a claim about LinkedIn
    the account holds no instance of it        a claim about this account
    no admitted address can enumerate the set  a claim about US

Banking the first on evidence for the third is how a MEASURED-ABSENT gets
filed on a reading that never had a needle. The blocker was re-aimed to the
third, which wants an ADDRESS rather than a capture.

### 29.4 A SOURCE COUNT IS NOT A PAGE COUNT, ON A THIRD PAGE NOW

Entry 24.1 found this on six captures; `/preload/sharebox/` makes it eight.
The bundle names `draft` **fifteen** times and the page draws it **zero**.
Reported with the caveat that the preload stub has no `<main>` and 763
rendered characters, so the absence is of the STUB and not of the product --
a weaker claim than the number alone would support, and it is the claim made.

### 29.5 DISPOSABLE, declared

Three scratchpad probes: a five-target capture driver, a landing-url namer,
and an offline analyser over the captures. Their results are section 12 of
`_audit/2026-09-20-the-live-capture.md`; the captures they wrote are in
`_state/` and re-readable without them.

---

## 30. The names-that-do-not-exist wave, 2026-09-20

### 30.1 `scripts/check_asserted_names_resolve.py` -- A NAME AN AUDIT DOCUMENT ASSERTS MUST RESOLVE

A citation to something that does not exist does not rot into an obviously
dangling reference. **It rots into a PLAUSIBLE WRONG ANSWER**, which stops the
reader instead of sending them looking. Four separate waves hit that class on
one day and none of them was looking for it.

The hard part is that a document may legitimately name something absent. The
rule was read off the corpus rather than invented: **this corpus already MARKS
its proposals** -- "New blocker:", a "(proposed)" column header, "Re-file as",
"a SPECIFICATION, not a build", a modal, or the document disclosing the absence
itself. The burden of marking is the author's, and an unmarked name in a
referential position is an assertion because a reader has nothing else to go on.

Measured over 166 files / 78,656 lines: precision 1.00 and recall 1.00 on both
kinds, over a COMPLETE census of their decision space rather than a sample --
tools n=4 occurrences, blockers n=234. 4 asserted-and-absent citations, all in
one document. Full workings: `_audit/2026-09-20-names-that-do-not-exist.md`.

### 30.2 A GUARD CAN DISARM ITSELF BY DOCUMENTING ITSELF

**Shown failing in the live tree within an hour, with nothing planted, and CI
reproduced it on three platforms.**

`tool_registry()` shipped scanning raw text of `linkedin_server/`, `scripts/`
and `tests/`. Then the guard was committed -- with a docstring naming its worked
examples and a test planting a control needle. Those strings landed in the
scanned directories, the registry swallowed them, and the next run reported ZERO
absent tool names, with the pin going red in the direction that reads "these
defects were REPAIRED". Nothing had been repaired.

**This is the corpus's own defect one level up: writing ABOUT a name is not the
name existing.** A test's string literal and an audit sentence are the same kind
of thing, and a registry that reads one but not the other draws the line in the
wrong place.

Two candidate fixes were MEASURED AND REJECTED before the third was taken.
Scoping to `linkedin_server/` alone convicts a document for quoting a shipped
`FORBIDDEN_TOOLS` contract; restricting to AST identifiers loses 26 of 72 corpus
tokens, because real tool names live in string literals here. **The defect was
never the extraction technique. It was the scope.**

THE GENERAL FORM, for any guard that resolves names against a tree: **a guard
must not read its own commentary as evidence.** The fix is NOT to rename the
fixtures -- that tunes the test to dodge the bug and leaves production blind.
`test_the_registry_cannot_absorb_a_name_from_its_own_instruments` names the four
exact strings that did it.

### 30.3 A UNION CLAIM OVER A REDUNDANT CORPUS CANNOT SEE A NARROWING

`test_the_table_slot_still_reproduces_the_registry` asserted that all 97 ledger
blockers still appear SOMEWHERE in the slot's output, and its docstring called
that "the whole precision argument for the slot, asserted rather than believed".
A red-proof narrowed the header predicate from a substring test to an exact
match -- removing twelve genuinely blocker-labelled columns -- and **the test
passed cleanly**, twice, on two independent clean baselines. This corpus is
redundant enough that every one of the 97 is also cited elsewhere.

Repaired by exercising the predicate DIRECTLY, a synthetic one-row table per
header spelling through the real code path. The union test is KEPT beside it:
collapse and narrowing are different failures and only one was covered.

**AND THE SAME MUTATION KILLED A SECOND, UNPREDICTED MARKER CLASS.** Its three
corpus examples sat under two of the same header spellings. **A single-selector
red-proof under-reports the blast radius of its own mutation**, and a reviewer
who ran only the named selector would ship believing one gap was closed.

### 30.4 A MECHANISM THAT IS CORRECT AND LOAD-BEARING NOWHERE

Deleting the guard's 4-space-indented-block handling changed nothing: 38
candidate sites before, 38 after, across 167 files. The document that motivated
it is doubly defended by an independent registry path, and no other indented
block in the corpus carries a candidate-shaped name.

It was NOT deleted -- "nothing in today's corpus needs it" is an argument about
today. A synthetic indented block was added to a control instead, so the path is
exercised by the only thing that will notice. **Register the state explicitly:
a component nothing exercises is one edit from silently ceasing to work, and it
looks identical to one that is load-bearing.**

### 30.5 TWO NUMBERS THIS WAVE GOT WRONG, BOTH CAUGHT BY A READER

* **Per-spelling counts that did not sum.** 347 + 7 + 5 + 4 + 2 + 2 against a
  stated total of 13 non-bare. The measurement attributed each selection to
  EVERY blocker column in its table, so two-column tables double-counted.
  Re-measured per originating column: 347 + 5 + 4 + 2 + 2 = 360, and one
  spelling carries zero. **A number that does not sum is a number nobody
  checked.** A child pasted both figures, flagged the discrepancy, and declined
  to reconcile it silently; that is the only reason it was found.

* **A window that measured text WRAPPING.** The name-scoped absence rule was
  line-bounded, so a disclosure split across a line break did not register and
  the guard convicted a reflowed sentence. Markdown renders that as one
  paragraph. Fixed to span whitespace. The 120-character width remains a
  threshold nobody derived and the ledger says so.

### 30.6 DISPOSABLE, declared

Twelve scratch probes in the session scratchpad -- candidate-population
extraction, per-phrase slot scoring, registry-variant comparison, and the
frozen-snapshot census. All are superseded by the committed guard, which does
what they did with controls. Their numbers are the tables in
`_audit/2026-09-20-names-that-do-not-exist.md`.

---

## 31. THE WRITE-OFF REASON KINDS, AND A CORPUS THAT TURNED OUT TO BE A POINTER GRAPH, 2026-09-20

`scripts/classify_writeoff_reasons.py` + `_audit/_census/reason-kind-adjudications.tsv`,
guarded by `tests/test_writeoff_kinds_are_derivable.py` (71 tests, 8.7s).
Full argument: `_audit/2026-09-20-the-reason-kinds.md`.

**WHAT IT MEASURES.** Every census row in a write-off state -- EXCLUDED-RULED, XR,
MEASURED-ABSENT, COVERED-CANNOT-DELIVER -- rests on a reason, and the corpus spells several
different kinds of thing identically. The classifier sorts all **309** by the kind of fact
the reason asserts: **US-RULING** (somebody decided it), **US-BOUNDARY** (a line somebody
typed in an allow/deny list), **WORLD-FACT**, **ACCOUNT-FACT**, **PROCESS-FACT**. The split
that does the work is two-way: the first two are OURS and re-checkable by reading this
tree; the other three are CONTINGENT and go stale silently. Result at `cd08e05`:
**64 contingent, 40 of them carrying no reopener** -- which is the re-examination list.
That 64 was PREDICTED at 54 and then hit exactly, by implementing the section-heading
resolution the earlier draft had named as the missing piece.

### 31.1 THE LAW IT SERVES, AND WHY THE UNIT OF ADJUDICATION IS NOT THE ROW

127 of the 309 reason cells -- 41% -- are NOT reasons, they are POINTERS; `network.md`'s
median write-off reason cell is FOURTEEN CHARACTERS. Six dialects, three of which were
found by reading the UNCLEAR bucket rather than by design. The most invisible is the
SECTION HEADING: `### K. Recommendations (10) -- all EXCLUDED-RULED under R3`, where not
one of the ten rows beneath carries that attribution in any cell. It is scoped on a
measurement -- exactly ONE heading in the census cites an R-code without being a ruling
heading -- and `--check` fails if that stops being true. The first draft keyword-matched
each pointer row against the whole 926-to-2735-character body it pointed at, and a row whose
entire cell is `R2` came out `ACCOUNT-FACT+US-BOUNDARY+US-RULING` -- a three-kind verdict
carrying no information. **Eleven rulings carry 72 rows, so the ruling is adjudicated once
by hand and the rows inherit**, which is what the census means when it writes `R2`.

### 31.2 SHOWN FAILING -- 6 of 7 mutations RED, 1 GREEN BY DESIGN

Driven over mutated SANDBOX copies; no committed file written.

    M1  empty network.md of all 101 write-offs, leave J/P/M at 48/112/48   RED  (exit 1)
    M2  reword R2's pinned quote by two words                              RED
    M3  move J 134 out of a write-off state                                RED
    M4  delete the whole ### R5 ruling section                             RED
    M5  empty all four slices                                              RED  (exit 1)
    M7  plant one row between P D14 and P D15                              RED
    M8  one space in a CAPABILITY cell, reason untouched                   GREEN (calibration)

**M1 IS THE PER-FILE PROOF.** With `network.md` at zero the other three slices still hold
208 write-off rows, so a UNION assertion over 309 would pass. A union assertion over a
redundant corpus cannot detect a lost source. **M8 is not decorative:** a harness where
every mutation goes red is not discriminating, it is broken.

**TEN SIGNALS FIRE ZERO TIMES AND ALL TEN NEEDLES WERE PROVED ALIVE** against synthetic
positives, including the whole PROCESS-FACT class. A needle that never fires and a fact that
is never true look identical in a count; that is what makes the PROCESS-FACT zero a
measurement rather than a broken regex.

### 31.3 FOUR DEFECTS THE HARNESSES FOUND -- THREE IN THE INSTRUMENT, ONE IN A HARNESS

**In the instrument, silently wrong across 46 rows.** Backreference inheritance recovered its
donor by re-parsing the label `backref<-P D14` with a non-whitespace capture. **Every row key
in this corpus contains a space**, so the capture stopped at `P`, the lookup missed, and
INHERITANCE NEVER RAN. No error, no warning -- every `same` row came out UNCLEAR, which looks
exactly like a census that never wrote a reason. Fixed by storing the donor on the row
instead of encoding it in a display string.
**UNCLEAR fell 50 -> 33 and contingency rose 49 -> 54.**

**In the harness, the same disease one level down.** M1's first version rewrote state cells
with one regex and left 12 of network.md's 101 write-offs standing, because the corpus also
writes `EXCLUDED-RULED (R11)` and a bolded `COVERED-CANNOT-DELIVER`. The per-file control
then passed CORRECTLY and was one step from being recorded as *a control that cannot fail*.
**ASSERTING THAT A MUTATION CHANGED BYTES IS NOT ASSERTING THAT IT ACHIEVED ITS INTENT** --
every mutation now asserts its postcondition first. Compounding it: that same M1 was
asserting against `build()`'s problems list while the per-file control lives in
`main(--check)`, so it was testing the wrong surface entirely.

**A CONTROL THAT COULD NOT FAIL, in the instrument, found by the second reader.** The
per-file control's second half read `unkinded = [r for r in sub if not r.kind]`, and
`finalise` sets `r.kind = "UNCLEAR"` on an empty kind set -- so `r.kind` is NEVER falsy and
that branch was unreachable. It printed "all N write-off rows carry a kind" over 309 rows
and could never have said anything else. **Second instance of this shape in one wave, so it
is counted rather than reported again.** REPLACED with the invariant that actually broke:
a row resolved through a pointer must carry at least what it points at. With inheritance
disabled the replacement convicts 102 rows across all four slices and names each one; the
tautology stayed green through all of them.

**A DOCSTRING CLAIM THE CODE DID NOT HONOUR.** `forbidden_keys()` promised every fallback
path "SAYS SO in the run header"; `FKEYS_SOURCE` was assigned once and read nowhere, so a
reader of a FALLBACK run could not tell it was one. An artifact claiming more than it ran --
the exact defect this wave audits the census for -- inside the auditing instrument. Fixed.

### 31.4 THE LAW THIS ENTRY ADDS: A HAND JUDGEMENT MUST INVALIDATE ITSELF

A derived classification tracks the text for free, but the 12 hand adjudications cannot.
So each one **pins a verbatim single-line quote from the thing it rules on**, and `--check`
fails when that quote stops being present (M2, M3). When somebody rewrites a reason out from
under a hand judgement, the judgement goes RED rather than silently mislabelling the row.

This is why the tag was NOT written into the census cells, which was the obvious design: an
in-cell tag is still hand-maintained, written once against the reason that was there that
day, and **a wrong tag that travels with the row is worse than no tag because it looks
maintained**. Keys are ROW IDS, never line numbers -- s4.1 of
`_audit/2026-09-20-the-contingent-writeoffs.md` measured all six of the census's
line-number locators drifting 48 to 51 lines, one landing on a different row that read
COVERED-PROVEN.

### 31.5 A CENSUS DEFECT WORTH ITS OWN LINE

`network.md` section K is headed *"### K. Recommendations (10) -- all EXCLUDED-RULED under
R3"*, and **not one of `N 119`-`N 128` carries that attribution in any cell** -- those rows
have no note column at all. Confirmed from two directions: R3's own body declares 13 rows,
and a parse looking for an `R<n>` token in every cell of every row finds 4. The difference
is exactly those ten. Five of the nine codes that declare a row set match element for
element, so this is not a slack parse.


### 31.6 WHEN THE TOOL MOVES, PIN THE TOOL AND HASH IT AT BOTH ENDS

The standing freeze discipline is `git stash create`, which pins the CORPUS. That is the
wrong constraint when **the instrument is the thing under test**. This instrument moved
four times during its own mutation run and HEAD advanced through four commits while the
harness was working.

What the harness did instead, and it is better than the freeze that would have been
prescribed: **it hashed the instrument at harness start and at harness end, asserted the
two matched, and pinned every published number to the classifier committed at a named
ref** -- then tabulated the disagreeing earlier baseline ALONGSIDE rather than dropping it.

**A number produced by an instrument that changed underneath you is not attributable to
anything.** Corpus-freezing does not detect that; a start/end hash of the tool does, and
costs two lines.

### 31.7 TWO WRITERS, ONE PATH -- THE SECOND INSTANCE TODAY, SO IT IS COUNTED

`e1b44b0` committed an 11-test version of `tests/test_writeoff_kinds_are_derivable.py`.
`dd73d37` replaced it WHOLESALE with a colder, better 69-test version written independently
at the same path, and **two unique tests went with it**. One was restored because it fell
inside the new mutation set; the other, `test_every_ruling_section_is_adjudicated`, had to
be lifted VERBATIM from `e1b44b0` afterwards.

**A test that was committed and then silently disappeared under a file collision is a
coverage regression regardless of whose file was better.** It is also the same root cause
as the index-side sweep recorded elsewhere today, which took 208 lines of a live wave's
staged work: **the hazard is two writers and one path; the git index and the filesystem are
merely two ways it lands.**

RULE: a wave creating a file at a path a sibling might also target CHECKS FOR IT BEFORE
WRITING, not after. And when restoring a dropped test, lift it unchanged -- guessing at the
intent of a test is how a test gets weakened while looking restored.

### 31.8 DISPOSABLE, declared

Five scratch probes in `_audit/_scratch/`: the replacement-control proof (`_prove_inherit_control.py`, which reproduces the dead-inheritance defect and asserts the new control convicts it), the reason-length profile, the signal-frequency
miner (own-cell vs inherited firing), the Premium-section state tally, and the mutation
driver `_mutate_kinds.py`. The first three are superseded by the committed classifier's own
reporting; the fourth is superseded by the pytest guard, which runs the same mutations with
postcondition assertions. Their numbers are the tables in
`_audit/2026-09-20-the-reason-kinds.md`.

## 32. The sanitiser-scope wave, 2026-09-20

### 32.1 A PROOF'S CORPUS IS PART OF THE ENTRY, AND A GUARD MAY CONSULT ONLY ENTRIES PROVEN FOR ITS OWN KIND

`tests/test_page_text_is_never_printed.py` imported the url rule's
`_is_sanitiser_call` and ORed it into a taint walk whose sources are sixteen TEXT
readers. Every name that predicate matches -- `_shape_of`, `_redact`, `_relation`
-- is certified by a needle table of **eight url-bearing lines and nothing else**.
So a page-text site wrapped in any of them was reported CLEAN on the strength of
a proof about addresses.

**Nobody ruled that. It fell out of an import.** The words "page text", "prose"
and "display name" appear nowhere in the certifier.

It was not theoretical. `scripts/_probe_messaging.py::_redact` returns an
invented display name **byte-identical** on 3 of 6 realistic page-text shapes --
a card byline, plain prose, a name beside a lowercase word -- while correctly
HOLDING on the url it was proven for. It is not broken; it is correctly scoped,
and the scope was written in a docstring where no check could read it.

THE GENERAL FORM, for any guard that stops at a certified helper: **a
certification names a corpus, and the entry must carry that corpus with it.**
`PROVEN_FOR` maps each guarded name to the kind of value it was measured
against; `GUARD_SCOPE` maps each guard to the kind it taints;
`test_a_guard_consults_only_sanitisers_proven_for_its_own_kind` asserts
`consults == (kind == SCOPE_URL)` -- **both directions in one assertion**,
because written one-sided the check still passes if the URL rule LOSES its own
stop, which would silently forbid that rule's own fix.

SHOWN FAILING, against the real pre-fix source rather than a stub:

```
HEAD source names _is_sanitiser_call    : True      <- RED
working source names _is_sanitiser_call : False
the url rule itself names it            : True      <- and must
```

`_names_used` parses rather than greps and counts an import with no call, because
a symbol in a namespace is one word from being a stop condition again. It is
shown rejecting a docstring that mentions the name -- what a grep would match,
and this corpus writes `_is_sanitiser_call` in prose a dozen times.

**TWO OVERLAPPING DEFENCES WERE MUTATED SEPARATELY**, per the standing law.
Restoring the OR in memory: the walker's five red cases fire (mechanism a) AND
the certifier's structural check fires (mechanism b). Removing either leaves the
other convicting.

### 32.2 BUILD BOTH VARIANTS FROM SOURCE TEXT -- NEVER IMPORT A MODULE YOU ARE EDITING

**This one convicted itself the same hour.** To measure what the fix newly
flags, a child was briefed to sweep the tree with two walkers, taking the
"before" variant by importing `text_violations` from the real module. The module
was then edited underneath it. Both variants became the fixed walker, they agreed
on all 178 files, and the delta was reported as zero.

**A corpus you told somebody to read can go stale while they read it**, and the
result looks exactly like a clean measurement.

The brief's mandatory control caught it -- the two variants had to be SHOWN
DISAGREEING on planted cases before any agreement counted, and the child reported
`CONTROL 2 overall: FAIL` rather than presenting the agreement. **The defect was
in the brief, not the work.**

THE INSTRUMENT, reusable for any before/after guard comparison: load the BEFORE
variant from `git show <sha>:<path>` and the AFTER from disk, `exec` both into
separate module objects, and gate the whole sweep on a disagreement control:

```
pre-fix  walker names _is_sanitiser_call in its namespace : True
post-fix walker names _is_sanitiser_call in its namespace : False
  5 of 7 planted cases disagree
  UNWRAPPED -- both must flag    pre=[(2,'print')] post=[(2,'print')] agree
  len() -- both must stay clean  pre=[]            post=[]            agree
```

The two AGREE rows are as load-bearing as the five DISAGREE rows: they show the
variants agree exactly where they must, so the disagreement is one condition
rather than two different programs. Corrected result: 179 files, 111 sites before
and after, **0 newly flagged, 0 unflagged**, and `post == KNOWN_TEXT_SINKS`
exactly.

### 32.3 A VACUOUS LOOP DECLARED BEATS A PARAMETRIZE THAT SKIPS

`test_no_claimant_declares_page_text_without_surviving_the_text_table` checks
ZERO claimants today, because nothing declares `SCOPE_TEXT`. Its docstring says so
in its first line and it asserts its own checked-count, so the day something does
declare TEXT the reader can see it stopped being vacuous.

The alternative is in the same repository: `tests/test_a_verdict_earns_its_entry.py`
has **four tests that SKIP** with *"got empty parameter set"*. A parametrize over
an empty table does not announce that it checked nothing -- it announces a skip,
which reads like a pass in a green run.

The table is made real by two controls over functions that EXIST, not stubs:
`_probe_messaging.py::_redact` is shown FAILING it (3 of 6 shapes) while still
holding its url needle, and `_probe_search_render_timeline.py::_redact` -- the
same name, a different function, allowlist-based -- is shown PASSING all six.
**Two functions, one spelling, opposite results**, which is also the plainest
statement of why a name-matched stop cannot be trusted.

### 32.4 THE NAME-BASED STOP CANNOT BE REPLACED HERE, AND THE COLLISION IS NOW DOCUMENTED RATHER THAN LATENT

Asked directly and answered honestly: **no.** These guards are pure AST analysis,
per module, and deliberately so -- resolving a call to a definition needs either
an import graph plus scope analysis (which still cannot resolve a rebinding, a
dict of functions, or a call through a parameter) or importing all 179 scanned
modules, which for a directory of live browser probes means executing them.
Every scanned file is standalone by design, which is what makes a name the only
handle there is.

What was done instead is to raise the cost of the name: enrolment already
demands a written claim per claimant, `test_every_relation_definition_is_byte_identical`
already refuses two different bodies under `_relation`, and `PROVEN_FOR` now
makes the name carry its corpus.

**THE RESIDUAL, NAMED:** nothing asserts the `_redact` bodies are one function
the way `_relation`'s are -- and they are genuinely two different functions doing
two different jobs, so the honest repair is a RENAME, not reconciliation. A
rename vouches for nothing, which is why it is available to anyone, and it was
not taken unilaterally. Left for its owners, in the open.
### 32.5 A TABLE-DRIVEN GUARD NEEDS THE ENUMERATION HALF, AND I SHIPPED ONE WITHOUT IT

`test_a_guard_consults_only_sanitisers_proven_for_its_own_kind` iterates its own
declaration table, so a new consumer of the url-proven predicate would be invisible
to it. **Committed that way, by the wave that spent the afternoon fixing exactly this
class.** The enrolment half of this same file exists because a claimant inherits trust
the instant it is typed; a CONSUMER inherits it the same way.

The repair is the pattern already in the file: enumerate off the TREE, subtract the
table, and assert the enumeration is non-empty so the subtraction is over something.

THE MUTATION THAT TAUGHT ME MOST CAME BACK GREEN. Dropping the page-text row from the
table fired nothing, because after the fix that file is no longer a USER -- the
containment is one-way, users are a SUBSET of the declarations, and the
declared-but-not-a-user row IS the fix. **A wrong mutation is cheap; a wrong mutation
that returns the colour you expected is not.** Re-run against a real user made
undeclared, and against an invented new one: both red.

---

## 33 · WATCH THE WHOLE LOAD, NOT THE SETTLED DOM (premium4-analyticsshape, 2026-09-20)

Not a new script -- a method, plus the expression that runs it. Section 7 of
`_audit/2026-09-20-the-profile-views-recapture.md` records why it is registered
as a method rather than committed to `scripts/`: the probe holds an address
literal, and `tests/test_navigation_is_never_derived.py` sweeps `scripts/*.py`.

### 33.1 A SETTLED READ CANNOT REFUTE "ATTACHED AFTER HYDRATION"

`dom.py` records that `data-view-name` on the profile-views surface is
"attached by the client AFTER hydration or not at all". **Every reading of that
page for seventeen days -- including two of mine -- was taken at settle, and a
settled read cannot tell `never attached` from `attached, then replaced`.** The
two possibilities have identical evidence at t=infinity, so no number of
repeated settled samples distinguishes them. Repetition proves stability; it
cannot cross a gap in WHEN you looked.

The fix is to sample the whole lifecycle. One open tab, `Runtime.evaluate` over
raw CDP at ~3 Hz through a navigation someone else triggers, printing only when
the tuple CHANGES:

    (() => { const m = document.querySelector('main'); return {
       r: document.readyState,
       dvn: document.querySelectorAll('[data-view-name]').length,
       ml: m && m.innerText ? m.innerText.length : -1,
       an: document.querySelectorAll('a[href*="/in/"]').length,
       dl: document.documentElement.outerHTML.length }; })()

155 polls over 55s, against a fresh server-driven load:

    t+s    ready      dvn  main_chars  /in/    doc_len
     0.2   complete     0        1835     7     143554
     3.6   loading      0          -1     0      23413
     4.0   complete     0         151     0     539626
     5.2   complete     0        1404     7     112699
     5.8   complete     0        1555     7     125995
     7.1   complete     0        1835     7     143556
    PEAK data-view-name = 0

### 33.2 THE CONTROL IS THE OTHER COLUMNS, AND IT IS FREE

**SHOWN ABLE TO SPEAK, in the same table that carries the zero.** The probe
tracked `main` from absent through 151, 1404, 1555 to 1835 characters, the
document from 23 KB through a 539 KB peak down to 143 KB, and `/in/` anchors
from 0 to 7 -- while printing 0 for the target at all 155 samples.

A zero standing beside four columns that moved is a reading. A zero standing
alone is an unproven instrument. **Poll several quantities you EXPECT to move
alongside the one you expect not to, and the control costs one extra key in
the returned object.** This is cheaper than the paired-page control of 29.2 and
works where no sibling page exists.

### 33.3 THE FAILURE IT CAUGHT, WHICH WAS A DIAGNOSIS AND NOT A BUG

The method refuted a same-day audit ruling that an empty `view_names` was "a
proven scope artifact". It is not: the attribute is absent document-wide at
every instant. The defect was real, the fix was correct, and **the fix had
already landed before the reading that diagnosed it** -- `353c04f` is an
ancestor of the serving process's `loaded_commit`. The reader returns the same
numbers either way, because on that page all 61 `<p>` and all 5 `<label>` are
inside `main` already.

**AN INSTRUMENT THAT RETURNS `[]` CANNOT TELL YOU WHICH `[]` IT IS.** "Absent
from the page" and "outside my scope" are one value at the call site. The
general repair is the one 2b used: measure BOTH scopes in the same pass and
return both counts, so the difference is data instead of inference.

### 33.4 TWO PARSE MISSES THIS REGISTERS AGAINST MYSELF

Both were zeros from patterns that had never been shown returning non-zero.

    grep 'href="/in/'  on the fixtures     -> 0    the file uses the ABSOLUTE form; truth 4
    row.get('url'/'profile_url'/'link')    -> 0    the key is 'profile';           truth 6 of 10

Neither reached a verdict, both because a later measurement happened to
contradict them. **Shape a probe's needle against ONE known-present specimen
before trusting its zero** -- the same law as 33.2, applied to a grep.
---

## 34. THE PREMIUM-FOUR WAVE: A DENOMINATOR, AND A READER THAT COUNTED THE WRONG TIER, 2026-09-20

**THIS SECTION WAS WRITTEN AS 29 AND IS PUBLISHED AS 31.** The wave computed
29 from a maximum of 28 at `dc5aaa6` and said in this paragraph that it should
be renumbered if it collided. It collided: `live-capture` published 29 and
`names-that-do-not-exist` published 30 while this wave was in its own worktree,
so the integration took 31 -- and then collided A SECOND TIME, in the
twenty minutes the integration itself took: the `reason-kinds` wave landed
31 on master first. Renumbered to 32, then to 33, then to 34 -- three more
collisions inside one integration, because `sanitiser-scope` was pushed off
31 too and landed on 32 and then 33 ahead of me. **PUBLISHED AS 34.**

**AND THE LAST OF THOSE WAS INVISIBLE TO THE GUARD.** `sanitiser-scope`
spells its heading `## 33 The sanitiser-scope wave` with NO separator after
the number, and `tests/test_the_register_numbers_are_unique.py` matched
`^##\s+(\d+)\s*[. or a middle dot]` -- so it could not see that section at all, reported
the register as unique while it carried TWO section 33s, and I only found
the collision by reading the headings myself. That guard is widened in this
same commit and the specimen is 34.9. `tests/test_the_register_numbers_are_unique.py` is
the guard that makes the collision visible at merge time rather than to a
reader months later, and its rule -- renumber the INCOMING section, never the
published one -- is what was applied here. Citations elsewhere in this commit
that pointed at 29.2 were moved to 34.2 in the same edit.

### 34.1 `scripts/drawn_route_corpus.py` -- the denominator, taken from what LinkedIn drew

ADMITTED. Six controls, **each driven into its failing state in-process, and
the run exits non-zero when any of them cannot be made to fail.**

    control                                    driven state              result
    1 the anchor rule excludes a non-anchor    <link> retagged as <a>    admits 2, FAIL
    2 a bundled anchor is not drawn            STRIPPED_TAGS emptied     admits 2, FAIL
    3 the reducer still changes a name         per-case needles          0 of 4 leak
    4 no placeholder survives substitution     SUBSTITUTIONS emptied     "<entity>" survives, FAIL
    5 an empty corpus refuses, not zeroes      empty file                raises, PASS
    6 controls 1/2/4 all fail when broken      --                        3 of 3

**WHY IT EXISTS, AS A NUMBER.** `scripts/blast_radius.py` is the shipped answer
to "what would this candidate pattern newly admit". Run over its own corpus for
four candidates and five over-broad mutations -- including a bare `.*` wildcard
over `/premium/` -- **all nine measured +0.** Counted:

    corpus size                           67
    addresses under /jobs/collections/     0
    addresses under /premium/              0
    addresses under /analytics/            1   (already admitted)

The instrument is not broken and its docstring states the limit in advance. The
zero is a fact about the denominator. Over this file's corpus -- 44 route
shapes, every one produced by a DRAWN ANCHOR on six live captures, reduced by
the SHIPPED reducer, substituted to sanctioned tokens, written to a TRACKED
fixture because `_state/` exists in neither a clone nor CI -- the same nine
separate: narrow +1 each, `/premium/<class>/` +3, `/premium/.*` +4, `/jobs/.*`
+3.

**CONTROL 3 CONVICTED A CLEAN REDUCER ON ITS FIRST RUN, AND THE LEAK WAS IN THE
CONTROL.** It derived its needle by segment position -- index `[1]`, which is
the identifying segment after a member-bearing prefix and is the literal `view`
in `/jobs/view/<id>`. It voided a clean run. **A needle derived by position
from the input is a rule about the inputs that happened to be listed.** Fixed
by naming the needle per case.

### 34.2 TWO DEFECTS IN `scripts/_probe_premium_surfaces_shape.py`, NEITHER EDITED HERE

Found by building 34.1. Both belong to another wave's file and are recorded
with their evidence rather than fixed in a surprise diff.

1. **It asks `is_read_url` about shapes that still carry the literal
   `<entity>`/`<opaque>` placeholders.** No allowlist regex can match an angle
   bracket, so every placeholder-bearing shape reads REFUSED by construction.
   It under-reports admitted by two on this corpus: `/jobs/view/<opaque>` and
   `/messaging/thread/<opaque>` are both admitted in fact. Its "7 admitted, 36
   refused" is a lower bound on the first and an upper bound on the second.

2. **Depth-3 truncation displays a refused CREATE route as an admitted read.**
   The only role-play anchor drawn anywhere is
   `/learning/role-play/scenarios/new`; truncated to three segments it becomes
   the listing address, which IS admitted, and the table prints ADMITTED beside
   it. **The owning wave's PROSE has this right; its instrument's TABLE does
   not**, and a later reader consults the table.

### 34.3 AND A HYPOTHESIS OF MINE ABOUT THAT PROBE, REFUTED

I expected its raw `href="..."` extraction to inflate its inventory with
strings no anchor draws. Measured over the same six captures through the same
reducer: **43 and 43, difference 0.** The shipped inventory is right. It is
right by luck of this corpus rather than by construction -- a `<link href=>` on
some future capture would enter it and nothing would say so -- which is a
different sentence and the one kept.

### 34.4 `linkedin_server/job_collections.py` -- and the reader that counted the wrong tier

ADMITTED, with `tests/test_job_collections.py` (29 assertions over a real
headless page) and `tests/test_premium_four_boundary.py` (50, pure).

**THE RECEIPT IS A DEFECT IN MY OWN SHIPPED-AND-GREEN CODE.** The first reader
counted hydrated cards, because that is what a job card looks like. The list
has two tiers:

    metric                    recommended   search
    list slots (tier 1)                24       25
    hydrated cards (tier 2)             7        7
    cross-tier id equality            7/7      7/7

It would have reported **7 postings where the collection holds 24** -- 3.4x
low, on the surface the operator named, with 23 tests passing against it.
**IT WAS CAUGHT BY A BOUNCE ISSUED FOR AN UNRELATED REASON**: a slice returned
without its control transcript, the bounce also asked for one number nobody had
taken, and taking that number surfaced the second tier.

**THE SCOPING PROOF, SHOWN BOTH DIRECTIONS.** The fixture carries a DECOY slot
outside `main`, hydrated so it decoys both tiers. The suite installs the naive
document-wide selector and measures it: 11 slots in main and 0 outside against
the shipped 10 and 1 -- **and publishing the decoy's posting id as one of his**.
Driven the other way, with the shipped reader's scope removed, all five shipped
assertions fail.

**THE DECOY IS LOAD-BEARING FOR A MEASURED REASON.** On both real captures
every candidate selector agrees exactly across the two scopes -- 24==24, 25==25,
7==7, 7==7 -- so a scoping claim proved against the captures alone would prove
nothing at all.

### 34.5 THE LAW THIS WAVE ADDS

**A DENOMINATOR THAT CANNOT SEE YOUR CHANGE REPORTS ZERO, AND ZERO READS AS
SAFE.** A blast-radius tool, a coverage number and a needle census all fail the
same way: they answer honestly about a set nobody checked contains the thing
being asked about. The repair is not a better tool -- 34.1 imports the shipped
one unchanged -- it is to **count the denominator before believing the
numerator**, and to keep an assertion that the corpus still DISCRIMINATES, so
the day it stops the suite says so instead of reporting reassuring zeros.

### 34.6 THE INTEGRATION'S LAW: A SCOPED GATE CANNOT SEE A TEST THAT ASSERTS AN ABSENCE

Added 2026-09-20 by the integration that merged this wave, from a defect the
merge found in the wave itself. Full argument:
`_audit/2026-09-20-the-premium-integration.md` section 3.

**THE SPECIMEN.** This wave admitted `/analytics/recruiter-views` and its entry
opened *"NEVER RECORDED ANYWHERE IN THIS REPOSITORY BEFORE 2026-09-20."* The
tree disagreed at the merge base: commit `4c2de7e`, 2026-09-05, had put that
exact address in `tests/test_analytics_creator_boundary.py`'s refused-neighbours
table, reason *"DRAWN BY THE PROFILE-VIEWS PAGE, twice, and not admitted"*, and
the drawn url had been sitting in two TRACKED fixtures the whole time.

**THE FILE IS UNCHANGED AT THE BASE AND AT THE WAVE TIP, so the wave's own tree
was already red on it before any merge.** Its freeze reported a PASS over 29
files and 1354 tests; that file was not among them.

**THE LAW.** `scripts/impact_gate.py` already records that a NAME-based impact
rule waved a markdown edit through to a red parser -- a file type the analyser
skips. This is the same defect through the other door, and it is worse because
no file-type fix reaches it:

> **A scoped gate can find the tests that NAME the code you changed. It cannot
> find the tests that assert the ABSENCE of what you just added.** A refusal
> test -- "this address stays refused", "this count is exactly N" -- is that
> assertion, and the name it would be keyed on does not exist in the tree until
> the moment you add it. The coupling edge runs BACKWARDS in time from the
> analyser's point of view.

**THE CHEAP MITIGATION, stated as a rule rather than built here.** Any change
that ADDS a member to a guarded collection -- an allowlist entry, a sanctioned
mutation, a detector -- must also run the tests that assert that collection's
SIZE or its refusals, and those are findable by the collection's NAME even when
the new member's name is not. `_ALLOWED_URL_PATTERNS` is named by
`test_analytics_creator_boundary.py` and would have been caught by exactly that
rule.

**SHOWN FAILING, and it fired on its own author.** The 2026-09-05 count test
said in its docstring that it existed so *"a fourth analytics page cannot arrive
unnoticed"*. A fourth arrived on 2026-09-20 and it noticed -- at merge time,
three tests red, having never been run by the wave that tripped it. The tripwire
worked; the gate that should have shown it to its author did not.

### 34.7 AND A BASELINE THAT IS RE-SYNCED IS A MIRROR WEARING A HISTORICAL NAME

Same integration, second finding, full argument in section 4 of that document.

`tests/test_readonly_boundary_invariant.py` carries `DENYLISTS_AT_A76FE32`,
documented as *"the four denylist digests as they stood at `oldsha14`"*, so that
"the write widened nothing" is checkable rather than a sentence in a comment.
Measured across all 39 commits that have touched the file, both dicts extracted
by `ast` from each committed blob:

    commits where the baseline dict exists             36
    commits where it was REWRITTEN                     25
    commits where a shared key held a DIFFERENT value   0

Never once, not even transiently. Every baseline change landed in the same
commit as the corresponding pin change, and the 7 pin-only changes each moved
only a key the baseline does not carry. The lockstep has an origin: the live pin
was ITSELF named `READONLY_AST_AT_A76FE32` before the baseline was split out of
it. The dict is named for a commit that no longer resolves in this repository.

**SHOWN FAILING -- or rather, shown UNABLE to fail.** Eight single-structure
edits applied in memory to master's `readonly.py`, both test bodies evaluated:

    edits that red BOTH tests              5
    edits that red the PIN test only       3
    edits that red the BASELINE test only  0

**THE LAW.** A baseline constant exists to disagree with the live value. **The
moment updating it becomes part of the routine that updates the live pin, it
stops being a baseline and becomes a second copy** -- and a second copy asserts
nothing the first did not, while still reading like independent corroboration to
anyone counting green checks. The tell is not the values; it is the EDIT
PATTERN. If every commit that touches A also touches B, B is not measuring A.

The integration removed the one key that every READ admission forced to be
re-synced, so a read admission can no longer touch that dict at all. It did NOT
claim the repair restored the check's power: the four remaining values still
equal the live pin's, the test still cannot fail alone, and the docstring now
says so. Whether to delete it outright is left as a ruling.

### 34.8 THE DECORATIVE-CONTROL DETECTOR FLAGS A CONTROL'S INPUTS, AND ITS RATCHET HAS NOWHERE TO SAY SO

Found by the integration that merged this wave, while triaging a red the merge
caused. Full reading of all four specimens:
`_audit/2026-09-20-the-premium-integration.md` section 9.

`scripts/detect_unbranched_probe_controls.py` and its ratchet
`scripts/probe_controls_known_decorative_baseline.json` (section 27, 129 rows)
went red on four new findings in this wave's
`scripts/_probe_analytics_list_shape.py`. **THREE OF THE FOUR ARE THE DETECTOR
FLAGGING A CONTROL FUNCTION'S INPUT VARIABLES, NOT ITS RESULT:**

    _probe_analytics_list_shape.py:886  control()    -> expected
    _probe_analytics_list_shape.py:925  break_demo() -> expected
    _probe_analytics_list_shape.py:925  break_demo() -> html

At both sites the statement is `html, expected = _build_control_doc()` -- a
tuple unpack of the control FIXTURE. The results are branched, and well:
`control()` runs three controls, each `if <bad>: print VOID; return 1`;
`break_demo()` accumulates `overall_ok = overall_ok and not ok` over two induced
breaks and branches on it. These are among the better-branched control functions
in the tree, and the detector reports them as decorative.

**THE DETECTOR IS SCOPED BY THE ENCLOSING FUNCTION'S NAME AND MARKER WORDS**, so
every local inside a function called `control()` is a candidate. The class is
already IN the published census -- `_probe_add_section_menu.py / main / html`
is the same shape and has been a baseline row since it was generated. So an
unknown fraction of the headline number 129 is not decorative controls at all.
**That number is cited as a finding; it is at least partly a measurement of the
detector.** Nobody has counted which rows are which, and this entry does not
either -- it establishes only that the class exists inside the census, with four
fresh specimens read line by line.

**AND THE RATCHET CANNOT RECORD A TRIAGE.** Its failure message instructs a
committer to *"add it to the baseline with a one-line reason"*. The file's rows
are bare `(file, function, variable, line)` tuples with **no reason field**, and
all 129 carry none. So the mechanism the guard names does not exist in the
format the guard reads:

> **A TRIAGE TABLE WHOSE ENTRIES CANNOT CARRY THEIR TRIAGE IS A CENSUS WEARING A
> RATCHET'S NAME.** It still ratchets -- a new finding does go red -- but the
> judgement that cleared each row is unrecoverable, so the next reader cannot
> tell a reviewed-and-accepted reading from a rubber stamp, and cannot tell a
> real decorative control from a detector artifact.

Compare `NOT_A_CORRECTION` in
`tests/test_a_correction_is_findable_from_the_claim.py`, which solves exactly
this problem in the same repository: its key is the pair and its VALUE is the
written reason, so every triage is readable beside the thing it triaged. That is
the shape this baseline wants.

**NOT REPAIRED HERE, deliberately.** Changing a detector that produced a
published 129-row census, or migrating the ratchet to a reasoned format, is a
wave and not a merge step. What the integration did do is grow the ratchet by
four with every specimen argued in the audit, and write a pointer into the
file's own `_comment` and `generated_from` so a reader of the JSON is sent to
the reasons rather than left with four more bare tuples.

### 34.9 THE UNIQUENESS GUARD COULD NOT SEE TWO OF THE SECTIONS IT GUARDS, AND CALLED ONE OF THEM A GAP

Found by this integration, at the cost of a fifth renumber. The guard is
`tests/test_the_register_numbers_are_unique.py`, section 24's own instrument,
and it is widened in the same commit as this entry.

**THE DEFECT.** Its heading pattern required a separator after the number:

    HEADING = re.compile(r"^##\s+(\d+)\s*[.MIDDOT]", re.M)

Two committed sections carried something other than `.` or a middle dot after
the number, and matched neither spelling. **THEY ARE NOT THE SAME DEFECT, and
this entry originally said they were:**

    ## 22 THE IMPACT GATE, ...        an ordinary SPACE -- a real spelling
    ## 33<SOH> The sanitiser-scope    a literal 0x01 CONTROL BYTE

The second was corruption, not style. A resolver built `f"## {hi+1}\1"` inside
a shell heredoc; the heredoc passed `\1` through and Python read it as `\x01`
rather than as a regex backreference. Its own wave found and repaired it at
`771b323` -- independently of this entry, within the same hour -- and renumbered
that section to 32, where its deliverable's citation already pointed.

**THE CORRECTION MATTERS TO THE FIX.** Widening the pattern legitimises the
FIRST spelling; it must NOT be allowed to paper over the second, because a
widened regex would have SILENTLY ACCEPTED the corrupt heading instead of
reporting it. So the control asserts both halves: section 22 is seen, AND no
register heading carries a control byte at all. Today section 22 is the only
surviving specimen of the real spelling, and the control says so, so it will
speak if that ever stops being true.

**SHOWN FAILING, on the state the register was actually in.** This integration
renumbered its own section onto 33 because the guard reported the register
unique, and 33 was not free. The real test body, run against that register:

    register carrying TWO '## 33' headings
      OLD pattern   30 headings seen   duplicates: NONE   <-- PASSED, wrongly
      NEW pattern   32 headings seen   duplicates: ['33']

    after renumbering mine to 34
      OLD pattern   30 headings seen   duplicates: NONE
      NEW pattern   32 headings seen   duplicates: NONE

    sections the OLD pattern could not see at all: ['22', '33']
      -- '33' repaired at 771b323 the same hour; '22' survives and is pinned

The collision was found by READING THE HEADINGS BY HAND, not by the guard whose
entire purpose is to find it. A duplicate would have shipped.

**AND THE ARTIFACT HAD BEEN PROMOTED TO DOCUMENTATION.** The guard's docstring
said the register *"already has a real gap at 22"*, and used that supposed gap
to justify not enforcing contiguity. There is no gap. Section 22 is at line
3736 and always has been; the guard could not see it, reported its absence, and
a later reader wrote the absence down as a property of the register.

> **A NUMBER YOUR INSTRUMENT CANNOT SEE COMES BACK AS A FACT ABOUT THE THING
> YOU ARE MEASURING.** Not as an error, not as a gap in coverage -- as a
> feature of the subject, in prose, in the instrument's own file, where the next
> reader inherits it. This is the same shape as the empty-denominator zero in
> 34.1 and the mirror baseline in 34.7: three instruments in one register, each
> reporting cleanly about a set that did not contain what was being asked about.

**THE FIX IS ONE CHARACTER CLASS** -- `r"^##\s+(\d+)\b"` -- plus a control that
is two-sided: it asserts the NEW pattern convicts the duplicate AND that the OLD
pattern did not, so the widening is shown doing work rather than decorating. The
control also pins the exact two sections the old pattern missed, so if either
heading is ever normalised the control says so instead of silently passing.

**NOT FIXED: the numbering scheme itself.** Five waves computed "the next
integer" from the same stale maximum for one section today, and three of the
renumbers happened inside this single integration. The guard makes the collision
visible at merge time, which is worth having; it does not make appending to a
register concurrent-safe, and nothing here claims it does.

### 34.10 FOUR INSTRUMENTS IN ONE DAY MATCHED A NAME AND COULD NOT SEE THE STRUCTURE

Not a new instrument. A class, counted only because this integration tripped
all four inside one merge and the fourth had been holding master red.

    instrument                              matched            could not see
    -------------------------------------   ----------------   ---------------------
    detect_unbranched_probe_controls.py     the enclosing      that `html`/`expected`
      (34.8)                                function's NAME    are control INPUTS
    test_the_register_numbers_are_unique    `## N` + a         a space, and a 0x01
      (34.9)                                separator          control byte
    test_probe_interaction_budget           the VERB `fill`    the RECEIVER --
      (this entry)                                             textwrap vs a page
    scripts/pre_commit_boundary_gate.py     module-level       a test that asserts
      (34.6, the scoped gate)               NAMES              an ABSENCE

**THE FOURTH, MEASURED.** `tests/test_probe_interaction_budget.py` refuses a
probe script that makes a gated interaction nobody declared. From `1ab1ca8`
(12:55) it convicted this line in `scripts/classify_writeoff_reasons.py`:

    print(f"\n=== TIER {rank}: " + textwrap.fill(

`textwrap.fill` wraps a string. `page.fill` types into LinkedIn. The scanner
matches the verb and cannot see the receiver, and the module opens no browser
at all -- it is an offline classifier over a census TSV.

**IT HELD MASTER RED FOR FORTY-FOUR MINUTES ACROSS EVERY WAVE'S CI.** Measured
by run, not inferred: `d6b7e4b` SUCCESS; `1ab1ca8`, `bbc8dde` and `771b323` all
FAILURE, one failed test per cell on all three platform cells, the same test
each time. **That is the condition this repository has spent the day naming: a
red master makes a NEW red unreadable, so the next wave's genuine failure
arrives looking exactly like the standing one.** The premium-four integration's
own CI run was red for this reason and for no other.

Declared as a false positive on the table's own terms -- the guard names the
three responses and forbids the third by name: *"If the call is right, add it
to DECLARED with the reason and the bound. If it is a false positive, declare
it as one. Do NOT widen OPEN_CLASSES to clear this: that silences the verb
everywhere at once."* Exact precedent already sat in the table:
`_probe_badge_and_language_affordances.py` / `http_post`, a JavaScript
`Set.delete` read as an HTTP DELETE.

**THE COMMON SHAPE, and it is worth more than any of the four.** Each of these
instruments is a text matcher standing in for a structural question:

> **Is this identifier the thing I care about, or does it merely SPELL like
> it?** A name is evidence about a name. The question every one of these
> guards is actually asking is about a RECEIVER, a SCOPE, a BYTE or a
> DIRECTION -- none of which a name carries.

The repository already knows this: `read-the-structure-not-the-text` is a
standing memory, and three of these four parse Python with `ast` somewhere
else in the same file. The gap is not knowledge, it is that a name-matcher is
cheap to write and its false positives are quiet until somebody counts them.

**WHAT IS NOT CLAIMED.** No count of how many of the register's published
totals are inflated by this class. 34.8 establishes that at least some of the
129-row decorative-control census is detector artifact; nobody has measured how
much, and this entry does not either.

---

## 35. THE POINTER-GRAPH WAVE: A CENSUS ROW WHOSE ARGUMENT MOVES WITHOUT IT, 2026-09-20

**THIS SECTION WAS WRITTEN AS 35 against a maximum of 34 at `0882d35`.** Several
waves append here at once, and the standing rule is renumber the INCOMING section,
never the published one. If `tests/test_the_register_numbers_are_unique.py` fires
on this, renumber it and move 35.1 and 35.2 with it.

### 35.1 `scripts/measure_pointer_graph.py` -- the pin, and the guard over it

ADMITTED. 69 census reason cells lead with the word `same` and inherit the reason of
the nearest substantive row above them IN THE SAME TABLE. Nothing marks a row as
load-bearing for the rows beneath it, so a row inserted mid-table re-points every
dependent below it and changes its published classification with no edit to those
rows. **Measured over the whole corpus, not argued:** 71 insertion slots, 48 of which
move a verdict, **45 distinct write-off rows movable by an edit that never touches
them** -- and on the single plant, `count_census_states.py` reported the added row
(`stated rows 704 -> 705`) with ZERO lines naming the three rows whose verdicts had
just changed, while `build_blocker_map.py --check` was byte-identical.

`--pin` writes the graph to `_audit/_census/pointer-graph.tsv`; `--check` re-derives
it and convicts a pointer whose argument moved. The pin carries the donor's KIND
rather than its TEXT, deliberately: prose here is appended to several times a day and
a guard that cries wolf gets switched off. **The cost is published on every green
run** -- a donor rewrite that changes the ARGUMENT without changing its KIND passes
this guard.

    control                      mutation                                     result
    G1 re-point                  plant a substantive row above P D15          RED
    G2 donor rewrite             replace P D14's own reason, same position    RED
    G3 source goes dark          blank jobs.md's 13 pointers, 56 remain       RED
    G4 empty pin                 pin reduced to its header                    RED
    G5 CALIBRATION               whitespace in P D15's capability cell        GREEN

`--selftest` drives all five and exits non-zero if any behaves otherwise; the wrapper
is `tests/test_pointer_graph_guard.py` (3 tests, 26s), which asserts each control by
NAME so a control silently deleted from the instrument fails the suite instead of
shrinking it to a green nothing. G3 is asserted PER SLICE because a union assertion
over a redundant corpus cannot detect a lost source. **A second refusal is admitted
with its own red proof:** `--plant-sweep --plant-reason same` plants a cell that
cannot become a donor, finds zero verdict changes, and REFUSES (exit 1) rather than
reporting a clean sweep.

### 35.2 THREE DEFECTS IN THIS WAVE'S OWN INSTRUMENT, AND THE ONE THAT CAUGHT THEM

1. **The selftest went red on all five controls, calibration included.** Its sandbox
   is `git archive HEAD`, chosen so an uncommitted edit cannot leak into a
   measurement -- and the instrument on trial was uncommitted, so the sandbox did not
   contain it. **G5 is what convicted it.** A harness in which the control that must
   PASS also fails is announcing it is broken; without a calibration, five reds read
   as five successes.
2. **A refusal was computed and never printed.** The per-slice check built the
   sentence *"jobs.md contributed ZERO positional pointers"*, put it in the failure
   tally, and printed nowhere. The run went red with a count and no cause.
3. **A control claimed more than it ran.** The single-plant path printed *"rows that
   survived EVERY plant unchanged: 43"* after planting one row, over 43 rows nothing
   was planted near. It now refuses that claim unless `--plant-sweep` earned it.

**THE LAW THIS WAVE ADDS: BYTE-IDENTITY ON THE COUNTERS IS NECESSARY AND NOT
SUFFICIENT FOR A CENSUS NOTATION CHANGE.** The obvious repair -- rewrite `same` to
`same as P D14` -- was built and priced rather than judged. It left
`count_census_states.py` and `build_blocker_map.py` byte-identical **and moved three
published classifier verdicts**, one from `US-RULING` to `UNCLEAR`: `P G3`'s entire
cell is `same ruling`, and the US-RULING signal fires on that ADJACENCY, which three
inserted tokens break. Neither counter reads a reason cell, so neither could ever have
seen it. Any future notation change over these files needs
`classify_writeoff_reasons.py` in its proof. The rewrite was refused; see
`_audit/2026-09-20-the-pointer-graph.md` section 4 for the other three axes it was
priced on, including that it buys no safety at all while the resolver still resolves
by position.

**NOT AN INSTRUMENT, RECORDED SO IT IS NOT REDISCOVERED A FIFTH TIME.**
`count_census_states.cells()` splits on `|` without honouring the markdown escape
`\|`. Four lines carry one, all in `jobs.md`; the STATE is read correctly on every one
of them -- which is why no instrument has noticed -- and the REASON is read as a
truncated tail (`J 103`: 795 chars seen, 1322 held). No census number and no pointer
count is affected. Found by a child forbidden to import the shipped parser, which is
the argument for briefing one that way.

---

## 36. THE FIVE PROBES UNDER A BANKED ROW, 2026-09-20

The 129-row decorative-control census (section 27) ranked five probe files as
TIER 1: the ones a census row had already been banked on. This wave took those
five. Full reading: `_audit/2026-09-20-the-five-under-banked.md`.

**ALL NINE BANKED ROWS HOLD. TWO OF TWELVE FLAGGED INSTANCES WERE REAL
DECORATIVE CONTROLS.** Both are repaired; neither repair moved a row.

### 36.1 `scripts/_check_repaired_probe_controls_can_fail.py` -- SHOWN FAILING

The receipt this register requires before a repair is believed. Ten
demonstrations, two kinds. BEHAVIOURAL: the real `_analyse` from
`scripts/_probe_membership_sections.py` over two synthetic captures built in
the script, one `<h9>` apart, which must return opposite verdicts -- plus the
same function over the REAL gitignored capture, which reports LOUDLY when the
file is absent rather than skipping, because a worktree carries no gitignored
file and a silent skip there reads as a pass. MECHANICAL: the detector run over
the HEAD blob and over the working file, where the variable must be a FINDING
at HEAD and CORRECTLY BRANCHED now -- same file, two shas, opposite verdicts,
the shape section 27's own calibration used.

```
PASS   A1: the clean capture returns True (3 anchors, no <h9>)
PASS   A2: the SAME capture plus one <h9> returns False
PASS   A3: the two verdicts differ
PASS   A4 control-for-the-control: a clean capture with the WRONG expected
       count also returns False, by the OTHER control
PASS   A-LIVE1: the real groups capture still returns True with the control
       now gating -- the banked reading survives
PASS   A-LIVE2: and it does so because the control read 0
   pre-repair blob: 0882d35 (pinned, never HEAD)
PASS   B: _probe_membership_sections.py _analyse() -> 'silent' is a FINDING at 0882d35
PASS   B: ... is CORRECTLY BRANCHED in the working tree
PASS   B: _probe_creator_content_analytics.py main() -> 'feed_hits' is a FINDING at 0882d35
PASS   B: ... is CORRECTLY BRANCHED in the working tree

all 10 demonstrations behaved as stated
```

**AND IT READ `HEAD:` UNTIL THE COMMIT LANDED.** The first version of this
receipt passed ten of ten and went RED ON TWO the instant the repair was
committed, because HEAD then WAS the repair and the "before" side became the
"after" side. Caught by the full suite, not by reading.

> **A RECEIPT PINNED TO A MOVING REFERENCE STOPS BEING A RECEIPT AT THE MOMENT
> IT IS MOST LIKELY TO BE BELIEVED** -- the commit that makes the fix real is
> exactly the event that re-points the reference at the fix. It is now pinned
> to `0882d35`, and if that blob ever stops resolving the demonstration says
> so and FAILS rather than skipping.

**AND THE RECEIPT WAS SHOWN NON-VACUOUS**, which is the half a receipt
generator usually skips. Demonstration A2 was re-run against the PRE-REPAIR
blob at HEAD `0882d35`, loaded as a module so the real committed code ran:

```
COUNTER-CHECK against the PRE-REPAIR source (HEAD 0882d35):
  A1 clean  -> True
  A2 broken -> True
  HEAD's own line: ['CONTROL must stay silent: 1 FAIL']
VERDICT: A2 would have FAILED at HEAD, so the receipt is not vacuous.
```

**The committed code printed FAIL and returned True in the same run.** That is
the census's defect, caught in the act, in a file under a banked row.

### 36.2 THE HONEST LIMIT OF THE REPAIRED CONTROL

`IMPOSSIBLE_HEADING` is `<h9>`, a level HTML does not have, so this control
reads 0 by construction on any real capture. **The repair proves the WIRING
refuses; it does not make the needle strong.** An assertion satisfied by an
empty result still cannot fail, and the injected-`<h9>` demonstration exists
because the live green could not have told me the difference. Registered as a
limit rather than smoothed, because a control that comes back the colour you
expected is the one nobody re-examines.

### 36.3 TWO DEFECT CLASSES A VARIABLE-BASED DETECTOR CANNOT SEE

Found by reading the five files, not by the detector, and neither appears in
the 129 in any form.

**A DISCARDED RETURN BINDS NO VARIABLE.**
`scripts/_probe_small_measures_live.py` states a contract in its docstring --
*"If a page control fails, this file prints SUSPECT against that surface and
does not offer its target counts as a reading"* -- and honoured it on ONE
surface of three. `read_events` and `read_feed_hashtag_context` called
`await _page_control(...)` as a bare statement and dropped the boolean. The
detector hunts a variable nobody branches on; here there is no variable. Both
sites now bind and branch.

> **A CONTROL WHOSE RESULT IS NEVER BOUND IS INVISIBLE TO A DETECTOR THAT
> LOOKS FOR AN UNUSED BINDING, AND IT IS THE SAME DEFECT ONE STEP EARLIER.**

**A VERDICT PRINTED FOR A HUMAN TO EVALUATE.**
`scripts/_probe_creator_content_analytics.py` prints *"structural fields EQUAL
to the feed: N of M"* then *"IF THAT IS MOST OF THEM, THIS ADDRESS IS SERVING
THE FEED"*, and returns 0 either way. For a declared CAPTURE that is a design
choice and it is NOT repaired here; it is written down so the next reader
knows the sentence is an instruction to a person, not a branch.

### 36.4 TWO MORE FALSE-POSITIVE MECHANISMS IN THE DETECTOR, MEASURED

Disclosed in `scripts/detect_unbranched_probe_controls.py`'s own docstring
beside the `passes` mechanism it already carried. The detector is NOT changed:
narrowing the marker rule moves a published census and is a wave of its own.

**THE BARE PYTHON `pass` STATEMENT.** The marker "pass" matches the keyword,
which is the idiomatic body of a swallowed `except` and therefore lands inside
the window of any value read in a `try`. Sweep: strip every line that is a bare
`pass` statement from each finding's window, re-test for a marker, count the
findings that lose their last one. **4 of 133 (3.0%)** as measured before this
wave's two repairs, and the same 4 of 131 (3.1%) after -- larger either way
than the 1.6% `passes` mechanism already disclosed. The denominator is dated
because it moved inside this wave.

**A WINDOW THAT REACHES A BANNER.** The window runs to the first later sibling
whose subtree sinks the name, which for a report accumulator flushed by a
printing `_write()` spans whatever the probe announced in between.
`_probe_job_search_result_sets.py main() -> lines` is flagged solely because an
`emit("positive control keyword: ...")` string sits ten lines into a 28-line
window. It is the single TIER-1 finding with five banked rows behind it, and it
is not a control at all.

**A PROXY FOR THE OPEN MARKER DISPUTE, offered without ruling on it.**
`tests/test_probe_controls_are_never_decorative.py` records an unresolved
question about three `_probe_events_surface_shape.py` entries where the marker
vocabulary collides with LinkedIn UI "control". Counted 2026-09-20: **56 of the
131 live findings (42.7%) have `control` as their ONLY marker, with no PASS /
FAIL / VOID / must-fire / must-stay-silent / sanity / agree vocabulary anywhere
in the name or window.** An upper bound on the class, not a verdict -- a real
control can be named without verdict words. The three disputed entries sit
inside that 56.

### 36.5 THE RATCHET NOW CARRIES ITS TRIAGE, WHICH 34.8 ASKED FOR

133 -> 131, GAINED 0, LOST 2, both removed rather than left to rot.

Section 34.8 diagnosed the hole and declined to fix it -- *"a triage table
whose entries cannot carry their triage is a census wearing a ratchet's
name"*, and migrating the format *"is a wave and not a merge step"*. This was
a wave. `scripts/probe_controls_known_decorative_baseline.json` gained an
**optional** `reason` string; ten entries carry one, 121 do not, and the
difference is the point: an entry without a reason is visibly untriaged rather
than silently assumed reviewed.

`test_baseline_file_is_well_formed` asserts the field's shape and that it has
not been WIPED -- a regeneration straight from the detector emits no reasons
and would erase every triage ever recorded. **Deliberately no count floor**: a
floor is an incentive to write reasons in bulk, which is the rubber stamp 34.8
warned about. Shown failing on three doctored inputs against one control, with
the shipped test function imported rather than re-implemented:

```
PASS   1. reasons stripped must go RED                RED as required
PASS   2. a blank reason must go RED                  RED as required
PASS   3. an unknown field must go RED                RED as required
PASS   4. CONTROL: the real file must stay green      green
```

**AND THE BASELINE'S OWN COMMENT WAS STALE.** It told a reader the test *"does
NOT require this file to shrink when an old one is fixed"*. The test has been a
two-way ratchet since the peer review that caught it being one-way. A reader
obeying the comment would have left both repaired entries in place and gone
red. Rewritten.

### 36.6 THE LAW THIS WAVE ADDS, AND THE CENSUS FINDING DID NOT FIND IT

Five banked rows cite one instrument, one session, one evidence document. The
document is a composite of TWO runs and names only one; the raw output path it
points at had been overwritten twice, forty minutes before the document was
written; and the two runs disagree about the drift floor -- 0 in the run the
five rows quote, 4 in the run made twenty minutes later. On the stricter floor
four rows get stronger (MOVED 14, 14, 12, 14 above a 4-id floor) and one flips:
`f_JT=F moved 2 -- WITHIN DRIFT (4), not evidence`.

> **A THRESHOLD MEASURED PER SESSION MUST BE QUOTED WITH ITS SESSION, OR THE
> FRIENDLIEST SESSION BECOMES A PROPERTY OF THE SURFACE.**

**AND THE WHOLE EVIDENCE CHAIN FOR THOSE FIVE ROWS ENDS OUTSIDE THE
REPOSITORY.** The raw output was overwritten twice the same hour, and the
progress document holding the surviving prose is under `_audit/_scratch/`,
which `.gitignore:156` quarantines unconditionally -- `git ls-files
_audit/_scratch/` returns nothing. The cells CITE rather than DEFER so
`tests/test_no_committed_document_defers_to_an_ignored_path.py` is right to
pass them; the narrower problem is that the numbers are stated in the row and
checkable nowhere, so an over-stated one survives until somebody opens a
machine that still has the file.

The probe understood this -- it takes the stability control LAST, on purpose,
so it spans the whole session -- and five census cells then copied one
session's number across as though it described LinkedIn. The cells are
corrected in place with a declared CORRECTS/CORRECTED BY pair; no row's state
moved, and the case for moving row 11 anyway is written out for whoever owns
the census.

**THE POINT FOR THIS REGISTER: none of that came from the census finding.** The
flagged control in that file was an accumulator. A decorative control is a
defect you can grep for. This one was reachable only by opening the evidence
and reading it against the outputs still on disk.

### 36.7 DISPOSABLE, declared

The three edit scripts, the counter-check harness, the baseline updater and the
doctored-baseline demonstration were scratchpad-only and are not shipped. The
two receipts that matter are re-runnable from the repo:
`scripts/_check_repaired_probe_controls_can_fail.py` and the detector itself.
The two gitignored captures copied into this worktree to re-run section 1 are
ignored here as everywhere and are not part of any commit.

---

## 37. THE SHA-CITATION WAVE: KIND BEFORE RESOLUTION, THIRD COSTUME (sha-repair-sixty, 2026-09-20)

### 37.1 `scripts/check_cited_shas_resolve.py` -- every cited SHA must resolve in a CLONE

**ADMITTED, AND SHOWN FAILING.** The red proof is
`tests/test_a_cited_sha_resolves.py::test_the_detector_finds_a_planted_citation`:
a planted one-line document whose only citation is a seven-character hex token
that names no object is extracted as exactly one candidate and convicted. Its
mirror, `test_a_resolvable_citation_is_not_convicted`, plants the same sentence
with `HEAD`'s own abbreviation and asserts zero findings -- because an
instrument that resolves NOTHING reports everything missing and looks exactly
like a finding.

**THE GUARD CONVICTED THIS ENTRY ON ITS FIRST RUN, and that is the second time
today a check has fired on prose DESCRIBING its own mechanism.** The paragraph
above originally quoted the planted sentence verbatim, which put a deliberately
nonexistent token into a real commit slot in a tracked document. The test file
is not scanned; the register is. Same shape as this repository's
correction-marker guard reading a sentence about markers AS a marker: **prose
about a mechanism is indistinguishable from the mechanism to a matcher that
only looks at shape.** Quoted in paraphrase here for that reason.

**WHAT IT ASSERTS.** A short SHA in an audit document is a promise a reader can
check. The predicate is `git merge-base --is-ancestor <sha> master`, read by
exit code, **never `git cat-file`**. That distinction is the instrument, not a
detail: this repository keeps a `pre-purge-restore` tag and 80+
`worktree-agent-*` branches, so `cat-file` answers "commit" for objects no
clone can reach. `test_ancestry_not_existence_is_the_predicate` pins it by
taking a real off-`master` branch tip and asserting `cat-file -e` exit 0,
`--is-ancestor` exit 1, and `guard.resolves(...) is False`. That control
asserts its own fixture exists FIRST and fails loudly rather than skipping --
if the branch is ever deleted, a skipping control would silently let the guard
become the broken thing it replaced.

**FOUND, on first run: 22 distinct SHAs across 29 citations in 19 documents.**
Pinned, not repaired -- other waves' territory, three of them live. Two-way
ratchet: red on a new one, red when a pinned one disappears.

### 37.2 THE LAW, IN ITS THIRD COSTUME IN ONE DAY

> **A ZERO FROM A RESOLVER MEANS "NOT OF THIS KIND, OR ABSENT", AND IT CANNOT
> DISTINGUISH THEM. DECIDE WHAT A TOKEN IS BEFORE ASKING A RESOLVER ABOUT IT.**

Three waves hit it on 2026-09-20 wearing three different costumes, and **the
third one proves no shape filter can be the answer**, because the corpus
supplies counter-examples in both directions:

| direction | receipt |
|---|---|
| a filter removing NOISE | 280 of 340 "dangling SHAs" were `a`+digits help-article ids |
| the SAME filter removing SIGNAL | `a540461` and `a604394` are that exact shape **and are real commits**; `a604394` does not resolve, and the filter that fixes the 280 deletes the finding |
| the companion "not all digits" filter | `5480246`, `5581950` and `9580360` are all-digit real SHAs -- and `9580360` is a **live twin inside a repair's own mapping table** |

A filter that drops a repair's own output is not removing noise. **The SLOT
decides; the shape cannot.** One slot phrase was measured and DROPPED for the
register: a bare ``in `X` `` selects 44 occurrences and 8 are help-article ids,
including a document naming the kind in the same clause.

### 37.3 A REPAIRED CITATION AND AN UNREPAIRED ONE HAVE THE SAME TOKEN SHAPE

This is why the guard has suppressors at all, and it is the finding that makes
a shape-only census unusable on this corpus. The August repair KEPT all 24 dead
hashes -- it had to; the dead hash is the key a reader arrives with -- and
added a mapping table plus a top-of-file declaration. **A guard that fires on
that punishes the repair and gets switched off.** Every suppressor is quoted
from the corpus rather than invented. The disclosure suppressor exists because
the guard's first run convicted the sentence *"and no clone can reach
`5a69147`"* -- a document being correct out loud in the guard's own recommended
words.

### 37.4 A UNION ASSERTION OVER A REDUNDANT CORPUS CANNOT DETECT A LOST SOURCE

**Registered against myself.** My first mutation control stripped one mark and
asserted the citation came back. It failed on both cases -- not because the
suppressors are broken but because they OVERLAP: both repaired documents carry
a declaration AND a mapping table, so removing either leaves the other covering
the token. Had the mapping-table parser broken later, a "is it still
suppressed?" test would have stayed green on the declaration alone and the
parser would have been dead code nobody noticed. **Controls now assert PER
SOURCE:** break one mark, and *that verdict* must stop being handed down, with
a separate full-strip case for the union.

### 37.5 A SUPPRESSOR WITH NO EXCLUSIVE CORPUS EXAMPLE IS A HOLE, AND I SHIPPED ONE

Chasing 37.4 showed `MARKED-DEAD-DOC` claims only **2** real sites, both on
hashes that resolve anyway: everything it would cover is already covered by
`MARKED-MAPPED`. It is KEPT rather than deleted -- declaring a document's SHAs
dead *without* a mapping table is exactly what you do when no honest twin
exists, and a guard that convicts that repair is a guard that gets switched off
-- but it is now controlled on a **planted** document, with its thinness stated
in the test's own docstring rather than left to look load-bearing.

### 37.6 THE ONE SHAPE RULE THAT SURVIVED, AND WHY IT IS ADMISSIBLE

`DIGEST_LENGTHS = {16}`. Not a guess: a printed table of what was seen at every
length over the guard's own candidate set -- 7 (186/29/22), 8 (1/0/0),
12 (10/2/0), 16 (0/0/3). Commit citations here are 7, 8 or 12 characters
(12 because `linkedin_server_info` reports `build.code.commit` at that width);
no resolving citation is 16, and all three 16-character tokens in a commit slot
are 64-bit content digests. Corpus-wide: 47 distinct 16-hex tokens, zero
resolve. `test_the_digest_bound_hides_no_resolving_citation` re-derives that
from the live corpus and reds if any 16-char token ever resolves. **The bound
excludes 16 ALONE** -- not 32, 40 or 64, because a full SHA is a legitimate
citation and a symmetrical-looking rule is not evidence.

### 37.7 DISPOSABLE, declared

The census, reconciliation and slot-measurement scripts written for this wave
(token extraction, kind bucketing, the boundary-difference finder, the
length-bound measurement) are **DISPOSABLE**. Everything durable in them is
either inside `check_cited_shas_resolve.py` or written out with its numbers in
`_audit/2026-09-20-the-sixty-dangling.md`. They are not registered.

### 37.8 THREE MORE, FOUND BY RUNNING THE FINISHED GUARD AT THE TREE IT WAS ADDED TO

Writing the controls found 37.4 and 37.5. Pointing the committed instrument at
the corpus it had just joined found three the controls could not, because a
guard's own documentation is part of the corpus it scans.

**A DOCUMENT QUOTING THE DECLARATION WAS TREATED AS MAKING ONE.** The audit
report for this wave quotes *"EVERY SHORT SHA IN THIS FILE IS DEAD"* twice, as
discussion. The unbounded pattern read it as a declaration and cleared every
citation in the reporting document: `MARKED-DEAD-DOC` 2 -> 9, and **the guard
got quieter**. Fixed positionally, bounded to the first 40 lines, against a
measured 3 and 3 for the two real declarations -- because a declaration is
something a reader meets BEFORE the citations it covers, so one at line 242
protects nothing at line 20.

**THIRD INSTANCE OF ONE SHAPE IN THIS REGISTER.** The correction-marker guard
read a sentence about markers AS a marker and fixed it by anchoring at line
start. 37.1 above quoted a planted citation into a live commit slot and was
convicted. Now this.

> **PROSE ABOUT A MECHANISM IS INDISTINGUISHABLE FROM THE MECHANISM TO A
> MATCHER THAT ONLY LOOKS AT SHAPE.** Every guard whose documentation lives
> inside its own corpus pays this, and the payment is always the same: the
> guard goes QUIET, never loud.

**MARKDOWN EMPHASIS INSIDE A PHRASE DEFEATED A MATCH.** This corpus writes
*"does **not** resolve"* as readily as the plain form, and every emphasised
disclosure was invisible to `do(?:es)\s+not\s+resolve`. Emphasis is stripped
before the search now; backticks are not, since a disclosure names its SHA in
them.

**THE GUARD CONVICTED ITS OWN TEST SUITE.** Two positive controls resolved
`HEAD` and asserted reachability. They passed all afternoon and went red the
instant the wave made its own commit -- because the suite runs from a
`worktree-agent-*` branch whose HEAD is not an ancestor of `master`, which is
precisely the defect the guard finds. **A test suite that assumes its own
branch is published is the same error as a wave reporting its work by a SHA on
that branch**, and it was committed in the file whose subject is that error.
Controls now resolve `master`, and `_on_master()` fails loudly rather than
skipping if it cannot.

## 40. THE EVIDENCE-THAT-RESOLVES WAVE: A REPAIR THAT PAYS FOR ITSELF, AND A COUNT OF 9, 2026-09-20

Full evidence: `_audit/2026-09-20-the-evidence-that-resolves.md`.
Two instruments enter, one strengthened and one new. Both shown failing.

### 40.1 `scripts/check_cited_shas_resolve.py` -- THE SUPPRESSOR NOW PAYS FOR ITSELF

**THE HOLE.** `MARKED-MAPPED` is the strongest suppressor in that guard: one
row of a `## Dead hashes, recovered` table silences a dead hash at every one of
its sites in that document. It fired on the mere PRESENCE of the hash in column
0. A row naming a garbage live hash -- or none at all -- switched the guard off
exactly as well as a correct one.

> **A REPAIR NOBODY CAN CHECK IS THE GUARD'S OWN DEFECT WEARING THE GUARD'S
> UNIFORM.** A suppressor that costs nothing to satisfy will eventually be
> satisfied by something that is not a repair.

`broken_remaps()` now requires, per row: a live hash exists; it is an ancestor
of `master`; the SUBJECT CELL byte-matches that commit's real subject; and the
row does not map a hash to itself. The subject check is the one that catches a
remap pointing at a real-but-wrong commit -- the failure where everything
resolves and the reader still lands in the wrong place.

**SHOWN FAILING FOUR WAYS** on planted rows (non-resolving live hash; absent
live hash; wrong subject; self-map), each asserting its specific message, with
a positive control on a correct row so the red means something.

**AND IT CONVICTED THE CORRECT REPAIR ON ITS FIRST RUN.** It red-flagged
`94600de` and `db99276`, whose rows read `**UNMAPPED** -- see below` above two
paragraphs explaining that every positional candidate is already claimed on
better evidence. Section 37 had already ruled: *"'UNMAPPED' is not a shortfall.
A guessed hash has no twin to find. Recording the gap IS the repair."*

> **A ROW THAT SAYS IT HAS NO TWIN HAS DISCHARGED THE BURDEN; A ROW THAT IS
> MERELY SILENT HAS NOT.** The exemption keys on the confidence cell
> (`UNMAPPED`, `NEVER-LANDED`) and is controlled by DEFEATING it -- the same
> row with an ordinary confidence cell is still a finding. Silent and honest
> are different, and a guard that cannot tell them apart convicts the honest
> annotation and is then switched off.

### 40.2 THE MARKER WHOSE SHAPE IS ITS OWN VERIFICATION

The 22 repaired citations carry, in prose:

    at `<dead>` (branch-only; on `master` at `<live>`)

**WRITTEN WITH PLACEHOLDERS, DELIBERATELY.** A register that documents a
citation form is itself inside the corpus the guard scans. 37.1 records this
file being convicted for quoting a planted citation into a live commit slot,
and a first draft of THIS section did it again with the real pair -- the
boundary gate refused the commit, naming `_audit/INSTRUMENTS.md` for
`c4d2be2` and `806360a`. Real hashes belong in the wave's audit document,
which carries a mapping table for them; the register keeps the SHAPE.

``on `master` at `<live>` `` puts the live hash into the ``at `<live>` `` slot the guard
already reads. **A marker naming a hash that does not resolve is convicted by
the existing, already-controlled matcher**, so no new matcher was written for
that half.

> **BUILD A NEW MARK OUT OF A SLOT THE INSTRUMENT ALREADY READS.** A mark that
> needs its own matcher needs its own controls, its own quote-trap and its own
> way to rot. A mark assembled from an existing verified slot inherits all
> three solutions.

**THE FOURTH INSTANCE OF 37.8's SHAPE, AND THE FIRST THAT WENT THE RIGHT WAY.**
The wave's own audit document quotes that marker verbatim to explain it, which
is a genuine citation of a branch-only hash in a document with no mapping
table. **The guard convicted it, at that file's own line 85, on the first run
after it was written.** The first three instances of this shape all made a
guard QUIETER. This one made it louder, and by construction rather than by
luck: the marker is deliberately NOT a suppressor -- the mapping table is -- so
quoting a marker can only ADD a citation that must then be answered. Pinned by
`test_a_marker_alone_suppresses_nothing`. That document now carries its own
one-row table.

### 40.3 TWO DEFECTS THE REPAIR HAD, FOUND BY MEASURING THE REPAIR

Both survived a green guard and a reading of the diff.

**SIX MARKERS WERE VERIFIED BY NOTHING.** `candidates()` scans LINE BY LINE.
Six markers wrapped between `at` and the backtick, so six live hashes sat in no
slot -- the self-verification in 40.2 was absent on six of twenty-one, and
nothing said so.

**ONE REPAIRED TOKEN VANISHED INSTEAD OF READING AS REPAIRED.** One hash held
its only slot through the `landed-after` form -- the backticked hash and the
word `landed` adjacent on one line. The marker went between them and the token
left the guard's view entirely.

> **A CITATION THE GUARD CAN NO LONGER SEE IS INDISTINGUISHABLE FROM ONE
> SOMEBODY DELETED.** When you annotate a token in place, check the token still
> occupies a slot afterwards. An annotation can silence the thing it annotates.

Pinned by `test_every_inline_remap_marker_is_self_verifying`, mutation-
controlled by `test_the_marker_matcher_convicts_a_wrapped_marker`. A third
non-uniformity -- a marker wrapping between `` `master` `` and `at`, still
verified but in a second spelling -- was caught by that test's count floor and
made canonical: **a matcher that tolerates two spellings will one day tolerate
three and then miss one.**

### 40.4 `scripts/check_banked_evidence_is_reachable.py` -- NEW

Can a reader who CLONES this repository reach the evidence under a census row
in a banked state? Reachable means TRACKED IN GIT; everything else is a named
class (GITIGNORED / ABSENT / UNTRACKED-LOCAL / ABSOLUTE-PATH / NOT-IN-REPO).

**IT MEASURES AND DOES NOT DEMOTE.** Moving a row is a ruling. The instrument
produces a count and a per-row list naming the artifact, and nothing else.

**Measured 2026-09-20 and RE-MEASURED after each of two merges of `master`,**
because the census moved under the wave three times while it ran. Final
reading: 94 banked rows, 126 cited artifacts, **9 rows** resting on at least
one unreachable artifact, **0** with no reachable artifact at all, 15
unreachable artifacts and all 15 are `_audit/_scratch/` paths. 26 further rows
describe a live run with no tracked script, reported separately as the softer
number it is.

> **THE ANSWER MOVED THREE TIMES AND ONLY RE-MEASURING CAUGHT IT.** 7, then 7,
> then 9 -- the last jump because a sibling wave banked thirteen more rows in
> the same window and two of them cite `_audit/_scratch/`. **This class is not
> an inherited mess being counted down; the generator is live.** A figure taken
> before a merge and reported after one is a reading with a timestamp the
> reader cannot see.

**THE RE-RUN SAID 8, AND RE-MEASURING RATHER THAN RELAYING IS WHY IT SAYS 7.**
A row `master` had just corrected into a banked state brought a citation of
`perform.md:3462-3487` with it. No tracked file has that name -- but exactly
one tracked basename ENDS with it, and the line number settles which: 4,966
lines against 298 for the only other candidate.

> **AN ABBREVIATED CITATION IS NOT AN UNREACHABLE ONE.** The evidence is
> reachable and the path as written is not; folding the second complaint into
> the first inflates the one integer the instrument exists to state exactly.
> Give it its own class, print it in full, and do not count it -- with the
> mirror asserted both ways, or the class is a hole rather than a distinction.

**SHOWN FAILING** on a planted banked row citing a gitignored path, with a
mirror control on a row citing only tracked paths, and an unbanked row citing
the same path asserted clean.

**EVERY DENOMINATOR IS A REFUSAL POINT**, because the brief that commissioned
it named the hazard: `sweep_blobs_for_identity.py --help` took `--help` as a
git range, swept 0 blobs and printed `PASS: 0 hits across 0 blobs`. Missing
slice, zero table rows, zero banked rows, zero artifacts, unknown argument --
all exit 2. `--help` prints usage and exits 0.

### 40.5 FOUR DEFECTS THE NEW INSTRUMENT FOUND IN ITSELF

**A LINKEDIN ROUTE IS NOT A PATH, AND THE CRASH WAS THE GOOD OUTCOME.** The
first extractor admitted `/jobs/collections/recommended/`; the first run died
inside `git check-ignore` on a token cleaned down to `/`. Had `check-ignore`
shrugged instead, every route would have read ABSENT, the tool would have
reported hundreds of wrong findings, and **the real nine would have been
invisible inside its own noise**.

**FOUR BANKED ROWS WERE DROPPED BY A STATE SPELLING.** The corpus writes
`**CP 2026-09-19**`, `**COVERED-PROVEN 2026-09-05**` and
``MEASURED-ABSENT `SKILL` ``. They were visible ONLY because the instrument
prints every state spelling it does not recognise.

> **PRINT THE VOCABULARY YOU REJECTED.** A refusal that names only what it did
> not match is half a measurement -- and here the other half was four rows of
> the answer.

**A STALE STATE COLUMN, AND 121 ROWS SKIPPED ON WIDTH.** A header index carries
into the NEXT table: a summary table headed `| family | rows | read/write |
reversible | shape |` was read as five rows with a state of `REV`. And
requiring a row's cell count to match its header's silently discarded 121 rows
across four slices, some of them malformed capability rows. **The state cell is
now found BY VALUE with the header as tiebreak**, rows naming several are
reported rather than guessed at, and 10 state-legend rows
(`| COVERED-PROVEN | 21 | 14.0% | 21 |`) that were inflating the denominator
are excluded AND counted.

**A WINDOWS LINE ENDING TURNED EVERY GITIGNORED ARTIFACT INTO "ABSENT".**
`git check-ignore --stdin` was fed newline-separated paths through a
`text=True` pipe: Python wrote CR LF, git took the CR as part of the path and
echoed it back C-quoted, so every membership test missed. Non-empty set, exit
0, nothing to notice.

> **USE `-z` FOR ANY BATCHED GIT PATH CALL ON WINDOWS.** The newline form is
> wrong silently, and wrong in the direction that changes a CLASS rather than a
> COUNT -- which is worse, because a count that moves gets questioned and a
> class that is wrong gets quoted.

### 40.6 THE PIN AT ZERO

`tests/test_a_cited_sha_resolves.py` `PINNED` went 26 rows to `set()`, because
all 22 SHAs were repaired rather than because the detector stopped seeing them.

> **AN EMPTY TWO-WAY PIN IS STRONGER THAN A FULL ONE.** With nothing pinned,
> any regression in any suppressor puts a citation straight back into the
> finding set and the ratchet reds naming it. A pin of 26 absorbed exactly
> those regressions silently, for those 26. The only direction an empty pin
> cannot cover is the detector going blind, and that needs a planted red proof
> -- a different test, which must exist separately.

### 40.7 THE STATE VOCABULARY WAS IMPORTED, AND THE IMPORT WAS MEASURED

40.4's first draft hand-rolled its own census state vocabulary.
`scripts/count_census_states.py` already ships one, holding `ER`, `CCD` and
`CANNOT-DELIVER` beside the long forms -- each admitted with the receipt for
what its absence once cost -- and guarded by
`tests/test_state_cell_dialects_refuse_loudly.py`. A third hand-rolled copy in
this repository would have been exactly the scar that file already carries.

> **IMPORTING AN INSTRUMENT IS A CHANGE TO THE MEASUREMENT, NOT A TIDY-UP.**
> Print the numbers before and after. Here the banked-row count stayed 79 and
> the finding count stayed 7, so the import bought dialect coverage at no cost
> to the answer -- but "it was only a refactor" is the sentence that stops
> anyone checking.

Two things keep the copies from drifting apart later, and neither is a comment:
any banked spelling that leaves the shipped vocabulary raises at IMPORT time
rather than quietly un-banking those rows, and the run prints a
`MISSPELLED state cells` count on every invocation.

**AND THE IMPORT BROUGHT ONE FALSE POSITIVE, WHICH IS WHY THE SCOPE IS NOW
LOAD-BEARING.** The shipped `dialect_of` flags `ABSENT` twice, both in a
two-column table about page ADDRESSES where it means the page is not drawn. It
is a shouted word built only out of the state vocabulary's own atoms, so the
heuristic cannot help but see it. Scoped to rows of four cells or more -- a
capability row's shape in these slices -- because **an instrument that cries
wolf in a census is disbelieved exactly where it is most needed.**

### 40.8 `scripts/sweep_blobs_for_identity.py` -- THE GREEN THAT MEASURED NOTHING

`sweep_blobs_for_identity.py --help` took `--help` as a git range, swept 0
blobs and printed **`PASS: 0 hits across 0 blobs`** -- exit 0 from the tool
that checks blobs for a real person's identifiers before they are published.
`_git()` returned `out.stdout` and discarded `returncode` and `stderr`, so a
failed `rev-list` produced an empty commit list and `main()` fell through to
its `PASS` branch. The module already had a MUTE CHECK for an empty NEEDLE set
and none for an empty CORPUS.

> **A MUTE-CHECK ON THE NEEDLES AND NONE ON THE CORPUS IS HALF A GUARD.** Both
> ends of a search can be empty and both emptinesses produce the same clean
> result. Whichever one you thought of first, the other is the one that bites.

Every zero now refuses: unresolvable range, resolvable-but-empty range, and
commits-with-no-blobs, each with a DISTINCT message, none beginning `PASS` or
`FAIL`.

**REFUSING ON A VALID-BUT-EMPTY RANGE IS NOT OBVIOUS AND THE RULING WENT ROUND
TWICE.** The case for passing is real: an empty `origin/master..HEAD` is the
normal state of a synced repo and it is the one live caller's real invocation.

> **AN EMPTY RESULT IS AMBIGUOUS BETWEEN "THERE IS NOTHING TO CHECK" AND "I WAS
> POINTED AT THE WRONG HISTORY", AND THE TOOL CANNOT TELL THEM APART.** A
> misconfigured upstream, a detached HEAD, a typo'd ref that resolves, a fresh
> clone with no `origin/master` -- each yields zero while unpushed work sits
> outside the measured range. **FAIL-CLOSED BEATS FAIL-INFORMATIVE WHEN THE
> MISS IS IRREVERSIBLE**, and publishing an identifier here is irreversible:
> a force-push leaves retained objects resolvable by SHA.

**THE REJECTED MIDDLE OPTION, recorded with its argument.** An intermediate
build exited 0 with TAGGED verdicts -- `PASS (NOTHING IN RANGE)`,
`PASS (NOTHING SWEPT)` -- never the bare sentence. It loses on a fact:
`purge_denied_term.py` selects the verdict with
`l.startswith(("PASS", "FAIL"))`.

> **A QUALIFIER AFTER THE FIRST WORD IS INVISIBLE TO A PREFIX MATCH.** When one
> string is read by a human AND by a gate, and they do not parse it the same
> way, the tag informs the reader and does none of the gate's work. Put the
> distinction where the machine reads, or accept that only the human has it.

And the prefix carries a second load: that script's closing line is *"If either
FAILs, run: `git reset --hard <tag>`"*, so **`FAIL` there names a DESTRUCTIVE
remedy**. A refusal meaning "I could not establish anything" may not be spelled
as the word that tells an operator to hard-reset. `(no verdict)` is the correct
rendering and is now deliberate rather than incidental.

**THE CONTROL THAT TOOK THREE DRAFTS, and it is 37.8's shape a fifth time.** A
static check banning the original sentence from the source first text-searched
the whole file and hit the docstring's own explanation of the invariant; then
searched past the docstring and hit two code COMMENTS that name it for the same
reason.

> **WALK THE AST FOR STRING CONSTANTS AND EXCLUDE DOCSTRINGS BY NODE IDENTITY.**
> A text scan cannot tell "explains the sentence" from "prints the sentence".
> An AST walk can: a comment is never a node, and a docstring is an
> identifiable one. What remains is exactly the set of literals that can reach
> stdout.

---

## 38. THE UNFIRED-TWENTYSEVEN WAVE: DISCRIMINATION, NOT RESPONSE, 2026-09-20

The census carried 27 rows as `COVERED-UNFIRED` plus 8 in `jobs.md`'s short
spelling `CU` -- 35 rows whose tool SHIPS and had never been fired. This wave
fired what could honestly be fired. Three probes and one control suite enter
the register; one instrument was REPAIRED after shipping a false positive on
live data, and that repair is the most transferable thing here.

### 38.1 THE LAW THIS WAVE IS AN INSTANCE OF: A RESPONSE IS NOT A MEASUREMENT

Every one of these rows had been banked UNFIRED on a SOURCE TRACE -- the
constant exists, the field is emitted, therefore the capability is covered.
True about the tree, and silent about LinkedIn. **The obvious repair, "fire it
and see if it comes back", is ALSO wrong, and in the same direction.**

    a job-search filter LinkedIn ignores      returns 7 healthy rows
    a filter appended to the WRONG query key  returns 7 healthy rows
    an insight reader whose selector rotted   returns False for every posting

All three respond. All three look exactly like success. **So the measure is
DISCRIMINATION: does the thing change its answer when its input changes?**

* For the BOOLEAN insight fields, a THREE-WAY tally -- true / false / absent --
  and a row banks only on `OBSERVED-BOTH`. Measured: every value returned
  exactly 7 rows, the known per-page window, **so a row COUNT would have
  discriminated nothing at all.**
* For the FILTERS, the returned JOB ID SETS are compared across every permitted
  value, and the verdict is the number of distinct sets.

### 38.2 THE DRIFT FLOOR, AND WHY A DIFFERENCE IS NOT EVIDENCE EITHER

LinkedIn reshuffles its own results between two identical requests seconds
apart. So "the filtered set differs from the baseline" proves nothing until you
know how much the platform already disagrees with itself.

`scripts/_probe_unfired_job_search_filters.py` fires the baseline query TWICE,
back to back, before any filter runs, and prints that symmetric difference as
the DRIFT FLOOR. Every filter verdict is judged against it, and a filter whose
widest disagreement falls at or below the floor is reported as
`INDISTINGUISHABLE FROM DRIFT` rather than counted.

**THE FLOOR IS A PER-SESSION MEASUREMENT AND IS QUOTED WITH ITS SESSION.** It
was **2 of 7** on the main run and **0** on the J 7 re-fire an hour later. A
threshold taken once and carried forever becomes a property of the friendliest
session; these two readings of the same quantity, an hour apart, are the
argument for never doing that.

### 38.3 THE INSTRUMENT THAT SHOUTED A FALSE POSITIVE, AND THE REPAIR

This repo requires `dom.read_invitation_badge` before and after any live read,
to prove the read consumed no counter it passed. The first version of this
wave's check compared `len(str(reading))` -- **the character length of the
whole dict's repr** -- and reported, on a run that opened four job postings:

    badge BEFORE: a reading of 60 characters
    badge AFTER:  a reading of 89 characters
    CONSUMPTION: THE BADGE MOVED. Something was spent.

Nothing was spent. The reader returns `{links, badge_links, label, error}` and
leaves `label` None whenever the nav has not hydrated or draws a number of
badge links other than one. **An unhydrated first read followed by a hydrated
second read lengthens the repr by exactly the label** -- and a length check
cannot tell that from a consumed invitation.

**THE GENERAL FORM: A PROXY OVER A STRUCTURE MEASURES THE SERIALISATION, NOT
THE QUANTITY.** The repair compares the structured fields, and answers UNKNOWN
unless BOTH ends are readable -- because "one end could not be read" and
"nothing was consumed" are different claims, and only one of them is about the
account.

### 38.4 THE THREE PROBES

| file | fires | rows |
|---|---|---|
| `scripts/_probe_unfired_job_detail_insights.py` | `linkedin_job_detail` over N live postings | J 24, J 26, J 27, J 121, J 122, P K10 |
| `scripts/_probe_unfired_job_search_filters.py` | `linkedin_search_jobs` across every filter value | J 2, J 4, J 5, J 6, J 7, J 10, J 151 |
| `scripts/_probe_unfired_self_reads.py` | `linkedin_compose_fields`, `linkedin_my_activity_items` | M M45, M C41 |

All three take the same shape, and it is forced by a defect measured here:

**`BROWSER.session()` HOLDS A SINGLE-FLIGHT LOCK FOR THE WHOLE OF ITS BODY,
AND EVERY SHIPPED TOOL OPENS A SESSION OF ITS OWN.** A probe that holds a
session and then calls a shipped tool DEADLOCKS. It presents as a silent hang
indistinguishable from a slow page load, and it cost two timed-out runs before
it was found. **Anything firing a shipped tool must own no session at the
moment it does so**, so each probe is three phases: our session for the control
and opening badge, NO session while the tools run, our session again to close.

Each probe also carries the standing obligations: a known-served admitted
address read FIRST and again LAST (a control that stops serving mid-run makes
the readings VOID, not data), the badge readings at both ends, and counts and
verdicts only on the way out -- no title, employer, location, job id or panel
text is printed, with raw captures going to gitignored `_state/`.

### 38.5 `tests/test_unfired_probe_verdicts.py` -- ADMITTED, AND SHOWN FAILING

13 controls. Every one plants the specific defect that would have let this wave
inflate its own count, and requires the instrument to REFUSE.

**SHOWN FAILING, NOT ASSUMED.** Two defects were planted in the probes and the
suite was re-run:

    _bankable() also banks "NEVER-TRUE"      -> test_a_field_false_on_every_
                                                posting_is_refused_not_banked
                                                FAILED
    _verdict()'s identical-sets arm disabled -> test_a_filter_whose_every_value_
                                                returns_the_same_rows_is_refused
                                                FAILED

    2 failed, 11 passed

Both mutations were reverted and the suite is 13 green. The two red tests are
the two failure modes that would have cost this wave four rows and five rows
respectively -- a dead reader banked as a working one, and a dropped filter
banked as a live one.

Positive controls are included deliberately: without
`test_a_discriminating_field_is_the_only_thing_that_banks` the refusals prove
only that the function refuses everything, which certifies nothing either.

### 38.6 WHAT THE WAVE ACTUALLY MOVED, INCLUDING WHAT IT REFUSED TO MOVE

    COVERED-PROVEN           39 -> 51    (+12)
    COVERED-UNFIRED          27 -> 19
    CU                        8 ->  3
    COVERED-CANNOT-DELIVER   15 -> 16    (N A6)
    stated rows                   704    unchanged
    GAP                           300    unchanged

**THE CEILING WAS NEVER 27.** Of those 27 rows, 13 are inherently WRITES
against a real professional identity (`publish_post`, `comment_on_item`,
`react_to_item`, `send_invitation`, `follow_company`, `unfollow_company`, the
six profile-field writes) or have no input to fire with. They cannot be fired
at any price and were not.

**THREE ROWS WERE FIRED AND DELIBERATELY NOT BANKED**, which is the wave's most
load-bearing output:

* `J 121` -- `applicant_insights` arrived on 11 of 11 postings, and the row is
  about a RANKING PERCENTILE. Measured across all 11 panels: percentile 0,
  rank 0. `metrics` carries applicant COUNTS. **7 of 11 postings drew the gated
  control `Show Premium Insights`, which the reader does not open** -- that is
  where the percentile lives. NOT DELIVERED.
* `J 122` -- same panel, and PARTIAL: seniority and education arrive with
  percentage splits, `skill` appears in **0 of 11**, and the panel has no
  skills sub-key at all. Half a capability is not a banked row.
* `M C41` -- `linkedin_my_activity_items` refused again, with a THIRD distinct
  reason (`self_assertion_unreadable`) alongside the recorded
  `no_page_owner_heading` and `no_self_assertion`. It has still never returned
  an item.

**A PROBE REPORTING ONLY "THE PANEL ARRIVED" WOULD HAVE BANKED J 121 AND J 122
ON EVIDENCE FOR NEITHER.** That is the same disease as a check that cannot
fail, one level up: a measurement aimed at the container rather than at the
claim.

### 38.7 FOUR ROWS NOT FIRED BECAUSE THE COST LANDS ON SOMEBODY ELSE

`N 20`, `N 45`, `M M33` and `M M43` are READ-ONLY by this codebase's write-gate
classification -- no `_write_tool` call, no `confirm_token`, absent from the
server's own twelve-name write list. **They were still not fired.**

`linkedin_notifications` loads `/notifications/`, which CLEARS THE UNREAD
BADGE. Its own docstring: *"this is the only server-side change any READ in
this package causes WITHOUT BEING ASKED FOR IT."* `linkedin_open_messaging`
opens a LinkedIn-chosen conversation thread and may reset the messaging badge;
`_audit/2026-08-30-linkedin-writes.md` already declined it in as many words --
*"The cost lands on somebody who is not him, so it is his to spend."*

**READ-ONLY BY THE GATE IS NOT THE SAME AS FREE.** A tool that destroys
information the operator has -- which notifications he has not yet seen -- is
spending something, whatever the classifier says. That reasoning had not
expired, and a second wave spending it quietly would have been worse than the
first wave declining it loudly.

### 38.8 TWO SMALLER TRANSFERABLE FINDINGS

**A REFUSED ARGUMENT MUST NOT BE RETURNED AS AN EMPTY RESULT.** `_ids()`
originally returned `frozenset()` for every unhappy path alike. `sort_by` was
fired with LinkedIn's UI label `recent` at a tool whose permitted values are
`relevance` and `date`; the tool refused correctly, and the probe reported
`rows=0`, which read as LinkedIn serving nothing and was nearly written up as a
server defect. **The argument was wrong, the server was right, and the
instrument could not say so.** It now announces an argument refusal distinctly.

**A ROW-ID PREFIX IS NOT UNIQUE IN THESE CENSUS FILES.** `| 151 |` matches two
lines in `jobs.md` -- the census row and a ledger row in a different table. The
banking script asserts EXACTLY ONE candidate carrying the state and refuses
otherwise. Relatedly, the four census files do NOT share a column layout
(network puts the state at index 3 with evidence at 4; messaging puts it at 3
with the evidence at 6), so the state cell is located BY CONTENT and never by
index -- an index would have silently rewritten the wrong cell in two files.

### 38.9 LINE-NUMBER CITATIONS IN THESE ROWS HAVE ROTTED

Several rows cite `server.py:3410` for `linkedin_job_detail`. It is at **4008**
at this HEAD, and the insights assignment the rows describe is at 4290. The
citations resolve to plausible wrong places, which is the failure mode this
repo already recorded for line numbers. The six insight fields were therefore
verified by **AST parse of the reader's return dict** -- seven keys, named --
rather than by grep, because a field-name grep returns ZERO for a dict that
passes through by reference and reads exactly like a dead field.

### 38.10 THE RATCHET CAUGHT THIS WAVE'S OWN PROBE, AND IT WAS RIGHT TWICE

CI went red on all three platforms after this wave merged, on the two-way
ratchet in `tests/test_probe_controls_are_never_decorative.py`:

    gained: _probe_unfired_job_detail_insights.py main() -> 'postings_with_premium_control'
    gained: _probe_unfired_job_detail_insights.py main() -> 'read_ok'

Both counters were computed, printed, and never branched on. The finding class
is real and DOCUMENTED AS NOT AUTOMATICALLY A DEFECT -- a verdict printed for a
human to evaluate is a legitimate thing for a probe to emit, and the baseline
file carries an optional `reason` field for exactly that. **Neither of these
qualified, and the baseline was never edited.**

**`read_ok` WAS A MISSING PRECONDITION.** Every J 121 / J 122 verdict is driven
by a token tally, and a tally over ZERO panels is zero for every token -- so a
run in which no posting returned an insights dict would fall into each `else`
and print **NOT DELIVERED**, a strong negative claim about LinkedIn derived
from nothing observed. The "zero matched" refusal this repository has been
burned by twice, wearing a verdict's clothes.

**`postings_with_premium_control` WAS A MECHANISM NAMED WITHOUT BEING
OBSERVED.** The ordinary J 121 reading blames Premium gating for the missing
percentile. That attribution is worth something only if the gated control was
actually SEEN; with zero sightings the percentile is absent AND unexplained --
a different and more alarming reading, pointing at a different repair. The
probe printed the gating sentence unconditionally.

**AND A THIRD DEFECT FELL OUT THAT NOBODY HAD FLAGGED: THE EXIT CODE MEANT
NOTHING.** `main()` returned 0 whatever it saw, including a run that read no
panels at all. Any caller checking the exit status was being told "clean" by a
run that settled nothing. Both conditions are now `return 1`, placed AFTER the
raw capture is written so a void run still leaves its evidence on disk.

#### THE REPAIR HAD TO SURVIVE THE DETECTOR'S SCOPE, AND THE FIRST TWO DID NOT

Worth recording because the failure mode is not obvious. The verdict logic was
extracted into a pure `judge_panels(read_ok, token_hits, premium_seen)` so its
branches could be tested without a browser -- and the detector **re-flagged
both counters**, because it works per function: inside `main()` the names were
now only arguments to a call nested in a `print(...)`, and a load that reaches
a sink call before a statement boundary is print-only. Extraction moved the
branching out of the detector's view without changing what the probe did.
An intermediate attempt (`for line in judge_panels(...): print(line)`) then
produced a THIRD finding on the loop variable `line`.

**The answer was not to argue with the detector but to give `main()` a real
statement-level use** -- the exit-code branches above, which were a genuine gap
rather than a token gesture -- and to stop creating the `line` binding by
joining instead of looping. The pure function keeps its own branches, all three
of which are now shown firing by
`tests/test_unfired_probe_verdicts.py` (23 tests, up from 13); two of those
were planted with `if False:` and both went red before being reverted.

#### THE GATING HOLE THIS EXPOSED, WHICH IS THE TRANSFERABLE PART

**A SCOPED GATE CANNOT SEE A BASELINE IT DOES NOT OWN.** `scripts/impact_gate.py`
ran green on the original commit and CI went red, because this check compares a
DETECTOR'S LIVE OUTPUT over the whole corpus against a COMMITTED BASELINE FILE
that the diff did not touch. The impact set is computed from what the change
can reach; a change that adds a new probe changes the detector's output without
touching any file the gate would select. That is the same shape as the
name-based coupling trap already recorded at 1.3: **scope a gate on the diff
alone and it waves through every check whose input is the corpus rather than
the file.** The corpus-wide guards must be run explicitly before a freeze, and
this was the second gain-direction baseline red to reach CI in one day.


---

## 41. THE REOPENER TRIGGERS: A WRITE-OFF THAT RESTS ON A FACT NOBODY RE-CHECKS, 2026-09-20

Full record: `_audit/2026-09-20-the-reopener-triggers.md`.

A write-off resting on a fact about the operator, his account or the world is
excluded WHILE THAT FACT HOLDS. With no stated reopener it reads exactly like a
permanent exclusion, and the census shrinks its own denominator by an amount
nobody ruled. The discipline already existed here and was applied to exactly
one queue -- `2026-09-05-decide-retire-rulings.md` s6 gives all twelve of its
retirements a concrete reopener AND names who can establish it. The other queue
was exempt, and the exemption was measurable: **15% still GAP with a reopener,
91% without.**

### 41.1 `scripts/check_contingent_writeoffs_carry_a_reopener.py` -- ADMITTED, SHOWN FAILING THREE WAYS

Fails the run if a write-off row is CONTINGENT (`WORLD-FACT` / `ACCOUNT-FACT` /
`PROCESS-FACT`, per the shipped classifier) and names no `REOPENER` in its
RESOLVED text. It imports `classify_writeoff_reasons` rather than reparsing.

**RESOLVED, NOT RAW, AND THAT IS LOAD-BEARING.** 127 write-off reason cells are
POINTERS and 21 rows carry no reason cell at all (`N 67`-`78`, `N 119`-`128`
ship four-column tables). A guard reading the raw cell would demand the
impossible of a fifth of the corpus.

**THE RED IS THREE REDS, AND EACH COVERS A BLIND SPOT OF THE OTHERS.** A verdict that
fires on an injected row proves nothing about whether the WALK would ever hand
it one -- that gap is exactly the shape of the decorative controls this repo
has been finding all day. So `--demonstrate-red` runs: (1) a synthetic row,
convicted, **plus the same row carrying a reopener, cleared** -- a rule that
convicts both is not discriminating, it is just failing; (2) an END-TO-END red
that copies the four census files to a temp dir, plants one row inside a live
table, repoints the walker and runs the shipped `build()` pipeline. It asserts
the walk FINDS the row, the guard FAILS, and the failure NAMES it; **(3) a cell
whose only reopener-shaped text is the sentence "reopens nothing", convicted --
see 41.4, the defect that made the first two insufficient.**

Four decorative holes closed and named in the docstring: per-slice liveness
(never a union assertion -- a union over a redundant corpus cannot detect a
lost source); SELF-RETIRING exemptions (the guard fails when a pinned row no
longer needs its pin); it prints what it did NOT check; and red 2 above.

### 41.2 `scripts/_check_cells_honours_escaped_pipe.py` -- ADMITTED, SHOWN FAILING

**THIS CLOSES SECTION 35's "NOT AN INSTRUMENT" ENTRY.** `cells()` split on `|`
without honouring the markdown escape. The control carries the pre-fix
implementation VERBATIM -- a control that describes a bug in prose cannot fail
when the bug returns -- and asserts the old code fails **exactly four of six**
specimens: the two carrying no escape must still pass, or the repair's subject
would be the parse in general rather than the escape.

Corpus half: old vs new over every line of five census files. **5 lines carry
an escaped pipe, 5 lines differ, and the sets are equal** -- the repair does its
job and nothing else. `J 103`: 795 chars read of the 1320 it holds.

**AN EMPTY DISAGREEMENT SET IS A LOUD EVENT.** If the corpus stops carrying an
escaped pipe the corpus half exercises nothing, so it says so and returns
non-zero rather than printing ok over a vacuum.

**NO REGEX, DELIBERATELY.** The standard lookbehind for "a backslash not
preceded by a backslash" is wrong at a doubled backslash; a left-to-right scan
has no such case to get wrong.

**AND IT MOVED NOTHING BUT THE TEXT**, which section 35 required of any
notation change over these files: census counts identical before and after, and
`classify_writeoff_reasons.py --tsv` byte-identical on all six verdict columns
for all 310 rows.

### 41.3 THE LAWS THIS WAVE ADDS

**A REOPENER BELONGS WHERE THE CONTINGENT FACT IS ASSERTED, NOT ON EVERY ROW
THAT INHERITS IT.** 16 of the 37 repaired rows resolve through a pointer into a
shared ruling and 10 have no cell to write in. Copying a clause onto 37 cells
is hand-maintenance by another name -- the classifier's own design section
rejected the in-cell tag because a sibling rewriting a reason leaves the tag
behind, and a WRONG tag that travels with a row is worse than none. **The cost
is that a backreference resolves BY POSITION and can silently re-point, which
is the argument for a GUARD rather than a one-time repair.**

**A WORLD-FACT SITTING BESIDE A RULING IS COLOUR, NOT THE LOAD-BEARING REASON
-- AND A REOPENER WRITTEN ON THE COLOUR IS A TRIGGER THAT CAN NEVER FIRE.**
Five rows are this shape. `N 10` asserts *"LinkedIn DOES offer this"*, which is
the live-LOOKING half and reopens nothing: it is already true and the row is
excluded anyway by `R5`, which is ours and is the half that can actually move.
`P D13`/`D14`: a Help article resolving supplies field names and does not touch
the `/edit/` ruling. Those cells now say so explicitly, because **a reader who
takes the contingent-looking clause for the trigger has it exactly backwards.**

**A TRIGGER THAT EXISTS IN CODE AND IS NOT NAMED IN THE CELL IS INVISIBLE.**
`N 118`'s reopener had been shipping since 2026-09-04 --
`dom.read_profile_detail_entries` re-takes the reading on every call. It lacked
the word `REOPENER`, so no sweep could see it and the row read as permanently
closed. Zero new code, one clause.

**A MEASUREMENT IS NOT A RULING, AND THE CENSUS HELD ONE FACT UNDER TWO STATE
WORDS.** `J 127`, `M M4` and `N 157` assert that the InMail balance is not
rendered; `J 127` read MEASURED-ABSENT and the other two read EXCLUDED-RULED.
`M M4` and `N 157` are now MEASURED-ABSENT. Three supports, none of them this
wave's: `9a140a3` files `M 4` as WORLD-FACT in the table built to draw that
line; `network.md` s2's definition fits unstretched; and **`readonly.py` ADMITS
`/premium/my-premium/` -- a row whose page we are allowed to open, and did
open, cannot be written off as a refusal.** `2026-09-20-the-first-firing.md`
s4d named the defect, declined it on timing and wrote *"the owner of the state
vocabulary can rule it in one line"*; this is that line. GAP untouched, 704
stated rows untouched.

**AND THE HANDED-DOWN NUMBER WAS RIGHT ABOUT THE WRONG POPULATION.** The brief
said ~40. Over all write-off states it is exactly 40; over `EXCLUDED-RULED` +
`XR` it is **37**. The other three sit in `COVERED-CANNOT-DELIVER` and
`MEASURED-ABSENT`. Re-deriving cost one run of a shipped instrument.

### 41.4 THE GUARD WAS GREEN ON A CELL THAT SAID THE OPPOSITE, AND ONLY A MUTATION FOUND IT

**The first version of 41.1 could not fail in the exact case it exists for.**
It reused `classify_writeoff_reasons.REOPENER`, which is
`REOPEN(?:ER|S)\b` CASE-INSENSITIVE. That is right for its own job -- reporting,
where over-reach is free -- and wrong for a gate, because it matches the
ordinary verb.

Found by MUTATION, never by re-reading: stripping the real `REOPENER:` clause
out of `P D13` and `P D14` left the guard **green**, because both cells also
contain the sentence *"the Help-article half REOPENS NOTHING"*. **A cell could
state in prose that nothing reopens it and thereby satisfy a check whose entire
subject is whether something does.** The sentences were written by this wave, in
the same pass, for a good reason (see 41.3) -- which is the uncomfortable part:
the guard and the text that defeated it came from one author on one afternoon.

**THE DISCRIMINATOR IS CASE, AND IT WAS MEASURED BEFORE IT WAS ADOPTED.** The
house marker is always SHOUTED (`REOPENER:`, `REOPENER, NAMED:`, `REOPENER a
parser over either capture`); the ordinary verb is not. Over the whole corpus
exactly **five** contingent rows pass the loose regex with no shouted marker,
and all five are the `D13`/`D14` family that prompted this -- so tightening to
`REOPENER\b` convicts the mutation and **moves nothing else**.

**NOT NARROWED FURTHER, DELIBERATELY.** `REOPENER: none plausible` and
`REOPENER: nothing that keeps the shape` must keep passing -- an argued "this is
genuinely permanent" is a real answer to the question, and three of
`decide-retire-rulings.md` s6's twelve are written that way. **The defect is an
UNMARKED sentence, never a negative verdict somebody defended.**

It is now RED 3 of the guard's `--demonstrate-red`, asserting both halves: that
the loose regex DOES match the negative sentence (or the control has stopped
exercising the defect) and that the shouted marker does NOT.

**THE LAW: A GATE MAY NOT BORROW A REPORTER'S PREDICATE.** The same regex is
correct in a report and decorative in a guard, because over-matching costs a
reporter nothing and costs a gate everything. Reuse the instrument, re-derive
the threshold.

### 41.5 A GUARD NOBODY RUNS HAS ALREADY STOPPED WORKING

`tests/test_contingent_writeoffs_carry_a_reopener.py` wraps 41.1 so CI runs it,
following `test_pointer_graph_guard.py`. Two tests, and **the second is the one
that matters**: a green property test is ambiguous between "the census is
clean" and "the guard was broken into something that cannot speak" -- an import
returning nothing, a walk finding no rows, a predicate inverted. So the second
test re-runs `--demonstrate-red` and asserts each red's marker string
individually, because a demonstration that silently skipped its expensive half
would still exit 0.

### 41.6 PROSE WRITTEN INTO A CLASSIFIED CORPUS IS DATA, NOT COMMENTARY

**The pointer-graph guard convicted this wave, on four words.** A reopener
added to `P D14` contained *"each on his own ruling"*; `his own` matches the
shipped `AF:his-thing` signal, so `D14`'s verdict moved to include
`ACCOUNT-FACT` -- and `D15`-`D17`, which resolve to `D14` by backreference,
were suddenly resting on an argument different from the one they were pinned
against. `P D14` is an `/edit/` family row and nothing about it is a fact about
the account.

**THE GUARD OFFERS `--pin` AS THE REMEDY AND TAKING IT WOULD HAVE BEEN WRONG.**
Re-pinning bakes the new verdict in; here the new verdict was a false
`ACCOUNT-FACT`, and it would have propagated to three inherited rows. **A
re-pin makes the guard agree with whatever you just did, so the question a red
pin asks is "did you mean this", never "make this go away."** Reworded; the
verdict returned and the pins held untouched.

**SO EVERY KIND CHANGE A CENSUS EDIT CAUSES GETS DIFFED, THE WAY A PARSER
CHANGE DOES.** These cells are INPUT to a running classifier with 12 pinned
adjudications and 69 pinned pointers hanging off them. This pass moved three
verdicts, kept two deliberately (`M M4` gains `ACCOUNT-FACT` and thereby AGREES
with its twin `J 127`; `N 10` fires `operator-must-act`, the same phrasing the
`CONTACT-IMPORT` reopener uses) and reworded one.

**AND A `+-2` LINE WINDOW OVER A MARKDOWN TABLE IS A `+-2` CAPABILITY WINDOW.**
The correction-findability scan flagged `M M5`, which no wave touched: it sits
one line under `M M4`, whose cell now opens `STATE CORRECTED`. Every table row
is one line, so the heuristic's reach is two neighbouring capabilities. That is
a real cost of the window on this corpus, paid in a triage entry exactly as its
own comment says it should be.

## 43. A BLOCKER CELL THAT ASSERTS WHAT THE BOUNDARY DOES NOT CATCH (write-partition, 2026-09-20)

**THE INSTRUMENT.** `scripts/check_gap_rows_on_refused_addresses.py`, wired by
`tests/test_gap_rows_on_refused_addresses.py`. It walks every capability row in
the four census slices, pulls each BACKTICKED LinkedIn path out of the reason
cell, and puts it through the SHIPPED read gate, `readonly.assert_read_url`. A
GAP row whose address the gate refuses **on a forbidden substring** is reported,
because that is this census's own named bar for EXCLUDED-RULED -- the `N 38`
cell says so in as many words: *"A forbidden-substring entry is this census's
own named bar for EXCLUDED-RULED."*

**SHOWN FAILING ON REAL DATA, NOT ON A FIXTURE.** Pointed at the census as it
stood at `c0cab56` it convicts **13 distinct GAP rows**. Eight of them are rows
this wave then moved -- `P B4`, `P C2`, `P N12`, `P O5`, `N A2`, `N A7`, `N A8`,
`N A15` -- and five were already outside the wave's scope. After the wave it
reports **5** and passes against its pin. Receipt `_state/preedit-receipt.txt`;
the wave is `_audit/2026-09-20-the-write-partition.md`.

**WHAT IT FOUND, WHICH IS WORTH MORE THAN THE ROWS.** Four cells in the 101
write-direction GAP rows assert a NEGATIVE about the boundary -- *"no forbidden
substring catches it"*, *"caught by no substring"*, *"named nowhere in this
repo"*, and a section header's *"Nothing else in this repo names it either"* --
and **every one of those claims is false**. Two of the three addresses are
NAMED VERBATIM in the boundary's own comment as the members that motivated the
entry that refuses them:

```
* A SECOND SPELLING. ``/public-profile/settings`` has no trailing
  slash, so ``"/settings/"`` ... does not match it.
```

```
THE VERB THAT WAS NEVER ON THIS LIST. ... ``/badges/profile/create``
is the member that exposed it ...
```

The cause is datable and is not carelessness: those ten entries went into
`readonly._FORBIDDEN_URL_SUBSTRINGS` on **2026-09-03**, the day after
`profile.md` was written, and nothing re-reads a census cell against a boundary
edit. **A blocker that asserts what a gate does NOT catch is a measurement with
a timestamp, and this corpus had no instrument that re-takes one.**

**THE TRAP IT WAS DELIBERATELY BUILT AROUND -- THE SAME ONE THE REOPENER GUARD
PAID FOR (section 41).** The obvious implementation matches the NEGATIVE CLAIM
("no forbidden substring", "not on the allowlist") and convicts the cell that
carries it. That is wrong here in the exact way section 41's first version was
wrong: `N 38` and `N 44` QUOTE their own superseded negative claim and then
correct it in the next sentence, so a matcher aimed at the claim convicts the
two rows that already did the right thing and clears every row that never
noticed. **So this check never reads a claim. It reads the ADDRESS and asks the
gate.** Same discipline one level up: it ignores an allowlist-only refusal
entirely, because `network.md` section 2 says allowlist silence is not a reason.

**FOUR HOLES CLOSED, EACH NAMED IN THE SCRIPT.** (1) an empty walk is loud PER
SLICE, never over the union -- a union assertion over a redundant corpus cannot
detect a lost source; (2) **a gate mutated into a no-op reads exactly like a
clean census**, so the run asserts the shipped gate refused something and prints
its verdict tally (this run: 87 refused-on-substring, 38 refused-by-allowlist,
53 admitted); (3) it prints what it did NOT check, including the 55
EXCLUDED-RULED rows already past the bar -- which are the evidence the bar is
real practice rather than this file's invention; (4) `--demonstrate-red` plants
a GAP row on a REFUSED address **and a second on an ADMITTED one**, proving the
rule can clear as well as convict. A rule that convicts everything is not
discriminating, it is failing.

**IT SHIPS AS A PINNED REPORTER, NOT A GATE, AND THE REASON IS IN THE FILE.**
Five GAP rows still sit on a refused address and every one is outside the wave
that wrote this -- two in the messaging slice, two READ-direction, one a
menu-contents row. Hard-gating would mean ruling on rows nobody scoped, so
`--expect-gap 5` fails on a move in EITHER direction: a new offender AND a
silent fix are both loud.

**AND THE UNIT COST A WRONG PIN BEFORE IT WAS WRITTEN DOWN.** The first reading
said EIGHT, which was (row, address) PAIRS -- `P D25` alone carries three. The
shipped count is DISTINCT ROWS. A count whose unit is unstated is a count that
will be compared against a different one.

### 43.1 -- THE ACCOUNT-FACT NEEDLE SET IS A CLOSED VERB LIST, AND THE PROBE THAT SIZES IT

`_state/probe_accountfact_verbs.py`, DISPOSABLE but recorded, because the
mechanism will outlive the probe. `classify_writeoff_reasons` decides
ACCOUNT-FACT from `he (has|had|holds|owns|never|wants)`. A write-off stating a
fact about the account with ANY OTHER VERB is called non-contingent and leaves
the reopener guard's scope with nothing said. Twelve of this wave's fourteen
moves were filed non-contingent, so the tightness of that list is load-bearing
for the freeze rather than a curiosity.

**MEASURED, THEN DEFLATED BEFORE BEING REPORTED, WHICH IS THE POINT.** 17 of
257 non-contingent write-offs say `he <verb>` with a verb the set misses, 16
carrying no reopener. **Then: 14 of the 17 are the verb `chooses`, and all
fourteen are R4's rows inheriting R4's own sentence** -- *"Whether HE chooses to
open a profile is his own affair"* -- which is a clause of OUR prohibition, not
a fact about the account. `N 15` is R8's *"a reply in his name that he did not
read"*, same shape. `N 38` is a US-BOUNDARY row, correctly non-contingent.

**ONE REAL INSTANCE REMAINS AND IT IS ALREADY PROTECTED.** `P L5` states *"he
clears the >150-follower gate at 275"* -- a numeric account fact, and a follower
count is precisely a thing that changes -- and is non-contingent because the
verb is `clears`. The same cell's *"LinkedIn says outright that no native path
exists"* is missed too: the `linkedin-says` needle knows `does not / draws no /
offers / no longer / cannot / makes / retired / redesigns`, not `says`. The row
carries a reopener anyway. **So: mechanism real, live casualties ZERO, and this
wave's own fourteen all clean** -- the probe reports `clean` for all fourteen
AND confirms the walk found 14 of 14, so its green is not a walk that found
nothing. Registered without a fix because widening either needle set is a
boundary change to a classifier 324 rows depend on, and it needs its own
measured casualty list first.

### 43.2 -- DISPOSABLE, DECLARED

`_state/preflight_reasons.py` + `_state/draft_reasons.py` (classify a DRAFT
reason cell through the shipped classifier and the guard's strict marker BEFORE
it is written into a tracked file -- it is why nothing bounced), plus
`_state/probe_code_authority.py`, `_state/probe_code_detail.py`,
`_state/extract_write_gap.py`, `_state/crossref_boundary.py`,
`_state/classify_stayed_gap.py`, `_state/probe_no_tool_leak.py`,
`_state/probe_stale_premises.py`, `_state/probe_gap_on_refused.py`,
`_state/run_on_preedit.py`, `_state/performable_coverage.py`.

**The pre-flight is the one a future wave should rebuild rather than reinvent**:
every edit that adds an EXCLUDED-RULED row is a guess about what
`classify_writeoff_reasons` will call it, and that guess is computable from the
text before anything is written. Fourteen drafts, zero bounces, and it is what
caught `N A7`/`N A8` coming back ACCOUNT-FACT on the word "Premium" -- which was
then answered with a two-clause reopener rather than by rewording the cell to
dodge the classifier.

---

---

## 42. THE SEARCH SHAPER'S NAME-FREEDOM PROOF, AND THE LEAK THAT WAS IN THE EXCEPTION (search-admission-close, 2026-09-20)

`tests/test_the_search_shaper_emits_no_name.py`, driven red by
`scripts/_check_the_shaper_leak_guard_can_fail.py`.

**WHAT IT CHECKS.** That no string from a search-results page can cross
`search_results.read_results` / `read_filters` into a caller. It plants a
name and a slug in every position a document value can occupy, drives the
REAL reader functions, and walks BOTH the return value and any raised
exception with `tests/leakwalk.walk`.

**SHOWN FAILING, ON THE CODE THAT SHIPPED.** The plant is not an invented
mutation: `scripts/_check_the_shaper_leak_guard_can_fail.py` points
`search_results._as_int` back at `int`, which is what both readers used until
this entry was written, and 3 of 3 assertions go red and green again on
removal, in one process, printed side by side. **A control whose defect is the
real previous state needs no argument that it is representative.**

### THE DEFECT IT FOUND, WHICH WAS LIVE

    ValueError: invalid literal for int() with base 10: '<a label from the page>'

**`int()` PUTS THE VALUE IT REFUSED VERBATIM INTO ITS OWN EXCEPTION.** Three
payloads reached it -- a string inside `counts`, a string in the `anchors`
scalar, and the first again through `read_filters`. The exception leaves the
reader, `server._error` catches it, and `config.scrub` renders it -- and scrub
substitutes THIS SERVER'S OWN PATHS and nothing else, because **a name has no
shape to scrub**, which `tests/test_no_committed_identity.py` states in its own
first line. So the label arrived at the caller intact, on the one surface whose
every row is a third party.

> **AN INTEGER-ONLY RETURN VALUE DOES NOT MAKE A FUNCTION INTEGER-ONLY,
> BECAUSE AN EXCEPTION IS NOT A RETURN VALUE.**

The module docstring claimed "no string from the document, by construction",
and the claim was true of every path anybody had looked at. `leakwalk` had
already written this lesson down for CREDENTIALS -- *"a credential in a log
record, in an exception's `args` ... is invisible to it"* -- and **nobody had
applied it to IDENTIFIERS.** The walker was reused; only the aim was new.

### THE THREE THINGS THAT MADE THE PROOF POSSIBLE WITHOUT A CAPTURE

There is no capture of a `/search/` page in this repository and no browser was
available. That turned out not to matter, and the reasoning generalises:

1. **NAME-FREEDOM IS INPUT-INDEPENDENT WHERE THE RETURN IS BUILT FROM
   ACCUMULATORS.** The page script returns integer counters and the Python
   reader rebuilds a fixed set of integer fields. The set of strings that can
   cross is empty for EVERY input, so **a hostile payload is a strictly
   stronger probe than any capture** -- it supplies values no real page would
   produce. A capture exercises one input; the adversarial payload exercises
   the shape of all of them.
2. **A LEAK TEST MUST WALK THE ERROR CHANNEL**, or it measures the half that
   was already safe.
3. **THE MARKER MUST BE LONG AND SELF-EVIDENTLY INVENTED.** Both plants carry
   `example`, which is in `SYNTHETIC_SLUG_TOKENS`, so the identity gate passes
   them on sight rather than on a declaration -- a guard is not exempt from
   what it guards.

### AND THE REPAIR HAS A SHAPE WORTH COPYING

`_as_int` never raises and never quotes its input; the only things it can
return are an integer it was given and `None`. A refused value is
**SUBSTITUTED, NEVER DROPPED** -- `counts` is positional and index 0 is
`person_result`, so dropping one entry renames a page of people into a page of
companies, which is the rename `term_for` already refuses to commit by
clamping. The substitution is **counted** into `values_refused`, so the anomaly
is a loud integer rather than a silent shift.

### FILED WITH A MEASUREMENT, NOT FIXED

`anchors.read_anchors` carries the identical coercion and **leaks**, measured
with the same plant the same day. `collections_page.read_collections` does not.
Not repaired here: `anchors.py` is an already-admitted surface with consumers
in `company_page.py` and `server.py`, and repairing it would widen an
admission commit's blast radius past the surface it was sent to close. The
repair is the three helpers above, copied.

### THE ADJACENT GUARD THAT CAUGHT ITS OWN AUTHOR, AND WAS NOT NARROWED

`test_the_module_admits_nothing` greps the shaper's source for `ALLOW`,
`ADMIT`, `readonly.py`, `PERMITTED_`. It went red on this wave's own COMMENT,
which named the allowlist constant in prose -- the register's standing
observation that prose about a mechanism is indistinguishable from the
mechanism to a matcher reading shape, arriving for the Nth time, this time as a
FALSE POSITIVE rather than a quiet false negative. **Repaired by rewording the
comment, not by loosening the token list.** A guard that is narrowed the first
time it inconveniences its author is not a guard -- and its docstring now
records that the admission has landed and that its job is the durable one:
permission to open an address lives in the navigation boundary and nowhere
else.

### 42a. THE DETECTOR WAS A BARE SUBSTRING HUNT AND ITS OWN CONTROL CONVICTED IT

Added the same day, by the control rather than by review.

The tool-level assertions needed a control: a payload that DOES publish the
landed url, which the detector must complain about. The fake browser lands on
the address a browser really lands on -- and there the planted name is
**percent-encoded**:

    hunted:    Exampleperson Markersurname
    published: ...?keywords=Exampleperson%20Markersurname

**The detector reported that payload CLEAN.** Every no-leak assertion in the
file was, at that moment, hunting a spelling this surface does not use --
because the surface that matters here is a QUERY STRING, and a query string is
where spaces stop being spaces.

This is `leakwalk.url_spellings`'s own recorded scar arriving one surface over.
Its docstring: *a committed fixture leaked a real job title while its check
reported "69/69 forbidden strings absent", because the forbidden list held the
SPACED spelling and the apply link spelled it with hyphens.* The helper
existed; this file had not called it.

> **A LIST OF LITERALS ONLY CATCHES THE SPELLING SOMEBODY TYPED**, and the
> author of a leak test types the spelling they are thinking of, which is the
> one the code they are testing does not use.

Repaired by generating the hunted set from `url_spellings` -- 2 literals became
9 spellings -- and NOT by adding `%20` to a hand-written list, which would have
fixed this instance and left the next encoding to be discovered the same way.

**THE PRODUCTION CODE WAS NEVER WRONG HERE.** The tool publishes a boolean and
not the landed url, so nothing leaked. What was wrong was the instrument that
certified it, which would have gone on certifying it after a future edit made
it false. **A green from a detector that cannot see the encoding in use is the
same green it gives when there is nothing to find**, and that is the entire
reason this register requires a shown-failing control before an entry.

### 42b. THE PLATFORM'S OWN SPELLINGS, BORROWED FROM CAPTURES OF OTHER PAGES

`test_the_pattern_admits_the_spellings_LINKEDIN_ITSELF_EMITS` in
`tests/test_the_search_results_address_is_refused_before_admission.py`.

**THE MOVE WORTH REUSING: when a surface has never been captured, check
whether another surface's capture LINKS to it.** No `/search/` page has ever
been opened by this server, so there was no evidence about the address beyond
what this repository had written down about itself -- and a pattern validated
only against addresses this repository invented is a pattern validated against
its own assumptions. But LinkedIn links TO the people search from pages that
WERE captured: the profile-views analytics page draws a "search for who viewed
you" call to action, and a job-detail capture carries a canned search. **Seven
distinct people-search URLs that the PLATFORM wrote were already sitting in
tracked fixtures**, and nobody had looked.

    distinct LinkedIn-authored people-search hrefs   7
    admitted by the shipped pattern                  7 of 7

SHOWN FAILING, two plants, in one process:

    shipped pattern                GREEN
    plant: pattern with NO query   red -- refuses an address LinkedIn emits
    plant: admission removed       red
    restored                       GREEN

**AND IT CHANGED A DESIGN ANSWER RATHER THAN CONFIRMING ONE.** The candidate
list carried a "structured query" spelling that constrains what may follow the
`?`, described in its own pre-admission audit as the narrowest option at the
cost of being a new shape. This check says the open-query clause is
LOAD-BEARING: a pattern admitting only the bare address refuses every spelling
the platform actually produces. The trade was never "narrow versus
house-style"; it was "narrow versus matching reality", and that is only
visible once something real is in the corpus.

**THE VACUITY GUARD IS PART OF THE INSTRUMENT.** It asserts the href set is
non-empty before it asserts anything about the verdicts, because the fixtures
could move or be renamed and a check that found zero addresses would go green
having measured nothing -- and this one is the ONLY real-platform evidence the
admission has, so its silent failure would be the expensive one.

**IT IS SCOPED HONESTLY.** It is evidence about the ADDRESS and says nothing
about the PAGE. The shaper's fit to LinkedIn's rendered dialect stays
unmeasured until a browser slot, and the tool's payload says so in its own
`not_claimed` field.

### 42c. A REFUSED ADDRESS IS LOAD-BEARING FURNITURE IN OTHER WAVES' GUARDS

Not an instrument. A finding about what ADMITTING one costs, measured because
the full suite was run and would have been invisible otherwise.

`/search/results/people/` was the densest third-party surface this server
refused, which made it the natural thing to point at when writing *"my pattern
did not leak into the neighbourhood."* **Three boundary tests belonging to
three unrelated surfaces had each done exactly that:**

    tests/test_premium_four_boundary.py        test_the_neighbours_stay_refused
    tests/test_search_appearances.py           test_the_neighbours_of_that_address_are_still_refused
    tests/test_analytics_creator_boundary.py   test_the_address_this_reading_informs_is_still_refused

Admitting it broke all three at once, in files whose subject has nothing to do
with search and which name no symbol in the diff.

> **ADMITTING AN ADDRESS DOES NOT ONLY CHANGE THE BOUNDARY. IT FALSIFIES EVERY
> SENTENCE ELSEWHERE THAT USED THAT ADDRESS AS AN EXAMPLE OF A REFUSAL** --
> and those sentences are, by construction, in the guards of waves that had no
> reason to watch yours.

**THE REPAIR RULE, AND IT IS THE TRANSFERABLE PART.** In none of the three was
the property worth guarding *"that one url is red"*; it was *"THIS admission
does not reach that family."* So none was deleted and none was weakened: each
canary was replaced by two spellings still refused -- a people-search SUB-PATH
and a sibling vertical -- which leaves all three **strictly stronger**, because
a sub-path is the spelling that would address one PERSON rather than the page
listing them, and the admitted pattern takes no sub-path.

**ASK WHAT A GUARD IS FOR BEFORE EDITING IT, because a canary and the property
it stands for are not the same claim, and only the canary expired.**

One of the three needed more than a substitution. `test_search_appearances`'s
case existed because that reading was commissioned to INFORM a ruling on people
search -- so admitting the page under consideration would have been using one
load of it as the evidence that authorises it. That bootstrap is still
forbidden and is NOT what happened, and the repair had to say so in the
docstring rather than quietly swap a url: the distinction between "this
address is refused" and "this address was not opened by THIS argument" is the
entire reason the case was written, and a swap that lost it would have
retired a real guard while appearing to keep it.

---

---

## 39. THE MESSAGING-GAP WAVE: reading a capture is an instrument, and one of the ones it imported was blind, 2026-09-20

Wave `messaging-and-content`, from master `e6b11e5`. Six instruments, every
one shown failing. **No browser was opened and no page was loaded** -- every
measurement here was taken offline, against committed files and against
captures a sibling wave had already paid for.

**THE ENTRY THAT MATTERS MOST IS 39.3: an instrument shipped yesterday could
not see the control its own surface draws eleven times, and only running it
over a capture found that out.**

---

### 39.1 `linkedin_server/item_addresses.py` + `tests/test_item_addresses.py`

Classifies LinkedIn item addresses out of a page's hrefs and publishes counts;
whole anchored `urn:li:<letters>:<digits>` matches leave only on an explicit
opt-in.

**FIVE PLANTED MUTATIONS, ALL RED after the suite was repaired. The fourth is
the reason this entry exists.**

| mutation | first round | after |
|---|---|---|
| ambiguity resolved by check order instead of refused | RED | RED |
| `tally` always discloses the urns | RED | RED |
| `distinct_by_kind` counts hrefs instead of urns | RED | RED |
| **`_is_urn` widened from `startswith` to a containment test** | **GREEN** | RED |
| an unreadable element dropped instead of counted | RED | RED |

**THE FOURTH SURVIVED, AND TELLING A WEAK MUTATION FROM A HOLE TOOK A SECOND
ROUND.** Replacing the anchor check with `in` leaves almost every input
unchanged, because the slice that follows still cuts at offset 7 and then
fails the digit test. The two implementations differ only where the prefix
sits at offset 3 so that the mis-aligned slice happens to parse -- and there
the containment version ACCEPTS the string and publishes three leading
characters along with the urn:

    _is_urn("abcurn:li:123")     original False     mutated True

"Only a WHOLE anchored match may leave" was stated in three docstrings and
asserted nowhere. **A mutation the suite survives is either weak or a hole,
and the only way to know is to construct the separating input.** It is now a
parametrised case with the reasoning beside it.

**A SECOND DEFECT, IN THE CHECK RATHER THAN THE CODE.** The disclosure
property was first written as *no four-character substring of any input
appears in the output*. It went red on `link` -- a fragment of the module's
own word `permalink`, and also of `linkedin.com`. **A check whose failures are
ordinary English gets its threshold raised until it certifies nothing.**
Replaced with the closed-alphabet property `menus.py` carries: every published
string must be a word the module declares. A closed alphabet has no threshold
to raise.

**A THIRD DEFECT, IN A COUNT, FOUND BY RUNNING THE THING RATHER THAN READING
IT.** The field was `distinct_items` and the docstring said *distinct items 2*.
The probe returned 4: LinkedIn draws TWO urn families for the same content
(`urn:li:share:` on permalinks, `urn:li:activity:` on analytics addresses) and
their digit runs do not match -- overlap 0 over four 19-digit runs. Four urns
are consistent with two posts drawn twice and with four posts, and nothing in
the reading separates them. Renamed `distinct_urns`; a test asserts the module
publishes no field called `items` at all. **This is `newsletters.py`'s ten
anchors / five newsletters, one surface over.**

### 39.2 `scripts/_probe_item_addresses_in_capture.py`

Re-derives 39.1's figures from any capture of `/analytics/creator/content/`.
Opens nothing. `include_identifiers` is hard-wired False and **there is no
flag to turn it on**; only counts and the urn TYPE words (letters, no digits)
are printed.

**SHOWN FAILING:** `--self-test` plants four hrefs, one per refusal branch,
and requires each to land on its own reason -- plus a positive control,
because four refusals prove nothing if nothing can be recognised. It refuses
to report a reading at all when it parses zero anchors, so a parse failure
cannot be read as a page with no item addresses on it.

**THE EVIDENCE CHAIN, which is the point of it being a script.** The capture
is gitignored and always will be. `tests/fixtures/synthetic/creator_content_addresses.html`
reproduces the capture's figures exactly -- 27 anchors, 4 permalink hrefs over
2 urns, 2 post-summary hrefs over 2 urns, 21 no-marker refusals -- and
`test_the_fixture_reproduces_the_captured_figures` requires the two to agree.
A second test requires the fixture NOT to be trivially clean: 21 refusals over
21 copies of one anchor would pass the count and exercise one code path.

### 39.3 `scripts/_probe_labels_in_capture.py` -- AND THE BLIND SPOT IT FOUND IN `menus.py`

Classifies a capture's accessible names with the SHIPPED classifier rather
than a second copy of it. Its first run, over a capture of `/messaging/`:

    aria-labels parsed   42      matched   1      buttons  50

**One.** Eleven of those 42 nodes carry the accessible name
`Star conversation`, and `menus.VOCABULARY` holds a `star` term.

**THE CLASSIFIER WAS RIGHT AND THE VOCABULARY WAS SHORT, AND THE DIFFERENCE
IS THE FINDING.** `star` is a ONE-WORD term, and section 1.1 of
`_audit/2026-09-19-messaging-menu-enumeration.md` requires a one-word term to
match the WHOLE label -- the rule `classify("Star Anise") -> star` bought. The
rule is correct. Nobody had added the two-word form LinkedIn actually draws.

Same run over `/messaging/compose/`: 40 labels, **two** `input[type=file]`
nodes, `attach` matched **one**. `Attach a file ...` was in the list;
`Attach an image ...` was not.

    before   messaging  matched  1      compose  attach 1 of 2 file inputs
    after    messaging  matched 12      compose  attach 2 of 2

**THE METHOD, AND IT GENERALISES.** A closed vocabulary is a safety property
and a coverage liability at the same time, and the two failure modes look
nothing alike from the inside: a WRONG match is caught by the module's own
alphabet tests, and a MISSING match is caught by nothing at all -- it reads as
a surface with no controls on it. **The only instrument that finds a missing
phrase is the vocabulary run over a real corpus with its denominator
printed.** `matched 1 of 42` is a question; `matched 1` alone is a sentence
nobody re-reads.

**SHOWN FAILING, BOTH DIRECTIONS.** Removing either phrase turns
`tests/test_labels_in_capture.py` red. And the widening's BOUND is asserted,
because a vocabulary that grows is a vocabulary that can start swallowing
names: `Star Anise` must stay unmatched, and four name-shaped labels whose
first token is a vocabulary term (`Star Gazer`, `Attach Anderson`, ...) must
match nothing. Both added phrases are multi-word, which is what makes them
safe under the module's own rule -- and **only the OBSERVED direction was
added**: no `unstar conversation` was invented, because nobody has seen one.

A further test asserts the probe prints no accessible name at all, on a corpus
containing a name-shaped label. On `/messaging/` a label IS a person's name by
LinkedIn's own design, so that is the property that makes the probe safe to
run rather than a nicety.

### 39.4 `scripts/triage_messaging_gap_rows.py` + `tests/test_triage_instrument.py`

Splits a census slice's GAP rows by direction and by blocker. It imports
`count_census_states`, `enumerate_gap_rows` and
`reader_closable_blockers.direction_of` and reimplements none of them.

**IT REFUSES TO PRINT A TALLY UNLESS THREE CONTROLS PASS**, and each is shown
failing:

| control | shown failing by |
|---|---|
| the shipped counter agrees with the enumeration | `_control_count` handed a total wrong by one -- must name both numbers |
| every enumerated row joins to a blocker | `unjoined_rows` over a map with one, then three, holes punched in it -- must name every hole, not the first |
| the direction reader is alive | inherited `reader_closable_blockers.control_negative`, four planted cases |

**WHY THE COVERAGE CONTROL WAS EXTRACTED INTO A FUNCTION.** It began inline in
`main()`, where it could only ever run over the real, complete blocker map --
a check that has never been observed to fail. Pulling it out cost three lines
and made it provable.

### 39.5 `tests/test_c43_rests_on_the_feed_content_ruling.py`

The second instance of the law `tests/test_a_retired_row_rests_on_a_live_assertion.py`
states: *a ruling not attached to the row it decides gets re-derived.*

**THAT FILE COULD NOT HOLD THE ROW**, and the reason is worth recording rather
than working around: its own invariant is that every entry names a parameter
in `FORBIDDEN_PARAMETER_NAMES`. Census row `C43` is retired on a different
shipped assertion -- `feed._PERMITTED_PARAMETER_NAMES`, the IN half of the
FEED-CONTENT-READ-RULING. A seventh entry would have broken the invariant that
makes the original file readable. **A second file is the right shape when a
binding rests on a second assertion; widening the first would have made both
weaker.**

**SHOWN FAILING, THREE WAYS, each against a COPY of the census so no contended
file was edited:**

    CONTROL  the real tree, unmutated                  reds 0
    1        C43's state flipped back to GAP           reds 1   names the row and its state
    2        the C43 row deleted outright              reds 1   names it MISSING, not absent
    3        `text` added to feed._PERMITTED_...        reds 1   names the assertion

Mutation 2 is the one that is easy to omit and the one that matters: a guard
that passes over an absent row is the `PASS: 0 hits across 0 blobs` shape with
a census table instead of a blob list.

### 39.6 `tests/test_the_census_prose_matches_the_boundary.py` -- A CENSUS SECTION THAT WAS STALE IN EVERY CLAIM

`_audit/_census/messaging-and-content.md` section 4 is the section that
explains why most of that slice is a GAP. Measured against the shipped
`readonly` module on 2026-09-20:

    the allowlist is 22 patterns            ->  41
    nothing reaches Groups/Events/
      newsletters/creator analytics         ->  all four reachable
    set_input_files is unsanctioned         ->  entry 7 of 7, since 2026-09-04
    no document has discussed it            ->  8 documents under _audit/

**Ten GAP rows carried the third of those as their stated reason.** The
section was written 2026-09-03 and never re-run, while the same FILE took
eighteen further commits on 2026-09-19 that edited other sections. Nothing
went red, because prose is asserted by nothing.

**THE REPAIR IS NOT A CORRECTED NUMBER.** A new count rots exactly as fast, and
`readonly.py` says so about itself: *"a count in prose beside a list it cannot
read goes stale in silence, and knowing that does not stop you writing one."*
So this guard makes the DOCUMENT the subject: it PARSES the claim out of the
census table and compares it with `len(readonly._ALLOWED_URL_PATTERNS)`, and
it is the census that fails.

**THE THREE CONTROLS, because a check over prose is the easiest kind to make
vacuous:**

1. **Readability.** The section heading and the claim row must both be FOUND.
   Rename the section or reformat the table and this fails loudly instead of
   checking zero claims.
2. **The boundary is not mute.** `is_read_url` is shown REFUSING
   (`/psettings/`, an off-site url) and ACCEPTING (`/feed/`) in the same run,
   so a table of False verdicts cannot come from a dead instrument.
3. **Shown failing.** The claim is mutated by one and the comparison must not
   survive it.

**THE GENERAL FORM, and it is the transferable part of this wave.** A census
that states a fact about the code is a SURFACE, and this repository's own law
already covers it: *the surface may not print a claim it cannot derive.* Every
census section that quotes a constant, a count or a boundary verdict is one
edit away from being a confident lie, and the fix is never to re-read it more
carefully. It is to let the document be the thing under test.

## 45. THE AUDIT INDEX: a way into 195 documents that is not grep, and five defects that fell out of deriving it (audit-index, 2026-09-20)

`_audit/` held 195 tracked documents and 5.4 MB of prose with no index of any
kind, and `scripts/` contained nothing that made one. The only ways in were
grep and somebody's memory. **A corpus nobody can navigate is a corpus nobody
RE-READS**, and the same day this was measured produced four count-drifts
between a machine-checked constant and the prose beside it, a section asserting
a 22-pattern read allowlist that had held 42 for a fortnight, a correction
marker that was itself stale, and 22 commit ids cited across 19 documents that
no clone can resolve.

The wave's own answer to the question it was set: **38 documents are corrected
by something later, and all 38 say so themselves** -- because the correction
guard makes it impossible not to, asserting both directions of every pair. 120
documents carry no correction marker at all, which is a fact about markers and
not a verdict, and the index says so in those words rather than letting a blank
cell read as a clean bill of health.

### 45.1 `scripts/build_audit_index.py` + `tests/test_the_audit_index_is_derived.py` -- ADMITTED, SHOWN FAILING SEVEN WAYS

The generator derives every cell from the corpus; the test re-derives it and
compares line for line. Newlines are normalised before comparing, because
`core.autocrlf` is true on this machine and false on CI, so the same committed
bytes arrive CRLF here and LF there -- a byte comparison would pass on one and
fail on the other, which is the local-passes/clone-fails shape this repository
has paid for once already.

**CORRECTED BY:** `_audit/2026-11-27-masterfix7.md` -- "false on CI" holds for the two ubuntu cells only: the windows cell checks out with `core.autocrlf=true` and reads the same committed bytes as CRLF (master run 46030101439, windows shards 2 and 5). The normalisation above is right on all three cells.

`scripts/_check_audit_index_guard_can_fail.py` is the red proof, and it makes
the claim the in-test controls cannot: it copies the tree, plants seven defects
and runs THE REAL PYTEST SELECTOR against each.

    a line appended to the committed index       RED
    a line deleted from the committed index      RED
    one count flipped by one                     RED
    a document added and not re-indexed          RED
    a title edited and not re-indexed            RED
    a correction declared and not re-indexed     RED
    the corpus gutted to ten documents           RED  (the vacuity floor)

Bracketed by a green control before the first mutation and after the last
restore, because a proof that ends red says nothing about whether the tree was
restored. Every planted run also asserts the failure is the RIGHT one -- an
import or collection error would fail the run too, and would prove only that
the harness is broken. The thirteen controls inside the test file run over a
SYNTHETIC corpus in `tmp_path`: `render()` is pure over an explicit document
list precisely so no live mutation is ever needed, in a directory four waves
write to continuously.

### 45.2 IMPORT THE PARSE, REIMPLEMENT ONLY THE LOOP, THEN ASSERT THE TWO AGREE

The marker vocabulary, the line-anchored pattern, the citation pattern, the
three spellings this corpus uses for one target and the rule for where a
reason starts are all IMPORTED from the correction guard. What is
reimplemented is the `for document, for line` iteration -- and only because a
pure function over an explicit document list is what makes the red proof
possible without touching the live tree.

**That reimplementation is exactly where a fourth broken parser would come
from, so it is not trusted.** Both composites run over the live corpus and
their key sets are asserted identical. Reuse where reuse is load-bearing,
reimplement the trivial half, assert the two agree. The VALUES deliberately
differ, and 45.3 is why.

### 45.3 THE SHIPPED REASON EXTRACTOR CUTS 65 OF 136 REASONS, AND THE GUARD IS GREEN ON EVERY ONE

`_reason_on` returns everything after the LAST backtick on a marker line. Its
own docstring says *whatever a marker line says after the document it names*.
Those are the same thing only when no backtick follows the cited path, and
marker reasons here quote commit ids, symbols and branch names constantly.

    65 of 136 marker lines disagree
    every one is a strict SUFFIX -- text is lost, never invented
    13 are cut below 60 characters
    the worst returns 29 characters of a 767-character reason

One reads, in full, `. The dated note sits at that block.` Its real reason is a
four-clause re-measurement against a freshly fetched remote. **The guard stays
green on all 65**, because its only check is that the fragment is 20 characters
long, and a fragment can be.

**A LENGTH CHECK IS NOT A CONTENT CHECK, AND THIS IS THE GENERAL FORM.** A
guard that asks whether a field is non-empty certifies that something is there,
never that it is the thing. The index takes its text from the end of the
citation match -- the stated intent implemented -- while still using the
shipped function to decide what is ADMITTED, so the edge set it advertises is
provably the edge set the guard enforces. Nothing in `tests/` was edited.

### 45.4 A PAIR-KEYED DICTIONARY CANNOT HOLD A PAIR DECLARED TWICE

68 `CORRECTS:` lines and 68 back-pointer lines resolve to 65 distinct pairs.
Three pairs are declared twice, for two different claims each, and a dictionary
keyed by the pair drops the first silently. The guard has that shape correctly
-- it only ever asks whether the pair exists -- but anything reading it FOR THE
REASON gets the last one written and never learns there was another.

Two of those pairs are also LOPSIDED: declared twice in one direction and once
in the other. The both-directions test is over distinct pairs, so two corrected
claims under one back-pointer read to it as one clean pair. Reported by the
index, not ruled on by it.

### 45.5 THE RELATION THE CORPUS HAS AND THE GUARD HAS NO MODEL FOR

Four tracked markers sit BEHIND A BLOCKQUOTE, where the anchor's `^\s*` never
consumes `> `. Verified directly rather than reasoned about: `> **CORRECTED
BY:** x` does not match, `**CORRECTED BY:** x` and `   CORRECTS: y` both do.

**Every one names "this section" or "this document".** They are a later section
correcting an earlier one in the same file -- a relation nobody formalised. So
WIDENING THE ANCHOR WOULD HAVE MADE THINGS WORSE: the guard requires a marker
to name exactly one resolving document, "this section" resolves to none, and
all four would have become malformed reds on well-intentioned annotations.

The measurement that settles it: **zero blockquoted markers in this corpus name
another document**, so widening gains no edge at all. The index records them as
their own relation, and two preconditions hold the position --
`test_no_blockquoted_marker_names_another_document` (the day one names a file,
it IS a missing edge and somebody adjudicates) and
`test_no_marker_hides_inside_a_fenced_code_block` (the anchor is fence-blind
too; 0 of 136, measured independently by a census slice as well).

**THE TRANSFERABLE PART: A PATTERN'S BLIND SPOT IS A KIND, NOT A MISS.** The
instinct on finding four invisible markers is to widen the pattern. One step
further -- what ARE they? -- inverted the remedy, because they were never the
thing the pattern was looking for.

### 45.6 AN INDEX OF A CORPUS IS NOT A CLAIM ABOUT IT, AND THE GUARD CANNOT TELL

Two defects found by the red proof and by a probe, both fatal, neither visible
by reading the code.

**IT INDEXED ITSELF.** Once the generated index is tracked it is part of its
own corpus, and it quotes four marker-shaped lines verbatim. The count went 4,
then 8, then 12 on successive regenerations. **No fixpoint exists, so `--check`
could never pass after `--write`.** The harness whose only job was to prove the
guard could fail found this by failing its own opening control, before the
first commit.

**IT SPOKE TO THE CORRECTION GUARD.** That guard raises a candidate pair
whenever correction vocabulary sits within two lines of a backticked `*.md`
that resolves, and an index is nothing but document names beside the words
CORRECTED and corrects. Measured with the link text backticked, which is the
obvious way to write it: **490 resolvable citations and 153 candidate pairs**,
each demanding a declaration or a hand-written triage entry in a guard three
other waves edited the same day.

The measurement is what made the remedy local: all 490 came from LINK TEXT,
zero from the verbatim quoted reasons. So link text is not backticked, and the
one quoted title carrying a resolving spelling is DEFUSED -- backticks removed,
not one character of text changed, and reported by name in the index's own
section 6. `test_the_index_raises_no_candidate_pair_in_the_correction_guard`
asserts the OUTPUT rather than the two mechanisms, so a third channel nobody
thought of is covered by the same line, and a planted control re-backticks a
link to prove the zero was won rather than never at risk.

> **AND THE WAVE'S OWN DELIVERABLE TRIPPED IT, AFTER ALL OF THE ABOVE WAS
> WRITTEN.** The wave's audit document explains this mechanism in prose, and
> named the index in backticks four times while doing so. One of
> those sat two lines from the word "correction" and raised a candidate pair,
> turning the guard red. Knowing a mechanism exactly does not stop you
> instantiating it in the document describing it -- which is the same shape as
> the correction guard's own `MARKER`, convicted the hour its register entry
> was written, and the reason that entry says prose about a mechanism is
> indistinguishable from the mechanism.
>
> **IT THEN HAPPENED A SECOND TIME, IN THIS ENTRY.** The paragraph you are
> reading named that audit document in backticks two lines from the word
> "correction" and turned the same guard red again -- after the first
> instance had been diagnosed, written up and fixed. Three instances in one
> wave, the last two inside the prose explaining the defect. **A mechanism
> you can state exactly is not a mechanism you have stopped running**, which
> is the argument for the guard rather than for the write-up.

### 45.7 DERIVED, NEVER RESTATED -- AND A HAND COUNT PROVED THE POINT IMMEDIATELY

Every number in the index is computed; the generator's own docstring carries no
count it does not derive, on the same rule. One test was written with a
hand-grepped allowlist of ONE non-ASCII title, taken from eyeballing a single
date's files. **The test convicted it on its first run and named five.** A hand
count of a corpus, committed inside the fix for hand counts of corpora, caught
within a minute by the only thing that catches them.

### 45.9 THE LAW THIS WAVE ACTUALLY ESTABLISHED: a derived view is not a member of the corpus it views

**A DERIVED VIEW OF A CORPUS MUST NOT BE AN INPUT TO INSTRUMENTS THAT MEASURE
THAT CORPUS.** Stated here because it cost two other guards, neither of which
this wave touched or expected to, and both were found by the full suite rather
than by reading.

The generated index is tracked, so every instrument sweeping tracked markdown
under `_audit` picks it up. It carries every document's title and 65 correction
reasons quoted verbatim. That breaks two DIFFERENT kinds of instrument for two
DIFFERENT reasons, and the pair is the general form:

**A RANKER GETS DILUTED.** `find_blocker_reason` ranks documents by how well
they ARGUE a blocker. An index mentions every blocker-shaped word in the
repository while arguing nothing, so it competes with real arguments and wins
on surface overlap. Measured: GROUPS-SURFACE's real argument fell from rank 1
to rank **17**, and that tool's recall floor went red. Its own corpus function
already carried a long comment about `_scratch/` changing its rankings -- the
same lesson arriving from the opposite direction, one holding files no reader
has and the other a file that is only a picture of the others.

**A QUOTE DOES NOT CARRY THE QUOTED DOCUMENT'S MARKS.** One reason quoted in
the index says a cell names a server tool "and no such tool exists anywhere".
The document that wrote that clears the name with a DOC-SCOPED mark, and a
quote leaves the mark behind -- so `check_asserted_names_resolve` read the
index as ASSERTING a tool the corpus was explicitly DENYING. **The index makes
no claims; it reports that others did.** Scanning a reporter for assertions
measures the reporter.

Both are fixed at the instrument's single corpus entry point, each with the
reason written beside it, and `test_the_generated_index_is_not_read_as_an_audit_document`
asserts both exclusions rather than trusting those comments -- because a filter
with a long comment beside it is exactly what a later cleanup deletes.

**THE STANDING OBLIGATION, for whoever adds the next generated artifact under
`_audit/`.** The three instruments that exclude it today are the correction
guard (by the index making no citation it can resolve), the blocker-reason
locator, and the asserted-name checker. A fourth instrument that sweeps this
corpus will pick the index up silently and will be wrong in whichever of the
two ways above fits its question. The precedent already in the tree is worth
noticing: the repository's other generated artifacts under `_audit/_census/`
are `.tsv`, which is why no markdown sweep has ever met one.

### 45.8 DISPOSABLE, DECLARED

`scripts/_check_audit_index_guard_can_fail.py` is NOT disposable and is
registered above. The three scratch probes this wave ran -- the collapsed-pair
diagnostic, the reason-truncation census and the blockquote verification -- ARE
disposable: each was a one-shot measurement whose finding is now a permanent
assertion in `tests/test_the_audit_index_is_derived.py` or a derived row in the
index itself. They were written to the scratchpad and are not committed.

### 45.10 ADDENDUM 2026-09-20: 45.3 was closed upstream, and closing it exposed a third class

**45.3 ABOVE STAYS EXACTLY AS WRITTEN.** Its "65 of 136" was true when written
and is the evidence for why the fix happened; correcting a number in place
destroys the record of what was known when. This is what changed afterwards.

**CLOSED.** The shipped `_reason_on` was fixed to read after the first
backticked span rather than the last, with a test stating the PROPERTY -- no
reason may be a strict suffix of the text after its citation -- so it still
fails if somebody reintroduces `rindex` or invents a third truncating rule.
Independently re-measured before the change: 136 markers, 65 truncated,
shortest surviving fragment 23 characters reading entire "was re-opened to GAP
on".

**AND THE WAVE THAT FOUND IT WAS ASKED TO UNWIND ITS OWN WORKAROUND, WHICH IS
THE RIGHT INSTINCT AND WAS THE WRONG ANSWER HERE.** Two things were checked
before deleting anything, and both refused the deletion:

**THE TWO EXTRACTORS ARE NOT THE SAME RULE.** The shipped one anchors on the
first backticked span OF ANY KIND; the index's anchors on the first span that
resolves AS A CITATION. A marker that backticks a row id BEFORE naming its
target parts them, and the shipped result then carries the citation INSIDE the reason.

(The example is described rather than written out. Set at line start it IS a
marker to the shipped anchor, indented or not -- which this addendum found by
turning the guard red with its own illustration, the third time in one wave
that writing about this mechanism instantiated it.)

They agree on all 136 markers today -- which is precisely the condition under
which somebody deletes one as redundant. This corpus backticks row ids, tool
names and SHAs constantly, so the shape is one line away at all times.
`test_control_the_two_reason_anchors_are_not_the_same_rule` plants it, and
`test_the_two_reason_anchors_agree_on_every_marker_in_the_corpus` watches the
live half.

**A THIRD TRUNCATION CLASS SURVIVED THE FIX, AND THE NEW PROPERTY TEST CANNOT
SEE IT.** `_reason_on` reads ONE PHYSICAL LINE and this corpus hard-wraps at
about 78 columns:

    15 of 136 reasons continue onto a following line
    5,832 characters of reason text sit below the line scope
    the worst shows a reader 20 characters of a 723-character reason
    the new suffix property convicts 0 of the 15

It convicts zero BY CONSTRUCTION: it compares `_reason_on(line)` against
`line[cited.end():]`, and both sides are scoped to the same line, so a missing
continuation satisfies it exactly. **A SUFFIX TEST CANNOT DETECT A MISSING
TAIL THAT WAS NEVER ON THE LINE.** The 23-character fragment quoted in the fix
is one of these: it was read as the floor admitting a short reason, and it is a
465-character reason showing 35 characters.

So the index now reads the marker's whole PARAGRAPH (`paragraph_at`), the join
is asserted whitespace-only so nothing can silently reflow quoted prose, and
the count row that used to say "reasons the shipped extractor cuts short" --
which would now read 0 forever, and a row that can only read zero is
reassurance rather than information -- says how many reasons run past their own
line instead.

### 45.11 THE FLOOR IS APPLIED TO A LINE-SCOPED READ, AND ONE MARKER CLEARS IT BY ZERO

Found by a test FIXTURE, not by looking. The wrapped-reason control was written
with a first line whose tail came to 18 characters; the marker was rejected as
malformed and the index reported a half-joined edge for a 200-character reason.
The mechanism was a guess until the fixture demonstrated it, so it became its
own control.

Admission is `len(_reason_on(line)) >= 20` and `_reason_on` stops at the end of
the physical line, so a WRAPPED marker is judged on its first line alone.
Measured over the corpus:

    one marker clears the floor by EXACTLY 0 -- 20 characters admitting a
      723-character reason
    five clear it by 3 or fewer, and ALL FIVE of those wrap

Nothing is rejected today. Reflow any of those five paragraphs by one word and
a guard rejects a long, carefully written reason saying it *carries no reason
after the citation*, which would not be true.

**THE INDEX REPORTS THE TIGHTEST MARGIN ON EVERY REGENERATION RATHER THAN A
COUNT OF REJECTIONS**, because a count of rejections reads zero until the day
it does not, and nobody reads a row that has only ever said zero. That is the
general form worth carrying: **when a hazard is a DISTANCE, publish the
distance, not the crossing.**

`ADMISSION_FLOOR` is mirrored in the index because the guard writes it as a
LITERAL rather than a named constant, and
`test_the_admission_floor_is_still_twenty` drives the shipped function either
side of the boundary rather than reading the digit out of the source -- reading
it would pass just as well against a guard that had stopped using it.

**WHAT IS LEFT FOR SOMEBODY ELSE.** Teaching the shipped `_reason_on` to read a
paragraph, and applying the floor to what it returns, would close both. That is
a change to a guard other waves are editing and it is not this wave's to make;
it is reported with the measurement attached rather than done quietly.

---


## 44. AN EXCEPTION IS NOT A RETURN VALUE (the-coercion-leak, 2026-09-20)

`int()` writes the value it refused VERBATIM into its own `ValueError`. That
exception escapes the reader, `server._error` renders it through
`config.scrub` -- which substitutes THIS SERVER'S OWN PATHS and nothing else,
because a name has no shape to scrub -- and a string the page put in a count
slot reaches the caller intact.

> **AN INTEGER-ONLY RETURN VALUE DOES NOT MAKE A FUNCTION INTEGER-ONLY,
> BECAUSE AN EXCEPTION IS NOT A RETURN VALUE.**

Section 42 found this at one site and repaired one module. This wave asked how
big the class was. **Measured: 115 page readers, 16 of them carried a planted
name out through an exception.** All 16 repaired -- **51 of 103 hazard sites
closed** -- and the guard that holds the property is
`tests/test_readers_emit_no_page_string.py`, shown failing on **12 readers**
under the coercion that shipped.

### 44.1 `scripts/_census_page_coercions.py` -- THE ENUMERATION, AND WHY IT PARSES

**273 coercion sites in 31 modules** at base. `git grep -c` for `int(`/`float(`
reports **296 lines**, and `dom.py` alone holds **118 textual hits** of which
the great majority are `parseInt` inside JAVASCRIPT STRING LITERALS -- in-page
script text that cannot raise a Python `ValueError`. The instrument prints both
numbers side by side rather than asserting the method was right.

**THE CONSTRUCTOR LIST IS MEASURED, NOT ASSUMED.** It calls each candidate with
a marker and reports whether the marker survives into `str`, `repr` or `args`.
Seven of ten quote: `int`, `float`, `int(x, 10)`, `datetime.strptime`,
`datetime.fromisoformat`, `list.index`, and `dict[key]` (which quotes the KEY).
`complex`, `uuid.UUID` and `json.loads` describe the failure without naming the
input -- which is the behaviour the repair reproduces.

### 44.2 THE LAW THIS WAVE ADDS: PAGE-CONTROLLED IS NOT THE SAME AS AWAITED

The first version of the census returned **142** hazard sites in 7 modules and
convicted two modules that are structurally incapable of the defect.

> `await locator.count()` is awaited and CANNOT be a string -- Playwright
> computes that integer, and its type is PLAYWRIGHT'S contract, not the
> document's. `await page.evaluate(...)` can be anything the page's JavaScript
> returned, including a name.
>
> **A VALUE IS PAGE-CONTROLLED WHEN THE DOCUMENT CHOOSES IT, NOT WHEN A
> COROUTINE PRODUCED IT.**

`groups_page.read_group_memberships` coerces `int(await anchors.count())`
twice; `events.read_events_home` coerces nothing but `.count()` results and
`len()` of text. Modelling the SOURCE TYPE -- plus `len`/`bool`/`sum` as
type-FIXING -- moved the count to **103 sites in 6 modules** and dropped
`groups_page.py` out of the hazard set entirely.

**A census that cries wolf on sites which cannot hold the defect is one nobody
acts on**, and over-reporting is not the safe direction when the output is a
work list.

### 44.3 `tests/plantedpage.py` -- THE DOUBLE, AND THE FIDELITY RULE

> **A DOUBLE THAT ANSWERS EVERYTHING IN STRINGS MANUFACTURES LEAKS THAT CANNOT
> HAPPEN.**

So it splits its answers exactly where Playwright's own contract splits them:
`evaluate`, `inner_text`, `get_attribute`, `content`, `title` answer with the
plant; `count`, `is_visible`, `is_enabled`, `bounding_box` answer with the type
Playwright promises.

### 44.4 THE FALSE NEGATIVE THAT SET THE WHOLE DESIGN -- TWICE, AND THE SECOND ONE WAS MINE

**FIRST.** Section 42's sibling survey drove the readers with a hand-written
superset payload and reported `collections_page.read_collections` **clean**. It
is not clean. That reader reads `raw.get("matches")`, and `matches` was not a
key in the payload -- so the list came back empty, the comprehension iterated
nothing, the coercion never ran, and **"not driven" printed as "clean"**.

> A HAND-WRITTEN PAYLOAD CAN ONLY EXERCISE THE KEYS ITS AUTHOR THOUGHT OF.

That is `leakwalk.py`'s own recorded lesson -- a guard that is a list of
known-bad strings cannot see the class it guards -- one level up, in the KEYS.

**SECOND, in this wave, in the tool built to fix the first.** The corrected
harness reported **4** leaks. The true number was **14**. `dom.py` does
`data = dict(data or {})` at fourteen sites, and `dict()` of a dict SUBCLASS
copies the concrete storage WITHOUT EVER CALLING the overridden `get`. The
key-agnostic double was flattened back into whatever keys it literally held:
`read_surface_census`, handed a page answering every key with a name, reported
`controls_read: 0`.

> **PATCHING THE BEHAVIOUR IS NOT PATCHING THE CALL SITE WHEN THE CALL SITE
> COPIES THE VALUE.**

The same shape bit twice in one wave -- `dict()` copying a mapping's storage,
and `from ... import` copying a function object. The second is why
`scripts/_check_the_coercion_family_guard_can_fail.py` rebinds the helper at
EVERY import site and **prints how many bindings it replaced**: a plant that
reached nothing proves nothing, and a count of zero is a loud failure of the
control rather than a pass of the guard.

The repair: `PageAnswer` seeds its concrete storage from a KEY VOCABULARY
HARVESTED FROM THE PACKAGE SOURCE -- **470 literals**, every `x.get("k")` and
`x["k"]` in `linkedin_server/` -- so a key introduced by a reader written
tomorrow is in the vocabulary the moment it is written. **Ten of the sixteen
leaks were invisible until that was fixed.**

**THIRD, and it completed the set.** The harness skipped parameters that have
DEFAULTS, on the reasoning that defaults are the shipped path.
`dom.read_invitation_surface(page, needle=None, ...)` opens with
`if not wanted: ... return out`, so driven with defaults it takes an early
return and **never reaches the three coercions below it**. It reported `clean`.

> **A DEFAULT IS A BRANCH, AND AN UNTAKEN BRANCH IS NOT A CLEAN ONE.**

Two more leaks, found by driving each reader a second time with every
supportable optional supplied. Three instances of one sentence in one wave --
**a harness only exercises what its author remembered to exercise** -- which is
the entire case for a guard that DISCOVERS its subjects instead of listing
them, and the reason the count in this section is 16 rather than the 14 the
first honest run reported.

### 44.5 `tests/test_readers_emit_no_page_string.py` -- THE GUARD DISCOVERS ITS SUBJECTS

A guard that NAMES the readers it knows about catches the third instance of a
class and not the fourth. The subject set is therefore introspected: every
module-level `async def` in `linkedin_server` taking a `page`. **A reader
written tomorrow is in the subject set the moment it is written**, with no edit
to the guard.

**THE ASYMMETRY THAT MAKES IT SHIPPABLE.** 39 of the 115 readers return page
text -- `read_main_text` returning main text is its entire job. Folding those in
would paint 39 readers red for working correctly, and the response to a wall of
red is to weaken the guard.

> **RETURNING PAGE TEXT CAN BE A CONTRACT. RAISING A `ValueError` THAT QUOTES
> PAGE TEXT IS NOBODY'S CONTRACT.**

So `leaks` is unconditional and has NO EXEMPTION LIST to be argued into -- and
an exemption list is how the previous instances of this class stayed open.

**AND THERE IS A THIRD PATH OUT, BETWEEN THE TWO VERDICTS.** This package
writes `out["error"] = f"{type(exc).__name__}: {exc}"` at **18 sites in 6
modules**. A coercion inside such a `try` never raises past the reader -- its
MESSAGE is returned instead, quoting the name in a field, which the guard as
first written would have called `returns_text` and passed.

> **A NAME THAT LEAVES THROUGH A CAUGHT EXCEPTION HAS STILL LEFT.**

Measured: **22 coercion sites sit LEXICALLY inside such a try, and all 22 are
`int(await ...count())`** -- Playwright integers, which is 44.2's law holding up
under a second test it was not designed for. **But lexical containment is not
the whole hazard**, and an AST scan cannot see the rest: a try can wrap a CALL
to a reader that coerces elsewhere, and `writes._read_item_comment_box` is that
shape -- under the plant it RETURNS the caught message instead of raising.
`carries_a_laundered_exception` catches it at runtime, matching phrases only a
failed coercion produces, checked BEFORE `returns_text` because a check wired
in the wrong order is a check that does not run. It is the twelfth conviction
in 44.5's control; without it the control reported eleven.

**AND IT MAY NOT CLAIM MORE THAN IT RAN.** `not_driven` is a third verdict,
never a pass. `tests/reader_leak_baseline.json` records the verdict for all 115
and fails on three events: a driven reader stops being drivable, a new reader
appears unclassified, a known one vanishes. **That file is the half no
diff-scoped gate would select.** It also REFUSES to record a leaking reader --
a file holding `"x": "leaks"` becomes a list of permitted leaks within one
commit of somebody being in a hurry.

### 44.6 `linkedin_server/coerce.py` -- ONE HOME, SO THE CLASS CAN CLOSE

`as_int` never raises and never quotes; it can return only an `int` it was
handed or `None`. `as_count` is the drop-in for `int(X or 0)` and **LOGS THE
TYPE, NEVER THE VALUE** -- a log record is another way out of the process, and
`test_as_count_logs_the_type_and_never_the_value` drives the real logger and
reads `caplog` to prove it. `counts_only` SUBSTITUTES AND NEVER DROPS, because
the lists it feeds are positional against closed alphabets whose index 0 is the
hazard class; in `collections_page` the substitute is **-1 (`UNMATCHED`), not
0**, since 0 would name the heading `domains` -- asserting a grouping the page
never said.

`search_results._as_int` KEEPS ITS NAME and delegates, because it is the plant
point of section 42's control; importing `coerce.as_int` into the callers'
bodies would have silently disarmed the one instrument that shows that guard
failing. **A repair that disarms a control is a regression wearing a tidy-up
costume.**

### 44.7 WHAT IS NOT CLOSED, WITH THE COUNT

**52 static hazard sites remain** (from 103). Of those, **28 sit in readers
this harness DROVE and measured not to leak**; **24 sit in the 21 readers it
could not drive** -- 9 needing a browser, 5 needing a `WriteGrant`, 4 refusing
before they read, 3 other. 42 of the 52 are `writes.py` write-path gates.

**THE GRANT REFUSAL IS A POLICY, NOT A CAPABILITY GAP.** A `WriteGrant` is
permission to perform ONE action, ONCE; putting a grant constructor in the test
tree to reach a few more coercions is not a trade a leak harness should make,
and `writes.perform` is in the discovered set.

**AND THE 42 WERE NOT SWEPT MECHANICALLY, WHICH WAS A RULING.** `as_count` is
behaviour-identical to `int(X or 0)` for every input the shipped code handled,
so the sweep was available and cheap.

> A GATE THAT RAISES ON A MALFORMED PAGE IS FAILING CLOSED, AND "NO LONGER
> RAISES" IS NOT OBVIOUSLY SAFE THERE.

`_send_gate`, `_recipient_gate` and `_typeahead_gate` stand between a preview
and an irreversible act. An uncertified edit to a send gate is worse than the
leak it would close. The class is honestly described as **closed for every
reader this harness can reach, open for the write-path gates it cannot** --
and closing those needs the measurement first, which needs a ruling or a
browser.

`events.py` and `groups_page.py` are not on that list: they were ACQUITTED BY
MEASUREMENT, not omitted from it.

## 47. THE DIRECTION DATA WAS THERE AND KEYED BY RANGE (jobs-direction, 2026-09-21)

`_audit/2026-09-20-the-reachable-ceiling.md` split the census GAP by direction
and recorded `jobs.md`'s rows as UNMEASURED, because its per-row tables run
`| # | capability | source | state | reason |` and carry no `R/W` column. That
reading was right about the per-row tables and wrong about the file.

> **SECTION 2 OF THAT FILE IS A DIRECTION TABLE. IT IS KEYED BY ROW-RANGE
> RATHER THAN BY ROW ID, WHICH IS WHY EVERY READER LOOKING FOR A COLUMN MISSED
> IT.**

`scripts/_check_jobs_range_directions.py` had been reading that same table
since 2026-09-20 for a different purpose, and nobody joined the two facts.

### 47.1 A BLOCK DIRECTION IS A CLAIM ABOUT A BLOCK, AND THREE WERE WRONG ABOUT A ROW INSIDE

Expanding the ranges resolves 42 of today's 57 GAP rows, leaves 14 under a
COMPOUND cell (`R + W`) and 1 named by no range. Expanding them is also
**wrong on three rows**, each one a verb the block direction contradicts:

    J 37   "List AND MANAGE all alerts"                range R   ->  R/W
    J 56   "FILTER the tracker by date posted"          range W   ->  R
    J 82   "OBSERVE the Easy Apply daily limit"         range W   ->  R

Mechanical expansion would have published `R 27 / W 27 / R/W 1 / AMBIGUOUS 1`.
The per-row read publishes **`R 29 / W 25 / R/W 2 / AMBIGUOUS 1` = 57**.

> A RANGE SAYS WHAT A BLOCK CONTAINS. IT NEVER SAYS WHICH ROW IS WHICH, AND
> WHERE IT LOOKS LIKE IT DOES, IT CAN BE WRONG.

### 47.2 `scripts/_check_jobs_gap_directions.py` -- SHOWN FAILING THREE WAYS

Admitted on the register's second law. The classification is DATA in the file;
the reachability is read off `readonly.is_read_url` at HEAD.

- `--control-stub-admits` swaps in a stub that admits every address. The
  REFUSED set goes **10 -> 0**. This is the only proof that the reachability
  column follows the shipped boundary rather than the table beside it.
- `--control-drift` drops `J 110`; the reconciliation **names it**.
- A planted `DIRECTIONS[999]` -- a row the census does not hold -- makes the
  DEFAULT run exit **1**. The reconciliation is a gate, not decoration.

It is a REPORT for reachability and a GATE for drift, deliberately: an address
the boundary refuses is a fact to read, but a classification that no longer
matches the census is always a defect. The census moved eight times in one day;
a split that cannot notice that is a quotation waiting to happen.

**IT IMPORTS `cells()` RATHER THAN SPLITTING ON PIPES.** Five lines of
`jobs.md` carry the markdown escape for a literal pipe. Section 41 is why.

**IT READS TWO FILES AND DOES NOT SWEEP THE CORPUS**, so section 45.9's
`_audit/INDEX.md` exclusion does not apply to it -- asserted rather than
assumed, because three sweeping instruments have now needed that exclusion and
the fourth will too.

### 47.3 A CENSUS CELL IS NOT A BOUNDARY, AND TWO OF THEM HAD EXPIRED

Checked against `is_read_url` at HEAD rather than against the cell:

    "/jobs/alerts is not on the read allowlist"        admitted 2026-09-05, 61e3237
    "Needs /company/<slug>/ ... on the read allowlist"  root admitted 2026-09-20, 952af32

Both cells were written 2026-09-03 and were true then. **The first was false
sixteen days later and nothing pointed a reader at it** -- the same shape
`_audit/2026-09-20-the-sanctioned-seventh.md` names as "Section 4 was never
re-read". Both corrected in place, struck through with the admitting commit
beside them, no row moved.

> **A COSTING IS A MEASUREMENT WITH A TIMESTAMP. A BOUNDARY THAT WIDENS
> UNDERNEATH ONE TURNS IT INTO A REASON NOT TO BUILD SOMETHING THAT IS ALREADY
> REACHABLE.**

The company-root correction is the sharper half: the root is admitted and the
pattern takes **no sub-path**, so exactly one row of nine (`J 110`, the Home
tab, which IS the root) moved from address-blocked to parser-only. Filing the
whole block as unblocked would have been the mirror error.

### 47.4 THE JOBS SLICE ANSWERS DIFFERENTLY FROM MESSAGING

The messaging wave found *"not one is blocked on a reader somebody could sit
down and write."* Jobs is **not zero**: `J 40` is buildable today on committed
evidence alone -- the proximity field sits PRESENT AND UNPARSED in two
committed fixtures, on pages two shipped tools already load, at addresses
admitted since the first commit, with no extractor anywhere in
`linkedin_server/`. Boundary 0, no ruling, nothing needed from the operator.

Six more rows have an admitted address and a parser as their only remaining
cost, **but no capture of the target panel exists**, so that a reader would
FIND anything is a hypothesis and is filed as one. The distinction is the whole
value of the section: *the address is admitted* and *the row would close* are
two claims, and only the first is instrument-verified.

**THE SIX WERE EIGHT UNTIL A CHILD REFUTED TWO OF THEM, AND THE REFUTATION IS
THE BETTER FINDING.** `J 37` and `J 38` were filed parser-only because
`/jobs/alerts/` is admitted. It is -- and `readonly.py` records, two lines above
the pattern, that LinkedIn **redirects away from it**: *"requested
`/jobs/alerts/` landed `/jobs/jam` query: none"*. It does not 404, so a load
scored pass/fail looks like success, and a reader written against the
alerts-manager shape would be parsing a different page than the one it asked
for.

> **OUR LIST ADMITTING AN ADDRESS IS A STATEMENT ABOUT OUR LIST. WHETHER
> LINKEDIN SERVES IT IS A STATEMENT ABOUT LINKEDIN, AND NO AMOUNT OF READING
> OUR FILE CAN ANSWER IT.**

That is `readonly.py`'s own `ALLOWED-AND-STILL-WRONG` category, and this wave
walked straight into it while writing the section that cites the boundary as
its authority. The reachability column is honest about what it measures -- it
reports what the GATE says -- and the gate's verdict is not a destination.

---

---

## 46. A VERDICT TABLE THAT GOES RED WHEN THE CORPUS MOVES UNDER IT, AND AN INSTRUMENT THAT COULD NOT RUN WHERE WAVES RUN (read-triage, 2026-09-21)

`scripts/triage_read_gap_rows.py`. Triages the 59 READ-direction GAP rows of
`profile.md` and `network.md` by REMAINING COST -- BUILDABLE / ADDRESS / RULING
/ PRESS / SERVED -- and refuses to print a tally unless six controls pass.
**[2026-09-23: 54 rows, after five left GAP, and a seventh control; section
60 has the test that now runs it. That evening an eighth control, over the
four RULING verdicts the registered calls decided: section 60.6.]**
Deliverable `_audit/2026-09-21-the-read-triage.md`.

### 46.1 THE LAW: A JUDGEMENT SHIPS WITH A TRIPWIRE ON ITS OWN DENOMINATOR

Section 34's law is that a count in prose beside a table it cannot read goes
stale in silence. **This is that law applied to a JUDGEMENT rather than a
count, and the failure mode is worse**, because a verdict has no arithmetic
anybody can re-check.

`scripts/triage_messaging_gap_rows.py` (section 39) joins two columns somebody
else wrote; it can be re-derived from the census outright. A five-class read
triage cannot -- every verdict is an argument, taken row by row, and once
written it is indistinguishable from a verdict taken carefully and a verdict
taken by pattern-match.

So the verdicts live in a committed table whose **KEY SET is recomputed from
the shipped census on every run**, and the run REFUSES on any difference in
either direction:

    a row in the census's read-GAP set with NO verdict   -> refuse, name it
    a verdict for a row NOT in that set                  -> refuse, name it

**THE SECOND DIRECTION IS THE ONE THAT MATTERS AND IT IS THE ONE A CARELESS
CONTROL OMITS.** "Every row has a verdict" is the obvious check and it cannot
fail when a row is BANKED, RE-RULED, or has its direction cell corrected from R
to W -- exactly the events a live census produces. What is left behind is a
verdict pointing at nothing, which reads identically to a correct one.
`--plant stale-census` is that direction, shown failing.

### 46.2 SHOWN FAILING, THREE WAYS, EACH A DIFFERENT DECAY

    --plant drop-a-row      a verdict goes missing         CONTROL 4 refuses, exit 1
    --plant stale-census    a row leaves the read-GAP set  CONTROL 4 refuses, exit 1
    --plant bad-verdict     a verdict off the alphabet     CONTROL 5 refuses, exit 1

Clean run exits 0. Controls 1-3 are IMPORTED and print their own labels -- the
counter agreement from `enumerate_gap_rows.control`, the direction reader shown
refusing from `reader_closable_blockers.control_negative` -- so this file's own
controls start at 4 and a reader can tell whose is whose.

### 46.3 CONTROL 6 MAKES LAW 45.9 A MEASURED PROPERTY RATHER THAN A PROMISE

45.9: a derived view of a corpus must not be an input to the instruments that
measure that corpus, and three sweeping instruments have needed an explicit
`_audit/INDEX.md` exclusion. **An exclusion written as a filter is a promise; an
exclusion written as an equality over the file set is a measurement.** Control 6
asserts the set of files read IS the census slices named by
`count_census_states.SLICES` for this scope, and nothing else. A future edit
that points this file at `_audit/` goes red rather than quiet.

### 46.4 THE DEFECT: A SHIPPED INSTRUMENT COULD NOT RUN IN ANY LINKED WORKTREE

`scripts/enumerate_gap_rows.py :: control` spelled its interpreter
`root / "venv" / "Scripts" / "python.exe"`. **`venv/` is gitignored, so it does
not exist in any linked worktree** -- the only tree a fan-out wave has. Not a
degraded run: `FileNotFoundError: [WinError 2]`, and it took
`scripts/reader_closable_blockers.py` down with it, since that instrument's
first act is to call this control. **The instrument whose entire job is "which
live blockers could a reader actually close" could not report at all from the
place the question gets asked.**

Repaired to `sys.executable`. That is the right answer and not merely a working
one: the control re-runs the SHIPPED COUNTER over THIS TREE, and
`count_census_states.py` imports nothing outside the standard library, so the
interpreter is not part of what is being measured. **Reaching for a named venv
asserted a dependency this control does not have.**

> ISOLATION SELLS GITIGNORED FILES, AND A PATH TO ONE IS A DEPENDENCY NOBODY
> DECLARED. The worktree hazard is normally told about a DISARMED GUARD -- a
> key or wordlist missing, the check running and reporting ALLOW. This is the
> other shape: the instrument does not run at all, which is louder and
> therefore easier, but it is the same purchase.

**AND THE ANSWER WAS ALREADY IN THIS REPOSITORY, ONE FILE AWAY.**
`scripts/pre_commit_boundary_gate.py` solves it deliberately with
`_tooling_root()` off `--git-common-dir`, under a comment naming this exact
case: *"absent in EVERY linked worktree, which is not an infrastructure case at
all."* **The two fixes are different and both are correct**, which is why the
repair here is not a copy: that gate runs pytest and genuinely needs the
installed environment; this control does not. Three further tracked scripts
carry the same spelling and are reported unfixed in the deliverable's 6.3,
because each needs that same judgement -- content root or tooling root -- and a
mechanical sweep would get one of them wrong.

### 46.5 WHAT THE WAVE MEASURED THAT IS NOT AN INSTRUMENT

* **A BLOCKER TEXT OUTLIVES THE BOUNDARY IT DESCRIBES.** Sixteen rows carried
  *"no `/search/results/` pattern"* five days after that pattern was admitted
  with its shaper and its tool. Two more carried *"No `/company/`"* after the
  company root landed -- and one of those two, `N 53`, had been found SHIPPED by
  a build wave that recorded it in a document and not in the row. **A finding
  that lands in a document and not in the row is a finding the census cannot
  see.**
* **A SHIPPED MODULE'S PROSE CAN MISCOUNT ITS OWN TABLE.**
  `search_results.py` claims to serve *"`N 80`-`N 94` -- sixteen consecutive
  FILTER rows"*. That span is fifteen rows and `FILTER_TERM_ROWS` holds
  fourteen, stopping at `N 93`. Found by reading the tuple out of the loaded
  module, which is the module's own rule -- *"a row with no term is a row this
  shaper cannot serve, and both are findings rather than opinions."* **Reported,
  not edited**: a comment is a standing instruction, and rewriting one on a
  triage wave's authority is how it stops being one.
* **A RULING CAN BE GRANTED, ITS GUARD BUILT, AND NOTHING WIRED.**
  `press.disclose` implements a ruling made 2026-09-19 and now carries the
  disclosure witness that ruling's first firing was named blind for. It has
  **zero callers among the 47 shipped tools.** The gap between "permitted and
  built" and "reachable" is invisible to every instrument that reads the
  boundary, because the boundary is not where it lives.

---

## 48. THE ZERO THAT HAS THREE MEANINGS, AND A MATCH THAT WAS REFUSED (the-fourteen-fired, 2026-09-21)

Deliverable: `_audit/2026-09-21-the-fourteen-fired.md`. The first live reading
of `/search/results/people/` this repository has ever taken. Fourteen census
rows re-priced, **one banked**, one matched-and-refused, twelve left GAP with a
measured blocker replacing an expired one.

### 48.1 THE INSTRUMENTS

**`scripts/_probe_people_search_shape_live.py`** -- fires the two SHIPPED
readers (`search_results.read_results`, `read_filters`) at the live page and
tallies them exactly as `linkedin_people_search_shape` does. Prints its own
provenance -- git head plus sha256 of `search_results.py` and `dom.py` -- before
it reads anything, because a firing that cannot name its own bytes has proven
nothing, and the MCP route on this box was a day-old process from another tree.
Refuses to run outside CDP attach mode, so it can never launch a second Chrome
at the persistent profile. Emits no address, no label and no exception message,
only its type.

`--fire-tool [--fire-tool-times N]` additionally runs the TOOL end to end
rather than only its readers, which is what a census row means when it says a
tool fired. The envelope's one free-text field (`not_claimed`) is not
whitelisted but CHECKED: each sentence must be found in `server.py`'s own
source, because a sentence that came off the document cannot be in a file
written before the page loaded. *The naive form of that check -- a plain
substring test -- returned False for all three real sentences and looked
exactly like a finding; the literals are implicit concatenations the file
splits across lines.* **A provenance check that cannot see the shape its own
codebase writes strings in manufactures a leak report.**

*SHOWN FAILING* two ways. Its leak gate is convicted on planted defects by the
control below. Its READING is shown able to come back empty by the cross-page
control: the same code on the feed returns fourteen zeros while still seeing
72-203 controls, so the instrument demonstrably CAN say nothing.

**`scripts/_probe_people_search_chrome_diagnosis.py`** -- answers *why* a term
read zero, without ever extracting a label. It drives the SHIPPED in-page
classifier through its SHIPPED `phrases` parameter, shipping a DIFFERENT
vocabulary in and reading the same integers back. **No new JavaScript is
injected**, which keeps `dom.py` the only place an executed script is declared
and scanned.

*SHOWN FAILING AND SHOWN SPEAKING IN THE SAME RUN*, which is the pairing that
matters: the synthetic negative `school anise` reads 0 while the positive
control `next` reads 1 on the same page, and the entire twelve-phrase vocabulary
collapses to zero on the feed.

**`scripts/_check_the_probe_vocabulary_gate_can_fail.py`** -- the shown-failing
control for the first probe's `_gate`. Eleven cases. Plants a foreign string
nested inside a list inside a dict, a foreign key, and an unexpected type, and
asserts each is refused; asserts the refusal names the FIELD PATH and **does not
echo the planted value**; and asserts the gate is not vacuous by showing a
healthy payload PASSES and that an emptied alphabet makes that same payload
raise.

*AND THE CONTROL WAS ITSELF CONVICTED, WHICH IS THE STEP THAT IS USUALLY
SKIPPED.* A control that has only ever printed PASS is indistinguishable from
one that cannot fail. Its `_gate` was replaced with a no-op returning `None` --
the exact defect it exists to catch -- and the battery re-run:

    default              11 of 11 PASS, exit 0
    gate disarmed         8 of 11 FAIL,  exit 1

and the three that still passed are the three that SHOULD: a no-op gate does
not raise on a healthy payload (case A), and E1/E2 assert facts about the
alphabet rather than about the gate. **The red proof is carried in the file
behind `--demonstrate-red`, not in this paragraph**, on the convention
`_check_cells_honours_escaped_pipe.py` set: *a control that describes the bug in
prose cannot fail when the bug comes back.* The flag asserts the STRUCTURAL
claim -- every gate-dependent case went red -- rather than a hardcoded count,
which would go brittle the moment a twelfth case is added.

**AND THE RED PROOF WAS ITSELF CHECKED FOR VACUITY, WHICH IS THE THIRD LEVEL
AND THE ONE ALMOST NOBODY WALKS TO.** `--demonstrate-red` passes when the
gate-dependent cases fail. If the PLANT ever stopped working, the failing set
would be EMPTY -- and a verdict that accepted an empty set would certify a red
proof that is no longer red, while printing green. Neutralising the plant (the
disarmed stand-in replaced by a pass-through, so the gate is fully armed while
the flag still claims to be testing a disarmed one) makes the flag **REFUSE,
exit 1**. Three levels, each convicted:

    the gate refuses planted defects                 11/11, exit 0
    disarming the gate turns the control red          8 red, exit 1
    neutralising the plant makes the RED PROOF refuse         exit 1

### 48.2 THE LAW: A ZERO HAS THREE MEANINGS, AND A MATCHER'S ASYMMETRY CAN SEPARATE THEM WITHOUT READING ANYTHING

> **ABSENT, UNDRAWN, MISSED.** A count of zero from a label matcher is not one
> finding, it is three -- the control is not drawn; no chrome is drawn at all,
> so the question was never asked; or the control is drawn and the matcher did
> not recognise its label. **Banking a row on the wrong one is the over-claim**,
> and the difference is invisible in the number.

`FILTER_PANEL_JS` matches a one-word phrase by WHOLE-LABEL EQUALITY and a
multi-word phrase by CONTAINMENT. That asymmetry, built for a different reason
(keeping `connections` from matching `Connections of <a person>`), turns out to
be a DIAGNOSTIC:

    multi-word zero  -> STRONG. A decorated label would still have matched by
                        containment. The control is not among those drawn.
    single-word zero -> WEAK. Decoration alone defeats it; absent and decorated
                        are indistinguishable.

So seven of the twelve zeros are robust absences and five are unresolved, and
the wave could say which without printing one label off a page whose every row
is a third party. **The generalisable move is to read the matcher's own rules as
an instrument** rather than treating the matcher as a black box that emits
counts.

### 48.3 THE LAW: THE ACCESSIBLE COPY IS THE DANGEROUS ONE, AND THE READER BUILT FOR IT IS DANGEROUS TOO

Already known on this surface: the search card renders its proximity insight
twice and the copies differ -- the `aria-hidden="true"` visible span is
name-free and the `visually-hidden` screen-reader span carries the employer
name. **The second half is new.** `FILTER_PANEL_JS` takes
`label = getAttribute("aria-label") || textContent`, and `textContent` is
unconditional: it ignores `aria-hidden`, `display:none` and clip-styling. This
file's OWN 2026-08-30 comment already records `innerText` leaking that
clip-styled pattern, and `textContent` is strictly leakier than the thing
already shown to leak.

> Here nothing escapes -- both scripts return integers and integer arrays only,
> so it is a CORRECTNESS hazard and not a disclosure one. **But containment at
> the boundary is the last line, not the first**, and this reader fed a count a
> census row would have quoted.

**AND THE HAZARD HAS A DIRECTION, WHICH IS WHAT MADE ONE ROW BANKABLE.** Hidden
text can only ADD words to a label. Adding a word BREAKS a whole-label equality
match and FEEDS a containment match. So the hazard inflates multi-word terms and
**cannot manufacture a single-word one**. The row banked (`N 83`, `locations`)
rides the equality path; the row refused (`N 82`, `actively hiring`) rides
containment. *A hazard with a known direction is not a reason to bank nothing --
it is a reason to know which side of it your evidence sits on.*

### 48.4 THE LAW: A RACE THAT ONLY LOSES UNDER LOAD IS INVISIBLE TO A CAREFUL WAVE

`linkedin_people_search_shape` was fired END TO END three times, not only
through its readers. It returned the filter on **2 of 3** firings. The third
read a page that had drawn **45 of its 83 controls** and reported every filter
as zero.

> **THE FIRST TWO RUNS OF THIS WAVE COULD NOT HAVE FOUND THIS.** They were taken
> on a quiet box, where every reading was byte-identical at 83 controls and the
> tool looked deterministic. The race appeared only when a sibling agent's
> 7,386-test suite pinned the CPU at 100% and the render slipped past the
> navigation settle. **A wave that tidies its environment before measuring
> removes the conditions under which its instrument fails** -- and the tidy run
> is the one that banks the row with a clean story and no knowledge of the
> defect.

Two things make it a finding rather than a fright, and both are worth copying:

* **THE DENOMINATOR CAUGHT IT.** `denominators.controls_seen` read 45 against
  83. The tool's own docstring says that field exists so a changed selector is
  distinguishable from an empty page; **a half-drawn page lands in the same
  slot, and the same field separates it.** A reader with no denominator would
  have seen an authoritative "this search offers no filters".
* **THE CORRELATION IS EXACT IN BOTH DIRECTIONS.** Across every reading taken --
  two probes, two vocabularies, a quiet box and a loaded one -- the term read
  **1 on every drawn page** (controls 73-83) and **0 on every partial one**
  (controls 45), with no exception either way. That is what licenses attributing
  the zero to the clock instead of to the page; one anecdote would not have.

**A RACE IS A RATIO, SO THE INSTRUMENT TAKES A COUNT.** `--fire-tool-times N`
exists because a single firing cannot tell a race from a verdict, and the probe
prints *"TOOL FIRINGS THAT SAW ANY FILTER: 2 of 3"* rather than a pass.

*Reported, not repaired.* The fix is a wait-for-the-panel inside a shipped tool
on an admitted surface, which belongs to whoever owns it.

### 48.5 THE REFUSAL: A MATCH IS NOT A MEANING

`actively hiring` read **2**, stably, on every reading, reproduced under a
second vocabulary. It was not banked, and that is this wave's most useful
decision. Three facts convict it together and none is sufficient alone: the term
is multi-word, so it matches by containment; the reader's selector is
**unscoped** (`button, [role=...], [aria-label]` over the WHOLE document, not a
filter panel); and it is a jobs-side badge phrase on a people page, where a
filter pill should read 1 rather than 2.

> **PRESENT IS NOT MEANINGFUL.** The sibling scars are a field that read
> `4 true / 0 false` at n=4 and `9/2` at n=11, and a probe where every filter
> value returned exactly 7 rows. This is the same law arriving as a POSITIVE:
> the number came back, it was reproducible, and it still could not be
> distinguished from page chrome without reading a label -- which on this
> surface is the one thing forbidden.

### 48.6 THE CAPTURE INSTRUMENT, AND THE LAW A SHRINKING PAGE TAUGHT IT

**`scripts/_probe_how_you_match_capture.py`** -- takes the capture `J 110` and
`J 116`-`J 120` have never had. Those rows are filed as parser-only at boundary
0, which asserts a reader would find something in a panel **nobody has ever
looked at**. It parses nothing, tests no token and moves no row: a probe that
both captures the evidence and rules on it is one wave marking its own work.

Ids come from the SHIPPED search tool so no search address is invented; each
posting is opened at the `/jobs/view/<id>/` shape `readonly` admits, with
`assert_read_url` called before navigating; attach-only; closes its own tab.

**IT CAPTURES TWICE PER POSTING, AND THAT CAME STRAIGHT FROM 48.4.** If a single
reading on the navigation settle can be a reading of a shell, a single capture
can be a capture of one -- and a later wave would parse it, find nothing, and
conclude the panel is absent.

> **A SHRINKING PAGE IS NOT A DRAWING PAGE, AND THE DIFFERENCE DECIDES WHICH
> BYTES SURVIVE.** The probe originally said a difference between the two
> captures meant the page was still drawing, so the later one was the one to
> parse. Measured on the first run: **all three postings SHRANK, and hugely** --
> 860,705 to 208,904 bytes, 858,838 to 497,740, 831,707 to 178,177. A served
> document was being replaced by a lighter client-rendered one. Under the
> original rule a capture tool would have discarded a 860 KB document **on a
> guess**, and the wave that parsed the 178 KB survivor and found no panel would
> have filed a MEASURED-ABSENT that was an artifact of the capture.

So it keeps both and names neither, and its summary says in as many words that
it cannot tell which holds the panel. **The generalisable half: a capture tool
may not choose. The moment it prefers one artifact it has become a reader, and
a reader that runs before anybody has looked at the surface encodes the
expectation of whoever wrote it.** The refuted assumption stays in the
docstring rather than being deleted, because the assumption is the reusable
part.

**A DELIBERATE EXCEPTION TO THE REACHABILITY RULE, AND IT IS THE ONLY ONE IN
THIS WAVE.** The captures live under gitignored `_state/`, id-to-file mapping
beside them and never on the console. They are NOT reachable from a clone, and
that is not a defect to repair by committing them: the HTML holds employer
names, recruiter names and locations, and a job id names an employer's posting.
A raw capture of a third-party surface may never be committed. What IS committed
is the script that retakes it cheaply -- **the re-runnable instrument is the
clone-reachable evidence when the artifact itself can never be.**

### 48.7 WHAT THE WAVE MEASURED THAT IS NOT AN INSTRUMENT

* **A TOOL'S "DOES NOT CLAIM" LIST IS A WORK ITEM, NOT A DISCLAIMER.**
  `linkedin_people_search_shape` shipped saying it did not claim the address
  serves a populated page with no query. One page load settled it: 77 anchors,
  18 routing to the people vertical, `All filters` drawn. **The honest caveat
  was correct and it sat unmeasured for a day because nobody read it as a
  queue.**
* **AN EXPIRED BLOCKER'S SUCCESSOR IS A DECISION, NOT A DEFECT.** Twelve rows
  are not blocked by a missing tool, a missing address or the allowlist. They
  are behind an `All filters` press that condition 5 of the admitting ruling
  forbids. **A row whose blocker is a ruling nobody has made reads identically
  to a row nobody has worked on**, and only a firing tells them apart.
* **THE INDEX IS BUILT OVER TRACKED DOCUMENTS, SO STAGING PRECEDES
  REGENERATION.** `build_audit_index.py --write` run before `git add` wrote 199
  documents and silently omitted the new one; after staging it wrote 200. The
  guard would have caught the drift at commit time, but the ORDER is the thing
  worth writing down.
* **A COUNTER-COMMAND IN A SUPERSEDED DOCUMENT GOES STALE AND MUST NOT BE
  EDITED.** `--expect ... N=91` appears twice in the prior day's triage
  deliverable. Its claim about its own edits stays true. The successor value
  (`N=90`, total 284) is recorded in the census header's THIRD DELTA instead,
  because **a wave that rewrites the record it supersedes leaves no way to see
  that anything moved.**

---

## 49. A WALK THAT STEPS OVER THE SCREEN-READER COPY, AND THE DEFECT THAT READS FORTY-ONE (three-readers, 2026-09-21)

Two readers landed on two addresses that had been on the read allowlist for
days with nothing able to navigate to them -- census rows `N 33`, `N 54` and
`N 175`. Both surfaces are third-party dense: a company Page root draws *"a
module naming employees the operator knows"* and `/groups/<id>/` draws *"other
members' posts in full"*, both quoted from the allowlist entries' own warnings.

Deliverable: `_audit/2026-09-21-the-three-readers.md`.

### 49.1 `dom.COUNT_LINES_JS` -- SHOWN FAILING BY READING THE WRONG NUMBER

The guard is `tests/test_company_root.py`, and it runs **the shipped constant
itself under V8** over a synthetic node tree from `company_root.control_tree()`
-- node has no DOM, so the tree is supplied and the SCRIPT is untouched. A
Python re-implementation of its rules would be the second disagreeing copy this
repository already has a scar for.

THE MUTATION, applied to a COPY of the script source and never to the module:

    if (isHidden(child)) { skipped += 1; continue; }     ->
    if (false) { skipped += 1; continue; }

    shipped script     connections_at_organisation = 11 , hidden_skipped = 2
    mutated script     connections_at_organisation = 41 , hidden_skipped = 0

Forty-one is the number in the SCREEN-READER copy of the line. The fixture's
first group is shaped for this on purpose: the accessible copy is SHORTER than
the visible line and carries a different number, so the tightest-container rule
that normally protects the reading is what hands the wrong answer over once the
skip is gone. **A fixture where the hidden copy is longer would leave the skip
looking decorative**, which is how a control ends up proving nothing.

> `dom.CARD_HIDDEN_SELECTOR` HAD EXISTED SINCE THE CARD MEASUREMENT AND HAD
> NEVER BEEN WIRED TO A READER THAT ASSEMBLES TEXT. This is the first one.

**AND THE HONEST HALF, ASSERTED AS ITS OWN TEST.** The planted name reaches the
output in NEITHER build, because the return value is integers by construction.
The skip buys a CORRECT NUMBER; name-freedom is bought one layer down and does
not depend on it. Without that test somebody removes the skip believing they
have only loosened an accuracy check.

`test_the_planted_defect_anchor_is_still_in_the_shipped_script` asserts the
mutated line still occurs exactly once in the module, so the control cannot
silently become a control of nothing when the script is reformatted.

### 49.2 THE WALK SKIPS, IT DOES NOT DELETE, AND THAT IS NOT A STYLE CHOICE

The obvious implementation clones the node and takes the screen-reader spans
out of the copy. `COUNT_LINES_JS` never builds a copy: it walks and steps over
any subtree matching the selector.

Two reasons, and the second is the durable one:

* `.remove(`, `appendChild`, `insertBefore` and `replaceChild` are all on
  `readonly.JS_MUTATION_TOKENS`, and `removeChild` is on none of them --
  a removal in this script would have passed the scan **by a blind spot**.
  Section 2's rule about the array-filling method applies: the shape is
  REMOVED rather than argued for an exemption.
* A walk that skips has no shape for a future edit to turn into a real page
  mutation. A clone-and-delete does, and the scanner cannot tell a detached
  node from an attached one -- which is the documented reason
  `ANCHOR_CLASSIFY_JS` parses its control input with `DOMParser`.

### 49.3 INDEX 0 IS WHERE A SUBSTITUTED VALUE LANDS, SO INDEX 0 MUST PUBLISH NOTHING

`coerce` substitutes a refused value with `0` and counts the substitution. For
a POSITION in a closed alphabet that means garbage lands on entry zero.
`company_root.NUMERAL_SHAPES` therefore opens with `no_digit_run`, the one
class that carries no number.

    NUMERAL_SHAPES[0] == "no_digit_run"   -> a refused shape reads
                                             numeral_refused, value None

An alphabet with `plain_digits` first would have turned a value the page
refused into *trust this number* -- the flattering direction, and the one
nobody would have gone looking at. Pinned by
`test_the_substitution_default_lands_on_a_class_that_publishes_no_number`,
which drives a shape of `0` through the shipped verdict function.

**AND THE COERCION LAW IS DEPARTED FROM ONCE, DELIBERATELY.**
`coerce.counts_only` SUBSTITUTES rather than drops, because several callers
align lists positionally and dropping one entry renames every entry behind it.
A match in this reader carries its own phrase position, so dropping one renames
nothing -- and `read_company_root` drops it and publishes `matches_refused`.
The law is followed where its reason applies and departed from where its reason
does not, which is the only honest way to hold a rule.

### 49.4 A PHRASE THAT DID NOT RENDER IS NOT A COUNT OF ZERO

`company_root.COUNT_PHRASES` is **UNMEASURED** -- nobody in this repository has
opened a company Page, which `company_page.py` says in its own last line. The
reader is honest about that by construction rather than by footnote:

    reader_blind       the walk visited no element  -> about the READER
    phrase_not_drawn   the walk ran and nothing matched
    count_read         the integer

`phrase_not_drawn` carries `value: None` and says *THIS IS NOT A COUNT OF ZERO*
in its own `why`, with `elements` and `chunks` beside it. This is
`groups_page.interpret_zero`'s discrimination on a third surface, and it is why
`N 33` and `N 54` are honestly COVERED-UNFIRED: **the first live fire measures
the vocabulary as well as the count.**

A wrong phrase costs a missing reading. It cannot produce a wrong number,
because a number is published only when a phrase this package shipped matched
word-bounded in a short line; and it cannot produce a name, because no string
crosses the boundary at all.

### 49.5 AN ABBREVIATION IS REFUSED AND A DECIMAL IS NOT A GROUP SEPARATOR

Both driven under V8 over the same fixture, both coming back refused:

    "2K connections follow this company"      -> abbreviated_refused, no value
    "1.5 connections work at this company"    -> decimal_refused,     no value

The decimal branch is the one worth the register entry. Treating `.` as a group
separator -- which is the natural way to write the parser, since `,` is one --
turns `1.5` into `15`. **A wrong number that looks right is worse than no
number**, and it is the only failure mode of this reader that would have been
invisible in the payload.

Every digit test in the script is an ASCII range comparison, so the
Arabic-Indic, Devanagari and fullwidth spellings of a run are not read as
numbers at all. Same closed class `groups.py` and `company_page.py` name
character by character, arriving in the page.

### 49.6 THE OBLIGATION ON `/groups/<id>/` WAS PAID BY REUSE, AND THAT IS THE ENTRY

The allowlist entry demanded *"a shaper as strict as the search-results one"*
from whoever wrote the first reader. What makes the search shaper strict is the
vocabulary-in / index-out engine, and `anchors.py` already ships it over a
route table carrying `member_profile` at index 0 and `feed_update` -- the exact
two classes a group feed is made of.

    group_page.read_group_page  ->  anchors.read_anchors  ->  ANCHOR_CLASSIFY_JS

    new scripts injected                 0
    new vocabulary shipped into a page   0
    evaluate waiver budget movement      0 for this row

> THE STRICTEST AVAILABLE READER WAS THE ONE ALREADY WRITTEN, AND THE ONLY
> THING THAT HAD BEEN MISSING WAS A TOOL THAT COULD HAND IT A PAGE.

`tests/test_group_page.py` makes the coupling loud rather than leaving it
implicit: `route_classes_this_reader_depends_on()` is exported and asserted
against `anchors.ROUTE_CLASSES`, because a rename there turns every lifted
count into a silent zero, which is the quiet direction.

### 49.7 THE BUILDER AND THE BOUNDARY, ASSERTED IN BOTH DIRECTIONS

`test_the_bound_is_the_boundarys_own_and_the_two_are_shown_disagreeing` drives
the bound rather than restating it:

    "1" * 20 -> built, and is_read_url(that url) is True
    "1" * 21 -> refused, and is_read_url(the url it WOULD have built) is False

The second half is what makes it a coupling test rather than a tautology: it
fails the day the allowlist widens without this module, which is the exact
divergence the groups coupling test caught on its own first run.

### 49.8 WHAT THE WAVE MEASURED THAT IS NOT AN INSTRUMENT

* **THE "CHEAPEST BUILD LEFT" FOR `N 33` IS REFUSED ON THE NAME-FREEDOM BAR,
  and that is a finding rather than a preference.** Aggregating
  `linkedin_connections` by employer needs the caller to supply an employer
  NAME and match it against third-party HEADLINE text; the rows publish names
  and profile urls on purpose (`rows_are_not_redacted`), an employer is not a
  field on them, and a company name is routinely a person's name. The Page root
  answers the same row with a COUNT and no needle.
* **`ANCHOR_CLASSIFY_JS` HAS NO DOT-SEGMENT RULE**, so the group reader inherits
  the gap `search_results.py` closed for itself. Cost measured and bounded: a
  miscounted bucket, never a string, because no href it reads is returned,
  navigated to or built into a url. Named in the module docstring rather than
  left for the next reader to find, and not fixed here -- it is an edit to a
  script three other readers run.
* **A REFUSAL LIST CAN HAVE A BLIND SPOT AND THE RIGHT RESPONSE IS NOT TO USE
  IT.** `removeChild` passes `scan_js_for_mutations` while its four siblings do
  not. Reported here; the script avoids the shape entirely, so nothing rests on
  the gap being closed.

### 49.9 THE COLD REVIEW, AND WHAT IT COST THE MODULE'S OWN PROSE

An independent reviewer drove the SHIPPED `dom.COUNT_LINES_JS` under node over
adversarial trees and convicted the reader of a WRONG NUMBER in the one path
its docstring said could not produce one:

    ("", [("card", ["50 people viewed, 11 connections work here"])])
      shipped at the time  ->  value 50
      repaired             ->  value 11

`numeralOf` read the FIRST digit run in the line. `numeralNear` reads the run
nearest the MATCHED PHRASE, backwards first then forwards, both bounded by
`COUNT_LINES_MAX_NUMERAL_GAP` -- because an unbounded search is the same defect
with a longer reach, stepping out of the clause the phrase belongs to.

**THE SECOND FINDING IS THE ONE MOST LIKELY TO HAVE FIRED LIVE.** Tightest-
container-wins preferred a span holding the phrase ALONE over the parent
holding the phrase AND the count, so `<span>11</span><span>connections work
here</span>` -- an utterly ordinary stat line -- read `numeral_refused`. A
match carrying a number now beats one that does not; length is the tie-break
and no longer the rule.

BOTH ARE SHOWN FAILING BY RE-PLANTING THE OLD RULE on a copy of the source,
and `company_root.adversarial_trees()` keeps all seven shapes -- including the
two BOUNDARIES either side of the distance rule, because a rule that convicts
everything is not discriminating, it is failing.

**AND THE CLAIM IT KILLED IS WORTH MORE THAN THE FIXES.** The docstring's
"it cannot produce a wrong number" was an ABSOLUTE with a reason attached, and
the reason did not support the absolute. What replaced it names the condition
the code actually holds and says, in the same paragraph, that it is still a
rule about markup nobody here has seen.

### 49.10 A CONTROL PATH FOUR MODULES DECLARE AND NOTHING HAS EVER RUN

`read_company_root`'s `html=` parameter claimed `control_fixture()` could
"PROVE the matcher works". Measured by the same review: `DOMParser` is
undefined under plain node, the offline driver therefore always passes
`html=""`, production never passes `html` at all, and the tests touching
`control_fixture()` check the MARKUP STRING rather than a reading of it.

**IT IS NOT ONE MODULE.** `anchors.control_fixture`,
`search_results.control_fixture` and `collections_page.control_fixture` are in
the identical position -- declared, read as strings, never driven through any
JS engine by anything in the suite.

> A CONTROL NOBODY RUNS IS A COMMENT, AND A DOCSTRING THAT CALLS IT A PROOF IS
> THE CONFIDENCE-AT-SCALE THIS REGISTER EXISTS TO PREVENT.

The docstring is corrected to say what is true. The gap is REPORTED and not
closed: exercising it needs a real engine, and this wave had no browser.

### 49.11 EVERY FIELD WAS COERCED AND THE ARGUMENT WAS NOT

`reachability` and `connection_counts` both opened `dict(reading or {})` --
which RAISES on a bare int, bool or string -- while their docstrings said a
needle could not reach them. The property held for every FIELD inside the
reading and not for the reading itself: the coercion-leak class one layer
shallower than `coerce.py` was written for. No caller in the package could
reach it, which is a fact about today's callers rather than about the
function. Repaired in both modules in one edit, with a parametrised test over
ten non-mapping shapes.

### 49.12 THREE ENTRIES ABOVE CLAIMED A PROPERTY THAT HAD ONLY RUN GREEN

This register's second law is that an instrument enters only if it has been
SHOWN FAILING, and three of the assertions written for this wave stated a
property without ever being driven against the defect they exist to catch.
Each is now owed its red, planted with ``monkeypatch`` against a COPY of the
constant so no contended file is edited:

* **`NUMERAL_SHAPES[0]` must publish no value.** Swap positions 0 and 1 and a
  REFUSED shape -- the value ``coerce`` substitutes when a page answers a slot
  with a string -- reads ``count_read`` with a figure of 99. A number nobody
  read, wearing the shape of one somebody did.
* **The three `anchors.ROUTE_CLASSES` names `group_page` lifts.** Rename
  ``feed_update`` and the tally answers ZERO for it with no error, so a group
  whose feed drew reads ``ambiguous``. The quiet direction, driven.
* **The non-mapping argument.** ``dict(reading or {})`` -- the expression that
  shipped -- is run over a bare int, a bool and a planted name and raises on
  each, beside the repaired ``isinstance`` form swallowing all three.

**THE GAP IS WORTH MORE THAN THE THREE TESTS.** All three were written in the
same hour as the code they check, by the author of that code, and all three
read as rigour while standing for nothing. The cold review found two defects
in the same files and NONE of these three assertions was what caught them.

---

## 50. A CONTROL THAT HAD NEVER EXECUTED, A 6-OF-6 READING ATTRIBUTABLE TO NOTHING, AND THREE FILTERS THAT WERE DEFENDED BY AN ARGUMENT (the-fires-and-the-controls, 2026-09-21)

The wave that held the browser after section 49 built its readers. Its job was
to FIRE the three rows 49 left COVERED-UNFIRED, to drive the `control_fixture()`
paths nothing had ever executed, and to close a race in a shipped tool.

Deliverable: `_audit/2026-09-21-the-fires-and-the-controls.md`. **Nothing
banked**, and sections 50.2 and 50.5 are why that is the right outcome.

### 50.1 A CONTROL THAT HAS NEVER EXECUTED IS NOT A CHECK THAT CANNOT FAIL. IT IS WORSE.

`scripts/_probe_control_paths_live.py`. **IT NEEDS A LIVE ATTACHED CHROME
(`LINKEDIN_CDP_ATTACH=1`) AND THEREFORE CANNOT RUN ON A CI RUNNER**, which is
stated here rather than discovered later: the thing it certifies is a
`DOMParser` branch, so an engine is the whole point and there is no offline
mode to fall back to. It REFUSES to start without the attach rather than
no-opping -- a probe that silently passes on a runner certifies nothing, which
is a shape this repository keeps finding. The consequence to hold in mind is
that this certification is re-derivable only on a box with the signed-in
browser, so the register entry, not a green pipeline, is where it lives.

Four shipped modules declare a `control_fixture()`; `search_results` declares
two, so there are FIVE paths.
Every test naming one asserted on the markup **string**. The line that makes a
fixture a control -- `new DOMParser().parseFromString(html, "text/html")`
inside the shipped script -- has no implementation in node, so it had never run
anywhere.

**A check that cannot fail has at least executed.** These had not, and the
distinction matters for how you hunt them: an unfalsifiable check is found by
reading the assertion, and an unexecuted branch is found only by asking what
engine the line needs. Grep will show you the first class and not the second.

**AND THE GAP HID BEHIND A SEAM THAT WAS HONESTLY DECLARED**, which is the part
worth carrying forward. `search_results` and `company_root` already drive
shipped JS under V8, and those tests say in capitals that node has no DOM, so
`querySelectorAll` and `getAttribute` are "NOT covered below" -- the hrefs are
extracted with a *Python* regex and fed to a brace-matched pure function, and
`company_root` drives `control_tree()` rather than `control_fixture()`. Every
word of that is true and was written down. **A declared seam still leaves a
hole, and a hole somebody declared is harder to see than one nobody did**,
because the reader's eye stops at the honesty. The uncovered half was exactly
the half a fixture exists for: a fixture is a string, and the only thing that
makes it a control rather than a constant is a parser reading it.

Driven in one attached tab, navigating nowhere, all five PASS. Each carries a
planted defect and all five go RED under it, which is what makes "all four
work" a measurement rather than a shrug.

**THE PLANT WORTH THE BROWSER SLOT** is `company_root`'s: rename
`visually-hidden` on the screen-reader copy and change nothing else. The
reading moves **11 -> 41** and `hidden_subtrees_skipped` falls **2 -> 1**. That
is section 49's whole property -- the exclusion that keeps a third party's name
out of a count -- shown load-bearing in a real DOM for the first time rather
than in a synthetic node list.

**AND AN ABSENCE, CLOSED IN THE SAME COMMIT:** `collections_page` was the only
one of the four shipping no written expectation. Its test asserted the fixture
still CONTAINS the right strings -- a claim about the INPUT -- which is exactly
why the gap was invisible: nothing said what the OUTPUT had to be, so driving
it produced a result with nothing to disagree with.
`collections_page.CONTROL_EXPECTATION` now ships with `unmatched: 1`, and that
entry is the discriminating half -- five matches is also the shape a matcher
that salutes every heading makes. The partner red drives a saluting matcher and
shows it satisfying a decoyless table while failing the shipped one.

**A DERIVED EXPECTATION IS A PREDICTION THE PROBE MAKES ABOUT ITSELF; A SHIPPED
ONE IS A PREDICTION THE MODULE MAKES.** The probe read its own derivation for
one run and now reads the constant, because only the second can be contradicted
by a later edit to the module. A probe that carries the expectation is a closed
loop.

### 50.2 A PHRASE THAT IS A SUFFIX PUBLISHES A WRONG NUMBER; A PHRASE THAT MATCHES SEVEN TIMES PUBLISHES SOMEBODY ELSE'S

`company_root.COUNT_PHRASES` shipped saying *"a wrong phrase costs a missing
reading, never a wrong number and never a name."* **The second half is refuted
by measurement.**

LinkedIn draws `<entity> & n other connections follow this page`. The shipped
phrase `connections follow this page` is its **suffix**, so it matches, the
line is short, the numeral is clean `plain_digits` -- and `n` counts the
connections OTHER than the one named. Every reading is short by exactly one.

**THE DANGEROUS PART IS THE DISCRIMINATION.** `count_read` on 6 of 6 Pages with
six distinct values from 2 to 11. That is precisely the evidence this register
demands before banking -- a reader plainly selecting and not saluting -- and it
is satisfied by a reading that is wrong every time. **A row can pass the
discrimination test and still be wrong**, because discrimination proves the
reader responds to the page, not that it read the right number off it.

**AND PRESENCE WAS THE WRONG QUESTION. COUNTING CHANGED THE FINDING.** The
phrase occurs **7, 6, 5, 8, 2 and 5** times per Page -- never once -- because a
Page root draws that line for every RECOMMENDED organisation as well as for the
subject. `dom.COUNT_LINES_JS` keeps ONE best match per phrase, shortest
container winning the tie-break, and publishes it with no record that anything
competed. **The number is not attributable to the organisation whose Page was
opened**, which is a different and worse defect than being short by one. A
presence test answers "is the wording right"; only a COUNT answers "is there
exactly one thing this could be".

**AND THE CLAIM IS DELIBERATELY THE NARROW ONE.** A cross-check comparing the
published value against the candidate numbers was run and is NOT relied on: it
flattens the page into one string and so cannot reproduce the adjacency rule
`numeralNear` uses when a number and its phrase sit in sibling elements. Two of
its six rows "missed", and that is explained by the instrument rather than by
misattribution. The occurrence count alone carries the finding -- 2 to 8
candidates, one winner, no disclosure -- so the conclusion rests on a direct
measurement and not on a comparison that could be an artifact. **A weaker
instrument agreeing with you is not corroboration; it is a second thing to
check.**

**THE GUARD BUILT FOR THIS HAZARD IS STRUCTURALLY BLIND TO IT**, and that is
the entry. `company_root._verdict_for` ships a `disagreement` state for two
readings of one kind that disagree. It compares two different PHRASE POSITIONS.
This collapse is between occurrences of the SAME phrase and it happens INSIDE
THE PAGE, below the guard -- so the disagreement is resolved before Python ever
sees it. **A guard placed above the point where alternatives collapse cannot
report that alternatives existed.** Its sibling `connections work here` occurs
exactly once per Page, so the same module fails in two different ways at once,
and a repair assuming either shape would leave the other standing.

The phrase list was NOT widened: the measured line CONTAINS the shipped phrase,
so adding it breaks the module's own *no phrase may contain another* invariant,
whose stated reason is that two phrases on one line "would read as
corroboration and is one observation." Widening to bank a row is the move this
entry exists to refuse.

### 50.3 A VERDICT WHOSE POSITIVE BRANCH CANNOT FIRE

`scripts/_probe_group_feed_permalinks.py`. `linkedin_group_page` returned
`ambiguous` on 3 of 3 groups the account belongs to, over pages drawing 86, 35
and 47 anchors. `feed_drawn` is gated on `/feed/update/`; a route census finds
that route **zero** times and `/feed/` six (the nav home link).

**A verdict that cannot fire and a check that cannot fail are the same defect
seen from two sides**, and the honest branch's honest wording is what hides it:
`ambiguous` reads as a finding about three groups when it is a fact about the
route table. The tell is the DENOMINATOR -- 3 of 3, on groups whose membership
is not in doubt -- and not the verdict.

### 50.4 THE PANEL RACE: LOAD SHORTENS THE WAIT, IT DOES NOT LENGTHEN IT

`search_results.read_filters_when_settled`, and
`scripts/_probe_people_search_panel_race.py`.

`BROWSER.goto` settles on `networkidle` with a flat fallback, and its own
docstring says that is not a readiness check. **On a pinned box the settle gets
SHORTER**: the renderer is starved, fewer requests are in flight, and the 500 ms
lull arrives earlier -- against a panel that has drawn less. Reproduced under
the suite at `-n auto`: 3 of 6 firings read 45 controls and offered zero
filters. After the fix, **8 of 8 at the full 83** under the same load.

Three properties are the entry:

* **The wait uses the shipped reader's own number**, not a new selector. A
  selector on a barely-met surface is a guess that fails QUIETLY -- it times
  out and reads the half-drawn page anyway, which is the old behaviour with
  extra steps.
* **A zero is never a plateau.** Without that guard the stability rule settles
  instantly on the blind reading it exists to prevent.
* **`settled` is not `complete`**, and the payload says so: nothing knows how
  many controls the page intends to draw, so a wedged panel settles like a
  finished one. `controls_first` and `controls_last` travel with it.

SHOWN FAILING against two plants. One test passed under BOTH on its first draft
-- a wedged panel and a removed wait produce the same first/last pair -- and was
strengthened with an assertion on `polls`. **Found by planting, not by reading
it back.**

**AND THE WAIT'S OWN FIRST DRAFT WIDENED WHAT A PAGE MUST PROVIDE, WHICH IS THE
ENTRY WORTH KEEPING.** It paced itself with `page.wait_for_timeout`. Every
shipped reader in this package touches a page through `evaluate` alone, and
`tests/test_the_search_shaper_emits_no_name.py` drives the tool against a
hostile page that implements exactly that and nothing else. The call raised
`AttributeError`, the tool swallowed it into `_error`, and **three name-safety
proofs turned into `KeyError: 'denominators'`** -- a reader quietly asking more
of the page disarmed the tests that prove it publishes no name. The interval is
this loop's own pacing, not something the page is being asked to do, so
`asyncio.sleep` is both narrower and more accurate. **A new dependency on a
collaborator's shape does not fail where you added it; it fails in whatever
already stood on the narrow contract.**

**PROVENANCE, BECAUSE THE LIVE RUN PREDATES THE SHIPPED BYTES.** The 8-of-8
measurement used the `wait_for_timeout` form; the shipped form differs only in
that primitive -- same loop, constants, stop condition and payload. The re-run
on shipped bytes was attempted and blocked: six firings returned
`browser_unavailable` under load, and the serial re-measure could not follow
because port 9224 stopped answering. See the deliverable for the full statement
and for why no Chrome was started to recover it.

### 50.5 A FILTER DEFENDED BY AN ARGUMENT IS THE DEFECT. THREE IN ONE WAVE.

The transferable entry, and it convicts this wave's own instruments.

1. **A frequency filter cannot separate a name from boilerplate here.** "Publish
   only runs appearing on 3+ Pages; LinkedIn's copy repeats and a name does
   not." It published a real connection's given name on **all six**, because
   the line names one of the account's own connections and that person follows
   many Pages. **No threshold fixes it.**
2. **A route census printed the segment it promised never to print.** Two path
   segments, and `/in/<slug>/` is two segments. The docstring said the entity
   segment "is never rendered" while the code rendered it. Fixed at segment
   two; **the same class reappeared at segment one** and had to be closed
   again.
3. **The same census could not have refuted its own headline.** It bucketed
   every absolute href as `(external-or-absolute)` -- 108, 58, 70 of them --
   then concluded from the remainder that no `/feed` route exists. An absolute
   `.../feed/update/...` sat inside the bucket it never opened.

**THE COMMON SHAPE: a filter that decides what to REMOVE must anticipate what
it is removing; a filter that decides what to KEEP need not.** All three
repairs converge on the same move -- ship a vocabulary in and let nothing else
out -- which is what every reader in this package already does and what none of
these three probes did until they were caught.

**THE SELF-CHECK IS THE ENTRY, NOT THE ALLOWLIST.** `route_of` now has a
`leaks()` partner run over every rendered route **before the result is
returned**, which stops the probe rather than tidying the output. An allowlist
is an argument; a self-check is an instrument.

**AND THE SUITE CAUGHT A FOURTH.**
`tests/test_page_text_is_never_printed.py` failed the wording probe with its
own red saying *"do NOT add it here to clear the red; emit a count, a relation
or a marker."* A vocabulary-clean run is still something LinkedIn wrote. The
runs went to the gitignored `_state/` and stdout got counts. **The pinned
inventory was not widened** -- which is the only reason that guard is still
worth anything.


## 51. A LANDING IS A STRING THE SITE CHOSE, AND `scrub()` KNOWS ONLY PATHS (landed-url, 2026-09-21)

Full document: `_audit/2026-09-21-the-landed-url.md`. Base `762ec23`.

`auth.assert_not_authwall` interpolated the landed url verbatim into its
refusal, from **27 tool-facing call sites** (28 calls in `linkedin_server/`,
one of them inside `server.py`'s own local helper; 7 more in `scripts/`). That
message reaches `server._error`, which renders it through `config.scrub` --
which substitutes THIS SERVER'S OWN FILESYSTEM PATHS and nothing else.

> IT KNOWS PATHS. IT DOES NOT KNOW URLS AND IT DOES NOT KNOW NAMES.

Third instance of one law in three days. `int()` quoting its input (section
44), this, and **`scrub()` knowing only paths is the common cause of both**.

### 51.1 THE CLAIM WAS TRUE AND HAD NEVER BEEN MEASURED -- AND HALF OF IT STILL HAS NOT

Two identically worded, uncited assertions carried the premise that LinkedIn's
authwall carries the address it bounced. Both rested on a measurement of OUR
OWN refusal over a SYNTHETIC url. The evidence was on disk the whole time, in
**Chrome's own history databases** under the gitignored `_state/` -- not in any
of the project's capture files, none of which contains the string `authwall`.

    31 landing events matching AUTHWALL_MARKERS, deduplicated across five
       profile generations.  /authwall 1, /uas/login 13, bare /login 17,
       /checkpoint/ 0 -- that marker has still never fired.
    14 of them carry a predecessor resolved through `visits.from_visit`, and
       the predecessor agrees with the address inside the query 14 times of 14.
    sessionRedirect  on /authwall (camelCase)
    session_redirect on /uas/login (snake case)

**AND THE HALF THAT CUTS THE OTHER WAY. Not one measured landing carries an
`/in/<member>/` path or an organisation slug** -- every observed inner address
is `/feed`, `/messaging` or `/jobs/view/<numeric id>`. So *the authwall carries
the address it bounced* is VERIFIED and *therefore it can be a name* is
DERIVED, from LinkedIn's url grammar and from nothing on this disk. The
repository had been spelling the two as one sentence.

A raw byte scan finds 508 marker-bearing occurrences; they collapse to 31
events. **AN OCCURRENCE COUNT OVERSTATED THIS EVIDENCE BY 16x**, because Chrome
keeps the same database under `Default/` and `Snapshots/<version>/Default/` and
the profile has been copied four times.

### 51.2 THE REPAIR IS AT THE RAISE SITE, AND THE ENGINE OF `scrub()` SAYS SO

`paths.relativise_known` -- vendored, DO-NOT-EDIT, byte-compared by a test --
states in shipped text that a heuristic hunt *"would eventually eat a Naukri
API route, A URL, or a Windows drive letter"*. **A url is named there as the
collateral.** Three more reasons, in the document: there is nothing to put on
the allowlist, because the value is chosen by the remote site at the moment of
the bounce; PROVENANCE decides publishability and a sink sees only text, so
`/company/<id>/` assembled by this package and `authwall?sessionRedirect=...`
chosen by LinkedIn are the same shape with opposite verdicts; and `scrub` is
the one boundary every failure funnels through, which makes it the
highest-blast-radius edit available to a wave that cannot open a browser.

    WHAT TRANSFERS FROM THE COERCION FINDING IS THE OBSERVATION -- A VALUE
    REACHES A CALLER THROUGH ERROR TEXT -- AND NEVER THE REMEDY.

`linkedin_server/landing.py` is the one home, so the class closes for functions
nobody has written yet rather than by a 28th local fix. Everything it emits is
a literal it declares, an integer or a boolean. Its most useful field is
`bounced_from`: the route CLASS of the address the landing says it bounced
from -- *you were bounced off a company page* is the diagnosis, and WHICH
company page is the leak.

### 51.3 THE CONTROL WAS INVERTED, NOT DELETED -- SHOWN FAILING

`tests/test_company_root.py` shipped a test driving the SHIPPED function and
asserting the slug DID reach the caller. **It went red on the first run of the
repair, which is the leak-closed proof arriving as a failure.** It is inverted
rather than deleted: deleting it would remove the only test that ever
demonstrated the defect.

The inverted assertion may not be satisfiable by an empty result, so it checks
the absence AND requires the refusal to still name its surface, say an authwall
happened, and carry `bounced from company_page`. Beside it, a control hands
that same assertion the pre-repair message verbatim and requires it to convict.

`scripts/_check_the_landing_guard_can_fail.py` restores the refusal that
ACTUALLY SHIPPED at `762ec23`, at every binding, and prints how many it
replaced -- 2 leak of 2 driven. **The part worth keeping is the third line of
its output**: `writes.py` imports the function INSIDE a function body, which
re-resolves from `auth` at call time, so it has no module attribute to set. A
control counting only attributes would have reported it as a binding it failed
to reach, which reads exactly like a hole. The style is parsed, not guessed.

**ONE ASSERTION IN THE FIRST DRAFT WAS WRONG AND THE TEST CAUGHT IT.** It
forbade the string `sessionRedirect` outright, while the descriptor names that
parameter on purpose -- from a closed declared set, because a parameter name is
LinkedIn's vocabulary and not a third party's text. It is now
`sessionRedirect=`: the ASSIGNMENT, because a value follows it.

**AND THERE WAS A SECOND CONTROL, IN A FILE NOBODY HAD MENTIONED.**
`tests/test_tools.py` asserted `AUTHWALL_URL in result["message"]` **across six
tools** -- the same claim as the one above, made about six different surfaces,
found only by running a wider slice of the suite than the wave's own files.
Inverted the same way and with the same anti-vacuity requirement: the refusal
must still say `signed-out wall`, name the matched marker, and carry the
`describe_shape` reading. **An absence assertion on its own passes on a refusal
that says nothing**, which is precisely the trap laid by flipping an assertion
to an absence.

### 51.4 FOUR SHIPPED GUARDS FIRED ON THIS WAVE'S OWN OUTPUT, AND NONE WAS DEFUSED

FOUR, once the reachability probe was written. Three in one line each,
and the taint rule below at length:

* **`test_no_committed_identity`** refused three files for a MADE-UP four-digit
  company id used to illustrate an argument. The rule is on the SHAPE because a
  reviewer cannot tell an invented id from a real one; it is now the suite's
  own `SYNTHETIC_IDS` entry.
* **`test_an_outage_is_never_filed_as_an_absence`** refused this wave's new
  census script, and it is the entry in section 51 worth re-reading. See 51.7.
* **`test_probe_controls_are_never_decorative`** refused the reachability
  probe, which computed twelve negative controls and two hunt controls,
  printed them, and returned 0 whatever they said. Its own message is the rule
  -- *branch on its result, do NOT add the site to the baseline to clear the
  red* -- and that is what was done.

**AND ONE HONEST GAP:** the EXACT-VALUE identity gate was verified ARMED (it
reported examining staged files against 218 spellings) but was not shown
FAILING, because constructing a positive control means putting a value from the
operator's real gitignored wordlist into a staged file -- the thing the gate
exists to stop. The SHAPE half was shown failing, on this wave's own files,
without anybody arranging it.

### 51.4a THE TAINT GUARD, AND THREE OF THE FOUR ANSWERS WERE DODGES

The first repair logged the descriptor as well as raising it, and
`test_no_navigation_derived_value_reaches_an_output_sink[auth.py]` went red:
the value IS derived from the landing, and a logger call is one of that rule's
sinks. The guard is right about the taint and the value is still safe.

| response | verdict |
|---|---|
| declare it in `KNOWN_TAINTED_OUTPUT` | REFUSED -- a false claim in a safety ledger |
| move the log into `landing.py` | REFUSED -- same value, invisible to a per-module engine |
| rename the variable | REFUSED -- it IS derived |
| log the surface and nothing derived | TAKEN |

The sanctioned route is an entry in `_SANITISERS`, and it is left as a named
next step rather than taken -- see 51.6.

### 51.5 THE SWEEP, AND THE LAW THAT DECIDES EVERY "NAMED" ROW

`scripts/_census_message_interpolations.py` (AST): **292 message sites in 24
modules, 539 interpolated sub-expressions**; the naive grep finds **18 lines**.
**All 88 LOG sites have no f-string anywhere** -- the format string is a
constant and `logging` interpolates, so `logger.info("landed on %s", url)`
reaches a log record with the url in it and no grep for `f"` can see it.

**THE INSTRUMENT PRINTS A SUBJECT DIGEST BECAUSE OF THIS WAVE.** Its first run
and every run after it disagreed, from a byte-identical instrument: the repair
was landing in the same worktree while the census ran. *A count over a tree
somebody else is editing is a reading with a timestamp, not a fact about the
codebase.* It now counts HEAD and the working tree separately and prints both.

21 sites examined: **7 repaired, 13 named, 1 not an address at all** -- a
regex, `dom.JOB_HREF`, that spells `href`. The census's own shortlist
is 19, and **the two it cannot see are both this wave's repairs** -- one
interpolates a name carrying no address token, which a source-text rule cannot
reach; the other BUILDS its message in a helper and returns it, so the field
assignment that publishes it holds a Call rather than a built string. Both
limits are stated in the guard rather than left to be discovered. The law:

> RETURNING PAGE TEXT CAN BE A CONTRACT. RAISING A `ValueError` THAT QUOTES
> PAGE TEXT IS NOBODY'S CONTRACT.

restated one class over: **a message is never a contract; a field can be.** No
tool declares "my refusal names the landing", which is why that string had no
defenders. `out["profile"]`, `out["company_url"]` and `source_url` are declared
publications, and `tests/test_the_source_url_split_was_never_ruled.py` already
governs the last per site while explicitly refusing a reflexive wrap.

**AND THE AST CENSUS MISSED ONE.** It reported 3 sites in
`writes._assert_landed_on_target`; there are four, and the fourth `raise`'s
argument is a BinOp of a JoinedStr and an IfExp. Found by running
`grep -n "{landed"` against the instrument's own output. An AST census is a
better instrument than grep in both directions and is still an instrument;
running the cheap disagreeing check is what caught it. Repaired, and it now
reports all four -- **the number moved because the instrument got better,
which is the only honest reason a number may move.**

### 51.6 FOUR THINGS LEFT OPEN, EACH MEASURED

**1. `ExtractionFailedError.url` IS PUBLISHED WITH NO SCRUBBER AT ALL.**
`server._error` scrubs `message` and `hint` and passes `url` through raw. 20
sites feed it: 12 in `dom.py` hand it `_url_of(page)` -- the live page url read
at the moment of the raise -- plus one `require_rows` parameter and 7 in
`server.py`. **DRIVEN OFFLINE against the shipped code: 12 of the 12 `dom.py` sites reached
their own raise -- asserted from the TRACEBACK, since three of those readers
can raise the same class from a neighbour's site -- and all 12 published the
planted slug verbatim at `$.url`.**

**REACHABILITY THERE IS STRUCTURAL, AND MY OWN FIRST ATTEMPT MEASURED NOTHING.**
A double that answers empty reached none of them, and that is a fact about the
double: every site is `try: await page.evaluate(<script>) except Exception:
raise ...(url=_url_of(page))`. *The guard is on the CALL, not on the ANSWER* --
a page that answers empty has RETURNED and walks past the `except`. So no empty
answer of any shape can reach these raises, and any evaluate failure can, which
makes each one reachable by construction. The honest limit: that is CODE-LEVEL
reachability, not proof that a live bounce makes `evaluate` raise.

**A REMEDY SCOPED TO `_url_of(page)` WOULD MISS SEVEN MORE SITES** feeding the
same unscrubbed field -- `require_rows` from two `server.py` call sites, and
five `server.py` raises. **AND `url` IS NOT THE ONLY CHANNEL:** a second needle
planted only inside the exception `evaluate` raised landed at `$.message` in
all 12 drives, because every one of those messages interpolates `{exc}`.
**The asymmetry is the finding**: the SUCCESS-path twin of this
value has a standing fourteen-row per-site ruling, and the FAILURE-path field
has none, on the same value in the same function, reached exactly when the page
was NOT what was expected. It needs a ruling and a measurement, not an edit.

**2. THE TAINT ENGINE HAS TWO LAUNDERING CONSTRUCTS AND ONE IS NEW.** Measured
against the shipped `output_violations` with synthetic modules:

    print(landed)                                          CAUGHT
    lines.append("..." + landed); print(join(lines))       NOT CAUGHT
    lines = lines + ["..." + landed]; print(join(lines))   CAUGHT
    returned in a dict, printed by subscript elsewhere     NOT CAUGHT
    returned in a dict, printed by bare name elsewhere     CAUGHT

The dict-subscript row is already recorded in
`scripts/_probe_compose_file_inputs.py`'s own comment. **The `.append` row is
recorded nowhere, and the rebinding form being CAUGHT is what localises it:
MUTATION IS NOT ASSIGNMENT** -- the same shape as the hole `_bindings` records
learning once already about iteration. `scripts/_probe_file_inputs_live.py`
sits in it, printing a landed url with an empty `KNOWN_TAINTED_OUTPUT` entry.
**AND THE LEDGER CANNOT RECORD WHAT THE ENGINE CANNOT SEE**: that guard asserts
`found == declared` by equality, so the undeclared site cannot be declared, only
fixed.

**3. THE 89 `{exc}` SUB-EXPRESSIONS ARE ALL UNDER A HANDLER THAT CATCHES
ANYTHING** -- resolved to the lexically innermost `except` that binds the name:
86 `except Exception`, 3 `except OSError`, 1 `except ExtractionFailedError`. A
THIRD PARTY composes that text, which is the one case where this package has no
say in what it says. For the navigation site that matters most, measured
OFFLINE from the shipped Playwright driver source -- the only route open to a
wave with no browser -- both failure templates interpolate `goto`'s own
argument and not the landing:

    progress2.log(`navigating to "${url3}", waiting until "${waitUntil}"`)
    throw new NavigationAbortedError(loaderId, `${errorText} at ${url3}`)

Two templates out of a bundle, read rather than driven. It does not clear the
other 87.

**4. THE SANITISER CERTIFIER CANNOT LOAD A `linkedin_server/` CLAIMANT.**
`tests/test_a_sanitiser_earns_its_entry._module` resolves every claimant as
`REPO / "scripts" / filename`, while its `_claimants()` scans `_python_files()`
-- **46 files of which are in `linkedin_server/`**. Measured:
`_module("landing.py") -> FileNotFoundError`. A claimant there is DISCOVERABLE
by the enumeration guard and UNLOADABLE by the demonstration guard, so a
`linkedin_server/` function named `_redact`, `_shape_of` or `_relation` would
fail the first and crash the second. No such claimant exists yet, which is the
only reason nobody has met it.

### 51.7 THE ENTRIES

| path | shown failing by |
|---|---|
| `linkedin_server/landing.py` | shipped code |
| `tests/test_landing.py` | three inline controls: a describer that quotes its input, one that answers in prose, and a descriptor that keeps the landing -- each convicted by the same alphabet predicate the real tests use |
| `tests/test_company_root.py` (inverted control) | the pre-repair message, verbatim, convicted by the same assertion |
| `tests/test_tools.py` (inverted control, x6 tools) | it was RED on the repair before it was inverted, which is the same demonstration arriving as a failure |
| `scripts/_check_the_landing_guard_can_fail.py` | the refusal that shipped at `762ec23`, rebound at every binding, 2 of 2 leak |
| `scripts/_probe_dom_error_url_field.py` | 12 readers driven, 12 reached, 12 publishing the plant -- and 12 NEGATIVE controls, a double that raises for no script, every one of which returned without raising. **AND A FOURTH SHIPPED GUARD FIRED ON IT: `test_probe_controls_are_never_decorative` caught this probe computing every one of those controls, printing them, and returning 0 whatever they said.** It now REFUSES to let its report stand -- `_controls_that_did_not_hold` returns a list of named failures and the exit code branches on it; shown both directions, exit 1 under a planted blind walker and exit 0 restored. Its message is the rule that was followed rather than dodged: *branch on its result, do NOT add the site to the baseline to clear the red*. `reached` is asserted from the TRACEBACK because three of these readers can raise the same class from a neighbour's site, so "the right exception came out" is not the measurement |
| `scripts/_census_message_interpolations.py` | prints its own grep contrast. **THREE defects. The worst was found by a SHIPPED GUARD, `test_an_outage_is_never_filed_as_an_absence`: two handlers answered an unreachable version-control tool with `""` and `{}`, which turns an OUTAGE into an ABSENCE in the direction that FLATTERS THIS CENSUS'S OWN THESIS -- with the tool gone the table prints a naive-search count of ZERO beside 292 AST sites, the strongest possible evidence for "a text search cannot see this class", measured from nothing. Both now raise `CensusOutage`, shown failing by running it with the tool off PATH; the search handler separates "matched nothing" (exit 1, a real reading) from an outage by return code. The other two were found by running the cheap disagreeing check rather than by reading it**: a shortlist that missed a fourth `{landed!r}` site (found by grepping its output), and a contrast table whose visible rows summed to 288 against a printed TOTAL of 292 (found by running the grep independently -- four lines in three modules the table suppressed as "agreeing" and never named). A printed total the visible rows do not reach invites a reader to trust a row that is not there; the suppression is now stated and counted in the output |

---

## 52. A REFUSAL NOBODY RULED HID A LEAK FOR AS LONG AS IT STOOD (the-ungrantable-readers, 2026-09-21)

Full working: `_audit/2026-09-21-the-ungrantable-readers.md`.

### 52.1 THE SHAPE, BECAUSE IT IS NOT ABOUT GRANTS

`tests/test_readers_emit_no_page_string.py` refused to build a `WriteGrant` and
wrote the refusal into the baseline as *"policy, not capability; see
GRANT_REFUSAL"*. The citation pointed at the constant making the claim, and
nothing outside it had ever ruled on the question.

Five readers were NOT-DRIVEN behind it. **22 of the 52 sites in this
repository's own hazard bucket** (`scripts/_census_page_coercions.py`) live
inside those five -- and that census closes by naming this exact guard as the
thing that settles which of them leak. It could not. One of them did:
`writes._recipient_gate` raised `ValueError: invalid literal for int() with
base 10: '<a page-chosen value>'`, forty lines below its own docstring's
promise not to print that value because it is somebody's name.

**A REFUSAL THAT CITES ITSELF IS NOT A RULING, AND THE COST IS MEASURED IN THE
CHECKS IT KEEPS FROM RUNNING** -- not in the thing it declines to do.

Three measurements retired it, none of them an argument: an AST walk showing
the four gates hold no page action and no grant door; `tests/test_writes.py`'s
own `_bare_grant`, which has built these objects all along and says why that is
not a way round `mint`; and `writes.Observation`'s docstring, which declares a
hand-built observation inert because `_record` is the only writer of
`_OBSERVED`.

### 52.2 THE TWIN THAT DOES NOT LEAK IS WHAT MAKES THE MEASUREMENT CREDIBLE

`_typeahead_gate` holds two lines of the same shape and is CLEAN.
`read_typeahead_options` builds its `total` and `matches` from
`await page.locator(...).count()` -- Playwright-typed, and a document cannot
make a `count()` answer with a string. `read_selected_recipients` returns
`dict(await page.evaluate(...))` unshaped. **Same two lines, different hazard**,
which is `tests/plantedpage.py`'s fidelity rule holding under a third
independent test and the reason the harness convicted one twin rather than
painting both red.

### 52.3 THE RED-PROOFS WERE RUN WITHOUT MUTATING THE LIVE TREE

Required by this register's own rule, and the routes were: rebinding
`coerce.as_count` in memory to restore `int(value or 0)` -- the line that
shipped -- and loading a pytest plugin from a SCRATCH directory with `-p` to
stub the harness's own helpers. No tracked file was edited to prove anything,
so no concurrent wave's uncommitted work was ever inside a restore window.

### 52.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/refusinggrant.py` | `refusal_failures` convicts four objects each lacking exactly ONE of the four refusals -- a live token, membership of `writes._GRANTS`, an unexpired TTL, `consumed=True`. Stubbed to `return []`, the in-suite control goes red |
| `tests/test_the_harness_grant_cannot_authorise_a_write.py` | two mutations by scratch plugin: `refusal_failures -> []` reds its own control; `grant_for` replaced with a plain live `WriteGrant` reds all 13 parametrised actions |
| `scripts/_check_the_refusing_grant_can_fail.py` | five sections, each red then green. Section 2 is the one worth reading: it neutralises `writes.writes_enabled` IN MEMORY (never the environment) so the doors refuse the grant for ITS OWN reasons, and its CONTROL is `consume()` ADMITTING a registered fresh grant -- without which a refusal below proves only that the flag is off. It counts a reached browser call as a FAILURE |
| `linkedin_server/writes.py` `_recipient_gate` | the shipped `int(reading.get("total") or 0)`, restored by rebinding `coerce.as_count`: `returns_text -> leaks -> returns_text` |
| `tests/test_readers_emit_no_page_string.py` (anchor rule) | a generic synthetic string for `anchor` leaves `save_job` and `unsave_job` raising `ExtractionFailedError` before their readings -- 2 of 13 branches unmeasured while the reader reports driven |
| `tests/test_readers_emit_no_page_string.py` (url rule) | the generic string is refused by `readonly.assert_read_url` BEFORE `_load` runs a line, and the baseline recorded that as `raises WriteAttemptError` -- a reason describing the harness while reading as the write module refusing |

### 52.5 WHAT IT DOES NOT COVER

`observe` and `preview` stay NOT-DRIVEN and their refusal is REAL, measured
rather than assumed: with the flag neutralised in memory, all 13 sanctioned
specs reach `page.goto` and are refused by the double. Lifting the flag would
not drive them. Five hazard coercion sites sit inside driven readers and never
execute on the planted page; they are listed in the audit document rather than
counted as covered.

---

## 53. THE DENOMINATOR NOTHING WAS HOLDING, AND A COMPLETION FIGURE THAT REFUSES (what-100-percent-means, 2026-09-21)

`stated rows 704` is the number under every completion figure this repository
publishes. As a standalone number it appears in 15 tracked documents
under `_audit/` and in two module docstrings -- a figure the guard COMPUTES
rather than carries, because the first draft wrote 21 from a substring grep
and was wrong by six.
**No shipped test asserted it.** Every wave was asked to check it by hand,
which is the condition an invariant is in immediately before it stops being
true -- and this census has twice lost rows exactly that way, `XR` (23 rows,
a fortnight) and `CANNOT-DELIVER` (2 rows, through the freeze the number 409
rests on).

### 53.1 WHY THE EXISTING GUARDS COULD NOT DO IT, MEASURED RATHER THAN ASSUMED

`tests/test_census_rows_carry_a_state.py` inspects **706** rows against the
counter's **704** -- the two extra are its own `DECLARED_STATELESS` pair. So it
is not a coverage gap: **every counted row was already being inspected.**
Neither it nor `test_state_cell_dialects_refuse_loudly.py` COUNTS, and looking
at a row one at a time is a different question from asking how many there are.
A row added with a perfectly well-formed state cell passes both and moves the
denominator in silence. Demonstrated, with both neighbours run and shown
staying green.

### 53.2 THE PIN IS AN ID SET, NOT A SCALAR, AND THE REASON IS THE FAILURE TEXT

A scalar can say `704 -> 705` and nothing more, after which somebody diffs
592 KB of markdown to find out which row. The pin carries the ID SET with
multiplicity (`DUPLICATE-ROW-IS-MARKED-NEVER-DELETED` makes a set wrong the
first time that ruling is exercised), so the guard names the delta itself --
and DISCRIMINATES a row DELETED from its slice from one still sitting there
whose state cell has stopped being readable. Those two need opposite fixes and
this repository has twice paid for reporting them alike.

**IT PINS THE POPULATION, NEVER THE ADJUDICATION.** A row moving GAP ->
COVERED-PROVEN does not fire it. Several waves move rows daily; a guard firing
on each would be switched off within the week.

### 53.3 THE THIRD LEG NOTHING ELSE HAS: THE VOCABULARY

Widening `count_census_states.STATES` makes previously-invisible rows countable,
so **the denominator moves while every census file stays byte for byte the
same.** That has happened twice, both times correctly, and both times the
counter's docstring demanded a receipt nothing enforced.

### 53.4 THE COMPLETION INSTRUMENT, AND THE DEFECT ITS OWN CONTROL FOUND IN IT

`scripts/census_completion.py` prints the decomposition -- surface,
denominator, adjudicated-vs-delivered, and what remains split by what would
unblock it. **Its first version was wrong and demonstration C convicted it.**
With a row's state rewritten to a word outside the vocabulary, it printed a
complete and entirely plausible set of percentages over 703 rows: the row left
numerator and denominator together, so nothing looked odd. Its control compared
the walk against `enumerate_gap_rows`, and **the two share the parse by
design**, so the check could not see it. The repair is the coupling: the
instrument now consults `tests/census_row_pin.json` -- the only record of the
population NOT produced by that parse -- and REFUSES rather than publishing a
figure over a denominator nobody agreed to. A warning above the numbers would
have been the worst option available: the numbers get quoted, the warning does
not.

### 53.5 WHAT IT REFUSES TO DO

It does not classify blockers by their names. `scripts/classify_surface_blockers.py`
records what that costs -- 186,629,988,917,605 subsets fit the three integers a
name-based split once published. Every division is either computed by a shipped
instrument or is an ENUMERATED list of row ids from a named document, and each
line says which. It invents no schedule and prints no duration.

### 53.6 A CONTROL WHOSE FIXTURE IS FOUND AT RUNTIME, AND WHY

`_check_census_completion_can_fail.py` first hardcoded `N 33` and died on its
first run: a sibling wave had banked that row hours earlier. A control naming a
census row by id rots continuously, and rots into a FALSE ALARM somebody has to
diagnose. It now SEARCHES for a row matching the shape it needs, ASSERTS one was
found, and PRINTS which it chose -- so a census with no such row left fails
loudly instead of passing vacuously.

### 53.7 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_the_census_row_total_is_pinned.py` | `scripts/_check_the_census_row_pin_can_fail.py`, three ways on real census rows in a scratch copy: a row ADDED (`ADDED N A16`, total 704 -> 705), a row DELETED (`DELETED J 1`, 704 -> 703), and a state rewritten outside the vocabulary (`UNREADABLE J 1` -- the discriminator, naming the row as still present). Each demonstration also RUNS the cell-shaped neighbour and asserts what it does: green for the first two, red for the third. That is what turns "shown failing" into "shown catching something nothing else catches" |
| `scripts/pin_census_rows.py` | refuses to write a pin while any dialect is open, since a pin taken then freezes a denominator already short by that row |
| `scripts/census_completion.py` | `scripts/_check_census_completion_can_fail.py`: a state change (5 pinned figures move at once, all named), a DIRECTION change (the bucket split moves and the headline figures do not -- the leg proving the decomposition is measured, not decorative), and an unreadable state (it REFUSES). **The third demonstration failed against the instrument's first version and is the reason the pin is consulted at all** |
| `tests/census_row_pin.json` | not an instrument -- it is the datum the two above read. Its integrity is asserted by the literals `PINNED_ROW_TOTAL` and `PINNED_SLICE_ROWS`, which a human must edit, so `--write` on a broken tree cannot quietly green the suite |

### 53.8 NOT AN INSTRUMENT, RECORDED SO NOBODY BUILDS IT AGAIN

**A three-way blocker classifier keyed on blocker NAMES.** The wave wanted one
and did not ship it. `_audit/2026-09-20-the-contingent-writeoffs.md` s3.1 is the
precedent: a five-way split published as counts from an uncommitted classifier,
whose own limits section admits the class *"is a guess about names, not a
measurement of reasons"*. The bucket sizes in `census_completion.py` are
therefore either shipped-instrument output (the R/W direction split) or
enumerated row-id lists from named documents, and bucket 3 is printed as an
UPPER BOUND with the missing measurement named: a per-row ADDRESS run through
`readonly.is_read_url`. The census records addresses in prose, not in a column,
so no instrument can take that measurement today.

---

## 54. A WALK THAT CANNOT SEE A CONSTRUCT CANNOT REPORT IT MISSING (dict-literal-exclusion, 2026-09-21)

**Registered 2026-09-21.** Full record:
`_audit/2026-09-21-the-dict-literal-exclusion.md`.

`scripts/_census_message_interpolations.py` declared, in its own docstring and
in section 9 of its generated report, that it did not count *"strings built
into a `dict` LITERAL"*. An honest declaration, and the zero it produced for
that construct was still a fact about the walk rather than about the package.

### 54.1 AN EXCLUSION IS RARELY ONE CONDITION, AND THAT IS WHY IT SURVIVES

Three mechanisms, each sufficient on its own: no `visit_Return`/`visit_Dict`
entry point; `_record_field`'s `isinstance(t, (ast.Subscript, ast.Attribute))`
target gate, which drops a dict bound to a plain name; and `_decompose`
answering `None` for an `ast.Dict`. **Lifting any one alone changes nothing,
and the resulting measurement looks exactly like the construct being absent.**
A partial lift was demonstrated failing before the real one shipped -- see
52.3.

    WHEN A REPAIR TO AN EXCLUSION MEASURES NO CHANGE, COUNT THE MECHANISMS
    BEFORE BELIEVING THE ZERO.

### 54.2 A DELTA IS NOT A FINDING. A TWIN IS.

The lift moved the census from 311 sites / 558 sub-expressions / 19 shortlisted
to 480 / 792 / 37, and the size of that delta argued for nothing. What decided
it was one pair: `shape.parse_person_card` writes
`out["profile"] = f"https://www.linkedin.com/in/{slug}"` and
`shape.parse_connection_card` RETURNS the same expression under the same key
inside a dict literal. The first had carried a written verdict in
`tests/landing_interpolation_baseline.json` since that file existed; the second
was invisible to every guard. **Look for a construct the codebase spells two
ways. If one spelling is governed and the other is not, the exclusion is an
accident regardless of how large or small its delta is.**

**AND PRICE IT IN THE RIGHT DENOMINATOR.** The residual that deferred this
priced it at *"+124 sites ... a wave and not a line"*. The consuming guard
admits only SHORTLISTED sub-expressions, so site count costs it nothing; and
its `verdict_for` decides `WITHHELD` and `SERVER_CONSTRUCTED` from the code
before any ruled table is read. Actual cost: 18 baseline rows, 13 verdicted
automatically, **5 needing adjudication across 3 functions**.

### 54.3 SHOWN FAILING

`scripts/_check_the_dict_literal_walk_can_fail.py` -- three arms, each driven
red and green in one process, 1.6s.

| arm | mutation | the red it produced |
|---|---|---|
| the walk sees both `server._error` renderings | delete `visit_Return` and `visit_Dict`, i.e. restore the pre-2026-09-21 walk | `the walk cannot see rendering_one, rendering_two` |
| the same, narrowed to `return`-valued dicts only -- mechanisms 1 and 3 lifted, 2 left. **Run against the pre-lift measurement harness, not this script**, and recorded in the audit's section 5.3 because that harness was not kept | run the widening at scope `return-only` | `THE WIDENING DOES NOT WORK: the widened walk still cannot see rendering_one` |
| the `ast.Constant` pre-skip in `_offer_dict` is behaviour-preserving | widen the skip to swallow a `JoinedStr` | `the pre-skip is NOT behaviour-preserving: 1 row(s) with it, 2 without` |
| `_segment` equals `ast.get_source_segment` | drop the first character of every segment | `errors.py: disagreement at line 1 on Expr` |

The arm subject carries THREE NEGATIVES the walk saw before the change. A walk
that had simply stopped returning anything would otherwise be
indistinguishable from one that had gained the construct, and each arm reports
`THIS SCRIPT IS BROKEN` rather than a pass when its own subject goes empty.

`--narrow` on the same script prints the counterfactual over the real package
-- the current walk beside the same walk with the entry points removed -- so
the before/after stays re-derivable at any later revision, and a delta
collapsing toward zero means somebody re-narrowed the walk.

### 54.4 THE PERFORMANCE DEFECT THE WIDENING EXPOSED, AND A CLAIM ITS AUTHOR GOT WRONG

Widening took the walk from 22.1s to 59s. The first explanation was written
into a source comment before it was profiled and was wrong. cProfile over one
module: `ast.get_source_segment` re-splits its whole `source` argument on every
call, and on half a megabyte of `server.py` that was **12 of 16 seconds**. The
cost predated the widening entirely; the narrow walk paid it at half the call
count and nobody had looked.

Repaired with a per-text line cache and a local slice, **proven equal to the
stdlib over 65672 located nodes of the whole package with 0 disagreements**,
plus a synthetic multi-byte subject in the control, because this repository is
strict-ASCII and **no real module can exercise the byte-offset path a
reimplementation breaks on**. Result: 4.6s, faster than the narrow walk it
replaced.

    A REIMPLEMENTATION OF A STDLIB FUNCTION IS A LIABILITY UNTIL IT IS PROVEN
    EQUAL -- AND THE CASE THAT BREAKS IT MAY BE ONE YOUR CODEBASE CANNOT
    SUPPLY, SO BUILD IT.

### 54.5 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/_check_the_dict_literal_walk_can_fail.py` | three arms, three mutations of its own, verbatim reds in 52.3. Each arm also fails loudly when its own subject is empty rather than reporting a pass |
| `scripts/_census_message_interpolations.py` (the dict-literal entry points) | mutation 1 removes them and the walk goes blind to both `server._error` renderings while still seeing the three negatives |
| `tests/test_no_message_publishes_a_landing.py` (the three new rulings) | the three table entries were removed in process and the guard's own test functions called directly: **5 rows, 5 reds**, each naming its site, plus `test_the_subject_set_has_not_silently_changed` firing from the other direction on `PUBLISHED_BY_CONTRACT -> UNRULED`. 44 passed with them restored |

---

## 57. BUCKET 3 GETS ITS ADDRESS COLUMN, AND A CHECK THAT ASKS THE GATE AGAIN (bucket3-addresses, 2026-09-23)

**Registered 2026-09-23.** Full record:
`_audit/2026-09-23-bucket3-addresses.md`. Numbered 57 rather than the next
integer on purpose: sibling waves forked from the same master read 54 as the
maximum, and the next integer is the one they will all take.

Section 53.8 left bucket 3 of `scripts/census_completion.py` printed as an
UPPER BOUND with its missing measurement named: a per-row ADDRESS run through
`readonly.is_read_url`, which no instrument could take while the census kept
addresses in prose. `_audit/_census/read-addresses.tsv` is that column, one line
per bucket-3 row, and the measurement is taken: of 67 rows, 33 sit on a page the
boundary admits, 24 on one it refuses, 10 carry no address at all -- and 5 have
nothing between an admitted page and a reader but the reader. **[Later on
2026-09-23: 4 while a standing ruling held `M M49`'s messaging page, and 5
again after the operator lifted it at 18:15; section 60. 1 after the live
readers wave gated four of the five PRESS or RULING, 12 on the census-cleanup
branch after the calls registered that evening re-gated seven RULING rows to
READER, and 8 of 66 where the two met; section 60.6.]**

### 57.1 THE PLANT THAT MATTERS IS A CONSISTENT ONE

A row whose class contradicts its own recorded verdict is caught by the table's
vocabulary checks without asking anything. The plant only the live boundary can
catch is a row rewritten CONSISTENTLY -- class, verdict, refusal kind and gate
all agreeing with each other, and all untrue. Both directions are planted
(an ADMITTED row made a tidy REFUSED, and the reverse), and each is convicted by
the re-drive and by nothing else.

    A TABLE OF VERDICTS IS CHECKED BY ASKING THE GATE AGAIN, NEVER BY ASKING
    THE TABLE WHETHER IT AGREES WITH ITSELF.

### 57.2 THE IMPORT THAT HAD TO BE LAZY

`census_completion.py` imports the checker to count the table, and
`scripts/_check_census_completion_can_fail.py` runs `census_completion.py`
inside a copy of `scripts/` and `_audit/_census/` that carries no
`linkedin_server` package. A module-level import of the boundary would have
crashed the control run of every demonstration. The boundary is imported inside
the three functions that drive an address; the parse, coverage and split
functions stay pure, and the completion figure counts the table without
re-driving it.

### 57.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/check_read_addresses.py` | `tests/test_read_addresses.py`: twelve plants into a COPY of the real table -- the two consistent ones above, a missing row, a row that left the bucket, a duplicate, a moved direction cell, a wrong refusal kind, a wrong `also_driven` verdict, a class contradicting its verdict or its refusal, an off-alphabet gate, an addressless row with no reason -- each red AND naming its row; a table that does not exist, reported as a named problem rather than a traceback; four more that break the SOURCE column (a missing file, a missing `::SYMBOL`, a missing census row, prose where a path belongs), since a citation here rots into a plausible wrong answer rather than a dangling one; a boundary monkeypatched to admit everything, named by the control; and green on the real table with the population asserted equal to the table's keys |
| `scripts/census_completion.py` (the bucket-3 split and its six `b3_` pins) | `scripts/_check_census_completion_can_fail.py` demonstration B, unchanged: a still-GAP write row moved to R enters the bucket with no line, the split is WITHHELD rather than zeroed, and all six `b3_` pins report nothing to check. `tests/test_read_addresses.py` also plants a table missing a row and asserts `report()` returns no `b3_` figure at all |

### 57.4 DECLARED DISPOSABLE

The one-shot scripts this wave ran from its scratchpad -- the generator that
first wrote the table, the three-row drift control, the cross-check of every
address the rows' own census cells name, and the offline press-condition
runner -- are declared disposable. Everything they measured is re-derived by
the checker on every run or recorded with its result in the audit.

## 58. ONE LINE, OUT AND BACK: A BLAST RADIUS PER ALLOWLIST LINE (lane-l1-refused-reads, 2026-09-23)

**Registered 2026-09-23.** Full record:
`_audit/2026-09-23-lane-l1-refused-reads.md`. Numbered 58 on the brief's
instruction, so parallel lanes forked from one master do not collide.

`scripts/blast_radius.py` answers "what would this CANDIDATE newly admit?"
before a pattern lands. Once it has landed, nothing re-asked the question: the
entry's comment carried the number and the number could only rot. The check
this lane added asks it of a SHIPPED line, on every run -- take the line OUT
of the live tuple, hand its own source back to `blast_radius.newly_admitted`
as the candidate, and assert the newly-admitted set is exactly the entry's own
target, with and without the trailing slash, over the instrument's corpus plus
every family spelling the test names. `newly_refused` must be empty.

    THE NUMBER IN THE COMMENT IS A CLAIM; THE LINE TAKEN OUT AND PUT BACK IS
    THE MEASUREMENT, AND IT IS RE-TAKEN EVERY TIME THE SUITE RUNS.

### 58.1 THE CONTROL THAT KEEPS A ZERO FROM BEING A DEAD INSTRUMENT

A per-line reading of "+2, nothing else" is exactly what a broken
`newly_admitted` would also say. So the same file measures a FAMILY pattern
over the same corpus in the same way and requires it to admit MORE -- the
`/analytics/.*` family admits a traversal onto `/mypreferences/d/close-account`
that no forbidden substring names. The instrument is shown able to report the
wide answer before its narrow answers are believed.

### 58.2 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_l1_self_scoped_admissions.py::test_each_line_newly_admits_exactly_its_own_two_spellings` | `test_a_family_pattern_would_have_admitted_what_these_refuse` in the same file (the instrument reporting more than two when a wide pattern is handed to it), and `test_the_control_removing_this_line_refuses_the_target_and_nothing_moves` (with the line gone, each target is REFUSED -- the rollback is tested, and the per-line reading is about THAT line) |

### 58.3 NOT REGISTERED, AND WHY

* `scripts/_probe_l1_admitted_reads_live.py`, the live harness this lane
  hands to the live lane, is **PROVISIONAL-UNSMOKED**: it has never attached
  to a browser, so no run has shown it failing or passing on a real page. Its
  pure parts (selection, digit validation, address building, the
  gate-refused skip) are pinned offline in
  `tests/test_l1_live_harness_offline.py`. Its would-be control is written
  into it: the jobs-search control page must serve before and after, or the
  run is VOID.
* `linkedin_server/post_summary_counts.py` is a reader, not an instrument; its
  self-controlling `readable` flag is pinned in `tests/test_post_summary_counts.py`.

### 58.4 DECLARED DISPOSABLE

The scratchpad scripts this lane ran -- the slice re-driver, the blast-radius
driver over 142 addresses, the digest and attribution computer, the capture
readers that printed only shapes (anchor paths with slugs masked, digit
counts, parse booleans), and the census and side-table editors -- are
declared disposable. Everything they measured is either re-derived by a
shipped test on every run or recorded with its result in the audit.

---

## 59. WHICH CONTROL AN INDEX PRESS REACHES, READ FROM A CAPTURE WITH NO BROWSER (lane-l2-refused-presses, 2026-09-23)

**Registered 2026-09-23, as a METHOD rather than a file.** Full record:
`_audit/2026-09-23-lane-l2-refused-presses.md`, sections 4 and 6.1.

`press.disclose` presses `page.locator(shape).nth(index)` PAGE-WIDE, and
condition 2 forbids naming a control by its label, so a caller chooses an index
it may not identify. Which control that index is -- on that page, at that
moment -- is a fact about document order, and a raw capture already on disk
answers it without a browser.

### 59.1 THE METHOD

Parse the capture with the standard library's `html.parser` into a tree and
report, for every member of each `press.SANCTIONED_SHAPES` node set IN
DOCUMENT ORDER: tag, `role`, the sanctioned attribute's value, whether an
ancestor is `header`/`nav`, `main`, or `aside`/`footer`, and whether it sits
inside a `form` or a `dialog` (and whether that dialog carries `open`). Report
the NON-members the question is about by the same fields. Text leaves the
parse only as a length or a letter-shape (letters to `a`, digits to `9`),
except membership in a closed vocabulary of control captions already named in
committed fixtures or census cells. No href, id or accessible-name value is
printed.

### 59.2 SHOWN ABLE TO SAY BOTH WORDS, ON ONE PAGE

A membership column that only ever reads "member" certifies nothing. On the
profile-views capture the same reading returned 8 members of `[aria-expanded]`
-- two of them in the header's navigation, OUTSIDE `<main>`, at positions 0
and 1 -- and returned "Show more analytics", "All filters", "Reset", both
`role=tab` controls and a closed dialog's submit as members of NEITHER set.
That split is the finding: the press on record for P O3 / N 134 used index 0.

### 59.3 WHAT IT CANNOT DO

It reads the capture's moment, not the fire's. A page whose chrome differs by a
node shifts every index after it (that page reads 8 to 9 settled), so the
method prices a DESIGN offline, and a zero-press live reading of the same
fields confirms it before any press relies on an index. It sees nothing built
on demand: the viewer-filter popovers are in no capture for that reason.

### 59.4 DECLARED DISPOSABLE

The four scratchpad scripts that ran the method -- the structure reader, the
dialog-shape dump, the per-node landmark reader and the people-search facet
counter -- and the two editing scripts, for the address table and the census
cells, are declared disposable. Everything they measured is recorded with its
result in the audit, and the method above rebuilds them.

---

## 60. WHAT HOLDS A ROW IS A RULING'S ANSWER, NOT A MECHANISM'S (census-cleanup, 2026-09-23)

**Registered 2026-09-23.** Full record: `_audit/2026-09-23-census-cleanup.md`.
Numbered 60 rather than 58 for the reason section 57 gave: siblings forked from
the same master read 57 as the maximum.

Two instruments, on one day, counted what a MECHANISM permits and published it
as what may be DONE. `scripts/census_completion.py` read the COVERED-UNFIRED
state and printed "a session is the entire remaining cost" -- for 21 rows of
which a session was the whole cost for none. The bucket-3 split read the read
boundary's admission of a messaging thread and printed "blocked on nothing" --
for a page a then-standing ruling forbade opening. The census state and the
boundary answer what the CODE can do. What holds a row is a ruling, made or
asked, and neither instrument asked one.

**AND THE SAME AFTERNOON THE RULINGS THEMSELVES MOVED**, which is the argument
for keeping them in ONE table. At 18:15 the operator lifted the messaging
ruling and the read-only rule (his ruling (b), relayed to the wave, registered
by the orchestrator at merge). Both buckets absorbed it through one edit to the
holds table and five census cells: the messaging reads and the writes now wait
on a live proof against a target he names, and `M M49` is READER again.

### 60.1 ONE TABLE OF HOLDS, ANCHORED TO ITS RECORDS, READ BY BOTH BUCKETS

`scripts/ruling_holds.py` names what holds rows. Since master registered the
rulings of 2026-09-23 that is ONE hold, `OPERATOR-NAMES-THE-TARGET`, STANDING
and binding every write. Before that evening it was carried as RELAYED, next
to an open notifications question carried as PENDING. `LIFTED_ROW_HOLDS` keeps
what used to hold rows -- the two rulings lifted at 18:15 and the question,
answered as a permission -- each with the status the register gives it. A
cell or note still citing one as a hold goes red instead of counting, and a
register that puts one back into force goes red too.

A STANDING entry is re-read from `build_rulings_index.REGISTER` on every run and
goes red when the id leaves the register, stops being STANDING, or its BINDS no
longer names the surface. A RELAYED entry goes red when the register carries
its id, so it becomes STANDING and its BINDS starts being checked. A PENDING
entry goes red when a registered ruling binds its surface, because the question
has then been answered and every row citing it must be re-read. RELAYED and
PENDING entries each resolve to their record's exact words, once.

**BOTH OF THOSE TRIPWIRES FIRED ON REAL DATA.** At the merge with master
53ba1b6, before anything was flipped, the checker exited 1 with exactly two
problems -- the relayed entry now registered, the pending question now
answered -- and nothing had been planted.

    A HOLD IS CITED WITH A MARKER AND READ; IT IS NEVER INFERRED FROM A MENTION.

A census cell names its hold as ``**HELD BY `<ID>`**``. Cells cite rulings for
many reasons, and a parser taking every mentioned id as a hold would count a
row's argument as its state. A W row needs no marker: its R/W cell is the
stronger statement.

### 60.2 A COUNT PIN CANNOT SEE A SWAP

Bucket 1 is pinned twice: four counts, and `PINNED_B1_ROWS`, the membership of
each hold. The plant that justifies the second: two rows exchange holds, every
count stays where it was, and `bucket1_moves` names both. A row entering or
leaving COVERED-UNFIRED is named too.

### 60.3 THE EDGE, RUN FIRST ON THE DEFECT IT EXISTS FOR

`check_read_addresses.ruling_problems` was run against the address table exactly
as HEAD had it, before the row was touched, and returned two problems, both
`M M49`: blocked on nothing on `/messaging/`, and a note not citing its hold.
That is a stronger showing than a plant, because nobody chose the input. After
the 18:15 lift the same row is green under the same edge, because the edge reads
the holds as they now are. No admitted row sits on a held page today, so every
test of the edge installs its own hold on a page it chooses.

### 60.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/ruling_holds.py` | The merge with master 53ba1b6, on real data (60.1). `tests/test_ruling_holds.py`: a STANDING hold handed in and resolved green, then register copies with that ruling removed, re-scoped to a narrower surface, and no longer STANDING; the write hold rebound to "one write only"; the merge's two events replayed against the real register (a RELAYED hold it now carries, a PENDING question it now answers); relayed and pending records whose words moved; a ruling listed both lifted and live; a lifted ruling the register puts back into force, and one it drops. RELEASES (60.6): a release nobody registered, one the register no longer holds STANDING, and one also listed as lifted; in `hold_of`, a release unknown to the table, cited on a read, on a jobs row, and beside the write hold's own marker. Each is handed in as a parameter, so neither the real register nor the real table is touched |
| `scripts/census_completion.py` -- bucket 1 by hold, five `b1_` pins, `PINNED_B1_ROWS`, and `b2_d3_rows` | on HEAD's cells before any marker existed: `--check` red, naming the seven rows whose holds were prose only. Demonstration D of `scripts/_check_census_completion_can_fail.py` (a COVERED-UNFIRED row W to R: two `b1_` pins move, the row is named, no GAP figure moves), and demonstration E (one RELEASED BY marker stripped: three `b1_` pins move and the row is named). `tests/test_ruling_holds.py`: a marker removed, the swap in 60.2, a direction flip, a row leaving the state, an unknown or LIFTED citation withholding the split and every `b1_` figure, a release removed (the row named, back under the write hold), a released row flipped to a read (the split withheld) |
| `scripts/check_read_addresses.py` -- `ruling_problems` and the STANDING-RULING gate | HEAD's own table, 60.3. `tests/test_read_addresses.py`, each on a hold the test installs: a row made blocked on nothing on a held page, a held page under a PRESS gate, a held page citing nothing, STANDING-RULING off its ruling's page or citing nothing, a PENDING question convicting a row the test makes blocked on nothing, a note still citing a LIFTED ruling, and `census_completion` withholding the split |
| `scripts/triage_read_gap_rows.py` -- CONTROLS 7 and 8 -- and `tests/test_triage_read_gap_rows.py` (the first test that runs the script) | `N 53` planted back into the real file: two tests red naming it, the file restored and compared by sha256. Each of the five `--plant` options refused by its own control's sentence; `undecided-annotation` (60.6) names `N 133`, a PRESS row annotated as decided |

### 60.5 DECLARED DISPOSABLE

The scratch join of the 33 admitted rows against the register's address-family
entries, and the two scratches that rewrote one line of the address table (to
STANDING-RULING, then back to READER after the lift). What the join measured is
recorded in the audit, and `ruling_problems` re-derives the part that matters
on every run. Likewise the evening's scratches (60.6): the one that appended
the six release markers, the one that re-gated thirteen table lines, the one
that appended the dated census notes -- each matched its lines exactly and
aborted on anything else -- and an in-process probe of `press.check_basis`
per page.

### 60.6 A WRITE LEAVES THE HOLD ONLY BY A RELEASE ITS OWN CELL CITES

Master 4a57b75 registered `SELF-PROFILE-EDITS-NOT-OUTWARD`: edits to his own
profile fields are not outward acts. The write hold binds every OUTWARD write
and holds a W row through its R/W cell with no marker, so the release could not
be inferred from where a row sits -- a row's section is its topic, not its
class. It is a marker, ``**RELEASED BY `<ID>`**``, read the way ``HELD BY`` is,
from a table of releases (`ROW_RELEASES`) that must resolve to a registered
STANDING ruling. A release cited on a read, on a jobs row (no R/W column), or
beside the write hold's own marker is reported and never counted, and a release
missing from the table un-holds nothing. Six bucket-1 cells cite it, and
`b1_released` pins how many writes it takes out, as a subset of "held by NO
ruling".

    A RELEASE IS A STATEMENT IN THE CELL, NEVER A POSITION IN THE CENSUS.

The same evening's re-gate is not an instrument and is recorded in the audit,
section 12: thirteen bucket-3 rows moved on the registered calls, and "blocked
on nothing" went from 5 to 12 on that branch -- 8 of 66 once it merged the live
readers wave, which had gated four of the old five (audit section 13). What
the instruments gained from it: the
census_completion report lists the blocked-on-nothing rows off the table rather
than pointing at a document that names another day's five, and the read
triage's CONTROL 8 refuses a DECIDED_SINCE_TRIAGE entry whose row does not
carry RULING, since only a row waiting on a decision can have had one made.

---

## 61. THE WRITE ROWS GET A CLASS COLUMN, AND THE CLASS IS DERIVED FROM THE ACT (lane-l4-writes, 2026-09-23)

**Registered 2026-09-23.** Full record: `_audit/2026-09-23-lane-l4-writes.md`.
Numbered 61 by the orchestrator's allocation for this lane (57 bucket 3, 58-60
the sibling lanes), so parallel appends do not collide.

The census holds 151 write-direction still-GAP rows, and until this entry no
column said which DECISION governs each one: the operator's reversible first
round (R1), the three acts he cut (R2), or neither (R3).
`_audit/_census/write-classes.tsv` is that column, one line per row. R2 is
now labelled OUTWARD (WAS CUT; ALLOWED 2026-09-23 18:15) on a ruling relayed
to the lane by the orchestrator and not yet registered (lane record section
5); its membership is unchanged, and every R2 line carries four build-ready
columns that no other line may carry.

### 61.1 THE CLASS IS A PROPERTY OF THE ACT, NOT A CELL

Every line names its act from a closed vocabulary held in the checker
(`WRITE_CLASS_ACTS`), and the class is looked up from the act. A line whose
class disagrees with its act is red. So widening R1 -- deciding, say, that
subscribing to a newsletter is a follow -- is an edit to the VOCABULARY, where
a reviewer sees the class boundary move, and never one quiet cell in a
151-line table.

### 61.2 THE PLANT THAT MATTERS IS THE CONSISTENT ONE

A line rewritten so that act and class agree with each other -- `subscribe`
to `follow`, R3 to R1 -- passes every vocabulary check. It is caught because an
R1 line must cite, verbatim, the passage that DEFINES R1 (the operator's own
sentence, quoted in `_audit/_census/network.md` section 6), and an R2 line the
passage that defines the cut (the comment above `writes.SANCTIONED_WRITES`).
Shown both ways on 2026-09-23: the plant on `M C80` is convicted by exactly
one problem, *"R1 must cite the passage that defines it"*; with that rule
removed from the checker in process, the same plant produces NO problem naming
the row. That rule is the only thing between the table and a silent widening.

    A CLASS THAT CAN BE ASSERTED WITHOUT ITS AUTHORITY IS A CLASS NOBODY
    DECIDED.

### 61.3 A ROW MAY LEAVE THE POPULATION IN EXACTLY ONE WAY

The population is re-walked on every run with the shipped decisions
(`count_census_states`, `enumerate_gap_rows.ADMIN_ONLY`,
`reader_closable_blockers.direction_of`), and the table must equal it. The one
sanctioned departure is a BUILD: a line whose disposition is `built:<action>`
must name an action in `writes.PERFORMABLE` AND its census row must no longer
read GAP. A build that did not move its row, a row that moved for any other
reason, and a `queued:` row that has left are all red.

### 61.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/check_write_classes.py` | `tests/test_write_classes.py`: seventeen plants into a COPY of the real table -- a missing row, a duplicate, a row that is not write-direction GAP (`N 1`), a class disagreeing with its act, the CONSISTENT widening of 61.2, an off-vocabulary act, a drifted capability text, a dropped self-citation, a phrase that no longer resolves, an unregistered ruling id, a ruling the register reads SUPERSEDED (added at the lane-L4 merge, when the real table was found citing `DO-NOT-OPEN-MESSAGING` on 32 lines after `WRITE-CLASS-B` superseded it and every other rule passed; the new rule turned all 32 red before the table was regenerated), a build naming an action outside `PERFORMABLE` (convicted twice: the action, and the row still reading GAP), an R2 line carrying a build disposition, an R2 line with one of its four build-ready columns dropped to `-`, build-ready detail on an R3 line, an R2 target outside person / thread / job / post, and non-ASCII -- each red AND naming its row; a missing table reported as a named problem; the two class-defining passages resolved on their own; the walk's known answers (`M M6`, `P A14`, `N 4` in; `N 1`, `P A1` out); green on the real table with the table asserted equal to the population plus what was built; and the 11 / 23 / 117 split pinned |

### 61.5 A REDEEMED GRANT COULD BE PERFORMED TWICE, AND NOW IT CANNOT

The single-use grant was single-use at ONE door. `consume` burns the token --
a second redemption is refused -- and hands back the grant OBJECT; nothing
stopped a caller holding that object from passing it to `perform` a second
time. The tool path never does, so the hole was latent; the guarantee now
does not depend on the tool path. `WriteGrant.performed` is set on entry to
`perform`, after the redemption check and before anything is navigated, and a
second entry refuses. Marked on ENTRY rather than after the click, so a
perform that refuses part-way still spends the grant: a refused write is
re-attempted from a fresh preview, never from a grant that has already been to
the page once.

    SINGLE USE IS A PROPERTY OF THE PERMISSION, NOT OF THE TOKEN THAT CARRIED
    IT. A TOKEN BURNED AT ONE DOOR IS NOT A GRANT SPENT AT THE OTHER.

### 61.6 THE ENTRIES

| path | shown failing by |
|---|---|
| `linkedin_server/writes.py` -- `WriteGrant.performed` and its refusal in `perform` | `tests/test_follow_company_page.py::test_the_second_use_guard_is_shown_failing_without_its_flag`: after one real perform, the flag is cleared -- the state every redeemed grant was in before 2026-09-23 -- and the SAME grant object navigates back to the page and clicks again (`clicks_made == 1` on the replay). With the flag left set, `test_control_3_it_refuses_a_second_use_of_the_same_grant` refuses with zero navigations |
| `tests/test_follow_company_page.py` section 5 -- the three grant controls for `follow_company_page` | each drives the REAL preview, `consume` and `perform` over the synthetic Page root in a local headless Chromium: (1) no grant -- writes off, then writes on with no token, `None`, `True`, a forged token, an unredeemed grant and a non-grant, zero navigations across all of them; (2) another target -- a token minted for one id refused for another, and refused for `unfollow_company` on the SAME id; (3) a second use -- at the token door and at `perform` |
| `writes.company_page_follow_verdict` (the Page-root follow verdict) | five DERIVED worlds, each one asserted edit of the fixture -- the control relabelled to an unmeasured ON label, the identity link naming another organisation, no identity link, a second follow control moved into the main column, the heading no longer matching the control -- each refused at the verdict AND at the preview with no grant minted; every refusal asserted to quote nothing the page chose |
| the coercion repair in `_live_control` and `_verify_after` | `tests/test_follow_company_page.py::test_a_string_count_no_longer_carries_itself_out_of_live_control`: with `coerce.as_count` put back to the `int(x or 0)` it replaced, a reaction reading whose count is a page string raises a `ValueError` quoting it; with the repair, the same reading is UNKNOWN and quotes nothing |
| `writes._label_shape` on the unfollow arm's refusal | `tests/test_follow_company_page.py::test_the_unfollow_arm_no_longer_quotes_the_label_into_a_refusal` plants a person-shaped label; `tests/test_writes.py::test_an_unrecognised_label_is_unknown_and_the_branch_is_a_race_guard` still finds `'Following'` -- the control word survives and the name does not |

### 61.7 DECLARED DISPOSABLE

The scratchpad scripts this lane ran -- the W-GAP enumerator and its diff
against `d92aa30`, the generator that first wrote the class table, and the
three offline, shapes-only measurements of the local Page-root capture
(follow controls by landmark, organisation-id carriers, and the label/heading/
title relations) -- are declared disposable. What they measured is recorded
with its numbers in `_audit/2026-09-23-lane-l4-writes.md` section 4.2, and the
structure is carried by `tests/fixtures/synthetic/company_page_follow.html`,
which the suite re-reads on every run.

### 61.8 THE THREE FOLLOW-UPS OF THE MERGE ORDER (2026-09-23, after the master merge)

| path | shown failing by |
|---|---|
| `tests/test_no_int_on_a_page_value_in_writes.py` -- no `int()` call anywhere in `writes.py`, and every reader and gate driven over counts that are words | against the unrepaired module: 17 failed / 1 passed -- the scan listed 28 calls in 14 functions (the lane record's own list had named ten), and each of the thirteen driven functions raised a `ValueError` quoting the planted words; `aim_invitation` failed 3 of 3. The scan's own control finds a planted `int()` call |
| `scripts/check_asserted_names_resolve.py` -- the slot join across one line break | `tests/test_an_asserted_name_resolves.py::test_the_detector_finds_a_wrapped_assertion` found nothing (`set()`) against the unjoined guard; `test_a_wrap_is_joined_across_one_ordinary_line_break_and_no_further` plants the join's limits. Its first corpus run found six wrapped sites: one reworded, five pinned in the ratchet |
| `dom.read_follow_control` + `shape.posting_follow_state` -- the posting's relabelled follow control, anchored as the Page root's is | `tests/test_posting_follow_relabelled.py`: every world one asserted edit of `tests/fixtures/job_detail.html`. Against the unrepaired code: 5 failed / 5 passed -- the relabelled OFF control read `unknown` with a "had not hydrated" reason, no click selector was built, the ON shape was blamed on hydration, a card drawing both conventions read `not_following`, and the verdict did not exist |

## 62. WHO RULED EACH EXCLUSION, AND A CHECK THAT FAILS WHEN NOBODY DID (exclusion-audit, 2026-09-23)

**Registered 2026-09-23.** Full record: `_audit/2026-09-23-exclusion-audit.md`.
Numbered 62 because the orchestrator assigned it to this lane; sibling lanes
forked from the same master hold 58-61.

`scripts/census_completion.py` plans on an achievable surface that leaves out
315 rows -- EXCLUDED-RULED and MEASURED-ABSENT -- and no instrument had asked
who ruled any of them. `_audit/_census/exclusion-basis.tsv` is one line per
out-of-scope row: its class (A, B, C, A-lifted, B-lifted, M+, M-), the family
ruling it is filed under, whether the operator made that family, whether the
family's wording reaches the row, and a verbatim-anchored source.

### 62.1 A CHECK WHOSE RED IS A QUESTION FOR THE OPERATOR

The checker exits 1 at the commit that ships it -- 26 rows with no traceable
basis, 27 resting on a ruling the operator withdrew the same day -- and the
test file is green. That is the design, not a contradiction: the test asserts
the verdict is CONSISTENT with the table, never that it is EMPTY, because
emptying it is his decision. A check that went green by relabelling an open
question would certify nothing.

    A TABLE OF RULINGS IS CHECKED BY RE-READING THE RULING, AND A LINK IS
    CHECKED FROM THE ROW -- NEVER FROM THE TABLE THAT ASSERTS IT.

### 62.2 THE LINK THE CHECKER FOUND ON ITS FIRST RUN

The first run went red on two rows of this wave's own table: `M C31` and
`M M26` cite `writes.py:1801-1814`, a LINE RANGE that at HEAD lands inside
`send_message`'s spec. Neither names the key it means. The table had asserted
a link the census does not carry, which is the exact failure the link check
exists for -- found on the author's own work before any reviewer saw it. Both
are now linked by content and by a named pointer, and the registry says why.

### 62.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/check_exclusion_basis.py` | `tests/test_exclusion_basis.py`: fourteen plants into a world built in the test (a C row, an unknown family, an `op=` contradicting the registry, an off-alphabet scope, a link the row does not carry, class A on an agent family, a rotted anchor, a missing file, an EXT-only source, an absolute path, an M+ without evidence, a class not allowed for its state, a `via=` the row does not name, `lifted=` on an unlifted row), each red and naming its row; four coverage drifts; a roll-up that no longer names its row; three malformed lifted rows; a family whose own source rots; four unreadable tables; three plants into a COPY of the real table; and the real table asserted structurally sound with its verdict equal to its own C and lifted rows. Then the tests run against five broken checkers -- link check always true, coverage blind, sources never read, untraced verdict dropped, lifted verdict dropped: control 36 passed, every mutation red |

### 62.4 DECLARED DISPOSABLE

The scratchpad generator that first wrote the table, the token-signature and
dump scripts used to read the 315 rows, the pytest mutation plugin and its
driver. The table is the artifact; the checker re-derives every link and
source on every run. The two delegated evidence files -- the git archaeology
of 65 code refusals and the 189-passage attribution register -- stay in the
gitignored `_audit/_scratch/exclusion-audit/` and are summarised, with their
counts, in the audit.

## 63. THE COMPLETENESS PROBE: WHAT LINKEDIN DREW THAT THE CENSUS NEVER WROTE DOWN (completeness-probe, 2026-09-23)

**Registered 2026-09-23.** Full record:
`_audit/2026-09-23-completeness-probe.md`. Numbered 63 by this lane's
assignment rather than as the next free integer, so that lanes forked from
the same master cannot collide on it.

`scripts/census_completion.py` prints fractions of rows somebody wrote, and says
plainly that it cannot see a capability nobody enumerated. This instrument
measures that blind side from the only direction that does not start from our
own wording: every route and control LinkedIn DREW on 71 captures already on
disk, reduced to name-free shapes and diffed against every address token in the
census. 96 of 137 routes and 67 control templates are carried by no census
capability row, and the discovery curve has not flattened. A cold verifier
sampled 15 and, after review, 6 are true gaps: the rest are capabilities the
census names in words without the address, so the counts are an upper bound.

### 63.1 IT IMPORTS THE THREE DISCIPLINES IT DEPENDS ON

The bundle stripper and the drawn-anchor rule come from
`scripts/drawn_route_corpus.py`, the route reducer from
`scripts/_probe_premium_surfaces_shape.py` (whose rule replaces the segment
after a member-bearing prefix unconditionally), and the census row parser from
`scripts/count_census_states.py` (which honours the escaped pipe). None is
re-written. On top, a closed alphabet for control labels: a word leaves only if
the census slice files use it, because a rule based on capitals printed a real
first name on the first run over the captures.

### 63.2 A PLACEHOLDER MATCHES A PLACEHOLDER, AND NOTHING ELSE

A census cell that writes `<name>` knows a family and enumerated none of its
members. Letting it match a literal segment credited every profile sub-route as
recorded: 17 routes moved between classes when the match was made strict.

    A CENSUS THAT WRITES A PLACEHOLDER HAS NAMED A FAMILY, NOT ITS MEMBERS;
    A COMPLETENESS CHECK THAT LETS IT STAND FOR THEM MEASURES THE PLACEHOLDER.

### 63.3 A PLANT DERIVED FROM THE THING UNDER TEST CANNOT TEST IT

The own-output plant first wrote into the files named by the instrument's
exclusion set, so emptying that set emptied the plant too and the test passed.
It now names the files the instrument writes, from their output paths.

### 63.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/completeness_harvest.py` | `tests/test_completeness_harvest.py`, five tests against the REAL census: a planted route no census file writes comes out NEW and a candidate, a route census rows carry comes out ROW and is credited to a profile row; a route written into a census row in a COPY of the census stops being a candidate; the instrument's own two files planted into a copy are never read back; no planted slug, query value, bundled route or name leaves; the committed table is ASCII, matches no identity shape, carries no id-length digit run and no literal after a member-bearing prefix, and every committed candidate carries a hand reading. Red under three mutations recorded in the audit: the census index emptied (2 failed), the own-file exclusion emptied (1 failed), the shipped reducer bypassed (1 failed). Also `--control`: five planted controls, each driven into its failing state |
| `_audit/_census/completeness-candidates.tsv` | generated by `--write`; guarded by the last test above |
| `_audit/_census/completeness-annotations.tsv` | hand readings keyed by (kind, pattern); a candidate with none fails the committed-table test |

### 63.5 DECLARED DISPOSABLE

The scratch scripts this lane ran -- the first structure census of the
captures, the label-distribution pass, the hub scoring behind the live-capture
list, the export of the census frozen at `1c08e5f` for the retrospective check
-- are declared disposable. Every number they produced is either re-derived by
the instrument on each run or recorded with its result in the audit.

## 64. A FAMILY THAT HOLDS NO ROW MUST SAY WHY, AND A CONTROL THAT BUILDS ITS OWN FIXTURE (exclusion-returns, 2026-09-23)

**Registered 2026-09-23.** Full record: `_audit/2026-09-23-exclusion-returns.md`.
Numbered 64 because the orchestrator assigned it to this lane.

Lane R returned 251 exclusions to GAP and re-filed nine kept rows onto the
ground that holds them, which left 29 of the exclusion-basis registry's families
holding no row at all. The registry's own test said a family must be used "or
say why", and nothing could say why. Two cheap exits were both wrong: deleting
the 29 would have taken the record of who made each ruling with them, and
leaving them would have kept 29 vocabulary entries that can no longer fail.

### 64.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/check_exclusion_basis.py` `EMPTIED`, and the row check beside it | Three mutations run against `tests/test_exclusion_basis.py` through a pytest plugin: one declared family dropped from `EMPTIED` (1 red, the used-or-says-why test), a family that still holds rows declared empty (3 red, including the real-table soundness test), and `row_problems` made to ignore the table (1 red, the new planted-row test). The unmutated control: 37 passed |
| `tests/test_writeoff_kinds_are_derivable.py`, the moot-adjudication control | It moved `J 134`, the one real row-level adjudication, which this lane retired with its row -- so it would have gone on passing only by accident, or failing for the wrong reason. It now plants an adjudication, asserts the plant alone is green, then moves the row out and asserts the named red |

    A REGISTRY ENTRY THAT HOLDS NOTHING IS KEPT FOR ITS ATTRIBUTION AND
    DECLARED WITH ITS REASON -- AND THE DECLARATION IS ITSELF A CLAIM A ROW
    CAN CONVICT.

### 64.2 DECLARED DISPOSABLE

The scratchpad scripts that carried out the returns -- the population splitter,
the per-row decision table, the in-place cell editor that verified every state
move against the shipped parse, the table rewriter, the delta-block inserter,
the four test patches and the mutation plugin. The census cells, the table and
the audit are the artifacts; the checker re-derives every link on every run.

### 64.3 ADDED AT THE MERGE, 2026-09-24: A RETURNED ROW IS ITS OWN CLASS

Lane R returned 245 rows to GAP, and 169 of them were never among the 409
rows the blocker map's spine holds. The map is not grown (the coordinator's
integration order, 2026-09-24). So a returned row is tallied as
its OWN CLASS, read off its own cell -- the marker `RETURNED TO GAP ... BY LANE
R ... BLOCKER, NAMED:` -- and each instrument still refuses a row that carries
neither a map line nor the marker.

| path | shown failing by |
|---|---|
| `scripts/triage_messaging_gap_rows.py` `RETURNED_CLASS`, `returned_outside_ledger` | `tests/test_triage_instrument.py::test_an_unmarked_row_off_the_map_is_still_refused`: a joined row with no marker, removed from the map, comes back UNJOINED rather than classed; the two older hole tests now pick their victims from joined, unmarked rows |
| `scripts/triage_read_gap_rows.py` verdict `RETURNED` and CONTROL 9 | `--plant unmarked-returned` gives RETURNED to a row whose cell has no marker, and CONTROL 9 refuses naming it; `tests/test_triage_read_gap_rows.py` drives the plant |
| `scripts/check_exclusion_basis.py` family `D5-PASSIVE-COST-IS-NOT-A-ROW` | the registry's standing controls: a row filed under it must carry the ruling id in its own cell, and its two anchors must resolve in the ruling document |

    A CLASS THAT IS READ OFF THE ROW'S OWN CELL CANNOT BE TYPED ONTO A ROW
    NOBODY RETURNED, AND A ROW NOBODY CLASSED STILL COMES BACK MISSING.

## 65. THE JOBS SLICE GETS ITS DIRECTION COLUMN BESIDE THE CENSUS, AND A CHECK THAT RE-READS THE DECIDING WORDS (lane-l3-jobs, 2026-09-23)

**Registered 2026-09-23.** Full record: `_audit/2026-09-23-lane-l3-jobs.md`.
Numbered 65: the lane was assigned 60, and the census cleanup merged a 60 of
its own first, so this one moved past the merged 58, 59, 60, 62 and 63 rather
than renumber a section other documents already cite.

`scripts/census_completion.py` printed 56 `jobs.md` rows as `direction
unknown`, because that census carries no per-row R/W column, and section 8 of
`_audit/2026-09-21-the-jobs-direction.md` argues it should not grow one. So the
per-row reading lives beside the census, in `_audit/_census/jobs-directions.tsv`
-- 56 classified R 28 / W 25 / R+W 3, then two rows built and banked, 54
remaining at R 26 / W 25 / R+W 3 -- and every read row carries the bucket-3
address columns, measured through the shipped boundary.

### 65.1 A DIRECTION IS A READING OF WORDS, SO THE WORDS ARE CITED

A direction column that holds only `R` or `W` can go stale without anything
being able to notice: the capability cell it was read from can be rewritten
under it. So each line also carries `dir_phrase` -- the words of the row's own
capability cell that decide it -- and `dir_basis`, which says whether section
2's ROW-RANGE cell agrees (`VERB`), is overruled by the row's own verb
(`VERB-OVER-RANGE`, three rows the 2026-09-21 wave already found), or names
both acts (`COMPOUND`, `RESOLVED`). The check re-finds every phrase in the live
capability cell, word-bounded, and re-reads section 2 through the shipped
`_check_jobs_range_directions.jobs_directions()`, so a recorded disagreement
that has since gone away is named as stale rather than inherited.

    A DIRECTION CANNOT BE CHECKED FOR TRUTH. THE WORDS IT WAS READ FROM CAN
    BE CHECKED FOR EXISTENCE, AND THAT IS THE HALF AN INSTRUMENT CAN HOLD.

### 65.2 REFUSED IS NOT WHERE IT IS DRAWN -- THE MIRROR OF ALLOWED IS NOT SERVED

Three rows had been priced on an address that is not where their payload is
drawn: `J 18`'s recent searches are drawn on the admitted jobs home, not the
refused `/jobs/search-history/`; `J 56`'s date filter is a checkbox on the
admitted tracker tab, not a refused query; `J 16`'s suggestions belong to the
semantic search at the refused `/jobs/search-results/`, not the admitted
classic search. The bucket-3 rule settled each -- the ADDRESS is the page whose
load draws the payload -- and every other candidate is kept in `also_driven`
and re-driven on every run.

### 65.3 A FIXTURE THAT WOULD HAVE PASSED WHILE THE LIVE PAGE FAILED

Half the recent-search entries sit in LinkedIn's collapsed state, and the
capture records the class, not the stylesheet. A reader built on
`inner_text` reads a `visibility:hidden` entry as empty and passes every test
over a fixture with no CSS. `job_home.read_recent_searches` uses
`text_content`, and `tests/test_job_home.py` hides the collapsed entries two
ways. **ITS FIRST DRAFT HID THEM ONE WAY, `display:none`, AND ITS OWN CONTROL
FIRED**: an element inside a `display:none` subtree is not rendered, so
`innerText` falls back to its full text and that plant could not have caught a
regression. The discriminating mode was added and the non-discriminating one
kept, labelled, so the file says why the first is needed.

### 65.4 A JOIN THAT WAS A DERIVED NAVIGATION, AND A GUARD THAT COULD NOT SEE IT

`J 57`'s own census cell names *"the buildable route"*: tracker -> job ids ->
each posting. A tool was built on it, tested end to end over committed
captures, gated, committed -- and withdrawn before merge, because it navigates
to ids READ OFF THE TRACKER PAGE. `tests/test_navigation_is_never_derived.py`
forbids exactly that (*"a page that can choose the next url can choose a
stranger's"*), and its engine could not have said so: it taints only a `goto`
return and a `.url`, and its own docstring names page content as a deliberate
gap. The guard's green was true and the rule was broken. What caught it was a
review of the diff against the rule's TEXT, not against the guard's verdict.

    A GUARD THAT NAMES ITS OWN BLIND SPOT HAS NOT CLOSED IT. A NEW NAVIGATION
    IS CHECKED AGAINST THE RULE'S SENTENCE, NOT ONLY AGAINST ITS ENGINE.

Not repaired here: widening the engine's sources to parsed page content is
that file's owner's decision, and its docstring records why it was declined.

### 65.5 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/check_jobs_directions.py` | `tests/test_jobs_directions.py`: 29 tests, every plant into a COPY of the real table and each red AND naming its row -- the two consistent lies only the live boundary can convict (an ADMITTED row made a tidy REFUSED and the reverse), a missing row, a line for a row that left GAP, a duplicate, a deciding phrase no longer in its capability cell, a `VERB` row section 2 now disagrees with, a `VERB-OVER-RANGE` disagreement gone stale, a read row classed `WRITE` and a `WRITE` row given an address, an `R+W` row with one phrase, a `RESOLVED` basis on an `R` row, a source whose file, token or census row is gone or that is prose, a wrong refusal kind, a wrong `also_driven` verdict, a missing table as a named problem, a boundary monkeypatched to admit everything named by the control; green on the real table; and the two pure functions `census_completion.py` is meant to call, shown returning figures on the real walk and WITHHOLDING them, never zeroing, on a table missing a row |

`scripts/check_jobs_directions.py` imports `check_read_addresses`' shape,
boundary, control and refusal functions unchanged rather than copying them, so
a read row here obeys exactly the rules a bucket-3 row does.

**AND THE RULING-HOLDS EDGE, ADDED AT THE MERGE WITH MASTER `c8fa6ea`.** The
bucket-3 checker gained `ruling_problems` the same day -- no row blocked on
nothing on a page a RULING holds (`scripts/ruling_holds.py`) -- and this
checker now runs it on its read rows, in `main` and in the pure
`census_figures` that `census_completion.py` calls. No hold binds a page
today, so on the real table it has nothing to fire on; three of the 29
tests install a hold themselves and show it firing, in the checker and in
the census hook, which withholds the jobs split.

**PROVENANCE, NOT INSTRUMENTS**: `scripts/_build_job_list_skeleton.py` and
`scripts/_build_jobs_home_fixture.py` build two committed fixtures from
gitignored live captures and are the record of what each fixture carried over
and what it invented. Each REFUSES a capture whose shape would make its fixture
misrepresent the page. They are not registered as instruments.

### 65.6 SUPERSEDED, AND RED AT HEAD BEFORE THIS WAVE: SECTION 47's TABLE

`scripts/_check_jobs_gap_directions.py` (section 47) carries its
classification as a Python dict, a second copy of this data -- the drift its
own author warned about. It has been RED at HEAD since `J 40` left GAP on
2026-09-21 (its reconciliation names the row) and no test runs it, which is how
nobody was told. This wave does not edit it; `_audit/_census/jobs-directions.tsv`
supersedes its table, and retiring it is recorded as a merge note.

### 65.7 DECLARED DISPOSABLE

The scratchpad scripts this wave ran -- the generator that wrote the table, the
per-capture shape probes, the offline run of the collections reader over the
raw capture, the line-ending census -- are declared disposable. What they
measured is re-derived by the checker on every run, carried into a committed
fixture by a builder, or recorded with its number in the audit.

---

## 66. A SEARCH COMPOSED FROM ARGUMENTS ONLY, AND A LANDING READ AS A LITERAL (lane-s-people-search, 2026-09-24)

**Registered 2026-09-24.** Full record:
`_audit/2026-09-24-lane-s-people-search.md`. Numbered 66 on the brief's
instruction, so parallel lanes forked from one master do not collide.

`linkedin_people_search_shape` takes a keyword and four facets under
`D1-SEARCH-AS-READS` and `OTHER-MEMBER-IDS-AS-READS`, composed by
`linkedin_server/people_search.py`. Two properties had to be proven offline --
every composed address is admitted, and nothing page-derived can enter one --
and one reading had to be built for the live lane.

### 66.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_people_search_readers.py::test_every_composed_address_is_admitted_by_the_shipped_boundary` -- 26 composed addresses (every argument alone, every pair, all five, each facet at its value ceiling) through `readonly.is_read_url`, `people_search.boundary_verdict` and `check_read_addresses.refusal_of` | `test_THIS_CONTROL_CAN_FAIL_the_admission_check_can_say_refused` in the same file: the same three checks say REFUSED for `keywords=settings` |
| `tests/test_people_search_readers.py::test_the_tool_navigates_only_to_the_composed_address_when_driven` -- a recording browser whose page answers in plants and whose landing appends a planted name, a planted slug and a stranger's member token under the tool's own keys; the tool must navigate exactly once, to the composed address | `test_THIS_CONTROL_CAN_FAIL_the_recorder_convicts_a_second_navigation`: the recorder's assertion raises on a second navigation to the landing, and on a lone navigation to it. AND ON THE REAL TOOL: a disposable mutation run planted one `BROWSER.goto(page, landed)` into a copy of the tool body -- the mutant navigated twice and the committed assertion raised, while the taint guard's `violations()` read 1 violation at the planted line and 0 on the unmutated `server.py` |
| `linkedin_server/people_search.py::landing_verdict` -- what LinkedIn kept of each composed argument in the address it settled on, as a literal from a closed alphabet (`verbatim`, `same_values`, `different_values`, `absent`, `unreadable`), never publishing the landing | `test_a_dropped_or_changed_value_is_never_read_as_kept` and `test_the_driven_tool_reports_what_linkedin_kept_as_literals`: a foreign value under the tool's own key reads `different_values` and a dropped key `absent` -- the reading is shown saying NO before its `verbatim` is believed |

### 66.2 WHY THE THIRD ONE IS AN INSTRUMENT AND NOT A FIELD

Four of the seven rows rest on a URL spelling nobody has seen LinkedIn write --
a JSON list for `pastCompany` and `geoUrn`, a two-member list for any facet,
and the `connectionOf` key itself. `linkedin_search_jobs` measured twice that a
guessed spelling does not fail loudly: it silently searches somewhere else.
`landing_verdict` turns that silent failure into a literal on the FIRST fire,
and the live queue banks on it.

### 66.3 NOT REGISTERED, AND WHY

* `people_search.compose` and `boundary_verdict` are the reader, not
  instruments. Their properties are pinned by the entries above and by the
  refusal tests in the same file. `boundary_verdict` decides with
  `readonly.is_read_url` and explains from the boundary's own forbidden
  tuple; the tests hold its first-named substring against
  `check_read_addresses.refusal_of`, the census instrument's reading of the
  gate's sentence, so the two readings cannot drift apart. It does NOT call
  `readonly.assert_read_url`: `tests/test_api_call_sites.py` pins that
  function's callers to the two navigation paths, and caught the lane's first
  version calling it.

### 66.4 DECLARED DISPOSABLE

The scratchpad scripts this lane ran -- the capture parser that printed
people-search parameter names and value shapes, the census-cell editor, the
ASCII escaper, the derived-navigation mutation run and the blocker-map diff
summariser -- are declared disposable. What they measured is recorded in the
audit or re-derived by a shipped test.

### 66.5 THE OFFLINE FRONTIER (lane S, the order of 2026-09-28 01:30)

Record: the lane record's `## The offline frontier 2026-09-28`. Every entry
was shown failing before it was relied on.

| path | shown failing by |
|---|---|
| `scripts/_build_capture_skeleton.py` (three plans, and `structure_digest` over tags, nesting, text marks, chart point counts and the attributes the readers select on) | in each of the three fixture test files, a control moving one attribute the reader keys on -- a chart region made an image, a shown list marked hidden, a button typed submit -- and one moving the structure, and the pinned digest no longer matches; before the cold review (its F13) the digest read tags only, so an attribute could be hand-edited without moving it |
| `tests/xhtml_page.py` (`read`, `drive_tool`, `anywhere`) -- a synthetic skeleton loaded as XHTML into a local page, every request aborted | the planted mutations over the readers it drives, on the merged tree: `N 195` 21 of 21 red, `M M53` 14 of 14, `P S5` 9 of 9, each restored byte-identical; one `N 195` mutant survived its first run and was answered by the test that was missing, then red |
| `tests/shipped_drives.py` (`read_suggested_presence_as_shipped`, `read_recruiter_views_as_shipped`, `_DrawnText`) | each reader recorded NO_RECORD before its drive; each drive raises, not driven, on a copy of its fixture with its drawn string reworded (`FIXTURE_BREAKS`) |
| `tests/cdp_port_guard.py` (registered by `tests/conftest.py`) + `tests/test_no_test_reaches_the_cdp_port.py` | before it, the tool-envelope harness made one connection to the CDP port per run, counted by a recording plugin that refused it; with it, the shipped probe is refused and recorded, a planted test that probes fails by name in its own process, and another port is untouched; five planted defects, run with the port moved to a closed ephemeral one, each red -- the harness's stub removed, `connect` or `connect_ex` never refused, a refusal never failing its test, every port refused |

### 66.6 DECLARED DISPOSABLE (THE ORDER OF 01:30)

The scratchpad helpers -- the capture structure and phrase probes, the
mutation runner and its four specs, the drive probes, the pin differ, the
recording plugin that measured the CDP connection, the duplicate-key check
and the instrument runner -- are declared disposable. Their numbers are in
the lane record.

### 66.7 THE FOUR PEOPLE-SEARCH ITEMS (lane S, the order of 2026-09-28 15:10)

Record: the lane record's `## Four people-search items 2026-09-28`.

| path | shown failing by |
|---|---|
| `tests/test_shared_connections_search.py` -- the `network` facet held to the captures' keys, order and value shape, and its two letters, in both shapes: alone (the connections page, census `N 81`, since the call of 17:02) and beside a member (the shared links, `N 31`); the premises that the captures still draw those links | its census tests red on the tree before the census moved, twice; each control convicting what it must (the other key order, the raw spelling, the shared address against the alone check, the captured letters built in both shapes); eight planted defects at 15:10 and ten at 17:02 in the composer and the tool, each red and restored byte-identical |
| `tests/test_a_company_search_needs_no_keyword.py` (the docstring pin) | the words before the fire, verbatim, rejected by the pin; three planted defects in the docstring, each red |

### 66.8 DECLARED DISPOSABLE (THE ORDER OF 15:10)

The CI poller, the registry measurer and the two mutation specs are
declared disposable. Their numbers are in the lane record.

---

## 67. FOUR GUARDS THAT COULD NOT SEE THEIR OWN SUBJECT: A READER'S OUTPUT, A LIBRARY'S MESSAGE, A CAPITAL LETTER, A MERGE STAGE (lane-g-guards, 2026-09-24)

**Registered 2026-09-24.** Full record: `_audit/2026-09-24-lane-g-guards.md`.
Each gap was measured by another lane first; each repair was shown failing on
the unrepaired code before it passed.

### 67.1 THE NAVIGATION RULE NOW TAKES A READER'S RETURN VALUE AS A SOURCE

Section 65.4 recorded `J 57` passing `tests/test_navigation_is_never_derived.py`
while breaking its rule, and left the widening to that file's owner. Done:
`reader_derived_navigations` feeds the navigation sink from Playwright's page
reads, reader-named calls (`read_`, `harvest_`, `linkedin_`) and the file's own
page-returning functions, with taint scoped lexically, a subscript key never a
receiver, and `.append`/`+=` carrying a value -- each choice measured on the
tree before it was made. Sources stay derivable from one file's text, so
`scripts/staged_navigation_guard.py` is still an induction step. The output
sink's decline to taint response bodies is unchanged.

    A GUARD'S DECLARED GAP IS ALSO WHERE THE NEXT VIOLATION WILL LIVE. ON ITS
    FIRST RUN THE WIDENED ENGINE FOUND THREE OLDER ROUTES OF THE WITHDRAWN
    ROUTE'S SHAPE, ONE OF THEM SHIPPED.

### 67.2 A PAGE WHOSE EVERY READ FAILS, SO AN EXCEPTION'S TEXT HAS ONE WAY OUT

`tests/plantedpage.py::RaisingPage` fails every read with a marker in the
message; its failing methods are derived from `PlantedPage`/`PlantedLocator`,
not listed. Driven against every discovered reader, a RETURNED value holding
the marker can only hold an exception's text -- whatever the spelling -- while
a RAISED one is the `$.message` channel, ruled at the raise and recorded, never
failed. It replaces recognising a coercion's wording with an experiment on the
channel itself.

### 67.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_navigation_is_never_derived.py` (`reader_derived_navigations`) | the withdrawn `J 57` route (from `16e1e19`, trimmed) and nine sibling shapes: 10 red plants plus a same-module pair failed on the unmodified engine (11 failed); after, 16 pass, including 5 green caller-supplied shapes that must stay green |
| `tests/plantedpage.py` (`RaisingPage`) + `tests/test_readers_emit_no_page_string.py` (the failing-page family) | 24 readers laundered on the unrepaired tree; 5 after, declared exactly; a synthetic launderer convicted in five spellings (`str`, `repr`, `args`, `%`, the dom shape); `read_radio_label_binding`'s control red on its original line |
| `scripts/check_cited_shas_resolve.py` (`SLOTS`, keyword fold) | a sentence-initial "Committed" plant red on the unmodified guard; per-slot capitalised plants red on 9 of 10 slots with one folded; a completeness test for any future keyword slot |
| `scripts/find_blocker_reason.py` (`tracked_audit_paths`) | a conflict manufactured in a throwaway repository (git lists the path three times) and a planted tripled listing (score 6 against 2), both red before the set |

REPAIRED, NOT NEW: `scripts/_check_the_unread_readings_guard_can_fail.py` blinded
its positive control by making `dom.py`'s `error` field type-only -- which is now
the shipped code, so that mutation planted nothing. Its control now drives the
retired handler verbatim; 11 of 11 convictions.

### 67.4 DECLARED DISPOSABLE

The scratchpad prototypes -- three versions of the reader engine and their
measurement harnesses, the per-channel census of exception-text renders, the
consumer map of `error` fields, the per-slot fold measurement, the timing
script -- are declared disposable. Every number they produced is recorded in
the lane record, and what they found is held by the entries above.

### 67.5 RETIRED: `scripts/_check_jobs_gap_directions.py` (section 47.2), 2026-09-24

Deleted on the lane G follow-up's evidence, after section 65.6 recorded it as
superseded and red. Measured the day it left:

    jobs.md GAP rows today                                     92
    rows it classified                                         57
      still GAP                                                54
        covered by _audit/_census/jobs-directions.tsv          54   0 disagree
      no longer GAP (J 18, J 39, J 40)                          3
    today's GAP rows it did not classify                       40
    its own run                                                crashed: KeyError on row 17
    anything that ran it (tests, scripts, CI)                  nothing
    its successor, scripts/check_jobs_directions.py            GREEN, 92 of 92

Its data was a stale subset of a maintained table, and wiring it back in
would have kept the second copy its own author warned against. Its one
distinctive control -- a boundary stub that admits everything, which proved
the reachability column read the shipped boundary -- lives on in the
successor's tests (section 65.5). Section 47's text stays as the record of
what it measured; this note is where it ended.

### 67.6 THE FOLLOW-UP'S ENTRIES, 2026-09-24

The orchestrator's follow-up order closed the gaps section 5 of the lane record
named. Each entry below was shown failing before its repair; the per-item
record is the lane record's `## Follow-up 2026-09-24`.

| path | shown failing by |
|---|---|
| `tests/test_a_write_receipt_carries_no_library_message.py` | a failing click and a failing verification read, each quoting a marker, driven end to end through the follow-a-Page harness, plus a structural scan of `writes.py` for exception text outside a `raise` with its own control: 3 failed, 1 passed on the unrepaired module. Its second round pins what a `_PerformRefused` message may interpolate -- plants carrying a selector or a needle by f-string, `%` and `format` are convicted -- and with that exemption switched off the scan convicts exactly the one handler that keeps a composed refusal's text |
| `tests/test_a_failed_navigation_withholds_its_address.py` | a page whose navigation fails quoting its address, over two admitted addresses carrying a keyword: the keyword appeared twice in the unrepaired message |
| `tests/test_no_log_record_carries_a_library_message.py`, and the DEBUG log capture in `tests/test_readers_emit_no_page_string.py` | the scan named all 45 logging calls that rendered a caught exception (its control expects lines 5, 9 and 13 of a planted module); the failing-page drive, capturing the `linkedin` logger at DEBUG, convicted 35 readers (36 failed) |
| `tests/test_click_is_not_its_own_evidence.py` (`_fast_wait`) | the premise check -- no reading under the 250 ms cut on a page that draws the wrapper, and at least one reading -- failed exactly the sixteen non-takers of the seventeen, twice, under two load profiles |
| `linkedin_server/readonly.py` (`JS_API_REPLACEMENT_PATTERNS`) + `tests/test_readonly.py` | 13 plants replacing a browser API (the clipboard shape, `window.fetch`, a prototype member, `defineProperty`, `delete`, `Reflect.set`, a bracketed member) each scanned clean on the token list: 13 failed; 10 reads of the same globals stay clean before and after |
| `scripts/check_asserted_names_resolve.py` (`tracked`), `tests/test_a_correction_is_findable_from_the_claim.py` (`_documents`) | a conflict manufactured in a throwaway repository: both listings returned the path three times; a planted tripled listing turned the basename-uniqueness assertion red (249 == 247) |
| `tests/test_navigation_is_never_derived.py` (`derived_across_modules`; the tree test runs where `CI` is set) | with the import resolver stubbed to resolve nothing, the seven red plants failed and the tree test failed on its planted control; four green plants, the `_url_for` collision among them, hold either way |

### 67.7 DECLARED DISPOSABLE (THE FOLLOW-UP)

The follow-up's scratchpad helpers -- the exception-text and log-site
censuses, the log rewriter, the boundary-digest comparer, the API-replacement
prototype, the directions comparison, the retired census's red drive, the
whole-tree prototype with its tracer, calibration and counterfactual
measurements, the gate's symbol-based selection, the census of every
`WriteAttemptError` raise, and the run of the complement over master's
sources -- are declared disposable. Every number they produced is in the lane
record, and what they found is held by the entries above.

### 67.8 THE INTEGRATION'S ENTRIES, 2026-09-24 (lane G's merge of master 66aaa95)

Record: the lane record's `## Integration (follow-up) 2026-09-24`.

| path | shown failing by |
|---|---|
| `linkedin_server/readonly.py` (`SANCTIONED_API_REPLACEMENTS`) + `tests/test_readonly.py` (exact-declaration check and its plants) | the live lane's clipboard capture on the merged tree, 1 failed: seven replacements in a script declared invisible to the scan. After the declaration: an eighth replacement (`window.fetch`) refused, a missing one refused, the clipboard shape in an undeclared script refused by the plain scan |
| `tests/test_readonly_boundary_invariant.py` (five more pinned names) | a planted eighth sanctioned replacement moves exactly `SANCTIONED_API_REPLACEMENTS`; dropping `navigator` from the browser roots moves `_JS_BROWSER_ROOTS` -- a fragment the pattern tuple reaches only by name, which `_literal` renders as a constant |
| `tests/test_a_write_receipt_carries_no_library_message.py` (a fresh render that landed elsewhere, driven) | lane L7's two verification lines put back: the scan named both and the driven receipt read "refusing to click" after the click, 2 failed |
| `scripts/py_baseline_lint.py` (the piece's quote) + two controls in `tests/test_the_package_compiles_on_its_oldest_python.py` | L7's line as it shipped (legal on 3.10.19, convicted) and its mirror (a SyntaxError on 3.10.19, passed): 2 failed on the unfixed lint; after, 18 passed on 3.13 and on 3.10 through `uv` |

### 67.9 DECLARED DISPOSABLE (THE INTEGRATION)

The merge's scratch helpers -- the keep-both resolver, the merged-registry
surface measurement, the three-way boundary digest table, the L7 red
reconstruction, the floor-lint control and timing scripts, and the second
gate's selection and runner -- are declared disposable. Their numbers are in
the lane record.

### 67.10 THE FOUNDATION'S ENTRIES, 2026-09-24 TO 2026-09-27 (people data)

Record: the lane record's `## Foundation: people data`. The rulings are
NAMES-AT-RUNTIME and PEOPLE-DATA-MITIGATIONS
(`_audit/2026-09-24-rulings-names-at-runtime.md`).

| path | shown failing by |
|---|---|
| `linkedin_server/people_data.py` + `tests/test_people_data.py` | planted headlines -- instruction-shaped, zero-width and direction tricks, over-length -- and records built by hand with an unsanitised field, a widened envelope or a foreign link: each refused; the instructions paragraph held to name exactly `PEOPLE_TOOLS`, with a control naming one tool too few |
| `tests/plantedpage.py` (`carries_the_plant_outside_records`, `text_ratchet`, `text_paths_a_baseline_may_not_record`) + the two driven guards' `returns_records` verdict | a plant beside a record, in a widened record, used as a key, and inside a record carried out by an exception or an `_error` envelope: each still text or a leak; the ratchet refuses a new text path, a stale entry and a converted reader that fell back, and the writers refuse to record a new text path |
| `tests/test_page_strings_leave_only_as_people_records.py` | the first adopter's pre-adoption parser, driven on a planted list: four viewers for three and the plant twice outside a record; each guard convicting a planted leak after the redesign; the second adopter's two drives with the record builder swapped for the raw label: text, not records |
| `tests/test_no_write_is_aimed_by_a_name.py` | twelve controls, fourteen cases, planted in strings: an unclassified kind, a class outside the vocabulary, a third name-aimed write, a converted debt write, a name parameter on a planted write tool, a person field classified as an id, a second write door, two routes disagreeing, a registered schema disagreeing |
| `tests/test_fixtures_hold_only_synthetic_people.py` | an undeclared name planted in every slot kind, a declared one passing in each, a stale declaration, a failure message searched for the value it convicts, a conversation label splitting a declared name from an undeclared one; twelve places it does not read, each planted and shown unseen |
| `tests/test_a_people_reader_reads_one_page.py` | thirteen planted shapes (a cursor, `while True`, `range(pages)`, a `load_more` helper, a large ceiling, a parameter bound, a module literal, a stepped slice, a navigating comprehension, a helper loop, a paging generator, recursion, a reader that loads no page), each convicted by its own rule and no other; the real reader with its slice removed, its bound raised, its `for` made a `while`: refused; a call-only derivation missing the real reader |
| `tests/record_typed.py` + `tests/test_a_name_enters_a_shaper_only_as_a_record.py`, and the eight shaper tests that apply it | a bare name parameter planted into each of the seven modules turned its test red, 8 of 8; the same parameter annotated as a record turned it green, 8 of 8; the reading's own controls refuse a bare string, no annotation, `Any`, a list of strings and an unresolvable annotation |
| `scripts/impact_gate.py` (`ALWAYS_RUN_DECLARED`) | with the declaration cleared, neither the oldest-Python lint nor the refused-address pin is in the floor -- the blind spot that let each turn CI red |
| `linkedin_server/readonly.py` (`cdp_session`, `cdp_send`) + `tests/test_readonly.py` | a click by `Input.dispatchMouseEvent`, a browser-level session and a variable-method send each scanned clean before; after the merge, one more send or session in any other function of `cdp_download` is refused |
| `tests/test_messaging_overview.py` (the DevTools split in `_read_path_gated`) | the transport's method table with an input method in it, an empty table, and a DevTools call in another module: each refused |

### 67.11 DECLARED DISPOSABLE (THE FOUNDATION)

The foundation's scratchpad helpers -- the adopter's red drive, the regenerator
and the ASCII, re-escape and keep-both helpers, the three-way and working-tree
boundary digest tables, the merged-registry and write-registry measurements,
the hunk stager, the shaper-rewrite red script, the unpriced-file lister and
the pricing merger, the gate selections and runners, and the child-transcript
model search -- are declared disposable. Their numbers are in the lane record.

### 67.12 THE COLD VERIFICATION'S REPAIRS, 2026-09-27

The one cold verification of the foundation (lane record P.16) found 4 HIGH
and 8 MEDIUM findings. Each repair below was shown failing first -- by the
verifier's own repro on the unrepaired tree, and again green on the repaired
one.

| path | shown failing by |
|---|---|
| `linkedin_server/people_data.py` (`sanitise`'s second NFC pass, `STRIPPED_CODE_POINT_RANGES`) + `tests/test_people_data.py` | on the previous commit, 4 of 5 planted strips that join a base and a combining mark (or two jamo) made the record builders raise, and 267 default-ignorable code points survived; after, 0 and 0, held to Unicode's own list |
| `linkedin_server/shape.py` (`_ConversationLabels`) + `tests/test_messaging_overview.py` | message text spelling a label forged a row (7 rows for 6 labels) and entities came back undecoded; after, 6 rows, decoded |
| `linkedin_server/dom.py` (`RECIPIENT_ID_SHAPE`, `is_recipient_id`) + the recipient drive in `tests/test_page_strings_leave_only_as_people_records.py` | a planted recipient published at `$.results[0].recipient_id`; after, nothing outside a record |
| `tests/plantedpage.py` (envelopes only, plant words) and `tests/test_tool_envelopes_emit_no_page_string.py` (sets, reprs, `records_outside_the_people_tools`) | six respellings called `returns_records`, a set in an `_error` envelope called clean, an instance admitted; each convicted after, with controls |
| `tests/test_a_people_reader_reads_one_page.py` (three more builder routes) | records built through another module's `people_data`, `RECORD_TYPES` and `getattr` were not derived; after, all three |
| `tests/record_typed.py` (identity) | a `str` subclass whose metaclass equals anything was admitted as a record |
| `cache_writes` in the invariant file | 1 of 5 planted caches found; after, 5 of 5 |
| `tests/test_fixtures_hold_only_synthetic_people.py` (two class slots) | a row naming an undeclared person in the participant-names element, with no label, read nothing; after, convicted |
| the two legacy-path pins in the invariant file | text leaving `who_viewed_me` under `more_analytics` and `open_messaging` under `filters`, unseen by both baselines; pinned to those subtrees |

The verifier's scripts (`scratchpad/lane-g/cold2/`, r01 to r12) and this
repair's own red drive of both sanitiser versions and census re-measure are
declared disposable; their numbers are in the lane record.

### 67.13 THE TWO ORDERS OF 2026-09-27 EVENING: 17:05 AND 19:52

Record: the lane record's `## Order of 2026-09-27 17:05` and
`## Order of 2026-09-27 19:52: the residuals`. Every entry was shown failing
on the tree before its fix.

| path | shown failing by |
|---|---|
| `linkedin_server/dom.py` (`filter_name_matches`, exact) + `tests/test_a_filter_pill_is_pressed_by_its_exact_name.py` | the substring activator pressed a decoy containing `other`, refused an exact pill beside a decoy, and the rule said True for a label containing the word: 6 failed |
| `linkedin_server/dom.py` (`FILTER_BAR_HOOK`, `FILTER_PILL_HOOK`) + `linkedin_server/shape.py` (`_FilterBar`) + the same test file and `tests/test_messaging_overview.py` | the exact-only activator pressed the folder trigger for `focused`, an outside namesake and a hooked button outside any bar, and told two bars from none: 5 failed; HEAD's enumerator reported `focused` and an outside `unread` |
| `scripts/_check_the_unread_readings_guard_can_fail.py` (re-pointed) | it died on an AttributeError after the tests it drives were renamed, convicting nothing in its pill section; re-pointed, 11 of 11 |
| `tests/test_a_person_name_is_never_a_literal.py` (`RETIRED_REAL_NAMES_SHA256`, the whole-tree sweep) | the first retired name in the table and six files: 2 failed; the second, with the sweep widened past `tests/` and `scripts/`: 23 sites in 8 files; a control retires an invented pair at runtime |
| `scripts/check_cited_shas_resolve.py` (a disclosure read across a line wrap) + `tests/test_a_cited_sha_resolves.py` | three wrapped disclosures read as candidates: 3 failed; each with its control, the disclosure removed |
| `tests/test_a_preview_names_the_resolved_target.py` + `tests/test_a_people_reader_reads_one_page.py` (`WRITE_DOOR`, `PREVIEW_BUILDERS`) | prose where a record belongs: 3 failed; crossing the write door declared fifteen write tools people readers: 3 failed; a named block planted into a grant, a receipt and a log record, each convicted |
| `linkedin_server/people_data.py` (`ABSENT`) + `linkedin_server/threads.py` (the reply's headline and group) + the preview file | HEAD's modules, with only the name added: 6 failed -- `""` for ABSENT, a group and an undrawn row named as a person, two header lines naming one |
| `tests/test_no_tracked_file_opens_with_a_model_id.py` | the tree before the strip: 19 offenders; the measured shape planted in a throwaway repository; seven prose and binary controls pass |
| `tests/test_apply_modal_fixture.py` (the page's record of presses) | a plant emptying `TWO_CLICK_ACTIONS`: the record held only the apply control's press |
| `scripts/py_baseline_lint.py` (`_pieces` answers None on a refusal) + `tests/test_the_package_compiles_on_its_oldest_python.py` | the pre-fix module answered `[]` to a refused tokenizer |

### 67.14 DECLARED DISPOSABLE (THE TWO ORDERS)

The scratchpad helpers -- the name retirers, the model-id measurer and
stripper, the line-pointer census, the capture class and facepile and pill
censuses, the hunk stager, the enumerator red drive, the pricing runner, the
re-escaper and the gate runners -- are declared disposable. Their numbers
are in the lane record.

### 67.15 THE ORDER OF 2026-09-27 23:36: THE NETWORK, THE EARNED CLEAN, THE TIMINGS, THE CEILING

Record: the lane record's `## Order of 2026-09-27 23:36`. Every entry was shown
failing on the tree before its fix.

| path | shown failing by |
|---|---|
| `tests/network_guard.py` (registered by `tests/conftest.py`) + `tests/test_no_test_reaches_the_network.py` | with the guard on and nothing else changed, exactly the 11 tests lane L5 named failed, each naming itself and the apply anchor's address; three mutations in a scratch tree -- it never refuses, a refusal never fails the test, `new_page` unwrapped -- each red; a test that reaches out fails, by name, in its own pytest process |
| `tests/test_writes.py` (`FixtureNavigator.APPLY_NAVIGATION`, answered 204 locally) | the eleven red under the guard before it; 45 passed after |
| `tests/plantedpage.py` (`PlantedPage.reads`) + `tests/test_readers_emit_no_page_string.py` (`classify_drive`, `empty_shape`, `record_readers`) | the committed baseline named every reader clean on nothing (21 not-driven, 2 to records); `anchors.read_anchors` stubbed to return early fails the coverage comparison by name; with `classify_drive` put back to the old rule, the stub control and the table rows red; lane S's people reader, counted clean by "a read and a non-empty result", refused by the records rule |
| `scripts/ci_shard.py` (`slowest_seconds_per_file`, `--write-timings` taking many reports) + `tests/test_ci_shard.py` | 4 failed on the unchanged script; eight wrong combining rules in scratch copies, each caught |
| `tests/test_tracker_readiness.py` (`EMPTY_TAB_BOUND_MS`, `_paid_less_than_half`) | 320 ms of added latency failed the old assertion on a resolved tab (444 ms); the new rule holds under 350 ms and fails with the empty half removed |

### 67.16 DECLARED DISPOSABLE (THE ORDER OF 23:36)

The scratchpad helpers -- the guard mutation runner, the reader success-path
census and the rule's mutation, the flake reproduction, the timings
regenerator and the child's artifact, comparison and plan scripts -- are
declared disposable. Their numbers are in the lane record.

### 67.17 THE ORDER OF 2026-09-28 01:30: EVERY COLUMN, AND THE 22 READERS TRIAGED

Record: the lane record's `## Order of 2026-09-28 01:30`. Every entry was
shown failing on the tree before its fix.

| path | shown failing by |
|---|---|
| `scripts/build_blocker_map.py` (`render`, `drift`, `--check` over the whole file) + `tests/test_blocker_map_is_derived.py` | master 5354d42's map and documents put back: HEAD's `--check` exited 0 and its test passed; the new `--check` exited 1 naming 64 rows by column, the new test failed; the old comparison noticed 1227 of 4100 mutated cells, the new one 4100 |
| `tests/shipped_drives.py` (`DRIVES`, `TO_THE_PRESS`, `HELD_FOR_A_RULING`, `_drawn`) | each reader was recorded not driven before its drive; each drive raises when its fixture stops drawing the shape it rests on; the held drives return page text and are pinned so |
| `tests/test_readers_emit_no_page_string.py` (`WHAT_WOULD_DRIVE_IT` and its holding test) | with an empty table, the committed guard failed naming all 22; before the last four entries, naming exactly those four |
| `tests/test_readers_emit_no_page_string.py` (`REFUSED_AFTER_READ`, `ERRORED_AFTER_READ`, the furthest-variant rank in `_worst`) | of the new control rows, four failed on the prior guard's `classify_drive` and four on its `_worst` (the other nine pass on both, the controls against over-reach); against the prior baseline the coverage comparison failed naming the readers the refusal rule takes |
| `tests/plantedpage.py` (`NavigationAttempted` a `BaseException`; `and_`/`or_`/`filter` on the planted and failing locators) | a reader that reads, clicks inside `except Exception` and returns what it had was clean on HEAD; with the three methods removed, three readers returned `{"error": "AttributeError"}` and read as clean |
| `tests/test_readers_emit_no_page_string.py` (`FIXTURE_BREAKS`, `test_a_drive_on_a_fixture_that_stopped_drawing_its_shape_raises`) | each drive run with one needle of its fixture's shape broken in a scratch copy: on the drives as first committed, the disclose and reveal drives did not raise (their headline check ran inside a reader's own handler) and the other twelve did; after the check moved into the drive, fourteen raise |

### 67.18 DECLARED DISPOSABLE (THE ORDER OF 01:30)

The scratchpad helpers -- the column and mutation probes, the red
reproductions against HEAD's guard, the censuses (refusal-only cleans,
error-envelope cleans, swallowed navigation over the reader, failing-page
and tool-envelope families, the two rank measurements), the drive verifiers
and the children's drive drafts -- are declared disposable. Their numbers are
in the lane record.

### 67.19 THE ORDER OF 2026-09-28 04:25: THE RULINGS APPLIED, TWO GAPS LANE L5 FOUND, AND THE ADDENDUM OF 06:20

Record: the lane record's `## Order of 2026-09-28 04:25`. Every entry was
shown failing on the tree before its fix. `HELD_FOR_A_RULING` (67.17) is gone:
the ruling released its four drives into `DRIVES`.

| path | shown failing by |
|---|---|
| `tests/plantedpage.py` (`text_ratchet`, `text_paths_a_baseline_may_not_record` take the admissions) + `tests/test_readers_emit_no_page_string.py` (`ADMITTED_TEXT`, `HIS_OWN`, `AGGREGATE`) | HEAD's ratchet took no admission and called an admitted reader a new text path; without the table the same case is still refused, and another member's path beside it is refused with it |
| `linkedin_server/dom.py` (`_ENDORSEMENT_COUNT`, `endorsements.lines_withheld`) + `tests/test_sdui_surfaces_fixture.py::test_an_endorsement_line_that_names_a_member_leaves_as_a_count_only` | a declared synthetic endorser's name came back in `evidence` and in `endorsements.lines` |
| `tests/skeleton_page.py` + `tests/test_skeleton_page.py` (a page double answering locators from a parsed skeleton; the click stand-in) | its 252 cases, each red under at least one of 67 deliberate mutations of the double (lazy locators made eager, strictness dropped, the grammar opened or shut, a refused selector read, a stand-in not awaited, ...) |
| `scripts/_build_profile_views_skeleton.py` + `tests/fixtures/synthetic/profile_views_{closed,pill_open,verify,revealed}.html` + `tests/test_profile_views_skeletons.py` | two tampered skeletons (an `<hr>` deleted from `main`; an invented name planted in another): 4 of 25 red -- the structure pin, the fixed point and the text rule |
| `tests/test_no_committed_identity.py` (`SHAPED_SLUG`) + `tests/test_fixtures_hold_only_synthetic_people.py` (`is_reduced_to_shape`) | HEAD's sweeps: 6 slug hits and 6 undeclared people per skeleton; the control: one real letter left unshaped and each fires again |
| `tests/shipped_drives.py` (`TRANSITIONS`, `_views_page`, the four `view_switch` drives, the stand-in drives) + the guard's `test_each_stood_in_press_names_the_capture_that_shows_the_page_after_it`, `test_the_stand_in_carries_the_reveal_past_its_press_and_nothing_else`, `test_the_switch_is_driven_to_the_one_press_no_capture_shows` | without the double's stand-in the reveal's drive ends at its click; each new drive raises on its broken premise (`FIXTURE_BREAKS`) |
| the 21 log-capture sites (each lowers the root AND `linkedin` to DEBUG and first proves a DEBUG control record comes back) | a planted DEBUG record carrying the site's forbidden value: green on HEAD, red after; red again with the fix reverted at run time |
| `scripts/credential_echo_control.py` (`in_log` writes to `linkedin`) + `tests/test_leakwalk.py::test_the_echo_control_writes_to_the_log_the_package_writes` | the pin, red against HEAD's control (it wrote to a logger no module uses) |
| `tests/test_readers_emit_no_page_string.py` (`PACKAGE_LOGGERS` in the failing-page family) + `::test_the_log_capture_hears_a_module_named_logger_too` | a record planted on a module-named logger at WARNING: unheard on HEAD |
| `linkedin_server/writes.py` (the package logger imported) + `::test_the_invitation_namer_survives_a_label_that_does_not_read` | a label that raises on read: NameError on HEAD |
| `tests/test_a_debug_capture_lowers_the_package_logger.py` (a caplog level call at DEBUG naming no logger must sit beside one that names a logger at DEBUG) | over the test modules at master 0867bda: 18 hits in 23 level calls, exactly the 18 root-only sites fixed; nine planted sources, each red or clean as declared |
| `tests/cdp_port_guard.py` (`_port()`: the CDP port read at the first connection, never in `pytest_configure`) + `tests/test_no_test_reaches_the_cdp_port.py::test_the_guard_leaves_a_passing_tests_package_log_in_pytests_capture` | on the guard as merged, a PASSING test's package-log sentinel reached the console of a `-n 2` run; the control -- the same test failing -- shows the sentinel on both |
| `scripts/impact_gate.py` (`without_sentences`, `SENTENCE_ROOT`, `Corpus.data`, `Impact.unseparated`, the `sentences_are_prose` switch) + 18 tests in `tests/test_impact_gate_selects_data_dependencies.py` | on the unpatched analyser 15 of the 18 red (the other three guard the fix, and go red under the mutants that strip too much); five mutants of the patch, each turned red; the premise guard's control catches a planted package read by name and passes a planted citation |

### 67.20 DECLARED DISPOSABLE (THE ORDER OF 04:25)

The scratchpad helpers are declared disposable: the children's drafts and
shadow trees, the red reproductions against HEAD, the privacy sweeps over
the skeletons, the double's 67 mutants and the analyser's five, the plan
measurements over 51 data files, the lead's check of every edge the sentence
rule drops, the log-capture census -- whose rule is harvested as
`tests/test_a_debug_capture_lowers_the_package_logger.py` above -- and the
addendum's socket census (an audit-hook `sitecustomize` and a TCP sampler
over the run's process tree, each shown seeing on planted attempts first).
Their numbers are in the lane record.

---

## 68. A DOWNLOAD TRANSPORT ON THE ATTACHED BROWSER, TESTED ON A FAKE CHROME THAT CAN SAY NO (lane-d, 2026-09-24)

**Registered 2026-09-24.** Full record: `_audit/2026-09-24-lane-d-d6-pdf.md`.
Numbered 68 as assigned to the lane; 66 and 67 belong to other lanes.

`linkedin_server/cdp_download.py` is the transport the D4 ruling gave census
row `P C8`: Chrome's own download behaviour, set over a DevTools session on the
attached browser, with no browser context created, off unless
`LINKEDIN_ENABLE_CDP_DOWNLOADS` is set. The module is a capability, not an
instrument. What is registered here is what tests it.

### 68.1 A FAKE IS ONLY AS GOOD AS WHAT IT REFUSES TO DO

A fake browser that hands over a file whatever it is sent would make every
capture test green and certify nothing. So `FakeChrome` models the four
behaviours the protocol names -- `default` (his own folder, the page's name,
no events to any session), `allow` (the page's name), `allowAndName` (the
browser's GUID) and `deny` -- and sends events only to the session that
switched them on. The CONTROL runs the same capture with the one step that
sets the behaviour removed, and it must come back `no_download_began` with the
bytes in HIS folder. A second control lets the PAGE name the file and must
come back `file_missing`.

    A CAPTURE TEST IS WORTH WHAT ITS FAKE WOULD DO WRONG. A FAKE THAT
    CANNOT FAIL THE CAPTURE CANNOT PASS IT EITHER.

### 68.2 THE SCANNER HAS NO DEVTOOLS PATTERN, SO THE SITES ARE PINNED BY AST

`readonly.scan_source_for_mutations` does not see a DevTools `send`, and a
DevTools session can do anything a page can. Until it has a pattern, the
package's sites are pinned: exactly one `send` (in `cdp_download._send`,
which refuses any method off its closed table) and one session (in
`capture_download`), attributed through the shipped
`readonly.enclosing_function` rather than a second copy of it. The detector is
shown finding a planted second site before it is aimed at the package.

### 68.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_cdp_download.py` | its own two controls (the behaviour step removed; a page-named file), and five defects planted into the module from outside by a disposable plugin, each turning the file red: the behaviour step removed (15 of 33 red), `allow` for `allowAndName` (10), the restore dropped (5), the kind check off (2), an exception's text carried into the result (1). The AST pin's detector is shown finding a planted `send` and session in another module. |
| `tests/test_profile_pdf_download_is_blocked_on_transport.py` (re-aimed) | the detector's second vocabulary is shown returning `cdp_download_behaviour` on a synthetic DevTools source, and the context route outranking it when both appear, before either is aimed at the package; the new tripwire's caller detector is shown finding a planted caller of `capture_download` |

**A COST FOUND BY THE FIRST PLANT.** With the production timeouts a regression
took the capture file from 3 s to 264 s, because every negative path waited
out 20 s and 60 s. The test helper now passes 0.5 s bounds and the same plant
fails in 11 s. A suite that turns slow instead of red is read as a hang.

### 68.4 DECLARED DISPOSABLE

The scratch mutation plugin, the offline `J 107` call-shape reading, the
correction-vocabulary neighbour check and the census edit scripts this lane
ran are declared disposable. What they measured is in the record with its
numbers, and the capture file itself re-derives the controls on every run.

### 68.5 THE RESET AT ATTACH, AND A CONTROL THAT TAKES IT OUT (added 2026-09-24)

`cdp_bridge.attach` now hands his downloads back to Chrome's own behaviour
right after it connects, through `cdp_download.reset_download_behaviour`,
because the library's own handshake points them at a temporary directory it
deletes on disconnect. Two tests carry it, and each is shown failing:

| path | shown failing by |
|---|---|
| `tests/test_cdp_attach.py` (the REAL `attach` over a fake Playwright) | its control swaps the reset for a stand-in that claims success and sends nothing, and the shared assertion -- one reset to `default`, no context id, after the library's handshake, on a session then detached -- goes red |
| `tests/test_cdp_download.py` section 5 | its control is the hazard itself on the fake Chrome: after the library's `allowAndName` alone his own download lands in the library's folder, and after the reset it lands in his |

The AST pin moved with it: still one DevTools `send` site, and now two
session sites, the capture's and the reset's, both in `cdp_download.py`.

    WHAT A FAKE CAN SHOW IS THAT THE RESET IS SENT, IN ORDER, AND WHAT IT
    WOULD DO IF CHROME DOES WHAT THE PROTOCOL SAYS. WHETHER IT DOES IS A
    LIVE QUESTION, AND THE LANE RECORD QUEUES IT.

---

## 69. THE RECEIPT-SAFE INBOX AND THE REPLY THAT CONFIRMS ITSELF (lane-l5-messaging, 2026-09-24)

**Registered 2026-09-24.** Full record: `_audit/2026-09-24-lane-l5-messaging.md`.
Numbered 69 by the orchestrator's allocation for this lane, so parallel appends
do not collide.

Two blocks, each measured twice before this lane. Opening an unread
conversation can show its sender a "seen", and `/messaging/` opens one of
LinkedIn's choosing, so the live lane held three inbox rows; and
`linkedin_send_message` could never report SENT, because the only surface that
could confirm a send was forbidden until `WRITE-CLASS-B`.

### 69.1 THE COMPOSER IS THE RECEIPT-FREE LIST, AND A ROW NAMES NO THREAD

Measured offline on two gitignored captures of 2026-09-20, shapes and counts
only: `/messaging/compose/` draws the whole conversation list with zero
conversation messages and zero rows marked active, against one of each on
`/messaging/` captured the same minute. No attribute on any row, or on any
descendant, carries a thread identifier. So a list can be read without opening
anything, and no list can say which row a given thread id is -- which is why
the receipt guard refuses on ANY unread rendered row, not on "that" row.

    A LIST THAT CANNOT NAME ITS ROWS CANNOT BE ASKED ABOUT ONE OF THEM.
    REFUSE ON THE WHOLE, AND SAY WHAT THE WHOLE LEAVES OUT.

### 69.2 A SEND CONFIRMS ITSELF BY A DELTA, NOT BY A REDRAW

A page that just took a click redraws optimistically. `send_reply` therefore
reads SENT off a FRESH load of the conversation he named, and requires three
things at once: his exact words as the last message, that message without the
`--other` modifier, and the count of messages carrying exactly those words up
by EXACTLY ONE against the preview's before-count. The NOT-SENT reading is
taken in place first, before the reload erases it.

    AN IDENTICAL EARLIER MESSAGE IS NOT A SEND. ONLY THE DELTA IS.

### 69.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `linkedin_server/threads.py` -- `read_conversation_list`, `receipt_guard`, `list_opened_a_conversation` | `tests/test_messaging_threads.py`: four DERIVED unread worlds (a class token, a hidden word, a badge, an accessible name), each flipping exactly its own row; the guard refusing an unread row (and naming the position), refusing a list page that opened a conversation even with the opt-in, refusing no rendered rows, an unreadable list and a landing off the composer; the tools refusing BEFORE the conversation is loaded (one load recorded) |
| `threads.read_thread`, `reply_state`, `seen_state`, the in-page text match | the same file: a sponsored conversation, a restored draft, a recipient box and an unrendered page each read UNKNOWN with the reason; the read indicator `not_drawn` (measured) and `drawn` (derived) worlds; exact, partial, case-changed and whitespace-changed words; a conversation redirected elsewhere is not read |
| `writes.py` -- spec `send_reply` and its arms; `threads.reply_send_gate`, `threads.reply_verdict`, `threads.name_the_reply_recipient` | `tests/test_send_reply.py`: no grant (writes off; no token, `None`, `True`, forged; unredeemed; a non-grant -- zero navigations), another thread, other words, another action, a second use at both doors, and the second-use guard SHOWN FAILING when its flag is cleared (the replay types and sends again); SENT, NOT SENT and UNKNOWN end to end; an identical earlier message refused as a send; Send not pressed when the fill did not turn it on, nor when the box holds other words than his (`5_words_not_exact`, two lengths kept and no text); the click refused before typing on a landing in another conversation, and over a draft; the title kept out of `grant.preview` and every receipt |
| `writes._verify_after` -- `send_message` read back in place | `tests/test_send_message_gate.py::test_verify_after_reaches_the_to_state_only_through_the_conversation_read_back` -- it replaced the test that pinned SENT unreachable: the two composer readings never SENT, a conversation drawn with his words SENT, other words UNKNOWN |
| `scripts/check_write_classes.py` -- R2 and R3 may carry `built:` and `queued:` | `tests/test_write_classes.py::test_red_on_an_r1_line_left_classify_only` (the rule that remains) and `test_an_r2_line_may_record_a_build_or_a_blocker` |
| `threads` -- every conversation selector scoped to `<main>`; `RECIPIENT_BOX_SELECTOR` named by the composer's own typeahead; `EVIDENCE_EVENT_SELECTOR` and `EVIDENCE_ACTIVE_ROW_SELECTOR` page-wide (69.5) | `tests/test_messaging_threads.py`: `test_the_global_search_box_is_a_combobox_and_not_a_recipient_box` (counts `(1, 0)` on the thread, `(2, 1)` with the typeahead drawn), `test_the_composer_is_not_a_conversation_and_its_recipient_box_says_so`, `test_an_open_overlay_bubble_is_not_this_conversation`, `test_a_conversation_the_overlay_draws_counts_against_nothing_was_opened`; and the RED REPRODUCTION -- the fixture change alone, under the shipped selector, failed 17 of 63 lane tests |

### 69.4 DECLARED DISPOSABLE

The scratchpad probes this lane ran over the two captures -- overlay markers,
payload markers, row structure, form controls, the thread view and the header,
and the four added after the first build (landmarks, comboboxes, the recipient
box's naming, and the old-against-scoped selector comparison) -- are declared
disposable. What they measured is recorded with its numbers in
the lane record's section 1, and the structure is carried by
`tests/fixtures/synthetic/messaging_compose_list.html` and
`tests/fixtures/synthetic/messaging_thread.html`, which the suite re-reads on
every run.

### 69.5 A ROLE IS NOT AN IDENTITY -- AND A FIXTURE CUT TO ONE REGION CANNOT CONVICT A LEAK

Found after the first build by a probe of the captures, before any live
use. The reply reader counted recipient boxes as `[role="combobox"]` -- "a
thread has nobody to choose" -- and LinkedIn's global search input is a
combobox on EVERY page: 2 on the composer capture (the search and the
composer's own typeahead), 1 on the `/messaging/` capture (the search
alone), 0 inside any reply form, and the search is outside `<main>` on
both. Every real conversation would have read "not a conversation" and no
reply could ever have been typed. The gate failed CLOSED, so nothing unsafe
could follow -- and no test saw it, because every synthetic world had been
cut to the messaging region and drew no global navigation.

    A SELECTOR THAT NAMES ONLY A ROLE COUNTS EVERY WIDGET OF THAT ROLE ON THE PAGE.
    SCOPE TO THE LANDMARK THE THING LIVES IN; NAME IT BY ITS OWN COMPONENT.
    A FIXTURE MUST DRAW THE CHROME EVERY PAGE DRAWS, OR NO TEST CAN SEE A LEAK INTO IT.

The fix was measured before it was written: each of the 17 selectors, old
spelling against `<main>`-scoped, on both captures -- no count moved except
the recipient box (composer 2 -> 1, `/messaging/` 1 -> 0). One exception is
deliberate: RECEIPT EVIDENCE stays page-wide, because a conversation bubble
the overlay draws outside `<main>` has still been displayed. Aim is
`<main>`; a receipt is the whole page.

### 69.6 FOURTEEN MUTATIONS, FOURTEEN KILLS

Each load-bearing condition was broken ALONE in a scratch copy of the tree
and its named test run. Ten at `899b24b` (a commit on the lane's branch;
`899b24b` does not resolve on `master` until the branch merges): the
unread word signal, the
guard's refusal on an unread row, the list page's opened check, the reply's
delta (`== was + 1` weakened to `>= was`), the send gate's transition check,
the title's copy into a NEW dict, the landing check before typing, the
landing check in the preview, `send_message`'s in-place read-back, and the
reply verdict's authorship condition. Four more over the fix: the send
gate's words check removed, the recipient box put back to any combobox,
the receipt evidence scoped to `<main>`, and the conversation's messages
unscoped. Each unmutated copy passed its tests; each mutation failed its
test AT THE ASSERTION NAMED FOR IT, not at an import or a collection
error, and every file was restored byte for byte.

### 69.7 A NEW TARGET KIND MUST REACH EVERY HARNESS TABLE KEYED BY KIND

`send_reply` shipped with a new `target_kind`, `thread_and_text`, and
`tests/refusinggrant.py` had no synthetic target for it. The KeyError did not
fail one case: the page-string guard drives each writes reader with EVERY
shipped spec, so five readers (`perform`, `_live_control`, `_verify_after`,
`_recipient_gate`, `_typeahead_gate`) could no longer be driven for any spec
at all. Three more tables keyed by kind or component had the same hole. The
179-file gate found all of them; nothing in the lane's own tests could.

    A KIND-KEYED HARNESS THAT RAISES ON AN UNKNOWN KIND STOPS MEASURING EVERY
    CASE IT SHARES A CALL WITH. ADD THE KIND TO EVERY TABLE BEFORE THE SPEC SHIPS.

### 69.8 A TRANSFORMED PAGE STRING IS STILL A PAGE STRING

`threads.read_thread` returned each file input's `accept` attribute
lowercased and cut to an alphabet. The page-string guard's plant is matched
as a case-sensitive substring (`tests/plantedpage.py`), so the lowercased
copy, its space removed, read CLEAN. It is a closed token now.

    A NEEDLE MATCHED BY SUBSTRING CERTIFIES ONLY THE SPELLINGS IT WAS GIVEN.
    A CLOSED VOCABULARY IS THE ONE SHAPE IT CAN CERTIFY WHOLE.

### 69.9 A CONTROL PLANTED IN A SHAPE NO CAPTURE HOLDS CERTIFIES ONLY THE PLANT

`dom.read_thread_reply_surface` counted recipient boxes by an aria-label, and
its control planted the composer's box WITH that aria-label -- so reader and
control agreed with each other and not with LinkedIn. The measured box is named
by a `<label for>`: on the composer capture the aria-label selector finds 0 and
the role-and-name selector the send gate types into finds 1. The reader read the
composer as a conversation, the one confusion that field exists to refute.
Found at integration (2026-09-24); the new control, in the measured shape, was
RED on the unfixed reader.

    A CONTROL MUST BE BUILT IN THE SHAPE THE CAPTURE HOLDS, OR IT TESTS THE
    READER AGAINST ITS AUTHOR'S ASSUMPTION INSTEAD OF AGAINST THE PAGE.

| path | shown failing by |
|---|---|
| `dom.read_thread_reply_surface` -- recipient boxes by `dom.compose_recipient_selector()` | `tests/test_thread_reply_surface.py::test_the_composer_is_counted_in_the_shape_it_was_measured_in` (red first: 0 against 1) and `test_the_global_search_combobox_is_not_a_recipient_box`; mutation M15 puts the aria-label back and the first fails |

### 69.10 A NAVIGATION READER THAT RESOLVES ONLY CONSTANTS CANNOT SEE A HELPER, A MODULE OR A WRITE

The named-cost reader (`tests/test_a_named_cost_names_a_tool_that_can_incur_it.py`)
resolved config constants and census keys and kept anything else as unparsed
source. Three of this lane's tools navigate through `threads.COMPOSE_URL`, a
local bound to `threads.thread_url(...)`, and `_write_tool("send_reply")`,
none of which unparses to `/messaging` -- so the closed claim it guards stayed
green by not seeing them. It now resolves all three by AST, and a planted
source, RED on the old reader, holds each shape; a write whose spec is a job
posting is its control.

    A STATIC READER THAT KEEPS WHAT IT CANNOT RESOLVE AS SOURCE TEXT MUST BE
    SHOWN A PLANT OF EVERY SHAPE THE CODE USES, OR ITS SILENCE IS BLINDNESS.

| path | shown failing by |
|---|---|
| the reader's module-constant, helper and write-spec resolution; the second clause of the messaging sentence, checked in both copies | `test_the_reader_resolves_a_module_constant_a_helper_and_a_write_spec` (red first on the old reader); mutations M16 (write-spec branch dead) and M17 (module-constant branch dead) each fail it; `test_every_tool_the_second_clause_names_exists_and_loads_messaging` |

### 69.11 A SECOND DOOR IS PINNED BY WHO MAY CALL IT, AND A PENDING MITIGATION BY ITS FLIP (the named-person route, 2026-09-27)

Lane L5's follow-up, on ruling `THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET`; the
record is the lane file's "Follow-up: the named-person route". Two acts load
the ONE profile a caller names. The read door was not widened: a SECOND door,
`readonly.assert_named_profile_url`, admits exactly
`https://www.linkedin.com/in/<segment>/`, and what makes it a door rather than
an allowlist line is WHO may ask for it.

    A DOOR ADMITS AN ADDRESS FOR EVERY CALLER. WHEN THE RULING IS ABOUT WHO,
    PIN THE CALLERS -- THE ONE FUNCTION THAT ASKS, AND THE FILES THAT NAME IT.

A same-name stranger was the first thing the tests caught: a page naming its
owner consistently still drew, in a side card, a control naming somebody else
with the owner's name, and the in-page comparison matched it. A control is the
owner's only INSIDE the owner's topcard.

    A NAME COMPARED ACROSS THE WHOLE PAGE FINDS EVERY PERSON WHO SHARES IT.
    SCOPE THE MATCH TO THE CONTAINER THAT IS THE PERSON, OR REFUSE.

The mitigation the lane may not build (lane G owns the sanitiser) is held as
strict xfails over what each READER returns for a planted name, and an
adoption dry-run -- lane G's WIP sanitiser wired into the seam by a scratch
plugin -- flipped seven of the nine, leaving exactly the two a string field
cannot satisfy (a marker beside a list name).

    A FAILING-UNTIL-ADOPTED TEST IS WORTH ITS MARKER ONLY IF THE ADOPTION HAS
    BEEN SHOWN TO FLIP IT. RUN THE ADOPTION ONCE, IN SCRATCH, BEFORE IT LANDS.

A cold re-check refuted six claims of the first build, each DEMONSTRATED on the
synthetic profile, and three of them are lessons wider than this route. The
press was a page-wide `control >> nth=K`: Playwright re-resolves a selector
whose element is re-rendered while the press retries, and a stranger's control
drawn earlier in the page mid-press took position K and the press.

The first fix scoped the position to the person's topcard, and a warm
re-check put the stranger's control INSIDE the topcard, and then in a second
element whose id ends Topcard: the press followed the position both times.
The press now carries no position -- the topcard must hold exactly one control
of the kind, and the press is STRICT, so a second match at press time throws
(measured first: Playwright's page.click is not strict unless asked).

    A POSITION IS AN ADDRESS ONLY WHILE THE LIST HOLDS STILL, AND A PRESS
    THAT RETRIES RE-READS THE LIST. DO NOT SCOPE THE POSITION -- REMOVE IT:
    REQUIRE THE ONE MATCH WHEN READING, AND PRESS STRICTLY.

A second warm re-check drew strictness's own limit: the owner's control
replaced IN PLACE by somebody else's is still one match, and was pressed; the
receipt then read NOT SENT off a fresh render. What the press cannot bind, the
receipt now re-checks before it claims anything.

    STRICTNESS BINDS THE COUNT, NOT THE PERSON. WHERE IDENTITY CANNOT BE
    RE-CHECKED AT THE PRESS, THE RECEIPT MUST RE-CHECK IT BEFORE IT CLAIMS.

The Message gate counted composers -- none before the press, one after -- and
a conversation headed by somebody else, and one drawn during a press that
opened nothing, both took his words and read SENT.

    COUNTS CANNOT SAY WHOSE. BEFORE WORDS GO INTO A CONVERSATION, COMPARE WHO
    IT IS WITH, IN THE PAGE -- AND AGAIN BEFORE SEND.

And the warm re-check drew the limit of that comparison: a same-name
stranger's conversation passes it. A name is what the page shows; identity is
a link or an id, and the bubble that would carry one has never been captured.

    NAME EQUALITY IS NOT IDENTITY. WHERE ONLY A NAME CAN BE COMPARED, SAY SO,
    AND MAKE THE IDENTITY-BEARING FIELD THE CAPTURE'S FIRST QUESTION.

And the door's percent-encoded unit admitted every octet, so an encoded space
carried a two-word name through a parser whose literal rules refuse spaces.

    AN ENCODED UNIT MUST NOT READMIT WHAT THE LITERAL RULES REFUSE. ADMIT ONLY
    THE OCTETS THE ENCODING IS FOR, AND HOLD THE DECODED FORM TO THE RULE.

The fix round found one more by itself: `tests/test_selectors_resolve.py`
enumerates `dom.py`'s `*_selector` builders and resolves each, and it was red
for the whole build on a builder this route added -- every gate list had been
hand-built from the files the build touched, and that guard is coupled by a
naming convention, not an import.

    A GUARD COUPLED BY CONVENTION IS INVISIBLE TO A HAND-BUILT GATE LIST. TAKE
    THE LIST FROM THE ANALYSER; AND NAME A NEW BUILDER SO THE ENUMERATION SEES
    IT.

And the first fix for the receipt's leak -- a failed press reported by its
type alone -- turned another lane's guard red: the apply flow's test proved
its second click was attempted by finding that click's selector in the very
library text the fix removed. The line is now COMPOSED from what the package
knows at the call -- the type, the call's kind, the selector it built.

    WHEN A FIX REMOVES LEAKY TEXT, ASK WHAT EVIDENCE RODE IN IT. REBUILD THAT
    EVIDENCE FROM WHAT THE PACKAGE ITSELF KNOWS, RATHER THAN DROPPING IT.

| path | shown failing by |
|---|---|
| `readonly.assert_named_profile_url`, `named_profile_url`, `valid_named_profile_segment`; `browser.LinkedInBrowser.goto(named_profile=True)` | `tests/test_named_profile_route.py` section 1: one shape admitted, no exemption from the forbidden list, the read door still refusing every such address, the browser swapping doors only when asked; mutations N1 (forbidden check removed) and N2 (always the second door) each kill a named test |
| the door's encoded unit, a non-ASCII octet only, the DECODED segment held to letters, digits, hyphens and underscores and never one of the six letters that draw as nothing or as blank space (derived by a sweep of every code point by name), and both WriteSpec patterns; the door's shapes and that tuple pinned in `tests/test_readonly_boundary_invariant.py`'s freeze | `test_no_encoding_lets_back_in_what_the_segment_refuses` (sixteen segments), `test_the_write_specs_own_address_pattern_refuses_an_encoded_ascii_octet`, `test_a_vanity_name_with_a_non_ascii_letter_is_still_admitted`; mutations N21 (any octet again), N22 (the decoded form unchecked), N23 (the Connect spec's pattern widened), N36 (the blank letters admitted), N39 (the two Egyptian blanks admitted) |
| the press with no position -- `dom.topcard_invite_control_selector()`, `topcard_message_control_selector()`, the topcard's per-kind counts `dom.NAMED_PROFILE_JS` returns, and `perform`'s strict press and fill (`strict=press_strictly` on the press, over `writes.STRICT_PRESS_ACTIONS` since lane L5's merge of master 52b55b6, and `strict=fill_strictly` on the fill, the named acts only) | `test_a_re_render_during_the_press_cannot_hand_it_to_a_stranger`, `test_a_re_render_during_the_message_press_cannot_hand_it_to_a_stranger`, `test_a_second_match_drawn_mid_press_stops_the_press` (inside the topcard; a second topcard), `test_a_second_send_drawn_during_the_send_press_stops_it`, `test_a_topcard_holding_a_second_control_of_the_kind_is_refused`, `tests/test_selectors_resolve.py`; mutations N9 and N35 (a second control of the kind allowed, in Python and in the page), N24 and N31 (Connect and Message pressed page-wide), N32 (not strict) |
| what strictness cannot bind, re-checked by the receipt -- `connect_verdict`'s in-place reading (no control naming the person right after the press reads UNKNOWN, never NOT SENT) and `message_verdict`'s `conversation_is_theirs` (read after Send by the page's own comparison) | `test_a_control_swapped_in_place_mid_press_is_never_reported_not_sent`, `test_a_conversation_swapped_in_place_during_send_is_never_read_as_his`; mutations N37 and N38 |
| WHOSE CONVERSATION -- the holding bubble's title compared in the page, `opened_conversation_gate`'s condition 6, `composer_send_gate`'s sixth refusal, the bounded wait | the parametrised refusals (somebody else's; a group that includes the person), `test_a_conversation_the_press_did_not_open_never_takes_his_words`, `test_the_title_compared_is_the_one_on_the_conversation_holding_the_composer` (two bubbles, both orders), `test_send_is_not_pressed_when_the_conversation_changes_hands_after_the_fill`, `test_a_conversation_drawn_a_moment_after_the_press_is_still_found`; mutations N25 (the opened gate's check removed), N26 (the send gate's), N27 (containment for equality), N28 (no wait), N34 (the first bubble's title read) |
| a failed press, fill, choice or upload reported by its exception's TYPE alone, unless the refusal is this package's own -- lane G's rule in `perform`, which REPLACED this lane's composed `writes.describe_click_error` (the type, the call's kind and the selector) at lane L5's merge of master 52b55b6; this row read "`writes.describe_click_error` -- ... never by the browser library's own text" until then | `test_a_press_that_fails_is_reported_by_its_type_and_names_nobody` (both acts, a press held under a transparent layer until it times out: `TimeoutError`, and the selector in `clicked.selector`); the composer's unit test and mutations N29 and N33 went with the function |
| the callers pinned -- only `writes._load_named_profile` passes `named_profile=`, only `browser.py` and `writes.py` name the door, and the loader refuses every other spec; `tests/test_probe_navigation_budget.py`'s `SECOND_DOOR_GUARD`, admitted for that one (file, function) | `test_exactly_one_function_in_the_package_asks_for_the_named_door`, `test_the_second_door_is_referenced_only_by_the_browser_and_the_loader`, `test_the_loader_refuses_every_spec_that_is_not_a_named_person_act`; mutations N3 (loader stops refusing) and N4 (loader navigates without the door -- the package-navigation guarantee goes red) |
| `named_profile` -- the target parser, the landing veto, the topcard-scoped control states, the opened-conversation and send gates, the SENT delta, whom it resolved to; with `dom.NAMED_PROFILE_JS` and `perform`'s open-then-type branch | the same file, sections 2 to 6, over `tests/fixtures/synthetic/named_profile.html` (SYNTHETIC: no third party's profile has been captured) and its asserted derivations; mutations N5 to N18 -- in `named_profile`, in the page's script and in `perform` -- each kill the test named for them (39 of 39 killed in all -- N1 to N39 -- each file restored byte for byte) |
| `people_seam.person` -- since lane L5's merge of master 52b55b6 the ONE builder of every write preview's people record (the named acts' `whom_this_resolves_to`, `send_reply`'s and `send_invitation`'s `who_this_would_reach`), lane G's `people_data.Person` with a headline the page does not draw ABSENT; the two conversation readers build lane G's records directly. This row named the seam's four routes and twelve strict xfails until the merge | `tests/test_people_seam.py`: routing tests for the three previews, and the TWELVE mitigation-2 tests -- three properties by four outputs -- passing with no marker on the merged tree, each beside a control showing its plant arrived |

**DECLARED DISPOSABLE:** the scratch probes of the captures (`np_inventory`,
`np_controls`, `np_titles`, `np_topcard_probe`, `np_topcard_fixture_probe`),
the adoption dry-run plugin (`np_adopt/`), the mutation runners (`np_mutate.py`,
`np_mutate2.py`, `np_mutate3.py`), the bubble-header probes
(`np_bubble_probe*.py`), the strictness and invisible-letter probes
(`np_strict_probe.py`, `np_di_letters.py`, `np_blank_letters.py`), the re-freeze attributions
(`np_refreeze2.py`, `np_refreeze3.py`) and the gate runners and list builders
-- all under the lane's scratch directory. What they
measured is in the lane record with its numbers; what they check is carried
by the two test files above.

### 69.12 A COMMENT THAT CLAIMS A LIBRARY'S BEHAVIOUR IS A CLAIM ABOUT A CALL ARGUMENT (lane L5's merge of master 52b55b6, 2026-09-27)

Eight sentences in the package said Playwright's strict mode held a press to
one element, and `perform` passed no `strict=` for any of the five actions
they described -- so the property did not exist, and nothing could notice: a
comment is not executed, and every test of those actions was green. The
orchestrator's call: make the code match where each action's fixtures show
exactly one match. A recording run over their tests counted every press
before it was made -- 76 presses, none counting 0 or 2 -- and five actions
joined the named acts in `writes.STRICT_PRESS_ACTIONS`; `follow_company`
joined on its three captures' static count, its prefixed control never drawn
by any fixture, and its comment says so.

    A SENTENCE THAT SAYS WHAT A LIBRARY DOES TO A CALL IS A CLAIM ABOUT THAT
    CALL'S ARGUMENTS. PIN THE SENTENCE TO THE ARGUMENT, OR THE ARGUMENT CAN
    LEAVE AND THE SENTENCE STAYS TRUE-SOUNDING.

And the reader-leak harness recorded the named-person namer `clean` having
read nothing: driven by signature, it got an observation built off the planted
page, whose identity reading is never confirmed, and took its first-line
early return -- the false clean lane G found in group_leave's readers.

    A READER THAT GATES ON AN OBSERVATION IS MEASURED ONLY PAST THE GATE. GIVE
    THE HARNESS THE OBSERVATION THE SERVER WOULD HAVE MADE, OR IT MEASURES THE
    GATE AND CALLS THE READER CLEAN.

| path | shown failing by |
|---|---|
| `writes.STRICT_PRESS_ACTIONS`, `perform`'s `press_strictly` / `fill_strictly`, and a pinned table of the eight claim sentences, each naming its action | `tests/test_a_strict_mode_claim_is_a_strict_press.py`: the set pinned by name; the click and fill arguments read off the syntax tree; every claim-shaped sentence counted off the package source against the table; `test_the_claim_rules_are_shown_failing` (a planted sentence is counted; an action dropped from the set turns its two sentences red); and through the real call, a second OFF control drawn mid-press stops the `mark_company_interest` press with `Error`, while the same world pressed without the set's membership is pressed |
| the reader-leak harness's `AS_SHIPPED` variant for `named_profile.name_the_profile_target`: a planted page that CONFIRMS the named profile's identity and draws the plant as its owner, with the facts `observe` records there | `tests/test_readers_emit_no_page_string.py::test_the_named_profile_namer_is_driven_through_a_real_read`: the shipped variant returns the plant inside a people record while every signature variant alone reads `clean`; the baseline records `returns_records`, so a namer that stopped reading the page, or printed outside the record, fails the ratchet |
| `tests/test_selectors_resolve.py`'s `build_all` names every selector once | `test_build_all_names_every_selector_once`: the file with its repeated key put back convicts that key by name, and both label aims are built and resolved |

**DECLARED DISPOSABLE:** the strict-press recording run
(`strict_measure/`: its plugin, launcher and analysis), the merge's
hunk and resolution scripts (`np_hunks.py`, `np_resolve.py`, `m_*.txt`),
the duplicate-key scan (`np_dupkeys.py`, shown failing on its own plant), the
surface and freeze measurements (`np_measure_surface.py`,
`np_refreeze_merge.py`), the census re-pin (`np_repin_census.py`) and the
offline guard its local gates ran under (`offline_plugin/np_offline.py`,
shown working on its own control first, and its launcher
`np_run_offline.py`) -- all under the lane's scratch directory; their numbers
are in the lane record. The guard is DISPOSABLE HERE AND NOT IN GENERAL: its
finding -- eleven tests in two files send a browser to LinkedIn -- is the lane
record's I.5, left for the owners of the shared browser fixtures.

### 69.13 A NAME IS NEVER THE AIM, AND A RETIRED WRITE TAKES ITS INSTRUMENTS WITH IT (the name-aimed debts, 2026-09-27)

The orchestrator's order of 2026-09-27 23:36 (PEOPLE-DATA-MITIGATIONS, mitigation
6): `linkedin_send_invitation` is aimed by the person's profile link, compared in
the page against each rail card's own link; `linkedin_send_message`, aimed by a
name typed into a typeahead, is RETIRED in favour of
`linkedin_message_from_profile`; lane G's name-aimed debt table is empty and
pinned empty. Full record: `_audit/2026-09-24-lane-l5-messaging.md`, "The
name-aimed debts".

Three findings worth carrying out of it:

    A STRICT PRESS IS ONLY TESTED BY A REDRAW THAT DETACHES WHAT WAS PRESSED.
    Playwright retries an intercepted press on the SAME element handle and
    re-resolves the selector only when that element leaves the document. A
    redraw that merely ADDS a second match leaves the handle connected, the
    press lands, and strictness never gets its second look -- measured: the
    first draft of the mid-press test was red for exactly that reason.

    A LOG-ABSENCE CHECK MUST NAME THE LOGGER THE PACKAGE WRITES THROUGH, AND
    PROVE THE CHANNEL HEARS THE LEVEL IT CHECKS. `caplog.at_level(DEBUG,
    logger="linkedin_server")` set a logger nothing uses; the package logger
    `linkedin` stayed at INFO, every DEBUG line was dropped before capture, and
    "nothing logged the needle" could not fail for a debug record. Found by the
    rewrite's first control reading an empty channel. Twelve more sites set
    DEBUG on the ROOT logger and have the same blind spot (the lane record
    lists them; not fixed under this order).

    MEASURE THE REFERENCE GRAPH BEFORE CUTTING A WRITE OUT. What a retirement
    may delete is what nothing else reaches once the write path is gone -- in
    the package, in the scripts, and in the probes -- and that is a
    measurement (an AST walk of every use), not a reading of the code's
    comments. It kept the read-side selectors a thread reader still counts, and
    it found the one probe whose deletion the retirement forced.

| path | shown failing by |
|---|---|
| `dom.rail_invite_control_selector`, `dom.read_invitation_rail`, `writes.aim_invitation_by_link`, the `rail_profile` target kind, and `send_invitation` in `STRICT_PRESS_ACTIONS` | `tests/test_an_invitation_is_aimed_by_a_link.py` in a real headless Chromium over synthetic rail cards whose buttons record their own presses: two cards, a card with two people's links, a card with two controls and a control in no card each read as no aim; the builder refuses seven shapes; and a SECOND CARD drawn mid-press stops the strict press while the same world pressed without strictness lands on the card drawn first -- not his. The selector was run first over the 16 captures holding invitation buttons: 44 of 44 exactly one, the card's own control |
| `tests/test_needle_never_escapes.py`, rewritten around the link, on the package logger with a control record | its first run, still on the old logger name, read an EMPTY channel and the control ("the unreadable rail was not logged at all") failed -- measured, and the reason the logger name changed; a reader driven over a page whose library error quotes the selector keeps only the error's type |
| `tests/test_no_write_is_aimed_by_a_name.py::test_no_debt_is_left`, and the file's controls rebuilt on a planted NAME kind | the file went red on this branch's first commit exactly as designed ("send_invitation is no longer aimed by a name. The debt is paid: delete its entry") before its entry went; the rebuilt controls fail on plants whether the real table holds one entry or none |
| `linkedin_open_messaging`'s five pills, as `dom.MESSAGING_FILTERS` and a schema enum, checked before a page loads | `tests/test_the_folder_choices_are_not_filter_values.py`: `focused` and `other` refused before a session opens, while the control, `inmail`, enters one -- so the fake that records entry is shown able to see it |

**DECLARED DISPOSABLE:** the rail measurements (`np_rail_links.py`,
`np_rail_xpath_check.py`), the reference-graph tools that decided what the
retirement could cut (`np_reach.py`, `np_dom_graph.py`, `np_dangling.py`), the
edit scripts (`d_*.py`) and the module launcher that ran the baseline writers
under the offline guard (`np_module_offline.py`) -- all under the lane's
scratch directory; their numbers are in the lane record. RETIRED WITH THE WRITE,
their findings kept in `_audit/2026-09-03-typeahead-name-matching-is-dead.md`
and in git: `scripts/_probe_typeahead_commit.py` and its test, and the gate
tests `tests/test_send_message_gate.py`, `tests/test_typeahead_gate.py`,
`tests/test_click_is_not_its_own_evidence.py` and
`tests/test_the_needle_is_matched_as_a_bare_substring.py`.


### 69.14 A READ THAT SPENDS A VIEW IS CONFIRMED BEFORE IT, AND A READER IS REBUILT OVER THE PAGE THAT REFUSED IT (the read he names, 2026-09-28)

Three findings, and the instruments that hold them.

**THE CONFIRMATION MUST PRECEDE WHAT IT CONFIRMS.** The operator permitted a read of a profile he
names on the mitigation "a single-use confirmation for each view, stating the possible trace". The
named acts' previews LOAD the profile -- for them the load is part of the act he ordered -- and the
obvious build copies them, which would spend the view before he confirmed it. So the read's preview
loads nothing, and names the member by the one address it resolved; the record comes back from the
confirmed call.

| instrument | what it holds | shown failing |
|---|---|---|
| `tests/test_named_profile_read.py` | the preview opens no browser, asks the door first and mints one token; the token reads once, one profile, 120 s, and a token that would be refused opens no browser; a name never reaches a browser or a grant; one load, through the second door; the landing compared by ASCII case only, member ids exactly, an empty landing vetoing; the record; groups absent; nothing kept; no script names the read; one tool reaches its loader | five controls: a preview that opens a browser, a reusable token, a read of the groups, a probe naming the read, the landing veto removed -- each caught by the real test it plants against; and the cold check's cases, 15 of 18 red on the first rebuild's code |

**A READER BUILT OVER AN INVENTED PAGE IS A GUESS UNTIL THE LIVE PAGE REFUSES IT.** The named acts'
reader matched the Message control by its label, `Message <name>`, measured on people cards; the live
topcard draws it with no label, twice, one hidden, and every labelled Message control on that page
is somebody else's. The first live Message refused -- safely -- and the capture it left is the
fixture's structure now. ONE SOURCE: the live lane's tracked copy of that capture
(`tests/fixtures/live2/first_degree_profile.html`) is the live-true source; this lane's page is built from the same
capture,
because the tracked copy reduces the person and the member ids the reader needs.

| instrument | what it holds | shown failing |
|---|---|---|
| `scripts/_build_named_profile_skeleton.py` + `tests/test_named_profile_live_skeleton.py` | the built page is the capture's structure (digest `iefnpejnhfajibng`, printed from the skeleton, and the digest of the live lane's TRACKED copy of the same capture) and a fixed point of its builder; the builder keeps only LinkedIn's words on the live lane's list, and a kept attribute only inside its closed vocabulary | an svg deletion changes the digest, of the page and of the source; a text edit breaks the fixed point -- AND THAT CONTROL FAILED FIRST: the builder kept any non-shape text, so a hand edit survived its own fixed point; a canary in `role`, `dir` and `aria-current` breaks it (the cold check found it surviving); a capture that draws an Interests section keeps it (found written as "Example text", which made the `N 178` check unfailable) |
| the same file | the old gate's conditions read zero on the live page; the rebuilt reader finds one visible owner's control whichever row is hidden, refuses both shown, and refuses the tracked source, which names no one | the old reader, run before the rebuild, refused it exactly as live; a hidden control counted reads two |

**A GATE THAT RE-DERIVES WHAT THE PRESS WILL FIND IS A SECOND OPINION -- AND IT DISAGREED.** The first
rebuild judged, in the page, what its own `querySelectorAll` found and its own visibility test
said; the press resolves through Playwright's engine. A cold verifier built pages where the two
disagree -- `visibility:collapse`, a shadow root, `display:contents`, `content-visibility`, a closed
`<details>`, a stranger's card nested inside the owner's -- and asked, with a trial click, what the
strict press would reach. On six the gate passed and the press would have reached a control that is
not the owner's. The gate now counts and judges exactly the elements the press selector resolves,
in the press's own engine.

| instrument | what it holds | shown failing |
|---|---|---|
| `tests/test_named_profile_adversarial.py` | 12 pages built by script from the two committed ones: the gate's visible count equals the press selector's count in Playwright's engine; the seven that put a stranger's control within reach are refused; where the gate passes, the one element the press resolves is the owner's | 22 of its 34 cases red on the first rebuild's reader |
| `dom.CONTROL_FACTS_JS` via `evaluate_all` in `dom.read_named_profile`, declared in `tests/test_readonly.py` | ownership judged on the engine's own resolution, one call site, every returned field re-closed by `dom._closed_facts` | the readonly scanner refused the first draft's three call sites until they became one, declared with its argument |

    A PREVIEW THAT DOES WHAT IT PREVIEWS IS NOT A PREVIEW. WHEN THE COST IS THE LOAD, THE
    CONFIRMATION COMES BEFORE THE LOAD, AND THE PREVIEW SAYS WHAT IT DID NOT READ.

    A FIXED POINT PROVES NOTHING ABOUT THE VALUES A BUILDER KEEPS VERBATIM. A BUILDER THAT
    PASSES UNKNOWN TEXT THROUGH IS A FIXED POINT OF ANY EDIT; KEEP ONLY WHAT A CLOSED LIST NAMES.

    A GATE MUST ASK THE PRESS'S OWN ENGINE. A SECOND ENGINE'S ANSWER TO "WHICH ONE WILL IT
    PRESS" IS A PREDICTION, AND A PAGE CAN BE BUILT WHERE THE PREDICTION IS WRONG.

The member-link interface words this lane first narrowed (`MEMBER_LINK_INTERFACE_TEXT`) were
superseded in the merge of master 02560b0 by the live lane's `MEMBER_LINK_INTERFACE_WORDS`, which
skips the word and still reads the name after it; see that lane's record.

DECLARED DISPOSABLE: the lane's scratch inspectors of the skeleton (structure, hooks, controls, card
ids), which printed shapes and counts once to decide the rebuild; the cold verifier's world builder
and trial-press script, whose worlds live on in `tests/test_named_profile_adversarial.py`; and the
two measurements that decided the reconciliation -- the composer-link member comparison and the
tracked-copy digest -- whose second is now a test.


### 69.15 A LITERAL THAT REPEATS A MEMBER IS A SILENT COLLAPSE, AND A BLOCKER IS WRITTEN FROM THE CAPTURE, NOT THE CALL (the orchestrator's calls of 2026-09-28 12:32)

**A SET THAT HOLDS TWO OF ITS THREE NAMES RAISES NOTHING.** `_FETCH_NAMES` read
`{"urlopen", "urlretrieve", "urlretrieve"}` for five weeks. A set keeps one of a repeat and a dict
keeps the later value; Python raises on neither, so a reader counts what was written and the program
holds less. Two scratch walkers found it the same day; nothing in the suite had ever asked.

| instrument | what it holds | shown failing |
|---|---|---|
| `tests/test_a_literal_repeats_no_member.py` | no set display (nor `set()`/`frozenset()` over a list or tuple display) and no dict display in any committable Python file holds two members Python would collapse -- equal constant values, or the same bare name or dotted attribute; a member that may evaluate differently is never compared; a file that does not parse fails, never skips; declared always-run in `scripts/impact_gate.py` | red on `tests/test_api_call_sites.py` as it stood, one offender at line 83; its controls plant the line verbatim and each kind of repeat |

**A CALL NAMES THE ROUTE IT EXPECTS; THE CAPTURE NAMES THE ROUTE THERE IS.** The call read four rows
as sections of a named member's profile. The first-degree capture drew two of them as links into
people search, an admitted address this server already composes -- so one row's second blocker was
not needed and another's was a different build. Each cell was written from the capture, the call's
blockers taken in turn and marked, and the difference put back to the caller.

    A LITERAL THAT REPEATS A MEMBER SAYS LESS THAN IT LOOKS. PARSE FOR THE REPEAT; PYTHON NEVER
    WILL.

    BEFORE WRITING A BLOCKER A CALL NAMED, READ THE CAPTURE FOR THE ROUTE. WHERE THEY DIFFER,
    WRITE WHAT THE CAPTURE SHOWS AND PUT THE DIFFERENCE TO THE CALLER.

DECLARED DISPOSABLE: the scratch probes that read the capture for this call -- the composer-link
and connection-link shape readers, the rail-heading counter, the tracked-copy comparison -- and the
scratch duplicate-key walker, which the committed guard replaces.

### 69.16 A COMPOSER IN A SHADOW ROOT IS INVISIBLE TO THE PAGE'S OWN SCRIPT, AND A FIRST CONTACT IS PROVEN BY A CHAIN, NOT A TITLE (the first-contact path, 2026-09-28)

**WHAT THE PAGE'S SCRIPT CANNOT SEE, IT CANNOT SAY WHOSE IT IS.** The live lane measured LinkedIn's
messaging overlay inside an OPEN SHADOW ROOT: ``document.querySelectorAll`` -- the engine every
in-page reading script here uses -- counted no composer while Playwright's piercing locators found
one. So the conversation gate's "whose conversation" read nothing there, and the check that no
composer is open before the press counted nothing there either. The first contact's bubble is now
read by a script run over the elements the piercing engine resolves, and compared in the page as
before; the pre-press count is taken by that engine too. The conversation path was left as it was,
as ordered.

**A ZERO READ BY AN ENGINE THAT CANNOT SEE IS NOT AN ABSENCE.** The first build gave the
conversation path the piercing reading as well, so it could see a conversation in the shadow root.
A cold review then found the path's own precondition -- no composer open before the press -- still
counted by the blind engine: a conversation open before the press read as none, and the act typed
into it and read SENT (reproduced offline on that commit). An "exactly one" condition refuses when
its reader is blind; a "none present" condition PASSES. Every zero a gate relies on is now taken
by the engine the press uses.

**A NEW MESSAGE HAS NO TITLE TO READ; ITS RECIPIENT IS PROVEN BY A CHAIN.** With no conversation,
the press opens a new-message composer: one committed recipient and no title with the name. The
act types only when every link holds -- the pressed link names the profile's own member, one
recipient is committed and its name IS the topcard's name, nobody else is being added, and the
recipient card links the topcard's own profile -- and it re-checks them with the words in the box.

| instrument | what it holds | shown failing |
|---|---|---|
| `dom.BUBBLE_FACTS_JS` via `dom.read_bubbles`, declared in `tests/test_readonly.py` | each overlay bubble judged on the elements the piercing engine resolves: title as a closed token, every committed recipient counted whatever pill it wears, the recipient's drawn name and card compared with the profile's in the page, the Send counted inside the bubble; closed facts only | the page's own script, on the same page, counts 0 composers, 0 bubbles and 0 titles (the live finding reproduced); and each closed fact turns to the refusing side when the test's stand-in plants its deviation -- no one committed, a second recipient, a stranger's name, more than the name, a search field being typed in, a card linking someone else, a title that is not a new message |
| `scripts/_build_first_contact_bubble.py` + `tests/test_first_contact_message.py` | the bubble fixture is the live lane's tracked copy's structure (digest `ligiiccbckljhmoo`, the same from the gitignored skeleton) and a fixed point of its builder; the act end to end in a shadow root -- SENT read in place, closed by its close control, Escape never pressed; every doubt about the recipient refused before a word is typed, and again before Send | on the code before the path, 16 of its first 23 cases red: 13 the act refusing -- 11 by the live refusal, `6_not_their_conversation`, reproduced offline -- and 3 on readings the path adds. On the path's first commit, 11 of the 44 cases red: 8 on substance -- a conversation open before the press took his words and read SENT (the cold review's defect, reproduced), the preview issuing a confirmation beside it, a second recipient of another pill, a minimised bubble beside the new one (at the opened gate and while typing), a Send outside the bubble (at the opened gate and while typing), and the conversation path acting in the shadow root -- and 3 on readings added with them; a structural edit of the fixture or of the source changes the digest; a text edit breaks the fixed point; the Escape counter is shown counting one |

    WHAT A READING CANNOT SEE, IT CANNOT CLEAR. ASK THE ENGINE THE PRESS USES WHERE THE PRESS
    WILL LAND -- INCLUDING INSIDE A SHADOW ROOT.

    WHEN THE PAGE DRAWS NO NAME TO COMPARE, PROVE THE RECIPIENT BY A CHAIN OF LINKS EACH OF WHICH
    CAN REFUSE, AND CHECK IT AGAIN AT THE LAST MOMENT BEFORE THE ACT IS IRREVERSIBLE.

    A CONDITION THAT PASSES ON ZERO MUST BE COUNTED BY AN ENGINE THAT CAN SEE THE THING. A BLIND
    "NONE" IS THE ONE READING THAT WAVES AN ACT THROUGH.

DECLARED DISPOSABLE: the scratch readers of the bubble's skeleton (outline, inventory, the
keyed-hash comparisons of the pill and card with the topcard) and the red demonstration's copy of
the tree.

### 69.17 A STATE THE PAGE SETS AFTER THE ACT IS READ AFTER A BOUNDED WAIT, AND A DRAFT IS HIS WORDS ONLY WHEN IT IS ALL OF THEM (session 4's refusal, 2026-09-28)

**A CHECK READ THE INSTANT AFTER AN ACT READS THE PAGE BEFORE THE PAGE HAS ANSWERED.** Session 4
cleared every link of the first-contact chain and put his words in the box, 65 of 65 -- and the
last-moment check refused, because Send read DISABLED straight after the fill. About a second
later a skeleton of the same bubble drew Send without `disabled`: LinkedIn turns it on after the
words land, not as they do. The check now waits for that state, bounded, and decides nothing by
waiting: it re-reads everything afterwards and refuses on what it finds.

**A DRAFT IS HIS WORDS ONLY WHEN IT IS ALL OF THEM.** A refused message leaves his words in the
box, and LinkedIn may reopen them as a draft; a gate that refuses every box holding text would
refuse that retry forever. A box holding exactly the confirmed words, whole and nothing else, is
not typed into again -- it goes to the same wait and the same check. Other words, more words, or
part of them still refuse.

| instrument | what it holds | shown failing |
|---|---|---|
| `named_profile.wait_for_send_enabled` (bound `SEND_ENABLED_WAIT_MS`, 5 s) and `writes._first_contact_send_check` | a first contact's own Send, looked for without `disabled` through the piercing engine before the whole last-moment check; the wait decides nothing and its result is in the receipt (`send_enabled_wait`) | on the two captures, each in a shadow root: found in the filled one, and the wait runs out on the empty one; on master's code the session-4 world -- Send turning on a second after the fill -- refuses at 4 with the words exact and the verdict unknown, the live receipt reproduced |
| `scripts/_build_first_contact_bubble.py --kind filled` + `tests/fixtures/synthetic/first_contact_bubble_filled.html` | the bubble after the fill, built from the live lane's session-4 skeleton: digest `ppnjobnklaocacjm`, a fixed point, differing from the empty capture only where the fill did -- the words in the editor's paragraph, Send without `disabled` | a structural edit changes the digest; the empty fixture stayed byte-identical under the builder's change |
| the draft rule: `editor_holds_the_words` in `named_profile.read_opened_conversation`, condition 8 of `opened_conversation_gate` for a first contact, and `writes.perform`'s untyped route; `typed_text_residue` says the words were already there | exactly his words proceed untyped to the wait and the check; anything else refuses at 8; a conversation that already exists is left as it was | on master's code the draft world refuses at 8, and the receipt said there was no draft to clear |

    READ A STATE THE PAGE SETS IN ANSWER TO AN ACT ONLY AFTER GIVING IT A BOUNDED CHANCE TO SET
    IT -- AND LET THE WAIT DECIDE NOTHING.

    A PRE-FILLED BOX IS HIS WORDS ONLY IF IT IS ALL OF THEM, WHOLE; ANYTHING ELSE REFUSES.

DECLARED DISPOSABLE: the redacted reader of the live lane's receipts, the outline diff of the two
skeletons, the probes of master's code in the two worlds, and the red demonstration's copy of the
tree.

### 69.18 A VERDICT MUST TELL "NEVER PRESSED" FROM "NOT CONFIRMED" (the orchestrator's call of 2026-09-28 19:48)

**"UNKNOWN, DO NOT RETRY" ABOUT A MESSAGE THAT NEVER LEFT ABANDONS A SEND HE WANTED.** Session 4's
receipt read "unknown", and told the caller not to retry, about a message whose Send was never
pressed. The verdict read the page after the refusal, found the page's own script blind in the
shadow root, and said it could not tell. The act already knew: its own last-moment check never let
the press through. The verdict now takes that evidence. A Send the check never passed reads "not
sent"; the verdict says where his words are, read in place, and that a retry is safe. "unknown",
and its do-not-retry, stays only for a Send that WAS pressed -- or whose press raised, which may
have landed -- and could not be confirmed.

| instrument | what it holds | shown failing |
|---|---|---|
| `send_attempted`, from `writes.perform` into `named_profile.message_verdict`; `named_profile.words_in_the_box` into the receipt's `typed_text.words_left_in_the_box` | a Send never let through reads not sent, with his words' place and a safe retry, on either path; a Send pressed and unconfirmed stays unknown, do not retry | on master's code a Send never pressed read unknown with do-not-retry, typed and as a draft (probed); five mutations -- the branch removed (twice), the branch taken after a press, the evidence never handed over, the evidence false after a press -- each caught, the last by the conversation path's own pressed-and-unconfirmed test (a first contact's after-press verdict takes its evidence from the press itself, which that mutation cannot reach); the targets pass unmutated |

    WHERE THE ACT ITSELF KNOWS AN OUTCOME, ITS VERDICT MUST NOT SAY IT CANNOT TELL: A SEND NEVER
    PRESSED SENT NOTHING. KEEP "CANNOT TELL" FOR WHAT THE ACT CANNOT KNOW.

DECLARED DISPOSABLE: the probes of master's verdicts in the three worlds.

### 69.19 A FIX FOR ONE SEND IS OWED TO EVERY SEND THAT SHARES ITS RACE (the orchestrator's order of 2026-09-28 21:08)

**THE SAME RACE, ONE PATH OVER.** Session 5 sent the campaign's first outward message: the first
contact waited 228 ms for its Send and went. Two minutes later the reply path refused at 4 on the
same page behaviour -- 67 of 67 characters in the box and Send read disabled straight after the
fill -- because the wait had been built for one send path, not for the race. And its verdict read
"unknown, do not retry" about a reply that never left. The reply now has the same three things:
a bounded wait for its Send, then the whole check; the draft rule; and "not sent" for a Send never
pressed.

**A NEW ORIGIN IS DECLARED, NOT SMUGGLED.** The reply's draft rule needed the preview and the
click-time gate to accept a box already holding his words. Relabelling that box "empty" would have
made the state lie. So the spec gained a field with ONE meaning, `also_from_states`, read by the two
ends and pinned there -- beside `click_from_state`, whose own reader pin had been written and never
checked.

| instrument | what it holds | shown failing |
|---|---|---|
| `threads.wait_for_reply_send_enabled` (bound `REPLY_SEND_ENABLED_WAIT_MS`, 5 s), `writes._reply_send_check` | the reply form's Send, looked for without `disabled` before the whole last-moment check; decides nothing; in the receipt as `send_enabled_wait` | on master's code the late-Send reply refused at 4 -- M M17's live refusal reproduced |
| `threads.REPLY_WORDS_IN_PLACE`, `editor_holds_the_words` in `threads.read_thread`, `reply_state`, `WriteSpec.also_from_states`, and `perform`'s untyped route | a reply box already holding exactly his words is acted from without typing; any other text refuses as before | on master's code the draft-holding reply was refused at the preview as NOT EMPTY |
| `threads.reply_verdict(send_attempted=...)`, `threads.words_in_the_box` | a reply Send never let through reads not sent, with whether a fresh load kept his words, and a safe retry | on master's code it read unknown with do-not-retry, both when the fresh load dropped the words and when it kept them |
| `ALSO_FROM_STATES_READERS`, `CLICK_FROM_STATE_READERS`, `tests/test_preview_state_and_click_state.py` | each field's readers, counted by AST | a planted third reader is counted; the click-time pin, dead since it was written, now checked |

The reply form's structure is pinned by digest (`plmmidecdkbbmdma`). Eight mutations of the
reply's new checks were each caught, and the targets pass unmutated.

    WHEN A LIVE RACE IS FIXED ON ONE PATH, ASK AT ONCE WHICH OTHER PATHS SHARE IT, AND FIX THEM
    BEFORE THEY FIRE.

    A STATE AN ACTION MAY START FROM IS DECLARED, NAMED FOR WHAT IT IS, AND COUNTED WHERE IT IS
    READ. A PIN THAT IS NEVER CHECKED IS NOT A PIN.

DECLARED DISPOSABLE: the probes of master's reply verdicts, and the red demonstration's copy of the
tree.


## 70. THE BEST-VERIFIED WRITE NEVER PRESSED SAVE, AND A WRITE AIMED BY ITS CARD (lane-l7-profile-writes, 2026-09-24)

**Registered 2026-09-24.** Full record: `_audit/2026-09-24-lane-l7-profile-writes.md`.
Numbered 70 by the orchestrator's allocation for this lane, so parallel appends
do not collide.

### 70.1 A VERIFICATION THAT READS THE PAGE IT TYPED INTO CANNOT FAIL

`linkedin_update_profile_field` filled or selected a field and never pressed
the editor's `Save`: after its fill it fell through to the POST composer's gate,
which found no post editor on the intro editor and pressed nothing, and a
select never reached a gate at all. Its verification then re-read the SAME,
still-open dialog -- which held exactly the value just typed -- and reported
`field_changed`. So the write the package called its best verified returned
`performed: true` for an edit LinkedIn never stored, and the six
COVERED-UNFIRED intro-editor rows rested on a check that could not fail.

    A READ-BACK IS EVIDENCE ONLY IF IT COULD HAVE COME BACK DIFFERENT. THE
    DIALOG THAT WAS TYPED INTO WILL ALWAYS AGREE WITH THE TYPING; THE VALUE
    THE SITE STORED IS THE ONLY WITNESS.

The instrument that exposed it is a frozen world with STATE: the editor's
value persists only if its Save handler ran before the next navigation, which
is how a server-backed form behaves and what no static fixture can model. Every
earlier fixture served one fixed document per url, so "filled" and "saved" were
indistinguishable in it -- the defect was invisible to the suite for three
weeks for exactly that reason.

### 70.2 A CAPABILITY SHIPPED FOR AN ACT IS AIMED BY THE CONTAINER, NOT BY THE LABEL

"I'm interested" carries no company in its name; the employer it signals is
whoever owns the card it sits in. The gate therefore takes identity from the
CARD (it must open by naming the posting's own employer -- the rule
`linkedin_job_detail` already applied to its facts) and only the aim from the
label (exactly one OFF-labelled control inside that card). An unmeasured ON
label reads unknown and is refused, and the verification's negative (the OFF
label still drawn on a fresh render) is its strong answer.

### 70.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `linkedin_server/profile_editor.py` -- `save_gate_verdict`, `read_save_gate`, `wait_for_editor_to_close`, `notify_network_note`; and in `writes.py`: `EDITOR_SAVE_ACTIONS`, the save gate asked after a fill and after a select, the fresh-render branch of `_verify_after`, `_editor_value_of(when=)` | `tests/test_profile_editor_commit.py`, over a stateful frozen world. Against the unrepaired `writes.py` (the `9c219c8` file swapped in, then swapped back and byte-compared): 4 failed -- `performed` true with the stored value unchanged; `field_changed` reported for a change nobody saved; a select never saved; the prior value described as read "after the write". After: 24 passed, including notify-network ON refusing the press (`4_notify_network_not_off`), an unnamed switch reported `NOT CONFIRMED` rather than off, a disabled Save, LinkedIn declining the value (`performed: false`), seven verdict refusals by code, the selector matching nothing once the dialog closes, and the restore path run as a round trip whose before and after readings are equal |
| `linkedin_server/company_interest.py` -- `read_interest_control`, `interest_verdict`, `read_state`, `read_after_press`, `verification_verdict`; the `mark_company_interest` spec and arms in `writes.py`; `server.linkedin_mark_company_interest` | `tests/test_mark_company_interest.py`: three tracked captures read `not_signalled`, a skeleton and a shell read unknown; four DERIVED worlds (unmeasured ON label, two OFF controls, another company's card, no control) refused at the verdict and at the preview with no grant minted and no page string quoted; the three grant controls (no grant, another target or verb on the same posting, a second use) with zero navigations on every refusal; four end-to-end runs (moved control true, OFF label still drawn false, a section that vanished unknown, another company's card unknown). The SECTION BOUND was shown failing first: the unbounded version climbed from the Help link to the nearest ancestor holding any button, so a card with the interest control removed read "the section draws 2 controls" -- the card's Follow and 'more' toggle -- which the verification would have read as a control that MOVED; bounded to the section's own keyed block, it counts 0 |
| `scripts/check_write_classes.py` -- R3 lines may carry `built:` / `queued:` | `tests/test_write_classes.py`: an R3 queue is green; an R3 build naming a non-performable action on a row still GAP is convicted twice by name; the R2 plant still convicts. Against the old rule, the real table as this lane left it is red on all 36 of its lines |

### 70.4 DECLARED DISPOSABLE

The scratchpad scripts this lane ran -- the red reproduction of the missing
Save, the offline run of the interest reader over the five posting captures,
the counts over the local captures that found the Open-to explainer anchors,
the default-activity form anchor and the job-seeker preferences anchor, and
the two generators that wrote the census cells and the class-table lines --
are declared disposable. What they measured is recorded with its numbers in
the lane record, and the two behaviours they established are carried by the
two test files above, which re-derive them on every run. So are the gate's:
the writer of the impact selection (the gate's own `impact_set()`, written
out in full because `--plan-only` prints 40 names), its runner, the
in-memory re-pin of 70.5, and the two drivers that put the five new readers
and the new tool through their families' harnesses without writing either
baseline. And the integration's (2026-09-24): the row-by-row census resolver
and the register's append resolver, the census row editor, the lister of
every site behind one correction-guard pair, and the harness that swapped the
pre-seam gate in to show the new tests failing. The census resolver is the
one worth keeping as a METHOD -- resolve a census conflict three-way from the
index stages, row by row, refusing on any row both sides changed -- and it is
recorded in the lane record's integration section rather than registered
here, because none of its refusals was shown firing on a planted collision.

### 70.5 A LIST OF PIN MOVES IS PROVEN COMPLETE BY APPLYING IT, IN MEMORY

A lane that may not re-pin still owes the merge the list of pins it moves,
and that list is a claim nothing in the suite checks for completeness. This
lane checked it by applying the list to the IMPORTED module --
`census_completion.PINNED` and `PINNED_B1_ROWS` patched in one process,
nothing written -- and running the owners in that same process:
`census_completion.main(["--check"])`, then `tests/test_ruling_holds.py`
through `pytest.main`, which imports the same module object and so reads the
patched pins.

SHOWN FAILING: with only the `PINNED_B1_ROWS` entry applied, two reds, both
naming `unfired` at 26 against 25; with the six figures added, `--check`
exits 0 and the file passes 55 of 55.

    A LIST OF PIN MOVES IS A PREDICTION ABOUT A RE-PIN NOBODY HAS RUN.
    APPLY IT WHERE IT CANNOT PERSIST AND RUN ITS OWNERS: THEN IT IS A
    MEASUREMENT.

The script is disposable (70.4); the method is the part the merge can reuse,
wherever a pin's owners read it from a module attribute.

### 70.6 A SWITCH THE DIALOG CANNOT NAME, TIED TO ITS CAPTURE BY STRUCTURE (follow-up, 2026-09-24)

The ruling `SELF-PROFILE-EDIT-NOTIFY-CONDITION-AMENDED` holds an unnamed switch
against condition 1 "until a capture identifies that switch". A capture's
identification is made by a person reading TEXT the gate may not read, so the
gate needs a way to recognise the identified switch that never reads that text.

    THE CAPTURE SAYS WHAT A THING IS; THE GATE MAY ONLY SAY WHERE IT IS.
    RECOGNISE BY THE SHAPE AROUND IT, UNDER THE NEAREST ANCHOR THE PAGE
    NAMES, AND LET ANY DEPARTURE FROM THAT SHAPE FALL BACK TO THE REFUSAL.

And the half that is easy to drop: **"unnamed" is a property of the accessible
name, not of the attributes.** Every attribute can match while a label
elsewhere on the page names the control; a recogniser that asks attributes
alone then recognises a switch the fields reader never counted as unnamed, and
subtracting it lifts the refusal for a switch nobody identified.

| path | shown failing by |
|---|---|
| `linkedin_server/profile_editor.py` -- `INTRO_SWITCH_COLUMN`, `INTRO_SWITCH_ROW`, `INTRO_SWITCH_BLOCKS`, `recognise_intro_editor_switches` (every question a `locator(...).count()`; no new script, no new waiver), `_recognised_identities`, and code 6 counting only the switches NOT recognised | `tests/test_intro_editor_switches.py` (18) over `tests/fixtures/synthetic/intro_editor_switches.html`. The gate as committed before it, driven over that fixture with the account setting read OFF, refuses `6_unnamed_switch_unresolved`; after, it proceeds with both recognised -- and the same holds on the RAW capture, offline (page scripts disabled, every one of its 25 requests aborted). Each load-bearing half knocked out in process turns exactly its own test red: without the accessible-name half the gate PROCEEDS over two planted unnamed switches while the capture's pair is named from elsewhere (as built: code 6); without `include_hidden`, a stylesheet-hidden pair is not recognised; without the column anchor, a row under any other parent is. |
| `scripts/_build_intro_editor_switches_fixture.py --check` -- the same signature in Python, against any file | the test file's builder test: exit 0 and "one settings row, 2 switch blocks" on the fixture, and on the raw capture; a page whose row loses its leading paragraph, or whose column loses its test id, refuses, exit 1. |

---

### 70.7 A PRESS AIMED BY A UI STRING THE PAGE COMPARES, AND A SWITCH THAT MAY COMMIT ON ITS OWN (P B9, 2026-09-24)

The orchestrator ruled that one LinkedIn UI string, the Premium badge block's title, may aim a press,
on five conditions. Two methods fell out of building it, and both generalise past this row.

    A STRING THAT MAY AIM MAY STILL NOT BE READ. PUT IT IN THE SELECTOR, LET
    THE PAGE'S ENGINE COMPARE IT, AND TAKE BACK ONLY A COUNT -- THEN A UI IN
    ANOTHER LANGUAGE REFUSES BY CONSTRUCTION, WITH NO LANGUAGE CHECK TO BE
    WRONG.

    A SWITCH MAY STORE ITSELF THE MOMENT IT IS PRESSED. A CONDITION THAT MUST
    HOLD BEFORE THE CHANGE IS STORED MUST BE READ BEFORE THE PRESS, NOT BEFORE
    THE SAVE THAT FOLLOWS IT.

| path | shown failing by |
|---|---|
| `linkedin_server/profile_editor.py` -- `PREMIUM_BADGE_TITLE`, `read_premium_badge`, `premium_badge_aim`, `badge_moved_alone`, `badge_verification`, the save gate's `require_save=False`, and `writes.perform`'s `switch` kind | `tests/test_premium_badge.py` (17). Written first: the four tests the order named -- two rows, none, a swapped order, a non-English title -- fail 4 of 4 on the module before the build. Three knock-outs in process each turn their own tests red: aiming by order (3 red -- the swapped render presses the other switch, and the no-row and non-English worlds stop refusing), pressing Save whatever moved (1 red -- the other switch is stored), and condition 1 read only before Save (1 red -- in the world where the press stores itself, the change lands with condition 1 never established). Over the RAW capture, offline, no press: exactly one titled row, the badge on its second block, agreeing with 70.6's order. |

## 71. THE COMPLETENESS VERDICT LAYER, THE ADJUDICATED CORPUS, AND THE TABLE AT A FIXED POINT (lane-y2-admission, 2026-09-24)

**Registered 2026-09-24.** Full record: `_audit/2026-09-24-lane-y2-admission.md`.
Numbered 71 by this lane's assignment, so lanes forked from one master cannot
collide on it.

Section 63's probe raises CANDIDATES; nothing held a decision about them. Lane Y2
gave every app-scope candidate one verdict -- ADMIT (a new GAP row carries it),
RECORDED (an existing row carried it in words and gained the address or control),
OUT (not a user capability) -- in three new columns of the annotations file, and
built the check that keeps those verdicts true against the tree. Admitting rows then
broke a join that had assumed the GAP set only shrinks; 71.6 is the rule that
replaced the assumption.

### 71.1 A VERDICT IS A CLAIM ABOUT THE CENSUS, SO THE CENSUS IS ASKED

An ADMIT or RECORDED route leaves the candidate set BECAUSE a census row now
carries it. So a table line still holding one is a verdict the census does not
bear out, and `verdict_problems` names it -- with an app-scope line nobody
adjudicated, a verdict naming a row no slice writes, and an OUT with no reason.
It reads no capture, so CI runs it.

### 71.2 THE TABLE RECORDS ONE CORPUS, AND THE CORPUS KEEPS GROWING

A live lane writes captures every session, and a plain `--write` rewrites the
committed table over whatever is on disk that hour -- a candidate nobody has
read lands in a tracked file. `--captured-before <UTC stamp>` names the corpus
(2026-09-23T00:00:00 reproduces lane Y's 71 captures exactly) and prints the rest
as set aside; `--check` proves the committed table is byte for byte what
`--write` would write over that corpus.

**THAT FIXED POINT IS NOT MERGE-STABLE.** The table's `known_elsewhere` column is
derived from every audit document, script and test, so a document another lane
adds that names a candidate route moves it. Measured twice: one untracked
document naming a docs-scope candidate no other document named turned `--check`
red ("would CHANGE" on that route) and removing it restored the fixed point; then
the first draft of THIS paragraph, which named the same route, did exactly the
same thing, so the route is described here rather than named.
`verdict_problems` does not read that column, which is why CI cannot see this,
and `--check` reads captures only the box that holds them has; after a merge,
regenerate there with the same cutoff.

### 71.3 THE CENSUS'S VOCABULARY RE-KEYS THE CONTROLS IT IS DIFFED AGAINST

The control templater keeps a word only if the census slices use it, so every
word a new row brings can change the key of a harvested label that has nothing
to do with that row. Measured on this lane's own edits: a row citing
`/games/zip/` and one quoting "get hired" turned 'City, state, or <X> code' and
'Get <X> faster' into two NEW, unannotated templates. The check named both
before anything was committed.

    A CLOSED VOCABULARY TAKEN FROM THE THING UNDER MEASUREMENT MOVES WHEN THAT
    THING IS EDITED; A KEY BUILT FROM IT MUST BE RE-CHECKED AFTER EVERY EDIT.

### 71.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/completeness_harvest.py` (`select_corpus`, `verdict_problems`, `check`, `--captured-before`, `--check`, `OWN_DOCS`) | `tests/test_completeness_verdicts.py`, eight tests: the committed layer holds; every app-scope line left in the table is an OUT; a verdict removed, a RECORDED on a route that is still a candidate, and a verdict naming a row nobody wrote, each planted into COPIES, each red naming the line; the cutoff keeps the earlier of two planted captures and prints the later as set aside; `check` returns 0 on a table it wrote and 1 with "would CHANGE" on one edited by hand. Red under three mutations of the committed script, each restored from git: `verdict_problems` returning nothing (3 failed), the fixed-point comparison skipped (1 failed), the cutoff ignored (1 failed); restored, 8 passed. The test's own first draft edited a word the planted PATTERN also held, so the key moved and the check reported an ADD and a REMOVE instead of a CHANGE -- red for the right reason, asserted in the wrong words; the edit now touches one cell |
| `_audit/_census/completeness-annotations.tsv` (`verdict`, `verdict_rows`, `verdict_basis`) | the tests above; 159 verdicts across the lane's two passes, 0 inconsistent with the census when re-derived without a capture |
| `scripts/check_write_classes.py` (acts `feedback`, `purchase`, R3) | its own shipped test suite, unchanged; the two acts class `N 198` and `P S9`, which no act named |

### 71.5 DECLARED DISPOSABLE

The scratch scripts this lane ran -- the regeneration driver over a capture
subset, the masked context readers used to see what a control sat beside, the
boundary drives, the evidence-append and side-table writers, the verifier's
sampler and its key, the census-only consistency check, the mutation runner --
are declared disposable. Everything they wrote is in the census, the side
tables, the annotations or the audit, and the checks above re-derive it.

### 71.6 THE BLOCKER MAP IS FROZEN; A SLICE THAT GROWS CANNOT JOIN IT

`scripts/triage_messaging_gap_rows.py` joins every GAP row of its slice to
`_audit/_census/blocker-map.tsv` and refuses on any row that does not join. The
map's spine is the census at `1c08e5f` -- the set the ledger divided -- so a row
that entered GAP later has no line there by construction, and the slice's first
admission (eleven rows) turned four tests red. The exemption is DERIVED: rows GAP
today that were not GAP in the census read from git at the map's own
`FROZEN_REF`. It is never read off the map, which would turn every hole in the map
into an exemption. An empty freeze read refuses; so does a state cell spelled in
a dialect at the freeze, which the enumerator drops (a cold reviewer's finding,
closed the same day). The exempt rows print by id in a bucket of their own.

    A JOIN AGAINST A FROZEN TABLE NEEDS A RULE FOR ROWS BORN AFTER THE FREEZE,
    AND THE RULE MUST BE READ FROM THE FREEZE, NEVER FROM THE TABLE.

| path | shown failing by |
|---|---|
| `scripts/triage_messaging_gap_rows.py` (`entered_since_freeze`, and the exemption `unjoined_rows` takes; since the integration with lane R, `misfiled_returns` -- see the lane record's Integration section) | `tests/test_triage_instrument.py`: an empty freeze read refuses and names the ref; a planted dialect at the freeze refuses and names the row; with the exemption passed, one hole and three holes punched in rows that WERE GAP at the freeze are still named, and each control first asserts there is such a row to punch; without the exemption, the join names exactly the rows that entered. Red under four mutations of the committed script, each restored from git: exempting every row (3 failed), no refusal on an empty freeze read (1 failed), the join ignoring the exemption (3 failed), no refusal on a dialect (1 failed); restored, 11 passed |
| `scripts/triage_read_gap_rows.py` (six `TRIAGE` lines: `P S1`, `P S3`, `P S5`, `N 195`, `N 197`, `N 199`) | the shipped CONTROL 4, unchanged, which named all six `NO VERDICT` before they were written |

### 71.7 TWO RULES FOR ONE QUESTION, AND WHAT EACH ALONE WOULD LET THROUGH (lane Y2's integration, 2026-09-24)

Lane R's returned class (64.3) and the freeze rule above both decide which GAP rows
may be absent from the frozen blocker map -- lane R's from the row's cell, the freeze
rule from git. Merged, each alone would let one thing through that the other stops:

* the returned class alone absorbs a HOLE -- a row that was GAP at the freeze, lost
  from the map -- whenever that row happens to carry the marker. CONTROL 2b
  (`misfiled_returns`) refuses a marked row off the map that was GAP at the freeze;
* the freeze rule alone exempts any row that entered GAP after the freeze, whether or
  not its cell says what blocks it -- which drops lane R's requirement that every row
  off the map names its blocker in its own cell. CONTROL 2c (`unnamed_entered`,
  `NAMED_BLOCKER`) refuses an entered row, not returned, that names none.

    TWO EXEMPTIONS FROM ONE JOIN MUST BE CHECKED AGAINST EACH OTHER: EACH, ALONE,
    ABSORBS WHAT THE OTHER WAS WRITTEN TO REFUSE.

| path | shown failing by |
|---|---|
| `scripts/triage_messaging_gap_rows.py` (`misfiled_returns`, `unnamed_entered`, `NAMED_BLOCKER`, the composed exemption in `main`) | `tests/test_triage_instrument.py`: a marked row lost from the map is refused, not classed, and an entered row whose cell names no blocker is refused -- each on a BUILT fixture, through `main` as well as the function; on the real tree every returned row entered after the freeze and every other entered row names its blocker. Eight mutations of the committed script, each restored from git: the freeze rule exempting every row (7 failed), no refusal on an empty freeze read (1), the join ignoring every exemption (4), no refusal on a dialect (1), CONTROL 2b disabled (1), CONTROL 2c disabled (1), the returned class ignoring the marker (6), the marker never matching (3); restored, 17 passed |

---

## 80. A RETIRED REFUSAL IS KEPT WHERE ITS CITATIONS CAN FIND IT, AND A RECORD OF WHAT WAITS IS HELD AGAINST THE CENSUS (lane-l8-outward-classes, 2026-09-24)

**Registered 2026-09-24.** Full record: `_audit/2026-09-24-lane-l8-outward-classes.md`.
Numbered 80 by this lane (L8) rather than from the current maximum, so appends
from lanes forked off one master cannot collide; renumber at the merge if the
orchestrator allocates another.

### 80.1 RETIRING AN ENTRY MUST NOT DELETE THE TEXT THE CENSUS CITES

Three `PERMANENTLY_FORBIDDEN` entries left the dict under
OUTWARD-CLASSES-BUILT-BEHIND-GRANTS. Thirty census rows and three exclusion
families cited them by the verbatim anchor `"<key>": (`, and two class-table
lines cited phrases inside them. The moment the dict shrank,
`check_exclusion_basis` went red on 33 problems and `check_write_classes` on 2.
The entries moved BYTE-FOR-BYTE into `outward_classes.RETIRED_PERMANENT_REFUSALS`,
in the same dict-entry form, so the anchors resolve in their new file, and the
texts are pinned by digest, so "verbatim" cannot drift.

    A RETIRED REFUSAL IS STILL A RECORD OF WHAT WAS RULED. MOVE IT WHERE ITS
    CITATIONS CAN FOLLOW; DO NOT DELETE IT WITH ITS FORCE.

### 80.2 A RECORD THAT SAYS AN ACT WAITS IS CHECKED AGAINST THE CENSUS AND THE CODE

`outward_classes.OUTWARD_CLASS_SPECS` says, per act, BUILT / NEEDS-CAPTURE /
BLOCKED. That status is a claim three other artefacts make too:
`writes.PERFORMABLE` (is it built), the census state of each row it names
(COVERED for a build, GAP otherwise), and the record's own capture or blocker.
The test holds all three together in both directions -- a record may not claim
a build `writes` cannot perform, and a build may not sit behind a record that
still says it waits.

### 80.3 A NAME A SPEC PROPOSED IS NOT THE NAME THE BUILD MAY TAKE

The 2026-09-05 spec named the tool `linkedin_leave_group` -- a name that does
not exist in the tree, then or now -- and the build first took that name. Two
guards then spoke, in this order. The asserted-name guard's
control (`test_every_marker_class_fires_on_the_real_corpus`) went red: the
spec document was its document-scoped mark's ONLY example, and a built name
resolves, so the mark matched nothing. And the naming law
(`test_a_sanctioned_write_cannot_evade_the_law_by_being_renamed`,
`readonly.name_implies_write`) refused the name outright: "leave" is not a
write verb, and adding it was measured and refused -- the whole word sits in
six READ tools' descriptions, which the docstring check would read as write
claims. The build took the ruling's own verb instead,
`linkedin_withdraw_from_group`; the spec's name stays unbuilt, the mark keeps
its example, and the first repair (deleting the mark) was reverted.

    A GUARD'S RED MAY BE A CONSEQUENCE OF A CHOICE ANOTHER GUARD REFUSES.
    RUN THE LAW THAT GOVERNS THE CHOICE BEFORE REPAIRING WHAT THE CHOICE BROKE.

### 80.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_outward_classes.py` -- `_record_problems`, the census-state agreement, the retired-text digests, the surviving six by name | ten plants into copies of the real records (a status off the list, a class off the three, a name-shaped target kind, BUILT without a performable spec, NEEDS-CAPTURE with no capture, BLOCKED without a reason, a live proof that does not say what HE NAMES, empty facts, empty reversibility, and a performable action whose record still waits), each convicted by name; and on the REAL data before the build and the census landed, the census-agreement test was red on eleven rows and the records test on the then-unbuilt leave-a-group act -- shown failing on the tree before it was shown passing |
| `linkedin_server/group_leave.py` -- `checked_group_id`, the XPath row walk, `read_rows`, `membership_verdict`, `menu_item_gate`, `read_after_press`, `after_press_note`; the `withdraw_from_group` spec, `MENU_ITEM_ACTIONS` and arms in `writes.py`; `server.linkedin_withdraw_from_group` | `tests/test_leave_group.py` over a synthetic Groups root whose structure is the 2026-09-20 capture's: the exact-id rule shown failing as a prefix match; the in-row menu condition shown failing on a planted portal menu; the second-use guard shown failing without its flag; the three grant controls with zero navigations; every aim refusal at the verdict and at the preview with nothing minted; a dialog after the leave press counted and never answered; no synthetic group name in any refusal, block or receipt |
| `tests/test_writes_nine.py` -- `_live_retired_refusals`, `_leans_on_a_retired_refusal`, `test_no_sanctioned_spec_states_a_retired_refusal_as_its_undo` and `test_no_sanctioned_write_tool_description_states_a_retired_refusal` (added 2026-09-27, section 80.6): every sanctioned spec's printed reversibility fields AND every sanctioned write's tool description may state a retired key, or one of `_RETIRED_REFUSAL_PHRASINGS` (the phrasings measured on the tree -- a new phrasing escapes it, and that is its stated limit), only as a quoted retraction | `test_the_rule_convicts_the_text_send_reply_arrived_with`: the exact `reversible_by` lane L5's `send_reply` reached the merge with is convicted twice; `test_the_description_rule_convicts_the_two_sentences_it_was_built_for`: the two tool-description sentences the cold verification found; and the description test itself ran RED on the real registry, naming exactly those two tools, before they were restated |
| `linkedin_server/group_leave.py` -- `verification_verdict` (added 2026-09-27, finding F-6): a `not_member` after the leave needs EXACTLY one membership row fewer than the preview counted | `tests/test_leave_group.py::test_a_partly_drawn_page_after_the_leave_is_unknown_not_a_leave`: the old rule alone calls a half-drawn page `not_member`, and the verification with the old rule substituted back (a mutant) goes red |
| `tests/test_leave_group.py` -- the navigator's per-load landings and page-side press witness (added 2026-09-27, findings F-7, F-8) | `test_a_verification_that_lands_elsewhere_says_nothing_about_the_leave` kills the cold verifier's surviving mutant M3 (the verification's landing check deleted); the dialog, happy-path and refusing-gate tests read the fixture's own press counters off the clicked document |
| `scripts/check_write_classes.py` -- `_WC_SELF_ROW_RX` admits a split suffix (`A23b`), added 2026-09-27 by this lane's census child when `P A23` was split | `tests/test_write_classes.py::test_a_suffixed_id_citation_is_parsed_and_must_still_name_a_row`: a planted `row A23z` must be convicted as a row that does not exist, never as an unparseable citation; shown failing on the old regex, where it read as neither a path nor a row |

### 80.5 DECLARED DISPOSABLE

The lane's scratch probes -- the counts-only census of labelled controls over
the 25 local captures and the 29 tracked fixtures, the shape readers over the
Groups-page capture (the lead's and the child's), the row inventory joined to
the exclusion table, the overlap of master's census rows with this lane's, and
the salvage scripts that diffed the child's uncommitted worktree against the
base, applied its hunks, and proved the merge both ways -- are declared
disposable. What each measured is in the lane record with its numbers. The
salvage method is the part worth keeping as a METHOD: when a child dies with
its work uncommitted, diff its files against the base, apply the hunks onto
the lead's branch refusing any hunk whose context is not unique, and prove the
merge by applying the two deltas in both orders.

Also disposable, from the merge of master (2026-09-27): the scratch resolvers
that chose each conflict hunk by an explicit recipe, re-dated the lane's own
census markers, swapped in master's text of the retired entry after comparing
it equal to master's dict value, and priced the two new test files. One of
them is worth keeping as a METHOD. The census tables conflict ROW BY ROW, so
resolve them by a keyed three-way merge over the base, taking whichever side
changed each row. A row that changed on both sides is left for a human. At
this merge none had.


### 80.6 A LANE THAT FORKED BEFORE A RETIREMENT CAN STILL LEAN ON WHAT IT RETIRED

Added 2026-09-27, at this lane's merge of master. Two other lanes, working
from branches forked before the retirement, had written against
`delete_or_withdraw_anything` while this lane retired it on its own branch.
The two met only at the merge.

- Lane L5 built `send_reply`, whose `reversible_by` read "Deletion is
  permanently forbidden here at any confirm level
  (delete_or_withdraw_anything)".
- Lane Y2 filed a NEW census row, `P P2`, EXCLUDED-RULED on the same key.

Neither needed a judgement at the conflict level. `send_reply` merged
cleanly, and so did `P P2`'s census cell. Its exclusion line sat in a
conflict hunk, but as a master-only row, which a keyed three-way merge takes
as it stands and never shows. They were found by reading master's ADDED lines
for the retired key names before merging. Afterwards, two instruments hold
the class:
- The restatement test in `tests/test_writes_nine.py` named its specs, so it
  could not see a sixth. It now has a whole-set twin that reads every
  sanctioned spec's printed reversibility fields. After the lane's cold
  verification found two TOOL DESCRIPTIONS the twin could not see, it reads
  those too.
- `check_exclusion_basis` convicts a re-planted `P P2` line four ways:
  - a basis left on a row that moved;
  - an anchor `writes.py` no longer holds;
  - a row filed under an EMPTIED family;
  - a link the census does not carry.
  This was measured on a copy of the table.

    A RETIREMENT IS NOT DONE WHEN ITS BRANCH IS GREEN. A LANE THAT FORKED
    BEFORE IT CAN STILL LEAN ON THE RETIRED THING, AND A CLEAN MERGE SAYS
    NOTHING ABOUT THAT. READ THE OTHER SIDE'S ADDED LINES FOR IT.

## 82. A LEDGER OF NEXT STEPS HELD TO THE CENSUS, AND A CAPTURE QUEUE WHOSE VERDICTS ARE RE-DRIVEN (lane-k-ledger, 2026-10-10)

**Registered 2026-10-10.** Full record: `_audit/2026-09-28-lane-k-ledger.md`,
sections 3, 5 and 9. Numbered 82 by the orchestrator's brief, so appends from
lanes forked off one master cannot collide.

### 82.1 WHAT IT HOLDS

`_audit/_census/next-step.tsv` gives every GAP row one next step, a basis and
a source; `_audit/_census/capture-queue.tsv` gives every capture its address,
its presses and the rows it unblocks. Both are judged tables. The checker
holds them to the census in both directions: every GAP row once and nothing
else, the count equal to `census_completion`'s pinned `gap`, every source and
every payload resolving, every queue row a census row whose step matches its
line's gate, and every queue address re-driven through `readonly.is_read_url`.
The source forms the shipped resolver already reads go through
`check_write_classes.source_problems`, imported, not rewritten; only the two
forms it does not read -- a bare census id and a tracked fixture path -- are
resolved here.

### 82.2 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/check_next_step.py` -- `check()`, `population()`, the payload rules for CAPTURE, BUILD, RULING, SIBLING and ADMIT, and the queue's gate agreement | `scripts/_check_next_step_can_fail.py`: seven plants into copies of the committed tables, each caught BY NAME after a control run over the unplanted copies came back GREEN -- a GAP row's line deleted, a line doubled, a source phrase in no file, a census id that is no row, a CAPTURE id with no queue line, a queue line listing a row the census does not hold, and a BUILD path neither tracked nor planned. Measured 2026-10-10: 7 of 7 caught, 11 s. |
| `tests/test_next_step.py` | runs the checker on the committed tables, the control, and each of the seven plants as its own test (10 tests, 19 s) |

### 82.3 THE CHEAPEST LOAD IS THE ONE ALREADY TAKEN

The census still queued five messaging rows on captures C5 and C9 after
session 3 had committed both open states as tracked fixtures, and 40 more GAP
rows build on captures already on this box -- tracked skeletons, or raw
captures a builder can skeletonise -- while nothing joined the inventory to the
rows. A capture queue written without the inventory spends live loads on
surfaces the box already holds.

    BEFORE A ROW IS QUEUED FOR A LIVE LOAD, LOOK FOR ITS SURFACE IN THE
    TRACKED FIXTURES AND THE GITIGNORED CAPTURES. THE CHEAPEST LOAD IS THE
    ONE ALREADY TAKEN.

### 82.4 DECLARED DISPOSABLE

The lane's scratch generator (the decision table that wrote both TSVs, and the
queue builder that grouped, re-drove and ranked them), the join of the GAP rows
to the four side tables, the verdict helper that drove candidate addresses
through `readonly.is_read_url` and `press.py`'s pre-press checks, and the two
children's inventory and session-extraction scripts. Each one's output is a
committed table or a section of the lane record; the tables are the record,
and `check_next_step` is what keeps them true.

## 85. ONE CONTROL ON ONE ADMITTED SETTINGS PAGE, AND THE PAGE MAY MOVE ONLY WHAT ONE PRESS MOVES (lane-s-settings, 2026-10-10)

**Registered 2026-10-10.** Full record: `_audit/2026-09-28-lane-s-settings.md`.
Numbered 85 on the orchestrator's allocation in the brief.

### 85.1 A PRESS IS JUDGED BY WHAT THE WHOLE PAGE DID, NOT BY THE CONTROL

The generic settings writer reads every switch, checkbox, radio and native
select on the page before its press and after it, position by position and by
each position's identity (role and accessible name, digested), and accepts the
press only if the page moved EXACTLY what one press of that control's kind
moves -- one checkable for a switch, two radios for a group, one select -- and
the control reads the requested value. A control that redrew correctly while a
second one flipped beside it is refused, and so is a page that replaced a
control with another of the same role. Nothing else on the page is read, and
the verdict says so. Counts, booleans and digests only: no value or name the
page wrote is put on a receipt.

On a page that stores on the press there is nothing to discard, so EVERY press
whose check did not pass carries STOP -- the first form set it for one failure
shape of five, and no test read it (a cold review's HIGH finding) -- and a page
whose controls cannot all be read before the press is not pressed at all.

    A WRITE THAT CHECKS ONLY THE CONTROL IT PRESSED CANNOT SEE THE CONTROL IT
    MOVED BY ACCIDENT. COMPARE THE PAGE, AND ALLOW EXACTLY THE PRESS'S OWN MOVE.
    AND WHERE THE PRESS IS THE STORE, A CHECK THAT DID NOT PASS IS A STOP,
    WHATEVER THE REASON IT DID NOT PASS.

### 85.2 A GUARD SHOWN FAILING MUST FAIL FOR ITS OWN REASON

Seven guards were broken one at a time in a copy-restored module. Six were
caught at once. The name-count guard on the switch reader was NOT: loosened to
"at least one", the world with two switches of one name still read unknown --
through a later step that found no state -- so the test passed and said
nothing about the guard. The world that guard exists for is a switch and a
checkbox sharing one name, where the loosened reader returns a state while a
second control answers to the same name. With that world added and the test
requiring the count's own refusal, the mutation is caught.

    A TEST THAT PASSES BECAUSE ANOTHER GUARD CAUGHT THE CASE IS NOT EVIDENCE
    FOR THE GUARD UNDER TEST. ASSERT THE REFUSAL'S OWN REASON.

### 85.3 AN ENUMERATION IS CHECKED AGAINST ANOTHER LANE'S, NOT AGAINST ITSELF

The lane walked four sources by script and placed 115 rows. The walk read no
jobs row -- the jobs slice is not in `write-classes.tsv`, and its cells name
the settings family in other words -- so three job-application toggles that
twin rows it DID place were never candidates. Nothing in the walk could say
so. Lane K's next-step ledger, built independently and held by
`scripts/check_next_step.py`, assigns rows to lanes; cross-checked against
this lane's rows after a merge, it named eleven the walk had missed, and a
cold review named a twelfth.

    A ROW SET IS COMPLETE ONLY AGAINST A SOURCE THAT DID NOT DERIVE IT. CROSS
    THE ENUMERATION WITH ANOTHER LANE'S LEDGER BEFORE CALLING IT DONE.

### 85.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `linkedin_server/settings_writer.py` -- `read_control` (exact-one name in either spelling, declared choices only, one checked, every combobox of the name counted), `only_that_control_moved` with `_EXPECTED_MOVES` and per-position identities, `press_stop`, `snapshot_readable`, `audiences`, `save_gate`, `check_kind`, `resolve` / `canonical_target`, `state_of` / `served_at` | twelve mutations, each caught: `tests/test_settings_writer.py` and `tests/test_set_admitted_setting.py` (the record's tables name the test for each) |
| `linkedin_server/writes.py` -- the settings writer's hooks: the refusal before a press the check could not judge, the radio label's binding read, the receipt's addresses, the STOP's `attempted` | nine mutations, each caught (W1-W9 in the record) |
| `tests/test_set_admitted_setting.py` -- the end-to-end harness: real preview, real token door, real `writes.perform`, over the real capture and three synthetic patterns registered at the admitted address, with the page's own press and Save witness read before each load | written before the integration and run against it: 5 failed, 1 passed; 6 passed after |
| `tests/fixtures/synthetic/settings_switch_aria.html`, `settings_radio_group.html`, `settings_select.html` -- the three kinds, each able to land late, ignore the press, or move a second control; the switch page can also move only the OTHER switch, draw a new one, or replace one with a same-role stranger; the radio page covers its inputs as LinkedIn does and binds each label; the select page can draw a div combobox wearing the select's name | the scenarios above; the switch page gained a switch-and-checkbox world when 85.2 found the gap, and the three STOP shapes when the cold review found them |
| `scripts/ruling_holds.py` -- the release `HIS-OWN-SETTINGS-NOT-OUTWARD` | `scripts/census_completion.py` derived `P O17`'s hold as OPERATOR-NAMES-THE-TARGET until its cell cited the release, then as no ruling |

### 85.5 DECLARED DISPOSABLE

The lane's scratch scripts -- the enumeration over the four sources (its four
rules are written in the record, section 1, and 85.3 says what it missed), the
classification and its table generator, the census-cell and disposition
writer, the reader of the settings index's links, the copy-restore mutation
runner, the targeted test runner and the re-pin helper -- are declared
disposable. What each measured is in the record with its numbers. The mutation
runner is worth keeping as a METHOD: write the mutated module, run only the
test meant to catch it, restore the original bytes in a finally block, and
check the restore by digest after every mutation.

## 86. A RED INSTRUMENT MADE GREEN IN ITS RECORDS, A CLEAN THAT MUST SHOW WHAT THE PAGE MADE, AND A RECORD TYPE THE BOUND COULD NOT NAME (lane-g2-debts, 2026-10-10)

Record: `_audit/2026-10-10-lane-g2-debts.md`.

### 86.1 THE ASSERTED-NAMES CHECK: A PIN THAT KEPT CI GREEN OVER A RED SCRIPT

`scripts/check_asserted_names_resolve.py` exited 1 on eight sites from
2026-09-23, while its test pinned exactly those eight, so the suite stayed
green. A pinned red is a quiet red: the ninth finding would have been one
more line under eight that nobody acted on. All eight were repaired in the
records that made them -- five ruling ids and one state word reworded to name
their kind, two never-minted blocker names disclosed beside the proposals
that minted them -- and the pin was emptied. No line of the checker changed.

SHOWN FAILING AFTER THE REPAIR, which is what keeps it in this register: a
fabricated name in the `blocker` slot, and a real ruling id wrapped after a
bare "under", appended to a tracked record and removed before any commit --
exit 1, both named; without them, exit 0. The emptied pin was red (1 failed,
naming all eight) against the records as they were.

    A PIN THAT HOLDS A KNOWN RED IS A DEBT WITH NO DUE DATE. REPAIR THE
    RECORDS AND EMPTY THE PIN; NEVER WIDEN THE CHECKER TO MEET THEM.

### 86.2 CLEAN NEEDS SOMETHING THE PAGE MADE, MEASURED AGAINST A PAGE THAT DRAWS NOTHING

The reader-leak guard's earned-clean rule ("a read, and a result that is
neither empty, a refusal nor an error") was met by readers that hand back the
same thing whatever the page draws. Measured over the 97 readers it recorded
clean: 17 were clean on a refusal tally, a poll budget, their own sentence or
a failure's name -- the guard's own control reader among them, and the three
readers behind the people search. The instrument: the same call over
`tests/plantedpage.py`'s `BlankPage`, and a value counts only if it differs
from that drive and sits under no refusal or failure key
(`tests/test_readers_emit_no_page_string.py`, `page_evidence`).

SHOWN FAILING: two stubs that read the page and then return before their
success path were clean under the old rule and are not under the new one; the
pure rule's table has 13 rows; and the coverage comparison named the 17 when
the rule met the old baseline.

WHAT IT FOUND BEYOND THE COUNT: two of the 17 had success paths that return
page text outside a record -- a control's id attribute, a followed Page's
name -- which no drive had reached; they are held for a ruling. Two of the
17 got curated drives over the tracked intro editor the same day: the Save
gate, back to an earned clean, and the editor value reader, whose success
path returns his own field's value, admitted as `HIS_OWN`. The triage
added two kinds to `WHAT_WOULD_DRIVE_IT`: `SCRIPT` (a script the planted page
can only answer with strings) and `WORDS` (LinkedIn's own words in the page's
text, which it can only answer with the plant).

THE NULL HAD TO BE FAITHFUL BEFORE IT WAS USEFUL. Its first version let every
wait return at once, so seven wait readers read "attached" on both pages and
would have been convicted for the double's fault; a fidelity test now holds
that every wait on the blank page times out and no read answers the plant.

    A VALUE BOTH PAGES GIVE IS THE READER'S OWN. ASK WHAT A PAGE THAT DRAWS
    NOTHING RETURNS BEFORE CALLING A DRIVE A READING -- AND MAKE THE NULL TIME
    OUT WHERE THE REAL PAGE WOULD.

### 86.3 A RECORD TYPE THE BOUNDED-READER GUARD CANNOT NAME

`tests/test_a_people_reader_reads_one_page.py` finds record readers by a
hand-kept set of class names. When `people_data.Post` was declared, the set did
not hold it, so a reader building posts would have had no bound on its pages.
`test_every_record_type_is_a_record_class_here` holds the set equal to
`people_data.RECORD_TYPES`; SHOWN FAILING on `Post` before the name was added.

### 86.4 THE CONTROL FIXTURES RUN IN AN ENGINE, NOT ONLY ATTACHED TO HIS CHROME

`tests/test_control_paths_run_in_an_engine.py` runs the five control paths
of `scripts/_probe_control_paths_live.py` -- each module's own fixture and
written expectation, through the shipped reader -- in a local headless
Chromium, through the probe's own `_classify`, so nothing is copied. Until
now nothing in the suite had executed the one line that makes a fixture a
control (`DOMParser` inside the shipped script). SHOWN FAILING: each path's
planted defect turns it red, and an expectation bent by one turns exactly
its own path red. The same file runs the group reader over the live lane's
tracked group-page skeleton against the live load's own verdict, with a
planted post permalink as its control.

    A SERIALISED PAGE IS NOT THE PAGE: NESTED ANCHORS DO NOT SURVIVE A
    RE-PARSE, SO A SKELETON'S COUNT CAN DIFFER FROM THE LIVE COUNT FOR THE
    PARSER'S REASONS. COMPARE A READER WITH THE ENGINE IT RAN IN.

### 86.9 DECLARED DISPOSABLE

Scratch probes of this lane, kept in its scratch area and not committed:
the census ASCII count, the comment-coupling measurement of item 3c, the
search readers' planted drive, the success-evidence measurement whose rule
became 86.2 (the committed form is the guard's own), the baseline diff, the
bent-expectation control behind 86.4, and the instrument runner.

## 87. A REF NAME IS NOT A PERMISSION; ANCESTRY PLUS THE SHIPPED SWEEP IS (lci-fastlane-lead, 2026-10-10)

**Registered 2026-10-10.** Full record: `_audit/2026-10-10-lane-ci-fastlane.md`.
Numbered 87 by the orchestrator's allocation, appended at the end; renumber
at the merge if another lane took it.

### 87.1 A PUSH GATE THAT ADMITS A BRANCH MUST ASK THE REPOSITORY, NOT THE NAME

`scripts/pre_push_ref_gate.py` refused every remote ref but master because
local branches carry blobs purged from master's history. Admitting a lane's
`ci/<name>` by its NAME would have let any of those branches out under a new
name. The admission asks two questions of the pushing repository instead:
is `origin/master` (one resolved sha) an ancestor of the pushed commit, and
does the SHIPPED blob sweep read PASS over `<master>..<sha>`. The first
bounds what the push can add to the lane's own commits; the second reads
every blob of every one of them. A sweep that cannot speak (exit 2, or a
wordlist that does not load) refuses like a hit.

    A NAME SAYS WHAT A REF IS FOR. ONLY THE GRAPH SAYS WHAT IT CARRIES.

### 87.2 A CHECK THAT DEPENDS ON THE REPOSITORY IS TESTED THROUGH THE ENTRY POINT THE HOOK CALLS

The old gate's decision was a pure function of stdin and its tests called
`verdicts()`. The `ci/` decision is not pure, so its tests build real
repositories in tmp dirs, write git's pre-push line format to stdin and call
`main()`. And each refusal is pinned by the CLAUSE that must fire: the old
gate refused everything as "not master", so an exit-code-only test of the
ancestry clause passed on the old gate for the wrong reason -- the red run
shows seven of the ten failures were on the reason, not the code.

    A REFUSAL TEST THAT CHECKS ONLY THE EXIT CODE CANNOT TELL WHICH GUARD
    REFUSED. NAME THE CLAUSE, OR THE OLD GATE PASSES IT.

### 87.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/pre_push_ref_gate.py` -- the `ci/` clauses (`verdicts`, `_ci_verdict`, `git_ci_check`, `_sweep`); `tests/test_pre_push_ci_refs.py` | the full file run against the 3c8edc2 gate: 10 failed, 8 passed -- both ALLOW tests (a clean descending `ci/` push, a `ci/` delete) refused, the seven clause tests (not descending, a planted synthetic value, a value removed in a later commit, a multi-ref push, another remote, a missing wordlist, master's own commit) failed on the clause they name, and the injected-check test failed on the missing parameter; 27 passed with the change and `tests/test_pre_push_ref_gate.py` |
| `.github/workflows/ci.yml` -- the plan step's `ci/` fast path; `tests/test_ci_fast_lane.py`, which EXECUTES the plan step under bash per event shape | against the 3c8edc2 workflow: 4 failed (both fast shapes, the concurrency arithmetic, the env read), 10 passed (every full shape -- the byte-for-byte half -- and the structure); 14 passed with the change |
| `scripts/lane_ci.py`; `tests/test_lane_ci.py` | five mutants applied after collection, each turning its named test red: the dirty check removed, the ancestry/sweep check emptied, run choice ignoring branch and event, a cancelled run read as a failure, the hook probe always true |

### 87.4 DECLARED DISPOSABLE

The lane's scratch tools: the per-step CI timing reader over a saved run's
jobs json, the ASCII checker, the old-versus-new plan-step byte comparison,
the red-run copies of the two test files aimed at the 3c8edc2 gate and
workflow, and the mutation plugin for `tests/test_lane_ci.py`. Each answered
one question once; the answers are in the full record.

### 87.5 A FASTER INSTRUMENT IS PROVEN EQUAL BEFORE IT IS PROVEN FAST (the 12:46 follow-up)

`scripts/sweep_blobs_for_identity.py` read each blob with its own
`git cat-file -p`; it now reads them through one `git cat-file --batch`
(281.6s -> 9.8s on a 3-commit range of 1002 blobs). The text a blob is
matched as had to stay EXACTLY what `subprocess.run(text=True,
errors="replace")` produced -- the locale's encoding and universal newlines --
because a faster sweep that decodes differently is a different instrument
with the old one's name. Equality was shown three ways: byte-identical
stdout from the old and new scripts on two real ranges; the reader's text
against `cat-file -p` for blobs built to break each decoding choice; and the
whole report with the old per-blob read swapped back in.

    WHEN AN INSTRUMENT IS MADE FASTER, ITS OUTPUT IS THE SPECIFICATION.
    SHOW THE OLD AND NEW READINGS EQUAL BEFORE QUOTING THE SPEED.

| path | shown failing by |
|---|---|
| `scripts/sweep_blobs_for_identity.py` -- `_BlobReader`, `_as_text`; `tests/test_sweep_blobs_reads_through_one_process.py` | against the old sweep, 5 failed: "9 cat-file launch(es) for 9 blobs", and no batch reader for the text, report, missing-blob and no-launch tests; 5 passed with the change |
| `tests/test_sweep_blobs_refuses_a_vacuous_pass.py::test_the_zero_blobs_guard_fires_even_with_real_commits` -- now also forbids a batch read | its fake `_git` can no longer observe blob reads, so its stated proof ("no blob is read") would have gone vacuous; the added `_BlobReader.read` patch restores it |
| `scripts/lane_ci.py` -- `push` asks for ancestry only (`git_ci_check(sha, sweep=False)`); `tests/test_lane_ci.py::test_push_leaves_the_sweep_to_the_hook` and `test_the_hook_path_still_sweeps` | against the old helper: "the helper ran the sweep itself over <base>..<sha>"; 39 passed with the change |

### 87.6 A CHECKOUT IS NOT A CLONE (the 13:22 fix)

A `ci/` run checks out its own branch; `master` exists there only as
`refs/remotes/origin/master`, and the cited-SHA family resolves the bare name.
Master's runs could never see this, because they check master out. The
shard job now creates a local master on every run that is not master's.

| path | shown failing by |
|---|---|
| `.github/workflows/ci.yml` -- the guarded `git branch --force master origin/master` step; `tests/test_ci_fast_lane.py` local-master tests | against the workflow before the step: 2 failed (no step creates a local master; no guard off master); 36 passed after, including a reproduction that shows `master` failing to resolve in a ci/-shaped clone and resolving after the step's own script runs |

### 87.7 AN IDENTITY READER DECODES BY RULE, NEVER BY LOCALE (the 13:43 ruling)

Four readers matched text against the wordlist and no two decoded it the
same way: two used the LOCALE (cp1252 on the operator's box, where the hooks
run), two used UTF-8 with replacement. So 9 non-ASCII needles could never
match a UTF-8 file at commit or push time there, and none could match a
cp1252 file in the other two. One function now decides --
`sweep_tracked_for_identity.decode_text`, UTF-8 when valid else cp1252 --
and all four call it; `redact` now hides letters of every script and prints
ASCII only. A DELIBERATE behaviour change: the real tree still reads PASS.

    AN ENCODING NOBODY CHOSE IS STILL A CHOICE: THE MACHINE'S. A DETECTOR
    THAT DECODES BY LOCALE DETECTS DIFFERENT THINGS ON DIFFERENT BOXES.

| path | shown failing by |
|---|---|
| `scripts/sweep_tracked_for_identity.py` -- `decode_text`, `redact`; its use in the tracked sweep, the blob sweep (`_as_text`), `scripts/pre_commit_identity_gate.py` (`_staged_content`, `_mask`) and `scripts/identity_gate.py` (`_git`, `redact`); `tests/test_identity_text_is_decoded_one_way.py` | against the old readers on the operator's box, with a synthetic non-ASCII needle in UTF-8 and cp1252 copies: 6 failed -- no rule; the shape kept accented letters; the blob sweep and the pre-commit gate missed the UTF-8 copy; the tracked sweep and identity_gate missed the cp1252 copy. 6 passed after |

DECLARED DISPOSABLE, sections 87.5-87.7: the old-versus-new sweep
benchmark, the UTF-8 decoding probe, the non-ASCII needle COUNT (it printed
counts only), the run-collection read-back from junit, the timings writer
wrapper, the fast-lane xdist replay, the shard anatomy reader, and the
escape rewriter for a test file whose escapes a tool layer decoded.

### 87.8 A SHARED READING HANDS OUT VIEWS, AND A VIEW DERIVES ITS OWN FLOOR (the 14:21 ruling)

`tests/test_impact_gate_selects_data_dependencies.py` built a fresh reading of
the whole tree on every `impact_set` call -- 12.8 s each on the operator's
box against 3.5 s on a reading already taken -- and was the slowest file in
the suite. Its real-tree tests now share one module-scoped reading, but each
`G.Corpus()` call receives a VIEW: shared per-file readings, its own floor.
The floor is memoised from module state a test changes, so a shared floor
would let one test's derivation answer another's. 410 s to 165 s serial; no
assertion line touched; 42 collected before and after.

    SHARE WHAT IS A PURE FUNCTION OF THE FILES; DERIVE AGAIN WHAT A TEST
    CAN CHANGE. A CACHE THAT CROSSES THAT LINE TURNS ONE TEST'S STATE
    INTO ANOTHER TEST'S ANSWER.

| path | shown failing by |
|---|---|
| `tests/test_impact_gate_selects_data_dependencies.py` -- `_one_reading`, `_view`, `shared_reading`, now on all twenty real-tree tests | planted after collection: the shared reading's code text blanked turns the two-hop chain and the floor derivation red; the share broken (every call handed the one object) turns the declared-floor test red. A third plant (imports read as nothing) moved none of its three targets -- other rules reach them -- and is recorded as non-discriminating |

## 88. A HANDLE LEAVES ONLY WHEN EVERY LINK THAT NAMES IT AGREES, AND A DOOR TAKES THE SEGMENT IT WAS ASKED FOR (lnp-named-profile-lead, 2026-10-10)

**Registered 2026-10-10.** Full record: `_audit/2026-10-10-lane-np-named-profile.md`.
Numbered 88 by the orchestrator's allocation, appended at the end; renumber
at the merge if another lane took it.

### 88.1 A VALUE THE PAGE HOLDS LEAVES FOR THE CALLER ONLY WHEN EVERY PLACE THE PAGE WRITES IT SAYS THE SAME

`linkedin_read_named_profile` now returns the named member's token, which a
caller passes back to the people search. The token is not read from ONE link:
it is the topcard's own id, returned only when M M1's Message chain closes AND
every topcard composer link and every connections link names that same member.
A stranger's id in any one of them returns NO token -- not the majority's, not
the first's. And the token leaves for the CALLER, never for a tool: one module
composes it, that module navigates nowhere and keeps nothing, and no tool reads
it to build an address.

    A PAGE MAY VETO, NEVER SUPPLY. A HANDLE THAT LEAVES FOR THE CALLER IS
    SUPPLIED BY NOBODY UNTIL HE PASSES IT BACK; MAKE EVERY COPY OF IT AGREE
    BEFORE IT LEAVES.

### 88.2 A DOOR FOR ONE SUB-PAGE TAKES THE SEGMENT IT WAS ASKED FOR AS AN ARGUMENT

The detail pages of a profile he names (ruling NAMED-PROFILE-DETAIL-PAGES) are
admitted by a THIRD check, `readonly.assert_named_profile_details_url(url,
segment)`. An address-only check cannot tell the named member's page from a
stranger's -- the anchored shape alone matches both, which a control shows --
so the check is handed the segment the caller named and compares it.

    A URL-ONLY CHECK ANSWERS "IS THIS A SHAPE WE ADMIT"; ONLY THE CALLER'S
    ARGUMENT ANSWERS "IS THIS THE ONE HE NAMED".

### 88.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `dom.NAMED_HANDLES_JS` / `dom.read_named_profile_handles`, `linkedin_server/named_handles.py`; `tests/test_named_profile_handles.py` | RED before the read was wired (`KeyError: 'member_token'`); then each check weakened in the script lets its plant through -- the composer check (a stranger's composer link returns the owner's token), the connections check, the actor check and the author check (a stranger's item reads `owner`), and the stop at the first permalink (the owner's own post reads `another_member`): `test_control_each_check_weakened_lets_its_plant_through` |
| `readonly.assert_named_profile_details_url`; `tests/test_named_profile_detail_pages.py` | the anchored shape ALONE admits another member's detail page and a section off the vocabulary; only the segment comparison and the vocabulary refuse them (`test_control_the_shape_alone_admits_*`); 16 other addresses each refused and never quoted |
| `scripts/_build_named_profile_activity_skeleton.py` (the fixture's provenance) | a planted stranger's name in a label and in a text node of a copy of its own output: `unclassified labels 1`, `unclassified text 1`, the structure digest moved, the name gone from the rebuild, the fixed point broken -- a hand edit does not survive |
| `linkedin_server/field_restore.py`, `writes._clear_target` and the clear's click-time check (child C); `tests/test_an_empty_value_is_admitted_only_as_a_clear.py`, `tests/test_an_empty_original_is_restored_by_a_clear.py` | RED with nothing wired: 18 failed, among them `needs 'value' and got ''` with a recorded empty prior; then three one-line mutations, each reverted, each turning its test red: the click-time check skipped (a field changed since is cleared -- `DID NOT RAISE`), a `None` prior recorded, the old receipt split restored |
| `linkedin_server/item_author.py` (child B); `tests/test_a_reaction_takes_any_item_and_names_its_author.py` | RED on the shipped gate: the author tests `assert None == 'another_member'` / `'you'` / `'unknown'`, no record, and `ImportError` against an export of the previous commit; and a docstring check that could NOT fail (the old sentence wraps across two lines) caught on the first draft and fixed |
| `linkedin_withdraw_reaction` -- `writes` action `withdraw_reaction`, `dom.measured_on_label`, `dom.read_measured_on_labels` (the orchestrator's ruling of 14:14); `tests/test_a_reaction_can_be_withdrawn.py` | RED before the wiring: 8 of 10 failed -- the tool unregistered, 'has no measured anchor and will not be performed', a token minted for an ON name nobody measured, the reaction's spec naming no inverse; 10 passed after, with an ON kind nobody measured refused before a token and an unmeasured OFF name after the press read as no success |
| `item_author.AUTHOR_KIND_SHOWN_ON_ANOTHER_MEMBERS_POST` (the same ruling) | with the old behaviour the new test failed `assert 'another_member' == 'unknown'`; its control switches the rule on and the same page reads `another_member` |

### 88.4 DECLARED DISPOSABLE

The lane's scratch tools: the skeleton peekers (structure tree, topcard shapes,
fixture grep), the targeted page-string driver for the new readers, the freeze
attribution script, the ASCII checker, the census cell appender and the planted
builder run. Each answered one question once; the answers are in the record.

## 84. A CHECK IS ABOUT THE BYTES IT READ, AND AN AIM IS SHOWN REFUSING ON THE SKELETON IT WAS BUILT FROM (lane-u-uploads, 2026-10-10)

**Registered 2026-10-10.** Full record: `_audit/2026-09-28-lane-u-uploads.md`.
Numbered 84 by the lane's brief.

### 84.1 A DIGEST COMPARED ON ONE READ GUARDS NOTHING ABOUT ANOTHER READ

The drain point re-read the file's digest, compared it with the preview's,
and then handed the browser the PATH -- a second read, by somebody else, at a
moment the comparison did not cover. The check was real and correctly
written; it was about different bytes from the ones that left. The fix is
not a second check but one read used twice: `attachments.read_once` returns
the bytes WITH the digest of exactly those bytes, `perform` compares that
digest, and the hand-off is those bytes as a payload.

    A CHECK IS ABOUT THE BYTES IT READ. HAND OVER THOSE BYTES, OR THE CHECK
    GUARDED A DIFFERENT FILE.

### 84.2 A SWAP PLACED INSIDE THE HAND-OFF MEASURES ANY ORDER OF CHECKS

The red-first test could have swapped the file "between the digest check and
the hand-off" by patching the digest function -- which only works while the
code calls that function, and would have stopped measuring the moment the fix
stopped calling it. Instead the page is wrapped and the file is rewritten
INSIDE the hand-off call, after every check the code under test can make,
whatever their order; and what the browser holds is read off the node
(`arrayBuffer()`, `name`, `type`), not off this process's report. The same
test then measures the old code and the new one without knowing either.

    PLACE THE FAULT AT THE BOUNDARY, NOT INSIDE THE CODE YOU ARE TESTING;
    READ THE RESULT WHERE THE OTHER SIDE KEEPS IT.

### 84.3 AN AIM WHOSE CROSS-CHECK A SKELETON CANNOT SATISFY IS SHOWN REFUSING ON IT

The conversation's two file inputs are aimed by the label of the button each
shares its wrapper with, and cross-checked by the input's own `accept`
declaration. The live lane's skeleton keeps the structure and the labels and
blanks every attribute value. So the shipped selectors are run over the
skeleton itself: one form, one wrapper per label, one input in each -- and
the aim REFUSES there, by its cross-check, because the declaration reads
`unrecognised`. That is the cross-check shown failing on real markup rather
than on a planted fixture, and the structure shown matching the capture
rather than a copy of it.

### 84.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_upload_hands_over_verified_bytes.py` -- the swap inside the hand-off; the bytes, name and type read off the node; the one read's digest | on the parent tree (only `attachments.py` present, `writes.py` unchanged): 2 failed -- "THE BROWSER RECEIVED BYTES NOBODY COMPARED", and `'text/plain' == 'image/png'` -- 12 passed; after the hand-off change, 14 passed |
| `linkedin_server/attachments.py` -- `aim_verdict`'s declaration cross-check | M1 below |
| `linkedin_server/attachments.py` -- `attachment_send_gate`, condition 2 (the file named exactly once) | M2 below |
| `linkedin_server/attachments.py` -- `canonical_file` (the file held root-relative) | M3 below |
| `linkedin_server/attachments.py` -- `sent_verdict`'s UNKNOWN for a sent message drawn without the name | M4 below |
| `linkedin_server/writes.py` -- the `send_attachment` arm of `_live_control` (the box re-read empty before the hand-off) | M5 below |

THE MUTATIONS, each applied alone to this lane's own worktree file, the named
tests run, the file restored and its sha256 verified (2026-10-10, on 4710609):

| mutation | killed by | result |
|---|---|---|
| M1 the declaration cross-check in aim_verdict made False | the swapped-declarations test and the real-capture test (image, document) | 3 failed |
| M2 condition 2 of attachment_send_gate made True | the never-draws-the-file test | 1 failed |
| M3 canonical_file returns the absolute path | the root-relative target test | 1 failed |
| M4 a nameless sent message read as HELD, not unknown | the drawn-without-its-name test | 1 failed |
| M5 the live arm's empty-box re-read removed | the something-appeared-after-the-preview test | 1 failed |

The unmutated file passed all of them in the same tree (the commit's gate).

### 84.5 DECLARED DISPOSABLE

The lane's scratch tools: the offline reader that listed every file input in
the tracked captures with its wrapper chain (it found the skeleton's blanked
`accept` values and the wrapper-and-label pairing), the one-shot editor that
rewrote the fifteen lines of `blocker-assignments.tsv`, the one-shot cell
noter for `M M14`, `M M15` and `M M18`, the mutation harness, the scan of
every changed file for a byte over 127, and the one-shot repair of a test
fixture line a shell heredoc had mangled (it turned two escapes into a real
line break and a raw byte; the scan is how that was confirmed gone). Each
answered one question once. `scripts/make_benign_upload_image.py` is NOT
disposable: the live proof runs it, and its bytes are pinned by section 7 of
the record (122 bytes, sha256 prefix `5d03126f1fd64701`).

### 84.6 A CAPTURE IS NAMED FOR WHAT IT DRAWS, NOT FOR THE LOAD THAT MADE IT (the 14:23 order)

The live lane's session-8 load was keyed `lk_thread`, and the order that
handed it over called it a message thread's footer. Read with the verb's own
selectors it draws the NEW-MESSAGE composer: one recipient box, no message
event, no conversation title, no active row, a "New message" heading. The
session-3 capture this lane built its aim on reads the same way, and this
lane's own text had called it a conversation's reply form. Neither name was
checked against the page until a second capture made the comparison cheap.

    A CAPTURE'S NAME IS THE LOAD'S INTENT. WHAT IT DREW IS READ OFF IT,
    WITH THE SELECTORS THAT WILL AIM AT IT, BEFORE ANY ROW RESTS ON IT.

### 84.7 A TRACKED COPY PUTS BACK ONLY WHAT ITS SHAPE PROVES

The session skeleton keeps each attribute value as a keyed shape -- letters,
digits, length and a hash whose key stays with the live lane -- and the
shipped `tracked_copy` turns every one into `x`. An `x` satisfies no
`accept` declaration, so the aim's cross-check could not run on the copy.
The builder puts back the two declarations recorded live on 2026-09-05 ONLY
where the skeleton's shape of each matches exactly (`image/*` is L5 D0 n7;
the documents list L52 D1 n85), and refuses the build on any other shape.
The key is never used: the shape is the evidence, and it is printed.

| path | shown failing by |
|---|---|
| `scripts/_build_live8_composer_fixture.py` -- the shape-gated substitution, then the shipped `tracked_copy` | its refusals: a shape matching neither declaration, a count other than one of each, a keyed shape surviving the copy |
| `tests/test_send_attachment.py` -- the six session-8 tests: the copy holds shapes only; the composer's counts; each row aimed at its own input; the composer refused behind a conversation's address | four mutations, each alone and restored by sha256: a photo to the documents input (1 failed); the copy's declarations swapped (3 failed); the recipient-box refusal removed from the reply state (1 failed); a keyed shape left in the copy (1 failed) |

DECLARED DISPOSABLE: the two probes that counted the skeletons with the
verb's selectors, and the mutation runner. Each answered one question once;
the answers are in the lane record, section 5.

## 83. ONE TABLE OF ADMISSIONS, EACH ROW PROVEN NARROW THE SAME SIX WAYS (lane-a-admissions, 2026-10-10)

Record: `_audit/2026-09-28-lane-a-admissions.md`.

### 83.1 `tests/test_lane_a_admissions.py` -- the admission harness

WHAT IT IS. A data table, `ADMISSIONS`, one entry per admitted address: the
census rows it serves, the substrings it crosses (empty for an
allowlist-silence page), and its SIBLINGS, each naming the gate that must
still refuse it. Six parametrized tests run every entry the same way:

1. every own spelling is admitted through the shipped `assert_read_url`;
2. exactly ONE allowlist line matches, anchored at both ends, with no `.*`,
   `.+`, `\w`, `\S`, `\d` or `[^` (a search-shaped line may carry exactly the
   classic query group and nothing else);
3. the exemption excuses EXACTLY the substrings the address trips, measured
   against the shipped tuple rather than copied from the table;
4. every sibling is refused, and on the gate it names -- the refusal's own
   sentence is checked -- and the exemption reaches none of them;
5. EITHER GATE ALONE ADMITS NOTHING: drop the exemption and the substring
   refuses saying a pattern would admit it; drop the line and the allowlist
   refuses;
6. the BLAST RADIUS of each entry, `is_read_url` before and after over
   `blast_radius.corpus()` plus every address in the file: it newly admits
   exactly its own spellings and refuses nothing new.

SHOWN FAILING, four times, each against the `readonly.py` before its
admission (the file restored from `HEAD`, run, then put back and compared
byte-for-byte): 18 failed / 5 passed for the first three entries, 6 / 1 for the
application-settings entry, 12 / 2 for the two settings pages, 96 / 92 for the
twenty-four allowlist-silence pages. In each run the passes were exactly the
sibling and table checks that must hold before AND after. And test 6 caught a
real thing on its first run over a search line: `blast_radius.corpus()`
already carried `/search/results/all/?keywords=x`, which that line admitted --
the instrument named a spelling the author had not listed. (That line was later
withdrawn on other grounds: a fifth search vertical is D2's to grant.)

WHAT IT DOES NOT CHECK, said here so nobody reads it as more: it drives only
the addresses in its table and the shipped corpus. A pinned refusal elsewhere
in the suite -- a size, a needle, a coupling corpus -- is not in its view; this
lane met five of those only when every boundary-driving test file ran
(`tests/test_job_alerts_read_boundary.py`'s exemption count among them).

WHY ONE TABLE. The precedent carve-outs (`test_l1_follower_list_carve_out.py`,
`test_notify_setting_admission.py`) are one file per address, each re-deriving
the same six checks by hand. Twenty-nine admissions in one lane would have been
twenty-nine files whose checks drift apart; a table makes a missing check a
missing COLUMN, visible to anyone adding a row.

### 83.2 Declared DISPOSABLE

Scratch helpers that touched no tracked file except through their output, each
used and discarded: a digest-attribution driver (this register's own
`ast_digest`, run against a base copy of `readonly.py`), a side-table row
updater, a census-cell appender, a column restorer, a block inserter and a
non-ASCII escaper (the last one exists because the file-writing tool decodes a
backslash-u escape into the character it names -- lane L1's entry 7 recorded
the same trap; a byte scan is the measurement).

    AN ADMISSION IS NARROW ONLY IF ITS NEIGHBOURS ARE NAMED, AND A NEIGHBOUR
    LIST WRITTEN BY HAND IS A LOWER BOUND. RUN THE BLAST RADIUS OVER THE
    CORPUS TOO: IT KNOWS SPELLINGS THE AUTHOR DOES NOT.

## 89. A SKELETON'S LINE BREAKS ARE ITS WRITER'S, AND A WORD IS PUT BACK ONLY WHERE THE SESSION'S OWN KEY SAYS IT STANDS (lb1-profile-build, 2026-10-10)

**Registered 2026-10-10.** Full record: `_audit/2026-10-10-lane-b1-profile-build.md`.
Numbered 89 by the orchestrator's allocation, appended at the end; renumber
at the merge if another lane took it.

### 89.1 A TRACKED COPY THAT DRIVES A WRITE MUST DRAW THE TEXT THE READER COMPARES

The live lane's skeletons write every node on its own line. Inside an
`option` those line breaks become part of the option's `textContent`, which the
shipped value reader returns UNTRIMMED by design -- a value is read to be put
back. The first drive of P A22 over session 7's tracked copy withheld Save
(`the_field_did_not_move`): the choice never read equal to the requested text.
The harness told the truth about a FIXTURE defect, and the fix went into the
builder (each option's text written inline), never into the test or the
package. LinkedIn's live options carry no such whitespace -- P A21's live proof
read the chosen option equal at the first poll.

    A SKELETON IS A FORMAT, NOT THE PAGE. WHERE A READER COMPARES TEXT
    EXACTLY, THE COPY MUST DRAW THAT TEXT EXACTLY -- OR THE FIRST RED IS
    ABOUT THE COPY.

### 89.2 RESTORE A WORD ONLY WHERE ITS KEYED SHAPE STANDS, AND ONLY IN THE ROLE IT PLAYS THERE

A tracked copy reduces every text to `x`, so a reader that aims by accessible
name has nothing to aim at. The builders of this lane put back a CLOSED list of
LinkedIn's words, each only where the skeleton's shape equals the word's shape
under the session's OWN key -- equal letters, digits, length and HMAC -- so
nothing is restored on a guess. And by role: the pronoun words are restored as
an option's text only; the same word stands once on his top card and stays `x`
there.

    A WORD THE KEY CONFIRMS IS STILL ONLY A UI WORD IN THE PLACE IT WAS
    CONFIRMED FOR.

### 89.3 A ROW THAT NEEDS NO NEW CODE STILL NEEDS A TEST THAT CAN FAIL

P A22 moved on a control the shipped write already aims at. Its test drives the
real calls over session 7's copy AND over session 4's, where the select is not
drawn and the same write is refused: the pass is the control's presence, not
the harness's.

### 89.4 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/_build_intro_editor_live7_fixture.py` `--check` | a one-word plant in the committed copy ("Example Organisatioz"): `the committed fixture is STALE`, exit 1; restored: current, exit 0 |
| `tests/test_the_intro_editor_draws_his_organization_select.py` | the first drive RED on the newline-wrapped option text (`the_field_did_not_move`, Save withheld, 1 failed 4 passed); the control: the same write over session 4's editor raises `0 controls in this editor are named 'Organization'` and stores nothing |
| `scripts/_build_dashboard_fixture.py` `--check`; `linkedin_server/analytics_hub.py`, `tests/test_analytics_hub.py` (child lb1-dashboard) | `--check` on a copy with one value changed: DIFFERS, exit 1; RED first (`ImportError`); seven mutations each turning tests red -- any href a card (8 failed), a label naming another metric (1), an unrecognised label kept (3), the card texts carried out (3), a worded value parsed (5), no icon read as increase (1), the scope reaching the aside (3); a plain `1234` value red under the first pattern (1 failed, 33 passed) |
| `scripts/_build_audience_fixture.py` `--verify` and `--check`; `linkedin_server/audience_analytics.py`, `tests/test_audience_analytics.py` (child lb1-audience) | `--verify` REFUSED the child's first build, whose restores had all landed one line early (`HTMLParser.getpos()` in `handle_data` reports the preceding tag's line -- a round-trip `--check` cannot see it, re-deriving by the same rule); `--check` on a one-letter plant: DIFFERS, exit 1; four weakenings each turning tests red -- redaction off (5 of 11: a planted name left the reader), any drawn word accepted (2), entries read page-wide (1: the aside read), the view from the first tab (2) |

### 89.5 DECLARED DISPOSABLE

The lead's and the children's scratch probes: the counts-only word counter over raw captures, the
editor-control lister, the keyed-shape matcher and locator, the scratch
skeletoniser, the census-cell appender, the pin re-deriver, the DELTA inserter
and the conflict resolver. Each answered one question once; the answers are in
the record.

## 90. A FIXED LABEL READ OFF A KEYED SKELETON, FROM A CLOSED VOCABULARY, BEFORE ANYTHING IS BUILT ON IT (lb2-network-build, 2026-10-10)

**Registered 2026-10-10.** Full record: `_audit/2026-10-10-lane-b2-network-build.md`.
Numbered 90 by the orchestrator's allocation, appended at the end; renumber
at the merge if another lane took it.

### 90.1 READ THE CAPTURE A BUILD STEP NAMES BEFORE BUILDING ON IT

A next-step ledger that says BUILD names a capture; it does not say the
capture draws what the row needs. Lane B2 was handed seventeen BUILD rows and
read each capture first: twelve did not draw the control or the section their
row needed -- a feed menu no route can aim at an item he names, a search page
whose first render draws no School, Industry or Keywords control, a
newsletter list with no unsubscribe control (the ledger had counted the word
inside the fixture's own header comment), a named profile with no rail, a
companies search drawing slugs where the row's bar needed numeric ids. Two
more needed no build: their payload was already delivered and proven by a
shipped route (D6).

    A STEP THAT NAMES A CAPTURE IS A HYPOTHESIS ABOUT THE CAPTURE. READ THE
    CAPTURE AGAINST THE ROW BEFORE THE FIRST LINE OF THE BUILD.

### 90.2 A KEYED SHAPE CAN BE TESTED, AND ONLY A CLOSED LIST MAY BE TESTED AGAINST IT

The live lane's skeletons hide every value off a closed list behind a keyed
shape, so a menu entry or a filter label reads as `{L13D0n14:...}`. With the
session's key on the box, a candidate's shape can be computed by the same
function and compared: an equal shape is the label, measured. The same key
would let a list of NAMES be tested -- the reversal it exists to prevent -- so
the instrument tests its OWN literals and takes no label from any caller.

    A KEY THAT LETS YOU CHECK A STRING LETS YOU GUESS ONE. ALLOW THE CHECK
    ONLY OVER A VOCABULARY WRITTEN IN THE CODE.

### 90.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/verify_fixed_labels.py`; `tests/test_verify_fixed_labels.py` | RED under a one-line mutation, reverted: the keyed-shape lookup removed, `test_a_planted_label_is_counted_verbatim_and_by_keyed_shape` fails `assert 0 == 1` on `Not interested` (1 failed, 6 passed); the control `test_the_key_decides_it_another_key_counts_only_the_verbatim_word` reads the same planted skeleton with another key and counts 0 for every shaped label, 1 for the verbatim one; a decorated `School (3)` counts 0 for `School`; the parser's options are exactly `--skeleton` and `--key` |

### 90.4 DECLARED DISPOSABLE

The lane's scratch readers -- the first label checker the instrument replaced,
the label locator, the markup excerpter (verified labels spelled, every other
shape reduced to its counts), the open item's tree printer, the feed aim
probe, the People-tab outline probe -- and the census, ledger and pin editors.
Each answered one question once; the answers are in the record, and the label
readings were re-taken with the committed instrument.

## 91. A PAGE STRING LEAVES INSIDE THE ONE RECORD MADE FOR IT, AND A BASELINE MOVES BY THE ENTRY THAT CHANGED (lb3-messaging-build, 2026-10-10)

### 91.1 THE FIRST POST RECORD IS SCOPED BY ITS CONTAINER, NOT BY ITS CLASS

`linkedin_read_item_text` returns an item's own words, the first adopter of
`people_data.Post`. On the one tracked permalink capture the generic text
class `.update-components-text` counts EIGHT in `main` -- the item's words and
seven comments' -- while the description's own words container counts ONE in
the description and ONE in all of `main`. The reader requires both to be one;
a control that weakens either to "the first match" lets a second item's words
through.

    A TEXT CLASS SAYS WHAT KIND OF WORDS; ONLY THE CONTAINER SAYS WHOSE.

### 91.2 A SHARED BASELINE MOVES BY ONE ENTRY

Two guards keep committed verdict files (`tests/reader_leak_baseline.json`,
`tests/tool_envelope_baseline.json`) whose regeneration re-drives every reader
or tool. A lane adding one reader drove ONLY that reader through the guard's
own `drive` function and inserted its one verdict, so its diff is one line
and a sibling lane's concurrent entry cannot conflict with a regenerated
whole. The guard itself then re-checked the whole set (704 passed).

    REGENERATE THE WHOLE ONLY WHEN THE WHOLE CHANGED.

### 91.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `linkedin_server/item_text.py`; `tests/test_item_text.py` | RED with the module absent (`ImportError: cannot import name 'item_text'`); the plants (a comment's words, a second item, a second words container inside and outside the description, an organisation author, no description) each refused; and `test_control_each_check_weakened_lets_its_plant_through`: with both uniqueness checks weakened, a second item's words come through; with the main-wide count weakened, a container outside the description gets past |
| `tests/test_c43_rests_on_the_feed_content_ruling.py` (re-bound) | the binding required GAP and went red on the move; it now requires COVERED-UNFIRED AND both rulings named in the cell, and still holds `feed.py`'s IN and OUT halves |

### 91.4 DECLARED DISPOSABLE

The lane's scratch tools: the selector-count probes over the permalink and the
messaging captures, the one-entry baseline writers for the two guards, the
census cell editors and the conflict resolver. Each answered one question
once; the answers are in `_audit/2026-10-10-lane-b3-messaging-build.md`.

## 93. A LIVE SKELETON FILLED AT TEST TIME, WITH A NEEDLE IN EVERY PLACE THE READER MUST NOT READ (lb5-groups-build, 2026-10-10)

**Registered 2026-10-10.** Full record: `_audit/2026-10-10-lane-b5-groups-build.md`.
Numbered 93 by the orchestrator's allocation, appended at the end; renumber at
the merge if another lane took it.

### 93.1 THE TRACKED SKELETON IS THE FIXTURE; THE PEOPLE ARE WRITTEN IN ONLY FOR THE RUN

The live lane's skeletons keep LinkedIn's markup and reduce every member's text
to `x`. A reader built over one needs people in it to say anything, and a new
committed fixture would be a second copy of the capture that can drift from it
and a new place a name can be stored. So the test loads the TRACKED skeleton
itself into a headless browser with every request aborted, writes synthetic
people into the person slots for the run, and plants a needle in every slot the
reader must never read -- the screen-reader copy, a button's label that names
the member, the presence text, the photo's alt, a badge's label, the page's own
title. The reader passes only if every person comes back and no needle does.

    A SKELETON IS ALREADY THE CAPTURE. FILL IT AT RUN TIME, AND PLANT A
    NEEDLE WHERE THE READER MUST NOT LOOK -- A LEAK CHECK THAT PLANTS
    NOTHING CAN ONLY PASS.

### 93.2 THE ENTRY

| path | shown failing by |
|---|---|
| `tests/test_group_members.py` (`FILL`, `NEEDLES`, `readings()`); the reader `linkedin_server/group_roster.py` | the headline aimed at the badge's screen-reader copy (`group_roster.HEADLINE` patched) carries the needle out (`test_THIS_CONTROL_CAN_FAIL_a_reader_aimed_at_the_badge_carries_the_screen_reader_copy`); the laced name really reached the page (`test_THIS_CONTROL_CAN_FAIL_the_lace_really_reached_the_page`); a click, a wheel and a scroll plant each caught by the read-only allowlist; a write tool reaching the reader through a helper found; and, on the base tree `f93104c`, the file fails at collection (`ImportError: group_roster`) |

### 93.3 DECLARED DISPOSABLE

The lane's scratch tools: the stdlib skeleton inspector (buttons, anchors,
roles, texts), the per-row roster structure dump and the group-home control
census by region. Each answered one question once; the answers (20 rows, 16
degrees, 5 rail-only Join buttons, one invite control, one closed share box)
are in the record.

## 95. A RED THAT ONLY CI SEES IS A RESOLVE UNTIL SHOWN OTHERWISE, AND A PRESS TEST IS RUN UNDER EVERY VERSION THE BOUNDS ADMIT (fixes-26, 2026-11-24)

### 95.1 REPRODUCE THE RESOLVE BEFORE THEORISING ABOUT THE RUNNER

Master f339459 was red on every platform of the full matrix and green on this
box under every flag, and the working theory was runner load. The job logs
answered it in one comparison: the last green run installed playwright 1.63.0,
the red one 1.64.1, because `requirements.txt` leaves playwright unpinned. An
isolated env with the red run's exact versions (browsers in a scratch path, the
shared cache untouched) reproduced all four failures on a quiet box, serially,
with the CI signatures; a one-capture probe then showed the mechanism -- under
1.64.1 a press whose navigation is answered `204` does not resolve within its
bound and holds the page's next waits to theirs -- and the same probe, run over three answers
under three versions, chose the fix.

    WHEN ONLY CI IS RED, DIFF WHAT CI INSTALLED BEFORE ANYTHING ELSE, AND
    REPRODUCE THAT RESOLVE LOCALLY. A THEORY ABOUT LOAD CANNOT BE SHOWN
    FAILING; A VERSION CAN.

### 95.2 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_the_apply_answer_lands_nowhere.py` -- a pressed apply anchor's navigation, as `tests.test_writes.FixtureNavigator` answers it, must land nowhere and leave the page's waits alive | with the old `204` answer under playwright 1.64.1: `Page.click: Timeout 5000ms exceeded` (it passes under 1.63.0 with either answer, which is why the box never saw the red) |
| `tests/test_follow_company_page.py` section 10 -- the Page's own follow control drawn twice is one control, and the press is its top card | against the old verdict, 4 of 4 failed with the refusal sentence session 10 recovered ("2 controls ... and 2 of them read it followed by a heading the Page prints there, where exactly one must") |

### 95.3 DECLARED DISPOSABLE

The lane's scratch tools: the isolated-resolve builder (a `uv venv` plus the
red run's pins, browsers in a scratch path), the one-capture press probe and
its three-answers-by-three-versions grid, the top-card aim verifier over six
worlds, and the people-card counter. Each answered one question once; the
answers are tables in `_audit/2026-10-26-fixes.md`. The recipe in 95.1 is the
part worth keeping, and it is kept here.

## 96. A REFUSING WRITE IS SHOWN READING ITS OWN SURFACE, PRINTING WHAT IT SAW, AND MINTING NOTHING (builds-26, 2026-11-24)

**Registered 2026-11-24.** Full record: `_audit/2026-10-26-builds.md`.
Numbered 96 by the orchestrator's allocation, appended at the end; renumber at
the merge if another lane took it.

### 96.1 A TOOL THAT CANNOT ACT IS STILL TESTED AS A TOOL

Three writes were owed whose controls no capture holds: the tracker row's stage
item (behind a closed overflow menu) and the per-skill endorse control, in
both directions. Built as sanctioned specs outside `PERFORMABLE`, the danger is
not a wrong press -- `mint` refuses at issue -- but a refusal that reads
nothing, or reads the wrong page, or says a fixed sentence whatever the page
drew. So each test drives the REAL gate over a frozen world and asserts the
three things a refusing write owes: exactly one load, of the surface its own
`state_from` names (the Saved tab; the named profile, through the second
door); a block that prints what that load saw (the job's row, or the counts of
endorse-shaped buttons, and whom the profile resolved to); and no token, no
grant, no press. And the refusal's GROUND is pinned to the capture it was
measured on, so a capture that changes it fails the test rather than leaving a
stale refusal standing.

    A REFUSAL IS A MEASUREMENT OR IT IS A SLOGAN. DRIVE IT, PIN ITS GROUND
    TO THE CAPTURE, AND PROVE THE PAGE IT READ WAS THE PAGE IT ACTS ON.

### 96.2 THE ENTRY

| path | shown failing by |
|---|---|
| `tests/test_tracker_stage.py`; `linkedin_server/tracker_stage.py`, `writes._read_tracker_stage_row` | on the base tree `ef5b489` the file fails at collection (`ImportError: cannot import name 'tracker_stage'`); `test_the_capture_draws_a_closed_menu_and_no_item` pins the refusal's ground (two closed `Overflow menu` controls, no stage item) to `tests/fixtures/jobs_tracker_row.html`; a job absent from a partial list reads `unknown`, never `not_saved` |
| `tests/test_endorse_skill.py`; `linkedin_server/endorse_skill.py` | on `d7a203d` the file fails at collection (`ImportError: cannot import name 'endorse_skill'`); `test_an_endorse_shaped_button_is_counted_and_never_pressed` plants a press handler on a DERIVED endorse-shaped button and asserts the count moves to 1 and the body is never marked; a landing on another profile reads `unknown` and refuses |

### 96.3 DECLARED DISPOSABLE

The lane's scratch copies of the base trees (`git archive` into the scratch
directory, used once each for the red-first runs) and its edit scripts. Each
answered one question once; the answers are in the record.


## 98. A RED LOG SAYS WHICH TEST FAILED, NOT THAT SOMETHING FAILED (lane-ci-fix-26, 2026-10-26)

**Registered 2026-10-26.** Full record: `_audit/2026-10-26-lane-ci-defect.md`.
Numbered 98 by the brief, appended at the end; keep heading-number order.

### 98.1 THE MUTATION THAT KILLED THE GUARD

`scripts/lane_ci.py wait`, on a red lane run, printed only
`##[error]Process completed with exit code 1.` and no test id. The cause was
measured on lane run 38060371469 (2026-10-10, red on shard 0): that
`--log-failed` dump was retrievable live on 2026-10-26 (97 lines, fixture
source = live log, not a reconstruction), and in it the failing test id
(`test_no_new_unresolvable_citation_appears`) rides THREE line classes the
shipped regex never matched, because CI runs the suite with `pytest -q -rs`
and `-rs` prints no `FAILED tests/...::test` id lines:

- the `______ test_name ______` sub-banner opening each FAILURES block
- the first `E       ...` line of that block (the message)
- the `tests/file.py:NNN: Reason` reference line closing it

The old pattern `(FAILED|ERROR) \S|##\[error\]|REFUS` matched none of those,
so the extractor returned exactly one line (the banner). The fix unions the
three `-rs` classes into `_FALLING_LINE`, strips the BOM gh leaves on the
first annotation line of a step, and makes `_report` print
`no failing lines found` rather than a silent section when a red verdict's
log names no test. The negative control (a green log, or a red log whose
lines carry no failing class) must still say so out loud.

### 98.2 THE ENTRY

| path | shown failing by |
|---|---|
| `scripts/lane_ci.py` (`_FALLING_LINE`, `first_failing_lines`, `_report`) | `tests/test_lane_ci.py::test_the_rs_log_yields_the_failing_test_id_not_just_the_exit_banner` (the `LOG_RS` fixture transcribed from the live log of run 38060371469 returns only the banner pre-fix); `::test_the_rs_log_through_wait_prints_the_failing_test_id` (the end-to-end half through `_report`); `::test_a_red_run_whose_log_has_no_failing_lines_says_so` and `::test_a_red_run_whose_log_is_only_progress_lines_says_so` (the two negative controls); `::test_the_second_failure_block_keeps_its_own_identity_lines` (per-text dedup must not swallow a second block's banner or reference). Pre-fix run: 5 failed, 41 passed; post-fix: 46 passed. |

### 98.3 DECLARED DISPOSABLE

The two scratchpad probes (`probe_lane_ci.py` — measured the pre-fix extractor
returning one line on the live log; `probe_fixed.py` — measured the post-fix
extractor returning five: the sub-banner, two E lines, the reference line,
the banner). Each answered its one question once; the answers are in the
record. The live log capture itself lives in scratch, never in the repo:
its last line's `##[error]Process completed with exit code 1.` plus the test
id and the `tests/test_a_cited_sha_resolves.py:779` reference are what the
`LOG_RS` fixture transcribes.

### 98.4 SECOND PASS (2026-11-25): THE IDS ARE READ ON THEIR OWN, AND THE SHIPPED CODE IS RUN OVER THE REAL LOG

The first live four-failure red run the fixed extractor read (lane run
40371662148, two failed shards) was named three-of-four: the detail view keeps
every `E` line and frame, and its 20-line cap ran out one block early. The ids
are now a separate, uncapped read, `failing_test_ids`, printed first by
`_report` as runnable node ids (a sub-banner paired with the first `tests/`
reference inside its own block), with the count withheld past `ID_LIMIT`.
Two shapes were measured on the way. pytest pads a name too long for the line
with ONE underscore a side (COLUMNS=80, CI's fallback), which a four-underscore
pattern drops; and widened to any fill, the pattern took the `_ _ _ ... _`
frame separator for a test. The second was caught only by driving the shipped
`_report` over the real log: the fixture transcribed from that same log had
copied only lines the OLD pattern matched, so it never carried the separator.

    A FIXTURE TRANSCRIBED THROUGH THE PATTERN UNDER TEST INHERITS THAT
    PATTERN'S BLIND SPOTS. RUN THE SHIPPED CODE OVER THE REAL ARTIFACT
    BEFORE TRUSTING THE TRANSCRIPTION.

| path | shown failing by |
|---|---|
| `scripts/lane_ci.py` (`failing_test_ids`, `_node_id`, `ID_LIMIT`, `_SUBBANNER`, the any-width banner class in `_FALLING_LINE`, `_report`) | `tests/test_lane_ci.py::test_a_four_failure_log_names_every_failing_test_through_wait` (`LOG_RS4`, from run 40371662148: no node id printed, the fourth test absent), `::test_a_traceback_separator_is_neither_a_test_nor_a_detail_line` and `::test_failing_test_ids_are_node_ids_paired_inside_their_own_block` (five ids for four failures once the real separators joined the fixture), `::test_a_long_name_padded_with_one_underscore_is_still_a_failing_test` (the old pattern returned only the reference line), `::test_a_red_log_with_lines_but_no_test_id_says_no_id_was_found`, `::test_more_failing_tests_than_the_id_limit_says_how_many_it_withheld`; the fixture's own control, `::test_the_four_failure_fixture_really_crowds_the_detail_cap`. Reds: 10 failed / 47 passed, then 3 failed / 55 passed; green 58 passed. Over both real red logs: 1 of 1 and 4 of 4 named. |

### 98.5 DECLARED DISPOSABLE (second pass)

`old_vs_new.py` (the base and lane-head extractors, as shipped, over one real
log), `report_on_real_logs.py` (the shipped `_report` over real logs, gh
stubbed to return them), `resolve_instruments.py` (this register's 95/98 merge
union) and the pytest banner-shape probe. Each answered one question once; the
answers are in `_audit/2026-10-26-lane-ci-defect.md`, "Second pass".

## 99. A GUARD IS SHOWN FAILING BY ITS OWN MUTATION, AND THE BYTECODE GOES BEFORE EVERY RUN (apply-26, 2026-11-25)

### 99.1 A MUTATION SWEEP CAN RUN THE PREVIOUS MUTATION

The multi-step walker's guards were each disabled by one exact-string edit of
their module, only their own tests run, and the module restored byte for byte.
The first sweep reported one guard surviving, and the guard was sound: two
consecutive mutations shortened the file by the same 17 characters inside one
second, so the `.pyc` written for the first carried the size and the
whole-second mtime of the second's source, and Python loaded it -- the test ran
the PREVIOUS mutation's code and passed. Deleting the module's bytecode before
every run, and writing none (`PYTHONDONTWRITEBYTECODE=1`), turned the survivor
red: 40 of 40. The final sweep is 79 of 79, and one of its reds was earned the
other way: a guard that survived its mutation because a sibling check always
refused first, so it could never be the one to fire. It was moved, not kept.

    A MUTATION RUNNER THAT LEAVES BYTECODE ON DISK MEASURES WHICHEVER
    VERSION PYTHON BELIEVES IS CURRENT. DELETE THE MODULE'S .pyc BEFORE
    EACH RUN; SIZE AND SECONDS ARE NOT AN IDENTITY.

### 99.2 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_apply_answers.py` -- the shared JSON answer bank is found by its runtime order (never by `JOBHUNT_HOME`, which keeps jobcore's meaning), reads only confirmed, answers only a wording its class lists in its own kind, platform and option set, never serves an expired answer or lets a never-auto one fire unseen, refuses a malformed file whole with no value in the refusal, imports Naukri's cache as drafts only, and is read fresh | mutations A1-A37 of the record's section 2.6, each red on its named test; its jobcore parity test runs jobcore's own `config.locate`, found as the vendored-copy drift guard finds jobcore, and fails rather than skips without it (T1) |
| `tests/test_apply_walk.py` -- the walker refuses every unmeasured shape naming what it saw, stops on any question his bank cannot answer, never presses Submit in a dry walk and presses it once on confirm, opens no flow before its inverse is measured, and reads the Draft tab on its real skeleton | mutations W1-W43, each red on its named test |

### 99.3 DECLARED DISPOSABLE

The lane's scratch tools: the mutation runner (its bytecode rule is kept in
99.1), the two bank-template generators and the move to the ruled location (each
wrote only over the lane's own unconfirmed copy; the move asked pipeline-26's
guard first and removed the old copy only after a byte-for-byte check),
the baseline-line and queue-line appenders, and the
read-only evidence sweep that inventoried every apply capture on the box. Each
answered one question once; the answers are in `_audit/2026-11-25-apply.md`.

## 100. A MERGED CHILD'S TESTS ARE SHOWN FAILING AGAIN ON THE TREE THEY JOIN (build-p26, 2026-11-25)

**Registered 2026-11-25.** Full record: `_audit/2026-11-25-build-p26.md`.
Numbered 100 by the brief, appended at the end; keep heading-number order.

### 100.1 THE ENTRY

Lane B1's child built the follower-list reader on a branch based six weeks
behind this tree, and its reds were taken there. A test shown failing on a
different tree is a claim about that tree, so each was mutated again here,
after the merge, before the row moved.

| path | shown failing by |
|---|---|
| `tests/test_followers_list.py`, `tests/test_followers_list_people.py` (built by lane B1's child `lb1-followers`, merged by this lane) | four mutations of `linkedin_server/followers_list.py`, each run against the tests that should catch it, the module restored after each: the side check removed (`test_each_side_plant_refuses_the_read`, 1 failed); the name read from the button's `aria-label` (`test_a_name_in_every_button_label_never_appears`, `test_the_module_stores_nothing_and_reads_no_attribute_but_href`, 2 failed); the per-call bound lifted (`test_each_mitigation_holds_and_fails_without_its_code`, 1 failed); "Follow back" accepted as "Follow" (`test_each_row_plant_makes_that_row_unknown`, `test_a_word_maps_to_a_relation_only_exactly`, 2 failed, 8 passed). Restored: 35 passed. |

A MERGE-TIME CATCH BY A SHIPPED GUARD, recorded rather than registered (it was
already in the register's corpus): `tests/test_people_data.py::test_the_instructions_name_exactly_the_declared_people_tools`
went red on the merged tree, naming `linkedin_my_followers_list` -- the tool
joined `PEOPLE_TOOLS`, and the guard postdates the child's branch -- and passed
once the server's instructions named it.

### 100.2 DECLARED DISPOSABLE

`probe_p26_captures.py` and `probe_p26_followup.py` (counts-only readings of
the raw captures and keyed skeletons behind the twelve rows; never shown
failing, each answered its question once and the answers are in the record's
section 2); `mutate_followers.py` (the mutation harness; it registers the
tests above, and was never itself shown letting a mutant through); and the
one-shot edit scripts (`resolve_union.py`, `resolve_server.py`,
`resolve_surface_two.py`, `resolve_server_surface.py`, `edit_tables.py`,
`edit_cells.py`, `edit_pins.py`), each asserting the exact text it replaced.

---

## 101. A WRITE ADDRESSED BY HIS OWN WORDS IS COMPOSED IN ONE SPELLING, AND THE PAGE ONLY VETOES IT (build-jmn26, 2026-11-25)

**Registered 2026-11-25.** Full record: `_audit/2026-11-25-build-jmn26.md`.
Numbered 101 by the orchestrator's allocation, appended at the end; renumber
at the merge if another lane took it.

### 101.1 A SEARCH IS AN ADDRESS NOBODY MAY HAND-WRITE

`J 31`'s pair is the first write whose target is not an id but a query -- his
keywords and a location. Two dangers follow, and each has a test that fails
without the code that answers it. A query the caller writes by hand could
carry a filter, a second key or a different spelling that rebuilds to another
url than the one he saw; so the tool composes it (`query_for`), the gate
re-derives it (`canonical`, inside `writes._target_for`), and any target that
is not that one spelling is refused before a page loads. And LinkedIn may
answer a search with ANOTHER search -- its AI search, a rewritten query -- on
whose switch a press would set some other alert; so the landing is compared
with his two values at the preview, the click and the fresh render, and every
other landing vetoes, withheld and never quoted.

    WHEN THE TARGET IS HIS WORDS, ONE FUNCTION SPELLS IT, THE GATE RE-SPELLS
    IT, AND THE PAGE MAY ONLY SAY NO.

### 101.2 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_search_job_alert.py`; `linkedin_server/search_alert_switch.py`, the `job_search` branch of `writes._target_for`, and the `search_alert_switch` arms of `observe`, `_assert_landed_on_target`, `_live_control` and `_verify_after` | on the base tree `afa8442` the file fails at collection (`ImportError: cannot import name 'search_alert_switch'`), and with the module present but `writes` unwired, `WriteAttemptError: 'set_search_job_alert' is not a sanctioned write`; green 49 passed. `test_a_target_not_in_the_one_spelling_is_refused` pins six spellings the gate refuses; `test_the_page_may_veto_the_search_and_never_supply_one` pins eight landings; `test_the_tracked_copy_with_its_word_reduced_reads_unknown` keeps the anchor word load-bearing |
| `scripts/_build_search_alert_skeleton.py` (the provenance of `tests/fixtures/live2/j107_search_alert.html`) | refused, writing nothing, on another session-2 skeleton ("this skeleton's tracked copy is not tests/fixtures/live2/j107.html") and on the right skeleton under another session's key ("the toggle's text did not match its measured word; refusing to write it"); a fixed point on its own input (sha256 `3d7cceee5588bfba`, built twice) |

### 101.3 DECLARED DISPOSABLE

The lane's scratch probes -- the keyed-shape word counter, the region printer
(a skeleton's tag structure with matched candidates only), the card-label
counter for `J 84`, the census cell editor, the ledger and queue editor, the
pin re-deriver and the note writer -- and the exported base tree used for the
red-first runs. Each answered one question once; the answers are in the
record.

## 102. AN ADDRESS IS ADMITTED IN THE SPELLING LINKEDIN DRAWS, QUERY INCLUDED, OR NOT AT ALL (admit26, 2026-11-25)

Record: `_audit/2026-11-25-admit26.md`.

### 102.1 `tests/test_admit26_admissions.py` -- section 83.1's harness over this lane's table

WHAT IT IS. Lane A's harness (83.1), its six conditions unchanged, over this
lane's own `ADMISSIONS` table of ten entries: five of his own profile editors
past `/edit/`, his "Open to" services page, `/mynetwork/`, his Data privacy and
Premium account settings pages, and his job-preferences page. One field is
added, `twin=False`, for a spelling that ends in a query value and so has no
slash twin (the add-an-Experience form, the job-preferences page); the shape
check then holds the exact query as part of the line.

SHOWN FAILING, six times, each entry against the boundary of the commit before
it: 30 failed / 7 passed for the five editors, 4 / 2 for the services page,
4 / 2 for `/mynetwork/`, 6 / 1 for the privacy category, 4 / 2 for the Premium
page, 4 / 2 for the job-preferences page. In every run the passes were exactly
the controls an admission must not move -- the siblings, the empty exemption of
an allowlist-silence page, the tuple size and the duplicate check.

| path | shown failing by |
|---|---|
| `tests/test_admit26_admissions.py` (`ADMISSIONS`, the six parametrized conditions, `twin`) | each entry run against the previous commit's `readonly.py` before its line existed: 30 / 7, 4 / 2, 4 / 2, 6 / 1, 4 / 2, 4 / 2 (failed / passed); green after each, 68 passed at the last |

### 102.2 What was measured on the way

    A TABLE THAT NORMALISES QUERIES AWAY CANNOT SAY WHICH SPELLING WAS DRAWN.
    READ THE CAPTURE ITSELF, FOR SHAPES ONLY, BEFORE WRITING AN EXACT LINE.

`_audit/_census/completeness-annotations.tsv` records the add-an-Experience
form as `/in/<entity>/edit/forms/position/new` and the job-preferences page as
`/jobs/preferences`; the raw captures of that corpus draw the first only with
`?profileFormEntryPoint=identityModuleMirror` and the second only as
`?viewType=SEEKING_PREFERENCES`, and the volunteering page only with his own
profile id in its query. Census cells written from the table inherit its
normalisation (`P D5`'s and `P I12`'s both read bare). The lines admit the
drawn spellings; the volunteering page went to a question instead.

An existing guard's limit, met: the census-prose check reads only the first
6000 characters after its section heading, so a census cell that grows can
push a claimed surface out of the window -- record the growth in the cell
tersely, as section 3.5 of the record did.

### 102.3 DECLARED DISPOSABLE

`measure_addresses.py` (every ADMIT address through the shipped gate and the
whole forbidden tuple), `dump_cells.py` (each row's census cells, by the
shipped walk), `shape_scan.py` (route shapes in the raw captures, member
segments replaced), `digests.py` (the invariant test's own `ast_digest`, tree
against base), `ledger_edit.py` (asserting edits to the two ledger tables) and
`table68.py` (section 6's table from the ledgers on disk). Each answered one
question once; the answers are in the record.

## 103. A PRESS IS CLOSED BY ITS OWN EVIDENCE, AND A CLICK THAT CANNOT BE MADE IS A READING (live-s11, 2026-11-26)

The live lane's session-11 runner (`runner_s11.py`, kept in the live lane's
gitignored `_state/live11/tools/`, beside its offline checks): five checks, each
SHOWN FAILING offline on a synthetic page before it was trusted, then held live
from load 28 to load 40, every press closing on its own evidence. The record is
`_audit/2026-11-25-live-session-11.md`, "E10" and "Instruments".

### 103.1 The close rule, by the opening's own evidence

A trigger whose `aria-expanded` FLIPPED on the press is closed when it reads its
before-value again; any other opening is the set of popups that became visible
on the press, held by REFERENCE (a JS handle, nothing written into the page),
closed when each is hidden or gone; nothing flipped and nothing appeared is
nothing opened, and is not Escaped (an Escape then would close the composer it
sits in). MEASURED LIVE (load 27): a feed item's menu closed on Escape while the
feed went on drawing itself, 11 popup containers at the load, 16 open, 15 after;
a page-wide count of dialogs and of closed words gave that growth to the press.

    A PAGE THAT KEEPS HYDRATING LENDS ITS GROWTH TO WHATEVER WAS PRESSED LAST.
    JUDGE AN OPENING BY ITS OWN TRIGGER, OR BY THE ELEMENTS IT DREW.

### 103.2 The not-actionable reading

A visible control whose click's actionability wait times out (load 26: the
feed's search input) is reported NOT PRESSED and nothing is Escaped; the search
box falls back to a focus, the same disclosure. Shown failing: a covered button
raised TimeoutError on the old runner and read "not pressed" on the new.

### 103.3 The click site's document guard

A document request during any press is an uncounted load: it is counted into
the ledger by hand at once and the phase stops. Shown failing on a link press,
counted into a fake ledger.

### 103.4 The people gate

Raw is kept only on a line whose save column asks for it AND whose page draws no
member link other than `/in/me/` and his own slug: withheld on 11 of the
session's 18 such loads, kept on 7. Shown failing on a planted page. It cannot
see a person drawn without a profile link: stated, not smoothed.

### 103.5 The keyword veto, scoped by class

A keyword sharing a word with the identity key's classes that name him, the
people he named, his places or employers, or equal to any key value as a whole
phrase, is refused before any load. Shown failing first: the first version
matched every class and refused two generic words that sit in a page he
follows and in a denied-terms class.

### 103.6 Declared disposable

The session's offline page probes, member-link counter, patchers, item reader
and summariser; each answered one question once, and the answers are in the
record.


## 104. A SELF SIGNAL IS A RELATION THE PAGE DRAWS, MEASURED ON EVERY CAPTURE BEFORE IT IS TRUSTED, AND SHOWN REFUSING EVERY OTHER PROFILE (selfprofile26, 2026-11-26)

**Registered 2026-11-26.** Full record: `_audit/2026-11-26-selfprofile26.md`.
Numbered 104 by the orchestrator's allocation, appended at the end; renumber at
the merge if another lane took it.

### 104.1 THE MARKER WENT AWAY AND FIVE GATES REFUSED HIM

LinkedIn stopped writing `isSelfProfile` on the `/in/me/` landing (live session
11, 2026-11-25). Every gate that anchored on it refused his own profile, and one
of them -- the census's item veto -- named neither the parameter nor its
constant, so a grep for the marker could not find it. The replacement signal is
a RELATION, not a presence: an editor control whose href names THE MEMBER THE
URL LANDED ON. It was measured on every capture on disk before anything was
built on it (4 on the new landing and on each older self capture, 0 on each
other member's), and the measurement is kept as a test that re-runs the shipped
reader over those same captures.

    A SIGNAL THAT REPLACES AN ASSERTION IS MEASURED ON EVERY CAPTURE FIRST,
    AND EVERY LOOSENING OF IT IS A MUTATION SOME TEST MUST CATCH.

### 104.2 THE ENTRY

| path | shown failing by |
|---|---|
| `tests/test_self_profile_without_the_url_marker.py`; `linkedin_server/self_profile.py`; the new rows of `tests/test_activity_items.py` and `tests/test_press.py` | on the base tree `4c62196` every behavioural test refuses his real landing exactly as the live session did (`self_assertion_unreadable` from both editor tools, the activity tool and the census veto; `address_not_admitted` from the press gate; `self_assertion_not_true` from the live harness) and the module tests fail at import. Four mutations of `self_profile.py`, each run against the new file: ANY MEMBER ROOT IS SELF -> 9 failed, every control among them (another member's profile admitted by the editor gate, the activity reader, the census veto, the press gate and the harness); THE RELATION DROPPED -> 1 failed (`test_the_signal_on_every_tracked_profile_capture`, the re-landed landing reading 4/4/4); THE VETO DROPPED -> 3 failed; THE ACCESSIBLE NAME DROPPED -> 0 failed on the first run, so a control was ADDED (another member's real profile carrying a plain link to its own editor) and the rerun failed 3, the press gate admitting that profile among them |

### 104.3 A MUTATION THAT NOTHING CATCHES IS A MISSING CONTROL

The accessible-name requirement shipped before any test could fail without it:
every capture's edit routes are named, so dropping the requirement changed no
reading. The rule it exists for -- a member's own text linking to their own
editor must establish nothing -- had no markup in the suite. The mutation run
found that in 25 seconds; the remedy was a fixture, not a reasoned argument.

### 104.4 DECLARED DISPOSABLE

The lane's scratch probes (`anchor_census.py`, `edit_census.py`,
`landed_relation.py`, `outside_main.py`), the fixture builder (`build_fixture.py`,
one call of the harness's own `tracked_copy` over session 11's skeleton; its
output was byte-identical to the live lane's `tests/fixtures/live11/in_me_profile.html`
and was removed at the merge of master 7760a5f), the
keyed-token comparisons against LinkedIn path words, the mutation driver
(`mutate.py`), and the two scratch trees (the base export and the mutation
copy). Each answered one question once; the answers are in the record.

## 105. AN EMPTY READ IS REFUSED UNLESS THE PAGE SAID SO, AND A FIXTURE IS BUILT FROM A CLOSED ALPHABET (search-fix26, 2026-11-26)

**Registered 2026-11-26.** Full record: `_audit/2026-11-26-search-fix26.md`.
Numbered 105 by the brief, appended at the end; keep heading-number order.

### 105.1 THE DEFECT THE TWO INSTRUMENTS CLOSE

`linkedin_search_jobs` read `/jobs/search/` with the shipped harvest keyed on
`/jobs/view/` links and `allow_empty=True`, and checked nothing about the
landing. LinkedIn's AI job search draws no such link, so a redirect to it read
as an empty shortlist. Measured red, before the wiring: the AI page's markup
behind the classic address came back `{'count': 0, 'page_had': 0, ...}` with
no error.

    A ZERO IS AN ANSWER ONLY WHEN THE PAGE SAYS IT IS ONE. A READER THAT
    CANNOT SEE THE PAGE AND A PAGE WITH NOTHING ON IT RETURN THE SAME LIST.

### 105.2 THE ENTRIES

| path | shown failing by |
|---|---|
| `linkedin_server/job_search_route.py` (`render_evidence`, `zero_is_believable`, `empty_states_for`; the vocabularies `CLASSIC_EMPTY_STATES` and `AI_EMPTY_STATES`, both EMPTY because no capture shows either page with no results) | `tests/test_job_search_route.py::test_the_ai_page_behind_the_classic_address_refuses_instead_of_returning_empty` (red before the wiring: an empty shortlist, no error) and `::test_the_ai_page_fed_to_the_real_classic_harvest_refuses` (the same in a real Chromium, nothing faked but the navigation); the control `::test_a_declared_wording_would_be_believed` shows a planted wording believed and the shipped empty vocabulary not, on one page. Before wiring: 26 failed, 44 passed. |
| `scripts/_build_ai_job_search_skeleton.py` (`verify`, the positive closed-alphabet check over a built fixture: every output text and attribute value must be a declared form) | `tests/test_job_search_route.py::test_the_alphabet_check_refuses_a_planted_value`, five plants each refused (a name in a field, a name in a Dismiss label, a member-profile href, a non-synthetic posting id, an undeclared attribute); `::test_the_committed_fixture_passes_the_builders_alphabet` over `tests/fixtures/ai_search/jobs_search_ai.html`. |

### 105.3 DECLARED DISPOSABLE

Three scratch probes: `card_tree.py` (an AI card's structure as tags and text
classes), `anchor_check.py` (every structural anchor counted on the 25 raw
cards: 25 of 25 each) and `reader_on_raw.py` (the shipped reader's shapes on
the raw capture and on the fixture: identical). Each answered one question
once; the answers are in the record, sections 3 and 5.

## 106. A CAPTURE'S WORDS ARE WRITTEN ONLY WHERE THEIR KEYED SHAPES MATCH, AND A PLANT EDITS THE MARKUP ONLY (readers-jobs26, 2026-11-26)

Lane readers-jobs26 built its readers over session 11's skeletons, whose texts
are all `x` in their tracked copies. The record is
`_audit/2026-11-26-readers-jobs26.md`, section 11.

### 106.1 The word-skeleton builder

`scripts/_build_live11_word_skeletons.py` writes a LinkedIn word into a
tracked copy only where `value_shape(word, key)` equals the keyed shape at that
place, as a whole text or a whole attribute value, and REFUSES when a declared
word matches nowhere, or when the keyed skeleton's tracked copy is not the
committed one. Shown failing on the clicked_apply skeleton: a count the page
does not draw, and a measured word under another session's key, each refused
the build. Five fixtures are built by it, each a fixed point.

    A WORD NOBODY MEASURED IS NOT WRITTEN; A WORD THAT MATCHES NOWHERE STOPS THE BUILD.

### 106.2 The markup-only plant

`tests/live11_words.py::plant` replaces a string in a words fixture's MARKUP
-- never in its provenance comment, which lists the words -- and requires the
exact count it is told. Shown failing as written: its first form replaced the
first occurrences in the file, which were the comment's, and two controls of
the clicked_apply tests then passed the tool as an empty list.

### 106.3 The chain guards

In `tests/test_a_covered_row_names_the_artifact_that_covers_it.py`, each
COVERED-UNFIRED row this lane moved is bound to its tool calling its reader by
name (`J 52`, the four tab rows, `P M2`); the tab guard's control renames one
call on a copy and the set loses it.

### 106.4 Declared disposable

The lane's keyed-shape matcher, its raw-capture UI reader, its outline
printer and its census edit scripts, kept outside the repository; each
answered its questions once, and the answers are in the record.

## 107. A WORD THE SKELETON SHAPED IS PUT BACK ONLY WHERE ITS KEYED SHAPE PROVES IT, AND A HELPER THAT BUILDS RECORDS IS NAMED ONCE (readers-net26, 2026-11-26)

Lane readers-net26 built five readers on live session 11's captures; the record
is `_audit/2026-11-26-readers-net26.md`, section 7. Each entry below was shown
failing first (its section 7.1: fourteen mutations, fourteen RED).

### 107.1 The word restorer, held to the tracked copy token by token

`scripts/_build_live11_word_fixtures.py` writes a tracked copy with LinkedIn's
own words put back where, and only where, the session's KEYED skeleton proves
them by keyed shape (FIXED-UI-LABEL-MATCH): a closed list per page, no argument
that takes a word, ids converted before any word goes back, everything else
reduced by the harness's own `tracked_copy`. With no words it reproduces each
tracked copy byte for byte (3 of 3, on the box that holds the keys).
`tests/test_live11_word_fixtures.py` holds the three fixtures to their copies
token by token -- a token may differ only where the copy has `x` and the
fixture a word of its own page's list -- and is shown failing by giving the
received page another page's words. The builder's own test is shown failing by
the mutation that skips the id pass.

    A WORD THE SKELETON SHAPED IS NOT LOST: THE KEY THAT SHAPED IT CAN PROVE IT,
    ONE CLOSED WORD AT A TIME, AND NEVER A NAME.

### 107.2 The badge bracket's verdict

`linkedin_server/badge_bracket.py` judges two readings of the pending-invitation
badge around a `/mynetwork/` list: before unreadable opens nothing; after
unreadable or moved withholds the sent tab and the following list; on the
received tab a fall is its passive cost, returned. Pure; the label never leaves.
`tests/test_badge_bracket.py` is shown failing by three mutations (each tab's
rule flipped, the label kept) and drives the three tools over a browser that
loads nothing.

### 107.3 A name-based closure lends a builder to every function of that name

`tests/test_readers_emit_no_page_string.py` takes "which readers build people
records" from `tests/test_a_people_reader_reads_one_page.py`'s reference
closure, which follows NAMES. A new `_row` that built a person record (this
lane's first `unfollowed_list._row`) made `post_viewer_demographics`' own `_row`
look like a builder, and that reader's committed `clean` verdict measured
`not_driven` -- a regression in a module nobody touched, caught by the baseline's
shrink check. Not a defect in the guard so much as its edge, written down: a
helper that builds a record takes a name no other module uses.

    A CLOSURE THAT FOLLOWS NAMES JOINS EVERY FUNCTION THAT SHARES ONE. NAME A
    RECORD BUILDER ONCE IN THE PACKAGE, OR ANOTHER MODULE INHERITS ITS VERDICT.

### 107.4 Declared disposable

The lane's outline printer, label and slot probes, href-word probe, the two
structure probes of the kept raw pages, the reader prototypes, the census,
ledger and queue edit scripts, and the mutation runner; each answered one
question once, and the answers are in the record.

### 107.5 A defect in 103.4, the people gate, queued for the next live-lane owner

103.4 keeps a raw page only where it draws no member link other than his own,
and states its own blind spot: "It cannot see a person drawn without a profile
link". Session 11 met it: `/mypreferences/d/unfollowed` draws 44 members, each
a name in `[data-test-profile-card-name]` with NO profile link (measured on the
kept raw: 0 profile addresses, 0 member urns in the 44 rows), so the gate read
0 other members and the raw page, 44 third parties' names in it, was kept in
the live lane's gitignored state. The orchestrator deleted it and every copy
(UNFOLLOWED-RAW-DELETED, 2026-11-26); the tracked skeleton stays, every name
slot in it `x`. RULED the same day, PEOPLE-GATE-COUNTS-NAME-SLOTS: the gate's
next version counts a NAME SLOT -- a text node in a slot LinkedIn uses for a
member's name, with or without a link -- as well as a profile link, and keeps
no raw page that draws one. Not built here: the runner is the live lane's, in
its gitignored state, and the next owner takes it with this entry.

    A GATE THAT COUNTS LINKS COUNTS THE PEOPLE A PAGE LINKS, NOT THE PEOPLE IT
    DRAWS. A NAME WITHOUT A LINK IS STILL A NAME.

## 108. AN EMPTY SEARCH PAGE IS AN ERROR UNTIL ITS EMPTY STATE IS SEEN, AND A FOOTER IS ACCOUNTED FOR BY STRUCTURE (readers-msg26, 2026-11-26)

**Registered 2026-11-26.** Full record: `_audit/2026-11-26-readers-msg26.md`.
Numbered 107 because sibling wave-2 lanes' worktrees already hold 104 (twice)
and 105; renumber at the merge if another lane took it. Another lane did:
integration 4 numbered the wave's sections in merge order (104 selfprofile26,
105 search-fix26, 106 readers-jobs26, 107 readers-net26), so this one is 108.

### 108.1 A ZERO THE PAGE DID NOT SAY IS NOT A RESULT

No empty content search has been captured, so the content search's reader
knows no empty state. A page that draws no results screen, or a screen with no
card, RAISES rather than returning no posts -- the zero is not corroborated --
while cards drawn and none returnable is a reading whose denominators say why.
And every card's words are paired with its author by reading the author twice,
before the words and after, because each read re-resolves the card.

    A READER THAT KNOWS NO EMPTY STATE MAY NOT REPORT ONE.

### 108.2 A CONTROL THAT IS NOT THERE IS SHOWN BY ACCOUNTING FOR EVERY CONTROL THAT IS

The opened conversation's reply form draws seven buttons; a tracked copy keeps
only LinkedIn's furniture words, so two of them read `x`. They are accounted for
by STRUCTURE -- each is the one button in a wrapper that holds its own file input
-- never by a word, and the account leaves 0 unaccounted. That is what lets
`M M20`'s absence be a measurement: the instrument can see a meeting control
(a planted one is seen by both readings) and sees none among controls it can
name.

### 108.3 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_content_search.py`; `linkedin_server/content_search.py` | on the base tree `7760a5f` the file fails at collection (`ImportError: cannot import name 'content_search'`); with the module present and the tool unwired, the five tool tests fail; green 28 passed. Four mutations of the reader's checks, each red: no cut of the more control's text (2 tests), no check of the profiles outside the words box (1), a screen with no card returning `[]` (1), any heading accepted as a post's (2). `test_THIS_CONTROL_CAN_FAIL_the_base_capture_draws_no_results_screen` keeps the measured screen name load-bearing |
| `scripts/_build_content_search_skeleton.py` (the provenance of `tests/fixtures/live11/search_content_posts.html`) | refuses, writing nothing, unless the keyed skeleton's tracked copy is the committed `search_content.html`, and refuses any word whose keyed shape does not match; a fixed point on its own input (sha256 `11fb3aada6cc075e`, built twice) |
| `tests/test_the_opened_conversation_footer.py` | `test_THIS_CONTROL_CAN_FAIL_a_meeting_control_drawn_is_seen_by_both_readings` (a planted footer action: the shipped reader reports `video_meeting`, the structural account one unaccounted control of eight); `test_THIS_CONTROL_CAN_FAIL_a_button_without_a_file_input_is_not_an_attachment` (the rule, not the count, decides) |
| the shipped drive `content_search:read_content_results` in `tests/shipped_drives.py` | its premise broken in `FIXTURE_BREAKS` (the screen's name changed): the drive raises and the guard records it not driven, never clean |

### 108.4 DECLARED DISPOSABLE

The lane's scratch probes -- the keyed-shape word counter, the card mapper
(letter counts and matched words only), the census cell, ledger and queue
editors, the pin re-deriver -- and the exported base tree used for the
red-first runs. Each answered one question once; the answers are in the
record.

## 109. A CALLER IS COUNTED ONLY ONCE ITS NAME IS BOUND, A CEILING IS A COUNTER, AND A RAW PAGE IS JUDGED AS IT IS WRITTEN (infra26, 2026-11-26)

**Registered 2026-11-26.** Full record: `_audit/2026-11-26-infra26.md`.
Numbered 109, the next free number on base `3c656df`. Sibling wave-3 lanes
may take 109 too, so renumber at the merge.

### 109.1 The AST caller census

`scripts/caller_census.py` answers "who can reach this one function?" for
deletion rulings such as READ-CARDS-DELETION. It BINDS each reference to a
module before it counts it:

* COUNTED: a bare call or a value in the defining module, an attribute on any
  import spelling, `getattr`/`hasattr`/`setattr`/`delattr` with the literal
  name, and an import (relative spellings resolved).
* COUNTED, because a reference that cannot be bound is never dropped: an
  unbindable receiver, and an unreadable file.
* LISTED, NOT COUNTED: a same-named function in another module, and a string
  mention, which a reader classifies.

`tests/test_caller_census.py` shows it failing on 13 planted channels. It
also shows the sibling and the string listed and not counted, a clean
package passing, and an extra root read. Its deletion assertion was red on
`3c656df`.

    A GREP FINDS A NAME. A CENSUS FINDS A CALLER ONLY AFTER IT HAS BOUND THE
    NAME TO THE MODULE IT CAME FROM.

### 109.2 The per-call navigation ceiling

`linkedin_server/call_ceiling.py` (ruled NAVIGATION-CEILING-PER-TOOL-CALL):
a fastmcp middleware arms a per-call budget for every `tools/call`.
`LinkedInBrowser.goto` counts each load against it (`count_load`) after its
doors and before its rate slot, and it refuses the fourth load unmade,
naming the tool, the count, the ceiling and the page family.

* The one declared fan-out is the search's places, capped at
  `jobfilter.MAX_LOCATIONS`. Its single call site is pinned, and the pin is
  shown failing by a planted second caller in three spellings.
* Outside a tool call nothing is counted. The live runner loads many pages
  in one browser session, which is why the scope is the tool call and not
  the session.
* `tests/test_navigation_ceiling.py` drives a planted tool through a real
  fastmcp `Client`. On the tree before `goto` counted, its fourth load
  reached the page, and 7 of 12 tests failed.
* EVERY REGISTERED TOOL is then called through the middleware with a
  recording probe. A server without the middleware is the control: its tool
  is listed and never reached. A second `FastMCP` in the package is the
  registration path the census could not list, and it is caught
  structurally, with its own planted control.

    A CEILING NOTHING COUNTS IS A SENTENCE. COUNT IT WHERE EVERY LOAD
    PASSES, SCOPE IT TO WHAT THE RULING BOUNDS, AND NAME THE ONE EXCEPTION.

### 109.3 The synthetic-people guard: one parse, and a scoped mode

`tests/test_fixtures_hold_only_synthetic_people.py` now parses its corpus
once per process: 75 s became 14 s here, and the assertions are unchanged.
`--people-guard-scope=changed` reads only the fixtures changed since the
merge base. It skips the corpus-wide tests by name, and skips loudly over an
empty set. It falls back to the full sweep on anything it cannot classify,
including a change to the guard's own rules. CI passes no option, and a test
pins that. Shown failing by five selection mutants, each red, and by a staged
real-looking plant that both modes convicted on the real repository.

    A SCOPED GATE SAYS WHAT IT DID NOT READ, AND READS EVERYTHING WHEN IT
    CANNOT TELL WHAT A CHANGE TOUCHES.

### 109.4 PEOPLE-GATE v2

`scripts/people_gate.py` judges the HTML string a capture is about to write,
under the orchestrator's six rules of 2026-11-26 14:05. It keeps v1's
member-link count (103.4), now read off the string, and counts name slots
through the fixture guard's own reader. That closes 107.5's defect once the
runner takes the two-line change in the record (section 4.5). His identity
is held as digests, learned from his own navigation photo and entity, and
carried across pages by a cache tied to his slug. MEASURED on session 11's
five clean raws: judged alone, four server-driven pages withheld his own
avatar as somebody else's; taught by one page that carries his entity, all
five were kept. `tests/test_people_gate.py` rebuilds the two page shapes
that broke v1 from rawsweep26's names-free counts. v1's rule keeps both; v2
withholds both. 16 of 16 mutants are red, three of them only after the
first run left them green and a control was added for each.

    A GATE THAT CANNOT TELL HIS OWN FACE FROM A STRANGER'S WITHHOLDS BOTH.
    TEACH IT HIS IDENTITY ONCE, FROM THE PAGE THAT CARRIES IT, AND KEEP ONLY
    DIGESTS OF IT.

### 109.5 Declared disposable

The lane's scratch scripts are disposable. They are the navigation and
session runners over the pipeline repository's static census, the
own-identity and glued-token probes, the real-raw measurement, the item-3
demonstration, the two mutant runners and an ASCII rewriter. Each answered
one question once, and the answers are in the record.

## 110. AN EXCUSAL IS KEYED BY THE ADDRESS, AND A WORD IS WRITTEN ONLY WHERE ITS KEYED SHAPE MATCHED (build-jobs2, 2026-11-26)

Lane build-jobs2's record is `_audit/2026-11-26-build-jobs2.md`; its section 12
lists the same instruments with the rows they serve. Numbered 109 on the
lane's base and 110 at its merge of master `f4fa447`, where integration 5 had
given 109 to infra26.

### 110.1 AN EXCUSAL THAT FOLLOWS THE ACTION WOULD FOLLOW IT ANYWHERE

The settings writer's second admitted page lives at
`/jobs/application-settings/`, which carries `/jobs/application`, the first
commit's fence against applying. Excused on the spec as a whole, the word
would be excused at every address that spec's pattern ever admits. Keyed by
the address -- `WriteSpec.exempt_substrings_at`, compared by equality with the
url the grant rebuilds -- it is excused at one. The control registers a second
page under `/jobs/application/`, widens the pattern to admit it, and watches
the write door refuse it on that word; the same spec excusing the word
spec-wide admits it.

    AN EXCUSAL BELONGS TO AN ADDRESS, NOT TO AN ACTION.

### 110.2 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/_build_jobs2_word_skeletons.py` (the provenance of `tests/fixtures/live2/j18_words.html`, `tests/fixtures/live8/recommended_words.html`, `tests/fixtures/live11/jobs_alerts_manager_words.html` and `tests/fixtures/live11/company_life_words.html`) | refuses, writing nothing, when a declared word matches no keyed shape ("1 declared word(s) matched no keyed shape; refusing", a word the jobs home does not draw) and when a skeleton's tracked copy is not the committed one (session 8's skeleton declared against session 2's copy); a fixed point on all three fixtures |
| `WriteSpec.exempt_substrings_at` in `linkedin_server/writes.py`, with `tests/test_application_settings_write.py::test_THIS_CONTROL_CAN_FAIL_the_excusal_does_not_follow_a_second_address` | the second page under `/jobs/application/` refused on that word; the spec-wide excusal admitting it |
| `settings_writer.audiences()` keyed by the whole target, with `test_THIS_CONTROL_CAN_FAIL_the_same_control_admitted_twice_is_refused` | the same page and control admitted twice raises at import |
| the settings chain guard in `tests/test_a_covered_row_names_the_artifact_that_covers_it.py` (`J 74`, `J 76`, `P M7`, `P M8`) | `test_control_the_application_settings_chain_convicts_a_dropped_page`: the page removed, and one switch's rows dropped, each convicted |
| `tests/test_recent_searches_clear.py`, `tests/test_recommendations_feedback.py`, `tests/test_job_alerts_manager.py` | each file red first on the previous head (collection error, then the unwired tool's tests); each reader's `THIS_CONTROL_CAN_FAIL_...` test plants a doubt -- the words reduced, a second card or block, an extra button, an empty list -- and reads `unknown` or raises |
| `tests/test_company_life_tab.py` (`J 109`) | red first on `0786e0c`'s reader set, 15 of 18 failing (no `read_life_tab`, no `life` tab); its plants each move a verdict -- the words reduced (no section read), a member mentioned in the words (not the author), a second profile outside them (the item skipped), an item emptied (counted), every article's role removed (`posts` unread, never `[]`), no Life module (raises), the name's `dir` span removed (the item skipped, not named off the first span; with the `dir` anchor dropped from `company_tabs.LIFE_NAME`, two of its tests fail) -- and its own first plant measured the spotlight's second paragraph that a "the paragraph" reader would have taken. Its real-engine test failed first (no item read in a headless Chromium) and measured why: `set_content` re-parses the skeleton and splits a permalink that holds anchors into three copies; it now pins that failure mode (`not_one_permalink` for each item) beside a test that the double keeps the permalink whole |
| `read_life_tab_as_shipped` in `tests/shipped_drives.py`, every `x` text of `tests/fixtures/live11/company_life_words.html` answered as the plant | before it, the reader-leak guard recorded the reader `not_driven` ("reaches a people-record builder and built no record"); with it, `returns_records` (eight records, the plant inside them); its fixture break -- the trending module's name changed -- makes the drive raise, as `FIXTURE_BREAKS` requires |

### 110.3 A FINDING, NOT AN INSTRUMENT

`python -m tests.test_readers_emit_no_page_string --write-baseline`, run
outside pytest, drives four `server` helpers into "timed out after 5.0s"
where the committed baseline reads "navigates (page.goto)": the ruled 20 s
pacing default runs on the real clock there. With `LINKEDIN_MIN_INTERVAL_S=0`
the writer moves nothing it should not. Recorded, not fixed here.

### 110.4 DECLARED DISPOSABLE

The lane's scratch tools in the main checkout's gitignored state: the
keyed-shape word and context probes, the census cell, ledger and queue
editors, the pin re-deriver, the surface measurer and the edit scripts. Each
answered one question once; the answers are in the record.

## 111. A ROW IS AIMED BY ITS OWN LINKS, COMPARED IN THE PAGE, AND A PRESS THAT DRAWS WHAT NOBODY HAS SEEN IS ANSWERED WITH NOTHING (build-net2, 2026-11-26)

Lane build-net2 built network writes behind the grant on live session 11's
captures; the record is `_audit/2026-11-26-build-net2.md`. Numbered 110 at
this lane's merge of master `f4fa447`, where lane infra26 had taken 109 (the
branch numbered it 109 until then), and renumbered 111 at integration 6,
where lane build-jobs2, merged first, had taken 110. Each entry
below was shown failing first (the record's section on instruments has the
runs).

### 111.1 The invitation row aim and its verdicts

`linkedin_server/invitation_acts.py` aims the control of ONE pending
invitation on his invitation manager by the row's own member links: the
control wearing LinkedIn's whole word whose nearest `role=listitem` is an
invitation of its tab's measured shape, linking the member he named and no
other -- XPath built from constants and a checked segment, evaluated by the
browser, a COUNT back. `tests/test_invitation_acts.py` holds it over the real
captures with synthetic members planted into the rows' own links, and is shown
failing by the lane's mutations: the no-other-member predicate removed, any
button count accepted, the `wants to connect` line not required, two rows of
one member accepted, the tab strip not checked, any drop read as an answer,
an unsafe segment let through, a dialog reported as nothing opened.

    A ROW IS NAMED BY THE LINK HE GAVE, NOT BY ITS PLACE OR ITS NAME, AND
    TWO ROWS OF ONE MEMBER ARE A REFUSAL, NOT A CHOICE.

### 111.2 The press that is answered with nothing

After each one press, `invitation_acts.read_after_press` counts what the
press drew -- dialogs, their buttons by a closed list of LinkedIn's words,
whether the address moved -- and decides nothing; a fresh render decides,
`group_leave`'s one-row-fewer rule. A dialog is never answered: shown by the
derived world whose Withdraw draws LinkedIn's documented pop-up, where the
page's own counters read one press of the control and none in the dialog, and
the row is still pending.

    A STEP NOBODY HAS SEEN IS COUNTED, NEVER ANSWERED; ITS COUNT IS ITS CAPTURE.

### 111.3 The entries

| path | shown failing by |
|---|---|
| `linkedin_server/invitation_acts.py`, `tests/test_invitation_acts.py` | on the base tree `3c656df` the file fails at collection (no module `invitation_acts`); green 16 passed. Eight mutations, each weakening one check and restoring the file byte for byte: seven RED at once -- the no-other-member predicate, any button count, the `wants to connect` line, two rows of one member, any drop read as an answer, an unsafe segment, a dialog read as nothing -- and ONE GREEN, the tab strip's check: on the two captures the rows' shapes alone kept the tabs apart. A world was added (the received page with its strip's Sent link current, its rows still drawn) and the same mutation is RED |
| `tests/shipped_drives.py` drives `invitation_acts:read_rows`, `read_state`, `read_after_press` | each premise broken in `FIXTURE_BREAKS` (LinkedIn's word in the fixture changed): the drive raises and the guard records it not driven, never clean |
| `linkedin_server/feed_curation.py`, `tests/test_mark_not_interested.py` | on the base tree `3c656df` the file fails at collection (no module `feed_curation`); green 10 passed. Eight mutations, each weakening one check and restoring the file byte for byte, all eight RED and each a FAILED, never an error: the owned-portal relation dropped, the owned-menu count not required, any number of visible items passed, two triggers read as one, an open menu read as the closed item, no undo read as not done, the undo never read, and `perform` pressing the item by its word with the gate ignored |
| `scripts/_build_live11_net2_word_skeletons.py`, `tests/test_live11_net2_word_fixtures.py` | the fixture held to its tracked copy token by token; the restorer's list losing `Not interested` is RED (a ninth mutation), and the file's own can-fail test takes `Not interested` off the word list and finds the difference nothing explains |
| `linkedin_server/search_typeahead.py`, `tests/test_search_typeahead.py` | on the base tree `3c656df` the file fails at collection (no module `search_typeahead`); green 16 passed. Ten mutations, 10 RED, each a FAILED: two matching inputs read as one; the role=search scope dropped from the target; an open box pressed anyway; a group whose links are not all searches passes; a group under its own heading passes; the parser falls back to a link's own path (reads the people); a step outside the table is pressed as a key; a box that stays open read as closed; a click that opened nothing is Escaped; the restorer's list loses 'search-results' |

### 111.4 DECLARED DISPOSABLE

The lane's scratch probes -- the keyed-shape word counter, the trigger-label
shape probe, the id-shaped attribute census, the search-box shape census, the
selector checker, the census cell editor, the mutation runner -- and, for
`N 154`, `N 95` and the CI run, the search input's attribute-name probe,
the navigation-taint probes and the batch and step runners. Each answered
one question once; the answers are in the record.

### 111.5 The menu a pressed trigger owns, by id

`linkedin_server/feed_curation.py` presses an item's control menu by
LinkedIn's fixed trigger prefix and then the menu's `Not interested` ONLY
inside the portal whose id the pressed trigger's own anchor names in
`aria-owns` -- the relation session 11's permalink draws, never a position.
Its verification is IN PLACE, because the undo LinkedIn draws is drawn once:
an `Undo` (DERIVED) is hidden, the menu still open with its item unpressed is
not done, anything else unknown -- never "not done".
`tests/test_mark_not_interested.py` holds it over the real captures (the
closed permalink and the open one with its menu words put back), with the
trigger's label planted after LinkedIn's measured prefix, and is shown failing
by eight mutations, every one RED (the entries table, 111.3).

    A MENU IS AN ITEM'S ONLY WHERE THE PRESSED CONTROL NAMES IT; AN UNDO
    DRAWN ONCE IS READ WHERE IT IS DRAWN, AND NOT SEEING IT IS NOT A NO.

### 111.6 The second word restorer

`scripts/_build_live11_net2_word_skeletons.py` puts LinkedIn's menu words back
into the permalink's tracked copy through readers-jobs26's own
`_build_live11_word_skeletons.build` (imported: a word only at its keyed
shape, a declared word matching nowhere refused), naming the keyed skeleton
and the committed copy apart because their file names differ, and refusing
unless the skeleton's tracked copy IS the committed one.
`tests/test_live11_net2_word_fixtures.py` holds the fixture to its copy token
by token and is shown failing by taking `Not interested` off its word list, RED.

### 111.7 The search box's typeahead, disclosed and closed

`linkedin_server/search_typeahead.py` presses ONE control on SEARCH-BOX-TYPEAHEAD-DISCLOSURE:
the one `[role=search] input[aria-autocomplete]` on the feed, refused unless
it matches exactly once (the count named), opened with one click, read for the
recent-searches group of the listbox it owns -- located by its own structure,
a group with no heading of its own whose every option holds one search link --
and closed with one Escape, the closure verified. A click that opens nothing
is not Escaped; nothing is typed, because the one drain point takes a step
from a two-entry table and refuses any other. `tests/test_search_typeahead.py`
holds it over session 11's open capture with its address word put back by
keyed shape, synthetic keywords and a NEEDLE planted in the people group, and
a world that answers presses as LinkedIn's box does; it is shown failing by
ten mutations, every one RED (the entries table, 111.3).

    A PRESS THAT OPENS A LIST IS ANSWERED BY ONE GROUP OF IT, FOUND BY ITS
    SHAPE; THE REST OF THE LIST NEVER CROSSES, AND ITS CLOSING IS SHOWN.

## 112. A MENU IS READ BY A PRESS THAT PRESSES NOTHING INSIDE IT, AND A CONFIRMED PRESS RE-READS ITS WORD (build-msg2, 2026-11-26)

**Registered 2026-11-26.** Full record: `_audit/2026-11-26-build-msg2.md`.
Numbered 110 at this lane's merge of master f4fa447, where integration 5
had given 109 to infra26 (this lane's branch carried it as 109 until then),
and renumbered 112 at integration 6, where lanes build-jobs2 and build-net2,
merged first, had taken 110 and 111.

### 112.1 A STATE THAT EXISTS ONLY WHILE A MENU IS OPEN IS READ BY OPENING IT AND NOTHING ELSE

A conversation's options menu draws its items only while open, so its state
cannot be read without a press. The preview press opens the ONE menu the active
marker binds to the conversation he named, counts its words inside the page from
a closed vocabulary, presses nothing inside it, closes it on Escape and reads it
closed -- and a menu left open is no reading at all. Its two calls are declared
mutations; the acts press through the write's one click site.

    A PRESS THAT READS MAY OPEN AND CLOSE; IT MAY NOT CHOOSE.

### 112.2 THE CONFIRMED PRESS RE-READS THE WORD, AND "IT DID NOT HAPPEN" IS ITS OWN ANSWER

The word is re-read in the menu the confirmed press opened, and the item is
pressed only when its word is drawn exactly once and its inverse not at all;
otherwise the menu is closed by its own trigger. A refused item answers
`not_changed_by_this_call`, never the destination state the menu may already
read, so an act that was already done is never reported as done by this call.

### 112.3 A VIEW SWITCH IS PROVEN BY THE READING IT CAME BACK TO, NOT BY THE PRESS THAT TOOK IT BACK

The Archived folder is reached by one folder switch on the composer's list, and
the switch is reported `restored` only when the pill wears the folder it wore
before, closed, on the same address, AND the list read after equals the list
read before -- counts, unread positions and receipt evidence. A pill that reads
right over a list that does not is NOT a restore; a choice that switches
nothing is NOT an empty folder.

    THE PROOF OF A RESTORE IS A SECOND READING THAT EQUALS THE FIRST.

### 112.4 ZERO ONLY WHERE THE PAGE DRAWS ZERO, AND "NO DRAFT" IS A SECOND LOAD

The scheduled posts list answers zero only on its drawn empty headline; a list
without it is `unknown`, because a populated list was never captured. No draft
surface is reachable, so "no draft" is three readings: the composer empty
before the first press, closed with nothing drawn after, and empty again on a
second load. Anything drawn after a close stops every further press.

    A COUNT NOBODY HAS SEEN DRAWN IS UNKNOWN, NOT ZERO.

### 112.5 A COMPOSER IS TOLD APART BY WHAT IT LACKS, AND ITS AUDIENCE BY ITS OWN TRIGGER

Two composers share one modal and one editor. The group's is told from the
feed's by the control it does NOT draw -- Schedule post -- because the class
proposed as a positive marker is drawn on both; and who would see a group
post is read off the trigger's own words, matched exactly, so a trigger
saying anything else is never pressed. His words go in only after the
opened gate, and Post only after a second gate reads exactly those words.
Each gate reads after a bounded wait that decides nothing, and the waits
are shown to matter the only way a wait can be: with the bound at zero,
the same late-drawing worlds are refused.

    WHEN NO MARK IS UNIQUE, THE ABSENCE OF THE OTHER'S MARK IS THE MARK.

### 112.6 A CALL COUNTS FOR THE FUNCTION IT REACHES, NEVER FOR ITS NAME

The pinned inventory of unwired readers matched BARE names, so a reader no
module called read as wired whenever another module's same-named function
was called, and a reader imported under an alias read as unwired. Measured
both ways and fixed by the orchestrator's READER-INVENTORY-BY-QUALIFIED-NAME:
every import is resolved, and a call counts for `module.function`. The
first run of the qualified match found one reader the bare match had
hidden, behind a callback PARAMETER of the same name.

    A NAME IS NOT AN ADDRESS: RESOLVE THE IMPORT BEFORE YOU COUNT THE CALL.

### 112.7 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_conversation_menu.py`; `linkedin_server/conversation_menu.py`; `tests/conversation_menu_worlds.py` | on the base tree `3c656df` the file fails at collection (`ImportError: cannot import name 'conversation_menu'`); with the module present and `writes` unwired, 11 failed and 8 passed (`'set_conversation_muted' is not a sanctioned write`); green 19 passed. Inside the file: the act's inverse word removed makes the gate proceed on a menu reading the conversation already muted; no active row is refused with zero presses on the page's own counter; Escape not closing the menu makes every verdict unknown; a menu already muted at click time is closed by its trigger with no item pressed and `performed` false; the unread mark's verification is read back with no load after the press |
| `tests/test_messaging_folders.py`; `linkedin_server/messaging_folders.py`; `tests/messaging_folder_worlds.py` | on the base tree the file fails at collection (`ImportError: cannot import name 'messaging_folders'`); with the module present and unwired, 2 failed and 14 passed, and `tests/test_readonly.py` fired on the undeclared click; green 16 passed. Inside the file: the Archived choice reduced makes the pill open and close with nothing chosen; a choice the page ignores reads as not switched, never as an empty folder; a page that keeps Archived reads not restored, loudest; a list that comes back with one row a placeholder reads not restored though the pill reads right; an address that moves on the choice reads not restored; another address, two pills or a dropdown already open are refused with zero presses on the page's own counter |
| `tests/test_scheduled_posts.py`; `linkedin_server/scheduled_posts.py`; `tests/scheduled_posts_worlds.py` | on the base tree the file fails at collection (`ImportError: cannot import name 'scheduled_posts'`); its first run failed 10, seven on a real defect the capture test caught (an exact-text match on a button whose word sits in a child span matched nothing); unwired, 3 failed and 10 passed; green 13 passed. Inside the file: the empty headline taken away reads unknown, not zero; a composer opening with text stops with zero presses; a dialog or a toast after the close reads not closed and not ok; a schedule dialog that never opens reads no list and still closes |
| `tests/test_group_composer.py`; `linkedin_server/group_composer.py`; `tests/group_composer_worlds.py` | on the base tree the file fails at collection (`ImportError: cannot import name 'group_composer'`); with the module present and `writes` unwired, 11 failed and 1 passed (the capture test); green 16 passed. Inside the file: a composer drawing Schedule post, one holding a draft and one that never opens are each refused after the trigger with zero words typed and Post never pressed; a Post that never turns on and words changed as they land each leave Post unpressed; the FEED's own composer, real markup, is refused by the group's gate; a wrong landing at the act presses nothing; a group named by its name is refused without the name in the refusal; a composer or a Post arriving late is waited for, and with the bound at zero the same worlds are refused |
| `tests/test_readers_outside_dom_are_a_pinned_inventory.py`, its detector by qualified name (round 2) | on the bare-name detector, 2 of 12 failed: a planted unwired `read_state` read as wired beside a caller of `conversation_menu.read_state`, and a reader imported as `from ._planted import read_planted_surface as reader` read as unwired; green 12 passed. Its first run found `analytics_hub.read_card`, hidden by a callback parameter named `read_card`, now pinned with its reason |
| `scripts/_build_msg2_word_skeletons.py` (the provenance of the five `tests/fixtures/live11/*_words.html` composer skeletons) | refuses, writing nothing, unless each keyed skeleton's tracked copy is the committed capture, and refuses any declared word that matches no keyed shape; a fixed point (`--check`: all five match on a second run) |

### 112.8 DECLARED DISPOSABLE

The lane's scratch probes -- the menu and list counters, the keyed-word matcher
(matched candidate words and counts only), the census editors -- and the
exported base tree used for the red-first runs -- and the one-off rename and
list re-sort scripts the CI fix of section 2.6 of the record ran.

## 113. A LIVE LOAD IS RECORDED IN HIS ACCOUNT'S ONE LEDGER BEFORE IT IS MADE, AND THE PEOPLE GATE JUDGES THE STRING IT WRITES (live-s12, 2026-11-26)

The live lane's session-12 runner (`runner_s12.py`, kept in the main
checkout's gitignored `_state/live-runner/s12/`, beside its offline checks).
Each instrument below was SHOWN FAILING offline before it was trusted --
against session 11's runner, which lacks it, or against a mutant of the
runner that disables only that guard -- and the record says where the
session held it live. The record is `_audit/2026-11-26-live-session-12.md`,
sections 2 and "Live session 12, the run". Numbered 110 on the lane's branch;
renumbered 113 at integration 6, where lanes build-jobs2, build-net2 and
build-msg2, merged first, had taken 110 to 112.

### 113.1 The account meter around `BROWSER.goto` (BUDGET-ONE-ACCOUNT-40)

A wrapper OUTSIDE the harness's own counter, so a shipped tool's loads pass
it too: the session's refusals first (the ceiling, five searches, 20 s); then,
under the job pipeline's pinned store's lock, `budget.call_refusal(events,
"live_census", None, 1, now)`; on None, ONE of the ledger's LinkedIn call records is appended
and only then is the load made. A spacing refusal waits the seconds it names,
once; every other refusal stops the phase and never waits; no pin, a pin or
store that cannot be read, or an unreadable line, refuses. SHOWN FAILING: eight
checks red on session 11's runner (`gate_checks_s12.py`). HELD LIVE: 39 loads,
39 records, the two ledgers agreeing; the closest two loads 22.3 s apart; the
shipped re-proof tool's own two loads recorded through the same wrapper.

    A BUDGET SHARED BY TWO DRIVERS IS KEPT IN ONE LEDGER, AND A LOAD IS
    WRITTEN THERE BEFORE IT HAPPENS, NOT AFTER.

### 113.2 PEOPLE-GATE v2, wired into the runner's `load()`

Every page judged right after `page.content()`; the skeleton written first;
the raw written only when the line asks for it, v1's live count reads 0, the
verdict keeps it, and `verdict.covers(html)` proves the string judged is the
string written. SHOWN FAILING: R1-R5 and N1 each planted alone on a page of
his own, the untaught cache, and both R6 checks, red on session 11's runner.
HELD LIVE: 37 pages judged, 0 raws kept -- the session proved no slug of his
(the re-proof refused), so the gate learned no identity and withheld every raw
it was asked for: fail closed, as designed.

### 113.3 The hand count in both ledgers

A press that loads a document is counted by hand in the session ledger AND
the pinned store, and the phase stops. SHOWN FAILING on a link press against
a fake store. Not exercised live: no press loaded a document.

### 113.4 One click site, no typing site, one goto site

Counted on the runner's syntax tree: (1, 0, 1). SHOWN FAILING: session 11's
runner counts (1, 1, 1), its typing site among them.

### 113.5 His Open-to-Work editor, pressed only as its ruling allows

`otw_checks_s12.py`: the real `otw_capture` on synthetic profiles whose every
selectable control records a click; six mutants each disable ONE guard (a
reader that presses, a close that does not verify, a round trip that compares
nothing, no save-drawn-pressed check, no commit-sign check, an aim that takes
the page's first Edit), and each turns its own check red by assertion; the real
runner passes 10 of 10, including `--attended` refused before any browser
contact. Not exercised live: the re-proof's block kept the editor unpressed.

**Disposable** (the lane's scratch folder): `aim_probe.py`,
`aim_probe_keyed.py`, `e5_preread.py`, the newsletter and organisation-heading
readers, and the history classifier behind E1's diagnosis. None was shown
failing on a planted defect.

## 114. A KEY THAT CARRIES DATA IS READ BY ITS GRAMMAR'S SHAPE, AND ONLY WHERE THE LIVE COUNT AGREES (jobs7, 2026-11-27)

Lane jobs7 read live session 12's KEYED skeletons offline -- the session kept no raw page -- and
built tracked word skeletons from them, then the AI job search's own route, `J 31`'s AI arm and the
pre-load refusal on the retired classic route over those skeletons. Each instrument below was SHOWN
FAILING on a planted defect before it was trusted. The record is `_audit/2026-11-27-jobs7.md`,
sections 2, 3, 5 and 11.

### 114.1 `scripts/_build_jobs7_word_skeletons.py`: words by keyed shape, keys by grammar, two channels

The shipped word-skeleton method (`_build_live11_word_skeletons.build`, a closed word written only
where `value_shape(word, key)` matched) plus one declared class: a `componentkey` whose value
carries data -- a posting id, his query words -- is written by its GRAMMAR's shape class (a card
key is 19 letters, D digits and length 23 + D; the alert key the switch's nearest keyed pair with 9
digits), only as a nested pair, and only when the number of outer cards EQUALS the session's own
live reading (`evidence.ai_cards`, taken on the raw page by the shipped regex). SHOWN FAILING, four
plants, each refused with its own reason while the unplanted build passes: the live count off by
one ("the two channels disagree"), a declared word the page never drew ("matched no keyed shape"),
a third copy of a card key ("appears 3 time(s), where a nested pair is required"), a second switch
("2 input switch(es) on the page").

    A VALUE THAT CARRIES DATA CANNOT BE MATCHED, ONLY ITS SHAPE; SO THE SHAPE IS
    WRITTEN BACK ONLY WHERE A SECOND CHANNEL COUNTS THE SAME THINGS.

### 114.2 The words fixture differs from its capture only by what was declared

`tests/test_the_ai_search_is_the_search_route.py::test_each_words_fixture_differs_from_its_capture_only_by_declared_words_and_keys`
(every fixture the builder writes, by `test_every_built_fixture_is_on_disk_and_proved_here`):
line for line against the committed tracked copy, every differing text a declared word, every
differing attribute value a declared word or a synthetic key, every differing address segment a
declared path word. SHOWN FAILING, three plants into a copy, each failing while the committed
fixture passes: an undeclared name in a title slot, an undeclared component key, an undeclared slug
in a product's address.

    A FIXTURE BUILT FROM A CAPTURE CARRIES ITS PROVENANCE AS A TEST, OR IT IS
    SYNTHETIC MARKUP WITH A CAPTURE'S NAME.

### 114.3 Loads and searches counted where the real browser counts them

The `_counted` harness in the same file: loads through `call_ceiling.count_load` inside an armed
`call_ceiling.per_call` budget, as the real `BROWSER.goto` counts them, and searches by the live
harness's own D1 counter, `_probe_live_lane_session_2.searches_spent`. SHOWN FAILING: on the code
before REFUSE-BEFORE-LOAD-ON-A-RETIRED-ROUTE, 12 of 12 refused arguments counted 1 load and 1
search before refusing (red); the keyword control counts 1 and 1 on both codes, so the zeros are
readings, not a counter that cannot count.

    A REFUSAL'S COST IS MEASURED BY THE COUNTERS THE BUDGET USES, AND A ZERO NEEDS
    A CONTROL THAT COUNTS ONE.

### 114.4 An admission's press condition, measured on the shipped gate

`tests/test_the_learning_saved_list_presses_nothing.py`: READ-PAST-AN-ACT-SUBSTRING's condition
"the press gate still refusing every control" for an admitted page, measured on the shipped gate
rather than argued. The test checks four things: the write guard's forbidden substrings (none in
the address); the press gate's composer markers (none); `press.sensitivity_basis` (None for every
spelling and shape); and `press.evaluate` (each sanctioned shape refused `no_sensitivity_basis`).
SHOWN FAILING: a planted `/learning/` basis, matched by containment the way `/feed/` reached
`/feed/hashtag/` (lane msg7's finding), makes the probe answer and lifts the refusal.

    A CONDITION AN ADMISSION RESTS ON IS A TEST OF THE SHIPPED GATE, WITH THE
    CONTAINMENT THAT ONCE BROKE IT PLANTED AS ITS CONTROL.

### 114.5 A data table is chosen by what it says it counts, never by its column words

`tests/test_the_insights_tables_are_read_by_their_summary.py` runs over session 11's load 19 and
session 12's load 20. LinkedIn heads its headcount table and its job-openings table with the same
words, so the reader picks each table by its `summary` alone (`company_tabs.FUNCTION_TABLES`).

SHOWN FAILING on the shipped reader, which picked by header words: **9 failed of 9**.

* On session 11 it returned the openings as employee counts.
* On load 20 it read no row.
* On the control page, which draws neither summary, it still read rows by their header words.

On the fix: 9 passed. The control returns both fields empty, each with its closed reason, and a
summary drawn twice is read from neither copy. The finding that the test now holds was itself
measured by keyed shape. The summary and the module heading named the table; and for each of the
10 functions in both tables, the openings count had one or two fewer digits than the headcount.

    TWO TABLES WITH ONE SET OF COLUMN WORDS ARE TOLD APART ONLY BY THEIR OWN
    LABEL; A READER KEYED ON THE COLUMNS READS WHICHEVER IT MEETS.

### 114.6 DECLARED DISPOSABLE

* **The scratch probes** that measured session 12's keyed skeletons: `kprobe.py`, `kstruct.py`,
  `khref.py`, `kchip.py`, `klearn.py`, `kprod.py`, `kdiff.py`, `kelem.py`, `kinsight.py`,
  `kheads.py`, `krows.py`. Each ran with a provenance check (`tracked_copy` equal to the committed
  copy) and a random-key negative control, which matched 0 of every candidate list it was given.
  They live in gitignored scratch and answered one question each.
* **The census, queue, side-table and pin editors**: `census_move.py`, `census_split.py`,
  `tsv_rows.py`, `tsv_drop.py`, `queue_edit.py`, `queue_add.py`, `nextstep_edit.py`,
  `set_pins.py`, `ledger5.py`, `allowcount5.py`. Each asserted its own edit and answered one
  question.
* **`keep_new_entries.py`**: it keeps the committed reader inventory byte-for-byte and adds only
  readers the fresh measure found absent from it. It answered this lane's one question: on this
  box, the writer re-measures four navigating readers as timed out.
* **The batch runners and the plant scripts.**

## 115. A FILTER THE PANEL DRAWS IS SENT AS THE ADDRESS LINKEDIN WRITES, AND A MATCH CARD IS FOUND BY LINKEDIN'S OWN WORDS (net7, 2026-11-27)

Lane net7's instruments, wave 7 (`_audit/2026-11-27-net7.md`, sections 2, 3,
5, 7 and 10). Each entered only after it was SHOWN FAILING; the offline probes
that read session 12's keyed skeletons are declared disposable (115.6).

### 115.1 The live-12 word fixtures (`scripts/_build_live12_net7_word_skeletons.py`)

Six fixtures from session 12's KEYED skeletons -- the two open people panels,
the Premium matches page, the received tab's pills and his connections page --
LinkedIn's words put back only where the keyed shape proves them, through the
base builder's `build()` (imported): a declared word that matches nowhere
refuses, and the base copy must equal the committed capture or the build
refuses. SHOWN FAILING: `tests/test_live12_net7_word_fixtures.py`, each
fixture with its control word off the list leaves a difference nothing
explains (6 of 6).

    A WORD IS WRITTEN ONLY WHERE ITS KEYED SHAPE MATCHED, AND THE INPUT IS
    SHOWN TO BE THE CAPTURE THE REPOSITORY HOLDS.

### 115.2 Four facets on the people search (`people_search.FACETS`, `ACTIVELY_HIRING_KEY`)

`followerOf`, `schoolFilter`, `industry` and the `activelyHiring` switch, each
after every older facet so no earlier address changes; `landing_verdict` reads
a JSON string as its text. SHOWN FAILING: `tests/test_net7_people_search_facets.py`
on the unchanged code, 17 failed and 5 passed (the premises); five facet
mutations, each RED (115.5).

    A FILTER BEHIND A PRESS NO TOOL MAY MAKE IS SENT AS THE ADDRESS LINKEDIN
    WRITES FOR IT, AND ITS LANDING SAYS WHAT LINKEDIN KEPT.

### 115.3 The Premium matches reader (`premium_matches.read_matches`)

A card is a job link whose line opens `Hiring for` -- matched in the page --
and its nearest block holding a member link; every card pinned to a handle
before any text, its link read again after. SHOWN FAILING: the tracked copy,
LinkedIn's words reduced to `x`, finds no card and raises
(`tests/test_premium_matches.py`); six reader mutations, each RED (115.5).

    A CARD IS FOUND BY LINKEDIN'S OWN WORDS, NEVER BY ITS PLACE AMONG CARDS.

### 115.4 The near misses of two admissions (`tests/test_net7_admissions.py`)

`/mynetwork/discovery-see-all/` and `/mynetwork/invitation-manager/received/`,
each one anchored line; each held by its address admitted, every near miss --
a query, a sub-path, a longer word, a sibling page, a traversal, plain http --
refused, and its exemption exactly the substrings it trips. SHOWN FAILING:
before each line, 3 failed and 9 passed, then 4 failed and 7 passed.

    AN ADMISSION IS SHOWN ANCHORED BY WHAT IT STILL REFUSES.

### 115.5 The mutation pass (disposable runner)

Eleven mutations, each weakening one check of 115.2 or 115.3, each run against
the test that should catch it: 11 of 11 RED as FAILED tests (none an error),
both files restored byte for byte. The table is the record's section 7.

### 115.6 Declared disposable

The keyed-shape probes in the lane's gitignored scratch -- the word counter and
outline printer, the three pill brute-forcers, the at-line tester, the
href-form and href-word readers, the N 24 measurement -- and the census,
queue, ledger, pin and tool-table edit scripts and the mutation runner. Each
read the live lane's preserved keyed skeletons or this worktree and printed
counts or closed words only. Added in the fix round: the merged-tree
refused-address probe (the record's section 10.5), which wraps the shipped gate
and never edits it, and the curation-receipt mutation runner (115.7).

### 115.7 The curation receipt reads a change (`feed_curation.verification_verdict`)

FEED-CURATION-RECEIPT-NEEDS-A-CHANGE, the shape of lane msg7's fix to the save
receipt (its section 116). The receipt of `linkedin_mark_not_interested` (census `N 154`)
takes the gate's reading, made just before the `Not interested` press, as its
baseline. Hidden only when the page's main draws more undo controls than the
gate counted there, a new undo beside the item; the menu still open with
nothing changed is not landed; a refused gate is not pressed; anything else is
unverified. Each sentence opens with its closed word (`feed_curation.OUTCOMES`).
SHOWN FAILING: `tests/test_mark_not_interested.py`, its new tests on the
lane's certified module, 7 failed and 10 passed. Six failed on the defect
itself: an undo already on the page read hidden, beside the item or outside
the main, and so did the menu left open beside one, a new undo outside the
main, and a refused gate beside one, which read performed: true with only the
trigger pressed. One failed on the new API, and both controls passed. Green:
17 passed. Eight mutations, each killed by FAILED tests, none by an error (the
record's section 13.3).

    A RECEIPT READS A CHANGE THE PRESS MADE, NEVER A PRESENCE THE PAGE
    ALREADY HAD.

## 116. A READ IS CHOSEN BY THE DESIGN THE PAGE DRAWS, AND A SECOND PRESS IS ONE THE OWNED MENU NAMES EXACTLY (msg7, 2026-11-27)

Lane msg7's instruments, wave 7, built offline on live session 12's captures.
Each was SHOWN FAILING before it was trusted, in one of two ways: on this
lane's tree with the change withheld, or by a mutation the lane then reverted.
The record is `_audit/2026-11-27-msg7.md`, sections 3.3, 3.4 and 7.4. The
number is the wave's assignment (sections 114 to 119, one per lane).

### 116.1 `tests/test_msg7_admissions.py` -- one anchored line per address, every sibling still refused

Lane admit26's harness, applied unchanged to `/my-items/saved-posts/`
(ADMIT-NOW-LANDING-IN-SESSION-14). It checks:
* the address is admitted through the shipped gate;
* exactly one anchored line carries it, with no wildcard;
* it trips no forbidden substring and needs no exemption;
* twelve siblings are each refused on the gate that names them;
* the proven rollback;
* the blast radius, measured on concrete urls before and after.

SHOWN FAILING: 4 of 8 red on the tree without the line (the admission, its
one line, the rollback and the blast radius). With the line, 8 passed.

### 116.2 `tests/test_notification_cards.py` -- the server-driven page read where its screen is drawn, the old design kept as the control

`linkedin_server/notification_cards.py` is held over session 12's tracked
`/notifications/`, and session 5's old-design page is the control. The
control's harvest reads 9 of 9 throughout; its envelope test was red at the
unwired step, for want of `page_design`. Both run in a local engine with
every request aborted.
What it holds:
* ten cards, each with its time from beside its one `aria-expanded` trigger;
* `unread` None, never False;
* ten rows through `linkedin_notifications` itself;
* seven job-alert rows publishing ONE link (`M C97`'s key);
* a link labelled from outside itself is no card;
* the old selectors alone read nothing on the server-driven page;
* the side_effect sentence says what each design reports: no per-row unread
  flag on the server-driven design.

SHOWN FAILING:
* an ImportError without the module;
* 4 of 10 red with the certified module and the server unwired, on the
  tool's own "nothing readable found" over session 12's page and the
  control's missing `page_design` (the first draft ran 5, its own time
  defect the fifth);
* the side_effect test red on 5beac57's server, which claimed a per-row
  unread flag the server-driven rows do not carry;
* two mutations of the module, each red on the test named for it: the label
  looked up page-wide, and unread reported False.

    A READER CHOOSES ITS DESIGN BY WHAT THE PAGE DRAWS, NEVER BY ASSUMING
    WHICH ONE IT IS, AND THE OLD DESIGN STAYS ITS CONTROL.

### 116.3 `tests/test_save_post.py` -- the second press is one the owned menu names exactly

`save_post` (census `M C36`) is held over session 11's permalink capture and
its menu words, and its readers are shown on session 12's member and Page
permalink menus. What it holds:
* the preview mints only on the permalink of the urn named;
* the controls: writes off, another item, and a second use;
* two presses, and an in-place reading decides;
* a press that leaves nothing reads unknown, never "not saved";
* an unowned menu is never pressed;
* an item already saved (`Unsave` in `Save`'s place) is pressed no further
  than its trigger;
* a saved reading is a CHANGE this press made (SAVE-RECEIPT-NEEDS-A-CHANGE):
  a new region, or the menu flipping to `Unsave`. A region already on the
  page, a refused gate or the menu left open never reads saved.

SHOWN FAILING:
* an ImportError;
* "not a sanctioned write";
* 2 of 11 red without the tool (4 before the harness's viewport was made tall
  enough for the unstyled menu);
* three mutations of `linkedin_server/feed_save.py`, each red on behaviour:
  * the owned-menu check dropped;
  * any reading counted saved;
  * `Save` matched by substring.

  For the third, a quoted name in Playwright's `role=` engine never matches as
  a substring (measured), so the faithful mutant is the regex
  `name=/save/i`, which reaches `Unsave`.
* THE FIX ROUND: 5 red on a clean copy of 5beac57, four on behaviour (a stale
  region read saved, beside an unlanded press, beside the menu left open, and
  beside a refused gate; the menu's flip unread) and the pure verdicts on
  their signature; then four mutations of the new verdict (record s3.5).

    A PRESS AIMED BY A WORD IS AIMED BY THE WHOLE WORD: "SAVE" IS A
    SUBSTRING OF "UNSAVE", AND A SAVED ITEM WOULD BE UNSAVED. AND A
    RECEIPT READ IN PLACE READS A CHANGE, NEVER A PRESENCE.

### 116.4 Declared disposable

These were never shown failing as instruments, so none of them enters:
* the scratch probes in the lane's gitignored
  `_state/lane-scratch/msg7/probes/`: the keyed-shape matcher `kdom.py` and
  probes 1 to 8;
* the census editors and re-pin scripts;
* the three mutation scripts;
* the two page-string baseline measurers. Each imports the guard's own
  `drive()`.

## 117. A LANDING IS JUDGED WHERE THE PAGE ARRIVES, AND A DRAWN TARGET IS PRESSED ONLY WHEN IT IS EXACTLY AN ADDRESS THIS REPOSITORY FORMED (prof7, 2026-11-27)

Lane prof7's two instruments, each SHOWN FAILING before it was trusted. The
record is `_audit/2026-11-27-prof7.md`, sections 1 and 2.

### 117.1 The rewriting page: a page that moves its own address after a delay

`tests/test_self_profile_waits_for_the_rewrite.py`. A local page served AT the
self alias `/in/me/`, its markup session 11's tracked landing, whose own
script moves its address with `history.replaceState` after one second -- the
same-document change the live lane's session 12 found in the browser's
history (E1). It drives the SHIPPED self-profile loader through all three of
its callers, the press gate and the live harness's press step; the controls
(the alias never moving, moving after the bound, to the feed, beneath a root,
to another member's path, another member's profile at his path, onto the
signed-out wall) refuse on both trees. SHOWN FAILING: 28 red on the unfixed
tree, the loader's callers refusing `self_assertion_unreadable` after two
loads with `landed_on_member_path` false -- session 12's E1, reproduced
offline -- and the press gate pressing before the page arrived.

    A LANDING READ BEFORE THE PAGE HAS ARRIVED IS A READING OF THE WRONG
    PAGE. WAIT, BOUNDED, ON THE ADDRESS -- AND JUDGE WHERE IT LANDS.

### 117.2 The ONE exact-match verdict, and the thirteen mutants that prove its guards

`linkedin_server/volunteering_route.exact_link_verdict` (and `match_verdict`,
which forms his volunteering address and hands it over) and
`tests/test_volunteering_fallback_boundary.py`. A target the page drew -- an
href, a menu item's declared address -- is a press target only when its RAW
string, never normalised, is EXACTLY the address readonly.py admits for that
line, its only equivalences the admission's own query and `me` for the proven
member, no case folded (EXACT-MATCH-REFUSES-ANY-WHITESPACE, 2026-11-27 17:20):
any whitespace, control, character outside printable ASCII, or percent escape
of whitespace or a control refuses first. Its answer is one of eleven closed
words; the formed address never reaches a log, an exception or a verdict.
SHOWN FAILING: the cold verifier's lookalikes (a leading U+00A0, a trailing
U+3000, U+00A0 or U+0085, a tab, a newline) read `match` on the first version,
41 tests red; and thirteen planted mutants (a disposable pytest plugin in the
lane's scratch), each disabling ONE guard -- the shape check, the id
comparison, the argument, the one-parameter rule, the no-log rule, a Unicode
fold, the boundary line's id shape, a strip, the character clause, the
percent clause, a case fold, the admitted-address clause, the query's
exactness -- each caught by FAILED tests, none by an error.

    THE PAGE MAY VETO A PRESS. IT NEVER SUPPLIES THE ADDRESS, AND A MATCH IS
    NEVER A FOLLOW.

**Disposable** (the lane's scratch folder): the keyed-shape scanner of his
root's entries, the creator-hub path-word matcher, and the queue and
next-step editors. None was shown failing on a planted defect.

## 118. A SETTINGS PAGE IS READ BY THE WORDS ITS OWN CAPTURE DREW, MEASURED BY KEYED SHAPE, AND A PAGE IT LINKS IS ADMITTED ONLY ON THE SPELLING THE CAPTURE DREW (settings7, 2026-11-27)

Lane settings7 read four of session 12's settings captures offline and built
two readers, three admissions and the re-aims of eleven rows on them. Every
word a reader or an admission rests on was MEASURED on a keyed skeleton by
keyed shape -- a LinkedIn word is "drawn" only where its keyed shape equals
the skeleton's -- and committed as a words fixture held to its tracked copy.
The record is `_audit/2026-11-27-settings7.md`.

    A PAGE'S OWN WORDS ARE MEASURED, NEVER ASSUMED: A CANDIDATE IS DRAWN ONLY
    WHERE ITS KEYED SHAPE MATCHES, AND A SHAPE THAT FITS IS NOT A MATCH.

The second half was measured twice: the Data privacy page's entry 5 has the
25-letter, 28-character shape `synced-and-imported-contacts` has, in both its
slug and its label, and its hash is something else; entry 12 has the shape of
`blocked-members` and is `recruiter-calls`.

### 118.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/_build_live12_settings_word_skeletons.py` (the provenance of `tests/fixtures/live12/{privacy,verifications,job_prefs,premium_manage_account}_words.html`) | a declared word planted that no capture drew -- the build refuses, writing nothing ("1 declared word(s) matched no keyed shape; refusing"); a fixed point (`--check`: all four match on a second run) |
| `scripts/_build_live11_settings7_word_skeletons.py` (the provenance of `tests/fixtures/live11/sessions_surface_words.html`) | the builder pointed at a committed copy that is not the skeleton's tracked copy -- it refuses ("this skeleton's tracked copy is not the committed one"); a fixed point (`--check` matches) |
| `tests/test_live12_settings_word_fixtures.py`; `tests/test_live11_settings7_word_fixture.py` | each holds its fixtures to the tracked copies token by token, and each carries its own control: another page's words leave the differences unexplained, and the comparison fails. Besides: the verification's detail lines, his purchase id, the premium card's two lines and the six job cards are asserted to stay as the tracked copy draws them; the contacts link is asserted drawn with its label |
| `tests/test_verifications_page.py`; `linkedin_server/verifications_page.py` | against a stub reader returning the empty shape, 16 failed and 5 passed (the five landings that must be refused); green 21 passed. Inside: a planted marker in the detail lines and the switch's name never leaves; an unmeasured kind is counted and never named; `Off` reads off and any other word unknown; a second switch reads unknown; a container of two entries is withheld and the zero raises |
| `tests/test_premium_account.py`; `linkedin_server/premium_account.py` | against a stub reader, 11 failed and 6 passed; green 17 passed. Inside: a planted dated line is counted as carrying a digit and its words, date and marker never leave; an unmeasured plan and an unmeasured control are counted and never named; no address the card draws is returned |
| `tests/test_settings7_admissions.py` (lane admit26's harness, extended to an exempted admission) | each admission red first on the boundary before its line: search history 4 failed, data download 4 failed, contact syncing 6 failed (its first gate alone refusing with the pattern-would-admit sentence); green 24 passed. Its FIRST red run also failed a sibling check before any edit -- the settings-tree spelling is refused by `/settings/`, the first substring in order, not `settings` -- the test's own defect, caught because a red-first run may fail only the checks the edit is to turn green |
| `tests/test_settings7_admissions.py::test_the_press_gate_refuses_every_control_on_the_page` (READ-PAST-AN-ACT-SUBSTRING's third condition, measured offline at the orchestrator's addendum) | a `/mynetwork/` containment basis planted in `press.SENSITIVITY_BASES` turns it red for the contact-syncing page; its control asserts the feed is priced and that the plant reaches the page; green on the shipped table |

### 118.2 DECLARED DISPOSABLE

The lane's scratch probes (`_state/lane-scratch/settings7/`): the keyed-word
probes for sessions 12 and 11 (matched candidates and counts only), the two
combination searches over a closed vocabulary and over 4921 words harvested
from the census prose, the shape printers for the verifications and premium
pages (interface texts only, the verification's detail lines skipped), the
structural outliner over tracked copies, the census editors and the
harness extender, and the script that showed both builders refusing. None was
shown failing on a planted defect except the last, which is the demonstration
itself.

AFTER THE COLD VERIFICATION (2026-11-27): the dialog's keyed-shape probe
(`probe_dialog.py`: the open `<dialog>` on session 12's job-preferences
capture, matched candidates and letters/length counts only; its wrong-key
control matched 0 where the real key matched 9) and the generated-candidate
search over its unmatched slots (`brute_dialog.py`, which ran past its
15-minute bound and printed nothing) are DECLARED DISPOSABLE.

### 118.3 ADDED AFTER THE COLD VERIFICATION

| path | shown failing by |
|---|---|
| `tests/test_verifications_page.py::test_two_consent_sections_read_as_several_never_as_none`, `::test_a_consent_count_that_cannot_be_read_says_unread_never_none`, `::test_each_consent_reading_is_a_closed_word_and_none_means_no_section`; `linkedin_server/verifications_page.py` (`CONSENT_READINGS`) | the cold verification's F3: before the fix, two planted consent sections and a section count that raises each read `None`, the word for "no consent section" (2 failed by assertion, `assert None == ...`; the third by the missing closed tuple): 3 failed, 21 passed; after, 24 passed |

## 119. ONCE A PRESS HAS CHANGED A VIEW, EVERY EXIT RESTORES IT OR STOPS EVERYTHING, AND EVERY DOCUMENT A PRESS LOADS IS A LOAD (live-s13, 2026-11-27)

The live lane's session-13 runner (`runner_s13.py`, kept in the main
checkout's gitignored `_state/live-runner/s13/`, beside its offline checks and
the runner as each review round read it). Each instrument below was SHOWN
FAILING offline before it was trusted -- against session 12's runner, or
against the session-13 runner a reviewer's finding was made on -- and the
record says where the session held it live. The record is
`_audit/2026-11-27-live-session-13.md`, sections 2 and "Live session 13, the
run". Only those that also HELD LIVE enter here; the rest are named at the end.

### 119.1 A control found under several names is ONE match

`one_named` collects DISTINCT ELEMENTS, each counted once however many names
or roles find it (an accessible name is trimmed, so a set holding a name twice,
once with a trailing space, found session 12's one document control twice and
refused it). SHOWN FAILING: three checks red on session 12's runner. HELD LIVE:
`Add a document` found as one distinct control and pressed (load 4).

    MATCHES ARE ELEMENTS, NOT NAMES: COUNT WHAT THE PAGE HOLDS, ONCE.

### 119.2 A panel drawn outside any dialog is closed only when what it added is gone

A press that draws no popup and flips no `aria-expanded` but ADDS visible
form controls has opened a panel. The addition is a multiset of control
signatures counted in the page, so a toolbar re-rendering its own pills adds
none and a page hydrating headings and links adds none. Closed only when the
addition is gone: Escape, then one re-press of a declared toggle; else
`did_not_close`, never "nothing opened". SHOWN FAILING: four checks red on
session 12's runner (it read such a panel as `nothing_opened` and left it
open). HELD LIVE: the AI route's All filters panel (26 checkboxes, 3 radios, 4
switches) was SEEN as opened and, when neither Escape nor its trigger closed
it, reported `did_not_close` and stopped the phase -- not reported closed.

### 119.3 Every press needs room for a load; three loads a call

One runner invocation is one call: the 4th load refuses before it is made, a
phase needing 4 refuses before any browser contact, and a press is made only
while one more load fits the call, the session's 28 and the account's 28 (a
press that loads a document is a load, ruling Q2); every press paced 20 s
after the last load and the last press, the press's time kept in the
session's state for the next call. SHOWN FAILING: four checks red on session
12's runner, R8 and R9 red on the cold review's runner. HELD LIVE: seven loads,
never more than two in a call; every press paced, the closest two loads 22.7 s
apart.

### 119.4 The account's reserve, under the store's lock

The account meter refuses a load that would make the pinned store's trailing
12 hours hold more than 40 less the reserve (12 for the next session), on the
same events it appends to. SHOWN FAILING: three checks red on session 12's
runner. HELD LIVE: 7 records for 7 loads, the two ledgers agreeing; 33 free
at the end.

### 119.5 A dropdown pill is pressed on its own aria-expanded wrapper

The AI route draws `aria-expanded` on each dropdown pill's `[role=button]`
wrapper, not on its label; pressed there, the opening flips its own state and
closes by session 11's proven rule. SHOWN FAILING: R6 red on the cold review's
runner (a label press read as `nothing_opened` with the dropdown open). HELD
LIVE: four pills, four flips, four closes on the first Escape, the view
unchanged each time.

**Shown failing, NOT exercised live** (candidates, not entered): the re-query
ledger (no filter press was made); the Easy Apply restore against a fresh
view, its bookkeeping keys recorded and not judged (the toggle was not
reached); the document watch's late and exit counts (no press loaded a
document); the suspect-ledger STOP-ALL (no count failed).

**Disposable** (the lane's scratch folder and the reviewer's): the toolbar and
ledger readers, the patch scripts, the verdict matrix, the reviewer's probes.
None was shown failing on a planted defect.

## 120. A FIXTURE'S LINE ENDS ARE READ AS COMMITTED, AND A TIMED WORLD RUNS ON A CLOCK THE TEST HOLDS (masterfix7, 2026-11-27)

Lane masterfix7 made master CI green again after integration 7. Four cells of
master run 46030101439 failed on three causes: two were repaired at their
cause, and the third, a starved Windows runner, was measured and left. The
record is `_audit/2026-11-27-masterfix7.md`.

    A TEST THAT READS COMMITTED BYTES READS THE CHECKOUT, AND A ZERO-WAIT TEST
    AGAINST A TIMED WORLD RACES THE RUNNER. RENDER THE CRLF CHECKOUT IN THE
    TEST, AND HOLD THE PAGE'S CLOCK WHILE THE GATE READS.

### 120.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_live12_settings_word_fixtures.py::test_a_crlf_checkout_of_each_fixture_opens_the_same`; `tests/test_live11_settings7_word_fixture.py::test_a_crlf_checkout_of_the_fixture_opens_the_same` (the committed bytes written as `core.autocrlf` writes them, held to the provenance check) | before `_as_committed` read CRLF as LF: 5 failed on an LF checkout, and the same 5 on a CRLF one beside the 5 on-disk checks; after, 27 passed on each |
| `tests/test_group_composer.py::test_the_refusal_without_the_wait_holds_on_a_runner_slower_than_the_lag` (every composer reading held back 0.3 s of real time) | before the page's clock was held: 2 of 2 failed, `assert True is False` on `proceeded`, on py3.13 and on py3.10; after, 18 passed in the file |
| the lateness check in `tests/test_group_composer.py::_refused_without_the_wait` (after the receipt, the clock run on by the world's lag draws the composer, or turns Post on) | the clock run on 1 ms short: 4 of 4 failed at that check |

### 120.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/masterfix7/tools/`): the per-test
and per-file duration readers over the shard reports' junit XML, and the
page-clock probe. None was shown failing on a planted defect. The method is
kept in the record's section 4.2: both attempts' shard reports, the same
commit and plan, compared file by file.

## 121. A LANE'S REF GETS THE FULL MATRIX READ BY SHA, EVERY SHARD SAYS WHAT RAN IT, AND A READING NEVER FALLS SHORT OF ITS BOUND (ci8, 2026-11-27)

Lane ci8 was a hygiene lane in wave 8. It gave a lane's `ci/` ref the full
matrix in one command, made every shard record its runner, moved the census
prose guard from a character window to the row it checks, split
`tests/test_writes.py` by concern, and repaired the tracker wait's "999 <
1000" flake at its cause. The record is `_audit/2026-11-27-ci8.md`.

    A GREEN RUN OF ONE CELL IS NOT THE FULL MATRIX, AND A RUN NOBODY RECORDED
    THE RUNNER OF CANNOT BE READ. A GUARD OVER PROSE LOCATES ITS CLAIM BY
    STRUCTURE, AND A WAIT'S READING IS ROUNDED UP ON THE FINE CLOCK.

### 121.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/lane_ci.py` `wait <sha> --full`, with its 15 tests in `tests/test_lane_ci.py` (the push run finished first, the dispatch run found by sha, event and ref, a running dispatch resumed, a finished one read, every cell reported, a one-cell run refused as not the full matrix) | before the command existed, 15 of 15 failed; after, 73 passed. Mutants, each by FAILED: no wait for the push run (2), the cancelled run taken for the new one (1), no shape check (2), a running dispatch sent again (1), the ref check skipped (1) |
| `scripts/ci_runner_facts.py`, the ci.yml step that runs it, and `ci_shard_totals.py record --runner`, with `tests/test_ci_runner_facts.py` (the three facts measured on the machine running the suite, the worker count xdist's own resolution, the step's place, the report and the totals job carrying them) | before, 10 of 10 failed; after, 10 passed. Mutants: the worker count from `os.cpu_count()` (1 failed), the report step without `--runner` (1 failed) |
| `tests/test_ci_runner_facts.py::test_no_step_between_the_shard_count_and_the_run_writes_into_the_checkout`, with the facts path pinned to `$RUNNER_TEMP` (lane run 46052436870 went red when the file sat in the checkout: the tracked-file guards collected it, and two shards ran one test more than they counted) | against the step as it was, 2 failed; after the file moved to `$RUNNER_TEMP`, 11 passed |
| `tests/test_the_read_map_follows_the_split.py` (four fixture-and-reader pairs from the test code, held against the impact gate's observed read map), with the six split files re-recorded into the map (2026-11-28) | against the map as it was, 4 of 4 failed; after the re-record, 4 passed. Through the shipped `impact_set`, a fixture edit's plan held 1 or 2 of the six files before, and every recorded reader after |
| `tests/test_a_wait_never_reads_short_of_its_bound.py` (five sibling waits driven against a virtual clock: the driver's last millisecond, the 15.625 ms tick clock, and the attachment wait's budget), with `tests/test_job_description_readiness.py`'s re-anchored split (2026-11-28) | before the five read `perf_counter` rounded up, 11 of 11 failed (999, 296, 1000.4 of 1000); after, 11 passed on py3.13 and py3.10. The re-anchored split is failed by a mutant putting the start back on `monotonic` |
| `tests/test_send_attachment.py::test_the_receipt_says_send_turned_on_when_the_form_drew_the_file`, with its control `..._send_never_turned_on_when_the_form_never_drew_the_file` (2026-11-28) | before the receipt read the wait's own field, the first failed (`enabled: False` on a send whose Send was on); its control read False before and after |
| `tests/test_build_read_map.py` (the recorder's `.git` and NAME_MAX filters and its fences, the nested merge, `--merge`'s stamp and refusals, `--fetch` by run id and sha, and the carry), with the recording's pins in `tests/test_ci_fast_lane.py` and `read-map` in `tests/test_lane_ci.py` (2026-11-28) | before each part: 12 of 13, then 2, then 2 failed in the first file, 7 in the workflow's (against the committed workflow), and 7 in lane_ci's (`--full` waited on a running recording as its own dispatch); after, 17, 25 and 80 passed |
| the `test_people_seam.py` pair in `tests/test_the_read_map_follows_the_split.py` (a reader the 2026-09-22 recording never saw) | against the old map, 1 failed and 4 passed; against the map recorded by CI run 46067022556, 5 passed |
| `tests/test_people_search_sends_linkedins_facet_keys.py` (11 tests: `schoolFilter`, `industry` and `activelyHiring` read off `tests/fixtures/synthetic/net7_people_search_facet_links.html`, a skeleton of LinkedIn's own people-search links that `scripts/_build_net7_facet_link_skeleton.py` builds from the gitignored raw captures, and held against `people_search.compose` and `people_search.landing_verdict`) (2026-11-28) | each key renamed in `people_search`: this file failed 2 of 11 for each, by AssertionError, and net7's facet tests 4, 5 and 4. Each key renamed in the code and in net7's test together: net7's tests passed, 31 of 31, and this file still failed 2 of 11 |
| `tests/test_the_census_prose_matches_the_boundary.py::test_the_reachable_surfaces_are_named_in_the_census` reading the reachable-surfaces row, with `test_a_cell_grown_past_the_old_window_cannot_hide_the_row` and `test_the_row_reader_can_fail` | the old guard over a census whose count cell grew 6000 characters: 1 failed, while the new one passed; a real mismatch (the row dropping saved posts), a reworded row, a missing section 4, and guards reading the left cell or the old window each failed by AssertionError, with no ERROR |
| `tests/test_tracker_readiness.py` section 2b: `test_a_wait_the_driver_ended_never_reads_short_of_its_bound` (3 cases), `test_the_wait_is_read_on_the_fine_clock_not_the_tick_clock`, `test_the_note_prints_the_full_bound_beside_a_wait_that_spent_it` (a scripted clock, and a page whose wait raises the driver's TimeoutError) | before the reading was rounded up on `perf_counter`, 5 of 5 failed (999, 999, 999, 296, and the note's "(999ms, the full bound)"); mutants: truncating again killed 4, reading `monotonic` again killed 1 |

### 121.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/ci8/`): the tick probe (the
real wait's readings at its bound), the mutant runner, the prose scenario
harness, the anatomy and the splitter for `tests/test_writes.py`, and the
junit re-attributor for the timings table. Each ran once, for a measurement
the record holds. The split's proof, the same 163 ids modulo the path, is in
the record's section 4.2. On 2026-11-28, two more joined them: the gate-plan
probe (the shipped `impact_set` per changed path) and the scoped re-recorder
(the recorder's own plugin, merge and prune over the six files). Their
before-and-after is in the record's section 11.1. F5 added three more: the
survey of the raw captures' link shapes, the counting probe (each key's
people-search URLs counted four ways, counts only) and the coordinated-rename
runner. Their measurements are in the record's section 13.

## 122. AN EDITOR THAT WILL NOT CLOSE ENDS THE SESSION, AND A READY'S STOP LINES ARE THE RUNNER'S KINDS BY NAME (live-s13, 2026-11-28)

The live lane's session-14 runner (`runner_s14.py`, sha256 `8094c4a0`, kept in
the main checkout's gitignored `_state/live-runner/s14/`) and its check set
(`gate_checks_s14.py`, 82 checks). Each instrument below was SHOWN FAILING
offline before it was trusted: against `runner_s13`, or against the snapshot a
review finding was made on. The record says where session 14 held it. Session
14 made 3 loads before a STOP-ALL ended it, so few instruments met the page.
The record is `_audit/2026-11-27-live-session-14.md`, sections 3, 6, 7 and 10.
Only those that also HELD enter here; the rest are named at the end.

### 122.1 An editor that will not close is STOP-ALL, and the session ends there

The Open-to-Work editor is closed by Escape, then by its own Dismiss, and then
verified gone: no modal visible beyond those before the press. If it is not
gone, the result is STOP-ALL `otw_editor_not_closed`. The phase ends, the
session ends, and nothing loads after it.

- SHOWN FAILING: session 12's V3, where an editor that would not close read
  "ok" on a runner without the verification. It is ported here
  (`otw_checks_s14_port.py`, 8 of 8 on the final runner).
- HELD LIVE: load 3, the editor's first live press. The editor, a native
  `<dialog open>`, stayed after 3 Escapes and the Dismiss step. The runner
  refused to call it closed, closed its tab and ended the session. The flag
  was lowered, Chrome was closed by its PID, and no load followed.

    AN EDITOR IS CLOSED BY ITS OWN EVIDENCE, OR THE SESSION STOPS.

### 122.2 His root is proven by the shipped loader, and another member is STOP-ALL

Every self line proves his root through the shipped loader (SELF-LOADER,
integration 7), and compares the member it proves with the one E5 proved.
Another member is STOP-ALL `self_member_changed`, raised before any file is
touched (the R3 ruling).

- SHOWN FAILING: Q14, red on r4, which did not compare the member.
- HELD LIVE, in its passing direction: E5 proved his root at its first load
  (load 1), and phase 3's loader proved the same member (load 3). It never
  fired.

### 122.3 A view switch is pressed back and verified restored, or it is STOP-ALL

Rank 23's Received and Given switch works like this. The unchecked one is
pressed once, as a view switch, and its view is read. Then the first one is
pressed back, and the restore is VERIFIED from the checked states. A switch
that does not restore is STOP-ALL `restore_failed`.

- SHOWN FAILING: G1a and G1b, red on `runner_s13`.
- HELD LIVE: load 2, restored True.

### 122.4 A READY's stop lines are the runner's STOP-ALL kinds, by name

`stop_lines_check_s14.py`, beside the runner, reads `STOP_ALL_KINDS` from the
runner by AST and reads the record's section 3. It refuses a section that
names fewer kinds. Its control: an empty section misses every kind.

- SHOWN FAILING: red on the first READY's section 3, which named 4 of the 22
  kinds; three were not even in its prose.
- HELD: green on the amended READY and on the text the GO was written on (22
  of 22). It is a READY-time check and never meets the page.

**Fired live, verdict UNVERIFIED** (not entered): 119.2's panel rule stopped
phase 1 at the photo press (`did_not_close`). The press added no dialog. It
added 5 inputs among 5 sections with headings and images, which may be
sections rendering late rather than a panel (the record, 10.5).

**Shown failing, NOT exercised live** (candidates, not entered): everything
after phase 3, including:

- TOGGLE-FIRST's Easy Apply round trip;
- the one typing site;
- the self-root press's landing judge (`press_landing_not_target`);
- the deferred compare of his root and `root_settle`;
- the deletion of the profile-id file;
- the label verdict's refusal of a toggle;
- the Drafts press's wrapper.

**Disposable** (the lane's scratch folder and the runner's folder):
`go_pins_check_s14.py` (the GO's pins against `pins.json`), the pins writer
and its verifier, `ast_delta_s14.py`, `skeleton_delta.py`, `tree_compare.py`
and the capture queue's cell patch. `ast_delta_s14.py` has a self-equality
control and a one-constant mutation control, but it was built for one proof.

## 123. A LIVE RUNNER'S PURE RULES ARE TRACKED, AND THEIR CHECKS RUN ON CI, THE START SCRIPT'S GUARD ON THE WINDOWS CELL (ci-checks28, 2026-11-28)

Lane ci-checks28 moved the live runner's check sets that test PURE code into tracked tests, which
free CI runs on every cell (the proposal in `_audit/2026-11-27-live-session-14.md`, 11.7). The
subject is `scripts/live_runner_rules.py`, the identity-free pure pieces of session 14b's runner
and teardown, each verbatim or re-cut. The record is
`_audit/2026-11-28-live-runner-checks-on-ci.md`: its section 1 classifies all nine sets, and its
section 7 names the checks that stayed local.

    A CHECK WHOSE SUBJECT IS PURE RUNS WHERE THE MINUTES ARE FREE. EACH WAS SHOWN FAILING ON A
    REAL PREVIOUS STATE WHERE ONE IS ON DISK, AND ON A COPY MIRRORING IT WHERE NONE IS.

### 123.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_live_runner_chrome_judge.py` (49 tests: the teardown's judge and precheck, T3-T9 and the control; the tabs check's reading and STOP, T1-T6; the dedicated listener, N2-N6; the gate on load 1, G1-G8 and its control G5; and the property that the gate accepts exactly what the tabs check passes) | copies mirroring each earlier decision, with the live checks' own red side for that state in brackets: the teardown's r1, 9 failed [T5, T6, T7, T8]; r1b, 2 [T8]; r2, 1 [T9]; os_check's first-row judge, 1, N3 [O3, O4]; the runner's r3b, 20 [the r3c class]; and r3d, 8 [N2-N6]. Each failed by assertion or by a failure that names the raise. With no defect, 49 passed |
| `tests/test_live_runner_page_rules.py` (26 tests: K3's evidence on session 14's tracked skeletons, from `FORM_SIGS_JS` and `FORM_DELTA_JS`; Q6 and R4's half, the region digest; R6, the close and publish words; Q7 and five more landings, `press_landing`) | the REAL previous states, read from the runner snapshots: session 14's panel rule failed 3 (K3a, K3c, and counted apart) [the "red" class]; r1's, 4 (K3x, K3z, K3w, counted apart) [red-r1]; r1b's, which is also r2's, 2 (K3w, and an existing section's controls counted apart) [red-r2]; session 14 r1's digest, Q6 and R4; its r2's digest, Q6; its r2's `press_landing`, Q7; its r1's close words, R6 |
| `tests/test_start_chrome_guard_behaviour.py` (15 tests, G1-G15: the guard cut from the TRACKED `scripts/start_chrome.ps1` by its own markers and run in Windows PowerShell 5.1 on synthetic profiles; the ubuntu cells skip by name, declared in `scripts/ci_expected_skips.json`) | the four earlier copies of the script that the live lane's red sides ran on. Each was red CASE FOR CASE as the live checks were: `307aa411` G12-G14; json1 G11-G14; nit5 G8, G9 and G11-G14; round 4's G2, G4, G5, G8, G9 and G11-G14. On the script itself, 15 passed |
| `scripts/ci_shard_totals.py` failure mode 7 (a skip declared BY CELL: the `by_cell` rules of `scripts/ci_expected_skips.json`, the reports' `ruled_outcomes`, and `verify` holding each cell to its system's half), with its 23 tests in `tests/test_a_skip_declared_by_cell_holds_on_every_cell.py` (2026-11-28, the orchestrator's ruling on the lane's question (c)) | on the REAL reports of full run 46146119772, three planted defects: the Windows cell skipping one guard test, which is the ruling's control; the Windows cell never collecting one; and ubuntu py3.10 running one. Master's totals gate said OK to each, and the new one failed each, naming the test and the cell. 12 one-edit mutants of the shipped source were each convicted by FAILED, never by ERROR, with 1 to 9 failing tests apiece, and the control passed 23 of 23 |

### 123.2 DECLARED DISPOSABLE

These are the lane's scratch tools (`_state/lane-scratch/ci-checks28/`):

- `verbatim_check.py` reads the tracked module, the pinned runner and the pinned teardown as text.
  It found 13 of 13 the same on the pins (`fd3bf239`, `83d17023`), and its control, on r1, found
  5 of 13;
- `plants.py` is the red-first plugin: it rebinds a tracked name and never edits a test;
- `red_runs.sh` runs every plant, each in its own process;
- `real_data_c.py` judges a full run's real shard reports with the old and new totals gates, with
  and without a planted defect;
- `plants_c.py` applies the 12 mutants of failure mode 7, each one edit to the shipped source.

Each ran for a measurement that the record holds, in its sections 3, 4 and 10.

## 124. A COUNT IN PROSE IS HELD WHERE IT IS WRITTEN, AND A MERGE TOOL EDITS ONLY THE TREE IT RUNS IN, SECTION BY SECTION (hygiene28, 2026-11-28)

Lane hygiene28 was a hygiene lane. It held the census's reachable row to its own pattern count, moved the
INSTRUMENTS.md conflict resolver into the tracked tree with a guard against the main checkout's file,
made it order sections rather than blocks, and gave three facet rows the test that holds their keys to
LinkedIn's links. The record is `_audit/2026-11-28-hygiene28.md`.

    A COUNT IN PROSE IS READ FROM THE ROW THAT STATES IT, NOT FROM THE ROW
    ABOVE. A TOOL FINDS ITS FILE FROM WHERE IT IS RUN, NEVER FROM WHERE IT
    IS STORED, AND IT ORDERS THE UNIT ITS CONTRACT NAMES.

### 124.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_the_census_prose_matches_the_boundary.py`, the reachable row's own claim: `test_the_reachable_rows_claim_is_readable`, `test_the_reachable_rows_pattern_count_is_the_boundarys`, `test_each_substring_the_reachable_row_names_matches_as_it_says`, `test_the_reachable_rows_claim_reader_can_fail` | on the census at base, 1 failed (`assert 41 == 109`); the reader's own control reads one pattern too many, and a substring every pattern carries, as disagreements |
| `scripts/resolve_instruments_order.py` with `tests/test_resolve_instruments_order.py` sections 1 to 3: a real main checkout with a worktree nested inside it, and the tool stored in both places it is run from | against the original `_state` tool, 17 failed: 3 are the hazard itself in its real layout, 13 its crash when stored anywhere else, and 1 the missing `target:` line; 1 vacuous pass. Then eight mutants, one per guard, each killed by FAILED: the default taken from its own location, no refusal, no identity comparison, no environment scrub, an unplaceable file allowed, the path not resolved first, no `target:` line, and a file in no checkout refused |
| the same, section 4: section order, and a number claimed twice or already used | against the guard commit's tool, 5 failed, `['1', '114', '117', '116']` among them; six more mutants, each killed by FAILED |

### 124.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/hygiene28/`), each run for one change the record holds:
`derive_reachable_count.py` (wrote the row's count from the allowlist), `cite_facet_test.py` (the three
cites, refusing a double cite), `correction_pairs.py` (every line behind a correction-guard pair, through
the guard's own functions) and `mutants_resolver.py` (the fourteen mutants, the tool restored by sha256
after every run).

## 125. A CHANGED JUDGE IS RUN BESIDE THE OLD ONE ON EVERY CASE, AND A FOREGROUND CALL IS COUNTED WHERE IT IS SENT (review14c28 for live-s13, 2026-11-28)

The cold reviewer of session 14c's runner, review14c28, built these against r3e, r1, r2 and r3 (the
main checkout's gitignored `_state/live-runner/s14c/`). They stay in the main checkout's gitignored
`_state/lane-scratch/review14c28/`, beside their outputs and the review itself, `review.md`. Each is
named by its sha256 (short), so a changed copy shows. None of them loads LinkedIn: the shapes ran in
Playwright's own headless Chromium, over a pipe, with every request aborted, and the gate and load stubs
ran with no browser. The record is `_audit/2026-11-27-live-session-14.md`, sections 13 and 14. Session
14c met two of the fixes these measured, live (14.3): the C1 judge read RESTORED True, and the scroll
pass proved 8 steps on main.

    A CHANGED JUDGE IS RUN BESIDE THE OLD ONE ON EVERY CASE, AND EVERY NEW
    ACCEPT IS EXPLAINED BY THE CHANGE OR IT IS A FINDING. A CALL THAT MAY
    TAKE THE FOREGROUND IS COUNTED WHERE IT IS SENT: BY AST, PER LOAD, PER
    GATE ATTEMPT, AND IN EVERYTHING THE RUNNER IMPORTS.

### 125.1 THE ENTRIES

| path, in `_state/lane-scratch/review14c28/` | sha256 | what it measures | shown failing by |
|---|---|---|---|
| `c1_differential.py` | `494807c367258c04` | two runners' Easy Apply restore judges, each taken by AST from its own source, on 33,075 synthetic (base, on, back) triples: every key and every pair over 10 names, around 14b's live key names, with 25 ids and the toggle at 0, 2, 0 | on r3e: 8,211 triples r3e refused and 14c restores, all 8,211 explained by `referralSearchId` alone. It also shows 14c's own accepted class: 828 triples where a key outside the volatile names changed (NIT-2) |
| `c2_shapes.py` | `8354fff280f6f836` | the runner's own scroll pass, on 12 synthetic shapes | on r1: `inside_main_1`, `inside_main_2`, `body` and `grid_inner` read target none, and `lost_target` read as the bottom (NIT-1) |
| `c2_r2check.py` | `419fc3e67f1c186a` | the same pass on r1, r2 and r3, with 14b-like, chained and late-outside shapes added | on r1: `s14b_like` read target none, `chained` proved with no lower section filled, and `lost_target` read proved. r2 and r3 prove `s14b_like` and stall `lost_target` |
| `r2_gate_stub.py` | `0a5dbdb6353d4b7c` | a runner's real `main_async` and `window_gate_14c` over stubs, with no browser and a dead CDP port: every CDP and page send, per case | on r2: Page.bringToFront sent 2, 1 and 1 times in cases A, B and C; in C, after `minimised_at_gate` read True. On r3, none |
| `r3_load_stub.py` | `103f1e6a3ef73a5e` | each runner's real `load()` and `capture()` on a fake page that records every page method called, 3 loads each | on r2: 1.0 Page.bringToFront per load. On r3, 0.0 |
| `r3_reach.py` | `2e774c65f2ba2df2` | by AST, a runner's foreground calls and CDP sends; and an import census of the runner with no browser (1,332 modules), each module file outside the standard library searched for foreground and keystroke names | on r2: 2 `bring_to_front` call sites, in `capture` and `window_gate_14c`. On r3, 0 |

These six are the review's shown-failing set, as the orchestrator ruled it at 21:1x. The GO for 14c had
named `c2_variant.py` in place of `c2_r2check.py`; it is struck, since its author declared it disposable
(125.3).

### 125.2 THE LANE'S OWN CHECKS THAT ALSO HELD LIVE

Slice c14 of `gate_checks_s14c.py` (in `_state/live-runner/s14c/`), in check mode (the record, 13.4,
13.7 and 13.10):

- **C1's checks:** R1, R3b and E1 red on r3e; R2, R2b, R3 and E2 red on a check-only mutant that makes
  `referralSearchId` volatile without the conditions. HELD LIVE at 14c's load 2: RESTORED True, with
  only the two keys left over.
- **C2's checks:** S1 to S3 red on r3e, S1 reproducing 14b's live signature (1 step, 0 skill ids, rank
  31 not pressed). HELD LIVE at 14c's load 1: main scrolled to its bottom in 8 steps, and the lower
  sections drew.
- **W7 and W8,** the Page.bringToFront counts: red on r2 (8 sends in W1 to W6, and 21 across the slice),
  0 on r3. They are offline counts and never meet the page.
- **W1 to W4,** the window gate without the OS foreground: red on r1 (13.7). HELD LIVE twice, at 14c's
  phase 1 and 14c-bis's phase 9: the tab read usable at the first reading, and each phase ran.
- **`runner_import_census.py`** (the lane's gitignored scratch), the re-pin's check. It imports the
  pinned runner by file location with no browser, takes every module it loads from the worktree (109)
  plus the 5 pinned tracked files, and intersects them with `git diff --name-only <base> <head>`.
  SHOWN FAILING on a base from before the harness's last change: it named the changed modules and
  exited 1. HELD on the close-out: `acd9df5c` to the close-out's tree, none (the record, 14.16 item 8).

**Held live, red first not recorded** (not entered): the panel rule that a panel deaf to Escape and its
trigger is closed by the ONE close word it draws (D2). 14c's All filters panel met it live and closed
(14.3), but no run of D2 failing is on record.

**Fired live, verdict DERIVED** (not entered):

- The article guard's path rule ended 14c at rank 150's press (14.3). The press moved the path with no
  document. Whether that was an act or the form's own route is not on disk, because the guard kept no
  reading.
- `close_opened`'s check that the page is closed ended 14c-bis at rank 30's form (14.10), and it read
  FALSE. The not-closed skeleton is byte-identical to his root's first one, so both the form and the
  overlay had closed. The judge wanted the overlay's address back, and the page had gone back to his
  root (lesson 28).
- The attended close's check that the page is closed ended 14c-ter at rank 145 (the record, 15.2). The
  close's Escape loaded a document, and the check then used a popup handle from the document before the
  press, which raised: STOP-ALL `press_outcome_unread`. The stop is safe, but it will fire on every
  close that loads a document (lesson 29).

### 125.3 DECLARED DISPOSABLE

- **The review's own** (its folder): `run_gate_slice.py`, `c2_variant.py` (N1's corrected walk, tried in
  its own copy of the scroll script before r2 took it), `main_children_probe.py`, `aside_lca_probe.py`,
  `inline_style_probe.py`, `lca_probe.py`, `r2_reach.py`, `r2_callgraph.py` and `r3_win32_importers.py`,
  each run for one question the review answers.
- **The lane's** (its gitignored scratch): the three occlusion probes, `crash_watch_s14c.ps1`,
  `reach_s14c.py`, `scroll_structure_s14c.py`, `go_pins_check_s14b.py` and the capture queue's cell
  patch, each run for one proof the record holds. The runner's own kit (the patches, the pins writer
  and its verifier, `ast_delta_s14c.py` and `name_items_s14c.py`) is pinned with the runner in 13.8.
- **Kept for the next sitting, not entered:** `cpu_sampler.ps1` (the lane's scratch), the box's CPU load
  once a second for a bounded time, to run beside the next live sitting (the record, 14.16 item 8). It
  has only been tried, for 3 s; it has not yet been shown to catch the thing it is for.

## 126. A LOCAL RUN IS SERIAL AND YIELDS TO A LIVE SESSION BY CONSTRUCTION, AND EVERY CI JOB IS BOUNDED BY ITS MEASURED TIME ON A RUNNER (hygiene29, 2026-11-29)

Lane hygiene29 was a hygiene lane. It made pytest itself refuse a distributed local run and any local
run while the main checkout's live-session flag is up, and it gave every `ci.yml` job a
`timeout-minutes` set from durations read by run id. The record is `_audit/2026-11-29-hygiene29.md`.

    A RULE THAT LIVES IN EACH LANE'S COMMAND HOLDS ONLY WHERE THAT LANE
    REMEMBERS IT; ONE THAT LIVES IN THE TEST RUNNER HOLDS FOR EVERY RUN. A
    BOUND IS READ FROM THE TIME A JOB HELD ITS RUNNER, BY RUN ID AND BY
    ATTEMPT, NEVER FROM THE LATEST ATTEMPT ALONE.

### 126.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/local_run_guard.py`, registered in `tests/conftest.py`, with `tests/test_local_run_guard.py` (20 tests on a real temp repository: a main checkout with a worktree nested inside it, the guard copied in, and a probe module that marks its own import) | the two violations of 2026-11-28 (a local `-n 4`, one of them during live session 14c-bis); against an empty guard, 12 failed; eleven mutants, one per rule, each killed by FAILED |
| `.github/workflows/ci.yml`, `timeout-minutes` on all four jobs, with `tests/test_every_ci_job_has_a_timeout.py` (6 tests) | run 46159946074's attempt 1, where a Windows shard held its runner for 31.33 minutes until it was cancelled by hand; on master's `ci.yml`, 5 failed |

### 126.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/hygiene29/`): `job_durations.py` (each job's time on its
runner, by run id, every run's jobs saved once and read from disk) and `mutants_guard.py` (the eleven
mutants, the guard restored by sha256 after every run). The attempt-1 read of run 46159946074 was one
`gh api` call, and its output is kept in the same folder.

## 127. AN EXEMPTION NAMES THE RUNNER, NOT A VARIABLE ANYONE CAN SET; A SKIP MESSAGE NEVER TEACHES THE WAY AROUND A GUARD; A STEP HAS ITS OWN BOUND (hygiene30, 2026-11-29)

Lane hygiene30 narrowed the local run guard's exemption to a real GitHub runner, gave the navigation
complement its own opt-in, made the two local gates serial, and bounded the Chromium install step. The
record is `_audit/2026-11-29-hygiene30.md`.

    AN EXEMPTION THAT A HABIT CAN SET IS NOT AN EXEMPTION, IT IS A BYPASS;
    AND A MESSAGE THAT TELLS LANES TO SET IT TEACHES THE BYPASS. A BRANCH
    THAT A GUARD MAKES UNREACHABLE IS REMOVED, NOT LEFT TO RETRY.

### 127.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/local_run_guard.py`'s exemption, `on_a_github_runner` (`GITHUB_ACTIONS=true` with `RUNNER_OS` set), with the new cases in `tests/test_local_run_guard.py` (23) | against the old exemption, 4 failed (`CI=true`, `CI=1`, `GITHUB_ACTIONS` alone, `CI=1` through a live session); six mutants on the changed code, each killed by FAILED |
| `tests/test_the_nav_complement_has_its_own_opt_in.py` (3, end to end on the real node with `--setup-only`), holding `complement_runs` and the skip message in `tests/test_navigation_is_never_derived.py` | against master's gate, 3 failed; three mutants (the opt-in ignored, the runner ignored, the `CI=1` message back), each killed by FAILED |
| `tests/test_the_local_gates_run_serially.py` (4), holding `scripts/impact_gate.py` and `scripts/pre_commit_boundary_gate.py` to one serial pytest call | on master's gates, 3 failed: each made two calls, the `-n` attempt and the retry |
| `tests/test_every_ci_job_has_a_timeout.py::test_the_chromium_install_step_names_its_own_timeout` | on master's `ci.yml`, failed: the step had no bound |

### 127.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/hygiene30/`): `mutants_guard.py` (hygiene29's runner, with the
exemption mutants N1 to N4 added) and `mutants_nav_gate.py` (the gate's three mutants), each restoring its
target by sha256 after every run.
## 128. A GATE THAT CANNOT BE TOLD FROM A HUNG ONE GETS ROUTED AROUND; A SPEED-UP IS AN EQUIVALENCE, HELD ON EVERY FILE; A COLD CACHE IS MADE, NOT FOUND (hygiene31, 2026-11-29)

Lane hygiene31 made `scripts/impact_gate.py --plan-only` name its phase at least every 8 s and plan 27-46%
faster, with the same plan, after it printed nothing in 115 s, twice, on a busy box. The record is
`_audit/2026-11-29-hygiene31.md`.

    A SILENT GATE IS ROUTED AROUND, AND THE HAND-PICKED SET IT LEAVES IS THE
    NAME-COUPLING TRAP. A SPEED-UP THAT MAY NOT CHANGE A VERDICT SHIPS WITH
    THE OLD READING BESIDE THE NEW ONE, COMPARED ON EVERY FILE AND ON A
    PLANTED CASE OF EVERY SHAPE THE CORPUS LACKS.

### 128.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_impact_gate_plans_fast_and_aloud.py` (11), holding `_statements` and `_STATEMENT_LISTS` against a full `ast.walk` reading (every python file, and a planted module nesting imports and docstrings in every kind of statement body), every `data_tokens` pattern's literal inside every match it makes, with `_found` answering as `search` does, and `Progress`: it names the phase while the gate is quiet, waits for a quiet interval, and a whole plan opens with a line | against master's gate, 11 failed (0 errors); ten mutants (each statement list dropped, a wrong literal, the literal test inverted, the heartbeat never beating, beating while the gate talks, naming no phase, no opening line), each killed by FAILED. Three of the four walk mutants are caught only by the planted module |

### 128.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/hygiene31/`):

- `measure_plan.py`: a plan in process, with wall and CPU seconds, the box's busy share, every open and
  every subprocess, and an optional profile or open-dump.
- `ab.sh`: master's gate and this one, back to back, with the plans compared.
- `make_cold.py` and `cold_ab.sh`: cold runs without admin. Reading a file past the cache
  (`FILE_FLAG_NO_BUFFERING`) drops its cached pages. Control: 932 files read in 0.10 s before, 10.19 s after,
  0.09 s once more.
- `cold_reads.py` and `buffered_read.py`: the cold-read floor, serial and on 8 threads.
- `mutants_gate.py` (ten mutants) and `red_on_master.py`: each restores the gate by sha256.
- `ident31.py`: the scoped identity test.
- `chunks31.py`: a long test file in capped slices.
- `apply_round2.py`: this lane's edits, each asserted on its anchor.

## 129. A SEARCH RESULT LEAVES AS A RECORD WITH THE LINK IT DREW; A GENERATION'S ADDRESS IS COMPOSED, NEVER COPIED; HIS PROFILE READ WAITS FOR THE REWRITE (build30, 2026-11-29)

Lane build30 built the companies search reader (`N 104`), the AI-generation module's ADDRESS half and its
first fire's MEASUREMENT (R2 and AI-GENERATION-FIRST-FIRE-IS-MEASURED; the gate, grant, tool and
boundary change held), and the bounded rewrite wait in
`linkedin_my_profile` (`P D4`, `P D10`), with the offline check of its experience reader over the two
tracked skeletons. The record is `_audit/2026-11-29-build30.md`.

    A PAGE MAY VETO, NEVER SUPPLY: THE RESULT'S LINK IS THE ONE IT DREW,
    REDUCED TO ITS ROOT; THE GENERATION'S ADDRESS IS LINKEDIN'S OWN WORDS
    AND THE TOOL'S DIGITS; THE MOVED-TO ADDRESS IS READ AND REPORTED,
    NEVER NAVIGATED TO.

### 129.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_company_search_results.py` (41), holding `search_vertical_results.read_company_results`, `people_data.OrganisationResult` and `linkedin_search_companies` | 9 of 9 mutants of the reader's rules (scratch `mutants_n104.py`); the card-visibility mutant first SURVIVED, and the test now hides the card and shows its name; and through HTML's parser the reader finds no card, which is why the test loads the capture as XHTML |
| `tests/test_ai_generation_addresses.py` (with the orphan guard, 62), holding `ai_generation.compose_posting_generation` and `compose_profile_enhance` | 6 of 6 mutants (scratch `mutants_ai.py`): a page-minted key written, the job-id check dropped, a label off the posting's words, the urn's kind changed, the enhance overlay in the slug form, an unknown feature accepted; its control plants an allowlist line and the read door then admits a composed address |
| `tests/test_my_profile_waits_for_the_rewrite.py` (11), holding the wait in `linkedin_my_profile` | on the unfixed tool, 9 failed on assertions (its 2 controls hold before and after); then 6 of 6 mutants (scratch `mutants_rw.py`): the wait removed, the address not read again, the signed-out check not run again, the page read before the wait, the wait's word not reported, a sleep of its own in place of the shared wait |
| `tests/test_my_experience_entries_on_the_tracked_skeletons.py` (14), holding `dom.read_profile_detail_entries` on `tests/fixtures/live11/in_me_experience.html` and `live12`, with the section word, one synthetic form id per entry and a synthetic role planted | 3 of 3 mutants of the shipped reader (scratch `mutants_d4.py`): the entry pattern off by one word, the entry named by its last line, the count taken from the readable names; as tracked, the reader counts 0, and the count follows the plant (2 planted, 2 counted; another section's word, 0) |
| `tests/test_ai_generation_first_fire_is_measured.py` (13), holding `ai_generation_change`: the change, the skeleton, the bounded wait and the page-side quota rule, on a constructed pair from `tests/fixtures/job_detail_hydrated.html` with synthetic text planted | 8 of 8 mutants caught by a FAILED test (scratch `mutants_gen.py`): the diff twice (every segment new; a set, not a multiset), the bound, the stability window, the skeleton keeping the text, the skeleton keeping every attribute value, the text bound, the shown-limit refusal; the wait runs on a fake clock whose read refuses to run past a cap, so a bound-less wait fails rather than hangs |

### 129.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/build30/`): `probe_n104.py` and `probe_n104_tree.py`
(the capture's structure, by shape), `probe_d4.py` and `probe_d4_text.py` (the experience reader on the
skeletons, counts only), `counts_n104.py`, `bank30_n104.py`, `pins30.py`, and the five
mutant runners above, each restoring its target byte for byte after every run.

## 130. A GENERATION OPENS ITS OWN DOOR, NEVER THE READ DOOR; ITS GATES REFUSE BEFORE ANYTHING LOADS; A QUOTA READING NAMES WHAT IT SEARCHED, NEVER A LIMIT IT DID NOT READ (build31, 2026-11-29)

Lane build31 built the AI generations' WRITE half on build30's address half and measurement: the
family's own flag, the GO and its cap, the ledger, the preview's readings and the fire
(`linkedin_server/ai_generation_write.py`), and THE BOUNDARY CHANGE -- the write class, four specs
in the grant table, `writes.assert_generation_url` and the browser's one door swap
(`goto(generation_of=<grant>)`), the four tools -- with `J 78`, `J 116` to `J 120`, `J 126` and
`P S2` banked GAP -> COVERED-UNFIRED, never fired. The record is `_audit/2026-11-29-build31.md`.
Section number 130: the next free one, since the brief names none.

    A WRITE WHOSE ADDRESS THE READ DOOR REFUSES GETS A DOOR OF ITS OWN,
    NARROWER THAN THE WRITE DOOR IT WRAPS, AND THE READ DOOR STAYS
    BYTE-IDENTICAL. A GATE THAT CAN REFUSE BEFORE A SESSION OPENS DOES.

### 130.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_ai_generation_boundary.py` (49), holding the four specs, the class, the generation door, the browser's door swap, the census of its one caller, the fire's own door check before its load, and default-deny at the tool, the preview, `mint` and `perform` | on the parent commit, 39 failed and 7 passed (the read door's refusals and two censuses already true); then 13 of 13 mutants caught by a FAILED test, 0 by ERROR (scratch `mutants_boundary.json`, `mutants_boundary2.json`): the door opening for any write's grant, for an unredeemed grant; the browser swapping the door and checking nothing, never swapping, taking two doors at once; `mint`, the tool and the preview skipping the family's gates; `perform` sending a generation down the press path; the class made outward; a spec excusing a forbidden word; the fire loading without its door check; `perform`'s path skipping the write door |
| `tests/test_ai_generation_write.py` (72), holding `ai_generation_write`: the closed tables, the flag, the GO, the cap, the ledger line, the two preview readings on the tracked captures (the posting's urn planted back), the landing, the fire over a fake navigator on a fake clock, and `ai_generation_change.tree_from_html` pinned equal to `OVERLAY_TREE_JS` on five pages | the file cannot import the module on the base; then 19 of 19 mutants caught by a FAILED test, 0 by ERROR (scratch `mutants_write_half.json`) -- one, the document parse walking scripts and styles, SURVIVED first, because neither tracked capture carries a script or a style, and the skipped-kinds page was added for it |
| `tests/test_ai_generation_first_fire_is_measured.py` (16), the quota wording now: what was searched for, where, and what matched, no boolean | 6 of its 16 failed on the base (the rewritten quota tests); then 4 of 4 mutants caught (scratch `mutants_quota.json`): any match refusing, any shown segment read as a limit state, the old `limit_reached` put back, what was searched for dropped |
| `tests/test_readonly_boundary_invariant.py`, its section THE GENERATION DOOR (7 of the file's 23), pinned on the team lead's ruling: `GENERATION_DOOR_PINNED`, the digests of `writes.assert_generation_url` and of `browser.LinkedInBrowser.goto`'s door-selection statement (comments removed by the tokenizer, so a remark moves nothing), the chain's place before the load, and two controls | the lead's own test, red first: 6 of 6 one-token mutants of the live door caught by a FAILED pin test, 0 by ERROR (scratch `mutants_door_pin.json`) -- the redemption check, the door's call of the write door, the swap's one-door check, the swap calling the write door instead, the read door's branch, the swap's test inverted; the control mutant, a comment inside the door, SURVIVED, as it must. The order test FAILED on a load inserted above the chain, a mutant the digest test passes (scratch `mutants_door_order.json`) |

### 130.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/build31/`): `mutate.py` (the mutant runner: one exact
snippet per mutant, newline-aware, the target restored byte for byte, a mutant caught only by a
FAILED test), `edit.py` (a newline-aware snippet editor that refuses an unexpected count),
`carry_overlay_js.py`, `splice_section3.py` and `append_door_pin.py` (one-off edits), `bank31.py` (the
banking), `pins31.py` (the re-pin from `--check`'s measured values) and `scan_corrections.py` (every line
citing a record, with the back-pointer guard's own vocabulary and window, each match placed).

## 131. A CLOSE IS CHECKED FOR A NEW DOCUMENT AT EVERY POINT IT READS, EACH POINT TESTED BY A CASE THAT REACHES ONLY IT, AND A PIN COVERS WHAT THE RUNNER IMPORTS (live-s13, 2026-11-29)

The live lane built these for session 14c-quater's runner, r4 (the main checkout's gitignored
`_state/live-runner/s14c/`), and harvested review14cq's QR1 into them at the close-out, as the GO
ordered. Each is named by its sha256 (short), so a changed copy shows. None of them loads LinkedIn. The
gate's slices drive the runner's real code in a local headless Chromium, with every request aborted and
every `linkedin.com` address fulfilled from a synthetic page. The pins verifier imports the runner in a
child process, with no browser. The record is `_audit/2026-11-27-live-session-14.md`, sections 16 and 17.

    A CHECK THAT GUARDS A READ AT SEVERAL POINTS IS TESTED BY A CASE THAT
    REACHES EACH POINT ALONE: A READ THAT RAISES, AND A READ THAT RETURNS
    OVER A NEW DOCUMENT. A PIN OVER A RUNNER COVERS EVERY MODULE IT IMPORTS,
    FOUND BY IMPORTING IT, AND READS FALSE BY NAME.

### 131.1 THE ENTRIES

| path, in `_state/live-runner/s14c/` | sha256 | what it measures | shown failing by |
|---|---|---|---|
| `gate_checks_s14c.py`, slice q29 (`S14B_GATE_SLICE=q29`): Q29a to Q29h and QA1 to QA5 | `36a30f05598ee3c1` | lesson 29's fix: a document during a close, between a press and its close, or late for its own press (Q29a to Q29d, Q29f and Q29h), with Q29g as the control; the stop record (Q29e); `alert_state`'s reader and veto, on 14c-ter's real skeleton and on synthetic managers (QA1 to QA5) | on r3: 1 of 13, the control only. On a mutant of r4 with no document count: Q29b and Q29d (the record, 16.2). On review14cq's M2, r4 with `close_all`'s checks before and after the read removed: Q29h alone, `escape_1` over a reloaded page (17.8) |
| `verify_pins_s14c_r4.py`, with `closure_s14c_r4.py` and `pins_s14c_r4.py` | `079d03bc70893951`, `6de90a4d02f6e05b` and `e0e56b9e0f218c3c` | the live16 pins: 14c's keys, the r4 kit by file (17), the alerts baseline, the hashing key, and the import closure (115 modules, with Python's and Playwright's versions), each key read FALSE by name | on a demo pins file: one comment line appended to an imported module read `import_closure` FALSE, naming the module; restored, ALL-MATCH True again (16.4) |

- **Q29h is review14cq's QR1**, from its `scratch/q29mine/build_gate_mine.py`: `close_all` on a flipped
  trigger whose Escape reloads the page. The trigger's stale `get_attribute` error is swallowed, so only
  the checks before and after the read can name the new document. Q29b's popup handle raises, so it
  reaches only the check after a raise.
- **The gate's bytes before the harvest** are kept beside it as `gate_checks_s14c_pre_qr1.py`
  (`340d5b5a4d82831b`). Those are the bytes the live16 pins name, so the pins no longer match the gate
  file until the next re-pin.
- **QR1's two siblings stay the review's.** QR2 and QR3 measured findings F3 and F4, which fail safe;
  they are listed for r5 or 14d (the record, 17.9).

### 131.2 THE LANE'S OWN CHECKS THAT ALSO HELD LIVE (session 14c-quater; the record, 17.3 and 17.4)

- **`alert_state`'s reader and veto (QA1 to QA5): HELD LIVE at load 21.** The veto passed the
  baseline (`070a346b`) and the hashing key (`77e297c8`). His alerts manager read 5 rows, unchanged in
  the compared classes, and the phase exited 0.
- **The stop record (Q29e): HELD LIVE at rank 30's STOP-ALL.** `stop_contact_info.json` held the kind,
  the where, and one link of class and frames (file, function and line). It held no message and no root
  path.
- **The closure pins: HELD at the GO.** ALL-MATCH True at 11:01 (the orchestrator), 11:48:19 and
  11:49:23, over 115 closure modules.
- **The window gate (W1 to W4 of slice c14): HELD LIVE 4 more times,** at phases 25 to 27 and rank 30.
  The tab read usable at the first reading, and no OS foreground was taken.

**Fired live, verdict DERIVED** (not entered): `close_opened`'s check that the page is closed ended
14c-quater at rank 30's form, as it ended 14c-bis (125.2). The skeleton at the stop equals his root's
first in 5,870 of its 5,871 lines, and the one line is an inline style. So 14d's fix for lesson 28 has
to mask what the page changes by itself (lesson 31).

### 131.3 DECLARED DISPOSABLE

- **The lane's** (the main checkout's gitignored `_state/live-runner/s14c_quater/`), each run for one
  proof the record holds:
  - `entry_e5_q.py`: 16.3's E5 refusals, asked of preflight in its own process;
  - `alert_rows_probe.py`: the reader's rows on 14c-ter's skeleton, before r4 took the reader;
  - `pins_demo.json`: 16.4's demo pins;
  - `q29h/make_m2.py`: M2, re-made from r4 for 17.8 and removed after its run;
  - `queue_cells_s14c_quater.py`: the nine queue cells (17.7).
- **Kept for the next sitting, not entered:** `cpu_sampler.ps1`, the box's CPU load once a second for a
  bounded time. It ran beside 14c-ter (516 samples) and 14c-quater (395), and it read 98% once, at
  Chrome's start, a known busy moment. It is a meter with no verdict, so it is kept, not entered.
- **The review's other instruments** stay in its folder (`_state/lane-scratch/review14cq/scratch/`), for
  the orchestrator to rule.

## 132. A RETURN TO THE FIRST STATE IS JUDGED UNDER A MASK DRAWN FROM THE STOPS' OWN PAIRS; EVERY LOAD CARRIES ITS STATUS AND ITS HEALTH, AND A STOP INSIDE A TOOL STILL ENDS THE CALL (live-s13, 2026-11-29)

The live lane built these for session 15's runner, r5 (the main checkout's gitignored
`_state/live-runner/s14c/`). Each is named by its sha256 (short), so a changed copy shows. None of them loads
LinkedIn: the gate's slices drive the runner's real code in a local headless Chromium, with every request
aborted and every `linkedin.com` address fulfilled from a synthetic page or the kept 14c-quater pair. The
record is `_audit/2026-11-27-live-session-14.md`, sections 18 and 19.

    A RETURN TO A PAGE'S FIRST STATE IS JUDGED UNDER A MASK OF ATTRIBUTE
    VALUES OF A CLOSED VOLATILE KIND, DRAWN FROM THE STOPS' OWN PAIRS, AND
    SHOWN STILL CATCHING A REAL CHANGE. EVERY LOAD CARRIES ITS HTTP STATUS
    AND A HEALTH READING ON ITS OWN LEDGER LINE, AND A STOP MET INSIDE A
    TOOL THAT SWALLOWS EXCEPTIONS STILL ENDS THE CALL.

### 132.1 THE ENTRIES

| path, in `_state/live-runner/s14c/` | sha256 | what it measures | shown failing by |
|---|---|---|---|
| `gate_checks_s14c.py`, slice r5 (`S14B_GATE_SLICE=r5`): R5a to R5y and R5z1 to R5z6 | `1cadb1b10522f3c2` | the narrow mask on 14c-quater's real pair and on planted changes; rank 30's nested close; F3 to F6 and the NIT; the session folder; the error state; the nine new lines on stubbed tools that load through the runner's meters; tonight's addresses as read addresses; the friction instruments (six limit texts, a 429 and a 999, a challenge inside a tool, the tallies, both sub-caps) | on r4: 1 of 34, the control only (the record, 18.2) |
| `closure_s14c_r5.py`, with `pins_s14c_r5.py` and `verify_pins_s14c_r5.py` | `58d54966e02b4064`, `1c1d47f35dab4705` and `564b9951179c45bc` | the live17 pins: the r5 kit (18 files) and the import closure with the three calls the live path makes, so F1's three run-time modules are pinned (121 modules) | on the final tree: one comment line appended to `tests/repo_paths.py` read `module changed: wt:tests/repo_paths.py`, ALL-MATCH False; restored, True (18.5) |

- **The mask** covers only the values of `id`, `data-testid`, inline `style` and the id-reference attributes
  the skeleton writer already shapes as ids. R5b shows a changed text node, an added element, a changed class
  and a changed label still differ under it. R5b3 shows two separate loads of his root still differ (776
  lines).
- **The check sets' named differences for live17** (the gate's F2 and its three `main_async` calls, and the
  close, table, tabs and entry-refusal sets choosing live17 for r5) are in their own files. The bytes before
  are kept as `*_pre_r5.py`.

### 132.2 THE LANE'S OWN CHECKS THAT ALSO HELD LIVE (session 15; the record, 19.2 and 19.3)

- **The nested close (R5c): HELD LIVE at rank 30.** One Escape closed the form and the overlay. The page
  against his root's first skeleton read 1 line differing byte for byte and 0 under the mask (564 values
  masked), the same difference as 14c-quater's pair. Exit 0, his root unchanged.
- **The friction instruments (R5z1 to R5z6): HELD LIVE on 17 of 17 loads.** Every load carried status 200
  and health `clean` on its ledger line, and the tallies were kept. No limit text, 429, 999, wall or
  challenge was met, so no friction stop fired. Neither sub-cap bound.
- **review15's `ledger_rows_check.py`** (`a40a8f52`, copied into the kit, C1 of the GO): HELD LIVE after
  every phase call and over the whole session, 0 findings. It is the review's instrument; its entry is the
  orchestrator's to rule.
- **The E5 proof for a fresh folder (R5p): HELD LIVE**, after 1 load.

**Fired live, verdict UNVERIFIED** (not entered): N 44's canonical-link bar. It looked for `link` only in
the dicts directly inside a list, and the followers carry it in `member.link`, so it read 0 links and did
not run (lesson 35). Its stubs had put `link` at the top of each record, which is why it passed offline.

### 132.3 DECLARED DISPOSABLE

- **The lane's** (the main checkout's gitignored `_state/live-runner/s15/`), each run for one proof the
  record holds:
  - `preflight_s15.py`: the account, live17's rows and the duplicate address;
  - `call.sh`: one phase call and C1 after it;
  - `tally_semantics.py`: the tally's kinds and R5's sub-cap on page rows (19.5);
  - `queue_cells_s15.py`: the four queue cells (19.6);
  - `fix_r5_detect.py`, `gate_r5_dir.py` and `gate_friction.py`: one edit each to the check sets.
- **Kept, not entered:** `cpu_sampler.ps1` (in `s14c_quater/`), the box's CPU load once a second. It ran
  beside session 15 (638 samples, mean 20.7%).

## 133. A SITTING'S TALLIES SAY WHAT THEY HOLD, AND THE ACCOUNT WINDOW IS A BOUNDED PARAMETER OF ONE NAMED SITTING (live-s13, 2026-11-29)

The live lane built these for session 16's runner, r6 (the main checkout's gitignored
`_state/live-runner/s14c/`). Each is named by its sha256 (short), so a changed copy shows. None of them loads
LinkedIn: the gate's slice drives the runner's real code in a local headless Chromium, with every request
aborted and every `linkedin.com` address fulfilled from a synthetic page. The record is
`_audit/2026-11-27-live-session-14.md`, sections 20 and 21.

    A SITTING'S TALLIES NAME WHAT THEY HOLD, WRITE EVERY KEY, AND START AT
    ZERO FOR EACH SITTING. THE ACCOUNT WINDOW IS A BOUNDED PARAMETER: 40 BY
    DEFAULT, 60 ONLY FOR THE SITTING THE GO NAMES AND ONLY UNTIL ITS END TIME,
    AND ANY OTHER VALUE IS REFUSED BEFORE ANY CONTACT.

### 133.1 THE ENTRIES

| path, in `_state/live-runner/s14c/` | sha256 | what it measures | shown failing by |
|---|---|---|---|
| `gate_checks_s14c.py`, slice r6 (`S14B_GATE_SLICE=r6`): R6a to R6n | `7405e149b09342c8` | the tallies' `pages` word, every key written, and the per-sitting rotation; one walker for every bar (N 44's `member.link`); the envelope facts three levels down; a navigation that raises inside a tool, STOP-ALL `navigation_raised`; the bounded account window; the seven settings lines and the purchase history's landing | on r5: 12 of 14 red, the 2 controls passing (record 20.2) |
| `pins_s14c_r6.py` and `verify_pins_s14c_r6.py` | `386a9b2a9705dc22` and `fdf3213588fd99ae` | the live17 pins: the r6 kit (19 files, review15's checker among them), rank 71's items file, and the import closure (121 modules) | on a demo pins file: one comment line appended to `tests/repo_paths.py` read `module changed`, ALL-MATCH False; restored, True (record 20.5) |

- **The window** is raised only by `flag_on --item account_window=60 --item sitting=session-16`. R6k shows
  60 without the sitting, 60 for another sitting, and 61 each refused with no flag raised. R6n shows the raise
  refused after its end time, and a flag that still carries it read as 40.
- **The verifier's named difference:** a pins file without the items-file pin also reads True under
  `verify_pins_s14c_r5.py`, so the GO named this verifier by its hash (C4).

### 133.2 THE LANE'S OWN CHECKS THAT ALSO HELD LIVE (session 16; the record, 21.2 and 21.5)

- **The tallies (R6a): HELD LIVE.** The sitting's tallies read pages 6 and every other key 0. Session 15's
  were kept beside them at the flag, as `tallies-before-20261129-172855.json`.
- **The bounded window (R6j to R6n): HELD LIVE.** The one `flag_on` raised it for `session-16`, and the
  runner's own reading was "account ledger 38 of 60", equal to the lane's own count of the store. The account
  reached 44, past the pipeline's 40, with every load metered. After `flag_off` the reading was "of 40" again.
- **review15's `ledger_rows_check.py`** (`a40a8f52`, C5 of the GO): HELD LIVE after every phase call, 0
  findings. It is the review's instrument; its entry is the orchestrator's to rule.
- **132's friction instruments: HELD LIVE on 6 of 6 loads.** Every load carried status 200 and health
  `clean` on its ledger line.
- **Not met live, so not shown live:** R6e's `navigation_raised` (no navigation raised); R6c's walker and
  R6d's facts (no tool line ran); R6g to R6i (the purchase history was dropped, C1).

### 133.3 DECLARED DISPOSABLE

- **The lane's** (the main checkout's gitignored `_state/live-runner/s16/`), each run for one proof the
  record holds:
  - `preflight_s16.py`: the runner's own account reading beside the lane's own parse of the store (C3, C7);
  - `call.sh`: one phase call and C1 after it;
  - `procs.ps1`: the box's python and node processes and its CPU load;
  - `queue_cells_s16.py`: the six queue cells (21.6);
  - `unpatch_gate_r7.py`: the gate's r7 edits reversed, written only on the r6-era hash (21, FIRST);
  - `entry_e5_s16.py`, `gate_r6.py` and `gate_r6_raise.py`: the prep's proofs (20.3).
- **Not entered here:** r7's slice and its five mutants (`gate_checks_s14c_r7.py`, `s16/mutants_r7.py`).
  They wait for r7's own review.

## 134. A WRAPPER COUNTS EVERY DOOR THE BROWSER HAS; A DOOR ASKS ITS OWN GATES, BUT NEVER A CAP ITS CALLER HAS SPENT; A CAP OUTLIVES A RESTART ONLY ON DISK; A READING BESIDE GENERATED TEXT LEAVES IT OUT (build31b, 2026-11-29)

Lane build31b closed the code-side findings of review31's LANDABLE review of lane build31 (F4, F1, F2,
F3), each red first in its own commit: the tracked live harness counts an AI generation's load as a door;
the generation door asks the writes flag, the family's flag and the GO itself, its digest deliberately
re-pinned; the cap counts one persistent ledger per sitting; the quota reading after the wait leaves the
generated text out. review31's warm re-check then found the preview broken (B1) and two limits of the cap
(G1, G2), fixed in a second round: every generation preview renders again, the GO names its sitting and the
grant carries it, and the ledger's root is the user's. The record is `_audit/2026-11-29-build31b.md`.
Section number 134, as the team lead allocated it: written as 132, the next free one then; master's session
15 close-out took 132 and session 16's took 133, and the tracked resolver refused each repeat at a merge.

    A DOOR IS ONLY AS NARROW AS WHAT IT ASKS ITSELF. A COUNT THAT MUST
    SURVIVE A RESTART IS A FILE. A READING TAKEN BESIDE TEXT A MODEL
    WROTE SAYS WHICH TEXT IT LEFT OUT.

### 134.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_live_lane_session_2_harness.py`, its section THE FOURTH DOOR (6): the real `LinkedInBrowser.goto` behind `counted_goto` over a page that loads nothing -- one generation load is one ledger line, the ceiling refuses it before the page, it waits out the gap -- and the structural check that every keyword door of `goto` is in `counted_goto`'s predicate | all 6 failed on the parent (the load made with the ledger empty); then 3 of 3 mutants caught by a FAILED test, 0 by ERROR (scratch `mutants_f4.json`): the clause dropped, tested `is True`, read under another keyword |
| `tests/test_ai_generation_boundary.py`, its section 4b (the door asks the flags and the GO): a hand-built grant refused without each gate and with none, the browser loading nothing on one, a GO for another target or feature refused, no refusal quoting the GO, the door NOT asking the cap, a fire through the real browser still making its one load; and every older door case given the door's gates | 25 new cases failed on the parent door, and the door's digest pin failed on the old digest before the deliberate re-pin; then 6 of 6 mutants caught (scratch `mutants_f1.json`): the writes flag dropped, `go_refusal` dropped, its flag dropped, its GO's naming dropped, the cap asked, the test inverted |
| `tests/test_ai_generation_cap_outlives_a_restart.py` (31): the cap across a REAL restart (a fresh process, the same environment and state directory), another sitting's own cap, the sitting's closed shape, a fire's one line on disk with its outcome, an unreadable ledger and a held lock refusing, no test writing the real ledger | 24 of 31 failed on the parent (the fresh process admitted the second fire); then 10 of 10 mutants caught (scratch `mutants_f2.json`): no persist, nothing counted, the per-feature cap dropped, the per-sitting cap off by one, an unreadable line read past, a held lock ignored, the shape unchecked, the sitting unasked, the outcome unwritten, the real directory discarded |
| `tests/test_ai_generation_first_fire_is_measured.py`, its section 1b (6, constructed trees, no page): a draft saying a limit was reached reads nothing, a draft's numbers read no figures, the reading says what it left out, a counter and a limit phrase drawn before the generation still read after it, a repeated counter left out once | 5 of 6 failed on the parent (the counter control passed, as it must); then 5 of 5 mutants caught (scratch `mutants_f3.json`): the whole tree read, only the draft read, nothing left out, a set for the multiset, the wording reverted |

| `tests/test_ai_generation_write.py`, its section 6 (B1): the preview's success path for EVERY action end to end through `writes.preview` -- one load, one grant, its token handed back, the generation block with the sitting's cap -- the spent places counted, and the two ordering cases: a block that cannot resolve loads nothing and mints nothing, a block that fails after the load mints nothing | all 7 failed on the parent, five of them on B1's own `NameError`; then 5 of 5 mutants caught (scratch `mutants_b1.json`): a deleted name read again, nothing resolved before the load, the block built after mint, the spent places uncounted, the sitting dropped |
| `tests/test_no_package_function_reads_an_unbound_global.py` (3), review31's `undefined_names.py` made standing: by the interpreter's symbol tables, no function or class scope in `linkedin_server/` reads a global its module never binds | 1 hit on the head that had B1 (`preview_block`'s `_LEDGER`, measured on that head's file), 0 after; its control finds a planted B1 and passes a bound name, a builtin and a declared global; and B1's mutant FAILED it |
| `tests/test_ai_generation_boundary.py`, its section 7 (D1, review31's third pass): the server instructions and the generation tools' docstring name the GO's `sitting:<id>` entry and "per sitting", and none says "per process" | failed on the parent's text, "two per process" in the instructions |
| `tests/test_ai_generation_cap_outlives_a_restart.py`, its sections 4 (G1) and 5 (G2): the GO naming its sitting, a variable beside it binding nothing, two sittings refused, a grant refused under another sitting and fired in its own; two state directories holding one cap, the root the user's, a device-named sitting a plain file name | sections 4 and 5 failed 7 of 7 and 3 of 3 on their parents; then 5 of 5 and 4 of 4 mutants caught (scratch `mutants_g1.json`, `mutants_g2.json`) |

### 134.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/build31b/`): `mutate.py` (build31's mutant runner, pointed
at this worktree: one exact snippet per mutant, newline-aware, the target restored byte for byte, a mutant
caught only by a FAILED test), `scan_corrections.py` (the back-pointer guard's own functions over the
worktree -- candidate pairs, marker pairs, malformed markers -- without running its file), `unbound_probe.py`
(the symbol-table probe the standing check grew from) and the one-off edit scripts.

## 135. A SUGGESTION IS WHAT A PAGE DRAWS BEYOND ITS MEASURED FIXED WORDS; A REACH IS THE GROUP'S OWN MEMBER VIEW, BY WHOLE SEGMENTS; A RECOMMENDATION IS READ OFF A TRACKED COPY OF A REAL CAPTURE, ITS IDS PLANTED (build32, 2026-11-29)

Lane build32 built four READ rows: the AI job search's suggested filters (`J 16`), the group page's
positive branch (`N 175`), and the groups and events LinkedIn recommends (`N 162`, `N 180`). The
record is `_audit/2026-11-29-build32.md`.

    A CLOSED LIST IS MEASURED ON EVERY LOAD ON RECORD; A PATH IS MATCHED
    BY WHOLE SEGMENTS AGAINST THE CALLER'S OWN DIGITS; A TRACKED COPY IS
    THE LIVE HARNESS'S OWN REDUCTION, CHECKED AS A POSITIVE ALPHABET.

### 135.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_ai_search_suggested_filters.py` (12), holding `job_search_route._suggested_filters` and the search's `suggested_filters` on `tests/fixtures/ai_search/jobs_search_ai.html` | 12 failed on the base; then 7 of 7 mutants caught by a FAILED test (scratch `mutants_j16.py`): the dropdown exclusion, the label cross-check, `Under 10 applicants` off the fixed list, the bar scoping, `applied`, the two copies read as two, the trim |
| `tests/test_group_page_member_view.py` (42), holding `group_page.member_view_links` and the `member_view` branch over the three tracked group captures, the id planted | 40 failed on the base; then 7 of 7 mutants caught by a FAILED test (scratch `mutants_n175.py`): containment for whole segments, the digit check, the leading-slash rule, the query kept, the branch off, the link withheld, the tool passing 0. The full matrix's py3.10 cell found a stdlib function imported by name in the module (record section 4.6); the reader now uses no URL parser |
| `tests/test_suggested_groups.py` (26) and `tests/test_recommended_events.py` (18), holding `recommendation_cards` and its two tools on `tests/fixtures/rc/` | each reader removed fails its file; 13 of 13 mutants caught by a FAILED test (scratch `mutants_recs.py`), after two tests were added for the two that first SURVIVED (a section's scoping, the events one-title rule) |
| `tests/test_newsletter_titles.py` (23), holding `newsletters.subscription_titles`, `people_data.NewsletterResult` and `linkedin_newsletter_titles` on `tests/fixtures/rc/newsletter_subscriptions.html` | the reader removed fails its file; 9 of 9 mutants caught by a FAILED test (scratch `mutants_n57.py`): the admitted shape, the no-paragraph skip, the cap, the heading control, the record's root, the record's text fields, the tool's two badge refusals |
| `scripts/_build_rc_skeletons.py`, writing the tracked copies through `skeleton_of` and `tracked_copy`, a copy's own path words kept for that reduction alone | its `verify` refuses four planted values (a name in a text, a slug in a link, a keyed shape, an unlisted attribute) and passes all three committed copies (`test_suggested_groups.py`) |

### 135.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/build32/`, gitignored): `probe_shapes.py`,
`probe_filters.py` and `probe_tree.py` (structure and keyed-shape readings; no word printed), the four
mutant runners above (each restoring its target byte for byte), and the banking helpers `bank32_lib.py`,
`bank32_j16.py`, `bank32_n175.py`, `bank32_recs.py`, `bank32_n57.py` and `pins32.py`.

## 136. A DELETE WHOSE CAPTURE HAS NOT LANDED LOADS NOTHING; ITS RECEIPT IS A DIFFERENTIAL OR NOTHING; A CONFIRM IS ANSWERED ONLY WHEN CLASSIFIED; A SCHEDULED TEST POST CARRIES ITS DEADLINE AS A DATED LINE (deletes33, 2026-11-29)

Lane deletes33 built:
- the six deletes his census ask needs, as sanctioned writes that cannot perform until their captures
  land (`M C19`, `M C31`, `M C17`, `M C22`, `M M12` and `M C12`'s inverse);
- the differential their receipts will read by;
- the classifier of the one confirmation the post's and the comment's delete may answer;
- the deadline check of the one test post that may be scheduled before its delete exists.

No row moved. The record is `_audit/2026-11-29-deletes33.md`.

    A REFUSAL THAT LOADED A PAGE HAS SPENT IT; AN ABSENCE PROVES A
    DELETION ONLY BESIDE A PRESENCE THE SAME READER SAW; A DIALOG NOBODY
    HAS SEEN IS ANSWERED ONLY IF IT IS EXACTLY THE ONE THE RULE DESCRIBES;
    A DEADLINE NOBODY CAN READ IS A DEADLINE NOBODY IS HOLDING.

### 136.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_delete_writes.py` (44), holding `writes.capture_pending_gate`, `writes.CAPTURE_PENDING`, the six specs and the tool door `server._write_tool` | 20 of 44 fail with the gate answering `None` (the mutant `mutant_no_gate.py`, re-measured at the lane CI fix pass; 19 of 43 at the first build): every preview, tool-door and token case, and the thread-id shape; and, in the file, `test_without_the_gate_the_preview_reaches_observe` empties the table and shows the preview falling through to `observe` |
| `tests/test_delete_receipts.py` (49), holding `delete_receipts.Reading`, `verdict`, `before_refusal` and the six `RECEIPT_PLANS` | the collection failed on the base (no module); seven weaker receipts planted in the file (absence alone, freshness ignored, a blind reader read as absent, a doubled target accepted, and, from the cold review's F3, completeness ignored, the surface ignored, a stale before-reading) each disagree with the shipped verdict; the mutant `stale_ok` fails 2 of 49; review33c's P4 read True on 4 of 4 non-deletions at the head review33c read, and its four cases are rows here |
| `scripts/check_scheduled_test_posts.py` and `linkedin_server/schedule_window.py`, held by `tests/test_schedule_window.py` (116) | the collection failed on the base; with both refusals answering `None` (the mutant `no_window`) 8 of 116 fail (8 of 94 before W-BIS); the script exits 1 on a planted bad line and on each of the 8 near-misses, and 2 on a planted overdue post; with the modules of the head review33c read swapped back in, 36 of 70 fail (the cold review's F2 and F4: the near-misses, the late delete, the summary under `--no-overdue`, Unicode digits, the offset, aware instants, one canonical slot); and with the landed module, 21 rows of the warm re-read failed (W2's 10 further near-miss spellings, silent through the parser and the script, and W3's deleted date ahead of today); and with the W round's module, before W-BIS's W2b, 17 rows failed -- review33c's 5 P5x spellings with their key or date half off, silent through the parser and the script, and 7 format characters inside the words or a key -- while its 4 controls held; the format characters not folded fails 9, the key half strict again fails 8 |
| `tests/test_outward_classes.py` (20), its `write_action` rule and the four new records | 14 of 20 failed on the base (no field, no records); then the rule fired on all six records until their writes existed; the plant `write_action='set_nothing_deleted'` fires it |
| `tests/test_delete_confirm.py` (325), holding `delete_confirm.read_dialogs`, `classify` and `narrow_record` on synthetic dialogs (DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM), rebuilt as an allow-list of the exact shape on the cold review's F1 | the collection failed on the first base; on the classifier of the head review33c read, 96 of 167 rows failed: review33c's 20 must-refuse dialogs (all 20 answered), and the taxonomy rows -- 24 of 29 ARIA widget roles, 12 of 22 input types, 27 of 28 interactive elements, 4 of 6 interactive attributes, 9 of 10 shape breaks -- while its 13 controls held; and on that rebuilt classifier, before the ruling DIALOG-COUNTS-WHEN-DRAWN (the cold review's F9), 114 of 291 rows failed -- every tracked fixture holding a closed `<dialog>` (104 of 104: cutting the closed dialogs out moved the count), his own post's new-markup capture, 7 of 9 dialogs that are not drawn, and the controls K23 and K24 -- while a second open or visible dialog refused on both sides; and on the landed classifier, before the warm re-read's W4, W5 and W6, 11 rows failed -- a dialog aria-hidden on itself with a heading (E1, E4), four duplicate-attribute cases and the first-wins read, three screen-reader twins, and a face with no twin; and on the W round's classifier, before W-BIS's W6a and W6b, 4 rows failed -- T10, T21 and T22 refused, and T11 answered where T12 refused -- while a face only, the exact twins, and Dismiss and Close named by a visually-hidden label held; the twin path widened back to any face span fails 3, a hidden-only label not read as a name fails 4; the mutant `loose_confirm` fails 154 of 325 (148 of 314 before W-BIS) |
| `tests/test_perform_admits_only_a_live_handed_out_grant.py` (982), holding `writes.perform`'s grant gates, `consume`'s registry and `mint`'s supersede, over EVERY action in `PERFORMABLE` (the cold review's F5) | with `writes.py` of the head review33c read swapped back in, 245 of 285 fail -- G1 (a grant held past its life), G2 (built by hand, and a copy of a handed-out one), G3 (two previews, and a preview after redemption) and the capture-pending door, 40 of 40 each, and 5 single rows -- while the 40 controls, a grant granted properly reaching the trapped load, pass on both sides; and with the LANDED `writes.py` (the warm re-read's W1), a handed-out grant REWRITTEN reached the load: its target 25 of 25, its action 28 of 28, its clock 40 of 40 -- time is moved on `writes._clock`, never on a grant field; and with the W round's `writes.py` (W-BIS's W1b), 164 rows failed by assertion while its 89 controls held -- a target of a lying `str` subclass 25 of 25, the observation swapped 40 of 40, the preview rewritten 40 of 40, the sitting rewritten and the observation swapped through the REAL fire with `_reserve` trapped 4 of 4 each, the quota emptied in place 4 of 4, the act handed the caller's own object 40 of 40, the approved digest changed in place, a target of a lying type redeemed, and a minted time of a lying `float` and a sitting of a lying `str` set before consume (1 and 4); the identity compare removed fails 206, the view reading the live observation 44, the live preview 41, the exact-type checks removed 6 (on the 673); and with the W-BIS head's `writes.py` and `ai_generation_write.py` (W1c and the addendum's W1d, W1e, B and C), 194 rows failed by assertion while 74 controls held -- a minted time moved forward 40 of 40, a sitting moved to the new GO's 4 of 4, a preview written outside the door 40 of 40, a change in place before consume 40 of 40, the quota emptied in place 4 of 4, a class swapped after consume taking a sibling's spec 28 of 28 and one swapped before consume 28 of 28, the generation fire called directly 4 of 4, the freeze keeping a self-copying value 3 ways, and two syntax pins (the one writer of a preview, the one writer of the mint registry) and a third (no spec read after the view swap without being bound again); on the 941, the mint freeze taken at consume fails 129, consume's compare dropped 84, a door-skipped preview let through 40, the preview written around the door 1 (and 5 and 1 in two other files), the holder's exact class unchecked 56, the spec not retaken 1, the fire asking no registration 4, the deep-copy fallback restored 2; the identity compare removed now fails 206, the live observation 89, the live preview 81, the exact-type checks removed 34; and with the merged head's `writes.py` (review33c's W1c-1), 41 rows failed by assertion -- a second door call was not refused, and on every performable write the second call recorded a second preview, 40 of 40 -- while the door's once-only flag unchecked fails 41 |
| `.github/workflows/deadline-check.yml`, held by `tests/test_the_deadline_check_runs_daily.py` (7): the daily, master-only run of the deadline check with its alarm on (ruling DEADLINE-CHECK-RUNS-DAILY, the cold review's F2 (b)) | with no workflow, 6 of 7 failed; each line its seed step plants turns the same check red (the overdue seed exits 2, the near-miss seed exits 1); the red run ON GITHUB is owed once it lands on master, a dispatch with `seed=overdue`, before S-1 |
| `tests/test_opaque_targets.py` (15), the house's opaque-target rule, its selection extended by lane deletes33 to every composite kind whose subject is the item (the cold review's F8) | the selection before held 4 of the 5 performable writes whose item is opaque (`comment_on_item` was outside it); a planted permissive pattern on `comment_on_item` is caught, and `set_comment_deleted` armed with an address is checked: a strict pattern admits no garbage, a permissive one is named |

### 136.2 DECLARED DISPOSABLE

The lane's scratch tools (`_state/lane-scratch/deletes33/`, gitignored): the two mutant plugins
`mutant_no_gate.py` and `mutant_rules.py` (each a pytest plugin patching one function for one run,
nothing written), and the commit message files.

Also disposable, each a one-off over this branch:
- `modal_census.py` counts what the tracked fixtures' modals draw, by structure only; it measured the
  347 `tabindex` attributes (307 of them -1) the rebuilt classifier allows -1 on.
- `f5_controls.py` printed what each performable write's control did under the F5 traps, which found
  the harness's placeholder item that the write door's pattern refuses.
- `l5_plan.py` and `script_plan.py` print the impact gate's own `impact_set` for one path. They
  traced the lane-l5 plan's 223 (section 16.8 of the record, cause 4); the shipped instrument is
  the gate's test, which caught it.
- `i8_over_diff.py` runs review17c's I8 tool over this lane's diff. That tool, imported read-only,
  runs its own selftest first.
- `shorten_urns.py` and `resolve_register.py` are literal edits, each made once.

W-BIS added these, each disposable and run over this branch only (record section 20):
- `mutant_w1b.py`, a third mutant plugin, and `mutants_wbis.py`, which runs the round's mutants
  serially. Its source mutants rewrite one module for one run and restore its bytes, checked.
- `swap_run.py` runs selected rows with a saved base copy of one module swapped in, the red-first
  method, and restores the head's bytes, checked.
- `w1b_reads.py` lists, by AST from `writes.perform` down, every grant field and key the act reads.
  It gave 9 fields where W1 froze 3.
- `w6_price.py` sets every captured button in three slots under three versions of the classifier,
  and counts verdicts and READING PATHS. The verdicts never moved; the reading paths told W6's 744
  twin-path buttons from W6a's 149.
- `p10_three.py` runs review33c's P10 case table unchanged under each of the three versions.
- `w2b_fp_count.py` counts, with the base rule and the head's, the record lines either rule reads.
- `probe_premint.py` measured the VALUE channel left open from mint to consume. Its two cases are
  rows of the F5 file since W1c.

W1c added these, each disposable and run over this branch only (record section 21):
- `p13_driver.py` runs review33c's P13 unchanged, part by part, so that one part that raises does
  not hide the others;
- `w1e_tests_edit.py` routed the 17 direct calls of the generation fire, in three test files,
  through the seam that registers the view, keeping each file's line endings;
- `swap_run.py` now swaps several modules at once, for a red that needs two of them.

## 137. A DIGEST OF A NEEDLE IS A SPELLING THE WORDLIST CANNOT HOLD; EVERY READER OF THE KEY ASKS ONE BUILDER WHETHER A HEX RUN BEGINS ONE; A PUSH IS JUDGED ON WHAT IT WOULD NEWLY PUBLISH (identity-i8, 2026-11-30)

Lane identity-i8 put review17c's I8 into five places:

- the pre-commit identity gate;
- the pre-push gate;
- both shipped sweeps;
- the visibility tool's open.

The trigger was finding M2: an unkeyed sha256 prefix of a real name, on a public `ci/` ref. No census
row moved. The record is `_audit/2026-11-30-identity-i8.md`.

    A DIGEST SHARES NO LETTER WITH ITS VALUE AND STILL NAMES THE PERSON;
    THE GUARD THAT HOLDS THE KEY CAN COMPUTE IT; A RUN IS JUDGED WHOLE,
    SO A SHA IS NEVER A NEEDLE; A PUSH IS READ FOR WHAT IT WOULD NEWLY
    PUBLISH, ITS MESSAGES AND NAMES INCLUDED.

### 137.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `scripts/identity_digests.py`, the one builder (19 forms; sha256, sha1, md5; floor 8), held by `tests/test_a_needle_digest_is_refused.py` (82) | each drop-an-algorithm mutant fails 19 of 57; each of the 19 drop-a-form mutants fails 4 of 58; raising the floor to 9 fails 59 of 71; `mask` returning the raw line fails 11 of 82; a case-sensitive lookup fails 1. All by FAILED, 0 errors. The floor's first test planted at the builder's own floor, and the floor mutant SURVIVED (0 of 69 failed); it was fixed by pinning `FLOOR = 8` in the test |
| the digest half of `scripts/pre_commit_identity_gate.py` (staged content and staged path names) | against master's gate both refusal cases FAIL (it exits 0); the mutants "no content scan" and "no path-name scan" fail 1 each |
| the digest half of `scripts/sweep_tracked_for_identity.py` (tracked files and path names), and its `load_values()` | against master's sweep the planted case FAILS; three mutants fail 1 each: the half off, a raw path in an exact hit, a raw `--show` line |
| the digest half of `scripts/sweep_blobs_for_identity.py`, in the exact half's line format, and `digest_sweep_new_objects` | against master's sweep the planted case and the `digests=False` case FAIL; two mutants fail 1 each: digest hits dropped, a raw path in an exact hit. The two readers' hit-line patterns, `sweep_new_only.py`'s and the visibility tool's, are copied into the test as contracts |
| the digest clause of `scripts/pre_push_ref_gate.py`: new objects against `--remotes=<remote>`; content, tree names, and commit and tag text; master and `ci/`; not lifted by the ref override | against master's gate every planted push is allowed, and each case FAILS. Five mutants: judged against nothing (the already-public case fails), the override lifting it, master skipped (fails 6 of 8), no tree names, no commits; each other one fails 1 |
| `tests/test_digests.py` in the orchestrator's visibility tool (12), with the tool's mutants D01 to D08 (its README, "Verification record, v2.3") | against the v2.2 pin, 10 of 12 FAIL. The 2 content cases pass, because the shipped sweep's digest hits already reach v2.2. D01 to D08 are each KILLED by FAILED, and all 139 of the tool's mutants are killed on the minted copy `tested-6c5069b3e7a2` |

### 137.2 DECLARED DISPOSABLE

The lane's scratch tools, in `_state/lane-scratch/identity-i8/probes/` (gitignored):

- `p03_census.py`, the census (section 1.3 of the record): every object in the store, classed by
  master, refs and store, in hex and base64 modes. It was shown failing: it found M2's token in the two
  unreachable record versions. It is a one-off; the recurring readings are the shipped sweeps and the
  push clause.
- `p04_b64_control.py`, the base64 reading's in-memory red: 6 of 6 plants found, the clean case not.
- `run_mutants.py` (restores each file by sha256), `stage_commits.py` and `apply_stage.py`: the
  mutant runner, and the per-commit staging with its applier.
- `p01`, `p02` and `p05` to `p09`: the key's structure as counts, the `load_wordlist` equality, the
  forms' uniqueness, the escape rewrite, and the three cost readings.
- `ident_i8.py`: a copy of hygiene31's scoped identity runner.

## 138. AN INVERSE IS BUILT BEFORE ITS FORWARD WRITE FIRES; A WRITE WHOSE SURFACE NOTHING HOLDS SHIPS REFUSING, AS A PAIR; AN ALERT'S PLACE IS MATCHED EXACTLY OR NOT AT ALL (deletes33's Round T, 2026-11-30)

Lane deletes33's Round T built four items on the team lead's two notes:

- T1, `linkedin_unsave_post`, the inverse of the save;
- T2, `linkedin_mark_not_interested_and_undo`, the hide and its undo as one act;
- T3, the company-Page job alert pair, refusing;
- T4, an alert's place: read, matched exactly before an unset, and composed by id and held.

`M C37` moved GAP to COVERED-UNFIRED; no other row moved. The record is
`_audit/2026-11-30-deletes33-round-t.md`.

    A FORWARD WRITE FIRES ONLY WITH ITS INVERSE BUILT; AN UNDO DRAWN ONCE
    IS THE SAME PAGE'S NEXT STEP; A RESIDUAL IS NAMED, NEVER REPORTED AS
    SUCCESS; A SURFACE NOTHING HOLDS IS REFUSED BEFORE ANY LOAD; A PLACE
    IS LINKEDIN'S OWN ID, MATCHED EXACTLY, OR NOTHING IS PRESSED.

### 138.1 THE ENTRIES

| path | shown failing by |
|---|---|
| `tests/test_unsave_post.py` (17) | ten source mutants, T1a to T1j, each killed by FAILED rows (1 to 8), none by an ERROR |
| `tests/test_mark_not_interested_and_undo.py` (21) | stage A, the spec without perform's arms: 10 FAILED; review33c's T2-1 rows, before the fix: 4 FAILED; eleven mutants, T2a to T2k (1 to 9 FAILED each) |
| `tests/test_company_job_alert.py` (26) | stage A, the gate not taught the pair: 6 FAILED; seven mutants, T3a to T3g (1 to 6 FAILED each) |
| `tests/test_alert_place.py` (16) | before any code: 12 FAILED, beside 4 in the existing pins; review33c's T4-1 rows, before the fix: 2 FAILED (1 here, 1 in `tests/test_search_job_alert.py`); the classic path's place-by-name rows, before their line: 2 FAILED (the same split); thirteen mutants, T4a to T4m (1 to 2 FAILED each) |

### 138.2 DECLARED DISPOSABLE

The lane's scratch tools, in `_state/lane-scratch/deletes33/` (gitignored):

- `mutants_round_t.py`, the round's mutant runner. It rewrites one module, restores it byte for byte
  and checks the bytes. It counts FAILED and ERROR rows apart, and prints each result as it is
  measured. It was shown failing by its own first run: a mutant whose anchor matched nothing stopped
  the run before a result printed.
- `t2_wire_writes.py`, `t3_wire_writes.py`, `t4_wire.py`, `t3_server.py` and `t4_server.py`: the
  staged edit scripts. Each anchor must occur exactly once, and a stage can be applied alone, which is
  how each red was taken.
- `t2_pins.py`, `t3_pins.py`, `t2_prose.py` and `t4_tests_edit.py`: the house pins and prose counts,
  re-measured per tool.
