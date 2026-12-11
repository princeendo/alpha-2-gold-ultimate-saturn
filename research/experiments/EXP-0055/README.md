# EXP-0055 — Reproduce the classic Cammy play reports (CAM-018, CAM-019, CAM-020)

Task: CAM-018, CAM-019, CAM-020
Status: DONE
Confidence: VERIFIED in Mednafen (observation only; no image byte changed)

## Observation and hypothesis

Colin reported from play on 2026-12-10 (TASKS.md): the third Start press
on the Bison cell (classic Cammy) changes nothing on the select screen
(CAM-018); her beret is not red on the next-opponent map (CAM-019) or in
the portrait next to the round timer (CAM-020). Hypothesis: all three
reproduce in Mednafen on the default image, with regular Cammy unchanged.

## Change and configuration

No image change. Harness only: `EXP-0025/arcade_run.py select classic`
presses Start three times on the Bison cell (CAM-015's classic mark `9E`)
and every `select` now saves `press-N.png` after each press;
`EXP-0027/cammy_checks.sh` accepts `classic`.

Image: the EXP-0054 default build, Track 1 `e946180b…ff00`. Mednafen 1.32.1
agent build through `EXP-0025/launch.sh` (isolated `gold-us` profile, dummy
SDL drivers, `-sound.volume 0`), no cart. `arcade_run.py` `322873c1…abd0`,
`cammy_checks.sh` `76bc512b…04e9`.

## Observed result

| Screen | Classic Cammy | Regular Cammy (control) |
| --- | --- | --- |
| Select, after her last press (`press-3.png` `d0fbc8d1…4982`; control `press-2.png` `20d9996c…7435`) | Same as regular: blue suit and beret on the large portrait and the small sprite. Of the 40 commonest colours in that region, 40 match the control and none is green. | Blue |
| Fight, HUD portrait by the timer (`fight1-active.png` `6b4ba9fa…c435`; control `fe0c7c58…c435`) | Green suit, **green** beret | Blue suit, blue beret |
| Next-opponent map (`first-015.png` `8cddd78e…c67f`; control `first-014.png` `96a1fabf…161d`) | Green suit, **green** beret | Blue suit, blue beret |
| Fight sprite | Green suit (red beret as in EXP-0051) | Blue |

Both runs selected ID `1E` (`0x0604F626`) and won the first match (logs
`classic-first.log` `d3229665…d0b6`, `cammy-first.log` `e00a0a6e…b417`).
The classic run's course differs (`48` against `00`), as CAM-015 expects.
Side by side: `compare.png` `f6e6650c…787d`, zoomed `zoom.png`
`256d6b0f…9911` (all under `local/evidence/EXP-0055/`).

## Conclusion and uncertainty

All three reports reproduce. The select screen does not react to the classic
mark at all. The map figure and the HUD portrait take classic Cammy's suit
colours but not the red beret: consistent with D-067 (beret and suit share
colour indices 8–C) and D-068 (the red beret is an extra part drawn only for
fight sprites). Not checked: 4 MiB, P2, the WINNER and continue screens, and
which code draws the map figure and HUD portrait.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0055
cue="$PWD/build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2).cue"
for f in classic cammy; do
  run=$ev/$f-none
  bash research/experiments/EXP-0025/launch.sh $run "$cue"
  ./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py $run select $f --unlock > $ev/$f-select.log
  ./invenv.sh python -B research/experiments/EXP-0026/observe.py $run first 5000 'load fight1-active' win > $ev/$f-first.log
  kill "$(cat $run/mednafen.pid)" "$(cat $run/fifo-holder.pid)"
done
```
