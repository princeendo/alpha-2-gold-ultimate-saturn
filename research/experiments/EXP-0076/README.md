# EXP-0076 — Every stock ending still drawn from disc art and the game's state

Task: ART-006
Status: DONE
Confidence: SUPPORTED (all 86 stills of the 18 stock endings equal pixel for pixel; positions and palettes come from work RAM of the emulator, not from the 16 unread routines; emulator only)

## Observation and hypothesis

[EXP-0074](../EXP-0074/README.md) and [EXP-0075](../EXP-0075/README.md)
drew Dan's and Ken's scenes from their routines. Reading the other 16
routines one at a time is slow, and each routine only sets state that the
same shared code then draws. Hypothesis: the drawing model of those two
experiments (pack pages on NBG0–NBG2 at the register shadow's scrolls,
objects drawn as layout records at the object's origin, colours from the
palette buffer) reproduces every still of every stock ending when it is
given the game's state at that moment. Classic Cammy's project-added ending
stays out (Colin, 2026-12-22).

## Controlled change and prediction

One change against EXP-0075: scrolls, palettes and objects are read from
work RAM at the still's frame instead of being listed by hand from a
routine. Art still comes only from the disc. Prediction: the picture window
of each of the 86 stills of EXP-0072 is equal pixel for pixel. A still that
differs shows a rule the model lacks.

## Inputs, tool versions, and configuration

- `0.BIN`, `ENDING.Z` and `ENDING00.PAK`–`ENDING11.PAK` as in EXP-0073
  (`0.BIN` 291,368 bytes `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d`,
  `ENDING.Z` 107,608 bytes `ed33b131b77005efe624968edc94c9ebeae852aa75a768f2d8a8f6c4dc1a1b20`).
- The 86 stills, `index.csv` and the captured frames `art00`–`art11` of
  EXP-0072.
- Tracer `EXP-0074/trace.py`, unchanged, with the core, firmware and
  checkpoint of EXP-0072; `decode.py` of EXP-0073 as corrected in EXP-0075;
  `scenes.py` of EXP-0074 for the object table.
- SH-2 disassembler from the read-only Night Warriors Deluxe checkout
  (`tools/sh2/disasm.py`, revision `876cd71`, MIT, unchanged).
- Python through `./invenv.sh` with `pillow==13.0.0` and `numpy==2.5.5`.
- Evidence: the 18 trace logs and the 172 RAM dumps the result uses are
  listed in [evidence.tsv](evidence.tsv). RAM is read from the running core
  and was not checked against a stock debugger dump; what checks it here is
  that the drawn screens equal the captured frames.

## Procedure and exact commands

```sh
export ENDINGS_EVIDENCE=local/evidence/EXP-0072
py="./invenv.sh --with pillow==13.0.0 --with numpy==2.5.5 python"

# One line per ending: its ID, then frames F-2, F-1 and F of each still.
./invenv.sh python -I -c '
import csv, collections
frames = collections.defaultdict(list)
for r in csv.DictReader(open("build/endings/index.csv")):
    f = int(r["frame"]); frames[int(r["ending"], 16)] += [f - 2, f - 1, f]
for k, v in sorted(frames.items()): print(k, *v)' > build/EXP-0076/jobs2.txt

# Trace each ending and save high work RAM at those frames (sound is off in
# the core's options; no window opens).
while read -r line; do
  hex=$(printf %02X "${line%% *}")
  $py -u research/experiments/EXP-0074/trace.py $line 2>&1 |
    grep -E '^[0-9]+ |^end' > "local/evidence/EXP-0072/trace-$hex.log"
done < build/EXP-0076/jobs2.txt

$py -B research/experiments/EXP-0076/compose.py build/EXP-0073/files \
  local/evidence/EXP-0072 build/endings/stills build/endings/index.csv \
  build/endings/state
$py -B research/experiments/EXP-0076/facts.py build/EXP-0073/files \
  local/evidence/EXP-0072 local/evidence/EXP-0072 build/endings/index.csv \
  build/endings/state
```

The traces ran six at a time. Akuma's also saved frames 2990–3070 while his
last scene was looked into; the result does not use them.

Correction (EXP-0077, 2026-12-22): the stored `trace-02.log` lacked 17 lines
that two later runs of the same command both print. It was replaced and its
row in `evidence.tsv` updated. No result here reads the logs' lines.

## Observed result and evidence

