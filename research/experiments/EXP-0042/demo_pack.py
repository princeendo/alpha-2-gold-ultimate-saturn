"""Build Cammy's BDMUS1E.PAK and its layout block for the CAM-008/009 demos.

Cammy (ID 1E) gets her own pack so her pre-fight demos can show Bison (the
final) and Dhalsim (the mid-boss). The pack reuses Birdie's (ID 08): his
stock pack already holds Bison, Dhalsim and Shin Akuma portraits, which
Rose's lacks (no Dhalsim). It adds what only Cammy needs:

  chunk 1  Birdie's font (stock, shared), padded to 0x2000
  chunk 2  Birdie's 0x4000 bytes (k = 1 Bison, 2 Dhalsim, 3 Shin Akuma and
           the box cells), with Cammy's 30 cropped roster cells replacing
           his own 30 cells (1..30) at 0x80..0xF80
  chunk 3  Cammy's human block (her 0x06043DA0 palette six times), then
           Birdie's final (= Bison), rival (= Dhalsim) and Shin Akuma blocks
  chunk 4  the layout block at LAYOUT_BASE (see layout_block)

Every chunk is padded to 2048 bytes, so the pack is 0x9800 bytes. The
EXP-0042 README (Parts 1c and 2) records why six per-ID lookups are redirected.
EXP-0043 (CAM-009) records why the source changed from Rose to Birdie.

Cells come from EXP-0025's ``portrait_cells``: (x, y, palette, 128-byte cell)
in row-major order with the victory palettes 2/3/4 for the roster banks
0x620/0x630/0x640. The demo's layouts use palettes 0/1/2 for the same banks.
"""

import itertools
import struct
from collections.abc import Mapping
from importlib import import_module
from pathlib import Path

arcade = import_module("research.experiments.EXP-0025.build_arcade")
c = import_module("research.experiments.EXP-0042.constants")
dd = import_module("research.experiments.EXP-0042.demo_data")

CROP = (2, 0)  # Top-left (column, row) of the 5x6 window; see the README, Part 2.
WIDTH, HEIGHT = 5, 6
GRID = 16
CELL = 128
FIRST_CELL = 1  # Cammy's cells replace Birdie's own cells 1..30 (offset 0x80).
SECTOR = 2048
HUMAN_BLOCK = 0x240  # Six 0x60-byte button palette variants.

# Birdie's stock pack: BDMUS08.PAK chunk (offset, size); his transfer list is
# c.CAMMY_XFER_LIST at BIRDIE_XFER. Records are in chunk 4 (c.LAYOUT_BASE).
BIRDIE_CHUNKS = ((0, 0x1820), (0x2000, 0x4000), (0x6000, 0x900), (0x7000, 0x20C0))
BIRDIE_XFER = 0x06045638
BIRDIE_LAYOUT = 0x06071D90  # His own record (k = 0).
BIRDIE_FRAMES = (0x0000, 0x0050, 0x0078, 0x00C4)  # Own, Bison, Dhalsim, Shin.
BIRDIE_BOX = 0x00F0
BIRDIE_SCENE = 0x08  # 0x0604B472[ID]: his final scene index.
BIRDIE_RIVAL = 0x0F  # RIVAL_TABLE[ID]: his rival scene (Dhalsim).
BIRDIE_OWN_CELLS = range(1, 0x1F)  # His own cells, which Cammy's replace.
RIVAL_TABLE = 0x0604B5B0  # Per-ID rival scene bytes.
TABLE_LAYOUTS = c.LAYOUTS
CAMMY_PALETTE = 0x06043DA0  # 96 bytes in 0.BIN.
BIRDIE = 0x08

BANK_PALETTE = {
    arcade.PALETTES[bank]: n for n, bank in enumerate((0x620, 0x630, 0x640))
}

Cell = tuple[int, int, int, bytes]


