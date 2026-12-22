# EXP-0063 — Arcade ending stills

Task: ART-001
Status: DONE
Confidence: SUPPORTED for all 18 stock Arcade endings (IDs 00–11)

## Observation and test

The stock US Street Fighter Collection Disc 2 (SRC-001, T-1222H)
has 18 distinct script and pack pairs across 30 fighter IDs. See
[the source inventory](../../../references/README.md) for the three
filenames, byte counts and SHA-256 values verified before extraction.
The picture layer and VDP1 sprites compose the final illustrations.
For Bison, the first scene renders in the documented 192×112 window.
Forcing mode 5 during loading or at the roster produced stray layers
and corrupt text. Those test images were excluded.

## Reproduction

Use the Windows x64 Beetle Saturn libretro core downloaded from the
Libretro Windows nightly buildbot on 2026-12-12. Its DLL is 8,129,677
bytes with SHA-256
`837b2e0c7aa8eda8c0664286b5b1cdc18c94d3123c5aedb86caa4d9a78743e37`.
Its frontend captures directly from the video callback and discards
audio. Stock Mednafen geometry and scene descriptions from EXP-0039 and
EXP-0053 were the reference. Comparison was visual. No physical test.

Place the core DLL and the existing 524,288-byte US BIOS
`mpr-17933.bin` (SHA-256
`96e106f740ab448cf89f0dd49dfbac7fe5391cb6bd6e14ad5e3061c13330266f`)
in ignored `local/evidence/EXP-0063/`. The script finds the stock CUE
under `local/Alpha*/source/`. Run from the repository root with Git Bash.

```sh
p=research/experiments/EXP-0063
d=local/evidence/EXP-0063
./invenv.sh --with pillow==13.0.0 python -u "$p/capture.py" 0 > "$d/ryu-run.log"
./invenv.sh --with pillow==13.0.0 python "$p/stills.py"
./invenv.sh --with pillow==13.0.0 python "$p/stills.py" 0
```

Since [EXP-0072](../EXP-0072/README.md) both scripts take another evidence
folder from `ENDINGS_EVIDENCE` and load any `mednafen_saturn_libretro.*`
in it; two picks (Rose 01, Adon 02) moved there, so a rebuild no longer
gives the zip hash below.

Capture accepts one or more decimal IDs (0–17). The first run boots
Arcade, forces time-over wins by setting both CPU life words at
`0604F9E0` to `0001` and the timer at `0604F3CD` to `01`, once per
round. It temporarily replaces `892A` with `0009` at `06020460` in RAM,
allowing the post-win branch to reach the stock ending setup after the
first match. At mode 5 it saves the core-specific checkpoint
`clear.state` (6,323,164 bytes, SHA-256
`38759478d9edb048959fb0df88b9822f277ad35ef8e526dde5d666022dea5e15`).
Each replay changes the winning ID byte at `0604F3F4` from `00` to the
requested ID. The script reads live core memory for dispatch and timing.
Screenshots come from the video callback. Disc bytes are untouched.

## Results

A completed capture has an `end` line with mode 5 substate 4 in the
run log (`batch1` covers 0–5, `batch2` covers 6–9 and 11–12, `round`
covers 10, `batch3` covers 13–17). All 18 distinct stock endings
(`00`–`11`) reached credits (`01000500040000000000`). The other fighter
forms reuse the stock script and pack pairs. The project-added Cammy
ending was outside this pass.

All 18 per-ending lossless exact-pixel variant archives were exported
to `build/endings/variants/` (unique upper-display `352x160` RGB frames
with frame-to-file manifests):

- `00-Ryu` (1,709), `01-Ken` (118), `02-Akuma` (517), `03-Charlie` (263),
  `04-Chun-Li` (194), `05-Adon` (308), `06-Sodom` (472), `07-Guy` (140),
  `08-Birdie` (260), `09-Rose` (505), `0A-M. Bison` (351), `0B-Sagat` (91),
  `0C-Dan` (86), `0D-Sakura` (1,950), `0E-Rolento` (232), `0F-Dhalsim` (143),
  `10-Zangief` (1,174), `11-Gen` (109).

All 18 endings were visually reviewed for scene completeness and exact
picture-window crop boundaries and added to `PICKS` in `stills.py`.
Every scene starts at `y=24` and is horizontally centered except Rose's
three `160x112` tarot-card panels (`t=1933`, `2339`, `2563`), which sit
2 pixels right of center at `left=98` (`stills.py` supports an optional
4th tuple element for explicit `left`).

The rebuilt local `build/endings/ending-stills.zip` (1,682,580 bytes,
SHA-256 `3262b133b3c07603fd10278affbb75a4e82bde5890f77098935fbdce22b6ab8d`)
contains all 86 curated picture crops across the 18 endings, the
`overview.png` contact sheet (`1184x4336`), and `index.csv` with
geometry, byte counts, colour counts, and SHA-256 values. Generated
files and source captures stay ignored by Git.
