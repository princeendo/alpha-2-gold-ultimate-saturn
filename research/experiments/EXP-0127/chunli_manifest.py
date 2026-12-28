"""Match every frame of Chun-Li's fighter file to one of Linn's (LIN-001, EXP-0127).

Usage: chunli_manifest.py DISC_FILES_DIR AVSP_ZIP   (writes manifest.tsv beside this)

``FRAMES`` gives each stock frame entry of ``PL040.Z`` its replacement, ``SEQUENCES``
replaces the frames of a whole animation where the motion differs. Both hold
*AvP* frame addresses; ``/ops`` is an edit from ``option_a2.edit``. The kinds are:

- ``avsp_frame``: her frame as it is
- ``avsp_edit``: her frame through ``option_a2.edit``
- ``empty``: nothing is drawn (Chun-Li's kick blur)
- ``donor_gap_fill``: new art is needed. None is left, see the README.
"""

from __future__ import annotations

import csv
import struct
import sys
from functools import cache
from importlib import import_module
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
avsp = import_module("research.experiments.EXP-0127.avsp_decode")
a2 = import_module("research.experiments.EXP-0127.option_a2")
frame_set = import_module("research.experiments.EXP-0049.frame_set")
cha_codec = import_module("research.experiments.EXP-0049.cha_codec")
hooks = import_module("research.experiments.EXP-0051.beret_hooks")

BASE = 0x060A2C00
FRAME_BASE, FRAMES_END = 0xEB44, 0x105B0  # Z offsets of the frame entries
ARENA = 0x100000  # 0x02600000..0x026FFFFF
# Z offsets of the pointer tables (dispatch +0x54, +0x58, +0x10, +0x14, +0x18, +0x1C)
TABLES = (
    (0x8B14, "shot"), (0x8BEC, "end"), (0xCB68, "basic"), (0xCC68, "attack"),
    (0xCDE8, "hurt"), (0xCEA8, "held"), (0xCF68, "end"),
)  # fmt: skip

