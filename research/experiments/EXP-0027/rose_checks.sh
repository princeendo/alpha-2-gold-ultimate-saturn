#!/usr/bin/env bash
# Repeat the EXP-0014 Rose versus Zangief checks on one image and cart.
# usage: rose_checks.sh CUE EVIDENCE-DIR CART
#
# For each player order: one paced SCSP key-on trace (EXP-0011 build) with
# its WAV, then EXP-0014 check_mix.py and keyons.py. The agent sets the
# Versus stage word 0x0604F3C4 to GOLD_ROSE_STAGE (default 0008, the
# S090/S091.MUS stage of the EXP-0014 control) at stage initialisation
# 0x0601EA3C, as EXP-0019 and EXP-0021 do, and reads the stage music names
# at work RAM H 0x62AD8 after the first Soul Spark input. Finally, the
# same-session reselection: quit Rose P1 versus Zangief and pick Rose versus
# Ryu, traced the same way, then summarised by keyons.py. The fight runs use
# fast-forward pace GOLD_ROSE_FF_PACE (default 3.21), which puts the first
# Soul Spark call 17.46 s after the last FIGHT voice key-on (841a1a4d),
# as in the EXP-0014 P1 control trace; title and roster keep the default.
# GOLD_VERSUS_EXTRA_UP=1 (EXP-0035) adds one Up press per pad for images
# whose Versus list has the CAMMY row (EXP-0029 default unlock).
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
base=research/experiments/EXP-0008
controls=research/experiments/EXP-0014
here=research/experiments/EXP-0027
client="$repo/../night_warriors_deluxe/tools/mednafen/agent.py"
trace_bin="$repo/local/mednafen-build/aud-002-build/src/mednafen"
catalog="$repo/local/evidence/EXP-0003/track1-files.json"
mkdir -p "$evidence"
export GOLD_CAPTURE_EVIDENCE="$evidence" GOLD_CAPTURE_CUE="$cue" GOLD_CAPTURE_CART="$cart"

title=$(bash research/experiments/EXP-0027/paced_capture.sh "$cart-title" - "$controls/cold-title.keys")
state=$(find "$title/profile/mcs" -name '*.mc0' -print)
export GOLD_CAPTURE_SLOT="${state##*/}"
select=$(bash research/experiments/EXP-0027/paced_capture.sh "$cart-roster" "$state" "$controls/title-to-roster.keys")
roster="$select/profile/mcs/$GOLD_CAPTURE_SLOT"
test -f "$roster"
echo "roster $roster"

trace() {  # LABEL KEYS: traced capture that also reads the music names
    local label=$1 keys=$2 driver
    driver=$(mktemp -d "$evidence/$label-driver.XXXXXX")
    mkdir "$driver/agent"
    GOLD_SCSP_KEYON=1 GOLD_MEDNAFEN="$trace_bin" MEDNAFEN_AGENT_DIR="$driver/agent" \
        GOLD_REPLAY_FF_PACE="${GOLD_ROSE_FF_PACE:-3.21}" \
        bash research/experiments/EXP-0027/paced_capture.sh "$label" "$roster" "$keys" > "$driver/capture.path" &
    local pid=$!
    ./invenv.sh python -B "$client" --dir "$driver/agent" 'bpmode log' \
        'bp pc 0601EA3C-0601EA3C' \
        "onhit 0601EA3C write workramh 4F3C4 ${GOLD_ROSE_STAGE:-0008}" > "$driver/stage.log"
    # Read once the first Soul Spark input (schedule 26300 ms) has fired.
    local run=""
    for ((i = 0; i < 1200; i++)); do
        run=$(head -n 1 "$driver/capture.path" 2>/dev/null || true)
        [[ -n "$run" ]] && grep -q '^REPLAY_KEY 263' "$run/mednafen.log" 2>/dev/null && break
        sleep 0.1
    done
    ./invenv.sh python -B "$client" --dir "$driver/agent" \
        "read workramh 62AD8 29 $driver/music.bin" > "$driver/agent.log" 2>&1 || true
    wait "$pid"
    printf '%s\n' "$driver"
}

for side in 1 2; do
    ./invenv.sh python -B "$base/schedule.py" roster "p$side-mixed" --extra-up "${GOLD_VERSUS_EXTRA_UP:-0}" > "$evidence/roster-p$side.keys"
    ./invenv.sh python -B research/experiments/EXP-0010/lifecycle.py \
        "$evidence/roster-p$side.keys" "$side" > "$evidence/$cart-p$side.keys"
    driver=$(trace "$cart-p$side-trace" "$evidence/$cart-p$side.keys")
    run=$(cat "$driver/capture.path")
    music=$(LC_ALL=C tr -c 'A-Z0-9.' '\n' < "$driver/music.bin" | grep MUS | tail -1)
    echo "side $side trace $run music $music"
    ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
        -m research.experiments.EXP-0027.rose_mix "$side" "$catalog" \
        "$run/mednafen.log" "$run/run.wav" --music "$music" \
        || echo "check_mix failed: $cart side $side"
    ./invenv.sh python -B "$here/keyons.py" "$run/mednafen.log"
done

# Same-session reselection to Rose versus Ryu (EXP-0014 reproduction notes).
sed -e '/ 26 [01]$/d' -e 's/ 82 \([01]\)$/ 81 \1/' "$evidence/roster-p1.keys" \
    > "$evidence/roster-ryu.keys"
./invenv.sh python -B research/experiments/EXP-0010/lifecycle.py \
    "$evidence/roster-ryu.keys" 1 --stop-in-fight > "$evidence/second.keys"
./invenv.sh python -B "$controls/reselect.py" "$evidence/$cart-p1.keys" \
    "$evidence/second.keys" > "$evidence/$cart-reselect.keys"
driver=$(trace "$cart-reselect" "$evidence/$cart-reselect.keys")
run=$(cat "$driver/capture.path")
echo "reselect trace $run"
./invenv.sh python -B "$here/keyons.py" "$run/mednafen.log"
