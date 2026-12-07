# EXP-0038 — Windows Mednafen smoke harness

- Task: EMU-002
- Status: DONE
- Confidence: SUPPORTED for process and initialization only

## Observation and hypothesis

Stock Mednafen 1.32.1 is available on this Windows host. An isolated profile,
stock CUE, and BIOS should initialize the Saturn core without touching inputs.

## Controlled change and prediction

Launch for 15 host seconds with no cart, sound enabled and volume zero. Expect
logs identifying the stock disc, North American region and no cart. A running
process and initialization log alone do not establish visible gameplay.

## Inputs, tool versions, and configuration

Street Fighter Collection (USA) Disc 2, T-1222H V1.000. The private manifest
contains exact filenames, sizes, paths and SHA-256 hashes for the stock CUE,
tracks, BIOS and executable. Stock Mednafen 1.32.1 Windows x64: executable
19,710,976 bytes, SHA-256 `4ac5560a1f0f23de7e86cb8d3550ad06ec327242f7622852da09cafbf3a15bdf`.
North American BIOS: 524,288 bytes, SHA-256
`96e106f740ab448cf89f0dd49dfbac7fe5391cb6bd6e14ad5e3061c13330266f`.

## Procedure and exact commands

From PowerShell in the repository root, using Git Bash and the local inputs:

```powershell
& 'C:\Program Files\Git\bin\bash.exe' ./invenv.sh python -m tools.mednafen_harness --mednafen local/tools/mednafen/stock/mednafen.exe --cue 'local/Alpha2GoldUltimate-Saturn-2026-12-07-windows-test/source/Street Fighter Collection (USA) (Disc 2).cue' --bios local/evidence/EXP-0037/mednafen-profile/firmware/mpr-17933.bin --output local/evidence/EXP-0038/smoke2 --seconds 15
```

## Observed result and evidence

The first run found Windows Mednafen writes logs beside its executable rather
than to redirected stdout. The second copied the runtime to a private folder;
it stayed alive until terminated after 15.5 seconds. Its log reports version
1.32.1, `SGID: T-1222H`, `Region: 0x4`, `Cart: None`, sound and video
initialization. `runtime/stdout.txt` is 3,951 bytes, SHA-256
`af70311e36aa4869805a343c69d785ecd2119396646f47506f79af5b7cbbefae`;
`stderr.txt` is empty. The manifest and logs are in
`local/evidence/EXP-0038/smoke2/`. Forced termination produced exit code 1.

## Conclusion and uncertainty

The harness records and isolates this Windows initialization; the log does not
prove the title appeared. There was no gameplay, frame, audio or physical Saturn
check. Windows GUI logging and timeout behavior were observed; other OSes,
cartridge modes, saved captures and automated input are untested.

## Reproduction

Use the command above with a new output path. See
[the reusable guide](../../../docs/mednafen_harness.md) for limits and setup.
