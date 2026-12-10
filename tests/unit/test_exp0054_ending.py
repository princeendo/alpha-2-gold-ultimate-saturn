"""Synthetic checks for Cammy's ending builder (CAM-006, EXP-0054)."""

import struct
from importlib import import_module

import pytest

ending = import_module("research.experiments.EXP-0054.ending")
plane = import_module("research.experiments.EXP-0053.plane")
layout = import_module("research.experiments.EXP-0053.layout")

BASE = ending.PROGRAM_BASE


def program_with_tables() -> bytearray:
    """A zero 0.BIN with the five tables filled and their six literals set."""
    data = bytearray(0x48000)
    for table, size, literals in ending.TABLES:
        for i in range(ending.STOCK_ENTRIES):
            value = table + i if size == 4 else 0x20 + i
            data[table - BASE + size * i : table - BASE + size * (i + 1)] = (
                value.to_bytes(size, "big")
            )
        for literal in literals:
            data[literal - BASE : literal - BASE + 4] = table.to_bytes(4, "big")
    for literal, stock in (
        (ending.LOADER_LITERAL, 0x0600BFE4),
        (ending.FADE_IN_LITERAL, 0x0600B9C4),
    ):
        data[literal - BASE : literal - BASE + 4] = stock.to_bytes(4, "big")
    return data


def test_lines_are_stock_width() -> None:
    assert ending.line_bytes("Her recovered memories.") == (
        b"Her recovered memories.".ljust(36) + b"\0\xff\xff\xff"
    )
    with pytest.raises(ValueError):
        ending.line_bytes("x" * 37)
    for scene in ending.SCENES:
        for message in scene:
            assert 1 <= len(message) <= 2
            for text in message:
                ending.line_bytes(text)


def test_cells_decode_through_the_plane_reader() -> None:
    pixels = [(x * 3 + y * 5) % 15 + 1 for y in range(16) for x in range(16)]
    vram = bytearray(0x80000)
    cell = 0x28C80 // 0x20
    vram[cell * 0x20 : cell * 0x20 + 128] = ending.cells(pixels)
    px, py = 96, 800
    vram[ending.entry_address(px, py) : ending.entry_address(px, py) + 4] = struct.pack(
        ">HH", 0x21, cell
    )
    assert plane.entry_address(px, py) == ending.entry_address(px, py)
    for y in range(16):
        for x in range(16):
            assert (
                plane.pixel(bytes(vram), px + x, py + y)
                == 0x21 * 16 + pixels[y * 16 + x]
            )


def test_pack_split_join_round_trip() -> None:
    program = program_with_tables()
    sizes = (0x900, 0x1000, 0x40)
    entry = 0x06045B30
    program[
        ending.TRANSFERS - BASE + 4 * ending.BISON : ending.TRANSFERS
        - BASE
        + 4 * ending.BISON
        + 4
    ] = entry.to_bytes(4, "big")
    for i, size in enumerate(sizes):
        destination = 0x25E00000 + i | (0x80000000 if i == len(sizes) - 1 else 0)
        struct.pack_into(">II", program, entry - BASE + 8 * i, size, destination)
    chunks = [(0, bytes([i + 1]) * s) for i, s in enumerate(sizes)]
    pack, transfers = ending.join_pack(chunks)
    assert len(pack) % 2048 == 0
    split = ending.split_pack(bytes(program), pack, ending.BISON)
    assert [d for _, d in split] == [d for _, d in chunks]
    assert transfers[:8] == struct.pack(">II", 0x900, 0)


def test_tables_get_a_31st_entry_and_literals_move() -> None:
    program = bytes(program_with_tables())
    tables = {
        table: 0x06080460 + 0x100 * i for i, (table, _, _) in enumerate(ending.TABLES)
    }
    patched = ending.patch_program(program, tables)
    for table, _, literals in ending.TABLES:
        for literal in literals:
            assert ending.u32(patched, literal, BASE) == tables[table]
    assert ending.u32(patched, ending.LOADER_LITERAL, BASE) == ending.LOADER
    assert ending.u32(patched, ending.FADE_IN_LITERAL, BASE) == ending.FADE_IN
    extended = ending.extend_table(program, ending.SOUNDS, 2, 0x2E)
    assert len(extended) == 62 and extended[-2:] == b"\x00\x2e"
    with pytest.raises(ValueError):
        ending.patch_program(patched, tables)  # literals no longer stock


def test_layout_record_encoding_round_trips() -> None:
    blob = bytearray(0x400)
    record, place = layout.encode(
        layout.ENDING_BASE + 0x300, 1, [0] * 84, 12, 7, -176, 0
    )
    blob[: len(record)] = record
    blob[0x300 : 0x300 + len(place)] = place
    tiles = layout.tiles(bytes(blob), layout.ENDING_BASE)
    places = layout.placement(bytes(blob), layout.ENDING_BASE, len(tiles))
    assert places == [(-176 + 16 * c, 16 * r) for r in range(7) for c in range(12)]


def test_step0_writes_priorities_and_skips_the_spawn() -> None:
    size = ending.ROUTINE_END - ending.ENDING_BASE
    data = bytearray(size)
    at = ending.STEP0_PATCH - ending.ENDING_BASE
    lit = ending.STEP0_LITERAL - ending.ENDING_BASE
    data[at : at + len(ending.STEP0_STOCK)] = ending.STEP0_STOCK
    data[lit : lit + 4] = (0x0601C13A).to_bytes(4, "big")
    code = ending.routine_copy(bytes(data), {})
    at -= ending.ROUTINE - ending.ENDING_BASE
    lit -= ending.ROUTINE - ending.ENDING_BASE
    assert code[at : at + 12] == ending.STEP0_CODE
    assert code[lit : lit + 4] == b"\x02\x03\x07\x04"
    # mov.l @(disp,PC) at STEP0_PATCH + 2 reaches the literal slot.
    pc = ending.STEP0_PATCH + 2
    assert (pc & ~3) + 4 + 4 * 0x23 == ending.STEP0_LITERAL
    # bra at +10 lands on the step epilogue 0x06069A2C.
    assert ending.STEP0_PATCH + 10 + 4 + 2 * 5 == 0x06069A2C
    with pytest.raises(ValueError):
        ending.routine_copy(bytes(size), {})


def test_panel_banks_avoid_animated_and_nbg1_banks() -> None:
    assert ending.PANEL_PALETTES >= 20
    assert not set(ending.FREE_BANKS) & (ending.ANIMATED | {0x40, 0x41, 0x42})
    assert all(0x20 <= b < 0x80 for b in ending.FREE_BANKS)
