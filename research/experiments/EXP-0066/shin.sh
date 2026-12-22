#!/usr/bin/env bash
# EXP-0066 (CAM-010) Mednafen legs on a build.sh image. Every run goes through
# EXP-0025 launch.sh (muted, off-screen); output goes to RUN only, which must
# not exist yet or be empty (relative RUN and SRC are taken from the caller's
# folder). Exits non-zero if any step fails, the selected ID is wrong, a trace
# does not end on its demo (`end` line, with that opponent), the retry is not Cammy's, or the
# title is not reached.
#
# usage:
#   shin.sh clear RUN CART (cammy|bison) [image|control]
#       Select the fighter from a cold boot on the image (default) or the
#       control, win every round from fight1-active to the title
#       (observe.py, stopping on an SH-2 exception), then trace the pre-fight
#       demo before Shin Akuma (from the checkpoint before clear-vs14) and
#       before Bison (before clear-vs0a), where those fights were reached.
#   shin.sh cont SRC RUN CART
#       From SRC/clear-vs14.mc0 (Cammy against Shin Akuma, live, image) lose
#       to the continue screen, continue, reselect Cammy, trace the next
#       pre-fight demo, then win to the title.
set -euo pipefail
here=$PWD
self=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/$(basename -- "${BASH_SOURCE[0]}")
abs() { [[ $1 == /* ]] && printf '%s\n' "$1" || printf '%s/%s\n' "$here" "$1"; }
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
o=(./invenv.sh python -B research/experiments/EXP-0026/observe.py)
mode=${1:-}
[[ $# -gt 0 ]] && shift
fail=0

start() { # RUN CART BUILD: log to RUN/driver.log, launch, stop the emulator on exit
    pids=$1
    exec > "$1/driver.log" 2>&1
    set -x
    trap 'kill "$(cat "$pids/mednafen.pid")" "$(cat "$pids/fifo-holder.pid")" 2>/dev/null || true' EXIT
    GOLD_CART="$2" bash research/experiments/EXP-0025/launch.sh "$1" \
        "$PWD/build/EXP-0066/$3/Street Fighter Collection (USA) (Disc 2).cue"
    t=(./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py "$1")
}

fresh() { # RUN: refuse a folder that already holds files
    if [[ -e $1 && -n $(ls -A "$1") ]]; then
        printf 'refusing %s: not empty\n' "$1" >&2
        exit 1
    fi
    mkdir -p "$1"
}

titled() { # LOG: observe.py saw the ending (a loss has none) and stopped on the title
    grep -q "'main': (1, 5," "$1" || { echo "no ending in $1"; fail=1; }
    grep -q "^stop .*'main': (2, 1, 0, 0)" "$1" || { echo "no title in $1"; fail=1; }
}

ended() { # LOG ID: demo_trace.py reached the demo before the CPU fighter ID (decimal)
    tail -1 "$1" | grep -Eq "^end .*'ids': \([0-9]+, $2\)" || { echo "no demo in $1"; fail=1; }
}

before() { # RUN NAME: the checkpoint saved just before RUN/NAME.mc0
    local path
    path=$(ls -tr "$1"/clear-vs*.mc0 | grep -B1 -F "/$2.mc0" | head -1) || return 0
    [[ -n $path && $path != "$1/$2.mc0" ]] && basename "$path" .mc0
    return 0
}

case $mode in
clear)
    run=$(abs "$1") cart=$2 fighter=$3 build=${4:-image}
    [[ $build == image || $build == control ]] || { echo "unknown build $build" >&2; exit 2; }
    fresh "$run"
    start "$run" "$cart" "$build"
    ./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select "$fighter" \
        > "$run/select.log" 2>&1
    # classic Cammy shares 1E; arcade_run.py tells her apart by the mark
    want=$([[ $fighter == bison ]] && echo 0a || echo 1e)
    grep -q "^selected $want" "$run/select.log" || { echo "selected the wrong fighter"; exit 1; }
    "${o[@]}" "$run" clear 70000 'load fight1-active' win 'until 2.1.0.0' > "$run/observe.log" 2>&1 ||
        { echo "observe exit $?"; fail=1; }
    titled "$run/observe.log"
    echo "route $(ls -tr "$run"/clear-vs*.mc0 | sed -E 's/.*clear-vs(..)\.mc0$/\1/' | tr '\n' ' ')"
    for pair in shin:clear-vs14 final:clear-vs0a; do
        ck=$(before "$run" "${pair#*:}")
        if [[ -z $ck ]]; then
            echo "no checkpoint before ${pair#*:}"
            continue
        fi
        echo "${pair%%:*} from $ck"
        "${t[@]}" "${pair%%:*}" "$ck" 12000 win > "$run/${pair%%:*}.log" 2>&1 ||
            { echo "trace exit $?"; fail=1; }
        ended "$run/${pair%%:*}.log" "$((16#${pair#*:clear-vs}))"
    done
    ;;
cont)
    src=$(abs "$1") run=$(abs "$2") cart=$3
    fresh "$run"
    cp "$src/clear-vs14.mc0" "$run/"
    start "$run" "$cart" image
    sleep 5
    "${o[@]}" "$run" cont 4000 'load clear-vs14' lose 'at 1.3.1.6=start' 'until 1.1.2.0' \
        > "$run/cont.log" 2>&1
    grep -q "^stop .*'main': (1, 1, 2, 0)" "$run/cont.log" || { echo "no continue"; exit 1; }
    ./invenv.sh python -B research/experiments/EXP-0025/fight.py "$run" roster 'idle 30' snap \
        'hold start 6' 'idle 36' 'hold start 6' 'idle 40' snap 'hold x 6' 'idle 70' snap \
        'hold x 6' 'idle 70' snap 'hold x 6' 'idle 40' snap > "$run/reselect-keys.log" 2>&1
    "${o[@]}" "$run" reselect 15 > "$run/reselect.log" 2>&1
    "${t[@]}" retry reselect-s001 12000 win > "$run/retry.log" 2>&1 || { echo "retry exit $?"; fail=1; }
    ended "$run/retry.log" 10 # Bison
    grep -q 'human 0604F584 id=1E' "$run/retry.log" || { echo "retry is not Cammy"; fail=1; }
    "${o[@]}" "$run" after 40000 win 'until 2.1.0.0' > "$run/after.log" 2>&1 ||
        { echo "after exit $?"; fail=1; }
    titled "$run/after.log"
    ;;
*)
    awk '/^# usage:/ {p = 1} p && !/^#/ {exit} p' "$self"
    exit 2
    ;;
esac
echo "done fail=$fail"
exit $fail
