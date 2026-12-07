# External patching tools

The release patch builder and checker use `xdelta3`; the independent SSP
entry check uses `bspatch`. They are external executables, not Python
requirements. Tests that need either tool skip if it is absent. A skipped test
does not verify patch compatibility. The project does not require `bsdiff` to
build SSP patches; its own builder produces BSDIFF40 data.

## Windows x64 setup

These steps describe the versions checked on 2026-12-07. Keep downloads under
ignored `local/tools/` and never commit executables or archives. Download:

- [xdelta 3.2.2 Windows x86-64](https://github.com/jmacd/xdelta/releases/download/v3.2.2/xdelta3-3.2.2-windows-x86_64.zip), SHA-256 `d48f7651d86b78fdca397057b46601f89131f37219675df736db70af44ec3379`.
- [bsdiff-win 4.3 Windows x64](https://github.com/reitowo/bsdiff-win/releases/download/v4.3/bsdiff-v4.3-win-x64.zip), SHA-256 `de2962432c302f89b55deff3d82dc97b383fad21e789d15c6613e968ce661df0`. This is a third-party Windows port; `bspatch` is an independent checker, not the official Sega Saturn Patcher.

Verify each archive with `Get-FileHash -Algorithm SHA256 <archive>` before
extracting. Extract xdelta to `local/tools/xdelta/` (its archive contains the
`xdelta3-3.2.2-windows-x86_64` directory) and bsdiff-win to
`local/tools/bsdiff/v4.3/`. The tested executable hashes are:

- `xdelta3.exe`: `732980d52f9220dc81817ccdd0c295eadce8a0048a24c2a771a73f791ac824e9`
- `bspatch.exe`: `97eb1cf15c912d090b072b7997f7d92a50ccf52c3353ae867f87c18ac4cc5be5`

From PowerShell at the repository root, add both directories to the current
process PATH (Git Bash launched from it inherits the PATH):

```powershell
$env:Path = "$(Resolve-Path local/tools/xdelta/xdelta3-3.2.2-windows-x86_64);$(Resolve-Path local/tools/bsdiff/v4.3);$env:Path"
Get-Command xdelta3, bspatch
xdelta3 -V
```

For future Windows sessions, add those two absolute directory paths to the
user PATH in Windows Environment Variables, then start a new terminal. Existing
terminals and applications may retain their old environment; use the command
above there or restart the application. If the checkout moves, update the user
PATH. Alternatively, `tools.disc.make_patch`, `tools.release.check_zips`, and
`research.experiments.EXP-0037.check_entries` accept `--xdelta` or `--bspatch`
with an executable path; the release shell script and the tests use PATH.

In Git Bash, from the repository root, verify the actual executables using
synthetic data and check that no tests were skipped for missing tools:

```bash
./invenv.sh pytest -q tests/unit/test_disc_make_patch.py tests/unit/test_release_zips.py tests/unit/test_make_ssp.py
```

On this Windows setup all 28 passed, including xdelta round trips and
`test_system_bspatch_applies_the_patch`, which applies a project-generated
BSDIFF40 patch and compares the output. This is not a new game-image or SSP
runtime test. For macOS, EXP-0036 used Homebrew xdelta3 3.2.2 and EXP-0037
used `/usr/bin/bspatch`; verify versions and run the same synthetic checks on
any other setup. The official Saturn patcher and its runtime requirements are
documented separately in [EXP-0037](../research/experiments/EXP-0037/README.md).
