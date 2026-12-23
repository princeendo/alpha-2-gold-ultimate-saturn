# EXP-0092 — Can three fighters play a whole match?

Task: DRA-005 (stage 4 of the [EXP-0088 plan](../EXP-0088/README.md#plan))
Status: DONE
Confidence: CONFIRMED in Mednafen for the fights below. Not run on a console.

## Question

[EXP-0091](../EXP-0091/README.md) won and lost rounds with a third fighter. Can a
match run from start to result, by the arcade's rules, with two humans and with
one human and a CPU partner?

## Result

**Yes, stage 4 passes.** Two whole matches ran from start to finish with nothing
edited but the third fighter:

| Match | Players | Rounds | After it |
|---|---|---|---|
| Classic Cammy against M. Bison | two pads | won, lost, lost | Run ends here; see lost matches below |
| M. Bison against Dhalsim | one pad and a CPU partner | won, won | Win screen, map, next fight |

The other rules were tested with life, wins or seconds set by hand:

| Test | Result |
|---|---|
| Either partner is hit, thrown or knocked out | The shared bar falls and both go down; the round is lost |
| Opponent knocked out by a hit or a throw | The round is won once |
| Time over with more, less and equal life | Won, lost and drawn; a new round starts |
| Match lost, two humans and CPU partner | Winner's quote, then the stock continue screen |
| Super meter | Both partners always show the same amount |
| Camera, third far from P1 | In view with the `camera` case, cut off at the edge without it |
| Partner's Spiral Arrow and Cannon Spike | Come out on pad 2; the Cannon Spike matches P1's in position and damage |

Speed on the final code, during play: **11,380 loops in 11,395 frames.** The 15
missed frames are in the two long matches. The stock two-fighter game missed 2 in
1,580 in the Bison fight, so this is close to the game's own rate.

## The arcade's rules

Read from `sfz2al`, not played. The last column is what [rules.py](rules.py) does.

| Rule | Arcade | Here |
|---|---|---|
| Life | One bar for both partners (`026186`); empty, both fall (`0261B8`) | The same |
| Super meter | One meter for both (`026990`); the opponent's changes count double (`0269B8`) | The same |
| Time over | `006E5A` compares the shared life with the opponent's; equal is a draw | The stock Saturn test already does this (`0x06020FC8`) |
| Camera | Follows all three (`01CA76`) | The same |
| Players | Two humans | Two humans, or one and a CPU partner, which is new |
| Name on the left | Changes between the partners every 32 frames (`088342`) | Not done: P1's name stays |

So no second life bar is needed. EXP-0088 and EXP-0091 had assumed one, and had a
knockout of either partner's own life lose the round.

## Changes to memory

All are made in a save state. Nothing on the disc changes. `rules.py` builds on
EXP-0091's `contact` case and adds three cases, each to the last: `pool`,
`camera`, `cpu`.

| Address | Original | New | Purpose |
|---|---|---|---|
| `0x0601F558`, `0x0601F580` | EXP-0091's hooks | code at `0x060A0A50` | Share life, meter, the fall and the loser flag after each update and hit test |
| `0x0600BBBC` | `060807B8` | the meter hook | Doubles the opponent's meter changes |
| `0x0604B588`, `0x0604B59C` | `06024176`, `06024256` | the camera hooks | Widen the range the camera keeps in view |
| `0x060972A8`, `0x060972AC` | `060785C4` | EXP-0091's `special` code | The partner's special moves (below) |

## Faults found and fixed

All four were in the earlier stages' code, which is corrected in place. Their
own numbers come from the versions committed with them.

- **The "free" work RAM was not free.** Stages 1 to 3 put code at
  `0x06059C00`–`0x0605DFFF`. That is the tail of the stock list of drawing
  commands (`0x06056038`, 32 bytes each). After one lost round the list reached
  522 commands, ran over the code and crashed the game. In 2,644 stock states
  the list has reached 898 ([memory.py](memory.py)), so the whole area belongs to
  the game. Everything now sits at `0x0609FB10`–`0x060A123F`, among leftovers of the
  logo movie that did not change within any of 298 stock runs. The timing log is
  at `0x002F8000`. Running this code from the cartridge was tried and rejected: in
  a matched run it missed 8 frames in 1,460. From work RAM it missed none in 1,305,
  and every sample equalled the old layout's.
- **The partner's special moves ran the opponent's code.** The dispatcher at
  `0x060785C4` chooses a function table by player number (slot `+2`), not by side,
  and the third has number 1 for pad 2. A CPU Bison's special never ended. The
  number is now 0 during that call.
- **A move that hides the fighter crashed the game.** Such a pose has no artwork.
  EXP-0090 skipped it when drawing but not when unpacking the next frame.
- **Dhalsim fights crashed at once.** EXP-0091 lent out part of the opponent's tile
  cache and reset the opponent, but not a second object of Dhalsim's that uses the
  same cache.

## Limits

- Mednafen only, in saved Arcade fights with 4 MiB.
- **Cammy cannot be a CPU partner.** Her files have no CPU scripts, and the game
  crashed when asked for them. Fighters `00`–`12` and `14` have them. The CPU
  partner here is M. Bison.
- The third is still a copy of P1. A different fighter needs its own artwork.
- For a moment after the next fight loads, the third is drawn as scrambled blocks:
  loading overwrites the artwork the harness had cached. Stage 5 must reset that
  cache with each fight.
- After a lost match the stock continue screen appears. The arcade ends the game
  there (`0064A0`).
- If both partners are first struck below zero life in the same frame, the bar stays
  at 0 and the next hit ends the round.
- Life, wins or seconds were set by hand in most tests, as the table says.
- Pictures were sampled, not taken on every frame.

## Reproduction

```sh
r=research/experiments/EXP-0092
n=local/evidence/EXP-0092
bash $r/first_fight.sh bison   # a human Bison's first fight
for s in $n/bison/fight1-active local/evidence/EXP-0087/c*-extram4/clear-vs*; do
    ./invenv.sh python $r/rules.py build/EXP-0087/release-files "${s%.mc0}.mc0" $n/fights
done
bash $r/start.sh NAME
w="./invenv.sh python research/experiments/EXP-0091/watch.py $n/NAME"
a=toward,toward+a,b,toward,c+up,-,toward+x,a
b=toward,a,toward+b,toward+c,-,up+toward,x,toward
$w $n/fights/classic-extram4-clear-vs0a-camera.mc0 match-h2 6000 $a $b
$w $n/fights/bison-fight1-active-cpu.mc0 match-cpu 4300 $a -
kill $(cat $n/NAME/mednafen.pid $n/NAME/fifo-holder.pid)
```

An emulator that has crashed can stop taking key presses. Start a new one, and
check that a held direction moves P1, before trusting a run with input.

Evidence stays under `local/evidence/EXP-0092/`, listed in
[evidence.tsv](evidence.tsv).
