# EXP-0047 Part 3: Cammy's fight palette and green candidates (CAM-014 Task 3)

Status: candidates ready. `GREEN` is Colin chose G2 (2026-12-08).

## Question

Where does Cammy's (fighter `1E`) in-fight palette come from, and how does
the confirm button pick a colour variant? Which colour words give her a
green leotard (the SSFII look) without changing the skin, hair, gauntlets
and outline?

## Setup

- Image: the CAM-014 default image,
  `build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue`
  (Track 1 `b39f1bc2…4853`), cold boot, empty save, no cartridge.
  Extracted files: `build/EXP-0045/image-files/`.
- Emulator: Mednafen 1.32.1 agent build
  (`../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen`,
  SHA-256 `2fc3d547…aeaaf`), started by EXP-0028 `launch.sh` (muted,
  `-sound.volume 0`, dummy video). Run directory:
  `local/evidence/EXP-0047/task3-run/`.
- New tools: [palette.py](palette.py) (RGB555 helpers, recolour, swatch PNGs,
  byte search) and [palette_live.py](palette_live.py) (the Training leg and
  the pokes). Tests: `tests/unit/test_exp0047_palette.py`.
- Reused tool, read-only import, unchanged: Night Warriors Deluxe
  `tools/memory/mcs_extract.py` at revision `df59cc9` (MIT; SHA-256
  `a8275bb7…7569`). It parses Mednafen save states. `palette_live.py`
  reads section `VDP2`, variable `CRAM` (4,096 bytes, `uint16` elements,
  stored little-endian on this host) and swaps the words to Saturn order.

### Why colour RAM comes from save states

The agent build has no colour RAM space. `spaces` lists `physical`,
`workraml`, `workramh`, `scspram`, `scspmprog`, `scsptemp`, `scspmems`,
`dspprog`, `backup`, `vdp1vram`, `vdp1fb0`, `vdp1fb1` and `vdp2vram`. The
`physical` space reads 0x05F00000 (and 0x25F00000, 0x05E00000,
0x05C00000, even 0x06004000) as zeros in a live round, so it is not usable.

Validation of the save-state path, at one paused moment (`x-live.mc0`
loaded, halted): the agent's `workramh` (1 MiB) and `vdp2vram` (512 KiB)
reads equal the same regions extracted from that state file (both `True`).
The CRAM words were then checked against the screen: every changed pixel
between the stock control and each candidate screenshot is one of the five
poked colours, and the 8-bit pixel values equal the 5-bit levels shifted
left 3 (for example `FB0C` = (12, 24, 30) shows as (96, 192, 240)).
`CRAM_Mode` in the state is 1 (2,048 RGB555 colours).

Limitation: the CRAM region itself was not validated against a direct dump
of the same paused moment, because this build has no debugger space that
can read colour RAM. Only the parser was validated directly, on `workramh`
and `vdp2vram`. The CRAM words rest on indirect evidence: the screenshot
pixels match them, and the five live banks equal the `PL1E0.Z` set bytes
exactly (see FIGHT_PALETTE). This does not meet the AGENTS.md
save-state rule in full. A stock Mednafen debugger CRAM view, or an agent
build with a CRAM space, would close the gap.

## Checkpoint (default image)

```sh
R=$PWD/local/evidence/EXP-0047/task3-run
DEF="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
mkdir -p $R; bash research/experiments/EXP-0028/launch.sh $R "$DEF"; sleep 3
cp local/evidence/EXP-0046/default-p1/roster-training.mc0 $R/   # default-image Training roster
./invenv.sh python -B research/experiments/EXP-0028/pads.py $R ck "load roster-training" \
  "idle 2" "cell 0a" "idle 30" "read 0604F626 1" "save task3-bison-cell-default" snap \
  | tee $R/checkpoint.log
cp $R/task3-bison-cell-default.mc0 local/evidence/EXP-0047/checkpoints/
```

