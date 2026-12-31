"""Add moves to a fighter file: animations, boxes, specials and shots (EXP-0130).

An animation's record is 12 bytes: how long, a flag word (``0x8000`` last, low byte a
mark that the move's code waits for), the picture, how many records to go back at the
mark that the move's code waits for), the picture, how many records to go back at the
after the end of the stock file and still be reached from the stock tables.
"""

from __future__ import annotations

import struct
import sys
from collections.abc import Callable, Sequence
from importlib import import_module
from pathlib import Path
from typing import Any, NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
dramatic = import_module("research.experiments.EXP-0093.dramatic")


class Code(dramatic.Code):  # type: ignore[misc, name-defined]
    def flush_over(self, name: str) -> None:
        """``flush`` in the middle of a routine."""
        self.branch("bra", name)
        self.nop()
        self.flush()
        self.label(name)


TABLE = 0x8F14  # the function table
ANIMATIONS, BOXES = 0xCC68, 0xCF68
SHOT_ANIMATIONS, SHOT_BOXES = 0x8B14, 0x8BEC
SHOT_RECTS, SHOT_HITS = 0xE73C, 0xE74C  # a pair of pointers to these is at 0xE82C
SPECIALS = (
    0x1138,
    0x1134,
)  # literals: the routines of the specials, hers and the CPU's
MAY_CANCEL = 0x112C  # literal: the routines that say if a special may start
HITS, RECTS = 0x36A4, {"head": 0x33FC, "body": 0x3504, "legs": 0x35D4}
FRAME_BASE = 0xEB44
FOREVER = 0xFFF
Picture = tuple[int | None, str]
# (frames, mark, picture, box record)
Step = tuple[int, int, Picture, int]

# Slot and object fields
STEP, VX, VY, AX, AY = 7, 0x4C, 0x50, 0x54, 0x58
AIR, STRENGTH, SPECIAL, SHOTS, SHOT = 0x45, 0x122, 0x152, 0x238, 0x144
OWNER, FACING, SIDE = 0x3C, 0x0B, 0xA1
# One list holds the code of every shot by kind, for both sides: with Chun-Li's kinds
# hers would run for Chun-Li's shots too (EXP-0134). No fighter's file has these two.
# The game's tables for a kind have 32 rows; the low five bits are the stock kind
# (EXP-0146).
# (its stock kind, the new kind, where the list's address is, where the kind is set)
SHOT_LIST = 0x0600C200
OWN_KINDS = ((0x04, 0x24, 0x14C, 0x16D6), (0x15, 0x35, 0x154, 0x205A))
# +9C: the picture a shot changes to when it meets another. A number past the table
# resets the console (EXP-0134).
KEEP_PICTURE = 0xFF
TRAIL = 0x40  # a normal's step with mark 0x40 + n fires shot n
MOTION = 0x40  # a special's step with mark 0x40 + n starts motion n
SOUND, FIRST_SOUND = 0x3A, 0x72  # shot numbers from 0x3A on are sounds, from 72
STOCK_HITS = 0x7F
STATE, GROUND = 6, 0x70  # 7 in a special, 8 in a super; how low her feet can be
# The game's routines
PLAY = 0x0607C1B0  # r4 object, r5 animation
NEXT = 0x0607C2F8  # r4: one frame of it
DONE = 0x0607C3E2  # r4: back to standing
PLAY_SHOT = 0x0608726C  # r4 shot, r5 shot animation
SHOW = 0x0601B906  # r4 shot: draw it, or say it is off the screen
AGAIN = 0x06080F94  # r4: may the next move start already
GET_OBJECT = 0x0601C0CE  # r0: an object, or 0
METER = 0x060807AC  # r4, r5: how much
SAY = 0x06019112  # r4 slot, r5 its side, r6 sound


class Special(NamedTuple):
    """One animation for each strength, or level of a super. The first two steps of a
    super are (4, 0) and (56, 1), the stock freeze, and the third has mark 0."""

    animations: Sequence[int]
    landing: int = 0  # the animation after a motion through the air
    meter: int = 0
    super: bool = False
    sound: int = 0  # as it starts; a super has the game's


