"""Render the candidate 5x6 windows of Cammy's roster portrait (EXP-0042 Part 2).

usage: PYTHONPATH=. render_crop.py [--records] FILES PORTRAIT OUTDIR

FILES is the extracted default image (for Cammy's 96-byte palette), PORTRAIT
is cammy-portrait.bin (EXP-0025 capture_portrait.py output; its hash is
checked by ``portrait_cells``) and OUTDIR receives crop-c{c}r{r}.png for each
window, 4x scale, plus crop-full.png (the whole roster grid). Cells are 16x16,
4 bits a pixel, high nibble first; index 0 is transparent (drawn mid grey).

With ``--records`` it builds Cammy's pack from the default image (the same
inputs as the combined builder) and writes birdie-k1.png, birdie-k2.png,
birdie-k3.png (Birdie's stock Bison, Dhalsim and Shin Akuma records, cells
from chunk 2, colours from the chunk-3 block for that k) and cammy-k0.png
(her own record, with her block-0 colours) to OUTDIR (EXP-0043 Part 1).
"""

import hashlib
import json
import struct
import sys
import zlib
from importlib import import_module
from pathlib import Path

arcade = import_module("research.experiments.EXP-0025.build_arcade")
pack = import_module("research.experiments.EXP-0042.demo_pack")
c = import_module("research.experiments.EXP-0042.constants")
dd = import_module("research.experiments.EXP-0042.demo_data")

SCALE = 4
BACKGROUND = (96, 96, 96)


def colours(palette96: bytes) -> list[list[tuple[int, int, int]]]:
    out = []
    for bank in range(3):
        words = struct.unpack_from(">16H", palette96, 32 * bank)
        out.append(
            [(8 * (w & 31), 8 * ((w >> 5) & 31), 8 * ((w >> 10) & 31)) for w in words]
        )
    return out


def png(path: Path, width: int, height: int, rows: list[bytes]) -> None:
    def chunk(kind: bytes, body: bytes) -> bytes:
        crc = zlib.crc32(kind + body)
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", crc)

    raw = b"".join(b"\0" + row for row in rows)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def render(path: Path, cells, columns: int, rows: int, palette) -> None:
    """``cells``: (x, y, palette 0/1/2, 128 bytes) at multiples of 16."""
    width, height = 16 * columns * SCALE, 16 * rows * SCALE
    image = [[BACKGROUND] * width for _ in range(height)]
    for x, y, bank, cell in cells:
        for py in range(16):
            for px in range(16):
                nibble = cell[py * 8 + px // 2]
                index = nibble >> 4 if px % 2 == 0 else nibble & 15
                if index:
                    for dy in range(SCALE):
                        for dx in range(SCALE):
                            image[(y + py) * SCALE + dy][(x + px) * SCALE + dx] = (
                                palette[bank][index]
                            )
    png(
        path,
        width,
        height,
        [bytes(v for pixel in line for v in pixel) for line in image],
    )


def record_cells(built: bytes, address: int):
    """Cells of the layout record at ``address`` in a pack: (x, y, palette, cell).

    ``address`` is a chunk-4 bus address and the cells come from chunk 2 (cell n
    at 0x80 * n). Rows
    start at the previous row's last cell plus the row's dx, 16 pixels lower.
    """
    (_, _), (o2, _), (_, _), (o4, s4) = pack.BIRDIE_CHUNKS
    layout = dd.decode_layout(built[o4 : o4 + s4], c.LAYOUT_BASE, address)
    numbers = [first + k for first, _, extra in layout.runs for k in range(extra + 1)]
    banks = [palette for _, palette, extra in layout.runs for _ in range(extra + 1)]
    x, y, last = layout.first
    placed = [(x + pack.GRID * k, y) for k in range(last + 1)]
    for dx, last in layout.rows:
        x, y = placed[-1][0] + dx, placed[-1][1] + pack.GRID
        placed += [(x + pack.GRID * k, y) for k in range(last + 1)]
    return [
        (px, py, bank, built[o2 + pack.CELL * n : o2 + pack.CELL * (n + 1)])
        for (px, py), bank, n in zip(placed, banks, numbers, strict=True)
    ]


def render_record(path: Path, built: bytes, address: int, block: int) -> None:
    """Render a pack's layout record with the chunk-3 colours of ``block``."""
    o3 = pack.BIRDIE_CHUNKS[2][0] + pack.HUMAN_BLOCK * block
    palette = colours(built[o3 : o3 + 0x60])
    cells = record_cells(built, address)
    x0, y0 = min(x for x, *_ in cells), min(y for _, y, *_ in cells)
    cells = [(x - x0, y - y0, bank, cell) for x, y, bank, cell in cells]
    columns = max(x for x, *_ in cells) // pack.GRID + 1
    rows = max(y for _, y, *_ in cells) // pack.GRID + 1
    render(path, cells, columns, rows, palette)


def records_main(files: Path, portrait: Path, outdir: Path) -> None:
    layout = json.loads(
        (Path(arcade.__file__).with_name("cammy_portrait_layout.json")).read_text()
    )
    cropped = pack.crop(arcade.portrait_cells(portrait.read_bytes(), layout))
    stock = pack.stock_inputs(files)
    block, addresses = pack.layout_block(
        c.LAYOUT_BASE,
        pack.own_layout(cropped),
        stock["final"],
        stock["rival"],
        stock["shin"],
        stock["box"],
    )
    built = pack.build_demo_pack(
        stock["birdie"],
        b"".join(cell for *_, cell in cropped),
        stock["palette96"],
        block,
    )
    outdir.mkdir(parents=True, exist_ok=True)
    base = pack.BIRDIE_LAYOUT
    for k in (1, 2, 3):
        # Birdie's own pack: his records are in his chunk 4.
        render_record(
            outdir / f"birdie-k{k}.png",
            stock["birdie"],
            base + pack.BIRDIE_FRAMES[k],
            k,
        )
    render_record(outdir / "cammy-k0.png", built, addresses.layout, 0)
    for name in [*sorted(outdir.glob("birdie-k*.png")), outdir / "cammy-k0.png"]:
        print(hashlib.sha256(name.read_bytes()).hexdigest(), name.name)


def main() -> None:
    if sys.argv[1] == "--records":
        records_main(*(Path(a) for a in sys.argv[2:5]))
        return
    files, portrait, outdir = (Path(a) for a in sys.argv[1:4])
    layout = json.loads(
        (Path(arcade.__file__).with_name("cammy_portrait_layout.json")).read_text()
    )
    cells = arcade.portrait_cells(portrait.read_bytes(), layout)
    program = (files / "0.BIN").read_bytes()
    at = pack.CAMMY_PALETTE - 0x06008000
    palette = colours(program[at : at + 0x60])
    outdir.mkdir(parents=True, exist_ok=True)
    x0, y0 = min(x for x, *_ in cells), min(y for _, y, *_ in cells)
    everything = [
        (x - x0, y - y0, pack.BANK_PALETTE[p], cell) for x, y, p, cell in cells
    ]
    render(outdir / "crop-full.png", everything, 10, 10, palette)
    for c0 in (1, 2):
        for r0 in (0, 1):
            name = outdir / f"crop-c{c0}r{r0}.png"
            render(name, pack.crop(cells, (c0, r0)), pack.WIDTH, pack.HEIGHT, palette)
    for name in sorted(outdir.glob("crop-*.png")):
        print(hashlib.sha256(name.read_bytes()).hexdigest(), name.name)


if __name__ == "__main__":
    main()
