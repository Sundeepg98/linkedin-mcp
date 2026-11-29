"""THE PERSISTENT LEDGER of LinkedIn's AI generations: one JSON line per fire, one file per sitting, so the cap outlives a process restart.

## WHY A FILE (lane build31b, 2026-11-29: review31's F2)

``ai_generation_write``'s cap -- one fire per feature and two per session --
counted a list in process memory until lane build31b, and review31 measured
what that meant: a restarted server, or a second one, under the same GO fired
the same feature again. The cap now counts THIS ledger, read from disk at every
check, so a place spent before a restart is spent after it.

## WHAT "SESSION" MEANS: THE SITTING

The cap's session is the SITTING the GO was issued for, named by the runner
beside the GO in ``LINKEDIN_AI_GENERATION_SITTING``
(``ai_generation_write.SITTING_VARIABLE``) -- the GO's sitting id, for example
``s15``. Each sitting has one file, ``<sitting>.jsonl``, in :data:`LEDGER_DIR`:
``ai-generation/`` under the server's own gitignored state directory
(``config.STATE_DIR``, the ``_state/`` beside the browser profile). A restart
under the same sitting reads the same file; a new sitting starts its own. The
sitting's closed shape (``ai_generation_write.parse_sitting``) is checked
before any call here, and it is also what keeps the file name a plain name
under this directory.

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

#: Where the sittings' ledgers live: the server's own gitignored state directory.
DEFAULT_LEDGER_DIR: Path = config.STATE_DIR / "ai-generation"

#: Read at call time. Every test points it at the test's own temporary
#: directory (``tests/conftest.py``), so no test writes the real ledger.
LEDGER_DIR: Path = DEFAULT_LEDGER_DIR

#: The keys a ledger line holds, in order: what this module writes, and all of it.
LINE_KEYS: tuple[str, ...] = ("n", "feature", "target_sha256_16", "at", "loads", "outcome")


class LedgerRefusal(Exception):
    """The ledger refused: the cap is spent, the ledger is held, or it cannot be read."""


def ledger_file(sitting: str) -> Path:
    """The sitting's ledger. ``sitting`` must already be of its closed shape."""
    return Path(LEDGER_DIR) / f"{sitting}.jsonl"


def _lock_file(sitting: str) -> Path:
    return Path(LEDGER_DIR) / f"{sitting}.jsonl.lock"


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
        Path(LEDGER_DIR).mkdir(parents=True, exist_ok=True)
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
        temporary = ledger_file(sitting).with_name(f"{sitting}.jsonl.tmp")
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
    directory a test redirected: RAISES on the server's own, which no code
    deletes. Nothing in the package calls it."""
    if Path(LEDGER_DIR).resolve() == Path(DEFAULT_LEDGER_DIR).resolve():
        raise LedgerRefusal("the server's own AI-generation ledger is never discarded by code")
    if not Path(LEDGER_DIR).is_dir():
        return
    for path in Path(LEDGER_DIR).iterdir():
        if path.name.endswith((".jsonl", ".jsonl.lock", ".jsonl.tmp")):
            path.unlink()
