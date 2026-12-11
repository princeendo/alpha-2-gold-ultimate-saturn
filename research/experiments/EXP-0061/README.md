# EXP-0061 — The silent Start press on the Bison cell (CAM-024)

Task: CAM-024
Status: DONE (cause found, fix built and accepted in Mednafen)
Confidence: CONFIRMED in Mednafen 1.32.1 (no cart, P1 Arcade); no physical
Saturn run

Plan: [CAM023-TEST hardware plan, CAM-024](../../../docs/superpowers/plans/2026-12-11-cam023-hardware.md).

## Observation and hypothesis

Colin on CAM023-TEST (`research_log.md`): Start was silent on classic
Cammy, while Bison, Classic Bison and Alpha Cammy had audible cues.
Hypothesis: the press that turns Alpha Cammy into classic Cammy issues no
sound request at all, because classic Cammy keeps fighter ID `1E` and only
sets the mark (EXP-0047). That would make it a request problem, not a
playback problem.

## Inputs, tool versions, and configuration

EXP-0060 image (Track 1 `a53d52e9…7186f1b3`), Mednafen 1.32.1 agent build,
isolated `gold-us` profile, dummy SDL, `-sound.volume 0`, no cart. Roster
checkpoint: EXP-0060 `checks/classic-none-clear/roster.mc0` (Arcade roster
of that image). The audio passes run under `EXP-0028/launch.sh` with
`GOLD_SOUNDRECORD` (emulated sound on, output muted, 48 kHz WAV).

Scripts: [press_sounds.py](press_sounds.py) `35ee12fb…8439e3eb`,
[start_cue.py](start_cue.py) `6129a59b…255a640d`,
[onsets.py](onsets.py) `27a5c9a2…52ab8044`. Python packages: numpy 2.5.5
(onsets only).

## Task 1: which press is silent, and is it a request problem?

`press_sounds.py RUN 12` unlocks the roster, moves P1 to the Bison cell and
presses Start 12 times, 6 frames held and 60 frames idle, which covers two
full cycles (count 0–5, twice). A log-mode write watch on the sound ring's
write index `0x060494A8` records each request. After each press, the script
logs P1's fighter byte, the classic mark, the count, the requests and the
new ring records, and saves a screenshot. (`run/presses.log`
`53c2778f…8d928b3a`):

| Press | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Form after | Classic Bison `18` | Alpha Cammy `1E` | **Classic Cammy** `1E`+mark | Bison `0A` | `18` | `0A` | `18` | `1E` | **classic** | `0A` | `18` | `0A` |
| Requests | 1 | 1 | **0** | 1 | 1 | 1 | 1 | 1 | **0** | 1 | 1 | 1 |

Every request has the same record, `00 40 00 00 00 00`. It comes from
`SELECT.Z` `0x060680D8` (`jsr 0x06019160`, PR `0x060680DC`; r4 = 0, r5 =
slot `+0xA1`, r6 = `0x40`). Only the Alpha → classic press is silent, in
both cycles. Leaving classic (press 4 or 10, to Bison) does queue the
sound.

**Cause.** After the cursor handler, `SELECT.Z` `0x060680BA` compares the
slot's fighter byte (`+0xA2`) with the press object's previous one (`+3`).
Only on a change does it queue the sound and refresh the object. Classic
Cammy is `1E` plus the mark at `+0x11F`, so that press changes no fighter
byte and requests nothing. The fault is in the request, not in playback,
so no playback investigation is needed.

## Task 2: the fix

EXP-0056's `common` stub (in the grown `SELECT.Z`) already detects the
press. In the trigger state, it compares the slot's key (0 other, 1 Cammy,
2 classic) with the last key for the object's kind and side. On a change,
it stores the key and sets the object's `+3` to `FF`. The fix reuses that
change step:

| Location | Original | Replacement | Purpose |
| --- | --- | --- | --- |
| `SELECT.Z` `0x0608B310` (file `0x25310`) | `22C0 E0FF 80E3` (`mov.b r12,@r2; mov #-1,r0; mov.b r0,@(3,r14)`) | `B188 22C0 0009` (`bsr cue; mov.b r12,@r2; nop`) | call `cue` on a key change |
| `SELECT.Z` `0x0608B624..0x0608B65B` (appended, 56 bytes) | (past the end of the file) | `cue`, listed in `start_cue.py` | set `+3` = `FF` as before; for the portrait object (kind 1) going from key 1 to key 2, tail-call `0x06019160` with the stock arguments |

The grown `SELECT.Z` goes from 153,124 to 153,180 bytes and still fills 75
sectors. `cue` lies in `0x0608B2C0..0x0608F2BF`, which EXP-0056 showed has
no CPU access on the select screen. It is reloaded with `SELECT.Z`. Only
one object kind requests the sound, so each press queues at most one.

