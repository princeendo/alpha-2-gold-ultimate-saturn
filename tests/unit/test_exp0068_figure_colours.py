"""Synthetic checks for the continue and name-entry figure (EXP-0068)."""

import hashlib
import struct
from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu, poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
fig = import_module("research.experiments.EXP-0068.figure_colours")

P1, FLAGS = 0x0604F584, 0x0604F3AC
PALETTES, BANK_60, COPY = 0x05C57FAC, 0x0605480C, 0x06028548
LITERALS = {
    0x060226CE: (">H", 0x0400),
    0x060226D2: (">H", 0x00A2),
    0x060226DC: (">I", P1),
    0x060226EC: (">I", FLAGS),
    0x060226F0: (">I", PALETTES),
    0x060226F4: (">I", BANK_60),
    0x060226F8: (">I", COPY),
}


def copies(side: int, fighter: int, variant: int, mark: int) -> list[tuple[int, int]]:
    """(table entry, bank) per copy."""
    code = bytearray(fig.block().ljust(fig.PINNED[1] - fig.PINNED[0], b"\xff"))
    for address, (fmt, value) in LITERALS.items():
        struct.pack_into(fmt, code, address - fig.PINNED[0], value)
    memory: dict[int, int] = {}
    poke(memory, FLAGS, bytes([1 - side]))  # Bit 0: P1 is the human.
    for n in (0, 1):  # The other side is always classic Cammy.
        slot, mine = P1 + 0x400 * n, n == side
        poke(memory, slot + 0xA2, bytes([fighter if mine else 0x1E]))
        poke(memory, slot + 0xCC, bytes([variant if mine else 0]))
        poke(memory, slot + 0x11F, bytes([mark if mine else 1]))
    cpu = Cpu(bytes(code), fig.PINNED[0], memory)
    out: list[tuple[int, int]] = []

    def copy(c: Cpu) -> None:
        entry, rest = divmod(c.r[4] - PALETTES, 32)
        bank, over = divmod(c.r[5] - BANK_60, 32)
        assert rest == over == 0
        out.append((entry, 0x60 + bank))
        for address, value in c.stores.items():  # Let the code read its stack.
            poke(memory, address, value.to_bytes(4, "big"))
        c.r[:8] = [0xDEAD0000 + i for i in range(8)]

    cpu.stubs[COPY] = copy
    cpu.r[8:16] = [0x8888, 0x9999, 0xAAAA, 0xBBBB, 0xCCCC, 0xDDDD, 0xEEEE, 0x060FFF00]
    kept = cpu.r[8:16]
    cpu.pr = 0x06022916
    assert cpu.run(fig.BLOCK[0], {0x06022916}, limit=400) == 0x06022916
    assert cpu.r[8:16] == kept
    return out


STOCK = [(0, 0x60), (1, 0x62), (2, 0x63), (3, 0x66), (4, 0x7A)]


@pytest.mark.parametrize("side", [0, 1])
@pytest.mark.parametrize("variant", range(6))
def test_copies(side: int, variant: int) -> None:
    for fighter in range(0x1F):
        for mark in (0, 1, 0xFF):
            if (fighter, mark) != (0x1E, 1):
                own = [(5 + fighter + 31 * variant, 0x67)]
                assert copies(side, fighter, variant, mark) == own + STOCK
    classic = [(fig.CLASSIC, 0x67), *STOCK, (fig.CLASSIC + 1, 0x51)]
    assert copies(side, 0x1E, variant, 1) == classic


def test_build_changes_only_the_routine(monkeypatch: pytest.MonkeyPatch) -> None:
    program = bytes(0x30000)
    with pytest.raises(ValueError):
        fig.build(program)
    monkeypatch.setattr(fig, "STOCK_SHA256", fig.stock_digest(program))
    built = fig.build(program)
    at, end = (address - fig.PROGRAM_BASE for address in fig.BLOCK)
    assert built[at:end] == fig.block()
    assert (built[:at], built[end:]) == (program[:at], program[end:])


def test_the_pack_data() -> None:
    """Literals from the EXP-0068 change table: the tests below use the names."""
    assert (fig.ENTRIES, fig.CLASSIC, fig.STOCK_ENTRY) == (0x27AC, 192, 35)
    assert fig.DIM_SUIT == (0xA5A9, 0x9927, 0x90E5, 0x8883, 0x8043)
    assert fig.REDS == (0x801F, 0x801A, 0x8015, 0x8010, 0x800A)


def test_patch_cont(monkeypatch: pytest.MonkeyPatch) -> None:
    pack = bytearray(b"\xff" * 0x6000)
    own = fig.ENTRIES + 32 * fig.STOCK_ENTRY
    pack[own : own + 32] = bytes(range(32))
    with pytest.raises(ValueError, match="not stock"):
        fig.patch_cont(bytes(pack))
    monkeypatch.setattr(fig, "PACK_SHA256", hashlib.sha256(pack).hexdigest())
    out = bytearray(fig.patch_cont(bytes(pack)))
    at = fig.ENTRIES + 32 * fig.CLASSIC
    suit = struct.pack(">5H", *fig.DIM_SUIT)
    assert out[at : at + 32] == bytes(range(16)) + suit + bytes(range(26, 32))
    assert out[at + 48 : at + 58] == struct.pack(">5H", *fig.REDS)
    out[at : at + 64] = b"\xff" * 64
    assert out == pack
    pack[at] = 0
    monkeypatch.setattr(fig, "PACK_SHA256", hashlib.sha256(pack).hexdigest())
    with pytest.raises(ValueError, match="not free"):
        fig.patch_cont(bytes(pack))
