# EXP-0069 — The red beret in classic Cammy's thrown and "lost" poses

Task: CAM-033
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

EXP-0068 showed classic Cammy's beret turning green under GAME OVER when her pose
changes to frame entries `BE00` and `BE10` (offsets in `PL1E0.Z`/`PL1E1.Z`).
EXP-0051 draws the red beret as overlay parts of each frame entry that an
animation record reaches, so a frame without one keeps the suit colour.

A static check of all 376 entries against the EXP-0068 image found these gaps:

- `find_records` drops any record array longer than 64 records. One array has
  74, `0x6A98..0x6E0F`, named by the pointers at Z `0x9884` and `0x9944`. Its
  records were not repointed, so they drew the stock frames, including 35 frames
  that have an overlay elsewhere. No other array is longer than 64. The array
  holds the poses she takes while an opponent throws her (seen below).
- Among the frames that other records name, the automatic beret rule finds nothing
  in `BE00`, `BE10`, `C300`, `C590`, `C5C4`, `C810` and `D628`, where 2 to 50 beret
  pixels show (50 in `C590`: her sleeve crosses one corner; the head is the one of
  `C54C`). EXP-0051 also left seven frames stock as hidden or unclear that show 6 to 13:
  `CA78`, `CA84`, `CC30`, `CC58`, `D2CC`, `D32C` and `D39C`.
- In sixteen frames EXP-0051's overlay is wrong. It colours a thigh stripe
  (`C310`, a standing kick), a sleeve (`CABC CB10 CAD0 CB28`, and in
  part `BE2C`) or the suit (`C31C CC0C CE8C D180`), or misses beret pixels (`CA04 C0CC C344 C62C
  CEE4 D4D0`).
- In 17 of the frames that only the 74-record array names, the rule would fail too:
  it finds nothing in `D1BC D608 D6F0 D7CC D80C D964`, and in `CF98 D1A0 D1F4 D26C
  D4BC D5E0 D714 D75C D794 D9A4 D9F8` it takes 43 to 143 pixels of which at most two
  are beret (4 to 54 show).

Hypothesis: raising the limit and giving those frames hand-drawn beret boxes, as
EXP-0051 did for six others, makes the beret red in all these poses and changes
nothing for Cammy without the classic mark.

## Controlled change and prediction

One option, `build_combined.py --pose-berets` (on by default with
`--select-cue on`). It passes `poses=True` to EXP-0051's `beret_hooks.py`, which
then scans arrays up to 128 records and adds `POSE_BOX` to its
hand lists; a pose box wins over an EXP-0051 entry for the same frame. No code in
the game changes.

| File | Control | Image | Change |
|---|---|---|---|
| `PL1E0.Z` | `78a10df2…976bb9fb` (104,077 B) | `10d0b46f…7c17f871` (109,176 B) | P1: 818 record frame offsets (132 records gain an overlay; the rest follow moved entries), new entries and layouts, grown cell table |
| `PL1E1.Z` | `06580492…bfe51725` (104,077 B) | `5e5e2bcf…f4d23b41` (109,176 B) | P2: the same |
| `PL1E_CHA.BIN` | `e324b062…e8ebda56` (415,190 B) | `3721bfbc…e24d6230` (415,226 B) | Overlay cells from file offset `0x62A20` (404,000) on; first differing byte `0x6335B` |

In both Z files, only record frame offsets and the cell table's address change
before the old table's start at `0x101F8`; `check_poses.py` compares every byte.

Boxes (x0, y0, x1, y1, inclusive, in frame space; the beret is the colours 8–C
inside), drawn by eye on enlarged renders:

