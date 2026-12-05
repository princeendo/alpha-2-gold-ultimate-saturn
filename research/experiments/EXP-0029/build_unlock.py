"""Make Cammy selectable without the stock unlock (CAM-005).

The stock game reads the unlock byte ``0x0600CC3A`` at three sites. Two of
them decide whether Cammy is offered:

- ``SELECT.Z`` ``0x06068FC8`` in the roster-table chooser. A clear byte
  branches to the stock-table exit at ``0x06068FEC``.
- ``0.BIN`` ``0x06014D6C`` in the Versus list setup. A clear byte stores
  zero in the list flags ``0x060635A5`` and skips the ``F0`` value that
  adds the CAMMY row.

Each branch is replaced by ``nop``, so both paths run as they do with the
byte set. The byte itself, its score-entry writer, its backup save and
load, and its third reader at ``0x0601FC5A`` are unchanged. The chooser
then continues into the EXP-0025 mode gate, which must already be in
place: Arcade and Training use Cammy's table, and Survival, Akuma and the
roster-based Versus keep the stock table.
"""

SELECT_BASE = 0x06066000
PROGRAM_BASE = 0x06008000
NOP = bytes.fromhex("0009")

# bt/s 0x06068FEC; its delay slot (mov.b @(r0,r2),r7) now runs in line.
CHOOSER_BRANCH = 0x06068FCE
STOCK_CHOOSER_BRANCH = bytes.fromhex("8D0D")
CHOOSER_CONTEXT = (0x06068FC8, bytes.fromhex("6130 E034 2118"))  # read and test
ARCADE_GATE_START = (0x06068FD2, bytes.fromhex("2EE8 8B0A"))  # EXP-0025 gate

# bt 0x06014E00 after mov.b @r3,r0; tst r0,r0.
VERSUS_BRANCH = 0x06014D70
STOCK_VERSUS_BRANCH = bytes.fromhex("8946")
VERSUS_CONTEXT = (0x06014D6C, bytes.fromhex("6030 2008"))


def _expect(data: bytes, base: int, address: int, want: bytes, what: str) -> None:
    offset = address - base
    if data[offset : offset + len(want)] != want:
        raise ValueError(f"unexpected {what} bytes at {address:#010x}")


def _nop(data: bytes, base: int, address: int, stock: bytes, what: str) -> bytes:
    _expect(data, base, address, stock, what)
    offset = address - base
    return data[:offset] + NOP + data[offset + len(NOP) :]


def patch_select(select: bytes) -> bytes:
    """Ignore the unlock byte in a SELECT.Z that carries the EXP-0025 gate."""
    _expect(select, SELECT_BASE, *CHOOSER_CONTEXT, "chooser read")
    _expect(select, SELECT_BASE, *ARCADE_GATE_START, "EXP-0025 gate")
    return _nop(
        select, SELECT_BASE, CHOOSER_BRANCH, STOCK_CHOOSER_BRANCH, "chooser branch"
    )


def patch_program(program: bytes) -> bytes:
    """Ignore the unlock byte in the Versus list setup of 0.BIN."""
    _expect(program, PROGRAM_BASE, *VERSUS_CONTEXT, "Versus read")
    return _nop(
        program, PROGRAM_BASE, VERSUS_BRANCH, STOCK_VERSUS_BRANCH, "Versus branch"
    )
