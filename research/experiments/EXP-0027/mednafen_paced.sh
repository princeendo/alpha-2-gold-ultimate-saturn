#!/usr/bin/env bash
# Start Mednafen with wav_replay.dylib in place of the EXP-0005 host-clock
# replay library. Use as GOLD_MEDNAFEN for EXP-0008 capture.sh and its callers.
# macOS drops DYLD_INSERT_LIBRARIES when it starts this script, so the
# library list is rebuilt here. Without -soundrecord (QuickTime runs), the
# clock WAV goes to RUN/clock.wav. Frame skipping is turned off, which changes
# rendering only: below full speed, Mednafen otherwise skips frames and a
# screenshot can show an old frame.
# Environment: GOLD_PACED_MEDNAFEN (binary, default mednafen),
# GOLD_REPLAY_PACE, GOLD_REPLAY_FF_PACE, GOLD_REPLAY_OFFSET_MS, plus
# capture.sh's own variables.
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
lib="$repo/build/EXP-0027/wav_replay.dylib"
test -f "$lib"
run=$(dirname "$MEDNAFEN_HOME")
cue=${*: -1}
options=("${@:1:$#-1}")
options+=(-video.frameskip 0)
case " ${options[*]} " in
    *" -soundrecord "*) ;;
    *) options+=(-soundrecord "$run/clock.wav") ;;
esac
DYLD_INSERT_LIBRARIES="$lib" exec "${GOLD_PACED_MEDNAFEN:-mednafen}" "${options[@]}" "$cue"
