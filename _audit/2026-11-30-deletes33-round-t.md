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

---

## 9. Denied commands

One, reported with its exact command in `READY-ROUND-T.md` and to the team lead, and never reshaped
around. The consent hook denied, under R9, a shell command that wrote a probe script into the lane's
scratch folder and ran it in the same command. That folder is inside the linkedin checkout, which
holds a live session. The probe would have driven `linkedin_save_post` and `linkedin_unsave_post`
through the tool-envelope harness, to measure the new baseline entry. Nothing was written and nothing
ran. The entry is written by analogy (1.4), and the house test certifies it on CI.
