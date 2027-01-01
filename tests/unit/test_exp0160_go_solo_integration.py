"""Unit tests for Go Solo integration into default build (DRA-034, EXP-0160)."""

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

MENU_OBJ = 0x06055000


def make_full() -> tuple[bytes, dict[str, int], bytes, dict[str, int], int]:
    _, base_lbl = mode.resident(
        course=True, choose=True, talk=True, gallery=True, survival=True
    )
    partner = base_lbl["pick"] + 2
    res, lbl = mode.resident(
        course=True,
        choose=True,
        talk=True,
        gallery=True,
        survival=True,
        partner=partner,
    )
    surv_lbl: dict[str, int] = {}
    surv = mode.surv_payload(lbl["rows"], partner, surv_lbl)
    return res, lbl, surv, surv_lbl, partner


def test_budgets_and_surv_8slot_header() -> None:
    res, _lbl, surv, _surv_lbl, _partner = make_full()
    assert mode.CAVE + len(res) <= mode.SURV_STATE
    assert len(mode.SURV_SLOTS) == 8
    assert (
        struct.unpack_from(">I", surv, mode.SURV_MAGIC_AT - mode.SURV_CODE)[0]
        == mode.SURV_MAGIC
    )
    solo_off = mode.SOLO_FILE_AT - mode.SURV_CODE
    assert surv[solo_off : solo_off + 8] == b"SOLO.Z\x00\x00"

    partner_row = mode.drawing.PALETTE + mode.PARTNER_BANK * 32
    with (
        patch.object(mode.drawing, "BANK", solo.P2_BANK),
        patch.object(mode.contact, "ROW", partner_row),
        patch.object(mode.contact, "P1_ROW", solo.P2_ROW),
    ):
        _, _, one = solo.area_solo()
        cart = solo.extra_solo(
            {}, bytes(480 * 31), mode.SOLO_SECOND, one, linn=True, talk=True
        )
    assert len(cart) <= mode.CELLS - mode.EXTRA


def test_dramatic_battle_submenu_flow_and_cancel() -> None:
    _res, lbl, surv, surv_lbl, _partner = make_full()
    mem: dict[int, int] = {}
    poke(mem, 0x06063CD4, bytes(4))
    poke(mem, mode.SURV_STATE, bytes(12))
    poke(mem, lbl["rows"], bytes(40))
    poke(mem, mode.MENU_PLANE, bytes(0x780 * 4))
    printed: list[int] = []
    painted: list[tuple[int, int, int]] = []
    sfx: list[tuple[int, int]] = []
    cpu = Live(surv, mode.SURV_CODE, mem)
    cpu.stubs[mode.PRINT] = lambda c: printed.append(c.r[4])
    cpu.stubs[mode.PAINT] = lambda c: painted.append((c.r[4], c.r[5], c.r[6]))
    cpu.stubs[mode.MENU_SFX] = lambda c: sfx.append((c.r[4], c.r[5]))

    def press(btns: int, row: int = mode.ROW) -> int:
        cpu.store(MENU_OBJ, row, 1)
        poke(cpu.bytes_at, MENU_OBJ + 2, struct.pack(">H", btns))
        cpu.r[4], cpu.pr, cpu.r[15] = MENU_OBJ, 0x06000000, 0x06010000
        return int(cpu.run(mode.SURV_SLOTS["move"], limit=8000))

    # Row 6 + A -> open Dramatic submenu (sub_mode=2, sub_choice=0 TEAM UP).
    assert press(0x0400) == 0x06000000
    assert cpu.bytes(mode.SURV_STATE + 8, 4) == bytes((2, 0, 0, 0))
    assert printed[0] == surv_lbl["drama_head"]
    assert printed[1] == surv_lbl["drama_opt0"]
    assert printed[2] == surv_lbl["drama_opt1"]
    assert printed[3] == surv_lbl["drama_cap_blank"]
    assert cpu.read(printed[1] + 4, 2) == 0
    assert cpu.read(printed[2] + 4, 2) == 10
    assert sfx == [(0xFF, 3)]

    # DOWN -> GO SOLO (sub_choice=1) shows caption.
    printed.clear()
    assert press(0x2000) == 0x06000000
    assert cpu.read(mode.SURV_STATE + 9, 1) == 1
    assert printed[-1] == surv_lbl["drama_cap"]
    assert cpu.read(printed[0] + 4, 2) == 10
    assert cpu.read(printed[1] + 4, 2) == 0

    # B cancels -> clears state, redraws 10 rows, highlights row 6.
    printed.clear()
    painted.clear()
    assert press(0x0100) == 0x06000000
    assert cpu.bytes(mode.SURV_STATE + 8, 4) == bytes(4)
    assert len(printed) == 10
    assert painted == [(2, 2, 11), (mode.ROW, mode.ROW, 0)]

    # Confirm TEAM UP (drama_pick=0) -> drama sets G+FLAG=2.
    assert press(0x0400) == 0x06000000
    assert press(0x0400) == mode.MOVE
    assert cpu.bytes(mode.SURV_STATE + 8, 4) == bytes((0, 0, 0, 0))
    assert lbl["drama"] >= mode.CAVE

    # Confirm GO SOLO (drama_pick=1) -> drama_action receives r6=3.
    assert press(0x0400) == 0x06000000
    assert press(0x2000) == 0x06000000
    assert press(0x0400) == mode.MOVE
    assert cpu.bytes(mode.SURV_STATE + 8, 4) == bytes((0, 0, 0, 1))