class Command(NamedTuple):
    row: int  # of the game's motions
    special: int
    kick: bool = False
    super: bool = False
    own_shot: bool = True  # may start while a shot of hers is out


def attack(
    stock: bytes,
    box: tuple[int, int, int, int],
    damage: int | None = None,
    serial: int = 1,
    special: bool | None = None,
) -> bytes:
    """An attack record. ``serial`` tells the hits of one move apart: the other fighter
    is not hit twice by the same. ``special`` makes a normal's record a special's, which
    costs life when blocked and may follow a hit of the same move; False takes that cost
    away."""
    out = bytearray(struct.pack(">4h", *box) + stock[8:])
    if damage is not None:
        for at in (8, 26):
            out[at] = out[at] & 0xC0 | damage
    out[18] = out[18] & 0x80 | serial
    out[24] = max(out[24], serial - 1)  # how many hits of the move it may follow
    if special:
        out[8] |= 0x80
        out[26] |= 0x80
        out[20:24] = bytes([1, 2, 0, 0x83])
    elif special is False:
        out[8] &= 0x7F
        out[26] &= 0x7F
        out[20] = 0  # this one decides, for a shot (EXP-0146)
    return bytes(out)


class Kit:
    def __init__(self, o: Any, frames: Any) -> None:
        self.o, self.frames = o, frames
        self.hits: list[bytes] = []  # after the stock ones
        self.motions: list[bytes] = []
        self.specials: dict[int, Special] = {}
        self.commands: list[Command] = []
        self.quick = 0  # the special that forward with HP is

    # --- data

    def fit(self, hit: int, x: int, y: int, w: int, h: int) -> None:
        """Move the box of an attack: its middle, and half of each side."""
        self.o.write(HITS + 32 * hit, struct.pack(">4h", x, y, w, h))

    def rect(self, kind: str, number: int, x: int, y: int, w: int, h: int) -> None:
        """Move a box where she can be hit."""
        self.o.write(RECTS[kind] + 8 * number, struct.pack(">4h", x, y, w, h))

    def record(self, animation: int, step: int) -> int:
        """Where a step of a stock attack animation is"""
        return int(self.o.long(ANIMATIONS + 4 * animation) - self.o.address(0)) + (
            12 * step
        )

    def box(self, like: int, alert: int = 0, **change: int) -> int:
        """A copy of a box record with some of head, body, legs, hit and push changed.
        ``alert`` is how near the other can block it, in pixels, and the kind of move
        (``C0`` a special, ``D8`` a super). It must be there before the hit is."""
        out = bytearray(self.o.data[BOXES + 16 * like :][:16])
        if alert:
            out[6:8], out[14:16] = alert.to_bytes(2, "big"), bytes(2)
        for name, value in change.items():
            out[("head", "body", "legs", "hit", "push").index(name)] = value
        while (self.o.append(b"") - BOXES) % 16:
            self.o.append(bytes(4))
        return (self.o.append(bytes(out)) - BOXES) // 16

    def animation(self, steps: Sequence[Step], loop: int = 0) -> int:
        """Its number. The last step stays, or goes ``loop`` records back."""
        out = b""
        for i, (count, mark, picture, box) in enumerate(steps):
            last = i == len(steps) - 1
            out += struct.pack(
                ">HHhhHH",
                count,
                mark | 0x8000 * last,
                self.frames.entry(picture),
                -loop if last else 0,
                0,
                box,
            )
        at = self.o.append(out)
        pointer = self.o.append(struct.pack(">I", self.o.address(at)), [0])
        assert (pointer - ANIMATIONS) % 4 == 0
        return int(pointer - ANIMATIONS) // 4

    def split(
        self, animation: int, step: int, parts: Sequence[tuple[int, str]]
    ) -> None:
        """Show a stock attack's step as several, each (frames, ops of its picture)."""
        records, at = [], self.record(animation, 0)
        while not records or not records[-1][1] & 0x8000:
            records.append(struct.unpack_from(">HHhHHH", self.o.data, at))
            at += 12
        count, flags, place, *rest = records[step]
        assert sum(n for n, _ in parts) == count
        frame = next(k for k, v in self.frames.at.items() if v - FRAME_BASE == place)[0]
        records[step : step + 1] = [
            (n, flags, self.frames.entry((frame, ops)), *rest) for n, ops in parts
        ]
        data = b"".join(struct.pack(">HHhHHH", *r) for r in records)
        self.o.write(
            ANIMATIONS + 4 * animation,
            struct.pack(">I", self.o.address(self.o.append(data))),
            [0],
        )

    def hit(self, like: int, box: tuple[int, int, int, int], **change: int) -> int:
        """The number of a new attack like stock ``like``; see ``attack``."""
        stock = bytes(self.o.data[HITS + 32 * like :][:32])
        self.hits.append(attack(stock, box, **change))
        return STOCK_HITS + len(self.hits) - 1

    def motion(self, vx: float, ax: float = 0, vy: float = 0, ay: float = 0) -> int:
        """The mark of a step from which she moves so, in pixels a frame; with ``vy``
        she is in the air until she is back at the ground."""
        self.motions.append(
            struct.pack(">4i", *(round(v * 65536) for v in (vx, ax, vy, ay)))
        )
        return MOTION + len(self.motions) - 1

    # --- code

    def code(self, write: Callable[[Any], None]) -> int:
        """Assemble at the end of the file and return the address (P1's)."""
        a = Code(self.o.address(self.o.append(b"")))
        write(a)
        blob = a.finish()
        low, high = self.o.address(0), self.o.address(0x1D000)
        links = [
            i
            for i in range(0, len(blob) - 3, 4)
            if low <= int.from_bytes(blob[i : i + 4], "big") < high
        ]
        assert self.o.address(self.o.append(blob, links)) == a.origin
        return int(a.origin)

    def table(self, addresses: Sequence[int]) -> int:
        """A table of pointers into the file; its address"""
        blob = struct.pack(f">{len(addresses)}I", *addresses)
        return int(self.o.address(self.o.append(blob, range(0, len(blob), 4))))

    def point(self, at: int, old: int, new: int) -> None:
        """Change a pointer in the file."""
        self.o.patch(at, struct.pack(">I", old), struct.pack(">I", new), [0])


