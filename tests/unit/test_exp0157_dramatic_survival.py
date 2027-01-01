"""Unit tests for full Dramatic Survival integration (DRA-033, EXP-0157)."""

import struct
from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)

mode = import_module("research.experiments.EXP-0093.dramatic")
Live = import_module("tests.unit.test_exp0093_dramatic").Live

CURSOR_1, CURSOR_2 = 0x06050000, 0x06050100
SELECT_AT = 0x0608C000
MENU_OBJ = 0x06051000


def make_full() -> tuple[bytes, dict[str, int], bytes, dict[str, int]]:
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
    assert lbl["pick"] == base_lbl["pick"]
    s_lbl: dict[str, int] = {}
    surv = mode.surv_payload(lbl["rows"], partner, s_lbl)
    assert mode.CAVE + len(res) <= mode.SURV_STATE
    return res, lbl, surv, s_lbl


def test_full_resident_fits_before_surv_state() -> None:
    res, _lbl, surv, _ = make_full()
    assert mode.CAVE + len(res) <= mode.SURV_STATE
    assert len(surv) < 0x1000
    assert (
        struct.unpack_from(">I", surv, len(mode.SURV_SLOTS) * 4)[0] == mode.SURV_MAGIC
    )


def test_print_loads_surv_z_once_on_4mb_only() -> None:
    res, lbl, _, _ = make_full()
    # Without 4 MiB: clears SURV_STATE+8..11, never calls LOADER, never touches CS0.
    mem_no: dict[int, int] = {mode.CARTRIDGE: 0x00, 0xFFFFFE92: 0}
    poke(mem_no, mode.SURV_STATE + 8, b"\x01\x01\x01\x01")
    cpu_no = Live(res, mode.CAVE, mem_no)
    calls: list[int] = []
    cpu_no.stubs[mode.LOADER] = lambda c: calls.append(c.r[5])
    cpu_no.r[4], cpu_no.pr, cpu_no.r[15] = 0x0604CCEC, 0x06000000, 0x06010000
    assert cpu_no.run(lbl["print"], limit=300) == mode.PRINT
    assert cpu_no.bytes(mode.SURV_STATE + 8, 4) == bytes(4)
    assert calls == []

    # With 4 MiB and magic absent: calls LOADER(SURV.Z, SURV_CODE).
    mem_4: dict[int, int] = {mode.CARTRIDGE: mode.FOUR_MIB, 0xFFFFFE92: 0}
    poke(mem_4, mode.SURV_MAGIC_AT, bytes(4))
    cpu_4 = Live(res, mode.CAVE, mem_4)
    cpu_4.stubs[mode.LOADER] = lambda c: calls.append(c.r[5])
    cpu_4.r[4], cpu_4.pr, cpu_4.r[15] = 0x0604CCEC, 0x06000000, 0x06010000
    assert cpu_4.run(lbl["print"], limit=400) == mode.PRINT
    assert calls == [mode.SURV_CODE]

    # With magic present: skips LOADER.
    calls.clear()
    poke(mem_4, mode.SURV_MAGIC_AT, struct.pack(">I", mode.SURV_MAGIC))
    cpu_4b = Live(res, mode.CAVE, mem_4)
    cpu_4b.stubs[mode.LOADER] = lambda c: calls.append(c.r[5])
    cpu_4b.r[4], cpu_4b.pr, cpu_4b.r[15] = 0x0604CCEC, 0x06000000, 0x06010000
    assert cpu_4b.run(lbl["print"], limit=400) == mode.PRINT
    assert calls == []


@pytest.mark.parametrize("cart", [0x00, 0x5A])  # no cart, 1 MiB
def test_move_no_4mb_goes_straight_to_stock_move(cart: int) -> None:
    res, lbl, _, _ = make_full()
    mem: dict[int, int] = {mode.CARTRIDGE: cart, MENU_OBJ: 4}
    poke(mem, MENU_OBJ + 2, struct.pack(">H", 0x0400))  # A on Survival row 4
    cpu = Live(res, mode.CAVE, mem)
    cpu.r[4], cpu.pr, cpu.r[15] = MENU_OBJ, 0x06000000, 0x06010000
    assert cpu.run(lbl["move"], limit=200) == mode.MOVE
    assert cpu.run(lbl["surv_action"], limit=200) == mode.SURV_ACTION


