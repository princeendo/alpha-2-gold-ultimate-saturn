#!/usr/bin/env bash
# usage: variant_probe.sh -> local/evidence/EXP-0086/variant (must not exist)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
run=$PWD/local/evidence/EXP-0086/variant
mkdir "$run" "$run/agent"
printf 'pause\n' > "$run/agent/cmd"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=none bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/EXP-0085/release/Street Fighter Collection (USA) (Disc 2).cue"
sleep 2
./invenv.sh python -B research/experiments/EXP-0086/variant_probe.py "$run" | tee "$run/run.log"