class Shot(NamedTuple):
    """What leaves her: a bolt, or with ``still`` only a picture (flash, trail)."""

    animation: int
    dx: int = 0  # forward of her middle
    dy: int = 0  # above her feet
    vx: float = 0  # pixels a frame, forward
    vy: float = 0  # and up
    still: bool = False
    sound: int = 0

    def row(self) -> bytes:
        return struct.pack(
            ">iihhBBBB",
            round(self.vx * 65536),
            round(self.vy * 65536),
            self.dx,
            self.dy,
            KEEP_PICTURE,
            self.animation,
            self.still,
            self.sound,
        )


class Armoury:
    """Her shots. Every shot of hers is a stock ``shots[4]`` object with its number in
    the byte +3, and starts, flies, hits and ends in the stock routines."""

    def __init__(self, kit: Kit) -> None:
        self.kit, o = kit, kit.o
        self.shots: list[Shot] = []
        at = SHOT_ANIMATIONS
        self.animations = [o.long(i) for i in range(at, at + 4 * 54, 4)]
        self.hits = [bytes(o.data[SHOT_HITS + 32 * i :][:32]) for i in range(7)]

    def animation(
        self, steps: Sequence[tuple[int, Picture, int]], loop: int = 0
    ) -> int:
        """``steps`` as (frames, picture, shot box record)"""
        number = self.kit.animation([(n, 0, p, b) for n, p, b in steps], loop)
        self.animations.append(self.kit.o.long(ANIMATIONS + 4 * number))
        return len(self.animations) - 1

    def box(self, stock: bytes, box: tuple[int, int, int, int], **change: int) -> int:
        """A box record with a new attack; see ``attack``."""
        o = self.kit.o
        self.hits.append(attack(stock, box, **change))
        while (o.append(b"") - SHOT_BOXES) % 16:
            o.append(bytes(4))
        record = bytes([1, 0, 0, len(self.hits) - 1]) + bytes(12)
        return int(o.append(record) - SHOT_BOXES) // 16

    def add(self, shot: Shot) -> int:
        if len(self.shots) >= SOUND:
            raise ValueError("too many shots")
        self.shots.append(shot)
        return len(self.shots) - 1

    def fire(self) -> int:
        """The routine: r4 her slot, r5 the shot's number. Call after every ``add``."""
        kit, o = self.kit, self.kit.o
        table = kit.table(self.animations)
        kit.point(TABLE + 0x54, o.address(SHOT_ANIMATIONS), table)
        hits = o.address(o.append(b"".join(self.hits)))
        pair = kit.table([o.address(SHOT_RECTS), hits])
        rows = o.address(o.append(b"".join(s.row() for s in self.shots)))
        spawn = kit.code(lambda a: start_shot(a, rows, pair, o.address(0x2FA0)))
        kit.point(0xE834, o.address(0x2EFC), spawn)
        end = kit.code(lambda a: forget_kind(a, rows, o.address(0x3038)))
        kit.point(0xE840, o.address(0x3038), end)
        for old, new, listed, made in OWN_KINDS:
            stock, own = (struct.pack(">I", SHOT_LIST + 4 * k) for k in (old, new))
            o.patch(listed, stock, own)
            o.patch(made, bytes((0xE0, old)), bytes((0xE0, new)))
        return kit.code(new_shot)


