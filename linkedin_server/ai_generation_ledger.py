"""THE PERSISTENT LEDGER of LinkedIn's AI generations: one JSON line per fire, one file per sitting, so the cap outlives a process restart.

## WHY A FILE (lane build31b, 2026-11-29: review31's F2)

``ai_generation_write``'s cap -- one fire per feature and two per session --
counted a list in process memory until lane build31b, and review31 measured
what that meant: a restarted server, or a second one, under the same GO fired
the same feature again. The cap now counts THIS ledger, read from disk at every
check, so a place spent before a restart is spent after it.

## WHAT "SESSION" MEANS: THE SITTING

The cap's session is the SITTING the GO was issued for, which the GO names in
its own ``sitting:<id>`` entry (``ai_generation_write.go_sitting``; review31's
G1 bound it to the GO) -- for example ``s15``. Each sitting has ONE file,
``sitting-<id>.jsonl``. A restart under the same sitting reads the same file;
a new sitting starts its own. The sitting's closed shape
(``ai_generation_write.parse_sitting``) is checked before any call here, and
the ``sitting-`` prefix keeps every file name a plain name -- no device name
(``nul``, ``con``) can be one (review31's NOTE).

## WHERE: THE USER'S, NOT THE STATE DIRECTORY'S (review31's G2)

The files live under :func:`default_ledger_dir`, ``~/.linkedin-mcp/ai-generation/``
in the home directory of the user the server runs as. Until G2 they lived
under the server's state directory (``config.STATE_DIR``), and review31
measured what that meant: one GO and one sitting under two
``LINKEDIN_STATE_DIR`` values fired TWICE, and since the default state
directory is the importing checkout's own ``_state/``, a server started from
the main checkout and a runner importing from a worktree would each have
held a cap. Now ONE SITTING HAS ONE LEDGER for every checkout, worktree and
state directory of this user on this machine. It is the one piece of this
server's state kept outside ``_state/``, and that is why. What it cannot
join, said: another user account, or another machine -- each holds its own;
the fires happen on his machine, as his user. No variable of this server's own
moves it -- but the home does: ``Path.home()`` reads ``USERPROFILE`` on Windows
and ``HOME`` elsewhere, so a process given another home keeps another cap (this
docstring first said "no variable moves it", and review31's third pass measured
otherwise). The runner that fires never overrides the home; the restart tests
move it on purpose, to give each child the test's own.

## WHAT A LINE HOLDS, AND WHAT IT NEVER DOES

Exactly the line ``ai_generation_write`` reserves: ``n``, ``feature``,
``target_sha256_16``, ``at``, ``loads`` and ``outcome`` -- a closed word, a
digest, a time and two integers. No job id, no text, no page string: the
generated text is in no line, as before. These files are the family's ONE
write to disk, and this module is the only code that writes them.

## HOW A RESERVE STAYS ONE

Read, check and append run under a lock file created exclusively beside the
ledger (``<sitting>.jsonl.lock``), so two processes cannot both take the last
place. A lock already present REFUSES -- another fire holds it, or a crash
left it -- and nothing fires until it is gone. An unreadable ledger refuses the
same way. FAIL CLOSED, both: a cap that cannot be counted is spent. No message
here names a path, a target or a text.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Callable, Optional

from linkedin_server import config

#: The per-user root, under the home directory (review31's G2).
LEDGER_HOME_PARTS: tuple[str, ...] = (".linkedin-mcp", "ai-generation")

#: ``None`` in the server: the root is :func:`default_ledger_dir`. Read at call
#: time, and every test points it at the test's own temporary directory
#: (``tests/conftest.py``), so no test writes the real ledger.
LEDGER_DIR: Optional[Path] = None


def default_ledger_dir() -> Path:
    """The ledgers' root for the user this process runs as:
    ``~/.linkedin-mcp/ai-generation/``, whatever the state directory."""
    return Path.home().joinpath(*LEDGER_HOME_PARTS)


def _root() -> Path:
    if LEDGER_DIR is not None:
        return Path(LEDGER_DIR)
    try:
        return default_ledger_dir()
    except (RuntimeError, KeyError, OSError):
        raise LedgerRefusal(
            "no home directory to keep the AI-generation ledger in, so the cap cannot be "
            "counted and nothing fires"
        ) from None

#: The keys a ledger line holds, in order: what this module writes, and all of it.
LINE_KEYS: tuple[str, ...] = ("n", "feature", "target_sha256_16", "at", "loads", "outcome")


class LedgerRefusal(Exception):
    """The ledger refused: the cap is spent, the ledger is held, or it cannot be read."""


def ledger_file(sitting: str) -> Path:
    """The sitting's ledger, ``sitting-<id>.jsonl`` under the per-user root.
    ``sitting`` must already be of its closed shape."""
    return _root() / f"sitting-{sitting}.jsonl"


def _lock_file(sitting: str) -> Path:
    return _root() / f"sitting-{sitting}.jsonl.lock"


def _as_line(row: dict[str, Any]) -> dict[str, Any]:
    return {key: row.get(key) for key in LINE_KEYS}


def read(sitting: str) -> list[dict[str, Any]]:
    """The sitting's lines, in order; ``[]`` for a sitting with no file yet.
    RAISES :class:`LedgerRefusal` on a ledger it cannot read or a line that is
    not a ledger line: a cap counted over half a ledger would undercount."""
    try:
        text = ledger_file(sitting).read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    except OSError as exc:
        raise LedgerRefusal(
            f"the persistent ledger cannot be read ({type(exc).__name__}), so the cap cannot "
            "be counted and nothing fires"
        ) from None
    lines: list[dict[str, Any]] = []
    for raw in text.splitlines():
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except ValueError:
            row = None
        if not isinstance(row, dict) or not isinstance(row.get("feature"), str):
            raise LedgerRefusal(
                "the persistent ledger holds a line that is not a ledger line, so the cap "
                "cannot be counted and nothing fires"
            )
        lines.append(row)
    return lines


def _take_lock(sitting: str) -> None:
    try:
        _root().mkdir(parents=True, exist_ok=True)
        handle = os.open(str(_lock_file(sitting)), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise LedgerRefusal(
            "the persistent ledger is held by another fire, or a lock was left behind by "
            "one that stopped; nothing fires until it is gone"
        ) from None
    except OSError as exc:
        raise LedgerRefusal(
            f"the persistent ledger cannot be locked ({type(exc).__name__}), so nothing fires"
        ) from None
    os.close(handle)


def _release_lock(sitting: str) -> None:
    try:
        os.remove(str(_lock_file(sitting)))
    except OSError:
        # A lock that stays behind refuses the next fire: closed, not open.
        config.logger.warning("the AI-generation ledger's lock could not be removed")


def reserve(sitting: str, line: dict[str, Any], *,
            refusal: Callable[[list[dict[str, Any]]], Optional[str]]) -> dict[str, Any]:
    """Append ``line`` as the sitting's next line, numbered, unless ``refusal``
    -- asked of the lines already there, UNDER THE LOCK -- says why not.
    Returns the line as written. RAISES :class:`LedgerRefusal`, with nothing
    written, when the cap refuses, the ledger is held, or it cannot be read."""
    _take_lock(sitting)
    try:
        lines = read(sitting)
        why = refusal(lines)
        if why is not None:
            raise LedgerRefusal(why)
        written = _as_line(dict(line, n=len(lines) + 1))
        with open(ledger_file(sitting), "a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(written) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        return written
    finally:
        _release_lock(sitting)


def finish(sitting: str, line: dict[str, Any]) -> bool:
    """Rewrite the sitting's line numbered ``line["n"]`` with ``line``'s final
    fields -- the outcome and the loads a fire knows only after its act. NEVER
    RAISES, because it runs after a load: an outcome that cannot be written
    leaves the reserved line, which has already spent its place. True when
    written."""
    try:
        _take_lock(sitting)
    except LedgerRefusal:
        config.logger.warning("the AI-generation ledger was held; a fire's outcome was not written")
        return False
    try:
        rows = [_as_line(line) if row.get("n") == line.get("n") else row for row in read(sitting)]
        temporary = ledger_file(sitting).with_name(f"sitting-{sitting}.jsonl.tmp")
        with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("".join(json.dumps(row) + "\n" for row in rows))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, ledger_file(sitting))
        return True
    except Exception as exc:  # noqa: BLE001 - after a load nothing raises; the type is logged
        config.logger.warning("a fire's outcome was not written to the AI-generation ledger: %s",
                              type(exc).__name__)
        return False
    finally:
        _release_lock(sitting)


def discard_all() -> None:
    """Delete every sitting's ledger -- FOR A TEST'S ISOLATION, and only in a
    directory a test named: RAISES on the per-user root, which no code
    deletes. Nothing in the package calls it."""
    if LEDGER_DIR is None:
        raise LedgerRefusal("the per-user AI-generation ledger is never discarded by code")
    try:
        real = default_ledger_dir().resolve()
    except (RuntimeError, KeyError, OSError):
        real = None
    if Path(LEDGER_DIR).resolve() == real:
        raise LedgerRefusal("the per-user AI-generation ledger is never discarded by code")
    if not Path(LEDGER_DIR).is_dir():
        return
    for path in Path(LEDGER_DIR).iterdir():
        if path.name.startswith("sitting-") and path.name.endswith((".jsonl", ".jsonl.lock", ".jsonl.tmp")):
            path.unlink()
