"""Build the EXP-0025 Cammy Arcade image with a safe post-clear return.

A normal Arcade clear stores the winner's ID at 0x0604F3F4 and enters
ending mode. Its init routine 0x0602F93C passes that ID to the ending
resource loader 0x0600E430 and the ending sound table 0x0604EC6C. The next
substate jumps through the per-fighter script table 0x0604EBF4. All three
end after entry 1D. For Cammy's 1E the script entry is 0x00200022.

Each ENDINGxx.PAK also carries the shared credits background and font
(0x1820 bytes to 0x25E77000 and 0xCC00 bytes to 0xA5E40000 in every
fighter's transfer list), so the credits need one of them loaded.

This build redirects the loader call's only literal to a 28-byte routine.
IDs below 1E reach the stock loader unchanged. For a higher ID it stores
M. Bison's 0A as the ending ID, passes 0A to the stock loader, and sets
ending substate 2 (0x0604F368). The rest of the init routine runs as
stock with 0A, and the next frame runs the stock finish instead of an
ending script. Cammy's own ending content is deferred.

The skipped script normally leaves two states that the credits need. It
writes 000F to the display shadow words 0x060539E0 and 0x06053B00, which
enables the layers the credits draw on. It also ends with the screen faded
out and the fade state 0x06053702 idle. The init routine ends with a jump
to the fade-in 0x0601ACF2 through the literal 0x0602FA44. A 56-byte
routine replaces that literal. With either fighter ID of 1E or higher it
writes 000F to both shadow words and returns without starting the fade-in.
The finish's fade-out then runs as stock. Otherwise it jumps to the
fade-in unchanged.

Before each Arcade fight, 0x0601EA0C calls the stock secret-challenger
checks 0x060243A6 (Shin Akuma, ID 14) and 0x0602431C (per-fighter rival
table 0x0604B5B0). Either one sets flag 0x0604F408, and the pre-fight
loader 0x0600E2B4 then reads the 30-entry BDMUSxx.PAK name and transfer
tables by the human fighter's ID. Entry 1E is not a name, and the console
resets. A 44-byte guard skips both checks while either fighter's ID is 1E
or higher, so Cammy's route keeps its stock Charlie and Bison matches.

Every ordinary final match also sets 0x0604F408. 0x0601EB04 does this
before its two calls through the literal 0x0601EC3C, so each finalist
gets a BDMUSxx.PAK boss demo. A 52-byte routine replaces that literal.
For a fighter ID of 1E or higher it clears the flag and leaves through
the routine's own epilogue 0x0601EC12, as if the stock final-demo
conditions had failed. Cammy's pre-final demo content is deferred.

usage: build_clear.py SOURCE OUTPUT CATALOG PORTRAIT

The arguments are those of the EXP-0025 builder, which this script runs
with the extra 0.BIN changes.
"""

from importlib import import_module

arcade = import_module("research.experiments.EXP-0025.build_arcade")

LOADER = 0x0600E430
LOADER_LITERAL = 0x0602FA1C  # used only by the jsr at 0x0602F95A
STAND_IN = 0x0A  # M. Bison: ending pack, sound cue, and credits variant
CLEAR_CAVE = 0x0600BFE4  # 28 free bytes after the EXP-0025 victory cave
BRAF = 0x0600BFFA
CLEAR_CODE = bytes.fromhex(
    "E01E"  # 0600BFE4 mov #0x1E,r0          In: r4 = ending ID, r14 = 0x0604F384.
    "3402"  # 0600BFE6 cmp/hs r0,r4
    "8B06"  # 0600BFE8 bf 0600BFF8
    "E40A"  # 0600BFEA mov #0x0A,r4          Stand-in ID.
    "E070"  # 0600BFEC mov #0x70,r0
    "0E44"  # 0600BFEE mov.b r4,@(r0,r14)    Ending ID 0x0604F3F4.
    "61E3"  # 0600BFF0 mov r14,r1
    "71E4"  # 0600BFF2 add #-28,r1           Ending substate word 0x0604F368.
    "E202"  # 0600BFF4 mov #2,r2
    "2121"  # 0600BFF6 mov.w r2,@r1          Next frame runs the finish 0x0602F9C2.
    "9001"  # 0600BFF8 mov.w @(0600BFFE),r0
    "0023"  # 0600BFFA braf r0               Stock loader, returns to 0x0602F95E.
    "0009"  # 0600BFFC nop
) + (LOADER - (BRAF + 4)).to_bytes(2, "big")  # 0600BFFE .word 0x2432

