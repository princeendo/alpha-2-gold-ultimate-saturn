"""Synthetic checks for the CAM-015 classic-Cammy patch module (EXP-0048)."""

import hashlib
from importlib import import_module
from pathlib import Path

import pytest

classic = import_module("research.experiments.EXP-0048.classic")
build = import_module("research.experiments.EXP-0027.build_combined")

NWD_ASM = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
needs_nwd = pytest.mark.skipif(not NWD_ASM.exists(), reason="needs the NWD assembler")

# The EXP-0047 hook list with CAM-017 H2b (SUIT and the bank 510 beret, EXP-0051).
NEW_GOLDEN = "a56c13a15b2034deb8db4b12388826c40116dcd7df1d6e6b5f8624ac97e27864"
STOCK_GOLDEN = "b77dc917380787ba1f4935f06facf5667edc5b448a88c11d74227940cb1d4bbe"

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
    assert len(hooks) == 14
    assert sum(len(h[4]) for h in hooks) == 387
    assert sum(a != b for h in hooks for a, b in zip(h[3], h[4], strict=True)) == 347
    assert hashlib.sha256(b"".join(h[4] for h in hooks)).hexdigest() == NEW_GOLDEN
    assert hashlib.sha256(b"".join(h[3] for h in hooks)).hexdigest() == STOCK_GOLDEN


@needs_nwd
def test_program_blocks_of_the_real_list() -> None:
    assert classic.program_blocks(classic.classic_hooks()) == [
        (0x0600BBA0, 32),
        (0x06049F6C, 64),
        (0x06047B8C, 4),
        (0x06047BD8, 4),
        (0x060155D2, 32),
        (0x0600B9A4, 32),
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
