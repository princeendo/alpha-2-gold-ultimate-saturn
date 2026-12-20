# EXP-0043 — Cammy's Dhalsim mid-boss scene

Task: CAM-009
Status: DONE
Confidence: SUPPORTED (Mednafen, P1, no cart and 4 MiB; the trigger poked `+0xE4`; D with no cart only)

## Observation and hypothesis

CAM-008 (EXP-0042) gave Cammy (ID `1E`) a pre-final Bison demo through her own
pack `BDMUS1E.PAK`, built from Rose's (ID `09`) pack. Rose's pack has no
Dhalsim portrait. Birdie's (ID `08`) stock pack holds Bison (k = 1), Dhalsim
(k = 2) and Shin Akuma (k = 3) portraits, and the stock tables give him
Dhalsim as the rival (`0x0604B5B0[08]` = `0F`, scene `0x0604B472[08]` = `08`).

Hypothesis: a pack built from Birdie's, with Cammy's 30 cropped roster cells
in place of his own 30 cells and a layout block that also carries Dhalsim's
five-record dialogue, can serve both Cammy's Dhalsim mid-boss scene and her
Bison final. Later parts add the 0.BIN code and the emulator runs; this part
is the static build.

## Controlled change and prediction

Part 1 changes the pack builder only (`research/experiments/EXP-0042/demo_pack.py`,
`demo_data.py`). Prediction: Birdie's k = 1, 2, 3 records render Bison,
Dhalsim and Shin Akuma, and Cammy's own record, built into the pack at cells
1..30, renders the same face as EXP-0042's `crop-c2r0.png`.

## Inputs, tool versions, and configuration

Release image files extracted to `build/EXP-0042/default-files`:

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `0.BIN` | 291368 | `58415866a17c4f74b468955ba9b4c5fcb88ca1c5652531cb7aa7472308e728b4` |
| `BDMUS08.PAK` | 38912 | `e84bc4077d9eeeff67f1392d1d5b33889b71c6a6e04e153995dc7ebbfc870691` |
| `BDMUS0A.PAK` | 38912 | `e8c42ba820822c75fb7d34ccdae93ee24e585256cdcbff898e532deab3c15dda` |
| `BDMUS0F.PAK` | 38912 | `a85167ea01de673b6913413e3cf63a452987ddd7f1425d53d1ee0ccec4a38482` |

`local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin`:
`8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e`.

Tool versions (Parts 1 and 2): Python 3.13.13 (`./invenv.sh python
--version`), uv 0.11.7 (`./invenv.sh` runs `uv run --project`), and the Night
Warriors Deluxe SH-2 assembler (`tools/sh2/asm.py`) at commit `876cd71`
(`876cd71192cd0c6e6df979bf402169d14db3471d`), a read-only sibling checkout at
`../night_warriors_deluxe`. Part 3 tool versions are under its own Inputs.

## Part 1: Static build

Birdie's pack (`BDMUS08.PAK`, `0x9800` bytes; chunks `(0, 0x1820) (0x2000,
0x4000) (0x6000, 0x900) (0x7000, 0x20C0)`, transfer list `0x06045638` = Bison's
`CAMMY_XFER_LIST`). Records: layout `0x0604B6B0[08]` = `0x06071D90`, frames
`0x0604ECC0[08]` = `0000 0050 0078 00C4`, box `0x0604EDF4[08]` = `0x00F0`.
k = 0 own (30 cells, `0x01..0x1E`), 1 Bison (29, `0x1F..0x3B`), 2 Dhalsim (30,
`0x3C..0x59`), 3 Shin Akuma (30, `0x5A..0x77`), box cells `0x78..0x7C`.

Changes:

- `FIRST_CELL` 96 -> 1: Cammy's cells replace Birdie's own cells at chunk-2
  offsets `0x80..0x0F80`. `stock_inputs` checks that no other record or the
  box uses cells `0x01..0x1E`.
- `build_demo_pack(birdie, ...)`: chunk 1 Birdie's, chunk 2 Birdie's with the
  cells replaced, chunk 3 Cammy's human block then Birdie's bytes
  `0x240..0x900`, chunk 4 the layout block.
- `stock_inputs` also checks `0x0604B5B0[08]` = `0F`, `0x0604B472[08]` = `08`,
  and that Birdie's chunk-3 block 1 equals `BDMUS0A.PAK` block 0 (Bison) and
  block 2 equals `BDMUS0F.PAK` block 0 (Dhalsim).
- `layout_block` places the final dialogue, then `DHALSIM_TURNS` (speakers
  `00 00 01 01 00 FF`); `DemoAddresses` gains `rival_records`, `rival_speakers`.

Real-input check, from the repo root:

```sh
PYTHONPATH=. ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python \
  research/experiments/EXP-0042/render_crop.py --records \
  build/EXP-0042/default-files \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin build/EXP-0043
```

`stock_inputs` ran against the real files without a `ValueError` (Bison 29
cells, Dhalsim 30, Shin Akuma 30, own 30).

## Observed result and evidence

Images are in `build/EXP-0043/` (git-ignored), 4x scale, looked at one by one:

| PNG | SHA-256 | Shows |
| --- | --- | --- |
| `birdie-k1.png` | `806ec12a08d6bb35fba5d40fc0d4463eeeee1ad7fa536c29ceee02f94e10309c` | M. Bison: red cap with the badge, scowling face |
| `birdie-k2.png` | `8ef96b12e55363160943ccce771febb0ccd927e21a3ff399b12369ac64100e8e` | Dhalsim: head tilted, red face stripes, skull necklace |
| `birdie-k3.png` | `46fea470c64875aac6b735ed7670380932db3ac120dcd4e2c8ff4061de823cbe` | Shin Akuma: pink hair, dark face, purple robe |
| `cammy-k0.png` | `c8acdb3fc24043c8ecd010e39fdb44d6e6f8569f367bc35145945306e785b479` | Cammy: blond, blue beret, blue eyes; byte-identical to EXP-0042's `crop-c2r0.png` |

## Conclusion and uncertainty

Part 1 confirms the static pack contents match the prediction. Nothing has run
in the game yet: the 0.BIN changes (rival entry, `cammy_scene`, challenger
guard) and the emulator gate are later parts.

## Reproduction

Run the command above, then the tests:
`./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q tests/unit/test_exp0042_pack.py tests/unit/test_exp0042_data.py`.

## Part 2: Built image

`build_combined.py` `WANTED` gains `BDMUS08.PAK` and `BDMUS0F.PAK`, which
`stock_inputs` reads (the first build stopped with `KeyError: 'BDMUS08.PAK'`
until they were added; neither file is written to the image). The help text now
mentions the Dhalsim mid-boss. `tests/unit/test_int001_merge.py` pins
`DEMO_CAVE2` (`0x0600BCAA`, 78 bytes, checked against `assemble_cave` in
`test_exp0042_hooks.py`), checks that the rival-entry byte and the two literals
(`0x0604B5CE`, `0x06024440`, `0x0601EABC`) lie outside every span, and (when
the pinned disc is under `local/`) that the `skip` 0.BIN equals
`clear.patch_program(program)`. `records.py` prints both exchanges. The span list at
first left out EXP-0030's cave (`0x0600BC80`, 42 bytes, which ends where
`DEMO_CAVE2` starts) and its branch hook (`0x0601F8CC`, 16 bytes), so a
collision there went unnoticed by the test (the builder's `FF` checks still
guarded it). Since the Part 4 review the test reads both from
`EXP-0030/build_music.py`: the cave is a span and the hook joins the
single-site check, which now also checks the sites against each other. With
`DEMO_CAVE2` moved to `0x0600BCA0` the overlap check now reports
`('cammy stage music', 'cammy demo lookups')`; before, it reported nothing.

Commands, from the repo root:

```sh
mkdir -p local/evidence/EXP-0043 build/EXP-0043
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B -m research.experiments.EXP-0027.build_combined \
  local/disc_images/saturn_gold_us build/EXP-0043/image local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
  > local/evidence/EXP-0043/build-default.log 2>&1
