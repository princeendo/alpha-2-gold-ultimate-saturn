"""Linn's pictures and names outside the fight (LIN-009, EXP-0135).

She is a marked Chun-Li, so every screen looks Chun-Li's pictures up. ``LINS.Z`` goes
to the cartridge as the select screen or the Versus list loads, stays there, and swaps
them as they are drawn. Its first part is code:

    0       ``install``: send three of the game's routines here
    4       checksum
    8       ``hud``: her face and name over Chun-Li's as a fight is set up
    12      ``chosen``: her name on the select screen

The game draws the pictures of these screens by type through a list of routines. Type 4
(select, VS) finds a picture through the base of its records, a table of cells and the
cells themselves, each at a pointer; type 3 (the winner) through one base, with raw
cells in VDP1's memory. ``pictures`` and ``winner`` point these at hers for one call.
The score ranking is one more such screen: its first place is of type 4 and the faces
of the others of type 3. Its rows say who is Linn, as she may be in one and Chun-Li in
another (EXP-0146).
"""

from __future__ import annotations

import struct
from collections import Counter
from importlib import import_module
from pathlib import Path
from typing import Any

linn = import_module("research.experiments.EXP-0129.linn")
install = import_module("research.experiments.EXP-0129.install")
sounds = import_module("research.experiments.EXP-0133.sounds")
story = import_module("research.experiments.EXP-0135.story")
choose = import_module("research.experiments.EXP-0134.choose")
marks = import_module("research.experiments.EXP-0169.marks")
versus_row = import_module("research.experiments.EXP-0150.versus_row")
Code = import_module("research.experiments.EXP-0130.kit").Code
codec, encode_layout = linn.codec, linn.m.hooks.encode_layout

NAME, TEMPLATE = "LINS.Z", "ST01.Z;1"
SCREENS, UNCACHED, LIMIT = 0x02700000, 0x20000000, 0x100000
HEAD = 0x800
HUD = linn.ROOT / "assets/linn_ending/hud/A.txt"
ROSTER = linn.ROOT / "assets/linn_ending/roster/D.txt"
P1, P2, FIGHTER, MARK, COSTUME = 0x0604F584, 0x0604F984, 0xA2, 0x11F, 0xCC
CHUN_LI, LINN = 4, 2
WINNER = 0x0604F3FC  # the slot that won
# 1, 1 on the select screen; 2 in Dramatic Battle; 1 with only P1 left to choose
MAIN, FLAG, PLAYING = 0x0604F364, 0x0604F3B8, 0x0604F38B
SURVIVAL = 0x0604F3B7  # 2 in Dramatic Survival, whose FLAG is not 2

# The list of drawing routines by type, and the two that are wrapped
DRAW = 0x0604655C
PICTURES, WINNER_PICTURE = 0x06011464, 0x060113F2
RECORDS, TABLE, CELLS = 0x0605E068, 0x0605E070, 0x0605E06C  # type 4's pointers
WINNER_RECORDS = 0x0605E058
WINNER_CELLS, WINNER_ROOM = 0x05C58000, 0x3000
PORTRAIT_KIND = 0x17
# The game's copy of colour memory, the copy fades make of it, and "send it"
SHADOW, SHADOW_GAP, UPLOAD = 0x06053C0C, 0x1000, 0x06053C07
PORTRAIT_BANK, FIGURE_BANK = 0x62, 0x60
# Chun-Li's records on these screens, and what is drawn for her: (record, picture, kind)
PLAIN, PORTRAIT, FIGURE = 0, 1, 2
SELECT_BASE, VS_BASE = 0x0607AB00, 0x05C5A104
# (x, y) of the portrait's canvas from the middle of the object
SELECT_AT = VS_AT = WINNER_AT = (-96, -80)
STANCE = {0x1300: "16F0F4", 0x130C: "16F0F4/b1", 0x132C: "16F0F4/b2"}
PICKED = {0x1340: "16FFEA", 0x1354: "16FFF8", 0x1360: "170014"}

# The score ranking (OPENING.Z): rows of 16 bytes, with choose.HERS in the costume. An
# object there has its fighter at 3, the first place's costume at 96 and a face's place
# on the screen at 102: ORDER has that place's row. Three more tables follow in memory
# and share the faces (EXP-0169). The rows of colours are 60 and on.
RANKED = 3  # what is drawn: a figure, but not on the select screen
RANKING, RANK_COSTUME = 0x06046314, 9
ORDER = 0x0609E879
SHOWN = 0x06063CC4  # the table of the title's loop, 0 to 3
MODE, DEMO = 0x0604F384, 1  # the game's settings, and a byte of them
SCREEN, SECOND = 0x0604F366, 8  # after a game: 7 the score, and then 8
FIRST_PLACE, FACE = 0x90, 0x92
RANK_POSE = 0x170014
FACE_LAYOUT = 0x06079E88  # the game's, four cells for 32 by 32
FACE_CELLS, FACE_BASE = 0x05C5B800, 0x05C08000
FACE_LEFT = 4  # her face over the life bar is 48 wide
HUD_SHIFT = 8  # shift left after mirroring so the timer never hides her face

