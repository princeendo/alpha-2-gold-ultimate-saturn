"""Check the pinned disc and EXP-0035 builder inputs before building 0.1.0."""

from pathlib import Path

from tools.disc.build_noop import COMPONENTS
from tools.disc.hash_source import identify_source
from tools.disc.make_patch import REPO_ROOT, SOURCE_DIR

# Relative paths keep this inventory portable across private archive restores.
INPUTS = {
    **{SOURCE_DIR / c.filename: (c.size_bytes, c.sha256) for c in COMPONENTS},
    Path("local/evidence/EXP-0003/track1-files.json"): (
        119217,
        "6ca4a98a20b75004bdada3fbaae1391ec43db884c5f70c7b62ead6fc9d8cf04e",
    ),
    Path("local/evidence/EXP-0005/final-isolated/run.wav"): (
        29568048,
        "dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59",
    ),
    Path("local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin"): (
        9728,
        "8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e",
    ),
}


def verify(root: Path, inputs: dict[Path, tuple[int, str]]) -> bool:
    valid = True
    for name, expected in inputs.items():
        try:
            actual = identify_source(root / name)
        except (ValueError, OSError) as error:
            print(f"Unavailable {name}: {error}")
            valid = False
            continue
        matches = (actual.size_bytes, actual.sha256) == expected
        status = "OK" if matches else "Mismatch"
        print(status, name, actual.size_bytes, actual.sha256)
        valid &= matches
    return valid


if __name__ == "__main__":
    raise SystemExit(0 if verify(REPO_ROOT, INPUTS) else 1)
