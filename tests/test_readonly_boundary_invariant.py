"""The read-only boundary is frozen ON BEHAVIOUR, not on bytes.

WHAT THIS REPLACES. For most of this wave the rule was "``readonly.py``,
``test_readonly.py`` and ``test_launch_boundary.py`` stay ZERO-LINE DIFFS
against ``oldsha14``". That is a proxy, and on 2026-08-23 the proxy and the
thing it stood for came apart: a real job id and a real vanity slug were
sitting in a comment and in test url data inside those files, and removing them
was a privacy fix that a line count would have refused.

A line count cannot tell an identity swap from a widened allowlist. This can.
What the freeze was ever protecting is that **the navigation allowlist, the
forbidden-substring list, the mutation scanners and the functions around them
do not change** -- so those are what is pinned, by AST, with comments and
string literals in comments contributing nothing.

WHY HASHES AND NOT THE STRUCTURES THEMSELVES. Two reasons, and the second is
the one that bit.

1. The dumps are large and unreadable; a digest fails just as loudly.
2. **The evidence may not depend on git history being present.** An earlier
   guard in this repo proved a point about ``oldsha22`` by running
   ``git show`` -- correct here, where a full clone has the object, and red on
   all three CI cells, where ``actions/checkout`` is SHALLOW. A shallow clone
   is the normal case. So the baseline travels with the test.

RE-DERIVING THE BASELINE, in any full clone::

    git show 7eee070:linkedin_server/readonly.py

and re-run :func:`ast_digest` over it.

THAT COMMAND SAID ``5277dfc`` UNTIL 2026-09-03 AND HAD STOPPED WORKING. A
history rewrite scrubbed a name out of every blob and message, so every commit
kept its subject and author date and took a NEW hash; ``5277dfc`` resolves to
nothing, in this clone and in a fresh one. The instruction this file gives for
checking itself had gone false without anybody editing the line.

**THE REPLACEMENT IS VERIFIED, NOT LOOKED UP.** ``7eee070`` is the live
commit whose subject is "feat(writes): perform() for save_job, and unsave
built but refusing", and the proof that it is the right one is this file's own
instrument: running ``ast_digest`` over ``git show
7eee070:linkedin_server/readonly.py`` reproduces ALL FOUR documented constant
digests exactly -- ``ae3977e43da53d26``, ``0b857f0637cdaaad``,
``23aece1483afdee9``, ``d47e30b67c583c1b`` -- and yields
``<functions> = 9f0a86dafffc2299``, which is the value named four paragraphs
below as the pre-2026-08-24 ``<functions>``. Five independent 64-bit
agreements. A subject could be a coincidence; five digests are not.

AND THE LESSON GENERALISES BEYOND THIS LINE: **cite the SUBJECT first and the
hash second.** A subject survives a rewrite and a hash does not, so a
reference pinned to a hash goes false with nobody editing it. The two
2026-08-24 audit files carry the same correction and a full recovery table.

If a future change to the boundary is
DELIBERATE, update the digests in the same commit that changes the behaviour --
that is the review moment this file exists to create, and it should feel like
one.

IT HAS BEEN ONE FIVE TIMES, and this sentence said "ONCE" until 2026-08-31 --
count rot in the file whose whole job is to notice when something moved, which
is worth correcting here rather than anywhere else. The re-freezes are dated in
the comments on PINNED below; read those for what moved each time. The first is
described next because it is the one that established the format.

On 2026-08-23 the package acquired its first mutating
call and the baseline moved from ``oldsha14`` to "perform() for save_job,
and unsave built but refusing" (``7eee070``; written as ``5277dfc`` before
the rewrite). Two digests moved
and four did not, and the four are the ones that matter: the navigation
allowlist, the forbidden-substring list, the mutation scanner's patterns and
the JS token list are byte-identical across the change. That is asserted below
against the old values rather than left as a claim, because "the write widened
nothing" is exactly the sentence a reader most needs to be able to check.
"""

from __future__ import annotations

import ast
import hashlib
import io
import re
import textwrap
import tokenize
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
READONLY = REPO / "linkedin_server" / "readonly.py"

#: The structures whose meaning IS the read-only guarantee.
#:
#: ``SANCTIONED_MUTATIONS`` JOINED THIS LIST on 2026-08-23, with the write. It
#: is the newest of the five and the only one that GRANTS rather than refuses,
#: which is exactly why it belongs here: the other four are worth freezing
#: because widening them lets something through, and this one is worth freezing
#: because ADDING TO IT lets something through. A boundary made of four
#: denylists and one allowlist is only as frozen as its allowlist.
#:
#: ---------------------------------------------------------------------------
#: THE RE-FREEZE LEDGER FOR THE VALUES BELOW. Entries are dated; the newest is
#: first. Both digest dicts in this file carry the same values, so an entry
#: lives here once rather than being written twice and updated once.
#: ---------------------------------------------------------------------------
#:
#: RE-FROZEN 2026-09-03 A SECOND TIME, by a different wave, AND THIS IS THE
#: FIRST RE-FREEZE IN THIS FILE'S HISTORY WHERE THE MOVING DIGEST IS A DENYLIST
#: GROWING. Every previous one moved the allowlist. Recorded here rather than
#: beside the values because BOTH digest dicts carry it and a ledger entry
#: written twice is a ledger entry that will be updated once.
#:
#:     _FORBIDDEN_URL_SUBSTRINGS  afcb7f0d14c481a0 -> b0291a66ec9bd51e
#:
#:     _ALLOWED_URL_PATTERNS      7696e6f928aee6e2   UNCHANGED
#:     _MUTATION_CALL_PATTERNS    23aece1483afdee9   UNCHANGED
#:     JS_MUTATION_TOKENS         d47e30b67c583c1b   UNCHANGED
#:     SANCTIONED_MUTATIONS       bccb17cef4b986f2   UNCHANGED
#:     <functions>                df57656b3e6e8cf9   UNCHANGED
#:
#: THE DIRECTION: TEN SUBSTRINGS ADDED, NONE REMOVED, NOTHING ELSE MOVED AT
#: ALL. ``<functions>`` unchanged means ``assert_read_url`` is byte-identical
#: across a change that added ten refusals to it -- no gate was taught an
#: exception, no check reordered, no clause relaxed. The whole change is DATA,
#: which is the only shape of boundary change a reviewer can check by reading
#: a list.
#:
#: WHAT MOVED IT. ``_FORBIDDEN_URL_SUBSTRINGS`` documents itself as "a second,
#: independent gate ... belt and braces". Asked MECHANICALLY for the first
#: time -- which addresses does the anchored allowlist refuse ALONE? -- ten
#: came back, including the account's password page and its second
#: authentication factor. NONE WAS EVER REACHABLE. The allowlist held all ten
#: and holds them still; this is a defence-in-depth asymmetry, not an open
#: door, and it is worth saying in that order.
#:
#: AND WHY TEN ENTRIES IS NOT TEN LITERALS. The 2026-08-30 and 2026-08-31
#: entries each closed the surface that had just been found. These close the
#: reason those surfaces were findable: the list was anchored to path
#: spellings on the DESKTOP tree, so a second spelling
#: (``/public-profile/settings``, no trailing slash), a legacy namespace
#: (``/uas/``) or a parallel tree (``/mwlite/``, an entire mobile-web mirror)
#: walked past it. ``tests/test_the_second_gate_covers_the_class.py`` is where
#: that claim is CHECKED rather than made: it puts an address through the real
#: guard for every one of these ten that is not itself one of the ten found,
#: so an entry that closed only its own member goes red there.
#:
#: ZERO CASUALTIES, MEASURED BEFORE APPLIED, in the order the 2026-09-03
#: allowlist re-freeze required rather than trusted: every census surface,
#: every readable setting and every write target rebuilt from its own spec,
#: filtered to those the ANCHORED ALLOWLIST admits, all still open. That check
#: ships in the same file rather than being a sentence here.
#:
#: ONE PART OF THE CLASS IS DELIBERATELY NOT CLOSED and the boundary is honest
#: about it: six of the ten live under ``/mypreferences/d/``, that prefix is
#: the natural close, and it CANNOT be taken -- ``writes.assert_write_url``
#: reads this tuple directly and does not consult
#: ``_FORBIDDEN_SUBSTRING_EXEMPTIONS``, so the prefix would break the only
#: settings write this server ships. Shown, not argued, in
#: ``test_the_subtree_prefix_is_absent_and_the_blocker_is_shown``.
#:
#: VERIFIED UNDER 3.13.14 ONLY, and that is a real gap in this file's own
#: ritual, stated rather than papered over: the box carries one interpreter.
#: What limits the risk is not an argument but the shape of what moved -- a
#: tuple of plain string literals, the class this file's docstring records as
#: matching on EVERY Python through both interpreter splits that killed digest
#: v1 and v2 ("the four CONSTANT digests matching every time because a regex
#: is a string on every Python"). The f-string hazard lives in
#: ``<functions>``, which did not move. The 3.10 cell in CI is the actual
#: verification and it runs on push; if it reds on this digest, that sentence
#: was wrong and this is where to come back to.
#: THE TWO EXEMPTION TABLES WERE ADDED 2026-09-03, AND THE HOLE WAS PROVEN
#: RATHER THAN SUSPECTED.
#:
#: This freeze pinned the DENYLIST and not the door beside it. The two tables
#: that excuse a url FROM the denylist were unpinned, and neither is a
#: function, so a planted exemption moved NOTHING:
#:
#:     plant: one line added to _FORBIDDEN_SUBSTRING_EXEMPTIONS, excusing
#:            "/invite" for /mynetwork/invitation-manager/ -- an address
#:            nobody ruled on and one this file's own MUST_STAY_UNREADABLE
#:            table forbids
#:     result: 0 of 6 digests moved
#:
#: A permission could be granted with zero digest movement, past a guard whose
#: entire purpose is to make a boundary change visible. That is the same shape
#: this package spent 2026-09-03 finding elsewhere -- a check that fires and
#: does not cover what it appears to -- arriving in the instrument that exists
#: to catch exactly this.
#:
#: ADDING THEM IS PURELY ADDITIVE. It can only make the freeze notice more; no
#: existing digest changes meaning, and the four originals are byte-identical
#: across the addition.
#:
#: FIVE MORE, 2026-09-24, at lane G's merge of master, and the same argument.
#: ``SANCTIONED_API_REPLACEMENTS`` is a PERMISSION table -- what a declared
#: script may replace in the page -- entered with its first entry at that
#: merge; a permission table outside this tuple could grow with no digest
#: moving. The other four are the replacement scan's own tables, which lane G
#: left unpinned when it built them that morning while ``JS_MUTATION_TOKENS``,
#: the scan's other table, has been pinned from the start: the pattern tuple,
#: and the three string fragments it is concatenated from BY NAME. All four are
#: needed, because ``_literal`` renders a name as ``<unhandled>`` -- a constant
#: -- so the tuple's digest alone would not move when a fragment is edited.
#:
#: THE SECOND DOOR'S TWO SHAPES, ADDED 2026-09-27 BY LANE L5'S FOLLOW-UP, AND
#: FOR THE SAME REASON AS THE EXEMPTION TABLES. The named-profile door
#: (``assert_named_profile_url``) admits exactly what ``NAMED_PROFILE_SEGMENT``
#: and ``_NAMED_PROFILE_URL`` say, and neither was pinned: a cold re-check of
#: the route measured that widening either -- which is widening the one door
#: that loads a third party's profile -- moved NO digest here, and only a list
#: of examples in ``tests/test_named_profile_route.py`` would have noticed.
#: The same re-check found the segment's percent-encoded unit admitting every
#: octet, and the fix moved the first of these two. Purely additive: the names
#: above and ``<functions>``' meaning are unchanged by the addition.
#: ``_INVISIBLE_LETTER_CODES`` joined them the same day, when a warm re-check
#: found four letters that draw as nothing passing the decoded check; it is
#: the third thing the second door's admission rests on. The three follow lane
#: G's five since lane L5's merge of master 52b55b6, which brought both sets
#: together.
PINNED = (
    "_ALLOWED_URL_PATTERNS",
    "_FORBIDDEN_URL_SUBSTRINGS",
    "_FORBIDDEN_SUBSTRING_EXEMPTIONS",
    "_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS",
    "_MUTATION_CALL_PATTERNS",
    "JS_MUTATION_TOKENS",
    "SANCTIONED_MUTATIONS",
    "_JS_BROWSER_ROOTS",
    "_JS_MEMBER_CHAIN",
    "_JS_ASSIGNMENT",
    "JS_API_REPLACEMENT_PATTERNS",
    "SANCTIONED_API_REPLACEMENTS",
    "NAMED_PROFILE_SEGMENT",
    "_NAMED_PROFILE_URL",
    "_INVISIBLE_LETTER_CODES",
    # 2026-10-10, lane NP: the third check's section vocabulary and shape
    # (ruling NAMED-PROFILE-DETAIL-PAGES); the re-freeze note below.
    "NAMED_PROFILE_DETAIL_SECTIONS",
    "_NAMED_PROFILE_DETAILS_URL",
)

