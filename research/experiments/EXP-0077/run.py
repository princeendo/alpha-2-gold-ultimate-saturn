"""Draw every ending still by running the ending's own code (EXP-0077).

usage: run.py DISC-FILES-DIR TRACE-DIR STILLS-DIR INDEX-CSV OUT-DIR [ID...]

Loads 0.BIN and ENDING.Z into the sh2.py interpreter, runs the ending's set-up
and then the fighter's scene routine once a frame. The routine, the object
handlers and the engine's object, palette and fade code run as they are on
the disc; the fades are engine tasks and run as coroutines. The engine's
text, sound, loading and drawing services are stubbed (NOTHING).

Three things are measured, not computed, and come from TRACE-DIR:
- ENTRY: six bytes of work RAM as the game left them before the ending
  (ram-<ID>-<frame before the routine starts>.bin);
- which frames the main loop passed and the scene code started on
  (clock-<ID>.log, from clock.py): the music request waits for the sound
  driver, which is not run here;
- when each scene's text ends (trace-<ID>.log, from EXP-0074 trace.py): the
  text counts as finished in the call that the trace shows leaving its step.

Every frame the register shadow and the set of changed palette banks are
compared with the trace. At frames F - 2 and F - 1 of each still F the
interpreter's memory is drawn by EXP-0076 compose.py and compared with the
still and with the RAM dump of that frame.
Writes OUT-DIR/disc.csv and OUT-DIR/disc/ (the drawn screens and, per ending,
the frames that differ from the trace).
"""

import bisect
import csv
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0076"))
import compose
import sh2

decode = compose.decode
MODE = 0x0604F364  # words: +4 phase, +6 state, +8 routine step
FIGHTER = 0x0604F3F4
ROUTINES = 0x0604EBF4
SETUP = (0x0601C654, 0x0602F750, 0x0602F93C)  # screen, ending mode, loading
TEXT_DONE = 0x06063F20  # set by the text service, polled by every routine
TASK_START, TASK_STOP, TASK_WAIT, TASK_END = (
    0x0600F0D6,
    0x0600F158,
    0x0600F0F8,
    0x0600F10C,
)
QUEUE, LOAD_PACK = 0x0601B964, 0x0600E430
DMA = {0x06037DAC: 1, 0x06037E34: 2}  # copy r6 units of this size, r5 to r4
DMA_STATUS = 0x06037F54
MUSIC = 0x0601AC84  # waits, a pass at a time, until the sound driver is ready
# Work RAM the game sets before the ending: the main loop's pass counter and
# the main task's call counter, the random number word of 0x0601B6E0, and the
# colour offset enable word of the register shadow.
ENTRY = ((0x0604F37C, 2), (0x0604F3A2, 2), (0x06053AD0, 2))
NOTHING = {
    0x0603015C: "text: start a scene's messages",
    0x060301BE: "text: advance, sets TEXT_DONE",
    0x0602FC78: "sound request",
    0x06010654: "build the sprite list from the draw lists",
    0x0600DDA8: "load a program file (ENDING.Z)",
    0x0600FAAC: "set-up service, not read",
    0x0600E4B2: "set-up service that writes video memory",
    0x06010548: "video memory service, not read",
    0x060104CC: "video memory service, not read",
    0x0601746C: "sound set-up",
    0x060193D6: "sound request",
}
# Every word of the register shadow is compared but these ten, which the
# game sets before the ending and the ending's code never writes (display
# mode, RAM control, the zoom steps, a line scroll table, sprite control and
# +EA); they hold the same value on every frame of every trace.
SET_BEFORE = (0x00, 0x0E, 0x78, 0x7C, 0x88, 0x8C, 0x9C, 0x9E, 0xE0, 0xEA)
SHADOW_WORDS = tuple(k for k in range(0, 0x120, 2) if k not in SET_BEFORE)


