# EXP-0132 — Linn's whole sheet, thrown poses and costumes

Task: LIN-006
Status: DONE
Confidence: CONFIRMED in Mednafen for the throws and costumes below; the whole sheet was
reviewed as pictures

## Question

Has every pose of Chun-Li's file a clean picture of Linn, also while others throw her, and do
six costumes work with her weapons?

## Answer

Yes. All 327 frame entries draw something but the 19 that are empty by design; they are 165
different pictures. [contact.py](contact.py) draws them all from the finished file, and ten of
them in each costume, to `build/EXP-0132/`. I looked through both sheets and found no missing
or garbled one. Every pose is one of the arcade's own frames, turned, flipped or bent where
needed, so nothing had to be drawn by hand.

**Thrown.** Chun-Li's array of poses for being thrown has 35 records (Z+`0xC61C`, pointers at
`0xCDE8` and `0xCEA8`), not the 74 of the plan, which are Cammy's (D-084). Each has a picture.
Both throws, with HP and with HK, by each of these as P1 against Linn as P2:

| By | Life lost, HP and HK |
|---|---|
| Ryu, Chun-Li | 17 and 17, 15 and 12 |
| Zangief, Rose | 18 and a hold of many bites, 13 and 14 |
| Dan, Bison | 15 and 13, 17 and 7 |
| Alpha Cammy | 16 and 16 |

In all 14 she stays in the other's hands, lands, and gets up; Rose's shock has its flashing
colours.

**Costumes.** `+0xCC` picks one of six rows, which `paint` in
[linn.py](../EXP-0129/linn.py) copies over the body's row as a round is set up. Pens 7 to 10
of the arcade's are the cloth and 11 to 14 the armour; skin and hair stay.

| Button | `+0xCC` | Cloth, armour |
|---|---|---|
| X | 0 | Orange, steel blue: the arcade's |
| A | 1 | Cobalt, silver |
| Y | 2 | Olive, khaki |
| B | 3 | Crimson, gold |
| Z | 4 | Black, cyan |
| C | 5 | Grey and red, after the second guest on Ken's stage |

Each was set in the debugger and played as P2: stand, standing HP with its arc, and the
strongest pistol. Arc, flash and bolt have the same colours in all six.

## Not covered

- Which guest on Ken's stage is Linn is still open; `C` takes the colours of frames `2E`–`36`.
- Costumes picked with the buttons on the select screen (LIN-008).
- Throws by the other fighters, and Linn thrown as P1 by any but Linn (EXP-0131).

## Reproduction

```bash
./invenv.sh python research/experiments/EXP-0132/contact.py local/evidence/EXP-0127/disc \
    local/references/arcade/avsp.zip build/EXP-0132
export QA=EXP-0132 GOLD_IMAGE=build/EXP-0131/s12 GOLD_CART=extram4
bash research/experiments/EXP-0093/start.sh r2
R=local/evidence/EXP-0132/r2
./invenv.sh python research/experiments/EXP-0093/play.py $R menu
ID1=10 bash research/experiments/EXP-0129/versus.sh $R t10 00 02
./invenv.sh python research/experiments/EXP-0129/strip.py $R t10 build/EXP-0132/thr-10z.png \
    6 6 right:78 right+z:6 -:174
COLOUR2=2 bash research/experiments/EXP-0129/versus.sh $R c2 00 02
./invenv.sh python research/experiments/EXP-0129/strip.py $R c2 build/EXP-0132/col-2.png \
    7 6 -:7 2z:14 -:14 2down:4 2down+2left:3 2left+2z:4 -:21
```

Files are in [evidence.tsv](evidence.tsv).
