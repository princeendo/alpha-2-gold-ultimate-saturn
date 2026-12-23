#!/usr/bin/env bash
# Halted cold boot, then EXP-0028 pads.py steps. usage: pads_run.sh BUILD NAME CART STEP...
# BUILD is an image folder under build/; the run goes to
# local/evidence/EXP-0086/NAME, which must not exist.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
image=$PWD/build/$1 run=$PWD/local/evidence/EXP-0086/$2 cart=$3
shift 3
mkdir "$run" "$run/agent"
printf 'pause\n' > "$run/agent/cmd" # halt at the first agent poll (EXP-0032)
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=$cart bash research/experiments/EXP-0028/launch.sh "$run" \
    "$image/Street Fighter Collection (USA) (Disc 2).cue"
sleep 2
./invenv.sh python -B research/experiments/EXP-0028/pads.py "$run" shot "$@" | tee "$run/run.log"
