"""Load Linn over a marked Chun-Li as a fight is set up (LIN-003, EXP-0129).

``build`` hooks the call that loads the stage, after the fighters' own files. With a
4 MiB cartridge and a slot marked 2 at ``+0x11F``, ``LINN.Z`` goes to the cartridge,
where it stays, and its first part puts her over that side's Chun-Li:

    0       code, with the pack's checksum at 4
    HEAD    her fighter file for P1, then for P2, her voice, Chun-Li's, and her art

The game loads the voices and asks for the music later. The code sends a call after
each of those, once, to its own part for it (LIN-007, EXP-0133).
"""

from __future__ import annotations

import struct
from importlib import import_module
from itertools import product
from pathlib import Path
from typing import NamedTuple

linn = import_module("research.experiments.EXP-0129.linn")
sounds = import_module("research.experiments.EXP-0133.sounds")
theme = import_module("research.experiments.EXP-0133.theme")
marks = import_module("research.experiments.EXP-0169.marks")
Code = import_module("research.experiments.EXP-0130.kit").Code

NAME, TEMPLATE = "LINN.Z", "ST01.Z;1"
PROGRAM_BASE = 0x06008000
# The C library's table of character kinds (0x06043E60), from character 80 on: zeros
# that only a number or format text with such a character would look up.
STUB, STUB_END = 0x06043EE0, 0x06043F60
CALL = 0x0601EAD8  # the stage loader's address, or whoever has hooked it
LOADER, FORGET = 0x060169FE, 0x0600D0D0
CARTRIDGE, FOUR_MIB = 0x24FFFFFF, 0x5C
THEME = 0x22600017  # 1 in LINN.Z when her theme is on the disc (EXP-0168)
PACK, UNCACHED, LIMIT = 0x02600000, 0x20000000, 0x200000
P1, NEXT = 0x0604F584, 0x400
FIGHTER, MARK, CHUN_LI, LINN = 0xA2, 0x11F, 4, 2
COMPUTER = 0xC5
HUD = 0x22700008  # LINS.Z's (EXP-0135), there since she was chosen
# A side's art, three times. The second goes back over the first in Dramatic Battle.
ART = (0x06053710, 0x06053714, 0x0604F35C), (0x06053718, 0x0605371C, 0x0604F360)
P2_FILES = 34
HEAD = 0x800
# Of Dramatic Battle (EXP-0093): its flag, and what the third fighter has.
DRAMATIC, THIRD_CODE, THIRD_ART = 0x0604F3B8, 0x02480000, 0x060A00D8
SURVIVAL = 0x0604F3B7  # 2 in Dramatic Survival, whose DRAMATIC is not 2
THIRD_VOICE, COLOUR_SETS, SET_SIZE = 0x02540000, 0x02570000, 3 * 160
# Literals with the routine that is called: how many voices there are (or Rose's hook,
# EXP-0014), the music (r5 the cue), and the names of its two files (r4 the cue, r5
# which; EXP-0021's own code).
AFTER_VOICES, MUSIC, FILE_NAMES = 0x060179A0, 0x0601F96C, 0x0601A868
MODES = 0x0604F3B3  # not 0 in Versus, and the next in Training
SOUND_RAM, BANKS = 0x25A00000, (0x46000, 0x5F000)
SOUND_MAP = 0x25A00510  # of a side's bank: where and how long its tones and songs are
SOUND_ROWS = 0x060489E4 + 0x300, 0x060489E4 + 0x900
LOADED_VOICES = 0x060635CC  # a byte for each side; FF is none
CONTINUE_VOICES = 0x20  # there: PLCON.SET, on the side that is not the player's


def stub(back: int, checksum: int, partner: int) -> bytes:
    """``partner`` is where Dramatic Battle keeps its partner's mark."""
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
    a.branch("bt", "marked")
    a.const(partner, 2)
    a.mov_b_load(2, 0)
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


def if_linn(a: Code, side: int, name: str, mark: int = LINN) -> None:
    """Go on if the side's fighter is she, or else to ``name``. Without the mark, if it
    is Chun-Li."""
    slot = P1 + side * NEXT
    for field, value in ((FIGHTER, CHUN_LI), (MARK, mark)):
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


