#!/usr/bin/env bash
# CAM-011 Task 4 (EXP-0044): select Cammy on the default image until the
# course puts Dhalsim (0f) 4th or later, so three matches (six rounds, five
# super finishes needed) can be played before his course slot. Each attempt is
# a cold boot through EXP-0025 launch.sh (muted, off-screen) and arcade_run.py
# select cammy, as in EXP-0043.
#
# usage: select_route.sh RUN-PREFIX CART [TRIES]
#   Attempt k runs in RUN-PREFIX-k. Stops at the first good route and prints
#   its directory; exits 1 if none of TRIES (default 8) qualifies.
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
cue="$PWD/build/EXP-0043/image/Street Fighter Collection (USA) (Disc 2).cue"
prefix=$1 cart=$2 tries=${3:-8}
for k in $(seq 1 "$tries"); do
    run="$prefix-$k"
    mkdir -p "$run"
    GOLD_CART="$cart" bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
    sleep 5
    ./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select cammy \
        > "$run/select.log" 2>&1 || true
    kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true
    line=$(grep '^fight1' "$run/select.log" || true)
    echo "attempt $k: $line"
    route=$(sed -nE 's/.*route (.*)$/\1/p' <<< "$line")
    pos=$(tr ' ' '\n' <<< "$route" | grep -n '^0f$' | cut -d: -f1 || true)
    if [[ -n $pos && $pos -ge 4 ]] && grep -q '^selected 1e' "$run/select.log"; then
        echo "good $run (Dhalsim position $pos)"
        exit 0
    fi
done
exit 1
