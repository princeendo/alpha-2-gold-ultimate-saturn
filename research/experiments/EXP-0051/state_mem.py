"""Big-endian memory regions from a Mednafen save state (EXP-0051).

``region(state, "MAIN", "WorkRAMH")`` or ``("VDP1", "VRAM")``. The states
store 16-bit elements little-endian; NWD ``mcs_extract.py`` swaps them.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/memory"))
import mcs_extract as mcs  # noqa: E402


def region(state: Path, section: str, name: str) -> bytes:
    s = mcs.parse_state(Path(state).read_bytes())
    data = s.sections[section][name]
    return data if s.header.big_endian_data else mcs.swap_elements(data, 2)
