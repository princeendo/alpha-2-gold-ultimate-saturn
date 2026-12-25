# EXP-0110 — The faults of the 0.7.0 console run

Tasks: DRA-015, CAM-041, REL-010
Status: DONE
Confidence: CONFIRMED in Mednafen for the checks below. Not run on a console.

## Question

Colin played Dramatic Battle on the 0.7.0 test disc on a Saturn (2026-12-24) and reported:

1. A beeping, burping sound right after the opponent's opening line, in both fights played.
2. Dan, the partner, did his triple kick after Ryu had won; as round 2 started, some of
   those sounds were heard.
3. Garbage in the background of the win quote.
4. After Akuma's Raging Demon took one partner out, its screen stayed for the rest of
   the round, without life or super bars.

Three of 0.7.0's fixes held there: P1 is in front of the partner, the partner no longer
flashes, and Start on Bison's square "looks like" it is fixed. Colin also reached Shin
Akuma with Cammy, and saw her ending run more slowly, as CAM-040 meant. Its last panel
seemed to stay extra long, perhaps for the music. It does not wait for the music: Bison's
routine, which hers copies, adds a fixed hold of 180 frames (3 seconds) after the last
message (`0x06069C54`). In the pictures of `en9` (EXP-0106, one a second) the last message
stays about 600 frames and the one before it about 420. Colin then asked for those 3 seconds to go (CAM-041).

## Causes

- **1.** The partner's voices borrow the space of the announcer's round numbers
  ([EXP-0107](../EXP-0107/README.md)), which came back at a round's setup. With an opening
  line, the partner's entrance comes after that setup and before "Round 1" is asked for.
  So the call played the partner's data. Ken, the only partner heard for 0.7.0, has no
  voice in his entrance.
- **3.** The mode ended when the whole match was left, main state `1.2`. The win quote
  (`1.2.3`) and the map (`1.2.4`) are part of it, so the partner was still drawn there,
  from artwork that the winner's portrait had replaced. The checkered shade behind the
  portrait is the stock game's: Arcade has it too.
- **4.** A super combo's finish hides the stage and bars until the next round. EXP-0105
  made it wait for the round's end at the one pointer in `PLAYER.Z`. The files of Akuma,
  Zangief, Rose and eleven more call `0x06028AE8` themselves.

## Change

In [dramatic.py](../EXP-0093/dramatic.py):

- The round numbers come back when a round call (`140` to `145`) is asked for. From then
  until "Fight" (`146`) the partner is silent.
- The mode ends when the third word of the main state passes 2, the fight.
- The finish is caught in the routine itself, for every caller:

| Address | Stock | New |
|---|---|---|
| `0x06028AE8`, 12 bytes | `2FE62FD6 2FC64F22 DE459085` | `D001402B 00090009`, then the address of the new code |
| `0x06085D84` | `06028AE8` | stock again |

Like the mode's other hooks, the jump is there only during its fights.

In [ending.py](../EXP-0054/ending.py), the wait of Cammy's last message is 172 frames, not
352, so that with the 180-frame hold it stays as long as the others. In `ENDING.Z` that is
one number at `0x06080A98`, `0160` to `00AC`. Bison's ending and `--ending-pace stock` keep
their own waits.

## Result

Mednafen, 4 MiB, `-sound.volume 0`. Build `a` has the first two changes, `b` all three.
"Assisted" means the debugger set lives. "Fit" is how well the announcer's clip matches
the recording at the call, from 0 to 1.

| Check | 0.7.0 | New |
|---|---|---|
| "Round 1" after an entrance with a voice: its data, and fit | Gone; 0.20 with Birdie and with Sodom (`q7sak`, `q7ros`) | There; 0.75 with Dan, Birdie and Guy (`adan`, `abir`, `aguy`) |
| "Round 1" with Ken, for comparison | 0.75, as on 0.6.0 (`o7ken`, `o6ken`) | |
| "Round 2", fit | 0.83 (`kold`) | 0.64 to 0.70, and 0.79 (`knew`) |
| Win quote and map | The partner stands there, then turns to blocks (`q1`) | No partner, and the next fight starts (`adan`, `abir`, `aguy`) |
| Raging Demon takes one partner out | The screen stays (`dold`, Ryu out) | It ends, and the bars are there (`dn3`, Guy out); the round goes on to a K.O. and round 2 |
| Two rounds lost, a continue, new picks, a fight | | Pass (`lose2`) |
| Ryu's whole course with Dan, assisted, on build `b` | | Pass: eight fights, the ending, the ranking and the title (`course`) |
| Cammy's ending, last fight assisted, on the final disc: how long each message stays | About 420 frames, the last about 600 (`en9`, EXP-0106) | The last about 375, from its text to black, then the credits (`e71c`) |

The other calls ("Fight", "K.O.", "You win" and so on) use clips from `0x12C32` up, which
the partner's voices never touch.

Fault 2 was not reproduced: with Dan's kick under way at the knockout, "Round 2" is right
on 0.7.0 too (`kold`). The change closes the one way found for the partner's clips to
play in place of a round call.

## The test disc

`RELEASE=0.7.1` in [release.sh](../EXP-0036/release.sh) makes the disc:
Track 1 `27a035c2afa7e52d40981a2fd03a6d73d89478099df30fa52a6ae6ea68be097c`. It is build `b`
with the shorter last panel (without it, the same recipe gave `b` byte for byte). It has no
patch, and is not published. The other modes' checks were not run again: only
`DRAMA.Z`, the mode's own file, and that number differ from 0.7.0's disc.

## Not covered

- A physical Saturn.
- The shown finish of a Raging Demon that ends the round (a unit test only).
- An opponent's other super finishes, by eye. They call the same routine.

## Reproduction

```sh
RELEASE=0.7.1 bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0110 GOLD_IMAGE=build/EXP-0110/release
bash research/experiments/EXP-0093/start.sh course
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0110/course \
    menu "row 6" "pick 00,0C" "course toward,toward+a,b,toward,c,x"
```

[evidence.tsv](evidence.tsv) lists the logs, pictures and recordings. They stay local.
