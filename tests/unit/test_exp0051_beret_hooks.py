"""Synthetic checks for the EXP-0051 beret overlay (CAM-017 Task 4)."""

import struct
from importlib import import_module
from pathlib import Path

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
needs_nwd = pytest.mark.skipif(not NWD.exists(), reason="needs the NWD assembler")

bh = import_module("research.experiments.EXP-0051.beret_hooks")
fs = import_module("research.experiments.EXP-0049.frame_set")
cc = import_module("research.experiments.EXP-0049.cha_codec")
facts = import_module("research.experiments.EXP-0051.facts")


def test_layout_encoding_round_trips() -> None:
    pos = [(-23, -108), (-7, -108), (9, -108), (-39, -92), (5, -60), (5, -60)]
    data = bh.encode_layout(pos)
    assert fs.layout(data, 0, len(pos)) == pos


def test_run_entry_gains_overlay_runs_with_the_part_flips() -> None:
    entry = struct.pack(">HHI", 3, 4, 0x060B0000) + struct.pack(
        ">4H", 0x4010, 1, 0x20, 0
    )
    parsed = bh.parse_entry(entry, 0)
    assert parsed.cells == ((0x10, 1), (0x11, 1), (0x20, 0)) and parsed.size == 16
    new = bh.new_entry(parsed, [(1, 5921)], 0x060B1000)  # part 1 is cell 0x11
    assert struct.unpack(">HHI", new[:8]) == (4, 4, 0x060B1000)
    assert new[8:16] == entry[8:16] and new[16:20] == struct.pack(
        ">2H", 0x4000 | 5921, 0
    )


def test_cell_list_entry_pads_to_four_cells() -> None:
    entry = struct.pack(">HHI", 2, 0, 0x060B0000) + struct.pack(
        ">4H", 0x8030, 0x31, 0x31, 0x31
    )
    parsed = bh.parse_entry(entry, 0)
    assert parsed.cells == ((0x30, 2), (0x31, 0)) and parsed.size == 16


def synthetic_z(base: int) -> bytearray:
    """Table descriptor, one record array, one entry (cell 5, H-flip), its layout
    and an 8-cell table; frames (0x20, 0x2C), records (0x10, 0x20)."""
    z = bytearray(0x38)
    z[0:4] = (base + 0x38).to_bytes(4, "big")  # table descriptor
    z[4:8] = (base + 0x10).to_bytes(4, "big")  # record array pointer
    z[8:12] = (base + 0x20).to_bytes(4, "big")  # frame base: offsets add to it
    z[0x10:0x16] = struct.pack(">HHh", 1, 0x8000, 0)
    z[0x20:0x2C] = struct.pack(">HHI2H", 1, 4, base + 0x30, 0x4005, 0)
    z[0x30:0x36] = struct.pack(">3h", -8, -16, 0)
    z += b"".join(o.to_bytes(3, "big") for o in [*range(0, 1024, 128), 1024])
    return z


SYNTH = {"frames": (0x20, 0x2C), "records": (0x10, 0x20), "descriptor": 0}


def test_grow_z_relocates_a_referenced_entry() -> None:
    base = 0x06100000
    z = synthetic_z(base)
    new = bh.grow_z(
        bytes(z),
        base,
        {0x20: [(0, 9)]},
        [1024],
        1100,
        **SYNTH,
        table=0x38,
        ncells=8,
    )
    assert new[4:0x38] == z[4:0x10] + new[0x10:0x16] + z[0x16:0x38]
    assert new[8:12] == (base + 0x20).to_bytes(4, "big")  # the base stays
    at = 0x20 + struct.unpack_from(">h", new, 0x14)[0]
    entry = bh.parse_entry(new, at)
    assert at == 0x38 and entry.cells == ((5, 1), (9, 1))
    assert fs.layout(new, entry.layout - base, 2) == [(-8, -16), (-8, -16)]
    table = int.from_bytes(new[0:4], "big") - base
    offsets = [
        int.from_bytes(new[table + 3 * i : table + 3 * i + 3], "big") for i in range(11)
    ]
    assert offsets[8:] == [1024, 1024, 1100] and len(new) == table + 33


@needs_nwd
def test_dispatcher_recolours_only_new_cells() -> None:
    code = bh.dispatcher()
    assert len(code) == 64 and facts.CAVES[1][0] == bh.DISPATCH
    text = "\n".join(bh.listing(code, bh.DISPATCH))
    assert "cmp/hs r0,r8" in text and "jmp" not in text and "jsr" not in text
    words = {int.from_bytes(code[i : i + 2], "big") for i in range(0, 64, 2)}
    assert bh.FIRST_NEW in words
    longs = {int.from_bytes(code[i : i + 4], "big") for i in range(0, 64, 4)}
    assert facts.P1_OBJECT + 0x11F in longs


