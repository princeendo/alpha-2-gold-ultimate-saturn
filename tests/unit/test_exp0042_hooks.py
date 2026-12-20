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
    return (-1 if fighter % 2 else 1) * (0x70 + 2 * fighter)


def frame(fighter: int, k: int) -> int:
    return (-1 if k % 2 else 1) * (0x1C * k + fighter)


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
    for k, frame_value in enumerate(CAMMY_FRAMES):
        poke(mem, DEMO.frames + 2 * k, frame_value.to_bytes(2, "big", signed=True))
    return mem


def cave_cpu(label: str, shin: bool = True) -> tuple[Cpu, int]:
    """A CPU on whichever cave holds ``label``, and that label's address."""
    code, address, code2, address2 = build.assemble_cave(DEMO, shin)
    caves = (
        (code, address, build.cave_assembler(DEMO).labels),
        (code2, address2, build.cave2_assembler(DEMO, shin).labels),
    )
    for code, address, labels in caves:
        if label in labels:
            cpu = Cpu(code, address, memory())
            cpu.r = [0xC0DE0000 + i for i in range(16)]
            cpu.pr = 0x0600FFF0
            return cpu, labels[label]
    raise KeyError(label)


def changed(cpu: Cpu, before: list[int]) -> set[int]:
    return {i for i in range(16) if cpu.r[i] != before[i]}


def u32(value: int) -> int:
    return value & 0xFFFFFFFF


@pytest.mark.parametrize("fighter", STOCK_IDS)
def test_stock_ids_load_their_own_pack(fighter: int) -> None:
    cpu, entry = cave_cpu("pack_lookup")
    cpu.r[5], cpu.pr = fighter, LOADER_RETURN
    before = list(cpu.r)
    assert cpu.run(entry) == LOADER_RETURN
    assert (cpu.r[4], cpu.r[5]) == (name(fighter), xfer(fighter))
    assert changed(cpu, before) <= {0, 4, 5}
    assert cpu.stores == {}


def test_cammy_loads_bdmus1e() -> None:
    cpu, entry = cave_cpu("pack_lookup")
    cpu.r[5], cpu.pr = c.CAMMY, LOADER_RETURN
    before = list(cpu.r)
    assert cpu.run(entry) == LOADER_RETURN
    assert cpu.r[5] == c.CAMMY_XFER
    assert cpu.r[4] % 4 == 0  # Like the stock names.
    string = cpu.r[4] - cpu.base
    assert cpu.code[string : string + len(CAMMY_NAME)] == CAMMY_NAME
    assert changed(cpu, before) <= {0, 4, 5}


@pytest.mark.parametrize("fighter", [*STOCK_IDS, c.CAMMY])
def test_portrait_lookup(fighter: int) -> None:
    cpu, entry = cave_cpu("portrait_lookup")
    cpu.r[2], cpu.pr = 4 * fighter, PORTRAIT_RETURN
    before = list(cpu.r)
    assert cpu.run(entry) == PORTRAIT_RETURN
    expected = DEMO.layout if fighter == c.CAMMY else layout(fighter)
    assert cpu.r[1] == expected
    assert changed(cpu, before) <= {0, 1}
    assert cpu.stores == {}


# Stock IDs at either call, and Cammy from any other caller, stay stock.
SCENE_CASES = [
    *((f, pr) for f in STOCK_IDS for pr in (c.FINAL_RETURN, c.RIVAL_RETURN)),
    (c.CAMMY, 0x0600FFF0),
]


@pytest.mark.parametrize(("fighter", "pr"), SCENE_CASES)
def test_scene_stock_calls_reach_base_map(fighter: int, pr: int) -> None:
    cpu, entry = cave_cpu("cammy_scene")
    cpu.r[4], cpu.pr = fighter, pr
    before = list(cpu.r)
    assert cpu.run(entry) == c.BASE_MAP
    assert (cpu.r[4], cpu.pr, cpu.stores) == (fighter, pr, {})
    assert changed(cpu, before) <= {0, 1, 2}


