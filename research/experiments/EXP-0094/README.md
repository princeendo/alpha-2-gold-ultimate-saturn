# EXP-0094 — What resets the console in Akuma Mode?

Task: follow-up to DRA-006
Status: DONE
Confidence: CONFIRMED in Mednafen. Not run on a console.

## Question

One [EXP-0093](../EXP-0093/README.md) run of Akuma Mode, with life edited by the
debugger, reset the console when Akuma hit Ryu. It did so on 0.3.0 too. Can normal
play do that, and does the original disc?

## Result

**The debugger edit caused it. No sign that play can, and nothing on the disc needs
fixing.** The original disc resets the same way under the same edit.

A fighter has two life values: life at `+0x5C`, and the trailing end of the bar at
`+0x5E`, which drains down to it. The driver refilled Ryu's life to `90` and left the
trailing end at an older, lower value. The next hit left life at `87` and the
trailing end at `81`.

The bar code at `0x060258F6`–`0x060258FA` picks a tile row as 10 minus the trailing
end's remainder by 8. When both ends are in one 8-point cell and the trailing end is
the lower, that can be row 9. The table at `0x0604BB78` has rows 0 to 8. The next word,
`00000019`, is used as an address, `0x06025968` reads an odd address, and the game's
address-error handler (`0x06036EC4`) returns to the boot ROM.

With the trailing end at or above life, row 9 needs a remainder of 1 and a lower life
in the same cell. That life's remainder is 0, which takes another path.

| [bar.py](bar.py): P1 life, trailing end | Original disc | 0.3.0 |
|---|---|---|
| `87`, `90` | plays on | plays on |
| `87`, `81` | resets | resets |
| `87`, `79` (another cell) | plays on | plays on |

The third row is why other edited runs had passed.

## Can play reach it?

Every value of both bars drawn in four runs was compared, without raising any life:

| Run | Bar draws | Life above the trailing end |
|---|---|---|
| Akuma Mode, 0.3.0 | 3,702 | 0 |
| Survival, 0.3.0, with a refill between fights | 2,993 | 0 |
| Arcade, 0.3.0 | 2,919 | 0 |
| Dramatic Battle, EXP-0093 build | 3,744 | 0 |

In Survival and Arcade the opponent's life was lowered to 1 to end rounds.

Survival is the only place seen to raise life after a fight starts. `0x06020260` and
`0x06020264` write both values together. A search of `0.BIN`, `PLAYER.Z`, `SELECT.Z`
and `PL1E0.Z` for stores to `+0x5C` found hits that only subtract, and setups that
write both or belong to other objects. It looked only for the common way of writing
that field. The other fighters' and stages' files were not searched. The bar code and
its table are the same bytes on the original disc, 0.3.0 and the EXP-0093 build.

## Correction

EXP-0093 first recorded "no exception". That probe began after the reset, so it could
not see one. [play.py](../EXP-0093/play.py)'s `win` now raises both values. The saved
run that used to reset then plays past the win.

## Reproduce

```sh
GOLD_IMAGE=local/disc_images/saturn_gold_us GOLD_CART=none \
    bash research/experiments/EXP-0093/start.sh original
run=local/evidence/EXP-0093/original
.venv/bin/python3 research/experiments/EXP-0093/play.py $run \
    menu "row 1" "pick 00 a" "wait 3000" "idle 30" "save start"
.venv/bin/python3 research/experiments/EXP-0094/bar.py $run $run/start.mc0
```

Logs and states: [evidence.tsv](evidence.tsv).
