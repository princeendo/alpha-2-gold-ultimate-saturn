# EXP-0154 — Stock Survival mode static & live trace

Task: DRA-033 (Step 1)
Status: DONE
Confidence: CONFIRMED on untouched stock USA Gold disc in Mednafen 1.32.1 (no cart, `-sound.volume 0`)

## Question

What exact routines, RAM fields, recovery formula, carry-over hooks, opponent queue, transition
writers, and ranking tables govern stock Survival Mode on *Street Fighter Alpha 2 Gold* (USA), so
`DRA-033` (Dramatic Survival) can integrate cleanly without disturbing Classic Survival?

## Source media

Untouched stock USA Gold disc (`local/disc_images/saturn_gold_us/`, pinned in
`local/logs/saturn-gold-us-source.json`):
- Track 1: `472,573,248` B (`75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9`)
- Track 2: `8,662,416` B (`77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2`)
- `.cue`: `250` B (`a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345`)

## Static map (`trace_survival_static.py`, `local/evidence/EXP-0154/static.txt`)

| Subsystem | Address / Table | Behavior |
|---|---|---|
| Mode flag | `G+0x33` (`0x0604F3B7`) | Set to `1` by Mode Select action `0x060276D2` (stock row 4); clears `G+0x2F`, `G+0x30`, `G+0x34`. |
| Stage override | `SELECT.Z` `0x060669BE` | Forces `G+0x40 = 0x13` (`19`, waterfall stage) whenever `G+0x33 != 0`. |
| Carry-over enable | `0x0601E41E` | Sets `slot+0xE9 = 1` when `G+0x33 != 0`. |
| Carry-over save | `0x0601FCEA..0x0601FD00` | When human (`slot+0xC5 == 0`), copies `slot+0x5C → +0xF4` (life) and `slot+0xBE → +0xF6` (meter). |
| Carry-over load | `PLAYER.Z` `0x06076264..0x0607628C` | When `G+0x33 != 0` and `slot+0xE9 != 0`, restores `+0xF4 → +0x5C/+0x5E` and `+0xF6 → +0xBE`. |
| Recovery calculator | `0x06023128(r4=G, r5=0x06053988)` | Writes 5 halfwords at `0x06053988..0x06053991`: `[base+time_bonus, finish_bonus, combo_bonus, total, raw_finish]`. |
| Recovery tables | `0x0604A317` / `0x0604A32F`, `0x06049FD0` / `0x06049FE3`, `0x0604A0E7`, `0x0604A117` | `base = base_table[base_row_idx[G+0x54]*32 + (rng()&31)]` (`0` or `1` at match 0); `time_bonus = time_table[time_row_idx[G+0x54] + G+0x49]` (`G+0x49` = round seconds left: `0..19 → 35`, `20..49 → 40`, `50..79 → 45`, `80..99 → 50` at match 0); `finish_bonus = table[slot+0x15F & 0x7F]` (`[0,5,10,7,0,6,4,3,0,30,0,5,10,20,30,30]`); `combo_bonus = table[fighter*16 + min(slot+0xC4, 15)]` (`[0,0,2,2,4,4,6,6,8,8,10,10,12,12,14,14]` for Ryu). |
| Recovery tick | `0x060201C4`, `0x06020214..0x0602028A` | Loads `total` (`0x0605398E`) into `obj+0x12C`; each frame decrements `obj+0x12C` and adds `+1` to `slot+0x5C/+0x5E`, capped at `144` (`0x90`), then saves `slot+0x5C → +0xF4`. |
| Opponent queue | `0x060232C0`, `0x0604B428` | When `slot+0xE9 != 0`, fills 18-byte queue from one of 3 permutations (`0x0604B3EF`, `0x0604B401`, `0x0604B413`) indexed by `G+0x1F5` starting at `G+0xA4`. Bytes `+0x0C..+0x0F` of the inspected `G+0xF2` window are reused by live state between frames. |
| Post-fight transition | `0x0602028C..0x06020540` | Win advances match counter `G+0x54` after the recovery tick (`0x06020214`) and picks the next opponent; loss clears `slot+0xE9` and exits straight to results/ranking with no Continue prompt. |
| Record tables | `0x060322D0` (`0x06046404`), `0x060323AC` (`0x060463B4`) | `G+0x33 != 0` writes Survival Score Ranking (`0x06046404`, 5×16 B) and Survival Win-Count Ranking (`0x060463B4`, 5×16 B), leaving Classic Arcade tables (`0x06046314`, `0x06046364`) untouched. `0x06032476` also skips Cammy's secret unlock when `G+0x33 != 0` or `G+0x34 != 0`. |

