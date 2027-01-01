"""Unit tests for Go Solo one-fight prototype (DRA-034, EXP-0158)."""

from __future__ import annotations

import struct
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.unit.sh2_cpu import poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)

mode = import_module("research.experiments.EXP-0093.dramatic")
solo = import_module("research.experiments.EXP-0158.solo")
Live = import_module("tests.unit.test_exp0093_dramatic").Live

CHUN_LI = 0x04


def make_extra_and_labels(
    second_cpu: int = CHUN_LI,
) -> tuple[bytes, dict[str, int]]:
    partner_row = mode.drawing.PALETTE + mode.PARTNER_BANK * 32
    with (
        patch.object(mode.drawing, "BANK", solo.P2_BANK),
        patch.object(mode.contact, "ROW", partner_row),
        patch.object(mode.contact, "P1_ROW", solo.P2_ROW),
    ):
        _, _, one = solo.area_solo()
        cart = solo.extra_solo({}, bytes(480 * 31), second_cpu, one)
    return cart, {}


def find_slot_target(code: bytes, slot_addr: int) -> int:
    """Resolve the branch/jump target of an entry in ``extra_solo``'s jump table."""
    off = slot_addr - mode.EXTRA
    w = struct.unpack_from(">H", code, off)[0]
    assert (w & 0xF000) == 0xA000, f"expected bra at {slot_addr:#x}, got {w:04X}"
    disp = w & 0xFFF
    if disp >= 0x800:
        disp -= 0x1000
    target = slot_addr + 4 + disp * 2
    # Follow far-jump trampoline: mov.l @(pc),r3; jmp @r3; nop
    tw = struct.unpack_from(">H", code, target - mode.EXTRA)[0]
    if (tw & 0xFF00) == 0xD300:
        lit = ((target + 4) & ~3) + (tw & 0xFF) * 4
        return int(struct.unpack_from(">I", code, lit - mode.EXTRA)[0])
    return int(target)


def test_solo_area_and_extra_assemble_within_budget() -> None:
    partner_row = mode.drawing.PALETTE + mode.PARTNER_BANK * 32
    with (
        patch.object(mode.drawing, "BANK", solo.P2_BANK),
        patch.object(mode.contact, "ROW", partner_row),
        patch.object(mode.contact, "P1_ROW", solo.P2_ROW),
    ):
        ram, hooks, one = solo.area_solo()
        cart = solo.extra_solo({}, bytes(480 * 31), CHUN_LI, one)
    assert len(ram) == mode.base.FREE[1] - mode.base.FREE[0]
    assert set(hooks) == set(mode.STOCK)
    assert len(cart) <= mode.CELLS - mode.EXTRA


@pytest.mark.parametrize(
    ("p1_hp", "p2_hp", "third_hp", "res_in", "res_want", "clear_fin"),
    [
        (100, 80, 60, 0, 0, True),  # all alive -> clear bit 0
        (100, -1, 60, 1, 0, True),  # P2 KO, THIRD alive -> not won yet
        (100, 60, -1, 1, 0, True),  # THIRD KO, P2 alive -> not won yet
        (100, -1, -1, 0, 1, False),  # both CPUs KO -> human wins
        (-1, 80, 80, 0, 2, False),  # human P1 KO -> immediate loss
    ],
)
def test_own_life_solo_ko_logic(
    p1_hp: int,
    p2_hp: int,
    third_hp: int,
    res_in: int,
    res_want: int,
    clear_fin: bool,
) -> None:
    cart, _ = make_extra_and_labels()
    life_pc = find_slot_target(cart, mode.PARTNER_SLOTS["life"])
    mem: dict[int, int] = {
        mode.RESULT: res_in,
        mode.TIME_OVER: 0,
        mode.P1 + mode.FINISH_TYPE: 7,
        mode.P2 + mode.FINISH_TYPE: 7,
        mode.THIRD + mode.FINISH_TYPE: 7,
        mode.P2 + mode.WINS: 0,
    }
    poke(mem, mode.P1 + mode.LIFE, struct.pack(">h", p1_hp))
    poke(mem, mode.P2 + mode.LIFE, struct.pack(">h", p2_hp))
    poke(mem, mode.THIRD + mode.LIFE, struct.pack(">h", third_hp))
    cpu = Live(cart, mode.EXTRA, mem)
    cpu.r[8], cpu.r[9] = mode.P2, mode.THIRD
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(life_pc, limit=300) == 0x06000000
    assert cpu.read(mode.RESULT, 1) == res_want
    if clear_fin:
        for slot in (mode.P1, mode.P2, mode.THIRD):
            assert cpu.read(slot + mode.FINISH_TYPE, 1) == 0


