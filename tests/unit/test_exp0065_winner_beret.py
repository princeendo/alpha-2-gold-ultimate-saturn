"""Synthetic checks for the CAM-027 WINNER-screen beret (EXP-0065)."""

import itertools
import struct
from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu, poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
win = import_module("research.experiments.EXP-0065.winner_beret")

LO, HI = win.A[0], 0x0602AB34  # the two blocks and the literals they read
SLOT = 0x0604F584
TABLE, OFFSETS = 0x060437A0, 0x0604F1AC
COPY = 0x0601B500  # bank copy (r10)


def code() -> bytes:
    image = bytearray(b"\x00\x09" * ((HI - LO) // 2))
    for lo, new in win.blocks():
        image[lo - LO : lo - LO + len(new)] = new
    for address, fmt, value in (
        (win.WORD_A2, ">H", 0xA2),
        (win.WORD_CC, ">H", 0xCC),
        (win.LONG_VRAM, ">I", 0x05C74F84),
        (win.LONG_RAM, ">I", 0x002F1A4C),
    ):
        struct.pack_into(fmt, image, address - LO, value)
    return bytes(image)


def run(
    entry: int,
    fighter: int,
    variant: int,
    mark: int = 0,
    offset: int = 0x600,
    group: int = 6,
    base: int = 0xB,
) -> tuple[int, list[tuple[int, int, int]]]:
    memory: dict[int, int] = {}
    poke(memory, SLOT + 0xA2, bytes([fighter]))
    poke(memory, SLOT + 0xCC, bytes([variant]))
    poke(memory, SLOT + 0x11F, bytes([mark]))
    poke(memory, OFFSETS + 2 * fighter, struct.pack(">H", offset))
    cpu = Cpu(code(), LO, memory)
    copies: list[tuple[int, int, int]] = []

    def copy(c: Cpu) -> None:  # Record the call, then clobber r0-r7 as a callee may.
        copies.append((c.r[4], c.r[5], c.r[6]))
        c.r[0:8] = [0xDEAD0000 + i for i in range(8)]

    cpu.stubs[COPY] = copy
    cpu.r[15] = 0x060FFF00
    cpu.r[4], cpu.r[6], cpu.r[13] = TABLE, OFFSETS, SLOT
    cpu.r[5] = fighter * 0x120  # set before both entries (0x0602A9CE..DE)
    cpu.r[10], cpu.r[11], cpu.r[12] = COPY, group, base
    cpu.r[8], cpu.r[14] = 0x8888, 0xEEEE
    kept = [cpu.r[n] for n in (8, 10, 11, 12, 13, 14, 15)]
    assert cpu.run(entry, stops={win.RESUME}, limit=200) == win.RESUME
    # The stock code after RESUME and the epilogue need these intact.
    assert [cpu.r[n] for n in (8, 10, 11, 12, 13, 14, 15)] == kept
    assert cpu.stack == {}
    return cpu.r[9], copies


@pytest.mark.parametrize(
    "entry, base", [(win.A[0], 0x05C74F84), (win.B[0], 0x002F1A4C)]
)
@pytest.mark.parametrize("fighter, variant", [(0x00, 0), (0x0A, 1), (0x17, 2)])
def test_low_ids_keep_the_stock_source(
    entry: int, base: int, fighter: int, variant: int
) -> None:
    source, copies = run(entry, fighter, variant)
    stock = base + (((variant * 48 + fighter * 0x120) & 0xFFFF) << 1)
    assert source == stock
    assert copies == []


@pytest.mark.parametrize("entry", [win.A[0], win.B[0]])
@pytest.mark.parametrize("fighter", [0x18, 0x1D])
def test_other_high_ids_keep_the_stock_source(entry: int, fighter: int) -> None:
    source, copies = run(entry, fighter, 1, mark=1, offset=0x0240)
    assert source == TABLE + ((0x0240 + 0x60) & 0xFFFE)
    assert copies == []


@pytest.mark.parametrize("entry", [win.A[0], win.B[0]])
@pytest.mark.parametrize("variant", [0, 1])
def test_plain_cammy_fills_both_new_banks_from_her_bank_1(
    entry: int, variant: int
) -> None:
    source, copies = run(entry, 0x1E, variant)
    stock = win.STOCK_TABLE + variant * 0x60
    assert source == stock
    assert copies == [(stock + 0x20, 6, 0xF), (stock + 0x20, 6, 0xE)]


@pytest.mark.parametrize("variant", [0, 1])
def test_classic_cammy_reads_the_classic_blocks(variant: int) -> None:
    source, copies = run(win.B[0], 0x1E, variant, mark=1)
    stock = win.STOCK_TABLE + variant * 0x60
    assert source == win.BLOB + variant * 0x60
    beret = win.BLOB + variant * 0x60 + win.BERET_BLOCK
    assert copies == [(stock + 0x20, 6, 0xF), (beret, 6, 0xE)]


@pytest.mark.parametrize("variant", [0, 1])
def test_classic_cammy_on_the_vram_entry_keeps_the_stock_colours(variant: int) -> None:
    """The VRAM-mode (CPU winner, 0x0604630D, challenger) entry keeps stock colours."""
    assert run(win.A[0], 0x1E, variant, mark=1) == run(win.A[0], 0x1E, variant)


@pytest.mark.parametrize("entry, mark", [(win.A[0], 0), (win.B[0], 0), (win.B[0], 1)])
def test_a_p2_winner_takes_the_hook_banks_from_its_group_and_base(
    entry: int, mark: int
) -> None:
    """P2 copies to group 7, base 0: the hook's banks are 0x73 and 0x74."""
    p1 = run(entry, 0x1E, 0, mark=mark)
    p2 = run(entry, 0x1E, 0, mark=mark, group=7, base=0)
    assert p2[0] == p1[0]
    assert p2[1] == [(source, 7, bank - 0xB) for source, _, bank in p1[1]]


def test_blocks_fill_their_ranges_exactly() -> None:
    for (lo, new), (start, end) in zip(win.blocks(), (win.A, win.B), strict=True):
        assert lo == start and len(new) == end - start


def test_build_refuses_other_bytes() -> None:
    with pytest.raises(ValueError):
        win.build(bytes(0x40000))


def test_build_writes_only_the_two_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    program = bytes(range(256)) * 0x400
    monkeypatch.setattr(win, "STOCK_SHA256", win.stock_digest(program))
    built = win.build(program)
    allowed = set()
    for lo, new in win.blocks():
        at = lo - win.PROGRAM_BASE
        allowed |= set(range(at, at + len(new)))
        assert built[at : at + len(new)] == new
    assert {i for i in range(len(program)) if built[i] != program[i]} <= allowed


def synthetic_program() -> bytes:
    program = bytearray(0x40000)
    at = win.STOCK_TABLE - win.PROGRAM_BASE
    struct.pack_into(">96H", program, at, *range(0x8000, 0x8000 + 96))
    return bytes(program)


def test_classic_blob_recolours_only_sweater_collar_and_beret() -> None:
    blob = win.classic_blob(synthetic_program())
    assert len(blob) == win.BLOB_SIZE
    sel = import_module("research.experiments.EXP-0056.select_cue")
    for v in range(2):
        stock = list(range(0x8000 + v * 48, 0x8000 + v * 48 + 48))
        words = list(struct.unpack_from(">48H", blob, v * 0x60))
        assert words[:10] == stock[:10] and words[10:16] == list(sel.SWEATER)
        assert words[16:25] == stock[16:25] and words[25:32] == list(sel.COLLAR)
        assert words[32:] == stock[32:]
        beret = list(struct.unpack_from(">16H", blob, v * 0x60 + win.BERET_BLOCK))
        assert beret == stock[16:25] + list(sel.BERET)


def test_classic_blocks_do_not_overlap() -> None:
    spans = [(v * 0x60, v * 0x60 + 0x60) for v in range(2)]
    spans += [
        (v * 0x60 + win.BERET_BLOCK, v * 0x60 + win.BERET_BLOCK + 0x20)
        for v in range(2)
    ]
    spans.sort()
    assert all(a[1] <= b[0] for a, b in itertools.pairwise(spans))
    assert spans[-1][1] <= win.BLOB_SIZE
    assert win.BLOB_OFFSET + win.BLOB_SIZE <= win.DATA_SIZE
    assert (win.STOCK_TABLE + win.DELTA) & 0xFFFFFFFF == win.BLOB


def test_patch_pack_places_the_blob_and_refuses_used_bytes() -> None:
    program = synthetic_program()
    pack = bytes(0x1000)
    out = win.patch_pack(pack, program)
    at = len(pack) - win.DATA_SIZE + win.BLOB_OFFSET
    assert out[at : at + win.BLOB_SIZE] == win.classic_blob(program)
    assert (
        out[:at] == pack[:at]
        and out[at + win.BLOB_SIZE :] == pack[at + win.BLOB_SIZE :]
    )
    with pytest.raises(ValueError):
        win.patch_pack(out, program)


def test_winner_cells_moves_only_beret_and_eye_cells() -> None:
    cells = [(i, i, 3, bytes([i])) for i in range(20)]
    moved = win.winner_cells(cells)
    for i, (cell, new) in enumerate(zip(cells, moved, strict=True)):
        want = 5 if i in win.BERET_CELLS else 6 if i in win.EYE_CELLS else 3
        assert new == (*cell[:2], want, cell[3])
    cells[0] = (0, 0, 2, b"")
    with pytest.raises(ValueError):
        win.winner_cells(cells)


@pytest.mark.parametrize("at", [0x06043DA0, 0x06043E5F, 0x0604F1E8, 0x0604F1E9])
def test_build_refuses_changed_cammy_colours_or_offset(
    monkeypatch: pytest.MonkeyPatch, at: int
) -> None:
    program = bytearray(range(256)) * 0x500
    monkeypatch.setattr(win, "STOCK_SHA256", win.stock_digest(bytes(program)))
    program[at - win.PROGRAM_BASE] ^= 1
    with pytest.raises(ValueError, match="not stock"):
        win.build(bytes(program))
