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
| DRA-041 | Go Solo doubled P1's meter gain, and the cost of a super with it. | Neither is doubled (see Balance). |
| DRA-042 | Both sides have 144 life, an 18-cell bar and Classic recovery. The second CPU got a human's difficulty (`+0xC7` = `10`), which also sets the damage bonus. | It keeps P2's, and both are half the game's as in *Zero 3*. See Balance. |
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
bash research/experiments/EXP-0129/build.sh SFA2G-EXP-0167-Z3 \
  --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
  --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
```

| Component | Bytes | SHA-256 |
|---|---:|---|
| Track 1 | 519114624 | a83ca673bc875c09954769d92fdc2861e370d30e2a350fd34db1f733d86482e9 |
| Track 2 | 8662416 | 77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2 |
| CUE | 250 | a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345 |

## Checks on this build

Mednafen 1.32.1 with EXP-0089's instrumentation (pad timing, exception log), muted,
off-screen, 4 MiB unless named. Results are in [evidence.tsv](evidence.tsv). The name
calls, Classic Cammy's name, the five pairs and the partner's sounds were checked on the
build just before (Track 1 `3aad1b43…cbfd`). The balance change after it altered three
sectors of Track 1; everything else was run again.

```sh
export GOLD_IMAGE=build/EXP-0167/SFA2G-EXP-0167-Z3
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

Colin chose *Street Fighter Zero 3*'s default (2027-01-01). Its Saturn mode for one
against two, Reverse Dramatic Battle, is described by
[Wikipedia](https://en.wikipedia.org/wiki/Street_Fighter_Alpha_3) without numbers, and no
copy is here. The arcade program has the same kind of fight, so its rules were read there:
`sfa3`, Europe 980904 (SRC-006), decrypted by stock MAME 0.289.

`a5` is `FF8000`. Word `+0x138` is the kind of fight: 0 one against one, 2 and 4 one
player against two CPUs in slots three and four, 6 two against one (`0x09292`, `0x09350`).

| Rule | Arcade *Zero 3*, kind 2 | Address | Go Solo before | Now |
|---|---|---|---|---|
| Life | 144 for every slot, and a CPU never starts with less | `0x27BAE` | 144 | 144 |
| CPU level, 0 to 1F | Half of the game's own. Kinds 0 and 6 are not halved | `0x20538` | not halved | half |
| Level in damage | Added to the index of the damage table, as in *Gold* | `0x24108` | same | same |
| The CPUs' meter | One for both | `0x2F026` | shared | shared |
| The player's gain | No change for the kind of fight | `0x2EF6C` | doubled | the game's own |

In *Gold* the level is `+0xC7`, which `0x0601CBBA` sets from `0x0604F3F2`, or `1F` for Shin
Akuma. Go Solo now gives both CPUs half of that before each update. It is always made from
the game's value, so it does not go on halving.

```sh
mame sfa3 -noreadconfig -nowriteconfig -rompath local/references/arcade -video none \
  -sound none -autoboot_delay 0 -seconds_to_run 30 \
  -autoboot_script research/experiments/EXP-0167/opcodes.lua
./invenv.sh --with capstone==5.0.6 python -c "import capstone as c; d=open('opcodes.bin','rb').read(); [print(hex(i.address), i.mnemonic, i.op_str) for i in c.Cs(c.CS_ARCH_M68K, c.CS_MODE_M68K_000).disasm(d[0x2050C:0x2055C], 0x2050C)]"
```

## Limits

- With Linn as the partner in Dramatic Survival this disc is reset at the first KO. That is fixed
  in [EXP-0172](../EXP-0172/README.md) (LIN-027), so the retest should use a newer disc.
- No physical Saturn result yet.
- *Zero 3*'s rules were read in the arcade program, not measured in play, and not in its
  Saturn version.
- The level of Linn's call was compared with Chun-Li's in the recording only.
- Dramatic Survival's select exit was not captured with Linn as partner.
