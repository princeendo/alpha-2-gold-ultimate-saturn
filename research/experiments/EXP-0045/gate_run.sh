#!/usr/bin/env bash
# CAM-013 Task 4 (EXP-0045) A and B on one cart. The A run directory already
# has a launched emulator and pre-rival.mc0 (e4_trace super-run).
#   usage: gate_run.sh A|B RUN CART ROUNDS
#   A: demo_trace.py rival (the scene), then e4_trace.py fight from pre-rival,
#      every round on time, through to the final, saving vs0f.mc0 when the
#      first round goes live and a screenshot as each round goes live.
#   B: launches RUN (fight1-active.mc0 copied in), every round on time from
#      fight 1 through to the final: no rival may be chosen.
set -uo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
cue="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
t="./invenv.sh python -B research/experiments/EXP-0044/e4_trace.py"
d="./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py"
mode=$1 run=$2 cart=$3 rounds=$4
case $mode in
A)
    frames=12000; [[ $cart == extram4 ]] && frames=14000
    $d "$run" rival pre-rival $frames win > "$run/rival.log" 2>&1; echo "rival exit $?"
    $t "$run" fight pre-rival 150000 timeover through rounds "$rounds" save vs0f liveshot \
        > "$run/fight.log" 2>&1; echo "fight exit $?"
    ;;
B)
    GOLD_CART="$cart" bash research/experiments/EXP-0025/launch.sh "$run" "$cue"; sleep 5
    $t "$run" control fight1-active 150000 timeover through rounds "$rounds" liveshot \
        > "$run/control.log" 2>&1; echo "control exit $?"
    ;;
esac
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true
