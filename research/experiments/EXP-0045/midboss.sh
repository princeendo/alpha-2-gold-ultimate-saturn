#!/usr/bin/env bash
# CAM-009 acceptance gate driver (EXP-0043 Part 3), modelled on EXP-0042 gate.sh.
# Copied to EXP-0045 (CAM-013) with the image changed to build/EXP-0045/image;
# EXP-0043 midboss.sh is unchanged.
# Every Mednafen run goes through EXP-0025 launch.sh (muted, off-screen).
#
# usage:
#   midboss.sh gate RUN CART
#       A/B. Select Cammy; observe.py clear ... win until clear-vs0a.mc0 (the
#       checkpoints); trace the rival from the first clear-vsXX (XX != 0f, so
#       Dhalsim's bit is still clear) with poke 4F668 05; continue in the same
#       session (observe.py after ... win, no load) until after-vs0a.mc0, which
#       saves after-vs0f.mc0 when the Dhalsim fight goes live; trace the final
#       from the pre-final after-vsXX; then win to the title.
#   midboss.sh rival SRC RUN CHECKPOINT [CART]
#       Stock fighter (CART, default none): trace the rival from
#       SRC/CHECKPOINT with the same poke, then observe.py after ... win until
#       the rival fight is live (saves after-vsXX.mc0).
#   midboss.sh cont SRC RUN CHECKPOINT (cammy|bison) [CART [FRAMES]]
#       C (CART, default none): from SRC/CHECKPOINT lose to game over, continue,
#       reselect with gate.sh cont's keys, then trace the next pre-fight
#       (FRAMES, default 12000). CART must match the checkpoint's cartridge.
#   midboss.sh count SRC RUN
#       D (no cart, no poke): trace from SRC/fight1-active.mc0 to the final
#       demo, logging every rival-check hit.
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
cue="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
o="./invenv.sh python -B research/experiments/EXP-0026/observe.py"
t=
mode=$1
shift

start() { # RUN CART: log to RUN/driver.log, launch, stop the emulator on exit
    mkdir -p "$1"
    exec > "$1/driver.log" 2>&1
    set -x
    GOLD_CART="$2" bash research/experiments/EXP-0025/launch.sh "$1" "$cue"
    trap "kill \$(cat '$1/mednafen.pid') \$(cat '$1/fifo-holder.pid') 2>/dev/null || true" EXIT
    t="./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py $1"
}

follow() { # RUN LABEL FILE: observe.py LABEL ... win (no load) until RUN/FILE exists
    $o "$1" "$2" 60000 win > "$1/$2.log" 2>&1 &
    local obs=$!
    while kill -0 $obs 2>/dev/null && [[ ! -f "$1/$3" ]]; do sleep 2; done
    sleep 5
    kill $obs 2>/dev/null || true
    wait $obs || true
}

case $mode in
gate)
    run=$1
    start "$run" "$2"
    ./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select cammy \
        > "$run/select.log" 2>&1
    $o "$run" clear 60000 'load fight1-active' win > "$run/observe.log" 2>&1 &
    obs=$!
    while kill -0 $obs 2>/dev/null && [[ ! -f "$run/clear-vs0a.mc0" ]]; do sleep 2; done
    sleep 5
    kill $obs 2>/dev/null || true
    wait $obs || true
    route=$(ls -tr "$run"/clear-vs*.mc0 | sed -E 's/.*clear-vs(..)\.mc0$/\1/' | tr '\n' ' ')
    echo "route $route"
    first=${route%% *}
    if [[ $first == 0f ]]; then
        echo "no checkpoint before Dhalsim"
        exit 1
    fi
    echo "rival checkpoint clear-vs$first"
    $t rival "clear-vs$first" 12000 win poke 4F668 05 > "$run/rival.log" 2>&1 || echo "rival exit $?"
    follow "$run" after after-vs0a.mc0
    echo "after route $(ls -tr "$run"/after-vs*.mc0 | sed -E 's/.*after-vs(..)\.mc0$/\1/' | tr '\n' ' ')"
    pre=$(basename "$(ls -tr "$run"/after-vs*.mc0 | tail -2 | head -1)" .mc0)
    echo "prefinal $pre"
    $t final "$pre" 12000 win > "$run/final.log" 2>&1 || echo "final exit $?"
    $o "$run" title 30000 win 'until 2.1.0.0' > "$run/title.log" 2>&1 || echo "title exit $?"
    ;;
rival)
    src=$1 run=$2 ck=$3 cart=${4:-none}
    mkdir -p "$run"
    cp "$src/$ck.mc0" "$run/"
    start "$run" "$cart"
    sleep 5
    $t rival "$ck" 12000 win poke 4F668 05 > "$run/rival.log" 2>&1 || echo "rival exit $?"
    $o "$run" after 3000 win 'until 1.2.2.1' > "$run/after.log" 2>&1 || echo "after exit $?"
    ;;
cont)
    src=$1 run=$2 ck=$3 fighter=$4 cart=${5:-none} frames=${6:-12000}
    mkdir -p "$run"
    cp "$src/$ck.mc0" "$run/"
    start "$run" "$cart"
    sleep 5
    $o "$run" cont 4000 "load $ck" lose 'at 1.3.1.6=start' 'until 1.1.2.0' \
        > "$run/cont.log" 2>&1 || echo "cont exit $?"
    if [[ $fighter == cammy ]]; then
        press='hold start 6'
    else
        press='idle 7' # Keep the stock cell (gate.sh's Rose variant).
    fi
    ./invenv.sh python -B research/experiments/EXP-0025/fight.py "$run" roster 'idle 30' snap \
        "$press" 'idle 36' "$press" 'idle 40' snap 'hold x 6' 'idle 70' snap \
        'hold x 6' 'idle 70' snap 'hold x 6' 'idle 40' snap > "$run/reselect-keys.log" 2>&1
    $o "$run" reselect 15 > "$run/reselect.log" 2>&1
    $t retry reselect-s001 "$frames" win > "$run/retry.log" 2>&1 || echo "retry exit $?"
    ;;
count)
    src=$1 run=$2
    mkdir -p "$run"
    cp "$src/fight1-active.mc0" "$run/"
    start "$run" none
    sleep 5
    $t count fight1-active 60000 win > "$run/count.log" 2>&1 || echo "count exit $?"
    ;;
*)
    sed -n '6,25p' "$0"
    exit 2
    ;;
esac
echo done
