# EXP-0121 — An opponent thrown by the partner

Task: DRA-023
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the checks below.

Colin's console run of 0.7.5 (2026-12-26): when classic Cammy is the partner and throws,
the characters move in strange places and the camera sometimes jerks.

## Cause

The game places whoever is held by a table of the thrower's: six bytes for each pose and
opponent, x and y first (`0x0607A5D0`–`0x0607A670`, table at `+0x24` of the fighter's
function table). It finds the table by side. Held by the partner, the opponent was placed
by **P1's** table, which is right only if both partners are the same fighter. So this was
true of every pair, not only of Cammy. Let go far from the right place, the opponent then
drew the camera after them.

The partner also moves after the opponent, so that their place was a frame old.

## Fix

While the partner holds the opponent, the opponent is not updated with P1, but straight
after the partner, when side 0's function table is the partner's. The code is
`HELD_JUMP`, `held_p2` and `holds` in [dramatic.py](../EXP-0093/dramatic.py). It is in
place only during the mode's fights.

| Address | Stock | New |
|---|---|---|
| `0x06076088` | `00094F22` | `0009D001` |
| `0x0607608C` | `D41BB006` | `402B0009` |
| `0x06076090` | `0009D419` | the routine's address, `0x0249D080` |

## Result

Mednafen, 4 MiB, `-sound.volume 0`; the debugger places the fighters. `a` is the build
with the fix, Track 1 `3996a872470a5555c68ff49479c690f0c48cff9b66186e08848fabbf184519d2`.
"Wrong" counts looks at the held opponent that are not where the thrower's own table says.

| Throw | Image | Wrong | Held for |
|---|---|---|---|
| By P1, classic Cammy (control) | 0.7.5 | 0 of 46 | 46 frames |
| By the partner, classic Cammy; P1 is Ryu | 0.7.5 | 47 of 48, by up to 142 pixels | 48 |
| The same | `a` | 0 of 51 | 51 |
| The same, P1 attacking all the while | `a` | 0 of 39 | 51 |
| By the partner, Ryu; P1 is Dan | `a` | 0 of 29 | 29 |
| By P1, Ryu, with a partner | `a` | 0 of 30 | 30 |

The opponents differ between the two images' fights, and with them the length. After the
opponent is let go in midscreen, the camera moves 5 to 10 pixels a frame at first on 0.7.5
and 1 to 4 on `a`. Two rows of six pictures, before and after, show the opponent away from
Cammy and then on her. With both partners attacking, `a` ran 590 and 591 loops in 600
frames. 1181 unit tests pass, four of them new.

Not checked: every pair, throws in the air, and a whole course on this build.

## Also from the console run

- Classic Cammy's cloak has the right colour as the partner.
- No strips so far. The two stages where they were seen most were not reached.
- Colin has no complaint left about the other open questions of 0.7.4 and 0.7.5.
- Cammy's AI is weak, "probably okay". It stays as it is.

## Reproduction

```sh
./invenv.sh python -B -m research.experiments.EXP-0027.build_combined \
    local/disc_images/saturn_gold_us build/EXP-0121/a \
    local/evidence/EXP-0003/track1-files.json \
    local/evidence/EXP-0005/final-isolated/run.wav \
    local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
    --cammy-demo final --colours on --dramatic talk --gallery path/to/track1.bin
export QA=EXP-0121 GOLD_IMAGE=build/EXP-0121/a
bash research/experiments/EXP-0093/start.sh fix
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0121/fix \
    menu "row 6" "pick 00,classic" "wait 6000" "save fight"
./invenv.sh python research/experiments/EXP-0121/partner_throw.py \
    local/evidence/EXP-0121/fix local/evidence/EXP-0121/fix/fight.mc0 \
    build/EXP-0073/files - P1=200 P3=300 P2=340
```

[partner_throw.py](partner_throw.py) logs a throw frame by frame. [evidence.tsv](evidence.tsv) lists the logs and
pictures. They stay local.
