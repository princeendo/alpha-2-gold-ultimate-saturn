# EXP-0069 — The red beret in classic Cammy's thrown and "lost" poses

Task: CAM-033
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

EXP-0068 showed classic Cammy's beret turning green under GAME OVER when her pose
changes to frame entries `BE00` and `BE10` (offsets in `PL1E0.Z`/`PL1E1.Z`).
EXP-0051 draws the red beret as overlay parts of each frame entry that an
animation record reaches, so a frame without one keeps the suit colour.

A static check of all 376 entries against the EXP-0068 image found three gaps:

- `find_records` drops any record array longer than 64 records. One array has
  74, `0x6A98..0x6E0F`, named by the pointers at Z `0x9884` and `0x9944`. Its
  records were not repointed, so they drew the stock frames, including 35 frames
  that have an overlay elsewhere. No other array is longer than 64. The array
  holds the poses she takes while an opponent throws her (seen below).
- The automatic beret rule finds nothing in `BE00`, `BE10`, `C300`, `C5C4` and
  `C810`, where a few beret pixels show.
- In eight frames EXP-0051's overlay is wrong. It colours a thigh stripe
  (`C310`, a standing kick), a sleeve (`CABC CB10 CAD0 CB28`) or the suit
  (`CC0C D180`), or only half of the beret (`CA04`).

Hypothesis: raising the limit and giving those frames hand-drawn beret boxes, as
EXP-0051 did for six others, makes the beret red in all these poses and changes
nothing for Cammy without the classic mark.

## Controlled change and prediction

One option, `build_combined.py --pose-berets` (on by default with
`--select-cue on`). It passes `poses=True` to EXP-0051's `beret_hooks.py`, which
then scans arrays up to 128 records and adds `POSE_BOX` and `POSE_HIDDEN` to its
hand lists. No code in the game changes.

| File | Control | Image | Change |
|---|---|---|---|
| `PL1E0.Z` | `78a10df2…976bb9fb` (104,077 B) | `b2d74113…9b114046` (108,164 B) | P1: 87 records repointed, new entries and layouts, grown cell table |
| `PL1E1.Z` | `06580492…bfe51725` (104,077 B) | `fbefbb7b…3cc557fa` (108,164 B) | P2: the same |
| `PL1E_CHA.BIN` | `e324b062…e8ebda56` (415,190 B) | `3b22542e…0ee88fb9` (414,990 B) | Overlay cells from file offset `0x62A20` (404,000) on |

In both Z files, only record frame offsets and the cell table's address change
before the old table's start at `0x101F8`; `check_poses.py` compares every byte.

Boxes (x0, y0, x1, y1, inclusive, in frame space; the beret is the colours 8–C
inside), drawn by eye on enlarged renders:

| Entry | Box |
|---|---|
| `BE00` | `(-6, -97, 5, -88)` |
| `BE10` | `(-2, -91, 2, -89)` |
| `C300` | `(21, -87, 24, -85)` |
| `C310` | `(20, -90, 28, -83)` |
| `C5C4` | `(-43, -91, -32, -84)` |
| `C810` | `(21, -87, 24, -85)` |
| `CA04` | `(-40, -55, -28, -49)` |
| `CABC` | `(37, -63, 41, -60)` |
| `CB10` | `(53, -63, 57, -60)` |
| `CF98` | `(-44, -6, -33, 0)` |
| `D180` | `(6, -31, 17, -29)` |
| `D1BC` | `(-8, -2, 2, 1)` |
| `D1F4` | `(-14, -49, -7, -47)` |
| `D4BC` | `(-1, -103, 9, -97)` |
| `D5E0` | `(-6, -6, 5, -1)` |
| `D608` | `(33, -21, 41, -14)` |
| `D628` | `(44, -60, 52, -54)` |
| `D6F0` | `(28, -50, 36, -44)` |
| `D714` | `(50, -4, 57, 4)` |
| `D75C` | `(39, -12, 44, -4)` |
| `D794` | `(-9, -6, 1, -1)` |
| `D7CC` | `(-48, -9, -40, -1)` |
| `D80C` | `(-58, -27, -50, -20)` |
| `D964` | `(-56, -28, -48, -21)` |
| `D9A4` | `(-74, -10, -67, -2)` |
| `D9F8` | `(-58, -13, -52, -5)` |

