#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 ]]; then
    printf 'usage: %s CART MODE CUE TITLE-CHECKPOINT KEYS\n' "$0" >&2
    exit 2
fi
cart=$1
mode=$2
cue=$3
state=$4
keys=$5
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
evidence="$repo/local/evidence/EXP-0021"
driver=$(mktemp -d "$evidence/$cart-$mode-driver.XXXXXX")
printf '%s\n' "$driver"
mkdir "$driver/agent"
client="$repo/../night_warriors_deluxe/tools/mednafen/agent.py"
agent="$repo/local/mednafen-build/aud-002-build/src/mednafen"
GOLD_CAPTURE_EVIDENCE="$evidence" GOLD_CAPTURE_CART="$cart" GOLD_CAPTURE_CUE="$cue" \
    GOLD_CAPTURE_SLOT="${state##*/}" GOLD_SCSP_KEYON=1 GOLD_MEDNAFEN="$agent" \
    MEDNAFEN_AGENT_DIR="$driver/agent" \
    bash research/experiments/EXP-0008/capture.sh "$cart-$mode" "$state" "$keys" > "$driver/capture.path" &
pid=$!
trap 'kill -TERM "$pid" 2>/dev/null || true; wait "$pid" || true' EXIT
./invenv.sh python -B "$client" --dir "$driver/agent" 'bpmode log' \
    'bp pc 0601EA3C-0601EA3C 0601A27C-0601A27C 0601F8F2-0601F8F2 0600BD00-0600BD00 060387B4-060387B4 060193D6-060193D6' \
    'onhit 0601EA3C write workramh 4F3C4 0011' > "$driver/agent.log"
wait "$pid"
trap - EXIT
