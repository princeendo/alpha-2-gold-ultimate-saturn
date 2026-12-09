"""Fixed addresses and decisions for CAM-008 (Cammy's Bison pre-final demo).

Bus addresses in 0.BIN (loaded at 0x06008000) of the release image unless
noted. The values come from the CAM-008 plan's decisions table and the
EXP-0041 decode of the stock demo.
"""

PROGRAM = 0x06008000

# Fighter and stock demo state.
CAMMY = 0x1E
BASE_MAP = 0x060234DE  # Stock scene routine (final and rival calls).
RECORD_PTR = 0x06063C7C  # Demo record pointer (advances by 4 a message).
SPEAKER_PTR = 0x06063C80  # Demo speaker pointer (advances by 1 a message).
FINAL_RETURN = 0x060247F4  # PR after the setup's final scene call.
RIVAL_RETURN = 0x060247AC  # PR after the setup's rival scene call.
FINAL_RESUME = 0x0602480A

# Per-ID tables read by the demo path.
NAMES = 0x06046064  # BDMUS pack name pointers.
XFERS = 0x060458D8  # BDMUS transfer list pointers.
LAYOUTS = 0x0604B6B0  # Portrait layout record pointers.
SCENES = 0x0604B472  # Final scene index bytes.
OFFSETS = 0x0604EDF4  # Halfword offset from the layout to the second record.
OFFSETS_LITERAL = 0x06032038  # Its only literal (read at 0x06031FB4..BC).
FRAMES = 0x0604ECC0  # 4 halfwords per ID: portrait record offsets (k = 0..3).
FRAMES_LITERAL = 0x06031F2C  # Its only literal (read at 0x06031EBC..CC).

# Demo data and the Cammy pack.
# Stand-in history (Parts 1-1c only): the blob went to chunk 2 offset 0x3000 of
# a 0x4000 portrait chunk. The real demo uses LAYOUT_BASE (Part 2 onwards).
DEMO_DATA = 0x06070000
LAYOUT_BASE = 0x06071000  # Chunk 4 of Cammy's pack: layout block, then dialogue.
LAYOUT_BLOCK_MAX = 0x20C0  # Size of chunk 4's transfer.
CAMMY_XFER = 0x06045678  # ID 0A's stock transfer list (Bison's); Cammy's pack uses it.
# The stock list of Birdie (08), Bison (0A) and Dhalsim (0F), whose contents are
# equal; demo_pack.stock_inputs checks all three and CAMMY_XFER against 0.BIN.
CAMMY_XFER_LIST = (
    (0x1820, 0x25E77000),
    (0x4000, 0x0606D000),
    (0x900, 0x06073100),
    (0x20C0, 0x86071000),  # Bit 31 marks the last chunk.
)
CAMMY_PACK = "BDMUS1E.PAK"
CAMMY_PACK_TEMPLATE = "BDMUS1D.PAK;1"  # Directory record to copy.
FINAL_INDEX = 0x09  # Rose's final scene; her final opponent is Bison.
# CAM-009: Birdie's scene index, which guard_code returns for Cammy. Birdie's
# final opponent is Bison and his rival is Dhalsim (BDMUS08.PAK base).
SCENE_INDEX = 0x08
SPEAKERS = bytes.fromhex("0100010001FF")  # Bison, Cammy, Bison, Cammy, Bison.

# Free space and hooks.
DEMO_CAVE = (0x0600BE34, 0x0600BF10)  # 220 FF bytes after the Gen Music code.
# Overflow cave: 0x0600BC80 + len(EXP-0030 code) .. 0x0600BD00 (86 FF bytes from
# 0x0600BCAA in the default image); holds portrait_lookup and challenger_guard.
DEMO_CAVE2 = (0x0600BCAA, 0x0600BD00)
GUARD = 0x0600BF10  # EXP-0026 challenger guard; CAM-009 leaves it unreached.