`POSE_HIDDEN` (no beret in view, no overlay): `CAD0 CB28 CC0C D1A0 D26C`.

Prediction: thrown classic Cammy keeps a red beret, as does her GAME OVER figure,
with no cart and 4 MiB; the control does not; Alpha Cammy draws no part in the
overlay bank; full runs still reach the title.

## Inputs, tool versions, and configuration

| Input | SHA-256 | Bytes |
|---|---|---|
| `EXP-0027/build_combined.py` | `3b43c7de…91571b40` | 36,780 |
| `EXP-0048/classic.py` | `5ddc9520…79470431` | 2,615 |
| `EXP-0051/beret_hooks.py` | `b5f3016a…1b831853` | 17,540 |
| `EXP-0068/figures.py` | `9337a9e6…cb6b23d2` | 3,840 |
| `EXP-0025/launch.sh` | `57215320…be1a9ecf` | 1,766 |
| `EXP-0028/launch.sh` | `33a9db71…1b726a81` | 2,238 |
| `build.sh` | `b7f8b233…07d2ad21` | 967 |
| `check_poses.py` | `03f37cf9…aede8586` | 6,777 |
| `thrown.py` | `917c96aa…48dee649` | 4,042 |
| `run.sh` | `462e19e3…ad5e734d` | 1,678 |

The builder's other inputs, the BIOS, the Mednafen 1.32.1 agent build, the
emulator profile, the reused NWD and `sor_collection_saturn` tools and all tool
versions are EXP-0067's, unchanged. Runs go through EXP-0025 `launch.sh`, or
EXP-0028 `launch.sh` for Versus (two pads): isolated profile, dummy SDL,
`-sound.volume 0`. Run date 2026-12-21.

## Procedure and exact commands

