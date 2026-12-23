# EXP-0083 — Four-panel Cammy ending

Task: CAM-036, CAM-035
Status: DONE
Confidence: CONFIRMED (tested Mednafen paths)

Reusing the second scene’s window and changing NBG0 scroll and timing
index should show all four approved panels without the final black strip.

## Controlled change and prediction

The default builder uses the [seven native sources](../../../assets/cammy_ending/README.md)
approved in ART-018. Each costume has four pictures, with 02D shared.
Control: `--four-panels off` reproduces EXP-0071. The remaining options
and the release recipe are unchanged. Expect the same twelve messages and
stock credits, with no black strip under 04D and no change to Bison.

### Binary changes relative to EXP-0071

The seven 32-bit big-endian words below are the only differences in
`0.BIN`. The extra transfer entries, timing data and substeps moved the
tables and Classic selector 32 bytes forward.

| Address | Before | After | Target |
|---|---|---|---|
| 0600E534 | 06080DC8 | 06080DE8 | Names |
| 0600E540 | 06080E48 | 06080E68 | Transfer lists |
| 0600E54C | 06080EC8 | 06080EE8 | Layouts |
| 0602FA1C | 06081004 | 06081024 | Selector |
| 0602FA24, 0602FD00 | 06080FC4 | 06080FE4 | Sounds |
| 0602FA48 | 06080F48 | 06080F68 | Routines |

`ENDING.Z` grows from 110,628 to 110,660 bytes. Stock code stays in place.
The appendix at 06080490 contains the three transfer lists, original
corrected messages and four timing lists. Each message gets 00C0 frames.
The first three lists end with FFFF and the fourth with 8000.

| Picture | Messages | NBG0 y scroll | Plane y (x = 96) |
|---|---|---|---|
| 01B | 1–2 | 000 | 800 |
| 02D | 3–5 | 300 | 32 |
| 03C | 6–9 | 200 | 288 |
| 04D | 10–12 | 100 | 544 |

Cammy's routine at 06080AAC retains the EXP-0054 priority fix. The copy
of 06069AE4 at 06080BC4 changes the following 52 bytes (before, after).

```text
D525 E070 D326 D425 D226 0456 E074 0436 700C E300 0456 7004 420B 0436 64F2 B0BE E501 EE02 D320 6230 622C 32E3 8B17 D11F 410B 0009
D423 8544 4001 6E03 E304 33E8 4328 4318 D521 D422 E070 0456 E074 0436 700C 0456 7004 E300 D21F 420B 0436 64F2 B0B7 65E3 A015 0009
```

The substep table at 06080DC4 uses stock indices 0,1,2,3,2,3,2,5,6
instead of 0–6. Setup 2 runs after each fade. The incremented substep
(3, 5, 7) shifted right gives the scene index for the message service.
The transition keeps NBG1 at y=0, sets NBG0 y, skips the sprite spawns
and bypasses the old 128-row setup. The last wait and hold still lead
to credits. [four.py](four.py) checks the stock routine hash first.

`ENDING0A.PAK` grows from 331,776 to 352,256 bytes. The stock six chunks
stay first. Cells grow from 7E00 to A800 per look. The 4000-byte plane
and 1000-byte colour chunk use 19 whole banks per picture instead of 26.
Offsets below are hexadecimal. The unused look's cells go to the sprite
scratch area in pieces of 5000, 5000 and 0800 before the final zero fill.
Bison and ID 18 consume the tail at 25E28C80, ending below 25E33480.

| Chunk | Previous | New | Destination when selected |
|---|---|---|---|
| Alpha cells, plane, colours | 32000, 3A000, 3E000 | 32000, 3C800, 40800 | 25E28C80, 25E18000, 06053C0C |
| Classic cells, plane, colours | 3F000, 47000, 4B000 | 41800, 4C000, 50000 | same |
| Blank sprites | 4C000 | 51000 | 05C44000 |

## Inputs and reproduction

