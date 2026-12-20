"""The 0.BIN lookups that give Cammy (ID 1E) her Bison and Dhalsim demos.

The stock demo path reads six per-ID tables by the human fighter's ID
(EXP-0042 README, Parts 1-1c). Each hook below keeps every stock ID on the
stock table and sends ID 1E to Cammy's pack and layout block
(``demo_pack.layout_block``, whose addresses arrive as ``DemoAddresses``):

  pack_lookup      loader 0x0600E2E2 (jsr): BDMUSxx.PAK name and transfer list
  portrait_lookup  setup 0x06024582 (jsr): portrait layout pointer
  cammy_scene      setup's scene literal (jsr): record and speaker pointers
                   for her final and rival (CAM-009) calls
  box_lookup       0x06031FBA (jmp, back to 0x06031FBE): box record offset
  frames_lookup    0x06031ECA (jmp, back to 0x06031ECE): portrait offsets
  guard            EXP-0026's demo guard, replaced in place: Birdie's scene
                   08 for the final and, through the rival check's scene
                   literal 0x06024440 (CAM-009), the rival
  rival entry      0x0604B5CE, the rival table's byte for 1E: Dhalsim (0F)
  challenger_guard the 0x0601EABC literal (jsr at 0x0601EA10), in place of
                   EXP-0026's guard: IDs up to 1E get the Shin Akuma and
                   rival checks in stock order (CAM-010, EXP-0066; with
                   ``shin=False``, 1E in either slot gets only the rival
                   check, as CAM-009 built it), and IDs 1F and above get
                   neither

The box and frames routines save no PR (they end in a tail jump), so their
hooks jump out with the original shll in the delay slot and the lookups jump
back. No routine puts a PC-relative load or a branch in a delay slot.
DEMO_CAVE holds every routine but two; DEMO_CAVE2 holds portrait_lookup and
challenger_guard. Each routine keeps its literals in its own cave.

Built with the Night Warriors Deluxe assembler (``../night_warriors_deluxe``
at 876cd71, ``tools/sh2/asm.py``, used unchanged as EXP-0025 does).
"""

import sys
from importlib import import_module

arcade = import_module("research.experiments.EXP-0025.build_arcade")
clear = import_module("research.experiments.EXP-0026.build_clear")
c = import_module("research.experiments.EXP-0042.constants")
dd = import_module("research.experiments.EXP-0042.demo_data")
course = import_module("research.experiments.EXP-0042.course")

sys.path.insert(0, str(arcade.ROOT.parent / "night_warriors_deluxe/tools/sh2"))
Assembler = import_module("asm").Assembler

if c.SPEAKER_PTR != c.RECORD_PTR + 4:
    raise AssertionError("cammy_scene stores the speaker pointer at RECORD_PTR + 4")


def check_addresses(demo: dd.DemoAddresses) -> None:
    if not -0x8000 <= demo.box_offset < 0x8000:
        raise ValueError(f"box offset {demo.box_offset:#x} is not an s16")
    pointers = demo.layout | demo.records | demo.rival_records
    if demo.frames & 1 or pointers & 3:
        raise ValueError("misaligned demo addresses")


