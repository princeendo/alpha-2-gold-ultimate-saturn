#!/usr/bin/env bash
# One fighter, one cart on a build.sh image, from a cold boot (EXP-0068).
# usage: run.sh RUN BUILD CART (classic|cammy)
# RUN must not exist. BUILD is image or control. Selects the fighter, loses to
# the continue screen (once left alone to GAME OVER, once with Start pressed),
# wins every round to the title, and captures the name entry from the Bison
# fight of that clear. Stops on any failure; always stops its emulator.
set -euo pipefail
[[ $# == 4 && ($2 == image || $2 == control) ]] || { sed -n 3p "$0" >&2; exit 2; }
mkdir "$1"
run=$(cd -- "$1" && pwd)
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=$3 bash research/experiments/EXP-0025/launch.sh "$run" \
    "$PWD/build/EXP-0068/$2/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select "$4" \
    > "$run/select.log" 2>&1
grep -q '^selected 1e' "$run/select.log"
figure() { # LABEL CHECKPOINT (lose|win) [start FRAME]
    ./invenv.sh python -B research/experiments/EXP-0068/figures.py "$run" "$@" \
        > "$run/$1.log" 2>&1
}
figure over fight1-active lose
figure continue fight1-active lose start 400
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 70000 \
    'load fight1-active' win 'until 2.1.0.0' > "$run/observe.log" 2>&1
grep -q "^stop .*'main': (2, 1, 0, 0)" "$run/observe.log"
grep -q "'main': (1, 5," "$run/observe.log" # the ending: a loss also gets to the title
figure entry clear-vs0a win
echo done
