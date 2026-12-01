#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 3 ]]; then
    printf 'usage: %s LABEL CHECKPOINT KEY-SCHEDULE\n' "$0" >&2
    exit 2
fi
label=$1
checkpoint=$2
keys=$3
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$root"
evidence="${GOLD_CAPTURE_EVIDENCE:-$root/local/evidence/EXP-0008}"
mkdir -p "$evidence"
run=$(mktemp -d "$evidence/$label.XXXXXX")
printf '%s\n' "$run"
profile="$run/profile"
stem='Street Fighter Collection (USA) (Disc 2)'
slot="${GOLD_CAPTURE_SLOT:-$stem.18cdb5effbcf57b5bd4cb162ac0403f8.mc0}"
mkdir -p "$profile/mcs"
if [[ "$checkpoint" != - ]]; then
    cp "$checkpoint" "$profile/mcs/$slot"
fi
if [[ -n ${GOLD_CAPTURE_BACKUP:-} ]]; then
    mkdir -p "$profile/sav"
    cp "$GOLD_CAPTURE_BACKUP" "$profile/sav/${slot%.mc0}.bkr"
fi
cp local/mednafen/gold-us/mednafen.cfg "$profile/mednafen.cfg"
ln -s "$root/local/mednafen/gold-us/firmware" "$profile/firmware"
cue="${GOLD_CAPTURE_CUE:-$root/local/disc_images/saturn_gold_us/$stem.cue}"

# pkg-config emits separate compiler and linker flags.
# shellcheck disable=SC2046
clang -Wall -Wextra -Werror -dynamiclib -O2 $(pkg-config --cflags --libs sdl2) \
    -o "$run/sdl_replay.dylib" research/experiments/EXP-0005/sdl_replay.c

SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 \
    GOLD_SDL_REPLAY="$keys" DYLD_INSERT_LIBRARIES="$run/sdl_replay.dylib" \
    MEDNAFEN_HOME="$profile" "${GOLD_MEDNAFEN:-mednafen}" -force_module ss \
    -ss.region_autodetect 0 -ss.region_default na -ss.cart "${GOLD_CAPTURE_CART:-none}" \
    -sound 1 -sound.volume 0 -sound.rate 48000 -video.driver softfb \
    -video.blit_timesync 0 -ss.xscale 1 -ss.yscale 1 -autosave 0 \
    -ffspeed 6 -fftoggle 1 -command.fast_forward 'keyboard 0x0 43' \
    -ss.input.port1.gamepad.x 'keyboard 0x0 24' \
    -ss.input.port2.gamepad.a 'keyboard 0x0 14' \
    -ss.input.port2.gamepad.x 'keyboard 0x0 19' \
    -ss.input.port2.gamepad.ls 'keyboard 0x0 15' \
    -ss.input.port2.gamepad.up 'keyboard 0x0 82' \
    -ss.input.port2.gamepad.down 'keyboard 0x0 81' \
    -ss.input.port2.gamepad.left 'keyboard 0x0 80' \
    -ss.input.port2.gamepad.right 'keyboard 0x0 79' \
    -soundrecord "$run/run.wav" "$cue" > "$run/mednafen.log" 2>&1 &
pid=$!
trap 'kill -INT "$pid" 2>/dev/null || true; wait "$pid" || true' EXIT
sleep "$(awk 'END { print ($1 / 1000) + 1.5 }' "$keys")"
kill -INT "$pid"
wait "$pid"
trap - EXIT
