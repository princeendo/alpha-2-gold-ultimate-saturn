"""Linn's theme: the music of the arcade's first stage, from the player's MAME
(LIN-024).

MAME records at the sound chip's own rate. It then has nothing to resample, and the
recording is the same file on each system; at 48 kHz it is not (EXP-0171). All the rest
is in whole numbers, for the same reason.
"""

from __future__ import annotations

import array
import hashlib
import math
import os
import pkgutil
import shutil
import subprocess
import sys
import tempfile
import wave
from collections.abc import Sequence
from functools import cache
from operator import mul
from pathlib import Path
from typing import NamedTuple

VERSION = "0.289"
RATE, SECONDS = 24_038, 140
WAV_HASH = "b65abc9a395ca75330200e64dd69c97a4ba2b2e3435e0c01bf72e79dc1a2803f"
NAMES = "S3F0.MUS", "S3F1.MUS"  # the part before the loop, and the loop

BLOCK = 2048  # samples of one side
STEP = 12_019, 16_000  # RATE over the Saturn's 32 kHz
PHASES, TAPS, BITS = 1 << 15, 32, 24
GAIN_BITS = 16
GAIN = 192_300  # 9.35 dB: as loud as the theme of EXP-0133 (BS.1770)
CEILING = 32_391  # -0.1 dBFS
HOLD = 64  # samples that a peak is turned down for, on either side of it
BLEND = 320  # samples of the loop's end that lead into its start


class Tune(NamedTuple):
    onset: int  # samples of the recording
    intro: int  # blocks
    body: int  # blocks
    period: int  # samples of the recording, that the loop's blocks are made from


TUNE = Tune(242_200, 297, 1_652, 2_541_105)


class ThemeError(ValueError):
    """There is no theme, and why."""


@cache
def weights(phase: int) -> list[int]:
    """A Hann-windowed sinc, as far between two samples as ``phase`` says"""
    out = []
    for tap in range(TAPS):
        x = tap - TAPS // 2 + 1 - phase / PHASES
        angle = math.pi * x
        sinc = math.sin(angle) / angle if x else 1.0
        window = (1 + math.cos(2 * angle / TAPS)) / 2
        out.append(round(sinc * window * (1 << BITS)))
    return out


