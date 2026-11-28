"""Lane admit29 admissions: lane admit-prep28's named settings pages, as the orchestrator ruled, red-first.

Record: ``_audit/2026-11-29-admit29.md``. Each page is admitted BY NAME, in its
own commit, under ONE-NAMED-SETTINGS-PAGE-AT-A-TIME as
NAMED-SETTINGS-PAGES-RATIFIED reads it ("one named settings page per commit is
within the ruling"), with HIS-OWN-SETTINGS-NOT-OUTWARD. The orchestrator ruled
on lane admit-prep28's plan on 2026-11-28 (20:5x): Visibility first; the Sign in
& security category stays EXCLUDED; the hashtag page held
(``tests/test_the_hashtag_page_stays_held.py``); the later ads pages after the
first five's captures.

THE SPELLINGS ARE MEASURED, NOT GUESSED: each is a link a tracked words
skeleton draws, counted, its label read where the skeleton keeps it -- or, for
an address no skeleton carries, the committed table line that records it.

WHERE A FORBIDDEN SUBSTRING IS CROSSED, the line is half of a two-gate
admission: one paired exemption excuses exactly the substrings the address
trips, for that anchored address alone (READ-PAST-AN-ACT-SUBSTRING). The
Visibility category's ``visibility`` is a DERIVED reading of that ruling, and
the line's own comment in ``readonly.py`` states it, as the orchestrator
ordered.

READ-ONLY, ZERO PRESSES: every control on these pages is a write with its own
row and spec; the press gate refuses every one.

THE CONDITIONS, EACH A TEST BELOW, are lane admit26's harness as lane settings7
applied it (``tests/test_settings7_admissions.py``):

1. ONE exact, anchored pattern per address, carrying no wildcard.
2. A control is shown failing: every sibling spelling is still refused, on the
   gate its entry names, and the refusal's own sentence is checked.
3. Where a forbidden substring is crossed, the exemption excuses EXACTLY the
   substrings the address trips, for exactly that anchored address, and the
   forbidden tuple is unchanged; otherwise no exemption exists. EITHER GATE
   ALONE ADMITS NOTHING.
4. The blast radius, measured on concrete urls before and after (never a
   grep): each admission newly admits exactly its own spellings and refuses
   nothing new.

Nothing here opens a page.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import NamedTuple, Optional

import pytest

from linkedin_server import press, readonly, writes
from linkedin_server.errors import WriteAttemptError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import blast_radius  # noqa: E402

B = "https://www.linkedin.com"

ALLOWLIST_SENTENCE = "not on the read-only allowlist"
PATTERN_WOULD_ADMIT = "A READ PATTERN DOES ADMIT THIS ADDRESS"

#: The forbidden tuple's size when this lane began. An admission here never
#: shortens it.
FORBIDDEN_TUPLE_SIZE = 33

#: Where the spellings were measured.
PRIVACY_WORDS = ROOT / "tests" / "fixtures" / "live12" / "privacy_words.html"
ACCOUNT_WORDS = ROOT / "tests" / "fixtures" / "live11" / "sessions_surface_words.html"
ADS_WORDS = ROOT / "tests" / "fixtures" / "synthetic" / "live11_ads_words.html"
CATEGORIES = "/mypreferences/d/categories/"


class Sibling(NamedTuple):
    url: str
    #: The forbidden substring that must refuse it, or None when the
    #: allowlist alone must refuse it.
    gate: Optional[str]
    why: str


class Drawn(NamedTuple):
    """A tracked words skeleton that draws the address as a link."""

    fixture: Path
    #: How many links to the address it draws, counted.
    times: int
    #: LinkedIn's label inside each link, or None where the skeleton reduced it.
    label: Optional[str]


class Recorded(NamedTuple):
    """A committed table line that records the address, for one no tracked
    skeleton carries: every needle must sit on ONE line of the file."""

    table: Path
    needles: tuple


class Admission(NamedTuple):
    key: str
    rows: tuple
    address: str
    siblings: tuple
    #: Where LinkedIn's own spelling was measured.
    drawn: tuple
    #: The forbidden substrings the address trips and its paired exemption
    #: excuses; empty for an allowlist-silence admission.
    excused: frozenset = frozenset()
    #: Where the spelling is recorded, when no tracked skeleton draws it.
    recorded: tuple = ()


def _slash_twin(url: str) -> str:
    return url[:-1] if url.endswith("/") else url + "/"


def _own(adm) -> set:
    return {adm.address, _slash_twin(adm.address)}


VISIBILITY = f"{B}{CATEGORIES}profile-visibility/"

#: The ads setting pages' tree, and the two substrings each address trips.
ADS = f"{B}/mypreferences/m/settings/"
SETTINGS_PAIR = frozenset({"/settings/", "settings"})

DATA_AND_ACTIVITY = f"{B}/mypreferences/m/manage-data-and-activity/"
PURCHASES = f"{B}/manage/purchases-payments/purchases/"


def _ads_siblings(word: str, later: Sibling) -> tuple:
    """Every ads page's siblings, each gate MEASURED on the shipped tuple
    (scratch `sibs29.py`), plus one later page of its row, not admitted here."""
    page = f"{ADS}{word}/"
    return (
        Sibling(page + "?x=1", "/settings/", "a query"),
        Sibling(page + "edit/", "/settings/", "a sub-path"),
        Sibling(page.rstrip("/") + "x/", "/settings/", "a longer leaf"),
        Sibling(f"{ADS}{word.title()}/", "/settings/", "another case"),
        Sibling(f"{B}/mypreferences/d/settings/{word}/", "/settings/",
                "the /d/ tree's spelling, which nothing draws"),
        Sibling(f"{B}/mypreferences/m/{word}/", None,
                "the /settings/-less spelling, which nothing draws"),
        Sibling(page + "../who-can-message-me/", "/settings/", "a traversal onto a messaging setting"),
        Sibling(ADS, "/settings/", "the settings root"),
        Sibling(f"{ADS}who-can-message-me/", "/settings/", "a setting page outside the ads category"),
        later,
    )


ADMISSIONS = (
    Admission(
        key="visibility-category",
        rows=("N 143", "P O22"),
        address=VISIBILITY,
        excused=frozenset({CATEGORIES, "visibility"}),
        drawn=(
            Drawn(PRIVACY_WORDS, 2, "Visibility"),
            Drawn(ACCOUNT_WORDS, 2, "Visibility"),
            Drawn(ADS_WORDS, 2, "Visibility"),
        ),
        siblings=(
            Sibling(f"{B}{CATEGORIES}", CATEGORIES, "the category root"),
            Sibling(f"{B}{CATEGORIES}account", CATEGORIES, "the account category"),
            Sibling(f"{B}{CATEGORIES}notifications", CATEGORIES, "the notifications category"),
            Sibling(f"{B}{CATEGORIES}sign-in-and-security", CATEGORIES,
                    "the security category: READ-PAST-AN-ACT-SUBSTRING excludes it, and the "
                    "orchestrator declined its admission (2026-11-28)"),
            Sibling(VISIBILITY + "?x=1", CATEGORIES, "a query"),
            Sibling(VISIBILITY + "blocking/", CATEGORIES,
                    "a sub-path: each page the category lists is admitted by its own name or not at all"),
            Sibling(VISIBILITY.rstrip("/") + "x", CATEGORIES, "a longer leaf"),
            Sibling(f"{B}{CATEGORIES}Profile-Visibility/", CATEGORIES, "another case"),
            Sibling(VISIBILITY + "../../close-accounts", CATEGORIES,
                    "a traversal onto the account-ending address"),
            Sibling(f"{B}/mypreferences/d/profile-visibility", "visibility",
                    "a visibility setting page: the word keeps its reach"),
            Sibling(f"{B}/mypreferences/d/profile-visibility-for-partners", "visibility",
                    "another member of the word's class"),
            Sibling(f"{B}/mypreferences/m/categories/profile-visibility/", "visibility",
                    "the /m/ tree's spelling, which nothing draws"),
        ),
    ),
    # THE FIRST ADS SETTING PAGE OF EACH OF HIS FIVE ADVERTISING-DATA ROWS, each
    # drawn once on session 11's Advertising data capture (its label reduced in
    # the tracked copy, the path word kept by keyed shape). The other eleven
    # pages are LATER, after these five's captures (the orchestrator, 2026-11-28).
    Admission(
        key="ads-connections",
        rows=("P P10",),
        address=f"{ADS}ads-connections/",
        excused=SETTINGS_PAIR,
        drawn=(Drawn(ADS_WORDS, 1, None),),
        siblings=_ads_siblings(
            "ads-connections",
            Sibling(f"{ADS}ads-companies-followed/", "/settings/",
                    "the row's next page, LATER (after the first five's captures)"),
        ),
    ),
    Admission(
        key="ads-inferred-location",
        rows=("P P11",),
        address=f"{ADS}ads-inferred-location/",
        excused=SETTINGS_PAIR,
        drawn=(Drawn(ADS_WORDS, 1, None),),
        siblings=_ads_siblings(
            "ads-inferred-location",
            Sibling(f"{B}/mypreferences/m/interest-categories/", None,
                    "the row's other page, LATER (after the first five's captures)"),
        ),
    ),
    Admission(
        key="ads-beyond-linkedin",
        rows=("P P12",),
        address=f"{ADS}ads-beyond-linkedin/",
        excused=SETTINGS_PAIR,
        drawn=(Drawn(ADS_WORDS, 1, None),),
        siblings=_ads_siblings(
            "ads-beyond-linkedin",
            Sibling(f"{ADS}ads-interactions-with-business/", "/settings/",
                    "the row's next page, LATER (after the first five's captures)"),
        ),
    ),
    Admission(
        key="ads-personalization",
        rows=("P P13",),
        address=f"{ADS}ads-personalization/",
        excused=SETTINGS_PAIR,
        drawn=(Drawn(ADS_WORDS, 1, None),),
        siblings=_ads_siblings(
            "ads-personalization",
            Sibling(f"{ADS}ads-location/", "/settings/",
                    "the row's one page is this one; a page of another row, LATER"),
        ),
    ),
    Admission(
        key="ads-by-age",
        rows=("P P14",),
        address=f"{ADS}ads-by-age/",
        excused=SETTINGS_PAIR,
        drawn=(Drawn(ADS_WORDS, 1, None),),
        siblings=_ads_siblings(
            "ads-by-age",
            Sibling(f"{ADS}ads-by-gender/", "/settings/",
                    "the row's other page, LATER (after the first five's captures)"),
        ),
    ),
    # HIS DATA-AND-ACTIVITY PAGE (census J 87), drawn on his Data privacy
    # category page beside the two settings7 admitted (its label not measured
    # in the tracked copy). It trips no forbidden substring: allowlist silence
    # alone, so no exemption.
    Admission(
        key="manage-data-and-activity",
        rows=("J 87",),
        address=DATA_AND_ACTIVITY,
        drawn=(Drawn(PRIVACY_WORDS, 1, None),),
        siblings=(
            Sibling(DATA_AND_ACTIVITY + "?x=1", None, "a query"),
            Sibling(DATA_AND_ACTIVITY + "expressed-interest/", None,
                    "a sub-path: a record the page may draw is the capture's to spell"),
            Sibling(DATA_AND_ACTIVITY.rstrip("/") + "x/", None, "a longer leaf"),
            Sibling(f"{B}/mypreferences/m/Manage-Data-And-Activity/", None, "another case"),
            Sibling(f"{B}/mypreferences/d/manage-data-and-activity/", None,
                    "the /d/ tree's spelling, which nothing draws"),
            Sibling(f"{ADS}manage-data-and-activity/", "/settings/", "the settings tree's spelling"),
            Sibling(f"{B}/mypreferences/m/demographic-info/", None,
                    "its neighbour on the same category page, sensitive self-identification"),
            Sibling(DATA_AND_ACTIVITY + "../close-accounts", "/close-accounts",
                    "a traversal onto the account-ending address"),
            Sibling(f"{B}/psettings/data-and-activity", "/psettings/", "the legacy namespace"),
        ),
    ),
    # HIS PURCHASE HISTORY (census P N32, the payments half P-N22-SPLITS split
    # from P N22): the static named purchases address. NO TRACKED SKELETON
    # CARRIES IT -- session 12's Manage Premium account skeleton draws only the
    # per-purchase form, masked -- so its spelling is the one the census
    # tables record: LinkedIn's app route table (completeness-annotations.tsv,
    # RECORDED) and P N22's cell, which names 'View purchase history' at it
    # (captured 2026-09-23, raw, gitignored). The landing load settles it.
    Admission(
        key="purchase-history",
        rows=("P N32",),
        address=PURCHASES,
        drawn=(),
        recorded=(
            Recorded(ROOT / "_audit" / "_census" / "completeness-annotations.tsv",
                     ("/manage/purchases-payments/purchases\t", "purchase history", "RECORDED")),
            Recorded(ROOT / "_audit" / "_census" / "profile.md",
                     ("| N22 |", "'View purchase history' at `/manage/purchases-payments/purchases/`")),
        ),
        siblings=(
            Sibling(PURCHASES + "?x=1", None, "a query"),
            Sibling(PURCHASES + "1234567890/", None,
                    "one purchase's own page, the id form: never the page-drawn id (P-N22-SPLITS)"),
            Sibling(PURCHASES + "1234567890", None, "the same, without the slash"),
            Sibling(PURCHASES + "1234567890/cancel/", None,
                    "a purchase act's spelling (PURCHASES-STAY-MANUAL)"),
            Sibling(PURCHASES.rstrip("/") + "x/", None, "a longer leaf"),
            Sibling(f"{B}/manage/Purchases-Payments/Purchases/", None, "another case"),
            Sibling(f"{B}/manage/purchases-payments/", None, "the parent"),
            Sibling(f"{B}/manage/purchases-payments/payment-methods/", None,
                    "a payments page nothing admits"),
            Sibling(PURCHASES + "../cancel/", None, "a traversal"),
            Sibling(f"{B}/premium/products/", None, "a purchase page"),
        ),
    ),
)

KEYS = [a.key for a in ADMISSIONS]


def _refusal(url: str) -> str:
    with pytest.raises(WriteAttemptError) as caught:
        readonly.assert_read_url(url)
    return str(caught.value)


def _lines_for(url: str):
    return [p for p in readonly._ALLOWED_URL_PATTERNS if p.match(url)]


def _exemptions_for(url: str):
    return [
        (p, s) for p, s in readonly._FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS
        if p.match(url)
    ]


def _trips(url: str) -> frozenset:
    lowered = url.lower()
    return frozenset(s for s in readonly._FORBIDDEN_URL_SUBSTRINGS if s in lowered)


@pytest.mark.parametrize("adm", ADMISSIONS, ids=KEYS)
def test_the_spelling_is_the_one_a_capture_draws(adm):
    """MEASURED: the address is a link the tracked skeleton draws, counted, and
    its label is LinkedIn's own where the skeleton keeps it -- or, where no
    skeleton carries it, a committed table line records it."""
    assert adm.drawn or adm.recorded, adm.key
    for recorded in adm.recorded:
        lines = recorded.table.read_text(encoding="utf-8").splitlines()
        hits = [line for line in lines if all(n in line for n in recorded.needles)]
        assert len(hits) == 1, (adm.key, recorded.table.name, len(hits))
    for drawn in adm.drawn:
        text = drawn.fixture.read_text(encoding="ascii")
        anchor = 'href="%s"' % adm.address
        assert text.count(anchor) == drawn.times, (adm.key, drawn.fixture.name, text.count(anchor))
        if drawn.label is None:
            continue
        for link in text.split(anchor)[1:]:
            assert "\n%s\n" % drawn.label in link.split("</a>", 1)[0], (adm.key, drawn.fixture.name)


@pytest.mark.parametrize("adm", ADMISSIONS, ids=KEYS)
def test_the_address_is_admitted_through_the_shipped_gate(adm):
    for url in sorted(_own(adm)):
        assert readonly.is_read_url(url), (adm.key, url)


@pytest.mark.parametrize("adm", ADMISSIONS, ids=KEYS)
def test_exactly_one_anchored_line_carries_it_and_it_has_no_wildcard(adm):
    lines = _lines_for(adm.address)
    assert len(lines) == 1, (adm.key, [p.pattern for p in lines])
    source = lines[0].pattern
    assert source.startswith("^https://www\\.linkedin\\.com/"), source
    assert source.endswith("$"), source
    for token in (".*", ".+", r"\w", r"\S", r"\d", "[^"):
        assert token not in source, (adm.key, token, source)


@pytest.mark.parametrize("adm", ADMISSIONS, ids=KEYS)
def test_the_exemption_excuses_exactly_what_the_address_trips(adm):
    # MEASURED against the shipped tuple, not copied from the table above.
    assert _trips(adm.address) == adm.excused, (adm.key, _trips(adm.address))
    entries = _exemptions_for(adm.address)
    if not adm.excused:
        assert entries == [], (adm.key, entries)
        return
    assert len(entries) == 1, (adm.key, entries)
    assert entries[0][1] == adm.excused, (adm.key, entries[0][1])


@pytest.mark.parametrize(
    "adm", [a for a in ADMISSIONS if a.excused],
    ids=[a.key for a in ADMISSIONS if a.excused],
)
def test_without_the_exemption_the_substring_refuses_and_says_a_pattern_would_admit(
    adm, monkeypatch
):
    """THE FIRST GATE ALONE: the allowlist line cannot admit it by itself."""
    kept = tuple(
        (p, s) for p, s in readonly._FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS
        if not p.match(adm.address)
    )
    assert len(kept) == len(readonly._FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS) - 1
    monkeypatch.setattr(readonly, "_FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS", kept)
    assert not readonly.is_read_url(adm.address)
    assert PATTERN_WOULD_ADMIT in _refusal(adm.address), adm.key


@pytest.mark.parametrize(
    "adm", [a for a in ADMISSIONS if a.excused],
    ids=[a.key for a in ADMISSIONS if a.excused],
)
def test_the_exemption_alone_admits_nothing(adm, monkeypatch):
    """THE SECOND GATE ALONE: with the line gone, the exemption excuses the
    substrings and the allowlist's silence still refuses."""
    kept = tuple(p for p in readonly._ALLOWED_URL_PATTERNS if not p.match(adm.address))
    monkeypatch.setattr(readonly, "_ALLOWED_URL_PATTERNS", kept)
    assert readonly._pattern_exempted_substrings(adm.address) == adm.excused
    assert not readonly.is_read_url(adm.address)
    assert ALLOWLIST_SENTENCE in _refusal(adm.address), adm.key


