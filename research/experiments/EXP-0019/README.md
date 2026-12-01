# EXP-0019 — Native 4 MiB mirror resource gate and matched jab

- Task `ANI-002`
- Status `DONE`
- Confidence `CONFIRMED` for the tested P1 standing jab, normal Versus
  loading, timer cadence, and cartridge fallbacks in Mednafen.

Use the original graphics and overlay readers with a stage-local selector.
Test whether normal Versus loading preserves the additional standing jab
pose, move duration, timer cadence, and stock fallbacks.

## Native load gate

The image reuses the [4 MiB staging loader](../EXP-0017/README.md),
with the cached Rose address discovered in [EXP-0018](../EXP-0018/README.md).
It routes two existing file-reader calls through a small wrapper. The
wrapper checks the return address, requested stock filename, ordered
fighter indices, the current or just-published P2 cart pointer, and the
4 MiB ID. It then selects the corresponding mirror file and tail-calls
the stock reader. File tables and selection state keep their stock
values. The P1 Zangief archive fits in low work RAM and the 115,935-byte
companion fits in the existing P1 overlay region. The P2 Rose archive
uses the same bounded expansion RAM sectors as EXP-0017.

The following changes apply on top of the corrected EXP-0017 program.

| CPU address | Previous bytes | Replacement bytes |
| --- | --- | --- |
| `0x0600BA34` | `22 20 10 00` | `02 20 10 00` |
| `0x0600DC90` | `06 01 69 FE` | `06 00 BA 40` |
| `0x0600DF80` | `06 01 69 FE` | `06 00 BA 40` |
| `0x0600BA40` | 116 bytes of `FF` | [Assembled wrapper](build_anim.py) |

The assembled 116-byte span is

```text
002A D111 3010 8907 D110 3010 8B18 D012 D212 D314 A003 0009
D00D D20E D310 3400 8B0E E010 3C00 8B0B E009 3B00 8B08 6132
D00D 3100 8B04 D30D 6030 885C 8B00 6423 D00B 402B 0009 0009
0600 DC48 0600 DED4 0604 19EC 0604 1A4C 0604 1C8C 0604 1CFC
0605 3718 0604 F360 0240 1000 24FF FFFF 0601 69FE
```

Its SHA-256 is
`1c5f08828c99608c21410efda6c1323cafb13c451780472553468fc5dbf642af`.
The complete `0.BIN` hashes to
`d28cb044ee9c4b8458204029c21b5869720a44e1df2fc48fc5fb2689a0dbf975`.
Only raw Track 1 sectors 37 and 41 differ from the pinned source. Track
1 is 472,573,248 bytes and hashes to
`d4562eee6f80491b39a95e494294362d5c743cedfe4f4e367f8827a0cde4360b`.
The original CUE and audio track match the [source catalog](../../../references/README.md).
The independent ISO audit matches all 443 stock entries in layout and size
and finds the sole payload digest change in `0.BIN`. The installer and
unchanged assembler and sector tools carry the EXP-0017 provenance.

## Runtime checks

The same image cold-boots with 4 MiB, 1 MiB, and no cartridge. Through
normal Versus selection it reaches P1 Zangief versus P2 Rose in all
three settings. The original program dispatches these native reads.

| Cart | P1 archive and overlay | P2 archive pointer | Result |
| --- | --- | --- | --- |
| 4 MiB | `PP10_CHA.BIN`, `PL1F0.Z` | `0x02401000` | Mirror resources and stock Rose resources |
| 1 MiB | `PL10_CHA.BIN`, `PL100.Z` | `0x00290B10` | Stock fighter resources |
| None | `PL10_CHA.BIN`, `PL100.Z` | `0x00290B10` | Stock fighter resources |

The complete two archives and two overlays match their verified Track 1
payloads in each observed native load. The cached cart path retains an exact
419,803-byte Rose archive in the physical window. The 1 MiB dump is zero.
On the 4 MiB same-session reselect to a Zangief mirror, the archive
loader publishes both pointers at `0x00200000` and the new fight enters
normal play. These load traces made no program or game state writes.

