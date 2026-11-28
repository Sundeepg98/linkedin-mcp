"""The read-only invariant, written down as something that can fail.

"Read-only by design" is a claim. This module is the executable version of it,
in four parts:

1. **A navigation allowlist.** :func:`assert_read_url` is the only door to
   ``page.goto``. Every url this server may open is enumerated below as a
   pattern. A keyword the operator types cannot become a navigation to an
   action url, because the built url has to match one of these first.

   **THIS ALLOWLIST IS NAVIGATION-ONLY, AND THAT IS A SCOPE RATHER THAN AN
   OVERSIGHT.** Stated here explicitly on 2026-08-24 because the sentence
   above is exact and reads as broader than it is: "the only door to
   ``page.goto``" is a claim about NAVIGATIONS, and a request issued with
   ``page.request.get`` is not one. It never reaches this function.

   There is exactly one such request in the package -- ``auth.py`` asks
   ``config.ME_API`` whether the session is live, because a page load cannot
   answer that honestly -- and **it would be REFUSED by this allowlist if this
   allowlist were consulted**: ``is_read_url(ME_API)`` is ``False``. Nothing is
   wrong with the request. It is one hardcoded module constant, GET only, with
   no url a caller can influence. What was wrong until this paragraph existed
   is that a reader of this module had no way to know the path was there.

   It is covered instead by an ENUMERATION rather than by a pattern:
   ``tests/test_api_call_sites.py`` walks the package's syntax tree, pins the
   set of direct HTTP call sites to that one entry -- with its first argument
   pinned AS SOURCE TEXT -- and fails if a second appears or this one moves.
   ``linkedin_server_info`` reports it as ``direct_api_reads``.

   **Why the path was not simply added to the patterns below.** Doing that
   would move a frozen boundary structure and fire the AST invariant in
   ``tests/test_readonly_boundary_invariant.py``, in order to authorise a
   constant nobody can redirect -- buying a widened allowlist to solve a
   problem that is really a documentation gap. A boundary that states its own
   edge is worth more than one that implies a coverage it does not have.

2. **A source scanner.** :func:`scan_source_for_mutations` greps this package
   for the Playwright calls that could change something -- clicking, typing,
   submitting, non-GET requests. ``tests/test_readonly.py`` runs it over every
   module in the package AND over a deliberately bad sample, so the check is
   shown catching something rather than merely passing.

   Since 2026-08-23 the package has contained mutating calls, and the scanner
   still reports every one of them. **THE COUNT IS NOT WRITTEN HERE. Read
   :data:`SANCTIONED_MUTATIONS`.**

   This sentence said "exactly ONE" for weeks and then, on the morning it was
   corrected, said "FIVE as of 2026-09-19" -- true for about three hours and
   stale by lunchtime, because the disclosing-press ruling added two entries
   that afternoon. **THE SECOND VERSION WAS WRITTEN BY THE PERSON FIXING THE
   FIRST**, which is the whole argument for carrying no number at all: a count
   in prose beside a list it cannot read goes stale in silence, and knowing
   that does not stop you writing one.
   ``test_the_stated_guarantee_matches_the_sanctioned_list`` now asserts the
   two agree. What changed in 2026-08-23 is not the SCANNER but the POLICY
   applied to what it finds: :data:`SANCTIONED_MUTATIONS` enumerates, by
   ``(path, function, kind)``, the calls that are permitted, and
   :func:`partition_mutation_hits` splits a scan into the sanctioned and the
   rest. The measurement was deliberately left exact -- a scanner taught to
   stop seeing ``page.click`` is worth nothing, and the whole value of this
   one is that its finding is unconditional and its ALLOWLIST is the thing a
   reviewer reads.

3. **A verb list.** :data:`WRITE_VERBS` is what the tool-surface test uses to
   assert that no tool name or docstring implies a mutation.

4. **A launch boundary.** :func:`assert_launch_flags_permitted` and
   :func:`scan_source_for_evasion` hold the line on HOW the browser is
   started: two sanctioned Chromium flags, and no anti-detection library
   pulled in through the back door. ``browser.py`` runs the first of those
   before every launch, so it binds at runtime and not only in the tests.

WHAT THIS MODULE GUARANTEED UNTIL 2026-08-23, AND WHAT IT GUARANTEES NOW.
The old sentence was: *this server has no code path that clicks, types,
submits a form, or issues a non-GET request.* It was true, it was proven here
rather than asserted, and IT IS NO LONGER TRUE. Leaving it in place would have
made this module the first thing a reader trusts and the first thing that
lies to them.

What is true now, and is what the four parts above enforce:

* This server can open a fixed set of LinkedIn's own read pages in the
  operator's browser and read what rendered.
* Every call it contains that can change anything on LinkedIn is named in
  :data:`SANCTIONED_MUTATIONS`, and **that list is the count** -- read it
  rather than a number written here. None of them runs unless a per-process
  flag is set, a human has read a confirm gate built from a live read, and a
  single-use grant is redeemed against it. See ``writes.py``.

  **THIS BULLET SAID "EXACTLY TWO ... BOTH INSIDE writes.perform" UNTIL
  2026-09-19, AND IT WAS WRONG IN BOTH HALVES** -- it undercounted the list
  and it named one home for entries that live in several. A dropdown choice
  and a FILE UPLOAD were permitted while that sentence named neither, and a
  READ-path click in ``dom.activate_messaging_filter`` sat outside the
  function it claimed held everything.

  **THE CORRECTED VERSION IS NOT A BETTER NUMBER**, deliberately. Every count
  written here has gone stale, including the one written by the wave fixing
  the previous one. Read the list.

  **Nothing tested the prose against the list**, which is why it drifted
  through three separate widenings without anyone noticing. The list could not
  rot -- ``test_every_sanctioned_entry_is_actually_present`` asserts it in both
  directions -- but the sentence a reader actually reads could, and did. This
  module warns about exactly that failure nine lines below, in its own words:
  *enumerating what this server does not do, without naming the things it
  does, is how a true list misleads.*

  The fix is not a better number. It is that the number is gone from the prose
  and ``test_the_stated_guarantee_matches_the_sanctioned_list`` now fails if
  one reappears here without matching the list.
* **IT TYPES, AND THIS SENTENCE SAID IT DID NOT UNTIL 2026-09-01.** The old
  text read *"It still types nothing, submits no form, issues no non-GET
  request"*, and the first clause is now false. It is corrected rather than
  quietly dropped, because a reader who remembers the old guarantee needs to
  meet the change here rather than infer it from a list that grew.

  WHAT THE TYPING IS, exactly: ONE ``page.fill``, draining a queue at a single
  call site, whose text is a slice of the GRANT's canonical target -- the
  string the preview printed and the token was minted against. This server
  does not COMPOSE text; it types back what a caller supplied and a human
  approved verbatim. And a fill is not a send: the act that reaches LinkedIn
  is the click after it, gated on a measured transition.
* It still submits no form, issues no non-GET request, and reaches LinkedIn as
  the ordinary Chrome it is. Read that list as what it says: "no non-GET
  request" is not "no request outside the allowlist". One GET goes to
  ``ME_API`` without passing :func:`assert_read_url` -- see part 1 -- and
  enumerating what this server does not do, without naming the things it
  does, is how a true list misleads.

The list in :data:`SANCTIONED_MUTATIONS` is the whole of the difference, which
is why it is short and why widening it is a test failure rather than a
judgement call.
"""

from __future__ import annotations

import ast
import re
from typing import Iterable, Optional
from urllib.parse import unquote

from linkedin_server.errors import WriteAttemptError

# ---------------------------------------------------------------------------
# 1. Navigation allowlist
# ---------------------------------------------------------------------------

