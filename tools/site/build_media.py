"""Build curated web showcase screenshots and 12-costume Cammy sprites.

Reads verified local evidence captures and the EXP-0097 release files, writing
PNG-optimized assets and palette metadata into ``site/media/``.
"""

from __future__ import annotations

import json
import shutil
from importlib import import_module
from pathlib import Path
from typing import Any

from PIL import Image  # type: ignore[import-not-found]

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
TRACK1_FILES_JSON = ROOT / "local/evidence/EXP-0003/track1-files.json"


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
    "dramatic-ryu-ken-bison.png": ROOT / "local/evidence/EXP-0098/both5/s0064.png",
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
    if SHOTS_DIR.exists():
        shutil.rmtree(SHOTS_DIR)
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    for out_name, src in CURATED_SHOTS.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing curated shot source: {src}")
        img = Image.open(src).convert("RGB")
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

            canvas = Image.new("RGBA", (base_w, base_h), (0, 0, 0, 0))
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
                resample=Image.Resampling.NEAREST,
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
    from collections import Counter, deque

    if ART_DIR.exists():
        shutil.rmtree(ART_DIR)
    ART_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Stage Select marbled cobalt VDP2 tile (exact 32x32 seamless period).
    stage_src = Image.open(
        ROOT / "local/evidence/EXP-0097/routes-extram4/route-04.png"
    ).convert("RGB")
    tile_32 = stage_src.crop((8, 16, 40, 48))
    tile_64 = tile_32.resize((64, 64), resample=Image.Resampling.NEAREST)
    dst_tile = ART_DIR / "bg-stage-tile.png"
    tile_64.save(dst_tile, format="PNG", optimize=True)
    print(f"art   {dst_tile.relative_to(ROOT)} ({tile_64.width}x{tile_64.height})")

    # 2. Sky-blue ALPHA watermark VDP2 tile (exact 128x64 seamless period, 9 colours).
    title_white = Image.open(
        ROOT / "local/evidence/EXP-0097/bison-none/attract-f047992.png"
    ).convert("RGB")
    title_bg = Image.open(
        ROOT / "local/evidence/EXP-0097/bison-none/attract-f048052.png"
    ).convert("RGB")
    mode_bg = Image.open(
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
    alpha_tile = Image.new("RGB", (128, 64), (56, 176, 248))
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
    alpha_out = alpha_tile.resize((256, 128), resample=Image.Resampling.NEAREST)
    dst_alpha = ART_DIR / "bg-alpha-tile.png"
    alpha_out.save(dst_alpha, format="PNG", optimize=True)
    print(f"art   {dst_alpha.relative_to(ROOT)} (256x128, missing={missing})")

    # 3. Transparent STREET FIGHTER ALPHA 2 GOLD title logo (keeping copyright intact).
    logo_rgba = title_white.convert("RGBA")
    lp = logo_rgba.load()
    assert lp is not None

    def is_bg_white(x: int, y: int) -> bool:
        r, g, b, _ = lp[x, y]
        return bool(r >= 248 and g >= 248 and b >= 248)

    # Clear top & bottom black overscan lines cleanly (row 8 has a 1px black bar).
    for y in range(th):
        for x in range(tw):
            if y < 10 or y >= th - 10:
                lp[x, y] = (0, 0, 0, 0)

    seen: set[tuple[int, int]] = set()
    q: deque[tuple[int, int]] = deque()
    for x in range(tw):
        for y in (10, th - 11):
            if is_bg_white(x, y):
                q.append((x, y))
                seen.add((x, y))
    for y in range(10, th - 10):
        for x in (0, tw - 1):
            if is_bg_white(x, y) and (x, y) not in seen:
                q.append((x, y))
                seen.add((x, y))

    while q:
        cx, cy = q.popleft()
        lp[cx, cy] = (0, 0, 0, 0)
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if (
                0 <= nx < tw
                and 10 <= ny < th - 10
                and (nx, ny) not in seen
                and is_bg_white(nx, ny)
            ):
                seen.add((nx, ny))
                q.append((nx, ny))

    bbox = logo_rgba.getbbox()
    assert bbox is not None
    x0, y0, x1, y1 = bbox
    pad = 4
    cropped = logo_rgba.crop(
        (max(0, x0 - pad), max(0, y0 - pad), min(tw, x1 + pad), min(th, y1 + pad))
    )
    logo_2x = cropped.resize(
        (cropped.width * 2, cropped.height * 2), resample=Image.Resampling.NEAREST
    )
    dst_logo = ART_DIR / "logo-sfa2g.png"
    logo_2x.save(dst_logo, format="PNG", optimize=True)
    sz = dst_logo.stat().st_size
    rel = dst_logo.relative_to(ROOT)
    print(f"art   {rel} ({logo_2x.width}x{logo_2x.height}, {sz} B)")


def main() -> None:
    _build_shots()
    _build_models()
    _build_art()


if __name__ == "__main__":
    main()
