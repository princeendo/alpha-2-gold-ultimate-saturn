"""Builder checks for the --pose-berets option (EXP-0069)."""

import argparse
import struct
from importlib import import_module

import pytest

from tests.unit.test_exp0051_beret_hooks import beret_tile, synthetic_z

combined = import_module("research.experiments.EXP-0027.build_combined")


@pytest.mark.parametrize(
    "given, named",
    [
        (["--pose-berets", "on"], "--pose-berets"),
        (["--select-cue", "on"], "--select-cue"),
    ],
)
def test_main_refuses_the_poses_without_classic(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    given: list[str],
    named: str,
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", "--classic-cammy", "off"]
    argv += ["--winner-beret", "off", "--portrait-beret", "off"]
    argv += ["--figure-colours", "off", *given]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit):
        combined.main()
    assert f"error: {named} on needs classic Cammy" in capsys.readouterr().err


@pytest.mark.parametrize("cue", ["on", "off"])
@pytest.mark.parametrize("given", [None, "on", "off"])
def test_pose_berets_follow_the_select_cue(cue: str, given: str | None) -> None:
    names = "cammy_ending map_beret hud_beret start_cue winner_beret portrait_beret"
    names += " figure_colours"
    args = argparse.Namespace(
        cammy_demo="final",
        classic_cammy=None,
        select_cue=cue,
        cammy_shin=None,
        pose_berets=given,
        **dict.fromkeys(names.split()),
    )
    combined.fill_defaults(args)
    assert args.pose_berets == (given or cue)


bh = import_module("research.experiments.EXP-0051.beret_hooks")


def test_long_record_arrays_need_the_poses_limit() -> None:
    base, first, count, frames = 0x06100000, 0x10, 74, 0x10 + 74 * 12
    rows = [struct.pack(">HHhHHH", 8, n, 0, 0, 0, 0) for n in range(count)]
    rows[-1] = struct.pack(">HHhHHH", 8, 0x8000, 0, 0, 0, 0)
    z = (base + first).to_bytes(4, "big") + bytes(12) + b"".join(rows)
    where = (z, base, {frames}, frames, (first, frames))
    assert bh.find_records(*where) == []
    found = bh.find_records(*where, bh.POSES_LIMIT)
    assert found == list(range(first, frames, 12))


def test_pose_lists_are_apart_and_apply_only_with_poses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert not set(bh.POSE_BOX) & set(bh.BERET_BOX)
    assert not bh.POSE_HIDDEN & (set(bh.POSE_BOX) | set(bh.BERET_BOX) | bh.NO_BERET)
    base, frames, records = 0x06100000, (0x20, 0x2C), (0x10, 0x20)
    zs = [(bytes(synthetic_z(base)), base)]
    tiles = {5: beret_tile()}
    stock = bh.plan(zs, tiles, frames, records)
    monkeypatch.setattr(bh, "POSE_BOX", {0x20: (-999, -999, 999, -16)})
    keys, _ = bh.plan(zs, tiles, frames, records, poses=True)
    assert keys == [(5, b"\xf0" + bytes(31))] != stock[0]  # row 0 only
    assert bh.plan(zs, tiles, frames, records) == stock
    monkeypatch.setattr(bh, "POSE_HIDDEN", frozenset({0x20}))
    assert bh.plan(zs, tiles, frames, records, poses=True) == ([], [{}])
    assert bh.plan(zs, tiles, frames, records) == stock
