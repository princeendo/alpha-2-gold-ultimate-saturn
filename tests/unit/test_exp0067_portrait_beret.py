"""Synthetic checks for the VS-screen and exchange beret (EXP-0067)."""

import hashlib
import struct
from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu, poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
face = import_module("research.experiments.EXP-0067.portrait_beret")

STATE, SLOT = 0x0604F384, 0x0604F584
HUMAN, OPPONENT = 0x06063C74, 0x06063C78  # source pointers
BANK_COPY = 0x0601B500
VRAM, TABLE, OFFSETS = 0x05C44000, 0x060437A0, 0x0604F1AC
KEPT = (8, 9, 10, 12, 13, 14, 15)


def clobber(cpu: Cpu, first: int = 0) -> None:
    cpu.r[first:8] = [0xDEAD0000 + i for i in range(first, 8)]


def image(
    span: tuple[int, int], code: bytes, pool: dict[int, tuple[str, int]]
) -> bytes:
    out = bytearray(b"\x00\x09" * ((max([span[1], *pool]) + 4 - span[0]) // 2))
    out[: len(code)] = code
    for address, (fmt, value) in pool.items():
        struct.pack_into(fmt, out, address - span[0], value)
    return bytes(out)


def demo(fighter: int, mark: int, slot: int = SLOT) -> list[tuple[int, int, int]]:
    memory: dict[int, int] = {}
    poke(memory, STATE + 0x78, struct.pack(">I", slot))
    poke(memory, slot + 0xA2, bytes([fighter]))
    poke(memory, slot + 0x11F, bytes([mark]))
    poke(memory, HUMAN, struct.pack(">I", 0x06073160))
    code = image(face.DEMO, face.demo_block(), {face.DEMO_A2: (">H", 0xA2)})
    cpu = Cpu(code, face.DEMO[0], memory)
    copies: list[tuple[int, int, int]] = []

    def copy(c: Cpu) -> None:
        for address, value in c.stores.items():  # Let the code read its stores.
            poke(memory, address, value.to_bytes(4, "big"))
        copies.append((c.r[4], c.r[5], c.r[6]))
        source = c.r[4]
        clobber(c)
        c.r[4] = source + 32

    cpu.stubs[BANK_COPY] = copy
    cpu.r[1], cpu.r[8], cpu.r[10], cpu.r[13] = 0x06073340, BANK_COPY, HUMAN, OPPONENT
    cpu.r[9], cpu.r[12], cpu.r[14], cpu.r[15] = 0x9999, 0xCCCC, STATE, 0x060FFF00
    kept = [cpu.r[n] for n in KEPT]
    assert cpu.run(face.DEMO[0], {face.DEMO_END}, limit=300) == face.DEMO_END
    assert [cpu.r[n] for n in KEPT] == kept
    return copies


def six(human: int) -> list[tuple[int, int, int]]:
    return [(human + 32 * i, 7, 5 + i) for i in range(3)] + [
        (0x06073340 + 32 * i, 7, 8 + i) for i in range(3)
    ]


@pytest.mark.parametrize("slot", [SLOT, SLOT + 0x400])
@pytest.mark.parametrize("fighter, mark", [(0x00, 1), (0x0A, 0), (0x1D, 1)])
def test_exchange_copies_are_stock_for_others(
    fighter: int, mark: int, slot: int
) -> None:
    assert demo(fighter, mark, slot) == six(0x06073160)


@pytest.mark.parametrize("slot", [SLOT, SLOT + 0x400])
def test_exchange_gives_cammy_a_beret_bank(slot: int) -> None:
    assert demo(0x1E, 0, slot) == [(0x06073180, 7, 15), *six(0x06073160)]
    classic = 0x06073160 + face.DEMO_BLOB
    beret = classic + face.win.BERET_BLOCK
    assert demo(0x1E, 1, slot) == [(beret, 7, 15), *six(classic)]


def versus(fighter: int, mark: int, bank: int) -> list[tuple[int, int, int]]:
    memory: dict[int, int] = {}
    poke(memory, SLOT + 0xA2, bytes([fighter]))
    poke(memory, SLOT + 0x11F, bytes([mark]))
    poke(memory, OFFSETS + 2 * fighter, struct.pack(">H", 0x60 * (fighter & 31)))
    pool = {
        face.VS_A2: (">H", 0xA2),
        face.LONG_OFFSETS: (">I", OFFSETS),
        face.LONG_TABLE: (">I", TABLE),
        face.LONG_BLOB: (">I", face.BLOB),
        face.LONG_VRAM: (">I", VRAM),
        face.LONG_COPY: (">I", face.COPY),
    }
    cpu = Cpu(image(face.VS, face.vs_block(), pool), face.VS[0], memory)
    copies: list[tuple[int, int, int]] = []

    def copy(c: Cpu) -> None:
        assert c.r[4] == SLOT
        copies.append((c.r[6], c.r[5], c.r[7]))
        clobber(c)

    cpu.stubs[face.COPY] = copy
    cpu.r[12], cpu.r[13], cpu.r[15] = bank, SLOT, 0x060FFF00
    assert cpu.run(face.VS[0], {face.VS[1]}, limit=200) == face.VS[1]
    assert (cpu.r[12], cpu.r[13], cpu.r[15]) == (bank, SLOT, 0x060FFF00)
    return copies


@pytest.mark.parametrize("bank", [0x0605496C, 0x06054A0C])
def test_versus_sources(bank: int) -> None:
    for mark in (0, 1):
        assert versus(0x00, mark, bank) == [(VRAM, 0x00, bank + 64)]
        assert versus(0x17, mark, bank) == [(VRAM, 0x17, bank + 64)]
        for fighter in (0x18, 0x1D, 0x1F):
            table = TABLE + 0x60 * fighter
            assert versus(fighter, mark, bank) == [(table, 0, bank + 64)]
    table = TABLE + 0x60 * 0x1E
    assert versus(0x1E, 0, bank) == [(table + 32, 0, bank), (table, 0, bank + 64)]
    assert versus(0x1E, 1, bank) == [
        (face.BLOB + face.win.BERET_BLOCK, 0, bank),
        (face.BLOB, 0, bank + 64),
    ]


def synthetic_program() -> bytes:
    program = bytearray(0x50000)
    at = face.win.STOCK_TABLE - face.PROGRAM_BASE
    struct.pack_into(">96H", program, at, *range(0x8000, 0x8060))
    return bytes(program)


def test_build_changes_only_its_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    program = synthetic_program()
    with pytest.raises(ValueError):
        face.build(program)
    monkeypatch.setattr(face, "STOCK_SHA256", face.stock_digest(program))
    built = bytearray(face.build(program))
    for lo, new in face.blocks():
        at = lo - face.PROGRAM_BASE
        assert built[at : at + len(new)] == new
        built[at : at + len(new)] = program[at : at + len(new)]
    assert built == program


def test_the_pack_data() -> None:
    """Literals from the EXP-0067 change table: the tests below use the names."""
    assert (face.RECORD, face.BLOB) == (0x24114, 0x05C5AEB0)
    assert face.RUN.hex() == "06550003000a"
    assert face.NEW_RUN.hex() == "06550000000a"  # palette 0 for the first 11 cells
    assert (face.CHUNK, face.CHUNK_VRAM) == (0xD800, 0x05C44000)


def test_the_program_addresses() -> None:
    """Literals from the EXP-0067 change table and the stock pools."""
    assert (face.DEMO, face.DEMO_END) == ((0x0602486A, 0x060248B8), 0x060248F2)
    assert face.VS == (0x0602ABC8, 0x0602AC1A)
    assert (face.DEMO_A2, face.VS_A2) == (0x060248BC, 0x0602AC62)
    assert (face.LONG_OFFSETS, face.LONG_TABLE) == (0x0602AC6C, 0x0602AC70)
    assert (face.LONG_BLOB, face.LONG_VRAM) == (0x0602AC74, 0x0602AC78)
    assert (face.LONG_COPY, face.COPY) == (0x0602AC7C, 0x0602A480)


def test_the_classic_colours() -> None:
    """The portrait's three ramps as mocked up and seen on screen (EXP-0056)."""
    cue = import_module("research.experiments.EXP-0056.select_cue")
    ramps = [
        b"".join(w.to_bytes(2, "big") for w in r).hex(" ", 2)
        for r in (cue.SWEATER, cue.COLLAR, cue.BERET)
    ]
    assert ramps == [
        "8108 8d68 99ea aa6e b6d2 c735",
        "8108 8d68 95c9 a22c ae8f bad2 c735",
        "800a 800e 8012 8015 8018 801c 801f",
    ]


def test_patch_stdemo(monkeypatch: pytest.MonkeyPatch) -> None:
    pack = bytearray(0x25000)
    pack[face.RECORD + 8 : face.RECORD + 14] = face.RUN
    at = face.BLOB - face.CHUNK_VRAM + face.CHUNK
    assert at % 4 == 0 and at + face.win.BLOB_SIZE <= 0x24800  # inside chunk 4
    pack[at : at + face.win.BLOB_SIZE] = b"\xff" * face.win.BLOB_SIZE
    program = synthetic_program()
    with pytest.raises(ValueError, match="not stock"):
        face.patch_stdemo(bytes(pack), program)
    monkeypatch.setattr(face, "PACK_SHA256", hashlib.sha256(pack).hexdigest())
    out = bytearray(face.patch_stdemo(bytes(pack), program))
    assert out[at : at + face.win.BLOB_SIZE] == face.win.classic_blob(program)
    assert out[face.RECORD + 8 : face.RECORD + 14] == face.NEW_RUN
    out[face.RECORD + 8 : face.RECORD + 14] = face.RUN
    out[at : at + face.win.BLOB_SIZE] = b"\xff" * face.win.BLOB_SIZE
    assert out == pack


def test_demo_cells_moves_the_first_run() -> None:
    cells = [(i, 0, 3, bytes([i])) for i in range(20)]
    cropped = [(i, 0, 1, bytes([i])) for i in (0, 10, 11, 15)]
    moved = face.demo_cells(cropped, cells)
    assert [p for _, _, p, _ in moved] == [face.DEMO_PALETTE] * 2 + [1, 1]
    with pytest.raises(ValueError):
        face.demo_cells([(0, 0, 2, bytes([0]))], cells)


def test_demo_colours_follow_two_plain_variants() -> None:
    human = bytes(range(0x60)) * 6
    pack = b"\xee" * 64 + human + b"\xdd" * 64
    blob = face.win.classic_blob(synthetic_program())
    out = face.demo_colours(pack, human, synthetic_program())
    end = face.DEMO_BLOB + len(blob)
    want = human[: face.DEMO_BLOB] + blob + human[end:]
    assert out == b"\xee" * 64 + want + b"\xdd" * 64
    with pytest.raises(ValueError):
        face.demo_colours(pack + human, human, synthetic_program())
