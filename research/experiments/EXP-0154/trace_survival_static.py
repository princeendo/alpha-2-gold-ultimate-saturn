"""Static disassembly scan of stock Survival Mode (DRA-033 Step 1, EXP-0154).

Inspects stock ``0.BIN``, ``PLAYER.Z``, and ``SELECT.Z`` from the USA Gold disc
(``local/evidence/EXP-0003/track1-files.json``) using the pinned NWD SH-2
disassembler. Read-only: emits addresses, references, and key disassembly blocks.
"""

from __future__ import annotations

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools"))
decode = import_module("sh2.disasm").decode
analyze_residency = import_module("research.experiments.EXP-0009.analyze_residency")

CATALOG = ROOT / "local/evidence/EXP-0003/track1-files.json"
BASES = {
    "0.BIN": 0x06008000,
    "SELECT.Z": 0x06066000,
    "PLAYER.Z": 0x06075C00,
}


def dump(data: bytes, base: int, start: int, end: int, title: str) -> None:
    print(f"\n=== {title} ({start:#010x}..{end:#010x}) ===")
    for addr in range(start, end, 2):
        word, text = decode(data, base, addr)
        print(f"{addr:08x}: {word:04x}  {text}")


def find_literals(data: bytes, base: int, target: int) -> list[int]:
    return [
        base + off
        for off in range(0, len(data) - 3, 4)
        if struct.unpack_from(">I", data, off)[0] == target
    ]


def find_mov_imm_51(data: bytes, base: int) -> list[int]:
    """Find ``mov #0x33, rN`` instructions (0xEN33) near code referencing G."""
    out = []
    for off in range(0, len(data) - 1, 2):
        word = struct.unpack_from(">H", data, off)[0]
        if (word & 0xF0FF) == 0xE033:
            out.append(base + off)
    return out


def find_disp_word(data: bytes, base: int, value: int) -> list[int]:
    """Find 16-bit pool entries equal to ``value`` referenced by ``mov.w``."""
    out = []
    for off in range(0, len(data) - 1, 2):
        if struct.unpack_from(">H", data, off)[0] == value:
            out.append(base + off)
    return out


def main() -> None:
    files = analyze_residency.disc_files(CATALOG, tuple(BASES))
    prog = files["0.BIN"]
    select = files["SELECT.Z"]
    player = files["PLAYER.Z"]

    print("=== Direct literal scans ===")
    for name, data in files.items():
        base = BASES[name]
        for label, addr in (
            ("G+0x33 (0x0604F3B7)", 0x0604F3B7),
            ("0x0605398E (recovery)", 0x0605398E),
            ("0x06020214 (refill?)", 0x06020214),
            ("0x060201C4", 0x060201C4),
            ("0x06023128", 0x06023128),
        ):
            hits = find_literals(data, base, addr)
            if hits:
                print(f"  {name} {label}: {[hex(h) for h in hits]}")

    print("\n=== mov #0x33, rN (G+0x33 Survival flag?) in 0.BIN / SELECT / PLAYER ===")
    for name, data in files.items():
        base = BASES[name]
        hits = find_mov_imm_51(data, base)
        print(f"  {name} ({len(hits)} hits): {[hex(h) for h in hits[:40]]}")

    print("\n=== 0x00F4 (saved life) word constants in 0.BIN / PLAYER.Z ===")
    for name, data in (("0.BIN", prog), ("PLAYER.Z", player)):
        base = BASES[name]
        # Find mov.w @(disp,pc), r0 referencing 0x00F4
        refs = []
        for off in range(0, len(data) - 1, 2):
            w = struct.unpack_from(">H", data, off)[0]
            if (w & 0xFF00) == 0x9000:
                pc = base + off
                disp = w & 0xFF
                pool = (pc + 4) + disp * 2
                poff = pool - base
                if 0 <= poff <= len(data) - 2:
                    val = struct.unpack_from(">H", data, poff)[0]
                    if val == 0x00F4:
                        refs.append(pc)
        print(f"  {name} mov.w #0xF4,r0 refs ({len(refs)}): {[hex(r) for r in refs]}")

    print("\n=== 0x012C (recovery timer) word constants in 0.BIN ===")
    refs_12c = []
    for off in range(0, len(prog) - 1, 2):
        w = struct.unpack_from(">H", prog, off)[0]
        if (w & 0xFF00) == 0x9000:
            pc = BASES["0.BIN"] + off
            pool = (pc + 4) + (w & 0xFF) * 2
            poff = pool - BASES["0.BIN"]
            if (
                0 <= poff <= len(prog) - 2
                and struct.unpack_from(">H", prog, poff)[0] == 0x012C
            ):
                refs_12c.append(pc)
    print(f"  0.BIN mov.w #0x12C,r0 refs: {[hex(r) for r in refs_12c]}")

    dump(prog, BASES["0.BIN"], 0x060276D2, 0x06027724, "Mode Select Survival init")
    dump(prog, BASES["0.BIN"], 0x0601E400, 0x0601E448, "Survival +0xE9 flag init")
    dump(prog, BASES["0.BIN"], 0x0601FCD0, 0x0601FD14, "Carry-over save")
    dump(player, BASES["PLAYER.Z"], 0x06076260, 0x060762A0, "PLAYER.Z carry-over load")
    dump(prog, BASES["0.BIN"], 0x06023128, 0x060231C6, "Recovery calculator")
    dump(prog, BASES["0.BIN"], 0x060201C0, 0x0602028C, "Recovery tick loop")
    dump(prog, BASES["0.BIN"], 0x0602028C, 0x06020540, "Post-fight transition")
    dump(prog, BASES["0.BIN"], 0x060232C0, 0x06023400, "Opponent queue picker")
    dump(prog, BASES["0.BIN"], 0x06032158, 0x06032260, "Ranking prep / G+0x33")
    dump(prog, BASES["0.BIN"], 0x060323A2, 0x06032480, "Survival record writer")
    dump(prog, BASES["0.BIN"], 0x06032C6E, 0x06032CC0, "Ranking helper 0x06032C6E")
    dump(select, BASES["SELECT.Z"], 0x06066980, 0x06066A20, "SELECT.Z course/mode")

    print("\n=== Recovery & opponent lookup tables in 0.BIN ===")
    b = BASES["0.BIN"]
    for label, addr, length in (
        ("base_row_idx (0x0604A317)", 0x0604A317, 24),
        ("base_table (0x0604A32F)", 0x0604A32F, 64),
        ("diff_row_idx (0x06049FD0)", 0x06049FD0, 19),
        ("diff_bonus (0x06049FE3)", 0x06049FE3, 40),
        ("finish_bonus (0x0604A0E7)", 0x0604A0E7, 16),
        ("combo_bonus_fighter0 (0x0604A117)", 0x0604A117, 16),
        ("surv_perm_ptrs (0x0604B428)", 0x0604B428, 12),
        ("surv_perm0 (0x0604B3EF)", 0x0604B3EF, 18),
        ("surv_perm1 (0x0604B401)", 0x0604B401, 18),
        ("surv_perm2 (0x0604B413)", 0x0604B413, 18),
    ):
        chunk = prog[addr - b : addr - b + length]
        print(f"  {label}: {list(chunk)}  hex={chunk.hex()}")


if __name__ == "__main__":
    main()
