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


def test_after_restart_finds_the_last_counter_drop() -> None:
    trace = "\n".join(
        f"GOLD_SCSP_KEYON sample={s} slot=0 bytes=10" for s in (5, 9, 2, 7, 1, 4)
    )
    events = verify.keyon_events("noise\n" + trace)
    assert [e["sample"] for e in events] == ["5", "9", "2", "7", "1", "4"]
    assert verify.after_restart(events) == 4
    assert verify.after_restart(events[:2]) == 0


def test_keyon_pcm_reads_bank_bytes_at_the_traced_pitch() -> None:
    words = [0x0010] + [0] * 7 + [(0xF << 11) | 0x200] + [0] * 7  # 8-bit, OCT -1
    event = {"regs": "".join(f"{w:04x}" for w in words), "bytes": "3"}
    pcm, hertz = verify.keyon_pcm(event, "A.SET+0x2", {"A.SET": b"\0\0\x01\xff\x7f\0"})
    assert pcm.tolist() == [1, -1, 127]
    assert hertz == pytest.approx(44100 / 2 * 1.5)


def test_counter_offset_recovers_a_shift_and_rejects_noise() -> None:
    rng = np.random.default_rng(321)
    rate = verify.RATE
    shift = 21.125
    mono = rng.normal(scale=1.0, size=60 * rate)
    references = []
    for at in (3.0, 9.5, 17.25, 24.0):
        reference = rng.normal(size=rate // 4)
        start = round((at + shift) * rate)
        mono[start : start + len(reference)] += reference
        references.append((at, reference))
    offset, score, other = verify.counter_offset(mono, references)
    assert offset == pytest.approx(shift, abs=1 / rate)
    assert score - other >= verify.OFFSET_MARGIN
    unrelated = [(at, rng.normal(size=rate // 4)) for at, _ in references]
    _, score, other = verify.counter_offset(mono, unrelated)
    assert score - other < verify.OFFSET_MARGIN
