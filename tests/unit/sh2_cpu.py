"""Just enough SH-2 to run the small 0.BIN routines on synthetic memory.

Code is fetched from ``code`` (loaded at ``base``). Data reads come from
``code`` when the address is inside it and otherwise from ``bytes_at``, a
byte-address map; reading an unmapped address fails the test, so a routine
cannot silently read state the test did not provide. Stores are recorded in
``stores`` (address -> value truncated to the access size) and never change
memory.

Control that leaves ``code`` ends the run and returns the target, after a
call is recorded in ``calls``. A ``stubs`` entry instead runs a Python
stand-in for the callee and resumes at PR. ``run`` also stops before any
address in ``stops``.
"""

import struct
from collections.abc import Callable, Iterable


def s8(value: int) -> int:
    return value - 0x100 if value & 0x80 else value


def s32(value: int) -> int:
    return value - (1 << 32) if value & 0x80000000 else value


def s16(value: int) -> int:
    return value - 0x10000 if value & 0x8000 else value


def poke(memory: dict[int, int], address: int, data: bytes) -> None:
    """Map ``data`` at ``address`` in a ``bytes_at`` map."""
    for i, byte in enumerate(data):
        memory[address + i] = byte


def illegal_in_slot(op: int) -> bool:
    """Branches and PC-relative loads, which the routines keep out of slots."""
    return (
        op >> 12 in (0x9, 0xA, 0xB, 0xD)  # mov.w/mov.l @(disp,PC), bra, bsr
        or op >> 8 in (0x89, 0x8B, 0x8D, 0x8F, 0xC3, 0xC7)  # bt, bf, trapa, mova
        or op & 0xF0FF in (0x0003, 0x0023, 0x400B, 0x402B)  # bsrf, braf, jsr, jmp
        or op in (0x000B, 0x002B)  # rts, rte
    )