# Writes local/evidence/EXP-0036/build-release.log itself (build() redirects
# the builder's output to "$ev/build-$name.log", with name = release), so no
# shell redirect is added. Not rerun for this write-up.
bash research/experiments/EXP-0036/release.sh build
./invenv.sh python -m tools.disc.iso9660 "build/EXP-0043/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract build/EXP-0043/image-files > build/EXP-0043/image-track1.json
./invenv.sh python -B research/experiments/EXP-0042/records.py build/EXP-0043/image-files/BDMUS1E.PAK \
  > local/evidence/EXP-0043/records.log
```

| Image | Track 1 SHA-256 |
| --- | --- |
| default (`--cammy-demo final`), `build/EXP-0043/image` | `effdbe1fe68fe8543d8533ae7906b43feab495a75d9c2e5e35b5b8c7d9db907f` |
| release (`--cammy-demo skip`), `build/EXP-0036/release` | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` (as required) |

The default build had no merge conflict. In its extracted files `PL1E0.Z`
(`f8ce5abf...`) and `PL1E1.Z` (`8d062802...`) are byte-identical to
`build/EXP-0042/default-files`. `BDMUS1E.PAK` is `0x9800` bytes and its
chunk 2 `[0x80:0xF80]` equals Cammy's 30 cropped cells. `records.log` prints
the five Bison records (`m01..m05`) and the five Dhalsim records (`r01..r05`),
each with 2 or 3 lines of at most 32 characters. This is a static check; the
emulator runs are later parts.

## Part 3: Acceptance gate (2026-12-08)

Emulator runs A–D of the CAM-009 gate (plan Task 4) on the default image
built in Part 2. All runs are P1. No code, pack or disc byte changed for the
gate. Evidence tier: emulator (Mednafen 1.32.1 agent build, EXP-0025
`launch.sh`, `-sound.volume 0`) and static (hashes). There is no hardware
result: physical sign-off is Colin's.

### Inputs

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Track 1 (`build/EXP-0043/image/`) | 481327392 | `effdbe1fe68fe8543d8533ae7906b43feab495a75d9c2e5e35b5b8c7d9db907f` |
| Track 2 | 8662416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| `0.BIN` (extracted) | 291368 | `71484d5188c2966d9a0171860ba46466e9333579993719fdff610cc0fb0af983` |
| `BDMUS1E.PAK` (extracted) | 38912 | `ddcf2686c711b02ff6ca4e8a5287dba21bcdcc66339133a365d5089f2266c7e7` |
| `local/evidence/EXP-0043/records.log` | 979 | `d76bb7910a1fd44aaf40660dd9794a568f1bf8b71ef3fe84775711da95232d95` |
| `local/evidence/EXP-0043/build-default.log` | 12621 | `f129e1007f16f4d0cfce178a696f287da1d8b43a1c70af8cbf9fb19d18999d04` |

The `0.BIN` and `BDMUS1E.PAK` hashes equal the build log's `patched` and
`added` lines. Static reads of the extracted `0.BIN`: `0x0604B5CE` = `0F`,
literal `0x06024440` = `0600B990`, literal `0x0601EABC` = `0600BCBC`
(`challenger_guard`, inside `DEMO_CAVE2`). Expected records, from
`records.log`: final `0607123C`, `06071250`, `06071264`, `06071278`,
`0607128C`; rival `060713D4`, `060713E8`, `060713FC`, `06071410`, `06071424`.

### Harness adaptations

- **One driver.** [midboss.sh](midboss.sh) has four modes: `gate` (A, B),
  `rival` (stock fighter's poked rival trace), `cont` (C) and `count` (D
  rival-check hit count). It follows `gate.sh`: `launch.sh`, `arcade_run.py
  select cammy` (no `--unlock`, as `gate.sh`), then `observe.py clear 60000
  'load fight1-active' win`, stopped 5 s after `clear-vs0a.mc0` appears.
- **Rival checkpoint.** `clear-vsXX.mc0` is saved when the fight against `XX`
  goes live, so a poke there is seen by the rival check after that fight is
  won. The driver takes the first `clear-vsXX` by file time; it stops if that
  is `clear-vs0f` (no checkpoint before Dhalsim). `arcade_run.py` also prints
  the course route, which agrees with the checkpoint order.
- **Continuation label.** Step 1.3's session continuation uses the label
  `after`, not `clear`, so the Step 1.1 checkpoints are kept. Its stop file is
  `after-vs0a.mc0`. It saves `after-vs0f.mc0` when the Dhalsim fight goes
  live: that is the rival-fight checkpoint run C needs (controller ruling R3).
  The final is traced from the pre-final `after-vsXX` (second-last by time),
  so the final follows the route that included the rival.
