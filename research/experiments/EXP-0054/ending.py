"""Cammy's Arcade ending (CAM-006): ENDING1E.PAK, ENDING.Z and 0.BIN changes.

Design (draft plan 2026-12-10, route A chosen by Colin; EXP-0052, EXP-0053):

- Route A: the five per-fighter ending tables (D-069) are copied one entry
  longer to the end of ENDING.Z and their six 0.BIN literals repointed.
  ENDING.Z is in RAM before the pack loader runs (EXP-0053 load order).
- Entry 1E reuses Bison's pack name, layout block and sound, and runs a
  copy of Bison's scene routine whose message list and timing lists are
  Cammy's.
- The stock directory has no room for a new file, so ENDING0A.PAK grows: its
  stock bytes stay first (Bison and ID 18 use only those six chunks; their list
  sends the rest to VRAM that only Cammy's cells use), and
  Cammy's transfer list reads them too, then four more chunks that overwrite
  what differs: her cells after chunk 1, the NBG0 plane (the three panels
  where Bison's scenes look through the window: scene 1 rows 800-911, scene
  2 rows 32-143, scene 3 rows 400-511, x 96-287; EXP-0053 plane.py), the
  palette chunk, and a zero sprite chunk, so Bison's sprite objects draw
  only transparent pixels. Palettes use banks that only Bison's pictures
  and sprites used.
- CAM-031 (EXP-0070): ``build(..., classic=panels)`` also puts classic Cammy's
  panels in the pack. The tables the pack loader reads get an entry ``1F``
  with her transfer list, and the loader's literal goes to a stub that asks
  for ``1F`` when the human's classic mark is set. Each list sends the other
  look's three chunks, in pieces no longer than the sprite chunk, to the
  sprites' address, where that chunk is read last.
"""

from __future__ import annotations

import importlib.util
import struct
from importlib import import_module
from pathlib import Path

PROGRAM_BASE = 0x06008000
ENDING_BASE = 0x06066000
CAMMY, BISON = 0x1E, 0x0A
PACK = "ENDING0A.PAK"

# (table, entry size, 0.BIN literals that load it) - EXP-0052.
NAMES, TRANSFERS, LAYOUTS, ROUTINES, SOUNDS = (
    0x060461B4, 0x06045CB0, 0x0604622C, 0x0604EBF4, 0x0604EC6C,
)  # fmt: skip
# Layer priorities (NBG0..NBG3 bytes per fighter), read by the ending init
# at 0x0602F86E through 0x0602F8FC; EXP-0052 missed it (EXP-0054 run 1). The
# read comes while ENDING.Z is still loading (run 2), so a copy appended to
# ENDING.Z is not there yet: the routine copy writes Bison's values instead.
PRIORITIES = 0x0604EAD0
PRIORITY_SHADOW = 0x060539C0 + 0xF8  # PRINA, PRINB
TABLES = (
    (NAMES, 4, (0x0600E534,)),
    (TRANSFERS, 4, (0x0600E540,)),
    (LAYOUTS, 4, (0x0600E54C,)),
    (ROUTINES, 4, (0x0602FA48,)),
    (SOUNDS, 2, (0x0602FA24, 0x0602FD00)),
)
STOCK_ENTRIES = 30

# Bison's scene routine and the data it addresses (EXP-0053).
ROUTINE, ROUTINE_END = 0x060699CC, 0x06069CDC
STEPS, SUBSTEPS = 0x06079FA8, 0x06079FB0
STEP_COUNT, SUBSTEP_COUNT = 2, 7
MESSAGE_LIST, TIMING_LIST = 0x06079F30, 0x06079F9C
BLANK_LINE = 0x06071E5C
LINE = 36
TIMING = 0x0160  # frames per message, to give time to read (CAM-040)
BISON_TIMING = 0x00C0  # his own pace, and hers in releases up to 0.4.0
HOLD = 0x00B4  # the routine holds the last message this much longer (0x06069C54)

