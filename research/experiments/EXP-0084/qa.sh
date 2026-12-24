#!/usr/bin/env bash
# Mednafen legs on the 0.2.0 candidate. usage: [QA=EXP-NNNN] [RELEASE=X.Y.Z] qa.sh NAME ...
#   LOOK-CART          cold boot, select LOOK, win every round to the title,
#                      then 6,000 attract frames
#   select-CART        EXP-0029 selection gate in every mode, cold boot
#   p2-CART            EXP-0035 Cammy as P2 in Versus, then a Cammy mirror
#   routes-CART        EXP-0028 Gen Music, Zangief, Rose and Ryu routes
#   mirror-CART        Versus, both sides Classic by one Start press each: the
#                      marks, a live round with attacks, round two and Quit
#   LOOK-cont-CART     lose to Bison, continue, reselect LOOK, win to the title
#   p2-LOOK-CART       human P2: cold boot, select LOOK with pad 2 only, +0xE4
#                      poked to 5, win to the title past Dhalsim and Shin Akuma
#   rival-CART         human +0xE4 poked to 5, then win: Dhalsim must appear
# CART is none, extram1 or extram4; LOOK is cammy, classic or bison. QA names the
# record (default EXP-0084): its image is build/QA/release and output goes to
# local/evidence/QA/NAME, which must not exist. The cont and rival legs start
# from a LOOK-CART checkpoint on the same Track 1: EXP-0083's for EXP-0084, else
# this record's own, so run those legs first. Exits 1 if any fails.
set -uo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
qa=${QA:-EXP-0084}
ev=$PWD/local/evidence/$qa
clears=$ev
[[ $qa != EXP-0084 ]] || clears=$PWD/local/evidence/EXP-0083
cue="$PWD/build/$qa/release/Street Fighter Collection (USA) (Disc 2).cue"
observe=(./invenv.sh python -B research/experiments/EXP-0026/observe.py)
mkdir -p "$ev"

launch() { # RUN CART: the caller runs in a subshell, so the trap ends with it
    trap 'kill "$(cat "$1/mednafen.pid")" "$(cat "$1/fifo-holder.pid")" 2>/dev/null' EXIT
    GOLD_CART=$2 bash research/experiments/EXP-0025/launch.sh "$1" "$cue"
    sleep 5
}

titled() { # LOG: the ending ran and the route stopped on the title
    grep -q "'main': (1, 5," "$1" && grep -q "^stop .*'main': (2, 1, 0, 0)" "$1" &&
        [[ $(grep -c 'SH-2 exception' "$1") == 0 ]]
}

cont() ( # RUN CART LOOK
    set -e
    mkdir "$1"
    cp "$clears/$3-$2/clear-vs0a.mc0" "$1/"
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

clear() ( # RUN CART LOOK: frame-stepped, so host load cannot shift the inputs
    set -e
    mkdir -p "$1/agent"
    printf 'pause\n' > "$1/agent/cmd" # halt at the first agent poll (EXP-0032)
    trap 'kill "$(cat "$1/mednafen.pid")" "$(cat "$1/fifo-holder.pid")" 2>/dev/null' EXIT
    GOLD_CART=$2 bash research/experiments/EXP-0028/launch.sh "$1" "$cue"
    sleep 2
    steps=('roster 9000' 'until 1.1.2.0 1500' 'idle 360')
    for key in right right down down down; do steps+=("hold $key 6" 'idle 14'); done
    case $3 in cammy) n=2 want='1e 00' ;; classic) n=3 want='1e 01' ;; *) n=0 want='0a 00' ;; esac
    for ((i = 0; i < n; i++)); do steps+=('hold start 6' 'idle 40'); done
    steps+=(snap 'hold x 6' 'idle 70' snap 'hold x 6' 'idle 70' 'hold x 6' 'idle 60' snap
        'until 1.2.2.1 6000' 'save fight1-active' 'read 0604F626 1' 'read 0604F6A3 1' snap)
    ./invenv.sh python -B research/experiments/EXP-0028/pads.py "$1" to-fight "${steps[@]}" \
        > "$1/select.log" 2>&1
    grep -q "^'save fight1-active' .*'main': (1, 2, 2, 1)" "$1/select.log"
    [[ $(awk '$1 == "read" {printf "%s%s", s, $3; s = " "}' "$1/select.log") == "$want" ]]
    "${observe[@]}" "$1" clear 60000 win 'until 2.1.0.0' > "$1/observe.log" 2>&1
    titled "$1/observe.log"
    "${observe[@]}" "$1" attract 6000 > "$1/attract.log" 2>&1
    [[ $(grep -c 'SH-2 exception' "$1/attract.log") == 0 ]]
)