#: Every url this server is permitted to open, as an anchored pattern.
#: Query strings are allowed only where a read surface genuinely needs them
#: (job search filters, the saved/applied card type).
_ALLOWED_URL_PATTERNS: tuple[re.Pattern[str], ...] = (
    # HIS OWN MESSAGE SURFACE, added 2026-08-26 on the operator's ruling.
    #
    # Both forms are here deliberately. Asking for the first lands on the
    # second: LinkedIn redirects /messaging/ into one specific conversation
    # thread of its own choosing, measured twice. Listing only the first would
    # have meant the server routinely sitting on a url its own allowlist does
    # not cover -- true today because the landed url is not re-checked, and a
    # trap the moment anybody adds that check.
    #
    # SENDING IS STILL IMPOSSIBLE: /messaging/compose remains on the forbidden
    # substring list, which is checked BEFORE this one.
    # TIGHTENED 2026-09-03, ON THE WAVE LEAD'S RULING, AND MEASURED FIRST.
    #
    # THE DEFECT. `"/messaging/compose"` is on the forbidden tuple precisely so
    # that a composer cannot be addressed with a recipient, and
    # `/messaging/compose/?recipient=` duly refuses. THREE SIBLING SPELLINGS
    # REACHED THE SAME PLACE AND DID NOT:
    #
    #     /messaging/thread/new/?recipient=<id>
    #     /messaging/?composeTo=<id>
    #     /messaging/?recipient=<id>
    #
    # **A ruling that one spelling cannot express is not a ruling, it is a
    # spelling filter.** Neither mechanism was argued; both were inherited. The
    # root pattern admitted ANY query, which is over-broad whatever the query
    # says, and the thread-id class matched the literal `new` -- a keyword it
    # was never written for.
    #
    # THE ROOT TAKES NO QUERY. Measured from the code rather than from memory:
    # `config.MESSAGING_URL` is the only construction of this address and it is
    # navigated ONCE, at `server.py`'s messaging reader, with nothing appended.
    # The query group protected a landed-url re-check that does not exist -- and
    # the landed url, which LinkedIn redirects into a conversation, is covered
    # by the thread pattern below, which keeps its query.
    #
    # A THREAD ID STARTS WITH A DIGIT. That is a SHAPE, deliberately, rather
    # than a blocklist naming `new` -- a filter on one spelling is what got us
    # here. Every thread id recorded anywhere in this repository starts with a
    # digit: `2-abc`, `2-abcdef123456`, `2-NjY1ZDkwYWEt==`,
    # `2-QUJDREVGSElKS0xNTk9Q==`, `4600000042`. `new` is a word.
    #
    # MEASURED BEFORE APPLIED, WITH ZERO CASUALTIES, and that is a fact worth
    # stating rather than assuming: every shipped construction and every url
    # `tests/test_readonly.py` pins as ALLOWED still matches, and all three gap
    # spellings now refuse.
    re.compile(r"^https://www\.linkedin\.com/messaging/?$"),
    re.compile(
        r"^https://www\.linkedin\.com/messaging/thread/"
        r"[0-9][A-Za-z0-9%\-_=]*/?(\?[^#]*)?$"
    ),
    # Own profile views (Premium analytics view, and the classic one).
    re.compile(r"^https://www\.linkedin\.com/analytics/profile-views/?(\?[^#]*)?$"),
    re.compile(r"^https://www\.linkedin\.com/me/profile-views/?(\?[^#]*)?$"),
    # HIS OWN SEARCH APPEARANCES. Added 2026-09-05. The sibling of the two
    # lines above: same analytics tree, same account scope, and the same
    # class of instrument -- it reads the RECEIVING end of a signal other
    # people emit at him, which is what makes it his to read.
    #
    # IT CANNOT ADDRESS ANYBODY ELSE, AND THAT IS STRUCTURAL RATHER THAN
    # PROMISED. This address carries NO member segment of any kind. There is
    # no slug, no id, no ``/in/`` -- the account is chosen by the session
    # cookie and by nothing in the string. So the constraint the intro-editor
    # entry below has to buy with the ``/in/me/`` spelling is free here: the
    # generalisation that entry forbids -- a pattern that can name a member --
    # is not expressible at this address. The reason it forbids it holds all
    # the same and is why this is anchored at all: ``linkedin_who_viewed_me``
    # has MEASURED that loading a third party's page leaves them a durable
    # record, so no pattern on this list may be able to reach one.
    #
    # ANCHORED WITH NO QUERY GROUP, unlike the two profile-views lines above.
    # Those predate the discipline; this entry is written under it. ``dom``
    # builds this url from one module constant with nothing appended, so
    # there is no query to preserve, and a pattern that accepts one is a
    # pattern that accepts whatever a caller appends. The landed url is never
    # re-checked (see the messaging note above), so a redirect that adds
    # LinkedIn's own tracking parameters is not refused by this.
    #
    # WHAT IS DELIBERATELY NOT HERE, because the obvious later "fix" is to
    # reach for one of them:
    #
    # * ``/me/search-appearances/``. The profile-views pair lists both
    #   spellings, so the symmetric thing would be to list both here. NO
    #   MEASUREMENT SAYS LINKEDIN SERVES IT. The profile-views pair earned
    #   its second line by being opened; this would be a guess wearing a
    #   precedent's clothes, and an allowlist should permit what is opened
    #   rather than what is plausible. If the live read finds the analytics
    #   address does not serve, that is a second deliberate edit here.
    # * ``/analytics/`` and every other page under it. The tree root and
    #   ``/analytics/creator/`` were both measured REFUSED before this line
    #   was written and are both still refused after it. One named page at a
    #   time, never the family, never a wildcard -- the settings ruling's
    #   words, applied to the tree next door.
    #
    # AND IT IS NOT THE OTHER SEARCH SURFACE. ``/search/results/people/`` is
    # the act this reading exists to inform, it is NOT admitted by this line
    # (measured: still REFUSED-NO-PATTERN after the edit), and the gate in
    # ``_audit/2026-08-30-linkedin-nine.md`` forbids using one load of that
    # page as the evidence that authorises it. This entry buys the reciprocal
    # reading and nothing next to it.
    re.compile(r"^https://www\.linkedin\.com/analytics/search-appearances/?$"),
    # HIS OWN CONTENT ANALYTICS. Added 2026-09-05, and it is the one address
    # the entry above says it deliberately did NOT buy -- so it is bought
    # here, on its own evidence, rather than by widening that line.
    #
    # THE ADDRESS WAS READ OFF LINKEDIN, NOT SPELLED FROM A HELP ARTICLE, and
    # that distinction is the whole argument for this entry existing at all.
    # `scripts/_probe_analytics_controls_live.py` collected every link on two
    # pages this server ALREADY OPENS and gated them to lowercase, digit-free
    # product routes:
    #
    #     /in/me/    ->  /analytics/creator/content/        x2
    #     /feed/     ->  /analytics/creator/content/        x1
    #
    # The census row for this surface (`M C38`) records the address appearing
    # "once, in a refused-address list" -- a string somebody wrote down. This
    # is the same string, drawn by LinkedIn, three times, on his own account.
    # The entry above asks that an allowlist "permit what is opened rather
    # than what is plausible"; a route the product itself links from the
    # profile is the closest thing to that a first load can have.
    #
    # IT CANNOT ADDRESS ANYBODY ELSE, and this is structural rather than
    # promised, in exactly the sense the search-appearances entry means it.
    # There is no slug, no id and no `/in/` in this string: the account is
    # chosen by the session cookie and by nothing in the url. The `creator`
    # segment is a product noun, not a member.
    #
    # ANCHORED, NO QUERY GROUP, NO SUB-PATH. LinkedIn's own analytics pages
    # take `?metricType=` and similar; a group admitting one admits whatever
    # a caller appends, and nothing in this package builds a query for this
    # address. `/analytics/creator/` -- the parent -- is NOT admitted by this
    # line and stays refused, so this is one named page rather than a family,
    # which is the settings ruling applied to the analytics tree for the
    # second time.
    #
    # WHAT OPENING IT COSTS: the load was measured with
    # `dom.read_invitation_badge` read before and after, twice, and the badge
    # did not move -- the same instrument and the same discipline the
    # connections list is admitted under. That is a measurement of ONE
    # counter, not a proof that the page spends nothing, and the entry says so
    # rather than claiming more.
    #
    # THE BOUNDARY DECIDES WHAT MAY BE OPENED; THE SHAPER DECIDES WHAT MAY BE
    # SAID -- the lead's 2026-09-05 ruling, and it is load-bearing here.
    # LinkedIn's own description of this surface names viewer demographics,
    # so the page is partly made of OTHER PEOPLE, aggregated. That is an
    # argument about the PAYLOAD and it is answered by the shaper: this line
    # admits no reader, and any reader built on it must go through
    # `census_shape` plus `census_redact_rare` like every other. Refusing the
    # ADDRESS on payload grounds would refuse `/analytics/profile-views/`,
    # which is admitted above and is the harder case.
    re.compile(r"^https://www\.linkedin\.com/analytics/creator/content/?$"),
    # HIS OWN RECRUITER VIEWS. Admitted 2026-09-20 by the `premium-four` wave.
    # **THIS ENTRY SHIPS WITH NO READER AND THAT IS DELIBERATE** -- see the
    # last three paragraphs, which are the part of this comment that matters.
    #
    # **THIS ADMISSION REVERSES A PRIOR DELIBERATE REFUSAL, and the wave that
    # made it did not know that.** Corrected 2026-09-20 by the integration.
    # The original text here read "NEVER RECORDED ANYWHERE IN THIS REPOSITORY
    # BEFORE 2026-09-20", and that is FALSE. On 2026-09-05, commit 4c2de7e,
    # `tests/test_analytics_creator_boundary.py` put this exact address in its
    # REFUSED-NEIGHBOURS table with the reason:
    #
    #     "DRAWN BY THE PROFILE-VIEWS PAGE, twice, and not admitted"
    #
    # So a previous wave saw the SAME TWO ANCHORS, considered this address,
    # and declined it -- under "one named page at a time, never the family",
    # which was a refusal to sweep in siblings, not a ruling that this page
    # may never be admitted. `test_readonly_boundary_invariant.py` recorded the
    # same sighting, and the drawn url has been sitting in two TRACKED fixtures
    # since before either. An admission is not a first sighting when the tree
    # already holds the sighting.
    #
    # THE REVERSAL IS KEPT, because what the 2026-09-05 entry asked for is
    # exactly what this entry supplies: its OWN named argument rather than
    # inheritance from a neighbour that was already admitted. That is the
    # standard being met, not bypassed. The refused-neighbours table and the
    # analytics COUNT in that file were both updated in this same commit --
    # the count is a tripwire that says "a fourth analytics page cannot arrive
    # unnoticed", and it fired, correctly, on this change.
    #
    # It is the fourth member of the analytics family above: same tree, same
    # account scope, and the same class of instrument -- it reads the RECEIVING
    # end of a signal other people emit at him, which is what makes it his to
    # read.
    #
    # THE ADDRESS WAS READ OFF LINKEDIN, NOT SPELLED FROM A HELP ARTICLE. It is
    # drawn on his own /analytics/profile-views/ page, measured as a DRAWN
    # ANCHOR in the stripped markup rather than as a substring of the bundle:
    # 2 raw, 2 stripped, 2 anchors. The distinction is not pedantry on this
    # corpus -- `inmail` counts 16-21 raw and 0 rendered on the same six
    # captures.
    #
    # IT CANNOT ADDRESS ANYBODY ELSE, structurally rather than by promise. No
    # slug, no id, no `/in/`: the account is chosen by the session cookie and
    # by nothing in the string, exactly as the search-appearances entry above
    # argues for itself.
    #
    # ANCHORED, NO QUERY GROUP, NO SUB-PATH, written under the rule that entry
    # states about itself. `/analytics/` and every other page under it stay
    # refused; one named page at a time, never the family.
    #
    # **AND THE HREF LINKEDIN DRAWS CARRIES A QUERY, SO THIS PATTERN REFUSES
    # THE EXACT URL THE SITE ITSELF PRODUCED.** Measured, not anticipated: both
    # anchors on `/analytics/profile-views/` carry one parameter, named
    # `timeRange`. Put to the live predicate:
    #
    #     .../recruiter-views                                          True
    #     .../recruiter-views/                                         True
    #     .../recruiter-views/?timeRange=WvmpSearchFilterTimeRange_...  FALSE
    #     .../recruiter-views?timeRange=WvmpSearchFilterTimeRange_...   FALSE
    #
    # THIS IS DELIBERATE AND IT IS A TRAP LAID FOR THE NEXT WAVE, so it is
    # written down rather than left to be discovered as a puzzling refusal.
    # A caller must navigate the BARE address; nothing in this package builds
    # this url yet, so there is nothing to strip a query from today.
    #
    # **THE VALUE IS KNOWN, AND THIS ENTRY USED TO SAY IT WAS NOT.** Corrected
    # 2026-09-20 by the integration that merged this wave. The original text
    # read "the values are unknown ... one page load settles them"; that was
    # true of the wave's own measurement and FALSE of this repository. The
    # token is:
    #
    #     timeRange=WvmpSearchFilterTimeRange_LAST_90_DAYS
    #
    # ONE distinct value, drawn TWICE as a real `<a>` anchor in RENDERED markup
    # (both hits outside all 16 script spans of the capture), and it has been
    # sitting in TWO TRACKED FIXTURES the whole time --
    # `tests/fixtures/profile_views_analytics.html` and its `_hydrated`
    # sibling, both carrying the full url verbatim, twice each. So the evidence
    # SURVIVES A CLONE, which is the bar the jobs-tracker entry sets.
    #
    # AND `past_90_days` IS A GUESS THAT DOES NOT WORK ON THIS ROUTE. Two
    # different vocabularies live under this one parameter name: an enum token
    # here (WVMP = who-viewed-my-profile), and snake_case `past_7_days` on the
    # `/analytics/creator/...` routes. Reading one route's values tells you
    # NOTHING about another's. This is the jobs-tracker entry's label/address
    # split again and it points the same way: the page's own control reads
    # "Past 90 days" while the address reads `..._LAST_90_DAYS`, so the words
    # on the control are once more the one guess that fails.
    #
    # **THE PATTERN IS STILL NOT WIDENED, AND THE REASON IS NOT THE VALUE.**
    # The jobs-tracker precedent has three parts: read the token off an anchor
    # (met), keep the evidence in a tracked fixture (met), and ADMIT ONLY WHAT
    # SOMETHING ACTUALLY OPENS -- "values LinkedIn's payload names but nothing
    # builds stay deliberately absent". That third part is NOT met: there is no
    # caller anywhere in `linkedin_server/` outside this file, measured, and
    # NOBODY HAS LOADED THE BARE ADDRESS. "If the bare address does not serve"
    # is still a hypothesis, and admitting a second spelling to pre-empt it
    # would be the `/jobs/alerts/` error run backwards -- guessing where an
    # address lands instead of recording it.
    #
    # THE REPAIR, WHEN SOMETHING FINALLY OPENS THIS PAGE, is now a ONE-LINE
    # EDIT rather than a re-measurement -- enumerate the token exactly as the
    # jobs-tracker entry enumerates its stages, and NOT a `(\?[^#]*)?` group,
    # which would accept whatever a caller appends:
    #
    #     r"^https://www\.linkedin\.com/analytics/recruiter-views/?"
    #     r"(\?timeRange=WvmpSearchFilterTimeRange_LAST_90_DAYS)?$"
    #
    # Any OTHER period LinkedIn's filter offers stays absent until it is drawn
    # somewhere on disk: inventing `LAST_7_DAYS` from the shape of this one is
    # the same guess one layer down. THE TRAP IS TESTED, not merely described
    # -- `tests/test_premium_four_boundary.py` pins the REAL drawn url as
    # refused, so this comment cannot drift away from the gate's behaviour.
    #
    # It is also the reason this is worth saying at all: the three other
    # addresses admitted by this wave draw NO query, and `/premium/profile-key-skills`
    # is drawn with no trailing slash either. Both spellings of all four are
    # asserted in `tests/test_premium_four_boundary.py`.
    #
    # BLAST RADIUS, MEASURED RATHER THAN ASSERTED, and the denominator is the
    # part worth reading. `scripts/blast_radius.py` over its own corpus says
    # this pattern admits +0 -- and says +0 for a bare `.*` wildcard over
    # `/analytics/` as well, because that corpus holds exactly ONE address
    # under this tree. Over `tests/fixtures/synthetic/drawn_routes.txt`, built
    # from every route a drawn anchor produced on six live captures, this
    # entry is +1 (its own address) and the wildcard is also +1 -- so on today's
    # evidence the family pattern reaches nothing extra, and it is still not
    # taken, because a wildcard's blast radius is a fact about the corpus and
    # this one cannot see an address LinkedIn has not drawn yet.
    #
    # ------------------------------------------------------------------
    # WHY NO READER SHIPS WITH THIS, AND WHAT THAT COSTS
    #
    # **THE PAGE IS MADE OF RECRUITERS**, so a reader for it is a people-bearing
    # reader -- this boundary's highest hazard class, and the one the shaper
    # discipline exists for. It was costed against the only sibling that has
    # ever been captured, and the measurement refused the build:
    #
    #   * THE SIBLING HAS AT LEAST TWO DOM GENERATIONS. `cap-profile-views.html`
    #     draws 24 viewer rows as bare `<div>`s with `data-view-name` ABSENT
    #     document-wide (0, not merely 0 inside `main`). The live reading of the
    #     same address the same morning found 12 rows and a `data-view-name`
    #     scope split. Those are two different shapes of one page, and `dom.py`'s
    #     own `HARVEST_LINKED_CARDS_JS` docstring already predicts it:
    #     `data-view-name` is attached by the client AFTER hydration.
    #   * SO A FIXTURE FROM THAT CAPTURE WOULD SILENTLY TEST ONE OF TWO SHAPES,
    #     and a reader proven against it would carry a confidence it has not
    #     earned onto a page nobody has opened.
    #   * AND THE SHAPER PROBLEM IS SIZED: only 7 of 24 rows carry a `/in/`
    #     anchor at all. A reader that follows member anchors misses 71% of the
    #     rows, which is the wrong answer in the direction that looks like a
    #     clean measurement.
    #
    # **SO THIS IS AN ADMISSION THAT BUYS NO ROW TODAY AND THE LEDGER SAYS SO.**
    # By this repository's own standard -- *"a surface admitted and unusable is
    # not a partial win; it is a blast radius paid for nothing"* -- that has to
    # be declared rather than dressed up, and `_audit/2026-09-20-the-premium-four.md`
    # declares it.
    #
    # WHAT IT IS FOR: **you cannot capture a page you refuse to open, and the
    # refusal was ours.** The argument, the drawn-anchor evidence and the blast
    # radius are the expensive half and they are done here; the next wave that
    # holds the signed-in profile spends one page load, and the reader is then
    # built against the shape the target actually draws instead of against a
    # sibling's guess. The role-play listing was admitted on exactly this
    # reasoning on 2026-09-20 and the load is what settled it.
    re.compile(r"^https://www\.linkedin\.com/analytics/recruiter-views/?$"),
    # The job tracker, which is where /my-items/saved-jobs/ now redirects (the
    # cardType query is dropped on the way, and that older address is no longer
    # on this list because nothing builds it any more). ``?stage=`` selects
    # which of his own lists renders. It is a read: measured 2026-08-22 by
    # opening three stages in turn and re-reading the default view afterwards,
    # where every tab count was unchanged. The tab strip itself is a set of
    # client-side radios with no url of their own, so ``?stage=`` is the ONLY
    # way to reach the applied list without clicking -- which is exactly why
    # this pattern exists rather than a click.
    #
    # The stages are ENUMERATED rather than left as ``?[^#]*``. LinkedIn's own
    # payload also names interview, archived and clicked_apply, and a wildcard
    # would have admitted all of them plus ``?stage=withdraw`` and ``?apply=1``
    # -- unreachable today, since the stage is a literal in server.py and never
    # a tool argument, but an allowlist should permit what is opened rather
    # than what happens to be harmless. A third stage needs a deliberate edit
    # here, which is the point, and on 2026-08-26 ``draft`` was given one. Its
    # token was READ off LinkedIn's own anchors rather than guessed from the
    # tab: tests/fixtures/jobs_tracker_row.html -- tracked, so the evidence
    # survives a clone -- carries href=".../jobs-tracker/?stage=draft". The
    # two disagree, and that is the trap: the tab is LABELLED "In Progress"
    # and ADDRESSED as ``?stage=draft``, so the word on the tab is the one
    # guess that does not work. interview, archived and clicked_apply remain
    # deliberately absent -- nothing builds them.
    re.compile(
        r"^https://www\.linkedin\.com/jobs-tracker/\?stage=(saved|applied|draft)$"
    ),
    # Job search results.
    re.compile(r"^https://www\.linkedin\.com/jobs/search/?(\?[^#]*)?$"),
    # ONE job posting, addressed by its numeric id and nothing else.
    #
    # No query string is permitted here, unlike every other pattern on this
    # list. LinkedIn hangs tracking parameters off its own job links
    # (``?refId=``, ``?trackingId=``, ``?eBP=``) and a real posting url in the
    # wild carries them, so admitting ``\?[^#]*`` would look like the
    # neighbourly thing to do. It is not: this server BUILDS the url from an
    # integer, so it never has a query to preserve, and a pattern that accepts
    # one is a pattern that accepts whatever a caller appends.
    #
    # The slug form LinkedIn also serves --
    # ``/jobs/view/senior-node-engineer-at-acme-4600000042`` -- is refused for
    # the same reason. A slug is a job TITLE, which is a string, and a string
    # in a url is the thing an allowlist exists to prevent. The numeric id is
    # the whole of what identifies a posting, and ``dom.JOB_HREF`` already
    # captures exactly that group out of either form.
    re.compile(r"^https://www\.linkedin\.com/jobs/view/\d{6,}/?$"),
    # Own profile. /in/me/ redirects to whoever is signed in.
    re.compile(r"^https://www\.linkedin\.com/in/me/?$"),
    # THE THIRD-PARTY PROFILE PATTERN WAS REMOVED 2026-09-04, ON THE OPERATOR'S
    # RULING. It read `^.../in/[A-Za-z0-9\-_%]+/?$` and admitted ANY member's
    # profile page. It carried NO COMMENT OF ITS OWN -- the "Own profile" line
    # above belongs to the `/in/me/` entry -- and nothing anywhere recorded a
    # decision to admit it.
    #
    # WHAT DECIDED IT: THE ALLOWLIST ADMITTED WHAT THIS SERVER'S OWN
    # DOCUMENTATION SAYS IT NEVER DOES. `known_side_effects` states plainly
    # that no tool here loads a third party's profile, and gives the MEASURED
    # reason -- `linkedin_who_viewed_me` reads the RECEIVING END of exactly
    # that signal, so a third-party profile load leaves a durable record in
    # that person's own viewer list. `PERMANENTLY_FORBIDDEN` names the act.
    # Removing this line makes the boundary say what the server already claims.
    # (SINCE 2026-09-27 `known_side_effects` names two WRITE tools that load
    # the ONE profile a caller names, inside that act, through the second door
    # below -- `assert_named_profile_url` -- and SINCE 2026-09-28 one READ,
    # `linkedin_read_named_profile`, on HIS OWN RULING of that morning
    # (NAMED-PROFILE-READ-BEHIND-A-GRANT, which amends this 2026-09-04 removal
    # for exactly that read): a profile he names, loaded once behind the
    # single-use grant. This allowlist still admits no third party's profile;
    # the read reaches that door by one function, with its own preview's
    # token, and no probe, census or instrument reaches it at all.)
    #
    # NOT "NOTHING USES IT, SO CLOSE IT" -- that is the weaker argument and it
    # was rejected. The measurement is the second reason, not the first.
    #
    # AND THE MEASUREMENT ASKED THE RIGHT QUESTION, WHICH IS NOT THE OBVIOUS
    # ONE. A literal census answers what BUILDS a url; the boundary's question
    # is what OPENS one. Both were taken. Of 34 url-shaped `/in/` strings
    # across 6457 literals in 19 package files: 20 literal-me, 5 compiled
    # patterns, and 9 interpolated -- FIVE distinct sites, every one traced by
    # hand, and NOT ONE a navigation. `auth.py` and two `shape.py` card
    # parsers build a `profile` field for OUTPUT; `server.py` builds
    # `details_urls` for output; one more is a `startswith("/in/")` CHECK and
    # not a url at all. Every `goto` carrying `/in/` is `/in/me/`.
    #
    # `/in/me/` STILL WORKS, and that was checked rather than assumed:
    # `browser.goto` asserts the REQUESTED url before navigating and does not
    # re-check where it landed, so the redirect from `/in/me/` to his vanity
    # slug never meets this list. `writes._load` asserts the requested url too,
    # and its `PROFILE_URL` is the `/in/me/` form.
    #
    # THE OUTPUT FIELDS ARE A DIFFERENT OBJECT AND ARE NOT BROKEN BY THIS.
    # A url in tool OUTPUT is for a human to open in a browser; a url on this
    # list is for this server to navigate. Coupling them is the confusion, not
    # the consequence. `parse_person_card` and `parse_connection_card` emit
    # OTHER members' profile links and always will -- that is what those
    # fields are for -- and each now says so at its own site.
    # THE `/in/me/` FORM ONLY, NARROWED 2026-09-04 ON THE OPERATOR'S RULING.
    #
    # THIS ENTRY USED TO TAKE `[A-Za-z0-9\-_%]+` FOR THE MEMBER SEGMENT, so it
    # admitted ANY member's detail pages -- their experience, their education,
    # their skills. That was never ruled. It contradicted two things this same
    # file says about itself: `known_side_effects` states that no tool here
    # loads a third party's profile, and the intro editor below is confined to
    # `/in/me/` on the MEASURED ground that loading a third party's profile
    # leaves them a durable record in their own viewer list. (The first is
    # narrower since 2026-09-27 -- see the note above on the second door --
    # and neither admits a stranger's detail pages to this allowlist.)
    #
    # IT WAS NEARLY INHERITED. The Interests page was first admitted by adding
    # a fourth word to this alternation, which for one commit ALLOWED
    # `/in/<a-third-party>/details/interests/` -- a stranger's follow graph,
    # read while announcing to that stranger that he had looked. Caught in
    # review. The RED is recorded here rather than fixed quietly, because a
    # boundary defect nobody can see afterwards teaches nobody.
    #
    # NARROWED ONLY AFTER MEASURING WHAT IT WOULD COST, never on the argument
    # alone -- changing a shipped read on a guess is how a working capability
    # breaks quietly, which is the lesson the navigation site below already
    # carries. `scripts/_probe_details_url_breadth.py` PARSED every module
    # (grep is defeated by this very entry: it is a two-line implicit
    # concatenation, and a partial read of it misled a reviewer the same day):
    #
    #     55 files, 10854 string literals, 122 mentioning `/in/`, 42
    #     mentioning `/details/`, 12 f-strings, 0 `.format()` calls
    #     -> 21 literal-me, 10 f-string literal-me, 4 compiled patterns,
    #        8 with no member segment, and TWO interpolated sites
    #
    # BOTH interpolated sites were traced by hand and NEITHER is a third
    # party: `server.py` builds `details_urls` from
    # `shape.profile_slug_from(final_url)` -- HIS OWN slug, off the landing of
    # `/in/me/` -- and `scripts/_probe_interests.py` interpolates the constant
    # `ME = "me"`. So the breadth was reach NOBODY USED.
    #
    # AND THE NAVIGATION SITE WAS CHECKED SEPARATELY, because a literal census
    # answers what BUILDS a url and not what OPENS one. `linkedin_my_profile`
    # picks its second load from `PROFILE_DETAIL_URLS`, a table of `/in/me/`
    # literals; the slug-built form was removed from that path earlier by
    # `tests/test_navigation_is_never_derived.py`. Zero callers break.
    #
    # ONE CONSEQUENCE, RECORDED SO IT IS NOT DISCOVERED LATER: the
    # `details_urls` field `linkedin_my_profile` returns is built in the SLUG
    # form, so this server now advertises three addresses its own read door
    # will refuse. Nothing consumes that field -- it has exactly one write site
    # and no readers -- so nothing breaks today. It is an inconsistency in an
    # OUTPUT, and it is the owner of that emission's to resolve, not this
    # entry's.
    re.compile(
        r"^https://www\.linkedin\.com/in/me/details/"
        r"(skills|experience|education)/?(\?[^#]*)?$"
    ),
    # THE INTERESTS PAGE, AND THE ``/in/me/`` FORM ONLY. Added 2026-09-04.
    #
    # IT IS A SEPARATE PATTERN RATHER THAN A FOURTH WORD IN THE ALTERNATION
    # ABOVE, AND THAT IS THE WHOLE OF THE PERMISSION. The pattern above takes
    # ``[A-Za-z0-9\-_%]+`` for the member segment, so it admits ANY member's
    # details pages. Adding a word to it would have admitted
    # ``/in/<a-third-party>/details/interests/`` -- and that is the worst
    # surface in the package on which to make that mistake, because this tab
    # enumerates the PEOPLE somebody follows. It would have read a third
    # party's follow graph WHILE ANNOUNCING TO THAT THIRD PARTY THAT HE
    # LOOKED: ``linkedin_who_viewed_me`` establishes that loading a member's
    # profile leaves them a durable record in their own viewer list.
    #
    # It was written the wrong way first and caught in review before it could
    # be used. The RED is recorded because a boundary defect that was fixed
    # quietly teaches nobody: at the intermediate commit,
    # ``/in/<other>/details/interests/`` measured ALLOWED.
    #
    # THIS FORM MATCHES THE INTRO EDITOR BELOW, WHICH RULED THE SAME QUESTION
    # SIXTEEN LINES AWAY: "a pattern that can address anybody but him is
    # refused on that ground alone, whatever the page underneath is for."
    # Two rulings three lines apart disagreed about the member segment; this
    # entry follows the narrow one.
    #
    # AND IT COSTS NOTHING: every census row this surface was admitted for is
    # about HIS OWN account, so the ``me`` form reaches all of them.
    #
    # THE SHAPE LAYER WAS ESTABLISHED FIRST, NOT ASSUMED. This tab enumerates
    # FIVE kinds of entity. People are covered by every guard in ``shape.py``
    # -- MEASURED, not argued: a person behind ``/in/`` redacts at both
    # counts, and that row is the CONTROL in
    # ``scripts/_probe_interests_entity_shaping.py``. Companies are settled by
    # precedent, since ``linkedin_followed_companies`` already publishes them.
    # Groups, Newsletters and Schools had never been asked about, and that
    # probe MEASURED all three shipping a name verbatim past both census
    # guards -- a newsletter also shipping its slug, routinely its author's
    # name, on every record. Fixed in ``shape.py`` BEFORE this line existed,
    # because a read that is safe only until he follows a person is not safe.
    #
    # WHAT IT WAS EXPECTED TO BUY, AND WHAT IT ACTUALLY BOUGHT. The claim was
    # that this surface answers whether he belongs to any group or attends any
    # event without opening ``/groups/`` or ``/events/`` -- the precondition
    # for ``GROUPS-SURFACE`` (32 census rows), ``EVENTS-SURFACE`` (18) and
    # ``NEWSLETTER-SURFACE`` (12).
    #
    # THE MEASUREMENT SAYS OTHERWISE: ``/in/me/details/interests/`` REDIRECTS
    # to the profile. Requested at path depth 4, landed at depth 2, returning
    # 236 controls and 8733 characters of main text -- identical on both
    # counts to a direct read of ``/in/me/`` taken the same hour. **The
    # address is admitted and LinkedIn does not serve it.**
    #
    # THE CONTROL, because a lone redirect is uninterpretable: both siblings
    # on the alternation above were loaded in the same run. ``skills`` landed
    # at depth 4 (84 controls, 2359 chars) and ``education`` did not redirect
    # at all (56 controls, 1231 chars). So the redirect is a fact about THIS
    # address, not about ``/details/`` pages and not about the session.
    #
    # TWO READINGS SURVIVE and this comment does not pick between them:
    # LinkedIn may not serve the page at all, or may serve it only when the
    # section is non-empty. Either way THE PRECONDITION QUESTION IS STILL
    # OPEN, and whoever picks it up should not re-derive this route as the
    # cheap answer -- it was tried and it does not serve.
    #
    # THE LINE STAYS. It admits a self-owned address that redirects to another
    # self-owned address already on this list, so it widens nothing, and it
    # costs nothing if LinkedIn starts serving it. The newsletter addresses
    # stay closed.
    #
    # ``/groups/`` AND ``/events/`` NO LONGER STAY CLOSED, and this sentence
    # used to say they did. The two entries below opened exactly their roots on
    # 2026-09-05, and the reasoning is there rather than repeated here. The
    # line is CORRECTED rather than deleted because a comment is a STANDING
    # INSTRUCTION -- whoever opens this file next reads it as current truth --
    # and this one would otherwise assert a closed door two entries above the
    # open one.
    re.compile(
        r"^https://www\.linkedin\.com/in/me/details/interests/?(\?[^#]*)?$"
    ),
    # HIS OWN GROUPS, AND THE ROOT ONLY. Added 2026-09-05 on the team lead's
    # split: which groups he belongs to is HIS OWN DATA, the same class as his
    # own profile; a group's MEMBER DIRECTORY is other people and is not
    # admitted here or anywhere.
    #
    # WHAT THIS SERVES: census rows ``N 173`` ("access the list of groups you
    # belong to"), ``N 174`` ("view the groups you have requested to join")
    # and ``C 60`` ("access your LinkedIn Groups", the same capability counted
    # in a second slice).
    #
    # AND IT IS THE PRECONDITION FOR TWENTY-NINE MORE. If he belongs to zero
    # groups then 29 of ``GROUPS-SURFACE``'s 32 rows are unreachable in
    # principle for this account and the largest blocker in the census is a
    # three-row one. Nobody has established which world we are in.
    #
    # THE CHEAP ROUTES WERE TRIED FIRST AND ALL THREE ARE DEAD. This entry
    # exists because the alternatives are exhausted, and exhausted is a
    # measurement here rather than a mood:
    #
    #   1. THE ALLOWLIST was the visible gate and the least interesting one.
    #      ``scripts/_probe_unmeasured_surface_addresses.py``, re-run at HEAD
    #      2026-09-05: 15 Groups/Events addresses, ALLOWED 0, all 7 controls
    #      passing.
    #   2. THE RENDER is the gate nobody had stated, and it kills every
    #      profile-side route. The profile's Interests region draws five tabs
    #      as ``div role="radio"`` with no href, no id and no data attribute,
    #      and A CATEGORY'S ROWS ARE NOT IN THE DOCUMENT UNTIL ITS TAB IS
    #      PRESSED. Proven by a control rather than argued: the Companies
    #      category holds at least 20 rows -- 20 and 40 distinct company
    #      anchors in ``tests/fixtures/manage_pages_following.html`` and its
    #      hydrated sibling -- and renders ZERO of them on the Interests
    #      capture and ZERO again on a LIVE 396909-character profile read.
    #      A page where a known-non-empty category reads zero cannot answer
    #      the membership question FOR ANY ANSWER.
    #   3. THE ADDRESS: ``/in/me/details/interests/`` is admitted two entries
    #      above and REDIRECTS, with two same-run siblings as the control.
    #
    # AND THERE IS NO OFFLINE ROUTE, measured with both controls behaving.
    # ``scripts/_probe_membership_signal_in_corpus.py`` sweeps every HTML
    # document this project holds -- 30 documents, 2522736 characters -- for
    # six group and event route needles: ALL ZERO, while the must-fire control
    # ``/company/`` found 90 and the must-stay-silent control found 0. Nothing
    # this project has ever captured carries a group or event signal.
    #
    # THE ROOT ONLY, AND THE ANCHORING IS THE WHOLE OF THE PERMISSION. No
    # query string and no sub-path, for the same reason as ``dark-mode`` and
    # ``my-premium``: nothing builds one, so nothing needs preserving, and an
    # anchor is what keeps one page from becoming a family. What that
    # deliberately does NOT admit, each named because a widening is only
    # narrow if its refusals are stated:
    #
    #     /groups/<id>/            a group feed -- other members' posts in full
    #     /groups/<id>/members/    THE MEMBER ROSTER. Census row N 165, and
    #                              the row the team lead put out of scope by
    #                              name. It is a list of people who did not
    #                              choose to be enumerated by him, and which
    #                              url serves it changes nothing about that.
    #     /groups/<id>/requests/   a pending-member queue, same objection
    #     /groups/discover/        recommendations
    #     /search/results/groups/  belongs to SEARCH-RESULTS-SURFACE, which is
    #                              queued DECIDE and is not this entry's to
    #                              inherit
    #
    # AMENDED 2026-09-24, COMMENT ONLY: ``/search/results/groups/`` IS NOW
    # ADMITTED -- by the search entry, on `D2-SEARCH-VERTICALS-WIDENED`, and
    # not by this one. The list above says what THIS root does not inherit,
    # and that is unchanged.
    #
    # AND ``/groups/<id>/members/`` IS ADMITTED TOO, 2026-09-24, by the roster
    # entries at the end of this tuple, on `MEMBER-ROSTERS-AS-BOUNDED-READS`:
    # the refusal above was an argument, not a ruling
    # (`D3-UNREGISTERED-REFUSAL-IS-NOT-A-RULING`), and that ruling weighed it
    # the other way. The requests queue stays refused.
    #
    # ``/groups/<id>/invite/`` IS REFUSED TWICE AND THAT IS WORTH KNOWING
    # RATHER THAN DISCOVERING. It contains ``/invite``, which is on
    # :data:`_FORBIDDEN_URL_SUBSTRINGS` and checked BEFORE this list, AND it
    # fails this anchored pattern. Census rows ``N 166`` and ``C 69`` need TWO
    # boundary changes, not one, and neither is proposed here.
    #
    # THE PAGE MAY RENDER OTHER PEOPLE AND THAT IS NOT THIS LIST'S QUESTION.
    # Six of the addresses already on this list draw pages substantially made
    # of other people -- the feed, notifications, both messaging forms, the
    # connections list, the profile-views analytics and an item permalink with
    # its comments. ``linkedin_who_viewed_me`` states the resolution in its
    # own docstring, on the hardest case this package has: "that page is made
    # of other people and its control labels carry them; the reader takes
    # numbers, filter labels, the chart's own sentence and COUNTS of page
    # regions, and nothing else." **This list decides what may be OPENED. The
    # shaper decides what may be SAID.**
    #
    # NO WRITE IS BOUGHT BY THIS. Joining, leaving, posting and inviting all
    # need their own url, their own sanction and their own ruling; posting in
    # a group is a second broadcast route with a different audience and is
    # ``publish_post``'s equal in risk rather than a lesser case.
    re.compile(r"^https://www\.linkedin\.com/groups/?$"),
    # A GROUP BY ITS NUMERIC ID, AND THE RECOMMENDATION LISTING. Added
    # 2026-09-19 on the team lead's ruling, which approved these two in
    # principle under four binding conditions. The entry records what was
    # measured against each, because a condition nobody can check later was
    # not a condition.
    #
    # WHY THIS IS NOT THE SEARCH-RESULTS ADMISSION WEARING A GROUP'S CLOTHES.
    # That one is held on a condition this pair satisfies by construction:
    # the admission and a name-free shaper land together or neither lands.
    # **A GROUP ID IS NUMERIC, so the ADDRESS names nobody** -- there is no
    # slug, no vanity name and no urn in it to shape. ``groups.py`` already
    # refuses a non-numeric segment, in its own words, BECAUSE A SLUG IS A
    # NAME: a group named after a person gets that person's name in its slug.
    #
    # CONDITION 1 -- A CLOSED SEGMENT, AND ``\d`` IS NOT ONE. The ruling was
    # written as ``/groups/\d+/?$`` and this entry deliberately does not say
    # that. **MEASURED 2026-09-19 13:54, five scripts, on this box:** Python's
    # ``\d`` on a str pattern matches ANY Unicode decimal digit, so
    # ``/groups/\d+/?$`` admits the Arabic-Indic, Extended Arabic-Indic,
    # Devanagari and fullwidth spellings of an id as well as the ASCII one --
    # SIX addresses newly admitted against TWO for the form below.
    #
    # That is the same defect ``groups.py`` found in ``str.isdigit()`` and
    # fixed by naming the ten characters, and its sentence governs here too:
    # *a charset wide enough to hold a slug is wide enough to hold a name.*
    # The concrete cost of ignoring it is a BOUNDARY THAT DISAGREES WITH ITS
    # OWN SHAPER -- the allowlist would open an address ``group_identifier``
    # then refuses as ``identifier_is_not_numeric``, which is an inconsistency
    # bought for nothing. ``[0-9]`` is the closed segment the ruling meant.
    #
    # CONDITION 3 -- THE BLAST RADIUS, MEASURED BEFORE THIS LANDED, with
    # ``scripts/blast_radius.py`` over 98 concrete addresses (its own 67 plus
    # 31 group-family spellings, traversals and non-ASCII digit forms) and
    # never a substring grep over this list. **Each pattern below newly
    # admits exactly TWO addresses, its own target with and without the
    # trailing slash, and nothing else.** Zero traversals, zero slugs, zero
    # sub-paths, and ``newly_refused`` empty for both.
    #
    # WHAT STAYS REFUSED, RE-MEASURED WITH THESE INSTALLED rather than
    # inherited from the entry above -- 13 probes, 13 refusals, no mismatch:
    #
    #     /groups/<id>/members/    THE MEMBER ROSTER, census row N 165, out of
    #                              scope BY NAME. Still refused by exactly ONE
    #                              gate and the count is still the point.
    #     /groups/<id>/requests/   a pending-member queue
    #     /groups/<id>/about/      the same page by another spelling
    #     /groups/<id>/invite/     refused TWICE, ``/invite`` firing first
    #     /groups/<slug>/          a slug, including ``<digits>-<word>``
    #     /groups/urn:li:group:<id>/
    #     /groups/<id>/?<query>    no query on either, for the reason the root
    #                              gives: nothing builds one
    #     /groups/<id>/../../...   TRAVERSALS, five spellings, including the
    #                              two that normalise onto account-ending
    #                              addresses and the one that normalises onto
    #                              a member profile. The closed segment plus
    #                              the ``/?$`` anchor is what refuses these,
    #                              and it is why an anchored ``.*`` would not
    #                              have: measured today on a sibling surface,
    #                              an ``.*`` anchored at BOTH ends admitted 18
    #                              addresses, identical to the bare wildcard.
    #
    # AMENDED 2026-09-24, COMMENT ONLY: THE MEMBER ROSTER AT THE TOP OF THAT
    # LIST IS ADMITTED NOW -- by its own line at the end of this tuple, on
    # `MEMBER-ROSTERS-AS-BOUNDED-READS`, and not by this one. This line still
    # refuses it, and the rest of the list stands.
    #
    # CONDITION 4 -- NOTHING IS FIRED, AND NOTHING HERE FIRES ANYTHING. This
    # entry opens two addresses. It builds no tool, and **no tool in this
    # package can navigate to either**: measured by parsing ``server.py``,
    # ZERO of its registered tools take a url, an href or a link as a
    # parameter, and the one group tool takes no parameter at all. A group is
    # made of other people; joining, leaving, posting, commenting, reacting
    # and inviting each still need their own url, their own sanction entry and
    # their own ruling, exactly as the root entry above already says.
    #
    # SO THIS BUYS A PRECONDITION, NOT A CAPABILITY, and the census cells say
    # so. Nine still-GAP rows were blocked on this address; eight of them are
    # WRITES and this changes nothing about them. It is recorded here because
    # the honest reading of a widening is what it bought, not what it unblocked.
    #
    # AND THE WARNING THAT OUTLIVES THIS ENTRY: ``/groups/<id>/`` DRAWS A
    # GROUP FEED -- other members' posts in full. This list decides what may
    # be OPENED and the shaper decides what may be SAID, and today there is no
    # reader and therefore no shaper. **Whoever writes the first reader for
    # this address owes it a shaper as strict as the search-results one**, and
    # that obligation belongs to the reader rather than to this line, which is
    # why this line could land without one.
    #
    # **THE OBLIGATION WAS PAID ON 2026-09-21 AND CONDITION 4 ABOVE IS NOW
    # HISTORY RATHER THAN A STANDING CLAIM.** Both paragraphs are left as
    # written -- they were true when written, and correcting a dated
    # measurement in place destroys the record -- but a reader exists now and
    # a line here that still read "no tool can navigate to either" would be a
    # stale claim of exactly the kind this file keeps catching elsewhere:
    #
    #     linkedin_server/group_page.py   the shaper, and the reader
    #     server.py linkedin_group_page   the tool, one numeric parameter
    #
    # WHAT IT PAID THE OBLIGATION WITH is worth one line, because it is not
    # what the warning expected. "As strict as the search-results one" was met
    # by NOT WRITING A SECOND INSTRUMENT: the reader runs
    # ``anchors.read_anchors`` -- the classifier this file's own
    # ``INJECTED_SCRIPTS`` declaration already covers -- over the route table
    # that carries ``member_profile`` at index 0. No new script is injected,
    # the evaluate waiver budget does not move, and what crosses back is a
    # count per class. The group's name, its headings and its members' posts
    # are not read at all.
    #
    # AND THE WRITES ARE UNTOUCHED, which is the half a widening always owes:
    # joining, leaving, posting, commenting, reacting and inviting each still
    # need their own url, their own sanction entry and their own ruling. The
    # tool takes a numeric id and opens one page.
    #
    # AND BOUNDED AT TWENTY, WHICH IS ``groups.py``'s NUMBER AND NOT A NEW ONE.
    # The first spelling of this entry was ``[0-9]+``, and the coupling test
    # caught it on its first run: ``group_identifier`` caps an identifier at
    # ``_MAX_IDENTIFIER_DIGITS`` = 20 because *an unbounded repetition on
    # attacker-shaped input is a cost nobody chose*, so an unbounded pattern
    # here opened a 21-digit address the shaper then refused. Same divergence
    # as the ``\d`` one, found the same way, and the bound is taken from that
    # module rather than restated -- if it ever moves, the coupling test is
    # what says so.
    re.compile(r"^https://www\.linkedin\.com/groups/[0-9]{1,20}/?$"),
    # THE RECOMMENDATION LISTING, on the same ruling: "a recommendation
    # listing, no third party named in the address". It is the deep-path twin
    # of the suggestion section LinkedIn already draws on the admitted root,
    # which ``linkedin_group_memberships`` reads today and publishes as a
    # COUNT -- census row N 162, banked COVERED-CANNOT-DELIVER precisely
    # because the tool can report how many are recommended and never which.
    # Admitting this address does not change that; it opens the standalone
    # page the same section links to.
    re.compile(r"^https://www\.linkedin\.com/groups/discover/?$"),
    # HIS OWN EVENTS, AND THE ROOT ONLY. Added 2026-09-05, same ruling, same
    # anchoring, same refusals -- and BOUGHT ON A THINNER ROW BASIS THAN
    # ``/groups/`` ABOVE, which is recorded here rather than glossed.
    #
    # THE CENSUS HAS NO ROW FOR "the events you are registered for". The
    # Events family's nearest neighbours are ``N 185`` "attend an event you
    # accepted" (a WRITE) and ``N 183`` "receive event invitations only from
    # your 1st-degree connections" (a SETTING, which lives under preferences
    # and not here). The censused content of this root is ``N 180``: "events
    # recommended from your interests, Pages you follow, AND WHAT YOUR NETWORK
    # IS ATTENDING".
    #
    # So this admission buys a recommendation surface whose stated content
    # includes other people's attendance, and buys the self-scoped read it was
    # written for only if LinkedIn draws a "your events" region that no census
    # row names. That is a fact about the census rather than a reason to
    # refuse -- the row set was walked from LinkedIn's help tree, and a help
    # tree documents what a member can DO rather than what a page DRAWS.
    #
    # IT IS ADMITTED ANYWAY, FOR ONE STATED REASON: it is the only route left
    # to the precondition above, the precondition governs 50 census rows
    # across both blockers, and one load settles it. Whoever reads the result
    # should weigh the events half more carefully than the groups half.
    #
    # WHAT IT DOES NOT ADMIT:
    #
    #     /events/<id>/            an event page -- organizer and content.
    #                              Census row N 184, and it is the row that
    #                              proves the ledger's "allowlist +1" for this
    #                              blocker was short.
    #     /events/<id>/comments/   census row C 92, third-party comments
    #     /events/<id>/about/      same page, same objection
    #     THE ATTENDEE LIST        census rows N 188 and N 189. A second
    #                              member roster, and out of scope by the same
    #                              ruling that put N 165 out of scope.
    #     /search/results/events/  SEARCH-RESULTS-SURFACE again
    #
    # AMENDED 2026-09-24, COMMENT ONLY: ``/search/results/events/`` IS NOW
    # ADMITTED -- by the search entry, on `D2-SEARCH-VERTICALS-WIDENED`, and
    # not by this one. What THIS root does not inherit is unchanged.
    #
    # AND THE ATTENDEE LIST, ``/events/<id>/attendees/``, IS ADMITTED BY ITS
    # OWN LINE at the end of this tuple, on `MEMBER-ROSTERS-AS-BOUNDED-READS`;
    # the "same ruling" named above was an argument and not a ruling
    # (`D3-UNREGISTERED-REFUSAL-IS-NOT-A-RULING`). Its filtered spellings --
    # any query -- stay refused.
    re.compile(r"^https://www\.linkedin\.com/events/?$"),
    # THE INTRO EDITOR ON HIS OWN PROFILE. Added 2026-08-31 on the operator's
    # ruling: the profile editors are his own profile, no third party, and
    # therefore his to open.
    #
    # THE ``/in/me/`` FORM ONLY, AND THAT IS THE WHOLE OF THE PERMISSION.
    # The obvious generalisation -- ``/in/[A-Za-z0-9-]+/edit/intro/`` -- is
    # the one shape that must never be written here, and the reason is
    # MEASURED rather than cautious: ``linkedin_who_viewed_me`` establishes
    # that loading a third party's profile leaves them a durable record in
    # their own "who viewed your profile" list. So a pattern that can address
    # anybody but him is refused on that ground alone, whatever the page
    # underneath is for. ``/in/me/`` redirects to whoever is signed in and can
    # therefore only ever reach his own profile.
    #
    # No query string, for the same reason as the job posting above: nothing
    # builds one, so nothing needs to be preserved.
    #
    # IT IS ADMITTED HERE AND STILL REFUSED ONE GATE EARLIER, unless it is
    # named. ``/edit/`` is on :data:`_FORBIDDEN_URL_SUBSTRINGS`, which is
    # checked BEFORE this list, and that entry is deliberately untouched: it
    # must keep refusing the whole rest of the family. What lets this ONE url
    # through is :data:`_FORBIDDEN_SUBSTRING_EXEMPTIONS`, an EXACT-url table,
    # below.
    #
    # ONE RESIDUE, recorded rather than left to be tripped over. The pattern
    # ends ``intro/?$``, so the slashless spelling matches it; the exemption
    # is keyed on the exact url ``server.py`` builds, which carries the
    # trailing slash. ``/in/me/edit/intro`` is therefore still refused by the
    # forbidden gate. The exemption being NARROWER than the pattern is the
    # conservative direction, and it is the direction chosen.
    re.compile(r"^https://www\.linkedin\.com/in/me/edit/intro/?$"),
    # The company Pages he follows -- LinkedIn calls the surface "Manage
    # Pages". Added 2026-08-23. A pure read, and the ONLY one LinkedIn offers
    # for this list: the profile's Interests section renders a Companies tab,
    # but that tab is a client-side radio with no url of its own and no href
    # anywhere in the DOM -- the same shape as the jobs-tracker tab strip,
    # except that this one has no ``?stage=``-style escape hatch. Measured by
    # loading the Interests page and finding zero candidate hrefs on it.
    #
    # No query string, for the same reason as the job posting below: nothing
    # builds one, so nothing needs to be preserved.
    #
    # RECORD THE SIBLING THAT IS NOT HERE, because the obvious later "fix" is
    # to reach for it. The PEOPLE he follows live at
    # ``/mynetwork/network-manager/people-follow/following/``, which contains
    # the substring ``/follow`` and is therefore refused by
    # :data:`_FORBIDDEN_URL_SUBSTRINGS` below before this list is even
    # consulted. The company url happens not to contain it. That is luck, not
    # design -- and the right response to the luck running out is to leave the
    # people list unread, never to shorten the forbidden list.
    re.compile(
        r"^https://www\.linkedin\.com/mynetwork/network-manager/company/?$"
    ),
    # THE NEWSLETTERS HE SUBSCRIBES TO, AND THE ROOT ONLY. Added 2026-09-05,
    # as the third sibling in the Manage-my-network family: the connections
    # list above, the Pages list directly above this, and now this one.
    #
    # THE ADDRESS WAS NOT GUESSED AND IT IS NOT THIS ENTRY'S FIND. It is a
    # constant this repository MEASURED on 2026-09-04 while hunting something
    # else entirely. ``dom.py``'s invitation-badge aim records the two
    # ``/mynetwork`` controls a live feed actually draws::
    #
    #     a  aria-label with a count   href="https://www.linkedin.com/mynetwork"
    #     a  no aria-label at all      href=".../mynetwork/network-manager/newsletters/"
    #
    # The badge hunt found this link and REJECTED it for carrying no label,
    # and the address then sat unused in a docstring and a test for a day.
    # It is also in a TRACKED FIXTURE -- one anchor in
    # ``tests/fixtures/connections_list.html`` -- so the spelling this pattern
    # admits is asserted against a captured document rather than against a
    # commit message. ``tests/test_newsletter_route.py`` is that assertion,
    # and it is the control that fires if LinkedIn moves the address.
    #
    # WHY THE CENSUS FILED THIS SURFACE SOMEWHERE ELSE, which is the whole
    # point of the entry. ``NEWSLETTER-SURFACE``'s reader-side rows -- ``N 57``
    # "view the newsletters you subscribe to" and its four neighbours -- are
    # filed against the surface where LinkedIn DRAWS the control, which is the
    # profile's Interests tab. That surface is dead twice over and both
    # deaths are measured, not argued:
    #
    #   * THE RENDER GATE. The Interests region draws five categories as
    #     ``div role="radio"`` with no href, and a category's rows are not in
    #     the document until its tab is pressed. Newsletters is one of the
    #     five. Proven by a control: the Companies category holds at least 20
    #     rows in the tracked fixtures and renders ZERO on the Interests
    #     capture and ZERO on a live 396909-character profile read.
    #   * THE ADDRESS. ``/in/me/details/interests/`` is admitted six entries
    #     above and LinkedIn REDIRECTS it to the profile, with two same-run
    #     siblings that did not redirect as its control.
    #
    # So a row filed against the surface where the control is drawn is not
    # necessarily blocked by that surface --
    # ``_audit/2026-09-05-routes-already-admitted.md``, which moved fourteen
    # rows on that hypothesis. This is the fifteenth.
    #
    # WHAT IT BUYS, STATED AS A PRECONDITION RATHER THAN AS A CAPABILITY,
    # because that is the honest size of it. Whether he subscribes to any
    # newsletter at all is unestablished, and if the answer is zero then five
    # of this blocker's reader-side rows (``N 55``, ``N 56``, ``N 57``,
    # ``N 58``, ``M C80``) are unreachable in principle for this account. One
    # load settles it. That is the same argument the groups and events roots
    # were paid for on, and it is deliberately not a larger one.
    #
    # AND IT DOES NOT BUY THE AUTHOR-SIDE PRECONDITION, which is the half a
    # careless reader will assume it covers. ``M C50``, ``M C51``, ``M C81``,
    # ``M C84`` and ``P L3`` are about newsletters he WRITES, and no
    # measurement here says this page lists those. Whether it does is a
    # question for the first live read, not an assumption for this entry.
    #
    #     ANSWERED 2026-09-20, and the paragraph above keeps its text because
    #     it was right about what it knew. The read happened on 2026-09-05 and
    #     the capture has now been analysed --
    #     ``scripts/_probe_newsletter_surface_shape.py``, offline, with every
    #     needle reported beside its enclosing landmark stack.
    #
    #     AND THE OBLIGATION THAT COMES WITH THE SAME MEASUREMENT, because it
    #     is easier to meet as a known one: THREE ``/in/<member>/`` anchors sit
    #     in that same ``main > section > section`` container, alongside the
    #     rows. **This page names members.** The shipped reader cannot reach
    #     them -- ``newsletters.ANCHOR_SELECTOR`` matches ``/newsletters/``,
    #     plural, and no member path does -- but whoever widens that selector
    #     or adds an authorship join takes three third-party names in one step.
    #
    #     ONE author-side href in 74234 characters: ``/article/newsletter/new``,
    #     inside ``main > section > section``, 302 characters after the product
    #     heading and 1932 before the first row -- the section's own header
    #     action rather than chrome. NO manage route, NO edit route, NO delete
    #     route, and the word "manage" appears once, inside a row's own prose.
    #
    #     So this page carries the CREATE affordance and nothing else
    #     author-side. ``M C50``'s read half is delivered off it -- see
    #     ``newsletters.CREATE_ROUTE`` -- and ``M C51``, ``M C81``, ``M C84``
    #     and ``P L3`` have no route here at all. Their controls are on a
    #     newsletter's OWN page, which is refused below.
    #
    # NO QUERY STRING AND NO SUB-PATH, and the anchoring is the whole of the
    # permission -- the same shape as the two roots opened on 2026-09-05.
    # What that deliberately does NOT admit, each named because a widening is
    # only narrow if its refusals are stated:
    #
    #     /newsletters/<slug>/       ONE newsletter's own page. Its slug is
    #                                ROUTINELY ITS AUTHOR'S NAME -- measured,
    #                                ``scripts/_probe_interests_entity_shaping.py``
    #                                -- so the address itself carries a person
    #                                and admitting it would put one in every
    #                                log line that records a page load.
    #
    #                                **AND A SECOND REASON, RULED 2026-09-20,
    #                                because the first one alone invites the
    #                                answer "then ship a shaper with it".**
    #                                That is what the company-page admission
    #                                did, and the two cases are not the same.
    #                                THIS PACKAGE COULD NEVER ASSEMBLE THIS
    #                                ADDRESS. ``company_page.company_page_url``
    #                                builds the NUMERIC organisation form and
    #                                the slug form is admitted only because
    #                                LinkedIn canonicalises one onto the other,
    #                                so refusing the slug would refuse the
    #                                ARRIVAL. **No numeric newsletter address
    #                                is known to exist** -- all ten anchors on
    #                                the captured manager page are slug forms --
    #                                so there is no name-free spelling to
    #                                assemble, and reaching this page would
    #                                mean navigating to an href THE PAGE CHOSE,
    #                                which ``tests/test_navigation_is_never_
    #                                derived.py`` exists to refuse. The rule
    #                                the company-page wave wrote still governs:
    #                                *the list admits what the product serves,
    #                                and the package assembles only what names
    #                                nobody.* Here those two sets do not
    #                                overlap, so the door would open onto a
    #                                room nothing may walk into -- and the room
    #                                is made of other people's publications
    #                                with the author named in the address.
    #                                Census ``M C51``, ``M C80``, ``M C84``,
    #                                ``N 55``, ``N 56`` and ``P L3`` all wait
    #                                here, and they wait on that, not on a
    #                                line.
    #
    #                                THE CONDITION, SET 2026-10-10 by
    #                                NAMED-ADDRESS-NEEDS-LOG-REDACTION (the
    #                                orchestrator's call): this page is
    #                                admitted only after every log line that
    #                                records a page load writes its address as
    #                                a SHAPE, never the slug. Census M C101 is
    #                                GAP on that blocker until then.
    #
    #                                [AMENDED 2026-11-26, COMMENT ONLY:
    #                                NAME-BEARING-ADDRESS-REDACTION-SCOPE
    #                                answered that condition, and this page is
    #                                admitted since ON ITS DRAWN SLUG SHAPE, by
    #                                its own line in the LANE ADMIT5-26 block;
    #                                every spelling off that shape stays
    #                                refused, and the paragraphs above stand
    #                                as their authors wrote them.]
    #     /newsletters/              the product root, which is a family
    #     /newsletters/<slug>/analytics/   census ``M C83``, ``P L4``
    #
    #                                **AND THAT SPELLING IS UNMEASURED, which
    #                                this line looked like it was asserting.**
    #                                Nobody in this repository has seen
    #                                LinkedIn serve it. The page that lists his
    #                                newsletters links NO analytics address and
    #                                contains the word "analytics" ZERO times
    #                                in 74234 characters -- measured 2026-09-20
    #                                by ``scripts/_probe_newsletter_surface_
    #                                shape.py``, whose ``--control`` shows the
    #                                same census naming every one of those
    #                                words on a document that carries them, so
    #                                the zero is a reading rather than a dead
    #                                matcher. A second candidate exists,
    #                                ``/analytics/creator/newsletters/``, named
    #                                only in ``tests/test_analytics_creator_
    #                                boundary.py`` as a MUST-REFUSE and never
    #                                observed either.
    #
    #                                So ``M C83`` and ``P L4`` are not one
    #                                allowlist line away from anything: they
    #                                are waiting on a LIVE READ that establishes
    #                                which address serves, and an entry written
    #                                for either today would be the one thing
    #                                the paragraph at the top of this block
    #                                refuses -- a guessed address.
    #     .../newsletters/?<anything>      a query is where a filter naming a
    #                                person would arrive
    #
    # ONE REFUSAL WORTH KNOWING RATHER THAN DISCOVERING: creating a newsletter
    # is refused TWICE. ``/newsletters/create/`` contains ``/create``, which
    # is on :data:`_FORBIDDEN_URL_SUBSTRINGS` and checked BEFORE this list,
    # AND no pattern admits it. Census rows ``M C81`` and ``M C50`` need two
    # boundary changes and a WriteSpec, and none of the three is proposed
    # here. Measured at HEAD by ``scripts/_probe_newsletter_routes.py``.
    #
    # THE BADGE QUESTION IS OPEN AND IS NOT SETTLED BY THIS ENTRY. ``/mynetwork/``
    # itself is refused because opening it is BELIEVED to consume the pending
    # invitation badge; the connections sub-page was admitted on the argument
    # that a sub-page does not, and ``linkedin_connections`` does not rely on
    # the argument -- it reads the badge before and after and refuses when it
    # cannot. Any reader built on THIS address inherits that obligation, and
    # the instrument already exists: ``dom.read_invitation_badge``. This entry
    # opens the door; it does not certify that walking through it is free.
    #
    # THE PAGE IS MADE OF OTHER PEOPLE'S PUBLICATIONS AND THAT IS NOT THIS
    # LIST'S QUESTION. **This list decides what may be OPENED. The shaper
    # decides what may be SAID.** What may be said here is narrower than for
    # any sibling in this family: :func:`shape.subscription_row` publishes a
    # constant href shape and NEVER a newsletter's title, because no
    # instrument in this package can decide whether a title carries a
    # person's name -- MEASURED, and the measurement is in that function's
    # docstring rather than asserted here.
    re.compile(
        r"^https://www\.linkedin\.com/mynetwork/network-manager/newsletters/?$"
    ),
    # THE SETTINGS INDEX, AND ONLY THE INDEX. Added 2026-08-30 so that
    # linkedin_surface_census can measure it; nothing else in this package
    # builds this url.
    #
    # NO QUERY STRING AND NO SUB-PATH, and the anchoring is the whole of the
    # permission. ``/mypreferences/d/`` renders a LIST OF SECTIONS. The
    # toggles live one level down, on ``/mypreferences/d/categories/<name>``,
    # and those are refused twice over: they fail this anchored pattern, and
    # they now also contain a FORBIDDEN SUBSTRING (below). A census wants the
    # index -- which sections exist, and whether a section is url-addressed or
    # a modal -- and the index is exactly what this admits.
    #
    # THE SIDE-EFFECT RULING THAT PRECEDED THIS ENTRY, since a read surface is
    # admitted here only after one. Loading the index consumes no unread
    # counter (this surface carries no badge -- unlike notifications and
    # messaging, whose badges are MEASURED to reset on load, which is why
    # neither is a census key), emits nothing another person can observe, and
    # changes no value the account holds. Where LinkedIn interposes a re-auth
    # challenge instead of serving the page, the landing url carries
    # ``/checkpoint/`` and ``config.AUTHWALL_MARKERS`` already turns that into
    # a reported failure rather than a silent half-read. Recorded in full in
    # ``_audit/2026-08-30-linkedin-nine.md``.
    #
    # WHY NOT ``/psettings/``: it is the legacy address for the same surface
    # and nothing builds it, so it is on the forbidden list instead of here.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/d/?$"),
    # ONE NAMED SETTINGS PAGE BELOW THE INDEX. Added 2026-08-31 on the
    # operator's ruling, and the ruling's own words are the constraint: ONE
    # NAMED PAGE AT A TIME, NEVER THE FAMILY, NEVER A WILDCARD. So this is an
    # anchored pattern naming one page, not ``/mypreferences/d/[a-z-]+``, and
    # a second page needs a second deliberate edit here.
    #
    # WHY ``dark-mode`` AND NOT ONE OF THE OTHERS, because three were on the
    # table and two were refused:
    #
    # * It is a pure PER-ACCOUNT DISPLAY PREFERENCE. It has no audience, it
    #   names no third party, and rendering it emits nothing another member
    #   can observe. The page RENDERS the value the account already holds; it
    #   changes none of them.
    # * And the part that actually decided it: IT REQUIRES NO NARROWING OF ANY
    #   FORBIDDEN SUBSTRING. ``/mypreferences/d/dark-mode`` contains none of
    #   them, so the second gate is untouched and stays fully intact for the
    #   ``categories/`` family. ``/mypreferences/d/settings/language`` and
    #   ``/mypreferences/d/settings/autoplay-videos`` would each have required
    #   ``"/settings/"`` to be narrowed to buy one page, which is trading a
    #   standing refusal for a single read. They are deliberately NOT
    #   admitted, and neither is any ``categories/`` page.
    #
    # No query string and no sub-path: nothing builds either, and the
    # anchoring is what keeps this one page from becoming the family.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/d/dark-mode/?$"),
    # A SECOND NAMED SETTINGS PAGE, FOR READING ONLY: "SHARING PROFILE EDITS".
    # Admitted 2026-09-27 on the orchestrator's APPLICATION of the ruling
    # above -- ONE-NAMED-SETTINGS-PAGE-AT-A-TIME, the operator's of 2026-08-31
    # -- recorded by the live lane as an application of that ruling, not as a
    # new one (`_audit/2026-09-23-live-lane-session-1.md`, the session-2
    # preparation section).
    #
    # WHAT IT IS FOR. Condition 1 of SELF-PROFILE-EDITS-NOT-OUTWARD, as
    # amended (SELF-PROFILE-EDIT-NOTIFY-CONDITION-AMENDED): where the edit
    # dialog draws no notify control, his account-level "share profile updates
    # with your network" setting READ OFF before the edit satisfies it. LinkedIn
    # names that setting "Sharing profile edits" today -- key
    # notifyNetworkForUpdates, identifier notify_network_for_updates -- read off
    # the settings index the live lane captured in session 1.
    #
    # THE ADDRESS IS DERIVED, NOT MEASURED, and that is stated on the line it
    # buys: no capture on record draws it. LinkedIn's own settings bundle pairs
    # the old slug activity-broadcast with notify-network-for-updates in the
    # list that pairs two settings whose new addresses the index DOES draw,
    # both under /mypreferences/d/settings/. The other candidate, without
    # /settings/, is NOT admitted; if this one redirects on its first load,
    # that one gets its own admission then.
    #
    # IT BUYS PAST TWO GATES AND BOTH NAME THIS ONE ADDRESS: this line, and the
    # paired entry in _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS, which excuses
    # "/settings/" and "settings" for exactly this anchored address. Both keep
    # their full reach everywhere else -- the forbidden tuple is unchanged --
    # which is the difference from the trade the dark-mode entry above
    # declined for language and autoplay-videos: nothing is NARROWED.
    #
    # READ ONLY THROUGH THESE TWO ENTRIES. writes.assert_write_url consults
    # neither exemption table. The reader that opens it for the editor writes
    # (profile_editor.read_account_share_updates) counts and never presses.
    # SINCE 2026-10-10 ONE WRITE names this address on its own spec: lane S's
    # settings writer (set_admitted_setting, HIS-OWN-SETTINGS-NOT-OUTWARD)
    # presses the page's one switch behind the single-use grant, its spec
    # excusing "/settings/" and "settings" by equality for this address alone.
    #
    # NOT ADMITTED: a query, a sub-path, a sibling settings page, the category
    # page that lists it, the other candidate, the old /psettings/ address.
    re.compile(
        r"^https://www\.linkedin\.com/mypreferences/d/settings/"
        r"notify-network-for-updates/?$"
    ),
    # ONE ITEM PERMALINK. Added 2026-08-31 on the operator's ruling: ONE NAMED
    # ITEM PERMALINK PER CALL. It is the write surface ``react_to_item`` acts
    # on and the read surface ``linkedin_surface_census("feed_item")``
    # measures, so it is admitted with two consumers rather than none.
    #
    # THE SHAPE IS NOT INVENTED HERE. ``urn:li:[A-Za-z]+:[0-9]+`` is the
    # anchored shape ``dom.ACTIVITY_ITEMS_JS`` already requires before it will
    # emit an item key at all, so the only urns this server can build a url
    # from are the only urns this pattern admits, and the two cannot drift:
    # ``tests/test_readonly.py`` pins them equal. A percent-encoded spelling
    # matches NEITHER -- it has never been observed in this position, and a
    # shape nobody has seen is not a shape to admit.
    #
    # NO QUERY STRING, so LinkedIn's tracking parameters do not come with it
    # and neither does anything a caller appends.
    #
    # AND THE SECOND GATE THIS COST, STATED RATHER THAN GLOSSED.
    # ``"/feed/update"`` WAS on :data:`_FORBIDDEN_URL_SUBSTRINGS` and has been
    # REMOVED, because that list is substring-based and cannot express "this
    # permalink but nothing else under it" -- and the exemption table cannot
    # hold it either, since that table is keyed on an EXACT url and the urn
    # varies per call. So this family now stands on the anchored pattern
    # alone.
    #
    # WHAT THAT DOES AND DOES NOT GIVE UP, measured against the list rather
    # than argued: the destructive members of this family are ``/edit/``,
    # ``/delete``, ``/withdraw`` and ``action=``, and ALL FOUR are still on
    # the forbidden list and still checked first. So the second gate is intact
    # for everything under ``/feed/update/`` that could change anything; what
    # was given up is a blanket refusal of a surface that RENDERS one of his
    # own items. That is the trade the ruling made, and it is written here so
    # the next reader sees a decision rather than an omission.
    re.compile(
        r"^https://www\.linkedin\.com/feed/update/"
        r"urn:li:[A-Za-z]+:[0-9]+/?$"
    ),
    # THE TWO PUBLISHING COMPOSERS, admitted 2026-08-31 on the operator's
    # ruling, BY NAME AND ONE AT A TIME.
    #
    # Both were MEASURED as real anchors before being written here, which is
    # the whole of why they are addresses rather than guesses: ``Create a
    # post`` is an ``<a>`` whose href shapes to ``/preload/sharebox/`` (count
    # 1 on his profile, three readings across two days) and ``Write article``
    # is an ``<a>`` to ``/article/new/`` (count 1 on the feed, same). The
    # third composer route -- ``Start a post`` -- is a ``div[role=button]``
    # with NO href and is deliberately NOT here: reaching it needs a click on
    # a read path, which is a mutation this package does not sanction.
    #
    # THE COST THE OPERATOR CLEARED KNOWINGLY. A composer may AUTOSAVE, and
    # this server has no reachable surface on which a resulting draft could be
    # seen -- 17 candidate draft addresses were run against this very module
    # on 2026-08-31 and all 17 were refused. So opening one may leave an
    # artefact only he can find. He cleared that; the capture reports what it
    # can see and does not claim what it cannot.
    #
    # NEITHER ADMITS THIS SERVER TO PUBLISHING. Publishing needs text entry,
    # and ``fill``, ``type``, ``press`` and ``keyboard`` are on
    # :data:`_MUTATION_CALL_PATTERNS` and on no entry of
    # :data:`SANCTIONED_MUTATIONS`. An address is not a capability.
    re.compile(r"^https://www\.linkedin\.com/preload/sharebox/?$"),
    re.compile(r"^https://www\.linkedin\.com/article/new/?$"),
    # THE MESSAGE COMPOSER. Admitted 2026-08-31 on the operator's ruling, and
    # it is the narrowest admission on this list because it is the only one
    # that had to be bought past the forbidden gate.
    #
    # IT IS NOT REACHED BY SHORTENING THE FORBIDDEN LIST.
    # ``"/messaging/compose"`` STAYS on :data:`_FORBIDDEN_URL_SUBSTRINGS`
    # exactly as it was -- it is the entry that survived when the blanket
    # ``"/messaging"`` ban was narrowed on 2026-08-26 -- and this one url is
    # let past it by :data:`_FORBIDDEN_SUBSTRING_EXEMPTIONS`, an EXACT-url
    # table. So every other address in that family is refused by the same gate
    # it always was, and a second one needs a second deliberate entry.
    #
    # THE PRECONDITION THAT WAS CHECKED BEFORE THIS WAS WRITTEN. Loading
    # messaging can open a conversation LinkedIn chooses and mark a real
    # person's InMail read -- a cost paid by somebody who is not him. The
    # operator's ruling was conditioned on the messaging badge reading ZERO
    # first, and it was read first: ``Messaging, 0 new notifications``, count
    # 1, on ``/feed/`` and on his profile, 2026-08-31. With no unread message
    # there is no stranger's InMail to spend.
    re.compile(r"^https://www\.linkedin\.com/messaging/compose/?$"),
    # THE SAME COMPOSER, ADDRESSED TO ONE MEMBER BY IDENTIFIER. Added
    # 2026-09-03. The forbidden substring it carries is exempted by the
    # ANCHORED pattern in _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS, and this
    # entry is the second, independent gate -- the exemption says which
    # substring the url may carry, this says the url is a permitted read.
    #
    # IT REPLACES A MEASURED DEAD END RATHER THAN ADDING A CAPABILITY.
    # Addressing a recipient by NAME is finished: three stable live census
    # runs, and an offset instrument that found the needle at ELEVEN distinct
    # positions across ten rows with accessible names 49 to 178 characters
    # long. No anchored or positional matcher can work there. This is how one
    # person gets named deterministically instead. (``send_message``, whose
    # dead end this was admitted to replace, was RETIRED on 2026-09-27 without
    # ever loading it: no write loads this address now, and whom the composer
    # it opens has addressed has never been observed. See the note where
    # ``linkedin_send_message`` stood, in ``server.py``.)
    re.compile(
        r"^https://www\.linkedin\.com/messaging/compose/"
        r"\?profileUrn=urn%3Ali%3Afsd_profile%3A[A-Za-z0-9_-]{1,64}"
        r"&recipient=[A-Za-z0-9_-]{1,64}$"
    ),
    # HIS OWN SUBSCRIPTION PAGE. Admitted 2026-09-01 on the operator's
    # ruling, as ONE named address, and it exists to answer ONE question:
    # whether an InMail balance is a countable thing this server can read.
    #
    # WHY IT IS NEEDED AT ALL. ``send_message`` could spend a finite credit
    # (it was RETIRED on 2026-09-27, aimed by a name; ``message_from_profile``
    # stops before typing wherever a credit might be spent) whose size this
    # server does not know, and a gate that cannot tell him
    # what an action COSTS is not fully a gate -- every other write here names
    # its cost. The composer itself was captured on 2026-08-31 and DOES NOT
    # carry a balance: the control there named ``InMail`` is a
    # conversation-list FILTER PILL with aria-checked=false, sitting beside
    # Focused, Unread, Starred and Connections. So the balance is either here
    # or nowhere.
    #
    # IT NAMES NO THIRD PARTY. This is his own subscription state -- what he
    # pays for and what it includes -- and it appeared as an ordinary href on
    # his own feed and profile ("<redacted> features"), which is how it was
    # found rather than guessed.
    #
    # No query string and no sub-path: nothing builds either, and the
    # anchoring is what keeps this one page from becoming the family. In
    # particular ``/premium/`` has purchase and upgrade flows under it and
    # NONE of them is admitted here.
    re.compile(r"^https://www\.linkedin\.com/premium/my-premium/?$"),
    # HIS OWN PREMIUM KEY-SKILLS PAGE. Admitted 2026-09-20 by the
    # `premium-four` wave. **NO READER SHIPS WITH THIS EITHER**, and the reason
    # is different from the recruiter-views one above: there, the evidence was
    # unstable; here, there is none.
    #
    # THE ADDRESS WAS READ OFF LINKEDIN. Drawn on his own
    # /analytics/search-appearances/ page, ONE anchor, landmark stack
    # `main > section > a` -- product content, not global chrome.
    #
    # AND IT IS THE ONE ADDRESS IN THIS WAVE WHERE THE RAW/RENDERED GAP IS
    # VISIBLE IN THE EVIDENCE ITSELF: it occurs TWICE raw and ONCE rendered on
    # that capture, so one of its two occurrences is bundle text. A census over
    # the raw document would have reported this surface linking the page twice
    # as often as it does. That is the same measurement that put `inmail` at
    # 16-21 raw and 0 rendered, applied to an address rather than a word.
    #
    # IT CANNOT ADDRESS ANYBODY ELSE: no slug, no id, no `/in/`. The account is
    # chosen by the session cookie and by nothing in the string. `profile` here
    # is a product noun in a `/premium/` path, not a member segment -- it takes
    # no following entity, which is what `/in/<slug>` does and this does not.
    #
    # ANCHORED, NO QUERY, NO SUB-PATH. `/premium/` and every other page under
    # it stay refused, and this is the SECOND named page under that root rather
    # than the root itself -- `/premium/my-premium/` above is the first.
    #
    # THE FAMILY IS EXPENSIVE HERE AND THE NUMBER IS MEASURED. Over the drawn
    # corpus, a `/premium/<class>/` pattern admits +3 -- reaching
    # `/premium/premium-perks/` and `/premium/switcher/`, two surfaces nobody
    # has argued for -- and `/premium/.*` admits +4, adding
    # `/premium/sb/explore/`. This entry admits +1: its own address. Both
    # mutations measure +0 against `scripts/blast_radius.py`'s own corpus,
    # which holds ZERO addresses under `/premium/`, so that zero is a fact
    # about the denominator and is not cited as evidence anywhere.
    #
    # ------------------------------------------------------------------
    # WHY NO READER, STATED AS AN ABSENCE OF EVIDENCE RATHER THAN A JUDGEMENT
    #
    # **NOBODY HAS OPENED THIS PAGE AND NOTHING CAPTURED RESEMBLES IT.** The
    # two collections admitted today could be built against two captured
    # sibling job lists that agree on one card shape. There is no captured
    # sibling for a skills page: `cap-premium-hub.html` and
    # `cap-search-appearances.html` are chrome-plus-a-few-controls surfaces
    # (3346 and 2642 rendered characters), and neither contains a list of
    # skills, a ranking, or anything a key-skills reader would parse.
    #
    # So a reader here would be built from imagination, and this repository has
    # a name for that: an affordance invented in a fixture, which a reader
    # passes a test against and then finds nothing on the page. The newsletter
    # fixture's header refuses to draw an analytics route for exactly this
    # reason and says so.
    #
    # WHAT THIS ENTRY IS FOR, then: one page load by whoever next holds the
    # signed-in profile. The address is argued, bounded and measured; the shape
    # is not known and this comment does not pretend it is. **IT BUYS NO ROW
    # TODAY** and `_audit/2026-09-20-the-premium-four.md` carries that on the
    # ledger line rather than in a footnote.
    re.compile(r"^https://www\.linkedin\.com/premium/profile-key-skills/?$"),
    # HIS OWN CONNECTIONS LIST. Admitted 2026-09-03; the full argument is on
    # the paired entry in _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS, which is
    # where the interesting half lives. This is the SECOND, INDEPENDENT gate:
    # the exemption says which forbidden substrings this url may carry, and
    # this says the url is a permitted read. Neither alone admits it.
    #
    # THE PEOPLE-SEARCH SIBLING IS DELIBERATELY NOT HERE.
    # ``/search/results/people/`` is the GENERAL case where this is the
    # specific one, it has no pattern and no written reason, and the lead
    # ruled it a separate decision rather than part of this one. Recording
    # that here because the obvious later "fix" is to reach for it, exactly as
    # the people-follow list is recorded on the Manage-Pages entry above.
    #
    # NO QUERY STRING. Nothing builds one, and a query is where a filter
    # naming a person would arrive.
    re.compile(
        r"^https://www\.linkedin\.com/mynetwork/invite-connect/connections/?$"
    ),
    # Notifications list.
    re.compile(r"^https://www\.linkedin\.com/notifications/?(\?[^#]*)?$"),
    # Feed, used only as a corroborating auth measurement.
    re.compile(r"^https://www\.linkedin\.com/feed/?$"),
    # The login page, opened for the operator to sign in himself.
    re.compile(r"^https://www\.linkedin\.com/login/?(\?[^#]*)?$"),
    # A SCHOOL PAGE, ONE SEGMENT DEEP. Admitted 2026-09-05, census row 40
    # ``SCHOOL-PAGE-SURFACE``, on the ruling recorded in
    # ``_audit/2026-09-05-cheap-reads.md`` section 12 and applied here.
    #
    # THE RULING, AND THE PART OF IT THAT DOES THE WORK. This boundary's
    # sharpest refusal is about MEMBER PROFILES, and its stated cause is
    # specific rather than general: loading another member's profile leaves
    # THEM a durable record, which is not a supposition -- ``who_viewed_me``
    # reads the receiving end of exactly that signal. **That cause does not
    # transfer to an organisation page.** A school has no who-viewed-me and
    # emits no view receipt to anybody. The ruling is granted on the cause,
    # not on a feeling about how sensitive the address looks.
    #
    # ONE PATH SEGMENT AND NOTHING ELSE. No sub-path, no query. The tabs
    # under a school Page (``/people/``, ``/jobs/``, ``/posts/``) are
    # SEPARATE surfaces and ``/people/`` in particular is a roster of
    # members -- the one place under this root where the member-profile
    # cause could start to apply again. It is refused, and it is refused by
    # this anchor rather than by a promise.
    #
    # AMENDED 2026-09-24, COMMENT ONLY: ``/people/`` IS ADMITTED NOW -- by its
    # own line at the end of this tuple, on `MEMBER-ROSTERS-AS-BOUNDED-READS`,
    # and this anchor still refuses it. The member-profile cause does not
    # apply to the tab itself: a roster lists members, and no member's
    # profile loads when it does.
    #
    # A DOT IS DELIBERATELY OUTSIDE THE CHARACTER CLASS. A slug containing
    # ``.`` is a real, if uncommon, spelling, and admitting it would also
    # admit a segment of ``..`` -- which the browser normalises AWAY,
    # turning an admitted school address into some other page entirely. The
    # repository already pins ``/in/me/edit/intro/../../evil`` for that
    # class. So a dotted slug fails CLOSED here, which is a refusal to be
    # widened deliberately on evidence, never by relaxing the class.
    #
    # AMENDED 2026-09-24 (lane S follow-up, its cold verification): THE
    # SENTENCE ABOVE WAS TRUE OF A LITERAL DOT AND FALSE OF AN ENCODED ONE.
    # ``%`` is in the class, and the URL standard reads a segment of ``%2e``
    # or ``%2e%2e`` (either case) exactly as ``.`` or ``..`` -- so
    # ``/school/%2e%2e/`` was admitted and landed on the site root, one level
    # up. The lookahead refuses a segment made of nothing but one or two
    # encoded dots; every other ``%`` slug stays admitted, including the
    # percent-encoded non-ASCII names LinkedIn draws. Measured over 1705
    # addresses (the shipped corpus, the cold verifier's 1562 adversarial
    # spellings, and 96 written for this): 12 newly refused on this line, all
    # of them those six spellings with and without the slash; nothing newly
    # admitted.
    #
    # WHAT STILL REFUSES A SLUG THAT HAPPENS TO CARRY A FORBIDDEN SUBSTRING.
    # Nothing about this entry excuses gate one: a school whose slug
    # contains ``connect`` or ``invite`` refuses, and that is correct
    # fail-closed behaviour rather than a defect to route around.
    re.compile(r"^https://www\.linkedin\.com/school/(?!(?:%2[eE]){1,2}/?$)[A-Za-z0-9%\-_]{1,100}/?$"),
    # AN ORGANISATION PAGE, THE ROOT ONLY, BOTH SPELLINGS. Added 2026-09-20 for
    # ``COMPANY-PAGE-SURFACE`` -- 18 published rows, 16 filed, the largest
    # BUILD in the census and every row of it filed behind this one line.
    #
    # THE CHARACTER CLASS AND THE ANCHORING ARE THE SCHOOL ENTRY'S, BYTE FOR
    # BYTE, and that is deliberate rather than convenient. A school Page and a
    # company Page are one entity type in LinkedIn's model wearing two path
    # words. The ruling one line above turns on a CAUSE -- this boundary's
    # sharpest refusal is about member profiles, because loading one leaves
    # THEM a durable record that ``who_viewed_me`` reads the receiving end of,
    # and an ORGANISATION emits no view receipt to anybody. That cause reaches
    # here unchanged. Admitting ``/school/`` and refusing ``/company/`` would
    # be an inconsistency about a spelling.
    #
    # A COMPANY SLUG CAN BE A NAME, AND THAT IS MEASURED HERE RATHER THAN
    # WORRIED ABOUT. ``groups.py`` refuses a non-numeric segment in its own
    # words BECAUSE A SLUG IS A NAME. ``scripts/_probe_company_path_segments.py``
    # walks every HTML document this repository has committed -- 22 documents,
    # 86 hits, 28 DISTINCT segments, 21 NUMERIC and 7 SLUGS -- and one of the
    # seven is a surname with a word after it. Sole traders, eponymous firms
    # and personal brands are a category of Page, not an edge case.
    #
    # SO THE ADMISSION IS NOT BARE. ``linkedin_server/company_page.py`` is the
    # name-free shaper and it lands in THIS commit, which is the condition the
    # search-results admission was held on and is the standard this entry is
    # measured against rather than the groups one. **The numeric spelling is
    # the groups case (the address names nobody) and the slug spelling is the
    # search-results case (it can name somebody); the grant is made on the
    # stricter of the two.**
    #
    # WHY THE SLUG FORM IS IN THE PATTERN AT ALL, which is the non-obvious
    # half. The tempting narrow entry is ``/company/[0-9]{1,20}/?$`` alone --
    # the groups pattern with a different word, MEASURED to admit TWO addresses
    # against this entry's FOUR. It is not safer. LinkedIn canonicalises an
    # organisation address, so the numeric form's LANDING PAGE is the slug
    # form: a numeric-only entry admits the request and refuses the arrival,
    # and ``assert_read_url``'s refusal INTERPOLATES THE URL IT REFUSED. That
    # is not hypothetical here -- it is the defect
    # ``tests/test_navigation_is_never_derived.py`` exists for, where
    # ``/in/me/`` resolved to a decorated member path and the operator's own
    # slug went into a traceback. A narrower pattern paid for in third-party
    # slugs in exceptions, on the ordinary path, is the worse trade.
    #
    # THE REDIRECT IS THE ONE HYPOTHESIS AND IS NOT DRESSED AS ANYTHING ELSE.
    # Nobody in this repository has opened a company Page. What IS measured is
    # that BOTH spellings are addresses LinkedIn itself draws:
    # ``tests/fixtures/notifications.html`` links a Page by ``/company/5417062``
    # and every tracked posting links one by ``/company/<slug>/``.
    #
    # THE BUILDER IS NUMERIC-ONLY, WHICH IS WHERE THE ASYMMETRY LIVES.
    # ``company_page.company_page_url`` refuses anything that is not a bounded
    # run of the TEN ASCII DIGITS, reporting the SHAPE via
    # ``jobfilter.describe_shape`` and never the value. **This list admits what
    # the product serves; this package assembles only what names nobody.**
    #
    # THE BLAST RADIUS, MEASURED BEFORE THIS LANDED, with
    # ``scripts/_probe_company_family_blast.py`` over 107 concrete addresses
    # (``blast_radius.corpus()``'s 67 plus 40 company-family spellings) and
    # never a substring grep over this list. **This pattern newly admits
    # exactly FOUR addresses: its target in the slug and numeric spellings,
    # each with and without the trailing slash, and nothing else.** Zero tabs,
    # zero traversals, zero queries, zero admin paths, zero dotted segments,
    # zero urn forms, zero non-ASCII digit forms, and ``newly_refused`` empty.
    #
    # FOUR CONTROLS, so the measurement is an instrument reading rather than a
    # hope. Each was run against a COPY of this roster:
    #
    #   ``/company/\d+/?$``            SIX admitted against TWO -- the Arabic-
    #                                  Indic, Extended Arabic-Indic, Devanagari
    #                                  and fullwidth spellings of an id. The
    #                                  same defect ``groups.py`` found in
    #                                  ``str.isdigit()``, on this surface.
    #   dot inside the class           SEVEN, adding ``/company/./`` and
    #                                  ``/company/a..company/`` -- which is why
    #                                  the dot is outside it here, exactly as
    #                                  the school entry states for itself.
    #   ``/company/.*$``               THIRTY-FIVE, every one defended by
    #                                  NOTHING. See below.
    #   a needle no line carries       zero movement.
    #
    # WHAT THE FAMILY PATTERN WOULD HAVE OPENED, named because this is the
    # standing boundary trap arriving on a new root. Of its 35, three are not
    # tabs at all and none of the three carries a forbidden substring:
    #
    #     /company/setup/new/            THE FLOW THAT CREATES A PAGE. The
    #                                    denylist has ``/create`` and LinkedIn
    #                                    does not spell this one with it.
    #     /company/<x>/admin/            Page ADMINISTRATION
    #     /company/<x>/admin/dashboard/  the same, one level down
    #
    # and two are traversals whose leading segments lie about where they go --
    # one normalising onto an account-ending address and one onto a member
    # profile. The anchor is what refuses all five.
    #
    # WHAT THIS DELIBERATELY DOES NOT ADMIT, each named because a widening is
    # only narrow if its refusals are stated:
    #
    #     /company/<x>/people/     A MEMBER ROSTER. Census rows ``J 108`` and
    #                              ``N 102``, and it is out of scope by the
    #                              same ruling that put a group's roster out of
    #                              scope by name. It is refused by this anchor
    #                              and by nothing else.
    #     /company/<x>/about/      census row ``J 106``
    #     /company/<x>/jobs/       ``J 107`` -- and that row does not need it:
    #                              ``/jobs/search/?f_C=<id>`` has been admitted
    #                              since the first commit and ``jobfilter.py``
    #                              already wires it.
    #     /company/<x>/life/       ``J 109``
    #     /company/<x>/posts/      ``J 110``
    #     /company/<x>/products/   ``J 111``
    #     /company/<x>/services/   ``J 111``
    #     /company/<x>/insights/   ``J 113``/``J 114``, Premium analytics. The
    #                              posting draws this href with an
    #                              ``?insightType=HEADCOUNT`` query, so it
    #                              would need the query form as well.
    #     a query on the root      where a filter naming a person arrives
    #     /company/ and /company   the product root, which is not a Page
    #
    # NO WRITE IS BOUGHT AND NOTHING HERE FIRES ANYTHING. The two writes in
    # this blocker -- ``J 86`` ("I'm interested") and ``N 47`` (follow from the
    # Page) -- each still need their own url, their own sanction entry and
    # their own ruling. Measured the way the groups entry measured it: NO tool
    # registered in ``server.py`` takes a url, an href or a link as a
    # parameter, so no caller can steer a navigation here.
    #
    # SO THIS BUYS A PRECONDITION AND A VOCABULARY, NOT A PAGE READ, and the
    # honest reading of a widening is what it bought rather than what it
    # unblocked. No tool in this package navigates to this address today.
    # ``company_page.py`` opens nothing and has no page function.
    #
    # AND THE WARNING THAT OUTLIVES THIS ENTRY: the Page root draws an
    # organisation's own feed and, on some Pages, a module naming employees the
    # operator knows. **This list decides what may be OPENED; the shaper
    # decides what may be SAID.** Whoever writes the first reader for this
    # address owes it the strictness ``company_page.py`` already defines -- and
    # that shaper exists BEFORE the reader here, which is the one ordering the
    # search-results condition was written to force.
    #
    # **THE READER LANDED 2026-09-21, so "no tool in this package navigates to
    # this address today" above is now a dated measurement and not a standing
    # claim.** It is left as written; this is the amendment rather than an
    # edit, because a number corrected in place is a check quietly retired.
    #
    #     linkedin_server/company_root.py           the reader
    #     server.py linkedin_company_page_counts    the tool, one numeric id
    #
    # ``company_page.py`` STILL OPENS NOTHING and still has no page function --
    # its own test refuses any coroutine in it, and the reader was put in a
    # separate module precisely so that claim stays true. The vocabulary and
    # the predicate are where they were; what is new is a page function beside
    # them.
    #
    # THE MODULE NAMING EMPLOYEES IS THE ONE THE READER IS AIMED AT, and that
    # is why the strictness is spent there. The reading is a COUNT and never a
    # list -- census rows N 33 and N 54 -- and the screen-reader copy of every
    # line is STEPPED OVER inside the page, counted, and never assembled into
    # a string this process holds. ``/company/<x>/people/``, the roster that
    # would name them, is refused by this list exactly as it was.
    #
    # AMENDED 2026-09-24, COMMENT ONLY: THAT ROSTER IS ADMITTED NOW -- by its
    # own line at the end of this tuple, on `MEMBER-ROSTERS-AS-BOUNDED-READS`,
    # and not by this one, which still refuses it. The sentence above was
    # true when written. Whatever reader lands for the People tab owes it the
    # strictness spent here: a count, never a list.
    #
    # AND AMENDED AGAIN THE SAME DAY: AN ENCODED DOT SEGMENT. The class was
    # the school entry's byte for byte, dot outside, and ``%`` inside -- so
    # ``/company/%2e%2e/`` (which the URL standard reads as ``..``) was
    # admitted and landed on the site root. The cold verification of lane S's
    # follow-up found it through the roster lines, which had copied this
    # class. The same lookahead as the school entry now refuses a segment of
    # one or two encoded dots and nothing else: 12 newly refused on this line
    # over the same 1705 addresses, nothing newly admitted, percent-encoded
    # names untouched. ``company_page.slug_is_addressable`` refuses the same
    # six spellings, so the coupling test still asserts the two agree.
    re.compile(r"^https://www\.linkedin\.com/company/(?!(?:%2[eE]){1,2}/?$)[A-Za-z0-9%\-_]{1,100}/?$"),
    # THE RECOMMENDED JOB COLLECTION, ONE NAMED ADDRESS. Admitted
    # 2026-09-05, census row 75 ``JOB-COLLECTIONS-SURFACE``, on the same
    # ruling.
    #
    # IT IS LINKEDIN'S OWN CURATED FURNITURE. The collection is assembled by
    # the platform for the signed-in account; it names no member, carries no
    # id of any kind, and there is no third party at the other end of it to
    # receive a record. The member-profile cause has nothing to attach to.
    #
    # THE FAMILY IS NOT BOUGHT, AND THAT IS THE ENTIRE DISCIPLINE OF THIS
    # ENTRY. ``/jobs/collections/<name>/`` is an open-ended namespace whose
    # membership LinkedIn controls, so a pattern shaped for the family
    # admits addresses that do not exist yet and that nobody has read. One
    # named collection, and a second is a boundary change rather than a
    # maintenance edit -- the same rule the exemption tables above state for
    # themselves.
    #
    # NO QUERY AND NO SUB-PATH. Nothing in this package builds either, and a
    # pattern that accepts a query accepts whatever a caller appends.
    re.compile(r"^https://www\.linkedin\.com/jobs/collections/recommended/?$"),
    # THE TWO PREMIUM JOB COLLECTIONS. Admitted 2026-09-20 by the
    # `premium-four` wave, census rows for TOP-APPLICANT and TOP-CHOICE.
    #
    # THE ENTRY ABOVE ANTICIPATED THIS EXACT EDIT AND SET ITS PRICE: *"One
    # named collection, and a second is a boundary change rather than a
    # maintenance edit."* This is that boundary change, made deliberately,
    # with the evidence rather than by widening the line above into a family.
    # TWO NAMED ADDRESSES, TWO PATTERNS -- not one alternation, so that
    # retiring either one is a one-line deletion and neither hides inside the
    # other's argument.
    #
    # BOTH ADDRESSES WERE READ OFF LINKEDIN AND NEITHER WAS GUESSED, which is
    # the standard `/jobs/alerts/` explicitly could not meet and said so.
    # Each is an href LinkedIn SERVED to this account on his own
    # /premium/my-premium/ hub. Measured as a DRAWN ANCHOR in the stripped
    # markup, not as a substring of the bundle -- the distinction is not
    # pedantry here: `inmail` occurs 16-21 times raw and 0 times rendered on
    # this same corpus, and /premium/profile-key-skills occurs twice raw and
    # once rendered, so one of its occurrences IS bundle text.
    #
    #     capture       route                              raw strip anchor
    #     premium-hub   /jobs/collections/top-applicant      1     1      1
    #     premium-hub   /jobs/collections/top-choice         1     1      1
    #
    # THE FAMILY IS STILL NOT BOUGHT, AND THIS TIME THE COST OF BUYING IT WAS
    # MEASURED INSTEAD OF ARGUED. `scripts/drawn_route_corpus.py` builds a
    # corpus from every route shape a drawn anchor produced across six live
    # captures; `scripts/blast_radius.py` -- imported, never re-implemented --
    # then reports what each candidate newly admits over it:
    #
    #     each of these two, narrow            +1   exactly its own address
    #     MUT /jobs/collections/<class>/       +2   reaches BOTH, so a class
    #                                               pattern is these two
    #                                               entries with the argument
    #                                               deleted
    #     MUT /jobs/.*                         +3   reaches /jobs/ itself
    #
    # AND THE SHIPPED CORPUS COULD NOT HAVE TOLD US ANY OF THAT: it holds
    # ZERO addresses under /jobs/collections/, so all three of those numbers
    # measure 0 against it -- including the wildcard. That instrument's own
    # docstring names the state ("a tool that reports zero for everything is
    # indistinguishable from a broken one"), so the zero was treated as a
    # question about the denominator and not as an answer about the pattern.
    #
    # IT NAMES NOBODY, AND THAT IS STRUCTURAL RATHER THAN PROMISED. Neither
    # address carries a slug, an id, an `/in/` or any member segment: the
    # account is chosen by the session cookie and by nothing in the string.
    # The collection is LinkedIn's own curated furniture, assembled by the
    # platform for the signed-in account, and there is no third party at the
    # other end to receive a view record -- the cause `linkedin_who_viewed_me`
    # MEASURED for profile loads has nothing to attach to here.
    #
    # THE PAGE IS MADE OF POSTINGS, NOT OF PEOPLE, and the reader is bounded
    # anyway: `linkedin_server/job_collections.py` lands in the same commit
    # and publishes integers plus NUMERIC POSTING IDS ONLY, each gated on a
    # digits-only shape in Python before it is returned. No job title, company
    # name, recruiter name, location or salary is read at all -- there is
    # nothing to redact because nothing textual is taken.
    #
    # NO QUERY AND NO SUB-PATH, written under the rule the search-appearances
    # entry states about itself. Nothing in this package builds either, and a
    # pattern accepting a query accepts whatever a caller appends.
    #
    # THE SHAPE IS A HYPOTHESIS AND THIS COMMENT WILL NOT PRETEND OTHERWISE --
    # the discipline `/jobs/alerts/` set for itself, applied here. **NOBODY
    # HAS OPENED EITHER PAGE.** Everything above measures the GATE and the
    # ADDRESS; not one byte of it says what the pages DRAW. The reader is
    # built against the measured shape of their two captured siblings
    # (/jobs/collections/recommended/ and /jobs/search/, which draw one card
    # shape between them), and if the first load draws something else the
    # correct response is to fix the reader -- NOT to report that he has no
    # top-applicant postings. The reader is built so that it says which of
    # those two it is.
    re.compile(r"^https://www\.linkedin\.com/jobs/collections/top-applicant/?$"),
    re.compile(r"^https://www\.linkedin\.com/jobs/collections/top-choice/?$"),
    # THE JOB-ALERTS MANAGE PAGE, AND NOTHING ELSE UNDER THAT ROOT. Admitted
    # 2026-09-05, census row J37, blocker 36 ``JOB-ALERTS-SURFACE``.
    #
    # WHAT IT BUYS, and it is the reason this is the cheapest useful entry on
    # the job surfaces. A job alert is HIS OWN SAVED QUERY, and it is how
    # LinkedIn's matcher decides what to push at him every day. The
    # ``linkedin-jobs`` skill already parses what those alerts DELIVER into
    # his inbox -- it cannot see what they are CONFIGURED to hunt. So nothing
    # in this system can currently tell him an alert is aimed at the wrong
    # stack or the wrong geography, and every downstream email inherits that.
    # One page load answers how many alerts exist, what each searches for and
    # where each is pinned.
    #
    # THE RULING, ON THE CAUSE RATHER THAN ON A FEELING. This boundary's
    # sharpest refusal is about member profiles, and its stated cause is that
    # loading one leaves THEM a durable record. An alert list names no member,
    # emits no view receipt, and has no third party at the other end. It is
    # put through the same three-part test the settings INDEX was put through
    # on 2026-08-30 and passed on: it consumes no unread badge, changes no
    # value the account holds, and is observable by nobody else.
    #
    # THE WRITE HALF IS NOT BOUGHT AND CANNOT BE REACHED FROM HERE, measured
    # rather than promised. Create, delete and frequency/channel are each
    # refused by ``_FORBIDDEN_URL_SUBSTRINGS`` -- ``/create``, ``/delete``,
    # ``/settings/`` and the bare ``settings`` -- which is checked BEFORE this
    # list and is not shortened for a write. The shipped refusal reports both
    # gates, and for all three it says BOTH refuse. So this entry cannot
    # become a back door to them even if the shape below is later read wrong.
    #
    # AND THE FAMILY IS NOT BOUGHT, WHICH IS THE WHOLE DISCIPLINE OF THIS
    # ENTRY. ``scripts/_probe_alerts_family_pattern.py`` plants
    # ``^https://www\.linkedin\.com/jobs/alerts/.*$`` against a COPY of this
    # roster and measures what it opens: of 11 candidate spellings it admits
    # 10, and FOUR of those carry no forbidden substring at all -- an alert
    # detail page, the manage page carrying any query, an unconfirmed
    # ``manage/`` spelling, and a ``pause`` VERB. That last one is the point:
    # pausing an alert is a WRITE nobody has named, and it is defended today
    # by nothing but the absence of a rule. That is the same shape as
    # ``close-account`` under the settings root, and it is why the pattern
    # below takes no sub-path.
    #
    # NO QUERY, NO SUB-PATH, NO ID. Written under the rule the
    # search-appearances entry states about itself: entries that predate the
    # rule carry a query group, entries written under it do not, and nothing
    # here needs one.
    #
    # THE ADDRESS WAS A HYPOTHESIS AND IT HAS NOW BEEN OPENED. This paragraph
    # used to read "Nobody has opened this page", and it told a successor that
    # if the first load failed, the correct response was to CHANGE THIS
    # PATTERN rather than conclude he has no alerts. That instruction was
    # right and it is hereby carried out.
    #
    #   MEASURED 2026-09-20 by the live-capture wave, and again on a second
    #   load: this spelling is ALLOWED by the gate below and LINKEDIN
    #   REDIRECTS AWAY FROM IT. It does not 404 -- it returns a page at a
    #   DIFFERENT address, which is why a load that is scored pass/fail looks
    #   like success:
    #
    #       requested  /jobs/alerts/       landed  /jobs/jam     query: none
    #
    # **THE ENTRY BELOW IS KEPT ANYWAY**, and not out of sentiment: it is the
    # spelling LinkedIn's own Help Center documents, a caller may well try it,
    # and the redirect target is only reachable by being allowed to start the
    # navigation that redirects. Keeping it costs one dead pattern; removing
    # it would make the documented address unreachable and teach nobody why.
    #
    # ALLOWED-AND-STILL-WRONG IS A REAL CATEGORY AND THIS IS ITS SPECIMEN.
    # "Our list admits this address" is a statement about THIS FILE. Whether
    # LinkedIn serves it is a statement about LinkedIn, and no amount of
    # reading this file can answer it.
    re.compile(r"^https://www\.linkedin\.com/jobs/alerts/?$"),
    # The address the line above actually lands on. Census J 31-J 36 and J 41.
    #
    # NOT GUESSED AND NOT GUESSABLE -- and the second half is the point. The
    # 2026-09-05 probe narrowed the landing to ``/jobs/<three characters>``
    # and then enumerated SIXTEEN three-letter spellings against it: all, new,
    # set, top, job, alt, hub, sub, rec, sav, pre, JAT, jat, mgr, geo, r-r.
    # **``jam`` is not among them**, and the row sat dead for fifteen days
    # behind a search space that looked small enough to guess. It was closed
    # by RECORDING THE LANDING URL of one load. Enumerating candidates is not
    # a substitute for reading where the browser went.
    #
    # NO SUB-PATH, NO QUERY, NO ID, and the no-sub-path part is load-bearing
    # for exactly the reason the entry above states about its own family: a
    # ``pause`` verb under this root would be a WRITE nobody has named,
    # defended by nothing but the absence of a rule. Measured over eight
    # spellings, 8 of 8 as intended -- the bare page admitted with and without
    # its trailing slash; an alert id, a ``manage`` sub-path, ``pause``,
    # ``delete``, any query and a sibling three-letter root all refused.
    #
    # IT CARRIES NO FORBIDDEN SUBSTRING, checked rather than assumed, and it
    # names nobody: three literal characters.
    #
    # WHAT IT BUYS: the READ precondition for all seven alert rows, which are
    # writes and stay refused. Nothing here creates, edits, deletes, pauses or
    # re-schedules an alert.
    re.compile(r"^https://www\.linkedin\.com/jobs/jam/?$"),
    # The role-play scenario LISTING. Census J 136 / J 137 / J 138, which ask
    # whether a past practice-interview session's readiness score, summary and
    # transcript have a stable address.
    #
    # THE ADDRESS WAS NOT GUESSED, AND THIS IS THE DIFFERENCE FROM THE ENTRY
    # ABOVE. On 2026-09-20 a live capture of /premium/my-premium/ found the
    # sibling drawn on his own hub -- exactly one role-play anchor, in product
    # content five sections deep, not in chrome. LinkedIn serves this family to
    # this account. What was a hypothesis was only the SPELLING WITHOUT
    # ``/new/``, and it was OPENED the same hour rather than left standing:
    #
    #   IT SERVES. Landed as requested, no redirect, no login wall, no 404 or
    #   error copy; a known-served control was read first in the same session
    #   and reported SERVED, so the instrument could distinguish the two.
    #
    #   AND IT DRAWS NOTHING. 673538 bytes, 1135 characters of rendered text,
    #   24 anchors, 26 buttons, 6 headings -- and ``<main>`` holds SEVENTEEN
    #   CHARACTERS, two words, one percent of the page's own rendered text.
    #   Sampled three times over 25 seconds, byte-identical each time, so it
    #   is not a hydration race. No scenario list, no history, and no
    #   empty-state or error message either -- fifteen empty/error needles
    #   all silent.
    #
    # SO THE ENTRY IS KEPT, AND IT DELIVERS NO ROW TODAY. That is recorded
    # rather than softened: this is the ``/in/me/details/interests/`` lesson
    # arriving in a new shape -- there, an admitted address REDIRECTED; here
    # one serves and is empty, which looks like coverage and is not. It stays
    # because the emptiness IS the measurement and re-taking it is one rerun,
    # and because the member-side experiment flag reads ``control`` on this
    # account, which is the leading explanation for an empty main with no
    # empty-state copy -- an INFERENCE, named as one, not a measurement.
    #
    # WHY THE LISTING AND NOT THE ROUTE THAT IS ACTUALLY DRAWN. The drawn one
    # is ``/learning/role-play/scenarios/new/`` and pressing it starts a
    # session. That is the SAME CLASS as ``/article/newsletter/new/``, which
    # `_audit/2026-09-20-newsletter-built.md` refused because opening a
    # composer may autosave something this server has no surface to detect --
    # and the case is stronger here, because a role-play session is a live
    # product interaction that asks for a microphone. **This pattern takes NO
    # SUB-PATH, so it does not admit ``/new/``.** That is load-bearing rather
    # than incidental: the family this entry buys is one page, and the one
    # address in the family that could start something stays refused.
    #
    # NO QUERY, NO SUB-PATH, NO ID, under the rule the search-appearances
    # entry states about itself. Nothing here needs one.
    #
    # IT NAMES NOBODY. Every segment is a literal; there is no member,
    # organisation or school position in it, which is what refused the
    # newsletter slug next door.
    re.compile(r"^https://www\.linkedin\.com/learning/role-play/scenarios/?$"),
    # THE PEOPLE SEARCH, admitted 2026-09-20 WITH its shaper and its tool, and
    # this is the first admission on a THIRD-PARTY-DENSE surface.
    #
    # `_audit/2026-09-19-two-census-conventions-ruled.md` section 6 grants
    # `SEARCH-RESULTS-SURFACE` in principle on five binding conditions. This
    # line is the admission half of condition 1, whose other half --
    # `linkedin_server/search_results.py` and the tool that calls it -- lands
    # in the same commit. **THE RULING SAYS ADMITTING WITHOUT THE SHAPER DOES
    # NOT PARTIALLY SATISFY IT, IT VIOLATES IT.** If a future edit ever
    # removes the tool, remove this line with it.
    #
    # WHY THIS SPELLING AND NOT A FAMILY. Condition 2 originally read
    # ANCHORED; it was AMENDED to CLOSED PATH SEGMENTS because anchoring was
    # measured to do none of the work assigned to it --
    # `^https://www.linkedin.com/search/.*$`, anchored at BOTH ends, admits
    # exactly what the bare prefix admits. Re-measured 2026-09-20 by
    # `scripts/_probe_search_admission_blast_radius.py` over a 90-address
    # corpus, against the 41 patterns then on disk:
    #
    #     S1  people only, this line               newly admits   5
    #     S2b people|groups|events                 newly admits   7
    #     W1  /search/.*$ anchored  (NOT proposed) newly admits  18
    #     W2  /search/ prefix       (NOT proposed) newly admits  18
    #
    # **The number that carries information is 18 against 5.** No forbidden
    # substring names ANY `/search/` address, so everything in that column is
    # defended by nothing but the absence of a rule -- including the address
    # this entry is for, which is why the shaper is the condition and not the
    # allowlist.
    #
    # AND THE WILDCARD'S EXTRA FIFTEEN INCLUDE AN ACCOUNT-ENDING ADDRESS.
    # `/search/results/people/../../mypreferences/d/close-account` is admitted
    # by W1 and W2 and named by no forbidden substring: the denylist refuses
    # its siblings `/psettings/` and `/invite` and misses this one. A closed
    # segment cannot be followed by `..`, so this entry refuses it -- **the
    # anchor is not what refuses it, the closed spelling is.**
    #
    # WHY PEOPLE ONLY, WHEN THREE MORE ROWS SIT ONE ALTERNATION AWAY. 16 of
    # the blocker's 20 reads are the people vertical; S2b would serve 19. S1
    # is taken because this is the precedent-setting admission on the
    # platform's densest third-party surface, because it introduces no new
    # shape to review -- `(\?[^#]*)?$` is what `/jobs/search/` and
    # `/notifications/` already carry -- and because widening has a named
    # route: the ruling's own reopening clause treats "the narrow pattern is
    # too narrow to serve the rows" as a REQUEST TO WIDEN that gets its own
    # blast radius. Groups and events should take that route rather than ride
    # in on this one.
    #
    # IT NAMES NOBODY. Every segment is a literal. The query is admitted as a
    # shape and never read by this server: the tool that consumes this address
    # sends no query at all, and the shaper drops any query before it reads a
    # segment and reports only that one was PRESENT.
    # AMENDED 2026-09-24, COMMENT ONLY -- THIS LINE AND THE TWO NAMED ABOVE ARE
    # UNCHANGED: the tool now SENDS a query, composed by
    # `people_search.compose` from its own arguments only under
    # D1-SEARCH-AS-READS and OTHER-MEMBER-IDS-AS-READS, and every spelling it
    # composes is admitted by THIS pattern as it stands (driven over a corpus
    # in `tests/test_people_search_readers.py`). The shaper still drops every
    # result anchor's query before reading a segment.
    #
    # THE ROLLBACK IS THIS LINE. `tests/test_search_admission_blast_radius.py`
    # pins both directions and its `MUST_STAY_REFUSED` set -- which includes
    # every sibling vertical -- must stay green with this entry present.
    #
    # WIDENED 2026-09-24 TO FOUR CLOSED SEGMENTS, on `D2-SEARCH-VERTICALS-
    # WIDENED` (the orchestrator's delegated call, `_audit/2026-09-24-rulings-
    # search-verticals-rosters-passive-costs.md`). "WHY PEOPLE ONLY" above
    # sends groups and events along a named route -- a request to widen, with
    # its own blast radius -- and this is that route. `companies` rides in
    # because `N 104` needs it, which answers the one reason the 2026-09-19
    # preconditions preferred dropping it. The spelling is that measurement's
    # S2: a closed alternation of four literal words, never a `/search/`
    # prefix, which is what `SEARCH-CONDITION-2-CLOSED` demands.
    #
    # THE BLAST RADIUS, MEASURED BEFORE THIS LINE CHANGED, by
    # `scripts/_probe_search_admission_blast_radius.py` over its 90-address
    # corpus against the 49 patterns then on disk: S2 newly admits exactly
    # THREE addresses -- the companies, groups and events keyword spellings --
    # and no traversal, no `all` tab and no other vertical. The two wildcards
    # it carries as counterfactuals newly admit 13 each, the account-ending
    # traversal among them. The closed alternation still cannot be followed
    # by `..`, so every traversal spelling above stays refused from all four
    # words; `tests/test_d2_search_verticals.py` drives each.
    #
    # `MUST_STAY_REFUSED` NO LONGER LISTS THE THREE, on
    # `MUST-STAY-REFUSED-ENTRIES-COME-OUT`: those entries assumed S1 and the
    # ruling said they come out. The account-ending and third-party families
    # stay in it, and the content, schools and jobs verticals move to a block
    # marked with the choice they assume. The rollback is still this line:
    # its people-only spelling, with that file's inverted assertions put back.
    #
    # CONDITION 1 FOR THE THREE NEW WORDS, stated rather than assumed. THE
    # NAME-FREE SHAPER IS THE SHIPPED ONE: `search_results.read_results` and
    # `read_filters` build what they return out of integer accumulators
    # whatever page they meet, so a companies, groups or events results page
    # can put no string into them -- the 2026-09-20 argument, "a shaper that
    # is completely wrong about this page still cannot emit a name", proven on
    # hostile payloads by `tests/test_the_search_shaper_emits_no_name.py`.
    # WHAT DOES NOT EXIST IS A TOOL FOR THE THREE. The ruling says "each then
    # needs a reader", and readers here are built against captures only, which
    # this admission is the precondition for: every capture goes through
    # `BROWSER.goto`, which calls `assert_read_url`. So no package code opens
    # them today. `search_verticals.compose` builds their addresses from a
    # tool's arguments and nothing in the package imports it
    # (`tests/test_every_orphan_module_is_ruled.py` holds it unwired, with
    # this condition as the reason), and `tests/test_d2_search_verticals.py`
    # pins that the one search tool composes the people vertical only. THE
    # FIRST TOOL THAT OPENS ONE OF THE THREE LANDS WITH ITS NAME-FREE READER
    # IN THE SAME COMMIT -- condition 1's own words, applied to the first read
    # rather than to the address.
    re.compile(r"^https://www\.linkedin\.com/search/results/(people|companies|groups|events)/?(\?[^#]*)?$"),
    # ======================================================================
    # FIVE SELF-SCOPED READ PAGES, admitted 2026-09-23 by lane L1 (refused
    # reads). Full per-row record: `_audit/2026-09-23-lane-l1-refused-reads.md`.
    #
    # WHAT THE FIVE HAVE IN COMMON, AND IT IS THE WHOLE ARGUMENT. Each is a
    # page of HIS OWN account: three carry no member segment at all -- the
    # account is chosen by the session cookie and by nothing in the string --
    # and two carry the literal `me`, the one member segment that can only
    # ever reach whoever is signed in. None carries a forbidden substring
    # (checked, not assumed), so gate one is untouched for all five, and no
    # exemption table was edited.
    #
    # WHAT THEY DO NOT HAVE IN COMMON, stated per entry below: FOUR were read
    # off LinkedIn as drawn anchors, and ONE (`/recent-activity/articles/`)
    # was NAMED by the census and never seen drawn. That one is admitted on
    # the precedent `/in/me/details/interests/` and `/jobs/alerts/` set --
    # a self-owned address opened once to find out, rather than refused
    # until someone guesses where it lands -- and it says so on its line.
    #
    # EACH IS ONE LINE, for attribution: the invariant's re-freeze ledger
    # hashes the tuple minus exactly these lines and gets the prior digest.
    #
    # BLAST RADIUS, measured with `scripts/blast_radius.newly_admitted` --
    # imported, never re-implemented -- over its own 67-address corpus plus 75
    # family spellings (142 tested): EACH of the five newly admits exactly TWO
    # addresses, its own target with and without the trailing slash, and
    # nothing else; `newly_refused` is empty for all five. Controls, run the
    # same way: an `/analytics/.*` family pattern admits 22, including a
    # traversal onto `/mypreferences/d/close-account`; an `/in/me/.*` family
    # admits 16, including a traversal onto a THIRD PARTY's profile; a
    # `/dashboard/.*` family admits 5 with the same close-account traversal;
    # `\d+` in place of `[0-9]{1,20}` admits Arabic-Indic and fullwidth digit
    # spellings (5 against 2); and a needle no line carries moves nothing.
    # The anchors and the closed segments are what refuse every one of those.
    #
    # WHAT OPENING THEM COSTS, and what is NOT measured. Every one is reached
    # in the product by an ordinary `<a href>` -- a GET navigation, the act a
    # person performs by clicking the link on his own profile. No press, no
    # form, no composer. Analytics pages of this account were measured to
    # move no counter (`/analytics/creator/content/`: the invitation badge
    # read before and after, twice, unmoved). THAT IS A SIBLING'S
    # MEASUREMENT, NOT THESE PAGES'. None of the five has been loaded by this
    # server; the first load belongs to the live lane and brackets the badge.
    #
    # THE BOUNDARY DECIDES WHAT MAY BE OPENED; THE SHAPER DECIDES WHAT MAY BE
    # SAID. Two of these pages hold values that must never be printed (his
    # contact details) or aggregates of other people (audience and per-post
    # demographics). Neither fact is a reason to refuse the ADDRESS -- the
    # admitted `/analytics/profile-views/` is the harder case -- and each is
    # an obligation on any reader, stated on its line.
    # ----------------------------------------------------------------------
    # P A25 -- his CONTACT INFO overlay, `/in/me/` form only. Drawn as a real
    # anchor labelled "Contact info" on his own profile: once in each of the
    # tracked fixtures `tests/fixtures/profile_topcard.html` and its
    # `_hydrated` sibling (slug form, sanitised), once on the 2026-09-20
    # profile capture, and named in `dom.PROFILE_EDITOR_HREFS` as measured
    # on `/in/me/` 2026-08-30. RULED, not argued: `PROFILE-EDITOR-ADDRESSES-
    # ALLOWED` (2026-08-31) -- his own profile's editor surfaces are his to
    # open -- and this is the intro editor's `/in/me/` discipline applied
    # again, because a pattern that can name anybody but him is refused on
    # that ground alone. It is a NAVIGATION to the overlay, not the press the
    # disclosing-press ruling refused (that control declares nothing); the
    # edit pencil inside stays unpressed and every contact write stays a
    # write. PAYLOAD: email, phone, website, birthday -- NONE may cross back.
    # A reader here returns closed-vocabulary presence and integers, the rule
    # `scripts/_probe_contact_info_panel.py` already states. NOT admitted:
    # any other member's overlay, `/in/me/overlay/` or any other overlay, a
    # query, a sub-path, and `/in/me/edit/contact-info/` (still `/edit/`).
    re.compile(r"^https://www\.linkedin\.com/in/me/overlay/contact-info/?$"),
    # P G6, M C38 -- ONE POST'S analytics, by its ACTIVITY urn. Drawn by
    # LinkedIn on two pages this server already opens: twice on
    # `/analytics/creator/content/` (reproduced in the tracked
    # `tests/fixtures/synthetic/creator_content_addresses.html`; the marker
    # is `item_addresses.POST_SUMMARY_MARKER`) and three times on his own
    # profile's activity rail, each anchor reading "<n> impressions / View
    # analytics". EVERY drawn instance is `urn:li:activity:`, so that is the
    # only urn type admitted: `share` and `ugcPost` are refused, as is a
    # percent-encoded urn. The digit run is CLOSED -- the ten ASCII digits,
    # at most 20, the groups entry's bound -- because `\d` admits other
    # scripts' digits. The address names a POST, not a member, and every
    # drawn instance sits beside one of HIS posts, on his profile or on his
    # own analytics page. NOT admitted: the bare
    # `/analytics/post-summary/`, any sub-path (a demographics tab would be
    # its own decision), any query. The per-post page reports viewer
    # demographics -- other people, aggregated -- so a reader owes
    # `census_shape` plus `census_redact_rare`, exactly as the creator-content
    # entry above states for its own surface.
    re.compile(r"^https://www\.linkedin\.com/analytics/post-summary/urn:li:activity:[0-9]{1,20}/?$"),
    # P L1 -- his AUDIENCE analytics. Drawn on `/analytics/creator/content/`
    # as the analytics nav's "Audience analytics" anchor (the tracked
    # synthetic fixture reproduces it), and filed by the 2026-09-20 live
    # capture (section 12.8) as a candidate meeting the standard the
    # role-play admission was granted on: "name-free, same-origin, and
    # served-adjacent". `tests/test_analytics_creator_boundary.py` pinned it
    # refused with the words "a reason to CONSIDER an address, never a reason
    # to have admitted it"; this line is the consideration, with its own
    # argument, rather than inheritance from the neighbour. The parent
    # `/analytics/creator/` and the sibling `/analytics/creator/top-posts/`
    # (drawn too, and no census row of this lane's) stay refused. The page is
    # follower DEMOGRAPHICS, aggregated -- the reader's obligation, not the
    # address's objection.
    re.compile(r"^https://www\.linkedin\.com/analytics/creator/audience/?$"),
    # P L8 -- his ANALYTICS HUB. The tie to the row is LinkedIn's own words,
    # not an inference: the tracked `tests/fixtures/profile_topcard_hydrated.
    # html` draws `/dashboard/` as an anchor whose accessible name is "Show
    # all analytics", and the analytics nav on `/analytics/creator/content/`
    # draws the same address as its "Overview" tab. The analytics TREE ROOT
    # `/analytics/` is a different address and stays refused -- one named
    # page at a time. No sub-path (a `/dashboard/<x>/` would be a tool or a
    # setting nobody has named) and no query. This pattern is anchored at the
    # host, so `/company/<x>/admin/dashboard/` -- Page administration -- is
    # not reachable through it.
    re.compile(r"^https://www\.linkedin\.com/dashboard/?$"),
    # M C48 -- his ARTICLES list, `/in/me/` form only. THE ONE NAMED ADDRESS
    # OF THE FIVE: the census row's own cell spells it and measured it
    # refused (2026-09-19), and NO capture on disk draws it. What IS drawn is
    # its parent family -- his own profile draws `/in/<him>/recent-activity/
    # all/` as "Show all posts". Admitted on the interests / job-alerts
    # precedent: a self-owned address whose first load says whether LinkedIn
    # serves it, and if it redirects the line widens nothing. NOT admitted:
    # `/recent-activity/all/`, `/comments/` or `/reactions/` (other people's
    # posts he acted on), any other member's activity, a query, a sub-path.
    # (`/recent-activity/all/` WAS ADMITTED 2026-09-24 by its own line below,
    # on the orchestrator's order; `/comments/` and `/reactions/` still are
    # not.)
    re.compile(r"^https://www\.linkedin\.com/in/me/recent-activity/articles/?$"),
    # M C85 -- his ALL-ACTIVITY list, `/in/me/` form only. ADMITTED 2026-09-24
    # by the live lane on the orchestrator's integration order of that day,
    # Part 2 (d): "Admit /in/me/recent-activity/all/ (his own activity, a
    # closed segment) so his own poll posts can be found." The row's own
    # address source is DECIDED (orchestrator-delegated, 2026-09-23): only
    # one of HIS OWN posts is used. His profile's activity rail draws 8 items
    # and none was a poll (session 1); this is the list the rail's "Show all
    # posts" anchor opens -- DRAWN on his own profile as
    # `/in/<him>/recent-activity/all/`, which is why the parent was named when
    # the articles line above was admitted. Its sibling `/recent-activity/
    # articles/` SERVED EXACTLY on its first load (session 1, load 12: no
    # redirect), so the `/in/me/` form is expected to be the address the page
    # keeps; the first load here says so or not, and a redirect widens
    # nothing. THE BOUNDARY DECIDES WHAT MAY BE OPENED; THE SHAPER DECIDES
    # WHAT MAY BE SAID: the list can draw OTHER people's posts he reposted, so
    # a reader owes the feed-content ruling's "counts and relations only,
    # never text or names". NOT admitted: `/comments/` and `/reactions/`
    # (other people's posts he acted on), the other activity tabs, the
    # activity root, any other member's activity, a query, a sub-path.
    re.compile(r"^https://www\.linkedin\.com/in/me/recent-activity/all/?$"),
    # ======================================================================
    # REVIEW (lane L1, 2026-09-23) -- P L2b, HIS OWN FOLLOWER LIST. This line
    # is HALF of a two-gate admission; the other half is the paired entry in
    # `_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS`, and NEITHER ALONE ADMITS IT.
    # It shipped in a commit whose subject starts `REVIEW:` because it buys
    # a read past a write guard, and that is the operator's look to give.
    #
    # THE SPEC IS NOT THIS LANE'S. `_audit/2026-09-05-network-tail.md` section
    # 2 wrote it -- "allowlist +2, exemptions +2, denylist UNCHANGED" -- for
    # the follower list AND the following list, and handed it over unapplied.
    # This applies ONE of the two: the follower list is census `P L2b`, the
    # lane's row; the following list is `N 38`'s and stays refused, by
    # `/follow`, exactly as before (pinned, not assumed).
    #
    # **AND A WRITTEN STANCE POINTS THE OTHER WAY, QUOTED SO THE REVIEW SEES
    # IT.** The Manage-Pages entry above says of this family: "the right
    # response to the luck running out is to leave the people list unread,
    # never to shorten the forbidden list". This does not shorten the
    # forbidden list -- `/follow` keeps its full reach -- but it does READ a
    # people list. The passage was written about the FOLLOWING list, and the
    # census files `N 38` EXCLUDED-RULED on it. Whether it reaches the list
    # of people who follow HIM is exactly what this REVIEW asks the operator;
    # the lane does not answer it for him. If it merges, `N 44` (this row's
    # network-slice twin) says the list route is refused -- that sentence
    # goes stale and is its owner's to correct.
    #
    # A WRITE GUARD MATCHING A READ ADDRESS, the connections-list shape
    # again. `/follow` is forbidden to stop this server FOLLOWING somebody.
    # This page follows nobody: it lists the people who already follow HIM.
    #
    # THE BASIS IS NAMED, AND THIS COMMENT WILL NOT DRESS IT UP. No capture on
    # disk draws this address as an anchor. What corroborates the FAMILY is
    # LinkedIn's own bundle: every capture carries the i18n namespace
    # `mynetwork/templates/network-manager/people-follow/following` -- the
    # sibling leaf, not this one. The first load settles whether LinkedIn
    # serves it (live-lane key `followers`), and the invitation badge is
    # bracketed around it, because `/mynetwork/` itself was refused on a
    # measured badge cost and this is a sub-page of that tree.
    #
    # NO QUERY STRING -- a query is where a filter naming a person arrives --
    # and no sub-path. THE PAGE IS A LIST OF PEOPLE: a reader owes COUNTS AND
    # RELATIONS ONLY, structurally, the `groups.py` way; `census_substitute`
    # returns a name unchanged, so no shape guard saves a reader here.
    re.compile(r"^https://www\.linkedin\.com/mynetwork/network-manager/people-follow/followers/?$"),
    # ======================================================================
    # LANE A (la-admissions-lead, 2026-10-10) -- PAGES OF HIS OWN ACCOUNT READ
    # PAST A SUBSTRING WRITTEN TO STOP AN ACT. Ruling
    # READ-PAST-AN-ACT-SUBSTRING (orchestrator, 2026-09-28; registered in
    # `_audit/2026-09-28-rulings-build-classes.md` section 5). Record:
    # `_audit/2026-09-28-lane-a-admissions.md`.
    #
    # EACH LINE BELOW IS HALF OF A TWO-GATE ADMISSION. Its other half is the
    # paired lane A entry in `_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS`, which
    # excuses exactly the one forbidden substring that address carries, for
    # exactly that anchored address. NEITHER HALF ALONE ADMITS ANYTHING, and
    # the forbidden tuple is unchanged: every substring keeps its full reach
    # on every other spelling and every sibling path (pinned in
    # `tests/test_lane_a_admissions.py`, each control shown failing).
    #
    # THE GROUND IS RECORDED, NOT ASSUMED. "invitation" and "/follow" were in
    # the forbidden tuple of the server's first commit (1a94cf9, 2026-08-21),
    # whose only recorded argument is that tuple's own comment and the
    # message "so a keyword cannot become a navigation to an action url": a
    # fence against SENDING an invitation and FOLLOWING somebody. Ruling (b)
    # of 2026-09-23 withdrew the read-only rule that fence served. Neither
    # page sends or follows anything; each lists what he already manages.
    #
    # NO QUERY STRING AND NO SUB-PATH on any line: a query is where a filter
    # naming a person would arrive, and nothing builds one. Every control on
    # these pages stays refused by the press gate unless a press is
    # separately permitted. THE PAGES LIST OTHER PEOPLE: a reader owes
    # NAMES-AT-RUNTIME and PEOPLE-DATA-MITIGATIONS (`people_data.py`), and the
    # pending-invitation badge a load may clear is a passive cost
    # (D5-PASSIVE-COST-IS-NOT-A-ROW), bracketed by the reader as
    # `linkedin_connections` brackets it.
    #
    # The invitation manager, received tab (census N 13, N 14, N 19). NAMED:
    # the census and `send_invitation`'s own unverifiable block spell it; no
    # capture draws it. If it redirects (to a `received/` leaf), the landing
    # is recorded and that spelling gets its own line then. KEPT 2026-10-10
    # by RECEIVED-INVITATIONS-READ-STAYS-ADMITTED: whatever a read changes in
    # an invitation's seen state is a passive cost, UNMEASURED on those rows,
    # reopened when a capture shows the sender can see it. [AMENDED
    # 2026-11-27, COMMENT ONLY: it does -- live session 12, load 28, landed on
    # the `received` leaf -- and that spelling's own line is the next one.]
    re.compile(r"^https://www\.linkedin\.com/mynetwork/invitation-manager/?$"),
    # LANE NET7 (2026-11-27), on the orchestrator's ruling of 13:25 ("one
    # reader must not be split across two lanes"): the received tab's own
    # leaf, where LinkedIn now lands the line above (live session 12, load
    # 28: redirected one level deeper, the tab strip's `Received` link
    # current at this spelling). The same page and the same read -- census
    # N 13, N 14, N 19 -- under the same rulings: READ-PAST-AN-ACT-SUBSTRING
    # (one anchored line, its one exemption below excusing exactly
    # "invitation", the tuple unchanged), RECEIVED-INVITATIONS-READ-STAYS-
    # ADMITTED and RECEIVED-BADGE-IS-THE-READS-COST. No query, no sub-path.
    re.compile(r"^https://www\.linkedin\.com/mynetwork/invitation-manager/received/?$"),
    # The invitation manager, sent tab (census N 9, N 11). NAMED, as above.
    re.compile(r"^https://www\.linkedin\.com/mynetwork/invitation-manager/sent/?$"),
    # The people he follows (census N 38). NAMED: this module's own
    # Manage-Pages entry spells it, and LinkedIn's bundle carries its i18n
    # namespace on every capture. That entry's sentence -- "leave the people
    # list unread, never ... shorten the forbidden list" -- is an allowlist
    # comment, not a ruling (D3-UNREGISTERED-REFUSAL-IS-NOT-A-RULING); this
    # line reads the list and shortens nothing.
    re.compile(r"^https://www\.linkedin\.com/mynetwork/network-manager/people-follow/following/?$"),
    # His job application settings (census P M2, P M4, P M5, P M6, P M12,
    # J 71, J 72, J 73): saved resumes and screening answers. DRAWN, not
    # inferred: `tests/fixtures/synthetic/drawn_routes.txt` carries it, an
    # anchor on a surface captured live 2026-09-20. It trips TWO substrings
    # and the paired exemption excuses both, for this address alone:
    # "/jobs/application", the first commit's fence against APPLYING (census
    # P M1: "no argument recorded"), and "settings", the 2026-09-03 second
    # gate over the toggle-bearing settings family. A settings page is
    # admitted by name (ONE-NAMED-SETTINGS-PAGE-AT-A-TIME); this line names
    # one. Every resume delete, upload and answer edit on it stays refused by
    # the press gate and is a write with its own spec.
    re.compile(r"^https://www\.linkedin\.com/jobs/application-settings/?$"),
    # TWO MORE NAMED SETTINGS PAGES, each by its exact address and each paired
    # with an exemption excusing the one substring it trips; a commit of their
    # own, because how many named pages ONE-NAMED-SETTINGS-PAGE-AT-A-TIME
    # allows at once is the orchestrator's reading (the record, section 7).
    # RATIFIED 2026-10-10 by NAMED-SETTINGS-PAGES-RATIFIED, with the
    # application-settings page above: each page named exactly, in its own
    # commit, is within that ruling, and no pattern widens.
    #
    # The people and Pages he unfollowed (census N 39). MEASURED: the census
    # cell records the address "found live and written down". It trips
    # "/unfollow", the first commit's fence against UNFOLLOWING; the page
    # unfollows nobody. Re-following from it is curation of his own feed
    # (HIS-OWN-CURATION-NOT-OUTWARD), a write with its own spec; the press
    # gate refuses it here. The page lists other people: NAMES-AT-RUNTIME.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/d/unfollowed/?$"),
    # His advertising-data settings page (census P P15). MEASURED: drawn on
    # the settings index as its "Advertising data" link (the live lane's
    # capture, 2026-09-23). It trips "/mypreferences/d/categories/", whose
    # recorded ground (42e90e3, 2026-08-30) is that "the category pages carry
    # the toggles" -- a write. Reading the page presses none of them, and
    # every other category page stays refused on that substring.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/d/categories/ads/?$"),
    # ----------------------------------------------------------------------
    # LANE A, CONTINUED -- PAGES REFUSED BY ALLOWLIST SILENCE ALONE, admitted
    # on the same ruling's second clause: "A page refused by allowlist SILENCE
    # alone, with no substring, is admitted the same way when a row needs it
    # and no ruling holds it." Each address below is one LinkedIn DRAWS
    # (record, section 3.4, names the capture or fixture for each), each line
    # is exact and anchored, and none crosses a forbidden substring. No query
    # unless the line says so, and where it does, the values come from a
    # tool's arguments (D1-SEARCH-AS-READS), never from a page. Nothing in the
    # package composes most of these yet; each waits on a capture
    # (`_audit/_census/capture-queue-reads.tsv`).
    #
    # His own profile's Featured detail page (census P S1), drawn on his
    # profile as the Featured card's detail link; its siblings under
    # /in/me/details/ are read already.
    re.compile(r"^https://www\.linkedin\.com/in/me/details/featured/?$"),
    # One skill's insight page on his own profile (census P S3), drawn on
    # each skill card of the tracked skills fixture with a small integer
    # segment. The segment comes from a tool's arguments, never a page.
    re.compile(r"^https://www\.linkedin\.com/in/me/skill-insights/[0-9]{1,4}/?$"),
    # Premium networking suggestions for his job search (census N 199),
    # drawn in a notification. A list of people: NAMES-AT-RUNTIME.
    re.compile(r"^https://www\.linkedin\.com/premium/matches/?$"),
    # His job tracker's other three stages (census J 50, J 51, J 52), the
    # tokens LinkedIn's own payload names (the stage entry above records
    # them); the closed list there is untouched, each stage its own line.
    re.compile(r"^https://www\.linkedin\.com/jobs-tracker/\?stage=interview$"),
    re.compile(r"^https://www\.linkedin\.com/jobs-tracker/\?stage=archived$"),
    re.compile(r"^https://www\.linkedin\.com/jobs-tracker/\?stage=clicked_apply$"),
    # LinkedIn's AI job search (census J 16), drawn by his recent-search
    # anchors and the alert notifications. Any query, as the classic search
    # line above takes one; the forbidden tuple still runs first, so the
    # alert links themselves -- which carry alertAction= -- stay refused on
    # "action=".
    re.compile(r"^https://www\.linkedin\.com/jobs/search-results/?(\?[^#]*)?$"),
    # Premium career insights for a role (census J 160), drawn on the
    # search-appearances page with job_title and location keys.
    re.compile(r"^https://www\.linkedin\.com/explore-career-insights/?(\?[^#]*)?$"),
    # NOT HERE: the all-results search page (census M C93). A fifth search
    # vertical is D2-SEARCH-VERTICALS-WIDENED's to grant -- its measured scope
    # is "exactly the four" (tests/test_search_admission_blast_radius.py) --
    # not this clause's. Named to the orchestrator in the record. ANSWERED
    # 2026-10-10 by CONTENT-VERTICAL-NOT-ALL-RESULTS: the mixed /all/ page
    # stays refused, and M C93 is served by the content vertical, whose own
    # line closes this block.
    #
    # LinkedIn Learning: its home and catalogue (census J 152), his own
    # library and its in-progress list (J 154), his career-journey page
    # (J 156, the read half), each drawn in the global or the Learning nav.
    # Not a course video (playing one records progress) and not the AI coach
    # (its answers exist only after a typed question).
    re.compile(r"^https://www\.linkedin\.com/learning/?$"),
    re.compile(r"^https://www\.linkedin\.com/learning/browse/?$"),
    re.compile(r"^https://www\.linkedin\.com/learning/browse/certifications/?$"),
    re.compile(r"^https://www\.linkedin\.com/learning/me/my-library/?$"),
    re.compile(r"^https://www\.linkedin\.com/learning/me/my-library/in-progress/?$"),
    # His library's saved list (census J 175, split from J 154 by the
    # orchestrator's corrected LEARNING-ROWS-SPLIT, 2026-11-27): the tab
    # beside in-progress, refused until now by this list's silence alone --
    # it carries no forbidden substring. One exact anchored line, its control
    # in tests/test_lane_a_admissions.py (learning-saved); its landing check
    # and capture ride live session 14.
    re.compile(r"^https://www\.linkedin\.com/learning/me/my-library/saved/?$"),
    re.compile(r"^https://www\.linkedin\.com/learning/career-journey/?$"),
    # A company Page's tabs (census J 106, J 109, J 111, J 113, J 114,
    # J 165), each drawn by Pages and postings. The organisation segment is
    # the roster lines' class -- no percent, no dot, so no encoded or literal
    # dot segment reaches a traversal -- and comes from a tool's arguments.
    # The company entry above listed these as not bought, with no ground
    # beyond the row ids: allowlist silence (D3).
    re.compile(r"^https://www\.linkedin\.com/company/[A-Za-z0-9\-_]{1,100}/about/?$"),
    re.compile(r"^https://www\.linkedin\.com/company/[A-Za-z0-9\-_]{1,100}/life/?$"),
    re.compile(r"^https://www\.linkedin\.com/company/[A-Za-z0-9\-_]{1,100}/products/?$"),
    re.compile(r"^https://www\.linkedin\.com/company/[A-Za-z0-9\-_]{1,100}/product/?$"),
    re.compile(r"^https://www\.linkedin\.com/company/[A-Za-z0-9\-_]{1,100}/services/?$"),
    re.compile(r"^https://www\.linkedin\.com/company/[A-Za-z0-9\-_]{1,100}/insights/\?insightType=HEADCOUNT$"),
    re.compile(r"^https://www\.linkedin\.com/company/[A-Za-z0-9\-_]{1,100}/events/?$"),
    # A company's showcase Page and one product's own page (census J 167,
    # J 166), each drawn on company Pages.
    re.compile(r"^https://www\.linkedin\.com/showcase/[A-Za-z0-9\-_]{1,100}/?$"),
    re.compile(r"^https://www\.linkedin\.com/products/[A-Za-z0-9\-_]{1,100}/?$"),
    # The resume-tailoring page for one posting (census J 147, J 148, J 149),
    # drawn on the tracked job-detail fixtures with exactly this key. Its
    # insights exist only for an uploaded resume, which is a write.
    re.compile(r"^https://www\.linkedin\.com/job-apply-resources/\?jobPostingId=[0-9]{1,20}$"),
    # THE CONTENT SEARCH VERTICAL (census M C70; M C93 under D6), on
    # CONTENT-VERTICAL-NOT-ALL-RESULTS (the orchestrator's call, 2026-10-10,
    # `_audit/2026-10-10-rulings-lane-a-questions.md`): its own exact line,
    # NOT a fifth word in the D2 alternation above, so the D2 line and its
    # measured scope stay exactly what was ruled. The spelling is D2's:
    # one CLOSED literal segment and the query admitted as a shape, so no
    # traversal follows it and no sibling vertical rides in -- above all not
    # the mixed /search/results/all/ page, which this ruling keeps refused
    # (tests/test_search_admission_blast_radius.py and
    # tests/test_lane_a_admissions.py drive both).
    #
    # D1-SEARCH-AS-READS'S THREE CONDITIONS, stated for this line: the
    # keywords come from a tool's arguments only, never from a page; never an
    # identifying value of the operator; at most five test searches a live
    # session. ONE TOOL COMPOSES THIS ADDRESS SINCE 2026-11-26:
    # `linkedin_search_content` (lane readers-msg26, census `M C93`), through
    # `content_search.compose`, which landed with its reader
    # `content_search.read_content_results` in the same commit, as this line
    # asked; the results are other people's posts, returned under
    # THIRD-PARTY-TEXT-AT-RUNTIME. (Until then this said nothing in the
    # package composed the address, and that its next step was a capture.)
    re.compile(r"^https://www\.linkedin\.com/search/results/content/?(\?[^#]*)?$"),
    # ======================================================================
    # REVIEW (lane L1, 2026-09-23) -- N 184, ONE EVENT BY ITS NUMERIC ID.
    # Census row N 184: "reach an event through its URL after it has been
    # shared with you". Shipped in a commit whose subject starts `REVIEW:`
    # because it REVERSES A STATED REFUSAL: the `/events/` root entry lists
    # `/events/<id>/` among what it does not admit ("an event page --
    # organizer and content") and `tests/test_the_events_boundary_is_root_
    # only.py` enforced it. That list scoped the ROOT's widening; it was not a
    # ruling against the address -- the groups root listed `/groups/<id>/`
    # the same way, and `/groups/<id>/` was admitted fourteen days later on
    # the lead's ruling under four binding conditions. THIS LINE IS HELD TO
    # THOSE SAME FOUR, and that is the whole argument:
    #
    #   1. A CLOSED SEGMENT: the ten ASCII digits, at most 20 -- the groups
    #      bound. `\d+` in its place admits Arabic-Indic digits and a 21-digit
    #      id too: 5 newly admitted against 3 over the same corpus.
    #   2. THE ADDRESS NAMES NOBODY. An event id is numeric, and LinkedIn draws
    #      the numeric form itself (the captured events root links events both
    #      ways). The SLUG form it also draws -- the event's TITLE run into its
    #      id -- is NOT admitted: a title can carry a person's name, and this
    #      package would only ever assemble the numeric form.
    #   3. THE BLAST RADIUS, MEASURED: exactly the numeric-event spellings
    #      (+2 for the target, +1 more for the shipped corpus's own
    #      `/events/12345678/`), nothing else. An `/events/.*` family admits
    #      12, including the ATTENDEE ROSTER -- N 188, out of scope by the
    #      ruling that put N 165 out of scope -- and a traversal onto a member
    #      profile. [AMENDED 2026-09-24, COMMENT ONLY: the attendee roster is
    #      admitted since, by its own line at the end of this tuple, on
    #      MEMBER-ROSTERS-AS-BOUNDED-READS; this line still does not reach it.]
    #   4. NOTHING IS FIRED: no attend, no share, no invite; `/events/<id>/
    #      invite/` stays refused twice (`/invite` first). NO READER SHIPS WITH
    #      IT: no event page has ever been captured, so the first load belongs
    #      to the live lane (key `event`), and the reader that follows owes the
    #      anchor-census strictness `group_page.py` pays -- an event page draws
    #      an organiser and people attending.
    #
    # PURE READ, ARGUED BY CAUSE AND NOT MEASURED: this boundary's sharpest
    # refusal is the member profile, because loading one leaves THEM a durable
    # record. An event is an entity page like a group or an organisation, and
    # nothing in this repository says it records who viewed it. The first load
    # brackets the invitation badge.
    re.compile(r"^https://www\.linkedin\.com/events/[0-9]{1,20}/?$"),
    # ======================================================================
    # MEMBER ROSTERS AS BOUNDED READS, admitted 2026-09-24 (lane S follow-up)
    # on `MEMBER-ROSTERS-AS-BOUNDED-READS` (the orchestrator's delegated call,
    # `_audit/2026-09-24-rulings-search-verticals-rosters-passive-costs.md`).
    # FOUR LINES, ONE PER ROSTER: a group's members (N 165, N 177), an event's
    # attendees (N 188, N 189), a company's People tab (J 108, N 102) and a
    # school's (N 99, N 100, J 112).
    #
    # WHAT THIS REVERSES, AND WHOSE CALL IT IS. Every entry above that names
    # one of these addresses -- the groups root and id entries, the events
    # root and id entries, the school entry and the company entry -- carries a
    # 2026-09-05 refusal: "a list of people who did not choose to be
    # enumerated by him". `D3-UNREGISTERED-REFUSAL-IS-NOT-A-RULING` made that
    # refusal a question with its argument recorded, and the roster ruling
    # answers it the other way: the census asks what he can do on LinkedIn
    # directly, he can open each of these lists himself, and what keeps a
    # roster read at the scale of one person browsing is carried by the CODE
    # -- one page, a caller-supplied id, the live budget -- not by refusing the
    # address. Each of those entries now carries a dated comment-only
    # amendment pointing here; their refusal text is left standing as written.
    #
    # THE FIVE CONDITIONS, AND WHERE EACH IS CARRIED.
    #   1  ONE PAGE PER CALL, NO AUTOMATIC PAGINATION. No line below takes a
    #      query or a deeper path, so `?page=2`, `?start=25`, every filter
    #      spelling and `/page/2/` are refused HERE, before any browser sees
    #      them. How LinkedIn serves a roster's further rows -- a scroll, a
    #      "show more" press, a page parameter -- is UNMEASURED; the capture
    #      counts which is drawn, and `SCROLL-NOT-SANCTIONED` stands whichever
    #      it is. A planted paginator is refused at its second step
    #      (`tests/test_member_rosters.py`).
    #   2  THE ID FROM THE TOOL'S ARGUMENTS ONLY. `member_rosters.compose` is
    #      the only place this package assembles a roster address, from an id
    #      it is handed, the numeric form only; the navigation-derivation guard
    #      covers it like every module.
    #   3  NO MEMBER'S NAME OR ID IN A TRACKED FILE. The composer writes
    #      nothing; a capture goes to the gitignored `_state/`.
    #   4  INSIDE THE LIVE BUDGET. One call is one load, counted against the
    #      forty of `LIVE-BUDGET-40-LOADS`.
    #   5  THE ROWS BECOME GAP, BLOCKED ON A READER. No reader ships with these
    #      lines: no roster page has ever been captured, and readers here are
    #      built against captures only. Nothing in the package imports the
    #      composer yet.
    #
    # THE SPELLINGS. Groups and events: the closed numeric segment their id
    # entries use, `[0-9]{1,20}`, and nothing else -- a slug is a name, and an
    # event's slug is its title. Company and school: slug AND number, because
    # LinkedIn DRAWS the People tab by slug (measured by shape on two captures
    # in `_state/`: the company root and a school page each draw it twice, the
    # school page under `/company/`) and serves a numeric organisation address
    # by redirecting to the slug -- the `/company/` entry's argument, which
    # applies here unchanged. The composer assembles the numeric form only.
    #
    # BUT NOT THE ROOT ENTRIES' CLASS BYTE FOR BYTE: `%` IS OUT OF IT HERE.
    # These two lines first shipped with it, and the cold verification of
    # lane S's follow-up admitted `/company/%2e%2e/people/` through them: the
    # URL standard reads `%2e%2e` as `..`, so that request lands on `/people/`,
    # an address this list refuses, and `BROWSER.goto` never re-checks a
    # landing. Without `%` every encoded spelling of a People tab is refused
    # -- 66 over the 1705-address measurement on the root entries, nothing
    # newly admitted, the real targets untouched -- at no cost to anything
    # this package does: the composer builds digits, and a percent-encoded
    # slug is a name it never assembles.
    #
    # THE BLAST RADIUS, MEASURED BEFORE THESE LANDED with the shipped
    # `blast_radius.newly_admitted` over a 197-address corpus (its own 67 plus
    # 130 roster-family spellings), each candidate against the 49 patterns
    # then on disk: groups +2 and events +2 (the target with and without the
    # slash), company +4 and school +4 (slug and number, each both ways) -- 12
    # in all, and no page spelling, no query, no deeper path, no traversal, no
    # dotted segment, no over-long run and no non-ASCII digit. The control: a
    # `/groups/<id>/.*` family admits 23 over the same corpus. [That corpus
    # held literal dots only; the ENCODED dot it missed is the paragraph above
    # this one's subject.]
    #
    # NOTHING IS FIRED. A roster page may draw a connect, follow or message
    # control beside each member; pressing one is a write with its own row
    # and its own ruling, and nothing here reaches it. This list decides what
    # may be OPENED; whatever reader lands owes the name-free shaper doctrine
    # (`_audit/2026-09-05-lead-rulings-round-two.md`) what may be SAID.
    re.compile(r"^https://www\.linkedin\.com/groups/[0-9]{1,20}/members/?$"),
    re.compile(r"^https://www\.linkedin\.com/events/[0-9]{1,20}/attendees/?$"),
    re.compile(r"^https://www\.linkedin\.com/company/[A-Za-z0-9\-_]{1,100}/people/?$"),
    re.compile(r"^https://www\.linkedin\.com/school/[A-Za-z0-9\-_]{1,100}/people/?$"),
    # ======================================================================
    # LANE ADMIT26 (2026-11-25) -- PAGES OF HIS OWN ACCOUNT THE BOUNDARY
    # REFUSED, each on a registered ruling and each in the spelling LinkedIn
    # DRAWS. Record: `_audit/2026-11-25-admit26.md`, which names the capture
    # or committed table that measured every spelling below. Pinned, each
    # control shown failing, in `tests/test_admit26_admissions.py`.
    #
    # HIS OWN PROFILE EDITORS, past "/edit/". Ruling PROFILE-EDITOR-ADDRESSES-
    # ALLOWED (the operator, 2026-08-31, `_audit/2026-08-31-linkedin-finish.md`
    # #4: "/in/<member>/edit/ and the profile editors are allowed. His own
    # profile, no third party"), read with READ-PAST-AN-ACT-SUBSTRING: "/edit/"
    # stands on the forbidden tuple as a fence against EDITING, and loading an
    # editor edits nothing.
    #
    # EACH LINE IS HALF OF A TWO-GATE ADMISSION, as lane A's are: its other
    # half is the paired LANE ADMIT26 entry in
    # `_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS`, excusing exactly {"/edit/"}
    # for exactly that anchored address. NEITHER HALF ALONE ADMITS ANYTHING.
    # "/edit/" is not narrowed: it keeps refusing every other member of the
    # family, on his profile and on everybody else's, as the intro editor's
    # exemption above required.
    #
    # THE /in/me/ SPELLING ONLY, the measured constraint the intro-editor
    # entry records: /in/me/ resolves to whoever is signed in, so no line
    # here can address a third party's editor.
    #
    # THE SPELLINGS ARE THE DRAWN ONES, NARROWED. The add-an-Experience form
    # is drawn WITH its entry-point query, so that exact query is the line
    # and the bare form stays refused. The contact-info editor is drawn as a
    # forms/ page (the intro editor's dialog, `P A25`'s cell), not the
    # `/in/me/edit/contact-info/` the ledger inferred, which stays refused.
    # The skill form's segment is the skill's id the skills page draws,
    # digits only, and it comes from a tool's arguments, never off a page.
    #
    # NOTHING IS PRESSED OR SAVED: every control on an editor stays refused by
    # the press gate (`composer_or_editor`), a save is a write with its own
    # spec, and SELF-PROFILE-EDITS-NOT-OUTWARD governs any live proof.
    re.compile(
        r"^https://www\.linkedin\.com/in/me/edit/forms/position/new/"
        r"\?profileFormEntryPoint=identityModuleMirror$"
    ),
    re.compile(r"^https://www\.linkedin\.com/in/me/edit/forms/summary/new/?$"),
    re.compile(r"^https://www\.linkedin\.com/in/me/edit/forms/contact-info/new/?$"),
    re.compile(r"^https://www\.linkedin\.com/in/me/edit/secondary-language/?$"),
    re.compile(r"^https://www\.linkedin\.com/in/me/details/skills/edit/forms/[0-9]{1,20}/?$"),
    # ----------------------------------------------------------------------
    # LANE ADMIT26, CONTINUED -- PAGES REFUSED BY ALLOWLIST SILENCE ALONE,
    # admitted on READ-PAST-AN-ACT-SUBSTRING's second clause ("admitted the
    # same way when a row needs it and no ruling holds it"). No substring is
    # crossed, so no exemption is involved.
    #
    # His "Open to" services page (census P H1), an anchor on his own profile
    # ('Showcase your services ... Add services', tracked
    # `profile_topcard_hydrated.html`), drawn with no query. The flow behind
    # it is entered by a PRESS, which the press gate refuses; the Open To Work
    # sibling's entry fires `saveAndFetchNextStep`, so the capture stops at
    # the first control (lane L7's capture C3). NOT HERE: the volunteering
    # page beside it, which LinkedIn draws only with his own profile id in its
    # query (the record, section 5). [AMENDED 2026-11-26, COMMENT ONLY: its
    # BARE spelling is admitted since, by its own line in the LANE ADMIT5-26
    # block, on VOLUNTEERING-BARE-SPELLING-FIRST; the drawn spelling carrying
    # his profile id stays refused.]
    re.compile(r"^https://www\.linkedin\.com/in/me/opportunities/services/education/?$"),
    # His My Network page (census N 22, N 32, N 62, N 97, N 98), drawn in the
    # global nav of nearly every tracked live fixture and in the drawn-route
    # corpus. THIS REVERSES A RECORDED REFUSAL, and the argument is the
    # rulings', not this lane's:
    #
    #   * The refusal is R1 (`_audit/2026-08-30-linkedin-nine.md` section 2.2),
    #     a wave's side-effect gate that calls itself "a DERIVED refusal" -- not
    #     an operator's ruling and never registered (lane A's record, 2.2).
    #     Under D3-UNREGISTERED-REFUSAL-IS-NOT-A-RULING it decides nothing.
    #   * Its first ground, the pending-invitation badge a load may clear, is
    #     answered in READ-PAST-AN-ACT-SUBSTRING's own words: "a badge the load
    #     may clear is a passive cost (D5-PASSIVE-COST-IS-NOT-A-ROW), recorded
    #     on the row". NOTIFICATIONS-UNREAD-SPEND permits clearing his own.
    #   * Its second, whether an invitation marked seen is visible to its
    #     SENDER, is the question RECEIVED-INVITATIONS-READ-STAYS-ADMITTED
    #     answered for the invitation manager itself: a passive cost, recorded
    #     on the rows as UNMEASURED, reopened when a capture shows the sender
    #     can see it. This page shows a preview of the same invitations.
    #
    # The page is refused by allowlist silence alone (no substring), so this is
    # the second clause of READ-PAST-AN-ACT-SUBSTRING: one anchored line, NO
    # QUERY and NO SUB-PATH -- every page below it keeps its own refusal, the
    # discovery lists, the import page and the invitation surfaces among them.
    # THE PAGE LISTS OTHER PEOPLE: a reader owes NAMES-AT-RUNTIME and
    # PEOPLE-DATA-MITIGATIONS, and brackets the invitation badge before and
    # after, as `linkedin_connections` does. Every control stays refused by the
    # press gate.
    re.compile(r"^https://www\.linkedin\.com/mynetwork/?$"),
    # LANE NET7 (2026-11-27), GROW-SUGGESTIONS-BY-ADMISSION-NOT-SCROLL (the
    # orchestrator, 13:25; integration 7 registers it): his full People You
    # May Know lists (census N 97, N 98, N 62), RECORDED in LinkedIn's app
    # route table ("My Network: full discovery lists",
    # `completeness-annotations.tsv`) and drawn as the 'Show all' lane Y2 read
    # (2026-09-24). `/mynetwork/` now lands on its Grow tab, whose first render
    # draws no suggestion module (live session 12, load 8), and
    # SCROLL-NOT-SANCTIONED stands, so the lists are read at their own address.
    # Refused by allowlist silence alone (no substring): READ-PAST-AN-ACT-
    # SUBSTRING's second clause, one anchored line, NO QUERY and NO SUB-PATH.
    # THE PAGE LISTS OTHER PEOPLE: a reader owes NAMES-AT-RUNTIME and
    # PEOPLE-DATA-MITIGATIONS under MEMBER-ROSTERS-AS-BOUNDED-READS, and its
    # capture is people-gated -- raws withheld, skeletons only -- with its
    # landing check, in live session 14. No row moves on this line alone.
    # Every control stays refused by the press gate.
    re.compile(r"^https://www\.linkedin\.com/mynetwork/discovery-see-all/?$"),
    # ----------------------------------------------------------------------
    # LANE ADMIT26, NAMED SETTINGS PAGES -- each by its exact address, in its
    # own commit, as NAMED-SETTINGS-PAGES-RATIFIED reads ONE-NAMED-SETTINGS-
    # PAGE-AT-A-TIME ("One named settings page per commit is within the
    # ruling"), with HIS-OWN-SETTINGS-NOT-OUTWARD ("Settings pages are still
    # admitted one by name"). Never the family, never a wildcard.
    #
    # His Data privacy category page (census J 87, N 96, N 143, P O22, P P3),
    # drawn on the settings index (`completeness-annotations.tsv`, the index
    # captured 2026-09-23). It trips "/mypreferences/d/categories/", whose
    # recorded ground (42e90e3, 2026-08-30) is that "the category pages carry
    # the toggles" -- a write; reading the page presses none of them, exactly
    # the reading lane A gave the advertising-data category. It is not the
    # credential or security category (`/categories/sign-in-and-security`
    # stays refused), and the sensitive pages it links stay refused by their
    # own address. Each row's own settings page is the capture's to spell and
    # a later admission's, one name at a time.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/d/categories/privacy/?$"),
    # His Premium account settings page (census P N22, "Subscriptions and
    # payments", a read), drawn on the Premium hub as 'Manage Premium account'
    # (`completeness-annotations.tsv`, P N22's cell, captured 2026-09-23). It
    # trips no substring -- allowlist silence alone -- and it is a page below
    # the settings index, so it goes in by name, in its own commit. Every
    # control on it that changes or cancels the subscription is a purchase
    # act, never built (PURCHASES-STAY-MANUAL), and the press gate refuses it;
    # a reader returns the plan and its dates, never a payment detail.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/d/premium-manage-account/?$"),
    # His job-seeker preferences page (census P I12, P I13: the career-
    # interests page and its minimum-pay preference), a persisted preference
    # admitted BY NAME (MESSAGING-SETTINGS-CAPABILITY-LEVEL: "a setting is
    # admitted by name or not at all"), in its own commit. LinkedIn draws it
    # in ONE spelling, the jobs nav's 'Preferences' anchor, twice on the
    # captured jobs-alerts page: `/jobs/preferences?viewType=SEEKING_
    # PREFERENCES`, no slash before the query. That exact spelling is the line;
    # the bare page, any other view and any second key stay refused. It trips
    # no substring. Editing a preference is a write with its own spec; the
    # press gate refuses every control here.
    re.compile(r"^https://www\.linkedin\.com/jobs/preferences\?viewType=SEEKING_PREFERENCES$"),
    # ======================================================================
    # LANE ADMIT5-26 (2026-11-26) -- FIVE PAGES OF HIS OWN ACCOUNT, EACH ON A
    # RULING THE ORCHESTRATOR HAS ALREADY MADE; this lane implements them and
    # decides none. Record: `_audit/2026-11-26-admit5-26.md`, which carries
    # each line's red-before and green-after evidence. Pinned, every control
    # shown failing, in `tests/test_admit5_26_admissions.py` (lane admit26's
    # harness, applied unchanged). Every line is exact and anchored; any
    # paired exemption sits in a LANE ADMIT5-26 block at the end of
    # `_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS`; the forbidden tuple is
    # unchanged. Nothing in the package composes any of these addresses yet:
    # each line decides what MAY be opened, and the first load is a capture's.
    #
    # His recommendations detail page (census N 121 to N 123, N 125 to N 128,
    # P F1, P F5 to P F9). Ruling RECOMMENDATIONS-DETAIL-PAGE-ADMITTED (the
    # orchestrator, 2026-11-25): "ADMIT the named /in/me/details/
    # recommendations/ line (interests-page precedent); the capture records
    # the landing." The spelling is NAMED, never drawn (session 8's first
    # render of /in/me/ holds no Recommendations section), so this is the
    # interests page's case exactly: its OWN line, never a fourth word in the
    # measured skills|experience|education alternation above, the /in/me/
    # form only, and a redirect on the first load is a finding the capture
    # records, not a reason to drop the line. It trips no forbidden
    # substring: refused by allowlist silence alone until now
    # (READ-PAST-AN-ACT-SUBSTRING's second clause). NO QUERY: a received or
    # given tab spelled as a query is a later admission, once a capture
    # draws it. The page lists other people, so a reader owes
    # NAMES-AT-RUNTIME and PEOPLE-DATA-MITIGATIONS (`recommendations.py`, the
    # name-free shaper, ships unwired); writing, requesting or hiding a
    # recommendation is a write with its own row, and the press gate refuses
    # every control here.
    re.compile(r"^https://www\.linkedin\.com/in/me/details/recommendations/?$"),
    # His Verifications settings page (census P K1, P K7), BY NAME, in its
    # own commit. Ruling VERIFICATIONS-PAGE-ADMITTED (the orchestrator,
    # 2026-11-25): "ADMIT that exact address read-only, zero presses, a
    # per-address exemption for "verification"; two-step-verification stays
    # refused." DRAWN on the settings index as 'Verifications'
    # (`completeness-annotations.tsv`, the index captured 2026-09-23; P K1's
    # cell records the slashed spelling, so the line takes both). The address
    # trips "verification" -- one of the six words the 2026-09-03 block added
    # beside "password" and "two-factor" -- and nothing else, measured with
    # every entry of the shipped tuple. THIS LINE IS HALF OF A TWO-GATE
    # ADMISSION: the paired LANE ADMIT5-26 entry in
    # `_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS` excuses exactly
    # {"verification"} for exactly this anchored address, and NEITHER HALF
    # ALONE ADMITS ANYTHING. "verification" keeps its full reach everywhere
    # else: `/mypreferences/d/two-step-verification`, the ruling's own
    # control, stays refused on it, as do the Premium hub's
    # `/trust/verification/`, the singular, another case, a query, a sub-path
    # and a longer leaf (`tests/test_admit5_26_admissions.py`). READ-ONLY,
    # ZERO PRESSES: adding or removing a verification (P K7) is a write with
    # its own row, and the press gate refuses every control on the page.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/d/verifications/?$"),
    # His "Open to" volunteering page (census P D24), THE BARE SPELLING
    # FIRST. Ruling VOLUNTEERING-BARE-SPELLING-FIRST (the orchestrator,
    # 2026-11-25): "the bare spelling first, the capture recording the
    # landing; if it does not land, profileId from tool arguments at runtime
    # (his own id, never stored)." LinkedIn DRAWS the page only as this path
    # with `?profileId=<his own profile id>` (both tracked top-card fixtures,
    # the id replaced, and the raw capture; lane admit26's record, section
    # 5). That drawn spelling is NOT admitted: a line for it would carry his
    # id or admit any id, and the ruling takes it only if the bare one does
    # not land, the id then from a tool's arguments. So this line is the
    # bare path, the /in/me/ form only, both slash forms, no query, no
    # sub-path, beside the services page admitted the same way; it trips no
    # forbidden substring (READ-PAST-AN-ACT-SUBSTRING's second clause). The
    # flow behind the page is entered by a press, and the press gate refuses
    # every control: the capture reads shapes and stops at the first one
    # (lane L7's capture C3).
    re.compile(r"^https://www\.linkedin\.com/in/me/opportunities/volunteering/education/?$"),
    # ----------------------------------------------------------------------
    # LANE PROF7 (2026-11-27) -- THE SAME PAGE ON THE SPELLING LINKEDIN DRAWS,
    # its profile id from HIS ARGUMENTS. Ruling VOLUNTEERING-FALLBACK-BOUNDARY
    # (the orchestrator, 2026-11-27 13:10), answering Q-VOLUNTEERING-ID-FROM-
    # HIS-ARGUMENTS: the bare spelling above landed on his profile root (the
    # live lane's session 12, load 22), so VOLUNTEERING-BARE-SPELLING-FIRST's
    # fallback -- "profileId from tool arguments at runtime (his own id, never
    # stored)" -- gets this line. ONE parameter, ``profileId``, its value of
    # the package's member-id shape (``named_profile.MEMBER_ID``, pinned equal
    # by tests/test_volunteering_fallback_boundary.py), the /in/me/ spelling
    # only, no other parameter, no fragment, no sub-path. THE ID IS NEVER A
    # PAGE'S: ``volunteering_route.volunteering_address`` forms this address
    # from the caller's argument alone, and a link on his root is pressed only
    # when its target equals that address exactly (SELF-ROOT-LINK-PRESS-BY-
    # EXACT-MATCH). The id is never stored, logged or committed.
    re.compile(
        r"^https://www\.linkedin\.com/in/me/opportunities/volunteering/education/"
        r"\?profileId=ACoAA[A-Za-z0-9_\-]{10,80}$"
    ),
    # One newsletter's own page (census M C80, M C82, M C101, N 55, N 56), ON
    # THE SLUG SHAPE LINKEDIN DRAWS. Ruling NAME-BEARING-ADDRESS-REDACTION-
    # SCOPE (the orchestrator, 2026-11-25): the redaction "reaches every
    # TRACKED or CI/console-printed record; gitignored raw state may hold the
    # address. Newsletter page admitted now on its drawn slug shape; article
    # page after a capture spells it." It answers the condition the
    # subscriptions-root entry above records (NAMED-ADDRESS-NEEDS-LOG-
    # REDACTION, 2026-10-10).
    #
    # THE SHAPE, MEASURED, never a slug: on the two gitignored raw captures of
    # his subscribed-newsletters page in the main checkout, each of the five
    # distinct newsletter anchors is `/newsletters/<title words>-<19 digits>/`
    # -- lowercase letters, digits and hyphens, two or three words before the
    # id, no query, the trailing slash -- read by a disposable scan that
    # printed lengths and character classes only. So the segment is a CLOSED
    # class: an alphanumeric first unit, at most a hundred more letters,
    # digits and hyphens, a hyphen, and exactly nineteen ASCII digits. No
    # capital, no dot, no underscore and NO PERCENT -- the encoded-dot lesson
    # the roster lines record -- so no literal or encoded dot segment reaches
    # a traversal; no query; no sub-path, so a newsletter's analytics (M C83,
    # P L4, still unmeasured) and every act's spelling stay refused; the id
    # alone and a title with no id stay refused, because neither is drawn.
    #
    # THE SLUG IS NAME-BEARING -- routinely its author's name -- so it never
    # enters a tracked or CI-printed file: this line is a shape, every test
    # slug is synthetic, and whatever composes the address takes the slug
    # from the operator's arguments (PAGE-MAY-VETO-NEVER-SUPPLY; the capture
    # is one load of a newsletter he names). NOTHING IN THE PACKAGE COMPOSES
    # IT TODAY, and the first caller owes a refusal that does not echo it:
    # `assert_read_url`'s own sentence quotes the address it refuses. A
    # forbidden word in a title (a slug opening on "create", say) still
    # refuses on its substring: the tuple keeps its full reach. Subscribing,
    # sharing or reporting is a write with its own row, and the press gate
    # refuses every control.
    re.compile(r"^https://www\.linkedin\.com/newsletters/[a-z0-9][a-z0-9-]{0,99}-[0-9]{19}/?$"),
    # His own profile with exactly ONE query parameter, `isSelfProfile=true`
    # (census P D25). Ruling SELF-PROFILE-QUERY-VARIANT-ADMITTED (the
    # orchestrator, 2026-11-26 10:10 IST; the record carries it for the
    # integrator to register): the self-profile spelling of his OWN profile
    # is a READ address in its own right, on four anchors --
    #   (a) his own profile path only. This line is the /in/me/ form. The
    #       spelling LinkedIn draws is the slug form (the tracked top card's
    #       'Add section' anchors: `/in/<his slug>/?isSelfProfile=true`, a
    #       slash before the query), and it is NOT a line here: a slug is
    #       never stored in a tracked file, and a slug class would admit
    #       every member's profile. His slug resolved at runtime from his
    #       session would need a door of its own, which nothing builds today;
    #   (b) `isSelfProfile=true` the only parameter: any other parameter or
    #       value, another case, the key twice, a fragment, or no slash before
    #       the query is refused;
    #   (c) the server composes the address from this ruling, never from a
    #       page's href (PAGE-MAY-VETO-NEVER-SUPPLY stands; this replaces the
    #       link presses LINKS-ARE-NOT-DISCLOSURES vetoed);
    #   (d) the landing must prove his own profile, or the read refuses. THIS
    #       LINE CANNOT EXPRESS (d). It is owed by whatever loads the address
    #       -- the capture first, any reader after it -- and it rests on the
    #       self-profile recognition another lane is fixing (session 11: the
    #       /in/me/ redirect no longer carries `isSelfProfile`).
    # The ruling's controls, each refused (`tests/test_admit5_26_admissions.py`):
    # the same query on another member's profile, and any extra parameter.
    # Reopener: a capture showing the variant draws nothing the bare profile
    # does not. It trips no forbidden substring -- allowlist silence alone, no
    # exemption -- and nothing is pressed: the 'Add section' contents (P D25)
    # are read as drawn. P A25's contact-info overlay is NOT this line: it is
    # read by its own address, lane L1's `/in/me/overlay/contact-info/` line
    # above, under the same self-only anchors, labels only.
    re.compile(r"^https://www\.linkedin\.com/in/me/\?isSelfProfile=true$"),
    # LANE MSG7 (wave 7, 2026-11-27): his saved posts list (census M C36,
    # M C37), on ADMIT-NOW-LANDING-IN-SESSION-14 (the orchestrator, 2026-11-27
    # 12:35 IST; registration owed at integration 7). DRAWN: session 12's feed
    # (load 16) draws this spelling once, in its left rail -- measured on the
    # keyed skeleton and by the live runner's in-page count; until then it was
    # NAMED only. Refused by allowlist silence alone, no forbidden substring
    # tripped (READ-PAST-AN-ACT-SUBSTRING's second clause), so no exemption.
    # ONE exact anchored line: both slash forms, no query, no sub-path;
    # /my-items/ and /my-items/saved-jobs/ (recorded above as redirecting to
    # the job tracker) stay refused. The press gate refuses every control here:
    # press.sensitivity_basis declares no basis for this path. THE LANDING IS
    # UNMEASURED, which is content-tail 4.1's point: its one read-only
    # landing-and-capture load is session 14's, the first live session on a
    # master carrying this line, and a landing elsewhere reverts it at the next
    # integration. Saving and unsaving a post are writes with their own rows
    # (tests/test_msg7_admissions.py).
    re.compile(r"^https://www\.linkedin\.com/my-items/saved-posts/?$"),
    # ======================================================================
    # LANE SETTINGS7 (2026-11-27) -- NAMED SETTINGS PAGES OF HIS OWN, each BY
    # NAME, in its own commit, under ONE-NAMED-SETTINGS-PAGE-AT-A-TIME as
    # NAMED-SETTINGS-PAGES-RATIFIED reads it ("one named settings page per
    # commit is within the ruling"), with HIS-OWN-SETTINGS-NOT-OUTWARD; the
    # orchestrator confirmed each on 2026-11-27. Record:
    # `_audit/2026-11-27-settings7.md` section 5; each line pinned, every
    # sibling shown refused, in `tests/test_settings7_admissions.py` (lane
    # admit26's harness). THE SPELLINGS ARE MEASURED, never named: each is a
    # link a live capture drew, its path words matched by keyed shape. Each
    # page is READ-ONLY here: its controls are writes with their own rows and
    # specs, and the press gate refuses every one.
    #
    # His search history page (census N 96, "Clear your search history"),
    # drawn on his Data privacy category page as the setting link 'Clear
    # search history' under 'How LinkedIn uses your data' (session 12, load
    # 10; `tests/fixtures/live12/privacy_words.html`), in the
    # `/mypreferences/m/` tree LinkedIn draws it in. It trips no forbidden
    # substring: refused by allowlist silence alone until now
    # (READ-PAST-AN-ACT-SUBSTRING's second clause), so no exemption. The
    # `/d/` spelling nothing draws, the jobs search history (`J 18`'s priced
    # address), a query, a sub-path and a longer leaf stay refused.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/m/search-history/?$"),
    # His data-download page (census P P3, "Get a copy of his data"), drawn
    # on the same category page as the setting link 'Download your data'
    # under the same heading (the same capture and fixture). It trips no
    # forbidden substring: allowlist silence alone, no exemption. Requesting
    # an archive is a press the gate refuses, and a password prompt drawn on
    # the load is a sign-in challenge that stops the read -- the one surface
    # READ-PAST-AN-ACT-SUBSTRING never reaches. The `/d/` spelling, a query, a
    # sub-path and a longer leaf stay refused, as does its sensitive
    # neighbour on the same heading, `/mypreferences/m/demographic-info/`.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/m/download-my-data/?$"),
    # His contact-syncing page (census N 32 and N 110, whose next steps lane
    # net7 re-aims), on the orchestrator's order
    # CONTACTS-PAGE-FROM-THE-SETTINGS-NAV (2026-11-27 13:25): drawn on
    # session 11's capture of his Account preferences category page (load 8;
    # `tests/fixtures/live11/sessions_surface_words.html`) as 'Sync
    # contacts' under 'Syncing options', the settings nav's one contacts
    # entry. THIS LINE IS HALF OF A TWO-GATE ADMISSION: the address trips
    # "/settings/" and "settings", the 2026-09-03 second gate over the
    # toggle-bearing settings family -- an act's ground, so
    # READ-PAST-AN-ACT-SUBSTRING reads past it -- and the paired LANE
    # SETTINGS7 entry in `_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS` excuses
    # exactly those two for exactly this anchored address (the "Sharing
    # profile edits" precedent); NEITHER HALF ALONE ADMITS ANYTHING. Every
    # other page under /mynetwork/settings/, a query, a sub-path and the
    # imported-contacts manager (`/mynetwork/import-contacts/...`, never
    # drawn) stay refused. Its switches are writes the press gate refuses.
    re.compile(r"^https://www\.linkedin\.com/mynetwork/settings/manage-syncing/?$"),
    # ======================================================================
    # LANE ADMIT29 (2026-11-29) -- LANE ADMIT-PREP28'S ADMISSIONS, AS THE
    # ORCHESTRATOR RULED ON ITS PLAN (2026-11-28 20:5x): named settings pages
    # of his own, each BY NAME, in its own commit, under ONE-NAMED-SETTINGS-
    # PAGE-AT-A-TIME as NAMED-SETTINGS-PAGES-RATIFIED reads it, with
    # HIS-OWN-SETTINGS-NOT-OUTWARD. Record: `_audit/2026-11-29-admit29.md`;
    # each line pinned, every sibling shown refused, in
    # `tests/test_admit29_admissions.py` (lane admit26's harness, as lane
    # settings7 applied it). THE SPELLINGS ARE MEASURED: each is a link a
    # tracked words skeleton draws, counted. Each page is READ-ONLY here: its
    # controls are writes with their own rows and specs, and the press gate
    # refuses every one (no `press.SENSITIVITY_BASES` entry reaches it).
    #
    # His Visibility category page (census N 143, P O22; its capture locates
    # 22 more rows, lane S's C-VISIBILITY), drawn in the settings category
    # nav as 'Visibility', twice on each of three tracked words skeletons
    # (`tests/fixtures/live12/privacy_words.html`, session 12 load 10;
    # `tests/fixtures/live11/sessions_surface_words.html`, session 11 load 8;
    # `tests/fixtures/synthetic/live11_ads_words.html`, session 11 load 10).
    # THIS LINE IS HALF OF A TWO-GATE ADMISSION: the address trips
    # "/mypreferences/d/categories/" and "visibility", measured with the
    # shipped tuple, and the paired LANE ADMIT29 entry in
    # `_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS` excuses exactly those two for
    # exactly this anchored address; NEITHER HALF ALONE ADMITS ANYTHING.
    #
    # THE RULING BASIS, EACH SUBSTRING STATED:
    #   * "/mypreferences/d/categories/": READ-PAST-AN-ACT-SUBSTRING. Its
    #     recorded ground (42e90e3, 2026-08-30) is that "the category pages
    #     carry the toggles" -- a write; reading the page presses none of
    #     them, the reading lane A gave the advertising-data category and
    #     lane admit26 the Data privacy category.
    #   * "visibility": A DERIVED READING OF THE SAME RULING, STATED HERE AS
    #     THE ORCHESTRATOR ORDERED ("state it explicitly, in the admission's
    #     ruling basis and in the lane's record; never leave it implied").
    #     READ-PAST-AN-ACT-SUBSTRING gives its act substrings as examples, not
    #     a closed list. "visibility" entered the 2026-09-03 block as "a
    #     second gate on the account's own cookie and visibility settings":
    #     what it fences is CHANGING a visibility setting, an act, and loading
    #     the index of those settings changes none of them. It is not a
    #     credential, recovery, session or security surface -- the one class
    #     the ruling never reaches -- and no operator ruling rests on it. So
    #     the ruling reaches it, for this one page only. Every visibility
    #     setting page, the blocked list among them, stays refused by its own
    #     address and by the word, which keeps its full reach everywhere else
    #     (`/mypreferences/d/profile-visibility`, its class siblings, the /m/
    #     spelling, a query, a sub-path). Changing any of them is a write
    #     HIS-OWN-SETTINGS-NOT-OUTWARD governs.
    # The Sign in & security category beside it STAYS REFUSED: the ruling
    # excludes a security surface by name, and the orchestrator declined its
    # admission as a locator (2026-11-28). No other person is expected on the
    # index; its first capture counts member links, and if it draws any it is
    # people-gated, skeleton only.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/d/categories/profile-visibility/?$"),
    # ----------------------------------------------------------------------
    # His advertising-data setting pages, THE FIRST OF EACH ROW (census P P10
    # to P P14), each BY NAME in its own commit; the orchestrator ruled the
    # other eleven LATER, after these five's captures show which control the
    # template draws (2026-11-28). Each is drawn once on session 11's capture
    # of his Advertising data page (load 10;
    # `tests/fixtures/synthetic/live11_ads_words.html`, the path word by keyed
    # shape, the label reduced) as a setting link, one of the sixteen words
    # `advertising_data.SECTION_OF` holds. EACH LINE IS HALF OF A TWO-GATE
    # ADMISSION: the address trips "/settings/" and "settings", the
    # 2026-09-03 second gate over the toggle-bearing settings family -- an
    # act's ground, so READ-PAST-AN-ACT-SUBSTRING reads past it (the "Sharing
    # profile edits" and contact-syncing precedents) -- and its paired LANE
    # ADMIT29 entry in `_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS` excuses
    # exactly those two for exactly that anchored address; NEITHER HALF ALONE
    # ADMITS ANYTHING. Every other page under /mypreferences/m/settings/, the
    # /d/ tree's spelling, the /settings/-less spelling, a query, a sub-path
    # and the settings root stay refused. Each setting's switch is a write
    # (HIS-OWN-SETTINGS-NOT-OUTWARD), built only from its own capture into
    # `settings_writer.ADMITTED_PAGES`; the press gate refuses it here.
    #
    # P P10, the Profile data section: `ads-connections`.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-connections/?$"),
    # P P11, the Activity and inferred data section: `ads-inferred-location`.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-inferred-location/?$"),
    # P P12, the third section: `ads-beyond-linkedin`.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-beyond-linkedin/?$"),
    # P P13, the Profile data section: `ads-personalization`.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-personalization/?$"),
    # P P14, the Activity and inferred data section: `ads-by-age`.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-by-age/?$"),
    # ----------------------------------------------------------------------
    # His data-and-activity page (census J 87, "Delete the expressed-interest
    # activity record"), drawn on session 12's capture of his Data privacy
    # category page (load 10; `tests/fixtures/live12/privacy_words.html`, its
    # path words by keyed shape, its label not measured), beside the search
    # history and data-download pages lane settings7 admitted the same way.
    # It trips no forbidden substring: refused by allowlist silence alone
    # until now (READ-PAST-AN-ACT-SUBSTRING's second clause), so no
    # exemption. Whether the page draws the expressed-interest record is the
    # capture's to say; deleting it is a write of the destruction class
    # (OUTWARD-CLASSES-BUILT-BEHIND-GRANTS), a WriteSpec of its own behind
    # the grant, and the press gate refuses every control here. The `/d/`
    # spelling, the settings tree's, a query, a sub-path and its sensitive
    # neighbour `/mypreferences/m/demographic-info/` stay refused.
    re.compile(r"^https://www\.linkedin\.com/mypreferences/m/manage-data-and-activity/?$"),
    # ----------------------------------------------------------------------
    # His purchase history (census P N32, the payments half of P N22: renewal
    # and billing dates, price, payment method). Ruling P-N22-SPLITS (the
    # orchestrator, 2026-11-27): the payments half's step is "ADMIT of a
    # static named purchases address, never the page-drawn id", with
    # NAMED-SETTINGS-PAGES-RATIFIED. The spelling is RECORDED, not drawn on
    # a tracked skeleton: LinkedIn's app route table
    # (`completeness-annotations.tsv`) and P N22's cell, 'View purchase
    # history' at this static address (captured 2026-09-23, raw,
    # gitignored); session 12's Manage Premium account page draws only the
    # per-purchase form. It trips no forbidden substring: allowlist silence
    # alone (READ-PAST-AN-ACT-SUBSTRING's second clause), so no exemption.
    # ONE exact line, both slash forms: each purchase's own page
    # (`/purchases/<id>`), a query, a sub-path and every other payments page
    # stay refused. THE LANDING IS UNMEASURED: LinkedIn may redirect an
    # account with one purchase to that purchase's own page, and
    # `BROWSER.goto` never re-checks a landing, so the capture's landing check
    # refuses any landing but this address; a password prompt on the load is
    # a sign-in challenge that stops the read (SIGN-IN-CHALLENGES-ARE-HIS).
    # No purchase act is ever built (PURCHASES-STAY-MANUAL), and the press
    # gate refuses every control here. Whether a reader may return a payment
    # method's closed kind word is the orchestrator's call before any reader;
    # a card's brand, digits and expiry never may.
    re.compile(r"^https://www\.linkedin\.com/manage/purchases-payments/purchases/?$"),
)

