# EXP-0078 — Arcade ending comparison

ART-009 · DONE · 2026-12-22 · Confirmed within the captured routes

## Test

Can the arcade dispatcher expose each illustrated sequence, and do both
Alpha 2 builds preserve Saturn pixel geometry? Hold entry time constant
and vary winner ID within each set. For Dramatic Battle also set the flag.
The initial attract-mode probe at 1800 stalled at step zero. Coin and Start
before injection gave mode 2, submode 2 on all 52 runs.

## Reproduction

Use [catalogued archives](../../../references/README.md) SRC-005 Europe
950727 and SRC-002 Asia 960826, Japan 960805 and shared QSound (archive
SHA-256 checked), plus the existing SRC-001 build/endings/index.csv and
stills from the [Saturn comparison](../EXP-0077/README.md). The script
checks every indexed PNG hash. Stock MAME 0.289 runs headless with isolated
per-route files. Start with an empty build/EXP-0078. Python 3.13.13,
NumPy 2.5.5 and Pillow 13.0.0 were used.

```sh
e=research/experiments/EXP-0078
for g in sfa sfz2al sfz2alj; do
  for i in $(seq 0 17); do
    if [ "$g" != sfa ] || [ "$i" -lt 14 ]; then echo "$g $i"; fi
  done
done | xargs -n2 -P6 bash "$e/run.sh"
ALT=1 bash "$e/run.sh" sfa 10
DENSE=1 bash "$e/run.sh" sfa 10
./invenv.sh --with pillow python "$e/compare.py"
diff "$e/routes.csv" build/EXP-0078/routes.csv
diff "$e/matches.csv" build/EXP-0078/matches.csv
```

At frame 2400 Lua writes FF8004 long 000A0000 and FF8008 long zero,
then the ID byte at FFAE30 (Alpha) or FF8130 (Alpha 2, Asia setup
01A852). Alpha uses 019F2C and the table at 01A0F8. FF81BF=1 selects
Dramatic Battle. No ROM edits. Sample every 20 frames until mode changes
or step exceeds 2, excluding subsequent credits. See [route counts](routes.csv).
The 04C2C6 test suggested a Bison variant. Forcing FF8192 word 1
changed text but all 62 sampled illustration crops were identical.
The additional frame-by-frame run yielded 172 distinct (80,16,224,128)
RGB panels including the entry transition, reviewed in first-seen order.

## Results and limitations

8,312 PNGs including controls. Local manifest.tsv lists paths, sizes and
SHA-256 (manifest SHA-256 98e05530a04b9127e492a6905d797563919b97b1cbc3549968cb5e4c0d36eac6).
alpha.png shows six samples per Alpha route. pairs.png follows index order
with Saturn left and Asia right. [Measurements](matches.csv) use the highest
pooled RGB correlation on a four-pixel grid within the same fighter at
centred or Saturn x+16 and y=0,8,16,24,32. Report full-resolution correlation,
mean absolute channel error, exact RGB pixel percentage, mean levels and
whole-crop RGB444 equality. Compare selected regional crops bytewise.

All 86 compositions were located in both sets. 68 per set scored at least
0.95 and 47 matched exactly at RGB444. Only Zangief 04 differed between
selected regional crops. [Profile](../../../docs/ending_art_profile.md#5-arcade-comparison)
covers the effects and Bison result. Sampling can miss animation phases.
This tests forced dispatch in emulation, without establishing natural clear
conditions, all branches, blend hardware or physical console behaviour.
