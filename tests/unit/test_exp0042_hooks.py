"""Synthetic execution of the EXP-0042 demo lookups, guard and 0.BIN hooks."""

from importlib import import_module
from pathlib import Path

import pytest

# build_demo imports the Night Warriors Deluxe assembler at module load.
NWD_ASM = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD_ASM.exists():
    pytest.skip(
        f"needs the sibling Night Warriors Deluxe repo ({NWD_ASM} not found)",
        allow_module_level=True,
    )

from tests.unit.sh2_cpu import Cpu, poke  # noqa: E402

c = import_module("research.experiments.EXP-0042.constants")
dd = import_module("research.experiments.EXP-0042.demo_data")
build = import_module("research.experiments.EXP-0042.build_demo")
clear = import_module("research.experiments.EXP-0026.build_clear")
arcade = import_module("research.experiments.EXP-0025.build_arcade")

DEMO = dd.DemoAddresses(
    layout=0x06071000,
    frames=0x06071236,
    box_offset=-0x0154,  # Negative, so the s16 load must sign-extend.
    records=0x06071400,
    speakers=0x06071414,
    rival_records=0x06071500,
    rival_speakers=0x06071514,
)
STOCK_IDS = range(c.CAMMY)
LOADER_RETURN = c.LOADER_HOOK + 8  # PR after the hook's jsr.
PORTRAIT_RETURN = c.PORTRAIT_HOOK + 4
SLOT = 0x0604F584  # r14 at the loader hook; the ID byte is at +0xA2.
CAMMY_NAME = f"{c.CAMMY_PACK}\0".encode()


def name(fighter: int) -> int:
    return 0x06042200 + 12 * fighter


def xfer(fighter: int) -> int:
    return 0x06045500 + 0x20 * fighter


def layout(fighter: int) -> int:
    # Distinct from DEMO.layout, so Cammy's layout never passes for a stock ID.
    return 0x06072000 + 0x64 * fighter


def offset(fighter: int) -> int:
    """Table 5 value; odd IDs negative so sign extension is visible."""
    return (-1) ** fighter * (0x70 + 2 * fighter)


def frame(fighter: int, k: int) -> int:
    return (-1) ** k * (0x1C * k + fighter)


CAMMY_FRAMES = (0x0100, -0x0042, 0x7FFE, -0x8000)


def memory() -> dict[int, int]:
    """Stock tables for IDs 00..1D only, plus 1E's four halfwords at
    DEMO.frames. Nothing else is mapped, so a lookup that read slot state
    or a stock entry for 1E would fail."""
    mem: dict[int, int] = {}
    for fighter in STOCK_IDS:
        poke(mem, c.NAMES + 4 * fighter, name(fighter).to_bytes(4, "big"))
        poke(mem, c.XFERS + 4 * fighter, xfer(fighter).to_bytes(4, "big"))
        poke(mem, c.LAYOUTS + 4 * fighter, layout(fighter).to_bytes(4, "big"))
        value = offset(fighter).to_bytes(2, "big", signed=True)
        poke(mem, c.OFFSETS + 2 * fighter, value)
        for k in range(4):
            value = frame(fighter, k).to_bytes(2, "big", signed=True)
            poke(mem, c.FRAMES + 8 * fighter + 2 * k, value)
    for k, value in enumerate(CAMMY_FRAMES):
        poke(mem, DEMO.frames + 2 * k, value.to_bytes(2, "big", signed=True))
    return mem


def cave_cpu() -> tuple[Cpu, dict[str, int]]:
    code, address, _, _ = build.assemble_cave(DEMO)
    cpu = Cpu(code, address, memory())
    cpu.r = [0xC0DE0000 + i for i in range(16)]
    cpu.pr = 0x0600FFF0
    return cpu, build.cave_assembler(DEMO).labels


def changed(cpu: Cpu, before: list[int]) -> set[int]:
    return {i for i in range(16) if cpu.r[i] != before[i]}


def u32(value: int) -> int:
    return value & 0xFFFFFFFF