#: Substrings that must never appear in a navigation target, checked before
#: the allowlist as a second, independent gate. Belt and braces: a future
#: pattern edited too loosely still cannot reach these.
_FORBIDDEN_URL_SUBSTRINGS: tuple[str, ...] = (
    "/jobs/application",
    "easyapply",
    "easy-apply",
    # NARROWED 2026-08-26 from the blanket "/messaging", on the operator's
    # ruling that reading his own inbox is his to do. SENDING stays forbidden
    # and this is the entry that keeps it so: /messaging/compose is the
    # pre-filled composer LinkedIn opens from a job page, and nothing here may
    # reach it.
    #
    # WHY THE BLANKET ENTRY COULD NOT SIMPLY BE DROPPED, and why this is not
    # the smaller change it looks like: /messaging/ DOES NOT STAY ON A LIST.
    # Measured twice -- LinkedIn redirects it into one specific conversation
    # thread that LinkedIn, not the caller, chooses. And assert_read_url gates
    # the REQUESTED url only; the landed url is never re-checked. So leaving
    # "/messaging/thread" forbidden while permitting "/messaging/" would have
    # produced a guard that forbids a destination it knowingly delivers you
    # to -- a fiction, and a worse one than an honest permission, because the
    # next reader would trust it.
    #
    # So the thread surface is ALLOWED and the cost is stated where a caller
    # meets it, in linkedin_open_messaging's own name and docstring, rather
    # than being denied by a list that cannot enforce it.
    "/messaging/compose",
    "/invite",
    "invitation",
    "/connect",
    "/follow",
    "/unfollow",
    "/endorse",
    "/post/",
    # ``"/feed/update"`` WAS HERE AND WAS REMOVED 2026-08-31, on the
    # operator's ruling admitting ONE NAMED ITEM PERMALINK PER CALL. It is
    # recorded rather than deleted because a substring that quietly leaves
    # this tuple is indistinguishable from one that was never in it.
    #
    # WHY IT COULD NOT STAY. This gate is substring-based, so it cannot say
    # "the permalink but nothing under it", and the exemption table below is
    # keyed on an EXACT url while the urn varies per call. Neither mechanism
    # can express the ruling, so the ruling costs this entry.
    #
    # WHAT STILL REFUSES THE DANGEROUS HALF OF THAT FAMILY: ``/edit/``,
    # ``/delete``, ``/withdraw`` and ``action=`` are all still below and all
    # still checked before the allowlist. The permalink itself is admitted by
    # ONE anchored pattern requiring the literal ``urn:li:<type>:<digits>``
    # shape and no query string.
    "sharing/share",
    "/settings/",
    "opentowork",
    "open-to-work",
    # THE TWO SETTINGS ENTRIES BELOW WERE ADDED 2026-08-30, and they were
    # added because ``"/settings/"`` above was MEASURED NOT TO COVER THE
    # SURFACE IT IS NAMED FOR.
    #
    # The measurement, run against this very function rather than reasoned
    # about: ``is_read_url("https://www.linkedin.com/mypreferences/d/")`` and
    # ``is_read_url("https://www.linkedin.com/psettings/")`` were both False
    # -- but both were refused BY THE ALLOWLIST, not here. ``"/settings/"``
    # matched neither. LinkedIn moved its settings to ``/mypreferences/d/``,
    # and the legacy address is ``/psettings/``, which does not contain
    # ``"/settings/"`` because the character before ``settings/`` is a ``p``.
    # The only address the old entry ever caught is a ``/settings/`` LinkedIn
    # no longer serves.
    #
    # WHY THAT MATTERED ENOUGH TO FIX. The net refusal held, so nothing was
    # ever reachable that should not have been. What did not hold is this
    # list's stated job: it is documented above as a "second, independent
    # gate" and as "belt and braces: a future pattern edited too loosely still
    # cannot reach these". For the settings family there was no second gate at
    # all, and the allowlist has now been deliberately loosened -- the index is
    # admitted, one line up -- which is exactly the situation the backstop
    # exists for. The category pages carry the toggles; they are the part that
    # must stay unreachable however the allowlist is edited later.
    #
    # ``"/settings/"`` IS KEPT rather than replaced. It costs nothing, and an
    # address LinkedIn stopped serving is one it can start serving again.
    "/mypreferences/d/categories/",
    "/psettings/",
    # THE TWO ENTRIES BELOW WERE ADDED 2026-08-31, and they correct a claim
    # this module made about itself rather than adding a new caution.
    #
    # The settings audit assumed "Close and delete account" and "Hibernate
    # account" -- the two most destructive addresses on the account, and the
    # only two on it that are not undoable by re-running the opposite tool --
    # were covered by the ``/mypreferences/d/categories/`` entry three lines
    # up. THEY ARE NOT. Measured off a live census 2026-08-31, their real
    # addresses are ``/mypreferences/d/close-accounts`` and
    # ``/mypreferences/d/hibernate-account``, and NEITHER CONTAINS
    # ``categories/``. The only thing that had ever refused them was the
    # anchored allowlist.
    #
    # WHY THAT MATTERED ENOUGH TO FIX, in the same terms as the 2026-08-30
    # entry above it: the net refusal held, so neither was ever reachable.
    # What did not hold is this list's stated job. It is documented at the top
    # of this tuple as a "second, independent gate" and as "belt and braces: a
    # future pattern edited too loosely still cannot reach these" -- and for
    # the two worst addresses on the account there was no second gate at all.
    # The allowlist has now been deliberately widened twice in two days, which
    # is exactly the situation a backstop exists for. Now there is one.
    "/close-accounts",
    "/hibernate-account",
    # ------------------------------------------------------------------
    # ADDED 2026-09-03, AND THIS TIME THE THING BEING FIXED IS THE SHAPE OF
    # THE PREVIOUS TWO FIXES.
    #
    # The 2026-08-30 and 2026-08-31 entries above were each written after a
    # surface was found with no second gate, and each closed THAT SURFACE.
    # On 2026-09-03 the question was asked mechanically instead of
    # incidentally -- which addresses does the anchored allowlist refuse ALONE?
    # -- and ten came back. Reading them together names what the two
    # per-address fixes had both walked past:
    #
    #     THIS LIST WAS ANCHORED TO PATH SPELLINGS ON THE DESKTOP TREE.
    #
    # Three ways past it, all ten members accounted for by one of them:
    #
    # * A SECOND SPELLING. ``/public-profile/settings`` has no trailing
    #   slash, so ``"/settings/"`` -- slashes on both sides, present since
    #   the beginning -- does not match it. The SAME url with a trailing
    #   slash was already refused. A gate that turns on a trailing slash is
    #   a spelling filter, not a ruling.
    # * A LEGACY NAMESPACE. ``/uas/`` is LinkedIn's old auth tree and the
    #   exact sibling of the ``/psettings/`` three lines up, which is on this
    #   list for precisely the stated reason that a legacy address is one
    #   LinkedIn can start serving again.
    # * A PARALLEL TREE. ``/mwlite/`` is a whole mobile-web mirror of the
    #   site -- every settings page, every editor, at paths no desktop
    #   pattern anticipated. It is the sharpest instance and the cheapest
    #   entry here: one line, an unbounded number of members.
    #
    # NOTHING WAS EVER REACHABLE, and that matters more than the fix. All ten
    # are refused today and were refused before this block existed; the
    # anchored allowlist held every one. This is a defence-in-depth asymmetry
    # -- one layer where the paragraph at the top of this tuple promises two
    # -- and it is not an open door.
    #
    # EVERY ENTRY BELOW WAS MEASURED FOR CASUALTIES BEFORE IT WAS WRITTEN,
    # against every census surface, every readable setting and every write
    # target rebuilt from its own spec. Zero. The check ships as
    # ``test_the_second_gate_covers_the_class.py``, which also puts an address
    # through the real guard FOR EVERY ENTRY HERE that is not one of the ten
    # -- an entry that closed only its own member is a literal wearing a
    # class's clothes, and that test is what tells them apart.
    #
    # THE THREE THAT CLOSE A TREE OR A SPELLING.
    #
    # ``"settings"`` bare, and ``"/settings/"`` above is KEPT rather than
    # replaced: the bare word is a strict superset, so replacing costs nothing
    # behaviourally while being a DELETION from a list that has only ever
    # grown -- a boundary change needing its own review, bought for no gain.
    # A redundant refusal is free.
    "settings",
    "/uas/",
    "/mwlite/",
    # THE SIX WORD-SHAPED ENTRIES, and the reason they are words rather than
    # the one path prefix that would replace them.
    #
    # Six of the ten live under ``/mypreferences/d/``. That prefix is the
    # natural close and IT CANNOT BE TAKEN. Two reasons, the second measured:
    #
    # 1. The six share with the two ADMITTED urls under that prefix -- the
    #    settings index and ``/mypreferences/d/dark-mode``, both on the
    #    allowlist above -- only the prefix itself. No substring separates
    #    them. Same mechanical fact as ``/feed/update``, recorded above.
    # 2. :data:`_FORBIDDEN_SUBSTRING_EXEMPTIONS` could hold those two urls for
    #    the READ door. ``writes.assert_write_url`` DOES NOT CONSULT IT. It
    #    iterates this tuple directly and honours only
    #    ``spec.exempt_substring``, which is ``None`` on the settings write.
    #    So adding the prefix closes six read addresses and breaks the only
    #    settings write this server ships. Demonstrated, not supposed, in
    #    ``test_the_subtree_prefix_is_absent_and_the_blocker_is_shown``.
    #
    # The repair is one line -- ``exempt_substring="/mypreferences/d/"`` on
    # the ``update_setting`` spec -- and it is in ``writes.py``, which the
    # agent who wrote this block did not own. The prefix entry is therefore a
    # decision left to somebody who does, rather than a gap to be rediscovered
    # mechanically a third time.
    #
    # AND THE WORDS ARE NOT MERELY THE FALLBACK. ``password`` refuses the
    # password page at EVERY address -- desktop tree, mobile tree, legacy
    # namespace, and whatever LinkedIn ships next. The prefix would refuse it
    # at one. On this axis the second-best close is the broader one.
    #
    # ONE RESIDUE, RECORDED RATHER THAN LEFT TO BE TRIPPED OVER, in the same
    # spirit as the note on the intro-editor exemption above. A word entry is
    # matched against the WHOLE url, and ``/in/<vanity>/`` WAS admitted when
    # this was written -- so a member whose vanity slug happened to contain
    # one of these words was refused. ``cookies`` and ``visibility`` are the
    # two that could plausibly appear in a real person's handle; the rest
    # could not.
    #
    # THE TENSE IS THE CORRECTION. This paragraph is kept because the trade it
    # records was really made, and put in the past because the condition it
    # describes has ended -- see the successor below. It read "is on the
    # allowlist", which a reader meets as current truth.
    #
    # SUCCESSOR, 2026-09-05: THAT RESIDUE NO LONGER EXISTS. The paragraph
    # above is left standing because it records a real trade that was really
    # made, not because it is current -- appending beats rewriting, since a
    # reader who arrives from the decision needs to find the decision.
    #
    # ``/in/<vanity>/`` IS NOT ON THE ALLOWLIST any more. The boundary dropped
    # the third-party profile patterns -- the ruling sits beside the
    # ``/in/me/`` entry below -- so a vanity slug cannot reach a word entry
    # through this address at all, and the interaction described above can no
    # longer arise. Measured, not inferred: ``assert_read_url`` raises on
    # ``/in/<slug>/`` and admits only the ``/in/me/`` spelling.
    #
    # Two other sites in this package still asserted the opposite -- that the
    # allowlist WOULD accept a member-slug address -- and were corrected the
    # same day. The class is now checked by
    # ``tests/test_prose_that_makes_a_claim.py`` rather than left to whoever
    # reads carefully.
    #
    # MEASURED BEFORE ACCEPTED, not waved past: every ``linkedin.com/in/<slug>``
    # in this repository was extracted and checked -- 16 distinct slugs, ZERO
    # of which any entry here refuses. And the failure mode is the safe one:
    # a loud WriteAttemptError naming the substring, never a silent wrong
    # read. A false refusal on one third-party profile is the price of a
    # second gate on the account's own cookie and visibility settings, and it
    # is a price this list is in the business of paying.
    "password",
    "two-factor",
    "verification",
    "cookies",
    "job-application",
    "visibility",
    # ------------------------------------------------------------------
    "/edit/",
    "action=",
    "/delete",
    "/withdraw",
    # THE VERB THAT WAS NEVER ON THIS LIST. The four entries above are the
    # destructive verbs and they have been here from the start; the verb that
    # MAKES something has not. ``/badges/profile/create`` is the member that
    # exposed it, and the class is every creation surface on the account.
    # Added 2026-09-03 with the block above.
    "/create",
)

