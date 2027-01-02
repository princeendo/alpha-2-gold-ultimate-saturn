#!/usr/bin/env bash
# One check in its own Mednafen: run.sh DISC CART NAME COMMAND...
# DISC is public or a folder of build/EXP-0172 (linn2, theme2), CART none, extram1 or extram4. RUN in COMMAND becomes the run's
# folder. The Mode Select state is made once for each DISC and CART by NAME "menu". FROM=NAME2
# also copies that run's states. The output is in local/evidence/EXP-0172/NAME.txt.
# RECORD=1 keeps the sound in NAME.wav.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
disc=$1 cart=$2 name=$1-${2#extram}-$3; shift 3
export QA=EXP-0172 GOLD_CART=$cart PYTHONPATH=.
image=build/EXP-0172/$disc; [[ $disc == public ]] && image=build/EXP-0168/public
all=$PWD/local/evidence/$QA run=$PWD/local/evidence/$QA/$name
[[ -n ${RECORD:-} ]] && export GOLD_SOUNDRECORD=$all/$name.wav
GOLD_IMAGE=$image bash research/experiments/EXP-0093/start.sh "$name" > "$run.start" 2>&1 < /dev/null
trap 'kill $(cat "$run/mednafen.pid" "$run/fifo-holder.pid") 2>/dev/null || true' EXIT
menu=$all/$disc-${cart#extram}-menu/menu.mc0
[[ $name == *-menu ]] || cp "$menu" "$run/"
[[ -z ${FROM:-} ]] || cp "$all/$FROM"/*.mc0 "$run/"
code=0
./invenv.sh python "${@/#RUN/$run}" > "$run.txt" 2>&1 || code=$?
echo "$name: exit $code: $(tail -1 "$run.txt" | cut -c1-200)"
