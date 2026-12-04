#!/usr/bin/env bash
# Record and measure the EXP-0019 jab from a round checkpoint, paced.
# usage: jab_record.sh CUE EVIDENCE-DIR CART CHECKPOINT
# EXP-0019 record_moves.sh with jab.keys behind mednafen_paced.sh at
# GOLD_REPLAY_PACE (default 0.962) plus GOLD_JAB_OFFSET_MS (default 83): with
# that offset the first 4 MiB jab starts at frame 486, as in the EXP-0019
# control movie. A no-op F13 key keeps the recording going until the last
# paced key. Then jab_measure.py (EXP-0019 measure_jab.py, wider idle window).
set -euo pipefail
if [[ $# != 4 ]]; then
    printf 'usage: %s CUE EVIDENCE-DIR CART CHECKPOINT\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
checkpoint=$4
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
jab="$evidence/jab-padded.keys"
cp research/experiments/EXP-0019/jab.keys "$jab"
printf '%s\n' '22000 104 1' '22100 104 0' >> "$jab"
movie=$(GOLD_CAPTURE_CART="$cart" GOLD_REPLAY_PACE="${GOLD_REPLAY_PACE:-0.962}" \
    GOLD_REPLAY_OFFSET_MS="${GOLD_JAB_OFFSET_MS:-83}" \
    GOLD_MEDNAFEN="$repo/research/experiments/EXP-0027/mednafen_paced.sh" \
    bash research/experiments/EXP-0019/record_moves.sh \
    "$evidence" "matched-$cart" "$cue" "$checkpoint" "$jab")
echo "$cart movie $movie"
fired=$(grep -c '^REPLAY_KEY' "$movie/mednafen.log" || true)
wanted=$(wc -l < research/experiments/EXP-0019/jab.keys | tr -d ' ')
if (( fired < wanted )); then
    printf 'jab_record: %s of %s keys fired in %s\n' "$fired" "$wanted" "$movie" >&2
    exit 1
fi
./invenv.sh --with numpy==2.5.5 python -B -m research.experiments.EXP-0027.jab_measure \
    "$movie/run.mov"
