"""Give Cammy's Arcade fights the stock music of their stage (CAM-004).

The stage music request in 0.BIN chooses a stage index, reads the cue
table 0x0604998C[index] and passes the cue to 0x060193D6 (EXP-0005). The
stock branch at 0x0601F8CC uses index 20 (cue 3C, Cammy's theme) when
either fighter ID (0x0604F626, 0x0604FA26) is 1E. Otherwise it uses the
stage word 0x0604F3C4. In Versus and Training this is the stock rule for
Cammy. In Arcade it gives her theme on every stage (HW-001).

This build replaces the first 16 bytes of that branch with a call to a
42-byte routine and the routine's address. The routine clears T in
Arcade, where the Versus byte 0x0604F3B3 and the Training byte
0x0604F3B4 are both zero (EXP-0025 mode table). Then the stock stage-word
load at 0x0601F8E6 runs. In any other mode it repeats the stock test of
both fighter IDs against 1E. A match sets index 20, as stock does. Stock
fighters reach the stage word in every mode, as before. The remaining
stock bytes 0x0601F8DC..0x0601F8E5 can no longer be reached. Nothing
branches into 0x0601F8CE..0x0601F8E9 from outside the block. The block's
literals 0x0601F936, 0x0601F938 and 0x0601F968 have no other user.
"""

PROGRAM_BASE = 0x06008000

BRANCH = 0x0601F8CC
STOCK_BRANCH = bytes.fromhex(
    "D426"  # 0601F8CC mov.l @(0601F968),r4   0x0604F584
    "9032"  # 0601F8CE mov.w @(0601F936),r0   0x00A2
    "004C"  # 0601F8D0 mov.b @(r0,r4),r0      P1 ID 0x0604F626
    "600C"  # 0601F8D2 extu.b r0,r0
    "881E"  # 0601F8D4 cmp/eq #0x1E,r0
    "8904"  # 0601F8D6 bt 0601F8E2
    "902E"  # 0601F8D8 mov.w @(0601F938),r0   0x04A2
    "004C"  # 0601F8DA mov.b @(r0,r4),r0      P2 ID 0x0604FA26
)
# Unchanged context: the rest of the stock test, the index-20 exit, and the
# stage-word load that both exits rejoin.
STOCK_TAIL = (
    0x0601F8DC,
    bytes.fromhex("600C 881E 8B01 A002 EB14 E040 0B5D 60BD"),
)
# r5 = 0x0604F384 here (loaded at 0x0601F8BA), so the routine can index the
# mode bytes and fighter IDs from it.
STOCK_CONTEXT = (0x0601F8BA, bytes.fromhex("D529"))

CAVE = 0x0600BC80  # free FF bytes after the INT-001 animation wrapper
CAVE_END = 0x0600BD00  # EXP-0021 Gen Music cave
HOOK = bytes.fromhex(
    "D002"  # 0601F8CC mov.l @(0601F8D8),r0   Routine address.
    "400B"  # 0601F8CE jsr @r0                T = 1: keep the Cammy index.
    "0009"  # 0601F8D0 nop
    "8B08"  # 0601F8D2 bf 0601F8E6            Stage word (stock load).
    "A009"  # 0601F8D4 bra 0601F8EA
    "EB14"  # 0601F8D6 mov #20,r11            Index 20, cue 3C.
) + CAVE.to_bytes(4, "big")  # 0601F8D8

CODE = bytes.fromhex(
    "E02F"  # 0600BC80 mov #0x2F,r0           In: r5 = 0x0604F384.
    "015C"  # 0600BC82 mov.b @(r0,r5),r1      Versus byte 0x0604F3B3.
    "7001"  # 0600BC84 add #1,r0
    "005C"  # 0600BC86 mov.b @(r0,r5),r0      Training byte 0x0604F3B4.
    "201B"  # 0600BC88 or r1,r0
    "2008"  # 0600BC8A tst r0,r0
    "8B02"  # 0600BC8C bf 0600BC94            Not Arcade: the stock test.
    "000B"  # 0600BC8E rts
    "0008"  # 0600BC90 clrt                   Arcade: use the stage word.
    "0009"  # 0600BC92 nop
    "9007"  # 0600BC94 mov.w @(0600BCA6),r0   0x02A2
    "005C"  # 0600BC96 mov.b @(r0,r5),r0      P1 ID 0x0604F626.
    "881E"  # 0600BC98 cmp/eq #0x1E,r0
    "8902"  # 0600BC9A bt 0600BCA2
    "9004"  # 0600BC9C mov.w @(0600BCA8),r0   0x06A2
    "005C"  # 0600BC9E mov.b @(r0,r5),r0      P2 ID 0x0604FA26.
    "881E"  # 0600BCA0 cmp/eq #0x1E,r0
    "000B"  # 0600BCA2 rts                    T = either ID is 1E.
    "0009"  # 0600BCA4 nop
    "02A2"  # 0600BCA6 .word 0x02A2
    "06A2"  # 0600BCA8 .word 0x06A2
)


def _expect(data: bytes, address: int, want: bytes, what: str) -> None:
    offset = address - PROGRAM_BASE
    if data[offset : offset + len(want)] != want:
        raise ValueError(f"unexpected {what} bytes at {address:#010x}")


def patch_program(program: bytes) -> bytes:
    """Route the Cammy music test of 0.BIN through the Arcade check."""
    if CAVE + len(CODE) > CAVE_END:
        raise ValueError("the music routine exceeds its cave")
    _expect(program, *STOCK_CONTEXT, "stage music base")
    _expect(program, *STOCK_TAIL, "stage music tail")
    _expect(program, BRANCH, STOCK_BRANCH, "stage music branch")
    _expect(program, CAVE, b"\xff" * len(CODE), "music cave")
    edited = bytearray(program)
    for address, data in ((BRANCH, HOOK), (CAVE, CODE)):
        offset = address - PROGRAM_BASE
        edited[offset : offset + len(data)] = data
    return bytes(edited)
