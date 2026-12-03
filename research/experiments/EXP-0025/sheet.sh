#!/usr/bin/env bash
# Tile screenshots (in argument order) into one contact sheet: sheet.sh OUT IN...
set -euo pipefail
out=$1; shift
inputs=(); filters=""; i=0
for png in "$@"; do
    inputs+=(-i "$png")
    filters+="[$i:v]scale=320:240,setsar=1[v$i];"
    i=$((i + 1))
done
cols=$(( i < 3 ? i : 3 )); layout=""
for ((k=0; k<i; k++)); do
    layout+="$(( (k % cols) * 320 ))_$(( (k / cols) * 240 ))|"
    filters+="[v$k]"
done
ffmpeg -loglevel error -y "${inputs[@]}" \
    -filter_complex "${filters}xstack=inputs=$i:layout=${layout%|}:fill=black" "$out"
