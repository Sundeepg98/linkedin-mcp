"""No function in the package reads a global name its module never binds (lane build31b, 2026-11-29: review31's B1).

B1, VERIFIED by review31: lane build31b's 6952066a deleted the module list
``ai_generation_write._LEDGER`` and left ``preview_block`` reading it, so every
AI-generation preview raised ``NameError`` -- after its one load and after
``mint``. Lane CI and the full matrix stayed green: no test rendered that
preview's success path, and nothing else reads a function body that never
runs. review31's ``undefined_names.py`` found it statically -- one unbound
read at that head, none on its parent -- and proposed the check as standing,
"cheap enough to gate every lane that removes a global".

THE CHECK, by the interpreter's own symbol tables (``symtable``), not by a
pattern: for every function and class scope in every module of
``linkedin_server/``, a name it READS as a global must be bound at the
module's top level -- assigned, imported, defined, or declared ``global`` and
assigned -- or be a builtin. A name the module binds only under a branch is
still bound; this check is about a name nothing binds at all, which is a
``NameError`` waiting for the line to run.

WHAT IT DOES NOT SEE, said: a name injected through ``globals()`` or
``setattr`` on the module (none in the package today, or the check would
flag them), and an attribute read (``module.name``), which is not a global.
"""
from __future__ import annotations

import builtins
import symtable
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / "linkedin_server"

#: Builtins, and the module attributes Python binds for every module.
_ALWAYS_BOUND = frozenset(dir(builtins)) | {
    "__file__", "__name__", "__doc__", "__spec__", "__package__", "__loader__",
    "__builtins__", "__path__", "__annotations__", "__dict__", "__cached__",
}


def _is_scope_of_code(table: symtable.SymbolTable) -> bool:
    kind = str(table.get_type()).lower()
    return kind.endswith("function") or kind.endswith("class")


def unbound_global_reads(source: str, filename: str = "<source>") -> list[tuple[str, str]]:
    """``(scope, name)`` for every global name a function or class scope of
    ``source`` reads that the module never binds."""
    module = symtable.symtable(source, filename, "exec")
    bound = {symbol.get_name() for symbol in module.get_symbols()
             if symbol.is_assigned() or symbol.is_imported() or symbol.is_namespace()}
    found: list[tuple[str, str]] = []

    def walk(table: symtable.SymbolTable) -> None:
        for child in table.get_children():
            if _is_scope_of_code(child):
                for symbol in child.get_symbols():
                    name = symbol.get_name()
                    if (symbol.is_referenced() and symbol.is_global()
                            and name not in bound and name not in _ALWAYS_BOUND):
                        found.append((child.get_name(), name))
            walk(child)

    walk(module)
    return found


def test_no_package_function_reads_a_global_its_module_never_binds():
    modules = sorted(PACKAGE.glob("*.py"))
    assert len(modules) > 50, "the walk reaches the package"
    found = {path.name: unbound_global_reads(path.read_text(encoding="utf-8"), str(path))
             for path in modules}
    found = {name: reads for name, reads in found.items() if reads}
    assert not found, (
        "a function reads a global name its module never binds -- a NameError the "
        "first time that line runs: " + repr(found)
    )


def test_control_the_check_finds_the_read_that_was_b1():
    """THE SHAPE B1 HAD: a module list deleted, a function still reading it."""
    source = (
        "def ledger_lines():\n"
        "    return []\n"
        "\n"
        "def preview_block(action):\n"
        "    return {'fired_in_this_process': len(_LEDGER)}\n"
    )
    assert unbound_global_reads(source) == [("preview_block", "_LEDGER")]


def test_control_a_bound_name_a_builtin_and_a_declared_global_are_not_found():
    source = (
        "import os\n"
        "LIMIT = 2\n"
        "try:\n"
        "    import json\n"
        "except ImportError:\n"
        "    json = None\n"
        "_cache = None\n"
        "\n"
        "def f(x):\n"
        "    global _cache\n"
        "    _cache = len(os.sep) + LIMIT + x\n"
        "    return json, _cache, sorted([x])\n"
        "\n"
        "class C:\n"
        "    size = LIMIT\n"
        "    def method(self):\n"
        "        return self.size + LIMIT\n"
    )
    assert unbound_global_reads(source) == []
