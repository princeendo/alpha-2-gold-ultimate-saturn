#!/usr/bin/env bash
# Repeat the EXP-0021 Gen Music acceptance replays on one image, with the
# paced key clock (paced_match.sh, paced_capture.sh) at GOLD_REPLAY_PACE,
# checked by verify_music.py (verify_audio.py with a content-found event run).
# usage: paced_music.sh CUE FILES-JSON EVIDENCE-DIR [CART...]
set -euo pipefail
if [[ $# -lt 3 ]]; then
    printf 'usage: %s CUE FILES-JSON EVIDENCE-DIR [CART...]\n' "$0" >&2
    exit 2
fi
cue=$1
files=$2
evidence=$3
shift 3
carts=("${@:-none}")
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
exp=research/experiments/EXP-0021
for cart in "${carts[@]}"; do
    title=$(GOLD_CAPTURE_CART="$cart" GOLD_CAPTURE_CUE="$cue" \
        GOLD_CAPTURE_EVIDENCE="$evidence" bash research/experiments/EXP-0027/paced_capture.sh \
        "title-$cart" - research/experiments/EXP-0014/cold-title.keys)
    state=$(find "$title/profile/mcs" -name '*.mc0' -print)
    for mode in saturn arcade; do
        for limit in 99 25; do
            schedule="$evidence/$mode-$limit.keys"
            ./invenv.sh python -B "$exp/schedule.py" "$mode" "$limit" > "$schedule"
            driver=$(bash research/experiments/EXP-0027/paced_match.sh "$evidence" "$cart" "$mode-$limit" "$cue" "$state" "$schedule")
            cat "$driver/capture.path" > "$evidence/$cart-$mode-$limit.path"
        done
        ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
            -m research.experiments.EXP-0027.verify_music "$files" "$mode" \
            "$(cat "$evidence/$cart-$mode-99.path")" "$(cat "$evidence/$cart-$mode-25.path")" \
            > "$evidence/verify-$cart-$mode.log" 2>&1 || echo "verify failed: $cart $mode"
        printf '%s %s\n' "$cart" "$mode"
        cat "$evidence/verify-$cart-$mode.log"
    done
done