**RAM proof** (`press_sounds.py RUN 12 60 poke` writes `start_cue.build`
of the `SELECT.Z` in RAM, fresh process; `poke/presses.log`
`b4ae9f74…c8a7e738`): all 12 presses give one request each, all
`00 40 00 00 00 00`. Presses 3 and 9 come from `cue` (PR `0x0608B314`) and
the rest from the stock site. IDs, marks and counts match the stock run.

**Audio** (`audio-stock`, `audio-poke`: the same two passes, recorded;
`onsets.log` `ea3e128b…9116d62f`). `onsets.py` shifts the fix recording onto
the stock recording by cross-correlating the 4 s before any press (−5,616
samples, −7.01 frames: the poke run's head start), subtracts the two, and
measures 0.5 s after each request:

| Press | 1 | 2 | **3** | 4 | 5 | 6 | 7 | 8 | **9** | 10 | 11 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Difference RMS | 166 | 174 | **2,889** | 307 | 214 | 203 | 284 | 169 | **2,868** | 301 | 629 | 636 |
| Stock signal RMS | 4,369 | 4,364 | 3,958 | 4,978 | 3,472 | 4,432 | 5,720 | 3,220 | 2,133 | 4,980 | 4,265 | 4,631 |

The fix adds sound only at presses 3 and 9, at the same level both times.
Elsewhere, the two recordings differ only by drift (lead-in 751). WAVs:
stock `1011feff…a2d2cd24`, fix `af33bd62…883921cf`. All 13 screenshots
(`press-00`…`press-12`) are byte-identical between the two passes, so the
visual sequence is unchanged.

### Build

```sh
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 --with pillow==13.0.0 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  build/EXP-0061/image local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin > $ev/build-image.log
# control: build/EXP-0061/control ... --start-cue off > $ev/build-control.log
```

- Image: Track 1 `8c6db677f61ef7485b0934b4204d69afc8b3081264d59e502b9aa949bac02140`
  (`build-image.log` `ca731e00…9563309d`; `SELECT.Z` 153,180 bytes
  `e41011a9…db761028` at LBA 204992).
- Control (`--start-cue off`): `a53d52e9…7186f1b3`, which is the EXP-0060 image.
- They differ in two sectors. Sector 28 is the directory record (2 bytes:
  the size of `SELECT.Z`). Sector 205066 is the last sector of `SELECT.Z`
  (59 user-data bytes). EDC/ECC changes in both.
- `build_combined.py` `c23fd49c…a4212077` adds `--start-cue {on,off}`, on by
  default with `--select-cue on`.

### Acceptance

- Built image, no poke (`built-press/presses.log` `30c34edd…accc61ec`, roster
  from the image's own `arcade_run.py`): the same 12 requests as the RAM
  proof.
- `cammy_checks.sh` on the image, no cart: both runs exit 0 with no
  exceptions and reach `2.1.0.0`. Classic Cammy does so at frame 42,534
  (`checks-classic-none.log` `13dee491…6b9155be`) and plain Cammy at
  42,052 (`checks-cammy-none.log` `1824d086…eb323ef3`).

## Conclusion

The silent transition is Alpha Cammy → classic Cammy. The stock select code
queues the press sound only when the fighter byte changes, and classic
Cammy shares Alpha Cammy's `1E`. The fix queues the same sound request on
that press, so all six transitions now play the normal cue once.

Not covered: P2 pressing on its own side (the code is per side, but no
pass drove it), Training and Versus, other carts, and a physical Saturn.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0061
img="$PWD/build/EXP-0060/image/Street Fighter Collection (USA) (Disc 2).cue"
mkdir -p $ev/run && cp local/evidence/EXP-0060/checks/classic-none-clear/roster.mc0 $ev/run/
bash research/experiments/EXP-0025/launch.sh $ev/run "$img"
./invenv.sh python -B research/experiments/EXP-0061/press_sounds.py $ev/run 12 > $ev/run/presses.log
# fix in RAM: same with $ev/poke and "12 60 poke"
# audio: EXP-0028/launch.sh with GOLD_SOUNDRECORD=$ev/audio-{stock,poke}/presses.wav, then
./invenv.sh --with numpy==2.5.5 python -B research/experiments/EXP-0061/onsets.py \
  $ev/audio-stock/presses.log $ev/audio-stock/presses.wav \
  $ev/audio-poke/presses.log $ev/audio-poke/presses.wav > $ev/onsets.log
bash research/experiments/EXP-0027/cammy_checks.sh "$PWD/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2).cue" $ev/checks none classic
bash research/experiments/EXP-0027/cammy_checks.sh "$PWD/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2).cue" $ev/checks none cammy
```
