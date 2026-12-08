"""Preview pictures under the stock ending-picture limits found in EXP-0040.

Each picture is reduced to 192x112 in RGB555, cut into 16x16 tiles, and
drawn with 15 colours per tile from a fixed number of shared palettes. This
is a preview, not the packer: it builds no tile or palette chunk.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT, TILE, COLOURS = 192, 112, 16, 15


def to_555(values: np.ndarray) -> np.ndarray:
    return np.round(np.round(values.astype(float) * 31 / 255) * 255 / 31)


def quantize(pixels: np.ndarray) -> np.ndarray:
    """Median cut, then a few k-means steps. Returns an (n, 3) palette."""
    strip = Image.fromarray(pixels.astype(np.uint8).reshape(1, -1, 3))
    cut = strip.quantize(
        COLOURS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    used = sorted(set(np.asarray(cut).ravel().tolist()))
    palette = np.array(cut.getpalette()[: 3 * 256], float).reshape(-1, 3)[used]
    values = pixels.astype(float)
    for _ in range(8):
        nearest = ((values[:, None] - palette[None]) ** 2).sum(2).argmin(1)
        for index in range(len(palette)):
            if (nearest == index).any():
                palette[index] = values[nearest == index].mean(0)
    return to_555(palette)


def draw(pixels: np.ndarray, palette: np.ndarray) -> tuple[np.ndarray, float]:
    """The tile drawn with one palette, and its squared error."""
    dist = ((pixels[:, None].astype(float) - palette[None]) ** 2).sum(2)
    return palette[dist.argmin(1)], float(dist.min(1).sum())


def convert(path: Path, shared: int) -> tuple[np.ndarray, np.ndarray, int]:
    image = Image.open(path).convert("RGB").resize((WIDTH, HEIGHT), Image.LANCZOS)
    reference = to_555(np.asarray(image))
    corners = [(y, x) for y in range(0, HEIGHT, TILE) for x in range(0, WIDTH, TILE)]
    tiles = [reference[y : y + TILE, x : x + TILE].reshape(-1, 3) for y, x in corners]
    own = [quantize(tile) for tile in tiles]
    palettes = [own[0]]
    cost = np.array([draw(tile, palettes[0])[1] for tile in tiles])
    while len(palettes) < shared:
        worst = int(cost.argmax())
        palettes.append(own[worst])
        cost = np.minimum(cost, [draw(tile, own[worst])[1] for tile in tiles])

    def assign() -> list[int]:
        return [
            int(np.argmin([draw(tile, palette)[1] for palette in palettes]))
            for tile in tiles
        ]

    for _ in range(12):
        choice = np.array(assign())
        for index in range(shared):
            members = [tiles[i] for i in np.flatnonzero(choice == index)]
            if members:
                palettes[index] = quantize(np.concatenate(members))
    final = assign()
    out = np.zeros_like(reference)
    for (y, x), tile, index in zip(corners, tiles, final, strict=True):
        out[y : y + TILE, x : x + TILE] = draw(tile, palettes[index])[0].reshape(
            TILE, TILE, 3
        )
    return reference, out, len(set(final))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pictures", type=Path, nargs="+")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--palettes", type=int, default=27)
    parser.add_argument("--strip", type=Path, help="also write all previews in a row")
    parser.add_argument("--scale", type=int, default=3, help="strip enlargement")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    previews = []
    for path in args.pictures:
        reference, out, used = convert(path, args.palettes)
        error = reference - out
        mse = (error**2).mean()
        psnr = 99.0 if mse == 0 else 10 * np.log10(255**2 / mse)
        off = 100 * (np.abs(error).max(2) > 24).mean()
        preview = Image.fromarray(out.astype(np.uint8))
        preview.save(args.out_dir / f"{path.stem}-192.png")
        previews.append(preview)
        print(
            f"{path.name}: palettes used {used}/{args.palettes}, "
            f"PSNR {psnr:.1f} dB, pixels off by more than 24: {off:.2f}%"
        )
    if args.strip:
        width, height, gap = WIDTH * args.scale, HEIGHT * args.scale, 8
        strip = Image.new("RGB", ((width + gap) * len(previews) - gap, height))
        for index, preview in enumerate(previews):
            big = preview.resize((width, height), Image.NEAREST)
            strip.paste(big, (index * (width + gap), 0))
        strip.save(args.strip)


if __name__ == "__main__":
    main()