Street Fighter Collection (USA) Disc 2, SRC-001. Same inputs and tooling as
[EXP-0071](../EXP-0071/README.md), Python 3.13.13, NumPy 2.5.5, SciPy
1.18.1, Pillow 13.0.0. The [EXP-0025 launcher](../EXP-0025/launch.sh)
runs Mednafen 1.32.1 with the same verified agent executable and unmodified
Night Warriors client as [EXP-0025](../EXP-0025/README.md). It supplies
frame stepping, screenshots and exception logging in isolated profiles
with dummy SDL drivers and `-sound.volume 0`. No emulator changes.
Each route uses the saved first fight from its own cold boot. EXP-0026
reduces CPU life to 1 and sets the round timer to 1 in active rounds.
The full routes leave progression, selection flags and ending state alone.

```sh
e=research/experiments/EXP-0083
v=local/evidence/EXP-0083
b=build/EXP-0083
bash "$e/build.sh" "$v"
./invenv.sh python -m tools.disc.iso9660 "$b/image/"*"(Track 1).bin" \
  --extract "$b/image-files" > "$b/image-track1.json"
for look in cammy classic; do
  for cart in none extram4; do
    bash research/experiments/EXP-0070/run.sh "$v/$look-$cart" "$cart" "$look" EXP-0083/image
  done
done
bash research/experiments/EXP-0070/run.sh "$v/bison-none" none bison EXP-0083/image
bash "$e/bison.sh" "$v" "$b" local/evidence/EXP-0071/bison-frames
./invenv.sh --with pillow==13.0.0 python -m research.experiments.EXP-0083.check \
  "$b/image-files" "$v"/{cammy,classic}-{none,extram4} \
  --approved build/cammy-v5 --control local/evidence/EXP-0071/cammy-none
```

Use fresh output directories. The last two flags require the retained
local review PNGs and archived control screenshots respectively. Omit
them for the direct disc-to-emulator comparison. Bison's frame comparison
requires the EXP-0071 replay output.

## Results

The default Track 1 SHA-256 is
`9f83816080df48606be1d90795ca4755c339d8626e684d2df335c5ba66021684`.
The final rebuild matched the running image byte for byte. The control
matched EXP-0071 Track 1 (`1288acc7…946dc699`) byte for byte.
Decoding both transfer lists from the new disc matched the eight approved
native previews at every RGB555 pixel.

### Mednafen results

Each count is a sampled frame in which all 21,504 pixels match the
decoded picture in RGB555. Samples are about 60 frames apart and exclude
partial fades. The loader column gives R5 at 06016BF0 for ENDING0A.PAK.
The fighter remains 1E in both cases. Classic uses transfer slot 1F.

| P1 | Cart | Loader | 01B | 02D | 03C | 04D |
|---|---|---|---:|---:|---:|---:|
| Alpha | None | 06080490 | 6 | 9 | 12 | 12 |
| Alpha | 4 MiB | 06080490 | 6 | 10 | 13 | 13 |
| Classic | None | 06080570 | 6 | 9 | 12 | 12 |
| Classic | 4 MiB | 06080570 | 6 | 9 | 13 | 13 |

In every run the twelve dialogue interiors matched EXP-0071 in order,
in groups of 2, 3, 4 and 3. All 161 matching samples kept the same
background below the picture as scene one. The rectangle at (80,136),
192 × 16, had zero black pixels. The old last scene had 3,072
(EXP-0071 cammy-none frame 34969 and classic-4m frame 34052).
The no-cart Bison control used 06080508. All 64 PNGs from the four replay
windows matched EXP-0071 byte for byte.

An earlier smoke check loaded the Alpha no-cart first fight and applied
the EXP-0063 shortcut in RAM only (06020460, 892A to 0009, observer
arguments `'load fight1-active' 'poke 20460 0009' win 'until 1.5.4.1'`).
It reached credits. The table excludes that run.

[evidence.tsv](evidence.tsv) records sizes and SHA-256 identities.
Raw media, checkpoints, screenshots and logs remain local. The gallery
`local/evidence/EXP-0083/mednafen.png` pairs Alpha without a cart on the
left with Classic on 4 MiB on the right at messages 1, 3, 6 and 10.

## Conclusion and limits

All four P1 clears and the Bison control reached credits, ranking and
title (2,1,0,0) without a logged SH-2 exception. These runs cover the
assisted no-continue routes only. P2, a continue, other cartridges and
physical Saturn remain unverified for this build. The Bison comparison
covers the 64 sampled frames.