- **B runs Step 1.3 too** (needed for its pre-final checkpoint) and Step 1.5.
- **C and its control** run in their own directories from a copy of the
  checkpoint, with `gate.sh cont`'s steps (`observe.py cont 4000 'load CK'
  lose 'at 1.3.1.6=start' 'until 1.1.2.0'`, `fight.py roster` keys,
  `observe.py reselect 15`, `demo_trace.py retry reselect-s001 12000 win`).
  Bison keeps his cell with `idle 7` in place of the two Start presses (the
  Rose variant in `gate.sh`). The control's rival-fight checkpoint
  (`bison-rival/after-vs03.mc0`) comes from `midboss.sh rival`, which is also
  run D.2.
- **C, longer trace (fix round 1).** `gate-c`'s 12,000-frame retry trace
  stopped on the map after `NEXTUS0F.PAK` (frame 13,721), before Cammy's
  course fight against Dhalsim. `gate-c-long` repeats only that trace with a
  20,000-frame budget: `launch.sh` (no cart), then `demo_trace.py retry
  reselect-s001 20000 win` from a copy of `gate-c/reselect-s001.mc0`. Its
  first twelve `NEXTUS`/`rival-check`/`STAGE` hits equal `gate-c`'s (frame
  numbers differ because the emulator restarted).
- **D rival-check count.** `observe.py` does not log `0x0602431C`, so
  `midboss.sh count` traces `demo_trace.py count fight1-active 60000 win`
  (no poke) from the `cammy_checks.sh` run's `fight1-active.mc0` to the end
  of the final demo.
- **Stage-independent portrait check.** A's and B's rival fights are on
  different stages (A: `STAGE0E.PAK`, B: `STAGE0F.PAK`; the rival fight uses
  the course stage, as in stock: EXP-0041's Bison rival loaded `STAGE00.PAK`
  for opponent `03`), so `cmp.py` counts stage pixels in every region.
  [portrait_mask.py](portrait_mask.py) compares only the opaque portrait
  pixels: those equal in two shots of Cammy over two stages.
- **Gen.** `observe.py` names a checkpoint whenever P2's ID changes in a live
  round. Gen (`11`) changes to `13` mid-round (his second style), so the D
  Cammy run has a `clear-vs13.mc0` that is not a route entry.

### Observed

Runs: A `gate-a`, B `gate-b`, C `gate-c` and `gate-c-bison`, D
`cammy-none-clear`, `cammy-none-count`, `bison-none-clear`, `bison-rival`.

| Run | Expected | Observed | Result |
| --- | --- | --- | --- |
| A, checkpoints | Route, rival checkpoint before Dhalsim | `selected 1e`; route `02 0E 07 10 04 0F 03 0A`; rival checkpoint `clear-vs02` | — |
| A, rival trace (`clear-vs02`, poke `4F668 05`) | `rival-check` hit; opponent `0F`; `+0x8B` = `1D` | `rival-check` at 28,727 (`PR 0601EA14`, the `challenger_guard` tail-jump; no `shin-check` hit). Fields after: `G+84=01 G+8B=1D G+A9=01`, `G+50=00000004`, `E4=05`. The course opponent was `0E` (`NEXTUS0E.PAK`); the trace ended with ids `(1E, 0F)` | PASS |
| | `pack` R4 = `BDMUS1E.PAK` | `pack R4 0600BEFC … BDMUS1E.PAK` at 29,057 (via `bdmus-load`), then `PL0F0.SET` | PASS |
| | Five draws, speakers `00 00 01 01 00`, `DHALSIM_TURNS` | m01–m05 at `060713D4`, `060713E8`, `060713FC`, `06071410`, `06071424`; speakers `00 00 01 01 00`; flags `02 02 02 02 03`; every line equal to `DHALSIM_TURNS`; `demo-end` at 30,800 | PASS |
| | Cammy on `00` turns, Dhalsim lower right on `01` turns, both boxes (176 sprites, `0x67D0`) | `rival-m01` VDP1 list: 176 sprites, colour `0x67D0`, CMDSRCA `0x8F80..0x8FC0` (Birdie's box cells `0x78..0x7C`), y 48..96 and 144..192. Shots: see below | PASS |
| | Live against `0F`, no exception | `after`: `(1,2,2,1)` with ids `(1E, 0F)` at 30,954; `after-vs0f.mc0` saved; both rounds won. No exception vector in any log | PASS |
| A, route after the rival | Record it | `0F 0E 07 10 04 03 0A`: Dhalsim moved from 6th to 2nd and was not fought again. Eight fights in all | Recorded |
| A, final (`after-vs03`) | The five CAM-008 Bison draws, Bison's portrait, both boxes | `rival-check` hit, `G+8B=08`; `BDMUS1E.PAK`; m01–m05 at `0607123C`..`0607128C`, speakers `01 00 01 00 01`, flags `03 02 02 01 02`, lines equal to CAM-008's (diff of speaker, flag, text). 176 box sprites. `cmp.py` against EXP-0042 `gate-a/final`: 0 differing pixels in all four regions of all five shots | PASS |
| A, to the title | Title | `title`: live `(1E, 0A)`, `ENDING0A.PAK`, `CONGRA.PAK`, `OPENING.BIN`, title `(2,1,0,0)` at 66,481 | PASS |
| B (4 MiB), Steps 1.1–1.5 | Same draws as A; shots compared with `cmp.py` | `Cart: 4MiB Extended RAM`; route `01 0F 08 0E 04 0B 03 0A`, checkpoint `clear-vs01`. The course opponent after `01` was already `0F` (`NEXTUS0F.PAK` at 28,531), so B did not exercise the swap of a course opponent to `0F`; only A did. Rival: `G+8B=1D`, `BDMUS1E.PAK`, the same five records, speakers, flags and lines as A; 176 box sprites. Live `(1E, 0F)`. After route `0F 08 0E 04 0B 03 0A`. Final from `after-vs03`: the same draws as A, 176 box sprites; `cmp.py` final A/B gives stage-animation counts only (`cmp-a-vs-b-final.log`, same pattern as EXP-0042's A/B). Rival A/B `cmp.py` counts are 1,552–5,913 per region because the stages differ; `portrait_mask.py` (5,026 portrait pixels) gives 0 differing pixels in all five rival shots; Dhalsim checked by eye (`rival-m03`). Title at 66,725 | PASS |
| C, Cammy (`gate-c`, from `gate-a/after-vs0f`) | What stock does (the Bison control) | Lost (`CDMLUS0F.PAK`), continue at `(1,3,1,6)`, reselected `1E`. At the reselect checkpoint `G+1C=01`, human `D3=01`. The next pre-fight: `rival-check` hit, which left `G+84=00 G+8B=00 G+A9=00`; opponent `0E` (the course entry), no `BDMUS` load, no demo. The trace then won `0E`, `07`, `10`, `04` (a `rival-check` before each, none chosen). After `04`, `NEXTUS0F.PAK` at 13,721: Dhalsim, whom she lost to, is the next course opponent. The trace stopped at its budget on the map before that fight | — |
| C, Cammy, longer trace (`gate-c-long`, from `gate-c/reselect-s001`) | See the course `0F` fight | Same path to `04`. Before the course `0F` fight: `rival-check` (12,394) chose nothing (`G+84`/`G+8B`/`G+A9` stayed `00`), `STAGE0F.PAK`, `PL0F0.SET`, no `BDMUS` load, no demo-setup or draw; the fight went live against `0F` and both rounds were won. Then `03`, then the final: `rival-check` set `G+8B=08`, `BDMUS1E.PAK`, the five Bison draws (equal to A's `final.log` under `x()`), `demo-end` at 20,249; `G+1C=01` and `D3=01` throughout. No exception | — |
| C, Bison control (`gate-c-bison`, from `bison-rival/after-vs03`) | — | Lost (`CDMLUS03.PAK`), continue, reselected `0A`. `G+1C=01`, `D3=01`. The next pre-fight: `shin-check` and `rival-check` hit, no rival; opponent `00`, the course's next entry, which is Bison's final (`G+54=7`): `BDMUS0A.PAK` and his stock final demo, equal to EXP-0041 `final.log` under `x()` | — |
| C, comparison | Cammy matches the control | For both, the rival scene is not replayed after the continue: the rival check runs but chooses nothing (`+0x1C` and `+0xD3` are now non-zero, two of its conditions) and the course resumes. Bison's next course entry was his final, so the demo he saw is his final's, not the rival's. Cammy's course still holds Dhalsim (`NEXTUS0F` at 13,721 in `gate-c`); in `gate-c-long` that course fight played with no scene and no `BDMUS` load, and her final demo still played. Bison's course has no `03` entry, so the control has no matching course fight to compare | PASS |
| D.1, `cammy_checks.sh` none cammy | Title; stock route, no `0F` inserted; `BDMUS1E.PAK` once, before the final; rival check before each fight | Route `06 11 01 0F 08 0E 03 0A` (Gen's `13` aside, as printed by `arcade_run.py`), 17 `round … win` lines (one extra from Gen's switch), `BDMUS1E.PAK` once (25,370) before `ENDING0A.PAK`, `CONGRA.PAK`, `OPENING.BIN`, title `(2,1,0,0)` at 39,560, then 6,000 attract frames. `count` (no poke, from its `fight1-active`): 7 `rival-check` hits, one per fight transition, each `PR 0601EA14`, none chose a rival (`G+8B` stayed `00` until the final's `08`); `E4` stayed `00`; `BDMUS1E.PAK` once, then the five final draws | PASS |
| D.2, `cammy_checks.sh` none bison, then rival from `clear-vs09` | Draws equal EXP-0041 `bison-shin/rival.log` under `x()` | Route `02 0E 07 10 04 0F 09 14 00` (Shin Akuma `14`), `BDMUS0A.PAK` twice, title at 45,080, no `BDMUS1E`. Rival trace: `shin-check` (`PR 0600BCDA`, from `challenger_guard`) then `rival-check` (`PR 0601EA14`), stock order; opponent `03`, `G+8B=1F`, `BDMUS0A.PAK`, four draws. `diff` of the `x()` output against EXP-0041 `rival.log`: identical | PASS |

What the A shots show (looked at one by one; 352x240):

- `rival-m01`, `rival-m02` (speaker `00`): Cammy's cropped portrait (blonde
  hair, blue beret) upper left, the text inside the upper box, no portrait
  lower right, as in stock before the opponent's first turn.
- `rival-m03`, `rival-m04` (speaker `01`): Cammy still upper left; Dhalsim
  (red face stripes, skull necklace) lower right; text inside the lower box.
  The last character of "a machine." ends at about x = 270, inside the box
  frame next to the portrait.
- `rival-m05` (speaker `00`): both portraits; three lines inside the upper box.
- `final-m01`: Bison lower right, no human portrait, text in the lower box;
  `final-m02`/`m03`: Cammy upper left; as CAM-008 (pixel-identical).

`portrait_diff.py` on A's rival shots: the human area is identical in all
five (`5b97e4dd`); the opponent area differs by 371 px (m01) and 0 (m02)
from m02, and by about 6,800–6,900 px in m03–m05, where Dhalsim is drawn.

### Conclusion (Part 3)

Every item of the Task 4 gate passes in Mednafen. Runs A and B covered no
cart and 4 MiB; runs C (loss and continue) and D (no poke) ran with no cart
only. Part 4 later repeated C and its control with 4 MiB. With the stock conditions met (`+0xE4` poked to 5 before a win, the
Dhalsim bit clear), Cammy's rival check picks Dhalsim, sets `+0x8B` = `1D`,
loads `BDMUS1E.PAK` and shows the five Dhalsim records with her portrait,
Dhalsim's and both boxes; the fight goes live and the route goes on to the
final, whose demo is unchanged from CAM-008. Without the poke she gets no
Dhalsim scene. After a loss and continue on Dhalsim, the rival scene is not
replayed, as for stock Bison: the rival check chooses nothing and the course
resumes. Dhalsim then returns as Cammy's ordinary course opponent (his natural
slot); in the longer trace that fight had no scene, and her Bison final demo
still played. Stock Bison's rival scene is unchanged from EXP-0041.

Not covered: P2 as the human (`arcade_run.py` selects from P1 only), 1 MiB
and other cartridges, Shin Akuma (still skipped for Cammy; superseded by EXP-0066, D-081), what sets
`+0xE4` in normal play (it stayed `00` in every unpoked run), audio, and a
physical Saturn.

### Commands (Part 3)

From the repository root in Bash, after the Part 2 commands.

```sh
cue="build/EXP-0043/image/Street Fighter Collection (USA) (Disc 2).cue"
ev=local/evidence/EXP-0043
m=research/experiments/EXP-0043/midboss.sh
# Phase 1, in parallel (separate run directories):
bash $m gate "$PWD/$ev/gate-a" none        # A: Steps 1.1-1.5
bash $m gate "$PWD/$ev/gate-b" extram4     # B
mkdir -p $ev/cammy-none-clear $ev/bison-none-clear
bash research/experiments/EXP-0027/cammy_checks.sh "$cue" $ev none cammy > $ev/cammy-none-clear/checks.log 2>&1  # D.1
bash research/experiments/EXP-0027/cammy_checks.sh "$cue" $ev none bison > $ev/bison-none-clear/checks.log 2>&1  # D.2
# Phase 2, once the checkpoints exist:
bash $m cont "$PWD/$ev/gate-a" "$PWD/$ev/gate-c" after-vs0f cammy               # C
bash $m rival "$PWD/$ev/bison-none-clear" "$PWD/$ev/bison-rival" clear-vs09      # D.2 trace
bash $m count "$PWD/$ev/cammy-none-clear" "$PWD/$ev/cammy-none-count"            # D.1 count
bash $m cont "$PWD/$ev/bison-rival" "$PWD/$ev/gate-c-bison" after-vs03 bison    # C control
# C, longer trace (fix round 1):
run="$PWD/$ev/gate-c-long"; mkdir -p "$run"; cp $ev/gate-c/reselect-s001.mc0 "$run/"
bash research/experiments/EXP-0025/launch.sh "$run" "$PWD/$cue"; sleep 5
./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py "$run" retry reselect-s001 20000 win > "$run/retry.log" 2>&1
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
# Checks:
x() { grep -v '^data' "$1" | grep ' draw ' | sed -E 's/.*draw //; s/ PR [0-9A-F]+//; s/^R4 [0-9A-F]+ R5 [0-9A-F]+ //'; }
y() { grep -v '^data' "$1" | grep ' draw ' | sed -E 's/.*(m0[0-9] speaker=..) record=[0-9A-F]+ (flag=.*)/\1 \2/'; }
diff <(x $ev/gate-a/rival.log) <(x $ev/gate-b/rival.log)
diff <(x $ev/gate-a/final.log) <(x $ev/gate-b/final.log)
diff <(y local/evidence/EXP-0042/gate-a/final.log) <(y $ev/gate-a/final.log)
diff <(x local/evidence/EXP-0041/bison-shin/rival.log) <(x $ev/bison-rival/rival.log)
diff <(x local/evidence/EXP-0041/bison-shin/final.log) <(x $ev/gate-c-bison/retry.log)
diff <(x $ev/gate-a/final.log) <(x $ev/gate-c-long/retry.log)
for r in gate-a/rival gate-a/final gate-b/rival gate-b/final; do
  ./invenv.sh python -B research/experiments/EXP-0042/vdp1_list.py $ev/$r-m01-vdp1vram.bin | grep 'colr 67D0 size'
