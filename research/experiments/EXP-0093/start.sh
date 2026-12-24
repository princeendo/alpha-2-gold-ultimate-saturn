#!/usr/bin/env bash
# Leave a muted, off-screen Mednafen running with a 4 MiB cartridge, or GOLD_CART.
# usage: start.sh NAME -> local/evidence/EXP-0093/NAME (must not exist).
# Stop it with: kill $(cat NAME/mednafen.pid NAME/fifo-holder.pid)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
run=$PWD/local/evidence/EXP-0093/$1
mkdir -p "${run%/*}"
mkdir "$run"
GOLD_MEDNAFEN=$PWD/research/experiments/EXP-0089/mednafen-icache.sh GOLD_CART=${GOLD_CART:-extram4} \
    bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/${GOLD_IMAGE:-build/EXP-0093/release}/Street Fighter Collection (USA) (Disc 2).cue"
