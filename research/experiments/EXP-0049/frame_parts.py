"""Pixels and colours of VDP1 sprite parts (CAM-016, EXP-0049).

A part is an EXP-0040 ``trace_scene.draws()`` tuple ``(kind, pmod, colr,
src, width, height, xy)``. The colour mode is ``pmod >> 3 & 7``: 0 is 4bpp
colour bank, 1 is 4bpp lookup table (16 words at VRAM ``colr * 8``), 2-4 are
8bpp colour bank (64, 128, 256 colours). Pixel 0 is transparent.
"""

import struct

Part = tuple[int, int, int, int, int, int, tuple]

BANK_MASK = {0: 0x7F0, 2: 0x7C0, 3: 0x780, 4: 0x700}
BODY = range(8, 13)  # indices 8-C: leotard, beret, leg marks


def walk(vram: bytes) -> list[tuple[int, int]]:
    """(VRAM address, control word) of each command ``draws()`` returns, in its
    order (the same list walk), so callers can read the flip bits (ctrl 4-5)."""
    address, stack, found = 0, [], []
    for _ in range(4096):
        ctrl = struct.unpack_from(">H", vram, address)[0]
        if ctrl & 0x8000:
            break
        jump = (ctrl >> 12) & 7
        if not jump & 4 and ctrl & 0xF < 4:
            found.append((address, ctrl))
        link = struct.unpack_from(">H", vram, address + 2)[0] * 8
        if jump & 3 == 0:
            address += 32
        elif jump & 3 == 1:
            address = link
        elif jump & 3 == 2:
            stack.append(address + 32)
            address = link
        else:
            address = stack.pop()
    return found


def mode(part: Part) -> int:
    return part[1] >> 3 & 7


def pixels(vram: bytes, part: Part) -> list[int]:
    _kind, _pmod, _colr, src, width, height, _xy = part
    m = mode(part)
    if m in (0, 1):
        data = vram[src : src + width * height // 2]
        return [b >> s & 15 for b in data for s in (4, 0)]
    if m in (2, 3, 4):
        return list(vram[src : src + width * height])
    raise ValueError(f"colour mode {m} is not supported")


def bank_of(part: Part) -> int:
    return -1 if mode(part) == 1 else part[2] & BANK_MASK[mode(part)]


def colours(vram: bytes, part: Part) -> list[int | None]:
    """The CRAM colour number of each pixel (None: transparent or RGB)."""
    if mode(part) == 1:
        at = part[2] * 8
        table = struct.unpack(">16H", vram[at : at + 32])
        lut = [None if t & 0x8000 else t & 0x7FF for t in table]
        return [None if p == 0 else lut[p] for p in pixels(vram, part)]
    base = bank_of(part)
    return [None if p == 0 else base + p for p in pixels(vram, part)]


def census(vram: bytes, parts: list[Part], bank: int) -> list[dict]:
    """Each part with a pixel in ``bank``: its body (8-C) pixel count and rows."""
    out = []
    for index, part in enumerate(parts):
        if mode(part) not in (0, 1, 2, 3, 4):
            continue
        cols = colours(vram, part)
        if not any(c is not None and bank <= c < bank + 16 for c in cols):
            continue
        width = part[4]
        body = [i for i, c in enumerate(cols) if c is not None and c - bank in BODY]
        out.append(
            {
                "index": index,
                "src": part[3],
                "size": (width, part[5]),
                "mode": mode(part),
                "colr": part[2],
                "body": len(body),
                "rows": (body[0] // width, body[-1] // width) if body else None,
            }
        )
    return out


def render(
    vram: bytes,
    parts: list[Part],
    cram: list[int],
    size: tuple[int, int],
    offset: tuple[int, int] = (0, 0),
    flips: list[int] | None = None,
) -> bytes:
    """RGB24 image of the parts on black, each at ``xy + offset`` (no scaling).
    ``flips[n]``: part n's ctrl bits 4-5 (1 = horizontal, 2 = vertical)."""
    width, height = size
    rgb = bytearray(width * height * 3)
    for n, part in enumerate(parts):
        w, h = part[4], part[5]
        flip = flips[n] if flips else 0
        for i, c in enumerate(colours(vram, part)):
            dx, dy = i % w, i // w
            dx = w - 1 - dx if flip & 1 else dx
            dy = h - 1 - dy if flip & 2 else dy
            x = part[6][0] + offset[0] + dx
            y = part[6][1] + offset[1] + dy
            if c is None or not (0 <= x < width and 0 <= y < height):
                continue
            word = cram[c]
            at = (y * width + x) * 3
            rgb[at : at + 3] = bytes((word >> s & 31) << 3 for s in (0, 5, 10))
    return bytes(rgb)


def body_map(
    vram: bytes, parts: list[Part], bank: int, flips: list[int] | None = None
) -> dict[tuple[int, int], int]:
    """Screen pixel -> index (in ``parts``) of the part that draws a body (8-C)
    colour of ``bank`` there; a later part overwrites an earlier one."""
    out = {}
    for n, part in enumerate(parts):
        w, h = part[4], part[5]
        flip = flips[n] if flips else 0
        for i, c in enumerate(colours(vram, part)):
            if c is None or c - bank not in BODY:
                continue
            dx, dy = i % w, i // w
            dx = w - 1 - dx if flip & 1 else dx
            dy = h - 1 - dy if flip & 2 else dy
            out[(part[6][0] + dx, part[6][1] + dy)] = n
    return out


def components(points: set[tuple[int, int]]) -> list[set[tuple[int, int]]]:
    """4-connected components."""
    left, out = set(points), []
    while left:
        stack, comp = [left.pop()], set()
        while stack:
            x, y = stack.pop()
            comp.add((x, y))
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in left:
                    left.remove(q)
                    stack.append(q)
        out.append(comp)
    return out


def tiles_of(owners: dict[tuple[int, int], int], pixels: set) -> set[int]:
    return {owners[p] for p in pixels}


def mixed_tiles(owners: dict[tuple[int, int], int], beret: set) -> set[int]:
    """Tiles that draw beret pixels and also other body (8-C) pixels."""
    tiles = tiles_of(owners, beret)
    return {owners[p] for p in owners if p not in beret and owners[p] in tiles}


def banks_used(vram: bytes, parts: list[Part]) -> set[int]:
    """16-colour CRAM banks (colour number & 0x7F0) any opaque pixel uses."""
    out = set()
    for part in parts:
        if mode(part) in (0, 1, 2, 3, 4):
            out |= {c & 0x7F0 for c in colours(vram, part) if c is not None}
    return out