def test_cammy_scene_stock_rival() -> None:
    cpu, entry = cave_cpu("cammy_scene")
    cpu.r[4], cpu.pr = 0x08, c.RIVAL_RETURN
    assert cpu.run(entry) == c.BASE_MAP
    assert (cpu.r[4], cpu.pr, cpu.stores) == (0x08, c.RIVAL_RETURN, {})


def test_cammy_scene_rival() -> None:
    cpu, entry = cave_cpu("cammy_scene")
    cpu.r[4], cpu.pr = c.CAMMY, c.RIVAL_RETURN
    before = list(cpu.r)
    assert cpu.run(entry) == c.FINAL_RESUME
    assert cpu.stores == {
        c.RECORD_PTR: DEMO.rival_records,
        c.SPEAKER_PTR: DEMO.rival_speakers,
    }
    assert (cpu.r[4], cpu.pr) == (c.CAMMY, c.RIVAL_RETURN)
    assert changed(cpu, before) <= {0, 1, 2}


def test_cammy_scene_final_unchanged() -> None:
    cpu, entry = cave_cpu("cammy_scene")
    cpu.r[4], cpu.pr = c.CAMMY, c.FINAL_RETURN
    before = list(cpu.r)
    assert cpu.run(entry) == c.FINAL_RESUME
    assert cpu.stores == {c.RECORD_PTR: DEMO.records, c.SPEAKER_PTR: DEMO.speakers}
    assert (cpu.r[4], cpu.pr) == (c.CAMMY, c.FINAL_RETURN)
    assert changed(cpu, before) <= {0, 1, 2}


@pytest.mark.parametrize("fighter", [*STOCK_IDS, c.CAMMY])
def test_box_lookup(fighter: int) -> None:
    cpu, entry = cave_cpu("box_lookup")
    cpu.r[0], cpu.r[2] = entry, 2 * fighter
    before = list(cpu.r)
    assert cpu.run(entry) == c.BOX_RETURN
    expected = DEMO.box_offset if fighter == c.CAMMY else offset(fighter)
    assert cpu.r[3] == u32(expected)
    assert changed(cpu, before) <= {0, 2, 3}
    assert cpu.stores == {}


@pytest.mark.parametrize("fighter", [0x00, 0x09, 0x1D, c.CAMMY])
@pytest.mark.parametrize("k", range(4))
def test_frames_lookup(fighter: int, k: int) -> None:
    cpu, entry = cave_cpu("frames_lookup")
    cpu.r[0], cpu.r[1] = 2 * (4 * fighter + k), entry
    before = list(cpu.r)
    assert cpu.run(entry) == c.FRAMES_RETURN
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
        assert (exit_pc, cpu.r[0]) == (0x0601EBEE, c.SCENE_INDEX)
    else:
        assert (exit_pc, cpu.r[4], cpu.pr) == (c.BASE_MAP, fighter, 0x0601EBEE)
    assert changed(cpu, before) <= {0}
    assert cpu.stores == {}


RIVAL_CHECK_RETURN = 0x06024396  # PR after the rival check's scene jsr.


@pytest.mark.parametrize("fighter", [0x08, c.CAMMY])
def test_guard_rival_lookup(fighter: int) -> None:
    """The rival check's scene literal now reaches the demo guard."""
    cpu = Cpu(build.GUARD_CODE, c.DEMO_GUARD_CODE)
    cpu.r[4], cpu.pr = fighter, RIVAL_CHECK_RETURN
    exit_pc = cpu.run(c.DEMO_GUARD_CODE)
    if fighter == c.CAMMY:
        assert (exit_pc, cpu.r[0]) == (RIVAL_CHECK_RETURN, 0x08)
    else:
        assert (exit_pc, cpu.r[4], cpu.pr) == (c.BASE_MAP, 0x08, RIVAL_CHECK_RETURN)
    assert cpu.stores == {}


