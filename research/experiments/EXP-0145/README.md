# EXP-0145 — Gen's and Cammy's arcade themes the right way round

Task: BGM-004
Status: DONE
Confidence: CONFIRMED in Mednafen, Versus, 4 MiB; not heard on a console

## Question

The game plays the first channel of a `.MUS` file on the right (D-170), and the arcade
themes of Gen and Cammy were written left first. Does writing them right first put both
sides where the arcade has them, and change nothing else?

## Answer

Yes. Both calls of `render` for them in [build_combined.py](../EXP-0027/build_combined.py)
now have `right_first=True`, as Linn's had. This changes the hash of every disc the builder
makes, also with `--linn off`.

| Build | Track 1 before | Track 1 now |
|---|---|---|
| Options of 0.7.9 (`--linn off`) | `2797e917…48f5` | `36a838da5386631ef7805b3667b33b7e35db16c1b05c4d1fe6fb0bfadc857a1b` |
| Linn on, as EXP-0135 `a9` | `de139241…6cb4` | `4ead0ebdfa23a90f931fcaa3a9c5f9517ebccde90623162656e7abc2b8dbab96` |
| Linn on, with Cammy's theme | `a6bfdb80…9b43` | `abbc02219e62f48ac4f09ac56a45e2a585576d15fbf745b939e76a9fce35d243` |

0.7.9 has no Cammy theme: that needs `--cammy-wav`. So in the 0.7.9 options only Gen's changes.

## Files

| File | Bytes | SHA-256 before | SHA-256 now |
|---|---|---|---|
| `S3D0.MUS` | 491,520 | `4ddc2472…ae8c` | `688463abea127f2f72d7d0c2fb72e1ee4027584157c9f1e2870537cad330c5f4` |
| `S3D1.MUS` | 6,463,488 | `0a218c5a…a4d2` | `86b70f41cde22c68b264383a9ee07d6da36221adc74913160647f62454b6d5e0` |
| `S3E0.MUS` | 1,040,384 | `973475d4…7736` | `023b6ddb477ae4cdae2b678201283bfa41b88bc41c7e1a49cba49e76c63a82a6` |
| `S3E1.MUS` | 8,658,944 | `1c1c7e6c…05c5` | `09102655d40ed6b14f9f80834c4ea006e80b8ad2743dbe85287d95e29d6ec61a` |

- Each new file is the old one with its two channels exchanged, sample for sample, so the
  length, loop, gain and limiter are as before.
- All other files on the disc are the same: 451 of 453 with the options of 0.7.9, 455 of 459
  with all themes.
- The raw tracks differ only in the sectors of these files: 3,396 from LBA 201116, and
  8,132 from LBA 201568.

## In the game

Mednafen 1.32.1, sound on, volume 0, an isolated profile for each run. Ryu against Gen on
Gen's stage and against Cammy on Ryu's, GEN MUSIC on ARCADE, 45 s of a fight, on the disc
with all themes before and after the change. The game asked for `S3D0`/`S3D1` and
`S3E0`/`S3E1`.

[sides.py](sides.py) compares the recording of the game with the arcade's own:

| Theme | Game side | Before: arcade left / right | Now: arcade left / right |
|---|---|---|---|
| Gen | left | 0.406 / **0.886** | **0.843** / 0.441 |
| Gen | right | **0.842** / 0.441 | 0.405 / **0.886** |
| Cammy | left | 0.448 / **0.984** | **0.988** / 0.439 |
| Cammy | right | **0.989** / 0.439 | 0.448 / **0.982** |

EXP-0133's `level.py` compares it with the file on the disc:

| Theme | File | Game's gain, before and now | Left fits channel 1 | Right fits channel 0 |
|---|---|---|---|---|
| Gen | −12.59 LKFS | −1.60 to −1.68 dB in both | 0.987 | 0.986 |
| Cammy | −13.58 LKFS | −1.65 to −1.81 dB in both | 0.990 | 0.984 |

The gain is the same to 0.01 dB in every excerpt before and after, and near the 1.66 dB of
EXP-0133. The highest sample is 28,321 of 32,767.

## Earlier releases

[release.sh](../EXP-0036/release.sh) can no longer build 0.1.0, 0.2.0, 0.3.0 and 0.7.9 from
here, as all have Gen's old files. With only the old order put back, this code still made all
four targets, so commit `6796454` or earlier does. Nothing published was changed.

## Not covered

- A console.
- The loop's seam and the cartridges other than 4 MiB: not run again, as only the order of
  the channels changed.
- `build/EXP-0136/SFA2G-LIN-010`, the disc for the physical test of LIN-010, was made before
  this. Gen's theme is mirrored on it.

## Reproduction

`before` is commit `6796454`. `ALPHA2_TRACK1` is needed as for EXP-0129.

```bash
R=local/evidence/EXP-0145
bash research/experiments/EXP-0057/sweep.sh $PWD/$R/cammy 100 1C
export QA=EXP-0145
bash research/experiments/EXP-0129/build.sh after --cammy-wav $R/cammy/1C/run.wav \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav
bash research/experiments/EXP-0129/build.sh off --linn off
bash research/experiments/EXP-0129/build.sh on --linn-wav local/evidence/EXP-0133/cue-a/run.wav
./invenv.sh python -m tools.disc.iso9660 \
    "build/EXP-0145/after/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
    --extract build/EXP-0145/files-after > build/EXP-0145/files-after.json
bash research/experiments/EXP-0145/capture.sh after gen 11 12
bash research/experiments/EXP-0145/capture.sh after cammy 1E 01
np="./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python"
$np research/experiments/EXP-0133/level.py $R/after-gen.wav build/EXP-0145/files-after S3D0 S3D1
$np research/experiments/EXP-0133/level.py $R/after-cammy.wav build/EXP-0145/files-after S3E0 S3E1
$np research/experiments/EXP-0145/sides.py $R/after-gen.wav \
    local/evidence/EXP-0005/final-isolated/run.wav gen
$np research/experiments/EXP-0145/sides.py $R/after-cammy.wav $R/cammy/1C/run.wav cammy
```

Files are in [evidence.tsv](evidence.tsv).
