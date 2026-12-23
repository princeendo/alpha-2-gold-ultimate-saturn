# EXP-0064 — Windows repack of the 0.1.0 candidate

Task: QA-002
Status: DONE
Confidence: CONFIRMED for the two archives compared, 2026-12-12

## Observation and hypothesis

EXP-0036 produced identical ZIPs twice on macOS. If the writer fixes
all platform metadata, repackaging those same members on Windows should
match the candidate byte for byte.

## Controlled change and prediction

Keep the version, release record, patch and generated README fixed. Compare
the Windows output with the archived package. If host identifiers alone
explain a mismatch, replacing those fields in memory should recover the
entire expected SHA-256. No disc bytes or package on disk are edited.

## Inputs, tool versions, and configuration

Windows, Git Bash, revision `a804f2ecd2ccf7500ff27d543357858364d688a0`,
uv 0.12.7, Python 3.12.14, xdelta3 3.2.2. Use the USA Disc 2
`T-1222H V1.000` components, sizes and hashes in the
[release record](../../../release/alpha_2_gold_ultimate_v0.1.0.json).
Verified all three before the test and after applying the patch to a copy.
The [original ZIP](../EXP-0036/README.md) and Windows ZIP each have
8,044,289 bytes. The two members are identical.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `alpha_2_gold_ultimate_0.1.0_xdelta.zip` (original) | 8044289 | `8ef518ebf0df4f846d09133acfdda4fc17a7e5b54a6fc03c39d94bf991a52548` |
| Same filename (Windows) | 8044289 | `1e9fd88f373ba46b5f473cbe77de3aba576c1e1cd92b45e9c11b9c93d9e54cae` |
| `README.txt` | 1325 | `d5eca326c42dad417542ee9beeb7a9e837e39fdc188a3bbdb6fa30bdf3dc9325` |
| `alpha_2_gold_ultimate.Track1.xdelta` | 8316849 | `df25ab05b2c8126a3a63f9f64d67d0e36833f21f900d2744c087c044e5ddd35f` |

## Procedure and exact commands

Use a fresh scratch path each time. The audit used `build/setup-audit.Pu87kq`.
Run from the repository root with the verified inputs in `source` and
`patches` under the private test folder.

```bash
p=local/Alpha2GoldUltimate-Saturn-2026-12-07-windows-test
a=$(mktemp -d build/setup-audit.XXXXXX)
sha256sum "$p/source/"* "$p/patches/"*.zip
./invenv.sh python -B -m tools.release.check_zips 0.1.0 "$p/patches" "$a/verify" --record release/alpha_2_gold_ultimate_v0.1.0.json --source-dir "$p/source"
sha256sum "$p/source/"* "$a/verify/package/"*
./invenv.sh python -B -m tools.disc.build_noop "$p/source" "$a/noop"
./invenv.sh python -B -m tools.release.make_zips 0.1.0 "$a/repack" --record release/alpha_2_gold_ultimate_v0.1.0.json --patches "$a/verify/package"
cmp -l "$a/repack/"*.zip "$p/patches/"*.zip
```

## Observed result and evidence

The no-op succeeded and all three patched outputs matched the record.
`cmp -l` found exactly two differences. At one-based positions 8044136
and 8044192 the Windows value was `00` and the candidate value `03`.
Each follows `50 4B 01 02 14` in a central directory header.
[make_zips.py](../../../tools/release/make_zips.py) constructs `ZipInfo`
without specifying `create_system`. With only those two bytes changed to
`03` in memory, the SHA-256 matched the original ZIP.

## Conclusion and uncertainty

The Windows repack differs only in host metadata. A Windows user can
apply the existing ZIP successfully. This test did not regenerate the
patch from builder inputs or establish reproducibility across other
compression libraries.

## Reproduction

Repeat the comparison above. In PowerShell, substitute the new scratch
path for `$a`. Check the two offsets before testing the prediction.

```powershell
$a = 'build/setup-audit.Pu87kq'
$b = [IO.File]::ReadAllBytes((Get-ChildItem "$a/repack/*.zip").FullName)
foreach ($i in 8044135,8044191) {
    [BitConverter]::ToString($b,$i-5,7)
    $b[$i] = 3
}
[BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($b)).Replace('-','')
```

## QA-004 follow-up · 2026-12-12

Prediction confirmed on the same Windows toolchain. Pinning both
`ZipInfo.create_system` values to 3 restored byte identity. The original
package passed the hardened verifier. Repacking its extracted patch
reproduced the original ZIP. Independently encoding the verified
EXP-0036 release image against the verified stock tracks reproduced
the original patch and ZIP too. The byte counts and SHA-256 values are
the original rows above and the three [release record](../../../release/alpha_2_gold_ultimate_v0.1.0.json)
outputs. The stock components still matched after the fault run.