## Video comparison

Use stock Mednafen 1.32.1 to record the fight checkpoints at the default
Versus speed with P1 and P2 on Manual. Both life bars stay full through the
whiff sequence. Each replay restores its own image and cartridge
checkpoint. P2 retreats once before the three standing light punches.
P1 remains in place. The replay runs continuously and records
the sound in QuickTime with speaker volume zero.

The first native cold-boot profiles picked `ST12.Z` (4 MiB),
`ST0F.Z` (1 MiB), and `ST11.Z` (none). Repeat the measured tests
with the same background by setting the Versus stage word at
`0x0604F3C4` to `00 05` immediately before the stage read. The
trace confirms `ST05.Z` in all three stage-controlled runs. The
stock mirror comparison from EXP-0018 also uses `ST05.Z`. The
stage-only override is used for the measurement runs and never
changes the private image.

[measure_jab.py](measure_jab.py) samples one native pixel from each
recorded cell, masks the five verified P1 skin colors, and normalizes
the P1 bounding box. It brackets each move within the idle cycle.
Elapsed displayed refreshes run from the first distinct jab frame
through the last distinct recovery frame. It also measures the HUD
timer cadence and checks for the solid Rose block seen in EXP-0018.
The expanded crop covers the extended arm. The two held poses in the
extended jab from the mirror and cached hybrid have the same measured
shape difference. Neither is an artifact of moving the same crop.

| Path | Jab poses in all three whiffs | Displayed refreshes by trial | Complete timer steps | Rose block frames |
| --- | ---: | --- | --- | ---: |
| Native 4 MiB | 6 | 19, 18, 19 | 11 × 48, 1 × 47 | 0 of 884 |
| Native 1 MiB fallback | 5 | 18, 19, 19 | 12 × 48, 1 × 47 | 0 of 892 |
| Native no-cart fallback | 5 | 19, 18, 19 | 12 × 48, 1 × 47 | 0 of 896 |
| Stock Zangief mirror control | 6 | 18, 18, 19 | 12 × 48, 1 × 47 | n/a |

The first native 4 MiB jab's six normalized masks exactly match
the stock mirror's six masks in the same order. The fallback holds
one extension for eight refreshes. The 4 MiB route displays two
distinct extension poses over eight or nine refreshes. Total visible
move duration and HUD cadence overlap the stock measurements. Timer
steps near the beginning and end of the analysis window are excluded.
The sequence covers whiffs in one stage, character order, and game
mode. Collision timing, wider animation coverage, and physical Saturn
behavior remain open.

## Reproduction

From the repository root in Bash, generate the EXP-0016 key schedules
and copy the EXP-0017 debugger binary into the new evidence folder.
Use standard Mednafen 1.32.1 for the video recording. The measurement
used FFmpeg 9.0.1 and NumPy 2.5.5. Build the native image using the
same pinned payload catalog as EXP-0017.

```sh
exp="$PWD/research/experiments/EXP-0019"
evidence="$PWD/local/evidence/EXP-0019"
mkdir -p "$evidence"
cp local/evidence/EXP-0017/mednafen-cart "$evidence/mednafen-cart"
cp local/evidence/EXP-0016/mixed.keys "$evidence/roster.keys"
printf '%s\n' '24700 62 1' '24820 62 0' '25700 66 1' '25820 66 0' \
  >> "$evidence/roster.keys"
output="$PWD/build/EXP-0019/repro"
catalog="$PWD/local/evidence/EXP-0003/track1-files.json"
./invenv.sh python -B -m research.experiments.EXP-0019.build_anim \
  local/disc_images/saturn_gold_us "$output" "$catalog"
cue="$output/Street Fighter Collection (USA) (Disc 2).cue"
for cart in extram4 extram1 none; do
  GOLD_REPLAY_EVIDENCE="$evidence" bash research/experiments/EXP-0017/replay_probe.sh \
    "$cart" "$cue" "$evidence/roster.keys" > "$evidence/$cart.path"
done
```

