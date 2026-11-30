# Lane deletes33, Round T: the inverses his census items need, each built red first (T1 to T4)

STATUS: T1 TO T4 BUILT, HOLDING FOR A COLD REVIEW; LANDS ONLY ON THE TEAM LEAD'S WORD, AFTER LIVE SESSION
19 CLOSES. No page was loaded, nothing was pressed, and no browser, DevTools port or MCP call was used.
One shell command was denied (section 9).

2026-11-30, branch `deletes33`, fast-forwarded to master `7e5cf8fa` (an ancestor, as the team lead's
note said). People are named by role only. The round's orders are the team lead's two notes,
`_TEAM_LEAD_ROUND_T.md` and its addendum `_TEAM_LEAD_ROUND_T_T4.md`, each read and deleted as its ack.
The reads each build needs from the live lane are listed per tool, and gathered for session 20 in the
lane's `READY-ROUND-T.md`, at its worktree root and untracked.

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
   sanctioned and not performable, loads nothing, and names the four reads that would lift it. The
   team lead's rulings put the D6 route first; an admission follows only if it fails. `J 32` stays
   GAP. (VERIFIED, section 3.)
4. **T4, an alert's place: BUILT, the place path HELD.** `linkedin_job_alerts` returns each facet's
   value and the place's id; the place's display text is unmeasured and returned `None`. An unset
   acts on exactly one alert, matched by keyword AND place value; 0, or 2 and more, refuse. A place
   id is composed, kept through the landing or refused, and held before any load until four reads
   land. A place by name stays refused, on session 13's measurement. No census row moves. (VERIFIED,
   section 4.)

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

`M C37` moves GAP to COVERED-UNFIRED, built and never fired. Its cell says "press word DERIVED", in
the team lead's words, and that the gate presses it only when the owned menu draws it once. The
team lead's rulings let the move stand. A wrong word refuses and never mis-presses. The first live
round trip moves the row to PROVEN, and a refusal there sends it back to GAP with the measured word.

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
| T2k | review33c's T2-1 fix reverted: the item back read as a state again (section 11) | 4 |

All eleven are killed, and none by an ERROR. Every restore was checked byte for byte.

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

None first. The team lead's rulings (2026-11-30) put the D6 route FIRST:

- queue line `C-SRCH-5`, the AI route's keyword-less employer search, on the already-admitted
  `/jobs/search-results/`;
- `/company/<numeric id>/jobs/` is admitted ONLY if that read fails, and then by a separate ruling.

### 3.5 The census decision

NO ROW MOVES. The pair is sanctioned and not performable until its capture lands, so `J 32` stays GAP,
as the deletes' rows stayed. Its next step stays TARGET under OPERATOR-NAMES-THE-TARGET: a company
he names. On the pair's first round trip, read back on his alert manager, `J 32` moves to
COVERED-PROVEN on its own cell's bar.

### 3.6 The reads it needs, for session 20

These are `company_job_alert.READS`, printed in every block the pair returns, in the order the team
lead's rulings set:

1. **R-T3-3, FIRST, the D6 route:** queue line `C-SRCH-5`, the AI route's keyword-less employer search
   on the admitted `/jobs/search-results/`. It reads whether the route honours an employer scope, and
   whether it draws its alert switch ("Get job alerts for this search") on such a search. Read-only.
2. **R-T3-1, ONLY IF R-T3-3 FAILS, and then by a separate ruling:** admission of
   `/company/<numeric id>/jobs/` for reads.
3. **R-T3-2, only after R-T3-1:** that tab, loaded once, read-only. The company is the one the
   orchestrator picks from his own job-search records, with no page load to pick it, and it is kept
   only in the gitignored key. It is NOT "a company he names", as this list first said. It reads:
   - its landing (the numeric id is expected to canonicalise to a slug);
   - its job-alert control by closed words: its word, its role, and the attribute its on or off state
     is drawn in;
   - counted, drawn closed, nothing pressed.
4. **R-T3-4:** his alert manager (`/jobs/jam/`, admitted), read as `linkedin_job_alerts` reads it,
   before and after the pair's first round trip. It reads whether an alert set for one company is
   listed there, and how its row names the company: a facet key, a word, or nothing.

---

## 4. T4: a job alert's place, read, matched and composed (the addendum `_TEAM_LEAD_ROUND_T_T4.md`)

