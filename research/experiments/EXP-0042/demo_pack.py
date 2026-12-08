"""Build Cammy's BDMUS1E.PAK and its layout block for the CAM-008 demo.

Cammy (ID 1E) gets her own pack so her pre-final demo can show Bison. The
pack reuses Rose's (ID 09, final opponent Bison) chunks and adds what only
Cammy needs:

  chunk 1  Rose's font (stock, shared), padded to 0x2000
  chunk 2  Rose's 0x3000 bytes (Bison's portrait and the box cells), then
           Cammy's 30 cropped roster cells at 0x3000 (cells 96..125),
           zero padded to 0x4000
  chunk 3  Cammy's human block (her 0x06043DA0 palette six times), then
           Rose's final (= Bison), rival and Shin Akuma blocks
  chunk 4  the layout block at LAYOUT_BASE (see layout_block)

Every chunk is padded to 2048 bytes, so the pack is 0x9800 bytes. The
EXP-0042 README (Parts 1c and 2) records why six per-ID lookups are redirected.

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
FIRST_CELL = 96  # 0x3000 / 128: Cammy's cells follow Rose's chunk 2 data.
SECTOR = 2048
HUMAN_BLOCK = 0x240  # Six 0x60-byte button palette variants.

# Rose's stock pack: BDMUS09.PAK chunk (offset, size) and her transfer list.
ROSE_CHUNKS = ((0, 0x1820), (0x2000, 0x3000), (0x5000, 0x900), (0x6000, 0x20C0))
ROSE_XFER = 0x06045658
ROSE_LAYOUT = 0x06071F84  # Her own record, in chunk 4.
ROSE_FRAMES = (0x0000, 0x001C, 0x0044, 0x0044)
ROSE_BOX = 0x0070
TABLE_LAYOUTS = c.LAYOUTS
CAMMY_PALETTE = 0x06043DA0  # 96 bytes in 0.BIN.
ROSE = 0x09
BISON = 0x0A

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
) -> tuple[bytes, dd.DemoAddresses]:
    """Cammy's chunk 4 at ``address``: records, box, frame offsets, dialogue.

    Order: own, Bison, rival and Shin Akuma records (Shin reuses the rival
    record when equal), the box record, the 4 frame halfwords
    ``(0, bison, rival, shin)`` (offsets from ``address``), then the dialogue.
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
    blob = _pad4(blob) + head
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
    )


def human_block(palette96: bytes) -> bytes:
    """Cammy's chunk-3 human block: her 96-byte palette for all six variants."""
    if len(palette96) != 0x60:
        raise ValueError(f"palette is {len(palette96)} bytes, not 96")
    return palette96 * 6


def _chunk(data: bytes) -> bytes:
    return data + bytes(-len(data) % SECTOR)


def build_demo_pack(
    rose: bytes, cammy_cells: bytes, palette96: bytes, block: bytes
) -> bytes:
    """BDMUS1E.PAK from Rose's pack, Cammy's cells, palette and layout block."""
    if len(rose) != 0x8800:
        raise ValueError(f"Rose's pack is {len(rose):#x} bytes, not 0x8800")
    if len(cammy_cells) != WIDTH * HEIGHT * CELL:
        raise ValueError(f"expected {WIDTH * HEIGHT} cells of {CELL} bytes")
    if len(block) > c.LAYOUT_BLOCK_MAX:
        raise ValueError(
            f"block is {len(block):#x} bytes (max {c.LAYOUT_BLOCK_MAX:#x})"
        )
    (o1, s1), (o2, s2), (o3, s3), _ = ROSE_CHUNKS
    chunk1 = _chunk(rose[o1 : o1 + s1])
    chunk2 = _chunk(rose[o2 : o2 + s2] + cammy_cells)
    chunk2 = chunk2.ljust(0x4000, b"\0")
    chunk3 = _chunk(human_block(palette96) + rose[o3 + HUMAN_BLOCK : o3 + s3])
    chunk4 = _chunk(block.ljust(c.LAYOUT_BLOCK_MAX, b"\0"))
    return chunk1 + chunk2 + chunk3 + chunk4


def stock_inputs(files: Path | Mapping[str, bytes]) -> dict:
    """Read the demo's inputs from the stock files, checking each stock value.

    ``files`` is a directory of extracted files or a name -> bytes mapping
    (the combined builder's extracted disc files).

    Returns Cammy's palette, Rose's pack and Rose's own, final-opponent,
    rival, Shin Akuma and box records. Runs on every default build, so a
    stock value that differs raises ValueError (never an assert, which
    ``python -O`` removes).
    """

    def read(name: str) -> bytes:
        if isinstance(files, Mapping):
            return files[name]
        return (files / name).read_bytes()

    program, rose, bison = read("0.BIN"), read("BDMUS09.PAK"), read("BDMUS0A.PAK")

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

    expect("Rose chunk list", chunks(ROSE_XFER), list(ROSE_CHUNKS))
    expect("BDMUS09.PAK size", len(rose), 0x8800)
    layout = u32(TABLE_LAYOUTS + 4 * ROSE)
    expect("Rose layout pointer", hex(layout), hex(ROSE_LAYOUT))
    frames = tuple(u16(c.FRAMES + 8 * ROSE + 2 * k) for k in range(4))
    expect("Rose frame offsets", frames, ROSE_FRAMES)
    box = u16(c.OFFSETS + 2 * ROSE)
    expect("Rose box offset", hex(box), hex(ROSE_BOX))
    # Cammy's pack borrows Bison's (ID 0A) transfer list, so its sizes and
    # addresses must be the ones the pack layout above assumes.
    bison_list = tuple(
        (u32(c.CAMMY_XFER + 8 * k), u32(c.CAMMY_XFER + 8 * k + 4)) for k in range(4)
    )
    expect("Bison transfer list", bison_list, c.CAMMY_XFER_LIST)

    (o3, _), (o4, s4) = ROSE_CHUNKS[2], ROSE_CHUNKS[3]
    bison_o3 = chunks(c.CAMMY_XFER)[2][0]  # ID 0A's list is CAMMY_XFER.
    if (
        rose[o3 + HUMAN_BLOCK : o3 + 2 * HUMAN_BLOCK]
        != bison[bison_o3 : bison_o3 + HUMAN_BLOCK]
    ):
        raise ValueError("Rose's final block is not Bison's own block")
    memory = rose[o4 : o4 + s4]
    base = c.LAYOUT_BASE
    records = [dd.decode_layout(memory, base, layout + offset) for offset in frames]
    return {
        "palette96": program[at(CAMMY_PALETTE) : at(CAMMY_PALETTE) + 0x60],
        "rose": rose,
        "own": records[0],
        "final": records[1],
        "rival": records[2],
        "shin": records[3],
        "box": dd.decode_block(memory, base, layout + box),
    }
