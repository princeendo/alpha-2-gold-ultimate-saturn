"""The tune of Linn's ending (EXP-0147), with a made-up recording only."""

from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

wavfile = pytest.importorskip("scipy.io.wavfile")
tune = import_module("research.experiments.EXP-0147.ending_tune")
story = import_module("research.experiments.EXP-0135.story")
Code = import_module("research.experiments.EXP-0130.kit").Code
BLOCK = 2048


def test_the_right_side_comes_first_in_whole_blocks(tmp_path: Path) -> None:
    wave = 8000 * np.sin(np.arange(48_000) * 0.05)
    samples = np.column_stack([wave, np.zeros(48_000)]).astype(np.int16)
    wavfile.write(tmp_path / "a.wav", 48_000, samples)
    data = tune.render(tmp_path / "a.wav")
    blocks = np.frombuffer(data, ">i2").reshape(-1, 2, BLOCK)
    assert len(blocks) == -(-32_000 // BLOCK)
    assert not blocks[:, 0].any()  # the left side was the loud one
    assert 7900 < blocks[1, 1].max() < 8100
    assert not blocks[-1, 1, 32_000 % BLOCK :].any()


def test_another_rate_is_refused(tmp_path: Path) -> None:
    wavfile.write(tmp_path / "a.wav", 44_100, np.zeros((100, 2), np.int16))
    with pytest.raises(ValueError, match="48 kHz"):
        tune.render(tmp_path / "a.wav")


def test_the_pictures_keep_time_with_the_tune() -> None:
    def times(change: int) -> list[int]:
        text, _, at = story.ending_text(0, change)
        words = np.frombuffer(text, ">u2")
        starts = np.frombuffer(text[at:], ">u4", 4) // 2
        ends = [*starts[1:], None]
        out = []
        for a, b in zip(starts, ends, strict=True):
            part = [int(w) for w in words[a:b]]
            stop = next(i for i, w in enumerate(part) if w >= 0x8000)
            out.append(sum(part[:stop]))
        return out

    stock = times(0)
    assert [a - b for a, b in zip(stock, times(20), strict=True)] == [20, 20, 20, 0]
    assert stock[:3] == [480, 420, 1170]


def test_only_the_cue_asked_for_is_renamed() -> None:
    a = Code(0x02700000)
    story.name_tune(a)
    a.flush()
    code = bytes(a.finish())
    assert bytes((0x88, tune.ASKED)) in code  # cmp/eq #n,r0
    assert bytes((0xE4, tune.CUE)) in code  # mov #n,r4
    assert f"S{tune.CUE:02X}0.MUS" == tune.NAME