def say(sound: int) -> int:
    """The mark of a special's step that makes a sound"""
    if not 0 <= sound - FIRST_SOUND < MOTION - SOUND - 1:
        raise ValueError(f"sound {sound:X} has no mark")
    return SOUND + 1 + sound - FIRST_SOUND


def new_shot(a: Any) -> None:
    """r4 her slot, r5 the shot's number, or a sound's"""
    a.mov_imm(SOUND, 0)
    a.cmp_hs(0, 5)
    a.branch("bf", "shot")
    a.mov(5, 6)
    a.add_imm(FIRST_SOUND - SOUND, 6)
    a.get("b", SIDE, 4, 5)
    a.const(SAY, 3)
    a.op(0x432B)  # jmp @r3
    a.nop()
    a.label("shot")
    a.push(14, 13)
    a.push_pr()
    a.mov(4, 14)
    a.mov(5, 13)
    a.call(GET_OBJECT)
    a.tst(0, 0)
    a.branch("bt", "none")
    a.mov(0, 4)
    a.mov_imm(1, 1)
    a.mov_b_store(1, 4)
    a.mov_imm(OWN_KINDS[0][1], 1)
    a.put("b", 1, 2, 4)
    a.put("b", 13, 3, 4)
    a.mov_imm(0, 1)
    for field in (4, 5, 6, 7, 0x9F):
        a.put("b", 1, field, 4)
    a.put("w", 1, 0x5C, 4)
    for field in (0x66, 0x65, 0x0E, 0x0B, 0x0C, 0x0D):
        a.get("b", field, 14, 1)
        a.put("b", 1, field, 4)
    for field in (0x26, 0x10, 0x14):
        a.get("w", field, 14, 1)
        a.put("w", 1, field, 4)
    a.get("b", STRENGTH, 14, 1)
    a.put("b", 1, 0x9E, 4)
    a.put("l", 14, OWNER, 4)
    a.put("l", 4, SHOT, 14)
    a.get("b", SHOTS, 14, 1)
    a.add_imm(1, 1)
    a.put("b", 1, SHOTS, 14)
    a.label("none")
    a.pop_pr()
    a.pull(13, 14)
    a.rts()
    a.nop()


