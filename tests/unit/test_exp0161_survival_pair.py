"""Exercise the standalone Survival picker without a disc or emulator."""

from importlib import import_module

from tests.unit.test_exp0160_go_solo_integration import Live, make_full, mode

pair = import_module("research.experiments.EXP-0161.survival_pair")


def test_survival_rotation_only_writes_second():
    base = mode.SURV_CODE
    asm = mode.Code(base)
    pair.emit_pair(asm)
    asm.flush()
    code = asm.finish()
    for fight in range(18):
        for lead in range(21):
            mem = {
                mode.G + mode.SURV_MATCH: 0,
                mode.G + mode.SURV_MATCH + 1: fight,
                mode.P2 + mode.FIGHTER: lead,
                mode.SOLO_SECOND: 255,
            }
            cpu = Live(code, base, mem.copy())
            cpu.pr = 0x06000000
            assert cpu.run(base, limit=20) == cpu.pr == 0x06000000
            mem[mode.SOLO_SECOND] = (fight + (fight == lead)) % 18
            assert cpu.bytes_at == mem


def test_go_solo_survival_dispatch():
    resident, labels, payload, _, _ = make_full()
    mem = {mode.SURV_STATE + 10: 2}
    cpu = Live(payload, mode.SURV_CODE, mem)
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(mode.SURV_SLOTS["action"], limit=300) == mode.SURV_ACTION_SPAWN
    assert cpu.read(mode.G + mode.SURVIVAL, 1) == mode.SURV_SOLO
    assert cpu.read(mode.G + mode.FLAG, 1) == 0
    assert cpu.bytes(mode.SURV_STATE, 12) == bytes(12)

    for hook, target in (
        ("fighters", mode.SURV_PAIR),
        ("art", mode.LOAD_ART),
        ("stage", mode.SURV_SLOTS["stage"]),
        ("surv_rank", mode.SURV_SLOTS["rank"]),
    ):
        cpu = Live(resident, mode.CAVE, {mode.G + mode.SURVIVAL: mode.SURV_SOLO})
        cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
        assert cpu.run(labels[hook], limit=100) == target
