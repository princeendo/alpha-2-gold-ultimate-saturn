"""Synthetic checks for the CAM-015 classic-Cammy patch module (EXP-0048)."""

import hashlib
from importlib import import_module
from pathlib import Path

import pytest

classic = import_module("research.experiments.EXP-0048.classic")
build = import_module("research.experiments.EXP-0027.build_combined")

NWD_ASM = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
needs_nwd = pytest.mark.skipif(not NWD_ASM.exists(), reason="needs the NWD assembler")

# The EXP-0047 hook list with CAM-017 H2b (SUIT and the bank 510 beret) and
# the beret overlay hooks B1 and B2 (EXP-0051).
NEW_GOLDEN = "21e9400250e3aa40b7bada46abcc05e71330249ebbeb35b4ea8a3844c683dba3"
STOCK_GOLDEN = "77a6b6d3e303e1fdd9805ff716e881e333b0cfd238dca6597555d457825833f1"

SEL, PRG = classic.BASES["SELECT.Z"], classic.BASES["0.BIN"]
HOOKS = [
    ("H1b chooser branches", "SELECT.Z", SEL + 0x10, b"\x01\x02", b"\xaa\xbb"),
    ("H3b gain cave", "0.BIN", 0x0600BBA0, b"\xff" * 32, bytes(range(32))),
    ("V3 cave", "0.BIN", 0x0600B9A4, b"\xff" * 32, bytes(range(32, 64))),
]


def files() -> dict[str, bytes]:
    sel = bytearray(0x40)
    sel[0x10:0x12] = b"\x01\x02"
    return {
        "SELECT.Z": bytes(sel),
        "0.BIN": b"\xff" * 0x4000,
        "PLAYER.Z": bytes(0x20),
    }


def test_apply_writes_each_hook() -> None:
    out = classic.apply(files(), HOOKS)
    assert out["SELECT.Z"][0x10:0x12] == b"\xaa\xbb"
    assert out["0.BIN"][0x3BA0:0x3BC0] == bytes(range(32))
    assert set(out) == {"SELECT.Z", "0.BIN"}


def test_apply_refuses_changed_stock_bytes() -> None:
    bad = files()
    bad["SELECT.Z"] = bad["SELECT.Z"][:0x11] + b"\x09" + bad["SELECT.Z"][0x12:]
    with pytest.raises(ValueError, match="H1b chooser branches"):
        classic.apply(bad, HOOKS)


def test_apply_refuses_site_outside_file() -> None:
    short = files()
    short["0.BIN"] = b"\xff" * 0x100
    with pytest.raises(ValueError, match="outside"):
        classic.apply(short, HOOKS)


def test_apply_leaves_every_other_byte() -> None:
    before = files()
    snapshot = dict(before)
    out = classic.apply(before, HOOKS)
    assert before == snapshot
    sel = out["SELECT.Z"]
    assert sel[:0x10] == before["SELECT.Z"][:0x10]
    assert sel[0x12:] == before["SELECT.Z"][0x12:]
    prg = out["0.BIN"]
    for off, (a, b) in enumerate(zip(before["0.BIN"], prg, strict=True)):
        if not (0x39A4 <= off < 0x39C4 or 0x3BA0 <= off < 0x3BC0):
            assert a == b, hex(off)


def test_program_blocks_lists_only_program_hooks() -> None:
    assert classic.program_blocks(HOOKS) == [(0x0600BBA0, 32), (0x0600B9A4, 32)]


@needs_nwd
def test_classic_hooks_match_the_golden() -> None:
    hooks = classic.classic_hooks()
    assert len(hooks) == 18
    assert [h[0][:2] for h in hooks[-2:]] == ["B1", "B2"]
    assert sum(len(h[4]) for h in hooks) == 521
    assert sum(a != b for h in hooks for a, b in zip(h[3], h[4], strict=True)) == 467
    assert hashlib.sha256(b"".join(h[4] for h in hooks)).hexdigest() == NEW_GOLDEN
    assert hashlib.sha256(b"".join(h[3] for h in hooks)).hexdigest() == STOCK_GOLDEN


