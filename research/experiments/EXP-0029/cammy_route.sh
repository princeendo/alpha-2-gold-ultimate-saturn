#!/usr/bin/env bash
# The EXP-0026 Arcade acceptance runs (EXP-0027 cammy_checks.sh) from a cold
# boot with no write to the unlock byte 0x0600CC3A. Every read and write of
# that byte is logged ("data" lines).
# usage: cammy_route.sh CUE EVIDENCE-DIR CART (cammy|bison) [continue]
#
# Cold boot, select the fighter (two Start presses on the M. Bison cell for
# Cammy), win every round from fight1-active to the title, then 6,000
# attract frames. With "continue", first lose from fight1-active to game
# over, then lose again, continue at (1,3,1,6), reselect, and clear.
set -euo pipefail
if [[ $# -lt 4 ]]; then
    printf 'usage: %s CUE EVIDENCE-DIR CART FIGHTER [continue]\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
fighter=$4
mode=${5:-clear}
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
exp=research/experiments/EXP-0026
run="$evidence/$fighter-$cart-$mode"
flag=('read 0600CC3A' 'watch 0600CC3A')
GOLD_CART="$cart" bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
py() { ./invenv.sh python -B "$@"; }
py research/experiments/EXP-0025/arcade_run.py "$run" select "$fighter"
py research/experiments/EXP-0028/pads.py "$run" selected 'read 0600CC3A 1' 'read 0604F626 1'
if [[ "$mode" == continue ]]; then
    py "$exp/observe.py" "$run" over 6000 'load fight1-active' lose 'until 2.1.0.0' "${flag[@]}"
    py "$exp/observe.py" "$run" cont 3000 'load fight1-active' lose \
        'at 1.3.1.6=start' 'until 1.1.2.0' "${flag[@]}"
    py research/experiments/EXP-0025/fight.py "$run" roster 'idle 30' snap \
        'hold start 6' 'idle 36' 'hold start 6' 'idle 40' snap 'hold x 6' 'idle 70' snap \
        'hold x 6' 'idle 70' snap 'hold x 6' 'idle 40' snap
    py "$exp/observe.py" "$run" clear 45000 win 'until 2.1.0.0' "${flag[@]}"
else
    py "$exp/observe.py" "$run" clear 45000 'load fight1-active' win \
        'until 2.1.0.0' "${flag[@]}"
    py "$exp/observe.py" "$run" attract 6000 "${flag[@]}"
fi
py research/experiments/EXP-0028/pads.py "$run" end 'read 0600CC3A 1'
grep -i 'cart' "$run/mednafen.log" | head -3