### 4.1 What disk said first

The addendum: the live lane measured two limits that block his alert repoint. Both hold on disk
(VERIFIED):

- `linkedin_set_search_job_alert` and its inverse refused any `location` before anything loaded
  (`search_alert_switch.PLACE_UNMEASURED`).
- `linkedin_job_alerts` returned each facet's NAME and never its value. Its module said so: "a
  filter's VALUE never leaves (a salary band is his pay expectation), and the place id never does."

The note asks to measure first what the AI search does with a typed place. Disk already holds one
measurement: live session 13's `C-SRCH-2`, loads 1 and 2. The AI route DROPS a text `location`,
writes no `geoId` in its place, and returns the same 25 ids as a search with no place. What it does
with a COMPOSED `geoId`, and where its page draws the place that id resolves to, is in no capture.
LinkedIn's own links into the AI route carry `geoId` (live session 12's job preferences and
notifications pages, values reduced). So no one has seen a composed id honoured.

### 4.2 What was built

1. **The read (T4.1).** `job_alerts_manager.alert_entry` now returns, beside the names:
   - `facet_values`: each facet's VALUE as the alert's own link holds it, bounded to 100 characters,
     control characters dropped, an empty value returned empty;
   - `place`: `geo_id`, the `geoId` value when it is LinkedIn's shape for one (1 to 20 ASCII digits),
     else `None`. Its `text` is `None`: each row draws two word lines beside its anchor, both reduced
     in every capture, so which of them, if either, is the place is UNMEASURED. The reading says so in
     `place_text`, and never guesses.

   The href itself still never leaves. These are his own settings and text, returned to his own
   session under HIS-OWN-TEXT-AT-RUNTIME. The envelope guard's own-text door names the values.
2. **The match (T4.3).** `job_alerts_manager.match_alert` matches by keyword AND place value, EXACTLY:
   - the keywords as stored, never case-folded or trimmed;
   - the same `geo_id`, or no `geoId` at all when none is asked.

   It proceeds only on exactly one match; 0, or 2 and more, refuse. Its sentence carries counts,
   never the keywords or the id. `linkedin_unset_search_job_alert` reads his alert manager before any
   preview (one load, as `linkedin_job_alerts` does) and refuses unless exactly one alert matches. A
   token is minted only past the match, and the act re-reads the switch itself at the press.
3. **The place by id (T4.2).** Both tools take `geo_id`, LinkedIn's own id: the `place.geo_id` an
   alert of his already carries, never a guessed one.
   - It is checked by shape and composed after the keywords, as `keywords=<k>&geoId=<id>`.
   - `canonical` admits that one spelling, and `describe` names it.
   - A landing that drops or changes the id is another search, and is refused.
   - Then it is HELD. While `search_alert_switch.GEO_ID_PENDING` names the reads below, a place id is
     refused before anything loads, by both tools.
   - A place by NAME stays refused, now citing session 13's measurement.

### 4.2b Red first, and the pins

The new file, `tests/test_alert_place.py`, and the edits to four existing files were run before any
code: 16 FAILED and 77 passed. That is 12 in the new file, plus the two `job_alerts_manager` rows and
the two preview rows whose block now names `geo_id`. With the code, 93 passed. The pinned surface
gains two parameters (206). The envelope guard's own-text door names the values. `linkedin_job_alerts`'
docstring says what it now returns, and since when.

Mutants, each on `tests/test_alert_place.py`, each killed by FAILED rows:

| mutant | what it breaks | rows FAILED |
|---|---|---|
| T4a | the values dropped: the read back to names only | 2 |
| T4b | a place id taken whatever its shape | 2 |
| T4c | the match by keywords alone | 2 |
| T4d | the match proceeding on one or more | 1 |
| T4e | the keywords compared case-folded and trimmed | 1 |
| T4f | no place asked matching an alert that carries one | 2 |
| T4g | the unset skipping the match | 1 |
| T4h | the hold ignored: a place id composed and loaded | 2 |
| T4i | a landing that drops the place id accepted | 1 |
| T4j | a place id of any shape composed | 1 |
| T4k | writes off said after the manager read, not before (the follow-up commit) | 1 |
| T4l | review33c's T4-1 fix reverted: a place gained accepted again (section 11); 1 more in `tests/test_search_job_alert.py` | 1 |
| T4m | the classic path's line dropped: a place gained BY NAME accepted again (section 12); 1 more in `tests/test_search_job_alert.py` | 1 |

