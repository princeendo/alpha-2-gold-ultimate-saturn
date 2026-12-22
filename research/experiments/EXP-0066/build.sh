#!/usr/bin/env bash
# Build the EXP-0066 image (--cammy-shin on, the default) and its control.
# --portrait-beret off: the image predates EXP-0067, whose option is on by default.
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
rm -rf build/EXP-0066/image build/EXP-0066/control
build build/EXP-0066/image --portrait-beret off --figure-colours off --pose-berets off --classic-ending off --ending-palettes off \
    > "$ev/build-image.log"
build build/EXP-0066/control --portrait-beret off --figure-colours off --pose-berets off \
    --classic-ending off --ending-palettes off --cammy-shin off \
    > "$ev/build-control.log"
shasum -a 256 build/EXP-0066/*/*"(Track 1).bin" | tee "$ev/tracks.sha256"