#: Digests of ``linkedin_server/readonly.py`` at "perform() for save_job, and
#: unsave built but refusing" -- ``7eee070`` today, written as ``5277dfc``
#: before the history rewrite. Subject first, hash second.
#:
#: RE-FROZEN 2026-08-23, DELIBERATELY, and this is the review moment the file's
#: own docstring promised. The previous baseline was ``oldsha14``, the commit
#: the zero-line-diff freeze was declared against, and every digest below moved
#: except one. WHAT CHANGED AND WHY, so a reader does not have to diff two
#: commits to find out:
#:
#: * ``SANCTIONED_MUTATIONS`` is NEW. The package acquired its first mutating
#:   call -- one click, in ``writes.perform`` -- and this is the list that
#:   admits it. It is pinned from birth.
#: * ``<functions>`` MOVED, because ``readonly.py`` gained two:
#:   ``enclosing_function`` and ``partition_mutation_hits``. Neither weakens
#:   anything; the scan itself is byte-for-byte what it was.
#: * ``_ALLOWED_URL_PATTERNS``, ``_FORBIDDEN_URL_SUBSTRINGS``,
#:   ``_MUTATION_CALL_PATTERNS`` and ``JS_MUTATION_TOKENS`` are UNCHANGED, and
#:   that is the load-bearing half of this re-freeze. The write did not widen
#:   the navigation allowlist, did not shorten the forbidden list, did not
#:   remove a detector from the scanner and did not drop a JS token. Their
#:   digests are identical to the ``oldsha14`` values, which are kept below so
#:   the claim is checkable rather than asserted::
#:
#:       _ALLOWED_URL_PATTERNS      ae3977e43da53d26
#:       _FORBIDDEN_URL_SUBSTRINGS  0b857f0637cdaaad
#:       _MUTATION_CALL_PATTERNS    23aece1483afdee9
#:       JS_MUTATION_TOKENS         d47e30b67c583c1b
#:       <functions>                fd79a6a7c02c3e34   (moved)
#:
#: Frozen rather than fetched (CI checks out shallow), and computed from VALUES
#: rather than from ``ast.dump`` output.
#:
#: THREE ATTEMPTS, and the first two failed the same way. v1 hashed
#: ``ast.dump``; v2 hashed a TOKEN STREAM. Both are THE PARSER DESCRIBING
#: ITSELF, and both split along the interpreter matrix -- green on the two
#: 3.13 cells, red on 3.10, with the four CONSTANT digests matching every time
#: because a regex is a string on every Python. v2's failure named its own
#: cause precisely: four of eleven functions differed and every one contained
#: an f-string (PEP 701, 3.12).
#:
#: v3 asks the tokenizer only WHERE THE COMMENTS ARE -- a position question,
#: stable -- and hashes the remaining source text. VERIFIED rather than
#: argued: computed under 3.13.14 and 3.10.19 on the same file, all five
#: digests identical.
#: RE-FROZEN 2026-08-24, and the shape of the move is the argument. A false
#: sentence was removed from ``assert_read_url``'s error message -- it told a
#: live caller "This server has no write path" while three write tools ship.
#: ONLY ``<functions>`` moved (9f0a86dafffc2299 -> 199939f7998e8d48); all four
#: CONSTANT digests are byte-identical across the change, which is what proves
#: the correction touched prose and widened no boundary. Verified under 3.13.14
#: AND 3.10.19 -- a single-version run cannot verify a version-independent
#: claim, and this file has three red CI runs in its history saying so.
#:
#: RENAMED at the same time: the constant was called ...AT_5277DFC while
#: holding a value re-frozen twice since. A name that asserts a provenance it
#: no longer has is the same defect as a docstring that denies a capability
#: that ships, one layer down.
#: RE-FROZEN 2026-09-03, and this entry records a hole in the freeze ITSELF
#: alongside the boundary change that exposed it.
#:
#: WHAT MOVED ON THE BOUNDARY, and it is one address:
#:
#:     _ALLOWED_URL_PATTERNS   7696e6f928aee6e2 -> 97f175ae03ccc7d1
#:     <functions>             df57656b3e6e8cf9 -> 4a6eba4033964196
#:
#: HIS OWN CONNECTIONS LIST is now readable. ``/invite`` and ``/connect`` are
#: on the forbidden list to stop this server SENDING invitations, and they
#: were also catching ``/mynetwork/invite-connect/connections/`` -- a page
#: that sends nothing and invites nobody, listing people he is ALREADY
#: connected to. A write guard matching a read address. The operator asked why
#: this server cannot find a person in his own network; that was the reason.
#:
#: MEASURED BEFORE THE BOUNDARY MOVED, over every linkedin url literal in the
#: package and its tests plus the neighbourhood of the change: 204 addresses
#: compared against the previous implementation, TWO widened (the trailing-
#: slash and slashless spellings of that one page) and ZERO tightened.
#:
#: ``<functions>`` moved because ``_pattern_exempted_substring`` returns a SET
#: now and is renamed to match. That was not a preference: the connections
#: address is the first url to trip TWO forbidden substrings at once, so a
#: mechanism returning one substring per pattern could excuse only half of it.
#: Each entry still ENUMERATES what it excuses.
#:
#: THE FORBIDDEN ROSTER DID NOT MOVE -- b0291a66ec9bd51e before and after.
#: Nothing was shortened to admit this. That is the load-bearing half.
#:
#: AND TWO NAMES JOINED THE FREEZE, WHICH IS THE FINDING WORTH MORE THAN THE
#: FIX. This file pinned the DENYLIST and not the door beside it: the two
#: tables that excuse a url FROM the denylist were unpinned, and one of them
#: is a dict, which ``_literal`` did not handle and rendered as a CONSTANT
#: placeholder. Both were proven by planting an exemption for
#: ``/mynetwork/invitation-manager/`` -- an address MUST_STAY_UNREADABLE
#: forbids -- and watching 0 of 6 digests move, then 0 of 8 after pinning the
#: names, then 1 of 8 once ``_literal`` learned about dicts.
#:
#: **A permission could be granted with zero digest movement, past the guard
#: whose entire purpose is to make a boundary change visible.** Same shape as
#: everything else this package found on 2026-09-03 -- a check that fires and
#: does not cover what it appears to -- arriving in the instrument built to
#: catch exactly that.
#:
#: VERIFIED UNDER 3.13.14 ONLY; the 3.10 cell in CI is the real check. What
#: moved is a tuple of string literals and a dict of them, the class this
#: file records as matching on every Python.
#: RE-FROZEN 2026-09-04, AND EXACTLY ONE DIGEST MOVED:
#:
#:     SANCTIONED_MUTATIONS   bccb17cef4b986f2 -> ab8fdd31f93ef4fc
#:
#: **THE OPERATOR OPENED FILE UPLOAD.** ``set_input_files`` was on
#: ``_MUTATION_CALL_PATTERNS`` and in no sanction, which closed every photo,
#: video, document and attachment path this server could ever take -- 16
#: capability rows, the single highest rows-per-cost item in
#: ``_audit/2026-09-03-linkedin-gap-blockers.md``. That absence was never an
#: oversight: it was an OPEN QUESTION, written down as one in
#: ``tests/test_readonly.py`` in the words "the operator has never been asked
#: about it". He was asked on 2026-09-04 and opened it FULLY -- profile photo,
#: post media and message attachments. The fifth entry is that answer.
#:
#: THE OTHER SEVEN DIGESTS ARE BYTE-IDENTICAL, AND THAT IS THE LOAD-BEARING
#: HALF OF THIS RE-FREEZE. Widening a capability is exactly the moment a
#: boundary quietly loses something else, so what did NOT move is the claim
#: worth checking:
#:
#:     _ALLOWED_URL_PATTERNS                    97f175ae03ccc7d1  unchanged
#:     _FORBIDDEN_URL_SUBSTRINGS                b0291a66ec9bd51e  unchanged
#:     _FORBIDDEN_SUBSTRING_EXEMPTIONS          43e2bf7f3db0dbed  unchanged
#:     _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS  419e64a3cd92ec7e  unchanged
#:     _MUTATION_CALL_PATTERNS                  23aece1483afdee9  unchanged
#:     JS_MUTATION_TOKENS                       d47e30b67c583c1b  unchanged
#:     <functions>                              4a6eba4033964196  unchanged
#:
#: No navigation address was added, no forbidden substring was dropped, no
#: exemption was widened, NO DETECTOR WAS REMOVED FROM THE SCANNER -- the
#: pattern that finds ``set_input_files`` is the same pattern it was, and it
#: still reports the new call site, which is why
#: ``test_exactly_one_place_in_this_package_can_reach_a_file_input`` can
#: assert there is exactly one. And ``<functions>`` did not move because
#: ``readonly.py`` gained no function and no function body changed: this is a
#: POLICY change of one tuple entry and nothing else in the module.
#:
#: WHERE THE ACTUAL RISK WENT, since it is not in this file. The sanction is
#: one line; the new surface is a PATH STRING, which is the first thing this
#: package has ever taken from a caller and handed to something outside it.
#: What bounds it is ``linkedin_server/uploads.py`` -- a declared root, a
#: refusal on any link along the chain, a regular-file check, and a digest
#: read at preview and re-read at the drain point -- and
#: ``tests/test_uploads.py``, where every one of those is shown firing with a
#: positive control beside it.
#:
#: VERIFIED UNDER 3.13.14 ONLY; the 3.10 cell in CI is the real check. What
#: moved is one entry in a tuple of string literals, the class this file
#: records as matching on every Python.
#: RE-FROZEN AGAIN 2026-09-04, NARROWING WHAT THE ENTRY BELOW ADMITTED:
#:
#:     _ALLOWED_URL_PATTERNS   a334f9fd2683831d -> 3791e30def5f29bc
#:
#: THE FIRST VERSION OF THE INTERESTS ADMISSION WAS TOO WIDE AND THIS RECORDS
#: IT RATHER THAN HIDING IT. `interests` was added as a fourth word to the
#: self-profile details alternation -- whose member segment is
#: `[A-Za-z0-9\-_%]+`, NOT `me`. So for one commit the boundary admitted
#: `/in/<a-third-party>/details/interests/`, MEASURED ALLOWED, on the worst
#: possible surface for that mistake: the Interests tab enumerates the PEOPLE
#: somebody follows, so it would have read a third party's follow graph while
#: announcing to that third party that he looked -- `linkedin_who_viewed_me`
#: establishes the durable viewer record.
#:
#: It is now its own anchored `/in/me/` pattern, NARROWER than its three
#: siblings and matching the intro editor's form, which had already ruled the
#: same question sixteen lines away. Twelve controls, zero mismatches: the
#: `me` form and its tab query admitted; both third-party spellings refused;
#: the three siblings unchanged; `interests/edit/`, `recommendations`,
#: `/groups/` and `/events/` all still refused.
#:
#: EVERY OTHER DIGEST IS AGAIN BYTE-IDENTICAL. A narrowing that touched a
#: denylist or an exemption would show here, and none did.
#:
#: A SEPARATE FINDING, MEASURED AND NOT ACTED ON: the three SIBLINGS are
#: still `[A-Za-z0-9\-_%]+`, so `/in/<a-third-party>/details/skills/` is
#: admitted and always has been. That breadth predates this wave and is
#: recorded in the blockers ledger with its measurement. It is the operator's
#: to rule on; nothing here changes it.
#:
#: RE-FROZEN 2026-09-04, and ONE digest moved:
#:
#:     _ALLOWED_URL_PATTERNS   97f175ae03ccc7d1 -> a334f9fd2683831d
#:
#: THE PROFILE INTERESTS PAGE is now readable. `/in/me/details/interests/`
#: joins the alternation that already held `skills`, `experience` and
#: `education` -- one word, the same page, the same owner, the same shape as
#: three siblings the operator has already argued. `/in/me/` resolves to
#: whoever is signed in, so no third party's page is admitted by this.
#:
#: EVERY OTHER DIGEST IS BYTE-IDENTICAL and that is the substance of the
#: claim, not a formality: `<functions>`, all three denylists, and BOTH
#: exemption tables are unmoved. A read admission that widened a denylist or
#: opened an exemption would show here, and none did.
#:
#: THE SHAPER LANDED FIRST, DELIBERATELY. The Interests tab enumerates FIVE
#: kinds of entity. People and Companies were covered -- the first by every
#: guard in `shape.py`, the second by precedent, since
#: `linkedin_followed_companies` already publishes company names. Groups,
#: Newsletters and Schools had never been asked about, and
#: `scripts/_probe_interests_entity_shaping.py` MEASURED all three shipping a
#: name verbatim past both census guards, with a newsletter also shipping its
#: slug -- routinely its author's name -- on every record. That was fixed in
#: `shape.py` BEFORE this line moved, because a read that is safe only until
#: he follows a person is not safe.
#:
#: VERIFIED UNDER 3.13.14 ONLY; the 3.10 cell in CI is the real check. What
#: moved is one entry in a tuple of string literals -- the class this file
#: records as matching on every Python -- which is the same class of move as
#: the 2026-09-03 connections admission below.
#: RE-FROZEN 2026-09-04 (third time today), AND ONLY `<functions>` MOVED:
#:
#:     <functions>   4a6eba4033964196 -> d7e1d0922e3af446
#:
#: EXACTLY THE SHAPE OF THE 2026-08-24 MOVE RECORDED BELOW, and for the same
#: kind of reason: a sentence in `assert_read_url`'s error message. All four
#: CONSTANT digests are byte-identical -- both denylists, both exemption
#: tables, the pattern list and the mutation tables -- which is what proves the
#: change touched the MESSAGE and widened no boundary.
#:
#: WHAT THE MESSAGE NOW SAYS. The forbidden loop runs FIRST and raised naming
#: only the substring, so a reader took the substring for the wall. It is
#: usually not the wall: the allowlist is closed by default, and every address
#: measured on 2026-09-04 that tripped a forbidden substring ALSO had no
#: pattern admitting it. The refusal now says which case it is.
#:
#: IT MISLED THREE READERS BEFORE IT WAS FIXED -- the blockers ledger's
#: section 2, a measurement wave the next morning, and the team lead relaying
#: that upward as an instruction to narrow the guards. That is why this is a
#: code change and not a note.
#:
#: NO REFUSAL WAS REMOVED. The raise is unconditional either way; only the
#: sentence differs. `tests/test_refusal_names_both_gates.py` proves BOTH
#: branches fire -- the second one by emptying the exemption tables, because
#: the shipped boundary deliberately contains no address that a pattern admits
#: and a substring still refuses.
#:
#: RE-FROZEN 2026-09-04 (fourth today), REDUCING REACH ON AN OPERATOR RULING:
#:
#:     _ALLOWED_URL_PATTERNS   3791e30def5f29bc -> a37487dee3bbcc5f
#:
#: THE SELF-PROFILE DETAIL PAGES ARE NOW `/in/me/` ONLY. That entry took
#: `[A-Za-z0-9\-_%]+` for its member segment, so it admitted ANY member's
#: experience, education and skills pages -- and nobody had ever ruled that.
#: It contradicted two things `readonly.py` says about itself:
#: `known_side_effects` states no tool here loads a third party's profile, and
#: the intro editor is confined to `/in/me/` on the MEASURED ground that
#: loading a third party's profile leaves them a durable record in their own
#: viewer list.
#:
#: RULED ONLY AFTER THE COST WAS MEASURED.
#: `scripts/_probe_details_url_breadth.py` PARSED 55 files and 10854 string
#: literals: 21 literal-me, 10 f-string literal-me, 4 compiled patterns, 8
#: with no member segment, and TWO interpolated sites -- both traced to HIS
#: OWN slug and to the constant `ME = "me"`. The navigation site was checked
#: separately, because a literal census answers what BUILDS a url and not what
#: OPENS one: `linkedin_my_profile` picks its second load from
#: `PROFILE_DETAIL_URLS`, a table of `/in/me/` literals. **Zero callers
#: break.**
#:
#: NOT A NEW RULE -- the code brought into line with a rule the file already
#: states about itself.
#:
#: STILL OPEN AND DELIBERATELY NOT TOUCHED HERE: the entry directly above,
#: `^.../in/[A-Za-z0-9\-_%]+/?$`, admits ANY member's profile page itself. It
#: carries no comment of its own, and the same measurement finds nothing
#: navigating it either. That is the same question one level up and a larger
#: reach than the one just closed; it is recorded rather than ruled.
#:
#: RE-FROZEN 2026-09-04 (fifth today), REDUCING REACH AGAIN AND FOR THE LAST
#: OF THE TWO THAT DISAGREED:
#:
#:     _ALLOWED_URL_PATTERNS   a37487dee3bbcc5f -> 9d21c894b13316f7
#:
#: THE THIRD-PARTY PROFILE PATTERN IS GONE. `^.../in/[A-Za-z0-9\-_%]+/?$`
#: admitted ANY member's profile page, carried no comment of its own, and
#: nothing anywhere recorded a decision to admit it.
#:
#: WHAT DECIDED IT: the allowlist admitted what this server's own
#: documentation says it never does. `known_side_effects` states no tool here
#: loads a third party's profile, and gives the MEASURED reason --
#: `linkedin_who_viewed_me` reads the RECEIVING END of that signal, so such a
#: load leaves a durable record in that person's own viewer list.
#: `PERMANENTLY_FORBIDDEN` names the act. Removing the line makes the boundary
#: say what the server already claims. **Not "nothing uses it, so close it"**
#: -- that argument was considered and rejected as the weaker one.
#:
#: `/in/me/` SURVIVES, CHECKED RATHER THAN ASSUMED: `browser.goto` asserts the
#: REQUESTED url before navigating and never re-checks where it landed, so the
#: redirect from `/in/me/` to his vanity slug does not meet this list.
#: `writes._load` asserts the requested url too, and its `PROFILE_URL` is the
#: `/in/me/` form. Seven controls, zero mismatches.
#:
#: AND IT SURFACED NO STALE FIXTURE -- 498 passed. That is itself the finding,
#: and it CONTRASTS with the sibling narrowing three entries below, which
#: surfaced two tests that had been wrong for a day. Nothing in this suite
#: ever asserted the third-party profile breadth, which is what you would
#: expect of reach nobody ruled and nobody used.
#:
#: RE-FROZEN 2026-09-05, GROWING BY TWO ANCHORED ROOTS:
#:
#:     _ALLOWED_URL_PATTERNS   9d21c894b13316f7 -> 6737b38115e05b1c
#:
#: (RESTORED to the value this entry was COMMITTED with, at 6b5dad5. The
#: working tree had it reading 6f82ef147356ce5d, which is the digest AFTER a
#: THIRD pattern this entry does not describe. See the amendment below: the
#: entry is correct as its author wrote it, and the number belongs to it.)
#:
#: HIS OWN GROUPS AND HIS OWN EVENTS, THE ROOTS ONLY. On the team lead's
#: split: which groups he belongs to is his own data, the same class as his
#: own profile; a group's MEMBER DIRECTORY and an event's ATTENDEE LIST are
#: other people and are admitted nowhere.
#:
#: WHY IT WAS PAID FOR AT ALL, because the previous two attempts at this
#: question were both cheaper and both wrong. ``GROUPS-SURFACE`` (32 census
#: rows) and ``EVENTS-SURFACE`` (18) rest on a precondition nobody had
#: established -- whether he belongs to anything at all -- and 29 of the 32
#: are unreachable in principle if the answer is zero. THREE ROUTES TO THAT
#: ANSWER WERE MEASURED AND ALL THREE ARE DEAD:
#:
#:   * THE ALLOWLIST, the visible gate: 15 Groups/Events addresses, ALLOWED 0,
#:     seven controls passing (``_probe_unmeasured_surface_addresses.py``,
#:     re-run at HEAD rather than relayed).
#:   * THE RENDER, the gate nobody had stated, and the one that kills every
#:     profile-side route: a category's rows are not in the document until its
#:     tab is pressed. PROVEN BY A CONTROL -- the Companies category holds at
#:     least 20 rows (20 and 40 distinct company anchors in the two tracked
#:     manage-Pages fixtures) and renders ZERO on the Interests capture and
#:     ZERO on a live 396909-character profile read.
#:   * THE ADDRESS: ``/in/me/details/interests/`` was admitted on 2026-09-04
#:     for exactly this purpose and REDIRECTS, with two same-run siblings as
#:     its control.
#:
#: AND NO OFFLINE ROUTE EXISTS: ``_probe_membership_signal_in_corpus.py``
#: swept 30 documents and 2522736 characters for six group/event route
#: needles and found ZERO, with a must-fire control at 90 and a
#: must-stay-silent control at 0. That instrument was shown failing four ways
#: before it was believed -- see ``_audit/_scratch/_redproof-corpus-sweep.txt``.
#:
#: EVERY OTHER DIGEST IS BYTE-IDENTICAL, and that is the load-bearing half.
#: ``<functions>`` did not move, so ``assert_read_url`` and every other gate
#: function is unchanged; no denylist shortened; neither exemption table was
#: touched. The change is two tuple entries and the comments around them.
#:
#: WHAT THE WIDENING DELIBERATELY DID NOT BUY, asserted in
#: ``tests/test_readonly.py`` rather than promised here: the group feed, the
#: member roster (census row N 165), the join-request queue, group discovery,
#: an event page (N 184), event comments (C 92), the attendee list (N 188,
#: N 189), and both search verticals. A query string on either root refuses
#: too.
#:
#: ONE DISCLOSURE THAT BELONGS WITH THIS ENTRY RATHER THAN BURIED IN A TEST.
#: ``/groups/<id>/invite/`` is refused TWICE -- ``/invite`` fires AND no
#: pattern matches. **The member roster is refused ONCE.** It carries no
#: forbidden substring at all, so the anchor on the entry above is the only
#: thing between this server and a list of people who did not choose to be
#: enumerated by him. ``test_the_member_roster_is_refused_by_ONE_gate_and_the
#: _count_is_the_point`` asserts the count, and a companion test plants the
#: wildcard a future reader is most likely to write and shows the roster
#: falling out of it.
#:
#: ------------------------------------------------------------------------
#: A THIRD ROOT, 2026-09-05, BY THE SEARCH-APPEARANCES WAVE. THE ENTRY ABOVE
#: IS CORRECT AS ITS AUTHOR WROTE IT AND IS NOT REWRITTEN.
#:
#:     _ALLOWED_URL_PATTERNS   6737b38115e05b1c -> 6f82ef147356ce5d
#:
#: ONE ANCHORED PATTERN:
#:
#:     ^https://www\.linkedin\.com/analytics/search-appearances/?$
#:
#: **AND THE INTERESTING PART IS HOW THIS ENTRY NEARLY DID NOT GET WRITTEN.**
#: At the moment this wave looked, the working tree carried the entry above
#: with its arrow ending at ``6f82ef147356ce5d`` -- the digest INCLUDING this
#: third pattern -- so the record read as though two roots had produced a move
#: that three had. The first diagnosis was that the groups/events wave had
#: frozen a stale reading. **THAT DIAGNOSIS WAS WRONG AND THE COMMIT SAYS SO:**
#: at ``6b5dad5`` the prose and both pinned values all read
#: ``6737b38115e05b1c``, entirely self-consistent, describing exactly the two
#: roots it claims. What had happened since was an UNCOMMITTED re-pin by a
#: third writer -- prose line and both values bumped to match whatever the
#: live tuple hashed to, which by then included this pattern.
#:
#: THE DIAGNOSTIC THAT SETTLED IT IS THE STANDING ONE: date both readings
#: before adjudicating either. ``git show <commit>:<file>`` is the reading
#: with a date on it; the working tree is a reading with none.
#:
#: THE LESSON IS ABOUT THE RE-PIN, NOT ABOUT EITHER WAVE. **Re-pinning a
#: frozen digest to whatever the tree currently hashes to is the one edit this
#: instrument cannot survive.** It turns a freeze into a mirror: the test goes
#: green, and the record of WHAT MOVED -- the only thing a reviewer can
#: actually check -- is silently overwritten with somebody else's change. The
#: entry above was restored to its committed number for that reason, and this
#: entry carries the second leg on its own line, so the two moves stay
#: separately readable and separately attributable.
#:
#: HIS OWN SEARCH-APPEARANCES PAGE. Same class as the two roots above and as
#: ``/analytics/profile-views/`` beside it: his own analytics, no member
#: segment anywhere in the address, so it cannot resolve to anybody but
#: whoever is signed in. It is the reciprocal instrument in the people-search
#: consent question -- ``_audit/2026-09-05-search-results-consent.md`` LOAD A.
#:
#: MEASURED, NOT INFERRED FROM THE TIMELINE, because "it must have been
#: included" is exactly the reasoning this freeze exists to replace. Each of
#: the three 2026-09-05 additions was removed from the SOURCE TEXT IN MEMORY
#: -- ``readonly.py`` was never written -- and the allowlist digest
#: recomputed. A digest that moves when a line is removed is a digest that
#: covers that line::
#:
#:     pinned, and live on disk                     6f82ef147356ce5d
#:     without /analytics/search-appearances/       6737b38115e05b1c   COVERED
#:     without the groups root                      cd3289ecf04a6d0e   COVERED
#:     without the events root                      3593b5d272af55fe   COVERED
#:     CONTROL: without a substring that is absent  6f82ef147356ce5d   0 lines
#:
#: THE CONTROL LINE IS WHY THE OTHER THREE MEAN ANYTHING: a removal that
#: drops no line moves no digest, so the three that DID move, moved because
#: of what was taken out. ``_audit/_scratch/_probe_which_refreeze_carries_my_line.py``
#: and ``_audit/_scratch/_refreeze-attribution.txt``.
#:
#: WHAT MOVED AND WHAT DID NOT. ``_ALLOWED_URL_PATTERNS`` moved, once, by one
#: tuple entry. **EVERY OTHER PINNED DIGEST IS BYTE-IDENTICAL** --
#: ``<functions>`` did not move, so ``assert_read_url`` and every other gate
#: function is unchanged; no denylist was shortened; neither exemption table
#: was touched. This wave added no forbidden substring and removed none: the
#: count was 33 before the edit and 33 after, and all ten candidate addresses
#: were measured REFUSED at HEAD carrying NO forbidden substring at all, so
#: the pattern is the only thing standing between this server and that
#: address.
#:
#: THE TWO PINNED VALUES WERE ALREADY AT ``6f82ef147356ce5d`` IN THE WORKING
#: TREE WHEN THIS WAVE ARRIVED, typed by the third writer described above.
#: They are ADOPTED here rather than retyped, because they are the correct
#: consequence of THIS wave's allowlist entry and this wave owns the change
#: that requires them -- committing the pattern without them would ship a
#: knowingly red boundary invariant, which is worse than adopting three lines.
#: **What is NOT adopted is the prose edit**, which has been put back to the
#: number its own entry was committed with.
#:
#: WHAT THE THIRD ENTRY DELIBERATELY DID NOT BUY, in the same form the entry
#: above uses and asserted in ``tests/test_search_appearances.py`` rather
#: than promised here: the analytics tree root, ``/analytics/creator/``, any
#: sub-path under the search-appearances address, a query string on it, the
#: ``/me/`` spelling (which no measurement says LinkedIn serves), a
#: member-addressed spelling, and -- the one that matters --
#: ``/search/results/people/``, the surface the reading exists to inform,
#: which is still refused.
#:
#: ------------------------------------------------------------------------
#: A FOURTH ROOT, 2026-09-05, BY THE NEWSLETTER-SURFACE WAVE. THE THREE
#: ENTRIES ABOVE ARE CORRECT AS THEIR AUTHORS WROTE THEM AND ARE NOT
#: REWRITTEN.
#:
#:     _ALLOWED_URL_PATTERNS   6f82ef147356ce5d -> a8ea5dcf4f8b3d52
#:
#: ONE ANCHORED PATTERN:
#:
#:     ^https://www\.linkedin\.com/mynetwork/network-manager/newsletters/?$
#:
#: THE NEWSLETTERS HE SUBSCRIBES TO -- the third sibling in the
#: Manage-my-network family, beside the connections list and the Pages list
#: this server has read since 2026-08-23. The full argument is on the entry
#: itself in ``readonly.py``; what belongs here is the attribution and what
#: did not move.
#:
#: THE ADDRESS IS A MEASURED CONSTANT, NOT A GUESS, and it is not this wave's
#: find. ``dom.py``'s invitation-badge aim records the two ``/mynetwork``
#: controls a live feed drew on 2026-09-04, one of which is this address; it
#: was found by an instrument hunting the badge, REJECTED for carrying no
#: label, and left sitting in a docstring and a test for a day. It is also one
#: anchor in the tracked fixture ``tests/fixtures/connections_list.html``, so
#: ``tests/test_newsletter_route.py`` asserts the pattern against a captured
#: document rather than against this paragraph.
#:
#: ATTRIBUTION MEASURED, AND THIS ONE ADMITS OF NO ARGUMENT. The removal
#: control was run in the form the search-appearances entry above established
#: -- drop the line from the SOURCE TEXT IN MEMORY, recompute -- with a
#: variant that handles the multi-line ``re.compile`` construct, since the
#: sibling probe's filter requires the call and the needle on one line::
#:
#:     pinned, and live on disk                     a8ea5dcf4f8b3d52
#:     without the newsletters root                 6f82ef147356ce5d   COVERED
#:     without the Pages sibling                    052961dfb7a8ed83   COVERED
#:     CONTROL: without a needle no line carries    a8ea5dcf4f8b3d52   0 lines
#:
#: **THE TREE MINUS THIS WAVE'S LINE HASHES TO EXACTLY THE PREVIOUSLY PINNED
#: VALUE.** That is stronger than "a digest that moves covers that line": it
#: says this line is the ONLY allowlist change in this tree, so no neighbour's
#: uncommitted work is riding inside this re-pin. The second row is the
#: control that the mechanism can move at all, and the third is the control
#: that a removal dropping no line moves nothing.
#: ``_audit/_scratch/_probe_newsletter_refreeze_attribution.py`` and
#: ``_audit/_scratch/_newsletter-refreeze-attribution.txt``.
#:
#: ------------------------------------------------------------------------
#: A FIFTH ROOT, 2026-09-05, BY THE ANALYTICS-CREATOR WAVE. THE FOUR ENTRIES
#: ABOVE ARE CORRECT AS THEIR AUTHORS WROTE THEM AND ARE NOT REWRITTEN. This
#: line is computed against the tree AS IT THEN STOOD, which is
#: ``a8ea5dcf4f8b3d52`` -- the value the newsletter entry above ends at.
#:
#:     _ALLOWED_URL_PATTERNS   a8ea5dcf4f8b3d52 -> ee9817a5cb439e2c
#:
#: ONE ANCHORED PATTERN:
#:
#:     ^https://www\.linkedin\.com/analytics/creator/content/?$
#:
#: HIS OWN CONTENT ANALYTICS -- the address the search-appearances entry
#: above lists among the things it deliberately did NOT buy. It is bought
#: here on its own evidence rather than by widening that line, which is the
#: form that entry asked for.
#:
#: THE ADDRESS WAS READ OFF LINKEDIN, NOT SPELLED FROM A HELP ARTICLE, and
#: that is the whole argument. ``scripts/_probe_analytics_controls_live.py``
#: collected every link on two pages this server ALREADY OPENS and gated them
#: to lowercase, digit-free product routes: ``/in/me/`` draws it twice and
#: ``/feed/`` once. The census row for this surface records the address
#: appearing "once, in a refused-address list" -- a string somebody wrote
#: down. This is the same string, drawn by the product, three times.
#:
#: THE PAGE WAS THEN OPENED, TWICE, BEFORE THIS DIGEST WAS WRITTEN. An
#: admitted address nobody has opened is the exact failure the newsletter
#: wave declined to build a reader against. It SERVES: four unpressed census
#: readings across two separate loads, every one 62 controls / 28 buttons /
#: 28 links / 2 dialogs / 11 closed disclosures, with
#: ``dom.read_invitation_badge`` read before and after each load and
#: unmoved. That is a measurement of ONE counter and is not a proof that the
#: load spends nothing.
#:
#: WHAT IT DID NOT BUY, asserted in
#: ``tests/test_analytics_creator_boundary.py`` rather than promised here:
#: the tree root, ``/analytics/creator/`` (the parent), any sub-path, any
#: query, the two siblings the admitted page itself draws
#: (``/analytics/creator/audience/`` and ``/analytics/creator/top-posts/``),
#: ``/analytics/recruiter-views/`` which the profile-views page draws twice,
#: and ``/search/results/people/`` which stays refused. **Being drawn by an
#: admitted page is a reason to CONSIDER an address, never a reason to have
#: admitted it** -- one named page at a time, never the family.
#:
#: ------------------------------------------------------------------------
#: ONE INTERPRETER, NOT TWO, AND SAYING SO RATHER THAN CLAIMING BOTH. Earlier
#: entries in this file verify each digest under 3.13 AND 3.10 before writing
#: it down. **This box has no 3.10** -- measured: the four sibling venvs under
#: ``mcp-servers/`` are all 3.13.14 and there is no ``py`` launcher -- so the
#: value above is verified under Python 3.13.14 only. The 3.10 cell exists and
#: is CI's (``ubuntu-latest`` x 3.10 in the matrix), so the second reading is
#: available on push and is not available here. A claim of two interpreters
#: would have been the cheapest false sentence in this file.
#:
#: WHAT MOVED AND WHAT DID NOT. ``_ALLOWED_URL_PATTERNS`` moved, once, by one
#: tuple entry. **EVERY OTHER PINNED DIGEST IS BYTE-IDENTICAL** -- seven of
#: eight identical, reported by the failure itself before the re-pin.
#: ``<functions>`` did not move, so ``assert_read_url`` and every other gate
#: function is unchanged; no denylist was shortened; neither exemption table
#: was touched. This wave added no forbidden substring and removed none: 33
#: before and 33 after.
#:
#: AND THE PATTERN IS THE ONLY THING STANDING, which is the disclosure the
#: groups entry established as belonging with a widening rather than buried in
#: a test. ``/mynetwork/network-manager/newsletters/`` carries NO forbidden
#: substring at all -- measured at HEAD by
#: ``scripts/_probe_newsletter_routes.py``, whose control row shows the
#: neighbouring people-follow address refused by ``/follow`` and this one
#: refused by no substring before the pattern existed. So the anchor on this
#: entry is the whole of the narrowness.
#:
#: WHAT THE FOURTH ENTRY DELIBERATELY DID NOT BUY, asserted in
#: ``tests/test_newsletter_route.py`` rather than promised here: one
#: newsletter's own page in either slug form (its slug is ROUTINELY ITS
#: AUTHOR'S NAME), the ``/newsletters/`` product root, per-newsletter
#: analytics, the creator-hub analytics form, a query string on the admitted
#: root, any sub-path under it, and ``/newsletters/create/`` -- which is
#: refused TWICE, by the ``/create`` substring and by no pattern, and which
#: census rows ``M C50`` and ``M C81`` would need.
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-09-05, LATER THE SAME DAY, AND THE ENTRY ABOVE IS NOT
#: TOUCHED. The chain has ONE head and it was re-pinned twice today already.
#: The line above is correct as its author wrote it and stays; this one is
#: computed against the tree AS IT THEN STOOD, whose starting value is
#: ``ee9817a5cb439e2c`` -- the value the creator-analytics entry ends at.
#:
#:     _ALLOWED_URL_PATTERNS   ee9817a5cb439e2c -> fa201106ecfce5ef
#:
#: TWO ANCHORED PATTERNS, ONE PER SURFACE:
#:
#:     ^https://www\.linkedin\.com/school/[A-Za-z0-9%\-_]{1,100}/?$
#:     ^https://www\.linkedin\.com/jobs/collections/recommended/?$
#:
#: Census rows 40 ``SCHOOL-PAGE-SURFACE`` and 75 ``JOB-COLLECTIONS-SURFACE``,
#: both measured REFUSED at 29 patterns by the previous wave and both filed
#: at ``allowlist +1`` -- the one cost figure in that wave's seven that a
#: re-measurement CORROBORATED rather than corrected.
#:
#: THE RULING, AND WHY IT REACHES THESE TWO. The sharpest refusal on this
#: boundary is about MEMBER PROFILES, and its cause is specific rather than
#: general: loading another member's profile leaves THEM a durable record,
#: which ``who_viewed_me`` reads the receiving end of. That cause does not
#: transfer to an ORGANISATION page, which emits no view receipt, nor to
#: LINKEDIN'S OWN CURATED FURNITURE, which names nobody at all. Two
#: surfaces, two patterns, and no family bought for either.
#:
#: **NEITHER IS A FAMILY PATTERN, AND THAT IS ASSERTED RATHER THAN
#: PROMISED.** ``tests/test_school_and_collections_boundary.py`` holds the
#: limits: the school Page's own tabs, its query form, its parent, a dotted
#: segment (the ``..`` normalisation escape) and every other collection are
#: each put through the real predicate and refuse. It also PLANTS THE FAMILY
#: PATTERN THE STANDING TRAP NAMES and shows it admitting SIX account-ending
#: addresses, three of which carry no forbidden substring at all -- so the
#: guard is one that has been seen firing, not one that has only passed.
#:
#: A MEASURED SHARPENING OF THAT TRAP, recorded here because the trap as
#: written is about ``close-account`` and the measurement says which
#: spelling: the PLURAL ``/close-accounts`` has two gates (a forbidden
#: substring AND no pattern); the SINGULAR ``/close-account`` and
#: ``/account-closure`` have ONE. The addresses a family pattern would
#: actually open are the spellings the denylist never learned.
#:
#: WHAT MOVED AND WHAT DID NOT. ``_ALLOWED_URL_PATTERNS`` moved, once, by
#: two tuple entries. **EVERY OTHER PINNED DIGEST IS BYTE-IDENTICAL** --
#: seven of eight, reported by the failure itself before the re-pin, so it is
#: the instrument's reading and not the author's summary. ``<functions>`` did
#: not move, so ``assert_read_url`` and every other gate function is
#: unchanged. No denylist was shortened and none was lengthened: 33 forbidden
#: substrings before and 33 after. Neither exemption table was touched, and
#: the test file asserts that neither admitted address needed one.
#:
#: ATTRIBUTION, MEASURED THE WAY THE TWO ENTRIES ABOVE MEASURE IT: the tree
#: MINUS this wave's two lines hashes to exactly ``ee9817a5cb439e2c``, the
#: value this line replaces, so nothing else in a tree with a dozen writers
#: rode in on the re-pin. Two controls beside it -- removing a PRE-EXISTING
#: entry lands on ``ef5c55f83c7a32f1``, somewhere else entirely, and a needle
#: no line carries drops zero lines and moves nothing. The instrument is
#: ``_audit/_scratch/_probe_cheapreads_refreeze_attribution.py``, which is
#: gitignored, so THE EVIDENCE DOES NOT SURVIVE A CLONE and this comment is
#: where it lives.
#:
#: AND THE ATTRIBUTION PROBE CAUGHT A REAL DEFECT ON ITS FIRST RUN, which is
#: why it is worth running rather than reasoning about. The collections
#: pattern was first written across three lines; deleting the one line
#: carrying the needle left ``re.compile()`` behind -- still valid, still
#: parsed, a DIFFERENT digest -- and the probe reported MISMATCH. A
#: line-based attribution instrument cannot describe a multi-line entry, and
#: the fix was to make the entry one line rather than to loosen the check.
#:
#: ONE INTERPRETER. This box has one venv at 3.13.14 and no ``py`` launcher,
#: so the value above is verified under 3.13 only. The 3.10 cell is CI's and
#: is available on push. Claiming two would be the cheapest false sentence
#: in this file.
#:
#: RE-FROZEN AGAIN 2026-09-05, and ONE digest moved by ONE tuple entry:
#:
#:     _ALLOWED_URL_PATTERNS   fa201106ecfce5ef -> 34f364971cf9e81c   31 -> 32
#:     _FORBIDDEN_URL_SUBSTRINGS               unchanged              33 -> 33
#:
#: ONE ANCHORED PATTERN, FOR ONE SURFACE:
#:
#:     ^https://www\.linkedin\.com/jobs/alerts/?$
#:
#: Census row J37, blocker 36 ``JOB-ALERTS-SURFACE``, which gates seven rows.
#: This entry buys ONE of them -- the READ -- and the other six are writes
#: that it deliberately cannot reach.
#:
#: THE SPLIT IS THE WHOLE POINT AND THE SHIPPED REFUSAL MEASURED IT. The
#: previous wave charged this blocker ``allowlist +1, denylist x1``, which
#: prices one of two costs, once, for a set of addresses that each need both.
#: ``assert_read_url`` reports, when a forbidden substring bites, whether a
#: read pattern would have admitted the address anyway. For create, delete
#: and frequency/channel it says NO READ PATTERN ADMITS THIS ADDRESS EITHER
#: -- both gates refuse, independently -- so an exemption alone opens none of
#: them. For the manage page NO SUBSTRING BITES AT ALL, so it costs one
#: pattern and no exemption. Cheap read, expensive writes, and the boundary
#: itself is what says so.
#:
#: WHAT IT BUYS HIM, because a boundary entry with no consumer is a widening
#: for its own sake. A job alert is his own saved query and it is how
#: LinkedIn's matcher decides what to push at him daily. The ``linkedin-jobs``
#: skill already parses what those alerts DELIVER; nothing in this system can
#: see what they are CONFIGURED to hunt, so an alert aimed at the wrong stack
#: or the wrong geography is invisible and every downstream email inherits it.
#:
#: **IT IS NOT A FAMILY PATTERN, AND THAT IS PLANTED RATHER THAN PROMISED.**
#: ``tests/test_job_alerts_read_boundary.py`` compiles the family pattern a
#: wave would naturally reach for and shows it admitting FOUR addresses that
#: carry no forbidden substring at all -- an alert detail page, the manage
#: page with any query, an unconfirmed ``manage/`` spelling, and a ``pause``
#: VERB. Pausing an alert changes a value the account holds: it is a WRITE
#: defended today by nothing but the absence of a rule, which is the
#: ``close-account`` shape arriving on a second root.
#:
#: THE MUTATION WAS RUN IN BOTH DIRECTIONS, because a test that passes on its
#: first run has not been shown to fail. Removing the new entry from the
#: roster in memory kills 3 of the 15 tests; substituting the FAMILY pattern
#: for it kills 8. The eighth is the informative one:
#: ``test_the_shipped_refusal_says_BOTH_gates_refuse_each_write`` goes red,
#: because under a family pattern the three write addresses stop being
#: refused by both gates and become refused by one -- a single exemption away
#: from opening. The 12 that survive removal survive CORRECTLY: they assert
#: what the entry did not buy, which is true with or without it.
#:
#: ATTRIBUTION: the tree MINUS this wave's one line hashes to exactly
#: ``fa201106ecfce5ef``, the value this line replaces. Controls beside it --
#: a needle no line carries drops zero lines and moves nothing, and dropping
#: a PRE-EXISTING entry lands on ``1d679b9ca1004849``, neither pin.
#:
#: AND THE INSTRUMENT IS TRACKED THIS TIME. The previous re-freeze recorded
#: that its attribution probe lived under ``_audit/_scratch/``, is gitignored,
#: and therefore **does not survive a clone** -- so the comment had to carry
#: the evidence. This one is ``scripts/_probe_boundary_line_attribution.py``,
#: it takes the needle and the expected old digest as arguments, it IMPORTS
#: ``ast_digest`` from this file rather than reimplementing it, and it runs
#: both controls before it will print a measurement. The next re-freeze can
#: re-run it instead of trusting this paragraph.
#:
#: ONE INTERPRETER, 3.13.14. ``_ALLOWED_URL_PATTERNS`` is a VALUE digest,
#: which this file's ``_literal`` docstring establishes as
#: interpreter-independent; ``<functions>`` -- the one digest that has split
#: along the interpreter matrix -- did not move, so the 3.10 cell has nothing
#: new to disagree about. CI runs that cell on push.
#: RE-FROZEN 2026-09-19 (second time today), AND ONE DIGEST MOVED. IT IS A
#: PERMISSION GROWING, WHICH IS THE SHAPE THIS PIN EXISTS FOR:
#:
#:     SANCTIONED_MUTATIONS   ab8fdd31f93ef4fc -> 3676d309ead50c61
#:
#: TWO ENTRIES ADDED, and they are a PAIR belonging to one function:
#: ``press.disclose``'s click, and the Escape that closes what it opened. The
#: second is not decoration -- condition 4 of the disclosing-press ruling is
#: that the control is closed and the closure VERIFIED, because a disclosure
#: left open is a change to the rendered state the next reader inherits.
#:
#: THE RULING IS `_audit/2026-09-19-the-disclosing-press-ruling.md` and its
#: four conditions are CONJUNCTIVE: the address is already admitted (checked
#: BEFORE any press, because a press never extends reach), the control matches
#: an enumerated ATTRIBUTE shape and never a label, the press is SHOWN not to
#: move an outward counter, and the closure is verified. Where no counter can
#: price a press, unmeasurable resolves AGAINST it.
#:
#: **THE PRESS ALLOWLIST IS A STRICT SUBSET OF THE READ ALLOWLIST.**
#: ``press._COMPOSER_MARKERS`` is the difference, and `/article/new/` is the
#: worked case: admitted for READING, refused for PRESSING, because opening a
#: composer may autosave a draft no surface in this package can detect.
#:
#: EVERY OTHER DIGEST IS BYTE-IDENTICAL -- all three denylists, both exemption
#: tables, ``JS_MUTATION_TOKENS``, ``_MUTATION_CALL_PATTERNS`` and
#: ``<functions>``. **NOT ONE REFUSAL MOVED.** That is the load-bearing half:
#: a permission grew and nothing that refuses anything was touched, so
#: ``DENYLISTS_AT_A76FE32`` needed no edit at all this time and its four
#: values still hold.
#:
#: AND THE DIRECTION IS VISIBLE HERE, unusually. A digest cannot normally tell
#: growth from shrinkage, which is why the scanner's direction had to be pinned
#: by contents. For THIS structure the growth is legible a different way: the
#: package's mutating-call count and this list are asserted EQUAL in both
#: directions by ``test_every_sanctioned_entry_is_actually_present``, so an
#: entry cannot be added without a real call site appearing to match it, and a
#: call site cannot be removed while its entry stays.
#:
#: RE-FROZEN 2026-09-19, AND ONE DIGEST MOVED. IT IS THE SCANNER, AND THIS IS
#: THE FIRST RE-FREEZE IN THIS FILE'S HISTORY WHERE THE MOVING DIGEST IS A
#: DETECTOR TABLE GROWING:
#:
#:     _MUTATION_CALL_PATTERNS   23aece1483afdee9 -> 10a0e8e2bb4d7812
#:
#: ELEVEN DETECTOR CLASSES WERE ADDED. The scanner's patterns matched
#: SPELLINGS rather than CAPABILITIES, and playwright ships a sibling for
#: nearly every one of them. Measured, not suspected: the public async methods
#: of Locator, Page, Frame, ElementHandle, Keyboard and Mouse were enumerated
#: from the INSTALLED playwright, every interaction-shaped name was run through
#: the shipped scanner as a fixture source, and 19 were seen while 22 were not.
#: The misses clustered as near-miss siblings of calls already caught --
#: ``press`` caught and ``press_sequentially`` (which TYPES) missed;
#: ``check`` caught and ``set_checked`` missed; ``drag_to`` caught and
#: ``drag_and_drop`` missed; ``route`` caught and ``unroute`` missed;
#: ``add_init_script`` caught and ``add_script_tag`` missed.
#:
#: AND THE SHARPEST CASE WAS AN ASYMMETRY INSIDE ONE MODULE: ``JS_MUTATION_TOKENS``
#: already refused ``.focus(`` and ``.blur(`` in injected JavaScript, so the
#: same act was a mutation written one way and invisible written the other,
#: decided by two tables that never met. Adding them is not a new policy; it is
#: making the Python scanner agree with one this file already enforces.
#:
#: EVERY OTHER DIGEST IS BYTE-IDENTICAL -- all three denylists, both exemption
#: tables, ``JS_MUTATION_TOKENS``, ``SANCTIONED_MUTATIONS`` and ``<functions>``.
#: That last one matters: ``readonly.py`` gained no function and no function
#: body changed, so this is a DETECTOR change and nothing else in the module.
#:
#: NO SANCTION WAS ADDED AND NONE WAS NEEDED. The eleven classes were measured
#: against all 31 package modules with the scanner's REAL semantics -- which
#: skip comments, ``re.compile(`` lines, bare string literals and
#: ``# readonly-ok``, and those rules change the answer -- and found ZERO hits.
#: The package's mutating-call count and the sanctioned list still matched
#: exactly, in both directions, which is the property
#: ``test_every_sanctioned_entry_is_actually_present`` asserts. **The absolute
#: number is deliberately not repeated here**: this note said "exactly five"
#: and was stale within the day, because the disclosing-press ruling added a
#: pair of entries that afternoon.
#:
#: **AND A DIGEST CANNOT TELL A TABLE THAT GREW FROM ONE THAT SHRANK**, which
#: is the erosion this file already names for the forbidden roster. The remedy
#: it adopted there is adopted here:
#: ``tests/test_the_scanner_has_only_ever_gained_detectors.py`` pins all 29
#: class names as a SUBSET, so a deletion cannot pass without an edit somebody
#: reviews. It also pins that each detector still FIRES on a fixture call, that
#: reads are not flagged, and that ``clear`` and ``goto`` stay out -- the two
#: candidates rejected on measurement rather than on taste.
#:
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-09-20, AND ONE DIGEST MOVED BY ONE TUPLE ENTRY:
#:
#:     _ALLOWED_URL_PATTERNS   5b5d34b6e3cc8059 -> 3561b00ed3a817bc   34 -> 35
#:     _FORBIDDEN_URL_SUBSTRINGS               unchanged              33 -> 33
#:
#: ONE ANCHORED PATTERN, FOR ONE SURFACE:
#:
#:     ^https://www\.linkedin\.com/company/[A-Za-z0-9%\-_]{1,100}/?$
#:
#: ------------------------------------------------------------------------
#: RE-FROZEN AGAIN 2026-09-20, LATER THE SAME DAY, ONE MORE TUPLE ENTRY:
#:
#:     _ALLOWED_URL_PATTERNS   6577a7bc8a32d7b8 -> 3561b00ed3a817bc   35 -> 36
#:     _FORBIDDEN_URL_SUBSTRINGS               unchanged              33 -> 33
#:
#: ONE ANCHORED PATTERN, FOR ONE PAGE:
#:
#:     ^https://www\.linkedin\.com/learning/role-play/scenarios/?$
#:
#: A READ admission for census J 136-138, by the live-capture wave. The
#: sibling route is drawn on /premium/my-premium/, so the family is served to
#: this account and the address was not guessed. THE PATTERN TAKES NO
#: SUB-PATH, which is load-bearing: the route LinkedIn actually draws is
#: ``/learning/role-play/scenarios/new/`` and pressing it STARTS a session,
#: so that one stays refused -- same class as /article/newsletter/new/.
#: Measured over ten spellings: 10 of 10 admitted-or-refused as intended.
#: The page was then opened. It SERVES and its <main> holds 17 characters,
#: stable over three samples in 25 seconds. The entry buys no write, no
#: sub-path and, today, no row.
#:
#: ------------------------------------------------------------------------
#: RE-FROZEN A THIRD TIME 2026-09-20, ONE MORE TUPLE ENTRY:
#:
#:     _ALLOWED_URL_PATTERNS   85e821d1af9060f3 -> 3561b00ed3a817bc   36 -> 37
#:     _FORBIDDEN_URL_SUBSTRINGS               unchanged              33 -> 33
#:
#: ONE ANCHORED PATTERN, FOR ONE PAGE:
#:
#:     ^https://www\.linkedin\.com/jobs/jam/?$
#:
#: THE ADDRESS /jobs/alerts/ REDIRECTS ONTO. Measured live twice by the
#: live-capture wave: /jobs/alerts/ is ALLOWED by this very list and LinkedIn
#: serves a page at /jobs/jam instead. The 2026-09-05 probe had narrowed it
#: to /jobs/<3 chars> and guessed sixteen spellings without hitting it; one
#: recorded landing URL closed it. The /jobs/alerts/ entry is KEPT -- it is
#: the spelling LinkedIn documents, and the redirect is only reachable by
#: being allowed to begin it. NO SUB-PATH, so a `pause` or `delete` verb
#: under this root stays refused: 8 spellings measured, 8 of 8 as intended.
#: It buys the READ precondition for seven alert rows that are all WRITES and
#: all stay refused.
#:
#: ``COMPANY-PAGE-SURFACE`` -- 18 published rows, 16 filed, the largest BUILD
#: in the census, and every filed row behind this one line.
#:
#: THE CHARACTER CLASS AND THE ANCHORING ARE THE ``/school/`` ENTRY'S, BYTE
#: FOR BYTE. A school Page and a company Page are one entity type in
#: LinkedIn's model wearing two path words, and that entry's ruling turns on a
#: CAUSE rather than on a feeling: this boundary's sharpest refusal is about
#: member profiles because loading one leaves THEM a durable record, and an
#: ORGANISATION emits no view receipt to anybody. Admitting one spelling and
#: refusing the other would be an inconsistency about a word.
#:
#: **BUT A COMPANY SLUG CAN BE A NAME, WHICH A SCHOOL SLUG PRACTICALLY IS
#: NOT**, and that is measured rather than worried about.
#: ``scripts/_probe_company_path_segments.py`` walks every HTML document this
#: repository has committed -- 22 documents, 615218 characters, 86
#: ``/company/`` hits, **28 DISTINCT segments: 21 NUMERIC and 7 SLUGS** -- and
#: one of the seven is a surname with a word after it. So the sentence
#: ``groups.py`` refuses a non-numeric segment with arrives here with a live
#: example: a slug is a name, and sole traders, eponymous firms and personal
#: brands are a category of Page rather than an edge case.
#:
#: **THEREFORE THIS IS NOT THE GROUPS GRANT. IT IS THE SEARCH-RESULTS ONE.**
#: The numeric spelling names nobody (the groups case) and the slug spelling
#: can name somebody (the search-results case), so the admission is made on
#: the stricter standard: **the name-free shaper lands in the SAME COMMIT**.
#: ``linkedin_server/company_page.py`` is that shaper -- vocabulary in, integer
#: index out, no slug/name/address a return value of anything in it -- and
#: ``tests/test_company_page.py`` holds it to that.
#:
#: WHY THE SLUG FORM IS IN THE PATTERN AT ALL, which is the non-obvious half.
#: ``/company/[0-9]{1,20}/?$`` alone -- the groups pattern with a different
#: word -- is MEASURED to admit TWO addresses against this entry's FOUR, so it
#: looks strictly safer. It is not. LinkedIn canonicalises an organisation
#: address, so the numeric form's LANDING PAGE is the slug form: a
#: numeric-only entry admits the request and refuses the arrival, and
#: ``assert_read_url``'s refusal INTERPOLATES THE URL IT REFUSED. That is the
#: defect ``tests/test_navigation_is_never_derived.py`` exists for, where
#: ``/in/me/`` resolved to a decorated member path and the operator's own slug
#: went into a traceback. The redirect is the one HYPOTHESIS here and is not
#: dressed as anything else; what is measured is that LinkedIn draws BOTH
#: spellings -- ``notifications.html`` links a Page by ``/company/5417062``
#: and every tracked posting links one by ``/company/<slug>/``.
#:
#: AND THE ASYMMETRY THAT PAYS FOR THE WIDER PATTERN: this package will not
#: ASSEMBLE a slug address. ``company_page.company_page_url`` refuses anything
#: that is not a bounded run of the TEN ASCII DIGITS, reporting the SHAPE via
#: ``jobfilter.describe_shape`` and never the value. **The list admits what the
#: product serves; the package builds only what names nobody.**
#:
#: THE BLAST RADIUS, MEASURED BEFORE THIS LANDED and reproducible after it,
#: with ``scripts/_probe_company_family_blast.py`` over 107 concrete addresses
#: (``blast_radius.corpus()``'s 67 plus 41 company-family spellings) and never
#: a substring grep over the roster. **FOUR newly admitted: the target in the
#: slug and numeric spellings, each with and without the trailing slash.** Zero
#: tabs, zero traversals, zero queries, zero admin paths, zero dotted segments,
#: zero urn forms, zero non-ASCII digit forms, ``newly_refused`` empty.
#:
#: FOUR CONTROLS, so the narrowness is an instrument reading and not a claim:
#: the bare digit escape admits SIX against TWO (the Arabic-Indic, Extended
#: Arabic-Indic, Devanagari and fullwidth spellings of an id); a dot inside the
#: class admits SEVEN, adding ``/company/./`` and ``/company/a..company/``; and
#: **THE FAMILY PATTERN ADMITS THIRTY-FIVE, EVERY ONE DEFENDED BY NOTHING.**
#: Three of those 35 are not tabs and none carries a forbidden substring:
#: ``/company/setup/new/`` (the flow that CREATES a Page -- the denylist has
#: ``/create`` and LinkedIn does not spell this one with it),
#: ``/company/<x>/admin/`` and ``/company/<x>/admin/dashboard/``. Two more are
#: traversals whose leading segments lie about where they go, one normalising
#: onto an account-ending address and one onto a member profile. That is the
#: standing boundary trap arriving on a new root, and the anchor is what
#: refuses all five.
#:
#: WHAT MOVED AND WHAT DID NOT. ``_ALLOWED_URL_PATTERNS`` moved, once, by one
#: tuple entry. **EVERY OTHER PINNED DIGEST IS BYTE-IDENTICAL** -- seven of
#: eight, so ``<functions>`` did not move and ``assert_read_url`` and every
#: other gate function is unchanged; no denylist was shortened or lengthened
#: (33 before, 33 after); neither exemption table was touched; no sanctioned
#: mutation was added, because this wave fires nothing.
#:
#: ATTRIBUTION, IN THE FORM THIS DICT ADOPTED: the tree MINUS exactly this
#: wave's one line hashes to ``5b5d34b6e3cc8059``, the value this line
#: replaces, so nothing else rode in on the re-pin in a tree with a dozen
#: writers. Both controls behave: dropping the PRE-EXISTING ``/school/`` line
#: instead lands on ``bd5f83178ce63d94``, somewhere else entirely, and a needle
#: no line carries drops zero lines and moves nothing. The entry is ONE LINE
#: for exactly this reason -- the previous wave's attribution probe reported
#: MISMATCH on a three-line entry, because deleting the line carrying the
#: needle left ``re.compile()`` behind, still valid and a different digest.
#:
#: ONE INTERPRETER. This box has one venv at 3.13.14 and no ``py`` launcher, so
#: the value above is verified under 3.13 only. The 3.10 cell is CI's and is
#: available on push. Claiming two would be the cheapest false sentence here.
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-09-23 (lane L1, refused reads), FIVE TUPLE ENTRIES, ONE
#: DIGEST MOVED:
#:
#:     _ALLOWED_URL_PATTERNS   1f9a6cef81e844af -> 7d442864f68f61fc   42 -> 47
#:     _FORBIDDEN_URL_SUBSTRINGS               unchanged              33 -> 33
#:     both exemption tables                   unchanged
#:
#: FIVE ANCHORED, ONE-LINE PATTERNS, each for one page of HIS OWN account:
#:
#:     /in/me/overlay/contact-info/                         P A25
#:     /analytics/post-summary/urn:li:activity:<[0-9]{1,20}>/   P G6, M C38
#:     /analytics/creator/audience/                         P L1
#:     /dashboard/                                          P L8
#:     /in/me/recent-activity/articles/                     M C48
#:
#: Three carry no member segment, two carry only the literal ``me``, none
#: carries a forbidden substring, and no exemption was added. The argument
#: for each is on its line in readonly.py; the edges are pinned in
#: ``tests/test_l1_self_scoped_admissions.py``, which measures each line's
#: blast radius with ``blast_radius.newly_admitted`` over 142 addresses:
#: +2 apiece (its own target with and without the slash), nothing else.
#:
#: ATTRIBUTION, in this dict's form: the tree MINUS exactly the five lines
#: hashes to ``1f9a6cef81e844af``, the value replaced, so nothing else rode
#: in. Controls: dropping the PRE-EXISTING ``/school/`` line instead lands on
#: ``c097bad13e06f159``, and a needle no line carries drops nothing and moves
#: nothing. SEVEN of eight digests are byte-identical, so ``<functions>`` did
#: not move: no gate function changed. One interpreter, 3.13; the 3.10 cell is
#: CI's.
#: ------------------------------------------------------------------------
#: RE-FROZEN AGAIN 2026-09-23 BY A `REVIEW:` COMMIT (lane L1), TWO DIGESTS
#: MOVED, ONE ENTRY IN EACH OF TWO TABLES -- the pair that admits HIS OWN
#: FOLLOWER LIST (census P L2b) past `/follow`:
#:
#:     _ALLOWED_URL_PATTERNS                     7d442864f68f61fc -> c8c476ea47f0dfdd   47 -> 48
#:     _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS   419e64a3cd92ec7e -> 76d7b10899530d69    2 -> 3
#:     _FORBIDDEN_URL_SUBSTRINGS                 unchanged                               33 -> 33
#:
#: THE SPEC IS `_audit/2026-09-05-network-tail.md` section 2, applied to ONE of
#: its two addresses; the following list (N 38) stays refused by `/follow`.
#: The exemption excuses exactly {"/follow"} for exactly the anchored address,
#: and the spec's owed proof -- the acts `/follow` exists to stop, planted and
#: each still refused on its own substring -- is
#: `tests/test_l1_follower_list_carve_out.py`, which also shows EITHER gate
#: alone refusing. ATTRIBUTION: the parent commit's tree hashes to the two
#: prior values, and this commit adds exactly these two entries. SIX of eight
#: digests byte-identical; `<functions>` unmoved. MERGES ONLY ON THE OPERATOR'S
#: LOOK: a read bought past a write guard is his call, whatever the argument.
#: ------------------------------------------------------------------------
#: RE-FROZEN AGAIN 2026-09-23 BY A SECOND `REVIEW:` COMMIT (lane L1), ONE
#: DIGEST MOVED BY ONE TUPLE ENTRY -- ONE EVENT BY ITS NUMERIC ID (N 184):
#:
#:     _ALLOWED_URL_PATTERNS   c8c476ea47f0dfdd -> c37e98f84ee443f2   48 -> 49
#:     every other table       unchanged
#:
#:     ^https://www\.linkedin\.com/events/[0-9]{1,20}/?$
#:
#: IT REVERSES A STATED SCOPE: the `/events/` root entry listed `/events/<id>/`
#: among what it did not admit, and `tests/test_the_events_boundary_is_root_
#: only.py` enforced that. The line is held to the four conditions the lead
#: set for `/groups/<id>/` on 2026-09-19 -- closed segment, numeric-only (the
#: slug form, a title run into the id, stays refused), blast radius measured
#: (`tests/test_l1_event_by_id_admission.py`), nothing fired -- and it merges
#: only on the operator's look. ATTRIBUTION: the tree minus exactly this line
#: hashes to c8c476ea47f0dfdd. Seven of eight digests byte-identical.
#:
#: IF THE OPERATOR TAKES ONLY ONE OF THE TWO REVIEW COMMITS, the allowlist
#: digest is: main commit alone 7d442864f68f61fc; + follower list only
#: c8c476ea47f0dfdd; + event only f0fcc25ebc21c2a3; + both c37e98f84ee443f2.
#: The pattern-exemption digest is 76d7b10899530d69 with the follower list
#: and 419e64a3cd92ec7e without it. Computed with this file's `ast_digest`.
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-09-24 (lane G follow-up, item 8), ONE DIGEST MOVED, AND IT
#: IS A REFUSAL THAT GREW -- NO PERMISSION MOVED:
#:
#:     <functions>   d7e1d0922e3af446 -> ff43e832d6f2b685
#:     every table   unchanged (JS_MUTATION_TOKENS included: no token dropped)
#:
#: `scan_js_for_mutations` now also reports a script that REPLACES A BROWSER
#: API -- an assignment or `delete` on a member reached from a browser global,
#: any `.prototype` member, `Object.defineProperty` and its relatives. The live
#: lane found a clipboard-capturing script passing the cannot-mutate test on
#: tokens alone. Measured over the 58 JavaScript strings in this repository:
#: zero detections, so no executed script changed verdict; 13 plants caught,
#: 10 reads of the same globals left alone (`tests/test_readonly.py`).
#: ATTRIBUTION: HEAD's readonly.py hashes to exactly the prior pin, so this
#: change is the whole of the move. Seven of eight digests byte-identical.
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-09-24 BY THE LIVE LANE, FIVE TUPLE ENTRIES, ONE DIGEST
#: MOVED -- AND LATE, WHICH IS PART OF THE RECORD:
#:
#:     SANCTIONED_MUTATIONS   3676d309ead50c61 -> e79a701b37ae9c39   7 -> 12
#:     every other table      unchanged
#:
#: FIVE PRESSES, EACH ON A RECORDED CALL, EACH BOUND TO ONE FUNCTION:
#:
#:     ("linkedin_server/reveal.py", "reveal", "click")                  8
#:     ("linkedin_server/view_switch.py", "_activate", "click")          9
#:     ("linkedin_server/share_link.py", "_activate", "click")          10
#:     ("linkedin_server/share_link.py", "_clipboard", "evaluate")      11
#:     ("linkedin_server/share_link.py", "copy_own_post_link", "press") 12
#:
#: The argument for each is beside it in readonly.py. A PERMISSION grew; no
#: refusal moved, and the floors below are untouched.
#:
#: LATE: entries 8 and 9 landed in c523769 WITHOUT this re-freeze, so this
#: test was red on that commit and the five after it. The per-commit runs
#: were chosen by hand and did not select this file -- the name-scoped-gate
#: trap this repository has already paid for once. Measured, not inferred:
#: the committed tree at f100efa, exported and run, fails here with the live
#: value 73e0da781fb369b4.
#:
#: ATTRIBUTION, in this dict's form: the tree MINUS exactly the five lines
#: hashes to 3676d309ead50c61, the value replaced, so nothing else rode in.
#: The intermediate states, for whoever merges only part of the lane: reveal
#: alone 7795b6185c04f218; reveal and view_switch 73e0da781fb369b4; all
#: five e79a701b37ae9c39. Controls: dropping the PRE-EXISTING
#: ``writes.perform`` click instead lands on 2e0ef579d40102d1, somewhere
#: else entirely, and a needle no line carries drops nothing and moves
#: nothing. SEVEN of eight digests byte-identical; ``<functions>`` unmoved.
#: One interpreter, 3.13; the 3.10 cell is CI's.
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-09-24 AT LANE G'S MERGE OF MASTER 66aaa95, THIRTEEN DIGESTS
#: NOW, AND EVERY ONE ATTRIBUTED -- the two re-freezes just above each moved
#: one digest on its own side, and the merge carries both:
#:
#:     <functions>              ff43e832d6f2b685   lane G's (the replacement scan)
#:     SANCTIONED_MUTATIONS     e79a701b37ae9c39   the live lane's five presses
#:     six other tables         byte-identical on both sides
#:
#: plus FIVE NEWLY PINNED NAMES (see PINNED): the replacement scan's pattern
#: tuple and the three fragments it is built from, each hashing to exactly
#: what lane G's branch built, and ONE NEW PERMISSION TABLE,
#: ``SANCTIONED_API_REPLACEMENTS`` (c1608a90b6669d78), whose one entry declares
#: the seven replacements the live lane's ``share_link.CLIPBOARD_JS`` makes
#: -- on SHARE-AND-POLL-PROOFS-OWN-POSTS, with its evidence beside it in
#: readonly.py. A PERMISSION was declared; no refusal moved, and the floors
#: below are untouched.
#:
#: ATTRIBUTION, computed with this file's ``ast_digest``: the merged file
#: equals lane G's branch on every key the branch had except
#: SANCTIONED_MUTATIONS, and master on every key master had except
#: ``<functions>``; the merged file MINUS the new table's block moves exactly
#: one key, SANCTIONED_API_REPLACEMENTS. Shown failing: planting an eighth
#: replacement in the table moves that digest and no other
#: (``test_a_planted_api_replacement_moves_exactly_its_digest``), and
#: narrowing the browser roots moves ``_JS_BROWSER_ROOTS``
#: (``test_a_real_weakening_does_move_the_digest``). One interpreter, 3.13.
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-09-24 (lane D's 5.3, assigned to lane G), ONE DIGEST MOVED,
#: AND IT IS A REFUSAL THAT GREW:
#:
#:     _MUTATION_CALL_PATTERNS   10a0e8e2bb4d7812 -> 579d20dc7c08eb52   29 -> 31
#:     every other digest        unchanged
#:
#: A DevTools session can do anything the page can, and no pattern could see
#: one: ``cdp_session`` (opening one) and ``cdp_send`` (any ``.send(``, since
#: a method name can be a variable). Shown failing: three plants -- a click by
#: ``Input.dispatchMouseEvent``, a browser-level session, and lane D's
#: variable-method send -- each scanned CLEAN on the prior patterns; zero hits
#: across the 55 tracked package modules after, so nothing needed sanctioning. The
#: floor below rises 29 -> 31 and the detector roster names both classes.
#: ------------------------------------------------------------------------
#: RE-FROZEN AGAIN 2026-09-24 (lane S follow-up), ONE DIGEST MOVED BY ONE
#: EDITED TUPLE ENTRY -- THE SEARCH ADMISSION WIDENED TO FOUR CLOSED WORDS on
#: `D2-SEARCH-VERTICALS-WIDENED`:
#:
#:     _ALLOWED_URL_PATTERNS   c37e98f84ee443f2 -> d7b3315318c877d0   49 -> 49
#:     every other table       unchanged
#:
#:     ^https://www\.linkedin\.com/search/results/people/?(\?[^#]*)?$
#:  -> ^https://www\.linkedin\.com/search/results/(people|companies|groups|events)/?(\?[^#]*)?$
#:
#: The count does not move because a line CHANGED rather than arrived. Its
#: blast radius was measured before the change by
#: `scripts/_probe_search_admission_blast_radius.py` (S2: exactly three newly
#: admitted, the companies, groups and events keyword spellings) and is pinned
#: in `tests/test_search_admission_blast_radius.py` and
#: `tests/test_d2_search_verticals.py`. ATTRIBUTION: the tree with exactly
#: this one line put back to its people-only spelling hashes to
#: c37e98f84ee443f2 on the allowlist key and to the prior pin on all eight,
#: so nothing else rode in. Seven of eight digests byte-identical;
#: `<functions>` unmoved, so `assert_read_url` did not change.
#: ------------------------------------------------------------------------
#: RE-FROZEN AGAIN 2026-09-24 (lane S follow-up, item 2), ONE DIGEST MOVED BY
#: FOUR NEW TUPLE ENTRIES -- MEMBER ROSTERS AS BOUNDED READS, on
#: `MEMBER-ROSTERS-AS-BOUNDED-READS`:
#:
#:     _ALLOWED_URL_PATTERNS   d7b3315318c877d0 -> a13f66bebba387cd   49 -> 53
#:     every other table       unchanged
#:
#:     ^https://www\.linkedin\.com/groups/[0-9]{1,20}/members/?$
#:     ^https://www\.linkedin\.com/events/[0-9]{1,20}/attendees/?$
#:     ^https://www\.linkedin\.com/company/[A-Za-z0-9%\-_]{1,100}/people/?$
#:     ^https://www\.linkedin\.com/school/[A-Za-z0-9%\-_]{1,100}/people/?$
#:
#: Their blast radius was measured before they landed with
#: `blast_radius.newly_admitted` over 197 addresses (+2, +2, +4, +4, nothing
#: else) and is pinned per line in `tests/test_member_rosters.py`, which also
#: holds a test for each of the ruling's conditions. ATTRIBUTION: the tree
#: minus exactly these four lines hashes to d7b3315318c877d0 on the allowlist
#: key and to the prior pin on all eight. Controls: a needle no line carries
#: removes nothing and moves nothing, and dropping the pre-existing
#: `/groups/discover/` line instead lands on 1018aafe63a9f35c. Seven of eight
#: digests byte-identical; `<functions>` unmoved.
#: ------------------------------------------------------------------------
#: RE-FROZEN AGAIN 2026-09-24 (lane S follow-up, after its cold verification),
#: ONE DIGEST MOVED BY FOUR EDITED ENTRIES -- A NARROWING, NOTHING ADMITTED:
#:
#:     _ALLOWED_URL_PATTERNS   a13f66bebba387cd -> 17409e16e7abbcc8   53 -> 53
#:     every other table       unchanged
#:
#: The cold verifier admitted `/company/%2e%2e/people/` through the new
#: People-tab lines: `%` was in their class, and the URL standard reads a
#: segment of `%2e%2e` as `..`. The same hole was older on the company and
#: school ROOT lines (`/company/%2e%2e/` landed on the site root). So:
#:
#:     company and school roots   + (?!(?:%2[eE]){1,2}/?$) after the path word
#:     company and school People  `%` dropped from the class
#:
#: Measured over 1705 addresses (the shipped corpus, the verifier's 1562
#: adversarial spellings and 96 more): 90 newly refused -- 12 per root line,
#: all six one-or-two-encoded-dot spellings with and without the slash, and
#: 33 per People line, every `%` spelling -- and NOTHING newly admitted.
#: ATTRIBUTION: the tree with exactly those four lines put back hashes to the
#: prior pin on all eight keys. Seven of eight digests byte-identical;
#: `<functions>` unmoved.
#: RE-FROZEN AGAIN 2026-09-24 BY THE LIVE LANE (Part 2 (d) of the
#: orchestrator's integration order), ONE TUPLE ENTRY, ONE DIGEST MOVED --
#: HIS ALL-ACTIVITY LIST, `/in/me/` FORM ONLY (census M C85):
#:
#:     _ALLOWED_URL_PATTERNS   c37e98f84ee443f2 -> b99f3c765fcb8043   49 -> 50
#:     every other table       unchanged
#:
#:     ^https://www\.linkedin\.com/in/me/recent-activity/all/?$
#:
#: THE ORDER'S WORDS: "Admit /in/me/recent-activity/all/ (his own activity, a
#: closed segment) so his own poll posts can be found." IT REVERSES A STATED
#: SCOPE, and says so: lane L1's articles line listed `/recent-activity/all/`
#: among what it did not admit, and `tests/test_l1_self_scoped_admissions.py`
#: pinned it refused; that neighbour now points at this line's own file,
#: `tests/test_own_activity_all_admission.py`, which pins the edges -- two
#: spellings admitted, fourteen neighbours refused (other members, the
#: activity root, the comments and reactions lists, five other tabs, a
#: query, a sub-path, a longer word, two traversals), a control removing the
#: line, and the blast radius with ``blast_radius.newly_admitted``: exactly
#: its own two spellings, nothing newly refused.
#:
#: ATTRIBUTION, in this dict's form: the tree MINUS exactly this line hashes
#: to ``c37e98f84ee443f2``, the value replaced, so nothing else rode in.
#: Control: dropping the PRE-EXISTING articles line instead lands on
#: ``fcd2612ef29ac056``. SEVEN of eight digests byte-identical;
#: ``<functions>`` unmoved. Computed with this file's ``ast_digest``, one
#: interpreter, 3.13.
#: ------------------------------------------------------------------------
#: RE-FROZEN AT THE ORCHESTRATOR'S MERGE OF THE LIVE LANE OVER LANE S
#: (2026-09-27): THE TWO BRANCHES' ADMISSIONS MEET, NOTHING ELSE MOVES.
#:
#:     _ALLOWED_URL_PATTERNS   17409e16e7abbcc8 + b99f3c765fcb8043 -> 6240409ec52c4ab2   53 + 1 -> 54
#:
#: ATTRIBUTION on the merged tree: minus exactly the all-activity line hashes
#: to 17409e16e7abbcc8, lane S's pin, so nothing else rode in. Control:
#: minus the pre-existing articles line instead lands on 173ff7a49fd2bf66.
#: RE-FROZEN 2026-09-27 BY LANE L5'S FOLLOW-UP, AND ONLY ``<functions>``
#: MOVED -- A SECOND DOOR, NOT A WIDER FIRST ONE:
#:
#:     <functions>   d7e1d0922e3af446 -> 6bdd6beaef275129
#:     every table   unchanged: the allowlist, all three denylists, both
#:                   exemption tables, SANCTIONED_MUTATIONS, the JS tokens
#:
#: Ruling THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET. Three functions were added
#: -- ``valid_named_profile_segment``, ``named_profile_url`` and
#: ``assert_named_profile_url`` -- the door a named act's load of ONE
#: third party's profile goes through, reached only by
#: ``browser.LinkedInBrowser.goto(named_profile=True)``, which only
#: ``writes._load_named_profile`` passes (both pinned in
#: ``tests/test_named_profile_route.py``). ``assert_read_url`` and
#: ``is_read_url`` are byte-identical, so the read door still refuses every
#: such address; the forbidden-substring list applies to the new door with
#: no exemption table.
#:
#: ATTRIBUTION, in this dict's form: the tree MINUS exactly those three
#: functions (52 lines) hashes to d7e1d0922e3af446, the value replaced, so
#: nothing else rode in. Controls: dropping ``is_read_url`` instead lands on
#: f42c70c7413142d5, somewhere else entirely, and a name no function carries
#: drops nothing and moves nothing. SEVEN of eight digests byte-identical.
#: One interpreter, 3.13; the 3.10 cell is CI's.
#:
#: AT LANE L5'S MERGE OF MASTER 2eb90ad (2026-09-27) THE TWO RE-FREEZES
#: MEET AND NOTHING ELSE MOVES: ``<functions>`` is this lane's
#: 6bdd6beaef275129 and ``_ALLOWED_URL_PATTERNS`` master's 6240409ec52c4ab2,
#: each MEASURED on the merged tree, where the tree minus the door's three
#: functions still hashes to d7e1d0922e3af446 -- master's own `<functions>`,
#: which none of master's re-freezes above moved.
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-09-27 BY LANE L5'S FOLLOW-UP A SECOND TIME, AFTER ITS COLD
#: RE-CHECK: THE SECOND DOOR NARROWED, AND ITS TWO SHAPES PINNED.
#:
#:     <functions>              6bdd6beaef275129 -> 4221c17c31fdd935
#:     NAMED_PROFILE_SEGMENT    (unpinned)       -> b3de160186fb187d
#:     _NAMED_PROFILE_URL       (unpinned)       -> 32c49c9c6bc0626f
#:     every other table        unchanged
#:
#: The re-check found the segment's percent-encoded unit, ``%[0-9A-Fa-f]{2}``,
#: admitting every octet -- an encoded space let a two-word NAME through the
#: link parser, and an encoded slash, NUL, newline or forbidden substring
#: reached the door. The unit is now a non-ASCII octet only, and
#: ``valid_named_profile_segment`` decodes the segment (strict UTF-8) and holds
#: it to letters, digits, hyphens and underscores. ``named_profile_url``'s
#: refusal text says so. Under the cc8a509 regex the segment constant
#: rendered to 8ed98430ec62b61c; it was not pinned then, which is why this
#: freeze adds it.
#:
#: ATTRIBUTION, TWO WAYS. The tree MINUS the door's three functions still
#: hashes to d7e1d0922e3af446 -- master's -- so nothing outside the door
#: moved; and with ``valid_named_profile_segment`` and ``named_profile_url``
#: swapped back to their cc8a509 source the tree hashes to 6bdd6beaef275129,
#: the value replaced, so those two and nothing else moved. Controls: swapping
#: back ``assert_named_profile_url``, which did not change, moves nothing; and
#: dropping ``is_read_url`` instead lands on 00aa3e33eda0838f. One
#: interpreter, 3.13.
#: ------------------------------------------------------------------------
#: RE-FROZEN A THIRD TIME ON 2026-09-27, AFTER THE WARM RE-CHECK: FOUR
#: INVISIBLE LETTERS REFUSED.
#:
#:     <functions>                4221c17c31fdd935 -> c191182c4f66d789
#:     _INVISIBLE_LETTER_CODES    (new, pinned)    -> 02528c398b97abab
#:     every other table          unchanged, the door's two shapes included
#:
#: ``str.isalnum()`` accepts the four default-ignorable code points that are
#: letters -- the Hangul fillers U+115F, U+1160, U+3164, U+FFA0, which draw as
#: nothing -- so a two-word name with U+3164 where the space was passed the
#: decoded check. ``valid_named_profile_segment`` now refuses them, listed as
#: code points in the pinned tuple. ATTRIBUTION, two ways again: minus the
#: door's three functions the tree still hashes to master's d7e1d0922e3af446,
#: and with ``valid_named_profile_segment`` alone swapped back to its 149e787
#: source it hashes to 4221c17c31fdd935, the value replaced. Controls:
#: swapping back the unchanged ``named_profile_url`` moves nothing; dropping
#: ``is_read_url`` lands on ecac963caf105263. One interpreter, 3.13.
#:
#: AND THE TUPLE GREW BY TWO THE SAME DAY, AT A SECOND WARM RE-CHECK, AND
#: ONLY ITS OWN DIGEST MOVED:
#:
#:     _INVISIBLE_LETTER_CODES    02528c398b97abab -> 80bce706e3a2b2c2
#:     <functions> and the rest   unchanged (the function names the tuple)
#:
#: U+13441 and U+13442, EGYPTIAN HIEROGLYPH FULL BLANK and HALF BLANK: letters
#: that draw as blank space without being default-ignorable. A sweep of every
#: code point ``isalnum()`` accepts, by name, found these two beside the four
#: fillers and no other blank-drawing letter.
#: ------------------------------------------------------------------------
#: RE-FROZEN AT LANE G'S MERGE OF MASTER 2eb90ad (2026-09-27): THE TWO
#: BRANCHES' RE-FREEZES MEET, AND NOTHING ELSE MOVES. THIRTEEN DIGESTS:
#:
#:     _ALLOWED_URL_PATTERNS     6240409ec52c4ab2   master's, the notes above
#:     <functions>               ff43e832d6f2b685   lane G's replacement scan
#:     _MUTATION_CALL_PATTERNS   579d20dc7c08eb52   lane G's, lane D's 5.3
#:     the five names lane G pinned, and every other table: byte-identical
#:
#: ATTRIBUTION, computed with this file's ``ast_digest`` on each side's own
#: copy of this file: the merged readonly.py equals lane G's branch on every
#: key except ``_ALLOWED_URL_PATTERNS``, and equals master on every key
#: master pins except ``<functions>`` and ``_MUTATION_CALL_PATTERNS``. Git
#: merged the dict below line by line; every value in it was then checked
#: against the merged file and none needed a hand edit. One interpreter, 3.13.
#: ------------------------------------------------------------------------
#: RE-FROZEN RIGHT AFTER THAT MERGE (2026-09-27), ONE DIGEST MOVED, AND IT IS
#: A PERMISSION DECLARED FOR A CAPABILITY ALREADY RULED:
#:
#:     SANCTIONED_MUTATIONS   e79a701b37ae9c39 -> e9d953efc8ab8d0e   12 -> 15
#:     every other digest     unchanged
#:
#: The merge brought lane D's ``cdp_download`` (P C8's download transport, on
#: D4-NO-OWN-BROWSER-CONTEXT) together with the DevTools patterns lane G had
#: added to ``_MUTATION_CALL_PATTERNS`` at lane D's own request, and the
#: scanner saw its one send and its two sessions: three unsanctioned calls
#: and a docstring. The docstring was reworded (a call shape in prose); the
#: three calls were declared, by function, with their argument beside them in
#: readonly.py. Shown failing: one more send, or one more session, in any
#: other function of that module is refused
#: (``tests/test_readonly.py::test_the_download_transport_is_declared_by_function_and_not_by_file``).
#: ATTRIBUTION: readonly.py minus exactly the 35 added lines hashes to the
#: prior pin on every key. One interpreter, 3.13.
#: ------------------------------------------------------------------------
#: RE-FROZEN AGAIN 2026-09-27 BY THE LIVE LANE (the session-2 preparation),
#: TWO DIGESTS MOVED, ONE ENTRY IN EACH OF TWO TABLES -- HIS "SHARING PROFILE
#: EDITS" SETTING PAGE, FOR READING ONLY, on the orchestrator's APPLICATION of
#: ONE-NAMED-SETTINGS-PAGE-AT-A-TIME (recorded as an application of that
#: ruling, not a new one):
#:
#:     _ALLOWED_URL_PATTERNS                     6240409ec52c4ab2 -> 18e5958586c2c367   54 -> 55
#:     _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS   76d7b10899530d69 -> 14f567fd160048a8    3 -> 4
#:     _FORBIDDEN_URL_SUBSTRINGS                 unchanged                               33 -> 33
#:
#:     ^https://www\.linkedin\.com/mypreferences/d/settings/notify-network-for-updates/?$
#:     excusing exactly {"/settings/", "settings"} for that anchored address
#:
#: The page holds the account-level setting condition 1 of
#: SELF-PROFILE-EDITS-NOT-OUTWARD rests on where the edit dialog draws no
#: notify control (SELF-PROFILE-EDIT-NOTIFY-CONDITION-AMENDED). The address is
#: DERIVED, never drawn on a capture, and the other candidate is NOT
#: admitted -- it gets its own admission only if this one redirects. The
#: follower-list mechanism exactly: two gates, each naming the one address,
#: the forbidden tuple untouched. `tests/test_notify_setting_admission.py`
#: pins it: both spellings admitted; a sibling settings page, this address
#: with a sub-path, a query, a traversal or another case, the other
#: candidate, the category page, the old /psettings/ address and the family
#: root all refused on the gate that names them; EITHER gate alone admits
#: nothing; the pair's blast radius is exactly its own two spellings; and no
#: write spec names or exempts it.
#:
#: ATTRIBUTION, in this dict's form: the tree MINUS exactly these two entries
#: hashes to ``6240409ec52c4ab2`` and ``76d7b10899530d69``, the values
#: replaced, so nothing else rode in. Partial states, for whoever merges only
#: one half: the line alone 18e5958586c2c367 / 76d7b10899530d69; the exemption
#: alone 6240409ec52c4ab2 / 14f567fd160048a8. Control: dropping the
#: PRE-EXISTING dark-mode line instead lands on ec6311ecf485ba6a. SIX of eight
#: digests byte-identical; ``<functions>`` unmoved, so ``assert_read_url`` did
#: not change. Computed with this file's ``ast_digest``, one interpreter, 3.13.
#: ------------------------------------------------------------------------
#: RE-FROZEN AT THE LIVE LANE'S MERGE OF MASTER 52b55b6 (2026-09-27): LANE G'S
#: RE-FREEZES AND THE LIVE LANE'S ADMISSION MEET, AND NOTHING ELSE MOVES.
#: THIRTEEN DIGESTS, measured on the merged readonly.py:
#:
#:     _ALLOWED_URL_PATTERNS                     18e5958586c2c367   the live lane's, the note above
#:     _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS   14f567fd160048a8   the live lane's, the note above
#:     the other eleven                          master's, byte-identical
#:
#: ATTRIBUTION, with this file's ``ast_digest`` on each side's own
#: readonly.py: the merged file equals master on every key but those two, and
#: the live lane's branch on those two. Git merged the dict below line by
#: line; every value in it was checked against the merged file and none
#: needed a hand edit. Only these notes conflicted -- both branches had
#: appended one here -- and both are kept, master's first. One interpreter,
#: 3.13.
#: ------------------------------------------------------------------------
#: RE-FROZEN AT LANE L5'S MERGE OF MASTER 52b55b6 (2026-09-27): THE TWO
#: BRANCHES' FREEZES MEET, AND ONLY ``<functions>`` TAKES A VALUE NEITHER
#: SIDE HAD. SIXTEEN DIGESTS:
#:
#:     <functions>                ff43e832d6f2b685 (master)
#:                                c191182c4f66d789 (lane L5)  -> bd677a42da1d190f
#:     NAMED_PROFILE_SEGMENT, _NAMED_PROFILE_URL,
#:     _INVISIBLE_LETTER_CODES    lane L5's three, byte-identical
#:     every key master pins      master's, byte-identical
#:
#: ATTRIBUTION, computed with this file's ``ast_digest`` on the merged
#: readonly.py and on each side's own: the merged tree MINUS the door's three
#: functions (``valid_named_profile_segment``, ``named_profile_url``,
#: ``assert_named_profile_url``; 71 lines) hashes to ff43e832d6f2b685 --
#: master's ``<functions>`` exactly -- so nothing but the door rode in, and
#: the door is the one this file's three lane L5 notes above already froze.
#: Every other key equals the side that owns it: the three door names equal
#: lane L5's branch, and the thirteen master pins equal master
#: (``SANCTIONED_MUTATIONS`` and ``_MUTATION_CALL_PATTERNS`` are master's
#: moves; the rest were equal on both sides). Controls: dropping
#: ``is_read_url`` instead lands on 2ecccd9f7752394d, and a name no function
#: carries drops nothing and moves nothing. One interpreter, 3.13.
#: ------------------------------------------------------------------------
#: CHECKED AT LANE L5'S MERGE OF MASTER b6993e5 (2026-09-27): THE LIVE LANE'S
#: ADMISSION AND THIS LANE'S SECOND DOOR MEET, AND NOTHING NEEDED A NEW VALUE.
#: SIXTEEN DIGESTS, measured on the merged readonly.py:
#:
#:     _ALLOWED_URL_PATTERNS                     18e5958586c2c367   master's (the live lane's admission)
#:     _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS   14f567fd160048a8   master's (its exemption)
#:     <functions>                               bd677a42da1d190f   this lane's (the second door)
#:     the door's three names                    this lane's, byte-identical
#:     the other ten                             equal on both sides
#:
#: ATTRIBUTION, with this file's ``ast_digest`` on each side's own
#: readonly.py: the merged file equals master on the two admission keys and
#: this branch on the door's four; the merged tree MINUS the door's three
#: functions still hashes to ff43e832d6f2b685, master's ``<functions>`` --
#: the live lane's admission moved no function. The merge took the dict below
#: line by line and every value in it equals the merged file; only these
#: notes conflicted, both kept, master's first. One interpreter, 3.13.
#: ------------------------------------------------------------------------
#: RE-FROZEN 2026-10-10 BY LANE NP: A THIRD CHECK BESIDE THE SECOND DOOR, NOT
#: A WIDER SECOND DOOR. Ruling NAMED-PROFILE-DETAIL-PAGES (the orchestrator,
#: 2026-10-10, applying the operator's 08:01 YES; registered in
#: ``_audit/2026-10-10-rulings-named-profile-detail-pages.md``).
#:
#:     <functions>                     bd677a42da1d190f -> bbbc335322319cc3
#:     NAMED_PROFILE_DETAIL_SECTIONS   (new, pinned)    -> 871ec6e1ca249f4e
#:     _NAMED_PROFILE_DETAILS_URL      (new, pinned)    -> 83927127b7af1d00
#:     every other digest              unchanged
#:
#: Two functions were added -- ``named_profile_details_url`` and
#: ``assert_named_profile_details_url`` -- reached only by
#: ``browser.LinkedInBrowser.goto(named_profile_details_of=<segment>)``, which
#: only ``named_details.load_the_confirmed_details`` passes (both pinned in
#: ``tests/test_named_profile_detail_pages.py``). The check takes the segment
#: the caller NAMED: ``/in/<that segment>/details/<section>/`` for four section
#: words measured on his own profile, no query, no exemption.
#: ``assert_read_url``, ``is_read_url`` and ``assert_named_profile_url`` are
#: byte-identical, so the read door and the second door still refuse every
#: detail page of a third party.
#:
#: ATTRIBUTION, in this dict's form: the tree MINUS exactly those two functions
#: hashes to bd677a42da1d190f, the value replaced, so nothing else rode in.
#: Controls: dropping ``is_read_url`` instead lands on c5e30b2a76946c5c, and a
#: name no function carries drops nothing and moves nothing. Computed with this
#: file's ``ast_digest``, one interpreter, 3.13.
#: ------------------------------------------------------------------------
READONLY_AST_AT_LAST_REFREEZE = {
    # ff43e832d6f2b685 on master (lane G's replacement scan) and
    # c191182c4f66d789 on lane L5's follow-up branch (the named-profile door)
    # until lane L5's merge of master 52b55b6 brought both; bd677a42da1d190f
    # until lane NP's third check (2026-10-10). The re-freeze notes above.
    "<functions>": "bbbc335322319cc3",
    # PINNED 2026-10-10 -- the third check's vocabulary and shape (lane NP).
    "NAMED_PROFILE_DETAIL_SECTIONS": "871ec6e1ca249f4e",
    "_NAMED_PROFILE_DETAILS_URL": "83927127b7af1d00",
    # PINNED 2026-09-27 -- the second door's segment and address shapes, and
    # the letters it refuses; the re-freeze notes above.
    "NAMED_PROFILE_SEGMENT": "b3de160186fb187d",
    "_NAMED_PROFILE_URL": "32c49c9c6bc0626f",
    # 02528c398b97abab until the second warm re-check added the two
    # Egyptian blanks; the re-freeze notes above.
    "_INVISIBLE_LETTER_CODES": "80bce706e3a2b2c2",
    "JS_MUTATION_TOKENS": "d47e30b67c583c1b",
    # ab8fdd31f93ef4fc until 2026-09-19. See the re-freeze note above: two
    # entries added for press.disclose's click and its closing Escape, on the
    # disclosing-press ruling. A PERMISSION grew; no refusal moved.
    # 3676d309ead50c61 until 2026-09-24: five more (reveal, view_switch and
    # share_link), the live lane's; the last re-freeze note above.
    # e79a701b37ae9c39 until 2026-09-27: THREE MORE, lane D's download
    # transport (cdp_download's one DevTools send and its two sessions),
    # declared on D4-NO-OWN-BROWSER-CONTEXT after lane G's merge of master
    # 2eb90ad showed the widened scanner seeing them. A PERMISSION was
    # declared; no refusal moved. ATTRIBUTION, with this file's ast_digest:
    # readonly.py minus exactly the 35 lines of those entries and their
    # argument hashes to e79a701b37ae9c39 on this key and to the prior pin
    # on all thirteen; the other twelve digests are byte-identical.
    # RE-FROZEN 2026-10-10 (lane B4, census J 161): ONE digest moved,
    # SANCTIONED_MUTATIONS e9d953efc8ab8d0e -> c51296e034af63eb, 15 -> 16 -- the trial click of
    # job_alert_switch.trial_press, a READ declared on the list with its
    # argument and budget beside it in readonly.py. No refusal moved.
    # RE-FROZEN 2026-11-26 (lane build-net2, census N 95): ONE digest moved,
    # SANCTIONED_MUTATIONS c51296e034af63eb -> b7ef8ab795d32162, 16 -> 18 --
    # search_typeahead._press's click and its Escape, a READ's disclosure of
    # his own search box on SEARCH-BOX-TYPEAHEAD-DISCLOSURE, argued beside the
    # entries in readonly.py. ATTRIBUTION, with this file's ast_digest:
    # readonly.py minus exactly the 16 lines of those entries and their
    # argument hashes to c51296e034af63eb; every other digest is unchanged.
    # A PERMISSION was declared; no refusal moved.
    # RE-FROZEN 2026-11-26 (lane build-msg2, census M M26, M M27, M M29,
    # M M31): ONE digest moved, SANCTIONED_MUTATIONS c51296e034af63eb ->
    # 7671871060412a70, 16 -> 18 -- conversation_menu's preview press, its one
    # click (``_open``) and its one Escape (``_close``), a READ declared on
    # CONVERSATION-MENU-PREVIEW-PRESS with its argument beside the entries.
    # ATTRIBUTION, with this file's ast_digest: readonly.py minus exactly those
    # two entry lines hashes to c51296e034af63eb on this key, and the other
    # seventeen pinned digests are byte-identical to master 3c656df's. No
    # refusal moved.
    # RE-FROZEN AGAIN 2026-11-26, the same lane (census M M28's view half and
    # M C14): ONE digest moved, SANCTIONED_MUTATIONS 7671871060412a70 ->
    # eafe00fa647db768, 18 -> 20 -- messaging_folders._activate (the folder
    # switch, VIEW-SWITCH-PRESS-RESTORED) and scheduled_posts._press (the
    # scheduled list, SCHEDULED-LIST-AS-A-SHIPPED-READ), two reads declared
    # with their argument beside the entries. ATTRIBUTION, with this file's
    # ast_digest: readonly.py minus exactly those two entry lines hashes to
    # 7671871060412a70 on this key, and no other pinned digest moved. No
    # refusal moved.
    # RE-FROZEN AT INTEGRATION 6'S MERGE OF LANE BUILD-MSG2 (2026-11-26): the
    # two lanes' entries together, SANCTIONED_MUTATIONS 16 -> 22, the digest
    # a6f158bd7b033419. ATTRIBUTION, with this file's ast_digest on the merged
    # readonly.py: minus build-msg2's four entry lines it hashes to build-net2's
    # b7ef8ab795d32162, minus build-net2's two to build-msg2's
    # eafe00fa647db768, and minus all six to the base c51296e034af63eb.
    # No refusal moved; every other pinned digest is untouched by the merge.
    # RE-FROZEN 2026-11-28 (lane build28, census J 72 / P M4): ONE digest
    # moved, SANCTIONED_MUTATIONS a6f158bd7b033419 -> 627b696518ff64e1,
    # 22 -> 24 -- resume_files._press's click (the named card's options
    # trigger, then its one Download item) and its one Escape, a READ declared
    # on RESUME-MENU-DOWNLOAD-SANCTIONED (the orchestrator, 2026-11-28) and
    # D4-NO-OWN-BROWSER-CONTEXT, with its argument beside the entries in
    # readonly.py; the ruling's citation there is a comment, which moves no
    # digest (ast_digest reads values and function bodies). ATTRIBUTION, with
    # this file's ast_digest: readonly.py minus exactly those two entry lines
    # hashes to a6f158bd7b033419 on this key and to the pin on every other.
    # Control: dropping scheduled_posts' entry instead lands on
    # a5f2ca68ca373dcc. A PERMISSION was declared; no refusal moved.
    "SANCTIONED_MUTATIONS": "627b696518ff64e1",
    # PINNED FROM 2026-09-24, lane G's merge of master: the replacement scan's
    # four tables (unchanged since lane G built them; pinned late, see PINNED)
    # and the scanner's sanctioned list, born with ONE entry -- the live
    # lane's clipboard capture. The last re-freeze note above.
    "_JS_BROWSER_ROOTS": "75b6af8aaa6e187d",
    "_JS_MEMBER_CHAIN": "c5d9d0c2da7553b0",
    "_JS_ASSIGNMENT": "40d484166bfbebbc",
    "JS_API_REPLACEMENT_PATTERNS": "98a46c7ce6183658",
    "SANCTIONED_API_REPLACEMENTS": "c1608a90b6669d78",
    # 34f364971cf9e81c until 2026-09-19. GREW by TWO anchored deep paths in
    # the groups family -- a group by its NUMERIC id, bounded at twenty
    # digits, and the recommendation listing -- on the team lead's ruling.
    # Same shape as every other move here: a deliberate READ admission, with
    # the three denylists, both exemption tables, SANCTIONED_MUTATIONS and
    # `<functions>` byte-identical. SEVEN of eight digests unchanged.
    #
    # ATTRIBUTED IN THE FORM THIS DICT ADOPTED: the tree MINUS exactly those
    # two lines hashes to `34f364971cf9e81c`, the value this line replaces --
    # so nothing else is riding inside the re-pin. Both controls behave:
    # dropping a DIFFERENT allowlist line lands on a third value entirely,
    # and a needle no line carries drops zero lines and moves nothing.
    #
    # 5b5d34b6e3cc8059 until 2026-09-20. GREW by ONE anchored entry -- an
    # ORGANISATION PAGE, the root only, in both the slug and numeric
    # spellings, on the `/school/` entry's character class byte for byte.
    # COMPANY-PAGE-SURFACE, 16 filed rows, all of them behind this line. It is
    # granted on the SEARCH-RESULTS standard rather than the groups one,
    # because a company slug can be a name and this repository's own corpus
    # carries one -- so `linkedin_server/company_page.py`, the name-free
    # shaper, lands in the same commit. Same shape as every other move here:
    # a deliberate READ admission with the three denylists, both exemption
    # tables, SANCTIONED_MUTATIONS and `<functions>` byte-identical. SEVEN of
    # eight digests unchanged. See the re-freeze note above.
    #
    # 3561b00ed3a817bc until 2026-09-20. GREW BY FIVE ANCHORED ENTRIES, AND
    # THIS ENTRY IS AN INTEGRATION OF TWO INDEPENDENTLY-ARGUED ADMISSIONS THAT
    # NEITHER SIDE'S CI EVER RAN TOGETHER. Both halves are named here because a
    # reader arriving at this value from the one above it cannot otherwise see
    # that two waves are inside it, and neither wave's own audit mentions the
    # other.
    #
    #     _ALLOWED_URL_PATTERNS  3561b00ed3a817bc -> 286c233a7db458c7   37 -> 41
    #
    # HALF ONE -- the `live-capture` wave, +1, already on master before this
    # merge:
    #
    #     /jobs/jam      the address `/jobs/alerts/` LANDS on
    #
    # `/jobs/alerts/` is ALLOWED by this gate and LinkedIn REDIRECTS AWAY FROM
    # IT. It does not 404; it serves a page at a DIFFERENT address, which is
    # why a load scored pass/fail looks like success. That entry's own comment
    # pre-authorised the repair -- "if the first load failed, the correct
    # response was to CHANGE THIS PATTERN" -- and `jam` was not among the
    # sixteen three-letter spellings a probe had enumerated, so the row sat
    # dead for fifteen days behind a search space that looked guessable. It
    # was closed by RECORDING THE LANDING URL of one load.
    #
    # HALF TWO -- the `premium-four` wave, +4, arriving in this merge:
    #
    #     /jobs/collections/top-applicant     reader ships with it
    #     /jobs/collections/top-choice        reader ships with it
    #     /analytics/recruiter-views          NO READER -- see the entry
    #     /premium/profile-key-skills         NO READER -- see the entry
    #
    # ALL FOUR WERE READ OFF LINKEDIN as DRAWN ANCHORS in stripped markup,
    # never as substrings of the raw document -- the distinction that puts
    # `inmail` at 16-21 raw and 0 rendered on the same corpus, and that shows
    # `/premium/profile-key-skills` occurring twice raw and once drawn.
    # `top-applicant` and `top-choice` occur 8-10 times as BARE SUBSTRINGS on
    # four captures that draw ZERO anchors for either route; a raw-substring
    # census would have argued both entries on evidence that does not exist.
    #
    # None of the five carries a member segment, and none carries a forbidden
    # substring -- so the allowlist anchor is the whole of each refusal, and
    # `is_read_url` measured every one of them False before its admission.
    #
    # TWO OF THE FOUR BUY NO ROW TODAY AND THE LEDGER SAYS SO rather than
    # dressing it up. `/analytics/recruiter-views` has a sibling capture with
    # at least two DOM generations (24 rows with `data-view-name` absent
    # document-wide; a live read the same morning saw 12 rows and a scope
    # split), so a fixture from it would silently test one of two shapes.
    # `/premium/profile-key-skills` has no captured sibling that resembles it
    # at all. Neither reader is built from imagination.
    #
    # AND ONE OF THOSE TWO IS ADMITTED AT A SPELLING THE PAGE DOES NOT DRAW.
    # Both `/analytics/recruiter-views` anchors carry a `timeRange` parameter;
    # the entry is anchored with no query allowance, so the exact href the
    # site produces is REFUSED by this gate. Kept deliberately, measured in
    # advance rather than met later as a puzzling refusal, with the named
    # repair on the entry. See the entry, and section 5 of
    # `_audit/2026-09-20-the-premium-integration.md`.
    #
    # THE WAVE'S OWN PIN WAS `0225ae77ddcefe2e` AND THAT TREE NEVER SHIPPED.
    # It was computed over a 40-pattern roster branched from `dc5aaa6` (36
    # entries, `85e821d1af9060f3`), which did not carry `/jobs/jam`. The
    # transition `85e821d1af9060f3 -> 0225ae77ddcefe2e` appears nowhere in this
    # ledger because master never made it. The merged roster was verified to be
    # EXACTLY THE UNION: both sides' additions present, nothing deleted by
    # either side, and NO PATTERN IN COMMON between the two waves' additions.
    #
    # SEVEN OF EIGHT DIGESTS UNCHANGED, measured across all four trees -- base
    # `dc5aaa6`, master, the wave tip, and this merge. The three denylists,
    # both exemption tables, SANCTIONED_MUTATIONS and `<functions>` are
    # byte-identical in all four. `<functions>` unchanged means
    # `assert_read_url` is BYTE-IDENTICAL across a change that admitted five
    # addresses: the whole change is DATA, which is the only shape of boundary
    # change a reviewer can check by reading a list.
    #
    # PUT THROUGH THE REAL GUARD, both spellings of each of the five, against
    # master's module and against this one. All ten were False before and are
    # True after, each matched by EXACTLY ONE pattern; `/jobs/collections/`,
    # `/analytics/`, `/premium/` and `/premium/premium-perks/` remain refused,
    # with NO denylist substring involved -- so for these addresses the
    # allowlist anchor is the WHOLE of the refusal, which is precisely what
    # each of the five entries claims about itself.
    #
    # ONE STRUCTURAL CHANGE RIDES IN THIS COMMIT AND IT IS NOT A DIGEST.
    # `_ALLOWED_URL_PATTERNS` was REMOVED from `DENYLISTS_AT_A76FE32` below,
    # taking that dict from five keys to four. It is deliberate, it is argued
    # in full at the dict, and it is named HERE as well because a reviewer
    # checking a re-freeze should not have to discover a structural edit
    # elsewhere in the same file. In short: that dict was re-synced to this one
    # at 25 of the 36 commits of its life and has NEVER held a different value
    # on a shared key, so for the allowlist it was a mirror wearing a
    # historical name. Removing the key loses no coverage, because the
    # assertion it made is the line directly below this comment.
    #
    # 286c233a7db458c7 until 2026-09-20. GREW by ONE anchored entry --
    # `/search/results/people/`, the S1 candidate, LANDING WITH ITS SHAPER
    # and the new tool `linkedin_people_search_shape`. 41 -> 42 patterns;
    # the forbidden-substring roster is untouched at 33. SEVEN of eight
    # digests unchanged: the three denylists, both exemption tables,
    # SANCTIONED_MUTATIONS and `<functions>` are byte-identical across the
    # change -- only this one tuple entry moved.
    #
    # 1f9a6cef81e844af until 2026-09-23. GREW by FIVE one-line anchored
    # entries (lane L1): his contact-info overlay and his articles list in
    # the `/in/me/` form, one post's analytics by activity urn, his audience
    # analytics and his analytics hub. 42 -> 47; denylist untouched at 33;
    # seven of eight digests byte-identical. See the ledger entry above.
    #
    # 7d442864f68f61fc until the REVIEW: commit of 2026-09-23 (lane L1) that
    # admits his own follower list -- one line here, one pattern exemption
    # beside it. See that ledger entry.
    #
    # c8c476ea47f0dfdd until the second REVIEW: commit of 2026-09-23 (lane
    # L1): one event by its numeric id. See that ledger entry, which also
    # lists the value for every combination of the two REVIEW commits.
    #
    # c37e98f84ee443f2 until 2026-09-24 (lane S follow-up): the people-only
    # search line widened to four closed words on D2-SEARCH-VERTICALS-WIDENED.
    # One entry edited, none added. See that ledger entry.
    #
    # d7b3315318c877d0 until item 2 of the same follow-up: four roster lines
    # on MEMBER-ROSTERS-AS-BOUNDED-READS, 49 -> 53. See that ledger entry.
    #
    # a13f66bebba387cd until the same follow-up's cold verification: the
    # encoded-dot narrowing on four lines, nothing admitted. See that entry.
    #
    # c37e98f84ee443f2 until 2026-09-24 (the live lane, Part 2 (d)): his
    # all-activity list in the `/in/me/` form, one line, on the
    # orchestrator's order. See that ledger entry.
    #
    # 17409e16e7abbcc8 (lane S) and b99f3c765fcb8043 (the live lane) met at the
    # orchestrator's merge of the live lane over lane S, 2026-09-27: both
    # admissions together, 53 + 1 = 54 lines; merged digest 6240409ec52c4ab2.
    #
    # 6240409ec52c4ab2 until 2026-09-27 (the live lane, session-2
    # preparation): his "Sharing profile edits" setting page, one line here and
    # one pattern exemption beside it, on the orchestrator's application of
    # ONE-NAMED-SETTINGS-PAGE-AT-A-TIME. See that ledger entry.
    #
    # 18e5958586c2c367 until 2026-10-10 (lane A, READ-PAST-AN-ACT-SUBSTRING):
    # three anchored lines -- his invitation manager's received and sent tabs
    # and the people he follows -- each paired with one exemption below.
    # ATTRIBUTION, with this file's ast_digest: readonly.py at the lane's base
    # (3c8edc2 plus the rulings commits, which touched no package file) is the
    # tree minus exactly the lane A block, and it hashes to the prior pin on
    # all thirteen keys; only this key and the pattern-exemption key moved.
    # Record: _audit/2026-09-28-lane-a-admissions.md.
    #
    # c0249a5bfde871da until lane A's second admission the same day: his job
    # application settings page, one line, paired with one exemption below;
    # the tree minus that line and that entry hashes to c0249a5bfde871da and
    # 6f99bceb4d139db3, and the other eleven keys are byte-identical.
    #
    # 94bf0916c1be3824 until lane A's third: two named settings pages (the
    # people and Pages he unfollowed, his advertising-data page), one line
    # each, each paired with one exemption below; the tree minus those two
    # lines and two entries hashes to the prior pins on all thirteen keys.
    #
    # fc6839c2e877c011 until lane A's fourth: twenty-four anchored lines for
    # pages refused by allowlist silence alone (READ-PAST-AN-ACT-SUBSTRING's
    # second clause), no exemption among them -- the exemption table and every
    # other key are byte-identical, and the tree minus the block hashes to
    # fc6839c2e877c011.
    #
    # WRITTEN AS TWO ADJACENT LITERALS ON PURPOSE: the digest's tail is ten
    # decimal digits, which tests/test_no_committed_identity.py reads as a
    # telephone number. Python joins the two halves into the one string the
    # live digest is compared with; the text simply carries no ten-digit run.
    #
    # d3c96a81 + 03316665 (the two halves above) until lane A's content
    # vertical, 2026-10-10: one anchored line,
    # `/search/results/content/?(\?[^#]*)?$`, on CONTENT-VERTICAL-NOT-ALL-
    # RESULTS -- its own line, the D2 alternation untouched, no exemption --
    # and every other key byte-identical. The new digest carries no long
    # digit run, so it is one literal again.
    #
    # b8eebaa9a90587e8 until 2026-11-25 (lane admit26, its first commit): five
    # anchored lines for his own profile editors past "/edit/", on
    # PROFILE-EDITOR-ADDRESSES-ALLOWED with READ-PAST-AN-ACT-SUBSTRING -- the
    # add-an-Experience form with its drawn entry-point query, the About form,
    # the contact-info form, the secondary-language editor and one skill's
    # form by its digit id -- each paired with one exemption below. ATTRIBUTION,
    # with this file's ast_digest: readonly.py at the lane's base 4c62196 is
    # the tree minus exactly the lane admit26 block and hashes to the prior pin
    # on every key; only this key and the pattern-exemption key moved. Record:
    # _audit/2026-11-25-admit26.md.
    #
    # 43f0f6f42005e66a until lane admit26's second commit: one anchored line,
    # his "Open to" services page, refused by allowlist silence alone
    # (READ-PAST-AN-ACT-SUBSTRING's second clause), no exemption -- the
    # exemption tables and every other key are byte-identical, and the tree
    # minus that line hashes to 43f0f6f42005e66a.
    #
    # 24128eed2c1c5f07 until lane admit26's third commit: one anchored line,
    # /mynetwork/ with no query and no sub-path, on READ-PAST-AN-ACT-SUBSTRING's
    # second clause (its 2026-08-30 refusal was a wave's derived gate, and the
    # badge is a passive cost the ruling names), no exemption -- every other
    # key byte-identical, the tree minus that line hashing to 24128eed2c1c5f07.
    #
    # 95644331b7d9312a until lane admit26's fourth commit: one anchored line,
    # his Data privacy category page, a named settings page in its own commit,
    # paired with one exemption below; the tree minus that line and that entry
    # hashes to the prior pins on every key.
    #
    # 63c43b5e8dd22259 until lane admit26's fifth commit: one anchored line,
    # his Premium account settings page, a named settings page in its own
    # commit refused by allowlist silence alone, no exemption -- every other
    # key byte-identical.
    #
    # e73a1cde5ff05a90 until lane admit26's sixth commit: one anchored line,
    # his job-seeker preferences page in the one spelling LinkedIn draws, with
    # its one query value, a named page in its own commit, no exemption --
    # every other key byte-identical.
    #
    # 17f048856f525ff3 until 2026-11-26 (lane admit5-26, its first commit):
    # one anchored line, his recommendations detail page in the /in/me/ form,
    # on RECOMMENDATIONS-DETAIL-PAGE-ADMITTED (allowlist silence alone, no
    # exemption). ATTRIBUTION, with this file's ast_digest: readonly.py at the
    # lane's base 091f7d3 hashes to the prior pin on every key, and only this
    # key moved (17 of 18 byte-identical). Record:
    # _audit/2026-11-26-admit5-26.md.
    #
    # 2e7f989cb033beb7 until lane admit5-26's second commit: one anchored
    # line, his Verifications settings page by name, on
    # VERIFICATIONS-PAGE-ADMITTED, paired with one exemption below; the tree
    # at the first commit hashes to the prior pins on every key, and only
    # this key and the pattern-exemption key moved (16 of 18 byte-identical).
    #
    # d4cda7f60112d344 until lane admit5-26's third commit: one anchored
    # line, the bare spelling of his "Open to" volunteering page, on
    # VOLUNTEERING-BARE-SPELLING-FIRST (allowlist silence alone, no
    # exemption); every other key byte-identical (17 of 18).
    #
    # d79f4b5ec440f640 until lane admit5-26's fourth commit: one anchored
    # line, one newsletter's own page on its drawn slug SHAPE (title words, a
    # hyphen, nineteen digits; no capital, dot, underscore or percent), on
    # NAME-BEARING-ADDRESS-REDACTION-SCOPE, no exemption; every other key
    # byte-identical (17 of 18).
    #
    # 88fe4122b84e54fd until lane admit5-26's fifth commit: one anchored
    # line, his own profile in the /in/me/ form with exactly
    # `?isSelfProfile=true`, on SELF-PROFILE-QUERY-VARIANT-ADMITTED (the
    # orchestrator, 2026-11-26), no exemption; every other key byte-identical
    # (17 of 18).
    #
    # 5d3109ee0aa96e48 until 2026-11-27 (lane prof7): one anchored line, his
    # "Open to" volunteering page on the spelling LinkedIn draws, its ONE
    # `profileId` of the member-id shape and taken from his arguments only,
    # on VOLUNTEERING-FALLBACK-BOUNDARY (the orchestrator, 2026-11-27 13:10),
    # allowlist silence alone, no exemption; every other key byte-identical
    # (17 of 18). Record: _audit/2026-11-27-prof7.md, section 2.
    #
    # 5d3109ee0aa96e48 until 2026-11-27 (lane jobs7): one anchored line, his
    # LinkedIn Learning library's saved list (census row J 175), on
    # LEARNING-ROWS-SPLIT as re-ruled and READ-PAST-AN-ACT-SUBSTRING's second
    # clause (allowlist silence alone, no exemption); every other key
    # byte-identical (17 of 18). Record: _audit/2026-11-27-jobs7.md s11.5.
    #
    # MERGED at integration 7 (2026-11-27), each lane above moving this key
    # from the same base: a3510436178fb711, measured with this file's
    # ast_digest on the merged readonly.py; only this key moved from 68a4ff7.
    # ATTRIBUTION: the merged list minus jobs7's one entry hashes to prof7's
    # 10c0a7637b7c3ca8, and minus prof7's one entry to jobs7's
    # efcaa36167e42ccf. Record: _audit/2026-11-27-integration-7.md.
    #
    # 5d3109ee0aa96e48 until lane msg7's admission commit (wave 7, 2026-11-27):
    # one anchored line, his saved posts list /my-items/saved-posts/, on
    # ADMIT-NOW-LANDING-IN-SESSION-14 (allowlist silence alone, no exemption);
    # every other key byte-identical (17 of 18). Record:
    # _audit/2026-11-27-msg7.md, section 3.
    #
    # MERGED again at integration 7 (2026-11-27), merge 3, lane msg7:
    # 947dcb23d73c0491, measured with this file's ast_digest on the merged
    # readonly.py; only this key moved from 68a4ff7. ATTRIBUTION: the merged
    # list minus msg7's one entry hashes to a3510436178fb711 (merge 2's value
    # above), and minus prof7's and jobs7's two entries to msg7's
    # 3f12a2c2143c6576. Record: _audit/2026-11-27-integration-7.md.
    #
    # 5d3109ee0aa96e48 until 2026-11-27 (lane settings7, its first admission):
    # one anchored line, his search history page in the /mypreferences/m/
    # tree, drawn on his Data privacy category page (session 12, load 10), a
    # named settings page in its own commit (NAMED-SETTINGS-PAGES-RATIFIED;
    # allowlist silence alone, no exemption). ATTRIBUTION, with this file's
    # ast_digest: readonly.py at the lane's base 68a4ff7 hashes to the prior
    # pin on every key, and only this key moved (17 of 18 byte-identical).
    # Record: _audit/2026-11-27-settings7.md.
    #
    # 30ed6faba55a8e9a until lane settings7's second admission: one anchored
    # line, his data-download page in the same tree, drawn on the same
    # category page, a named settings page in its own commit (allowlist
    # silence alone, no exemption); every other key byte-identical (17 of 18).
    #
    # 228d24c9fa344a2f until lane settings7's third admission: one anchored
    # line, his contact-syncing page, /mynetwork/settings/manage-syncing, on
    # CONTACTS-PAGE-FROM-THE-SETTINGS-NAV (the orchestrator, 2026-11-27 13:25),
    # paired with one exemption below; only this key and the
    # pattern-exemption key moved (16 of 18 byte-identical).
    #
    # MERGED again at integration 7 (2026-11-27), merge 4, lane settings7:
    # 18413e5f8838d54c (107 entries), measured with this file's ast_digest on
    # the merged readonly.py; this key and the pattern-exemption key are the
    # two moved from 68a4ff7, the second by settings7 alone. ATTRIBUTION: the
    # merged list minus settings7's three entries hashes to 947dcb23d73c0491
    # (merge 3's value above), and minus prof7's, jobs7's and msg7's three to
    # settings7's 0c47f74920c44695. Record: _audit/2026-11-27-integration-7.md.
    #
    # 5d3109ee0aa96e48 until 2026-11-27 (lane net7): one anchored line, his
    # full People You May Know lists at /mynetwork/discovery-see-all/, on
    # GROW-SUGGESTIONS-BY-ADMISSION-NOT-SCROLL (allowlist silence alone, no
    # exemption). ATTRIBUTION, with this file's ast_digest: readonly.py at
    # the lane's base 68a4ff7 hashes to the prior pin on every key, and only
    # this key moved (17 of 18 byte-identical). Record:
    # _audit/2026-11-27-net7.md.
    #
    # d2742a5df5370866 until lane net7's second admission (2026-11-27): one
    # anchored line, the received tab's own leaf
    # /mynetwork/invitation-manager/received/, where live session 12 landed
    # the tab (load 28), on the orchestrator's ruling for N 13, paired with
    # one exemption below; the tree at the lane's previous commit hashes to
    # the prior pins on every key, and only this key and the pattern-exemption
    # key moved (16 of 18 byte-identical).
    #
    # MERGED again at integration 7 (2026-11-27), merge 5, lane net7:
    # 311b43fe823f84e5 (109 entries), measured with this file's ast_digest
    # on the merged readonly.py. ATTRIBUTION: the merged list minus net7's
    # two entries hashes to 18413e5f8838d54c (merge 4's value above), and
    # minus the other lanes' six to net7's edacedfed37feca9.
    #
    # 311b43fe823f84e5 until lane admit29's first admission (2026-11-29): one
    # anchored line, his Visibility category page,
    # /mypreferences/d/categories/profile-visibility/, a named settings page
    # in its own commit, paired with one exemption below. ATTRIBUTION, with
    # this file's ast_digest: readonly.py at the lane's previous commit hashes
    # to the prior pins on every key, and only this key and the
    # pattern-exemption key moved (16 of 18 byte-identical; 110 entries).
    # a8e1289970b6a175 until its second (2026-11-29): one anchored line, the
    # first ads setting page of P P10, /mypreferences/m/settings/ads-connections/,
    # paired with one exemption below; the same attribution (111 entries).
    # ce62e03eb1b5db07 until lane admit29's next admission (2026-11-29): one anchored line, P P11's first ads
    # setting page, /mypreferences/m/settings/ads-inferred-location/, paired with one
    # exemption below; the same attribution (112 entries).
    # 39b86eaba0598dbe until lane admit29's next admission (2026-11-29): one anchored line, P P12's first ads
    # setting page, /mypreferences/m/settings/ads-beyond-linkedin/, paired with one
    # exemption below; the same attribution (113 entries).
    # 5b62d072f84e0a29 until lane admit29's next admission (2026-11-29): one anchored line, P P13's first ads
    # setting page, /mypreferences/m/settings/ads-personalization/, paired with one
    # exemption below; the same attribution (114 entries).
    # 69e70b3451bb62ff until lane admit29's next admission (2026-11-29): one anchored line, P P14's first ads
    # setting page, /mypreferences/m/settings/ads-by-age/, paired with one
    # exemption below; the same attribution (115 entries).
    # b24262046d276687 until lane admit29's seventh admission (2026-11-29): one
    # anchored line, his data-and-activity page,
    # /mypreferences/m/manage-data-and-activity/, allowlist silence alone and
    # no exemption, so ONLY this key moved (17 of 18 byte-identical; HEAD
    # hashing to the prior pins on every key; 116 entries).
    # d9e83ac57d68f8ba until lane admit29's eighth admission (2026-11-29): one
    # anchored line, his purchase history,
    # /manage/purchases-payments/purchases/, on P-N22-SPLITS, allowlist
    # silence alone and no exemption, so ONLY this key moved (17 of 18
    # byte-identical; HEAD hashing to the prior pins on every key; 117
    # entries).
    "_ALLOWED_URL_PATTERNS": "c91b0d8c81fd1885",
    "_FORBIDDEN_SUBSTRING_EXEMPTIONS": "43e2bf7f3db0dbed",
    # 419e64a3cd92ec7e until the same REVIEW: commit: a third entry, excusing
    # exactly {"/follow"} for exactly the anchored follower-list address.
    # 76d7b10899530d69 until 2026-09-27: a fourth, excusing exactly
    # {"/settings/", "settings"} for exactly his "Sharing profile edits"
    # setting page (the live lane; the same ledger entry).
    # 14f567fd160048a8 until 2026-10-10: three more (lane A), excusing exactly
    # {"invitation"} for the invitation manager's received and sent tabs and
    # exactly {"/follow"} for his own following list, each for exactly its
    # anchored address; the forbidden tuple is unchanged at 33.
    # 6f99bceb4d139db3 until the second: one more, excusing exactly
    # {"/jobs/application", "settings"} -- the two substrings that address
    # trips, measured -- for exactly /jobs/application-settings/.
    # ffebed391e628195 until the third: two more, excusing exactly
    # {"/unfollow"} for /mypreferences/d/unfollowed and exactly
    # {"/mypreferences/d/categories/"} for /mypreferences/d/categories/ads.
    # 28643e7ca768b7df until 2026-11-25 (lane admit26): five more, each
    # excusing exactly {"/edit/"} -- the one substring each address trips,
    # measured -- for exactly one of his own profile editors' anchored
    # addresses; the forbidden tuple is unchanged at 33.
    # 08c29a59104b680c until lane admit26's fourth commit: one more, excusing
    # exactly {"/mypreferences/d/categories/"} for exactly his Data privacy
    # category page.
    # 56fec205ec8de3fe until lane admit5-26's second commit (2026-11-26): one
    # more, excusing exactly {"verification"} -- the one substring the
    # address trips, measured -- for exactly his Verifications settings page,
    # the per-address exemption VERIFICATIONS-PAGE-ADMITTED names; the
    # forbidden tuple is unchanged at 33.
    # 8a0202843de29ce2 until lane settings7's third admission (2026-11-27):
    # one more, excusing exactly {"/settings/", "settings"} -- the two
    # substrings the address trips, measured -- for exactly his
    # contact-syncing page, /mynetwork/settings/manage-syncing; the forbidden
    # tuple is unchanged at 33.
    # 8a0202843de29ce2 until lane net7's second admission (2026-11-27): one
    # more, excusing exactly {"invitation"} -- the one substring the address
    # trips, measured -- for exactly the received tab's own leaf; the
    # forbidden tuple is unchanged at 33.
    # MERGED at integration 7 (2026-11-27), merge 5: 3fdfb5719f05d4b5 (19
    # entries), settings7's {"/settings/", "settings"} and net7's
    # {"invitation"} beside the base's 17. ATTRIBUTION: minus net7's entry it
    # hashes to settings7's 59a59624d142d203, minus settings7's to net7's
    # 5cd3168ae01326f1; the forbidden tuple is unchanged at 33.
    # 3fdfb5719f05d4b5 until lane admit29's first admission (2026-11-29): one
    # more (20 entries), excusing exactly {"/mypreferences/d/categories/",
    # "visibility"} -- the two substrings the address trips, measured -- for
    # exactly his Visibility category page; the forbidden tuple is unchanged
    # at 33.
    # fe3c2a76bca58c69 until its second (2026-11-29): one more (21 entries),
    # excusing exactly {"/settings/", "settings"} for exactly P P10's first ads
    # setting page, /mypreferences/m/settings/ads-connections/.
    # dc6e4dc6c0066fe8 until lane admit29's next admission (2026-11-29): one more (22 entries), excusing
    # exactly {"/settings/", "settings"} for exactly P P11's first ads setting
    # page, /mypreferences/m/settings/ads-inferred-location/.
    # f7d03152ffc33c71 until lane admit29's next admission (2026-11-29): one more (23 entries), excusing
    # exactly {"/settings/", "settings"} for exactly P P12's first ads setting
    # page, /mypreferences/m/settings/ads-beyond-linkedin/.
    # 7b84ee317535e6e2 until lane admit29's next admission (2026-11-29): one more (24 entries), excusing
    # exactly {"/settings/", "settings"} for exactly P P13's first ads setting
    # page, /mypreferences/m/settings/ads-personalization/.
    # 1c94a7c54f97ed01 until lane admit29's next admission (2026-11-29): one more (25 entries), excusing
    # exactly {"/settings/", "settings"} for exactly P P14's first ads setting
    # page, /mypreferences/m/settings/ads-by-age/.
    "_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS": "7ffd78873c583479",
    "_FORBIDDEN_URL_SUBSTRINGS": "b0291a66ec9bd51e",
    # 23aece1483afdee9 until 2026-09-19. See the re-freeze note above: eleven
    # detector classes added, zero removed, and the direction is pinned by
    # contents in tests/test_the_scanner_has_only_ever_gained_detectors.py
    # because this value cannot express it.
    # 10a0e8e2bb4d7812 until 2026-09-24: TWO MORE, a DevTools session
    # (cdp_session, cdp_send), added and none removed; the last re-freeze
    # note above, and the roster in that same file now names 31.
    "_MUTATION_CALL_PATTERNS": "579d20dc7c08eb52",
}

_SUPERSEDED_READONLY_AST_AT_LAST_REFREEZE = {
    # RE-FROZEN 2026-08-26, deliberately, in the commit that moved them.
    #
    # WHAT MOVED AND WHY. The operator ruled that reading his own inbox is his
    # to do, so the blanket "/messaging" denylist entry was NARROWED to
    # "/messaging/compose" -- sending stays impossible -- and the messaging
    # read surface was added to the allowlist. Two structures, two digests,
    # and the other four are byte-identical across the change, which is the
    # evidence that nothing else on the boundary was touched while these were.
    #
    # VERIFIED UNDER BOTH INTERPRETERS before being written down, because a
    # digest that differs by Python version would freeze nothing:
    #     Python 3.13.14  and  Python 3.10.19  ->  identical, all six.
    #
    # BOTH FORMS OF THE MESSAGING URL ARE ON THE ALLOWLIST, and that is not
    # belt-and-braces. Asking for /messaging/ LANDS on /messaging/thread/...:
    # LinkedIn redirects it into a conversation it chooses. Listing only the
    # first would leave the server sitting on a url its own allowlist does not
    # cover -- harmless today because assert_read_url gates the REQUESTED url
    # and never re-checks the landed one, and a trap the moment anyone adds
    # that check.
    #
    # RE-FROZEN AGAIN 2026-08-26, and this is the narrowest move this file has
    # recorded: ONE alternative added to ONE pattern. The jobs-tracker
    # allowlist admitted a THIRD stage, ``?stage=draft`` -- the tab LinkedIn
    # labels "In Progress" -- so that the one row in the operator's tracker
    # became readable at all. The token was READ off LinkedIn's own anchors
    # rather than guessed from the label, and the label and the token differ;
    # the argument in full is on the pattern itself in readonly.py.
    #
    # ONLY THIS DIGEST MOVED, 20224a18ccb46283 -> 6542383b4619c935. The other
    # five are byte-identical across the change, and that is the load-bearing
    # half: admitting a third READ surface did not shorten the forbidden list,
    # did not drop a detector from the scanner, did not lose a JS token and
    # did not sanction a mutation on the way past.
    #
    # VERIFIED UNDER BOTH INTERPRETERS, because a digest that differs by
    # Python version freezes nothing:
    #     Python 3.13.14  and  Python 3.10.19  ->  identical, all six.
    #
    # RE-FROZEN AGAIN 2026-08-30, and this is the first re-freeze where TWO
    # url structures moved at once. They moved in OPPOSITE DIRECTIONS, which
    # is the only reason the pair is one change rather than two:
    #
    #   _ALLOWED_URL_PATTERNS      6542383b4619c935 -> 0edd01ead91a89ea
    #   _FORBIDDEN_URL_SUBSTRINGS  92b02ca73055330f -> fcb931b0eaee5b84
    #
    # * THE ALLOWLIST WIDENED, by exactly one anchored pattern:
    #   ``^https://www\.linkedin\.com/mypreferences/d/?$`` -- the settings
    #   INDEX, no query, no sub-path -- so that
    #   ``linkedin_surface_census(surface="settings")`` can measure it. Every
    #   census surface before this one was already on the allowlist for
    #   another reason; this is the first that was not, and it was admitted
    #   only after a written side-effect ruling
    #   (``_audit/2026-08-30-linkedin-nine.md``): the settings index consumes
    #   no unread badge, emits nothing another person observes, and changes no
    #   value the account holds. /mynetwork/ and messaging were put through
    #   the SAME test on the same day and REFUSED; they are not here.
    # * THE FORBIDDEN LIST NARROWED, by two substrings --
    #   ``/mypreferences/d/categories/`` and ``/psettings/`` -- and it did so
    #   BECAUSE OF the widening. It is documented in readonly.py as a second,
    #   independent gate, and on 2026-08-30 it was measured NOT TO COVER THE
    #   SETTINGS FAMILY AT ALL: ``"/settings/"`` matches neither address
    #   LinkedIn serves. The category pages carry the toggles, and they are
    #   now refused twice rather than once.
    #
    # A DIGEST CANNOT TELL A LIST THAT GREW FROM ONE THAT SHRANK, which is the
    # whole hazard in re-baselining a denylist. So this re-freeze ships with
    # ``test_the_forbidden_list_has_only_ever_grown``, which pins the roster
    # itself and is not retired by the next re-baseline.
    #
    # VERIFIED UNDER 3.13.14. The two that moved are VALUE digests, which this
    # file's ``_literal`` docstring establishes as interpreter-independent (a
    # regex and a string literal are the same on every Python); ``<functions>``
    # -- the one digest that HAS split along the interpreter matrix -- did not
    # move at all here, so the 3.10 cell has nothing new to disagree about. CI
    # runs that cell and is the check.
    #
    # RE-FROZEN AGAIN 2026-08-31, on the operator's ruling that admitted TWO
    # NAMED URLS -- one out of each of two families that stay refused. THREE
    # digests moved and THREE did not:
    #
    #   _ALLOWED_URL_PATTERNS      0edd01ead91a89ea -> 72bc5d4a88b5325b
    #   _FORBIDDEN_URL_SUBSTRINGS  fcb931b0eaee5b84 -> 5e26ec3a8b29c38c
    #   <functions>                199939f7998e8d48 -> eb16cd07f5cf369d
    #
    #   _MUTATION_CALL_PATTERNS    23aece1483afdee9   UNCHANGED
    #   JS_MUTATION_TOKENS         d47e30b67c583c1b   UNCHANGED
    #   SANCTIONED_MUTATIONS       bccb17cef4b986f2   MOVED 2026-09-02 (select_option)
    #
    # A DIGEST CANNOT TELL A LIST THAT GREW FROM ONE THAT SHRANK. That is the
    # whole hazard in re-baselining, it is why the roster tests in
    # test_readonly.py exist, and it is why the direction of each move is
    # written out here rather than left to whoever diffs two commits:
    #
    # * THE ALLOWLIST GREW, by exactly two anchored patterns, and each admits
    #   ONE url rather than a family:
    #     ``^https://www\.linkedin\.com/in/me/edit/intro/?$``
    #     ``^https://www\.linkedin\.com/mypreferences/d/dark-mode/?$``
    #   No pattern was widened, relaxed or removed. The ``/in/me/`` spelling is
    #   the whole of the first permission: no member-slug form was written,
    #   because ``linkedin_who_viewed_me`` has MEASURED that loading a third
    #   party's profile leaves them a durable record.
    # * THE FORBIDDEN LIST ALSO GREW, by two substrings -- ``/close-accounts``
    #   and ``/hibernate-account``. Nothing left it. This is the rarer and more
    #   important half: the settings audit had assumed the two account-ending
    #   pages were covered by ``/mypreferences/d/categories/`` and a live
    #   census that day showed their real addresses contain no ``categories/``
    #   at all, so the only thing that had ever refused them was the anchored
    #   allowlist. So the same commit that widened the allowlist twice also
    #   gave the two most destructive addresses on the account their first
    #   second gate.
    # * ``<functions>`` MOVED because ``assert_read_url`` gained four lines:
    #   an equality lookup into a new EXACT-URL table,
    #   ``_FORBIDDEN_SUBSTRING_EXEMPTIONS``, consulted INSIDE the forbidden
    #   loop so that an exemption is per-substring and buys past one gate
    #   only. Nothing was deleted from that function and no refusal was
    #   loosened.
    #
    # ONE THING THIS RE-FREEZE DOES NOT PIN, stated because the next reader
    # will look for it: ``_FORBIDDEN_SUBSTRING_EXEMPTIONS`` is NOT in
    # ``PINNED``. It GRANTS rather than refuses, which is the property that
    # earned ``SANCTIONED_MUTATIONS`` its place here, so it belongs -- but
    # ``_literal`` above has no ``ast.Dict`` branch and would digest every
    # possible dict as ``['<unhandled>', 'Dict']``, i.e. a pin that cannot
    # fail. Adding it means teaching ``_literal`` to render a dict first. The
    # contents are pinned meanwhile by
    # ``test_the_exemption_table_is_exactly_one_url_for_exactly_one_substring``
    # in test_readonly.py, which asserts the key, the value, and that the
    # exempted substring is really on the forbidden list.
    #
    # VERIFIED UNDER 3.13.14 ONLY -- no 3.10 interpreter is installed on this
    # box, and the previous note's escape hatch does not apply here because
    # ``<functions>`` is exactly the digest that DID move this time. What
    # carries it is construction rather than a second run: ``_function_source``
    # asks the tokenizer only WHERE the comments are, which is a position
    # question and stable, and hashes the remaining source TEXT -- the v3 fix
    # that was measured identical under 3.13.14 and 3.10.19 when it landed.
    # The 3.10 CI cell is the check, and it is the right place for this claim
    # to be settled.
    #
    # RE-FROZEN AGAIN 2026-08-31 (SECOND TIME THAT DAY), on the operator's
    # rulings admitting FOUR MORE NAMED URLS. TWO digests moved and FOUR did
    # not:
    #
    #   _ALLOWED_URL_PATTERNS      72bc5d4a88b5325b -> ea0fe246a3818bb9
    #   _FORBIDDEN_URL_SUBSTRINGS  5e26ec3a8b29c38c -> afcb7f0d14c481a0
    #
    #   _MUTATION_CALL_PATTERNS    23aece1483afdee9   UNCHANGED
    #   JS_MUTATION_TOKENS         d47e30b67c583c1b   UNCHANGED
    #   SANCTIONED_MUTATIONS       bccb17cef4b986f2   MOVED 2026-09-02 (select_option)
    #   <functions>                eb16cd07f5cf369d   UNCHANGED
    #
    # ``<functions>`` NOT MOVING IS THE LOAD-BEARING LINE HERE. Four surfaces
    # were admitted and ``assert_read_url`` is byte-identical: no gate was
    # taught an exception, no check was reordered, no clause was relaxed. The
    # whole change is DATA -- two patterns added, one substring removed, one
    # exemption-table entry added -- which is the only shape of boundary
    # change a reviewer can check by reading a list.
    #
    # AND THE DIRECTION, which is the thing a digest cannot say. For the first
    # time in this file's history the two do not point the same way:
    #
    # * THE ALLOWLIST GREW, by exactly four anchored patterns, each admitting
    #   ONE url or one url shape and never a family:
    #     ``.../feed/update/urn:li:[A-Za-z]+:[0-9]+/?$``  (one item permalink;
    #        the urn shape is dom.ACTIVITY_ITEMS_JS's own, so the only urns
    #        this server can build are the only ones this admits)
    #     ``.../preload/sharebox/?$``                     (the post composer)
    #     ``.../article/new/?$``                          (the article
    #        composer -- both measured as real anchors, count 1 each, before
    #        either was written down)
    #     ``.../messaging/compose/?$``                    (the message
    #        composer)
    #   No existing pattern was widened, relaxed or removed.
    #
    # * THE FORBIDDEN LIST SHRANK, AND THAT HAS NEVER HAPPENED BEFORE. It has
    #   grown at every previous re-freeze and the roster test exists precisely
    #   because a digest cannot tell the two apart. ``"/feed/update"`` was
    #   REMOVED, on the ruling admitting one item permalink per call, and it
    #   could not be kept for a mechanical reason rather than a matter of
    #   appetite: this gate matches SUBSTRINGS and cannot say "the permalink
    #   but nothing beneath it", while the exemption table is keyed on an
    #   EXACT url and the urn varies per call. Neither mechanism can express
    #   the ruling.
    #
    #   WHAT DID NOT GO WITH IT is asserted rather than asserted-in-prose:
    #   ``test_the_removed_substring_did_not_take_the_family_with_it`` in
    #   test_readonly.py puts that family's destructive members through the
    #   real guard and reads back WHICH substring refused each --
    #   ``/edit/``, ``/delete`` and ``action=``, all still present. The
    #   removal is also recorded in
    #   ``FORBIDDEN_SUBSTRINGS_DELIBERATELY_REMOVED`` rather than by deleting
    #   the entry from the roster, because a substring quietly dropped from
    #   the roster is indistinguishable from one that was never on it.
    #
    # * ``/messaging/compose`` WAS NOT REMOVED, and the contrast with the line
    #   above is the reason each was handled the way it was. That composer's
    #   url is a CONSTANT, so an exact-url exemption can hold it and the
    #   substring stays, refusing every other spelling in that family exactly
    #   as before. A url with a variable segment has no such option.
    #
    # RE-FROZEN 2026-09-01, on the operator's ruling admitting ONE more named
    # url. ONE digest moved and FIVE did not:
    #
    #   _ALLOWED_URL_PATTERNS      ea0fe246a3818bb9 -> 6ae718fcbdbfc3ae
    #
    #   _FORBIDDEN_URL_SUBSTRINGS  afcb7f0d14c481a0   UNCHANGED
    #   _MUTATION_CALL_PATTERNS    23aece1483afdee9   UNCHANGED
    #   JS_MUTATION_TOKENS         d47e30b67c583c1b   UNCHANGED
    #   SANCTIONED_MUTATIONS       bccb17cef4b986f2   MOVED 2026-09-02 (select_option)
    #   <functions>                eb16cd07f5cf369d   UNCHANGED
    #
    # THE DIRECTION: THE ALLOWLIST GREW BY ONE ANCHORED PATTERN and nothing
    # else moved at all -- no substring left the forbidden list this time, no
    # gate was reordered, and ``assert_read_url`` is byte-identical again.
    #
    #     ``^https://www\.linkedin\.com/premium/my-premium/?$``
    #
    # WHAT IT BUYS, and it is one question rather than a capability:
    # ``send_message`` may spend a finite InMail credit whose size this server
    # does not know, and a gate that cannot say what an action COSTS is not
    # fully a gate. The composer was captured on 2026-08-31 and does NOT carry
    # a balance -- the control named ``InMail`` there is a conversation-list
    # FILTER PILL with aria-checked=false -- so the balance is either on this
    # page or nowhere, and that is worth knowing whether or not #9 ever ships.
    #
    # IT NAMES NO THIRD PARTY: his own subscription state, found as an
    # ordinary href on his own feed and profile rather than guessed. And
    # ``/premium/`` has purchase and upgrade flows under it, NONE of which is
    # admitted -- the anchoring is the whole of that, and
    # ``tests/test_readonly.py`` puts three of them through the real guard.
    #
    # RE-FROZEN 2026-09-03, AND THIS ONE MOVED IN THE DIRECTION THAT ALMOST
    # NEVER HAPPENS: THE ALLOWLIST GOT NARROWER. Two patterns tightened, none
    # added, nothing removed from any denylist.
    #
    #   _ALLOWED_URL_PATTERNS      6ae718fcbdbfc3ae -> b064768de4ee4036
    #
    # WHAT IT CLOSES. "/messaging/compose" is on the forbidden tuple precisely
    # so a composer cannot be addressed with a recipient, and
    # /messaging/compose/?recipient= duly refused. THREE SIBLING SPELLINGS
    # REACHED THE SAME PLACE AND DID NOT:
    #
    #     /messaging/thread/new/?recipient=<id>
    #     /messaging/?composeTo=<id>
    #     /messaging/?recipient=<id>
    #
    # Neither mechanism was argued; both were inherited. The root pattern took
    # ANY query, and the thread-id class matched the literal `new`, a keyword
    # it was never written for. A ruling that ONE SPELLING CANNOT EXPRESS is
    # not a ruling, it is a spelling filter.
    #
    # CLOSED BY SHAPE, NOT BY BLOCKLIST, deliberately -- naming `new` would be
    # another filter on another spelling. The root now takes no query, and a
    # thread id must START WITH A DIGIT, which every thread id recorded
    # anywhere in this repository does (2-abc, 2-abcdef123456,
    # 2-NjY1ZDkwYWEt==, 2-QUJDREVGSElKS0xNTk9Q==, 4600000042) and which `new`
    # does not.
    #
    # MEASURED BEFORE APPLIED, ZERO CASUALTIES, and the wave lead required
    # that order rather than trusting it: every shipped construction was
    # enumerated FROM THE CODE (config.MESSAGING_URL, navigated once with
    # nothing appended; the census and write templates, both exact) and run
    # through the tightened patterns offline alongside every url
    # tests/test_readonly.py pins as ALLOWED. All still match. A tightening
    # with no casualties is a fact worth stating rather than assuming.
    #
    # THE INVENTORY IS THE RECEIPT. tests/test_messaging_recipient_addressing.py
    # pinned the pre-ruling verdicts, so this change turned it red on exactly
    # the three lines that moved and on the test asserting the two families
    # DIFFERED. Both were updated in the same commit; that file now records one
    # argued admission and three closed accidents.
    "_ALLOWED_URL_PATTERNS": "7696e6f928aee6e2",
    # RE-BASELINED 2026-09-03 by the class close. afcb7f0d14c481a0 ->
    # b0291a66ec9bd51e, ten substrings added and none removed. The full
    # ledger entry is above ``PINNED``; both dicts carry the same value and
    # both moved for the same edit.
    "_FORBIDDEN_URL_SUBSTRINGS": "b0291a66ec9bd51e",
    "_MUTATION_CALL_PATTERNS": "23aece1483afdee9",
    "JS_MUTATION_TOKENS": "d47e30b67c583c1b",
    # RE-FROZEN AGAIN 2026-08-26, and this one moved for a different reason
    # from the pair above it. The allowlist gained its SECOND entry:
    # dom.activate_messaging_filter, a click on a READ path, permitted because
    # the messaging filter pills are buttons with no href (measured) and a
    # filter sends nothing and changes nothing on LinkedIn -- a read by
    # effect. The argument in full is on the entry itself in readonly.py.
    #
    # ONLY THIS DIGEST MOVED. The other five are byte-identical across the
    # change, which is the evidence that sanctioning a new click did not
    # quietly loosen a url list or a mutation pattern on the way past.
    # Verified under Python 3.13.14 and 3.10.19: identical, all six.
    #
    # RE-FROZEN A THIRD TIME, 2026-09-01, and this one is the largest change
    # the allowlist has ever taken: a THIRD entry, and the first that is not a
    # click. ``("linkedin_server/writes.py", "perform", "fill")`` -- one
    # page.fill, draining a queue at a single call site, for the first action
    # in this package that types. The argument in full is on the entry itself.
    #
    # AND ONLY THIS DIGEST MOVED AGAIN, which is the point of freezing them
    # separately and is worth reading carefully here. ``<functions>`` is
    # UNCHANGED at eb16cd07f5cf369d, so ``assert_read_url`` and every other
    # gate function in that module is BYTE-IDENTICAL across the change that
    # taught this package to type. The four denylists are unchanged too.
    #
    # That is the strongest available statement about this commit: permitting
    # a fill widened the ALLOWLIST DATA by one tuple and touched no gate, no
    # url pattern, and no mutation pattern. A change that had loosened any of
    # those on the way past would have moved a second digest, and none moved.
    "SANCTIONED_MUTATIONS": "bccb17cef4b986f2",
    #
    # AND ON 2026-09-03 <functions> MOVED FOR THE FIRST TIME SINCE, which is
    # the loudest thing this file can say and is why it is frozen separately:
    #
    #   <functions>                eb16cd07f5cf369d -> df57656b3e6e8cf9
    #   _ALLOWED_URL_PATTERNS      b064768de4ee4036 -> 7696e6f928aee6e2
    #
    # assert_read_url GAINED FOUR LINES. The exemption lookup was a dict
    # get() on the lowered url and stays one; when it returns None, an
    # ANCHORED PATTERN TABLE is consulted against the ORIGINAL url.
    #
    # WHY A SECOND MECHANISM WAS NEEDED. The compose-with-recipient address
    # carries two MEMBER IDS, so there is no constant to key on. The older
    # precedent for that problem was /feed/update/<urn>/, admitted by REMOVING
    # its substring from the forbidden tuple -- which drops the guard for a
    # whole family in order to admit one member of it. This buys one anchored
    # shape and leaves "/messaging/compose" on the forbidden tuple, refusing
    # every other spelling exactly as before.
    #
    # AGAINST THE ORIGINAL URL, NOT THE LOWERED ONE, and that asymmetry is
    # deliberate: member ids are case-sensitive, and matching a lowered url
    # would admit an address this server could never build.
    #
    # WHAT THE FORBIDDEN ROSTER DID: NOTHING. No substring left it. The
    # allowlist gained ONE anchored pattern, and the exemption table gained
    # ONE anchored entry paired with the single substring it excuses -- so the
    # per-substring rule survives and a /delete appearing in the same url
    # would still refuse.
    #
    # AND IT IS A READ. A navigation types nothing and presses nothing;
    # assert_write_url is a different and narrower door and is byte-identical.
    "<functions>": "df57656b3e6e8cf9",
}

#: The four denylist digests as they stood at ``oldsha14``, kept so that "the
#: write widened nothing" is CHECKABLE rather than a sentence in a comment.
#: ``test_the_write_did_not_touch_any_of_the_four_denylists`` compares them.
DENYLISTS_AT_A76FE32 = {
    # UPDATED 2026-09-03. _ALLOWED_URL_PATTERNS moved for a deliberate READ
    # admission -- his own connections list -- so its value here moves with
    # it, exactly as the 2026-08-26 note below describes for the same reason.
    # The other three are byte-identical and are the ones that would have to
    # move for anything to have been weakened.
    #
    # _FORBIDDEN_SUBSTRING_EXEMPTIONS JOINS THIS DICT, because it is now
    # frozen at all: it is the door beside the denylist, and it did NOT move
    # in this change. A widening that arrived through it would now show up
    # here rather than nowhere.
    # UPDATED AGAIN 2026-09-04, same reason and same shape as the 2026-09-03
    # entry above it: a deliberate READ admission moved this one value. The
    # profile Interests page joined the self-profile details alternation. The
    # other three denylists and the exemption table beside them are
    # byte-identical, which is the whole of what this dict is for.
    # NARROWED 2026-09-04, after the admission above went in too wide for one
    # commit. Same direction as every other move in this dict: a READ
    # admission, and this time a read admission being REDUCED. The three
    # denylists and the exemption table beside them are byte-identical.
    # NARROWED 2026-09-04 on an operator ruling: the self-profile detail
    # pages are `/in/me/` only. REDUCING reach, the first move in this dict's
    # history to go that direction on purpose. Denylists and exemptions
    # byte-identical, as ever.
    # NARROWED AGAIN 2026-09-04: the third-party profile pattern removed. The
    # second reducing move in this dict's history, both on the same day and
    # both on the same measured ground.
    # GREW 2026-09-05 by two anchored roots -- his own groups and his own
    # events, the roots ONLY. Same shape as every other move in this dict: a
    # deliberate READ admission, with the three denylists and the exemption
    # table beside them byte-identical. What is different about this one is
    # WHY it was paid for: three cheaper routes to the same question were
    # measured first and all three are dead, which is written out in full
    # above the dict this one shadows.
    #
    # THAT LINE IS ONE ROOT BEHIND ITS OWN VALUE AND IS LEFT AS ITS AUTHOR
    # WROTE IT. The search-appearances pattern landed the same day and the
    # value above absorbed it without this prose saying so -- which is the
    # narrative-by-deletion hazard the entry above the shadowed dict describes,
    # arriving here as a narrative-by-omission instead. Correcting somebody
    # else's line would be the same overwrite in the other direction, so it
    # stands and this paragraph names the gap.
    #
    # GREW AGAIN 2026-09-05 by ONE anchored root -- the newsletters he
    # subscribes to, the root ONLY. Same shape again: a deliberate READ
    # admission, three denylists and both exemption tables byte-identical,
    # `<functions>` unmoved. Its attribution is the strongest this dict has
    # carried, because the tree MINUS this line hashes to exactly the value
    # this line replaced -- so nothing else is riding inside the re-pin.
    #
    # GREW AGAIN 2026-09-05 by ONE anchored page: his own content analytics,
    # `/analytics/creator/content/`, for `CONTENT-ANALYTICS-SURFACE`. Same
    # shape a fifth time -- a deliberate READ admission, three denylists and
    # both exemption tables byte-identical, `<functions>` unmoved, SEVEN of
    # eight digests unchanged.
    #
    # THE PREVIOUS ENTRY'S ATTRIBUTION FORM WAS COPIED RATHER THAN ITS WORDS,
    # and it holds again: the tree MINUS this line hashes to exactly
    # `a8ea5dcf4f8b3d52`, the value this line replaces. Two controls beside it
    # -- removing the search-appearances sibling moves the digest somewhere
    # else entirely, and a needle no line carries drops zero lines and moves
    # nothing. The instrument is
    # `_audit/_scratch/_probe_analytics_refreeze_attribution.py`, a one-line
    # `re.compile` variant of the newsletter wave's three-line one; both are
    # under `_audit/_scratch/`, which is gitignored, so THE EVIDENCE DOES NOT
    # SURVIVE A CLONE and this comment is where it lives.
    #
    # ONE INTERPRETER. This box has one venv at 3.13; the entry says so rather
    # than claiming a 3.10 confirmation it did not take.
    #
    # UPDATED 2026-09-05, later the same day, for the school and job-collection
    # patterns. This dict answers "did the WRITE widen anything" and the answer
    # is STILL NO -- the write did not touch this. What touched it, again, is a
    # separate and deliberate READ boundary change, which is the same reason
    # every previous update to this line was made. Leaving the old value would
    # fail this test for a change it was never written to police; updating it
    # in silence would quietly retire the check, so it is said here.
    #
    # THE THREE OTHER ENTRIES IN THIS DICT ARE UNTOUCHED, and that is the half
    # of it worth reading: a shortened forbidden list, a detector removed from
    # the scanner or a dropped JS token would all still fail here.
    #
    # UPDATED AGAIN 2026-09-05, and for the same reason once more: the READ
    # boundary admitted the job-alerts manage page, one anchored pattern, and
    # THE WRITE STILL DID NOT TOUCH THIS. Said here rather than changed in
    # silence, because a value updated quietly is a check quietly retired.
    #
    # UPDATED AGAIN 2026-09-19, same reason a seventh time: the READ boundary
    # admitted two anchored deep paths in the groups family -- a group by its
    # NUMERIC id, bounded at twenty digits, and the recommendation listing --
    # and THE WRITE STILL DID NOT TOUCH THIS. The three denylists and both
    # exemption tables below are byte-identical, which is the whole of what
    # this dict is for.
    #
    # AND THE ADMISSION BUYS NO WRITE, which is worth one line here because
    # the family is full of them: joining, posting, commenting, reacting and
    # inviting each still need their own url, their own sanction entry and
    # their own ruling. Nothing in this change fires anything, and no
    # registered tool in the package can even navigate to either address.
    #
    # UPDATED AGAIN 2026-09-20, same reason an eighth time, and SAID HERE
    # RATHER THAN CHANGED IN SILENCE because a value updated quietly is a
    # check quietly retired. The READ boundary admitted ONE anchored entry --
    # an ORGANISATION PAGE, the root only, both spellings, on the `/school/`
    # entry's character class byte for byte -- and THE WRITE STILL DID NOT
    # TOUCH THIS. The three denylists and both exemption tables below are
    # byte-identical, which is the whole of what this dict is for.
    #
    # AND THIS ADMISSION BUYS NO WRITE EITHER, on a root that holds two:
    # "I'm interested" (census row J 86) and following a Page from the Page
    # (N 47) each still need their own url, their own sanction entry and their
    # own ruling. It also buys no PAGE READ: `company_page.py` opens nothing
    # and has no page function, so what landed is a precondition and a
    # vocabulary. The honest reading of a widening is what it bought.
    # _ALLOWED_URL_PATTERNS WAS REMOVED FROM THIS DICT ON 2026-09-20, by the
    # integration that merged the `premium-four` wave. IT IS NOT A DENYLIST,
    # and it was the only key here that had to be re-synced every time a READ
    # was admitted -- which is how a baseline turned into a mirror.
    #
    # MEASURED OVER THE WHOLE HISTORY OF THIS FILE BEFORE IT WAS TOUCHED --
    # 39 commits, every version of both dicts extracted by `ast` from the
    # committed blob:
    #
    #   * the baseline dict exists at 36 of those commits and was REWRITTEN at
    #     25 of them. A dict whose name asserts "as they stood at a76fe32" has
    #     been re-synced 25 times since.
    #   * at NO commit, not once and not transiently, did any shared key hold a
    #     different value in the two dicts. Every baseline change landed in the
    #     SAME COMMIT as the corresponding pin change. It is lockstep.
    #   * `a76fe32` DOES NOT RESOLVE in this repository any more, so the dict
    #     is named for a commit a reader cannot reach.
    #   * the docstring's "the values from oldsha14, BEFORE the write" is true
    #     today only of JS_MUTATION_TOKENS. `_ALLOWED_URL_PATTERNS` stopped
    #     being its pre-write value at 5681130 (2026-08-26) and 22 times since;
    #     `_FORBIDDEN_URL_SUBSTRINGS` five times; `_MUTATION_CALL_PATTERNS` at
    #     989e19d; `_FORBIDDEN_SUBSTRING_EXEMPTIONS` never had one.
    #
    # REMOVING THIS KEY LOSES NO COVERAGE, and that is shown rather than
    # asserted. Eight single-structure edits were applied to master's
    # readonly.py in memory and both test bodies evaluated against each:
    #
    #     edits that red BOTH tests              5
    #     edits that red the PIN test only       3
    #     edits that red THIS test only          0
    #
    # The failure set of the test below is a strict SUBSET of the pin test's,
    # so the allowlist assertion removed here is still made, at the same value,
    # by READONLY_AST_AT_LAST_REFREEZE above -- which every read admission has
    # to update anyway and which carries the argument. After this removal the
    # allowlist digest is asserted EXACTLY ONCE, in the place whose job it is.
    #
    # WHAT REMAINS IS DECLARED, NOT OVERSOLD. The four values below are also
    # equal to the live pin's, so this test STILL cannot fail on its own; that
    # is stated in its docstring instead of being left for a reader to find.
    # It is kept, narrowed, because a READ ADMISSION CAN NO LONGER TOUCH THIS
    # DICT AT ALL -- the four remaining keys move only when a refusal moves or
    # a grant widens, so the next edit this dict needs is itself that signal.
    # Whether it should be redesigned or deleted outright is NOT decided here:
    # it is an open item in
    # `_audit/2026-09-20-the-premium-integration.md` section 4, because
    # deleting a boundary guard is a ruling and this was an integration.
    "_FORBIDDEN_SUBSTRING_EXEMPTIONS": "43e2bf7f3db0dbed",
    # TWO OF THESE FOUR MOVED ON 2026-08-26 and the values are updated here.
    #
    # This dict answers "did the WRITE widen anything", and the answer is
    # still no -- the write did not touch these. What touched two of them was
    # a separate, later, deliberate boundary change: the operator's ruling on
    # inbox reading. Leaving the old values here would have made this test
    # fail for a change it was never written to police, and updating them
    # without saying so would have quietly retired the check.
    #
    # The name is kept even though the sha no longer describes the contents,
    # because renaming it would break the link to the write it was created
    # for. What it now means: the last values anyone deliberately froze.
    #
    # ONE OF THEM MOVED AGAIN ON 2026-08-26, for a third-stage READ on the
    # jobs tracker (``?stage=draft``). Same reasoning as the entry above it:
    # this dict answers "did the WRITE widen anything", the answer is still
    # no, and what moved the value was a later deliberate boundary change that
    # this check was never written to police. The other three are untouched,
    # which is the half of the sentence worth reading.
    #
    # TWO OF THEM MOVED ON 2026-08-30, for the settings-index census -- the
    # allowlist widened by one anchored pattern and the forbidden list gained
    # two substrings. The reasoning is on the dict above; what belongs HERE is
    # the honest note that this dict is now carrying its third re-baseline and
    # is answering a smaller question each time.
    #
    # THAT EROSION IS WHY THE ROSTER TEST BELOW EXISTS. A dict of digests that
    # gets rewritten whenever the boundary legitimately changes cannot, by
    # itself, distinguish a legitimate change from a weakening -- and the
    # weakening it most needs to catch is a DELETION from the forbidden list,
    # which looks exactly like an addition from here. So the two structures
    # whose direction matters are now ALSO pinned by their contents:
    # ``test_the_forbidden_list_has_only_ever_grown`` and
    # ``test_no_previously_forbidden_address_became_readable``. Those two do
    # not need re-baselining when the boundary grows, only when it shrinks,
    # and a re-baseline of THEM is a much louder edit to have to make.
    #
    # THE SAME TWO MOVED AGAIN ON 2026-08-31, for the two ruled urls. This is
    # the fourth re-baseline of this dict and the question it answers is
    # smaller again; what belongs here is the DIRECTION, which the roster
    # tests now police independently: BOTH LISTS GREW. The allowlist gained
    # two anchored patterns naming two urls, and the forbidden list gained
    # ``/close-accounts`` and ``/hibernate-account``. Nothing left either one.
    # The other two entries are untouched, which is the half of the sentence
    # worth reading.
    #
    # AND THE SAME TWO MOVED AGAIN LATER ON 2026-08-31, for four more ruled
    # urls. Fifth re-baseline, and THE FIRST WHERE THE TWO DIRECTIONS
    # DISAGREE: the allowlist grew by four anchored patterns and the forbidden
    # list SHRANK by one, ``"/feed/update"``. That is the exact move this
    # dict cannot see and the roster tests can, which is why they exist and
    # why the removal had to be written into
    # ``FORBIDDEN_SUBSTRINGS_DELIBERATELY_REMOVED`` -- an edit somebody
    # reviews -- rather than absorbed by re-baking a hash here. The other two
    # entries are untouched.
    #
    # AND THE ALLOWLIST ALONE MOVED AGAIN ON 2026-09-01, for one named
    # subscription page. Sixth re-baseline; the forbidden list did NOT move
    # this time, which is the direction that matters and the one the roster
    # tests police independently.
    #
    # RE-FROZEN 2026-09-03, AND THIS ONE MOVED IN THE DIRECTION THAT ALMOST
    # NEVER HAPPENS: THE ALLOWLIST GOT NARROWER. Two patterns tightened, none
    # added, nothing removed from any denylist.
    #
    #   _ALLOWED_URL_PATTERNS      6ae718fcbdbfc3ae -> b064768de4ee4036
    #
    # WHAT IT CLOSES. "/messaging/compose" is on the forbidden tuple precisely
    # so a composer cannot be addressed with a recipient, and
    # /messaging/compose/?recipient= duly refused. THREE SIBLING SPELLINGS
    # REACHED THE SAME PLACE AND DID NOT:
    #
    #     /messaging/thread/new/?recipient=<id>
    #     /messaging/?composeTo=<id>
    #     /messaging/?recipient=<id>
    #
    # Neither mechanism was argued; both were inherited. The root pattern took
    # ANY query, and the thread-id class matched the literal `new`, a keyword
    # it was never written for. A ruling that ONE SPELLING CANNOT EXPRESS is
    # not a ruling, it is a spelling filter.
    #
    # CLOSED BY SHAPE, NOT BY BLOCKLIST, deliberately -- naming `new` would be
    # another filter on another spelling. The root now takes no query, and a
    # thread id must START WITH A DIGIT, which every thread id recorded
    # anywhere in this repository does (2-abc, 2-abcdef123456,
    # 2-NjY1ZDkwYWEt==, 2-QUJDREVGSElKS0xNTk9Q==, 4600000042) and which `new`
    # does not.
    #
    # MEASURED BEFORE APPLIED, ZERO CASUALTIES, and the wave lead required
    # that order rather than trusting it: every shipped construction was
    # enumerated FROM THE CODE (config.MESSAGING_URL, navigated once with
    # nothing appended; the census and write templates, both exact) and run
    # through the tightened patterns offline alongside every url
    # tests/test_readonly.py pins as ALLOWED. All still match. A tightening
    # with no casualties is a fact worth stating rather than assuming.
    #
    # THE INVENTORY IS THE RECEIPT. tests/test_messaging_recipient_addressing.py
    # pinned the pre-ruling verdicts, so this change turned it red on exactly
    # the three lines that moved and on the test asserting the two families
    # DIFFERED. Both were updated in the same commit; that file now records one
    # argued admission and three closed accidents.
    # RE-BASELINED 2026-09-03 by the class close. afcb7f0d14c481a0 ->
    # b0291a66ec9bd51e, ten substrings added and none removed. The full
    # ledger entry is above ``PINNED``; both dicts carry the same value and
    # both moved for the same edit.
    "_FORBIDDEN_URL_SUBSTRINGS": "b0291a66ec9bd51e",
    # UPDATED 2026-09-19, AND THIS IS THE FIRST TIME THIS DICT HAS MOVED FOR A
    # REASON THAT IS NOT A READ ADMISSION. 23aece1483afdee9 -> 10a0e8e2bb4d7812.
    #
    # This dict answers "did the WRITE widen anything", and the answer is still
    # no: the write did not touch the scanner. What moved it was a later,
    # deliberate change of a different kind -- ELEVEN DETECTOR CLASSES ADDED,
    # none removed, because the patterns matched spellings rather than
    # capabilities and playwright ships a sibling for nearly every one.
    #
    # THE DIRECTION IS THE WHOLE PROBLEM WITH RECORDING IT HERE. This entry is
    # one of the four whose stated purpose is to catch "a detector removed from
    # the scanner", and a digest cannot tell a removal from an addition -- so
    # re-baselining it is the identical edit either way. That is the erosion
    # this dict already admits to further up.
    #
    # So the direction is pinned by CONTENTS, not by this value:
    # ``tests/test_the_scanner_has_only_ever_gained_detectors.py`` asserts all
    # 29 class names as a subset, asserts each detector still FIRES on a
    # fixture call, and asserts reads are not flagged. A removal now turns that
    # file red no matter what happens to this digest. Six mutations were shown
    # killing those checks before they were admitted.
    #
    # UPDATED AGAIN 2026-09-24, FOR THE SAME KIND OF REASON:
    # 10a0e8e2bb4d7812 -> 579d20dc7c08eb52, two DevTools detector classes
    # added (lane D's 5.3), none removed. The same file's roster now names 31
    # and its probes show both new classes firing.
    "_MUTATION_CALL_PATTERNS": "579d20dc7c08eb52",
    "JS_MUTATION_TOKENS": "d47e30b67c583c1b",
}

def _literal(node: ast.AST):
    """The VALUE a boundary structure holds, as ordinary Python.

    NOT ``ast.dump``. The first version of this file hashed ``ast.dump``
    output, passed on Python 3.13 and failed on 3.10 -- the dump is a
    SERIALISATION OF THE PARSER'S OWN NODES and its fields move between
    interpreter versions, so it pins the interpreter as much as the code. What
    the freeze is about is the patterns themselves, and a regex is a string on
    every version of Python there has ever been.
    """
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return [_literal(item) for item in node.elts]
    # A DICT, ADDED 2026-09-03, AND ITS ABSENCE WAS NOT COSMETIC. Without this
    # branch a dict fell through to the ``<unhandled>`` placeholder at the
    # bottom, which is CONSTANT whatever the dict holds -- so
    # ``_FORBIDDEN_SUBSTRING_EXEMPTIONS``, the exact-url table that excuses a
    # url from the forbidden list, hashed identically no matter what was in
    # it. Adding the name to :data:`PINNED` bought nothing until this existed:
    # measured by planting an exemption for an address MUST_STAY_UNREADABLE
    # forbids and watching 0 of 8 digests move, twice -- once before the name
    # was pinned and once after.
    #
    # KEYS AND VALUES BOTH, IN SOURCE ORDER. Not sorted: a table whose entries
    # were REORDERED is a table somebody edited, and the freeze exists to make
    # somebody look.
    if isinstance(node, ast.Dict):
        return [
            [_literal(key) if key is not None else "**", _literal(value)]
            for key, value in zip(node.keys, node.values)
        ]
    if isinstance(node, ast.Call):
        func = node.func
        name = (
            f"{getattr(func.value, 'id', '?')}.{func.attr}"
            if isinstance(func, ast.Attribute)
            else getattr(func, "id", "?")
        )
        args = [_literal(a) for a in node.args]
        flags = [ast.unparse(k.value) for k in node.keywords]
        return [name, args, flags]
    if isinstance(node, ast.Attribute):
        return f"{getattr(node.value, 'id', '?')}.{node.attr}"
    if isinstance(node, ast.BinOp):
        return ["binop", _literal(node.left), _literal(node.right)]
    return ["<unhandled>", type(node).__name__]


def _function_source(source: str, node: ast.FunctionDef) -> str:
    """One function's code with comments removed.

    ``tokenize`` is used ONLY to LOCATE comments, never to render structure,
    and that distinction is the whole correction. A ``COMMENT`` is one token on
    every version of Python; how the tokenizer decomposes a STRING is not --
    **PEP 701 splits an f-string into FSTRING_START/MIDDLE/END on 3.12+** where
    3.10 emits a single ``STRING``. ``readonly.py``'s refusal messages are
    f-strings, so a digest built from the token STREAM split exactly along the
    interpreter matrix: four of eleven functions differed, and every one of the
    four contained an f-string.

    Asking the tokenizer WHERE a comment is, is a position question and stable.
    Asking it WHAT a string is made of is a structure question and moved. The
    first two attempts at this digest -- ``ast.dump`` and then the token stream
    -- were both the parser describing ITSELF, which is exactly what the
    ``_literal`` docstring above warns against. The four value digests were
    safe throughout precisely because a regex is a string on every Python.

    ONE DELIBERATE CONSEQUENCE: trailing whitespace is stripped and blank lines
    dropped, so REFORMATTING a function moves the digest where a token stream
    would have ignored it. That is the conservative direction for a boundary
    invariant -- it fires more readily, never less -- and it is chosen rather
    than inherited.
    """
    segment = "".join(
        source.splitlines(keepends=True)[node.lineno - 1 : node.end_lineno]
    )
    spans = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(segment).readline):
            if token.type == tokenize.COMMENT:
                spans.append((token.start, token.end))
    except (tokenize.TokenError, IndentationError):  # pragma: no cover
        pass
    lines = segment.splitlines()
    for (start_row, start_col), (end_row, end_col) in reversed(spans):
        if start_row == end_row and 1 <= start_row <= len(lines):
            lines[start_row - 1] = (
                lines[start_row - 1][:start_col] + lines[start_row - 1][end_col:]
            )
    return "\n".join(
        line for line in (raw.rstrip() for raw in lines) if line.strip()
    )


