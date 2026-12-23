#!/usr/bin/env bash
# Build the four probe states for one fight and time them.
# usage: run.sh NAME STATE.mc0 [poses] -> local/evidence/EXP-0089/NAME (must not
# exist). "poses" runs poses.py on the stock case instead.
# STATE comes from an EXP-0087 run with the 4 MiB cartridge.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
here=research/experiments/EXP-0089
run=$PWD/local/evidence/EXP-0089/$1
mkdir -p "${run%/*}"
mkdir "$run"
./invenv.sh python $here/probe.py build/EXP-0087/release-files "$2" "$run/states" > "$run/run.log"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_MEDNAFEN=$PWD/$here/mednafen-icache.sh GOLD_CART=extram4 \
    bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/EXP-0087/release/Street Fighter Collection (USA) (Disc 2).cue"
sleep 6
script=${3:-measure}
cases=("$run"/states/*-{stock,ram,cart,fast}.mc0)
[[ $script == measure ]] || cases=("${cases[0]}")
./invenv.sh python -B "$here/$script.py" "$run" "${cases[@]}" 2>&1 | tee -a "$run/run.log"
