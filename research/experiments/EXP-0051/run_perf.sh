#!/usr/bin/env bash
# One perf_leg.py run: run_perf.sh BUILD-DIR CART(none|extram4) DIR LABEL PAIR [FRAMES]
# BUILD-DIR is relative to the repo (build/EXP-0051/image, build/EXP-0048/image, ...).
# Evidence goes to local/evidence/EXP-0051/DIR. Launches the EXP-0028 agent build
# (muted, -sound.volume 0) and stops it afterwards.
set -uo pipefail
build=$1 cart=$2 dir=$3 label=$4; shift 4
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
run=$repo/local/evidence/EXP-0051/$dir
cue="$repo/$build/Street Fighter Collection (USA) (Disc 2).cue"
mkdir -p "$run"
cd "$repo"
shasum -a 256 "$repo/$build/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" > "$run/track1.sha256"
GOLD_CART=$cart bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
sleep 2
./invenv.sh python -B research/experiments/EXP-0051/perf_leg.py "$run" "$label" "$@" > "$run/$label.log" 2>&1
status=$?
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null
grep -m1 '^Cart\|Cart:' "$run/mednafen.log" > "$run/cart.txt" || true
exit $status