def start_shot(a: Any, rows: int, pair: int, fly: int) -> None:
    """State 0 of a shot (stock ``060A5AFC``), with the numbers from its row"""
    a.push(14, 13)
    a.push_pr()
    a.mov(4, 14)
    a.get("b", 3, 14, 13)
    for _ in range(4):
        a.shll(13)
    a.const(rows, 1)
    a.add(1, 13)
    a.mov_imm(1, 1)
    a.put("b", 1, 4, 14)
    a.mov_imm(0, 1)
    for field in (9, AIR):
        a.put("b", 1, field, 14)
    a.get("l", OWNER, 14, 4)
    a.get("b", 0x49, 4, 1)
    a.put("b", 1, 0x49, 14)
    a.get("w", 0x1C, 4, 1)
    a.put("w", 1, 0x1C, 14)
    a.const(pair, 1)
    a.put("l", 1, 0x6C, 14)
    a.get("b", 12, 13, 1)
    a.put("b", 1, 0x9C, 14)
    a.get("l", 0, 13, 5)
    a.get("w", 8, 13, 6)
    a.get("b", FACING, 14, 1)
    a.tst(1, 1)
    a.branch("bf", "right")
    a.op(0x655B)  # neg r5,r5
    a.op(0x666B)  # neg r6,r6
    a.label("right")
    a.put("l", 5, VX, 14)
    a.get("w", 0x10, 14, 1)
    a.add(6, 1)
    a.put("w", 1, 0x10, 14)
    a.get("w", 10, 13, 6)
    a.get("w", 0x14, 14, 1)
    a.op(0x3168)  # sub r6,r1
    a.put("w", 1, 0x14, 14)
    a.get("l", 4, 13, 1)
    a.put("l", 1, VY, 14)
    a.const(0x0600C058, 2)
    a.get("b", SIDE, 4, 1)
    a.tst(1, 1)
    a.branch("bt", "side")
    a.const(0x0600C158, 2)
    a.label("side")
    a.mov_l_load(2, 1)
    a.put("l", 1, 0x8C, 14)
    a.get("b", 13, 13, 5)
    a.mov(14, 4)
    a.call(PLAY_SHOT)
    a.get("b", 15, 13, 6)
    a.tst(6, 6)
    a.branch("bt", "quiet")
    a.get("l", OWNER, 14, 4)
    a.get("b", SIDE, 4, 5)
    a.call(SAY)
    a.label("quiet")
    a.get("b", 14, 13, 1)
    a.tst(1, 1)
    a.const(fly, 3)
    a.branch("bt", "go")
    a.get("l", OWNER, 14, 4)  # it is no shot of hers that would forbid the next
    a.get("b", SHOTS, 4, 1)
    a.add_imm(-1, 1)
    a.put("b", 1, SHOTS, 4)
    a.mov_imm(2, 1)  # a picture starts where a bolt that has hit is
    a.put("b", 1, 4, 14)
    a.mov_imm(1, 1)
    a.put("b", 1, 5, 14)
    a.const(SHOW, 3)
    a.label("go")
    a.mov(14, 4)
    a.pop_pr()
    a.pull(13, 14)
    a.op(0x432B)  # jmp @r3
    a.nop()


def forget_kind(a: Any, rows: int, end: int) -> None:
    """State 3 of a shot: leave +3 clear for the object's next user. The stock end
    counts one shot less, which a picture was not."""
    a.get("b", 3, 4, 1)
    for _ in range(4):
        a.shll(1)
    a.const(rows, 2)
    a.add(2, 1)
    a.get("b", 14, 1, 1)
    a.get("l", OWNER, 4, 2)
    a.get("b", SHOTS, 2, 3)
    a.add(1, 3)
    a.put("b", 3, SHOTS, 2)
    a.mov_imm(0, 1)
    a.put("b", 1, 3, 4)
    a.const(end, 3)
    a.op(0x432B)  # jmp @r3
    a.nop()


def jump(a: Any, target: int) -> None:
    """Leave a routine that pushed r14, r13 and pr, with r4 = r14."""
    a.mov(14, 4)
    a.pop_pr()
    a.pull(13, 14)
    a.const(target, 3)
    a.op(0x432B)  # jmp @r3
    a.nop()


