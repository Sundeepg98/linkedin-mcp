# The rulings on lane deletes33's READY-PLAN, registered (2026-11-29)

The team lead ruled questions Q2 to Q7 of lane deletes33's READY-PLAN at 20:0x IST, in a note at the
lane's worktree root (`_TEAM_LEAD_RULINGS_P1.md`, read and acked by deletion at 19:54). The lane
registers them here, one declaration per ruling, in the shape `scripts/build_rulings_index.py` reads.
The questions and their grounds are in `_audit/2026-11-29-deletes33.md`, section 9.

Q7 allocated INSTRUMENTS section 136 to the lane; that is an allocation, not a ruling, and is not
registered.

Q1 (what a delete does at a confirmation) went to the operator. At 20:15 he answered "b", and the team
lead ruled the narrow exception it needs in a second note (`_TEAM_LEAD_Q1_RULED.md`, read and acked by
deletion at 20:58). It is the eighth declaration below.

The cold boundary review of the build (review33c) found F1 to F10. The team lead ruled two of them in
a third note (`_TEAM_LEAD_F9_F2B.md`, written at 23:4x and read and acked by deletion on 2026-11-30
at 00:12): F9, which dialogs the classifier counts, and F2 (b), a daily scheduled run of the
deadline check. They are the ninth and tenth declarations below. The note named the first
`DIALOG-COUNTS-WHEN-DRAWN`; it ruled the second "YES" without a name, and
`DEADLINE-CHECK-RUNS-DAILY` is the lane's name for it.

After the lane landed, the warm re-read (review33c) found W1 to W7, and the team lead ruled two of them
in two more notes (`_TEAM_LEAD_LAND_THEN_W.md` and `_TEAM_LEAD_W6_REQUIRED.md`, read and acked by
deletion on 2026-11-30 at 01:20 and 01:2x): W4, an amendment to `DIALOG-COUNTS-WHEN-DRAWN`, and W6.
They are the eleventh and twelfth declarations below. Neither note named them;
`ARIA-HIDDEN-DIALOG-WITH-A-HEADING-COUNTS` and `DELETE-BUTTON-SCREEN-READER-TWIN` are the lane's names.

Two more rounds followed, W-BIS and W1c. Their notes ordered work and named no new rule, until the W1c
note's addendum (`_TEAM_LEAD_W1C_ADDENDUM.md`, read and acked by deletion on 2026-11-30). It set a STOP
LINE for the in-process class of findings and named it `R-INPROC`. That is the thirteenth declaration
below; its premise and measurements are in `_audit/2026-11-29-deletes33.md`, section 21.5.

## The declarations

RULED: (orchestrator, 2026-11-29) DRAFT-CAPTURE-RUNS-UNATTENDED -- capture D-1, the post draft saved and
deleted inside item 2's yes, runs UNATTENDED, since live sittings run without him. Its closed press list
NEVER holds Post or Schedule, only item 2's approved default text is typed, and the draft is saved,
re-read and deleted in the same sitting.

RULED: (orchestrator, 2026-11-29) ONE-LINKEDIN-SIDE-SCHEDULE-IS-ONE-WRITE -- one post he schedules on
LinkedIn is ONE write of his. It is not a Claude-side `any_loop_sweep_or_scheduled_write`, which keeps
refusing this server's own loops, sweeps and scheduled writes.

RULED: (orchestrator, 2026-11-29) ONE-SCHEDULED-TEST-POST-BEFORE-ITS-DELETE -- for census row M C17 only,
capture S-1 may schedule ONE post with item 2's default text, 30 or more days out, BEFORE the delete is
built, because its row cannot be seen any other way. It is deleted by the tool, or by him as the
backstop, at least 7 days before its date. The record that schedules it carries that deadline as a dated
line, and he is told.

RULED: (orchestrator, 2026-11-29) REPOSTS-WAIT-ON-AN-OLD-REPOST -- capture R-0 reads his activity first.
If an old repost of his exists, it is captured, built on and proven on. Otherwise census rows M C20, M C21
and M C22 are HELD; the reopener is a repost of his that exists, or a ruling that admits one repost of
his own item-4 post with the post's delete as its backstop.

RULED: (orchestrator, 2026-11-29) TEST-MESSAGE-ORDINAL-SUFFIX -- the approved default test message plus a
short ordinal suffix is inside his "do all": it is the same message, made unique so that a delete has
exactly one target.

RULED: (orchestrator, 2026-11-29) PER-MESSAGE-MENU-PREVIEW-PRESS -- CONVERSATION-MENU-PREVIEW-PRESS is
extended to ONE per-message menu preview: the one menu of the one message aimed at is opened, read and
closed on Escape, and nothing inside it is pressed. It is reviewed like any press.

RULED: (orchestrator, 2026-11-29) DELETE-RECEIPTS-BY-DIFFERENTIAL -- the first fire of each delete
measures that item's absent state, and every delete's receipt reads by differential only: present
exactly once before the act, absent after it on a fresh re-read of a surface the reader could see, and
"unknown" otherwise.

RULED: (orchestrator, 2026-11-29) DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM -- on his answer "b": the narrow
exception to J-163-RECEIPT-ONLY-WRITE. For M C19 (a post) and M C31 (a comment) ONLY, the delete may
answer EXACTLY ONE confirmation, and only a dialog CLASSIFIED as that delete's confirm: it opened after
the delete press, it holds one destructive button from a closed vocabulary ("Delete" and its exact
variants), it names no other item, and it is the only dialog on the page. Anything unclassified REFUSES
before any press -- a second dialog, an unknown button word, a checkbox, a text field, any "also delete"
option -- and keeps a narrow skeleton of the dialog under finding A's rules. The receipt is unchanged,
by differential. The cold boundary review reads the classifier before anything is made performable. The
first fire is item 4's sitting: publish, then the delete minutes apart, then the re-read; if it refuses,
the sitting ends and he is told to delete the post on the website. It is NOT extended to M C17, M C22,
M M12 or the draft.

