"""Follow Arcade states from a checkpoint in a launch.sh run, optionally losing.

usage: observe.py RUN-DIR LABEL FRAMES [STEP...]

The emulator advances 15 frames at a time while halted. It logs each change
of the four main-state words at ``0x0604F364`` with a screenshot and a
checkpoint when the first two words change (``LABEL-sNNN.mc0``) or a
match with new fighters goes live (``LABEL-vsXX.mc0``, XX = P2's ID). It
saves a screenshot every 60 frames outside active rounds. It reports
logged hits of the SH-2 exception vectors and stops on one. Steps run in
order before the loop:

``load NAME``   restore NAME.mc0 from the run directory
``lose``        in each new live round, set P1's actual and displayed life
                words (``0x0604F5E0``) to 1 and the timer (``0x0604F3CD``)
                to 1, so the CPU wins the round on time
``win``         the same for the CPU's life words (``0x0604F9E0``)
``side 2``       the human is P2: ``lose``, ``win`` and ``vsXX`` swap sides
``at S=KEYS``   once the main state words equal S (dot-separated), press
                KEYS (``+``-joined) for 6 frames, at most once per state
``until S``     stop once the main state words equal S
``watch A[-B]`` also log writes (``bp write``) to work-RAM bus range A..B
``read A[-B]``  also log reads (``bp read``) of that range
``poke A HEX``  write HEX to work-RAM-high offset A after loading (trials)
``music``       also log the stage music request (``0x0601F8F2``, R5 = cue)
                and, when a match with new fighters goes live, print the
                stage word ``0x0604F3C4`` and the stream names at
                ``0x06062AD8`` and ``0x06062AEC`` (CAM-004)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

ACTIVE = (1, 2, 2, 1)
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
WATCH = (
    *EXCEPTIONS,
    "060169FE",  # File open by name (R4).
    "06016BF0",  # Pack loader (R4 name, R5 transfer list).
    "0600DF98",  # Victory loader.
    "0600E430",  # Ending resource loader.
    "06020F04",  # Normal Arcade clear handler.
    "0600E2B4",  # Pre-fight BDMUSxx.PAK loader.
    "0600BF10",  # EXP-0026 challenger guard.
    "0600BF30",  # Guard skip path.
    "0600B990",  # EXP-0026 boss-demo routine.
    "0600B9A8",  # Its skip path.
    "0600BFE4",  # EXP-0026 ending-resource routine.
    "0600BFF0",  # Its skip path.
    "0602F9C2",  # Ending finish substate.
    "0602FA68",  # Credits setup substate.
    "0602FB98",  # Last ending substate.
)
MUSIC = ("0601F8F2",)  # Stage music request: jsr 0x060193D6, R4 = 1, R5 = cue.


def parse_state(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in text.split("."))


def name_at(agent, address: int) -> str:
    try:
        raw = agent.bus_read(address, 16)
    except Exception:  # Unmapped pointers are reported as such.
        return "?"
    return raw.split(b"\0")[0].decode("ascii", "replace")


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    label = sys.argv[2]
    budget = int(sys.argv[3])
    pad = fight.Pad(run)
    agent = pad.agent
    mode = None
    human = 1
    actions: dict[tuple[int, ...], str] = {}
    stop = None
    ranges: dict[str, list[str]] = {"watch": [], "read": []}
    watch = WATCH
    for step in sys.argv[4:]:
        word, _, rest = step.partition(" ")
        if word == "load":
            agent.run()
            agent.command(f"loadstate {run / (rest + '.mc0')}", "pause")
        elif word in ("lose", "win"):
            mode = word
        elif word == "side":
            human = int(rest)
        elif word == "at":
            state, keys = rest.split("=")
            actions[parse_state(state)] = keys
        elif word == "until":
            stop = parse_state(rest)
        elif word == "poke":
            offset, data = rest.split()
            agent.write("workramh", int(offset, 16), bytes.fromhex(data))
        elif word == "music":
            watch = WATCH + MUSIC
        elif word in ("watch", "read"):
            first, _, last = rest.partition("-")
            ranges[word].append(f"{first}-{last or first}")
        else:
            raise SystemExit(__doc__)
    agent.clear_events()
    agent.command("bpmode log", "bp pc " + " ".join(f"{pc}-{pc}" for pc in watch))
    agent.command("bp write " + " ".join(ranges["watch"]))
    agent.command("bp read " + " ".join(ranges["read"]))
    seen_events = 0
    previous = None
    changes = 0
    done_rounds: set[tuple] = set()
    fighters = None
    done_actions: set[tuple[int, ...]] = set()
    start = fight.snapshot(agent)["frame"]
    frame = start
    print("start", fight.snapshot(agent), flush=True)
    while frame - start < budget:
        state = fight.snapshot(agent)
        frame = state["frame"]
        events = agent.events()
        for line in events[seen_events:]:
            fields = dict(item.split("=", 1) for item in line.split() if "=" in item)
            pc = fields.get("PC")
            note = ""
            if pc in ("060169FE", "06016BF0"):
                note = name_at(agent, int(fields["R4"], 16))
            print(
                "hit",
                fields.get("frame"),
                pc,
                "R4",
                fields.get("R4"),
                "R5",
                fields.get("R5"),
                "PR",
                fields.get("PR"),
                note,
                flush=True,
            )
            if pc not in watch:  # A data watchpoint: keep the whole record.
                print("data", line[:160], flush=True)
            if pc in EXCEPTIONS:
                agent.screenshot(run / f"{label}-exception.png")
                raise SystemExit(f"SH-2 exception at {state}")
        seen_events = len(events)
        main_state = state["main"]
        if main_state != previous:
            changes += 1
            print("state", changes, state, flush=True)
            agent.screenshot(run / f"{label}-{changes:03d}.png")
            name = None
            if main_state == ACTIVE and state["ids"] != fighters:
                fighters = state["ids"]
                name = f"{label}-vs{fighters[2 - human]:02x}"
                if watch is not WATCH:
                    stage = agent.read("workramh", 0x4F3C4, 2).hex()
                    names = [name_at(agent, a) for a in (0x06062AD8, 0x06062AEC)]
                    ids = " ".join(f"{i:02x}" for i in fighters)
                    print("music", ids, "stage", stage, "names", *names, flush=True)
            elif previous is None or main_state[:2] != previous[:2]:
                name = f"{label}-s{changes:03d}"
            if name:
                agent.run()
                agent.savestate(run / f"{name}.mc0")
                agent.pause()
            previous = main_state
        if stop is not None and main_state == stop:
            print("stop", state, flush=True)
            return
        if main_state in actions and main_state not in done_actions:
            done_actions.add(main_state)
            print("press", actions[main_state], state, flush=True)
            pad.hold(actions[main_state], 6)
        if mode and main_state == ACTIVE:
            round_index = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if round_index not in done_rounds:
                done_rounds.add(round_index)
                target = 0x4F5E0 if (mode == "lose") == (human == 1) else 0x4F9E0
                print("round", round_index[1].hex(), mode, state, flush=True)
                agent.write("workramh", target, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
        elif main_state != ACTIVE and (frame - start) % 60 < 15:
            agent.screenshot(run / f"{label}-f{frame:06d}.png")
        pad.advance(15)
    print("budget", fight.snapshot(agent), flush=True)


if __name__ == "__main__":
    main()
