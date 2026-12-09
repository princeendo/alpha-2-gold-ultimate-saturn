#!/usr/bin/env bash
# CAM-013 Task 4 (EXP-0045): select Cammy on the EXP-0045 default image until
# the course is row 00 or 38, where Rose (09) now takes Dhalsim's old place
# at fight 2. Copied from EXP-0044 select_route.sh (left unchanged there);
# only the image and the route test differ. Each attempt is a cold boot
# through EXP-0025 launch.sh (muted, off-screen) and arcade_run.py select
# cammy, as in EXP-0043.
#
# usage: select_route.sh RUN-PREFIX CART [TRIES]
#   Attempt k runs in RUN-PREFIX-k. Stops at the first good route and prints
#   its directory; exits 1 if none of TRIES (default 8) qualifies.
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
cue="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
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
    if [[ $route == "01 09 08 0e 04 0b 03 0a" || $route == "0b 09 05 0c 11 10 03 0a" ]] \
        && grep -q '^selected 1e' "$run/select.log"; then
        echo "good $run"
        exit 0
    fi
done
exit 1