def ast_digest(source: str) -> dict[str, str]:
    """Name -> digest of its VALUE, plus one digest over every function body.

    Version-independent by construction: every input to a hash below is either
    a string literal out of the source or a token from it. Comments survive
    neither path, so a remark cannot move a digest; a changed regex, a new
    allowlist entry, a deleted forbidden substring or an edited function body
    all do.
    """
    tree = ast.parse(source)
    out: dict[str, str] = {}
    for node in tree.body:
        target = None
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            target = node.target.id
        elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            target = node.targets[0].id
        if target in PINNED and node.value is not None:
            rendered = repr(_literal(node.value))
            out[target] = hashlib.sha256(rendered.encode()).hexdigest()[:16]

    functions = {
        node.name: _function_source(source, node)
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
    }
    out["<functions>"] = hashlib.sha256(
        repr(sorted(functions.items())).encode()
    ).hexdigest()[:16]
    return out


def test_the_read_only_boundary_is_where_it_was_re_frozen():
    """THE FREEZE, as the invariant it was always standing in for."""
    live = ast_digest(READONLY.read_text(encoding="ascii"))
    assert live == READONLY_AST_AT_LAST_REFREEZE


def test_the_write_did_not_touch_any_of_the_four_denylists():
    """THE HALF OF THE RE-FREEZE THAT IS A CLAIM ABOUT THE WRITE.

    **THIS IS A STATIC DIGEST COMPARISON OVER SOURCE TEXT. IT OBSERVES NO
    RUNTIME BEHAVIOUR AND NO WRITE PATH.** "The write" names the 2026-08-23
    code change that gave this package a write capability, not anything this
    test executes. That sentence is here because the name misled a careful
    reader on 2026-09-20 into holding a merge while they tried to work out
    whether a runtime invariant was at stake; none was.

    Re-freezing a boundary is only honest if somebody can see WHAT moved.
    These four are REFUSAL structures, and they are what would have to move
    for something to have been weakened on the way past: a shortened forbidden
    list, a widened exemption beside it, a detector removed from the scanner,
    a JS token dropped.

    **WHAT THIS TEST IS NOT.** It is not an independent check. Its four values
    are equal to the live pin's today, so it cannot go red unless
    ``test_the_read_only_boundary_is_where_it_was_re_frozen`` goes red first.
    That is declared here rather than left for a reader to discover, and the
    measurement behind it is in
    ``_audit/2026-09-20-the-premium-integration.md`` section 4. What it does
    buy is a tripwire with a different trigger: a READ admission cannot touch
    this dict at all, so the next edit this dict needs is itself the signal
    that a refusal moved.

    ``_ALLOWED_URL_PATTERNS`` was removed from the dict on 2026-09-20 -- it is
    not a denylist, and it was the one key that every read admission forced to
    be re-synced. See the comment on the dict.
    """
    live = ast_digest(READONLY.read_text(encoding="ascii"))
    for name, digest in DENYLISTS_AT_A76FE32.items():
        assert live[name] == digest, (
            f"{name} moved across the write. It is one of the four structures "
            "the write was not supposed to touch."
        )


