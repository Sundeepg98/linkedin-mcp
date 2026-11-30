# Lane deletes33, Round T: the inverses his census items need, each built red first (T1 to T4)

STATUS: IN PROGRESS. T1 (unsave a post) is built; T2 to T4 follow in this record. No page was loaded,
nothing was pressed, and no browser, DevTools port or MCP call was used. One shell command was denied
(section 9).

2026-11-30, branch `deletes33`, fast-forwarded to master `7e5cf8fa` (an ancestor, as the team lead's
note said). People are named by role only. The round's orders are the team lead's two notes,
`_TEAM_LEAD_ROUND_T.md` and its addendum `_TEAM_LEAD_ROUND_T_T4.md`, each read and deleted as its ack.
The reads each build needs from the live lane are listed per tool, and gathered for session 20 in the
lane's `READY-ROUND-T.md` (gitignored).

Evidence classes, as the house uses them: VERIFIED (read from disk or by a parser in this lane),
DERIVED (follows from what is on disk), ESTIMATED, UNVERIFIED.

---

## 0. The answer

1. **T1, `linkedin_unsave_post` (census `M C37`): BUILT, never fired.** The inverse of
   `linkedin_save_post`, on the same permalink and trigger. Its pressed word, `Unsave`, is DERIVED:
   no capture holds a saved item's menu. So it presses only when the menu the item's own trigger
   owns draws `Unsave` exactly once, by whole text; any other menu is pressed no further than its
   trigger. `M C37` moves GAP to COVERED-UNFIRED. (VERIFIED, section 1.)