RULED: (orchestrator, 2026-11-29) DIALOG-COUNTS-WHEN-DRAWN -- on the cold boundary review's F9: under
DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM a dialog counts only when it is DRAWN, that is a <dialog open>,
or a role=dialog or role=alertdialog element that is visible -- not hidden, not aria-hidden="true",
and not under display:none or visibility:hidden as the page's own markup states them. A CLOSED
<dialog> is not drawn and does not count, and a second open or visible dialog still refuses. "The
only dialog" means the only dialog SHOWN, so review33c's controls K23 (a closed dialog before the
press) and K24 (a second dialog under display:none) answer under it. Red first: his own post's
new-markup capture with its two closed dialogs must not refuse on them, nor must the 104 fixtures
holding one; a second open or visible dialog must still refuse, and so must the review's 20
must-refuse cases.

RULED: (orchestrator, 2026-11-29) DEADLINE-CHECK-RUNS-DAILY -- on the cold boundary review's F2 (b): the
C17 deadline check runs on a DAILY schedule on the free runner, without --no-overdue, failing loudly
on any overdue or near-miss line. It must exist, and be shown red on a seeded overdue line, BEFORE
S-1 ever schedules a post: a check that runs only on a push stays silent on a quiet day.

RULED: (orchestrator, 2026-11-30) ARIA-HIDDEN-DIALOG-WITH-A-HEADING-COUNTS -- an amendment to
DIALOG-COUNTS-WHEN-DRAWN, on the warm re-read's W4: a dialog marked aria-hidden="true" ON ITSELF still
COUNTS when it holds a heading. aria-hidden hides a dialog from assistive technology, not from the eye,
so a stacked modal, or one open before the press, is drawn. The captures' 72 self-hidden dialogs are
dormant shells that hold no heading, so both post permalinks stay answerable.

RULED: (orchestrator, 2026-11-30) DELETE-BUTTON-SCREEN-READER-TWIN -- on the warm re-read's W6: the
delete's ONE destructive button may carry the common pattern of a visible label paired with a hidden
screen-reader twin, EXACTLY and nothing wider. Its visible face is a closed-vocabulary word, and its
hidden twin is the SAME word, or the same word plus the item's own kind. Every other twin text still
refuses. Red first on review33c's case, with the 20 must-refuse dialogs still refusing.

RULED: (orchestrator, 2026-11-30) R-INPROC -- the stop line for the in-process class of write-grant
findings, binding on the W1c round and the next review. Each pass found another channel that needs
code running inside the server process, which a tool call from outside, passing JSON, cannot build.
So deliberate in-process construction is a NAMED residual, at the level already accepted for forging
through `_hand_out`: lying dunders, class reassignment, private-registry writes and frame tricks. A
future finding is FIXED only if ordinary code could reach it by accident (reuse, aliasing, a direct
call that skips the door, or a library type), or if its fix is a line or two in the door itself.
Anything else goes into the record as R-INPROC, with its measurement.

## Where each one binds in code

- `ONE-LINKEDIN-SIDE-SCHEDULE-IS-ONE-WRITE` and `ONE-SCHEDULED-TEST-POST-BEFORE-ITS-DELETE`:
  `linkedin_server/schedule_window.py` (the 30-day and 7-day rules, and the dated line) and
  `scripts/check_scheduled_test_posts.py` (INSTRUMENTS section 136).
- `DELETE-RECEIPTS-BY-DIFFERENTIAL`: `linkedin_server/delete_receipts.py`.
- `DELETE-ANSWERS-ONE-CLASSIFIED-CONFIRM`: `linkedin_server/delete_confirm.py` (the classifier, pure and
  wired to no press), and the two deletes' blocks in `writes.capture_pending_gate`, which print the
  closed list they will answer by.
- `REPOSTS-WAIT-ON-AN-OLD-REPOST`, `PER-MESSAGE-MENU-PREVIEW-PRESS` and `DRAFT-CAPTURE-RUNS-UNATTENDED`:
  the r8 phase specs in the lane's record, section 15, and the records in
  `linkedin_server/outward_classes.py`.
- `TEST-MESSAGE-ORDINAL-SUFFIX`: `outward_classes`'s `delete_sent_message` record, and
  `writes.set_message_deleted`'s wrong-state note.
- `DIALOG-COUNTS-WHEN-DRAWN`: `linkedin_server/delete_confirm.py` (the reader's drawn rule), held by
  `tests/test_delete_confirm.py`, section 7.
- `DEADLINE-CHECK-RUNS-DAILY`: `.github/workflows/deadline-check.yml` (master only, daily, with a
  seeded dispatch), held by `tests/test_the_deadline_check_runs_daily.py`.
- `ARIA-HIDDEN-DIALOG-WITH-A-HEADING-COUNTS` and `DELETE-BUTTON-SCREEN-READER-TWIN`:
  `linkedin_server/delete_confirm.py` (a self-hidden shell counted at its end when it held a heading;
  the twin read only in its exact shape, pressed by its accessible name), held by
  `tests/test_delete_confirm.py`, section 8, and section 9 for W-BIS's W6a and W6b.
- `R-INPROC`: binds in no code. It is a triage rule for future findings, and the residuals recorded
  under it are in `_audit/2026-11-29-deletes33.md`, section 21.5.
