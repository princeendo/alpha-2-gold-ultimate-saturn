# EXP-0068 — Classic Cammy's colours on the continue and name-entry figure

Tasks: CAM-030, CAM-029
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

EXP-0065's audit found classic Cammy's figure blue with a red beret on the
continue screen until Start is pressed, and green with a lilac beret at name
entry. Static reading of the stock `0.BIN` (NWD `tools/sh2/disasm.py` at
`876cd71`, MIT, unchanged; the commands are in Reproduction) and one memory
dump of each screen (`local/evidence/EXP-0067/figures/`):

- One routine, `0x06022648..0x060226CD`, sets up the figure's colours for both
  screens. It makes six written-out calls of the 32-byte copy `0x06028548` from
  a palette table that `CONT.Z` puts in VDP1 VRAM at `0x05C57FAC`: entry
  5 + ID + 31 × variant (the human's dimmed palette) to bank `0x67`, and
  entries 0–4 to `0x60`, `0x62`, `0x63`, `0x66` and `0x7A`. It does not read the
  classic mark. Bank `0x67` later takes the fight palette, which is green for
  classic.
- The figure's beret is drawn by EXP-0051's overlay cells in bank `0x51`. The
  routine does not load that bank. After a fight it still holds the reds; after
  the ending it holds the ending's colours.

Hypothesis: letting this routine load a dimmed green palette and the reds when
the human's classic mark (`+0x11F` = 1) is set gives the figure a green suit
from its first frame on both screens, makes the overlay cells red wherever they
are drawn, and changes nothing for anyone else.

## Controlled change and prediction

One option, `build_combined.py --figure-colours` (on by default with
`--select-cue on`), built by [figure_colours.py](figure_colours.py).

| Location | Original | Replacement | Purpose |
|---|---|---|---|
| `0.BIN` bus `0x06022648..0x060226CD` (file `0x1A648`) | `2FE6 2FD6 2FC6 4F22 D522 D326 6030 C801 8901 A002 6453 9436 345C 9036 DD22 054C DC22 655C DE22 702A 034C 6233 4308 4308 4300 3328 353C 4508 9328 4508 6453 7450 4400 34DC 65C3 4E0B 353C 64D3 4E0B 65C3 64D3 7420 65C3 4E0B 7540 64D3 7440 65C3 4E0B 7560 9313 65C3 64D3 7460 4E0B 353C 940E 34DC D50F 930C 4E0B 353C 4F26 6CF6 6DF6 000B 6EF6` | `2FE6 2FD6 2FC6 2FB6 4F22 DD22 D325 6030 C801 8B01 9037 3D0C 9037 05DC 702A 0CDC 7053 00DC 63C3 4C08 4C08 4C00 3C38 3C5C 7C05 EB06 8801 8B05 6053 881E 8B02 EC60 4C00 7B01 C70C 6E03 E507 64CC 4408 4408 4400 4508 4508 4500 D313 343C D313 D214 420B 353C 6CE4 4B10 8FEF 65E4 4F26 6BF6 6CF6 6DF6 000B 6EF6 0000 0102 0203 0306 041A C1F1 FFFF` | The six copies as a loop over a table at `0x060226C0`; for ID `1E` with mark 1, entry 192 instead of her own and entry 193 to bank `0x51` |
| `CONT.Z` `0x3FAC..0x3FEB` (VRAM `0x05C597AC`) | 64 × `FF` | `B14C 8842 DA98 B992 A90E 98CA 9086 9084 A5A9 9927 90E5 8883 8043 988E E254 91D0 0000 0000 0000 0000 0000 0000 0000 0000 801F 801A 8015 8010 800A 0000 0000 0000` | Table entry 192: her stock dimmed palette with a green suit ramp (indices 8–C); entry 193: the reds of EXP-0056 (indices 8–C) |

The green ramp was darkened by hand from classic's fight greens, about as much
as the table darkens the stock blues. The literals after the routine stay in
place. `changes.log` lists every differing run; no other file on the disc
differs.

Prediction: classic's figure is green with a red beret on both screens, with no
cart and 4 MiB, and still lights up to her fight colours after Start; every
other fighter's and regular Cammy's copies are the stock ones; full runs still
reach the title.

## Inputs, tool versions, and configuration

| Input | SHA-256 | Bytes |
|---|---|---|
| `EXP-0027/build_combined.py` (as built) | `e53a4b0c…b72b9623` | 36,072 |
| `EXP-0025/launch.sh` | `57215320…be1a9ecf` | 1,766 |
| `CONT.Z` | `39ba4611…912de4d2` | 26,623 |
| `0.BIN` | `01f65b36…bf64537d` | 291,368 |
| `figure_colours.py` (as built) | `fa517f8d…614640ee` | 6,240 |
| `build.sh` (as run) | `4efd4817…87490b54` | 976 |
| `equivalence.py` | `4aef7fbb…e011f691` | 2,888 |
| `figures.py` (`late-*` legs) | `9337a9e6…cb6b23d2` | 3,840 |
| `run.sh` (as run) | `7638937b…c067b69e` | 1,522 |

The builder's other inputs, the BIOS, the Mednafen 1.32.1 agent build, the
emulator profile, the reused NWD and `sor_collection_saturn` tools and all tool
versions are EXP-0067's, unchanged. Every run goes through EXP-0025
`launch.sh`: isolated profile, dummy SDL, `-sound.volume 0`. Run date
2026-12-21.

## Procedure and exact commands

Commands are in [Reproduction](#reproduction).

1. `build.sh` builds the image and the control (`--figure-colours off`).
2. `equivalence.py` runs the stock and built routine in the unit tests' SH-2
   model for every ID, variant, mark and side.
3. `run.sh`, from a cold boot: select the fighter, lose the first match and
   watch the countdown run out, lose again and press Start, win every round to
   the title, and capture the name entry from the Bison fight of that clear.
   Runs: classic on the image with no cart and 4 MiB, regular Cammy on the
   image, classic on the control.

Rounds are decided by debugger writes of life and the round timer
(`figures.py`, `observe.py`), not by play.

## Observed result and evidence

- **Build.** Image Track 1 `31a0c727…f412d60b`; control `6f7d429e…942834c1`, the
  EXP-0067 image. They differ in sectors 82 (`0.BIN`) and 19082 (`CONT.Z`).
- **Other fighters.** `equivalence.py`: 732 cases equal, 12 classic Cammy cases
  as designed (variants 0-5; before review round 23 only 0 and 1). With the control as the built file it stops at classic, as it
  should.
- **Continue.** By eye, classic is green with a red beret for the whole
  countdown and after Start, when she lights up to her fight green
  (`over-0320.png`, `continue-0420.png`), with no cart and 4 MiB. The control
  is blue until Start. Regular Cammy is blue with a blue beret.
- **GAME OVER.** The figure stays on screen for under 100 frames after the
  countdown. Classic's suit is green there (blue on the control). Her beret is
  red in the first shot (`late-classic-none/over-1460.png`) and green in the
  next (`over-1480.png`): her pose changes to frame entries `BE00` and `BE10`,
  which have no beret overlay (EXP-0051), so this option cannot colour it. The
  control shows the same with blue. This is a gap in the overlay set: CAM-033.
- **Name entry.** By eye, classic is green with a red beret from the first shot
  that shows her, 10 frames in (`entry-0010.png`), with no cart and 4 MiB. The
  control's beret is lilac, and regular Cammy is blue. Bank `0x51` holds the
  reds in all of classic's shots; on the control it holds the same leftover
  colours as in regular Cammy's run.
- **Runs.** All four reached the title with no hit on the exception vectors that
  `observe.py` watches.
- The control's first name-entry shot (`entry-0002`) has bank `0x67` part-way
  from the dimmed blue to the fight green: the blue jacket EXP-0065 saw in that
  state's first frame was this routine's stock palette being lit up.
- After the builds, round 16 changed only docstrings in `build_combined.py` and
  `figure_colours.py`. EXP-0069 added `--pose-berets off` to both builds in
  `build.sh` (then `5a8ac11a…39b151eb`, 1,031 B; with EXP-0070's and EXP-0071's `--classic-ending off --ending-palettes off` now
  `e856bd39…77731bee`, 1,127 B, rerun on 2026-12-22: both images reproduced); its control
  reproduces this image.
- Script versions: the cold-boot runs took their shots with earlier versions of
  `figures.py` (fewer shot times; `cammy-none`'s `over` and `continue` before the
  shots after Start were added; not kept). After review round 16 the `over` and
  `continue` legs were taken again with the version above, from each run's
  `fight1-active.mc0`, into the `late-*` folders. `pose/pose.log` logs the
  record pointer `+0x18` on the image from the lost match to the end of GAME OVER (main state `1.7.0.0`; hand-run,
  script not kept). Round 17 made `figures.py` fail when GAME OVER is not
  reached, round 19 refuse a missing frame number, and round 21 `start` fail when
  the continue is not accepted (then `f37d051e…618e3e42`, 3,954 B; run in EXP-0069).
  Round 24 made it drop a shot due within two frames of the press (now
  `f744cc56…e509abd5`, 4,112 B; tried at frame 319 in `EXP-0069/start-r24/`).
  Round 26 made `run.sh` require the ending in the clear (now `754ec506…d8fd27f6`, 1,610 B;
  the cited clear logs show it). Round 27
  made `figures.py … win` fail when the match is lost (now `26a87b3c…b8f3a345`, 4,287 B; tried in
  `EXP-0069/entry-r27/`; every shot in the cited `entry.log` is state 1.4).
  Round 28 made it drop a shot due three frames after Start (now `22a1d495…ace9bbfd`, 4,291 B; `EXP-0069/start-r28/`).

| Evidence (`local/evidence/EXP-0068/`) | SHA-256 | Bytes |
|---|---|---|
| `build/build-image.log` | `f01e9c1a…6ae0b066` | 13,759 |
| `build/build-control.log` | `3003d883…453f641c` | 13,675 |
| `build/tracks.sha256` | `d8deb350…7c96424b` | 286 |
| `changes.log` | `891fd842…aa4496e8` | 191 |
| `classic-none/select.log` | `4e8d47c6…4db32a76` | 147 |
| `classic-none/fight1-active.mc0` | `3a6fe2f6…8f9c49ed` | 2,373,750 |
| `classic-none/over.log` | `610f4645…3db3dbee` | 9,381 |
| `classic-none/continue.log` | `a642317a…f8d029f7` | 8,035 |
| `classic-none/observe.log` | `739afd3f…163292ed` | 27,222 |
| `classic-none/clear-vs0a.mc0` | `be429d89…6f9c098d` | 2,420,495 |
| `classic-none/entry.log` | `2c85c1fa…881999a7` | 5,766 |
| `classic-none/over-0320.png` | `393a92be…490be48e` | 7,183 |
| `classic-none/entry-0020.png` | `85a1c979…9247df66` | 5,653 |
| `classic-extram4/select.log` | `9019d8f5…44613821` | 146 |
| `classic-extram4/fight1-active.mc0` | `6549aa7c…49744abf` | 2,343,816 |
| `classic-extram4/over.log` | `4f2e120f…4298e8d5` | 9,379 |
| `classic-extram4/continue.log` | `51c86606…af1869d2` | 8,034 |
| `classic-extram4/observe.log` | `6aa22c78…5bd08757` | 27,148 |
| `classic-extram4/clear-vs0a.mc0` | `c8803131…137aecbe` | 2,373,791 |
| `classic-extram4/entry.log` | `b196bb13…2f074cd6` | 5,766 |
| `classic-extram4/over-0320.png` | `393a92be…490be48e` | 7,183 |
| `classic-extram4/entry-0020.png` | `85a1c979…9247df66` | 5,653 |
| `cammy-none/select.log` | `4d52a036…6a8bf21d` | 146 |
| `cammy-none/fight1-active.mc0` | `ee2fec59…7b8e2a0f` | 2,296,244 |
| `cammy-none/over.log` | `e4254314…b336eaae` | 8,685 |
| `cammy-none/continue.log` | `cdbf92bc…e993fada` | 4,373 |
| `cammy-none/observe.log` | `bcd8f2a9…2bcd2ce3` | 26,749 |
| `cammy-none/clear-vs0a.mc0` | `2029a8d0…6f77673b` | 2,433,433 |
| `cammy-none/entry.log` | `3ec6ed01…c6f75bd6` | 5,685 |
| `cammy-none/over-0320.png` | `c9db057e…da8139c3` | 7,202 |
| `cammy-none/entry-0020.png` | `8529ba53…3b687a34` | 5,660 |
| `control-classic/select.log` | `e6346fb1…756cac17` | 147 |
| `control-classic/fight1-active.mc0` | `6634227a…26d4f821` | 2,244,338 |
| `control-classic/over.log` | `96ceea62…ea565e62` | 9,385 |
| `control-classic/continue.log` | `3fe545d0…5e5719de` | 8,039 |
| `control-classic/observe.log` | `c8324bdd…1337b866` | 24,384 |
| `control-classic/clear-vs0a.mc0` | `1fac743f…8d74dd62` | 2,426,935 |
| `control-classic/entry.log` | `8dbc35d9…8751c009` | 5,766 |
| `control-classic/over-0320.png` | `1894cf45…cf1fcf98` | 7,200 |
| `control-classic/entry-0020.png` | `aee80663…cf2c1f13` | 5,663 |
| `classic-none/continue-0420.png` | `5cb78ad1…cc21b52e` | 4,357 |
| `classic-extram4/continue-0420.png` | `5cb78ad1…cc21b52e` | 4,357 |
| `control-classic/continue-0420.png` | `5cb78ad1…cc21b52e` | 4,357 |
| `classic-none/over-1600.png` | `828e7626…583cab01` | 3,957 |
| `classic-none/entry-0010.png` | `5abe7340…06c81a0d` | 5,074 |
| `classic-extram4/entry-0010.png` | `5abe7340…06c81a0d` | 5,074 |
| `cammy-none/entry-0010.png` | `6109208f…d8734bad` | 5,092 |
| `control-classic/entry-0010.png` | `63d2d495…80284fac` | 5,094 |
| `pose/pose.log` | `56aca8d5…8b8e9234` | 2,657 |
| `late-classic-none/over.log` | `0a1bb1ea…43f3756a` | 14,275 |
| `late-classic-none/continue.log` | `caf0c045…bf71e0b5` | 8,035 |
| `late-classic-none/over-1460.png` | `1ec8ba63…155e3de9` | 4,988 |
| `late-classic-none/over-1480.png` | `29d802a5…880942c6` | 6,407 |
| `late-classic-extram4/over.log` | `922dec3e…fd6fd7ef` | 14,273 |
| `late-classic-extram4/continue.log` | `f5a8bfe4…283a7394` | 8,033 |
| `late-classic-extram4/over-1460.png` | `1ec8ba63…155e3de9` | 4,988 |
| `late-classic-extram4/over-1480.png` | `29d802a5…880942c6` | 6,407 |
| `late-cammy-none/over.log` | `5ff3d0ba…faf70eeb` | 14,183 |
| `late-cammy-none/continue.log` | `321f4295…d7d9295c` | 7,961 |
| `late-cammy-none/over-1460.png` | `67f23216…6bbba8a5` | 5,004 |
| `late-cammy-none/over-1480.png` | `49db02ed…1bef5066` | 6,417 |
| `late-control-classic/over.log` | `a931d7f5…c6b97ce3` | 14,279 |
| `late-control-classic/continue.log` | `8b6f6bd9…e4698da5` | 8,039 |
| `late-control-classic/over-1460.png` | `5f1ed8fe…adc68595` | 5,005 |
| `late-control-classic/over-1480.png` | `49db02ed…1bef5066` | 6,417 |

[`evidence.tsv`](evidence.tsv) lists path, bytes and SHA-256 of every save state, memory
dump, log and sample table in that folder (written on 2026-12-22, review round 31), and of
`screenshots.tsv` there, which lists every screenshot the same way. To check them:

```sh
awk -F'\t' '{print $3 "  " $1}' research/experiments/EXP-0068/evidence.tsv |
  (cd local/evidence/EXP-0068 && shasum -a 256 -c --quiet)
```

`first/` holds a superseded pass (stopped; Start pressed too early).

## Conclusion and uncertainty

Classic Cammy's figure has her own suit colours on the continue, GAME OVER and
name-entry screens, and a red beret in every pose that has an overlay; other
fighters' copies are unchanged in the model.

- On this image the beret still follows the suit in her "lost" pose under GAME
  OVER; EXP-0069 fixes that (CAM-033).
- The dimmed green is a choice made by hand, not arcade data.
- Not covered: a human P2 (model only), her second variant in the emulator
  (model only), other fighters in the emulator, 1 MiB and other carts, and a
  physical Saturn.

## Reproduction

`run.sh` refuses an existing output folder. Opponents vary from boot to boot.

```sh
x=research/experiments/EXP-0068
e=local/evidence/EXP-0068-rerun
mkdir -p "$e"
bash $x/build.sh "$e/build"
for b in image control; do
  ./invenv.sh python -m tools.disc.iso9660 \
    "build/EXP-0068/$b/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
    --extract "build/EXP-0068/$b-files" > /dev/null
done
./invenv.sh python -B research/experiments/EXP-0067/changes.py \
  build/EXP-0068/control-files build/EXP-0068/image-files
stock=local/scratch/EXP-0068-stock-files
./invenv.sh python -m tools.disc.iso9660 \
  "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract "$stock" > /dev/null
./invenv.sh python -B $x/equivalence.py "$stock/0.BIN" build/EXP-0068/image-files/0.BIN
for r in 0x06022648:0x06022700 0x06028548:0x06028590; do
  python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py "$stock/0.BIN" \
    --base 0x06008000 --start "${r%:*}" --end "${r#*:}"
done
./invenv.sh python -B -m research.experiments.EXP-0068.figure_colours
bash $x/run.sh "$e/classic-none" image none classic
bash $x/run.sh "$e/classic-extram4" image extram4 classic
bash $x/run.sh "$e/cammy-none" image none cammy
bash $x/run.sh "$e/control-classic" control none classic
```
