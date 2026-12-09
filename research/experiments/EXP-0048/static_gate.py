"""Static gate for the classic-Cammy image (CAM-015, EXP-0048).

usage: static_gate.py OLD-FILES NEW-FILES

Both are directories made by ``tools.disc.iso9660 --extract``. Exit 0 only
if ``PL1E_CHA.BIN``, ``PL1E0.Z`` and ``PL1E1.Z`` equal ``classic.classic_files``
of OLD (CAM-017), the only other differing files are 0.BIN, SELECT.Z and
PLAYER.Z, every differing byte lies in a hook and equals its ``new`` byte,
every hook's bytes in NEW equal ``new`` in full, and 448 bytes differ.
"""

import sys
from importlib import import_module
from pathlib import Path

classic = import_module("research.experiments.EXP-0048.classic")

DIFFERING = 448  # every changed byte of the 16 hooks (CAM-017 adds H2b, B1, B2)


def check(
    old: dict[str, bytes],
    new: dict[str, bytes],
    hooks: list[classic.Hook],
    grown: dict[str, bytes] | None = None,
) -> list[str]:
    """``grown``: files that must equal these bytes in NEW (CAM-017)."""
    problems = []
    for name, data in (grown or {}).items():
        if new.get(name) != data:
            problems.append(f"{name} is not the grown file")
    if set(old) != set(new):
        problems.append(f"file sets differ: {sorted(set(old) ^ set(new))}")
    expected: dict[str, dict[int, int]] = {}
    for title, name, address, _stock, code in hooks:
        off = address - classic.BASES[name]
        if new.get(name, b"")[off : off + len(code)] != code:
            problems.append(f"{title} at {address:08X} is not the new code")
        for i, byte in enumerate(code):
            expected.setdefault(name, {})[off + i] = byte
    differing = 0
    for name in sorted(set(old) & set(new) - set(grown or {})):
        a, b = old[name], new[name]
        if len(a) != len(b):
            problems.append(f"{name} changes length")
            continue
        if a == b:
            continue
        if name not in expected:
            problems.append(f"{name} changes outside the hooks")
            continue
        for off, (x, y) in enumerate(zip(a, b, strict=True)):
            if x != y:
                differing += 1
                if expected[name].get(off) != y:
                    problems.append(f"{name} +0x{off:X} changes outside a hook")
    if differing != DIFFERING:
        problems.append(f"{differing} bytes differ, expected {DIFFERING}")
    return problems


def read(path: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(path.iterdir()) if p.is_file()}


def main() -> None:
    old, new = read(Path(sys.argv[1])), read(Path(sys.argv[2]))
    hooks = classic.classic_hooks()
    for title, name, address, stock, code in hooks:
        n = sum(x != y for x, y in zip(stock, code, strict=True))
        print(f"{title}: {name} {address:08X} {len(code)} bytes, {n} differ")
    problems = check(old, new, hooks, classic.classic_files(old))
    for problem in problems:
        print(f"FAIL {problem}")
    print("static gate: " + ("FAIL" if problems else "PASS"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