Commands are in [Reproduction](#reproduction).

1. `build.sh` builds the image and the control (`--pose-berets off`).
2. `check_poses.py` decodes every record's frame from the built files and
   compares it with the stock disc's and the control's.
3. All 332 frames with an overlay on the image were rendered with it in red and
   looked at (hand script, not kept).
4. `run.sh … thrown`: Versus, P2 classic Cammy does her standing kicks and is
   thrown eight times; the log names every record shown and the sprites drawn in
   bank `0x51`. Life is refilled by debugger writes.
5. `run.sh … over`: lose the first Arcade fight to GAME OVER, then win every
   round to the title. Rounds are decided by debugger writes, not by play.

## Observed result and evidence

- **Build.** Image Track 1 `08ce6d40…5687b005`; control `31a0c727…f412d60b`, the
  EXP-0068 image. Only the three files above differ.
- **Files.** `check_poses.py`: in each Z file all 1,114 records draw the stock
  pixels, 87 records gain an overlay (70 of the 74, and 17 that name `BE00`,
  `BE10`, `C300`, `C5C4` or `C810`), and the eight wrong frames changed. In all,
  75 frames gain an overlay in some record. The largest has 37 parts; stock
  frames reach 64. With the control as the image it fails. The files fit
  their slots: `PL1E0.Z` ends at `0x060BD284` (P2's starts at `0x060BFC00`),
  `PL1E1.Z` at `0x060DA284`.
- **By eye**, the red lies on the beret in all 332 frames after the corrections.
- **Thrown.** Ryu (`00`), Rose (`09`) and Dan (`0C`) threw her through ten
  records of the array. On the image every one drew overlay sprites, with no cart
  (Ryu, Rose) and 4 MiB (Dan), and the shots show a red beret. On the control
  (Ryu, Dan) none did, and it is green. The other 64 records were not shown
  by these three fighters.
- **Standing kick.** The corrected `C310` appears in records `756C` and `7578`
  with 2 overlay sprites (4 on the control, on her thigh).
- **Alpha Cammy**, thrown by Ryu on the image: no sprite in bank `0x51`.
- **GAME OVER.** Classic's beret stays red in the "lost" pose with no cart and
  4 MiB (`over-1480.png`); on the control it turns green. Regular Cammy is blue.
- **Full runs.** All four `over` runs reached the title.

| Evidence (`local/evidence/EXP-0069/`) | SHA-256 | Bytes |
|---|---|---|
| `build/build-image.log` | `439baac5…a1f7bfd1` | 13,759 |
| `build/build-control.log` | `28ef8435…09d91207` | 13,761 |
| `build/tracks.sha256` | `5a8ab4ac…32ec7288` | 286 |
| `check-poses.log` | `6c9ad011…146e67ea` | 779 |
| `t00-none/thrown.log` | `8eb0d1f3…57732a0b` | 104,680 |
| `t09-none/thrown.log` | `20d00792…3ef5dc21` | 126,708 |
| `t0c-4m/thrown.log` | `b58f9932…73b6c4ad` | 138,102 |
| `t00-control/thrown.log` | `1069cc51…c046d5e7` | 104,726 |
| `t0c-control/thrown.log` | `cba9d9bb…ac82a243` | 138,185 |
| `t00-alpha/thrown.log` | `0e0c858d…b513bbd0` | 96,418 |
| `t00-none/t-6CA8.png` | `3e96f69c…2015dacc` | 18,497 |
| `t00-control/t-6CA8.png` | `c2e86422…44581d0d` | 18,502 |
| `t0c-4m/t-6CA8.png` | `115ee5ab…c1b5b1a7` | 18,460 |
| `t09-none/t-6AF8.png` | `44160f11…3f65b139` | 18,985 |
| `over-none/over.log` | `25602765…c89bc7ba` | 14,346 |
| `over-none/over-1480.png` | `ddba4ad4…6681469c` | 6,422 |
| `over-none/observe.log` | `937c8e65…326dd4d1` | 27,507 |
| `over-4m/over.log` | `a11e71f1…03f4acfd` | 14,348 |
| `over-4m/over-1480.png` | `ddba4ad4…6681469c` | 6,422 |
| `over-4m/observe.log` | `eb999938…eab4251d` | 26,898 |
| `over-cammy/over.log` | `0a5742c1…0b39884c` | 14,186 |
| `over-cammy/over-1480.png` | `49db02ed…1bef5066` | 6,417 |
| `over-cammy/observe.log` | `427f7785…5bd5fb1a` | 26,992 |
| `over-control/over.log` | `59c2e135…a1d7737c` | 14,274 |
| `over-control/over-1480.png` | `29d802a5…880942c6` | 6,407 |
| `over-control/observe.log` | `67fd1af8…b8dbb228` | 24,287 |

## Conclusion and uncertainty

Classic Cammy's beret is red in every frame of her animations where the beret can
be told apart, by the files; the thrown poses and GAME OVER are confirmed in
Mednafen for the cases above.

- Left stock: `CC30` and `D32C` (head-down roll, beret unclear, EXP-0051) and
  `C590` (her arm covers it; at most a few pixels). The BD14–BD80 frames show the
  intro coat's hood, not the beret.
- `CCF0` and `CCFC` are Cammy frames that no record names; they stay stock.
- The boxes are judgements by eye, not data from the game.
- Not covered: throws by the other fighters, a thrown P1 (`PL1E0.Z` is checked
  statically, and drew the GAME OVER figure), 1 MiB and other carts, and a
  physical Saturn.

## Reproduction

`run.sh` refuses an existing output folder. Arcade opponents vary from boot to
boot.

```sh
x=research/experiments/EXP-0069
e=local/evidence/EXP-0069-rerun
mkdir -p "$e"
bash $x/build.sh "$e/build"
for b in image control; do
  ./invenv.sh python -m tools.disc.iso9660 \
    "build/EXP-0069/$b/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
    --extract "build/EXP-0069/$b-files" > /dev/null
done
stock=local/scratch/EXP-0069-stock-files
./invenv.sh python -m tools.disc.iso9660 \
  "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract "$stock" > /dev/null
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 --with pillow==13.0.0 python -B \
  $x/check_poses.py "$stock" build/EXP-0069/control-files build/EXP-0069/image-files \
  build/EXP-0069/poses.png
bash $x/run.sh "$e/t00-none" image none thrown 00
bash $x/run.sh "$e/t09-none" image none thrown 09
bash $x/run.sh "$e/t0c-4m" image extram4 thrown 0c
bash $x/run.sh "$e/t00-control" control none thrown 00
bash $x/run.sh "$e/t0c-control" control none thrown 0c
bash $x/run.sh "$e/t00-alpha" image none thrown 00 alpha
bash $x/run.sh "$e/over-none" image none over classic
bash $x/run.sh "$e/over-4m" image extram4 over classic
bash $x/run.sh "$e/over-cammy" image none over cammy
bash $x/run.sh "$e/over-control" control none over classic
```
