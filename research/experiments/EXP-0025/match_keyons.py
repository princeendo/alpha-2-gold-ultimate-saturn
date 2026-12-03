"""Attribute traced SCSP key-ons to sound banks on the pinned disc.

usage: match_keyons.py CATALOG CONTROL-LOG ACTION-LOG...

Each log comes from the EXP-0008 key-on trace build. Only key-ons after the
first replayed key (the F7 checkpoint load) count. A sample is named by the
SET file and offset that contain its exact bytes (SHA-256 checked). The
report lists, per action run, the samples whose (bank, offset) never
started in the control run.
"""

import hashlib
import json
import sys
from pathlib import Path


def disc_banks(catalog_path: Path) -> dict[str, bytes]:
    catalog = json.loads(catalog_path.read_text())
    banks = {}
    with Path(catalog["track"]).open("rb") as track:
        for entry in catalog["files"]:
            name = entry["path"].split(";")[0]
            if not name.endswith(".SET"):
                continue
            data = bytearray()
            for lsn in range(
                entry["lsn"], entry["lsn"] + (entry["size_bytes"] + 2047) // 2048
            ):
                track.seek(lsn * 2352 + 16)
                data.extend(track.read(2048))
            payload = bytes(data[: entry["size_bytes"]])
            if hashlib.sha256(payload).hexdigest() != entry["sha256"]:
                raise ValueError(f"disc file differs from catalog: {name}")
            banks[name] = payload
    return banks


def keyons(log: Path) -> list[dict[str, str]]:
    events, loaded = [], False
    for line in log.read_text(errors="replace").splitlines():
        if line.startswith("REPLAY_KEY "):
            loaded = True
        elif loaded and line.startswith("GOLD_SCSP_KEYON "):
            events.append(dict(f.split("=", 1) for f in line.split()[1:]))
    return events


def source(event: dict[str, str], banks: dict[str, bytes]) -> str:
    prefix = bytes.fromhex(event["prefix"])
    length = int(event["bytes"])
    found = []
    for name, data in banks.items():
        offset = data.find(prefix)
        while offset >= 0:
            sample = data[offset : offset + length]
            if hashlib.sha256(sample).hexdigest() == event["sha256"]:
                found.append(f"{name}+{offset:#x}")
            offset = data.find(prefix, offset + 1)
    return ",".join(found) or "not in any SET"


def main() -> None:
    banks = disc_banks(Path(sys.argv[1]))
    control = {source(e, banks) for e in keyons(Path(sys.argv[2]))}
    print(f"control: {len(control)} distinct samples: {sorted(control)}")
    for log in map(Path, sys.argv[3:]):
        events = keyons(log)
        print(f"{log.parent.name}: {len(events)} key-ons")
        for event in events:
            name = source(event, banks)
            flag = "  " if name in control else "+ "
            print(f"  {flag}{name} {event['bytes']} bytes sample={event['sample']}")


if __name__ == "__main__":
    main()