# CAM-003 (EXP-0026) sent ID 1E through a stand-in ending and a credits
# setup without the fade-in; a real ending restores both stock targets.
LOADER_LITERAL, LOADER = 0x0602FA1C, 0x0600E430
FADE_IN_LITERAL, FADE_IN = 0x0602FA44, 0x0601ACF2
# The loader's one call (0x0602F95A) has the ID in r4 and the game state
# 0x0604F384 in r14, whose +0x78 is the last winner's slot (in an ending the
# human's); its +0x11F is the classic mark.
CLASSIC = 0x1F  # the entry after Cammy's in the tables the loader reads
CLASSIC_STUB = bytes.fromhex(
    "6043"  # mov r4,r0
    "881E"  # cmp/eq #0x1E,r0
    "8B06"  # bf go
    "E078"  # mov #0x78,r0
    "01EE"  # mov.l @(r0,r14),r1  (human slot)
    "9006"  # mov.w @(mark,PC),r0
    "001C"  # mov.b @(r0,r1),r0
    "8801"  # cmp/eq #1,r0
    "8B00"  # bf go
    "E41F"  # mov #0x1F,r4
    "D001"  # go: mov.l @(loader,PC),r0
    "402B"  # jmp @r0
    "0009"  # nop
    "011F"  # mark
    "0600E430"  # loader
)

# The ending NBG0 plane: VDP2 VRAM 0x18000 = pack chunk 2 offset 0x10000.
CELL_VRAM, PAGE_VRAM, PLANE_VRAM = 0x20000, 0x08000, 0x18000
PANEL_COLS, PANEL_ROWS, TILE = 12, 7, 16
# Screen row y shows NBG0 plane row (y + 776 - scroll y) mod 1024 (fits
# scenes 2 and 3 stock, run 2's 0x270 and run 3's scene 1), so the window's
# top row 24 shows (800 - scroll) mod 1024: scene 1 (scroll 0) rows 800-911,
# transparent in stock under Bison's sprites (run 3).
PANEL_ORIGINS = ((96, 800), (96, 32), (96, 400))  # plane (x, y) per scene
# Scene 3's NBG0 y scroll (0x06069CAC): stock 0x200 shows rows 288-399.
SCENE3_SCROLL, CAMMY_SCENE3_SCROLL = 0x02000000, 0x01900000
# Banks used only by Bison's NBG0 pictures (0x20-0x2F) or sprites
# (0x60-0x7F), or by no stock page, less those the ending animates or
# objects load (run 2 CRAM: 0x20, 0x22, 0x2F, 0x6C-0x72, 0x76-0x78, 0x7F);
# 0x40-0x42 stay NBG1's.
ANIMATED = {0x20, 0x22, 0x2F, *range(0x6C, 0x73), 0x76, 0x77, 0x78, 0x7F}
FREE_BANKS = tuple(
    b for b in (*range(0x20, 0x40), *range(0x43, 0x80)) if b not in ANIMATED
)
PANEL_PALETTES = len(FREE_BANKS) // 3

# Step 0 of the routine copy (scene 1's setup, after ENDING.Z is loaded):
# Bison's code at 0x06069A14 spawns object 63/26, whose sprites covered the
# window in stock and, blank, leave a gradient over panel 1 (run 2). The copy
# writes Bison's layer priorities instead, through the spawn's literal slot
# 0x06069AA4, then skips the object's setup.
STEP0_PATCH = 0x06069A14
STEP0_STOCK = bytes.fromhex("D323 430B 0425 2008 8D06 6403")
STEP0_CODE = bytes.fromhex(
    "0425"  # mov.w r2,@(r0,r4)  (the jsr's delay slot: shadow +0x20 = 15)
    "D323"  # mov.l @(0x06069AA4),r3  (now the priority words)
    "E07C"  # mov #124,r0
    "707C"  # add #124,r0  (r0 = 0xF8)
    "0436"  # mov.l r3,@(r0,r4)  (PRINA, PRINB)
    "A005"  # bra 0x06069A2C  (the step's epilogue)
)
STEP0_LITERAL = 0x06069AA4
BISON_PRIORITIES = 0x02030704  # 0x0604EAD0[0x0A] as PRINA, PRINB

