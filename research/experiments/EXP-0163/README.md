# EXP-0163 — Controller-only Go Solo Survival

DRA-035 · Attempts complete, full clear still open. Best confirmed result
was four wins. No game changes. EXP-0162's assisted clear is separate.

## Conditions

Mednafen 1.32.1, 4 MiB, EXP-0161 USA probe, Track 1 SHA-256
`1cf054e481a05a6e6af6cdf1e6c9926228932fa6f4ddddcdc780a744a4382e10`.
EXP-0089 agent for frame scheduling and screenshots only. Each launch
started fresh with dummy SDL and volume zero. No memory queries, writes,
breakpoints, cheats or save states. Screenshots and input logs stay in
local/evidence/EXP-0163. The 21 launches include menu timing trials.
One early throw attempt entered Training and was excluded.

## Observations

Stationary attacks lost on time in EXP-0162. Advancing closed the gap.
Ryu's advancing sweeps, Chun-Li's kicks and Dhalsim's long strikes did
not beat Zangief's results. Through Options, pressing Left three times
on Difficulty and keeping standard damage worked better in these trials
than changing damage. The trials do not isolate difficulty or RNG.

The best run, easy-spin-press, held Right+X+Y+Z for eight frames and
released for one. At sample 158 the driver switched to ten Down+C
holds of ten frames each, then resumed lariats. Zangief beat Ken/Ryu,
Charlie/Ken, Dhalsim/Akuma and Birdie/Charlie. The fifth pair pinned
him at the right edge. Chun-Li crossed behind him. Adon and Chun-Li
won with 49 on the clock, score 73,100. See play196 (fifth fight),
play218 (corner), play226 (loss) and play232 (Game Over).

The follow-up easy-spin-track8 reversed toward strong colour clusters
left of Zangief when he was on the right. It beat the third pair but
lost to Birdie and Charlie (play143). The colour heuristic can confuse
effects or a downed enemy with a live target. No controller-only clear.

## Replay the best input schedule

From the root in bash with a fresh directory. The best schedule was
encoded from the original input log after the run. Boot timing and
opponent actions can vary. Check choice.png and pick.png before
interpreting the fight screenshots. The schedule ends at sample 232.

```sh
set -e
export QA=EXP-0163 GOLD_IMAGE=build/EXP-0161/probe GOLD_CART=extram4
r=easy-spin-best
E=local/evidence/$QA
bash research/experiments/EXP-0093/start.sh "$r"
trap 'kill $(cat "$E/$r/mednafen.pid" "$E/$r/fifo-holder.pid")' EXIT
./invenv.sh --with pillow==13.0.0 python -u research/experiments/EXP-0163/pad.py "$E/$r" > "$E/$r.log"
```

For the direction experiment use easy-spin-track8 under a fresh path
with that suffix, e.g. easy-spin-repeat-track8. Create a file named
stop inside its run directory to end after the next sample.
