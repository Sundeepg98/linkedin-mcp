"""THE CAP OUTLIVES A RESTART: one fire per feature and two per sitting, counted on a persistent ledger, not in process memory (lane build31b, 2026-11-29: review31's F2).

review31 (VERIFIED-BY-INSTRUMENT, its ``Q5.cap-process``): the cap counted
``ai_generation_write._LEDGER``, a module list, so a restarted process -- or a
second one -- under the same GO fired the same feature again. The team lead's
brief for lane build31b: "1 per feature, 2 per session" is derived from the
PERSISTENT ledger; a second fire of a feature, or a third in the session, is
refused after a process restart under the same GO; "session" is defined.

THE SESSION IS THE SITTING: ``LINKEDIN_AI_GENERATION_SITTING``, set by the
runner beside the GO -- the GO's sitting id. Its ledger is one file under the
server's own gitignored state directory. A RESTART here is a real one: a fresh
Python process, given the same environment and the same state directory, asked
the family's gates. Nothing loads; no page, no browser, no LinkedIn.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from linkedin_server import ai_generation_write as w
from linkedin_server import writes
from linkedin_server.errors import WriteAttemptError

REPO = Path(__file__).resolve().parent.parent
JOB = "4" + "0" * 4 + "12345"
SITTING_VARIABLE = "LINKEDIN_AI_GENERATION_SITTING"
SITTING = "s-restart"

MATCH, COVER, ENHANCE = ("set_match_details_generated", "set_cover_letter_generated",
                         "set_profile_enhancement_generated")


@pytest.fixture(autouse=True)
def _isolated(monkeypatch):
    for name in (w.FEATURE_FLAG, w.GO_VARIABLE, writes.WRITES_FLAG, SITTING_VARIABLE):
        monkeypatch.delenv(name, raising=False)
    w.discard_ledger()
    writes.discard_all()
    yield
    w.discard_ledger()
    writes.discard_all()


def _on(monkeypatch, go: str, sitting: str = SITTING) -> None:
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    monkeypatch.setenv(w.FEATURE_FLAG, "1")
    monkeypatch.setenv(w.GO_VARIABLE, go)
    monkeypatch.setenv(SITTING_VARIABLE, sitting)


#: A FRESH PROCESS asking the family's gates: what a restarted server would answer.
_CHILD = (
    "import json, sys\n"
    "sys.path.insert(0, '.')\n"
    "from linkedin_server import ai_generation_write as w\n"
    "refused = w.gate_refusal(sys.argv[1], sys.argv[2])\n"
    "print(json.dumps(None if refused is None else refused['error']))\n"
)


def _after_a_restart(tmp_path: Path, action: str, target: str, **changes: str):
    """The gate's verdict in a NEW process: this process's environment, the same
    state directory, and ``changes`` applied (a new GO, another sitting)."""
    env = dict(os.environ, LINKEDIN_STATE_DIR=str(tmp_path), **changes)
    proc = subprocess.run([sys.executable, "-c", _CHILD, action, target], cwd=str(REPO), env=env,
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr[-2000:]
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _ledger_file(tmp_path: Path, sitting: str = SITTING) -> Path:
    return tmp_path / "ai-generation" / f"{sitting}.jsonl"


# ---------------------------------------------------------------------------
# 1. The cap, across a real restart
# ---------------------------------------------------------------------------


def test_a_second_fire_of_a_feature_is_refused_after_a_restart(tmp_path, monkeypatch):
    _on(monkeypatch, f"match_details:{JOB},cover_letter:{JOB}")
    w._reserve("match_details", JOB)
    assert _after_a_restart(tmp_path, MATCH, JOB) == "cap_spent"
    assert _after_a_restart(tmp_path, COVER, JOB) is None, "the other feature's place is still free"


def test_a_third_fire_in_the_sitting_is_refused_after_a_restart_even_under_a_new_go(tmp_path, monkeypatch):
    _on(monkeypatch, f"match_details:{JOB},cover_letter:{JOB}")
    w._reserve("match_details", JOB)
    w._reserve("cover_letter", JOB)
    verdict = _after_a_restart(tmp_path, ENHANCE, "self", **{w.GO_VARIABLE: "enhance_profile:self"})
    assert verdict == "cap_spent"


def test_another_sitting_starts_its_own_cap(tmp_path, monkeypatch):
    """The other half: a cap that never reset would be a cap on the account's
    lifetime, which nobody ruled."""
    _on(monkeypatch, f"match_details:{JOB}")
    w._reserve("match_details", JOB)
    assert _after_a_restart(tmp_path, MATCH, JOB, **{SITTING_VARIABLE: "s-another"}) is None


def test_a_cap_spent_before_a_restart_stays_spent_in_the_same_process_too(monkeypatch):
    _on(monkeypatch, f"match_details:{JOB}")
    w._reserve("match_details", JOB)
    assert w.gate_refusal(MATCH, JOB)["error"] == "cap_spent"


# ---------------------------------------------------------------------------
# 2. No sitting, no fire
# ---------------------------------------------------------------------------


def test_no_sitting_refuses_the_whole_go(monkeypatch):
    _on(monkeypatch, f"match_details:{JOB}")
    monkeypatch.delenv(SITTING_VARIABLE)
    refused = w.gate_refusal(MATCH, JOB)
    assert refused is not None and refused["error"] == "no_sitting"
    assert JOB not in refused["message"]


@pytest.mark.parametrize("sitting", [
    "../s15", "s15/..", "S15", "s 15", "s15.", "s.15", "-s15", "s15-", "a" * 41, "s15\n",
    "s\N{FULLWIDTH DIGIT ONE}5", "s15/x", "s15\\x", ".", "",
])
def test_a_sitting_off_its_shape_is_refused(monkeypatch, sitting):
    """Off its shape -- which is also what keeps the ledger's file name a plain
    name under its directory -- the sitting refuses the whole GO."""
    _on(monkeypatch, f"match_details:{JOB}", sitting=sitting)
    refused = w.gate_refusal(MATCH, JOB)
    assert refused is not None and refused["error"] == "no_sitting", sitting


@pytest.mark.parametrize("sitting", ["s15", "14c-quater", "s-15-b", "a" * 40, "7"])
def test_a_sitting_of_its_shape_is_taken(monkeypatch, sitting):
    _on(monkeypatch, f"match_details:{JOB}", sitting=sitting)
    assert w.gate_refusal(MATCH, JOB) is None


def test_the_reserve_itself_refuses_without_a_sitting(monkeypatch):
    _on(monkeypatch, f"match_details:{JOB}")
    monkeypatch.delenv(SITTING_VARIABLE)
    with pytest.raises(WriteAttemptError):
        w._reserve("match_details", JOB)


# ---------------------------------------------------------------------------
# 3. The ledger is the file: written, finished, and failing closed
# ---------------------------------------------------------------------------


class _Navigator:
    """A navigator that loads nothing and lands elsewhere."""

    def __init__(self) -> None:
        self.calls: list[str] = []

    async def goto(self, page, url, **kwargs):  # noqa: ANN001 - fake
        self.calls.append(url)
        return "https://www.linkedin.com/feed/"


def _grant(action: str, target: str):
    quota = {"searched_in": "x", "searched_for": "x", "matched": "nothing", "numbers": [],
             "the_words_are": "x"}
    return writes.WriteGrant(action=action, target=target, token="not-a-real-token",
                             minted_at=time.monotonic(), consumed=True, performed=True,
                             observation=SimpleNamespace(facts={"quota": quota}))


async def test_a_fire_leaves_one_line_on_disk_with_its_outcome(tmp_path, monkeypatch):
    _on(monkeypatch, f"cover_letter:{JOB}")
    url = w.address_template(COVER).format(target=JOB)
    navigator = _Navigator()
    receipt = await w.fire(navigator, object(), _grant(COVER, JOB), spec=writes.spec_for_action(COVER), url=url)
    assert navigator.calls == [url] and receipt["reason"] == "landed_elsewhere"
    on_disk = [json.loads(raw) for raw in _ledger_file(tmp_path).read_text(encoding="utf-8").splitlines()]
    assert len(on_disk) == 1
    assert set(on_disk[0]) == {"n", "feature", "target_sha256_16", "at", "loads", "outcome"}
    assert on_disk[0]["outcome"] == "landed_elsewhere" and on_disk[0]["loads"] == 1
    assert JOB not in _ledger_file(tmp_path).read_text(encoding="utf-8")
    assert sorted(p.name for p in _ledger_file(tmp_path).parent.iterdir()) == [f"{SITTING}.jsonl"], \
        "the ledger left a lock or a temporary file behind"


def test_an_unreadable_ledger_refuses_the_fire(tmp_path, monkeypatch):
    _on(monkeypatch, f"match_details:{JOB}")
    _ledger_file(tmp_path).parent.mkdir(parents=True, exist_ok=True)
    _ledger_file(tmp_path).write_text("not a ledger line\n", encoding="utf-8")
    assert w.gate_refusal(MATCH, JOB)["error"] == "cap_spent"
    with pytest.raises(WriteAttemptError):
        w._reserve("match_details", JOB)


def test_a_held_lock_refuses_the_reserve_and_writes_nothing(tmp_path, monkeypatch):
    """Another fire mid-reserve, or a crash that left the lock: nothing fires
    until it is gone."""
    _on(monkeypatch, f"match_details:{JOB}")
    _ledger_file(tmp_path).parent.mkdir(parents=True, exist_ok=True)
    lock = _ledger_file(tmp_path).with_name(f"{SITTING}.jsonl.lock")
    lock.write_text("", encoding="utf-8")
    with pytest.raises(WriteAttemptError):
        w._reserve("match_details", JOB)
    assert not _ledger_file(tmp_path).exists()


def test_no_test_writes_the_real_ledger():
    """tests/conftest.py points the ledger at each test's own temporary
    directory, as it does the session store: by construction, not by care."""
    from linkedin_server import ai_generation_ledger as ledger

    assert Path(ledger.LEDGER_DIR).resolve() != Path(ledger.DEFAULT_LEDGER_DIR).resolve()


def test_discarding_refuses_the_real_ledger(monkeypatch):
    from linkedin_server import ai_generation_ledger as ledger

    with monkeypatch.context() as patched:
        patched.setattr(ledger, "LEDGER_DIR", ledger.DEFAULT_LEDGER_DIR)
        with pytest.raises(ledger.LedgerRefusal):
            ledger.discard_all()
