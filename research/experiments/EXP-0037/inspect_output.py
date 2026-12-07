"""Inspect a patcher's output image against the release build (REL-002).

Usage: python -m research.experiments.EXP-0037.inspect_output OUTPUT.cue
    RELEASE-DIR STOCK-TRACK2 [--json OUT]

Read-only. It reports what the REL-002 gate asks about an official-patcher
rebuild:

- every CUE track: file, mode, start, sectors and length;
- the disc length (the sum of the CUE's files, plus the 2 s lead-in);
- the data track: sync, mode and address of every sector, and the MD5 of
  the disc header RetroAchievements hashes;
- every ISO 9660 file in the output compared by name, size and SHA-256 with
  the release build's Track 1 (a patcher may move files, so LBAs are only
  reported);
- the audio track: whether its CUE type is AUDIO and whether its bytes from
  INDEX 01 equal the stock Track 2's from its INDEX 01 (00:02:00).

Exits 1 when a gate condition fails.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

from tools.disc.iso9660 import RAW_SECTOR, Track, check_track, primary_volume, walk

FRAMES = 75
LEAD_IN_FRAMES = 150
CD_74_FRAMES = 74 * 60 * FRAMES
RA_MD5 = "ee7d1c9a5dd5dfbbfe3bcc1bede79fec"
TRACK1 = "Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
STOCK_PREGAP = 2 * FRAMES  # stock Track 2: INDEX 01 00:02:00


@dataclass
class CueTrack:
    number: int
    mode: str
    file: str
    indexes: dict[int, int]  # index number -> frame within the file


def msf(text: str) -> int:
    minute, second, frame = (int(part) for part in text.split(":"))
    return (minute * 60 + second) * FRAMES + frame


def parse_cue(text: str) -> list[CueTrack]:
    tracks: list[CueTrack] = []
    current_file = ""
    for line in text.splitlines():
        words = shlex.split(line)
        if not words:
            continue
        keyword = words[0].upper()
        if keyword == "FILE":
            current_file = words[1]
        elif keyword == "TRACK":
            tracks.append(CueTrack(int(words[1]), words[2].upper(), current_file, {}))
        elif keyword == "INDEX":
            if not tracks:
                raise ValueError("INDEX before TRACK")
            tracks[-1].indexes[int(words[1])] = msf(words[2])
    return tracks


def track_spans(tracks: list[CueTrack], sizes: dict[str, int]) -> list[tuple[int, int]]:
    """(first frame, end frame) of each track from INDEX 01 within its file."""
    spans = []
    for i, track in enumerate(tracks):
        start = track.indexes[1]
        following = tracks[i + 1] if i + 1 < len(tracks) else None
        if following is not None and following.file == track.file:
            end = min(following.indexes.values())
        else:
            end = sizes[track.file] // RAW_SECTOR
        spans.append((start, end))
    return spans


def iso_files(path: Path, offset_frames: int = 0) -> dict[str, tuple[int, int, str]]:
    """name -> (LSN, size, SHA-256) for every ISO 9660 file of a data track."""
    if offset_frames:
        raise ValueError("the data track must start at frame 0 of its file")
    out = {}
    with path.open("rb") as stream:
        track = Track(stream, path.stat().st_size)
        volume = primary_volume(track)
        root = int(str(volume["root_lsn"])), int(str(volume["root_size"]))
        for entry in walk(track, *root):
            if not entry.is_dir:
                data = track.read(entry.lsn, entry.size_bytes)
                digest = hashlib.sha256(data).hexdigest()
                out[entry.path] = (entry.lsn, entry.size_bytes, digest)
    return out


def sha256_range(path: Path, start: int, length: int) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        stream.seek(start)
        left = length
        while left > 0:
            chunk = stream.read(min(1 << 20, left))
            if not chunk:
                break
            digest.update(chunk)
            left -= len(chunk)
    return digest.hexdigest()


def inspect(cue: Path, release_dir: Path, stock_track2: Path) -> dict[str, object]:
    tracks = parse_cue(cue.read_text(errors="replace"))
    files = sorted({t.file for t in tracks})
    sizes = {name: (cue.parent / name).stat().st_size for name in files}
    spans = track_spans(tracks, sizes)
    failures: list[str] = []
    report_tracks = []
    for track, (start, end) in zip(tracks, spans, strict=True):
        report_tracks.append(
            {
                **asdict(track),
                "start_frame": start,
                "sectors": end - start,
                "seconds": round((end - start) / FRAMES, 2),
            }
        )
    total_frames = sum(sizes.values()) // RAW_SECTOR + LEAD_IN_FRAMES
    if total_frames > CD_74_FRAMES:
        failures.append(f"{total_frames} frames exceed a 74-minute disc")

    data = [t for t in tracks if t.mode.startswith("MODE1")]
    if len(data) != 1 or data[0].number != 1 or data[0].indexes[1] != 0:
        failures.append("expected one MODE1 Track 1 at frame 0 of its file")
        data_report: dict[str, object] = {}
    else:
        data_path = cue.parent / data[0].file
        data_sectors = spans[0][1] - spans[0][0]
        with data_path.open("rb") as stream:
            check = check_track(stream, data_sectors * RAW_SECTOR)
            stream.seek(16)
            header = stream.read(512)
        ra_md5 = hashlib.md5(header).hexdigest()
        if ra_md5 != RA_MD5:
            failures.append(f"disc header MD5 {ra_md5}")
        if check.bad_sync or check.non_mode1 or check.address_mismatch:
            failures.append(f"data track sector errors: {asdict(check)}")
        got = iso_files(data_path)
        want = iso_files(release_dir / TRACK1)
        content = {n: (s, h) for n, (_, s, h) in got.items()}
        expected = {n: (s, h) for n, (_, s, h) in want.items()}
        missing = sorted(set(expected) - set(content))
        extra = sorted(set(content) - set(expected))
        differ = sorted(
            n for n in set(expected) & set(content) if content[n] != expected[n]
        )
        moved = sorted(n for n in set(want) & set(got) if got[n][0] != want[n][0])
        if missing or extra or differ:
            failures.append(f"ISO files: {missing=} {extra=} {differ=}")
        data_report = {
            "file": data[0].file,
            "sectors": data_sectors,
            "check": asdict(check),
            "ra_md5": ra_md5,
            "iso_files": len(got),
            "missing": missing,
            "extra": extra,
            "differ": differ,
            "moved_count": len(moved),
            "moved_first": moved[:10],
        }

    audio = [t for t in tracks if t.number == 2]
    audio_report: dict[str, object] = {"present": bool(audio)}
    if not audio or audio[0].mode != "AUDIO":
        failures.append("Track 2 is missing or not AUDIO")
    else:
        index = tracks.index(audio[0])
        start, end = spans[index]
        stock_body = stock_track2.stat().st_size - STOCK_PREGAP * RAW_SECTOR
        got_body = (end - start) * RAW_SECTOR
        path = cue.parent / audio[0].file
        same = got_body == stock_body and sha256_range(
            path, start * RAW_SECTOR, got_body
        ) == sha256_range(stock_track2, STOCK_PREGAP * RAW_SECTOR, stock_body)
        if not same:
            failures.append("Track 2 audio from INDEX 01 differs from stock")
        audio_report.update(
            {
                "file": audio[0].file,
                "indexes": audio[0].indexes,
                "body_bytes": got_body,
                "stock_body_bytes": stock_body,
                "matches_stock": same,
            }
        )

    return {
        "cue": str(cue),
        "files": {
            n: {"size": sizes[n], "sha256": sha256_range(cue.parent / n, 0, sizes[n])}
            for n in files
        },
        "tracks": report_tracks,
        "total_frames": total_frames,
        "total_minutes": round(total_frames / FRAMES / 60, 2),
        "data": data_report,
        "audio": audio_report,
        "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("cue", type=Path)
    parser.add_argument("release_dir", type=Path)
    parser.add_argument("stock_track2", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    report = inspect(args.cue, args.release_dir, args.stock_track2)
    text = json.dumps(report, indent=1) + "\n"
    if args.json:
        args.json.write_text(text)
    sys.stdout.write(text)
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
