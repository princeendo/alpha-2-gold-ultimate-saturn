#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 4 && $# != 5 ]]; then
    printf 'usage: %s LABEL ROSE-SIDE CHECKPOINT KEYS [--wait-music]\n' "$0" >&2
    exit 2
fi
label=$1
side=$2
checkpoint=$3
keys=$4
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$root"
evidence="$root/local/evidence/EXP-0011"
exp=research/experiments/EXP-0008
mkdir -p "$evidence"
driver=$(mktemp -d "$evidence/$label-driver.XXXXXX")
mkdir "$driver/agent"
catalog=local/evidence/EXP-0003/track1-files.json
trace="${GOLD_MEDNAFEN:-$root/local/mednafen-build/aud-002-build/src/mednafen}"

GOLD_CAPTURE_EVIDENCE="$evidence" GOLD_SCSP_KEYON=1 GOLD_MEDNAFEN="$trace" \
MEDNAFEN_AGENT_DIR="$driver/agent" \
    bash "$exp/capture.sh" "$label" "$checkpoint" "$keys" > "$driver/capture.path" &
pid=$!
trap 'wait "$pid" || true' EXIT
for ((attempt = 0; attempt < 100; attempt++)); do
    if [[ -s "$driver/capture.path" ]]; then
        run=$(cat "$driver/capture.path")
        if [[ -e "$run/mednafen.log" ]]; then break; fi
    fi
    sleep 0.04
done
printf '%s\n%s\n' "$driver" "$run"
overlay=(./invenv.sh python -B -m research.experiments.EXP-0011.overlay
    "$side" "$catalog" "$driver/agent")
if [[ ${5:-} == --wait-music ]]; then
    overlay+=(--wait-music "$run/mednafen.log")
fi
"${overlay[@]}" > "$driver/overlay.log"
wait "$pid"
trap - EXIT