# Colin's text (docs/cammy_arcade_scripts.md#ending-cam-006) with the
# two typos fixed ("Psycho", "exceeded"), one tuple of lines per message.
SCENES = (
    (
        ("Yaaaaaaaaaahhhh!!",),
        ("Suddenly, Cammy is hit in the head", "by a bolt of electric current."),
        ("Bison stands up, with the gloating", "smile of matchless evil."),
    ),
    (
        ("Cammy... you were never meant to be", "this powerful."),
        ("Time to use the Psycho Limiter we", "placed inside you..."),
        ("Everything is wrapped in a white", "light. This meeting..."),
        ("Her recovered memories.",),
        ("Cammy gets a new memory implant", "recovered from the Shadaloo base,"),
        ("finally knowing her true power", "as an assassin..."),
    ),
    (
        ("This experiment has truly exceeded", "expectations!"),
        ("Begin M Project release", "preparations. Muhahaha!!"),
        ("She could destroy an entire country", "alone!"),
    ),
)


def u32(data: bytes, address: int, base: int) -> int:
    return struct.unpack_from(">I", data, address - base)[0]


# --------------------------------------------------------------------- pack


def split_pack(program: bytes, pack: bytes, fighter: int) -> list[tuple[int, bytes]]:
    """(destination word, data) per chunk, from 0x06045CB0[fighter] (D-055)."""
    entry = u32(program, TRANSFERS + 4 * fighter, PROGRAM_BASE)
    chunks, offset = [], 0
    while True:
        size, destination = struct.unpack_from(">II", program, entry - PROGRAM_BASE)
        chunks.append((destination, pack[offset : offset + size]))
        offset = (offset + size + 2047) // 2048 * 2048
        entry += 8
        if destination & 0x80000000:
            return chunks


