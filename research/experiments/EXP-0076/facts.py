"""Check the game state behind each ending still against the disc (EXP-0076).

usage: facts.py DISC-FILES-DIR RAM-DIR FRAMES-DIR INDEX-CSV STATE-DIR

Reads the dumps compose.py used and its STATE-DIR (state.csv, drawn/), and
writes STATE-DIR/facts.csv, one row per still:

  screen_pct   rows 0-159 of the drawn screen equal to the captured frame
               FRAMES-DIR/art<ID>/<frame>.png (frame and picture; no text)
  at_table     type 63 objects whose x, y, list, layer and colour word equal
               their entry of the object table at ENDING.Z 0x0607D674
  moved        type 63 objects that differ from their entry
  other        drawn objects of other types
  banks_disc   palette banks on screen that differ from the pack and whose 16
               colours are in ENDING.Z or 0.BIN, with the first address
  banks_made   such banks found in neither file (fades and cycles)
"""

import csv
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0074"))
import compose
import scenes


def main() -> None:
    disc, dumps, frames, state = (Path(sys.argv[k]) for k in (1, 2, 3, 5))
    files = {"Z": (disc / "ENDING.Z").read_bytes(), "0": (disc / "0.BIN").read_bytes()}
    bases = {"Z": compose.decode.ENDING_BASE, "0": compose.decode.PROGRAM_BASE}
    table = scenes.objects(files["Z"])
    with open(sys.argv[4], newline="") as stream:
        index = {row["file"]: row for row in csv.DictReader(stream)}
    with (state / "state.csv").open(newline="") as stream:
        stills = list(csv.DictReader(stream))
    rows, total = [], dict.fromkeys(("at_table", "moved", "other", "disc", "made"), 0)
    for still in stills:
        row = index[still["file"]]
        fighter, frame = row["ending"], int(row["frame"])
        shot = Image.open(frames / f"art{fighter}" / f"{frame:05}.png").convert("RGB")
        drawn = Image.open(state / "drawn" / still["file"]).convert("RGB")
        same = np.asarray(shot)[8:168] == np.asarray(drawn)[:160]
        ram = (dumps / f"ram-{fighter}-{frame - 2:05}.bin").read_bytes()
        late = (dumps / f"ram-{fighter}-{frame - 1:05}.bin").read_bytes()
        count = dict.fromkeys(("at_table", "moved", "other"), 0)
        for at in range(compose.SLOTS, compose.SLOTS + 40 * compose.SLOT, compose.SLOT):
            o = ram[at : at + compose.SLOT]
            if not (o[0] and o[1]) or o[4] == 2:
                continue
            x, y, colour = struct.unpack(">h2xh6xH", o[0x10:0x1E])
            entry = table[o[3]] if o[2] == 0x63 else None
            want = entry and (entry["x"], 0x100 - entry["y"], entry["list"])
            want = want and (*want, entry["layer"], entry["colour"])
            kind = "other" if not entry else "moved"
            count["at_table" if want == (x, y, o[9], o[14], colour) else kind] += 1
        found, made = [], []
        for bank in still["banks_not_pack"].split():
            start = compose.CRAM + 32 * int(bank, 16)
            hits = [(k, v.find(late[start : start + 32])) for k, v in files.items()]
            hits = [f"{bank}={k}:{bases[k] + at:08X}" for k, at in hits if at >= 0]
            (found if hits else made).append(hits[0] if hits else bank)
        share = round(100 * same.all(-1).mean(), 2)
        rows.append(
            [still["file"], share, *count.values(), *map(" ".join, (found, made))]
        )
        for key, value in count.items():
            total[key] += value
        total["disc"] += len(found)
        total["made"] += len(made)
    with (state / "facts.csv").open("w", newline="") as stream:
        sheet = csv.writer(stream)
        sheet.writerow(HEADER)
        sheet.writerows(rows)
    shares = [r[1] for r in rows]
    print(len(rows), "stills; whole screen rows 0-159 equal:", shares.count(100.0))
    print("lowest", min(shares), total)


HEADER = [
    "file",
    "screen_pct",
    "at_table",
    "moved",
    "other",
    "banks_disc",
    "banks_made",
]
if __name__ == "__main__":
    main()
