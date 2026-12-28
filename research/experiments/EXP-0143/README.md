# EXP-0143 — A second cursor to pick the partner

Task: DRA-032
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the checks below.

Colin found it unclear on a console that P1's fighter had been picked: the same cursor stayed
on the same picture in the same colours. They suggested a second cursor for the partner.

## How it was

Since [EXP-0101](../EXP-0101/README.md) P1's cursor picked twice, and the first pick was only
remembered. Nothing on the screen changed but the words PICK PARTNER.

## Change

The stock screen has all it needs for a second player. In
[dramatic.py](../EXP-0093/dramatic.py), `choosing`:

1. P1 picks as in the stock game: the fighter poses, the cursor blinks and stays.
2. P2 is marked as joined (`G+7` = 3). The game shows its 2P cursor and the partner's
   portrait, figure and name on the right. Pad 1's two longs of buttons are copied to pad
   2's, so P1 moves it.
3. At the second pick the partner is stored and P2 is taken out again. P1's menus of style and
   speed follow.

| Where | Stock | Now |
|---|---|---|
| `0x06082790` | `0x0606808E`, a cursor may pick | `roster` |
| `0x06082794` | `0x060682A4`, a cursor has picked | `picked` |
| `0x06082E84` | `0x060694F8`, "VS" waits for two players | `versus`, which hides it |
| `0x06082770` | `0x06067F18` | stock again |

Outside Dramatic Battle each goes on to the stock routine. The code in work RAM takes fewer
bytes than before.

## Faults found and fixed on the way

The first builds froze as the screen ended, with some pairs (Adon and Gen, Ken and Ryu) and
not with others (Ryu and Adon). The drawing chip never finished, because its list led back
into itself.

- P2's bit in `G+0x1B` was cleared in the frame of the pick. The partner's figure waits for
  that bit to pose and to leave with the screen, so it stayed. It is now cleared a frame later.
- P2's cursor stayed too. Set back to its first step by hand, it was still marked as drawn,
  and that alone froze the game. It now goes to step 2, where the game frees it.

- Copying all three longs of pad 1 left pad 2 dead for good, so a second player could not
  take the partner over. The first long says what is plugged in. A control in EXP-0142 that
  no input reached showed it; the unit test now holds that long still.

The object pool had no double entries; that idea was rejected.

## Result

Mednafen, 4 MiB, `-sound.volume 0`. The final build is `nine`, Track 1
`2797e917b5f1211177b2098599b789bcf10d0b4d35abc548909bfaba401348f5`. `six` and `seven` have the same
select screen but leave pad 2 dead afterwards.

| Check | Build | Result |
|---|---|---|
| Adon and Gen, Ken and Ryu, Ken and Ken | `nine` | A match begins; the first two froze before |
| Birdie and Sakura, Rose and Adon, Ryu and Adon, classic Cammy and Cammy | `six`, `seven` | A match begins |
| Pad 2 takes the partner over in the fight | `eight`, `nine` | It does; in `seven` it did not |
| Lose, continue, pick Adon and Rose | `seven`, `nine` | They fight on |
| Training, Arcade | `seven` | As in stock; "VS" is there in Training |
| A mode for two pads | `seven`, `nine` | A match begins, each pad with its cursor |
| A course with Ken and Evil Ryu, each fight won with help from the debugger | `seven` | Nine fights to the end, the first one's opponent set by hand; 277 to 299 game loops in 300 frames |

New unit tests cover the two picks, the freed cursor and the other modes.

## Limits

- The colours shown for the partner are P2's of that screen. In the fight the game still
  chooses them: Cammy with Cammy shows blue, and fights in pink.
- There is no way back from the second pick to the first, as before.

## Reproduction

The build is as in [EXP-0137](../EXP-0137/README.md#reproduction). The scripts are in the
evidence folder: `sel.py` takes pictures of the picks, `prs.py` tries pairs, `cont7.py` a
continue, `oth.py` other modes, `crs.py` a course, `fr.py` prints the draw list and `pool.py`
the objects by frame. [evidence.tsv](evidence.tsv) lists the files. They stay local.
