"""DRA-035 prototype. Emit into a separate Survival path after stock lead selection."""

from importlib import import_module

mode = import_module("research.experiments.EXP-0093.dramatic")


def emit_pair(a: mode.Code) -> None:
    """For stock fights 0..17, rotate through IDs 0..17. Clobbers r0-r2."""
    a.const(mode.G + mode.SURV_MATCH, 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.const(mode.P2 + mode.FIGHTER, 1)
    a.mov_b_load(1, 2)
    a.cmp_eq(0, 2)
    a.branch("bf", "survival_store_second")
    a.add_imm(1, 0)
    a.op(0x8812)  # cmp/eq #18,r0
    a.branch("bf", "survival_store_second")
    a.mov_imm(0, 0)
    a.label("survival_store_second")
    a.const(mode.SOLO_SECOND, 1)
    a.mov_b_store(0, 1)
    a.rts()
    a.nop()