def test_surv_move_submenu_lifecycle() -> None:
    _, lbl, surv, _ = make_full()
    mem: dict[int, int] = {MENU_OBJ: 4}
    poke(mem, mode.SURV_STATE, bytes(12))
    poke(
        mem, lbl["rows"], struct.pack(">10I", *(0x0604CCEC + 12 * i for i in range(10)))
    )
    poke(mem, 0x06063CD4, struct.pack(">I", 0))  # 1 pad only (grey Versus on cancel)
    printed: list[int] = []
    painted: list[tuple[int, int, int]] = []
    sfx: list[tuple[int, int]] = []
    cpu = Live(surv, mode.SURV_CODE, mem)
    cpu.stubs[mode.PRINT] = lambda c: printed.append(c.r[4])
    cpu.stubs[mode.PAINT] = lambda c: painted.append((c.r[4], c.r[5], c.r[6]))
    cpu.stubs[mode.MENU_SFX] = lambda c: sfx.append((c.r[4], c.r[5]))

    def press(btns: int, row: int = 4) -> int:
        cpu.store(MENU_OBJ, row, 1)
        poke(cpu.bytes_at, MENU_OBJ + 2, struct.pack(">H", btns))
        cpu.r[4], cpu.pr, cpu.r[15] = MENU_OBJ, 0x06000000, 0x06010000
        return int(cpu.run(mode.SURV_SLOTS["move"], limit=8000))

    # Opening submenu on row 4 + A -> sub_mode=1, sub_choice=0.
    assert press(0x0400) == 0x06000000
    assert cpu.bytes(mode.SURV_STATE + 8, 3) == bytes((1, 0, 0))
    assert len(printed) == 4 and sfx == [(0xFF, 3)]
    assert cpu.read(printed[1] + 4, 2) == 0
    assert cpu.read(printed[2] + 4, 2) == 10

    # Wrap both ways without changing the pending choice until confirm.
    assert press(0x1000) == 0x06000000
    assert cpu.bytes(mode.SURV_STATE + 8, 3) == bytes((1, 2, 0))
    assert [cpu.read(addr + 4, 2) for addr in printed[-3:]] == [10, 10, 0]
    assert press(0x2000) == 0x06000000
    assert cpu.read(mode.SURV_STATE + 9, 1) == 0

    # DOWN toggles to DRAMATIC (1); UP toggles back to CLASSIC (0); DOWN -> 1.
    printed.clear()
    assert press(0x2000) == 0x06000000
    assert cpu.read(mode.SURV_STATE + 9, 1) == 1
    assert cpu.read(printed[0] + 4, 2) == 10
    assert cpu.read(printed[1] + 4, 2) == 0
    assert press(0x1000) == 0x06000000
    assert cpu.read(mode.SURV_STATE + 9, 1) == 0
    assert press(0x2000) == 0x06000000
    assert cpu.read(mode.SURV_STATE + 9, 1) == 1

    # B cancels -> clears state, redraws 10 rows, greys Versus, highlights row 4.
    printed.clear()
    painted.clear()
    assert press(0x0100) == 0x06000000
    assert cpu.bytes(mode.SURV_STATE + 8, 3) == bytes(3)
    assert len(printed) == 10
    assert painted == [(2, 2, 11), (4, 4, 0)]

    # Re-open, DOWN, A -> surv_pick=1, sub_mode=0, falls through to stock MOVE.
    assert press(0x0400) == 0x06000000
    assert press(0x2000) == 0x06000000
    assert press(0x0400) == mode.MOVE
    assert cpu.bytes(mode.SURV_STATE + 8, 3) == bytes((0, 0, 1))


def test_surv_action_classic_and_dramatic() -> None:
    _, _lbl, surv, _ = make_full()
    mem: dict[int, int] = {}
    poke(mem, mode.SURV_STATE, bytes([1, 1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0]))
    cpu = Live(surv, mode.SURV_CODE, mem)
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(mode.SURV_SLOTS["action"], limit=200) == mode.SURV_ACTION
    assert cpu.bytes(mode.SURV_STATE, 12) == bytes(12)

    poke(cpu.bytes_at, mode.SURV_STATE + 10, b"\x01")
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(mode.SURV_SLOTS["action"], limit=300) == mode.SURV_ACTION_SPAWN
    assert cpu.read(mode.G + mode.SURVIVAL, 1) == mode.SURV_DRAMATIC
    assert cpu.bytes(mode.SURV_STATE, 12) == bytes(12)
    assert cpu.r[15] == 0x06010000 - 4  # pr pushed for 0x06027720


