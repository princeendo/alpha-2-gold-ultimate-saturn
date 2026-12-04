#!/usr/bin/env bash
# Repeat the EXP-0019 Zangief jab checks on one image and cart.
# usage: anim_checks.sh CUE EVIDENCE-DIR CART
#
# 1. probe_replay.sh: cold title, Versus roster, P1 Zangief versus P2 Rose
#    with load breakpoints and RAM reads; anim_loads.py names the loads.
# 2. The same keys from the roster checkpoint with the Versus stage word
#    forced to 0005 (ST05.Z) at 0x0601EA3C; the in-fight F5 save is the
#    round checkpoint.
# 3. jab_record.sh: the paced EXP-0019 jab recording and measure_jab.py.
set -euo pipefail
if [[ $# != 3 ]]; then
    printf 'usage: %s CUE EVIDENCE-DIR CART\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
here=research/experiments/EXP-0027
client="$repo/../night_warriors_deluxe/tools/mednafen/agent.py"
catalog="$repo/local/evidence/EXP-0003/track1-files.json"
cart_bin="$repo/local/evidence/EXP-0017/mednafen-cart"
mkdir -p "$evidence"
keys="$evidence/roster.keys"
if [[ ! -f "$keys" ]]; then
    cp local/evidence/EXP-0016/mixed.keys "$keys"
    printf '%s\n' '24700 62 1' '24820 62 0' '25700 66 1' '25820 66 0' >> "$keys"
fi

driver=$(GOLD_REPLAY_EVIDENCE="$evidence" bash "$here/probe_replay.sh" "$cart" "$cue" "$keys")
echo "$cart driver $driver"
./invenv.sh python -B "$here/anim_loads.py" "$driver" "$catalog"
roster=$(cat "$driver/roster.path")
slot=${roster##*/}

stage=$(mktemp -d "$evidence/stage05-$cart-driver.XXXXXX")
mkdir "$stage/agent"
GOLD_CAPTURE_EVIDENCE="$evidence" GOLD_CAPTURE_CUE="$cue" GOLD_CAPTURE_CART="$cart" \
    GOLD_CAPTURE_SLOT="$slot" GOLD_MEDNAFEN="$cart_bin" MEDNAFEN_AGENT_DIR="$stage/agent" \
    bash research/experiments/EXP-0027/paced_capture.sh "stage05-$cart" "$roster" "$keys" \
    > "$stage/capture.path" &
pid=$!
./invenv.sh python -B "$client" --dir "$stage/agent" 'bpmode log' \
    'bp pc 0601EA3C-0601EA3C 060169FE-060169FE' \
    'onhit 0601EA3C write workramh 4F3C4 0005' > "$stage/agent.log"
wait "$pid"
run=$(cat "$stage/capture.path")
checkpoint="$run/profile/mcs/$slot"
echo "$cart stage checkpoint $checkpoint"
grep -c 'PC=0601EA3C' "$stage/agent/events.log" || true

bash "$here/jab_record.sh" "$cue" "$evidence" "$cart" "$checkpoint"