def fire_mark(a: Any, fire: int, low: int, high: int) -> None:
    """If the step has a mark from ``low`` up to ``high``, clear it and fire."""
    a.get("w", 0x3A, 14, 1)
    a.op(0x611C)  # extu.b r1,r1
    a.mov_imm(low, 2)
    a.op(0x3128)  # sub r2,r1
    a.mov_imm(high - low, 2)
    a.cmp_hs(2, 1)
    a.branch("bt", "no mark")
    a.mov(1, 5)
    a.get("w", 0x3A, 14, 1)
    a.const(0xFF00, 2)
    a.op(0x2129)  # and r2,r1
    a.put("w", 1, 0x3A, 14)
    a.mov(14, 4)
    a.call(fire)
    a.label("no mark")


def runner(
    a: Any, at: Callable[[int], int], rows: int, motions: int, fire: int
) -> None:
    """All her specials. ``at`` gives an address in her file, ``rows`` is the table of
    ``Special`` rows. A step's mark n below ``MOTION`` fires shot n - 1."""
    a.push(14, 13)
    a.push_pr()
    a.mov(4, 14)
    a.get("b", SPECIAL, 14, 13)
    for _ in range(4):
        a.shll(13)
    a.const(rows, 1)
    a.add(1, 13)
    a.get("b", STEP, 14, 1)
    a.tst(1, 1)
    a.branch("bf", "going")
    a.get("b", 9, 13, 1)
    a.tst(1, 1)
    a.branch("bt", "special")
    a.call(at(0x1EB6))  # the stock start of a super; it moves STEP on
    a.branch("bra", "start")
    a.nop()
    a.label("special")
    a.mov_imm(1, 1)
    a.put("b", 1, STEP, 14)
    a.get("b", 8, 13, 5)
    a.call(METER)
    a.mov(14, 5)
    a.const(0x0604F384, 4)
    a.call(0x0601CE84)
    a.get("b", 10, 13, 6)
    a.tst(6, 6)
    a.branch("bt", "start")
    a.mov(14, 4)
    a.get("b", SIDE, 14, 5)
    a.call(SAY)
    a.label("start")
    a.mov_imm(0, 1)
    for field in (VX, VY, AX, AY):
        a.put("l", 1, field, 14)
    a.get("b", STRENGTH, 14, 1)
    a.add(13, 1)
    a.op(0x6511)  # mov.w @r1,r5
    jump(a, PLAY)

    a.label("going")
    a.get("b", 9, 13, 1)
    a.tst(1, 1)
    a.branch("bt", "run")
    a.get("b", STEP, 14, 0)
    for step, stock in ((1, 0x1F3C), (2, 0x1F9E)):  # the freeze of a super
        a.op(0x8800 | step)  # cmp/eq #step,r0
        a.branch("bf", f"not {step}")
        jump(a, at(stock))
        a.label(f"not {step}")
    a.flush_over("run")
    a.mov(14, 4)
    a.call(at(0x27FE))  # move by the velocities
    a.get("b", AIR, 14, 1)
    a.tst(1, 1)
    a.branch("bt", "ground")
    a.get("l", VY, 14, 1)
    a.op(0x4111)  # cmp/pz r1
    a.branch("bt", "ground")
    a.get("w", 0x14, 14, 1)
    a.get("w", GROUND, 14, 2)
    a.op(0x3123)  # cmp/ge r2,r1
    a.branch("bf", "ground")
    a.put("w", 2, 0x14, 14)
    a.mov_imm(0, 1)
    a.put("w", 1, 0x16, 14)
    a.put("b", 1, AIR, 14)
    for field in (VX, VY, AX, AY):
        a.put("l", 1, field, 14)
    a.mov(14, 4)
    a.call(0x0602E1D8)  # dust
    a.get("w", 6, 13, 5)
    jump(a, PLAY)
    a.label("ground")
    a.get("w", 0x3A, 14, 1)
    a.op(0x4111)  # cmp/pz r1
    a.branch("bf", "over")
    a.mov(14, 4)
    a.call(AGAIN)
    a.mov(14, 4)
    a.call(NEXT)
    fire_mark(a, fire, 1, MOTION)
    a.flush_over("moved")
    a.get("w", 0x3A, 14, 1)
    a.op(0x611C)  # extu.b r1,r1
    a.mov_imm(MOTION, 2)
    a.op(0x3128)  # sub r2,r1
    a.mov_imm(0x3F, 2)
    a.cmp_hs(2, 1)
    a.branch("bt", "done")
    for _ in range(4):
        a.shll(1)
    a.const(motions, 2)
    a.add(1, 2)
    for field in (VX, AX, VY, AY):
        a.mov_l_load(2, 1, post=True)
        a.put("l", 1, field, 14)
    a.get("l", VY, 14, 1)
    a.tst(1, 1)
    a.branch("bt", "clear")
    a.mov_imm(1, 1)
    a.put("b", 1, AIR, 14)
    a.label("clear")
    a.get("w", 0x3A, 14, 1)
    a.const(0xFF00, 2)
    a.op(0x2129)  # and r2,r1
    a.put("w", 1, 0x3A, 14)
    a.label("done")
    a.pop_pr()
    a.pull(13, 14)
    a.rts()
    a.nop()

    a.label("over")
    a.mov_imm(0, 1)
    for field in (VX, VY, AX, AY):
        a.put("l", 1, field, 14)
    a.get("l", 0x40, 14, 1)
    a.const(0x06053974, 2)
    a.mov_l_store(1, 2)
    a.mov_imm(5, 2)
    a.put("b", 2, 0x241, 1)
    jump(a, DONE)


