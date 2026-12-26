# EXP-0114 — Four faults of the 0.7.2 console run

Task: DRA-016
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the checks below.

Colin ran the 0.7.2 test disc on a Saturn (2026-12-25). The gallery works, and Dramatic
Battle's sound is no longer garbled. Four things were wrong. All four were reproduced on
0.7.2 or on a build that differs from it only in the fixes so far.

| Report | Cause | Fix |
|---|---|---|
| "You win" is sometimes missing | A fighter who lies still marks their side as done (`G+0x4B`, `0x0607A8A8`). The round goes on once both sides are done. A partner who is out shares the winner's side, so the winner's pose lost the 30 frames after which it asks for sound `148` (`0x0601FF70`) | Whoever is out does not mark the side while the other still stands |
| A throw of the partner is sped up | The game updates thrower and thrown once more when a throw begins, then goes by `FF` in `+0x73` of whoever is thrown. It looks for that in its own two slots only. With the partner thrown, every frame counted as the beginning: two updates for the opponent, one or two for P1 | At both places (`0x06075ECC`, `0x06075EF0`), no further update if the partner is the one thrown |
| The partner turns grey in the pause menu | The menu lends colour row `1E`, the partner's, to its white text | During the mode the menu uses row `6A`, which no sprite in 789 saved fights uses. The game itself puts the row back |
| Classic Ken as the partner stands still | Two causes. Fighters without CPU scripts should copy P1, but the code read P1's new presses (`0x0605392C`), not what is held (`0x06053928`). The game also reads the pad by the player number (`+2`), which was always pad 2's | Reads what is held; the partner has number 0 while copying |

The changes are in [dramatic.py](../EXP-0093/dramatic.py): `turns()`, `POSED_JUMP`,
`THROW_JUMPS`, `MENU_ROW` and `small()`. All but the last are hooks that hold the stock and
new bytes and are in place only during the mode's fights.

## Result

Mednafen, 4 MiB, `-sound.volume 0`; the debugger set lives and places. `a` is the build
with the first three fixes, `r3` the last one. The fixes checked on `a` are the same in `r3`.

| Check | Image | Result |
|---|---|---|
| Won with P1 out, and with the partner out | 0.7.2 | `148` is not asked for; the next step comes 192 frames after the knockout |
| The same | `a` | `148` after 187 and 190 frames, the next step after 256 and 304 |
| Won with both standing, by P1 and by the partner | `a` | `148` after 198 frames, as before |
| Is "You win" heard to its end? (recording) | `a` | Yes. The clip matches the recording (0.65 to 0.92) in each eighth of a second until it fades out, though the partner's own voice starts 7 frames later |
| Lost with both out; lost and won on time with either out | `a` | The next round starts each time |
| A throw of the partner, same saved moment, fix off | `a` | 27 to 28 frames; two updates a frame for the opponent |
| The same, fix on | `a` | 53 to 54 frames; one update a frame for each |
| P1 idle, kicking or walking during the throw | both | No difference |
| The pause menu, its button page and back | `r3` | Dan keeps his colours on every page and the text is white |
| Ryu with classic Ken, P1 walks, kicks and crouches | 0.7.2's code | Ken does not move |
| The same | `r3` | Ken does the same as Ryu |
| Ryu's whole course with Dan, assisted | `r3` | Pass: all eight fights, 296 to 304 loops in 300 frames, then the ranking. It finished after the first commit of this page |

## Also found

- **Blue Ken is Capcom's.** On the stock disc's select screen, Start turns Ken into his
  classic version (`1A`), in blue. Ryu has a classic (`1B`) and Evil Ryu (`17`), Dhalsim a
  classic (`16`).
- **None of these has CPU scripts** (`15` and up, and Cammy, D-114). They copy P1 until
  pad 2 is used. A partner who fights alone needs an AI of our own (DRA-017).
- **The super meter** is shared and fills for every pair, classic or not. It is drawn only
  if P1 is not classic. A classic P1 with a modern partner has a meter that the partner can
  use but nobody can see (DRA-018).

## Reproduction

```sh
./invenv.sh python -B -m research.experiments.EXP-0027.build_combined \
    local/disc_images/saturn_gold_us build/EXP-0114/r3 \
    local/evidence/EXP-0003/track1-files.json \
    local/evidence/EXP-0005/final-isolated/run.wav \
    local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
    --cammy-demo final --colours on --dramatic talk --gallery path/to/track1.bin
export QA=EXP-0114 GOLD_IMAGE=build/EXP-0114/r3
bash research/experiments/EXP-0093/start.sh course
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0114/course \
    menu "row 6" "pick 00,0C" "course toward,toward+a,b,toward,c,x"
```

[throw.py](throw.py) counts the updates during a throw from a saved state, and
[round_end.py](round_end.py) logs the sounds after a knockout.
[evidence.tsv](evidence.tsv) lists the logs, pictures and recordings. They stay local.