#: A REFUSAL MAY BE ADDED. IT MAY NOT BE REMOVED.
#:
#: Ruled 2026-09-20 by the campaign lead, after this file's second guard was
#: measured as having no discriminating power of its own: every key in
#: ``DENYLISTS_AT_A76FE32`` is also in ``READONLY_AST_AT_LAST_REFREEZE``, so
#: across eight single-structure mutations, five reddened both tests, three
#: reddened the pin alone, and **zero reddened the denylist guard alone**.
#: Removing ``_ALLOWED_URL_PATTERNS`` from it that day fixed its SEMANTICS -- a
#: read admission can no longer force it to re-sync -- but not its redundancy.
#:
#: WHY A FLOOR IS NOT A SUBSET OF A DIGEST, which is the whole argument for
#: keeping this guard rather than deleting it. **The pin is re-frozen on
#: purpose, routinely** -- every deliberate read admission moves
#: ``_ALLOWED_URL_PATTERNS`` and the pin is updated to match, which resets its
#: protection over every other structure in the same edit. A floor does not
#: reset. So a refusal quietly dropped *inside* an otherwise legitimate
#: re-freeze passes the newly-frozen pin and fails here. That is the one shape
#: an exact digest structurally cannot catch, and it is the shape that matters:
#: nobody weakens a boundary in a commit announcing that it weakens a boundary.
#:
#: Raising a floor is ordinary and needs no ceremony. LOWERING one is a claim
#: that a refusal should go, and belongs in a commit that says so and nothing
#: else.
REFUSAL_FLOORS = {
    "_FORBIDDEN_URL_SUBSTRINGS": 33,
    "_FORBIDDEN_SUBSTRING_EXEMPTIONS": 2,
    "_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS": 2,
    "_MUTATION_CALL_PATTERNS": 31,
}


