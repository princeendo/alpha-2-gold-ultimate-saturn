# Release Patch: Street Fighter Alpha 2 Gold Ultimate (Saturn)

Patches for *Street Fighter Alpha 2 Gold* on the Sega Saturn, as shipped on
*Street Fighter Collection* (USA), Disc 2 (`T-1222H V1.000`). Every version is a
[pre-release on GitHub](https://github.com/princeendo/alpha-2-gold-ultimate-saturn/releases):
the project is still being tested on real hardware.

## Versions

| Version | New | Real Saturn | Patched Track 1, SHA-256 |
|---|---|---|---|
| [0.1.0](notes/v0.1.0.md) ([EXP-0036](../research/experiments/EXP-0036/README.md)) | Gen Music, Zangief's jab, Rose's Soul Spark, Cammy from a cold boot | Passed, 2026-12-06 | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` |
| [0.2.0](notes/v0.2.0.md) ([EXP-0085](../research/experiments/EXP-0085/README.md)) | Classic Cammy, Cammy's Arcade story and ending | Not run | `384e15116286a6822bd6b0a83a042266bc8141a1b841ba7e44ddeafc5a91d1b9` |
| [0.3.0](notes/v0.3.0.md) ([EXP-0087](../research/experiments/EXP-0087/README.md)) | Six colours for each Cammy | Not run | `2fdc8f135e07f05e98904204e07073581a5b99524051fea419d69a015a4bf8c7` |
| [0.4.0](notes/v0.4.0.md) ([EXP-0097](../research/experiments/EXP-0097/README.md)) | Dramatic Battle with a copy of P1; P2's map beret | Not run | `d1b778ab7b093dcd99ee566be905e88523f9db1c5cd7c4c897759f2b3b915078` |
| [0.5.0](notes/v0.5.0.md) ([EXP-0102](../research/experiments/EXP-0102/README.md)) | Partner pick and eight fights | Not run | `44795c0e07c508b7b27635a9adb1885dfe8d9b4584cc74254c5d4cd130cf85ff` |
| [0.6.0](notes/v0.6.0.md) ([EXP-0104](../research/experiments/EXP-0104/README.md)) | Opening lines | Ran with faults, 2026-12-24 | `7ebac72ec2e340c65e3874ee2d5fb013e1786f14d09c3151c84a173384b2c1d6` |
| [0.7.0](notes/v0.7.0.md) ([EXP-0108](../research/experiments/EXP-0108/README.md)) | Fixes from the first console run; the partner's own voice | Not run | `a8cbb596ccf8a337849aa8ad7b8258b1a306fb9c2d76f7c35667bf21c74e38a5` |

Each one patches the untouched disc, not an earlier version. They are applied the same
way; use the hashes in that version's notes. Each version's patch record is
`alpha_2_gold_ultimate_vX.Y.Z.json` in this folder.
[EXP-0109](../research/experiments/EXP-0109/README.md) holds the checks of all seven.

**The rest of this guide describes 0.4.0**, with its hashes, checks and limits.

The next version will also have a tool that adds Linn Kurosawa from your own arcade set:
[how to use it](linn_addon.md).

**The patch files are not in the repository.** Their bytes include
game-derived data. The package is built under ignored `build/` and is
published only as a release asset.
[`alpha_2_gold_ultimate_v0.4.0.json`](alpha_2_gold_ultimate_v0.4.0.json) is
the patch record (hashes, sizes, xdelta3 version and flags), which is
metadata only. [EXP-0097](../research/experiments/EXP-0097/README.md) holds
the build, round trip, failure cases and checks behind this guide.

**Status.** The package passed its round trip and the emulator release
checks below on 2026-12-24. This image has not run on a console. Two images were
replaced before release and never published: a first 0.4.0
([EXP-0095](../research/experiments/EXP-0095/README.md)) and a first 0.2.0
([EXP-0084](../research/experiments/EXP-0084/README.md)).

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
  row at the end of the Versus list. Her Arcade fights play their stage's
  music; Versus and Training keep her theme. Survival and Akuma keep the
  stock roster.
- **Classic Cammy.** A third Start press on the M. Bison cell, or one on
  the CAMMY row in Versus, selects Cammy in her green SSFII colours with a
  red beret and no super meter.
- **Six colours for each Cammy.** The button that confirms her picks the
  colour, and it stays with her on every screen up to the ending.

  | Button | X | A | Y | B | Z | C |
  |---|---|---|---|---|---|---|
  | Cammy | light blue | lime | dark green | deep blue | pink-red | purple |
  | Classic | green, red beret | white, pink | pink | silver, orange | blue, red | grey, red |
- **Cammy's Arcade story.** Her run has the exchange with M. Bison before
  the final, Dhalsim as her rival and Shin Akuma, both under the stock
  conditions, and a four-picture ending in the selected colours before the
  stock credits.
- **Dramatic Battle, with 4 MiB only.** A row on Mode Select. You and a
  partner, who is a copy of your fighter in other colours, fight M. Bison
  together and share one life bar. The computer plays the partner until pad 2
  is used. Cammy and the alternate versions of fighters have no computer
  play, so their partner copies pad 1 until then. With a 1 MiB cartridge or
  none the row is dimmed and reads "DRAMATIC NEEDS 4MB".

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

3. **The package** `alpha_2_gold_ultimate_0.4.0_xdelta.zip` (8,866,544
   bytes, SHA-256
   `a538523f6274be5c422a93f16c216ef99f1234677ef3637a0272c38332e4032a`).
   It holds `README.txt` and `alpha_2_gold_ultimate.Track1.xdelta`
   (9,237,313 bytes, SHA-256
   `24db5823766335fa0d0f46f049068089bac380672dae4fc885c1ab80b4fc8ca8`).

### Steps

Run this in the folder with the original image and the unzipped patch:

```bash
xdelta3 -d -s "Street Fighter Collection (USA) (Disc 2) (Track 1).bin" alpha_2_gold_ultimate.Track1.xdelta "Track 1 patched.bin"
```

1. xdelta3 must finish without an error.
2. Check the result. It must be 482,811,504 bytes with SHA-256
   `d1b778ab7b093dcd99ee566be905e88523f9db1c5cd7c4c897759f2b3b915078`.
3. Put it in place of Track 1 under the original file name, so the CUE
   still finds it. Keep Track 2 and the CUE unchanged.

**Always check the hash.** With a wrong or modified Track 1, or a damaged
patch, xdelta3 3.2.2 exits with `target window checksum mismatch` (or
`source file too short`). When it finds the mismatch late it leaves an
incomplete `Track 1 patched.bin` behind. Delete that file. Applying the
patch to an already patched Track 1 fails the same way.

Track 1 grows by 4,353 sectors, to 205,277. The stock CUE names each track
file and stays valid.

## What Was Tested

| Where | What | Result |
| --- | --- | --- |
| Patch round trip (xdelta3 3.2.2, macOS) | The package applied to a fresh extraction of the original ZIP | Track 1, Track 2 and the CUE equal the hashes above and the verified build byte for byte |
| Mednafen 1.32.1, this Track 1 hash | Cammy selection, Versus, Gen Music, Zangief and Rose routes, continues, her rival, Shin Akuma, the endings, the colours and Dramatic Battle | See the [coverage table](../research/experiments/EXP-0097/README.md#release-checks) for the cartridge used in each check |
| Mednafen 1.32.1, the 0.1.0 image | Jab pose counts and Rose's sample timing | Pass ([EXP-0035](../research/experiments/EXP-0035/README.md#coverage-table)). Not remeasured: the code and files behind them are [byte-identical in 0.4.0](../research/experiments/EXP-0095/README.md#what-changed-since-030) |
| NTSC-J Saturn with a Satiator | The 0.1.0 image (HW-002, 2026-12-06) | Reported as a pass by eye and ear, with no recording ([EXP-0034](../research/experiments/EXP-0034/README.md#physical-results-2026-12-06)) |

**0.4.0 has not run on a console.** No burned disc, other optical-drive
emulator, other emulator or other cartridge type has been tested.

## Known Limits

1. The emulator Arcade clears were won by lowering the opponent's life with
   the debugger. The run that met Dhalsim also set the rival counter that way.
2. Player 2's Arcade runs used each Cammy's first colour and no continue.
3. Cammy as P2 and in a mirror was checked without contact between the
   fighters.
4. A 1 MiB cartridge was run for the selection gate on this image and the
   jab on 0.1.0 only.
5. Hardware results for the 0.1.0 features are reports by eye and ear. No
   capture confirms the six-pose jab or Rose's mirror samples on a console.
6. Zangief's Lariat can play 14, 15 or 16 key-ons depending on timing.
7. `OPENING.Z` keeps an unpatched copy of a stock stage-overlay race.
8. Saves with the Versus bits set, and hardware boots with an existing
   save, are untested.
9. Gen Music covers Gen's stage only.
10. Not every colour was watched on every screen. The red glove in the corner
    of Cammy's VS and win portraits stays red in every colour.
11. The root directory's capacity is unmeasured (451 records fit).
12. Dramatic Battle has one opponent and stage, no story or ending, and no
    choice of partner. Dan and Sakura start almost on top of their partner.
    [EXP-0093](../research/experiments/EXP-0093/README.md#limits) has the rest.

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
RELEASE=0.4.0 bash research/experiments/EXP-0036/release.sh
```

`RELEASE` defaults to 0.1.0 and takes any version up to 0.7.0. The `build` stage of
each version works only from its own commit, which the head of the script lists: since EXP-0145
no older disc can be built from the current code. The builder's own default leaves Dramatic Battle out; the wrapper
turns it on for 0.4.0.
The five stages are `build`, `patch`, `fresh`, `check` and `faults`.
The wrapper also requires the exact prototype conflict, compares two
packages to each other and the candidate digest, checks the original
ZIP before extraction and validates four expected decoder failures after
a successful control. It stops before publishing. The following commands
illustrate the main steps for diagnosis. Use the wrapper for all checks.

```bash
# 1. Build the release image (Track 1 must be d1b778ab…15078).
./invenv.sh python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  build/EXP-0097/release local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
  --cammy-demo final --colours on --dramatic on
# 2. Make the patch. It is encoded twice, decoded, and compared.
./invenv.sh python -B -m tools.disc.make_patch --built-dir build/EXP-0097/release \
  --expect d1b778ab7b093dcd99ee566be905e88523f9db1c5cd7c4c897759f2b3b915078 \
  --stem alpha_2_gold_ultimate --out-dir build/release/v0.4.0-patch \
  --record build/release/v0.4.0-patch/generated.json
# 3. Package the reproducible zip.
./invenv.sh python -B -m tools.release.make_zips 0.4.0 build/release/v0.4.0 \
  --record release/alpha_2_gold_ultimate_v0.4.0.json --patches build/release/v0.4.0-patch
# 4. Extract the original ZIP to a new folder, then check every component.
mkdir build/EXP-0097/fresh && unzip -q "${GOLD_SOURCE_ZIP:?}" -d build/EXP-0097/fresh || exit 1
# Use new dedicated scratch space. check_zips refuses existing or overlapping folders.
./invenv.sh python -B -m tools.release.check_zips 0.4.0 build/release/v0.4.0 \
  build/EXP-0097/roundtrip --record release/alpha_2_gold_ultimate_v0.4.0.json \
  --source-dir build/EXP-0097/fresh
```

## Before Publishing

Keep complete discs, tracks, BIOS files, and extracted assets out of the
package. Publish the zip as a release asset and keep it out of Git
history. The version label `0.4.0` is the project version. Changing it
changes `README.txt` and the zip's hash, but not the patch file. The hardware
check of a disc made from this package is still to do.

Write the notes in `release/notes/`, then publish from the repository owner's account:

```bash
gh release create v0.4.0 --prerelease --target COMMIT --title "0.4.0" --notes-file release/notes/v0.4.0.md build/release/v0.4.0/alpha_2_gold_ultimate_0.4.0_xdelta.zip
```

On every new release, update the GitHub Pages showcase under [`site/`](../site/):
version badges, feature descriptions, curated screenshots/models/gameplay clips
(via `tools/site/build_media.py` and `tools/site/capture_clips.py`), patch
hashes and instructions, emulator vs. physical Saturn testing status, and
citations separating official sources from novel additions. Pushes touching
`site/` deploy automatically through `.github/workflows/pages.yml`.
