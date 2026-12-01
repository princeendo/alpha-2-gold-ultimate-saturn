"""Measure displayed Zangief jab poses, round timer steps, and the Rose block."""

import argparse
import hashlib
import subprocess
from itertools import groupby
from pathlib import Path

import numpy as np

WIDTH = 352
HEIGHT = 240
REFRESH = 60000 / 1001
SKIN = (0xE09060, 0xF0C090, 0xF0E0C0, 0x702000, 0x904020)
TIMER_COLORS = (0xF0D010, 0xF0F070)
JABS = (8.3, 10.3, 12.3)


def read_frames(movie: Path, pose_width: int):
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(movie),
        "-an",
        "-vf",
        f"scale={WIDTH}:{HEIGHT}:flags=neighbor,format=rgb24",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-",
    ]
    frame_bytes = WIDTH * HEIGHT * 3
    poses, timers, blocks = [], [], []
    with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
        assert process.stdout is not None
        while raw := process.stdout.read(frame_bytes):
            rgb = np.frombuffer(raw, dtype=np.uint8).reshape(HEIGHT, WIDTH, 3)
            r, g, b = np.moveaxis(rgb, 2, 0).astype(np.uint32)
            colors = (r << 16) | (g << 8) | b
            left = colors[70:222, :pose_width]
            skin = np.zeros(left.shape, dtype=np.uint8)
            for index, shade in enumerate(SKIN, 1):
                skin[left == shade] = index
            ys, xs = skin.nonzero()
            if xs.size:
                skin = skin[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
            poses.append(
                hashlib.sha256(str(skin.shape).encode() + skin.tobytes()).digest()
            )
            clock = colors[11:31, 160:193]
            timers.append(np.isin(clock, TIMER_COLORS).tobytes())
            right = colors[88:224, 176:]
            blocks.append(np.count_nonzero(right == 0xC09020) >= 4000)
        if process.wait():
            raise subprocess.CalledProcessError(process.returncode, command)
    return poses, timers, blocks


def count_runs(values):
    start = 0
    for value, run in groupby(values):
        count = sum(1 for _ in run)
        yield start, count, value
        start += count


def measure(movie: Path, pose_width: int) -> None:
    poses, timers, blocks = read_frames(movie, pose_width)
    lo, hi = round(3.6 * REFRESH), round(4.95 * REFRESH)
    idle = set(poses[lo:hi])
    print(f"{movie.parent.name}: {len(poses)} refreshes, {len(idle)} idle poses")
    if len(idle) != 8:
        raise ValueError("expected a complete uncontaminated standing idle cycle")

    for number, seconds in enumerate(JABS, 1):
        expected = round(seconds * REFRESH)
        begin, end = expected - 42, expected + 42
        runs = list(count_runs(poses[begin:end]))
        attack = [(at, length, pose) for at, length, pose in runs if pose not in idle]
        if (
            not attack
            or attack[0][0] == 0
            or attack[-1][0] + attack[-1][1] == end - begin
        ):
            raise ValueError(f"could not bracket jab {number} by standing idle")
        offsets = [at for at, _, _ in attack]
        holds = [length for _, length, _ in attack]
        if any(
            a + n != b for a, n, b in zip(offsets, holds, offsets[1:], strict=False)
        ):
            raise ValueError(f"jab {number} contains an intervening idle pose")
        print(
            f"  jab {number}: {len({pose for _, _, pose in attack})} poses, "
            f"{sum(holds)} refreshes at frame {begin + offsets[0]}, holds {holds}"
        )

    pace = list(count_runs(timers[round(2.35 * REFRESH) : round(13.10 * REFRESH)]))
    full_steps = [length for _, length, _ in pace[1:-1] if length >= 45]
    print(f"  full timer steps: {full_steps}")
    print(f"  block detection: {sum(blocks)} frames")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("--pose-width", type=int, default=205)
    args = parser.parse_args()
    measure(args.movie, args.pose_width)


if __name__ == "__main__":
    main()
