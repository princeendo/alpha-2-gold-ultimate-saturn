# EXP-0023 — Stock Cammy selection and combat

- Task `CAM-001`
- Status `DONE`
- Confidence `CONFIRMED` for the fresh-profile control, the seeded unlock
  flag, native Training selection and combat, and the Arcade selection gate.

## Question and controls

Does the original Saturn game contain a working Cammy that Arcade selection
can reuse? Start with the pinned USA Saturn Gold disc, no RAM cartridge, and
a fresh isolated backup. Compare native inputs with the stock unlock byte
clear and set. The intervention changes one RAM byte in a disposable
debugger session. The disc and persistent saves were left alone.

## Inputs

- `T-1222H V1.000`, original CUE and both tracks. Their sizes and verified
  SHA-256 values match the [source catalog](../../../references/README.md#sega-saturn-patch-base).
  Start at the 1,576,736-byte [EXP-0001 title checkpoint](../EXP-0001/README.md).
- Stock Homebrew Mednafen 1.32.1 for the control. Use the Mednafen 1.32.1
  agent build, Night Warriors client, and disassembler already pinned and
  validated in [EXP-0005](../EXP-0005/README.md#inputs-and-tools) for direct
  memory reads and the flag intervention. Apple clang 21.0.0 builds the
  process-local SDL input interposer. Both runs use North America, the
  EXP-0001 BIOS, SDL dummy video and audio, and `-sound.volume 0`.

## Selection and combat

1. On the clean Training roster, move to M. Bison and press Start three
   separate times. The first press shows the alternate Bison, and the
   second and third still show M. Bison.
2. In the debugger, read `0x0600CC3A` as `00` before any input. At the same
   selection checkpoint, set that byte to `FF`. The Training roster now
   shows Cammy on the second Start press. The actor's fighter byte at
   `0x0604F626` reads `1E` at selection and in combat.
3. Confirm Cammy, choose Ken, and enter Normal Mode. Stock Training
   loads the match and Cammy's punch produces a visible hit spark on Ken.
   The same seed and two Start presses on Arcade's Bison cell leave the
   actor at `0A` (Bison). Arcade's regular alternate still works.

The filename loader at `0x060169FE` reads Cammy's original
`PL1E_CHA.BIN` into `0x00200000` and `PL1E0.Z` into `0x060A2C00` for
P1. Ken's `PL01_CHA.BIN` and `PL011.Z` load at `0x00290B10` and
`0x060BFC00`. The inventory confirms Cammy's 404,000-byte character
archive, 83,803-byte mixed `.Z` file, and the presence of both
`PL1E0.SET` and `PL1E1.SET`. Combat coverage consists of one Training
pairing and a normal hit. Cammy's throws, audio, and Arcade fights remain
CAM-002 checks.

## Selection gate

The 152,232-byte runtime overlay at `0x06066000` is byte-identical to
`SELECT.Z` on the stock disc. In it, `0x060683CC..0x060683EA` recognizes
the Start input and counts presses. The code at `0x06068F9A..0x0606900A`
chooses between two roster tables. Both include base and alternate Bison.
The table at `0x06082978` puts `1E` at the Bison cell for Start count two.
The table at `0x06082900` has `0A` there. In the tested modes a nonzero
`0x0600CC3A` permits the former in Training and leaves Arcade using the
latter. The chosen ID is written to the active slot at `0x06068414` for
the regular roster path.

The resident `0.BIN` code at `0x06032476..0x060324BC` checks the score-entry
mode, Bison IDs `0A` and `18`, first place, and initials indices
`02 00 0C` (CAM). When those conditions pass, the instruction at
`0x060324BC` stores `FF` at `0x0600CC3A`. The interactive comparison
used that value directly to isolate selection from the high-score process.

## Reproduction

Use the EXP-0022 Training Bison schedule as the stock control and append a
third Start press and snapshot. Run from the repository root.

```sh
e="$PWD/local/evidence/EXP-0023"
title="$PWD/local/evidence/EXP-0001/arcade/title.mc0"
mkdir -p "$e"
cp research/experiments/EXP-0022/saturn-bison.keys "$e/bison-third.keys"
cat >> "$e/bison-third.keys" <<'KEYS'
10400 40 1
10520 40 0
10660 66 1
10780 66 0
KEYS
GOLD_CAPTURE_EVIDENCE="$e" bash research/experiments/EXP-0008/capture.sh \
  stock-bison-third "$title" "$e/bison-third.keys"
```

For the agent comparison, launch with the EXP-0015 isolated profile and agent
client. Supply native controller inputs using the SDL dummy driver. Load
the title checkpoint, select Training from Mode Select, and use the
EXP-0022 schedule to reach Bison. Save this state. Read `workramh CC3A 1`,
write `workramh CC3A FF`, and read back the same byte. Tap Start twice,
read `workramh 4F626 1`, and put a logging breakpoint at `060169FE`
before confirming the character. With Ken as the opponent, choose Normal
Mode, walk right until close, and press X. Record the hit spark and read the
same fighter byte. Repeat the flag intervention on Arcade's Bison cell,
reached from Ryu with Right, Right, Down, Down, Down.

## Retained evidence

Raw evidence lives under ignored `local/evidence/EXP-0023/`. The
`interactive/` evidence is from the agent comparison.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `stock-bison-third.87dPo7` snapshot 0003 | 25809 | `85a82bf763dff30b7fe0c366cbc011835961cd3a1ef25c44a0274879ea4a93d4` |
| `interactive/seeded-start2.png` | 29006 | `5f46a497a34988b6f41c26a7d5049321639a9e528c09f1e3ad25ea082a24f73e` |
| `interactive/cammy-impact.png` | 29959 | `a1c40aa182a7edc1a5df3fdb65d0087f92f436e61e95741c8fbd00cd920d970e` |
| `interactive/arcade-flag-start2.png` | 36470 | `279eb89a1d3207eeb99dd4292ef4f07e6f8cdbef4de2d69f628a2f6a287ad90f` |
| `interactive/selected-id.bin` and `interactive/live-id.bin` | 1 each | `9652595f37edd08c51dfa26567e6cd76e6fa2709c3e578478ca398d316837a7a` |
| `interactive/cammy-resource-trace.log` | 13179 | `e3c870a154eeb3c3e5eb70fcbf623202d1bdd8dc4177dfec647a29a5cd5a2219` |
| `interactive/training-overlay.bin` | 152232 | `9573ad6248f6adf9a99d3cdc806ae7735ba46d6ef88b179ff2cc2b2834637813` |
| `interactive/roster-table.bin` | 240 | `07eee22d6ded7467f8ff2ab1fcc65fc1dc5621fda4f4e00333944e0dd18db6ee` |
