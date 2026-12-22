"""A small SH-2 interpreter for running game code from disc files (EXP-0077).

Only what the ending code uses: the integer instruction set without MAC and
without exceptions. High work RAM 0x06000000, low work RAM 0x00200000 and
VDP2 VRAM 0x25E00000 are plain memory; any other address stops the run with
Trap, so code that would touch other hardware is found, not guessed. `stubs`
maps a code address to a Python function that stands in for the routine there.
"""

M32 = 0xFFFFFFFF
END = 0x0BADC0DE  # return address of the outermost call


class Trap(Exception):
    """The code reached something this interpreter does not model."""


def sx(value: int, bits: int) -> int:
    sign = 1 << (bits - 1)
    return (value & (sign - 1)) - (value & sign)


class CPU:
    def __init__(self) -> None:
        self.high, self.low = bytearray(0x100000), bytearray(0x100000)
        self.vram = bytearray(0x80000)
        self.r = [0] * 16
        self.pc = self.pr = self.gbr = self.mach = self.macl = 0
        self.t = self.q = self.m = 0
        self.stubs: dict = {}
        self.steps = 0
        self.trail: list[int] = []  # the latest call targets, for Trap reports

    def at(self, address: int, size: int) -> tuple[bytearray, int]:
        address &= M32
        if 0x06000000 <= address <= 0x06100000 - size:
            return self.high, address - 0x06000000
        if 0x00200000 <= address <= 0x00300000 - size:
            return self.low, address - 0x00200000
        if 0x25E00000 <= address <= 0x25E80000 - size:
            return self.vram, address - 0x25E00000
        trail = " ".join(f"{t:08X}" for t in self.trail[-8:])
        raise Trap(f"address {address:08X} at pc {self.pc - 2:08X}; calls {trail}")

    def read(self, address: int, size: int) -> int:
        memory, at = self.at(address, size)
        return int.from_bytes(memory[at : at + size], "big")

    def write(self, address: int, size: int, value: int) -> None:
        memory, at = self.at(address, size)
        memory[at : at + size] = (value & ((1 << 8 * size) - 1)).to_bytes(size, "big")

    def call(self, entry: int, *args: int, limit: int = 20_000_000) -> int:
        """Run the routine at entry until it returns; r0 is the result."""
        self.r[4 : 4 + len(args)] = [a & M32 for a in args]
        self.pc, self.pr = entry, END
        return self.go(limit)

    def go(self, limit: int = 20_000_000) -> int:
        """Run from the current pc until the outermost routine returns."""
        stop = self.steps + limit
        while self.pc != END:
            if self.pc in self.stubs:
                self.stubs[self.pc](self)
                self.pc = self.pr
                continue
            pc = self.pc
            self.pc = pc + 2
            target = self.run(self.read(pc, 2), pc)
            if target is not None:  # a delayed branch: its slot runs first
                self.pc = pc + 4
                if self.run(self.read(pc + 2, 2), pc + 2) is not None:
                    raise Trap(f"branch in a delay slot at {pc + 2:08X}")
                self.pc = target & M32
            self.steps += 1
            if self.steps > stop:
                raise Trap(f"no return (pc {self.pc:08X})")
        return self.r[0]

    def run(self, op: int, pc: int) -> int | None:
        r, n, m, low = self.r, op >> 8 & 15, op >> 4 & 15, op & 15
        top, d8 = op >> 12, op & 0xFF
        if top == 0xE:
            r[n] = sx(d8, 8) & M32
        elif top == 0x6:
            if low < 3 or 4 <= low < 7:
                size = 1 << (low & 3)
                r[n] = sx(self.read(r[m], size), 8 * size) & M32
                if low >= 4 and n != m:
                    r[m] = (r[m] + size) & M32
            elif low == 3:
                r[n] = r[m]
            elif low == 7:
                r[n] = ~r[m] & M32
            elif low == 8:
                r[n] = r[m] & 0xFFFF0000 | (r[m] & 0xFF) << 8 | r[m] >> 8 & 0xFF
            elif low == 9:
                r[n] = (r[m] << 16 | r[m] >> 16) & M32
            elif low == 0xA:
                value = -r[m] - self.t
                r[n], self.t = value & M32, int(value < 0)
            elif low == 0xB:
                r[n] = -r[m] & M32
            else:
                bits = 8 if low & 1 == 0 else 16
                r[n] = r[m] & ((1 << bits) - 1) if low < 0xE else sx(r[m], bits) & M32
        elif top == 0x2:
            if low < 3:
                self.write(r[n], 1 << low, r[m])
            elif 4 <= low < 7:
                r[n] = (r[n] - (1 << (low & 3))) & M32
                self.write(r[n], 1 << (low & 3), r[m])
            elif low == 7:
                self.q, self.m = r[n] >> 31, r[m] >> 31
                self.t = self.q ^ self.m
            elif low == 8:
                self.t = int(r[n] & r[m] == 0)
            elif low == 9:
                r[n] &= r[m]
            elif low == 0xA:
                r[n] ^= r[m]
            elif low == 0xB:
                r[n] |= r[m]
            elif low == 0xC:
                both = r[n] ^ r[m]
                self.t = int(any(both >> s & 0xFF == 0 for s in (0, 8, 16, 24)))
            elif low == 0xD:
                r[n] = (r[m] << 16 | r[n] >> 16) & M32
            elif low == 0xE:
                self.macl = (r[n] & 0xFFFF) * (r[m] & 0xFFFF)
            else:
                self.macl = sx(r[n], 16) * sx(r[m], 16) & M32
        elif top == 0x3:
            a, b = r[n], r[m]
            if low == 0:
                self.t = int(a == b)
            elif low == 2:
                self.t = int(a >= b)
            elif low == 3:
                self.t = int(sx(a, 32) >= sx(b, 32))
            elif low == 4:
                old, self.q = self.q, a >> 31
                a = (a << 1 | self.t) & M32
                if old == self.m:
                    r[n], carry = (a - b) & M32, int(a < b)
                else:
                    r[n], carry = (a + b) & M32, int(a + b > M32)
                self.q ^= carry ^ self.m
                self.t = int(self.q == self.m)
            elif low in (5, 0xD):
                value = a * b if low == 5 else sx(a, 32) * sx(b, 32)
                self.mach, self.macl = value >> 32 & M32, value & M32
            elif low == 6:
                self.t = int(a > b)
            elif low == 7:
                self.t = int(sx(a, 32) > sx(b, 32))
            elif low == 8:
                r[n] = (a - b) & M32
            elif low == 0xA:
                value = a - b - self.t
                r[n], self.t = value & M32, int(value < 0)
            elif low == 0xC:
                r[n] = (a + b) & M32
            elif low == 0xE:
                value = a + b + self.t
                r[n], self.t = value & M32, value >> 32
            else:
                raise Trap(f"opcode {op:04X} at {pc:08X}")
        elif top == 0x7:
            r[n] = (r[n] + sx(d8, 8)) & M32
        elif top == 0x1:
            self.write(r[n] + 4 * low, 4, r[m])
        elif top == 0x5:
            r[n] = self.read(r[m] + 4 * low, 4)
        elif top == 0x9:
            r[n] = sx(self.read(pc + 4 + 2 * d8, 2), 16) & M32
        elif top == 0xD:
            r[n] = self.read((pc & ~3) + 4 + 4 * d8, 4)
        elif top == 0xA:
            return pc + 4 + 2 * sx(op, 12)
        elif top == 0xB:
            self.pr = pc + 4
            self.trail.append(pc + 4 + 2 * sx(op, 12))
            return pc + 4 + 2 * sx(op, 12)
        elif top == 0x8:
            if n in (0, 1):
                self.write(r[m] + (n + 1) * low, n + 1, r[0])
            elif n in (4, 5):
                r[0] = sx(self.read(r[m] + (n - 3) * low, n - 3), 8 * (n - 3)) & M32
            elif n == 8:
                self.t = int(r[0] == sx(d8, 8) & M32)
            elif n in (9, 0xB, 0xD, 0xF):
                if self.t == (n in (9, 0xD)):
                    if n >= 0xD:
                        return pc + 4 + 2 * sx(d8, 8)
                    self.pc = pc + 4 + 2 * sx(d8, 8)
            else:
                raise Trap(f"opcode {op:04X} at {pc:08X}")
        elif top == 0xC:
            if n < 3:
                self.write(self.gbr + (1 << n) * d8, 1 << n, r[0])
            elif 4 <= n < 7:
                size = 1 << (n - 4)
                r[0] = sx(self.read(self.gbr + size * d8, size), 8 * size) & M32
            elif n == 7:
                r[0] = (pc & ~3) + 4 + 4 * d8
            elif n == 8:
                self.t = int(r[0] & d8 == 0)
            elif n == 9:
                r[0] &= d8
            elif n == 0xA:
                r[0] ^= d8
            elif n == 0xB:
                r[0] |= d8
            else:
                raise Trap(f"opcode {op:04X} at {pc:08X}")
        elif top == 0x4:
            code = op & 0xFF
            if code in (0x00, 0x20):
                self.t, r[n] = r[n] >> 31, r[n] << 1 & M32
            elif code == 0x01:
                self.t, r[n] = r[n] & 1, r[n] >> 1
            elif code == 0x21:
                self.t, r[n] = r[n] & 1, sx(r[n], 32) >> 1 & M32
            elif code == 0x04:
                self.t = r[n] >> 31
                r[n] = (r[n] << 1 | self.t) & M32
            elif code == 0x05:
                self.t = r[n] & 1
                r[n] = r[n] >> 1 | self.t << 31
            elif code == 0x24:
                self.t, r[n] = r[n] >> 31, (r[n] << 1 | self.t) & M32
            elif code == 0x25:
                self.t, r[n] = r[n] & 1, r[n] >> 1 | self.t << 31
            elif code in (0x08, 0x18, 0x28):
                r[n] = r[n] << (2, 8, 16)[code >> 4] & M32
            elif code in (0x09, 0x19, 0x29):
                r[n] >>= (2, 8, 16)[code >> 4]
            elif code == 0x10:
                r[n] = (r[n] - 1) & M32
                self.t = int(r[n] == 0)
            elif code == 0x11:
                self.t = int(r[n] >> 31 == 0)
            elif code == 0x15:
                self.t = int(0 < r[n] < 0x80000000)
            elif code in (0x02, 0x12, 0x22):
                r[n] = (r[n] - 4) & M32
                self.write(r[n], 4, (self.mach, self.macl, self.pr)[code >> 4])
            elif code in (0x06, 0x16, 0x26, 0x0A, 0x1A, 0x2A):
                value = r[n] if code & 8 else self.read(r[n], 4)
                if not code & 8:
                    r[n] = (r[n] + 4) & M32
                name = ("mach", "macl", "pr")[code >> 4]
                setattr(self, name, value)
            elif code == 0x1E:
                self.gbr = r[n]
            elif code == 0x1B:
                value = self.read(r[n], 1)
                self.t = int(value == 0)
                self.write(r[n], 1, value | 0x80)
            elif code in (0x0B, 0x2B):
                if code == 0x0B:
                    self.pr = pc + 4
                    del self.trail[:-16]
                    self.trail.append(r[n])
                return r[n]
            else:
                raise Trap(f"opcode {op:04X} at {pc:08X}")
        elif top == 0x0:
            if low in (4, 5, 6):
                self.write(r[n] + r[0], 1 << (low - 4), r[m])
            elif low in (0xC, 0xD, 0xE):
                size = 1 << (low - 0xC)
                r[n] = sx(self.read(r[m] + r[0], size), 8 * size) & M32
            elif low == 7:
                self.macl = r[n] * r[m] & M32
            elif op == 0x0009:
                pass
            elif op == 0x000B:
                return self.pr
            elif op in (0x0008, 0x0018):
                self.t = op >> 4
            elif op == 0x0019:
                self.q = self.m = self.t = 0
            elif op & 0xF0FF == 0x0029:
                r[n] = self.t
            elif op & 0xF0CF == 0x000A and m < 3:
                r[n] = (self.mach, self.macl, self.pr)[m]
            elif op & 0xF0FF == 0x0012:
                r[n] = self.gbr
            elif op & 0xF0FF in (0x0003, 0x0023):
                if m == 0:
                    self.pr = pc + 4
                return pc + 4 + r[n]
            else:
                raise Trap(f"opcode {op:04X} at {pc:08X}")
        else:
            raise Trap(f"opcode {op:04X} at {pc:08X}")
        return None