@pytest.mark.parametrize("fighter", STOCK_IDS)
def test_stock_ids_load_their_own_pack(fighter: int) -> None:
    cpu, labels = cave_cpu()
    cpu.r[5], cpu.pr = fighter, LOADER_RETURN
    before = list(cpu.r)
    assert cpu.run(labels["pack_lookup"]) == LOADER_RETURN
    assert (cpu.r[4], cpu.r[5]) == (name(fighter), xfer(fighter))
    assert changed(cpu, before) <= {0, 4, 5}
    assert cpu.stores == {}


def test_cammy_loads_bdmus1e() -> None:
    cpu, labels = cave_cpu()
    cpu.r[5], cpu.pr = c.CAMMY, LOADER_RETURN
    before = list(cpu.r)
    assert cpu.run(labels["pack_lookup"]) == LOADER_RETURN
    assert cpu.r[5] == c.CAMMY_XFER
    assert cpu.r[4] % 4 == 0  # Like the stock names.
    string = cpu.r[4] - cpu.base
    assert cpu.code[string : string + len(CAMMY_NAME)] == CAMMY_NAME
    assert changed(cpu, before) <= {0, 4, 5}


@pytest.mark.parametrize("fighter", [*STOCK_IDS, c.CAMMY])
def test_portrait_lookup(fighter: int) -> None:
    cpu, labels = cave_cpu()
    cpu.r[2], cpu.pr = 4 * fighter, PORTRAIT_RETURN
    before = list(cpu.r)
    assert cpu.run(labels["portrait_lookup"]) == PORTRAIT_RETURN
    expected = DEMO.layout if fighter == c.CAMMY else layout(fighter)
    assert cpu.r[1] == expected
    assert changed(cpu, before) <= {0, 1}
    assert cpu.stores == {}


SCENE_CASES = [*((f, c.FINAL_RETURN) for f in STOCK_IDS), (c.CAMMY, c.RIVAL_RETURN)]


@pytest.mark.parametrize(("fighter", "pr"), SCENE_CASES)
def test_scene_stock_ids_and_rival_reach_base_map(fighter: int, pr: int) -> None:
    cpu, labels = cave_cpu()
    cpu.r[4], cpu.pr = fighter, pr
    before = list(cpu.r)
    assert cpu.run(labels["cammy_scene"]) == c.BASE_MAP
    assert (cpu.r[4], cpu.pr, cpu.stores) == (fighter, pr, {})
    assert changed(cpu, before) <= {0, 1, 2}


def test_scene_cammy_final() -> None:
    cpu, labels = cave_cpu()
    cpu.r[4], cpu.pr = c.CAMMY, c.FINAL_RETURN
    before = list(cpu.r)
    assert cpu.run(labels["cammy_scene"]) == c.FINAL_RESUME
    assert cpu.stores == {c.RECORD_PTR: DEMO.records, c.SPEAKER_PTR: DEMO.speakers}
    assert (cpu.r[4], cpu.pr) == (c.CAMMY, c.FINAL_RETURN)
    assert changed(cpu, before) <= {0, 1, 2}


@pytest.mark.parametrize("fighter", [*STOCK_IDS, c.CAMMY])
def test_box_lookup(fighter: int) -> None:
    cpu, labels = cave_cpu()
    cpu.r[0], cpu.r[2] = labels["box_lookup"], 2 * fighter
    before = list(cpu.r)
    assert cpu.run(labels["box_lookup"]) == c.BOX_RETURN
    expected = DEMO.box_offset if fighter == c.CAMMY else offset(fighter)
    assert cpu.r[3] == u32(expected)
    assert changed(cpu, before) <= {0, 2, 3}
    assert cpu.stores == {}


@pytest.mark.parametrize("fighter", [0x00, 0x09, 0x1D, c.CAMMY])
@pytest.mark.parametrize("k", range(4))
def test_frames_lookup(fighter: int, k: int) -> None:
    cpu, labels = cave_cpu()
    cpu.r[0], cpu.r[1] = 2 * (4 * fighter + k), labels["frames_lookup"]
    before = list(cpu.r)
    assert cpu.run(labels["frames_lookup"]) == c.FRAMES_RETURN
    expected = CAMMY_FRAMES[k] if fighter == c.CAMMY else frame(fighter, k)
    assert cpu.r[0] == u32(expected)
    assert changed(cpu, before) <= {0, 1, 5}
    assert cpu.stores == {}


