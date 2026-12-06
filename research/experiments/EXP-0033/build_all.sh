#!/usr/bin/env bash
# Build the EXP-0033 images through the combined builder (BGM-003).
#   control    default arguments: must equal the EXP-0032 default image
#   prototype  --layout prototype: the INT-001 design-review failure case
#   match      --gen-gain 10.41: the loudness-matching gain, which clips
#   candidate  --gen-gain 8.7: the largest 0.1 dB step that does not clip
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
build control
build prototype --layout prototype
build match --gen-gain 10.41
build candidate --gen-gain 8.7
for name in control candidate; do
    shasum -a 256 "$out/$name/"*
done
