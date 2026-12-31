# EXP-0149 — Linn's ending tune with openly licensed instruments

Task: LIN-014
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1, 4 MiB; not heard on a console

## Question

Can *Across the Gate* be played with openly licensed instruments, and still keep time with the
ending?

## Answer

Yes. Colin heard three recordings of the same notes at the same loudness: macOS's instruments,
MuseScore_General 0.2 and GeneralUser GS 2.0.3, and chose GeneralUser GS (2026-12-31). How it is
made, its licence and the others' hashes are in the tune's
[README](../../../assets/linn_ending/music/README.md).

Against the first recording it is a little darker, and its last 15 s are about 2 dB quieter.

## Change

`S400.MUS` only: Track 1 differs from EXP-0148's in that file's sectors (212745 to 215872) and in
no other. The code of EXP-0147 is unchanged.

## Checks

| Check | Result |
|---|---|
| Renders | the same bytes twice; the first version still renders as `ae763d04…b3b5` |
| Length and loudness | 50.0 s, -16.0 LKFS |
| Files named, Linn as P1 and as P2 | `S400`, then `S3A0` and `S3A1`; the literal is back at `0600BD00` |
| The recording against `S400.MUS`, both sides | fit 0.94 to 0.99, sides not crossed, -1.55 dB as for every tune |
| Pictures against the tune | changes at 7.95, 14.98 and 34.53 s; flashes brightest at 8.76 and 9.16 s for hits at 8.82 and 9.20 (looks 0.05 s apart) |

No full Arcade course on this disc.

## Reproduction

As in [EXP-0147](../EXP-0147/README.md), with `QA=EXP-0149`. Files are in
[evidence.tsv](evidence.tsv).