For each measured cart, take the `roster.path` from its returned driver
directory. Start EXP-0008 `capture.sh` with the roster and the same keys.
Set `GOLD_CAPTURE_CUE`, `GOLD_CAPTURE_CART`, `GOLD_CAPTURE_EVIDENCE`, and
`GOLD_CAPTURE_SLOT` to match that run. Set `GOLD_MEDNAFEN` to the copied
debugger binary and `MEDNAFEN_AGENT_DIR` to a new directory. Before the
fighter confirmations, send these commands using the EXP-0017 client.

```text
bpmode log
bp pc 0601EA3C-0601EA3C 060169FE-060169FE
onhit 0601EA3C write workramh 4F3C4 0005
```

Verify the transfer of `ST05.Z` and the active fight screenshot. Set
`checkpoint` to the resulting `.mc0` round checkpoint for that cart.

```sh
run=$(GOLD_CAPTURE_CART="$cart" bash "$exp/record_moves.sh" "$evidence" \
  "matched-$cart" "$cue" "$checkpoint" "$exp/jab.keys")
./invenv.sh --with numpy==2.5.5 python -B "$exp/measure_jab.py" "$run/run.mov"
```

For the same-session route, use the unmodified 4 MiB roster checkpoint
with the EXP-0016 `reselect.keys`. Breakpoints at `0x060169FE` and
`0x0600DC6A` capture the two successive loads. The stock mirror video
uses the EXP-0017 image and the EXP-0018 mirror checkpoint. For that
checkpoint, choose P2 Zangief with the two initial Up inputs and remove
the seven extra P2 Up inputs for Rose.

## Private evidence

The two independent native builds match byte for byte across all three
image components. The reused installer also reproduces the original
EXP-0017 probe byte for byte.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `matched-extram4.ac5xuE/run.mov` | 237166622 | `edeb8b0530008555b9c3d0b9bb7e745b6c8e01ec6a32a7dd64924efee86c33c5` |
| `matched-extram1.7u8Ian/run.mov` | 238854882 | `cc4f4d3aca57bd5906572e10c9f89a402f7d0e1955d8c8c5fe0293f2daf20f46` |
| `matched-none.NxuT58/run.mov` | 239273518 | `80e53d895196a1031a253ef65f995d20583233f6f9f501b9b67b731fa70a1003` |
| `extram4-driver.HrKU19/agent/events.log` | 10665 | `48e8ae97927a0230ddd7e6b22e3c929a21a954bb7a203b930a5d8c0b5c150fc1` |
| `extram1-driver.gC2Gt5/agent/events.log` | 10665 | `aa4de559d10d723878fc4d95f323287e736617b0177e0cb0b37a501ee64d2a15` |
| `none-driver.1QP14Y/agent/events.log` | 10665 | `32db0d621ccfaf59f1476a534360d3a6fe2fa41e390234e742603008e566ee1d` |
| `stage05-extram4-driver.X7wNdL/agent/events.log` | 5074 | `383f1c23cd83045309ba8b462f95ecf8acb117dd89d75a04414a3802f320cf50` |
| `stage05-extram1-driver.h32SYo/agent/events.log` | 5074 | `877b56c22eb85e935e6a7c0c3f9f013ff5583a70a2a69138f51269908a8b940b` |
| `stage05-none-driver.faWyPA/agent/events.log` | 5074 | `b15dff27a299e05103832f4d50366cf43e2a0d9146f8f31b1c85547bbc2e321e` |
| `reselect-driver.zTBJTZ/agent/events.log` | 10666 | `802bce5852c0efd7253a20c7ef68ab4a7238d463b606c5c2a84737cf50be0257` |
| `native-reselect.J6h8Zo/` mirror screenshot 0009 | 26184 | `0b1d50fae325891b5c564248164a6ca31386edaffaf113a9ed4642a731ca0504` |
