# EXP-0167 — Fixes for the DRA-035 hardware reports

Task: LIN-018, LIN-019, LIN-020, CAM-042, DRA-038 to DRA-042
Status: DONE in Mednafen. Not yet run on a physical Saturn.
Confidence: CONFIRMED in Mednafen for the cases below

Colin's nine reports on SFA2G-DRA-035 are in [EXP-0166](../EXP-0166/README.md). Each was
traced to its cause before a change. The retest is [sheet.md](sheet.md).

## Causes and changes

| ID | Cause | Change |
|---|---|---|
| LIN-019 | `screens.py`'s loader sat at `0x0600B768`, inside EXP-0086's palette buffer. Classic Cammy's portrait overwrote it and the next list jumped into colours. | The loader is at `0x0600A810`, the unused end of task 3's stack. |
| DRA-038 | `Code.put` uses r0 for the field offset, and the value was in r0 too. The second CPU's link held `0x40`, not P1. | The values are in r1. |
| DRA-039 | The second CPU was placed 64 right of P2. Sakura runs in from x 384, so as lead of fight six she took it to 496, left of P1 at 560. | It is placed from side 1's own start. |
| DRA-040, sound | Two of a kind share a voice bank, so the sound map is one pair shorter. Our entry went after its end and was never read. | `map_place` finds the end. Used for both modes. |
| DRA-040, colour | Intended since EXP-0115: the opponent takes a set that neither partner has. | None. |
| DRA-041 | Go Solo doubles P1's meter gain, and doubled the cost of a super with it. | Only gains are doubled. |
| DRA-042 | Both sides have 144 life, an 18-cell bar and Classic recovery. The second CPU got a human's difficulty (`+0xC7` = `10`), which also sets the damage bonus. | It keeps P2's. See Balance. |
| LIN-018 | The list calls names by fighter ID, and Linn's is Chun-Li's. | [versus_call.py](versus_call.py) loads the arcade announcer's "Linn" (AvP sample 06) at sound RAM `0x67000` for her row only. |
| CAM-042 | The list recolours names for IDs 12 to 1D. Classic Cammy is 1E. | Two hooks go by the press count instead. |
| LIN-020 | At the closing wipe `0x0604F38B` becomes 0 and P2's slot already holds the first opponent. The guards wanted 1, so the partner drew as the opponent. Ryu + Ryu was wrong as well. | The guards test bit 1 (still picking). Dramatic Survival counts as a partner mode. |

0.BIN bytes of CAM-042, in place:

| Address | Before | After |
|---|---|---|
| `0x0601525C` | `3433 8B08 E11D 3417 8905` | `84DE 2008 8907 0009 0009` |
| `0x060153F2` | `3433 8B07 E11D 3417 8904` | `84DE 2008 8906 0009 0009` |

`0x060153B4` (`0x060191AE`) is pointed at the name call when the list loads with 4 MiB.

## Build

From the root in bash, with the inputs of [EXP-0165](../EXP-0165/README.md):

```sh
export QA=EXP-0167
. local/session-tools/linn/env.sh
bash research/experiments/EXP-0129/build.sh SFA2G-EXP-0167 \
  --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
  --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
```

| Component | Bytes | SHA-256 |
|---|---:|---|
| Track 1 | 519114624 | 3aad1b431b81e400766dbdd525a0d4496dc210f35d88283848d8cccd784acbfd |
| Track 2 | 8662416 | 77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2 |
| CUE | 250 | a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345 |

## Checks on this build

Mednafen 1.32.1 with EXP-0089's instrumentation (pad timing, exception log), muted,
off-screen, 4 MiB unless named. Results are in [evidence.tsv](evidence.tsv).

```sh
export GOLD_IMAGE=build/EXP-0167/SFA2G-EXP-0167
bash research/experiments/EXP-0093/start.sh NAME
./invenv.sh python research/experiments/EXP-0167/verify.py "$E/NAME" reentry 3
./invenv.sh python research/experiments/EXP-0167/verify.py "$E/NAME" turn STATE
./invenv.sh python research/experiments/EXP-0167/verify.py "$E/NAME" cost STATE
./invenv.sh python research/experiments/EXP-0167/verify.py "$E/NAME" damage STATE
stop NAME
```

STATE is a checkpoint of this build at the start of a Go Solo or Go Solo Survival round.
[heard.py](heard.py) scores a recording for the two name calls. These checks set places,
life and meter, so they do not show difficulty or fair play.

An early `turn` run raised P1's life but not the life shown (`+0x5E`) while the bar was
draining, and the game crashed to the BIOS. Setting both, or neither, ran cleanly from
the same checkpoint. The game was not seen to make that state by itself.

## Balance

Colin chose *Street Fighter Zero 3*'s default (2027-01-01). [Sega Retro](https://segaretro.org/Street_Fighter_Zero_3)
says its Saturn version has this mode, Reverse Dramatic Battle, one fighter against every
team. No source found gives its life or damage, and no copy is here to measure. So no
handicap was added: each CPU has full life and the game's own damage, 288 against 144.
P1's doubled meter gain is ours (EXP-0158), not known to be Zero 3's.

To settle it, measure on the Saturn disc: each CPU's life, one fixed hit on each and from
each against the same hit in Arcade, and meter gain.

## Limits

- No physical Saturn result yet.
- The level of Linn's call was compared with Chun-Li's in the recording only.
- Dramatic Survival's select exit was not captured with Linn as partner.
