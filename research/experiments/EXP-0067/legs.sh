#!/usr/bin/env bash
# The longer EXP-0067 runs on the build.sh image, from kept checkpoints.
# usage:
#   legs.sh clear RUN CART FIGHT1.mc0   win every round to the title
#   legs.sh final RUN CART BEFORE.mc0   from the round before the final: the
#       exchange with Shin Akuma (human +0xE6, 0x0604F66A, poked to 3) and,
#       from the same checkpoint with +0xE6 poked to 0, with Bison
# RUN must not exist. Stops on any failure; always stops its emulator.
set -euo pipefail
[[ $# == 4 && ($1 == clear || $1 == final) ]] || { sed -n 3,8p "$0" >&2; exit 2; }
mkdir "$2"
run=$(cd -- "$2" && pwd)
cp "$4" "$run/from.mc0"
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=$3 bash research/experiments/EXP-0025/launch.sh "$run" \
    "$PWD/build/EXP-0067/image/Street Fighter Collection (USA) (Disc 2).cue"
sleep 8
if [[ $1 == clear ]]; then
    ./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 70000 \
        'load from' win 'until 2.1.0.0' > "$run/observe.log" 2>&1
    grep -q "^stop .*'main': (2, 1, 0, 0)" "$run/observe.log"
    grep -q "'main': (1, 5," "$run/observe.log" # the ending: a loss also gets to the title
else
    for leg in "shin 03 14" "bison 00 0a"; do
        read -r name count want <<< "$leg"
        ./invenv.sh python -B research/experiments/EXP-0067/portraits.py "$run" "$name" from \
            poke 4F66A "$count" > "$run/$name.log" 2>&1
        grep -q "^shot demo3 ids 1e$want" "$run/$name.log"
    done
fi
echo done
