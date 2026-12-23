# EXP-0091 — Can the third fighter hit and be hit?

Task: DRA-004 (stage 3 of the [EXP-0088 plan](../EXP-0088/README.md#plan))
Status: DONE
Confidence: CONFIRMED in Mednafen for the fights below. Not run on a console.

**Corrected by [EXP-0092](../EXP-0092/README.md).** The addresses in `0x06059C00`–`0x0605DFFF` below
belong to the game's list of drawing commands and were free only by luck. The
code here now uses others. The numbers below come from the version in commit
`3cdbd95`. The partner's special moves also ran the
opponent's code, and Dhalsim's fights crashed; both are fixed.

## Question

[EXP-0090](../EXP-0090/README.md) drew a third fighter who could not touch anyone.
Can she take part in contact, by the arcade's two-against-one rules, so that a
round can be won and lost by both sides?

## Result

**Yes, stage 3 passes.** From full life, the partners won one round and lost one,
and each led to a clean round 2. The third fighter's own knockout also loses the
round. In the arcade the partners share one life bar, which EXP-0092 adds.

| Test (4 MiB, `contact` case) | Result |
|---|---|
| Both partners attack Rose from full life, 2,400 frames | Rose is knocked out at frame 1,250; round 2 starts |
| Both partners stand idle from full life, 2,400 frames | P1 is knocked out at 1,855 with the third at 1 life; round 2 starts |
| Third starts with 2 life | Her knockout loses the round; round 2 starts and she has full life |
| P1 starts with 5 life, or Rose with 3 | Lost and won; round 2 starts |
| Throws | The third throws Rose (life 109 to 93) and is thrown by her |
| Projectiles | Akuma's hit the third from 231 and 309 pixels away |
| Screen edges | The third stops at both edges, at about P1's distance |

Speed, over all the runs on the final code: **10,199 loops in 10,200 frames.** The
one missed frame repeats. It is in round 2, when Rose starts a special move.

| Fight, both partners attacking, 500 frames | Loops | Spare time: median, lowest |
|---|---|---|
| Cammy, opponent 09 (Rose) | 500 | 47.9%, 7.5% |
| Cammy, opponent 14 (Akuma) | 500 | 49.4%, 15.9% |
| Classic, opponent 0A (Rolento) | 500 | 48.8%, 7.1% |
| Classic, opponent 0E (Bison) | 500 | 47.6%, 17.7% |

The lowest spare time in any run was 1.6%.

## How it works

[contact.py](contact.py) edits a saved fight. Its four cases add one thing at a
time: `apart` (no contact), `attack`, `struck`, `contact`. In matched runs, the
opponent lost life to the third only from `attack` on, and the third lost life
only from `struck` on.

| Rule | Arcade (`sfz2al`) | Here |
|---|---|---|
| Who can hit whom | `00F030`: only fighters on opposite sides | The same pairs, tested with the game's own `0x06084B82` |
| Pushing | `00EDF2`: the lone fighter and each partner | The same |
| Opponent's target | `020DBC`: the nearer partner, every 30 or 60 frames; a thrown or throwing pair stays linked | The same, always every 30 frames |
| Knockout | The shared bar running out loses the round | Either partner's own life running out |

## Changes to memory

All are made in a save state. Nothing on the disc changes.

| Address | Original | New | Purpose |
|---|---|---|---|
| `0x0601F558` | EXP-0089's hook | `0x06059C00` | Third's input, facing, target and round restart |
| `0x0601F580` | `06084894` | `0x0605D980` | Extra hit pairs |
| `0x0601F568` | `06084984` | after the hit code | Extra pushing pairs |
| `0x0601BD74` | `B17D 0009 D70F` | `D310 430B 0009` | Calls the next entry when the tile caches are rebuilt |
| `0x0601BDB8` | `06052E5C` | `0x0605DF80` | Keeps the lent tiles out of the rebuilt caches |

New code and data sit at `0x06059C00`, `0x0605D980`–`0x0605DFFF` and
`0x0605AE40`–`0x0605AEBF`. Whether these are free in every mode was not checked.

## Faults found and fixed

- **The game hung after some losses.** The winner poses only when the fighter it
  is aimed at lies still (`0x0607B090`), and Rose could still be aimed at the
  partner who was standing. The old code hung for either partner's knockout
  (`stuck-before`, `third-before`); aiming her at the fallen one fixed both
  (`stuck-after`, `third-after`). Three short tests had passed by luck.
- **Pieces of the third in dust and sparks.** EXP-0090's sprite memory at
  `0x25000` holds effect graphics. She now has 16 tiles lent by each real
  fighter's cache, `0x68000`–`0x6FFFF`.
- **A poster beside Rose changed colour.** EXP-0090's colour bank `4F` belongs to
  that stage. She now uses `5F`, which is P2's beret when both are Classic Cammy.
- **P1 flashed when the third was shocked.** The flash writes P1's colours. They
  are now saved and restored, and the third gets the flash.
- **She kept her knocked-out state in round 2.** She is now copied from P1 again
  when P1 is set up for a round.

## Limits

- Mednafen only, in saved Arcade fights with 4 MiB.
- The third is a copy of P1 and uses pad 2. A different fighter needs its own
  artwork in memory. A classic third has no red beret.
- The camera follows P1 and P2 only. The arcade's follows all three (EXP-0092).
- Not tested: time over, the end of a match, a super freeze by the third, and both
  partners flashing at once. No
  projectile of the third's own was tried.
- She has no life bar (the arcade's partners share one) or shadow, and her power and super credit go to P1.
- Pictures were sampled, not taken on every frame.

## Reproduction

```sh
r=research/experiments/EXP-0091
c=local/evidence/EXP-0087/cammy-extram4/clear-vs09.mc0
bash $r/start.sh NAME $c
n=local/evidence/EXP-0091/NAME
s=$n/states/cammy-extram4-clear-vs09-contact.mc0
a=toward,toward+a,b,toward,c+up,-,toward+x,a
b=toward,a,toward+b,toward+c,-,up+toward,x,toward
./invenv.sh python $r/watch.py $n $s full-win 2400 $a $b 600 1200 1600
./invenv.sh python $r/watch.py $n $s full-loss 2400 - - 600 1900 2300
./invenv.sh python $r/watch.py $n $s third-loss 1000 - - \
    P1.x=1000 P3.x=1032 P2.x=900 P3.life=2 300 500
kill $(cat $n/mednafen.pid $n/fifo-holder.pid)
```

[watch.py](watch.py) plays two pads, logs the fighters every five frames and takes
the listed pictures. Evidence stays under `local/evidence/EXP-0091/`, listed in
[evidence.tsv](evidence.tsv).