@pytest.mark.parametrize(
    ("attacker", "gain_in", "gain_want"),
    [
        (mode.P1, 6, 12),  # lone human gets double meter gain
        (mode.P1, -48, -48),  # but a super costs what it does (DRA-041)
        (mode.P2, 6, 6),  # CPU P2 stays normal
        (mode.THIRD, 6, 6),  # CPU THIRD stays normal
    ],
)
def test_rules_solo_meter_doubles_only_for_human_p1(
    attacker: int, gain_in: int, gain_want: int
) -> None:
    code, entry = solo.rules_solo(0x060A1000, 0x060A08B0, mode.PARTNER_SLOTS["life"])
    cpu = Live(code, mode.rules.RULES, {})
    cpu.r[14], cpu.r[5] = attacker, gain_in
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(entry["meter"], limit=100) == mode.rules.METER_NEXT
    assert cpu.r[5] == gain_want


def test_hits_solo_swaps_p1_side1_memory_and_targets_third_shots() -> None:
    code = solo.hits_solo(mode.PARTNERS_HIT)
    mem: dict[int, int] = {
        mode.G + 0xA0: 0,
        mode.P1 + 0x15D: 0,
        mode.P2 + 0x15D: 0,
        mode.RESULT: 0,
        mode.P1 + 0x25D: 0xAA,
        mode.P1 + 0x281: 0xBB,
        mode.contact.SHADOW: 0x11,
        mode.contact.SHADOW + 1: 0x22,
        0x060534B2: 1,  # projectiles present (nonzero)
    }
    poke(mem, mode.P1 + mode.LIFE, struct.pack(">h", -1))
    seen_pairs: list[tuple[int, int, int, int]] = []
    seen_shots: list[tuple[int, int]] = []
    cpu = Live(code, mode.contact.HITS, mem)
    cpu.stubs[mode.contact.ALL_HITS] = lambda _c: None
    cpu.stubs[mode.contact.CLEAR] = lambda _c: None
    cpu.stubs[mode.contact.PAIR] = lambda c: seen_pairs.append(
        (c.r[4], c.r[5], c.read(mode.P1 + 0x25D, 1), c.read(mode.P1 + 0x281, 1))
    )

    def shots_stub(c: object) -> None:
        from typing import Any

        cc: Any = c
        seen_shots.append((cc.r[4], cc.r[2]))
        cc.r[15] += 20
        cc.pr = cc.stack.pop(cc.r[15])
        cc.r[15] += 4
        for reg in range(8, 15):
            cc.r[reg] = cc.stack.pop(cc.r[15])
            cc.r[15] += 4

    cpu.stubs[mode.contact.SHOTS_BODY] = shots_stub
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(mode.contact.HITS, limit=600) == 0x06000000
    assert seen_pairs == [
        (mode.THIRD, mode.P1, 0x11, 0x22),
        (mode.P1, mode.THIRD, 0xAA, 0xBB),
    ]
    assert seen_shots == [
        (
            mode.contact.DUMMY - 0x25B,
            (mode.THIRD - (mode.contact.DUMMY - 0x25B)) & 0xFFFFFFFF,
        )
    ]
    assert cpu.read(mode.RESULT, 1) == 2
    assert cpu.read(mode.PARTNERS_HIT, 1) == 0


@pytest.mark.parametrize(
    ("p1_set", "p2_set", "want_set"),
    [
        (None, None, 0),
        (0, None, 1),
        (None, 0, 1),
        (0, 1, 2),
        (1, 0, 2),
    ],
)
def test_paint_solo_avoids_both_p1_and_p2_rows(
    p1_set: int | None, p2_set: int | None, want_set: int
) -> None:
    sets = bytearray(b"".join(struct.pack(">H", n) * 16 for n in range(15 * 31)))
    base_off = CHUN_LI * mode.COLOUR_SETS * mode.COLOUR_SET
    rows = [
        sets[base_off + i * mode.COLOUR_SET : base_off + i * mode.COLOUR_SET + 32]
        for i in range(3)
    ]
    cart, _ = make_extra_and_labels(CHUN_LI)
    restart_pc = find_slot_target(cart, mode.SLOTS["restart"])
    partner_row = mode.drawing.PALETTE + mode.PARTNER_BANK * 32
    with patch.object(mode.contact, "ROW", partner_row):
        a = mode.Code(mode.EXTRA)
        solo.paint_solo(a, CHUN_LI)
        a.flush()
        a.label("effect0")
        a.data(bytes(8))
        a.label("effect1")
        a.data(bytes(8))
        a.label("partner_set")
        a.long(0)
        pcode = a.finish()
    mem: dict[int, int] = {0x06053C06: 0}
    poke(mem, mode.contact.P1_ROW, bytes(32) if p1_set is None else bytes(rows[p1_set]))
    poke(mem, solo.P2_ROW, bytes(32) if p2_set is None else bytes(rows[p2_set]))
    poke(mem, mode.COLOURS, bytes(sets))
    assert restart_pc >= mode.EXTRA
    cpu = Live(pcode, mode.EXTRA, mem)
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(mode.EXTRA, limit=1500) == 0x06000000
    assert cpu.bytes(partner_row, 32) == bytes(rows[want_set])
