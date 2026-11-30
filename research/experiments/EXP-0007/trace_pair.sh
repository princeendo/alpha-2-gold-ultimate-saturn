#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 3 || ( $1 != saturn && $1 != arcade ) ]]; then
    printf 'usage: bash %s saturn|arcade CUE MATCHUP-CHECKPOINT\n' "$0" >&2
    exit 2
fi
mode=$1
cue=$2
checkpoint=$3
evidence="$PWD/local/evidence/EXP-0007"
mkdir -p "$evidence"
run=$(mktemp -d "$evidence/$mode.XXXXXX")
printf '%s\n' "$run"
mkdir -p "$run/profile" "$run/agent"
cp local/mednafen/gold-us/mednafen.cfg "$run/profile/mednafen.cfg"
ln -s "$PWD/local/mednafen/gold-us/firmware" "$run/profile/firmware"
agent_client="$PWD/../night_warriors_deluxe/tools/mednafen/agent.py"
agent_bin="$PWD/../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen"

SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 \
    MEDNAFEN_HOME="$run/profile" MEDNAFEN_AGENT_DIR="$run/agent" \
    "$agent_bin" -force_module ss -ss.region_autodetect 0 -ss.region_default na \
    -ss.cart none -sound 1 -sound.volume 0 -sound.rate 48000 -video.driver softfb \
    -video.blit_timesync 0 -ss.xscale 1 -ss.yscale 1 -autosave 0 \
    -soundrecord "$run/run.wav" "$cue" > "$run/mednafen.log" 2>&1 &
pid=$!
trap 'kill -INT "$pid" 2>/dev/null || true; wait "$pid" || true' EXIT
agent() { ./invenv.sh python -B "$agent_client" --dir "$run/agent" "$@"; }

agent "loadstate $checkpoint" 'bpmode log' \
    'bp pc 0601F8F2-0601F8F2 0601A3E2-0601A3E2 0601A400-0601A400 060387B4-060387B4' \
    > "$run/agent.log"
if [[ $mode == arcade ]]; then
    # Use the same cue metadata and substitute the two names before disc lookup.
    agent 'onhit 0601A3E2 write workramh 62AD9 3344' \
        'onhit 0601A3E2 write workramh 62AED 3344' >> "$run/agent.log"
fi
sleep 33
agent "screenshot $run/match.png" "read workramh 62AD8 29 $run/filenames.bin" \
    status >> "$run/agent.log"
kill -INT "$pid"
wait "$pid"
trap - EXIT