class Cpu:
    def __init__(
        self, code: bytes, base: int, bytes_at: dict[int, int] | None = None
    ) -> None:
        self.code, self.base = code, base
        self.bytes_at = {} if bytes_at is None else bytes_at
        self.r = [0] * 16
        self.pr, self.t, self.sr = 0, False, 0
        self.stores: dict[int, int] = {}
        self.stack: dict[int, int] = {}
        self.calls: list[tuple[int, int]] = []
        self.stubs: dict[int, Callable[[Cpu], None]] = {}

    def word(self, address: int, fmt: str = ">H") -> int:
        (value,) = struct.unpack_from(fmt, self.code, address - self.base)
        return int(value)

    def read(self, address: int, size: int) -> int:
        address &= 0xFFFFFFFF
        if address % size:
            raise AssertionError(f"misaligned {size}-byte read at {address:08X}")
        offset = address - self.base
        if 0 <= offset <= len(self.code) - size:
            return int.from_bytes(self.code[offset : offset + size], "big")
        try:
            data = bytes(self.bytes_at[address + i] for i in range(size))
        except KeyError:
            raise AssertionError(f"read of unmapped {address:08X}") from None
        return int.from_bytes(data, "big")

    def store(self, address: int, value: int, size: int) -> None:
        address &= 0xFFFFFFFF
        if address % size:
            raise AssertionError(f"misaligned {size}-byte store at {address:08X}")
        self.stores[address] = value & (1 << 8 * size) - 1

    def run(self, pc: int, stops: Iterable[int] = (), limit: int = 64) -> int:
        """Execute from pc until control leaves the code or reaches a stop."""
        stops = set(stops)
        delayed: tuple[int, bool] | None = None  # (target, is a call)
        slot = False
        for _ in range(limit):
            if pc in stops and not slot:
                return pc
            op = self.word(pc)
            if slot and illegal_in_slot(op):
                raise AssertionError(f"{op:04X} at {pc:08X} in a delay slot")
            n, m, low = (op >> 8) & 15, (op >> 4) & 15, op & 0xFF
            r, target, jump, cond_slot = self.r, None, None, False
            if op >> 12 == 0xE:
                r[n] = s8(low) & 0xFFFFFFFF
            elif op & 0xF00F == 0x3000:
                self.t = r[n] == r[m]
            elif op & 0xF00F == 0x3002:
                self.t = r[n] >= r[m]
            elif op & 0xF00F == 0x3003:  # cmp/ge (signed)
                self.t = s32(r[n]) >= s32(r[m])
            elif op & 0xF00F == 0x3007:  # cmp/gt (signed)
                self.t = s32(r[n]) > s32(r[m])
            elif op & 0xF0FF == 0x4015:  # cmp/pl
                self.t = s32(r[n]) > 0
            elif op & 0xF0FF == 0x400E:  # ldc rn,sr
                self.sr = r[n] & 0x3F3
            elif op & 0xF0FF == 0x0029:  # movt
                self.r[n] = int(self.t)
            elif op & 0xF0FF == 0x4011:  # cmp/pz
                self.t = s32(r[n]) >= 0
            elif op & 0xF00F == 0x3006:
                self.t = r[n] > r[m]
            elif op & 0xF00F == 0x3008:
                r[n] = (r[n] - r[m]) & 0xFFFFFFFF
            elif op & 0xF00F == 0x300C:
                r[n] = (r[n] + r[m]) & 0xFFFFFFFF
            elif op & 0xF00F == 0x2008:
                self.t = r[n] & r[m] == 0
            elif op & 0xF00F == 0x200A:
                r[n] ^= r[m]
            elif op >> 8 == 0x88:
                self.t = r[0] == s8(low) & 0xFFFFFFFF
            elif op >> 8 == 0x85:  # mov.w @(disp,rm),r0
                value = self.read(r[m] + 2 * (op & 15), 2)
                r[0] = (value - (value << 1 & 0x10000)) & 0xFFFFFFFF
            elif op >> 8 == 0xC7:  # mova @(disp,pc),r0
                r[0] = ((pc + 4) & ~3) + 4 * low
            elif op >> 8 == 0xC8:  # tst #imm,r0
                self.t = r[0] & low == 0
            elif op >> 8 in (0x89, 0x8B):  # bt, bf
                taken = self.t == (op >> 8 == 0x89)
                target = pc + 4 + 2 * s8(low) if taken else None
            elif op >> 8 in (0x8D, 0x8F):  # bt/s, bf/s
                cond_slot = True
                if self.t == (op >> 8 == 0x8D):
                    jump = (pc + 4 + 2 * s8(low), False)
            elif op >> 12 in (0xA, 0xB):  # bra, bsr
                disp = op & 0xFFF
                target_at = pc + 4 + 2 * (disp - 0x1000 if disp & 0x800 else disp)
                if op >> 12 == 0xB:
                    self.pr = pc + 4
                jump = (target_at, op >> 12 == 0xB)
            elif op >> 12 == 0x9:
                r[n] = self.word(pc + 4 + 2 * low, ">h") & 0xFFFFFFFF
            elif op >> 12 == 0xD:
                r[n] = self.word(((pc + 4) & ~3) + 4 * low, ">I")
            elif op & 0xF00F == 0x6000:
                r[n] = s8(self.read(r[m], 1)) & 0xFFFFFFFF
            elif op & 0xF00F == 0x6001:
                r[n] = s16(self.read(r[m], 2)) & 0xFFFFFFFF
            elif op & 0xF00F == 0x6002:
                r[n] = self.read(r[m], 4)
            elif op & 0xF00F == 0x000C:
                r[n] = s8(self.read(r[0] + r[m], 1)) & 0xFFFFFFFF
            elif op & 0xF00F == 0x000D:
                r[n] = s16(self.read(r[0] + r[m], 2)) & 0xFFFFFFFF
            elif op & 0xF00F == 0x000E:
                r[n] = self.read(r[0] + r[m], 4)
            elif op & 0xF00F == 0x6004:  # mov.b @rm+,rn
                value = s8(self.read(r[m], 1)) & 0xFFFFFFFF
                r[m] += 1
                r[n] = value
            elif op & 0xF00F == 0x600C:
                r[n] = r[m] & 0xFF
            elif op & 0xF00F == 0x600D:  # extu.w
                r[n] = r[m] & 0xFFFF
            elif op & 0xF0FF == 0x4000:
                self.t, r[n] = bool(r[n] >> 31), (r[n] << 1) & 0xFFFFFFFF
            elif op & 0xF0FF == 0x4010:  # dt
                r[n] = (r[n] - 1) & 0xFFFFFFFF
                self.t = r[n] == 0
            elif op & 0xF0FF == 0x4008:
                r[n] = (r[n] << 2) & 0xFFFFFFFF
            elif op & 0xF0FF == 0x4001:
                self.t, r[n] = bool(r[n] & 1), r[n] >> 1
            elif op & 0xF0FF == 0x4009:
                r[n] >>= 2
            elif op & 0xF0FF == 0x4018:
                r[n] = (r[n] << 8) & 0xFFFFFFFF
            elif op & 0xF0FF == 0x4019:
                r[n] >>= 8
            elif op & 0xF0FF == 0x4028:
                r[n] = (r[n] << 16) & 0xFFFFFFFF
            elif op & 0xF0FF == 0x4029:
                r[n] >>= 16
            elif op >> 8 == 0xC9:  # and #imm,r0
                r[0] &= low
            elif op >> 8 == 0xCB:  # or #imm,r0
                r[0] |= low
            elif op & 0xF0FF == 0x0023:
                jump = ((pc + 4 + r[n]) & 0xFFFFFFFF, True)
            elif op & 0xF0FF == 0x002A:
                r[n] = self.pr
            elif op >> 8 == 0x84:  # mov.b @(disp,rm),r0
                r[0] = s8(self.read(r[m] + (op & 15), 1)) & 0xFFFFFFFF
            elif op >> 8 == 0x80:  # mov.b r0,@(disp,rm)
                self.store(r[m] + (op & 15), r[0], 1)
            elif op >> 8 == 0x81:  # mov.w r0,@(disp,rm)
                self.store(r[m] + 2 * (op & 15), r[0], 2)
            elif op >> 12 == 0x7:
                r[n] = (r[n] + s8(low)) & 0xFFFFFFFF
            elif op & 0xF00F == 0x6003:
                r[n] = r[m]
            elif op & 0xF00F == 0x2009:  # and
                r[n] &= r[m]
            elif op & 0xF00F == 0x200B:  # or
                r[n] |= r[m]
            elif op & 0xF00F == 0x2000:  # mov.b rm,@rn
                self.store(r[n], r[m], 1)
            elif op & 0xF00F == 0x2001:
                self.store(r[n], r[m], 2)
            elif op & 0xF00F == 0x2002:
                self.store(r[n], r[m], 4)
            elif op >> 12 == 0x5:  # mov.l @(disp,rm),rn
                r[n] = self.read(r[m] + 4 * (op & 15), 4)
            elif op >> 12 == 0x1:
                self.store(r[n] + 4 * (op & 15), r[m], 4)
            elif op & 0xF00F == 0x0004:
                self.store(r[0] + r[n], r[m], 1)
            elif op & 0xF00F == 0x0006:  # mov.l rm,@(r0,rn)
                self.store(r[0] + r[n], r[m], 4)
            elif op & 0xF00F == 0x0005:  # mov.w rm,@(r0,rn)
                self.store(r[0] + r[n], r[m], 2)
            elif op & 0xF00F == 0x2006:  # mov.l rm,@-rn
                r[n] -= 4
                self.stack[r[n]] = r[m]
            elif op & 0xF00F == 0x6006:  # mov.l @rm+,rn
                at = r[m]
                r[n] = self.stack.pop(at) if at in self.stack else self.read(at, 4)
                if n != m:
                    r[m] += 4
            elif op & 0xF00F == 0x6005:  # mov.w @rm+,rn
                at = r[m]
                r[m] += 2
                r[n] = s16(self.read(at, 2)) & 0xFFFFFFFF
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
            if slot:  # This was the delay slot.
                slot = False
                if delayed is not None:
                    leave, call = delayed
                    delayed = None
                    if self.base <= leave < self.base + len(self.code):
                        pc = leave
                        continue
                    if call:
                        self.calls.append((leave, r[4]))
                    if leave in self.stubs:
                        self.stubs[leave](self)
                        pc = self.pr
                        continue
                    return leave
            elif jump is not None or cond_slot:
                delayed, slot = jump, True
            pc = target if target is not None else pc + 2
        raise AssertionError("routine did not exit")
