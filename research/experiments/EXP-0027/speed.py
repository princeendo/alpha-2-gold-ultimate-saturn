"""Report emulation speed for an EXP-0008 capture.sh run.

usage: speed.py RUN-DIR KEYS

capture.sh records until the last scheduled key plus 1.5 s of host time.
Without fast-forward, a real-time run records about that much audio, less
the emulator start-up. The ratio below 0.97 means the emulator fell
behind the host clock and the keys landed late in emulated time.
"""

import sys
import wave
from pathlib import Path


def main() -> None:
    run, keys = Path(sys.argv[1]), Path(sys.argv[2])
    last = max(int(line.split()[0]) for line in keys.read_text().splitlines())
    with wave.open(str(run / "run.wav")) as audio:
        recorded = audio.getnframes() / audio.getframerate()
    expected = last / 1000 + 1.5
    print(
        f"{run.name}: {recorded:.2f} s recorded / {expected:.2f} s = "
        f"{recorded / expected:.3f}"
    )


if __name__ == "__main__":
    main()
