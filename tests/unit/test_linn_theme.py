"""Linn's theme, recorded by the player's MAME and cut for the Saturn (LIN-024)."""

import array
import hashlib
import itertools
import math
import random
import subprocess
import sys
import wave
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from tools.linn_addon import theme

CUT = "e4acd4aaa542042616a9b534abff86ba958270cadd9cc6c17bcac68b1f5ff8f3"
SOUND = theme.Tune(onset=100, intro=2, body=5, period=7_690)


def made_up() -> tuple[list[int], list[int]]:
    """Two different sides that repeat after the period, with loud places"""
    made = random.Random(5)
    out = []
    for side in range(2):
        parts = [(made.uniform(0.01, 0.4), made.uniform(200, 3000)) for _ in range(5)]
        wave_ = [
            sum(level * math.sin(f * n + side) for f, level in parts)
            * (3 if n % 3000 < 200 else 1)
            for n in range(SOUND.period)
        ]
        once = [max(-32768, min(32767, round(v))) for v in wave_]
        out.append((once * 3)[:14_000])
    return out[0], out[1]


def channels(data: bytes) -> list[list[int]]:
    """[first channel, second channel] of a .MUS"""
    words = array.array("h", data)
    if sys.byteorder == "little":
        words.byteswap()
    out: list[list[int]] = [[], []]
    for at in range(0, len(words), theme.BLOCK):
        out[at // theme.BLOCK % 2] += words[at : at + theme.BLOCK]
    return out


def test_the_sizes_order_and_ceiling() -> None:
    left, right = made_up()
    intro, body = theme.render(left, right, SOUND)
    assert (len(intro), len(body)) == (2 * 8192, 5 * 8192)
    for data in (intro, body):
        assert max(abs(v) for side in channels(data) for v in side) <= theme.CEILING + 1
    assert theme.render(left, [0] * len(left), SOUND)[0][:4096] == bytes(4096)
    assert theme.render([0] * len(left), right, SOUND)[0][4096:8192] == bytes(4096)


def test_a_slow_sine_comes_out_at_its_time_and_level() -> None:
    """440 Hz, 20 dB under the ceiling"""
    turn = 2 * math.pi * 440
    source = [round(1000 * math.sin(turn * n / theme.RATE)) for n in range(14_000)]
    intro, _ = theme.render(source, source, SOUND)
    gain = theme.GAIN / (1 << theme.GAIN_BITS)
    for n, value in enumerate(channels(intro)[0]):
        at = SOUND.onset / theme.RATE + n / 32_000
        assert abs(value - 1000 * gain * math.sin(turn * at)) < 4


def test_the_loop_ends_where_it_starts() -> None:
    left, right = made_up()
    intro, body = theme.render(left, right, SOUND)
    for one, two in zip(channels(intro), channels(body), strict=True):
        steps = [abs(a - b) for a, b in itertools.pairwise(two)]
        assert abs(one[-1] - two[-1]) <= max(40, abs(one[-1]) // 50)
        assert abs(two[0] - two[-1]) <= max(steps)


def test_the_cut_is_the_same_on_each_system() -> None:
    assert digest() == CUT


def digest() -> str:
    return hashlib.sha256(b"".join(theme.render(*made_up(), SOUND))).hexdigest()


@pytest.mark.parametrize("seed", range(3))
def test_a_last_bit_in_math_changes_nothing(
    monkeypatch: pytest.MonkeyPatch, seed: int
) -> None:
    before, source, rng = digest(), made_up(), random.Random(seed)

    def nudged(name: str) -> Callable[[float], float]:
        real = getattr(math, name)

        def call(value: float) -> float:
            found: float = real(value)
            way = rng.choice((-math.inf, 0, math.inf))
            return math.nextafter(found, way) if way else found

        return call

    fake = {name: nudged(name) for name in ("sin", "cos")}
    monkeypatch.setattr(theme, "math", SimpleNamespace(**{**vars(math), **fake}))
    theme.weights.cache_clear()
    found = hashlib.sha256(b"".join(theme.render(*source, SOUND))).hexdigest()
    theme.weights.cache_clear()
    assert found == before


def recording(path: Path, rate: int = theme.RATE) -> Path:
    with wave.open(str(path), "wb") as file:
        file.setparams((2, 2, rate, 0, "NONE", ""))
        file.writeframes(bytes(4000))
    return path


def test_another_recording_is_refused(tmp_path: Path) -> None:
    path = recording(tmp_path / "theme.wav")
    found = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(theme.ThemeError, match=found):
        theme.cut(path)


def program_at(folder: Path) -> Path:
    path = folder / "mame.exe"
    path.write_bytes(b"")
    path.chmod(0o755)
    return path


def mame(monkeypatch: pytest.MonkeyPatch, version: str, does: Any) -> list[list[str]]:
    """A MAME that says it is ``version`` and then does something in its folder"""
    calls: list[list[str]] = []

    def run(command: list[str], **options: Any) -> Any:
        calls.append(command)
        if "-version" in command:
            return SimpleNamespace(returncode=0, stdout=version)
        returncode, text = does(Path(options["cwd"]))
        return SimpleNamespace(returncode=returncode, stdout=text)

    monkeypatch.setattr(subprocess, "run", run)
    return calls


def test_it_runs_mame_with_the_players_set(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    there = []

    def does(folder: Path) -> tuple[int, str]:
        there.append((folder / "roms/avsp.zip").read_bytes())
        assert "0x61801f" in (folder / "theme.lua").read_text()
        recording(folder / "theme.wav")
        return 0, ""

    calls = mame(monkeypatch, "0.289 (mame0289)\n", does)
    monkeypatch.setattr(theme, "cut", lambda path: (path.read_bytes(), b"body"))
    program, own = program_at(tmp_path), tmp_path / "my set.zip"
    own.write_bytes(b"set")
    intro, body = theme.record(str(program), own)
    assert intro[:4] == b"RIFF" and body == b"body" and there == [b"set"]
    options = calls[1]
    assert options[0] == str(program)
    assert options[options.index("-samplerate") + 1] == str(theme.RATE)
    assert str(tmp_path) in options[options.index("-rompath") + 1]


@pytest.mark.parametrize(
    "version, does, words",
    (
        ("0.290 (mame0290)", None, r"0\.290.*0\.289"),
        ("", None, r"0\.289"),
        ("0.289", lambda _: (2, "dl-1425.bin NOT FOUND\n"), r"qsound_hle\.zip"),
        ("0.289", lambda _: (1, "a\nb: last line\n"), "b: last line"),
        ("0.289", lambda _: (0, ""), "no recording"),
    ),
)
def test_a_mame_that_does_not_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, version: str, does: Any, words: str
) -> None:
    mame(monkeypatch, version, does)
    (tmp_path / "avsp.zip").write_bytes(b"")
    with pytest.raises(theme.ThemeError, match=words):
        theme.record(str(program_at(tmp_path)), tmp_path / "avsp.zip")


def test_no_mame_there(tmp_path: Path) -> None:
    (tmp_path / "avsp.zip").write_bytes(b"")
    with pytest.raises(theme.ThemeError, match="none"):
        theme.record(str(tmp_path / "none"), tmp_path / "avsp.zip")