STATE = 0x0604F384  # r14 at the challenger calls.
CHALLENGER_RETURN = 0x0601EA14  # PR after the jsr at 0x0601EA10.


@pytest.mark.parametrize(
    ("form", "p1", "p2", "shin", "rival"),
    [
        (True, 0x00, 0x0A, True, True),
        (True, c.CAMMY, 0x0A, True, True),  # CAM-010
        (True, 0x0A, c.CAMMY, True, True),
        (True, 0x1F, 0x00, False, False),
        (True, c.CAMMY, 0x1F, False, False),
        (False, 0x00, 0x0A, True, True),  # CAM-009's form
        (False, c.CAMMY, 0x0A, False, True),
        (False, 0x0A, c.CAMMY, False, True),
        (False, 0x1F, 0x00, False, False),
        (False, c.CAMMY, 0x1F, False, False),
    ],
)
def test_challenger_guard(
    form: bool, p1: int, p2: int, shin: bool, rival: bool
) -> None:
    cpu, entry = cave_cpu("challenger_guard", form)
    cpu.bytes_at[STATE + 0x2A2] = p1
    cpu.bytes_at[STATE + 0x6A2] = p2
    cpu.r[3], cpu.r[4], cpu.r[14] = c.SHIN_CHECK, STATE, STATE
    cpu.pr = CHALLENGER_RETURN

    def shin_check(cpu: Cpu) -> None:
        cpu.r[0:8] = [0xBAD00000 + i for i in range(8)]  # Caller-saved.

    cpu.stubs[c.SHIN_CHECK] = shin_check
    exit_pc = cpu.run(entry)
    shin_calls = [call for call in cpu.calls if call[0] == c.SHIN_CHECK]
    assert shin_calls == ([(c.SHIN_CHECK, STATE)] if shin else [])
    if rival:
        assert (exit_pc, cpu.r[4], cpu.pr) == (c.RIVAL_CHECK, STATE, CHALLENGER_RETURN)
    else:
        assert exit_pc == CHALLENGER_RETURN
    assert cpu.stores == {} and cpu.stack == {}
    assert cpu.r[14] == STATE


def test_fits() -> None:
    code, address, code2, address2 = build.assemble_cave(DEMO, True)
    assert (address, address2) == (c.DEMO_CAVE[0], c.DEMO_CAVE2[0])
    assert address + len(code) <= c.DEMO_CAVE[1]
    assert code2 and address2 + len(code2) <= c.DEMO_CAVE2[1]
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
    (c.RIVAL_ENTRY, bytes([c.RIVAL_ENTRY_STOCK])),
    (c.RIVAL_SCENE_LITERAL, literal(c.BASE_MAP)),
    (c.RIVAL_LITERAL, literal(c.GUARD)),  # EXP-0026's value.
    *((address, bytes([c.DHALSIM])) for address in c.COURSE_SITES),  # CAM-013
)
FILL = 0xA5


def synthetic_program() -> bytearray:
    end = max(address + len(stock) for address, stock in STOCK_SITES)
    program = bytearray([FILL]) * int(end - arcade.PROGRAM_BASE)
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
    patched = build.patch_program(program, DEMO, True)
    assert no_exp0026 == [program]
    assert len(patched) == len(program)
    code, address, code2, address2 = build.assemble_cave(DEMO, True)
    labels = {
        **build.cave_assembler(DEMO).labels,
        **build.cave2_assembler(DEMO, True).labels,
    }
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
        c.RIVAL_ENTRY: bytes([c.DHALSIM]),
        c.RIVAL_SCENE_LITERAL: literal(c.DEMO_GUARD_CODE),
        c.RIVAL_LITERAL: literal(labels["challenger_guard"]),
        **{address: bytes([c.COURSE_SUBSTITUTE]) for address in c.COURSE_SITES},
    }
    rebuilt = bytearray(program)
    for at, data in expected.items():
        rebuilt[at - arcade.PROGRAM_BASE : at - arcade.PROGRAM_BASE + len(data)] = data
    assert patched == bytes(rebuilt)


