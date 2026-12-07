#!/usr/bin/env bash
# Run named HW-002 sheet route checks on build/EXP-0034/image. usage: runs.sh NAME...
#   select-CART       EXP-0029 select_gate.sh --expect cammy (Cammy from a cold boot:
#                     Arcade, Versus, Training; Survival and Akuma stock)
#   routes-CART       EXP-0028 vs_routes.sh, unchanged (H1-H6 regression)
#   gen-GEN-CART      gen_sheet.sh (case G: the sheet's Versus presses, pause,
#                     round two, recorded)
#   cammy-CART        cammy_sheet.sh (C2 Arcade select and Quit, C3 Versus row)
#   cammy-c20-CART    EXP-0032 capture_route.sh, boot idle 601 (course 0x20,
#                     Gen second), Arcade Gen Music, no long round, recorded with
#                     the SCSP key-on trace build
# CART is none or extram4. Output goes to local/evidence/EXP-0034/NAME[.log].
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
ev="$repo/local/evidence/EXP-0034"
cue="$repo/build/EXP-0034/image/Street Fighter Collection (USA) (Disc 2).cue"
mkdir -p "$ev"
for name in "$@"; do
    cart=${name##*-}
    case "$name" in
        select-*) bash research/experiments/EXP-0029/select_gate.sh "$cue" "$ev" "$cart" \
                      default --expect cammy > "$ev/$name.log" 2>&1 ;;
        routes-*) bash research/experiments/EXP-0028/vs_routes.sh "$cue" "$ev" "$cart" \
                      > "$ev/$name.log" 2>&1 ;;
        gen-arcade-*|gen-saturn-*)
                  gen=${name#gen-}; gen=${gen%%-*}
                  bash research/experiments/EXP-0034/gen_sheet.sh "$cue" "$ev/$name" "$cart" \
                      "$gen" > "$ev/$name.log" 2>&1 ;;
        cammy-none|cammy-extram4)
                  bash research/experiments/EXP-0034/cammy_sheet.sh "$cue" "$ev/$name" "$cart" \
                      > "$ev/$name.log" 2>&1 ;;
        cammy-c20-*)
                  GOLD_MEDNAFEN="$repo/local/mednafen-build/aud-002-build/src/mednafen" \
                  GOLD_SCSP_KEYON=1 GOLD_BOOT_IDLE=601 \
                      bash research/experiments/EXP-0032/capture_route.sh "$cue" "$ev/$name" \
                      "$cart" cammy arcade 120 > "$ev/$name.log" 2>&1 ;;
        *) printf 'unknown run %s\n' "$name" >&2; exit 2 ;;
    esac
    printf '%s exit 0\n' "$name"
done