# Names as text: a record is column, row, two words and the string.
PRINT = 0x0601DD6A
PRINTERS = 0x060143B4, 0x0601475C, 0x060157B8  # literals
NAME_TABLES = (0x06046D70, 0x060477FC), (0x06046DE8, 0x06047878)  # by side
# The select screen's names are three characters each, listed by side and fighter. Hers
# go where all its screens leave VDP2's memory clear.
SELECT_NAMES = 0x06082B54 + 12 * CHUN_LI, 0x06082CCC + 12 * CHUN_LI
STOCK_NAMES = 0x7B0A34, 0x7B0B0C  # the first, and 4 more for each of the next
CHARACTERS, VDP2 = 0x17800, 0x25E00000
# The VS screen's pack, and in it the letters
VS_PACK, VS_CHUNKS = "STDEMO.PAK", 0x06045DB0
NAMES = 0x0604C844, 0x0604C7A4  # by fighter: which pictures; two longs each
HUD_FACE, HUD_CHIN = (0x42F68, 0x43468), (0x43280, 0x43780)
HUD_NAME = 0x42B00, 0x42C80
THIRD_NAME = 0x42D40  # EXP-0093 dramatic.NAME_VRAM
VDP1 = 0x25C00000

# 0.BIN: the far end of task 3's stack (0600A808 to 0600B008), which no saved state
# used below 0600AF4C. 0600B768 to 0600B807 is EXP-0086's palette buffer (LIN-019).
STUB, STUB_END = 0x0600A810, 0x0600A8B0
LOADER = 0x060169FE
VERSUS_LOAD, VERSUS_LOADS = 0x06014DE4, 0x0600DF6C  # literal, routine
SELECT_LOAD, SELECT_LOADS = (0x06066230, 0x06066754), 0x0600E304
BASES = {"0.BIN": 0x06008000, "SELECT.Z": 0x06066000}

# Data that is copied by longs
READ_BY_LONGS = (
    *("list", "portrait rows", "figure rows", "face", "hud name 0", "hud name 1"),
    *("characters 0", "characters 1", "face row", "face cells", "winner cells"),
    *("waiting rows", "talk's cells", "talk's colours", "stock rows", "her rows"),
)

Pixels = list[list[int]]


def u32(data: bytes, at: int) -> int:
    return int.from_bytes(data[at : at + 4], "big")


def tile(pixels: Pixels, x: int, y: int) -> bytes:
    out = bytearray()
    for line in pixels[y : y + 16]:
        row = line[x : x + 16]
        out += bytes(a << 4 | b for a, b in zip(row[::2], row[1::2], strict=True))
    return bytes(out)


# --- pictures


def roster() -> tuple[bytes, list[tuple[int, int, int, bytes]]]:
    """(three rows of colours, cells as x, y, row of colours and tile). The canvas is
    12 cells by 10, as the game's own are."""
    lines = ROSTER.read_text().split("\n")
    rows = b"".join(
        struct.pack(">16H", 0, *(int(w, 16) for w in line.split()))
        for line in lines[:3]
    )
    tiles = [
        (int(bank), bytes.fromhex(pixels))
        for bank, pixels in (line.split() for line in lines[3:123])
    ]
    cells = []
    for y in range(10):
        row = tiles[12 * y : 12 * y + 12]
        used = [x for x in range(12) if any(row[x][1])] or [0, -1]
        for x in range(used[0], used[-1] + 1):  # a layout has no gaps in a row
            cells.append((16 * x, 16 * y, *row[x]))
    return rows, cells