def test_surv_art_handoff_preserves_chosen_palette() -> None:
    _, lbl, surv, _ = make_full()
    pick_at = lbl["pick"]
    mem: dict[int, int] = {
        mode.G + mode.SURVIVAL: mode.SURV_DRAMATIC,
        mode.P1 + mode.FIGHTER: 0x00,
    }
    poke(mem, mode.G + mode.SURV_MATCH, struct.pack(">H", 1))
    poke(mem, mode.SURV_STATE, bytes([1, 1, 0, 1]) + bytes(8))
    # pick = [VARIANT=1, CLASSIC=1, FIGHTER=0x1E (Cammy), COLOUR=3]
    poke(mem, pick_at, bytes((1, 1, 0x1E, 3)))
    cpu = Live(surv, mode.SURV_CODE, mem)
    pal_calls: list[tuple[int, int]] = []
    cpu.stubs[mode.LOAD_PALETTE] = lambda c: pal_calls.append(
        (c.read(mode.P1 + mode.FIGHTER, 1), c.read(mode.P1 + mode.COLOUR, 1))
    )
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(mode.SURV_SLOTS["art"], limit=300) == mode.LOAD_ART
    assert pal_calls == [(0x1E, 3)]
    assert cpu.read(mode.P1 + mode.FIGHTER, 1) == 0x1E
    assert cpu.read(mode.P1 + mode.RANK_FIGHTER, 1) == 0x1E
    assert cpu.read(mode.P1 + mode.CLASSIC, 1) == 1
    assert cpu.read(mode.P1 + mode.VARIANT, 1) == 1
    assert cpu.read(mode.P1 + mode.COLOUR, 1) == 3
    assert cpu.read(mode.P1 + mode.RANK_COSTUME, 1) == 0x13
    assert cpu.read(mode.SURV_STATE + 3, 1) == 0


def test_surv_rank_isolates_dramatic_survival() -> None:
    res, lbl, surv, _ = make_full()
    obj = 0x06052000
    # Classic Survival (G+0x33 == 1) goes to stock RANK_CHECK.
    mem_c: dict[int, int] = {mode.G + mode.SURVIVAL: 1}
    cpu_c = Live(res, mode.CAVE, mem_c)
    cpu_c.r[5], cpu_c.pr, cpu_c.r[15] = obj, 0x06000000, 0x06010000
    assert cpu_c.run(lbl["surv_rank"], limit=200) == mode.RANK_CHECK

    # Dramatic Survival (G+0x33 == 2) dispatches to SURV.Z rank skip.
    mem_d: dict[int, int] = {mode.G + mode.SURVIVAL: mode.SURV_DRAMATIC, obj + 0xA5: 2}
    cpu_d = Live(res, mode.CAVE, mem_d)
    cpu_d.r[5], cpu_d.pr, cpu_d.r[15] = obj, 0x06000000, 0x06010000
    assert cpu_d.run(lbl["surv_rank"], limit=200) == mode.SURV_SLOTS["rank"]

    scpu = Live(surv, mode.SURV_CODE, mem_d)
    scpu.r[5], scpu.pr, scpu.r[15] = obj, 0x06000000, 0x06010000
    assert scpu.run(mode.SURV_SLOTS["rank"], limit=200) == mode.RANK_SKIP
    assert scpu.bytes(mode.RANK_SLOTS, 4) == bytes((6, 6, 6, 6))
    assert scpu.read(obj + 0xA5, 1) == 3


def test_select_hooks_support_dramatic_survival_and_save_colour() -> None:
    _, lbl, _, _ = make_full()
    code, s_at = mode.select_hooks(SELECT_AT, lbl["pick"], lbl["select_name"], True)
    mem: dict[int, int] = {
        mode.G + mode.FLAG: 0,
        mode.G + mode.SURVIVAL: mode.SURV_DRAMATIC,
        mode.G + mode.PLAYING: 3,
        mode.G + mode.HUMAN: 1,
        mode.P2 + mode.FIGHTER: 0x1E,
        mode.P2 + mode.COLOUR: 4,
    }
    poke(mem, CURSOR_2 + 64, struct.pack(">I", mode.P2))
    poke(mem, mode.P2 + mode.VARIANT, bytes((2, 1)))
    poke(mem, mode.PAD, bytes(24))
    writes: list[int] = []
    cpu = Live(code, SELECT_AT, mem)
    cpu.stubs[mode.ROSTER] = lambda c: c.store(mode.G + mode.HUMAN, 3, 1)
    cpu.stubs[mode.WRITE] = lambda c: writes.append(c.r[7])
    cpu.r[4], cpu.pr, cpu.r[15] = CURSOR_2, 0x06000000, 0x06010000
    assert cpu.run(s_at["roster"], limit=400) == 0x06000000
    assert cpu.bytes(lbl["pick"], 4) == bytes((2, 1, 0x1E, 4))
    assert writes == [mode.SURV_SELECT_NAME]

    # Classic Survival (G+0x33 == 1) takes stock ROSTER and 1P spawner untouched.
    mem_c: dict[int, int] = {mode.G + mode.FLAG: 0, mode.G + mode.SURVIVAL: 1}
    cpu_c = Live(code, SELECT_AT, mem_c)
    cpu_c.r[4], cpu_c.pr, cpu_c.r[15] = CURSOR_1, 0x06000000, 0x06010000
    assert cpu_c.run(s_at["roster"], limit=200, stops=(mode.ROSTER,)) == mode.ROSTER
    assert cpu_c.run(s_at["spawner"], limit=200) == 0x06067C60
    assert cpu.run(s_at["spawner"], limit=200) == 0x060678DE


