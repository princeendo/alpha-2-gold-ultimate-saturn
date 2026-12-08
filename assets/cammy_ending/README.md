# Cammy Ending Source Art

Three source pictures for Cammy's ending (CAM-006), selected by Colin on
2026-12-07 in the order jolt, programmed, ready. They are inputs for a
future packer. No tile chunk, palette chunk or layout record has been
built from them, and no image contains them yet.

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

The recolour and preview scripts are not tracked. The
[research log](../../research_log.md) entry "Cammy ending artwork
selection" records the method and the checks.

## Open Points

- `cammy-2.png` and `cammy-3.png` are close to 12:7 but not exact. The
  game picture is 192x112.
- `cammy-1.png` draws its sparks and monitor as soft glows.
- `cammy-3.png` uses near-black for the cape lining and cap visor.
- A 192x112 preview with 15 colours per 16x16 tile and 27 shared
  palettes held up. The 27 is an assumption from one stock scene
  ([EXP-0040](../../research/experiments/EXP-0040/README.md)).