def cave_assembler(demo: dd.DemoAddresses) -> Assembler:
    """The DEMO_CAVE routines; ``labels`` holds their entry points."""
    check_addresses(demo)
    a = Assembler(c.DEMO_CAVE[0])

    # In: r5 = ID byte. Out: r4 = pack name, r5 = transfer list. Uses r0.
    a.label("pack_lookup")
    a.extu_b(5, 5)
    a.mov(5, 0)
    a.op(0x8800 | c.CAMMY)  # cmp/eq #0x1E,r0
    a.branch("bf/s", "pack_stock")
    a.op(0x4508)  # shll2 r5               (both paths)
    a.mov_l_label("cammy_name", 4)
    a.mov_l_label("cammy_xfer", 5)
    a.rts()
    a.nop()
    a.label("pack_stock")
    a.mov_l_label("names", 4)
    a.add(5, 4)
    a.mov_l_load(4, 4)  # mov.l @r4,r4
    a.mov_l_label("xfers", 0)
    a.rts()
    a.op(0x055E)  # mov.l @(r0,r5),r5

    # In: r4 = ID, PR = return address. Uses r0-r2. Cammy's final and rival
    # calls take her records; everything else is stock. Both setup branches
    # meet at 0x06024808 (mov.l r1,@r11), so both resume at FINAL_RESUME.
    a.label("cammy_scene")
    a.mov(4, 0)
    a.op(0x8800 | c.CAMMY)  # cmp/eq #0x1E,r0
    a.branch("bf", "scene_stock")
    a.op(0x002A)  # sts pr,r0
    a.mov_l_label("final_return", 1)
    a.cmp_eq(1, 0)
    a.branch("bf", "scene_rival")
    a.mov_l_label("cammy_records", 2)
    a.mov_l_label("cammy_speakers", 0)
    a.branch("bra", "scene_set")
    a.nop()
    a.label("scene_rival")
    a.mov_l_label("rival_return", 1)
    a.cmp_eq(1, 0)
    a.branch("bf", "scene_stock")
    a.mov_l_label("rival_records", 2)
    a.mov_l_label("rival_speakers", 0)
    a.label("scene_set")  # r2 = records, r0 = speakers.
    a.mov_l_label("record_ptr", 1)
    a.mov_l_store(2, 1)  # mov.l r2,@r1        RECORD_PTR
    a.op(0x1101)  # mov.l r0,@(4,r1)      SPEAKER_PTR
    a.mov_l_label("final_resume", 0)
    a.op(0x402B)  # jmp @r0
    a.nop()
    a.label("scene_stock")
    a.mov_l_label("base_map", 0)
    a.op(0x402B)  # jmp @r0               r4 and PR unchanged.
    a.nop()

    # Entered by jmp @r0 with r2 = 2 * ID. Out: r3 = s16 box offset. Uses r0, r2.
    a.label("box_lookup")
    a.mov(2, 0)
    a.op(0x8800 | 2 * c.CAMMY)  # cmp/eq #0x3C,r0
    a.branch("bt", "box_cammy")
    a.mov_l_label("offsets", 0)
    a.branch("bra", "box_done")
    a.op(0x032D)  # mov.w @(r0,r2),r3
    a.label("box_cammy")
    a.mov_w_label("cammy_box", 3)
    a.label("box_done")
    a.mov_l_label("box_return", 0)
    a.op(0x402B)  # jmp @r0
    a.nop()

    # Entered by jmp @r1 with r0 = 2 * (4 * ID + k), k = 0..3. Out: r0 = s16
    # portrait offset. Uses r1, r5.
    a.label("frames_lookup")
    a.mov(0, 5)
    a.op(0x4509)  # shlr2 r5
    a.op(0x4501)  # shlr r5               r5 = ID
    a.mov_imm(c.CAMMY, 1)
    a.cmp_eq(1, 5)
    a.branch("bt", "frames_cammy")
    a.mov_l_label("frames", 1)
    a.branch("bra", "frames_done")
    a.op(0x001D)  # mov.w @(r0,r1),r0
    a.label("frames_cammy")
    a.mov_l_label("cammy_frames", 1)  # Indexed by r0 = 0xF0 + 2 * k.
    a.op(0x001D)  # mov.w @(r0,r1),r0
    a.label("frames_done")
    a.mov_l_label("frames_return", 1)
    a.op(0x412B)  # jmp @r1
    a.nop()

    a.align4()
    for label, value in (
        ("cammy_name", "name_string"),
        ("cammy_xfer", c.CAMMY_XFER),
        ("names", c.NAMES),
        ("xfers", c.XFERS),
        ("final_return", c.FINAL_RETURN),
        ("record_ptr", c.RECORD_PTR),
        ("cammy_records", demo.records),
        ("cammy_speakers", demo.speakers),
        ("rival_return", c.RIVAL_RETURN),
        ("rival_records", demo.rival_records),
        ("rival_speakers", demo.rival_speakers),
        ("final_resume", c.FINAL_RESUME),
        ("base_map", c.BASE_MAP),
        ("offsets", c.OFFSETS),
        ("box_return", c.BOX_RETURN),
        ("frames", c.FRAMES),
        ("cammy_frames", demo.frames - 8 * c.CAMMY),
        ("frames_return", c.FRAMES_RETURN),
    ):
        a.label(label)
        a.long(value)
    a.label("name_string")  # 4-aligned, like the stock names.
    a.data(f"{c.CAMMY_PACK}\0".encode())
    a.label("cammy_box")
    a.word(demo.box_offset)
    return a


