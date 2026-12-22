#!/usr/bin/env bash
# One Arcade clear on a build.sh image, from a cold boot to the title (EXP-0070).
# usage: run.sh RUN CART classic|cammy|bison|bison18 [BUILD]
# RUN must not exist. BUILD is a folder in build/ (EXP-0070/image). Wins every round, plays the ending, credits and ranking.
# Stops on any failure; always stops its emulator.
set -euo pipefail
[[ $# -eq 3 || $# -eq 4 ]] || { sed -n 3,4p "$0" >&2; exit 2; }
case $3 in classic | cammy) id=1e ;; bison) id=0a ;; bison18) id=18 ;; *) exit 2 ;; esac
mkdir "$1"
run=$(cd -- "$1" && pwd)
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
cue="$PWD/build/${4:-EXP-0070/image}/Street Fighter Collection (USA) (Disc 2).cue"
GOLD_CART=$2 bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select "$3" \
    > "$run/select.log" 2>&1
grep -q "^selected $id" "$run/select.log"
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 70000 \
    'load fight1-active' win 'until 2.1.0.0' > "$run/observe.log" 2>&1
grep -q "^stop .*'main': (2, 1, 0, 0)" "$run/observe.log"
grep -q "'main': (1, 5," "$run/observe.log" # the ending: a loss also gets to the title
echo done