def crop(cells: list[Cell], crop: tuple[int, int] = CROP) -> list[Cell]:
    """The 5x6 window of the roster grid at ``crop`` (column, row), row-major.

    The grid origin is the smallest x and y in ``cells``. Positions are
    relative to the window in multiples of 16. Palettes become 0/1/2. A cell
    missing from the roster becomes a zero cell with the previous cell's
    palette (0 for the first), so a palette run goes on through the gap.
    """
    x0, y0 = min(x for x, _, _, _ in cells), min(y for _, y, _, _ in cells)
    grid = {}
    for x, y, palette, cell in cells:
        if (x - x0) % GRID or (y - y0) % GRID:
            raise ValueError(f"cell at ({x}, {y}) is off the {GRID}-pixel grid")
        if palette not in BANK_PALETTE:
            raise ValueError(f"palette {palette} is not a roster bank palette")
        if len(cell) != CELL:
            raise ValueError(f"cell at ({x}, {y}) is {len(cell)} bytes, not {CELL}")
        grid[(x - x0) // GRID, (y - y0) // GRID] = (BANK_PALETTE[palette], cell)
    out: list[Cell] = []
    palette = 0
    for row in range(HEIGHT):
        for column in range(WIDTH):
            found = grid.get((crop[0] + column, crop[1] + row))
            if found:
                palette, cell = found
            else:
                cell = bytes(CELL)
            out.append((GRID * column, GRID * row, palette, cell))
    return out


def own_layout(cropped: list[Cell], first_cell: int = FIRST_CELL) -> dd.Layout:
    """Cammy's own portrait layout: cells numbered from ``first_cell``."""
    runs: list[list[int]] = []
    for index, (_, _, palette, _) in enumerate(cropped):
        if runs and runs[-1][1] == palette:
            runs[-1][2] += 1
        else:
            runs.append([first_cell + index, palette, 0])
    rows: list[list[Cell]] = []
    for item in cropped:
        if rows and rows[-1][0][1] == item[1]:
            if item[0] != rows[-1][-1][0] + GRID:
                raise ValueError("portrait row has a gap")
            rows[-1].append(item)
        else:
            if rows and item[1] != rows[-1][0][1] + GRID:
                raise ValueError("portrait rows are not consecutive")
            rows.append([item])
    first = (rows[0][0][0], rows[0][0][1], len(rows[0]) - 1)
    steps = tuple(
        (row[0][0] - previous[-1][0], len(row) - 1)
        for previous, row in itertools.pairwise(rows)
    )
    return dd.Layout(len(cropped), tuple((a, b, n) for a, b, n in runs), first, steps)


def _pad4(data: bytes) -> bytes:
    return data + bytes(-len(data) % 4)


def layout_block(
    address: int,
    own: dd.Layout,
    bison: dd.Layout,
    rival: dd.Layout,
    shin: dd.Layout,
    box: dd.CellBlock,
    turns=dd.TURNS,
    rival_turns=dd.DHALSIM_TURNS,
) -> tuple[bytes, dd.DemoAddresses]:
    """Cammy's chunk 4 at ``address``: records, box, frame offsets, dialogues.

    Order: own, Bison, rival and Shin Akuma records (Shin reuses the rival
    record when equal), the box record, the 4 frame halfwords
    ``(0, bison, rival, shin)`` (offsets from ``address``), then the final's
    dialogue (``turns``) and the rival's (``rival_turns``).
    Every record starts on a 4-byte boundary so the long pointers inside it
    are aligned.
    """
    blob = b""

    def place(encoded) -> int:
        nonlocal blob
        at = address + len(blob)
        blob += _pad4(encoded(at))
        return at

    own_at = place(lambda at: dd.encode_layout(own, at))
    assert own_at == address
    bison_at = place(lambda at: dd.encode_layout(bison, at))
    rival_at = place(lambda at: dd.encode_layout(rival, at))
    shin_at = (
        rival_at if shin == rival else place(lambda at: dd.encode_layout(shin, at))
    )
    box_at = place(lambda at: dd.encode_block(box, at))
    offsets = (0, bison_at - address, rival_at - address, shin_at - address)
    frames_at = place(lambda at: struct.pack(">4H", *offsets))
    dialogue_at = address + len(_pad4(blob))
    head, speakers = dd.dialogue(dialogue_at, turns)
    rival_dialogue_at = dialogue_at + len(head)
    rival_head, rival_speakers = dd.dialogue(rival_dialogue_at, rival_turns)
    blob = _pad4(blob) + head + rival_head
    if len(blob) > c.LAYOUT_BLOCK_MAX:
        raise ValueError(f"block is {len(blob):#x} bytes (max {c.LAYOUT_BLOCK_MAX:#x})")
    if not 0 <= box_at - address < 0x8000:
        raise ValueError("box offset is not a positive halfword")
    return blob, dd.DemoAddresses(
        layout=own_at,
        frames=frames_at,
        box_offset=box_at - address,
        records=dialogue_at,
        speakers=speakers,
        rival_records=rival_dialogue_at,
        rival_speakers=rival_speakers,
    )


def human_block(palette96: bytes) -> bytes:
    """Cammy's chunk-3 human block: her 96-byte palette for all six variants."""
    if len(palette96) != 0x60:
        raise ValueError(f"palette is {len(palette96)} bytes, not 96")
    return palette96 * 6


def _chunk(data: bytes) -> bytes:
    return data + bytes(-len(data) % SECTOR)


def build_demo_pack(
    birdie: bytes, cammy_cells: bytes, palette96: bytes, block: bytes
) -> bytes:
    """BDMUS1E.PAK from Birdie's pack, Cammy's cells, palette and layout block."""
    if len(birdie) != 0x9800:
        raise ValueError(f"Birdie's pack is {len(birdie):#x} bytes, not 0x9800")
    if len(cammy_cells) != WIDTH * HEIGHT * CELL:
        raise ValueError(f"expected {WIDTH * HEIGHT} cells of {CELL} bytes")
    if len(block) > c.LAYOUT_BLOCK_MAX:
        raise ValueError(
            f"block is {len(block):#x} bytes (max {c.LAYOUT_BLOCK_MAX:#x})"
        )
    (o1, s1), (o2, s2), (o3, s3), _ = BIRDIE_CHUNKS
    chunk1 = _chunk(birdie[o1 : o1 + s1])
    chunk2 = bytearray(birdie[o2 : o2 + s2])
    first = FIRST_CELL * CELL
    chunk2[first : first + len(cammy_cells)] = cammy_cells
    chunk3 = _chunk(human_block(palette96) + birdie[o3 + HUMAN_BLOCK : o3 + s3])
    chunk4 = _chunk(block.ljust(c.LAYOUT_BLOCK_MAX, b"\0"))
    return chunk1 + _chunk(bytes(chunk2)) + chunk3 + chunk4


def stock_inputs(files: Path | Mapping[str, bytes]) -> dict:
    """Read the demo's inputs from the stock files, checking each stock value.

    ``files`` is a directory of extracted files or a name -> bytes mapping
    (the combined builder's extracted disc files).

    Returns Cammy's palette, Birdie's pack and Birdie's own, Bison (final),
    Dhalsim (rival), Shin Akuma and box records. Runs on every default build,
    so a stock value that differs raises ValueError (never an assert, which
    ``python -O`` removes).
    """

    def read(name: str) -> bytes:
        if isinstance(files, Mapping):
            return files[name]
        return (files / name).read_bytes()

    program, birdie = read("0.BIN"), read("BDMUS08.PAK")

    def at(address: int) -> int:
        return address - c.PROGRAM

    def u32(address: int) -> int:
        return struct.unpack_from(">I", program, at(address))[0]

    def u16(address: int) -> int:
        return struct.unpack_from(">H", program, at(address))[0]

    def chunks(xfer: int) -> list[tuple[int, int]]:
        out, offset = [], 0
        for k in range(4):
            size = u32(xfer + 8 * k)
            out.append((offset, size))
            offset += len(_chunk(bytes(size)))
        return out

    def expect(label: str, got: object, want: object) -> None:
        if got != want:
            raise ValueError(f"stock {label} is {got!r}, expected {want!r}")

    expect("Birdie chunk list", chunks(BIRDIE_XFER), list(BIRDIE_CHUNKS))
    expect("BDMUS08.PAK size", len(birdie), 0x9800)
    layout = u32(TABLE_LAYOUTS + 4 * BIRDIE)
    expect("Birdie layout pointer", hex(layout), hex(BIRDIE_LAYOUT))
    frames = tuple(u16(c.FRAMES + 8 * BIRDIE + 2 * k) for k in range(4))
    expect("Birdie frame offsets", frames, BIRDIE_FRAMES)
    box = u16(c.OFFSETS + 2 * BIRDIE)
    expect("Birdie box offset", hex(box), hex(BIRDIE_BOX))
    expect("Birdie final scene index", program[at(c.SCENES + BIRDIE)], BIRDIE_SCENE)
    expect("Birdie rival table entry", program[at(RIVAL_TABLE + BIRDIE)], BIRDIE_RIVAL)

    # Cammy's pack loads with c.CAMMY_XFER, and Bison's and Dhalsim's (IDs 0A and
    # 0F) lists, read through the XFERS pointers, hold the same values as
    # Birdie's list.
    def xfer_list(address: int) -> tuple[tuple[int, int], ...]:
        return tuple((u32(address + 8 * k), u32(address + 8 * k + 4)) for k in range(4))

    expect("Birdie transfer list", xfer_list(BIRDIE_XFER), c.CAMMY_XFER_LIST)
    expect("Cammy transfer list", xfer_list(c.CAMMY_XFER), c.CAMMY_XFER_LIST)
    for ident, name in ((0x0A, "Bison"), (0x0F, "Dhalsim")):
        expect(
            f"{name} transfer list",
            xfer_list(u32(c.XFERS + 4 * ident)),
            c.CAMMY_XFER_LIST,
        )

    (o3, _), (o4, s4) = BIRDIE_CHUNKS[2], BIRDIE_CHUNKS[3]
    for label, name, block in (
        ("Bison's own block", "BDMUS0A.PAK", 1),
        ("Dhalsim's own block", "BDMUS0F.PAK", 2),
    ):
        own = read(name)[o3 : o3 + HUMAN_BLOCK]
        mine = birdie[o3 + block * HUMAN_BLOCK : o3 + (block + 1) * HUMAN_BLOCK]
        if mine != own:
            raise ValueError(f"stock Birdie chunk-3 block {block} is not {label}")
    memory = birdie[o4 : o4 + s4]
    base = c.LAYOUT_BASE
    records = [dd.decode_layout(memory, base, layout + offset) for offset in frames]
    box_block = dd.decode_block(memory, base, layout + box)
    expect("Birdie own cells", _cells(records[0]), set(BIRDIE_OWN_CELLS))
    others = [_cells(record) for record in records[1:]]
    others.append({word & 0x3FFF for word in box_block.cells})
    for other in others:
        if other & set(BIRDIE_OWN_CELLS):
            raise ValueError("stock cells 0x01..0x1E are used by more than his own")
    return {
        "palette96": program[at(CAMMY_PALETTE) : at(CAMMY_PALETTE) + 0x60],
        "birdie": birdie,
        "own": records[0],
        "final": records[1],
        "rival": records[2],
        "shin": records[3],
        "box": box_block,
    }


def _cells(layout: dd.Layout) -> set[int]:
    """The cell numbers a layout record's runs use."""
    return {first + k for first, _, extra in layout.runs for k in range(extra + 1)}
