# EXP-0054 — Cammy's Arcade ending (CAM-006 Tasks 2–6)

Task: CAM-006
Status: DONE
Confidence: VERIFIED in Mednafen (cold boot, P1, no cart and 4 MiB, with and
without a continue; stock Bison regression). Not run on a Saturn: physical
sign-off is Colin's.

Plan: [CAM-006](../../../docs/superpowers/plans/2026-12-10-cam-006-cammy-ending.md),
route A (copy and repoint), chosen by Colin on 2026-12-10. Decision 2
(fix "Pyscho" and "succeeded") and Decision 3 (default build image only;
v0.1.0 release unchanged) are the plan's defaults.

## Observation and hypothesis

A Cammy (`1E`) Arcade clear showed Bison's ending through the EXP-0026
stand-in. EXP-0052 (D-069) found five 30-entry per-fighter ending tables
whose entry `1E` is other data. EXP-0053 found room after `ENDING.Z` and
how Bison's ending draws: NBG0 pictures seen through a window, sprites on
top, and messages from a list. Hypothesis: copying the tables one entry
longer to the end of `ENDING.Z`, repointing their literals, and running a
copy of Bison's scene routine with Cammy's messages over her three panels
drawn into Bison's NBG0 plane gives her own ending, and changes no stock
ending.

## Controlled change

Builder flag `--cammy-ending on` (the default with `--cammy-demo final`),
implemented in [ending.py](ending.py) and called by
`EXP-0027/build_combined.py` after the component merge.

| File | Change |
| --- | --- |
| `0.BIN` | Six literals repointed to the copied tables: `0600E534` names, `0600E540` transfer lists, `0600E54C` layout bases, `0602FA48` scene routines, `0602FA24` and `0602FD00` sounds. `0602FA1C` back to the stock pack loader `0600E430` and `0602FA44` back to the stock fade-in `0601ACF2` (the EXP-0026 stand-in and credits hooks are left unreferenced). |
| `ENDING.Z` | 107,608 → 110,416 bytes. Appended from `0x06080490` (after the 4 bytes at `0x06080488` that change during the stock ending): Cammy's and Bison's transfer lists, 22 lines of 36 characters, 12 message records, the message and timing lists (3, 6, 3 messages of `0x00C0` frames), a copy of Bison's routine `0x060699CC..0x06069CDC` with its two step tables, and the five tables with 31 entries. Entry `1E`: Bison's name, layout base and sound `0x002E`, her own transfer list and routine. Entries `0A` and `18` (the readers of `ENDING0A.PAK`) get Bison's longer list. |
| Routine copy | Literals repointed to her messages, timing lists and step tables. Scene 3's NBG0 y scroll (`0x06069CAC`) `0x02000000` → `0x01900000`. Step 0 (`0x06069A14`, 12 bytes) writes Bison's layer priorities `0x02030704` to the shadow `0x06053AB8` instead of spawning object `63/26`; the spawn's literal slot `0x06069AA4` holds the priority word. |
| `ENDING0A.PAK` | 204,800 → 280,576 bytes. The stock 204,800 bytes first, then four chunks Cammy's list reads after the six stock ones: 252 new 16x16 patterns (32,256 bytes) to VDP2 `0x28C80`, the NBG0 plane (`0x18000`, 16 KiB) with her panels at plane (96..287, 800..911), (96..287, 32..143) and (96..287, 400..511), the palette chunk with 26 banks per panel, and a zero sprite chunk. Bison's list reads the same four chunks into `0x28C80`. |

Panels: `assets/cammy_ending/cammy-{1,2,3}.png`, resized to 192x112 and
quantised by the `preview.py` quantiser to 26 palettes of 15 colours each,
pixel index 0 left transparent. Palette banks avoid `0x00`–`0x1F` (shared),
`0x40`–`0x42` (NBG1) and the banks the ending animates or objects load
(`0x20`, `0x22`, `0x2F`, `0x6C`–`0x72`, `0x76`–`0x78`, `0x7F`).

## Inputs, versions and configuration

