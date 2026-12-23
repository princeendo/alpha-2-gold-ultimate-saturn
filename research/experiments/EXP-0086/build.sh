#!/usr/bin/env bash
# The default build, with six colours per Cammy. usage: build.sh NAME [OPTION...] -> build/EXP-0086/NAME
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
name=$1
shift
./invenv.sh python -B -m research.experiments.EXP-0027.build_combined \
    local/disc_images/saturn_gold_us "build/EXP-0086/$name" \
    local/evidence/EXP-0003/track1-files.json \
    local/evidence/EXP-0005/final-isolated/run.wav \
    local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
    --cammy-demo final --colours on "$@" > "build/EXP-0086/$name.log"
grep -E "^(patched|relocated)" "build/EXP-0086/$name.log"
shasum -a 256 "build/EXP-0086/$name/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
