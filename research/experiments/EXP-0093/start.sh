#!/usr/bin/env bash
# Leave a muted, off-screen Mednafen running with a 4 MiB cartridge, or GOLD_CART.
# usage: [QA=EXP-NNNN] start.sh NAME -> local/evidence/QA/NAME (must not exist).
# QA (default EXP-0093) also names the image, build/QA/release, unless GOLD_IMAGE is set.
# Stop it with: kill $(cat NAME/mednafen.pid NAME/fifo-holder.pid)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
qa=${QA:-EXP-0093}
run=$PWD/local/evidence/$qa/$1
mkdir -p "${run%/*}"
mkdir "$run"
GOLD_MEDNAFEN=$PWD/research/experiments/EXP-0089/mednafen-icache.sh GOLD_CART=${GOLD_CART:-extram4} \
    bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/${GOLD_IMAGE:-build/$qa/release}/Street Fighter Collection (USA) (Disc 2).cue"
