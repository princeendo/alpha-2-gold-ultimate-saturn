"""Synthetic execution of the EXP-0026 post-clear and challenger routines."""

import struct
from importlib import import_module

import pytest

build = import_module("research.experiments.EXP-0026.build_clear")

STATE_BASE = 0x0604F384  # r14 at both call sites
SUBSTATE = 0x0604F368
ENDING_RETURN = 0x0602F95E  # PR after the jsr at 0x0602F95A
GUARD_RETURN = 0x0601EA14  # PR after the jsr at 0x0601EA10
SHIN_CHECK = 0x060243A6
STACK = 0x06001000


def s8(value: int) -> int:
    return value - 0x100 if value & 0x80 else value


class Cpu:
    """Just enough SH-2 to run the two routines; calls out are recorded."""

    def __init__(self, code: bytes, base: int, bytes_at: dict[int, int]) -> None:
        self.code, self.base, self.bytes_at = code, base, bytes_at
        self.r = [0] * 16
        self.r[14], self.r[15] = STATE_BASE, STACK
        self.pr, self.t = 0, False
        self.stores: dict[int, int] = {}
        self.stack: dict[int, int] = {}
        self.calls: list[tuple[int, int]] = []

    def word(self, address: int, fmt: str = ">H") -> int:
        (value,) = struct.unpack_from(fmt, self.code, address - self.base)
        return int(value)

    def run(self, pc: int) -> int:
        """Execute from pc until control leaves the routine; return the target."""
        delayed: tuple[int, bool] | None = None  # (target, is a call)
        for _ in range(64):
            op = self.word(pc)
            n, m, low = (op >> 8) & 15, (op >> 4) & 15, op & 0xFF
            r, target, jump = self.r, None, None
            if op >> 12 == 0xE:
                r[n] = s8(low) & 0xFFFFFFFF
            elif op & 0xF00F == 0x3002:
                self.t = r[n] >= r[m]
            elif op >> 8 in (0x89, 0x8B):  # bt, bf
                taken = self.t == (op >> 8 == 0x89)
                target = pc + 4 + 2 * s8(low) if taken else None
            elif op >> 12 == 0x9:
                r[n] = self.word(pc + 4 + 2 * low, ">h") & 0xFFFFFFFF
            elif op >> 12 == 0xD:
                r[n] = self.word(((pc + 4) & ~3) + 4 * low, ">I")
            elif op & 0xF00F == 0x6000:
                r[n] = s8(self.bytes_at[r[m]]) & 0xFFFFFFFF
            elif op & 0xF00F == 0x000C:
                r[n] = s8(self.bytes_at[r[0] + r[m]]) & 0xFFFFFFFF
            elif op & 0xF0FF == 0x0023:
                jump = ((pc + 4 + r[n]) & 0xFFFFFFFF, True)
            elif op & 0xF0FF == 0x002A:
                r[n] = self.pr
            elif op >> 12 == 0x7:
                r[n] = (r[n] + s8(low)) & 0xFFFFFFFF
            elif op & 0xF00F == 0x6003:
                r[n] = r[m]
            elif op & 0xF00F == 0x2001:
                self.stores[r[n]] = r[m] & 0xFFFF
            elif op & 0xF00F == 0x0004:
                self.stores[r[0] + r[n]] = r[m] & 0xFF
            elif op & 0xF0FF == 0x4022:
                r[n] -= 4
                self.stack[r[n]] = self.pr
            elif op & 0xF0FF == 0x4026:
                self.pr = self.stack.pop(r[n])
                r[n] += 4
            elif op & 0xF0FF == 0x400B:
                self.pr = pc + 4
                jump = (r[n], True)
            elif op & 0xF0FF == 0x402B:
                jump = (r[n], True)
            elif op == 0x000B:
                jump = (self.pr, False)
            elif op != 0x0009:
                raise AssertionError(f"unexpected opcode {op:04X}")
            if delayed is not None:  # This was the delay slot.
                leave, call = delayed
                delayed = None
                if self.base <= leave < self.base + len(self.code):
                    pc = leave
                    continue
                if call:
                    self.calls.append((leave, r[4]))
                if leave == SHIN_CHECK:  # Stand-in that clobbers r4 and returns.
                    r[4] = 0xDEADBEEF
                    pc = self.pr
                    continue
                return leave
            delayed = jump
            pc = target if target is not None else pc + 2
        raise AssertionError("routine did not exit")


def run_ending(ending_id: int) -> tuple[int, int, dict[int, int], int]:
    cpu = Cpu(build.CLEAR_CODE, build.CLEAR_CAVE, {})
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
    cpu = Cpu(build.GUARD_CODE, build.GUARD, ids)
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
    cpu = Cpu(build.DEMO_GUARD_CODE, build.DEMO_GUARD, ids)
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
    cpu = Cpu(build.CREDITS_SETUP_CODE, build.CREDITS_SETUP, ids)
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
