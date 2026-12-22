# EXP-0075 — Ken's ending scenes drawn from his scene routine

Task: ART-005
Status: DONE
Confidence: SUPPORTED (two endings of 18 now draw from disc data; Ken's five stills equal pixel for pixel; emulator only)

## Observation and hypothesis

[EXP-0074](../EXP-0074/README.md) drew Dan's scenes from his routine. A
scan of the 18 routines showed that most also make objects of types other
than `63`, and EXP-0073's fits put Ken's sprites 80 pixels away from where
the EXP-0074 rule would. Hypothesis: the same model, given what Ken's
routine (`0x060665A8`) and his type-`24` object handler write, draws Ken's
scenes exactly.

## Controlled change and prediction

No image byte changed. Prediction: [scenes.py](../EXP-0074/scenes.py) with
Ken's facts added gives the picture window of each of his five stills pixel
for pixel, and still gives Dan's.

## Inputs, tool versions, and configuration

- `0.BIN` and `ENDING.Z` as in EXP-0073; `ENDING01.PAK` 225,280 bytes
  `b3ab3c224eaeb2e4f6b396c16336a9f56bee158c02e459252c422c2e1649f4fe`.
- Stills `01-Ken-01`–`05` and `index.csv` from EXP-0072 (frames 294, 1276,
  1872, 2047, 3064 of Ken's ending).
- Disassembler, tracer, core and Python packages as in EXP-0074. The tracer
  ran with fighter ID 1 and saved work RAM at the five still frames; as
  there, RAM reads are leads only.

## Procedure and exact commands

```sh
py() { ./invenv.sh --with pillow==13.0.0 --with numpy==2.5.5 python -B "$@"; }
ENDINGS_EVIDENCE=local/evidence/EXP-0072 py -u research/experiments/EXP-0074/trace.py \
  1 294 1276 1872 2047 3064 2>&1 | grep -E '^[0-9]+ |^end' \
  > local/evidence/EXP-0072/trace-01.log
python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py build/EXP-0073/files/ENDING.Z \
  --base 0x06066000 --start 0x060665A8 --end 0x060669EC
py research/experiments/EXP-0073/decode.py build/EXP-0073/files build/endings/packs
py research/experiments/EXP-0073/match.py build/EXP-0073/files > build/EXP-0073/match.log
py research/experiments/EXP-0074/scenes.py build/EXP-0073/files build/endings/scenes \
  build/endings/stills build/endings/index.csv
```

## Observed result and evidence

**Ken's routine** (`0x060665A8`–`0x060669EB`) steps through
`0x06078FF4[word 0x0604F36C]`. What it has written when each scene shows,
and the frame the trace saw the write:

| Scene | Code | NBG0 scroll | NBG1 scroll | NBG2 scroll | Object | Trace |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `060665BC` | `10`, `300` | `10`, `300` | `10`, `100` | type `63` number 10 | 276 |
| 2 | `060666D4` | `20`, `200` | unchanged | `10`, `0` | type `63` number 11 | 1257 |
| 3 | `0606676A` | `10`, `100` | `10`, `200` | unchanged | type `24` number 0 | 1853 |
| 4 | `06066824` | unchanged | unchanged | unchanged | byte `FF` to that object `+72` | 2045 |
| 5 | `06066880` | 0, 0 | 0, 0 | unchanged | none | 2449 |
| 6 | `060668EC` | `210`, `2F0` | unchanged | `10`, `0` | none | 3045 |

Scenes 2, 3, 5 and 6 first call `0x0601BE86`; the object slot `0x06051374`
then holds the next scene's object, so that call frees the objects (the
routine itself was not read). Scene 5 shows nothing: both planes are empty
there, the window is black and there is no text.

Every frame the routine also copies the three scroll positions into
`0x060534B8` (NBG2), `0x06053538` (NBG0) and `0x060535B8` (NBG1). Those
are the structures `0x06046580[layer byte]` selects in the origin routine,
so an object with layer byte 2 follows NBG0. Dan's routine has no such
copy. Not tested: Ken makes no such object.

**Object types.** The handler of an object type is `0x060425B4[type]` in
`0.BIN` (type `63` → `0x0606D510`). Ken's type `24` (`0x0606EAE8`) takes
nothing from the EXP-0074 table: it sets x `C0`, y `90`, colour word `4000`
and draw list 4 itself, shows the animation at `[0x0607D338]` (record
`0114`), and once `+72` is set the one at `[0x0607D33C]` (record `0178`).
A pattern scan of the 18 routines finds types `1C`, `1D`, `20`, `24`, `2F`,
`33`, `34`, `65`, `66`, `70`–`74` and `7A` beside `63`; only Dan, Sodom and
Birdie use `63` alone. The scan was not checked by hand, and a type value
2 it reports in eight routines is not resolved.

**Placement tables: a correction to EXP-0073.** In RAM Ken's object 10
has the same origin as Dan's object 9 (`B0`, `90`), yet the fit put its
record 80 pixels from where the EXP-0074 rule did. The record drawer (`0.BIN` `0x06012FB6`–`0x06013016` for the first tile,
`0x06012F44`–`0x06012FB0` after) reads a placement table as x, y and tiles
− 1 of the first run, then (dx, cmd) per run: `cmd >> 6` pixels down and
`(cmd & 0x3F) + 1` tiles. EXP-0073's `decode.py` took the first two words
as y then x. The swap moved every record by (y − x, x − y) of its own
start, which EXP-0074's measured offsets (−32, 256) hid for Dan's one
record. Fixed in `decode.py`: an object's tiles now start from the origin
the code gives, (x − 16, 240 − y), with no measured offset. In all 350
records `cmd`'s upper bits are `0400` or 0, so the record pictures and
`match.csv` (`0d4235b8…cd30879`) are unchanged; `records.csv`'s `x` and `y`
columns changed (13,405 bytes,
`4d291e160668287b9f54b07ec9c7d98a80c45e8e13912a0614c205d6b9ed405c`).

**Result.**

| Scene | Window from NBG2 (screen) | Still | Window pixels equal |
| --- | --- | --- | ---: |
| Ken 1 | 80, 16, 192x128 | `01-Ken-01` | 24,576 of 24,576 |
| Ken 2 | 80, 16, 192x112 | `01-Ken-02` | 21,504 of 21,504 |
| Ken 3 | 80, 16, 192x112 | `01-Ken-03` | 21,504 of 21,504 |
| Ken 4 | 80, 16, 192x112 | `01-Ken-04` | 21,504 of 21,504 |
| Ken 5 | 80, 16, 192x112 | none | black, as frame 2446 |
| Ken 6 | 80, 16, 192x112 | `01-Ken-05` | 21,504 of 21,504 |
| Dan 1–3 | as EXP-0074 | `0C-Dan-01`–`03` | all equal |

Each window equals the curated crop. Against the full captured frames (294,
1276, 1872, 2047, 2446, 3064) rows 0–159 of the screen are equal in all six
scenes; only the text glyphs differ. Ken's scene 2 was 97.4% in EXP-0073's
fit. Pixels no layer draws are painted black, as the captures show them;
the back screen colour was not read from code.

**Other endings.** With the corrected rule, 58 of the 149 sprite records
EXP-0073 fitted (400 pixels or more) already sit exactly where a type-`63`
table object that shows them would put them. 35 sit elsewhere and 56 are
shown by no table object: other types, objects that move or follow a layer,
or another fighter's object with the same record offset.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `build/endings/scenes/01-Ken-scene1.png` | 14712 | `836b0981e43ad4493e08f5605711ce6f302987b63e815a0403b520895f7f15f2` |
| `…/01-Ken-scene2.png` | 11562 | `c4415122ec5a814e9fedac00609a7991a7e1cddaaf44c5b61bf32776a7c1b81a` |
| `…/01-Ken-scene3.png` | 10618 | `d2803162696d4bf671eb649d07b2670da5671df7e6126ff3aa0f259a5688a0fc` |
| `…/01-Ken-scene4.png` | 10577 | `f2013d84550e257d04b0739ad032e7ebe2ad15919e3086d5bc44d0ac9e0b0774` |
| `…/01-Ken-scene5.png` | 3216 | `e7331e21618f218c02f7bd03b7e85e48ba81d1d7543ded3c739b9de5eda550f4` |
| `…/01-Ken-scene6.png` | 11126 | `32b77e49a95b43c441be3b38f12616c567ea0c45de6e99bc6e5d0a43a729bb02` |
| `local/evidence/EXP-0072/trace-01.log` | | `ddb19a737d08b1d24549803fb5d47ac2eabbe02504267b134199f2f83634f029` |

## Conclusion and uncertainty

The hypothesis holds: Ken's six scenes draw from `0.BIN`, `ENDING.Z` and his
pack, and the model needed no new rule, only the corrected placement read
and one more object type.

Limits:

- Two endings of 18. Each other object type needs its handler read; objects
  that follow a layer or move are untested.
- Scene facts are entered by hand and asserted against the bytes.
- 784, the common display set-up, the sprite priority for colour words
  `4xxx` and `5xxx` and the black back screen come from the trace or the
  captures, not from code.
- Scene 5 has no still. The capture keeps a frame only when it differs from
  the one before, and none did from frame 2446 (the end of the fade-out
  before scene 5) to 3048, so frame 2446 is what scene 5 shows.
- Resting state only: fades and text are not drawn.
- Emulator only.

## Reproduction

Run the commands above after EXP-0073's extraction and EXP-0072's stills.
`scenes.py` stops if a byte it relies on differs.