done
./invenv.sh python -B research/experiments/EXP-0042/portrait_diff.py $ev/gate-a/rival-m0{1,2,3,4,5}.png
./invenv.sh python -B research/experiments/EXP-0042/cmp.py $ev/gate-a $ev/gate-b rival rival > $ev/cmp-a-vs-b-rival.log
./invenv.sh python -B research/experiments/EXP-0042/cmp.py $ev/gate-a $ev/gate-b final final > $ev/cmp-a-vs-b-final.log
./invenv.sh python -B research/experiments/EXP-0042/cmp.py local/evidence/EXP-0042/gate-a $ev/gate-a final final > $ev/cmp-cam008-vs-a-final.log
./invenv.sh python -B research/experiments/EXP-0043/portrait_mask.py $ev/gate-a/rival-m02.png $ev/gate-a/final-m02.png \
  $ev/gate-a $ev/gate-b rival > $ev/mask-a-vs-b-rival.log
grep -c rival-check $ev/cammy-none-count/count.log    # 7
```

The runs used [midboss.sh](midboss.sh) and [portrait_mask.py](portrait_mask.py)
as committed with this part (not edited after the runs). Routes depend on selection timing, so a repeat run may pick another
checkpoint and route; the driver logs both (`driver.log`).

### Evidence (`local/evidence/EXP-0043/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `gate-a/select.log` | 146 | `c264e02d97d2b45b77062e074e95f7ad45d6fbe3a37736ea77352bc8505ea90b` |
| `gate-a/observe.log` | 19257 | `311a851a95789035e9382734a50bb1eedf1bd9f8e5ba826682469f4769a18b01` |
| `gate-a/clear-vs02.mc0` | 2295454 | `112b4bce108e0d1116919e375116bbd2baf64c1e284e70d88a4e0a76a76da603` |
| `gate-a/rival.log` | 3559 | `d4779f3d8bc065fe6b91f30196713ef8f96646535e5b3a74c437c484dd45ccc5` |
| `gate-a/rival-m01.png` | 23588 | `b07b087b3d9484499f9f0c9428acd24076bccc0b86e1909a47f48c1d54afc004` |
| `gate-a/rival-m02.png` | 23608 | `522f56f1d9062eebcc7e9814544fafa8c8569328b1f57dd4bca9d2237b65bba2` |
| `gate-a/rival-m03.png` | 23797 | `1d86ae422f7c6ea309aa54b5bb87ddb53742082ab2cb64ce2e3bd6e6d479a346` |
| `gate-a/rival-m04.png` | 23912 | `d2977f9e7bd2647246c31f70cba47a4603c24443d9521b73e47c7b2734bcf6f8` |
| `gate-a/rival-m05.png` | 24577 | `98f44a5d55dcfa54704795cc6e068d07b3f80f941b2ecb8111c7ff2168358eb1` |
| `gate-a/rival-m01-vdp1vram.bin` | 524288 | `9a79dc4a59bb074a23fa139060a443c95ad7cd1d06332cf6b4733da3eac04cd4` |
| `gate-a/after.log` | 16947 | `13d46d336b7c6ee98f12762bc9b08e5fac1e9be3c9d99407f9aca911acbfacec` |
| `gate-a/after-vs0f.mc0` | 2440435 | `57a19f13184a112b26d4800f87e17430e3bde6cb8e43905f988ec55422b775d3` |
| `gate-a/final.log` | 3499 | `1d55e59d6ec3aa4d9de6191f038209a02e214a1b182a96834530231012c00a45` |
| `gate-a/final-m01.png` | 20235 | `0cb76693309f232fe3a11a11bded2a786dc176c8b983bbfea8d949c0ed07b367` |
| `gate-a/final-m02.png` | 21064 | `3a5fe8ed1ed5105bfbf90ac2e8768c357de9b15da5a9976c8b5f030ba198bb81` |
| `gate-a/final-m03.png` | 21243 | `38c12aa072116c0415f358e11011ef218d69595a9b23c1e1c6184c6561adb627` |
| `gate-a/final-m04.png` | 20455 | `8e29a51f3a143b304a00fcfe3ffe33aec5fd57886073bf3f321e3a6a5c29f5e4` |
| `gate-a/final-m05.png` | 21302 | `764499dd47722b4df3a4bc2e512d09f62e9c0efa59389bfc95675727a81d57a6` |
| `gate-a/final-m01-vdp1vram.bin` | 524288 | `30e89ff72e7641ffeb527a95cab9bc7e1efe9fc521a13a836e66ad885fd5ea7f` |
| `gate-a/title.log` | 4096 | `fe111c19ae6a21e0133b02d8b6cec896769c9076ded20763334a5f0e32994649` |
| `gate-a/driver.log` | 81299 | `44eaed9ffa6f148b03ec988d4721ff03849e746422cf46e80fcfda33c3c25f72` |
| `gate-a/mednafen.log` | 4205 | `f6c953ec367253de00bd4b4416d0ccd6a253d1f72c3b8f0837d044d1d1d061f6` |
| `gate-b/select.log` | 146 | `64c306215681024edf339b491b79211a5ee32a03f37c42ac7ca1aeb99ada16a9` |
| `gate-b/observe.log` | 19167 | `5f1bfd17b0efbefd2f68430fb213cf9752c7431f0c67bd3448c72e17a18716ab` |
| `gate-b/rival.log` | 3559 | `317f0b2965446dd2a4400114f1fea8eb603b8af7008a52feb018082a18b12847` |
| `gate-b/rival-m01.png` | 22625 | `5e1fab7a262d33898298b6d9b750c9a06aca26fa0ca576b4c89a0ebe9d311d79` |
| `gate-b/rival-m02.png` | 22713 | `6f895476cbeccd37ff71199f7fd260ab7e8322d9c81f7a5ce4f798b14d2d8fa0` |
| `gate-b/rival-m03.png` | 23025 | `7e9c8554401093d042015126d79040fe5ec7d89ec08a4c8355247dc9e8f5c671` |
| `gate-b/rival-m04.png` | 23104 | `2f4dff2b6eb3ba4fa3f1bb17001bd79f34ae19f55d70c1fadb3a4964e5a873ed` |
| `gate-b/rival-m05.png` | 23778 | `3822f49b082597d547118ae102039703ae618141e3ca3698eb533b390d165703` |
| `gate-b/rival-m01-vdp1vram.bin` | 524288 | `e624e0863fd749b518da782fdb4b083dd15b6060ca08c6d7aacd4117a62611b3` |
| `gate-b/after.log` | 16948 | `c56cae49022bff6a42b80695d21db16cfa03b9602879335d480ff62d206c6c8a` |
| `gate-b/final.log` | 3499 | `65b36c5ac2964dd6948d5a80b2b6a21f23d82bd57679b2f9beceb3d3f222bac5` |
| `gate-b/final-m01.png` | 20244 | `e3228b8283a7267a01f2a2835c466bd8e54a2fc053146ddb1b1bfaa72dcd4481` |
| `gate-b/final-m02.png` | 21151 | `d1ac31b259d3fbc88d243ca8cbd6748ff716fd1cd8e018c0e6f6c571f9e43e96` |
| `gate-b/final-m03.png` | 21271 | `46cbee2da4c7d607150f1f47923ae1d1e0a7a3539a6d74c291d2547b3d347978` |
| `gate-b/final-m04.png` | 20350 | `2a5418a3fcec0554366f4d3ddbd28e5f1fa47e4914e1fc9048f41d0d1f2908bb` |
| `gate-b/final-m05.png` | 21181 | `a5c42399ed7e77d925e65014cfa4b411354fb3fab3f672fd4c0d2ff1f04eddbb` |
| `gate-b/final-m01-vdp1vram.bin` | 524288 | `2cc3cdb23401c17785b0940697509c6f9e73555b3cdc0e779e4b0d66643580ea` |
| `gate-b/title.log` | 4192 | `e8fef2089dd98db22d52543852935d089272c264cc20a14e3b999454062cb97e` |
| `gate-b/mednafen.log` | 4218 | `e8aa20b0652d489b4a802ef6beee66da721c50fc4c906d054c598fc386d813fd` |
| `gate-c/cont.log` | 2839 | `1b9f40337bdfb2c89977dba60592cd9565b5db77a668422068c78b7d1bf9a6de` |
| `gate-c/reselect-keys.log` | 1840 | `c2a60a258a1a11ba6b6a1d470e2732aa39182f3e7b87f0f03b8ec2f1283548d7` |
| `gate-c/reselect.log` | 279 | `26638fabeef783823abeebb3f5dba5d15511d2777842d044a8479bd4685882f4` |
| `gate-c/reselect-s001.mc0` | 2456400 | `bc45b1e3a75e2016b2503aa69fdeb131d1e3aba569edeedf808631690fc3717b` |
| `gate-c/retry.log` | 3278 | `4a29c3554d2a061579d6a17fef54a5384dd294130a1354f6c16a292e7bbcf452` |
| `gate-c/mednafen.log` | 3889 | `e4697a6d44fca080b14cec571c380f1bd0d154f121cdf973fc5eb6f45ac4d248` |
| `bison-rival/rival.log` | 3264 | `8ff5000aec5463cd1bd043459a38fbde396b163d87bcec90880e51d8a3f9e41c` |
| `bison-rival/rival-m01.png` | 14311 | `dfff3da389e3cdb6c4efc5abee479463a08bcf14e4a05d0fa22ccd57c1fc34ea` |
| `bison-rival/rival-m02.png` | 15546 | `5c488f77ade96e5c2e0e6ee1429e830d27c09289b7d202f6135c43cb90e397ee` |
| `bison-rival/rival-m03.png` | 15305 | `263c466056f9bbc579ce20f6cee9230c3f9f96c42baee3ef1c8175291c96c8fe` |
| `bison-rival/rival-m04.png` | 15687 | `afd43b1d1eaebb34ce23f44217cbc4f34a73cf2adc49f1ad7f3591190c5ac553` |
| `bison-rival/after.log` | 375 | `7ecad1c29fee5b97205ae076c0766fb6c7cd79cf6dffbf4ab0a8bedfee3ad511` |
| `bison-rival/after-vs03.mc0` | 2342487 | `ea9d9ad5a0e0f7942e8734a4ac52031a2cd85a4fa9ac95a589557706aac20ba8` |
| `gate-c-bison/cont.log` | 2992 | `6307698caa60d5b8b30f6b7548b31d4893eb8350aced038d3d7d28607637d23a` |
| `gate-c-bison/reselect-keys.log` | 1888 | `3ef3ae259310a5abf346080971a5760b4566030cdf23fbba609b89bfcf2a16e7` |
| `gate-c-bison/reselect.log` | 288 | `21690e23504dcaf01d7510590d6a9de31a639d8eb8fd7cb26fa9db891be9dd00` |
| `gate-c-bison/retry.log` | 2946 | `324505e0faa3f71a11e15641d6884d4bd76038f9ab2df2fde94e51f1053e3cd5` |
| `gate-c-bison/retry-m01.png` | 15766 | `29b49cf5a7d5952fcd9a66f3b88cfe6501fc617f9e9e7243650e77c5ebb3ed03` |
| `gate-c-bison/retry-m02.png` | 15853 | `6c0fa3fd25b0f2479758c6c5d36b53c919d50eb578b500141ef7ee6611c061f1` |
| `gate-c-bison/retry-m03.png` | 16435 | `0b9bc1a9ba542fdcaaf29424ceb1c5fa160cb3124b183caf2bf4ef1d255992d0` |
| `gate-c-bison/retry-m04.png` | 16088 | `df144f1e0c3375108e961a622b4a5f20d2e0b0b0d7a6e378f523d653161c169b` |
| `cammy-none-clear/checks.log` | 24553 | `d28da9a9ca78ade6aaa03bf7d2f24cd352b58b5c6944823eb3494c72c560a8f6` |
| `cammy-none-clear/mednafen.log` | 3559 | `dc044c8aacdaf4aae0d41f4de7683760edc924cda56417376f691b58cce49046` |
| `cammy-none-clear/fight1-active.mc0` | 2340953 | `58dc9d709f1cb9fc4ce49d178409921fadfb8d6389be6374ee86673f6b8beeb3` |
| `bison-none-clear/checks.log` | 28536 | `5613dce1371e4d4a34492def19b83f7cda345e947ad50adc9c7d197d8ff93122` |
| `bison-none-clear/mednafen.log` | 3479 | `d34f45c91606740facee192069deff4b12d5b1664c1bf379c6aabb9da400c1dd` |
| `bison-none-clear/clear-vs09.mc0` | 2415429 | `d9e7b986db59d06393b0a33b8f9d442e810bd49aab59d2acc149e4196f7d57c3` |
| `cammy-none-count/count.log` | 7345 | `704e24705a3ffbb5b3e4782aa082e0185a75cbc2716ea9c490314cc42495967e` |
| `cmp-a-vs-b-rival.log` | 275 | `6126054fdc14e954350ccd39bb7a04bf25f4d4534138e6404b86134abbce7cf5` |
| `cmp-a-vs-b-final.log` | 243 | `66b48e5aab9db799280d1c0b8cd7d8ec6b51c86c5302a22655677d0a5a3b7bc4` |
| `cmp-cam008-vs-a-final.log` | 215 | `7af0fb9bb84c0fa09958f456d7c9aecc3ef2363d2ec4738462d2854cffa93438` |
| `mask-a-vs-b-rival.log` | 53 | `c0e0c489fa2b0725065a979e68c9f02e186faee203d2c38b209bc42bbee2a0a7` |
| `gate-a/after-vs03.mc0` | 2343792 | `ddbfaa3f9615ae76afc1160fddc9a74b0523f7356eff7771603686a243068748` |
| `gate-b/clear-vs01.mc0` | 2319719 | `6a19d699e620deeb1e576362dcd9fc748a3f6a24dcde89bf8888165c06a426d6` |
| `gate-b/after-vs03.mc0` | 2297468 | `a8cc654aa1add55a26bb426dc181366ab77b7e5c3f9da26890019f5ba17cbfea` |
| `gate-b/driver.log` | 81604 | `a4facc1d1f18536c66a8cf379acfbbd225317e786602870b1eecd57f64cc401b` |
| `gate-c/driver.log` | 1999 | `d5d6fa6998fdf720c3345269c534ee30fb01ff22e2b23e999e54d79e4b28e8b1` |
| `gate-c-bison/driver.log` | 2041 | `f4394354d9c4016d1ce8b775184107cf3d1b47b8364c83db3db01123cfb03138` |
| `bison-rival/driver.log` | 1478 | `0a06d3f5fd63019c1d7e7a7b346c8def4f57a3f1bf52adec545f888f58558d03` |
| `cammy-none-count/driver.log` | 1304 | `3d1f5bfd0cc788687c7ef8117af01efc1da636d8b6cd29fd3c38b68af1d16ce4` |
| `gate-c-bison/mednafen.log` | 3857 | `13a3a84e93890503cb8fe42e5ab186d398d538f071a72ddf6c36b9f8ef580a19` |
| `bison-rival/mednafen.log` | 3689 | `31230cb203e0bfe3731a3ba4c551fc234d7eb0990af0e4eb953f18ed4fdab69c` |
| `cammy-none-count/mednafen.log` | 3729 | `baf61eddb1c03b4f250cdf4bbd8beb330db22fa77c70b2111944fba223b23c9f` |
| `cammy-none-count/fight1-active.mc0` | 2340953 | `58dc9d709f1cb9fc4ce49d178409921fadfb8d6389be6374ee86673f6b8beeb3` |
| `cammy-none-count/count-m01.png` | 20244 | `e3228b8283a7267a01f2a2835c466bd8e54a2fc053146ddb1b1bfaa72dcd4481` |
| `cammy-none-count/count-m02.png` | 21151 | `d1ac31b259d3fbc88d243ca8cbd6748ff716fd1cd8e018c0e6f6c571f9e43e96` |
| `cammy-none-count/count-m03.png` | 21271 | `46cbee2da4c7d607150f1f47923ae1d1e0a7a3539a6d74c291d2547b3d347978` |
| `cammy-none-count/count-m04.png` | 20350 | `2a5418a3fcec0554366f4d3ddbd28e5f1fa47e4914e1fc9048f41d0d1f2908bb` |
| `cammy-none-count/count-m05.png` | 21181 | `a5c42399ed7e77d925e65014cfa4b411354fb3fab3f672fd4c0d2ff1f04eddbb` |
| `gate-c-long/reselect-s001.mc0` | 2456400 | `bc45b1e3a75e2016b2503aa69fdeb131d1e3aba569edeedf808631690fc3717b` |
| `gate-c-long/driver.log` | 855 | `2906b0c6d07a23b2c7518dd4bd239b6ab3a0aa7e15abfe840f15033518afe212` |
| `gate-c-long/mednafen.log` | 3689 | `40951a71d0a8be05b1f525a4378831a6392cbeea1bdbb118d3c436d69f3ae3bc` |
| `gate-c-long/retry.log` | 7102 | `8a1d60f161593bea1798c08f01c8b365f7b983992f2f6c90149750e90e1b4bef` |
| `gate-c-long/retry-m01.png` | 20235 | `0cb76693309f232fe3a11a11bded2a786dc176c8b983bbfea8d949c0ed07b367` |
| `gate-c-long/retry-m02.png` | 21064 | `3a5fe8ed1ed5105bfbf90ac2e8768c357de9b15da5a9976c8b5f030ba198bb81` |
| `gate-c-long/retry-m03.png` | 21243 | `38c12aa072116c0415f358e11011ef218d69595a9b23c1e1c6184c6561adb627` |
| `gate-c-long/retry-m04.png` | 20455 | `8e29a51f3a143b304a00fcfe3ffe33aec5fd57886073bf3f321e3a6a5c29f5e4` |
| `gate-c-long/retry-m05.png` | 21302 | `764499dd47722b4df3a4bc2e512d09f62e9c0efa59389bfc95675727a81d57a6` |

