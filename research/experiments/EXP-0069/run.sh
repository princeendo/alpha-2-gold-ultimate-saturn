#!/usr/bin/env bash
# One run on a build.sh image, from a cold boot (EXP-0069).
# usage: run.sh RUN BUILD CART thrown FIGHTER [alpha]
#        run.sh RUN BUILD CART over (classic|cammy)
# RUN must not exist. BUILD is image or control. thrown: Versus, FIGHTER (hex ID)
# throws P2 Cammy (thrown.py). over: loses an Arcade fight to GAME OVER, then
# wins every round to the title. Stops on any failure; always stops its emulator.
set -euo pipefail
[[ $# -ge 5 && ($2 == image || $2 == control) && ($4 == thrown || $4 == over) ]] ||
    { sed -n 3,4p "$0" >&2; exit 2; }
mkdir "$1"
run=$(cd -- "$1" && pwd)
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
cue="$PWD/build/EXP-0069/$2/Street Fighter Collection (USA) (Disc 2).cue"
if [[ $4 == thrown ]]; then
    GOLD_CART=$3 bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
    sleep 5
    ./invenv.sh python -B research/experiments/EXP-0069/thrown.py "$run" t "${@:5}" \
        > "$run/thrown.log" 2>&1
else
    GOLD_CART=$3 bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
    ./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select "$5" \
        > "$run/select.log" 2>&1
    grep -q '^selected 1e' "$run/select.log"
    ./invenv.sh python -B research/experiments/EXP-0068/figures.py "$run" over \
        fight1-active lose > "$run/over.log" 2>&1
    test -s "$run/over-1480.png" # the "lost" pose; bash 3.2 ignores a failed [[ ]]
    ./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 70000 \
        'load fight1-active' win 'until 2.1.0.0' > "$run/observe.log" 2>&1
    grep -q "^stop .*'main': (2, 1, 0, 0)" "$run/observe.log"
    grep -q "'main': (1, 5," "$run/observe.log" # the ending: a loss also gets to the title
fi
echo done
