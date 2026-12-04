#!/usr/bin/env bash
# EXP-0021 replay_match.sh with the paced key clock (wav_replay.c).
# Changes: evidence directory argument, GOLD_MEDNAFEN=mednafen_paced.sh with
# the same aud-002 binary, GOLD_REPLAY_PACE from the caller, and a no-op F13
# key appended so capture.sh keeps recording until the last paced key fires.
# usage: paced_match.sh EVIDENCE CART MODE CUE TITLE-CHECKPOINT KEYS
set -euo pipefail
if [[ $# != 6 ]]; then
    printf 'usage: %s EVIDENCE CART MODE CUE TITLE-CHECKPOINT KEYS\n' "$0" >&2
    exit 2
fi
evidence=$1
cart=$2
mode=$3
cue=$4
state=$5
keys=$6
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
driver=$(mktemp -d "$evidence/$cart-$mode-driver.XXXXXX")
printf '%s\n' "$driver"
mkdir "$driver/agent"
padded="$driver/keys"
cp "$keys" "$padded"
last=$(awk 'END { print $1 }' "$keys")
end=$(( last * 150 / 100 + 5000 ))
printf '%s 104 1\n%s 104 0\n' "$end" "$((end + 100))" >> "$padded"
client="$repo/../night_warriors_deluxe/tools/mednafen/agent.py"
GOLD_CAPTURE_EVIDENCE="$evidence" GOLD_CAPTURE_CART="$cart" GOLD_CAPTURE_CUE="$cue" \
    GOLD_CAPTURE_SLOT="${state##*/}" GOLD_SCSP_KEYON=1 \
    GOLD_MEDNAFEN="$repo/research/experiments/EXP-0027/mednafen_paced.sh" \
    GOLD_PACED_MEDNAFEN="$repo/local/mednafen-build/aud-002-build/src/mednafen" \
    MEDNAFEN_AGENT_DIR="$driver/agent" \
    bash research/experiments/EXP-0008/capture.sh "$cart-$mode" "$state" "$padded" > "$driver/capture.path" &
pid=$!
trap 'kill -TERM "$pid" 2>/dev/null || true; wait "$pid" || true' EXIT
./invenv.sh python -B "$client" --dir "$driver/agent" 'bpmode log' \
    'bp pc 0601EA3C-0601EA3C 0601A27C-0601A27C 0601F8F2-0601F8F2 0600BD00-0600BD00 060387B4-060387B4 060193D6-060193D6' \
    'onhit 0601EA3C write workramh 4F3C4 0011' > "$driver/agent.log"
wait "$pid"
trap - EXIT
run=$(cat "$driver/capture.path")
fired=$(grep -c '^REPLAY_KEY' "$run/mednafen.log" || true)
wanted=$(wc -l < "$keys" | tr -d ' ')
if (( fired < wanted )); then
    printf 'paced_match: %s of %s keys fired in %s\n' "$fired" "$wanted" "$run" >&2
    exit 1
fi
