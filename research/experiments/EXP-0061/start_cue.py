"""Classic Cammy's Start-press sound on the select roster (CAM-024).

usage: start_cue.py SELECT.Z      print the patch for a grown SELECT.Z

``build(select)`` is the builder step (``build_combined --start-cue on``),
applied to EXP-0056's grown ``SELECT.Z``.

Stock (EXP-0061 Task 1): after the cursor handler, ``SELECT.Z``
``0x060680BA`` compares the slot's fighter byte (``+0xA2``) with the
press object's previous one (``+3``); only on a change does it queue the
press sound (``jsr 0x06019160``: r4 = 0, r5 = slot ``+0xA1``, r6 = ``0x40``).
Classic Cammy is ``1E`` plus a mark (``+0x11F``), so the Alpha-to-classic
press changes no fighter byte and plays nothing.

EXP-0056's ``common`` stub already sees that press: in the trigger state
it compares the slot's key (0 other, 1 Cammy, 2 classic) with the last key
of the object's kind and side, and on a change stores the new key and sets
the object's ``+3`` to ``FF``. The three instructions of that change step
become ``bsr cue; mov.b r12,@r2; nop``. ``cue`` (appended after the
extension, in RAM EXP-0056 proved free on the select screen) sets ``+3`` as
before and, for the portrait object (kind 1) going from key 1 to key 2,
tail-calls the stock sound request with the stock arguments.
"""

import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
Assembler = import_module("asm").Assembler

BASE = 0x06066000  # SELECT.Z load address
GROWN_SIZE = 153124  # EXP-0056's grown SELECT.Z
EXT = 0x0608B2C4  # EXP-0056's extension
FREE_END = 0x0608F2C0  # EXP-0056: no CPU access on the select screen below this
SLOT = 0x06053974  # current slot pointer
SOUND = 0x06019160  # sound request (r4, r5, r6)
PRESS_SOUND, SIDE = 0x40, 0xA1
PORTRAIT_KIND, CAMMY_KEY, CLASSIC_KEY = 1, 1, 2
# common's change step: mov.b r12,@r2; mov #-1,r0; mov.b r0,@(3,r14)
CHANGE_STEP = bytes.fromhex("22C0 E0FF 80E3")


def cue(origin: int) -> bytes:
    """r0 = old key, r12 = new key, r13 = params, r14 = object (common)."""
    a = Assembler(origin)
    a.mov(0, 1)
    a.mov_imm(-1, 0)
    a.op(0x80E3)  # mov.b r0,@(3,r14)    force the stock copy, as before
    a.mov(1, 0)
    a.op(0x8800 | CAMMY_KEY)  # cmp/eq #1,r0
    a.branch("bf", "out")
    a.mov(12, 0)
    a.op(0x8800 | CLASSIC_KEY)  # cmp/eq #2,r0
    a.branch("bf", "out")
    a.op(0x84D4)  # mov.b @(4,r13),r0    kind
    a.op(0x8800 | PORTRAIT_KIND)  # cmp/eq #1,r0
    a.branch("bf", "out")
    a.mov_l_label("slot", 3)
    a.mov_l_load(3, 3)
    a.mov_imm(SIDE - 0x100, 0)  # mov #0xA1 sign-extends; extu below
    a.extu_b(0, 0)
    a.op(0x053C)  # mov.b @(r0,r3),r5
    a.extu_b(5, 5)
    a.mov_imm(PRESS_SOUND, 6)
    a.mov_l_label("sound", 3)
    a.op(0x432B)  # jmp @r3              returns to common
    a.mov_imm(0, 4)
    a.label("out")
    a.rts()
    a.nop()
    a.align4()
    a.label("slot")
    a.long(SLOT)
    a.label("sound")
    a.long(SOUND)
    return a.assemble()


def site(select: bytes) -> int:
    """Address of common's change step; it must occur once, in the extension."""
    ext = EXT - BASE
    at = select.find(CHANGE_STEP, ext)
    if at < 0 or select.find(CHANGE_STEP, at + 1) >= 0 or at % 2:
        raise ValueError("common's change step not found once")
    return BASE + at


def build(select: bytes) -> bytes:
    """``select`` (EXP-0056's grown SELECT.Z) with the press sound added."""
    if len(select) != GROWN_SIZE:
        raise ValueError("SELECT.Z is not EXP-0056's grown file")
    at = site(select)
    origin = BASE + len(select) + (-len(select)) % 4
    code = cue(origin)
    assert origin + len(code) <= FREE_END
    disp = (origin - (at + 4)) // 2
    assert -0x800 <= disp < 0x800, hex(disp)
    hook = (0xB000 | disp & 0xFFF).to_bytes(2, "big") + CHANGE_STEP[:2] + b"\x00\x09"
    out = bytearray(select)
    out[at - BASE : at - BASE + 6] = hook
    out += bytes(origin - BASE - len(select)) + code
    return bytes(out)


def main() -> None:
    select = Path(sys.argv[1]).read_bytes()
    at = site(select)
    built = build(select)
    print(f"site {at:08X} hook {built[at - BASE : at - BASE + 6].hex()}")
    print(f"cue {BASE + len(select):08X}.. {built[len(select) :].hex()}")
    print("size", len(built))


if __name__ == "__main__":
    main()
