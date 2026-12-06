#!/usr/bin/env bash
# Cold-boot one image with one cart and run mode_music.py on it.
# usage: mode_music.sh CUE EVIDENCE-DIR CART LABEL --expect stage|theme
set -euo pipefail
if (( $# != 6 )); then
    printf 'usage: %s CUE EVIDENCE-DIR CART LABEL --expect stage|theme\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
label=$4
shift 4
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
run="$evidence/modes-$label-$cart"
GOLD_CART="$cart" bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
./invenv.sh python -B research/experiments/EXP-0030/mode_music.py "$run" "$@"
grep -i 'cart' "$run/mednafen.log" | head -3