# Pre-fight secret-challenger calls. The 0x060243A6 literal at 0x0601EAB8
# is shared with 0x0601E6D6 and stays. The 0x0602431C literal at 0x0601EABC
# is used only here and now points at the guard.
CHALLENGER_CALLS = 0x0601EA0C
STOCK_CHALLENGER_CALLS = bytes.fromhex("D32A 430B 64E3 D22A 420B 64E3")
HOOK_CHALLENGER_CALLS = bytes.fromhex(
    "D32A"  # 0601EA0C mov.l @(0601EAB8),r3   Shin Akuma check 0x060243A6.
    "D22B"  # 0601EA0E mov.l @(0601EABC),r2   Guard 0x0600BF10.
    "420B"  # 0601EA10 jsr @r2
    "64E3"  # 0601EA12 mov r14,r4             r4 = r14 = 0x0604F384.
    "0009"  # 0601EA14 nop
    "0009"  # 0601EA16 nop
)
RIVAL_CHECK = 0x0602431C
RIVAL_LITERAL = 0x0601EABC
GUARD = 0x0600BF10  # after the EXP-0021 Gen Music cave limit
GUARD_END = arcade.CAVE  # EXP-0025 victory cave
GUARD_CODE = (
    bytes.fromhex(
        "9010"  # 0600BF10 mov.w @(0600BF34),r0   0x02A2: P1 ID 0x0604F626.
        "01EC"  # 0600BF12 mov.b @(r0,r14),r1
        "E21E"  # 0600BF14 mov #0x1E,r2
        "3122"  # 0600BF16 cmp/hs r2,r1
        "890A"  # 0600BF18 bt 0600BF30
        "900C"  # 0600BF1A mov.w @(0600BF36),r0   0x06A2: P2 ID 0x0604FA26.
        "01EC"  # 0600BF1C mov.b @(r0,r14),r1
        "3122"  # 0600BF1E cmp/hs r2,r1
        "8906"  # 0600BF20 bt 0600BF30
        "4F22"  # 0600BF22 sts.l pr,@-r15
        "430B"  # 0600BF24 jsr @r3                Shin Akuma check.
        "0009"  # 0600BF26 nop
        "4F26"  # 0600BF28 lds.l @r15+,pr
        "D303"  # 0600BF2A mov.l @(0600BF38),r3
        "432B"  # 0600BF2C jmp @r3                Rival check, returns to 0601EA14.
        "64E3"  # 0600BF2E mov r14,r4
        "000B"  # 0600BF30 rts                    Skip both for ID 1E and above.
        "0009"  # 0600BF32 nop
        "02A2"  # 0600BF34 .word 0x02A2
        "06A2"  # 0600BF36 .word 0x06A2
    )
    + RIVAL_CHECK.to_bytes(4, "big")  # 0600BF38
)

# Final-match boss demo in 0x0601EB04 (called from 0x0601EA1E).
BASE_MAP = 0x060234DE  # base-fighter lookup 0x0604B472[ID]
BASE_MAP_LITERAL = 0x0601EC3C  # used only by 0x0601EBE4 and 0x0601EC04
DEMO_EPILOGUE = 0x0601EC12
DEMO_GUARD = 0x0600B990  # 0x0600B98C..0x0600B9FF is FF and unclaimed
DEMO_GUARD_END = 0x0600BA00  # EXP-0014 Rose hook
DEMO_GUARD_CODE = (
    bytes.fromhex(
        "9010"  # 0600B990 mov.w @(0600B9B4),r0   0x02A2: P1 ID 0x0604F626.
        "01EC"  # 0600B992 mov.b @(r0,r14),r1     r14 = 0x0604F384.
        "E21E"  # 0600B994 mov #0x1E,r2
        "3122"  # 0600B996 cmp/hs r2,r1
        "8906"  # 0600B998 bt 0600B9A8
        "900C"  # 0600B99A mov.w @(0600B9B6),r0   0x06A2: P2 ID 0x0604FA26.
        "01EC"  # 0600B99C mov.b @(r0,r14),r1
        "3122"  # 0600B99E cmp/hs r2,r1
        "8902"  # 0600B9A0 bt 0600B9A8
        "D006"  # 0600B9A2 mov.l @(0600B9BC),r0
        "402B"  # 0600B9A4 jmp @r0                Stock lookup, r4 unchanged.
        "0009"  # 0600B9A6 nop
        "9006"  # 0600B9A8 mov.w @(0600B9B8),r0   0x0084.
        "E100"  # 0600B9AA mov #0,r1
        "0E14"  # 0600B9AC mov.b r1,@(r0,r14)     Clear the boss-demo flag.
        "D004"  # 0600B9AE mov.l @(0600B9C0),r0
        "402B"  # 0600B9B0 jmp @r0                0x0601EB04 epilogue.
        "0009"  # 0600B9B2 nop
        "02A2"  # 0600B9B4 .word 0x02A2
        "06A2"  # 0600B9B6 .word 0x06A2
        "0084"  # 0600B9B8 .word 0x0084
        "FFFF"  # 0600B9BA (unused)
    )
    + BASE_MAP.to_bytes(4, "big")  # 0600B9BC
    + DEMO_EPILOGUE.to_bytes(4, "big")  # 0600B9C0
)

