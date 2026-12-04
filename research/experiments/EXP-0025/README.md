# EXP-0025 — Cammy's first Arcade fight, victory screen, and next match

- Task `CAM-002`
- Status `DONE`
- Confidence `CONFIRMED` in Mednafen with no cartridge for normal Arcade
  selection, her first win and WINNER screen, the map, and the
  opponent-two load. The results cover the tested routes, inputs, and
  stock regression below.

## Question and controls

Can Arcade use the stock Cammy unlock, pass her native ID (`1E`) to the
normal loaders, show her through VS and victory, and load the next route
opponent? Start from the [EXP-0023 selection gate](../EXP-0023/README.md#selection-gate)
and the [EXP-0024 route rows](../EXP-0024/README.md#arcade-route). Compare
each result with the locked Bison cell and with stock Bison's first
Arcade win on the same image.

The unlock byte `0x0600CC3A` was set to the stock earned value `FF`
by a debugger write at the roster, as in EXP-0023. EXP-0024 showed the
game writes that value after a `CAM` first-place entry. Each round of a
scripted win also sets the CPU's actual and displayed life words to 1,
the EXP-0024 method. The final KO, win poses, bonus, victory screen, and
progression use the game's own logic.

## Inputs and tools

- `T-1222H V1.000`, original CUE and both tracks, verified by the
  [no-op builder](../../../tools/disc/build_noop.py). `0.BIN`, `SELECT.Z`,
  `PL1E0.Z`, `PL1E1.Z`, `CLDEMOW.Z`, and `CDMWUS0A.PAK` match the EXP-0003
  catalog before patching.
- Mednafen 1.32.1 agent build, SHA-256
  `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`
  ([EXP-0005 provenance](../EXP-0005/README.md#inputs-and-tools)). The
  Night Warriors Deluxe client, SH-2 assembler, and disassembler are
  unchanged at `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT). The Mode 1
  sector codec is the unchanged Streets of Rage Saturn tool at `456dbdc`
  (MIT). The root-directory append follows the
  [EXP-0014 installer](../EXP-0014/build_native.py).
- Mednafen 1.32.1 with the [EXP-0008 key-on trace patch](../EXP-0008/scsp-keyon.patch),
  `local/mednafen-build/aud-002-build/src/mednafen`, SHA-256
  `c1da9f151c5bbc737b9b7c6cf7455797d8ea28dc9b7d55634d6412f71ed9c41e`,
  run with the unchanged [EXP-0008 runner](../EXP-0008/capture.sh).
- North America BIOS, no cartridge, isolated profiles, SDL dummy video
  and audio, `-sound.volume 0`. Apple clang 21.0.0, Python 3.13.13,
  FFmpeg 9.0.1.
- Run tools in this directory:
  - [launch.sh](launch.sh) starts the agent build with
    [live_keys.c](live_keys.c). The interposer is the EXP-0023 local
    copy, SHA-256 `9fa309afe6d9f335db786fed163f4eea05fc6a5ecfd4ef6a68f84a899f5b1139`.
    It feeds port-1 keys through a FIFO to this process only.
  - [drive.py](drive.py) sends keys and agent commands.
  - [fight.py](fight.py) holds keys for exact frame counts while the CPU
    is halted between steps.
  - [arcade_run.py](arcade_run.py) performs cold-boot selection and the
    win sequence.
  - [wipe_trace.py](wipe_trace.py) logs the map wipe's random colour
    choice from a savestate.
- Analysis tools in this directory:
  - [render_vdp1.py](render_vdp1.py), [portrait.py](portrait.py), and
    [capture_portrait.py](capture_portrait.py) read VDP1 command lists
    and cells.
  - [state_cram.py](state_cram.py) extracts CRAM from a savestate, which
    the agent cannot read directly.
  - [match_keyons.py](match_keyons.py) attributes traced samples to disc
    SET files.
  - [audit_image.py](audit_image.py) checks Track 1 against the catalog.
  - [sheet.sh](sheet.sh) tiles screenshots.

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

## Victory screen

A first disc build changed only the gate. Cammy won both rounds against
Dan and the bonus appeared. Then the console reset to the BIOS CD player.
The SH-2 DMA address-error vector `0x06036ECC` fired. The victory loader
`0x0600DF98` indexes 30-entry tables by the winner's ID:
`0x06045F98` (`CDMWUSxx.PAK`), `0x060454B0` (transfer lists), and
`0x06045E30` (portrait layouts). Entry `1E` reads `NEXTUS00.PAK` and the
transfer word `0x00010000`.

The disc has no Cammy victory pack. A temporary build sent her wins to the
stock skip-demo exit `0x06020680`, which omits the WINNER screen and map.
Entering the map at substate 7 without the victory demo drew nothing and
reset the console. Both were replaced by the design below.

The stock victory data showed the following.

- `CDMWUSxx.PAK` holds eight chunks, each padded to 2,048 bytes in the
  file. Bison's and Ryu's packs differ only in chunk 1, the 0x3000 bytes
  loaded to VDP1 `0x05C58000`. These are 16×16 4bpp cells.
- In the stock WINNER screen, Bison's portrait has the same 19,707 opaque
  pixels as his roster portrait, moved by (+32, +16). Roster colour banks
  `0x620`, `0x630`, and `0x640` become victory palettes 2, 3, and 4
  (`0x6B0`, `0x6C0`, `0x6D0`). The match is pixel-exact.
- A layout record is `u16 cells, u16 6, u32 rows`. It continues with runs
  of `u16 first cell, u16 palette, u16 count-1`. Row placement starts at
  `s16 x, s16 y` from the object origin (112, 96), with the first row's
  count. Each later row is `s16 x from the previous row's last cell, u8 4,
  u8 count-1`. RAM edits to Bison's rows moved the sprites as predicted.
- Cammy's victory palette is already stock. The ID ≥ `0x18` palette path
  reads offset table `0x0604F1AC`, whose entry `1E` is `0x600`. That
  selects `0x06043DA0` in the table at `0x060437A0`. Those 96 bytes equal
  her roster CRAM banks `0x620..0x64F` in a stock savestate. A second
  colour variant follows at `0x06043E00`.
- The base-fighter map `0x0604B472` and the `CLDEMOW.Z` object scripts
  `0x002F1770` already include `1E`. Her script reads its layout at the
  layout pointer plus `0x198`.
- Win quotes are four records at `PL1E0.Z`/`PL1E1.Z` offset `0x5314`
  (`u32 lines<<24, 0, line pointers`). Cammy's copies repeated Bison's
  lines. Stock lines are centred with spaces to 39 characters.

Cammy's roster portrait is 76 cells in 10 contiguous rows. They lie at
x ≡ 15 and y ≡ 1 (mod 16), without overlaps or gaps. The cells come from a
direct VDP1 dump of the stock image's Training roster with the unlock
set. That capture matches the same cells in an Arcade roster dump. The
disc stores roster portraits compressed, so the builder takes the dump as
a hashed input.

## Binary changes

[build_arcade.py](build_arcade.py) checks every input hash and original
byte. [audit_image.py](audit_image.py) finds 439 stock payloads unchanged,
the four patched files, and one new file. Every stock extent keeps its
catalog LBA. Two independent builds produce byte-identical tracks.

| File and CPU address | Original | Replacement | Purpose |
| --- | --- | --- | --- |
| `SELECT.Z` `0x06068FD2..0x06069005` | 52-byte stock chooser tail | With the unlock, Training or Arcade uses `0x06082978`. Survival, Akuma, Versus, and a clear unlock use `0x06082900`. | Arcade roster gate |
| `0.BIN` `0x0600E09A..0x0600E0AD` | `655C D031 4508 D231 1F51 055E 54F1 342C 4C0B 6442` | `D332 430B 0009 4C0B 0009 0009 0009 0009 0009 0009` | Call the name and transfer-list routine, then the stock loader |
| `0.BIN` `0x0600E164` | `06 04 54 B0` | `06 00 BF 40` | Its literal, used only there |
| `0.BIN` `0x0600E0CE..0x0600E0D3` | `633C 4308 023E` | `400B 633C 0009` | Call the layout routine |
| `0.BIN` `0x0600E180` | `06 04 5E 30` | `06 00 BF 5E` | Its literal, used only there |
| `0.BIN` `0x0600BF40..0x0600BFE3` | 164 bytes of `FF` | Two routines, literals, `CDMWUS1E.PAK`, and a nine-entry transfer list | Winner `1E` gets Cammy's pack, transfer list, and layout pointer `0x002EB668`. Other winners use the stock tables. |
| `PL1E0.Z`, `PL1E1.Z` offset `0x5314` | Four records pointing at Bison's lines | Four two-line records pointing at `0x002EB87D..0x002EB954` | Cammy's win quotes |
| New `CDMWUS1E.PAK`, LBA 200,774 | none | Bison's pack with chunk 1 = his cell 0 plus Cammy's 76 cells, and a ninth 0x800-byte chunk to `0x002EB800` | Portrait cells, 122-byte layout record, and quotes |

The routine follows the Gen Music cave end `0x0600BF10`. The program
from `0x0600C000` holds live data, including the unlock byte. The
low-RAM gap `0x002EB800..0x002EBFFF` lies between victory chunk 5 and
`CLDEMOW.Z`. It stayed zero during the stock victory screen. The new pack
is appended before the 150-sector end padding. The PVD volume size rises
by 149 sectors to 204,756. The CUE and Track 2 keep their pinned hashes.

The quotes are the four X-Men vs. Street Fighter lines Colin supplied:

1. "Bison and I will laugh / about this tonight..."
2. "Don't mess with me. / I have Shadaloo on my side!"
3. "I am the strongest / bodyguard in the world!"
4. "The plan will be / executed soon..."

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| `0.BIN` | 291,368 | `a93523285e7e5043daa1eae28c2baa33603bc4044f0a61c9e9fc4b015f40f22b` |
| `SELECT.Z` | 152,232 | `685d3accaff26be1535914fa1eab9846c0cac10ee0aa44602fb2526231ecd7bd` |
| `PL1E0.Z` | 83,803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |
| `PL1E1.Z` | 83,803 | `8d0628024cdb529a0939b3f2541199e1c419403271414dfc78ed97b12ab49b1a` |
| `CDMWUS1E.PAK` | 305,152 | `f6b50b19d57fd4eb93cad26c605e8dbf0c72e00c8d59118f764fcdf17a55128c` |
| Track 1 | 472,923,696 | `9ab411064e828a465ee17251b68444c5580a1b6fb4b697e709f71e9cc2b15576` |
| Portrait cells (input) | 9,728 | `8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e` |

## Runtime results

Each final run cold-boots the patched image with no cartridge. Arcade,
Manual, and Normal speed are used throughout.

| Check | Observation |
| --- | --- |
| Locked control | With the unlock clear, two Start presses on the Bison cell select `0A`. |
| Selection | With `FF`, the second Start shows Cammy's portrait and stores `1E`. The map shows Cammy with `NEXT` Dan. |
| Route | Course `0x40` copies `0c 06 04 10 0f 0b 03 0a` to `0x0604F476`, matching disc row `0x0604B32F`. Earlier builds also ran courses `0x28` (Birdie, Rolento) and `0x70` (Rolento, Sodom). |
| Fight-one loads | `PL1E_CHA.BIN`, `PL1E0.Z`, Dan's files, and `PL1E0.SET` load. HUD and name read CAMMY. |
| Throws | Right with heavy punch throws Dan to her right. Left with heavy punch throws him behind her to the left. Each deals 16. |
| Specials | Spiral Arrow (D, DF, F, F+HK, 4 frames each) drills into Dan. Cannon Spike (F, D, DF, DF+HK) hits him in the air for 14 with its violet effect. |
| Win | Two KOs, Cammy's win poses, and bonuses. On the course `0x28` build, her final-round pose showed the stock Bison teleport effect. |
| Victory | `0x0600BF40` and `0x0600BF5E` run with `1E`. The loader reads `CDMWUS1E.PAK`, then `CLDEMOW.Z` and `NEXTUS06.PAK`. The WINNER screen fades in Cammy's portrait with stats and a quote. It has 76 sprites from (79, 17) to (159, 161): 41 in `0x6B0`, 30 in `0x6C0`, and 5 in `0x6D0`, matching her roster banks. No exception vector fires. |
| Quotes | The game chose quote 1. Pointing all four records at one quote at a time in RAM rendered each of the four, centred. |
| Map and opponent two | Substates `(4,6..11)` show Cammy with `NEXT` Sodom. `PL06_CHA.BIN`, `PL061.Z`, and `ST06.Z` load, and a Spiral Arrow hits Sodom for 7. |
| Stock regression | The same image runs the hooks with `0A` and the stock tables. Bison's WINNER screen shows his portrait and "You are a fool to challenge me!". The map shows `NEXT` Ken, and the Ken fight loads. |

## Voice and effects

The final-image traces load the same fight-one checkpoint in the key-on
build. [match_keyons.py](match_keyons.py) finds each started sample's
exact bytes in the disc's SET files. Repeated attempts every 0.8 s each
include an F9 screenshot. The control had no inputs. Dan hit Cammy, and
her `PL1E0.SET+0x258` and `+0x7dc` played.

| Run | Samples not in the control |
| --- | --- |
| Spiral Arrow | `PL1E0.SET+0x6cf8` (5,321 bytes) four times, each immediately after a heavy-kick press that drew a Spiral Arrow |
| Cannon Spike | `PL1E0.SET+0x53d0` (6,438 bytes) three times |
| Throw, either direction | `PL1E0.SET+0xb7e8` (1,890 bytes) with the landed throw |

The same Spiral Arrow and Cannon Spike samples appeared in the earlier
image's traces. Common swing, hit, and throw effects come from
`PLCOM.SET`.

## Map wipe colour

A review of the final run found a pink wipe from Cammy's WINNER screen
into the map, where the stock Bison control showed green. The wipe is not
indexed by fighter. In `CLDEMOW.Z`, `0x002ECC48` calls the stock random
routine `0x0601B6E0`, which advances the word at `0x0604F3A2` and returns
a byte. The code keeps `r0 & 3` and loads palette
`0x002F6FF8 + 0x20 * index` (blue, pink, green, orange) into colour bank
`0x770` through `0x0601B500`. The wipe's 308 sprites use bank `0x770`.
The same code runs on the wipe into the map and on the wipe out of it.

[wipe_trace.py](wipe_trace.py) logged the random value on the final image.

| Run | Random value | Index | Pointer | Wipe |
| --- | --- | ---: | --- | --- |
| Cammy, `v3-none/cammy-previctory.mc0` as stored (`0x2810`) | `0x2F` | 3 | `0x002F7058` | Orange |
| Same state, random word set to `1234` | `0xA9` | 1 | `0x002F7018` | Pink |
| Stock Bison, `v3-stock/fight1-active.mc0`, wipe into map | `0x25` | 1 | — | Pink |
| Same run, wipe out of the map | `0x74` | 0 | — | Blue |

Two replays of the stored state gave identical work RAM and screenshots.
Changing only the random word changed Cammy's wipe from orange to pink.
Stock Bison also shows the pink wipe on the same image. The colour
difference is stock behaviour and does not depend on Cammy's ID.

## Resource limit

The next-match loader at `0x0600DAE6` compares archive sizes from
`0x06044880` by fighter ID. The larger archive goes to `0x00200000`
(592,656-byte slot), the other to `0x00290B10` (455,920 bytes). Both
size and filename tables already list `1E` as `PL1E_CHA.BIN`, 404,000
bytes. The smaller archive in any Cammy pair is at most 404,000 bytes.
Zangief's 592,643 bytes is the largest. Every route pair fits with no
cartridge. `PL1E0.Z` uses 83,803 of the 118,784-byte P1 overlay region.
The victory pack fits the stock VDP1 and low-RAM areas. No cart
requirement is proposed.

## Uncertainty and scope

- Physical Saturn and 1 MiB and 4 MiB carts were not tested.
- The victory portrait uses the default colours. The stock code selects
  colour variants with `+0xCC`. Only variants 0 and 1 were inspected at
  `0x06043DA0`. Other button colours were not tested.
- A Cammy loss, continue, game over, P2 challenger, and full clear are
  outside this task. The loser screen (`CDMLUSxx.PAK`) and the
  `0x0604F425`/`0x0604630D` paths still index tables that end at `1D`.
  These checks belong to CAM-003.
- The quote is chosen by stock code. One natural run showed quote 1, and
  an earlier image showed quote 2. All four were rendered by RAM record
  edits.
- The unlock flag came from a debugger write, not a saved backup.

## Reproduction

From the repository root in Bash, capture the portrait cells from the
stock image. Start [launch.sh](launch.sh) with the stock CUE. Load the
EXP-0023 `real-training-roster.mc0` and write `FF` to `workramh CC3A`.
Press Right, Right, Down, Down, Down, Start, and Start, then wait 60 frames.
Read `vdp1vram 0 524288` and pass it to
`capture_portrait.py DUMP OUT.bin`. The output must hash to the portrait
input above. It prints the layout in
[cammy_portrait_layout.json](cammy_portrait_layout.json).

```sh
exp=research/experiments/EXP-0025
out="$PWD/build/EXP-0025/image"
./invenv.sh python -B -m research.experiments.EXP-0025.build_arcade \
  local/disc_images/saturn_gold_us "$out" local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin
./invenv.sh python -B "$exp/audit_image.py" \
  "$out/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  local/evidence/EXP-0003/track1-files.json
cue="$out/Street Fighter Collection (USA) (Disc 2).cue"
run="$PWD/local/evidence/EXP-0025/v3-none"
bash "$exp/launch.sh" "$run" "$cue"
./invenv.sh python -B "$exp/drive.py" "$run" 'bpmode log' \
  'bp pc 06036EB4-06036EB4 06036EBC-06036EBC 06036EC4-06036EC4 06036ECC-06036ECC 060169FE-060169FE 06016BF0-06016BF0 060234A4-060234A4 0600BF40-0600BF40 0600BF5E-0600BF5E 0600DF98-0600DF98' pause
./invenv.sh python -B "$exp/arcade_run.py" "$run" select cammy --unlock
./invenv.sh python -B "$exp/fight.py" "$run" throwR 'load fight1-active' \
  'idle 157' 'hold right+z 3' 'idle 75' snap
./invenv.sh python -B "$exp/arcade_run.py" "$run" win cammy-win
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
```

The course depends on selection timing. The throw needs a timing search
for other courses. Replace `right+z` with `left+z` for the other
direction. For Spiral Arrow use `idle 1` and
`seq down/down+right/right/right+c 4`. For Cannon Spike use `idle 109`
and `seq right/down/down+right/down+right+c 3`. Run the stock regression
in a new directory and omit `--unlock`.

For the map wipe, start a new run directory with `launch.sh` and the final
CUE. Pass `local/evidence/EXP-0025/v3-none/cammy-previctory.mc0` to
`wipe_trace.py` with label `stored`, then again with label `seed1234` and
`1234`. For the Bison control, copy `v3-stock/fight1-active.mc0` into the
run as `bison-fight1.mc0`, load it with `fight.py RUN bison
'load bison-fight1'`, send `drive.py RUN 'bpmode log'
'bp pc 002ECC4E-002ECC4E'`, and run `arcade_run.py RUN win bison`. Read
each `PC=002ECC4E` hit's `R0` in `agent/events.log`. The VDP1 and CRAM
dumps come from the stored state after 650 frames: `read vdp1vram 0
524288`, then a savestate passed to `state_cram.py`.

For the voice traces, the final image's save slot is
`Street Fighter Collection (USA) (Disc 2).0b13ad613b5db5e5caab1eddfdcc3982.mc0`.
Copy `fight1-active.mc0` there and run EXP-0008 `capture.sh` with
`GOLD_SCSP_KEYON=1`, `GOLD_MEDNAFEN` set to the trace build, and
`GOLD_CAPTURE_CUE` and `GOLD_CAPTURE_SLOT` for the image. F7 (scancode 64)
loads at 1500 ms. Repeat each motion every 800 ms, with keys 22 (down),
7 (right), 4 (left), 91 (HK), 94 (HP), and 66 (F9). Pass the control and
action `mednafen.log` files to `match_keyons.py`.

## Retained evidence

Raw evidence is under ignored `local/evidence/EXP-0025/`. The `control/`,
`arcade-none/`, and `final-none/` folders hold the gate test and
earlier builds. Those builds include the crash trace
(`arcade-none/post-sheet1.png`, `events-first-pass.log`). `victory/` holds
the format research, and `v2-none/` the offset trial. `v3-*`,
`portrait-stock/`, and `audio-final/` are the final evidence. `wipe/`
holds the map wipe trace.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `portrait-stock/roster-vdp1.bin` | 524288 | `968d3c0e96478ee83cbfdff1cdf24ca9cedaca797548cc9b21e08a4a92cdf892` |
| `portrait-stock/roster-cammy.png` | 28567 | `6bbce5d7122d115507d23abfbfb930632a02ef571e438264923c620529e34f4f` |
| `portrait-stock/cammy-portrait.bin` | 9728 | `8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e` |
| `victory/w-vdp1.bin` | 524288 | `5c1416f3d52c5d49c9164b5085b77dcae1c1b40c7c39e376bee127e3b0470bb9` |
| `victory/bison-winner-shown.mc0` | 2249723 | `22b335ddff5325204767f68dfb8798edf608665f4a64ccdcc35029e1307be03a` |
| `victory/roster-bison-vdp1.bin` | 524288 | `e4e523bc718bfee80150667e9d5230560b2707f905963e61d8a9f28e6686457b` |
| `v2-none/victory-sheet.png` | 390277 | `77330b4b6d57d998f9819d6d15d9d4ee6c13714cd574af1d97a93517f73ab7f3` |
| `v2-none/trial-offset.png` | 19207 | `83af9f326509eaa8d99c7e74b041d7f1f3c528389e13d07133f71d6e6aea937c` |
| `v3-none/roster.mc0` | 2058625 | `02d194694091d1aab0fff3752bdc661294aed7c10f62dcb4bb77c7031b18efdd` |
| `v3-none/selected.png` | 38574 | `747e43d5a4ef568c15fbf07feefdf73c4ebefdfea56273b35e3a897046522170` |
| `v3-none/fight1-active.mc0` | 2217857 | `13565db9f9c60db6a3bd0498c1a8d7590b15f51ce79d995d514cb69067252898` |
| `v3-none/throws.png` | 549975 | `4170194e8f4729dc3e101c5c6092af4295fa6f0c360d8b346fa5dee35acbade3` |
| `v3-none/throw-landing.png` | 269161 | `4c52f37e152414e93654c7dfad93866f1e16b45a311805542e1385928057525b` |
| `v3-none/specials.png` | 353895 | `c2e757fb2a1966f18965d82ba186120296ffc9be06bc46a6a1671dc5e2aa0732` |
| `v3-none/victory-sheet.png` | 402821 | `fb004cc48c447d53f1efd40819b2e9cd228fd0f830aec7d23c00992e13895d7c` |
| `v3-none/quotes.png` | 178435 | `f1c250e1bcf8ddafd518c951b9435c044eec3aacd35fb678be3601b2105e5012` |
| `v3-none/cammy-previctory.mc0` | 2311324 | `61dfe3021c0e1b83397211c528134910e8d6d20b4df0cab511bc035e46d54753` |
| `v3-none/cammy-win-next.mc0` | 2492523 | `391961f51f0d793256b44b54a2e2ee3df13621a4b89e3662997731f224110897` |
| `v3-none/fight2.png` | 497033 | `c6414a87b777612a56492dc3208bf5d9852e8623af9a581369dc7b2ce747bf67` |
| `v3-none/agent/events.log` | 41479 | `0642e69622f02507b8004a6a5e233e2e2caf28e4155dafb2972a2f38d635207f` |
| `v3-none/win.log` | 1855 | `5bbba5113b4f8525f41908b6ef0f79447b440966e0a8f8f7a69a950f7dbf5569` |
| `v3-stock/selected.png` | 36498 | `cc9ecc1bd72523350dc890458e3dce2cf938e89271ba84440198ec7a4d5a9bd7` |
| `v3-stock/stock-sheet.png` | 439134 | `0f78046e75cced2bf6e0a33985cf69098b3da8b4bce44e47fb016a04bc27e2e3` |
| `v3-stock/agent/events.log` | 24481 | `368951bbfb8073e0af47c1697a6aec86ace2d2f6eb0dc361a7a588a6fa1f5655` |
| `v3-stock/win.log` | 1746 | `6d81aba74c5d91a8267c5583dd20dcb8c739272fbd829e6e241a4267344b751f` |
| `audio-final/keyon-report.txt` | 3873 | `ee30d99bb7c1e47a67af8b4c400671bff92524e6b71f121b2a712e3242bb6a32` |
| `audio-final/snaps.png` | 369923 | `3a74d328a35e66525dace88dff61c51e67ee4b7a7fae5d5ebc664c573f093100` |
| `audio-final/spiral.kAXfqG/mednafen.log` | 12981 | `357208d9757bb03781c0231b6b3cf43df2717b73564b22c6c9911d960b2f0768` |
| `audio-final/spike.U97moO/mednafen.log` | 11695 | `25526cac1f497253f1a5f52f97f2bdbef2fffaaf8ce1a957c845e307c5bd389b` |
| `audio-final/throw-right.5nEmhq/mednafen.log` | 6843 | `ba6b5f521bba0e92a501baa6d9b84ab928cb3a5b9ada03fcc3a381dfe09cb99c` |
| `audio-final/throw-left.mPqty8/mednafen.log` | 6835 | `56c5d507cab2c30bfb3e544cc88b85a8a2a0469d23c44a0c3891d1e12c16ad52` |
| `audio-final/control.VOtsMS/mednafen.log` | 8233 | `a3538c9114abb89106d14167c1cbc34fe97c08fa1dd768c63ebf1d18b952140e` |
| `audio/spiral-motion.bsDrhl/mednafen.log` | 14288 | `aa1b2548abccc195a5e647f48d4d32ba27ccd6c1f99f8e0d882f364000f76e1f` |
| `audio/spiral-motion.bsDrhl/sheet.png` | 411785 | `85018f7e6b88f1bebfea60ad2a4b13ff529f00f28b40395ef3a22af7a9353729` |
| `wipe/stored.txt` | 71 | `cfbc96fcf4f1f08c086dcedcafffffe402d5ce530741f808a13436700b399a7c` |
| `wipe/seed1234.txt` | 85 | `06af1d5aa70d93a3394ac98bcfcc4a36d768182a13cc8b5c920503d8835bce17` |
| `wipe/cammy-seeds.png` | 39480 | `f47d4f9b618848dc85637fea9bb02ec210d01d62cb7b352a7c594ac80fe1ad66` |
| `wipe/stored-0650-vdp1.bin` | 524288 | `c981e5a52e391e402e6a9674d6674ea086313519dcc63b91591e13b47457d120` |
| `wipe/stored-0650-cram.bin` | 4096 | `5cf7bfd9ababd76ff32bd0a6ebbef64158fc5bc084b5baff9dd201697ec38c94` |
| `wipe/bison-win.log` | 1835 | `7368c5be580d765ef595bd27cde56e32365e4bcea5c0c434696da0b61e0cde66` |
| `wipe/bison-sheet.png` | 589691 | `a198bc2007d84a1bc3bd2c38693d3028160c78d8c3906b2c0dfc1dae0497c1ec` |
| `wipe/agent/events.log` | 1260 | `9f3e5cccc931058d35bce22f084d3a4f6385be17a939a18ae47e7052f4e08004` |
