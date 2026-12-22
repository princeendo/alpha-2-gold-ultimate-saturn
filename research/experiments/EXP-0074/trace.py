"""Log an ending's display state from work RAM, frame by frame (EXP-0074).

usage: trace.py FIGHTER-ID(decimal) [DUMP-FRAME ...]

Runs one stock ending from the EXP-0063 checkpoint in ENDINGS_EVIDENCE (the
core, BIOS and clear.state must be there) and prints, whenever they change:
the ten state bytes at the capture's base, the VDP2 register shadow
0x060539C0 (byte offset and value) and the colour banks of the palette
buffer 0x06053C0C. At each DUMP-FRAME it saves high work RAM as
ram-<ID>-<frame>.bin in the evidence folder. No sound is output.
"""

import ctypes as c
import os
import sys
from pathlib import Path

import numpy as np

fighter, dumps = int(sys.argv[1]), {int(a) for a in sys.argv[2:]}
sys.argv = sys.argv[:1]  # capture.py then only loads the core and checkpoint
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0063"))
import capture as cap  # noqa: E402

HIGH = cap.ram + 0x100000  # high work RAM 0x06000000, host-order words
SHADOW, CRAM = 0x539C0, 0x53C0C


def words(offset: int, count: int) -> np.ndarray:
    return np.frombuffer(c.string_at(HIGH + offset, 2 * count), "<u2").copy()


assert cap.core.retro_unserialize(cap.data, len(cap.data))
c.c_ubyte.from_address(cap.base + 0x91).value = fighter
out = Path(os.environ.get("ENDINGS_EVIDENCE", "local/evidence/EXP-0063"))
last_reg = last_cram = last_state = None
for t in range(16000):
    cap.core.retro_run()
    state = c.string_at(cap.base, 10)
    if state[4] >= 4:
        break
    if state != last_state:
        print(t, "state", state.hex())
        last_state = state
    reg = words(SHADOW, 0x90)
    if last_reg is not None and (reg != last_reg).any():
        changed = np.nonzero(reg != last_reg)[0]
        print(t, "vdp2", " ".join(f"+{2 * i:02X}={reg[i]:04X}" for i in changed))
    elif last_reg is None:
        print(
            t,
            "vdp2 all",
            " ".join(f"+{2 * i:02X}={v:04X}" for i, v in enumerate(reg) if v),
        )
    last_reg = reg
    cram = words(CRAM, 0x800).reshape(128, 16)
    if last_cram is not None and (cram != last_cram).any():
        banks = np.nonzero((cram != last_cram).any(1))[0]
        print(t, "cram banks", " ".join(f"{b:02X}" for b in banks))
    last_cram = cram
    if t in dumps:
        (out / f"ram-{fighter:02X}-{t:05}.bin").write_bytes(
            words(0, 0x80000).astype(">u2").tobytes()
        )
print("end", t)
