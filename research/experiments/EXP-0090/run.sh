#!/usr/bin/env bash
# Build the four probe states for one fight, play them and time them.
# usage: run.sh NAME STATE.mc0 -> local/evidence/EXP-0090/NAME (must not exist).
# STATE comes from an EXP-0087 run with the 4 MiB cartridge.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
here=research/experiments/EXP-0090
run=$PWD/local/evidence/EXP-0090/$1
mkdir -p "${run%/*}"
mkdir "$run"
./invenv.sh python $here/probe.py build/EXP-0087/release-files "$2" "$run/states" > "$run/run.log"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_MEDNAFEN=$PWD/research/experiments/EXP-0089/mednafen-icache.sh GOLD_CART=extram4 \
    bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/EXP-0087/release/Street Fighter Collection (USA) (Disc 2).cue"
sleep 6
cases=("$run"/states/*-{undrawn,main,second,late}.mc0)
./invenv.sh python -B "$here/measure.py" "$run" "${cases[@]}" 2>&1 | tee -a "$run/run.log"