| Entry | Box |
|---|---|
| `BE00` | `(-6, -97, 5, -88)` |
| `BE10` | `(-2, -91, 2, -89)` |
| `BE2C` | `(-8, -96, 1, -91)` |
| `C0CC` | `(19, -97, 32, -93)` |
| `C300` | `(21, -87, 24, -85)` |
| `C310` | `(20, -90, 28, -83)` |
| `C31C` | `(-14, -73, -7, -66)` |
| `C344` | `(-7, -21, 0, -14)` |
| `C590` | `(6, -93, 7, -93) (5, -92, 8, -92) (4, -91, 8, -91) (3, -90, 8, -90) (2, -89, 8, -89) (0, -88, 7, -88) (-1, -87, 6, -86) (0, -85, 3, -85)` |
| `C5C4` | `(-43, -91, -32, -84)` |
| `C62C` | `(15, -76, 24, -69)` |
| `C810` | `(21, -87, 24, -85)` |
| `CA04` | `(-40, -55, -28, -49)` |
| `CA78` | `(35, -32, 37, -30)` |
| `CA84` | `(32, -35, 36, -27)` |
| `CABC` | `(37, -63, 41, -60) (39, -59, 40, -59) (40, -58, 40, -58)` |
| `CAD0` | `(-18, -12, -17, -11) (-19, -10, -16, -10)` |
| `CB10` | `(53, -63, 57, -60) (55, -59, 56, -59) (56, -58, 56, -58)` |
| `CB28` | `(-2, -12, -1, -11) (-3, -10, 0, -10)` |
| `CC0C` | `(-32, -6, -30, -4)` |
| `CC30` | `(-19, -9, -18, -6)` |
| `CC58` | `(-2, -23, 1, -22)` |
| `CE8C` | `(-14, -73, -7, -66)` |
| `CEE4` | `(-24, -55, -17, -54)` |
| `CF98` | `(-44, -6, -33, 0)` |
| `D180` | `(6, -31, 17, -29)` |
| `D1A0` | `(19, -13, 21, -11) (21, -10, 21, -10)` |
| `D1BC` | `(-8, -2, 2, 1)` |
| `D1F4` | `(-14, -49, -7, -47)` |
| `D26C` | `(-22, -8, -20, -6) (-22, -9, -22, -9)` |
| `D2CC` | `(29, -6, 31, -4)` |
| `D32C` | `(17, -9, 18, -6)` |
| `D39C` | `(-2, -23, 1, -22)` |
| `D4BC` | `(-1, -103, 9, -97)` |
| `D4D0` | `(35, -88, 41, -83)` |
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

Prediction: thrown classic Cammy keeps a red beret, as does her GAME OVER figure,
with no cart and 4 MiB; the control does not; Alpha Cammy draws no part in the
overlay bank; full runs still reach the title.

## Inputs, tool versions, and configuration

| Input | SHA-256 | Bytes |
|---|---|---|
| `EXP-0027/build_combined.py` | `f9d89054…244ad556` | 36,810 |
| `EXP-0048/classic.py` | `5ddc9520…79470431` | 2,615 |
| `EXP-0051/beret_hooks.py` | `ce55f419…48006789` | 18,644 |
| `EXP-0068/figures.py` (as run) | `26a87b3c…b8f3a345` | 4,287 |
| `EXP-0025/arcade_run.py` | `df0cc89c…c8adbaaa` | 6,314 |
| `EXP-0025/fight.py` | `fb645d1a…c982caa6` | 3,158 |
| `EXP-0025/launch.sh` | `57215320…be1a9ecf` | 1,766 |
| `EXP-0028/launch.sh` | `cc2face1…56ffe233` | 2,508 |
| `build.sh` (as run) | `b7f8b233…07d2ad21` | 967 |
| `check_poses.py` | `6e2a2a93…cbd03732` | 7,550 |
| `thrown.py` | `75dd2b86…823a013b` | 4,505 |
| `run.sh` | `11e5aea6…27cf2346` | 1,854 |
| `held.py` | `8f6fba14…29d3ce06` | 2,644 |

