"""Synthetic checks for the EXP-0032 capture verifier.

Needs NumPy and SciPy; run with
``./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest``.
"""

from importlib import import_module

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
verify = import_module("research.experiments.EXP-0032.verify_capture")

LOG = """\
  read 0604F3C4 00 0d
  read 06062AD8 53 30 45 30 2e 4d 55 53 00 00 00 00 00 00 00 00
  read 06062AEC 53 30 45 31 2e 4d 55 53 00 00 00 00 00 00 00 00
  event 5290 0601F8F2 R4 060C5EE4 R5 0000000E
hit 16664 0601F8F2 R4 060C5EE4 R5 00000003 PR 0601F8D2
state 1 {'frame': 16700, 'main': (1, 2, 2, 1)}
music 1e 02 stage 0002 names S030.MUS S031.MUS
"""


def test_parse_fights_reads_first_and_later_fights() -> None:
    fights = verify.parse_fights(LOG)
    assert [(f["frame"], f["cue"], f["stage"], f["names"]) for f in fights] == [
        (5290, 0x0E, 0x0D, ["S0E0.MUS", "S0E1.MUS"]),
        (16664, 0x03, 0x02, ["S030.MUS", "S031.MUS"]),
    ]
    assert max(verify.frames_in(LOG)) == 16700


def test_playback_plays_intro_then_loops_body() -> None:
    intro = np.full((3, 2), 1.0)
    body = np.arange(0, 10, 2.0).repeat(2).reshape(5, 2)
    rate = verify.RATE
    out = verify.playback((intro, body), 13 / rate)
    assert out[:, 0].tolist() == [1, 1, 1, 0, 2, 4, 6, 8, 0, 2, 4, 6, 8]


def test_identify_ranks_the_playing_pair_first() -> None:
    rng = np.random.default_rng(32)
    rate = verify.RATE
    pairs = {
        key: (rng.normal(size=(rate, 2)), rng.normal(size=(15 * rate, 2)))
        for key in ("06", "3C", "0B=14")
    }
    request, onset = 2.0, 0.3
    audio = rng.normal(scale=0.5, size=(25 * rate, 2))
    start = round((request + onset) * rate)
    audio[start : start + 12 * rate] += verify.playback(pairs["3C"], 12)
    results = verify.identify(audio, pairs, request)
    assert results[0][1] == "3C"
    assert results[0][2] - request == pytest.approx(onset, abs=1 / rate)
    assert results[0][0] - results[1][0] > 0.5