FRAMES = """
# stand (breathing is a bend of the knees), crouch
EB44=16F0F4 EB50=16F0F4/s1 EB70=16F0F4/s2 EB84=16F228 EB9C=16F21A EBB0=16F240
# walk forward and back; SEQUENCES has the order
EBC4=16F102 EBD0=16F110 EBE0=16F128 EBF0=16F136 EC00=16F14E EC10=16F166 EC20=16F184
EC34=16F19C EC44=16F1B4 EC58=16F1CC EC74=16F1E4 EC88=16F1FC EC9C=16F102 ECB8=16F110
# turn, standing and crouching
ECD4=170CF6 ECE0=16FFEA ECEC=16F0F4 ECF8=17105E ED08=17105E ED18=16F21A
# jump up, and the somersault
ED28=16F2DC ED34=16F2BE ED40=16F2A6 ED4C=16F28E
ED58=16F486 ED64=16F468 ED70=16F44A ED7C=16F42C ED88=16F408 ED94=16F3F0 EDA4=16F3CC
# guard: standing, crouching, in the air
EDB4=1700D4 EDC0=1700EC EDCC=1700D4/s14 EDD8=1700EC/s14 EDE4=16F28E EDF0=16F2A6
# round start and wins
EDFC=16FFEA EE2C=16FFF8 EE5C=170006 EE84=170014
EEC4=16FFC4 EEF8=16F258 EF38=16F270 EF70=16F28E EFA8=170006 EFE8=16FFF8 F020=170014
F058=16FFC4 F064=16FFD2 F074=16FFD2 F0A0=17013A F0AC=17016A F0B8=17016A F0C4=17016A
FFE8=16FCFC FFF4=16FDBA 10000=16FDCC 10014=16FD0A 10028=16FD3A 1003C=16FD52
# time over
F0D8=16FC90 F0E4=16FC90 F110=16FCC0 F140=16FCDE F154=16FCDE
# hit high, low, crouching
F170=16F4F4 F17C=16F512 F198=16F512 F1AC=16F52A
F2A0=16F548 F2AC=16F548 F2B8=16F556 F2C4=16F564
F3A0=17009E F3B0=170086 F3DC=17006E F410=17006E
# thrown and falling
F1C0=16FF16 F1F8=16FF16 F230=16F34E F268=16FF34 F2D0=16FF16 F308=16F8D0
F340=16F594 F370=16F594 F428=16FF16 F460=16FF16 F498=16FF34 F4D0=16FF34
F508=16F57C F514=16F3F0 F520=16F594 F52C=16F5B8 F538=16F5D0
F544=16F34E F56C=16F38A F59C=16F468 F5D4=16F650 F604=16F668
F6F0=16F57C F6FC=16F3F0 F708=16F594 F714=16F614 F744=16F62C F76C=16F650
F79C=16F408 F7B8=16F3F0 F7CC=16F3CC
# getting up, rolling, dizzy
F634=16F5E8 F640=16F606 F654=16F4A4 F660=16F4A4/r F66C=16F4A4/h,v F68C=16F4A4/r,h,v
F6AC=1700B6 F6B8=1700D4 F6C4=1700EC F6DC=1700D4
# standing LP, MP, HP, LK, MK, HK
F7E8=16F8EE F7F4=16F912 F810=16F8EE F824=16F6C8 F840=16F7EA
F854=16F766 F864=16F77E F878=16F79C F88C=17011C F89C=17013A F8A8=17016A F8BC=170152
F8C8=16FA8C F8D4=16FACA F8E4=16FACA F8F4=16FAE2 F900=16FAE2 F914=16FAFA F930=16FAFA
F950=16FB12 F974=16FAB2
# crouching LP, MP, HP, LK, MK, HK
F984=16F21A F990=17037A F99C=170344 F9B0=16FA0E F9C0=16FA26 F9D0=16FA74
F9E0=16F6B0 FA04=16F6C8 FA28=16F6D6 FA4C=1701DC FA58=170200 FA64=170218
FA70=1701C4 FAA0=170200 FAAC=170218 FAB8=170230 FAC4=170230 FAD0=1701DC FADC=16FC0C
# jumping LP, MP and HP, LK, MK, HK
FAE8=16FBE0 FAF4=16FBE0 FB00=16FBEE FB0C=17025A FB20=170278 FB34=170296
FB44=16FC60 FB50=16FC78 FB5C=16FC42 FB68=16FC60 FB74=16FC78 FB80=16FC24
FB8C=16FC60 FB98=16FC78 FBA4=16FC42 FBB0=16FC78 FBC4=16FC24
# throw
FBD8=1702B4 FBE4=1702D8 FBF8=170344 FC04=17037A
# Senkuu Zan (stock Hyakuretsukyaku)
FC10=16F730 FC38=16F748 FC64=16F766 FC90=16F77E FCB8=16F79C FCC4=16F7BA
# rising flip kick (stock Tenshoukyaku)
FCF8=16F808 FD08=16F816 FD14=16F82E FD20=16F84C FD38=16F864 FD44=16F882 FD50=16F89A
FD5C=16F8B2 FD74=16F8B2 FD88=16F8D0 FD94=16F38A
# Ground Cyclone (stock Spinning Bird Kick)
FDA8=170194 FDB4=1701AC FDC0=1701C4 FDCC=1701DC FDE0=170248 FDEC=170230 FDF8=170218
FE0C=170218 FE18=170200 FE24=1701EE FE30=1701EE
# Pulse Pistol (stock Kikouken)
FE3C=16FFC4 FE48=170CDA FE54=170C12 FE60=170B5E FE6C=170B5E FE78=170B82 FE84=170BA6
FE90=170C12
# stomp, wall jump, landing on the hands
FEAC=16FC78 FEB8=16F42C FEC8=16F408 FEE0=16FF52 FEF4=16FF8E FF00=16F4A4
# Pulse Barrage (stock Kikoushou)
FF0C=16FFC4 FF18=170A4A FF24=1709F2 FF30=170A6E FF3C=170AF2 FF50=170B5E FF64=170B82
FF88=170B82 FF94=170BA6
# Alpha Counter
FFAC=1700EC FFB8=1701DC FFC4=170200 FFD0=16FC0C FFDC=170230
# blur of Chun-Li's hands and feet
10050=- 1005C=- 10068=- 1007C=- 10088=- 10094=- 100A0=- 100B0=- 100BC=- 100C8=-
100DC=- 100E8=- 100F4=- 10100=- 1010C=- 10118=- 1012C=- 10138=- 1014C=-
# the bolt and its end, level and climbing
10158=087274 10164=087282 10170=087274 1017C=087282 10188=087274 10194=087282
101A0=087274 101AC=087282 101B8=087274 101C4=087282
101D0=093430 101DC=09343E 101E8=09344C 101FC=09345A 1020C=093472 10218=093472
10224=03026C 10230=03026C 1023C=03026C 10248=03026C 10254=03026C 10260=03026C
1026C=03026C 10280=03026C 1028C=03026C 102A4=03026C
102B0=093430 102BC=09343E 102C8=09344C 102D4=09345A 102E8=093472 102F4=093472
# muzzle flash
10300=09D28C 1030C=09D29A 10318=09D2A8 10324=09D2B6 10330=09D28C 10344=09D29A
10350=09D2A8 10360=09D2B6 1036C=09D28C 10378=09D29A 10384=09D2A8 10390=09D2B6
# barrage blast
1039C=08724A 103A8=0934F0 103CC=08724A 103E0=0934FE 103EC=08724A 103F8=0934F0
1040C=08724A 10418=0934FE 10424=08724A 10440=093430 1044C=09343E 1045C=09344C
10470=09345A 10490=093472 104B4=093472 104E4=093472 10510=08724A 10538=0934FE
10558=08724A 10580=0932A0 1058C=093368 105A4=0932A0
"""

