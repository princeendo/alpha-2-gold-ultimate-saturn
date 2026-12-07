# EXP-0034 — HW-002 test sheet routes

- Task `HW-002`
- Status `DONE` (physical run reported by Colin on 2026-12-06: all cases
  passed)
- Confidence `CONFIRMED` in Mednafen 1.32.1 for the sheet's menu routes on
  the builder's default image, with no cart and 4 MiB. Physical:
  `REPORTED`, a one-line pass from the tester with no scan, setup table
  or recording returned (see [Physical results](#physical-results-2026-12-06)).

## Question and controls

HW-002 rechecks the HW-001 differences on hardware with one image: Cammy
from a cold boot (CAM-005, EXP-0029), her Arcade stage music (CAM-004,
EXP-0030 to EXP-0032) and the arcade Gen level (BGM-003, EXP-0033). The
BGM-003 gate review moved four checks here: pause and the round-two cut,
sound effects and voices over the louder arcade theme, the limiter spans
by ear, and the loop seam. HW-001's H4 pose count and H5 mirror samples
also still need a recording.

Can every case on the new [sheet](sheet.md) be reached on that image with
only the pad and the stock menus, and does each reach the condition its
source experiment tested? The controls are the EXP-0028 route logs, the
EXP-0029 selection gate and the EXP-0032 course `0x20` result. The sheet
changes two HW-001 instructions, which the routes check as written: the
Versus list now has a CAMMY row after GEN, and Training's pause menu is
not the Versus one.

## Inputs and tools

- The builder's default image, built with no options into
  `build/EXP-0034/image` from the inputs named in
  [EXP-0033](../EXP-0033/README.md#inputs-tool-versions-and-configuration).
  Track 1 `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136`
  (481,282,704 bytes), Track 2 `77f50b84…5ae2` and CUE `a5f0d6fd…1345`
  (pinned originals). These are the EXP-0033 default hashes. The image
  catalog (`image-files.json`, unchanged `iso9660.py --check` at
  `876cd71192cd0c6e6df979bf402169d14db3471d`) reports 204,627 sectors
  with no sync, mode or address errors, and its file table equals the
  EXP-0033 `limited-files.json`.
- Mednafen 1.32.1 agent build (`2fc3d547…eaaf`) for the menu routes, and
  the SCSP key-on trace build `aud-002-build` (`c1da9f15…c41e`) for the
  Arcade course, as in EXP-0028 and EXP-0032. EXP-0028 `launch.sh` (SDL
  dummy video and audio, background app, `-sound.volume 0`, isolated
  `gold-us` profile) and `pads.py`. Python 3.13.13 through `./invenv.sh`,
  NumPy 2.5.5, SciPy 1.18.1. The PDF uses reportlab 4.4.4 through `uv`.
- Reused unchanged: EXP-0028 `vs_routes.sh`, EXP-0029 `select_gate.sh` and
  `select_gate.py`, EXP-0032 `capture_route.sh` and `verify_capture.py`.
- New: [gen_sheet.sh](gen_sheet.sh) (case G as written: pad 2 Up twice to
  Gen, pause, round two, Quit, recorded), [cammy_sheet.sh](cammy_sheet.sh)
  (C2 Arcade selection and Quit, C3 Versus row and Training with its
  QUIT), [gen_level.py](gen_level.py) (matched Saturn/Arcade level through
  the pause and round two) and [runs.sh](runs.sh).

## Satiator card

On 2026-12-06 the three files from `build/EXP-0033/limited` (the same
hashes) and a `SHA256SUMS` file were copied with `cp -X` into a new
`SFA2G-HW-002` folder on Colin's Satiator SD card (64 GB exFAT, mounted
as `Untitled`). The three `._` sidecar files were deleted. The card was
unmounted and mounted again, `shasum -a 256 -c SHA256SUMS` passed for all
three files, and the card was ejected. `SFA2G-HW-001` and the stock entry
were left unchanged.

## Route checks

Every run starts from a cold boot with an empty backup and uses pad input
only. No run writes game RAM. Each was run with no cart and with 4 MiB
(`Cart: None` and `Cart: 4MiB Extended RAM` in each emulator log).

| Sheet case | Run | No cart | 4 MiB |
| --- | --- | --- | --- |
| C1, C2 selection, C3 rosters | EXP-0029 `select_gate.py --expect cammy` | all checks passed. Unlock byte `00` at the title and in every mode. Arcade and Training Bison cell `0A 18 1E`, Versus flags `F0` with a `1E` row, Survival and Akuma `0A 18 0A`. Arcade live against `0C` | same, Arcade live against `0D` |
| C2, C3 as written | `cammy_sheet.sh` | Arcade: Start twice on the Bison cell gave `1E`. X, X, X reached a live round against `0F` on stage `000F`. Cue `10` was requested and `S100`/`S101` loaded (that stage's stream). Start, B, Down, Down, A reached `(12,2,0,0)` and Mode Select. Versus: pad 1 Up once from Ryu gave `1E`. RYU on STAGE SELECT gave stage `0000`, cue `3C` (`S3C0`/`S3C1`, her theme). Quit as above. Training: Cammy (`1E`) against Ken (`01`), stage `0001`, cue `3C`. Start opened CONTINUE, BUTTON CONFIG., MENU, QUIT. Down ×3 and A reached Mode Select. Unlock byte `00` at the end | same frames, reads and loads |
| C2 stage music after an Arcade Gen fight | EXP-0032 `capture_route.sh` course `0x20` (boot idle 601), Arcade Gen Music, no long round, verified by `verify_capture.py` | `RESULT PASS`. Course `06 11 01 0F 08 0E 03 0A`, each fight identified as its stage's stream among the 46 pairs, onsets 0.28–0.54 s after the request. Fight two (Gen, Arcade setting) was `S3D` at 0.362 against 0.104 (EXP-0032 at the old level: 0.148). Fight three, right after it, was stage `01` with `S02`. The run reached the title through the credits | `RESULT PASS`, the same course, streams and scores within 0.06. Fight three after the Arcade Gen fight was `S02` with 4 MiB too. Different recording (`8e303cdc…3a73` against `b0a66dec…2f55`): the fights drift a few frames |
| G as written | `gen_sheet.sh` | Cold title flag `00`. Options GEN MUSIC Right gave `01`. Pad 2 Up once from Ryu gave `1E`, and Up twice gave `11`. GEN on STAGE SELECT gave stage `0011` and `S3D0`/`S3D1`. One request, cue `12`, at frame 4496. Start held the timer at 86 for 300 frames, and Start resumed it. After the time-over the timer read 99 again at frame 10002 (round two) with the same names. Quit in round two reached Mode Select | byte-identical recording (`10f190e0…301f`), same reads |
| G, Saturn control | `gen_sheet.sh saturn` | Flag `00`, stage `0011`, `S120`/`S121`, one cue `12` request (frame 4495). The same pause, round two and Quit | not run (the Arcade pair shows no cart effect) |
| H1–H6 | EXP-0028 `vs_routes.sh`, unchanged | Same stage words, names and flags as EXP-0028: `0011` with `S120`/`S121` (flag `00`) and `S3D0`/`S3D1` (`01`), `0005` with `S060`/`S061`, and `0008` with `S090`/`S091` three times. Same Rose SET loads: `AZ100`/`AR090` (H4), `AR090`/`AZ200` (H5), none (H6), `AZ100`/`AR090` (H5 Rose P2). Log 43,240 bytes (EXP-0028: 43,239) | Same stage words, names, flags and SET loads. As in EXP-0028 with 4 MiB, Zangief loaded `PP10_CHA.BIN` and `PL1F0.Z`, and Rose's `PL09_CHA.BIN` went to the cart alias `0x02401000` in both orders. Log 43,240 bytes |

`vs_routes.sh` moves the Versus cursors by fighter byte (`pick`), so it
was not affected by the new CAMMY row. The sheet's press counts were
checked separately in `cammy_sheet.sh` and `gen_sheet.sh`.

### Gen level through pause and round two

[gen_level.py](gen_level.py) compares the no-cart Saturn and Arcade
recordings of `gen_sheet.sh`. Both fighters stand idle on the same frame
schedule, so the main difference is the Gen stream. Recording time is
taken as frame / 59.8828. The recording length agrees with the last
logged frame to about 0.2 s, and the two runs differ by one frame.
(`gen-level.txt`, `RESULT PASS`.)

| Window | Saturn | Arcade | Arcade − Saturn |
| --- | ---: | ---: | ---: |
| Round one, 9 s before the pause (intro, announcer) | -13.97 LKFS | -15.01 LKFS | -1.05 LU |
| Paused, 4.8 s | -48.98 dBFS RMS | -47.93 dBFS RMS | |
| Round one, 64 s after resume | -14.29 LKFS | -14.29 LKFS | **+0.00 LU** |
| Round two, 59 s | -14.52 LKFS | -14.26 LKFS | **+0.26 LU** |

- The music stops in the pause: RMS falls 33.5 dB (Saturn) and 31.1 dB
  (Arcade) from the round-one window.
- No sample is at the 16-bit limit. Peaks are -1.31 and -1.40 dBFS.
- Round two continues the stream. No request was logged after the first,
  and the names in RAM did not change.
- The short first window holds both intros and the round announcement.
  The arcade intro is 3.84 s and the Saturn intro 4.61 s, so they are not
  matched there. EXP-0033 measured the arcade intro 0.25 LU under the
  Saturn intro offline.

This agrees with EXP-0033 (+0.08 LU) on a different route. It is
emulator evidence only. It does not judge clicks at the cuts, the
limiter by ear, or effects over the music in a fight with hits. Those
stay on the hardware sheet.

## Driver faults

These were in the new scripts, not the image. Each faulted run was kept
under its `fault-*` name and rerun from a cold boot.

- `gen_sheet.sh` first idled 1,800 frames in one step. The agent's 30 s
  wait expired (`not halted within 30 s`, frame 14,742). It became three
  600-frame steps.
- The rerun then idled past the end of round two, so the Quit presses
  fell in the round change and were dropped. The last idle became 600
  frames, and the Quit now lands in round two.
- `cammy_sheet.sh` used `roster` for Training. `SELECT.Z` was still
  resident from Versus, so it returned at once, and the cursor walk
  failed. It now waits for the roster state `(1,1,2,0)`.
- An apostrophe added to a comment inside the steps' process substitution
  made Bash 3.2 fail to parse it, and the pads step got no steps.
  `runs.sh` still printed `exit 0`, so each run is judged by its log.
  The comments now have no apostrophes.
- I edited `runs.sh` while its first chain was still running. Bash reads
  a script as it goes, so the chain ended with a syntax error (exit 2)
  after `routes-extram4` had finished. Its log is complete.
- `probe-cammy-none` photographed Training's pause menu before the QUIT
  step was added. It is kept as the source of the menu text.

## Conclusion and uncertainty

Every HW-002 case can be reached on the default image with the pad and
stock menus, with no cart and with 4 MiB, and each reaches the condition
its source experiment tested. The [sheet](sheet.md) and its PDF are the
handoff. Colin reported every case passed on hardware (below).

- The sheet asks for a recording. HW-001 had none, so the H4 pose count,
  the H5 mirror samples and now the Gen level checks are judged better
  from a capture than by ear.
- C2's opponents are random on hardware. The routes and EXP-0032 cover
  all 16 stages her courses draw. The tester records whichever three come
  up.
- Training's QUIT, Versus Up once to Cammy and Up twice to Gen were
  checked from a cold boot. Later visits keep the last cursor, so the
  sheet names fighters there instead of presses.
- Emulator evidence: Mednafen 1.32.1 only. The 1 MiB cart is not on the
  sheet. EXP-0029 covered it in emulation.

## Physical results (2026-12-06)

On 2026-12-06 Colin reported in the session: "All tests passed on
HW-002." No completed sheet, setup table, recording or per-case notes
came back, and none was found in the usual download folders. Evidence
tier: physical Saturn, tester summary only. These results are kept
separate from the Mednafen results above.

| Setup item | Tester entry |
| --- | --- |
| Tester, date | Colin, 2026-12-06 |
| Console, BIOS or mod | Not reported (HW-001 used an NTSC-J Saturn, no mod) |
| Boot method | Not reported. The image was on the Satiator card as `SFA2G-HW-002` |
| 4 MiB cartridge | Not reported (HW-001 used an Action Replay 1M/4M) |
| Video and audio path | Not reported (HW-001 used a RAD2X cable) |
| Backup RAM | Not reported |
| Recording | None returned |

| Case | Reported result | Reading |
| --- | --- | --- |
| C1 cold boot, GEN MUSIC = SATURN | pass | |
| C2 Cammy in Arcade from a cold boot | pass | CAM-005 holds on hardware. |
| C2 three fights, stage music | pass | CAM-004: her fights played their stage music (HW-001 heard her theme on every stage). Opponents and stages not reported. |
| C3 Cammy in Versus and Training, her theme | pass | |
| G Saturn and Arcade Gen level, pause, round two | pass | BGM-003: the HW-001 "a little quieter" difference is gone by ear. |
| G Arcade 44 s, 50–51 s, 54 s loop, effects | pass | No audible limiter artefact or seam was reported. |
| H4 jab poses | pass | Without a recording or per-case note, the six-against-five pose count is still not confirmed frame by frame. |
| H5 Soul Spark, both orders, Lariat | pass | By ear only; the mirror samples are not confirmed by capture. |
| H6 Rose vs Ryu reselect | pass | |
| C4 Cammy after a power cycle (optional) | not stated | "All tests" is read as the required cases. |

The report has no difference from the sheet's expected results, so no
task is opened. Both cartridge columns are read as passed, as the sheet
asks for each case with no cart and 4 MiB; the tester did not say so
case by case. A returned scan, setup table or recording can be added
here later without changing the result.

## Reproduction

From the repository root, with the EXP-0003, EXP-0005 and EXP-0025 inputs
named in EXP-0033:

```sh
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
args=(local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav
      local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin)
py -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  "$PWD/build/EXP-0034/image" "${args[@]}"
shasum -a 256 build/EXP-0034/image/*
./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py \
  "build/EXP-0034/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --check > local/evidence/EXP-0034/image-files.json
bash research/experiments/EXP-0034/runs.sh select-none select-extram4 routes-none routes-extram4
bash research/experiments/EXP-0034/runs.sh cammy-none cammy-extram4
bash research/experiments/EXP-0034/runs.sh gen-arcade-none gen-arcade-extram4 gen-saturn-none
bash research/experiments/EXP-0034/runs.sh cammy-c20-none cammy-c20-extram4
ev=local/evidence/EXP-0034
py research/experiments/EXP-0034/gen_level.py "$ev/gen-saturn-none" "$ev/gen-arcade-none"
for cart in none extram4; do
  py research/experiments/EXP-0032/verify_capture.py "$ev/image-files.json" \
    "$ev/cammy-c20-$cart.log" "$ev/cammy-c20-$cart"
done
uv run research/experiments/EXP-0034/sheet_pdf.py   # build/EXP-0034/HW-002-sheet.pdf
```

## Retained evidence

Paths are relative to `local/evidence/EXP-0034/`.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `image-files.json` | 120,821 | `7e53fa30b48353e3264e8ec21d4120020624bfc1eb5cc2cafc39ca352b632517` |
| `select-none.log` | 3,109 | `30121fec33a358e52d08cc9848ec1302357da6d7c2987af8e8d52f656d01005c` |
| `select-extram4.log` | 3,122 | `4bdb9caa234ff56f0e5d3acf144b31a94b509b222e0fd2efaa0a216ebbc359c4` |
| `routes-none.log` | 43,240 | `74548b3d7d9ebcb11fb6af4eb89fb9457000491ad9b6a48592dc7e6efb97fe59` |
| `routes-extram4.log` | 43,240 | `9dc3f783eac13c2e866f2190aa88549fc70032ee7edcac580026f124b3d3ef4d` |
| `cammy-none.log` | 21,727 | `577a4d88908609f43709479c977051a60b9ae8344b34b33d5fa7c98b0e6a6357` |
| `cammy-extram4.log` | 21,740 | `a48cf576dddc5a7e1c9b1313b7c06f007c8c49e16d42b883e6e6402ba6d8eeda` |
| `gen-arcade-none.log` | 14,755 | `6f7a55d211118f1473f4ba28e1c98ed2f68d178fa76adf1831ba9f6dfdff5946` |
| `gen-arcade-extram4.log` | 14,768 | `cf1a209677923cb2fa312765743be363b945d1eec9d5789430e58e708bd936cc` |
| `gen-saturn-none.log` | 14,644 | `35ea9906375f790e6a45f425638e13dcfec2a891f117453c645e0bf8bc1234b0` |
| `gen-level.txt` | 548 | `6cb39f84bd79506fbf2000679af9186f267bd955f3d41eef00ceda8448ce5830` |
| `gen-arcade-none/run.wav` | 45,911,616 | `10f190e0d07c72fc9be64a160c8dcea671b0fa0bd9dea8444497a3491d1d301f` |
| `gen-arcade-extram4/run.wav` | 45,911,616 | `10f190e0d07c72fc9be64a160c8dcea671b0fa0bd9dea8444497a3491d1d301f` |
| `gen-saturn-none/run.wav` | 45,860,268 | `3f240d52f95db0f1e7fe11b53d440d636762d3a19ec43ddb1eb526c2893fe334` |
| `cammy-c20-none.log` | 32,400 | `b1af4fe0b09e1e89b207495e54a02e910f5d0c18c839faa3eccf688438220dba` |
| `cammy-c20-extram4.log` | 32,223 | `9f143b0b418860fce9a4699115d7243bba47a45aad8a67936ed7b0732343a3d4` |
| `cammy-c20-none.verify.txt` | 1,455 | `b6b789847e986d33e7b8d03ac20a10a40d1943eb3005075bd8c8f7b2864055ad` |
| `cammy-c20-extram4.verify.txt` | 1,455 | `cf9650abc07cbc6b20eb530ea11a5209f14f091bb3ddf247652f96791f9008d1` |
| `cammy-c20-none/run.wav` | 123,228,032 | `b0a66dec0f66c4ee476e29341211873b185c8ad6b9f967a0a276eff3e1312f55` |
| `cammy-c20-extram4/run.wav` | 122,881,428 | `8e303cdc95985d69baed0416295c443ee2287166f67a3c76225c0321cc383a73` |
| `probe-cammy-none/cammy-17.png` | 24,001 | `ed7748f3406421080b85373e861e5aa32b0ca7bde334c87b89a1bf88922a26ce` |
| `probe-cammy-none/cammy-19.png` | 23,993 | `8ac024d509902e8b2633400496fe527d6a28491ac8f277dce97e5555a92a02a5` |
| `build/image.log` | 12,522 | `2dc8050d8fe048a3283daefc6ec13fc70b9d7813fd88e9036fc100b87b86db23` |

The two `cammy-*` route directories keep their screenshots, and the
`fault-*`, `fault2-*` and `probe-*` runs are kept as found.
