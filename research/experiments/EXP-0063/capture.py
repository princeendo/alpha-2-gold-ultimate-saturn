"""Collect changes in the upper 160 scanlines of each stock Arcade ending.

Run from root with decimal IDs. The headless libretro frontend discards all
audio. Use a clean, private evidence folder: ENDINGS_EVIDENCE, or EXP-0063's.
It must hold the Beetle Saturn core (mednafen_saturn_libretro.*) and the BIOS.
"""

import ctypes as c
import os
import sys
from pathlib import Path

from PIL import Image

d = Path(os.environ.get("ENDINGS_EVIDENCE", "local/evidence/EXP-0063")).resolve()
core = c.CDLL(str(next(d.glob("mednafen_saturn_libretro.*"))))
u, p, b, i, s = c.c_uint, c.c_void_p, c.c_bool, c.c_int16, c.c_size_t
refs = []


def callback(name, result, *args):
    def wrap(fn):
        refs.append(c.CFUNCTYPE(result, *args)(fn))
        getattr(core, "retro_set_" + name)(refs[-1])

    return wrap


folder = bytes(d)


@callback("environment", b, u, p)
def env(cmd, data):
    if cmd in (9, 31, 30):
        c.cast(data, c.POINTER(c.c_char_p))[0] = folder
        return True
    if cmd == 10:
        print("format", u.from_address(data).value)
        return True
    if cmd == 3:
        b.from_address(data).value = True
        return True
    return False


@callback("video_refresh", None, p, u, u, s)
def video(ptr, w, h, pitch):
    global frame
    if ptr:
        frame = (ptr, w, h, pitch)


@callback("audio_sample_batch", s, p, s)
def audio(ptr, n):
    return n


@callback("audio_sample", None, i, i)
def sound(left, right):
    pass


@callback("input_poll", None)
def poll():
    pass


@callback("input_state", i, u, u, u, u)
def input_state(port, dev, index, key):
    return int(port == 0 and key == button)


button = -1
core.retro_init()


class Game(c.Structure):
    _fields_ = [("path", c.c_char_p), ("data", p), ("size", s), ("meta", p)]


cues = [*Path("local").glob("Alpha*/source/*.cue")]
cues += Path("local/disc_images/saturn_gold_us").glob("*.cue")
game = Game(bytes(cues[0].resolve()))
core.retro_load_game.restype = b
if not core.retro_load_game(c.byref(game)):
    raise ValueError("Cannot load disc")
if core.retro_get_memory_size(2) != 0x200000:
    raise ValueError("Unsupported memory layout")
core.retro_get_memory_data.restype = p

ram = core.retro_get_memory_data(2)


def grab():
    ptr, w, h, pitch = frame
    return Image.frombytes(
        "RGB", (w, h), c.string_at(ptr, pitch * h), "raw", "BGRX", pitch
    )


# Little-endian host words. High work RAM follows 1 MiB of low RAM.
base = ram + 0x14F364
check = d / "clear.state"
core.retro_serialize.restype = core.retro_unserialize.restype = b
if not check.exists():
    prev = None
    hit = False
    for t in range(14000):
        core.retro_run()
        st = c.string_at(base, 8)[::2]
        if t >= 1800:
            button = (3 if st[0] in (2, 11, 12) else 0) if t % 60 < 6 else -1
            if st != prev or t % 600 == 0:
                print(t, st.hex())
                grab().save(d / f"round{t}.png")
                prev = st
            if st == bytes([1, 2, 2, 1]) and not hit:
                hit = True
                c.memmove(ram + 0x14F9E0, bytes([1, 0, 1, 0]), 4)
                c.c_ubyte.from_address(ram + 0x14F3CC).value = 1
                if c.string_at(ram + 0x120460, 2) not in (
                    bytes([42, 137]),
                    bytes([9, 0]),
                ):
                    raise ValueError("Unexpected progression branch")
                c.memmove(ram + 0x120460, bytes([9, 0]), 2)
            if st != bytes([1, 2, 2, 1]):
                hit = False
            if st[:2] == bytes([1, 5]):
                break
    else:
        raise ValueError("no transition")
    buf = c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(buf, len(buf))
    check.write_bytes(buf.raw)
button = -1
data = check.read_bytes()
for fighter in map(int, sys.argv[1:]):
    assert core.retro_unserialize(data, len(data))
    out = d / f"art{fighter:02X}"
    out.mkdir(exist_ok=True)
    print("original", c.string_at(base + 0x90, 2).hex())
    c.c_ubyte.from_address(base + 0x91).value = fighter
    last = None
    for t in range(16000):
        core.retro_run()
        state = c.string_at(base, 10)
        if t % 600 == 0:
            print(fighter, t, state.hex())
        if state[4] >= 4:
            break
        if state[4] == 1:
            shot = grab()
            key = shot.crop((0, 0, 352, 160)).tobytes()
            if key != last:
                shot.save(out / f"{t:05}.png", compress_level=1)
                last = key
    print("end", fighter, t, state.hex())