@pytest.mark.parametrize("adm", ADMISSIONS, ids=KEYS)
def test_every_sibling_is_still_refused_on_the_gate_that_names_it(adm):
    for sib in adm.siblings:
        assert not readonly.is_read_url(sib.url), (adm.key, sib.why)
        message = _refusal(sib.url)
        if sib.gate is None:
            assert ALLOWLIST_SENTENCE in message, (adm.key, sib.why, message)
        else:
            assert "contains %r" % sib.gate in message, (adm.key, sib.why, message)
        assert readonly._pattern_exempted_substrings(sib.url) == frozenset(), (
            adm.key, sib.why)


@pytest.mark.parametrize("adm", ADMISSIONS, ids=KEYS)
def test_without_the_line_the_address_is_refused(adm, monkeypatch):
    """The proven rollback: the line alone admits it."""
    kept = tuple(
        p for p in readonly._ALLOWED_URL_PATTERNS if not p.match(adm.address)
    )
    assert len(kept) == len(readonly._ALLOWED_URL_PATTERNS) - 1
    monkeypatch.setattr(readonly, "_ALLOWED_URL_PATTERNS", kept)
    assert not readonly.is_read_url(adm.address)


@pytest.mark.parametrize("adm", ADMISSIONS, ids=KEYS)
def test_each_admission_newly_admits_exactly_its_own_spellings(adm):
    """THE BLAST RADIUS of each line, over the shipped corpus plus every
    address in this file -- before and after, on concrete urls."""
    own = _own(adm)
    corpus = sorted(
        set(blast_radius.corpus())
        | own
        | {s.url for a in ADMISSIONS for s in a.siblings}
        | {a.address for a in ADMISSIONS}
    )
    allow = readonly._ALLOWED_URL_PATTERNS
    exempt = readonly._FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS
    after = {url: readonly.is_read_url(url) for url in corpus}
    try:
        readonly._ALLOWED_URL_PATTERNS = tuple(
            p for p in allow if not p.match(adm.address)
        )
        readonly._FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS = tuple(
            (p, s) for p, s in exempt if not p.match(adm.address)
        )
        before = {url: readonly.is_read_url(url) for url in corpus}
    finally:
        readonly._ALLOWED_URL_PATTERNS = allow
        readonly._FORBIDDEN_SUBSTRING_PATTERN_EXEMPTIONS = exempt
    gained = sorted(u for u in corpus if after[u] and not before[u])
    lost = sorted(u for u in corpus if before[u] and not after[u])
    assert gained == sorted(own), (adm.key, gained)
    assert lost == [], (adm.key, lost)


