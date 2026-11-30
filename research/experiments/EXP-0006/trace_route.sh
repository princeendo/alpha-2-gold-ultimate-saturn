#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 2 ]]; then
    printf 'usage: bash %s CUE MATCHUP-CHECKPOINT\n' "$0" >&2
    exit 2
fi
cue=$1
checkpoint=$2
evidence="$PWD/local/evidence/EXP-0006"
mkdir -p "$evidence"
run=$(mktemp -d "$evidence/agent-route.XXXXXX")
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

agent "loadstate $checkpoint" "read workramh 1F8EE 2 $run/original.bin" \
    'bpmode log' 'bp pc 0601F8F2-0601F8F2 0601A79C-0601A79C 060387B4-060387B4' \
    > "$run/agent.log"
if [[ $(xxd -p "$run/original.bin") != 655c ]]; then
    printf 'unexpected instruction at 0x0601F8EE\n' >&2
    exit 1
fi
agent 'write workramh 1F8EE E512' "read workramh 1F8EE 2 $run/replacement.bin" \
    >> "$run/agent.log"
sleep 25
agent "screenshot $run/round-1.png" status >> "$run/agent.log"
sleep 41
agent "screenshot $run/late.png" status >> "$run/agent.log"
sleep 19
agent "screenshot $run/end.png" status >> "$run/agent.log"
kill -INT "$pid"
wait "$pid"
trap - EXIT