`read 0604F626` printed `0a` (M. Bison's cell). Two Start presses from this
state gave fighter `1e` in every leg below.

## Commands

```sh
L="./invenv.sh python -B research/experiments/EXP-0047/palette_live.py"
for b in x a b c y z; do $L live $R $b task3-bison-cell-default $b > $R/live-$b.log; done
$L live $R at6 task3-bison-cell-default a > $R/live-at6.log          # trace leg (final script)
bash -c 'P="./invenv.sh python -B research/experiments/EXP-0047/palette_live.py poke $R"
$P stock x-live
$P g1-kick x-live 8=BBD2 9=9B0E A=9A8A B=9206 C=8942
$P g2-classic x-live 8=AB08 9=A286 A=9A04 B=9182 C=8900
$P g3-forest x-live 8=A266 9=9A04 A=9183 B=8D21 C=84C0'           # logs: $R/poke-*.log
S="./invenv.sh python -B research/experiments/EXP-0047/palette.py swatch"
$S build/EXP-0047/task3-cram-stock.bin E00 16 local/evidence/EXP-0047/green-g2-classic-swatch.png \
  8=AB08 9=A286 A=9A04 B=9182 C=8900                                  # and likewise for the others
./invenv.sh python -B research/experiments/EXP-0047/palette.py find \
  build/EXP-0047/task3-cram-x.bin E02 30 build/EXP-0045/image-files/{0.BIN,PL1E_CHA.BIN,PL1E0.SET,PL1E0.Z,PL1E1.Z}
# -> 0.BIN, PL1E_CHA.BIN, PL1E0.SET: none; PL1E0.Z and PL1E1.Z: 0x5B2E 0x5CCE
kill "$(cat $R/mednafen.pid)" "$(cat $R/fifo-holder.pid)"
```

The `live` legs ran before the trace options were added (the first six
legs also tried a `physical` CRAM read, which returned zeros; their CRAM
files were then rewritten from the saved states). The `xt`, `at`, `at2`
to `at5` legs are the trace iterations; `at6` is the final script.

## Results

### FIGHT_PALETTE

P1 Cammy's body palette is colour RAM bank `0x700` (CRAM bytes
`0xE00`–`0xE1F`, 16 colours), part of a 5-bank block `0xE00`–`0xE9F`
(colours `0x700`–`0x74F`). The source is `PL1E0.Z`, loaded at
`0x060A2C00`:

| Variant | `PL1E0.Z` offset | RAM | Size | Banks |
| --- | --- | --- | --- | --- |
| 0 (punch) | `0x5B2C` | `0x060A872C` | `0xA0` | blue body, effects, red body, effects, effects |
| 1 (kick) | `0x5C8C` | `0x060A888C` | `0xA0` | green body, effects, blue body, effects, effects |

In every leg all five live CRAM banks equal the selected set byte for byte
(set 0 for X, Y, Z; set 1 for A, B, C). Set 1 starts `0x160` bytes after
set 0. Banks 3 and 4 are identical in both sets. `PL1E1.Z` holds the same
`0x2C0` bytes at the same offsets. The default image's `PL1E0.Z` differs
from stock (`build/EXP-0041/files/PL1E0.Z`, 83,803 bytes,
SHA-256 `276e5a2ecb17671686f61266cf309f0207cf12d68e5236bc64e23eced378b474`) only at `0x531C`–`0x5363` (the win quotes), so these palettes
are stock data. The 15-word body bank (colours 1–15) is not in `0.BIN`,
`PL1E_CHA.BIN` or `PL1E0.SET`.

Body bank `0x700`, variant 0, with the parts seen on screen:

| Index | Word | RGB555 | Part |
| --- | --- | --- | --- |
| 0 | `B20C` | (12, 16, 12) | transparent |
| 1 | `8842` | (2, 2, 2) | outline |
| 2–7 | `D35E C2DE B25C A198 9110 808A` | | skin and boots ramp |
| 8–C | `FB0C E28C CA08 B184 A100` | (12,24,30) … (0,8,8) | leotard, beret, leg marks |
| D | `815E` | (30, 10, 0) | gauntlets |
| E–F | `DBDE 83DE` | | hair |

The game keeps a CRAM shadow at `0x06053C0C` (P1 bank `0x06054A0C`) and an
upload flag at `0x06053C06`. Other RAM copies of the bank:
`0x06063DA4` (the restore copy, written by `0x0602A4DE`, read by
`0x0602A51A`), `0x0609F2A4`, `0x06055A0C` and `0x06055E0C`.

The ID ≥ `0x18` table (`0x060437A0 + [0x0604F1AC + 2*ID]`, Cammy
`0x06043DA0`/`0x06043E00`) is **not** the fight palette. Its 96-byte blocks
are not in any live CRAM dump. The code at `0x0602ABD8` copies that block
(plus `0x60 * [slot+0xCC]`) to the shadow at bank `+0x40` during round
setup. That is the portrait path EXP-0025 found.

### VARIANT

Slot byte `+0xCC` (P1 `0x0604F650`) holds the variant: 0 after an X, Y or
Z confirm, 1 after A, B or C (all six legs; three byte-identical
screenshots per group). Variant 0 is the blue leotard, variant 1 is the
stock green leotard (`a-live.png`). There are two variants, not six.