def check() -> None:
    """Sum 1..10 in a loop with a delayed branch, a call, and one division."""
    cpu = CPU()
    program = [
        0x4F22,  # sts.l pr,@-r15
        0xE000,  # mov #0,r0
        0xE10A,  # mov #10,r1
        0x301C,  # add r1,r0          <- loop
        0x4110,  # dt r1
        0x8FFC,  # bf/s loop
        0x0009,  # nop
        0xB004,  # bsr double
        0x6403,  # mov r0,r4 (slot)
        0x4F26,  # lds.l @r15+,pr
        0x000B,  # rts
        0x0009,  # nop
        0x0009,
        0x6043,  # double: mov r4,r0
        0x000B,  # rts
        0x300C,  # add r0,r0 (slot)
    ]
    for k, word in enumerate(program):
        cpu.write(0x06010000 + 2 * k, 2, word)
    cpu.r[15] = 0x06002000
    assert cpu.call(0x06010000) == 110 and cpu.r[15] == 0x06002000, cpu.r
    # 100 / 7 by div0u and 32 div1 steps on a 64-bit dividend (r1:r0)
    cpu.r[0], cpu.r[1], cpu.r[2] = 100, 0, 7
    cpu.run(0x0019, 0)
    for _ in range(32):
        cpu.run(0x4024, 0)  # rotcl r0
        cpu.run(0x3124, 0)  # div1 r2,r1
    cpu.run(0x4024, 0)
    assert cpu.r[0] == 14, cpu.r[:3]


if __name__ == "__main__":
    check()
    print("ok")
