# EXP-0081 — Cammy portrait and costume references

ART-011 · DONE · 2026-12-22 · Confirmed for the sampled frames

## Question and controls

Does the larger X-Men vs. Street Fighter victory portrait supply a second
face drawing? Predict a matching face after translation if the select
drawing is reused. Compare equal-size interior regions at native RGB.
For Alpha 3 hold the input sequence constant and vary only the 980904
region. The intended use is the [Cammy art profile](../../../docs/cammy_art_profile.md).

## Inputs and reproduction

[Catalogue](../../../references/README.md) SRC-004 Europe 961004, SRC-006
Europe and USA 980904 and existing QSound. Use original archives under
local/references/arcade. For Gold use the indexed EXP-0067, 0068 and 0069
captures listed in [evidence.tsv](evidence.tsv). Python checks their
original manifests. No fresh Saturn run, RAM writes, state loads or ROM
changes. Stock MAME 0.289, Python 3.13.13, Pillow 13.0.0. Run from the
checkout root with empty output directories for each route.

```sh
e=research/experiments/EXP-0081
./invenv.sh python -B "$e/catalog.py" | diff references/sfa3_roms.tsv -
mame -noreadconfig -rompath local/references/arcade -verifyroms xmvsf 'sfa3*' qsound_hle
bash "$e/run.sh" xmvsf cammy '1400R 1420U 1650A 1750L 1800A 1880A 1960A' 3300 30
ATTACK=H bash "$e/run.sh" xmvsf dense '1110I 1300T 1400R 1420U 1650A 1655B 1750L 1800A 1805B 1880A 1885B 1960A 1965B 2050B 2150B' 12900 60
for g in sfa3 sfa3u; do
  bash "$e/run.sh" "$g" blue '1700C 1750S 1920R 1940R 1960R 2000D 2160A 2250A 2340A 2430A' 5100 30
done
./invenv.sh --with pillow==13.0.0 python -B "$e/profile.py"
diff "$e/evidence.tsv" build/EXP-0081/evidence.tsv
diff "$e/samples.csv" build/EXP-0081/samples.csv
```

Lua counts frame-done callbacks after autoboot. Coin 1 at 1100, Start
at 1150. Four-frame presses, plus forward and repeated button 3 from
2500 on the two-player route. P2 remains idle during play. Sample every
frame from 12720 to 12840 to catch the brief portrait. All runs used
dummy video, background mode, no sound, isolated cfg and NVRAM.
The first repeat with default input providers selected Chun-Li by 1680.
Cause unresolved. With host providers disabled, the isolated two-player
run and the three check runs matched all ten selected arcade PNG hashes
from the original runs. For those reruns substitute isolated for dense
and check for cammy or blue in the second script argument.

## Results

- X1 (66,13) and X3 (114,53) match across 37 × 37 pixels. The portraits
  share the face sample. The cap and near hand are easier to see in X3.
  The entire composite does not need to match for this result.
- Alpha 3 A1/U1 match across 384 × 224. A4/U4 match at (48,24), 128 × 144.
  The complete introductory screens differ. A2 shows the plaits from behind.
- X4 isolated against black spans 32 × 104. [samples.csv](samples.csv)
  records exact colours and inclusive coordinate bounds in the rectangles
  in profile.py (Pillow half-open). These are composite pixels. Landmark
  assignments and drawing advice are visual judgments.
- The ZIP and illustrated Markdown are generated under build/EXP-0081.
  No story endings were required or sampled. No assertion about identical
  tile storage, anatomical scar side or other regional revisions.