The overlay entry (`0x060A2C2E`–`0x060A2C58`), when `slot+0xC5` is set,
passes `0x060A872C` to the loader `0x0608168E`. It passes `0x060A888C`
and sets `+0xCC` to 1 when the opponent is the same fighter with variant
0 (the mirror rule). That loader was not called in a Training round. The
routine that copies the body banks at round start was not found: no CPU
write to `0x06054A1C` or `0x26054A1C` and no `0x06037E34` copy from the
sets was logged. The fight later reloads banks 3–4 from
`[0x0600C060] + 0x60` (`0x060284CE`, `0x0601F880`). `[0x0600C060]` is
`0x060A872C` for both variants.

### Green candidates (RAM pokes)

Each poke restores `x-live.mc0` (variant 0, live Training round, P1
idle; session frame 2454 when saved) and writes the shadow words, then
sets the upload flag (old value `01`). Indices 8–C change. The outline
(1), skin and boots (2–7), gauntlets (D) and hair (E–F) stay stock. The
CRAM diff against the unpoked control is exactly colours `0x708`–`0x70C`
for every candidate, and the poke is still there 120 frames later.

| Address | Old | G1 kick | G2 classic | G3 forest | Purpose |
| --- | --- | --- | --- | --- | --- |
| `0x06054A1C` [8] | `FB0C` | `BBD2` | `AB08` | `A266` | leotard highlight |
| `0x06054A1E` [9] | `E28C` | `9B0E` | `A286` | `9A04` | leotard light |
| `0x06054A20` [A] | `CA08` | `9A8A` | `9A04` | `9183` | leotard mid |
| `0x06054A22` [B] | `B184` | `9206` | `9182` | `8D21` | leotard shade |
| `0x06054A24` [C] | `A100` | `8942` | `8900` | `84C0` | leotard dark |
| `0x06053C06` | `01` | `01` | `01` | `01` | upload flag |

- G1 kick: the body words of Cammy's own variant 1 (`PL1E0.Z` `0x5C9C`),
  bright lime. Variant 1 also changes index 7 (`808A`→`800A`) and D
  (`815E`→`80DE`); G1 keeps those stock.
- G2 classic: mid green, (8,24,10) (6,20,8) (4,16,6) (2,12,4) (0,8,2).
- G3 forest: dark green, (6,19,8) (4,16,6) (3,12,4) (1,9,3) (0,6,1).

G2 and G3 are new ramps chosen here. No palette data from another game
was used.

Evidence in `local/evidence/EXP-0047/`: `green-stock.png` (unpoked
control at the same moment), `green-g1-kick.png`, `green-g2-classic.png`,
`green-g3-forest.png`, their `-zoom.png` (3×) and `-swatch.png` (bank
`0x700`, white bar under changed colours, words in `-swatch.txt`), and
`green-sheet.png` (stock, G1, G2, G3 side by side).

GREEN: Colin chose G2 (2026-12-08).

## Limits

- CRAM is validated only indirectly: screenshot pixels and byte equality
  with `PL1E0.Z`. There was no direct dump of the same paused moment (see
  Setup).
- Indices 8–C also colour the beret and the leg markings, so the beret
  turns green with the leotard. A red SSFII beret needs a sprite change,
  not a palette change.
- The HUD face at the top of the screen uses bank `0x700` too and turns
  green.