`compose.py`: "86 stills; equal 100%: 86". `facts.py`: "86 stills; whole
screen rows 0-159 equal: 86" and `{'at_table': 98, 'moved': 0, 'other': 131,
'disc': 92, 'made': 1}`.

| Output (ignored, under `build/endings/state/`) | Bytes | SHA-256 |
| --- | ---: | --- |
| `state.csv` | 12,330 | `d8226485d15059b232b7c2e0897af9b38ef027281cc4648d100a614969345191` |
| `facts.csv` | 4,015 | `3f0da371a7645d5fc726a3a9a74d70d28d9543813f57fb8671327338664432cd` |
| `drawn/` (86 screens, 352x224), `differ/`, `sheet.png` | | |

The first run had 67 stills equal. Each of the others showed one missing
rule; with these five all 86 are equal:

1. **Timing.** A captured frame F shows the register shadow and the objects
   of frame F − 2 and the palette buffer of frame F − 1. This one rule is
   used for every still; no frame is chosen per still.
2. **Object slots.** The list at `0x06052D54` is a stack of *free* slots, so
   it loses live objects once slots are freed and reused (Akuma's last scene
   lost him and the moon). The slots themselves are 40 of `0x90` bytes at
   `0x0604FD84` (set up at `0.BIN` `0x0601BBD2`). A second pool of 24 at
   `0x06051F04` and one of 16 x `0xB0` at `0x06051404` hold nothing live in
   any dump.
3. **Queued flag.** The shared routine `0x0601B964` sets object byte 1 and
   queues the object for drawing (by byte 8 through `0x06049560`; kind 3
   goes to draw list byte 9 at `0x0601B9CA`). An object whose handler has
   not called it yet is not drawn: M. Bison's object `34`.1 waits on a timer
   at +`0x46` while the half face it will draw is still black (64 such
   objects in the dumps).
4. **State 2.** Object byte 4 is the handler's state; in state 2 the
   handlers of types `34` and `75` only call the free routine `0x0601C18C`.
   Such an object is not drawn (4 in the dumps; Rose's fourth still had a
   spark that was already leaving).
5. **Scroll fraction.** NBG0 and NBG1 scrolls are 16.16. The row shown is
   784 − y taken whole, so a fraction of y takes one more row off (Ryu's
   water scene bobs by 1/8 pixel a frame).

The current layout record of an object is also at +`0x7C` (copied from the
animation frame by `0x0601BA04`); it equals the frame's record word for all
748 queued objects in the dumps.

What the 86 stills exercise:

- 229 drawn objects, all kind 3. 98 are type `63`, and every one has the x,
  y, draw list, layer byte and colour word of its entry in the object table
  at `0x0607D674`. 131 are of 16 other types. 8 (Ryu, Rose) have layer byte
  2 and follow the structure at `0x06053538` exactly as EXP-0075 read the
  code. 10 are flipped left to right (byte 11 = 1): tile order and tiles
  mirror about the origin. 11 have byte 12 = `FF`, which adds byte 13 to
  each tile's palette. Colour words: `4000` x131, `5000` x91, `7000` x6,
  `2000` x1; the sprite priority registers give them 3, 3, 1 and 2.
- The display set-up is the same in all 18 endings (character sizes `0101`,
  plane sizes `001F`, maps `1818`, `1410`, `0202`). NBG0 and NBG1 priorities
  are 3 and 2, or 2 and 3. One still (Akuma's second) has NBG0 and NBG1
  off and is drawn by objects alone.
- 93 palette banks on screen differ from the pack's palette. The 16 colours
  of 92 are in `ENDING.Z` as they stand (addresses in `facts.csv`); one
  (Zangief's first still, bank `40`) is in neither file.
- Colour offset registers are non-zero in two stills (Adon's second, a
  white flash on NBG0, NBG1 and sprites; Rose's first, the end of a fade).
  No still has line scroll, zoom or colour calculation on.

| Ending | Stills | Objects | Types | Banks from `ENDING.Z` | Other |
| --- | ---: | ---: | --- | ---: | --- |
| `00` Ryu | 6 | 14 | `63` `73` `74` | 3 | layer 2 objects |
| `01` Ken | 5 | 4 | `24` `63` | 0 | |
| `02` Akuma | 8 | 34 | `63` `76` | 2 | |
| `03` Charlie | 5 | 15 | `33` `63` | 0 | |
| `04` Chun-Li | 4 | 7 | `72` | 2 | |
| `05` Adon | 6 | 14 | `63` `71` | 1 | colour offset |
| `06` Sodom | 3 | 7 | `2E` `63` | 0 | |
| `07` Guy | 4 | 17 | `1D` `63` | 0 | |
| `08` Birdie | 4 | 21 | `2D` `63` | 0 | |
| `09` Rose | 6 | 21 | `63` `75` | 11 | layer 2 objects, colour offset |
| `0A` M. Bison | 4 | 14 | `34` `63` | 24 | |
| `0B` Sagat | 4 | 15 | `1C` `63` | 2 | |
| `0C` Dan | 3 | 5 | `63` | 21 | |
| `0D` Sakura | 6 | 12 | `20` `63` | 0 | |
| `0E` Rolento | 6 | 4 | `2F` | 0 | |
| `0F` Dhalsim | 4 | 5 | `63` `7A` | 0 | |
| `10` Zangief | 4 | 13 | `63` `65` | 26 | one bank not on disc |
| `11` Gen | 4 | 7 | `63` `70` | 0 | |

`state.csv` holds, per still, the scrolls, every object (type, number,
origin, record, colour word, layer, draw list, flip) and the changed banks.

## Conclusion and uncertainty

The hypothesis holds: one drawing model covers all 18 stock endings. Every
picture is now a known stack of disc art (pages, layout records, palettes
from the pack or `ENDING.Z`) at known places, and each part can be drawn on
its own. The EXP-0073 fits (57 of 86 exact) are superseded.

Limits:

- The 16 routines other than Dan's and Ken's were not read. For those
  endings the scrolls, the objects present and the positions of the 131
  objects of other types come from RAM at the still's frame, not from disc
  data. Only stills are covered, not the motion between them.
- RAM comes from the libretro core and was not checked against a stock
  debugger dump; the pixel-equal screens are the check. Emulator only.
- Measured, not read from code: the 2 and 1 frame delays, 784, draw list 7
  first, the black back screen, the flip mirror and the byte 12/13 palette
  rule. State 2 was read for types `34` and `75` only.
- Not exercised by any still, so not drawn (`compose.py` stops on them):
  object kinds other than 3, vertical flip, byte 12 values other than `FF`.
  Layer bytes 1 and 3 are drawn as read but untested.
- NBG3 (the text) is not drawn; rows 160–223 are not compared.

## Reproduction

Run the commands above after EXP-0073's extraction and EXP-0072's captures
and stills. `compose.py` runs a synthetic check of the object rules first.
