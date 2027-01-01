# EXP-0162 — Go Solo Survival from cold boot through fight 18

DRA-035 · DONE · Confirmed in Mednafen 1.32.1 with the EXP-0089 agent
for frame stepping, fault logging, screenshots and controlled KOs.

EXP-0161 advanced directly to the final pair by writing the defeated mask.
Here the prediction was that the game itself would advance once per pair
and exit after 18 wins, with 18 distinct leads and no Classic record changes.

## Results

The [fight log](course.tsv) gives fighter IDs in hex, life in decimal
and SHA-256 for each opening and KO screenshot. Ryu cleared the course
in one emulator process. No reloads, resets, continues, timer writes,
forced results, opponent selection writes or progression edits. All 17
transitions passed through the results phase. Every pre-fight mask equalled
the set of earlier leads. The final pair was Akuma and Gen, mask 0x3FFFB.
Both CPU life words read -1 on each victory. Exit reached (2,1,0,0)
with zero logged exceptions and no changes at 0x06046300..0x060464FF.

Combat was assisted. EXP-0158 ko_slot repeatedly sets P1 life to 100,
keeps the other CPU at 144 until the first KO, lowers the target to one
life and moves it into striking range as needed. Pad strikes cause the KOs.
Target order alternates. This exercises course continuity, not difficulty.
Neither a physical Saturn nor a controller-only clear is established.

The original results-phase sample at +45 frames sometimes captured stale
recovery data (zeros after fight one). Use the next fight's opening life
for observed carryover. The checked-in driver drops the premature table
read and asserts the mask and both KO words also verified offline here.

## Reproduction

Use the unmodified EXP-0161 USA Disc 2 probe from 1e79513, 4 MiB, muted
and off-screen. Track 1 SHA-256 is
`1cf054e481a05a6e6af6cdf1e6c9926228932fa6f4ddddcdc780a744a4382e10`.

```sh
set -e
export QA=EXP-0162 GOLD_IMAGE=build/EXP-0161/probe GOLD_CART=extram4
r=repeat
E=local/evidence/$QA
bash research/experiments/EXP-0093/start.sh "$r"
trap 'kill $(cat "$E/$r/mednafen.pid" "$E/$r/fifo-holder.pid")' EXIT
./invenv.sh python -u research/experiments/EXP-0162/course.py "$E/$r" assist > "$E/$r.log"
```

Private evidence is in local/evidence/EXP-0162/assist and assist.log
(SHA-256 af2ae7daf8c7f40de50ccf1bbe2e4ddf26f25ba41428766f1051f624bf5cddb7).
The menu helper saves a checkpoint but never loads it.

## Controller-only attempts

Repeat with fresh names and spin (Zangief) or sweep (Ryu) as the last
argument. Both stationary attacks beat Ken and lost on time to Ryu.
In a separate diagnostic from EXP-0161/solo/fight0.mc0, after assisted
Ken KO, idle for 750 frames, then hold right for 29 of every 30 frames
for 300 frames. The remaining CPU moved from X 895 to 1032 and P1
life fell from 144 to 130. No freeze reproduced. No game changes.
