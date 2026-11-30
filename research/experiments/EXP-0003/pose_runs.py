"""Count consecutive displayed Zangief poses from a stock Mednafen recording."""

import argparse
import hashlib
import json
import subprocess
from itertools import groupby
from pathlib import Path

# These five exact RGB colors isolate P1's skin on the China stage.
SKIN = (
    bytes((224, 144, 96)),
    bytes((240, 192, 144)),
    bytes((240, 224, 192)),
    bytes((112, 32, 0)),
    bytes((144, 64, 32)),
)
COLORS = {rgb: index for index, rgb in enumerate(SKIN, start=1)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("start", type=float)
    parser.add_argument("frames", type=int)
    parser.add_argument("crop", help="FFmpeg crop in width:height:x:y order")
    args = parser.parse_args()
    width, height, _, _ = map(int, args.crop.split(":"))
    stride = width * height * 3
    frames = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            str(args.start),
            "-i",
            str(args.recording),
            "-an",
            "-frames:v",
            str(args.frames),
            "-vf",
            f"scale=352:240:flags=neighbor,crop={args.crop},format=rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    if len(frames) != args.frames * stride:
        raise ValueError(f"short decode: {len(frames) // stride}/{args.frames} frames")

    masks = (
        bytes(
            COLORS.get(frames[offset : offset + 3], 0)
            for offset in range(start, start + stride, 3)
        )
        for start in range(0, len(frames), stride)
    )
    position = 0
    for mask, run in groupby(masks):
        count = sum(1 for _ in run)
        print(
            json.dumps(
                {
                    "at": position,
                    "len": count,
                    "skin": len(mask) - mask.count(0),
                    "pose": hashlib.sha256(mask).hexdigest()[:12],
                }
            )
        )
        position += count


if __name__ == "__main__":
    main()
