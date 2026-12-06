#!/usr/bin/env bash
# Run named EXP-0032 acceptance captures. usage: runs.sh NAME...
# Each is one capture_route.sh run from a halted cold boot with the SCSP
# key-on trace build. GOLD_BOOT_IDLE picks the course: 600 -> 0x50,
# 601 -> 0x20, 605 -> 0x40, 609 -> 0x78 (search3/ select-only runs).
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
export GOLD_MEDNAFEN="$repo/local/mednafen-build/aud-002-build/src/mednafen" GOLD_SCSP_KEYON=1
ev="$repo/local/evidence/EXP-0032/accept"
mkdir -p "$ev"
disc='Street Fighter Collection (USA) (Disc 2).cue'
stage="$repo/build/EXP-0032/default/$disc"
theme="$repo/build/EXP-0032/theme/$disc"
route() {  # NAME BOOT IMAGE CART FIGHTER GEN [LONG]
    local name=$1 boot=$2 image=$3; shift 3
    GOLD_BOOT_IDLE=$boot bash research/experiments/EXP-0032/capture_route.sh \
        "$image" "$ev/$name" "$@" > "$ev/$name.log" 2>&1
}
for name in "$@"; do
    cart=${name##*-}
    case "$name" in
        stage-c20-*)  route "$name" 601 "$stage" "$cart" cammy arcade 120 8400 ;;
        theme-c20-*)  route "$name" 601 "$theme" "$cart" cammy arcade 120 8400 ;;
        stage-c78-*)  route "$name" 609 "$stage" "$cart" cammy saturn 120 ;;
        stage-c50-*)  route "$name" 600 "$stage" "$cart" cammy saturn 120 ;;
        stage-c40-*)  route "$name" 605 "$stage" "$cart" cammy saturn 120 ;;
        bison-stage-*) route "$name" 600 "$stage" "$cart" bison saturn 120 ;;
        bison-theme-*) route "$name" 600 "$theme" "$cart" bison saturn 120 ;;
        *) printf 'unknown run %s\n' "$name" >&2; exit 2 ;;
    esac
    printf '%s exit 0\n' "$name"
done