Use the same `p` as above and a fresh `a` (this run used `build/qa004-win`).
The input image under `build/EXP-0036/release` already existed. This
checks packaging independently of the still pending rebuild from source.

```bash
set -e
a=$(mktemp -d build/qa004.XXXXXXXX)
./invenv.sh python -B -m tools.release.check_zips 0.1.0 "$p/patches" "$a/check" --record release/alpha_2_gold_ultimate_v0.1.0.json --source-dir "$p/source"
./invenv.sh python -B -m tools.release.make_zips 0.1.0 "$a/repack" --record release/alpha_2_gold_ultimate_v0.1.0.json --patches "$a/check/package"
cmp "$a/repack/"*.zip "$p/patches/"*.zip
./invenv.sh python -B -m tools.release.check_faults "$p/source" "$a/check/package/"*.xdelta "$a"
sha256sum "$p/source/"*
./invenv.sh python -B -m tools.disc.make_patch --source-dir "$p/source" --built-dir build/EXP-0036/release --expect 7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136 --stem alpha_2_gold_ultimate --out-dir "$a/encoded"
cmp "$a/encoded/"*.xdelta "$a/check/package/"*.xdelta
./invenv.sh python -B -m tools.release.make_zips 0.1.0 "$a/rebuilt" --record release/alpha_2_gold_ultimate_v0.1.0.json --patches "$a/encoded"
cmp "$a/rebuilt/"*.zip "$p/patches/"*.zip
```

The fault runner checked a successful decode against the target hash
first. All four cases exited 1. Track 2 produced the short-source error.
The already patched track, changed source byte and damaged patch gave
the expected checksum mismatch. Fixture locations and reasons match
[EXP-0036](../EXP-0036/README.md#patch-failure-cases). Each stage also
failed separately when run with missing inputs in an isolated export.
The [synthetic stage tests](../../../tests/release_stages.sh) propagated
exit 17 through every logging pipeline and distinguished the expected
prototype conflict from unrelated failure, success or leftover output.

## macOS rebuild · 2026-12-22

QA-004 and QA-005. Prediction: the pinned inputs rebuild the release image,
patch and ZIP byte for byte on the original build host.

macOS 26.7.3, uv 0.11.7, Python 3.13.13, NumPy 2.5.5, SciPy 1.18.1,
xdelta3 3.2.2. Fresh clone at `844ff7e451e492d42c5732c36717349d2782ae25`
under `build/QA-005/project`, with copies of the six inputs and links to two
read-only, MIT-licensed sibling repositories:

| Sibling file | Checkout revision | Git blob |
| --- | --- | --- |
| `night_warriors_deluxe/tools/sh2/asm.py` | `876cd71192cd0c6e6df979bf402169d14db3471d` | `1ab1d1e799123fbba88819a46b5282883bcae574` |
| `sor_collection_saturn/tools/disc/iso_to_bin.py` | `95247a5a2c1908389e4b49a9cee9b7dfd5ecab56` | `9734b274f21d6f406a831c840bd89a3b929cae04` |

The sector encoder blob is the one used in [EXP-0006](../EXP-0006/README.md).

**First run failed.** Only the assembler was linked. The image build stopped
with `No module named 'iso_to_bin'` and the wrapper exited 1 at `build`
without running later stages. The release guide and the wrapper had named
only the assembler. The wrapper now checks for both files before building.
This check was added after the passing run and is covered by the
[synthetic stage tests](../../../tests/release_stages.sh).

**Second run passed**, in a new clone with both siblings. All five stages
exited 0 in 112 seconds.

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| Track 1 | 481282704 | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` |
| `alpha_2_gold_ultimate.Track1.xdelta` | 8316849 | `df25ab05b2c8126a3a63f9f64d67d0e36833f21f900d2744c087c044e5ddd35f` |
| `alpha_2_gold_ultimate_0.1.0_xdelta.zip` | 8044289 | `8ef518ebf0df4f846d09133acfdda4fc17a7e5b54a6fc03c39d94bf991a52548` |

`cmp` found the patch and ZIP equal to the 2026-12-07 originals. The
generated record equals the tracked one. The original ZIP
(`0f8b03f48421219441e40ca233db984470218c5f3222f74e0ad379556b455979`)
was extracted afresh, and the package applied to it gave all three expected
components. The prototype build gave the expected conflict, and the four
bad inputs gave the expected decoder errors. The source tracks were
unchanged afterwards. Logs are in `local/evidence/EXP-0036/run.rPWIm3F7`
(failed) and `run.6QjYMZuB` (passed).

This covers the 0.1.0 image only. No emulator or console run was made; the
image is the one already covered by [EXP-0035](../EXP-0035/README.md).

To reproduce, follow the [release guide](../../../release/README.md#rebuild-the-patch-from-this-repository)
in a fresh clone whose parent folder holds both siblings.
