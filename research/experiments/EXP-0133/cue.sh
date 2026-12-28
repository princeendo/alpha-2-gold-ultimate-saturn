#!/usr/bin/env bash
# Record one of the arcade set's tunes in stock MAME: 48 kHz stereo, silent on the Mac.
# usage: cue.sh FOLDER SECONDS CUE   -> FOLDER/run.wav (the set is as for EXP-0127)
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(cd -- "$here/../../.." && pwd)
mkdir -p "$1"
cd "$1"
export SDL_MAC_BACKGROUND_APP=1 SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy CUE=$3
mame avsp -noreadconfig -nowriteconfig -rompath "$root/build/EXP-0127/mame" -video none \
    -videodriver dummy -sound none -keyboardprovider none -mouseprovider none \
    -joystickprovider none -nothrottle -samplerate 48000 -seconds_to_run "$2" \
    -cfg_directory cfg -nvram_directory nvram -snapshot_directory . -autoboot_delay 0 \
    -autoboot_script "$here/cue.lua" -wavwrite run.wav > run.log 2>&1