`cammy-none-count/fight1-active.mc0` and `gate-c-long/reselect-s001.mc0`
are byte copies of `cammy-none-clear/fight1-active.mc0` and
`gate-c/reselect-s001.mc0` (`cmp`). The five `gate-c-long/retry-m0K.png`
shots have the same hashes as EXP-0042's `gate-a/final-m0K.png` below.

External comparison references (hashes recomputed 2026-12-08; each equals
the row in the cited README's evidence table):

| File | Bytes | SHA-256 | Hashed in |
| --- | ---: | --- | --- |
| `local/evidence/EXP-0041/bison-shin/rival.log` | 3300 | `207a4ac9f0d1bc72a6dfe87df5e20bb93e6b2b74f8b5682df49a21455b4e5c3a` | [EXP-0041](../EXP-0041/README.md) Evidence |
| `local/evidence/EXP-0041/bison-shin/final.log` | 3291 | `882c4ff254592f8569df2a26f254ed9d3bdeff0c1218cf57f98f52c74dd3eec0` | [EXP-0041](../EXP-0041/README.md) Evidence |
| `local/evidence/EXP-0042/gate-a/final.log` | 3431 | `209f5b2ca4596904191337cb9613c2153d41e7d774d967f1a968c449f940b905` | [EXP-0042](../EXP-0042/README.md) Part 3 Evidence |
| `local/evidence/EXP-0042/gate-a/final-m01.png` | 20235 | `0cb76693309f232fe3a11a11bded2a786dc176c8b983bbfea8d949c0ed07b367` | EXP-0042 Part 3 Evidence |
| `local/evidence/EXP-0042/gate-a/final-m02.png` | 21064 | `3a5fe8ed1ed5105bfbf90ac2e8768c357de9b15da5a9976c8b5f030ba198bb81` | EXP-0042 Part 3 Evidence |
| `local/evidence/EXP-0042/gate-a/final-m03.png` | 21243 | `38c12aa072116c0415f358e11011ef218d69595a9b23c1e1c6184c6561adb627` | EXP-0042 Part 3 Evidence |
| `local/evidence/EXP-0042/gate-a/final-m04.png` | 20455 | `8e29a51f3a143b304a00fcfe3ffe33aec5fd57886073bf3f321e3a6a5c29f5e4` | EXP-0042 Part 3 Evidence |
| `local/evidence/EXP-0042/gate-a/final-m05.png` | 21302 | `764499dd47722b4df3a4bc2e512d09f62e9c0efa59389bfc95675727a81d57a6` | EXP-0042 Part 3 Evidence |

## Part 4: Loss and continue with 4 MiB (2026-12-08)

A gate review found that run C (loss and continue on Dhalsim) had run with
no cart only, while the CAM-009 criteria ask for win, loss and continue
with no cart and 4 MiB. Part 4 repeats C and its stock Bison control with
the 4 MiB Extended RAM cartridge. The only variable changed from Part 3's
C pair is the cartridge. Same image (Track 1 `effdbe1f…907f`), Mednafen
1.32.1 agent build, EXP-0025 `launch.sh` with `-sound.volume 0`. P1 only.
Emulator evidence only.

### Driver change

`midboss.sh` `rival` and `cont` hard-coded `start "$run" none`. They now take
an optional cartridge (`rival SRC RUN CHECKPOINT [CART]`, `cont SRC RUN
CHECKPOINT FIGHTER [CART [FRAMES]]`); `cont`'s retry budget is the optional
`FRAMES`. The defaults (`none`, 12000) give Part 3's commands unchanged. A
checkpoint must be loaded with the cartridge it was saved with, so each run
passes `extram4`. Each Mednafen log reads `Cart: 4MiB Extended RAM`.

### Inputs

- Cammy: `gate-b/after-vs0f.mc0` (run B's live Dhalsim fight, 4 MiB),
  `65a733ff61bf58cdf385c8e44ac273cb85a726d1287c2c1c52cb077ef234a837`.
  Run B's route was `01 0F 08 0E 04 0B 03 0A`: the rival fight was
  Dhalsim's own course slot.
- Bison control: a new 4 MiB stock clear (`cammy_checks.sh … extram4 bison`),
  route `11 0C 0D 06 04 0E 09 00` (Gen's `13` aside), `BDMUS0A.PAK` twice,
  title `(2,1,0,0)` at 45,184. Its rival is traced from `clear-vs09` (the
  same checkpoint as Part 3's control) with the same poke.

### Observed

| Run | Expected | Observed | Result |
| --- | --- | --- | --- |
| C4, Cammy (`gate-c-4m`, from `gate-b/after-vs0f`, 20,000-frame retry) | What stock does (the 4 MiB Bison control) | Lost both rounds (`CDMLUS0F.PAK` at 853), continue at `(1,3,1,6)`, reselected `1E` (roster shot shows Cammy). At the reselect checkpoint `G+1C=01`, `D3=01`, `E4=05`, `G+8B=1D` (left from the rival scene). Next pre-fight: `rival-check` at 2,535 (`PR 0601EA14`) left `G+84=00 G+8B=00 G+A9=00`; opponent `0F` (her course slot, as in B's route), `STAGE0F.PAK`, `PL0F0.SET`, no `BDMUS` load, no demo-setup or draw; both rounds won. Then `08 0E 04 0B 03`, a `rival-check` before each, none chosen. Before `0A`: `rival-check` set `G+8B=08`, `BDMUS1E.PAK` at 20,594, the five Bison draws at 21,189..22,157. The budget ended at 22,307, after m05 and before `demo-end`. No exception | — |
| | Final equal to B's | `diff <(x gate-b/final.log) <(x gate-c-4m/retry.log)`: identical. `retry-m01..m05.png` have the same SHA-256s as `gate-b/final-m01..m05.png`; `cmp.py` gives 0 differing pixels in every region; 176 box sprites (`0x67D0`) | PASS |
| C4, Bison control (`bison-rival-4m`, then `gate-c-bison-4m`) | — | Rival from `clear-vs09`: `shin-check` then `rival-check` (`PR 0601EA14`), `G+8B=1F`, opponent `03`, `BDMUS0A.PAK`; draws equal EXP-0041 `bison-shin/rival.log` under `x()`. Continue from `after-vs03`: lost (`CDMLUS03.PAK`), continue, reselected `0A`, `G+1C=01`, `D3=01`. Next pre-fight: `shin-check`, `rival-check`, no rival (`G+A9=00`); opponent `00`, his final (`G+54=7`): `BDMUS0A.PAK`, four draws equal EXP-0041 `bison-shin/final.log` under `x()`, `demo-end` at 4,507 | — |
| C4, comparison | Cammy matches the control | As with no cart: for both, the rival scene is not replayed after the continue; the rival check runs and chooses nothing, and the course resumes. Bison's next entry was his final; Cammy's was Dhalsim's course slot, played with no scene, and her Bison final demo then played as in B | PASS |

The no-cart and 4 MiB C runs differ only in the course entry after the
continue: in A the rival fight replaced `0E`, so her retry met `0E`; in B the
rival fight was Dhalsim's own slot, so her retry met `0F` again. Neither
replayed the scene.

### Commands (Part 4)

From the repository root in Bash, after the Part 3 commands.

```sh
cue="build/EXP-0043/image/Street Fighter Collection (USA) (Disc 2).cue"
ev=local/evidence/EXP-0043
m=research/experiments/EXP-0043/midboss.sh
# In parallel:
bash $m cont "$PWD/$ev/gate-b" "$PWD/$ev/gate-c-4m" after-vs0f cammy extram4 20000
mkdir -p $ev/bison-extram4-clear
bash research/experiments/EXP-0027/cammy_checks.sh "$cue" $ev extram4 bison > $ev/bison-extram4-clear/checks.log 2>&1
# Then:
bash $m rival "$PWD/$ev/bison-extram4-clear" "$PWD/$ev/bison-rival-4m" clear-vs09 extram4
bash $m cont "$PWD/$ev/bison-rival-4m" "$PWD/$ev/gate-c-bison-4m" after-vs03 bison extram4 20000
# Checks (x() as in Part 3):
diff <(x $ev/gate-b/final.log) <(x $ev/gate-c-4m/retry.log)
diff <(x local/evidence/EXP-0041/bison-shin/rival.log) <(x $ev/bison-rival-4m/rival.log)
diff <(x local/evidence/EXP-0041/bison-shin/final.log) <(x $ev/gate-c-bison-4m/retry.log)
./invenv.sh python -B research/experiments/EXP-0042/cmp.py $ev/gate-b $ev/gate-c-4m final retry
./invenv.sh python -B research/experiments/EXP-0042/vdp1_list.py $ev/gate-c-4m/retry-m01-vdp1vram.bin | grep 'colr 67D0 size'
```

### Evidence (Part 4, `local/evidence/EXP-0043/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `gate-c-4m/after-vs0f.mc0` | 2406774 | `65a733ff61bf58cdf385c8e44ac273cb85a726d1287c2c1c52cb077ef234a837` |
| `gate-c-4m/cont.log` | 2745 | `fcc0d4985b5aac20e303fafb7cf1a900b2a0ae0fde26b5f9d7f66cdc54e88ee4` |
| `gate-c-4m/reselect-keys.log` | 1840 | `653316cc86f821b396c9c9d4cb34cf7bc1ea06f67dca505f5e14b5aa7be0c478` |
| `gate-c-4m/reselect.log` | 279 | `3c5b2897c54da4e396e1e3246a39fac7d6e336d36d4d7079ea3a07d3af9d76c0` |
| `gate-c-4m/reselect-s001.mc0` | 2451158 | `04f97a26956193f9a6045e0eba3d7a879c69118ece3badcc7b402b099bbdff0d` |
| `gate-c-4m/roster-05.png` | 30422 | `6009c9dcdcbf4c68297a30f6179b09ed812ca58899b481cd70cb8e95dab6c4fb` |
| `gate-c-4m/retry.log` | 6780 | `63526075d23a9a2bda31e216b1492c486960b3587fb5d06a2c2cbe5d76f9205b` |
| `gate-c-4m/retry-m01.png` | 20244 | `e3228b8283a7267a01f2a2835c466bd8e54a2fc053146ddb1b1bfaa72dcd4481` |
| `gate-c-4m/retry-m02.png` | 21151 | `d1ac31b259d3fbc88d243ca8cbd6748ff716fd1cd8e018c0e6f6c571f9e43e96` |
| `gate-c-4m/retry-m03.png` | 21271 | `46cbee2da4c7d607150f1f47923ae1d1e0a7a3539a6d74c291d2547b3d347978` |
| `gate-c-4m/retry-m04.png` | 20350 | `2a5418a3fcec0554366f4d3ddbd28e5f1fa47e4914e1fc9048f41d0d1f2908bb` |
| `gate-c-4m/retry-m05.png` | 21181 | `a5c42399ed7e77d925e65014cfa4b411354fb3fab3f672fd4c0d2ff1f04eddbb` |
| `gate-c-4m/retry-m01-vdp1vram.bin` | 524288 | `73cdbd1fdf1719c1eec7efe07b94d9ffe10a8cc1f097b91b94aff0a5b38ece12` |
| `gate-c-4m/driver.log` | 2032 | `32e728de0338f2468db754c4b60b84162085d8a40edbe9bd5eb62eda493e0cac` |
| `gate-c-4m/mednafen.log` | 3926 | `1ccbf73d1fda69e894388b03edd21a0022b3f442409bc64a11f0bdf987f677c7` |
| `bison-extram4-clear/checks.log` | 28740 | `36bb3e963072ad7ca449967ce1956b45deb93ef2d17b021ae2795320d2863a1f` |
| `bison-extram4-clear/mednafen.log` | 3516 | `171d57f0d88a61beb51322acb2f0969fb1718afaf21c61d13f40df9c2a1f5998` |
| `bison-extram4-clear/clear-vs09.mc0` | 2366408 | `af1d7b6eb5e9a0b3898eca8accf5fc9f6194c88e6e0c56d57db835e2605f2f5b` |
| `bison-rival-4m/rival.log` | 3264 | `d4dccea5887a8e8bde5a9304e76164cc776c6cb957d185a2313f917a726ad9da` |
| `bison-rival-4m/rival-m01.png` | 14275 | `5bad435d24d41ffdcb9dd7547160fe8aa1cb6b74044cce23c8e7e0375a0b07f9` |
| `bison-rival-4m/rival-m02.png` | 15505 | `3a2c522d3e93e7af95fa0a5a48cf01405fb4fab39a62eef5b7ad6b8d653d6849` |
| `bison-rival-4m/rival-m03.png` | 15432 | `22cd403e8e563772445d9fe37bf0627d9b06d1a9a46a36c1d81cf15d4a054f74` |
| `bison-rival-4m/rival-m04.png` | 15835 | `fc8fc92790db204fc94a2723f98dc6d94d08c24a73a0a1c438984b12aa06ff77` |
| `bison-rival-4m/after.log` | 375 | `edb2d8deab8f4f7326ddd87eeb353468b58d3e4b4909f66fff655a3e30fba3d3` |
| `bison-rival-4m/after-vs03.mc0` | 2295240 | `b3006261d1e1407f14107df17be2a549fb54a95ca1e8553162bec35117dd2f5b` |
| `bison-rival-4m/driver.log` | 1505 | `82315cb0bd2c58f7fca766e27aa6a58f398fe156cd19fcd26c1b873f97e4c39f` |
| `bison-rival-4m/mednafen.log` | 3726 | `19d7d385ed4bedb0f8fcd7be520294d5d4c7e120ceb30efb41212c359e5db0a4` |
| `gate-c-bison-4m/cont.log` | 2729 | `9cbb528a32ace93b57a6f0b00871a958f8bc100b7b1c9aef0e10eaac228898e0` |
| `gate-c-bison-4m/reselect-keys.log` | 1824 | `ad06d746a57b3e48ad3c5355cbf39347cda7cc77e9b1811921462036c3b58a57` |
| `gate-c-bison-4m/reselect.log` | 276 | `a809eb1650d5fc63c9c56441dfb1f4d0001d08c461e086b4c1ab1b2b77e9fe87` |
| `gate-c-bison-4m/retry.log` | 2942 | `6f329072e678d686c8f0c74149636e3eb8da3f85738847aac91c6205d40e6bff` |
| `gate-c-bison-4m/retry-m01.png` | 15603 | `2cf10d896947bc4b4bef6ee3ccef4661598869523851cf9662d3c6db9bf2e27a` |
| `gate-c-bison-4m/retry-m02.png` | 15853 | `6c0fa3fd25b0f2479758c6c5d36b53c919d50eb578b500141ef7ee6611c061f1` |
| `gate-c-bison-4m/retry-m03.png` | 16437 | `0b1bc54ceee7d32cfa4e21e3aea7443a3fa4a5fd7db789b879fb930eed07dbe5` |
| `gate-c-bison-4m/retry-m04.png` | 16088 | `df144f1e0c3375108e961a622b4a5f20d2e0b0b0d7a6e378f523d653161c169b` |
| `gate-c-bison-4m/driver.log` | 2074 | `10992c62ad5c8b5f2809b9aff7be1175a1594d1eb8e1293e9eca02bc4becf542` |
| `gate-c-bison-4m/mednafen.log` | 3894 | `4d911b8776a2910636fba1bebdf2f227997138c3afb0f72b021aa578bca3632c` |

`gate-c-4m/after-vs0f.mc0` and `bison-rival-4m/clear-vs09.mc0` are byte
copies of `gate-b/after-vs0f.mc0` and `bison-extram4-clear/clear-vs09.mc0`
(`cmp`). The five `gate-c-4m/retry-m0K.png` shots have the same hashes as
`gate-b/final-m0K.png` in Part 3.

## Conclusion

CAM-009 is done in the default image (Track 1 `effdbe1f…907f`; the release is
unchanged, `7671b4fd…`). Parts 3 and 4 pass every gate item in Mednafen
1.32.1, P1 only. Win (A, B) and loss and continue (C: Part 3 no cart, Part 4
4 MiB) ran with no cart and 4 MiB; D (no poke) ran with no cart only. With
the stock rival conditions met Cammy fights Dhalsim after the five supplied
records and then reaches the CAM-008 final. After a rival win that replaced a
course opponent (run A), Dhalsim's later course slot is dropped (8 fights,
Dhalsim not fought twice); in run B the rival fight was his own course slot.
Without the conditions (`+0xE4` stayed `00`; every harness win is on time)
she gets no Dhalsim scene. After a loss and continue the rival demo does not
replay, with either cartridge, as for stock Bison: the rival check runs and
chooses nothing, and the course resumes. In the 20,000-frame retries Cammy
then fought the course's `0F` slot with no scene and no `BDMUS` load
(`gate-c-long` no cart, `gate-c-4m` 4 MiB), won, and reached the Bison final
demo (five draws, speakers `01 00 01 00 01`). Stock Bison's rival scene
equals EXP-0041 with both cartridges. The trigger poked human `+0xE4` to 5,
because what raises it in play is unknown. Not covered: P2, 1 MiB and other
cartridges, Shin Akuma (CAM-010), audio and a physical Saturn (Colin's
sign-off, not done). Recorded in D-059.
