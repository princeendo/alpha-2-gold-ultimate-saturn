#!/usr/bin/env bash
# Build the EXP-0033 images through the combined builder (BGM-003).
#   control    --gen-gain 0: must equal the EXP-0032 default image
#   prototype  --layout prototype: the INT-001 design-review failure case
#   match      --gen-gain 10.41 --no-gen-limiter: the matching gain, which clips
#   candidate  --gen-gain 8.7 --no-gen-limiter: the largest clip-free 0.1 dB step
#   limited    default arguments: --gen-gain 10.41 with the peak limiter
# The two failure cases must exit 1 and leave no output directory.
set -uo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
ev="$repo/local/evidence/EXP-0033"
out="$repo/build/EXP-0033"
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
build control --gen-gain 0
build prototype --layout prototype
build match --gen-gain 10.41 --no-gen-limiter
build candidate --gen-gain 8.7 --no-gen-limiter
build limited
for name in control candidate limited; do
    shasum -a 256 "$out/$name/"*
done
