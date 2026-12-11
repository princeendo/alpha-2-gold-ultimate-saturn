#!/usr/bin/env bash
# Record X-Men vs. Street Fighter QSound cues in stock MAME (CAM-022, EXP-0057).
# usage: sweep.sh EVIDENCE-DIR SECONDS CUE... (hex, e.g. 01 3C)
# Each cue gets EVIDENCE-DIR/CUE/{run.wav,run.log}: 48 kHz stereo, the cue
# written once at frame 900 (15.09 s) in Service Mode by play_cue.lua.
set -euo pipefail
evidence=$1
seconds=$2
shift 2
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
roms=$(cd -- "$here/../../.." && pwd)/local/references/arcade
for cue in "$@"; do
    run="$evidence/$cue"
    rm -rf "$run"
    mkdir -p "$run"
    (
        cd "$run"
        SDL_VIDEO_DRIVER=dummy SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
            SDL_MAC_BACKGROUND_APP=1 GOLD_XVS_CUE="$cue" \
            /opt/homebrew/bin/mame xmvsfu -noreadconfig -nowriteconfig \
            -rompath "$roms" -video none -videodriver dummy -window -nomaximize \
            -sound none -keyboardprovider none -mouseprovider none \
            -joystickprovider none -nothrottle -samplerate 48000 \
            -seconds_to_run "$seconds" -cfg_directory cfg -nvram_directory nvram \
            -snapshot_directory . -autoboot_delay 0 \
            -autoboot_script "$here/play_cue.lua" -wavwrite run.wav > run.log 2>&1
    )
done
