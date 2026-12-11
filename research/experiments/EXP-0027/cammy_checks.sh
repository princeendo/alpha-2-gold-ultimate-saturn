#!/usr/bin/env bash
# Repeat the EXP-0026 Arcade acceptance runs on one image.
# usage: cammy_checks.sh CUE EVIDENCE-DIR CART (cammy|classic|bison|bison18) [continue]
#
# Cold boot, select the fighter (Cammy with the stock unlock value), win
# every round from fight1-active to the title, then 6,000 attract frames.
# With "continue", first lose from fight1-active to game over, then lose
# again, continue at (1,3,1,6), reselect, and clear (EXP-0026 reproduction).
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
GOLD_CART="$cart" bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
unlock=()
[[ "$fighter" == cammy || "$fighter" == classic ]] && unlock=(--unlock)
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select "$fighter" ${unlock[@]+"${unlock[@]}"}
if [[ "$mode" == continue ]]; then
    ./invenv.sh python -B "$exp/observe.py" "$run" over 6000 'load fight1-active' lose 'until 2.1.0.0'
    ./invenv.sh python -B "$exp/observe.py" "$run" cont 3000 'load fight1-active' lose \
        'at 1.3.1.6=start' 'until 1.1.2.0'
    ./invenv.sh python -B research/experiments/EXP-0025/fight.py "$run" roster 'idle 30' snap \
        'hold start 6' 'idle 36' 'hold start 6' 'idle 40' snap 'hold x 6' 'idle 70' snap \
        'hold x 6' 'idle 70' snap 'hold x 6' 'idle 40' snap
    ./invenv.sh python -B "$exp/observe.py" "$run" clear 45000 win 'until 2.1.0.0'
else
    ./invenv.sh python -B "$exp/observe.py" "$run" clear 45000 'load fight1-active' win \
        'until 2.1.0.0'
    ./invenv.sh python -B "$exp/observe.py" "$run" attract 6000
fi
