# EXP-0147 — Linn's own ending tune

Task: LIN-012
Status: DONE
Confidence: CONFIRMED in Mednafen, 4 MiB; not heard on a console

## Question

Can Linn's ending have a tune of its own, *Across the Gate*, in time with its pictures, while
every other ending keeps its music?

## Answer

Yes. `--linn-ending-wav PATH` in the builder adds the recording as `S400.MUS`
([ending_tune.py](ending_tune.py)). Without the option the disc is the one of EXP-0146, byte for
byte.

**The cue.** The game refuses a cue above `3C` and all up to it are taken (D-171). Her ending asks
for `20`, the first tune of Ryu's: one file, played once. As her ending loads, the literal at
`0x0601A868` is sent to her code in `LINS.Z`, which names file `40` for `20`. The next cue is the
staff roll's `3A`; it puts the literal back.

**The recording.** 48 kHz stereo PCM16, brought to 32 kHz, right side first (D-170), whole blocks,
no gain: at -16.0 LKFS it is between the stock endings (-11.9 to -20.0) and near the staff roll
that follows (-17.0).

**Keeping time.** The tune starts with the first picture, but the game takes about 20 frames to
change a picture. So the second picture came 0.35 s after its place in the tune and the fourth
1.05 s. With the option, the last message of the first three pictures is 20 frames shorter.

## The tune

Composed for this ending; the tune and all its code are in
[assets/linn_ending/music](../../../assets/linn_ending/music/README.md). Every note is written in
`compose_candidates.py`, and only the key and tempo look to the staff roll. macOS's
`gs_instruments.dls` plays it. `across_the_gate.wav`, 9,600,044 bytes, SHA-256
`ae763d04cc05e8fde2d3163e734850b98f03b0c33aa8b130e96997345ab2b3b5`.
Since [EXP-0149](../EXP-0149/README.md) the file is another recording of the same notes; this one is
in commit `8eace10`.

## Changes to the game

| Where | Was | Now |
|---|---|---|
| `LINS.Z`, the cue her ending asks for | `22`, Ken's | `20` |
| `0.BIN` `0x0601A868`, in Work RAM, from her ending to the staff roll | `0600BD00` | her code |
| `LINS.Z`, last message of pictures 1 to 3 | 210, 240, 180 frames | 190, 220, 160 |
| Disc | 457 files | 458 of at most 460 |

## Result

Mednafen 1.32.1, volume 0, sound recorded. One Arcade fight is won with the count of wins set to
the last, so the ending follows.

| Check | Result |
|---|---|
| Files named, Linn as P1 and as P2 | `S400`, then `S3A0` and `S3A1` |
| Files named, Chun-Li | `S270`, `S271`, then `S3A0`, `S3A1` |
| Files named, Ryu | `S200`, `S210`, `S211`, then `S3B0`, `S3B1` |
| The literal after her ending | `0600BD00` on both sides |
| The recording against `S400.MUS`, both sides | fit 0.93 to 0.99, sides not crossed, -1.55 dB as for every tune |
| Ryu's against `S200.MUS` | 0.95 to 0.96, -1.56 dB |
| Pictures against the tune | changes at 7.97, 15.00 and 34.55 s for 8.0, 15.0 and 34.5; flashes brightest at 8.78 and 9.18 s for 8.82 and 9.20 (looks 0.05 s apart). Before: 8.33, 15.65, 35.55 |
| The end | the game fades each ending's tune; hers is gone 2 s after 47 s, on its last chord |
| `--linn off` | Track 1 is `36a838da…7a1b`, as before |
| No `--linn-ending-wav` | Track 1 is `0d18e5a7…98e1`, as EXP-0146's |

## Not covered

- A console: row B9 of the [sheet](../EXP-0136/sheet.md).
- A full course with this disc. EXP-0146 played two on the same code but for the change here.

## Reproduction

```bash
QA=EXP-0147 bash research/experiments/EXP-0129/build.sh t2 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
    --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
export QA=EXP-0147 GOLD_IMAGE=build/EXP-0147/t2 GOLD_SOUNDRECORD=$PWD/local/evidence/EXP-0147/s1.wav
bash research/experiments/EXP-0093/start.sh s1
R=local/evidence/EXP-0147/s1
./invenv.sh python research/experiments/EXP-0093/play.py $R menu
./invenv.sh python research/experiments/EXP-0147/ending.py $R 1 y   # or sync.py $R
./invenv.sh python research/experiments/EXP-0147/heard.py $R.wav S400.MUS 0 8 24 40
```

Files are in [evidence.tsv](evidence.tsv).
