#!/usr/bin/env bash
# Build the QA-001 release candidate through the combined builder.
#   release    default arguments: the image HW-002 tested
#   prototype  --layout prototype: the INT-001 design-review failure case,
#              which must exit 1 and leave no output directory
set -uo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
ev="$repo/local/evidence/EXP-0035"
out="$repo/build/EXP-0035"
mkdir -p "$ev/build"
args=(local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav
      local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin)
build() {
    local name=$1; shift
    rm -rf "${out:?}/$name"
    ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
        -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
        "$out/$name" "${args[@]}" "$@" > "$ev/build/$name.log" 2>&1
    local status=$?
    printf '%s exit %s output %s\n' "$name" "$status" "$([[ -e $out/$name ]] && echo present || echo absent)"
}
build release
build prototype --layout prototype
shasum -a 256 "$out/release/"*