def join_pack(chunks: list[tuple[int, bytes]]) -> tuple[bytes, bytes]:
    """The pack bytes and its transfer list, chunks on 2,048-byte boundaries."""
    pack, transfers = b"", b""
    for destination, data in chunks:
        pack += data.ljust((len(data) + 2047) // 2048 * 2048, b"\xff")  # stock padding
        transfers += struct.pack(">II", len(data), destination)
    return pack, transfers


def rgb555(colour) -> int:
    r, g, b = (round(float(v) * 31 / 255) for v in colour)
    return 0x8000 | b << 10 | g << 5 | r


def load_preview():
    path = (
        Path(__file__).resolve().parents[3] / "assets/cammy_ending/scripts/preview.py"
    )
    spec = importlib.util.spec_from_file_location("cammy_preview", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def panel_tiles(source, count: int):
    """A panel (a path or an open image) at 192x112 as 84 16x16 tiles: (palettes,
    tile palette index, tile pixel indices 1..15). The quantizer is preview.py's
    (EXP-0053)."""
    import numpy as np
    from PIL import Image

    preview = load_preview()
    image = (
        (source if isinstance(source, Image.Image) else Image.open(source))
        .convert("RGB")
        .resize((PANEL_COLS * TILE, PANEL_ROWS * TILE), Image.LANCZOS)
    )
    reference = preview.to_555(np.asarray(image))
    tiles = [
        reference[y : y + TILE, x : x + TILE].reshape(-1, 3)
        for y in range(0, PANEL_ROWS * TILE, TILE)
        for x in range(0, PANEL_COLS * TILE, TILE)
    ]
    own = [preview.quantize(tile) for tile in tiles]
    palettes = [own[0]]
    cost = np.array([preview.draw(tile, palettes[0])[1] for tile in tiles])
    while len(palettes) < count:
        worst = int(cost.argmax())
        palettes.append(own[worst])
        cost = np.minimum(cost, [preview.draw(tile, own[worst])[1] for tile in tiles])

    def assign() -> list[int]:
        return [
            int(np.argmin([preview.draw(tile, p)[1] for p in palettes]))
            for tile in tiles
        ]

    for _ in range(12):
        choice = np.array(assign())
        for index in range(count):
            members = [tiles[i] for i in np.flatnonzero(choice == index)]
            if members:
                palettes[index] = preview.quantize(np.concatenate(members))
    choice = assign()
    indices = []
    for tile, index in zip(tiles, choice, strict=True):
        palette = palettes[index]
        dist = ((tile[:, None].astype(float) - palette[None]) ** 2).sum(2)
        indices.append([int(i) + 1 for i in dist.argmin(1)])
    words = [[rgb555(c) for c in p] for p in palettes]
    return words, choice, indices


def cells(pixels: list[int]) -> bytes:
    """A 16x16 pattern's four 4bpp 8x8 cells: top-left, top-right,
    bottom-left, bottom-right (the order plane.py decodes)."""
    out = b""
    for cy, cx in ((0, 0), (0, 8), (8, 0), (8, 8)):
        for y in range(8):
            row = pixels[(cy + y) * TILE + cx : (cy + y) * TILE + cx + 8]
            out += bytes(row[i] << 4 | row[i + 1] for i in range(0, 8, 2))
    return out


def entry_address(px: int, py: int) -> int:
    col, row = (px % 1024) // 16, (py % 1024) // 16
    page = (row // 32) * 2 + col // 32
    return PLANE_VRAM + page * 0x1000 + ((row % 32) * 32 + col % 32) * 4


def panel_chunks(
    stock: list[tuple[int, bytes]], panels, whole_banks: bool
) -> list[tuple[int, bytes]]:
    """The cell, plane and palette chunks that draw indexed panels
    over the stock chunks. Without ``whole_banks``, a palette of fewer than 15
    colours moves every later bank down, as EXP-0054 did (CAM-034, EXP-0071)."""
    (cell_dest, stock_cells), (page_dest, stock_pages) = stock[0], stock[1]
    colour_dest, stock_colours = stock[2]
    pages, colours = bytearray(stock_pages), bytearray(stock_colours)
    new_cells = b""
    first_cell = (CELL_VRAM + len(stock_cells)) // 0x20
    if first_cell % 4:
        raise ValueError("chunk 1 does not end on a pattern boundary")
    origins = PANEL_ORIGINS
    count = PANEL_PALETTES
    if len(panels) == 4:
        origins = import_module("research.experiments.EXP-0083.four").ORIGINS
        count = len(FREE_BANKS) // 4
    for scene, (palettes, choice, indices) in enumerate(panels):
        banks = FREE_BANKS[scene * count : (scene + 1) * count]
        if len(palettes) > len(banks):
            raise ValueError("too many palettes for one panel")
        for bank, words in zip(banks, palettes, strict=False):  # banks >= palettes
            entry = struct.pack(">H", 0x8000) + b"".join(
                struct.pack(">H", w) for w in words
            )
            size = 32 if whole_banks else len(entry)
            colours[bank * 32 : bank * 32 + size] = entry.ljust(32, b"\0")[:32]
        ox, oy = origins[scene]
        for tile, (index, pixels) in enumerate(zip(choice, indices, strict=True)):
            row, col = divmod(tile, PANEL_COLS)
            cell = first_cell + (scene * PANEL_COLS * PANEL_ROWS + tile) * 4
            name = struct.pack(">HH", banks[index], cell)
            address = entry_address(ox + col * TILE, oy + row * TILE) - PAGE_VRAM
            pages[address : address + 4] = name
            new_cells += cells(pixels)
    if CELL_VRAM + len(stock_cells) + len(new_cells) > 0x40000:
        raise ValueError("cells reach the credits chunk at VDP2 0x40000")
    plane = PLANE_VRAM - PAGE_VRAM
    return [
        (cell_dest + len(stock_cells), new_cells),
        (page_dest + plane, bytes(pages[plane : plane + 0x4000])),
        (colour_dest, bytes(colours)),
    ]


def build_pack(
    program: bytes, stock: bytes, panels, classic=None, whole_banks: bool = False
) -> tuple[bytes, bytes, bytes, bytes | None]:
    """The grown ENDING0A.PAK and Cammy's, Bison's and (given her panels)
    classic Cammy's transfer lists, from the stock pack and indexed panel
    results per look."""
    split = split_pack(program, stock, BISON)
    if join_pack(split)[0] != stock:
        raise ValueError("ENDING0A.PAK does not split as stock")
    stock_list = [(d & 0x7FFFFFFF, data) for d, data in split]
    _, stock_transfers = join_pack(stock_list)
    cell_dest, stock_cells = split[0]
    sprite_dest, stock_sprites = split[3]
    sprites = (sprite_dest | 0x80000000, bytes(len(stock_sprites)))
    plain = panel_chunks(split, panels, whole_banks)
    other = panel_chunks(split, classic, whole_banks) if classic else []

    def unseen(chunks):
        """The same bytes sent, in pieces, where the zero sprites land last."""
        step = len(stock_sprites) // 2048 * 2048
        return [
            (sprite_dest, data[i : i + step])
            for _, data in chunks
            for i in range(0, len(data), step)
        ]

    tail_pack, tail_list = join_pack([*plain, *unseen(other), sprites])
    _, classic_list = join_pack([*unseen(plain), *other, sprites])
    # Bison's list must also read the tail: stopping after the six stock
    # chunks hung his ending at (1,5,1,0) (run 2). His tail goes to the VRAM
    # only Cammy's cells use, each chunk over the last.
    spare = cell_dest + len(stock_cells)
    bison_tail = [(spare, data) for _, data in (*plain, *other, sprites)]
    bison_tail[-1] = (spare | 0x80000000, bison_tail[-1][1])
    _, bison_tail_list = join_pack(bison_tail)
    return (
        stock + tail_pack,
        stock_transfers + tail_list,
        stock_transfers + bison_tail_list,
        stock_transfers + classic_list if classic else None,
    )


# ----------------------------------------------------------------- ENDING.Z


def line_bytes(text: str) -> bytes:
    if len(text) > LINE or not text.isascii():
        raise ValueError(f"line too long or not ASCII: {text!r}")
    return text.ljust(LINE).encode() + b"\0\xff\xff\xff"


# EXP-0053: 0x06080488..0x0608048B (after ENDING.Z's end 0x06080458) changes
# during the stock ending; 0x0608048C..0x060FEA87 does not until the ranking.
FIRST_FREE = 0x06080490


class Appender:
    def __init__(self, data: bytes):
        self.data = bytearray(data)
        self.data += bytes(max(0, FIRST_FREE - ENDING_BASE - len(self.data)))
        self.data += bytes(-len(self.data) % 4)

    def add(self, blob: bytes) -> int:
        address = ENDING_BASE + len(self.data)
        self.data += blob + bytes(-len(blob) % 4)
        return address


def extend_table(program: bytes, table: int, size: int, value: int) -> bytes:
    stock = program[table - PROGRAM_BASE : table - PROGRAM_BASE + size * STOCK_ENTRIES]
    return stock + value.to_bytes(size, "big")


def routine_copy(ending: bytes, replace: dict[int, int]) -> bytes:
    """Bison's routine with its four data literals replaced (each must occur
    once). Its branches are PC-relative; its step tables are copied apart."""
    code = bytearray(ending[ROUTINE - ENDING_BASE : ROUTINE_END - ENDING_BASE])
    at, lit = STEP0_PATCH - ROUTINE, STEP0_LITERAL - ROUTINE
    if code[at : at + len(STEP0_STOCK)] != STEP0_STOCK:
        raise ValueError("step 0 is not Bison's")
    if code[lit : lit + 4] != (0x0601C13A).to_bytes(4, "big"):
        raise ValueError("step 0's literal is not the spawn")
    # A005's delay slot is the stock 0x06069A20 (mov #1,r3), harmless.
    code[at : at + len(STEP0_CODE)] = STEP0_CODE
    code[lit : lit + 4] = BISON_PRIORITIES.to_bytes(4, "big")
    for old, new in replace.items():
        hits = [
            i
            for i in range(0, len(code), 4)
            if code[i : i + 4] == old.to_bytes(4, "big")
        ]
        if len(hits) != 1:
            raise ValueError(f"literal {old:08X} found {len(hits)} times")
        code[hits[0] : hits[0] + 4] = new.to_bytes(4, "big")
    return bytes(code)


def step_table(ending: bytes, address: int, count: int, delta: int) -> bytes:
    out = b""
    for i in range(count):
        target = u32(ending, address + 4 * i, ENDING_BASE)
        if not ROUTINE <= target < ROUTINE_END:
            raise ValueError(f"step {target:08X} outside Bison's routine")
        out += (target + delta).to_bytes(4, "big")
    return out


def patch_ending(
    ending: bytes,
    program: bytes,
    transfers: bytes,
    bison: bytes,
    classic: bytes | None = None,
    four: bool = False,
):
    """ENDING.Z with Cammy's data appended; returns (data, table addresses, the
    address the pack loader's literal gets)."""
    out = Appender(ending)
    transfer = out.add(transfers)
    bison_transfer = out.add(bison)
    classic_values = {}
    if classic:
        classic_values = {
            table: u32(program, table + 4 * BISON, PROGRAM_BASE)
            for table in (NAMES, LAYOUTS)
        }
        classic_values[TRANSFERS] = out.add(classic)
    lines, records = {}, []
    scenes = SCENES
    if four:
        a, b, c = SCENES
        scenes = (a[:2], a[2:] + b[:2], b[2:], c)
    for scene in scenes:
        for message in scene:
            pointers = []
            for text in message:
                if text not in lines:
                    lines[text] = out.add(line_bytes(text))
                pointers.append(lines[text])
            pointers += [BLANK_LINE] * (3 - len(pointers))
            records.append(struct.pack(">B3xI3I", len(message), 0, *pointers))
    record_addresses = [out.add(r) for r in records]
    messages = out.add(b"".join(a.to_bytes(4, "big") for a in record_addresses))
    timing_lists = []
    for index, scene in enumerate(scenes):
        end = 0x8000 if index == len(scenes) - 1 else 0xFFFF
        waits = [TIMING] * len(scene)
        if end == 0x8000 and TIMING != BISON_TIMING:
            waits[-1] -= HOLD  # so that it stays as long as the others (CAM-041)
        timing_lists.append(out.add(struct.pack(f">{len(scene) + 1}H", *waits, end)))
    timings = out.add(b"".join(a.to_bytes(4, "big") for a in timing_lists))
    # The routine keeps its offset mod 4 (PC-relative literal loads).
    out.data += bytes((ROUTINE - (ENDING_BASE + len(out.data))) % 4)
    routine = ENDING_BASE + len(out.data)
    delta = routine - ROUTINE
    steps_address = routine + (ROUTINE_END - ROUTINE)
    substeps_address = steps_address + 4 * STEP_COUNT
    code = routine_copy(
        ending,
        {
            MESSAGE_LIST: messages,
            TIMING_LIST: timings,
            STEPS: steps_address,
            SUBSTEPS: substeps_address,
            SCENE3_SCROLL: CAMMY_SCENE3_SCROLL,
        },
    )
    substeps = step_table(ending, SUBSTEPS, SUBSTEP_COUNT, delta)
    if four:
        module = import_module("research.experiments.EXP-0083.four")
        module.check_routine(ending[ROUTINE - ENDING_BASE : ROUTINE_END - ENDING_BASE])
        code = module.transition(code)
        # Initial setup/wait, two middle setup/wait pairs, final setup,
        # final wait and hold. Only the final wait enters credits.
        substeps = b"".join(
            substeps[4 * i : 4 * i + 4] for i in (0, 1, 2, 3, 2, 3, 2, 5, 6)
        )
    out.data += code
    if out.add(step_table(ending, STEPS, STEP_COUNT, delta)) != steps_address:
        raise AssertionError("step table moved")
    out.add(substeps)
    values = {
        NAMES: u32(program, NAMES + 4 * BISON, PROGRAM_BASE),
        TRANSFERS: transfer,
        LAYOUTS: u32(program, LAYOUTS + 4 * BISON, PROGRAM_BASE),
        ROUTINES: routine,
        SOUNDS: struct.unpack_from(">H", program, SOUNDS + 2 * BISON - PROGRAM_BASE)[0],
    }
    stock_list = u32(program, TRANSFERS + 4 * BISON, PROGRAM_BASE)
    stock_name = u32(program, NAMES + 4 * BISON, PROGRAM_BASE)
    for fighter in range(STOCK_ENTRIES):
        named = u32(program, NAMES + 4 * fighter, PROGRAM_BASE) == stock_name
        listed = u32(program, TRANSFERS + 4 * fighter, PROGRAM_BASE) == stock_list
        if named != listed:
            raise ValueError(f"fighter {fighter:02X} reads {PACK} another way")
    tables = {}
    for table, size, _ in TABLES:
        data = bytearray(extend_table(program, table, size, values[table]))
        if table == TRANSFERS:  # every reader of the grown pack (0A, 18)
            for i in range(0, len(data), 4):
                if data[i : i + 4] == stock_list.to_bytes(4, "big"):
                    data[i : i + 4] = bison_transfer.to_bytes(4, "big")
        if table in classic_values:
            data += classic_values[table].to_bytes(size, "big")
        tables[table] = out.add(bytes(data))
    loader = out.add(CLASSIC_STUB) if classic else LOADER
    return bytes(out.data), tables, loader


# -------------------------------------------------------------------- 0.BIN


def patch_program(
    program: bytes, tables: dict[int, int], loader: int = LOADER
) -> bytes:
    """Repoint the six table literals (route A) and restore the stock pack
    loader (or classic's stub before it) and fade-in targets that EXP-0026
    replaced."""
    out = bytearray(program)

    def swap(address: int, old: int, new: int) -> None:
        offset = address - PROGRAM_BASE
        if out[offset : offset + 4] != old.to_bytes(4, "big"):
            raise ValueError(f"{address:08X} does not hold {old:08X}")
        out[offset : offset + 4] = new.to_bytes(4, "big")

    for table, _, literals in TABLES:
        for literal in literals:
            swap(literal, table, tables[table])
    for literal, target in ((LOADER_LITERAL, loader), (FADE_IN_LITERAL, FADE_IN)):
        current = u32(out, literal, PROGRAM_BASE)
        if current != target:
            swap(literal, current, target)
    return bytes(out)


def build(
    files: dict[str, bytes],
    program: bytes,
    panel_paths,
    classic=None,
    whole_banks: bool = False,
) -> dict[str, bytes]:
    """The grown ENDING0A.PAK and ENDING.Z, and 0.BIN, from stock files and
    a program that may already carry other patches. ``classic``: classic
    Cammy's three panels, if she gets her own (EXP-0070). ``whole_banks``: keep
    the other palettes in place (EXP-0071)."""
    panels = [panel_tiles(p, PANEL_PALETTES) for p in panel_paths]
    own = [panel_tiles(p, PANEL_PALETTES) for p in classic] if classic else None
    return build_indexed(files, program, panels, own, whole_banks)


def build_indexed(files, program, panels, own, whole_banks):
    """Build from native tiles. EXP-0083 bypasses the legacy PNG quantizer."""
    four = len(panels) == 4
    if len(panels) not in (3, 4) or (own is not None and len(own) != len(panels)):
        raise ValueError("expected three or four matching panels per look")
    if four and not whole_banks:
        raise ValueError("four panels require whole palette banks")
    pack, transfers, bison, second = build_pack(
        files["0.BIN"], files[PACK], panels, own, whole_banks
    )
    ending, tables, loader = patch_ending(
        files["ENDING.Z"], files["0.BIN"], transfers, bison, second, four
    )
    program = patch_program(program, tables, loader)
    return {PACK: pack, "ENDING.Z": ending, "0.BIN": program}
