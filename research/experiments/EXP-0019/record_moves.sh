#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 ]]; then
    printf 'usage: %s OUTPUT-ROOT LABEL CUE CHECKPOINT KEYS\n' "$0" >&2
    exit 2
fi
root=$1
run=$(mktemp -d "$root/$2.XXXXXX")
cue=$3
checkpoint=$4
keys=$5
printf '%s\n' "$run"
profile="$run/profile"
mkdir -p "$profile/mcs"
cp local/mednafen/gold-us/mednafen.cfg "$profile/mednafen.cfg"
cp "$checkpoint" "$profile/mcs/"
ln -s "$PWD/local/mednafen/gold-us/firmware" "$profile/firmware"
clang -Wall -Wextra -Werror -dynamiclib -O2 $(pkg-config --cflags --libs sdl2) \
    -o "$run/sdl_replay.dylib" research/experiments/EXP-0005/sdl_replay.c

SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 \
    GOLD_SDL_REPLAY="$keys" DYLD_INSERT_LIBRARIES="$run/sdl_replay.dylib" \
    MEDNAFEN_HOME="$profile" "${GOLD_MEDNAFEN:-mednafen}" -force_module ss \
    -ss.region_autodetect 0 -ss.region_default na -ss.cart "${GOLD_CAPTURE_CART:-extram4}" \
    -sound 1 -sound.volume 0 -sound.rate 48000 -video.driver softfb \
    -video.blit_timesync 0 -ss.xscale 1 -ss.yscale 1 -autosave 0 \
    -ss.input.port2.gamepad.right 'keyboard 0x0 79' \
    -qtrecord.h_double_threshold 0 -qtrecord "$run/run.mov" "$cue" > "$run/mednafen.log" 2>&1 &
pid=$!
trap 'kill -INT "$pid" 2>/dev/null || true; wait "$pid" || true' EXIT
sleep "$(awk 'END { print ($1 / 1000) + 2.5 }' "$keys")"
kill -INT "$pid"
wait "$pid"
trap - EXIT
