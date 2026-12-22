# EXP-0079 — What differs in the 39 remaining stills?

ART-009 follow-up · DONE · 2026-12-22

## Test and scope

Hypothesis: the 20-frame sample interval explains the remaining mismatches.
Prediction: at fixed EXP-0078 coordinates, consecutive frames will give zero
RGB444 errors. Confirmed for 16/39. For the others test colour changes, layer
placement and source tiles independently. [Results](results.csv) gives the
first frame minimizing the count of unequal RGB444 pixels, before adjustments.
The two regions give identical selected RGB444 crops in all 39 cases, including
Zangief (different times). The classifications describe these stills only.

## Evidence by primary cause

**Exact timing (16).** Ryu 02, Akuma 01 and 05–08, Charlie 05, Chun-Li 01,
Guy 01–02, Birdie 01, Sagat 03, Dan 01, Sakura 03, Rolento 02 and Zangief 01.
Together with EXP-0078 that makes 63/86 exact at the original crop.

**Animation and effects (10).** The following evidence supports a moving-layer
explanation. Matching pixels across multiple times is weaker than a single
exact frame. Record numbers below are hexadecimal.

- Ryu 03 becomes exact after removing the two type 73 debris objects (320
  pixels). Sodom 03 becomes exact without record 0088 (85 pixels).
- Adon 02's background is exact at 2988. At 3006 all 3,131 visible fighter
  pixels match at (+17,+24) with three RGB444 levels added per channel,
  saturated at 15. The pose and background occur at different flash phases.
  Adon 03's six debris objects (0130) share all four source tiles with
  arcade. Moving them down one pixel reduces 955 errors to 66. Individual
  trajectories remain unaligned.
- Birdie 02–03 have moving streaks (0270/027C/0288, all tiles shared).
  Removing object number 3 leaves 182 and two errors. Across 3608–3619 and
  3620–3787 only 17 and zero bare-scene pixels never match. The 17 remain
  unresolved.
- Rose 02's 52 differences are in small glints. Sakura 04–05 show a
  scrolling wall and two walkers. All three have zero never-matched pixels
  among frames sharing at least half the crop (a scene filter only).
  All tiles of 0190/01E8/0204 match. Rose record 000C has one tile with
  no exact counterpart, a single dot at (15,0) in tile 76 decimal.
  Removing that dot changes (71,80), a pixel already equal at 3495.
  This tile does not account for the residual.
- Zangief 04's 0148 snow tiles all match. Removing them leaves 511 errors
  at 5067. Every pixel of the underlying scene appears at its position
  somewhere in frames 5000–5067. The snow pattern itself was not synchronized.

**Palette (4).** Rose 01 at 2420 matches after subtracting one level per
channel with a floor of zero, consistent with the Saturn −16 colour offset
in EXP-0076. Minimum unequal count alone instead picks 2417. For Bison
03 and 04 the same six Saturn CRAM indices (705,706,708–70B) map to different
arcade colours on 436 pixels each. Sagat 02 needs four (63B–63E) on 429
pixels. In each case a single colour per index reproduces every pixel.
All 28 distinct tiles of Bison 00D0 and 68 of Sagat 0000 occur in CPS-2 GFX.
No blend equation or hardware cause is inferred.

**Placement (4).** Each change alone reproduces the entire selected crop.
Adon 01 needs NBG0 horizontal scroll −8. Guy 04 needs both fighters one
pixel lower (00C8/0108). Rose 04 needs the card two pixels right (02CC).
Sakura 06 needs horizontal scroll −1 on NBG0 and −2 on NBG1. These are
measured offsets at the selected time, not proof of intentional repositioning.

**Framing (2).** Ryu 05 and 06 at y=8 include eight arcade border rows.
The remaining 160 × 104 area matches exactly after removing type 73 debris.
The missing eight picture rows cannot be assessed at this alignment.

**Edge pixels (2).** Ken 02 has a single opaque dot in each of three
otherwise empty foreground tiles (x=32,48,96 at y=0). The lower plane
matches arcade at all three. Sodom 01 at (0,79) has a transparent hole
showing yellow instead of black. Its foreground tile is identical to
CPS-2 tile 1EF6B, with matching neighbours. These are persistent composite
differences. The actual arcade tile selection or underlying plane responsible
for each dot remains unverified.

**Artwork (1).** Rolento 06 has a filled wedge between the portrait and
tank on Saturn. The 66 unequal pixels persist in all 743 matching frames.
The unique nearest 16 × 16 tiles 1F0DF–1F0E1 and 1F0ED–1F0EE have
1, 42, 16, 1 and 6 transparent pixels respectively where the Saturn
NBG0 tiles have colour. The five difference masks reproduce the entire
screen discrepancy. This establishes a local tile change, not its intent.

## Inputs and reproduction

Use the [EXP-0078](../EXP-0078/README.md) inputs and versions, including
its capture.lua (DENSE=1), SRC-002 and QSound archive hashes rechecked.
Use EXP-0073 files, EXP-0072 dumps and EXP-0076 compose.py. Each of the
23 nonexact Saturn crops is reconstructed and checked against its hashed
still before modifying in-memory objects or scrolls. No game binary edits.
Stock MAME 0.289, isolated silent dummy video. Captures originally made
with the EXP-0078 runner and moved to the directory used by run.sh here.

```sh
e=research/experiments/EXP-0079
for g in sfz2al sfz2alj; do
  for i in $(seq 0 14) 16; do echo "$g $i"; done
done | xargs -n2 -P8 bash "$e/run.sh"
bash "$e/gfx.sh" sfz2al 0
bash "$e/audit.sh"
diff "$e/results.csv" local/evidence/EXP-0079/results.csv
cat local/evidence/EXP-0079/*/manifest | shasum -a 256
```

100,616 PNGs. Per-route manifests record name, size and SHA-256. Concatenated
in lexical route order the hash is
`56768f1481e8d9604bb66ca3d256584bd37bfcf62d3c168f89a6a8157ab8496f`.
gfx.lua reads MAME's assembled Asia :gfx region (20,971,520 bytes,
`ef79ecfddb8b90b554ece4da5e17a6f7e381b2d5e14468ebfad7c75bbbf468d6`).
tiles.py decodes four bitplanes per eight pixels and rotates indices by
one modulo 16 to put transparency at zero. Exact full-tile matches above
validate the convention. A tile's presence alone does not prove use.
Local sheet.png shows Saturn, Asia and the unequal mask before corrections
for the 23 remaining cases. rolento.png enlarges the changed area.