# Last jump of the ending init routine 0x0602F93C.
FADE_IN = 0x0601ACF2
FADE_IN_LITERAL = 0x0602FA44  # used only by the jmp at 0x0602F9B0
CREDITS_SETUP = 0x0600B9C4  # follows the boss-demo routine
CREDITS_SETUP_CODE = bytes.fromhex(
    "D108"  # 0600B9C4 mov.l @(0600B9E8),r1   P1 ID 0x0604F626.
    "E21E"  # 0600B9C6 mov #0x1E,r2
    "6010"  # 0600B9C8 mov.b @r1,r0
    "3022"  # 0600B9CA cmp/hs r2,r0
    "8906"  # 0600B9CC bt 0600B9DC
    "D107"  # 0600B9CE mov.l @(0600B9EC),r1   P2 ID 0x0604FA26.
    "6010"  # 0600B9D0 mov.b @r1,r0
    "3022"  # 0600B9D2 cmp/hs r2,r0
    "8902"  # 0600B9D4 bt 0600B9DC
    "D006"  # 0600B9D6 mov.l @(0600B9F0),r0
    "402B"  # 0600B9D8 jmp @r0                Stock fade-in.
    "0009"  # 0600B9DA nop
    "D105"  # 0600B9DC mov.l @(0600B9F4),r1
    "E00F"  # 0600B9DE mov #0x0F,r0
    "2101"  # 0600B9E0 mov.w r0,@r1           0x060539E0 = 000F.
    "D105"  # 0600B9E2 mov.l @(0600B9F8),r1
    "000B"  # 0600B9E4 rts                    No fade-in.
    "2101"  # 0600B9E6 mov.w r0,@r1           0x06053B00 = 000F.
    "0604F626"  # 0600B9E8
    "0604FA26"  # 0600B9EC
    "0601ACF2"  # 0600B9F0
    "060539E0"  # 0600B9F4
    "06053B00"  # 0600B9F8
)

stock_patch_program = arcade.patch_program


def patch_program(program: bytes) -> bytes:
    patched = bytearray(stock_patch_program(program))
    arcade.replace(
        patched, arcade.PROGRAM_BASE, CLEAR_CAVE, b"\xff" * len(CLEAR_CODE), CLEAR_CODE
    )
    arcade.replace(
        patched,
        arcade.PROGRAM_BASE,
        LOADER_LITERAL,
        LOADER.to_bytes(4, "big"),
        CLEAR_CAVE.to_bytes(4, "big"),
    )
    arcade.replace(
        patched, arcade.PROGRAM_BASE, GUARD, b"\xff" * len(GUARD_CODE), GUARD_CODE
    )
    arcade.replace(
        patched,
        arcade.PROGRAM_BASE,
        CHALLENGER_CALLS,
        STOCK_CHALLENGER_CALLS,
        HOOK_CHALLENGER_CALLS,
    )
    arcade.replace(
        patched,
        arcade.PROGRAM_BASE,
        RIVAL_LITERAL,
        RIVAL_CHECK.to_bytes(4, "big"),
        GUARD.to_bytes(4, "big"),
    )
    code = DEMO_GUARD_CODE
    arcade.replace(patched, arcade.PROGRAM_BASE, DEMO_GUARD, b"\xff" * len(code), code)
    arcade.replace(
        patched,
        arcade.PROGRAM_BASE,
        BASE_MAP_LITERAL,
        BASE_MAP.to_bytes(4, "big"),
        DEMO_GUARD.to_bytes(4, "big"),
    )
    code = CREDITS_SETUP_CODE
    arcade.replace(
        patched, arcade.PROGRAM_BASE, CREDITS_SETUP, b"\xff" * len(code), code
    )
    arcade.replace(
        patched,
        arcade.PROGRAM_BASE,
        FADE_IN_LITERAL,
        FADE_IN.to_bytes(4, "big"),
        CREDITS_SETUP.to_bytes(4, "big"),
    )
    return bytes(patched)


def main() -> None:
    if CLEAR_CAVE + len(CLEAR_CODE) > arcade.CAVE_END:
        raise ValueError("clear routine overflows the free program bytes")
    if GUARD + len(GUARD_CODE) > GUARD_END:
        raise ValueError("challenger guard overflows the free program bytes")
    if DEMO_GUARD + len(DEMO_GUARD_CODE) > CREDITS_SETUP:
        raise ValueError("credits routine overlaps the boss-demo routine")
    if CREDITS_SETUP + len(CREDITS_SETUP_CODE) > DEMO_GUARD_END:
        raise ValueError("credits routine overflows the free program bytes")
    if DEMO_GUARD + len(DEMO_GUARD_CODE) > DEMO_GUARD_END:
        raise ValueError("boss-demo routine overflows the free program bytes")
    arcade.patch_program = patch_program
    arcade.main()


if __name__ == "__main__":
    main()
