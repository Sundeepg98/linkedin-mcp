"""THE ADDRESS HALF of LinkedIn's AI generations on his own account: each composed from a tool's arguments and a closed table of LinkedIn's own query strings -- and opened by nothing yet.

## WHAT DECIDED IT

``AI-GENERATION-BUILT-AS-A-WRITE`` (the orchestrator, 2026-11-28, registered by
lane rejudge29): "AI-GENERATION-IS-A-NON-OUTWARD-WRITE's 'one capture per
feature' is taken by building each generation as a write in the standing shape:
a WriteSpec, the gate, a preview, and a single-use target-bound grant,
default-deny. The address is composed from tool arguments and a closed table of
LinkedIn's own query strings, never from a page-minted id. The first fire per
feature, scheduled by the orchestrator, is that feature's capture. Generated
text returns at runtime only, as untrusted text, and is never saved or published
without a further, separately gated act. No read admission of the guide overlay
or the enhance overlay." Reopener: the first fire shows the composed address
does not start the generation.

THIS MODULE IS THE ADDRESS AND NOTHING ELSE, the way ``search_verticals`` was the
address of three searches before their readers existed (lane build30,
2026-11-29). The write half -- one WriteSpec per feature, its gate, preview,
grant and tool, and the boundary change that lets the write door open these
addresses -- is the next build, and it lands with its own red-first tests. So
nothing in the package imports this module, and
``tests/test_every_orphan_module_is_ruled.py`` records that as a ruling.

## THE FEATURES, AND THE ROWS EACH SERVES

On a job posting (census ``J 116`` to ``J 120``, ``J 78`` and ``J 126``), the
hydrated posting draws THREE anchors on ``/preload/guideOverlay/``, each carrying
LinkedIn's own control label as its ``query``: 'Show match details', 'Create
cover letter' and 'Help me stand out' (``tests/fixtures/job_detail_hydrated.html``;
first measured by ledger amendment A13 on the 2026-08-23 raw capture). On his
profile (census ``P S2``), the Enhance control's overlay is
``/in/<his slug>/overlay/enhance/`` (captured 2026-09-20), composed here in the
``/in/me/`` form, so no slug enters an address.

## WHAT EACH POSTING ADDRESS CARRIES, MEASURED BY SHAPE ON THE RAW CAPTURE

Nine keys, every one read on the 2026-08-23 raw capture (gitignored) by shape:

    KEPT, LINKEDIN'S OWN WORDS (a closed table below):
      interop                    guideOverlay
      query                      the feature's control label
      intent, originalIntent     GuideIntent_JOB_SEEKING_AGENT
    COMPOSED FROM THE TOOL'S ARGUMENT:
      pageContextJobPostingUrns  urn:li:fsd_jobPosting:<the posting's id>
    NEVER WRITTEN, each a PAGE-MINTED id or a page-built blob:
      originalThreadMailbox      a guide mailbox urn naming his account
      conversationUrn            a guide conversation urn the page minted
      contextUrns                the same conversation
      trackingId                 a page-minted tracking token
      customContext              the posting id beside a page-minted sub-intent

So the composed address names WHICH POSTING (the tool's job id) and WHICH
FEATURE (LinkedIn's own label), and nothing the page minted. Whether LinkedIn
starts the generation from that address is exactly the ruling's reopener: the
first fire measures it.

## IT TOUCHES NO PAGE

No function here takes a page, imports the browser or ``dom``, or navigates. A
refusal names the argument and a closed reason, never the value.
"""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlencode

#: The guide overlay every posting feature opens, on LinkedIn's host.
GUIDE_OVERLAY_URL = "https://www.linkedin.com/preload/guideOverlay/"

#: LinkedIn's own words, as the hydrated posting draws them: the overlay's
#: ``interop`` value and the job-seeking intent written into both intent keys.
GUIDE_INTEROP = "guideOverlay"
GUIDE_INTENT = "GuideIntent_JOB_SEEKING_AGENT"

#: The closed table of posting features: the key a tool names, LinkedIn's own
#: control label (the ``query`` it draws), and the census rows the feature
#: serves.
POSTING_FEATURES: dict[str, dict[str, Any]] = {
    "match_details": {
        "query": "Show match details",
        "rows": ("J 116", "J 117", "J 118", "J 119", "J 120"),
    },
    "cover_letter": {"query": "Create cover letter", "rows": ("J 78",)},
    "stand_out": {"query": "Help me stand out", "rows": ("J 126",)},
}

