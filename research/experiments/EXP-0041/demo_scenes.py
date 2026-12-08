"""List the stock pre-fight boss-demo scenes from the extracted disc files.

usage: demo_scenes.py DISC-FILES-DIR [--json OUT]

DISC-FILES-DIR holds the extracted Track 1 files (tools.disc.iso9660
--extract). For each fighter ID 00..1D the script reads the 0.BIN tables
the demo routine 0x06024528 uses and the record list of the fighter's
P1-side overlay PLxx0.Z (loaded at 0x060A2C00), and prints the rival,
final and Shin Akuma scenes: speaker byte, record flag byte and lines.

0.BIN tables (load address 0x06008000):
  0x0604B472[ID]  scene index (0..18)
  0x0604B5B0[ID]  rival fighter ID
  0x0604B5D0 + 5*index  final speaker string (00 human, 01 opponent, FF end)
  0x0604B62F + 5*index  rival speaker string
  0x0604B68E            Shin Akuma speaker string
Overlay: init code stores the record list in 0x0600C0A4 (slot 0) or
0x0600C1A4 (slot 1); the list literal is the pool word just before
0x0600C1A4. The demo starts the rival scene at list+0x60, the final at
list+0x70 and Shin Akuma at list+0x80. A record is a flag byte, three
zero bytes, a zero word and three line pointers.
"""

import json
import struct
import sys
from pathlib import Path

PROGRAM = 0x06008000
OVERLAY = 0x060A2C00
INDEX, RIVAL = 0x0604B472, 0x0604B5B0
SPEAKERS = {"rival": 0x0604B62F, "final": 0x0604B5D0, "shin": 0x0604B68E}
START = {"rival": 0x60, "final": 0x70, "shin": 0x80}


def scenes(files: Path) -> list[dict]:
    program = (files / "0.BIN").read_bytes()
    byte = lambda a: program[a - PROGRAM]  # noqa: E731
    out = []
    for fid in range(0x1E):
        name = f"PL{fid:02X}0.Z"
        data = (files / name).read_bytes() if (files / name).exists() else None
        entry = {
            "id": fid,
            "overlay": name if data else None,
            "index": byte(INDEX + fid),
            "rival_id": byte(RIVAL + fid),
        }
        if data:

            def u32(o: int, data: bytes = data) -> int:
                return struct.unpack_from(">I", data, o)[0]

            key = struct.pack(">I", 0x0600C1A4)
            at = data.index(key, 0, 0x400)
            lst = u32(at - 4) - OVERLAY
            entry["list"] = OVERLAY + lst
            for kind in ("rival", "final", "shin"):
                sp = SPEAKERS[kind] + (0 if kind == "shin" else 5 * entry["index"])
                msgs = []
                while not byte(sp) & 0x80:
                    rec = u32(lst + START[kind] + 4 * len(msgs)) - OVERLAY
                    lines = []
                    for k in range(3):
                        la = u32(rec + 8 + 4 * k) - OVERLAY
                        lines.append(data[la : data.index(b"\0", la)].decode("latin-1"))
                    msgs.append(
                        {
                            "speaker": byte(sp),
                            "flag": data[rec],
                            "record": OVERLAY + rec,
                            "lines": lines,
                        }
                    )
                    sp += 1
                entry[kind] = msgs
        out.append(entry)
    return out


def main() -> None:
    result = scenes(Path(sys.argv[1]))
    for e in result:
        print(
            f"== {e['id']:02X} {e['overlay']} index {e['index']:02X}"
            f" rival {e['rival_id']:02X}"
            + (f" list {e['list']:08X}" if e["overlay"] else "")
        )
        for kind in ("rival", "final", "shin"):
            for m in e.get(kind, []):
                text = " / ".join(x.strip() for x in m["lines"] if x.strip())
                print(f"  {kind:5} sp{m['speaker']} f{m['flag']} | {text}")
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(
            json.dumps(result, indent=1) + "\n"
        )


if __name__ == "__main__":
    main()
