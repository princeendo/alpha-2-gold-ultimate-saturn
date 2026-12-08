# EXP-0043 — Cammy's Dhalsim mid-boss scene

Task: CAM-009
Status: IN_PROGRESS
Confidence: HYPOTHESIS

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

## Procedure and exact commands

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
`clear.patch_program(program)`. `records.py` prints both exchanges.

Commands, from the repo root:

```sh
mkdir -p local/evidence/EXP-0043 build/EXP-0043
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B -m research.experiments.EXP-0027.build_combined \
  local/disc_images/saturn_gold_us build/EXP-0043/image local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
  > local/evidence/EXP-0043/build-default.log 2>&1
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
