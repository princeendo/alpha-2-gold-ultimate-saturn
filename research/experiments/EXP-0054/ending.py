"""Cammy's Arcade ending (CAM-006): ENDING1E.PAK, ENDING.Z and 0.BIN changes.

Design (draft plan 2026-12-10, route A chosen by Colin; EXP-0052, EXP-0053):

- Route A: the five per-fighter ending tables (D-069) are copied one entry
  longer to the end of ENDING.Z and their six 0.BIN literals repointed.
  ENDING.Z is in RAM before the pack loader runs (EXP-0053 load order).
- Entry 1E reuses Bison's pack name, layout block and sound, and runs a
  copy of Bison's scene routine whose message list and timing lists are
  Cammy's.
- The stock directory has no room for a new file, so ENDING0A.PAK grows: its
  stock bytes stay first (Bison and ID 18 read only those six chunks), and
  Cammy's transfer list reads them too, then four more chunks that overwrite
  what differs: her cells after chunk 1, the NBG0 plane (the three panels
  where Bison's scenes look through the window: scene 1 rows 288-399, scene
  2 rows 32-143, scene 3 rows 400-511, x 96-287; EXP-0053 plane.py), the
  palette chunk, and a zero sprite chunk, so Bison's sprite objects draw
  only transparent pixels. Palettes use banks that only Bison's pictures
  and sprites used.
"""

from __future__ import annotations

import importlib.util
import struct
from pathlib import Path

PROGRAM_BASE = 0x06008000
ENDING_BASE = 0x06066000
CAMMY, BISON = 0x1E, 0x0A
PACK = "ENDING0A.PAK"

# (table, entry size, 0.BIN literals that load it) - EXP-0052.
NAMES, TRANSFERS, LAYOUTS, ROUTINES, SOUNDS = (
    0x060461B4, 0x06045CB0, 0x0604622C, 0x0604EBF4, 0x0604EC6C,
)  # fmt: skip
# Layer priorities (NBG0..NBG3 bytes), read by the ending init at 0x0602F86E
# through 0x0602F8FC; EXP-0052 missed it (EXP-0054 gate run 1).
PRIORITIES = 0x0604EAD0
TABLES = (
    (NAMES, 4, (0x0600E534,)),
    (TRANSFERS, 4, (0x0600E540,)),
    (LAYOUTS, 4, (0x0600E54C,)),
    (ROUTINES, 4, (0x0602FA48,)),
    (SOUNDS, 2, (0x0602FA24, 0x0602FD00)),
    (PRIORITIES, 4, (0x0602F8FC,)),
)
STOCK_ENTRIES = 30

# Bison's scene routine and the data it addresses (EXP-0053).
ROUTINE, ROUTINE_END = 0x060699CC, 0x06069CDC
STEPS, SUBSTEPS = 0x06079FA8, 0x06079FB0
STEP_COUNT, SUBSTEP_COUNT = 2, 7
MESSAGE_LIST, TIMING_LIST = 0x06079F30, 0x06079F9C
BLANK_LINE = 0x06071E5C
LINE = 36
TIMING = 0x00C0  # frames per message, as Bison's

# CAM-003 (EXP-0026) sent ID 1E through a stand-in ending and a credits
# setup without the fade-in; a real ending restores both stock targets.
LOADER_LITERAL, LOADER = 0x0602FA1C, 0x0600E430
FADE_IN_LITERAL, FADE_IN = 0x0602FA44, 0x0601ACF2

# The ending NBG0 plane: VDP2 VRAM 0x18000 = pack chunk 2 offset 0x10000.
CELL_VRAM, PAGE_VRAM, PLANE_VRAM = 0x20000, 0x08000, 0x18000
PANEL_COLS, PANEL_ROWS, TILE = 12, 7, 16
# NBG0 wraps at 512 rows: a scene shows rows (scroll y + 264) mod 512 + 0..111.
PANEL_ORIGINS = ((96, 288), (96, 32), (96, 400))  # plane (x, y) per scene
# Scene 3's NBG0 y scroll (0x06069CAC): 0x200 shows rows 288 (panel 1's).
SCENE3_SCROLL, CAMMY_SCENE3_SCROLL = 0x02000000, 0x02700000
# Banks used only by Bison's NBG0 pictures (0x20-0x2F) or sprites
# (0x60-0x7F), or by no stock page; 0x40-0x42 stay NBG1's.
FREE_BANKS = (*range(0x20, 0x40), *range(0x43, 0x80))
PANEL_PALETTES = len(FREE_BANKS) // 3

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


