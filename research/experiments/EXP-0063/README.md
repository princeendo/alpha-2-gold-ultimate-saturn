# EXP-0063 — Arcade ending stills

Task: ART-001
Status: IN_PROGRESS
Confidence: SUPPORTED for the captures listed below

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

## Handoff

A completed capture has an `end` line with mode 5 substate 4 in the
run log. At packaging, IDs 00, 01, 02, 06, 07, 08, 0A, 0D, 0E and 0F
had reached credits. Check existing batch logs for additional coverage
and use a fresh output directory for any partial replay before export.
The other fighter forms reuse the stock script and pack pairs. The
project-added Cammy ending was outside this pass.

The local `build/endings/ending-stills.zip` contains 19 selected
picture crops from IDs 00, 06, 0A and 0D, a contact sheet, and a CSV
with geometry and SHA-256 values. Numeric arguments export per-ending
archives of exact unique upper-display RGB frames. These archives
include motion and transition states and have frame-to-file manifests.
Complete the curated scene pass by adding reviewed artwork windows to
`PICKS`. Scene completeness and the crop boundaries require visual
review. Generated files and source captures stay ignored by Git.
