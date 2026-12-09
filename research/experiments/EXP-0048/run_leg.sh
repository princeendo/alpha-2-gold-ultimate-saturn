#!/usr/bin/env bash
# One EXP-0048 leg: run_leg.sh IMAGE(image|no-classic) CART(none|extram4) DIR LABEL CHAIN [ARGS]
# Launches the EXP-0028 agent build (muted, -sound.volume 0), runs built_legs.py, stops it.
# LEG_EXP (default EXP-0048) names the experiment whose build/ images and evidence dir are used.
set -uo pipefail
image=$1 cart=$2 dir=$3 label=$4; shift 4
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
exp=${LEG_EXP:-EXP-0048}
run=$repo/local/evidence/$exp/$dir
cue="$repo/build/$exp/$image/Street Fighter Collection (USA) (Disc 2).cue"
mkdir -p "$run"
cd "$repo"
GOLD_CART=$cart bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
sleep 2
./invenv.sh python -B research/experiments/EXP-0048/built_legs.py "$run" "$label" "$@" > "$run/$label.log" 2>&1
status=$?
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null
grep -m1 '^Cart\|Cart:' "$run/mednafen.log" > "$run/cart.txt" || true
exit $status
