# EXP-0168 — A public disc that hides Linn

Task: LIN-021, step 1 of the [Linn add-on plan](../../../docs/superpowers/plans/2027-01-01-linn-addon.md)
Status: DONE in Mednafen. Not yet run on a physical Saturn.
Confidence: CONFIRMED in Mednafen for the cases below

## Question

Can a disc with empty files at the places of Linn's four be played in every mode, with
nothing of *AvP* on it and no way to pick her?

## Change

[empty.py](empty.py) makes `LINN.Z`, `LINS.Z`, `S3F0.MUS` and `S3F1.MUS` at their full
sizes. In the two packs each call from the game returns at once.

| Where | Was | Now |
|---|---|---|
| Byte 4 of both packs, and the game's two constants | CRC-32 of the pack | CRC-32 of its name and the release's label, so an empty and a filled pack have one number |
| `LINS.Z` `0x22700017` | code | 1 when filled, 0 when empty |
| `LINN.Z` `0x22600017` | code | 1 when her theme is on the disc. The code for the theme is always there |
| `choose.py`, third Start on Chun-Li | gives Linn with 4 MiB | also wants the filled byte, or goes on to Chun-Li |

The Versus row, the name call and the screens need no check of their own: code in `LINS.Z`
installs them, and the empty one installs nothing.

The select screen loads `LINS.Z` before the pad can choose, so the byte is there to read.
Without 4 MiB it is not read.

## Builds

`build_combined.py` has `--linn empty`, which refuses `--avsp-rom` and `--linn-wav`, and
`--linn-label`. Options otherwise as [EXP-0167](../EXP-0167/README.md); label `dev`.

| Disc | Track 1 SHA-256 |
|---|---|
| public (`--linn empty`) | `4d1158d8d2d76fa069f29f4dfbef91a813c00f2b544fc4a3028892191e9418af` |
| full (`--linn on`) | `dd1a8e84ca741776f8d31b8b7fbf33572601a7161bc8ae6fd6af4dfbae0445f0` |

Both are 519,114,624 bytes. They differ in 8,238 sectors, all inside the four files. An
audit hook on Python's `open` showed that the public build opened no file of the arcade
set or of the theme's recording.

## Checks

Mednafen 1.32.1 with EXP-0089's instrumentation, muted, off-screen. Results are in
[evidence.tsv](evidence.tsv).

```sh
export QA=EXP-0168 GOLD_IMAGE=build/EXP-0168/public GOLD_CART=extram4
bash research/experiments/EXP-0093/start.sh RUN
R=local/evidence/EXP-0168/RUN
./invenv.sh python research/experiments/EXP-0093/play.py $R menu
PYTHONPATH=. ./invenv.sh python research/experiments/EXP-0168/verify.py $R teamup
./invenv.sh python research/experiments/EXP-0134/roster.py $R 1
./invenv.sh python research/experiments/EXP-0150/list.py $R
```

Add `2` after the mode for the full disc.

The first two runs of the score table stopped before it was drawn and proved nothing: the
table comes only after a score that enters it. The check now makes room for one.

## Found on the way (LIN-026)

On the full disc, Linn's and Chun-Li's small faces in the score table can change places.
`screens.py` takes an object's `+102` as its row in the table. It is the place in the list
as drawn, where the player's row is moved to the top, so it is right only when the player
came first. That code is unchanged here, and the public disc does not run it.

## Not covered

- A physical Saturn.
- *With Linn but without the theme* was a build without the two music files, not the
  add-on tool's disc, which has them empty.
