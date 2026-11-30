"""THE CAP OUTLIVES A RESTART: one fire per feature and two per sitting, counted on a persistent ledger, not in process memory (lane build31b, 2026-11-29: review31's F2).

review31 (VERIFIED-BY-INSTRUMENT, its ``Q5.cap-process``): the cap counted
``ai_generation_write._LEDGER``, a module list, so a restarted process -- or a
second one -- under the same GO fired the same feature again. The team lead's
brief for lane build31b: "1 per feature, 2 per session" is derived from the
PERSISTENT ledger; a second fire of a feature, or a third in the session, is
refused after a process restart under the same GO; "session" is defined.

THE SESSION IS THE SITTING, which the GO names in its own ``sitting:<id>``
entry (review31's G1, section 4 below). Its ledger is one file under the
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

async def _fire(navigator, page, grant, **kwargs):
    """``w.fire`` as ``writes.perform`` calls it: on the view it is acting on (lane deletes33,
    W-BIS's W1e). The seam registers ``grant`` for the call, as perform registers its view."""
    with writes._acting(grant):
        return await w.fire(navigator, page, grant, **kwargs)


REPO = Path(__file__).resolve().parent.parent
JOB = "4" + "0" * 4 + "12345"
#: The variable the sitting lived in beside the GO until G1. Cleared for every test.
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
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:{sitting},{go}")


#: A FRESH PROCESS asking the family's gates: what a restarted server would answer.
_CHILD = (
    "import json, sys\n"
    "sys.path.insert(0, '.')\n"
    "from linkedin_server import ai_generation_write as w\n"
    "refused = w.gate_refusal(sys.argv[1], sys.argv[2])\n"
    "print(json.dumps(None if refused is None else refused['error']))\n"
)


@pytest.fixture(autouse=True)
def _the_ledger_under_a_test_home(tmp_path, monkeypatch):
    """Since G2 the ledger's root is the USER's (``~/.linkedin-mcp/ai-generation``),
    so a fresh process finds this process's ledger through its home directory:
    every test here keeps its ledger under a home of its own, which each child
    is given as its ``HOME`` and ``USERPROFILE``."""
    from linkedin_server import ai_generation_ledger as ledger

    monkeypatch.setattr(ledger, "LEDGER_DIR", tmp_path / "home" / ".linkedin-mcp" / "ai-generation")


def _after_a_restart(tmp_path: Path, action: str, target: str, **changes: str):
    """The gate's verdict in a NEW process: this process's environment, the same
    user (the test's home), a state directory of its own, and ``changes`` applied
    (a new GO, another sitting)."""
    home = tmp_path / "home"
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
               LINKEDIN_STATE_DIR=str(tmp_path / "state"), **changes)
    proc = subprocess.run([sys.executable, "-c", _CHILD, action, target], cwd=str(REPO), env=env,
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr[-2000:]
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _ledger_file(tmp_path: Path, sitting: str = SITTING) -> Path:
    from linkedin_server import ai_generation_ledger as ledger

    return Path(ledger.LEDGER_DIR) / f"sitting-{sitting}.jsonl"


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
    verdict = _after_a_restart(tmp_path, ENHANCE, "self",
                               **{w.GO_VARIABLE: f"sitting:{SITTING},enhance_profile:self"})
    assert verdict == "cap_spent"


def test_another_sitting_starts_its_own_cap(tmp_path, monkeypatch):
    """The other half: a cap that never reset would be a cap on the account's
    lifetime, which nobody ruled."""
    _on(monkeypatch, f"match_details:{JOB}")
    w._reserve("match_details", JOB)
    assert _after_a_restart(tmp_path, MATCH, JOB,
                            **{w.GO_VARIABLE: f"sitting:s-another,match_details:{JOB}"}) is None


def test_a_cap_spent_before_a_restart_stays_spent_in_the_same_process_too(monkeypatch):
    _on(monkeypatch, f"match_details:{JOB}")
    w._reserve("match_details", JOB)
    assert w.gate_refusal(MATCH, JOB)["error"] == "cap_spent"


# ---------------------------------------------------------------------------
# 2. No sitting, no fire
# ---------------------------------------------------------------------------


def test_no_sitting_refuses_the_whole_go(monkeypatch):
    _on(monkeypatch, f"match_details:{JOB}")
    monkeypatch.setenv(w.GO_VARIABLE, f"match_details:{JOB}")
    refused = w.gate_refusal(MATCH, JOB)
    assert refused is not None and refused["error"] == "no_sitting"
    assert JOB not in refused["message"]


@pytest.mark.parametrize("sitting", [
    "../s15", "s15/..", "S15", "s 15", "s15.", "s.15", "-s15", "s15-", "a" * 41,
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
    monkeypatch.setenv(w.GO_VARIABLE, f"match_details:{JOB}")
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
                             observation=SimpleNamespace(facts={"quota": quota}), sitting=SITTING)


async def test_a_fire_leaves_one_line_on_disk_with_its_outcome(tmp_path, monkeypatch):
    _on(monkeypatch, f"cover_letter:{JOB}")
    url = w.address_template(COVER).format(target=JOB)
    navigator = _Navigator()
    receipt = await _fire(navigator, object(), _grant(COVER, JOB), spec=writes.spec_for_action(COVER), url=url)
    assert navigator.calls == [url] and receipt["reason"] == "landed_elsewhere"
    on_disk = [json.loads(raw) for raw in _ledger_file(tmp_path).read_text(encoding="utf-8").splitlines()]
    assert len(on_disk) == 1
    assert set(on_disk[0]) == {"n", "feature", "target_sha256_16", "at", "loads", "outcome"}
    assert on_disk[0]["outcome"] == "landed_elsewhere" and on_disk[0]["loads"] == 1
    assert JOB not in _ledger_file(tmp_path).read_text(encoding="utf-8")
    assert sorted(p.name for p in _ledger_file(tmp_path).parent.iterdir()) == [f"sitting-{SITTING}.jsonl"], \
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
    lock = _ledger_file(tmp_path).with_name(f"sitting-{SITTING}.jsonl.lock")
    lock.write_text("", encoding="utf-8")
    with pytest.raises(WriteAttemptError):
        w._reserve("match_details", JOB)
    assert not _ledger_file(tmp_path).exists()


def test_no_test_writes_the_real_ledger():
    """tests/conftest.py points the ledger at each test's own temporary
    directory, as it does the session store: by construction, not by care."""
    from linkedin_server import ai_generation_ledger as ledger

    assert ledger.LEDGER_DIR is not None
    assert Path(ledger.LEDGER_DIR).resolve() != ledger.default_ledger_dir().resolve()


def test_discarding_refuses_the_real_ledger(monkeypatch):
    from linkedin_server import ai_generation_ledger as ledger

    for real in (ledger.default_ledger_dir(), None):
        with monkeypatch.context() as patched:
            patched.setattr(ledger, "LEDGER_DIR", real)
            with pytest.raises(ledger.LedgerRefusal):
                ledger.discard_all()


# ---------------------------------------------------------------------------
# 4. The sitting is the GO's own, and the grant's (review31's G1)
# ---------------------------------------------------------------------------
#
# G1, VERIFIED by review31 (its restart step 9 and ``F1.sitting-bind``): the
# sitting was a variable BESIDE the GO, so the same GO under a new sitting
# value got a fresh cap, and a grant minted under one sitting fired under
# another. The GO now names its sitting -- one ``sitting:<id>`` entry, the GO
# record's own -- the grant carries the sitting it was minted under, and a fire
# under any other sitting is refused before anything loads.

#: The variable the sitting used to live in, beside the GO. It binds nothing now.
OLD_SITTING_VARIABLE = "LINKEDIN_AI_GENERATION_SITTING"


def _flags(monkeypatch) -> None:
    monkeypatch.setenv(writes.WRITES_FLAG, "1")
    monkeypatch.setenv(w.FEATURE_FLAG, "1")


def _minted(action: str, target: str):
    """A grant through the real ``mint`` and ``consume``, entered as ``perform`` enters it."""
    spec = writes.spec_for_action(action)
    observation = writes._record(spec, target=target, facts={}, facts_url="x", state=w.FEATURE_DRAWN,
                                 state_why="x", state_url="x", same_page_as_action=False)
    grant = writes.mint(action, target, receipt=observation.receipt)
    redeemed = writes.consume(grant.token, action=action, target=target)
    redeemed.performed = True
    return redeemed


def test_a_go_that_names_no_sitting_is_refused_whatever_a_variable_beside_it_says(monkeypatch):
    _flags(monkeypatch)
    monkeypatch.setenv(w.GO_VARIABLE, f"match_details:{JOB}")
    monkeypatch.setenv(OLD_SITTING_VARIABLE, "s-one")
    refused = w.gate_refusal(MATCH, JOB)
    assert refused is not None and refused["error"] == "no_sitting"


def test_the_go_names_its_sitting_and_its_cap_counts_there(monkeypatch):
    _flags(monkeypatch)
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:s-one,match_details:{JOB}")
    assert w.gate_refusal(MATCH, JOB) is None
    w._reserve("match_details", JOB)
    assert len(w.ledger_lines()) == 1


def test_a_sitting_value_beside_the_go_resets_nothing(monkeypatch):
    _flags(monkeypatch)
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:s-one,match_details:{JOB}")
    w._reserve("match_details", JOB)
    monkeypatch.setenv(OLD_SITTING_VARIABLE, "s-two")
    assert w.gate_refusal(MATCH, JOB)["error"] == "cap_spent"


def test_a_go_naming_two_sittings_is_refused_whole(monkeypatch):
    _flags(monkeypatch)
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:s-one,sitting:s-two,match_details:{JOB}")
    refused = w.gate_refusal(MATCH, JOB)
    assert refused is not None and refused["error"] == "no_sitting"


async def test_a_grant_minted_under_one_sitting_is_refused_under_another(monkeypatch):
    _flags(monkeypatch)
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:s-one,match_details:{JOB}")
    grant = _minted(MATCH, JOB)
    assert grant.sitting == "s-one", "the grant carries the sitting it was minted under"
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:s-two,match_details:{JOB}")
    navigator = _Navigator()
    with pytest.raises(WriteAttemptError):
        await _fire(navigator, object(), grant, spec=writes.spec_for_action(MATCH),
                     url=w.address_template(MATCH).format(target=JOB))
    assert navigator.calls == [] and w.ledger_lines() == [], "nothing loaded, no place spent in s-two"
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:s-one,match_details:{JOB}")
    assert w.ledger_lines() == [], "and none in s-one"


async def test_a_grant_minted_under_one_sitting_value_loads_nothing_under_another(monkeypatch):
    """The case as review31 measured it, through a variable beside the GO: the
    grant from sitting s-alpha's preview, fired after the value read s-beta."""
    _flags(monkeypatch)
    monkeypatch.setenv(w.GO_VARIABLE, f"match_details:{JOB}")
    monkeypatch.setenv(OLD_SITTING_VARIABLE, "s-alpha")
    navigator = _Navigator()
    with pytest.raises(WriteAttemptError):
        grant = _minted(MATCH, JOB)
        monkeypatch.setenv(OLD_SITTING_VARIABLE, "s-beta")
        await _fire(navigator, object(), grant, spec=writes.spec_for_action(MATCH),
                     url=w.address_template(MATCH).format(target=JOB))
    assert navigator.calls == []


async def test_a_grant_fires_in_the_sitting_it_was_minted_in(monkeypatch):
    """THE OTHER HALF: the binding refuses another sitting, not its own."""
    _flags(monkeypatch)
    monkeypatch.setenv(w.GO_VARIABLE, f"sitting:s-one,match_details:{JOB}")
    grant = _minted(MATCH, JOB)
    navigator = _Navigator()
    url = w.address_template(MATCH).format(target=JOB)
    receipt = await _fire(navigator, object(), grant, spec=writes.spec_for_action(MATCH), url=url)
    assert navigator.calls == [url] and receipt["pages_loaded"] == 1
    assert len(w.ledger_lines()) == 1


# ---------------------------------------------------------------------------
# 5. One cap per sitting, whatever the state directory (review31's G2)
# ---------------------------------------------------------------------------
#
# G2, VERIFIED by review31 (its ``statedir_probe.py``): the ledger lived under
# the server's state directory, so one GO and one sitting under two
# ``LINKEDIN_STATE_DIR`` values fired TWICE -- and the default state directory
# is the importing checkout's own ``_state/``, so a server started from the
# main checkout and a runner importing from a worktree would each hold a cap.
# The ledger's root is now the USER's, one for every checkout and every state
# directory of this account on this machine.


def _another_server(action: str, target: str, *, home: Path, state_dir: Path, **changes: str):
    """The gate's verdict in another server process: the same user (``home``),
    ANOTHER state directory, and ``changes`` applied."""
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LINKEDIN_STATE_DIR=str(state_dir),
               **changes)
    proc = subprocess.run([sys.executable, "-c", _CHILD, action, target], cwd=str(REPO), env=env,
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr[-2000:]
    return json.loads(proc.stdout.strip().splitlines()[-1])


def test_two_state_directories_hold_one_cap_for_a_sitting(tmp_path, monkeypatch):
    from linkedin_server import ai_generation_ledger as ledger

    home = tmp_path / "home"
    monkeypatch.setattr(ledger, "LEDGER_DIR", home / ".linkedin-mcp" / "ai-generation")
    _on(monkeypatch, f"match_details:{JOB}")
    w._reserve("match_details", JOB)
    assert _another_server(MATCH, JOB, home=home, state_dir=tmp_path / "another-state") == "cap_spent"
    assert _another_server(MATCH, JOB, home=home, state_dir=tmp_path / "a-third-state") == "cap_spent"


def test_the_ledger_root_is_the_users_and_not_the_state_directorys():
    from linkedin_server import ai_generation_ledger as ledger
    from linkedin_server import config

    root = ledger.default_ledger_dir()
    assert root == Path.home() / ".linkedin-mcp" / "ai-generation"
    assert root != config.STATE_DIR and config.STATE_DIR not in root.parents


def test_a_device_named_sitting_is_a_plain_file_name():
    """review31's NOTE: a sitting named ``nul`` wrote a real ``nul.jsonl``; on
    other Windows builds such a name is a device. Every ledger file is named
    ``sitting-<id>``, which no device name is."""
    from linkedin_server import ai_generation_ledger as ledger

    for device in ("nul", "con", "aux", "prn", "com1", "lpt1"):
        assert ledger.ledger_file(device).name == f"sitting-{device}.jsonl"