@pytest.mark.parametrize("fighter", [*STOCK_IDS, c.CAMMY])
def test_guard(fighter: int) -> None:
    cpu = Cpu(build.GUARD_CODE, clear.DEMO_GUARD)
    cpu.r = [0xC0DE0000 + i for i in range(16)]
    cpu.r[4], cpu.pr = fighter, 0x0601EBEE
    before = list(cpu.r)
    exit_pc = cpu.run(clear.DEMO_GUARD)
    if fighter == c.CAMMY:
        assert (exit_pc, cpu.r[0]) == (0x0601EBEE, c.FINAL_INDEX)
    else:
        assert (exit_pc, cpu.r[4], cpu.pr) == (c.BASE_MAP, fighter, 0x0601EBEE)
    assert changed(cpu, before) <= {0}
    assert cpu.stores == {}


def test_fits() -> None:
    code, address, code2, address2 = build.assemble_cave(DEMO)
    assert (address, address2) == (c.DEMO_CAVE[0], c.DEMO_CAVE2[0])
    assert address + len(code) <= c.DEMO_CAVE[1]
    assert code2 == b""  # Everything fits DEMO_CAVE; DEMO_CAVE2 stays free.
    assert len(build.GUARD_CODE) <= len(clear.DEMO_GUARD_CODE)


def literal(value: int) -> bytes:
    return value.to_bytes(4, "big")


# (address, stock bytes) at every site patch_program changes, after EXP-0026.
STOCK_SITES = (
    (c.LOADER_HOOK, c.LOADER_ORIGINAL),
    (c.LOADER_LITERAL, literal(c.NAMES)),
    (c.PORTRAIT_HOOK, c.PORTRAIT_ORIGINAL),
    (c.PORTRAIT_LITERAL, literal(c.LAYOUTS)),
    (c.SCENE_LITERAL, literal(c.BASE_MAP)),
    (c.BOX_HOOK, c.BOX_ORIGINAL),
    (c.OFFSETS_LITERAL, literal(c.OFFSETS)),
    (c.FRAMES_HOOK, c.FRAMES_ORIGINAL),
    (c.FRAMES_LITERAL, literal(c.FRAMES)),
    (clear.DEMO_GUARD, clear.DEMO_GUARD_CODE),
    (c.DEMO_CAVE[0], b"\xff" * (c.DEMO_CAVE[1] - c.DEMO_CAVE[0])),
    (c.DEMO_CAVE2[0], b"\xff" * (c.DEMO_CAVE2[1] - c.DEMO_CAVE2[0])),
)
FILL = 0xA5


def synthetic_program() -> bytearray:
    end = max(address + len(stock) for address, stock in STOCK_SITES)
    program = bytearray([FILL]) * (end - arcade.PROGRAM_BASE)
    for address, stock in STOCK_SITES:
        at = address - arcade.PROGRAM_BASE
        program[at : at + len(stock)] = stock
    return program


@pytest.fixture
def no_exp0026(monkeypatch: pytest.MonkeyPatch) -> list[bytes]:
    """The synthetic program already holds the EXP-0026 bytes."""
    seen: list[bytes] = []

    def fake(program: bytes) -> bytes:
        seen.append(program)
        return program

    monkeypatch.setattr(clear, "patch_program", fake)
    return seen


def test_patch_sites(no_exp0026: list[bytes]) -> None:
    program = bytes(synthetic_program())
    patched = build.patch_program(program, DEMO)
    assert no_exp0026 == [program]
    assert len(patched) == len(program)
    code, address, code2, address2 = build.assemble_cave(DEMO)
    labels = build.cave_assembler(DEMO).labels
    guard = build.GUARD_CODE.ljust(len(clear.DEMO_GUARD_CODE), b"\xff")
    expected = {
        address: code,
        address2: code2,
        clear.DEMO_GUARD: guard,
        c.LOADER_HOOK: c.LOADER_REPLACEMENT,
        c.LOADER_LITERAL: literal(labels["pack_lookup"]),
        c.PORTRAIT_HOOK: c.PORTRAIT_REPLACEMENT,
        c.PORTRAIT_LITERAL: literal(labels["portrait_lookup"]),
        c.SCENE_LITERAL: literal(labels["cammy_scene"]),
        c.BOX_HOOK: c.BOX_REPLACEMENT,
        c.OFFSETS_LITERAL: literal(labels["box_lookup"]),
        c.FRAMES_HOOK: c.FRAMES_REPLACEMENT,
        c.FRAMES_LITERAL: literal(labels["frames_lookup"]),
    }
    rebuilt = bytearray(program)
    for at, data in expected.items():
        rebuilt[at - arcade.PROGRAM_BASE : at - arcade.PROGRAM_BASE + len(data)] = data
    assert patched == bytes(rebuilt)