#: The posting's own urn, from the tool's job id: its kind measured by shape on
#: the raw capture (``urn:li:fsd_jobPosting:`` and ten digits).
POSTING_URN_PREFIX = "urn:li:fsd_jobPosting:"
POSTING_KEY = "pageContextJobPostingUrns"

#: The keys a posting's anchors carry that this module NEVER writes.
PAGE_MINTED_KEYS: tuple[str, ...] = (
    "originalThreadMailbox", "conversationUrn", "contextUrns", "trackingId", "customContext",
)

#: His profile's enhance overlay, in the /in/me/ form only (census P S2).
ENHANCE_OVERLAY_URL = "https://www.linkedin.com/in/me/overlay/enhance/"

#: A job id is a run of ASCII digits; LinkedIn's are ten today, and the bound
#: is the package's job-id budget, not a measurement.
_JOB_ID_MAX = 20


def _refusal(argument: str, refused: str, why: str) -> dict[str, Any]:
    return {"built": False, "argument": argument, "refused": refused, "why": why}


#: THE ONE PLACE THE TARGET GOES (lane build31, 2026-11-29): a write spec's
#: ``url_template`` is formatted with ``{target}``, and the posting's urn is
#: the LAST key, so the target -- a run of ASCII digits, which percent-encoding
#: leaves as they are -- is appended after the encoded prefix. The composer
#: below fills this same template, so the address the write door rebuilds and
#: the address this module composes are one string.
TARGET_FIELD = "{target}"


def posting_generation_template(feature: str) -> str:
    """The guide-overlay address of one posting feature with ``{target}`` where
    the job id goes. Raises ``KeyError`` for a feature off the closed table."""
    spec = POSTING_FEATURES[feature]
    query = urlencode([
        ("interop", GUIDE_INTEROP),
        ("query", spec["query"]),
        ("intent", GUIDE_INTENT),
        ("originalIntent", GUIDE_INTENT),
        (POSTING_KEY, POSTING_URN_PREFIX),
    ])
    return f"{GUIDE_OVERLAY_URL}?{query}{TARGET_FIELD}"


def posting_generation_pattern(feature: str) -> "re.Pattern[str]":
    """The one shape a posting feature's address may take: the five keys in
    order, LinkedIn's own words for this feature, and a job id of 1 to 20
    ASCII digits as the last value. Anchored at both ends."""
    prefix = posting_generation_template(feature)[: -len(TARGET_FIELD)]
    return re.compile("^" + re.escape(prefix) + r"[0-9]{1,%d}$" % _JOB_ID_MAX)


#: His enhance overlay's one shape: the /in/me/ form, nothing after it.
ENHANCE_OVERLAY_PATTERN = re.compile("^" + re.escape(ENHANCE_OVERLAY_URL) + "$")


def compose_posting_generation(feature: Any, *, job_id: Any) -> dict[str, Any]:
    """The guide-overlay address for one feature on one posting, or a refusal.

    Returns one of::

        {"built": True, "url": <address>, "feature": <key>, "rows": (...)}
        {"built": False, "argument": <name>, "refused": <literal>, "why": <sentence>}

    ``url`` carries the feature's closed query strings and the posting's urn
    built from ``job_id`` alone; nothing a page minted enters it. A refusal
    never quotes the value it refused.
    """
    if not isinstance(feature, str) or feature not in POSTING_FEATURES:
        return _refusal("feature", "unknown_feature",
                        "the feature is not one of the closed posting features")
    text = job_id if isinstance(job_id, str) else ""
    if isinstance(job_id, int) and not isinstance(job_id, bool):
        text = str(job_id)
    if not (text.isascii() and text.isdigit() and 0 < len(text) <= _JOB_ID_MAX):
        return _refusal("job_id", "job_id_not_digits",
                        "a job id is a run of ASCII digits, as the posting's own address writes it")
    spec = POSTING_FEATURES[feature]
    return {"built": True, "url": posting_generation_template(feature).format(target=text),
            "feature": feature, "rows": spec["rows"]}


def compose_profile_enhance() -> dict[str, Any]:
    """His own profile's enhance overlay (census ``P S2``): no argument, the
    /in/me/ form, so the address can name nobody else."""
    return {"built": True, "url": ENHANCE_OVERLAY_URL, "feature": "enhance_profile",
            "rows": ("P S2",)}
