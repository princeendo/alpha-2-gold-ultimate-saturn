# EXP-0040 — How a stock ending picture is stored and drawn

Task: CAM-006
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

[EXP-0039](../EXP-0039/README.md) left the picture chunk undecoded and saw
no sprite command at one paused frame. Hypothesis: the picture is drawn by
VDP1 sprite commands that a finer trace will catch, and their source and
colour fields give the storage format.

## Controlled change and prediction

No game byte changed. From the EXP-0039 checkpoint at the start of stock
Bison's ending, step ten frames at a time and log the textured VDP1
commands. Prediction: rendering those commands from the dumped VRAM with
the pack's palette chunk reproduces the picture.

## Inputs, tool versions, and configuration

As EXP-0039: pinned Track 1 `75207b44…1f60f9`, Mednafen 1.32.1 agent build
`2fc3d547…0aeaaf` through the EXP-0025 `launch.sh` (dummy video and audio,
`-sound.volume 0`, no cart), agent client `876cd711…dc1d0`. Checkpoint
`clear-s155.mc0` (main state `(1,5,0,1)`), SHA-256
`9d71f5addedaa622e22bf827da9e79caacf84e8a5ed69c28355900cb3d5d4816`.

## Procedure and exact commands

See Reproduction. [trace_scene.py](trace_scene.py) logs command changes,
[watch_writes.py](watch_writes.py) logs the writer of one sprite record's
colour word, and [render_sprites.py](render_sprites.py) draws a dump.

## Observed result and evidence

- At the first scene the list holds 71 normal sprites, each 16x16, 4bpp
  colour-bank mode (`pmod 0080`), with sources `0x44080` upward in steps of
  `0x80` and positions on a 16-pixel grid from (80,16). Colour words are
  `0x5600`–`0x57A0`: a 16-colour bank between CRAM `0x600` and `0x7FF`.
  Cells that would be fully transparent have no sprite.
- Rendering those 71 commands with the pack's palette chunk gives the
  foreground of the first panel (Bison holding Ryu), with empty space where
  the stock screen shows a backdrop. The emulator screenshot of that exact
  frame is mid-fade, so the match is against the later EXP-0039 frame
  `clear-f031289.png` by eye, not pixel for pixel.
- The pack's pattern pages include blocks whose cell numbers step by four,
  such as a 12x4 block in page 4. They are 16x16-character VDP2 pictures;
  EXP-0039 drew them as 8x8 cells and mistook them for thumbnails. The
  panel backdrop is presumably one of these; not traced.
- The colour word of the sprite record at `0x0605645E` is written at
  `0x0601306C` (`0.BIN`, return `0x06012BE2`) with `R9 = 0x0607782C`, inside
  a table in `ENDING.Z`. File offset `0x11800` holds a header
  `0047 0006 06077AD8` (71 tiles, a type word, a pointer) followed by
  three-word runs of (first tile, palette, extra count) ending in `FFFF`.
  The first runs `(1,7,1) (3,4,1) (5,A,1) (7,7,1) (9,4,3) (D,2,1) (F,6,0)
  (10,0,0) (11,1A,0) (12,B,0)` equal the logged palettes in draw order. The
  pointer leads to a table of signed offsets and `04nn` counts that places
  the rows. A second header at `0x118D0` (`0033 0002 …`) is followed by
  explicit (tile with flip bits, palette) pairs.

| File (`local/evidence/EXP-0040/trace/`) | Bytes | SHA-256 |
| --- | ---: | --- |
| `scene-f000694-vdp1.bin` | 524288 | `b05c1664ba73bd693b3b9d2f2f26eed9e51b999ef51a96eb731496dbf4a377d7` |
| `scene-f000694-sprites.png` | 6577 | `e906ede7ae13e59fbcf20425d67d37c43ee886b2dd211bc8533956c8e9fa2cdf` |

## Conclusion and uncertainty

A stock ending picture is a set of 16x16, 16-colour tiles in the pack's
picture chunk, each drawn as a VDP1 sprite with one of the palettes at
CRAM `0x600`–`0x7FF`, placed by layout tables in `ENDING.Z`. A new picture
can therefore be expressed in stock terms: tiles in a pack chunk, palettes
in the palette chunk, and a layout record.

Not established: the exact grammar of the placement table and the type
word; how the script routine selects a picture, a backdrop page and a
message; fades; the free space for new tables and code; whether a pack may
have more tiles than the largest stock chunk (`0xF000`, 480 tiles). One
scene of one ending, no cart, emulator only.

## Reproduction

```sh
exp=research/experiments/EXP-0040
run="$PWD/local/evidence/EXP-0040/trace"
mkdir -p "$run" && cp local/evidence/EXP-0039/bison-none/clear-s155.mc0 "$run/"
bash research/experiments/EXP-0025/launch.sh "$run" \
  "$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B "$exp/trace_scene.py" "$run" clear-s155.mc0 1500 10
./invenv.sh python -B "$exp/watch_writes.py" "$run" clear-s155.mc0 900 0605645E-0605645F
./invenv.sh python -B "$exp/render_sprites.py" build/EXP-0039/files 0A \
  "$run/scene-f000694-vdp1.bin" "$run/scene-f000694-sprites.png"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
```
