#!/usr/bin/env bash
# Verify every EXP-0032 acceptance capture offline and compare the controls.
# Writes accept/NAME.verify.txt, accept/compare-*.txt and
# accept/keyons-c20-*.txt (default vs theme long-round key-ons).
set -uo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo" || exit
ev=local/evidence/EXP-0032
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
for log in "$ev"/accept/*.log; do
    name=$(basename "$log" .log)
    case "$name" in theme-*|bison-theme-*) cat=theme ;; *) cat=default ;; esac
    py research/experiments/EXP-0032/verify_capture.py "$ev/$cat-files.json" \
        "$log" "$ev/accept/$name" > "$ev/accept/$name.verify.txt" 2>&1
    printf '%-22s %s\n' "$name" "$(tail -1 "$ev/accept/$name.verify.txt")"
done
for cart in none extram4; do
    py research/experiments/EXP-0032/compare_cues.py "$ev/accept/bison-theme-$cart.log" \
        "$ev/accept/bison-stage-$cart.log" > "$ev/accept/compare-bison-$cart.txt" 2>&1
    printf 'bison %-8s %s\n' "$cart" "$(tail -1 "$ev/accept/compare-bison-$cart.txt")"
done
for cart in none extram4; do
    py research/experiments/EXP-0032/compare_keyons.py \
        "$ev/default-files.json" "$ev/accept/stage-c20-$cart.log" "$ev/accept/stage-c20-$cart" \
        "$ev/theme-files.json" "$ev/accept/theme-c20-$cart.log" "$ev/accept/theme-c20-$cart" \
        > "$ev/accept/keyons-c20-$cart.txt" 2>&1
    printf 'keyons %-7s %s\n' "$cart" "$(tail -1 "$ev/accept/keyons-c20-$cart.txt")"
done
