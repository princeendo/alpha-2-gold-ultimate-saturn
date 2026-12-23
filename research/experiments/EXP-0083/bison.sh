#!/usr/bin/env bash
# Replay this image's own pre-ending state. Compare the same frames as EXP-0071.
# Usage: bash bison.sh EVIDENCE-DIR BUILD-DIR EXP-0071-BISON-FRAMES
set -euo pipefail
source_run="$1/bison-none"
run="$1/bison-frames"
mkdir "$run"
checkpoint=$(awk '/^state .*\(1, 5, 0, 1\)/ {printf "clear-s%03d.mc0", $2; exit}' "$source_run/observe.log")
cp "$source_run/$checkpoint" "$run/before.mc0"
run=$(cd "$run" && pwd)
image=$(cd "$2/image" && pwd)
GOLD_CART=none bash research/experiments/EXP-0025/launch.sh "$run" \
    "$image/Street Fighter Collection (USA) (Disc 2).cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 5
./invenv.sh python -B research/experiments/EXP-0071/frames.py "$run" before \
    300 16 1000 16 2400 16 3200 16 > "$run/frames.log"
count=0
for file in "$run"/frame-*.png; do
    cmp "$file" "$3/${file##*/}"
    count=$((count + 1))
done
test "$count" = 64
echo "All 64 Bison frames match EXP-0071."
