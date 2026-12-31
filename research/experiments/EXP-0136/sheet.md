# Linn on a Saturn: test sheet (LIN-010)

For Colin, with a Saturn, a Satiator or other way to start a copy, a **4 MiB** cartridge, a
1 MiB one if there is one, and two pads. Every expected result was seen in Mednafen 1.32.1
([README](README.md), [EXP-0146](../EXP-0146/README.md), [EXP-0147](../EXP-0147/README.md), [EXP-0148](../EXP-0148/README.md), [EXP-0150](../EXP-0150/README.md), [EXP-0151](../EXP-0151/README.md), [EXP-0152](../EXP-0152/README.md), [EXP-0153](../EXP-0153/README.md), [EXP-0155](../EXP-0155/README.md)). This build has not been seen on a
console. Work from top to bottom; about
45 minutes. A phone video with sound helps a lot.

## The disc

Folder `build/EXP-0155/SFA2G-DRA-037/`: copy it to the card as it is, then compare with
`SHA256SUMS`. It holds arcade graphics and sound from your own files, so keep it private.

| File | Bytes | SHA-256 |
|---|---:|---|
| `… (Track 1).bin` | 519,060,528 | `e57a6ee21866e9c6be3fd307275b5b65197277c2fc3873b4ddd34a850021d61d` |
| `… (Track 2).bin` | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| `….cue` | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |

It replaces `SFA2G-LIN-010` and `SFA2G-LIN-010-R2`, which can reset in Akuma Mode, and
`SFA2G-LIN-011`, which has Ken's tune in her ending. Rows you have done on those need no second run, except the ones marked **new**.

| Setup | |
|---|---|
| Date, console and region | |
| Loader and firmware | |
| Cartridge, and its 1M/4M switch | |
| Recording: where | |

## Choosing her

On **Chun-Li's** square press **Start three times**. The name turns to `LINN`.

## Her moves (facing right)

| Move | Input |
|---|---|
| Quick-Draw Shot | forward + HP, not close |
| Pulse Pistol · Anti-Air Pulse Shot | `QCF` + P · `DP` + P |
| Senkuu Zan · Ground Cyclone · Flying Knee | `QCB` + P · `QCB` + K · `QCF` + K |
| Pulse Barrage · Hyper Senkuu Zan · Cyber Rush | `QCF` twice + P · `QCB` twice + P · `QCF` twice + K |

## A. Without 4 MiB

| # | Do | Expect | Result |
|---|---|---|---|
| A1 | No cartridge: Arcade, Chun-Li, Start three times | Chun-Li's own versions only, no Linn | |
| A2 | Win one fight as Chun-Li | as always | |
| A3 | 1 MiB, if there is one: as A1 | as A1 | |

## B. With 4 MiB

| # | Do | Expect | Result |
|---|---|---|---|
| B1 | Arcade: choose Linn | portrait, small figure and `LINN`, no broken tiles; about as fast as for others | |
| B2 | First fight | VS picture, face and `LINN` by the bar; no flicker or wrong tiles as she moves | |
| B3 | Each move above, all three strengths | right pictures and sounds, her own voice. **New:** *Pulse Pistol* fires 1, 2, 2; all shots weaker and slower; forward + HP costs nothing when blocked | |
| B4 | A super against a jumping opponent | no slowdown beyond Chun-Li's supers, nothing missing | |
| B5 | Her stage, two minutes | her music from both sides, and it goes round without a gap | |
| B6 | Lose, then continue | dim figure in her colours; the roster opens on her. **New:** her own cry as you press Start | |
| B7 | **New:** Rival (Charlie) under standard rules: 5 super-combo KOs, no round lost, no continue | Charlie inserts after the 5th super-KO round with his 5-line talk and Linn's new cropped roster D portrait (matching her costume). Without 5 super KOs he does not appear; fight 7 is Ryu | |
| B8 | Fight 8 (or final) | Bison, after his 5-line talk with Linn's cropped roster D portrait (or Shin Akuma first, if you earn him) | |
| B9 | Win | four pictures, twelve messages, two flashes in the second picture, credits, ranking, title. **New:** her own tune, with a hit on each flash of the sword, and Linn in the ranking | |
| B10 | Arcade again on pad 2 alone, first fight | the same on the right side | |
| B11 | Versus: Linn and Linn (**new:** her own row `LINN`, under `CAMMY`; Up once from Ryu), all moves | two colours, right names, no fault; her wins count on her row, not on Chun-Li's | |
| B11b | Versus, no cartridge: the list | ends with `CAMMY`, no `LINN` | |
| B12 | Versus: Linn and Chun-Li, both shoot at once, many times | each her own shots and voice, no fault | |
| B13 | Versus: Linn and Dhalsim, shots against fire | no fault | |
| B14 | **New:** Dramatic Battle: Ryu with Linn, **and** Linn with Alpha/Classic Cammy (also Classic Cammy P1 + Linn partner), two fights | `LINN` and `RYU` / `CAMMY` by the bar, no reset; 2P select name stays `CAMMY` until transition; Linn's HUD face points right toward the timer; partner Cammy wears the chosen button colour (`X` blue, `A` green for Alpha; `X` green+red beret, `A` white+pink beret for Classic) and recovers cleanly after fire; Linn fills the super meter, and Classic Cammy + Linn shows the shared meter | |
| B15 | Training, Survival: one fight each | she is there as in B2 | |
| B16 | **New:** Akuma Mode, five fights or ten minutes, many shots on both sides | no reset | |
| B17 | **New:** win a few fights | her own quote each time, four in all | |
| B18 | **New:** watch her stand still | a thin dark edge; chest and hips breathe, feet still | |
| B19 | Gallery from the option or menu as before, then Arcade as Classic Cammy | as in 0.7.9 | |

If it stops, resets or shows garbage: which case, what was on the screen, what you pressed,
and whether it happens again. Please don't go on without a power cycle.

Known, no need to report: after the console was switched off, a saved ranking shows Chun-Li
until a select screen has loaded.