@pytest.mark.parametrize(("drama_pick", "want_flag"), [(0, 2), (1, 3)])
def test_drama_entry_sets_flag_and_clears_state(
    drama_pick: int, want_flag: int
) -> None:
    res, lbl, surv, _surv_lbl, _partner = make_full()
    mem: dict[int, int] = {}
    poke(mem, mode.SURV_STATE, bytes([1] * 11 + [drama_pick]))
    rcpu = Live(res, mode.CAVE, mem)
    rcpu.pr, rcpu.r[15] = 0x06000000, 0x06010000
    assert rcpu.run(lbl["drama"], limit=400) == mode.SURV_SLOTS["drama_action"]
    assert rcpu.r[6] == want_flag
    assert rcpu.bytes(mode.SURV_STATE, 12) == bytes(12)

    scpu = Live(surv, mode.SURV_CODE, mem)
    scpu.r[6] = rcpu.r[6]
    scpu.r[15] = 0x0600FFFC
    poke(scpu.bytes_at, 0x0600FFFC, struct.pack(">I", 0x06000000))
    assert scpu.run(mode.SURV_SLOTS["drama_action"], limit=400) == mode.AKUMA_START
    assert scpu.read(mode.G + mode.FLAG, 1) == want_flag
    assert scpu.read(mode.G + mode.HUMANS, 1) == 1
    assert scpu.r[4] == 1


@pytest.mark.parametrize(
    ("flag", "surv_byte", "bypass"),
    [
        (0, 0, True),
        (1, 0, True),
        (2, 0, False),  # Team Up
        (3, 0, True),  # Go Solo skips partner prompt
        (0, mode.SURV_DRAMATIC, False),  # Dramatic Survival
    ],
)
def test_select_hooks_bypass_partner_pick_for_go_solo(
    flag: int, surv_byte: int, bypass: bool
) -> None:
    _res, lbl, _surv, _surv_lbl, _partner = make_full()
    code, s_lbl = mode.select_hooks(0x0608C000, lbl["pick"], lbl["select_name"], True)
    for hook, stock in (
        ("roster", mode.ROSTER),
        ("picked", mode.PICKED),
        ("nameplate", mode.NAMEPLATE),
    ):
        mem: dict[int, int] = {
            mode.G + mode.FLAG: flag,
            mode.G + mode.SURVIVAL: surv_byte,
            mode.G + mode.HUMAN: 0,
            mode.G + mode.PLAYING: 0,
        }
        poke(mem, mode.PAD + 4, bytes(16))
        poke(mem, 0x06051134 + 64, struct.pack(">I", mode.P1))
        mem[0x06051134 + 5] = 0
        cpu = Live(code, 0x0608C000, mem)
        cpu.r[4], cpu.pr, cpu.r[15] = 0x06051134, 0x06000000, 0x06010000
        if bypass:
            assert cpu.run(s_lbl[hook], limit=200) == stock
        else:
            # Verify it does not immediately bounce to stock for Team Up / Surv.
            hit = cpu.run(s_lbl[hook], stops=(stock, mode.ROSTER, mode.WRITE), limit=80)
            if hook == "roster":
                assert hit in (mode.ROSTER, mode.WRITE)


