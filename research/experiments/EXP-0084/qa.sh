#!/usr/bin/env bash
# Frame-stepped Mednafen legs on the 0.2.0 candidate. usage: qa.sh NAME ...
#   select-CART        EXP-0029 selection gate in every mode, cold boot
#   p2-CART            EXP-0035 Cammy as P2 in Versus, then a Cammy mirror
#   routes-CART        EXP-0028 Gen Music, Zangief, Rose and Ryu routes
#   mirror-CART        Versus, both sides Classic by one Start press each: the
#                      marks, a live round with attacks, round two and Quit
#   LOOK-cont-CART     lose to Bison, continue, reselect LOOK, win to the title
#   rival-CART         human +0xE4 poked to 5, then win: Dhalsim must appear
# CART is none, extram1 or extram4; LOOK is cammy or classic. The last two
# start from an EXP-0083 checkpoint, taken on this same Track 1. Output goes
# to local/evidence/EXP-0084/NAME, which must not exist. Exits 1 if any fails.
set -uo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
ev=$PWD/local/evidence/EXP-0084
cue="$PWD/build/EXP-0084/release/Street Fighter Collection (USA) (Disc 2).cue"
observe=(./invenv.sh python -B research/experiments/EXP-0026/observe.py)
mkdir -p "$ev"

launch() { # RUN CART: the caller runs in a subshell, so the trap ends with it
    trap 'kill "$(cat "$1/mednafen.pid")" "$(cat "$1/fifo-holder.pid")" 2>/dev/null' EXIT
    GOLD_CART=$2 bash research/experiments/EXP-0025/launch.sh "$1" "$cue"
    sleep 5
}

titled() { # LOG: the ending ran and the route stopped on the title
    grep -q "'main': (1, 5," "$1" && grep -q "^stop .*'main': (2, 1, 0, 0)" "$1" &&
        ! grep -q 'SH-2 exception' "$1"
}

cont() ( # RUN CART LOOK
    set -e
    mkdir "$1"
    cp "local/evidence/EXP-0083/$3-$2/clear-vs0a.mc0" "$1/"
    launch "$1" "$2"
    "${observe[@]}" "$1" cont 6000 'load clear-vs0a' lose 'at 1.3.1.6=start' \
        'until 1.1.2.0' > "$1/cont.log" 2>&1
    grep -q "^stop .*'main': (1, 1, 2, 0)" "$1/cont.log"
    keys=('idle 30' snap 'hold start 6' 'idle 40' 'hold start 6' 'idle 40')
    [[ $3 == cammy ]] || keys+=('hold start 6' 'idle 40')
    ./invenv.sh python -B research/experiments/EXP-0025/fight.py "$1" roster "${keys[@]}" snap \
        'hold x 6' 'idle 70' snap 'hold x 6' 'idle 70' snap 'hold x 6' 'idle 40' snap \
        > "$1/reselect.log" 2>&1
    "${observe[@]}" "$1" clear 40000 win 'until 2.1.0.0' > "$1/observe.log" 2>&1
    titled "$1/observe.log"
)

rival() ( # RUN CART
    set -e
    mkdir "$1"
    first=$(basename "$(ls -tr local/evidence/EXP-0083/cammy-"$2"/clear-vs*.mc0 | head -1)" .mc0)
    cp "local/evidence/EXP-0083/cammy-$2/$first.mc0" "$1/"
    launch "$1" "$2"
    "${observe[@]}" "$1" clear 70000 "load $first" 'poke 4F668 05' win 'until 2.1.0.0' \
        > "$1/observe.log" 2>&1
    titled "$1/observe.log"
    [[ -f $1/clear-vs0f.mc0 && -f $1/clear-vs0a.mc0 ]]
)

mirror() ( # RUN CART
    set -e
    mkdir "$1"
    trap 'kill "$(cat "$1/mednafen.pid")" "$(cat "$1/fifo-holder.pid")" 2>/dev/null' EXIT
    GOLD_CART=$2 bash research/experiments/EXP-0028/launch.sh "$1" "$cue"
    sleep 5
    tap() { steps+=("hold $1 6" "idle ${2:-15}"); }
    steps=('idle 600' 'idle 600' 'idle 600' 'until 2.1.0.0 1200')
    tap start 120
    steps+=('hold start 6' 'until 0.1.0.0 600')
    tap down
    tap a 240
    steps+=('pick 1 1E' 'pick 2 1E')
    tap start 45
    tap 2start 45
    steps+=(snap)
    for key in a:20 2a:120 a:20 2a:20 a:20 2a:20 a:60; do tap "${key%:*}" "${key#*:}"; done
    steps+=('until 1.1.3.0 600' 'stage 01' 'hold a 6' 'until 1.2.2.1 3000' 'idle 60'
        'read 0604F6A3 1' 'read 0604FAA3 1' snap)
    for _ in 1 2 3 4; do tap x 40; tap 2x 40; done
    steps+=(snap)
    for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13; do steps+=('idle 600'); done
    steps+=('read 0604F6A3 1' 'read 0604FAA3 1' snap)
    tap start 30
    tap b 20
    tap down 20
    tap down 20
    steps+=('hold a 6' 'until 12.2.0.0 3000' 'hold start 6' 'until 0.1.0.0 600' snap)
    ./invenv.sh python -B research/experiments/EXP-0028/pads.py "$1" mirror "${steps[@]}" \
        > "$1/mirror.log" 2>&1
    [[ $(grep -c '  read 0604F6A3 01' "$1/mirror.log") == 2 ]]
    [[ $(grep -c '  read 0604FAA3 01' "$1/mirror.log") == 2 ]]
)

fail=0
for name in "$@"; do
    cart=${name##*-} run=$ev/$name status=0
    [[ ! -e $run && ! -e $ev/$name.log ]] || { echo "$name exists" >&2; exit 2; }
    case $name in
        select-*) bash research/experiments/EXP-0029/select_gate.sh "$cue" "$ev" "$cart" \
            0.2.0 --expect cammy > "$ev/$name.log" 2>&1 || status=$? ;;
        p2-*) bash research/experiments/EXP-0035/versus_p2.sh "$cue" "$run" "$cart" \
            > "$ev/$name.log" 2>&1 || status=$? ;;
        routes-*) bash research/experiments/EXP-0028/vs_routes.sh "$cue" "$ev" "$cart" \
            > "$ev/$name.log" 2>&1 || status=$? ;;
        mirror-*) mirror "$run" "$cart" > "$ev/$name.log" 2>&1 || status=$? ;;
        cammy-cont-* | classic-cont-*) cont "$run" "$cart" "${name%%-*}" \
            > "$ev/$name.log" 2>&1 || status=$? ;;
        rival-*) rival "$run" "$cart" > "$ev/$name.log" 2>&1 || status=$? ;;
        *) echo "unknown leg $name" >&2; exit 2 ;;
    esac
    echo "$name exit $status"
    ((status == 0)) || fail=1
done
exit $fail
