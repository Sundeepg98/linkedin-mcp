"""Show `scripts/check_next_step.py` FAILING on planted defects, before trusting it.

Each demonstration copies the committed ledger and queue into a temporary
directory, plants ONE defect in the copy, runs the checker over the copy, and
requires the problem it reports to name the defect. A control run over the
unplanted copies must come back GREEN first, so every red below is the planted
defect's and nothing else's.

    python scripts/_check_next_step_can_fail.py

The demonstrations, and the message each must produce:

    A  a GAP row's line deleted        "with NO line -- nobody gave it a next step"
    B  a line doubled                  "2 lines, want exactly one"
    C  a source phrase that is in no   "phrase does not resolve"
       file (a dangling source)
    D  a census-row source that is     "is not a census row"
       no row
    E  a CAPTURE id with no queue line "has no line in the capture queue"
    F  a queue line listing a row the  "is not a census row"
       census does not hold
    G  a BUILD path neither tracked    "neither a tracked fixture nor PLANNED"
       nor planned
    H  a held RULING row drops the     "is answered by ..., which its source
       citation of its answer          does not cite"
    I  a constructed RULING row on a   "is answered by ..., which its source
       question the register answers   does not cite"

H and I take their question from the register's own aliases, and H takes its
row from the table (the first RULING row that cites its answer), so neither
rests on a row a later census move could take away.

Nothing here reaches LinkedIn, an account, or a browser.
"""
from __future__ import annotations

import pathlib
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_next_step as cns  # noqa: E402


def _lines(path: pathlib.Path) -> list[str]:
    return path.read_text(encoding="ascii").splitlines()


def _write(path: pathlib.Path, lines: list[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def _first(lines: list[str], test) -> int:
    return next(i for i, ln in enumerate(lines) if i and test(ln.split("\t")))


def plant(kind: str, table: pathlib.Path, queue: pathlib.Path) -> str:
    """Plant defect `kind` in the copies; return the substring that must appear."""
    t, q = _lines(table), _lines(queue)
    if kind == "A":
        i = _first(t, lambda c: c[0] == "N 37")
        del t[i]
        _write(table, t)
        return "N 37: a GAP row today with NO line -- nobody gave it a next step"
    if kind == "B":
        i = _first(t, lambda c: c[0] == "P S1")
        t.insert(i, t[i])
        _write(table, t)
        return "P S1: 2 lines, want exactly one"
    if kind == "C":
        i = _first(t, lambda c: c[0] == "J 82")
        cells = t[i].split("\t")
        cells[6] = "_audit/_census/jobs-directions.tsv::a phrase planted by the control and in no file"
        t[i] = "\t".join(cells)
        _write(table, t)
        return "J 82: phrase does not resolve"
    if kind == "D":
        i = _first(t, lambda c: c[0] == "N 169")
        cells = t[i].split("\t")
        cells[6] = "N 9999"
        t[i] = "\t".join(cells)
        _write(table, t)
        return "N 169: source N 9999 is not a census row"
    if kind == "E":
        i = _first(t, lambda c: c[0] == "P K8")
        cells = t[i].split("\t")
        cells[4] = "CAPTURE:a-surface-planted-by-the-control"
        t[i] = "\t".join(cells)
        _write(table, t)
        return "P K8: CAPTURE:a-surface-planted-by-the-control has no line in the capture queue"
    if kind == "F":
        i = _first(q, lambda c: c[1] == "in-me-profile")
        cells = q[i].split("\t")
        cells[12] = cells[12] + ", N 9999"
        cells[10] = str(int(cells[10]) + 1)
        q[i] = "\t".join(cells)
        _write(queue, q)
        return "queue in-me-profile: N 9999 is not a census row"
    if kind == "G":
        # THE FIRST BUILD ROW, whichever it is: N 104 stood here until
        # 2026-11-29, when lane build30 built its reader and the row left GAP.
        i = _first(t, lambda c: c[4].startswith("BUILD:"))
        cells = t[i].split("\t")
        cells[4] = "BUILD:tests/fixtures/planted/no-such-capture.html"
        t[i] = "\t".join(cells)
        _write(table, t)
        return (f"{cells[0]}: BUILD:tests/fixtures/planted/no-such-capture.html is neither "
                "a tracked fixture nor PLANNED")
    if kind in ("H", "I"):
        answered = cns.answered_questions()
        if kind == "H":
            # A HELD row -- its question answered, the answer cited -- loses the
            # citation: the shape every held row had before its source named it.
            held = [i for i, ln in enumerate(t) if i and _held(ln.split("\t"), answered)]
            if held:
                i = held[0]
                cells = t[i].split("\t")
                question = cells[4].partition(":")[2]
                kept = [p for p in cells[6].split(" ; ")
                        if p.strip()[len("RULING:"):] not in answered[question]]
                cells[6] = " ; ".join(kept) or "N 37"
                t[i] = "\t".join(cells)
                _write(table, t)
                return f"{cells[0]}: RULING:{question} is answered by"
        # I, or H with no held row on the table: a row CONSTRUCTED on a question
        # the register answers, its source naming none of the answers.
        i = _first(t, lambda c: c[0] == "J 82")
        cells = t[i].split("\t")
        cited = cns.cited_rulings(cells[6])
        question = next(q for q in sorted(answered) if not cited.intersection(answered[q]))
        cells[4] = f"RULING:{question}"
        t[i] = "\t".join(cells)
        _write(table, t)
        return f"J 82: RULING:{question} is answered by"
    raise ValueError(kind)


def _held(cells: list[str], answered: dict[str, tuple[str, ...]]) -> bool:
    kind, _, question = cells[4].partition(":")
    return (kind == "RULING" and question in answered
            and bool(cns.cited_rulings(cells[6]).intersection(answered[question])))


DEMONSTRATIONS = ("A", "B", "C", "D", "E", "F", "G", "H", "I")


def run(kind: str | None) -> tuple[list[str], str]:
    """(problems, expected substring or '') for one demonstration, or the control."""
    with tempfile.TemporaryDirectory() as tmp:
        table = pathlib.Path(tmp) / "next-step.tsv"
        queue = pathlib.Path(tmp) / "capture-queue.tsv"
        shutil.copyfile(cns.TABLE, table)
        shutil.copyfile(cns.QUEUE, queue)
        expected = plant(kind, table, queue) if kind else ""
        _rows, _q, problems, _nc = cns.check(table, queue)
    return problems, expected


def main() -> int:
    problems, _ = run(None)
    if problems:
        print("CONTROL IS RED -- no demonstration below would be attributable:")
        for p in problems:
            print("  " + p)
        return 1
    print("control: the unplanted copies are GREEN")
    failed = 0
    for kind in DEMONSTRATIONS:
        problems, expected = run(kind)
        hit = [p for p in problems if expected in p]
        verdict = "CAUGHT" if hit else "MISSED"
        failed += not hit
        print(f"{kind}  {verdict}  {expected}")
        for p in problems:
            print(f"     reported: {p}")
    if failed:
        print(f"\n{failed} planted defect(s) MISSED")
        return 1
    print("\nevery planted defect was caught by name")
    return 0


if __name__ == "__main__":
    sys.exit(main())