All thirteen are killed, and none by an ERROR. Every restore was checked byte for byte.

THE FOLLOW-UP, found reading the built tool: the unset's match read his alert manager BEFORE
`_write_tool` could say writes are off. So a call with writes off spent one load on an act
that could not happen. Writes-off is now said first, the order `_write_tool` keeps, and
`test_writes_off_is_said_before_the_manager_is_read` holds it.

A SECOND FOLLOW-UP, the same reading: the refusal for a place by name still said a text location's
handling was "unmeasured" and told the caller to "call again with keywords only". The first stopped
being true at session 13. The second stopped being the only way on once `geo_id` was built. It now
says what session 13 measured, and names `geo_id`. It also ended with "Nothing was loaded." inside the
wrapper that adds the same sentence; so did `GEO_ID_PENDING`. Both now say it once, and
`test_the_tools_hold_a_place_id_before_opening_anything` holds the count and the words.

### 4.3 What the hold waits on, and why it is a hold and not a build

The note asks that the preview show the resolved place and that the press happen only on the
preview's exact match. Neither the place the AI search draws for an id, nor whether it keeps a
composed id at all, has been read. So the press cannot be bound to it, and the path stays held.
Lifting it takes four things:

1. `GEO_ID_PENDING` set to `None`;
2. the write door's pattern, which admits `?keywords=` only, gaining `&geoId=<digits>`;
3. a place reader for the preview and the click, built on R-T4-3's capture;
4. the first supervised fire, read back on his alert manager.

### 4.4 What changes for the shipped keyword-only unset

`linkedin_unset_search_job_alert` with keywords alone now matches an alert with those keywords and NO
place. Every row of live session 11's alert manager carries a `geoId` (5 of 5, by facet name). So
today the keyword-only unset refuses all of his captured alerts. That is the rule working: none of
them can be matched by its keywords alone. It also reads the manager first, which is one more load
before its preview. The keyword-only SET is unchanged; whether the AI route applies a default place
to an alert set from keywords alone is unmeasured.

The team lead's rulings ACCEPT both. The unset's change, with its extra load, is recorded in its
docstring and in census row `J 31`'s cell. The set's docstring now says that no keyword-only use of
it runs before reads R-T4-2 and R-T4-4.

### 4.5 The census decision

NO ROW MOVES. `J 37` (the alert list) stays as it is; its read returns more of his own settings. `J 31`
(an alert from a search) stays as it is; its place path is held.

### 4.6 The reads it needs, for session 20

Each read is admitted, read-only, by address template, and carries no value. The live lane fills in
an alert of his own at runtime, and records booleans and counts only.

1. **R-T4-1: his alert manager, `/jobs/jam/`, loaded once.** For each row, it reads which of its two
   word lines is the place's display text. That is a boolean per line: does it equal the place text
   R-T4-2 draws for the row's own `geoId`. It also reads each line's keyed shape, and how many rows'
   links carry a `geoId`.
2. **R-T4-2: one of his alerts' OWN search links, the href the manager draws, loaded once.** It reads:
   - whether the settled address keeps the link's `geoId` (a boolean, compared in process);
   - whether the page draws its alert switch, and whether it reads ON. This MEASURES the switch's
     derived on-shape, `C-SRCH-6`, with no press;
   - where the page draws the place's text, by keyed shape.
3. **R-T4-3: `/jobs/search-results/?keywords=<that alert's keywords>&geoId=<its id>`, composed the way
   `query_for` composes it.** It reads:
   - whether a COMPOSED `geoId` is kept;
   - whether the settled address also carries a text `location` (a boolean). Since section 12's line,
     a landing that does is refused, so this read says whether the placed tools can land at all;
   - the place text drawn, as a boolean against R-T4-2's;
   - the switch's state.
4. **R-T4-4, the typed place: `/jobs/search-results/?keywords=<words with a place in them>`.** It reads
   whether the AI route resolves a place named inside its natural-language keywords to a `geoId` in
   the settled address. That is the way the jobs search itself now takes a place, since a text
   `location` is dropped. If it does, that settled `geoId` is LinkedIn's own resolution, and never a
   guess.

---

## 7. Lane CI, by sha

