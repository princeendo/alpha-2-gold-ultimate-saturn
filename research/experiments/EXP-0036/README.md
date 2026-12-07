# EXP-0036 — REL-001 release patch round trip

- Task `REL-001`
- Status `DONE` (see [Gate result](#gate-result))
- Confidence `CONFIRMED` for the build, the patch, the package, the round
  trip and the failure cases (byte comparison and SHA-256 on the host,
  xdelta3 3.2.2), and `CONFIRMED` in Mednafen 1.32.1 for the cold-boot
  selection gate on the patched copy. No physical result is added: HW-002
  (`REPORTED`) ran the same Track 1 bytes built directly, and nobody has
  applied this package and run the result on a console.

## Question and controls

REL-001 asks whether a fresh copy of the pinned source, patched with the
documented xdelta package, matches every intended output hash. The
intended outputs are the QA-001 release scope (Colin, 2026-12-06): Track 1
`7671b4fd…c8136` with the stock Track 2 and CUE
([EXP-0035](../EXP-0035/README.md#release-candidate-and-failure-case)).

Controls: the source manifest in [references/README.md](../../../references/README.md),
the EXP-0035 release hashes, and the original ZIP in Colin's source
folder as the fresh copy.

Two failure cases were exercised:

1. **The design-review failure case.** The only committed design review
   that names one is the INT-001 integration review (EXP-0027): `--layout
   prototype` must exit 1 and write nothing. REL-001 had no design review
   of its own.
2. **The patch's own failure case**, defined here: the package applied to
   an input that is not the pinned Track 1, or a damaged patch, must fail
   and must not yield a file that passes the documented hash check.

## Inputs and tools

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| `Street Fighter Collection (USA) (Disc 2).zip` (original archive, the fresh copy) | 428,418,332 | `0f8b03f48421219441e40ca233db984470218c5f3222f74e0ad379556b455979` |
| Stock Track 1 | 472,573,248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| Stock Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| Stock CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| EXP-0003 `track1-files.json` | 119,217 | `6ca4a98a20b75004bdada3fbaae1391ec43db884c5f70c7b62ead6fc9d8cf04e` |
| EXP-0005 `final-isolated/run.wav` | 29,568,048 | `dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59` |
| EXP-0025 `portrait-stock/cammy-portrait.bin` | 9,728 | `8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e` |

- The combined builder `research.experiments.EXP-0027.build_combined`
  (the normal entry point) with no options, at this commit. Python
  3.13.13, NumPy 2.5.5, SciPy 1.18.1 through `./invenv.sh`.
- xdelta3 3.2.2 (Homebrew, `/opt/homebrew/bin/xdelta3`,
  `3c5eb303…fcfca`), macOS 26.7.3. Info-ZIP UnZip 6.00 for the fresh
  extraction.
- New, adapted from `night_warriors_deluxe` at
  `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT), with the changes named
  in each module's docstring and in the
  [source catalog](../../../references/README.md#tool-provenance):
  `tools/disc/make_patch.py`, `tools/release/make_zips.py`,
  `tools/release/check_zips.py` and their synthetic tests. The sibling
  repository was only read.
- New: [release.sh](release.sh), which runs every step below.
- Mednafen 1.32.1 agent build (`2fc3d547…eaaf`) through the unchanged
  EXP-0029 `select_gate.sh` and EXP-0028 `launch.sh`: SDL dummy video and
  audio, background app, `-sound.volume 0`, and a copy of the isolated
  `local/mednafen/gold-us` profile.

## Procedure

`bash research/experiments/EXP-0036/release.sh` runs five stages and
writes one log per stage under `local/evidence/EXP-0036/`:

1. `build` — the default image into `build/EXP-0036/release`, then
   `--layout prototype` into `build/EXP-0036/prototype`.
2. `patch` — `tools.disc.make_patch` with `--expect 7671b4fd…c8136`. It
   requires every source hash to be in the source manifest, the disc
   header to be unchanged and only BIN tracks to differ. It encodes the
   patch twice (`-e -9 -S none -A -W 16777216`), requires equal bytes,
   decodes it and compares the result with the build. Then
   `tools.release.make_zips` runs twice and the two zips are compared.
3. `fresh` — hashes the original ZIP and extracts it into the new folder
   `build/EXP-0036/fresh`.
4. `check` — `tools.release.check_zips` copies the three fresh components
   into `build/EXP-0036/roundtrip/disc`, checks the copies against the
   record, unpacks the zip, applies its patch with the command in its
   `README.txt`, puts the result in place of Track 1, and compares every
   component with the record. `cmp` then compares the folder with the
   build, and the fresh copy is hashed again.
5. `faults` — applies the package's patch to four wrong inputs.

## Observed result and evidence

### Build and the design-review failure case

| Build | Arguments | Exit | Output |
| --- | --- | ---: | --- |
| release | none | 0 | Track 1 `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` (481,282,704 bytes), Track 2 `77f50b84…5ae2`, CUE `a5f0d6fd…1345` |
| prototype | `--layout prototype` | 1 | none. `Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3` |

The release build equals the EXP-0035 and HW-002 image. The failure case
still refuses to build.

### Patch and package

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| `alpha_2_gold_ultimate.Track1.xdelta` | 8,316,849 | `df25ab05b2c8126a3a63f9f64d67d0e36833f21f900d2744c087c044e5ddd35f` |
| `alpha_2_gold_ultimate_0.1.0_xdelta.zip` (`README.txt` and the patch) | 8,044,289 | `8ef518ebf0df4f846d09133acfdda4fc17a7e5b54a6fc03c39d94bf991a52548` |
| [Record](../../../release/alpha_2_gold_ultimate_v0.1.0.json) (tracked) | 1,101 | |

- Both encodes gave the same bytes, and the decode equalled the build
  (`deterministic` and `round_trip` true in the record). Both zips were
  equal (`zip reproducible`).
- `xdelta3 printhdrs` (`printhdrs.txt`): header indicator `none`, no
  secondary compressor, 29 windows, each `VCD_SOURCE VCD_ADLER32`. The
  file starts `D6 C3 C4 00`. It is plain VCDIFF with a checksum on every
  window.
- Only Track 1 differs from the source. Track 2 and the CUE are listed as
  unchanged components. The disc header (first 512 bytes of sector 0 user
  data) is unchanged, MD5 `ee7d1c9a5dd5dfbbfe3bcc1bede79fec`.

### Round trip on a fresh copy

| Component of `roundtrip/disc` | Bytes | SHA-256 | Record | `cmp` with build |
| --- | ---: | --- | --- | --- |
| Track 1 | 481,282,704 | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` | matches | equal |
| Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` | matches | equal |
| CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` | matches | equal |

The ZIP hashed to its manifest value and its three members to theirs
before and after the check. `check_zips` exited 0.

### Patch failure cases

`xdelta3 -d -f -s SOURCE PATCH OUT` with the patch taken from the unpacked
package:

| Case | Source | Exit | Message | Output left |
| --- | --- | ---: | --- | --- |
| `patched-twice` | The patched Track 1 | 1 | `target window checksum mismatch` | none |
| `one-byte` | Stock Track 1 with offset 235,200,016 (sector 100,000, first user byte) changed `03` to `FC` | 1 | `target window checksum mismatch` | 234,881,024 bytes (`fa19a93a…531a`), incomplete |
| `track2` | Stock Track 2 | 1 | `source file too short` | none |
| `damaged-patch` | Stock Track 1, patch byte 4,158,424 inverted | 1 | `target window checksum mismatch` | 469,762,048 bytes (`37291f64…6881`), incomplete |

Every case failed. In two of them xdelta3 3.2.2 left an incomplete output
file, 14 and 28 whole 16 MiB windows long. Neither has the target size or
hash. So the exit status and the SHA-256 check both catch the failure,
but a user who ignores both would have a truncated Track 1. The release
guide and the package `README.txt` tell the user to check the hash, and
the guide says to delete the incomplete file. `check_zips` deletes it
itself.

**Harness fault.** The first `faults` run reported `one-byte` as `file
open failed`: the helper named its output file after the case and removed
the one-byte source it had just made. The output is now `out-CASE.bin`.
The other three cases gave the same lines in both runs. The first log was
overwritten by the rerun.

### Emulator check of the patched copy

The round trip already shows the patched folder is the QA-001 image byte
for byte, so every EXP-0035 emulator result applies to it by hash. As one
direct check of the patched copy, the unchanged EXP-0029 selection gate
cold-booted `build/EXP-0036/roundtrip/disc` through its CUE, pad input
only, with `--expect cammy`:

| Check | No cart | 4 MiB |
| --- | --- | --- |
| Result | `all checks passed` (33 checks), exit 0 | `all checks passed` (33 checks), exit 0 |
| Unlock byte at the title and on entering each mode | `00` | `00` |
| Arcade and Training M. Bison cell | `0A 18 1E`, live round as `1E` | same |
| Versus list | flags `F0`, rows `00..11` then `1E`; live round `1E` against `00` | same |
| Survival and Akuma cell | `0A 18 0A` | same |
| First Arcade opponent | `0C` | `0C` |

The two logs are identical except for the `Cart:` line. The no-cart log
equals the EXP-0034 `select-none.log` (the HW-002 image built directly)
line for line. The 4 MiB log differs from the EXP-0034 one in the first
Arcade opponent only (`0C` here, `0D` there) and the files that opponent
loads. That draw follows selection timing
([EXP-0029](../EXP-0029/README.md#arcade-route)), and the image bytes
are the same in both runs, so it is not a difference in the image. The
gate does not exercise Gen Music, the jab or Rose; those rest on the hash
equality with EXP-0035.

## Evidence files

Under `local/evidence/EXP-0036/`:

| File | SHA-256 |
| --- | --- |
| `build.log` | `2fb6fcd697ebc7dca0aa93a9c0397bd70b591e469633b6a0f38eefba1c7b0a5a` |
| `build-release.log` | `52cbb631468f0ebb32e87bec94012652e2c0344dedb1274b62704f2c7be76b85` |
| `build-prototype.log` | `59c0b5b18a91171dba5aa14c8d43eda3dcb140c3031e7bd41a7ab4655ab5e64e` |
| `patch.log` | `34ed89768d07e5772c5c1abe246ba35d63c47e8e419aa2b714acd9f1458c2816` |
| `printhdrs.txt` | `45f00aa97bdd8e4d417a32879d127129a1d5c037ec8c02861eee20cfb367c069` |
| `fresh.log` | `32a8bcd209c31f4f8bc839125c05457d9ee7ab0d8ced6b39d83e7d206b430b24` |
| `check.log` | `bca5c06e42f7d875c33647bb1eb12a3d1eca2a29f1517814e1241c8bdb4ce026` |
| `faults.log` | `1447b78a7af7daa859093142ff54e6f3559fe64227541f8d8d6ef82efcd33d88` |
| `select-none.log` | `30121fec33a358e52d08cc9848ec1302357da6d7c2987af8e8d52f656d01005c` |
| `select-extram4.log` | `b07bb399d83691ade77531ccb7533acd4836eba252674ded60df114593d22cfa` |
| `select-roundtrip-none/mednafen.log` | `f761877f93eb88c5bef69799491881c6e6bd459d2bdeabc37ff49f768b29399f` |
| `select-roundtrip-extram4/mednafen.log` | `a7bc34974f2c7b1209be12f029d2dffe95a1b8a31e14628f9fa7b6e6823afbd8` |

## Conclusion and uncertainty

The package turns a fresh copy of the pinned source into the QA-001
release image, and nothing else in the folder changes. Users keep Track 2
and the CUE. No additional input is needed to apply it.

- Only xdelta3 3.2.2 on macOS was tested as a patcher. Delta Patcher, Rom
  Patcher JS and other VCDIFF readers are untested.
- A source that differs from the pinned Track 1 only in bytes the patch
  replaces would still give the correct output. This was not constructed.
- The version label `0.1.0` comes from `pyproject.toml`. It appears in
  the zip name and `README.txt`, so changing it changes the zip hash but
  not the patch hash.
- Nothing was published or tagged. The emulator coverage is the EXP-0035
  table plus the cold-boot gate here. No console has run a disc made from
  this package.

## Gate result

**Passed on 2026-12-07.** A fresh copy of the pinned source patched with
the documented package matches every intended output hash. The record
gives the patcher version, the components to keep, and the application
instructions ([release guide](../../../release/README.md)). No additional
input is needed. The design-review failure case and the four patch failure
cases behaved as required, and no result shows that the design needs
revision. Physical sign-off of the package stays with Colin.

## Reproduction

From the repository root in Bash, with the builder inputs above, xdelta3
on the path, and the original ZIP at
`~/Downloads/alpha_2_base/Street Fighter Collection (USA) (Disc 2).zip`
(or `GOLD_SOURCE_ZIP=PATH`):

```sh
bash research/experiments/EXP-0036/release.sh    # build patch fresh check faults
ev="$PWD/local/evidence/EXP-0036"
cue="$PWD/build/EXP-0036/roundtrip/disc/Street Fighter Collection (USA) (Disc 2).cue"
for cart in none extram4; do
  bash research/experiments/EXP-0029/select_gate.sh "$cue" "$ev" "$cart" roundtrip \
    --expect cammy > "$ev/select-$cart.log" 2>&1
done
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q -p no:cacheprovider
```
