#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 2 ]]; then
    printf 'usage: %s LABEL CHECKPOINT\n' "$0" >&2
    exit 2
fi
label=$1
checkpoint=$2
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$root"
evidence="$root/local/evidence/EXP-0009"
mkdir -p "$evidence"
run=$(mktemp -d "$evidence/$label.XXXXXX")
printf '%s\n' "$run"
mkdir -p "$run/profile" "$run/agent"
cp local/mednafen/gold-us/mednafen.cfg "$run/profile/mednafen.cfg"
ln -s "$root/local/mednafen/gold-us/firmware" "$run/profile/firmware"
agent_bin="$root/../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen"
agent_client="$root/../night_warriors_deluxe/tools/mednafen/agent.py"
cue="$root/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"

SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 \
    MEDNAFEN_HOME="$run/profile" MEDNAFEN_AGENT_DIR="$run/agent" \
    "$agent_bin" -force_module ss -ss.region_autodetect 0 -ss.region_default na \
    -ss.cart none -sound 1 -sound.volume 0 -video.driver softfb -video.blit_timesync 0 \
    -autosave 0 "$cue" > "$run/mednafen.log" 2>&1 &
pid=$!
trap 'kill -INT "$pid" 2>/dev/null || true; wait "$pid" || true' EXIT
./invenv.sh python -B "$agent_client" --dir "$run/agent" \
    "loadstate $checkpoint" pause "read scspram 0 524288 $run/sound.bin" \
    "read workramh 489C4 96 $run/map.bin" status > "$run/agent.log"
