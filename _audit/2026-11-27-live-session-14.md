# Live session 14 -- the live lane's record, written as it runs

**2026-11-27. Lane `live-s13`, branch `live-s13`, built on the merge of master
`8fce32c` (integration 7 and masterfix7) into the branch, at `db70dc7`. PHASE
A, OFFLINE: zero LinkedIn page loads, no browser started or attached, port
9224 untouched, the live-session flag never raised.** PHASE B runs only on the
orchestrator's GO: a `_TEAM_LEAD_GO.md` at this worktree's root that names
exactly the pins of the latest READY. Session 14 is ATTENDED, so the GO comes
when the operator is at the console. Its record continues below READY, in this
file.

It runs under the lane standing rules (gitignored) and the orders of
2026-11-27 23:02 (`_TEAM_LEAD_S14.md`, deleted as the ack before the merge
commit). The hard limits:

- at most 40 loads a session, each at least 20 s apart, one live lane;
- at most 5 D1 searches a session, and at most 3 loads per tool call;
- one 40 per trailing 12 h on the account, shared with the pipeline, under
  BUDGET-ONE-ACCOUNT-40: one pinned ledger, and every load recorded before it
  is made.

Its method is session 13's (`_audit/2026-11-27-live-session-13.md`) and
session 12's (`_audit/2026-11-26-live-session-12.md`).

**Every person is named by ROLE. No name, slug, member id, urn, organisation,
keyword value, place value or absolute path is written here.** Evidence
classes: VERIFIED means measured by an instrument this lane ran; DERIVED means
computed from VERIFIED figures; UNVERIFIED means not measured.

---

## 0. What disk said that the orders did not

1. **J 9 is the Easy Apply key, not All filters.** The orders say "J 9 (All
   filters) gets its own line". On disk, J 9 is "Filter: Easy Apply only"
   (blocker map, JOB-SEARCH-PARAMS), and All filters is J 15. Session 13
   captured J 15's panel (in page, no navigation). It did not capture J 9,
   because the panel did not close before the toggle was reached. This lane
   reads TOGGLE-FIRST as it is plainly meant. The Easy Apply round trip
   (J 9) goes FIRST, on one search plus its two re-queries. The All filters
   press comes after it, as its own step, so a `did_not_close` there can no
   longer strand the toggle. That press reads the panel's close-control
   spelling, which is session 13's finding 2.
2. **The queue's `loads` column under-counts four lines.** It counts a press
   that may load a document as no load. Ruling Q2 and the 3-per-call ceiling
   count such a press. So this plan budgets each line's MOST loads:
   - rank 1: Drafts may navigate (+1);
   - rank 6: the receipt guard's two loads, and the search's Enter may
     navigate (+1);
   - rank 23: the switch and the switch back may each navigate (+2);
   - rank 31: its press rides E5's call (+1 on that call).
3. **E1 is not in the merged queue, and E5 decides the block.** Every self
   line's session cell reads "after SELF-LOADER (integration 7) and E5". E5
   lands through the shipped loader, `server._goto_self_profile_asserted`,
   which now waits for the client-side rewrite. So E5's own landing is the
   live proof. If it does not prove his root, every line that rests on it
   drops, with the reason. Session 12 ran the same block on E1.
4. **Rank 103 (`/in/me/edit/intro/`): its landing only.** The orders say
   "Record where `/in/me/edit/intro/` lands". The line's typing step
   (EDITOR-TYPEAHEAD-SANCTIONED) needs the editor to serve, and that is
   UNVERIFIED. So this session spends one load on the landing alone. If the
   editor serves, the typing is queued for a later session with its own
   checks.
5. **The pinned ledger at 23:32 IST: 7 loads in the trailing 12 h, 33
   free.** These are session 13's 7, the newest from 20:10. They leave the
   window from 08:02 to 08:10 IST tomorrow. After that, 40 are free (VERIFIED,
   `budget.usage` through the pin).
6. **The harness changed under the merge.** `scripts/_probe_live_lane_session_2.py`
   now waits on the self alias in `_in_me_more` (prof7's
   SELF-LOADER-WAITS-FOR-THE-REWRITE). So its pin is new for session 14.
   `scripts/people_gate.py` did not change.

## 1. The plan: the merged queue's session-14 lines, ordered by `rows_per_load`

The 27 lines integration 7's critic derived are ranks 1, 2, 23, 24, 26, 30,
31, 64, 67, 68, 69, 95, 102, 109, 111, 115, 144, 145, 147, 149, 150, 151,
154, 156, 157, 158 and 161. Each is carried here, plus the lines they rest on
or the orders name:

- rank 3, E5 his root, which every self line follows;
- rank 40, E23's skill form, which rank 102 reads;
- rank 71, the skill insights, off E5's index;
- rank 117, E18 and E19, per the orders;
- rank 132, C-SRCH-3a, under TOGGLE-FIRST;
- rank 6, the inbox, under UNREAD-IS-HIS;
- rank 103's landing, per the orders.

The order follows the queue's own `rows_per_load`. Within a tie, a line whose
press can stop its phase comes later. Three lines are put in 14b by design,
each for a named reason:

- rank 2 needs 3 searches, and C-SRCH-3a takes 3 of 14a's 5;
- rank 149's delete must be aimed at the Drafts list, which rank 1 captures
  first. A round trip needs its inverse proven first;
- rank 151 is the last by `rows_per_load` (0.33), and its unsave is an
  inverse to prove first.

Each phase has two load figures:

- **MOST loads** is the runner's own `PHASES` figure, the bound its preflight
  refuses on. It counts every goto (his root's shipped loader may load twice),
  every press that may navigate, and one unexpected document a press may load.
  Such a document is counted by hand, and it stops the phase.
- **EXPECTED loads** counts the gotos only, plus the presses meant to
  navigate. It is what the phase spends if nothing navigates unexpectedly and
  the loader proves his root at its first attempt.

**UNREAD-SKIPPED** (the orchestrator, `_TEAM_LEAD_UNREAD.md`, 2026-11-27
23:12): the operator left read-or-skip to the orchestrator, who ruled
`UNREAD_ANSWER=skip`.

- M M28 and M M54 DROP: "his unread message is not opened by automation".
- So does M M34: it rides the same `/messaging/` load, whose landing opens a
  conversation LinkedIn chooses.
- Phases 7 and 8 are not in the runner's table. Their code stays, for its
  checks.

The freed loads go to the next row by `rows_per_load` that needs no new
ruling, item or press: rank 34, his featured page (3.0: P G4, P G5, P S1).

| # | phase | rank | rows | most | expected | searches | cumulative most | items | attended |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `profile` (E5) with rank 31's press | 3, 31 | 19 + 4 | 3 | 1 | 0 | 3 | -- | yes (31) |
| 2 | `recommendations` | 23 | 13 | 3 | 1 | 0 | 6 | -- | -- |
| 3 | `otw_editor` | 24 | 13 | 3 | 1 | 0 | 9 | -- | yes |
| 4 | `c_srch_3a` (TOGGLE-FIRST) | 132 | J 9 (+ J 15's close control) | 3 | 1 | 3 | 12 | `job_kw` | -- |
| 5 | `newsletter_form` | 150 | 3 | 3 | 1 | 0 | 15 | -- | -- |
| 6 | `discovery` | 161 | 3 | 1 | 1 | 0 | 16 | -- | -- |
| 7 | `featured` (the freed loads) | 34 | 3 | 1 | 1 | 0 | 17 | -- | -- |
| 8 | `manage_syncing` | 158 | 2 | 1 | 1 | 0 | 18 | -- | -- |
| 9 | `skill_form` (E23) | 40, 102 | 2 (+ P S8's choice) | 1 | 1 | 0 | 19 | `skill` (named off E5) | -- |
| 10 | `intro_landing` | 103 | the landing | 1 | 1 | 0 | 20 | -- | -- |
| 11 | `contact_info` | 30 | 4 | 3 | 1 | 0 | 23 | -- | yes |
| 12 | `article_drafts` | 1 | 1 | 3 | 2 | 0 | 26 | -- | -- |
| 13 | `invitation_filter` | 26 | 1 | 2 | 1 | 0 | 28 | -- | -- |
| 14 | `permalink_menus` | 95 | 2 | 3 | 2 | 0 | 31 | `member_post`, `page_post` | -- |
| 15 | `key_skills` | 102 | 1 | 1 | 1 | 0 | 32 | -- | yes |
| 16 | `connections_pills` | 109 | 1 | 2 | 1 | 0 | 34 | -- | -- |
| 17 | `creator_hub` (+ P L8's re-aim) | 111 | 1 | 2 | 1 | 0 | 36 | -- | -- |
| 18 | `notifications_card` | 115 | 1 | 2 | 1 | 0 | 38 | -- | -- |
| 19 | `self_variant` (E18, E19) | 117 | 2 | 2 | 2 | 0 | 40 | -- | -- |
| 20 | `learning_goal` | 144 | 1 | 3 | 1 | 0 | 43 | -- | yes |
| 21 | `alert_row` | 145 | 1 | 3 | 1 | 0 | 46 | -- | yes |
| 22 | `learning_saved` | 147 | 1 | 1 | 1 | 0 | 47 | -- | -- |
| 23 | `post_analytics` | 154 | 1 | 1 | 1 | 0 | 48 | `own_post` (he names it) | yes |
| 24 | `search_history` | 156 | 1 | 1 | 1 | 0 | 49 | -- | -- |
| 25 | `download_data` | 157 | 1 | 1 | 1 | 0 | 50 | -- | -- |
| 26 | `skill_insights` | 71 | 1 | 1 | 1 | 0 | 51 | `skill_index` (named off E5) | -- |
| 27-30 | `self_press` x4 | 64, 67, 68, 69 | 1 each | 3 each | 1 each | 0 | 63 | rank 69: his profile id, in a gitignored items file deleted once read | yes |
| -- | `root_settle`, only while a compare of his root is deferred | -- | -- | 2 | 1 | 0 | -- | -- | -- |

The 30 phases total 63 most loads and 33 expected, with 3 searches.

**THE SPLIT.** 14a runs the phases in this order. Before each one, the
preflight reads the room again: the lesser of the session's 40 and what the
pinned ledger shows free. A phase whose MOST loads do not fit is deferred to
14b, and the next phase is tried. Because most-loads is the upper bound, how
far 14a reaches depends on what each phase actually spends. Both figures
below are DERIVED, by simulating the preflight's rule:

- **GO before 08:02 IST (33 free).**
  - At most-loads in every phase, 14a is phases 1-15 and 22, for 33 loads.
  - At the expected figures, 14a runs phases 1-28 for 31 loads, and defers
    29-30, which need 3 each with 2 left.
- **GO after 08:10 IST (40 free).**
  - At most-loads, 14a is phases 1-19, for 40 loads.
  - At the expected figures, all 30 phases run, for 33 loads.

Either way 14a's searches are C-SRCH-3a's 3.

**14b is a session of its own,** after the window, on its own GO:

- its own session directory (`live14b`), so 40 loads and 5 searches of its
  own;
- whatever 14a deferred, plus phases 32-34, which are NOT in this runner:
  - 32 `people_labels`, rank 2, 3 loads and 3 searches;
  - 33 `article_publish_settings`, rank 149, 2 loads;
  - 34 `saved_posts`, rank 151, 3 loads.

They are built after 14a: 149's delete is aimed at the Drafts list rank 1
captures, and their typing sites come with them. They get their own checks,
review and READY.

The searches question the cold review raised is settled by a ruling on
record. The inbox's typed search (M M34) is no D1 search under
INBOX-SEARCH-IS-NOT-A-D1-SEARCH, but it is a load if it navigates. So it
counts in phase 8's loads, not in its searches.

## 2. The rulings that bind the runner

- **TOGGLE-FIRST** (section 0, item 1): the Easy Apply round trip comes first
  (one search, two re-queries, each recorded BEFORE it is made), and All
  filters after it.
- **UNREAD-IS-HIS, answered: `UNREAD_ANSWER=skip`** (the orchestrator,
  23:12; section 1). The runner implements the ruling as written, and the
  checks show it: the guard drops the lines before any load on `skip`, and
  the inbox runs only on the guard's own count and on `read`. Under the answer
  given, phases 7 and 8 are not runnable at all. No message is opened or
  marked, and no conversation row is ever pressed.
- **E18 and E19 are waited on** before their landing is judged.
  - E18 (`/in/me/?isSelfProfile=true`, on the alias's root) calls the shipped
    `self_profile.await_rewrite`.
  - E19 (the overlay, beneath the root) calls it too. There, the shipped wait
    answers `not_needed`, so the runner's `_await_alias_left` watches
    `page.url` instead. It uses the same bound and poll constants, and it only
    reads.
- **Every self-root press goes through `volunteering_route.exact_link_verdict`**,
  imported, never re-implemented. Rank 69 goes through `match_verdict`,
  whose id comes from his arguments only. The landed member is the segment
  E5's loader proved.
- **Record where `/in/me/edit/intro/` lands** (phase 11).
- **P L8 is re-aimed from what phase 18 draws.** Its reader rests on
  `/dashboard/`, which moved. The hub's own navigation is read there, and the
  record maps P L8's surface to the drawn spelling. The page never supplies
  an address this session follows.

## 3. The stop lines

STOP-ALL ends the session (exit 4). The list is the final runner's
`STOP_ALL_KINDS`, all 22 kinds by name; `stop_lines_check_s14.py`, disposable,
beside the runner, reads them by AST and refuses a section 3 that misses one.
It fires on:

- any wall, checkpoint, challenge or password prompt
  (`auth_wall_or_challenge`);
- the flag not being this lane's, a second client on 9224, or a listener that
  is not the dedicated profile's browser (`flag_not_ours`,
  `second_client_on_9224`, `listener_not_the_dedicated_profile`);
- a count of the ledgers by hand that failed (`ledger_count_failed`);
- a failed restore: a switch, the toggle or the folder (`restore_failed`);
- a publishing or creating control as a press aim, or a commit or autosave
  sign (`publishing_control`, `commit_sign`, `autosave_sign`);
- a Save, Submit, Delete or Remove drawn as pressed (`save_drawn_pressed`),
  or a save request sent by the Open-to-Work editor's close
  (`save_request_on_close`);
- his root's structure changed after an editor (`profile_changed`);
- the Open-to-Work card changed (`otw_card_changed`);
- a conversation opened, or the guard's premise broken
  (`conversation_opened`, `guard_premise_broke`);
- a self-root or attended press that landed anywhere but its target
  (`press_landing_not_target`);
- an error after a press that may have changed something, which is never a
  plain abort (`press_outcome_unread`);
- the shipped loader proving a member other than the one this session's proof
  names (`self_member_changed`, the R3 ruling);
- an editor, overlay or attended menu that will not close
  (`editor_not_closed`, `post_editor_not_closed`, `otw_editor_not_closed`);
- a typing site asked for a text that is not one of its constants, or whose
  text reached a composer (`typing_not_closed`);
- a deletion that cannot be verified (phase 33, 14b; built for 14b's own
  READY, so not a kind of this runner).

A phase stops (exit 3) on:

- an error envelope or an exception;
- a menu or editor that does not close;
- a landing that is not its target;
- `people_gate.judge` raising;
- a ledger refusal.

The self block: if E5 does not prove his root, phases 1 (its presses), 3, 10,
12, 20, 27 and 28-31 drop, with the reason. Phases 2 and 16 read pages under
`/in/me/details/`, which served exact without the proof in session 12. They
press nothing on his root, so they still run, with skeletons only (people
gate v2 cannot learn him without the slug).

## 4. The runner

| file | where | role |
|---|---|---|
| `runner_s14.py` | the main checkout's gitignored `_state/live-runner/s14/` | session 14's runner: 31 phases plus `root_settle`, `flag_on`, `flag_off`, `provenance` |
| `runner_s13.py` | beside it | session 13's runner, byte-identical (`4f0adbed`): the red side of every check |
| `runner_s14_r1.py` .. `runner_s14_r4.py` | beside it | the snapshots the cold review read (round 1) and re-checked warm (rounds 2-4) |
| `s14_block_1.py` .. `s14_block_5.py`, `assemble_s14.py` | beside it | the session-14 code and the script that builds the runner from session 13's (each insertion asserts its anchor once) |
| `gate_checks_s14.py` | beside it | the red-first checks (section 5) |
| `scripts/people_gate.py` | tracked, unchanged by the merge | PEOPLE-GATE v2, IMPORTED from this worktree |
| `scripts/_probe_live_lane_session_2.py` | tracked, changed by the merge (prof7) | imported: the session ledger, the driver lock, the counter around `BROWSER.goto`, skeletons, health |
| `linkedin_server/volunteering_route.py`, `self_profile.py` | tracked (prof7, integration 7) | IMPORTED: the one matcher; the shipped self loader's wait |
| the job-pipeline skill's `jobpipe` | user scope, installed | the ONE account ledger, loaded by file location |

**WHAT CHANGED FROM SESSION 13'S RUNNER** (its header, S1-S9):

- S1: the import root is this worktree at the merge.
- S2: 40 loads a session and 40 on the account, with no reserve.
- S3: every load under `/in/me/` is waited on (section 2).
- S4: every self-root press goes through the one matcher, on the href as
  drawn, re-read after the pace. Where the press went is judged against the
  matched target, and anything else is STOP-ALL.
- S5: E5 decides the self block.
- S6: UNREAD-IS-HIS.
- S7: TOGGLE-FIRST.
- S8: ONE typing site, which SETS a fixed runner constant into one anchored
  input and re-reads the composer after.
- S9: the phases of section 1.

And, from the cold review's round 1 (section 6):

- THE ONE CLICK SITE dispatches without waiting on a navigation it starts.
  It counts every document it started in a `finally`. A press that opens a
  tab is counted, the tab closed, and the phase stopped.
- A `DocumentWatch` is held over EVERY phase. The metered goto marks its own
  navigation's first document, so a watch never counts a load twice.
- Escape and Enter are pressed only while a load fits the call.
- The attended presses refuse a toggle, an input or any pressed/checked
  state, whatever its label. Their region digest includes control states.

## 5. Shown offline, red first

`gate_checks_s14.py` drives the runner's REAL code on synthetic pages:

- a local headless Chromium, DNS mapped to NOTFOUND, every request aborted at
  the CONTEXT;
- `https://www.linkedin.com/` served from synthetic pages, every name, id and
  value synthetic;
- the ledgers, the store and the state redirected to a temp directory;
- every Save, Done, Delete, Hide and option counting its clicks.

GROUPS:

- **A**, the alias's wait.
- **B**, the self-root press through the one matcher: 16 lookalike spellings,
  two links, a re-point during the pace, a changed root, Escape and Dismiss,
  an editor that will not close, a press that loads a document and its
  deferred compare, rank 69's id.
- **C**, UNREAD-IS-HIS.
- **D**, TOGGLE-FIRST, and the panel's own close control.
- **E**, the typing site.
- **F**, the items and the tables.
- **G**, the phases end to end: ranks 23, 26, 109, 115, 150, 1, a password
  prompt, 103's landing, E18/E19, rank 30's two presses, M M34's search, and
  ranks 144 and 145 with an allowed and a refused label.
- **H**, E5 with rank 31's press.
- **R**, each round-1 finding.
- **S1**, the file's own structure.

RESULTS (each run serially, the flag down): see section 7's final pass.

## 6. The cold review

A general-purpose child, never an implementer, read the frozen snapshot cold:
`runner_s14_r1.py` (`39ddabfa`). Its report is a file:
`_state/lane-scratch/live-s13/review-s14/round-1.md` (gitignored, beside
this lane's scratch).

**The matcher re-check, where the runner imports it (the orders' item):
items 1-5 VERIFIED.** It ran 63 spellings on the about link (verify-prof7.md's
table, its fix notes, and further spellings of the same classes) and 16 on
the volunteering link:

- every href reached `exact_link_verdict` exactly as the DOM attribute held
  it;
- every lookalike refused, with 0 clicks;
- an href re-pointed during the pace was not pressed;
- the landed member was the loader's proven segment;
- rank 69's id appeared in 0 printed lines, state files, ledger rows or store
  events.

No BLOCKER.

FINDINGS, each fixed at the cause and shown red first (group R: all 16 fail
on `runner_s14_r1`, and pass after):

| finding | fix | check |
|---|---|---|
| MAJOR-1: the page could re-point the link inside the click, and the landing was never judged | `press_landing`: target, his root, or STOP-ALL `press_landing_not_target`; the before-reads moved above the pace | R1 |
| MAJOR-2: a click that started a slow navigation raised `_NotActionable` after dispatch, its document uncounted | `no_wait_after`; documents counted in a `finally`; the switch re-read after an error | R2 |
| MAJOR-3: six phases pressed with no `DocumentWatch` | a watch over every phase; the meter marks its own document | R3 |
| MAJOR-4: the label rule admitted a toggle with an allowed label | toggles, inputs and pressed/checked states refused; states in the digest | R4 |
| MINOR-1: a `target=_blank` link opened an uncounted tab | refused; `_click` counts and closes a popup, then stops | R5 |
| MINOR-2: an attended menu outside the region read as closed | popup evidence in `gone()` | R13 |
| MINOR-3: an in-page newsletter form read as closed | the form's own evidence; the autosave compare after the press and the close | G6 |
| MINOR-4: Done was both never-press and a close word | dropped, with an import-time assert | R6 |
| MINOR-5: focus could move to the composer mid-typing | the value SET on the anchored input; the composer re-read after, STOP-ALL | R7 |
| MINOR-6: Remove drawn as pressed went undetected | added | R8 |
| MINOR-7: a failed E5 left an earlier proof standing | self.json unlinked | R9 |
| MINOR-8: a deferred root compare could stay pending | `root_settle`; E18 settles one | R10 |
| MINOR-9: rank 69's id file stayed on disk | the file deleted once read; one outside gitignored state refused | R11 |
| MINOR-10: the Open-to-Work phase compared only the card | his whole root, under a watch | R14 |
| MINOR-11: Manage was never verified closed after Drafts | closed when Drafts did not navigate | R15 |
| NIT-6: Escape and Enter bypassed the call's room | `_key` | R16 |
| NIT-1, NIT-2, NIT-3, NIT-7 | the header; the clear through the one typing site; the unused table removed; the gate's routes per context | S1, the gate |

NOT FIXED HERE, by reason:

- NIT-4, E19's wait, is documented in section 2.
- NIT-8 is two notes on prof7's matcher itself, which cannot reach the
  runner. They are for the orchestrator.

The review's section 4 disagreements are corrected in sections 1-3 above.

**ROUND 2, the warm re-check** (the same reviewer, `review-s14/round-2.md`, on
`runner_s14_r2.py`, `4a55a9a3`). It re-ran its own probes warm.

- The matcher still held, 20/20. There was no BLOCKER.
- Of round 1's findings, ten were CLOSED and five CLOSED WITH A NEW ISSUE. NIT-6
  was PARTLY CLOSED, and NIT-4 and NIT-8 were not fixed here, by reason.
- It found two new MAJORS and three new MINORS. All are fixed in round 3, each
  red first (group Q: red on r2, green on r3):

| finding | fix | check |
|---|---|---|
| MAJOR-A (MAJOR-2's fix): `no_wait_after` left a navigation pending, so the next read raised, an ABORT that skipped the landing judge | `_click` waits for the navigation it counted (its `response()`, then the load state); any error after a self-root, attended or Create press is STOP-ALL `press_outcome_unread`; any error after the switch's press is STOP-ALL `restore_failed` | Q1 (3 s, 7 s), Q1b, Q2 |
| MAJOR-B (MAJOR-3's class): nine phases loaded BEFORE their watch, and the guard had none | the watch is entered before the load in every phase; the guard watches our own tab from outside the shipped tools' sessions | Q3 |
| MINOR-A: the first `--items` file was deleted, not the one holding the id | every file that holds it is deleted | Q4 |
| MINOR-B: a failed E5 made a pending compare unsettleable | the deferral keeps its slug; `root_settle` proves his root by its own loader call; `flag_off` refuses while a compare is pending, unless it is accepted by name | Q5 |
| MINOR-C: the region digest read values by length | the value itself, and a select's index | Q6 |
| NIT-A: a tracking key added on landing would have been a veto | the target's own parameters, each with its exact value | Q7 |
| NIT-C: E18's variant could make a spurious STOP-ALL | E18 settles nothing; `root_settle` does | R10 (amended) |
| NIT-D: `close_all`'s Escape bypassed the call's room | skipped while the room refuses | Q8 |
| NIT-E, NIT-F | the STOP-ALL line names the composer; the JS handles are disposed | -- |

NIT-B (an in-page opening is judged by URL only) is documented, not changed.

**ROUND 3, the warm close-out** (`review-s14/round-3.md`, on `runner_s14_r3.py`,
`c17487ed`).

- The matcher held, 20/20.
- Both of round 2's majors were CLOSED, and so were its minors. MINOR-B was
  CLOSED WITH A NEW ISSUE.
- No BLOCKER and no MAJOR remained. Two new MINORS were found, fixed in round 4,
  red first (red on r3, green on r4):

| finding | fix | check |
|---|---|---|
| MINOR-D (MAJOR-A's class): `DocumentWatch.reconcile` read a page whose navigation was pending, and the self press's close and compare sat outside the STOP-ALL wrapper | `reconcile` waits for a late document's navigation as `_click` does; the close and compare (and rank 30's two closes) run under the wrapper | Q9, Q10 |
| MINOR-E (MINOR-B's fix): `root_settle`'s proof rewrote E5's file, re-opening the self block | `his_root(prove=True, persist=False)`: proven by the loader's rule, nothing written | Q11 |
| NIT-G: dead switch code under `if False:` | removed | Q12 |
| NIT-H: an error after the Drafts press was a plain abort | the aftermath under the STOP-ALL wrapper | Q13 |

**ROUND 4, the final warm confirmation** (`review-s14/round-4.md`, on
`runner_s14_r4.py`, `1468b62b`, which also carries UNREAD-SKIPPED's change to
the table). Every round-3 finding is CLOSED:

- N1: `reconcile` waits for a 7 s late document, and it is counted once.
- X18: an Escape that navigates slowly is judged through.
- X19a/b: an error inside a close is STOP-ALL.
- N2 x2: `root_settle` writes no proof file.
- N4: `flag_off` refuses with a compare pending.

The UNREAD-SKIPPED delta is VERIFIED:

- the inbox's two phases refuse as unknown;
- `featured` makes 1 load and presses nothing;
- a client-side move after its load is counted.

Every earlier probe stays closed, and the matcher still holds (20/20).
**"Nothing above a NIT remains. This is the close-out."**

THE NITS THAT STAND:

- NIT-B (an in-page opening is judged by URL) and NIT-4 (E19's wait) are
  documented.
- NIT-8 is prof7's.
- T10b's residual: a hostile focus pull lands the fixed token in a composer
  before the STOP-ALL, and the STOP-ALL line tells him to clear it. The one
  typing site is unreachable in session 14: no runnable phase loads
  `/messaging/`.
- The `if True:` shims are style only.
- The one NIT new in round 4, the S6 header item, is fixed in r5
  (documentation only).

**THE ORCHESTRATOR'S RULING ON ROUND 3** (`_TEAM_LEAD_R3.md`, 2026-11-28 02:25,
deleted as the ack in the commit adding READY).

- It ordered all four items fixed, red first. They already were in r4, each
  with its check (section 6, round 3's table).
- It added one requirement to MINOR-E: "make a proof of any other member a
  STOP-ALL". That is r5's one behavioural change. If the shipped loader proves
  a member other than the one this session's proof names, `his_root` raises
  STOP-ALL `self_member_changed` before any file is touched. This covers a self
  line, E5's own re-run, and `root_settle`, which passes the deferred slug as
  `expected_member`.
- A loader that proves nothing is still "not proven".
- Check Q14 is red on r4 and green on r5.

**ROUND 5, the warm close-out on the FINAL sha** (`review-s14/round-5.md`, on
`runner_s14.py` = `runner_s14_r5.py`, `8094c4a0`):

- V1-V3: the new STOP-ALL, VERIFIED on a self line, on E5's re-run and in
  `root_settle`, each leaving `self.json` untouched.
- V5: a loader that proves nothing is never STOP-ALL.
- Every earlier probe gives the same result as on r4, and the matcher holds
  20/20. **"Nothing above a NIT remains on the final sha. This is the
  close-out."**
- One NIT is new, and accepted as it fails toward stopping. The member is
  compared case-sensitively, so E5's slug in another letter case would be
  STOP-ALL. LinkedIn's rewrite lands on one canonical spelling, and the
  matcher itself must stay case-exact.

## 7. The final pass, serially, on the FINAL runner

The final runner is `runner_s14.py` (`8094c4a0`, = `runner_s14_r5.py`), with
the check file `gate_checks_s14.py` (`6ea192d6`). The pass is
`final_pass_s14.sh`, in four chunks, 2026-11-28 05:15-06:28 IST, the flag
down at every step. The outputs are in `final/`, beside the runner.

| check set | runner | result |
|---|---|---|
| `provenance` | final | every gate module from where it must be (5 of 5 True) |
| `gate_checks_s14.py` | **final** | **82 of 82 passed** (78 red-class, 4 controls) |
| the same | `runner_s14_r4` | 1 red-class failed: Q14, the R3 ruling's STOP-ALL |
| the same | `runner_s14_r3` | 6 red-class failed: Q9-Q14 |
| the same | `runner_s14_r2` | 16 red-class failed: round 2's and later findings |
| the same | `runner_s14_r1` | 28 red-class failed: every round's findings, and S1 |
| the same | `runner_s13` | 54 of 54 red-class failed; its 2 controls passed |
| session 13's `gate_checks_s13.py`, on the shared code | final | 49 of 57 passed (below) |
| session 12's Open-to-Work checks (`otw_checks_s14_port.py`) | final | 8 of 8 |
| `entry_refusals_s14.py` | final | 14 of 14 refusals as named, before any browser contact; the pinned store unchanged; no flag, ledger, lock or self proof made |
| `prepare_items_s14.py` | -- | 3 items, every check passed (shapes, the identity-key veto, rank 95's veto, 21 of 21 addresses admitted, the AI route) |

Session 13's check set fails 8 checks on the final runner, each for a named
session-14 difference, not a defect:

- 3 are its 28-load caps (now 40);
- 3 are its inbox phase's vetoes (that phase is not runnable here);
- 1 is its "no typing site" control (session 14 has one);
- 1 is its runnable-phase set.

The other 49 checks of the shared code pass.

## READY (2026-11-28, 06:35 IST)

Session 14's Phase A is done. The runner, its checks and the cold review are
closed, and the final pass ran on the final sha. HOLD: PHASE B starts only on
a `_TEAM_LEAD_GO.md` that names these pins, with the operator at the
console.

**THE PINS** (full values in the session's gitignored `_state/live14/pins.json`,
written after the commit that adds this section):

| pin | sha256 (short) |
|---|---|
| `runner_s14.py` | `8094c4a0d9419b26` |
| `scripts/people_gate.py` | `6ff3afb732ed1546` (unchanged by the merge) |
| the harness, `scripts/_probe_live_lane_session_2.py` | `a5c10ae992f691b8` |
| `linkedin_server/volunteering_route.py` (the one matcher) | `5635e69f595bfa3c` |
| `linkedin_server/self_profile.py` (the shipped wait) | `b39b615b2c476b94` |
| the prepared items (gitignored) | `842bced39d3678bb` |
| `os_check.ps1` | `455cc21796054c94` |

The branch head is the commit that last amends READY. Two amendments follow
the first READY's commit: the AST-equality line below, then section 3's stop
lines, completed to all 22 of the runner's kinds. The head's sha is in the
amended READY message and in `pins.json`.

**THE AST-EQUALITY LINE** (`ast_delta_s14.py`, disposable, beside the runner;
run 06:36 IST; VERIFIED by instrument):

- **The measurement.** `runner_s14.py` (`8094c4a0`) against r4 (`1468b62b`),
  with every docstring stripped (comments are not in the AST): AST-equal
  outside exactly three top-level statements, `STOP_ALL_KINDS`, `his_root` and
  `phase_root_settle`. No statement is in one file only.
- **So the diff from r4 is NOT comment- and docstring-only.** Those three
  statements carry the R3 ruling's other-member STOP-ALL
  (`self_member_changed`), r5's one behavioural change (section 6). The
  orchestrator's round-4 message was written about r4, before r5 existed.
- **Nothing has to carry.** Round 5, the warm close-out, ran on `8094c4a0`
  itself (`cmp`-identical to `runner_s14_r5.py`, hashed at its start and its
  end). Its V1-V3 and V5 probe exactly those three statements. The final pass
  ran on the same sha (section 7).
- **The whole text diff, line by line:** 5 hunks, 6 lines removed and 21
  added.
  - 16 added and 4 removed lines are in the three statements.
  - 5 added and 2 removed lines are the module docstring's S6 item, which now
    says the inbox's two phases are not runnable under UNREAD-SKIPPED.
  - 0 comment-only lines, 0 formatting lines in an AST-equal statement, 0
    unclassified.
- **The controls:** each file against itself is AST-equal with 0 hunks, and
  one constant changed (`SESSION_CAP` 40 to 41) is caught.

**THE SPLIT** (section 1):

- **14a:**
  - with 33 free (before 08:02 IST): phases 1-15 and 22 at most-loads (33), or
    phases 1-28 at the expected spending (31);
  - with 40 free (after 08:10 IST): phases 1-19 at most-loads (40), or all 30
    at the expected spending (33);
  - its searches are 3, C-SRCH-3a's.
- **14b**, a session of its own after the window:
  - whatever 14a deferred, plus ranks 2 (3 loads, 3 searches), 149 (2 loads)
    and 151 (3 loads);
  - those three are built for 14b's own READY.

**THE BOX AND THE LEDGERS** (06:28 IST):

- `os_check`: 9224 down, 0 clients, no Chrome on the dedicated profile, no
  lock, no flag.
- The pinned ledger: 7 LinkedIn loads in the trailing 12 h, 33 free.
  Session 13's leave by 08:10 IST.

**THE ATTENDED ITEMS** (session 14 is attended):

- phase 1, rank 31: his add-a-position editor, opened and closed;
- phase 3: his Open-to-Work Edit (OPEN-TO-WORK-EDITOR-ATTENDED-ONLY);
- phase 11: his contact-info overlay and its form;
- phase 15: his key skills;
- phase 20: the Career goal control;
- phase 21: one alert row's control, pressed only on an allowed label that is
  no toggle;
- phases 27-30: his About, profile-language, services and volunteering
  presses.

What he names at the GO:

- a post of his, for phase 23;
- his profile id in a gitignored items file, for phase 30.

Without them, those phases drop with the reason. UNREAD is answered (`skip`).

**THE STOP LINES:** section 3. Every STOP-ALL ends the session, and nothing
loads LinkedIn after it until the orchestrator reconciles the ledgers.

**NOT IN THIS READY:**

- the INSTRUMENTS section 122, written at the close-out from what held live,
  as section 119 was;
- 14b's three lines.

## 8. The commands for PHASE B, on GO

Every runner call takes the same environment:
`LINKEDIN_CDP_ATTACH=1 LINKEDIN_CDP_PORT=9224 LINKEDIN_MIN_INTERVAL_S=20 LIVE_LANE_SESSION_DIR=live14`.
The runner and its tools are in the main checkout's `_state/live-runner/s14/`,
and each step runs in the foreground.

1. **Before the first load:**
   - `verify_pins_s14.py` must print ALL-MATCH against the GO's pins.
   - `os_check.ps1`: 9224 down, no flag, no lock.
   - The pinned ledger's free count is read; it sets 14a's room.
2. **Chrome and the flag:**
   - the dedicated Chrome is started with the main checkout's
     `scripts/start_chrome.ps1`, its two flags only;
   - `os_check.ps1` again;
   - `runner_s14.py flag_on`;
   - the harness's `attach_check`, 0 loads.
3. **The phases, in section 1's order.** The preflight refuses a phase
   whose most-loads do not fit the room, and the next one is then tried.
   - After `profile`, the caller names the items E5's reading drew
     (`name_items_s14.py skill`, then `name_items_s14.py skill_index`).
   - `c_srch_3a` and `permalink_menus` take
     `--items _state/live14/items_prepared.json`.
   - `post_analytics` takes the post he names.
   - `self_press_volunteering` takes his profile id, from a gitignored items
     file the runner deletes once read. Without one, phase 30 drops
     (section 9).
4. **The end:**
   - `root_settle`, if a compare of his root is pending;
   - `flag_off`, which refuses while a compare is pending;
   - the dedicated Chrome closed BY ITS PID, verified by its command line;
   - `os_check.ps1`: 9224 down, 0 clients, no Chrome on the profile, no
     lock, no flag.

## 9. What needs the orchestrator

1. **Rank 69's profile id has no source on disk.** The orders name "the
   gitignored identity key's operator class". That class holds 5 values, none
   of the member-id shape (VERIFIED, counts only). Under
   VOLUNTEERING-FALLBACK-BOUNDARY the page may never supply the id. So the GO
   must carry it in a gitignored items file, or phase 30 drops with that
   reason.
2. **Rank 154 needs a post of his, named by him at the GO.** Without one,
   phase 23 drops.
3. **UNREAD's optional round trip.** The two cells' definitions do not call
   for one. M M28 is the Archived view, and M M54 restores an archived row;
   neither is about a conversation's read state. And marking another
   conversation unread would not change what `/messaging/`'s landing opens.

   A route with no outward effect is on disk, though: the composer's own
   address. Session 13's load 7 of it drew the list with nothing opened, and
   its tracked skeleton (`tests/fixtures/live13/messaging_list.html`) draws
   the same folder pill and folder dropdown (VERIFIED by attribute). So the
   Archived capture could ride the composer's page, where no conversation is
   landed in. It is proposed for a ruling and not built.
4. **prof7's matcher, two notes, for its owner** (the cold review's NIT-8):
   - `_why_not` names a scheme-case difference `query`;
   - a dot-segment member passes the matcher's own member check.

   Neither can reach the runner, whose member always comes off a
   parser-normalised landing.

---

## 10. Live session 14a, the run (2026-11-28, attended)

**THE RULINGS ON SECTION 9** (the orchestrator, by message, after the amended
READY): no question asks the operator anything, and each takes its default.

- Phase 30 (rank 69) drops to 14b, "no operator-supplied profileId".
- Phase 23 (rank 154) drops to 14b, "no operator-named post".
- Either may come back only if he volunteers the item at the GO.
- UNREAD's composer-address route (item 3) is YES, for 14b. It is built after
  14a, offline and reviewed, with its own READY.

**THE GO** (`_TEAM_LEAD_GO.md`, written 08:31 IST; deleted as the ack at
08:35:11, before Chrome started; a copy is in the lane's gitignored scratch):

- The operator was at the console from 08:30.
- It named all 11 pins of `pins.json` (06:45:54).
- The budget: the pinned ledger is the authority. 14a runs in order, and
  stops when the next phase's most loads would pass what is free.
- UNREAD-SKIPPED: M M28, M M54 and M M34 are not run.
- Phases 23 and 30 are not supplied.
- TOGGLE-FIRST; E18 and E19 through `await_rewrite`; every self-root press
  through `exact_link_verdict`.
- Section 3's 22 kinds are the stop lines.
- A status message goes to the orchestrator before each attended phase. One
  was sent before phase 1 and one before phase 3.

**BEFORE THE FIRST LOAD** (08:34 IST, VERIFIED):

- `go_pins_check_s14.py` (disposable, the lane's scratch) read the GO's 11 pin
  lines. All 11 equal `pins.json`, and the three files the GO names beyond
  `verify_pins_s14.py`'s set hash to the GO's values: GO-MATCH True.
- `verify_pins_s14.py`: ALL-MATCH True (head `70ac75fa`, tracked tree clean).
- The pinned ledger: 0 LinkedIn page loads in the trailing 12 h, so 40 free;
  the live state down.
- `os_check`: 9224 down, 0 clients, no Chrome on the dedicated profile, no
  lock, no flag. No live runner process on the box.

**THE START** (0 loads):

- 08:35:16: the dedicated Chrome started by the main checkout's
  `scripts/start_chrome.ps1` (outcome `started`, Chrome 158, its two flags
  only).
- 08:35:24: `os_check`. 9224 was held by the profile's one browser process,
  with 0 clients and no lock.
- 08:35:33: the flag raised.
- `attach_check`: PASS `[0, 1, 0]`, restored, 0 loads.

### 10.1 The loads

| load | IST | phase | landing | what it read |
|---|---|---|---|---|
| 1 | 08:36:00 | 1 `profile` (E5) | served, same depth, another url: his root | E5 proved his root; the top card; the More menu; then the photo press stopped the phase |
| 2 | 08:37:55 | 2 `recommendations` | served exact | the Received and Given switch, round trip restored; the section's disclosure |
| 3 | 08:39:19 | 3 `otw_editor` (attended) | served, same depth, another url: his root | the same member proven; the card; Edit pressed; STOP-ALL `otw_editor_not_closed` |

Every load was recorded in the pinned ledger before it was made. No load drew
a wall, a checkpoint or a challenge (each: walled False, 0 challenge terms).
The closest two loads were 84 s apart.

### 10.2 What each phase showed

**Phase 1, `profile`: exit 3, a phase stop after 1 load.**

- **E5:** his root served through the shipped loader, and the self rule
  proved it at its first load. The proof was kept in the session's gitignored
  state, so the self block was open.
- People gate v2 withheld the raw, and the skeleton was kept.
- The top card drew More 1 (0 visible), Resources 1 (1), Open to 2 (1),
  Enhance profile 2 (1) and Add profile section 0.
- Editor routes on the first render: `edit/forms/summary/new/` 1,
  `edit/intro/` 1, `edit/secondary-language/` 1, and 1 other form.
- The top-card opener (Resources) drew a menu of 5 items, closed on the first
  Escape.
- The photo press was `did_not_close` at `in_me_photo`, so the phase stopped
  and closed its tab. Nothing was chosen or saved.
- Not reached:
  - the custom-button press;
  - the scroll pass and the Experience section;
  - rank 31's press;
  - E5's skill ids and insight indices.
- So phases 9 (`skill_form`) and 26 (`skill_insights`) have no item to name.
- Phase 1's readings are in its run log only. The stop raised before the
  phase recorded them.

**Phase 2, `recommendations`: exit 0, 1 load.**

- The self alias wait ended `not_within_bound` after 5008 ms, and the page
  still served exact. People gate v2 fired N1 1, R1 1 and R2 1 and withheld the raw;
  the skeleton was kept.
- The switch is two labelled checkboxes: Received checked, Given not. The
  first view: 0 entries and 0 member links.
- Given pressed once: Given checked, Received not. Its view: 0 entries and 1
  member link.
- Received pressed back: restored True.
- The section's disclosure drew 2 items and closed on its first Escape.

**Phase 3, `otw_editor`, attended: exit 4, STOP-ALL, 1 load.**

- The loader proved his root again, and the member was the one E5 proved
  (`the member E5 proved True`). The R3 ruling's check held, in its passing
  direction.
- The card before the press: drawn 1, audience "Recruiters only", Edit in the
  card 1 (visible), hydrated 2, the top-card photo not framed.
- Edit pressed. The editor opened as a modal: buttons 3, checkboxes 1 (1
  checked), inputs 1, switches 1, links 1, headings 1, editors 1. Nothing in
  it was drawn as pressed (save or confirm 0). Its words: Delete 3, Next 3,
  Dismiss 1, Locations 1, On 1.
- The close (3 Escapes, then the Dismiss step) left a modal visible beyond
  those before the press. That is STOP-ALL `otw_editor_not_closed`. The runner
  closed its tab, and the session ended.
- The window was `raised_unfocused` for this phase; it was `fronted` for
  phases 1 and 2.
- **No instrument read whether the close made a save request, or whether his
  card is unchanged.** The request summary and the card's after-read run only
  after a close succeeds. Nothing in the editor was pressed but the close
  attempts.
- **The answer is OPERATOR-OBSERVED** (08:43 IST, confirmed 08:44, relayed by
  the orchestrator's `_TEAM_LEAD_AFTER14.md`). His Open-to-Work card still
  reads "Recruiters only", with no green frame, and his photo is unchanged.
  OPERATOR-OBSERVED is its own class: he saw it, and no instrument of this
  lane measured it.

### 10.3 The close: no load after the STOP-ALL

- 08:40:57: the flag was lowered. No compare of his root was pending, so
  `root_settle` had nothing to settle, and it was not run: nothing loads after
  a STOP-ALL.
- The dedicated Chrome was closed BY ITS PID after its command line was
  checked (the debugging port and the dedicated profile). 0 processes were
  left on the profile and 0 listeners on 9224.
- 08:41:08: `os_check` showed 9224 down, 0 clients, no Chrome on the profile,
  no lock, no flag. His own Chrome was untouched.
- The session folder is preserved in the main checkout's gitignored
  `_state/preserved/live14-2026-11-28`: 24 files, each identical by sha256. No
  raw page was kept (`raw_kept` False in both readings that carry it).

### 10.4 The ledgers

- The session ledger: 3 loads, 0 searches.
- The pinned account ledger: 3 records for session 14
  (`live-s13/14/live_census`), so 3 in the trailing 12 h and 37 free. They
  leave the window at 20:39 IST.
- The two ledgers agree at 3.

### 10.5 The two close failures, measured offline

`skeleton_delta.py` (disposable, the lane's scratch) counts tags and close
words in the tracked skeletons. It prints no page text.

- **The Open-to-Work editor is a native `<dialog open>`** (VERIFIED).
  - The press added ONE `<dialog>` carrying `open`; the page's four other
    `<dialog>` elements stay closed. It also added 3 buttons, 1 input and 1
    label. Counted as an element's whole text or label, Dismiss, Delete and
    Next each appear once more.
  - After the 3 Escapes and the Dismiss step, the page's skeleton is
    byte-identical to the settled open one.
- **The room guard did not skip the Escapes** (DERIVED). Offline, against the
  same ledgers, `press_room()` returns None for a call with 1 load.
- **UNVERIFIED: why the dialog stayed.** Neither is it known whether the
  Dismiss control was found and pressed, because the close path records
  nothing when it raises. Two candidates, for 14b to measure offline first:
  - the Escapes reached an element outside the dialog (the window was
    `raised_unfocused`);
  - the dialog takes no Escape, and needs its own control pressed inside
    `dialog[open]`.
- **This was the editor's first live press.** Session 12 never pressed Edit:
  its record lists E37' as not loaded. So the close rule had never met the
  editor. The STOP-ALL did what session 12's check V3 built it for: it
  refused to call the editor closed.
- **The photo press added no dialog** (VERIFIED).
  - It added 152 `div`, 58 `span`, 47 `p`, 29 `a`, 14 `figure`, 14 `img`, 7
    `h2`, 7 `button`, 5 `section`, 5 `input` and 5 `label`.
  - No close word was added (Dismiss, Close, Edit and Next unchanged).
  - The 5 inputs are what 119.2's panel rule counts as a panel opened.
  - After 3 Escapes the skeleton is byte-identical.
- **A reading, not proven:** five sections, with headings, images and links,
  read like profile sections that rendered late, not a panel the press
  opened. If so, the stop was a false `did_not_close`. UNVERIFIED either way.

### 10.6 What 14a did not reach (all to 14b)

- **Not run because of the STOP-ALL:** phases 4-8, 10-22, 24, 25 and 27-29.
- **Not run for want of their items:** phases 9 and 26. E5's skill items were
  never read.
- **Not supplied (the GO):** phases 23 and 30, "no operator-named post" and
  "no operator-supplied profileId".
- **From phase 1:** rank 31's press, the scroll pass and the custom button.
- **From phase 3:** rank 24's close and the card's after-read.
- **14b's own lines:** ranks 2, 149 and 151, and the composer-address route
  for M M28 and M M54.

### 10.7 Rows moved: none

Every line was a capture, and a capture moves no row by itself.

- The capture queue's `captured_already` cells for ranks 23 and 24 now name
  the session-14 skeletons.
- `tests/fixtures/live14/` holds 11 tracked copies. Two of them are
  byte-identical "not closed" copies, kept as the stops' evidence.

### 10.8 What needs the orchestrator

1. **His Open-to-Work card after the STOP-ALL: answered, OPERATOR-OBSERVED**
   (10.2, phase 3). It still reads "Recruiters only", with no green frame, and
   his photo is unchanged. The next live session still reads the card before
   anything else on his root, so an instrument measures it too.
2. **14b's GO waits on the close failures** (10.5). Its runner needs, each red
   first and reviewed, with its own READY:
   - the close path recording which steps ran;
   - a phase stop recording what was read before it;
   - the Open-to-Work close aimed inside `dialog[open]`;
   - the panel rule kept apart from sections that render late.
3. **The account:** 37 free now. Session 14's 3 leave the window at 20:39 IST.

### 10.9 The orders after the STOP-ALL

These are `_TEAM_LEAD_AFTER14.md` (the orchestrator, 2026-11-28 09:00 IST). It
was deleted as the ack in the commit that adds this section. NO LIVE LOADS:
everything below is offline.

1. The close-out: the record, the skeleton export, the ledgers reconciled at
   3. Done in this record's section 10, with his check recorded as
   OPERATOR-OBSERVED.
2. The close-failure diagnosis, from the skeletons:
   - the native-`<dialog>` hypothesis tested RED FIRST against both
     skeletons;
   - the close sequence AND its check fixed, through the cold reviewer as in
     rounds 1-5.
3. 14b's runner, built on that fix, with its own READY and pins. It covers:
   - phases 4-29;
   - phase 1's unreached parts (rank 31's press and the skill ids);
   - phases 9 and 26;
   - ranks 2, 149 and 151;
   - phases 23 and 30, only if he volunteers their items;
   - the composer-address route for M M28 and M M54.
4. Merge master (9aa4c94 or later), then lane CI plus the full matrix, by
   sha. Then FINAL, then HOLD.

There is no GO for 14b until the close fix is reviewed. 14b's GO comes from
the orchestrator, with him at the console. Master 9aa4c94 is already merged
(the merge commit after section 10's close-out). Item 4 merges again if
master has moved by then.

## 11. Session 14b, PHASE A (offline): the close fix and the 14b table

Everything here is offline: zero loads, no browser started or attached, 9224
untouched, the flag never raised. The runner and its checks live in the main
checkout's gitignored `_state/live-runner/s14b/`.

### 11.1 The diagnosis, red first against both skeletons

`close_checks_s14b.py` drives the runner's REAL close path (`otw_capture`,
`press_open`, `otw_close`, `close_all`, `_click`, `press_read_close`) and the
panel rule's own scripts. It runs in a local headless Chromium with every
request aborted, on session 14's tracked skeletons. A skeleton holds no
script, so what LinkedIn's page does with a key or a click is MODELLED, one
hypothesis per model. Each model works on the captured editor's own
`<dialog>` and its own Dismiss:

| model | what it holds | session 14's runner | 14b r1 |
|---|---|---|---|
| `escape_inside` | the dialog hears Escape only when focus is inside it | STOP-ALL `otw_editor_not_closed`, the dialog open (the live outcome) | closed by `escape_1` |
| `covered` | a click cannot reach Dismiss; Enter on it works | STOP-ALL, the dialog open (the live outcome) | closed by `dismiss_enter` |
| `click` | Dismiss closes on a click | closed by `dismiss` | closed by `dismiss` |
| `none` | nothing closes it | STOP-ALL | STOP-ALL, with every step recorded |

- **Two models reproduce the live outcome on session 14's runner**
  (VERIFIED): Escape heard only inside the dialog, and a Dismiss the pointer
  cannot reach. The `click` model closes the dialog even on session 14's
  runner. So had LinkedIn's Dismiss worked on a dispatched click, the old
  runner would have closed it.
- **DERIVED, from timing only:** the phase ended at 08:40:02.8, about 20 s
  after the Edit press, which is the Dismiss press's pace. That fits a
  dispatched Dismiss click that changed nothing. It does not fit a click that
  timed out (5 s more), or no Dismiss press at all (about 10 s less).
- **UNVERIFIED: why the live dialog ignored both.** The window was
  `raised_unfocused` for that phase only.
- **The photo press, on the real pair** (VERIFIED, the runner's own
  `FORM_SIGS_JS` and `FORM_DELTA_JS` across the two skeletons):
  - session 14's runner counts 5 added checkboxes;
  - r1 counts 0, and 5 `in_main_sections`;
  - all three real panels still count, and identically on both runners:
    session 13's jobs All filters 29, session 12's content All filters 13,
    and session 12's people All filters 11.

### 11.2 The fix: r1 (`runner_s14b.py`, built from `8094c4a0` by `patch_s14b_r1.py`)

- **K1.** The close path records every step it takes (`close_steps`): each
  Escape, the Dismiss found or not, and its press `clicked`, `not_actionable`
  or `no_room`, with the modals visible after each. A failed close leaves
  the press's reading in the session state.
- **K2.** A native `<dialog open>` the press opened is closed inside itself:
  - focus moves onto its own Dismiss, with no press, before each Escape;
  - Dismiss is looked for inside that dialog;
  - a Dismiss the pointer cannot reach is pressed by Enter, only while it
    holds the focus, checked before and after the pace;
  - each close gets a 2.5 s grace.
- **K3.** A control added inside `main`'s sections is the page rendering on,
  never a panel the press opened. It is counted apart.
- **K4.** The Open-to-Work editor's request summary is made on every exit, a
  STOP-ALL's included.
- **K5.** Phase 1 records its readings before each of its presses.
- **K6.** A phase that presses an editor, an overlay or a self-root link (the
  self block and the attended set) runs only with the window in front. It is
  refused before any load otherwise. The evidence is thin: one failure while
  `raised_unfocused`, against the closes that held while `fronted`. It fails
  toward not pressing.
- **K7.** The session directory is `live15`, because the harness admits only
  `live` and one or two digits. 14b is a sitting of its own.

**Red first** (VERIFIED, `close_checks_s14b.py`):

- session 14's runner: 0 of 9 red-class checks pass, and 6 of 6 controls;
- r1: 9 of 9, and 6 of 6.
- Among the controls, a dialog nothing closes is still STOP-ALL on r1, and the
  three real panels still count as panels.

**Nothing regressed on r1** (VERIFIED):

- session 14's 82 gate checks, repointed to `live15`: 82 of 82;
- session 12's Open-to-Work checks: 8 of 8;
- the entry refusals: 14 of 14, each before any browser contact, the pinned
  store unchanged.

### 11.3 The 14b table: r2 (`patch_s14b_r2.py`, on r1 as reviewed)

- **K8.** `recommendations` (done in 14a) and `otw_editor` (not in the
  orchestrator's 14b list) are not runnable.
- **K9.** Rank 6's Archived round trip (M M28, M M54) rides the composer's
  page, under the ruling on section 9, item 3:
  - the shipped `linkedin_list_conversations` lands it, and must report that
    it opened nothing;
  - a landing on a thread is STOP-ALL; a landing anywhere else presses
    nothing;
  - then session 13's `_archived_round_trip` runs. From r2b on, its menus are
    closed here by their own trigger, never by Escape, and the watch is held
    from before the tool's load (round 2);
  - nothing is typed (M M34 is not in the ruling).
- **K10.** Rank 151, part 1: the admitted `/my-items/saved-posts/`, loaded
  once, read-only, skeleton only.
- **K11.** The flag and the pinned ledger's records carry session 15, so 14a's
  3 records and 14b's are told apart.
- **Red first** (VERIFIED, `table_checks_s14b.py`): r1 passes 0 of 9, the r2
  candidate 9 of 9, and both pass the control.

**What 14b cannot hold** (measured on disk; the orchestrator was told
2026-11-28 at about 09:50):

- **Rank 2 cannot share a session with C-SRCH-3a.** Each takes 3 searches,
  and the cap is 5.
- **Rank 149's deletion is aimed at the Drafts list** that rank 1 (phase 12)
  captures first, and 14a never reached it.
- **Rank 151's save and unsave ride a post he names.**

The default, until the orchestrator rules otherwise:

- all three go to 14c (only part 2 of rank 151);
- 14b keeps phase 4's searches.

### 11.4 The cold review

The reviewer of rounds 1-5 was resumed, cold to the fix. Each round's report
is in the lane's scratch under `review-s14b/`.

**ROUND 1, on r1 (`93d7fd3e`): no BLOCKER, one MAJOR, three MINOR.**

- **What 14a's own evidence says.** This is the review's section 0, from the
  preserved files' times and its own timing of `_click`.
  - The Dismiss click was dispatched 0.03 s into its run, so it was neither
    covered (that raises at 5.0 s) nor refused.
  - The dialog was byte-identical 1.5 s later.
  - So the shape 14a supports is a Dismiss that closed LATE, or a page that
    ignored the click. It is not the covered shape K2's Enter fallback was
    for.
  - K2's 2.5 s grace is the part of the fix that meets the evidence.
- **MAJOR-1: K2's Enter fallback could activate another control.**
  - The focus can move between the last focus check and the key. The
    `press_room` store guard sits in between.
  - Shown: Delete activated once on a synthetic dialog.
- **MINOR-1: K3 discounted every control inside any section of main**, so an
  inline panel in an existing section was left open, as "nothing opened".
- **MINOR-2: the close checks wrote nothing to the real ledgers, but nothing
  stopped them from doing so.** The session ledger and the pinned store were
  not redirected, and the CDP variables were set.
- **MINOR-3: the check set had no model for the late close, nor for the two
  findings.**
- **NITs:**
  - K6 held three readers;
  - it was checked after rank 69's file was read;
  - the grace reads a replaced dialog as closed. The Open-to-Work path's modal
    count still stops on that.

**r1b (`ba0aa6bb`, `patch_s14b_r1b.py`), each finding fixed red first:**

- **MAJOR-1:** the Enter fallback is REMOVED. A Dismiss the pointer cannot
  reach stays STOP-ALL, as in session 14.
- **MINOR-1:** K3 discounts only a control whose nearest section of main did
  NOT exist when the press's snapshot was taken.
- **Section 0:** at a native dialog's `did_not_close`:
  - OBSERVE-ONLY readings are recorded: the document's focus and visibility,
    the dialog's `:modal`, the focus inside it, and whether the Dismiss's
    centre is the Dismiss;
  - then its own evidence is watched 15 s more, pressing nothing;
  - a dialog that closes in that time is `closed_late`.
- **NIT:** K6 holds only phases that reach a press. The window is checked
  BEFORE any item is read.
- **MINOR-2:** the checks redirect both ledgers and the store, and drop the
  CDP variables.
- **MINOR-3:** the checks gained the late-close models (2.5 s and 6 s), the
  focus race, K3's inline panels (the reviewer's and the photo's own real
  checkboxes revealed in place), and K6 before the items.

**The close checks, three runners** (VERIFIED, `close_checks_s14b.py`):

| runner | red (11, red on session 14's runner) | red-r1 (8, round 1's findings) | controls (7) |
|---|---|---|---|
| `runner_s14` | 0 of 11 | 6 of 8 (its two K6 checks need K6) | 7 of 7 |
| `runner_s14b_r1` | 9 of 11 (the late close and the observe readings are r1b's) | 0 of 8 | 7 of 7 |
| r2 (`c6f6fe2e`, on r1b) | 11 of 11 | 8 of 8 | 7 of 7 |

The 14b table's checks: r1b passes 0 of 9, r2 passes 9 of 9.

**ROUND 2, on r2 (`c6f6fe2e`): a warm re-check and a cold review of K8-K11.
No BLOCKER, no MAJOR, three MINOR, one NIT.**

- **Round 1's findings:** every one CLOSED on r2, re-run with the reviewer's
  own probes. The focus race now activates nothing; the late closes read
  `dismiss` and `closed_late`; the inline panel counts.
- **The lane's add-on is agreed:** K6 had moved ahead of two entry refusals.
  The reviewer's refined order is: every refusal first, and the id's file
  deleted last of all, after the preflight and the driver lock.
- **MINOR-A:** a panel drawn inside a section the press REDRAWS was still
  discounted.
- **MINOR-B (K9):** K9 pressed Escape on the composer's page, where Escape was
  never measured.
  - On a pessimistic model, an Escape that leaves compose lands the
    conversation LinkedIn chooses: the unread top row.
  - The guard stops only after that.
- **MINOR-C (K9):** the document watch started after the shipped tool's load,
  so a document in that window was in no ledger.
- **NIT:** `NEEDS_FRONTED` still named the Open-to-Work editor.

**r2b (`patch_s14b_r2b.py`), each fixed red first:**

- **E1:** the entry runs `parse_items`, then judges the id's files without
  deleting, then the required items, then K6, the preflight and the driver
  lock. Only then is the id's file deleted.
- **MINOR-A:** a control is "late" only when main's sections also GREW over the
  press.
- **MINOR-B:** on the composer's page, the round trip closes its menus by
  their own trigger, NEVER by Escape. Ending off the composer's path is a phase
  stop.
- **MINOR-C:** the watch is held on our own tab from BEFORE the tool's load,
  outside its session.
- **NIT:** fixed.

`composer_checks_s14b.py` runs the round trip END TO END, on the reviewer's
synthetic composer (its menus toggle on their own trigger). It goes through
the shipped `linkedin_list_conversations`, with the call armed and both
ledgers and the store redirected (VERIFIED):

| mode | r2 | r2b |
|---|---|---|
| inert (control) | the round trip runs, the folder is restored | the same |
| an Escape that leaves compose | 3 Escapes, the unread top row opened 3 times, then STOP-ALL | 0 Escapes, nothing opened |
| a document 30 ms after the load | 2 served, 1 in each ledger | 2 served, 2 in each ledger |
| the address ends off the composer's path | recorded, exit 0 | a phase stop (`address_moved`) |

In no mode, on either runner, was a row pressed.

### 11.5 The 14b plan

The order is section 1's, by `rows_per_load`, with:

- 14a's done line and the Open-to-Work editor out;
- the composer's Archived round trip (K9) and rank 151's read (K10) OUT, both
  to 14c, by the orchestrator's 14b scope (11.6).

  Before that ruling, K9 had been moved to last but one. Its B2 rule makes any
  failure after Archived a STOP-ALL, and its close by its own trigger on the
  composer is unmeasured. Each captured row and folder trigger carries
  `aria-expanded` (VERIFIED, 4 skeletons), but no capture shows a re-press
  closing one.

The session directory is `live15`: 40 loads and 5 searches of its own, under
the account's 40 in the trailing 12 h.

| # | phase | rank | most | expected | searches | items | attended | needs the window in front |
|---|---|---|---|---|---|---|---|---|
| 1 | `profile` (E5, rank 31's press, the skill items) | 3, 31 | 3 | 1 | 0 | -- | yes (31) | yes |
| 2 | `c_srch_3a` (TOGGLE-FIRST) | 132 | 3 | 1 | 3 | `job_kw` | -- | -- |
| 3 | `newsletter_form` | 150 | 3 | 1 | 0 | -- | -- | -- |
| 4 | `discovery` | 161 | 1 | 1 | 0 | -- | -- | -- |
| 5 | `featured` | 34 | 1 | 1 | 0 | -- | -- | -- |
| 6 | `manage_syncing` | 158 | 1 | 1 | 0 | -- | -- | -- |
| 7 | `skill_form` | 40, 102 | 1 | 1 | 0 | `skill` (named off E5) | -- | -- |
| 8 | `intro_landing` | 103 | 1 | 1 | 0 | -- | -- | -- |
| 9 | `contact_info` | 30 | 3 | 1 | 0 | -- | yes | yes |
| 10 | `article_drafts` | 1 | 3 | 2 | 0 | -- | -- | -- |
| 11 | `invitation_filter` | 26 | 2 | 1 | 0 | -- | -- | -- |
| 12 | `permalink_menus` | 95 | 3 | 2 | 0 | `member_post`, `page_post` | -- | -- |
| 13 | `key_skills` | 102 | 1 | 1 | 0 | -- | yes | -- |
| 14 | `connections_pills` | 109 | 2 | 1 | 0 | -- | -- | -- |
| 15 | `creator_hub` | 111 | 2 | 1 | 0 | -- | -- | -- |
| 16 | `notifications_card` | 115 | 2 | 1 | 0 | -- | -- | -- |
| 17 | `self_variant` | 117 | 2 | 2 | 0 | -- | -- | -- |
| 18 | `learning_goal` | 144 | 3 | 1 | 0 | -- | yes | yes |
| 19 | `alert_row` | 145 | 3 | 1 | 0 | -- | yes | yes |
| 20 | `learning_saved` | 147 | 1 | 1 | 0 | -- | -- | -- |
| 21 | `post_analytics` | 154 | 1 | 1 | 0 | `own_post`, ONLY if he volunteers it | yes | -- |
| 22 | `search_history` | 156 | 1 | 1 | 0 | -- | -- | -- |
| 23 | `download_data` | 157 | 1 | 1 | 0 | -- | -- | -- |
| 24 | `skill_insights` | 71 | 1 | 1 | 0 | `skill_index` (named off E5) | -- | -- |
| 25-27 | `self_press` x3 (About, profile language, services) | 64, 67, 68 | 3 each | 1 each | 0 | -- | yes | yes |
| 28 | `self_press_volunteering` | 69 | 3 | 1 | 0 | his profile id, ONLY if he volunteers it | yes | yes |
| -- | `root_settle`, only while a compare of his root is deferred | -- | 2 | 1 | 0 | -- | -- | -- |

**The totals** (DERIVED from the table), without phases 21 and 28: 53 most
loads, 29 expected, 3 searches.

**How far 14b reaches** (DERIVED, by the GO's stop rule: stop when the next
phase's most loads would pass what is free):

- with 37 free (before 20:39 IST): phases 1-18 at most loads, or all of them
  at the expected spending;
- with 40 free (after 20:39 IST): phases 1-19 at most loads, or all of them
  at the expected spending.

**K6 asks one thing of him:** keep the dedicated Chrome in front while a "yes"
phase in the last column runs. A refusal costs no load; the phase is simply
run again.

**K6's reach, by the module's own call graph** (VERIFIED,
`which_phases_press.py` on r2b; on r3d, after K9 left, see 11.7):

- 17 runnable phases reach a press.
- K6 holds the 9 that press an editor, an overlay, a self-root link or the
  composer's menus. Each of the 9 reaches a press, and each is runnable.
- The other 8 press menus, pills, switches or disclosures, and are not held:
  `article_drafts`, `c_srch_3a`, `connections_pills`, `creator_hub`,
  `invitation_filter`, `newsletter_form`, `notifications_card` and
  `permalink_menus`. Their close failures stay as they were in session 14,
  each a phase stop or a STOP-ALL by its own rule.

### 11.6 Round 3, the orchestrator's 14b scope, and r3

**ROUND 3, on r2b (`1414e8d8`): a warm re-check, with no BLOCKER and no
MAJOR.**

- **Closed:** MINOR-A, MINOR-C, the NIT, E1, and MINOR-B's Escape and its end
  check. Each was re-run on r2b and on r2, red on r2 and green on r2b. E1 was
  run in process with seven cases.
- **Not closed: MINOR-B2.** A folder press on the composer could still route
  to a conversation and post a read receipt before the guard reads the
  address. On a pessimistic model it opened the unread top row. The fix of
  record is a write block for the length of the round trip.
- The reviewer's three ways to close MINOR-B2: land the write block, accept it
  by name, or run 14b without the composer.
- **NIT-1:** a close by trigger left no step, so a failed re-press could not
  say whether it was made.
- **NIT-2:** the lane's preflight keep case had not been shown red.

**THE ORCHESTRATOR'S 14b SCOPE** (`_TEAM_LEAD_14B_SCOPE.md`, 11:2x IST, deleted
as the ack before r3 was built; a copy is in the lane's scratch):

- **14b holds only built-and-reviewed phases, plus the close fix.**
- **OUT to 14c, each with its own review and READY:**
  - K9. MINOR-B2 is closed for 14b by the reviewer's third way. In 14c K9
    comes back behind a network write block: non-GET requests aborted and
    recorded, a block is STOP-ALL, the route removed on every exit, and the
    route shown in the path;
  - K10;
  - ranks 2, 149 and 151's part 2;
  - the Open-to-Work re-press.
- **Rank 2 against C-SRCH-3a is answered:** C-SRCH-3a stays in 14b. Review
  status outranks rows per load.
- **ADDED to 14b, Chrome's teardown and start:**
  - the operator saw a "Restore pages?" bubble after every session;
  - a graceful close first;
  - `--hide-crash-restore-bubble` with no session restore;
  - the tabs at the first attach.

**r3 (`947f8d73`) and r3b (`448f0f26`, `runner_s14b.py`):**

- **S-1:** K9 and K10 are out of `PHASES`, and their code stays for 14c.
- **S-2:** the observe-only readings and the 15 s watch run at ANY close stop,
  not only a native dialog's. They read the document's focus and visibility,
  whether a modal is open, the focused element's tag, and whether the trigger
  is the element at its own centre.
- **S-3: `tabs_check`.**
  - It reads the DevTools port's `/json/list` by HTTP, with no CDP client.
  - It keeps counts only.
  - It passes only exactly one page, none of it on LinkedIn. Anything else is
    a STOP before load 1, a dead port included.
- **NIT-1 (r3b):** the trigger re-press, Cancel and the declared re-press are
  close steps, each with what became of its press.

**THE CHROME ITEMS** (as round 4 reviewed them; each was hardened after it,
see 11.7):

- **The teardown, `close_chrome_s14b.py`:**
  - the PID is judged first: chrome.exe, this port, this profile;
  - then CDP `Browser.close`, with the process handle waited on up to 10 s;
  - only then the PID judged again and killed;
  - never by image.
- **`teardown_checks_s14b.py` (VERIFIED, 7 of 7)** runs throwaway Chromiums,
  never 9224 or his profile:
  - while running, a profile reads `exit_type` Crashed;
  - the graceful close leaves Normal;
  - a kill leaves Crashed. That is the red half: the state behind a "Restore
    pages?" bubble;
  - it refuses a PID that is not chrome.exe, and a chrome.exe on the right
    port with another profile.
- **`scripts/start_chrome.ps1` (TRACKED):**
  - it passes `--hide-crash-restore-bubble`. The installed Chrome
    158.0.8127.88's binary carries that switch: VERIFIED by reading
    `chrome.dll`, with no Chrome started;
  - ONLY while no Chrome has the profile open, it sets a profile left Crashed
    back to Normal. It changes that one literal value, writes UTF-8 without a
    BOM, and reports the value before and after.
- **Its test, `tests/test_start_chrome_restore_guard.py`:** 4 of 4 on the
  edited script, 4 failed on HEAD's.
- **UNVERIFIED: which exit made the bubble he saw.** The dedicated profile reads
  `exit_type` Normal now, after 14a's teardown by `taskkill /PID`.

### 11.7 Round 4, the orchestrator's final rulings, and r3c and r3d

**ROUND 4, on r3b (`448f0f26`): a warm close-out with 0 blockers, 0 majors,
0 minors and 3 NITs.**

- **Closed:** NIT-1, and NIT-2. The preflight keep case is red on r2 and
  green on r3b.
- **NIT-3:** `tabs_check` was a step in the run order, not a gate in code.
- **NIT-4:** the teardown's judge did not tie the port to the PID, and
  matched the profile by substring.
- **NIT-5:** the starter's guard replaced every occurrence and wrote in
  place, and the startup setting was not read.

**THE ORCHESTRATOR'S FINAL RULINGS** (`_TEAM_LEAD_14B_FINAL.md`, 11:5x IST,
deleted as the ack in this commit; a copy is in the lane's scratch):

1. **Phases are ruled by CONTENT:**
   - rank 31's add-a-position editor is IN;
   - rank 69's volunteering press runs only if he volunteers his profile id
     at the GO;
   - any other self-press that was not in 14a's phases 4-29 is OUT, to 14c;
   - READY states the final phase list by content.
2. **His profile is the main checkout's `_state/chrome-profile`.**
   - 14b starts Chrome with the MAIN checkout's `scripts/start_chrome.ps1`,
     after the orchestrator fast-forwards master to this lane's certified
     head.
   - READY names a head that carries the script fix, has passed lane CI and
     `--full` by sha, and descends from master `9aa4c94`.
3. **The three NITs are REQUIRED:**
   - **NIT-4:** the listener's owning PID equals the judged PID, and the
     profile path matches EXACTLY; if either check fails, no close, no kill,
     a report;
   - **NIT-3:** the tabs check is enforced in code before load 1;
   - **NIT-5:** the guard edits only the two keys, JSON-aware, through a temp
     file and an atomic replace, only while Chrome is down; the startup
     setting is read and recorded, never changed.

**r3c (`90327396`): NIT-3, in code.**

- The meter refuses load 1 of the session unless `tabs_check.json`:
  - reads answered, exactly one page, and none on LinkedIn;
  - is not older than the session's flag;
  - was taken on the browser LAUNCH the port names now.
- A launch is named by a 16-hex digest of the browser endpoint that
  `/json/version` names. That is one value per launch, and the endpoint
  itself is never kept or printed.
- `tabs_check` keeps the digest, and STOPs when the port names none.
- The launch condition goes past the ruling's words. It stops a reading
  taken before a Chrome restart from letting load 1 through.
- **Red first** (VERIFIED, `tabs_checks_s14b.py`; the runner's real meter
  over a fake navigation, an in-memory ledger and a stubbed account meter):

  | runner | its r3 class (T1-T5) | its r3c class (T6, G1-G4, G6, G8) | the control (G5) |
  |---|---|---|---|
  | r3c | 5 of 5 | 7 of 7 | 1 of 1 |
  | r3b | 5 of 5 | 0 of 7 | 1 of 1 |
  | r2b | 0 of 5 | 0 of 7 | 1 of 1 |

- The gate and composer harnesses stub the gate (a named difference). Its
  own checks are the ones above.

**r3d (`4258cf65`, `runner_s14b.py`): the phases by content.**

- Phase 1 is 14a's phase 1, which is not in 4-29. Besides rank 31's press it
  carried three self-presses: the top card's opener, his photo, and Add
  custom button.
- In 14b each of the three is found and counted, and never pressed
  (`PHASE1_OTHER_SELF_PRESSES = False`). Phase 1 presses rank 31's
  add-a-position link only. Its most loads stay 3, an upper bound.
- The rows those three presses serve go to 14c with them.
- **Red first** (VERIFIED, gate check H2: a top card that draws all three,
  each counting its clicks):
  - on r3c, the opener, the photo and Add custom button were each pressed
    once. FAIL, and the presses show the synthetic controls are found;
  - on r3d, none of them was pressed, and rank 31's link was pressed once.
    PASS;
  - the gate's other 82 checks still pass on r3d: 83 of 83, and 0 of the 78
    in the red class failed.
- **K6's reach on r3d** (VERIFIED, `which_phases_press.py`):
  - 16 runnable phases reach a press, and K6 holds 8 of them: `profile`,
    `contact_info`, `learning_goal`, `alert_row`, and the four `self_press`
    phases;
  - the other 8 are the same as on r2b.

**NIT-4: the teardown (`close_chrome_s14b.py`, `6102384c`).**

- The profile is matched by the whole `--user-data-dir` value, normalised
  and case-folded.
- The port's set of listeners must EQUAL the judged PID. If another process
  listens, or two do, or none does, nothing is closed and nothing is killed:
  a report, exit 2.
- **Red first** (VERIFIED, `teardown_checks_s14b.py`; throwaway headless
  Chromiums on ports 9334-9340, never 9224 or his profile; a quiet box):

  | tool | passed | red |
  |---|---|---|
  | `close_chrome_s14b.py` | 11 of 11 | -- |
  | its r1b (the fix before the no-listener ruling, which fell back to the kill) | 10 of 11 | T8 |
  | its r1 (round 4's object) | 7 of 11 | T5, T7, T6, T8 |

- On r1, T5's `Browser.close` went to the port and reached the OTHER
  browser. It closed it, and the judged browser was then killed. That is the
  hazard NIT-4 named, measured.
- **MEASURED:** one port number had two listeners because the second
  Chromium's DevTools server fell back to `::1` when `127.0.0.1` was taken.
  This held in 3 of 3 quiet runs. A note of mine had said that Windows lets
  two listen on one address. That was wrong, and the tool's docstrings are
  corrected.
- **MEASURED: the graceful close is fast to answer and slow to exit.** The
  reply comes in 0.02 to 0.04 s. The process then took from 3.37 s to past
  10 s to exit, across the runs of T1 and T4b on throwaway Chromiums.
  - One run went past 10 s twice, in T1 and T4b, and fell back to the kill.
  - An earlier series did the same on r1 and r1b, while a tree walk of mine
    loaded the disk.
  - The cause of the slow exits was not measured.
- **So the wait is 30 s, not the ruling's "about 10 s"** (r6). The graceful
  path is what keeps the profile clean, and the kill stays the fallback.
  This departs from the ruled number, on that measurement.

**NIT-5: the starter (`scripts/start_chrome.ps1`, tracked).**

- **JSON-aware:**
  - the file is parsed, and only `profile.exit_type` (Crashed to Normal) and
    `profile.exited_cleanly` (false to true) change;
  - each changes by its one literal, which must occur exactly once;
  - the result is parsed again and compared with the original, every other
    key included, before anything is written;
  - it is written beside the file without a BOM and swapped in by
    `File.Replace`;
  - all of this only while no Chrome has the profile.
- **The startup setting is read and reported, never changed:**
  `session.restore_on_startup` and the startup pages.
  - "Continue where you left off", a LinkedIn startup page, or a Preferences
    file that cannot be read are each a warning.
  - Under `-RefuseSessionRestore`, each is a refusal (exit 5).
  - The unreadable case goes past the ruling: what such a profile would
    reopen cannot be ruled out.
- **Red first** (VERIFIED, `guard_checks_s14b.py`: the guard cut out by its
  own markers and run alone on synthetic profiles). The counts on the final
  script, and on every earlier copy, are in r6 and the final pass, below.
- **Its tracked test** was rewritten to read the script's code with its
  comment lines stripped. Its counts are below too.
- This is the version round 5 reviewed (`307aa411`). Round 5 found that its
  startup read missed `Secure Preferences`.

**ROUND 5, on r3d (`4258cf65`), the teardown (`6102384c`) and the start
script (`307aa411`): a warm close-out with 0 blockers, 0 majors and
0 minors.**

- **Closed:** NIT-3 and NIT-4, as ruled. The reviewer's own probes covered
  the gate case by case, through the meter and end to end, and swept all 29
  phases with no reading: 28 stopped at the gate, and `root_settle` loaded
  nothing. The teardown's judge was run in process, 10 of 10.
- **Section 1:** r3d implements it, and no other path presses the three.
- **NIT-5, NOT closed in one clause.** The startup setting was read from
  `Preferences` only. On Windows Chrome keeps a tracked pref's value in
  `Secure Preferences`. The reviewer read his profile for names and counts
  only: all 12 tracked values that hold one hold it there. So the record
  would read "absent" exactly when the setting is set.
- **`found`** must be a STOP, read from the outcome field. Both outcomes
  exit 0.
- **NIT-6 (new):** a listener read that timed out escaped as a traceback,
  with no report.
- **NIT-7 (new):** nothing tied the port to the dedicated profile at the
  attach.
- **The close checks' crash in `final/`** was the lane's own doing. A chunk
  on r3c was stopped mid-run when r3d superseded it, and its process tree
  was killed by PID, so the harness's Chromium died under it. That run's
  output was the one on disk. On r3d the same checks ran to completion at
  13:11 (24 of 24, and 7 of 7), and no harness change was needed.

**THE ORCHESTRATOR'S RULING ON ROUND 5** (`_TEAM_LEAD_14B_R5.md`, 12:5x IST,
deleted as the ack in this commit; a copy is in the lane's scratch):

1. NIT-5 finished: read both files, red first on the reviewer's two cases,
   and measure on a THROWAWAY profile where Chrome 158 writes the setting.
2. NIT-7 in CODE: at the attach the tabs check confirms that the port's
   listener runs the dedicated profile, by NIT-4's exact match. A `found`
   whose Chrome fails it is a STOP before load 1. READY's procedure also
   reads the outcome field.
3. NIT-6: a report and a non-zero exit, never a traceback.
4. The final pass on the final sha, with the close checks completing.

**MEASURED, where Chrome 158 writes the setting** (VERIFIED,
`measure_restore_pref_s14b.py`):

- The setup: the installed Chrome 158.0.8127.88, headless, on a THROWAWAY
  profile and port 9346, every host mapped to NOTFOUND. Never his profile.
- The control: never set, the setting is in neither file. `Secure
  Preferences` already holds its MAC.
- Then it was set to 1 the way the settings page sets it
  (`chrome.settingsPrivate`, read back 1), and the browser closed gracefully.
  The value is in `Secure Preferences` ONLY: `Preferences` has no such key.
- So the reviewer's DERIVED is VERIFIED for this build. A read of
  `Preferences` alone misses it every time.

**r3e (`fd3bf239`, `runner_s14b.py`): NIT-7, in code.**

- `tabs_check` judges the port's listener with the teardown's own judge,
  loaded from `close_chrome_s14b.py` (pinned). It must be exactly one
  listening PID on every address, chrome.exe, this port, and the whole
  `--user-data-dir` equal to the main checkout's `_state/chrome-profile`.
- Otherwise it is a STOP before load 1, and the reading keeps
  `dedicated: false`. The meter's gate on load 1 requires `dedicated: true`.
  So a `found` start whose Chrome is not the dedicated one is a STOP in code.
- **Red first** (VERIFIED, `tabs_checks_s14b.py`; the judge's two OS reads
  are replaced, so nothing of the machine is read):

  | runner | r3 | r3c | r3e (N2-N6) | control |
  |---|---|---|---|---|
  | r3e | 5 of 5 | 7 of 7 | 5 of 5 | 1 of 1 |
  | r3d | 5 of 5 | 7 of 7 | 0 of 5 | 1 of 1 |
  | r3b | 5 of 5 | 0 of 7 | 0 of 5 | 1 of 1 |
  | r2b | 0 of 5 | 0 of 7 | 0 of 5 | 1 of 1 |

  N2-N6 are: another profile (his everyday Chrome, say), two listeners, a
  listener that is not chrome.exe, a read that fails, and a profile that
  only starts with the dedicated one. On r3d, load 1 was made in each.

**The Chrome items, r6:**

- **NIT-5's clause (`scripts/start_chrome.ps1`):** `session.restore_on_startup`
  and `session.startup_urls` are read from BOTH files, and a value in either
  counts. A `Secure Preferences` that does not parse is a refusal under the
  switch. Neither file is written by the read, and the report says which file
  the value came from.
  - Red first (VERIFIED, `guard_checks_s14b.py`): the script 15 of 15;
    `307aa411` 12 of 15, with G12, G13 and G14 red.
  - Its tracked test: 8 of 8 on the script, 5 of 8 on `307aa411`, 0 of 8 on
    HEAD's.
- **NIT-6 (`close_chrome_s14b.py`):** a process read, a listener read or a
  `taskkill` that fails is reported, never a traceback. A failed listener
  read is `refused_listener_read_failed`, exit 2, with nothing closed.
- **NIT-7, also in the preflight (`os_check.ps1`):** every phase's preflight
  runs it, and STOP-ALLs `listener_not_the_dedicated_profile` on False.
  - Its judge read the FIRST listener row and matched the profile by
    SUBSTRING. Those are the two gaps NIT-4 closed in the teardown.
  - It now asks for exactly one listening PID on every address, a browser
    process naming this port, and the whole `--user-data-dir` equal to the
    dedicated profile, normalised and case-folded.
  - This covers every phase, not only load 1, so a browser swapped after
    load 1 is caught at the next phase's preflight.
- **Red first** (VERIFIED, `teardown_checks_s14b.py`: T9 in process, O1-O4
  on throwaway Chromiums):
  - the tool with the new `os_check.ps1`: 16 of 16. O1 reads True; O2, O3
    and O4 read False;
  - round 5's tool with the old judge: T9 red (the timeout escaped), and O2
    red (a prefix profile judged True);
  - also O4 red. A foreign browser held `127.0.0.1` and the judged one `::1`.
    The old judge's first row was the judged browser, so it said True, while
    the attach, which uses `127.0.0.1`, would drive the foreign one.

**ROUND 6, on r3e (`fd3bf239`), the teardown (`83d17023`), `os_check.ps1`
(`0134d152`) and the start script (`fe00bd14`): 0 blockers, 0 majors,
0 minors, and 0 NITs open.**

- **NIT-5's clause, NIT-6 and NIT-7 are CLOSED as the orchestrator worded
  them** (VERIFIED by the reviewer's own probes):
  - 21 synthetic profiles, `Secure Preferences` byte-identical after each,
    and no false refusal on his profile's shape today;
  - every failed read, and a failed kill, reported with a non-zero exit;
  - the attach's judge right across ten cases, every one passing on r3d;
  - `os_check`'s judge 10 of 10 on synthetic tables, against the old one's
    6 of 10.
- **No regression on r3e:** NIT-3's sweep of all 29 phases, the gate cases,
  phase 1 by content, the entry order and the close steps.
- **The named departure:** the 30 s wait. The reviewer saw no safety cost,
  only time: "at most 20 s more at a teardown whose browser is slow to
  exit".

**THE FINAL PASS** (VERIFIED, `final_pass_s14b.sh` run from a frozen copy,
serially, chunk by chunk, 13:34 to 14:48 IST). It ran on
the final runner `fd3bf239` (r3e), the teardown `83d17023`, `os_check.ps1`
`0134d152` and the start script `fe00bd14`. The outputs are beside the
runner, in `final/`.

| run | on | result |
|---|---|---|
| provenance | r3e | the harness, the package, the people gate and the slot reader from the worktree; the job pipeline from the installed skill |
| the close checks | r3e | red class 24 of 24, controls 7 of 7: they ran to completion |
| the table checks | r3e / r2b | 3 of 3 and the control, and K9's 14c code 6 of 6 / 1 of 3 (K8 and K10 red) |
| the tabs checks | r3e | 18 of 18 |
| the tabs checks, red sides | r3d / r3b / r2b | the r3e class 0 of 5 / the r3c class 0 of 7 and r3e 0 of 5 / 1 of 18; the control 1 of 1 on each |
| the close checks, red sides | s14 / r1 / r2 / r2b / r3 | each snapshot's own class red: 0 of 11 / 0 of 8 / 0 of 2 / 0 of 1 / 0 of 2; the controls 7 of 7 on each |
| the teardown checks | the tool, with `os_check.ps1` | 16 of 16; the graceful exits 1.73 s (T1) and 2.37 s (T4b) |
| the teardown checks, red sides | r2 with the old judge / r1b / r1 | T9, O2 and O4 red / and T8 / and T5, T7, T6 and T8 |
| the gate checks | r3e / r3c | 83 of 83, the red class 0 of 78 failed / 82 of 83, H2 red |
| the Open-to-Work checks | r3e | 8 of 8 |
| the composer checks (14c's kept code) | r3e | 3 of 3, the controls 2 of 2 |
| the entry refusals | r3e / r2 | every refusal as named, before any browser contact / not (NIT-2's red) |
| the start script's tracked test | the script / `307aa411` / json1 / nit5 / round 4's / HEAD's | 8 of 8 / 5 / 5 / 3 / 1 / 0 of 8 |
| the restore guard | the script / `307aa411` / json1 / nit5 / round 4's | 15 of 15 / 12 / 11 / 9 / 6 of 15 |
| the items | `live15` | every check passed: `842bced3`, identical to 14a's |

T1 and T1b also failed on all three older tools, and that was not by
design. Each of those runs followed another run's teardown. Its first
graceful exit took longer than the old 10 s wait, so the tool fell back to
the kill. The tool, which ran first, closed its browsers in 1.7 s and 2.4 s.
Its 30 s wait is the margin.

**THE WAITS** (the orchestrator's `_TEAM_LEAD_WAITS.md` and
`_TEAM_LEAD_SPLIT.md`, 14:1x and 14:3x IST, deleted as the ack in this
commit).

- **The orchestrator's measurement.** The pass above took 74 minutes, and
  the box was 86% idle through it. The waits were idle time, not work.
- **The cause** (VERIFIED). The runner was written for live pages. It
  settles after every load and press with 55 literal real-time sleeps, gives
  a close 2.5 s in 0.25 s polls, watches a close stop for 15 s, and bounds
  its condition loops in real time. On the checks' synthetic pages nothing
  renders late unless a model says so, so almost all of that time was idle.
  - The gate checks did NOT wait on the 20 s page pace: their meter already
    runs on a fake clock.
- **CHECK MODE** (`fastclock_s14b.py`): each in-process harness gives the
  runner and the harness an `asyncio` whose `sleep` is scaled by 0.1.
  Playwright, the pages' own timers and the runner's condition loops keep
  real time. A loop that never meets its condition still runs its real
  bound.
- **The named real-time exceptions:**
  - the Open-to-Work "race" model, a focus stolen 50 ms after the focus
    move, against Playwright's real latency;
  - gate check Q3, a document 0.4 s after its load, during the capture's
    settle;
  - the teardown's T1 and T4b, which time the graceful exit itself;
  - the gate's slow-answer models (Q1, Q1b, Q2, Q9, Q10), where the
    harness's own 3 s and 7 s route delays ARE the test.
  - The "slow" and "slow6" close models keep their place differently: their
    timers scale with the clock, as factor x 2.5 s and factor x 6 s.
- **In parallel:**
  - the gate runs in four slices;
  - the teardown runs in three slices on its own ports;
  - the tabs checks each take their own fake port;
  - the entry refusals run their cases six at a time.
- **Each step is now under 2 minutes, and every result matches the
  real-clock pass, case for case** (VERIFIED, `final_pass2_s14b.sh`,
  15:31 to 15:46 IST, `final2/`).

| set | before: the real-clock pass, serially | after: check mode | the runner's own sleeps, as check mode's clock counted them |
|---|---|---|---|
| the close checks, r3e and 5 red sides | 400 s on r3e; 1824 s for the six | 106 s on r3e; 110 s for the six, together | 353 s requested on r3e, 64 s slept, 32 s of it the race on the real clock |
| the gate checks, r3e and r3c | 786 s and 792 s | 95, 66, 49 and 106 s per slice; 110 s per sha, its slices together | 1353 s requested on r3e |
| the teardown, the tool and 3 red sides | 92 to 121 s each; 422 s for the four | the close slice alone 53 s; the NIT and judge slices 71 to 105 s, together | none: real Chromium launches and exits |
| the Open-to-Work and composer checks | 91 s each | 25 s and 48 s | 85 s and 78 s requested |
| the entry refusals, r3e and r2 | 43 s each | 26 s and 21 s | none: a Python start per case |
| tabs, table, guard, starter, pytest, items, provenance | 1 to 23 s each | 1 to 36 s each | none to speak of |
| **the whole pass** | **74 min** | **about 9.5 min of steps, each under 2 min** | |

- The gate's "requested" overcounts its real-clock sleeping. Condition
  loops poll more often on a faster clock, and the real-clock gate took
  786 s in all.
- **The 5-minute target is NOT met.** Each step is as long as its slowest
  run, about 100 to 110 s: the close checks on r3e and r3, and the gate's
  main and r2 slices.
  - Under 5 minutes would need the close and gate steps together, about 17
    browsers at once. The real-clock cases would then run under that load,
    so it was not tried.
  - The rest of the floor is the named exceptions above.
- **Two runs hit the 115 s bound under load, and were run again** with less
  beside them:
  - the teardown's NIT slice on r1 took 105 s on its second run;
  - the entry refusals on r2 took 21 s once their cases ran six at a time.
- **What runs in the pass is confirmed.** Every green-side run names r3e
  (`runner_s14b`, `fd3bf239`). The r3c gate run at 14:33 was H2's RED
  side, by design, after its green run on r3e from 14:17 to 14:30.

**LIVE-RUNNER-CHECKS-ON-CI, a proposal (built nothing).** The check sets that
need no gitignored item could move into the tracked repo as pytest modules,
scrubbed of identity, so that free CI runs them in shards on every lane
push:

- The fully synthetic sets qualify as they stand: the tabs checks, the gate
  checks (synthetic pages and the tracked AI-route fixture), the composer
  checks, and the restore guard and start-script test.
- The fixture sets qualify too: the close, table and Open-to-Work checks
  read `tests/fixtures/live14`, which is tracked.
- The guard and teardown checks need CI's Windows cell: PowerShell 5.1,
  `Get-NetTCPConnection`, and a throwaway Chromium.
- The obstacle is that every set imports the runner, and the runner lives
  in the main checkout's gitignored `_state`. It carries absolute workspace
  paths and the installed skill's path. So the first build step is the
  runner's tracked, path-free form, with paths from configuration.
- `prepare_items` (session 12's preserved readings), provenance (this
  machine's paths) and the entry refusals' digest of the pinned store stay
  local, or take synthetic stand-ins.

### 11.8 READY for session 14b (2026-11-28, 14:5x IST)

Session 14b's Phase A is done:

- the close fix, the 14b table, and Chrome's start, tabs check and teardown
  are built, and each is shown red first;
- the review is closed on the final shas (round 6: 0 open at any severity);
- the final pass ran on those shas twice, with the same results:
  - on the real clock, 13:34 to 14:48 IST;
  - in check mode, 15:31 to 15:46 IST, in steps each under 2 minutes (11.7,
    "the waits").

**NAMED DEPARTURES from the rulings' words:**

- The teardown waits 30 s for a graceful exit, not about 10 s. Exits were
  measured past 10 s, and the reviewer saw a cost in time only.
- Two refusals go past the words:
  - the tabs gate also asks for the same browser launch;
  - the start script also refuses a preferences file it cannot read.

HOLD: PHASE B starts only on a `_TEAM_LEAD_GO.md` that names these pins,
with the operator at the console, after the orchestrator fast-forwards
master to this head.

**THE PINS** (full values in the session's gitignored `_state/live15/pins.json`,
written after the commit that adds this section):

| pin | sha256 (short) |
|---|---|
| `runner_s14b.py` (r3e) | `fd3bf239d6d514f9` |
| `scripts/people_gate.py` | `6ff3afb732ed1546` (unchanged) |
| the harness, `scripts/_probe_live_lane_session_2.py` | `a5c10ae992f691b8` (unchanged) |
| `linkedin_server/volunteering_route.py` (the one matcher) | `5635e69f595bfa3c` (unchanged) |
| `linkedin_server/self_profile.py` (the shipped wait) | `b39b615b2c476b94` (unchanged) |
| `scripts/start_chrome.ps1` (tracked; at the GO the main checkout's copy must match it) | `fe00bd14416e64e8` |
| `close_chrome_s14b.py` (the teardown, and the judge `tabs_check` loads) | `83d17023fc3a9da4` |
| `os_check.ps1` (every phase's preflight) | `0134d152b71bd613` |
| the prepared items (gitignored, `live15`) | `842bced39d3678bb` (identical to 14a's) |

**THE HEAD** is the commit that adds this section.

- It descends from master `9aa4c94` and carries the start script's fix.
- Lane CI and `--full` certify it by sha. Their run ids are in the READY
  message, and the head is in `pins.json`.

**THE PHASES, BY CONTENT** (the orchestrator's 14b rulings, section 1;
`PHASES` in r3e, unchanged since r3d, in 11.5's order):

| # | phase | rank | what it does, and what it presses |
|---|---|---|---|
| 1 | `profile` | 3, 31 | E5: his root through the shipped loader, the top card read, one scroll pass, and the skill ids and insight indices that phases 7 and 24 name, kept in gitignored state. Then rank 31, ATTENDED: the Experience section's add-a-position link, matched exactly, pressed once, its editor read and closed. NOT pressed: the top card's opener, his photo and Add custom button (OUT, to 14c) |
| 2 | `c_srch_3a` | 132 | TOGGLE-FIRST: one AI-route search. The Easy Apply toggle is pressed once and pressed back, each press a re-query recorded before it; then All filters is opened, read and closed. The session's 3 searches |
| 3 | `newsletter_form` | 150 | Manage's Create newsletter pressed and its form read by closed words. Nothing typed; its submit drawn, never pressed; closed without submitting |
| 4 | `discovery` | 161 | one load, read; the suggestion cards' controls never pressed |
| 5 | `featured` | 34 | read only |
| 6 | `manage_syncing` | 158 | read only |
| 7 | `skill_form` | 40, 102 | his skill's edit form, by the id E5 drew; nothing typed, chosen or saved |
| 8 | `intro_landing` | 103 | one load of the intro editor's address, and where it lands; nothing pressed |
| 9 | `contact_info` | 30 | ATTENDED: the top card's Contact info link, then the overlay's Edit contact info, each matched exactly; the form closed, then the overlay |
| 10 | `article_drafts` | 1 | Manage's Drafts pressed, the list read; nothing pressed in it |
| 11 | `invitation_filter` | 26 | the invitation manager; the first filter pill's disclosure opened and closed by Escape; nothing chosen |
| 12 | `permalink_menus` | 95 | one post of a member he follows and one of a Page (the prepared items), each post's control menu opened and closed; nothing in it pressed |
| 13 | `key_skills` | 102 | ATTENDED: his skills details page, read; nothing pressed |
| 14 | `connections_pills` | 109 | the Locations and Companies pills, each opened and closed by Escape; nothing chosen |
| 15 | `creator_hub` | 111 | `/dashboard/` and where it lands; the hub's navigation read; one overflow control, if exactly one is drawn, opened, read and closed |
| 16 | `notifications_card` | 115 | one card's More options opened, read and closed by Escape; nothing in it pressed |
| 17 | `self_variant` | 117 | E18 and E19: his root's self variant, then the contact-info overlay by its own address; labels only, nothing pressed |
| 18 | `learning_goal` | 144 | ATTENDED: the Career goal section's control pressed once; what opens read and closed; nothing typed or chosen |
| 19 | `alert_row` | 145 | ATTENDED: one alert row's control, pressed only on an allowed label that is no toggle; read and closed; no change |
| 20 | `learning_saved` | 147 | read only |
| 21 | `post_analytics` | 154 | a post of his, read; ONLY if he names one at the GO |
| 22 | `search_history` | 156 | read only |
| 23 | `download_data` | 157 | read only |
| 24 | `skill_insights` | 71 | one skill-insights page, by the index E5 drew; read |
| 25-27 | `self_press_summary`, `self_press_secondary_language`, `self_press_services` | 64, 67, 68 | ATTENDED: his root, then ONE self-root press each (his About, his profile language, his services) through the one matcher; what opens read and closed; his root compared before and after |
| 28 | `self_press_volunteering` | 69 | the same press, ONLY if he volunteers his profile id at the GO; otherwise it refuses before any browser contact |
| -- | `root_settle` | -- | only while a compare of his root is deferred |

**OUT of 14b, by name, to 14c:**

- K9, the composer's Archived round trip;
- K10, rank 151's read;
- ranks 2, 149 and 151's part 2;
- the Open-to-Work re-press;
- phase 1's opener, photo and Add custom button presses.

Rank 23, `recommendations`, ran in 14a.

**THE PLAN AND THE SPLIT:** section 11.5.

- The table holds 28 lines. Without phases 21 and 28 they come to 53 most
  loads, 29 expected and 3 searches.
- With 37 free (before 20:39 IST), 14b reaches phases 1-18 at most loads.
  With 40 free, it reaches phases 1-19.
- At the expected spending, it reaches every phase.

**WHAT HE IS ASKED** (K6): keep the dedicated Chrome in front while
`profile`, `contact_info`, `learning_goal`, `alert_row` or one of the four
`self_press` phases runs. A refusal costs no load, and the phase is run again.

**THE STOP LINES:**

- section 3's 22 kinds. The 14b runner's `STOP_ALL_KINDS` holds the same 22,
  read by AST on r3e;
- `tabs_check`'s STOP before load 1: not exactly one page, a LinkedIn tab, no
  browser endpoint, or a port whose one listener is not the dedicated
  profile's browser;
- the meter's refusal of load 1 without a passing tabs check taken on this
  launch;
- the start script's refusal (exit 5), and any `outcome` field but
  `started`;
- each phase's preflight STOP-ALL when the port's one listener is not the
  dedicated profile's browser (`os_check.ps1`, hardened in r6);
- the teardown's refusal: a report, with no close and no kill.

A STOP-ALL ends the session. UNREAD-SKIPPED holds.

**WHAT 14b MAY STILL HIT** (round 1's section 0): a live dialog may ignore a
dispatched Dismiss, or close later than its grace and the 15 s watch. Then
the session STOP-ALLs again. That fails closed, and every step and the
observe-only readings are recorded.

### 11.9 The commands for 14b's PHASE B, on GO

Every runner call takes the same environment:
`LINKEDIN_CDP_ATTACH=1 LINKEDIN_CDP_PORT=9224 LINKEDIN_MIN_INTERVAL_S=20 LIVE_LANE_SESSION_DIR=live15`.
The runner and its tools are in the main checkout's
`_state/live-runner/s14b/`, and each step runs in the foreground.

1. **Before Chrome:**
   - `verify_pins_s14b.py` must print ALL-MATCH against the GO's pins. It
     counts the MAIN checkout's `scripts/start_chrome.ps1` too, which matches
     only after the orchestrator's fast-forward.
   - `os_check.ps1`: 9224 down, no flag, no lock, no Chrome on the profile.
   - The pinned ledger's free count is read; it sets 14b's room.
2. **Chrome, the flag, the tabs:**
   - The dedicated Chrome is started with the MAIN checkout's
     `scripts/start_chrome.ps1 -RefuseSessionRestore`.
     - Its report's `outcome` field must read `started`. A `found` is a STOP:
       a browser was already up, and the guard and the startup read did not
       run. The exit code cannot tell them apart, since both exit 0. In code,
       `tabs_check` also STOPs on a `found` whose Chrome is not the dedicated
       one.
     - `exit_type_after` must read Normal or absent.
     - Its `pid` is the browser's, and it is kept for the close.
   - `os_check.ps1` again.
   - `runner_s14b.py flag_on`.
   - `runner_s14b.py tabs_check`: exactly one page, none on LinkedIn, and the
     port's one listener the dedicated profile's browser, or a STOP before
     load 1. The meter refuses load 1 without this reading.
   - The harness's `attach_check`, as `--only attach_check` (it takes its
     keys by `--only`, and refuses before any contact without it; 12, THE
     START), 0 loads.
3. **The phases, in 11.8's order.** The preflight refuses a phase whose most
   loads do not fit the room, and the next one is then tried.
   - After `profile`, the caller names the items E5's reading drew
     (`name_items_s14b.py skill`, then `name_items_s14b.py skill_index`).
   - `c_srch_3a` and `permalink_menus` take
     `--items _state/live15/items_prepared.json`.
   - `post_analytics` takes the post he names. `self_press_volunteering`
     takes his profile id, from a gitignored items file the runner deletes
     once read. Without them, both refuse before any browser contact.
4. **The end:**
   - `root_settle`, if a compare of his root is pending;
   - `close_chrome_s14b.py --port 9224 --pid <the browser's pid> --profile
     <the main checkout's _state/chrome-profile>`, while the flag still
     stands, so the box is quiet for it. It sends `Browser.close` first, and
     kills by PID only as the fallback. The path it took is recorded. A
     refusal closes and kills nothing, and is reported;
   - `flag_off`, which refuses while a compare is pending;
   - `os_check.ps1`: 9224 down, 0 clients, no Chrome on the profile, no
     lock, no flag.

## 12. Live session 14b, the run (2026-11-28, attended)

**Run by `live14b`, the successor lane.** live-s13 prepared and certified
14b (11.8). It could not be resumed after the machine restart, because its
history stalled, and it is STOPPED. live14b worked only from this record, its
pinned files and the GO, in 11.9's order exactly. It edited none of the
pinned files: `verify_pins_s14b.py` read ALL-MATCH before Chrome started and
again after the close.

**THE GO** (`_TEAM_LEAD_GO.md`, 16:2x IST, with `_TEAM_LEAD_CWD.md`). Both
were deleted as the ack at 16:53:58, after a copy of each was kept in the
lane's gitignored scratch.

- The head `9ec91965`, with 11.8's nine pins. The orchestrator measured
  master fast-forwarded to it, and lane CI, the full matrix and master's push
  CI green on that sha.
- The operator at the console ("resume with full throttle max", 16:19).
- At most 37 loads (the ledger read 3 at 16:20), at most 40 a session, 20 s
  apart, and at most 3 searches. UNREAD-SKIPPED. `post_analytics` and
  `self_press_volunteering` OFF. Any STOP ends the session.
- The CWD note: every git command takes `-C` and this worktree, and every
  write an absolute path.

**BEFORE CHROME** (16:53 to 16:54 IST, VERIFIED):

- `go_pins_check_s14b.py` (disposable, the lane's scratch) read the GO's nine
  pin lines and its head. All equal `pins.json`: GO-MATCH True.
- `verify_pins_s14b.py`, without `--before-fast-forward`: ALL-MATCH True.
  The main checkout's start script was counted and matched; the head
  `9ec91965`; the tracked tree clean.
- `os_check` (16:54:07): 9224 down, 0 clients, no Chrome on the dedicated
  profile, no lock, no flag.
- The pinned ledger (`ledger_state.py`, live-s13's read-only disposable): 3
  LinkedIn page loads in the trailing 12 h, so 37 free. Session 14's 3 leave
  the window at 20:39:17 IST.
- **Disk and the GO differ on one point.** `os_check`'s boot time reads
  2026-11-26 08:55, before and after the session, not a restart at about
  16:15. A power cycle under Windows fast startup keeps the last full boot's
  time (DERIVED; UNVERIFIED here). No step depends on it: the premises the run
  needs (9224 down, no Chrome on the profile) were measured.

**THE START** (0 loads, VERIFIED):

- 16:54:46: the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`. Outcome `started`, Chrome 158, `exit_type` Normal
  before and after. The startup setting was absent from both files, with 0
  startup pages and 0 on LinkedIn. The browser's pid was kept for the close.
- 16:55:15: `os_check`. 9224 was held by one listener, the dedicated
  profile's one browser process (`listener_is_the_profile_browser` True), with
  0 clients and no lock.
- 16:55:42: the flag raised.
- 16:55:50: `tabs_check`. Answered: 1 page, 0 on LinkedIn, 1 blank; 1
  listener, and it is the dedicated one; the launch digest kept. Exit 0.
- `attach_check`. The first call, named as 11.9 names it, refused before any
  contact: the harness takes its keys by `--only`. With `--only
  attach_check`: PASS `[0, 1, 0]`, restored, 0 loads (16:56:18).
- A status message went to the orchestrator before phase 1. K6 asks him to
  keep the dedicated Chrome in front during the attended phases.

### 12.1 The loads

| load | IST | phase | landing | what it read |
|---|---|---|---|---|
| 1 | 16:57:26 | 1 `profile` (E5) | served, same depth, another url: his root | E5 proved his root at its first load; the top card; the scroll pass; no skill item |
| 2 | 16:58:22 | 2 `c_srch_3a` | served exact | the AI-route search; Easy Apply pressed on and back; STOP-ALL `restore_failed` |

Every load was recorded in the pinned ledger before it was made. Neither drew
a wall, a checkpoint or a challenge (each: walled False, 0 challenge terms).
The two were 56 s apart, and the window was `fronted` for both.

### 12.2 What each phase showed

**Phase 1, `profile`: exit 0, 1 load.**

- **E5:** his root served through the shipped loader, and the self rule
  proved it at its first load, by his edit controls (4 on the landed member,
  0 edit routes on another). The self block was open.
- People gate v2 withheld the raw (L1 10, N1 52, R1 11, R2 9), and the
  skeleton was kept.
- The top card drew More 1 (0 visible), Resources 1 (1), Open to 2 (1),
  Enhance profile 2 (1) and Add profile section 0, as in 14a. The editor
  routes were `edit/forms/summary/new/` 1, `edit/intro/` 1,
  `edit/secondary-language/` 1 and 1 other form, and the same after the
  scroll pass.
- **OUT by content, found and not pressed** (r3d): the top-card opener
  (Resources), the photo (1 image button) and Add custom button (0 drawn).
- **The scroll pass: 1 step.** After it, the section words Experience,
  Education, Skills, Services and Recommendations each read 0 in `main`.
  E23's input: 0 skill ids and 0 insight indices.
- **Rank 31: not pressed.** No Experience section was found, and the
  add-a-position link was drawn 0 times (`not_exactly_one_link`).
- **The scrolled skeleton is byte-identical to the first** (VERIFIED, by
  sha256).
- **DERIVED, from the code and the output:** the pass tests for the bottom
  before each scroll. So "1 step" means the document already read as at its
  bottom at the first test, and no scroll was made. A page that scrolls in an
  inner element, not the document, reads that way. Which element scrolls is
  UNVERIFIED. 14a's photo-press reading also saw sections render late (10.5).
- So `name_items_s14b.py skill` and `skill_index` each printed "drawn by
  E5's reading: 0" and NOTHING TO NAME (exit 2). Phases 7 and 24 have no item.

**Phase 2, `c_srch_3a`: exit 4, STOP-ALL `restore_failed`, 1 load, 3
searches.**

- Served exact. People gate v2 withheld the raw (R1 1, R2 1), and the
  skeleton was kept.
- **The first view:** the AI route; 25 cards, ids and rows, 0 unparsed; the
  total capped at 99 shown; the pager's 3 indicators and a visible next
  control. The Easy Apply toggle had 2 inputs (1 visible), 0 checked. The
  address keys: `currentJobId` and `keywords`.
- **ON** (search 2, recorded before the press at 16:58:44): it took effect.
  Checked 2 and 6 ids shared with the first view. The keys `f_AL` (true),
  `origin` and `referralSearchId` were added, and `currentJobId` changed. No
  document loaded.
- **OFF** (search 3, recorded before the press at 16:59:04): checked 0, and
  25 of 25 ids shared with the first view. The keys: `currentJobId`,
  `keywords`, `origin` and `referralSearchId`. No document loaded.
- **The judge read RESTORED False.** The toggle and the id set came back, and
  `f_AL` is gone. But `origin` and `referralSearchId`, which the ON press
  added, stayed, and the address is not the one before the press. Values are
  not kept, so whether `currentJobId` came back is not shown. STOP-ALL
  `restore_failed` at `c_srch_3a_easy_apply`; the runner closed its tab.
  **Corrected in 13.1:** the judge already ignored `origin`, so
  `referralSearchId` alone failed it.
- Not reached: All filters, opened, read and closed.

### 12.3 The close: no load after the STOP-ALL

- No compare of his root was deferred: phase 1 pressed nothing on his root,
  and `root_signatures.json` is absent. `root_settle` was not run, since
  nothing loads after a STOP-ALL.
- 16:59:50: `close_chrome_s14b.py --port 9224 --pid <the browser's> --profile
  <the dedicated profile>`, with the flag standing. It judged "the dedicated
  browser", 1 listener on the port, owned by the pid. `Browser.close` was
  sent and answered in 0.96 s, and the browser exited 1.56 s later. The path:
  `cdp_browser_close`. Nothing was killed. Exit 0.
- 17:00:07: the flag lowered; no compare was pending.
- 17:00:13: `os_check`. 9224 down, 0 listeners, 0 clients, no Chrome on the
  profile, no lock, no flag. His own Chrome was never named or signalled.
- **No restore prompt.** After the close, the profile's `Preferences` read
  `profile.exit_type` Normal (VERIFIED, a read only). Chrome offers a restore
  only on a Crashed mark (the start script's measurement, in its header), so
  the next start offers none (DERIVED).
- The session folder is preserved in the main checkout's gitignored
  `_state/preserved/live15-2026-11-28`: 16 files, each identical by sha256.
  No raw page was kept (`raw_kept` False in both readings).

### 12.4 The ledgers

- The session ledger: 2 loads, 3 searches.
- The pinned account ledger: 2 records for 14b (`live-s13/15/live_census`),
  so 5 in the trailing 12 h and 35 free. Session 14's 3 leave the window at
  20:39:17 IST, and 14b's 2 at 04:58:19 IST on 11-29.
- The two ledgers agree at 2.

### 12.5 The GO's accepted departures, recorded

The GO's ruling 1 ACCEPTED all three named in 11.8, each stricter than ruled:

- the teardown's 30 s exit wait. Here the browser exited 1.56 s after the
  reply;
- the tabs gate's same-launch condition. It held: the reading was taken on
  this launch;
- the start script's refusal of a preferences file it cannot read. It was not
  met: both files were read.

### 12.6 What 14b did not reach

- **Not run because of the STOP-ALL:** phases 3 to 20, 22, 23 and 25 to 27.
- **No item either:** phases 7 and 24, since E5's reading drew no skill item.
- **OFF by the GO:** phases 21 and 28.
- **From phase 1:** rank 31's press. **From phase 2:** All filters.

### 12.7 Rows moved: none

Each line was a capture, and a capture moves no row by itself (10.7). The two
skeletons are preserved, not exported to tracked fixtures: no order named an
export for this session.

### 12.8 What needs the orchestrator

1. **Rank 132's round trip cannot pass this judge on this route.** LinkedIn
   added `origin` and `referralSearchId` on the ON press and kept them after
   the OFF press. The view came back (the toggle unchecked, `f_AL` gone, 25 of
   25 ids), but the judge asks for every touched key back. It needs a ruling:
   either the two keys are judged volatile, as `ROOT_VOLATILE` is for his
   root, or the toggle's round trip is dropped from 14c. (Ruled VOLATILE,
   narrowly, in 13; and corrected in 13.1: `origin` was volatile already.)
2. **Phase 1's scroll pass made no scroll.** E23's skill items, rank 31's
   link, and phases 7 and 24 wait on a pass that scrolls the element that
   scrolls and waits for the late sections. That is offline work, red first
   on this session's skeleton, before 14c.
3. **The account:** 35 free now, 37 after 20:39 IST, and 40 after 04:58 IST
   on 11-29.
4. **Disk and the GO** differ on the boot time (BEFORE CHROME, above).

## 13. Session 14c, PHASE A (offline): the three fixes

Everything here is offline. There were zero loads, and 9224 was untouched;
the flag was never raised. The only browsers were the checks' own headless
Chromiums, with every request aborted.

**THE ORDER** (`_TEAM_LEAD_14C.md`, 17:1x IST). It was deleted as the ack at
17:12:35, and a copy is in the lane's gitignored scratch.

- **Ruling 1 (12.8.1), VOLATILE narrowly.** After a filter round trip,
  `origin` and `referralSearchId` are judged by NAME, their values ignored.
  - That holds ONLY when every `f_*` key, the first view's ids (all 25)
    and the 0-checked toggle restore exactly.
  - Any other added or missing key still STOPs.
  - Red first, with three fixtures.
- **Ruling 2:**
  - measure why phase 1 never scrolled, and fix it;
  - each step must prove that the position or the skeleton changed;
  - zero progress is a named STOP (`scroll_no_progress`) before any item
    is drawn;
  - red first, on a fake page where the old code reports done without
    moving.
- **Ruling 3:** 11.9's attach_check line gains `--only attach_check`. Done
  in 11.9 above.
- **The scope:** 14c is r3e plus these three fixes and nothing else. K9,
  K10, ranks 2, 149 and 151 and the Open-to-Work re-press move to 14d.

### 13.1 What failed 14b's restore, measured (a correction to 12.2, 12.8 and lesson 17)

- **r3e's judge (`view_restored`) already treats `origin` as volatile.** It
  is one of the ten `VOLATILE_KEYS` the warm re-check listed as LinkedIn's
  bookkeeping keys, so the judge never looked at it.
- **`referralSearchId` alone failed it** (VERIFIED, check L1 below):
  - the shipped judge, on 14b's live key names, reads False;
  - it reads True once `referralSearchId` alone is taken away;
  - the values are not kept, so synthetic ones stand in. The verdict
    depends only on which keys are present and equal (DERIVED from the
    judge's code).
- Section 12 named both keys as the cause. The reading was right that both
  stayed; the cause was one of them.

### 13.2 Why phase 1 never scrolled (the measurement the order's item 2 asked for)

- **Focus and visibility: ruled out.** The window was `fronted`, and the page
  `visible` (VERIFIED, the phase's own reading). The pass's
  `window.scrollBy` needs neither, and it was never called (below).
- **The method and the target: the cause.**
  - The pass tests the DOCUMENT's bottom (`innerHeight + scrollY >=
    documentElement.scrollHeight - 8`) before each scroll, and scrolls the
    WINDOW.
  - It printed 1 step, so the test read True before the first scroll, and
    no scroll was made (DERIVED from the code and the live output).
  - At that moment `main` held 15 sections, 14 headings and 2,576
    elements. VERIFIED: counted on the preserved skeleton by
    `scroll_structure_s14c.py` (disposable).
  - A page whose main holds 15 headed sections does not read as its own
    bottom in one window unless it scrolls INSIDE an element (DERIVED).
  - Which element is UNVERIFIED. The page's classes are hashed, and a
    skeleton keeps no style.
- **The late sections.** Two of main's sections were 27-element shells.
  - They sit where 14a's later skeleton, after the photo press, drew seven
    filled sections: 5 more sections and 7 more headings than its first
    render (VERIFIED, counts).
  - What fills them is UNVERIFIED. Being scrolled into view is the likely
    trigger.
- So C2 finds the element that scrolls by walking up from main. It does not
  name it.

### 13.3 The fixes

**THE FILES.** `runner_s14c.py` is built from r3e by `patch_s14c_r1.py`.
The runner, its tools and its checks are in the main checkout's gitignored
`_state/live-runner/s14c/`. The patch:

- refuses unless its source hashes to r3e's pin;
- replaces each anchor exactly once;
- writes LF bytes.

**C1, `restore_verdict`.** It returns `restored`, or the FIRST condition
that fails, by a closed word:

- `ids_not_exact`;
- `toggle_not_0`;
- `f_key_not_restored`;
- `key_added_or_missing`: any key name but the two;
- `touched_key_not_back`: r3e's own rule, with the two judged by name only.

The round trip records the word, and the volatile key NAMES present.

**C2, `scroll_pass_14c`.**

- **The target.** It takes the nearest of main and its ancestors that
  scrolls vertically: overflow-y auto, scroll or overlay, with more to
  scroll than it shows. Else it takes the document, when that scrolls. If
  neither does, it looks again, 16 times, 0.5 s apart.
- **Each step:** it scrolls that element by 85% of what it shows, waits
  1.2 s, and reads again.
- **Progress:** a step progressed when the position moved by 1 px or more,
  or main's structure changed. The structure is main's element count and a
  hash of its tag sequence, with no text, so a ticking counter is not
  progress.
- **Proved** only when every step progressed and at least one moved the
  position.
- **Otherwise** phase 1 records the pass's reading, then stops with
  `scroll_no_progress`. That comes before the skill items, the Experience
  reading and rank 31's press.

**`scroll_no_progress` is a PHASE stop (exit 3), not a STOP-ALL.**

- The order says "a named STOP". Section 3 uses that word for a phase stop.
- Nothing has been pressed at that point, so the session goes on to phase 2.
- If the orchestrator means STOP-ALL, it is one word added to
  `STOP_ALL_KINDS`.

**Mechanical, named:** the session folder is `live16`, and the session
number 16. 14b's `live15` holds its 2 loads and 3 searches.

**THE REACH, by AST** (`ast_delta_s14c.py`, disposable): 416 top-level
definitions become 423.

- Changed: the module docstring, `SESSION`, `easy_apply_round_trip`,
  `main_async` and `phase_profile_s14`.
- Added: `ROUND_TRIP_VOLATILE`, `_f_keys`, `restore_verdict`, `SCROLL_JS`,
  `SCROLL_MAX_STEPS`, `SCROLL_FIND_TRIES` and `scroll_pass_14c`.
- Removed: none.

### 13.4 Red first (VERIFIED, check mode, `gate_checks_s14c.py` slice c14)

The checks ran on three runners:

- 14c;
- r3e;
- `runner_s14c_loose.py`, a CHECK-ONLY mutant of r3e. It simply adds
  `referralSearchId` to `VOLATILE_KEYS`, which is the obvious fix the
  ruling's "any other added or missing key still STOPs" rules out. Its
  entry point refuses.

| check | what it asks | r3e | the mutant | 14c |
|---|---|---|---|---|
| R0 | control: the first view exactly back is restored | pass | pass | pass |
| R1 | fixture 1: only the two keys left over is restored | **red** | pass | pass |
| R2 | fixture 2: the two plus one unknown key is a STOP | pass | **red** | pass |
| R2b | the two, with another key missing, is a STOP | pass | **red** | pass |
| R3 | fixture 3: a missing `f_*` key is a STOP | pass | **red** | pass |
| R3b | a missing `f_*` key, neither volatile key present, is a STOP | **red** | **red** | pass |
| R4, R5 | controls: 24 of 25 ids back; the toggle left checked | pass | pass | pass |
| L1 | the live STOP's cause (13.1) | pass | -- | pass |
| E1 | end to end: a toggle that writes and keeps the two keys, as live: restored, All filters reached | **red** (STOP-ALL `restore_failed`) | pass | pass |
| E2 | the same, with one unknown key added at the press back: STOP-ALL | pass | **red** | pass |
| S1 | his root as 14b met it, scrolling inside an element whose lower sections render in view: scrolled, a skill id drawn, rank 31 pressed once | **red** (1 step, 0 skill ids, not pressed) | **red** | pass (5 steps, 5 moved) |
| S2 | nothing scrolls: a STOP before any item | **red** (done; rank 31 pressed) | **red** | pass |
| S3 | the document overflows, but every scroll is undone: a STOP after step 1 | **red** (24 steps, then done) | **red** | pass |
| S4 | control: the document scrolls, and the lower sections render | pass | pass | pass |

- **The totals:**
  - 14c: 15 of 15;
  - r3e: 9 of 15, with C1's R1, E1 and R3b and C2's S1 to S3 red;
  - the mutant: 6 of 14, with C1's strict class (R2, R2b, R3, E2) and R3b
    red.
- **R3b is a hole r3e already had.** An `f_*` key that a round trip lost
  without touching it read as restored.
- **S1 on r3e reproduces 14b's live signature:** 1 step, 0 skill ids, rank
  31 not pressed.

### 13.5 The check sets

**THE HARNESS EDITS** (`port_checks_s14c.py`, anchored, each from its set's
14b pin):

- runner_s14c and live16 by default;
- F2 and K11 expect session 16;
- H1 and H2's synthetic root gains a 2,400 px spacer, because 14c's pass
  STOPs where nothing scrolls;
- the AI route gains two modes, for E1 and E2;
- the gate gains slice c14.

**RE-RUN ON 14c** (check mode, each step under 2 minutes):

| set | 14c | r3e's last green (`final2/`, 15:31 to 15:46) |
|---|---|---|
| the gate, slices main / phase / r1 / r2 | 31 / 20 / 16 / 16, all passed | the same |
| the close set | 23 in a full run before the bound, then the other 8 alone (`close_k5k6_s14c.py --k1`): 31 of 31 | 31 of 31 |
| the table checks | red class 3 of 3, control 1 of 1 | the same |
| the tabs checks | 18 of 18 | 18 of 18 |
| the entry refusals | every refusal as named, before any browser contact | the same |

**NOT RE-RUN.** These reach no changed code, so their last green is
`final2/` on r3e:

- the Open-to-Work checks;
- the composer checks (14d's code);
- the teardown, the restore guard and the start script's test, whose files
  are unchanged; the tools here are byte-identical copies;
- the items: `live16`'s copy is byte-identical (842bced3);
- provenance, which runs again at READY.

**WHAT THE BOX DID** (VERIFIED, sampled):

- **Two gate runs crashed.** In each, the headless renderer died ("Page
  crashed", "Target crashed") at a different check: D2, then D1, and Q9.
  - Those were the four slices together, and then main and r2 as a pair.
  - The CPU read 57 to 97% in the second run, with other lanes' pytest
    runs on the box.
  - A third run of main and r2 passed, 31 of 31 and 16 of 16, with the CPU
    at 31 to 100%.
  - The crashes' cause is UNVERIFIED. They followed the load, not the code.
- **The full close set could not finish.** It ran in 106 s on r3e on a
  quiet box. Here it ran past the 115 s bound three times, with the CPU at
  96 to 100% before it started.
  - One of those runs failed K2g, a real-time check: a dialog that closes
    6 s after its Dismiss.
  - So the 8 checks the first run did not reach were run alone.

### 13.6 For the cold review: the delta only

- `delta_r3e_to_s14c_r1.diff`: r3e to r1, 186 changed lines;
- `runner_s14c_r1.py`, the same bytes as `runner_s14c.py` (sha256
  `372d4da91faee5fa`);
- `patch_s14c_r1.py`;
- `port_checks_s14c.py`, with slice c14;
- this section.

Candidates for INSTRUMENTS, each shown red above: slice c14's C1 and C2
checks. `scroll_structure_s14c.py`, `ast_delta_s14c.py` and
`close_k5k6_s14c.py` are disposable.

### 13.7 r2: the chained shell, LIVE-SESSIONS-RUN-WITHOUT-HIM, and the cold review

**THE ORDERS.** Each note was deleted as the ack, and a copy is in the lane's
gitignored scratch.

- **17:2x, by message:** `scroll_no_progress` stays a PHASE stop. A failed
  scroll in one phase must not stop the others.
- **17:4x, by message:** the chained-shell fix goes into r2 after the review.
  A bottom counts only when it still holds after one more 1.2 s read. Red
  first, on a chained-shell page.
- **`_TEAM_LEAD_UNATTENDED.md`** (18:2x, acked 18:31:36), LIVE-SESSIONS-RUN-WITHOUT-HIM:
  - nobody fronts, clicks or watches a window;
  - the lane keeps its own window usable over CDP before each K6 phase, with
    one retry, then a skip at no load cost;
  - launch flags only if a covered page is measured to stop rendering.
- **`_TEAM_LEAD_K6_RULING.md`** (18:50, acked 18:58:55):
  - the measurements below are accepted;
  - no step of the runner may ever take the OS foreground, so there is no
    restore step either;
  - `Page.bringToFront` stays;
  - whether the window was minimised is recorded, measured.
- **The cold review** (`review14c28`, 18:10 to 18:30): NO-GO, on one NATURAL
  finding (N1) and eight NITs.
- **`_TEAM_LEAD_MASTER_B7DB2F7A.md`** (18:57, acked 19:12:21): master was
  merged in before the certifying CI.

**THE MEASUREMENTS** (VERIFIED). They used the installed Chrome 158, with
throwaway profiles on ports 9351 and 9352 and every host mapped to NOTFOUND
(`occlusion_probe_s14c.py`, `occlusion_probe2_s14c.py`,
`occlusion_probe3_s14c.py`; disposable).

| window A | Playwright attached (every phase) | no client attached |
|---|---|---|
| covered by window B | 60 frames/s, visible, focused | hidden; 18 frames/s over 4 s, timers throttled |
| minimised (windowState minimized, IsIconic) | 60 frames/s, visible, focused | hidden; 0 frames/s, timers 1/s |

- **The runner's own kind of tab** (`ctx.new_page()`): attached while another
  window held the OS foreground, it read visible and focused, at 61 frames/s.
- **Focus emulation:** Playwright sends `Emulation.setFocusEmulationEnabled`
  for every page it attaches (VERIFIED in its bundled source). That is what
  keeps an attached page live (DERIVED).
- **The OS foreground:** `Page.bringToFront` did not take it.
  `Browser.setWindowBounds` "normal" on a minimised window did, twice.
  **Corrected in 13.10:** that held only for a covered window with recent
  input. Chromium's own path for bringToFront can take the foreground (R2-F1).
- **What K6 checked:** the OS FOREGROUND. `front_chrome.ps1` required
  `GetForegroundWindow` to be the dedicated browser's window. It checked
  neither visibility nor focus.
- **So the launch flags' condition is not met.** A covered page does not stop
  rendering during a phase, and `scripts/start_chrome.ps1` is unchanged.
- **14b's empty scroll was not occlusion:** its window read fronted and
  visible (12.2).

**r2.** `runner_s14c.py`, the same bytes as `runner_s14c_r2.py` (sha256
`04b30b3d42002257`), is built from r1 by `patch_s14c_r2.py`, which refuses
unless its source is r1. It carries five changes.

- **R2-1, the chained shell.** A bottom counts only when it still holds after
  one more read 1.2 s later. Otherwise the pass steps on, inside the same 24
  steps.
- **R2-2, LIVE-SESSIONS-RUN-WITHOUT-HIM.**
  - K6 is no longer the OS foreground. `window_gate_14c` runs on the runner's
    own tab, after the preflight and the lock and before the id's file is
    deleted.
  - It turns focus emulation on (explicitly, besides Playwright's own),
    records the window's state (`minimised_at_gate`, measured, never changed)
    and calls `Page.bringToFront`. The page must then read visible and
    focused.
  - One retry; then the phase is SKIPPED (exit 2, no load), with its reason in
    `window_gate_<phase>.json`.
  - No step of the runner takes the OS foreground. No phase calls
    `front_window()`, neither as K6's refusal nor for the "### the window"
    line, and there is no restore.
- **N1, the review's NATURAL finding.** The walk for the element that scrolls
  starts INSIDE main, at the lowest element holding every section main holds
  (on 14b's root, main > div > div). Body counts when it scrolls on its own.
  The target's depth is now signed from main.
- **NIT-1.** A target lost or changed in a step, or at the bottom's re-read,
  is a stall, never a bottom.
- **NIT-7.** The round trip's docstring names `restore_verdict`, and its
  RESTORED line names the condition that failed. r1's patch script says
  `view_restored` is "called by" `restore_verdict`. It is not:
  `restore_verdict` re-implements the touched rule. r1's script stays as r1's
  build record.

**THE REACH, by AST:** 176 lines changed from r1
(`delta_r1_to_s14c_r2.diff`).

- Changed: the docstring, `SCROLL_JS`, `easy_apply_round_trip`, `main_async`
  and `scroll_pass_14c`.
- Added: `WINDOW_TRIES`, `_WINDOW_CDP`, `window_reading`, `window_gate_14c`
  and `_window_gate_cleanup`.

**RED FIRST** (VERIFIED, slice c14, check mode). S5 is a named real-time case,
because the test is the pass's own 1.2 s waits.

| check | what it asks | r1 | r2 |
|---|---|---|---|
| S5 | chained shells: the second exists only after the first renders, 1.8 s after the bottom; its skill id is drawn | **red** (proved, 0 skill ids) | pass |
| S6 | N1: 14b's own structure, main > div > div scrolling, with the aside inside it | **red** (target none: a phase STOP) | pass (depth -2) |
| S7 | N1: body scrolls on its own under html's overflow hidden | **red** (target none) | pass |
| S8 | control: html visible and body auto, so the document is the target | pass | pass |
| S9 | NIT-1: the scroller locks in step 2 while main gains a node: a STOP before any item | **red** (read as proved) | pass (a stall at step 2) |
| W1 | unattended, with the OS foreground refused: the gate keeps the tab usable, and the phase runs | **red** (refused) | pass |
| W2 | a first unusable reading is retried once, and the phase runs on the second | **red** | pass |
| W3 | still unusable after the retry: SKIPPED, no load, the reason named | **red** | pass |
| W4 | a minimised window is recorded and never restored, and the phase runs | **red** | pass |
| W5 | control: a window that keeps a phase from running leaves rank 69's id file | pass | pass |
| W6 | control: a phase that presses nothing never meets the gate | pass | pass |
| W7 | no phase asked Windows for the foreground (W1 to W6) | **red** (6 calls) | pass (0) |

- r2 passes 27 of 27.
- r1 passes 18 of 27. Its 9 reds are exactly S5, S6, S7, S9, W1 to W4 and W7,
  and every check of 13.4 still passes on both runners.

**THE CHECK SETS ON r2** (check mode):

| set | r2 |
|---|---|
| slice c14 | 27 of 27 |
| the gate, slices main and r2 | 31 of 31, and 16 of 16 (twice) |
| the close set's K1b, K1e, K1f, K5, K6, K6b, K6c and K7 | 8 of 8 |
| the table checks | red class 3 of 3, control 1 of 1 |
| the tabs checks | 18 of 18 |
| the entry refusals | every refusal as named, before any browser contact |
| provenance | the same as r3e's |

- **THE HARNESS EDITS** (`port_checks_s14c.py`, r2):
  - The close set's `window_refusal` stubs the gate UNUSABLE, so no offline
    check opens a tab or reaches for 9224. Its K6 words name both meanings.
  - The entry set's two K6 cases now expect the self block's veto, the first
    refusal before the gate. On r1 those two read NOT AS EXPECTED, as they
    must.
  - Slice c14 gains S5 to S9 and W1 to W7.
- **NOT RE-RUN, since they reach no changed code:**
  - the gate's phase and r1 slices (20 of 20 and 16 of 16 on r1, 18:2x);
  - the close set's other 23 checks;
  - the Open-to-Work, composer, teardown, guard, starter and items sets
    (`final2/`).
- **WHAT THE BOX DID:**
  - The r2 slice's two passing runs ended their work at 131 s (with five
    sets beside it) and at 112.9 s, each past my 115 s bound during the
    teardown.
  - A run alone, with the CPU at 100% from other lanes, failed Q1 only. Q1
    is a named real-time check (a 7 s slow answer) on code r2 does not reach.
  - Q5, the slice's one check on changed code (`flag_off` through
    `main_async`), passed in all three runs.

**THE REVIEW'S OTHER NITS, for the orchestrator** (not in r2):

- **NIT-2 (pre-existing in r3e).** A non-`f_*`, non-volatile key whose value
  only the OFF press changed is accepted. On 14b's route only `keywords` is
  such a key, and all 25 ids must still come back. The review's fix, if
  wanted: `_filters(back) == _filters(base)`, with the two keys removed.
- **NIT-3:** as ruled ("any other added or missing key still STOPs").
- **NIT-4 (pre-existing):** the path is not judged; `same_address_as_before`
  records it.
- **NIT-5, for the GO:** `scroll_no_progress` and a window SKIP are
  phase-level, so the GO's "any STOP ends the session" should not cover them.
- **NIT-6, for the GO:** All filters becomes reachable live. An unexpected
  re-query there would be search 4: under the runner's cap of 5, but past a
  GO's "at most 3".
- **NIT-8:** slice c14's module line counts kind `red` only; its C14 SUMMARY
  line and the exit code carry the result. S6 models the aside inside main,
  as on 14b.

**ANSWERED for the orchestrator.**

- `tabs_checks_s14b.py`'s 15:39:17 edit is live-s13's waits fix (its line
  57: "parallel runs each take their own fake port").
- Pass 2's tabs runs wrote their outputs from 15:39:34, after that edit, so
  `final2/`'s tabs results are on `8f5ffa6a`, the pinned sha.
- The summary's `967cf23c` is the sha before the edit (DERIVED from the
  mtimes).

**A RESIDUAL, UNVERIFIED:** the session's start (`scripts/start_chrome.ps1`)
opens the dedicated Chrome's window, which may take the OS foreground once,
at launch. It is not a runner step.

### 13.8 READY for session 14c (2026-11-28, 19:4x IST)

**Superseded by 13.9.** This READY named r2. r2 lacks the census of the
orchestrator's review message (item 2), which reached this lane only after
this section was committed. 13.9 is r3's READY.

**THE HEAD** is the commit that adds this section: the record alone, on top of
`16ed7817`.

- `16ed7817` is certified by sha: lane CI 46151495063 and the full matrix
  46152089610, all three cells.
- It descends from master `b7db2f7a`, merged in at `f811d01f` (a merge, not a
  rebase). So the head is a fast-forward of master.
- The master merge changed none of the files the runner imports: the people
  gate, the harness, the matcher, the shipped wait and the start script each
  hash to their 14b pins.

**HOLD.** PHASE B starts only on a `_TEAM_LEAD_GO.md` that names these pins. It
comes after the warm re-check of the r1-to-r2 delta and the orchestrator's
fast-forward of master. The operator is not a step
(LIVE-SESSIONS-RUN-WITHOUT-HIM).

**THE PINS.** The full values go in the session's gitignored
`_state/live16/pins.json`, written after the commit that adds this section;
`verify_pins_s14c.py` re-hashes them.

| pin | sha256 (short) |
|---|---|
| `runner_s14c.py` (r2) | `04b30b3d42002257` |
| `scripts/people_gate.py` | `6ff3afb732ed1546` (unchanged) |
| the harness, `scripts/_probe_live_lane_session_2.py` | `a5c10ae992f691b8` (unchanged) |
| `linkedin_server/volunteering_route.py` (the one matcher) | `5635e69f595bfa3c` (unchanged) |
| `linkedin_server/self_profile.py` (the shipped wait) | `b39b615b2c476b94` (unchanged) |
| `scripts/start_chrome.ps1` (tracked; the main checkout's copy already matches) | `fe00bd14416e64e8` (unchanged) |
| `close_chrome_s14b.py` (the teardown; a byte-identical copy) | `83d17023fc3a9da4` |
| `os_check.ps1` (every phase's preflight; a byte-identical copy) | `0134d152b71bd613` |
| `front_chrome.ps1` (a copy; no phase calls it in r2) | `76c98dc7f949dc1c` |
| `name_items_s14c.py` | `5a401fb9623a6004` |
| the prepared items (`live16`) | `842bced39d3678bb` (identical to 14a's and 14b's) |

The check sets and their builders are pinned beside them, `patch_s14c_r2.py`
(`7d4ed91aab08616c`) among them.

**THE PHASES:** 11.8's table, unchanged.

- Phases 21 (`post_analytics`) and 28 (`self_press_volunteering`) stay OFF
  unless he names a post or his profile id. Each refuses before any browser
  contact.
- K9, K10, ranks 2, 149 and 151 and the Open-to-Work re-press are in 14d.

**THE BUDGET** (VERIFIED, `reach_s14c.py`, disposable, from r2's own
`PHASES`):

- The 26 phases total 53 most loads and 3 searches. The expected spending is
  29 (11.8).
- The pinned ledger at 19:37 IST: 5 loads in the trailing 12 h, so 35 free.
  14a's 3 leave the window at 20:39:17 IST, giving 37, and 14b's 2 at
  04:58:19 IST on 11-29, giving 40. (Corrected in 14.5: 38, not 37. Only
  14b's 2 remain after 20:39:17, and the preflight read 38.)

| free | at most loads, the plan reaches | with 2 loads held for `root_settle` |
|---|---|---|
| 35 | phases 1 to 17, then 20: 18 phases, 35 loads | phases 1 to 16, then 20: 17 phases, 33 loads |
| 37 | phases 1 to 18: 18 phases, 37 loads | phases 1 to 17, then 20: 18 phases, 35 loads |
| 40 | phases 1 to 19: 19 phases, 40 loads | phases 1 to 18, then 20: 19 phases, 38 loads |

- The 2 loads are held only while a compare of his root is deferred: a
  contact overlay, or a self-press page, left open.
- A window skip costs no load, nor does a refused phase; the next phase is
  then tried.

**THE COMMANDS:** 11.9's, with these substitutions:

- the main checkout's `_state/live-runner/s14c/`, and
  `LIVE_LANE_SESSION_DIR=live16`;
- `verify_pins_s14c.py`, without `--before-fast-forward`;
- `name_items_s14c.py`, and `--items _state/live16/items_prepared.json`;
- `attach_check` as `--only attach_check` (C3);
- the K6 phases need nobody. The runner's window gate keeps its own tab
  usable, or skips the phase at no load (exit 2, `window_gate_<phase>.json`).

**THE STOP LINES:**

- section 3's 22 STOP-ALL kinds, unchanged in r2;
- two new phase-level stops, each with no further load in its phase:
  `scroll_no_progress` (phase 1, before any item), and a window skip (exit
  2, before any load);
- for the GO's words: these two do not end the session (NIT-5), and the GO
  should name the search cap it means (NIT-6).

### 13.9 r3, and READY for session 14c (2026-11-28, 20:0x IST)

**Superseded by 13.10.** This r3 (`459d339d38ed99d6`, kept as
`runner_s14c_r3_interim.py`) still sent Page.bringToFront, the r2 warm
re-check's R2-F1. 13.10's r3 sends none, and 13.10 is the READY.

**WHY r3.** The orchestrator's "build r2" message carried the review's five
items, and it reached this lane only after 13.8's READY.

- r2 carried items 1 (N1), 3 (the chained shell) and 4 (UNATTENDED).
- It lacked item 2, a census on "target none", and item 5, NIT-8.
- r3 adds both. 13.8's READY, which named r2, is superseded.

**r3.** `runner_s14c.py`, the same bytes as `runner_s14c_r3.py` (sha256
`459d339d38ed99d6`), is built from r2 by `patch_s14c_r3.py`, which refuses
unless its source is r2.

- **R3-1, the census.** With NO target at all, the scroll pass records, before
  its STOP:
  - every element in main, by its depth below main, and main and its
    ancestors (0 and up), whose overflow-y is auto, scroll or overlay
    ("styled");
  - how many of those have more to scroll than they show ("overflowing");
  - html's, body's and main's overflow-y words, and whether the document
    overflows.
  - Counts and closed CSS words only. A STOP is then a measurement.
- **THE REACH, by AST:** changed, the docstring and `scroll_pass_14c`; added,
  `SCROLL_CENSUS_JS`. 43 lines (`delta_r2_to_s14c_r3.diff`).
- **NIT-8, in the harness.** S1's fixture now holds the sections, the aside
  and a footer inside main, under main > div > div, as on 14b's page. Its
  scroller stays main's parent; S6 has the scroller at main > div > div.

**RED FIRST** (VERIFIED, slice c14, check mode):

| check | what it asks | r1 | r2 | r3 |
|---|---|---|---|---|
| S10 | nothing scrolls: the STOP carries the census | **red** | **red** | pass |
| S11 | a styled scroller inside main, with nothing to scroll, is counted: styled, not overflowing | **red** | **red** | pass |
| S1 | NIT-8's realistic DOM, with main's parent scrolling | pass | pass | pass |

- r3 passes 29 of 29.
- r2 passes 27 of 29, red exactly on S10 and S11.
- r1 passes 18 of 29.

**THE SETS:**

- **The gate's main slice on r3:** 31 of 31 (19:52 to 19:54).
- **Two earlier runs failed one check each**, with the CPU at 62 to 99% from
  other lanes. One failed H2 (an error after rank 31's press), the other D3
  (the page closed). Neither check reaches r3's change.
- **A sampler beside the passing run** saw its browser alive to the end, and
  no kill command on the box. The two failures' cause is UNVERIFIED.
- **Not re-run:** `main_async` is unchanged from r2, and the close, entry,
  table and tabs sets are byte-identical to r2's runs (13.7).

**THE HEAD** is the commit that adds this section: the record alone, on top of
the certified `16ed7817`, and through 13.8's commit.

- The runner is gitignored, so no tracked file but this record changes.
- `16ed7817` is certified by lane CI 46151495063 and the full matrix
  46152089610.
- The standing rules let a head carrying only the lane's own record on top of
  a full-matrix-certified sha be fast-forwarded on that certification.

**THE PINS.** The full values go in `_state/live16/pins.json`, written after
the commit that adds this section.

- `runner_s14c.py` (r3) is `459d339d38ed99d6`.
- Every other pin is 13.8's.

13.8's phases, budget, commands and stop lines stand. A phase-1 STOP
`scroll_no_progress` with no target now records the census.

**HOLD.** PHASE B starts only on a `_TEAM_LEAD_GO.md` that names r3's pins. It
comes after the warm re-check of r1 to r2 and of r2 to r3, and the
orchestrator's fast-forward of master. The session runs unattended.

### 13.10 r3 with R2-F1, and READY for session 14c (2026-11-28, 20:1x IST)

**THE ORDERS** (deleted as the ack at 20:00:06; copies in the lane's scratch):

- `_TEAM_LEAD_R3.md` (19:45): no GO on `d87d97ec`. r3 is r2 plus the census
  and NIT-8, built on top of `d87d97ec`, to which master was fast-forwarded.
  - Rulings for the GO's words: at most 5 searches a session, with 3 or 4
    expected, and an unexpected All filters re-query counts as one.
  - `scroll_no_progress` and a K6 window skip are PHASE-level stops; the
    session goes on.
  - NIT-2's stricter restore check is not required for 14c. It is a known
    gap, offered for 14d.
  - Loads: at most the smaller of the ledger's free count at the preflight
    and 40, at least 20 s apart.
- `_TEAM_LEAD_R3_BRINGTOFRONT.md` (19:58): r3 also takes R2-F1, the NATURAL
  finding of review14c28's r2 warm re-check.

**R2-F1, AS THE REVIEW FOUND IT.**

- `page.bring_to_front()` sends Page.bringToFront. Chromium implements it as
  window activation. On a MINIMISED window that is `ShowWindow(SW_RESTORE)`,
  the very restore the K6 ruling dropped. Then, for any window, it is
  `SetWindowPos(HWND_TOP)` and `SetForegroundWindow`.
- Windows grants that once its foreground lock times out: 200,000 ms on this
  box, so an idle machine qualifies after 200 s without input.
- The measurement in 13.7, that bringToFront did not take the foreground,
  held for a covered window with recent input. It does not hold in general,
  and the K6 ruling that rested on it is corrected.

**r3** (`runner_s14c.py`, the same bytes as `runner_s14c_r3.py`, sha256
`c0d61e0dd07b5ed7`, built from r2 by `patch_s14c_r3.py`) is r2 plus:

- **R3-1, the census** (13.9);
- **R3-2, R2-F1.** BOTH `page.bring_to_front()` calls are deleted: in
  `capture()`, which ran on every load of every phase, and in
  `window_gate_14c`. No step of the runner sends Page.bringToFront, calls
  `front_window`, or sends `Browser.setWindowBounds`.
  - The K6 gate is now focus emulation, then the tab must read visible AND
    focused. One retry, then the phase is SKIPPED (exit 2, no load), with the
    reason and `minimised_at_gate` in `window_gate_<phase>.json`.
  - "### the window: ... no OS foreground taken" is now true for every phase.
  - An attached page renders and reads visible while covered or minimised,
    before any bring-to-front (13.7), so nothing depended on the call.
- **NIT-8, in the harness** (13.9).
- **THE REACH, by AST:** changed, the docstring, `capture`, `scroll_pass_14c`
  and `window_gate_14c`; added, `SCROLL_CENSUS_JS`. 76 lines
  (`delta_r2_to_s14c_r3.diff`, items 2, 5 and R2-F1 together).

**RED FIRST** (VERIFIED):

- **review14c28's own `r2_gate_stub.py`**, imported and run unchanged from its
  folder. It drives each runner's real `main_async` and window gate with no
  browser.
  - On r2, its cases A, B and C send Page.bringToFront 2, 1 and 1 times.
  - On r3, every case sends none.
- **Slice c14, check mode.**
  - W7 now counts bringToFront as well as `front_window`: r2 sent 8 in W1 to
    W6, and r3 sent 0.
  - W8 counts every bringToFront the runner sends across the whole slice,
    every load's `capture()` and every gate attempt included. r1 sent 13, r2
    sent 21, and r3 sent 0.
  - r3 passes 30 of 30.
  - r2 passes 26 of 30, red exactly on W7, W8, S10 and S11.
  - r1 passes 18 of 30.

**THE SETS ON r3.** `capture()` runs on every load, so every slice of the gate
set reaches changed code:

- main, 31 of 31;
- phase, 20 of 20;
- r1, 16 of 16;
- r2, 16 of 16.

Each exited 0 inside the bound, with the CPU at 54 to 90% from other lanes.
`main_async` is unchanged from r2, so the close, entry, table and tabs sets are
not re-run (13.7). The composer checks test 14d's phase, which 14c cannot run.

**KNOWN, NOT FIXED IN 14c:**

- **Q1** (R2-N6). The one failure of 13.7 looks like a real race in the press
  path: a page's response arrives before its new document commits, and the
  next read meets the navigation. That is a STOP-ALL `press_outcome_unread`.
  - It fails safe: it would end the session, on rank 31's press or on phases
    25 to 27.
  - It is accepted for 14c (the orchestrator). The fix is for 14d: Q1 made
    clock-independent, and a response-before-commit case added.
- **NIT-2:** a known gap, for 14d.
- **The re-check's other NITs:**
  - R2-N2: the walk never tests the first section itself.
  - R2-N3: the start is recomputed on every reading, which fails closed.
  - R2-N4: the gate sits outside `main_async`'s try and finally, which fails
    closed.
  - R2-N5: the GO's words, now ruled.
  - R2-N7: W7 and W4. W7 is now extended, and W8 added.
  - R2-N8: the pins. They now name r3.

**THE HEAD** is the commit that adds this section: the record alone, on top of
`6fa93576`, `d87d97ec` (master) and the certified `16ed7817`. No tracked file
but this record changes (the runner is gitignored). Lane CI and the full
matrix on this exact head are run after this commit; their ids are in the
READY message.

**THE PINS** (`_state/live16/pins.json`, written after this commit):

- `runner_s14c.py` (r3) is `c0d61e0dd07b5ed7`.
- Every other pin is 13.8's.

13.8's phases, budget, commands and stop lines stand, with the search cap at 5
as ruled.

**HOLD.** PHASE B starts only on a `_TEAM_LEAD_GO.md` that names these pins. It
comes after review14c28's warm re-check of r2 to r3 reads GO, and master is
fast-forwarded to this head. The session runs unattended.

## 14. Live session 14c and its continuation 14c-bis, the runs (2026-11-28, unattended)

**Two sittings, one session folder (`live16`), one pinned runner.** 14c ran
phases 1 to 3 and ended at phase 3's STOP-ALL (14.1 to 14.7). 14c-bis, on the
orchestrator's second GO, continued from phase 4 with rank 150 skipped, and
ended at phase 9's STOP-ALL (14.8 to 14.14). One close-out covers both (14.15
to 14.17).

**Run by `live14b`**, on r3 (`runner_s14c.py`, sha256 `c0d61e0dd07b5ed7`)
and the live16 pins of 20:10:47. Both ran in 13.8's order, with 11.9's
commands and 13.8's substitutions. Nobody was at the window, and no step asked
anyone to front, click or watch one (LIVE-SESSIONS-RUN-WITHOUT-HIM). No pinned
file was edited.

**THE GO** (`_TEAM_LEAD_GO.md`, 20:33 IST). It was deleted as the ack at
20:34:15, after a copy was kept in the lane's gitignored scratch.

- The head `acd9df5c`, which master equals, with 13.10's pins.
- Loads: at most the smaller of the ledger's free count at the preflight and
  40, at least 20 s apart. Searches: at most 5, with 3 or 4 expected. An
  unexpected All filters re-query counts as one.
- Phase-level stops: `scroll_no_progress`, a K6 window skip, and a lost
  target. Every other STOP ends the session.
- No step takes the OS foreground. UNREAD-SKIPPED. Accepted for this session
  only: the start script's plain launch, Q1's press race, and LIVE-WINDOW-CDP,
  now unattended.

**BEFORE CHROME** (20:34 to 20:39 IST, VERIFIED):

- `verify_pins_s14c.py`, without `--before-fast-forward`: ALL-MATCH True, on
  all 14 of its checks. They include the branch head, the clean tracked tree
  and the main checkout's start script.
- `os_check` (20:34:28): 9224 down, 0 clients, no Chrome on the dedicated
  profile, no lock, no flag. Port 9223 had 0 listeners.
- The pinned ledger: session 14's 3 left the window at 20:39:17. Read at
  20:39:26, it held 2 in the trailing 12 h, 14b's, so **38 free**. That set
  14c's room at 38 loads.

**THE START** (0 loads, VERIFIED):

- 20:39:40: the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`. Outcome `started`, Chrome 158, `exit_type` Normal
  before and after. The startup setting was absent, with 0 startup pages and
  0 on LinkedIn. The browser's pid was kept for the close.
- 20:40:32: `os_check`. 9224 was held by one listener, the dedicated profile's
  one browser process (started 20:39:45), with 0 clients and no lock.
- 20:40:51: the flag raised.
- 20:41:11: `tabs_check`. 1 page, 0 on LinkedIn, 1 blank; 1 listener, the
  dedicated one. Exit 0.
- 20:41:51: `attach_check`, as `--only attach_check`. PASS, 4 events,
  `[0, 1, 0]`, restored, 0 loads.
- 20:42:30: phase 1's window gate read the tab usable at its first reading.
  Focus emulation was on, the window `normal` (`minimised_at_gate` False), and
  the tab visible and focused. Phases 2 and 3 are not K6 phases, so they were
  not gated. Every phase's window line read "usable over CDP (the gate)" or
  "no OS foreground taken".

### 14.1 14c's loads

| load | IST | phase | landing | what it read |
|---|---|---|---|---|
| 1 | 20:42:36 | 1 `profile` (E5) | served, same depth, another url: his root | E5 at its first load; the top card; the scroll pass, 8 steps to main's bottom |
| 2 | 20:44:12 | 2 `c_srch_3a` | served exact | the AI-route search; Easy Apply on and back, RESTORED True; All filters opened, read and closed |
| 3 | 20:46:59 | 3 `newsletter_form` | served exact: the new-article address | the composer; Manage opened; Create newsletter pressed; STOP-ALL `publishing_control` |

- Every load was recorded in the pinned ledger before it was made.
- None drew a wall, a checkpoint or a challenge (each: walled False, 0
  challenge terms).
- They were 95 s and 168 s apart, by the session ledger's own times.
- No press loaded a document. The click site and the document watch counted
  none, so the session ledger holds these 3 and nothing else.

### 14.2 14c's searches

| search | IST | what |
|---|---|---|
| 1 | 20:44:12 | load 2 itself: the AI-route search |
| 2 | 20:44:35 | the Easy Apply ON press, a filter re-query recorded before the press |
| 3 | 20:44:55 | the Easy Apply OFF press, recorded before the press |

Opening All filters re-queried nothing: the view was unchanged, and no search
was counted. That is 3 of the 5, as expected.

### 14.3 What each of 14c's phases showed

**Phase 1, `profile`: exit 0, 1 load.**

- **E5:** his root served through the shipped loader, and the self rule
  proved it at its first load, by his edit controls (2 on the landed member,
  0 edit routes on another). The alias rewrite arrived after 795 ms.
- People gate v2 withheld the raw (L1 10, N1 52, R1 11, R2 9), and the
  skeleton was kept.
- The top card drew as in 14a and 14b: More 1 (0 visible), Resources 1 (1),
  Open to 2 (1), Enhance profile 2 (1) and Add profile section 0. The editor
  routes on the first render: `edit/forms/summary/new/` 1, `edit/intro/` 1,
  `edit/secondary-language/` 1, and 1 other form.
- **OUT by content, found and not pressed** (r3d): the top-card opener
  (Resources) and the photo (1 image button). Add custom button was drawn 0
  times.
- **The scroll pass held live (C2, VERIFIED).**
  - Its target was `main` itself (depth 0), as 13.2 measured on 14b's
    skeleton.
  - It made 8 steps, and each one moved. Main's elements went from 2,577 to
    3,184, with 2 structure changes. It reached the bottom with no stall, and
    the target never changed. Proved True.
  - After it, Experience and Education each drew once in main; in 14b both
    read 0. Skills, Services and Recommendations still read 0.
  - The editor routes after it add `certification/new/`, `education/new/`
    and `project/new/` once each, and `position/<digits>/` 4 times.
  - The scrolled skeleton differs from the first, by sha256 (393,933 bytes
    against 324,614). In 14b the two were identical.
- **E23's input:** 0 skill ids and 1 insight index, kept in gitignored state
  and never printed. So `name_items_s14c.py skill` printed "drawn by E5's
  reading: 0" and NOTHING TO NAME (exit 2), and `skill_index` named the first
  index (exit 0). Phase 7 has no item; phase 24 has its item.
- **Rank 31: not pressed.** The add-a-position link
  (`edit/forms/position/new/`) was drawn 0 times (`not_exactly_one_link`).
  The Experience scope matched 2 elements, so the reader, which reads exactly
  one, did not read its controls.

**Phase 2, `c_srch_3a`: exit 0, 1 load, 3 searches.**

- Served exact. People gate v2 withheld the raw (R2 1), and the skeleton was
  kept.
- **The first view:** the AI route; 25 cards, ids and rows, 0 unparsed; the
  total capped at 99 shown. The Easy Apply toggle had 2 inputs (1 visible),
  0 checked. The address keys: `currentJobId` and `keywords`.
- **ON** (search 2, 20:44:35): checked 2, and 6 ids shared with the first
  view. `f_AL` (true), `origin` and `referralSearchId` were added, and
  `currentJobId` changed. No document loaded.
- **OFF** (search 3, 20:44:55): checked 0, and 25 of 25 ids shared with the
  first view. The keys: `currentJobId`, `keywords`, `origin` and
  `referralSearchId`. No document loaded.
- **The judge read RESTORED True (C1, VERIFIED live).** Every condition held:
  the first view's id set, every `f_*` key, the toggle at 0, no key added or
  missing but `origin` and `referralSearchId` by name, and every key the
  press touched back. The same address: False, as in 14b.
- **All filters** (the toolbar's one button, drawn and visible once) was
  pressed. It added 29 controls, 26 checkboxes and 3 radios, and the panel
  drew one close word, Close.
  - **The close took five steps** (VERIFIED, the reading's `close_steps`).
    3 Escapes (20:45:30, :34 and :39) left it open. The trigger's re-press
    was not actionable. The observation (20:46:06) read the focus inside an
    `aside`, no modal, the panel visible, and no late close. That is
    `did_not_close`, and the not-closed skeleton was kept, byte-identical to
    the open one.
  - The phase then pressed the panel's one close word, Close, and the
    controls the panel had added were gone. The view was unchanged and the
    address unmoved. No re-query was counted.

**Phase 3, `newsletter_form`: exit 4, STOP-ALL `publishing_control`, 1
load.**

- The composer served exact on the new-article address. People gate v2
  fired no rule, since no other member was drawn. Its S line asks for no
  raw, so only the skeleton was kept.
- **Two presses** (VERIFIED, the pace stamps and the skeletons):
  - Manage's trigger. Its open menu was kept as a skeleton at 20:47:24: 8
    items, each a `div` with `role=button` and no address, as in session 12.
  - Then the one item named exactly Create newsletter, stamped at 20:47:41.
- **After the second press:**
  - No document loaded (VERIFIED): the click site's request listener and the
    document watch counted none.
  - A dialog was drawn, and it did not change across the 1 s modal read
    (DERIVED, from the timing). The read ends at once only on an unchanged
    dialog. The stamp, the 1.5 s settle, one 1 s read and the close all end
    within 2.7 s, before a second read could start.
  - Health: walled False, 0 challenge terms. 0 commit signs, and no save
    drawn pressed.
  - **Then the article guard raised STOP-ALL `publishing_control`.** No
    autosave word had risen. So, by the guard's own code, the address's path
    was no longer `/article/new` and was not an `/article/edit/` path
    (DERIVED). The press moved the address with no document: an in-page
    route.
- **Nothing was typed, and nothing in the form was pressed** (DERIVED). The
  one click site made no press after Create newsletter, because the STOP came
  before the form was read. The runner closed its tab with the form
  unsubmitted. A newsletter needs a title typed and the form's own create
  control pressed, so none was created (DERIVED; UNVERIFIED by a read, since
  nothing loads after a STOP-ALL).
- **What disk does not hold: the landing.** The phase re-raises a STOP-ALL
  without recording its reading, and `_article_guard` keeps none. So the path
  the press reached is lost: there is no `newsletter_form.json` and no form
  skeleton (lesson 26).

### 14.4 14c's close: no load after the STOP-ALL

- No compare of his root was deferred: `root_signatures.json` is absent, and
  phase 1 pressed nothing on his root. `root_settle` was not run.
- 20:48:01: `close_chrome_s14b.py --port 9224 --pid <the browser's>
  --profile <the dedicated profile>`, with the flag standing. It judged "the
  dedicated browser", with 1 listener on the port, owned by the pid.
  `Browser.close` was answered in 0.36 s, and the browser exited 8.81 s
  later, inside the 30 s wait. The path: `cdp_browser_close`. Nothing was
  killed. Exit 0.
- 20:48:38: the flag lowered; no compare was pending.
- 20:48:42: `os_check`. 9224 down, 0 listeners, 0 clients, no Chrome on the
  profile, no lock, no flag. Port 9223 had 0 listeners. His own Chrome was
  never named or signalled.
- **No restore prompt.** After the close, the profile's `Preferences` read
  `profile.exit_type` Normal (VERIFIED, a read only). So the next start
  offers none (DERIVED, as in 12.3).
- **The runner's processes are gone** (VERIFIED, 20:51). No python, Chrome,
  PowerShell or node process had a command line naming the s14c runner
  folder, the teardown, the check clock, the dedicated profile or port 9224.
  The filter was by command line only, never an image-wide kill.
- The session folder is preserved in the main checkout's gitignored
  `_state/preserved/live16-2026-11-28`: 23 files, each identical by sha256.
  No raw page was kept.

### 14.5 The ledgers after 14c

- The session ledger (`live16`): 3 loads, at 20:42:36, 20:44:12 and
  20:46:59, and 3 searches.
- The pinned account ledger, read at 20:48:46: 3 records for 14c
  (`live-s13/16/live_census`) and 14b's 2. That is 5 in the trailing 12 h,
  so **35 free**. 14b's 2 leave the window at 04:58:19 IST on 11-29, and
  14c's 3 by 08:46:47 IST on 11-29.
- The two ledgers agree at 3.
- **A correction to 13.8:** it gave 37 free after 20:39:17. The preflight
  read 38: session 14's 3 had left, and only 14b's 2 remained.

### 14.6 14c's accepted residuals, as met

- **The start script's plain launch:** Chrome started at 20:39:40. Whether
  its window took the OS foreground is the orchestrator's measurement, with
  its own read-only sampler, not this lane's.
- **No runner step took the foreground.** r3 has no bring-to-front, window
  or foreground call (13.10, by AST and at runtime), and every phase printed
  its window line as above.
- **Q1's press race:** not met. No press ended in `press_outcome_unread`.
- **LIVE-WINDOW-CDP:** 9224 was bound to 127.0.0.1. It was down before the
  start and after the close, with 0 clients at 20:40:32, before load 1.
  Whether another local process attached during the session is not measured;
  that is the accepted residual.
- **The 30 s exit wait:** the browser exited 8.81 s after the reply.
- **The phase-level stops did not fire.** The scroll pass proved, the gate
  read usable, and no target was lost.

### 14.7 What 14c did not reach

- **Not run because of the STOP-ALL:** phases 4 to 20 and 22 to 27. 14c-bis
  took them up (14.8).
- **No item:** phase 7, since E5's reading drew no skill id. Phase 24 had
  its item.
- **OFF by 13.8:** phases 21 and 28.
- **From phase 1:** rank 31's press, with no link drawn. **From phase 3:**
  the form's read and its close.

### 14.8 14c-bis: the GO, before Chrome, and the start

**THE GO** (`_TEAM_LEAD_GO.md`, 21:2x IST). It came after the lane's answer,
read from the runner's code, that a continuation needed no code change. It
was read in full, copied to the lane's gitignored scratch, and deleted as the
ack at 21:21:26.

- The same certified head `acd9df5c`, the same r3 and the same live16 pins,
  with no code change.
- Start at `discovery` and go on in 11.9's order. NEVER call
  `newsletter_form`: rank 150 is skipped by procedure, not by code. Phase 7
  is vetoed, and phases 21 and 28 are OFF.
- E5 carries over from 14c's phase 1, with no `profile` re-run.
  `self_member_changed` stays STOP-ALL, so a stale E5 can only stop.
- A continuation of `live16`, as the code enforces it (the runner refuses any
  other session folder). Loads: at most the ledger's free count at the
  preflight, under the session's 37 and 3 a call. Searches: at most 2, since
  live16 holds 3 of the 5.
- Stops:
  - `tabs_check`'s exit 4 is a session STOP, by procedure. The meter asks for
    the tabs reading before a session's load 1 only, and live16 already held
    loads.
  - The three phase-level stops, as in 14c.
  - Every STOP-ALL ends the session.
- Restated for this sitting: LIVE-WINDOW-CDP, the start script's plain
  launch, and Q1's press race.
- The orchestrator merges nothing into master during the session.

**BEFORE CHROME** (21:21 to 21:22 IST, VERIFIED):

- The lane's uncommitted record and INSTRUMENTS edits were copied out to its
  gitignored scratch, identical by sha256, and restored from HEAD. Nothing
  was merged into `live-s13`.
- `verify_pins_s14c.py` (21:21:36): ALL-MATCH True, with
  `tracked_tree_clean` and `branch_head` True.
- `os_check` (21:21:51): 9224 down, 0 clients, no Chrome on the profile, no
  lock, no flag. Port 9223 had 0 listeners.
- The pinned ledger at 21:21:57: 5 in the trailing 12 h, so **35 free**.
  That set 14c-bis's room at 35 loads, under the session's 37.

**THE START** (0 loads, VERIFIED):

- 21:22:07: the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`. Outcome `started`, Chrome 158, `exit_type` Normal
  before and after. The startup setting was absent, with 0 startup pages.
  The pid was kept for the close.
- 21:22:26: `os_check`. One listener, the dedicated profile's one browser
  process (started 21:22:11), with 0 clients and no lock.
- 21:22:49: the flag raised.
- 21:22:56: `tabs_check`. 1 page, 0 on LinkedIn, 1 blank; 1 listener, the
  dedicated one, on a new launch. Exit 0, so the procedural STOP did not
  apply.
- 21:23:16: `attach_check`, as `--only attach_check`. PASS, 4 events,
  `[0, 1, 0]`, restored, 0 loads.

### 14.9 14c-bis's loads and searches

| load | IST | phase | landing | what it read |
|---|---|---|---|---|
| 4 | 21:23:51 | 4 `discovery` | served exact | the suggestions page: 0 cards, 1 heading |
| 5 | 21:24:27 | 5 `featured` | redirected, path depth 4 to 2 | his root, as in session 11 |
| 6 | 21:25:19 | 6 `manage_syncing` | served, same depth, another url | the contacts entries' words; the raw kept |
| 7 | 21:26:01 | 8 `intro_landing` | served, same depth, another url | the intro editor's path, a modal drawn |
| 8 | 21:26:38 | 9 `contact_info` | served, same depth, another url: his root | E5's member again; the overlay and the form; STOP-ALL `editor_not_closed` |

- Every load was recorded in the pinned ledger before it was made.
- None drew a wall, a checkpoint or a challenge.
- They were 36.7, 51.5, 42.6 and 36.6 s apart, by the session ledger's own
  times.
- No press loaded a document.
- **No search was made.** live16 still holds 3 of the 5.
- Phase 7 (`skill_form`) was not called. E5 drew no skill id, so there was no
  item to give it (14.3).

### 14.10 What each of 14c-bis's phases showed

**Phase 4, `discovery` (rank 161): exit 0, 1 load.** It served exact.
People gate v2 fired no rule, and the skeleton was kept, with no raw asked.
The page drew 0 suggestion cards, 0 dismiss, connect or follow controls, and
1 heading. The invitation badge read unreadable before and after. Nothing was
pressed.

**Phase 5, `featured` (rank 34): exit 0, 1 load.** The address REDIRECTED,
path depth 4 to 2, as session 11's did, so the landing is his root. People
gate v2 withheld the raw (L1 10, N1 41, R1 10, R2 9, R4 1). The reading drew 7
controls, with Featured 1, Posts 1, Edit 1 and Show all 15 as words, and 20
`/feed/update/` and 75 `/in/` addresses. Nothing was pressed.

**Phase 6, `manage_syncing` (rank 158): exit 0, 1 load.** It served at the
same depth on another address. People gate v2 kept the raw, since no other
member was drawn, and the S+R line kept it in gitignored state. Contacts 1
and Remove all 3 were drawn as words; the reading counted 0 controls. Nothing
was pressed.

**Phase 8, `intro_landing` (rank 103's address): exit 0, 1 load.** The alias
rewrite arrived after 777 ms, and the address landed on the editor's path
with a modal drawn. People gate v2 withheld the raw (L1 10, N1 36, R1 10, R2
9, R4 1). Its words included Edit intro 2, Headline 1, Industry 1 and Save 3.
Nothing was typed or pressed, and the tab was closed with the editor unsaved.

**Phase 9, `contact_info` (rank 30): exit 4, STOP-ALL `editor_not_closed`, 1
load.**

- The window gate read the tab usable at its first reading: focus emulation
  on, the window `normal`, visible and focused.
- His root served through the shipped loader. The self rule proved it at its
  first load, by his edit controls (2 on the landed member, 0 on another),
  and **the member was the one E5 proved** (VERIFIED). People gate v2
  withheld the raw (L1 10, N1 41, R1 10, R2 10, R4 1).
- **Press 1, the overlay:** the top card's Contact info link, which the one
  matcher answered `match`. It landed on its target with no document, and
  drew one dialog: 1 button, 2 headings and 3 links, with Contact info, Edit
  contact info, Email, Phone and Dismiss among its words.
- **Press 2, the form inside it:** Edit contact info, `match` again. It
  landed on its target with no document. The dialog then drew 6 buttons, 1
  editor, 1 input and 3 selects, with Save 3, Back 3 and Dismiss 1 among its
  words. Nothing was typed.
- **The close: 3 Escapes, then the STOP.** No Dismiss was pressed. The STOP
  came 1.5 s after the third Escape (the press stamp at 21:27:25, the
  not-closed skeleton at 21:27:27), and a press waits 20 s.
- **The page had closed** (VERIFIED, by sha256). The not-closed skeleton is
  byte-identical to his root's skeleton from before press 1. The form and the
  overlay were both gone, and his root was drawn as it was first read, its
  text the same by hash.
- **So the STOP was false** (DERIVED, from `close_opened` and the skeleton).
  - The judge calls the form closed only when no more modals are visible than
    before ITS press (1, the overlay) AND the address is the one before its
    press: the overlay's.
  - The modal count passed, at 0. So the address is what failed: the page
    had gone back past the overlay, to his root.
  - A judge that measures a nested opening's close against its parent's
    address reads a full close as "not closed" (lesson 28).
- **A POSSIBLE CPU-contention artifact** (the orchestrator, 21:3x). Another
  lane ran a 4-worker local pytest from about 21:25 to 21:27 IST while the
  flag was up, against the box rule. The close ran from 21:27:22 to 21:27:27,
  at that window's tail. Two causes fit the identical skeleton, and disk
  cannot separate them:
  - (A) STRUCTURAL: one Escape on the form returns the page to his root,
    closing the overlay with it, so every run of rank 30 stops so;
  - (B) CONTENTION: the form closed slower than the judge's 1.5 s settle, so
    a second Escape was sent and closed the overlay too.
  - The box's own traces while the flag was up (21:22:49 to 21:28:15), with
    the lanes not attributed: pytest temp folders written at 21:22:45 to
    21:23:55, at 21:25:52 and at 21:28:14 to 21:28:19, and a basetemp
    written up to 21:26:49. At 21:39:50, after the session, the CPU read 54
    to 97% over 5 samples.
  - **RULED (the orchestrator, 21:4x): no re-run.** 14d's fix makes the close
    judge accept a return to his root's pre-press skeleton, byte for byte, as
    CLOSED. That fixes the stop under A and B alike, so telling them apart is
    not worth pausing the fleet.
- **His root:** the compare after the closes was not reached. The skeleton
  identity above is the evidence that it is unchanged.

### 14.11 14c-bis's close: no load after the STOP-ALL

- No compare of his root was deferred: `root_signatures.json` is absent.
  `root_settle` was not run.
- 21:27:55: `close_chrome_s14b.py`, with the flag standing. It judged the
  dedicated browser, with 1 listener owned by the pid. `Browser.close` was
  answered in 0.06 s, and the browser exited 0.99 s later. The path:
  `cdp_browser_close`. Nothing was killed. Exit 0.
- 21:28:15: the flag lowered; no compare was pending.
- 21:28:19: `os_check`. 9224 down, 0 listeners, 0 clients, no Chrome on the
  profile, no lock, no flag. Port 9223 had 0 listeners. His own Chrome was
  never named or signalled.
- The profile's `Preferences` read `exit_type` Normal (VERIFIED, a read
  only).
- **The runner's processes are gone** (VERIFIED, 21:28:33). No python,
  Chrome, PowerShell or node process had a command line naming the s14c
  runner folder, the teardown, the check clock, the harness, the dedicated
  profile or port 9224. The filter was by command line only.
- The session folder is preserved again, as
  `_state/preserved/live16-bis-2026-11-28`: 38 files, each identical by
  sha256. 14c's snapshot stays as it was.
- The lane's held edits were put back after the session, each matching its
  held sha256.
- Master moved to `e6aaf960` at 21:30:08 (master's reflog), after the flag
  was lowered at 21:28:15. So nothing was merged during the session.

### 14.12 The ledgers after both

- The session ledger (`live16`): 8 loads, 14c's 3 and 14c-bis's 5, and 3
  searches, all of them 14c's.
- The pinned account ledger, read at 21:28:23: 8 records for live16
  (`live-s13/16/live_census`) and 14b's 2. That is 10 in the trailing 12 h,
  so **30 free**. 14b's 2 leave the window at 04:58:19 IST on 11-29, and
  live16's last at 09:26:36 IST on 11-29.
- The two ledgers agree at 8.

### 14.13 14c-bis's accepted residuals, as met

- **`tabs_check`:** exit 0, on the new launch, so the procedural STOP was not
  needed.
- **E5 carried over:** phase 9's own proof found the member E5 proved. It
  neither stopped nor misled.
- **LIVE-WINDOW-CDP:** 9224 was bound to 127.0.0.1. It was down before the
  start and after the close, with 0 clients at 21:22:26.
- **The start script's plain launch:** Chrome started at 21:22:07. Whether
  it took the OS foreground is the orchestrator's outside measurement.
- **No runner step took the foreground.** Every phase printed "no OS
  foreground taken" or the gate's line.
- **Q1's press race:** not met. Phases 25 to 27 were not reached.
- **The phase-level stops did not fire.**

### 14.14 What the two did not reach

- **Not run because of 14c-bis's STOP-ALL:** phases 10 to 20 and 22 to 27.
- **Skipped by procedure:** rank 150, phase 3, was never called in 14c-bis.
- **No item:** phase 7.
- **OFF:** phases 21 and 28.
- **From 14c's phase 3:** the form's read and its close. **From 14c-bis's
  phase 9:** the form's close as the runner judges it, and his root's compare
  after it.

### 14.15 Rows moved: none

Each line was a capture, and a capture moves no row by itself (10.7).

- The capture queue's `captured_already` cells for eight lines now name the
  sittings' skeletons, in the preserved folders: ranks 3, 31 and 132 (14c),
  and ranks 161, 34, 158, 103 and 30 (14c-bis). Each cell was appended to, on
  master's queue after census-calls28's edits.
- Rank 150's cell is unchanged. Its form was never read, so no skeleton of
  it exists.
- No skeleton is exported to tracked fixtures: no order named an export.

### 14.16 What needs the orchestrator

1. **Rank 30's close judge reads a full close as "not closed"** (14c-bis;
   the skeleton identity VERIFIED, the cause DERIVED). The form's close is
   measured against the overlay's address, and the page had gone back past
   the overlay to his root.
   - Two hypotheses fit, and neither is separated (14.10). (A) STRUCTURAL:
     one Escape on the form closes the overlay too. (B) CONTENTION: the form
     closed slower than the 1.5 s settle, so a second Escape closed the
     overlay. The box's traces while the flag was up, lanes not attributed:
     pytest temp folders at 21:22:45 to 21:23:55, 21:25:52 and 21:28:14 to
     21:28:19, a basetemp up to 21:26:49, and a 4-worker run from about 21:25
     to 21:27 (the orchestrator).
   - RULED (the orchestrator, 21:4x): no re-run. 14d's fix, red first: the
     close judge accepts a return to his root's pre-press skeleton, byte for
     byte, as CLOSED. That fixes the stop under A and B alike.
   - Only rank 30 runs the close judge on one opening inside another; every
     other self-root press closes back to his root.
2. **Rank 150's press moves the address, and the guard ends the session on
   it** (14c). DERIVED: Create newsletter drew a dialog and moved the path off
   the new-article address with no document. The article guard reads any
   such move as `publishing_control`. Two things for 14d:
   - a ruling: is the form's own route a landing the phase may read, by
     closed path words, or does the press stay a session stop?
   - either way, the guard keeps the reading it raised on, red first: the
     landing's path words and the dialog's counts (lesson 26).
3. **All filters on the AI route ignores Escape and its own trigger** (14c).
   Only its Close closed it, after close steps from 20:45:30 to 20:46:06. 14d
   can aim the one close word the panel draws first, if ruled.
4. **Rank 31's link is not drawn on his root** (14c), even after a proved
   scroll that drew the Experience section. Its line needs a re-aim. The
   Experience scope matched 2 elements, so its controls were not read either.
5. **No skill id is drawn on his root after the scroll** (14c), and Skills
   reads 0 in main. Phase 7 (rank 40) has no item; phase 24 (rank 71) has
   one.
6. **The account:** 30 free now, 32 after 04:58 IST on 11-29, and 40 after
   09:27 IST on 11-29.
7. **The GO's harvest list and the review differed by one name: RULED**
   (the orchestrator, 21:1x). INSTRUMENTS 125 holds the review's
   shown-failing six, `c2_r2check.py` among them. `c2_variant.py`, which the
   GO had named, is struck: its author declared it disposable.
8. **The next sitting** (RULED, the orchestrator, 21:4x): no further sitting
   tonight. Phases 10 onward and rank 30's capture go to a deliberately quiet
   box, likely on 11-29 after the ledger is back, with the CPU sampler
   running alongside. From the runner's code (nothing run), for its GO:
   - **Phase 10 (`article_drafts`) can stop falsely** (DERIVED). The article
     guard is not called after the Drafts press. But Drafts is a `div` with
     `role=button` in the same menu as Create newsletter, which moved the
     path with no document in 14c. If Drafts does the same, the phase closes
     Manage with `close_all`, whose close check needs the composer's path
     back. That raises `did_not_close`, and the phase turns it into STOP-ALL
     `press_outcome_unread`. Run phase 10 last, or move it to 14d.
   - **The session ledger binds:** live16 holds 8 of its 40, so 32 remain,
     even after the account is back to 40. Phases 10 to 24 need 27 at most,
     and phases 10 to 27 need 36.
   - **A re-pin:** after this close-out's commit, the worktree head is no
     longer `acd9df5c`, so `verify_pins_s14c.py`'s `branch_head` fails. No
     file the runner pins or imports changed on master `e6aaf960` or on
     census-calls28 (VERIFIED, by git diff on those paths), so a re-pin moves
     the head alone.
   - **Exit 3:** `did_not_close` and `article_landing_not_new` are not STOP-ALL
     kinds. The GO should name whether such a stop ends the session.
   - **RULED for 14c-ter** (the orchestrator, 22:0x IST,
     `_TEAM_LEAD_RULINGS_14CTER.md`, deleted as the ack with this commit; a
     copy is kept in the lane's gitignored scratch). The lane's answer above
     was ACCEPTED, and:
     1. Phase 10 (`article_drafts`) runs LAST, after 27. A `did_not_close`
        there is evidence for 14d's fix, and a clean close refutes the
        hypothesis. If the cap leaves no room, phase 10 is the one dropped.
     2. Phases 25 to 27 are IN, at the end, before 10. K6 stands: focus
        emulation only, and no step ever takes the OS foreground.
     3. RE-PIN rather than hold the close-out: the close-out gates the census
        re-judge and the admissions lanes. The re-pin moves `branch_head`
        only, certified by lane CI on the close-out head.
     4. An exit 3 ENDS THE SESSION: any anomaly after a press does
        (`did_not_close`, `article_landing_not_new`, and every other exit-3
        kind). Only read-only anomalies continue, and NIT-5's
        `scroll_no_progress` stays the only one.
     5. The order: phases 11 to 20 and 22 to 24, then 25 to 27, then 10.
        Phases 3, 9, 7, 21 and 28 are not called. Loads at most the smaller of
        the account's free count at the GO and the session's 32, at least 20 s
        apart. 0 searches are expected. UNREAD-SKIPPED and unattended stand.
     6. The box is quiesced before the GO, with no lane CPU work in the
        window, and the CPU sampler runs alongside (INSTRUMENTS 125.3).
   - **The git-diff check on this close-out's tree** (VERIFIED,
     `runner_import_census.py`, disposable, in the lane's scratch). It imports
     the pinned runner by file location with no browser, and lists every
     module it loads from the worktree: 109. With the 5 pinned tracked files,
     that is 110 files watched. Against `git diff --name-only acd9df5c HEAD`
     on this commit's tree (36 files changed, all of them master's), the
     watched files that changed: **none**. Its control, a base from before the
     harness's last change, reports the changed modules and exits 1. So the
     re-pin moves `branch_head` alone.

### 14.17 The close-out, and THE HEAD

- **Merged master FIRST:** `live-s13` had no commit after `acd9df5c`, so
  merging master `4c5be651` (census-calls28 on it) was a fast-forward.
  This close-out's edits were held out of the tree by sha256, the tree was
  clean for the merge, and the edits were applied back with `git apply
  --3way`, cleanly. INSTRUMENTS 123 (ci-checks28) stands, and 125 follows
  124.
- **THE HEAD** is the commit that adds this close-out: this record, the
  eight queue cells (14.15), INSTRUMENTS 125, and the derived views
  regenerated on top of `4c5be651`.
- **After it:** the live16 pins are re-pinned, `branch_head` only, and lane
  CI is run on this head and read by sha. The ids are in the READY message.
  The next sitting's GO names this head.

## 15. Live session 14c-ter, the run (2026-11-29, unattended, on a quiet box)

**Run by `live14b`**, on r3 and the live16 pins as re-pinned at 22:26:25
(head `f060d77d`), continuing `live16`. It ran the 14c-ter order of 14.16
item 8, after a machine reboot at 08:56. Nobody was at the window. No pinned
file was edited, and every command ran in this worktree (`cd` into it
first, `git -C` for git), as the GO ordered.

**THE GO** (`_TEAM_LEAD_GO.md`, 09:2x IST, sha256 `34845d7703ff513c`). It
was read whole and copied to the lane's gitignored scratch, and it is deleted
in this sitting's first commit, as it asks.

- The same pins (27 lines, the re-pin's note among them). Loads: at most the
  smaller of the account's free count and the session's 32, at least 20 s
  apart, 3 a call. 0 searches expected.
- The order: phases 11 to 20 and 22 to 24, then 25 to 27, then 10 LAST.
  Phases 3, 9, 7, 21 and 28 are not called.
- AN EXIT 3 ENDS THE SESSION; `scroll_no_progress` is the only phase stop.
  K6 is focus emulation only. Q1's press race is accepted. The CPU sampler
  runs alongside.

**BEFORE CHROME** (09:27 to 09:30 IST, VERIFIED):

- `pwd` and the git toplevel both read this worktree.
- `verify_pins_s14c.py` (09:29:41): ALL-MATCH True, the tree clean, the head
  `f060d77d`. The GO's 27 pin lines equal `pins.json`, and the 13 check-set
  pins re-hash equal on disk.
- `os_check` (09:30:07): 9224 down, 0 clients, no Chrome on the profile, no
  lock, no flag, the boot at 08:56:46. Ports 9223 and 9224: 0 listeners.
- The pinned ledger at 09:30:25: 0 in the trailing 12 h, so 40 free. live16
  held 8 of its 40. So the room was **32 loads**.
- The box: CPU 5 to 18% over 6 samples; 0 test or runner processes; one
  agent session.

**THE START** (0 loads, VERIFIED):

- 09:31:05: the CPU sampler started, bounded at 2,700 s.
- 09:31:09: the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`. Outcome `started`, Chrome 158, `exit_type` Normal
  before and after, the startup setting absent, 0 startup pages. The pid was
  kept.
- 09:31:24: `os_check`. One listener, the dedicated profile's one browser
  (started 09:31:13), 0 clients, no lock.
- 09:32:12: the flag raised. 09:32:19: `tabs_check`, exit 0 (1 page, 0 on
  LinkedIn, 1 blank, the dedicated listener, a new launch). 09:32:40:
  `attach_check --only attach_check`, PASS, `[0, 1, 0]`, 0 loads.

### 15.1 The loads

| load | IST | phase | landing | what it read |
|---|---|---|---|---|
| 9 | 09:32:55 | 11 `invitation_filter` | served exact | the invitation manager; the Focused pill drawn 0 times |
| 10 | 09:33:18 | 12 `permalink_menus` | served exact | the member post; its control menu read and closed |
| 11 | 09:34:08 | 12 | served exact | the Page post; its control menu read and closed |
| 12 | 09:34:51 | 13 `key_skills` | served, same depth, another url | his skills details; read only |
| 13 | 09:35:13 | 14 `connections_pills` | served exact | the two pills pressed and closed |
| 14 | 09:36:17 | 15 `creator_hub` | landed on the hub's performance page | the hub's links; the overflow drawn 0 times |
| 15 | 09:36:46 | 16 `notifications_card` | served exact | the first card's More options read and closed |
| 16 | 09:37:29 | 17 `self_variant` | served, same depth, another url | E18 by structure, E5's member |
| 17 | 09:37:51 | 17 | redirected, path depth 4 to 2: his root | P A25: no dialog |
| 18 | 09:38:18 | 18 `learning_goal` | served, same depth, another url | the Career goal section drawn 0 times |
| 19 | 09:38:49 | 19 `alert_row` | served exact | the row's control pressed; the editor read |
| 20 | 09:39:13 | 19 | a document the close's Escape loaded | counted by hand; then STOP-ALL |

- Every load was recorded in the pinned ledger before it was made, load 20
  as soon as the watch saw it. None drew a wall, a checkpoint or a challenge.
- **No search was made.** live16 still holds 3 of the 5.

### 15.2 What each phase showed

- **Phase 11, `invitation_filter` (rank 26): exit 0.** People gate v2
  withheld the raw (L1 21, N1 65, R1 20, R2 29, R4 8). The first filter
  pill, Focused, was drawn 0 times, so nothing was pressed.
- **Phase 12, `permalink_menus` (rank 95): exit 0, 2 loads.** Both prepared
  posts served exact, the raws withheld. Each post's control menu opened with
  10 entries: Copy link to post, Embed this post, Not interested, Report post
  and Save once each, Hide posts by once, and 4 others. Each closed on the
  first Escape. Nothing in either was pressed.
- **Phase 13, `key_skills` (rank 102): exit 0.** The alias rewrite arrived
  after 256 ms. Skills 1 and Passed LinkedIn Skill Assessment 2 were drawn as
  words, with 3 list items in main. The raw was withheld (5 other members).
- **Phase 14, `connections_pills` (rank 109): exit 0.** The Locations and
  Companies pills were each pressed once. Each added 0 controls and drew no
  sort word, and each closed on the first Escape. Nothing was chosen.
- **Phase 15, `creator_hub` (rank 111): exit 0.** `/dashboard/` landed on
  `creator/grow/performance`. The hub's links: performance (current),
  content and monetization. The overflow control was drawn 0 times, so
  nothing was pressed.
- **Phase 16, `notifications_card` (rank 115): exit 0.** The first card's
  More options opened, with Delete notification and Show less like this drawn
  and NOT pressed, and closed on the first Escape. 9 card links: 9 distinct
  in full, 2 without the query.
- **Phase 17, `self_variant` (rank 117): exit 0, 2 loads.** E18 was proven
  by structure after the alias's wait, and the member is the one E5 proved.
  For P A25, the contact-info overlay's own address REDIRECTED to his root
  (path depth 4 to 2), with no dialog.
- **Phase 18, `learning_goal` (rank 144): exit 2, a skip.** The window gate
  read the tab usable at the first reading. The Career goal section was drawn
  0 times, so its control was not pressed. People gate v2 kept the raw (no
  other member), in gitignored state.
- **Phase 19, `alert_row` (rank 145): exit 4, STOP-ALL
  `press_outcome_unread`, 2 loads.**
  - The window gate read the tab usable at the first reading. The alerts
    manager served exact (load 19), the raw withheld.
  - **The press:** the first row's control, on an allowed label, pressed once
    with no document. It drew the alert editor as a modal: Alert frequency 2,
    Daily 1, Weekly 1, Email and notification 1, Save 2, Next 3, Back 2 and
    Dismiss 1 among its words. Its skeleton was kept (09:39:12). Nothing in
    it was pressed.
  - **The close:** the first Escape (09:39:12) made the page load a document.
    The watch counted it by hand in both ledgers, as load 20 (09:39:13), and
    its health read clean.
  - **Then the STOP** (DERIVED, from `_attended_after`). The close's check,
    `gone()`, evaluates a popup handle (`new_popups`) taken in the document
    BEFORE the press, and that call has no guard. The Escape's document had
    replaced the one the handle belonged to, so the call raised, and the
    phase turned the error into STOP-ALL `press_outcome_unread`. That
    happens every time a close loads a document, not by timing alone. Which
    call raised is not on disk: the phase re-raises past its record (lesson
    26), so only the run log and the skeletons hold the reading.
  - **What was changed on his account: nothing that the runner did**
    (DERIVED). No control inside the editor was pressed: no Save, no option,
    nothing typed; the one key was Escape. Why the Escape loaded a document
    is not known. The row's compare after the close was not reached, so the
    alert is UNVERIFIED by a read. The next sitting's first read of the
    alerts manager can compare the row with this sitting's skeleton from
    before the press.
  - **Not contention** (VERIFIED, the CPU sampler). From 09:39:05 to
    09:39:16 the box read 4 to 37% busy.

### 15.3 The close: no load after the STOP-ALL

- No compare of his root was deferred: `root_signatures.json` is absent.
- 09:39:33: `close_chrome_s14b.py`, with the flag standing: the dedicated
  browser, 1 listener owned by the pid. `Browser.close` was answered in
  0.57 s, and the browser exited 0.88 s later. The path:
  `cdp_browser_close`. Nothing was killed.
- 09:39:47: the flag lowered. 09:39:48: `os_check`: 9224 down, 0 listeners, 0
  clients, no Chrome on the profile, no lock, no flag. Port 9223 had 0
  listeners. `exit_type` Normal.
- 09:40:10: no runner or automation process by command line. The CPU sampler
  was stopped, with 0 of its processes left.
- **The CPU across the sitting** (516 samples, 09:31:06 to 09:39:58): mean
  15.7%, 12 samples above 50%, and 1 at 83%.
- The session folder is preserved as `_state/preserved/live16-ter-2026-11-29`:
  69 files, each identical by sha256. The raws kept are learning_journey's
  (this sitting) and manage_syncing's (14c-bis), each kept by people gate v2
  with no other member drawn. No raw page showing people is kept.

### 15.4 The ledgers

- The session ledger (`live16`): 20 loads, 14c's 3, 14c-bis's 5 and 14c-ter's
  12, and 3 searches, all 14c's.
- The pinned account ledger, read at 09:39:49: 12 in the trailing 12 h, all
  this sitting's, so **28 free**. They leave the window by 21:39:13 IST.

### 15.5 What 14c-ter did not reach

- **Not run because of the STOP-ALL:** phases 20, 22, 23, 24, 25, 26, 27 and
  10, in that order.
- **Not called, by the GO:** phases 3, 9, 7, 21 and 28. Rank 30's capture
  waits for 14d's close fix.

### 15.6 Rows moved: none

Each line was a capture, and a capture moves no row by itself (10.7). The
capture queue's `captured_already` cells for ranks 26, 95, 102, 109, 111,
115, 117, 144 and 145 now name this sitting's skeletons, in the preserved
folder. They were written on the merged master's queue. No skeleton is
exported to tracked fixtures: no order named an export.

### 15.7 What needs the orchestrator

1. **An attended close that loads a document always ends the session**
   (DERIVED). `gone()` evaluates a handle from the document before the press.
   For 14d, red first: after a close loads a document, the check re-takes its
   handles on the new document, or judges the page left open, and still
   compares the region. Rank 145 is the line that met it.
2. **The alert after the sitting:** UNVERIFIED by a read. The next sitting
   reads the alerts manager first and compares the row with
   `jobs_alerts_manager.skeleton.html`.
3. **Drawn 0 times, so not pressed:** rank 26's Focused pill, rank 111's
   overflow and rank 144's Career goal section. Each line needs a re-aim on
   this sitting's skeleton.
4. **Rank 109's pills added 0 controls,** though each open skeleton grew from
   77,011 to 81,489 bytes. The reader's count needs checking against them.
5. **The account:** 28 free now, and 40 after 21:39 IST.
6. **The next sitting:** phases 20, 22 to 24, 25 to 27 and 10, plus rank
   30's capture once 14d's fix lands.
7. **The GO's harvest list is already done on disk** (TRUST DISK). INSTRUMENTS
   125, at `f060d77d` and on master, holds `c2_shapes.py` and
   `c1_differential.py`. `c2_variant.py` stays struck, as ruled at 21:1x on
   11-28: its author declared it disposable. It is re-entered only on a new
   ruling.
8. **Moved, as the GO asks:** `my_procs.ps1` now lives in the main
   checkout's `_state/live-runner/`, identical by sha256, and the copy under
   `lane-scratch/live-s13/` is gone.

## 16. Session 14c-quater, PHASE A (offline): r4, the closure pins and the plan

Everything here is offline. Nothing loaded, 9224 was untouched, and the flag
was never raised. Every command ran in this worktree, as the 14c-ter GO's rules
require.

**THE ORDER** (`_TEAM_LEAD_14C_QUATER.md`, 10:1x IST). It was read whole,
copied to the runner's gitignored notes folder, and deleted as the ack at
10:13:28. 14c-quater runs on the s14c runner with the minimal fixes below; 14d
stays the next design. Its four items:

1. lesson 29's fix, red first;
2. every s14c check set re-certified against master `52aad253`;
3. pins over the runner's import closure, shown failing first;
4. the plan: his alerts manager read FIRST against 14c-ter's skeleton,
   then phases 20, 22 to 24, 25 to 27, then 10, then rank 30.

### 16.1 r4

`runner_s14c.py` is r4, the same bytes as `runner_s14c_r4.py`, sha256
`a58d8189780f6023`. It is built from r3 (`c0d61e0dd07b5ed7`, kept as
`runner_s14c_r3.py`) by `patch_s14c_r4.py` (`be5ed2dbe7a4d180`), 32 anchored
edits, each occurring once. r4 is r3 plus:

- **R4-1, lesson 29's fix.** Each page's document watch now counts its
  main-frame documents.
  - Every close reads that count before it touches a handle taken before
    its press, again after the read, and again when the read raises.
  - A document during a close is STOP-ALL `close_loaded_a_document`, with
    the reading kept on the stop. It still ends the session (ruling 4).
  - This covers the generic close, the self-root press's close and the
    attended close (Escape and Dismiss alike). The All filters panel's own
    close and the newsletter form's are guarded the same way.
  - A document between a press and its close ends the opening
    (`navigated_before_close`), and nothing from before is evaluated on the
    new document.
  - An attended press whose own document came late is the press's load, as
    if it had come during the click: the page is left open.
- **R4-2, the stop record.** Every stop writes `stop_<phase>.json`. It holds
  the kind and where, and, for each exception down the cause chain, its class
  and raising frames (file, function and line only), plus the reading the
  raise site carried. No message, source line or page string is written. The
  two attended phases and the Drafts phase now write their own reading before
  a stop ends the session (lesson 26).
- **R4-3, `alert_state` (item 4a).** It makes ONE load of `/jobs/jam/`, the
  address and capture of 14c-ter's load 19, and reads it only.
  - Its rows are compared, by the skeleton's own tokens, with 14c-ter's
    skeleton from before the press. Per row: hidden or not, the alert's
    title, place and status lines, and its control's label.
  - The count line (new jobs) is not part of an alert's state.
  - A difference is STOP-ALL `alert_state_changed`, with the verdict kept: rows
    changed, the first row changed, or another row changed.
  - A manager with no rows is STOP-ALL `alert_state_unread`.
  - Before any contact, the veto refuses three cases: a baseline that is not
    14c-ter's (sha256 `070a346b`), a hashing key that is not the one it was
    made under (live16's `shape.key`, `77e297c8`), or a baseline with no
    rows. Nothing is pressed.
  - On 14c-ter's real skeleton the reader finds 5 rows, 2 of them hidden.

### 16.2 Red first (VERIFIED, check mode, slice q29 of `gate_checks_s14c.py`)

The slice drives the real code on synthetic pages, as the other slices do. The
gate file is now `340d5b5a4d82831b`; the copy from before the slice is kept as
`gate_checks_s14c_pre_q.py` (`7e15fd0e`).

| check | what it asks | r3 | r4 |
|---|---|---|---|
| Q29a | 14c-ter's live shape: the alert editor's Escape loads a document. STOP-ALL `close_loaded_a_document`, its reading kept | **red** (`press_outcome_unread`, no reading) | pass |
| Q29b | the generic close, a popup whose Escape loads a document | **red** (a raw `Error`) | pass |
| Q29c | a self-root press whose Escape loads a document | **red** (no stop at all) | pass |
| Q29d | a document between the press and its close reads `navigated_before_close` | **red** (`Error`) | pass |
| Q29e | the stop record: classes and frames down the cause chain, the reading, no message | **red** (none) | pass |
| Q29f | an attended press whose own document came late is left open as its load | **red** (`profile_changed`) | pass |
| Q29g | control: an editor that closes in place, closed by Escape, the manager unchanged | pass | pass |
| QA1 | 14c-ter's real skeleton: unchanged; the first row's status; the count line (unchanged); one row fewer; no rows | **red** (no reader) | pass |
| QA2 to QA4 | his alerts read end to end on a synthetic manager: unchanged but for the count line; a changed status is `alert_state_changed`; no rows is `alert_state_unread` | **red** | pass |
| QA5 | a baseline that is not 14c-ter's, or another hashing key, refuses before any load | **red** | pass |

- r3 passes 1 of 12, the control; r4 passes 12 of 12.
- **A mutant of r4 with no document count** passes 10 of 12. It FAILED on
  Q29b and Q29d, the generic close's two paths. Q29a and Q29c still pass
  through the watch's own late count. So both halves of R4-1 are tested.
  The mutant was removed after its run.

### 16.3 Every s14c check set, re-certified on r4 against master `52aad253`

Check mode, each step under the 2-minute bound. The box read 54 to 100% busy
from other work.

| set | r4 |
|---|---|
| the gate, slice main | 31 of 31 (101 s alone; it ran out of time once beside the phase slice, at 29 of 29 passed) |
| the gate, slice phase | 20 of 20 |
| the gate, slices r1 and r2 | 16 of 16, and 16 of 16 |
| the gate, slice c14 | 30 of 30 |
| the gate, slice q29 | 12 of 12 |
| the close set, whole | 31 of 31 (red class 24 of 24, controls 7 of 7, 106 s) |
| the table checks | red class 3 of 3, control 1 of 1, and K9's code 6 of 6 |
| the tabs checks | 18 of 18 |
| the entry refusals | 17 of 20 as named; the other 3 below |

- **The 3 entry refusals that need E5 UNPROVEN** read "the flag is not
  raised" instead. live16 has held E5's proof since 14c's phase 1, and it
  carries over by design.
  - Their own properties hold: no browser contact, and the id file kept.
  - `entry_e5_q.py` (disposable) imports r4 with no browser, makes the self
    block's reader answer "unproven" in its own process only, and asks
    preflight directly. All 3 read "VETOED: E5 has not proven his root". It
    also hashes 6 of live16's files before and after: unchanged.
- live16's file list still equals its preserved 14c-ter copy after every run.

### 16.4 The pins now cover the import closure (VERIFIED, shown failing first)

- `closure_s14c_r4.py` (`6de90a4d`) imports the runner by file location, in a
  child process, with no browser. It keeps every module file it loads from
  this worktree, beside itself and from the installed job-pipeline skill: 115
  (111, 1 and 3). It also pins Python 3.13.14 and Playwright 1.63.0.
- `pins_s14c_r4.py` (`e0e56b9e`) writes 14c's pin keys, the r4 kit by file
  (17), the alerts baseline, the hashing key and the closure.
- `verify_pins_s14c_r4.py` (`079d03bc`) checks them all. It recomputes the
  closure and reads FALSE by name for a module added, gone or changed, or for
  a version moved.
- **Shown failing, on a demo pins file:**
  1. Fresh pins read ALL-MATCH True.
  2. With one comment line appended to an imported module
     (`linkedin_server/paths.py`), it reads `import_closure` FALSE, naming
     the module.
  3. Restored by `git checkout` (sha256 back to `fa410fdd`, 0 tracked
     changes), it reads ALL-MATCH True again.
- Its compare also names a gone module, an added one and a moved version.
- **The gap it closes:** the old verifier hashes 5 tracked files. Of the 12
  imported modules master changed since `f060d77d`, it pins none. So a re-pin
  of `branch_head` alone would have read ALL-MATCH over changed code.

### 16.5 The plan for 14c-quater

| order | phase | rank | most loads | expected |
|---|---|---|---|---|
| 1 | `alert_state` (r4) | 145's alert, item 4a | 1 | 1 |
| 2 | 20 `learning_saved` | 147 | 1 | 1 |
| 3 | 22 `search_history` | 156 | 1 | 1 |
| 4 | 23 `download_data` | 157 | 1 | 1 |
| 5 | 24 `skill_insights`, with the named index | 71 | 1 | 1 |
| 6 to 8 | 25 to 27, the self-root presses (K6) | 64, 67, 68 | 3 each | 1 to 2 each |
| 9 | 10 `article_drafts` | 1 | 3 | 1 to 2 |
| 10 | 9 `contact_info` (K6), rank 30's capture | 30 | 3 | 1 |

- **Loads:** 20 at most, which is live16's room exactly: it holds 20 of its
  40. Between 10 and 13 are expected. The code caps the sitting at the smaller
  of the account's free count and the session's 20. **Searches:** 0.
- **Not called:** phases 3, 7, 11 to 19 (all run), 21 and 28.
- **The stops:** UNREAD-SKIPPED, K6 and the exit rules stand. An exit 3
  ends the session; `scroll_no_progress` is the only phase stop. The first
  phase's two kinds, and `close_loaded_a_document`, are STOP-ALL.
- **For the GO's words, two trade-offs:**
  - Phase 10 may stop if Drafts routes in the page with no document (15.7's
    hypothesis; r4 records the raising frame either way). Rank 30's close
    is r3's: it may false-stop as in 14c-bis (A), or pass (B). Each stop
    forfeits whatever comes after it, so the GO picks which runs last.
  - Q1's press race stays accepted in phases 25 to 27.

### 16.6 READY

**THE HEAD** is the commit that adds this section: the record alone, on top
of master `52aad253`. The runner and its kit are gitignored. After it:

- the live16 pins are rewritten by `pins_s14c_r4.py`, naming this head and the
  closure;
- `verify_pins_s14c_r4.py` reads them;
- lane CI runs on this head, read by sha.

The ids are in the READY message. **HOLD** for the cold review and the GO.

## 17. Live session 14c-quater, the run (2026-11-29, unattended, on a quiet box)

**Run by `live14b`**, on r4 and the live16 pins written at 10:53:03 (head
`d8585bb8`), continuing `live16`. Nobody was at the window. No pinned file
was edited before or during the sitting (G2), and every command ran in this
worktree (`cd` into it first, `git -C` for git), as the GO ordered.

**THE GO** (`_TEAM_LEAD_GO.md`, 11:49 IST, 121 lines, sha256
`7d2799ca2448e3dd`). It was read whole at 11:48:43 and copied to the
runner's gitignored notes folder, and it is deleted in this sitting's first
commit, as it asks. The cold review, review14cq, read GO-ABLE with conditions
G1 to G6, and they bound the run:

- G1: the verifier is `verify_pins_s14c_r4.py`. G2: no re-pin before the
  sitting.
- Loads: at most the smaller of the account's free count at the GO and
  live16's 20, at least 20 s apart, 3 a call. Searches: 0.
- G3, the order, one runner call per phase: `alert_state` first, then phases
  20, 22, 23, 24 (with the named index), 25, 26 and 27, then rank 30's
  `contact_info`, and phase 10 LAST. No code enforces it; the run log (17.1)
  is its evidence.
- G4: `alert_state` must exit 0. G5: `tabs_check` after the flag is a STOP
  gate. G6: a root compare still deferred keeps 2 loads for `root_settle`.
- Exit 0 or 2 goes on; exit 1, 3 or 4 ends the session. Any anomaly after a
  press ends it. UNREAD-SKIPPED and K6 stand.
- F6: a stop record is local evidence, cited by path and sha256. F7: an
  alert pass is worded "unchanged in the compared classes".

**BEFORE CHROME** (11:47 to 11:50 IST, VERIFIED):

- 11:47:30 and 11:47:52: one other lane's test run (another project's, 6
  workers, under its own 115 s timeout, started 11:47:01) was on the box.
- 11:48:19: 0 test processes; CPU 13, 26 and 12%; no live flag; the head
  `d8585bb8` with 0 tracked changes; `verify_pins_s14c_r4.py` ALL-MATCH
  True, 115 closure modules.
- 11:49:23: `verify_pins_s14c_r4.py` again, ALL-MATCH True. 11:49:36:
  `os_check`, all down.
- The pinned ledger: 12 in the trailing 12 h, all 14c-ter's, so 28 free.
  live16 held 20 of its 40. So the room was **20 loads**.

**THE START** (0 loads, VERIFIED):

- 11:50:02: the CPU sampler started, bounded at 2,700 s.
- 11:50:12: the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`, exit 0. 11:50:26: `os_check`, exit 0.
- 11:50:27: the flag raised. 11:50:29: `tabs_check`, exit 0 (1 page, 0 on
  LinkedIn, 1 blank, the dedicated listener). 11:50:33: `attach_check
  --only attach_check`, PASS, `[0, 1, 0]`, 0 loads.

### 17.1 The run log, every call (G3's evidence)

The runner's folder keeps `run_log_14cq.txt`, written as each call ended.

| start | end | call | exit |
|---|---|---|---|
| 11:49:23 | 11:49:30 | `verify_pins_s14c_r4.py` | 0 |
| 11:49:36 | 11:49:40 | `os_check` | 0 |
| 11:50:12 | 11:50:16 | `start_chrome.ps1 -RefuseSessionRestore` | 0 |
| 11:50:26 | 11:50:27 | `os_check` | 0 |
| 11:50:27 | 11:50:29 | `flag_on` | 0 |
| 11:50:29 | 11:50:32 | `tabs_check` | 0 |
| 11:50:33 | 11:50:37 | `attach_check --only attach_check` | 0 |
| 11:50:47 | 11:51:06 | `alert_state` | 0 |
| 11:51:15 | 11:51:29 | 20 `learning_saved` | 0 |
| 11:51:37 | 11:51:51 | 22 `search_history` | 0 |
| 11:51:59 | 11:52:13 | 23 `download_data` | 0 |
| 11:52:22 | 11:52:46 | 24 `skill_insights`, with the named index | 0 |
| 11:52:57 | 11:53:31 | 25 `self_press_summary` | 0 |
| 11:53:42 | 11:54:16 | 26 `self_press_secondary_language` | 0 |
| 11:54:26 | 11:55:02 | 27 `self_press_services` | 0 |
| 11:55:12 | 11:56:09 | 9 `contact_info` (rank 30) | **4** |
| 11:56:22 | 11:56:27 | `close_chrome_s14b.py` | 0 |
| 11:56:27 | 11:56:29 | `flag_off` | 0 |
| 11:56:37 | 11:56:39 | `os_check` | 0 |

The calls ran in the ruled order. After the exit 4 no phase was called, so
phase 10 was not.

### 17.2 The loads

| load | IST | phase | landing | what it read |
|---|---|---|---|---|
| 21 | 11:51:01 | `alert_state` | served exact | his alerts manager: 5 rows, unchanged in the compared classes |
| 22 | 11:51:25 | 20 `learning_saved` | served, same depth, another url | the saved list, read only |
| 23 | 11:51:47 | 22 `search_history` | served, same depth, another url | Clear search history drawn, not pressed |
| 24 | 11:52:09 | 23 `download_data` | served, same depth, another url | 7 controls; Request archive drawn, not pressed |
| 25 | 11:52:37 | 24 `skill_insights` | served exact | no closed word drawn |
| 26 | 11:53:03 | 25 `self_press_summary` | his root, same depth | rank 64's press: opened, closed on the first Escape |
| 27 | 11:53:50 | 26 `self_press_secondary_language` | his root, same depth | rank 67's press: the same |
| 28 | 11:54:35 | 27 `self_press_services` | his root, same depth | rank 68's press: the same |
| 29 | 11:55:20 | 9 `contact_info` | his root, same depth | the overlay and the form opened; then STOP-ALL |

- Every load was recorded in the pinned ledger before it was made, 21.9 to
  46.5 s apart. None drew a wall, a checkpoint or a challenge.
- **No search was made.** live16 still holds 3 of the 5.

### 17.3 What each phase showed

- **`alert_state` (item 4a, rank 145's alert): exit 0.**
  - The manager served exact (load 21). People gate v2 withheld the raw
    (N1 2, R2 1).
  - Its rows were read by the skeleton's own tokens against 14c-ter's
    skeleton from before its press: **unchanged in the compared classes**,
    5 rows then and now.
  - The classes, per row: hidden or not, the title, place and status lines,
    and the control's label. The reader ignores the count line, the title
    link's address, the control's id and new text outside those classes
    (F7).
  - So the alert that 14c-ter's close left UNVERIFIED (15.7 item 2) reads
    unchanged in those classes. Nothing was pressed.
- **Phase 20, `learning_saved` (rank 147): exit 0.** Course 20, Add to
  collection 15 and My Library 3 were drawn as words, with 0 controls. The
  links' paths: 48 to `/learning/`, 6 to the library, 2 to in-progress, 1 to
  saved and 1 to collections. People gate v2 judged keep-raw; the raw was not
  asked for. Nothing was pressed.
- **Phase 22, `search_history` (rank 156): exit 0.** Clear search history
  was drawn 3 times and NOT pressed, with Back 3 and 0 controls. The raw was
  kept (people gate v2 keep-raw, 0 other members), in gitignored state.
- **Phase 23, `download_data` (rank 157): exit 0.** 7 controls. Request
  archive was drawn 3 times and NOT pressed. Articles, Invitations, Profile,
  Recommendations and Registration were drawn 2 times each, Learn more once
  and Back 3 times. The raw was kept, as above.
- **Phase 24, `skill_insights` (rank 71), with the named index: exit 0.**
  The self alias's rewrite did not come within its bound (5,006 ms). The page
  served exact and drew no closed word. The raw was kept, as above. Nothing
  was pressed.
- **Phases 25 to 27, the self-root presses (ranks 64, 67 and 68): exit 0
  each.**
  - The window gate read the tab usable at the first reading each time, over
    CDP. No OS foreground was taken (K6).
  - His root came through the shipped loader, and the member is the one E5
    proved. The raws were withheld (L1 10, N1 41, R1 10, R2 10, R4 2).
  - Each press was matched by the one matcher, landed on its target, and was
    made once with no document. Each drew a modal:
    - rank 64's: 5 buttons, 5 checkboxes (0 checked), 5 inputs and an
      editor;
    - rank 67's: 3 buttons and 2 links;
    - rank 68's: 1 button and 1 link.
  - Nothing inside any of them was pressed, and each closed on the first
    Escape. His root's compare after each read no change.
- **Rank 30, `contact_info` (phase 9): exit 4, STOP-ALL `editor_not_closed`
  at `contact_form`, 1 load.**
  - His root served (load 29). The raw was withheld (L1 10, N1 41, R1 10, R2
    9, R4 1). The window gate read the tab usable at the first reading.
  - **The presses.** The overlay's control was pressed first, then the
    form's inside it. Each was matched, on target, and made once with no
    document.
    - The overlay drew a modal with 1 button and 3 links, and the address
      moved to the overlay's.
    - The form drew a modal with 6 buttons, 1 input, an editor and 3
      selects. Nothing in the form was pressed, and nothing was typed.
  - **The close** (DERIVED, from `close_opened` and the skeletons).
    - The form's close judges it gone when two things hold: no more visible
      modals than before the form's press (1), and the overlay's address
      again.
    - The skeleton kept at the stop has the size of his root's first
      skeleton in this call (325,898 bytes each). It equals that skeleton in
      5,870 of its 5,871 lines.
    - The one line is a page container's inline style: 56 characters
      before, 57 after.
    - So both the form and the overlay had closed, and the page was back at
      his root. The judge wanted the overlay's address and read "not closed".
      This is 14c-bis's stop again (14.10, lesson 28).
  - **Which close steps ran is not on disk:** the stop carries no reading
    (the review's NIT).
    - By the code, three Escapes were sent.
    - The Dismiss step looks in the last visible modal, and his root showed
      none before the first press. So no Dismiss could be found (DERIVED, not
      VERIFIED).
    - No further document was counted.
  - **The stop record** (R4-2): `_state/live16/stop_contact_info.json`, 836
    bytes, sha256 `48307a3beabdc586`.
    - It is local evidence only (F6).
    - It holds no root path, because its reading is empty.
    - It names the kind and where, and one link of class and frames, ending
      in `close_opened`.
  - **What was changed on his account: nothing that the runner did**
    (DERIVED). The two presses open an overlay and an editor. The only keys
    were Escape, and nothing in the form was pressed or typed. His root's
    compare after the closes was not reached, but the skeleton at the stop is
    his root's first, but for that one style line.
  - **Not contention** (VERIFIED, the CPU sampler). During the call: 57
    samples, mean 20.1%, at most 53%. The same stop came back on a quiet box
    with the same skeleton relation. So hypothesis A of 14.16, the structural
    one, holds (DERIVED), and B, contention, does not explain this stop.

### 17.4 The close: no load after the STOP-ALL

- No compare of his root was deferred: `root_signatures.json` is absent. So
  G6 asked for no `root_settle`, and its room check before phase 10 did not
  arise.
- 11:56:22: `close_chrome_s14b.py`, with the flag standing: the dedicated
  browser, 1 listener owned by the pid. `Browser.close` was answered in
  0.02 s, and the browser exited 2.12 s later. The path:
  `cdp_browser_close`. Nothing was killed.
- 11:56:27: the flag lowered. 11:56:37: `os_check`: all down, `exit_type`
  Normal.
- 11:57:49: no live flag, 0 listeners on 9223 and 9224, no Chrome on the
  profile, and 0 runner or sampler processes.
- **The CPU across the sitting** (395 samples, 11:50:04 to 11:56:48): mean
  19.3%, 12 samples above 50%, and 1 at 98%, during Chrome's start.
- The session folder is preserved as
  `_state/preserved/live16-quater-2026-11-29`: 96 files and the attach
  folder, each file identical by sha256.
- The raws kept are this sitting's search_history, download_data and
  skill_insights, with 14c-ter's learning_journey and 14c-bis's
  manage_syncing. Each was kept by people gate v2 with no other member
  drawn. No raw page showing people is kept.

### 17.5 The ledgers

- The session ledger (`live16`): 29 loads (14c's 3, 14c-bis's 5, 14c-ter's 12
  and 14c-quater's 9) and 3 searches, all 14c's. 11 loads remain.
- The pinned account ledger, read at the last call's end (11:56:08): 21 in
  the trailing 12 h, so **19 free**. 14c-ter's 12 leave the window by 21:39:13
  IST. This sitting's 9 leave between 23:51:01 and 23:55:20.

### 17.6 What 14c-quater did not reach

- **Not run because of the STOP-ALL:** phase 10, `article_drafts`. It was
  ruled last for exactly this case (16.5's trade-off).
- **Not called, by the GO:** phases 3, 7, 11 to 19, 21 and 28.

### 17.7 Rows moved: none

- Each line was a capture, and a capture moves no row by itself (10.7).
- The capture queue's `captured_already` cells for ranks 145, 147, 156, 157,
  71, 64, 67, 68 and 30 name this sitting's skeletons, in the preserved
  folder. They are written in the close-out's second commit (17.10).
- No skeleton is exported to tracked fixtures: no order named an export.

### 17.8 The close-out's harvest: QR1 into slice q29 (VERIFIED, check mode)

review14cq's QR1 is now check Q29h of slice q29 in `gate_checks_s14c.py`.

- **The case:** `close_all` on a flipped trigger (`aria-expanded`) whose
  Escape reloads the page. That is the shape of phase 10's Manage menu.
- **Why it is needed:** the trigger's stale `get_attribute` error is
  swallowed. So only the document checks before and after the read can name
  the new document. Q29b's popup handle raises, so it reaches only the check
  after a raise.

| runner | Q29h | the slice |
|---|---|---|
| r3 | **red**: `escape_1`, closed over a reloaded page | 1 of 13, the control |
| M2: r4 without the checks before and after the read | **red**: `escape_1` | 12 of 13 |
| r4 | pass: STOP-ALL `close_loaded_a_document` | 13 of 13 |

- M2 was re-made from r4's pinned bytes by the review's own edit. Its sha256
  equals the review's (`87a6e6282aa1e6cd`). It was removed after its run.
- The gate file is now `36a30f05598ee3c1`. The pinned bytes are kept beside
  it as `gate_checks_s14c_pre_qr1.py` (`340d5b5a`). So the live16 pins no
  longer match this one kit file, by design. The next sitting's re-pin takes
  it.
- On r4, Q29h's stop carries no close step, where r3 recorded the Escape.
  That is the review's NIT (17.9, item 7).
- INSTRUMENTS 131 enters slice q29 and the closure pins' verifier, both shown
  failing, with what held live here. Lane build31 already holds 130 on its
  branch, so this section takes the next number. At integration, the tracked
  resolver writes the two in number order.

### 17.9 What needs the orchestrator, for r5 or 14d

1. **Rank 30's nested close** (lessons 28 and 31). Red first: the inner
   close also accepts the outer one closing with it, read as his root's first
   state with no modal. That compare must mask what the page changes by
   itself. Here that was one inline style, so a byte-for-byte rule would
   have read "not closed" again.
2. **F1:** the closure misses three modules imported at run time:
   `tests/repo_paths.py`, which the keyword veto loads, and
   `tests/test_fixtures_hold_only_synthetic_people.py` and
   `tests/test_a_person_name_is_never_a_literal.py`, which people gate v2's
   slot reader loads. Add them at the next re-pin.
3. **F3:** a self-root close whose Dismiss loads a document during its own
   click reads `press_outcome_unread`, not `close_loaded_a_document`. It
   fails safe: STOP-ALL either way.
4. **F4:** a self-root press whose own document comes late reads
   `editor_not_closed`. Q29f's rule covers the attended press only. It fails
   safe, as a false stop that forfeits what comes after it.
5. **F5:** three exit-4 STOP-ALLs write no stop record:
   `ledger_count_failed`, preflight's "the flag is not this lane's", and
   preflight's OS STOP-ALL. The run log carries each one's reason.
6. **F6:** a self-root reading carries his root's path (`before.path`), so a
   `close_loaded_a_document` stop in phases 25 to 27 or rank 30 would write it
   into the stop record. Shape it there. This sitting's stop record carries
   none, because its reading is empty.
7. **NIT:** a close that stops records no close step (Q29h on r4). Record
   the step before its check can raise (lesson 9).
8. **The pins:** `gate_checks_s14c.py` moved with the harvest (17.8). The
   next sitting's re-pin takes it, with F1's three modules.
9. **The account:** 19 free now, 31 after 21:39:13 IST, and 40 after
   23:55:20.
10. **The next sitting:** phase 10, then rank 30 once 14d's close fix lands.
    live16 has 11 loads of room.

### 17.10 The close-out, and THE HEAD

- **Master:** `52aad253`, already this branch's base, so there is nothing
  to merge. It is read again before the push.
- **The first commit** is this record, with the GO note deleted.
- **THE HEAD** is the commit after it: the nine queue cells (17.7) and
  INSTRUMENTS 131. The derived views were regenerated on it and came out
  unchanged, and `census_completion --check` holds every pin. Lane CI runs
  on it and is read by sha, the full matrix too.
- **No re-pin** was ordered, so none was made (17.8).

## 18. Session 15, PHASE A (offline): r5, the re-pin and the plan

Everything here is offline. Nothing loaded, 9224 was untouched, and the flag
was never raised. Every command ran in this worktree, as the GO rules
require.

**THE ORDERS**, each read whole, copied to the runner's gitignored notes
folder, and deleted as the ack:

- `_TEAM_LEAD_SESSION15.md` (12:4x, deleted 12:47:47). Items A (r5) and B
  (the plan). The re-pin comes once, at the end of the prep. The sitting
  runs in a fresh `live17` with its own 40 loads.
- `_TEAM_LEAD_SESSION15_TONIGHT.md` (12:48, deleted 13:26:12). The sitting
  runs tonight, as soon as the cold review is done. The budget at GO is the
  smaller of the account's free count and 40. With 19 free, the most
  valuable items run first, and an item that does not fit drops from the
  END of the order.
- `_TEAM_LEAD_NO_AI_TONIGHT.md` (13:15, deleted 13:26:12). The AI
  generations are out of session 15, and the `generation_of` passthrough is
  not built (review31's F4: a generation load through the tracked harness is
  made but never reaches the ledger).
- `_TEAM_LEAD_FRICTION_R4.md` (14:06, deleted 14:08:29). The friction
  instruments of the load-limit deep dive (its R4 and R5) join item A (R5-10
  below).

### 18.1 r5

`runner_s14c.py` is r5, the same bytes as `runner_s14c_r5.py`, sha256
`5b932fd745866e3b`. It is built from r4 (`a58d8189780f6023`, kept as
`runner_s14c_r4.py`) by `patch_s14c_r5.py` (`a1fcef50506a96d8`): 37
anchored edits, each occurring once. r5 is r4 plus:

- **R5-1, rank 30's nested close** (lessons 28 and 31). The form's close
  also accepts the overlay closing WITH it. Three things must hold:
  - no more visible modals than before the overlay's press;
  - the overlay's before-path (his root) again;
  - the page equal to his root's first skeleton in the call, under the
    narrow mask (R5-2).

  Then the form reads `escape_1_with_outer` and the overlay `with_the_form`.
  Back at his root with the masked skeleton differing is STOP-ALL
  `nested_close_root_differs`, its steps kept.
- **R5-2, the NARROW mask** (lesson 31). Only attribute VALUES are masked,
  and only of a closed volatile kind: `id`, `data-testid`, inline `style`,
  and the id-reference attributes the skeleton writer already shapes as ids
  (`for`, `aria-labelledby`, `aria-describedby`, `aria-controls`,
  `aria-owns`, `headers`, `form`, `list`). A text node, a tag and every other
  attribute are compared as they are.
- **R5-3, F5.** Every exit-4 stop writes its stop record:
  - preflight's "the flag is not this lane's";
  - preflight's OS STOP-ALL;
  - `ledger_count_failed` at the call's end, beside a stop already
    recorded as `also`.
- **R5-4, F6.** A stop record's reading is shaped: every `/in/<member>`
  segment in it becomes `/in/<member>`, at any depth.
- **R5-5, the review's NIT.** A close records its step BEFORE the check that
  can raise. `close_opened` now records every step, and its stops carry
  them, never a path.
- **R5-6, F3.** A close press whose own click loads a document is STOP-ALL
  `close_loaded_a_document`, not `press_outcome_unread`. This covers
  `close_all`'s presses, the self-root Dismiss and the attended Dismiss.
- **R5-7, F4.** A self-root press whose OWN document comes late is the
  press's load, as Q29f made it for the attended press: the page is left
  open and his root's compare deferred. That holds whether the document is
  seen at the press's reconcile or meets the reads mid-way; in the second
  case the landing is judged again on it, once.
- **R5-8, the skill_insights diagnosis** (18.4). Every capture records
  `error_state`, how often LinkedIn's "Something went wrong" is drawn.
- **R5-10, the friction instruments** (the deep dive's R4 and R5; the lead's
  14:1x note). Each applies to EVERY document load the meter counts, the
  runner's own and a shipped tool's alike:
  - **Six limit texts are STOP-ALL `friction_banner`**, beside the harness's
    4 sign-in URL markers and 8 challenge phrases: "profile views are
    capped", "unusually large number", "excessively high number", "software
    that automates activity", "agree to comply" and "commercial use limit".
  - **The HTTP status** of each main-frame document response is recorded
    on the load's own ledger line. A 429 or a 999 is STOP-ALL
    `http_status_limit`.
  - **A health reading** follows the load: the markers, the 8 phrases and
    the six texts. The line records `clean`, the stop's kind, or `unread`
    when the page is between documents twice.
  - **A stop met inside a shipped tool** still ends the call. The tools turn
    every exception into an envelope, so the meter keeps the stop and the
    runner raises it again once the tool returns.
  - **The tallies**, for the sitting, are kept in its state and printed at
    each call's end: /in/ loads (own and other), /search/ pages, other
    loads, presses, and the presses that loaded a document. Each ledger line
    carries its load's class.
  - **R5's sub-caps, refused before the load:**
    - at most 20 loads in any 10 minutes, checked by the meter and by
      preflight;
    - /in/ at most 40 per rolling 24 h across every session folder's
      ledger, of which at most 20 other members. A row from before r5 has no
      own-or-other word, so it counts as other.
    - /search/ keeps its 5 per sitting.
  - No jitter, no fingerprint masking, no in-page tricks, no proxies (R6).
- **R5-9, session 15.** r5 is session 17 in `live17`, and refuses any other
  folder. Its new lines, each a read with nothing pressed:

| phase | line | most loads | searches |
|---|---|---|---|
| `self_prove` | E5 for live17 (rank 30's self block) | 2 | 0 |
| `my_profile_experience` | P D4: `linkedin_my_profile(details="experience")`, its first fire after build30's rewrite wait | 2 | 0 |
| `my_profile_education` | P D10: the same, `details="education"`, also its first reading | 2 | 0 |
| `search_companies` | N 104: `linkedin_search_companies`, its first fire | 1 | 1 |
| `groups_root` | C-GROUPS-ROOT-1 (N 162): the admitted `/groups/` root, the skeleton only | 1 | 0 |
| `skills_search` | C-SKILLS-PAGE-1 (N 49): one companies search for the plan's generic skill keyword, read by closed words, the skeleton only | 1 | 1 |
| `followers_list` | N 44: lane B1's spec unchanged, his feed, `linkedin_my_followers_list`, his feed (the invitation badge around the list's first load) | 3 | 0 |
| `followed_events` | N 181 (J 165's first fire): `linkedin_followed_companies`, then the first numeric Page of its first render, through that ONE Page's Events tab | 2 | 0 |
| `org_connections` | N 33: on the same Page, its root's at-organisation line, then its People tab's degree rows; the bank condition (the `1st` row equals n + 1) recorded | 2 | 0 |

- Each tool fire's record keeps closed facts only: flags, closed words, list
  lengths and the integers its bar needs. The rest of the envelope is its
  keyed shape. No name, title or link is kept.
- The Page for N 181 and N 33 is kept in gitignored state between the two
  calls, and never printed.
- **The generic skill keyword** is "Project management". The queue line asks
  for the Help Center article's own example. One search found no skills-Page
  article with an example, so the plan fixes this word instead. The keyword
  veto clears it before any contact, as it clears every keyword. The GO may
  name another.

### 18.2 Red first (VERIFIED, check mode, slice r5 of `gate_checks_s14c.py`)

The gate file is now `1cadb1b10522f3c2`. Its bytes before the slice are kept
as `gate_checks_s14c_pre_r5.py` (`36a30f05`). The slice drives the real
code, on synthetic pages and on the kept 14c-quater pair. The gate now also
answers a document with a status of the check's choosing, and points r5's
24-hour ledger reader at a folder of its own.

| check | what it asks | r4 | r5 |
|---|---|---|---|
| R5a | 14c-quater's stop pair: 1 line differs byte for byte, 0 under the mask | **red** | pass |
| R5b | a real change is still caught: a text node, an added element, a class, a label (1, 5163, 1 and 1 lines) | **red** | pass |
| R5b2 | the mask covers its kinds only: a planted style, id, id reference or test hook reads 0 | **red** | pass |
| R5b3 | two separate loads of his root still differ under the mask (776 lines) | **red** | pass |
| R5b4 | only a tag's line is masked, never a text node's | **red** | pass |
| R5c | rank 30's live shape, one Escape closing form and overlay, one inline style changed: `escape_1_with_outer`, `with_the_form`, his root unchanged | **red** (`editor_not_closed`) | pass |
| R5d | the same with a text node of his root changing: STOP-ALL `nested_close_root_differs` | **red** | pass |
| R5e | control: each Escape closes one, the form then the overlay | pass | pass |
| R5f | the NIT: Q29h's stop carries its Escape step | **red** (no step) | pass |
| R5g | F3: a self-root Dismiss that loads a document is `close_loaded_a_document` | **red** (`press_outcome_unread`) | pass |
| R5h | F4: a self-root press whose own document comes 2.5 s late: left open, compare deferred | **red** (`editor_not_closed`) | pass |
| R5i | F6: no member segment in a stop record's reading | **red** | pass |
| R5j to R5m | F5: flag, OS and ledger stops write their records; a second stop sits beside the first | **red** (no record) | pass |
| R5n | session 17 in live17; any other folder refused | **red** | pass |
| R5o | a capture counts LinkedIn's error state | **red** | pass |
| R5p to R5x | the nine new lines, on stubbed tools that load through the runner's meters: loads and searches metered, bars computed, no name kept, N 44's STOP-ALL off its list, N 33's bank condition met and not met | **red** (no such phases) | pass |
| R5y | every address tonight's lines load is a read address (12), so the meter counts each | **red** | pass |
| R5z1 | each of the six limit texts on a landing is STOP-ALL `friction_banner` | **red** | pass |
| R5z2 | a 429 and a 999 are STOP-ALL `http_status_limit`, each on its ledger line; a 200 is recorded, health `clean` | **red** | pass |
| R5z3 | a challenge met inside a shipped tool's load, which the tool makes an envelope, still ends the call | **red** | pass |
| R5z4 | the tallies (/in/ own and other, /search/, other, presses) and each line's class | **red** | pass |
| R5z5 | 20 loads in 10 minutes: the 21st refused before it is made, and preflight refuses a call | **red** | pass |
| R5z6 | /in/ at most 40 in 24 h across the session folders, at most 20 other members; a row from before r5 counts as other | **red** | pass |

- r4 passes 1 of 34, the control. r5 passes 34 of 34.
- **R5h under load.** Slice r5 ran four times at once on r5 (before R5-10): 28
  of 28 each time. In 2 of the 4 runs the late document met the reads mid-way and was
  judged again on it (`first_read_error` recorded). One earlier run, beside
  three other slices and before that rule, read `press_outcome_unread`.
- **R5y and review31's F4.** The meter lets an address that is not a read
  address through to the browser unmetered, because the browser refuses one.
  A generation's write door is the case review31 found. None of tonight's
  lines reaches that branch: all 12 addresses they load are read addresses.

### 18.3 Every s14c check set, re-certified on r5 against master `51496152`

Master moved during the prep: build31 landed on the local master
(`51496152`, review31 LANDABLE). `live-s13` was fast-forwarded to it, with no
commit of its own in between, and every set was run again on that tree.
Check mode, each set's own harness. The table is the final pass, on r5's
final bytes (`5b932fd7`) and the gate's (`1cadb1b1`), 14:16 to 14:24.

| set | r5 on `51496152` |
|---|---|
| the gate, slice main | 31 of 31 (90 s, beside two other slices) |
| the gate, slices phase, r1, r2 | 20 of 20; 16 of 16; 16 of 16 (r2 the slowest, 106 s) |
| the gate, slices c14, q29, r5 | 30 of 30; 13 of 13; 34 of 34 |
| the close set, whole | 31 of 31 (red class 24 of 24, controls 7 of 7) |
| K5 to K7 | 5 of 5 |
| the table checks | red class 3 of 3, control 1 of 1, and K9's code 6 of 6 |
| the tabs checks | 18 of 18 |
| the entry refusals | **20 of 20**, in live17 |

- **K2g under contention.** On an earlier pass, the close set run beside three
  other sets read 23 of 24: K2g failed. K2g is the real-time case, a dialog closing 6 s
  after its Dismiss. At that moment (14:01:04) another project's review
  probes held the box at 100%. Alone at 11 to 19%, it passed.
- **The entry refusals read 20 of 20 now.** In a fresh `live17` there is no
  E5 proof, so the three refusals that need it unproven read as named (16.3
  read 17 of 20 in live16).
- **The named differences**, each for live17:
  - the gate's F2 expects session 17 for r5;
  - the gate's three `main_async` calls name live17 for r5 only (the
    gate's environment stays live16, where the alerts key slice q29 reads
    lives);
  - the close, table and tabs sets and the entry refusals pick live17 when
    the runner is r5.

  Their bytes before are kept, each as `*_pre_r5.py`.
- No check left a `live17` folder behind.

### 18.4 skill_insights' rewrite, diagnosed from the raw kept (DERIVED; counts only)

14c-quater's rank 71 load read "the self alias waited on: not_within_bound
after 5006 ms".

- **The address never changed.** It served exact, at path depth 4 asked and
  landed, so the page stayed on the alias.
- **The page was LinkedIn's error state.** Its raw (28,603 bytes, kept
  gitignored) draws:
  - no main region;
  - an empty title;
  - "Something went wrong" twice;
  - 13 word tokens in all.

So the rewrite did not come late: the app drew its error page and never
routed. A longer bound would have waited on nothing, so the bound is
unchanged. r5 counts the error state on every capture. Rank 71 is not in
session 15's plan. Its address waits for a re-aim on E5's own reading.

### 18.5 The import closure, F1 closed (VERIFIED, shown failing)

- `closure_s14c_r5.py` (`58d54966`) imports the runner by file location, in a
  child with live17's environment. Then it makes the three calls the live path
  makes in every phase: the keyword veto, people gate v2's judge on a
  synthetic page, and `provenance()`. They read the identity key and write
  nothing. It refuses a closure that lacks any of F1's three modules.
- On master `51496152`, r5's closure holds **121 modules** (117, 1 and 3),
  with Python 3.13.14 and Playwright 1.63.0. r4's method finds 118: the three
  run-time modules are missing.
- `pins_s14c_r5.py` (`1c1d47f3`) writes the pins into `live17`:
  - the runner and the tracked files it rests on;
  - the r5 kit by file (18 files);
  - the closure.

  Not pinned, because session 15 does not use them: an items file, 14c-ter's
  alerts baseline and live16's hashing key. In live17, `alert_state`'s own
  veto refuses before any contact.
- `verify_pins_s14c_r5.py` (`564b9951`) checks every one of those pins.
- **Shown failing, on a demo pins file** (13:29, the tree at `c58ef2d9`):
  1. fresh pins read ALL-MATCH True (118 modules then);
  2. one comment line appended to `tests/repo_paths.py`, one of F1's three,
     reads `module changed: wt:tests/repo_paths.py`, ALL-MATCH False;
  3. restored by `git checkout` (sha256 back to `582aa84d`, 0 tracked
     changes), it reads ALL-MATCH True again.

  The demo is run again at the re-pin, on the final tree.

### 18.6 The plan for session 15

**The budget:** at most the smaller of the account's free count at GO and
40. The account has 19 free now, 31 after 21:39:13 and 40 after 23:55:20. At
least 20 s between loads, 3 a call. **Searches: 2**, of D1's 5.

| order | phase | line | most loads | expected | searches |
|---|---|---|---|---|---|
| 1 | `my_profile_experience` | P D4 | 2 | 2 | 0 |
| 2 | `my_profile_education` | P D10 | 2 | 2 | 0 |
| 3 | `search_companies` | N 104 | 1 | 1 | 1 |
| 4 | `followed_events` | N 181 | 2 | 2 | 0 |
| 5 | `org_connections` | N 33 | 2 | 2 | 0 |
| 6 | `groups_root` | C-GROUPS-ROOT-1 | 1 | 1 | 0 |
| 7 | `skills_search` | C-SKILLS-PAGE-1 | 1 | 1 | 1 |
| 8 | `followers_list` | N 44 | 3 | 3 | 0 |
| 9 | `self_prove` | E5, rank 30's self block | 2 | 1 | 0 |
| 10 | `contact_info` | rank 30 (K6), r5's nested close | 3 | 1 | 0 |
| 11 | `article_drafts` | phase 10, rank 1 | 3 | 1 to 2 | 0 |

- **The order.** Reads come first. There are no reversible writes tonight,
  and no AI generations (the lead's 13:1x note). Then rank 30, then phase 10
  LAST.
  - Among the reads, those with no stop of their own come first.
  - `followers_list` comes last among them: its spec makes a landing off
    its list STOP-ALL.
  - `self_prove` sits with rank 30, the only line that needs it.
- **R5's sub-caps do not bind tonight** (DERIVED from the ledgers at
  14:2x).
  - The sitting's loads are at most 19, so no 10 minutes can hold 21.
  - The session folders hold 12 /in/ loads in the 24 h up to 17:00, and
    tonight adds at most 7, all his own.
- **What 19 holds.** The expected loads come to 17 or 18, all within 19
  (the account keeps no reserve). Each call's preflight asks room for its
  MOST loads, so phase 10 needs 3 left when it starts. If a line spends
  more than expected, the order loses its tail first: phase 10, then rank
  30.
- **The stops.** UNREAD-SKIPPED, K6 and the exit rules stand:
  - exit 0 or 2 goes on to the next call;
  - exit 1, 3 or 4 ends the session, then the close;
  - any anomaly after a press ends it;
  - `nested_close_root_differs` and `followers_list_off_the_list` are
    STOP-ALL.
- **Around the phases**, as 14c-quater's ran:
  - before: `verify_pins_s14c_r5.py`, `os_check`, `start_chrome.ps1
    -RefuseSessionRestore`, `os_check`, `flag_on`, `tabs_check` (exit 4 is
    a STOP) and `attach_check --only attach_check`;
  - after: `close_chrome_s14b.py`, `flag_off`, `os_check`.
  - In a fresh live17, the runner's own tabs gate fires before load 1 too.
- **A root compare deferred** (a press that loads a document) follows
  14c-quater's G6:
  - phase 10 is skipped when the room left is under 5;
  - at the end, `root_settle` runs when 2 fit;
  - else `flag_off --accept-pending-compare`, recorded as PENDING.
- **Not in the plan:**
  - `admit-resume-builder` (not admitted on master);
  - the AI generations (the lead's 13:1x note);
  - `alert_state` (its veto refuses in live17);
  - every line run before.

### 18.7 READY, and THE HEAD

**THE HEAD** is the commit that adds this section, on top of master
`51496152`. It holds the record and the blocker map regenerated by its
script. This section made the record one more candidate source for 68
lines, so each of their `reason_doc` candidate counts rises by one (95 to
96, 54 to 55, and so on). On all 68, the rank-1 document and its score are
unchanged, and no other column moved. The derived views reach a fixed point,
and `census_completion --check` holds every pin. The runner and its kit are
gitignored. After it:

- the demo of 18.5 runs again on this tree;
- `pins_s14c_r5.py` writes `live17/pins.json`, naming this head and the
  closure;
- `verify_pins_s14c_r5.py` reads them;
- lane CI runs on this head, read by sha, the full matrix too.

The ids are in the READY message. **HOLD** for the cold review and the GO.

## 19. Live session 15, the run (2026-11-29, unattended, on a quiet box)

**Run by `live14b`**, on r5 and the live17 pins of 14:31:07 (head
`c92fc6ab`), in a fresh `live17`. Nobody was at the window. No pinned file
was edited before or during the sitting, and every command ran in this
worktree, as the GO ordered.

**THE GO** (`_TEAM_LEAD_GO.md`, 15:24 IST, 136 lines, sha256
`80817d70d2180cb9`). It was read whole at 15:23:46 and copied to the runner's
gitignored notes folder. It is deleted in this sitting's first commit, as it
asks. The cold review, review15, read GO-ABLE with C1 (option b) to C6, and
they bound the run:

- **C1.** After every call that may load: review15's `ledger_rows_check.py`
  is copied into the kit and its sha256 checked (`a40a8f52`, as named). It
  flags any row of the call with no health, a health other than `clean`, or
  a status outside 200 to 399. Its exit 4, or any `browser_unavailable`
  envelope, ends the session.
- **C2.** The pin check is `verify_pins_s14c_r5.py`.
- **C3.** E5 runs only if E5's 2 loads and rank 30's 3 both fit.
- **C4.** The account is re-read in the pre-flight, and the free count is
  stated in the first status line.
- **C5.** The order and the exit rules, with G5 and G6.
- **C6.** The friction instruments do not cover press-made or late
  documents.
- **The duplicate rule:** skip C-SKILLS-PAGE-1 if its address equals N 104's.
- **On any friction signal:** the orchestrator is told at once.

**`_TEAM_LEAD_KEEP_CSKILLS.md`** (15:26, deleted as the ack at 15:28:20)
ruled on two points:
- Keep C-SKILLS-PAGE-1. Its address equals N 104's only up to the space's
  encoding ("+" against "%20"). The skip rule assumed N 104's fire leaves a
  capture to cite, and it leaves none.
- A ledger that does not exist yet, with 0 rows expected, makes C1 "not
  applicable". Only an existing ledger that cannot be read is a stop.

**BEFORE CHROME** (15:24 to 15:26 IST, VERIFIED):

- 15:24:58: `verify_pins_s14c_r5.py`, ALL-MATCH True, 121 closure modules.
- 15:25:00: the account read through the pinned runner: 21 in the trailing
  12 h, so **19 free**. live17 held 0 rows.
- 15:25:48: `os_check`: 9224 down, 0 clients, no Chrome on the profile, no
  lock, no flag.
- The box: CPU 3 to 14%, and 0 test or probe processes.

**THE START** (0 loads, VERIFIED):

- 15:26:20: the CPU sampler started, bounded at 2,700 s.
- 15:26:29: the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`. Outcome `started`, Chrome 158, `exit_type` Normal
  before and after, the startup setting absent, 0 startup pages. The pid was
  kept.
- 15:26:44: `os_check`: one listener, the dedicated profile's browser, 0
  clients.
- 15:26:45: the flag raised. 15:26:57: `tabs_check`, exit 0 (1 page, 0 on
  LinkedIn, 1 blank, the dedicated listener). 15:27:09: `attach_check
  --only attach_check`, PASS, `[0, 1, 0]`, 0 loads.

### 19.1 The run log, every call

The runner's folder keeps `s15/out/run_log_s15.txt`, written as each call
ended. C1 ran after every phase call. Before load 1 there was no ledger, so
C1 was not applicable to `flag_on`, `tabs_check` and `attach_check`. Each made
0 loads.

| start | end | call | exit | C1 |
|---|---|---|---|---|
| 15:24:58 | 15:25:00 | `verify_pins_s14c_r5.py` | 0 | |
| 15:25:48 | 15:25:50 | `os_check` | 0 | |
| 15:26:29 | 15:26:32 | `start_chrome.ps1 -RefuseSessionRestore` | 0 | |
| 15:26:44 | 15:26:45 | `os_check` | 0 | |
| 15:26:45 | 15:26:48 | `flag_on` | 0 | n/a, 0 loads |
| 15:26:57 | 15:27:01 | `tabs_check` | 0 | n/a, 0 loads |
| 15:27:09 | 15:27:14 | `attach_check --only attach_check` | 0 | n/a, 0 loads |
| 15:27:36 | 15:28:12 | 1 `my_profile_experience` (P D4) | 0 | 0, clean |
| 15:28:29 | 15:29:04 | 2 `my_profile_education` (P D10) | 0 | 0, clean |
| 15:29:12 | 15:29:31 | 3 `search_companies` (N 104) | 0 | 0, clean |
| 15:29:39 | 15:30:27 | 4 `followed_events` (N 181) | 0 | 0, clean |
| 15:30:38 | 15:31:27 | 5 `org_connections` (N 33) | 0 | 0, clean |
| 15:31:37 | 15:32:00 | 6 `groups_root` (C-GROUPS-ROOT-1) | 0 | 0, clean |
| 15:32:13 | 15:32:25 | 7 `skills_search` (C-SKILLS-PAGE-1) | 0 | 0, clean |
| 15:32:35 | 15:33:46 | 8 `followers_list` (N 44) | 0 | 0, clean |
| 15:34:00 | 15:34:12 | 9 `self_prove` (E5) | 0 | 0, clean |
| 15:34:21 | 15:35:16 | 10 `contact_info` (rank 30) | 0 | 0, clean |
| 15:35:35 | 15:36:38 | 11 `article_drafts` (phase 10) | 0 | 0, clean |
| 15:36:52 | 15:36:55 | `close_chrome_s14b.py` | 0 | |
| 15:37:03 | 15:37:05 | `flag_off` | 0 | |
| 15:37:05 | 15:37:07 | `os_check` | 0 | |

- The calls ran in the ruled order. No `browser_unavailable` envelope was
  met.
- Run once more over the whole session after the close, C1 read 17 rows and
  no finding.
- **C3** held at E5: 5 fit in the account, and 26 in the session.

### 19.2 The loads, each with its status and health (R4)

| load | IST | phase | class | status | health |
|---|---|---|---|---|---|
| 1 | 15:27:43 | P D4 | /in/ own | 200 | clean |
| 2 | 15:28:11 | P D4 | /in/ own | 200 | clean |
| 3 | 15:28:35 | P D10 | /in/ own | 200 | clean |
| 4 | 15:29:04 | P D10 | /in/ own | 200 | clean |
| 5 | 15:29:26 | N 104 | search | 200 | clean |
| 6 | 15:29:57 | N 181 | other | 200 | clean |
| 7 | 15:30:27 | N 181 | other | 200 | clean |
| 8 | 15:30:57 | N 33 | other | 200 | clean |
| 9 | 15:31:26 | N 33 | other | 200 | clean |
| 10 | 15:31:56 | C-GROUPS-ROOT-1 | other | 200 | clean |
| 11 | 15:32:20 | C-SKILLS-PAGE-1 | search | 200 | clean |
| 12 | 15:32:49 | N 44, his feed | other | 200 | clean |
| 13 | 15:33:19 | N 44, the list | other | 200 | clean |
| 14 | 15:33:41 | N 44, his feed | other | 200 | clean |
| 15 | 15:34:07 | E5 | /in/ own | 200 | clean |
| 16 | 15:34:29 | rank 30, his root | /in/ own | 200 | clean |
| 17 | 15:35:50 | phase 10, the composer | other | 200 | clean |

- Every load was recorded in the pinned ledger before it was made, 22.2 to
  80.8 s apart. **Searches: 2**, of D1's 5.
- **No friction signal** (VERIFIED, on 17 of 17 loads):
  - every main-frame document response read 200;
  - every health reading read clean, under the harness's sign-in markers
    and 8 phrases and the six limit texts.
- **C6, as met.** The four presses loaded no document: rank 30's two, and
  phase 10's Manage and Drafts. So no document tonight fell outside the
  instruments.

### 19.3 What each phase showed

- **P D4, `my_profile_experience`: exit 0.** Its first fire, after build30's
  wait.
  - The rewrite arrived after 265 ms, and the slug was resolved from the
    landing after the wait.
  - The details page was read: `experience_entries` 4, with 3 experience
    records returned.
  - No name or text was kept.
- **P D10, `my_profile_education`: exit 0.** Its first fire and first
  reading. The rewrite arrived after 251 ms. `education_entries` 1, with 1
  record.
- **N 104, `search_companies`: exit 0.** Its first fire, for "Project
  management". It landed where it was sent, on the companies vertical. 9
  organisations were read, and every drawn link is a Page root.
- **N 181, `followed_events`: exit 0.** J 165's first fire.
  - His followed list, first render: 20 Pages, all with numeric ids
    (`complete` False, no total drawn). The first was kept, in gitignored
    state, never printed.
  - **Where the Events tab landed** (DERIVED, from the envelope and
    `company_tabs.landed_on_tab`; the lead's close-out item 3). It landed
    on that Page's Events tab:
    - LinkedIn redirected the numeric address to the Page's slug address,
      which the tool withholds;
    - the tool's own landing judge passed (it reads the page only on
      `/company/<page>/events/`, never the unavailable page or the root);
    - one events heading was drawn.
  - What the tab drew: upcoming, none planned. Past: 6 anchors seen, and all
    6 events withheld by the reader, with more offered. 0 events were
    returned. The runner's "no list" meant only that its facts read lists
    two levels deep, and the events lists sit three deep.
- **N 33, `org_connections`: exit 0.** On the same Page.
  - Its root drew no at-organisation line (`phrase_not_drawn`), though the
    following line was read.
  - Its People tab returned 2 of its 6 known cards, with 0 rows each. No
    degree row and no `1st` row was drawn.
  - The bank condition is NOT met. By the cell's own words, the route draws
    no `1st` row on this Page.
- **C-GROUPS-ROOT-1, `groups_root`: exit 0.** Served exact; the skeleton
  kept, the raw withheld by people gate v2.
  - The suggestion side is drawn: "Groups you might be interested in" 2,
    Join 5, Requested 1, Your groups 1, Create group 2, Show all 1.
  - Paths: `/groups/` 10, `/search/results/groups/` 1. Nothing was pressed.
- **C-SKILLS-PAGE-1, `skills_search`: exit 0.** Run for its own capture.
  Its address equals N 104's up to the space's encoding.
  - Served exact; the skeleton kept, the raw withheld.
  - Words: Follow 40, All filters 3, Next 3, Companies 1. Paths:
    `/company/` 31, `/showcase/` 3, `/learning/` 1.
  - **No skills-Page word was drawn.** This is one of the queue line's two
    discovery reads.
- **N 44, `followers_list`: exit 0.** Lane B1's 3 loads: his feed, the list,
  his feed.
  - The list was readable, with 9 rows in its first render (8 he follows
    back, 1 he does not) and `refused` null.
  - The invitation badge around the list's first load was unchanged.
  - **The canonical-link bar is UNVERIFIED** (the lead's close-out item 2).
    - The field, named from the kept shape: `followers[].member.link`. Each
      follower is `{he_follows_back, member}`, and `member` is a people
      record: `degree`, `headline`, `link`, `name` and
      `untrusted_third_party_text`.
    - The runner looked for `link` only in the dicts directly inside a list,
      so it found 0 links and the check did not run.
    - What it would have read: whether each of the 9 `member.link` values
      is `https://www.linkedin.com/in/<segment>/`. The kept envelope shapes
      each link as one token, so this cannot be judged afterwards.
    - DERIVED only: the reader forms each link through
      `people_data.canonical_profile_link`, and all 9 shapes are non-empty.
      That makes each link canonical by construction, but no check
      measured it.
- **E5, `self_prove`: exit 0.** Proven after 1 load, by the shipped self
  rule.
- **Rank 30, `contact_info`: exit 0. r5's nested close HELD LIVE.**
  - The window gate read the tab usable at the first reading.
  - Both presses matched, landed on target and loaded no document. The
    overlay drew 1 button and 3 links. The form drew 6 buttons, 1 input,
    an editor and 3 selects. Nothing in the form was pressed or typed.
  - The first Escape closed both. The page against his root's first
    skeleton read 1 line differing byte for byte and 0 under the mask, with
    564 attribute values masked. That is the same one-line difference as
    14c-quater's pair.
  - The form read `escape_1_with_outer` and the overlay `with_the_form`.
    His root's compare read no change.
- **Phase 10, `article_drafts`: exit 0.** The composer served exact.
  - Manage was pressed: a popup drawing Drafts and Help, closed on the first
    Escape.
  - Drafts was pressed: no document. The path stayed `article/new`, with
    Draft drawn once, no dialog and 0 list items in main.
  - 14c's `publishing_control` did not recur.

### 19.4 The close

- No compare of his root was deferred: `root_signatures.json` is absent.
- 15:36:52: `close_chrome_s14b.py`, with the flag standing: the dedicated
  browser, 1 listener owned by the pid. `Browser.close` was answered in
  0.21 s, and the browser exited 1.04 s later. The path: `cdp_browser_close`.
  Nothing was killed.
- 15:37:03: the flag lowered. 15:37:05: `os_check`: 9224 down, 0 listeners, 0
  clients, no Chrome on the profile, no lock, no flag.
- 15:37:2x: the CPU sampler was stopped by its command line. 0 runner or
  sampler processes are left, and 9223 and 9224 have 0 listeners.
- **The CPU across the sitting** (638 samples, 15:26:22 to 15:37:19): mean
  20.7%, at most 79%, and 39 samples above 50%.
- The session folder is preserved as `_state/preserved/live17-2026-11-29`: 38
  files, each identical by sha256. **No raw page was kept at all.** Every raw
  was withheld or not asked for, and only skeletons are on disk.

### 19.5 The ledgers and the tallies

- The session ledger (`live17`): 17 loads and 2 searches.
- The tallies (R4): /in/ own 6, other 9, /search/ 2, presses 4, presses that
  loaded a document 0.
- **What "other" holds** (VERIFIED from the ledger, in counts only; the lead's
  close-out item 1). It is every load that is neither /in/ nor a search, NOT
  another member's profile:
  - `/company/` 3, `/mynetwork/` 2, `/feed/` 2, `/groups/` 1 and `/article/`
    1, which make the 9;
  - another member's profile page: **0**. The tally's own word for one is
    `in_other`, and no load carried it.
- **R5's sub-cap reads /in/ rows only** (VERIFIED offline, r5's own
  `sub_cap_refusal`, `s15/tally_semantics.py`):
  - 25 rows of class `other` in the last 24 h still allow another member's
    load;
  - 20 rows of class `in_other` refuse one.

  So the label misleads, but the cap does not bind falsely. r6 renames the
  label, red first (19.7).
- The pinned account ledger, read at the last call's end: 38 in the trailing
  12 h, so **2 free**.
  - 14c-ter's 12 leave the window by 21:39:13.
  - 14c-quater's 9 leave between 23:51:01 and 23:55:20.
  - This sitting's 17 leave between 03:27:43 and 03:35:50 on 11-30.

### 19.6 Rows moved: none, by this lane

A capture or a first fire moves no row by itself (10.7). The census owners
judge each one from this record:

- **P D4, P D10 and N 104:** each made its first fire, with the readings
  of 19.3.
- **N 181:** J 165's reader fired. It returned 0 events and withheld 6 past
  ones.
- **N 33:** no `1st` row was drawn, which is the cell's fail condition on
  this Page.
- **N 44:** readable, 9 rows. Its canonical-link bar is unverified (19.3).
- The capture queue's `captured_already` cells for ranks 165 (C-GROUPS-ROOT-1),
  166 (C-SKILLS-PAGE-1), 30 and 1 name this sitting's skeletons, in the
  preserved folder. They are written in the close-out's second commit.
- No skeleton is exported to tracked fixtures: no order named an export.

### 19.7 What needs the orchestrator

1. **N 44's bar, for r6.** The bars' walker must look inside a record's own
   fields (`member.link`), and be shown on the tool's real envelope shape
   before it is trusted live. Lesson 35. The bar stays UNVERIFIED until it
   runs.
1a. **The tally's label, for r6, red first.** "other" must be renamed to say
   what it holds (pages that are neither /in/ nor a search), beside
   `in_other` for another member's profile. Every key must be written, 0
   included, so a reader of "other 9" cannot take it for other members. The
   sub-cap's semantics are already right (19.5).
1b. **The envelope facts, for r6.** They read lists two levels deep. N 181's
   events sit three deep, inside `cards`, so the facts said "no list" over a
   tab that drew 6 past events. The facts should follow the reader's own
   nesting.
2. **N 33:** the route drew no `1st` row on the first followed Page. Whether
   the row goes to GAP on the root reader's repair is the census owner's
   call.
3. **N 181:** the reader withheld 6 past events. Why it withholds is the
   reader's owner's to read.
4. **C-SKILLS-PAGE-1:** one discovery read drew no skills Page. A second, on
   another fixed keyword, would make the row a MEASURED-ABSENT question.
5. **Rank 30:** the capture is complete, with a clean close. Lessons 28 and
   31 held live (lesson 36).
6. **The account:** 2 free now, 14 after 21:39:13, 23 after 23:55:20, and 40
   after 03:35:50.
7. **After the FINAL**, the P2 consent hook is installed, and it denies r5
   (a ledger glob in a file that names the profile). Session 16's prep
   starts with route (a): the ledger listing moves into a module that does
   not name the profile. Until that brief, the runner is neither written
   nor run.

### 19.8 The close-out, and THE HEAD

- **Master:** `51496152`, already this branch's base, so there is nothing to
  merge. It is read again before the push.
- **The first commit** is this record, with the GO note deleted.
- **THE HEAD** is the commit after it. It holds:
  - the lead's three close-out items, settled in 19.3 and 19.5;
  - the four queue cells (19.6);
  - INSTRUMENTS 132.

  The derived views reach a fixed point, and `census_completion --check`
  holds every pin. Lane CI runs on it and is read by sha, the full matrix
  too.

## 20. Session 16, PHASE A (offline): r6 and the plan

Everything here is offline. Nothing loaded, 9224 was untouched, and the flag
was never raised. Every command ran in this worktree.

**THE ORDERS**, each read whole, copied to the runner's gitignored notes
folder, and deleted as the ack:

- `_TEAM_LEAD_SESSION16.md` (15:43, deleted 15:46:55):
  - session 16 runs under the installed hook (D6f), and the P2 install moves
    to after it;
  - C1 is option (b) again, and r6's meter fix is built only if it costs
    under an hour;
  - the content is admit29's nine admitted capture rows, read only, best
    value first;
  - rank 71 is added only if its address is a read address and room allows;
  - r6 fixes the "/in/ other" tally and N 44's link field.
- `_TEAM_LEAD_SESSION16_RAISE.md` (15:50, deleted 16:14:07). The operator's
  ruling of 15:49, "raise": for ONE sitting, session 16, the account window
  is 60 per rolling 12 h. Every other cap stands. ANY friction signal at 60
  is STOP-ALL. The cap is built as a BOUNDED parameter, red first. The GO
  comes once the cold review is done.
- `_TEAM_LEAD_PERSON_A.md` (16:18, deleted 16:24:32), and its amendment
  `_TEAM_LEAD_PERSON_A_CONFIRM.md` (16:24, deleted 16:26:03). These offered
  an optional read-only "resolve Person A", if cheap (20.4).

### 20.1 r6

`runner_s14c.py` is r6, the same bytes as `runner_s14c_r6.py`, sha256
`1f002649657f5f9b`. It is built from r5 (`5b932fd745866e3b`, kept as
`runner_s14c_r5.py`) by `patch_s14c_r6.py` (`26d30c83b295a927`): 26
anchored edits, each occurring once. r6 is r5 plus:

- **R6-1, the tallies say what they hold** (the lead's close-out item 1).
  - A load that is neither /in/ nor a search is `pages`, never "other",
    beside `in_other` for another member's profile.
  - Every key is written, 0 included.
  - The tallies are per sitting: a new flag keeps the last sitting's beside
    them and starts at 0.
  - R5's other-member sub-cap already reads /in/ rows only (19.5), and a
    `pages` row is not one.
- **R6-2, one walker for every bar** (lesson 35). It finds a field at any
  depth, so N 44's `followers[].member.link` is read.
- **R6-3, the envelope facts read three levels down**, so N 181's
  `cards.past.events` is counted.
- **R6-4, C1 option (a), the meter's own fix.** A navigation that RAISES is
  noted on its own ledger line, health `navigation_raised`, with its status
  if one was seen. It is STOP-ALL `navigation_raised`, inside a shipped tool
  too. A 429 or 999 seen before the raise is `http_status_limit`. It took
  well under the hour, so it is built. C1's checker (option (b)) still runs
  after every call.
- **R6-5, load() may refuse a landing before any capture** (`landing_only`),
  through the one goto site.
- **R6-6, the account window, a BOUNDED parameter** (the operator's ruling).
  - `flag_on --item account_window=60 --item sitting=session-16` raises it.
  - 40 is the default.
  - 60 is allowed only for `session-16` and only until 2026-11-30 06:00. Any
    other value, another sitting, or 60 after that time is refused before
    any contact.
  - While the flag carries it, the runner's account check reads 60. Its
    meter then sets aside the pipeline's own "session budget" refusal (40)
    and keeps the pipeline's 20 s spacing refusal.
  - Every other cap stands: 40 a sitting, 3 a call, 5 searches and R5's
    sub-caps. flag_off ends the raise.
  - **For the pipeline** (DERIVED, from the installed skill's
    `budget.call_refusal`): its own 40 is unchanged, as the skill is not
    touched. While the store holds more than 40 LinkedIn loads in 12 h, the
    pipeline's own LinkedIn hand-outs refuse, until the window drops.
- **R6-7, session 16's lines** (admit29's rows), each ONE load of its
  admitted address, read only, the skeleton only:
  - `visibility`: his Visibility category, N 143 and P O22. Its capture
    locates the 22 C-VISIBILITY rows.
  - `ads_connections`, `ads_inferred_location`, `ads_beyond_linkedin`,
    `ads_personalization` and `ads_by_age`: the five ads setting pages, P P10
    to P P14. They are recorded by their controls' kinds and STATES only
    (`CONTROLS_JS` reads no label), and P P14's inferred value is never read
    (INFERRED-ATTRIBUTE-READS-ON-OFF-ONLY).
  - `data_activity`: his data-and-activity page, J 87.
  - `purchases`: his purchase history, P N32.
    - A landing elsewhere is refused before any capture. That covers one
      purchase's own page, which is not admitted, and a redirect the page
      makes after its load.
    - A password prompt is STOP-ALL.
    - It records the payment KIND only: card, other or none
      (PAYMENT-READS-KIND-ONLY).

### 20.2 Red first (VERIFIED, check mode, slice r6 of `gate_checks_s14c.py`)

The gate file is now `7405e149b09342c8`. Its bytes before the slice are kept
as `gate_checks_s14c_pre_r6.py` (`1cadb1b1`). The gate also aborts a path of
the check's choosing, so a navigation can raise.

| check | what it asks | r5 | r6 |
|---|---|---|---|
| R6a | tallies: `pages`, every key, per sitting | **red** | pass |
| R6b | control: the other-member sub-cap counts other members' profile pages only | pass | pass |
| R6c | N 44's bar on the tool's real shape, `followers[].member.link`: 2 links read, both canonical | **red** (0 links) | pass |
| R6d | the envelope facts three levels down | **red** | pass |
| R6e | a navigation that RAISES inside a tool: noted on its line, STOP-ALL `navigation_raised` | **red** | pass |
| R6j | control: the default window reads 40 | pass | pass |
| R6k | 60 without the sitting, 60 for another sitting, and 61 are each refused before contact | **red** | pass |
| R6l | 60 with the named sitting raises the flag, and the cap reads 60 | **red** | pass |
| R6m | under the raise, 45 on record leave room and the meter records the 46th; 60 refuse | **red** | pass |
| R6n | after its end time the raise is refused, and a flag still carrying it reads 40 | **red** | pass |
| R6f | the seven settings lines: admitted addresses, one load each, closed words and states, skeleton only | **red** | pass |
| R6g | the purchase history on its address: captured, the payment kind only | **red** | pass |
| R6h | the purchase history redirected: no skeleton, nothing read, exit 2 | **red** | pass |
| R6i | a password prompt on the purchase history is STOP-ALL | **red** | pass |

- r5 passes 2 of 14, the controls. r6 passes 14 of 14.
- **Named differences in slice r5 for r6:** R5z2 and R5z4 expect `pages` where
  r5 wrote "other".

### 20.3 Every check set, re-certified on r6, on the tree of `beacd979` (now master)

Check mode, the final bytes (`1f002649`, the gate `7405e149`), 16:17 to 16:25.

| set | r6 |
|---|---|
| the gate, slice main | 31 of 31 (89 s) |
| the gate, slices phase, r1, r2 | 20 of 20; 16 of 16; 16 of 16 (r2 the slowest, 104 s) |
| the gate, slices c14, q29, r5, r6 | 30 of 30; 13 of 13; 34 of 34; 14 of 14 |
| the close set, whole, alone | 31 of 31 (red class 24 of 24, controls 7 of 7) |
| K5 to K7 | 5 of 5 |
| the table checks | red class 3 of 3, control 1 of 1, and K9's code 6 of 6 |
| the tabs checks | 18 of 18 |
| the entry refusals | 17 of 20 as named; the other 3 below |

- **The 3 entry refusals that need E5 UNPROVEN** meet the next rule instead,
  because live17 holds E5's proof since session 15. It carries over by
  design, as 16.3 found in live16.
  - `s16/entry_e5_s16.py` (disposable) makes the self block's reader answer
    "unproven" in its own process. All 3 then read "VETOED: E5 has not
    proven his root".
  - live17's ledger and proof are identical by sha256 to their preserved
    copy, so no refusal made or changed either.
- **K2g, again under contention.** The close set run beside the table checks
  (16:10) read 23 of 24. Alone it read 31 of 31.
- **The one goto site holds.** The first purchases phase had its own
  `BROWSER.goto`, and S1 caught it. The phase now goes through `load()`.

### 20.4 Person A: NOT run (not cheap)

The runner's keyword veto refuses any search word that shares a word with
the identity key's identity classes, and `operator_named_live_targets` is
one of them. So a search for her name needs three things that do not exist:
- a new phase;
- its own exception to the veto;
- a writer of real names and links into a gitignored file.

That is not the cheap read the note allowed. It is skipped, so there is no
verdict. It goes into the session-17 prep, as the note directs.

### 20.5 The import closure and the re-pin

- `closure_s14c_r5.py` serves r6 unchanged: **121 modules** (117, 1 and 3),
  F1's three included, Python 3.13.14, Playwright 1.63.0.
- `pins_s14c_r6.py` (`386a9b2a`) writes live17's pins. They cover:
  - the runner;
  - the r6 kit by file (19), now with review15's `ledger_rows_check.py`;
  - rank 71's items file (`live16/items_skill_index.json`);
  - the closure.
- `verify_pins_s14c_r6.py` (`fdf32135`) checks them all.
- **Shown failing, on a demo pins file** (16:25, this tree):
  1. fresh pins read ALL-MATCH True;
  2. one comment line appended to `tests/repo_paths.py` reads `module
     changed: wt:tests/repo_paths.py`, ALL-MATCH False;
  3. restored by `git checkout` (sha256 back to `582aa84d`), it reads True.

### 20.6 The plan for session 16 (live17 continued; the sitting `session-16`)

**The budget:** at most min(60 less the account's loads in the last 12 h, the
folder's room).
- 38 are on record now, so 22 at a GO before 21:39:13, and more after it.
- live17 holds 17 of its 40, so 23 are left there.
- At least 20 s apart, 3 a call. **Searches: 0.**

| order | phase | line | most loads | expected |
|---|---|---|---|---|
| 1 | `visibility` | N 143, P O22 (and the 22 C-VISIBILITY rows it locates) | 1 | 1 |
| 2 | `ads_connections` | P P10 | 1 | 1 |
| 3 | `ads_inferred_location` | P P11 | 1 | 1 |
| 4 | `ads_beyond_linkedin` | P P12 | 1 | 1 |
| 5 | `ads_personalization` | P P13 | 1 | 1 |
| 6 | `ads_by_age` | P P14 (on/off state only) | 1 | 1 |
| 7 | `data_activity` | J 87 | 1 | 1 |
| 8 | `purchases` | P N32 (the payment kind only) | 1 | 1 |
| 9 | `skill_insights`, `--items _state/live16/items_skill_index.json` | rank 71 | 1 | 1 |

- **The order:** best census value first. The Visibility page answers two
  rows and locates 22 more.
  - `purchases` is the likeliest stop: a password prompt is STOP-ALL, and a
    redirect is exit 2.
  - Rank 71 goes last. It was LinkedIn's error state in 14c-quater (18.4),
    and its address is a read address.
  - Nothing is padded to fill the room. All 9 loads fit 22.
- **Around the phases**, as session 15's:
  - before: `verify_pins_s14c_r6.py`, os_check, `start_chrome.ps1
    -RefuseSessionRestore`, os_check;
  - **`flag_on --item account_window=60 --item sitting=session-16`**;
  - tabs_check and attach_check;
  - after: `close_chrome_s14b.py`, flag_off (which ends the raise),
    os_check.
- **The exit rules:**
  - exit 0 or 2 goes on; exit 1, 3 or 4 ends the session;
  - C1's checker runs after every phase call, and its exit 4, or any
    `browser_unavailable` envelope, ends the session;
  - **any friction signal at 60 is STOP-ALL**: the orchestrator is told at
    once, and the window returns to 40.
- **R5's sub-caps do not bind:** at most 9 loads, and 1 /in/ load (rank 71).

### 20.7 READY, and THE HEAD

**THE HEAD** is the commit that adds this section, on top of master
`beacd979` (session 15's close-out, landed). It holds the record and the
derived views regenerated by their scripts:
- the rulings register counts one more document citing an operator ruling
  in prose (46 to 47), this section's of 15:49;
- the blocker map's rank-1 reason document for N 38, N 39, N 40 and N 44 moves
  from `2026-11-26-readers-net26.md` to this record (score 10 against 6). No
  other column moved.

The views reach a fixed point, and `census_completion --check` holds every
pin. The runner and its kit are gitignored. After it:
- `pins_s14c_r6.py` rewrites `live17/pins.json`, naming this head, and keeps
  session 15's pins beside it;
- `verify_pins_s14c_r6.py` reads them;
- lane CI runs on this head, read by sha, the full matrix too.

The ids are in the READY message. **HOLD** for the cold review and the GO.

### 20.8 r7: Person A's read (built, red first, PARKED by the GO; not run in session 16)

**THE ORDER:** `_TEAM_LEAD_PERSON_A_CONNECTIONS.md` (16:47), read whole,
copied to the notes folder, and deleted as the ack (16:57, by the folder's
time). It replaces the search of 20.4 with the shipped
`linkedin_connections`. No search and no keyword go to LinkedIn, so the
keyword veto is not involved. Nothing about item 1 fires: this is a read
and a local match only.

**r7** is r6 plus ONE read line, kept as `runner_s14c_r7.py`, sha256
`a070011f499ef7a8`. **It is PARKED and was NOT run:** review16 ended at 17:10,
before this delta's note existed, so the session-16 GO put r6 back as
`runner_s14c.py` before the sitting (21, FIRST; C8). It was installed from
17:16:36 to 17:25 only, for the re-certification below. It is built from r6 by
`patch_s14c_r7.py` (`a59d160d651d3e44`), 4 anchored edits, each occurring
once.
- **Its reach, by AST** (`ast_delta_s14c.py`, r6 to r7): 3 definitions
  changed, the module docstring, `PHASES` and `RUNNERS` (one entry each);
  12 added; 0 removed. Every r6 function is byte for byte the same.
- **S1 holds:** one typing site, no file-setting site, one `BROWSER.goto`
  site.

**`connections_read`**, step by step:
1. It reads the identity key's `operator_named_live_targets` entries whose
   sha256 begins with one of the two prefixes pinned in r7. These are the
   two entries added at 20:42 on 11-28, measured against the key's own
   backups. A key without both is refused before any load.
2. It fires the shipped `linkedin_connections`, at the tool's own maximum
   row count (100) and with no other argument.
3. It matches the rows LOCALLY:
   - **exact**: the name equals the full form, after case, diacritics and
     spacing are folded;
   - **fuzzy** (a speech-transcribed spelling, a middle word, a suffix):
     the name's ratio against the full form is at least 0.85, or every
     word of the full form has a word of the name at 0.8 or more;
   - the one-word entry, alone, matches only a one-word name, and only
     fuzzily. Alone it is one word of a name, which strangers share.
4. It writes every row (name, headline, link, and each row's mark) to
   live17's gitignored `person_a_rows.json`, and nowhere else.
5. The record keeps counts, closed words, the verdict and the link's
   sha256 prefix: 12 hex over the canonical form
   `https://www.linkedin.com/in/<slug>/`.

**The verdict, by the lead's `_TEAM_LEAD_PERSON_A_CONFIRM.md`:**
- **CONFIRMED** only when EXACTLY ONE row matches, and either:
  - it is exact, and her link, where one is on record, equals the row's;
  - or it is fuzzy, and her link IS on record and equals the row's.
- **NOT CONFIRMED** otherwise, with its reason: absent from page 1, more
  than one candidate, a fuzzy-only match with no (b), or the link on record
  differs.
- A refusal by the tool, or rows not read on the admitted address, read
  NOT CONFIRMED, and no row is written.

**Two named differences from the order:**
- **2 loads, not 1.** The tool reads the invitation badge off his feed
  first, then loads the connections page and reads the badge again off its
  own nav (its code: `FEED_URL`, then `CONNECTIONS_URL`; `pages_loaded` 2).
  That is still within the first note's "at most 2 loads".
- **The row count is the tool's maximum**, so "absent from page 1" means
  the whole first render of the one page. On 2026-10-10 the same page drew
  9 rows, his newest connections (the live lane's session 7).

**(b), measured (DERIVED):** no record of HER link exists.
- The 2026-10-10 approved connection is the endorse-and-withdraw target the
  operator approved at 16:03 that day (session 10, its item 4). The ask
  offered that connection for item 1, and Person A is another person: her
  entries are new in the key at 20:42 on 11-28, while that target's
  spelling sits among the older entries (session 7 searched it at key
  position 6).
- The key's backups show that no class changed between 2026-09-28 and
  11-28 20:42 except her two entries, so the key holds no link of hers. No
  ledger records one.
- So (b) reads `not_on_record`. Only an exact single match can CONFIRM, and
  a fuzzy-only match reads NOT CONFIRMED.
- If the orchestrator holds her link, it goes into live17's gitignored
  `person_a_known_link.json` (`{"link": ...}`), and (b) is then checked.

**Red first** (VERIFIED, check mode, slice r7, kept as `gate_checks_s14c_r7.py`,
`deedcbf53bcafb81`; the installed gate is r6's again). Every name, headline, link and id is synthetic, and
the gate points the runner's key path at its own file.

| check | what it asks | r6 | r7 |
|---|---|---|---|
| R7l | control: the shipped tool's rows come back under `results`, each with a name and a `profile` link, from the shipped `shape` code itself | pass | pass |
| R7a | the line: 2 loads, 0 searches, no items, the tool's maximum row count | **red** | pass |
| R7b | the key reader picks exactly the pinned entries, in the key's order | **red** | pass |
| R7c | names folded for case, diacritics and spacing | **red** | pass |
| R7d | the match rules, 10 names: exact, fuzzy, and a shared word alone none | **red** | pass |
| R7e | the CONFIRM rule over 9 cases | **red** | pass |
| R7f | end to end: only `limit=100` passed, 2 page loads, 0 searches, 3 rows to the gitignored file, CONFIRMED, and no name, headline or link in the record or the printed lines | **red** | pass |
| R7g | a refusal (the badge moved): NOT CONFIRMED, `badge_moved`, no row written | **red** | pass |
| R7h | rows not read on the admitted address: NOT CONFIRMED, no row written | **red** | pass |
| R7i | a key without both entries: refused before any load, the tool never called | **red** | pass |
| R7j | a fuzzy-only match with her link on record: CONFIRMED; another link: NOT | **red** | pass |

- r6 passes 1 of 11, the control. r7 passes 11 of 11.
- **Five mutants, each caught** (`s16/mutants_r7.py`, disposable):

  | mutant | turned red |
  |---|---|
  | the one-word entry matches as a whole word | R7d, R7e, R7f |
  | the rows read from `rows`, the refusal's key, not `results` | R7f, R7j |
  | the record carries the first row's name | R7f |
  | a fuzzy match confirms without (b) | R7e |
  | a keyword goes to the tool | R7f |

**Every check set, re-certified on the INSTALLED r7** (check mode, 17:17 to
17:24, in waves of at most four):

| set | r7 |
|---|---|
| the gate, slices r7, r6, r5 | 11 of 11; 14 of 14; 34 of 34 |
| the gate, slices main, phase, r1, r2 | 31 of 31; 20 of 20; 16 of 16; 16 of 16 |
| the gate, slices c14, q29 | 30 of 30; 13 of 13 |
| the close set | 31 of 31 (red class 24 of 24, controls 7 of 7) |
| K5 to K7 | 5 of 5 |
| the table checks | red class 3 of 3, control 1 of 1, and K9's code 6 of 6 |
| the tabs checks | 18 of 18 |
| the entry refusals | 17 of 20 as named; the same 3 as 20.3 read the E5 veto by `s16/entry_e5_s16.py` |

live17's ledger, proof, tallies and last press are identical by sha256 to
their preserved copy, so no refusal made or changed any of them.

**Not run in session 16 (C8).** The GO keeps r7 for session 17's ONE r7
delta and its own cold review, after route (a), with the no-skeleton P N32
and P P14 lines and review16's findings B, C, F and G. The delta note is
the runner's `s16/notes/delta-r7-2026-11-29.md`. As a step it would cost at
most 2 loads and 0 searches.

## 21. Live session 16, the run (2026-11-29, unattended, on a quiet box)

**Run by `live14b`**, on r6 and the live17 pins of 16:31:51 (head
`3af6ebfb`), in live17, continued. Nobody was at the window. No pinned file
was edited during the sitting, and every command ran in this worktree, as
the GO ordered.

**THE GO** (`_TEAM_LEAD_GO.md`, 17:22 IST, 195 lines, sha256
`67430c64f382fd37`). It was read whole at 17:24 and copied to the runner's
gitignored notes folder. It was untracked, so it was deleted there and then
(17:25:18), and no commit carries its delete. The cold review, review16, read
GO-ABLE only with C1 to C8, and the orchestrator's rulings on them bound the
run:

- **C1, option (a).** `purchases` (P N32) and `ads_by_age` (P P14) are
  dropped, with no code change and no re-pin. Their skeletons would keep
  fields the rows forbid.
- **C2.** Rank 71 is dropped: live17 holds no `skill_ids.json`, so it is
  vetoed there.
- **C3.** The raise is made once, in a clean environment:
  - no flag stands, and TZ is empty;
  - the first status line quotes the runner's own "account ledger N of
    60";
  - nothing raises it again.
- **C4.** The verifier is `verify_pins_s14c_r6.py`, its own hash checked
  first.
- **C5.** review15's checker runs after every call, its hash checked first.
- **C6.** The order and the exits. Friction at 60 is STOP-ALL plus
  `flag_off`.
- **C7.** The account is re-read at the GO.
- **C8.** The GO covers r6 only, so `connections_read` (20.8, r7) is not run
  in this sitting.

**FIRST: r7 parked and r6 put back** (17:24 to 17:25, VERIFIED). review16
ended at 17:10, before r7's delta note existed, so r7 was unreviewed:

- r7 is kept as `runner_s14c_r7.py` and `patch_s14c_r7.py`. The r7 gate is
  copied to `gate_checks_s14c_r7.py`, and the delta note is moved into
  `s16/notes/`, the input to r7's own review.
- `runner_s14c.py` is copied back from `runner_s14c_r6.py`:
  `1f002649657f5f9b`.
- `gate_checks_s14c.py` is restored byte for byte to `7405e149b09342c8`. A
  script reversed its three r7 edits, and it would write only on that hash.
- The record's work in progress (20.8 and its lesson) is copied to live17's
  gitignored `wip/`, and its sha256 checked equal before the file was
  checked out. The tree then read 0 status lines, at the READY head named
  above. 20.8 is put back after the FINAL.

**BEFORE CHROME** (17:27 to 17:28, VERIFIED):

- The verifier read `fdf32135`, live17's pins `b85a0cd3`, and the checker
  `a40a8f52`, each as named.
- 17:27:39: the account, read through the pinned runner, held 38 in the
  trailing 12 h. This lane's own parse of the store also read 38 (99 lines,
  the newest 15:35:40, the first 12 ageing out from 21:32:53 to 21:39:13).
  live17 held 17 rows.
- 17:27:50: `verify_pins_s14c_r6.py`, ALL-MATCH True, every key, 121
  closure modules.
- 17:28:04: `os_check`: 9224 down, 0 clients, no Chrome on the profile, no
  lock, no flag.
- The box: CPU 6%, and no test or lane process. The python processes were
  the MCP servers started that morning.

**THE START** (0 loads, VERIFIED):

- 17:28:32: the CPU sampler started, bounded at 1,500 s.
- 17:28:37: the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`. Outcome `started`, `exit_type` Normal before and
  after, the startup setting absent, 0 startup pages.
- 17:28:41: `os_check`: one listener, the dedicated profile's browser, 0
  clients, no flag. TZ was empty.
- 17:28:53: the ONE `flag_on --item account_window=60 --item
  sitting=session-16`: "the live-session flag is raised (the account window
  60 for session-16)".
- Then the runner's own reading: **"account ledger 38 of 60"**. This lane's
  own count was 38, and the room was 22 (C3).
- 17:29:07: `tabs_check`, exit 0 (1 page, 0 on LinkedIn, 1 blank, the
  dedicated listener).
- 17:29:11: `attach_check --only attach_check`, PASS, `[0, 1, 0]`, 0 loads.

### 21.1 The run log, every call

The runner's folder keeps `s16/out/run_log_s16.txt`, written as each call
ended.

| start | end | call | exit | C1 |
|---|---|---|---|---|
| 17:27:50 | 17:27:55 | `verify_pins_s14c_r6.py` | 0 | |
| 17:28:04 | 17:28:06 | `os_check` | 0 | |
| 17:28:37 | 17:28:41 | `start_chrome.ps1 -RefuseSessionRestore` | 0 | |
| 17:28:41 | 17:28:43 | `os_check` | 0 | |
| 17:28:53 | 17:28:55 | `flag_on`, the window 60 for `session-16` | 0 | |
| 17:29:07 | 17:29:11 | `tabs_check` | 0 | |
| 17:29:11 | 17:29:16 | `attach_check --only attach_check` | 0 | |
| 17:29:36 | 17:29:53 | 1 `visibility` (N 143, P O22) | 0 | 0, clean |
| 17:30:00 | 17:30:15 | 2 `ads_connections` (P P10) | 0 | 0, clean |
| 17:30:24 | 17:30:37 | 3 `ads_inferred_location` (P P11) | 0 | 0, clean |
| 17:30:43 | 17:30:59 | 4 `ads_beyond_linkedin` (P P12) | 0 | 0, clean |
| 17:31:05 | 17:31:21 | 5 `ads_personalization` (P P13) | 0 | 0, clean |
| 17:31:29 | 17:31:43 | 6 `data_activity` (J 87) | 0 | 0, clean |
| 17:32:19 | 17:32:22 | `close_chrome_s14b.py` | 0 | |
| 17:32:30 | 17:32:32 | `flag_off` | 0 | |
| 17:32:32 | 17:32:34 | `os_check` | 0 | |

The calls ran in the ruled order. No `browser_unavailable` envelope was
met.

### 21.2 The loads, each with its status and health

| load | IST | line | class | status | health |
|---|---|---|---|---|---|
| 18 | 17:29:49 | N 143, P O22 (rank 160) | pages | 200 | clean |
| 19 | 17:30:11 | P P10 (rank 123) | pages | 200 | clean |
| 20 | 17:30:33 | P P11 (rank 124) | pages | 200 | clean |
| 21 | 17:30:55 | P P12 (rank 125) | pages | 200 | clean |
| 22 | 17:31:17 | P P13 (rank 126) | pages | 200 | clean |
| 23 | 17:31:39 | J 87 (rank 159) | pages | 200 | clean |

- Every load was recorded in the pinned ledger before it was made, 21.6 to
  22.5 s apart. **Searches: 0. Presses: 0.**
- **No friction signal** (VERIFIED, on 6 of 6 loads): every main-frame
  document response read 200, and every health reading read clean.
- **The raise, as met** (DERIVED, from the counts and R6-6's code). The
  account went from 38 to 44, so the loads past the pipeline's 40 were
  admitted while the flag carried 60 for this sitting. The meter set aside
  the pipeline's own budget refusal there and kept its spacing.

### 21.3 What each line showed (closed words, and the controls' kinds and states only)

- **N 143 and P O22, `visibility` (rank 160): exit 0.** Served exact on its
  admitted address.
  - Words: Visibility 4, "Visibility of your profile & network" 1,
    "Visibility of your LinkedIn activity" 1, "Page visit visibility" 1,
    "Manage active status" 1, Followers 2, On 8 and Off 6.
  - 0 form controls: the category draws each setting as a link with its
    value.
  - 31 links: `/mypreferences/d/` 12, `/mypreferences/m/` 18 and
    `/public-profile/` 1. They locate the C-VISIBILITY rows for their owners.
- **P P10 to P P13, the four ads pages (ranks 123 to 126): each exit 0.**
  - Each read "SERVED, same depth, different url", with one switch, named
    and checked (On), no save button and no dialog.
  - Each drew "Advertising data" 3, Back 3 and On 1. P P10 also drew
    Connections 1 and Learn more 1, and P P12 Learn more 1.
  - **What the url's difference is** (DERIVED): each was asked under
    `/mypreferences/m/settings/` and drew its links under
    `/mypreferences/d/`, at the same depth, while `visibility`, asked under
    `/d/`, served exact. So the likely difference is LinkedIn's rewrite of
    `/m/` to `/d/`. The relation names no url, so this is not VERIFIED.
- **J 87, `data_activity` (rank 159): exit 0.** "SERVED, same depth,
  different url", asked under `/mypreferences/m/`, so likely the same
  rewrite.
  - One select of 7 options, no save button, no dialog.
  - Of its closed words only Back (3) was drawn. None of "Expressed
    interest", "Delete", "Clear", "Search history", "Job applications" or
    "Saved jobs" was drawn, so by those words this capture draws no
    expressed-interest record.
- **On all six:** the invitation badge read `unreadable`, so these settings
  pages draw no badge the reader knows. The people gate read 0 findings,
  and no raw was asked for: only the skeleton is kept.

### 21.4 The close

- 17:32:19: `close_chrome_s14b.py`, with the flag standing: the dedicated
  browser. `Browser.close` was answered in 0.03 s, and the browser exited
  after it. The path: `cdp_browser_close`. Nothing was killed.
- 17:32:30: the flag lowered, which ends the raise. 17:32:32: `os_check`:
  9224 down, 0 clients, no Chrome on the profile, no lock, no flag.
- The runner's reading after: "account ledger 44 of 40". The store is over
  the pipeline's 40 until the window drops, as the GO expects.
- **The CPU during the six calls** (17:29:30 to 17:31:45, 132 samples): mean
  16.1%, at most 60%, and 4 samples at 50% or more. The sampler reads only,
  and it ends at its own bound (17:53).
- The session folder is preserved as `_state/preserved/live17-s16-2026-11-29`:
  53 files, identical by one sha256 digest over every file. **No raw page
  was kept.**

### 21.5 The ledgers and the tallies

- The session ledger (`live17`): 23 loads and 2 searches. That is session
  15's 17 and 2, and this sitting's 6 and 0.
- **The tallies, for this sitting only** (r6): pages 6; in_own, in_other,
  search, presses and presses that loaded a document 0 each. Session 15's
  are kept beside them, as `tallies-before-20261129-172855.json`.
- The pinned account ledger, read after the close: 44 in the trailing 12 h.
  - 14c-ter's 12 leave by 21:39:13, which leaves 32.
  - 14c-quater's 9 leave by 23:55:20.
  - Session 15's 17 leave by 03:35:50 on 11-30.
  - This sitting's 6 leave by 05:31:39 on 11-30.

### 21.6 Rows moved: none, by this lane

A capture moves no row by itself (10.7). The census owners judge each one
from this record:

- **N 143 and P O22:** the Visibility category drawn, with its 31 links.
- **P P10 to P P13:** each a switch, On.
- **J 87:** no expressed-interest word drawn.
- The capture queue's `captured_already` cells for ranks 160, 123 to 126 and
  159 name this sitting's skeletons, in the preserved folder. They are
  written in the close-out's second commit.
- No skeleton is exported to tracked fixtures (C8).

### 21.7 What needs the orchestrator

1. **P N32 and P P14** go into session 17's r7 delta, by C1(b)'s route: no
   skeleton for the two lines, and P P14 read as the switch's state alone.
2. **r7** (20.8, `connections_read`, 2 loads) waits for its own cold review,
   with the GO's findings B, C, F and G, after route (a).
3. **The relation on the `/m/` pages.** It could say "rewritten from /m/ to
   /d/" in its own words, so a reader need not derive it (21.3).
4. **The account:** 44 now; 32 after 21:39:13; 23 after 23:55:20; 6 after
   03:35:50; 0 after 05:31:39.
5. **After the FINAL**, the P2 consent hook is installed, and it denies r6.
   The runner is neither written nor run until a note says so.

### 21.8 The close-out, and THE HEAD

- **Master:** `beacd979`, already this branch's base, so there is nothing to
  merge. It is read again before the push.
- **The first commit** is this record.
- **The second** holds the six queue cells (21.6) and INSTRUMENTS 133.
- **THE HEAD** is the third. Lane CI on the second read one NEW unresolvable
  citation: 21's FIRST cited the READY head in an at-slot, and master holds
  that commit only after the merge. THE HEAD rewords that one sentence.

The derived views reach a fixed point, and `census_completion --check`
holds every pin. Lane CI on THE HEAD is green by sha: the push run, and the
full matrix of 3 cells by 6 shards, 21 jobs. This paragraph was corrected
after the FINAL, in the next prep's commit.

## 22. Session 17, PHASE A (offline): route (a), the one r7 delta, and Person A's rule

Everything here is offline: nothing loaded, 9224 untouched, the flag never
raised. Every command ran in this worktree, and every script the consent hook
judges was run by its literal path.

**THE ORDERS**, each read whole, copied to the runner's gitignored notes
folder (`s17/notes/`), and deleted as the ack:

- `_TEAM_LEAD_SESSION17_PREP.md` (18:46, acked 18:47:35). No sitting is
  ordered. The steps:
  1. commit the record's WIP first;
  2. route (a) first, under the P2 hook (live since 18:38);
  3. ONE r7 delta, items a to h, each red first;
  4. Person A's rule checked by machine;
  5. merge master once, after build31b and build32 land, then pin;
  6. READY, with a delta note.
- `_TEAM_LEAD_RULING_CLOSE.md` (19:04, acked 19:15:00):
  - RULED YES: the close takes the dedicated profile from the runner's own
    constant, never from argv, built red first;
  - the launcher gap (22.2) is recorded for lane 0, and every path is named
    literally;
  - route (a) is ACCEPTED as proven.
- `_TEAM_LEAD_CONFIRM_AMENDED.md` (19:21, acked 19:28:47):
  - item 4's finding is accepted;
  - the CONFIRM rule is AMENDED: exactly one exact match after
    normalization, and nothing looser counts;
  - rule (b) is vacuous.

**The first commit** of this prep is the record's WIP: 20.8 parked, lesson
38, and 21.8's three commits.

**The account:** 44 in the trailing 12 h, and 0 after about 05:32 on 11-30.
The 60 raise was ONE sitting's, and it is SPENT; session 17 runs at 40.

### 22.1 The P2 consent hook, as met (VERIFIED, by its own verdicts)

**The DENY on a write (R9, 18:55, reported at once).** I wrote a read-only
pre-check that transcribed the hook's own pattern tables. Its content named
the profile folder and a store word, so the hook refused the Write. It was not
written again in any other form. Route (a) used read-only greps instead.

**Two deliberate red-side denies, reported with their exact commands:**
- r6, run directly with an entry refusal's arguments. R9: its content names
  the profile and "a whole-tree glob(".
- The old close, with the profile on its command line. R8: the command names
  the main checkout's session-store folder.

**What the hook judges** (DERIVED, from its source and its verdicts):
- A shell command that runs a script by its literal path. The script is
  judged by its content, as its Write would be.
- In a file that names the profile, any of these is refused: a folder listing
  or walk, a move it cannot prove lies outside the profile, a store's name, a
  storage API, a link made by code, a wildcard into it, or a write on a line
  that names it. The live lane's files under `_state/live-runner/` may name
  the profile, to launch or close Chrome.
- A command line that names the profile folder is R8, with no read
  allowlist.

**The launcher gap:** a wrapper script, a `$PY` variable or an env prefix
hides the runner from the hook. The lead recorded it for lane 0, in the
accepted residual family. Every proof here names its paths literally.

### 22.2 Route (a) (VERIFIED)

- **`lane_fs_s14c.py`** (`7dfd772879cf4bcc`) is a module that names no
  profile.
  - `session_ledgers` lists every other session folder's ledger, for R5's
    rolling 24 h.
  - `keep_beside` is the tallies' per-sitting rotation. Its new name is built
    with Path methods.
  - The runner loads it by file location and registers it, so the import
    closure pins it.
- **r6a** (`e4a944066276b580`) is r6 plus those 3 edits only. By AST, it
  changes `_rows_24h` and `flag_on`, and adds `_load_lane_fs` and `lane_fs`.
- **The dry steps under the live hook:**
  - r6 run directly: DENIED (22.1).
  - r6a run directly: ALLOWED. Its entry refusal fired before any contact:
    "REFUSED: LINKEDIN_CDP_ATTACH is not set; this attaches, it never
    launches.", exit 2.
  - `verify_pins_s14c_r6.py`: ALLOWED. It read ALL-MATCH False for two
    reasons: the head moved, and the closure's `skill:jobpipe/track.py`
    changed with the P2 install. Both are cured by the session-17 pins.
  - `os_check`: ALLOWED, everything down.

### 22.3 r7, the one delta

`runner_s14c_r7.py` (`ee4f03a387d33976`) is r6 plus 30 anchored edits by
`patch_s14c_r7.py` (`c95a61235306b0ed`): route (a)'s 3 and r7's 27. It was
built BESIDE the kit, and installed only after the master merge, on the
lead's ruling (22.6). The first build of the evening, before the amended rule
(`ddf1fb601d82d41b`), is kept as `runner_s14c_r7pre.py`. The parked r7 of
20.8 moved to `s14c/parked_r7/`.

**Its reach, by AST (r6 to r7):**
- changed, 16: the module docstring, `ITEM_SHAPES`, `PHASES`, `RUNNERS`,
  `_account_meter`, `_in_shape`, `_rows_24h`, `account_room`, `capture`,
  `envelope_facts`, `flag_on`, `install_counters`, `load`, `main_async`,
  `phase_purchases` and `phase_read`;
- added, 17: the route-(a) loader and module, the landing template, the
  switch's state, and Person A's line;
- removed, 6: the raise path's constants and functions.

**The items:**
- **a. `connections_read` (Person A).** The shipped `linkedin_connections` at
  its own maximum row count. It is 2 loads, and `PHASES` carries 2.
  - Its rows are read from the envelope's `results`, which lesson 38 found
    and R7a0 pins.
  - ~~Every row goes to live17's gitignored match file and nowhere else.~~
    **CORRECTED (23.2):** false as built. r7's record ALSO kept every row,
    as keyed shapes beside the session's shape key: review17c's I3 recovered
    100 of 100 in every class. r7b keeps the row count only, and writes no
    match file (23.3).
  - The match follows the AMENDED rule:
    - CONFIRMED only when exactly one row's name equals her key's name after
      case, diacritic and spacing folding, and no other row is near it;
    - NOT CONFIRMED on two or more exact, on none, or on a near match only;
    - rule (b) is vacuous: no address on record is read.
  - ~~The record keeps rows read, exact and near counts, the verdict and a
    hash prefix.~~ **CORRECTED (23.2, 23.5):** r7's record also kept the
    rows as keyed shapes (above), and its "hash prefix" was an unkeyed
    digest of her address. r7b records the counts, closed words and the
    verdict only, with no digest of anything.
- **b. P N32 and P P14 write NO skeleton** (review16's finding A). P P14
  keeps only its one switch's on/off state: never a per-option `checked`, and
  never a `selected_index`. A row of switches is withheld whole.
- **c. No expiry or window check reads the local clock** (finding B). The
  only ones were the raise's. The meter's instant is aware UTC.
- **d. The raise path is DROPPED** (finding C). `flag_on` takes no argument,
  a window item is no item, and the cap is 40. A hand-written flag carrying
  60 changes nothing.
- **e. A capture records the landed and asked addresses as path templates.**
  Route words are kept, and every other segment is written `<segment>`. So
  "SERVED, same depth, different url" (J 175, and session 16's five `/m/`
  pages) can be checked against the admitted family.
- **f. `metered_goto` refuses a load while a STOP-ALL is pending** (finding
  F). A tool that retries after a raised navigation makes no second load.
- **g. The envelope facts withhold every dict key that is not a field
  name** (finding G), by `reduce_envelope`'s own rule. They count what they
  withhold.
- **h. The runner never sets HOME or USERPROFILE.** It was verified absent
  in r6 and r7, by AST. A mutant that sets HOME turns the check red.
- **The close (the lead's ruling 1).** `close_chrome_s14c_r7.py`
  (`7e76180884696e92`) has no profile argument.
  - It reads the runner's own `DEDICATED_PROFILE` by AST, from that
    constant's literal parts. It never imports the runner.
  - A runner without the constant is a refusal before anything is judged.
  - The runner's own attach judge still loads the pinned
    `close_chrome_s14b.py`. Its `judged` is the same code.

### 22.4 Red first (VERIFIED, check mode)

**Item b, on review16's own `q6_capture.py`:**
- r6: 17 of 22. N3 (the brand), N4, both A3 and A4 read red.
- r7: 22 of 22.

**Slice r7 of the r7 gate** (`gate_checks_s14c_r7.py`, `ccf2c948084ca02c`).
Every name, headline, address and id in it is synthetic, and it uses its own
key file.

| check | what it asks | r6 | r7 |
|---|---|---|---|
| RA1, RA2 | the runner lists no folder and moves no file; lane_fs does both | **red** | pass |
| R7c | no comparison reads the local clock; the meter's instant is aware | **red** | pass |
| R7d1 to R7d4 | a window item refused before contact; a hand-written 60 is 40; the raise's names gone; no window item | **red** | pass |
| R7e1, R7e2 | the template keeps route words only; a capture records both templates | **red** | pass |
| R7f | after a raise inside a tool, its next load is refused | **red** | pass |
| R7g | the facts withhold keys that are no field names | **red** | pass |
| R7h | control: the runner never sets HOME or USERPROFILE | pass | pass |
| R7a0 | control: the shipped rows come under `results`, each with a profile address | pass | pass |
| R7a1 to R7a10 | Person A's line: declared, the key reader, folding, the match words, the amended rule, end to end, a refusal, not admitted, no key, rule (b) vacuous | **red** | pass |

- r6 passes 2 of 23, the controls. The first r7 build passes 19 of 23: the
  amended rule's four checks read red on it (R7a4, R7a5, R7a6, R7a10). r7
  passes 23 of 23.
- **The close** (`s17/close_r7_checks.py`, on throwaway Chromiums, ports
  9339 and 9340): `close_chrome_s14b.py` passes 0 of 5, and
  `close_chrome_s14c_r7.py` 5 of 5:
  - K1: a profile on the command line is refused;
  - K2: the runner's constant is present, and the same for r6 and r7;
  - K3: the close works on a fake, by Browser.close;
  - K4: another profile is refused, and its browser runs on;
  - K5: a runner without the constant is refused.
- **Thirteen mutants of r7** (`s17/mutants_r7.py`) were each caught by their
  named check:
  - the one-word entry as a whole word;
  - the rows from the refusal's key;
  - a name in the record;
  - an exact match confirming with a near one beside it;
  - a keyword to the tool;
  - a load while a stop is pending;
  - non-field keys written;
  - HOME set;
  - a skeleton written anyway (q6's N3, N4 and A3);
  - every segment kept;
  - flag_on's items taken again;
  - a folder listed in the runner;
  - a local-clock comparison.
- **Named differences in the r7 gate:**
  - slice r6's raise checks are one check that the raise is gone;
  - R6g expects NO skeleton on r7;
  - each case starts with no stop pending, as a new call's process does.
    Slice r5's R5z1 and R5z2 had run several calls' loads in one case, which
    r7's item f now refuses after the first stop (lesson 40).

### 22.5 Person A: the 2026-10-10 record is NOT her (VERIFIED by hash; accepted)

`s17/person_a_vs_1010.py` read the gitignored key and its two backups:
- the class holds 10 entries now, and 8 in the state before 11-28 (that
  backup's file time is 2026-09-28);
- her two entries are at positions 8 and 9, and neither is in the state from
  before 11-28;
- position 6 is the entry session 7 searched for the 10-10 target, as its
  record says (its digest is not recorded: a hash of a name can be
  reversed from a list of names);
  - it is the same entry in the state from before 11-28;
  - it equals neither of hers;
  - it shares 0 normalized words with her 2.

So no record of the 10-10 connection can be her address. The lead amended
rule (b) on this result (22 THE ORDERS).

**The lead's ruling on the amended rule's reading** (`_TEAM_LEAD_R7_RULINGS.md`,
19:40, acked 19:53:58): the SAFE reading stands. One exact match with a near
one beside it is NOT CONFIRMED, since a near match is a candidate. CONFIRMED
needs exactly one exact match and zero near ones, as r7 builds it.

### 22.6 The master merge, and r7 installed

**THE ORDER:** `_TEAM_LEAD_BUILD32_LANDED.md` (19:52, acked 19:53:58).
build32 has landed, and master is `63bebf44`: build32's five read tools,
build31b and bank15.

- **The merge:** origin/master, ONCE, with a merge commit. No file of this
  lane's work conflicted. The record's work in progress stayed in the tree
  through it. This branch's own `RULINGS.md` regeneration was set aside
  first, and is regenerated after it. No other merge follows for bank15's
  rulings round.
- **The install,** on the lead's ruling (`_TEAM_LEAD_R7_RULINGS.md`, item 2:
  no other version is under review now):
  - `runner_s14c.py` is r7 (`ee4f03a387d33976`), and `gate_checks_s14c.py`
    is the r7 gate (`ccf2c948084ca02c`);
  - r6 stays under its own names: `runner_s14c_r6.py` (`1f002649657f5f9b`)
    and `gate_checks_s14c_r6.py` (`7405e149b09342c8`).

### 22.7 Every check set, re-certified on the installed r7 and the merged tree

Check mode, 19:55 to 20:00, in waves of at most four:

| set | r7 |
|---|---|
| the gate, slices main, phase, r1, r2 | 31 of 31; 20 of 20; 16 of 16; 16 of 16 |
| the gate, slices c14, q29, r5, r6, r7 | 30 of 30; 13 of 13; 34 of 34; 10 of 10; 23 of 23 |
| the close set | 31 of 31 (red class 24 of 24, controls 7 of 7) |
| K5 to K7 | 5 of 5 |
| the table checks | red class 3 of 3, control 1 of 1, and K9's code 6 of 6 |
| the tabs checks | 18 of 18 |
| the entry refusals | 17 of 20 as named; the same 3 as 20.3 read the E5 veto by `s16/entry_e5_s16.py` |
| review16's `q6_capture.py` | 22 of 22 |
| the r7 close's checks | 5 of 5 |

- live17's ledger, proof, tallies and last press are identical by sha256 to
  their preserved copy, so no check changed any of them.
- **The run-time census on the merged tree** (q6's Q8): 125 modules (120 in
  the worktree, 2 of the runner's, 3 of the skill's). The ones not in r6's
  pins are `lane_fs_s14c.py`, build31b's AI-generation ledger, and build32's
  markup tree and recommendation cards. The session-17 pins take them all
  (22.9).

### 22.8 The plan for session 17 (live17 continued; at 40)

**The budget.** At the GO, after about 05:32 on 11-30, the account reads 0.
live17 holds 23 of its 40 loads, so it has 17 left. That makes the room
min(40, 17) = 17.
- At least 20 s apart, 3 a call. **Searches: 0.** R5's sub-caps do not bind:
  0 /in/ loads.
- No line needs E5.
- **NOT in session 17,** as the lead ruled: a fire queue for build32's five
  new tools. That is r8, with its own review.

| order | phase | rows | most loads | why |
|---|---|---|---|---|
| 1 | `connections_read` | Person A (item 1's resolve) | 2 | the amended rule: exactly one exact match and no near one |
| 2 | `ads_by_age` | P P14 (its capture) | 1 | no skeleton, its one switch's on/off only |
| 3 | `learning_saved` | J 175 | 1 | ONE landing and capture, the landed address recorded as r7's template (bank15's LANDING-UNRECORDED-IS-INCONCLUSIVE) |
| 4 | `followers_list` | N 44, P L2b | 3 | his feed, the list, his feed: the canonical-link bar read where r6's walker reads `member.link` |
| 5 | `purchases` | P N32 (its capture) | 1 | no skeleton, the payment kind only; the likeliest stop, so late |
| 6 to 10 | `ads_connections`, `ads_inferred_location`, `ads_beyond_linkedin`, `ads_personalization`, `data_activity` | session 16's five `/m/` captures | 5 | each landing again, now recorded as a template, to check "same depth, different url" against the admitted family |

- **The total: at most 13 loads and 0 searches.** That leaves 4 of the 17
  unused. Nothing is padded.
- **The order:** value first, and the likeliest stop late. The landing
  re-captures (6 to 10) are the tail, which drops if the sitting stops.
- **No other existing phase banks a row unchanged** (DERIVED:
  `s17/unfired_by_phase.py` crossed the census's COVERED-UNFIRED READ rows
  with the runner's phases and read lines). Its 12 candidates fall into
  three kinds:
  - N 44 and P L2b, which are in the plan;
  - rows whose text only names a tool as a gate or a sibling: N 9, N 13;
  - rows whose last fire's own result stands until a new target or reader
    exists, or which build32's new tools serve: N 33, N 102 and N 181 (their
    session-15 fires), and N 162, N 165, N 175, N 177 and N 197 (the groups
    root).
- **Around the phases**, as session 16's, with two changes:
  - each phase and C1's checker run by their literal paths, never through
    a wrapper (lesson 39);
  - the close is `close_chrome_s14c_r7.py --port 9224 --pid <pid>`, with no
    profile on the command line.
- **The exit rules** stand: exit 0 or 2 goes on; exit 1, 3 or 4 ends the
  session. C1's exit 4, any `browser_unavailable` envelope, and any friction
  signal also end it. A friction signal is STOP-ALL, and the orchestrator is
  told at once.

### 22.9 The session-17 pins

The pins are written AFTER the commit that adds this section, so they name
it. `pins_s14c_r7.py` writes them into `live17/pins.json`, and keeps r6's
beside them. `verify_pins_s14c_r7.py` reads them. They cover:
- the installed runner (r7);
- the tracked files it rests on;
- the r7 kit by file, 21 of them, `lane_fs_s14c.py` and the r7 close among
  them;
- the import closure, by `closure_s14c_r5.py`, the run-time calls included.

Rank 71's items file is no longer pinned, as no line of session 17 uses it.
The verifier is shown failing on a demo pins file before the READY, and its
result is in the READY message.

### 22.10 READY, and THE HEAD

**THE HEAD** is the commit that adds 22.6 to 22.10, on top of the merge of
master `63bebf44`. It holds the record and the derived views regenerated by
their scripts. The views reach a fixed point, and `census_completion
--check` holds every pin. The runner and its kit are gitignored. After it:
- the pins name THE HEAD (22.9);
- lane CI runs on it, read by sha, the full matrix too.

The ids are in the READY message, with the delta note's addendum (in
`s17/notes/`). **HOLD** for review16 and the GO.

## 23. Session 17, PHASE A (offline): r7b, from both reviews

Everything here is offline: nothing loaded, 9224 untouched, the flag never
raised. Every command ran in this worktree, and every script the consent hook
judges was run by its literal path.

**THE ORDERS**, each read whole, copied to `s17/notes/`, and deleted as the
ack:
- `_TEAM_LEAD_R7B.md` (21:01, acked 21:03:22): ONE r7b round, from
  review16's warm re-check (GO-ABLE ONLY WITH C1 to C7) and review17c's cold
  review (MISSING, M1 to M3 blocking). No sitting runs on r7 as installed.
  - Blocking: M1 (= C1), the record keeps the row count only; M2, this
    record's line 5456 carried an unkeyed digest of a third party's name, so
    the branch is rewritten until no commit holds it; M3, nothing deleted the
    match file.
  - Also C2, N1, N3, N4, N5 and N8, each red first.
  - N2, N6 and N7 go to r8's residual list (23.10). C3 to C7 go into the GO
    (23.11).
- `_TEAM_LEAD_M2_PUSH.md` (21:15, acked 21:15:34): the rewrite and its proof
  ACCEPTED. RULED (A): merge master `92f1d6cf` (bank15, landed) once, then
  the forced push. This supersedes the build32 note's "do not merge again
  for bank15".
- `_TEAM_LEAD_N4_RULED.md` (21:29, acked 21:52:16):
  - N4 is RULED in its GENERAL reading, as built (23.4);
  - `connections_read` stays in session 17 as an informational read, counts
    only, and it is also the shipped tool's live proof;
  - confirmation moves to a link he gives, checked by machine in r8;
  - the identity key is not a consent-hook target.

### 23.1 M2: the branch rewritten, and no commit holds the digest (VERIFIED)

- **What it was.** 22.5's first copy cited the key entry at position 6 by the
  first 12 hex of an unkeyed sha256 of that entry, a real person's name
  (review17c's I8: `operator_named_live_targets` 6, and `measurement_needles`
  0). A 12-hex prefix of a name reverses from a list of names: review17c's I4
  ran about 395,000 candidates a second on one core. It was pushed on the ci
  ref. Master never held it.
- **The rewrite**, with no interactive rebase:
  1. the branch was reset softly to the merge of master `63bebf44`, the
     commit before the one that added it;
  2. 22.5's line was given words instead (`s17/m2_scrub.py`, which prints
     counts only);
  3. the READY commit was made again with the same message;
  4. master `92f1d6cf` was merged once, on the lead's ruling (A). The one
     conflict, the derived blocker map, was regenerated;
  5. the ci ref was force-pushed through `lane_ci.py push`, which swept 1558
     blobs against 236 needles with 0 hits. The remote ref was read back by
     `gh api`.
- **The proof**, in counts only, the token never printed:
  - `git log -S<the token>` reads 0 commits on the branch, on master..branch
    and on master;
  - 0 tracked files hold it;
  - after the push, no local ref contains the old head.
- **review17c's I8 over the diff against master.** `s17/i8_diff.py` feeds
  I8's digests the added lines, the whole files touched and the commit
  messages. It prints places, classes and forms, never a token.
  - It read RED on the head as first pushed: 4 hits, all on line 5456 (the
    two classes, raw form).
  - It read 0 on the rewritten head and on the merged head.
- **As a census over all 1501 tracked files** (1,308,545 lines, 348,934 hex
  tokens): 0.
- **Residuals, the orchestrator's:**
  - GitHub still serves the old head by its sha after a forced push (memory
    `retained-objects-survive-force-push`). The repo is made private at
    tonight's stop step, by his "ur choice".
  - The lane's 19:2x message to the lead also carried the token. The lead
    scrubbed it from the answers file at 21:0x.

### 23.2 M1: the record keeps the row count only (VERIFIED, red first)

- **The defect.** r7's `_tool_record` kept `reduce_envelope(got)`. That held
  every row's name, headline, link and member id as a shape keyed by the
  session's shape key, which sits in the same folder. review17c's I3
  recovered 100 of 100 in every class. 22.3's two lines that said otherwise
  are corrected in place.
- **The fix.** r7b records `_counts_only(got, rows)`: `results` as the number
  of rows read, and a refusal's `rows` list as its length.
- **Red first:**
  - **I3** (`q_conn_trace.py`, unchanged):
    - on r7, the record gave up 100 of 100 in each of 4 classes, and the
      printed lines held 1 unkeyed link;
    - on its `mut_drop` mutant, the record gave up 0, while the match file
      still held 100 verbatim;
    - on r7b, it found 0 verbatim, 0 keyed and 0 unkeyed in every file and
      the printed lines, and no match file.
  - **Slice r7b:** R7bM1 (on r7: plain 0, keyed 12 of 13; on r7b: 0 and 0,
    with `results` an int), and R7bM1b (a refusal's rows).

### 23.3 M3: no match file, and her link to the key on CONFIRMED only (VERIFIED, red first)

- **No match file is written.** The rows stay in memory, as nothing reads them
  once the verdict is made.
  - One left by an earlier run is deleted at the phase's start. A folder or a
    link under that name refuses before any load.
  - It is deleted again before the phase returns, on every path.
- **On CONFIRMED only,** her canonical link, and nothing else, is appended to
  the identity key's `operator_named_live_targets`. This goes through
  `lane_fs.add_listed_value`, in route (a)'s module, which names no profile.
  - The key is written whole and atomically, with its format kept: two-space
    indent, non-ASCII kept, CRLF kept.
  - The write is refused if the new text would change anything but that one
    value.
  - A dry run over the real key, with nothing written, went from 211 lines to
    212, with 1 line changed.
  - On any other verdict nothing is written.
  - **It is dormant in session 17:** `_whole_list_proven` is False (23.4), so
    no verdict confirms.
- **The preservation.** `preserve_session_s14c.py <session> <name>` copies the
  worktree's `_state/<session>` to the main checkout's
  `_state/preserved/<name>`, through `lane_fs.preserve_session`:
  - the match file is left out at any depth;
  - no link or junction is followed;
  - an existing destination is refused;
  - each copy is checked by sha256.
- **Red first:**
  - R7bM3a: a planted file is gone after the phase on 5 paths, and the phase
    makes 0 file writes, by AST. On r7, the file was present on every path.
  - R7bM3b: the key is appended once, then reads "already present", and it
    stays byte for byte on 6 NOT CONFIRMED paths. On r7, it was never
    appended.
  - R7bM3c: after a fake CONFIRMED run, the session folder holds no match
    file, so even the r7-era whole copy lacks it.
  - `s17/preserve_r7b_checks.py`: 0 of 5 on r7's `lane_fs`, and 5 of 5 on
    the installed one (P4 on a real junction).
- live17 holds no match file now, and neither preserved live17 copy does
  (booleans only).

### 23.4 N4: CONFIRMED needs her uniqueness PROVABLE (RULED, general reading; VERIFIED, red first)

- **The finding** (the lane's, 21:2x): a page-1 read cannot prove she is his
  only namesake, capped or not.
  - `_read_connection_rows` harvests the anchors already rendered, with no
    scroll (DERIVED: code).
  - The page draws about 10 of his newest connections on its first render,
    while he has more (VERIFIED: `2026-09-23-live-lane-session-1.md`, 10 rows
    there; 9 on 10-10).
  - So the shipped `capped` (more than 100 found) cannot fire on this page,
    and neither can "rows equal to the limit".
- **As built and ruled,** in this order, each in its own words:
  1. capped (the tool's flag, or rows equal to the limit): "capped:
     uniqueness unprovable", before anything else;
  2. the name rules, as in r7;
  3. then, where one exact match stands alone: unparsed rows, "unparsed rows:
     uniqueness unprovable" (review17c's N4 names them);
  4. then "page 1 is not shown to be his whole list: uniqueness unprovable",
     unless `_whole_list_proven` says otherwise.
- In r7b `_whole_list_proven` is always False, so session 17's read is
  informational, counts only.
- **Red first:**
  - R7bN4, pure: on r7, the no-proof case read CONFIRMED, and the new
    arguments raised a TypeError.
  - R7bN4b, end to end: 100 rows with one exact match, no proof, and unparsed
    rows, with the key unwritten.

### 23.5 N5, N8, C2, N1 and N3 (VERIFIED, red first)

- **N5:** the fold is case, diacritics and spacing only.
  - It casefolds, then applies NFD (never a compatibility fold), drops
    combining marks, and makes each run of whitespace one space.
  - Digits, emoji, punctuation, a superscript digit and a full-width letter
    stay, so none reads EXACT. Each reads near, which never confirms.
  - R7bN5: on r7, all seven folded to her form and read EXACT, five of them
    names that are not hers.
- **N8:** no digest of anything is recorded or printed. One line prints the
  verdict, its words and the counts. R7bN8: on r7, the record held the
  unkeyed address digest, and no such line was printed.
- **C2:** `my-library`, `saved`, `in-progress`, `collections` and
  `learning-history` are route words, so J 175's four tabs give four
  templates. R7bC2: on r7, all four read
  `/learning/me/<segment>/<segment>/`.
- **N1, in the close and the attach:** `close_chrome_s14c_r7b.py` refuses a
  command line that mentions the user-data-dir switch, or the debugging-port
  switch, more than once.
  - A mention counts after `--`, `-` or `/`, in any case.
  - One mention in any quoting is accepted.
  - The runner's attach judge is that module's. r7's was
    `close_chrome_s14b.py`'s.
- **N3:** the close holds a handle on the PID from before the first judge to
  the end, so the number cannot pass to another process. Before any kill it
  reads the process again, and refuses unless:
  - the image, the creation time and the command line are the same;
  - the dedicated profile stands alone;
  - the handle's own creation time is unchanged.
- **Red first:** R7bN1 (slice r7b), and `s17/close_r7b_checks.py`: 5 of 9 on
  the r7 close (K6, K6b, K7 and K8 red), and 9 of 9 on the r7b close.
- **A measurement** (VERIFIED-BY-INSTRUMENT: K6, one launch of Playwright's
  bundled Chromium, headless): with two user-data-dir switches, the FIRST
  folder received the profile's files and the LAST none.
  - review17c's recalled premise, that the last wins, does not hold on this
    build.
  - N1's refusal does not depend on which one wins.

### 23.6 Mutants: 21 of 21 caught (VERIFIED)

`s17/mutants_r7b.py` ran 15 mutants of the runner against slice r7b, and 6
of the close against the close checks. Each turned its named check red.
Among them:
- the rows kept in the record;
- nothing deleting the match file;
- her link written whenever one exact row stands;
- each N4 refusal dropped;
- r7's fold, and a compatibility fold;
- the digest back;
- the route words gone;
- the s14b attach judge;
- a `--`-only count, and a repeated switch accepted;
- each of the second reading's comparisons dropped;
- the hold taken after the first read.

### 23.7 r7b installed, and every check set re-certified

- **The build.** `patch_s14c_r7b.py` built r7b beside the kit with 7
  anchored edits on r7. It was then installed:
  - `runner_s14c.py` and `runner_s14c_r7b.py` are r7b;
  - r7 is kept as `runner_s14c_r7.py`, and its gate as
    `gate_checks_s14c_r7.py`;
  - `lane_fs_s14c.py` gained three functions, its two others unchanged by
    AST, and r7's copy is kept as `lane_fs_s14c_r7.py`.
- **The r7b gate** (`s17/make_gate_r7b.py`) adds slice r7b (11 checks) and
  five named differences in slice r7:
  - R7a3, the narrow fold;
  - R7a5, the whole-list proof given, and no digest;
  - R7a6 to R7a8, no match file.
  - On r7: slice r7b 0 of 11, slice r7 18 of 23. On r7b: 11 of 11 and 23 of
    23.
- **The tabs checks needed one named difference** (`tabs_checks_s14c_r7b.py`).
  The r7b judge reads through `read_process`, which the old file does not
  fake.
  - Run anyway, the old file read 11 of 18 on r7b, after a read-only OS
    query for a synthetic PID.
  - The new file reads 18 of 18 on r7 and on r7b.
- **Re-certified on the installed r7b**, in check mode, 21:57 to 22:03:

| set | r7b |
|---|---|
| the gate, slices main, phase, r1, r2 | 31 of 31; 20 of 20; 16 of 16; 16 of 16 |
| the gate, slices c14, q29, r5, r6, r7, r7b | 30 of 30; 13 of 13; 34 of 34; 10 of 10; 23 of 23; 11 of 11 |
| the close set | 31 of 31 (red class 24 of 24, controls 7 of 7) |
| K5 to K7 | 5 of 5 |
| the table checks | red class 3 of 3, control 1 of 1 |
| the tabs checks (r7b) | 18 of 18 |
| the entry refusals | 17 of 20 as named; the same 3 as 20.3 read the E5 veto by `s16/entry_e5_s16.py` (3 of 3) |
| review16's `q6_capture.py` | 22 of 22 |
| review17c's I3 | 0 verbatim, 0 keyed, 0 unkeyed; no match file |
| the preservation checks | 5 of 5 |
| the r7b close's checks | 9 of 9 |

### 23.8 The pins (r7b)

- **What writes and checks them.** `pins_s14c_r7b.py` writes `live17/pins.json`
  after the commit that adds this section, and keeps r7's beside them.
  `verify_pins_s14c_r7b.py` is the check. It also reads False on any pins
  file that is not r7b's.
- **What they cover:**
  - the installed runner;
  - the tracked files it rests on;
  - the r7b kit by file, 27 of them, the r7b close and the preservation tool
    among them;
  - the import closure, 125 modules.
- **The verifier, shown failing on a demo pins file:**
  - ALL-MATCH True on the demo;
  - False on a copy with one kit hash replaced, naming `lane_fs_s14c.py`;
  - r7's verifier reads False on r7b's pins (the close);
  - r7b's verifier reads False on r7's pins, by eight keys.

### 23.9 The plan for session 17: unchanged

The plan keeps 22.8's 10 lines and at most 13 loads.
- Line 1, `connections_read`, is informational under N4's ruling: its verdict
  cannot be CONFIRMED, and it records counts only.
- Line 3, J 175, now names its landing (C2).

### 23.10 r8's residual list, named

- **N2** (latent): the close's AST reader skips a later top-level
  reassignment it cannot evaluate, and the earlier value stands. The
  installed runner assigns each of its three names once.
- **N6** (latent): Indic and kana folds merge different names. Both of her
  key forms are pure ASCII.
- **N7** (latent): `lane_fs.session_ledgers` follows a junction named
  `live*` out of its root. The real root holds none.
- **N1's third copy** (latent): `os_check.ps1`'s judge still reads the first
  user-data-dir switch. The r7b attach judge refuses a repeated one at
  `tabs_check`, before load 1 (DERIVED).
- **A template can print an identifier equal to a route word** (latent).
  `path_template` keeps any segment that is a route word, wherever it stands,
  so a member or company segment equal to one would print verbatim. Masking
  by position would close it: after `/in/`, `/company/`, `/school/`,
  `/showcase/` and `/groups/`.
- **`PERSON_A_SHAS`:** unkeyed 12-hex digests of her two key forms, in
  gitignored kit files only (review17c's N8). They never entered a tracked
  file, and I8 in the identity gate would refuse them if they did.
- **I8 belongs in the identity gate** (review17c's suggestion): a tracked
  token that is a digest of a key value would be refused at commit time.
- **The machine check of the link he gives** (the lead's 21:3x ruling): his
  link to her profile page, checked for the 1st-degree badge and an exact
  name equality, in 1 load of another member's profile page.

### 23.11 What the GO carries (review16's C3 to C7, as the lead assigned them)

- **C3:** the pin check is `verify_pins_s14c_r7b.py`, by its literal path.
- **C4:** C1(b)'s checker runs after every call, by its literal path, with its
  hash checked first.
- **C5:** `connections_read` exits 2, and the plan goes on, on any of:
  - a refusal;
  - a moved or unreadable badge;
  - rows read off the address.

  Whether a moved badge ends the sitting is the GO's word.
- **C6:** the account is re-read at the GO.
- **C7:** every command runs by its literal path. The close is
  `close_chrome_s14c_r7b.py --port 9224 --pid <pid>`, and the session folder
  is preserved by `preserve_session_s14c.py live17 <name>`.

### 23.12 READY, and THE HEAD

**THE HEAD** is the commit after the one that adds 23, on top of the merge of
master `92f1d6cf`. The commit that added 23 failed lane CI once: the identity
test read one phrase of 23.10 as a member slug (an address segment after
`/in/` with no space). It is reworded. The head holds the record, its two
corrections in 22.3, and the derived views regenerated by their scripts. The
runner and its kit are gitignored. After it:
- the pins name THE HEAD (23.8);
- lane CI runs on it, read by sha, the full matrix too.

The ids are in the READY message, with the r7b delta note (in `s17/notes/`).
**HOLD** for both reviewers' warm re-check and the GO.

## 24. Live session 17, the run (2026-11-30, unattended, on a quiet box)

**Run by `live14b`** on r7b, with the live17 pins of 22:21:20 (head
`6264196e`), in live17, continued. Nobody was at the window. No pinned file
was edited during the sitting, and every command ran in this worktree.

**THE GO** (`_TEAM_LEAD_GO.md`, 23:57 IST, 106 lines, sha256 first 8
`bd402f65`). It was read whole at 23:58 and copied to the runner's gitignored
notes folder. It was untracked, so it was deleted there and then (23:58:37),
and no commit carries its delete.
- **The reviews:** review16 read GO-ABLE ONLY WITH C3 to C7; review17c read
  MISSING, non-blocking only (M1 to M3 CLOSED).
- **What bound the run:**
  - C3: the pin check is `verify_pins_s14c_r7b.py`, its own hash checked
    first;
  - C4: C1(b)'s checker runs after every call;
  - C5: a moved badge exits 2 and the plan goes on;
  - C6: the account is re-read, and no load starts before 23:55:18;
  - C7: literal paths throughout;
  - review17c's N9: exactly one listener on 9224 at `tabs_check` and
    `attach_check`, or a stop before load 1;
  - the cap is the default 40, `flag_on` takes no argument, and the first
    status line must read "of 40";
  - the plan is at most 13 loads, 0 searches and 0 /in/, and the five `/m/`
    lines are the tail.

**Under the P2 hook, live** (the first sitting since it went live at 18:38 on
11-29):
- Every command named the interpreter and the script by their literal paths.
- The session's environment was set by an `export` before the command, never
  by a prefix, a wrapper or a variable.
- The hook allowed every call: the verifier, `os_check.ps1`, the main
  checkout's `start_chrome.ps1`, the runner, the harness's `attach_check`, the
  r7b close, and the preservation.
- There was no deny in the sitting.

**BEFORE CHROME** (00:01 to 00:02:33, VERIFIED):
- **The box:** CPU 6%, and no test or lane process. The python and node
  processes were the MCP servers started that morning. No
  `LIVE_SESSION_ON`, and no driver lock.
- **The hashes:** the verifier read `d04863a5`, live17's pins `954812af`, and
  the checker `a40a8f52`, each as named.
- **00:02:11:** `verify_pins_s14c_r7b.py` read ALL-MATCH True, every key, 125
  closure modules.
- **00:02:22, the account:**
  - read through the pinned runner, it held **23 of 40** in the trailing 12
    h;
  - this lane's own parse of the store also read 23 (105 lines, the newest
    17:31:37; the first 12 age out from 03:27:40 to 03:32:40);
  - live17 held 23 rows;
  - so the room was min(40 - 23, 40 - 23) = 17.
- **00:02:33:** `os_check` read 9224 down, 0 clients, no Chrome on the
  profile, no lock and no flag.

**THE START** (0 loads, VERIFIED):
- **00:02:45:** the CPU sampler started, bounded at 1,500 s.
- **00:02:45:** the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`:
  - outcome `started`;
  - `exit_type` Normal before and after;
  - the startup setting absent, and 0 startup pages.
- **00:02:58:** `os_check` read one listener, the dedicated profile's browser,
  0 clients and no flag.
- **00:03:09:** `flag_on`, with no argument: "the live-session flag is
  raised".
- **00:03:29, the runner's own reading:** "account ledger 23 of 40". This
  lane's own count was 23, and the room was 17.
- **00:03:42:** `tabs_check`, exit 0: 1 page, 0 on LinkedIn, 1 blank, the
  dedicated browser, and **1 listener** (N9).
- **00:03:57:** `attach_check --only attach_check`, PASS, `[0, 1, 0]`, 0
  loads.

### 24.1 The run log, every call

The runner's folder keeps `s17/out/run_log_s17.txt`, written as each call
ended.

| start | end | call | exit | C1 |
|---|---|---|---|---|
| 00:02:11 | 00:02:13 | `verify_pins_s14c_r7b.py` | 0 | |
| 00:02:31 | 00:02:33 | `os_check` | 0 | |
| 00:02:45 | 00:02:49 | `start_chrome.ps1 -RefuseSessionRestore` | 0 | |
| 00:02:56 | 00:02:58 | `os_check` | 0 | |
| 00:03:07 | 00:03:09 | `flag_on` | 0 | |
| 00:03:27 | 00:03:29 | the account after `flag_on` | 0 | |
| 00:03:38 | 00:03:42 | `tabs_check` | 0 | |
| 00:03:53 | 00:03:57 | `attach_check --only attach_check` | 0 | |
| 00:04:26 | 00:05:10 | 1 `connections_read` (informational) | 0 | 0, clean |
| 00:05:27 | 00:05:37 | 2 `ads_by_age` (P P14) | 0 | 0, clean |
| 00:05:52 | 00:06:03 | 3 `learning_saved` (J 175) | 0 | 0, clean |
| 00:06:24 | 00:07:41 | 4 `followers_list` (N 44, P L2b) | 0 | 0, clean |
| 00:07:54 | 00:08:11 | 5 `purchases` (P N32) | 0 | 0, clean |
| 00:09:09 | 00:09:19 | 6 `ads_connections` (P P10) | 0 | 0, clean |
| 00:09:32 | 00:09:43 | 7 `ads_inferred_location` (P P11) | 0 | 0, clean |
| 00:09:57 | 00:10:07 | 8 `ads_beyond_linkedin` (P P12) | 0 | 0, clean |
| 00:10:20 | 00:10:31 | 9 `ads_personalization` (P P13) | 0 | 0, clean |
| | | 10 `data_activity` (J 87): NOT RUN (24.3) | | |
| 00:10:46 | 00:10:48 | `os_check` | 0 | |
| 00:10:55 | 00:10:58 | `close_chrome_s14c_r7b.py --port 9224 --pid <pid>` | 0 | |
| 00:11:09 | 00:11:11 | `flag_off` | 0 | |
| 00:11:11 | 00:11:12 | `os_check` | 0 | |
| 00:11:26 | 00:11:27 | `preserve_session_s14c.py live17 live17-s17-2026-11-30` | 0 | |

The calls ran in the ruled order. No `browser_unavailable` envelope, no
`navigation_raised` and no friction signal was met.

### 24.2 The loads, each with its status and health

| load | IST | line | surface | class | status | health |
|---|---|---|---|---|---|---|
| 24 | 00:04:40 | `connections_read` | feed | pages | 200 | clean |
| 25 | 00:05:08 | `connections_read` | mynetwork | pages | 200 | clean |
| 26 | 00:05:34 | `ads_by_age` | mypreferences | pages | 200 | clean |
| 27 | 00:05:59 | `learning_saved` | learning | pages | 200 | clean |
| 28 | 00:06:38 | `followers_feed_before` | feed | pages | 200 | clean |
| 29 | 00:07:08 | `followers_list` | mynetwork | pages | 200 | clean |
| 30 | 00:07:38 | `followers_feed_after` | feed | pages | 200 | clean |
| 31 | 00:08:07 | `purchases` | manage | pages | 200 | clean |
| 32 | 00:08:11 | `purchases_late_press_loaded_a_document` | press | (none) | (none) | (none: counted by hand) |
| 33 | 00:09:16 | `ads_connections` | mypreferences | pages | 200 | clean |
| 34 | 00:09:39 | `ads_inferred_location` | mypreferences | pages | 200 | clean |
| 35 | 00:10:03 | `ads_beyond_linkedin` | mypreferences | pages | 200 | clean |
| 36 | 00:10:27 | `ads_personalization` | mypreferences | pages | 200 | clean |

- **The total: 13 loads, 0 searches, 0 /in/.** The account went from 23 to 36
  of 40, and live17 from 23 to 36 of 40.
- Each load was at least 20 s after the one before, except load 32, which no
  call made.
- **Load 32 is a document the purchases page loaded after its landing,** 4 s
  later, with no press: the tallies read 0 presses.
  - The runner counted it by hand, under its late-document key.
  - The landing's address had gained a query (24.3).
  - C1 read the call clean.
- **CPU across the loads** (00:04:26 to 00:10:31, 353 one-second samples):
  mean 15%, max 64%, 0 samples over 80.

### 24.3 What each line showed (closed words, counts and templates only)

- **1, `connections_read`** (informational, as ruled):
  - **NOT CONFIRMED, "page 1 is not shown to be his whole list: uniqueness
    unprovable"**: rows read 9, exact 1, near 0;
  - on the admitted address, `count` 9, `page_had` 9, not capped, 0 unparsed;
  - the badge 0 before and 0 after, so not moved;
  - `key_write` null, `match_file` absent: no file of rows was written;
  - the record's `results` is 9, a count, and it holds no digest;
  - the shipped tool's live proof: 2 loads, its own badge gate, its rows from
    `results`.
- **2, `ads_by_age`** (P P14):
  - asked `/mypreferences/m/settings/ads-by-age/`, landed
    `/mypreferences/d/settings/ads-by-age` (SERVED, same depth, different
    url);
  - one switch, read **on**, and nothing else of the page;
  - no skeleton written.
- **3, `learning_saved`** (J 175):
  - asked `/learning/me/my-library/saved/`, landed
    `/learning/me/my-library/saved`. **The landing names its tab** (C2).
  - The page drew his library's tabs (`collections`, `in-progress`, `saved`)
    among its paths, 0 controls, and the words "My Library", "Course" and "Add
    to collection".
  - The skeleton is kept.
- **4, `followers_list`** (N 44, P L2b): 3 loads (his feed, the list, his
  feed).
  - The list was readable: **19 rows, every link canonical**.
  - The invitation badge around the list's first load was unchanged.
  - The two feed loads' skeletons are kept, their raw withheld by the people
    gate.
- **5, `purchases`** (P N32):
  - asked `/manage/purchases-payments/purchases/`, landed
    `/manage/purchases-payments/purchases?<query>` (SERVED, same depth,
    different url), then the late document (24.2);
  - on the admitted address, **payment kind `other`**, and the words
    "Purchases" and "Payment methods";
  - no skeleton written.
- **6 to 9, session 16's `/m/` pages again** (P P10 to P P13):
  - each asked `/mypreferences/m/settings/<page>/` and landed
    `/mypreferences/d/settings/<page>`, where `<page>` is `ads-connections`,
    `ads-inferred-location`, `ads-beyond-linkedin` and
    `ads-personalization`. That is the `/m/` to `/d/` rewrite, now recorded
    as templates, at the same depth;
  - one switch each, read checked, as in session 16;
  - each skeleton is kept.
- **10, `data_activity`** (J 87): **NOT RUN.**
  - Line 5's late document made lines 1 to 9 13 loads, the GO's cap.
  - The tail comes off first, and line 10 was its last line.

### 24.4 The close

- **00:10:48, `os_check`:** one listener, the dedicated profile's browser, 0
  clients, the flag standing.
- **00:10:58, `close_chrome_s14c_r7b.py --port 9224 --pid <the listener>`:**
  - judged "the dedicated browser", the port's ONE listener is the PID;
  - `Browser.close` was sent, and the browser exited after 0.55 s. Path
    `cdp_browser_close`, with no kill.
- **00:11:11, `flag_off`:** "the live-session flag is deleted".
- **00:11:12, `os_check`:** 9224 down, 0 clients, no Chrome on the profile, no
  lock and no flag. His own Chrome was never touched.
- **00:11:27, `preserve_session_s14c.py live17 live17-s17-2026-11-30`:**
  - 62 files, each identical by sha256, 0 links;
  - 0 excluded, as live17 held no match file;
  - the preserved copy holds no match file either.

### 24.5 The ledgers, the tallies and the kept skeletons

- live17's ledger is 36 rows (24.2), and its tallies read 12 pages, 0
  presses, 0 presses loading a document, 0 searches and 0 /in/ loads.
- **The skeletons kept this sitting, 7 of them:**
  - `learning_saved`;
  - `followers_feed_before` and `followers_feed_after`;
  - `ads_connections`, `ads_inferred_location`, `ads_beyond_linkedin` and
    `ads_personalization`.
- None was written for `ads_by_age`, `purchases` or `connections_read`, as r7
  and r7b rule.
- They are preserved with the session folder, not exported to tracked
  fixtures: no order named an export.
- **Person A:** counts only (24.3). No row of the connections page reached a
  file.

### 24.6 Rows moved: none, by this lane

The census rows each line serves are the orchestrator's and the bank lanes'
to move, on 24.3's readings.

### 24.7 What needs the orchestrator

- **J 87** (`data_activity`) was not re-captured. A later sitting can re-fire
  it at 1 load.
- **P N32's late document.** The purchases landing gained a query and
  loaded a second document 4 s later, with no press. A plan that counts it at
  1 load will run 1 over. Count it at 2.
- **Person A:** exactly one exact match on page 1, among 9 of his newest
  connections. It is still NOT CONFIRMED (N4, the general reading).
  Confirmation waits for the link he gives, and the machine check of it is
  r8's.
- **The rest, as 24.3:** P P14's switch reads on; J 175's landing names its
  tab; N 44 and P L2b read 19 canonical links; P P10 to P P13 land at
  `/d/` at the same depth.

### 24.8 The close-out, and THE HEAD

The close-out commits this record. Then master, the latest, is merged ONCE,
the derived views are regenerated, and lane CI and `--full` run by sha.
The FINAL names THE HEAD and the CI ids. **HOLD** for the orchestrator. r8's
brief follows the FINAL.

## 25. r8, the delta for session 18 (built beside the kit, then installed)

**Built by `live14b`** from the lead's `_TEAM_LEAD_R8.md` (00:37:55), after
session 17 LANDED at master `c3653d33`. It is ONE delta, built beside the
kit as r7 was: each item red first, then installed, pinned, CI by sha, and
READY. No sitting is ordered. **No write is in r8:** every new phase is a
read, and every press is a disclosure closed on Escape.

### 25.1 Item 1, first: the browser judges (N9, os_check, N13, N2)

- **N9: one canonical argument.** The close's judge accepts a profile switch
  ONLY as one whole argument, `--user-data-dir=<path>`. The runner's attach
  judge is the close's (`_close_tool()` loads `close_chrome_s14c_r8.py`).
  - The command line is split as the browser's own parser splits it
    (`CommandLineToArgvW`), and the switch must come before any lone `--`.
  - The debugging-port switch is judged the same way.
  - A `-`, `/` or upper-case form refuses. So does a mention inside another
    switch's quoted value, and one after a lone `--`.
  - A repeat in any form refuses, as r7b's N1 does.
  - The launcher passes `--user-data-dir="<path>"`. The parser splits that
    to the canonical argument, so it is accepted (R8b's control).
- **os_check reads every switch.** `os_check_r8.ps1` splits the command line
  with the same API. It judges every mention by the same rule, not the
  first one only.
- **MEASURED, one throwaway launch each** (Playwright's Chromium, headless),
  by whether the named folder was written:
  - with two user-data-dir switches, the FIRST folder is in use, and the
    last is not (as 23.5);
  - with the only mention inside another switch's quoted value, the named
    folder is NOT in use, yet the old os_check ACCEPTED that browser;
  - `/user-data-dir=` alone is ignored: the named folder is not in use;
  - with the only mention after a lone `--`, nothing listens on the port.
- **N13: never `taskkill /T`.** The close sends Browser.close first. If the
  browser does not exit, the close terminates ONLY the process it holds:
  - the handle is opened before the first judge;
  - the process is re-read and judged again, unchanged, before the kill;
  - the kill is `TerminateProcess` on that handle.

  Otherwise it refuses. No call in the tool names taskkill (K10, by AST).
- **N2.** The close's reader of the runner's profile constant refuses on any
  later binding it cannot follow. That covers a def of the name, a for
  target, a global in a def, a walrus, an annotated or augmented
  assignment, an import, an assignment inside an if, and a later
  non-literal one. A name local to a def is not one (the control).
- **Red first** (`s18/close_r8_checks.py`, `s18/os_check_r8_checks.py`; the
  outputs are in `s18/out/`):
  - the close checks read 7 of 12 on the r7b close, with K6b, K7, K9, K10 and
    K11 red, and 12 of 12 on the r8 close;
  - the os_check checks:
    - O1: the r8 PowerShell judge and the r8 Python judge agree on all 22
      lines of a corpus;
    - O3 and O5: the old judge accepts, and r8 refuses;
    - O2, the launcher's own form: both accept;
    - O4: nothing listens, so both refuse;
  - R8b in slice r8: on r7b, all five non-canonical forms were accepted
    (the `-`, `/` and upper-case forms, the mention inside another switch's
    quoted value, and the one after a lone `--`). The commit that added this
    section said "the four"; the next commit corrected it (25.14).

### 25.2 Item 2: `fire_queue`, driven by the queue's data

- **One phase.** The GO names capture-queue ranks in the `ranks` item. Each
  rank fires through its EXISTING path:
  - a shipped tool, through the runner's `_fire`;
  - a capture of an admitted address, with its skeleton kept;
  - or the runner's own phase.

  Each runs under the same meter, C1(b), friction and ledger rules.
- **The counts are the queue's.** `fire_queue_plan` reads each named rank's
  `loads` and `searches` from `_audit/_census/capture-queue.tsv`. It refuses
  BEFORE ANY CONTACT on any of:
  - a rank named twice;
  - a rank not in the queue, or one with no r8 route;
  - a rank not ADMITTED, or one naming a press;
  - counts that are not numbers;
  - a sum past one call's cap of 3.

  main_async gives the preflight the plan's own sums.
- **The routes, by the queue's surface id:**

| rank | rows | route |
|---|---|---|
| 43 | J 16 | `linkedin_search_jobs` with the `job_kw` item as its keywords: 1 load, 1 search |
| 159 | J 87 | the `data_activity` phase |
| 165 | N 162 | `linkedin_suggested_groups` |
| 167 | N 175 | `linkedin_group_page` with the `member_group` item, which must be among his kept memberships |
| 168 | N 180 | `linkedin_recommended_events` |
| 169 | N 57 | `linkedin_newsletter_titles`: 2 loads |
| 170 | J 165, N 181 | the Page's events tab, its skeleton kept |
| 171 | J 108, N 102 | the Page's people tab, its skeleton kept |

- **Every rank's own condition is checked before the call's first load:**
  the item it takes, the group among his memberships, the tool in the
  server, the phase in the runner, and, for 170 and 171, the Page.
- **The Page for 170 and 171** is the queue's "the Page session 15 fired on",
  from the live lane's gitignored state. That is this session's kept file,
  else the one sessions 15 to 17 kept in live17. It is never an item, so no
  caller can name another Page (lesson 46).
- **P N32 is planned at 2 loads** (lesson 44): `purchases` is `(2, 0, ())`.
  Slice r6's R6f reads it as a named difference.
- **Red first:** R8f (the plan, 8 cases) and R8g (end to end, 9 cases).

### 25.3 Item 3: RULED MENU-PREVIEW-PRESS, and deletes33's sitting-1 reads

- **`menu_preview` is the one press path.** It makes ONE press, on that
  item's own "more actions" trigger. The trigger is named in a closed
  vocabulary (`MENU_TRIGGERS`): a post's control menu, a comment's options,
  a message's options, or a repost item's control menu.
  - **Before the press,** it STOPs ALL on an unknown trigger kind or a menu
    already open. A trigger that does not read `aria-expanded="false"` is
    not pressed, and the record says why.
  - **It reads the menu narrow.** Each item's whole name is counted against
    the phase's closed word list, with an unmatched count beside. No whole
    attribute value is kept, and no shaped low-entropy text.
  - **After the press,** a dialog, a second menu or a moved address is
    STOP-ALL.
  - **It presses Escape, then re-reads that the menu has CLOSED:** no menu
    drawn, the trigger back to `false`, and no new dialog. A menu that will
    not close is STOP-ALL.
  - **NO menu item is ever pressed.**
- **The phases,** from deletes33's record, 15.1 to 15.5, read in its worktree
  read-only:

| phase | deletes33 | most loads | what it reads |
|---|---|---|---|
| `del_sched_read` | S1-1 | 2 | the shipped `linkedin_scheduled_posts`, its counts and booleans only; any autosave sign is STOP-ALL |
| `del_own_activity` | S1-2: R-0 and R-2 | 1 | his all-activity list, first render, its items and repost-shaped items counted; R-2 on the first repost-shaped item's control menu |
| `del_own_post` | S1-3: P-1 and K-1 | 3 | E1's re-proof, then the permalink; the control menu with THE OWNER VETO; K-1 if a comment there is his |
| `del_own_comment` | S1-4: K-1 | 1 | the permalink of an item carrying a comment of his, which the caller names |
| `del_msg_menu` | S1-5: T-1 | 2 | built, but NOT in PHASES (below) |

- **Three departures from deletes33's specs, each a fork for the lead:**
  - **R-1 is HELD.** Its trigger is the post's `Repost` control, and
    `Repost` is a publishing word: the press path STOPs ALL on one
    (`PUBLISH_WORDS`). It is not a more-actions trigger, so
    MENU-PREVIEW-PRESS does not cover it (lesson 49). The phase records
    `r1: run 0` and the count of repost controls drawn.
  - **T-1 is NOT runnable.** It opens with the receipt guard on the inbox,
    and UNREAD-SKIPPED keeps the inbox phases out of PHASES. Its function is
    built, and R8n runs it on a synthetic thread with the guard faked.
  - **`del_own_post` is planned at 3,** where deletes33 estimated 2. E1's
    re-proof is the shipped activity reader, run once, or twice on its retry
    (DERIVED from `phase_reproof`).
- **Red first:** R8i covers MENU-PREVIEW-PRESS in 8 synthetic cases. One of
  them, "closes_lying", has Escape flip `aria-expanded` back while the menu
  stays drawn. Only the re-read catches it. R8j to R8n cover the phases.

### 25.4 Item 4: `profile_confirm`, built DORMANT

- **The design is the lead's:** ONE load of the link he gives, read from the
  gitignored key, and only once it is there. The verdict is CONFIRMED only
  if all three hold:
  - the degree badge reads 1st;
  - the name equals the key's name (NFD, case, diacritics, spacing);
  - the canonical address equals the link.

  The record keeps booleans and the verdict only.
- **The ONE door.** `readonly.is_read_url` refuses every member's profile but
  his own. A third party's profile has one door, the shipped
  `linkedin_read_named_profile`. Its preview loads nothing and returns a
  confirm token, and its confirm makes 1 load. The phase goes through it.
- **It refuses before any load** while his link is absent from the key, and
  while redeeming the token is not ruled (`PROFILE_CONFIRM_REDEEM_RULED` is
  False).
- **Two facts the build met, each a fork for the lead:**
  - The named read's own rule reads "NEVER CONFIRM ON HIS BEHALF, AND NEVER
    FOR A MEASUREMENT". Its token is his to give.
  - The shipped read does not draw the degree line ("degree: ABSENT": no
    capture shows a third party's degree). So today's verdict through it
    would be NOT CONFIRMED, for that reason (lesson 50).
- **An alternative that needs neither:** his link equal to the canonical link
  of a row on his own connections page, with the exact name. Every row
  there is 1st-degree, and no other member's profile loads. It needs the row
  found by his link, and a ruling.
- **Red first:** R8h runs through stubs of the named read:
  - dormant twice, with 0 loads and the read never called;
  - CONFIRMED only on a drawn 1st AND her name AND his link;
  - NOT CONFIRMED when any one is missing;
  - no name, slug or link in the record.

### 25.5 Item 5: the residuals

- **N2:** the close's reader (25.1).
- **N6:** the name fold drops only the combining-diacritic blocks (U+0300 to
  U+036F, U+1AB0 to U+1AFF, U+1DC0 to U+1DFF, U+20D0 to U+20FF, U+FE20 to
  U+FE2F). A nukta, a virama and a kana voicing mark stay, so different
  names stay different. Latin accents still fold (R8c).
- **N7:** `lane_fs.session_ledgers` skips a session folder that is a link or
  a junction, or that resolves out of its root (L2, on a real junction).
- **N10:** the key write appends her BARE slug, never the link, and refuses a
  slug under 5 characters (R8d). Slice r7b's R7bM3b reads it as a named
  difference.
- **N11:** the preservation leaves the match file out, whatever its case
  (L1).
- **N12:** a key write that cannot replace the file answers a refusal word.
  It leaves the key unchanged and no temporary copy beside it (L3).
- **A route word in an identifier position is shaped.** After `in`,
  `company`, `school`, `showcase` and `groups`, a segment prints as
  `<segment>`, except his own alias after `in` (R8e).
- **Red first** (`s18/lane_fs_r8_checks.py`): 0 of 3 on r7b's lane_fs, and 3
  of 3 on r8's.

### 25.6 Session 18's folder: live18

- **live17 holds 36 of its 40 session loads,** so session 18 cannot run
  there.
- **r8's main_async admits live18 beside live17,** and refuses any other
  folder. Its refusal still starts "LIVE_LANE_SESSION_DIR must be live17"
  (slice r5's R5n).
- **`SESSION = 17  # r5` stays as it is.** The check sets find an
  r5-and-later runner by that line and run it in live17.
- **The meter's record and the flag carry the folder's own session number,**
  so live18's read 18.
- **Red first:** R8o, and R8g's two live17 cases. On r8 before this change
  (`3f5a1381`), slice r8 read 13 of 15, failing exactly those two. On r7b it
  read 0 of 15.
  - The first such run crashed at the new constant after 6 checks. The case
    now reads the constant with a default of its own, so the old build runs
    every check (lesson 47).

### 25.7 The mutants

`s18/mutants_r8.py` ran 33 mutants, each against the check that must catch
it, and each had to turn its named check red. **33 of 33 were caught**, on
the build with 25.13's fix (`s18/out/mutants_r8_old.txt`; 32 of 32 before
it). Every mutant file was deleted after.
- **23 runner mutants, against slice r8.** Among them:
  - the attach judge back to r7b's close (R8b);
  - the fold dropping every combining mark (R8c);
  - the key getting the link, not the slug (R8d);
  - a plan past one call's cap let through, and rank 43's search not
    counted (R8f, R8g);
  - the named read's token redeemed with no ruling (R8h);
  - a second menu or a dialog not a stop, and the re-read after the close
    looking at the trigger only (R8i);
  - the owner veto always passing (R8l), and T-1 runnable (R8a);
  - live18 refused, or the record or the flag carrying the constant
    session (R8o);
  - the capture ranks never reading live17's Page, or live17's winning
    over this session's (R8g);
  - `OLD` back on the removed worktree (R8p).
- **5 close mutants, against the close checks:** any form accepted (K6b); a
  lone `--` not ending the switches (K6b); the kill back to `taskkill /T`
  (K7, K10); a later binding not refused (K11); the handle without the right
  to terminate (K9).
- **3 lane_fs mutants and 2 os_check mutants:** the match file compared in
  its own case (L1); a junction followed (L2); the temporary copy left (L3);
  only a `--` mention counted, in its own case, and a lone `--` not ending
  the switches (O1).

### 25.8 r8 installed, and every check set re-certified

- **The build.** `patch_s14c_r8.py` builds r8 from r7b with 19 anchored
  edits, the 19th being 25.13's fix. Each is refused unless its anchor
  occurs once, and the build is LF only. r8 was installed at 01:56:55, and
  again with the fix at 02:41:14:
  - `runner_s14c.py` and `runner_s14c_r8.py` are r8, and r7b is kept as
    `runner_s14c_r7b.py`;
  - `gate_checks_s14c.py` is the r8 gate (`s18/make_gate_r8.py`): r7b's gate,
    slice r8, and three named differences (R6f, R7bM3b and R7bN1). r7b's is
    kept as `gate_checks_s14c_r7b.py`;
  - `lane_fs_s14c.py` is r8's, and r7b's is kept as `lane_fs_s14c_r7b.py`;
  - `os_check.ps1` is r8's, and r7b's is kept as `os_check_r7b.ps1`;
  - the close for the GO is `close_chrome_s14c_r8.py`.
- **Master first.** Before the install, the branch was fast-forwarded to
  master `dbaf5b0e`, where deletes33 landed. The branch head was its
  ancestor, so no merge commit was made. The re-certification ran on that
  tree.
  - Master's change to the server adds the six refusing deletes. It changes
    none of the tools r8 fires (DERIVED, from the diff of `server.py`).
  - deletes33's section 15 on master is byte for byte the copy read in its
    worktree.
- **Master again, once.** At the push, master had moved to `298eac0e`
  (bank15's banking of sessions 16 and 17), and lane CI's push refused on
  ancestry. Master was merged ONCE, with no conflict. Its change is
  records, the census and the census's completion script.
  - In the capture queue, the rows of r8's ranks are unchanged (43, 159,
    165 and 167 to 171). Ranks 123 to 127, 147 and 155 moved.
  - Slice r8, which reads the real queue, read 16 of 16 on the merged tree.
  - The derived views all check on it with no regeneration.
- **Re-certified on the installed r8, twice,** in check mode: at 01:57 to
  02:09, and on the build with 25.13's fix at 02:41 to 02:50. The two runs
  read the same, but where the table says otherwise:

| set | r8, with the fix |
|---|---|
| the gate, slices main, phase, r1, r2 | 31 of 31; 20 of 20; 16 of 16; 16 of 16 |
| the gate, slices c14, q29, r5, r6 | 30 of 30; 13 of 13; 34 of 34; 10 of 10 |
| the gate, slices r7, r7b, r8 | 23 of 23; 11 of 11; 16 of 16 (15 of 15 before R8p) |
| the close set | 31 of 31, run alone; the first run, in a wave of four, read 30 of 31 (below) |
| K5 to K7 | 5 of 5 |
| the table checks | red class 3 of 3, control 1 of 1 |
| the tabs checks (r7b) | 18 of 18 |
| the entry refusals | 17 of 20 as named, its output identical to r7b's; the same 3 read the E5 veto by `s16/entry_e5_s16.py` (3 of 3) |
| review16's `q6_capture.py` | 22 of 22 |
| review17c's I3 | 0 verbatim, 0 keyed, 0 unkeyed, no match file; its report identical to r7b's but for the run ledger's two load times |
| the preservation checks | 5 of 5 |
| the r8 close checks | 12 of 12 |
| the os_check checks | 5 of 5, with `os_check_r7b.ps1` as the old side |
| the lane_fs checks | 3 of 3 |

- **K2g, once.** In a wave of four check sets, the close set read 30 of 31.
  K2g, a dialog that closes 6 s after its Dismiss, did not read as closed
  late. Run alone at 02:05, the set read 31 of 31. r8 changes nothing on
  that path. This is lesson 21's case again: a check near its time bound
  fails on a shared box.
- **The os_check checks' old side had to be named.** After the install,
  `os_check.ps1` is r8's, so the first run compared r8 with itself and read
  3 of 5 (O3 and O5, "old False"). The old side is now `os_check_r7b.ps1`,
  the bytes `os_check.ps1` held before.
- **One consent-hook deny (R10, PROSE-IS-NOT-RUN), at about 02:09:40,** was
  reported to the lead at once and not retried. A summary loop's `case`
  pattern, which named a `.txt` file, read to the hook as a prose file run as
  a program. Nothing ran. The summary file it would have written was not
  made, and every number above is from the per-set outputs.

### 25.9 The pins (r8), and the new verifier

- **What writes them.** `pins_s14c_r8.py` writes `live18/pins.json` after the
  commit that adds this section. Its keys are r7b's, plus:
  - the r8 close by name;
  - the capture queue that `fire_queue` counts from (a data file, which a
    check coupled to code names would miss);
  - the two kept files under `OLD` that rank 167 and `del_own_post` read,
    data files too (25.13);
  - the r8 kit by file, 36 files, with r7b's kept files among them;
  - the r8 checks in `s18/` and the GO's preflight, 6 files;
  - the import closure, 128 modules (125 before master's three new
    modules).
- **`verify_pins_s14c_r8.py` is THE pin check.** It re-hashes every pin, and
  it has three checks of its own:
  - `installed_is_r8`: each installed file is its r8 source byte for byte
    (the runner, the gate, lane_fs and os_check);
  - `runner_is_r7b_patched`: the installed runner is exactly r7b with the
    patch's edits, rebuilt in memory;
  - `pins_are_r8`: the pins file is r8's, so another round's reads False.
- **The verifier, shown failing** (`s18/out/verify_demo2_*.json`, on the
  build with 25.13's fix):
  - on a demo pins file written at 02:51:09, every key reads True but the
    tracked tree's, since this record was not yet committed;
  - with one kit hash replaced, it reads False, naming `lane_fs_s14c.py`;
  - with the kept memberships' hash replaced, it reads False on
    `kept_memberships_sha256`;
  - on r7b's live17 pins, it reads False by 13 keys, `pins_are_r8` and both
    kept files among them;
  - r7b's verifier reads False on the r8 demo pins (the close, and
    `pins_are_r7b`);
  - in a demo kit left at r7b, `installed_is_r8` reads False, naming all
    four files, and `runner_is_r7b_patched` reads False.

### 25.10 The plan for session 18 (live18; at most 40 loads, at most 5 searches)

**SUPERSEDED by 26.5 (r8b):** lines 5 and 7 are HELD. Session 18 is lines 1, 2, 3, 4 and 6: at most 12 loads and
1 search. The GO's tools are r8b's (26.9).

**The budget.** live18 is a new folder, with all 40 of its session loads.
The account read 36 of 40 at 02:09:30, by the runner and by this lane's own
count of the store (`s18/preflight_s18.py`, read only).
- The plan's 18 loads fit from **03:33:39 IST**, once the oldest 14 of the
  36 have left the trailing 12 h (DERIVED, from the store's own stamps). All
  40 would fit from 12:10:25.
- At least 20 s apart, at most 3 a call. **Searches: 1.**
- **R5's sub-caps do not bind** (DERIVED, from the session ledgers at
  02:1x). The trailing 24 h holds 14 profile loads: 6 of his own, and 8 from
  before r5 that count as other members. The plan adds at most 5, all his
  own, so at most 19 of 40, with other members still 8 of 20.

| order | phase | rows | most loads | searches | why here |
|---|---|---|---|---|---|
| 1 | `fire_queue`, ranks 165, 167, 168 | N 162, N 175, N 180 | 3 | 0 | build32's tools: reads, value first |
| 2 | `fire_queue`, ranks 169, 170 | N 57; J 165, N 181 | 3 | 0 | 170 reads the Page live17 kept |
| 3 | `fire_queue`, ranks 171, 159, 43 | J 108, N 102; J 87; J 16 | 3 | 1 | rank 43 rides one keyword search; 159 is session 17's dropped tail |
| 4 | `self_prove` | E5 in live18 | 2 | 0 | his own link, for lines 6 to 8 |
| 5 | `del_sched_read` | S1-1, C14's first fire | 2 | 0 | the shipped tool's own presses; an autosave sign is STOP-ALL |
| 6 | `del_own_activity` | S1-2: R-0, R-2 | 1 | 0 | a press, so late |
| 7 | `del_own_post` | S1-3: P-1, K-1 (R-1 HELD) | 3 | 0 | two presses |
| 8 | `del_own_comment` | S1-4: K-1 | 1 | 0 | only if line 7 met no comment of his; the tail |

- **The total: at most 18 loads and 1 search.** Nothing is padded. Lines 1
  and 7 read the kept files under `OLD`, on disk again since 25.13.
- **The items** come from a gitignored items file in live18:
  - `ranks` for each call;
  - `member_group` for rank 167: one group among his kept memberships;
  - `job_kw` for rank 43: a keyword with no word of the identity key;
  - `activity` for lines 7 and 8: deletes33 15.3's post of his with
    comments, and 15.4's item that carries a comment of his.

  No id goes on a command line, and the Page is never an item.
- **The order:** value first, and the likeliest stops late. The presses are
  lines 6 to 8, and line 8 is conditional.
- **Not in the plan:** `profile_confirm` (dormant, 25.4), T-1
  (UNREAD-SKIPPED), any write, and AI generation's first fire.

### 25.11 What the GO carries

**SUPERSEDED by 26.9 (r8b):** the pin check is `verify_pins_s14c_r8b.py`, the close is
`close_chrome_s14c_r8b.py`, and C4 compares the runner's line named in 26.6.

- **C3:** the pin check is `verify_pins_s14c_r8.py`, by its literal path, and
  it must read ALL-MATCH True.
- **C4:** C1(b)'s checker runs after every call, by its literal path, with its
  hash checked first.
- **C6:** the account is re-read at the GO (`s18/preflight_s18.py`).
- **C7:** every command runs by its literal path, with
  `LIVE_LANE_SESSION_DIR=live18` set by `export`.
  - The close is `close_chrome_s14c_r8.py --port 9224 --pid <pid>`.
  - The session folder is preserved by
    `preserve_session_s14c.py live18 <name>`.
- **N9 at the attach:** exactly one listener on 9224, judged by r8's
  canonical rule. Otherwise the session stops before load 1.
- **The exit rules** stand: exit 0 or 2 goes on; exit 1, 3 or 4 ends the
  session; any STOP-ALL ends it.

### 25.12 Not in r8

- **I8 in the identity gate:** a separate hygiene lane.
- **AI generation's first fire.**
- **Any write.** deletes33's F5, the shared writes framework, must LAND
  before any write fires.

### 25.13 Found at READY: the kept files under a removed worktree

- **The finding.** The runner's `OLD` still named the previous live lane's
  worktree. The orchestrator preserved that worktree and removed it on
  11-28 (MEASURED: the folder is gone). Two of the plan's lines read files
  under `OLD`:
  - rank 167 needs his kept memberships, so `membership_ids()` read an
    empty set, and `fire_queue` would have refused line 1's whole call
    before any load;
  - `del_own_post` needs the kept rail, so `veto_own_post` would have
    refused after the line's first load.
- **Why nothing caught it.** Session 17 used neither file. Slice r8 stubs
  both reads, and no other check reads them (lesson 51).
- **The fix: `OLD` reads the orchestrator's preserved copy** of that
  worktree's state, in the main checkout's gitignored `_state/preserved/`.
  - Its three files (the kept rail, the memberships with 5 identifiers, and
    the targets file) match that copy's own `_MANIFEST.sha256`
    (`s18/check_preserved_old.py`: booleans and counts only).
  - The vetoes are unchanged, and they still refuse if a file is missing.
- **Red first:** R8p checks that `OLD` lies under the preserved state, names
  no worktree, and holds both files (their existence only; no value is
  read). On the build before the fix, slice r8 read 15 of 16, failing
  exactly R8p. On r7b it read 0 of 16. On the fix it reads 16 of 16. Mutant
  m23 (`OLD` back on the worktree) turns R8p red.
- **The pins now cover both files by sha** (25.9), so a move or a change
  reads False before a GO.
- **The GO's preflight reads them too.** `s18/preflight_s18.py` prints the
  plan's kept data through the runner's own readers, as counts and
  booleans. On the runner before the fix, it read 0 memberships and 0 rail
  ids (02:31:10).

### 25.14 READY, and THE HEAD

**THE HEAD** is the commit after the merge of master `298eac0e` (25.8). It
names that merge here.
- **The commits of the round, in order, on master `dbaf5b0e`:**
  1. the commit that adds this section;
  2. the commit that corrects 25.1's count of R8b's non-canonical forms on
     r7b, four to five;
  3. the commit that adds 25.13;
  4. the merge of master `298eac0e`;
  5. THE HEAD.

  CI was stopped on the first two before it finished. The third was
  refused at the push, on ancestry, which is why the merge came next.
- THE HEAD holds the record and the derived views regenerated by their
  scripts. The runner, its kit and its checks are gitignored.

After THE HEAD:
- the pins name it (25.9);
- lane CI runs on it, read by sha, the full matrix too.

The ids are in the READY message, with the r8 delta note (in
`s18/notes/`). **HOLD** for the cold review of MENU-PREVIEW-PRESS,
`fire_queue` and `profile_confirm`, for review16's and review17c's warm
re-checks, and then for a GO.

## 26. r8b: the reviews' conditions, before session 18

**Built by `live14b`** from the lead's `_TEAM_LEAD_R8B.md` (04:2x). The three
reviews of r8 each read GO-ABLE ONLY WITH named conditions: review18c (cold),
and review16 and review17c (warm). It is one short delta, beside the kit as
before: each fix red on r8 as READY left it (25.14's head; the runner
`fddceb52`) and green at the head. **No write, and no sitting is ordered.**

### 26.1 C-1 and F13: no keyed skeleton on any fire_queue route or menu stop

- **The finding** (review17c's I15). The REAL `fire_queue` ran on a synthetic
  People tab of 30 employees. It wrote a full keyed skeleton beside the
  session's shape key, and through that key 30 of 30 names, headlines and
  slugs came back (88 keyed shapes). A keyed shape with its key beside it IS
  the page.
- **The fix, a reduced regime.** While `_REDUCED` is on, every skeleton
  `load` or `close_all` writes is finding A's reduced form, with no keyed
  shape. `fire_queue` and `menu_preview` turn it on for their whole call and
  put it back after. So:
  - the capture branch loads with `skeleton=False` and writes
    `_reduced_skeleton`;
  - the phase route (rank 159's `data_activity`) writes through the regime;
  - a menu that will not close writes its stop skeleton through it too
    (review18c's F13).
- **Q6 (review18c): a tool route's record keeps ONLY what its queue row's
  save rule names.**
  - Every rank keeps the run's closed facts: flags, closed words and list
    lengths, with no value of any record.
  - A "counts only" rank (167, 168, 169) also keeps its envelope's counts,
    and a state word such as the group page's reach verdict. A count is an
    integer under a field name that names no id or link, below 100000.
  - Never the envelope: no title, no link and no id, keyed or not.
  - A save rule the runner cannot classify refuses before any contact.
- **Red first:**
  - I15, review17c's own tool, unchanged: 30, 30 and 30 recovered (88 keyed
    shapes) on the r8 runner, and 0 (0 keyed shapes) on r8b's;
  - R8s: the capture and phase-route skeletons held 1 keyed shape each on r8,
    and 0 on r8b;
  - R8r: the never-closing menu's stop skeleton held 12 keyed shapes on r8,
    and 0 on r8b;
  - R8t: on r8 every tool record kept the envelope as keyed shapes (1 or 2
    each); on r8b, facts only, plus counts on the counts-only ranks, with
    the stubs' synthetic id, title and link all left out.

### 26.2 C1: ONE press

- **The finding** (review18c's F1). When four Escapes leave the trigger
  expanded, `close_all` presses it again, and `menu_preview` then read the
  menu closed. The gate's `never_closes` row recorded 2 trigger clicks, and
  passed, because it asserted only the STOP and the item clicks.
- **The fix.** `menu_preview` closes with Escape only
  (`close_all(..., escape_only=True)`): no trigger re-press and no toggle
  re-press. A menu still open after the Escapes and the late watch is
  STOP-ALL `menu_not_closed`.
- **Red first, R8q.** On r8, `never_closes` recorded 2 clicks, and a
  toggling trigger was closed by the second press and read
  `closed_verified` with no STOP. On r8b, both STOP-ALL `menu_not_closed`,
  with the trigger pressed exactly once and no menu item pressed.

### 26.3 C8: the kept Page is pinned

- live17's `followed_first_page.json`, the runner's `KEPT_PAGE_LIVE17`, is
  pinned by digest in live18's pins, as the two OLD files are
  (`kept_page_live17_sha256`).
- **The verifier is `verify_pins_s14c_r8b.py`,** a new file under a new name
  and hash; r8's is kept. The key reads False when that file's digest no
  longer matches its pin.

### 26.4 N15: the close never prints a claim it did not see

- `close_chrome_s14c_r8b.py` is r8's close with one change: the path
  `held_process_terminated` prints only when TerminateProcess succeeded.
  Otherwise it is `terminate_failed`, with exit 3.
- The runner's attach judge loads the r8b close. Its judge is r8's,
  unchanged.
- **Red first, K12** (`s18/close_r8_checks.py`). On the r8 close, a refused
  TerminateProcess read `[3, "held_process_terminated", false, 0]`. On the
  r8b close it reads `[3, "terminate_failed", false, 0]`. The close checks
  read 12 of 13 on r8's close and 13 of 13 on r8b's.

### 26.5 The plan, as the lead re-ruled it: lines 1, 2, 3, 4 and 6

- **Line 5 (`del_sched_read`) is HELD.** The shipped tool presses 4 times on
  its own, and no meter sees the documents those presses start
  (review18c's F2). A DocumentWatch around `_fire` is r9's.
- **Line 7 (`del_own_post`) is HELD.** On 5 of 5 tracked permalink captures
  the control-menu pick refuses, because the left rail's member links come
  before the post (F3). The pick is not widened: a post-card pick is r9's.
- **Line 8 is not called,** R-1 stays held, T-1 stays dormant, and
  `profile_confirm` is not called.

| order | phase | rows | most loads | searches |
|---|---|---|---|---|
| 1 | `fire_queue`, ranks 165, 167, 168 | N 162, N 175, N 180 | 3 | 0 |
| 2 | `fire_queue`, ranks 169, 170 | N 57; J 165, N 181 | 3 | 0 |
| 3 | `fire_queue`, ranks 171, 159, 43 | J 108, N 102; J 87; J 16 | 3 | 1 |
| 4 | `self_prove` | E5 in live18 | 2 | 0 |
| 6 | `del_own_activity` | S1-2: R-0, R-2 | 1 | 0 |

- **The total: at most 12 loads and 1 search.** The preflight's N is 12.
- **The account** read 13 of 40 at 05:46:23, by the runner and by this
  lane's own count of the store: the 12 fit now, and all 40 from 12:10:25.
- **Line 6's EXPECTED outcome, on the one tracked capture of his
  all-activity page** (`tests/fixtures/live2/activity_all.html`, session 2,
  2026-09-28). The runner's own R-0 and R-2 JS ran in jsdom
  (`s18/activity_probe_r8b.js`), with no browser and no page script:
  - `<main>` is drawn, with 0 activity permalinks, 0 cards carrying an
    activity urn, 0 closed triggers in main and 0 matches of the menu
    selector;
  - R-0 reads 0 items and 0 repost-shaped, under every reading of his slug
    (none, and the capture's one `/in/` slug);
  - so R-2 is not run: the record says `run: 0`, and nothing is pressed. On
    this capture the pick neither presses, refuses nor meets the left rail.
    It is never reached.
  - **For the live page this is ESTIMATED:** the capture is two months old,
    on the old markup. If today's page draws repost-shaped items, R-2
    presses the first such card's first closed trigger only if that trigger
    precedes every other member's link in its card. No tracked capture
    shows either case.

### 26.6 C4 goes in the GO: a call's load count

- **The runner's line** is the LAST
  `### <phase>: session ledger N of 40; searches S of 5; account ledger A of 40; this call L of 3; tallies {...}`
  that a call prints. Its `this call L of 3` is the call's load count. The
  first such line, printed before the phase, reads `... in the trailing 12
  h; this call 0 of 3`.
- **C1(b)'s checker,** run after every call on live18's ledger by its full
  literal path, prints `rows in this call: R ; findings: ...`.
- **The GO compares R with L.** Any difference ENDS the session. Session 17
  shows the pair: purchases read "this call 2 of 3", and its check read
  "rows in this call: 2".

### 26.7 The mutants

`s18/mutants_r8b.py` ran 43 mutants, each against the check that must catch
it. **43 of 43 were caught** (`s18/out-r8b/mutants_r8b.txt`), and every
mutant file was deleted after.
- **The r8 set's 33, retargeted to the r8b files.**
- **Eight runner mutants for items 1 and 2:**
  - the capture writes the keyed skeleton again (R8s);
  - fire_queue's call is not under the reduced regime (R8s);
  - a menu stop writes the keyed skeleton again (R8r);
  - menu_preview's call is not under the regime (R8r);
  - a tool route's record keeps the envelope again (R8t);
  - an id-shaped integer passes as a count (R8t);
  - menu_preview may press the trigger a second time (R8q);
  - close_all re-presses the trigger whatever `escape_only` says (R8q).
- **One close mutant for item 4:** the close claims a kill TerminateProcess
  refused (K12).
- **One verifier mutant for item 3:** the kept Page is not pinned. On the
  tampered pins, the real verifier names `kept_page_live17_sha256` False,
  and the mutant does not.

### 26.8 r8b installed, and the re-certification

- **The build.** `patch_s14c_r8b.py` loads `patch_s14c_r8.py` beside it, left
  as it is. It applies r8's 19 edits to r7b, then 15 of its own, each refused
  unless its anchor occurs once.
  - r8b was installed at 06:05:28: `runner_s14c.py` and
    `runner_s14c_r8b.py` are r8b, and `gate_checks_s14c.py` is the r8b gate
    (`s18/make_gate_r8b.py`).
  - r8's runner, gate, close and verifier are kept under their own names.
  - lane_fs and os_check are r8's, unchanged.
- **Re-certified on the installed r8b,** in check mode, 06:05 to 06:14:

| set | r8b |
|---|---|
| the gate, slices main, phase, r1, r2 | 31 of 31; 20 of 20; 16 of 16; 16 of 16 |
| the gate, slices c14, q29, r5, r6 | 30 of 30; 13 of 13; 34 of 34; 10 of 10 |
| the gate, slices r7, r7b, r8 | 23 of 23; 11 of 11; 20 of 20, the r8b rows included |
| the close set, run alone | 31 of 31 |
| K5 to K7 | 5 of 5 |
| the table checks | red class 3 of 3, control 1 of 1 |
| the tabs checks (r7b) | 18 of 18 |
| the entry refusals | 17 of 20 as named, its output identical to r7b's; the same 3 read the E5 veto by `s16/entry_e5_s16.py` (3 of 3) |
| review16's `q6_capture.py` | 22 of 22 |
| review17c's I3 | 0 verbatim, 0 keyed, 0 unkeyed, no match file |
| review17c's I15, on the installed runner | 0 names, 0 headlines, 0 slugs, 0 keyed shapes |
| the preservation checks | 5 of 5 |
| the r8b close checks | 13 of 13 |
| the os_check checks | 5 of 5 |
| the lane_fs checks | 3 of 3 |

### 26.9 The pins (r8b), and what the GO carries

- **What writes them.** `pins_s14c_r8b.py` writes `live18/pins.json` after
  the commit that adds this section. Its keys are r8's, plus:
  - live17's kept Page (26.3);
  - the r8b close;
  - the r8b kit, 42 files;
  - the r8 and r8b checks in `s18/` and the GO's preflight, 8 files.
- **THE pin check is `verify_pins_s14c_r8b.py`.** It is r8's verifier with
  the kept Page added, and the r8b close, install and patches.
- **Shown failing** (`s18/out-r8b/verify_demo_r8b_*.json`, on a demo pins
  file written at 06:14:59, with this record not yet committed):
  - every key reads True but the tracked tree's;
  - with one kit hash replaced, it reads False, naming `lane_fs_s14c.py`;
  - with the kept memberships' digest replaced, False on that key;
  - with the kept Page's digest replaced, which is what a change to live17's
    file would read, False on `kept_page_live17_sha256`;
  - on r8's demo pins, False by 10 keys, `pins_are_r8b` among them;
  - r8's verifier reads False on the r8b pins, naming the close, the install
    and the build;
  - in a demo kit left at r7b, `installed_is_r8b` and
    `runner_is_r7b_patched` read False.
- **What the GO carries:**
  - **C3:** `verify_pins_s14c_r8b.py` by its literal path, ALL-MATCH True.
  - **C4:** 26.6's pair of lines.
  - **C6:** `s18/preflight_s18.py`, its N 12.
  - **C7:** literal paths. The close is
    `close_chrome_s14c_r8b.py --port 9224 --pid <pid>`, and the preservation
    is `preserve_session_s14c.py live18 <name>`.
  - **N9 at the attach:** exactly one listener on 9224, judged canonical.

### 26.10 r9's list (NOT built in r8b)

- **N14** (review17c): the two browser judges disagree on 6 of 173 lines,
  every one fail-safe. Count mentions on the `CommandLineToArgvW` tokens in
  both, and normalize paths the same way in both.
- **review18c's r9 list:**
  - the trigger re-checked at press time (F4: take the element itself, and
    run the pick again just before the click);
  - the kind taken from the element, never only the caller's word (F9: the finding is that it is the caller's word
    today; this line first read the other way round, and was corrected in r9a's round, section 28);
  - reaction words (F7, F12);
  - K-1's author check (F10);
  - the id saved before the menu is read (F10);
  - a press that opens nothing (F6);
  - a reaction made (F12).
- **The DocumentWatch around `_fire`** (C2, line 5).
- **The post-card pick** (C3, line 7).
- **PROFILE-CONFIRM-BY-CONNECTIONS-ROW-LINK,** the lead's 03:2x ruling, in
  the lead's own record.
- **Seen while building r8b, and not ruled:** line 4 (`self_prove`) still
  writes his root's skeleton in the standing keyed form, as sessions 15 to 17
  did. The reduced regime covers `fire_queue` and the menu paths, as ruled.
  If his root draws other members, the same reasoning as C-1 applies there.

### 26.11 READY, and THE HEAD

**THE HEAD** is the commit after the merge of master `2e53e353` (lane
identity-i8, landed). Master moved during r8b, so it was merged ONCE, with no
conflict. It brought the identity gates, their sweeps, tests and records:
nothing the runner imports, and not the capture queue. The derived views all
check on the merged tree.
- **The commits of the round, on 25.14's head:**
  1. the commit that adds this section;
  2. the merge of master `2e53e353`;
  3. THE HEAD, which names that merge here.
- THE HEAD holds the record and the derived views, regenerated by their
  scripts. The runner, its kit and its checks are gitignored.
- After it, the pins name it (26.9), and lane CI runs on it, read by sha,
  the full matrix too.
- The ids are in `s18/notes/ready-r8b-s18-2026-11-30.md`. **HOLD.**

## 27. Live session 18, the run (2026-11-30, unattended, on a quiet box)

**Run by `live14b`** on r8b, with the live18 pins of 06:22:59 (head
`73d94181`), in live18, its first sitting. Nobody was at the window. No pinned
file was edited during the sitting: live18's pins read `deb7bc28` after it,
as before. Every command ran in this worktree.

**THE GO** (`_TEAM_LEAD_GO.md`, 07:2x IST, 149 lines, sha256 first 8
`43c1462f`). It was read whole and copied to the runner's gitignored notes
folder, and the copy's hash was equal. It was untracked, so it was deleted
there and then (07:23:33), and no commit carries its delete.
- **The reviews:** r8's three (review18c COLD, review16 and review17c WARM)
  read GO-ABLE ONLY WITH named conditions, fixed in r8b (section 26) or ruled
  into the plan. r8b's three narrow re-checks read GO-ABLE for lines 1 to 3.
- **What bound the run:**
  - C3: the pin check is `verify_pins_s14c_r8b.py`, its own hash checked
    first;
  - C4: C1(b)'s checker runs after every call. Its R must equal the call's
    last "this call L of 3", and a call refused before its first `###` line
    must read R 0;
  - C6: the account is re-read by `s18/preflight_s18.py`, its N 9;
  - C7: literal paths throughout. The close is
    `close_chrome_s14c_r8b.py --port 9224 --pid <pid>`, then
    `preserve_session_s14c.py live18 <name>`;
  - N9: exactly one listener on 9224 at `tabs_check` and `attach_check`, or
    a stop before load 1;
  - the cap is the default 40, and `flag_on` takes no argument. The first
    status line must quote "account ledger N of 40", N this lane's own count;
  - the plan is lines 1, 2 and 3 only: at most 9 loads, 1 search, 0 /in/
    and 0 presses. Lines 4 to 8 are not called.

**Under the P2 hook** (its second sitting):
- Every command named the interpreter and the script by their literal paths.
- The session's environment was set by an `export` before the command.
- The hook allowed every call: the verifier, the preflight, `os_check.ps1`,
  the main checkout's `start_chrome.ps1`, the runner, the harness's
  `attach_check`, the checker, the r8b close, and the preservation.
- There was no deny in the sitting.

**BEFORE CHROME** (07:26 to 07:29:01, VERIFIED):
- **The box:**
  - at 07:26: CPU 4%, 0 listeners on 9223 or 9224, no `LIVE_SESSION_ON`, no
    lock, and no test or lane process;
  - at 07:29: CPU 10%. The python and node processes were the MCP servers and
    the editor's language server;
  - live18 held its pins and no ledger.
- **The hashes:** the verifier read `1cf0e65b`, the checker `a40a8f52`, and
  live18's pins `deb7bc28`, each as named.
- **07:26:18:** `verify_pins_s14c_r8b.py` read ALL-MATCH True: every key, the
  installed runner byte for byte r7b plus the r8 and r8b patches, 128 closure
  modules.
- **07:28:26, the account:**
  - read through the pinned runner, it held **13 of 40** in the trailing 12
    h;
  - this lane's own parse of the store also read 13 (118 lines, the newest
    00:10:25);
  - live18 held 0 rows;
  - so the room was min(40 - 13, 40 - 0) = 27, and the plan's 9 fit at once;
  - the plan's data was on disk: 5 kept memberships, the kept Page, and 8
    kept rail ids.
- **07:29:01:** `os_check` read 9224 down, 0 clients, no Chrome on the
  profile, no lock and no flag.

**THE START** (0 loads, VERIFIED):
- **07:29:21:** the CPU sampler started, bounded at 1,500 s.
- **07:29:31:** the main checkout's `scripts/start_chrome.ps1
  -RefuseSessionRestore`:
  - outcome `started`;
  - `exit_type` Normal before and after;
  - the startup setting absent, and 0 startup pages.
- **07:29:40:** `os_check` read one listener, the dedicated profile's browser,
  0 clients and no flag.
- **07:30:01:** `flag_on`, with no argument: "the live-session flag is
  raised", for this lane and session 18.
- **07:30:04, the runner's own reading:** "account ledger 13 of 40". This
  lane's own count was 13, and the room was 27.
- **07:30:18:** `tabs_check`, exit 0: 1 page, 0 on LinkedIn, 1 blank, the
  dedicated browser, and **1 listener** (N9).
- **07:30:32:** `attach_check --only attach_check`, PASS, `[0, 1, 0]`, 0
  loads.
- **07:30:49:** `os_check` once more, added and read only: one listener, the
  dedicated profile's browser, 0 clients, the flag standing. The harness's
  PASS prints no listener count, so N9's one listener was read again before
  load 1.
- **07:32:47:** the two item files, in gitignored live18. Line 1's group is
  the first of his kept memberships, never printed. Line 3's keyword is the
  generic one sessions 13 to 16 used.

### 27.1 The run log, every call

The runner's folder keeps `s18/out-s18/run_log_s18.txt`, written as each call
ended.

| start | end | call | exit | C1 |
|---|---|---|---|---|
| 07:26:15 | 07:26:18 | `verify_pins_s14c_r8b.py` | 0 | |
| 07:28:24 | 07:28:26 | `preflight_s18.py 9` | 0 | |
| 07:28:59 | 07:29:01 | `os_check` | 0 | |
| 07:29:27 | 07:29:31 | `start_chrome.ps1 -RefuseSessionRestore` | 0 | |
| 07:29:38 | 07:29:40 | `os_check` | 0 | |
| 07:29:59 | 07:30:01 | `flag_on` | 0 | |
| 07:30:02 | 07:30:04 | the account after `flag_on` | 0 | |
| 07:30:14 | 07:30:18 | `tabs_check` | 0 | |
| 07:30:27 | 07:30:32 | `attach_check --only attach_check` | 0 | |
| 07:30:47 | 07:30:49 | `os_check` (added, read only) | 0 | |
| 07:33:14 | 07:34:26 | 1 `fire_queue` ranks 165, 167, 168 | 0 | R 3 = L 3, clean |
| 07:34:41 | 07:35:59 | 2 `fire_queue` ranks 169, 170 | 0 | R 3 = L 3, clean |
| 07:36:16 | 07:37:18 | 3 `fire_queue` ranks 171, 159, 43 | 0 | R 3 = L 3, clean |
| 07:37:38 | 07:37:40 | `os_check` | 0 | |
| 07:37:40 | 07:37:43 | `close_chrome_s14c_r8b.py --port 9224 --pid <pid>` | 0 | |
| 07:37:51 | 07:37:53 | `flag_off` | 0 | |
| 07:37:53 | 07:37:55 | `os_check` | 0 | |
| 07:38:03 | 07:38:04 | `preserve_session_s14c.py live18 live18-s18-2026-11-30` | 0 | |

- The checker's own hash was read at 07:28:12, before the preflight.
- The calls ran in the ruled order. Each call's first status line read
  "this call 0 of 3", and its last read "this call 3 of 3".
- No `browser_unavailable` envelope, no `navigation_raised` and no friction
  signal was met.

### 27.2 The loads, each with its status and health

| load | IST | line | rank | surface | class | status | health |
|---|---|---|---|---|---|---|---|
| 1 | 07:33:29 | 1 | 165 | groups | pages | 200 | clean |
| 2 | 07:33:58 | 1 | 167 | groups | pages | 200 | clean |
| 3 | 07:34:26 | 1 | 168 | events | pages | 200 | clean |
| 4 | 07:34:57 | 2 | 169 | feed | pages | 200 | clean |
| 5 | 07:35:25 | 2 | 169 | mynetwork | pages | 200 | clean |
| 6 | 07:35:54 | 2 | 170 | company | pages | 200 | clean |
| 7 | 07:36:30 | 3 | 171 | company | pages | 200 | clean |
| 8 | 07:36:53 | 3 | 159 | mypreferences | pages | 200 | clean |
| 9 | 07:37:16 | 3 | 43 | jobs | pages | 200 | clean |

- **The total: 9 loads, 1 search, 0 /in/.** The account went from 13 to 22 of
  40, and live18 from 0 to 9 of 40.
- Each load was at least 20 s after the one before: the gaps were 22.9 s to
  36.0 s.
- Every load's health read walled False and 0 challenge terms.
- **CPU across the loads** (07:33:14 to 07:37:18, 233 one-second samples):
  mean 17.1%, max 62%, 8 samples at 50% or more, 0 over 80.

### 27.3 What each rank showed (closed words, counts and templates only)

- **Line 1, rank 165** (N 162): `linkedin_suggested_groups`, one load of the
  groups root: ok, **5 suggestions**. Its save rule names a skeleton, and a
  tool route writes none, so the record keeps the run's facts only (27.7).
- **Line 1, rank 167** (N 175): `linkedin_group_page` on one group he belongs
  to: ok, the reach state **`member_view`**, and **member_view_links 1**.
  - The anchors: 64 seen, 10 to member profiles, 43 other internal, 12
    non-numeric entities, 0 numeric, 0 feed updates.
  - 0 values were refused.
- **Line 1, rank 168** (N 180): `linkedin_recommended_events`, one load of the
  events home: ok, but **0 sections drawn and 0 cards seen**, 0 returned, 0
  promoted and 0 recommended.
- **Line 2, rank 169** (N 57): `linkedin_newsletter_titles`, 2 loads (his
  feed, then the admitted list): ok, **5 newsletters**.
  - The heading was seen.
  - The anchors: 10 seen, 5 distinct links, 5 returned, 0 outside the
    admitted shape.
  - 0 pending invitations, so the badge gate passed.
- **Line 2, rank 170** (J 165, N 181): the kept Page's events tab:
  - asked `/company/<segment>/events/`, and landed at the same template
    (SERVED, same depth, different url);
  - visible, error state 0, 0 other members;
  - the people gate read withhold-raw (R1 3, R3 1, R4 1, R5 2);
  - **the reduced skeleton written**, and no raw kept.
- **Line 3, rank 171** (J 108, N 102): the kept Page's people tab:
  - asked `/company/<segment>/people/`, and landed at the same template
    (SERVED, same depth, different url);
  - visible, error state 0, 13 other members;
  - the people gate read withhold-raw (L1 15, N1 50, R1 15, R2 17, R3 1, R4
    8);
  - **the reduced skeleton written**, and no raw kept.
- **Line 3, rank 159** (J 87), `data_activity`:
  - asked `/mypreferences/m/manage-data-and-activity/`, landed
    `/mypreferences/d/manage-data-and-activity` (SERVED, same depth,
    different url): the `/m/` to `/d/` rewrite;
  - the main region drawn, ONE control (a select of 7 options), 0 save
    buttons and 0 dialogs;
  - of its closed words, only "Back" (3). Its paths: `/mypreferences/` 7,
    `/psettings/` 0 and `/jobs/` 0;
  - the people gate read withhold-raw (R1 1, R2 1);
  - **the reduced skeleton written**, and no raw kept. As in session 16, the
    expressed-interest record and its delete control are not drawn.
- **Line 3, rank 43** (J 16): `linkedin_search_jobs` with keywords only, 1
  load and 1 search: **24 results**. suggested_filters' lists read
  **suggested 5 and fixed 10**. Its save rule names a skeleton, so the
  record keeps the facts only (27.7).

### 27.4 The close

- **07:37:40, `os_check`:** one listener, the dedicated profile's browser, 0
  clients, the flag standing.
- **07:37:43, `close_chrome_s14c_r8b.py --port 9224 --pid <the listener>`:**
  - judged "the dedicated browser", and the port's ONE listener is the PID;
  - `Browser.close` was sent and answered in 0.03 s, and the browser exited
    1.09 s later. Path `cdp_browser_close`, with no kill.
- **07:37:53, `flag_off`:** "the live-session flag is deleted".
- **07:37:55, `os_check`:** 9224 down, 0 clients, no Chrome on the profile, no
  lock and no flag. His own Chrome was never touched.
- **07:38:04, `preserve_session_s14c.py live18 live18-s18-2026-11-30`:**
  - 25 files, each identical by sha256, 0 links;
  - 0 excluded, as live18 held no match file.
- After the preservation, the lead was told the sitting had closed clean, so
  the fleet could be released.

### 27.5 The ledgers, the tallies and the kept skeletons

- live18's ledger is 9 rows (27.2). Its tallies read 9 pages, 0 presses, 0
  presses loading a document, and 0 /in/ loads (0 his own, 0 another's).
  - The tallies' `search` word counts search-results pages, and reads 0.
  - The session ledger's searches read 1 of 5: the jobs search.
- **The skeletons kept this sitting, 3 of them, each the REDUCED form (C-1):**
  `fq_170`, `fq_171` and `data_activity`.
  - Every capture record says `skeleton_form` "reduced", and every tool
    route's record says it writes none. No keyed skeleton was written.
  - Read by this lane, as counts only: no text but furniture words and `x`,
    and every member link reads `/in/x` (28, all in the people tab).
  - They carry two kinds of token besides. One is the id references' hashes
    (review17c's N16, r9's). The other is LinkedIn's per-render
    `datalet-bpr-guid-<digits>` class tokens, which finding A's class rule
    keeps: 31 of them, all distinct, and none is shared between the pages.
- They are preserved with the session folder, not exported to tracked
  fixtures: no order named an export.
- **The records keep what each rank's save rule names:** counts for 167, 168
  and 169, and the facts only for 165 and 43.
  - No match file and no file of anyone's rows was written.
  - No raw page was kept: `raw_kept` is false on all three captures.

### 27.6 Rows moved: none, by this lane

The census rows each rank serves are the orchestrator's and the bank lanes'
to move, on 27.3's readings.

### 27.7 What needs the orchestrator

- **N 175** (rank 167): the live fire read `member_view`, with 1 member-view
  link. The queue names `member_view` as the bar.
- **N 180** (rank 168): 0 sections and 0 cards. In the queue's own words, the
  row goes back to GAP with that reading.
- **N 57** (rank 169): 5 of 5 distinct links returned, the heading seen, and
  the badge at 0.
- **N 162 and J 16** (ranks 165 and 43): each queue plan names counts that the
  record does not hold.
  - N 162's plan names the suggestion section drawn, and the cards seen,
    returned and skipped by reason.
  - J 16's plan names drawn, bars, applied, other dropdowns and unparsed.
  - Each row's save rule names a skeleton, and r8b keeps what the save rule
    names. A tool route writes no skeleton, so the records hold the facts
    only: 5 suggestions; 24 results, and 5 suggested plus 10 fixed filters.
  - If those counts are wanted, the queue's save rule for these rows should
    say "counts only" before a re-fire.
- **J 165, N 181 and J 108, N 102** (ranks 170 and 171): the kept skeletons
  are the controls the bank lane's red-first rebuilds named.
  - Rank 170's save rule asks for the Past card's anchors "by keyed shape".
    C-1 ruled every capture REDUCED, so both controls are in the reduced
    form.
  - Whether that form serves the rebuilds is the bank lane's to say. The
    preserved copy is `live18-s18-2026-11-30`.
- **J 87** (rank 159): re-captured at 1 load. The `/m/` address lands at
  `/d/` at the same depth, and the expressed-interest record is not drawn.

### 27.8 The close-out

- **The lead's close-out note** (`_TEAM_LEAD_CLOSEOUT18.md`, 07:40, 23 lines,
  sha256 first 8 `667cdf8a`) was read whole at 07:48. It was copied to the
  runner's notes folder, and the copy's hash was equal. It was untracked, so
  it was deleted there and then (07:48:47). It says:
  - the lead verified the close itself at 07:39:57;
  - this lane banks nothing, and a bank lane follows the FINAL;
  - master is merged ONCE, at `0b426aef`, and the runner is re-certified
    against the closure modules it brings, with no re-pin.
- **The first close-out commit** (`003ef1b2`) adds section 27 up to 27.7, and
  lesson 54.
  - The blocker map was regenerated by its builder for it.
  - The newsletter blocker's candidate count went from 62 to 63, and its top
    candidate did not move.

### 27.9 The merge of master `0b426aef`, and the re-certification

- **Master read `0b426aef`** at 07:48: deletes33's W1c round, landed by
  fast-forward from `2e53e353`.
  - It was merged ONCE (`7007ceae`, 07:51), with no conflict.
  - It brought 28 files: deletes33's records and rulings, INSTRUMENTS.md and
    RULINGS.md, the rulings builder, five server modules and their tests.
- **The closure census, module by module (lesson 30; the GO's lesson 29),
  against live18's pins:**
  - before the merge: 128 modules, 0 differences;
  - after it: 128 modules, **5 changed**. They are `writes.py`,
    `ai_generation_write.py`, `delete_confirm.py`, `delete_receipts.py` and
    `schedule_window.py`, all under `linkedin_server/`;
  - none was added or gone, and Python (3.13.14) and Playwright (1.63.0) did
    not move.
  - The census is `s18/closure_census_merge.py`, read only. It computes the
    closure as the pins tool does, and prints module keys, never a hash.
- **Re-certified on the merged tree,** serially, 07:52 to 08:07. Every set
  read as it did on r8b (26.8):

| set | the merged tree |
|---|---|
| the gate, slices main, phase, r1, r2 | 31 of 31; 20 of 20; 16 of 16; 16 of 16 |
| the gate, slices c14, q29, r5, r6 | 30 of 30; 13 of 13; 34 of 34; 10 of 10 |
| the gate, slices r7, r7b, r8 | 23 of 23; 11 of 11; 20 of 20 |
| the close set, run alone | 31 of 31 |
| K5 to K7 | 5 of 5 |
| the table checks | red class 3 of 3, control 1 of 1 |
| the tabs checks (r7b) | 18 of 18 |
| the entry refusals | output identical to r8b's; E5's veto 3 of 3 |
| review16's `q6_capture.py` | 22 of 22 |
| review17c's I3 | 0 verbatim, 0 keyed, 0 unkeyed, no match file |
| review17c's I15, on the installed runner | 0 names, 0 headlines, 0 slugs, 0 keyed shapes |
| the preservation checks | 5 of 5 |
| the r8b close checks | 13 of 13 |
| the os_check checks | 5 of 5 |
| the lane_fs checks | 3 of 3 |

- **Not re-pinned,** as the note rules: the next GO's pins come with r9.
  - On the merged tree, `verify_pins_s14c_r8b.py` reads ALL-MATCH False on
    exactly three keys: `branch_head`, `import_closure` (the five modules),
    and `tracked_tree_clean`, read before this commit.
  - Every other key reads True.
- **The derived views on the merged tree:**
  - the rulings register was regenerated by its builder: its row "a heading
    naming a ruling" reads 363 here, where master's own register reads 361;
  - the index and the blocker map check as they are.

### 27.10 THE HEAD

- **The commits of the close-out, on 26.11's head `73d94181`:**
  1. `003ef1b2`: the record of the sitting (section 27 up to 27.7, and
     lesson 54), and the blocker map;
  2. `7007ceae`: the merge of master `0b426aef`;
  3. THE HEAD, which adds 27.8 to 27.10 and the regenerated rulings
     register.
- The runner, its kit and its checks are gitignored, and none of them
  changed.
- Lane CI and `--full` run on THE HEAD, read by sha, and the FINAL names
  the run ids. **HOLD** for the orchestrator. r9 (26.10) follows.

## 28. r9a, and live session 19a: Person A confirmed by the 1st-degree name search (2026-11-30)

**The orders.** Each was read whole, copied to the runner's gitignored notes folder with its hash equal, and deleted as
the ack. None was tracked, so no commit carries a delete.
- `_TEAM_LEAD_R9.md` (08:39): r9, offline, with no sitting.
- `_TEAM_LEAD_R9_ADDENDUM.md` (08:45): path (b), CONFIRM-BY-FIRST-DEGREE-NAME-SEARCH.
- `_TEAM_LEAD_R9A_NOW.md` (08:47): build path (b) FIRST, as r9a, then a one-line sitting.
- `_TEAM_LEAD_R9A_GO.md` (09:08, sha256 first 8 `14ff825e`): it wins over every earlier r9a note. The checker is
  GENERAL, with THE STANDING RULE.
- `_TEAM_LEAD_R9A_FIX.md` (09:46): review17c's one change (28.3).
- `_TEAM_LEAD_R9A_R9DENY.md` (10:07): the consent hook's deny, ruled (28.4).
- The GO for session 19a: `ecd3974c` (10:03), and on r9a3 `1be92891` (10:20).
- `_TEAM_LEAD_R9_RETENTION.md` (08:55): for after the sitting (28.1).

### 28.1 r9's item 2, first: the kept keyed root skeletons, MEASURED (counts only; nothing changed)

- **The folders:** 11 in all. They are the worktree's live15 (session 14b), live16 (14c) and live17 (sessions 15 to 17),
  and their 8 preserved copies. Each has its shape key beside it, and each has his proven self.
- **38 keyed ROOT skeletons** (his profile root). Each holds 10 to 12 other members' links, each a distinct member:
  394 in all. All 210 keyed skeletons in those folders hold 1,779 other members' links.
- **The instrument,** `s19/measure_root_skeletons.py`, is read only, and was shown failing.
  - Its first run read the shape key file as raw bytes; the file holds the key as hex text.
  - So every link of his read as another member's: his own read 0 in 38 of 38.
  - Its self-check (his slug's shape on his own sub-path links) now verifies in 38 of 38.
- **The ruling (RETENTION), for after the sitting:**
  - an offline converter writes a reduced copy beside each original;
  - it is proven by an I15-style recovery;
  - the delete of the originals and their keys waits for his word.
  - Until then the folders stay exactly as they are.

### 28.2 r9a: the general checker, and THE STANDING RULE

- **The admission (VERIFIED offline):** the address `people_search.compose(keywords=<a name>, network="F")` builds is
  admitted by the read allowlist's pattern 42.
  - That is THE PEOPLE SEARCH, admitted 2026-09-20 under SEARCH-RESULTS-SURFACE and widened 2026-09-24.
  - `readonly.is_read_url` and the module's `boundary_verdict` both say admitted.
  - Sessions 11 and 12 loaded the 1st-degree search live.
- **`person_confirm_search`,** 1 load and 1 search, with its one item a TARGET word (`target=person_a`).
  - A word names pinned entries of the key's `operator_named_live_targets`, by the first 12 hex of their sha256,
    never by a typed name.
  - **The read:** one people search, filtered to his 1st-degree network, for the target's one two-word form. It is
    composed at run time by the shipped `people_search.compose`, and refused before any load unless it is built,
    admitted and 1st-degree.
  - It makes no press, type or scroll, opens no profile, and touches no named-read token.
  - **The rows** are read IN MEMORY: each card's name line is its paragraph's own member link, as sessions 11 and 12
    captured the page.
  - **CONFIRMED only on 1 exact and 0 near** under N6's fold. It also needs the filter kept on the landing, the exact
    row's 1st mark, a member address, no unparsed person card, and a page that is not full.
  - Anything else is NOT CONFIRMED, as counts.
  - **On CONFIRMED only:** her bare slug goes to the gitignored key by the existing key-write path, and the target is
    marked confirmed by its word and path.
  - Her name and the address that carries it reach no file, print or message. The record carries the address
    TEMPLATE.
- **THE STANDING RULE:** a phase whose act reaches a person is refused before any load unless its target is CONFIRMED.
  - Today that is `profile_confirm` (DORMANT), for `person_a`.
  - The writes framework gets the same rule in its own lane: noted, not built.
- **live19** is admitted beside live17 and live18.
- **The checks, red first:**
  - slice r9a failed on r8b (9 of 9 rows) and passed on r9a, for TWO synthetic targets;
  - 20 of 20 mutants were caught;
  - every set re-certified on the installed r9a as on r8b.
- **Found by its first run:** the reader read 0 of 10 cards on the tracked captures served as HTML (28.8, lesson 55).

### 28.3 r9a2: review17c's one change

- **review17c's leak check (I19)** read NOT AS BUILT, GO-ABLE on one change.
  - The phase's reduced skeleton could carry keyed hashes of her slug's tokens in its id references.
  - It could also carry her JOINED name in kept kebab and lower-case attribute values.
  - The runner's whole-word guard missed both.
- **RULED and built:**
  - the phase writes NO skeleton, and no longer reads the page's content at all;
  - the runner's guard on the record and the printed line now folds as a leak scan should: percent- and
    entity-decoded, NFKC, casefolded, marks dropped;
  - it matches every spelling: joined, '+', '-' and '_', and digest prefixes.
- **R9a9's control is no longer blind.** It plants each spelling: as typed, joined, a slug-built id and its keyed id
  hash, NFKC, accented, percent- and entity-encoded, and a digest prefix.
  - The gate's scan and the runner's guard both catch each one, and a clean text reads 0.
  - The first build's scan read 0 on seven of those spellings.
- **A new row, R9a11:** a hostile page CONFIRMS, and every output holds 0 of any spelling.
- **The result:**
  - the first build failed 3 rows;
  - r9a2 passed 11 of 11;
  - 22 of 22 mutants were caught;
  - live19 was re-pinned.

### 28.4 The first sitting attempt, and the consent hook's R9 deny

- **10:03, not started.** The box was not clear: another lane's local test run had begun at 10:03:18, under a 120 s
  timeout. It was reported, and the lead re-checked the box at 10:04:40.
- **10:06, flag_on DENIED by the consent hook** (R9, 9.4 FILE-CONTENT).
  - The runner's text names the browser profile, and r9a's `_mark_confirmed` held an `os.replace` of its own.
  - So R9 read the runner as a mover in a file that names the profile.
  - Nothing was written or run. The dedicated browser was closed (`cdp_browser_close`), the flag was never raised,
    and 0 loads were made.
  - The exact command went to the lead. It was neither retried nor reshaped.
- **RULED and built (r9a3):**
  - the marks go through lane_fs's existing atomic writer, the one the key write uses;
  - the runner holds no replace, rename, copy or move of its own;
  - a new row, R9a12, counts the runner's movers by AST: 1 on r9a2, 0 on r9a3.
  - Slice r9a then passed 12 of 12, and 23 of 23 mutants were caught. live19 was re-pinned.
- **THE HONEST GAP:** the gate and the mutants import the runner, so no check in them reaches the hook's shell-run
  judgement.
  - Measured once beyond the gate: a shell run of r9a3 with no phase (it stops at its usage line, before any
    contact) was allowed.
  - The R9 false positive, a mover of a non-profile file inside a file that names the profile, is on the hook's
    backlog. Nothing in the hook changed.

### 28.5 Live session 19a, the run (10:20 to 10:24, unattended, on a quiet box)

**Run by `live14b`** on r9a3, with the live19 pins of 10:18:21 (head `afeaf587`), in live19, its first sitting.

| start | end | call | exit | C4 |
|---|---|---|---|---|
| 10:21:27 | 10:21:29 | `verify_pins_s14c_r9a.py` (its own hash read first) | 0 | |
| 10:21:29 | 10:21:31 | `preflight_s19.py 1` | 0 | |
| 10:21:38 | 10:21:40 | `os_check` | 0 | |
| 10:21:51 | 10:21:55 | `start_chrome.ps1 -RefuseSessionRestore` | 0 | |
| 10:21:55 | 10:21:57 | `os_check` | 0 | |
| 10:22:12 | 10:22:14 | `flag_on` | 0 | |
| 10:22:27 | 10:22:29 | the account after `flag_on` | 0 | |
| 10:22:29 | 10:22:34 | `tabs_check` | 0 | |
| 10:22:44 | 10:22:49 | `attach_check --only attach_check` | 0 | |
| 10:22:49 | 10:22:51 | `os_check` (added, read only) | 0 | |
| 10:23:07 | 10:23:25 | 1 `person_confirm_search --item target=person_a` | 0 | R 1 = L 1, clean |
| 10:23:57 | 10:23:59 | `os_check` | 0 | |
| 10:23:59 | 10:24:02 | `close_chrome_s14c_r8b.py --port 9224 --pid <pid>` | 0 | |
| 10:24:02 | 10:24:04 | `flag_off` | 0 | |
| 10:24:13 | 10:24:15 | `os_check` | 0 | |
| 10:24:15 | 10:24:15 | `preserve_session_s14c.py live19 live19-s19-2026-11-30` | 0 | |

- **Before Chrome:**
  - CPU 11%, no flag, no lock, and 0 listeners. The only lane processes were another lane's remote-CI wait.
  - ALL-MATCH True.
  - The account read **22 of 40**, matching this lane's own count, so the room was 18.
- **The start:**
  - one listener, the dedicated profile's browser;
  - `flag_on` passed the consent hook, and its record carries session 19;
  - the first status line read "account ledger 22 of 40";
  - `tabs_check` read dedicated, with 1 listener (N9), and `attach_check` read PASS.
- **The load:** load 1 at 10:23:20, surface search, class search, status 200, health clean (walled False, 0
  challenge terms). It was SERVED at the same depth on a different url. The people gate read withhold-raw, and raw was
  not asked.
- **The verdict: CONFIRMED.**
  - Rows read 1: exact 1, near 0, other 0, unparsed 0.
  - Not a full page; the 1st-degree filter was kept on the landing; the exact row draws its 1st mark.
  - The key write: "added", her bare slug, by the existing path. The mark: `person_a:first_degree_name_search`.
  - The record holds counts, closed words and the template. There is no skeleton, no raw and no match file.
- **Totals:** 1 load, 1 of 5 searches, 0 presses, 0 /in/ loads. The account went from 22 to 23 of 40.
- **C4:** R 1 = L 1, the checker's exit 0, no findings.
- **CPU over the call:** 19 one-second samples, mean 25.7%, max 59%.
- **The close:**
  - `cdp_browser_close`, judged the dedicated browser, exited after CDP;
  - `flag_off`;
  - `os_check`: 9224 down, no Chrome on the profile, no lock, no flag. His own Chrome was never touched;
  - preserved as `live19-s19-2026-11-30`: 9 files, identical, no match file.
- **Outside the runner's files** (review17c's item 5): the dedicated browser's own history, and LinkedIn's recent
  searches on his account, keep the search address.

### 28.6 Late messages, and disk

- The lead's messages reached this lane at its turn ends, after their notes on disk had been superseded.
- NOW, FAST, CANCEL, FULL, GATES, GENERAL, STOP and the 09:03 search removal came together at 09:40, after the READY.
- The 09:08 GO on disk was newer, and it won. Nothing from STOP or the removal was acted on, and the lead was told.

### 28.7 THE HEAD, and what follows

- **The change is kit-only** (gitignored). The close-out commits this record.
- **Master** read `afeaf587`, this branch's own head, so there is nothing to merge.
- **Lane CI and `--full`** run on THE HEAD by sha. The FINAL names the ids. **HOLD.**
- **Then r9 resumes in its own order:**
  - the RETENTION converter;
  - `self_prove` reduced;
  - the DocumentWatch;
  - the post-card pick;
  - review18c's list;
  - N16 for the reduced form elsewhere;
  - path (a) dormant;
  - the next fire batch.

### 28.8 Found by building it

The reader read 0 of 10 cards on the first run of R9a4.
- The tracked captures nest each card's outer member link around its name line, as the live page's script builds it.
- Served as HTML, a parser closes the outer link at the inner one's start tag, and the cards are re-parented.
- The gate now builds both the captures and its synthetic pages with the DOM's own calls. The reader itself was
  unchanged, and it reads 10 of 10.

## 29. r9: RETENTION, the standing guard, RG1 to RG3, review18c's list, and the fixed-address reads (2026-11-30)

**Built by `live14b`, offline, with no sitting.** r9 runs in its own order, with the RETENTION converter first. The
lead's notes were each read whole and copied to the runner's gitignored notes folder, the copy's hash equal, then
deleted:

| note | what it ordered |
|---|---|
| R9 GO (`b2becd04`) | r9's items, and item 8's additions (a) to (e) |
| RETENTION DELETE (`a4ff8c0e`) | his word given; the 210 originals and 11 keys deleted |
| R9 RETENTION GUARD (`335d6173`) | the standing guard, red first, in every GO's close-out |
| RG RULINGS (`5c4fad7a`) | RG1, RG2, RG3; the older data copied, not deleted |
| RG ACCEPT (`055df01f`) | the conditions on ruling 6 and on R9b19; a reader census and a dry run |
| S19 PLAN (`bf89b778`) | the plan stands; merge master now; B1, B2, B3 as items 10 to 12 |
| R3 ALERTS (`eba34a69`) | no LinkedIn probe alert exists; (a) re-ruled |
| FORKS B1 B3 (`c790089b`) | R8's key class; B3's per-call cap |
| S19 NO A (`f63031d6`) | (a) deferred to Round T's T4; session 19 re-planned |

### 29.1 RETENTION: the 210 copies, and their delete on his word

- **The converter.** `s19/convert_keyed_skeletons.py` (`2f35ff09`) writes a REDUCED copy beside each keyed skeleton
  in the 11 folders: sessions 14b to 17, the worktree's three and their eight preserved copies.
  - The copy is C-1's reduced form, with N16's positional rewrites: a member link keeps only its position (his own
    reads `self`, the others `m1`, `m2` ...), and id references become `k1`, `k2` ... .
  - An I15-style recovery through each folder's key must read 0. The manifest (`e956b75f`) reads 210 written,
    recovery 0, and the originals unchanged.
- **His word, as the lead quotes it: "Delete them".**
  - `s19/retention_plan_s19.py` (`3e250df7`) re-hashed and re-recovered all 210 copies at 0.
  - The delete was one generated script of literal paths (`f12ad619`), run one folder per run, each file deleted
    only at its planned sha256: 210 originals and 11 shape keys, 11:33:02 to 11:33:18.
  - The consent hook allowed every run. After: 0 originals and 0 keys remain, all 210 copies stand unchanged, and
    every folder's other files are as they were.

### 29.2 The standing retention guard, and every session folder measured

- **The guard.** `s14c/retention_guard_s14c.py` (`f2df2a2e`) is a close-out step over the new session folder:
  - after os_check and BEFORE the preserve;
  - exit 0 is PASS, 1 a DEFECT that blocks the FINAL, 2 REFUSED. A guard that cannot run (an unpinned converter) or
    that crashes has judged nothing: REFUSED, never a DEFECT. That was found late, while the READY was being written,
    as the same flaw review17c found in the destroyer.
  - It counts: keyed files with the folder's key beside them; keyed id hashes; non-positional member links;
    identity-key spellings and their keyed marks; text or labels outside FURNITURE; and entries it cannot read.
  - It runs the converter's own recovery from its pinned bytes. It names no store, no profile and no mover.
  - **Red first:** `--self-test`, 16 synthetic cases. The clean folder passes, each planted class fails on its own,
    an empty folder is refused, and an unpinned converter and a crash are each refused (exit 2). Its first run failed
    2 cases on my own wrong expectation: the keyed form shapes ids as keyed shapes, not as k-hashes.
- **The GO's After block** (`s14c/GO-AFTER-BLOCK.md`, `c2693933`): close, flag_off, os_check, the guard, the key's
  destruction (29.3), then the preserve, only after both read exit 0.
- **The measurement: every session folder, 21, counts only.**
  - 5 PASS; worktree live12 is empty.
  - **Sessions 11 to 14 still held 166 keyed files WITH their keys.** Item 2's ruled scope had been sessions 15-17.
  - live18 and its copy hold 564 keyed id hashes each: r8b's C-1 form, written while N16 was open.
  - Sessions 16-17 hold raw pages and records with HIS spellings only.
  - Her class reads 0 in every folder.

### 29.3 RG1 to RG3: what the runner writes

- **RG1, the belt.** Every page goes through `h._write`. A skeleton holding a keyed shape or a keyed id hash, or any
  raw page, is refused BEFORE a byte is written: STOP-ALL `retention_write_held`, registered as a STOP-ALL kind. So
  "any phase that would write a keyed skeleton stays HELD" is code. By AST, 21 phases reach a direct keyed write, and
  each is held there.
- **RG2: the reduced form is the default** in `load()` and `close_all()`, and a raw page is never kept (recorded
  `raw_withheld_rg2`).
  - A call's own compares read the keyed form from MEMORY (`_kept_skeleton`). The disk holds only the reduced form.
  - contact_info's nested close keeps its root reading reduced. R9b22 runs that STOP path (no keyed shape in its
    file, records, prints or exception); R9b22b runs it under the belt, which holds it.
- **Ruling 6:** under the reduced form, phase_alert_state is a STRUCTURE check. An equal reading says
  `structure_unchanged`, and its record says `text_compared: false`. QA3b measures the limit (a status-text change
  reads `structure_unchanged`), and a q29 run without QA3b fails.
- **RG3, first half:** EVERY tool line's record keeps the run's facts and counts, never the envelope (0
  `reduce_envelope` calls by AST). The re-proof's state keeps only the authorship verdict and his items' activity
  urns.
- **RG3, second half:** `s14c/destroy_shape_key_s14c.py` runs the guard itself, from the guard's pinned bytes. It
  removes the session's `shape.key` only on that PASS, and never touches a preserved copy.
  - Each refusal that leaves the key standing exits **3**: an unpinned guard, an unpinned converter, a guard that
    crashed, a guard whose main() itself raised, and an unlink refused after a PASS (review17c's Q3). The After block
    STOPS before the preserve on it. The test reads the contract, 3: mutant d3 showed that a test against the
    module's own constant would move with the mutant.
  - Its self-test has 10 cases.
- **The preserve REFUSES while a shape key stands** anywhere in the session's folder (`s14c/preserve_session_s14c.py`),
  so it never copies a key. `s19/preserve_r9_checks.py` passes 6 of 6, and its P6 is red on r7b's preserve.
- **Fourteen tool mutants** are caught, each on its own FAIL line: six of the guard, six of the destroyer and two of
  the preserve (29.6).

### 29.4 The older data: copies only, a reader census, a dry run

- **Copies, not deletes.** `s19/convert_older_s19.py` (`6f7e4faf`) runs the same converter. It wrote 183 reduced
  copies beside their originals, with recovery 0 and the originals unchanged (manifest `940eb871`):
  - 159 keyed skeletons (sessions 11-14);
  - 6 C-1 skeletons (live18 and its copy);
  - 18 raw pages (13 of session 16, 5 of session 11).
- **The reader census.** `s19/reader_census_older.py` (`83c15809`) parses paths and globs by AST over 1,699 code
  files. Its self-test is red first.
  - 26 readers of the 183 or the 8 keys. None is standing code, so each is RETIRED: 14 older runners, 5 older copies
    of the entry-refusal checks, and 7 finished lanes' scratch tools.
  - r9 reads none of them.
- **The dry run.** `s19/retention_plan_older_s19.py`: exactly 183 originals and 8 keys would go. The 7 keyed records,
  316 copies and 390 other files stay.
- **The delete, on his "Delete them" (12:39) and the lead's GO, with review17c's read of the copies (13:29 to
  13:31).**
  - The dry run, re-run, EQUALS the first one by name and sha256, and every copy reads recovery 0.
  - The delete is the 210's pattern: one generated script of 191 literal paths, run one folder per run, each file
    deleted only at its planned sha256.
  - After: 183 originals and 8 keys deleted, 0 remaining; the 183 copies and 703 untouched files are unchanged by hash
    (`deleted-older.json`).
  - Both batches were UNLINKED, not overwritten. The lead's later addendum asks future retention deletes to
    overwrite first.
- **Waiting, untouched:** a twin tree under `_state/preserved/worktrees-2026-11-28/` (10 keys, keyed skeletons, raw
  pages and keyed records) goes through the same pipeline after session 19 closes.

### 29.5 r9's items, as built and red first

| item | what | rows |
|---|---|---|
| 1 | self_prove writes the reduced form | R9b1 |
| 6 | N16: positional ids in the reduced form | R9b2 |
| 3 | the DocumentWatch around `_fire` | R9b3 |
| 4 | the post-card pick; the rail's menus are furniture | R9b4 to R9b6 |
| 5 | review18c's list: F6, F7, F4, F10, F12 | R9b7 to R9b11 |
| RG | RG1 to RG3, ruling 6, R9b19's condition | R9b12 to R9b22b |
| 10 (B1) | the fixed-address route kind, home_feed, own_school | R9b23 to R9b26 |
| 11 (B2) | this session's reduced alert baseline; (a)'s expected delta | R9b27, R9b28 |

- **Slice r9:** 29 of 29 on r9, and all 29 fail on r9a3.
- **The runner's mutants:** 29, each caught by its named rows. Four first runs showed the rows needing re-aims:
  - m04's ignored order is R9b4's to catch;
  - m06 showed R9b6 passing with P-1's prefix check removed (`_repick_control` carries the same words), so R9b6 now
    pins P-1's own condition;
  - m25 was caught only by `load()`'s own boundary, as a crash of R9b24. R9b24 now requires the fixed kind's OWN
    refusal at fire time;
  - m26 was hidden by `_fixed_read`'s own refusal. R9b25's no-key case is now a two-rank call, refused before its
    FIRST load.
- **The gate mutant** (QA3b dropped) is caught.
- **B1's conditions:** the address comes only from the runner's table; rank 13's segment comes only from the
  gitignored key; there is no press verb, by AST; the address is admitted again at fire time; the belt applies.
- **R8:** his school's segment goes to the key's new class `own_school_segment`. The lead ruled the class added once,
  by a written script with a backup and a read-back (21 to 22 classes, every other class equal). The shipped matcher
  loads every list class whose name does not start with "_", so the segment is a needle.
- **B3 is NOT built.** (a) is deferred: the shipped alert tools refuse a location, and the list returns facet names,
  never values. It goes to Round T's T4.

### 29.6 The merge of master `7e5cf8fa`, and the re-certification

- **The merge.** live-s13 fast-forwarded ONCE, `760fd4af` to `7e5cf8fa` (bank18 landed). It brought 16 files: census
  scripts, tests and records. There was no module of the runner's closure.
- **The gate's NAMED DIFFERENCES for r9:**
  - q29's QA1 and r5's R5a to R5b3 read the REDUCED copies of the deleted originals. QA6 states the old baseline's
    refusal.
  - q29's QA3 and QA3b are RG2's, as in 29.3.
  - r7b's M1 and M1b read the record's counts (RG3).
  - r8's fire_queue rows read the capture queue frozen at `760fd4af` (bank18 banked ranks 167 to 169).
  - R8l's synthetic post sits in its card.
- **The re-certification of the installed r9** (13:45 to 14:19, then the two fixed tools at 14:19 and 14:20) ran
  every set, beside r9a's full
  re-certification of 09:21. r9a2 and r9a3 were certified by slice r9a, main and the mutants.

| set | r9 | r9a, 09:21 |
|---|---|---|
| gate: main, phase, r1, r2, c14 | 31, 20, 16, 16, 30, all passed | the same |
| gate: q29 | 15 of 15 | 13 of 13 (QA6 and QA3b are r9's) |
| gate: r5, r6, r7, r7b, r8 | 34, 10, 23, 11, 20, all passed | the same |
| gate: r9a | 12 of 12 | 10 of 10 (r9a2 and r9a3 added R9a11 and R9a12) |
| gate: r9 | 29 of 29 | r9's own; all 29 fail on r9a3 |
| table; tabs (r7b); K5 to K7; E5's veto; the close set | 10; 18; 5; 3; 31, all passed | the same |
| q6; lane_fs; the r8b close; os_check | 22; 3; 13; 5, all passed | the same |
| the entry refusals; I3 and I15 on the installed runner | output identical to r9a's | |
| the preserve: r9's checks | 6 of 6 | r9's own |
| the preserve: r7b's checks | 4 of 5: P5 is a NAMED DIFFERENCE | 5 of 5 |
| the guard's self-test | PASS, 16 cases (after the fix below) | r9's own |
| the destroyer's self-test | 10 of 10 (after the fix below) | r9's own |
| the older census's self-test | CANNOT RUN: below | r9's own |
| mutants: the runner's, the gate's, the tools' | 29 of 29; 1 of 1; 14 of 14 (after the fix below) | |

- **r7b's P5** runs the preserve on a folder that still holds its key, and r9's preserve refuses it: "the session's
  shape key stands: destroy it first". r9's own checks run P6 with the key standing (refused) and P5 after its
  destruction.
- **The tool mutants are now counted on their own FAIL lines only.** The re-certification showed g5 (the guard's
  refusal to run read as a DEFECT again) caught only because the refusal escaped the self-test, which died with exit
  1 before its own check.
  - Both close-out tools' self-tests now read each exit as the CLI's caller does, so any escape is a FAIL line.
  - The destroyer's own except for a crash was untested: the guard's main() now refuses its own crashes, so the
    "guard that crashed" case never reached it. A fifth refusal case, a guard whose main() itself raised, reaches it.
    The control: mutant d5, which removes that except, passes the self-test without the fifth case and fails with it.
  - g6 (the guard's crash read as a DEFECT), d4 (an unpinned guard's refusal escapes), d5 (a crash escapes) and d6
    (a guard that judged nothing, its key standing, read as nothing to keep) are new.
  - The guard's summary counted its folder cases only ("14 cases" of 16). The destroyer re-pins the fixed guard.
- **The older census's self-test cannot run.** It took its fixture from the batch it censused, and the delete removed
  the batch: lesson 61, on the census itself.
  - A re-parse with the census's own scanner, over a synthetic table of the batch's 12 folder names, shows a blind
    spot. A path bound by a for-loop over a literal table reads as unknown. So the census did not list the older
    converter, the dry run or itself, though each reads the batch by design.
  - The census is finished and RETIRED. The check that no standing code read the batch is this table: every standing
    set passes after the delete.

### 29.7 Session 19's plan, as the lead re-checked and re-planned it

- **At most 17 loads, counted per call, and 0 searches,** in live19. The room was 30 at 12:36.
  - fire_queue 164, 147 and 148 (3 loads); fire_queue 143 (2); home_feed (1);
  - line 4, self_prove (2); line 5, del_sched_read (2); line 6, del_own_activity (1); line 7, del_own_post (3);
  - own_school (1); fire_queue 13 (1); line 8, del_own_comment, only if line 7 met no comment of his (1).
- **R7's dependency is code:** del_own_activity is in SELF_BLOCK, so it is refused before any load unless line 4
  proved E5 in this session.
- **Not in session 19:**
  - (a), deferred to Round T's T4;
  - (b)'s company-Page alert, (c)'s undo and (d)'s unsave, which are another lane's tool builds;
  - rank 162, which fits no route kind;
  - the profile ranks.
- **The hook's judgement of the real command shape,** read once (lesson 57): the installed r9 runner, run by shell
  with no phase under live19, printed its usage line and was ALLOWED. No flag was raised, and live19 was unchanged.

### 29.8 r10's list (recorded, not built)

- **N-RG1b** (review17c): 12 reachable writes still hand the keyed form to the belt. press_open's `save=True` default
  (16 of 19 callers) STOPs after its press with no close. close_opened's `editor_not_closed` becomes
  `retention_write_held`. None of these is on session 19's lines.
- **N-RG1c** (review17c): the belt reads `.html` only, so a keyed `.json` or a raw `.txt` passes it. No r9 path writes
  either, and the close-out guard catches a keyed `.json`.
- **Future retention deletes overwrite before they unlink** (the lead's addendum): the state disk spins, with no TRIM.
- **Before the twin tree's reader census** (29.6): its evaluator binds a loop's names over a literal table, and its
  self-test builds its own targets, each shown failing first.
- B3, the cap of 4 and B2's alert baseline wait for T4.
- The twin tree's conversion waits until after session 19.

### 29.9 The consent hook's denies, each reported with its command, none retried

- A Write whose content named the session store's file name, in a recon's label set.
- A heredoc that ran `compile()` on a value built at run time (R6).
- Twice, a shell command that made a script and ran it in the same line (R9).

Each was reported with its exact command. The work went on by a different route that the hook judges in full: a
file written by the Write tool, then run.

### 29.10 THE HEAD

- **THE HEAD is this commit,** on master `7e5cf8fa` (merged once, by fast-forward). The installed runner and gate are
  r9's.
- **live19's pins come after this commit.** `pins_s14c_r9.py` writes them, and `verify_pins_s14c_r9.py` checks them:
  r9's verifier, with the close-out tools and the converter pinned by name, and the runner rebuilt from r9a3, r8b and
  r7b in memory.
- **Lane CI and the full matrix certify this commit by sha.**
- **The installed r9a3 gate is RETIRED.** No live session runs on r9a3; the next GO names r9.
- **HOLD** for the cold review and the warm re-checks.

### 29.11 Two more before the GO: the re-proof's closed words, and every close-out case shown failing

The lead's note R9 TWO MORE (`3d80557d`, from review17c's r9-final; acked hash-equal at 14:53) ordered two items
before the GO.

- **1. The re-proof's REPROOF state, its error record and its print keep closed words only.** review17c's I25 had
  found that `phase_reproof` on `ac09f531` copied `refused`, `pages_loaded` and `self_signal` verbatim, and that its
  print echoed `pages_loaded`. It was ruled into r9 at 13:3x and had not been built.
  - Two edits in `patch_s14c_r9.py` (43 edits now): `refused` and `self_signal` go through `_closed_word`, and
    `pages_loaded` through the int form that del_sched_read already uses. The error's record goes through
    `_closed_word` too: the same class, in the same function.
  - The runner is `60722bec`. Its gate, `a248be56`, adds R9b29: three envelopes (the shipped contract's, names
    planted in every closed slot, and an error carrying a name), read through REPROOF, the record and the prints.
  - **Red first:** R9b29 fails on `ac09f531`: the planted name 4 times and a member link in the adversarial mode, and
    once in the error's record. Slice r9 reads 30 of 30 on the fix.
  - review17c's I25, run in this lane's scratch, reads the same. On `ac09f531` its adversarial mode finds 3 spellings
    and a member link in REPROOF and a spelling in the print. On the fix it reads 0, and its realistic mode reads 0 on
    both.
  - Six runner mutants, one per closed field (m30 to m35), each turn R9b29 red. Installed: slice r9 30 of 30, main
    31 of 31.
- **2. Every case of the two close-out self-tests is shown failing.** The re-certification's 14 tool mutants were each
  caught, but they turned only 7 of the guard's 16 cases red, and 7 of the destroyer's 10.
  - review17c's ten case mutants (its I27) are folded into `s19/mutants_rg_tools.py` as g7 to g13 and d7 to d9, with
    their anchors and target cases. The guard and destroyer code did not change.
  - The harness now runs each tool's self-test unmutated first and takes its cases from that run. It fails unless
    every case prints FAIL under some mutant, and every mutant turns its own target cases red.
  - **All 24 mutants are caught,** and every case is shown failing: 16 of 16 and 10 of 10.
  - **The control:** without review17c's ten, the harness reads 7 of 16 and 7 of 10, names the same 12 cases review17c
    named, and exits 1.
- **The hook's judgement,** read once on the new runner: a run with no phase under live19 printed its usage line and
  was ALLOWED. live19 was unchanged.
- **Lines 5 and 6 are HELD from session 19** (the lead's note R9 LINES 5 6, `79aa0611`, from review18c's r9
  section; acked hash-equal at 15:14).
  - Line 5 (del_sched_read): the tool's own try/except swallows the watch's STOP, so friction would read as a SKIP;
    and a document the tool's own press starts is counted only at reconcile, so its in-tool spacing is not held.
  - Line 6 (del_own_activity, the irreversible R-2): F4 (the trigger re-checked at press time) and F9 (the kind from
    the element, not the caller) do not hold for it.
  - **Session 19 is at most 14 loads and 0 searches:** fire_queue 164, 147 and 148 (3); fire_queue 143 (2);
    home_feed (1); line 4 (2); line 7 (3); own_school (1); fire_queue 13 (1); line 8, only if line 7 met no comment
    of his (1).
  - **r10's list adds:** line 5's fixes, red first with the shipped try/except (a STOP kept in `_FRICTION` before it
    re-raises; a press-started document counted at its request; R9b3's stub given the tool's real shape); F4 and F9
    for R-2, and F9 for K-1; and P-1's unmeasured label on his own post ("Open control menu"), which line 7 either
    presses or refuses, both safe.
- **THE HEAD is this commit.** live19 is re-pinned after it, and lane CI certifies it by sha.

## 30. Live session 19, on r9: eleven loads, two refusals, and the guard's first false positive (2026-11-30)

**The orders.** Each was read whole, copied to the runner's gitignored notes folder with its hash equal, and deleted as
the ack:
- the GO for session 19 on r9 (`e07a9978`, 15:3x), on the READY (`e0d98a58`), the delta (`7beea403`) and THE HEAD
  `ade0c919`, after review19c (cold, GO-ABLE), review18c (lines 7 and 8 GO-ABLE; 5 and 6 HELD) and review17c (HOLDS);
- `_TEAM_LEAD_GUARD_PLACEHOLDER.md` (`ee923f43`, 15:5x): the guard's one-allowance fix, ruled (30.3).

### 30.1 Before load 1

- **The box** (15:42): CPU 11%, no listener on 9224, no flag, no lock; other lanes' CI waits only.
- **The pins (C1):** the verifier `0eaaa661`, its own hash read first, read ALL-MATCH True on live19's pins (written
  15:15:21, naming THE HEAD). The checker is `a40a8f52` and the preflight `4d826910`.
- **The budget (C6):** the account read 10 of 40, the plan of 14 loads fit now, and the room was 30.
- **The dedicated Chrome** started with session restore refused, as one listener, judged the profile browser.
- **C3:** live19 held no self file. **C4:** the key's `own_school_segment` class held 0 entries. No `DEBUG` variable.
- **After flag_on:** the first status line read "account ledger 10 of 40", equal to my own count. tabs_check: the
  dedicated browser, one listener, no LinkedIn page. attach_check: PASS. N9: one listener.
- **The items for lines 7 and 8** came from the gitignored items the plan names (deletes33 15.3: his own post with
  comments), checked to be among the rail's own ids, and went to live19's gitignored items files. No id went on a
  command line, and none was printed.

### 30.2 The calls, in the GO's order (C4 after each)

| call | phase | exit | loads | what it read |
|---|---|---|---|---|
| 1 | fire_queue 164, 147, 148 | 0 | 3 | 164 served exact; 147 and 148 at the same depth on another address |
| 2 | fire_queue 143 | 0 | 1 | redirected one level deeper (planned 2) |
| 3 | home_feed | 0 | 1 | served exact |
| 4 | line 4, self_prove | 0 | 1 | his root; E5 proven for the session (planned 2) |
| 5 | line 7, del_own_post | 0 | 2 | the re-proof established (9 items); the permalink exact; P-1 REFUSED; the post unchanged |
| 6 | own_school | 0 | 1 | his first education entry; its segment to the key only (the class 0 to 1) |
| 7 | fire_queue 13 | 0 | 1 | his school's people page, at the same depth on another address |
| 8 | line 8, del_own_comment | 0 | 1 | the permalink exact; 15 comments, 6 his; K-1 REFUSED; the post unchanged |

- **Totals:** 11 loads, 0 searches and 0 presses. The account went from 10 to 21 of 40. Every load read status 200
  with clean health, at least 20 s apart, and no friction signal appeared.
- **C4 held on every call** (rows in the call equal to the runner's own count). After call 4, my first checker run
  was given 7 rows before the call, where 6 stood: the runner's own line read "session ledger 6 of 40" before the
  call. It read 0 rows. Re-run with 6, it read 1, with no findings. Both outputs are kept.
- **P-1 refused, safely.** Line 7's structural pick found the card and the trigger's place, but the trigger's label
  did not carry the closed prefix measured live. So nothing was pressed, the owner veto read False, and R-1 and K-1
  did not run. This measures P-1's label on his own post for r10.
- **K-1 refused, safely.** Line 8 found 6 comments of his among 15, but no options trigger by its structural aim, so
  nothing was pressed.
- Lines 5 and 6 were not called (HELD), nor (a), (b) to (d), rank 162 or the profile ranks.

### 30.3 The After block, and the guard's first false positive

- **Steps 1 to 3:** the close went by the browser's own close and the browser exited; flag_off; os_check found no
  listener, no profile process, no lock and no flag.
- **Step 4, the guard (`f2df2a2e`): DEFECT,** one non-positional member link in one record, every other count 0.
  The block STOPPED there, and the key stood.
- **Located read-only, by file, field and shape only:** live19's self_prove record, its `landed_template`, which read
  `/in/<segment>/`. That is the runner's own `path_template` placeholder, written for every non-route segment: his
  slug had never reached it. The guard's member-link rule, the converter's `recovery()`, admits only `self`, `me`,
  `m<N>` and `x`. Line 4 had never run under the guard: session 18 held it.
- **RULED (GUARD PLACEHOLDER): the smallest fix, in the guard only, red first.** The guard is now `aa2f42ea`, and the
  old one is kept beside it.
  - A member-link segment that is EXACTLY the literal `<segment>` is counted as an allowance and printed, never as a
    member link.
  - A real-shaped slug in the same field still fails, and so does each of eight near misses: `<segment>x`,
    `<Segment>`, `<segment`, `segment>`, `%3Csegment%3E`, `<segment>.`, `<<segment>>` and `<segment>>`.
  - Without the allowance, only the placeholder row fails. The guard's self-test reads 26 of 26.
  - The destroyer (`7dd6fcf9`) pins the new guard, and its self-test reads 10 of 10.
  - All 30 tool mutants are caught, each on its own FAIL line, and every case of both self-tests is shown failing.
    The six new mutants drop the allowance, loosen it (to a prefix, to any case, to a percent-decoded match, to its
    brackets stripped) and widen it. My first widening mutant was not faithful: it also took the allowed segments
    and drove a count negative. It was replaced, and both runs are kept.
  - The converter, the runner and live19's pins did not change.
- **Resumed on review17c's HOLDS** (the lead's note AFTER RESUME, `35c20a4d`). review17c read 19 near-miss forms
  still DEFECT, the change confined to the allowance, and live19 passing for the right reason: 1 placeholder, 194
  positional and 0 other `/in/` segments.
  - **Step 4, the guard `aa2f42ea`** (its hash read first): PASS, every count 0. It used one placeholder allowance
    and his proven slug's one; 0 of 31 records and 0 of 10 skeletons fired.
  - **Step 5, the destroyer `7dd6fcf9`** (its hash read first): it ran the guard itself (PASS), then destroyed
    live19's shape key.
  - **Step 6, the preserve:** `live19-s19-r9-2026-11-30`, 41 files, identical, none excluded.

### 30.4 The loads and the tallies

| load | at | call | surface | status | health |
|---|---|---|---|---|---|
| 2 | 15:44:50 | fire_queue 164 | explore-career-insights | 200 | clean |
| 3 | 15:45:13 | fire_queue 147 | learning | 200 | clean |
| 4 | 15:45:42 | fire_queue 148 | company | 200 | clean |
| 5 | 15:46:20 | fire_queue 143 | learning | 200 | clean |
| 6 | 15:46:52 | home_feed | feed | 200 | clean |
| 7 | 15:47:24 | line 4, self_prove | in (own) | 200 | clean |
| 8 | 15:48:23 | line 7, its re-proof | in (own) | 200 | clean |
| 9 | 15:48:46 | line 7, the permalink | feed | 200 | clean |
| 10 | 15:49:30 | own_school | in (own) | 200 | clean |
| 11 | 15:50:15 | fire_queue 13 | school | 200 | clean |
| 12 | 15:50:43 | line 8, the permalink | feed | 200 | clean |

- Load 1 is session 19a's search (10:23). The session's tallies: 8 pages, 3 of his own, 0 of other members, 0
  searches, 0 presses, and 0 presses that loaded a document.
- The account read 21 of 40 at the close.

### 30.5 r10's list gains

- **review17c's guard residual:** a value AFTER an exact placeholder (a later segment, a query or a fragment) now
  passes, though path_template cannot write one. Grant the allowance only when the WHOLE string is a pure template.
- **review19c's `people_gate_own.json` cache:** 2 unkeyed digest prefixes of his own identity, by design. Key it or
  drop it.
- **P-1 on his own post:** the trigger's label did not carry the closed prefix, so P-1 refused (30.2). Measure the
  label, then aim the press.
- **K-1 on his comments:** 6 comments of his, and no options trigger by the structural aim (30.2). Measure the
  comment's options control, then aim the press.

### 30.6 THE HEAD

- **THE HEAD is this commit,** on master `7e5cf8fa`. There was no merge, because master had not moved. Lane CI and the
  full matrix certify it by sha.
- **r10 is next.** Its list is in the READY, the delta and 30.5.

## Lessons (for the orchestrator to harvest)

1. **`Path.write_text` on Windows writes CRLF.** Three patch scripts turned
   an LF file CRLF this session, and one assembly refused on it. A patch
   writes bytes.
2. **An idempotent patch cannot test "the new text is present" when the new
   text CONTAINS the old.** The skip rule re-applied three edits whose
   replacement began with their anchor, and duplicated them. A recursive copy
   of one function was caught by a count. The skip has to test the old text's
   count outside the new.
3. **A watch entered before a load counts the load's own document again**,
   unless the meter marks it as the load's. The first fix of round 1's
   MAJOR-3 did exactly that, and check R3 caught it.
4. **`no_wait_after` trades a click timeout for a pending navigation.** The
   next page read blocks on the commit, then raises "execution context
   destroyed", so an error path skipped the landing judge. The click must
   wait for the navigation it counted. Measured by the warm re-check.
5. **A label rule judged by words admits a toggle.** A switch labelled with
   an allowed word was pressed, and its flip was invisible to a text digest.
   A control's role and state must refuse before its words are read.
6. **An order can name a source disk does not hold.** The identity key's
   operator class holds no member id, so the order's source for rank 69
   cannot be met as written.
7. **An equality proof carries a close-out only across prose.** The round-4
   message asked for docstring-only equality from r4, but the R3 ruling had
   added code after r4. The close-out had already run on the final sha, and
   the AST delta names the three code statements. So the claim the message
   asked for is replaced by a measured one.
8. **A stop-line list kept by hand drifts from the runner.** The first READY's
   section 3 named 4 of the runner's 22 STOP-ALL kinds. Three of them,
   `press_outcome_unread`, `save_request_on_close` and the R3 ruling's
   `self_member_changed`, were missing even from the prose. `stop_lines_check_s14.py` reads the kinds by
   AST and refuses a section 3 that misses one. It was red on the committed
   text and is green now, so it is a candidate for INSTRUMENTS 122.
9. **A close that leaves no trace cannot be judged afterwards.** Both stops
   left byte-identical skeletons and no record of which close steps ran, so
   the cause stays UNVERIFIED. A close path records each step it took before
   it raises.
10. **A stop must record what was read before it.** Phase 1's top card, menu
    and editor routes survive only in its run log.
11. **A close rule first meets its control live.** The Open-to-Work close was
    built before anyone had pressed Edit, and the editor is a native
    `<dialog open>`. The STOP-ALL is what made that first meeting safe.
12. **A ruling by content has to be read against the code, not the table.**
    The 14b table named phase 1 by rank 31's press. Its function carried
    three more self-presses, and the ruling's words put all three out. Only
    reading `phase_profile_s14` against those words found them.
13. **One port number can have two listeners on two addresses.** A second
    Chromium whose `127.0.0.1` bind failed listened on `::1`. A judge that
    reads only the first listener row, or connects to `127.0.0.1` alone,
    sees one browser where there are two. Read the whole listener set.
14. **Bash reads a running script from its byte offset, so an edit lands
    mid-run.** The final pass's script was edited while its chunk 2 ran.
    When chunk 2's last run returned, bash went on from its old offset into
    the new text, and ran chunk 5's last four steps. They were all
    read-only, and the one file they rewrote came out byte-identical, by
    sha. Copy a script before editing it while it runs, or wait for it to
    end.
15. **A protected setting's value is not where its key is documented.** On
    Windows, Chrome 158 wrote "continue where you left off" to `Secure
    Preferences` only, measured on a throwaway profile. A guard that read
    `Preferences` would have recorded "absent" exactly when the setting was
    set.
16. **A runner written for live pages makes its offline checks wait in real
    time.** The runner's settles, close polls and late watches sat idle on
    synthetic pages: 74 minutes of a pass, with the box 86% idle. A check
    harness needs its own clock from the first day. It should name the few
    checks that test a wait itself, and run its independent sets side by
    side.
17. **A restore judged on the whole address fails where the site adds keys
    and never takes them back.** On the AI route, the Easy Apply press added
    `origin` and `referralSearchId`, and the press back left them. The toggle
    and all 25 ids came back, and the judge still read RESTORED False (12.2).
    A round trip's judge has to know which keys the site owns, measured on a
    capture before the live press. (Corrected in 13.1: the judge already
    ignored `origin`; `referralSearchId` alone failed it. See lesson 20.)
18. **A scroll pass that tests for the bottom first can end before its first
    scroll.** "1 step" read like a pass, but the scrolled skeleton was
    byte-identical to the first, so the pass measured nothing (12.2). Count
    the scrolls made, not the loop's steps, and compare the skeletons before
    and after.
19. **A git hooks folder held in a shell variable reads as the consent hook's
    protected folder.** `$GD/hooks/` was denied by name (R2), and nothing ran.
    Read with the Read tool, or spelled as a literal path, it is judged by its
    path, as the denial itself says.
20. **Name a STOP's cause from the judge, not from the reading.** 14b's
    reading showed two keys left over, and section 12 named both. The judge
    already ignored one of them (13.1). Run the judge on the reading's names
    before naming its cause.
21. **A check set that runs near its bound on a quiet box fails on a shared
    one.** The close set took 106 s alone. With other lanes' tests holding
    the CPU at 96 to 100%, it could not finish in 115 s, and a real-time
    check failed (13.5). Keep each step well under the bound, and run the
    checks a delta reaches on their own.
22. **A page under a debugger is not the page a person sees.** With
    Playwright attached, a minimised window rendered at 60 frames/s and read
    visible and focused. Detached, the same window was hidden, at 0 frames/s
    (13.7). Measure a window's state with the client the run uses, and say
    which client that was.
23. **A walk up from a landmark cannot find what is below it.** C2 started at
    main and went up, and 14b's page scrolls two levels below main (13.7, N1).
    Start the search where the content is.
24. **An order can arrive after the work it orders has shipped.** The
    orchestrator's "build r2" message, holding the review's five items,
    reached this lane after r2's READY. Two items were missing from the head
    (13.9). At every HOLD, check each order that has arrived against the head,
    and recall a READY that lacks one.
25. **A negative measured under one condition is not a negative.** "Page.bringToFront
    did not take the foreground" held for a covered window with recent input.
    Chromium's source shows the call does take it once Windows' foreground lock
    times out (13.10). Before ruling an act safe on a "did not happen", name
    the conditions under which it would happen, and measure those.
26. **The guard that ends a session must keep what it read.** The article
    guard read the address, raised STOP-ALL and kept nothing, and the phase
    re-raises a STOP-ALL past its own record. So 14c knows only that the
    path was neither of two names (14.3). Lesson 10 reached the phase stops,
    not the STOP-ALL path. A guard writes its reading before it raises.
27. **Escape closes only what a page wires to it.** The AI route's All
    filters panel is an `aside` that holds the focus. It stayed open through
    3 Escapes and a re-press of its own trigger, and only its own Close
    closed it (14.3). A close order that starts at Escape spends its time on
    such a panel. The words a panel draws when it opens tell which close it
    has.
28. **A nested close is judged where the page went, not where it was.** Rank
    30's form opens inside the contact overlay. Its close was judged against
    the overlay's address, but the page had gone back past the overlay to
    his root, by one Escape or by two (14.10). The judge read "not closed"
    over a skeleton byte-identical to his root's first. When one opening sits
    inside another, the inner close must also accept the outer one closing
    with it. The page's return to its own first state is the strongest
    evidence of a close.
29. **A handle dies with its document.** The attended close kept a popup
    handle from before the press. Rank 145's Escape loaded a new document,
    and the next use of the handle raised, which ended the session (15.2). A
    check that may outlive a navigation re-takes its handles, or reads the
    page as new.
30. **A pin over the files you named cannot see the files you import.** The
    live16 pins hashed 5 tracked files. Master then changed 12 modules the
    runner imports, and a re-pin of the head alone would have read ALL-MATCH
    (16.4). Pin the import closure, found by importing the code, and compare
    it module by module.
31. **"Back to its first state" is judged on what the page does not change
    by itself.** Rank 30's stop came back on a quiet box (17.3). The skeleton
    at the stop was his root's first in 5,870 of 5,871 lines, and the one
    line was a container's inline style, one character longer. Lesson 28's
    rule, applied byte for byte, would have read "not closed" again. Measure
    what the page changes on its own, on the sitting's own pair of
    skeletons, and mask it before the rule is written.
32. **A guard read at three points needs a case that reaches each one.**
    r4 checks for a new document before a close's read, after it, and when
    it raises. Q29b's handle raised, so it reached only the third. The
    review's mutant M2 dropped the first two and still passed the slice.
    Q29h, a read that returns over a new document, kills it (17.8). For each
    point a guard adds, name the case that reaches only that point.
33. **A window in time is a date and a time.** At the 14c-quater close-out,
    a listing filtered by time of day alone matched task outputs from three
    days before. They read like other lanes' test runs inside the sitting:
    1,174 tests ending at 11:50, a consent-hook red team at 11:50:39. The
    same listing with dates showed none on that day, so the record says the
    box was quiet. Filter on the full timestamp.
34. **A late arrival that is tested only at one point is a race.** F4's
    first fix read the press's late document at the press's reconcile. Under
    load it met the reads mid-way instead, and read `press_outcome_unread`
    (18.2). A rule for "something came late" covers every point where it can
    come, and is shown under load as well as alone.
35. **A walk that looks only inside lists misses a record inside a record.**
    N 44's bar looked for `link` in the dicts directly inside a list. The
    follower records carry it one level down, in `member.link`, so the bar
    read 0 links over 9 rows. Its stubs had put `link` at the top of each
    record, so the check passed offline (19.3). A bar is shown on the tool's
    real envelope shape, from its own tracked capture or tests, before it is
    trusted live.
36. **A mask built from the stops' own pairs held at the next meeting.**
    Rank 30 false-stopped twice on a page back at his root. The mask was
    drawn from 14c-quater's measured pair: one inline style, nothing else.
    Session 15 met the same one-line difference live, and the close read
    clean (19.3). Fix a false stop from the evidence of the stops
    themselves, and keep the mask as narrow as that evidence.
37. **A delta built while its kit is under review stays beside the kit.**
    r7 was installed into `runner_s14c.py` (17:16:36), and its checks were
    written into the pinned gate file (17:13:55), while review16 read r6.
    The pins then read False (the orchestrator, 17:18:21). The review ended
    before the delta's note existed, so the GO had to park r7 and restore
    both files byte for byte before the verifier could read True (21). Build
    a delta in its own files, and install it only once the review that
    covers it has read it.
38. **A tool's refusal and its success can name their rows differently.**
    `linkedin_connections` refuses with `rows: []` but answers through
    `shape.envelope`, which puts the rows under `results`. r7's first
    draft read `rows`, so on every success it would have read 0 rows and
    answered "absent from page 1": a NOT CONFIRMED with no error (20.8).
    Reading the code that builds the success caught it before any check
    ran. R7l now pins that shape from the shipped code, and a mutant shows
    R7f catches the old read. Read a tool's answer shape from the code that
    builds the success, never from the shape of its refusal.
39. **A hook that judges the script a command runs sees only a literal
    invocation.** A wrapper script, a `$PY` variable or an env prefix hides
    the script it runs (22.1). So a proof under such a hook names the
    interpreter and the script by their literal paths. Otherwise it proves
    nothing about the script, however the run ends.
40. **A fix that makes state last the rest of a process changes every check
    that runs several calls in one case.** r7 refuses every load once a
    STOP-ALL is pending. Slice r5's friction checks had run six landings, and
    a 429 and then a 999, in one case each, so every load after the first
    stop read as refused (22.4). Each case now starts as a new call's process
    does. When a fix adds state that lasts the process, give each check case
    the fresh process it stands for.
41. **A digest of a name in a tracked file is the name.** 22.5 quoted the
    first 12 hex of an unkeyed sha256 of a key entry, copied from a probe's
    output, and it was pushed on a public ref. A 12-hex prefix reverses from
    a list of names in minutes. The pre-commit identity gate holds the key,
    yet it did not refuse it; I8 does (23.1). Quote a probe's verdict and
    counts, never its digests, and give the gate the digest check.
42. **"Exactly one on the page" is not "exactly one".** The connections page
    draws about 10 of his newest connections on its first render, and the
    tool does not scroll. So a single exact match there can never prove
    uniqueness, and the cap can never fire (23.4). Before a rule counts
    something as unique, prove the reading saw the whole set. Otherwise the
    rule cannot confirm.
43. **A recalled premise can be measured in one launch.** review17c's N1
    rested on "a repeated switch keeps its last value", which it could not
    test. One throwaway launch showed the FIRST folder in use on this build
    (23.5). The fix leans on neither: it refuses the repetition. When a fix
    rests on a platform's behaviour, measure it, and prefer a rule that holds
    either way.
44. **A landing can load a second document with no press.** Session 17
    planned purchases at 1 load. Its landing gained a query and loaded a
    second document 4 s later, with 0 presses, and the runner counted it by
    hand (24.2). The plan's sum was the GO's cap, so the tail's last line
    came off. Count a line by what its page has been seen to load, not by
    its one address, and put the lines a sitting can lose at the end.
45. **A command line is judged by the arguments the program receives, not by
    its text.** The old os_check found its profile switch by a pattern on the
    command line's text. One launch put the only mention inside another
    switch's quoted value: the browser ignored that folder, and the old
    judge accepted it (25.1). r8 splits the line as the browser's own parser
    does, and accepts one whole canonical argument only. Judge what the
    program parses, with the program's own splitter, and refuse every other
    form.
46. **When a rule names one thing, its new source must not be a parameter.**
    Session 18 runs in live18, where the kept Page file is absent. The first
    fix took the Page from a caller item, which would let any Page's people
    tab load. The queue's own words, "the Page session 15 fired on", caught
    it before any check ran. The route now reads the kept Page only, this
    session's or live17's (25.2). When a fix moves where a named value comes
    from, keep it that named value.
47. **A red-first check that crashes on the old code has not shown it red.**
    Slice r8's first run on the build before live18 raised an AttributeError
    at the new constant, so the slice ended after 6 of its 15 checks (25.6).
    A crash proves only the crash: the checks after it never ran. The case
    now reads the constant with a default of its own, and the old build runs
    every check and fails exactly the two new ones. Make the old code RUN
    through a red-first check.
48. **Windows PowerShell 5.1 hands a parsed JSON array down the pipe as one
    object.** os_check_r8's judge-file mode read one `false` for the whole
    corpus: `@(... | ConvertFrom-Json)` wrapped the parsed array as ONE
    element. Without the `@()`, it reads each line. In 5.1, never wrap a
    ConvertFrom-Json array in `@()`; count what comes back.
49. **A ruling's trigger list must be read against the guards' word lists.**
    deletes33 named R-1's trigger as the post's `Repost` control. The press
    path STOPs ALL on a publishing word, and `Repost` is one. The first
    synthetic run of `del_own_post` read STOP-ALL on it (25.3). Before a
    ruled press is built, cross its triggers with every guard that judges a
    label. A trigger a guard refuses is outside the ruling, so hold it.
50. **A verdict on a field needs a reader that draws the field.** The
    profile check needs the degree badge, and the one door to another
    member's profile does not draw it (25.4). Built as written, it could
    never read CONFIRMED. Before a verdict is designed on a field, find the
    shipped reader that draws it, or say that none does.
51. **A path into another worktree outlives the worktree.** The runner's
    `OLD` named the previous live lane's worktree. The orchestrator preserved
    and removed that worktree on 11-28, and nothing failed: session 17 used
    neither file under it, and slice r8 stubbed both reads (25.13). Two of
    session 18's eight lines would have refused. A data file that every
    check stubs is never checked, so pin it by sha, and a move reads False
    before a GO.
52. **A rule about what a call writes must hold in every writer the call
    reaches.** r8 reduced the skeletons its new `del_*` reads wrote, but
    `fire_queue`'s capture went through `load()`'s default, its phase route
    through `phase_read`'s, and a menu stop through `close_all`'s: three
    writers in shared code, each still keyed (26.1). r8b sets the rule once
    for the call, and every writer reads it. State such a rule where the
    call starts, not at each writer you remember.
53. **When a ruling counts presses, the check must assert the count.** R8i's
    `never_closes` row asserted the STOP and 0 item clicks. It passed while
    it printed 2 trigger clicks against a ruling of ONE press (review18c's
    F1, 26.2). Wherever a ruling bounds a number, assert that number, not
    only the outcome it leads to.
54. **A queue row's plan, its save rule and a ruling over it can each say a
    different thing.** Ranks 165 and 43 name counts in their plans, but
    their save rules name a skeleton. r8b keeps what the save rule names,
    and a tool route writes no skeleton, so both records kept list lengths
    only (27.7). Rank 170's save rule names a keyed shape, which C-1
    overrules. Before a GO, read each rank's plan against its save rule and
    the rulings over it, and settle any difference in the queue first.
55. **A browser's parser re-parents nested links.** The captures of the
    1st-degree search nest each card's outer member link around its name
    line, because the live page builds them by script. Served as HTML, the
    reader read 0 of 10 cards (28.8). When markup nests what HTML forbids,
    test the reader on a tree built with the DOM's own calls.
56. **A leak guard of whole words is blind to the spellings a page
    carries.** review17c found her joined name in a kept kebab value, and
    keyed hashes of her slug's tokens in id references (28.3). The first
    control was blind to joined, NFKC, accented, encoded and digest forms.
    Scan with a leak fold (decode, NFKC, casefold, drop marks), every
    spelling and digest prefixes. Then show the control failing on each.
57. **A gate that imports the code never meets a hook that judges a shell
    run.** Every slice and 20 mutants passed, while the consent hook denied
    the runner's first shell run (28.4). Before a GO, read the hook's
    judgement of the real command shape with a run that makes no contact.
58. **A key file can hold its key as text.** The measurement's first run
    hashed with the shape key file's raw bytes; the harness reads it as hex.
    So every link of his read as another member's (28.1). A self-check on a
    known answer caught it. Read a key the way its writer wrote it.
59. **A recursive read rooted above a protected folder walks it.** A
    `grep -r` over the main checkout's state (seeking a ruling's text)
    walked the dedicated profile for about two minutes before it was
    stopped and its orphan killed by PID. It printed nothing. Name the
    folders a search reads.
60. **A converter scoped by a measurement inherits the measurement's scope.**
    The 210 covered sessions 15-17 because item 2 was ruled there. The standing guard, run over every folder, found
    166 more keyed files, still beside their keys, in sessions 11-14 (29.2). Before a retention delete, measure every
    folder the rule's words cover, not only the ones an earlier measurement named.
61. **A delete changes every test that reads what it deleted.**
    The installed gate crashed at q29, because it read a deleted keyed original (29.6). Before the next delete, a
    census by parsing found 26 readers of the older batch, none of them standing (29.4). Find a delete's readers by
    their paths and globs, before the delete.
62. **A reduced form cannot compare what it reduced.**
    Under RG2 the alert check reads a status-text change as no change (QA3b). contact_info's same-call compare broke
    until its keyed form was kept in memory (29.3). Where a check compares text, keep the keyed form in memory for
    that call, or say plainly that the check compares structure only.
63. **A command that makes a script and runs it in one line is denied, whatever the script holds.**
    The consent hook judges a script when it runs. A script that the same command writes does not yet exist when the
    hook reads the command (29.9). Write the file in one call; run it in the next.
64. **A gate's fixture can be another lane's live data.**
    Slice r8's fire_queue rows read the live capture queue. bank18 banked three of its ranks, and three rows went red
    with no runner change (29.6). Freeze the data a row was written against, and pin it.
65. **A second line of defence can hide a missing first one.**
    Two B1 mutants were caught only by a later check: load()'s own boundary, and _fixed_read's own refusal. One of
    them showed only as a crash (29.5). Aim each row at its own line of defence, through the harness's run(), so that
    the line it tests is the line that answers.
66. **A tool that refuses a parameter cannot serve a ruling that needs it.**
    (a)'s re-ruling needed each alert's location. Both alert tools refuse one, and the list returns facet names only
    (29.5). Read the tools' own refusals before planning a write with them.
67. **A static path census misses a path that a loop binds.**
    The older batch's census evaluated each file's paths by parsing. A re-parse with its own scanner shows that a
    path bound by a for-loop over a literal table reads as unknown. So it did not list the older converter, the dry
    run or itself, though each reads the batch (29.6). Its self-test could not show this: it took its fixture from
    the batch, and the delete removed it. Test a census on the loop-bound shape, with a fixture it builds.
68. **A handler moved into a callee leaves the caller's own handler untested.**
    When the guard learned to refuse its own crash, the destroyer's crashing-guard case went on passing, but through
    the guard's refusal, never through the destroyer's own except. Mutant d5, which removes that except, passed the
    old cases (29.6). After moving a handler, re-aim the caller's test at the path it no longer reaches.
69. **The identity test reads a positional member link as a slug.**
    It passes a slug of `me`, `in`, an x-shape or a synthetic token, and nothing else. Section 29 first named the
    reduced form's own link literally, `self` after the `/in/` path. Lane CI's identity test failed on it, while the
    pre-commit gate, which reads spellings and digests, had passed it. Describe a positional link by its position.
70. **Every mutant caught is not every case tested.**
    The re-certification's 14 tool mutants were each caught. Yet 12 of the two self-tests' 26 cases never printed FAIL
    under any of them (29.11), and a case that no mutant turns red is untested. Count coverage by case: run the
    self-test unmutated, take its cases, and require each one red under some mutant.
71. **A checker's input is a claim too.**
    C4's check takes the ledger's rows before the call as its input. After call 4, I gave it 7 from my own tally,
    where 6 stood, and it read 0 rows in the call (30.2). Take the rows before from the runner's own "session ledger
    N" line, written before the call, not from memory.
72. **A guard first meets a field when the phase that writes it first runs.**
    The retention guard was proven on every folder kept so far, but line 4 had never run under it. Its record's
    template field held the runner's own placeholder, and the guard read it as a member link (30.3). Before a phase's
    first live run, run the guard on that phase's record from a gate row.
73. **A ruling sent only by message can reach a lane hours late.**
    The 13:3x REPROOF ruling had no disk note. It queued until 15:3x, after the READY. R9 TWO MORE, on disk, carried
    it at 14:53, and 29.11 records the fix. Every ruling goes to disk; a message only points to it.
