"""Unit tests for Dramatic Survival two-fight prototype (DRA-033, EXP-0156)."""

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
CHUN_LI = 0x04


def test_survival_off_preserves_resident_and_extra_sizes() -> None:
    base_res, base_lbl = mode.resident()
    surv_res, surv_lbl = mode.resident(survival=True, partner=CHUN_LI)
    assert mode.CAVE + len(surv_res) <= mode.CAVE_END
    assert len(surv_res) > len(base_res)
    assert "fighters" in base_lbl and "fighters" in surv_lbl

    labels_off: dict[str, int] = {}
    labels_on: dict[str, int] = {}
    cart_off = mode.extra({}, bytes(480 * 31), CHUN_LI, labels_out=labels_off)
    cart_on = mode.extra(
        {}, bytes(480 * 31), CHUN_LI, survival=True, labels_out=labels_on
    )
    assert "surv_recover" not in labels_off
    assert "surv_recover" in labels_on
    assert len(cart_on) <= mode.CELLS - mode.EXTRA
    assert len(cart_on) > len(cart_off)


@pytest.mark.parametrize(
    (
        "p1_hp",
        "third_hp",
        "total",
        "want_p1_dead",
        "want_3rd_dead",
        "want_handoff",
        "want_3rd_life",
        "want_p1_life",
    ),
    [
        (40, 70, 50, 0, 0, 0, 120, 40),  # both alive, uncapped
        (120, 110, 55, 0, 0, 0, 144, 120),  # both alive, capped at 144
        (60, -1, 55, 0, 1, 0, -1, 60),  # partner KO'd, P1 survives
        (-1, 50, 55, 1, 0, 1, -1, 50),  # P1 KO'd, partner survives -> handoff
        (-1, -1, 55, 1, 1, 0, -1, -1),  # double KO
    ],
)
def test_surv_recover_handles_all_ko_states(
    p1_hp: int,
    third_hp: int,
    total: int,
    want_p1_dead: int,
    want_3rd_dead: int,
    want_handoff: int,
    want_3rd_life: int,
    want_p1_life: int,
) -> None:
    labels: dict[str, int] = {}
    code = mode.extra({}, bytes(480 * 31), CHUN_LI, survival=True, labels_out=labels)
    memory: dict[int, int] = {mode.G + mode.SURVIVAL: mode.SURV_DRAMATIC}
    poke(memory, mode.RECOVER_TOTAL, struct.pack(">H", total))
    poke(memory, mode.P1 + mode.LIFE, struct.pack(">2h", p1_hp, p1_hp))
    poke(memory, mode.THIRD + mode.LIFE, struct.pack(">2h", third_hp, third_hp))
    poke(memory, mode.SURV_STATE, bytes(12))

    cpu = Live(code, mode.EXTRA, memory)
    cpu.stubs[mode.RECOVER_CALC] = lambda _c: None
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(labels["surv_recover"], limit=500) == 0x06000000
    assert cpu.read(mode.SURV_STATE, 1) == 1
    assert cpu.read(mode.SURV_STATE + 1, 1) == want_p1_dead
    assert cpu.read(mode.SURV_STATE + 2, 1) == want_3rd_dead
    assert cpu.read(mode.SURV_STATE + 3, 1) == want_handoff
    got_3rd = struct.unpack(">h", cpu.bytes(mode.SURV_STATE + 6, 2))[0]
    assert got_3rd == want_3rd_life
    got_p1_c, got_p1_e = struct.unpack(">2h", cpu.bytes(mode.P1 + mode.LIFE, 4))
    assert (got_p1_c, got_p1_e) == (want_p1_life, want_p1_life)


def test_survival_art_and_fighters_hooks() -> None:
    code, at = mode.resident(survival=True, partner=CHUN_LI)
    calls: list[int] = []

    # Match 0 at `art` clears stale SURV_STATE and returns to LOAD_ART.
    mem0: dict[int, int] = {
        mode.G + mode.SURVIVAL: mode.SURV_DRAMATIC,
        0xFFFFFE92: 0,
    }
    poke(mem0, mode.G + mode.SURV_MATCH, struct.pack(">H", 0))
    poke(mem0, mode.SURV_STATE, b"\x01\x01\x01\x01" + bytes(8))
    cpu0 = Live(code, mode.CAVE, mem0)
    for target in (mode.LOADER, mode.base.P2_CODE, mode.SLOTS["install"]):
        cpu0.stubs[target] = lambda _c, t=target: calls.append(t)
    cpu0.pr, cpu0.r[15] = 0x06000000, 0x06010000
    assert cpu0.run(at["art"], limit=500) == mode.LOAD_ART
    assert cpu0.bytes(mode.SURV_STATE, 12) == bytes(12)

    # With both partners alive (SURV_STATE cleared), `fighters` loads DRAMA.Z.
    assert cpu0.run(at["fighters"], limit=500) == 0x06000000
    assert mode.LOADER in calls and mode.base.P2_CODE in calls

    # Match 1 with handoff at `art` promotes partner (Chun-Li) into P1 and
    # updates ranking fields before LOAD_ART runs, clearing handoff flag only.
    calls.clear()
    mem1: dict[int, int] = {
        mode.G + mode.SURVIVAL: mode.SURV_DRAMATIC,
        mode.P1 + mode.FIGHTER: 0x00,
        mode.P1 + mode.RANK_FIGHTER: 0x00,
        mode.P1 + mode.RANK_COSTUME: 0x03,
    }
    poke(mem1, mode.G + mode.SURV_MATCH, struct.pack(">H", 1))
    poke(mem1, mode.SURV_STATE, bytes([1, 1, 0, 1]) + bytes(8))
    cpu1 = Live(code, mode.CAVE, mem1)
    for target in (mode.LOADER, mode.base.P2_CODE, mode.SLOTS["install"]):
        cpu1.stubs[target] = lambda _c, t=target: calls.append(t)
    cpu1.pr, cpu1.r[15] = 0x06000000, 0x06010000
    assert cpu1.run(at["art"], limit=500) == mode.LOAD_ART
    assert cpu1.read(mode.P1 + mode.FIGHTER, 1) == CHUN_LI
    assert cpu1.read(mode.P1 + mode.RANK_FIGHTER, 1) == CHUN_LI
    assert cpu1.read(mode.P1 + mode.RANK_COSTUME, 1) == 0
    assert cpu1.read(mode.SURV_STATE + 3, 1) == 0
    assert cpu1.read(mode.SURV_STATE + 1, 1) == 1

    # Once p1_dead or third_dead is set, `fighters` and `stage` take stock paths.
    assert cpu1.run(at["fighters"], limit=500) == mode.LOAD_FIGHTERS
    assert mode.LOADER not in calls
    assert cpu1.run(at["stage"], limit=200) == mode.LOAD_STAGE
    assert mode.SLOTS["install"] not in calls
