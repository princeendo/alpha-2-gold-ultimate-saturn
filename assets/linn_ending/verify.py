"""Validate the LIN-009 handoff without disc files or an emulator."""

import hashlib
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def check(ok, error):
    if not ok:
        raise ValueError(error)


def validate():
    data = json.loads((BASE / "story.json").read_text())
    script = (ROOT / "docs/linn_arcade_script.md").read_text()
    rows = re.findall(r"^\| ([RBE]\d+) \| (\w+) \| (.*?) \|$", script, re.M)
    check(len(rows) == 22, "script cue count")
    for scene, ids, total, width in [
        ("rival", [f"R{i}" for i in range(1, 6)], 1080, 32),
        ("final", [f"B{i}" for i in range(1, 6)], 1350, 32),
        ("ending", [f"E{i:02}" for i in range(1, 13)], 2940, 36),
    ]:
        cues = data[scene]
        check([c["id"] for c in cues] == ids, scene)
        check(sum(c["frames"] for c in cues) == total, scene)
        for c in cues:
            key, speaker, text = rows.pop(0)
            check(
                (key, speaker, text.split(" / "))
                == (c["id"], c["speaker"], c["lines"]),
                key,
            )
            check(c["frames"] > 0 and 1 <= len(c["lines"]) <= 3, key)
            check(
                all(line.isascii() and 0 < len(line) <= width for line in c["lines"]),
                key,
            )
            if scene == "ending":
                label = "" if speaker == "Narrator" else speaker + ": "
                check(text.startswith(label) and not text.startswith("Narrator:"), key)
    panels = ["01D2", "02F", "03D2", "04DB3-D"]
    check(
        [c["panel"] for c in data["ending"]]
        == [panels[i] for i in (0, 0, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3)],
        "panel order",
    )
    check(data["fps"] == 60 and data["portrait"] == "D", "preview settings")
    check(
        data["art"] == {"select": "C", "vs": "C", "victory": "C", "hud": "A"},
        "selected art",
    )
    hud = (BASE / "hud/A.txt").read_text().splitlines()
    check(len(hud) == 34, "HUD height")
    palette = hud[0].split()
    check(1 <= len(palette) <= 15, "HUD colour count")
    check(all(re.fullmatch("[0-9A-F]{6}", c) for c in palette), "HUD RGB")
    for line in hud[1:]:
        check(
            len(line) == 48 and all(int(c, 16) <= len(palette) for c in line), "HUD row"
        )
    for name in [*panels, "D", "C"]:
        portrait = name in ("C", "D")
        banks, tiles, folder = (3, 30, "dialogue") if portrait else (19, 84, "four")
        if name == "C":
            banks, tiles, folder = 3, 90, "roster"
        path = BASE / folder / f"{name}.txt"
        lines = path.read_text().splitlines()
        check(len(lines) == banks + tiles, name)
        sizes = []
        for row in lines[:banks]:
            words = [int(w, 16) for w in row.split()]
            check(
                1 <= len(words) <= 15 and all(0x8000 <= w <= 0xFFFF for w in words),
                name,
            )
            check(portrait or not any(w & 0x421 for w in words), name)
            sizes.append(len(words))
        for row in lines[banks:]:
            bank, chars = row.split()
            b = int(bank)
            check(0 <= b < banks and len(chars) == 256, name)
            check(
                all((0 if portrait else 1) <= int(c, 16) <= sizes[b] for c in chars),
                name,
            )
    for row in (BASE / "checksums.sha256").read_text().splitlines():
        digest, relative = row.split("  ")
        check(
            hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == digest,
            relative,
        )
    print("Verified 4 panels, portraits C and D, HUD A, 22 cues and source checksums.")


if __name__ == "__main__":
    validate()