class Voice(NamedTuple):
    data: bytes  # a sound file
    tones: int
    songs: int

    @property
    def rows(self) -> int:
        return -(-(self.tones + self.songs) // sounds.SECTOR) * sounds.SECTOR


def swap_marks(a: Code) -> None:
    """Each side's mark with the one kept from the fight"""
    a.const("fight's marks", 6)
    for side in range(2):
        a.const(P1 + side * NEXT + MARK, 1)
        a.add_imm(1, 6)
        a.mov_b_load(1, 2)
        a.mov_b_load(6, 3)
        a.mov_b_store(3, 1)
        a.mov_b_store(2, 6)


def which_load(a: Code) -> None:
    """Keep the marks of the fight's load. After it, go on only for the continue
    screen's, with those marks back; to "not hers" for any other."""
    a.const("fight's marks", 6)
    a.mov_b_load(6, 0)
    a.tst(0, 0)
    a.branch("bf", "second load")
    a.mov_imm(1, 0)
    a.mov_b_store(0, 6)
    for side in range(2):
        a.const(P1 + side * NEXT + MARK, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | LINN)
        a.branch("bt", f"keep {side}")
        a.mov_imm(1, 0)  # neither she nor Chun-Li, whose bank is not wanted there
        a.label(f"keep {side}")
        a.add_imm(1, 6)
        a.mov_b_store(0, 6)
    a.branch("bra", "her load")
    a.nop()
    a.label("second load")
    back(a, AFTER_VOICES, "voices")
    a.const(LOADED_VOICES, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | CONTINUE_VOICES)
    a.branch("bt", "continue")
    a.add_imm(1, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | CONTINUE_VOICES)
    a.branch("bt", "continue")
    a.branch("bra", "not hers")
    a.nop()
    a.label("continue")
    a.const("fight's marks", 6)
    a.mov_imm(2, 0)
    a.mov_b_store(0, 6)
    swap_marks(a)
    a.flush_over("her load")


def voices(a: Code, at: int, hers: Voice, stock: Voice) -> None:
    """For each side of hers: her bank over the stock one, where the sound driver finds
    it, and the rows of her sounds. ``at`` is where the two sound files are.

    The game gives Linn and Chun-Li one bank, as two of a kind, so Chun-Li gets her own
    too. The next fight must load both sides' voices again.

    The call stays for one more load. If it is the continue screen's, her yell there is
    hers too (EXP-0146); her mark in the slot is gone by then."""
    a.push(4)
    which_load(a)
    a.const(LOADED_VOICES, 1)
    a.mov_imm(-1, 0)
    a.op(0x2101)  # mov.w r0,@r1
    both = (LINN, at, hers), (0, at + len(hers.data), stock)
    for (side, bank), (mark, start, voice) in product(enumerate(BANKS), both):
        name = f"{side} {mark}"
        tones, songs = voice.tones, voice.songs
        if_linn(a, side, f"after {name}", mark)
        words(a, f"bank {name}", start, SOUND_RAM + bank, (tones + songs + 1) // 2)
        rows = start + voice.rows + 0x100 * side
        words(a, f"rows {name}", rows, SOUND_ROWS[side], 0x80)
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
        a.flush_over(f"after {name}")
    a.const("fight's marks", 6)
    a.mov_b_load(6, 0)
    a.op(0x8802)  # cmp/eq #2,r0
    a.branch("bf", "not hers")
    swap_marks(a)
    a.label("not hers")
    a.pull(4)
    go_on(a, "voices")
    a.label("fight's marks")
    a.long(
        0
    )  # 0, 1 after the fight's load, 2 in the continue screen's; then a side each


def unmark(a: Code) -> None:
    """The computer's Chun-Li is Chun-Li, whoever a player was on that side before. In
    Versus and Training a player chose her."""
    a.const(MODES, 1)
    a.mov_b_load(1, 0)
    a.add_imm(1, 1)
    a.mov_b_load(1, 2)
    a.op(0x202B)  # or r2,r0
    a.tst(0, 0)
    a.branch("bf", "marked")
    for side in range(2):
        a.const(P1 + side * NEXT + COMPUTER, 1)
        a.mov_b_load(1, 0)
        a.tst(0, 0)
        a.branch("bt/s", f"player {side}")
        a.mov_imm(0, 0)
        a.const(P1 + side * NEXT + MARK, 1)
        a.mov_b_store(0, 1)
        a.label(f"player {side}")
    a.label("marked")


def partner(a: Code, sizes: int, at: int, voice: Voice, art: int) -> None:
    """Dramatic Battle, or Dramatic Survival, has just made its third fighter of
    Chun-Li's files. Put hers in their place, and her first costumes over Chun-Li's.
    ``at`` is where they are, with her voice after them."""
    a.const(DRAMATIC, 1)
    a.mov_b_load(1, 0)
    a.op(0x8802)  # cmp/eq #2,r0
    a.branch("bt", "a partner")
    a.const(SURVIVAL, 1)
    a.mov_b_load(1, 0)
    a.op(0x8802)
    a.branch("bf", "no partner")
    a.label("a partner")
    a.const("partner's", 1)
    a.mov_l_load(1, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | LINN)
    a.branch("bf", "no partner")
    # An address in the file is SLOT higher in P2's than in P1's.
    slot = linn.overlay.SLOT
    a.const(PACK | UNCACHED | HEAD, 1)
    a.const(PACK | UNCACHED | HEAD + sizes, 2)
    a.const(THIRD_CODE, 3)
    a.const(sizes // 4, 4)
    a.const(slot, 5)
    a.const(THIRD_CODE - linn.overlay.BASES[0], 6)
    a.label("third")
    a.mov_l_load(1, 0, post=True)
    a.mov_l_load(2, 7, post=True)
    a.op(0x3708)  # sub r0,r7
    a.cmp_eq(5, 7)
    a.branch("bf", "no address")
    a.add(6, 0)
    a.label("no address")
    a.mov_l_store(0, 3)
    a.dt(4)
    a.branch("bf/s", "third")
    a.add_imm(4, 3)
    a.const(PACK + art, 0)
    a.const(THIRD_ART, 1)
    a.mov_l_store(0, 1)
    words(a, "her sets", at, COLOUR_SETS + CHUN_LI * SET_SIZE, SET_SIZE // 2)
    start = at + SET_SIZE
    words(a, "her voice", start, THIRD_VOICE, len(voice.data) // 2)
    a.label("no partner")


def starter(
    sizes: int,
    voice: int,
    hers: Voice,
    stock: Voice,
    art: int,
    checksum: int,
    mark: int = 0,
    tune: bool = False,
) -> bytes:
    """For each side with a marked Chun-Li: her file, her art, and forget what the
    game thinks it has loaded there. ``mark`` is where the partner's mark is, and
    ``tune`` is whether her theme is on the disc, which the code reads at THEME."""
    a = Code(PACK | UNCACHED)
    a.branch("bra", "start")
    a.nop()
    a.long(checksum)
    a.long(hers.tones)  # for the partner's voice, as the game has them for a fighter
    a.long(hers.songs)
    a.label("partner's")
    a.long(mark)
    a.long(int(tune))
    a.label("start")
    a.push_pr()
    unmark(a)
    send(a, AFTER_VOICES, "voices")
    a.const("fight's marks", 1)
    a.mov_imm(0, 0)
    a.mov_b_store(0, 1)
    a.const(THEME, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "no tune")
    send(a, MUSIC, "music")
    a.label("no tune")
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
    partner(a, sizes, PACK | UNCACHED | voice - SET_SIZE, hers, art)
    a.call(HUD)
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()
    a.label("voices")
    voices(a, PACK | UNCACHED | voice, hers, stock)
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
    hers: Voice,
    stock: Voice,
    art: bytes,
    tune: bool,
    number: int,
    sets: bytes = bytes(SET_SIZE),
    mark: int = 0,
) -> bytes:
    """LINN.Z. ``number`` is what the game knows it by."""
    size = -(-len(one) // 4) * 4
    body = one.ljust(size, b"\0") + two.ljust(size, b"\0")
    body += sets + hers.data + stock.data + art
    at = HEAD + 2 * size + SET_SIZE

    end = at + len(hers.data) + len(stock.data)
    data = starter(size, at, hers, stock, end, number, mark, tune) + body
    if len(data) > LIMIT:
        raise ValueError("over her part of the cartridge")
    return data


def patch_program(program: bytes, checksum: int, mark: int) -> bytes:
    out = bytearray(program)
    call, at = CALL - PROGRAM_BASE, STUB - PROGRAM_BASE
    code = stub(int.from_bytes(out[call : call + 4], "big"), checksum, mark)
    if len(code) > STUB_END - STUB:
        raise ValueError(f"the hook is {len(code)} bytes")
    if any(out[at : at + len(code)]):
        raise ValueError("the hook's place is taken")
    out[at : at + len(code)] = code
    struct.pack_into(">I", out, call, STUB)
    return bytes(out)


def build(
    files: dict[str, bytes], arcade: Path, tune: bool, mark: int, number: int
) -> tuple[bytes, bytes, marks.Taken]:
    """(0.BIN, LINN.Z, what it has of the set). ``tune``: her theme is on the disc.
    ``mark``: where Dramatic Battle keeps its partner's mark."""
    one, two, art, layouts, painted = linn.build(files, arcade)
    chun_li = files["PL040.SET"]
    sound = sounds.clips(arcade)
    voice, lengths, clips = sounds.build(chun_li, sound)
    stock = Voice(chun_li, sounds.STOCK_SONGS, sounds.STOCK_SONGS_SIZE)
    rows = linn.colours(linn.avsp.load(arcade)[0])
    body, effects = rows[: 32 * len(linn.COSTUMES)], rows[32 * len(linn.COSTUMES) :]
    sets = b"".join(body[32 * i : 32 * i + 32] + effects for i in range(3))
    hers = Voice(voice, *lengths)
    data = pack(one, two, hers, stock, bytes(art.data), tune, number, sets, mark)

    Mark, size = marks.Mark, -(-len(one) // 4) * 4
    at = HEAD + 2 * size
    found = art.marks("linn", len(data) - len(art.data))
    for file in (HEAD, HEAD + size):
        found.append(Mark(file + painted, len(rows), "colours", 0))
        used = [(layout, file + place) for layout, place in layouts.items()]
        found += art.place_marks("linn", used)
    for i in range(3):
        found.append(Mark(at + 160 * i, 32, "colours", 32 * i))
        found.append(Mark(at + 160 * i + 32, 128, "colours", len(body)))
    at += SET_SIZE
    found += [
        Mark(at + start, len(sound[name][0]), f"clip.{name}", 0)
        for name, start in clips.items()
    ]
    parts = art.parts("linn") | {"colours": rows}
    parts |= {f"clip.{name}": clip for name, (clip, _) in sound.items()}
    taken = marks.Taken(found, parts, list(art.taken))
    return patch_program(files["0.BIN"], number, mark), data, taken
