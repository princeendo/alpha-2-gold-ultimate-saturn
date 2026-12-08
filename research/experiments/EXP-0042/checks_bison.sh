#!/usr/bin/env bash
# cammy_checks.sh CUE local/evidence/EXP-0042 none bison, step by step: on
# /bin/bash 3.2 its empty "${unlock[@]}" aborts under set -u, so the same
# commands are run here without that argument.
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
cue="build/EXP-0042/image/Street Fighter Collection (USA) (Disc 2).cue"
exp=research/experiments/EXP-0026
run=local/evidence/EXP-0042/bison-none-clear
GOLD_CART=none bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select bison
./invenv.sh python -B "$exp/observe.py" "$run" clear 45000 'load fight1-active' win 'until 2.1.0.0'
./invenv.sh python -B "$exp/observe.py" "$run" attract 6000
