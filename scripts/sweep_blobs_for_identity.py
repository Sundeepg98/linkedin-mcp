"""Sweep the BLOBS of a commit range for known-real identity values.

WHY THIS EXISTS, and it is a scar rather than a feature request.

``sweep_tracked_for_identity.py`` reads tracked files AS THEY ARE ON DISK. A
clean working tree therefore says NOTHING about what a push would publish: a
value can be removed in a follow-up commit -- which is the correct remedy in a
tree several waves are writing to -- and still sit in every earlier blob.

On 2026-09-05 three separate people needed that reading, could not get it from
the shipped sweep, and each wrote their own. **All three were broken**, and the
first two were caught only because a control fired. The third printed

    sweeping blobs with 0 spellings
      <sha> ... classes hit: NONE   (and five more, all NONE)

**An empty needle set matches nothing, and its NONE is not a result.** Six
all-clear lines under one line that said the instrument was mute.

The repo already had the rule -- *when a repo ships an instrument, IMPORT IT;
do not reimplement it to point at a different corpus* -- and the rule did not
prevent its own violation three times in one day. **A rule that keeps being
broken from the same motive is a MISSING TOOL, not a missing reminder.** The
motive was identical every time: wanting the sweep aimed somewhere its
enumeration does not reach. This file is that somewhere.

WHAT MAKES IT DIFFERENT FROM THE THREE BROKEN ONES

1. It IMPORTS ``load_wordlist`` and ``redact`` from the shipped sweep. It does
   not parse the key, does not filter values, does not build spellings. Every
   one of the three failures was in exactly that re-derivation -- the key's
   prose fields swallowed as values, ``_ignore_values`` not applied, or (the
   third) the already-expanded return value re-parsed as raw json, yielding
   nothing at all.
2. **IT REFUSES TO REPORT A GREEN IT CANNOT BACK.** If the needle set is empty
   it exits NON-ZERO saying it cannot speak, instead of printing a clean sweep.
   A zero from a working instrument and a zero from a mute one are the same
   character, and this is the one defect this file exists to make impossible.
3. It prints the needle COUNT on every run, above the findings, so the reading
   arrives with its own denominator.
4. It never prints a matched value -- file, line number and class only, plus
   the shipped ``redact`` shape.

USAGE

    ./venv/Scripts/python.exe scripts/sweep_blobs_for_identity.py <range>
    ./venv/Scripts/python.exe scripts/sweep_blobs_for_identity.py --help

``<range>`` is anything ``git rev-list`` accepts; it defaults to the unpushed
commits (``@{upstream}..HEAD``), falling back to all of ``HEAD`` when there is
no upstream.

Exit status is 0 for a clean sweep, 1 for hits, 2 for anything that stops the
sweep from being a real measurement: an empty needle set, a range
``git rev-list`` itself cannot resolve, a range that resolves to zero
commits, or zero blobs actually inspected after exemptions. **2 never means
clean -- only 0 does.**

WHY A RESOLVABLE-BUT-EMPTY RANGE ALSO REFUSES, RECORDED BECAUSE THIS WAS
GOTTEN WRONG ONCE, ON PURPOSE, AND CORRECTED THE SAME DAY. The tempting
argument is that ``origin/master..HEAD`` being empty is the NORMAL state of a
synced repo, so refusing there would hard-fail the healthy case. That
argument attaches a MEASURED FACT (the range is empty right now) to a
NORMATIVE CLAIM (therefore it is safe to pass) without separating them, and
they do not separate: **an empty result is ambiguous between "there is
genuinely nothing to check" and "this range was pointed at the wrong
history."** A misconfigured upstream, a detached HEAD, a typo'd ref that
happens to resolve, a stale local ``origin/master`` nobody fetched -- all
yield zero commits while unpushed work exists outside what was actually
measured. The emptiness proves the RANGE is empty; it does not prove the
REPO is synced. Those are different claims about a real person's identity in
a public repo, and only a refusal is honest about which one was established.

WHY THE REFUSAL IS SPELLED NEITHER ``PASS`` NOR ``FAIL``. ``scripts/
purge_denied_term.py`` is this script's one real caller; it reads the
verdict LINE, not the exit code, and ends with *"Both sweeps must read PASS
before pushing. If either FAILs, run: git reset --hard <tag>."* ``FAIL``
there names a DESTRUCTIVE remedy -- a refusal means "I could not establish
anything," which is not the same claim as "I found a hit," and spelling it
``FAIL`` would point an operator at a hard reset for a problem a hard reset
does not fix. A line starting with neither word prints as ``(no verdict)``
in that caller, which still blocks the push (the caller's rule is "must
read PASS," not "must not read FAIL") without misdirecting the remedy.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from sweep_tracked_for_identity import (  # noqa: E402
    decode_text,
    digest_shape,
    load_digest_index,
    load_wordlist,
    redact,
)

#: Blob paths worth sweeping. The key itself and the denylists legitimately
#: hold real values; the shipped sweep exempts them by exact path and so does
#: this one, by the same names, so the two agree about what is exempt.
SKIP_SUFFIXES = ("_sanitisation_key.json",)


class GitError(RuntimeError):
    """A ``git`` call the caller asked to be checked came back non-zero.

    Carries the argv, the exit code and stderr so a caller can report what
    git actually said instead of guessing from an empty string. Before this
    class existed ``_git()`` returned ``out.stdout`` alone and threw the
    return code and stderr away, so a failed call and a call that
    legitimately produced nothing were the same value to every caller --
    that is the whole defect this file exists to make impossible, one layer
    lower than the mute-needle-set check above.
    """

    def __init__(self, git_args: tuple[str, ...], returncode: int, stderr: str) -> None:
        super().__init__(f"git {' '.join(git_args)} exited {returncode}")
        self.git_args = git_args
        self.returncode = returncode
        self.stderr = stderr


def _git(*args: str, check: bool = True) -> str:
    out = subprocess.run(
        ["git", *args], cwd=REPO, capture_output=True, text=True, errors="replace"
    )
    if check and out.returncode != 0:
        raise GitError(args, out.returncode, out.stderr)
    return out.stdout


def _as_text(data: bytes) -> str:
    """A blob's bytes as the text the wordlist is matched against.

    THE SHARED RULE, ``sweep_tracked_for_identity.decode_text``: UTF-8 when
    valid, else cp1252. CHANGED DELIBERATELY 2026-10-10. Until then this was
    the text ``subprocess.run(text=True, errors="replace")`` produced -- the
    LOCALE's encoding, cp1252 on the operator's box -- so the 9 needles with
    non-ASCII letters could never match a UTF-8 blob there. The batch reader
    that landed the same day reproduced that text byte for byte on purpose;
    this is the separate, ruled change of what the text is.
    """
    return decode_text(data)


class _BlobReader:
    """Every blob of a sweep through ONE ``git cat-file --batch`` process.

    WHY, MEASURED 2026-10-10. The loop below used to call
    ``_git("cat-file", "-p", sha)`` once per blob, and a process launch costs
    tens of milliseconds on Windows: 72s for one commit's 997 blobs, 217s for
    a 3-commit range of 1002 blobs on a busy box. The pre-push gate runs this
    sweep on every ``ci/`` push, so the launch cost was most of a lane's push.

    WHAT THE BATCHING DID NOT CHANGE: which blobs are read, in what order,
    and (at the time) the text each was matched as -- its stdout was byte-
    identical to the per-blob version's on two real ranges. The text itself
    then changed deliberately, in ``_as_text``, as a separate ruled step.
    Started on the first read, so a sweep that refuses before its blob loop
    never launches it.

    A blob git cannot produce -- ``<sha> missing``, a short read, a process
    that died -- raises ``GitError`` (exit 128, what ``cat-file -p`` exited
    with for the same input), so ``main`` refuses with exit 2 exactly as it
    did when the per-blob call failed.
    """

    def __init__(self) -> None:
        self._proc: subprocess.Popen | None = None
        self._err = None

    def read(self, sha: str) -> str:
        return _as_text(self.read_raw(sha, b"blob"))

    def read_raw(self, sha: str, kind: bytes) -> bytes:
        """The object's bytes, refused unless git types it ``kind``. The
        pre-push digest clause reads commits, tags and trees this way too."""
        if self._proc is None:
            # stderr to a FILE, not a pipe: nobody reads stderr until git has
            # failed, and a full stderr pipe would block git mid-answer.
            self._err = tempfile.TemporaryFile()
            self._proc = subprocess.Popen(
                ["git", "cat-file", "--batch"], cwd=REPO,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self._err,
            )
        proc = self._proc
        try:
            proc.stdin.write(sha.encode("ascii") + b"\n")
            proc.stdin.flush()
            header = proc.stdout.readline()
        except OSError:  # the pipe broke: git is gone
            header = b""
        fields = header.split()
        if (len(fields) != 3 or fields[1] != kind
                or fields[0].decode("ascii", "replace") != sha):
            self._fail(sha, header)
        size = int(fields[2])
        data = proc.stdout.read(size)
        if len(data) != size or proc.stdout.read(1) != b"\n":
            self._fail(sha, b"short read")
        return data

    def _fail(self, sha: str, header: bytes) -> None:
        said = ""
        if self._err is not None:
            self._err.seek(0)
            said = self._err.read().decode("utf-8", "replace").strip()
        code = self._proc.poll() if self._proc is not None else None
        raise GitError(("cat-file", "--batch", sha), 128 if code is None else code,
                       said or header.decode("utf-8", "replace").strip() or "no answer")

    def close(self) -> None:
        proc, self._proc = self._proc, None
        if proc is not None:
            try:
                proc.stdin.close()
            except OSError:
                pass
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            proc.stdout.close()
        if self._err is not None:
            self._err.close()
            self._err = None


def _tree_names(data: bytes, id_len: int) -> list[bytes]:
    """The entry NAMES of a raw tree object (``<mode> <name>\\0<id>`` each)."""
    names: list[bytes] = []
    i = 0
    while i < len(data):
        space = data.index(b" ", i)
        nul = data.index(b"\0", space)
        names.append(data[space + 1:nul])
        i = nul + 1 + id_len
    return names


def digest_sweep_new_objects(rev_args: list[str]) -> tuple[int, list[str]]:
    """THE PRE-PUSH DIGEST CLAUSE's engine (lane identity-i8, 2026-11-30).

    Reads every object ``git rev-list --objects <rev_args>`` names. The
    pre-push gate passes ``<pushed sha> --not --remotes=<remote>``, so this is
    what the push would NEWLY publish, judged against what the remote already
    has. A commit made with ``--no-verify``, or made in another clone, is
    caught here before it leaves.

    Each new object is read for a hex run that begins a digest of a key value:
    a blob's CONTENT; a new tree's entry NAMES (renaming an identical blob
    makes no new blob, only a new tree); and the raw text of a new commit or
    tag (its message and identities: the pre-commit gate cannot see a message,
    which does not exist yet when it runs).

    Returns (code, lines): 0 clean, 1 hits, 2 could not speak, 3 the key is
    absent (the caller decides what that means for its ref). No line carries a
    value or a digest: hits are shapes, every span shown as ``#``.
    """
    try:
        index = load_digest_index()
    except SystemExit:
        return 3, ["digest clause: the identity key is absent, so no digest was checked"]
    if not index.digests:
        return 2, ["digest clause: the builder made 0 digests from the key; "
                   "its zero would say nothing"]
    try:
        listing = _git("rev-list", "--objects", *rev_args)
    except GitError as exc:
        return 2, [f"digest clause: git rev-list --objects FAILED (exit "
                   f"{exc.returncode}): {exc.stderr.strip()}"]
    entries = [(oid, path) for oid, _sep, path in
               (row.partition(" ") for row in listing.splitlines()) if oid]
    if not entries:
        return 0, ["digest clause: 0 objects are new to the remote, so this "
                   "push publishes nothing to scan"]
    typed = subprocess.run(
        ["git", "cat-file", "--batch-check=%(objectname) %(objecttype)"], cwd=REPO,
        input="".join(f"{oid}\n" for oid, _p in entries).encode("ascii"),
        capture_output=True)
    if typed.returncode != 0:
        return 2, ["digest clause: git cat-file --batch-check FAILED (exit "
                   f"{typed.returncode}): {typed.stderr.decode('utf-8', 'replace').strip()}"]
    kinds: dict[str, str] = {}
    for row in typed.stdout.decode("ascii", "replace").splitlines():
        parts = row.split()
        if len(parts) == 2:
            kinds[parts[0]] = parts[1]
    if len(kinds) != len({oid for oid, _p in entries}):
        return 2, ["digest clause: git typed fewer objects than rev-list named"]

    found: list[str] = []
    counts = {"blob": 0, "tree": 0, "commit": 0, "tag": 0}
    reader = _BlobReader()
    try:
        for oid, path in entries:
            kind = kinds[oid]
            if kind not in counts:
                return 2, [f"digest clause: {oid[:9]} is a {kind}, which this cannot read"]
            counts[kind] += 1
            data = reader.read_raw(oid, kind.encode("ascii"))
            if kind == "tree":
                for raw_name in _tree_names(data, len(oid) // 2):
                    name = decode_text(raw_name)
                    spans = index.spans(name)
                    if spans:
                        shape = digest_shape(name, [(s, e) for s, e, _k in spans])
                        found.append(f"  {oid[:9]}  (a name in this tree):0  "
                                     f"[{spans[0][2]}]  digest-prefix  {shape}")
                continue
            text = decode_text(data)
            where = _shown_path(index, path) if path else f"({kind})"
            for _sha, _where, number, klass, shape in _digest_hits(index, oid, where, text):
                found.append(f"  {oid[:9]}  {where}:{number}  [{klass}]  {shape}")
    except GitError as exc:
        return 2, [f"digest clause: git {' '.join(exc.git_args)} FAILED (exit "
                   f"{exc.returncode}): {exc.stderr.strip()}"]
    except ValueError as exc:  # a tree object this parser could not read
        return 2, [f"digest clause: a tree could not be parsed ({exc})"]
    finally:
        reader.close()

    read = ", ".join(f"{n} {k}(s)" for k, n in counts.items())
    if not found:
        return 0, [f"digest clause: {len(entries)} new object(s) read ({read}) "
                   f"against {index.digests} digests, hex runs of {index.min_run}+; 0 hits"]
    return 1, ([f"digest clause: {len(found)} digest prefix(es) of a KNOWN-REAL "
                f"identity value in what this push would newly publish ({read}):"]
               + found)


def _default_range() -> str:
    # check=False: a branch with no upstream is an ORDINARY outcome here,
    # not a failure to surface. git exits non-zero for it and this falls
    # back to sweeping all of HEAD -- exactly what it did before this file
    # could tell a failure from an empty success at all.
    if _git("rev-parse", "--abbrev-ref", "@{upstream}", check=False).strip():
        return "@{upstream}..HEAD"
    return "HEAD"


def _shown_path(index, path: str) -> str:
    """A path as it may be printed: its shape, digest spans as ``#``, when the
    path NAME carries a digest prefix; otherwise the path itself. With no
    digest index there is nothing to mask by."""
    if index is None:
        return path
    name_spans = [(s, e) for s, e, _k in index.spans(path)]
    return digest_shape(path, name_spans) if name_spans else path


def _digest_hits(index, sha: str, path: str, text: str) -> list[tuple[str, str, int, str, str]]:
    """The digest half's hits in one blob, as the exact half's hit tuples:
    one per line, every span on it masked, and the path masked too when the
    path name itself carries a digest prefix."""
    shown = _shown_path(index, path)
    lines = text.splitlines()
    out: list[tuple[str, str, int, str, str]] = []
    reported: set[int] = set()
    for hit in index.scan(text):
        if hit.line in reported:
            continue
        reported.add(hit.line)
        line = lines[hit.line - 1]
        spans = [(s, e) for s, e, _k in index.spans(line)]
        out.append((sha[:9], shown, hit.line, hit.klass,
                    "digest-prefix  " + digest_shape(line, spans)))
    return out


def _armed_digests(wanted: bool):
    """(index, line to print) for the DIGEST half; index None when not run.

    ``wanted=False`` is the pre-push gate's clause 2, which runs its own
    digest clause over the objects NEW to the remote and asks this sweep for
    the exact half alone. A key the exact half read and this half cannot is
    only reachable in a test that supplies the wordlist itself: SAID. A
    builder that loads and makes no digests refuses, as an empty needle set
    does (exit 2 from the caller).
    """
    if not wanted:
        return None, "digests: not run here (this caller scans digests itself)"
    try:
        index = load_digest_index()
    except SystemExit:
        return None, "digests: NOT ARMED (the key is absent); the digest half did not run"
    if not index.digests:
        return None, None
    return index, (f"digests: {index.digests} of {index.values} values "
                   f"({', '.join(index.algorithms)}), hex runs of {index.min_run}+")


def main(argv: list[str], *, digests: bool = True) -> int:
    # HELP IS NOT A REV RANGE. Checked before anything else touches argv[1]
    # so "--help" (or a typo shaped like a flag) can never fall through to
    # git rev-list as if it were a range -- which is exactly how this file's
    # own vacuous-pass bug was found: git rev-list --help failed silently,
    # _git() swallowed that, and the empty result printed PASS.
    if len(argv) > 1 and argv[1] in ("--help", "-h"):
        print(__doc__)
        return 0

    rev_range = argv[1] if len(argv) > 1 else _default_range()

    # ------------------------------------------------------------------
    # THE RANGE IS VALIDATED FIRST, BEFORE THE WORDLIST IS EVEN LOADED,
    # and the order is deliberate. Rejecting a bad ARGUMENT must not depend
    # on the ENVIRONMENT: the wordlist is gitignored, so on a machine that
    # has none -- every CI runner, by design -- `load_wordlist()` raises
    # before the range is ever looked at, and the tool then reports a
    # missing key for what is actually a malformed range. Measured on
    # 2026-09-20: three CI platforms failed with "the wordlist is missing"
    # on a test whose whole subject was a garbage rev range.
    #
    # It also removes a real overload. `load_wordlist()` exits 1, and exit 1
    # HERE means "hits found" -- so on a keyless machine a missing wordlist
    # was indistinguishable, by exit code, from a positive identity
    # detection. Validating the argument first means the only paths that can
    # still reach the wordlist are ones where a sweep is genuinely about to
    # happen.
    #
    # A git rev-list that FAILS and a range that
    # RESOLVES to ZERO commits are different facts about the world -- see
    # the module docstring for why the second one refuses too, rather
    # than passing on the strength of an empty result this script cannot
    # tell apart from a misaimed range -- but both are refused here,
    # before either can reach the loop, with distinguishable messages
    # naming which one happened.
    # ------------------------------------------------------------------
    try:
        commits = _git("rev-list", rev_range).split()
    except GitError as exc:
        print(
            f"REFUSING TO SWEEP: git rev-list {rev_range!r} FAILED "
            f"(exit {exc.returncode}).\n"
            f"  git said: {exc.stderr.strip()}\n"
            "  A range git itself cannot resolve is not a clean sweep of\n"
            "  zero commits -- it is an instrument that never ran."
        )
        return 2

    print(f"range  : {rev_range} -> {len(commits)} commit(s)")
    if not commits:
        print(
            f"REFUSING TO SWEEP: git rev-list {rev_range!r} resolved to "
            "ZERO commits.\n"
            "  Zero commits is a statement about this range, not about the\n"
            "  blobs it would have swept -- a clean-sweep result printed\n"
            "  here would be indistinguishable from a range that was\n"
            "  actually swept. Pick a range that contains at least one\n"
            "  commit."
        )
        return 2

    # ------------------------------------------------------------------
    # THE MUTE CHECK. This is the whole reason the file exists, and it still
    # runs BEFORE anything is swept, so no reassuring output can precede it.
    # It moved BELOW the range validation on 2026-09-20 and not one line
    # earlier: by here the range is known real and non-empty, so a sweep is
    # genuinely about to happen and the needles genuinely matter.
    # ------------------------------------------------------------------
    wordlist = load_wordlist()
    spellings = [(cls, s) for cls, values in wordlist.items() for s in values]

    print(f"needles: {len(spellings)} spellings across {len(wordlist)} classes")
    if not spellings:
        print(
            "REFUSING TO SWEEP: the needle set is EMPTY.\n"
            "  A sweep with no needles matches nothing and its clean result\n"
            "  would be a statement about this instrument, not about the\n"
            "  blobs. Three hand-rolled versions of this check reported\n"
            "  exactly that all-clear on 2026-09-05. Fix the key, not this\n"
            "  message."
        )
        return 2

    # THE DIGEST HALF (lane identity-i8, 2026-11-30): the same blobs, read
    # once, also searched for a hex run that begins a digest of a key value.
    # Its hits print in the exact half's line format and count in the same
    # FAIL total, so every reader of this output (the pre-push gate, the
    # orchestrator's sweep_new_only.py, the visibility tool) sees them
    # without learning a new format. The PASS line is unchanged.
    digest_index, digest_line = _armed_digests(digests)
    if digests and digest_line is None:
        print(
            "REFUSING TO SWEEP: the digest half built 0 digests from the same\n"
            "  key the exact half armed its needles from. Its clean result\n"
            "  would be a statement about the builder, not about the blobs."
        )
        return 2
    print(digest_line)

    seen: set[str] = set()
    hits: list[tuple[str, str, int, str, str]] = []
    blobs = 0
    reader = _BlobReader()
    try:
        for commit in commits:
            for row in _git("ls-tree", "-r", commit).splitlines():
                meta, _, path = row.partition("\t")
                parts = meta.split()
                if len(parts) < 3 or parts[1] != "blob":
                    continue
                sha = parts[2]
                if sha in seen or path.endswith(SKIP_SUFFIXES):
                    continue
                seen.add(sha)
                blobs += 1
                text = reader.read(sha)
                if not text:
                    continue
                folded = text.casefold()
                found = {cls for cls, s in spellings if s.casefold() in folded}
                if found:
                    # A PATH that carries a digest prefix prints as its shape in
                    # the exact half's hit lines too: the path is published text.
                    shown = _shown_path(digest_index, path)
                    for number, line in enumerate(text.splitlines(), 1):
                        low = line.casefold()
                        for cls, s in spellings:
                            if s.casefold() in low:
                                hits.append((sha[:9], shown, number, cls, redact(line)))
                                break
                if digest_index is not None:
                    hits.extend(_digest_hits(digest_index, sha, path, text))
    except GitError as exc:
        print(
            f"REFUSING TO SWEEP: git {' '.join(exc.git_args)} FAILED "
            f"(exit {exc.returncode}) while walking {rev_range!r}.\n"
            f"  git said: {exc.stderr.strip()}"
        )
        return 2
    finally:
        reader.close()

    print(f"swept  : {blobs} distinct blob(s)")
    print()

    # Same defect, one step later: a sweep that inspected zero blobs has
    # said nothing about the range's content, and a clean-sweep result
    # printed over that would look identical to a real clean sweep. The
    # guard sits immediately before the only print statement it exists to
    # gate.
    if blobs == 0:
        print(
            f"REFUSING TO SWEEP: {len(commits)} commit(s) in {rev_range!r} "
            "produced\n"
            "  ZERO blobs to inspect (after exempting the sanitisation "
            "key).\n"
            "  A sweep that inspected nothing may not report a clean "
            "sweep."
        )
        return 2

    if not hits:
        print(f"PASS: 0 hits across {blobs} blobs, {len(spellings)} needles.")
        return 0

    paths = sorted({h[1] for h in hits})
    print(f"FAIL: {len(hits)} hit(s) in {len(paths)} distinct path(s).")
    print("PURGE SCOPE -- the blobs a rewrite would have to reach:")
    for sha, path, number, cls, shape in hits:
        print(f"  {sha}  {path}:{number}  [{cls}]  {shape}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
