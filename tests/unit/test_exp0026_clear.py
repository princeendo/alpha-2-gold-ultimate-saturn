"""Synthetic execution of the EXP-0026 post-clear and challenger routines."""

from importlib import import_module

import pytest

from tests.unit.sh2_cpu import Cpu

build = import_module("research.experiments.EXP-0026.build_clear")

STATE_BASE = 0x0604F384  # r14 at both call sites
SUBSTATE = 0x0604F368
ENDING_RETURN = 0x0602F95E  # PR after the jsr at 0x0602F95A
GUARD_RETURN = 0x0601EA14  # PR after the jsr at 0x0601EA10
SHIN_CHECK = 0x060243A6
STACK = 0x06001000


def make_cpu(code: bytes, base: int, bytes_at: dict[int, int]) -> Cpu:
    cpu = Cpu(code, base, bytes_at)
    cpu.r[14], cpu.r[15] = STATE_BASE, STACK
    cpu.stubs[SHIN_CHECK] = clobber_r4  # Stand-in that clobbers r4 and returns.
    return cpu


def clobber_r4(cpu: Cpu) -> None:
    cpu.r[4] = 0xDEADBEEF


def run_ending(ending_id: int) -> tuple[int, int, dict[int, int], int]:
    cpu = make_cpu(build.CLEAR_CODE, build.CLEAR_CAVE, {})
    cpu.r[4], cpu.pr = ending_id, ENDING_RETURN
    exit_pc = cpu.run(build.CLEAR_CAVE)
    return exit_pc, cpu.pr, cpu.stores, cpu.r[4]


@pytest.mark.parametrize("ending_id", [0x00, 0x0A, 0x1D])
def test_stock_ids_reach_the_stock_loader(ending_id: int) -> None:
    assert run_ending(ending_id) == (build.LOADER, ENDING_RETURN, {}, ending_id)


@pytest.mark.parametrize("ending_id", [0x1E, 0x1F, 0x7F])
def test_higher_ids_load_the_stand_in_and_skip_the_script(ending_id: int) -> None:
    stores = {STATE_BASE + 0x70: build.STAND_IN, SUBSTATE: 2}
    assert run_ending(ending_id) == (build.LOADER, ENDING_RETURN, stores, 0x0A)


def run_guard(p1: int, p2: int) -> tuple[int, list[tuple[int, int]], int]:
    ids = {STATE_BASE + 0x2A2: p1, STATE_BASE + 0x6A2: p2}
    cpu = make_cpu(build.GUARD_CODE, build.GUARD, ids)
    cpu.r[3], cpu.r[4], cpu.pr = SHIN_CHECK, STATE_BASE, GUARD_RETURN
    exit_pc = cpu.run(build.GUARD)
    return exit_pc, cpu.calls, cpu.r[15]


@pytest.mark.parametrize(("p1", "p2"), [(0x0A, 0x14), (0x00, 0x03), (0x1D, 0x0A)])
def test_stock_fighters_run_both_challenger_checks(p1: int, p2: int) -> None:
    exit_pc, calls, stack = run_guard(p1, p2)
    assert exit_pc == build.RIVAL_CHECK
    assert calls == [(SHIN_CHECK, STATE_BASE), (build.RIVAL_CHECK, STATE_BASE)]
    assert stack == STACK


@pytest.mark.parametrize(("p1", "p2"), [(0x1E, 0x03), (0x0A, 0x1E), (0x1F, 0x00)])
def test_cammy_skips_both_challenger_checks(p1: int, p2: int) -> None:
    assert run_guard(p1, p2) == (GUARD_RETURN, [], STACK)


def run_demo(p1: int, p2: int, arg: int) -> tuple[int, dict[int, int], int]:
    ids = {STATE_BASE + 0x2A2: p1, STATE_BASE + 0x6A2: p2}
    cpu = make_cpu(build.DEMO_GUARD_CODE, build.DEMO_GUARD, ids)
    cpu.r[4], cpu.pr = arg, 0x0601EBEE
    exit_pc = cpu.run(build.DEMO_GUARD)
    return exit_pc, cpu.stores, cpu.r[4]


@pytest.mark.parametrize(("p1", "p2"), [(0x0A, 0x00), (0x00, 0x0A), (0x1D, 0x14)])
def test_stock_finals_keep_the_boss_demo(p1: int, p2: int) -> None:
    assert run_demo(p1, p2, p1) == (build.BASE_MAP, {}, p1)


@pytest.mark.parametrize(("p1", "p2"), [(0x1E, 0x0A), (0x0A, 0x1E), (0x7F, 0x00)])
def test_cammy_finals_clear_the_demo_flag_and_leave(p1: int, p2: int) -> None:
    exit_pc, stores, _ = run_demo(p1, p2, p1)
    assert exit_pc == build.DEMO_EPILOGUE
    assert stores == {STATE_BASE + 0x84: 0}


def run_credits(p1: int, p2: int) -> tuple[int, dict[int, int]]:
    ids = {STATE_BASE + 0x2A2: p1, STATE_BASE + 0x6A2: p2}
    cpu = make_cpu(build.CREDITS_SETUP_CODE, build.CREDITS_SETUP, ids)
    cpu.pr = 0x06020000  # The init routine's caller.
    exit_pc = cpu.run(build.CREDITS_SETUP)
    return exit_pc, cpu.stores


@pytest.mark.parametrize(("p1", "p2"), [(0x0A, 0x00), (0x00, 0x0A), (0x1D, 0x14)])
def test_stock_endings_fade_in(p1: int, p2: int) -> None:
    assert run_credits(p1, p2) == (build.FADE_IN, {})


@pytest.mark.parametrize(("p1", "p2"), [(0x1E, 0x0A), (0x0A, 0x1E), (0x7F, 0x00)])
def test_cammy_enables_credit_layers_without_fade_in(p1: int, p2: int) -> None:
    stores = {0x060539E0: 0x000F, 0x06053B00: 0x000F}
    assert run_credits(p1, p2) == (0x06020000, stores)


def test_routines_fit_their_free_bytes() -> None:
    assert build.CREDITS_SETUP + len(build.CREDITS_SETUP_CODE) <= 0x0600BA00
    assert build.DEMO_GUARD + len(build.DEMO_GUARD_CODE) <= build.DEMO_GUARD_END
    assert build.CLEAR_CAVE + len(build.CLEAR_CODE) == 0x0600C000
    assert build.GUARD + len(build.GUARD_CODE) <= build.GUARD_END == 0x0600BF40
    assert len(build.HOOK_CHALLENGER_CALLS) == len(build.STOCK_CHALLENGER_CALLS)
