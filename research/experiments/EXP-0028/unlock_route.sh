#!/usr/bin/env bash
# Sheet route H6 on one image and cart: unlock Cammy through the stock
# score entry, then select her in Arcade, with no write to the unlock byte.
# usage: unlock_route.sh CUE EVIDENCE-DIR CART
#
# 1. Cold boot, Arcade, M. Bison from Ryu's cell (EXP-0025 arcade_run.py).
# 2. Clear Arcade without a continue. The EXP-0024 life and timer writes
#    stand in for a human's round wins (observe.py ``win``); they touch no
#    score, ranking or unlock byte. Stop at the first-place prompt (1,4,5,0).
# 3. Enter C, A, M, End with the pad (EXP-0024 inputs) and read 0x0600CC3A.
# 4. Return to the title, choose Arcade, move to the Bison cell, press Start
#    twice and read the selected fighter byte 0x0604F626 (1E is Cammy).
#    Confirm with X (fighter, Manual, Normal) and read it again in round one.
# With CHECKPOINT as a fourth argument, run step 4 only, from that title
# checkpoint of an earlier run (same directory).
set -euo pipefail
if [[ $# != 3 && $# != 4 ]]; then
    printf 'usage: %s CUE EVIDENCE-DIR CART [CHECKPOINT]\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
here=research/experiments/EXP-0028
run="$evidence/unlock-$cart"
GOLD_CART="$cart" bash "$here/launch.sh" "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
py() { ./invenv.sh python -B "$@"; }
pads() { py "$here/pads.py" "$run" "$@"; }
start=()
if [[ $# == 4 ]]; then
    start=("load $4" 'idle 1')
else
py research/experiments/EXP-0025/arcade_run.py "$run" select bison
py research/experiments/EXP-0026/observe.py "$run" clear 60000 'load fight1-active' win \
    'until 1.4.5.0'
pads initials 'read 0600CC3A 1' snap \
    'hold right 6' 'idle 12' 'hold right 6' 'idle 12' snap 'hold a 6' 'idle 20' \
    'hold a 6' 'idle 20' \
    'hold right 6' 'idle 12' 'hold right 6' 'idle 12' 'hold right 6' 'idle 12' \
    'hold right 6' 'idle 12' 'hold right 6' 'idle 12' 'hold right 6' 'idle 12' \
    'hold right 6' 'idle 12' 'hold right 6' 'idle 12' 'hold right 6' 'idle 12' \
    'hold right 6' 'idle 12' 'hold right 6' 'idle 12' 'hold right 6' 'idle 12' \
    snap 'hold a 6' 'idle 20' snap 'hold a 6' 'idle 60' snap 'read 0600CC3A 1' \
    'read 06046314 12'
py research/experiments/EXP-0026/observe.py "$run" totitle 20000 'until 2.1.0.0'
fi
pads cammy ${start[@]+"${start[@]}"} 'read 0600CC3A 1' 'roster 3000' 'idle 360' snap \
    'read 0604F626 1' 'cell 0A' 'idle 20' snap 'read 0604F626 1' \
    'hold start 6' 'idle 40' 'hold start 6' 'idle 60' snap 'read 0604F626 1' \
    'read 0600CC3A 1' 'hold x 6' 'idle 70' 'hold x 6' 'idle 70' 'hold x 6' \
    'until 1.2.2.1 3000' snap 'read 0604F626 1'