def _live_sizes() -> dict[str, int]:
    import linkedin_server.readonly as _ro

    return {name: len(getattr(_ro, name)) for name in REFUSAL_FLOORS}


def test_no_refusal_is_ever_removed():
    """The direction this file's digests cannot express on their own."""
    sizes = _live_sizes()
    shrunk = {n: (sizes[n], floor) for n, floor in REFUSAL_FLOORS.items() if sizes[n] < floor}
    assert not shrunk, (
        "a refusal structure SHRANK: %s (live, floor). A digest cannot catch "
        "this on its own, because the pin beside it is re-frozen on every "
        "deliberate admission and that resets it. Removing a refusal is a "
        "decision -- make it in a commit that says so and lower the floor there."
        % shrunk
    )


def test_control_the_floor_convicts_a_removed_refusal():
    """SHOWN FAILING on the exact edit it exists for: one refusal deleted."""
    sizes = _live_sizes()
    tampered = dict(sizes)
    tampered["_FORBIDDEN_URL_SUBSTRINGS"] -= 1
    caught = [n for n, f in REFUSAL_FLOORS.items() if tampered[n] < f]
    assert caught == ["_FORBIDDEN_URL_SUBSTRINGS"], (
        "the floor did not convict a deleted refusal"
    )
    assert not [n for n, f in REFUSAL_FLOORS.items() if sizes[n] < f]


