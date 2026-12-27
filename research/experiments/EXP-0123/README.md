# EXP-0123 — "Ultimate" on the title screen

Task: ULT-001
Status: mock-ups made on 2026-12-26. Colin chose C on 2026-12-27, built in
[EXP-0124](../EXP-0124/README.md), which also answers the open points below.
Confidence: CONFIRMED for where the badge is; the mock-ups are pictures only.

## Where "GOLD" is

It is on the title twice, one over the other (checkpoints of the 0.7.6 image; the title is
stock in it):

| Copy | Tiles | Placed by |
|---|---|---|
| 20 sprites of 16×16 (VDP1) | `OPENING.BIN+0xBEC00`, 19 tiles, 0x980 bytes, in work RAM at `0x002CCC00`, in VDP1 RAM at `0x11C00`; one more borrowed from other art (VDP1 RAM `0xCA80`) | command list at VDP1 RAM `0x2A0`; palettes 0x769 to 0x76F |
| 57 background tiles of 8×8 (VDP2) | in `OPENING.BIN+0x51400`, in VDP2 RAM from `0x70A00` (corrected in EXP-0124); names 0x3850 to 0x3890 with palettes 0x11 to 0x15 | names in VDP2 RAM `0xB400` to `0xBC00` |

- Blanking either copy alone leaves "GOLD" on the screen; blanking both removes it.
- The background tiles also hold the parts of the circle and of the "2" around the badge. What
  the badge covers is not on this screen, so ULT-001 was wrong that nothing is lost.
- There is no slam-in. The whole logo appears at once, after the flashes, over Akuma and over
  the sky.

So the change needs new sprites, new background tiles, and a rebuilt piece of circle and "2".

## The mock-ups

[title.py](title.py) photographs the title with and without the badge. [plates.py](plates.py)
rebuilds what it covered: the rim from ellipses fitted to the left side, the "2" by running its
bars on to the right. All other pixels are stock. [badge.py](badge.py) draws "ULTIMATE" from
outlines in the file, in colours of the stock badge's palette 0x76F, with its white-to-orange
bands, edges and purple shadow. The letters are all new; the stock "L" is not reused.

| Option | Box on the screen | 16×16 tiles (stock: 20) |
|---|---|---|
| A: larger, about as steep as "GOLD" | 172–330, 116–204 | 32 |
| B: steeper | 184–330, 105–205 | 29 |
| C: smaller and flatter, least over the copyright lines | 182–322, 129–196 | 25 |

## Not known yet

- Room for the extra sprites, tiles and names, and what writes the command list.
- The look on a television, whose edge may hide some of the right side.

## Reproduction

```sh
export QA=EXP-0123 GOLD_IMAGE=build/EXP-0122/release
bash research/experiments/EXP-0093/start.sh title
# save t11.mc0 at the CAPCOM screen, about frame 2022
R=local/evidence/EXP-0123
./invenv.sh python research/experiments/EXP-0123/title.py $R/title
uv run --no-project --with pillow python research/experiments/EXP-0123/plates.py $R/title $R
uv run --no-project --with pillow python research/experiments/EXP-0123/badge.py $R
```

[evidence.tsv](evidence.tsv) lists the pictures. They stay local.
