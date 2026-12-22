"""Builder checks for the --pose-berets option (EXP-0069)."""

import argparse
import hashlib
import struct
from importlib import import_module
from typing import Any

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


def test_pose_lists_apply_only_with_poses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert not bh.POSE_HIDDEN & (set(bh.POSE_BOX) | set(bh.BERET_BOX) | bh.NO_BERET)
    base, frames, records = 0x06100000, (0x20, 0x2C), (0x10, 0x20)
    zs = [(bytes(synthetic_z(base)), base)]
    tiles = {5: beret_tile()}
    stock = bh.plan(zs, tiles, frames, records)
    monkeypatch.setattr(bh, "POSE_BOX", {0x20: (-999, -999, 999, -16)})
    keys, _ = bh.plan(zs, tiles, frames, records, poses=True)
    assert keys == [(5, b"\xf0" + bytes(31))] != stock[0]  # row 0 only
    assert bh.plan(zs, tiles, frames, records) == stock
    monkeypatch.setattr(bh, "NO_BERET", frozenset({0x20}))  # a pose box wins
    assert bh.plan(zs, tiles, frames, records, poses=True)[0] == keys
    assert bh.plan(zs, tiles, frames, records) == ([], [{}])
    monkeypatch.setattr(bh, "NO_BERET", frozenset())
    monkeypatch.setattr(bh, "POSE_BOX", {})
    monkeypatch.setattr(bh, "POSE_HIDDEN", frozenset({0x20}))
    assert bh.plan(zs, tiles, frames, records, poses=True) == ([], [{}])
    assert bh.plan(zs, tiles, frames, records) == stock


def long_z(base: int) -> tuple[bytes, dict[str, tuple[int, int]]]:
    """``synthetic_z`` with 74 records, all naming its one entry."""
    records = (0x10, 0x10 + 74 * 12)
    at = records[1]
    z = (base + at + 24).to_bytes(4, "big") + (base + 0x10).to_bytes(4, "big")
    z += bytes(8)
    z += struct.pack(">HHhHHH", 8, 0, 0, 0, 0, 0) * 73
    z += struct.pack(">HHhHHH", 8, 0x8000, 0, 0, 0, 0)
    z += struct.pack(">HHI2H", 1, 4, base + at + 12, 5, 0)
    z += struct.pack(">3h", -8, -16, 0) + bytes(6)
    assert len(z) == at + 24
    z += b"".join(o.to_bytes(3, "big") for o in [*range(0, 1024, 128), 1024])
    return z, {"frames": (at, at + 12), "records": records}


@pytest.mark.parametrize("poses", [False, True])
def test_plan_and_grow_z_reach_the_long_array_only_with_poses(poses: bool) -> None:
    base = 0x06100000
    z, where = long_z(base)
    tiles = {5: beret_tile()}
    _, (overlays,) = bh.plan([(z, base)], tiles, **where, poses=poses)
    assert bool(overlays) == poses
    at = where["frames"][0]
    new = bh.grow_z(
        z,
        base,
        {at: [(0, 9)]},
        [1024],
        1100,
        **where,
        descriptor=0,
        table=at + 24,
        ncells=8,
        poses=poses,
    )
    offsets = {struct.unpack_from(">h", new, r + 4)[0] for r in range(0x10, at, 12)}
    assert offsets == ({24} if poses else {0})


@pytest.mark.parametrize("poses", [False, True])
def test_poses_reach_the_plan_and_both_files(
    monkeypatch: pytest.MonkeyPatch, poses: bool
) -> None:
    classic = import_module("research.experiments.EXP-0048.classic")
    census = import_module("research.experiments.EXP-0049.set_census")
    seen = []

    def plan(zs: Any, tiles: Any, poses: bool = False) -> Any:
        seen.append(poses)
        return [], [{}, {}]

    def grow_z(z: bytes, *args: Any, poses: bool = False) -> bytes:
        seen.append(poses)
        return z

    monkeypatch.setattr(census, "from_bytes", lambda z, cha: (z, cha, [], []))
    monkeypatch.setattr(bh, "plan", plan)
    monkeypatch.setattr(bh, "grow_z", grow_z)
    classic.classic_files(dict.fromkeys(classic.GROWN, b""), poses=poses)
    assert seen == [poses] * 3


class Reached(Exception):
    pass


@pytest.mark.parametrize("option", ["--pose-berets", "--figure-colours"])
@pytest.mark.parametrize("value", ["on", "off"])
def test_main_applies_the_option(
    monkeypatch: pytest.MonkeyPatch, option: str, value: str
) -> None:
    """--pose-berets reaches classic_files; --figure-colours runs its build."""
    classic = import_module("research.experiments.EXP-0048.classic")
    figure = import_module("research.experiments.EXP-0068.figure_colours")
    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    names = (combined.PROGRAM, figure.PACK, *classic.GROWN)
    seen = []

    def classic_files(files: Any, poses: bool = False) -> dict[str, bytes]:
        seen.append(poses)
        return {}

    def build(program: bytes) -> bytes:
        raise Reached

    monkeypatch.setattr(reader, "disc_files", lambda *a: dict.fromkeys(names, b""))
    monkeypatch.setattr(arcade, "STOCK_PROGRAM", hashlib.sha256(b"").hexdigest())
    monkeypatch.setattr(combined, "build_components", lambda *a, **k: [])
    monkeypatch.setattr(combined, "merge", lambda *a: {combined.PROGRAM: b""})
    monkeypatch.setattr(classic, "classic_files", classic_files)
    monkeypatch.setattr(figure, "build", build)
    argv = ["build", "s", "o", "missing", "w", "p", "--select-cue", "off"]
    argv += ["--cammy-ending", "off", "--classic-cammy", "on", option, value]
    monkeypatch.setattr("sys.argv", argv)
    figure_on = (option, value) == ("--figure-colours", "on")
    # Past the options, main opens the catalogue, which does not exist.
    with pytest.raises(Reached if figure_on else FileNotFoundError):
        combined.main()
    assert seen == [(option, value) == ("--pose-berets", "on")]