def resample(
    side: Sequence[int], start: int, step: int, unit: int, count: int
) -> list[int]:
    """``count`` values ``step / unit`` samples apart, with the gain.

    Each is 1 << (BITS + GAIN_BITS) times too large."""
    out = []
    first = TAPS // 2 - 1
    for at in range(start, start + count * step, step):
        place, phase = divmod((at * PHASES + unit // 2) // unit, PHASES)
        place -= first
        out.append(GAIN * sum(map(mul, weights(phase), side[place : place + TAPS])))
    return out


def limit(sides: list[list[int]], loop: bool) -> bytes:
    """Peaks turned down to CEILING, both sides alike, as EXP-0006's ``limit``"""
    shift = BITS + GAIN_BITS
    most, one = CEILING << shift, 1 << BITS
    count = len(sides[0])

    def near(at: int) -> list[int]:
        places = range(at - HOLD, at + HOLD + 1)
        if loop:
            return [n % count for n in places]
        return [n for n in places if 0 <= n < count]

    held: dict[int, int] = {}
    for at, (a, b) in enumerate(zip(*sides, strict=True)):
        peak = max(a, -a, b, -b)
        if peak > most:
            gain = most * one // peak
            for n in near(at):
                held[n] = min(gain, held.get(n, one))
    span = 2 * HOLD + 2
    hann = [
        round((1 - math.cos(2 * math.pi * n / span)) / 2 * one) for n in range(1, span)
    ]
    total = sum(hann)
    for at in {n for place in held for n in near(place)}:
        around = range(at - HOLD, at + HOLD + 1)
        places = (n % count if loop else min(max(n, 0), count - 1) for n in around)
        gain = sum(w * held.get(n, one) for w, n in zip(hann, places, strict=True))
        for side in sides:
            side[at] = side[at] * gain // (total * one)
    half = 1 << (shift - 1)
    words = [array.array("h", [(v + half) >> shift for v in side]) for side in sides]
    out = bytearray()
    for side_words in words:
        if sys.byteorder == "little":
            side_words.byteswap()
    for at in range(0, count, BLOCK):
        for side_words in words:
            out += side_words[at : at + BLOCK].tobytes()
    return bytes(out)


def render(
    left: Sequence[int], right: Sequence[int], tune: Tune
) -> tuple[bytes, bytes]:
    """(the part before the loop, the loop). A file's first side is the right one."""
    step, unit = STEP
    count, length = tune.intro * BLOCK, tune.body * BLOCK
    intro, body = [], []
    for side in (right, left):
        one = resample(side, tune.onset * unit, step, unit, count)
        # in 1 / (unit * length) of a sample, which both steps are whole numbers of
        split = (tune.onset * unit + count * step) * length
        two = resample(side, split, tune.period * unit, unit * length, length)
        for n in range(BLEND):
            part = round((1 - math.cos(math.pi * n / (BLEND - 1))) / 2 * (1 << BITS))
            at = n - BLEND
            two[at] += (one[at] - two[at]) * part >> BITS
        intro.append(one)
        body.append(two)
    return limit(intro, False), limit(body, True)


def cut(wav: Path) -> tuple[bytes, bytes]:
    """The two files of NAMES from MAME's recording"""
    found = hashlib.sha256(wav.read_bytes()).hexdigest()
    if found != WAV_HASH:
        raise ThemeError(
            f"MAME {VERSION} made another recording than it should (SHA-256 {found}):"
            " please report this. The disc can be made without --mame."
        )
    with wave.open(str(wav), "rb") as file:
        words = array.array("h", file.readframes(file.getnframes()))
    if sys.byteorder == "big":
        words.byteswap()
    return render(words[::2], words[1::2], TUNE)


def record(mame: str, arcade: Path) -> tuple[bytes, bytes]:
    """Run the player's MAME, silent and with no window, and cut what it records."""
    program = shutil.which(mame)
    if program is None:
        raise ThemeError(f"{mame} is not a program. Give the path of MAME {VERSION}.")
    program = os.path.abspath(program)
    quiet = {"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"}
    quiet |= {"SDL_MAC_BACKGROUND_APP": "1"}

    def run(folder: Path, *options: str) -> tuple[int, str]:
        done = subprocess.run(
            [program, *options],
            cwd=folder,
            env=os.environ | quiet,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        )
        return done.returncode, done.stdout

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as name:
        folder = Path(name)
        _, text = run(folder, "-version")
        version = text.split()[0] if text.strip() else "another program"
        if version != VERSION:
            raise ThemeError(f"{program} is {version}, and MAME {VERSION} is needed.")
        (folder / "roms").mkdir()
        shutil.copyfile(arcade, folder / "roms/avsp.zip")
        script = pkgutil.get_data("tools.linn_addon", "theme.lua")
        assert script
        (folder / "theme.lua").write_bytes(script)
        wav = folder / "theme.wav"
        nothing = ("video", "sound", "keyboardprovider", "mouseprovider")
        code, text = run(
            folder,
            "avsp",
            *("-noreadconfig", "-nowriteconfig", "-nothrottle"),
            *(word for option in nothing for word in (f"-{option}", "none")),
            *("-joystickprovider", "none"),
            *("-samplerate", str(RATE), "-seconds_to_run", str(SECONDS)),
            *("-rompath", f"{folder / 'roms'};{arcade.absolute().parent}"),
            *("-homepath", name, "-cfg_directory", name, "-nvram_directory", name),
            *("-snapshot_directory", name, "-autoboot_delay", "0"),
            *("-autoboot_script", str(folder / "theme.lua"), "-wavwrite", str(wav)),
        )
        if code and "dl-1425.bin" in text:
            raise ThemeError(
                f"MAME also needs its sound file: put qsound_hle.zip beside {arcade}."
            )
        if code or not wav.is_file():
            last = text.strip().splitlines()[-1:] or ["it made no recording"]
            raise ThemeError(f"MAME did not record the theme: {last[0]}")
        return cut(wav)
