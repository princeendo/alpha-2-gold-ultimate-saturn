# EXP-0103 — Opening lines in Dramatic Battle

Task: DRA-011
Status: DONE (a build option, `talk`; in no release)
Confidence: CONFIRMED in Mednafen for the checks below. Not run on a console.

## Question

Can each opponent say a line before a Dramatic Battle fight, on the game's own talk
screen ([EXP-0041](../EXP-0041/README.md))?

## Change

`talk=True` in [dramatic.py](../EXP-0093/dramatic.py), or `talk` after `course` in
[EXP-0098's builder](../EXP-0098/build.py). The lines are in
[lines.py](../EXP-0093/lines.py): 18, one for each fighter that an Arcade course can
have, written for this project.

- The `opponent` hook sets `G+0x84` = 1 and `G+0x8B` = 1, a last fight's talk.
- Three pointers change while the mode runs, and go back when it ends:

| Address | Stock | What the new routine adds |
|---|---|---|
| `0x0601EADC` | `0x0600E2B4`, loads the talk's file | The opponent is the human (`G+0x1B` = 2) during the call |
| `0x0604B698` | `0x06024528`, sets the talk up | The same, and then the speaker (`0x06063C80`) and text (`0x06063C7C`) are ours |
| `0x0604B6A4` | `0x06024974`, waits for a button | `G+0x1B` is 1 again first, so P1 can skip |

A `BDMUSxx.PAK` holds the portraits of its own fighter, as the human, and of three
opponents: the last, the rival and Shin Akuma. Making the opponent the human loads
their own file, with their own colours.

## Rejected first

- **The opponent as the opponent, colours from `0x060437A0 + 0x240 * ID`** (build `a`):
  wrong colours. The VS screen reads its colours from `STDEMO.PAK`, which is gone.
- **The same with the VS screen's colours kept** (builds `b`, `c`): right colours on the
  wrong picture, because the file has only the three opponents. Birdie's line came with
  Akuma's portrait, Akuma's with Ryu's and Sakura's with Bison's.

## Result

Build `d`, Track 1 `7ebac72ec2e340c65e3874ee2d5fb013e1786f14d09c3151c84a173384b2c1d6`.
Mednafen with 4 MiB and `-sound.volume 0`. "Assisted" means the debugger lowered the
opponent's life.

| Check | Run | Result |
|---|---|---|
| Every opponent `00` to `11` before Ryu and Guy | `s1`, `s2`, `t2`, `u1`: the opponent set by the debugger as loading starts | Own portrait, own colours, own line; A skips it and the fight starts |
| Left alone | `ct3` | The fight starts by itself after about 340 more frames |
| Ryu's whole course with Guy, assisted | `d1` | Eight fights, a line before each |
| Bison with Cammy; Cammy with Rose | `d2`, `d3` | The first fight's line shows and the fight starts |
| Lose, continue, pick Charlie and Sakura | `ct3` from `ct1`'s select screen | Adon, Charlie's first opponent, says his line |
| The last fight won, the ending, then Arcade in the same boot, assisted | `ar1`, `ar2` | The three pointers are stock at the title. Arcade's own final talk (Sakura and Ryu) shows its own text and portrait |
| Resident code | | 1,108 of 1,112 bytes |

`course` without `talk` still gives 0.5.0's Track 1 (`44795c0e…f85ff`), and the default
Dramatic Battle file is unchanged.

## Limits

- The lower box, where the second speaker would be, stays empty.
- One line for each opponent, whoever P1 and the partner are.
- The resident code has 4 bytes left.

## Reproduction

```sh
python -B -m research.experiments.EXP-0098.build choose build/EXP-0103/d course talk
export QA=EXP-0103 GOLD_IMAGE=build/EXP-0103/d
bash research/experiments/EXP-0093/start.sh NAME
python research/experiments/EXP-0093/play.py local/evidence/EXP-0103/NAME \
    menu "row 6" "pick 00,07" "wait 5000" "course toward,toward+a,b,toward,c,x"
```

Run the Python lines through `./invenv.sh`. Setting `G+0x50` (a bit for each beaten
opponent, D-061) in the first fight goes straight to the last one. Hashes are in
[evidence.tsv](evidence.tsv).
