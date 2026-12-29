"""Approved ART-018 tile sources and Cammy's shared scene transition."""

from hashlib import sha256
from pathlib import Path

ART = Path(__file__).resolve().parents[3] / "assets/cammy_ending/four"
IDS = ("01B", "02D", "03C", "04D")
ORIGINS = ((96, 800), (96, 32), (96, 288), (96, 544))


# Initial setup/wait, two middle setup/wait pairs, final setup, final wait and
# hold. Only the final wait enters credits.
SUBSTEPS = (0, 1, 2, 3, 2, 3, 2, 5, 6)


def panels(classic: bool = False):
    return [
        read(ART / f"{name}{'-classic' if classic and name != '02D' else ''}.txt")
        for name in IDS
    ]


def read(path: Path):
    """19 RGB555 banks, followed by 84 row-major 16x16 tiles."""
    lines = path.read_text().splitlines()
    palettes = [[int(w, 16) for w in row.split()] for row in lines[:19]]
    if len(lines) != 19 + 84 or any(not 1 <= len(p) <= 15 for p in palettes):
        raise ValueError(f"bad panel geometry: {path.name}")
    if any(not 0x8000 <= w <= 0xFFFF or w & 0x421 for p in palettes for w in p):
        raise ValueError(f"bad RGB444 colour: {path.name}")
    choices, indices = [], []
    for row in lines[19:]:
        bank, data = row.split()
        b = int(bank)
        pixels = [int(c, 16) for c in data]
        if not (
            0 <= b < 19
            and len(pixels) == 256
            and 1 <= min(pixels) <= max(pixels) <= len(palettes[b])
        ):
            raise ValueError(f"bad tile: {path.name}")
        choices.append(b)
        indices.append(pixels)
    return palettes, choices, indices


def check_routine(code: bytes) -> None:
    # The transition depends on specific literal pools and branch targets.
    expected = "ae0b3703939ca3c3a78444fe84ecfa0324e6a1b12d39a22febd9655178feb6a4"
    if sha256(code).hexdigest() != expected:
        raise ValueError("unexpected Bison ending routine")


def transition(code: bytes) -> bytes:
    # Offsets relative to the original routine at 060699CC. Scene 2's
    # prologue waits for the fade, saves r14, increments the substep and
    # clears old objects. Share it for scenes 2-4, without Bison's spawns.
    start = 0x9AE4 - 0x99CC
    body = bytes.fromhex(
        "D423 8544 4001 6E03"  # state 9B74, substep 3/5/7 >> 1 = scene 1/2/3
        "E304 33E8 4328 4318"  # r3 = (4 - scene) << 24: scroll 300/200/100
        "D521 D422 E070 0456"  # 9B7C x scroll; 9B80 shadow; NBG0 x
        "E074 0436 700C 0456"  # NBG0 y; NBG1 x
        "7004 E300 D21F 420B"  # 9B88 fade in
        "0436 64F2 B0B7 65E3"  # NBG1 y = 0; restore r4; BSR 9C82, r5=scene
        "A015 0009"  # branch 9B42, restore PR and r14
    )
    return code[:start] + body + code[start + len(body) :]
