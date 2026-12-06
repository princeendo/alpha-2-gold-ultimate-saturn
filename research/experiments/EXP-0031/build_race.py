"""Close the stage-overlay object-list race (CAM-004, EXP-0030 D-044).

Ten stage overlays, loaded at 0x06066000 and run from the main loop, add
stage objects to the dispatcher list in two steps: ``mov.w @r7,r3; add
#1,r3; mov.w r3,@r7`` raises the count at 0x06063EAC, and 60 instructions
later ``mov.w @r7,r0; add #-1,r0; shll2 r0; mov.l r5,@(r0,r10)`` stores the
object at ``list[count - 1]`` (list 0x06063EB0). Interrupts are open. If
VBlank-IN runs between the two, its dispatcher (0x0602E004) clears the
count, the store writes over the count word, and the next dispatch calls a
bad handler (EXP-0030).

This build keeps the 126-byte window at the same address and length and
masks interrupts across it:

- At the window start, ``stc.l sr,@-r15; stc sr,r0; or #0xF0,r0; ldc
  r0,sr`` saves SR and sets the interrupt mask to 15. r0 is dead there: the
  window's next use of r0 loads it.
- Words 0..9 (count increment and the first ``(n - 1) * 2`` index) are kept.
- Words 10..13 recompute ``(n - 1) * 4`` from ``@r4``. r0 already holds
  ``(n - 1) * 2`` and ``@r4`` has not changed, so ``shll r0`` replaces them.
- Word 14, ``mov.l @(r0,r1|r14),r5``, is kept.
- Words 15..18 recompute ``(n - 1) * 2``; ``shlr r0`` replaces them.
- Words 19..62, through the list store, are kept. They move 4 bytes
  earlier, and their one internal branch moves with its target.
- ``ldc.l @r15+,sr`` restores SR (mask and T; T is set again before its next
  read) and a ``nop`` fills the last word.

The ``bt`` before the window skips to its end, which does not move. No
branch or pointer outside the window targets its inside (EXP-0031 scan).
"""

OVERLAY_BASE = 0x06066000
# Window file offsets, found by the EXP-0031 scan of the stock overlays.
WINDOWS = {
    "ST01.Z": 0xF04,
    "ST04.Z": 0x934,
    "ST05.Z": 0xBA8,
    "ST07.Z": 0xBF4,
    "ST0C.Z": 0xF5C,
    "ST0D.Z": 0xD2C,
    "ST0E.Z": 0x102E,
    "ST0F.Z": 0x930,
    "ST10.Z": 0x11A8,
    "ST12.Z": 0x982,
}
STAGES = tuple(WINDOWS)
WORDS = 63  # 126 bytes

SKIP = 0x893E  # bt to the window end, just before the window
INCREMENT = (0x6371, 0x7301, 0x2731)  # count += 1
INDEX2 = (0x6041, 0x600D, 0x70FF, 0x4000)  # r0 = (@r4 - 1) * 2
BUMP = (0x036D, 0x7301, 0x0635)
INDEX4 = (0x6041, 0x600D, 0x70FF, 0x4008)  # r0 = (@r4 - 1) * 4
TABLE_LOADS = (0x051E, 0x05EE)  # mov.l @(r0,r1),r5 or @(r0,r14),r5
STORE = (0x6071, 0x70FF, 0x4008, 0x0A56)  # list[count - 1] = r5

MASK = (0x4F03, 0x0002, 0xCBF0, 0x400E)  # stc.l sr,@-r15 .. ldc r0,sr
SHLL = 0x4000
SHLR = 0x4001
RESTORE = 0x4F07  # ldc.l @r15+,sr
NOP = 0x0009


def _words(data: bytes) -> list[int]:
    return [int.from_bytes(data[i : i + 2], "big") for i in range(0, len(data), 2)]


def _branch_target(word: int, index: int) -> int | None:
    """Target word index of a bt/bf/bt.s/bf.s/bra/bsr at ``index``."""
    if word >> 8 in (0x89, 0x8B, 0x8D, 0x8F):
        disp = word & 0xFF
        return index + 2 + (disp - 0x100 if disp & 0x80 else disp)
    if word >> 12 in (0xA, 0xB):
        disp = word & 0xFFF
        return index + 2 + (disp - 0x1000 if disp & 0x800 else disp)
    return None


def _pc_relative(word: int) -> bool:
    return word >> 12 in (0x9, 0xD) or word >> 8 == 0xC7


def patch_window(window: bytes) -> bytes:
    """Return the masked form of one stock window, or raise ValueError."""
    if len(window) != 2 * WORDS:
        raise ValueError("window must be 126 bytes")
    w = _words(window)
    checks = (
        (w[0:3], list(INCREMENT)),
        (w[3:7], list(INDEX2)),
        (w[7:10], list(BUMP)),
        (w[10:14], list(INDEX4)),
        (w[15:19], list(INDEX2)),
        (w[59:63], list(STORE)),
    )
    if any(have != want for have, want in checks) or w[14] not in TABLE_LOADS:
        raise ValueError("unexpected race window bytes")
    for i in range(19, WORDS):
        if _pc_relative(w[i]):
            raise ValueError(f"PC-relative load at window word {i}")
        target = _branch_target(w[i], i)
        if target is not None and not 19 <= target < WORDS:
            raise ValueError(f"branch at window word {i} leaves the kept block")
    new = [*MASK, *w[0:10], SHLL, w[14], SHLR, *w[19:63], RESTORE, NOP]
    assert len(new) == WORDS
    return b"".join(x.to_bytes(2, "big") for x in new)


def patch_overlay(name: str, data: bytes) -> bytes:
    """Mask interrupts across the race window of one stock stage overlay."""
    offset = WINDOWS[name]
    if int.from_bytes(data[offset - 2 : offset], "big") != SKIP:
        raise ValueError(f"{name}: no skip branch before the race window")
    window = data[offset : offset + 2 * WORDS]
    try:
        masked = patch_window(window)
    except ValueError as error:
        raise ValueError(f"{name}: {error}") from None
    return data[:offset] + masked + data[offset + 2 * WORDS :]


def patch_stages(files: dict[str, bytes]) -> dict[str, bytes]:
    return {name: patch_overlay(name, files[name]) for name in STAGES}
