"""THE AI GENERATIONS' ADDRESSES: composed from a tool's arguments and LinkedIn's own query strings, never a page-minted id -- and admitted by no read door.

Ruling ``AI-GENERATION-BUILT-AS-A-WRITE`` (2026-11-28). The module is
``linkedin_server.ai_generation``, the address half of the build; its write half
(the WriteSpecs, gate, grant and tool) lands later with its own tests. Census
rows ``J 78``, ``J 116`` to ``J 120``, ``J 126`` and ``P S2``.

    1  the closed table is the posting's own words, measured on the fixture
    2  the composer: what it writes, what it never writes, what it refuses
    3  no read door and no press reaches either overlay
    4  it touches no page, and nothing wires it yet

Nothing here opens a page.
"""

from __future__ import annotations

import ast
import html
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import pytest

from linkedin_server import ai_generation as ai
from linkedin_server import press, readonly

REPO = Path(__file__).resolve().parent.parent
POSTING = REPO / "tests" / "fixtures" / "job_detail_hydrated.html"
MODULE = REPO / "linkedin_server" / "ai_generation.py"

#: A job id the identity guard declares invented.
JOB_ID = "5417062"


def _drawn_guide_anchors() -> list[dict[str, str]]:
    """Every guide-overlay anchor the hydrated posting draws, as its query."""
    text = POSTING.read_text(encoding="utf-8")
    out = []
    for href in re.findall(r'href="(/preload/guideOverlay/[^"]*)"', text):
        out.append(dict(parse_qsl(urlsplit(html.unescape(href)).query, keep_blank_values=True)))
    return out


# ---------------------------------------------------------------------------
# 1. The closed table is the posting's own words
# ---------------------------------------------------------------------------


def test_the_three_features_are_the_three_labels_the_posting_draws():
    drawn = _drawn_guide_anchors()
    assert len(drawn) == 3
    assert sorted(a["query"] for a in drawn) == sorted(
        spec["query"] for spec in ai.POSTING_FEATURES.values())


def test_the_kept_query_strings_are_the_ones_the_posting_draws():
    for anchor in _drawn_guide_anchors():
        assert anchor["interop"] == ai.GUIDE_INTEROP
        assert anchor["intent"] == ai.GUIDE_INTENT
        assert anchor["originalIntent"] == ai.GUIDE_INTENT
        assert ai.POSTING_KEY in anchor


def test_every_key_the_posting_draws_is_kept_composed_or_named_never_written():
    """THE CLOSED ACCOUNT: each key an anchor carries is LinkedIn's own word
    (kept), the posting's urn (composed from the tool's job id), or a
    page-minted id this module never writes. The tracked fixture drops the
    trackingId the raw capture carried; the table names it anyway."""
    kept = {"interop", "query", "intent", "originalIntent"}
    for anchor in _drawn_guide_anchors():
        unaccounted = set(anchor) - kept - {ai.POSTING_KEY} - set(ai.PAGE_MINTED_KEYS)
        assert unaccounted == set(), unaccounted


def test_the_rows_each_feature_serves_are_the_rulings_rows():
    rows = [row for spec in ai.POSTING_FEATURES.values() for row in spec["rows"]]
    assert sorted(rows) == sorted(["J 78", "J 116", "J 117", "J 118", "J 119", "J 120", "J 126"])
    assert ai.compose_profile_enhance()["rows"] == ("P S2",)


# ---------------------------------------------------------------------------
# 2. The composer
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("feature", sorted(ai.POSTING_FEATURES))
def test_the_composed_address_carries_the_closed_words_and_the_tools_job_id_only(feature):
    composed = ai.compose_posting_generation(feature, job_id=JOB_ID)
    assert composed["built"] is True and composed["feature"] == feature
    parts = urlsplit(composed["url"])
    assert f"{parts.scheme}://{parts.netloc}{parts.path}" == ai.GUIDE_OVERLAY_URL
    query = parse_qsl(parts.query, keep_blank_values=True)
    assert query == [
        ("interop", "guideOverlay"),
        ("query", ai.POSTING_FEATURES[feature]["query"]),
        ("intent", "GuideIntent_JOB_SEEKING_AGENT"),
        ("originalIntent", "GuideIntent_JOB_SEEKING_AGENT"),
        ("pageContextJobPostingUrns", f"urn:li:fsd_jobPosting:{JOB_ID}"),
    ]


@pytest.mark.parametrize("feature", sorted(ai.POSTING_FEATURES))
def test_no_page_minted_key_is_ever_written(feature):
    url = ai.compose_posting_generation(feature, job_id=JOB_ID)["url"]
    keys = {k for k, _v in parse_qsl(urlsplit(url).query, keep_blank_values=True)}
    assert keys.isdisjoint(ai.PAGE_MINTED_KEYS)


