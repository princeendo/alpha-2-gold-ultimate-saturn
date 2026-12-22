# EXP-0071 — The palettes beside Cammy's ending panels

Task: CAM-034
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

EXP-0070 listed the ending pack's chunks: the palette chunk with Cammy's panels is
`0x1012` bytes, though the stock one, which it copies and edits, is `0x1000`.
EXP-0054's `ending.py` replaced only as many bytes as a palette has colours by
32. The quantizer gives some panel palettes 14 colours or fewer, and each one moved
every later bank down by two bytes per missing colour.

Each panel bank is written after the shifts before it, so the panels are right (EXP-0070:
every pixel). In the banks that the panels do not use, `0x2F` is moved by one colour,
`0x40`–`0x42` (the ending's NBG1) by two and those from `0x6C` on by eight or nine
(in classic's chunk `0x2F` stays,
`0x40`–`0x42` move by one and those from `0x6C` on by five or six). The last 18 bytes (classic: 12) go past the
palette buffer at `0x06053C0C`, onto the first colours of the second one at `0x06054C0C`.

Hypothesis: writing whole 32-byte banks puts those colours back and ends the
write past the buffer; the background or frame may change.

## Controlled change and prediction

One option, `build_combined.py --ending-palettes` (on by default with
`--cammy-ending on`): each panel palette replaces exactly its 32-byte bank. No code
changes.

| File | Control | Image | Change |
|---|---|---|---|
| `ENDING0A.PAK` | `6e166b77…eecc54e0` (335,872 B) | `2d7db119…7947fef7` (331,776 B) | regular palettes at `0x3E000`: `0x1012` to `0x1000` bytes; classic's (`0x4B800`, now `0x4B000`): `0x100C` to `0x1000`; the other chunks the same, those after the first palettes `0x800` or `0x1000` earlier |
| `ENDING.Z` | `84d098f9…6823424e` (110,628 B) | `1ce8115e…e80a55b3` (110,628 B) | six chunk sizes in the three transfer lists: `00001012` to `00001000` at `0x060804D0`, `0x06080540`, `0x060805B0`; `0000100C` to `00001000` at `0x060804F0`, `0x06080558`, `0x060805C8` |

Prediction: both buffers hold the stock colours in the banks the panels do not
use; the panels keep every pixel; Bison's ending is the same; full runs reach the title.

## Inputs, tool versions, and configuration

| Input | SHA-256 | Bytes |
|---|---|---|
| `EXP-0027/build_combined.py` | `0c2b07a1…d250cdf3` | 38,858 |
| `EXP-0054/ending.py` | `432b8922…07997121` | 23,119 |
| `EXP-0054/offline.py` | `ed4e76e5…feeb8e37` | 1,898 |
| `EXP-0070/run.sh` | `08d82223…630b11e2` | 1,316 |
| `EXP-0070/check_panels.py` | `c311a982…3c65d094` | 1,416 |
| `EXP-0071/build.sh` | `369e33f5…d8020db5` | 979 |
| `EXP-0071/palettes.py` | `4bc8600d…067e75b3` | 2,303 |
| `EXP-0071/frames.py` | `df6a7cee…0d8e7b98` | 1,393 |

Review rounds 38 and 41 changed only comments and docstrings in `build_combined.py` (as built
`27b92d9f…1fb68bc1`, 38,719 B), `ending.py` (`f63445b7…93bdaf2e`, 23,016 B)
and `palettes.py` (as run `ef036632…3e0ccaeb`, 2,308 B); the default build
still gives this image.

Everything else is as in [EXP-0070](../EXP-0070/README.md), including `-sound.volume 0`.
Run date 2026-12-22.

## Procedure and exact commands

Commands are in [Reproduction](#reproduction).

1. `build.sh` builds the image and the control (`--ending-palettes off`).
2. EXP-0070 `run.sh` plays Arcade from a cold boot to the title on the image;
   `check_panels.py` compares the panels.
3. `palettes.py` replays the ending from the state before its pack loads, on the
   image and on the control, and reads both palette buffers.
4. `frames.py` replays Bison's ending, and Cammy's on the image and the control,
   and takes screenshots frame by frame.

## Observed result and evidence

- **Build.** Image Track 1 `1288acc7…946dc699`; control `11ea5afb…8a2cc73f`, the
  EXP-0070 image. In the built pack every bank that the panels do not use holds its stock
  colours, in both palette chunks.
- **Control in RAM.** At frame 563 of the replay, during the load, the 18 bytes at
  `0x06054C0C` become the chunk's last 18 (`B9CE … 8842`) and stay until the scenes
  start at frame 700. In the scenes, banks `40`, `41`, `42` and `7E` of the first buffer
  differ from stock; the other 32 banks read hold stock colours. (`palettes.py` skips the
  panels' banks and the ones the ending animates.)
- **Image in RAM.** The second buffer changes only when the scenes start, to the same
  values, and all 36 banks hold the stock colours.
- **On screen** no change was found: `frames.py` took 88 screenshots of regular
  Cammy's ending on the image and on the control, 40 from the first frame of the
  scenes (the fade-in) and 16 in a row in each scene, and all are the same files.
- **Panels.** Regular Cammy (no cart) and classic (4 MiB): all 21,504 pixels of each of the
  three panels as built. Both lists' panels render the same as the control's (`offline.py`).
- **Bison** (no cart): 64 screenshots, 16 frames in a row at four points, are the same files
  as on the EXP-0066 and EXP-0070 images.
- All three runs reached the title, with no logged exception.

| Evidence (`local/evidence/EXP-0071/`) | SHA-256 | Bytes |
|---|---|---|
| `build/build-image.log` | `0647e554…ace8a60f` | 13,759 |
| `build/build-control.log` | `e05c024e…5cec00c0` | 13,761 |
| `build/tracks.sha256` | `61442046…0e214c27` | 286 |
| `cammy-none/observe.log` | `c3edb0dd…9cc48ebe` | 27,400 |
| `cammy-none/panels.log` | `27217c90…a040dba8` | 371 |
| `classic-4m/observe.log` | `7492cbae…a4660b5c` | 27,117 |
| `classic-4m/panels.log` | `b0589922…36ae783a` | 371 |
| `bison-none/observe.log` | `c102845b…f6473f1b` | 27,361 |
| `bison-none/panels.log` | `c57ad141…ca3a926e` | 341 |
| `palettes/palettes.log` | `04a4e642…ad3bcd25` | 792 |
| `palettes/palettes.png` | `ebfa2dfc…a5a09a12` | 19,567 |
| `bison-frames/frames.log` | `c42ee515…d96f97ab` | 371 |
| `cammy-frames/frames.log` | `b77cc489…6625d760` | 371 |
| `../EXP-0070/palettes/palettes.log` (control) | `147a6263…8508fb0a` | 905 |
| `../EXP-0070/palettes/palettes.png` (control) | `ebfa2dfc…a5a09a12` | 19,567 |

[`evidence.tsv`](evidence.tsv) lists path, bytes and SHA-256 of every save state,
log and table in that folder, and of `screenshots.tsv` there, which lists every
screenshot the same way (the control's `palettes/` and `cammy-frames/` are in EXP-0070's list). To check them:

```sh
awk -F'\t' '{print $3 "  " $1}' research/experiments/EXP-0071/evidence.tsv |
  (cd local/evidence/EXP-0071 && shasum -a 256 -c --quiet)
```

## Conclusion and uncertainty

The palettes beside the panels are back in place and nothing is written past the
buffer. The fault had no visible effect that these runs could find, so the fix is
for safety: the part of the hypothesis about the background was not confirmed.

- Not covered: what the stray 18 bytes could have changed between the load and the
  scenes, 1 MiB and other carts, a human P2, a physical Saturn.

## Reproduction

```sh
x=research/experiments/EXP-0071
e=local/evidence/EXP-0071-rerun
b=build/EXP-0071
mkdir -p "$e"
bash $x/build.sh "$e/build"
./invenv.sh python -m tools.disc.iso9660 \
  "$b/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract $b/image-files > $b/image-track1.json
for id in 1E 1F; do
  ./invenv.sh python -B research/experiments/EXP-0054/offline.py \
    $b/image-files $b/offline-$id $id
done
bash research/experiments/EXP-0070/run.sh "$e/cammy-none" none cammy EXP-0071/image
bash research/experiments/EXP-0070/run.sh "$e/classic-4m" extram4 classic EXP-0071/image
bash research/experiments/EXP-0070/run.sh "$e/bison-none" none bison EXP-0071/image
for r in cammy-none classic-4m bison-none; do
  ./invenv.sh --with numpy==2.5.5 --with pillow==13.0.0 python -B \
    research/experiments/EXP-0070/check_panels.py \
    "$e/$r" $b/offline-1E $b/offline-1F > "$e/$r/panels.log"
done
```

The replays need the state that `observe.log` of the same image's run lists at
`(1, 5, 0, 1)`: here `clear-s156.mc0` of `cammy-none/`; for the control, that of
EXP-0070's `cammy-none/` with the EXP-0070 image and its pack.

```sh
mkdir "$e/palettes" && cp "$e/cammy-none/clear-s156.mc0" "$e/palettes/before.mc0"
GOLD_CART=none bash research/experiments/EXP-0025/launch.sh "$PWD/$e/palettes" \
  "$PWD/$b/image/Street Fighter Collection (USA) (Disc 2).cue"
sleep 5
./invenv.sh python -B $x/palettes.py "$e/palettes" before \
  $b/image-files/ENDING0A.PAK > "$e/palettes/palettes.log"
kill "$(cat "$e/palettes/mednafen.pid")" "$(cat "$e/palettes/fifo-holder.pid")"
```

`bison-frames/` is EXP-0070's `frames` function with this image and the state of this
experiment's `bison-none/`. `cammy-frames/`, here and in EXP-0070's folder, is the same with
the `cammy-none/` state above and the frames `0 40 300 16 1000 16 2300 16`.
