"""Contact sheets for the EXP-0065 audit and WINNER checks.

usage: sheets.py states OUT RUN-DIR LOG LABEL SECTION [RUN-DIR LOG LABEL SECTION ...]
       sheets.py winner OUT ZOOM RUN-DIR LOG [RUN-DIR LOG ...]
       sheets.py files OUT IMAGE [IMAGE ...]

``states``: for each group, the SECTION-th run in a cammy_checks.sh LOG (runs
start at ``start`` lines, counted from 1), the first ``LABEL-NNN.png`` of each
main state, captioned, six to a row, groups in order.
``winner``: the first WINNER (1.2.3.5) shot of each run side by side in OUT,
and their portrait heads (box 30..160, 0..90) at 3x in ZOOM.
``files``: the given images, captioned with their names, four to a row.
"""

import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

W, H, CAPTION, HEAD = 352, 240, 14, (30, 0, 160, 90)
STATE = re.compile(r"state (\d+) .*'main': \(([^)]*)\)")


def sections(log: Path) -> list[list[tuple[int, str]]]:
    runs: list[list[tuple[int, str]]] = []
    for line in log.read_text().splitlines():
        if line.startswith("start "):
            runs.append([])
        elif (m := STATE.match(line)) and runs:
            runs[-1].append((int(m.group(1)), m.group(2).replace(", ", ".")))
    return runs


def tile(shots: list[tuple[str, Path]], out: Path, cols: int = 6) -> None:
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * (H + CAPTION)), "white")
    for i, (caption, path) in enumerate(shots):
        x, y = (i % cols) * W, (i // cols) * (H + CAPTION)
        sheet.paste(Image.open(path).convert("RGB").resize((W, H)), (x, y + CAPTION))
        ImageDraw.Draw(sheet).text((x + 2, y), caption, fill="black")
    sheet.save(out)


def main() -> None:
    mode, out, args = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    shots: list[tuple[str, Path]] = []
    if mode == "states":
        for run, log, label, n in zip(*[iter(args)] * 4, strict=True):
            seen: set[str] = set()
            for number, main_state in sections(Path(log))[int(n) - 1]:
                path = Path(run) / f"{label}-{number:03d}.png"
                if main_state not in seen and path.exists():
                    seen.add(main_state)
                    shots.append((f"{main_state} {Path(run).name}/{path.name}", path))
        tile(shots, out)
    elif mode == "winner":
        zoom, args = Path(args[0]), args[1:]
        for run, log in zip(args[::2], args[1::2], strict=True):
            number = next(
                n for s in sections(Path(log)) for n, m in s if m == "1.2.3.5"
            )
            shots.append((Path(run).name, Path(run) / f"clear-{number:03d}.png"))
        tile(shots, out, cols=len(shots))
        heads = [Image.open(p).convert("RGB").crop(HEAD) for _, p in shots]
        w, h = HEAD[2] - HEAD[0], HEAD[3] - HEAD[1]
        sheet = Image.new("RGB", (len(heads) * w * 3, h * 3), "white")
        for i, head in enumerate(heads):
            sheet.paste(head.resize((w * 3, h * 3), Image.NEAREST), (i * w * 3, 0))
        sheet.save(zoom)
    elif mode == "files":
        tile([(Path(name).name, Path(name)) for name in args], out, cols=4)
        shots = [("", Path(name)) for name in args]
    else:
        raise SystemExit(__doc__)
    print(out, len(shots))


if __name__ == "__main__":
    main()
