# Release Patch: Street Fighter Alpha 2 Gold Ultimate (Saturn)

This folder describes the 0.1.0 patch for *Street Fighter Alpha 2 Gold* on
the Sega Saturn, as shipped on *Street Fighter Collection* (USA), Disc 2
(`T-1222H V1.000`): what it changes, how to apply it, what was tested, and
how to rebuild it.

**The patch files are not in the repository.** Their bytes include
game-derived data. The package is built under ignored `build/` and is
published only as a release asset.
[`alpha_2_gold_ultimate_v0.1.0.json`](alpha_2_gold_ultimate_v0.1.0.json) is
the patch record (hashes, sizes, xdelta3 version and flags), which is
metadata only. [EXP-0036](../research/experiments/EXP-0036/README.md) holds
the round trip and failure cases behind this guide.

**Status.** The package passed its round trip on 2026-12-07. It has not
been published, and nobody has applied this package and run the result on
a console. The image it produces is byte for byte the image that passed
HW-002. Physical sign-off of the package is Colin's.

## What the Patch Changes

- **Gen Music.** Options gains a GEN MUSIC row with SATURN (the default on
  every cold boot) and ARCADE. ARCADE plays the arcade recording on Gen's
  stage, level-matched to the Saturn stream. Other stages keep their
  Saturn music.
- **Zangief's standing jab with 4 MiB.** In Versus against Rose, the jab
  shows six poses with a 4 MiB Expansion RAM cartridge. With a 1 MiB
  cartridge or none it shows the stock five.
- **Rose's Soul Spark against Zangief.** In either Versus slot the light
  Soul Spark plays the mirror-match call and projectile sound. Reselecting
  Rose against Ryu restores the stock mix.
- **Cammy.** She is selectable from a cold boot with no unlock: in Arcade
  and Training on the M. Bison cell (press Start twice), and on a CAMMY
  row at the end of the Versus list. Her Arcade run goes through Charlie
  and Bison to her own WINNER screen and the stock credits and ranking.
  Her Arcade fights play their stage's music; Versus and Training keep
  her theme. Survival and Akuma keep the stock roster.

## Apply the Patch

### You need

1. **The original disc image** as BIN/CUE with two tracks. Only Track 1 is
   patched, and it must be the untouched original:

   | Component | Size (bytes) | SHA-256 |
   | --- | ---: | --- |
   | `Street Fighter Collection (USA) (Disc 2) (Track 1).bin` | 472,573,248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
   | `Street Fighter Collection (USA) (Disc 2) (Track 2).bin` | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
   | `Street Fighter Collection (USA) (Disc 2).cue` | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |

2. **xdelta3.** Version 3.2.2 is the only patcher tested. The patch is
   plain VCDIFF (no secondary compression, no application header, 16 MiB
   windows with Adler-32 checksums), so other VCDIFF patchers should read
   it, but none has been tried.

3. **The package** `alpha_2_gold_ultimate_0.1.0_xdelta.zip` (8,044,289
   bytes, SHA-256
   `8ef518ebf0df4f846d09133acfdda4fc17a7e5b54a6fc03c39d94bf991a52548`).
   It holds `README.txt` and `alpha_2_gold_ultimate.Track1.xdelta`
   (8,316,849 bytes, SHA-256
   `df25ab05b2c8126a3a63f9f64d67d0e36833f21f900d2744c087c044e5ddd35f`).

### Steps

Run this in the folder with the original image and the unzipped patch:

```bash
xdelta3 -d -s "Street Fighter Collection (USA) (Disc 2) (Track 1).bin" alpha_2_gold_ultimate.Track1.xdelta "Track 1 patched.bin"
```

1. xdelta3 must finish without an error.
2. Check the result. It must be 481,282,704 bytes with SHA-256
   `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136`.
3. Put it in place of Track 1 under the original file name, so the CUE
   still finds it. Keep Track 2 and the CUE unchanged.

**Always check the hash.** With a wrong or modified Track 1, or a damaged
patch, xdelta3 3.2.2 exits with `target window checksum mismatch` (or
`source file too short`). When it finds the mismatch late it leaves an
incomplete `Track 1 patched.bin` behind. Delete that file. Applying the
patch to an already patched Track 1 fails the same way.

Track 1 grows by 3,703 sectors, to 204,627. The stock CUE names each track
file and stays valid.

## What Was Tested