@needs_nwd
def test_program_blocks_of_the_real_list() -> None:
    assert classic.program_blocks(classic.classic_hooks()) == [
        (0x0600BBA0, 32),
        (0x06049F6C, 64),
        (0x06047B8C, 4),
        (0x06047BD8, 4),
        (0x0601525C, 10),
        (0x060153F2, 10),
        (0x060155D2, 32),
        (0x0600B9A4, 32),
        (0x06011E6A, 50),
        (0x060498DC, 64),
    ]


def test_classic_defaults_follow_the_demo_rule() -> None:
    assert build.resolve_classic("final", None) is True
    assert build.resolve_classic("skip", None) is False
    assert build.resolve_classic("final", "off") is False
    assert build.resolve_classic("final", "on") is True


def test_classic_with_the_skip_rule_is_refused() -> None:
    with pytest.raises(ValueError, match="cammy-demo final"):
        build.resolve_classic("skip", "on")
    with pytest.raises(ValueError, match="classic"):
        build.resolve_classic("final", "maybe")


class FakeTrack:
    def __init__(self, sectors: dict[int, bytes]) -> None:
        self.sectors = sectors

    def read(self, lba: int) -> bytes:
        return self.sectors.get(lba, bytes(2048))

    def write(self, lba: int, data: bytes) -> None:
        self.sectors[lba] = data.ljust(2048, b"\0")


def record(name: bytes, lba: int, size: int) -> bytes:
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    body = bytes(1) + arcade.both_endian(lba) + arcade.both_endian(size) + bytes(7)
    body += bytes(3) + b"\x01\x00\x00\x01" + bytes([len(name)]) + name
    body += bytes(len(body) % 2 == 0)
    return bytes([len(body) + 1]) + bytes(body)


def test_append_files_relocates_a_grown_stock_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    for name, value in (
        ("PVD", 1), ("DIRECTORY", range(2, 3)), ("TAIL", 10),
        ("TRACK_END", 11), ("VOLUME_END", 11),
    ):  # fmt: skip
        monkeypatch.setattr(arcade, name, value)
    pvd = bytearray(2048)
    pvd[80:88] = arcade.both_endian(11)
    rows = record(b"A.Z;1", 5, 3) + record(b"B.Z;1", 6, 2)
    track = FakeTrack({1: bytes(pvd), 2: rows.ljust(2048, b"\0"), 5: b"abc"})
    data = bytes(i // 7 % 251 for i in range(3000))  # no two sectors alike
    starts = build.append_files(track, [], {"A.Z": data})
    assert starts == {"A.Z": 10}
    got = list(arcade.directory_records(track.read(2)))
    assert [arcade.identifier(r) for r in got] == [b"A.Z;1", b"B.Z;1"]
    assert got[0][2:18] == arcade.both_endian(10) + arcade.both_endian(3000)
    assert got[1] == record(b"B.Z;1", 6, 2)
    assert (track.read(10) + track.read(11))[:3000] == data
    assert track.read(1)[80:88] == arcade.both_endian(13)


def test_append_files_writes_a_new_file_whole(monkeypatch: pytest.MonkeyPatch) -> None:
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    for name, value in (
        ("PVD", 1), ("DIRECTORY", range(2, 3)), ("TAIL", 10),
        ("TRACK_END", 11), ("VOLUME_END", 11),
    ):  # fmt: skip
        monkeypatch.setattr(arcade, name, value)
    pvd = bytearray(2048)
    pvd[80:88] = arcade.both_endian(11)
    rows = record(b"A.Z;1", 5, 3) + record(b"C.Z;1", 6, 2)
    track = FakeTrack({1: bytes(pvd), 2: rows.ljust(2048, b"\0")})
    data = bytes(i // 7 % 251 for i in range(3000))  # no two sectors alike
    assert build.append_files(track, [("B.Z", data, "A.Z;1")]) == {"B.Z": 10}
    got = list(arcade.directory_records(track.read(2)))
    assert [arcade.identifier(r) for r in got] == [b"A.Z;1", b"B.Z;1", b"C.Z;1"]
    assert got[1][2:18] == arcade.both_endian(10) + arcade.both_endian(3000)
    assert (track.read(10) + track.read(11))[:3000] == data
