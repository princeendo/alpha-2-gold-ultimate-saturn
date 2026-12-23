#!/usr/bin/env bash
# Build the four probe states for one fight and leave a muted Mednafen running.
# usage: start.sh NAME STATE.mc0 -> local/evidence/EXP-0091/NAME (must not exist).
# Stop it with: kill $(cat NAME/mednafen.pid NAME/fifo-holder.pid)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
run=$PWD/local/evidence/EXP-0091/$1
mkdir -p "${run%/*}"
mkdir "$run"
./invenv.sh python research/experiments/EXP-0091/contact.py build/EXP-0087/release-files "$2" "$run/states" > "$run/run.log"
GOLD_MEDNAFEN=$PWD/research/experiments/EXP-0089/mednafen-icache.sh GOLD_CART=extram4 \
    bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/EXP-0087/release/Street Fighter Collection (USA) (Disc 2).cue"
sleep 5
