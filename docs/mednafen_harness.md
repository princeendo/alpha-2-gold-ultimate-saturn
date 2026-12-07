# Mednafen smoke harness

`tools.mednafen_harness` makes a bounded, muted Saturn launch with a new
profile and records the executable, BIOS, CUE and every CUE FILE's size and
SHA-256. It records the exact argument vector, duration, process outcome and
log hashes in a private manifest. It never modifies the disc or source BIOS.
Each run needs a new output directory. Keep it under ignored `local/evidence/`.

On Windows install stock Mednafen and its DLLs together, provide a legally
obtained North American BIOS, and use Git Bash (the `bash.exe` on PATH may be
WSL without an installed distribution). From the repository root:

```sh
./invenv.sh python -m tools.mednafen_harness \
  --mednafen 'local/tools/mednafen/stock/mednafen.exe' \
  --cue 'local/disc_images/saturn_gold_us/game.cue' \
  --bios 'local/firmware/mpr-17933.bin' \
  --output 'local/evidence/EXP-NNNN/run1' --cart none --seconds 30
```

Use `extram1` or `extram4` for alternate cartridges and a fresh output for
each. The harness forces Saturn, North America, sound enabled and speaker
volume zero. Windows copies the executable and adjacent DLLs into the run
folder because the GUI build writes `stdout.txt` and `stderr.txt` beside its
executable; other platforms retain redirected output in `mednafen.log`. Review
those logs for the version, disc, region, cart and errors. Check the source
identity against the project's catalog before interpreting results. This is a
launch smoke test: timeout and exit code 0 from the harness mean only that the
process remained alive until terminated; they do not prove a successful boot,
gameplay, audio or a passing test. Early exit is reported as failure.

The timeout forcibly terminates the emulator. Do not use this launcher to
produce finalized sound/video recordings or saves. For audio, run a separate
muted session with `-soundrecord`, exit Mednafen normally, and inspect the WAV
offline. For later projects, copy the script and this guide, select the correct
region and firmware in the code, establish source identities and actual visual
or debugger checkpoints, and validate them on that project. The script is not
an input-replay framework. Host-clock input timing drifted on this project;
see [EXP-0027](../research/experiments/EXP-0027/README.md#replay-clock).
Use matched conditions and independently verify checkpoints. Save states are
build-specific; validate memory extraction against the debugger before relying
on it. See the [research protocol](research_protocol.md).
