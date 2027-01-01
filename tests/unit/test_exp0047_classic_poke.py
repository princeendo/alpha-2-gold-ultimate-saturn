"""Synthetic checks for CAM-014 Task 5 classic_poke.py (EXP-0047)."""

from collections.abc import Callable
from importlib import import_module
from pathlib import Path

import pytest

cp = import_module("research.experiments.EXP-0047.classic_poke")

HOOKS = [
    # (title, file, address, stock, new): the shape classic_poke.hooks() returns.
    ("H1a grid", "SELECT.Z", 0x060829C5, b"\x0a", b"\x9e"),
    ("H1b chooser branches", "SELECT.Z", 0x06068FE8, b"\xa0\x0d", b"\xa0\x02"),
    ("H1d Versus (optional)", "SELECT.Z", 0x06068FE4, b"\x8b\x02", b"\x00\x09"),
    ("H2 round-init hook", "PLAYER.Z", 0x060763B4, b"\xd2\x35", b"\x90\x53"),
    ("H3b gain cave", "0.BIN", 0x0600BBA0, b"\xff\xff", b"\xe0\x74"),
]


def test_groups_split_by_file_and_always_drop_h1d() -> None:
    groups = cp.group_pokes(HOOKS)
    assert sorted(groups) == ["0.BIN", "PLAYER.Z", "SELECT.Z"]
    titles = [p.title for p in groups["SELECT.Z"]]
    assert titles == ["H1a grid", "H1b chooser branches"]
    assert groups["0.BIN"][0].address == 0x0600BBA0


@pytest.mark.skipif(
    not (
        Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
    ).is_file(),
    reason="needs the NWD assembler",
)
def test_versus_hooks_are_0bin_pokes_with_their_stock_bytes() -> None:
    pokes = cp.versus_pokes()
    assert [p[0][:3].strip() for p in pokes] == ["V1", "V1b", "V4", "V4", "V2", "V3"]
    assert {p[1] for p in pokes} == {"0.BIN"}
    assert [p[2] for p in pokes] == [
        *(0x06047B8C, 0x06047BD8, 0x0601525C, 0x060153F2, 0x060155D2, 0x0600B9A4)
    ]
    assert pokes[0][3:] == (bytes.fromhex("9E9EFFFF"), bytes.fromhex("1E5EFFFF"))
    for _title, _file, _address, stock, new in pokes:
        assert len(stock) == len(new)
    assert pokes[-1][3] == b"\xff" * len(pokes[-1][4])


def test_refill_cap_per_gauge_level() -> None:
    assert [cp.refill_cap(s) for s in (0, 1, 2)] == [0x30, 0x60, 0x90]


def test_counter_needs_p1_life_drop_and_p2_meter_spend() -> None:
    assert cp.counter_fired(0x90, 0x48, 0x90, 0x80)
    assert not cp.counter_fired(0x90, 0x90, 0x90, 0x80)  # a hit, no spend
    assert not cp.counter_fired(0x90, 0x48, 0x90, 0x90)  # spend, no hit
    assert not cp.counter_fired(0, 0, 0x90, 0x80)  # classic: no meter
    # Life is a signed word: a counter that KOs P1 takes 0005 to FFFF (-1).
    assert cp.counter_fired(0x90, 0x48, 0x0005, 0xFFFF)
    assert not cp.counter_fired(0x48, 0x48, 0xFFFF, 0x0090)  # next round's refill


def test_state_of_each_poke() -> None:
    pokes = cp.group_pokes(HOOKS)["SELECT.Z"]
    memory = {0x060829C5: b"\x0a", 0x06068FE8: b"\xa0\x02"}
    states = cp.states(pokes, lambda address, size: memory[address][:size])
    assert states == ["stock", "new"]
    memory[0x060829C5] = b"\x55"
    assert cp.states(pokes, lambda a, s: memory[a][:s])[0] == "other"


def test_meter_summary_counts_non_zero_samples_per_side() -> None:
    log = cp.MeterLog()
    log.add(10, "1.2.2.1", 0x0000, 0x0030)
    log.add(20, "1.2.2.1", 0x0000, 0x0031)
    log.add(30, "1.2.2.1", 0x0002, 0x0000)
    summary = log.summary()
    assert summary["samples"] == 3
    assert summary["p1_nonzero"] == 1
    assert summary["p2_nonzero"] == 2
    assert summary["p1_max"] == 2
    assert summary["p2_max"] == 0x31


def test_meter_summary_of_an_empty_log() -> None:
    summary = cp.MeterLog().summary()
    assert summary["samples"] == 0
    assert summary["p1_nonzero"] == 0
    assert summary["p1_max"] == 0


def regs(**values: int) -> Callable[[int], int]:
    table = {int(k[1:]): v for k, v in values.items()}
    return lambda i: table.get(i, 0)


def test_store_target_mov_b_at_r0_rn() -> None:
    # 0E74 mov.b r7,@(r0,r14): the round-init cave's mark store.
    assert cp.store_target(0x0E74, regs(r0=0x11F, r14=0x0604F584, r7=1)) == (
        0x0604F6A3,
        1,
        1,
    )


def test_store_target_mov_b_rm_at_rn() -> None:
    # 2120 mov.b r2,@r1: the chooser join's mark store.
    assert cp.store_target(0x2120, regs(r1=0x0604FAA3, r2=0x101)) == (0x0604FAA3, 1, 1)


def test_store_target_mov_w_at_r0_rn_and_predecrement() -> None:
    assert cp.store_target(0x0E35, regs(r0=0xBE, r14=0x0604F584, r3=0x12345)) == (
        0x0604F642,
        2,
        0x2345,
    )
    assert cp.store_target(0x2F26, regs(r15=0x06001000, r2=7)) == (0x06000FFC, 4, 7)


def test_store_target_disp_forms_and_non_stores() -> None:
    # 81E3 mov.w r0,@(3*2,r14); 1E42 mov.l r4,@(2*4,r14).
    assert cp.store_target(0x81E3, regs(r0=0xBEEF, r14=0x100)) == (0x106, 2, 0xBEEF)
    assert cp.store_target(0x1E42, regs(r4=9, r14=0x100)) == (0x108, 4, 9)
    assert cp.store_target(0x6112, regs()) is None  # mov.l @r1,r1 is a load