@needs_nwd
def test_emit_hook_replaces_the_tail_in_place() -> None:
    new = bh.emit_hook()
    assert len(new) == len(bh.EMIT_STOCK) == 0x06011E9C - facts.EMIT_HOOK
    assert bh.EMIT_STOCK[:18] == facts.EMIT_STOCK
    assert new[-4:] == bh.DISPATCH.to_bytes(4, "big")
    text = "\n".join(bh.listing(new, facts.EMIT_HOOK))
    for want in ("mov.w r8,@(r0,r3)", "jsr @r1", "bra 0x06011D82", "dt r3"):
        assert want in text, want


def test_overlay_tile_keeps_only_masked_pixels() -> None:
    out = bh.overlay_tile(bytes([0x89]) * 128, bytes([0b1000_0001]) + bytes(31))
    assert out[0] == 0x80 and out[3] == 0x09 and not any(out[4:])


def test_cha_tail_holds_the_overlay_cells() -> None:
    cha = bytes(1024)
    keys = [(3, bytes([0xFF]) * 32), (3, bytes(31) + b"\x01")]
    new, offsets = bh.grow_cha(cha, {3: bytes([0xAA]) * 128}, keys)
    assert new[:1024] == cha and offsets[0] == 1024 and len(offsets) == 2
    assert cc.decode_cell(new, 1024) == bytes([0xAA]) * 128


def test_room_rejects_files_past_their_ram_slots() -> None:
    bh.room(bytes(bh.CHA_ROOM), [bytes(bh.Z_ROOM)])  # exactly full is fine
    for cha, z in ((bh.CHA_ROOM + 1, 0), (0, bh.Z_ROOM + 1)):
        try:
            bh.room(bytes(cha), [bytes(z)])
        except ValueError:
            continue
        raise AssertionError(f"accepted CHA {cha} Z {z}")


def test_grow_checks_the_grown_files(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bh, "plan", lambda *a, **k: ([], [{}]))
    monkeypatch.setattr(bh, "grow_z", lambda *a, **k: bytes(bh.Z_ROOM + 1))
    with pytest.raises(ValueError, match="or a Z"):
        bh.grow(b"", [(b"", 0)], {})


def beret_tile() -> bytes:
    """Rows 0-1, columns 0-3: beret colour 9; row 2 columns 0-3: hair E."""
    tile = bytearray(128)
    for y in (0, 1):
        tile[y * 8 : y * 8 + 2] = b"\x99\x99"
    tile[16:18] = b"\xee\xee"
    return bytes(tile)


def test_frame_masks_use_this_frames_beret_in_cell_space() -> None:
    bm = import_module("research.experiments.EXP-0051.beret_masks")
    suit = bytes([0xAA]) * 128  # all colour A, no hair: never the beret
    tiles = {0: beret_tile(), 1: suit}
    want = bytes([0xF0, 0, 0xF0]) + bytes(29)  # pixels 0-3 and 16-19
    # Part 0 H-flipped: the beret sits at screen columns 12-15, the mask stays
    # in cell space. Part 1 lies below and touches no hair.
    got = bm.frame_masks([(0, 1), (1, 0)], [(0, 0), (0, 32)], tiles)
    assert got == {0: want}


def test_plan_gives_each_reached_entry_its_own_overlays() -> None:
    base = 0x06100000
    z = synthetic_z(base)
    zs = [(bytes(z), base)] * 2  # PL1E0.Z and PL1E1.Z hold the same frames
    keys, overlays = bh.plan(zs, {5: beret_tile()}, (0x20, 0x2C), (0x10, 0x20))
    want = bytes([0xF0, 0, 0xF0]) + bytes(29)
    assert keys == [(5, want)]  # both files share one overlay cell
    assert overlays == [{0x20: [(0, bh.FIRST_NEW)]}] * 2


def test_frame_masks_take_the_beret_rule() -> None:
    bm = import_module("research.experiments.EXP-0051.beret_masks")
    tiles = {0: beret_tile()}
    got = bm.frame_masks([(0, 0)], [(0, 0)], tiles, beret=lambda pix: {(0, 0)})
    assert got == {0: b"\x80" + bytes(31)}  # only the pixel the rule names


def test_hand_lists_name_frame_entries() -> None:
    hand = bh.HAIR_SHARE | bh.NO_BERET
    assert bh.HAIR_SHARE and bh.NO_BERET and not bh.HAIR_SHARE & bh.NO_BERET
    assert all(bh.FRAMES[0] <= a < bh.FRAMES[1] for a in hand)


def synthetic_cell_list_z(base: int) -> bytearray:
    """``synthetic_z`` with its entry as a cell list (flag 0000, drawn by the
    part loop's first variant); frames (0x20, 0x30)."""
    z = synthetic_z(base)
    z[0x20:0x30] = struct.pack(">HHI4H", 1, 0, base + 0x30, 0x4005, 0, 0, 0)
    return z


