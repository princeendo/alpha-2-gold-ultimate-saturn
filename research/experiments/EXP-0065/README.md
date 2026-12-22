# EXP-0065 — Classic Cammy's green suit and red beret on the WINNER screen

Task: CAM-027 (and the 2026-12-17 classic-Cammy screen audit)
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1 (Arcade P1, no cart and 4 MiB); no
physical Saturn run

## Observation and hypothesis

The 2026-12-17 audit walked every screen of classic Cammy Arcade runs made
before this change (EXP-0061 `classic-none-clear`, EXP-0056
`classic-none-continue`; one shot per main state in `classic-states.png`
`969e4e62…84b9b83f`, and the VS screen and Bison exchange of the EXP-0061 run
in `demo-bison.png` `325ee399…5259626a`, and the continue, GAME OVER and
name-entry figures in `figures.png` `3b60e537…6b4a2dc4`, made by [sheets.py](sheets.py) `0f522e4f…04dab572`)
and listed where classic Cammy appears and what colours she had before this
change (every row was seen on the EXP-0061 image, or the EXP-0056 image
where marked; the WINNER row is now green with a red beret on this
record's image, see Observed result; this run's new-image frames of the VS screen and exchange,
`checks/classic-none-clear/clear-f025953.png` `d64faa4f…6bbf94a1` and
`clear-f026373.png` `4f3af180…66fcabf4`, `clear-f026733.png`
`7264179a…5c259145`, `clear-f027093.png` `b646ccb8…415b8f41`, look the same by
eye):

