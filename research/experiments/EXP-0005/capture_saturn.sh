#!/usr/bin/env bash
set -euo pipefail

experiment=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$experiment/../../.."
root=$PWD
evidence="$root/local/evidence/EXP-0005"
case ${1:-} in
    stock|trace) mode=$1 ;;
    *) printf 'usage: %s stock|trace\n' "$0" >&2; exit 2 ;;
esac
mkdir -p "$evidence"
run=$(mktemp -d "$evidence/saturn-$mode.XXXXXX")
printf '%s\n' "$run"
profile="$run/profile"
mkdir -p "$profile/mcs" "$run/agent"
cp local/mednafen/gold-us/mednafen.cfg "$profile/mednafen.cfg"
ln -s "$root/local/mednafen/gold-us/firmware" "$profile/firmware"
slot='Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8'
cp local/evidence/EXP-0001/match/ryu-select.mc0 "$profile/mcs/$slot.mca"

# pkg-config emits separate compiler and linker flags.
# shellcheck disable=SC2046
clang -Wall -Wextra -Werror -dynamiclib -O2 $(pkg-config --cflags --libs sdl2) \
    -o "$run/sdl_replay.dylib" "$experiment/sdl_replay.c"
interposers="$run/sdl_replay.dylib"
mednafen=mednafen
agent_dir=''
if [[ $mode == trace ]]; then
    clang -Wall -Wextra -Werror -dynamiclib -O2 -o "$run/disc_reads.dylib" \
        research/experiments/EXP-0003/disc_reads.c
    interposers="$interposers:$run/disc_reads.dylib"
    mednafen="$root/../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen"
    agent_dir="$run/agent"
fi

SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 \
    GOLD_SDL_REPLAY="$experiment/gen.keys" DYLD_INSERT_LIBRARIES="$interposers" \
    MEDNAFEN_HOME="$profile" MEDNAFEN_AGENT_DIR="$agent_dir" \
    "$mednafen" -force_module ss -ss.region_autodetect 0 -ss.region_default na \
    -ss.cart none -sound 1 -sound.volume 0 -video.driver softfb \
    -video.blit_timesync 0 -ss.xscale 1 -ss.yscale 1 -autosave 1 \
    -ss.input.port1.gamepad.a 'keyboard 0x0 13' -soundrecord "$run/run.wav" \
    'local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue' \
    > "$run/mednafen.log" 2>&1 &
emulator_pid=$!
trap 'kill -INT "$emulator_pid" 2>/dev/null || true; wait "$emulator_pid" || true' EXIT

if [[ $mode == stock ]]; then
    sleep 44
else
    agent_client="$root/../night_warriors_deluxe/tools/mednafen/agent.py"
    agent() { ./invenv.sh python -B "$agent_client" --dir "$agent_dir" "$@"; }
    pcs=(060193D6 0601A27C 0601A79C 0601A3BE 0601A4A4 0601AB44 0601ABC6
         0603112A 06031136 06031140 0603114C 06031156 06031162 0603116C
         060311B4 060387B4)
    bp='bp pc'
    for pc in "${pcs[@]}"; do bp="$bp $pc-$pc"; done
    agent 'bpmode log' "$bp" > "$run/agent.log"
    sleep 40
    agent "screenshot $run/active.png" "read scspram 78000 32768 $run/scsp-pcm.bin" \
        status >> "$run/agent.log"
    sleep 32
    sleep 30
fi

kill -0 "$emulator_pid"