@pytest.mark.parametrize("adm", ADMISSIONS, ids=KEYS)
def test_the_press_gate_refuses_every_control_on_the_page(adm):
    """READ-PAST-AN-ACT-SUBSTRING'S THIRD CONDITION, "the press gate still
    refusing every control", MEASURED OFFLINE: no entry of
    ``press.SENSITIVITY_BASES`` reaches the page, so ``sensitivity_basis`` is
    None and every sanctioned shape is refused before the click; and no
    sanctioned write spec's pattern or template names it."""
    for url in sorted(_own(adm)):
        assert press.sensitivity_basis(url) is None, (adm.key, url)
        for shape in press.SANCTIONED_SHAPES:
            verdict = press.check_basis(url, shape)
            assert verdict.get("refused") == "no_sensitivity_basis", (adm.key, url, shape, verdict)
            verdict = press.evaluate(url=url, shape=shape)
            assert verdict.get("refused") == "no_sensitivity_basis", (adm.key, url, shape, verdict)
        path = url.split("linkedin.com", 1)[1].rstrip("/")
        for name, spec in writes.SANCTIONED_WRITES.items():
            pattern = getattr(spec, "url_pattern", None)
            assert not (pattern is not None and pattern.match(url)), (adm.key, name, url)
            assert path not in (getattr(spec, "url_template", None) or ""), (adm.key, name, url)


def test_the_press_gate_check_can_fail(monkeypatch):
    """THE CHECK CAN FAIL: a basis planted for a prefix these pages carry
    reaches them by containment -- the inheritance that holds the hashtag page
    back."""
    planted = (("/mypreferences/", {"kind": "sensitive", "counters": ("off_state",),
                                    "why": "planted by this test"}),) + tuple(press.SENSITIVITY_BASES)
    monkeypatch.setattr(press, "SENSITIVITY_BASES", planted)
    for adm in ADMISSIONS:
        if "/mypreferences/" in adm.address:
            assert press.sensitivity_basis(adm.address) is not None, adm.key


def test_the_forbidden_tuple_is_unchanged_and_every_crossed_substring_is_in_it():
    assert len(readonly._FORBIDDEN_URL_SUBSTRINGS) == FORBIDDEN_TUPLE_SIZE
    for adm in ADMISSIONS:
        for bad in adm.excused:
            assert bad in readonly._FORBIDDEN_URL_SUBSTRINGS, (adm.key, bad)


def test_the_table_holds_no_duplicate_address():
    addresses = [a.address for a in ADMISSIONS]
    assert len(addresses) == len(set(addresses)), addresses