def machine(disc: Path, fighter: int, pack: decode.Pack, entry: bytes) -> sh2.CPU:
    cpu = sh2.CPU()
    for name, base in (
        ("0.BIN", decode.PROGRAM_BASE),
        ("ENDING.Z", decode.ENDING_BASE),
    ):
        data = (disc / name).read_bytes()
        cpu.high[base - 0x06000000 : base - 0x06000000 + len(data)] = data
    cpu.r[15] = 0x06002000
    cpu.waits = False  # this call of the scene code is one the clock has waiting
    for address in NOTHING:
        cpu.stubs[address] = lambda c: None

    def queue(c: sh2.CPU) -> None:  # 0x0601B964 sets byte 1, then queues
        c.write(c.r[4] + 1, 1, 1)

    def load(c: sh2.CPU) -> None:  # the pack's palette chunk fills the buffer
        c.high[compose.CRAM : compose.CRAM + 0x1000] = pack.palette.astype(
            ">u2"
        ).tobytes()

    # Engine tasks are coroutines: (number, callback) starts one on its own
    # stack, a wait suspends it for r4 frames, and it ends by returning.
    cpu.tasks, cpu.task = {}, None

    def start(c: sh2.CPU) -> None:
        if c.r[4] not in c.tasks:  # 0x0600F0D6 keeps a task that is running
            stack = 0x06004000 + 0x400 * c.r[4]
            c.tasks[c.r[4]] = {
                "r": [0] * 15 + [stack],
                "pc": c.r[5],
                "pr": sh2.END,
                "sleep": 0,
            }

    def stop(c: sh2.CPU) -> None:
        if c.task != c.r[4]:
            c.tasks.pop(c.r[4], None)

    def wait(c: sh2.CPU) -> None:
        if c.task is not None or c.waits:
            raise Wait(c.r[4])

    def end(c: sh2.CPU) -> None:
        raise Wait(-1)

    cpu.stubs.update(
        {
            TASK_START: start,
            TASK_STOP: stop,
            TASK_WAIT: wait,
            TASK_END: end,
            MUSIC: wait,
        }
    )

    def dma(c: sh2.CPU) -> None:  # the SH-2's DMA, a byte at a time
        for k in range(c.r[6] * DMA[c.pc]):
            c.write(c.r[4] + k, 1, c.read(c.r[5] + k, 1))

    def idle(c: sh2.CPU) -> None:
        c.r[0] = 0

    cpu.stubs.update(dict.fromkeys(DMA, dma))
    cpu.stubs[DMA_STATUS] = idle
    cpu.stubs[QUEUE], cpu.stubs[LOAD_PACK] = queue, load
    cpu.write(FIGHTER, 1, fighter)
    for routine in SETUP:
        cpu.call(routine)
    for address, size in ENTRY:
        at = address - 0x06000000
        cpu.high[at : at + size] = entry[at : at + size]
    tasks(cpu)  # the loading's last frame: its fade task takes its first step
    return cpu


class Wait(Exception):
    """A task gives up the rest of the frame (frames to sleep, or -1 to end)."""


def tasks(cpu: sh2.CPU) -> None:
    """Run every task that is due, in number order, after the main code."""
    main = (list(cpu.r), cpu.pr)
    for number in sorted(cpu.tasks):
        task = cpu.tasks[number]
        if task["sleep"] > 1:
            task["sleep"] -= 1
            continue
        cpu.r, cpu.pc, cpu.pr, cpu.task = task["r"], task["pc"], task["pr"], number
        try:
            cpu.go()
            del cpu.tasks[number]
        except Wait as wait:
            if wait.args[0] < 0:
                del cpu.tasks[number]
            else:  # the wait stub was entered by a call: resume at its return
                task.update(r=cpu.r, pc=cpu.pr, pr=cpu.pr, sleep=wait.args[0])
    cpu.r, cpu.pr, cpu.task = main[0], main[1], None


def timeline(path: Path) -> tuple[dict, dict, dict]:
    """A trace log's changes by frame: (phase, state, routine step), register
    shadow words {offset: value}, and the palette banks that changed."""
    modes: dict[int, tuple[int, int, int]] = {}
    words: dict[int, dict[int, int]] = {}
    banks: dict[int, set[int]] = {}
    for line in path.read_text().splitlines():
        frame, kind, *rest = line.split()
        if kind == "state":
            mode = bytes.fromhex(rest[0])
            modes[int(frame)] = (mode[4], mode[6], mode[8])
        elif kind == "vdp2":
            pairs = (item[1:].split("=") for item in rest if item != "all")
            words[int(frame)] = {int(k, 16): int(v, 16) for k, v in pairs}
        elif kind == "cram":
            banks[int(frame)] = {int(item, 16) for item in rest[1:]}
    return modes, words, banks