| Screen (main state) | Classic Cammy before this change | Task |
| --- | --- | --- |
| Fight sprites (`1.2.2.x`) | green suit, red beret | CAM-017, done |
| Timer portrait (fight HUD) | red beret | CAM-020, done |
| Select screen (Arcade; her select portrait is not in these sheets, as the `1.1.2.0` shot has the cursor on Bison; from CAM-018's [EXP-0056](../EXP-0056/README.md)) | green suit, red beret | CAM-018, done |
| Next-battle map (`1.2.4.x`) | green suit, red beret (P1) | CAM-019, done |
| WINNER screen (`1.2.3.5`) | **blue suit, blue beret** (green suit, red beret on this record's image) | CAM-027, this record |
| VS screen before Bison (`1.2.1.1`) | **blue suit, blue beret** | CAM-032 |
| Bison exchange (`1.2.2.0`; Dhalsim's not captured) | portrait **blue suit, blue beret**; fight sprite green, red beret | CAM-028 |
| Continue and GAME OVER figure after a loss (`1.3.1.x`, `1.4.1.0`) | **blue suit**, red beret; green suit once Start is pressed (`1.3.1.7`) (seen on the EXP-0056 image; inferred unchanged in the current image, whose continue path was not run) | CAM-030 |
| Name-entry figure after a clear (`1.4.1.0`) | green suit, **lilac beret**; on the new image the first sampled frame of this run's no-cart new-image clear at `1.4.1.0` (`checks/classic-none-clear/clear-149.png` `e3bcba1f…40c53f34`, frame 40,284) shows a blue jacket and pinker skin with the lilac beret, while 15 frames later (`clear-f040299.png` `aee80663…cf2c1f13`) and the 4 MiB run's entry shot (`checks/classic-extram4-clear/clear-145.png` `311732f3…509507fb`) are green, by eye; in that first frame the whole figure's colours differ (skin and boots too), and none matches a colour of the WINNER banks in `banks-classic/banks.log` (a by-hand comparison, not kept), so it does not look like the hook's banks, but the cause is untraced | CAM-029 |
| Ending panels (`1.5.x`) | Alpha Cammy art (blue) | CAM-031 |

Hypothesis for the WINNER screen: its portrait is the roster portrait's cells
(EXP-0025) with a palette chosen by fighter and colour variant; giving the
beret cells banks of their own and choosing classic colours by the classic
mark makes it match the select screen (CAM-018).

## Controlled change and prediction

[winner_beret.py](winner_beret.py) `585a0efe…858160eb` (the run used
`cbb49225…d042dabb`; only comments, the docstring and `main()`'s printed
listing changed since, and
[rebuild_check.py](rebuild_check.py) shows that `build()` on the control
`0.BIN` still gives the image `0.BIN`, that `build_pack` still gives the control
`CDMWUS1E.PAK`, and that `build_pack` with `winner_cells` then `patch_pack`
still gives the image `CDMWUS1E.PAK`, byte for byte, against built files it
checks are the run's (their SHA-256 values from `build-image.log` and
`build-control.log` are pinned in it): `rebuild_check.py` `a4e94e96…da5752b1`,
`rebuild-check.log` `b2d1e291…c7b58e20`, run by hand after the edits with the
command in Reproduction) (`build_combined
--winner-beret on`, the default with `--select-cue on`):

- **`0.BIN` block A `0x0602A9F4..0x0602AA41`** (78 bytes, stock pinned by
  SHA-256 `a0a511a8…456dff8e` over the loader `0x0602A934..0x0602AB33`
  (entries, both blocks, the pool after block A, the copies and epilogue
  from the resume point, and the head `0x0602AB28..0x0602AB33` of its last
  pool, which holds the RAM base `0x002F1A4C` the hook reads; the rest of
  that pool, `0x0602AB34..0x0602AB4B`, is not pinned, and the hook reads
  none of it), Cammy's
  colour table `0x06043DA0..0x06043E5F` and her offset word `0x0604F1E8`): the
  shared address code. The VRAM
  entry loads its base into r1 and falls into it; for ID `1E` it branches to
  the hook in block B.
- **`0.BIN` block B `0x0602AA78..0x0602AAC3`** (76 bytes): the RAM entry
  (its base into r1, then `bra` to the shared code) and the Cammy hook. The
  hook copies her bank-1 block into bank `0x6F`; copies her bank-1 block, or
  for a set classic mark (`+0x11F` = 1) on the RAM entry the classic beret
  block, into bank `0x6E`; and in that case points r9 at the classic blocks
  before the three stock copies. The entry is told by r1 (its base, kept on
  the stack across the first copy): the VRAM entry is taken when the
  winner's CPU flag (`+0xC5`) is set, the byte at `0x0604630D` (meaning
  unknown) is non-zero, or the challenger flag `0x0604F425` is set (read
  statically from the pinned stock `0.BIN` at `0x0602A9C0..0x0602A9F2`, where
  `0x0602A9C0`/`0x0602A9C6` form the `+0xC5` offset; the
  CPU-flag condition is also shown at runtime, by inference, by the
  `--cpu-winner` leg: with mark 1 read back, its hook copies are stock
  (`06043DC0` into banks 3 and 4, callers `0602AAB2` and `0602AA8C`), which
  the hook does only off the RAM entry; its earlier `05C74E24` copy, caller
  `0602D1EA`, comes from a separate routine at `0x0602D18C` that tests `0x0604630D`, the
  challenger flag and the `+0xC5` flag of the slot at `*(0x0604F3FC)` (static
  reading; the loader tests its own slot's `+0xC5`), so it is consistent with but not the loader's entry; only
  the `0x0604630D` and challenger conditions rest on the static reading). For the pack,
  a CPU winner's victory loader `0x0600DF98` is traced loading a `CDMLUSxx.PAK`
  pack, which holds no classic blob, in recorded runs (EXP-0056
  `checks/checks-classic-cont.log` `a56e606b…c55d88a8`: `0x0600DF98` with P2's slot, then
  `CDMLUS05.PAK`; [EXP-0026](../EXP-0026/README.md)'s losses, per its README (logs archived
  in the 2026-12-05 bundle, not rechecked here), loaded
  `CDMLUS0C`, `0D` and `02`); which palette-loader entry those runs took,
  the `--cpu-winner` leg's pack, and the challenger and `0x0604630D` cases are
  not traced; the hook keeps the stock colours on the VRAM entry either way. Every pool
  literal stays where it was.
- **`CDMWUS1E.PAK`** (EXP-0025's pack): the WINNER layout puts the beret cells
  on palette 5 (bank `0x6E`) and cell 12 on palette 6 (bank `0x6F`); the
  pack's data chunk (loaded to `0x002EB800`) holds the classic colours at
  `0x002EBEC0` (`0x140` bytes, zero before): her three blocks for variant 0
  and then variant 1 (`+0x60` each), with sweater 10–15 and collar 9–15 on the
  CAM-018 greens, then at `+0xC0` (variant 0) and `+0x120` (variant 1) each variant's bank-1
  block (`+0xE0..+0x11F` left zero) with
  9–15 on the CAM-018 beret reds. The colours are the select
  screen's (`EXP-0056/select_cue.py` `SWEATER`, `COLLAR`, `BERET`).
- The layout record grows by its extra runs, so the quote lines in the data
  chunk move and `PL1E0.Z`/`PL1E1.Z` point at them (EXP-0025
  `patch_quotes`).

Byte record against the control image ([changes.py](changes.py)
`feccf801…a85d9844`, `changes.log` `f5ee6929…d71b27df`, which lists every
changed run with its old and new bytes; pinned in `reproduce.sh`, a pin
added after the run and checked against that run's log). `changes.py` diffs
only the four files named to it; that no other file differs follows from
`sectors.log` (four differing sectors) and from reading which file each
sector belongs to, not from a scripted file-by-file check. The four files:

| File | Changed runs (file offset) | Bytes | Purpose |
| --- | --- | --- | --- |
| `0.BIN` | `0x0229F4`+4, `0x0229FC`+70 (block A, `0x0602A9F4`); `0x022A78`+76 (block B, `0x0602AA78`) | 150 | merged address code and the Cammy hook |
| `CDMWUS1E.PAK` | 53 runs in `0x04A007..0x04A18A` (layout record and moved quote lines); `0x04A6C0`+83, `0x04A714`+95, `0x04A774`+44, `0x04A7E0`+32 (classic colours at `0x002EBEC0`, zero before) | 549 | palettes 5/6 for the beret and eye cells, classic colour blocks |
| `PL1E0.Z` | 12 runs in `0x00531F..0x005363` | 13 | quote-line pointers |
| `PL1E1.Z` | 12 runs in `0x00531F..0x005363` | 13 | quote-line pointers |

`0.BIN` original and replacement bytes (SH-2 listing in
[winner_beret.py](winner_beret.py)):

| File offset (address) | Original | Replacement |
| --- | --- | --- |
| `0x0229F4` (`0x0602A9F4`) | `9029 E318` | `D11F 9028` |
| `0x0229FC` (`0x0602A9FC`), 70 bytes | `3233 8B13 9023 6943 00DC 600C 4000 056D 901E 02DC 6123 4200 321C 4208 4208 4200 352C 655D 4501 4500 A04E 395C 9010 04DC 6243 4400 342C 4408 D20F 4408 345C 694D 4900 A041 392C` | `9026 03DC 6033 4300 330C 4308 4308 E018 3203 8B0E 4300 6023 4000 056D 353C 655D 4501 4500 6943 395C 6023 881E 8929 A04B 0009 353C 695D 4900 A046 391C 0009 0009 0009 0009 0009` |
| `0x022A78` (`0x0602AA78`), 76 bytes | `9056 E318 02DC 622C 3233 8B13 9050 6943 00DC 600C 4000 056D 904B 02DC 6123 4200 321C 4208 4208 4200 352C 655D 4501 4500 A00C 395C 903D 04DC 6243 4400 342C 4408 D21D 4408 345C 694D 4900 392C` | `D12D AFBC 0009 2F16 6493 7420 66C3 7604 4A0B 65B3 61F6 6493 7420 9010 00DC 8801 8B07 D025 3010 8B04 D005 390C 6493 7460 7460 66C3 7603 4A0B 65B3 A007 0009 011F FA2A 8120 0009 0009 0009 0009` |

The pack and quote files' changes are layout records, colour data and
moved quote text, made by `build_combined.py` (above); `changes.log` lists
their bytes rather than this record, which keeps the game's text out of
Git. Before and after (control, then image): `CDMWUS1E.PAK`
`f6b50b19…7a55128c`, `c7c3a514…b8a0a1b6`; `PL1E0.Z` `d609cad3…7868db14`,
`78a10df2…976bb9fb`; `PL1E1.Z` `a10c3f8e…637baecd`, `06580492…bfe51725`.

Prediction: classic Cammy's WINNER portrait shows the green suit and red
beret with blue eyes; plain Cammy's banks `0x6E`/`0x6F` equal `0x6C`, so her
portrait is unchanged; every other fighter's palette source (IDs
`0x00`–`0x1F`) is unchanged.

## Inputs, tool versions, and configuration

EXP-0061 default image (Track 1 `8c6db677…bac02140`) and its classic run
states (`local/evidence/EXP-0061/checks/classic-none-clear/clear-vs03.mc0`
`144b0aa4…9daafc39`),
Mednafen 1.32.1 agent build through `EXP-0025/launch.sh` (isolated `gold-us`
profile, dummy SDL, `-sound.volume 0`), no cart unless stated: the binary is
the sibling `cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen`
`2fc3d547…8b0aeaaf` (checkout `bac6fde`, as EXP-0005; Mednafen, GPL, built
with that repo's own agent patches and not changed here; the binary EXP-0025 uses; `GOLD_MEDNAFEN`
overrides it for direct `launch.sh` use; both scripts now unset it and check
the default binary's, config's and BIOS's hashes), the binary for every emulator leg of `reproduce.sh` and `p2_checks.sh` (for the
run this is inferred: its environment was not recorded and the
`mednafen.log` files name only Mednafen 1.32.1, not the binary). `launch.sh` copies the profile config
`local/mednafen/gold-us/mednafen.cfg` `3a049c56…496d9f35` (the port-1
bindings `drive.py` uses) and links its firmware folder, whose BIOS
`mpr-17933.bin` is `96e106f7…3330266f` (the config last changed 2026-11-29; the BIOS file
2026-04-30, its link in `gold-us/firmware` 2026-11-29; all before the run), and builds `live_keys.dylib` with clang against
pkg-config SDL2 (today Apple clang 21.0.0, the run's clang not recorded;
SDL2 2.32.74: the kept `winner/live_keys.dylib` `7d90f276…d0f570ad`, built 2026-12-18 21:09, links
sdl2-compat's `libSDL2-2.0.0.dylib` at current version 3201.74.0). `build_combined.py` writes the image through `EXP-0025/build_arcade.py`'s
`Track`, which imports the sibling `sor_collection_saturn/tools/disc/iso_to_bin.py`
(EXP-0025 names it at `456dbdc`; the file is unchanged to today's
`c7432fd8`; MIT, read-only, not changed), so `build.sh` and `reproduce.sh` need that checkout too.
Python 3.13.13 through `uv` 0.11.7 (`./invenv.sh`, other packages from
`uv.lock`): today's versions; the run's interpreter version was not
recorded (the scripts run with `python -B`, except the three
`tools.disc.iso9660` extractions, which left no run-time bytecode). Extra Python packages
are pinned in the scripts: `build.sh` adds `numpy==2.5.5`, `scipy==1.18.1`
and `pillow==13.0.0`; `reproduce.sh` and `p2_checks.sh` add
`pillow==13.0.0`. `EXP-0025/drive.py` imports the sibling
`night_warriors_deluxe/tools/mednafen` (same checkout, `876cd71`; MIT, read-only,
not changed, as is its `tools/sh2` below), so every
leg that drives the game through `fight.py` or `arcade_run.py`
(`winner_probe.py`, `bank_paint.py`, `winner_banks.py`, `winner_chunk.py`,
`human_mask.py`, `cammy_checks.sh`) needs it too. SH-2 listings
with the sibling `night_warriors_deluxe/tools/sh2` disassembler and assembler
at `876cd71` (read-only, the revision EXP-0025 and EXP-0044 record; EXP-0060
also used it but records no revision); `winner_beret.py`
imports that assembler when it loads, so `build.sh`, `reproduce.sh`,
`equivalence.py`, `rebuild_check.py` and `cell_map.py` need that sibling
checkout, and `test_exp0065_winner_beret.py` skips without it
(`test_exp0065_builder.py` does not need it). Stock `0.BIN`
`01f65b36…bf64537d`, extracted from Track 1 `75207b44…211f60f9` (hashed by hand; no script checks it; the extracted `0.BIN` is the pinned input)
with `tools.disc.iso9660 --extract` into `build/EXP-0065/stock-files/`.
Builder: `EXP-0027/build_combined.py` `f1bd6507…de159cb9` (this change, as
committed; on 2026-12-19 EXP-0066 added `--cammy-shin`, then
`c53e7c9a…4e26c060` (commit `044312e`; its docstring changed again on 2026-12-21), and made `shin` a required argument of
`EXP-0042/build_demo.py`; `build.sh` passes `--cammy-shin off`, which keeps
the old guard bytes; not rerun; the run
used `5311fcc0…f0dde6dd`; only its module docstring changed between that
version and `f1bd6507…de159cb9`, as
recorded when it was edited; no script checks this, as that version was
not kept)
through [build.sh](build.sh) `f61263c4…d1e779b9` (the run's version; on 2026-12-19
EXP-0066 added `--cammy-shin off` to both builds and a comment line, so they
stay as recorded under that option's new default: then `dd00b81a…bb587f6f`; on 2026-12-21 EXP-0067 and EXP-0068 added `--portrait-beret off` and `--figure-colours off` for the same reason: then `f44fe67f…c1144649`, and with EXP-0069's `--pose-berets off` `19ff2a3c…e9f2938c`; with EXP-0070's and EXP-0071's `--classic-ending off --ending-palettes off` now `90f60e16…788d6846`, rerun on 2026-12-22: both images reproduced), with the EXP-0061
builder's inputs: the stock disc `local/disc_images/saturn_gold_us`,
`local/evidence/EXP-0003/track1-files.json` `6ca4a98a…9d8cf04e`,
`local/evidence/EXP-0005/final-isolated/run.wav` `dfb503d4…957cff59` and
`local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin`
`8cc6166c…d7a3105e` (the control's Track 1 matching EXP-0061's
`8c6db677…bac02140` checks them together). The control legs run
`build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2).cue` beside
that pinned Track 1. The contact sheets read, from earlier runs:
`local/evidence/EXP-0061/checks-classic-none.log`; under
`local/evidence/EXP-0061/checks/classic-none-clear/`, `clear-f025957.png`,
`clear-f026377.png`, `clear-f026737.png`, `clear-f027097.png`,
`clear-145.png` and the `clear-NNN.png` frames the log names;
`local/evidence/EXP-0056/checks/checks-classic-cont.log`; and under
`local/evidence/EXP-0056/checks/classic-none-continue/`, `cont-013.png`,
`cont-014.png`, `over-014.png` and the `over-`/`cont-NNN.png` frames the log
names.

Byte sizes of every file this README gives a hash for that is still on this
machine (other named files, such as the `mednafen.log` files and the sheets'
input frames, are cited by path only), in the order the README first cites them (hash, then size in bytes; taken by hand on
2026-12-19; the hashes not listed are digests, the pinned loader ranges, or
superseded, unkept or archived versions): `969e4e62…84b9b83f` 1,166,072, `325ee399…5259626a` 75,314, `3b60e537…6b4a2dc4` 24,419, `0f522e4f…04dab572` 3,305, `d64faa4f…6bbf94a1` 21,229, `4f3af180…66fcabf4` 20,309, `7264179a…5c259145` 20,993, `b646ccb8…415b8f41` 20,447, `e3bcba1f…40c53f34` 4,964, `aee80663…cf2c1f13` 5,663, `311732f3…509507fb` 4,996, `585a0efe…858160eb` 11,192, `a4e94e96…da5752b1` 2,854, `b2d1e291…c7b58e20` 534, `a56e606b…c55d88a8` 33,864, `feccf801…a85d9844` 1,488, `f5ee6929…d71b27df` 6,509, `f6b50b19…7a55128c` 305,152, `c7c3a514…b8a0a1b6` 305,152, `d609cad3…7868db14` 104,077, `78a10df2…976bb9fb` 104,077, `a10c3f8e…637baecd` 104,077, `06580492…bfe51725` 104,077, `8c6db677…bac02140` 482,670,384, `144b0aa4…9daafc39` 2,426,092, `2fc3d547…8b0aeaaf` 21,378,040, `3a049c56…496d9f35` 652,750, `96e106f7…3330266f` 524,288, `7d90f276…d0f570ad` 50,544, `01f65b36…bf64537d` 291,368, `75207b44…211f60f9` 472,573,248, `f1bd6507…de159cb9` 31,985 (in git), `c53e7c9a…4e26c060` 32,867 (in git), `f61263c4…d1e779b9` 894 (in git), `dd00b81a…bb587f6f` 995, `6ca4a98a…9d8cf04e` 119,217, `dfb503d4…957cff59` 29,568,048, `8cc6166c…d7a3105e` 9,728, `7b984b3e…e58193b6` 9,051, `d85a68f5…5e78aeb0` 3,171, `d3e93878…126f5890` 153, `66afedff…4217ab7a` 5,332, `edb97137…2dfb35e9` 19,064, `838be88c…3df68408` 4,129, `661df35d…6bc75a56` 27,417, `bd81dd7c…333840fe` 39,081, `373d749e…de41a00c` 37,341, `9cdfe609…36b74edd` 38,953, `859e7cf7…6a0d362d` 67, `ea2f7b89…cc5880e7` 91, `0f394c0b…5ed899ef` 1,251, `5ca8bfdc…cdebd892` 943, `e96df9c7…5d52a7b8` 4,746, `693ad6a0…01d90c5a` 8,665, `67bf50fb…30fb5388` 556, `7fdb4315…ba37b9b1` 482,670,384, `d3836878…5b637826` 13,582, `bffb19c5…e7bd3156` 291,368, `61923067…66cb5684` 13,584, `eba9dfd1…aa32ba57` 286, `ab840962…219ae1f5` 1,589, `2fdb2615…529470c5` 200, `7f385135…679a7ce6` 25,816, `d8830991…35c0748b` 25,501, `58c1da5f…51eadc5e` 25,227, `ae3261d8…cfdc1f22` 1,478, `b3ccbd54…b4caab1b` 1,177, `8490ec0b…b6dbf825` 70,029, `7f937fd8…3821afd3` 13,136, `764b6e22…049a0eff` 1,517, `9c69903a…fe0ff39d` 950, `444f12ad…61671797` 18,934, `ef099e87…33c21eb6` 21,577, `f856571b…bf0a636c` 954, `abd4e68a…5ce9a8a5` 5,352, `55191dd5…e3eab144` 5,419, `5b1d3d99…e82392e0` 9,605, `53a8c631…81bd317e` 291,368, `c96d00ef…7cf46493` 2,131,861, `6a1b6c0a…949eacb9` 989, `c5125a68…344586b2` 84, `c0ec7152…41830810` 1,446, `caf38d09…7146b30f` 16,604, `ba26833f…e41f88e7` 5,092, `c8ff78a9…acd688f4` 68, `9231c822…a7212e81` 5,216, `85a6f332…b7c959be` 67, `562f9024…dfee521d` 5,419, `a850b653…a2a8026e` 954, `eeab5887…6946f5f0` 44, `82e75f37…1d10ae3e` 5,419, `dee2fe65…386bd008` 950, `f5c8973b…b76559d2` 5,111, `79d17069…e954d5cf` 22,945, `822c1278…38e6ea97` 23,756, `ebed9b24…d18c9403` 24,273, `44fcf5a9…9efcc876` 16,026, `ec858899…64d674db` 1,456, `f4660bca…0642208d` 11,567, `a5f0d6fd…19671345` 250, `77f50b84…7bcb5ae2` 8,662,416, `9fe1cc3c…f9e4f656` 361,905.

## Procedure and exact commands

The exact commands are under [Reproduction](#reproduction). The steps were:
find the WINNER palette source (below), design and statically check the
change, build the image and control, run the Arcade checks, then score the
WINNER screens and read CRAM.

### Where the WINNER colours come from

- [winner_probe.py](winner_probe.py) `7b984b3e…e58193b6` (the run used
`6ef453a0…e8d7aca9`; only its docstring and one comment changed since) logs every call of
  the bank copy `0x0601B500` (r4 source, r5 group, r6 bank) to the WINNER
  screen. Cammy's portrait takes three 32-byte blocks into banks `0x6B`,
  `0x6C`, `0x6D` (group 6, r12 = `0xB`) from `0x06043DA0`, `0x06043DC0`,
  `0x06043DE0`: the ID ≥ `0x18` path of the portrait palette loader
  (`0x0602AA78..0x0602AAE4`, source `0x060437A0` + the per-ID word at
  `0x0604F1AC` (`0x600` for `1E`) + variant `+0xCC` × `0x60`). Cammy has two
  variants; the words after `0x06043E00 + 0x60` are other data.
- The loader holds two copies of its address code, `0x0602A9F4..0x0602AA41`
  (entered by the `bf` at `0x0602A9E2`/`0x0602A9EA` and by fall-through
  from `0x0602A9F2`) and `0x0602AA78..0x0602AAC3` (entered by the `bt` at
  `0x0602A9F2`). They differ only in the base used for IDs
  below `0x18` (`0x05C74F84` and `0x002F1A4C`). [entry_scan.py](entry_scan.py)
  `d85a68f5…5e78aeb0` checks every `bra`/`bsr`/`bt`/`bf` and every aligned
  word (literals, pointers) in the stock `0.BIN`: no other such entry into either
  range. It does not decode register-relative or register-indirect entries
  (`braf`/`bsrf`, `mova` jump tables, `jmp`/`jsr` through a computed
  register), so "every static way" in its docstring and "only the loader's
  own branches" in the `reproduce.sh` comment mean these kinds only;
  those other entries are unchecked, and the scan reads the stock `0.BIN`,
  not code that other experiments add to the control image (`entry-scan.log` `d3e93878…126f5890`; one halfword at `0x0602B74E`
  that decodes as a branch into block A is `mov.l` literal data).
- VDP1 banks on the WINNER screen (classic, EXP-0061; `winner/probe.log`
  `66afedff…4217ab7a`; its shot `winner/winner.png` `edb97137…2dfb35e9` shows
  the control image's classic WINNER with the blue suit and beret): `00 61-66
  69 6B 6C 6D 75` (portrait 41, 30, 5 sprites). [bank_paint.py](bank_paint.py) `838be88c…3df68408` (the run used
`34f97984…e7babde4`; only a comment and the docstring changed since) painted `0x6E`
  and `0x6F` pure magenta (`0xFC1F`; none of the four base shots `winner/winner-base.png`
  `661df35d…6bc75a56`, `winner/winner-1.2.4.8-base.png` `bd81dd7c…333840fe`,
  `p2-control-charlie/winner-base.png` `373d749e…de41a00c` and
  `p2-control-cammy/winner-base.png` `9cdfe609…36b74edd` has a pixel of it,
  counted by hand, not kept) in both
  CRAM shadows and set the upload flag `0x06053C07` to 1 (shots 21 frames after the load, the base after a warm-up
  load; a bank counts as used only where a pixel differs from the base and
  is the paint colour, since a reload can differ by itself for a few
  frames; so a user of the bank drawn blended, shaded or colour-offset, whose
  pixels would not come out pure magenta, would not be seen; "plainly drawn" below means none of these): no pixel changed to the paint colour on the WINNER screen
  (`winner/paint.log` `859e7cf7…6a0d362d`, restored from r21: see Reproduction) or on the map that follows,
  `1.2.4.8` (`winner/paint-map.log` `ea2f7b89…cc5880e7`); painting `0x6C`
  changed the portrait box and `0x70` (her map figure's bank, D-075) the
  map (positive controls; `reproduce.sh` stops unless both change).
- For a P2 winner the loader takes group 7, base 0 (side byte `+0xA1`, code
  `0x0602A94C..0x0602A958`), so the stock copies go to `0x70`–`0x72` and the
  hook's two banks are `0x73` and `0x74`: palettes 2–4 map to `0x70`–`0x72`,
  so palettes 5 and 6 map to `0x73` and `0x74`. See the P2 checks below.
- Portrait cells ([cammy_portrait_layout.json](../EXP-0025/cammy_portrait_layout.json)
  order; [cell_map.py](cell_map.py) lists the palette-3 cells that use
  indices 9–15 and their positions, `0f394c0b…5ed899ef`, `cell-map.log`
  `5ca8bfdc…cdebd892`, run by hand after the run and rerun with the current
  `winner_beret.py`, unchanged; which group each cell
  belongs to is read from those positions and the `winner-zoom.png` and
  `banks-classic/winner.png` shots, by eye): bank-1 indices
  9–15 are the beret in cells 0, 1, 3, 4, 5, 9, 10,
  the collar in cells 20, 24–28, 31, 34, 35, 42, 43, and the right half of
  her right eye in cell 12. Classic needs those three groups in three
  different colours (red, green, blue), so they need separate banks.

### Static equivalence

[equivalence.py](equivalence.py) `e96df9c7…5d52a7b8` (the run used
`89ef5131…9818ab58`; only its docstring changed since) runs the stock and the
built code from both entries in the unit tests' SH-2 model
([tests/unit/sh2_cpu.py](../../../tests/unit/sh2_cpu.py) `693ad6a0…01d90c5a`,
extended by this experiment with signed `cmp/ge`, `extu.w`,
`mov.l rm,@-rn` and `mov.l @rm+,rn`, the last two modelled as a stack
push and pop only; the file predates the run) for IDs
`0x00`–`0x1F`, variants 0–5 and mark 0/1 (768 cases): no difference outside
ID `1E`; for `1E` (variants 0–1) the script requires exactly the designed
source and the two extra copies' sources and banks (not their group r5, which
the unit tests and the emulator `copies` gates check), with mark 1 on the VRAM entry the same as
mark 0
(`equivalence.log` `67bf50fb…30fb5388`; the stock copy stub overwrites r1–r7,
including the entry base in r1, and the model clobbers r0–r7, so the saved
entry base is tested). Unit tests:
`tests/unit/test_exp0065_winner_beret.py` (32, needing the sibling NWD
assembler) and `tests/unit/test_exp0065_builder.py` (13, without it: the
builder's refusals without classic, the `--winner-beret` defaults, the
`changes.py` run finder, and the entry scan (including its refusal of a file without the loader entries) and sector diff on synthetic bytes).

### Build

```sh
bash research/experiments/EXP-0065/build.sh "$PWD/local/scratch/EXP-0065-build"
```

`reproduce.sh` runs this step itself into its evidence folder; run by hand,
give another folder so the recorded run's three logs below are not
overwritten. `build.sh` always replaces `build/EXP-0065/image` and
`build/EXP-0065/control`, and `reproduce.sh` also `build/EXP-0065/*-files`,
before any hash check, so move `build/EXP-0065` aside first to keep the cited
built files.

- Image: Track 1 `7fdb4315…ba37b9b1`
  (`build-image.log` `d3836878…5b637826` gives `0.BIN` `bffb19c5…e7bd3156`
  and `CDMWUS1E.PAK` `c7c3a514…b8a0a1b6`).
- Control (`--winner-beret off`): `8c6db677…bac02140`, the EXP-0061 image
  (`build-control.log` `61923067…66cb5684`).
- Both Track 1 hashes: `tracks.sha256` `eba9dfd1…aa32ba57`, written by
  `build.sh`.
- They differ in four sectors: 99 (`0.BIN`, 150 bytes), 201099 (the pack's
  data chunk, 549 bytes), 204697 and 204748 (13 bytes each: the quote
  pointers in `PL1E0.Z` and `PL1E1.Z`). These are user-data bytes; with
  the EDC/ECC the raw sectors differ in 430, 828, 107 and 107 bytes.
  [sectors.py](sectors.py) (`ab840962…219ae1f5`) wrote `sectors.log`
  (`2fdb2615…529470c5`).

## Observed result and evidence

`cammy_checks.sh` on the image, one Arcade run each to the title and 6,000
attract frames, no exception in any run:

| Run | Title (`2.1.0.0`) at frame | Log |
| --- | --- | --- |
| classic, no cart | 42,540 | `checks/classic-none.log` `7f385135…679a7ce6` |
| classic, 4 MiB | 42,296 | `checks/classic-4m.log` `d8830991…35c0748b` |
| plain Cammy, no cart | 42,192 | `checks/cammy-none.log` `58c1da5f…51eadc5e` |

[winner_shots.py](winner_shots.py) `ae3261d8…cfdc1f22` scores every WINNER
screen (`winner-shots.log` `b3ccbd54…b4caab1b`): all seven classic WINNER
screens in each classic run have 385 pure-red pixels in the beret box and
3,541–3,558 green-dominant pixels in the sweater box; all seven plain ones
have 4 red and 0–18 green, with 3,641–3,981 blue. By eye
(`winner-new.png` `8490ec0b…b6dbf825`, first WINNER of each run;
`winner-zoom.png` `7f937fd8…3821afd3`, classic and plain heads; both by
`sheets.py`): red beret,
green sweater and collar, blue eyes, no seam at the split cells.

CRAM at the WINNER screen ([winner_banks.py](winner_banks.py)
`764b6e22…049a0eff`, from each run's alphabetically first `clear-vs*` state (classic `clear-vs01`,
against Ken, `01`; plain `clear-vs03`, against Charlie, `03`) through
`winner_probe.py`): plain Cammy's banks `0x6E` and `0x6F` equal `0x6C` in both
shadows (`banks-cammy/banks.log` `9c69903a…fe0ff39d`), and her cells' pixel data are unchanged (only the eight cells' palette
numbers move), so her portrait should render as before (inferred: her
new-image shot `banks-cammy/winner.png` `444f12ad…61671797` looks plain by
eye, but no control-image shot of plain Cammy's WINNER was compared; the
classic shot `banks-classic/winner.png` `ef099e87…33c21eb6` shows the green
suit and red beret); VDP1 draws the 30 former
`0x6C` sprites as 22 in `0x6C`, 7 in `0x6E`, 1 in `0x6F`. Classic
(`banks-classic/banks.log` `f856571b…bf0a636c`): `0x6B` 10–15 sweater
greens, `0x6C` 9–15 collar greens, `0x6E` 9–15 beret reds, `0x6F` her blues;
the copies read `0x002EBEC0..0x002EBF1F` and `0x002EBF80..0x002EBF9F` (variant
0) as predicted
(`banks-classic/probe.log` `abd4e68a…5ce9a8a5`; plain
`banks-cammy/probe.log` `55191dd5…e3eab144`).

### P2 side (RAM proof)

[p2_checks.sh](p2_checks.sh) `5b1d3d99…e82392e0` (the run used
`2260aa58…4f90b94a`; comments, the `unset` line, the input `shasum -c` below,
a second `shasum -c` of the new image's Track 1, both booted images' cue
sheets and Track 2 files (as in `reproduce.sh`, hashed after the run) and the
two `0.BIN` files it writes into RAM (control `53a8c631…81bd317e`, image
`bffb19c5…e7bd3156`), a single digest `bf6dec38…cbe942da` of the
names and hashes of all 40 `CDMWUS*.PAK` files (20 per image) that
`winner_chunk.py` compares against, a refusal of an `EVDIR` that already has `p2-*` folders (each
leg replaces its folder; it tests the folders literally, so a path with glob
characters is refused too), and its three VDP1 `banks` gates now matched
exactly from bank `0x69` up changed since) makes P2 the human in an
Arcade fight (`winner_probe.py --p2`: human mask `0x0604F39F` = 2, slot
bytes `+0x00B` and `+0x150` set to P1 0, P2 1 (written without reading
them first; `mask.log` shows `clear-vs03` starts with `+0x00B` P1 1, P2 0,
so for that byte this is a swap; `+0x150`'s starting values are not
recorded); P1's life is set to 1, P2's full and
the timer to 1 at each round start, so P2 wins by KO or on time) from the EXP-0061
`clear-vs03.mc0` state, each leg in a fresh process. At the match result
(agent `onhit` writes at `0x0602044C`, the `mov.w` that loads r0 = `0x00A2`, just
before `mov.b @(r0,r11),r3` at `0x0602044E` copies the winner's ID for the WINNER pack, the first read of
P2's ID after the fighter code stops, by a read-breakpoint trace made while
developing these legs, whose command and log were not kept and which no
script here repeats) the probe sets
the CPU flags `+0xC5` (P1 1, P2 0) and, with `--p2-cammy`, P2's ID `1E`,
variant 0 and the classic mark. With P2's `+0xC5` still set (`--cpu-winner`),
the WINNER palette loader takes the VRAM entry (inferred from its stock hook copies with mark 1: its copies equal mark 0's);
a CPU winner's victory loader loads a `CDMLUSxx.PAK` pack in the recorded runs
cited above, but this leg's pack is not traced (no
pack-load lines in `p2-cpu-mark1/probe.log`, and `winner_chunk.py` was not
run on that leg). The
new-image legs load the same state, whose deciding round ends by KO, and
write the three `0.BIN` runs where the control and new `0.BIN` differ into
RAM (`--program`, which first checks that RAM holds the control bytes
there): a save state holds the program in work RAM, so a state runs the
loader of the image that made it.

Three set-ups reset the game to main state `0.0.0.0` and were dropped (the
first two also with the stock loader; the challenger poke's loader was not
recorded): the ID poke at `1.2.2.2` after a time-over round
(`local/evidence/EXP-0065-swap/s1.log` `851196a2…57d847e8`, now archived
off-machine in `exp0065-snapshot.tar.zst`, see the research log; the stock loader bytes written back
into RAM), the `+0xC5` swap at the round start (scratch legs with and without
`--program`; their logs were not kept), and the challenger flag
`0x0604F425` set at the round start; set at the match result, that flag
skipped the WINNER screen (both by hand-poked scratch runs whose commands
and logs were not kept; `winner_probe.py` has no challenger option, so no
script here repeats them). A swap on entry to `1.2.3.1` came after the pack
was chosen (`local/evidence/EXP-0065-swap/s2.log` `9335375d…61e29ab6`,
archived, not local). An earlier version of these legs left P2's `+0xC5`
set, so every P2 leg took the VRAM entry (by static reading of its entry tests; no kept log shows the entry); its classic leg showed the classic
banks, though a CPU winner's victory loader loads a `CDMLUSxx.PAK` pack with
no classic blob in the recorded runs cited above; where those colours came from was not traced (that state's `0x002EB800` matched no `CDMWUS*.PAK`
chunk before WINNER, the only packs `winner_chunk.py` compares, and those runs are archived). That exposed a hook defect, fixed here: the classic blob is traced loaded
only on the RAM entry (a CPU winner's victory loader loads a `CDMLUSxx.PAK`
pack in recorded runs, but which palette-loader entry those runs took is not
traced), so the hook now takes the classic path only on the
RAM entry.

The classic mirror state (EXP-0051 `mirror-none-pf/M-M-live.mc0`
`c96d00ef…7cf46493`) has both human bits set
(`0x0604F39F` = 3, against 1 in `clear-vs03`: [human_mask.py](human_mask.py)
`6a1b6c0a…949eacb9`, the run used `35898270…b9e78487`, docstring changed since; `mask/mask.log` `c5125a68…344586b2`) and ends at select,
not WINNER: P1 had more life at the end of both rounds (144 against 1, set
by the probe, which without `--p2` writes P1's life full, P2's to 1 and the
timer to 1 at each round start, as on every P1 leg, so both rounds were
forced time-overs;
the match-result breakpoint did not fire) and the trace reached `1.1.1.1` without passing `1.2.3.1`
(`versus/probe.log` `c0ec7152…41830810`), so this two-player match has no WINNER
screen to check. That run is not image-matched: it boots the EXP-0061 disc
but loads a state made on the EXP-0051 image (whose files sit elsewhere),
so the program in RAM is EXP-0051's while later disc reads come from
EXP-0061's layout, and its gate is only negative (no WINNER state, no
`prewin`). Its kept shot, 30 frames after `1.1.1.1` (`versus/winner.png`
`caf38d09…7146b30f`), shows the Versus win/loss table with 1P Cammy 1 win,
2P Cammy 1 loss, so the game scored the match as a Versus win and went to
select rather than resetting; which program drew that is still the
mismatched one.
The result is therefore a lead, not a check (`build/EXP-0051/image` is not
on this machine to rerun it matched). Its P2 slot byte `+0x00B` reads 0, unlike the P2 legs, where `--p2`
writes 1 there (not read back), so
that byte alone does not mark a human side; the mask is the only human flag
read here.

| Leg | Result | Logs |
| --- | --- | --- |
| control image, P2 Charlie (`03`) wins | WINNER at `1.2.3.5`; VDP1 banks `00 61`–`66 69 70 71 72 75`; painting `0x73`/`0x74` turns no pixel to the paint colour, `0x72` does (the portrait box, which is noise here too) | `p2-control-charlie/probe.log` `ba26833f…e41f88e7`, `paint.log` `c8ff78a9…acd688f4` |
| control image, P2 poked to `1E` | WINNER; portrait sprites in `0x70` (41), `0x71` (30), `0x72` (5); `0x73`/`0x74` free of plainly drawn users (no pixel turned the pure paint colour) | `p2-control-cammy/probe.log` `9231c822…a7212e81`, `paint.log` `85a6f332…b7c959be` |
| new image, poked `1E`, mark 1 | `0x73` = beret reds, `0x74` = her blues, `0x70`–`0x72` classic; `0x71` 22 sprites, `0x73` 7, `0x74` 1; `0x002EB800` holds no `CDMWUS*.PAK` data chunk (of either image) before WINNER and `CDMWUS1E.PAK`'s at WINNER | `p2-new-mark1/probe.log` `562f9024…dfee521d`, `banks.log` `a850b653…a2a8026e`, `chunk.log` `eeab5887…6946f5f0` |
| new image, poked `1E`, mark 0 | `0x73` and `0x74` equal `0x71`; sprites as mark 1; chunk as mark 1 | `p2-new-mark0/probe.log` `82e75f37…1d10ae3e`, `banks.log` `dee2fe65…386bd008`, `chunk.log` `eeab5887…6946f5f0` |
| new image, poked `1E`, mark 1, `--cpu-winner` (VRAM entry, inferred) | `0x73` and `0x74` equal `0x71`, stock colours; VDP1 draws nothing from banks `0x69`–`0x7F` at the probe frame (`banks 00:3 61:9 62:36 63:47 64:24 65:7 66:5`, unlike every other WINNER leg's `69` and `75:84`), so this leg shows the CRAM banks only, not a drawn portrait | `p2-cpu-mark1/probe.log` `f5c8973b…b76559d2`, `banks.log` `dee2fe65…386bd008` |

So for a P2 winner, besides the stock `0x70`–`0x72` copies (from the classic
source for mark 1), the only extra banks the hook writes are `0x73` and `0x74`, which were free of plainly drawn users
(no pixel turned the pure paint colour) at one sampled frame (about 21 frames after the `winner.mc0` save, itself at
least 30 frames into `1.2.3.5`: the probe advances 30 frames and the emulator
runs on while it saves, and each WINNER probe log's closing state line is 32–35
frames after `1.2.3.5` is first sampled) of a P2 WINNER screen of the control image (EXP-0061, whose WINNER loader is
stock), and VDP1 draws her beret and eye cells from them. No P2 leg draws a
real P2 portrait, poked or not, and the poke does not load Cammy's quote
(Charlie's quote): the portrait box is noise in the unpoked
`p2-control-charlie` shot (`79d17069…e954d5cf`) and the `p2-control-cammy`, `p2-new-mark0` (both
`822c1278…38e6ea97`) and `p2-new-mark1` (`ebed9b24…d18c9403`) `winner.png`
shots, and the `--cpu-winner` shot `p2-cpu-mark1/winner.png`
(`44fcf5a9…9efcc876`) draws no WINNER box or portrait), so the drawn
P2 portrait is not seen: that needs a real P2-human Cammy run.
[winner_chunk.py](winner_chunk.py) `ec858899…64d674db` compares `0x002EB800`
(0x800 bytes) with the last 0x800 bytes of each `CDMWUS*.PAK` of both the
new image and the control (the state was saved on the control image, whose
`CDMWUS1E.PAK` tail differs) in the prewin and WINNER states of both
new-image legs: no pack of either image matches before the WINNER screen
(P1 is classic Cammy in this state, so her pack's chunk is not left over
from P1) and the new image's `CDMWUS1E.PAK` matches at WINNER, so the P2 win loads
the pack the hook reads. Every P2 leg reads back at the end that the
match-result breakpoint fired and the CPU flags `+0xC5` (P1, P2) are (1, 0),
as the swap armed there leaves them (the `--cpu-winner` leg arms no swap and
checks only P2's flag, 1), that P2 has more life than P1 (P2 won), and, with
`--p2-cammy`, that P2 is `1E`, variant 0, with the requested mark.

## Conclusion and uncertainty

The audit's other screens (the VS screen, the Bison exchange portrait, the
name-entry and continue figures, and the ending art) were found, not fixed:
CAM-028 to CAM-032, with the ending a question for Colin (CAM-031). On the
new image the name-entry figure's first sampled frame was blue-jacketed,
then green by eye (CAM-029; untraced, so whether it bears on what draws from the
hook's banks after WINNER is open).

Classic Cammy's WINNER portrait now has the select screen's green suit and
red beret, with her eyes blue, in Mednafen with no cart and 4 MiB. The
before and after shots are not matched: the control image's
`winner/winner.png` is the EXP-0061 `clear-vs03` state (against Charlie),
while `banks-classic/winner.png` is the new run's `clear-vs01` (against Ken)
and `winner-new.png` the first WINNER of each new clear, so they differ in
state, opponent and fight; the colour claims rest on the shot scores and
CRAM reads, not on a matched pair. Plain
Cammy's new banks hold her stock colours there (her look inferred
unchanged, not compared by shot), and every other fighter's palette source
for IDs `0x00`–`0x1F` is unchanged by the static equivalence check (IDs
`0x20`/`0x21`, which D-062 lists, were not run) (no other fighter's WINNER
screen was run on the new image). On the VRAM-mode
(CPU-winner) entry classic Cammy keeps the stock colours, and the hook reads
no pack data there; a CPU winner's victory loader is traced loading a
`CDMLUSxx.PAK` pack in kept EXP-0056 and archived EXP-0026 runs, but which
palette-loader entry those runs took, and the challenger and `0x0604630D`
cases, are not traced; an earlier, archived VRAM-entry leg showed
classic banks from an untraced source. Not checked: the drawn P2 portrait (the P2 legs show the
banks and sprite banks; the harness has no port-2 input), the challenger
screen (`0x0604F425`, which takes the same VRAM entry; no run reached its
WINNER), a WINNER with the byte at `0x0604630D` non-zero (the third VRAM
entry condition, meaning unknown, read only statically; no run set it), a WINNER after a continue, 1 MiB and other carts, and a
physical Saturn (Colin's sign-off), entries into the merged blocks by
`braf`/`bsrf`, `mova` tables or computed `jmp`/`jsr` (`entry_scan.py` decodes
only `bra`/`bsr`/`bt`/`bf` and aligned words, on stock `0.BIN`), and a
two-player (Versus) WINNER, if any: the
two-player mirror state reached select with no WINNER screen (its shot shows
P1's win scored in the Versus table), but on a run
that is not image-matched (an EXP-0051 state on the EXP-0061 disc), so that
is a lead only. The classic blob holds Cammy's
two colour variants only; a classic variant 2 or above would read the wrong blocks
(variant 2's three banks read inside the blob, variant 0's beret block and
the zeroed gap; from variant 3 they also read past the blob and the data
chunk's end at `0x002EC000`; every variant 2+ beret copy reads past it), as the
stock table already reads past her two slots (no such variant was seen).
On the control image, banks `0x6E`/`0x6F` were shown free of plainly drawn users (no pixel turned the pure paint colour) at one sampled
frame each of the P1 WINNER screen (about 51 or a few more frames into its 180) and the `1.2.4.8`
map screen (about 41 or a few more frames in; each save runs on a few frames
unpaused), and `0x73`/`0x74` at one sampled frame of a P2
WINNER screen of the control image, all RAM-entry screens (shown by
`p2-control-charlie`'s RAM-base sources; for the P1 `winner` and
`p2-control-cammy` legs it is inferred, as Cammy's sources are the same on
both entries: `p2-control-cammy` reads back the winner's `+0xC5` = 0 at
`1.2.3.5` (`CPU flags (1, 0)`), the P1 `winner` leg reads none of the three
conditions, and neither reads `0x0604630D` or the challenger flag; both logs also show the `0x0602D18C` routine,
which tests `0x0604630D`, the challenger flag and the `+0xC5` flag of the
slot at `*(0x0604F3FC)` (static reading), taking its RAM-base copy (`002F18EC`,
caller `0602D252`) in the same load, consistent with but not the loader's
own entry). The hook writes
them 1–3 frames before `1.2.3.3` is first sampled (the probe polls the main
state every 3 frames; e.g. `banks-cammy/probe.log` copies at frame 1464,
`1.2.3.3` at 1467; `banks-classic` 1461 and 1462; `1.2.3.2` is seen at the
copy frame only in the `winner` and `banks-cammy` logs). Two of them are not otherwise idle: every
probe log in this run records stock round-start copies at `1.2.2.0` into
`0x6F` (`R4 0604D800 R5 6 R6 F`, PR `0x0602B7BA`, twice) and `0x74`
(`R4 0604D820 R5 7 R6 4`, PR `0x0602B198`, then `0x0602B3A8` twice), so
the hook overwrites those fight-time colours, and they hold the hook's
colours until the next round start reloads them (inferred from the one
logged round start, not traced across a match). No writer of `0x6E` or
`0x73` is logged, so where they are next rewritten is not traced. Either
way the hook's colours may stay through the rest of the WINNER sequence
(`1.2.3.4` to `1.2.3.8`), the map sequence (`1.2.4.1` to `1.2.4.11`) and
into the next `1.2.1.x`; whether anything draws from these banks on those
screens and frames (a later quote box, a wipe) is unchecked. On the VRAM entry (a CPU winner, `0x0604630D` or challenger) the
hook still writes Cammy's stock bank-1 colours into the winner side's two
banks; whether those banks are free on that screen, and on a continue
screen after it, is unchecked (the `--cpu-winner` leg draws nothing from
`0x69`–`0x7F` at its probe frame).

## Reproduction

[reproduce.sh](reproduce.sh) `f4660bca…0642208d` (the run used `02550b7d…f8975542`;
the changes since are the added `changes.log` pin, checked by hand against
that run's log, a `shasum -c` of both booted images' cue sheets
(`a5f0d6fd…19671345`) and Track 2 files (`77f50b84…7bcb5ae2`; both images
hold the same two files; hashed after the run, not by it, so that they match
the run's is inferred), comment wording, the two VDP1 `banks` gates now matched exactly from
bank `0x69` up (they matched only the tail from the first portrait bank), and an `unset GOLD_CART GOLD_MEDNAFEN`
line and a `shasum -c` of `launch.sh`'s default binary, profile config and
BIOS against the hashes above, both also in `p2_checks.sh`, so neither an
exported `GOLD_CART`/`GOLD_MEDNAFEN` nor a changed binary, config or BIOS
file goes unnoticed (the scripts that choose the binary path and cart,
`EXP-0025/launch.sh` and `EXP-0027/cammy_checks.sh`, are not pinned), and `pin` lines for the three audit contact sheets (rebuilt by
hand from the same earlier-run inputs into a scratch folder: byte-identical, a
by-hand check whose output was not kept), whose earlier-run inputs are not
pinned; the run's thirteen `mednafen.log` files read `Cart: None` except
`checks/classic-extram4-clear`, the stated 4 MiB leg, checked by hand) runs every step above except the unit
tests, the read-breakpoint trace, `rebuild_check.py` and `cell_map.py` (the static equivalence check, the
entry scan on the pinned stock `0.BIN`, build, byte record, sector diff, the three Arcade clears, the bank, P2, mask and
versus legs, and the sheets) into a fresh evidence folder; the evidence under
`local/evidence/EXP-0065` comes from one run of it. Not from that run: the
inputs from EXP-0061 (with the builder inputs above), EXP-0056 and EXP-0051,
the rejected-swap logs in
`local/evidence/EXP-0065-swap` (archived, not local), and
`rebuild-check.log`, `cell-map.log` and `equivalence-rerun.log` (run by hand
after the script edits; the last `67bf50fb…30fb5388`, equal to the run's
`equivalence.log`). `winner-shots.log` was found emptied on 2026-12-19 in
review round 52 (its file time then read 11:08, before round 51's last
`reproduce.sh` edit at 11:10; what wrote it was not found), and was
regenerated in place by hand with `reproduce.sh`'s `winner_shots.py` command
on the run's kept `checks/` frames; it equals the cited `b3ccbd54…b4caab1b`. `winner/paint.log` and
`winner/paint-map.log` were emptied by a reviewer's scratch replay in round 69
and restored the same day from the byte-identical copies in
`EXP-0065.r21/winner/` (with r21's file times); that they equal the run's own
bytes rests on the hashes cited before they were emptied.
The run includes the EXP-0061 Track 1
check (`8c6db677…bac02140`), both built Track 1 hashes, and the probe's
read-back: for a P2 winner the CPU flags, the winner and, on the `--p2-cammy` legs,
P2's slot (the `p2-control-charlie` leg reads no slot back; its state lines log P2
as Charlie, `ids (30, 3)`, but no gate checks that); for a
P1 WINNER a match result that P1 Cammy (`1E`) won. `reproduce.sh` and
`p2_checks.sh` also pin the input states `clear-vs03` and `M-M-live`, the
stock `0.BIN`, `entry-scan.log` and `sectors.log`, and
every `banks.log` by hash (so the bank colours are exact), and stop unless:
each Arcade clear reaches the title with seven WINNER screens; every
classic WINNER score has at least 300 red and 3,000 green pixels and every
plain one at most 10 red and at least 3,000 blue (thresholds, not the exact counts
above); each WINNER probe's VDP1 portrait banks and sprite counts read as in
the tables (exactly from bank `0x69` up; the fighter banks below it may vary,
except on `p2-cpu-mark1`, whose whole line is matched); each WINNER probe's distinct bank copies with a caller in
`0x0602A900`–`0x0602AFFF` (source, group, bank, caller; this range is wider than the
loader, and the `PR 0602AFB0` copy into bank `0x68` comes from outside it)
equal the recorded set; the paint logs show the banks free of plainly drawn users (no pixel turned the pure paint colour) (paint still held at the shot)
and the positive controls; and the chunk logs, the mask log and the versus
trace (no `1.2.3.x` state; its bank copies and `banks` line are not gated) read as recorded. The Arcade course is random, so state
names and frame numbers differ between runs.

The run wrote its output to
`local/evidence/EXP-0065` and its log as the first command below does with
`EV=$PWD/local/evidence/EXP-0065` and `LOG=local/evidence/EXP-0065.reproduce.log`
(the exact command line typed was not kept);
its log `local/evidence/EXP-0065.reproduce.log` `9fe1cc3c…f9e4f656` ends
"EXP-0065 reproduced in …" after every gate. To repeat it, move `build/EXP-0065` aside (the script replaces its built
files before checking them) and set `EV` and `LOG` to new paths (earlier
runs went to `EXP-0065.rNN` and `EXP-0065.rNN.reproduce.log`); the block
runs nothing if either exists, so it cannot empty the cited files, runs the
later commands only if `reproduce.sh` passed, each only if the one before
passed, and ends with a failing status if anything was refused or failed:

```sh
EV=$PWD/local/evidence/EXP-0065.rNN LOG=local/evidence/EXP-0065.rNN.reproduce.log
if [[ -e $EV || -e $LOG ]]; then echo "$EV or $LOG exists" >&2; false
elif ! bash research/experiments/EXP-0065/reproduce.sh "$EV" > "$LOG" 2>&1; then
    echo "reproduce.sh failed; see $LOG" >&2; false
else
    ./invenv.sh pytest -q tests/unit/test_exp0065_winner_beret.py \
        tests/unit/test_exp0065_builder.py &&
    ./invenv.sh python -B research/experiments/EXP-0065/rebuild_check.py \
        build/EXP-0065/stock-files build/EXP-0065/control-files build/EXP-0065/image-files \
        local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
        > "$EV/rebuild-check.log" &&
    ./invenv.sh python -B research/experiments/EXP-0065/cell_map.py \
        local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
        > "$EV/cell-map.log" &&
    ./invenv.sh python -B research/experiments/EXP-0065/equivalence.py \
        build/EXP-0065/stock-files/0.BIN > "$EV/equivalence-rerun.log"
fi
```