2. **T2, `linkedin_mark_not_interested_and_undo` (`N 154`'s round trip): BUILT, never fired.** The
   undo LinkedIn draws only right after the hide is that page's NEXT STEP, inside one act: the
   trigger, `Not interested`, then the one NEW `Undo` the hide drew in the page's main. An undo not
   found leaves the hide standing. That residual is accepted, and reported as `hide_stands` or
   `unverified` with the words RESIDUAL ACCEPTED, never as success. No census row moves. (VERIFIED,
   section 2.)
3. **T3, `linkedin_set_company_job_alert` and `linkedin_unset_company_job_alert` (census `J 32`):
   BUILT REFUSING, shipped as a pair.** Nothing on disk holds the surface: the company Page's jobs tab
   is not admitted and in no capture, and the employer-scoped AI search is unmeasured. So each act is
   sanctioned and not performable, loads nothing, and names the four reads that would lift it. One of
   them is an admission only the orchestrator can rule. `J 32` stays GAP. (VERIFIED, section 3.)

---

## 1. T1: unsave a post, `linkedin_unsave_post` (census `M C37`)

### 1.1 What was built

- **Module `linkedin_server/feed_unsave.py`**, the reading half, in `feed_save`'s split: selectors,
  count readers and pure verdicts. It presses nothing and returns no page text. The permalink, the
  trigger and the owned portal are `feed_curation`'s, imported through `feed_save`, never re-written.
- **Spec `unsave_post`** in `writes.SANCTIONED_WRITES` and `writes.PERFORMABLE`, and on
  `STRICT_PRESS_ACTIONS`. Target kind `item_urn`; the preview reads the closed item the way
  `save_post`'s does, by the same `state_from`. Each of the two specs names the other in
  `reversible_by`.
- **Two presses through the one click site.** The trigger, strictly. Then `Unsave`, appended only by
  `feed_unsave.menu_item_gate`, which polls briefly. It requires exactly one trigger expanded, exactly
  one visible `Unsave` on the page, and that one inside the portal the pressed trigger owns by id. An
  unsaved item's menu draws the MEASURED `Save` instead; it is refused as `item_not_unique`, with a
  sentence saying so.
- **The verification is IN PLACE and reads a CHANGE** (SAVE-RECEIPT-NEEDS-A-CHANGE's shape). The gate's
  reading just before the press is the baseline. The act reads `unsaved` only on one of two changes:
  - more visible live regions carrying the DERIVED word `unsaved` than the gate counted;
  - the owned menu drawing the MEASURED `Save` where it drew `Unsave`.

  The menu still open with its `Unsave` and nothing changed reads `not_landed`. A refused gate reads
  `not_pressed`. Anything else reads `unverified`, never "not unsaved".
- **Tool `linkedin_unsave_post(item, confirm_token)`** in `server.py`, in the lane's own block.

### 1.2 Red first

- At the base (master `7e5cf8fa` plus the new test file alone), `tests/test_unsave_post.py`
  ERRORS at collection: `'unsave_post' is not a sanctioned write`. No row can pass without the build.
- The per-row reds are the mutants (1.3): every guard the file claims is shown failing by FAILED
  rows, never by an ERROR.
- Green on the build: 17 passed, beside `tests/test_save_post.py`'s rows.

### 1.3 Mutants

Each was run serially on `tests/test_unsave_post.py` by the lane's disposable runner. The runner
rewrites one module and restores it byte for byte, and every restore was checked. Killed means FAILED
rows.

| mutant | what it breaks | rows FAILED |
|---|---|---|
| T1a | the owned-menu check dropped | 3 |
| T1b | any reading after the press counted as unsaved | 3 |
| T1c | the press aimed at `Save` in the owned menu, not `Unsave` | 6 |
| T1d | the `Unsave` count matched by case-folded substring | 8 |
| T1e | the baseline ignored: a region already there counted | 2 |
| T1f | the flip read without its before: a `Save` drawn now counts alone | 1 |
| T1g | the uniqueness check dropped: two `Unsave` items proceed | 3 |
| T1h | perform's gate arm dropped: the `Unsave` never queued | 7 |
| T1i | the act taken off the strict-press table | 1 |
| T1j | the receipt's baseline dropped for the inverse | 5 |

All ten are killed, and none by an ERROR.

### 1.4 The hand-kept tables it meets

These are the house pins that moved with the tool, each re-measured, never summed:

- `tests/test_every_tool_is_on_the_surface.py` (131 to 132);
- `tests/test_server_surface.py`:
  - the write-name exemption set, `EXPECTED_TOOLS` and two hard-coded write sets;
  - the two tool counts and the non-write count, which holds at seventy-nine;
  - both `writes_available` lists;
  - the count word for forty-one;
- `tests/test_the_tool_surface_is_pinned_so_a_row_must_move.py` (132 tools, 198 parameters, with the
  census decision in the same commit);
- `tests/test_a_strict_mode_claim_is_a_strict_press.py` and
  `tests/test_a_spec_may_not_assert_what_the_code_denies.py` (the urn-probe set);
- `tests/test_receipt_names_its_own_action.py` (PERFORMABLE 41) and
  `tests/test_preview_state_and_click_state.py` (REACHED 37, over session 11's tracked permalink);
- `tests/test_triage_instrument.py` (the messaging slice's GAP split, 110);
- `scripts/census_completion.py`: six figures and the bucket-1 hold;
- `tests/reader_leak_baseline.json` (four `feed_unsave` readers) and
  `tests/tool_envelope_baseline.json` (one tool).

The two baselines' entries are written by analogy with `feed_save` and `linkedin_save_post`, and are
certified by their own tests on CI. The local measurement was denied (section 9).

The prose that counts the surface moved with it, each line checked by its own guard:

- `server.py`'s headline, split and sum;
- the server instructions, which now say "forty-one write" and name the tool;
- the README headline and its module listing;
- the package docstring's write-tool count.

### 1.5 The census decision

`M C37` moves GAP to COVERED-UNFIRED, built and never fired. Its cell says that the pressed word is
DERIVED, and that the gate presses it only when the owned menu draws it once.

- `write-classes.tsv` `M C37` reads `built:unsave_post`.
- Its `next-step.tsv` line is removed. `scripts/check_next_step.py` requires one line per GAP row and
  none for any other row.
- Capture queue rank 151 keeps its plan: the round trip it names now has its tool.
- `scripts/census_completion.py --check` re-pins six figures, each with this move as its reason:

  | figure | was | now |
  |---|---|---|
  | adjudicated | 293 | 294 |
  | b1_standing | 30 | 31 |
  | delivered_broad | 214 | 215 |
  | gap | 492 | 491 |
  | gap_write | 347 | 346 |
  | unfired | 110 | 111 |

  `M C37` enters bucket 1 held by OPERATOR-NAMES-THE-TARGET, as `M C36` is: it fires only at a post
  he names, in one sitting with the save.

On the round trip's first fire, `M C36` and `M C37` each move to COVERED-PROVEN on their own cell's
bar: the save reads saved, the unsave reads unsaved, and the saved list is read back.

### 1.6 The reads it needs, for session 20

Both addresses are admitted. Each read is reduced. Nothing is pressed except one trigger that is
opened and closed (CAPTURE-PRESS-UNDER-PROBE-RULE).

1. **`/my-items/saved-posts/`, loaded once, read-only.** This is capture queue rank 151's first load.
   It reads:
   - its landing: served exact, redirected or walled;
   - the saved cards, counted;
   - each card's own controls, by closed words, drawn closed.
2. **One saved post's permalink, `/feed/update/<urn>/`**, for an item his saved list draws. Its control
   menu is opened and closed with nothing in it pressed. This read MEASURES the derived word before the
   round trip fires. It reads:
   - the owned menu's items, by closed words;
   - whether `Unsave` is drawn in `Save`'s place, and its whole text, count and position.

Then the round trip is the fire, never a read: `linkedin_save_post`, then `linkedin_unsave_post`, on a
post he names, attended (SAVE-POST-UNDER-OWN-CURATION).

### 1.7 Lane CI on T1's head: three more tables

Lane CI run 46380955945 failed four tests in three files. These are tables the tool meets that the
lane's scoped local run did not include; none is in the tool's own code:

- `tests/test_writes_gate.py`: two tests, `_UNMEASURED_REVERSIBILITY`, `REVERSIBILITY_CLASS` and
  `REVERSIBILITY_MEASURED`;
- `tests/test_writes_conservation.py`: the two hand-typed action sets;
- `tests/test_a_correction_is_findable_from_the_claim.py`: the `C37` row now cites this record, two
  lines from the row's own 2026-09-19 "COST CORRECTED". The pair is triaged on `NOT_A_CORRECTION`,
  after reading the line: it corrects the ledger's price, not this record.

Each was reproduced locally on its own file, and each is fixed in the commit after T1's.

---

## 2. T2: undo "Not interested", `linkedin_mark_not_interested_and_undo` (`N 154`'s round trip)

### 2.1 The design: one composite act

LinkedIn draws the undo only on the hidden card, right after the hide (the ROUND_T note). A separate
undo tool would load the permalink again, and a fresh load draws no undo. So the undo is built as the
hide page's NEXT STEP, inside ONE act under ONE single-use grant. Three presses go through the one
click site, each appended only by its own gate:

1. the item's control-menu trigger, strictly (`feed_curation.TRIGGER`);
2. `Not interested`, only in the menu that trigger owns (`feed_curation.menu_item_gate`, unchanged);
3. `Undo`, only when the hide drew exactly ONE NEW visible undo in the page's main, where the gate
   before the hide counted none (`feed_hide_undo.undo_gate`).

The shipped `linkedin_mark_not_interested` keeps its behaviour. Only its `reversible_by` now names the
composite.

### 2.2 The residual, and how it is reported

The note ACCEPTS one residual for the first live fire: an undo not found leaves the hide standing. That
is one company post hidden from his own feed, private and minor. The tool reports it as such and never
as success:

- `performed` is true ONLY on `item_restored`.
- A hide read landed whose undo was refused or did not land reads `hide_stands`, state `item_hidden`.
  Performed is then `unknown`, never true.
- A hide whose landing cannot be read reads `unverified`, and names the residual.
- Every such sentence carries the words `RESIDUAL ACCEPTED`.
- The receipt's new `undo_gate` block carries a `residual` line. It is null when nothing can stand:
  nothing pressed past the trigger, a hide that did not land, or a restore.

### 2.3 What was built

- **Module `linkedin_server/feed_hide_undo.py`**, the reading half. It holds the undo gate (pure verdict
  plus a briefly polled reader), the after-undo note, the verification and the residual line.
- **Spec `mark_not_interested_and_undo`** in `SANCTIONED_WRITES`, `PERFORMABLE` and
  `STRICT_PRESS_ACTIONS`. It reads the closed item as `mark_not_interested` does, by the same
  `state_from`. From `item_shown` to `item_restored`.
- **The verification is IN PLACE and reads two CHANGES.** Restored requires all of:
  - the undo gate read the one new undo this hide drew, so the hide is read landed by
    FEED-CURATION-RECEIPT-NEEDS-A-CHANGE's own rule;
  - after the undo, that undo is gone from the page's main;
  - the item's one control-menu trigger is drawn again, visible and closed.
- **Tool `linkedin_mark_not_interested_and_undo(item, confirm_token)`** in the Round T block.

### 2.4 Red first

Built in two stages on purpose, so that the red is FAILED rows and not a collection error:

| stage | what is wired | result |
|---|---|---|
| A | spec, tool, tables, the preview's and the click-time readings; no perform arm, no verification arm | 10 FAILED, 9 passed: every end-to-end row, because only the trigger was pressed |
| B | the three arms, the verification and the receipt's block | 19 passed |

The forward tool's own file, `tests/test_mark_not_interested.py`, passes unchanged.

### 2.5 Mutants

| mutant | what it breaks | rows FAILED |
|---|---|---|
| T2a | the "no undo before the hide" check dropped | 3 |
| T2b | the undo counted and pressed anywhere on the page, not in its main | 3 |
| T2c | the residual line never carried | 6 |
| T2d | restored read off the undo gone alone, the item never checked | 2 |
| T2e | an unlanded undo reported as restored | 2 |
| T2f | the "menu still open" check dropped | 2 |
| T2g | perform's undo arm dropped: the undo never queued | 9 |
| T2h | the act taken off the strict-press table | 1 |
| T2i | the verification handed no baseline for the hide | 9 |
| T2j | the spec's success moved to the hide, so a standing hide would read done | 7 |

All ten are killed, and none by an ERROR. Every restore was checked byte for byte.

### 2.6 The hand-kept tables it meets

These are the same pins T1 moved, each moved again by one and re-measured: 133 tools and 200 parameters,
42 performable writes, the strict-press and urn-probe sets, the reach table (REACHED 38, over
`mark_not_interested`'s tracked permalink), the gate's three tables and the conservation sets. The
envelope baseline gains one entry and the reader baseline one (`feed_hide_undo:undo_gate`), each by
analogy and certified on CI. The prose counts moved with them: "forty-two write" and the tool's own
paragraph in the instructions, the README and the package docstring.

Lane CI on T2's head (run 46383308883) failed one test:
`tests/test_blocker_map_is_derived.py`. Five lines of the derived map (`N 37`, `N 43`, `N 148`,
`N 153`, `N 154`) now take this record as their reason document, because its section 2 names those
rows' surface. The lane had checked the index and the rulings register before that commit, and not
the map. The map is rebuilt by its own builder in T3's commit. Never by hand.

### 2.7 The census decision

NO ROW MOVES. No census row is the undo; it is `N 154`'s inverse, built so the row's first fire can be
proven. `N 154` stays COVERED-UNFIRED. On this act's first fire, a restored reading proves the hide
through its undo, the proof HIS-OWN-CURATION-NOT-OUTWARD asks of it. `N 154` then moves to
COVERED-PROVEN on its own cell's bar. A `hide_stands` reading also proves the hide landed, and leaves
the residual.

### 2.8 The reads it needs, for session 20

The undo itself cannot be read first: LinkedIn draws it only right after the hide, and a press is never
a read. The act's own first fire is its capture, by counts, in the receipt's two after-press blocks.
One read can come before that fire:

1. **One company Page's post's permalink, `/feed/update/<urn>/` (admitted).** Its control menu is opened
   and closed with nothing in it pressed (CAPTURE-PRESS-UNDER-PROBE-RULE). It reads the trigger's
   prefix, and whether the owned menu draws `Not interested`, by closed words. Session 11 captured a
   member's post's permalink, not a Page's. The note names a company post for the first fire.

---

## 3. T3: the company-Page job alert, `linkedin_set_company_job_alert` and `linkedin_unset_company_job_alert` (census `J 32`)

### 3.1 What disk says, and so why the pair refuses

The note: "The shipped alert tools take a keyword search or one posting's similar jobs, never a
company." Nothing on disk holds the surface this pair needs (VERIFIED):

- **The company Page's jobs tab is not admitted.** `readonly.py` names `/company/<x>/jobs/` among the
  Page tabs it deliberately does not admit, and no capture holds it. Its alert control, the one
  `J 32`'s Help article (`a554166`) documents, has never been drawn on any page this server holds.
- **The route that could stand in for it is not measured.** An employer-scoped search (`f_C=<id>`) drew
  the classic alert switch on live session 2 (`tests/fixtures/live2/j107_search_alert.html`). But the
  classic search no longer serves (session 12's load 3, `C-SRCH-1`), and an employer scope on the AI
  route is unmeasured (`job_search_route.AI_ROUTE_UNMEASURED["company_id"]`).

So the pair is built as the six deletes were: SANCTIONED, NOT PERFORMABLE, and loading nothing until
its capture lands. Both ship together, so neither can exist without its inverse (the note's
round-trip rule).

### 3.2 What was built

- **Module `linkedin_server/company_job_alert.py`**: the pair's states, the surface by template, its
  four reads, its lifted-by text, its receipt plan once built (by differential on his alert manager),
  its own block, and a shape check for the company id.
- **Two specs.** Each has `url_template` None, `state_from` capture-pending and target kind
  `company_id`; each names the other in `reversible_by`. Both are in `CAPTURE_PENDING` on the same
  lifted-by text, and both have a `_NINE_REFUSALS` entry naming NO SURFACE and NO CONTROL.
- **The gate, taught the pair** (`writes.capture_pending_gate`). It returns the pair's own block: its
  reads, its receipt plan, and nothing about a delete. The deletes' blocks are unchanged, and
  `tests/test_delete_writes.py` passes on them.
- **Two tools in the Round T block.** Each checks that `company_id` is 4 to 20 ASCII digits before any
  gate. A wrong shape is refused without repeating the value: a company named after a person makes a
  name of the commonest wrong value. The shared `company_id` normaliser repeats what it got, so the
  check comes first.

### 3.3 Red first

| stage | what is wired | result |
|---|---|---|
| A | module, specs, the pending and refusal entries, tools; the gate NOT taught the pair | 6 FAILED, 18 passed: the gate reached into the deletes' receipt plans and raised |
| B | the gate's branch | all passed |

Mutants, each on `tests/test_company_job_alert.py`, each killed by FAILED rows:

| mutant | what it breaks | rows FAILED |
|---|---|---|
| T3a | the gate not taught the pair (stage A, as a mutant) | 6 |
| T3b | the id's length check dropped, so a short id reaches the normaliser that repeats it | 2 |
| T3c | full-width digits admitted (`str.isdigit` alone) | 2 |
| T3d | the pair's block hands out a token | 2 |
| T3e | the pair's block borrows a delete's words | 2 |
| T3f | the unset stops naming its pair as its inverse | 1 |
| T3g | the set made performable on its own | 2 |

The house pins moved with the pair, each re-measured:

- 135 tools and 204 parameters; fourteen write-shaped and refusing, so the headline split reads
  seventy-nine, forty-two and fourteen;
- the capture-pending table, the six plus the pair, with each side's receipt plans its own;
- `PREVIEW_LOADS_NOTHING` and the per-action target table in `tests/test_writes_nine.py`;
- the gate's three tables, the conservation file's five sets, and the surface file's refusing sets;
- the server's `_WHY_NOT_PERFORMED` and the instructions, which name the pair;
- the envelope baseline (two entries, by analogy with the deletes').

Each `_NINE_REFUSALS` entry is held to the house rule: over 200 characters, a MEASURED count, an
address, and WHAT WOULD LIFT IT.

### 3.4 Admissions it needs

**`/company/<numeric id>/jobs/` for reads.** It is refused by name today, and the admission is the
orchestrator's (R-T3-1). The D6 route needs no admission (`/jobs/search-results/` is admitted). It
needs only its capture, queue line `C-SRCH-5`.

### 3.5 The census decision

NO ROW MOVES. The pair is sanctioned and not performable until its capture lands, so `J 32` stays GAP,
as the deletes' rows stayed. Its next step stays TARGET under OPERATOR-NAMES-THE-TARGET: a company
he names. On the pair's first round trip, read back on his alert manager, `J 32` moves to
COVERED-PROVEN on its own cell's bar.

### 3.6 The reads it needs, for session 20

These are `company_job_alert.READS`, printed in every block the pair returns:

1. **R-T3-1, a ruling and not a load:** admission of `/company/<numeric id>/jobs/` for reads.
2. **R-T3-2:** that tab, once admitted, loaded once for a company he names, read-only. It reads:
   - its landing (the numeric id is expected to canonicalise to a slug);
   - its job-alert control by closed words: its word, its role, and the attribute its on or off state
     is drawn in;
   - counted, drawn closed, nothing pressed.
3. **R-T3-3, the other route, by D6:** queue line `C-SRCH-5`, the AI route's keyword-less employer
   search. It reads whether the route honours an employer scope, and whether it draws its alert switch
   ("Get job alerts for this search") on such a search. Read-only.
4. **R-T3-4:** his alert manager (`/jobs/jam/`, admitted), read as `linkedin_job_alerts` reads it,
   before and after the pair's first round trip. It reads whether a company alert is listed there, and
   how its row names the company: a facet key, a word, or nothing.

---

## 9. Denied commands

One, reported with its exact command in `READY-ROUND-T.md` and to the team lead, and never reshaped
around. The consent hook denied, under R9, a shell command that wrote a probe script into the lane's
scratch folder and ran it in the same command. That folder is inside the linkedin checkout, which
holds a live session. The probe would have driven `linkedin_save_post` and `linkedin_unsave_post`
through the tool-envelope harness, to measure the new baseline entry. Nothing was written and nothing
ran. The entry is written by analogy (1.4), and the house test certifies it on CI.
