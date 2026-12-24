#!/usr/bin/env bash
# Build 0.3.0's image plus Dramatic Battle, and extract its files.
# usage: build.sh OUT-DIR (must not exist; under build/)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
./invenv.sh python -B -m research.experiments.EXP-0027.build_combined \
    local/disc_images/saturn_gold_us "$1" \
    local/evidence/EXP-0003/track1-files.json \
    local/evidence/EXP-0005/final-isolated/run.wav \
    local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
    --cammy-demo final --colours on --dramatic on
