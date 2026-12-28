"""Load Linn over a marked Chun-Li as a fight is set up (LIN-003, EXP-0129).

``build`` hooks the call that loads the stage, after the fighters' own files. With a
4 MiB cartridge and a slot marked 2 at ``+0x11F``, ``LINN.Z`` goes to the cartridge,
where it stays, and its first part puts her over that side's Chun-Li:

    0       code, with the pack's checksum at 4
    HEAD    her fighter file for P1, then for P2, then her voice, then her art

The game loads the voices and asks for the music later. The code sends a call after
each of those, once, to its own part for it (LIN-007, EXP-0133).
"""

from __future__ import annotations

import struct
import zlib
from importlib import import_module
from pathlib import Path

linn = import_module("research.experiments.EXP-0129.linn")
sounds = import_module("research.experiments.EXP-0133.sounds")
theme = import_module("research.experiments.EXP-0133.theme")
Code = import_module("research.experiments.EXP-0130.kit").Code

NAME, TEMPLATE = "LINN.Z", "ST01.Z;1"
PROGRAM_BASE = 0x06008000
# The C library's table of character kinds (0x06043E60), from character 80 on: zeros
# that only a number or format text with such a character would look up.
STUB, STUB_END = 0x06043EE0, 0x06043F60
CALL = 0x0601EAD8  # the stage loader's address, or whoever has hooked it
LOADER, FORGET = 0x060169FE, 0x0600D0D0
CARTRIDGE, FOUR_MIB = 0x24FFFFFF, 0x5C
PACK, UNCACHED, LIMIT = 0x02600000, 0x20000000, 0x200000
P1, NEXT = 0x0604F584, 0x400
FIGHTER, MARK, CHUN_LI, LINN = 0xA2, 0x11F, 4, 2
ART = (0x06053710, 0x0604F35C), (0x06053718, 0x0604F360)  # a side's art, twice
P2_FILES = 34
HEAD = 0x400
# Literals with the routine that is called: how many voices there are (or Rose's hook,
# EXP-0014), the music (r5 the cue), and the names of its two files (r4 the cue, r5
# which; EXP-0021's own code).
AFTER_VOICES, MUSIC, FILE_NAMES = 0x060179A0, 0x0601F96C, 0x0601A868
MODES = 0x0604F3B3  # not 0 in Versus, and the next in Training
SOUND_RAM, BANKS = 0x25A00000, (0x46000, 0x5F000)
SOUND_MAP = 0x25A00510  # of a side's bank: where and how long its tones and songs are
SOUND_ROWS = 0x060489E4 + 0x300, 0x060489E4 + 0x900


def stub(back: int, checksum: int) -> bytes:
    a = Code(STUB)
    a.const(CARTRIDGE, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | FOUR_MIB)  # cmp/eq #n,r0
    a.branch("bf", "stock")
    a.const(P1 + MARK, 2)
    a.mov_b_load(2, 0)
    a.op(0x8800 | LINN)
    a.branch("bt", "marked")
    a.mov_imm(NEXT >> 8, 0)
    a.shll8(0)
    a.op(0x002C)  # mov.b @(r0,r2),r0
    a.op(0x8800 | LINN)
    a.branch("bf", "stock")
    a.label("marked")
    a.push_pr()
    a.push(4)
    a.const(PACK | UNCACHED, 5)
    a.op(0x5051)  # mov.l @(4,r5),r0
    a.const(checksum, 1)
    a.cmp_eq(1, 0)
    a.branch("bt", "loaded")
    a.op(0xC700 | 0)  # mova name,r0; the distance is set below
    mova = a.pc - 2
    a.const(PACK, 5)  # the loader stops the game if this is the uncached address
    a.const(LOADER, 3)
    a.jsr(3)
    a.mov(0, 4)
    a.label("loaded")
    a.const(PACK | UNCACHED, 5)
    a.jsr(5)
    a.nop()
    a.pull(4)
    a.pop_pr()
    a.label("stock")
    a.const(back, 3)
    a.op(0x432B)  # jmp @r3
    a.nop()
    code = bytearray(a.finish())
    code[mova - STUB + 1] = (STUB + len(code) - (mova + 4 & ~3)) // 4
    return bytes(code) + NAME.encode() + b"\0"


