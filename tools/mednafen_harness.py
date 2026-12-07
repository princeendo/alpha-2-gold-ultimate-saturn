"""Run a bounded, isolated Saturn smoke test and preserve its provenance."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path


def identity(path: Path) -> dict[str, object]:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return {
        "path": str(path.resolve()),
        "bytes": path.stat().st_size,
        "sha256": digest.hexdigest(),
    }


def cue_files(cue: Path) -> list[Path]:
    names = re.findall(
        r'^\s*FILE\s+(?:"([^"]+)"|(\S+))\s+\S+',
        cue.read_text(encoding="utf-8-sig"),
        re.I | re.M,
    )
    if not names:
        raise ValueError("CUE has no FILE entries")
    return [cue.parent / (quoted or bare) for quoted, bare in names]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mednafen", required=True, type=Path)
    parser.add_argument("--cue", required=True, type=Path)
    parser.add_argument("--bios", required=True, type=Path)
    parser.add_argument(
        "--output", required=True, type=Path, help="new private evidence directory"
    )
    parser.add_argument(
        "--cart", choices=("none", "extram1", "extram4"), default="none"
    )
    parser.add_argument("--seconds", type=float, default=20)
    args = parser.parse_args()
    if not 0 < args.seconds <= 3600:
        parser.error("--seconds must be greater than zero and at most 3600")
    emulator, cue, bios, output = (
        p.resolve() for p in (args.mednafen, args.cue, args.bios, args.output)
    )
    try:
        inputs = [emulator, cue, *cue_files(cue), bios]
        identities = [identity(path) for path in inputs]
        output.mkdir(parents=True, exist_ok=False)
        profile = output / "profile"
        (profile / "firmware").mkdir(parents=True)
        shutil.copyfile(bios, profile / "firmware" / "mpr-17933.bin")
        runtime = output / "runtime"
        runtime.mkdir()
        run_emulator = emulator
        if os.name == "nt":
            run_emulator = runtime / emulator.name
            shutil.copy2(emulator, run_emulator)
            for dll in emulator.parent.glob("*.dll"):
                shutil.copy2(dll, runtime / dll.name)
        command = [
            str(run_emulator),
            "-force_module",
            "ss",
            "-sound",
            "1",
            "-sound.volume",
            "0",
            "-ss.region_autodetect",
            "0",
            "-ss.region_default",
            "na",
            "-ss.cart",
            args.cart,
            str(cue),
        ]
        env = os.environ.copy()
        env["MEDNAFEN_HOME"] = str(profile)
        manifest: dict[str, object] = {
            "inputs": identities,
            "command": command,
            "mednafen_home": str(profile),
            "requested_seconds": args.seconds,
            "result": "starting",
        }
        manifest_path = output / "manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )
        start = time.monotonic()
        with (output / "mednafen.log").open("wb") as log:
            process = subprocess.Popen(
                command, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=output
            )
            try:
                code = process.wait(timeout=args.seconds)
                result = "exited"
            except subprocess.TimeoutExpired:
                process.terminate()
                try:
                    code = process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    code = process.wait()
                result = "timeout_terminated"
        manifest.update(
            result=result,
            exit_code=code,
            elapsed_seconds=round(time.monotonic() - start, 3),
            logs=[
                identity(p)
                for p in (
                    output / "mednafen.log",
                    runtime / "stdout.txt",
                    runtime / "stderr.txt",
                )
                if p.exists()
            ],
        )
        manifest_path.write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )
        print(f"{result}: inspect logs in {output}; process exit {code}")
        return 0 if result == "timeout_terminated" else 1
    except (OSError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
