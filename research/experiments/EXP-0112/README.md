# EXP-0112 — A ninth Mode Select row for the gallery

Task: GAL-001
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the checks below.

## Question

Can Mode Select open the gallery of [EXP-0111](../EXP-0111/README.md) by a ninth row
(Colin's choice, 2026-12-25), with every other row still working?

## Change

`--gallery` with `--dramatic` in [build_combined.py](../EXP-0027/build_combined.py). The
row's own parts are in [gallery.py](../EXP-0111/gallery.py), `menu_edits`; its places in the
menu's tables are in [dramatic.py](../EXP-0093/dramatic.py), `resident`. In `0.BIN`:

| Place | Before | After | Purpose |
|---|---|---|---|
| `0x0604CC64`, 28 bytes | the stock table of what the rows start, unused since EXP-0093 | `4F22D303430BE408D402D203422B4F26` and three addresses | Loads program 8, the viewer, and starts it, as OPTION's row does with 7 |
| `0x0604CC84`, 14 bytes | ` MODE SELECT@` | `GALLERY@` | The row's text |
| `0x0604CCEC`, 8 bytes | `0009 0001 0008 0001` | `000F 0013 000A 0001` | Its place and colour |
| `0x06027F2E` | `E508` | `E509` | The last row |
| Line numbers of six rows | 4 to 19 | 1 to 16 | They move up by one row |

**No heading.** The letters fill two lines of the screen's 28 and the rows are three
lines apart. The heading and nine rows need 29 lines even so, and rows two lines apart
would touch. So "MODE SELECT" is gone, and the spacing is as it was.

**EXIT still leads to the title screen**, as in Capcom's viewer. Run `b1` sent it to Mode
Select's own task instead, as OPTION does, and the game stopped on NOW LOADING. The likely
reason is that the viewer's pictures replace the menu's graphics, which the title loads.

## Result

Mednafen, `-sound.volume 0`, Track 1
`eea36dec98737f5c26756b2e0851a4199194c689be85f5d35f3a2d9ad1b75338`.

| Check | Run | Result |
|---|---|---|
| Cursor | `ng` | Nine steps down come back to ARCADE MODE; one up from there is BACKUP. |
| GALLERY | `ng` | Shows picture 1, then 2. EXIT leads to the title, then Mode Select. |
| ARCADE, TRAINING, SURVIVAL, AKUMA | `n1a`, `n3`, `n4`, `n5` | Each opens its own select screen. |
| VERSUS | `v1` | Opens its own select screen. |
| DRAMATIC BATTLE | `n6` | Ryu and Ken reach the fight. |
| OPTION | `v1` | Opens. Start leads back to Mode Select with the cursor on OPTION, and the gallery opens from there. |
| BACKUP | `n9` | Opens. |
| No cartridge | `c0` | The cursor passes over DRAMATIC NEEDS 4MB both ways, and GALLERY opens. |
| Without `--gallery` | build | Track 1 is that of the 0.7.1 test disc, byte for byte. |

`n2` waited for a state that Versus does not enter. `c0` ended on a script error after its
last picture. `n1` stopped after the menu's save state: the script read the last row
chosen as if it were the cursor.

## Not covered

- A physical Saturn, 1 MiB cartridges, and a second pad in the menu.
- The menu's code has no byte left before its limit, `0x0600B768`.

## Reproduction

As [EXP-0111](../EXP-0111/README.md#reproduction), into `build/EXP-0112/a`.
[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