def commands(a: Any, at: Callable[[int], int], rows: Sequence[Command]) -> None:
    """Her command recogniser: the stock tests of a throw and a taunt, ``rows`` in
    their order, and the two Alpha Counters."""
    a.push(14, 13)
    a.push_pr()
    a.mov(4, 14)
    for test, start in ((0x0607D420, 0x0D9A), (0x0607D3F8, 0x0F28)):
        a.mov(14, 4)
        a.call(test)
        both(a, lambda start=start: a.call(at(start)))
    for slot, row in enumerate(rows):
        punch_super = 0x060975C0 + 28 * 24 + 24
        if row.kick and row.super:  # the game has no such row: borrow the punch's
            a.const(punch_super, 13)
            a.const(0x00200700, 1)
            a.mov_l_store(1, 13)
        a.mov(14, 4)
        a.mov_imm(slot, 5)
        a.mov_imm(row.row, 6)
        a.call(0x0607D120)
        if row.kick and row.super:
            a.const(0x00100070, 1)
            a.mov_l_store(1, 13)
        both(a, lambda row=row: start_special(a, row))
        a.flush_over(f"after {slot}")
    for slot, row_, start in ((8, 13, 0x0DF8), (9, 14, 0x0EA4)):
        a.mov(14, 4)
        a.mov_imm(slot, 5)
        a.mov_imm(row_, 6)
        a.call(0x0607D120)
        both(a, lambda start=start: a.call(at(start)))
    a.label("yes")
    a.pop_pr()
    a.pull(13, 14)
    a.rts()
    a.nop()


