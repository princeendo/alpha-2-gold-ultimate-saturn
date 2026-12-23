"""Classic Cammy's confirm pose on the select screen and first map (CAM-037)."""

import argparse
import struct
from importlib import import_module
from pathlib import Path

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
pose = import_module("research.experiments.EXP-0085.confirm_beret")
cue = import_module("research.experiments.EXP-0056.select_cue")
start = import_module("research.experiments.EXP-0061.start_cue")
bh = import_module("research.experiments.EXP-0051.beret_hooks")
combined = import_module("research.experiments.EXP-0027.build_combined")
Built = tuple[bytes, dict[str, bytes], bytes, dict[str, bytes]]
RED_PIXELS = 38  # her beret in every confirm frame; EXP-0059 counted the same


def test_beret_is_the_component_that_touches_the_top_cell() -> None:
    top = {(x, 15): 8 for x in range(1, 4)}
    below = {(0, 16): 9, (3, 16): 12, (5, 20): 8, (2, 17): 7}  # (5, 20) is collar
    x, y, tile = pose.beret(top | below, top)
    assert (x, y) == (0, 15)
    assert tile[:16] == bytes.fromhex("0888000000000000 900c000000000000")
    assert not any(tile[16:])


def test_beret_must_fit_one_cell() -> None:
    row = {(x, 0): 8 for x in range(17)}
    with pytest.raises(ValueError, match="one cell"):
        pose.beret(row, row)


@pytest.mark.parametrize("cue_on", ["on", "off"])
@pytest.mark.parametrize("given", [None, "on", "off"])
def test_the_option_follows_the_select_cue(cue_on: str, given: str | None) -> None:
    names = "cammy_ending map_beret hud_beret start_cue winner_beret cammy_shin"
    names += " figure_colours pose_berets classic_ending ending_palettes"
    names += " portrait_beret"
    args = argparse.Namespace(
        cammy_demo="final",
        classic_cammy=None,
        select_cue=cue_on,
        confirm_beret=given,
        **dict.fromkeys(names.split()),
    )
    combined.fill_defaults(args)
    assert args.confirm_beret == (given or cue_on)


@pytest.fixture(scope="module")
def built() -> Built:
    catalog = Path("local/evidence/EXP-0003/track1-files.json")
    source = Path(
        "local/disc_images/saturn_gold_us/"
        "Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
    )
    if not (catalog.exists() and source.exists()):
        pytest.skip("needs the pinned source disc under local/")
    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    files = reader.disc_files(catalog, {"SELECT.Z", *pose.PACKS})
    before = start.build(cue.build(files["SELECT.Z"]))
    packs = {name: files[name] for name in pose.PACKS}
    return before, packs, *pose.build(before, packs)


def test_no_confirm_part_can_reach_the_overlay_dispatcher(built: Built) -> None:
    """Only type-4 parts reach it, and it takes any cell >= FIRST_NEW."""
    before, _, select, _ = built
    for data, kind in ((before, 4), (select, 6)):
        for at in pose.ENTRIES:
            offset = struct.unpack_from(">h", data, at + 4 - cue.BASE)[0]
            got, _, cells = cue.read_record(data, cue.RECORD_BASE + offset)
            assert got == kind
            assert any(cell & 0x3FFF >= bh.FIRST_NEW for cell, _ in cells)


def test_only_the_beret_moves_to_the_red_bank_and_the_picture_is_kept(
    built: Built,
) -> None:
    before, packs, select, new_packs = built
    for name in pose.PACKS:
        for at in pose.ENTRIES:
            old = pose.pixels(before, packs[name], name, at)
            new = pose.pixels(select, new_packs[name], name, at)
            assert {p: i for p, (i, _) in new.items()} == {
                p: i for p, (i, _) in old.items()
            }
            red = {p for p, (_, field) in new.items() if field}
            assert len(red) == RED_PIXELS
            assert max(y for _, y in red) - min(y for _, y in red) == 5


def test_packs_change_only_in_the_unused_cell(built: Built) -> None:
    _, packs, select, new_packs = built
    lo, hi = pose.stream(select, pose.DONOR)
    for name, base in pose.PACKS.items():
        old, new = packs[name], new_packs[name]
        assert len(old) == len(new)
        changed = [i for i, (a, b) in enumerate(zip(old, new, strict=True)) if a != b]
        assert changed and base + lo <= changed[0] and changed[-1] < base + hi


def test_a_changed_input_is_refused(built: Built) -> None:
    _, packs, select, _ = built
    with pytest.raises(ValueError):
        pose.build(select, packs)  # already converted


def test_the_figure_waits_for_its_own_colours_only(built: Built) -> None:
    """EXP-0056 waited for the shared upload flag, which the background's colour
    cycle sets every frame."""
    before, _, select, _ = built
    waits, fills = pose.WAIT, pose.FILLED
    assert before.count(waits) == before.count(fills) == 1
    wait, filled = before.index(waits), before.index(fills)
    assert select.count(waits) == select.count(fills) == 0
    assert select[wait + 4 : wait + 6] == b"\x20\x08"  # tst r0,r0, then bf done
    own, take, mark = pose.wait_code(pose.BASE + 0x25000)
    assert own[-4:] == bytes.fromhex("06053C07")
    for site, label in ((wait, take), (filled, mark)):
        op = int.from_bytes(select[site : site + 2], "big")
        assert op >> 12 == 0xB
        disp = op & 0xFFF
        target = site + 4 + 2 * (disp - 0x1000 if disp & 0x800 else disp)
        assert select[target : target + 2] == own[label : label + 2]