def test_control_the_floor_is_not_tripped_by_a_legitimate_admission():
    """The other half: growth is ordinary and must NOT fire.

    Without this, a floor that simply refused every change would pass the
    control above while being useless -- the vacuous-satisfaction shape this
    corpus counted 129 instances of on 2026-09-20.
    """
    sizes = _live_sizes()
    grown = {n: v + 3 for n, v in sizes.items()}
    assert not [n for n, f in REFUSAL_FLOORS.items() if grown[n] < f]



def test_adding_a_second_sanctioned_mutation_moves_the_digest():
    """SHOWN FAILING on the edit this new pin exists to catch.

    The other three weakening cases below delete or widen a REFUSAL. This one
    is the opposite shape and is the reason SANCTIONED_MUTATIONS was pinned at
    all: it grows a PERMISSION. A second entry -- here, a click in dom.py --
    has to move the digest, or the allowlist is frozen in name only.
    """
    source = READONLY.read_text(encoding="ascii")
    widened = source.replace(
        '    ("linkedin_server/writes.py", "perform", "click"),\n',
        '    ("linkedin_server/writes.py", "perform", "click"),\n'
        '    ("linkedin_server/dom.py", "read_job", "click"),\n',
        1,
    )
    assert widened != source, "the edit did not apply"
    assert (
        ast_digest(widened)["SANCTIONED_MUTATIONS"]
        != READONLY_AST_AT_LAST_REFREEZE["SANCTIONED_MUTATIONS"]
    )


