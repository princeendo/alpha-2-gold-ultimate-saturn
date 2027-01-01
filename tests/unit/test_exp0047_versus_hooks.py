"""Synthetic checks for CAM-014 Task 4b versus_hooks.py (EXP-0047)."""

from importlib import import_module

import pytest

vh = import_module("research.experiments.EXP-0047.versus_hooks")

STOCK_ROW = bytes.fromhex("9E9EFFFF")  # 0.BIN 0x06047B8C, the CAMMY row (0x12)
RYU_ROW = bytes.fromhex("001B17FF")
GEN_ROW = bytes.fromhex("9191FFFF")


def walk(row: bytes, presses: int, hook: bool) -> list[tuple[int, int, int]]:
    """(ID, mark, count) after 0..presses Start presses on one row."""
    count, out = 0, []
    for press in range(presses + 1):
        stored, count, _sound = vh.select_form(row, count, pressed=press > 0)
        fighter, mark = vh.join(stored) if hook else (stored, 0)
        out.append((fighter, mark, count))
    return out


def test_stock_cammy_row_ignores_presses() -> None:
    assert walk(STOCK_ROW, 3, hook=False) == [(0x1E, 0, 0)] * 4


def test_stock_ryu_row_steps_forms_and_wraps() -> None:
    ids = [i for i, _m, _c in walk(RYU_ROW, 4, hook=False)]
    assert ids == [0x00, 0x1B, 0x17, 0x00, 0x1B]


def test_stock_gen_row_bit7_resets_count() -> None:
    assert walk(GEN_ROW, 2, hook=False) == [(0x11, 0, 0)] * 3


def test_new_cammy_row_toggles_alpha_and_classic() -> None:
    got = walk(vh.CAMMY_ROW_NEW, 4, hook=True)
    assert got == [
        (0x1E, 0, 0),
        (0x1E, 1, 1),
        (0x1E, 0, 0),
        (0x1E, 1, 1),
        (0x1E, 0, 0),
    ]


def test_join_passes_other_ids_with_mark_zero() -> None:
    for fighter in range(0x1F):
        assert vh.join(fighter) == (fighter, 0)
    assert vh.join(vh.CLASSIC) == (0x1E, 1)


def test_classic_value_is_free() -> None:
    assert vh.CLASSIC & 0x80 == 0  # a plain entry: stored, count kept, sound
    assert vh.CLASSIC > 0x21  # no fighter ID uses it


def test_press_sound_only_for_plain_and_ff_entries() -> None:
    # Stock: a press on a bit-7 entry is silent; a form press plays sound 2.
    assert vh.select_form(STOCK_ROW, 0, pressed=True)[2] is False
    assert vh.select_form(RYU_ROW, 0, pressed=True)[2] is True
    assert vh.select_form(vh.CAMMY_ROW_NEW, 0, pressed=True)[2] is True
    assert vh.select_form(vh.CAMMY_ROW_NEW, 1, pressed=True)[2] is True  # FF


def test_assembled_hooks_fit() -> None:
    if not (vh.ASM_DIR / "asm.py").exists():
        pytest.skip("needs the Night Warriors Deluxe assembler")
    join = vh.join_code()
    cave = vh.cave_code()
    assert len(join) == vh.JOIN_END - vh.JOIN
    assert len(cave) <= vh.CAVE_END - vh.CAVE + 1
    assert join[6:10] == vh.CAVE.to_bytes(4, "big")  # literal at 0x060155D8
    assert cave[-4:] == vh.RESUME.to_bytes(4, "big")


# Golden bytes (EXP-0047 Part 4b; reviewed against the disassembly).
V2_HEX = "D301432BE0510600B9A404EC6CF66DF627788D036EF6D308432BE502000B0009"
V3_HEX = "400001ECE25E312002298B00E11E0E14707D0E24D101412B70820009060155DC"


def test_v1_and_v1b_rows() -> None:
    assert vh.CAMMY_ROW == 0x06047B8C
    assert vh.ALT_CAMMY_ROW == 0x06047BD8  # 0x06047B90 + 4 * 0x12
    assert bytes.fromhex("1E5EFFFF") == vh.CAMMY_ROW_NEW
    assert bytes.fromhex("9E9EFFFF") == vh.CAMMY_ROW_STOCK
    rows = {address: (stock, new) for _t, address, stock, new in vh.data_hooks()}
    assert rows == {
        0x06047B8C: (bytes.fromhex("9E9EFFFF"), bytes.fromhex("1E5EFFFF")),
        0x06047BD8: (bytes.fromhex("9E9EFFFF"), bytes.fromhex("1E5EFFFF")),
        # V4: a name's colour goes by its press count, and not by its ID (CAM-042).
        0x0601525C: (
            bytes.fromhex("34338B08E11D34178905"),
            bytes.fromhex("84DE2008890700090009"),
        ),
        0x060153F2: (
            bytes.fromhex("34338B07E11D34178904"),
            bytes.fromhex("84DE2008890600090009"),
        ),
    }


def test_golden_v2_v3() -> None:
    if not (vh.ASM_DIR / "asm.py").exists():
        pytest.skip("needs the Night Warriors Deluxe assembler")
    assert vh.join_code().hex().upper() == V2_HEX
    assert vh.cave_code().hex().upper() == V3_HEX


def _blob(size: int, at: dict[int, bytes]) -> bytes:
    data = bytearray(size)
    for off, chunk in at.items():
        data[off : off + len(chunk)] = chunk
    return bytes(data)


def test_scan_hits_and_allowlist() -> None:
    base = vh.BASE
    # bra at 0x0600B000 into the cave interior; 0x0600B9A6 = 0x0600B000 + 4 + 2 * 0x4D1
    bra = (0xA000 | 0x4D1).to_bytes(2, "big")
    lit = vh.ALT_CAMMY_ROW.to_bytes(4, "big")
    blob = _blob(0x4000, {0xB000 - 0x8000: bra, 0x100: lit})
    hits = vh.scan_blobs({"0.BIN": blob, "X.Z": lit + bytes(8)})
    assert ("branch", "0.BIN", base + 0x3000, 0x0600B9A6) in hits
    assert ("literal", "0.BIN", 0x100, vh.ALT_CAMMY_ROW) in hits
    assert ("literal", "X.Z", 0, vh.ALT_CAMMY_ROW) in hits
    assert vh.unexpected(hits) == hits
    known = [
        ("branch", "0.BIN", 0x0600BD8A, 0x0600B9A6),
        ("branch", "0.BIN", 0x0600BD8E, 0x0600B9C2),
    ]
    assert vh.unexpected(known) == []