The builder's other inputs, the BIOS, the Mednafen 1.32.1 agent build, the
emulator profile, the reused NWD and `sor_collection_saturn` tools and all tool
versions are EXP-0067's, unchanged. `select/` holds cold boots that try
`arcade_run.py`'s check of the Cammy selected (round 18: mark `01` for `classic`,
`00` for `cammy`; round 19, with the ID: `classic-r19`). Runs go through EXP-0025
`launch.sh`, or EXP-0028 `launch.sh` for Versus (two pads): isolated profile, dummy
SDL, `-sound.volume 0`. Run date 2026-12-22 (`first/` to
`sixth/`, `select/`, `start-r24/`, `over-r24/` and the unused `e6-try/`: 2026-12-21;
`e6-r32/`, `e6-r33*/` and `e6-r35/`, of EXP-0066's replays: 2026-12-22).
The `over-*` runs use `arcade_run.py` and `figures.py` as changed in review rounds 24 and 27;
`over-r24/` was a first try of them on the image in `fifth/`, with the same "lost" shot.
EXP-0070 and EXP-0071 added `--classic-ending off --ending-palettes off` to both builds in `build.sh` (now
`97d1fa73…fd971fa0`, 1,053 B; rerun on 2026-12-22: both images reproduced).

## Procedure and exact commands

Commands are in [Reproduction](#reproduction).

1. `build.sh` builds the image and the control (`--pose-berets off`).
2. `check_poses.py` decodes every record's frame from the built files and
   compares it with the stock disc's and the control's.
3. The 342 frames with an overlay on the image were rendered, stock beside red,
   and looked at, as was every suit-coloured patch
   of up to 24 pixels beside the beret or, without one, the hair (hand scripts,
   not kept). A third script lined up the 270 distinct heads (skin and hair around the
   beret) with every other frame, also mirrored: where 60% or more agrees, the same
   pixels are red, but for one chance match off the beret in `CA38`. A fourth listed
   every suit-coloured pixel that touches the red: outside `BE2C C31C C590 CABC CAD0 CB10
   CB28 CE8C D1A0 D26C` there is none, and there each lies on or behind the dark outline of
   the sleeve or collar.
4. `run.sh … thrown`: Versus, P2 classic Cammy does her standing kicks and is
   the target of eight throw attempts; the log names every record shown and the sprites drawn in
   bank `0x51`. Life is refilled by debugger writes.
5. `run.sh … over`: lose the first Arcade fight to GAME OVER, then win every
   round to the title (the ending must show, as a loss also gets to the title). Rounds are
   decided by debugger writes, not by play.
6. `held.py`, by hand on the image and the control: hold single records on screen by
   debugger writes, for frames that no run shows. They start from `fight1-active.mc0`
   of `over-none/` and `over-control/`.

## Observed result and evidence

- **Build.** Image Track 1 `4f4b0e64…27679101`; control `31a0c727…f412d60b`, the
  EXP-0068 image. Only the three files above differ.
- **Files.** `check_poses.py`: in each Z file all 1,114 records draw the stock
  pixels, 132 records gain an overlay (72 of the 74, and 60 others that name one
  of the fourteen frames without one before), and the sixteen wrong frames changed.
  In all, 85 frames gain an overlay in some record; 35 of them had one in others.
  Of the 350 frames that records name, 8 have none (`BARE` in the script). The
  largest that gains one has 37 parts; stock frames reach 64. It fails with the
  control as the image, and with either Z file built without the long array or
  without the `BE00` and `BE10` boxes. The files fit their slots: `PL1E0.Z` ends
  at `0x060BD678` (P2's starts at `0x060BFC00`),
  `PL1E1.Z` at `0x060DA678`.
- **By eye**, the red lies on the beret in all 342 frames.
- **Thrown.** Ryu (`00`), Rose (`09`) and Dan (`0C`) threw her through ten
  records of the array: Ryu at all eight attempts, Rose and Dan at four each (the
  others show records outside it). On the image every one drew overlay sprites,
  with no cart (Ryu, Rose) and 4 MiB (Dan), and the shots show a red beret; on the
  control (Ryu, Dan, both with no cart) none did, and it is green. `6C18`, `6C54` and `6C9C` never
  lasted the four frames a shot needs in classic's image runs, so only the sprite count
  covers them. The other 64 records were not shown
  by these three fighters.
- **Standing kick.** The corrected `C310` appears in records `756C` and `7578`
  with 2 overlay sprites (4 on the control, on her thigh).
- **Slivers and the back.** When she lands from Ryu's throw, records `71F4` (`D2CC`)
  and `7224` (`D39C`) drew one overlay sprite each of the eight times they showed;
  none on the control. In the standing kick, `75FC` (`CE8C`) drew two (one on the
  control, on her back); it lasts two frames, so there is no shot of it.
- **Alpha Cammy**, thrown by Ryu on the image: no sprite in bank `0x51`.
- **Held.** `C590`, `CABC`, `CAD0`, `CB10`, `CB28`, `D1A0` and `D26C` (records `7908 8A9C
  8ACC 8F10 8F34 6BA0 6BD0`), P1, no cart: overlay sprites and a red beret on the image; on the control the
  beret is green, or the red also covers the sleeve (`8A9C 8ACC 8F10 8F34`).
- **GAME OVER.** Classic's beret stays red in the "lost" pose with no cart and
  4 MiB (`over-1480.png`); on the control it turns green. Regular Cammy is blue.
- **Full runs.** All four `over` runs reached the title. Classic Cammy met Shin Akuma
  in `over-none`. In `over-4m` she did not: human `+0xE6` was 2 there (from its
  `clear-vs03.mc0`), and the stock check needs 3 (EXP-0066). With 4 MiB she met Shin Akuma in
  `seventh/over-4m`, on an image that differs only in the three files above.
- **Name entry.** `figures.py … win` as changed in round 27, by hand on the image from
  `over-none/clear-vs0a.mc0` (`entry-r27/`): it reached the name entry.
- **Start.** Round 28 made `figures.py` drop a shot due three frames after the press, on which
  it stopped (now `22a1d495…ace9bbfd`, 4,291 B). `start-r28/`, by hand on the image from
  `over-none/fight1-active.mc0` with `start 317`: the continue was accepted, and every
  shot due while that screen lasted was taken.
- These runs replace seven sets on earlier images, kept in `first/` (before review
  round 17, `08ce6d40…5687b005`), `second/` (before round 20,
  `4da2ff71…a5f72601`), `third/` (before round 21, `121426b6…8d37811a`),
  `fourth/` (before round 23, `a70c90e9…3f3bec9a`), `fifth/` (before round 25,
  `1d2928f8…bf062d37`), `sixth/` (before round 26, `5b4495ae…07cf0663`) and `seventh/`
  (before round 27, `68a9f6d4…8e02c7dc`).
- `fourth/start/continue.log`: EXP-0068 `figures.py continue … start 400`, run by hand on
  that image from `fourth/over-none/fight1-active.mc0` to try its round-21 check that the continue is accepted.

| Evidence (`local/evidence/EXP-0069/`) | SHA-256 | Bytes |
|---|---|---|
| `build/build-image.log` | `55219736…e1091113` | 13,759 |
| `build/build-control.log` | `28ef8435…09d91207` | 13,761 |
| `build/tracks.sha256` | `81702d80…2c4212a5` | 286 |
| `check-poses.log` | `6c610d64…c2d4b634` | 871 |
| `t00-none/thrown.log` | `54ca9c6a…33cb6e97` | 104,680 |
| `t09-none/thrown.log` | `53903179…c7e048fa` | 126,708 |
| `t0c-4m/thrown.log` | `fd02ecbf…10101db0` | 138,102 |
| `t00-control/thrown.log` | `dfa83be0…fc5e29d9` | 104,726 |
| `t0c-control/thrown.log` | `aeceafce…1ba61323` | 138,185 |
| `t00-alpha/thrown.log` | `9129a22f…3fd8e7e2` | 96,418 |
| `t00-none/t-6CA8.png` | `3e96f69c…2015dacc` | 18,497 |
| `t00-control/t-6CA8.png` | `c2e86422…44581d0d` | 18,502 |
| `t0c-4m/t-6CA8.png` | `115ee5ab…c1b5b1a7` | 18,460 |
| `t09-none/t-6AF8.png` | `44160f11…3f65b139` | 18,985 |
| `over-none/over.log` | `37bd9e83…2493ec07` | 14,348 |
| `over-none/over-1480.png` | `ddba4ad4…6681469c` | 6,422 |
| `over-none/observe.log` | `cfc1567b…acfe2f83` | 27,578 |
| `over-4m/over.log` | `5848e410…06fb5522` | 14,346 |
| `over-4m/over-1480.png` | `ddba4ad4…6681469c` | 6,422 |
| `over-4m/observe.log` | `0e57fbc0…ecdfcef6` | 24,618 |
| `over-cammy/over.log` | `471f4019…19e75352` | 14,186 |
| `over-cammy/over-1480.png` | `49db02ed…1bef5066` | 6,417 |
| `over-cammy/observe.log` | `2f1b8647…0e2ed881` | 26,555 |
| `over-control/over.log` | `fbf3f6dd…4e6d9467` | 14,274 |
| `over-control/over-1480.png` | `29d802a5…880942c6` | 6,407 |
| `over-control/observe.log` | `f63ec8c4…046f2b9b` | 27,125 |
| `held-image/held.log` | `6d1c612f…457febda` | 259 |
| `held-image/held-7908.png` | `b91ab6e3…010c763d` | 25,550 |
| `held-control/held.log` | `0db8a07c…a7a65c2b` | 259 |
| `held-control/held-7908.png` | `246118cd…a2c8c4ff` | 25,548 |
| `entry-r27/entry-r27.log` | `c8a57dc7…1da03bf6` | 5,764 |
| `start-r28/continue.log` | `b40f7bb9…d69aa087` | 7,398 |
| `fourth/start/continue.log` | `cd9e38a5…807793d9` | 8,038 |

[`evidence.tsv`](evidence.tsv) lists path, bytes and SHA-256 of every save state, memory
dump, log and sample table in that folder (written on 2026-12-22, review round 35), and of
`screenshots.tsv` there, which lists every screenshot the same way. To check them:

```sh
awk -F'\t' '{print $3 "  " $1}' research/experiments/EXP-0069/evidence.tsv |
  (cd local/evidence/EXP-0069 && shasum -a 256 -c --quiet)
```

## Conclusion and uncertainty

Classic Cammy's beret is red in every frame of her animations where the beret can
be told apart by eye, in the files; the thrown poses and GAME OVER are confirmed in
Mednafen for the cases above.

- Left stock: the frames that hide it (`C8F8 D18C D234`). The BD14–BD80 frames show the
  intro coat's hood, not the beret.
- In 24 frames (`BCE8 BCF4 C290 C328 C350 C364 C370 C52C C54C C560 C590 C6C4
  C6D8 C6F4 C780 C7B8 CA38 CA44 CC98 CE98 CED8 D4F8 D64C D84C`) small patches of
  the suit's colours (1 to 24 pixels, joined also at corners) within 7 pixels of the beret
  across and down
  stay green. By eye most are
  sleeve, collar or suit; the smallest (one to three pixels) cannot be told apart.
- `CCF0` and `CCFC` are Cammy frames that no record names; they stay stock.
- The boxes are judgements by eye, not data from the game.
- `CABC CAD0 CB10 CB28 C590 D1A0 D26C` were seen only held by the debugger, not in play.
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
for b in image control; do
  from=over-none; [ $b = control ] && from=over-control
  mkdir "$e/held-$b"; cp "$e/$from/fight1-active.mc0" "$e/held-$b/"
  GOLD_CART=none bash research/experiments/EXP-0025/launch.sh "$PWD/$e/held-$b" \
    "$PWD/build/EXP-0069/$b/Street Fighter Collection (USA) (Disc 2).cue"
  sleep 5
  ./invenv.sh python -B $x/held.py "$e/held-$b" fight1-active 7908 8A9C 8ACC 8F10 8F34 6BA0 6BD0 \
    > "$e/held-$b/held.log"
  kill "$(cat "$e/held-$b/mednafen.pid")" "$(cat "$e/held-$b/fifo-holder.pid")"
done
# the name entry and Start runs by hand; 317 fits the recorded checkpoint
hand() { # folder, checkpoint, figures.py arguments
  mkdir "$e/$1"; cp "$e/over-none/$2.mc0" "$e/$1/"
  GOLD_CART=none bash research/experiments/EXP-0025/launch.sh "$PWD/$e/$1" \
    "$PWD/build/EXP-0069/image/Street Fighter Collection (USA) (Disc 2).cue"
  sleep 5
  ./invenv.sh python -B research/experiments/EXP-0068/figures.py "$e/$1" "$3" "$2" "${@:4}" \
    > "$e/$1/$3.log"
  kill "$(cat "$e/$1/mednafen.pid")" "$(cat "$e/$1/fifo-holder.pid")"
}
hand entry-r27 clear-vs0a entry win
hand start-r28 fight1-active continue lose start 317
```