def panel_tiles(path: Path, count: int):
    """A panel at 192x112 as 84 16x16 tiles: (palettes, tile palette index,
    tile pixel indices 1..15). The quantizer is preview.py's (EXP-0053)."""
    import numpy as np
    from PIL import Image

    preview = load_preview()
    image = (
        Image.open(path)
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


def build_pack(program: bytes, stock: bytes, panels) -> tuple[bytes, bytes]:
    """The grown ENDING0A.PAK and Cammy's transfer list, from the stock pack
    and three panel_tiles() results."""
    split = split_pack(program, stock, BISON)
    if join_pack(split)[0] != stock:
        raise ValueError("ENDING0A.PAK does not split as stock")
    (cell_dest, stock_cells), (page_dest, stock_pages) = split[0], split[1]
    (colour_dest, stock_colours), (sprite_dest, stock_sprites) = split[2], split[3]
    pages, colours = bytearray(stock_pages), bytearray(stock_colours)
    new_cells = b""
    first_cell = (CELL_VRAM + len(stock_cells)) // 0x20
    if first_cell % 4:
        raise ValueError("chunk 1 does not end on a pattern boundary")
    for scene, (palettes, choice, indices) in enumerate(panels):
        banks = FREE_BANKS[scene * PANEL_PALETTES : (scene + 1) * PANEL_PALETTES]
        if len(palettes) > len(banks):
            raise ValueError("too many palettes for one panel")
        for bank, words in zip(banks, palettes, strict=False):  # banks >= palettes
            entry = struct.pack(">H", 0x8000) + b"".join(
                struct.pack(">H", w) for w in words
            )
            colours[bank * 32 : bank * 32 + len(entry)] = entry.ljust(32, b"\0")[:32]
        ox, oy = PANEL_ORIGINS[scene]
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
    tail = [
        (cell_dest + len(stock_cells), new_cells),
        (page_dest + plane, bytes(pages[plane : plane + 0x4000])),
        (colour_dest, bytes(colours)),
        (sprite_dest, bytes(len(stock_sprites))),
    ]
    tail[-1] = (tail[-1][0] | 0x80000000, tail[-1][1])
    stock_list = [(d & 0x7FFFFFFF, data) for d, data in split]
    tail_pack, tail_list = join_pack(tail)
    _, stock_transfers = join_pack(stock_list)
    return stock + tail_pack, stock_transfers + tail_list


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


def patch_ending(ending: bytes, program: bytes, transfers: bytes):
    """ENDING.Z with Cammy's data appended; returns (data, table addresses)."""
    out = Appender(ending)
    transfer = out.add(transfers)
    lines, records = {}, []
    for scene in SCENES:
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
    for index, scene in enumerate(SCENES):
        end = 0x8000 if index == len(SCENES) - 1 else 0xFFFF
        timing_lists.append(
            out.add(struct.pack(f">{len(scene) + 1}H", *[TIMING] * len(scene), end))
        )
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
    out.data += code
    if out.add(step_table(ending, STEPS, STEP_COUNT, delta)) != steps_address:
        raise AssertionError("step table moved")
    out.add(step_table(ending, SUBSTEPS, SUBSTEP_COUNT, delta))
    values = {
        NAMES: u32(program, NAMES + 4 * BISON, PROGRAM_BASE),
        TRANSFERS: transfer,
        LAYOUTS: u32(program, LAYOUTS + 4 * BISON, PROGRAM_BASE),
        ROUTINES: routine,
        SOUNDS: struct.unpack_from(">H", program, SOUNDS + 2 * BISON - PROGRAM_BASE)[0],
        PRIORITIES: u32(program, PRIORITIES + 4 * BISON, PROGRAM_BASE),
    }
    tables = {
        table: out.add(extend_table(program, table, size, values[table]))
        for table, size, _ in TABLES
    }
    return bytes(out.data), tables


# -------------------------------------------------------------------- 0.BIN


def patch_program(program: bytes, tables: dict[int, int]) -> bytes:
    """Repoint the six table literals (route A) and restore the stock pack
    loader and fade-in targets that EXP-0026 replaced."""
    out = bytearray(program)

    def swap(address: int, old: int, new: int) -> None:
        offset = address - PROGRAM_BASE
        if out[offset : offset + 4] != old.to_bytes(4, "big"):
            raise ValueError(f"{address:08X} does not hold {old:08X}")
        out[offset : offset + 4] = new.to_bytes(4, "big")

    for table, _, literals in TABLES:
        for literal in literals:
            swap(literal, table, tables[table])
    for literal, stock in ((LOADER_LITERAL, LOADER), (FADE_IN_LITERAL, FADE_IN)):
        current = u32(out, literal, PROGRAM_BASE)
        if current != stock:
            swap(literal, current, stock)
    return bytes(out)


def build(files: dict[str, bytes], program: bytes, panel_paths) -> dict[str, bytes]:
    """The grown ENDING0A.PAK and ENDING.Z, and 0.BIN, from stock files and
    a program that may already carry other patches."""
    panels = [panel_tiles(Path(p), PANEL_PALETTES) for p in panel_paths]
    pack, transfers = build_pack(files["0.BIN"], files[PACK], panels)
    ending, tables = patch_ending(files["ENDING.Z"], files["0.BIN"], transfers)
    return {PACK: pack, "ENDING.Z": ending, "0.BIN": patch_program(program, tables)}
