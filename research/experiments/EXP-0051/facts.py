"""Draw-path and memory facts for the classic beret overlay (CAM-017, EXP-0051).

Addresses are SH-2 bus addresses in the CAM-015 default image
(``build/EXP-0048/image``). Evidence is in the EXP-0051 README, Task 1.
"""

# Fighter parts: 0x06011050 (r4 = object) calls the part loop 0x0601193C.
# Every Cammy pose sampled uses its variant C (cell word read at 0x06011D64).
EMIT_HOOK = 0x06011E6A  # variant C: append r8 (cell & 0x3FFF) to the decode list
EMIT_HOOK_END = 0x06011E7C  # 18 bytes; next: the run counter @r15
EMIT_STOCK = bytes.fromhex("85fc700181fc53f570ff600d4000303c2081")
# At EMIT_HOOK (and inside a jsr from it, r15 unchanged):
#   r8 cell number; r12 = the next command; the part's command is r12 - 0x20.
#   @(20,r15) decode list (u16 per part); @(24,r15) its count (u16);
#   @(28,r15) slot counter (u16); @(16,r15) SRCA base; @(32,r15) colour word;
#   object pointer saved at r15 + 68 (the caller's r11).
OBJECT_AT = 68
SLOT_TABLE = 0x0606325C  # u16 VRAM slot per part index
SLOTS = 104  # nonzero entries; slot n is SRCA n * 16 + base (VRAM n * 128)
MAX_PARTS = 64  # largest found frame (EXP-0049), overlays included
MAX_BERET_CELLS = 5  # largest beret-cell count in one frame
CMD_COUNT = 0x06056034  # u16 commands this frame; each object adds its parts
CMD_BUFFER = 0x06056038  # 32-byte commands, DMA'd to VDP1 VRAM 0x25C00000
CMD_BUFFER_END = 0x0605E074  # the decode list follows
CMD_CAPACITY = (CMD_BUFFER_END - CMD_BUFFER) // 32
# Most VDP1 commands drawn in one frame, CAM-015 image, no super (EXP-0051
# "Gate re-measure": Ryu vs Bison, 1,800 fixed-input frames).
PEAK_COMMANDS = 292

# Decode: after the part loop, 0x06010F6E calls the decoder (R4 CHA base,
# R5 offset table, R6 decode list, R7 count) through this literal; it writes
# 128 bytes per listed cell from DECODE_BUFFER, then 0x060134F4 moves them to
# VRAM by slot. Skipped when the frame's cells are already in VRAM.
DECODER = 0x06013B4A
DECODER_LITERAL = 0x06010FBC
DECODE_BUFFER = 0x06005000
CELL_BYTES = 128

# Colour: the overlay command's COLR is bank 510 in the stock word's mode.
# CRAM bank 510 is rewritten by DMA at most opponent loads (EXP-0051
# ram-* runs, never on screen), so the beret words are set at round init.
BANK = 0x510
SHADOW = 0x06053C0C  # CRAM shadow; 0x0601B500 loads a palette into both
COPY_SOURCE = 0x06054C0C  # ... the shadow and this second copy
# No game code wrote bank 510 in any EXP-0050 run (0x0601B500 wrote 6A0,
# 660, 710; 0x0603E268 wrote 1E0).

# Blob (masks and code): appended to PL1E_CHA.BIN, so it loads with each
# Cammy CHA into that side's slot. A fixed low-RAM home is not safe: P2 CHAs
# load verbatim at CHA_P2 and Gen's (455,625 bytes) reaches 0x002FFED9. CD
# loads arrive by DMA, so CPU write watches cannot see them.
CHA_BASES = 0x0604F35C  # u32 [P1 CHA base, P2 CHA base]; a mirror shares one
P1_OBJECT, P2_OBJECT = 0x0604F584, 0x0604F984
CHA_P1, CHA_P2 = 0x00200000, 0x00290B10
CHA_BYTES = 404_000  # the blob starts here, 4-aligned
SLOT_BYTES = CHA_P2 - CHA_P1  # 592,656: the P1 slot
P2_SLOT_END = 0x00300000  # end of low work RAM
BLOB_MAX = P2_SLOT_END - CHA_P2 - CHA_BYTES  # 51,920 bytes as P2

# Code caves (EXP-0049 step 7: unreferenced, unchanged in a live round).
CAVES = ((0x06049F6C, 0x06049FAC), (0x060498DC, 0x0604991C))  # 0.BIN stubs