def costumes(rows: bytes) -> bytes:
    """The portrait's colours for each costume: her armour and top, steel blue,
    take the armour's colours of the costume in a fight, and the orange collar the
    cloth's."""
    out = b""
    for costume in linn.COSTUMES:
        words = list(struct.unpack(">48H", rows))
        if costume:
            ramp = [bytes.fromhex(c) for c in costume.split()]
            for i, word in enumerate(words):
                r, g, b = ((word >> s & 31) * 255 // 31 for s in (0, 5, 10))
                if i % 16 and (b > r or b > g + 24):
                    # From the outline, which stays dark, to the top's lightest
                    words[i] = shade(ramp[4:], ((r + g + b) / 3 - 40) / 110)
                elif i % 16 and r > 200 and b < 40:
                    words[i] = shade(ramp[:4], (r + g + b) / 3 / 130)
        out += struct.pack(">48H", *words)
    return out


def shade(ramp: list[bytes], light: float) -> int:
    """A colour of ``ramp``, lightest first and then black, by lightness."""
    ramp = [*ramp, bytes(3)]
    at = (1 - min(1.0, max(0.0, light))) * (len(ramp) - 1)
    i = min(int(at), len(ramp) - 2)
    mixed = bytes(
        round(a + (b - a) * (at - i)) for a, b in zip(ramp[i], ramp[i + 1], strict=True)
    )
    return int(linn.rgb555(mixed))


def vs_name(program: bytes, pack: bytes) -> list[bytes]:
    """The tiles of LINN, 64 by 16, in the letters of the VS screen's CHUN-LI."""
    chunks = vs_chunks(program, pack)
    records, cells = chunks[0x05C44000], chunks[0x05C5B000]
    table = records[0x05C58BA0 - 0x05C44000 :]
    at = VS_BASE + 0x8CC - 0x05C44000
    count, kind, _, first = struct.unpack_from(">HHIH", records, at)
    if (count, kind) != (6, 0xC04):
        raise ValueError("unexpected record of Chun-Li's name")
    rows: Pixels = [[] for _ in range(16)]
    for n in range(first, first + count):
        data = codec.decode_cell(cells, int.from_bytes(table[3 * n : 3 * n + 3], "big"))
        for y in range(16):
            rows[y] += unpack(data[8 * y : 8 * y + 8])
    ell, i, n = slice(73, 88), slice(89, 95), slice(46, 62)
    out = []
    for row in rows:
        line = row[ell] + [0] + row[i] + 2 * row[n]
        out.append([0] * 5 + line + [0] * (59 - len(line)))
    return [tile(out, x, 0) for x in (0, 16, 32, 48)]


def unpack(data: bytes) -> list[int]:
    return [v for b in data for v in (b >> 4, b & 15)]


def vs_chunks(program: bytes, pack: bytes) -> dict[int, bytes]:
    out, at, entry = {}, 0, VS_CHUNKS - BASES["0.BIN"]
    while at < len(pack):
        size, target = u32(program, entry), u32(program, entry + 4) & 0x7FFFFFFF
        out[target] = pack[at : at + size]
        at, entry = at + -(-size // 2048) * 2048, entry + 8
    return out


def hud_names(program: bytes, pack: bytes) -> list[bytes]:
    """LINN over the life bar for each side, 48 by 8. A letter's colours change with
    its place, so its shape is taken from CHUN-LI and its colours from every name."""
    letters = vs_chunks(program, pack)[0x06002000]
    base = BASES["0.BIN"]
    names: list[list[Pixels]] = [[], []]
    for fighter in range(18):
        which = u32(program, NAMES[0] + 4 * fighter - base) & 0xFFFF
        at = u32(program, NAMES[1] + 8 * which + 4 - base) - base
        for side in range(2):
            wide, high, *tiles = struct.unpack_from(">5H", program, at + 10 * side)
            if (wide, high) != (3, 1):
                raise ValueError("unexpected picture of a name")
            names[side].append(
                [
                    [v for t in tiles for v in unpack(letters[128 * t + 8 * y :][:8])]
                    for y in range(8)
                ]
            )
    out = []
    for side in range(2):
        seen: list[list[Counter[int]]] = [
            [Counter() for _ in range(48)] for _ in range(8)
        ]
        for name in names[side]:
            for y, row in enumerate(name):
                for x, v in enumerate(row):
                    if v > 1:
                        seen[y][x][v] += 1
        chun = names[side][CHUN_LI]
        lit = [x for x in range(48) if any(row[x] for row in chun)]
        word = letter_shapes(chun, lit[0])
        width = len(word[0])
        start = lit[-1] + 1 - width if side == 0 else lit[0]
        rows: Pixels = [[0] * 48 for _ in range(8)]
        for y, row in enumerate(word):
            for x, v in enumerate(row, start):
                if v:
                    rows[y][x] = 1 if v == 1 else colour(seen, y, x)
        out.append(
            bytes(
                a << 4 | b for r in rows for a, b in zip(r[::2], r[1::2], strict=True)
            )
        )
    return out


def letter_shapes(name: Pixels, first: int) -> Pixels:
    """LI, N and N cut from CHUN-LI, as close together as Colin chose (ART-044)."""
    rows = [row[first:] for row in name]
    return [row[34:44] + 2 * row[22:30] for row in rows]


def colour(seen: list[list[Counter[int]]], y: int, x: int) -> int:
    for reach in range(48):
        for at in (x - reach, x + reach):
            if 0 <= at < 48 and seen[y][at]:
                return seen[y][at].most_common(1)[0][0]
    raise ValueError("no colour for a letter")


class Pictures:
    """Type 4's cells, table and records for her."""

    def __init__(self, art: Any) -> None:
        self.art = art
        self.records = bytearray()
        self.links: list[int] = []
        self.layouts: list[tuple[bytes, int]] = []  # and where each is
        self.list: list[tuple[int, int, int]] = []
        self.first_place = 0  # her record, on the ranking

    def add(self, stock: int, kind: int, head: bytes, layout: bytes) -> None:
        """``head`` is a record with no layout yet"""
        place = len(self.records)
        self.layouts.append((layout, place))
        self.records += layout.ljust(-(-len(layout) // 4) * 4, b"\0")
        self.list.append((stock, len(self.records), kind))
        self.links.append(len(self.records) + 4)
        record = bytearray(head)
        record[4:8] = place.to_bytes(4, "big")
        self.records += record.ljust(-(-len(record) // 4) * 4, b"\0")

    def cells(self, tiles: list[bytes]) -> int:
        first = len(self.art.offsets)
        for data in tiles:
            self.art.offsets.append(len(self.art.data))
            self.art.data += codec.encode_cell(data)
        return first


def runs(first: int, banks: list[int]) -> bytes:
    """Type 6: a run of cells of one row of colours after another"""
    out: list[list[int]] = []
    for n, bank in enumerate(banks, first):
        if out and out[-1][1] == bank:
            out[-1][2] += 1
        else:
            out.append([n, bank, 0])
    head = struct.pack(">HHI", len(banks), 6, 0)
    return head + b"".join(struct.pack(">3H", *run) for run in out)


def pictures(files: dict[str, bytes], program: bytes, art: Any) -> Pictures:
    out = Pictures(art)
    _, cells = roster()
    first = out.cells([data for *_, data in cells])
    banks = [2 + bank for _, _, bank, _ in cells]
    for stock, (dx, dy) in (
        (SELECT_BASE + 0x1EC, SELECT_AT),
        (VS_BASE + 0x1EC, VS_AT),
    ):
        layout = encode_layout([(x + dx, y + dy) for x, y, *_ in cells])
        out.add(stock, PORTRAIT, runs(first, banks), layout)
    for offset, name in (STANCE | PICKED).items():
        frame, _, ops = name.partition("/")
        first, count, _, layout = art.picture(int(frame, 16), ops)
        head = struct.pack(">HHIHH", count, 4, 0, first, count - 1)
        out.add(SELECT_BASE + offset, FIGURE, head, layout)
    first, count, _, layout = art.picture(RANK_POSE, "")
    out.add(0, RANKED, struct.pack(">HHIHH", count, 4, 0, first, count - 1), layout)
    _, out.first_place, _ = out.list.pop()
    letters = vs_name(program, files[VS_PACK])
    first = out.cells(letters)
    layout = encode_layout([(x, -8) for x in (-32, -16, 0, 16)])
    head = struct.pack(">HHIHH", 4, 0xC04, 0, first, 3)
    out.add(VS_BASE + 0x8CC, PLAIN, head, layout)
    return out


def face(rom: bytes) -> bytes:
    """Face A in the first seven colours of a fighter, which it shares a row with.

    A.txt faces left; stock HUD textures face right (VDP1 H-flips P2). Mirror and
    shift left by HUD_SHIFT so her face sits clear of the timer digits.
    """

    def distance(word: int, colour: bytes) -> int:
        ours = (word >> 5 * i & 31 for i in range(3))
        return sum((a * 255 // 31 - b) ** 2 for a, b in zip(ours, colour, strict=True))

    colours, *lines = HUD.read_text().splitlines()
    row = struct.unpack_from(">16H", linn.colours(rom))
    to = "0" + "".join(
        str(min(range(1, 8), key=lambda i: distance(row[i], bytes.fromhex(colour))))
        for colour in colours.split()
    )
    shifted = [line[::-1][HUD_SHIFT:] + "0" * HUD_SHIFT for line in lines]
    return bytes.fromhex("".join(to[int(v, 16)] for line in shifted for v in line))


def rank_face() -> tuple[bytes, bytes]:
    """(a row of colours, four cells): face A, mirrored right and cut to shape."""
    colours, *lines = HUD.read_text().splitlines()
    words = [linn.rgb555(bytes.fromhex(c)) for c in colours.split()]
    pixels = [
        [int(v, 16) for v in line[::-1][len(line) - FACE_LEFT - 32 :][:32]]
        for line in lines[:32]
    ]
    for y, line in enumerate(pixels):
        cut = max(0, 7 - y, y - 24)  # the lower right corner, and the upper left
        if y < 7:
            line[:cut] = [0] * cut
        elif cut:
            line[32 - cut :] = [0] * cut
    row = struct.pack(">16H", 0x8000, *words, *[0x8000] * (15 - len(words)))
    return row, b"".join(tile(pixels, x, y) for y in (0, 16) for x in (0, 16))


# --- code


def hers(a: Any, slot: int, other: str) -> None:
    """Go to ``other`` unless register ``slot`` has her. Uses r0."""
    for field, value in ((FIGHTER, CHUN_LI), (MARK, LINN)):
        a.get("b", field, slot, 0)
        a.op(0x8800 | value)
        a.branch("bf", other)


def draw_pictures(a: Any, partner: int) -> None:
    """r4 an object of type 4. ``partner`` is where Dramatic Battle has its partner's
    mark: it takes it from P2's slot at the pick, with the partner still shown."""
    a.label("pictures")
    a.op(0x8442)  # mov.b @(2,r4),r0
    a.op(0x8800 | FIRST_PLACE)
    a.branch("bf", "not first")
    a.mov_imm(96, 0)
    a.op(0x004C)  # mov.b @(r0,r4),r0
    a.op(0xC800 | choose.HERS)  # tst #n,r0
    a.branch("bt", "not hers")
    a.op(0x5046)  # mov.l @(24,r4),r0
    a.op(0x8502)  # mov.w @(4,r0),r0
    a.mov(0, 7)
    a.const("first place", 5)
    a.mov_imm(RANKED, 6)
    a.mov(4, 3)
    a.branch("bra", "swap")
    a.add_imm(96 - COSTUME, 3)  # as if a slot, for the costume
    a.label("not first")
    a.op(0x5046)  # mov.l @(24,r4),r0: its animation's record
    a.op(0x8502)  # mov.w @(4,r0),r0
    a.mov(0, 7)
    a.const(RECORDS, 1)
    a.mov_l_load(1, 1)
    a.add(1, 0)  # the picture
    a.const("list", 2)
    a.label("look")
    a.mov_l_load(2, 1, post=True)
    a.tst(1, 1)
    a.branch("bt", "not hers")
    a.cmp_eq(1, 0)
    a.branch("bt/s", "found")
    a.mov_l_load(2, 5, post=True)  # her record
    a.branch("bra", "look")
    a.add_imm(4, 2)
    a.label("not hers")
    a.const(PICTURES, 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    a.label("found")
    a.mov_l_load(2, 6)  # what kind
    # Whose it is: the VS screen's pictures do not say, but P1's are on the left.
    a.get("l", 0x40, 4, 3)
    a.const(P1, 1)
    a.cmp_eq(1, 3)
    a.branch("bt", "owner")
    a.const(P2, 1)
    a.cmp_eq(1, 3)
    a.branch("bt", "owner")
    a.mov(1, 3)
    a.op(0x8548)  # mov.w @(16,r4),r0: across
    a.mov(0, 1)
    a.const(176, 0)
    a.op(0x3103)  # cmp/ge r0,r1
    a.branch("bt", "owner")
    a.const(P1, 3)
    a.label("owner")
    if partner:
        a.const(P2, 1)
        a.cmp_eq(1, 3)
        a.branch("bf", "her mark")
        a.const(MAIN, 1)
        a.mov_l_load(1, 0)
        a.const(0x00010001, 1)
        a.cmp_eq(1, 0)
        a.branch("bf", "her mark")
        for at, value in ((FLAG, 2), (SURVIVAL, 2)):
            a.const(at, 1)
            a.mov_b_load(1, 0)
            a.op(0x8800 | value)
            a.branch("bt", "partner mode")
        a.branch("bra", "her mark")
        a.nop()
        a.label("partner mode")
        # 1 from the partner's pick, 0 from the closing wipe, when the slot has the
        # first opponent's ID already. The record found has the picture (LIN-020).
        a.const(PLAYING, 1)
        a.mov_b_load(1, 0)
        a.op(0xC802)  # tst #2,r0
        a.branch("bf", "her mark")
        a.const(partner, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | LINN)
        a.branch("bt", "swap")
        a.label("her mark")
    hers(a, 3, "not hers")
    a.label("swap")
    a.push(8, 9, 10, 11, 12, 13)
    a.push_pr()
    for n, at in ((8, RECORDS), (9, TABLE), (10, CELLS)):
        a.const(at, 1)
        a.mov_l_load(1, n)
    a.mov(4, 11)
    a.mov(3, 12)
    a.mov(6, 13)
    a.op(0x3578)  # sub r7,r5
    a.const(RECORDS, 1)
    a.mov_l_store(5, 1)
    for value, at in (("table", TABLE), ("cells", CELLS)):
        a.const(value, 0)
        a.const(at, 1)
        a.mov_l_store(0, 1)
    a.const(PICTURES, 1)
    a.jsr(1)
    a.nop()
    for n, at in ((8, RECORDS), (9, TABLE), (10, CELLS)):
        a.const(at, 1)
        a.mov_l_store(n, 1)
    a.tst(13, 13)
    a.branch("bt", "coloured")
    a.mov(13, 0)
    a.op(0x8800 | PORTRAIT)
    a.branch("bf", "figure")
    a.call("portrait colours")
    a.branch("bra", "coloured")
    a.nop()
    a.label("figure")
    a.get("b", 13, 11, 5)  # the side
    a.const(FIGURE_BANK, 0)
    a.add(0, 5)
    a.const("figure rows", 4)
    a.mov_imm(8, 6)
    a.mov_imm(1, 7)
    a.call("colours")
    a.mov(13, 0)
    a.op(0x8800 | RANKED)
    a.branch("bt", "coloured")
    a.call("chosen")
    a.label("coloured")
    a.pop_pr()
    a.pull(13, 12, 11, 10, 9, 8)
    a.rts()
    a.nop()

    a.label("portrait colours")  # r11 the object, r12 the slot
    a.get("b", 13, 11, 5)  # rows of colours to go up, from the stock record's
    a.const(PORTRAIT_BANK, 0)
    a.add(0, 5)
    a.const("portrait rows", 4)
    a.mov_imm(24, 6)
    a.mov_imm(3, 7)
    # and on: r4 rows for each costume, r5 the first row, r6 longs, r7 rows a costume
    a.label("colours")
    a.get("b", COSTUME, 12, 0)
    a.op(0xC90F)  # and #15,r0
    a.op(0x0707)  # mul.l r0,r7
    a.op(0x001A)  # sts macl,r0
    for op in (0x4008, 0x4008, 0x4000):  # shll2, shll2, shll: 32 bytes a row
        a.op(op)
    a.add(0, 4)
    a.label("a row of colours")
    for op in (0x4508, 0x4508, 0x4500):
        a.op(op)
    a.const(SHADOW, 0)
    a.add(0, 5)
    a.const(SHADOW_GAP, 7)
    a.add(5, 7)
    a.label("colour")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_load(5, 1)
    a.cmp_eq(1, 0)
    a.branch("bt", "same colour")
    a.mov_l_store(0, 5)
    a.mov_l_store(0, 7)
    a.const(UPLOAD, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    a.label("same colour")
    a.add_imm(4, 5)
    a.dt(6)
    a.branch("bf/s", "colour")
    a.add_imm(4, 7)
    a.rts()
    a.nop()
    a.flush()


def face_costume(a: Any) -> None:
    """r0 the costume in the row of a small face r4, and r5 its place on the screen"""
    a.const(MODE, 3)
    a.op(0x8430 | DEMO)  # mov.b @(DEMO,r3),r0
    a.tst(0, 0)
    a.branch("bt", "after a game")
    a.const(SHOWN, 1)
    a.mov_l_load(1, 1)
    a.branch("bra", "table known")
    a.nop()
    a.label("after a game")
    a.mov_imm(SURVIVAL - MODE, 0)
    a.op(0x003C)  # mov.b @(r0,r3),r0
    a.tst(0, 0)
    a.mov_imm(0, 1)
    a.branch("bt", "not survival")
    a.mov_imm(2, 1)
    a.label("not survival")
    a.const(SCREEN, 2)
    a.op(0x6021)  # mov.w @r2,r0
    a.op(0x8800 | SECOND)
    a.branch("bf", "table known")
    a.add_imm(1, 1)
    a.label("table known")
    a.mov(1, 2)  # 80 bytes each
    a.op(0x4208)  # shll2 r2
    a.add(2, 1)
    a.op(0x4108)  # shll2 r1 twice
    a.op(0x4108)
    a.const(RANKING + RANK_COSTUME, 2)
    a.add(2, 1)
    a.mov_imm(102, 0)
    a.op(0x054C)  # mov.b @(r0,r4),r5
    a.mov(5, 0)
    a.const(ORDER, 2)
    a.op(0x002C)  # mov.b @(r0,r2),r0
    a.op(0x4008)  # shll2 r0 twice
    a.op(0x4008)
    a.op(0x001C)  # mov.b @(r0,r1),r0


def draw_winner(a: Any) -> None:
    """r4 an object of type 3."""
    a.label("winner")
    a.op(0x8442)  # mov.b @(2,r4),r0: its kind
    a.op(0x8800 | FACE)
    a.branch("bt", "face in a row")
    a.op(0x8800 | PORTRAIT_KIND)
    a.branch("bf", "not the winner")
    a.const(WINNER, 3)
    a.mov_l_load(3, 3)
    hers(a, 3, "not the winner")
    a.push(8, 11, 12)
    a.push_pr()
    a.mov(4, 11)
    a.mov(3, 12)
    # Her cells, once: the clear cell says if they are there.
    a.const(WINNER_CELLS | UNCACHED, 5)
    a.const("winner cells", 4)
    a.const(WINNER_ROOM // 4, 6)
    a.mov_l_load(4, 0)
    a.mov_l_load(5, 1)
    a.cmp_eq(1, 0)
    a.branch("bt", "winner's there")
    a.label("winner cell")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "winner cell")
    a.add_imm(4, 5)
    a.label("winner's there")
    a.const(WINNER_RECORDS, 1)
    a.mov_l_load(1, 8)
    a.mov(11, 4)
    a.op(0x5046)  # mov.l @(24,r4),r0
    a.op(0x8502)  # mov.w @(4,r0),r0
    a.const("winner record", 2)
    a.op(0x3208)  # sub r0,r2
    a.mov_l_store(2, 1)
    a.const(WINNER_PICTURE, 1)
    a.jsr(1)
    a.nop()
    a.const(WINNER_RECORDS, 1)
    a.mov_l_store(8, 1)
    a.call("portrait colours")
    a.pop_pr()
    a.pull(12, 11, 8)
    a.rts()
    a.nop()
    a.label("not the winner")
    a.const(WINNER_PICTURE, 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    a.flush()
    a.label("face in a row")
    a.op(0x8443)  # mov.b @(3,r4),r0
    a.op(0x8800 | CHUN_LI)
    a.branch("bf", "not the winner")
    face_costume(a)
    a.op(0xC800 | choose.HERS)  # tst #n,r0
    a.branch("bt", "not the winner")
    a.push(8, 11)
    a.push_pr()
    a.mov(4, 11)
    a.const("face cells", 1)
    a.const(FACE_CELLS, 2)
    a.const(4 * 128 // 4, 3)
    a.label("face cell")
    a.mov_l_load(1, 0, post=True)
    a.mov_l_store(0, 2)
    a.dt(3)
    a.branch("bf/s", "face cell")
    a.add_imm(4, 2)
    a.const(FIGURE_BANK, 0)
    a.add(0, 5)
    a.const("face row", 4)
    a.mov_imm(8, 6)
    a.call("a row of colours")
    a.const(WINNER_RECORDS, 1)
    a.mov_l_load(1, 8)
    a.mov(11, 4)
    a.op(0x5046)  # mov.l @(24,r4),r0
    a.op(0x8502)  # mov.w @(4,r0),r0
    a.const("face record", 2)
    a.op(0x3208)  # sub r0,r2
    a.mov_l_store(2, 1)
    a.const(WINNER_PICTURE, 1)
    a.jsr(1)
    a.nop()
    a.const(WINNER_RECORDS, 1)
    a.mov_l_store(8, 1)
    a.pop_pr()
    a.pull(11, 8)
    a.rts()
    a.nop()
    a.flush()


def print_name(a: Any) -> None:
    """r4 a text record. If it is Chun-Li's name for a side with her, print hers."""
    a.label("print")
    for side, tables in enumerate(NAME_TABLES):
        for table in tables:
            a.const(table + 4 * CHUN_LI, 1)
            a.mov_l_load(1, 1)
            a.cmp_eq(1, 4)
            a.branch("bt", f"name {side}")
    a.label("print it")
    a.const(PRINT, 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    for side, slot in enumerate((P1, P2)):
        a.label(f"name {side}")
        a.const(slot, 3)
        hers(a, 3, "print it")
        a.branch("bra", "her name")
        a.nop()
    a.label("her name")
    a.const("text", 5)
    for _ in range(2):
        a.mov_l_load(4, 0, post=True)
        a.mov_l_store(0, 5)
        a.add_imm(4, 5)
    a.const("text", 4)
    a.branch("bra", "print it")
    a.nop()
    a.flush()
    a.label("text")
    a.long(0)
    a.long(0)
    a.long("letters")
    a.label("letters")
    a.data(b"\0 LINN@\0")


def draw_hud(a: Any) -> None:
    a.label("hud")
    for side in range(2):
        install.if_linn(a, side, f"hud {side}")
        words = install.words
        face_at, chin, name = (VDP1 + t[side] for t in (HUD_FACE, HUD_CHIN, HUD_NAME))
        words(a, f"face {side}", "face", face_at, 48 * 33 // 4)
        a.const(chin, 2)
        a.mov_imm(0, 0)
        a.mov_imm(16, 3)
        a.label(f"chin {side}")
        a.mov_l_store(0, 2)
        a.dt(3)
        a.branch("bf/s", f"chin {side}")
        a.add_imm(4, 2)
        words(a, f"name of {side}", f"hud name {side}", name, 48 * 8 // 4)
        a.flush_over(f"hud {side}")
    a.rts()
    a.nop()
    a.flush()


def name_third(a: Any) -> None:
    """Dramatic Battle's partner is she"""
    a.label("third's name")
    install.words(a, "name of third", "hud name 0", VDP1 + THIRD_NAME, 48 * 8 // 4)
    a.rts()
    a.nop()
    a.flush()


def chosen(a: Any) -> None:
    a.label("chosen")
    for side, slot in enumerate((P1, P2)):
        first = CHARACTERS + 0x200 * side
        a.const(slot + MARK, 1)
        a.mov_b_load(1, 0)
        a.const(STOCK_NAMES[side], 4)
        a.op(0x8800 | LINN)
        a.branch("bf", f"entry {side}")
        a.const(STOCK_NAMES[side] & 0xFFFF0000 | first // 32, 4)
        a.const(VDP2 + first, 2)
        a.const(f"characters {side}", 1)
        a.mov_imm(3 * 128 // 4, 3)
        a.label(f"character {side}")
        a.mov_l_load(1, 0, post=True)
        a.mov_l_store(0, 2)
        a.dt(3)
        a.branch("bf/s", f"character {side}")
        a.add_imm(4, 2)
        a.label(f"entry {side}")
        a.const(SELECT_NAMES[side], 1)
        for _ in range(3):
            a.mov_l_store(4, 1)
            a.add_imm(4, 4)
            a.add_imm(4, 1)
    a.rts()
    a.nop()
    a.flush()


def characters(name: bytes) -> bytes:
    """A name's 48 by 8 as three characters of 16 by 16"""
    out = b""
    for x in range(0, 24, 8):
        for half in (0, 4):
            out += b"".join(name[24 * y + x + half :][:4] for y in range(8))
        out += bytes(64)
    return out


def start(a: Any, story: Any) -> None:
    """Runs from the uncached address, as the loader leaves the cache alone."""
    a.label("install")
    for address, name in (
        (DRAW + 4 * 3, "winner"),
        (DRAW + 4 * 4, "pictures"),
        *((at, "print") for at in PRINTERS),
    ):
        a.const(name, 0)
        a.const(address, 1)
        a.mov_l_store(0, 1)
    story.install(a)
    versus_row.install(a)
    # A continue opens the roster on her and writes her name first. Loading then clears
    # its characters, which come back with her figure. The Versus list may have other
    # things here than SELECT.Z.
    a.const(SELECT_NAMES[0], 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.op(0x8800 | STOCK_NAMES[0] >> 16)
    a.branch("bf", "no roster")
    a.branch("bra", "chosen")
    a.nop()
    a.label("no roster")
    a.rts()
    a.nop()
    a.flush()


def pack(
    files: dict[str, bytes],
    program: bytes,
    rom: bytes,
    gfx: bytes,
    tune: bool,
    partner: int,
    finished: bytes,
    arcade: Path,
    number: int,
) -> tuple[bytes, marks.Taken]:
    """(LINS.Z, what it has of the set). ``program`` is the disc's own 0.BIN, and
    ``number`` what the game knows the pack by."""
    art = linn.Art(rom, gfx)
    shown = pictures(files, program, art)
    rows, cells = roster()
    winner = b"LINN".ljust(128, b"\0") + b"".join(data for *_, data in cells)
    if len(winner) > WINNER_ROOM:
        raise ValueError("the portrait does not fit the winner's screen")
    layout = encode_layout([(x + WINNER_AT[0], y + WINNER_AT[1]) for x, y, *_ in cells])
    record = runs(1, [2 + bank for _, _, bank, _ in cells])
    names = hud_names(program, files[VS_PACK])
    face_row, face_cells = rank_face()
    fighting = linn.colours(rom)[: 32 * len(linn.COSTUMES)]
    tale = story.Story(files, costumes, fighting, tune)
    clip = sounds.clips(arcade)["win"]
    name_call = versus_row.call.bank(files["PL040.SET"], *clip)

    def build() -> tuple[bytes, dict[str, int]]:
        a = Code(SCREENS)
        a.branch("bra", "install")
        a.nop()
        a.long(number)
        a.branch("bra", "hud")
        a.nop()
        a.branch("bra", "chosen")
        a.nop()
        a.branch("bra", "third's name")
        a.nop()
        a.long(1)  # filled (EXP-0168)
        a.labels["first place"] = records + shown.first_place
        start(a, tale)
        draw_pictures(a, partner)
        draw_winner(a)
        print_name(a)
        a.flush()
        draw_hud(a)
        name_third(a)
        chosen(a)
        tale.code(a, hers)
        a.flush()
        versus_row.code(a, finished, name_call)
        a.align4()
        a.label("list")
        for stock, at, kind in shown.list:
            a.long(stock)
            a.long(records + at)
            a.long(kind)
        a.long(0)
        a.label("portrait rows")
        a.data(costumes(rows))
        a.label("figure rows")
        a.data(fighting)
        a.label("face")
        a.data(face(rom))
        for side, name in enumerate(names):
            a.label(f"hud name {side}")
            a.data(name)
            a.label(f"characters {side}")
            a.data(characters(name))
        a.label("face row")
        a.data(face_row)
        a.label("face cells")
        a.data(face_cells)
        a.label("face record")
        first = (FACE_CELLS - FACE_BASE) // 128
        a.data(struct.pack(">HHIHH", 4, 4, FACE_LAYOUT, first, 3))
        a.label("winner record")
        out = bytearray(record)
        out[4:8] = (a.pc + -(-len(record) // 4) * 4).to_bytes(4, "big")
        a.data(bytes(out).ljust(-(-len(out) // 4) * 4, b"\0"))
        a.data(layout.ljust(-(-len(layout) // 4) * 4, b"\0"))
        a.label("table")
        # Of any length, and ``align4`` is for code. The portrait after it is read by
        # longs, and at an odd address that reset the console (EXP-0146).
        table = art.table()
        a.data(table.ljust(-(-len(table) // 4) * 4, b"\0"))
        a.label("winner cells")
        a.data(winner.ljust(WINNER_ROOM, b"\0"))
        assert a.pc <= records, hex(a.pc)
        a.data(bytes(records - a.pc))
        body = bytearray(shown.records)
        for at in shown.links:
            struct.pack_into(">I", body, at, u32(body, at) + records)
        a.data(bytes(body))
        a.label("cells")
        a.data(bytes(art.data).ljust(-(-len(art.data) // 4) * 4, b"\0"))
        tale.data(a)
        odd = [name for name in READ_BY_LONGS if a.labels[name] % 4]
        assert not odd, odd
        data = bytes(a.finish())
        return data, {name: at - SCREENS for name, at in a.labels.items()}

    records = SCREENS + 0x9000
    data, at = build()
    if len(data) > LIMIT:
        raise ValueError("over the screens' part of the cartridge")
    used = [(layout, records - SCREENS + place) for layout, place in shown.layouts]
    call = at["call data"] + versus_row.call.CLIP
    found = [
        *art.marks("lins", at["cells"]),
        *art.place_marks("lins", used),
        marks.Mark(at["figure rows"], len(fighting), "colours", 0),
        marks.Mark(at["waiting rows"], len(tale.waiting), "dimmed", 0),
        marks.Mark(call, len(clip[0]), "clip.win", 0),
    ]
    parts = art.parts("lins") | {"dimmed": tale.waiting}
    return data, marks.Taken(found, parts, [list(key) for key in art.taken])


# --- the game's files


def stub(checksum: int) -> bytes:
    """The two routines that load the select screen and the Versus list come here."""
    a = Code(STUB)
    a.const(VERSUS_LOADS, 0)
    a.branch("bra", "load")
    a.nop()
    assert a.pc == STUB + 6
    a.const(SELECT_LOADS, 0)
    a.label("load")
    a.push(0)
    a.push_pr()
    a.const(install.CARTRIDGE, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | install.FOUR_MIB)
    a.branch("bf", "stock")
    a.const(SCREENS | UNCACHED, 5)
    a.op(0x5051)  # mov.l @(4,r5),r0
    a.const(checksum, 1)
    a.cmp_eq(1, 0)
    a.branch("bt", "loaded")
    a.const("file", 4)
    a.const(SCREENS, 5)
    a.call(LOADER)
    a.label("loaded")
    a.const(SCREENS | UNCACHED, 1)
    a.jsr(1)
    a.nop()
    a.label("stock")
    a.pop_pr()
    a.pull(1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    a.flush()
    a.label("file")
    a.data(NAME.encode() + b"\0")
    return bytes(a.finish())


def patch(files: dict[str, bytes], checksum: int) -> dict[str, bytes]:
    out = {name: bytearray(files[name]) for name in BASES}

    def put(name: str, address: int, old: bytes, new: bytes) -> None:
        at = address - BASES[name]
        if out[name][at : at + len(old)] != old:
            raise ValueError(f"{name} {address:08X} is not as expected")
        out[name][at : at + len(new)] = new

    code = stub(checksum)
    if STUB + len(code) > STUB_END:
        raise ValueError(f"the loader is {len(code)} bytes")
    put("0.BIN", STUB, bytes(len(code)), code)
    put("0.BIN", VERSUS_LOAD, VERSUS_LOADS.to_bytes(4, "big"), STUB.to_bytes(4, "big"))
    for at in SELECT_LOAD:
        put(
            "SELECT.Z",
            at,
            SELECT_LOADS.to_bytes(4, "big"),
            (STUB + 6).to_bytes(4, "big"),
        )
    return {name: bytes(data) for name, data in out.items()}


def build(
    files: dict[str, bytes],
    patched: dict[str, bytes],
    arcade: Path,
    number: int,
    tune: bool = False,
    partner: int = 0,
) -> tuple[dict[str, bytes], marks.Taken]:
    """(the game's files, what LINS.Z has of the set). ``files`` are the disc's own,
    ``patched`` as the other parts leave them,
    ``tune``: the disc has a tune for her ending, ``partner`` as for draw_pictures."""
    program = versus_row.patch(patched["0.BIN"])
    rom, gfx = linn.avsp.load(arcade)
    data, taken = pack(
        files, files["0.BIN"], rom, gfx, tune, partner, program, arcade, number
    )
    return patch({**patched, "0.BIN": program}, number) | {NAME: data}, taken


def build_empty(patched: dict[str, bytes], number: int) -> dict[str, bytes]:
    """The game's files as ``build`` leaves them, for a disc with an empty LINS.Z"""
    program = versus_row.patch(patched["0.BIN"])
    return patch({**patched, "0.BIN": program}, number)