@pytest.mark.parametrize(
    ("flag", "surv_flag"),
    [(mode.DRAMATIC, 0), (0, mode.SURV_DRAMATIC)],
)
@pytest.mark.parametrize("child_ptr", [0x06052024, 0])
def test_select_hooks_picked_marks_partner_rest7_for_free(
    flag: int, surv_flag: int, child_ptr: int
) -> None:
    _, lbl, _, _ = make_full()
    code, s_at = mode.select_hooks(SELECT_AT, lbl["pick"], lbl["select_name"], True)
    mem: dict[int, int] = {
        mode.G + mode.FLAG: flag,
        mode.G + mode.SURVIVAL: surv_flag,
        mode.G + mode.HUMAN: 3,
    }
    poke(mem, CURSOR_2 + 64, struct.pack(">I", mode.P2))
    poke(mem, CURSOR_2 + 60, struct.pack(">I", child_ptr))
    if child_ptr:
        mem[child_ptr] = 1
    cpu = Live(code, SELECT_AT, mem)
    cpu.r[4], cpu.pr, cpu.r[15] = CURSOR_2, 0x06000000, 0x06010000
    assert cpu.run(s_at["picked"], limit=200) == 0x06000000
    assert cpu.read(CURSOR_2 + 4, 1) == 2
    assert cpu.read(mode.G + mode.HUMAN, 1) == 1
    if child_ptr:
        assert cpu.read(child_ptr, 1) == 2