- These are shadow pokes. A disc change would edit `PL1E0.Z` and
  `PL1E1.Z` at `0x5B3C` (set 0, indices 8–C) and maybe `0x5CDC`
  (set 1's copy of the blue body). Variant 1 is already green.
- Only P1, Training, the BIRTHDAY stage and idle frames were checked.
  P2, mirror matches, supers and hit effects were not.

## For research_log

- Rejected: the agent's `physical` space reads VDP2 colour RAM. It returns
  zeros for 0x05F00000 and every other address tried.
- Rejected: `0x06043DA0`/`0x06043E00` (the ID ≥ `0x18` table) is Cammy's
  fight palette. Those blocks are not in live CRAM. The fight bank comes
  from `PL1E0.Z` `0x5B2C`/`0x5C8C`.
- Rejected: each of the six confirm buttons gives its own colour. Punches
  give variant 0 and kicks give variant 1.
- Rejected: `0x0608168E` loads the fight palette in Training. It was not
  called; it runs only from the overlay entry when `slot+0xC5` is set.
- Inconclusive: the round-start copy of the body banks into the shadow.
  It was not a CPU write to the shadow word and not a `0x06037E34` copy.

## Hashes

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `build/EXP-0045/image-files/0.BIN` | 291368 | `6e7889b54688b5a19e47fe289c4c99f69fb19f6a677a15489522b613e77a6c95` |
| `build/EXP-0045/image-files/PLAYER.Z` | 169632 | `0c66d56cfb78f3ba7949cbbd14bfe68f8c3b5118727700fc5d2c3ce0ee88e197` |
| `build/EXP-0045/image-files/PL1E0.Z` | 83803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |
| `build/EXP-0045/image-files/PL1E1.Z` | 83803 | `8d0628024cdb529a0939b3f2541199e1c419403271414dfc78ed97b12ab49b1a` |
| `build/EXP-0045/image-files/PL1E_CHA.BIN` | 404000 | `26e375f4dab56c4601794c760a56f3671deb30bdde5f74afe4719db676a0c56f` |
| `build/EXP-0045/image-files/PL1E0.SET` | 92160 | `c822ef630c2f61f2956e3f442e6db13569e603a09c9922cd576060ae1a9064c4` |
| `local/evidence/EXP-0046/default-p1/roster-training.mc0` | 2002267 | `cc81d68efd515c28e32ae2082dec615f7a1f8edbe26b42ab047acf61636d784a` |
| `checkpoints/task3-bison-cell-default.mc0` | 2031760 | `696f5e1f0087ddd0c970b9a4994dbd8dbe2d3ea3622277e3d208d18594d84b4d` |
| `task3-run/checkpoint.log` | 790 | `5bd6619fb285590a83673e672bf23a30e0d947f8cae043bcd96b83b5bbda129f` |
| `task3-run/x-live.mc0` | 2400547 | `59f2f12df97ae8d5b3a48256c1004f085cb0126d914164039a6852f0d293fa98` |
| `task3-run/a-live.mc0` | 2400569 | `1c8bd3f6339d8f167c2fd1bb491a3287a825dd3b4ce0945a605abe1f7fdcd09b` |
| `task3-run/x-live.png` (= y, z) | 31834 | `deb25aa54d2870f5c90208d4773b1f4656522ed81031d5be065e1b49a88e910f` |
| `task3-run/a-live.png` (= b, c) | 31832 | `d0ebf990f8d3c4df858bbcbc7e291d0322feca9b64776049e7beda8f61aeba1a` |
| `task3-run/live-at6.log` | 1138 | `8a8d1ee10b3bd86404a705e08cb56a70968bcb8d42d4b0a4ffec9422b192d295` |
| `task3-run/poke-stock.log` | 448 | `71578cd858d6d3e2b582cca1b63fa2d8dafaf6e1c22db84b768b8166efcb7590` |
| `task3-run/poke-g1-kick.log` | 684 | `6bcb7d8d57f77ea2b2caea738d1018128a98b9aab947eabb84b694e959fb62db` |
| `task3-run/poke-g2-classic.log` | 708 | `aa10c234983f82e0af36469d04d3c30143fb168a3edab12778041023d802d46c` |
| `task3-run/poke-g3-forest.log` | 700 | `11c2c5a8c17edd6939f487e1e8ab887965544132df382b2df01daa307dd0c256` |
| `green-stock.png` | 31869 | `d9eb660b6738d4df04b61d4cc71c3f891db22faba4ea6d041f4dde05fc9bbd26` |
| `green-g1-kick.png` | 31878 | `f395659456e439c016b8d5c57557bf29e83b4c6f12d47b2c69a4cfd25322a4a7` |
| `green-g2-classic.png` | 31877 | `8efdca5204ad3422d38257894a16896b84adb5815287adbd8bfad4d28d6a5d3c` |
| `green-g3-forest.png` | 31887 | `f48277a5f22a1441696634c5509d55fb243e4c0d463929cb4976da2c4a442554` |
| `green-sheet.png` | 18663 | `7f263491f733704fb9fd147941f297ef7eb945b13ab26979ee46cc6bbe213d4b` |
| `build/EXP-0047/task3-cram-stock.bin` | 4096 | `4049d69dac164d78d482d6a63fa57367c2e41cbb8ea7451317c68023088f4188` |

Paths without a directory are under `local/evidence/EXP-0047/`. The other
live states, logs, swatches and zooms are in the same directories.

### GREEN (Colin's choice, 2026-12-08)

Colin chose **G2 classic** (mid green; RGB555 levels (8,24,10) (6,20,8)
(4,16,6) (2,12,4) (0,8,2) on body indices 8–C; the words are in the G2
column of the poke table above). The beret stays on indices 8–C, so it is
green too. Colin asked for a red beret as a later task (CAM-016 in
`TASKS.md`).