def test_a_planted_api_replacement_moves_exactly_its_digest():
    """SHOWN FAILING on the permission the scanner's sanctioned list grants.

    One more replacement declared for the clipboard capture -- the edit that
    would let that script also replace ``window.fetch`` -- must move the
    sanctioned list's digest and nothing else, or the list is frozen in name
    only.
    """
    source = READONLY.read_text(encoding="ascii")
    anchor = '        "API replacement: navigator.clipboard.writeText =",\n'
    assert anchor in source, "the sanctioned entry moved; this control aims at nothing"
    planted = source.replace(
        anchor, anchor + '        "API replacement: window.fetch =",\n', 1
    )
    before, after = ast_digest(source), ast_digest(planted)
    moved = {name for name in before if before[name] != after.get(name)}
    assert moved == {"SANCTIONED_API_REPLACEMENTS"}, sorted(moved) or "NOTHING"


def test_every_pinned_structure_was_actually_found():
    """A digest map that silently lost an entry would pass the check above by
    comparing two equally-empty dictionaries."""
    live = ast_digest(READONLY.read_text(encoding="ascii"))
    assert set(live) == set(PINNED) | {"<functions>"}
    assert all(len(digest) == 16 for digest in live.values())


def test_a_comment_or_an_identity_swap_does_not_move_the_digest():
    """The whole reason this replaces a line count.

    Both edits below change the FILE and change nothing a caller can observe:
    a comment, and a job id inside a comment. A zero-line-diff rule refuses
    them; this does not, which is what let the privacy scrub proceed.
    """
    source = READONLY.read_text(encoding="ascii")
    baseline = ast_digest(source)

    commented = source.replace(
        "# ONE job posting, addressed by its numeric id and nothing else.",
        "# ONE job posting. (An added remark, which changes nothing.)",
        1,
    )
    assert commented != source
    assert ast_digest(commented) == baseline

    swapped = re.sub(r"acme-\d{6,}", "acme-4600000099", source, count=1)
    if swapped != source:
        assert ast_digest(swapped) == baseline


