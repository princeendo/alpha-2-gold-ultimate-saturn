#!/usr/bin/env bash
# Cold-boot a build.sh image, select a fighter and stop at round one (EXP-0067).
# usage: select.sh RUN BUILD CART (classic|cammy)
# RUN must not exist. Leaves RUN/fight1-active.mc0 and RUN/select.log; always
# stops the emulator it started.
set -euo pipefail
[[ $# == 4 ]] || { sed -n 3p "$0" >&2; exit 2; }
mkdir "$1"
run=$(cd -- "$1" && pwd)
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=$3 bash research/experiments/EXP-0025/launch.sh "$run" \
    "$PWD/build/EXP-0067/$2/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select "$4" \
    > "$run/select.log" 2>&1
grep -q '^selected 1e' "$run/select.log"