def test_cell_list_entry_becomes_runs_with_its_overlays() -> None:
    entry = struct.pack(">HHI", 2, 0, 0x060B0000) + struct.pack(
        ">4H", 0x8030, 0x31, 0x31, 0x31
    )
    new = bh.new_entry(bh.parse_entry(entry, 0), [(0, 5921)], 0x060B1000)
    assert struct.unpack(">HHI", new[:8]) == (3, 4, 0x060B1000)
    assert struct.unpack(">6H", new[8:]) == (0x8030, 0, 0x31, 0, 0x8000 | 5921, 0)


def test_grow_z_relocates_a_cell_list_entry_as_runs() -> None:
    base = 0x06100000
    z = synthetic_cell_list_z(base)
    synth = {**SYNTH, "frames": (0x20, 0x30)}
    new = bh.grow_z(
        bytes(z), base, {0x20: [(0, 9)]}, [1024], 1100, **synth, table=0x38, ncells=8
    )
    at = 0x20 + struct.unpack_from(">h", new, 0x14)[0]
    entry = bh.parse_entry(new, at)
    assert at == 0x38 and entry.flag == 4 and entry.cells == ((5, 1), (9, 1))
    assert fs.layout(new, entry.layout - base, 2) == [(-8, -16), (-8, -16)]


def test_plan_covers_cell_list_entries() -> None:
    base = 0x06100000
    zs = [(bytes(synthetic_cell_list_z(base)), base)]
    _, overlays = bh.plan(zs, {5: beret_tile()}, (0x20, 0x30), (0x10, 0x20))
    assert overlays == [{0x20: [(0, bh.FIRST_NEW)]}]


def test_plan_skips_frames_with_a_hidden_beret(monkeypatch: pytest.MonkeyPatch) -> None:
    base = 0x06100000
    zs = [(bytes(synthetic_z(base)), base)]
    monkeypatch.setattr(bh, "NO_BERET", frozenset({0x20}))
    keys, overlays = bh.plan(zs, {5: beret_tile()}, (0x20, 0x2C), (0x10, 0x20))
    assert keys == [] and overlays == [{}]


def test_plan_takes_hand_boxed_beret_pixels(monkeypatch: pytest.MonkeyPatch) -> None:
    base = 0x06100000
    zs = [(bytes(synthetic_z(base)), base)]
    green = bytes([0x88]) * 128  # all index 8, no hair: the rules find no beret
    frames, records = (0x20, 0x2C), (0x10, 0x20)
    assert bh.plan(zs, {5: green}, frames, records) == ([], [{}])
    monkeypatch.setattr(bh, "BERET_BOX", {0x20: (-999, -999, 999, 999)})
    keys, overlays = bh.plan(zs, {5: green}, frames, records)
    assert keys == [(5, b"\xff" * 32)]
    assert overlays == [{0x20: [(0, bh.FIRST_NEW)]}]


def test_plan_uses_the_hair_share_rule_for_its_frames_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    base = 0x06100000
    zs = [(bytes(synthetic_z(base)), base)]
    monkeypatch.setattr(bh.sc, "beret", lambda pix: {min(pix)})
    for frames, pixels in ((frozenset({0x20}), 1), (frozenset(), 8)):
        monkeypatch.setattr(bh, "HAIR_SHARE", frames)
        keys, _ = bh.plan(zs, {5: beret_tile()}, (0x20, 0x2C), (0x10, 0x20))
        assert [int.from_bytes(mask, "big").bit_count() for _, mask in keys] == [pixels]


def test_grow_z_puts_each_overlay_on_its_own_part() -> None:
    base = 0x06100000
    z = synthetic_z(base)
    z[0x20:0x2C] = struct.pack(">HHI2H", 2, 4, base + 0x30, 0x4005, 1)
    z[0x30:0x36] = struct.pack(">3h", -8, -16, 1)  # two cells side by side
    overlays, where = {0x20: [(0, 9), (1, 10)]}, [1024, 1060]
    new = bh.grow_z(
        bytes(z), base, overlays, where, 1100, **SYNTH, table=0x38, ncells=8
    )
    entry = bh.parse_entry(new, 0x20 + struct.unpack_from(">h", new, 0x14)[0])
    assert entry.cells == ((5, 1), (6, 1), (9, 1), (10, 1))
    # Zeros after a layout read as "same place again", so the last two differ.
    parts = [(-8, -16), (8, -16)]
    assert fs.layout(new, entry.layout - base, 4) == parts * 2


def test_find_records_goes_on_after_a_found_array() -> None:
    base = 0x06100000
    z = bytearray(0x28)
    z[4:8] = (base + 0x10).to_bytes(4, "big")  # nothing points to 0x1C
    for at in (0x10, 0x1C):
        z[at : at + 6] = struct.pack(">HHh", 1, 0x8000, 0)
    found = bh.find_records(bytes(z), base, {0x100}, 0x100, (0x10, 0x28), 64)
    assert found == [0x10, 0x1C]
