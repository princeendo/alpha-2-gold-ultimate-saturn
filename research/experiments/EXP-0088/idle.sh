#!/usr/bin/env bash
# idle.py on a fresh off-screen emulator. usage: idle.sh NAME CART STATE...
# -> local/evidence/EXP-0088/NAME, which must not exist. States must come from
# the EXP-0087 image's own runs or images with the same disc layout.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
run=$PWD/local/evidence/EXP-0088/$1 cart=$2
shift 2
mkdir -p "${run%/*}"
mkdir "$run"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=$cart bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/EXP-0087/release/Street Fighter Collection (USA) (Disc 2).cue"
sleep 6
./invenv.sh python -B research/experiments/EXP-0088/idle.py "$run" "$@" | tee "$run/idle.log"