WALK = (
    "16F102 16F110 16F128 16F136 16F14E 16F166"
    " 16F184 16F19C 16F1B4 16F1CC 16F1E4 16F1FC"
)
# animation (Z offset of its first record): a frame for each record
SEQUENCES = {
    0x92BC: WALK,
    0x934C: " ".join(WALK.split()[::-1]),
    0x94CC: "16F258 16F270 16F28E 16F2A6 16F2A6 16F2BE 16F2DC",
    0x958C: "16F258 16F2FA 16F318 16F330 16F34E 16F36C 16F38A 16F28E 16F2DC",
    0x9E38: "16F6C8 16F7EA 16F6F4 16F712 16F0F4",
    0x9E74: "16F766 16F77E 16F79C 16F7BA 16F7D2 16F0F4",
}


def mapping(text: str = FRAMES) -> dict[int, tuple[int | None, str]]:
    """Stock entry offset -> (her frame, ops)."""
    out: dict[int, tuple[int | None, str]] = {}
    for line in text.splitlines():
        for pair in "" if line.startswith("#") else line.split():
            stock, _, new = pair.partition("=")
            frame, _, ops = new.partition("/")
            if int(stock, 16) in out:
                raise ValueError(f"{stock} is there twice")
            out[int(stock, 16)] = (None if frame == "-" else int(frame, 16), ops)
    return out


def kind(frame: int | None, ops: str) -> str:
    return "empty" if frame is None else "avsp_edit" if ops else "avsp_frame"


def animations(z: bytes, starts: set[int]) -> dict[int, tuple[list[str], list[int]]]:
    """First record -> (names of its table slots, the records' frame entries)."""
    out: dict[int, tuple[list[str], list[int]]] = {}
    for (first, name), (end, _) in pairwise(TABLES):
        if name == "end":
            continue
        for slot, at in enumerate(range(first, end, 4)):
            p = struct.unpack_from(">I", z, at)[0] - BASE
            if p in out:
                out[p][0].append(f"{name}{slot:02X}")
                continue
            start, rows = p, []
            while True:
                count, flags, offset = struct.unpack_from(">HHh", z, p)
                if not 0 < count <= 0xFFF or FRAME_BASE + offset not in starts:
                    raise ValueError(f"no record at {p:X}")
                rows.append(FRAME_BASE + offset)
                p += 12
                if flags & 0x8000:
                    break
            out[start] = ([f"{name}{slot:02X}"], rows)
    return out


def art(rom: bytes, gfx: bytes, frame: int, ops: str) -> tuple[int, int, list]:
    x, y, pixels = avsp.draw(avsp.assembly(rom, frame)[0], gfx)
    return a2.convert(*a2.edit(x, y, a2.pens(pixels), ops))


def main() -> None:
    z = (Path(sys.argv[1]) / "PL040.Z").read_bytes()
    rom, gfx = avsp.load(Path(sys.argv[2]))
    entries = hooks.parse_entries(z, (FRAME_BASE, FRAMES_END))
    new = mapping()
    if set(new) != set(entries):
        raise SystemExit(f"unmapped or unknown: {sorted(set(new) ^ set(entries))}")
    moves = animations(z, set(entries))
    users: dict[int, list[str]] = {}
    for names, rows in moves.values():
        for entry in rows:
            users.setdefault(entry, []).extend(names)

    @cache
    def tiles(frame: int, ops: str) -> list[tuple[int, int, bytes]]:
        return a2.cells(*art(rom, gfx, frame, ops))

    with (HERE / "manifest.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "stock_entry",
                "stock_cells",
                "used_by",
                "kind",
                "avsp_frame",
                "edit",
                "cells",
            ]
        )
        for at, entry in entries.items():
            frame, ops = new[at]
            w.writerow(
                [
                    f"{at:05X}",
                    entry.total,
                    " ".join(dict.fromkeys(users.get(at, []))) or "unused",
                    kind(frame, ops),
                    f"{frame:06X}" if frame else "",
                    ops,
                    len(tiles(frame, ops)) if frame else 0,
                ]
            )
    for start, frames in SEQUENCES.items():
        if len(frames.split()) != len(moves[start][1]):
            raise SystemExit(f"{start:X} has {len(moves[start][1])} records")
    wanted = {v for v in new.values() if v[0]}
    wanted |= {(int(s, 16), "") for t in SEQUENCES.values() for s in t.split()}
    unique = {t for v in wanted for _, _, t in tiles(*v)}
    size = sum(len(cha_codec.encode_cell(t)) for t in unique)
    total = sum(len(tiles(*v)) for v in wanted)
    kinds = [kind(*v) for v in new.values()]
    print(len(entries), "entries,", len(moves), "animations")
    print({k: kinds.count(k) for k in sorted(set(kinds))})
    print(
        f"{len(wanted)} pictures, {total} cells, {len(unique)} different, {size} bytes"
    )
    everything = [
        f
        for f in avsp.scan(rom)
        if any(avsp.FIRST <= p.code <= avsp.LAST for p in avsp.assembly(rom, f)[0])
    ]
    unique |= {t for v in everything for _, _, t in tiles(v, "")}
    size = sum(len(cha_codec.encode_cell(t)) for t in unique)
    print(f"with all {len(everything)} of her frames: {size} bytes of {ARENA}")
    if size > ARENA:
        raise SystemExit("over the arena")


if __name__ == "__main__":
    main()