def clock(path: Path) -> tuple[list[int], list[int]]:
    """The frames the main loop passed and the scene code started on."""
    behind, passed, started, last = {}, [], [], (-1, -1)
    for line in path.read_text().splitlines():
        frame, *rest = line.split()
        if frame != "end":
            behind[int(frame)] = (int(rest[1]), int(rest[2]))
    for frame in range(int(rest[0]) + 1):
        now = behind.get(frame, last)
        if now[0] == last[0]:
            passed.append(frame)
        if now[1] == last[1]:
            started.append(frame)
        last = now
    return passed, started


def play(
    cpu: sh2.CPU,
    fighter: int,
    trace: tuple[dict, dict, dict],
    times: tuple[list[int], list[int]],
    keep: set[int],
) -> tuple[dict[int, bytes], list[int], list[str]]:
    """Run the routine frame by frame: memory after each frame of keep, the
    counts of frames the loop did not pass and the scene code waited, and
    every frame whose register shadow or changed palette banks differ from
    the trace."""
    changes, words, banks = trace
    passed, started = times
    (routine,) = struct.unpack(
        ">I", cpu.high[ROUTINES + 4 * fighter - 0x06000000 :][:4]
    )
    start = min(f for f, mode in changes.items() if mode[:2] == (1, 1))
    real: dict[int, int] = {}
    for frame in sorted(f for f in words if f < start):
        real.update(words[frame])
    step, due, waiting, out, wrong, idle = 0, start, None, {}, [], [0, 0]
    for frame in range(start, max(keep) + 1):
        before = bytes(cpu.high)
        want = step = changes.get(frame, (1, 1, step))[2]
        if frame in passed:
            if frame in started:
                if waiting:
                    raise sh2.Trap(f"frame {frame}: the scene code is still waiting")
                # This call ends on the last pass before the next call starts.
                later = bisect.bisect(started, frame)
                due = frame
                if later < len(started):
                    due = passed[bisect.bisect_left(passed, started[later]) - 1]
                done = max(f for f in changes if f <= due)
                # The text service is a stub: its "finished" flag is set in
                # the call that the trace shows leaving its step.
                left = changes[done][2] != cpu.read(MODE + 8, 2)
                cpu.write(TEXT_DONE, 2, 0xFFFF if left else 0)
                cpu.write(MODE + 0x19, 1, cpu.read(MODE + 0x19, 1) + 1)  # 0x0601E09C
                cpu.waits = due != frame
                try:
                    cpu.call(routine)
                except Wait:
                    waiting = (list(cpu.r), cpu.pr)
                if cpu.waits and not waiting:
                    raise sh2.Trap(f"frame {frame}: the scene code did not wait")
            elif waiting and frame == due:
                cpu.r, cpu.pc, cpu.waits = waiting[0], waiting[1], False
                cpu.go()
                waiting = None
            tasks(cpu)
            cpu.write(MODE + 0x18, 1, cpu.read(MODE + 0x18, 1) + 1)  # 0x0600EC90
        idle[0] += frame not in passed
        idle[1] += waiting is not None
        if not waiting and cpu.read(MODE + 8, 2) != want:
            raise sh2.Trap(
                f"frame {frame}: routine step {cpu.read(MODE + 8, 2)}, trace has {want}"
            )
        real.update(words.get(frame, {}))
        mine = {k: cpu.read(0x06000000 + compose.SHADOW + k, 2) for k in SHADOW_WORDS}
        bad = [
            f"+{k:02X}={mine[k]:04X}/{real.get(k, 0):04X}"
            for k in SHADOW_WORDS
            if mine[k] != real.get(k, 0)
        ]
        a = np.frombuffer(before, ">u2", 0x800, compose.CRAM).reshape(128, 16)
        b = np.frombuffer(cpu.high, ">u2", 0x800, compose.CRAM).reshape(128, 16)
        changed = set(np.nonzero((a != b).any(1))[0].tolist())
        if changed != banks.get(frame, set()):
            bad.append(f"banks {sorted(changed)}/{sorted(banks.get(frame, set()))}")
        if bad:
            wrong.append(f"{frame}: " + " ".join(bad))
        if frame in keep:
            out[frame] = bytes(cpu.high)
    return out, idle, wrong