@pytest.mark.parametrize(("address", "stock"), STOCK_SITES)
def test_patch_needs_stock_bytes(
    no_exp0026: list[bytes], address: int, stock: bytes
) -> None:
    program = synthetic_program()
    at = address - arcade.PROGRAM_BASE
    program[at] ^= 0x01  # The first byte every replacement checks.
    with pytest.raises(ValueError):
        build.patch_program(bytes(program), DEMO, True)


@pytest.mark.usefixtures("no_exp0026")
def test_patch_program_midboss() -> None:
    program = bytes(synthetic_program())
    patched = build.patch_program(program, DEMO, True)
    labels = {
        **build.cave_assembler(DEMO).labels,
        **build.cave2_assembler(DEMO, True).labels,
    }

    def at(address: int, size: int) -> bytes:
        return bytes(patched[address - arcade.PROGRAM_BASE :][:size])

    assert at(c.RIVAL_ENTRY, 1) == b"\x0f"
    assert at(c.RIVAL_SCENE_LITERAL, 4) == literal(0x0600B990)
    assert at(c.RIVAL_LITERAL, 4) == literal(labels["challenger_guard"])
    for hook, replacement in (
        (c.LOADER_HOOK, c.LOADER_REPLACEMENT),
        (c.PORTRAIT_HOOK, c.PORTRAIT_REPLACEMENT),
        (c.BOX_HOOK, c.BOX_REPLACEMENT),
        (c.FRAMES_HOOK, c.FRAMES_REPLACEMENT),
    ):
        assert at(hook, len(replacement)) == replacement
    for address, label in (
        (c.LOADER_LITERAL, "pack_lookup"),
        (c.PORTRAIT_LITERAL, "portrait_lookup"),
        (c.SCENE_LITERAL, "cammy_scene"),
        (c.OFFSETS_LITERAL, "box_lookup"),
        (c.FRAMES_LITERAL, "frames_lookup"),
    ):
        assert at(address, 4) == literal(labels[label])


def hook_cpu(fighter: int) -> Cpu:
    """The patched synthetic program, run from a hook back to its return."""
    patched = bytearray(build.patch_program(bytes(synthetic_program()), DEMO, True))
    mem = memory()
    mem[SLOT + 0xA2] = fighter
    # The program now reaches past the stock tables (RIVAL_ENTRY), and the
    # CPU reads addresses inside it from the program: copy the tables in.
    for address, byte in mem.items():
        if 0 <= address - arcade.PROGRAM_BASE < len(patched):
            patched[address - arcade.PROGRAM_BASE] = byte
    cpu = Cpu(bytes(patched), arcade.PROGRAM_BASE, mem)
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


def test_shin_forms_differ_only_in_the_cammy_test() -> None:
    """CAM-010: two nop replace cmp/eq #0x1E,r0 and its bt; nothing moves."""
    _, _, on, _ = build.assemble_cave(DEMO, True)
    _, _, off, _ = build.assemble_cave(DEMO, False)
    labels = build.cave2_assembler(DEMO, True).labels
    assert labels == build.cave2_assembler(DEMO, False).labels
    at = [i for i in range(len(on)) if on[i] != off[i]]
    assert at and min(at) % 2 == 0 and len(on) == len(off)
    start = min(at)
    assert max(at) < start + 4
    assert on[start : start + 4] == bytes.fromhex("00090009")
    assert off[start : start + 2] == bytes.fromhex("881E")
    assert off[start + 2] == 0x89  # bt


def test_cave_length_matches_the_layout_test_constant() -> None:
    code, address, _, _ = build.assemble_cave(DEMO, True)
    layout_test = import_module("tests.unit.test_int001_merge")
    assert (address, len(code)) == (0x0600BE34, layout_test.DEMO_CAVE_LENGTH)
    _, _, code2, address2 = build.assemble_cave(DEMO, True)
    assert (address2, len(code2)) == (0x0600BCAA, layout_test.DEMO_CAVE2_LENGTH)