rival() ( # RUN CART
    set -e
    mkdir "$1"
    first=$(basename "$(ls -tr "$clears"/cammy-"$2"/clear-vs*.mc0 | head -1)" .mc0)
    cp "$clears/cammy-$2/$first.mc0" "$1/"
    launch "$1" "$2"
    "${observe[@]}" "$1" clear 70000 "load $first" 'poke 4F668 05' win 'until 2.1.0.0' \
        > "$1/observe.log" 2>&1
    titled "$1/observe.log"
    [[ -f $1/clear-vs0f.mc0 && -f $1/clear-vs0a.mc0 ]]
)

clear2() ( # RUN CART LOOK: clear, with P2 as the human
    set -e
    mkdir -p "$1/agent"
    printf 'pause\n' > "$1/agent/cmd"
    trap 'kill "$(cat "$1/mednafen.pid")" "$(cat "$1/fifo-holder.pid")" 2>/dev/null' EXIT
    GOLD_CART=$2 bash research/experiments/EXP-0028/launch.sh "$1" "$cue"
    sleep 2
    steps=('idle 600' 'idle 600' 'idle 600' 'until 2.1.0.0 1200' 'hold 2start 6' 'idle 120'
        'hold 2start 6' 'until 0.1.0.0 600' 'idle 30' 'hold 2a 6' 'until 1.1.2.0 2400' 'idle 360')
    for key in left left down down down; do steps+=("hold 2$key 6" 'idle 14'); done
    case $3 in cammy) n=2 want='1e 00' ;; classic) n=3 want='1e 01' ;; esac
    for ((i = 0; i < n; i++)); do steps+=('hold 2start 6' 'idle 40'); done
    steps+=(snap 'hold 2x 6' 'idle 70' snap 'hold 2x 6' 'idle 70' 'hold 2x 6' 'idle 60' snap
        'until 1.2.2.1 6000' 'save fight1-active' 'read 0604FA26 1' 'read 0604FAA3 1' snap)
    ./invenv.sh python -B research/experiments/EXP-0028/pads.py "$1" to-fight "${steps[@]}" \
        > "$1/select.log" 2>&1
    grep -q "^'save fight1-active' .*'main': (1, 2, 2, 1)" "$1/select.log"
    [[ $(awk '$1 == "read" {printf "%s%s", s, $3; s = " "}' "$1/select.log") == "$want" ]]
    "${observe[@]}" "$1" clear 70000 'side 2' 'poke 4FA68 05' win 'until 2.1.0.0' \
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
    cart=${name##*-} run=$ev/$name
    [[ ! -e $run && ! -e $ev/$name.log ]] || { echo "$name exists" >&2; exit 2; }
    case $name in
        select-*) leg=(bash research/experiments/EXP-0029/select_gate.sh "$cue" "$ev" "$cart"
            "${RELEASE:-0.2.0}" --expect cammy) ;;
        p2-cammy-* | p2-classic-*) look=${name#p2-} leg=(clear2 "$run" "$cart" "${look%-*}") ;;
        p2-*) leg=(bash research/experiments/EXP-0035/versus_p2.sh "$cue" "$run" "$cart") ;;
        routes-*) leg=(bash research/experiments/EXP-0028/vs_routes.sh "$cue" "$ev" "$cart") ;;
        mirror-*) leg=(mirror "$run" "$cart") ;;
        cammy-cont-* | classic-cont-*) leg=(cont "$run" "$cart" "${name%%-*}") ;;
        cammy-* | classic-* | bison-*) leg=(clear "$run" "$cart" "${name%%-*}") ;;
        rival-*) leg=(rival "$run" "$cart") ;;
        *) echo "unknown leg $name" >&2; exit 2 ;;
    esac
    # Not "|| status=$?": bash ignores set -e inside a leg called that way.
    "${leg[@]}" > "$ev/$name.log" 2>&1
    status=$?
    echo "$name exit $status"
    ((status == 0)) || fail=1
done
exit $fail