@pytest.mark.parametrize(("address", "stock"), STOCK_SITES[:-1])  # DEMO_CAVE2 unused.
def test_patch_needs_stock_bytes(
    no_exp0026: list[bytes], address: int, stock: bytes
) -> None:
    program = synthetic_program()
    at = address - arcade.PROGRAM_BASE
    program[at] ^= 0x01  # The first byte every replacement checks.
    with pytest.raises(ValueError):
        build.patch_program(bytes(program), DEMO)


def hook_cpu(fighter: int) -> Cpu:
    """The patched synthetic program, run from a hook back to its return."""
    patched = build.patch_program(bytes(synthetic_program()), DEMO)
    mem = memory()
    mem[SLOT + 0xA2] = fighter
    cpu = Cpu(patched, arcade.PROGRAM_BASE, mem)
    cpu.r = [0xC0DE0000 + i for i in range(16)]
    return cpu


@pytest.mark.usefixtures("no_exp0026")
@pytest.mark.parametrize("fighter", [0x09, c.CAMMY])
def test_hooks_reach_their_lookups(fighter: int) -> None:
    cammy = fighter == c.CAMMY
    # Loader, from the instruction after the stock mov.w r0 = 0xA2.
    cpu = hook_cpu(fighter)
    cpu.r[0], cpu.r[14] = 0xA2, SLOT
    end = c.LOADER_HOOK + len(c.LOADER_ORIGINAL)
    assert cpu.run(c.LOADER_HOOK + 2, stops={end}) == end
    assert cpu.r[5] == (c.CAMMY_XFER if cammy else xfer(fighter))
    if cammy:
        string = cpu.r[4] - cpu.base
        assert cpu.code[string : string + len(CAMMY_NAME)] == CAMMY_NAME
    else:
        assert cpu.r[4] == name(fighter)
    # Portrait: r0 comes from the swapped literal, r2 is the ID byte.
    cpu = hook_cpu(fighter)
    cpu.r[0] = cpu.read(c.PORTRAIT_LITERAL, 4)
    cpu.r[2] = fighter
    assert cpu.run(c.PORTRAIT_HOOK, stops={PORTRAIT_RETURN}) == PORTRAIT_RETURN
    assert cpu.r[1] == (DEMO.layout if cammy else layout(fighter))
    # Box: r0 from the literal, r2 the ID byte; shll r2 is in the jmp slot.
    cpu = hook_cpu(fighter)
    cpu.r[0], cpu.r[2] = cpu.read(c.OFFSETS_LITERAL, 4), fighter
    assert cpu.run(c.BOX_HOOK, stops={c.BOX_RETURN}) == c.BOX_RETURN
    assert cpu.r[3] == u32(DEMO.box_offset if cammy else offset(fighter))
    # Frames: r1 from the literal, r0 = 4 * ID + k; shll r0 is in the slot.
    for k in range(4):
        cpu = hook_cpu(fighter)
        cpu.r[1], cpu.r[0] = cpu.read(c.FRAMES_LITERAL, 4), 4 * fighter + k
        assert cpu.run(c.FRAMES_HOOK, stops={c.FRAMES_RETURN}) == c.FRAMES_RETURN
        assert cpu.r[0] == u32(CAMMY_FRAMES[k] if cammy else frame(fighter, k))


def test_cave_length_matches_the_layout_test_constant() -> None:
    code, address, _, _ = build.assemble_cave(DEMO)
    layout_test = import_module("tests.unit.test_int001_merge")
    assert (address, len(code)) == (0x0600BE34, layout_test.DEMO_CAVE_LENGTH)
