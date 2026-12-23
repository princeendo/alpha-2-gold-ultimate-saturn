"""Builder checks for the --pose-berets option (EXP-0069)."""

import argparse
import hashlib
import json
import struct
from importlib import import_module
from pathlib import Path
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
    names += " figure_colours classic_ending ending_palettes confirm_beret"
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
    base, frames, records = 0x06100000, (0x20, 0x2C), (0x10, 0x20)
    zs = [(bytes(synthetic_z(base)), base)]
    tiles = {5: beret_tile()}
    stock = bh.plan(zs, tiles, frames, records)
    monkeypatch.setattr(bh, "POSE_BOX", {0x20: (-999, -999, 999, -16)})
    keys, _ = bh.plan(zs, tiles, frames, records, poses=True)
    assert keys == [(5, b"\xf0" + bytes(31))] != stock[0]  # row 0 only
    monkeypatch.setattr(bh, "BERET_BOX", {0x20: (-999, -999, 999, -15)})
    assert bh.plan(zs, tiles, frames, records, poses=True)[0] == keys
    monkeypatch.setattr(bh, "BERET_BOX", {})
    assert bh.plan(zs, tiles, frames, records) == stock
    monkeypatch.setattr(bh, "NO_BERET", frozenset({0x20}))  # a pose box wins
    assert bh.plan(zs, tiles, frames, records, poses=True)[0] == keys
    assert bh.plan(zs, tiles, frames, records) == ([], [{}])
    monkeypatch.setattr(bh, "NO_BERET", frozenset())
    monkeypatch.setattr(bh, "BERET_BOX", bh.POSE_BOX)  # and one only there counts
    monkeypatch.setattr(bh, "POSE_BOX", {})
    assert bh.plan(zs, tiles, frames, records, poses=True)[0] == keys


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
def test_poses_reach_the_plan_and_each_side_keeps_its_file(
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
        return z + b" grown"

    monkeypatch.setattr(census, "from_bytes", lambda z, cha: (z, cha, [], []))
    monkeypatch.setattr(bh, "plan", plan)
    monkeypatch.setattr(bh, "grow_z", grow_z)
    monkeypatch.setattr(bh, "grow_cha", lambda cha, *a: (cha + b" grown", []))
    files = {name: name.encode() for name in classic.GROWN}
    built = classic.classic_files(files, poses=poses)
    assert built == {name: data + b" grown" for name, data in files.items()}
    assert seen == [poses] * 3


NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"


@pytest.mark.skipif(not NWD.exists(), reason="needs the NWD assembler")
@pytest.mark.parametrize(
    "option",
    [
        "--pose-berets",
        "--figure-colours",
        "--portrait-beret",
        "--cammy-shin",
        "--winner-beret",
        "--hud-beret",
        "--map-beret",
    ],
)
@pytest.mark.parametrize("value", ["on", "off"])
def test_main_applies_the_option(
    monkeypatch: pytest.MonkeyPatch, option: str, value: str
) -> None:
    """Each option reaches classic_files, or patches the merged program."""
    classic = import_module("research.experiments.EXP-0048.classic")
    face = import_module("research.experiments.EXP-0067.portrait_beret")
    figure = import_module("research.experiments.EXP-0068.figure_colours")
    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    names = (combined.PROGRAM, figure.PACK, face.PACK, *classic.GROWN)
    seen = []
    merged = {combined.PROGRAM: b"merged "}
    chain = {
        "--winner-beret": "EXP-0065.winner_beret",
        "--hud-beret": "EXP-0060.hud_beret",
        "--map-beret": "EXP-0059.map_beret",
    }
    for flag, name in chain.items():
        module = import_module(f"research.experiments.{name}")
        monkeypatch.setattr(module, "build", lambda p, flag=flag: p + flag.encode())

    def classic_files(files: Any, poses: bool = False) -> dict[str, bytes]:
        seen.append(poses)
        return {}

    def build_components(*args: Any) -> list[Any]:
        seen.extend(args[11:14])
        return []

    monkeypatch.setattr(reader, "disc_files", lambda *a: dict.fromkeys(names, b""))
    monkeypatch.setattr(arcade, "STOCK_PROGRAM", hashlib.sha256(b"").hexdigest())
    monkeypatch.setattr(combined, "build_components", build_components)
    monkeypatch.setattr(combined, "merge", lambda *a: merged)
    monkeypatch.setattr(classic, "classic_files", classic_files)
    monkeypatch.setattr(face, "build", lambda program: program + b"face")
    monkeypatch.setattr(face, "patch_stdemo", lambda pack, program: b"demo" + program)
    monkeypatch.setattr(figure, "build", lambda program: program + b"figure")
    monkeypatch.setattr(figure, "patch_cont", lambda pack: b"cont")
    argv = ["build", "s", "o", "missing", "w", "p", "--select-cue", "off"]
    argv += ["--cammy-ending", "off", "--classic-cammy", "on"]
    argv += ["--cammy-shin", "off", option, value]
    monkeypatch.setattr("sys.argv", argv)
    # Past the options, main opens the catalogue, which does not exist.
    with pytest.raises(FileNotFoundError):
        combined.main()
    on = option if value == "on" else None
    flags = ("--winner-beret", "--cammy-shin", "--portrait-beret", "--pose-berets")
    assert seen == [on == flag for flag in flags]
    want = {combined.PROGRAM: b"merged " + (on.encode() if on in chain else b"")}
    if on == "--portrait-beret":
        want = {combined.PROGRAM: b"merged face", face.PACK: b"demomerged face"}
    if on == "--figure-colours":
        want = {combined.PROGRAM: b"merged figure", figure.PACK: b"cont"}
    assert merged == want


def test_boxed_takes_its_edges_and_colours() -> None:
    field = {(x, y): 9 for x in range(-6, 7) for y in range(-6, 7)}
    one, two = (-3, -2, 1, 4), (3, 5, 3, 6)
    inside = {(x, y) for x in range(-3, 2) for y in range(-2, 5)}
    assert bh.boxed(one)(field) == inside
    assert bh.boxed((one, two))(field) == inside | {(3, 5), (3, 6)}
    row = {(x, 0): x for x in range(16)}
    assert bh.boxed((0, 0, 15, 0))(row) == {(x, 0) for x in range(8, 13)}


def test_the_reviewed_boxes() -> None:
    """The hand lists as last looked at on renders of every frame (EXP-0069).

    Look at the frames again before changing the digest."""
    lists = [sorted(d.items()) for d in (bh.BERET_BOX, bh.POSE_BOX)]
    lists += [sorted(d) for d in (bh.NO_BERET, bh.HAIR_SHARE)]
    assert hashlib.sha256(repr(lists).encode()).hexdigest() == (
        "6bf20e872427f4b2df68fdfa7fffb0024279568f18a23364e584ae3c3906c7bf"
    )


@pytest.mark.skipif(not NWD.exists(), reason="needs the NWD assembler")
def test_main_writes_the_merged_and_the_grown_files(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A patched file is written in place, unless classic_files grew it."""
    classic = import_module("research.experiments.EXP-0048.classic")
    figure = import_module("research.experiments.EXP-0068.figure_colours")
    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    names = (combined.PROGRAM, figure.PACK, *classic.GROWN)
    grown = dict.fromkeys(classic.GROWN, b"grown")
    merged = {combined.PROGRAM: b"merged ", classic.GROWN[1]: b"patched"}
    given = []
    written = {}
    appended = []

    class Track:
        def __init__(self, handle: Any) -> None:
            pass

        def replace_file(self, lba: int, old: bytes, new: bytes) -> None:
            written[names[lba]] = new

    def build_noop(source: Path, output: Path) -> str:
        output.mkdir()
        (output / combined.build_noop.COMPONENTS[0].filename).touch()
        return "cue"

    def append_files(track: Any, additions: Any, relocated: Any) -> dict[str, int]:
        appended.append(relocated)
        return dict.fromkeys(relocated, 0)

    def classic_files(files: Any, poses: bool) -> dict[str, bytes]:
        given.append(files)
        return grown

    monkeypatch.setattr(reader, "disc_files", lambda *a: dict.fromkeys(names, b""))
    monkeypatch.setattr(arcade, "STOCK_PROGRAM", hashlib.sha256(b"").hexdigest())
    monkeypatch.setattr(arcade, "Track", Track)
    monkeypatch.setattr(combined, "build_components", lambda *a: [])
    monkeypatch.setattr(combined, "merge", lambda *a: merged)
    monkeypatch.setattr(combined, "append_files", append_files)
    monkeypatch.setattr(combined.build_noop, "build_noop", build_noop)
    monkeypatch.setattr(classic, "classic_files", classic_files)
    monkeypatch.setattr(figure, "build", lambda program: program + b"figure")
    monkeypatch.setattr(figure, "patch_cont", lambda pack: b"cont")
    catalog = tmp_path / "catalog.json"
    rows = [{"path": f"{name};1", "lsn": lba} for lba, name in enumerate(names)]
    catalog.write_text(json.dumps({"files": rows}))
    argv = ["build", "s", str(tmp_path / "out"), str(catalog), "w", "p"]
    argv += ["--select-cue", "off", "--cammy-ending", "off"]
    argv += ["--classic-cammy", "on", "--figure-colours", "on"]
    monkeypatch.setattr("sys.argv", argv)
    combined.main()
    assert written == {combined.PROGRAM: b"merged figure", figure.PACK: b"cont"}
    assert appended == [grown]
    assert given == [dict.fromkeys(classic.GROWN, b"") | {"PL1E0.Z": b"patched"}]


def test_a_covered_overlay_pixel_is_not_red(monkeypatch: pytest.MonkeyPatch) -> None:
    poses = import_module("research.experiments.EXP-0069.check_poses")
    files = poses.Files.__new__(poses.Files)
    files.z, files.base = bytes(8), 0
    files.tile = lambda cell: b"\x90" + bytes(127)
    for cells, want in (([1, bh.FIRST_NEW], {(0, 0)}), ([bh.FIRST_NEW, 1], set())):
        entry = argparse.Namespace(layout=0, total=2, cells=[(c, 0) for c in cells])
        monkeypatch.setattr(bh, "parse_entry", lambda z, at, e=entry: e)
        monkeypatch.setattr(bh.fs, "layout", lambda *a: [(0, 0), (0, 0)])
        assert files.frame(0)[1:] == ({(0, 0): 9}, want)