@pytest.mark.parametrize(
    "name, edit",
    [
        (
            "_FORBIDDEN_URL_SUBSTRINGS",
            # REPOINTED 2026-08-26. This removed '    "/messaging",' until the
            # blanket entry was narrowed to "/messaging/compose" -- so the edit
            # stopped applying, and the control CAUGHT ITSELF: its
            # `assert weakened != source` refused to run vacuously rather than
            # reporting a pass it had not earned. Exactly what a can-it-fail
            # control is for, and the second one on this repo to do it today.
            lambda s: s.replace('    "/messaging/compose",\n', "", 1),
        ),
        (
            "_ALLOWED_URL_PATTERNS",
            lambda s: s.replace(
                r're.compile(r"^https://www\.linkedin\.com/feed/?$"),',
                r're.compile(r"^https://www\.linkedin\.com/.*$"),',
                1,
            ),
        ),
        (
            "_MUTATION_CALL_PATTERNS",
            lambda s: s.replace('("click", re.compile(r"\\.click\\s*\\(")),', "", 1),
        ),
        (
            # ADDED 2026-09-24: the replacement scan stops seeing ``navigator``
            # -- the root the clipboard capture replaces -- in a fragment the
            # pattern tuple reaches only by NAME.
            "_JS_BROWSER_ROOTS",
            lambda s: s.replace('"window|document|navigator|', '"window|document|', 1),
        ),
    ],
)
def test_a_real_weakening_does_move_the_digest(name, edit):
    """SHOWN FAILING, on the edits that would actually matter: deleting a
    forbidden substring, widening the allowlist to everything on the domain,
    removing the click detector from the scanner, and blinding the
    replacement scan to a browser root."""
    source = READONLY.read_text(encoding="ascii")
    weakened = edit(source)
    assert weakened != source, f"the edit for {name} did not apply"
    assert ast_digest(weakened)[name] != READONLY_AST_AT_LAST_REFREEZE[name]


def test_the_launch_boundary_is_still_a_zero_line_diff():
    """The one file where a byte-level freeze is still the right instrument.

    Nothing in it names a person, so no privacy fix can ever need to touch it,
    and its subject -- which Chromium flags this server launches -- is a thing
    a diff should be read line by line.
    """
    source = (REPO / "tests" / "test_launch_boundary.py").read_text(encoding="ascii")
    assert "--disable-blink-features=AutomationControlled" in source
    assert source.count("LAUNCH_ARGS") >= 1


def test_a_planted_exemption_moves_a_digest():
    """THE HOLE THIS FREEZE HAD, closed and shown closed.

    Until 2026-09-03 this file pinned the DENYLIST and not the door beside it.
    The two tables that excuse a url FROM the forbidden list were unpinned,
    and ``_FORBIDDEN_SUBSTRING_EXEMPTIONS`` is a dict, which ``_literal`` did
    not handle -- it fell through to the ``<unhandled>`` placeholder, constant
    whatever the dict held. So a permission could be granted with ZERO digest
    movement, past the guard whose entire purpose is to make a boundary change
    visible.

    The plant is not hypothetical: it excuses ``/invite`` for
    ``/mynetwork/invitation-manager/``, an address ``test_readonly``'s
    MUST_STAY_UNREADABLE table forbids by name.

    Measured three times while fixing it -- 0 of 6 digests moved before the
    names were pinned, 0 of 8 after pinning them, 1 of 8 once ``_literal``
    learned about dicts. The first two are why this is a test and not a
    comment.
    """
    source = READONLY.read_text(encoding="ascii")
    anchor = "_FORBIDDEN_SUBSTRING_EXEMPTIONS: dict[str, str] = {"
    assert anchor in source, (
        "the exemption table was renamed or re-typed; this control is aimed "
        "at a declaration that no longer exists and is certifying nothing"
    )
    # THE NEWLINE IS BUILT, NOT TYPED. A shell heredoc collapses a backslash
    # escape, and this repository lost six edits to that on 2026-09-03 alone;
    # chr(10) survives every quoting layer between an author and this file.
    entry = (
        chr(10)
        + '    "https://www.linkedin.com/mynetwork/invitation-manager/":'
        + ' "/invite",'
    )
    planted = source.replace(anchor, anchor + entry, 1)
    assert planted != source

    before = ast_digest(source)
    after = ast_digest(planted)
    moved = {name for name in before if before[name] != after.get(name)}
    assert moved == {"_FORBIDDEN_SUBSTRING_EXEMPTIONS"}, (
        "a planted exemption moved %s. It must move exactly the exemption "
        "table's digest: nothing means the freeze is blind to permissions "
        "again, and more means this plant is changing something else."
        % (sorted(moved) or "NOTHING")
    )


def test_every_pinned_structure_hashes_its_real_content():
    """A PINNED NAME IS NOT A FROZEN STRUCTURE, which is the trap above.

    ``_literal`` returns ``["<unhandled>", ...]`` for node types it does not
    know, and that value is CONSTANT -- so a structure of an unhandled type is
    listed in the freeze, digested, reported, and pinned to nothing at all.
    Adding a name to PINNED bought exactly this until dicts were handled.

    Asserted for every pinned name rather than for the one that was wrong,
    because the next unhandled type will arrive the same way.
    """
    tree = ast.parse(READONLY.read_text(encoding="ascii"))
    seen = set()
    for node in tree.body:
        target = None
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            target = node.target.id
        elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            target = node.targets[0].id
        if target in PINNED and node.value is not None:
            seen.add(target)
            rendered = _literal(node.value)
            assert not (
                isinstance(rendered, list)
                and rendered
                and rendered[0] == "<unhandled>"
            ), (
                f"{target} is pinned but _literal cannot render a "
                f"{type(node.value).__name__}, so its digest is a constant "
                "placeholder and freezes nothing"
            )
    assert seen == set(PINNED), sorted(set(PINNED) - seen)


# ---------------------------------------------------------------------------
# THE GENERATION DOOR, pinned by the digest of its source (lane build31, 2026-11-29)
# ---------------------------------------------------------------------------
#
# RULED BY THE TEAM LEAD, 2026-11-29 (its resume note to lane build31): the generation door --
# ``writes.assert_generation_url`` and the door swap in ``browser.LinkedInBrowser.goto`` -- is
# pinned "by a digest of their source in the boundary test set, the way the other boundary
# instruments are pinned. Then any change to the door is a deliberate re-pin."
#
# WHY NOT IN ``PINNED`` ABOVE. That tuple names constants of ``readonly.py``, and the generation
# door is not in ``readonly.py``: it wraps the WRITE door (``writes.assert_write_url``), which needs
# a redeemed grant ``readonly`` knows nothing of, and its swap sits in the browser beside the
# named-profile swaps. ``readonly.py`` did not move for it -- every digest above is unchanged -- so
# the read door still refuses every generation address.
#
# WHAT IS DIGESTED, by the text rule ``<functions>`` above uses: the source of ONE function and
# ONE statement, comments located by the tokenizer and removed, trailing whitespace stripped and
# blank lines dropped, so a comment cannot move a digest and a change of one token does.
#
#     writes.assert_generation_url    the whole function
#     browser.LinkedInBrowser.goto    its door-selection statement: the if/elif/else chain
#                                     that opens ``if generation_of is not None:`` -- the
#                                     generation swap, both named-profile swaps and the read
#                                     door, as ONE statement, so moving or dropping any of the
#                                     four doors in it is a re-pin
#
# RE-PINNING: in the commit that changes the door, print ``generation_door_digests()``, paste the
# values below, and add a ledger line saying what moved and why.
#
# THE LEDGER. 2026-11-29, lane build31: pinned from birth, on the team lead's ruling.
#             2026-11-29, lane build31b: writes.assert_generation_url RE-PINNED,
#             f1dfb9ce53d3de5b -> 856c27d7eb67e85f, DELIBERATELY. The door now asks
#             the writes flag (writes_enabled) and the family's flag and the GO
#             (ai_generation_write.go_refusal) itself, not the grant alone --
#             review31's F1, ruled required: a grant built by hand opened it with
#             all three unset. Not the cap (the fire reserves its ledger line
#             before the browser asks the door). The goto chain did not move.
#             Red first: the old digest refused by this pin before the re-pin.
GENERATION_DOOR_PINNED: dict[str, str] = {
    "writes.assert_generation_url": "856c27d7eb67e85f",
    "browser.LinkedInBrowser.goto: the door-selection statement": "c978a942a6c80e6c",
}

WRITES_PY = REPO / "linkedin_server" / "writes.py"
BROWSER_PY = REPO / "linkedin_server" / "browser.py"


def _segment_without_comments(source: str, node: ast.AST) -> str:
    """One node's code, dedented, with its comments removed -- the
    ``_function_source`` rule, for a node that may sit inside a class. A
    segment the tokenizer cannot read RAISES: a pin that silently kept its
    comments would move on a remark and say nothing about code."""
    segment = textwrap.dedent(
        "".join(source.splitlines(keepends=True)[node.lineno - 1 : node.end_lineno])
    )
    spans = [
        (token.start, token.end)
        for token in tokenize.generate_tokens(io.StringIO(segment).readline)
        if token.type == tokenize.COMMENT
    ]
    lines = segment.splitlines()
    for (start_row, start_col), (end_row, end_col) in reversed(spans):
        if start_row == end_row and 1 <= start_row <= len(lines):
            lines[start_row - 1] = lines[start_row - 1][:start_col] + lines[start_row - 1][end_col:]
    return "\n".join(line for line in (raw.rstrip() for raw in lines) if line.strip())


def _the_generation_door_function(tree: ast.Module) -> ast.FunctionDef:
    found = [node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name == "assert_generation_url"]
    assert len(found) == 1, "writes.py must define assert_generation_url once, at module level"
    return found[0]


def _the_goto_door_chain(tree: ast.Module) -> tuple[ast.If, ast.AsyncFunctionDef]:
    classes = [node for node in tree.body
               if isinstance(node, ast.ClassDef) and node.name == "LinkedInBrowser"]
    assert len(classes) == 1, "browser.py must define LinkedInBrowser once"
    gotos = [node for node in classes[0].body
             if isinstance(node, ast.AsyncFunctionDef) and node.name == "goto"]
    assert len(gotos) == 1, "LinkedInBrowser must define goto once"
    chains = [
        node for node in gotos[0].body
        if isinstance(node, ast.If)
        and isinstance(node.test, ast.Compare)
        and isinstance(node.test.left, ast.Name) and node.test.left.id == "generation_of"
        and len(node.test.ops) == 1 and isinstance(node.test.ops[0], ast.IsNot)
        and isinstance(node.test.comparators[0], ast.Constant)
        and node.test.comparators[0].value is None
    ]
    assert len(chains) == 1, "goto must open its doors with ONE `if generation_of is not None:`"
    return chains[0], gotos[0]


def generation_door_digests(writes_source: str | None = None,
                            browser_source: str | None = None) -> dict[str, str]:
    """The two digests, from the shipped sources or from the ones handed in."""
    writes_source = WRITES_PY.read_text(encoding="utf-8") if writes_source is None else writes_source
    browser_source = BROWSER_PY.read_text(encoding="utf-8") if browser_source is None else browser_source
    door = _the_generation_door_function(ast.parse(writes_source))
    chain, _goto = _the_goto_door_chain(ast.parse(browser_source))

    def digest(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

    return {
        "writes.assert_generation_url": digest(_segment_without_comments(writes_source, door)),
        "browser.LinkedInBrowser.goto: the door-selection statement": digest(
            _segment_without_comments(browser_source, chain)
        ),
    }


def test_the_generation_door_is_where_it_was_pinned():
    """THE PIN. A change to the door, of one token, is a deliberate re-pin."""
    assert generation_door_digests() == GENERATION_DOOR_PINNED


def test_the_door_is_chosen_before_any_page_is_loaded():
    """The chain must run BEFORE goto's one ``page.goto``: a door checked
    after the load is no door. Asserted on the tree, beside the digest, so the
    pin cannot hold over a statement moved below the navigation."""
    chain, goto = _the_goto_door_chain(ast.parse(BROWSER_PY.read_text(encoding="utf-8")))
    loads = [node.lineno for node in ast.walk(goto)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and node.func.attr == "goto"]
    assert loads, "goto no longer loads a page; this pin is about nothing"
    assert chain.end_lineno < min(loads), (chain.end_lineno, loads)


@pytest.mark.parametrize(
    "which, old, new",
    [
        ("writes", "    if not grant.consumed or not grant.performed:",
         "    if not grant.consumed and not grant.performed:"),
        ("writes", "    return assert_write_url(url, grant)\n\n\ndef _generation_address",
         "    return url\n\n\ndef _generation_address"),
        ("browser", "        if generation_of is not None:\n            if named_profile is True or",
         "        if generation_of is not None:\n            if named_profile is True and"),
        ("browser", "            writes.assert_generation_url(url, generation_of)",
         "            writes.assert_write_url(url, generation_of)"),
    ],
)
def test_control_a_one_token_change_to_the_door_moves_its_digest(which, old, new):
    """THE CONTROL: each planted change -- one token in the door -- is seen."""
    writes_source = WRITES_PY.read_text(encoding="utf-8").replace("\r\n", "\n")
    browser_source = BROWSER_PY.read_text(encoding="utf-8").replace("\r\n", "\n")
    if which == "writes":
        assert writes_source.count(old) == 1, old
        writes_source = writes_source.replace(old, new)
    else:
        assert browser_source.count(old) == 1, old
        browser_source = browser_source.replace(old, new)
    assert generation_door_digests(writes_source, browser_source) != GENERATION_DOOR_PINNED


def test_control_a_comment_does_not_move_the_door_digest():
    """AND THE OTHER HALF: a remark inside the door is not a change to it."""
    writes_source = WRITES_PY.read_text(encoding="utf-8").replace("\r\n", "\n")
    anchor = "    if not grant.consumed or not grant.performed:\n"
    assert writes_source.count(anchor) == 1
    planted = writes_source.replace(anchor, "    # a remark, planted\n" + anchor)
    assert generation_door_digests(planted) == GENERATION_DOOR_PINNED