def if_linn(a: Code, side: int, name: str) -> None:
    """Go on if the side's fighter is she, or else to ``name``."""
    slot = P1 + side * NEXT
    for field, value in ((FIGHTER, CHUN_LI), (MARK, LINN)):
        a.const(slot + field, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | value)
        a.branch("bf", f"not {name}")
    a.branch("bra", f"is {name}")
    a.nop()
    a.label(f"not {name}")
    a.branch("bra", name)
    a.nop()
    a.label(f"is {name}")


def words(a: Code, name: str, source: int, target: int, count: int) -> None:
    a.const(source, 1)
    a.const(target, 2)
    a.const(count, 3)
    a.label(name)
    a.op(0x6015)  # mov.w @r1+,r0
    a.op(0x2201)  # mov.w r0,@r2
    a.dt(3)
    a.branch("bf/s", name)
    a.add_imm(2, 2)


def send(a: Code, literal: int, name: str) -> None:
    """Send the calls through ``literal`` to ``name``, which must call ``back``."""
    a.const(literal, 1)
    a.mov_l_load(1, 0)
    a.const(name, 2)
    a.cmp_eq(2, 0)
    a.branch("bt", f"{name} sent")
    a.const(f"{name} was", 3)
    a.mov_l_store(0, 3)
    a.mov_l_store(2, 1)
    a.label(f"{name} sent")


def back(a: Code, literal: int, name: str) -> None:
    """Undo ``send``. Uses r0 to r2."""
    a.const(literal, 1)
    a.const(f"{name} was", 2)
    a.mov_l_load(2, 0)
    a.mov_l_store(0, 1)


def go_on(a: Code, name: str) -> None:
    a.const(f"{name} was", 3)
    a.mov_l_load(3, 3)
    a.op(0x432B)  # jmp @r3
    a.nop()
    a.align4()
    a.label(f"{name} was")
    a.long(0)


def music(a: Code) -> None:
    """Her theme in Versus and Training. An Arcade fight has its stage's, as Cammy's.

    The game has cleared the marks by now, but only a fight with her sends the call."""
    back(a, MUSIC, "music")
    a.const(MODES, 1)
    a.mov_b_load(1, 2)
    a.add_imm(1, 1)
    a.mov_b_load(1, 0)
    a.op(0x202B)  # or r2,r0
    a.tst(0, 0)
    a.branch("bt", "no theme")
    a.mov_imm(theme.ASKED, 5)
    send(a, FILE_NAMES, "names")
    a.label("no theme")
    go_on(a, "music")


def names(a: Code) -> None:
    """The game refuses a cue above 3C, so hers is swapped as its files are named."""
    a.mov(5, 0)
    a.tst(0, 0)
    a.branch("bt", "first name")
    back(a, FILE_NAMES, "names")
    a.label("first name")
    a.mov_imm(theme.CUE, 4)
    go_on(a, "names")