def test_an_integer_job_id_composes_the_same_address():
    assert ai.compose_posting_generation("stand_out", job_id=int(JOB_ID)) == (
        ai.compose_posting_generation("stand_out", job_id=JOB_ID))


@pytest.mark.parametrize("job_id", [
    "", " ", "12a", "12 34", "-1", "1.0", "１２３", "1" * 21, None, True, 3.5, ["1"],
    "1234567&query=x", "urn:li:fsd_jobPosting:1",
])
def test_a_job_id_that_is_not_digits_is_refused_without_being_quoted(job_id):
    composed = ai.compose_posting_generation("match_details", job_id=job_id)
    assert composed == {
        "built": False, "argument": "job_id", "refused": "job_id_not_digits",
        "why": composed["why"],
    }
    if isinstance(job_id, str) and job_id.strip():
        assert job_id not in repr(composed)


@pytest.mark.parametrize("feature", ["", "Show match details", "match", "cover-letter", None, 1])
def test_a_feature_off_the_closed_table_is_refused(feature):
    composed = ai.compose_posting_generation(feature, job_id=JOB_ID)
    assert composed["built"] is False and composed["refused"] == "unknown_feature"
    assert composed["argument"] == "feature"


def test_the_enhance_overlay_is_his_own_in_the_in_me_form():
    composed = ai.compose_profile_enhance()
    assert composed["url"] == "https://www.linkedin.com/in/me/overlay/enhance/"
    assert composed["built"] is True


# ---------------------------------------------------------------------------
# 3. No read door and no press reaches either overlay
# ---------------------------------------------------------------------------


def _every_address() -> list[str]:
    return [ai.compose_posting_generation(f, job_id=JOB_ID)["url"] for f in sorted(ai.POSTING_FEATURES)] + [
        ai.compose_profile_enhance()["url"]]


@pytest.mark.parametrize("url", _every_address())
def test_the_read_door_admits_no_generation_address(url):
    """NO READ ADMISSION OF EITHER OVERLAY (the ruling): each address is a
    write's, and the read allowlist refuses it."""
    assert readonly.is_read_url(url) is False


@pytest.mark.parametrize("url", _every_address())
def test_the_press_gate_refuses_every_sanctioned_shape_on_a_generation_address(url):
    for shape in press.SANCTIONED_SHAPES:
        verdict = press.evaluate(url=url, shape=shape)
        assert verdict.get("refused") == "address_not_admitted", (url, shape, verdict)


def test_control_the_read_door_check_can_fail(monkeypatch):
    """SHOWN FAILING: a planted allowlist line for the overlay makes the read
    door admit a composed address, which the test above would then catch."""
    url = ai.compose_posting_generation("match_details", job_id=JOB_ID)["url"]
    planted = re.compile(r"^https://www\.linkedin\.com/preload/guideOverlay/\?.*$")
    monkeypatch.setattr(readonly, "_ALLOWED_URL_PATTERNS", readonly._ALLOWED_URL_PATTERNS + (planted,))
    assert readonly.is_read_url(url) is True


# ---------------------------------------------------------------------------
# 4. It touches no page, and nothing wires it yet
# ---------------------------------------------------------------------------


def test_the_module_imports_no_browser_and_takes_no_page():
    tree = ast.parse(MODULE.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imported.add(node.module or "")
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
    assert imported.isdisjoint({"browser", "dom", "playwright", "linkedin_server.browser", "press"}), imported
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            assert "page" not in [a.arg for a in node.args.args + node.args.kwonlyargs], node.name
            assert not isinstance(node, ast.AsyncFunctionDef), node.name


def _importers_of(module: str) -> set[str]:
    """The package modules whose code imports ``linkedin_server.<module>``, by AST."""
    found = set()
    for path in sorted((REPO / "linkedin_server").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "linkedin_server":
                if any(alias.name == module for alias in node.names):
                    found.add(path.stem)
            elif isinstance(node, ast.ImportFrom) and node.module == f"linkedin_server.{module}":
                found.add(path.stem)
            elif isinstance(node, ast.Import) and any(a.name == f"linkedin_server.{module}" for a in node.names):
                found.add(path.stem)
    return found


def test_only_the_write_half_imports_the_address_half():
    """THE WRITE HALF LANDED (lane build31, 2026-11-29): the one module that
    imports the composer is ``ai_generation_write``, whose gates stand between
    a composed address and the write door. Until 2026-11-29 nothing imported
    it, and this test said so."""
    assert _importers_of("ai_generation") == {"ai_generation_write"}
    assert _importers_of("ai_generation_change") == {"ai_generation_write"}
