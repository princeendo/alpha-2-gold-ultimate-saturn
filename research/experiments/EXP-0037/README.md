# EXP-0037 — REL-002 optional SSP patch

- Task `REL-002`
- Status `READY` to resume when REL-002's input blocker clears. The Windows patcher and static inspection passed;
  runtime checks of its rebuilt image remain ([Windows run](#windows-run-2026-12-07))
- Confidence `CONFIRMED` that the `.ssp`'s entries fully describe the
  release Track 1 (byte comparison on the host, an external `bspatch`, two
  identical builds). The rebuilt image also passed the reported hardware
  checks below; its Mednafen selection and audio gates remain unverified.

## Windows run (2026-12-07)

### Physical results (2026-12-07)

Colin reported that the `SFA2G-SSP-TEST` image worked with zero errors
on hardware with no cartridge and with 4 MiB. When asked specifically,
he confirmed that Cammy selection and Gen stage music in both Saturn and
Arcade settings passed in both configurations. The exact selection modes,
console model, 4 MiB cartridge model, recordings and other individual cases
were not reported. The card was prepared for the Satiator as documented
below; the actual boot method was not separately reported. This report is
physical evidence, not a Mednafen result, and does not complete the stated
Mednafen ship gate.

### Satiator card preparation (2026-12-07)

The official patcher's rebuilt BIN and its CUE were copied to the existing
Satiator SD card in `SFA2G-SSP-TEST`. The copied BIN and CUE independently
matched SHA-256 `44daa7f7f5f0d75f8b26e4e67be3e0cf8f1d033e79c18b120ed629841d00d611`
and `c2353f7d19709fcfffe0042ba58327e3a6e3ea45a432da84e5ba11a6d0c30c3f`.
Windows reported the exFAT volume dirty and its health as a warning; a
read-only `chkdsk F:` reported no filesystem problems while also printing
`Access is denied.` No repair was run. Windows' Eject command was issued;
the volume became inaccessible and the reader reported no media. The later
physical results are recorded above.

### Stock Mednafen boot observations (2026-12-07)

The patched output was launched on Windows in stock Mednafen 1.32.1 using
the isolated EXP-0038 harness, North American BIOS, enabled emulated sound,
and `-sound.volume 0`. The 170-byte CUE SHA-256 was
`c2353f7d19709fcfffe0042ba58327e3a6e3ea45a432da84e5ba11a6d0c30c3f`;
the BIN and executable matched the hashes recorded below and in EXP-0038.
The logs identify `T-1222H`, region `0x4`, and respectively no cart and
4 MiB extended RAM. On the displayed emulator window the no-cart run
reached the Alpha 2 Gold title and the Ryu–Ken attract sequence; the 4 MiB
run reached the title sequence. These are visual observations, without
saved frame captures. They do not establish the selection or audio gates.
Attempts to advance with keyboard input did not reach the menus; the cause
was not established. No audio capture or hardware test was made.

From PowerShell at the repository root, the runs used:

```powershell
& 'C:\Program Files\Git\bin\bash.exe' ./invenv.sh python -m tools.mednafen_harness --mednafen local/tools/mednafen/stock/mednafen.exe --cue 'local/evidence/EXP-0037/windows/patched/out/Street Fighter Collection (USA) (Disc 2).cue' --bios local/evidence/EXP-0037/mednafen-profile/firmware/mpr-17933.bin --output local/evidence/EXP-0037/runtime-none --cart none --seconds 300
& 'C:\Program Files\Git\bin\bash.exe' ./invenv.sh python -m tools.mednafen_harness --mednafen local/tools/mednafen/stock/mednafen.exe --cue 'local/evidence/EXP-0037/windows/patched/out/Street Fighter Collection (USA) (Disc 2).cue' --bios local/evidence/EXP-0037/mednafen-profile/firmware/mpr-17933.bin --output local/evidence/EXP-0037/runtime-extram4 --cart extram4 --seconds 75
```

The no-cart process was manually terminated after 88 seconds; the 4 MiB
process was terminated by the harness timeout. Their private manifests
record inputs, options, and outcomes. The respective `runtime/stdout.txt`
SHA-256 hashes are `36a287e39b51bb92dca309dd71b44e7e012d6d4e9edd2d799645d2edf5681da2`
and `381e7781c06d28fd54579532178fc1283730b424f12e6f7f7e112287e0915876`.
Both `stderr.txt` files were empty. Reproduce with fresh output paths and
observe the display. The next check is to establish working input on stock
Windows Mednafen, then run the selection and matched Gen audio checks.

### Windows input investigation (2026-12-07)

Hypothesis: the failed Start input was caused by relying on the default
controller mapping. Prediction: explicitly mapping Saturn port 1 Start to
Space would allow an automated Space press at the title to open the menu.
For this isolated no-cart run, a private copy of the EXP-0038 harness inserted
`-ss.input.port1.gamepad.start 'keyboard 0x0 44'` before the CUE argument;
44 is the SDL2 Space scancode. The bundled Mednafen documentation describes
the mapping format, and EXP-0028 uses the same mapping for port 2. The
emulator accepted the option and reached the title sequence. The manifests
and logs are under `local/evidence/EXP-0037/input-investigation/mapped-start/`.

Automated Space presses did not visibly open the menu. F1, which the bundled
documentation identifies as Mednafen's help shortcut independent of the
gamepad mapping, also produced no visible help overlay, including after
clicking the emulator display. These observations are inconclusive about
the cause: focus, injection timing, and mapping are not independently
validated. They do not prove that Windows Mednafen cannot be automated.
The trial was stopped after 114 seconds; stdout SHA-256
`a9d2af6bd3bc727463004734b8ca36854271d75aa4050bcc586c125b485401a5`,
stderr empty. The copied harness has SHA-256
`bdbd3ef24af7fc90d60f9563211c1c8ae74a0805f0b304c7eff03e3de2420a4f`.
Its sole change was to add the two command arguments above to the standard
harness command list; launch it using the preceding command with the copied
script path, a fresh output path, `--cart none --seconds 240`. Its manifest
records the exact emulator argument vector and input identities. The next
controlled test should first establish a reliable held key and visible F1
response, then test the mapped Start key at the title before scripting a route.

On Windows, the official Sega Saturn Patcher 1.91 archive from
[SegaXtreme](https://segaxtreme.net/resources/sega-saturn-patcher.73/)
matched Cyberbots' recorded SHA-256
`23dd668fa2a06761f421b8e2a7eb108a4320a1b04a6fad9f789ade351c89fa50`.
The CLI identified itself as `1.9.7872.1316`; .NET Desktop 5.0.17 was
installed. The source CUE and tracks and the SSP matched the input hashes
in the input table below. Separate copies of the source were used for the documented control
and patched commands below; both exited 0 and printed `Finished.`. Both
source copies retained their original hashes.

For the inspector baseline, xdelta3 3.2.2 on Windows applied the recorded
release zip to the stock track, producing the expected release Track 1 hash
`7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136`.
The Windows xdelta archive SHA-256 was
`d48f7651d86b78fdca397057b46601f89131f37219675df736db70af44ec3379`.

The inspector exited 0 for the patched output: 449 files matched by name,
size and SHA-256, with all 449 moved; two tracks, Track 2 AUDIO with all
8,309,616 post-pregap bytes matching stock; 46.32 minutes; and disc-header
MD5 `ee7d1c9a5dd5dfbbfe3bcc1bede79fec`. The single output BIN is
489,947,472 bytes, SHA-256
`44daa7f7f5f0d75f8b26e4e67be3e0cf8f1d033e79c18b120ed629841d00d611`.
The control retained the audio and header, was 45.50 minutes, and the
inspector exited 1 as expected because it lacks six added files and has
the 15 original versions. Logs and JSON reports are under
`local/evidence/EXP-0037/`; the inspector was run with `./invenv.sh` via
Git Bash. Its arguments were the output CUE, `build/EXP-0036/release`, the
stock Track 2 and `--json` pointing at the corresponding evidence file.

The static gate passed. The automated selection and Gen routes depend
on a Mac-specific instrumented Mednafen and input harness, unavailable on
this Windows setup. Stock Windows Mednafen 1.32.1 was downloaded but no
runtime observation was made in that patcher run. The rebuilt image has since
passed the reported physical selection and music checks above; the specified
Mednafen selection and Gen checks are still outstanding.

## Question and controls

REL-002 asks whether an optional Sega Saturn Patcher (`.ssp`) patch can
turn the pinned source into a disc equivalent to the 0.1.0 release image
(Track 1 `7671b4fd…c8136`). The xdelta stays the main patch.

The release image changes files in place and adds six root files after the
stock data, so only the official patcher can apply such an `.ssp`. The
open-source `saturn-patcher-egui` ignores `._NEW` entries. Cyberbots
EXP-0087 found that the official patcher 1.91 writes `._NEW` files
correctly but rebuilt Cyberbots' 62-track disc as one 99-minute BIN. This
disc has two tracks.

This experiment splits the question in two:

1. **Mac (done).** Is the `.ssp` complete and reproducible? Prediction:
   the source, with every `._DFR` applied, every `._NEW` written at its
   built position and the built PVD and root directory copied, equals the
   release Track 1. Two builds are identical. An independent `bspatch`
   reproduces every changed file.
2. **Windows.** Does the official patcher's output fit a CD, keep Track 2
   as audio and keep the disc header? Does it boot? The static checks passed;
   the runtime checks remain.

Controls: the source manifest in [references/README.md](../../../references/README.md),
the release build from [EXP-0036](../EXP-0036/README.md), and for the
inspector, the release build itself (must pass) and the stock image (must
fail).

## Inputs and tools

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Stock Track 1 | 472,573,248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| Stock Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| Stock CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| Release Track 1 (`build/EXP-0036/release`) | 481,282,704 | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` |

- Python 3.13.13 through `./invenv.sh`, macOS 26.7.3. `/usr/bin/bspatch`
  (`8a7500df…d90b`), the macOS system copy.
- Copied from `cyberbots_saturn_en_translation` at `bac6fde` (MIT), with
  provenance in each docstring and the
  [source catalog](../../../references/README.md#tool-provenance):
  `tools/disc/iso9660.py`, `tools/disc/sector.py` and
  `tests/unit/test_iso9660.py` unchanged, and `tools/disc/make_ssp.py`
  adapted. The sibling repository was only read.
- New: [check_entries.py](check_entries.py), which checks the `.ssp` with
  the external `bspatch` and `zipfile`, and
  [inspect_output.py](inspect_output.py), which reads a patcher's output
  image for the Windows stage. `tests/unit/test_make_ssp.py` and
  `tests/unit/test_exp0037_inspect.py` are synthetic.

### What changed in `make_ssp`

Cyberbots' tool required the source and built tracks to have equal
lengths and an unchanged PVD. The release image breaks both rules
(EXP-0027 `append_files`): Track 1 grows by 3,703 sectors, and the PVD's
volume space size goes from 204,607 to 208,310. The adapted tool compares
the source as if it were extended with blank Mode 1 sectors, accepts a PVD
that differs only in bytes 80–87, and requires every other differing
sector to belong to a changed file, an added file or the root directory.
Synthetic tests cover the growth, a PVD change outside the volume size, a
non-blank padding sector, a moved source entry, a shorter track and a
wrong source.

## Procedure

```sh
ev=local/evidence/EXP-0037
src="local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
t2="local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 2).bin"
rel="build/EXP-0036/release"
# 1. The copied EDC/ECC code against every stored sector.
./invenv.sh python -B -m tools.disc.sector "$src" > $ev/sector-verify-source.json
./invenv.sh python -B -m tools.disc.sector "$rel/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  > $ev/sector-verify-built.json
# 2. Build twice into separate folders and compare.
for n in 1 2; do
  out=build/EXP-0037/ssp; [[ $n = 2 ]] && out=build/EXP-0037/ssp-2
  ./invenv.sh python -B -m tools.disc.make_ssp --built-dir "$rel" \
    --expect 7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136 \
    --stem alpha_2_gold_ultimate --out-dir "$out" --release-version 0.1.0 \
    --description "Gen arcade music, 4 MiB Zangief jab, Rose's Soul Spark, Cammy" \
    > $ev/make_ssp-$n.log 2>&1
done
cmp build/EXP-0037/ssp/alpha_2_gold_ultimate.ssp build/EXP-0037/ssp-2/alpha_2_gold_ultimate.ssp
cmp build/EXP-0037/ssp/alpha_2_gold_ultimate.ssp.json build/EXP-0037/ssp-2/alpha_2_gold_ultimate.ssp.json
# 3. Independent entry check.
./invenv.sh python -B -m research.experiments.EXP-0037.check_entries \
  build/EXP-0037/ssp/alpha_2_gold_ultimate.ssp build/EXP-0037/ssp/alpha_2_gold_ultimate.ssp.json \
  "$src" --bspatch /usr/bin/bspatch > $ev/check_entries.json
# 4. Failure case: a wrong expected hash.
./invenv.sh python -B -m tools.disc.make_ssp --built-dir "$rel" --expect "$(printf '0%.0s' {1..64})" \
  --stem wrong --out-dir build/EXP-0037/wrong --release-version 0.1.0 > $ev/fault-expect.log 2>&1
# 5. Inspector controls.
./invenv.sh python -B -m research.experiments.EXP-0037.inspect_output \
  "$rel/Street Fighter Collection (USA) (Disc 2).cue" "$rel" "$t2" --json $ev/inspect-control-release.json
./invenv.sh python -B -m research.experiments.EXP-0037.inspect_output \
  "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue" "$rel" "$t2" \
  --json $ev/inspect-control-stock.json
```

`make_ssp` checks the source hashes against the manifest, the release hash,
the unchanged disc header and that only Track 1 differs. It builds the
`.ssp` twice in memory and requires equal bytes, then runs `rebuild_check`
and deletes the rebuilt track.

## Observed result and evidence

**EDC/ECC.** `tools.disc.sector` reproduced every stored EDC/ECC: 0 invalid
of 200,924 source sectors and 0 of 204,627 release sectors. The copied
code therefore generates the same sectors as the builder that made the
release image.

**The patch.** `alpha_2_gold_ultimate.ssp`, 7,003,510 bytes, SHA-256
`1e4981252db6d6dcf97d368e44f1b0ee81049a1b4af5e316ef2a3093fe552764`,
26 members. Both builds, in separate folders, are byte for byte equal, and
so are their records. `rebuild_check` returned true: the rebuilt track
equals the release Track 1. The record is
[alpha_2_gold_ultimate.ssp.json](alpha_2_gold_ultimate.ssp.json).

| Entry kind | Files | Stored bytes |
| --- | --- | ---: |
| `._DFR` (bsdiff) | `0.BIN`, `SELECT.Z`, `OPTION.Z`, `PL1E0.Z`, `PL1E1.Z`, and the ten stage overlays `ST01`, `ST04`, `ST05`, `ST07`, `ST0C`–`ST0F`, `ST10`, `ST12` (`.Z`) | 4,032 |
| `._NEW` (whole file) | `AR090.SET`, `AZ100.SET`, `AZ200.SET`, `CDMWUS1E.PAK`, `S3D0.MUS`, `S3D1.MUS` | 6,993,949 |

The ten `ST*.Z` files are the EXP-0031 race fix, which postdates the
EXP-0027 audit's count of five changed files. `S3D1.MUS` (the arcade Gen
stream) is 89% of the patch. The xdelta is 8,316,849 bytes, so the `.ssp`
is no smaller in any way that matters.

**Independent check.** `/usr/bin/bspatch` applied each of the 15 `._DFR`
entries to the original file read from the source, and every output had
the record's SHA-256. All six `._NEW` members have their recorded SHA-256.
`zipfile.testzip` found no CRC error, `changes.md5` lists exactly the 15
`._DFR` files with their original MD5s, and `driveOrder.txt` has 449
numbered lines, one per entry of the release image (443 stock and 6
added). `version.txt` is `1.3.7760.32512`.

**Failure case.** With a wrong `--expect`, `make_ssp` exited 2 with `built
track 1 is not the expected image` and wrote no folder.

**Inspector controls.** On the release build, `inspect_output` exited 0:
two tracks (204,627 data sectors, 3,533 audio sectors after INDEX 01),
46.32 minutes, disc header MD5 `ee7d1c9a…ec`, all 449 files equal by name,
size and hash, none moved, and Track 2 equal to the stock audio. On the
stock image it exited 1 and named the six missing files and the changed
ones.

`pytest` passed 109 tests (20 new, synthetic). Ruff and mypy passed on the
new files.

## Evidence files

Under `local/evidence/EXP-0037/`:

| File | SHA-256 |
| --- | --- |
| `sector-verify-source.json` | `cf84a2b65210f81e7ff78fdcdeb4d62dcf910bf0638d15fa1bd57a0b860c2901` |
| `sector-verify-built.json` | `664baca6c75c0005c981e1ecfd6e95ec5a60686816f56880f7b9767b45c3cb36` |
| `make_ssp-1.log` | `493ca2caf5f06035bbafff887e1ee107ac97f89c9c87a5011e45466d62e943a1` |
| `make_ssp-2.log` | `140a7a4741b3be05215e505382d1a0e8168763ef3489140c21ceba36e26be837` |
| `compare.log` | `70eb5598564974b94844730d3706ebe8447847c39ebb1d79f08266c66ed4f701` |
| `check_entries.json` | `ea1e3f56c836b1b7934b2962eb1ca997f156526b3f02ad24d20b01e2009e708f` |
| `fault-expect.log` | `c6a2a6a73607be3ba14b35f9303ddd1ee13220e6949ba4172c78a2bce7eb1f01` |
| `inspect-control-release.json` | `a600dc57094af4c8725da053f9b34310af6d119ee6de7c204edc2f99d80b4fce` |
| `inspect-control-stock.json` | `d9beb2fde98fe8b7f74a7645c08bfcf430d4d3eb14044bc578d19c1f2c6ffe33` |

## Windows procedure

This procedure needs the official Sega Saturn Patcher and the .NET 5 Desktop
Runtime on Windows. Cyberbots EXP-0087 used version 1.91 from the
SegaXtreme resource page (archive SHA-256 `23dd668f…fa50`). Record the
version actually used.

1. Copy to the Windows machine: `build/EXP-0037/ssp/alpha_2_gold_ultimate.ssp`
   and the untouched stock CUE and both tracks. Check all four with
   `Get-FileHash -Algorithm SHA256` against the hashes above.
2. **Control: no patch.** Rebuild a copy of the stock image without
   `-patch`, to separate the patcher's own layout from this patch
   (the follow-up Cyberbots EXP-0087 proposed but did not run). If the CLI
   refuses to run without `-patch`, record that and skip this step.

   ```powershell
   & "<patcher>\CLR\CLR.exe" -image "control\source\Street Fighter Collection (USA) (Disc 2).cue" `
     -o "control\out\Street Fighter Collection (USA) (Disc 2)"
   ```

3. **Patched.** On a separate copy:

   ```powershell
   & "<patcher>\CLR\CLR.exe" -image "patched\source\Street Fighter Collection (USA) (Disc 2).cue" `
     -patch "alpha_2_gold_ultimate.ssp" `
     -o "patched\out\Street Fighter Collection (USA) (Disc 2)"
   ```

   Save the console output of both runs. Check that the source copies'
   hashes did not change.
4. Copy both `out` folders to the Mac under
   `local/evidence/EXP-0037/windows/{control,patched}/` and run, for each:

   ```sh
   ./invenv.sh python -B -m research.experiments.EXP-0037.inspect_output \
     "local/evidence/EXP-0037/windows/patched/<output>.cue" build/EXP-0036/release "$t2" \
     --json local/evidence/EXP-0037/inspect-windows-patched.json
   ```

   For the control, the six missing files and the changed ones are
   expected; what matters is its layout (track count, length, audio).
5. If the patched output passes the inspector, cold-boot it in Mednafen
   with no cart and 4 MiB through the EXP-0029 selection gate
   (`select_gate.sh … --expect cammy`), and run EXP-0033 `gen_route.sh`
   on Gen's stage with the SATURN and ARCADE settings.

**Ship gate.** The `.ssp` joins the release only if the patched output has
Track 2 as AUDIO with the stock audio bytes, fits a 74-minute disc, keeps
the disc header MD5 `ee7d1c9a…ec`, holds every release file with its
release hash, and passes step 5. Otherwise REL-002 records why and the
release stays xdelta-only.

## Conclusion and uncertainty

The `.ssp` is a complete, reproducible description of the release Track 1:
15 bsdiff entries and 6 whole files. It is no smaller than the xdelta.
Whether it is usable is still unknown:

- The official patcher applied it and passed the static inspection above.
  `saturn-patcher-egui` cannot apply it because it ignores `._NEW`.
- `rebuild_check` writes each file at its release LBA. The official
  patcher rebuilds the image from `driveOrder.txt`, and all 449 file LBAs
  differ. The game opens files by name through the root directory
  (EXP-0027). The rebuilt disc reaches its title sequence in Mednafen; the
  selection and Gen audio paths passed the reported physical checks above.
- `driveOrder.txt` gives XA mode 0 for every entry, as in MSHvSF's and
  Cyberbots' patches. Whether this disc needs another value is unknown.
- The `readme.txt` says to apply it to an untouched Redump image. The
  source is Redump's, but only this exact BIN/CUE set has been checked.

## Reproduction

Run [Procedure](#procedure) from the repository root, with the stock image
under `local/disc_images/saturn_gold_us/` and the release build in
`build/EXP-0036/release` (`bash research/experiments/EXP-0036/release.sh`
rebuilds it). Then run the tests:

```sh
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q -p no:cacheprovider
```
