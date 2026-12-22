#!/usr/bin/env bash
# Build the EXP-0068 image (--figure-colours on, the default; the later options off). Its control is the
# EXP-0067 image: with --figure-colours off the builder must reproduce it.
# usage: build.sh EVIDENCE-DIR
set -euo pipefail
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
rm -rf build/EXP-0068/image build/EXP-0068/control
build build/EXP-0068/image --pose-berets off --classic-ending off --ending-palettes off > "$ev/build-image.log"
build build/EXP-0068/control --figure-colours off --pose-berets off --classic-ending off --ending-palettes off \
    > "$ev/build-control.log"
shasum -a 256 build/EXP-0068/*/*"(Track 1).bin" | tee "$ev/tracks.sha256"