| Input | SHA-256 |
| --- | --- |
| Stock Track 1 (pinned, EXP-0041 extraction) | `75207b44…1f60f9` |
| Stock `0.BIN` / `ENDING.Z` / `ENDING0A.PAK` | `01f65b36…537d` / `ed33b131…1b20` / `3e12d6ba…44d2` |
| `cammy-1.png` / `-2` / `-3` | `18aa9cc8…a2fb` / `16ca30b5…f18d` / `96127f5e…0eb7` |
| `assets/cammy_ending/scripts/preview.py` | `739d1802…f57d` |
| [ending.py](ending.py) / [offline.py](offline.py) | `c8bdcc83…8ad5` / `3cf47572…97ed` (as run; since EXP-0070 they also take classic Cammy's panels, now `f63445b7…93bdaf2e` / `ed4e76e5…feeb8e37`; `--classic-ending off --ending-palettes off` gives the same files) |
| `EXP-0027/build_combined.py` / `cammy_checks.sh` | `63683926…da8d` / `ac27dcf7…7ffa` |
| `EXP-0026/observe.py` / `EXP-0025/launch.sh` | `e2f45acd…a1b8` / `42c02920…0319` (as run; on 2026-12-21 `launch.sh` gained a check that Mednafen started) |
| `EXP-0025/arcade_run.py` / `cammy_checks.sh` (with `bison18`) | `a964ed71…2826` / `0e8c0ed5…b90f` |

Mednafen 1.32.1 agent build through `EXP-0025/launch.sh`: isolated
`gold-us` profile, dummy SDL drivers, `-sound.volume 0`. Python through
`./invenv.sh` with numpy 2.5.5, scipy 1.18.1 and pillow 13.0.0 for the
build.

## Candidate

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| Track 1 (default build) | 482,493,984 | `e946180b…ff00` |
| Track 2 (stock) | | `77f50b84…5ae2` |
| `0.BIN` | | `a14c4164…84db` |
| `ENDING.Z` | 110,416 | `4ac332cf…a2ea` |
| `ENDING0A.PAK` | 280,576 | `ef5c69a8…829c` |

`--cammy-ending off` builds Track 1 `fce0813b…2b37`, the EXP-0051 final
image (measured at `3f521f9`; the off path has not changed since).
The release build (`--cammy-demo skip`, as `EXP-0036/release.sh`) still
gives Track 1 `7671b4fd…c8136` (`build-release.log`).

## Gate (Task 6) and observed result

Every run is a cold boot of the candidate through `cammy_checks.sh`, which
wins every round (CPU life and timer set to 1) and stops at the title, then
runs 6,000 attract frames. Main state `(1,5,1,1)` is the ending scenes,
`(1,5,3,0)` its end and `(1,5,4,x)` the credits.

| Run | Ending (frames) | After | Exceptions | Log SHA-256 |
| --- | ---: | --- | --- | --- |
| Cammy, no cart | 2,535 | credits, ranking, title, attract | 0 | `068dd599…34d9` |
| Cammy, 4 MiB | 2,535 | same | 0 | `49b89d97…9e68` |
| Cammy, no cart, game over, continue at `(1,3,1,6)`, reselect, clear | 2,535 | same | 0 | `76fa970c…fc09` |
| Stock Bison, no cart | 3,480 | same | 0 | `76492bc7…d3bc` |
| Stock ID `18`, no cart | 3,495 | same | 0 | `8e5cba29…6bad` |
| Stock ID `18`, no cart, reference image `fce0813b…` | 3,480 | same | 0 | `13f0e8a7…3ea9` |

- All three Cammy runs show the same screens (contact sheets
  `ending-none-sheet.png` `32ed10c3…4629`, `ending-4m-sheet.png`
  `80a56d3d…459f`, `ending-cont-sheet.png` `4298c01d…5f26`): scene 1 the
  jolt panel with "Yaaaaaaaaahhhhh!!" and two narration messages; scene 2
  the programmed panel with six messages, including "Psycho Limiter";
  scene 3 the ready panel beside Bison with three messages, including
  "exceeded expectations", then the fade into the credits. The pack loads
  with ID `1E` through her own transfer list (`0600E430` hit, `R4=1E`, list
  `06080490`).
- Bison's ending runs 3,480 frames, the same as on the EXP-0032 images with
  the stock ending (no cart and 4 MiB), and shows all 17 of his messages and
  his three scenes (`ending-bison-sheet.png` `a7dbdfce…1efb`).
- Failure case 1 (plan review focus 1): replaying the Cammy no-cart run's
  pre-ending checkpoint on the candidate with log-mode read watches on the
  stock tables' entry-`1E` addresses `0604622C`, `06045D28`, `060462A4`,
  `0604EC6C` (4 bytes each) and `0604ECA8` (2 bytes) through to the credits:
  **zero hits**, no exception (`quick/ending.log` `cf60b5a4…e019`). Positive
  control: the same watch on her new routine-table entry `06080F0C` fires at
  `0602F9BC` (`quick/control.log` `2197a92e…815b`).
- Failure case 2: stock Bison as above, and a cold-boot clear of ID `18`
  (one Start press on the Bison cell; `arcade_run.py select bison18`), the
  other stock fighter that reads `ENDING0A.PAK`, on the candidate and on the
  reference image `fce0813b…2b37` (ending off, stock ending path). Both
  select `18`, load the pack (candidate through Bison's longer list
  `060804E0`, reference through the stock `06045B30`), run endings of 3,495
  and 3,480 frames (`observe.py` samples every 15 frames; Bison's own runs
  on the candidate gave both values) with the same three scenes and 17
  messages in order, then credits, ranking and title, no exception
  (`checks-bison18.log` `8e5cba29…6bad`, `reference/checks-bison18.log`
  `13f0e8a7…3ea9`; sheets `ending-bison18-sheet.png` `d5a2788e…8be7`,
  `reference/ending-bison18-sheet.png` `312f438e…3742`). A first candidate
  run selected `0A` (the Start press was not taken) and is kept as
  `checks-bison18-selected0a.log`: a second Bison clear, 3,495 frames.

## Runs that failed on the way

Kept under `local/evidence/EXP-0054/run1` … `run3`.

| Run | Image | Seen | Cause and fix |
| --- | --- | --- | --- |
| 1 | `ff4d503c…` | Messages, credits and title right on both carts; scene 1 a white box, scene 3 panel 1 under green tiles, no frame or box. | A write watch on the priority shadow found a sixth per-fighter table, layer priorities `0x0604EAD0` (4 bytes per ID, read at `0x0602F86E` through literal `0x0602F8FC`), whose entry `1E` is other data (PRINA `0402`, PRINB `0000`). Panel 3 sat at rows 800–911. |
| 2 | `fedc2677…` | Frame and box back; text hidden; scene 1 box; panel 3 tiles wrong; **stock Bison's ending hung at `(1,5,1,0)` after the pack load**. | The copied priority table is read while `ENDING.Z` is still loading (leftover bytes at the new address), so step 0 writes the priorities instead. Panel 3 used banks the ending animates. The scroll formula was inverted. Bison's stock list stopped after six chunks of the grown pack; his list now reads the tail too. |
| 3 | `e91a8285…` | Everything right except scene 1, which showed the layer under NBG0. | NBG0 wraps at 1,024 rows: scene 1 (scroll 0) shows rows 800–911, transparent in stock. Panel 1 moved there; `0.BIN` and `ENDING.Z` unchanged, so run 3's pre-ending checkpoint was replayed on the new disc before the cold-boot gate. |

## Conclusion and uncertainty

Verified in Mednafen: a Cammy Arcade clear shows her own three-panel ending
with the supplied text (two typos fixed), then the stock credits, ranking
and title, with no cart and 4 MiB and after a continue; stock Bison's
ending is unchanged in length and content; nothing reads the stock tables'
entry `1E`.

Not established: other cartridges (1 MiB, backup RAM); the human as P2; frame-exact equality of Bison's screens with the stock image
(compared by length, message order and eye); whether anything after the
title reads VRAM `0x28C80..0x30A80` (the attract mode ran 6,000 frames
after each run without visible fault); the meaning of object `63/26`
beyond scene 1's sprites. Physical Saturn sign-off is Colin's.

## Hardware test kit (2026-12-10)

The Mac did not detect Colin's SD card, so the candidate went to the
homelab FileBrowser inbox as `Archives/Alpha2GoldUltimate-Saturn-2026-12-10-cam006-test`:
`image/` holds the CUE (`a5f0d6fd…1345`), Track 1 (`e946180b…ff00`) and
the stock Track 2 (`77f50b84…5ae2`) under their build names, with
`SHA256SUMS` (all three verified on the server after upload) and a
`README.txt` with the Satiator copy steps and what to check. Physical
results go below when Colin reports them, recorded apart from the emulator
results.

## Reproduction

```sh
exp=research/experiments/EXP-0054; ev=$PWD/local/evidence/EXP-0054
./invenv.sh python -m pytest -q tests/unit/test_exp0054_ending.py
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 --with pillow==13.0.0 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  build/EXP-0054/image local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin > $ev/build-image.log
./invenv.sh python -m tools.disc.iso9660 \
  "build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract build/EXP-0054/files > build/EXP-0054/track1.json
./invenv.sh python -B $exp/offline.py build/EXP-0054/files build/EXP-0054/offline
cue="$PWD/build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2).cue"
c=research/experiments/EXP-0027/cammy_checks.sh
bash $c "$cue" $ev none cammy > $ev/checks-none.log 2>&1
bash $c "$cue" $ev extram4 cammy > $ev/checks-4m.log 2>&1
bash $c "$cue" $ev none bison > $ev/checks-bison.log 2>&1
bash $c "$cue" $ev none cammy continue > $ev/checks-none-cont.log 2>&1
bash $c "$cue" $ev none bison18 > $ev/checks-bison18.log 2>&1
mkdir -p $ev/reference
bash $c "$PWD/build/EXP-0051/image/Street Fighter Collection (USA) (Disc 2).cue" \
  $ev/reference none bison18 > $ev/reference/checks-bison18.log 2>&1
# Failure case: replay the pre-ending checkpoint with read watches.
run=$ev/quick; mkdir -p $run; cp $ev/cammy-none-clear/clear-s136.mc0 $run/
bash research/experiments/EXP-0025/launch.sh $run "$cue"
./invenv.sh python -B research/experiments/EXP-0026/observe.py $run ending 3200 \
  'load clear-s136' 'read 0604622C-0604622F' 'read 06045D28-06045D2B' \
  'read 060462A4-060462A7' 'read 0604EC6C-0604EC6F' 'read 0604ECA8-0604ECA9' \
  'until 1.5.4.1' > $run/ending.log
kill "$(cat $run/mednafen.pid)" "$(cat $run/fifo-holder.pid)"
# Control: relaunch, then the same with 'read 06080F0C-06080F0F' 'until 1.5.1.1'.
```

The checkpoint name depends on the run (`clear-sNNN.mc0` saved at main state
`(1,5,0,1)`).