| Where | What | Result |
| --- | --- | --- |
| Patch round trip (xdelta3 3.2.2, macOS) | The package applied to a fresh extraction of the original ZIP | Track 1, Track 2 and the CUE equal the hashes above and the verified build byte for byte ([EXP-0036](../research/experiments/EXP-0036/README.md)) |
| Mednafen 1.32.1, no cart and 4 MiB | Every feature above on this Track 1 hash; the jab and the Cammy selection gate also with 1 MiB | Pass ([coverage table](../research/experiments/EXP-0035/README.md#coverage-table)) |
| Mednafen 1.32.1, no cart and 4 MiB | The patched fresh copy from a cold boot: Cammy selection in every mode | Pass ([EXP-0036](../research/experiments/EXP-0036/README.md#emulator-check-of-the-patched-copy)) |
| NTSC-J Saturn with a Satiator | This Track 1 hash, built directly (HW-002, 2026-12-06) | Reported as a pass by eye and ear, with no recording ([EXP-0034](../research/experiments/EXP-0034/README.md#physical-results-2026-12-06)) |

No burned disc, other optical-drive emulator, other emulator or other
cartridge type has been tested.

## Known Limits

The release scope carries the nine
[known exceptions](../research/experiments/EXP-0035/README.md#known-exceptions)
from QA-001. In short:

1. Hardware results are reports by eye and ear. No capture confirms the
   six-pose jab or Rose's mirror samples on a console.
2. A 1 MiB cartridge was run for the jab and the selection gate only.
3. Zangief's Lariat can play 14, 15 or 16 key-ons depending on timing.
4. `OPENING.Z` keeps an unpatched copy of a stock stage-overlay race.
5. Saves with the Versus bits set, and hardware boots with an existing
   save, are untested.
6. Cammy has no ending story, secret challengers or pre-final boss demo.
7. Gen Music covers Gen's stage only.
8. Cammy as P2 and in a mirror was checked without contact between the
   fighters.
9. The root directory's capacity is unmeasured (449 records fit).

The disc header that RetroAchievements hashes (the first 512 bytes of
Track 1 sector 0 user data, MD5 `ee7d1c9a5dd5dfbbfe3bcc1bede79fec`) is
unchanged. Achievements are untested.

## Rebuild the Patch from This Repository

You supply the untouched image under `local/disc_images/saturn_gold_us/`
and the three local builder inputs listed in
[EXP-0035](../research/experiments/EXP-0035/README.md#inputs-and-tools).
xdelta3 must be on the path; see the [patching tools guide](../docs/patching_tools.md)
for Windows setup and synthetic verification.

Set `GOLD_SOURCE_ZIP` to the original ZIP for fresh extraction. The
builder reads `../night_warriors_deluxe/tools/sh2/asm.py` and
`../sor_collection_saturn/tools/disc/iso_to_bin.py`
([revisions](../research/experiments/EXP-0064/README.md#macos-rebuild--2026-12-22)). The full
script also needs `unzip` and `cmp`. Use a fresh build tree with no
previous stage outputs. Run the input check before rebuilding. It
checks all six local files against the EXP-0035 sizes and SHA-256 values.
The wrapper stops on failure and prints a new private log path per run.
See the [setup audit](../docs/setup_audit.md) for remaining validation.

```bash
./invenv.sh python -B -m tools.release.check_inputs
bash research/experiments/EXP-0036/release.sh
```

The five stages are `build`, `patch`, `fresh`, `check` and `faults`.
The wrapper also requires the exact prototype conflict, compares two
packages to each other and the candidate digest, checks the original
ZIP before extraction and validates four expected decoder failures after
a successful control. It stops before publishing. The following commands
illustrate the main steps for diagnosis. Use the wrapper for all checks.

```bash
# 1. Build the release image (Track 1 must be 7671b4fd…c8136).
./invenv.sh python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  build/EXP-0036/release local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin --cammy-demo skip
# 2. Make the patch. It is encoded twice, decoded, and compared.
./invenv.sh python -B -m tools.disc.make_patch --built-dir build/EXP-0036/release \
  --expect 7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136 \
  --stem alpha_2_gold_ultimate --out-dir build/release/v0.1.0-patch \
  --record build/release/v0.1.0-patch/generated.json
# 3. Package the reproducible zip.
./invenv.sh python -B -m tools.release.make_zips 0.1.0 build/release/v0.1.0 \
  --record release/alpha_2_gold_ultimate_v0.1.0.json --patches build/release/v0.1.0-patch
# 4. Extract the original ZIP to a new folder, then check every component.
mkdir build/EXP-0036/fresh && unzip -q "${GOLD_SOURCE_ZIP:?}" -d build/EXP-0036/fresh || exit 1
# Use new dedicated scratch space. check_zips refuses existing or overlapping folders.
./invenv.sh python -B -m tools.release.check_zips 0.1.0 build/release/v0.1.0 \
  build/EXP-0036/roundtrip --record release/alpha_2_gold_ultimate_v0.1.0.json \
  --source-dir build/EXP-0036/fresh
```

## Before Publishing

Keep complete discs, tracks, BIOS files, and extracted assets out of the
package. Publish the zip as a release asset and keep it out of Git
history. The version label `0.1.0` is the project version. Changing it
changes `README.txt` and the zip's hash, but not the patch file. Tagging,
the release notes, and the hardware check of a disc made from this
package are still to do.
