"""Build curated web showcase screenshots and 12-costume Cammy sprites.

Reads verified local evidence captures and the EXP-0097 release files, writing
PNG-optimized assets and palette metadata into ``site/media/``.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import struct
import subprocess
import zlib
from collections.abc import Sequence
from importlib import import_module
from pathlib import Path
from typing import Any

from tools.disc import iso9660

ROOT = Path(__file__).resolve().parents[2]
SITE_MEDIA = ROOT / "site" / "media"
SHOTS_DIR = SITE_MEDIA / "shots"
MODELS_DIR = SITE_MEDIA / "models"
ART_DIR = SITE_MEDIA / "art"
STOCK_TRACK1 = (
    ROOT
    / "local/disc_images/saturn_gold_us"
    / "Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
)
FALLBACK_TRACK1 = (
    ROOT
    / "local/Alpha2GoldUltimate-Saturn-2026-12-07-windows-test/source"
    / "Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
)
STOCK_TRACK1_SIZE = 472_573_248
TRACK1_FILES_JSON = ROOT / "local/evidence/EXP-0003/track1-files.json"

# Offset of the 310x212 1x logo crop inside the 352x224 Saturn framebuffer.
LOGO_OFFSET_X = 28
LOGO_OFFSET_Y = 8
# Foreground Capcom copyright colors (rows y >= 191); zero overlap with 0x76F badge.
COPYRIGHT_RGB: frozenset[tuple[int, int, int]] = frozenset(
    {
        (0, 0, 0),
        (64, 16, 48),
        (240, 80, 0),
        (240, 112, 16),
        (240, 144, 48),
        (240, 176, 96),
        (240, 208, 112),
        (240, 240, 144),
    }
)


def _require_pil() -> Any:
    from PIL import Image  # type: ignore[import-not-found]

    return Image


def _rgb_mednafen(word: int) -> tuple[int, int, int]:
    return (
        (word & 31) << 3,
        ((word >> 5) & 31) << 3,
        ((word >> 10) & 31) << 3,
    )


def _paeth_predictor(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _read_png_rgba(
    path: Path,
) -> tuple[int, int, list[list[tuple[int, int, int, int]]]]:
    """Decode an 8-bit RGB, RGBA, or indexed PNG into RGBA pixel rows."""
    raw = path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a valid PNG")
    pos = 8
    width = height = bit_depth = color_type = 0
    idat = bytearray()
    plte: list[tuple[int, int, int]] = []
    trns: list[int] = []
    while pos < len(raw):
        length, ctype = struct.unpack(">I4s", raw[pos : pos + 8])
        chunk = raw[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"PLTE":
            plte = [
                (chunk[i], chunk[i + 1], chunk[i + 2]) for i in range(0, len(chunk), 3)
            ]
        elif ctype == b"tRNS":
            trns = list(chunk)
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break
    if bit_depth != 8 or color_type not in (2, 3, 6):
        raise ValueError(
            f"Unsupported PNG format in {path}: bit_depth={bit_depth}, "
            f"color_type={color_type}"
        )
    bpp = 4 if color_type == 6 else (3 if color_type == 2 else 1)
    decompressed = zlib.decompress(bytes(idat))
    stride = 1 + width * bpp
    prev = bytearray(width * bpp)
    rows: list[list[tuple[int, int, int, int]]] = []
    for y in range(height):
        start = y * stride
        ftype = decompressed[start]
        row = bytearray(decompressed[start + 1 : start + stride])
        for i in range(len(row)):
            a = row[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ftype == 1:
                row[i] = (row[i] + a) & 255
            elif ftype == 2:
                row[i] = (row[i] + b) & 255
            elif ftype == 3:
                row[i] = (row[i] + ((a + b) >> 1)) & 255
            elif ftype == 4:
                row[i] = (row[i] + _paeth_predictor(a, b, c)) & 255
            elif ftype != 0:
                raise ValueError(f"Unsupported PNG filter {ftype} in {path}")
        prev = row
        if color_type == 6:
            rows.append(
                [
                    (row[x * 4], row[x * 4 + 1], row[x * 4 + 2], row[x * 4 + 3])
                    for x in range(width)
                ]
            )
        elif color_type == 2:
            rows.append(
                [
                    (row[x * 3], row[x * 3 + 1], row[x * 3 + 2], 255)
                    for x in range(width)
                ]
            )
        else:
            rows.append(
                [
                    (
                        plte[row[x]][0],
                        plte[row[x]][1],
                        plte[row[x]][2],
                        trns[row[x]] if row[x] < len(trns) else 255,
                    )
                    for x in range(width)
                ]
            )
    return width, height, rows


def _png_chunk(ctype: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)


def _write_png(
    path: Path,
    width: int,
    height: int,
    rows: Sequence[bytes],
    color_type: int,
) -> None:
    """Write an 8-bit RGB (color_type=2) or RGBA (color_type=6) PNG with filtering."""
    bpp = 4 if color_type == 6 else 3
    row_len = width * bpp
    filtered = bytearray()
    prev = bytes(row_len)
    for row in rows:
        if len(row) != row_len:
            raise ValueError(f"Expected row length {row_len}, got {len(row)}")
        candidates: list[tuple[int, int, bytes]] = []
        # Filter 0: None
        f0 = row
        candidates.append((sum(min(v, 256 - v) for v in f0), 0, f0))
        # Filter 1: Sub
        f1 = bytes(
            (row[i] - (row[i - bpp] if i >= bpp else 0)) & 255 for i in range(row_len)
        )
        candidates.append((sum(min(v, 256 - v) for v in f1), 1, f1))
        # Filter 2: Up
        f2 = bytes((row[i] - prev[i]) & 255 for i in range(row_len))
        candidates.append((sum(min(v, 256 - v) for v in f2), 2, f2))
        # Filter 4: Paeth
        f4 = bytes(
            (
                row[i]
                - _paeth_predictor(
                    row[i - bpp] if i >= bpp else 0,
                    prev[i],
                    prev[i - bpp] if i >= bpp else 0,
                )
            )
            & 255
            for i in range(row_len)
        )
        candidates.append((sum(min(v, 256 - v) for v in f4), 4, f4))
        _, best_type, best_bytes = min(candidates, key=lambda item: item[0])
        filtered.append(best_type)
        filtered.extend(best_bytes)
        prev = row

    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    idat = zlib.compress(bytes(filtered), level=9)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def _load_exp_module(name: str, rel_path: str) -> Any:
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load module from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _find_track1(track1_path: Path | None) -> Path | None:
    if track1_path is not None:
        return track1_path if track1_path.exists() else None
    for candidate in (STOCK_TRACK1, FALLBACK_TRACK1):
        if candidate.exists():
            return candidate
    return None


def _extract_iso_files(track1: Path, names: Sequence[str]) -> dict[str, bytes]:
    size = track1.stat().st_size
    if size != STOCK_TRACK1_SIZE:
        raise ValueError(
            f"Unexpected Track 1 size for {track1}: "
            f"{size} (expected {STOCK_TRACK1_SIZE})"
        )
    out: dict[str, bytes] = {}
    with track1.open("rb") as fh:
        tr = iso9660.Track(fh, size)
        pvd = iso9660.primary_volume(tr)
        root_lsn = int(str(pvd["root_lsn"]))
        root_size = int(str(pvd["root_size"]))
        entries = {
            entry.path.split(";", 1)[0]: entry
            for entry in iso9660.walk(tr, root_lsn, root_size)
            if not entry.is_dir
        }
        for name in names:
            if name not in entries:
                raise FileNotFoundError(f"{name} not found in {track1}")
            entry = entries[name]
            out[name] = tr.read(entry.lsn, entry.size_bytes)
    return out


def _read_stock_file(target_name: str) -> bytes:
    inv = json.loads(TRACK1_FILES_JSON.read_text(encoding="utf-8"))
    for entry in inv["files"]:
        clean = str(entry["path"]).split(";", 1)[0].lstrip("/")
        if clean == target_name:
            lsn = int(entry["lsn"])
            size = int(entry["size_bytes"])
            sectors = (size + 2047) // 2048
            buf = bytearray()
            with STOCK_TRACK1.open("rb") as fh:
                for i in range(sectors):
                    fh.seek((lsn + i) * 2352 + 16)
                    buf.extend(fh.read(2048))
            return bytes(buf[:size])
    raise FileNotFoundError(f"{target_name} not found in {TRACK1_FILES_JSON}")


# Exact curated evidence PNGs (native 352x224 Saturn framebuffer).
CURATED_SHOTS: dict[str, Path] = {
    "mode-select-4mb.png": ROOT / "local/evidence/EXP-0097/drama-extram4/menu.png",
    "mode-select-no4mb.png": ROOT / "local/evidence/EXP-0097/drama-none/before.png",
    "dramatic-ryu-bison.png": ROOT / "local/evidence/EXP-0097/drama-extram4/fight.png",
    "dramatic-ryu-ken-sakura.png": ROOT / "local/evidence/EXP-0105/u3/t08.png",
    "dramatic-submenu.png": ROOT / "local/evidence/EXP-0160/default/submenu-gosolo.png",
    "go-solo-fight.png": ROOT / "local/evidence/EXP-0168/p4-gosolo/gosolo-fight.png",
    "survival-submenu.png": ROOT / "local/evidence/EXP-0161/solo/menu-choice.png",
    "dramatic-survival-fight.png": ROOT
    / "local/evidence/EXP-0157/cart-4mb/mixed-fight2.png",
    "dramatic-opening-line.png": ROOT / "local/evidence/EXP-0105/tk1/tk0.png",
    "dramatic-pick-partner.png": ROOT / "local/evidence/EXP-0101/cams/pick1-cammy.png",
    "select-classic-cammy.png": ROOT / "local/evidence/EXP-0101/cams/pick0-classic.png",
    "vs-cammy-bison.png": ROOT
    / "local/evidence/EXP-0097/classic-extram4/clear-f029248.png",
    "world-map-classic.png": ROOT
    / "local/evidence/EXP-0097/classic-extram4/clear-f028408.png",
    "options-gen-music.png": ROOT
    / "local/evidence/EXP-0097/routes-extram4/route-07.png",
    "demo-dhalsim.png": ROOT
    / "local/evidence/EXP-0086/demo-face1-classic-c-none/demo-demo1.png",
    "demo-bison.png": ROOT
    / "local/evidence/EXP-0097/classic-extram4/clear-f029728.png",
    "demo-shin-akuma.png": ROOT
    / "local/evidence/EXP-0097/classic-extram4/clear-f026185.png",
    "winner-cammy.png": ROOT
    / "local/evidence/EXP-0086/winner-face1-classic-c-none/winner-01.png",
    "ending-alpha-1.png": ROOT
    / "local/evidence/EXP-0083/cammy-extram4/clear-f032619.png",
    "ending-alpha-2.png": ROOT
    / "local/evidence/EXP-0083/cammy-extram4/clear-f032979.png",
    "ending-alpha-3.png": ROOT
    / "local/evidence/EXP-0083/cammy-extram4/clear-f033579.png",
    "ending-alpha-4.png": ROOT
    / "local/evidence/EXP-0083/cammy-extram4/clear-f034359.png",
    "ending-classic-1.png": ROOT
    / "local/evidence/EXP-0083/classic-extram4/clear-f032649.png",
    "ending-classic-2.png": ROOT
    / "local/evidence/EXP-0083/classic-extram4/clear-f033069.png",
    "ending-classic-3.png": ROOT
    / "local/evidence/EXP-0083/classic-extram4/clear-f033669.png",
    "ending-classic-4.png": ROOT
    / "local/evidence/EXP-0083/classic-extram4/clear-f034449.png",
}

BUTTON_ORDER: tuple[tuple[int, str], ...] = (
    (0, "X"),
    (1, "A"),
    (2, "Y"),
    (3, "B"),
    (4, "Z"),
    (5, "C"),
)

REGULAR_META: dict[int, tuple[str, str]] = {
    0: ("Light Blue", "Stock Saturn Punch / Alpha 3 #3 / XvSF Punch"),
    1: ("Lime Green", "Stock Saturn Kick / Alpha 3 #2 / XvSF Kick"),
    2: ("Dark Green", "Street Fighter Alpha 3 (CPS-2 sz3.09c)"),
    3: ("Deep Blue", "Street Fighter Alpha 3 (CPS-2 sz3.09c)"),
    4: ("Pink-Red", "Street Fighter Alpha 3 (CPS-2 sz3.09c)"),
    5: ("Purple", "Street Fighter Alpha 3 (CPS-2 sz3.09c)"),
}

CLASSIC_META: dict[int, tuple[str, str]] = {
    0: ("Green · Red Beret", "Super Street Fighter II (CPS-2 ssfe.04 #1)"),
    1: ("White · Pink Beret", "Super Street Fighter II (CPS-2 ssfe.04 #2)"),
    2: ("Pink · Rose Beret", "Super Street Fighter II (CPS-2 ssfe.04 #3)"),
    3: ("Silver · Orange Beret", "Super Street Fighter II (CPS-2 ssfe.04 #4)"),
    4: ("Blue · Red Beret", "Super Street Fighter II (CPS-2 ssfe.04 #5)"),
    5: ("Grey · Red Beret", "Super Street Fighter II (CPS-2 ssfe.04 #6)"),
}

SPRITE_SCALE = 3
SPRITE_PAD = 4


def _hex(word: int, rgb888: Any) -> str:
    r, g, b = rgb888(word)
    return f"#{r:02x}{g:02x}{b:02x}"


def _build_shots() -> None:
    image_mod = _require_pil()
    if SHOTS_DIR.exists():
        shutil.rmtree(SHOTS_DIR)
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    for out_name, src in CURATED_SHOTS.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing curated shot source: {src}")
        img = image_mod.open(src).convert("RGB")
        dst = SHOTS_DIR / out_name
        img.save(dst, format="PNG", optimize=True)
        sz = dst.stat().st_size
        print(f"shot  {dst.relative_to(ROOT)} ({img.width}x{img.height}, {sz} B)")


# Exact Saturn RGB555 words from EXP-0047/design_hooks.py & EXP-0086/fight_colours.py.
SUIT: tuple[int, ...] = (0xC735, 0xB2B1, 0xA22C, 0x9188, 0x8108)
BERET: tuple[int, ...] = (0x801F, 0x801A, 0x8015, 0x8010, 0x800A)
BERET_STEPS: tuple[float, ...] = tuple((w & 31) / 31 for w in BERET)

REGULAR_PALETTES: dict[int, tuple[int, ...]] = {
    2: (0xBAEA, 0xA226, 0x9944, 0x8902, 0x8080, 0x80DF),
    3: (0xFE60, 0xED80, 0xD500, 0xB8C0, 0xA880, 0x815F),
    4: (0xD5DF, 0xB91B, 0xA899, 0xA053, 0x900E, 0xED1F),
    5: (0xFDD7, 0xED53, 0xDD0E, 0xC4CA, 0xB086, 0xDC1F),
}

CLASSIC_PALETTES: dict[int, tuple[int, ...]] = {
    0: (*SUIT, 0x815E),
    1: (0xFFFF, 0xEF79, 0xDEAE, 0xD5CE, 0xA8C6, 0xD5DD),
    2: (0xE6BF, 0xD63D, 0xCD9B, 0xB897, 0x9811, 0xB15F),
    3: (0xEF75, 0xDEF3, 0xC631, 0xB18E, 0xA10C, 0x823D),
    4: (0xF72E, 0xEEA8, 0xDE26, 0xCD82, 0xC540, 0x801F),
    5: (0xDEF7, 0xCE73, 0xB9CE, 0xA94A, 0x98C6, 0x801F),
}


def _beret_ramp(choice: int) -> tuple[int, ...]:
    if choice == 0:
        return BERET
    word = CLASSIC_PALETTES[choice][5]
    parts = [word >> shift & 31 for shift in (0, 5, 10)]
    return tuple(
        0x8000 | sum(round(p * step) << (5 * i) for i, p in enumerate(parts))
        for step in BERET_STEPS
    )


def _build_models() -> None:
    image_mod = _require_pil()
    mock: Any = import_module("research.experiments.EXP-0049.mockup")
    pal: Any = mock.pal
    sc: Any = mock.sc

    if MODELS_DIR.exists():
        shutil.rmtree(MODELS_DIR)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    # Load untouched stock Cammy files (12 palettes overlaid onto her base pose).
    z_bytes = _read_stock_file("PL1E0.Z")
    cha_bytes = _read_stock_file("PL1E_CHA.BIN")
    z, _cha, tiles, frames = sc.from_bytes(z_bytes, cha_bytes)
    frame = next(f for f in frames if f[0] == mock.POSES["idle"])
    pix, _ = sc.frame_pixels(z, tiles, frame)
    beret_pixels: set[tuple[int, int]] = sc.beret(pix)

    # Compute tight shared bounding box across the pose so button swaps never shift.
    min_x = min(x for x, _ in pix)
    max_x = max(x for x, _ in pix)
    min_y = min(y for _, y in pix)
    max_y = max(y for _, y in pix)
    base_w = (max_x - min_x + 1) + SPRITE_PAD * 2
    base_h = (max_y - min_y + 1) + SPRITE_PAD * 2

    stock_punch = list(pal.words(z[mock.BODY_OFFSET : mock.BODY_OFFSET + 32]))
    stock_kick = list(pal.words(z[0x5C8C : 0x5C8C + 32]))

    manifest: dict[str, list[dict[str, Any]]] = {"regular": [], "classic": []}

    for group in ("regular", "classic"):
        for choice, button in BUTTON_ORDER:
            if group == "regular":
                if choice == 0:
                    bank = list(stock_punch)
                elif choice == 1:
                    bank = list(stock_kick)
                else:
                    bank = (
                        stock_punch[:8]
                        + list(REGULAR_PALETTES[choice])
                        + stock_punch[14:]
                    )
                ramp: tuple[int, ...] | None = None
                label, source = REGULAR_META[choice]
                swatches = [_hex(bank[i], pal.rgb888) for i in (8, 9, 10, 12, 13)]
            else:
                bank = (
                    stock_punch[:8] + list(CLASSIC_PALETTES[choice]) + stock_punch[14:]
                )
                ramp = _beret_ramp(choice)
                label, source = CLASSIC_META[choice]
                swatches = [
                    _hex(bank[8], pal.rgb888),
                    _hex(bank[10], pal.rgb888),
                    _hex(ramp[0], pal.rgb888),
                    _hex(ramp[2], pal.rgb888),
                ]

            canvas = image_mod.new("RGBA", (base_w, base_h), (0, 0, 0, 0))
            px = canvas.load()
            assert px is not None
            for (x, y), idx in pix.items():
                if idx == 0:
                    continue
                if ramp is not None and (x, y) in beret_pixels and 8 <= idx <= 12:
                    word = ramp[idx - 8]
                else:
                    word = bank[idx]
                r, g, b = pal.rgb888(word)
                px[x - min_x + SPRITE_PAD, y - min_y + SPRITE_PAD] = (r, g, b, 255)

            scaled = canvas.resize(
                (base_w * SPRITE_SCALE, base_h * SPRITE_SCALE),
                resample=image_mod.Resampling.NEAREST,
            )
            fname = f"{group}-{button.lower()}.png"
            dst = MODELS_DIR / fname
            scaled.save(dst, format="PNG", optimize=True)
            rel = dst.relative_to(ROOT)
            sz = dst.stat().st_size
            print(f"model {rel} ({scaled.width}x{scaled.height}, {sz} B)")

            manifest[group].append(
                {
                    "button": button,
                    "choice": choice,
                    "label": label,
                    "source": source,
                    "image": f"media/models/{fname}",
                    "swatches": swatches,
                }
            )

    manifest_path = MODELS_DIR / "palettes.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"meta  {manifest_path.relative_to(ROOT)}")


def _build_art() -> None:
    """Extract real Saturn UI art: title logo, Stage Select tile, ALPHA tile."""
    from collections import Counter

    image_mod = _require_pil()
    if ART_DIR.exists():
        shutil.rmtree(ART_DIR)
    ART_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Stage Select marbled cobalt VDP2 tile (exact 32x32 seamless period).
    stage_src = image_mod.open(
        ROOT / "local/evidence/EXP-0097/routes-extram4/route-04.png"
    ).convert("RGB")
    tile_32 = stage_src.crop((8, 16, 40, 48))
    tile_64 = tile_32.resize((64, 64), resample=image_mod.Resampling.NEAREST)
    dst_tile = ART_DIR / "bg-stage-tile.png"
    tile_64.save(dst_tile, format="PNG", optimize=True)
    print(f"art   {dst_tile.relative_to(ROOT)} ({tile_64.width}x{tile_64.height})")

    # 2. Sky-blue ALPHA watermark VDP2 tile (exact 128x64 seamless period, 9 colours).
    title_white = image_mod.open(
        ROOT / "local/evidence/EXP-0097/bison-none/attract-f047992.png"
    ).convert("RGB")
    title_bg = image_mod.open(
        ROOT / "local/evidence/EXP-0097/bison-none/attract-f048052.png"
    ).convert("RGB")
    mode_bg = image_mod.open(
        ROOT / "local/evidence/EXP-0097/routes-extram4/route-02.png"
    ).convert("RGB")
    tw, th = title_bg.size

    sky_pal: set[tuple[int, int, int]] = {
        (56, 176, 248),
        (72, 184, 240),
        (96, 192, 224),
        (112, 200, 216),
        (136, 208, 208),
        (152, 216, 192),
        (176, 224, 184),
        (192, 232, 168),
        (216, 240, 160),
    }

    # Align mode-select sky tile against title_bg using pixels inside sky_pal.
    best_dx, best_dy, best_score = 0, 0, -1
    for dy in range(64):
        for dx in range(0, 128, 2):
            score = 0
            for y in range(16, 56, 4):
                for x in range(0, 64, 4):
                    c1 = title_bg.getpixel((x, y))
                    c2 = mode_bg.getpixel(((x + dx) % 128, 16 + ((y - 16 + dy) % 64)))
                    if c1 == c2 and c1 in sky_pal:
                        score += 1
            if score > best_score:
                best_dx, best_dy, best_score = dx, dy, score

    votes: list[list[Counter[tuple[int, int, int]]]] = [
        [Counter() for _ in range(128)] for _ in range(64)
    ]
    wp = title_white.load()
    bp = title_bg.load()
    mp = mode_bg.load()
    assert wp is not None and bp is not None and mp is not None

    for y in range(16, th - 16):
        for x in range(tw):
            wr, wg, wb = wp[x, y]
            bc = bp[x, y]
            if wr >= 248 and wg >= 248 and wb >= 248 and bc in sky_pal:
                votes[y % 64][x % 128][bc] += 1
            mc = mp[x, y]
            if mc in sky_pal:
                # Re-project mode_bg coordinates onto title_bg tile phase.
                ty = (y - best_dy) % 64
                tx = (x - best_dx) % 128
                votes[ty][tx][mc] += 1

    # Also check exact horizontal + vertical neighbors for any rare missing pixel.
    alpha_tile = image_mod.new("RGB", (128, 64), (56, 176, 248))
    ap = alpha_tile.load()
    assert ap is not None
    missing = 0
    for y in range(64):
        for x in range(128):
            c = votes[y][x]
            if c:
                ap[x, y] = c.most_common(1)[0][0]
            else:
                missing += 1
    alpha_out = alpha_tile.resize((256, 128), resample=image_mod.Resampling.NEAREST)
    dst_alpha = ART_DIR / "bg-alpha-tile.png"
    alpha_out.save(dst_alpha, format="PNG", optimize=True)
    print(f"art   {dst_alpha.relative_to(ROOT)} (256x128, missing={missing})")

    # 3. Transparent STREET FIGHTER ALPHA 2 GOLD title logo (keeping copyright intact).
    logo_rgba = title_white.convert("RGBA")
    lp = logo_rgba.load()
    assert lp is not None

    # The same logo over two backdrops: where the picture changes, it is backdrop.
    # This also clears the gaps enclosed by letters, which a fill from the edge misses.
    # Rows 0-9 and the last ten are overscan.
    behind = title_bg.load()
    assert behind is not None
    for y in range(th):
        for x in range(tw):
            if y < 10 or y >= th - 10 or lp[x, y][:3] != behind[x, y]:
                lp[x, y] = (0, 0, 0, 0)

    bbox = logo_rgba.getbbox()
    assert bbox is not None
    x0, y0, x1, y1 = bbox
    pad = 4
    cropped = logo_rgba.crop(
        (max(0, x0 - pad), max(0, y0 - pad), min(tw, x1 + pad), min(th, y1 + pad))
    )
    logo_2x = cropped.resize(
        (cropped.width * 2, cropped.height * 2), resample=image_mod.Resampling.NEAREST
    )
    dst_logo = ART_DIR / "logo-sfa2g.png"
    logo_2x.save(dst_logo, format="PNG", optimize=True)
    sz = dst_logo.stat().st_size
    rel = dst_logo.relative_to(ROOT)
    print(f"art   {rel} ({logo_2x.width}x{logo_2x.height}, {sz} B)")


def _apply_ultimate_logo(opening_z: bytes, opening_bin: bytes) -> None:
    ult = _load_exp_module(
        "exp0124_ultimate", "research/experiments/EXP-0124/ultimate.py"
    )
    logo_path = ART_DIR / "logo-sfa2g.png"
    w, h, rows_2x = _read_png_rgba(logo_path)
    if w != 620 or h != 424:
        raise ValueError(f"Expected 620x424 logo-sfa2g.png, got {w}x{h}")
    w1, h1 = w // 2, h // 2
    grid = [[rows_2x[y * 2][x * 2] for x in range(w1)] for y in range(h1)]

    # Save foreground Capcom copyright pixels before rebuilding the badge region.
    copyright_fg: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for sy in range(191, LOGO_OFFSET_Y + h1):
        ly = sy - LOGO_OFFSET_Y
        for lx in range(w1):
            px = grid[ly][lx]
            if px[3] == 255 and px[:3] in COPYRIGHT_RGB:
                copyright_fg[lx, ly] = px

    badge, behind = ult.art()
    scroll_x, scroll_y = ult.SCROLL

    def _stock_word(sx: int, sy: int) -> int:
        vx, vy = sx + scroll_x, sy + scroll_y
        at = ult.name_at(vx // 8, vy // 8)
        pal_word = struct.unpack_from(">H", opening_z, at)[0] & 0x7F
        if pal_word not in ult.PALETTES:
            return 0
        words: list[int] = ult.cell_words(opening_z, opening_bin, at)
        return int(words[(vy % 8) * 8 + (vx % 8)])

    # Rebuild the occluded logo circle rim and "2" bars behind the stock GOLD badge.
    for (sx, sy), what in behind.items():
        lx, ly = sx - LOGO_OFFSET_X, sy - LOGO_OFFSET_Y
        if not (0 <= lx < w1 and 0 <= ly < h1):
            continue
        if what == "M":
            word = _stock_word(int(ult.MIRROR) - sx, sy)
            if word == 0:
                grid[ly][lx] = (0, 0, 0, 0)
                continue
            if word == ult.RED:
                word = ult.BLACK if sy >= 184 else ult.WHITE
        else:
            word = ult.RED if what == "R" else ult.WHITE
        grid[ly][lx] = (*_rgb_mednafen(word), 255)

    # Composite the new ULTIMATE badge sprites in palette 0x76F.
    for (sx, sy), hex_c in badge.items():
        lx, ly = sx - LOGO_OFFSET_X, sy - LOGO_OFFSET_Y
        if not (0 <= lx < w1 and 0 <= ly < h1):
            continue
        word = ult.WORDS[int(hex_c, 16)]
        grid[ly][lx] = (*_rgb_mednafen(word), 255)

    # Restore foreground Capcom copyright text on top to match VDP2 priority.
    for (lx, ly), px in copyright_fg.items():
        grid[ly][lx] = px

    out_rows: list[bytes] = []
    for y in range(h1):
        buf = bytearray()
        for px in grid[y]:
            buf.extend(px)
            buf.extend(px)
        row_bytes = bytes(buf)
        out_rows.append(row_bytes)
        out_rows.append(row_bytes)

    _write_png(logo_path, w, h, out_rows, color_type=6)
    print(
        f"art   {logo_path.relative_to(ROOT)} ({w}x{h}, {logo_path.stat().st_size} B)"
    )


def _render_loading_ultimate(
    dot_bytes: bytes,
    map_bytes: bytes,
    col_bytes: bytes,
) -> None:
    ld = _load_exp_module("exp0125_loading", "research/experiments/EXP-0125/loading.py")
    built = ld.build({ld.DOTS: dot_bytes, ld.NAMES: map_bytes})
    palette = [_rgb_mednafen(w) for w in struct.unpack(">32H", col_bytes)]
    names = struct.unpack(">2048I", built[ld.NAMES])
    dots: bytes = built[ld.DOTS]

    width, height = 352, 240
    top_pad = 8
    black_row = bytes(width * 3)
    rows: list[bytes] = [black_row] * top_pad
    screen = [bytearray(width * 3) for _ in range(224)]
    for at, name in enumerate(names):
        cell_x = (at % int(ld.WIDTH)) * 8
        cell_y = (at // int(ld.WIDTH)) * 8
        if cell_x >= width or cell_y >= 224:
            continue
        pal_off = (name >> 12) & 16
        pixels: list[int] = ld.cell(dots, name)
        for i, color_idx in enumerate(pixels):
            x = cell_x + (i % 8)
            y = cell_y + (i // 8)
            if x < width and y < 224:
                r, g, b = palette[color_idx + pal_off]
                off = x * 3
                screen[y][off] = r
                screen[y][off + 1] = g
                screen[y][off + 2] = b
    rows.extend(bytes(r) for r in screen)
    rows.extend([black_row] * (height - top_pad - 224))

    dst = SHOTS_DIR / "loading-ultimate.png"
    _write_png(dst, width, height, rows, color_type=2)
    print(f"shot  {dst.relative_to(ROOT)} ({width}x{height}, {dst.stat().st_size} B)")


def build_ultimate_branding(track1_path: Path | None = None) -> None:
    """Update the title emblem and render the Ultimate NOW LOADING shot."""
    resolved = _find_track1(track1_path)
    if resolved is None:
        raise FileNotFoundError(
            "Untouched Saturn Gold USA Disc 2 Track 1 not found; pass --track1"
        )
    files = _extract_iso_files(
        resolved,
        ("OPENING.Z", "OPENING.BIN", "NOWLOAD.DOT", "NOWLOAD.MAP", "NOWLOAD.COL"),
    )
    _apply_ultimate_logo(files["OPENING.Z"], files["OPENING.BIN"])
    _render_loading_ultimate(
        files["NOWLOAD.DOT"],
        files["NOWLOAD.MAP"],
        files["NOWLOAD.COL"],
    )


# In the order of the ending. The tune and pictures are the project's own.
LINN_PICTURES = ("01D2", "02F", "03D2", "04DB3-D")


def _build_linn() -> None:
    """Write web copies of Linn's ending pictures and its tune."""
    image_mod = _require_pil()
    source, out = ROOT / "assets/linn_ending", SITE_MEDIA / "linn"
    out.mkdir(parents=True, exist_ok=True)
    for number, name in enumerate(LINN_PICTURES, 1):
        img = image_mod.open(source / "masters" / f"{name}.png").convert("RGB")
        small = img.resize((880, 513), image_mod.Resampling.LANCZOS)
        small.save(out / f"ending-{number}.jpg", quality=86, optimize=True)
    subprocess.run(
        [
            *("ffmpeg", "-v", "error", "-y"),
            *("-i", str(source / "music/across_the_gate.wav"), "-map_metadata", "-1"),
            *("-b:a", "160k", str(out / "across-the-gate.mp3")),
        ],
        check=True,
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build site showcase media assets.")
    parser.add_argument(
        "--branding-only",
        action="store_true",
        help="Only rebuild the Ultimate title emblem and loading screen shot.",
    )
    parser.add_argument(
        "--linn-only",
        action="store_true",
        help="Only rebuild the pictures and tune of Linn's ending.",
    )
    parser.add_argument(
        "--track1",
        type=Path,
        default=None,
        help="Path to untouched USA Disc 2 Track 1 BIN (read-only).",
    )
    args = parser.parse_args(argv)
    if args.branding_only:
        build_ultimate_branding(args.track1)
        return
    if args.linn_only:
        _build_linn()
        return
    _build_shots()
    _build_linn()
    _build_models()
    _build_art()
    if _find_track1(args.track1) is not None:
        build_ultimate_branding(args.track1)


if __name__ == "__main__":
    main()
