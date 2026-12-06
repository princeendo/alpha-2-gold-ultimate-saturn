# EXP-0028 — HW-001 test sheet routes

- Task `HW-001`
- Status `DONE` (physical run recorded 2026-12-04; differences opened as
  CAM-004, CAM-005, BGM-003, and HW-002)
- Confidence `CONFIRMED` in Mednafen 1.32.1 for the sheet's menu routes
  on the EXP-0027 image. The physical results are one tester's observations
  by eye and ear on one Saturn, without a recording. See
  [Physical results](#physical-results-2026-12-04).

## Question and controls

The EXP-0027 gate reached its Versus stages by writing the stage word
`0x0604F3C4` from the debugger. It also unlocked Cammy by writing `FF`
to `0x0600CC3A`. A tester on a console cannot do either. Can every
HW-001 case be reached on the candidate image with only the pad and the
stock menus? Does each reach the same match condition as the gate run?
The controls are the EXP-0027 gate values and the EXP-0024 stock unlock
rule.

The failure case from the INT-001 design review is the Rose/animation
byte collision. It is repeated here on the rebuilt inputs before the
sheet uses the image.

## Inputs and tools

- Pinned `T-1222H V1.000` CUE and tracks, catalog, EXP-0005 WAV and
  EXP-0025 portrait cells, with the hashes in
  [EXP-0027](../EXP-0027/README.md#inputs-and-tools).
- The EXP-0027 [builder](../EXP-0027/build_combined.py), unchanged.
- Mednafen 1.32.1 agent build (Cyberbots `build-agent`), SHA-256
  `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`,
  with the isolated `gold-us` profile, SDL dummy video and audio,
  `SDL_MAC_BACKGROUND_APP=1`, and `-sound.volume 0`. [launch.sh](launch.sh)
  is the EXP-0025 launcher plus port 2 bindings. Night Warriors Deluxe
  agent client and SH-2 disassembler at
  `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT), unchanged.
- [pads.py](pads.py) steps the halted emulator frame by frame with both
  pads, as EXP-0025 `fight.py` does. It reads RAM, logs loader and write
  breakpoints, and moves the Versus and STAGE SELECT cursors by their RAM
  values.
- Python 3.13 through `./invenv.sh`.

## Failure case and image

The design-review failure case still holds on the rebuilt inputs. With
`--layout prototype` the builder stops before creating its output
directory:

```text
Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3
```

It exits with status 1, and `build/EXP-0028/prototype` does not exist. The
conflict line and the build lines before it match the EXP-0027 log. Only
the traceback differs: it cites lines 328 and 354 of the builder as
committed in `26448f1` and unchanged since, and the retained EXP-0027 log
cites 327 and 353. The normal layout rebuilt the candidate into
`build/EXP-0028/image` with the recorded hashes. Track 1 is
`775037cc…c494` (481,282,704 bytes). Track 2 `77f50b84…5ae2` and the
CUE `a5f0d6fd…1345` are the pinned originals. The image has 208,310
sectors (46:17).

## Stock routes found

**Versus STAGE SELECT.** In stock Gold Versus, the screen after fighter
selection offers MODE SELECT and SPEED SELECT. Start on that screen starts
the match at once. The stage word `0x0604F3C4` then comes from the code
at `0x0601620C`, which reads byte 12 of the choosing player's record
(`0x060635A6 + 0x10 × side`). It is zero there, so `0x06016222` picks a
random entry from the 32-word table at `0x06047CD8`. Gen's stage `0x11`
has 2 of the 32 entries. Instead, confirm each row with A on both pads
(pad 1, pad 2, pad 1, pad 2, then pad 1 for the speed). The first player
to confirm owns the choice (`0x060635A4`). The select state then
advances to substate 3, handled by `0x06015D38`, and shows **STAGE
SELECT**. It has three columns of seven names: AUTO, RYU, KEN, AKUMA,
CHARLIE, CHUN-LI, ADON / SODOM, GUY, BIRDIE, ROSE, M.BISON, SAGAT, DAN /
SAKURA, ROLENTO, DHALSIM, ZANGIEF, GEN, BOSS1, BOSS2. The cursor is at
`0x060635A7`. A stores the index, and the stage word becomes index − 1.
AUTO (0) keeps the random table. GEN (`0x12`) gave `0011`, ADON (6)
`0005`, and BIRDIE (9) `0008`. These are the three words that the
EXP-0027 gate forced.

**Quit.** Start shows `1P PAUSED`. B opens CONTINUE, BUTTON CONFIG., and
QUIT. Down twice and A return to the title. Down and A without B leave
the game paused. A second Start resumes the round. In a probe from a live
Ryu versus Gen checkpoint, the timer byte `0x0604F3CD` stayed at `60`
while paused, then read `5D` and `5A` 150 and 300 frames after the
second Start. B then A left it at `63` for 300 frames. Screenshots from
these runs can show an older frame (as in EXP-0027), so the timer
decides. After a Quit, Mode Select opens on ARCADE and the
Versus list keeps the last fighters.

**Options.** GEN MUSIC is row 12, two Up presses from DIFFICULTY. Right
sets ARCADE (`0x0600BE30` = `01`). Start returns to Mode Select on
OPTION.

## Route checks

[vs_routes.sh](vs_routes.sh) runs H1 to H6 of the [sheet](sheet.md) in
one cold-boot session per cart, using only pad input. Fighters come from
the Versus list, and stages from STAGE SELECT. Loader breakpoints at
`0x060169FE` and `0x06016BF0` log every file opened. Values are read
after round one is live.

| Case | Stage word | Stage music | Flag | No cart: loads | 4 MiB: loads |
| --- | --- | --- | --- | --- | --- |
| Cold title, Options | — | — | `00`, row shows SATURN | — | — |
| H2 Ryu v Gen, Saturn | `0011` | `S120.MUS`, `S121.MUS` | `00` | `ST11.Z`, stock fighters | same |
| H3 Ryu v Gen, Arcade | `0011` | `S3D0.MUS`, `S3D1.MUS` | `01` | same | same |
| H4 Zangief v Rose, ADON | `0005` | `S060`, `S061` | `01` | `PL10_CHA.BIN` → `0x00200000`, `PL09_CHA.BIN` → `0x00290B10`, `PL100.Z`, `AZ100.SET`, `AR090.SET` | `PP10_CHA.BIN` → `0x00200000`, `PL09_CHA.BIN` → `0x02401000`, `PL1F0.Z`, `AZ100.SET`, `AR090.SET` |
| H5 Rose v Zangief, BIRDIE | `0008` | `S090`, `S091` | `01` | `PL101.Z`, `AR090.SET`, `AZ200.SET` | same |
| H6 Rose v Ryu, BIRDIE | `0008` | `S090`, `S091` | `01` | `PL001.Z`, no added SET | same |
| H5 Zangief v Rose, BIRDIE | `0008` | `S090`, `S091` | `01` | as H4 no cart, on `ST08.Z` | as H4 4 MiB, on `ST08.Z` |

The no-cart and 4 MiB logs have the same length (43,239 bytes) and the
same sequence of steps. The fighter loads match the EXP-0027 table:
the mirror archive, `PL1F0.Z`, and Rose at the cached cartridge alias
with 4 MiB, and the stock files without a cart. The Rose hook's packed
SETs load in both orders and not for Rose versus Ryu. The match conditions
are therefore those of the gate runs. The gate's pose, audio-trace, and
Cammy measurements apply to these routes. No pose or sound measurement
was repeated here.

[unlock_route.sh](unlock_route.sh) checks H7's unlock without writing
`0x0600CC3A`. With no cart, M. Bison was selected from Ryu's cell and
won every round by the EXP-0024 time-over writes. These stand in for a
player's wins and touch no score, ranking, or unlock byte. The run
reached the first-place prompt `(1,4,5,0)` at frame 43,045 with the
unlock byte `00`. Right twice, A, A, Right twelve times, A, A entered
`CAM`. The prompt screenshot is byte-identical to the stock EXP-0024
snapshot (`089141a8…7e7c`). At the title after submission (frame
45,072), `0x0600CC3A` read `FF`. On the Arcade roster from that title
checkpoint, the cursor reached Bison (`0A`). Two Start presses changed
the selection to `1E`, and the roster showed Cammy's portrait and name.
X, X, X confirmed her, Manual, and Normal. Round one went live with
`1E` against Ken (`01`). The EXP-0027 gate covers the rest of her run.

The first selection attempt in the same session moved Right, Right,
Down, Down, Down from where the cursor was. After the Bison clear the
Arcade cursor already sat on Bison, so it landed on Charlie (`03`). The
Start presses there did not select Cammy. The rerun moves by the
fighter byte. The sheet tells the tester to move to M. Bison, not to
count presses.

The 4 MiB run gave the same result (see [4 MiB unlock](#4-mib-unlock)).

## 4 MiB unlock

The same route with `-ss.cart extram4` (`Cart: 4MiB Extended RAM`)
reached the first-place prompt `(1,4,5,0)` at frame 43,022, again
against Ryu, with the unlock byte `00`. The same inputs showed
`1st CAM` with the cursor on End (`initials-04.png`). At the title
(frame 45,049) `0x0600CC3A` read `FF`. The selection step then stopped
on a script error before reading the roster. Bash 3.2 rejects the empty
`start` array under `set -u`. After the fix (`${start[@]+…}`), a
selection-only run from that title checkpoint read `FF`. The cursor
reached Bison (`0A`), and two Start presses gave `1E`. Round one went
live with `1E` against Ken. No SH-2 exception-vector hit was logged in
either cart's clear.

## Driver faults

- The first route run's Quit pressed Start, Down, Down, A without B. The
  game stayed paused, so the second Gen case ran its menu steps in the
  paused round and stopped at the STAGE SELECT check. The rerun adds B.
- `unlock_route.sh` expanded an empty array under `set -u`, which the
  macOS Bash 3.2 rejects. It ended the first 4 MiB run after the title.
- These faults were in the scripts, not the image. The image needed no
  change, and the sheet's text was corrected to match the verified
  inputs.

## Conclusion and uncertainty

Every HW-001 case can be reached on the candidate image with the pad and
stock menus. Each reaches the stage, fighters, cart path, music, and
added files of its EXP-0027 gate run. The prepared [sheet](sheet.md) is
the handoff point. Physical results are pending and are Colin's to
record. Evidence tier: Mednafen 1.32.1 agent build, no cart and 4 MiB.

- A human cannot count jab poses at full speed. The sheet asks for a
  video, or for the case to be marked not judged.
- The unlock and Cammy selection were checked with no cart and 4 MiB.
  Her full run with each cart is EXP-0027 evidence, reached there with
  the unlock byte written.
- H7 needs a full Bison clear and a Cammy clear in one power-on session
  for each cart. The unlock flag is in work RAM, and its backup
  persistence is still open (EXP-0024).
- The unlock rule (`0x06032476`) requires M. Bison (`0A` or `18`), first
  place, and `C A M`. Bytes `0x33` and `0x34` of the score-entry record
  must also be zero. Their meaning was not traced. A Bison clear without
  a continue met the rule here and in EXP-0024.
- The 1 MiB cart is not in the sheet. The gate covered it in emulation.

## Satiator card

On 2026-12-04 the three files in `build/EXP-0027/image/` were copied
with `cp -X` into a new `SFA2G-HW-001` folder on Colin's Satiator SD card
(64 GB exFAT, mounted as `Untitled`). The copy left macOS `._` sidecar
files, which were deleted. A `SHA256SUMS` file lists the build hashes.
The card was unmounted and mounted again, and `shasum -a 256 -c SHA256SUMS` passed for all three files.
Then the card was ejected. The stock `Street Fighter Collection (USA)
(Disc 2)` entry was left unchanged. The Satiator replaces the CD drive,
so the cartridge slot is free for the 4 MiB cart.

## Printable sheet

`sheet_pdf.py` is a uv inline script (reportlab 4.4.4) that writes the
sheet as a fill-in PDF. Run `uv run research/experiments/EXP-0028/sheet_pdf.py`.
It writes `build/EXP-0028/HW-001-sheet.pdf`, four Letter pages with no
filled areas. Each page is about 4-5% dark pixels when rasterized. Colin
prints it, fills it in at the Saturn and returns a scan.

## Physical results (2026-12-04)

Colin ran the printed sheet (`sheet_pdf.py` output) on a Saturn and
returned a four-page scan. The scan is kept at
`local/evidence/EXP-0028/hardware/alpha2-feedback-01.pdf` (4,630,821
bytes, SHA-256
`d7360b76247ca21bfb75ff8cb258f3ad115b29efa483317d594ee73e3c9e4c87`).
Evidence tier: physical Saturn, tester observation by eye and ear, no
capture. These results are kept separate from the Mednafen results above.

| Setup item | Tester entry |
| --- | --- |
| Tester, date | Colin, 2026-12-04 |
| Console | NTSC-J. Model not recorded ("unsure of model") |
| BIOS or region mod | None |
| Boot method | Satiator, beta firmware 157, entry `SFA2G-HW-001` (yes) |
| 4 MiB cartridge | Action Replay with a 1M/4M switch. The switch position was not written down; the 4 MiB column assumes 4M |
| Video and audio path | RAD2X cable |
| Backup RAM | No existing save |
| Recording | No |

| Case | No cart | 4 MiB | Tester notes and reading |
| --- | --- | --- | --- |
| H1 cold boot, GEN MUSIC = SATURN | pass | pass | |
| H2 Gen, Saturn music, loop, pause, round two | pass | pass | A note ("Stage Select") is crossed out. |
| H3 Gen, Arcade music, loop, pause, round two | pass | pass | "Music seems a little quieter than Saturn." Opened as BGM-003. |
| H4 jab poses (6 with 4 MiB, 5 without) | pass (ticked) | pass (ticked) | Poses and frames entered as "?". "Can't really tell a difference. No errors show." No visible fault, but the pose count was not judged. Moved to HW-002. |
| H5 Soul Spark, Rose P1 | pass | pass | |
| H5 Soul Spark, Rose P2 | pass | pass | |
| H5 Lariat with no cart and 4 MiB | pass | pass | "No distinguishable sound difference. I think that's the nature of human judgment." No cart-to-cart difference, as expected. A comparison by ear cannot confirm the mirror samples. Moved to HW-002. |
| H6 Rose vs Ryu reselect | pass | pass | "Works, I guess? No errors." |
| H7 Bison clear and CAM unlock | not run | pass | Colin cut H7 to the 4 MiB session, which the sheet allows. |
| H7 Cammy selection and clear | not run | pass | "Cammy's music plays instead of opponent's in each stage." Opened as CAM-004. |
| H7 unlock after power cycle (optional) | fail | fail | Cammy was not selectable after power off and on. Both columns are ticked Fail, although the no-cart unlock was not run. Colin asked for Cammy to be unlocked by default and will not test the unlock again. Opened as CAM-005. |

Differences from Mednafen, and from the sheet's expected results:

- **Cammy's stage music (CAM-004).** On hardware, Cammy's Arcade fights
  played her music on each stage instead of the opponent's stage music.
  The EXP-0025 to EXP-0027 Mednafen runs did not log stage music during
  her fights, so it is not yet known whether Mednafen shows the same thing.
- **Unlock persistence (CAM-005).** The stock `CAM` unlock worked with
  4 MiB, but it was lost at power off. This answers the persistence
  question left open by EXP-0024 for this hardware. Colin decided that
  Cammy should be unlocked by default.
- **Gen Arcade level (BGM-003).** The arcade arrangement sounded slightly
  quieter than the Saturn arrangement. Its level was not measured.
- **Unconfirmed by ear and eye (HW-002).** The H4 pose count and the H5
  mirror samples need a capture to confirm. Neither showed a fault.

## Reproduction

Since [EXP-0033](../EXP-0033/README.md) the builder defaults to the BGM-003
arcade Gen level (`--gen-gain 10.41` with the peak limiter). Add
`--gen-gain 0` to every image build below to reproduce this record's images.

From the repository root, after restoring the EXP-0003, EXP-0005, and
EXP-0025 inputs named in EXP-0027. Since [EXP-0029](../EXP-0029/README.md)
the builder defaults to `--unlock default`. Add `--unlock earned` to the
image build to reproduce this record's Track 1:

```sh
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
args=(local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav
      local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin)
py -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  "$PWD/build/EXP-0028/prototype" "${args[@]}" --layout prototype   # exits 1
py -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  "$PWD/build/EXP-0028/image" "${args[@]}"
shasum -a 256 build/EXP-0028/image/*
cue="$PWD/build/EXP-0028/image/Street Fighter Collection (USA) (Disc 2).cue"
ev="$PWD/local/evidence/EXP-0028"
for cart in none extram4; do bash research/experiments/EXP-0028/vs_routes.sh "$cue" "$ev" "$cart"; done
for cart in none extram4; do bash research/experiments/EXP-0028/unlock_route.sh "$cue" "$ev" "$cart"; done
# Selection only, from a saved post-unlock title checkpoint of that run:
bash research/experiments/EXP-0028/unlock_route.sh "$cue" "$ev" none totitle-s005
```

## Retained evidence

Paths are relative to `local/evidence/EXP-0028/`.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `prototype-layout.log` | 11,201 | `aa09ce5e5239b346b6040d463ef5015a2a79e0ac432e4ae734ca7f0588e44c62` |
| `build-image.log` | 11,602 | `b1f0df048ae630053afee8bbd4a7be1ab2ac630add591574245f62f10ebbd504` |
| `routes-none.log` | 43,239 | `0a94d98c0945a69c69e6ccd2fe55fe7fc3259da0cde6f7dbf73b5cecf9e02a96` |
| `routes-extram4.log` | 43,239 | `b08de73b31a664db7be32e860cf0fe31bbb952402719702cfdc6b29dbfb2616e` |
| `unlock-none.log` | 35,912 | `76dd006a004c012aa5b6ed1f4edaff09de301239a324827e771d1eab712f6e80` |
| `unlock-none-select.log` | 2,998 | `ee5518c7055c0a4014a6399609663c99bccff8df2804a7931a3563ff4f1fa1f2` |
| `unlock-extram4.log` | 33,235 | `6e80ae80cbe65107fd55a9b3527069a6325270ec0c0bb75eafd799cd7a2f535d` |
| `unlock-extram4-select.log` | 3,001 | `08b03e20e6173eae91529541e4935b1298095e95f001eac664cc2672de6ba933` |
| `unlock-none/initials-05.png` | 4,368 | `089141a881201c63e878c0b6cb97b8a5d0ccbed95b88232a0eb6bd620304ae7c` |
| `unlock-none/cammy-06.png` | 38,510 | `8a3a26b075a8b5df77f305db510ea0856e190d72458c670784697c3ba773b72a` |
| `unlock-none/cammy-07.png` | 32,070 | `50f9e4eeeb4a59f38e4599ad2e6a57c552d5419354f003dfae3575128b46800f` |
| `vs-none/vs-03.png` (MODE/SPEED SELECT) | 10,626 | `a16f7eabf3da8e85cb0ed2195435c32299c04beb693db11a0841de046d3af192` |
| `vs-none/st2-02.png` (STAGE SELECT) | 11,066 | `3c28efe04aab4e055583c5f76f4d10af5b9c388acff9b18f472c60129eabc420` |
| `vs-none/gen-01.png` (cursor on GEN) | 11,054 | `6901472e481573ed67f59956acc24980c6492f5db2c8730a64877c3ab19a9831` |

The probe runs that found the routes are under `vs-none/` and `probe/`.