#: The ONE url permitted to carry a forbidden substring, and WHICH substring.
#:
#: Added 2026-08-31, with the intro editor on the allowlist above.
#: ``/in/me/edit/intro/`` contains ``/edit/``, which is on the tuple above and
#: is checked BEFORE the allowlist, so admitting the page needed either this
#: table or a narrowed ``/edit/`` entry. Narrowing was refused: ``/edit/`` must
#: keep refusing the whole rest of that family, on his own profile and on
#: everybody else's, and buying one page by weakening a standing refusal is
#: the trade this module exists to make somebody argue for.
#:
#: THE SEMANTICS, and each of the three is load-bearing:
#:
#: * THE KEY IS AN EXACT, COMPLETE URL, compared with ``==`` against the whole
#:   lowercased url -- never a prefix, never a pattern, never ``startswith``.
#:   The dict lookup below IS that equality. This mirrors
#:   ``writes.WriteSpec.exempt_substring``, whose docstring states the
#:   discipline for the write door one level down: "Compared with ``==``
#:   against the entry in the forbidden list -- never as a shape, because a
#:   loose exemption is how a real write hides." A url that merely BEGINS with
#:   the key -- ``.../in/me/edit/intro/../../evil`` -- finds nothing here and
#:   is refused by ``/edit/`` like the rest of the family.
#: * THE EXEMPTION IS PER-SUBSTRING, which is why the value is a substring and
#:   not a ``True``. A url exempted for ``/edit/`` that also contained
#:   ``/delete`` is still refused, by ``/delete``. The check runs INSIDE the
#:   forbidden loop for exactly that reason.
#: * IT BUYS PAST ONE GATE, NEVER BOTH. The url still has to match an anchored
#:   pattern in :data:`_ALLOWED_URL_PATTERNS` afterwards. An entry here is
#:   permission to carry a forbidden substring, not permission to be opened.
#:
#: One entry, and a second is a boundary change rather than a maintenance
#: edit. ``tests/test_readonly.py`` pins the contents.
_FORBIDDEN_SUBSTRING_EXEMPTIONS: dict[str, str] = {
    "https://www.linkedin.com/in/me/edit/intro/": "/edit/",
    # THE MESSAGE COMPOSER, added 2026-08-31 on the operator's ruling. The
    # second entry, and it uses this table for exactly what the table is for:
    # the url is a CONSTANT with no variable part, so an equality key can hold
    # it and ``"/messaging/compose"`` stays on the forbidden tuple, refusing
    # every other spelling in that family as it always did.
    #
    # This is the contrast with ``/feed/update/<urn>/`` one gate up, and the
    # contrast is the reason each was handled the way it was: a url with a
    # variable segment cannot be an equality key, so admitting THAT one cost
    # its forbidden entry, while admitting this one costs nothing.
    "https://www.linkedin.com/messaging/compose/": "/messaging/compose",
}

