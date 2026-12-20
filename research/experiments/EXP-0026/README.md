# EXP-0026 — Cammy's continue, game over, and Arcade clear

- Task `CAM-003`
- Status `DONE`
- Confidence `CONFIRMED` in Mednafen with no cartridge and with the 4 MiB
  RAM cartridge, for the runs below. Physical Saturn results are pending.

## Question and controls

Can unlocked Cammy (`1E`) lose, continue, reach a game over, and clear
Arcade through Charlie and Bison, then return safely to the title? Start
from the [EXP-0025 builder](../EXP-0025/README.md#binary-changes). Its
image is the control for the failure cases. Stock M. Bison's route through
his own ending on the candidate image is the regression.

Each run uses stock Arcade selection after a cold boot of the image under
test, with the unlock byte `0x0600CC3A` set to the stock earned value
`FF` at the roster, as in EXP-0025. Wins and losses use the EXP-0024
time-over method: in each live round the losing side's actual and
displayed life words are set to 1 and the timer byte `0x0604F3CD` to 1.
The game resolves each round, the continue, the progression, the ending
dispatch, and the return to title with its own logic.

## Inputs and tools

- `T-1222H V1.000`, original CUE and both tracks, as in EXP-0025.
- The [EXP-0025 builder](../EXP-0025/build_arcade.py) reproduced its
  recorded Track 1 `9ab41106…5576` from the archived inputs.
- Mednafen 1.32.1 agent build, SHA-256
  `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`,
  started by the EXP-0025 [launch.sh](../EXP-0025/launch.sh) with the
  isolated `gold-us` profile, SDL dummy video and audio,
  `-sound.volume 0`, and `-ss.cart none` or `extram4`. Night Warriors
  Deluxe agent client and SH-2 disassembler at
  `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT), unchanged.
- [observe.py](observe.py) follows the main-state words at `0x0604F364`
  in 15-frame steps. It logs loader, hook, and SH-2 exception-vector
  breakpoints, optional data watchpoints, screenshots, and checkpoints. It
  applies the time-over method with `win` or `lose` and can press a button
  at a given state. The EXP-0025 [arcade_run.py](../EXP-0025/arcade_run.py)
  and [fight.py](../EXP-0025/fight.py) perform cold-boot selection and
  frame-stepped menu input.
- [credits_dump.py](credits_dump.py) loads a checkpoint, applies optional
  work-RAM writes, waits for the credits substate, and saves a screenshot,
  VDP2 VRAM, and work RAM after a fixed number of frames.
- [build_clear.py](build_clear.py) runs the EXP-0025 builder with the
  `0.BIN` changes below.

## Loss, continue, and game over

The victory loader `0x0600DF98` takes the loser-screen branch when the
winner is the CPU (`+0xA1` set on the winner's state), or when
`0x0604630D` or the Arcade challenger flag `0x0604F425` is set. That
branch indexes the `CDMLUSxx.PAK` names (`0x06045F20`), transfer lists
(`0x06045438`), and layouts (`0x06045EA8`) by the **winner's** ID at
`+0xA2`. A CPU win over Cammy therefore reads the CPU fighter's entry.
On the continue screen her standing sprite comes from her resident fighter
data, and no fighter-indexed load occurs. In these runs neither flag was
set. A Cammy win on that branch would read entry `1E`. That requires a
second human in Arcade and remains open. The final image repeated both
runs below against Akuma.

| Run | Image | Observation |
| --- | --- | --- |
| Loss to Dan | EXP-0025 | `CDMLUS0C.PAK`, Dan's WINNER screen and quote, `CONT.PAK` and `PLCON.SET`, a 9-to-0 countdown with Cammy standing, GAME OVER, `OPENING.BIN`, then title and attract. No exception vector. |
| Loss to Sakura, no input | EXP-0026 candidate 2 | `CDMLUS0D.PAK`, the continue countdown, GAME OVER, `OPENING.BIN`, and title state `(2,1,0,0)`. No exception vector. |
| Loss to Sakura, Start at `(1,3,1,6)` | EXP-0026 candidate 2 | States `(1,3,1,7)`, `(1,0)`, then `(1,1)` and `SELECT.PAK`. The roster opens on the Bison cell showing Bison (`0A`). Two Start presses show Cammy and store `1E`. Manual and Speed prompts follow, then the map. |

## Post-clear dispatch

The clear handler `0x06020F04` stores the winner's ID at `0x0604F3F4`,
sets main word 1 (`0x0604F366`) to 5, and chooses a credits variant in
`+0x8E`. Ending mode runs the substate table `0x0604EB88`, indexed by
main word 2 (`0x0604F368`).

| Substate | Routine | Fighter-indexed use |
| ---: | --- | --- |
| 0 | `0x0602F720` → `0x0602F750` setup, then `0x0602F93C` | `0x0602F93C` loads `ENDING.Z`, calls `0x0600E430` with the ID, and reads the ending sound from `0x0604EC6C[ID]`. |
| 1 | `0x0602F9B4` | Jumps through the script table `0x0604EBF4[ID]`. |
| 2 | `0x0602F9C2` | Fade out. Replaces the ID with `2` when `+0x8C` is set. |
| 3 | `0x0602FA68` | Compares the ID with `02` and `14` to choose a credits variant. No table index. |
| 4 | `0x0602FB3A` → `0x0606C6E4` | Credits in the `ENDING.Z` overlay. |
| 5 | `0x0602FB98` | Return toward ranking and title. |

The resource, sound, and script tables have 30 entries. Entry `1E` of the
script table is `0x0604EC6C`, which holds `0x00200022`, the first words of
the sound table. A Cammy clear would jump there.

`0x0600E430` loads `SURVIVAL.PAK` in Survival, `GOUKI_E.PAK` when `+0x8C`
is set, and otherwise the name and transfer list at `0x060461B4[ID]` and
`0x06045CB0[ID]`. Every fighter's list also carries the shared credits
chunks, `0x1820` bytes to `0x25E77000` and `0xCC00` bytes to `0xA5E40000`.

The credits need two states that the per-fighter script leaves behind.

- **Layers.** Bison's script setup at `0x06069CEE` writes `000F` to the
  display shadow word `0x060539E0` (base `0x060539C0` plus `0x20`). In
  matched credits dumps 1,500 frames after `(1,5,4,1)`, stock Bison had
  `000F` at `0x060539E0` and `0x06053B00`, and the Cammy path without the
  script had `0008` at both. No other word in `0x060539C0..0x06053B3F`
  differed except two scroll words.
- **Fade state.** `0x06053702` is 0 when idle, 1 while fading in, and 2
  while fading out. The fade-in `0x0601ACF2` and fade-out `0x0601AD26`
  return at once unless it is 0. The init routine ends by starting a
  fade-in. A script runs long enough for it to finish and ends faded out.
  If the finish follows on the next frame, its fade-out is ignored and the
  fade-in task is dropped with the state left at 1. The credits fade-in is
  then ignored, and `0x0606CD1A` waits for 0 before loading `CONGRA.PAK`.

After the credits the stock path loads `CONGRA.PAK` and shows
CONGRATULATIONS. Main state `(1,4)` shows the first-place initials prompt
over GAME OVER with the fighter's resident sprite. The SCORE RANKING then
draws the first-place fighter's sprite and per-row face icons during
`(1,7)`, before the title.

## Boss demos

`+0x84` (`0x0604F408`) requests a pre-fight boss demo. With it set,
`0x0601EA44` calls `0x0600E2B4`. That routine indexes the 30-entry
`BDMUSxx.PAK` names (`0x06046064`) and transfer lists (`0x060458D8`) by the
human fighter's ID. For `1E` the name pointer is `0x00014000` and the
transfer list `0x00011100`. Three stock paths set the flag before that
call. Versus, Training, and the Arcade challenger flag skip all three.

| Setter | Called from | Effect |
| --- | --- | --- |
| `0x060243A6` | `0x0601EA0E` | Can make Shin Akuma (`14`) the next opponent, an extra match before the final. |
| `0x0602431C` | `0x0601EA14` | Can make the human fighter's rival from `0x0604B5B0[ID]` the next opponent. |
| `0x0601EBE2` in `0x0601EB04` | `0x0601EA1E` | Every ordinary final match, when the match index word equals the final index and `+0x42`, `+0x83`, and `+0xA9` are clear. It then stores `0x060234DE(ID)` in `+0x8B`. |

Stock Bison met Shin Akuma after his seventh opponent and then Ryu. Both
fights called `0x0600E2B4`, which loaded `BDMUS0A.PAK`. A Cammy final requests `BDMUS[1E]` on every path.

## Failures and candidate history

| Image | Run | Result |
| --- | --- | --- |
| EXP-0025, Track 1 `9ab41106…5576` | No continue, course `0x40` | Dan, Sodom, Chun-Li, Zangief, Dhalsim, Sagat, and Charlie fell. Before the next fight `0x060243A6` made Shin Akuma (`14`) the opponent and set `+0x84`. `STAGE0A.PAK`, the `0x00014000` "name", and `PL020.SET` loaded. Shin Akuma walked in, and exception vector `0x06036EC4` fired at `PR=0x060112CC`. The console reset. |
| Same, replay from the Charlie checkpoint | Write watchpoints on `0x0604FA26` and `0x0604F408` | At frame 22,496, `0x06024488` wrote P2's ID and `0x06024490` wrote `+0x84`, called from `0x0601EA0E`. The bad load and the same exception followed at frame 23,093. |
| Candidate 1: ending routine only | Loss to Rolento, then continue | Continue and reselection matched the table above. Superseded before a clear. |
| Candidate 2: plus challenger guard, Track 1 `0cdf42f2…e73c` | No continue, course `0x60` | The guard skipped both checks (`0x0600BF30`). After Charlie the opponent stayed Bison (`0A`). `0x0601EBE2` still set `+0x84`. `0x0600E2B4` loaded the `0x00014000` "name", and `0x06036EC4` fired in the Bison intro at frame 25,891. The same image passed a game over and a continue. Its continued and 4 MiB clears were stopped before the final, which would hit the same boss demo. |
| Candidate 2 | Stock Bison, no continue | Course row `01 0F 08 0E 04 0B 09 00`. Shin Akuma was inserted before Ryu. Both fights loaded `BDMUS0A.PAK`. Ryu fell, and the ending routine passed `0A` to `0x0600E430`. `ENDING0A.PAK`, `PLEND.SET`, credits, `CONGRA.PAK`, `(1,4)`, `OPENING.BIN`, and the title followed. No exception. |
| Candidate 3: plus boss-demo routine, Track 1 `badec2f2…4b16` | No continue, course `0x78` | After Charlie the boss-demo routine took its skip path (`0x0600B9A8`). The Bison fight loaded only `STDEMO.PAK`, `STAGE0A.PAK`, and `PL0A0.SET`. Cammy won, `0x06020F04` ran, and the ending routine skipped `0x0600E430`. Substates 2 to 4 ran, but every credits screenshot was black. The game then stayed in `(1,5,5,1)` until the 45,000-frame budget ran out. |
| Candidate 4: ending routine loads stand-in `ENDING0A.PAK`, Track 1 `56a4afec…48e5` | No continue, course `0x08` | `ENDING0A.PAK` and `PLEND.SET` loaded. The credits ran for 7,560 frames, against 7,545 for stock Bison, but stayed black. The game stopped at `(1,5,5,1)` with `0x06053702 = 0001`. The continued and 4 MiB clears reached `(1,5,5)` the same way. |
| Candidate 4 | Stock Bison, no continue | Shin Akuma, then Ryu, his own ending, credits, CONGRATULATIONS, ranking, and the title. |
| Candidate 4, `v4-none/clear-s132.mc0` | Control | Stopped at `(1,5,5,1)` from frame 8,568, with no `CONGRA.PAK`. |
| Same checkpoint | RAM: `0x0602FA44 = 0601AD08`, an existing `rts` | No init fade-in. The finish's fade-out ran (`0x0601AD32` wrote 2), the credits fade-in completed (`0x0601AE1E` wrote 0), and `CONGRA.PAK`, `(1,4)`, `OPENING.BIN`, and the title followed. The credits stayed black. |
| Same checkpoint | RAM: candidate 5's credits routine at `0x0600B9C4` and `0x0602FA44 = 0600B9C4` | `0x0600B9E4` wrote `000F`. The credits rendered over the ALPHA 2 background. CONGRATULATIONS, `1st A__` over GAME OVER, SCORE RANKING with `CAP` first and Cammy's sprite, and the title at frame 24,632. No exception vector. |
| Candidate 5: plus credits routine | The acceptance runs below | Final image. |

The time-over method wins every round, which met the stock Shin Akuma
condition in both no-continue control runs. A strong player could also
meet it. (Superseded by EXP-0066, D-081: by static reading human `+0xE6` ≥ 3
is also needed, and one win-on-time leg there left it at 2.) Without the guard a Cammy clear can fail before Bison. Without
the boss-demo routine it always fails at Bison. Without the ending and
credits routines it fails after Bison.

## Binary changes

[build_clear.py](build_clear.py) applies these changes after the EXP-0025
changes. Each original byte is checked. Every new routine replaces `FF`
bytes that are free in the stock and EXP-0025 programs. `0.BIN` differs
from EXP-0025 in 199 bytes, and Track 1 in sectors 37, 75, and 109.

| `0.BIN` CPU address | Original | Replacement | Purpose |
| --- | --- | --- | --- |
| `0x0600B990..0x0600B9C3` | 52 bytes of `FF` | [Boss-demo routine](#routine-bytes) | With either fighter ID ≥ `1E`, clear `+0x84` and jump to the `0x0601EB04` epilogue `0x0601EC12`, as if the stock final-demo conditions had failed. Otherwise jump to `0x060234DE` with `r4` unchanged. |
| `0x0601EC3C` | `06 02 34 DE` | `06 00 B9 90` | Boss-demo routine address. Only `0x0601EBE4` and `0x0601EC04`, both after `+0x84` is set in `0x0601EB04`, used this literal. |
| `0x0600BF10..0x0600BF3B` | 44 bytes of `FF` | [Challenger guard](#routine-bytes) | With either fighter ID ≥ `1E`, return without either check. Otherwise call `0x060243A6`, then tail-call `0x0602431C` with `r4` restored. |
| `0x0601EA0E..0x0601EA17` | `430B 64E3 D22A 420B 64E3` | `D22B 420B 64E3 0009 0009` | Load the Shin Akuma check into `r3` (unchanged at `0x0601EA0C`), then call the guard. |
| `0x0601EABC` | `06 02 43 1C` | `06 00 BF 10` | Guard address. Only `0x0601EA12` used this literal. |
| `0x0600BFE4..0x0600BFFF` | 28 bytes of `FF` | [Ending routine](#routine-bytes) | IDs below `1E` reach `0x0600E430` through `braf` unchanged. A higher ID stores the stand-in `0A` at `0x0604F3F4`, sets substate 2, and passes `0A` to the same loader. The init routine then finishes as stock with `0A`, and the next frame runs the finish instead of a script. |
| `0x0602FA1C` | `06 00 E4 30` | `06 00 BF E4` | Ending routine address. Only `0x0602F958` used this literal. |
| `0x0600B9C4..0x0600B9FB` | 56 bytes of `FF` | [Credits routine](#routine-bytes) | With either fighter ID ≥ `1E`, write `000F` to `0x060539E0` and `0x06053B00` and return without a fade-in. Otherwise jump to `0x0601ACF2`. |
| `0x0602FA44` | `06 01 AC F2` | `06 00 B9 C4` | Credits routine address. Only the init routine's last `jmp` at `0x0602F9B0` used this literal. |

The boss-demo and credits routines use `0x0600B990..0x0600B9FB`, below
the EXP-0014 Rose hook at `0x0600BA00`. The guard sits between the EXP-0021 Gen Music
cave limit `0x0600BF10` and the EXP-0025 victory cave at `0x0600BF40`. The
ending routine fills the rest of the EXP-0025 cave to `0x0600C000`. INT-001
must keep all four.

### Routine bytes

Replacement bytes for the four routines, as big-endian 16-bit words from
the final `0.BIN` (`f3158399…08f5`). Each matches its constant in
[build_clear.py](build_clear.py). The gaps `0x0600B98C..0x0600B98F`,
`0x0600B9FC..0x0600B9FF`, and `0x0600BF3C..0x0600BF3F` stay `FF`.

```text
0x0600B990  Boss-demo routine (52 bytes)
  9010 01EC E21E 3122 8906 900C 01EC 3122 8902 D006 402B 0009 9006
  E100 0E14 D004 402B 0009 02A2 06A2 0084 FFFF 0602 34DE 0601 EC12

0x0600B9C4  Credits routine (56 bytes)
  D108 E21E 6010 3022 8906 D107 6010 3022 8902 D006 402B 0009 D105 E00F
  2101 D105 000B 2101 0604 F626 0604 FA26 0601 ACF2 0605 39E0 0605 3B00

0x0600BF10  Challenger guard (44 bytes)
  9010 01EC E21E 3122 890A 900C 01EC 3122 8906 4F22 430B
  0009 4F26 D303 432B 64E3 000B 0009 02A2 06A2 0602 431C

0x0600BFE4  Ending routine (28 bytes)
  E01E 3402 8B06 E40A E070 0E44 61E3 71E4 E202 2121 9001 0023 0009 2432
```
[test_exp0026_clear.py](../../../tests/unit/test_exp0026_clear.py) runs
each routine in a small SH-2 interpreter for stock IDs and for `1E`, `1F`,
and `7F` on either side.

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| `0.BIN` | 291,368 | `f3158399899d51f04b8d7b220c2b30fc852f2df9a96725b40f8e438db82408f5` |
| Track 1 | 472,923,696 | `249d9fe01424de5861a4bf99423ab1320d89ba23414f9d9be3b1b7c69fca9335` |
| Track 2 | unchanged | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| CUE | unchanged | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |

`SELECT.Z`, `PL1E0.Z`, `PL1E1.Z`, and `CDMWUS1E.PAK` match EXP-0025.
[audit_image.py](../EXP-0025/audit_image.py) finds 439 stock payloads
unchanged, the four patched files, `CDMWUS1E.PAK` at LBA 200,774, and
204,756 volume sectors. Two independent builds produce identical tracks.

## Acceptance runs

Every run cold-boots the final image (Track 1 `249d9fe0…9335`) through the
normal Arcade menus. Arcade, Manual, and Normal speed are used throughout.
No SH-2 exception vector fired in any run.

| Run | Cart | Observation |
| --- | --- | --- |
| Game over | None | Course `0x08`. Akuma won both rounds: `CDMLUS02.PAK`, the continue countdown, GAME OVER, `OPENING.BIN`, and title `(2,1,0,0)`. |
| Continue | None | Same checkpoint. Start at `(1,3,1,6)` opened the roster on Bison (`0A`). Two Start presses showed Cammy and stored `1E`. Manual and Speed prompts followed, then the map and an Akuma rematch. |
| Continued clear | None | The continued game beat Akuma, Rolento, Guy, Zangief, Chun-Li, Dhalsim, Charlie (`03`), and Bison (`0A`). The guard skipped the challenger checks before each fight. The boss-demo routine took its skip path before Bison. After `0x06020F04`, the ending routine passed `0A` to `0x0600E430`: `ENDING0A.PAK` and `PLEND.SET`. The credits rendered for 7,545 frames. Without CONGRATULATIONS the game went from `(1,5,5,0)` to `(1,4)`: GAME OVER, `OPENING.BIN`, and the title at frame 39,492. |
| No-continue clear | None | The same route without a loss. Every round was won, the Shin Akuma condition of the control runs (not the only one; superseded by EXP-0066, D-081). The opponent after Charlie stayed Bison. The ending path matched the continued clear, then `CONGRA.PAK`, CONGRATULATIONS, `1st A__` over GAME OVER, `CONT.PAK`, `OPENING.BIN`, and the title at frame 37,724. In the following 6,000-frame attract loop, SCORE RANKING showed `CAP 752800` first with Cammy's standing sprite and the stock face icons, followed by the title and demos. |
| No-continue clear | 4 MiB | Course `0x40`: Dan, Sodom, Chun-Li, Zangief, Dhalsim, Sagat, Charlie, and Bison. Mednafen reported `Cart: 4MiB Extended RAM`. The hook and loader sequence matched the no-cart clear, and the title came at frame 38,048. |
| Stock regression | None | M. Bison, course `0x60`, row `0D 02 11 04 10 05 09 00`. Gen changed from `11` to `13` between rounds. The guard ran both challenger checks, and Shin Akuma (`14`) joined before Ryu. Both fights loaded `BDMUS0A.PAK`. The ending routine passed `0A` to the stock loader. Bison's ending, credits, `CONGRA.PAK`, `CONT.PAK`, ranking, `OPENING.BIN`, and the title at frame 45,059 matched the candidate 2 control. |

The intended cart configurations are none and 4 MiB. Cammy's archive pairs
fit without a cart (EXP-0025), and none of the new routines touches cart
memory. 1 MiB was not tested.

## Uncertainty and scope

- Physical Saturn behavior is untested. Colin owns physical sign-off.
- Cammy has no ending story. A clear goes from her final KO to the stock
  credits. The ending init briefly starts Bison's ending sound cue
  (`0x0604EC6C[0A]`) before the finish fades out. Her credits variant and
  music are Bison's, which match her own `0x0607C0FC` entry (`3A`).
- Cammy never meets the secret challengers (Shin Akuma or a rival) and has
  no pre-final boss demo (superseded in the builder's default image, not the v0.1.0 release, by
  EXP-0042/0043 and EXP-0066, D-081; P1, no cart and 4 MiB). A stock fighter's runs are unchanged.
- The continued clear skipped CONGRATULATIONS. Stock may skip it after a
  continue. This was not compared with a continued stock clear.
- The loser screen indexes by the winner. A Cammy win on that branch,
  which needs a second human or the `0x0604630D` flag, would still read
  `CDMLUS` entry `1E`. P2-side and two-player Arcade were not tested.
- The ranking drew `1E` without a fault in Mednafen. Backup persistence of
  a Cammy ranking row across power cycles was not tested.
- Wins and losses use the time-over method with debugger writes to life
  and timer. Other input timings may choose other courses or conditions.

## Reproduction

From the repository root in Bash. The EXP-0025 inputs are the catalog and
portrait cells named in its reproduction section.

```sh
exp=research/experiments/EXP-0026
out="$PWD/build/EXP-0026/image"
./invenv.sh python -B -m research.experiments.EXP-0026.build_clear \
  local/disc_images/saturn_gold_us "$out" local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin
./invenv.sh python -B research/experiments/EXP-0025/audit_image.py \
  "$out/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  local/evidence/EXP-0003/track1-files.json
cue="$out/Street Fighter Collection (USA) (Disc 2).cue"
run="$PWD/local/evidence/EXP-0026/final-none"
bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select cammy --unlock
./invenv.sh python -B "$exp/observe.py" "$run" clear 45000 'load fight1-active' win 'until 2.1.0.0'
./invenv.sh python -B "$exp/observe.py" "$run" attract 6000
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
```

For the 4 MiB run, set `GOLD_CART=extram4` for `launch.sh`. For stock
Bison, use `select bison` without `--unlock`. For the game over and
continue, copy `final-none/fight1-active.mc0` to a new run directory and
run:

```sh
./invenv.sh python -B "$exp/observe.py" "$run" over 6000 'load fight1-active' lose 'until 2.1.0.0'
./invenv.sh python -B "$exp/observe.py" "$run" cont 3000 'load fight1-active' lose \
  'at 1.3.1.6=start' 'until 1.1.2.0'
./invenv.sh python -B research/experiments/EXP-0025/fight.py "$run" roster 'idle 30' snap \
  'hold start 6' 'idle 36' 'hold start 6' 'idle 40' snap 'hold x 6' 'idle 70' snap \
  'hold x 6' 'idle 70' snap 'hold x 6' 'idle 40' snap
./invenv.sh python -B "$exp/observe.py" "$run" clear 45000 win 'until 2.1.0.0'
```

For the control failure, run the EXP-0025 builder and repeat the clear
from `local/evidence/EXP-0025/v3-none/fight1-active.mc0` on its image. For
the watchpoint replay, load `route-base/route-vs03.mc0` with
`'watch 0604FA26' 'watch 0604F408'`. For the credits trials, load
`v4-none/clear-s132.mc0` on the candidate 4 image with `observe.py` steps
`'poke 2FA44 0601AD08'`, or with the credits routine bytes poked at
`B9C4` and `'poke 2FA44 0600B9C4'`. Take the matched dumps with
`credits_dump.py RUN STATE LABEL 1500 [2FA44=...]`. Candidate 4 is
`build_clear.py` at this commit with the credits routine and its literal
removed.

## Retained evidence

Raw evidence is under ignored `local/evidence/EXP-0026/`. `loss/`,
`route-base/`, `cand-none/`, `cammy-*`, `bison-none/`, `v3-*`, `v4-*`, and
`trial-*` hold the control and candidate runs. `final-*` holds the
acceptance runs.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `route-base/route.log` | 18956 | `96906c6546b82cb01b37fc87bc0f43b41529b42ec8f2a18f5f531083a40a4969` |
| `route-base/boss.log` | 4274 | `36d8b220f99a479644b85d61fe00784b0d97283200a9aa5fb2df3be59c4d67aa` |
| `route-base/baseline-crash.png` | 276939 | `5efb643335c8cfc0e172255e411fd1acba52644bc3bad862a7720e772e884994` |
| `loss/loss.log` | 2849 | `0383b4fec6d5bd8dd339ae6e8a9fdcfcea806ee4b551b6ddc2cca4b5d489dbba` |
| `loss/loss-sheet.png` | 154233 | `9ca009476b8e9c1873cdc253de46289a30572cc34c0a85f6e904a8ff9985e081` |
| `cand-none/cont.log` | 2596 | `4d88dd2ed1621789752dacbf7ad31fd8d71a5e9ed6fabfae2700bc30042ae0f0` |
| `cammy-none/clear.log` | 20526 | `b7989f6e253e37fdca2b1a5dc2ae5fd886e373063332f9fa88b1a9fc9cb31e71` |
| `v3-none/clear.log` | 1812316 | `48ba0d21470afaa1606a6e79a6ef5f601e43601355c92347b1da27ccf4e4fd38` |
| `v3-none/post-clear-sheet.png` | 122194 | `2b7cc70d2ef9de6d2b920039402c1aa6a70722edbee092c69bcb9fbf1d9b2a43` |
| `v4-none/clear.log` | 22659 | `4e23de8eca2db7f8a1455dd2e7ef1ec39ac77532f0a10e58b82a7931e9eaba31` |
| `v4-none/fade-stuck.bin` | 8 | `cbbc48750debb8535093b3deaf88ac7f4cff87425576a58de2bac754acdb4616` |
| `trial-control/fade.log` | 3025 | `f42def24038216266c4a0a5be1a65b73879a8f6c2973bcab443ff7df4d2bb435` |
| `trial-fade/fade.log` | 7597 | `836b7f416b3764c72c952e0de4481173c32a12f921a1cb4828c864c827a61f0b` |
| `trial-fade/bgon.log` | 4993 | `53fba084e46dd6b9c79259bd7d20d918215dcb5635e620cc0d7276971f7891f9` |
| `trial-fade/bgon-sheet.png` | 819657 | `bb2b9bfcb8a4ec957805152b95716f31752ec5c95c1be0602b7754926b432501` |
| `trial-control/bison-credits-wramh.bin` | 1048576 | `5341c81240704685ef6243377ecdbaf6e2ea5feaca7187fcdff4ecffe9fa4344` |
| `trial-fade/cammy-credits-wramh.bin` | 1048576 | `8160cff6a58337e67f093f89b4264e2ef630e51ee4d0d2e10d1304cdac386ddf` |
| `bison-none/stock-post-clear.png` | 869074 | `52c75de2e9d43049979dffee8b1f8f10020239459a4c71c531850fb87dd99d7b` |
| `bison-none/stock-after-credits.png` | 436395 | `ffaac00831d177efbc8c9916ef773030a9e7c9f2f1fe21f451bf6276becc0f7c` |
| `final-none/select.log` | 146 | `d81f62d6c1fa3cc1e26bffa762602b398d21f55cc605c9f061a466ebcfb41997` |
| `final-none/fight1-active.mc0` | 2293018 | `77c766f3d95eaec1fd216a07d2d39ca481787880aea60b42b9ee4148651b9f72` |
| `final-none/clear.log` | 23998 | `f0c7b9c1b71ce0b89e6f3984a011ed5102a2676a770942cae96860a98a5361c5` |
| `final-none/attract.log` | 1078 | `d9244a86c1ea56c47201f6ec77a9f575ae416f72a4727c3f4ea348bf8acc5edf` |
| `final-none/final-post-clear.png` | 1026996 | `aeb19aa32176f72b784dde75838d92a1d2d5941d309b320da83df1faf129d191` |
| `final-none/final-attract.png` | 410814 | `c03bd30c51cb65af93db27ef8c68ea1760c89dbfff7816fabdd970062551eb76` |
| `final-cont/over.log` | 2800 | `460e71e73996b64a7896d6b8526f448543302f0264d6eefa4370114547f9be04` |
| `final-cont/cont.log` | 2804 | `37c6f8e846bbb9048f809d0dca5de716999f2f8de154565dac0788c37caf0b19` |
| `final-cont/continue-roster.png` | 542458 | `549d6f8338e5c9b79f5f6c51508c88b24574575c72774b77441aa709e4a42a44` |
| `final-cont/clear.log` | 25790 | `6938c774787089af28c9df7f03039eedb7e202d0e0029ec09b2b599109468cfb` |
| `final-cont/final-cont-post-clear.png` | 805799 | `768ae49fa7f4a8ece486ec6786a619a507aef9636d3cd08b91c26d2ca2174698` |
| `final-4m/select.log` | 147 | `f018e8a8f63e7a25417c9e09495939e12ba3cd8323e83aa752138ce2a62d4f23` |
| `final-4m/clear.log` | 24107 | `8c22a9cb04ff13326768ed142c41c766d4496b785ceea15f2397db677c5b7f0c` |
| `final-bison/select.log` | 147 | `addd0383415dcd732301ad7dec2cabd8a690334d3a818acef997a523e1cbc08f` |
| `final-bison/clear.log` | 28325 | `2f1f15dda29c6b887a6ca6eaf06054689cf8b9156eb36c4902e574db2e023812` |
