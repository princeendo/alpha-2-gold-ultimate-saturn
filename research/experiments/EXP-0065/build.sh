#!/usr/bin/env bash
# Build the EXP-0065 image (--winner-beret on, the default) and its control.
# usage: build.sh EVIDENCE-DIR
# Both builds pass --cammy-shin off and --portrait-beret off (on by default since
# EXP-0066 and EXP-0067) to stay as recorded.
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
        local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin --cammy-shin off \
        --portrait-beret off --figure-colours off --pose-berets off --classic-ending off --ending-palettes off "${@:2}"
}
rm -rf build/EXP-0065/image build/EXP-0065/control
build build/EXP-0065/image > "$ev/build-image.log"
build build/EXP-0065/control --winner-beret off > "$ev/build-control.log"
shasum -a 256 build/EXP-0065/*/*"(Track 1).bin" | tee "$ev/tracks.sha256"
