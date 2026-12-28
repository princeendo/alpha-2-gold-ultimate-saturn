#!/usr/bin/env bash
# Build 0.7.9 with Linn on. usage: [QA=EXP-NNNN] build.sh NAME [OPTION ...] -> build/QA/NAME
# Needs ALPHA2_TRACK1 (Track 1 of the 1996 Saturn Alpha 2) and AVSP_ROM (avsp.zip).
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
out=build/${QA:-EXP-0129}/$1; shift
mkdir -p "${out%/*}"
./invenv.sh python -B -m research.experiments.EXP-0027.build_combined \
    local/disc_images/saturn_gold_us "$out" \
    local/evidence/EXP-0003/track1-files.json \
    local/evidence/EXP-0005/final-isolated/run.wav \
    local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
    --cammy-demo final --colours on --dramatic talk \
    --gallery "${ALPHA2_TRACK1:?}" --branding ultimate \
    --linn on --avsp-rom "${AVSP_ROM:-local/references/arcade/avsp.zip}" "$@"