def test_resident_routes_go_solo_and_team_up() -> None:
    res, lbl, _surv, _surv_lbl, _partner = make_full()
    for flag, want_file in (
        (mode.DRAMATIC, lbl["file"]),
        (mode.GO_SOLO, mode.SOLO_FILE_AT),
    ):
        loaded: list[int] = []
        mem: dict[int, int] = {
            mode.G + mode.FLAG: flag,
            mode.G + mode.SURVIVAL: 0,
            0xFFFFFE92: 0,
        }
        cpu = Live(res, mode.CAVE, mem)
        cpu.stubs[mode.LOADER] = lambda c, out=loaded: out.append(c.r[4])
        cpu.stubs[mode.base.P2_CODE] = lambda _c: None
        cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
        assert cpu.run(lbl["fighters"], limit=300) == 0x06000000
        assert loaded == [want_file]

    # opponent calls solo_pair only on GO_SOLO (3), preserving G in r4.
    for flag, want_stop in (
        (mode.DRAMATIC, mode.LAST_STAGE),
        (mode.GO_SOLO, mode.SURV_SLOTS["solo_pair"]),
    ):
        mem = {
            mode.G + mode.FLAG: flag,
            mode.G + mode.CONTINUES: 0,
            mode.P2 + mode.FIGHTER: 0x0A,
            mode.STAGES + 0x0A: 0x0A,
        }
        cpu = Live(res, mode.CAVE, mem)
        cpu.r[4], cpu.pr, cpu.r[15] = mode.G, 0x06000000, 0x06010000
        assert cpu.run(lbl["opponent"], limit=300) == want_stop

    # join blocks Pad 2 challenger in both Team Up (2) and Go Solo (3).
    for flag in (mode.DRAMATIC, mode.GO_SOLO):
        cpu = Live(res, mode.CAVE, {mode.G + mode.FLAG: flag})
        cpu.r[5], cpu.pr, cpu.r[15] = mode.P2, 0x06000000, 0x06010000
        assert cpu.run(lbl["join"], limit=100) == 0x06000000

    # stage installs DRAMA/SOLO hooks in both 2 and 3.
    for flag in (mode.DRAMATIC, mode.GO_SOLO):
        installed = False

        def mark_install(_c: object) -> None:
            nonlocal installed
            installed = True

        mem = {mode.G + mode.FLAG: flag, mode.G + mode.SURVIVAL: 0}
        cpu = Live(res, mode.CAVE, mem)
        cpu.stubs[mode.SLOTS["install"]] = mark_install
        cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
        assert cpu.run(lbl["stage"], limit=200) == mode.LOAD_STAGE
        assert installed


