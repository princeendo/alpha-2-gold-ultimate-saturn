"""Synthetic checks of the EXP-0046 (CAM-012) fighter-ID scanner."""

from collections.abc import Iterable
from importlib import import_module
from typing import Any

scan_id = import_module("research.experiments.EXP-0046.scan_id")
BASE = scan_id.BASE


def program(words: dict[int, int], size: int = 0x200) -> bytes:
    """A blank 0.BIN image with 16-bit words at BASE-relative offsets."""
    data = bytearray(size)
    for offset, value in words.items():
        data[offset : offset + 2] = value.to_bytes(2, "big")
    return bytes(data)


def put_longs(data: bytes, offset: int, values: list[int]) -> bytes:
    out = bytearray(data)
    for index, value in enumerate(values):
        out[offset + 4 * index : offset + 4 * index + 4] = value.to_bytes(4, "big")
    return bytes(out)


def pointer_table(count: int) -> list[int]:
    values = [0x06020000 + 0x10 * i for i in range(count)]
    values[0x18] = values[0x0A]  # the alternate shares its base's entry
    return values


def long_table_program(count: int, *extra: tuple[int, int]) -> bytes:
    # 0x00: mov.l @(disp=1,PC),r1 -> literal at ((0x00 + 4) & ~3) + 4 = 0x08.
    # 0x02: mov.l @(r0,r1),r2 (0x021E), an indexed read through the literal.
    words = {0x00: 0xD101, 0x02: 0x021E, 0x08: 0x0600, 0x0A: 0x8040}
    words.update(dict(extra))
    return put_longs(program(words), 0x40, pointer_table(count))


def table(tables: Iterable[Any], base: int, size: int) -> Any:
    found = [t for t in tables if t.base == base and t.size == size]
    assert len(found) == 1, found
    return found[0]


def test_long_pointer_table_is_found_with_its_reader() -> None:
    tables = scan_id.find_tables(long_table_program(0x20))
    hit = table(tables, BASE + 0x40, 4)
    assert hit.count == 0x20
    assert hit.refs == [BASE]
    assert hit.indexed
    assert not hit.code
    assert hit.entry(0x0A) == hit.entry(0x18) == 0x060200A0
    assert not hit.differs
    assert hit.entry(0x1F) == 0x060201F0
    assert hit.entry(0x20) is None


def test_differing_alternate_entry_is_flagged() -> None:
    data = bytearray(long_table_program(0x20))
    data[0x40 + 4 * 0x18 + 3] = 0x77
    hit = table(scan_id.find_tables(bytes(data)), BASE + 0x40, 4)
    assert hit.differs


def test_run_stops_at_next_referenced_address() -> None:
    # A second literal (0x0C) names BASE + 0x80, sixteen longs into the run.
    data = long_table_program(0x20, (0x04, 0xD201), (0x0C, 0x0600), (0x0E, 0x8080))
    tables = scan_id.find_tables(data)
    assert not [t for t in tables if t.base == BASE + 0x40 and t.size == 4]


def test_short_run_is_not_a_table() -> None:
    data = bytearray(long_table_program(0x20))
    data[0x40 + 4 * 0x10 : 0x40 + 4 * 0x10 + 4] = (0x12345678).to_bytes(4, "big")
    tables = scan_id.find_tables(bytes(data))
    assert not [t for t in tables if t.base == BASE + 0x40 and t.size == 4]


def test_literal_called_with_jsr_is_labelled_code() -> None:
    # 0x02: jsr @r1 (0x410B) instead of an indexed read.
    data = long_table_program(0x20, (0x02, 0x410B))
    hit = table(scan_id.find_tables(data), BASE + 0x40, 4)
    assert hit.code
    assert not hit.indexed


def test_byte_table_of_ids() -> None:
    # Base ID of each ID 00-1F: 12-1C map to their bases, 1D-1F to themselves.
    ids = [*range(0x12), 0x04, 0x11, 0x14, 0x10, 0x0F, 0x00, 0x0A, 0x0B]
    ids += [0x01, 0x00, 0x04, 0x1D, 0x1E, 0x1F]
    data = bytearray(program({0x00: 0xD101, 0x02: 0x031C, 0x08: 0x0600, 0x0A: 0x8040}))
    data[0x40 : 0x40 + len(ids)] = bytes(ids)
    data[0x40 + len(ids)] = 0x99  # outside the byte class: ends the run
    hit = table(scan_id.find_tables(bytes(data)), BASE + 0x40, 1)
    assert hit.count == len(ids) == 0x20
    assert hit.entry(0x18) == 0x0A
    assert hit.entry(0x0A) == 0x0A


def test_disp_load_adds_a_shifted_base() -> None:
    # 0x02: mov.l @(disp=2,r1),r3 (0x5312) reads from literal + 8.
    data = long_table_program(0x20, (0x02, 0x5312))
    tables = scan_id.find_tables(data)
    assert table(tables, BASE + 0x48, 4).refs == [BASE]


def test_disp_base_does_not_cut_the_literal_table_short() -> None:
    # Final review: a displacement read must not end the table its literal
    # names. 0x04 is an indexed read through r1, so base + 0x40 is a table.
    data = long_table_program(0x20, (0x02, 0x5312), (0x04, 0x021E))
    tables = scan_id.find_tables(data)
    assert table(tables, BASE + 0x40, 4).count == 0x20


def id_program(*words: tuple[int, int]) -> bytes:
    # 0x00: mov.w @(disp=0x20,PC),r0 -> literal at 0x00 + 4 + 0x40 = 0x44.
    # 0x02: mov.b @(r0,r14),r3 (0x03EC), the fighter byte read.
    base = {0x00: 0x9020, 0x02: 0x03EC, 0x44: 0x00A2}
    base.update(dict(words))
    return program(base)


def test_cmp_eq_after_a2_read_is_found() -> None:
    data = id_program((0x04, 0x6033), (0x06, 0x8818))
    hits = scan_id.id_compares(data)
    assert [(h.anchor, h.pc, h.kind, h.imm) for h in hits] == [
        (BASE, BASE + 6, "cmp/eq", 0x18)
    ]


def test_mov_imm_after_a2_read_is_found_with_register() -> None:
    data = id_program((0x04, 0xE11E))
    hits = scan_id.id_compares(data)
    assert [(h.pc, h.kind, h.imm, h.reg) for h in hits] == [(BASE + 4, "mov", 0x1E, 1)]


def test_imm_outside_range_and_window_are_ignored() -> None:
    data = id_program((0x04, 0x8805), (0x06, 0xE211), (0x30, 0x8818))
    assert scan_id.id_compares(data, window=12) == []


def test_scan_stops_after_rts_delay_slot() -> None:
    data = id_program((0x04, 0x000B), (0x06, 0x0009), (0x08, 0x8818))
    assert scan_id.id_compares(data) == []


def test_absolute_roster_byte_is_an_anchor() -> None:
    # 0x00: mov.l @(disp=1,PC),r1 -> literal at 0x08 = 0x0604FA26 (P2).
    data = program(
        {0x00: 0xD101, 0x02: 0x6210, 0x04: 0xE314, 0x08: 0x0604, 0x0A: 0xFA26}
    )
    hits = scan_id.id_compares(data)
    assert [(h.anchor, h.anchor_value, h.pc, h.imm) for h in hits] == [
        (BASE, 0x0604FA26, BASE + 4, 0x14)
    ]
