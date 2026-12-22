# EXP-0070 — Classic Cammy's green suit and red beret in her ending

Task: CAM-031
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

The EXP-0065 audit found one screen left where classic Cammy wears her Alpha
colours: the three panels of her Arcade ending (EXP-0054), which show a blue
suit and beret to both looks. The classic mark (slot `+0x11F`) is still 1 when
the ending loads and until the ranking (`1.7.1.0`): read from the saved states
`EXP-0069/over-none/clear-s157.mc0` (main state `1.5.0.1`), `-s168` and
`-s175`; it is 0 in the same states of `over-cammy/`. The game state's
`+0x78` (`0x0604F3FC`) points at the human's slot there.

Hypothesis: a second set of the three panels in the pack, and one test of the
mark before the pack loader, gives classic her colours and changes nothing for
regular Cammy or for Bison, whose pack this is.

The audit left the art as a question. The recolour was made without an answer, as
an option that can be turned off; Colin then chose to keep it (2026-12-22).

## Controlled change and prediction

One option, `build_combined.py --classic-ending` (on by default with
`--select-cue on` and `--cammy-ending on`).

**Art.** [classic_art.py](classic_art.py) recolours the tracked panels when the
image is built; no new picture is stored. It changes only blues above a
saturation set per box (low for panel 1's suit, which the light washes out) and of hue
185–222 inside boxes drawn by eye around the beret, the suit and panel 1's hair
ties. Each blue takes the red or green of its brightness; the ramps follow
EXP-0056's `R2` and `SUIT`, tinted blue for panel 1, which is lit by lightning. The tie,
hair, eyes and gauntlets keep their colours.

**Pack.** `ENDING0A.PAK` keeps its first `0x3F800` bytes and gains classic's three
chunks (cells, plane, palettes) before the zero sprite chunk. The loader reads a
pack from its start to its end, so each transfer list covers every chunk; the chunks
of the look that is not shown go to VDP1 `0x05C44000`, in pieces of at most
`0x5000` bytes, where the zero sprite chunk lands last. No other
memory is used. Bison's list sends the new chunks to `0x25E28C80`, as EXP-0054's
does with Cammy's.

| Pack offset | Size | Regular (`1E`) | Classic (`1F`) | Bison (`0A`, `18`) |
|---|---|---|---|---|
| `0x00000`–`0x31BFF` | six stock chunks | stock | stock | stock |
| `0x32000` | `0x7E00` cells | `0x25E28C80` | discarded | `0x25E28C80` |
| `0x3A000` | `0x4000` plane | `0x25E18000` | discarded | `0x25E28C80` |
| `0x3E000` | `0x1012` palettes | `0x06053C0C` | discarded | `0x25E28C80` |
| `0x3F800` | `0x7E00` classic cells | discarded | `0x25E28C80` | `0x25E28C80` |
| `0x47800` | `0x4000` classic plane | discarded | `0x25E18000` | `0x25E28C80` |
| `0x4B800` | `0x100C` classic palettes | discarded | `0x06053C0C` | `0x25E28C80` |
| `0x4D000` | `0x5000` zero sprites | `0x05C44000` | `0x05C44000` | `0x25E28C80` |

(The palette chunks should be `0x1000` bytes; see EXP-0071.)

**Code.** The three tables the loader reads (names, transfer lists, layouts) get
an entry `1F`: Bison's name and layout, and classic's list. The loader's one call,
through the literal `0x0602FA1C`, now goes to a 32-byte stub at the end of
`ENDING.Z` (`0x06081004`): for ID `1E` with the human's mark 1 it passes `1F`; then it
jumps to the stock loader `0x0600E430`. The fighter ID elsewhere stays `1E`.

| File | Control | Image |
|---|---|---|
| `0.BIN` | `bf514174…32d0488e` (291,368 B) | `b9ea56c3…318bca05` (291,368 B) |
| `ENDING.Z` | `4ac332cf…1c68a2ea` (110,416 B) | `84d098f9…6823424e` (110,628 B) |
| `ENDING0A.PAK` | `ef5c69a8…858e829c` (280,576 B) | `6e166b77…eecc54e0` (335,872 B) |

`0.BIN` changes in seven literals. The first is new in kind; the others follow
the tables, which moved within `ENDING.Z`:

| Address | Control | Image | Purpose |
|---|---|---|---|
| `0x0602FA1C` | `0600E430` | `06081004` | pack loader → stub |
| `0x0600E534` | `06080D20` | `06080DC8` | names |
| `0x0600E540` | `06080D9C` | `06080E48` | transfer lists |
| `0x0600E54C` | `06080E18` | `06080EC8` | layouts |
| `0x0602FA48` | `06080E94` | `06080F48` | scene routines |
| `0x0602FA24`, `0x0602FD00` | `06080F10` | `06080FC4` | sounds |

`ENDING.Z` is the same up to `0x060804DB` and ends at `0x06081023`; in
EXP-0053 the space up to `0x060FEA87` did not change during the stock ending.

Prediction: classic's panels show the recoloured pixels exactly, regular Cammy's
the control's; Bison's ending is as before; full runs reach the title, with no
cart and 4 MiB.

## Inputs, tool versions, and configuration

| Input | SHA-256 | Bytes |
|---|---|---|
| `EXP-0027/build_combined.py` (now) | `0c2b07a1…d250cdf3` | 38,858 |
| `EXP-0054/ending.py` (now) | `432b8922…07997121` | 23,119 |
| `EXP-0054/offline.py` | `ed4e76e5…feeb8e37` | 1,898 |
| `assets/cammy_ending/scripts/preview.py` | `739d1802…62a9f57d` | 4,549 |
| `EXP-0025/launch.sh` | `57215320…be1a9ecf` | 1,766 |
| `EXP-0025/arcade_run.py` | `df0cc89c…c8adbaaa` | 6,314 |
| `EXP-0026/observe.py` | `e2f45acd…c162a1b8` | 7,811 |
| `EXP-0070/classic_art.py` | `066407b0…d25889f9` | 3,933 |
| `EXP-0070/build.sh` (now) | `2d5ea1f5…9cfad7ad` | 1,046 |
| `EXP-0070/run.sh` (as run) | `ad01abfc…5a00bf54` | 1,244 |
| `EXP-0070/run.sh` (now) | `08d82223…630b11e2` | 1,316 |
| `EXP-0070/check_panels.py` | `c311a982…3c65d094` | 1,416 |

`build_combined.py`, `ending.py` and `build.sh` gained EXP-0071's option
after the image was built; `build.sh` passes it `off`, and EXP-0071's control
build reproduces this image. `run.sh` gained its fourth argument after the runs.
Review round 42 changed only the docstring of `classic_art.py` (as built
`4b8ef7ad…bcd11358`, 3,912 B).
The panels' hashes are in the [asset README](../../../assets/cammy_ending/README.md).
The builder's other inputs, the BIOS, the Mednafen 1.32.1 agent build, the
emulator profile, the reused NWD and `sor_collection_saturn` tools and all tool
versions are EXP-0067's, unchanged. Runs go through EXP-0025 `launch.sh`:
isolated profile, dummy SDL, `-sound.volume 0`. Run date 2026-12-22.

## Procedure and exact commands

Commands are in [Reproduction](#reproduction).

1. `build.sh` builds the image and the control (`--classic-ending off`).
2. EXP-0054 `offline.py` replays the transfer lists `1E` and `1F` from the built
   files and renders what each look's panels should be.
3. `run.sh` cold boots, selects the fighter, wins every round (decided by
   debugger writes, not by play) and goes on through the ending, credits and
   ranking to the title.
4. `check_panels.py` compares the run's screenshots with step 2, pixel by pixel.

## Observed result and evidence

- **Build.** Image Track 1 `11ea5afb…8a2cc73f`; control `4f4b0e64…27679101`, the
  EXP-0069 image. Only the three files above differ.
- **Classic**, no cart and 4 MiB: the loader is called with ID `1F`, and
  each of the three panels appears with all 21,504 pixels as rendered from list
  `1F` (green suit, red beret).
- **Regular Cammy**, no cart: ID `1E`, and all 21,504 pixels of each panel as
  rendered from list `1E` (blue).
- **Bison**, no cart: ID `0A`, and his ending has its old length, 3,480 frames.
  EXP-0071 `frames.py` replayed it from the state before the pack loads on this image,
  on the EXP-0066 image (stock list plus EXP-0054's tail) and on EXP-0071's: 64
  screenshots, 16 frames in a row at four points of his three scenes, are the same
  file on all three.
- Cammy's ending keeps its length (2,535 frames) for both looks. The state before
  it, which loads the pack, took 255 frames in all four runs (sampled every 15 frames), which is not
  new: older runs took 240 (EXP-0069 `over-none/`) or 255 (EXP-0068 `classic-none/`).
- All four runs reached the title, with no logged exception.
- The unit tests run the stub in the SH-2 model for IDs `00`–`1E`, both marks and
  the human on either side, and load the pack through each list in a memory model:
  each look ends with exactly the memory of a pack that holds it alone.

| Evidence (`local/evidence/EXP-0070/`) | SHA-256 | Bytes |
|---|---|---|
| `build/build-image.log` | `228a74d1…b504edd0` | 13,759 |
| `build/build-control.log` | `abc54701…5d16ee14` | 13,761 |
| `build/tracks.sha256` | `a1881699…77a06e96` | 286 |
| `classic-none/observe.log` | `20455433…0ef93965` | 26,922 |
| `classic-none/panels.log` | `a0a8a237…e803e581` | 371 |
| `classic-none/clear-f032720.png` (panel 1) | `814d1a6e…06531b15` | 19,559 |
| `classic-none/clear-f033320.png` (panel 2) | `3c9b9ae8…d3744a85` | 17,149 |
| `classic-none/clear-f034520.png` (panel 3) | `4ad50144…cc9c8e43` | 17,873 |
| `classic-4m/observe.log` | `6502508d…650b0b84` | 26,537 |
| `classic-4m/panels.log` | `01862e99…fd55e967` | 371 |
| `classic-4m/clear-f032307.png` (panel 1) | `814d1a6e…06531b15` | 19,559 |
| `classic-4m/clear-f032907.png` (panel 2) | `3c9b9ae8…d3744a85` | 17,149 |
| `classic-4m/clear-f034107.png` (panel 3) | `4ad50144…cc9c8e43` | 17,873 |
| `cammy-none/observe.log` | `4e14092c…1fa9d6a7` | 26,669 |
| `cammy-none/panels.log` | `0c612e34…229f4203` | 371 |
| `cammy-none/clear-f032376.png` (panel 1) | `ebfa2dfc…a5a09a12` | 19,567 |
| `cammy-none/clear-f032976.png` (panel 2) | `72682c25…f144784e` | 17,081 |
| `cammy-none/clear-f034176.png` (panel 3) | `5c4be39f…7ebbe068` | 17,856 |
| `bison-none/observe.log` | `73a01542…11780211` | 27,319 |
| `bison-none/panels.log` | `837e265f…e56567e1` | 333 |
| `bison-frames/frames.log` | `27a66ff0…a3bf1dad` | 371 |
| `bison-frames-control/frames.log` | `5f5a622e…ad850b46` | 370 |

[`evidence.tsv`](evidence.tsv) lists path, bytes and SHA-256 of every save state,
log and table in that folder, and of `screenshots.tsv` there, which lists every
screenshot the same way. To check them:

```sh
awk -F'\t' '{print $3 "  " $1}' research/experiments/EXP-0070/evidence.tsv |
  (cd local/evidence/EXP-0070 && shasum -a 256 -c --quiet)
```

## Conclusion and uncertainty

With the option on, classic Cammy's ending shows her green suit and red beret in
all three panels; regular Cammy's and Bison's endings are unchanged. This was
the last screen of the EXP-0065 audit without classic's colours.

- The colours and the boxes are judgements by eye. Colin chose the recolour over
  the blue panels (2026-12-22); exact shades were not discussed.
- Not covered: a human P2 in play (the stub is tested for it in the model), ID
  `18`'s ending (same list as Bison's), 1 MiB and other carts, a physical Saturn.
- Seen in passing: under panel 3 the picture window has 16 black rows, for both
  looks, as on the EXP-0069 image (CAM-035).

## Reproduction

`run.sh` refuses an existing output folder. Arcade opponents vary from boot to
boot.

```sh
x=research/experiments/EXP-0070
e=local/evidence/EXP-0070-rerun
b=build/EXP-0070
mkdir -p "$e"
bash $x/build.sh "$e/build"
./invenv.sh python -m tools.disc.iso9660 \
  "$b/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract $b/image-files > $b/image-track1.json
for id in 1E 1F; do
  ./invenv.sh python -B research/experiments/EXP-0054/offline.py \
    $b/image-files $b/offline-$id $id
done
bash $x/run.sh "$e/classic-none" none classic
bash $x/run.sh "$e/classic-4m" extram4 classic
bash $x/run.sh "$e/cammy-none" none cammy
bash $x/run.sh "$e/bison-none" none bison
for r in classic-none classic-4m cammy-none bison-none; do
  ./invenv.sh --with numpy==2.5.5 --with pillow==13.0.0 python -B $x/check_panels.py \
    "$e/$r" $b/offline-1E $b/offline-1F > "$e/$r/panels.log"
done
```

The `bison-frames` replays, one per image. The state is the one that `observe.log`
of a Bison run on the same image lists at `(1, 5, 0, 1)`; the EXP-0066 one is
`EXP-0066/bison-none/clear-s157.mc0`:

```sh
frames() { # OUT IMAGE-FOLDER STATE
  mkdir "$1" && cp "$3" "$1/before.mc0"
  GOLD_CART=none bash research/experiments/EXP-0025/launch.sh "$PWD/$1" \
    "$PWD/$2/Street Fighter Collection (USA) (Disc 2).cue"
  sleep 5
  ./invenv.sh python -B research/experiments/EXP-0071/frames.py "$1" before \
    300 16 1000 16 2400 16 3200 16 > "$1/frames.log"
  kill "$(cat "$1/mednafen.pid")" "$(cat "$1/fifo-holder.pid")"
}
frames "$e/bison-frames" build/EXP-0070/image "$e/bison-none/clear-s158.mc0"
frames "$e/bison-frames-control" build/EXP-0066/image \
  local/evidence/EXP-0066/bison-none/clear-s157.mc0
```