def test_solo_pair_wraparound_duplicates_and_continue_cache() -> None:
    _res, _lbl, surv, _surv_lbl, _partner = make_full()
    course = [0x01, 0x01, 0x03, 0x04, 0x05, 0x06, 0x07, 0x00]

    def run_pair(
        mem: dict[int, int],
        match: int,
        lead: int,
        mask: int,
    ) -> tuple[int, int, int, bytes]:
        poke(mem, mode.G + mode.COURSE_LIST, bytes(course))
        poke(mem, mode.G + mode.SURV_MATCH, struct.pack(">H", match))
        poke(mem, mode.G + mode.DEFEATED_MASK, struct.pack(">I", mask))
        mem[mode.P2 + mode.FIGHTER] = lead
        cpu = Live(surv, mode.SURV_CODE, mem)
        cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
        assert cpu.run(mode.SURV_SLOTS["solo_pair"], limit=400) == 0x06000000
        return (
            cpu.read(mode.P2 + mode.FIGHTER, 1),
            cpu.read(mode.SOLO_SECOND, 1),
            struct.unpack(">H", cpu.bytes(mode.G + mode.SURV_MATCH, 2))[0],
            cpu.bytes(mode.SOLO_CACHE, 8),
        )

    # Fresh Fight 0 with duplicate course[0]==course[1]==0x01 scans forward to 0x03.
    mem: dict[int, int] = {}
    poke(mem, mode.SOLO_CACHE, bytes(8))
    lead, second, match, cache = run_pair(mem, 0, 0x01, 0x00000000)
    assert (lead, second, match) == (0x01, 0x03, 0)

    # Continue retry: same mask restores cache even if stock changed P2/match.
    poke(mem, mode.SOLO_CACHE, cache)
    lead, second, match, _ = run_pair(mem, 5, 0x09, 0x00000000)
    assert (lead, second, match) == (0x01, 0x03, 0)

    # Advance after win (mask changed) -> Fight 7 wraps around to course[0] == 0x01.
    poke(mem, mode.SOLO_CACHE, cache)
    lead, second, match, _ = run_pair(mem, 7, 0x00, 0x000000FE)
    assert (lead, second, match) == (0x00, 0x01, 7)


@pytest.mark.parametrize(("flag", "want_step"), [(1, 5), (2, 6), (3, 6)])
def test_select_wipe_step_handles_go_solo(flag: int, want_step: int) -> None:
    _res, lbl, _surv, _surv_lbl, _partner = make_full()
    code, s_lbl = mode.select_hooks(0x0608C000, lbl["pick"], lbl["select_name"], True)
    mem: dict[int, int] = {}
    poke(mem, mode.MAJOR, bytes([0xAA] * 24))
    poke(mem, mode.MAJOR + 4, struct.pack(">H", 4))
    cpu = Live(code, 0x0608C000, mem)
    cpu.r[3], cpu.r[4], cpu.r[5] = flag, mode.MAJOR, 0
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(s_lbl["wipe_step"], limit=200) == 0x06000000
    assert struct.unpack(">H", cpu.bytes(mode.MAJOR + 4, 2))[0] == want_step
    assert struct.unpack(">H", cpu.bytes(mode.MAJOR + 16, 2))[0] == want_step
    for off in (6, 8, 10, 18, 20, 22):
        assert struct.unpack(">H", cpu.bytes(mode.MAJOR + off, 2))[0] == 0


@pytest.mark.parametrize(
    ("flag", "versus", "want_pc"),
    [
        (0, 0, 0x06068FE6),  # normal: Cammy roster
        (1, 0, 0x06068FEC),  # Akuma Mode: stock roster (no Cammy)
        (2, 0, 0x06068FE6),  # Team Up: Cammy roster
        (3, 0, 0x06068FE6),  # Go Solo: Cammy roster
        (0, 1, 0x06068FEC),  # Versus: stock roster
        (3, 1, 0x06068FEC),  # Versus bit set: stock roster
    ],
)
def test_select_cammy_gate_only_skips_akuma_mode(
    flag: int, versus: int, want_pc: int
) -> None:
    _res, lbl, _surv, _surv_lbl, _partner = make_full()
    code, s_lbl = mode.select_hooks(0x0608C000, lbl["pick"], lbl["select_name"], True)
    cpu = Live(code, 0x0608C000, {mode.G + 0x2F: versus})
    cpu.r[2], cpu.r[7], cpu.pr, cpu.r[15] = mode.G, flag, 0x06000000, 0x06010000
    assert cpu.run(s_lbl["cammy_gate"], limit=200) == want_pc