| head | lane CI run | verdict |
|---|---|---|
| T1 | 46380955945 | 4 FAILED in three files, the tables of 1.7; fixed in the next commit |
| T2 | 46383308883 | 1 FAILED, the blocker map (2.6); rebuilt in T3's commit |
| T3 | 46384785772 | success |
| T4 and its first follow-up | 46385683669, 46386099013 | each cancelled by the next push; no verdict on either sha |
| T4's second follow-up | 46387110476 | 1 FAILED, `tests/test_the_error_url_is_ruled_per_site.py`: `_alerts_for_match` was a new, undeclared feeder of the error's address. It now answers a lost landing as `linkedin_job_alerts` does (`landed_elsewhere`, nothing more done) and raises nothing of its own, so the ruled table is unchanged |

The later heads are certified by the same command. Their run ids are in the lane's `READY-ROUND-T.md`
(untracked), because a record cannot name the commit that contains it.

## 8. Lessons, for the orchestrator to harvest

1. **A sibling's commit is not the map of the tables a new write meets.** T1 copied save_post's
   house pins from the commit that built it. Three more files held save_post by name, and lane CI
   named all three. The map is every test file that names the sibling's action. Grep for it before
   the first push, not the commit list.
2. **The derived views are three, every time.** T2's commit checked the index and the rulings
   register and not the blocker map, and CI failed on exactly that. A record that names a surface's
   words moves the map's candidate counts, even when no row moves.
3. **A refusal test needs its rows to fail, not its module to error.** T2, T3 and T4 were each built
   in a stage that left the wiring half done (no perform arms; the gate untaught; no code). So each red
   is FAILED rows that name what is missing. A module-level call into the code under test turns the
   red into one collection ERROR, as T4's first run did, so the test's fixtures are kept lazy.
4. **A new raise of `ExtractionFailedError` is a new feeder of a published field.** The house rules
   each one, per site and with a count. A helper that only has to say "the page did not land" can say
   it in its return value, as the tool it borrows from already does, and feed nothing.

## 9. Denied commands

One, reported with its exact command in `READY-ROUND-T.md` and to the team lead, and never reshaped
around. The consent hook denied, under R9, a shell command that wrote a probe script into the lane's
scratch folder and ran it in the same command. That folder is inside the linkedin checkout, which
holds a live session. The probe would have driven `linkedin_save_post` and `linkedin_unsave_post`
through the tool-envelope harness, to measure the new baseline entry. Nothing was written and nothing
ran. The entry is written by analogy (1.4), and the house test certifies it on CI.

## 10. The team lead's rulings on this round, and what each changed

The team lead read the round's READY and answered in a note at the worktree root
(`_TEAM_LEAD_ROUND_T_RULINGS.md`, 2026-11-30 15:0x), read and deleted as its ack. In order:

1. **R-T3-1: the D6 route first, no new admission now.** `company_job_alert.READS` and its lifted-by
   text now put `C-SRCH-5` first. `/company/<numeric id>/jobs/` is sought only if that read fails, and
   then by a separate ruling. R-T3-2's company is the one the orchestrator picks from his own
   job-search records, with no page load to pick it, kept only in the gitignored key. The list's first
   wording, "a company he names", is corrected. The pair's refusal text now names the order. Sections
   3.4 and 3.6.
2. **T1's move stands.** `M C37`'s cell and its write-classes line say "press word DERIVED". A refusal
   at the first live round trip sends the row back to GAP with the measured word. Section 1.5.
3. **The keyword-only unset's new refusal is accepted.** The behaviour change, with its extra manager
   load, is in the tool's docstring and in census row `J 31`'s cell. Section 4.4.
4. **The keyword-only set's unmeasured default place is accepted as written.** No use of it runs before
   reads R-T4-2 and R-T4-4; its docstring says so, and so does `J 31`'s cell.
5. **T2's read-once restore is accepted.** "unverified" is never success, and the first fire decides
   whether a short poll is owed.
6. **The R9 deny is recorded, not re-done.** CI's own run of the envelope test drove the tools against
   the baseline entries and passed, so CI measured them. A probe is now written with the Write tool in
   its own call, then run.

## 11. review33c's Round T read, and the two fixes it named (the team lead's FIX note)

