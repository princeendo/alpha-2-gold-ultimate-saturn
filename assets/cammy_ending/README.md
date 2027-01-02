# Cammy Ending Source Art

## Default four-panel ending

Colin selected 01B, 02D, 03C and 04D for both looks (ART-018, CAM-036).
The [indexed sources](four/) preserve the approved 192 × 112 previews.
They come from the [four prompts](../../docs/cammy_ending_prompts.md),
with the cheek scar on 01B, blank eyes on 04D and the reviewed Classic
costume masks. 02D shows only Bison and is shared. The optional
`-classic` files hold the green suit and red beret under each scene's
lighting. The review sheets remain in the ignored build tree.

The four originals, 1642 × 958, are in [masters/](masters/). Like the three below they are
fan-made art of Capcom's characters from image generators. 01B and 04D have the later edit of
the scar and the eyes (ART-017). The files are as the generator and that edit left them, with the
generator's own C2PA record in 02D and 03C.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `masters/01B.png` | 1242519 | `f1995529e50566a82c082da2d6ca5d8e76c41cfdbb28cd81a43c96e34f7e5622` |
| `masters/02D.png` | 1376881 | `e8d2450c5c79a7f7be1a10128e765a92ed8fe6cce12287ab20d9e2e2ac960170` |
| `masters/03C.png` | 1771054 | `459ddf231ba73fdebebbaf73aef55c4d0ae603aa27889b1a61d42604e3d701a7` |
| `masters/04D.png` | 1301165 | `925bd790b385bc8dd73d2e50da7f9495e988588bde83ec97c8dea88bffdcd9df` |

Each text source starts with 19 lines of up to 15 hexadecimal Saturn
RGB555 words (opaque indices 1–15, low bit of each channel clear). Then
come 84 tiles in row-major order. Each line gives the zero-based decimal
bank and 256 hexadecimal indices for a 16 × 16 tile, left to right and
top to bottom. [EXP-0083](../../research/experiments/EXP-0083/README.md)
packs these directly without another rescale or quantization.

## Earlier three-panel ending

Use `--four-panels off` to reproduce the previous development build.

Three source pictures for Cammy's ending (CAM-006), selected by Colin on
2026-12-07 in the order jolt, programmed, ready. The previous build
used them in [EXP-0054](../../research/experiments/EXP-0054/README.md).
The 0.1.0 release excludes this ending. For classic Cammy the builder
recolours them (green suit, red beret) as it builds
([EXP-0070](../../research/experiments/EXP-0070/README.md)); those
pictures are not stored.

| File | Panel | Pixels | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| `cammy-1.png` | Jolt | 1920x1120 | 1990233 | `18aa9cc8a03d8352f19215d4ef04b39388319772dbb760789105cd65bfbca2fb` |
| `cammy-2.png` | Programmed | 1642x958 | 1547222 | `16ca30b54cdd2dd9019f9515252b1ec4b9b06706ef95414667e6f2e7da41f18d` |
| `cammy-3.png` | Ready | 1642x958 | 1741747 | `96127f5eac94becbc7cb770cb0e46691f66714f04934ab7a696ed9a5e94a0eb7` |

## Origin

The pictures are fan-made art of Capcom's characters, produced with
image generators from Colin's art brief. Enlarged video captures of
stock ending panels served as style references; those captures are not
in this repository. The project's [MIT license](../../LICENSE) covers
tooling and documentation.

- `cammy-1.png` came from a different generator than the other two, as
  Colin reported. It is unchanged.
- `cammy-2.png` is the first output for this panel from the built-in
  image tool. It is unchanged, and it set the palette for the set.
- `cammy-3.png` is an output of the built-in image tool (SHA-256
  `eb20ca2faa348e9ce3d7a33722a662e2e3918266c24d86db2de88ccfc6c364a1`)
  with its lab walls, shoulder plates and a few hair and skin shades
  moved to the palette of `cammy-2.png`. The mapping is a function of
  each pixel's colour, so no outline moved.

The [research log](../../research_log.md) entry "Cammy ending artwork
selection" records the method and the checks.

## Scripts

[scripts/](scripts/) holds the tools that made and checked the set. They
need Pillow and NumPy, which are not project dependencies; the results
below are from Python 3.13.13, Pillow 13.0.0 and NumPy 2.5.5.

```sh
py() { ./invenv.sh --with pillow==13.0.0 --with numpy==2.5.5 python -B "$@"; }
art=assets/cammy_ending
src=build/cammy-art-20261207/redraw/panel-3.png

py $art/scripts/recolour.py keys $src
py $art/scripts/recolour.py apply $src $art/scripts/map-3.json build/cammy-3.png
py $art/scripts/edges.py $src $art/cammy-3.png
py $art/scripts/preview.py $art/cammy-1.png $art/cammy-2.png $art/cammy-3.png \
  --out-dir build/cammy-preview --strip build/cammy-preview/strip.png
```

- `recolour.py keys` lists a picture's key colours. `recolour.py apply`
  moves them by a JSON table; [map-3.json](scripts/map-3.json) is the
  table for panel 3. Its output equals `cammy-3.png` byte for byte.
- `edges.py` reports 99.88% of the source's edge pixels still on an edge
  and 98.68% of the output's edge pixels on an edge before.
- `preview.py` writes the 192x112 previews and reports 31.2, 32.0 and
  31.1 dB PSNR against the unlimited downscale.

The panel 3 source is not tracked. It is the ignored build file above,
identified by the hash under Origin.

## Open Points

- `cammy-2.png` and `cammy-3.png` are close to 12:7 but not exact. The
  game picture is 192x112.
- `cammy-1.png` draws its sparks and monitor as soft glows.
- `cammy-3.png` uses near-black for the cape lining and cap visor.
- A 192x112 preview with 15 colours per 16x16 tile and 27 shared
  palettes held up. The 27 is an assumption from one stock scene
  ([EXP-0040](../../research/experiments/EXP-0040/README.md)).
