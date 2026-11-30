# EXP-0005 — Gen's Saturn stream and arcade cue

- Task `BGM-001`
- Status `DONE`
- Confidence `CONFIRMED` for the matched emulator replays, the Saturn
  playback path, and the measured audible repeat on each platform.

## Hypothesis and controls

Gen's alley uses one stage cue on each platform. A stage request should
identify its source, and the cue should be recognizable before and after
round one ends. Use Ryu versus CPU Gen in Arcade on both releases, with
no fight inputs after character selection. The two releases choose the
opening opponent at different points. The CPS-II replay uses native inputs
from power-on with a timing that selects Gen.

The stock Saturn asset and waveform comparison is in
[EXP-0004](../EXP-0004/README.md). This experiment follows that cue from the
stage's request through the sound driver and compares the matched CPS-II
fight with an isolated recording of the same QSound cue.

## Inputs and tools

- [Pinned USA Saturn disc and Asia `sfz2al` set](../../../references/README.md).
  Rechecked the CUE, both Saturn tracks, `sfz2al.zip`, and the QSound
  archive after the trials. All SHA-256 values matched the catalog.
- Saturn program `0.BIN;1`, Track 1 LBA 30, 291,368 bytes, SHA-256
  `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d`.
  Extracted the 2,048-byte user-data portions and verified the result
  against the EXP-0003 ISO inventory. The first vector and live logged
  instructions agree with a load base of `0x06008000`.
- Saturn roster checkpoint `match/ryu-select.mc0` from
  [EXP-0001](../EXP-0001/README.md), 2,057,024 bytes, SHA-256
  `855527975e0c1727cc47d49286e8cc8b119556c255be760139256b6e038e6ca2`.
  Stock Mednafen 1.32.1 first, then the read-only agent trace with the same
  checkpoint, NA region and BIOS, no cartridge, and a muted 48 kHz WAV.
- The agent build is Mednafen 1.32.1 with the GPL-2.0 frontend patch at
  `vendor/mednafen/patches/0001-agent-interface.patch` in
  `cyberbots_saturn_en_translation` (`bac6fde0744b67e64c580d4f05dc9c7c66a97d9c`).
  The unchanged build at `vendor/mednafen/build-agent/src/mednafen` has
  SHA-256 `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`.
  Use the unchanged client and disassembler from `night_warriors_deluxe`
  at `876cd71192cd0c6e6df979bf402169d14db3471d`, `tools/mednafen/agent.py`
  and `tools/sh2/disasm.py`, under that repository's MIT license. The
  [disc-read interposer](../EXP-0003/disc_reads.c) is unchanged.
- Homebrew stock MAME 0.289, 48 kHz stereo WAV, `-video none -sound none`.
  Lua logs the low-byte writes to the stock QSound shared window. The
  game and service trials use stock menu inputs. The isolation trial
  submits the full packet from the native service test once. No Saturn
  runtime or disc bytes were changed. The Lua trace adapts the QSound
  tap and service menu timing from `research/experiments/EXP-0070/arcade_cue.lua`
  in the same MIT-licensed Night Warriors revision above. The input
  schedule, expanded mailbox trace, and isolated replay are for Gold.