def voices(a: Code, at: int, lengths: tuple[int, int]) -> None:
    """For each side of hers: her bank over the stock one, where the sound driver finds
    it, and the rows of her sounds. ``at`` is where her sound file is."""
    a.push(4)
    back(a, AFTER_VOICES, "voices")
    tones, songs = lengths
    rows = at + -(-(tones + songs) // sounds.SECTOR) * sounds.SECTOR
    for side, bank in enumerate(BANKS):
        if_linn(a, side, f"after {side}")
        words(a, f"bank {side}", at, SOUND_RAM + bank, (tones + songs + 1) // 2)
        words(a, f"rows {side}", rows + 0x100 * side, SOUND_ROWS[side], 0x80)
        a.const(SOUND_MAP + 16 * side, 2)
        tag = side + 1 << 24
        for value in (
            tag | bank,
            1 << 31 | tones,
            1 << 28 | tag | bank + tones,
            1 << 31 | songs,
        ):
            a.const(value, 0)
            a.mov_l_store(0, 2)
            a.add_imm(4, 2)
        if side:
            a.mov_imm(3, 0)  # the banks in use: 2 for two of a kind in the game
            a.op(0x2F02)  # mov.l r0,@r15
        a.flush_over(f"after {side}")
    a.pull(4)
    go_on(a, "voices")


def starter(
    sizes: int,
    voice: int,
    lengths: tuple[int, int],
    art: int,
    checksum: int,
    tune: bool,
) -> bytes:
    """For each side with a marked Chun-Li: her file, her art, and forget what the
    game thinks it has loaded there."""
    a = Code(PACK | UNCACHED)
    a.branch("bra", "start")
    a.nop()
    a.long(checksum)
    a.label("start")
    a.push_pr()
    send(a, AFTER_VOICES, "voices")
    if tune:
        send(a, MUSIC, "music")
    for side, base in enumerate(linn.overlay.BASES):
        if_linn(a, side, f"next{side}")
        a.const(PACK | UNCACHED | HEAD + side * sizes, 1)
        a.const(base, 2)
        a.const(sizes // 4, 3)
        a.label(f"copy{side}")
        a.mov_l_load(1, 0, post=True)
        a.mov_l_store(0, 2)
        a.dt(3)
        a.branch("bf/s", f"copy{side}")
        a.add_imm(4, 2)
        a.const(PACK + art, 0)
        for at in ART[side]:
            a.const(at, 1)
            a.mov_l_store(0, 1)
        a.const(FORGET, 3)
        a.jsr(3)
        a.mov_imm(CHUN_LI + side * P2_FILES, 4)
        a.label(f"next{side}")
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()
    a.label("voices")
    voices(a, PACK | UNCACHED | voice, lengths)
    if tune:
        a.flush()
        a.label("music")
        music(a)
        a.flush()
        a.label("names")
        names(a)
    code = a.finish()
    assert len(code) <= HEAD, len(code)
    return code.ljust(HEAD, b"\0")


def pack(
    one: bytes,
    two: bytes,
    voice: bytes,
    lengths: tuple[int, int],
    art: bytes,
    tune: bool,
) -> tuple[bytes, int]:
    """(LINN.Z, its checksum)"""
    size = -(-len(one) // 4) * 4
    body = one.ljust(size, b"\0") + two.ljust(size, b"\0") + voice + art
    at = HEAD + 2 * size

    def start(checksum: int) -> bytes:
        return starter(size, at, lengths, at + len(voice), checksum, tune)

    checksum = zlib.crc32(start(0) + body)
    data = start(checksum) + body
    if len(data) > LIMIT:
        raise ValueError("over her part of the cartridge")
    return data, checksum


def patch_program(program: bytes, checksum: int) -> bytes:
    out = bytearray(program)
    call, at = CALL - PROGRAM_BASE, STUB - PROGRAM_BASE
    code = stub(int.from_bytes(out[call : call + 4], "big"), checksum)
    if len(code) > STUB_END - STUB:
        raise ValueError(f"the hook is {len(code)} bytes")
    if any(out[at : at + len(code)]):
        raise ValueError("the hook's place is taken")
    out[at : at + len(code)] = code
    struct.pack_into(">I", out, call, STUB)
    return bytes(out)


def build(files: dict[str, bytes], arcade: Path, tune: bool) -> tuple[bytes, bytes]:
    """(0.BIN, LINN.Z). ``tune``: her theme is on the disc."""
    one, two, art, _ = linn.build(files, arcade)
    voice, lengths = sounds.build(files["PL040.SET"], arcade)
    data, checksum = pack(one, two, voice, lengths, art, tune)
    return patch_program(files["0.BIN"], checksum), data
