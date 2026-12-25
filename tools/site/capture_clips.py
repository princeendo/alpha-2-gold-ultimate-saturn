"""Capture and encode 3 looping gameplay clips for the GitHub Pages showcase.

Runs muted, off-screen Mednafen sessions via ``research/experiments/EXP-0028/launch.sh``
and encodes MP4 (H.264), WebM (VP9), and GIF fallback clips with ``ffmpeg``.
Raw frame sequences stay under ignored ``build/site_clips/``.

Usage:
    ./invenv.sh --with pillow==13.0.0 python -B -m tools.site.capture_clips \\
        [all|dramatic|cammy|zangief|encode]
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont  # type: ignore[import-not-found]

ROOT = Path(__file__).resolve().parents[2]
CLIPS_WORK = ROOT / "build" / "site_clips"
CLIPS_OUT = ROOT / "site" / "media" / "clips"

IMG_040 = ROOT / "build" / "EXP-0097" / "release"
IMG_050 = ROOT / "build" / "EXP-0102" / "release"
CUE_NAME = "Street Fighter Collection (USA) (Disc 2).cue"


def _load_play() -> Any:
    from importlib import import_module

    sys.path.insert(0, str(ROOT / "research/experiments/EXP-0093"))
    return import_module("play")


def _start_mednafen(run_dir: Path, image_dir: Path, cart: str) -> None:
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["GOLD_MEDNAFEN"] = str(
        ROOT / "research/experiments/EXP-0089/mednafen-icache.sh"
    )
    env["GOLD_CART"] = cart
    subprocess.run(
        [
            "bash",
            str(ROOT / "research/experiments/EXP-0028/launch.sh"),
            str(run_dir),
            str(image_dir / CUE_NAME),
        ],
        env=env,
        check=True,
    )


def _stop_mednafen(run_dir: Path) -> None:
    for pid_name in ("mednafen.pid", "fifo-holder.pid"):
        pid_file = run_dir / pid_name
        if pid_file.exists():
            try:
                pid = int(pid_file.read_text(encoding="utf-8").strip())
                os.kill(pid, signal.SIGTERM)
            except (ValueError, ProcessLookupError, PermissionError):
                pass
    time.sleep(0.5)
    for pid_name in ("mednafen.pid", "fifo-holder.pid"):
        pid_file = run_dir / pid_name
        if pid_file.exists():
            try:
                pid = int(pid_file.read_text(encoding="utf-8").strip())
                os.kill(pid, signal.SIGKILL)
            except (ValueError, ProcessLookupError, PermissionError):
                pass


def _run_timeline(
    p: Any, actions: list[tuple[str, int]], out_dir: Path, every: int = 2
) -> int:
    """Play a frame-accurate button timeline, holding continuous inputs properly."""
    active: str = "-"
    frame_idx = 0
    total_i = 0
    for key, dur in actions:
        if key != active:
            if active != "-":
                p.pad.keys(active, 0)
            if key != "-":
                p.pad.keys(key, 1)
            active = key
        for _ in range(dur):
            p.pad.advance(1)
            if total_i % every == 0:
                p.agent.screenshot(out_dir / f"frame-{frame_idx:04d}.png")
                frame_idx += 1
            total_i += 1
    if active != "-":
        p.pad.keys(active, 0)
    return frame_idx


def _capture_dramatic() -> None:
    """Ryu + Ken vs opponent in 0.5.0 Dramatic Battle (4 MiB)."""
    play_mod = _load_play()
    run_dir = CLIPS_WORK / "run-dramatic"
    out_dir = CLIPS_WORK / "frames-dramatic"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    _start_mednafen(run_dir, IMG_050, "extram4")
    try:
        p = play_mod.Play(run_dir)
        p.menu()
        p.row(6)  # Dramatic Battle
        p.pick("x", "00", "01")  # Ryu + Ken
        p.wait(4000)
        # Advance past round banner into live neutral.
        p.pad.advance(35)

        # Scripted action timeline: Hadouken, forward advance, fierce kick, Shoryuken!
        actions = [
            ("right", 10),
            ("down", 3),
            ("down+right", 3),
            ("right+x", 5),
            ("-", 28),
            ("right", 20),
            ("right+b", 6),
            ("-", 14),
            ("right+c", 6),
            ("-", 18),
            ("up+right", 12),
            ("b", 6),
            ("-", 22),
            ("down", 3),
            ("down+right", 3),
            ("right+z", 5),
            ("-", 34),
            ("right", 5),
            ("down", 3),
            ("down+right", 3),
            ("z", 5),
            ("-", 28),
        ]
        frame_idx = _run_timeline(p, actions, out_dir, every=2)
        print(
            f"dramatic: captured {frame_idx} frames (every 2nd frame), "
            f"state={p.state()}"
        )
    finally:
        _stop_mednafen(run_dir)


def _capture_cammy() -> None:
    """Classic Cammy (green suit, red beret, no super meter) in Arcade (0.4.0)."""
    play_mod = _load_play()
    run_dir = CLIPS_WORK / "run-cammy"
    out_dir = CLIPS_WORK / "frames-cammy"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    _start_mednafen(run_dir, IMG_040, "extram4")
    try:
        p = play_mod.Play(run_dir)
        p.menu()
        p.row(1)  # Arcade Mode
        p.pick(
            "x", "classic"
        )  # Classic Cammy (3rd Start on Bison cell), X = SSF2 green + red beret
        p.wait(4000)
        p.pad.advance(35)

        x1 = p.words(play_mod.P1 + 0x10, 1)[0]
        x2 = p.words(play_mod.P2 + 0x10, 1)[0]
        near = "right" if x1 < x2 else "left"
        actions = [
            (near, 18),
            ("b", 6),
            ("-", 14),
            ("down", 3),
            (f"down+{near}", 3),
            (f"{near}+b", 5),  # Spiral Arrow!
            ("-", 34),
            (near, 14),
            ("down", 3),
            (f"{near}+c", 5),
            ("-", 16),
            (near, 5),
            ("down", 3),
            (f"down+{near}", 3),
            ("c", 5),  # Cannon Spike!
            ("-", 38),
            (f"up+{near}", 10),
            ("c", 6),
            ("-", 28),
        ]
        frame_idx = _run_timeline(p, actions, out_dir, every=2)
        print(
            f"cammy: captured {frame_idx} frames (every 2nd frame), state={p.state()}"
        )
    finally:
        _stop_mednafen(run_dir)


def _capture_zangief_side(cart: str, out_dir: Path) -> None:
    """Versus P1 Zangief vs P2 Rose on RYU stage, capture 30 frames of standing jab."""
    play_mod = _load_play()
    run_dir = CLIPS_WORK / f"run-zangief-{cart}"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    _start_mednafen(run_dir, IMG_040, cart)
    try:
        p = play_mod.Play(run_dir)
        p.menu()
        p.row(2)  # Versus Mode
        p.until((1, 0), 600, 10)
        p.pad.advance(30)

        for _ in range(25):
            if p.byte(play_mod.P1 + 0xA2) == 0x10:
                break
            p.press("up", 12)
        else:
            raise RuntimeError(
                f"P1 Zangief not found (got {p.byte(play_mod.P1 + 0xA2):02X})"
            )
        for _ in range(25):
            if p.byte(play_mod.P2 + 0xA2) == 0x09:
                break
            p.press("2down", 12)
        else:
            raise RuntimeError(
                f"P2 Rose not found (got {p.byte(play_mod.P2 + 0xA2):02X})"
            )

        # Confirm fighters, mode, speed with A so P1 gets Stage Select.
        for _ in range(8):
            if p.words(play_mod.MAIN, 4)[:3] == (1, 1, 3):
                break
            p.press("a+2a", 25)
        p.pad.advance(20)
        # Move stage cursor (0x060635A7) to 0x01 (RYU) for identical stage.
        have = p.byte(0x060635A7)
        if have != 0x01:
            p.press("down", 15)
        p.press("a", 20)

        p.wait(4000)
        p.pad.advance(45)

        actions = [("-", 3), ("x", 3), ("-", 24)]
        count = _run_timeline(p, actions, out_dir, every=1)
        p1_id = p.byte(play_mod.P1 + 0xA2)
        p2_id = p.byte(play_mod.P2 + 0xA2)
        print(
            f"zangief-{cart}: captured {count} frames, ids=({p1_id:02X}, {p2_id:02X})"
        )
    finally:
        _stop_mednafen(run_dir)


def _compose_zangief() -> None:
    none_dir = CLIPS_WORK / "frames-zangief-none"
    ram4_dir = CLIPS_WORK / "frames-zangief-extram4"
    out_dir = CLIPS_WORK / "frames-zangief-compare"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    none_files = sorted(none_dir.glob("frame-*.png"))
    ram4_files = sorted(ram4_dir.glob("frame-*.png"))
    count = min(len(none_files), len(ram4_files))
    assert count > 0, "Missing zangief frames"

    w, h = 352, 240
    header_h = 30
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 13)
        font_sm = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 11)
    except OSError:
        font = ImageFont.load_default()
        font_sm = font

    from PIL import ImageChops

    for i in range(count):
        left = Image.open(none_files[i]).convert("RGB")
        right = Image.open(ram4_files[i]).convert("RGB")
        diff_box = (0, 70, 145, 220)
        diff_px = sum(
            1
            for p in ImageChops.difference(
                left.crop(diff_box), right.crop(diff_box)
            ).get_flattened_data()
            if any(c > 12 for c in p)
        )
        has_extra = diff_px > 50

        canvas = Image.new("RGB", (w * 2 + 4, h + header_h), (8, 11, 20))
        d = ImageDraw.Draw(canvas)
        # Left header
        d.rectangle((0, 0, w - 1, header_h - 1), fill=(26, 20, 26))
        d.text((12, 8), "NO CART (STOCK)  ·  5 POSES", fill=(235, 130, 130), font=font)
        # Divider
        d.rectangle((w, 0, w + 3, h + header_h), fill=(244, 185, 66))
        # Right header
        rh_fill = (16, 48, 44) if has_extra else (16, 30, 34)
        d.rectangle((w + 4, 0, w * 2 + 3, header_h - 1), fill=rh_fill)
        d.text(
            (w + 16, 8), "4 MiB RAM CART   ·  6 POSES", fill=(74, 222, 188), font=font
        )

        # Keep full native frame on each side for an honest side-by-side comparison.
        canvas.paste(left, (0, header_h))
        canvas.paste(right, (w + 4, header_h))

        if has_extra:
            d.rectangle(
                (w + 4, header_h, w * 2 + 3, header_h + h - 1),
                outline=(45, 212, 191),
                width=2,
            )
            px = w + 16
            py = header_h + 10
            d.rectangle(
                (px, py, px + 114, py + 20),
                fill=(10, 42, 38),
                outline=(45, 212, 191),
            )
            d.text(
                (px + 9, py + 4),
                "6TH POSE ACTIVE",
                fill=(167, 243, 208),
                font=font_sm,
            )

        # Subtle frame counter pill bottom center
        badge = f"FRAME {i + 1:02d}/{count:02d}"
        bx = w + 2 - 48
        by = header_h + h - 24
        d.rectangle(
            (bx, by, bx + 96, by + 18), fill=(8, 11, 20), outline=(244, 185, 66)
        )
        d.text((bx + 8, by + 3), badge, fill=(255, 244, 210), font=font_sm)

        canvas.save(out_dir / f"frame-{i:04d}.png")
    print(f"zangief-compare: composed {count} side-by-side frames")


def _encode_clip(
    frames_dir: Path,
    name: str,
    fps: int,
    mp4_scale: int,
    gif_fps: int,
    gif_width: int,
) -> None:
    CLIPS_OUT.mkdir(parents=True, exist_ok=True)
    pattern = str(frames_dir / "frame-%04d.png")
    mp4 = CLIPS_OUT / f"{name}.mp4"
    webm = CLIPS_OUT / f"{name}.webm"
    gif = CLIPS_OUT / f"{name}.gif"
    palette = CLIPS_WORK / f"{name}-palette.png"

    scale_filter = (
        f"scale=iw*{mp4_scale}:ih*{mp4_scale}:flags=neighbor"
        if mp4_scale > 1
        else "null"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(fps),
            "-i",
            pattern,
            "-vf",
            scale_filter,
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "20",
            "-movflags",
            "+faststart",
            str(mp4),
        ],
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(fps),
            "-i",
            pattern,
            "-vf",
            scale_filter,
            "-c:v",
            "libvpx-vp9",
            "-pix_fmt",
            "yuv420p",
            "-b:v",
            "0",
            "-crf",
            "30",
            str(webm),
        ],
        check=True,
    )
    gif_vf = f"fps={gif_fps},scale={gif_width}:-1:flags=neighbor"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(fps),
            "-i",
            pattern,
            "-vf",
            f"{gif_vf},palettegen=max_colors=128:stats_mode=diff",
            str(palette),
        ],
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(fps),
            "-i",
            pattern,
            "-i",
            str(palette),
            "-lavfi",
            f"{gif_vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3",
            str(gif),
        ],
        check=True,
    )
    for out in (mp4, webm, gif):
        print(f"clip  {out.relative_to(ROOT)} ({out.stat().st_size / 1024:.1f} KiB)")


def _make_contact_sheet(frames_dir: Path, out_path: Path, count: int = 8) -> None:
    files = sorted(frames_dir.glob("frame-*.png"))
    step = max(1, len(files) // count)
    picks = files[::step][:count]
    im0 = Image.open(picks[0]).convert("RGB")
    cols = 4
    rows = (len(picks) + cols - 1) // cols
    tw = min(360, im0.width)
    th = int(im0.height * tw / im0.width)
    sheet = Image.new("RGB", (cols * tw, rows * (th + 14)), (15, 15, 20))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(picks):
        im = Image.open(f).convert("RGB").resize((tw, th), Image.Resampling.NEAREST)
        x, y = (i % cols) * tw, (i // cols) * (th + 14)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th + 1), f.name, fill=(255, 255, 255))
    sheet.save(out_path)
    print(f"sheet {out_path.relative_to(ROOT)}")


def _encode_all() -> None:
    if (CLIPS_WORK / "frames-dramatic").exists():
        _encode_clip(
            CLIPS_WORK / "frames-dramatic",
            "dramatic-battle",
            fps=30,
            mp4_scale=2,
            gif_fps=12,
            gif_width=352,
        )
        _make_contact_sheet(
            CLIPS_WORK / "frames-dramatic", CLIPS_WORK / "sheet-dramatic.png"
        )
    if (CLIPS_WORK / "frames-cammy").exists():
        _encode_clip(
            CLIPS_WORK / "frames-cammy",
            "classic-cammy",
            fps=30,
            mp4_scale=2,
            gif_fps=12,
            gif_width=352,
        )
        _make_contact_sheet(CLIPS_WORK / "frames-cammy", CLIPS_WORK / "sheet-cammy.png")
    if (CLIPS_WORK / "frames-zangief-compare").exists():
        _encode_clip(
            CLIPS_WORK / "frames-zangief-compare",
            "zangief-jab-compare",
            fps=10,
            mp4_scale=1,
            gif_fps=10,
            gif_width=528,
        )
        _make_contact_sheet(
            CLIPS_WORK / "frames-zangief-compare", CLIPS_WORK / "sheet-zangief.png"
        )


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "dramatic"):
        _capture_dramatic()
    if mode in ("all", "cammy"):
        _capture_cammy()
    if mode in ("all", "zangief"):
        _capture_zangief_side("none", CLIPS_WORK / "frames-zangief-none")
        _capture_zangief_side("extram4", CLIPS_WORK / "frames-zangief-extram4")
        _compose_zangief()
    if mode in ("all", "encode"):
        _encode_all()


if __name__ == "__main__":
    main()