def cave2_assembler(demo: dd.DemoAddresses, shin: bool) -> Assembler:
    """The DEMO_CAVE2 routines; ``labels`` holds their entry points. ``shin``
    lets 1E reach the Shin Akuma check; both forms have the same length."""
    check_addresses(demo)
    a = Assembler(c.DEMO_CAVE2[0])

    # In: r2 = 4 * ID. Out: r1 = portrait layout. Uses r0.
    a.label("portrait_lookup")
    a.mov(2, 0)
    a.op(0x8800 | 4 * c.CAMMY)  # cmp/eq #0x78,r0
    a.branch("bt", "portrait_cammy")
    a.mov_l_label("layouts", 0)
    a.rts()
    a.op(0x012E)  # mov.l @(r0,r2),r1
    a.label("portrait_cammy")
    a.mov_l_label("cammy_layout", 1)
    a.rts()
    a.nop()

    # Entered by the jsr at 0x0601EA10 with r3 = SHIN_CHECK, r4 = r14 =
    # 0x0604F384, PR = 0x0601EA14. m = max(P1 ID, P2 ID): m >= 1F skips both
    # checks, and smaller m runs both in stock order (without ``shin``, m = 1E
    # runs only the rival check). Uses r0, r1, r4 (and whatever the checks use).
    a.label("challenger_guard")
    a.mov_w_label("p1_id", 0)
    a.op(0x01EC)  # mov.b @(r0,r14),r1   P1 ID 0x0604F626.
    a.mov_w_label("p2_id", 0)
    a.op(0x00EC)  # mov.b @(r0,r14),r0   P2 ID 0x0604FA26.
    a.cmp_hs(1, 0)  # P2 >= P1
    a.branch("bt", "challenger_max")
    a.mov(1, 0)
    a.label("challenger_max")  # r0 = m.
    a.mov_imm(c.CAMMY + 1, 1)
    a.cmp_hs(1, 0)  # m >= 0x1F
    a.branch("bt", "challenger_skip")
    if shin:
        a.nop()
        a.nop()
    else:
        a.op(0x8800 | c.CAMMY)  # cmp/eq #0x1E,r0
        a.branch("bt", "challenger_rival")
    a.push_pr()
    a.jsr(3)  # Shin Akuma check.
    a.mov(14, 4)
    a.pop_pr()
    a.label("challenger_rival")
    a.mov_l_label("rival_check", 0)
    a.op(0x402B)  # jmp @r0               Rival check, returns to 0x0601EA14.
    a.mov(14, 4)
    a.label("challenger_skip")
    a.rts()
    a.nop()
    a.label("p1_id")
    a.word(0x02A2)
    a.label("p2_id")
    a.word(0x06A2)

    a.align4()
    for label, value in (
        ("layouts", c.LAYOUTS),
        ("cammy_layout", demo.layout),
        ("rival_check", c.RIVAL_CHECK),
    ):
        a.label(label)
        a.long(value)
    return a


def assemble_cave(demo: dd.DemoAddresses, shin: bool) -> tuple[bytes, int, bytes, int]:
    """(code, address, code2, address2) for DEMO_CAVE and DEMO_CAVE2."""
    code = cave_assembler(demo).assemble()
    if c.DEMO_CAVE[0] + len(code) > c.DEMO_CAVE[1]:
        raise ValueError(f"demo cave needs {len(code)} bytes")
    code2 = cave2_assembler(demo, shin).assemble()
    if c.DEMO_CAVE2[0] + len(code2) > c.DEMO_CAVE2[1]:
        raise ValueError(f"demo cave 2 needs {len(code2)} bytes")
    return code, c.DEMO_CAVE[0], code2, c.DEMO_CAVE2[0]