def differences(mine: bytes, real: bytes) -> list[str]:
    """What differs between the interpreter's memory and a dump of the game."""
    out = []
    for offset in SHADOW_WORDS:
        at = compose.SHADOW + offset
        if mine[at : at + 2] != real[at : at + 2]:
            out.append(
                f"+{offset:02X}={mine[at : at + 2].hex()}/{real[at : at + 2].hex()}"
            )
    for n in range(compose.COUNT):
        at = compose.SLOTS + compose.SLOT * n
        a, b = mine[at : at + compose.SLOT], real[at : at + compose.SLOT]
        if (a[0] or b[0]) and (a[:0x20], a[0x7C:0x7E]) != (b[:0x20], b[0x7C:0x7E]):
            fields = [k for k in range(0x20) if a[k] != b[k]]
            out.append(f"slot{n}:{a[2]:02X}.{a[3]}/{b[2]:02X}.{b[3]}@{fields}")
    return out


def main() -> None:
    disc, traces, stills, out = (Path(sys.argv[k]) for k in (1, 2, 3, 5))
    only = {int(a, 16) for a in sys.argv[6:]}
    data = (disc / "ENDING.Z").read_bytes()
    program = (disc / "0.BIN").read_bytes()
    (out / "disc").mkdir(parents=True, exist_ok=True)
    with open(sys.argv[4], newline="") as stream:
        index = list(csv.DictReader(stream))
    rows = []
    for fighter in sorted(
        {int(row["ending"], 16) for row in index} - (only and set(range(64)) - only)
    ):
        mine = [row for row in index if int(row["ending"], 16) == fighter]
        pack = decode.Pack(disc, fighter)
        at = decode.LAYOUTS - decode.PROGRAM_BASE + 4 * fighter
        (block,) = struct.unpack(">I", program[at : at + 4])
        keep = {int(row["frame"]) - d for row in mine for d in (1, 2)}
        trace = timeline(traces / f"trace-{fighter:02X}.log")
        first = min(f for f, mode in trace[0].items() if mode[:2] == (1, 1))
        before = (traces / f"ram-{fighter:02X}-{first - 1:05}.bin").read_bytes()
        times = clock(traces / f"clock-{fighter:02X}.log")
        try:
            cpu = machine(disc, fighter, pack, before)
            snaps, idle, wrong = play(cpu, fighter, trace, times, keep)
            print(
                f"{fighter:02X}: {max(keep) + 1 - first} frames; loop did not pass:",
                f"{idle[0]}; scene code waiting: {idle[1]};",
                "differing from the trace:",
                len(wrong),
                flush=True,
            )
            (out / "disc" / f"frames-{fighter:02X}.txt").write_text(
                "\n".join(wrong) + "\n"
            )
        except sh2.Trap as trap:
            print(f"{fighter:02X}", trap, flush=True)
            snaps = {}
        for row in mine:
            frame = int(row["frame"]) - 2
            if frame + 1 not in snaps:
                rows.append([row["file"], "", "", "", "not reached"])
                continue
            left, top, wide, high = (
                int(row[k]) for k in ("left", "top", "width", "height")
            )
            still = np.asarray(Image.open(stills / row["file"]).convert("RGB"))
            rgb, *_ = compose.screen(pack, data, block, snaps[frame], snaps[frame + 1])
            same = (rgb[top - 8 : top - 8 + high, left : left + wide] == still).all(-1)
            Image.fromarray(rgb).save(out / "disc" / row["file"])
            state = differences(
                snaps[frame],
                (traces / f"ram-{fighter:02X}-{frame:05}.bin").read_bytes(),
            )
            late = (traces / f"ram-{fighter:02X}-{frame + 1:05}.bin").read_bytes()
            a = np.frombuffer(snaps[frame + 1], ">u2", 0x800, compose.CRAM).reshape(
                128, 16
            )
            b = np.frombuffer(late, ">u2", 0x800, compose.CRAM).reshape(128, 16)
            banks = " ".join(f"{k:02X}" for k in np.nonzero((a != b).any(1))[0])
            rows.append(
                [
                    row["file"],
                    round(100 * same.mean(), 1),
                    len(state),
                    banks,
                    " ".join(state),
                ]
            )
            print(*rows[-1][:3], banks[:60], rows[-1][4][:150], flush=True)
    with (out / "disc.csv").open("w", newline="") as stream:
        sheet = csv.writer(stream)
        sheet.writerow(
            ["file", "equal_pct", "state_differences", "banks_differ", "detail"]
        )
        sheet.writerows(rows)
    shares = [row[1] for row in rows]
    print(
        len(rows),
        "stills; equal 100%:",
        shares.count(100.0),
        "; not reached:",
        shares.count(""),
    )


if __name__ == "__main__":
    sh2.check()
    main()
