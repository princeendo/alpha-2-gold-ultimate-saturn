"""Start on classic Cammy goes back to the first form of her square (CAM-039).

usage: start_cycle.py    print the new code

The select screen counts Start presses 0-5 and reads a grid of fighters for each
count, but Bison's square has four forms: two more presses showed Bison and classic
Bison again before the count was back at 0. A press while the side is on classic Cammy
(slot ``+0x11F``, EXP-0047) now sets the count to 0. No other square sets that mark, so
the squares with six forms keep them.

``SELECT.Z`` has the count step twice, in the handlers for Arcade and Training. Each is
rewritten in place; its ``0x0800`` literal, which only the step used, becomes the
mark's offset.
"""

from importlib import import_module

BASE = 0x06066000
COUNT, MARK, LAST = 0x64, 0x11F, 5
STOCK = bytes.fromhex(
    "85549341600D2038890BE06402EC72010E2401ECE205611C31278B04E064A0020E44E0640E44"
)
# where, the literal, and the register that points to the current slot's pointer
STEPS = ((0x060683CA, 0x0606846A, 11), (0x0606B3D6, 0x0606B42C, 13))


def step(at: int, literal: int, slot: int) -> bytes:
    """r14 is the select state, r5 the pad's words, and r4 is 0."""
    a = import_module("asm").Assembler(at)
    a.labels["mark"] = literal
    a.op(0x8458)  # mov.b @(8,r5),r0: buttons just pressed
    a.op(0xC808)  # tst #8,r0: Start
    a.branch("bt/s", "store")
    a.mov(4, 2)
    a.mov_w_label("mark", 0)
    a.op(0x6102 | slot << 4)  # mov.l @r11 or @r13,r1
    a.op(0x011C)  # mov.b @(r0,r1),r1
    a.tst(1, 1)
    a.branch("bf", "store")
    a.mov_imm(COUNT, 0)
    a.op(0x02EC)  # mov.b @(r0,r14),r2
    a.add_imm(1, 2)
    a.mov_imm(LAST, 1)
    a.op(0x3217)  # cmp/gt r1,r2
    a.branch("bf", "store")
    a.mov(4, 2)
    a.label("store")
    a.mov_imm(COUNT, 0)
    a.op(0x0E24)  # mov.b r2,@(r0,r14)
    a.nop()
    return a.assemble()


def build(select: bytes) -> bytes:
    out = bytearray(select)
    for at, literal, slot in STEPS:
        i, j = at - BASE, literal - BASE
        stock = STOCK[:3] + out[i + 3 : i + 4] + STOCK[4:]  # each loads its own literal
        if out[i : i + len(STOCK)] != stock or i + 6 + 2 * out[i + 3] != j:
            raise ValueError(f"{at:08X}: not the count step")
        if out[j : j + 2] != b"\x08\x00":
            raise ValueError(f"{literal:08X}: not the Start button")
        out[i : i + len(STOCK)] = step(at, literal, slot)
        out[j : j + 2] = MARK.to_bytes(2)
    return bytes(out)


if __name__ == "__main__":
    import_module("research.experiments.EXP-0047.design_hooks")
    for entry in STEPS:
        print(f"{entry[0]:08X} {step(*entry).hex(' ', 2)}")
