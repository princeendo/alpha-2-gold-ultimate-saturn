#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 4 ]]; then
    printf 'usage: bash %s CUE KEY-SCHEDULE SECONDS LABEL\n' "$0" >&2
    exit 2
fi
cue=$1
keys=$2
seconds=$3
label=$4
experiment=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
evidence="$PWD/local/evidence/EXP-0006"
mkdir -p "$evidence"
run=$(mktemp -d "$evidence/$label.XXXXXX")
printf '%s\n' "$run"
profile="$run/profile"
mkdir "$profile"
cp local/mednafen/gold-us/mednafen.cfg "$profile/mednafen.cfg"
ln -s "$PWD/local/mednafen/gold-us/firmware" "$profile/firmware"

# pkg-config emits separate compiler and linker flags.
# shellcheck disable=SC2046
clang -Wall -Wextra -Werror -dynamiclib -O2 $(pkg-config --cflags --libs sdl2) \
    -o "$run/sdl_replay.dylib" "$experiment/../EXP-0005/sdl_replay.c"

SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 \
    GOLD_SDL_REPLAY="$keys" DYLD_INSERT_LIBRARIES="$run/sdl_replay.dylib" \
    MEDNAFEN_HOME="$profile" mednafen -force_module ss \
    -ss.region_autodetect 0 -ss.region_default na -ss.cart none \
    -sound 1 -sound.volume 0 -sound.rate 48000 -video.driver softfb \
    -video.blit_timesync 0 -ss.xscale 1 -ss.yscale 1 -autosave 0 \
    -ffspeed 6 -fftoggle 1 -command.fast_forward 'keyboard 0x0 43' \
    -ss.input.port1.gamepad.start 'keyboard 0x0 40' \
    -ss.input.port1.gamepad.a 'keyboard 0x0 13' \
    -ss.input.port1.gamepad.up 'keyboard 0x0 26' \
    -ss.input.port1.gamepad.down 'keyboard 0x0 22' \
    -ss.input.port2.gamepad.a 'keyboard 0x0 14' \
    -ss.input.port2.gamepad.up 'keyboard 0x0 82' \
    -soundrecord "$run/run.wav" "$cue" > "$run/mednafen.log" 2>&1 &
pid=$!
trap 'kill -INT "$pid" 2>/dev/null || true; wait "$pid" || true' EXIT
sleep "$seconds"
kill -INT "$pid"
wait "$pid"
trap - EXIT
