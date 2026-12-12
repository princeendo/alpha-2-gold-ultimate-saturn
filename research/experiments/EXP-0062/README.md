# EXP-0062 — Bison's colours across Start-press cycles (CAM-025)

Task: CAM-025
Status: REJECTED in Mednafen (no divergence found); the hardware symptom is
still open
Confidence: CONFIRMED for Mednafen 1.32.1, no cart, P1 and P2; not tested on
a physical Saturn

Plan: [CAM023-TEST hardware plan, CAM-025](../../../docs/superpowers/plans/2026-12-11-cam023-hardware.md).

## Observation and hypothesis

Colin on CAM023-TEST (`research_log.md`): "Further cycling left Bison's
colours looking wrong." Hypothesis, from the plan: once Classic Cammy has
been shown, stale Cammy colours remain in a bank that one of Bison's forms
draws from on a later return. EXP-0056 gives Cammy private banks (`0x30`,
`0x31`, `0x4E`, `0x4F`, `0x7A`, `0x7C`) and switches her small sprite to
add mode, so it is a plausible source.

## Inputs, tool versions, and configuration

- EXP-0061 image (Track 1 `8c6db677…bac02140`), from roster checkpoint
  EXP-0061 `built/roster.mc0`.
- Stock reference: EXP-0054 image, from EXP-0056 `gateA/roster.mc0`. It has
  classic Cammy but none of EXP-0056's select-screen code.
- Mednafen 1.32.1 agent build, `EXP-0028/launch.sh` (isolated `gold-us`
  profile, dummy SDL, `-sound.volume 0`), no cart.

Scripts: [cycle_banks.py](cycle_banks.py) `87272140…483b5c06`,
[compare.py](compare.py) `a8b2230b…af4621a9`.

## Method

`cycle_banks.py RUN 24 [p2]` unlocks the roster and moves the side to the
Bison cell. P2 first joins with Start, then moves left, left and down three
times from Ken. It then presses Start 24 times, 6 frames held and 60 idle,
which is four full cycles (`0A → 18 → 1E → 1E`+mark → `0A → 18`). After each
press it saves:

- both CRAM shadows (`0x06053C0C`, 8 KiB in all);
- the VDP1 sprite commands (COLR gives each sprite's bank);
- a screenshot.

`compare.py` compares every display of a form with that form's first
display. It reports which palette banks changed, which of those the screen
draws from, and any drawn bank that appeared or disappeared.

## Observed result

The two `cycle.log` files are identical (`18c3016f…90e88f47`). Both sides
reach every form four times.

- **Drawn banks** (`p1/compare.log` `890b1cc4…ba62cb12`,
  `p2/compare.log` `42d65a3e…7fe076c6`):
  - Both Bison forms draw from the same banks on every return as on first
    display, on both sides. Bison never draws from Cammy's banks.
  - Cammy's forms draw `30`/`4E`/`7C` (P1) or `31`/`4F`/`7A` (P2) as
    designed.
- **Palette words:** banks that differ between matched displays fall into
  two groups:
  - `40`–`47` and `7D`/`7E`. These also change between Cammy's own
    matched displays, so they are animation: the background, the cursor
    and the 2P marker. Of these, the screen draws only `7D` and `7E`.
  - Cammy's private banks. They keep her colours after you leave her, but
    nothing else draws them.
  - None of Bison's banks (`60`–`79`) ever differs.
- **Stock reference** (`ref-p1/cycle.log` `85269361…fc20bd53`, one cycle
  and a half): banks other than Cammy's and the animated ones match the new
  image exactly. This holds for Bison and Classic Bison, at first display,
  first return, and fourth return.
- **Screens** (`returns-sheet.png` `8c335d40…48d8991d`): first display and
  fourth return of both forms look the same on both sides.

## Conclusion

Rejected for Mednafen. Through four cycles on either side, neither Bison
form's colours change, and both match the reference image without the
select cue. The stale Cammy banks are real but never drawn for Bison.

The hardware report therefore has a cause that Mednafen does not model, or
a different trigger. Candidates, none tested:

- CRAM upload timing on the console (EXP-0056's `fill` writes both shadows
  and sets the upload flag, and its add-mode switch waits on that flag);
- a sequence other than single presses, such as moving the cursor away and
  back or P1 and P2 together;
- a different image than the one assumed (the plan asks to confirm the
  tested image by hash).

The next step needs Colin's description: which form looked wrong, which
part (portrait, small sprite or both), what it looked like, and the input
sequence.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0062
img="$PWD/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2).cue"
for s in p1 p2; do
  mkdir -p $ev/$s && cp local/evidence/EXP-0061/built/roster.mc0 $ev/$s/
  bash research/experiments/EXP-0028/launch.sh $ev/$s "$img"
done
./invenv.sh python -B research/experiments/EXP-0062/cycle_banks.py $ev/p1 24 > $ev/p1/cycle.log
./invenv.sh python -B research/experiments/EXP-0062/cycle_banks.py $ev/p2 24 p2 > $ev/p2/cycle.log
./invenv.sh python -B research/experiments/EXP-0062/compare.py $ev/p1 > $ev/p1/compare.log
# reference: EXP-0054 image, EXP-0056 gateA/roster.mc0, 6 presses into $ev/ref-p1
```