def guard_code() -> bytes:
    """In: r4 = ID. Cammy's final and rival use Birdie's scene 08 (both
    reach here: the final through 0x0601EC3C, the rival check through
    0x06024440); every other ID is stock."""
    a = Assembler(clear.DEMO_GUARD)
    a.mov(4, 0)
    a.op(0x8800 | c.CAMMY)  # cmp/eq #0x1E,r0
    a.branch("bt", "cammy")
    a.mov_l_label("base_map", 0)
    a.op(0x402B)  # jmp @r0               r4 and PR unchanged.
    a.nop()
    a.label("cammy")
    a.rts()
    a.mov_imm(c.SCENE_INDEX, 0)
    a.align4()
    a.label("base_map")
    a.long(c.BASE_MAP)
    code = a.assemble()
    if len(code) > len(clear.DEMO_GUARD_CODE):
        raise ValueError("demo guard is longer than the EXP-0026 guard")
    return code


GUARD_CODE = guard_code()


def patch_program(program: bytes, demo: dd.DemoAddresses, shin: bool) -> bytes:
    """EXP-0026's 0.BIN, then the caves, the guard, four hooks, seven
    literals, the rival entry, and Rose in place of Dhalsim on Cammy's
    course rows (CAM-013). ``shin`` as in ``cave2_assembler``."""
    patched = bytearray(clear.patch_program(program))
    base = arcade.PROGRAM_BASE

    def swap(address: int, old: int, new: int) -> None:
        arcade.replace(
            patched, base, address, old.to_bytes(4, "big"), new.to_bytes(4, "big")
        )

    code, address, code2, address2 = assemble_cave(demo, shin)
    labels = {**cave_assembler(demo).labels, **cave2_assembler(demo, shin).labels}
    arcade.replace(patched, base, address, b"\xff" * len(code), code)
    arcade.replace(patched, base, address2, b"\xff" * len(code2), code2)
    guard = GUARD_CODE.ljust(len(clear.DEMO_GUARD_CODE), b"\xff")
    arcade.replace(patched, base, clear.DEMO_GUARD, clear.DEMO_GUARD_CODE, guard)
    for hook, old, new in (
        (c.LOADER_HOOK, c.LOADER_ORIGINAL, c.LOADER_REPLACEMENT),
        (c.PORTRAIT_HOOK, c.PORTRAIT_ORIGINAL, c.PORTRAIT_REPLACEMENT),
        (c.BOX_HOOK, c.BOX_ORIGINAL, c.BOX_REPLACEMENT),
        (c.FRAMES_HOOK, c.FRAMES_ORIGINAL, c.FRAMES_REPLACEMENT),
    ):
        arcade.replace(patched, base, hook, old, new)
    swap(c.LOADER_LITERAL, c.NAMES, labels["pack_lookup"])
    swap(c.PORTRAIT_LITERAL, c.LAYOUTS, labels["portrait_lookup"])
    swap(c.SCENE_LITERAL, c.BASE_MAP, labels["cammy_scene"])
    swap(c.OFFSETS_LITERAL, c.OFFSETS, labels["box_lookup"])
    swap(c.FRAMES_LITERAL, c.FRAMES, labels["frames_lookup"])
    rival = bytes([c.RIVAL_ENTRY_STOCK]), bytes([c.DHALSIM])
    arcade.replace(patched, base, c.RIVAL_ENTRY, *rival)
    for address, old, new in course.course_patch(patched):
        arcade.replace(patched, base, address, bytes([old]), bytes([new]))
    swap(c.RIVAL_SCENE_LITERAL, c.BASE_MAP, c.DEMO_GUARD_CODE)
    swap(c.RIVAL_LITERAL, c.GUARD, labels["challenger_guard"])
    return bytes(patched)
