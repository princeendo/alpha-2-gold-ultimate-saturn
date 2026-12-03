# EXP-0025 — Cammy's first Arcade fight and the next match

- Task `CAM-002`
- Status `DONE`
- Confidence `CONFIRMED` in Mednafen with no cartridge for normal Arcade
  selection, her first win, and the opponent-two load. The results cover
  the tested routes, inputs, and stock regression below.

## Question and controls

Can Arcade use the stock Cammy unlock, pass her native ID (`1E`) to the
normal loaders, survive a win, and load the next route opponent? Start
from the [EXP-0023 selection gate](../EXP-0023/README.md#selection-gate)
and the [EXP-0024 route rows](../EXP-0024/README.md#arcade-route).
Compare each result with the locked Bison cell and with stock Bison's
first Arcade win.

The unlock byte `0x0600CC3A` was set to the stock earned value `FF`
by a debugger write at the roster, as in EXP-0023. EXP-0024 showed the
game writes that value after a `CAM` first-place entry. No other debugger
writes changed game state, except the round shortcut below.

## Inputs and tools

- `T-1222H V1.000`, original CUE and both tracks, verified by the
  [no-op builder](../../../tools/disc/build_noop.py). `SELECT.Z` and `0.BIN`
  match the EXP-0003 catalog before patching.
- Mednafen 1.32.1 agent build, SHA-256
  `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`
  ([EXP-0005 provenance](../EXP-0005/README.md#inputs-and-tools)). The
  Night Warriors Deluxe client and SH-2 disassembler are unchanged at
  `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT). The Mode 1 sector codec
  is the unchanged Streets of Rage Saturn tool at `456dbdc` (MIT).
- Mednafen 1.32.1 with the [EXP-0008 key-on trace patch](../EXP-0008/scsp-keyon.patch),
  `local/mednafen-build/aud-002-build/src/mednafen`, SHA-256
  `c1da9f151c5bbc737b9b7c6cf7455797d8ea28dc9b7d55634d6412f71ed9c41e`.
  It runs unchanged with the [EXP-0008 runner](../EXP-0008/capture.sh).
- North America BIOS, no cartridge, isolated profiles, SDL dummy video
  and audio, `-sound.volume 0`. Apple clang 21.0.0, Python 3.13.13,
  FFmpeg 9.0.1.
- [launch.sh](launch.sh) starts the agent build with
  [live_keys.c](live_keys.c). The interposer is the EXP-0023 local
  copy, SHA-256 `9fa309afe6d9f335db786fed163f4eea05fc6a5ecfd4ef6a68f84a899f5b1139`.
  It feeds port-1 keys through a FIFO to this process only.
  [drive.py](drive.py) sends keys and agent commands. [fight.py](fight.py)
  holds keys for exact frame counts while the CPU is halted between steps.
  [arcade_run.py](arcade_run.py) performs cold-boot selection and the win
  sequence. [sheet.sh](sheet.sh) tiles screenshots.

## Mode gate

The roster chooser at `0x06068F9A` uses Cammy's table only when the
unlock byte is set and the Training byte is set. Direct reads on the mode
checkpoints identify the mode bytes.

| Mode | `0x0604F3B3` | `0x0604F3B4` | `0x0604F3B7` | `0x0604F3B8` |
| --- | ---: | ---: | ---: | ---: |
| Arcade | 0 | 0 | 0 | 0 |
| Versus | 1 | 0 | 0 | 0 |
| Training | 0 | 1 | 0 | 0 |
| Survival | 0 | 0 | 1 | 0 |
| Akuma | 0 | 0 | 0 | 1 |

The controlled check started from the stock EXP-0023 Arcade roster
checkpoint. It changed `0x06068FDC` in RAM from `89 02` to `00 09`, then
set the unlock byte. Two Start presses on the Bison cell showed Cammy. The
chooser stored `1E` at `0x06068414`. Arcade then loaded `PL1E_CHA.BIN`
and `PL1E0.Z`, showed Cammy on the world map, and started a live Cammy
versus Chun-Li round.

## Post-match failure

The first disc build changed only the gate. Cammy won both rounds against
Dan, and the bonus tally appeared. Then the console reset to the BIOS CD
player. The SH-2 DMA address-error vector `0x06036ECC` fired. The
progression handler had already chosen Sodom, the next route entry.

The state-3 substate table at `0x06049AA4` starts the victory screen
at `0x060207E8`. It calls `0x0600DF98` with the winner's state. That
routine indexes the 30-entry tables at `0x06045F98` (`CDMWUSxx.PAK`),
`0x060454B0` (transfer lists), and `0x06045E30` by fighter ID. It has no
range check. ID `1E` reads `NEXTUS00.PAK` and the transfer word
`0x00010000`. The DMA faults. The disc has `CDMWUS00..12` and
`CDMLUS00..12` and no Cammy victory art.

The state-3 handler at `0x06020652` already has a stock path. It skips
the victory demo when `0x0604F425` or `0x0604630D` is set and the winner's
`+0xC5` byte is clear. It increments the main state word at
`0x0604F368` and sets substate `0x0604F36A` to 11. A RAM test forced this
path for Cammy and loaded Sodom's live fight. Another test entered the
map at substate 7 without the victory demo. It drew no map and reset the
console. That variant was rejected.

## Binary changes

[build_arcade.py](build_arcade.py) verifies both stock files and the
original bytes before patching. Only raw Track 1 sectors 37, 161, 1935,
and 1936 differ from the pinned image.

| File and CPU address | Original | Replacement | Purpose |
| --- | --- | --- | --- |
| `SELECT.Z` `0x06068FD2..0x06069005` | 52-byte stock chooser tail | Training or Arcade with the unlock uses `0x06082978`. Survival, Akuma, Versus, and a clear unlock use `0x06082900`. | Arcade roster gate |
| `0.BIN` `0x06049AA8` | `06 02 07 E8` | `06 00 BF 40` | State-3 substate 1 entry |
| `0.BIN` `0x0600BF40..0x0600BF5F` | 32 bytes of `FF` | `E051 4000 005C 881E 8902 D003 402B 0009 D002 402B 0009 0009 0602 07E8 0602 0680` | Winner `1E` jumps to the stock skip exit `0x06020680`. Every other winner jumps to `0x060207E8`. |

The `0x0600B98C..0x0600BFFF` gap stayed `FF` in two gameplay dumps.
The routine follows the Gen Music cave end at `0x0600BF10`. The program
from `0x0600C000` holds live data, including the unlock byte.

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| `0.BIN` | 291,368 | `3d0169c0a3231040345d2f5328ed5276a6910c10381bb204a12f79bd9d814c08` |
| `SELECT.Z` | 152,232 | `685d3accaff26be1535914fa1eab9846c0cac10ee0aa44602fb2526231ecd7bd` |
| Track 1 | 472,573,248 | `5570ec361c8a0ed551da40160de5607fd88378f364484f6c70f08bda43acc95a` |

Track 2 and the CUE keep their pinned hashes. A runtime read of the
roster overlay matched the patched `SELECT.Z` hash.

## Runtime results

Each final run cold-boots the patched image with no cartridge. Arcade,
Manual, and Normal speed are used throughout.

| Check | Observation |
| --- | --- |
| Locked control | With the unlock clear, two Start presses on the Bison cell select `0A`. Stock Bison faces Adon (course `0x18`). |
| Selection | With `FF`, the second Start shows Cammy's portrait and stores `1E`. The world map shows Cammy with `NEXT` Birdie in England. |
| Route | Course `0x28` copies `08 0e 06 11 0b 0f 03 0a` to `0x0604F476`, matching the disc row `0x0604B317`. |
| Fight-one loads | `PL1E_CHA.BIN` to `0x00290B10`, `PL08_CHA.BIN` to `0x00200000`, `PL1E0.Z` to `0x060A2C00`, `PL081.Z`, `ST08.Z`, `PL1E0.SET`, `PL080.SET`. HUD and name read CAMMY and BIRDIE. |
| Throws | From the round-start checkpoint, walk 30 frames and wait 37. Right with heavy punch throws Birdie to the right. Left with heavy punch throws him to the left. Each deals 16. |
| Specials | Spiral Arrow (QCF+HK) hits for 11 with a first-attack spark. Cannon Spike (F,D,DF+HK) hits jumping Birdie for 14 with its violet effect. Earlier runs against Dan also hit with both and with throws in both directions. |
| Win | Each round, set the CPU's actual and displayed life words to 1 (EXP-0024 method). A Spiral Arrow then KOs Birdie. Cammy's win pose, the bonus tally, and round two follow. Her final win pose shows the stock Bison teleport effect. |
| Transition | The routine at `0x0600BF40` runs once. The victory loader `0x0600DF98` is not called, and no exception vector fires. The state moves to `(4,11)`, then the stage intro. |
| Opponent two | The selector picks `0E`, Rolento, the second row entry. The loader reads `PL1E_CHA.BIN`, `PL0E_CHA.BIN`, `PL0E1.Z`, `STAGE0E`, `ST0E.Z`, and `PL0E0.SET`. In the live round, Cannon Spike hits Rolento for 18 and Cammy walks both directions. |
| Stock regression | Bison's win on the same image runs `0x0600BF40`, then `0x0600DF98`. It shows the WINNER screen with his portrait and quote, the map with `NEXT` Sakura, and a live Sakura fight. |

After Cammy wins, the per-fighter WINNER screen and the between-match map
are skipped. Fight one's map showed Cammy. Her in-fight HUD and win
poses show Cammy. No screen displayed another fighter's portrait for her.

## Voice and effects

Four 8 s key-on traces load the same final fight-one checkpoint at 1.5 s.
[match_keyons.py](match_keyons.py) finds each started sample's exact
bytes in the disc's SET files. The control had no inputs. Birdie hit
Cammy, and Cammy's `PL1E0.SET+0x258` and `+0x7dc` played.

| Run | Samples not in the control |
| --- | --- |
| Cannon Spike | First key-on `PL1E0.SET+0x53d0` (6,438 bytes), then common swing, hit, and impact samples and Birdie's `PL080.SET+0x10304`. |
| Forward throw | `PL1E0.SET+0xb7e8` (1,890 bytes) and common throw and impact samples `PLCOM.SET+0x25db0`, `+0x28d6c`, `+0x27822`, `+0x26bba`. |
| Spiral Arrow | Wall-clock replays at three times added only common swing samples. The call was not isolated. |

The WAVs contain game audio (Cannon Spike run: −15.1 dB mean, −1.2 dB
peak from 1.6 s). Cammy's voice samples come from her own bank on the
pinned disc.

## Resource limit

The next-match loader at `0x0600DAE6` compares archive sizes from
`0x06044880` by fighter ID. The larger archive goes to `0x00200000`
(592,656-byte slot), the other to `0x00290B10` (455,920 bytes). Both
size and filename tables already list `1E` as `PL1E_CHA.BIN`, 404,000
bytes. The smaller archive in any Cammy pair is at most 404,000 bytes.
Zangief's 592,643 bytes is the largest. Every route pair fits with no
cartridge. `PL1E0.Z` uses 83,803 of the 118,784-byte P1 overlay region.
No cart requirement is proposed.

## Uncertainty and scope

- Tested routes are course `0x40` (Dan, then Sodom) on the first build
  and course `0x28` (Birdie, then Rolento) on the final build. Physical
  Saturn and 1 MiB and 4 MiB carts were not tested.
- A Cammy loss, continue, game over, P2 challenger, and full clear are
  outside this task. The victory screen and continue path may use
  fighter-indexed resources for her. These checks belong to CAM-003.
- The round shortcut changes the CPU's life before the KO. KOs, win
  poses, bonuses, and progression use normal game logic.
- The unlock flag came from a debugger write, not a saved backup.

## Reproduction

From the repository root in Bash:

```sh
exp=research/experiments/EXP-0025
out="$PWD/build/EXP-0025/image"
./invenv.sh python -B -m research.experiments.EXP-0025.build_arcade \
  local/disc_images/saturn_gold_us "$out" local/evidence/EXP-0003/track1-files.json
cue="$out/Street Fighter Collection (USA) (Disc 2).cue"
run="$PWD/local/evidence/EXP-0025/final-none"
bash "$exp/launch.sh" "$run" "$cue"
./invenv.sh python -B "$exp/drive.py" "$run" 'bpmode log' \
  'bp pc 06036EB4-06036EB4 06036EBC-06036EBC 06036EC4-06036EC4 06036ECC-06036ECC 060169FE-060169FE 06016BF0-06016BF0 060234A4-060234A4 0600BF40-0600BF40 0600DF98-0600DF98' pause
./invenv.sh python -B "$exp/arcade_run.py" "$run" select cammy --unlock
./invenv.sh python -B "$exp/fight.py" "$run" throw-right 'load fight1-active' \
  'hold right 30' 'idle 37' 'hold right+z 3' 'idle 60' snap
./invenv.sh python -B "$exp/arcade_run.py" "$run" win cammy-win
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
```

The course depends on selection timing. Replace `right+z` with `left+z`
for the other throw. Use `idle 16` and `seq down/down+right/right+c 3`
for Spiral Arrow. Use `idle 31` and `seq right/down/down+right/down+right+c 3`
for Cannon Spike. For the stock regression, run in a new directory and
omit `--unlock`.

For the voice traces, write the key schedules described above. F7 loads
the slot at 1500 ms. Copy `fight1-active.mc0` to the slot and run EXP-0008
`capture.sh` with `GOLD_SCSP_KEYON=1`, `GOLD_MEDNAFEN` set to the trace
build, `GOLD_CAPTURE_CUE`, and `GOLD_CAPTURE_SLOT` set to
`Street Fighter Collection (USA) (Disc 2).1b9d1525e882ed3b624df0184dd2021f.mc0`.
Pass the control and action `mednafen.log` files to `match_keyons.py`.
The schedules use scancodes 64 (F7), 22, 7, 91, and 94.

## Retained evidence

Raw evidence is under ignored `local/evidence/EXP-0025/`. The first
three groups come from the stock-overlay RAM test and the gate-only build.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `control/arcade-start2.png` | 38541 | `d2ce88dc4753253c79c99fa327f2fa7fe6b7e06a150083261119db2256744d77` |
| `control/sheet-b.png` | 473000 | `e23a1e0cab00ade5c7997062480640632449c9bcd29aabe5cb4a71fab8184b7b` |
| `arcade-none/post-sheet1.png` | 312004 | `af5ac7b293b6290949577eaaeb70b278e07105d66bc6929201645654d6e229f1` |
| `arcade-none/events-first-pass.log` | 6901 | `60067f7a65a70ccf22dcd998c4a22f67d3f65d1805a3b6787fb2aff3a5ca6536` |
| `arcade-none/fight1-won.mc0` | 2324438 | `d04b3a98417b57eadee8beaca141d5484cc7d51905e6554b7ae1583f9d44be4c` |
| `arcade-none/skiptest-sheet.png` | 423860 | `ad45f8785c46d42eb4254f1b8678534533263148c14647756beaca69510217f6` |
| `arcade-none/map7-sheet.png` | 131699 | `c39d5938fe32575ded9022cba9621cae20e0585f3a34bfb25fb3808721c0621e` |
| `arcade-none/bisonctl-sheet.png` | 491341 | `7d6cd1e48177ab9914d5c19030c4a520e7ddb729f0658529d8cdf335e16bf139` |
| `final-none/roster.mc0` | 2057176 | `6fc61b3851eb8a492ddce0e611c6d7d4bb91a53914823a80610ec3b3885f3207` |
| `final-none/selected.png` | 38588 | `7f7889e627ed60c189743325f72a697f16ba9140de629246f904770a4e926512` |
| `final-none/to-fight-03.png` | 31009 | `5da56c9462ae4b12ba63f15ad64308e8a9d916466a6df7b4f6cb21ae71a2d80f` |
| `final-none/fight1-active.mc0` | 2325021 | `202c3edd9be8bf5122b04e9bc3ace7332d6b910fafb27cd2a4d0e873125e0ffa` |
| `final-none/throws.png` | 438241 | `ed7de5e573e5088a4d7a7ca538e8cb992ee57c4eb6c3ca111c4194b63e0b9877` |
| `final-none/specials.png` | 425218 | `7decf936d7f4e9664b76c9d58cb44b0a0fa1b131028d15dc05c288847294406c` |
| `final-none/cammy-win-sheet.png` | 581486 | `d82166945a7aa7b2d0e13856c443ec552050749545e08a7884d224acf2af5634` |
| `final-none/r2pose.png` | 318889 | `7f8345f6ee745430393081df450e4158ccb01d754120f67c0c411d5b6794c49a` |
| `final-none/cammy-win-next.mc0` | 2520188 | `7e42034be61a0c11ca7b8f7ef9856c6e387fb76686892253dfb02865ce0e56d8` |
| `final-none/fight2.png` | 444819 | `a8f829dca87210ce018b7587c75eb403fdb9933e8948edb9ad2eb7238ddf64b8` |
| `final-none/agent/events.log` | 21979 | `a805f9927ca845f894e37a55bec8af1164245263e9f6107bc208e68e2600a84c` |
| `final-none/win.log` | 1132 | `cd39f8bd325cd8e2bd3eca8889ba4bd583e94d4b470dcc37388eb16bb78fa645` |
| `final-stock/selected.png` | 36478 | `84b0f82d48372e2a8286f7c9d042840778b37cd48030ec613671b6ca3653bef1` |
| `final-stock/stock-sheet.png` | 587877 | `35a634deb1ad445d7ef9c0bc6b73e281535a038b0d35d79fc83c4381ea9fd6a6` |
| `final-stock/agent/events.log` | 23853 | `6d1af1fd7a872e097223ae4f7848d089a3742b0ce33d30c06ce0e8d45b4bda25` |
| `final-stock/win.log` | 1842 | `4c3bea12a796da37e591b11b0a71eaa4acbe37aa925404c9cf53879e2ff1d490` |
| `audio/control.VW155S/mednafen.log` | 11519 | `9ad154895966781cd8d749b8d6194537b448efc77a197420fa5afe395f7cf340` |
| `audio/spike.MoSiQC/mednafen.log` | 8291 | `e10f44993366ed8e1381eab2bdceffa1b033ede6bc9ccf6d5b415391f8a24d39` |
| `audio/spike.MoSiQC/run.wav` | 1601380 | `beac45265dcd2649f2e13e786e6fee9a1bf372f55fabba9301884e59eb8f8b35` |
| `audio/throw.TvWmsH/mednafen.log` | 6691 | `f7159ee4b44c6872027b73d1c2c122551ed1e226cbab59655cae29db4f561be5` |
| `audio/keyon-report.txt` | 2850 | `03c3e2176fcb1751ca87d314855fab6a593387c73ee8da0c3d12ac8467b98895` |
| `audio/keyon-report-spiral.txt` | 358 | `f2b08329af3e04cffcffa0ce51fb4a4b946719c1abaab5d504fd5f8fd6f5552d` |
