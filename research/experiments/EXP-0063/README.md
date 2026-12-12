# EXP-0063 — Windows repack of the 0.1.0 candidate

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
