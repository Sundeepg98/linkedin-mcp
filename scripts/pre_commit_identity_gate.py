"""Refuse a commit that would put a KNOWN-REAL identity value into history.

WHY THIS EXISTS, with two receipts from one afternoon.

The exact-value sweep (``scripts/sweep_tracked_for_identity.py``) is correct and
was being run -- but a sweep is a READING WITH A TIMESTAMP, and in a tree with a
dozen concurrent writers that timestamp expires in minutes. Both receipts have
the same shape: a PASS, then a FAIL two to ten minutes later, with files
committed in the window.

    ~16:47  PASS: 0 hits across 291 files
    ~16:57  FAIL: 3 hits.  Three probe scripts entered the index between.

    ~18:57  PASS: 0 hits across 314 files
    ~18:59  FAIL: 1 hit.   Eighteen files entered the index between.

Each was caught by a person or an agent choosing to re-run the sweep at the
right moment. **That is a discipline, and a discipline does not survive a
session nobody is supervising.** This hook is the same rule as a MECHANISM: it
runs at the one instant that actually matters, which is the moment a blob is
about to be written.

WHAT IT CHECKS, and what it deliberately does not.

It checks the STAGED CONTENT of the files this commit would write, against the
exact-value wordlist. It is fast because it reads the index rather than the
tree, and precise because a value from that list is a LITERAL EQUALITY rather
than an inference.

THE DIGEST HALF (lane identity-i8, 2026-11-30). It also refuses a staged hex
run, in the content or in a staged PATH NAME, that is a digest prefix of a key
value: ``scripts/identity_digests.py``, built through the sweep's own
``load_digest_index``. The receipt is M2: an unkeyed ``sha256(name)[:12]``
shares no letter with the name, so the exact half passed it, and it reached a
public ``ci/`` ref. Same report (file, line, class, span masked), same
fail-open cases. It cannot see the commit MESSAGE, which does not exist yet
when this runs; the pre-push gate scans the messages a push would publish.

**It does NOT run the shape-based guard.** ``tests/test_no_committed_identity``
covers that, it is slower, and it produces judgement calls -- a hook that asks a
committer to adjudicate a shape at commit time will be bypassed within the hour.
**A hook that is bypassed is worse than no hook**, because its presence implies
a check nobody is running.

THE ONE THING IT MUST NEVER DO: print the matched value. A hook's output goes to
a terminal, a transcript and often a CI log. It reports the FILE, the LINE and
the CLASS, and it masks the span exactly as the sweep does. The whole point is to
keep the value out of places like this one.

FAIL-OPEN, DELIBERATELY, IN EXACTLY TWO CASES.

If the wordlist is missing (it is gitignored, so a fresh clone has no copy) or
the sweep module cannot be imported, this hook ALLOWS the commit and says so on
stderr. It is a second line of defence, not the boundary: refusing every commit
in a checkout that legitimately lacks the key would train everybody to pass
``--no-verify``, and that habit would then be in place on the day it mattered.
Any other error still refuses.

INSTALL (local, not tracked, per-checkout):

    printf '#!/bin/sh\\nexec ./venv/Scripts/python.exe scripts/pre_commit_identity_gate.py\\n' \\
        > .git/hooks/pre-commit
    chmod +x .git/hooks/pre-commit

BYPASS, when you genuinely need it: ``git commit --no-verify``. Documented rather
than hidden -- an undocumented bypass gets discovered at the worst moment.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SWEEP = REPO / "scripts" / "sweep_tracked_for_identity.py"
#: A value shorter than this matches ordinary prose. The sweep uses the same
#: floor and for the same reason.
MIN_LENGTH = 5


_SWEEP_MODULE = None


def _sweep():
    """The shipped sweep, loaded once: its wordlist, ``decode_text``, ``redact``."""
    global _SWEEP_MODULE
    if _SWEEP_MODULE is None and SWEEP.exists():
        spec = importlib.util.spec_from_file_location("_sweep", SWEEP)
        if spec is None or spec.loader is None:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _SWEEP_MODULE = module
    return _SWEEP_MODULE


def _load_wordlist():
    """Return {class: {spelling}}, or None when the key is legitimately absent."""
    module = _sweep()
    return None if module is None else module.load_wordlist()


def _staged_paths() -> list[str]:
    """Paths this commit would write. Deletions are not content and are skipped."""
    proc = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        cwd=str(REPO), capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise SystemExit("pre-commit: git diff --cached failed:\n" + proc.stderr)
    return [line for line in proc.stdout.splitlines() if line.strip()]


def _staged_content(path: str) -> str | None:
    """The content AS STAGED, which is what the blob will hold.

    Reading the working tree here would be the exact mistake this repo already
    recorded: a clean tree says nothing about what a commit contains.
    """
    # BYTES, then the sweep's own decoding rule (UTF-8 when valid, else
    # cp1252). Until 2026-10-10 this was ``text=True`` with no encoding -- the
    # locale's, cp1252 on the operator's box -- so the 9 needles with
    # non-ASCII letters could never match a UTF-8 file at commit time.
    proc = subprocess.run(
        ["git", "show", ":" + path], cwd=str(REPO), capture_output=True,
    )
    if proc.returncode != 0:
        return None
    return _sweep().decode_text(proc.stdout)


def _mask(line: str) -> str:
    """The line's SHAPE, never its content -- the sweep's own ``redact``."""
    return _sweep().redact(line)


def _load_digest_index():
    """THE DIGEST HALF (lane identity-i8, 2026-11-30): the sweep's own
    ``load_digest_index``, so this gate builds no index of its own. Raises
    SystemExit exactly as ``load_wordlist`` does when the key is absent."""
    module = _sweep()
    builder = getattr(module, "load_digest_index", None) if module is not None else None
    if builder is None:
        raise ImportError("the sweep carries no load_digest_index")
    return builder()


def _digest_spans(index, text: str) -> list[tuple[int, int]]:
    return [(start, end) for start, end, _klass in index.spans(text)]


def _shown_path(index, path: str) -> str:
    """A path as it may be printed: its shape, digest spans as ``#``, when
    the path NAME carries a digest prefix; otherwise the path itself."""
    if index is None:
        return path
    spans = _digest_spans(index, path)
    return _sweep().digest_shape(path, spans) if spans else path


def main() -> int:
    try:
        wordlist = _load_wordlist()
    except SystemExit:
        # load_wordlist() exits when the gitignored key is absent.
        wordlist = None
    except Exception as exc:  # noqa: BLE001 - a broken import must not block work
        print(f"pre-commit: identity gate could not load ({type(exc).__name__}); "
              f"ALLOWING. tests/test_no_committed_identity still applies.",
              file=sys.stderr)
        return 0

    if not wordlist:
        print("pre-commit: identity wordlist absent (it is gitignored); ALLOWING. "
              "The shape-based guard still applies.", file=sys.stderr)
        return 0

    # THE DIGEST HALF IS ARMED FROM THE SAME KEY, and the same two fail-open
    # cases apply to it, SAID: a key the exact half could read and this half
    # could not is only reachable when a test supplies the wordlist itself.
    digest_index = None
    try:
        digest_index = _load_digest_index()
        if not digest_index.digests:
            raise ValueError("it built 0 digests")
    except SystemExit:
        digest_index = None
        why = "the key is absent"
    except Exception as exc:  # noqa: BLE001 - same rule as the exact half's import
        digest_index = None
        why = f"it could not load ({type(exc).__name__}: {exc})"
    if digest_index is None:
        print(f"pre-commit: the identity gate's DIGEST half did not run: {why}; "
              "ALLOWING that half. The exact-value half below still runs.",
              file=sys.stderr)

    hits: list[tuple[str, int, str, str]] = []
    digest_hits: list[tuple[str, int, str, str]] = []
    examined = 0
    for path in _staged_paths():
        shown = _shown_path(digest_index, path)
        if shown != path:
            # A NEW PATH NAME is published by the commit as surely as content.
            klass = digest_index.spans(path)[0][2]
            digest_hits.append((shown, 0, klass, "(the path name itself)"))
        content = _staged_content(path)
        if content is None:
            continue
        examined += 1
        folded_lines = content.splitlines()
        for number, line in enumerate(folded_lines, start=1):
            low = line.casefold()
            for klass, spellings in wordlist.items():
                for value in spellings:
                    if len(value) >= MIN_LENGTH and value.casefold() in low:
                        hits.append((shown, number, klass, _mask(line)))
                        break
                else:
                    continue
                break
        if digest_index is not None:
            reported: set[int] = set()
            for hit in digest_index.scan(content):
                if hit.line in reported:
                    continue
                reported.add(hit.line)
                line = folded_lines[hit.line - 1]
                digest_hits.append((shown, hit.line, hit.klass, _sweep().digest_shape(
                    line, _digest_spans(digest_index, line))))

    if digest_hits:
        print("", file=sys.stderr)
        print("COMMIT REFUSED: staged content carries a DIGEST PREFIX of a KNOWN-REAL "
              "identity value.", file=sys.stderr)
        print("", file=sys.stderr)
        for path, number, klass, shape in digest_hits:
            print(f"  {path}:{number}  [{klass}]  {shape}", file=sys.stderr)
        print("", file=sys.stderr)
        print(f"Each '#' run above is {digest_index.min_run} or more hex digits that begin "
              "the sha256, sha1 or md5 of", file=sys.stderr)
        print("a value in the identity key (scripts/identity_digests.py). A digest of a "
              "name names the", file=sys.stderr)
        print("person: a list of candidate names reverses a 12-hex prefix in seconds "
              "(review17c, M2).", file=sys.stderr)
        print("Replace the run with words ('its digest is not recorded'), never with "
              "another digest.", file=sys.stderr)
        print("Neither the digest nor the value is printed; do not compute either to "
              "find it.", file=sys.stderr)
        print("", file=sys.stderr)
        if not hits:
            print("Deliberate bypass: git commit --no-verify (the pre-push gate still "
                  "scans what a push would publish)", file=sys.stderr)
            return 1

    if not hits and not digest_hits:
        # SAY WHAT WAS EXAMINED. A silent ``return 0`` reads identically
        # whether this gate checked every staged file or checked nothing, and
        # the difference is the whole value of it. Measured 2026-09-21: it was
        # run and recorded as passing four times in one session AFTER the
        # commits had already been made, so the index was empty every time and
        # it examined zero bytes. Four clean receipts for four unexamined
        # commits. An empty index is not a clean one.
        spellings = sum(len(values) for values in wordlist.values())
        if examined == 0:
            print("pre-commit: identity gate examined NO staged content. "
                  "THIS IS NOT A PASS -- nothing was checked. Stage the "
                  "change first; run after a commit and there is nothing "
                  "left in the index to read.", file=sys.stderr)
            return 0
        digests = (f" and {digest_index.digests} digests (hex runs of "
                   f"{digest_index.min_run}+)" if digest_index is not None else "")
        print(f"pre-commit: identity gate examined {examined} staged file(s) "
              f"against {spellings} spellings{digests}; 0 hits.", file=sys.stderr)
        return 0

    print("", file=sys.stderr)
    print("COMMIT REFUSED: staged content carries a KNOWN-REAL identity value.",
          file=sys.stderr)
    print("", file=sys.stderr)
    for path, number, klass, shape in hits:
        print(f"  {path}:{number}  [{klass}]  {shape}", file=sys.stderr)
    print("", file=sys.stderr)
    print("This is an EXACT-VALUE match against the de-anonymisation key, so it is",
          file=sys.stderr)
    print("a literal equality rather than an inference: the usual 'a red guard means",
          file=sys.stderr)
    print("UNDECLARED, never REAL' caution does not apply to this class.",
          file=sys.stderr)
    print("", file=sys.stderr)
    print("Fix the CONTENT, not the guard. Prefer a rename or a placeholder over a",
          file=sys.stderr)
    print("declaration -- a declaration permanently widens what the guard tolerates.",
          file=sys.stderr)
    print("The value is deliberately not printed above; run the sweep if you need",
          file=sys.stderr)
    print("to find it, and do not paste it anywhere.", file=sys.stderr)
    print("", file=sys.stderr)
    print("Deliberate bypass: git commit --no-verify", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
