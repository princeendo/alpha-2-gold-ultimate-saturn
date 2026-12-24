#!/usr/bin/env bash
# Training with two Cammys, P1 confirmed with KEY and the dummy with DUMMY.
# usage: [QA=EXP-NNNN] training_colours.sh LOOK KEY DUMMY; LOOK is regular or
# classic (P1 only). QA (default EXP-0087) names the image, build/QA/release.
# -> local/evidence/QA/training-LOOK-KEYDUMMY, which must not exist.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
qa=${QA:-EXP-0087}
look=$1 key=$2 dummy=$3
run=$PWD/local/evidence/$qa/training-$look-$key$dummy
tap() { steps+=("hold $1 6" "idle ${2:-15}"); }
# The dummy's cursor opens on Ken, at the other end of the top row.
cammy() { for k in "$1" "$1" down down down; do tap "$k"; done; tap start 45; tap start 45; }
steps=('idle 600' 'idle 600' 'idle 600' 'until 2.1.0.0 1200')
tap start 120
steps+=('hold start 6' 'until 0.1.0.0 600')
tap down
tap down
steps+=('hold a 6' 'until 1.1.2.0 2400' 'idle 360')
cammy right
[[ $look == regular ]] || tap start 45
steps+=(snap)
tap "$key" 70
steps+=(snap)
cammy left
steps+=(snap)
tap "$dummy" 70
tap x 70
tap x 70
steps+=('until 1.2.2.0 3000' 'idle 120')
tap a 120
# choice, mark; variant; colours 8-D of each side's bank
steps+=('read 0604F6A2 2' 'read 0604F650 1' 'read 06054A1C 12'
    'read 0604FAA2 2' 'read 0604FA50 1' 'read 0605497C 12' snap)
mkdir "$run" "$run/agent"
printf 'pause\n' > "$run/agent/cmd" # halt at the first agent poll (EXP-0032)
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/$qa/release/Street Fighter Collection (USA) (Disc 2).cue"
sleep 2
./invenv.sh python -B research/experiments/EXP-0028/pads.py "$run" shot "${steps[@]}" | tee "$run/run.log"