#: THE SAME EXEMPTION, FOR A URL THAT CANNOT BE AN EQUALITY KEY.
#:
#: WHY THIS TABLE HAD TO EXIST AT ALL. The dict above is an equality test and
#: that is the whole of its discipline. The compose-with-recipient url carries
#: two MEMBER IDS, so there is no constant to key on -- and the alternative
#: precedent is worse: ``/feed/update/<urn>/`` was admitted by REMOVING its
#: substring from the forbidden tuple, which drops the guard for a whole
#: family to admit one member of it. This buys one anchored shape and leaves
#: ``"/messaging/compose"`` on the forbidden tuple, still refusing every other
#: spelling exactly as it did an hour ago.
#:
#: EACH ENTRY IS (PATTERN, THE ONE SUBSTRING IT EXEMPTS), so the per-substring
#: rule survives: a pattern admitted for ``/messaging/compose`` does not also
#: excuse a ``/delete`` that turns up in the same url. And it is ANCHORED at
#: both ends, so it cannot be reached by prefixing or suffixing.
#:
#: ADMITTING ONE IS A BOUNDARY CHANGE. The allowlist below must ALSO match --
#: this table only says which forbidden substring a url may carry, never that
#: the url is permitted.
_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS: tuple[
    tuple[re.Pattern[str], frozenset[str]], ...
] = (
    # THE COMPOSE-WITH-RECIPIENT ADDRESS, admitted 2026-09-03 on the operator's
    # ruling, relayed by the wave lead, and scoped to this one shape.
    #
    # WHAT IT PERMITS: opening a NEW message composer already addressed to one
    # member named by identifier. Nothing else.
    #
    # WHAT IT DOES NOT PERMIT, and each of these is a separate gate that still
    # stands between this url and a message leaving:
    #   * it is a NAVIGATION, which is a read. It types nothing and presses
    #     nothing;
    #   * ``assert_write_url`` is a different, narrower door and is untouched;
    #   * ``writes.PERFORMABLE``, the grant, the confirm token and
    #     ``_recipient_gate`` are all unchanged and all still run.
    #
    # WHY IT IS SAFER THAN THE GAP IT REPLACES. Three sibling spellings were
    # admitted by accident until this morning, and two of them reached
    # ``/messaging/`` -- which LinkedIn redirects into an EXISTING conversation
    # of its own choosing, spending a read receipt on a real person. A NEW
    # compose opens no thread and costs nobody anything.
    #
    # WHY THE SHAPE IS THIS EXACT. It is LinkedIn's own, read off a committed
    # sanitised fixture rather than guessed: the Message button on
    # Who's-Viewed-Me is an anchor carrying ``profileUrn`` and ``recipient``.
    # This admits those TWO parameters, in that order, and nothing else --
    # narrower than the url LinkedIn itself draws, which also carries
    # ``screenContext`` and ``interop``. If those turn out to be load-bearing,
    # that is a measurement and then a second deliberate entry, not a widening
    # of this one.
    (
        re.compile(
            r"^https://www\.linkedin\.com/messaging/compose/"
            r"\?profileUrn=urn%3Ali%3Afsd_profile%3A[A-Za-z0-9_-]{1,64}"
            r"&recipient=[A-Za-z0-9_-]{1,64}$"
        ),
        frozenset({"/messaging/compose"}),
    ),
    # HIS OWN CONNECTIONS LIST, admitted 2026-09-03 on the operator's question
    # -- "why must I supply a profile url; why can this server not find a
    # person in my own network?" -- ruled by the wave lead.
    #
    # A WRITE GUARD WAS MATCHING A READ ADDRESS, which is the whole of the
    # defect. ``/invite`` and ``/connect`` are on the forbidden list to stop
    # this server SENDING invitations. They also catch
    # ``/mynetwork/invite-connect/connections/``, which sends nothing and
    # invites nobody: it is the page listing people he is ALREADY connected
    # to. The substring was doing its job and hitting the wrong url.
    #
    # THIS IS THE FIRST ENTRY THAT NEEDS TWO SUBSTRINGS, and it is why the
    # value became a SET. The address trips ``/invite`` AND ``/connect`` --
    # measured, not assumed -- and a mechanism returning one substring per
    # pattern could only ever excuse half of it. The set is still a CLOSED,
    # WRITTEN ENUMERATION per pattern: no wildcard, and an entry that wanted a
    # third substring would have to say so.
    #
    # WHAT IT UNLOCKS, which is the reason it was asked for. The identifier
    # route needs a surface that draws Message buttons, because that is where
    # ``recipient_id`` comes from. Who's-Viewed-Me was the only such surface
    # this server could read, and it is the wrong one: it lists whoever
    # happened to look, so an authorised target who has not viewed his profile
    # is unreachable and one who has may still carry ``recipient_id: null``
    # when LinkedIn drew no button on that row.
    #
    # WHAT IT DOES NOT ADMIT, and each was measured refusing before and after:
    #   * ``/mynetwork/`` itself, which was put through a written side-effect
    #     ruling on 2026-08-30 and REFUSED because it consumes the pending
    #     invitation badge. Untouched, and this pattern cannot reach it;
    #   * ``/mynetwork/invite-connect/`` and ``.../invitations/`` -- the
    #     invitation surfaces the forbidden substrings exist for;
    #   * any query string. The pattern ends at the optional slash, so
    #     ``?foo=1`` refuses. Nothing builds one, so nothing needs it, and a
    #     query is where a filter that names a person would arrive;
    #   * ``/mynetwork/network-manager/people-follow/following/``, which
    #     carries ``/follow`` and is not excused here.
    #
    # ITS SIDE-EFFECT COST IS NOT YET MEASURED, and that is stated rather than
    # assumed. The argument for admitting it is that a list of EXISTING
    # connections consumes no badge -- but ``/mynetwork/`` was refused on
    # exactly that question, and reasoning is what this wave has been punished
    # for all day. The measurement that would settle it is the one
    # ``CENSUS_SURFACE_COST`` already prescribes for messaging: read the
    # invitation badge through the feed census before and after. Any TOOL
    # built on this url should carry that precondition; the boundary admitting
    # the address does not itself load anything.
    (
        re.compile(
            r"^https://www\.linkedin\.com/mynetwork/invite-connect/"
            r"connections/?$"
        ),
        frozenset({"/invite", "/connect"}),
    ),
    # HIS OWN FOLLOWER LIST (census `P L2b`), REVIEW, lane L1, 2026-09-23 --
    # the second gate of the pair whose first gate is the matching line at the
    # end of `_ALLOWED_URL_PATTERNS`. Same mechanism as the connections list
    # above, ONE substring instead of two: this address trips `/follow` and
    # nothing else, measured.
    #
    # WHAT IT EXCUSES: `/follow`, for this one anchored address, and nothing
    # more. `/follow` and `/unfollow` keep their FULL reach everywhere else --
    # the denylist is unchanged at 33 -- and the proof the network-tail spec
    # said was owed is a test, not a sentence
    # (`tests/test_l1_follower_list_carve_out.py`): `/in/me/follow/`,
    # `/company/<x>/follow/`, `/company/<x>/unfollow/`, `/feed/follows/`, the
    # sibling FOLLOWING list, this address with a query, and this address with
    # an `/unfollow` sub-path all still refuse, each on the substring that
    # names it.
    (
        re.compile(
            r"^https://www\.linkedin\.com/mynetwork/network-manager/"
            r"people-follow/followers/?$"
        ),
        frozenset({"/follow"}),
    ),
    # LANE A (la-admissions-lead, 2026-10-10), READ-PAST-AN-ACT-SUBSTRING --
    # the second gate of each pair whose first gate is the matching lane A
    # line in `_ALLOWED_URL_PATTERNS`; the argument is written there. Each
    # entry excuses exactly the substring(s) its address trips, measured with
    # the shipped tuple, and nothing more; the tuple itself is unchanged.
    (
        re.compile(r"^https://www\.linkedin\.com/mynetwork/invitation-manager/?$"),
        frozenset({"invitation"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/mynetwork/invitation-manager/sent/?$"),
        frozenset({"invitation"}),
    ),
    # LANE NET7 (2026-11-27): the second gate of the received leaf's pair,
    # excusing exactly the one substring that address trips, measured.
    (
        re.compile(r"^https://www\.linkedin\.com/mynetwork/invitation-manager/received/?$"),
        frozenset({"invitation"}),
    ),
    (
        re.compile(
            r"^https://www\.linkedin\.com/mynetwork/network-manager/"
            r"people-follow/following/?$"
        ),
        frozenset({"/follow"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/jobs/application-settings/?$"),
        frozenset({"/jobs/application", "settings"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/d/unfollowed/?$"),
        frozenset({"/unfollow"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/d/categories/ads/?$"),
        frozenset({"/mypreferences/d/categories/"}),
    ),
    # "SHARING PROFILE EDITS", READ ONLY -- the second gate of the pair whose
    # first gate is the matching allowlist line beside dark-mode. 2026-09-27,
    # the live lane, on the orchestrator's application of
    # ONE-NAMED-SETTINGS-PAGE-AT-A-TIME. The address trips "/settings/" AND
    # "settings" -- measured, and nothing else -- and both are excused for this
    # one anchored address only; each keeps its full reach everywhere else, and
    # the forbidden tuple is unchanged. The proof is a test, not a sentence
    # (`tests/test_notify_setting_admission.py`): a sibling settings page, this
    # address with a sub-path or a query, a traversal, the category page, the
    # other candidate address and the old /psettings/ one all still refuse,
    # each on the gate that names it, and EITHER gate alone admits nothing.
    (
        re.compile(
            r"^https://www\.linkedin\.com/mypreferences/d/settings/"
            r"notify-network-for-updates/?$"
        ),
        frozenset({"/settings/", "settings"}),
    ),
    # LANE ADMIT26 (2026-11-25) -- the second gate of each pair whose first
    # gate is the matching LANE ADMIT26 line in `_ALLOWED_URL_PATTERNS`; the
    # argument and the ruling are written there. Each entry excuses exactly
    # the substring(s) its address trips, measured with the shipped tuple,
    # and nothing more; the tuple itself is unchanged.
    #
    # His own profile editors, each tripping "/edit/" and nothing else.
    (
        re.compile(
            r"^https://www\.linkedin\.com/in/me/edit/forms/position/new/"
            r"\?profileFormEntryPoint=identityModuleMirror$"
        ),
        frozenset({"/edit/"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/in/me/edit/forms/summary/new/?$"),
        frozenset({"/edit/"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/in/me/edit/forms/contact-info/new/?$"),
        frozenset({"/edit/"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/in/me/edit/secondary-language/?$"),
        frozenset({"/edit/"}),
    ),
    (
        re.compile(
            r"^https://www\.linkedin\.com/in/me/details/skills/edit/forms/"
            r"[0-9]{1,20}/?$"
        ),
        frozenset({"/edit/"}),
    ),
    # His Data privacy category page, a named settings page in its own commit,
    # tripping "/mypreferences/d/categories/" and nothing else.
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/d/categories/privacy/?$"),
        frozenset({"/mypreferences/d/categories/"}),
    ),
    # LANE ADMIT5-26 (2026-11-26) -- the second gate of each pair whose first
    # gate is the matching LANE ADMIT5-26 line in `_ALLOWED_URL_PATTERNS`; the
    # argument and the ruling are written there. Each entry excuses exactly
    # the substring(s) its address trips, measured with the shipped tuple,
    # and nothing more; the tuple itself is unchanged.
    #
    # His Verifications settings page, tripping "verification" and nothing
    # else -- the per-address exemption VERIFICATIONS-PAGE-ADMITTED names.
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/d/verifications/?$"),
        frozenset({"verification"}),
    ),
    # LANE SETTINGS7 (2026-11-27) -- the second gate of the pair whose first
    # gate is the matching LANE SETTINGS7 line in `_ALLOWED_URL_PATTERNS`;
    # the argument and the order are written there. It excuses exactly the
    # substrings its address trips, measured with the shipped tuple; the
    # tuple itself is unchanged.
    #
    # His contact-syncing page, tripping "/settings/" and "settings" and
    # nothing else.
    (
        re.compile(r"^https://www\.linkedin\.com/mynetwork/settings/manage-syncing/?$"),
        frozenset({"/settings/", "settings"}),
    ),
    # LANE ADMIT29 (2026-11-29) -- the second gate of each pair whose first
    # gate is the matching LANE ADMIT29 line in `_ALLOWED_URL_PATTERNS`; the
    # argument and the ruling basis are written there. Each entry excuses
    # exactly the substrings its address trips, measured with the shipped
    # tuple; the tuple itself is unchanged.
    #
    # His Visibility category page, tripping "/mypreferences/d/categories/"
    # and "visibility" and nothing else.
    (
        re.compile(
            r"^https://www\.linkedin\.com/mypreferences/d/categories/"
            r"profile-visibility/?$"
        ),
        frozenset({"/mypreferences/d/categories/", "visibility"}),
    ),
    # His advertising-data setting pages, the first of each row, each tripping
    # "/settings/" and "settings" and nothing else.
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-connections/?$"),
        frozenset({"/settings/", "settings"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-inferred-location/?$"),
        frozenset({"/settings/", "settings"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-beyond-linkedin/?$"),
        frozenset({"/settings/", "settings"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-personalization/?$"),
        frozenset({"/settings/", "settings"}),
    ),
    (
        re.compile(r"^https://www\.linkedin\.com/mypreferences/m/settings/ads-by-age/?$"),
        frozenset({"/settings/", "settings"}),
    ),
)


def _pattern_exempted_substrings(url: str) -> frozenset[str]:
    """The forbidden substrings an anchored pattern lets this url carry.

    SEPARATE FROM THE DICT LOOKUP AND DELIBERATELY SO. The dict is an equality
    test and stays one; this is the narrow extension for urls with a variable
    segment, and keeping them apart means the cheap discipline still covers
    every url that can have it.

    RETURNS A SET, since 2026-09-03, and the singular version was not merely
    inconvenient -- it was WRONG for the first url that needed two. The
    connections list trips ``/invite`` and ``/connect`` together, so a
    mechanism returning one substring per pattern would excuse half of it and
    the url would still refuse, for a reason nothing in the table could state.
    Each entry still ENUMERATES what it excuses; the set adds no wildcard.
    """
    for pattern, substrings in _FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS:
        if pattern.match(url):
            return substrings
    return frozenset()


def assert_read_url(url: str) -> str:
    """Return ``url`` if it is a permitted read surface, else raise.

    Raises:
        WriteAttemptError: the url is not on the allowlist, or contains a
            forbidden substring. Callers must not catch this and continue --
            it means a navigation was attempted that this server has no
            business making.
    """
    if not isinstance(url, str) or not url:
        raise WriteAttemptError("empty navigation target")

    # Whitespace is refused up front, before any pattern sees the string.
    # Python's ``$`` matches before a trailing newline and ``[^#]*`` happily
    # eats a CRLF, so every anchored pattern below would otherwise accept
    # "https://www.linkedin.com/feed/\n" and a query carrying "\r\nHost: ...".
    # No caller can build such a string today; this closes the shape rather
    # than the instance.
    if any(character.isspace() for character in url):
        raise WriteAttemptError(
            f"navigation blocked: {url!r} contains whitespace. A url this "
            "server builds never does, and a newline inside one is how an "
            "anchored pattern is talked past."
        )

    lowered = url.lower()
    # The ONE substring this exact url may carry, or None. A dict lookup is an
    # equality test, which is the whole of the discipline: a url that merely
    # begins with an exempted one matches nothing here. See
    # :data:`_FORBIDDEN_SUBSTRING_EXEMPTIONS`.
    exact = _FORBIDDEN_SUBSTRING_EXEMPTIONS.get(lowered)
    exempted: frozenset[str] = frozenset({exact}) if exact is not None else frozenset()
    if not exempted:
        # THE PATTERN TABLE IS CHECKED SECOND AND AGAINST THE ORIGINAL URL,
        # not the lowered one: the member ids in a compose address are
        # case-sensitive, and lowering them would admit a url this server
        # could never build. The dict keeps its lowered equality test, which
        # is right for a constant.
        exempted = _pattern_exempted_substrings(url)
    for bad in _FORBIDDEN_URL_SUBSTRINGS:
        if bad in lowered:
            # PER-SUBSTRING, so an exemption for /edit/ does not survive a
            # /delete appearing in the same url. The loop continues rather
            # than returning: the remaining substrings still get their say,
            # and the allowlist below still has to admit the url.
            #
            # A SET SINCE 2026-09-03, because the connections list is the
            # first url to trip TWO forbidden substrings at once. Membership
            # replaces equality; what an entry excuses is still enumerated in
            # the table, one substring at a time, and nothing here excuses a
            # substring its pattern did not name.
            if bad in exempted:
                continue
            # WHETHER THE OTHER GATE WOULD HAVE REFUSED IT TOO, and this
            # clause exists because its absence MISLED THREE READERS.
            #
            # This loop runs FIRST, so a refusal from here names the substring
            # and stops -- and a reader takes the substring for the wall. It
            # is usually not the wall. Every address measured on 2026-09-04
            # that tripped a forbidden substring ALSO had no pattern admitting
            # it, so narrowing the substring would have freed nothing.
            #
            # THE THREE READERS, because a defect that misled one reader is an
            # anecdote and three is a property of the message: the blockers
            # ledger's section 2 filed `/invite` and `/follow` as the blocker
            # for rows they do not gate; a measurement wave reported the same
            # two as "the defect" the next morning; and the team lead relayed
            # that upward as an instruction to narrow the guards. All three
            # were reading a refusal that told them half of what it knew.
            #
            # IT ADDS INFORMATION AND REMOVES NO REFUSAL. The raise is
            # unconditional either way; only the sentence differs.
            #
            # THE WORDING IS CONSTRAINED, and deliberately so. Two tests tell
            # the two gates apart BY THE MESSAGE --
            # `test_readonly.py` asserts "not a read surface" is present here
            # and that the allowlist's own sentence is ABSENT. So this clause
            # must not borrow that sentence's words, and it does not.
            admitted = any(
                pattern.match(url) for pattern in _ALLOWED_URL_PATTERNS
            )
            second_gate = (
                "A READ PATTERN DOES ADMIT THIS ADDRESS, so this substring is "
                "the ONLY thing refusing it -- the refusal is a decision "
                "about the substring rather than about the address."
                if admitted
                else "AND NO READ PATTERN ADMITS THIS ADDRESS EITHER, so "
                "removing this substring would not make it readable. Both "
                "gates refuse it, and the substring is merely the first."
            )
            raise WriteAttemptError(
                f"navigation blocked: {url!r} contains {bad!r}, which is not a "
                "read surface. This is the READ door and it refuses; a write "
                "goes through assert_write_url, which is narrower still. If "
                f"you reached this, a url was built wrong. {second_gate}"
            )

    for pattern in _ALLOWED_URL_PATTERNS:
        if pattern.match(url):
            return url

    raise WriteAttemptError(
        f"navigation blocked: {url!r} is not on the read-only allowlist. "
        "Add a pattern to readonly._ALLOWED_URL_PATTERNS only if the target "
        "is genuinely a page that displays the operator's own data."
    )


def is_read_url(url: str) -> bool:
    """Non-raising form of :func:`assert_read_url`."""
    try:
        assert_read_url(url)
    except WriteAttemptError:
        return False
    return True


# ---------------------------------------------------------------------------
# 1b. The SECOND door: one third party's profile, for an act he named
# ---------------------------------------------------------------------------
#
# RULING ``THIRD-PARTY-PROFILE-FOR-A-NAMED-TARGET`` (the orchestrator,
# 2026-09-24, applying WRITE-CLASS-B; registered in
# ``_audit/2026-09-24-rulings-notify-veto-and-who-which.md``): a third party's
# profile, ``/in/<slug>/``, may be loaded ONLY inside an outward act whose
# target the operator names in that call -- the slug from the tool's arguments
# only, never from page content, and never for a measurement.
#
# SO IT IS NOT A READ, AND THE READ DOOR STILL REFUSES IT. ``assert_read_url``
# and every table above are unchanged: ``/in/me/`` is the one member segment
# the allowlist admits, and ``is_read_url`` is False for every other profile.
# This door is SEPARATE and NARROWER. It admits exactly one shape --
# ``https://www.linkedin.com/in/<segment>/``, the segment a caller's -- and the
# forbidden-substring list applies to it WITHOUT ANY EXEMPTION. It has one
# caller in the package: ``browser.LinkedInBrowser.goto`` with
# ``named_profile=True``, which two functions pass --
# ``writes._load_named_profile``, which refuses any spec that is not a
# named-profile write, and, since 2026-09-28,
# ``named_profile.load_the_confirmed_profile``, which redeems its own
# preview's single-use token before it composes an address (ruling
# NAMED-PROFILE-READ-BEHIND-A-GRANT). Both facts are pinned in
# ``tests/test_named_profile_route.py``, and the read's own callers in
# ``tests/test_named_profile_read.py``.
#
# WHY A SECOND DOOR RATHER THAN AN ALLOWLIST LINE. An allowlist line admits a
# shape for EVERY caller, and the whole of the ruling is WHO may load it: the
# act he ordered, aimed at the person he named -- or, since 2026-09-28, the
# one read he confirms of a person he names. A read tool that could reach
# ``/in/<slug>/`` for anything else is the thing ``PERMANENTLY_FORBIDDEN``
# names -- a stranger's privacy spent on a measurement.

#: One profile's address segment, as a caller hands it over: a vanity name or
#: a member id. Three to a hundred units, each a letter, a digit, a hyphen, an
#: underscore or one percent-encoded NON-ASCII octet (LinkedIn serves non-ASCII
#: vanity names percent-encoded), and it may not open with a hyphen or an
#: underscore. ``me`` cannot pass: it is two characters, and it is HIS OWN
#: profile, which the read door already admits and which this door has no
#: reason to.
#:
#: THE OCTET WAS ANY OCTET UNTIL THE COLD RE-CHECK OF 2026-09-27, and an
#: encoded ASCII octet is never needed -- ASCII letters and digits are written
#: as themselves -- while it let everything the literal rules refuse back in
#: through the encoding: a space (a two-word NAME, ``Casey%20Example``), a
#: slash, a newline, a NUL, and a forbidden substring spelled ``%2Finvite``.
#: So the unit is ``%[89A-Fa-f][0-9A-Fa-f]`` -- the octets UTF-8 uses for
#: non-ASCII letters -- and :func:`valid_named_profile_segment` decodes the
#: whole segment and holds it to letters, digits, hyphens and underscores.
NAMED_PROFILE_SEGMENT = re.compile(
    r"^(?:[A-Za-z0-9]|%[89A-Fa-f][0-9A-Fa-f])(?:[A-Za-z0-9_\-]|%[89A-Fa-f][0-9A-Fa-f]){2,99}$"
)

#: The one address this door admits. Rebuilt, never parsed loosely: no query,
#: no fragment, no sub-page, the host LinkedIn's own, and the trailing slash.
_NAMED_PROFILE_URL = re.compile(r"^https://www\.linkedin\.com/in/([^/?#]+)/$")


#: THE LETTERS THAT DRAW AS NOTHING OR AS BLANK SPACE. ``str.isalnum()`` says
#: yes to them, so a two-word name with one standing where the space was
#: passed the decoded check -- found by the warm re-checks of 2026-09-27, first
#: with U+3164 and then with U+13441. MEASURED the same day with Python 3.13's
#: unicodedata (Unicode 15.1), two ways: of the default-ignorable ranges of
#: DerivedCoreProperties, exactly four are letters -- the Hangul fillers
#: U+115F, U+1160, U+3164, U+FFA0; and a sweep of EVERY code point that
#: ``isalnum()`` accepts whose name carries FILLER, BLANK, SPACE, INVISIBLE,
#: NULL or EMPTY found those four and two more -- EGYPTIAN HIEROGLYPH FULL
#: BLANK and HALF BLANK, U+13441 and U+13442 -- and otherwise only the
#: MATHEMATICAL MONOSPACE letters and digits, which matched on the substring
#: and draw as letters. Kept as code points, not characters, so this file
#: stays ASCII and the freeze can pin the tuple.
_INVISIBLE_LETTER_CODES = (0x115F, 0x1160, 0x3164, 0xFFA0, 0x13441, 0x13442)


def valid_named_profile_segment(segment: object) -> bool:
    """True only for a segment :data:`NAMED_PROFILE_SEGMENT` admits AND whose
    DECODED form is still a slug.

    The shape check alone admits any run of non-ASCII octets. Decoded -- as
    strict UTF-8, so a broken octet sequence refuses -- every character must be
    a letter or a digit of any script, a hyphen or an underscore, and not one
    of :data:`_INVISIBLE_LETTER_CODES`: an encoded no-break space, a direction
    override, a zero-width character or a letter that draws as nothing does
    not make a name into a slug.
    """
    if not isinstance(segment, str) or not NAMED_PROFILE_SEGMENT.fullmatch(segment):
        return False
    try:
        decoded = unquote(segment, errors="strict")
    except UnicodeDecodeError:
        return False
    return all(
        (character.isalnum() and ord(character) not in _INVISIBLE_LETTER_CODES)
        or character in "-_"
        for character in decoded
    )


def named_profile_url(segment: str) -> str:
    """The profile address for ONE caller-supplied segment, or raise.

    Composed here from the segment and nothing else, so the address a named
    act loads is provably the caller's own argument with LinkedIn's host
    around it.
    """
    if not valid_named_profile_segment(segment):
        raise WriteAttemptError(
            f"navigation blocked: {segment!r} is not a profile segment this "
            "server can address -- three to a hundred letters, digits, hyphens, "
            "underscores or percent-encoded non-ASCII letters, taken from the "
            "link you gave. A name is never accepted here."
        )
    return "https://www.linkedin.com/in/" + segment + "/"


def assert_named_profile_url(url: str) -> str:
    """Return ``url`` if it is ONE named profile's address, else raise.

    Raises:
        WriteAttemptError: the url is not exactly
            ``https://www.linkedin.com/in/<segment>/`` for an admissible
            segment, or it carries a forbidden substring. There is no
            exemption table here: a segment that happens to contain
            ``/invite``, ``/edit/`` or any other listed substring is refused,
            and that costs a caller nothing but the one profile it names.
    """
    if not isinstance(url, str) or not url:
        raise WriteAttemptError("empty navigation target")
    if any(character.isspace() for character in url):
        raise WriteAttemptError(
            f"navigation blocked: {url!r} contains whitespace, which no "
            "address this door rebuilds ever does."
        )
    matched = _NAMED_PROFILE_URL.fullmatch(url)
    if not matched or not valid_named_profile_segment(matched.group(1)):
        raise WriteAttemptError(
            f"navigation blocked: {url!r} is not one named profile's address. "
            "This door admits https://www.linkedin.com/in/<segment>/ and "
            "nothing else -- no query, no sub-page, no other host."
        )
    lowered = url.lower()
    for bad in _FORBIDDEN_URL_SUBSTRINGS:
        if bad in lowered:
            raise WriteAttemptError(
                f"navigation blocked: {url!r} contains {bad!r}. The named-"
                "profile door takes no exemption, so a segment carrying a "
                "forbidden substring is refused rather than excused."
            )
    return url


# ---------------------------------------------------------------------------
# 1c. The same door's ONE sub-page: a detail page of the profile he names
# ---------------------------------------------------------------------------
#
# RULING ``NAMED-PROFILE-DETAIL-PAGES`` (the orchestrator, 2026-10-10, applying
# the operator's 08:01 YES to reading profiles he names; registered in
# ``_audit/2026-10-10-rulings-named-profile-detail-pages.md``): "the read of a
# profile he names includes that SAME profile's own detail pages
# (/in/<the same slug>/details/<section>/), one load per call, behind the same
# single-use grant and the same preview warning."
#
# SO THIS IS NOT A WIDER SECOND DOOR. ``assert_named_profile_url`` is
# unchanged and still admits no sub-page. This is a THIRD check, with ONE
# caller (``browser.LinkedInBrowser.goto(named_profile_details_of=<segment>)``,
# passed only by ``named_profile.load_the_confirmed_profile``), and it takes
# the segment the caller NAMED as an argument: the address must be that
# segment's, so a detail page of anybody else is refused at the door as well as
# at the grant. The section is one word of a CLOSED vocabulary, and the
# forbidden-substring list applies with no exemption.

#: THE SECTIONS, and why these four: they are the detail pages this boundary
#: already admits on HIS OWN profile (``/in/me/details/skills|experience|
#: education/`` and ``/in/me/details/interests/``, above), each loaded live on
#: his profile -- so each word is one LinkedIn is measured to use for a detail
#: page, and none is guessed. ``interests`` is the one census rows ``N 178`` and
#: ``N 65`` need; it REDIRECTED to the profile on his own account (2026-09-04,
#: the note at its allowlist entry), so a landing elsewhere vetoes the read.
NAMED_PROFILE_DETAIL_SECTIONS: tuple[str, ...] = ("experience", "education", "skills", "interests")

#: The one shape this check admits: the named profile's address, ``details``,
#: one section word, the trailing slash. No query, no fragment, no deeper path.
_NAMED_PROFILE_DETAILS_URL = re.compile(
    r"^https://www\.linkedin\.com/in/([^/?#]+)/details/([a-z]+)/$"
)


def named_profile_details_url(segment: str, section: str) -> str:
    """The detail page ``section`` of the ONE profile ``segment`` names, or raise.

    Composed here from the caller's segment and a word of the closed vocabulary,
    and nothing else -- as :func:`named_profile_url` composes the profile.
    """
    if section not in NAMED_PROFILE_DETAIL_SECTIONS:
        raise WriteAttemptError(
            "navigation blocked: a detail page of a profile you name is one of "
            f"{', '.join(NAMED_PROFILE_DETAIL_SECTIONS)}, and nothing else is "
            "composed."
        )
    return named_profile_url(segment)[: -len("/")] + "/details/" + section + "/"


def assert_named_profile_details_url(url: str, segment: str) -> str:
    """Return ``url`` if it is a detail page of the profile ``segment`` names,
    else raise.

    Raises:
        WriteAttemptError: the url is not exactly
            ``https://www.linkedin.com/in/<segment>/details/<section>/`` for THIS
            segment and a section of :data:`NAMED_PROFILE_DETAIL_SECTIONS`, or
            it carries a forbidden substring. No exemption applies.
    """
    if not isinstance(url, str) or not url:
        raise WriteAttemptError("empty navigation target")
    if any(character.isspace() for character in url):
        raise WriteAttemptError(
            "navigation blocked: the address contains whitespace, which no "
            "address this door rebuilds ever does."
        )
    matched = _NAMED_PROFILE_DETAILS_URL.fullmatch(url)
    if (
        not matched
        or not valid_named_profile_segment(matched.group(1))
        or not isinstance(segment, str)
        or matched.group(1) != segment
        or matched.group(2) not in NAMED_PROFILE_DETAIL_SECTIONS
    ):
        raise WriteAttemptError(
            "navigation blocked: the address is not a detail page of the profile "
            "you named. This door admits https://www.linkedin.com/in/<that "
            "segment>/details/<section>/ for one of "
            f"{', '.join(NAMED_PROFILE_DETAIL_SECTIONS)}, and nothing else -- no "
            "other member, no other sub-page, no query."
        )
    lowered = url.lower()
    for bad in _FORBIDDEN_URL_SUBSTRINGS:
        if bad in lowered:
            raise WriteAttemptError(
                f"navigation blocked: the address contains {bad!r}. The named-"
                "profile door takes no exemption, so it is refused rather than "
                "excused."
            )
    return url


# ---------------------------------------------------------------------------
# 2. Source scanner
# ---------------------------------------------------------------------------

#: Playwright (and requests) calls that can change state. Matched against the
#: package source. ``page.goto``, ``page.content``, ``inner_text``, ``locator``
#: and ``request.get`` are all absent from this list on purpose: they read.
_MUTATION_CALL_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("click", re.compile(r"\.click\s*\(")),
    ("dblclick", re.compile(r"\.dblclick\s*\(")),
    ("fill", re.compile(r"\.fill\s*\(")),
    ("type_text", re.compile(r"\.type\s*\(")),
    ("press", re.compile(r"\.press\s*\(")),
    ("check", re.compile(r"\.(check|uncheck)\s*\(")),
    ("select_option", re.compile(r"\.select_option\s*\(")),
    ("set_input_files", re.compile(r"\.set_input_files\s*\(")),
    ("drag", re.compile(r"\.drag_to\s*\(")),
    ("tap", re.compile(r"\.tap\s*\(")),
    ("dispatch_event", re.compile(r"\.dispatch_event\s*\(")),
    ("form_submit", re.compile(r"\.(submit|form_submit)\s*\(")),
    ("http_post", re.compile(r"\.(post|put|patch|delete|fetch)\s*\(")),
    ("keyboard", re.compile(r"\.keyboard\b")),
    ("mouse", re.compile(r"\.mouse\b")),
    # evaluate() runs code inside the page and COULD mutate. The handful of
    # read-only harvesters in dom.py waive it with a trailing
    # ``# readonly-ok``, which means any NEW evaluate call fails this check
    # until somebody deliberately waives it in a reviewable diff.
    ("evaluate", re.compile(r"\.evaluate\w*\s*\(")),
    ("add_init_script", re.compile(r"\.add_init_script\s*\(")),
    ("route", re.compile(r"\.route\s*\(")),
    # -----------------------------------------------------------------------
    # ADDED 2026-09-19. THE PATTERNS ABOVE MATCH SPELLINGS, NOT CAPABILITIES,
    # AND PLAYWRIGHT SHIPS A SIBLING FOR NEARLY EVERY ONE OF THEM.
    #
    # Measured rather than suspected: the public async methods of Locator,
    # Page, Frame, ElementHandle, Keyboard and Mouse were enumerated from the
    # INSTALLED playwright, every interaction-shaped name was run through this
    # scanner as a fixture source, and 19 were seen while 22 were not. Four
    # reads were also run as a false-positive control (input_value, is_checked,
    # count, screenshot) and correctly matched nothing.
    #
    # The misses were not independent. They cluster as NEAR-MISS SIBLINGS of
    # calls already caught, which is the defect this block closes:
    #
    #     press            caught      press_sequentially   MISSED -- it TYPES
    #     check/uncheck    caught      set_checked          MISSED
    #     drag_to          caught      drag_and_drop        MISSED
    #     route            caught      unroute, route_from_har,
    #                                  route_web_socket     MISSED
    #     add_init_script  caught      add_script_tag,
    #                                  add_style_tag        MISSED
    #
    # AND THERE WAS AN ASYMMETRY INSIDE THIS FILE. ``JS_MUTATION_TOKENS``
    # below already refuses ``.focus(`` and ``.blur(`` in injected JavaScript.
    # So focusing an element was a mutation when written one way and invisible
    # when written the other, decided by two tables in one module that never
    # met. Adding them here is NOT a new policy -- it is making the Python
    # scanner agree with the policy this file already enforces twenty lines
    # down. Every other JS token either has a class above or is reachable from
    # Python only through ``evaluate``, which is classed, so the asymmetry was
    # exactly these two.
    #
    # COST, measured with this scanner's real semantics (which skip comments,
    # ``re.compile(`` lines, bare string literals and ``# readonly-ok``, and
    # those rules change the answer): ZERO hits across all 31 package modules.
    # Nothing needed sanctioning and no existing guarantee moved.
    #
    # TWO CANDIDATES WERE REJECTED, for different reasons, and both are
    # recorded because the reasons generalise:
    #
    # * ``clear`` -- a bare ``\.clear\s*\(`` matches ``_CACHE.clear()``,
    #   ``_GRANTS.clear()`` and ``_OBSERVED.clear()``, three dict/set calls
    #   with no browser in sight. PLAYWRIGHT'S METHOD NAMES COLLIDE WITH
    #   PYTHON'S CONTAINER API, so a text scanner cannot take a bare verb
    #   without asking what else in the language owns that name. A pattern
    #   firing on ordinary Python would force noise-suppression, and the whole
    #   stated value of this scanner is that its finding is unconditional.
    # * ``goto``/``go_back``/``reload`` -- 31 hits across auth, browser, server
    #   and writes. This package navigates ON PURPOSE. Adding the class would
    #   demand 31 sanction entries and is a decision about what the guarantee
    #   MEANS, not a gap fix. Reported to the operator, not taken.
    ("hover", re.compile(r"\.hover\s*\(")),
    ("focus_or_blur", re.compile(r"\.(focus|blur)\s*\(")),
    ("select_text", re.compile(r"\.select_text\s*\(")),
    ("scroll_into_view", re.compile(r"\.scroll_into_view_if_needed\s*\(")),
    ("press_sequentially", re.compile(r"\.press_sequentially\s*\(")),
    ("set_checked", re.compile(r"\.set_checked\s*\(")),
    ("drag_and_drop", re.compile(r"\.drag_and_drop\s*\(")),
    ("script_tag", re.compile(r"\.add_(script|style)_tag\s*\(")),
    ("expose", re.compile(r"\.expose_(function|binding)\s*\(")),
    ("route_family", re.compile(
        r"\.(unroute(_all)?|route_from_har|route_web_socket)\s*\(")),
    ("http_headers", re.compile(r"\.set_extra_http_headers\s*\(")),
    # -----------------------------------------------------------------------
    # ADDED 2026-09-24 (lane D's 5.3, assigned to lane G): A DEVTOOLS SESSION
    # CAN DO ANYTHING THE PAGE CAN, and nothing above could see one.
    # ``session.send("Input.dispatchMouseEvent", ...)`` clicks without a
    # ``.click(``; ``Runtime.evaluate`` runs script without an ``.evaluate(``;
    # ``Page.navigate`` loads an address past the read door. Two patterns:
    #
    # * ``cdp_session`` -- OPENING one, by either of Playwright's two session
    #   factories (a page's, or the whole browser's), the capability itself;
    # * ``cdp_send`` -- ANY ``.send(`` call. Not only a literal method name:
    #   lane D's closed table sends through ``_send(method, params)``, where
    #   the method is a variable, so a pattern anchored on a quoted
    #   ``"Domain.method"`` would have seen nothing.
    #
    # THE COLLISION IS STATED, as the rejection of ``clear`` above demands: a
    # generator's or a socket's ``.send(`` matches too. Measured over the 55
    # package modules with this scanner's real semantics: ZERO hits for either
    # pattern, so nothing needs sanctioning here and the collision costs
    # nothing today; the day it fires on a generator, it fires loudly. Lane D's
    # ``cdp_download.py`` (unmerged at the time of writing) is matched four
    # times: one send (``_send``), two sessions (``capture_download`` and
    # ``reset_download_behaviour``) -- each to be sanctioned in
    # SANCTIONED_MUTATIONS at its merge, in the function that makes it -- and
    # one line of its module docstring, which this scanner reads as source
    # like every other docstring, so its merge rewords it.
    ("cdp_session", re.compile(r"\.new_(?:browser_)?cdp_session\s*\(")),
    ("cdp_send", re.compile(r"\.send\s*\(")),
)


#: A line consisting only of a quoted string, optionally with a trailing
#: comma: a token-table entry, never a call.
_BARE_STRING_LINE = re.compile(r"""(['"])(?:(?!\1).)*\1,?""")


def scan_source_for_mutations(source: str) -> list[tuple[int, str, str]]:
    """Return ``(line_number, kind, line)`` for every mutating call found.

    Four kinds of line are skipped, and the first three exist because this
    module's own tables are made of the very strings being hunted, so the
    scanner would otherwise always find itself:

    * comments;
    * ``re.compile(...)`` lines;
    * lines that are nothing but a quoted string (a token-table entry) -- a
      bare literal is data, and data cannot call anything;
    * any line ending in ``# readonly-ok``, so a genuine false positive is
      waived visibly in the diff rather than by quietly weakening a pattern.
    """
    hits: list[tuple[int, str, str]] = []
    for lineno, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if "re.compile(" in stripped:
            continue
        if _BARE_STRING_LINE.fullmatch(stripped):
            continue
        if stripped.endswith("# readonly-ok"):
            continue
        for kind, pattern in _MUTATION_CALL_PATTERNS:
            if pattern.search(line):
                hits.append((lineno, kind, stripped))
                break
    return hits


# ---------------------------------------------------------------------------
# 2a. The one sanctioned mutation, named
# ---------------------------------------------------------------------------

#: THE COMPLETE LIST of mutating calls this package is permitted to contain,
#: as ``(path, function, kind)``. Anything the scanner finds that is not on
#: this list is a defect, and anything on this list that the scanner does NOT
#: find is a stale entry -- ``tests/test_readonly.py`` asserts both directions,
#: so the list cannot rot in either.
#:
#: WHY A LIST AND NOT A RELAXED RULE. The scanner's value is that it is
#: unconditional: it reports every mutating call in the package, INCLUDING the
#: sanctioned one, and it would report a second. Teaching it to ignore clicks
#: in ``writes.py``, or to ignore a line wearing some new waiver comment, would
#: convert a measurement into an opinion -- and the very next click would
#: arrive wearing the same clothes as this one. So the SCAN is untouched and
#: the POLICY is this tuple, which a reviewer reads in full in one breath.
#:
#: THE TRIPLE IS THE POINT, and each of its three parts refuses something real:
#:
#: * the PATH, so a click cannot appear in ``dom.py`` or ``browser.py`` under
#:   this exemption;
#: * the FUNCTION, so a click cannot appear in a helper elsewhere in
#:   ``writes.py`` -- ``perform`` is the only function that redeems a grant --
#:   and attribution is to the INNERMOST enclosing function, so burying one in
#:   a closure inside ``perform`` does not inherit the exemption either;
#: * the KIND, so this entry buys a ``click`` and nothing else. A ``fill`` or
#:   an ``http_post`` inside ``perform`` is refused by the very list that
#:   permits the click.
SANCTIONED_MUTATIONS: tuple[tuple[str, str, str], ...] = (
    ("linkedin_server/writes.py", "perform", "click"),
    # THE SECOND ENTRY, added 2026-08-26, and it is on a READ path -- which is
    # why it is here rather than being waved through. The list is what a
    # reviewer reads, so a click that is not on it does not exist, and one
    # that is on it has to argue for itself in this comment.
    #
    # WHAT IT DOES: activates one of seven named filter pills on the messaging
    # surface. dom.MESSAGING_FILTERS is a CLOSED SET matched before any
    # selector is built, so an arbitrary string can never become a click
    # target. The permission is not "may click on that page", it is "may
    # activate one of these seven pills".
    #
    # WHY A READ PATH MAY CLICK AT ALL. Measured: all six pills are <button>
    # with no href, so the filter surface is not reachable by navigation --
    # established by READING their destinations rather than guessing a
    # ?filter= parameter. A pill SENDS NOTHING and CHANGES NOTHING on
    # LinkedIn's servers; it alters which rows are displayed. Counted by
    # EFFECT rather than by verb, which is how this family classifies
    # everything, a view filter is a read.
    #
    # And the argument that settles it: linkedin_open_messaging ALREADY opens
    # somebody's conversation and may fire a read receipt, and ships with that
    # stated as an accepted cost. Refusing the lesser act while performing the
    # greater one is backwards.
    ("linkedin_server/dom.py", "activate_messaging_filter", "click"),
    # THE PRESS PAIR, added 2026-09-19 on the DISCLOSING-PRESS RULING
    # (`_audit/2026-09-19-the-disclosing-press-ruling.md`). They are a pair and
    # they belong to ONE function, ``press.disclose``: a click that opens a
    # disclosure, and the Escape that closes it again. The second is not
    # optional decoration -- condition 4 of the ruling is that the control is
    # closed and the closure VERIFIED, because a disclosure left open is a
    # change to the rendered state the next reader inherits.
    #
    # WHY A READ PATH MAY PRESS AT ALL, and it is the same argument that
    # admitted ``activate_messaging_filter`` above: counted by EFFECT rather
    # than by verb, a control that only renders what is already there is a
    # read. The ruling is narrower than that argument alone, because "discloses
    # rather than changes" is a claim about a SPECIFIC CONTROL and not a
    # property of presses -- this package already holds the counterexample, in
    # that opening the article composer may autosave a draft no surface here
    # can detect.
    #
    # SO THE PERMISSION IS NOT "may press on that page". It is: the address is
    # already admitted AND the control matches an enumerated ATTRIBUTE shape
    # (never a label) AND the press is shown not to move an outward counter AND
    # the closure is verified -- all four, in that order, with the first two
    # evaluated BEFORE anything is touched. ``press.SANCTIONED_SHAPES`` is a
    # closed tuple matched by exact membership, so an arbitrary string can
    # never become a press target, exactly as ``dom.MESSAGING_FILTERS`` does
    # for the entry above.
    #
    # AND THE PRESS ALLOWLIST IS A STRICT SUBSET OF THE READ ALLOWLIST.
    # ``press._COMPOSER_MARKERS`` is the difference: `/article/new/` is
    # admitted for READING and refused for PRESSING. A page this server may
    # open is not thereby a page whose controls it may activate.
    ("linkedin_server/press.py", "disclose", "click"),
    ("linkedin_server/press.py", "disclose", "press"),
    # THE THIRD ENTRY, added 2026-09-01, and the FIRST that is not a click.
    # This package typed nothing at all until this line, and that fact was
    # printed in the module docstring above, in server_info, and in four
    # refusal texts. Adding it changes what this server IS, so it argues for
    # itself here at length rather than being waved through.
    #
    # WHAT IT PERMITS: one page.fill, inside writes.perform, draining a queue
    # exactly as the click does. ONE DRAIN POINT IS THE WHOLE DESIGN -- the
    # scanner counts CALL SITES, so a queue keeps the guarantee this list
    # exists to give (there is one place in this package that types, and a
    # reviewer reads it) where a second literal page.fill would create a
    # second place to audit.
    #
    # THE TEXT IS NEVER COMPOSED BY THIS SERVER. It is a slice of the GRANT's
    # canonical target -- the same string the preview printed and the token
    # was minted against -- extracted by writes._text_component_of, which
    # refuses rather than guessing when it cannot split the target. consume()
    # has already refused any token whose target did not match, so the bytes
    # typed are provably the bytes he read. tests/test_typed_bytes.py asserts
    # that identity rather than trusting it.
    #
    # WHAT IT DOES NOT PERMIT, by the triple's own construction: a fill in
    # dom.py or browser.py (the PATH refuses it), a fill in any other function
    # in writes.py including a closure inside perform (the FUNCTION refuses
    # it, since attribution is to the innermost enclosing function), and a
    # type, press, keyboard or http_post anywhere at all (the KIND refuses
    # them -- this entry buys "fill" and nothing else).
    #
    # AND A FILL IS NOT A PUBLISH. Typing into a composer sends nothing; the
    # act that reaches LinkedIn is the click that follows, which is gated
    # separately by writes._publish_submit_gate on a measured transition -- the
    # publish control is drawn DISABLED on an empty composer, so a fill that
    # worked is observable and one that did not is refused.
    ("linkedin_server/writes.py", "perform", "fill"),
    # THE FOURTH ENTRY, added 2026-09-02, and it is the NARROWEST of the four
    # rather than the widest -- which is the argument for it.
    #
    # WHAT IT DOES: chooses one option on one <select> inside the profile
    # editor, matched BY THE OPTION'S OWN RENDERED LABEL.
    #
    # WHY IT IS STRICTLY NARROWER THAN THE FILL ALREADY SANCTIONED. A fill puts
    # an ARBITRARY STRING into a box -- the third entry above spends most of
    # its argument on exactly that, and on the drain point and AST assertion
    # built to bound it. A select_option cannot introduce a string at all. It
    # can only choose something THE PAGE ITSELF ALREADY DEFINED, so the set of
    # reachable outcomes is enumerated by LinkedIn and not by this server or by
    # a caller. A typo in a fill becomes his headline; a typo in a select is a
    # refusal, because no option carries that label.
    #
    # BY LABEL, NEVER BY VALUE AND NEVER BY INDEX -- and this is the half that
    # is a PROPERTY rather than a reassurance.
    #
    # `dom.read_self_owned_editor_values` returns, for a <select>, the OPTION'S
    # RENDERED TEXT. That is the string the preview prints for him, and it is
    # the string `select_option(label=...)` matches. Same string, from the same
    # reader, in BOTH HALVES OF THE TRANSACTION: what he agrees to and what is
    # chosen are not merely intended to correspond, they are the same value
    # read once.
    #
    # `value=` would break that. It is a submission token LinkedIn chose, it
    # never appears in anything he read, and no comparison could tie it back to
    # his consent. An index is worse still -- position-aiming, which is the
    # defect the container measurement was taken to end.
    #
    # AND THE CONTROL IS NOT CHOSEN BY THIS SERVER EITHER. `_live_control`
    # reads the editor live, requires EXACTLY ONE control named as asked, and
    # refuses otherwise -- naming what it saw, shaped, because that reader
    # returns accessible names ungated and one control in that editor is named
    # by its own content.
    ("linkedin_server/writes.py", "perform", "select_option"),
    # THE FIFTH ENTRY, added 2026-09-04, AND IT IS THE FIRST THAT REACHES THE
    # OTHER WAY. The four above all act on something ALREADY ON THE PAGE: a
    # control the reader found, a string the operator approved, an option
    # LinkedIn itself drew. This one takes a FILE FROM THIS MACHINE and hands
    # its bytes to a remote party. Nothing in the read-only boundary is about
    # that direction, because until this line nothing went that way -- so this
    # entry argues at more length than the other four, and it should.
    #
    # IT EXISTS BECAUSE THE OPERATOR WAS ASKED AND ANSWERED. The absence of
    # `set_input_files` from this list was not an oversight: it was an OPEN
    # QUESTION, written down as one, carried in
    # `tests/test_readonly.py::test_nothing_in_this_package_can_reach_a_file_
    # input` in the form "the operator has never been asked about it", and
    # counted in `_audit/2026-09-03-linkedin-gap-blockers.md` as the single
    # highest-value blocker in the census -- 16 capability rows, one ruling.
    # He was asked on 2026-09-04 and opened it FULLY: profile photo, post
    # media and message attachments. That test now asserts the opposite of
    # what it used to, by name, which is the correct way for a written
    # question to end.
    #
    # WHAT IT PERMITS: one `page.set_input_files`, inside `writes.perform`,
    # draining a queue exactly as the click, the fill and the select do. ONE
    # DRAIN POINT IS THE WHOLE DESIGN -- the scanner counts CALL SITES, so a
    # queue keeps the guarantee this list exists to give (there is one place
    # in this package that hands a file to a browser, and a reviewer reads it)
    # where a second literal call would create a second place to audit.
    #
    # AND THE SANCTION IS THE EASY HALF. THE PATH STRING IS THE NEW SURFACE.
    # A fill is bounded by the string being a slice of a target the operator
    # read; a PATH is a name for something this server has not seen and he has
    # not read. `linkedin_server/uploads.py` is what bounds it, and no part of
    # it is optional:
    #
    #   A DECLARED ROOT -- `config.UPLOAD_ROOT`, and nothing outside it. An
    #   unbounded path names a private key as readily as a photograph and a
    #   string comparison cannot tell them apart. Putting a file in that
    #   directory is an act the operator performs with his own hands, and it
    #   is the one part of this mechanism a caller cannot fake.
    #
    #   NO SYMLINK ANYWHERE ON THE CHAIN -- a symlink is a path that names one
    #   file and reads another, which defeats every other check by
    #   construction: the name is inside the root, the bytes are not. Checked
    #   per component AND by comparing the real path against the real root,
    #   because a Windows directory junction is not reported as a link.
    #
    #   A REGULAR FILE THAT EXISTS AND CAN BE READ, with a size, refused by
    #   name for each of those rather than as one flat "cannot use that file".
    #
    #   AND THE PATH IS NEVER COMPOSED BY THIS SERVER. It is a component of
    #   the GRANT -- the canonical target the preview printed and the token
    #   was minted against -- taken by `writes._file_component_of`, the third
    #   member of the family `_text_component_of` started. `consume` has
    #   already refused any token whose target did not match.
    #
    # A PATH IS NOT A FILE, WHICH THE GRANT ALONE CANNOT FIX. The token binds
    # the path; whatever sits under that path can change while a grant is
    # live. So the preview reads a sha256 prefix, prints it, and `perform`
    # re-reads it immediately before handing anything over -- a mismatch is a
    # refusal. That is what makes "the bytes uploaded are the bytes he saw" a
    # property rather than a hope.
    #
    # WHAT IT DOES NOT PERMIT, by the triple's own construction: a
    # set_input_files in `dom.py` or `browser.py` (the PATH refuses it), one
    # in any other function in `writes.py` including a closure inside
    # `perform` (the FUNCTION refuses it, since attribution is to the
    # innermost enclosing function), and a click, fill, select, type, press or
    # http_post bought by this line (the KIND refuses them -- this entry buys
    # "set_input_files" and nothing else).
    #
    # AND ATTACHING IS NOT SENDING. Putting a file in a composer dispatches
    # nothing; the act that reaches LinkedIn is the submit that follows, gated
    # separately and after this. The block the operator reads says so in those
    # words, and says the other half too -- that once that submit happens an
    # upload CANNOT BE UN-SENT, because the bytes have left this machine and
    # nothing here can withdraw them.
    #
    # NO ACTION USES IT YET, AND THAT IS DELIBERATE. `writes.UPLOAD_ACTIONS`
    # ships EMPTY: the ruling landed, the mechanism landed, and each of the
    # three composers still needs its own file input measured before it can
    # join. This entry therefore describes a capability that is OPEN and a
    # surface that is not yet wired, which is exactly the state it should
    # describe -- and it means wiring the first one is a one-line diff beside
    # a paragraph explaining what it costs.
    ("linkedin_server/writes.py", "perform", "set_input_files"),
    # THE EIGHTH ENTRY, added 2026-09-23 by the live lane, and it is the first
    # press admitted BY NAME rather than by attribute. It is ``reveal.reveal``'s
    # one click: a plain button the disclosing-press ruling's shape list cannot
    # reach, named per control in ``reveal.DECIDED_REVEALS`` and decided under
    # the operator's delegation of 18:13 that day ("press-gate defaults ... the
    # orchestrator decides every other call"). The call it rests on, verbatim:
    # "DECIDED (orchestrator-delegated, 2026-09-23): 'Show more analytics' (a
    # plain button) is permitted as a DISCLOSURE, provided a before/after
    # reading shows it only reveals content and changes no state."
    #
    # WHY IT IS NOT A WIDENING OF THE SHAPE LIST. ``SANCTIONED_SHAPES`` is
    # untouched and still matches by attribute only. This entry is bound to
    # ONE function, and that function presses only a control whose label
    # EQUALS a phrase in a closed table entry that also names the one surface
    # it applies to; the label is compared and never returned. Everything
    # knowable before the click is refused before it -- an undecided key, the
    # wrong surface, an unadmitted address, no basis, an unreadable counter,
    # and not exactly one matching control -- and after it the verdict must
    # show the url unchanged and no counter moved, or it says it was not.
    # It lives in its own module so ``press.py`` stays the attribute gate it
    # says it is, with its refusal inventory unchanged.
    ("linkedin_server/reveal.py", "reveal", "click"),
    # THE NINTH ENTRY, 2026-09-23, the live lane: the VIEW SWITCH. One click
    # line, in ``view_switch._activate``, the drain point every step of
    # ``view_switch.apply_and_restore`` goes through (open a filter pill,
    # select one option, press the popover's own "show results", then the
    # same three again to take it off). ``tests/test_view_switch.py`` pins
    # that ``apply_and_restore`` is its only caller.
    #
    # THE RULING IT RESTS ON, registered as VIEW-SWITCH-PRESS-RESTORED
    # (orchestrator, 2026-09-23, delegated under the operator's 18:13
    # delegation): "VIEW-SWITCH PRESSES are permitted: a press that changes
    # which rows a view shows, such as a sort or filter control. The view
    # must be RESTORED afterwards, with readings taken before and after the
    # press to prove it."
    #
    # WHY IT IS ARGUABLE RATHER THAN A WIDENING. It is bound to a closed table
    # (``view_switch.VIEW_SWITCHES``) naming one surface, one pill and one
    # option per entry; everything knowable from the address, the key and the
    # counters is refused before any click; it never uses Escape (measured:
    # a popover holding an input stayed open after one); and its verdict is
    # ``permitted`` only when the view read after the restore EQUALS the view
    # read before, the pill is closed, the path never moved and no counter
    # did. A switch left applied is its loudest refusal, not a quiet one.
    ("linkedin_server/view_switch.py", "_activate", "click"),
    # THE TENTH, ELEVENTH AND TWELFTH, 2026-09-23, the live lane: THE COPY
    # LINK OF ONE OF HIS OWN POSTS (``share_link.copy_own_post_link``, served
    # by the tool ``linkedin_own_item_link``). Three kinds, one line each:
    #
    #   click     share_link._activate -- the drain point for both presses
    #             (the post's control menu, then "Copy link to post");
    #   evaluate  share_link._clipboard -- ONE script, CLIPBOARD_JS, in two
    #             modes: install a capture of the page's clipboard calls in
    #             this server's own tab, and read what was captured;
    #   press     share_link.copy_own_post_link -- the one Escape that
    #             closes the menu.
    #
    # THE CALL IT RESTS ON (orchestrator-delegated, 2026-09-23): "M C72's
    # copy-link is proven on the operator's OWN posts only (C41's activity
    # ids), so no other author's share figures are touched."
    #
    # WHY IT IS ARGUABLE RATHER THAN A WIDENING. Ownership is READ OFF THE
    # MENU before the copy item is pressed -- only a post's author is offered
    # "Delete post" / "Edit post" -- and without it the copy item is never
    # pressed. The copy item is matched by EXACT equality of its normalised
    # label, among measured neighbours that include five writes. The
    # EVALUATE IS PROTECTIVE: without it the page's clipboard call would
    # replace whatever the operator had on his own system clipboard; with it
    # every clipboard route the page looks up when it copies is captured in
    # this tab instead. Its one gap -- a reference the page took before the
    # capture -- is named in share_link and reads as copied: false. The
    # address is admitted, the gate's component checks run before any press,
    # and the closure is verified. THE PRICE IS THE ITEM'S OWN REACTION
    # TOGGLE: the permalink's own basis in press.SENSITIVITY_BASES counts
    # toggles OFF and ON across both measured label families, before the
    # first press and after the last, and a zero pair is refused before any
    # press (press.check_price_can_move). The first live fire was priced by
    # the feed basis's off_state at 0, which on a permalink whose toggle is
    # ON -- or drawn in the other label family -- cannot tell unmoved from
    # unmovable.
    ("linkedin_server/share_link.py", "_activate", "click"),
    ("linkedin_server/share_link.py", "_clipboard", "evaluate"),
    ("linkedin_server/share_link.py", "copy_own_post_link", "press"),
    # THE THIRTEENTH, FOURTEENTH AND FIFTEENTH, 2026-09-27, declared at lane
    # G's merge of master 2eb90ad: LANE D'S DOWNLOAD TRANSPORT
    # (``cdp_download``, census row P C8). NOT NEW CAPABILITY. Lane D's module
    # reached master after lane G had taught this scanner to see a DevTools
    # session (lane D's own item 5.3: the ``cdp_session`` and ``cdp_send``
    # patterns), and the two met for the first time in that merge:
    #
    #   cdp_send     cdp_download._send -- THE ONE literal DevTools send in
    #                the package (an alias or ``getattr`` would pass the
    #                scanner unseen), refusing any method outside
    #                ``cdp_download.CDP_METHODS``, which holds one: the
    #                command that sets where downloads go (its name lives in
    #                that module alone, as the P C8 transport test requires);
    #   cdp_session  cdp_download.capture_download -- the browser-level
    #                session a capture sets that behaviour over;
    #   cdp_session  cdp_download.reset_download_behaviour -- the session
    #                ``cdp_bridge.attach`` uses to hand his downloads back to
    #                Chrome's own default.
    #
    # THE RULING IT RESTS ON is ``D4-NO-OWN-BROWSER-CONTEXT``: the package
    # creates no browser context of its own, and P C8's download transport
    # goes through the DevTools download behaviour on the attached browser.
    # Declared here on the precedent of the orchestrator's integration ruling
    # (c) of 2026-09-24, which had lane G declare the live lane's clipboard
    # capture rather than weaken the scan: a capability another lane was
    # ruled to have is declared where the widened scanner can see it.
    #
    # WHY IT IS ARGUABLE RATHER THAN A WIDENING. The send is bound to a
    # one-method table; each session attaches to the browser already there,
    # creates no context and opens no tab, and is detached in a ``finally``;
    # the capture is off unless ``LINKEDIN_ENABLE_CDP_DOWNLOADS`` turns it on,
    # and restores Chrome's own behaviour whatever happens; the reset sends
    # only that default. None of it reaches a page LinkedIn serves: it
    # decides where HIS browser writes a download.
    ("linkedin_server/cdp_download.py", "_send", "cdp_send"),
    ("linkedin_server/cdp_download.py", "capture_download", "cdp_session"),
    ("linkedin_server/cdp_download.py", "reset_download_behaviour", "cdp_session"),
    # THE SIXTEENTH, 2026-10-10 (lane B4, census J 161; the coordinator's
    # order of 19:30): ``job_alert_switch.trial_press``, A READ DECLARED HERE.
    # Playwright's ``click(trial=True)`` runs the actionability checks only --
    # visible, stable, enabled, receives events -- and DISPATCHES NOTHING; the
    # scanner sees ``.click(`` and cannot know the flag, and the trailing
    # waiver is dom.py's alone (``test_only_dom_module_waives_evaluate``), so
    # the call is declared on this list rather than the scanner taught to
    # skip it. ITS BUDGET: one call per reading, on the ONE toggle container
    # the reader counted in its block (``job_alert_switch.TOGGLE``, a count
    # of exactly one required first), bounded by ``TRIAL_TIMEOUT_MS`` (2.5 s),
    # at preview and at click time -- it measures whether the press
    # ``writes.perform`` would make can reach the switch at all, the finding
    # of live session 8 on the same LinkedIn toggle (P B9).
    ("linkedin_server/job_alert_switch.py", "trial_press", "click"),
    # THE SEVENTEENTH AND EIGHTEENTH, 2026-11-26 (lane build-net2, census
    # N 95), on SEARCH-BOX-TYPEAHEAD-DISCLOSURE (the orchestrator's answer
    # to Q-SEARCH-BOX-PRESS-SHAPE; integration 6 registers it):
    # ``search_typeahead._press``, the one drain point of a disclosure of
    # HIS OWN search box. ``click`` opens its typeahead -- the one
    # ``[role=search] input[aria-autocomplete]`` on an admitted page,
    # refused unless it matches exactly once -- and ``press`` is the one
    # key ``Escape`` that closes it, the closure verified. NOTHING IS
    # TYPED: the drain takes a step from a two-entry table and refuses
    # any other, and the module holds no fill and no keyboard. TWO LINES,
    # NOT ONE, because this list keys a call by its kind: the measured
    # opening (live session 11, load 28) is a click and the ruled close
    # is a key -- share_link's precedent for a disclosure closed by
    # Escape. Condition 3 is the structural argument the ruling accepted.
    ("linkedin_server/search_typeahead.py", "_press", "click"),
    ("linkedin_server/search_typeahead.py", "_press", "press"),
    # (Lane build-msg2's branch numbered its four the seventeenth to twentieth;
    # integration 6 merged lane build-net2's two first, so they are the
    # nineteenth to twenty-second here. Comments only: no entry moved.)
    # THE NINETEENTH AND TWENTIETH, 2026-11-26 (lane build-msg2, census
    # M M26, M M27, M M29, M M31): ``conversation_menu``'s PREVIEW PRESS, A
    # READ DECLARED HERE, on ruling CONVERSATION-MENU-PREVIEW-PRESS (the
    # orchestrator, 14:10, registered at integration 4): "open that one
    # options menu bound to the named conversation, read the item's word,
    # press nothing inside, close on Escape, verify closed". Its precedent,
    # named by the ruling, is the sixteenth entry above.
    #
    #   click   conversation_menu._open -- the ONE trigger in the ONE list row
    #           wearing the active marker on the conversation he named,
    #           pressed strictly, and only after ``_ready_to_open`` found that
    #           shape collapsed with no item drawn;
    #   press   conversation_menu._close -- the ONE Escape that closes the menu
    #           it opened, only while the menu reads open.
    #
    # WHY IT IS ARGUABLE RATHER THAN A WIDENING. Both are reached from
    # ``conversation_menu.preview_press`` alone; the trigger is a disclosure
    # (``aria-expanded``) and nothing inside the menu is ever pressed by it --
    # every word is counted inside the page, by exact name, from a closed
    # vocabulary; and its verdict reads ``unknown`` unless the menu reads
    # closed again afterwards. The acts themselves press through
    # ``writes.perform``'s one click site and nowhere else.
    ("linkedin_server/conversation_menu.py", "_open", "click"),
    ("linkedin_server/conversation_menu.py", "_close", "press"),
    # THE TWENTY-FIRST, 2026-11-26 (lane build-msg2, census M M28's VIEW half):
    # the messaging FOLDER switch, ``messaging_folders._activate`` -- the entry
    # integration 4 queued for the first build lane after it (its record's
    # section 9), on VIEW-SWITCH-PRESS-RESTORED: "a press that changes which
    # rows a view shows is permitted if the view is RESTORED afterwards and a
    # before/after reading proves it."
    #
    #   click   messaging_folders._activate -- the ONE folder pill in <main> on
    #           the composer's list (opened only while it reads collapsed and
    #           draws no choice), ONE choice by its exact name out of the four
    #           the open capture draws (``Archived``, then the folder the pill
    #           wore before), and the same pill again to close a dropdown that
    #           drew the wrong choices. Strict, every selector built from the
    #           module's constants.
    #
    # WHY IT IS A VIEW SWITCH AND NOT A WRITE. It changes which rows the list
    # shows and nothing else: ``read_archived`` reads the pill and the list
    # before the first press, switches back to the folder it read, and reports
    # ``restored`` only when the pill wears that folder again, closed, on the
    # composer's own address, and the list read after EQUALS the list read
    # before. Nothing in any conversation is pressed; the archived rows are
    # read by the shipped list reader. ``tests/test_messaging_folders.py`` pins
    # that ``read_archived``'s sequence is its only caller.
    ("linkedin_server/messaging_folders.py", "_activate", "click"),
    # THE TWENTY-SECOND, 2026-11-26 (lane build-msg2, census M C14): the scheduled
    # posts list, ``scheduled_posts._press``, on ruling
    # SCHEDULED-LIST-AS-A-SHIPPED-READ (the orchestrator, 14:10, registered at
    # integration 4): "the post composer opened empty, Schedule post, then
    # View all scheduled posts; the list read (zero only on a drawn empty
    # headline), closed with nothing typed or scheduled, no draft verified,
    # and a stop on any autosave sign."
    #
    #   click   scheduled_posts._press -- on /preload/sharebox/ only, and only
    #           after the composer read EMPTY (one modal, its editor blank,
    #           Post drawn disabled): the modal's ``Schedule post`` button,
    #           then ``View all scheduled posts`` by its exact name, then the
    #           modal's own close button. Strict, every selector a constant.
    #
    # WHY HERE AND NOT THROUGH ``press``. ``press._COMPOSER_MARKERS`` refuses
    # every press on a composer, because a composer may autosave; that rule
    # stands, and this ruling is its one named exception, for exactly this
    # sequence. Nothing is typed (no fill, no keyboard call in the module); a
    # composer holding text before the first press, or a dialog or a toast
    # after the close, is an AUTOSAVE SIGN that stops every further press; and
    # the tool loads the composer a second time and reads it empty again,
    # where a kept draft would show. ``tests/test_scheduled_posts.py`` pins
    # the module's one pressing call site and its two callers.
    ("linkedin_server/scheduled_posts.py", "_press", "click"),
    # THE TWENTY-THIRD AND TWENTY-FOURTH, 2026-11-28 (lane build28, census
    # J 72 / P M4): ONE STORED RESUME HE NAMES, DOWNLOADED, on the ruling
    # RESUME-MENU-DOWNLOAD-SANCTIONED (the orchestrator, 2026-11-28 19:35,
    # registered in _audit/2026-11-28-build28.md): "A tool or capture may open
    # his own stored resume's card menu and press its Download item. It
    # fetches his own file through P C8's transport (D4-NO-OWN-BROWSER-CONTEXT)
    # and changes nothing on his account. Any sign that the item does more
    # than download (a dialog, a share sheet, a state change) stops the act
    # and is recorded." D4-NO-OWN-BROWSER-CONTEXT scopes the transport to his
    # attached browser. ``resume_files._press``, the one drain point:
    #
    #   click   resume_files._press -- step ``open``, the ONE
    #           ``button[aria-expanded]`` on the ONE card whose name reads
    #           the name he gave, pressed only while it reads closed with no
    #           item drawn and no other card's menu open; and step
    #           ``download``, the menu's ONE item whose whole word is
    #           ``Download``, among exactly the two words session 12 measured
    #           (``Delete`` is never pressed);
    #   press   resume_files._press -- step ``close``, the one Escape on that
    #           trigger, only when the menu still reads open after the
    #           download.
    #
    # WHY IT IS ARGUABLE RATHER THAN A WIDENING. It is a READ: a download asks
    # LinkedIn for a file HE uploaded and sends nothing outward -- no member
    # is notified, no setting moves, nothing is stored on LinkedIn. The page
    # is admitted (NAMED-SETTINGS-PAGES-RATIFIED) and the press never extends
    # reach (``press.check_address`` first); the target is chosen by the name
    # the list tool returned, matched exactly, never by position; the
    # download press runs only inside ``cdp_download.capture_download``, off
    # unless LINKEDIN_ENABLE_CDP_DOWNLOADS turns it on; and after the
    # download press, any sign of more than a download -- a moved address, a
    # dialog, a new tab, a card or a switch changed -- stops the act before
    # any further press, the closing Escape included, and is returned as the
    # ruling's record (``signs``). ``tests/test_resume_files.py`` pins that
    # ``_press`` is the module's only pressing site, refuses any step but its
    # three, and stops on each sign (RESUME-MENU-DOWNLOAD-SANCTIONED).
    ("linkedin_server/resume_files.py", "_press", "click"),
    ("linkedin_server/resume_files.py", "_press", "press"),
)


def enclosing_function(source: str, lineno: int) -> Optional[str]:
    """Name the INNERMOST function containing ``lineno``, or ``None``.

    Innermost rather than outermost, deliberately: a nested helper is reported
    as ITSELF, so a mutating call hidden one scope down inside a sanctioned
    function does not inherit that function's exemption. Module-level code has
    no enclosing function and comes back ``None``, which no entry in
    :data:`SANCTIONED_MUTATIONS` can match.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    best: Optional[tuple[int, str]] = None
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        end = getattr(node, "end_lineno", None)
        if end is None or not node.lineno <= lineno <= end:
            continue
        # Innermost == the enclosing candidate that starts latest.
        if best is None or node.lineno > best[0]:
            best = (node.lineno, node.name)
    return None if best is None else best[1]


def partition_mutation_hits(
    module_path: str, source: str
) -> tuple[list[tuple[int, str, str]], list[tuple[int, str, str]]]:
    """Split one module's scan into ``(sanctioned, unsanctioned)``.

    ``module_path`` is the module's path RELATIVE TO THE REPO ROOT in posix
    spelling -- ``linkedin_server/writes.py``. Relative and normalised because
    an absolute path differs between this machine and each of the three CI
    cells, and an allowlist keyed on something that varies per checkout is an
    allowlist that silently stops matching.

    THE CONSERVATION PROPERTY, which is what makes this safe to introduce at
    all: ``sanctioned + unsanctioned`` is exactly what
    :func:`scan_source_for_mutations` returned, partitioned -- nothing is
    dropped and nothing is invented, so a caller can check the union. A filter
    that quietly consumed a hit would be the same defect as a scanner that
    stopped seeing one.
    """
    sanctioned: list[tuple[int, str, str]] = []
    unsanctioned: list[tuple[int, str, str]] = []
    normalised = str(module_path).replace("\\", "/").lstrip("./")
    for hit in scan_source_for_mutations(source):
        lineno, kind, _line = hit
        function = enclosing_function(source, lineno)
        if (normalised, function, kind) in SANCTIONED_MUTATIONS:
            sanctioned.append(hit)
        else:
            unsanctioned.append(hit)
    return sanctioned, unsanctioned


# ---------------------------------------------------------------------------
# 2b. The injected JavaScript
# ---------------------------------------------------------------------------

#: This server injects a small amount of JavaScript to read the rendered DOM
#: (``dom.py``). Injected code is the one place where "we only call read
#: methods in Python" stops being a sufficient argument, so the JS gets its
#: own scan: any token that could change the page, submit something, or issue
#: a request fails the check.
JS_MUTATION_TOKENS: tuple[str, ...] = (
    ".click(",
    ".submit(",
    ".focus(",
    ".blur(",
    "dispatchEvent",
    "setAttribute",
    "removeAttribute",
    "innerHTML =",
    "outerHTML =",
    ".value =",
    ".remove(",
    "appendChild",
    "insertBefore",
    "replaceChild",
    "fetch(",
    "XMLHttpRequest",
    "navigator.sendBeacon",
    "localStorage.setItem",
    "sessionStorage.setItem",
    "document.cookie =",
    "window.location =",
    "location.href =",
    "history.pushState",
    "eval(",
)


#: REPLACING A BROWSER API IS A MUTATION, AND NO TOKEN ABOVE COULD SEE IT.
#: Found by the live lane 2026-09-24: a script that swaps
#: ``navigator.clipboard.writeText`` for a capturing function calls nothing,
#: sets no attribute and fetches nothing -- it replaces what the page's own code
#: will call next -- and the cannot-mutate test passed it. So an ASSIGNMENT (or
#: ``delete``) whose target is a member reached from a browser global, any
#: ``.prototype`` member, and the property-definition calls are refused too.
#: MEASURED BEFORE ADOPTION over the 58 JavaScript strings in this repository
#: -- every executed script, every ``*_JS`` constant, every inline evaluate in
#: ``scripts/`` -- with ZERO detections, and over 13 plants and 10 reads of the
#: same globals (``tests/test_readonly.py``).
_JS_BROWSER_ROOTS = (
    "window|document|navigator|globalThis|self|top|parent|frames|location|"
    "history|screen|console|localStorage|sessionStorage|indexedDB|caches|"
    "crypto|Element|HTMLElement|HTML[A-Za-z]*Element|Node|EventTarget|Document|"
    "Window|Navigator|Clipboard|ClipboardItem|Event|CustomEvent|MouseEvent|"
    "KeyboardEvent|XMLHttpRequest|Request|Response|Headers|WebSocket|"
    "MutationObserver|IntersectionObserver|Function|Object|Array|JSON|Promise|"
    "Reflect|Proxy|Symbol|Date|Math|String|Number|Boolean|RegExp|Error|URL|"
    "URLSearchParams|FormData|Blob|File|FileReader|Image|Audio|Notification|"
    "Worker"
)
_JS_MEMBER_CHAIN = r"(?:\s*\.\s*[A-Za-z_$][\w$]*|\s*\[[^\]\n]*\])+"
_JS_ASSIGNMENT = r"\s*(?:=(?![=>])|\+=|-=|\|\|=|&&=|\?\?=)"
JS_API_REPLACEMENT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"(?<![\w$.])(?:" + _JS_BROWSER_ROOTS + r")" + _JS_MEMBER_CHAIN
        + _JS_ASSIGNMENT
    ),
    re.compile(r"\.\s*prototype" + _JS_MEMBER_CHAIN + _JS_ASSIGNMENT),
    re.compile(r"\bdelete\s+(?:" + _JS_BROWSER_ROOTS + r")" + _JS_MEMBER_CHAIN),
    re.compile(
        r"\b(?:Object\s*\.\s*(?:defineProperty|defineProperties|setPrototypeOf)"
        r"|Reflect\s*\.\s*(?:defineProperty|set|setPrototypeOf|deleteProperty)"
        r"|__define[GS]etter__)\s*\("
    ),
    re.compile(
        r"\bObject\s*\.\s*assign\s*\(\s*(?:" + _JS_BROWSER_ROOTS + r")\b"
    ),
)

#: THE SCANNER'S SANCTIONED LIST: every API replacement a declared script may
#: make, EXACTLY. Keyed by ``(module path, script constant)``; valued by the
#: ``"API replacement: ..."`` entries :func:`scan_js_for_mutations` reports
#: for that script, one per occurrence. THE SCAN IS NOT WEAKENED BY IT: the
#: scan still reports every replacement, in every script. The certifying test
#: (``tests/test_readonly.py``) holds each declared script's findings EQUAL to
#: its entry -- one more replacement, or one fewer, is a red -- and every
#: undeclared script to none at all.
#:
#: ONE ENTRY, 2026-09-24, entered at lane G's merge of master: the live lane's
#: clipboard capture for ``M C72`` (copy the link of one of HIS OWN posts,
#: ``share_link.copy_own_post_link``). THE RULING IT RESTS ON:
#: SHARE-AND-POLL-PROOFS-OWN-POSTS (orchestrator, delegated) -- share-link
#: proofs use the operator's own posts only. THE EVIDENCE: it runs from ONE
#: call site, ``share_link._clipboard``, which ``SANCTIONED_MUTATIONS`` admits
#: as an ``evaluate`` on the same call; everything it replaces lives in this
#: server's own tab -- the page's two async clipboard writes, ``execCommand``
#: for ``"copy"`` only (every other command passes through), a capture box
#: and two idempotence flags defined on the page's own objects, and one
#: listener flag -- so the page's copy lands in the capture instead of on the
#: operator's system clipboard; and ``M C72`` was PROVEN on it live, 2026-09-24
#: (``_audit/2026-09-23-live-lane-session-1.md``, entry 12: one load, two
#: presses, the capture held the post's link, the price did not move). Until
#: this merge the script was held by the test-side declaration
#: ``SCRIPTS_THAT_REPLACE_PAGE_BEHAVIOUR`` on the ground that the token scan
#: could not see it; the replacement scan now does, so the declaration of WHAT
#: it may replace lives here, where the boundary freeze pins it.
SANCTIONED_API_REPLACEMENTS: dict[tuple[str, str], tuple[str, ...]] = {
    ("linkedin_server/share_link.py", "CLIPBOARD_JS"): (
        "API replacement: navigator.clipboard.writeText =",
        "API replacement: navigator.clipboard.write =",
        "API replacement: document.execCommand =",
        "API replacement: window.__lqCopyListenerInstalled =",
        "API replacement: Object.defineProperty(",
        "API replacement: Object.defineProperty(",
        "API replacement: Object.defineProperty(",
    ),
}


def scan_js_for_mutations(js: str) -> list[str]:
    """Return every mutating token found in an injected script.

    Two kinds of entry: a token from :data:`JS_MUTATION_TOKENS`, verbatim, and
    ``"API replacement: <what matched>"`` for a script that replaces a browser
    API -- see :data:`JS_API_REPLACEMENT_PATTERNS`.
    """
    found = [token for token in JS_MUTATION_TOKENS if token in js]
    for pattern in JS_API_REPLACEMENT_PATTERNS:
        for match in pattern.finditer(js):
            found.append("API replacement: " + " ".join(match.group(0).split()))
    return found


# ---------------------------------------------------------------------------
# 3. Verb list for the tool-surface check
# ---------------------------------------------------------------------------

#: Verbs whose presence in a tool NAME would advertise a mutation.
WRITE_VERBS: tuple[str, ...] = (
    "apply",
    "save",
    "post",
    "send",
    "message",
    "invite",
    "connect",
    "endorse",
    "follow",
    "like",
    "comment",
    "share",
    "delete",
    "remove",
    "update",
    "edit",
    "set",
    "toggle",
    "mark",
    "withdraw",
    "submit",
    "upload",
    "create",
    "add",
    "dismiss",
    "archive",
    "accept",
    "decline",
    # Added 2026-08-23 with the negation prefixes below: without the base verb
    # on this list, "unsubscribe" cannot be reached by stripping "un".
    "subscribe",
    # ADDED 2026-08-30, and it was SHOWN MISSING before it was added: on the
    # day linkedin_react_to_item was registered as a sanctioned write,
    # name_implies_write("linkedin_react_to_item") returned False. A write
    # tool whose name the write-verb guard does not recognise is the exact
    # hole this list exists to close, and it was invisible until a tool wore
    # the verb.
    #
    # MEASURED BEFORE ADDING, because this list feeds the DOCSTRING check too
    # and a verb that is also ordinary prose turns a guard into noise: across
    # every registered tool description, "react" appears as a whole word in
    # exactly ONE -- the tool named for it. Zero false positives.
    "react",
)

#: A THIRD RESIDUE, measured the same day, and the record of what was done
#: INSTEAD of widening this list -- because the first instinct was to widen it
#: and that instinct was wrong.
#:
#: ``linkedin_change_setting`` was registered on 2026-08-30 as a sanctioned
#: write, and ``name_implies_write`` returned False for it: "change" is on no
#: list. The obvious fix was to add "change" here. MEASURED FIRST: across every
#: registered tool description, "change" appears as a whole word in SIX, and
#: three of those are READS using it to describe the boundary ("has no way to
#: change anything about the posting"). Adding it would have fired the
#: DOCSTRING check -- which shares this list -- on three tools behaving
#: correctly, and a guard that cries wolf is a guard somebody switches off.
#:
#: SO THE TOOL WAS RENAMED INSTEAD, to ``linkedin_update_setting``. "update" is
#: already here, it is on the frozen conservation baseline in test_writes.py,
#: and the new name announces the write that the old one concealed. That is
#: the OPPOSITE of the rename loophole
#: ``test_a_sanctioned_write_cannot_evade_the_law_by_being_renamed`` exists to
#: close: that one is renaming so a write passes as a read, this is renaming so
#: a write stops passing as one. The guard found an under-declaring name and
#: the name was corrected, which is the guard working.
#:
#: The residue that remains is the general one, unchanged: a verb that is also
#: ordinary English cannot join this list while the name check and the
#: docstring check share it. Revisit with a segmenter that tells a verb in a
#: tool NAME from a verb in prose.

#: Prefixes that NEGATE a verb without stopping it being a write.
#:
#: MEASURED 2026-08-23. ``name_implies_write`` split a tool name into segments
#: and looked each up in :data:`WRITE_VERBS`, which holds ``save`` and
#: ``follow`` but held no negated form at all. So every one of these read as
#: NOT-A-WRITE:
#:
#:     linkedin_unsave_job   linkedin_unfollow   linkedin_unlike
#:     linkedin_unsubscribe  linkedin_disconnect
#:
#: **Undoing a write is still a write.** They were caught only because somebody
#: had hand-listed two of them in the tool-surface test's ``FORBIDDEN_TOOLS``,
#: which is the failure this module exists to avoid: a literal list sees the
#: instances someone remembered, and the generalising check cannot see the
#: CLASS.
#:
#: Verified against every live tool when this landed: all five are now caught
#: and NONE of the thirteen read tools became a false positive.
NEGATION_PREFIXES: tuple[str, ...] = ("un", "dis", "de")

#: THE RESIDUE, stated rather than left for someone to rediscover.
#:
#: 1. ``re`` is NOT in the set above, and that is a judgement rather than an
#:    oversight. It would correctly catch ``reset``, ``resend``, ``reapply``,
#:    ``repost`` and ``reconnect`` -- all genuine writes -- but it also turns
#:    ``remark`` into ``re`` + ``mark``, and a guard that cries wolf on an
#:    ordinary English word is a guard somebody switches off. Revisit only with
#:    a real ``re``-prefixed tool to justify it.
#: 2. This rule generalises over NEGATIONS OF KNOWN VERBS, not over unknown
#:    verbs. ``linkedin_boost_profile`` or ``linkedin_publish`` would still
#:    pass, because ``boost`` and ``publish`` are on no list. :data:`WRITE_VERBS`
#:    remains a hand-kept list at its root and the only honest fix for that is
#:    to keep adding to it.


def _segments_that_are_write_verbs(text: str) -> set[str]:
    """Every segment of ``text`` that is a write verb, negated or plain.

    One implementation shared by the name check and the docstring check, so the
    two can never drift into disagreeing about what a write verb is.
    """
    found: set[str] = set()
    for segment in re.split(r"[^a-z]+", text.lower()):
        if not segment:
            continue
        if segment in WRITE_VERBS:
            found.add(segment)
            continue
        for prefix in NEGATION_PREFIXES:
            if segment.startswith(prefix) and segment[len(prefix) :] in WRITE_VERBS:
                found.add(segment)
                break
    return found


def name_implies_write(name: str) -> bool:
    """True if a tool name contains a write verb as a whole word segment.

    A NEGATED write verb counts: ``linkedin_unsave_job`` advertises a mutation
    exactly as loudly as ``linkedin_save_job`` does.
    """
    return bool(_segments_that_are_write_verbs(name))


def iter_write_verbs_in(text: str) -> Iterable[str]:
    """Yield write verbs appearing as whole words in ``text``, negations too."""
    yield from sorted(_segments_that_are_write_verbs(text))


#: Words that turn a write verb into a boundary statement rather than a claim.
#: "has no way to add or remove" is exactly the sentence a read-only tool
#: SHOULD contain, so a docstring check that banned the verbs outright would
#: forbid the clearest possible documentation of the boundary.
_NEGATORS = (
    "no ",
    "not ",
    "never",
    "cannot",
    "can't",
    "without",
    "out of scope",
    "deliberately",
    "nothing",
    "none",
    "does not",
    "do not",
    "did not",
    "rather than",
    "instead of",
    "is not",
    "there is no",
)

#: How far back to look for a negator, in characters.
_NEGATION_WINDOW = 80

#: Every spelling a docstring could make a write claim in: the plain verbs and
#: their negated forms. ``\bsubscribe\b`` does not match inside
#: ``unsubscribe`` -- there is no word boundary between the two halves -- so
#: without this the docstring check carried the same blind spot the NAME check
#: did, and "this tool will unfollow the company" read as a claim about
#: nothing. Sorted longest-first so a negated form is reported as itself rather
#: than as the bare verb hiding inside it.
_CLAIMABLE_VERBS: tuple[str, ...] = tuple(
    sorted(
        set(WRITE_VERBS)
        | {
            prefix + verb
            for verb in WRITE_VERBS
            for prefix in NEGATION_PREFIXES
        },
        key=lambda word: (-len(word), word),
    )
)


def docstring_write_claims(text: str) -> list[tuple[str, str]]:
    """Return ``(verb, context)`` for write verbs used as an AFFIRMATIVE claim.

    A tool docstring may say what the tool cannot do; it may not say it does
    something that changes LinkedIn. Every occurrence of a write verb is
    checked for a negator in the preceding
    :data:`_NEGATION_WINDOW` characters, and only the unnegated ones come
    back.
    """
    lowered = (text or "").lower()
    claims: list[tuple[str, str]] = []
    for verb in _CLAIMABLE_VERBS:
        for match in re.finditer(rf"\b{re.escape(verb)}\b", lowered):
            window_start = max(0, match.start() - _NEGATION_WINDOW)
            window = lowered[window_start : match.start()]
            if any(negator in window for negator in _NEGATORS):
                continue
            context = lowered[window_start : match.end() + 30].strip()
            claims.append((verb, context))
    return claims


# ---------------------------------------------------------------------------
# 4. The launch boundary
# ---------------------------------------------------------------------------

#: The flag NAMES this server may hand Chromium, with their values stripped
#: off. The complete list it actually passes is ``config.LAUNCH_ARGS``; this
#: is the gate that list has to get through, and
#: ``tests/test_launch_boundary.py`` puts it through it.
#:
#: Two flags, and the reason the line is drawn immediately after them:
#:
#: * ``--disable-blink-features=AutomationControlled`` switches off the one
#:   Blink feature that sets ``navigator.webdriver = true``. Without it the
#:   browser announces on every page load that it is automated, and LinkedIn
#:   will not complete a sign-in. It flips one boolean. The browser still
#:   reports the user agent, platform, canvas, font list and timezone of the
#:   Chrome it actually is.
#: * ``--remote-debugging-port`` opens the DevTools port on 127.0.0.1 that
#:   the recovery path attaches to (``cdp_bridge.py``).
#:
#: Anything past those two is a different activity rather than a bigger
#: version of the same one: a stealth plugin, a spoofed user agent or
#: platform, a patched canvas/WebGL/font/audio fingerprint, a proxy,
#: randomised "human-like" delays, a captcha solver. This server does none of
#: them. The check exists because whoever reaches for one will be fixing a
#: real failure at the time, and this boundary should be something they have
#: to raise with the operator rather than something a reviewer has to happen
#: to notice in a diff.
PERMITTED_LAUNCH_FLAGS: tuple[str, ...] = (
    "--disable-blink-features",
    "--remote-debugging-port",
)

#: The only Blink feature that may be switched off. The flag takes a
#: comma-separated LIST and can disable arbitrary web-platform behaviour, so
#: permitting the flag NAME is not enough: this one value is sanctioned, and
#: every other value -- including this one with anything appended to it -- is
#: not.
_PERMITTED_BLINK_FEATURE = "AutomationControlled"


def assert_launch_flags_permitted(args: Iterable[str]) -> None:
    """Return quietly if every launch flag is permitted, else raise.

    Args:
        args: the arguments as handed to Chromium -- ``config.LAUNCH_ARGS``
            in practice. Each entry is ``--name`` or ``--name=value``.

    Raises:
        WriteAttemptError: an argument's name is not in
            :data:`PERMITTED_LAUNCH_FLAGS`, or ``--disable-blink-features``
            carries a value other than ``AutomationControlled``. It is the
            same error the navigation allowlist raises, for the same reason:
            this server was asked to do something it has no business doing,
            and the only correct outcome is a loud stop.
    """
    for arg in args:
        name, _, value = str(arg).partition("=")
        if name not in PERMITTED_LAUNCH_FLAGS:
            raise WriteAttemptError(
                f"launch flag {name!r} is not permitted. This server passes "
                f"exactly {len(PERMITTED_LAUNCH_FLAGS)} Chromium flags -- "
                f"{', '.join(PERMITTED_LAUNCH_FLAGS)} -- and nothing else: "
                "no stealth plugin, no user-agent or platform spoofing, no "
                "fingerprint patching, no proxy, no captcha solver. That is "
                "a deliberate boundary, so widening it is the operator's "
                "call to make and not a code review's."
            )
        if name == "--disable-blink-features" and value != _PERMITTED_BLINK_FEATURE:
            raise WriteAttemptError(
                f"launch flag {name!r} may switch off "
                f"{_PERMITTED_BLINK_FEATURE!r} and nothing else, not "
                f"{value!r}. That one feature is what sets "
                "navigator.webdriver, and turning it off is the difference "
                "between a sign-in completing and being refused; the same "
                "flag can disable arbitrary Blink behaviour, which is a "
                "different thing and needs the operator's say-so, not a "
                "code review's."
            )


def _import_pattern(*packages: str) -> re.Pattern[str]:
    """Compile a pattern matching an import statement for any of ``packages``.

    Anchored to the start of a line under ``re.MULTILINE``, so it fires on
    ``import x`` and on ``from x import y`` and on nothing else. A package
    named in a sentence, a docstring or a comment is prose, and prose is not
    a dependency.
    """
    names = "|".join(re.escape(package) for package in packages)
    return re.compile(rf"^\s*(?:import|from)\s+(?:{names})\b", re.MULTILINE)


#: Anti-detection libraries, matched on the IMPORT LINE ONLY. Pulling one of
#: these in would cross the boundary above in a second way -- not through a
#: flag but through a dependency -- so it gets its own scan, run over every
#: module of this package by ``tests/test_launch_boundary.py``.
#:
#: Anchoring on ``import``/``from`` rather than on a bare substring is
#: load-bearing, not tidiness: this package says out loud, in this very
#: module, that it does not use a stealth plugin and does not spoof a user
#: agent. A substring check would make documenting the boundary impossible,
#: which is a worse outcome than not checking at all.
EVASION_IMPORT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "stealth",
        _import_pattern(
            "playwright_stealth", "selenium_stealth", "puppeteer_stealth"
        ),
    ),
    ("undetected", _import_pattern("undetected_chromedriver")),
    (
        "captcha",
        _import_pattern("twocaptcha", "2captcha", "anticaptcha", "capsolver"),
    ),
    ("useragent_spoofing", _import_pattern("fake_useragent", "user_agents")),
    ("tls_spoofing", _import_pattern("curl_cffi", "tls_client")),
    ("fingerprint", _import_pattern("browserforge", "fingerprint_suite")),
)


def scan_source_for_evasion(source: str) -> list[tuple[int, str, str]]:
    """Return ``(line_number, label, line)`` for every evasion import found.

    Three kinds of line are skipped -- the same three
    :func:`scan_source_for_mutations` skips, and for the same reason, since
    the table above is built out of the very package names being hunted:

    * comments;
    * ``re.compile(...)`` lines;
    * any line ending in ``# readonly-ok``, so a genuine false positive is
      waived visibly in the diff rather than by quietly loosening a pattern.

    The fourth skip in :func:`scan_source_for_mutations` -- a line that is
    nothing but a quoted string -- is not repeated here because it cannot
    matter: these patterns match an import STATEMENT, and a bare literal is
    never one.
    """
    hits: list[tuple[int, str, str]] = []
    for lineno, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if "re.compile(" in stripped:
            continue
        if stripped.endswith("# readonly-ok"):
            continue
        for label, pattern in EVASION_IMPORT_PATTERNS:
            if pattern.search(line):
                hits.append((lineno, label, stripped))
                break
    return hits
