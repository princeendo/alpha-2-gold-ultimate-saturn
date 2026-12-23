#!/usr/bin/env bash
# Leave a muted, off-screen Mednafen with a 4 MiB cartridge running.
# usage: start.sh NAME -> local/evidence/EXP-0092/NAME (must not exist).
# Stop it with: kill $(cat NAME/mednafen.pid NAME/fifo-holder.pid)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
run=$PWD/local/evidence/EXP-0092/$1
mkdir -p "${run%/*}"
mkdir "$run"
GOLD_MEDNAFEN=$PWD/research/experiments/EXP-0089/mednafen-icache.sh GOLD_CART=extram4 \
    bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/EXP-0087/release/Street Fighter Collection (USA) (Disc 2).cue"
