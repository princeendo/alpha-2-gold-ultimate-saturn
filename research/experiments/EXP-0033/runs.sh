#!/usr/bin/env bash
# Run named EXP-0033 captures: IMAGE-GEN-CART, e.g. candidate-arcade-none.
# IMAGE is a build/EXP-0033 directory, GEN saturn or arcade, CART none or
# extram4. Each is one gen_route.sh run (muted, off-screen) with the EXP-0032
# SCSP key-on trace build. Output: local/evidence/EXP-0033/runs/NAME{,.log}.
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
export GOLD_MEDNAFEN="$repo/local/mednafen-build/aud-002-build/src/mednafen" GOLD_SCSP_KEYON=1
ev="$repo/local/evidence/EXP-0033/runs"
mkdir -p "$ev"
for name in "$@"; do
    IFS=- read -r image gen cart <<< "$name"
    cue="$repo/build/EXP-0033/$image/Street Fighter Collection (USA) (Disc 2).cue"
    [[ -f $cue ]] || { printf 'no image %s\n' "$image" >&2; exit 2; }
    rm -rf "${ev:?}/$name"
    bash research/experiments/EXP-0033/gen_route.sh "$cue" "$ev/$name" "$cart" "$gen" \
        > "$ev/$name.log" 2>&1
    printf '%s exit 0\n' "$name"
done
