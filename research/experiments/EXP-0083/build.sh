#!/usr/bin/env bash
# Usage: build.sh EVIDENCE-DIR [NEW-BUILD-DIR]
set -euo pipefail
out=${2:-build/EXP-0083}
mkdir -p "$out"
out=$(cd "$out" && pwd)
mkdir -p "$1"
ev=$(cd -- "$1" && pwd)
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
build() {
    ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 --with pillow==13.0.0 python -B \
        -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
        "$1" local/evidence/EXP-0003/track1-files.json \
        local/evidence/EXP-0005/final-isolated/run.wav \
        local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin "${@:2}"
}
build "$out/image" > "$ev/build-image.log"
build "$out/control" --four-panels off > "$ev/build-control.log"
shasum -a 256 "$out"/{image,control}/*"(Track 1).bin" | tee "$ev/tracks.sha256"