def both(a: Any, start: Callable[[], None]) -> None:
    """If r0 is not 0, ``start``; and if r0 is not 0 then, go to "yes"."""
    label = f"no {a.pc:X}"
    for step in (1, 2):
        a.op(0x600C)  # extu.b r0,r0
        a.tst(0, 0)
        a.branch("bt", label)
        if step == 1:
            a.mov(14, 4)
            start()
    a.const("yes", 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    a.label(label)


def start_special(a: Any, row: Command) -> None:
    """r4 and r14 her slot; r0 = 1 if the special starts, else 0"""
    no = f"refuse {a.pc:X}"
    a.mov_imm(0, 0)
    if row.super:
        a.get("w", 0xBE, 14, 1)
        a.mov_imm(48, 2)
        a.op(0x3123)  # cmp/ge r2,r1
        a.mov_imm(0, 0)
        a.branch("bf", no)
    if not row.own_shot:
        a.get("b", SHOTS, 14, 1)
        a.tst(1, 1)
        a.mov_imm(0, 0)
        a.branch("bf", no)
    a.call(0x06080680 if row.super else 0x06080168)
    a.op(0x600C)  # extu.b r0,r0
    a.tst(0, 0)
    a.branch("bt", no)
    a.mov_imm(1, 1)
    a.put("b", 1, 4, 14)
    a.put("b", 1, 0x151, 14)
    a.mov_imm(0, 1)
    a.put("b", 1, 5, 14)
    a.put("b", 1, STEP, 14)
    a.mov_imm(8 if row.super else 7, 1)
    a.put("b", 1, STATE, 14)
    a.mov_imm(row.special, 1)
    a.put("b", 1, SPECIAL, 14)
    a.get("b", 0x150, 14, 1)
    a.put("b", 1, FACING, 14)
    a.mov(14, 4)
    a.call(
        {
            (False, False): 0x06080FE8,
            (True, False): 0x0608102A,
            (False, True): 0x06080CC0,
            (True, True): 0x06080D22,
        }[row.kick, row.super]
    )
    a.mov_imm(1, 0)
    a.label(no)


def normals(a: Any, stock: int, fire: int, quick: int, run: int) -> None:
    """The stock routine of a normal, then the trail of a step marked from ``TRAIL``.
    ``quick`` is the special that forward with HP becomes, or 0."""
    a.push(14, 13)
    a.push_pr()
    a.mov(4, 14)
    a.mov_imm(0, 13)
    if quick:
        for field in (STEP, 0x120, 0x121, SHOTS):
            a.get("b", field, 14, 1)
            a.tst(1, 1)
            a.branch("bf", "stock")
        a.get("b", STRENGTH, 14, 0)
        a.op(0x8804)  # cmp/eq #4,r0
        a.branch("bf", "stock")
        a.get("w", 0x128, 14, 13)
        a.const(0x4000, 1)
        a.op(0x2D19)  # and r1,r13
        a.label("stock")
    a.call(stock)
    if quick:
        a.tst(13, 13)
        a.branch("bt", "trail")
        a.get("b", 5, 14, 1)  # 2 if it became a throw
        a.tst(1, 1)
        a.branch("bf", "trail")
        a.mov_imm(0, 1)
        a.put("b", 1, STEP, 14)
        a.mov_imm(7, 1)
        a.put("b", 1, 6, 14)
        a.mov_imm(quick, 1)
        a.put("b", 1, SPECIAL, 14)
        jump(a, run)
        a.label("trail")
    fire_mark(a, fire, TRAIL, TRAIL + 0x10)
    a.pop_pr()
    a.pull(13, 14)
    a.rts()
    a.nop()


def finish(kit: Kit, guns: Armoury) -> None:
    """Put the tables and the code of the moves in the file."""
    o, at = kit.o, kit.o.address
    hits = o.data[HITS : HITS + 32 * STOCK_HITS] + b"".join(kit.hits)
    kit.point(0x4890, at(HITS), at(o.append(bytes(hits))))
    fire = guns.fire()
    numbers = range(max(kit.specials, default=-1) + 1)
    rows = b"".join(
        struct.pack(">4hBBBxxxxx", *s.animations, s.landing, s.meter, s.super, s.sound)
        for s in (kit.specials.get(n, Special((0, 0, 0))) for n in numbers)
    )
    table = at(o.append(rows))
    motions = at(o.append(b"".join(kit.motions)))
    run = kit.code(lambda a: runner(a, at, table, motions, fire))
    # 7 to 10 are the throw, the Alpha Counters and the taunt.
    for literal, old in zip(SPECIALS, (0x9038, 0x900C), strict=True):
        stock = [o.long(old + 4 * n) for n in range(11)]
        go = kit.table([run if n in kit.specials else stock[n] for n in numbers])
        kit.point(literal, at(old), go)
    may = [o.long(0x8FEC + 4 * n) for n in range(8)]
    kit.point(MAY_CANCEL, at(0x8FEC), kit.table([*may, *may[:2] * 4]))
    if kit.commands:
        code = kit.code(lambda a: commands(a, at, kit.commands))
        kit.point(TABLE + 0x40, at(0x0824), code)
    for entry, old, quick in ((0x04, 0x0242, kit.quick), (0x88, 0x2870, 0)):
        code = kit.code(
            lambda a, old=old, quick=quick: normals(a, at(old), fire, quick, run)
        )
        kit.point(TABLE + entry, at(old), code)
