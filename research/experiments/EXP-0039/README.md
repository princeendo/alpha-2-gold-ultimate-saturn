# EXP-0039 — Stock ending art and format survey

Task: CAM-006
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

Cammy has no ending story ([EXP-0026](../EXP-0026/README.md#uncertainty-and-scope)).
Colin supplied a video of the Alpha 2 endings and a transcript of a Cammy
ending shown in it. Before designing one for Saturn Gold, find how the stock
endings look and how the disc stores them. Hypothesis: the story text, the
frame and the pictures are separate stock resources that a new ending can
reuse or replace.

## Controlled change and prediction

No game byte changed. The survey reads the pinned disc and runs one stock
M. Bison Arcade clear with no cart. Prediction: the rendered ending matches
the video's framed format, and the pack splits cleanly by the program's
transfer list.

## Inputs, tool versions, and configuration

- Pinned Track 1, SHA-256 `75207b44…1f60f9`, extracted with
  `tools.disc.iso9660 --extract`. `0.BIN` `01f65b36…64537d`, `ENDING.Z`
  `ed33b131…1a1b20`, `ENDING0A.PAK` `3e12d6ba…4444d2`.
- Video supplied by Colin: `Street Fighter Alpha 2 - All Character Endings
  [E4nbKMu2MCE].mp4`, 162,399,074 bytes, SHA-256
  `ae6c58a341ce90e0ccdf75e7daa4ecf1d9e1bcfc9c9e5b6d2ae7b34eb0cc5567`,
  1920x1080, 60 fps, 1,112 s. The page describes it as PlayStation footage.
  It is a visual lead only; which release its Cammy section comes from is
  unverified.
- Mednafen 1.32.1 agent build `2fc3d547…0aeaaf`, started by the EXP-0025
  `launch.sh` (SDL dummy video and audio, `-sound.volume 0`,
  `-ss.cart none`). Night Warriors Deluxe agent client at `876cd711…dc1d0`
  (MIT), unchanged. ffmpeg for frame extraction and crops.

## Procedure and exact commands

See Reproduction. The Bison clear used the time-over method of
[EXP-0026](../EXP-0026/README.md) (`observe.py … win`), which writes life
and timer values; the ending itself ran through the stock path.

## Observed result and evidence

**Video.** Every stock fighter's ending uses one layout: a blue curved
backdrop, a small picture window at the top centre, and a translucent
grey-violet text box with yellow text. The Cammy section (about 800 s to
850 s) is different: a black screen, a tall illustration of Cammy that
pans from her boots to her face, and yellow text that scrolls up over it.
There is no window or text box. Its text is the transcript Colin pasted.

**Saturn render.** The stock Bison clear reached ending state `(1,5,1,x)`
at frame 30,929 and showed the same layout as the video at 352x240. The
picture window is 192x112 at (80,24). Two windows sampled had 44 and 52
colours, with at most 13 in any 8x8 cell.

| File (`local/evidence/EXP-0039/bison-none/`) | Bytes | SHA-256 |
| --- | ---: | --- |
| `clear-f031289.png` | 11345 | `c24f8507bb0ea377b5ecb373cb5988c62bbd719e892feb438504929c2871e1fa` |
| `ending-scene2.png` | 11896 | `a6b64be35947aede3be0eb9b8120ecea1707d3ca8193ce21661e88b3c1305436` |
| `ending-scene2-vdp1.bin` | 524288 | `662ce9bf05fc82005153fb0a08ff391fa7ae11162887667fd76d2a58318466ce` |

**Pack layout.** `0x06045CB0[ID]` points to a list of (size, destination)
pairs; bit 31 of the destination marks the last. Each chunk starts on a
2,048-byte boundary in the file, and the sizes account for every byte of
all 18 packs. The 30 fighter IDs share 18 packs.

| Chunk | Destination | Size | Content |
| ---: | --- | --- | --- |
| 1 | VDP2 VRAM `0x20000` | `0x8380`–`0x12980` | 4bpp 8x8 cells |
| 2 | VDP2 VRAM `0x08000` | `0x14000` | Five 64x64 pages of two-word pattern names (palette in the high word, cell number from `0x1000` in the low word) |
| 3 | Work RAM `0x06053C0C` | `0x1000` | 2,048 colours, 15-bit |
| 4 | VDP1 VRAM `0x44000` | `0x2800`–`0xF000` | Picture data; layout not decoded |
| 5, 6 | VDP2 VRAM `0x77000`, `0x40000` | `0x1820`, `0xCC00` | Identical in every pack (shared tail of `0xF000`+ bytes); the credits graphics of D-034 |

[ending_pack.py](ending_pack.py) renders the pages. They hold the backdrop
with a black window and the text box, in three window sizes: 256x128,
192x112 (and 192x128), and 160x112. The pictures are not in the pages.

**Text and script.** `ENDING.Z` loads at `0x06066000`. Story text is plain
ASCII in 36-character lines, each followed by `00 FF FF FF`, from file
offset `0xA004` to about `0xED30` (386 lines). A message is a 20-byte
record: a zero word, three line pointers, and a byte `01` or `02` whose
meaning is untested. Unused lines point at a blank line. Each ending has its
own record list followed by a pointer list. The scenes are driven by code:
`0x0604EBF4[ID]` holds 30 routine addresses inside `ENDING.Z`; Bison's
runs from `0x060699CC` to `0x06069CDC` (784 bytes, the shortest). The
ending sound comes from `0x0604EC6C[ID]`.

Bison's stock text includes the Shadaloo laboratory scene, and one of his
panels shows Bison grinning in the laboratory.

## Conclusion and uncertainty

The hypothesis holds for the frame, palette and text, which are decoded.
The stock pictures are 192x112-class pixel art with a few dozen colours.
The video's Cammy section is a second, full-screen style that no stock
Saturn ending uses.

Not established:

- How chunk 4 is laid out and drawn. The VDP1 command list held no sprite
  command at the paused frame, so the picture may be drawn once into a
  retained frame buffer or copied elsewhere.
- The script routines' structure: how they choose a page, place a picture,
  advance messages and time fades. A Cammy ending needs a 31st routine,
  record list and resource entry, and the three 30-entry tables have no
  room for ID `1E` (D-028).
- The meaning of the record byte `01`/`02`, and the free space in
  `ENDING.Z` and in the low work RAM it loads into.
- Only Bison's ending was rendered. No cart only. No hardware result.

## Reproduction

```sh
exp=research/experiments/EXP-0039
files=build/EXP-0039/files
./invenv.sh python -m tools.disc.iso9660 \
  "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract "$files" > build/EXP-0039/track1.json
./invenv.sh python -B "$exp/ending_pack.py" "$files" local/evidence/EXP-0039/pages

run="$PWD/local/evidence/EXP-0039/bison-none"
bash research/experiments/EXP-0025/launch.sh "$run" \
  "$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select bison
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 60000 \
  'load fight1-active' win 'until 2.1.0.0'
# Once the log shows main state (1, 5, 1, 1), stop observe.py, then:
./invenv.sh python -B "$exp/dump_scene.py" "$run" ending-scene2
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
```

The survey extracted the disc files to a scratch directory; the commands
above use `build/EXP-0039/files` instead. Video sheets:

```sh
ffmpeg -ss 790 -t 70 -i "$video" -vf "fps=1/5,scale=480:-1,tile=5x3" -frames:v 1 cammy-800s-870s-sheet.png
ffmpeg -i "$video" -vf "fps=1/20,scale=240:-1,tile=8x8" -frames:v 1 overview-20s-sheet.png
```
