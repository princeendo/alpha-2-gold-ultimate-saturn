#!/usr/bin/env bash
# Cold-boot one image with one cart and run select_gate.py on it.
# usage: select_gate.sh CUE EVIDENCE-DIR CART LABEL [--poke]
set -euo pipefail
if [[ $# != 4 && $# != 5 ]]; then
    printf 'usage: %s CUE EVIDENCE-DIR CART LABEL [--poke]\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
label=$4
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
run="$evidence/select-$label-$cart"
GOLD_CART="$cart" bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
./invenv.sh python -B research/experiments/EXP-0029/select_gate.py "$run" ${5:+"$5"}
grep -i 'cart' "$run/mednafen.log" | head -3
