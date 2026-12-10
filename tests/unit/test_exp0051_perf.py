from importlib import import_module

pc = import_module("research.experiments.EXP-0051.perf_compare")
pl = import_module("research.experiments.EXP-0051.perf_leg")


def rows(timers: list[int], walked: list[int]) -> list[dict[str, str]]:
    return [
        {"rel": str(n), "timer": str(t), "walked": str(w)}
        for n, (t, w) in enumerate(zip(timers, walked, strict=True))
    ]


def test_steps_and_peak() -> None:
    r = rows([99, 99, 98, 98, 97], [20, 31, 25, 31, 10])
    assert pc.steps(r) == [2, 4]
    assert pc.peak(r) == (31, 1)


def test_differ_counts_and_first() -> None:
    a = rows([99, 98, 97], [1, 2, 3])
    b = rows([99, 97, 96], [1, 2, 3])
    assert pc.differ(a, b, "timer") == (2, 1)
    assert pc.differ(a, b, "walked") == (0, None)


def test_script_mirrors_p2_half_a_cycle_later() -> None:
    assert pl.held(0, False) == {"right"}
    assert pl.held(pl.CYCLE // 2, True) == {"2left"}
    assert pl.held(42, False) == {"right", "b"}
    assert pl.held(42 + pl.CYCLE // 2, True) == {"2left", "2b"}