LOADER_HOOK = 0x0600E2E2
LOADER_ORIGINAL = bytes.fromhex("906AD33C05ECD03A655CD23B45082F52055E64F2343C6442")
LOADER_REPLACEMENT = bytes.fromhex("906AD33C430B05ECD23C" + "0009" * 7)
LOADER_LITERAL = 0x0600E3D8  # Stock value NAMES, to become PACK_LOOKUP.
XFER_LITERAL = 0x0600E3D4  # Stock value XFERS.

PORTRAIT_HOOK = 0x06024582
PORTRAIT_ORIGINAL = bytes.fromhex("4208012E")
PORTRAIT_REPLACEMENT = bytes.fromhex("400B4208")
PORTRAIT_LITERAL = 0x060245F4  # Stock value LAYOUTS, to become PORTRAIT_LOOKUP.

# Table 5 (box record offset): jmp @r0 with shll r2 in the delay slot, which
# returns to 0x06031FBE. The routine saves no PR, so it jumps out and back.
BOX_HOOK = 0x06031FBA
BOX_ORIGINAL = bytes.fromhex("4200032D")
BOX_REPLACEMENT = bytes.fromhex("402B4200")
BOX_RETURN = 0x06031FBE
# Literal OFFSETS_LITERAL (stock OFFSETS) becomes BOX_LOOKUP.

# Table 6 (portrait record offsets, 4 per ID): jmp @r1, shll r0 in the delay
# slot; returns to 0x06031ECE.
FRAMES_HOOK = 0x06031ECA
FRAMES_ORIGINAL = bytes.fromhex("4000001D")
FRAMES_REPLACEMENT = bytes.fromhex("412B4000")
FRAMES_RETURN = 0x06031ECE
# Literal FRAMES_LITERAL (stock FRAMES) becomes FRAMES_LOOKUP.

SCENE_LITERAL = 0x060248C8  # Stock value BASE_MAP, to become CAMMY_SCENE.

DEMO_GUARD_CODE = 0x0600B990  # EXP-0026 guard, replaced in place.
GUARD_LITERAL = 0x0601EC3C  # Points at DEMO_GUARD_CODE in the default image.

# CAM-009 mid-boss (rival) path.
SHIN_CHECK = 0x060243A6  # Stock Shin Akuma check (r3 at the challenger calls).
RIVAL_CHECK = 0x0602431C  # Stock rival check; reads RIVALS[human ID].
RIVAL_LITERAL = 0x0601EABC  # EXP-0026 value GUARD, to become challenger_guard.
RIVAL_ENTRY = 0x0604B5CE  # RIVALS (0x0604B5B0) + CAMMY; read only by RIVAL_CHECK.
RIVAL_ENTRY_STOCK = 0x09
DHALSIM = 0x0F  # Cammy's rival.

# CAM-013 (EXP-0045): course rows. The selector 0x060232C0 copies row
# COURSES + 0x80 * ID + offset (offset G+0x61, 16 rows of 8 opponent IDs).
COURSES = 0x0604A3EF
COURSE_ROW = 8
COURSE_ROWS = 16
CAMMY_COURSES = COURSES + 0x80 * CAMMY  # 0x0604B2EF, stock bytes.
COURSE_SUBSTITUTE = RIVAL_ENTRY_STOCK  # Rose: her stock rival, in none of her rows.
# The ten stock 0F bytes in Cammy's rows: (row offset, position), EXP-0044.
COURSE_SITES = tuple(
    CAMMY_COURSES + offset + position
    for offset, position in (
        (0x00, 1), (0x08, 5), (0x18, 3), (0x20, 3), (0x28, 5),
        (0x38, 1), (0x40, 4), (0x50, 0), (0x58, 5), (0x68, 4),
    )
)  # fmt: skip
RIVAL_SCENE_LITERAL = 0x06024440  # Stock value BASE_MAP, to become DEMO_GUARD_CODE.