def test_surv_stage_both_alive_and_pad2_solo_handoff() -> None:
    _, _, surv, _ = make_full()

    # Both alive -> calls SLOTS["install"], then jumps to LOAD_STAGE.
    mem_both: dict[int, int] = {}
    poke(mem_both, mode.SURV_STATE, bytes([1, 0, 0, 0, 0, 0]) + bytes(6))
    cpu_both = Live(surv, mode.SURV_CODE, mem_both)
    called: list[int] = []
    cpu_both.stubs[mode.SLOTS["install"]] = lambda c: called.append(c.r[4])
    cpu_both.r[4], cpu_both.pr, cpu_both.r[15] = 0x13, 0x06000000, 0x06010000
    assert cpu_both.run(mode.SURV_SLOTS["stage"], limit=200) == mode.LOAD_STAGE
    assert called == [0x13]

    # Partner solo, pad2_solo == 0 -> jumps directly to LOAD_STAGE, P1+2 untouched.
    mem_p1: dict[int, int] = {mode.P1 + 2: 0}
    poke(mem_p1, mode.SURV_STATE, bytes([1, 1, 0, 0, 0, 0]) + bytes(6))
    cpu_p1 = Live(surv, mode.SURV_CODE, mem_p1)
    cpu_p1.r[4], cpu_p1.pr, cpu_p1.r[15] = 0x13, 0x06000000, 0x06010000
    assert cpu_p1.run(mode.SURV_SLOTS["stage"], limit=200) == mode.LOAD_STAGE
    assert cpu_p1.read(mode.P1 + 2, 1) == 0

    # Partner solo, pad2_solo == 1 -> installs one-shot surv_pad2 hook at 0x0607647C.
    mem_p2: dict[int, int] = {
        mode.G + mode.SURVIVAL: mode.SURV_DRAMATIC,
        mode.P1 + 2: 0,
    }
    poke(mem_p2, mode.SURV_STATE, bytes([1, 1, 0, 0, 1, 1]) + bytes(6))
    poke(mem_p2, mode.SETUP_PAD_LITERAL, struct.pack(">I", mode.SETUP_PAD_STOCK))
    cpu_p2 = Live(surv, mode.SURV_CODE, mem_p2)
    cpu_p2.r[4], cpu_p2.pr, cpu_p2.r[15] = 0x13, 0x06000000, 0x06010000
    assert cpu_p2.run(mode.SURV_SLOTS["stage"], limit=200) == mode.LOAD_STAGE
    assert cpu_p2.r[4] == 0x13
    assert cpu_p2.read(mode.SETUP_PAD_LITERAL, 4) == mode.SURV_SLOTS["pad2"]

    # surv_pad2 on P2's call sets P1+2 = 1 and keeps 0x0607647C armed for P1.
    cpu_p2.r[4], cpu_p2.pr, cpu_p2.r[15] = mode.P2, 0x06000000, 0x06010000
    assert cpu_p2.run(mode.SURV_SLOTS["pad2"], limit=200) == mode.SETUP_PAD_STOCK
    assert cpu_p2.r[4] == mode.P2
    assert cpu_p2.read(mode.P1 + 2, 1) == 1
    assert cpu_p2.read(mode.SETUP_PAD_LITERAL, 4) == mode.SURV_SLOTS["pad2"]

    # Simulate 0x06076392 clearing P1+2 = 0; P1's call sets P1+2 = 1 and restores stock.
    cpu_p2.store(mode.P1 + 2, 0, 1)
    cpu_p2.r[4], cpu_p2.pr, cpu_p2.r[15] = mode.P1, 0x06000000, 0x06010000
    assert cpu_p2.run(mode.SURV_SLOTS["pad2"], limit=200) == mode.SETUP_PAD_STOCK
    assert cpu_p2.r[4] == mode.P1
    assert cpu_p2.read(mode.SETUP_PAD_LITERAL, 4) == mode.SETUP_PAD_STOCK
    assert cpu_p2.read(mode.P1 + 2, 1) == 1

    # surv_pad2 in Classic Survival restores 0x0607647C and leaves P1+2 == 0.
    mem_c: dict[int, int] = {mode.G + mode.SURVIVAL: 1, mode.P1 + 2: 0}
    poke(mem_c, mode.SURV_STATE, bytes([1, 1, 0, 0, 1, 1]) + bytes(6))
    poke(mem_c, mode.SETUP_PAD_LITERAL, struct.pack(">I", mode.SURV_SLOTS["pad2"]))
    cpu_c = Live(surv, mode.SURV_CODE, mem_c)
    cpu_c.r[4], cpu_c.pr, cpu_c.r[15] = mode.G, 0x06000000, 0x06010000
    assert cpu_c.run(mode.SURV_SLOTS["pad2"], limit=200) == mode.SETUP_PAD_STOCK
    assert cpu_c.read(mode.SETUP_PAD_LITERAL, 4) == mode.SETUP_PAD_STOCK
    assert cpu_c.read(mode.P1 + 2, 1) == 0


@pytest.mark.parametrize(
    ("pick_colour", "p1_set", "want_set"),
    [
        (1, None, 1),  # A with non-matching P1 -> set 1
        (0, None, 0),  # X with non-matching P1 -> set 0
        (1, 1, 0),  # A colliding with P1 set 1 -> falls back to set 0
        (0, 0, 1),  # X colliding with P1 set 0 -> bumps to set 1
    ],
)
def test_chosen_partner_non_cammy_uses_picked_colour_and_avoids_p1(
    pick_colour: int, p1_set: int | None, want_set: int
) -> None:
    from unittest.mock import patch

    indirect_paint_at = import_module(
        "tests.unit.test_exp0093_dramatic"
    ).indirect_paint_at
    chun = 0x04
    sets = bytearray(b"".join(struct.pack(">H", n) * 16 for n in range(15 * 31)))
    base_off = chun * mode.COLOUR_SETS * mode.COLOUR_SET
    set0 = sets[base_off : base_off + 32]
    set1 = sets[base_off + mode.COLOUR_SET : base_off + mode.COLOUR_SET + 32]
    pick_addr = 0x0600B558
    partner = pick_addr + 2
    p1_row = bytes(32) if p1_set is None else (set0 if p1_set == 0 else set1)
    memory: dict[int, int] = {
        mode.P1 + mode.FIGHTER: 0x00,
        mode.P2 + mode.FIGHTER: 0x01,
        pick_addr: pick_colour,
        pick_addr + 1: 0,
        partner: chun,
        partner + 1: pick_colour,
    }
    poke(memory, mode.contact.P1_ROW, bytes(p1_row))
    poke(memory, mode.COLOURS, bytes(sets))
    row = mode.drawing.PALETTE + 32 * mode.PARTNER_BANK
    with patch.object(mode.contact, "ROW", row):
        code = mode.extra({}, bytes(sets), partner)
        cpu = Live(code, mode.EXTRA, memory)
        cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
        cpu.run(indirect_paint_at(code), limit=2000)
    assert cpu.bytes(row, 32) == (set0 if want_set == 0 else set1)
