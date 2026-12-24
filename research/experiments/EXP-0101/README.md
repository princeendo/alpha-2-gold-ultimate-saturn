# EXP-0101 — Can P1 choose Dramatic Battle's partner on the select screen?

Task: DRA-010
Status: DONE (a build option; not in any release)
Confidence: CONFIRMED in Mednafen for the runs below. Not run on a console.

## Question

[EXP-0098](../EXP-0098/README.md) fixes the partner when the disc is built. Can player 1
pick one instead, on the stock select screen?

## Finding

The select screen runs P1's cursor through a table of routines at `0x06082790`. The first,
`0x0606808E`, moves the cursor and takes a press. Up to that press nothing is settled, so
the screen can be used twice: note the first pick, let the cursor go on, and at the second
press give P1 the first fighter back before the stock routine sees the button.

Hooking later, once the fighter has blinked, does not work. By then the figure, portrait
and name have seen the "picked" mark `G+0x1B` and stopped following the cursor.

## Change

`choose=True` in [dramatic.py](../EXP-0093/dramatic.py), or `choose` as the partner in
[EXP-0098's build](../EXP-0098/build.py).

- `roster`, in place of `0x0606808E` at `0x06082790`: in this mode, the first press keeps
  P1's fighter (`+0xA2`), colour (`+0xCC`, `+0x11E`) and classic mark (`+0x11F`) and shows
  PICK PARTNER. The second keeps the partner and restores P1. Directions pressed with the
  button are dropped.
- `cursor`, in place of `0x06067F18` at `0x06082770`: starts the two picks again. P2's
  cursor waits in that routine all along, so only P1's counts.
- The picks are 8 bytes in the resident code, so they last through the course. A continue
  shows the select screen, and both are picked again.
- DRAMA.Z reads the partner's number there in place of a constant.

## Result

Yes. All runs have 4 MiB.

| Run | Result |
|---|---|
| Dan with each of the 18 fighters on the first screen, Cammy and classic Cammy (`sw1`–`sw3`) | A fight starts and runs on, except with Guy |
| Rose with the ten alternate forms (`f1`, `f2`: `12 14 15 16 17 19 1A 1B 1C 1D`), Dan with `18` | The same |
| Guy with Dan, Ryu, Guy, Rose, Sakura and Zangief, after the fixes (`e1`, `h1`) | The same |
| Ken with Ken (`d-same`) | Red and purple |
| Classic Cammy with Cammy (`cams`) | Different colours |
| Wait 3,200 frames at PICK PARTNER (`timer2`) | It goes on waiting |
| Lose, continue, pick Dan and Guy (`cont`, `pair1`; `h2` after the fix) | The new pair fights on from Dan's own first opponent. Before the Guy fix, `pair1` hung |
| Eight fights, Ryu with Guy (`course`) | `07 11 08 04 0A 01 0B 02`: Guy, Gen, Birdie, Chun-Li, Bison, Ken, Sagat, Akuma, then the title. 299 or 300 main loops in the first 300 frames of each, but Birdie 293 |
| 0.4.0, Guy with his copy (`rel-guy`) | Not affected |
| Arcade (`arc`) | One pick, as in stock; Start on pad 2 still calls a challenger |

`d`, `e`, `g` and `h` are builds in that order; `h` is the last. `sw1`–`sw3`, `cams` and
`d-same` used `d`, `f1`, `f2` and `e1` used `e`. What changed after those is Guy's
afterimages and classic Cammy's setup.

## Faults found and fixed

- **Guy crashed the game**, also as a partner fixed at build time (EXP-0098 never tried
  him). His entrance leaves afterimages, objects of kind `15` (`0x060886C0`). On their
  first frame their owner is still at `+0x40`, and only then is it copied to `+0x3C`,
  where the partner's objects are told apart. So they took a picture from P1's table and
  drew it with Guy's art: 103 tiles where the buffer at `0x06005000` holds 96. Kind `15`
  now looks at `+0x40` too. No other kind may: kind `28` keeps other data there, and
  doing it for all crashed Rose with Guy.
- **Classic Cammy as the partner recoloured P1.** Her round setup writes her suit to the
  side's colours. The partner is now set up as regular Cammy and marked classic after.
- **Cammy's colours came from P1's row**, right only when P1 is Cammy. They now come from
  her own.

## Limits

- Cammy, classic Cammy and the forms from `15` on have no CPU scripts. As partners they
  copy P1's moves until pad 2 is used, as a copy of Cammy already did.
- There is no way back from PICK PARTNER to P1's own pick.
- The partner's colours are chosen by the game; the button only sets P1's.
- Only Guy, Ken and Bison's copy have played a whole course as the partner.

## Reproduction

```sh
python -B -m research.experiments.EXP-0098.build choose build/EXP-0101/h course
export QA=EXP-0101 GOLD_IMAGE=build/EXP-0101/h
bash research/experiments/EXP-0093/start.sh NAME
python research/experiments/EXP-0093/play.py local/evidence/EXP-0101/NAME \
    menu "row 6" "pick 00,07" "wait 5000" "course toward,toward+a,b,toward,c,x"
```

Run the Python lines through `./invenv.sh`. Hashes are in [evidence.tsv](evidence.tsv).