review33c read the round warm on the framework. Its verdict: NOT LANDABLE as built, LANDABLE once T2-1
is in. It held Q1 (all four tools), Q2a, the Q3 match and Q4. The team lead ordered two one-line fixes
in one commit, red first (`_TEAM_LEAD_ROUND_T_FIX.md`, read and deleted as the ack):

1. **T2-1, class (b): a failed undo could report success.** When the hide leaves the item's trigger
   drawn (the shape this lane's own `undo_keep` test runs), `item_back` read the restore as a STATE.
   The reviewer measured it through the real preview, consume and perform:
   - an undo that vanished read `item_restored` with `performed: true`;
   - so did one that expired before its press, while its receipt carried the click's error.

   THE FIX: `item_back` also requires the trigger to have been gone when the undo gate read the hide
   (`prior["triggers_visible"] == 0`). THE ACCEPTED COST: in the kept-trigger shape, a genuine restore
   also reads `unverified`, which is never success, and the residual is named. THE ROWS, each red
   before the fix:
   - a pure row;
   - the kept-trigger vanish;
   - the expired undo, whose card goes the moment a press reaches for it, never pressed;
   - the old kept-trigger restore test, renamed
     `test_a_restore_beside_a_trigger_the_hide_never_removed_reads_unverified` and flipped to expect
     unverified.
2. **T4-1, class (b): the landing check.** `landed_on_search` accepted a keywords-only landing that GAINED
   a `geoId`, and its docstring said a geo id LinkedIn added did not re-address the search. A placeless
   match could then press the switch of the placed alert with the same keywords. It is not reachable
   today, because none of his alerts is placeless. THE FIX: a target naming no place refuses a landing
   that carries one, and the docstring is corrected. THE ROWS:
   - `test_a_placeless_search_that_gains_a_place_is_another_search`;
   - `tests/test_search_job_alert.py`'s landing case with an added `geoId`, flipped from accepted to
     refused (`a-place-gained`), beside a kept case with LinkedIn's other additions only.

THE RED: the three touched test files read 6 failed, 80 passed before either fix (4 for T2-1, 2 for
T4-1), then 86 passed after both. Two mutants each revert one fix, and each fails exactly its rows:
- T2k (the item back read as a state again): 4 failed, 17 passed in the T2 test file, the four T2-1
  rows above;
- T4l (a place gained accepted again): 1 failed, 14 passed in `tests/test_alert_place.py`, and 1
  failed, 49 passed in `tests/test_search_job_alert.py` (the `a-place-gained` case).

One consequence is named rather than hidden: if the AI route adds a
default `geoId` to a keyword-only search, the keyword-only set and unset now refuse that landing. That
is consistent with the team lead's hold on keyword-only use before R-T4-2 and R-T4-4.

## 12. review33c's re-check of the fixes, and the one line its note named (ordered before landing)

review33c re-read the two fixes: LANDABLE. Both findings are fixed as measured, nothing new reaches
the act, and the identity sweep reads 0. Its non-blocking note named one more line in the same door,
and the team lead ordered it before landing.

**On the CLASSIC path, a keywords-only landing that gained a text `location`, with no `geoId`,
still passed.** The classic search names a place by its text, and the T4-1 line reads only the id.

- THE FIX, the line as ordered: `if not wanted["location"] and got.get("location"): return False`,
  beside the T4-1 line. The docstring now says a place is compared either way, by id and by name.
- THE ROWS, each red before the fix. The two landing test files read 2 failed, 65 passed before it,
  and 67 passed after:
  - `test_a_placeless_search_that_gains_a_place_by_name_is_another_search`;
  - `tests/test_search_job_alert.py`'s landing case `a-place-gained-by-name`, on the classic page.
- THE MUTANT, T4m, the line dropped: 1 failed, 15 passed in `tests/test_alert_place.py`, and 1
  failed, 50 passed in `tests/test_search_job_alert.py`. Each failure is the new row.
- WHAT THE LINE ALSO REFUSES, named and pinned in the new row, all fail-closed:
  - a blank `location`;
  - a place's text beside the `geoId` a placed target asked for.

  No target the tools compose carries a `location`, because a place by name is refused before any
  load. So no landing that carries one is accepted. If R-T4-3 finds a composed `geoId` settling with
  the place's text beside it, the placed set and unset refuse that landing. R-T4-3 now reads that
  boolean (section 4), and the pinned row is where a ruling would change it.
