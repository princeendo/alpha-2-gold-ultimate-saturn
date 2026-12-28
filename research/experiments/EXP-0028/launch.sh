#!/usr/bin/env bash
# EXP-0025 launch.sh with a second pad: the agent build, muted, off-screen,
# live keys from a FIFO. Port 2 uses the EXP-0008 bindings plus Start (44),
# B (16) and C (17), so Versus can be driven from both pads.
# Opt-in (EXP-0032): GOLD_SOUNDRECORD=PATH adds -soundrecord PATH. Unset, the
# command line is unchanged.
set -euo pipefail

if [[ $# != 2 ]]; then
    printf 'usage: %s RUN-DIR CUE\n' "$0" >&2
    exit 2
fi
run=$1
cue=$2
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
agent_bin="${GOLD_MEDNAFEN:-$repo/../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen}"
mkdir -p "$run/profile/mcs" "$run/agent"
cp "$repo/local/mednafen/gold-us/mednafen.cfg" "$run/profile/mednafen.cfg"
ln -sfn "$repo/local/mednafen/gold-us/firmware" "$run/profile/firmware"
clang -Wall -Wextra -Werror -dynamiclib -O2 $(pkg-config --cflags --libs sdl2) \
    -o "$run/live_keys.dylib" "$repo/research/experiments/EXP-0025/live_keys.c"
rm -f "$run/keys.fifo"
mkfifo "$run/keys.fifo"
sleep 2147483647 > "$run/keys.fifo" &
printf '%s\n' "$!" > "$run/fifo-holder.pid"
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 \
    GOLD_KEY_FIFO="$run/keys.fifo" DYLD_INSERT_LIBRARIES="$run/live_keys.dylib" \
    MEDNAFEN_HOME="$run/profile" MEDNAFEN_AGENT_DIR="$run/agent" "$agent_bin" \
    -force_module ss -ss.region_autodetect 0 -ss.region_default na \
    -ss.cart "${GOLD_CART:-none}" -sound 1 -sound.volume 0 -sound.rate 48000 \
    -video.driver softfb -video.blit_timesync 0 -ss.xscale 1 -ss.yscale 1 \
    -ss.input.port2.gamepad.a 'keyboard 0x0 14' \
    -ss.input.port2.gamepad.b 'keyboard 0x0 16' \
    -ss.input.port2.gamepad.c 'keyboard 0x0 17' \
    -ss.input.port2.gamepad.x 'keyboard 0x0 19' \
    -ss.input.port2.gamepad.y 'keyboard 0x0 12' \
    -ss.input.port2.gamepad.z 'keyboard 0x0 11' \
    -ss.input.port2.gamepad.ls 'keyboard 0x0 15' \
    -ss.input.port2.gamepad.start 'keyboard 0x0 44' \
    -ss.input.port2.gamepad.up 'keyboard 0x0 82' \
    -ss.input.port2.gamepad.down 'keyboard 0x0 81' \
    -ss.input.port2.gamepad.left 'keyboard 0x0 80' \
    -ss.input.port2.gamepad.right 'keyboard 0x0 79' \
    ${GOLD_SOUNDRECORD:+-soundrecord "$GOLD_SOUNDRECORD"} \
    -autosave 0 "$cue" > "$run/mednafen.log" 2>&1 &
printf '%s\n' "$!" > "$run/mednafen.pid"
# Callers open the FIFO for writing, which would block forever without Mednafen.
sleep 2
if ! kill -0 "$(cat "$run/mednafen.pid")" 2>/dev/null; then
    printf 'Mednafen did not start: %s\n' "$run/mednafen.log" >&2
    kill "$(cat "$run/fifo-holder.pid")"
    exit 1
fi
