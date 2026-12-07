#!/usr/bin/env bash
# Repeat the EXP-0027 jab and Rose checks on the release candidate.
# usage: feature_checks.sh CUE EVIDENCE-DIR anim|rose CART
#
# The default image's Versus list has a CAMMY row after GEN (D-049), so the
# stock key replays, which reach Zangief (Up x2) and Rose (Up x9) by wrapping
# up from Ryu, stop one row short (both pads read Gen, 0x11). Each pad gets
# one more Up press: anim uses the EXP-0016 mixed.keys with pad 1 Up at
# 4290 ms and pad 2 Up at 6180 ms added (the schedule's 270 ms step), then
# the anim_checks.sh stage keys; rose sets GOLD_VERSUS_EXTRA_UP=1 for the
# EXP-0008 schedule. Everything else is the EXP-0027 procedure.
set -euo pipefail
if [[ $# != 4 ]]; then
    sed -n '2,3p' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
check=$3
cart=$4
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
case "$check" in
    anim)
        mkdir -p "$evidence"
        keys="$evidence/roster.keys"
        if [[ ! -f "$keys" ]]; then
            { cat local/evidence/EXP-0016/mixed.keys
              printf '%s\n' '4290 26 1' '4385 26 0' '6180 82 1' '6275 82 0' \
                  '24700 62 1' '24820 62 0' '25700 66 1' '25820 66 0'
            } | sort -n -s -k1,1 > "$keys"
        fi
        bash research/experiments/EXP-0027/anim_checks.sh "$cue" "$evidence" "$cart"
        ;;
    rose)
        GOLD_VERSUS_EXTRA_UP=1 bash research/experiments/EXP-0027/rose_checks.sh "$cue" "$evidence" "$cart"
        ;;
    *)
        printf 'check must be anim or rose\n' >&2
        exit 2
        ;;
esac