## Live Mednafen verification (`trace_survival_live.py`)

Untouched stock disc, `GOLD_CART=none`, `-sound.volume 0`, isolated profile, `0` exceptions across
every leg:

| Leg | Pre-KO `(HP, time, meter)` | At KO `(HP, time, +0x15F, +0xC4)` | `rec_struct` `(base+time, fin, cmb, total, raw)` | Fight 2 `(HP, meter, opp)` | Match / notes |
|---|---|---|---:|---|---|
| `legA` | `(120, 98, 72)` | `(120, 94, 6, 1)` | `(51, 4, 0, 55, 6)` | `(144, 76, 03)` | `base=1 + time=50 = 51`; `120+55=175 → 144` cap verified (`legA-fight2.png`). |
| `legB` | `(30, 98, 72)` | `(28, 83, 6, 1)` | `(51, 4, 0, 55, 6)` | `(83, 94, 03)` | `base=1 + time=50 = 51`; `28+55=83` exact (`legB-recovery.png` climbing from `37`, `legB-fight2.png`). |
| `legC` | `(30, 73, 72)` | `(20, 68, 6, 1)` | `(45, 4, 0, 49, 6)` | `(69, 84, 03)` | `base=0 + time=45 = 45` (crossed into `50..79s` band!); `20+49=69` exact (`legC-fight2.png`). |
| `legD_loss0` | `(1, 98, 0)` | Loss (0 wins) | — | Exits to title | State path `(1,2,2,2)→(1,2,3,1..5)→(1,3,0,2)→(1,3,1,1..5)→(1,4,0..6,0)→(1,7,1,0)→(2,1,0,0)`; `p1_e9 → 0`; **0** bytes changed in `0x06046300..0x060464FF`. |
| `legE_win1_loss` | `(1, 99, 4)` | Loss (1 win) | `(51, 4, 0, 55, 6)` | Name entry + ranking | **42** bytes changed starting at `0x06046404` (`+0x104`): inserted Ryu (`00`) `CAP`, score `00060902`, `1` win, shifting entries 1–4 down. `0x06046314..0x060463A3` (Classic Arcade tables) untouched. |

## Reproduction

```bash
mkdir -p local/evidence/EXP-0154
./invenv.sh python research/experiments/EXP-0154/trace_survival_static.py > local/evidence/EXP-0154/static.txt
# Live run (untouched stock disc, GOLD_CART=none, -sound.volume 0):
GOLD_CART=none bash research/experiments/EXP-0028/launch.sh \
    "$PWD/local/evidence/EXP-0154/stock" \
    "$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python research/experiments/EXP-0154/trace_survival_live.py boot local/evidence/EXP-0154/stock
./invenv.sh python research/experiments/EXP-0154/trace_survival_live.py legs local/evidence/EXP-0154/stock
kill $(cat local/evidence/EXP-0154/stock/mednafen.pid local/evidence/EXP-0154/stock/fifo-holder.pid)
```

Files are listed in [evidence.tsv](evidence.tsv). Note: `stock3/legD_loss0-results.png` and
`stock3/legE_win1_loss-results.png` landed on the black transition frame between `(1,3,0,2)` and
`(1,3,1,1)` (`326` B); the state progression and `0x06046404` byte diffs are the primary record
evidence.