- Apple clang 21.0.0, Python 3.13.13, NumPy 2.5.5, SciPy 1.18.1, FFmpeg
  9.0.1. The Sega manual defines the Saturn PCM driver parameters. MAME's
  CPS-II driver identifies the shared QSound window.
  [Saturn sound driver manual, §§4.2 and 6.4](https://antime.kapsi.fi/sega/files/ST-241-042795.pdf),
  [MAME 0.289 CPS-II memory map](https://github.com/mamedev/mame/blob/mame0289/src/mame/capcom/cps2.cpp#L1190-L1196).

## Saturn request and playback

In the stock replay, the `FIGHT!` screenshot shows Ryu and Gen in the alley.
The agent replay reaches the same match and its WAV matches the same
`S120.MUS` and `S121.MUS` PCM found in the stock capture. The trace below
uses emulator frames from one run. Wall-clock input scheduling can shift
frame numbers between replays.

| Address | Observed behavior |
| --- | --- |
| `0x0601F8EA`–`0x0601F8F4` | The normal stage branch indexes the cue table at `0x0604998C`. Stage `0x11` maps to cue `0x12`. The call at `0x0601F8F2` passes request `r4=1` and cue `r5=0x12`. |
| `0x060193D6` → `0x0601A27C` | Dispatch and stream setup, observed at frame 2104. The cue passed to setup is `r4=0x12`. |
| `0x0601A3B8` → `0x0601A79C` | Two name-building calls use `r4=0x12` and `r5=0` then `1`. The routine formats `S120.MUS` and `S121.MUS`. The two-file setup queues the first file once and gives the second a repeat argument of `0x7FFFFFFF`. |
| `0x0601AB44` → `0x060311B4` | At frame 2105 the SH-2 posts PCM start `0x8500` to the sound driver at `0x25A00710`. The logged parameter writes include `0xE0`, buffer word `0x7800`, `0x2000` samples per channel, and pitch `0x79CE`. The programmed pitch is nominally 32 kHz. |
| `0x060387B4` | First CD play call with scanner FAD `0x1811C` at frame 2106. The second call has FAD `0x1823C` at frame 5307. Subtract 150 for the first sectors of S120 and S121. The latter call corresponds to the wrap back to the body file. |

At a live debugger read in the first round, all eight 4 KiB chunks in
SCSP RAM `0x78000`–`0x7FFFF` match `S120.MUS` byte for byte. The first four
chunks begin at file offsets `425984`, `434176`, `442368`, and `450560`.
Each of the other four starts 4,096 bytes later than its partner. This
links the two alternating disc channel blocks to the two contiguous
sound-RAM channel regions. The read came directly from the debugger.

The recording places the start of the intro at 35.443 seconds and the
body at 40.050 and 92.015 seconds. The 4.608-second intro and 51.964-second
repeat agree with the nominal file sizes and the ordered disc read trace.
Gen won round one during the body. Round two shows one win marker and a
reset timer. The stage request and PCM start were each issued once, and
the second pass of S121 occurs at the expected phase in round two.

## Arcade cue and transitions

The game trace labels Ryu and Gen in the same alley. At frame 3426
(57.447 seconds) the 68000 writes `0x10` at `0x618002` with the other
stage-packet fields zero. The stage sound aligns to code `0010` from
Capcom's Sound & Voice Test, including a 0.994 one-second match in active
play. The common `0x90` write shortly before the round is a separate event.
A replay that sent `0x90` by itself did not reproduce the cue.

The native sound test issues `FF07` about 14.09 seconds after the request
and the audio fades out. To observe sustained playback, the isolation
trial enters the same menu and submits its observed `0010` packet without
pressing Player 1 Shot 1. A partial copy of the mailbox stayed silent.
The full sequence through `0x61801E` produces the same cue. The native
match mix independently matches the clean recording, so the isolation
trial can be used to measure the repeat beyond the match's duration.

| Event | Result |
| --- | --- |
| Round one start | QSound `0x10` follows the first `A7` announcement. The isolated cue aligns to the in-match music with a 40.672-second recording offset. |
| Round one KO and round two | Waveforms at 71.672, 74.672, and 78.672 seconds match the clean cue at the same offset. Round two announces `A2` at 74.987 seconds and `A7` at 76.529 seconds. The music stays at the same phase. |
| Match loss | At 92.023 seconds a `0x92` packet accompanies the end of the second round. A window at 89.672 seconds still matches the stage cue. The same-phase score drops from 0.525 there to 0.038 at 93.678 seconds. |
| Sustained isolation | Excerpts from different positions recur at offsets of about 50.46–50.48 seconds. For example, the 22-second excerpt matches at 72.480 and 122.944 seconds, with scores 0.877 and 0.975. The audible CPS-II period is about **50.47 seconds**, versus **51.96 seconds** on Saturn. |

The exact QSound sequencer loop instruction and sample-accurate trim
remain outside this measurement. The soundtrack option and its effect on
voices and sound effects belong to `BGM-002`. Hardware is untested.

## Background emulation and reproduction

Use a fresh output directory for each run. The SDL dummy driver keeps
video off the desktop. `SDL_MAC_BACKGROUND_APP=1` keeps SDL from asking
macOS to foreground the process at launch. The Saturn key schedule lives
inside SDL via [sdl_replay.c](sdl_replay.c). The stock run verified the same
fight and a non-silent WAV. MAME uses its Lua input API and still saves
native screenshots and a stereo WAV. The macOS monitor recorded zero
activation events and zero frontmost samples for the three final MAME trials.
The shell launch follows the background process pattern in the MIT-licensed
`sor_collection_saturn/tools/saturn/run_bench.sh` at `93aaf27961af24ae97e0e94b821fdc9809c7d51d`,
with dummy video, autosave restore, and emulator-local inputs here.
[SDL macOS background hint](https://wiki.libsdl.org/SDL3/SDL_HINT_MAC_BACKGROUND_APP).

Run from the repository root.

```sh
exp="$PWD/research/experiments/EXP-0005"
record="$PWD/local/evidence/EXP-0005"
"$exp/capture_saturn.sh" stock
"$exp/capture_saturn.sh" trace
```

The helper prints the run directory. Compare its WAV with the EXP-0004
ISO catalog using `compare_stream.py` with `S120.MUS 0.65 0.75` and
`S121.MUS 1 0.75`. The two highest S121 matches in the trace lie about
51.96 seconds apart. Compare each 4 KiB slice of `scsp-pcm.bin` with the
corresponding offsets in the catalog-verified S120 payload.

Run the following with `trial=match` and `seconds=145`, then with
`soundtest` and `34`, and `isolated` and `154`. A fresh `nvram` directory
is required to reproduce the match selection timing.

```sh
mkdir -p "$record"
swiftc -swift-version 5 -o "$record/watch_activation" "$exp/watch_activation.swift"
roms="$PWD/local/references/arcade"
trial=match
seconds=145
run=$(mktemp -d "$record/mame-$trial.XXXXXX")
(
  cd "$run"
  SDL_VIDEO_DRIVER=dummy SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
    SDL_MAC_BACKGROUND_APP=1 GOLD_MAME_TRIAL="$trial" \
    "$record/watch_activation" /opt/homebrew/bin/mame sfz2al \
    -noreadconfig -nowriteconfig -rompath "$roms" -video none -videodriver dummy \
    -window -nomaximize -sound none -keyboardprovider none -mouseprovider none \
    -joystickprovider none -nothrottle -samplerate 48000 -seconds_to_run "$seconds" \
    -cfg_directory cfg -nvram_directory nvram -snapshot_directory . \
    -autoboot_delay 0 -autoboot_script "$exp/capture_arcade.lua" \
    -wavwrite "$run/run.wav" -verbose > run.log 2>&1
)
```

For the retained captures below, reproduce a second-round comparison and
one loop-window measurement.

```sh
ref="$record/final-isolated/run.wav"
match="$record/final-match/run.wav"
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 \
  python -B "$exp/compare_captures.py" "$ref" "$match" 38 0.75 --from 78.6 --to 79.6
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 \
  python -B "$exp/compare_captures.py" "$ref" "$ref" 22 0.75 --from 72.3 --to 123.9
```

## Private evidence

Files are under `local/evidence/EXP-0005/`.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `gen-stock/run.wav` | 8081064 | `dccf66ed24619b685ad1fa19daa3938383a6af09f5cb46ae3123cc9278703ddd` |
| `gen-agent/run.wav` | 19034412 | `b91e40857c91b93116c5bea5c16a28dbcc1eb689d320819bb24e4a4f2c078ad5` |
| `gen-agent/agent/events.log` | 28875 | `32548a6298511666edce125b4f40827e6d6fa98ec0f3b4f6dd185a757b9e3b4d` |
| `gen-agent/mednafen.log` | 109251 | `4748f3de4eecf82b2fe07be9917c17e4c5b68a71456705dc3fbaad8ce7f2b3d2` |
| `gen-agent/scsp-pcm.bin` | 32768 | `8f735770c65de8a8ab6cff1a92ca38c225a9aa2849a8aeb0884767ca88b4c9ce` |
| `final-match/run.wav` | 27840048 | `1fbdc10b6de91c562352ff453924ffcc408b29585c6dcf2d7e00eb981bb26965` |
| `final-match/run.log` | 101275 | `22696f45b269a968207bb2a1bd242c76184889957213411ce52baf119d6d14a1` |
| `final-match/frame-3497.png` | 26669 | `8797d4f85cfb24727bc43a651fa797bb71e6cb28a3eb9cc656b97a5de78af008` |
| `final-match/frame-4900.png` | 23643 | `4fba68e8e677faa7762d444cde30483df00827e99e2745478c6e47283cfa61dc` |
| `final-soundtest/run.wav` | 6528048 | `666436778a6decc9de59e31307e51d27ae8f0bf124c1867ad387093cedd8ccea` |
| `final-soundtest/run.log` | 13686 | `6c4cabd9498f8b83057f0de4b8ae5264f668986bd0bc87fcd1195c534a64e2f7` |
| `final-isolated/run.wav` | 29568048 | `dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59` |
| `final-isolated/run.log` | 13193 | `79fdbe65651bcf631ee7fc89bab12ed82a1b672b7e5ac2ece5144b9c64ee872c` |
