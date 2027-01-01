"""Exercise the standalone Survival picker without a disc or emulator."""

from importlib import import_module

from tests.unit.test_exp0160_go_solo_integration import Live, mode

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
