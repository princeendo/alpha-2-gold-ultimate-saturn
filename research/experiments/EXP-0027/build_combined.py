"""Build the INT-001 image with every verified prototype on one disc.

Each component patches the stock files through its own builder, which
checks the original bytes it replaces:

- ``rose``: EXP-0014 Rose and Zangief SETs and the stage-load hook.
- ``animation``: EXP-0017 4 MiB staging probe and EXP-0019 mirror wrapper.
- ``music``: EXP-0021 Gen Music option and the two arcade cue files.
- ``cammy``: EXP-0025 Arcade selection and WINNER screen, the EXP-0026
  clear routines, the EXP-0029 default unlock, and the EXP-0030 Arcade
  stage music.

The patched files are merged only if no two components write the same
byte. A component owns every byte it changes and every byte of each code
block it assembles, including bytes that happen to keep their stock
value. The new files are appended after the stock Track 1 data in one
pass, and the root directory and volume size are rewritten once.

In the prototype images the Rose hook (416 bytes at 0x0600BA00) and the
animation probe and wrapper (0x0600BA00 and 0x0600BA40) share program
bytes. ``--layout prototype`` keeps those addresses and stops at the
merge. The default ``combined`` layout moves the probe and wrapper to
0x0600BBC0 and 0x0600BC00, between the Rose hook and the Gen Music
selector at 0x0600BD00. Every other address is the prototype's.

usage: build_combined.py SOURCE OUTPUT CATALOG WAV PORTRAIT [--layout NAME]
                         [--unlock RULE] [--cammy-music RULE]
                         [--cammy-demo RULE] [--classic-cammy {on,off}]
                         [--cammy-ending {on,off}] [--select-cue {on,off}]
                         [--map-beret {on,off}] [--hud-beret {on,off}]
                         [--start-cue {on,off}] [--winner-beret {on,off}]
                         [--cammy-shin {on,off}] [--portrait-beret {on,off}]
                         [--figure-colours {on,off}] [--pose-berets {on,off}]
                         [--classic-ending {on,off}] [--ending-palettes {on,off}]
                         [--four-panels {on,off}] [--confirm-beret {on,off}]
                         [--colours {on,off}] [--map-side {on,off}]
                         [--start-cycle {on,off}] [--ending-pace {slow,stock}]
                         [--gen-gain DB] [--[no-]gen-limiter]
                         [--cammy-wav WAV]

WAV is the EXP-0005 arcade recording used by EXP-0021. PORTRAIT holds the
Cammy roster cells used by EXP-0025. ``--unlock default`` offers Cammy
from a cold boot (CAM-005). ``--unlock earned`` keeps the stock score-entry
unlock (``--cammy-demo skip --unlock earned --cammy-music theme --gen-gain 0``
reproduces the EXP-0027 image). ``--cammy-music stage`` (the
default) gives her Arcade fights their stage's stock music (CAM-004,
EXP-0030) and masks interrupts across the object-list race in ten stage
overlays (EXP-0031), which EXP-0030 reached with 4 MiB.
``--cammy-music theme`` keeps the stock rule, her theme in every fight, and
with ``--cammy-demo skip --gen-gain 0`` reproduces the EXP-0029 image.
``--cammy-demo final`` (the default) shows Bison's dialogue before her
Arcade final, and gives her Dhalsim as the mid-boss rival, from her own
BDMUS1E.PAK (CAM-008, CAM-009; EXP-0042, EXP-0043). ``--cammy-demo
skip`` keeps the EXP-0026 skip and reproduces the v0.1.0 release image.
``--gen-gain DB`` (BGM-003, EXP-0033) scales the arcade Gen PCM by DB
decibels before encoding. The default, 10.41 dB, matches the arcade body's
loudness to the Saturn body. ``--gen-limiter`` (the default) limits the few
peaks the gain pushes past -0.1 dBFS. With ``--no-gen-limiter`` a gain that
would clip any sample stops the build before output. ``--gen-gain 0``
with ``--cammy-demo skip`` reproduces the EXP-0032 image.
``--cammy-wav WAV`` (CAM-023, EXP-0058) takes the user's own MAME recording
of X-Men vs. Street Fighter cue 1C (pinned in ``EXP-0058/cammy_cue.py``),
adds it as ``S3E0``/``S3E1`` and makes Gen Music's Arcade setting swap
Cammy's cue ``3C`` for ``3E`` as well as Gen's ``12`` for ``3D``. Without
it the image is unchanged.
``--linn-ending-wav WAV`` (LIN-012, EXP-0147) gives Linn's ending a tune of one's own,
as ``S400``. Without it she has Ken's.
``--classic-cammy on`` (the default with ``--cammy-demo final``) adds
classic Cammy (CAM-015, EXP-0048): the EXP-0047 hooks in ``0.BIN``,
``SELECT.Z`` and ``PLAYER.Z``, applied inside the cammy component after
the unlock. It needs ``--cammy-demo final``, which claims only the 20-byte
demo guard and leaves 0x0600B9A4..0x0600B9C3 for the Versus cave. Classic
with ``skip`` is refused. ``--classic-cammy off`` leaves her out (it gave
the EXP-0045 image until the later defaults below).
``--cammy-ending on`` (the default with ``--cammy-demo final``) gives
Cammy's Arcade clear her own ending (CAM-006, EXP-0054): the panels
and text in Bison's ending scenes, from a grown ``ENDING0A.PAK`` and
``ENDING.Z`` and six repointed table literals, and restores the stock pack
loader and credits fade-in that the EXP-0026 stand-in replaced.
``--cammy-ending off`` keeps the stand-in (it gave the EXP-0051 image until
the later defaults below).
``--select-cue on`` (the default with classic Cammy) shows classic Cammy on
the select screen (CAM-018, EXP-0056): a grown ``SELECT.Z`` gives her
portrait and small sprite beret banks of their own, red with the arcade suit
greens when the classic mark is set. ``--select-cue off`` with
``--cammy-shin off`` and ``--ending-palettes off`` reproduces the EXP-0054 image.
``--map-beret on`` (default with ``--select-cue on``) gives classic Cammy her
red beret on the next-battle map (CAM-019, EXP-0059): the EXP-0051 overlay
dispatcher in ``0.BIN`` also accepts the map figure's base ``0x8800``, read
as P1. ``--map-beret off`` keeps EXP-0051's dispatcher.
``--hud-beret on`` (default with ``--select-cue on``) gives classic Cammy her
red beret in the timer portrait (CAM-020, EXP-0060): the fight HUD block in
``0.BIN`` draws its eight sprites from a table and, after a classic side's
face, draws the face's rows 0-11 again through a look-up table that sends
the beret indices to the R2 bank. ``--hud-beret off`` keeps the stock block.
``--start-cue on`` (the default with ``--select-cue on``) plays the roster's
Start sound on the press that turns Alpha Cammy into classic Cammy (CAM-024,
EXP-0061): stock queues it only when the fighter byte changes, and classic
keeps ``1E``. It is appended to the grown ``SELECT.Z``. ``--start-cue off``
keeps that press silent.
``--winner-beret on`` (the default with ``--select-cue on``) gives classic Cammy
her green suit and red beret on the WINNER screen (CAM-027, EXP-0065): her
``CDMWUS1E.PAK`` layout puts the beret cells and one eye cell on banks of
their own, and the merged address code of the portrait palette loader in
``0.BIN`` fills them, with the classic colours from the pack's data chunk
when the classic mark is set and the loader took its RAM-mode (human
winner) entry; on the VRAM-mode entry (CPU winner, ``0x0604630D`` non-zero
or challenger) she keeps her stock colours. ``--winner-beret off`` keeps her stock
WINNER portrait.
``--cammy-shin on`` (the default with ``--cammy-demo final``) lets a Cammy
Arcade run reach the stock Shin Akuma check before each fight (CAM-010,
EXP-0066): two ``nop`` replace the test in ``challenger_guard`` that sent
ID ``1E`` to the rival check alone. ``--cammy-shin off`` keeps that test.
``--portrait-beret on`` (the default with ``--select-cue on``) gives classic
Cammy her green suit and red beret on the VS screen and in the Arcade pre-fight
exchanges (CAM-032, CAM-028; EXP-0067): the beret cells of ``STDEMO.PAK``'s and
``BDMUS1E.PAK``'s portrait records move to banks of their own, both files hold
the classic colours, and the two palette loaders in ``0.BIN`` pick them when
the classic mark is set. ``--portrait-beret off`` keeps her stock colours there;
with ``--figure-colours off``, ``--pose-berets off``, ``--classic-ending off`` and
``--ending-palettes off`` it reproduces the EXP-0066 image.
``--figure-colours on`` (the default with ``--select-cue on``) gives classic
Cammy her green suit and red beret on the continue, GAME OVER and name-entry
figure (CAM-030, CAM-029; EXP-0068): ``CONT.Z`` holds her dimmed palette and the
reds after its palette table, and the figure's palette routine in ``0.BIN``
loads them when the classic mark is set (the beret needs an overlay in the
pose shown). ``--figure-colours off`` keeps the
stock routine and, with ``--pose-berets off``, ``--classic-ending off`` and
``--ending-palettes off``, reproduces the EXP-0067 image.
``--pose-berets on`` (the default with ``--select-cue on``) gives classic Cammy's
thrown and "lost" poses the red beret overlay too (CAM-033, EXP-0069).
``--pose-berets off``, with ``--classic-ending off`` and ``--ending-palettes off``,
reproduces the EXP-0068 image.
``--classic-ending on`` (the default with ``--select-cue on`` and
``--cammy-ending on``) shows classic Cammy's green suit and red beret in her
ending panels (CAM-031, EXP-0070): ``ENDING0A.PAK`` also holds the
recoloured panels, and a stub before the pack loader picks them when the
classic mark is set. ``--classic-ending off`` shows both looks the blue panels;
with ``--ending-palettes off`` it reproduces the EXP-0069 image.
``--ending-palettes on`` (the default with ``--cammy-ending on``) keeps the
palettes that Cammy's ending panels do not use in place (CAM-034, EXP-0071):
EXP-0054 moved them by up to nine colours. ``--ending-palettes off`` reproduces
the EXP-0070 image.
``--four-panels on`` (default with ``--ending-palettes on``) loads the approved
indexed artwork for each look and splits the twelve messages across four
pictures (CAM-036, EXP-0083). Use ``--four-panels off`` to reproduce EXP-0071.
``--confirm-beret on`` (the default with ``--select-cue on``) gives classic Cammy
her green suit and red beret after she is confirmed, until the first fight
(CAM-037, EXP-0085): the confirm pose's records in ``SELECT.Z`` skip the
``--map-beret`` dispatcher, and an unused cell in ``SELECT.PAK`` and
``SELECT_S.PAK`` holds her beret. ``--confirm-beret off`` reproduces the
EXP-0083 image; the reproductions named above need it too.
``--colours on`` (the default when every feature in ``COLOUR_NEEDS`` is on, so an
older recipe that turns one off is unchanged) gives each Cammy six fight colours,
one per button (CAM-021, EXP-0086), also shown on the select screen after the
confirm, maps, VS, exchanges, WINNER, continue, name entry and endings.
``--colours off`` reproduces the EXP-0085 image, release 0.2.0. ``--map-side off``
keeps the map's beret on P1's mark for either side, as in release 0.3.0 (CAM-038).
``--start-cycle off`` keeps the stock count of six Start presses on Bison's square,
as in releases up to 0.4.0 (CAM-039). ``--ending-pace stock`` gives each message of
Cammy's ending Bison's 192 frames, as in those releases, not 352 (CAM-040).
``--gallery TRACK1`` adds the pictures of the 1996 Saturn Alpha 2 disc, whose Track 1 it
names, for Gold's leftover viewer (GAL-001, EXP-0111), and with ``--dramatic`` a GALLERY
row on Mode Select in place of its heading (EXP-0112).
``--branding ultimate`` puts ULTIMATE in place of GOLD on the title, the loading
screen and in the credits' first line (ULT-001 to ULT-003, EXP-0124, EXP-0125).
"""

import argparse
import hashlib
import json
import shutil
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path

from tools.disc import build_noop
from tools.linn_addon import recipe as recipes

PROGRAM = "0.BIN"
PROGRAM_BASE = 0x06008000
USER = 2048

CAMMY_FILES = ("SELECT.Z", "PL1E0.Z", "PL1E1.Z")
# Stage overlays whose object-list race EXP-0031 closes (EXP-0031 STAGES).
STAGE_FILES = (
    "ST01.Z", "ST04.Z", "ST05.Z", "ST07.Z", "ST0C.Z",
    "ST0D.Z", "ST0E.Z", "ST0F.Z", "ST10.Z", "ST12.Z",
)  # fmt: skip
WANTED = {
    PROGRAM,
    "OPTION.Z",  # music
    "PL090.SET",  # rose
    "PL091.SET",
    "PL100.SET",
    "PP10_CHA.BIN",  # animation
    "PL1F0.Z",
    "PL09_CHA.BIN",
    *CAMMY_FILES,
    "SELECT.PAK",  # the confirm pose's beret cell (CAM-037, EXP-0085)
    "SELECT_S.PAK",
    "PL1E_CHA.BIN",  # classic Cammy's beret (CAM-017, EXP-0051)
    "CDMWUS0A.PAK",
    "BDMUS09.PAK",  # cammy demo (CAM-008): Rose's and Bison's packs
    "BDMUS0A.PAK",
    "BDMUS08.PAK",  # Birdie's pack, the base of Cammy's (CAM-009, EXP-0043)
    "BDMUS0F.PAK",  # Dhalsim's pack (checked against Birdie's chunk 3)
    "CLDEMOW.Z",
    "PLAYER.Z",  # classic Cammy (CAM-015, EXP-0048)
    "PLAYER.COL",  # Dramatic Battle (DRA-006, EXP-0093)
    "ENDING.Z",  # Cammy's ending (CAM-006, EXP-0054)
    "ENDING0A.PAK",
    "STDEMO.PAK",  # classic Cammy on the VS screen (CAM-032, EXP-0067)
    "CONT.Z",  # her continue and name-entry figure (CAM-030, EXP-0068)
    *STAGE_FILES,
}

# Probe and wrapper start addresses for the animation component.
LAYOUTS = {
    "prototype": (0x0600BA00, 0x0600BA40),
    "combined": (0x0600BBC0, 0x0600BC00),
}

# Cammy unlock rules: offered from a cold boot, or after the stock unlock.
UNLOCKS = ("default", "earned")

# Cammy's Arcade music: the stage's cue with the EXP-0031 stage race fix
# (CAM-004), or the stock theme rule.
CAMMY_MUSIC = ("stage", "theme")

# Cammy's pre-final demo (CAM-008, EXP-0042): Bison's dialogue before her
# Arcade final, or the EXP-0026 skip (the v0.1.0 release image).
CAMMY_DEMO = ("final", "skip")

# Arcade Gen level (BGM-003, EXP-0033): the gain that matches the Saturn
# body's BS.1770 loudness, with the peak limiter for the peaks it clips.
GEN_GAIN = 10.41
GEN_LIMITER = True

# Classic Cammy (CAM-015, EXP-0048): on by default with --cammy-demo final.
CLASSIC_CAMMY = ("on", "off")

# Cammy's ending (CAM-006, EXP-0054): on by default with --cammy-demo final.
CAMMY_ENDING = ("on", "off")
ENDING_PANELS = tuple(
    Path(__file__).resolve().parents[3] / f"assets/cammy_ending/cammy-{n}.png"
    for n in (1, 2, 3)
)


def resolve_classic(demo: str, classic: str | None) -> bool:
    if classic is None:
        return demo == "final"
    if classic not in CLASSIC_CAMMY:
        raise ValueError(f"unknown classic Cammy rule {classic!r}")
    if classic == "on" and demo != "final":
        raise ValueError("classic Cammy needs --cammy-demo final")
    return classic == "on"


@dataclass
class Component:
    name: str
    files: dict[str, bytes]  # patched stock files, same length as stock
    blocks: list[tuple[int, int]] = field(default_factory=list)  # 0.BIN code
    additions: list[tuple[str, bytes, str]] = field(default_factory=list)


class Conflict(ValueError):
    pass


def runs(offsets: list[int]) -> Iterator[tuple[int, int]]:
    """Group sorted offsets into inclusive (first, last) runs."""
    start = previous = None
    for offset in offsets:
        if previous is not None and offset == previous + 1:
            previous = offset
            continue
        if start is not None and previous is not None:
            yield start, previous
        start = previous = offset
    if start is not None and previous is not None:
        yield start, previous


def claims(name: str, stock: bytes, patched: bytes, blocks) -> set[int]:
    if len(stock) != len(patched):
        raise ValueError(f"{name} changes the stock extent")
    owned = {i for i, (a, b) in enumerate(zip(stock, patched, strict=True)) if a != b}
    for address, length in blocks:
        offset = address - PROGRAM_BASE
        if offset < 0 or offset + length > len(stock):
            raise ValueError(f"code block {address:#010x} is outside {name}")
        owned.update(range(offset, offset + length))
    return owned


def merge(stocks: dict[str, bytes], components: list[Component]) -> dict[str, bytes]:
    """Combine component patches, refusing any byte claimed twice."""
    merged = {}
    problems = []
    for filename, stock in stocks.items():
        owner: dict[int, str] = {}
        output = bytearray(stock)
        for component in components:
            if filename not in component.files:
                continue
            patched = component.files[filename]
            blocks = component.blocks if filename == PROGRAM else []
            for offset in sorted(claims(filename, stock, patched, blocks)):
                if offset in owner:
                    problems.append((filename, owner[offset], component.name, offset))
                else:
                    owner[offset] = component.name
                    output[offset] = patched[offset]
        if output != stock:
            merged[filename] = bytes(output)
    if problems:
        lines = []
        pairs = sorted({(f, a, b) for f, a, b, _ in problems})
        for filename, first, second in pairs:
            offsets = [
                o for f, a, b, o in problems if (f, a, b) == (filename, first, second)
            ]
            base = PROGRAM_BASE if filename == PROGRAM else 0
            spans = ", ".join(
                f"{base + lo:#010x}..{base + hi:#010x}" for lo, hi in runs(offsets)
            )
            lines.append(f"{filename}: {first} and {second} both claim {spans}")
        raise Conflict("\n".join(lines))
    return merged


def with_constants(module, values: dict[str, int], action: Callable[[], object]):
    saved = {name: getattr(module, name) for name in values}
    try:
        for name, value in values.items():
            setattr(module, name, value)
        return action()
    finally:
        for name, value in saved.items():
            setattr(module, name, value)


def rose(files: dict[str, bytes]) -> Component:
    builder = import_module("research.experiments.EXP-0014.build_native")
    hook = import_module("research.experiments.EXP-0014.native_hook")
    banks = builder.prepare_banks(files)
    payloads: dict[str, bytes] = {}
    for order in banks:
        for bank in order:
            if payloads.setdefault(bank.name, bank.payload) != bank.payload:
                raise ValueError(f"inconsistent shared payload for {bank.name}")
    return Component(
        "rose",
        {PROGRAM: hook.patch_program(files[PROGRAM], banks)},
        [(hook.CAVE, len(hook.assemble_hook(banks)))],
        [(name, data, "PL090.SET;1") for name, data in sorted(payloads.items())],
    )


def animation(files: dict[str, bytes], probe: int, wrapper: int) -> Component:
    staging = import_module("research.experiments.EXP-0017.build_probe")
    anim = import_module("research.experiments.EXP-0019.build_anim")

    def build():
        probe_code = staging.assemble_hook()
        # The wrapper build rewrites the probe's last literal, the cart offset.
        literal = probe + len(probe_code) - 4
        program = with_constants(
            anim,
            {"WRAPPER": wrapper, "OFFSET_LITERAL": literal},
            lambda: anim.patch_program(files[PROGRAM]),
        )
        wrapper_code = with_constants(anim, {"WRAPPER": wrapper}, anim.assemble_wrapper)
        return program, [(probe, len(probe_code)), (wrapper, len(wrapper_code))]

    program, blocks = with_constants(staging, {"CAVE": probe}, build)
    return Component("animation", {PROGRAM: program}, blocks)


def music(
    files: dict[str, bytes],
    wav: Path,
    gain_db: float = 0.0,
    limiter: bool = False,
    cammy_wav: Path | None = None,
) -> Component:
    selector = import_module("research.experiments.EXP-0021.build_selector")
    pair = import_module("research.experiments.EXP-0007.build_pair")
    cammy = cammy_wav is not None
    program, option, _ = selector.patch_program(
        files[PROGRAM], files["OPTION.Z"], cammy
    )
    code, _ = selector.assemble_selector(files["OPTION.Z"], cammy)
    payloads = pair.arcade.render(wav, gain_db, limiter, right_first=True)
    templates = [name.decode() for name in pair.LAST_MUSIC]
    names = [name.decode().split(";")[0] for name in pair.NEW_MUSIC]
    additions = list(zip(names, payloads, templates, strict=True))
    if cammy:
        theme = import_module("research.experiments.EXP-0058.cammy_cue")
        cammy_payloads = pair.arcade.render(
            cammy_wav, theme.GAIN_DB, True, theme.CUE, right_first=True
        )
        additions += zip(theme.NAMES, cammy_payloads, theme.TEMPLATES, strict=True)
    return Component(
        "music",
        {PROGRAM: program, "OPTION.Z": option},
        [(selector.CAVE, len(code))],
        additions,
    )


def cammy(
    files: dict[str, bytes],
    portrait: Path,
    unlock: str,
    rule: str = CAMMY_MUSIC[0],
    demo: str = CAMMY_DEMO[0],
    classic: bool = False,
    winner_beret: bool = False,
    shin: bool = False,
    portrait_beret: bool = False,
) -> Component:
    if demo not in CAMMY_DEMO:
        raise ValueError(f"unknown Cammy demo rule {demo!r}")
    if classic and demo != "final":
        raise ValueError("classic Cammy needs --cammy-demo final")
    if winner_beret and not classic:
        raise ValueError("the WINNER beret needs classic Cammy")
    if portrait_beret and not classic:
        raise ValueError("the VS and exchange beret needs classic Cammy")
    if shin and demo != "final":
        raise ValueError("the Shin Akuma check needs --cammy-demo final")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    clear = import_module("research.experiments.EXP-0026.build_clear")
    opened = import_module("research.experiments.EXP-0029.build_unlock")
    staged = import_module("research.experiments.EXP-0030.build_music")
    race = import_module("research.experiments.EXP-0031.build_race")
    arcade.check_frame_offset(files[arcade.CLDEMOW])
    layout_path = Path(arcade.__file__).with_name("cammy_portrait_layout.json")
    cells = arcade.portrait_cells(
        portrait.read_bytes(), json.loads(layout_path.read_text())
    )
    if winner_beret:
        winner = import_module("research.experiments.EXP-0065.winner_beret")
        winner_cells = winner.winner_cells(cells)
        pack, lines = arcade.build_pack(
            files[arcade.BISON_PACK], files[PROGRAM], winner_cells
        )
        pack = winner.patch_pack(pack, files[PROGRAM])
    else:
        pack, lines = arcade.build_pack(files[arcade.BISON_PACK], files[PROGRAM], cells)
    _, xfer = arcade.pack_transfers(files[PROGRAM])
    victory, _ = arcade.victory_cave(xfer)
    extra_files = []
    extra_blocks = []
    guard_length = len(clear.DEMO_GUARD_CODE)
    if demo == "final":
        pack_demo = import_module("research.experiments.EXP-0042.demo_pack")
        build_demo = import_module("research.experiments.EXP-0042.build_demo")
        consts = import_module("research.experiments.EXP-0042.constants")
        cropped = pack_demo.crop(cells)
        if portrait_beret:
            face = import_module("research.experiments.EXP-0067.portrait_beret")
            cropped = face.demo_cells(cropped, cells)
        stock = pack_demo.stock_inputs(files)
        block, addresses = pack_demo.layout_block(
            consts.LAYOUT_BASE,
            pack_demo.own_layout(cropped),
            stock["final"],
            stock["rival"],
            stock["shin"],
            stock["box"],
        )
        demo_pack = pack_demo.build_demo_pack(
            stock["birdie"],
            b"".join(cell for *_, cell in cropped),
            stock["palette96"],
            block,
        )
        if portrait_beret:
            human = pack_demo.human_block(stock["palette96"])
            demo_pack = face.demo_colours(demo_pack, human, files[PROGRAM])
        code, address, code2, address2 = build_demo.assemble_cave(addresses, shin)
        extra_blocks = [(address, len(code))]
        if code2:
            extra_blocks.append((address2, len(code2)))
        extra_files = [(consts.CAMMY_PACK, demo_pack, consts.CAMMY_PACK_TEMPLATE)]
        # The EXP-0042 patch starts from the stock program and includes
        # EXP-0026's; the later patches touch other bytes (merge checks).
        program = build_demo.patch_program(files[PROGRAM], addresses, shin)
        # The rest of the 52-byte guard is stock FF; the Versus cave may use it.
        guard_length = len(build_demo.GUARD_CODE)
    else:
        program = clear.patch_program(files[PROGRAM])
    patched = {
        PROGRAM: program,
        arcade.SELECT: arcade.patch_select(files[arcade.SELECT]),
    }
    for name, base in arcade.OVERLAYS.items():
        patched[name] = arcade.patch_quotes(files[name], base, lines)
    if unlock == "default":
        patched[PROGRAM] = opened.patch_program(patched[PROGRAM])
        patched[arcade.SELECT] = opened.patch_select(patched[arcade.SELECT])
    elif unlock != "earned":
        raise ValueError(f"unknown unlock rule {unlock!r}")
    extra = []
    if rule == "stage":
        patched[PROGRAM] = staged.patch_program(patched[PROGRAM])
        patched.update(race.patch_stages(files))
        extra = [(staged.BRANCH, len(staged.HOOK)), (staged.CAVE, len(staged.CODE))]
    elif rule != "theme":
        raise ValueError(f"unknown Cammy music rule {rule!r}")
    if classic:
        # Last, after the unlock: H1b/H1c rewrite SELECT.Z bytes it changes.
        patch = import_module("research.experiments.EXP-0048.classic")
        hooks = patch.classic_hooks()
        names = (PROGRAM, arcade.SELECT, "PLAYER.Z")
        patched.update(patch.apply({n: patched.get(n, files[n]) for n in names}, hooks))
        extra.extend(patch.program_blocks(hooks))
    blocks = [
        (arcade.CAVE, len(victory)),
        (clear.CLEAR_CAVE, len(clear.CLEAR_CODE)),
        (clear.GUARD, len(clear.GUARD_CODE)),
        (clear.DEMO_GUARD, guard_length),
        (clear.CREDITS_SETUP, len(clear.CREDITS_SETUP_CODE)),
        *extra,
        *extra_blocks,
    ]
    return Component(
        "cammy",
        patched,
        blocks,
        [(arcade.CAMMY_PACK, pack, "CDMWUS12.PAK;1"), *extra_files],
    )


def build_components(
    files: dict[str, bytes],
    wav: Path,
    portrait: Path,
    layout: str,
    unlock: str = UNLOCKS[0],
    cammy_music: str = CAMMY_MUSIC[0],
    cammy_demo: str = CAMMY_DEMO[0],
    gen_gain: float = GEN_GAIN,
    gen_limiter: bool = GEN_LIMITER,
    classic_cammy: bool = False,
    cammy_wav: Path | None = None,
    winner_beret: bool = False,
    cammy_shin: bool = False,
    portrait_beret: bool = False,
) -> list[Component]:
    probe, wrapper = LAYOUTS[layout]
    return [
        rose(files),
        animation(files, probe, wrapper),
        music(files, wav, gen_gain, gen_limiter, cammy_wav),
        cammy(
            files,
            portrait,
            unlock,
            cammy_music,
            cammy_demo,
            classic_cammy,
            winner_beret,
            cammy_shin,
            portrait_beret,
        ),
    ]


def pack(rows: list[bytes]) -> list[bytes]:
    """Directory records in order, whole records per zero-padded sector."""
    sectors, data = [], bytearray()
    for row in rows:
        if len(data) + len(row) > USER:
            sectors.append(bytes(data.ljust(USER, b"\0")))
            data = bytearray()
        data += row
    return [*sectors, bytes(data.ljust(USER, b"\0"))]


def append_files(
    track,
    additions: list[tuple[str, bytes, str]],
    relocations: dict[str, bytes] | None = None,
) -> dict[str, int]:
    """Append root files after the stock data in one directory rewrite.

    ``relocations`` are stock files grown past their extents (CAM-017): each
    is written after the additions and its own directory record repointed;
    the stock sectors stay unread."""
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    volume = bytearray(track.read(arcade.PVD))
    if volume[80:88] != arcade.both_endian(arcade.VOLUME_END):
        raise ValueError("unexpected stock volume size")
    directory = [track.read(lba) for lba in arcade.DIRECTORY]
    rows = [row for data in directory for row in arcade.directory_records(data)]
    for index in range(1, len(rows)):
        if arcade.identifier(rows[index]) < arcade.identifier(rows[index - 1]):
            raise ValueError("stock root directory ordering differs")
    tail = [track.read(lba) for lba in range(arcade.TAIL, arcade.TRACK_END)]
    if any(any(data) for data in tail):
        raise ValueError("nonzero user bytes in original Track 1 padding")
    names = [name for name, _, _ in additions]
    existing = {arcade.identifier(row) for row in rows}
    if len(set(names)) != len(names) or any(
        f"{name};1".encode() in existing for name in names
    ):
        raise ValueError("new filenames repeat or replace stock entries")
    lba = arcade.TAIL
    starts = {}
    for name, payload, template_name in sorted(additions):
        article = f"{name};1".encode()
        template = next(
            row for row in rows if arcade.identifier(row) == template_name.encode()
        )
        entry = bytearray(template)
        if len(article) != entry[32]:
            raise ValueError(f"template identifier length differs for {name}")
        entry[2:10] = arcade.both_endian(lba)
        entry[10:18] = arcade.both_endian(len(payload))
        entry[33 : 33 + len(article)] = article
        position = next(
            (i for i, row in enumerate(rows) if arcade.identifier(row) > article),
            len(rows),
        )
        rows.insert(position, bytes(entry))
        starts[name] = lba
        for offset in range(0, len(payload), USER):
            track.write(lba, payload[offset : offset + USER])
            lba += 1
    for name, payload in sorted((relocations or {}).items()):
        article = f"{name};1".encode()
        index = next(
            i for i, row in enumerate(rows) if arcade.identifier(row) == article
        )
        entry = bytearray(rows[index])
        entry[2:18] = arcade.both_endian(lba) + arcade.both_endian(len(payload))
        rows[index] = bytes(entry)
        starts[name] = lba
        for offset in range(0, len(payload), USER):
            track.write(lba, payload[offset : offset + USER])
            lba += 1
    sectors = pack(rows)
    if len(sectors) <= len(arcade.DIRECTORY):
        for index, directory_lba in enumerate(arcade.DIRECTORY):
            padded = sectors[index] if index < len(sectors) else bytes(USER)
            if padded != directory[index]:
                track.write(directory_lba, padded)
    else:
        # CAM-023: the stock extent (LBAs 20-29, 0.BIN at 30) is full, so the
        # root directory moves after the new files. Its "." and ".." records,
        # the PVD root record and both path tables follow it.
        extent = arcade.both_endian(lba) + arcade.both_endian(len(sectors) * USER)
        for index in (0, 1):
            rows[index] = rows[index][:2] + extent + rows[index][18:]
        sectors = pack(rows)
        volume[158:174] = extent
        if volume[144:148] != bytes(4) or volume[152:156] != bytes(4):
            raise ValueError("optional path tables are not handled")
        for table, order in ((volume[140:144], "little"), (volume[148:152], "big")):
            number = int.from_bytes(table, order)
            data = bytearray(track.read(number))
            if data[0:2] != b"\x01\x00" or int.from_bytes(data[2:6], order) != 20:
                raise ValueError("unexpected root path table entry")
            data[2:6] = lba.to_bytes(4, order)
            track.write(number, bytes(data))
        for data in sectors:
            track.write(lba, data)
            lba += 1
    volume[80:88] = arcade.both_endian(arcade.VOLUME_END + lba - arcade.TAIL)
    track.write(arcade.PVD, bytes(volume))
    for data in tail:
        track.write(lba, data)
        lba += 1
    return starts


def fill_defaults(args: argparse.Namespace) -> None:
    """Resolve the on/off options left unset from the demo and classic rules."""
    if args.cammy_ending is None:
        args.cammy_ending = "on" if args.cammy_demo == "final" else "off"
    if args.select_cue is None:
        args.select_cue = (
            "on"
            if args.classic_cammy != "off" and args.cammy_demo == "final"
            else "off"
        )
    if args.map_beret is None:
        args.map_beret = args.select_cue
    if args.hud_beret is None:
        args.hud_beret = args.select_cue
    if args.start_cue is None:
        args.start_cue = args.select_cue
    if args.winner_beret is None:
        args.winner_beret = args.select_cue
    if args.portrait_beret is None:
        args.portrait_beret = args.select_cue
    if args.figure_colours is None:
        args.figure_colours = args.select_cue
    if args.pose_berets is None:
        args.pose_berets = args.select_cue
    if args.confirm_beret is None:
        args.confirm_beret = args.select_cue
    if args.classic_ending is None:
        both = args.select_cue == "on" and args.cammy_ending == "on"
        args.classic_ending = "on" if both else "off"
    if args.ending_palettes is None:
        args.ending_palettes = args.cammy_ending
    if args.cammy_shin is None:
        args.cammy_shin = "on" if args.cammy_demo == "final" else "off"


COLOUR_NEEDS = [
    "select_cue",
    "map_beret",
    "hud_beret",
    "start_cue",
    "winner_beret",
    "portrait_beret",
    "figure_colours",
    "pose_berets",
    "confirm_beret",
    "classic_ending",
    "four_panels",
]


def default_colours(args: argparse.Namespace) -> str:
    """After every other default is filled."""
    return "on" if all(getattr(args, n) == "on" for n in COLOUR_NEEDS) else "off"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("wav", type=Path)
    parser.add_argument("portrait", type=Path)
    parser.add_argument("--layout", choices=sorted(LAYOUTS), default="combined")
    parser.add_argument("--unlock", choices=UNLOCKS, default=UNLOCKS[0])
    parser.add_argument("--cammy-music", choices=CAMMY_MUSIC, default=CAMMY_MUSIC[0])
    parser.add_argument("--cammy-demo", choices=CAMMY_DEMO, default=CAMMY_DEMO[0])
    parser.add_argument("--gen-gain", type=float, default=GEN_GAIN, metavar="DB")
    parser.add_argument(
        "--gen-limiter", action=argparse.BooleanOptionalAction, default=GEN_LIMITER
    )
    parser.add_argument("--classic-cammy", choices=CLASSIC_CAMMY, default=None)
    parser.add_argument("--cammy-ending", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--select-cue", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--map-beret", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--hud-beret", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--start-cue", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--winner-beret", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--portrait-beret", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--figure-colours", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--pose-berets", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--classic-ending", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--four-panels", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--ending-palettes", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--confirm-beret", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--cammy-shin", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--colours", choices=CAMMY_ENDING, default=None)
    parser.add_argument("--map-side", choices=CAMMY_ENDING, default="on")
    parser.add_argument("--gallery", type=Path, default=None)  # EXP-0111
    parser.add_argument("--ending-pace", choices=("slow", "stock"), default="slow")
    parser.add_argument("--branding", choices=("gold", "ultimate"), default="gold")
    parser.add_argument("--start-cycle", choices=CAMMY_ENDING, default="on")
    # course: eight Arcade fights and a partner picked in the game (EXP-0102);
    # talk: the same, with a line from each opponent first (EXP-0103)
    dramatic = (*CAMMY_ENDING, "course", "talk")
    parser.add_argument("--dramatic", choices=dramatic, default="off")
    parser.add_argument("--cammy-wav", type=Path, default=None)
    parser.add_argument("--linn-wav", type=Path, default=None)
    parser.add_argument("--linn-ending-wav", type=Path, default=None)  # EXP-0147
    parser.add_argument("--linn", choices=("on", "off", "empty"), default="off")
    parser.add_argument("--linn-label", default="dev")  # the release, EXP-0168
    parser.add_argument("--avsp-rom", type=Path, default=None)
    parser.add_argument(  # EXP-0169: how the add-on makes this disc of the public one
        "--linn-recipe", type=Path, nargs=2, metavar=("PUBLIC_TRACK1", "OUT")
    )
    args = parser.parse_args()
    if args.linn == "on" and args.avsp_rom is None:
        parser.error("--linn on needs --avsp-rom")
    if args.linn == "empty" and (args.avsp_rom or args.linn_wav):
        parser.error("--linn empty takes nothing of the arcade set")
    if args.linn_recipe and (args.linn != "on" or args.linn_wav):
        parser.error("--linn-recipe needs --linn on, and no --linn-wav")
    if args.linn != "off" and args.dramatic not in ("course", "talk"):
        parser.error("--linn needs --dramatic course or talk")
    winner_flag = "--winner-beret" if args.winner_beret else "--select-cue"
    portrait_flag = "--portrait-beret" if args.portrait_beret else "--select-cue"
    figure_flag = "--figure-colours" if args.figure_colours else "--select-cue"
    ending_flag = "--classic-ending" if args.classic_ending else "--select-cue"
    pose_flag = "--pose-berets" if args.pose_berets else "--select-cue"
    fill_defaults(args)
    try:
        classic = resolve_classic(args.cammy_demo, args.classic_cammy)
    except ValueError as error:
        parser.error(str(error))
    if args.winner_beret == "on" and not classic:
        parser.error(f"{winner_flag} on needs classic Cammy")
    if args.portrait_beret == "on" and not classic:
        parser.error(f"{portrait_flag} on needs classic Cammy")
    if args.figure_colours == "on" and not classic:
        parser.error(f"{figure_flag} on needs classic Cammy")
    if args.pose_berets == "on" and not classic:
        parser.error(f"{pose_flag} on needs classic Cammy")
    if args.classic_ending == "on" and not (classic and args.cammy_ending == "on"):
        parser.error(f"{ending_flag} on needs classic Cammy and --cammy-ending on")
    if args.ending_palettes == "on" and args.cammy_ending != "on":
        parser.error("--ending-palettes on needs --cammy-ending on")
    if args.four_panels is None:
        args.four_panels = args.ending_palettes
    if args.four_panels == "on" and args.ending_palettes != "on":
        parser.error("--four-panels on needs --ending-palettes on")
    if args.colours is None:
        args.colours = default_colours(args)
    if args.linn != "off" and args.four_panels != "on":
        parser.error("--linn needs --four-panels on: their endings share a load")
    if args.cammy_shin == "on" and args.cammy_demo != "final":
        parser.error("--cammy-shin on needs --cammy-demo final")

    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    extra = ("OMAKE.Z",) if args.gallery else ()
    if args.branding == "ultimate":
        extra += ("OPENING.Z", "OPENING.BIN", "NOWLOAD.DOT", "NOWLOAD.MAP")
    if args.linn != "off":
        extra += ("PL040.Z", "PL041.Z", "PL040.SET", "BDMUS03.PAK")
    files = reader.disc_files(args.catalog, (*WANTED, *extra))
    if hashlib.sha256(files[PROGRAM]).hexdigest() != arcade.STOCK_PROGRAM:
        raise ValueError("0.BIN does not match the pinned program")
    components = build_components(
        files,
        args.wav,
        args.portrait,
        args.layout,
        args.unlock,
        args.cammy_music,
        args.cammy_demo,
        args.gen_gain,
        args.gen_limiter,
        classic,
        args.cammy_wav,
        args.winner_beret == "on",
        args.cammy_shin == "on",
        args.portrait_beret == "on",
    )
    for component in components:
        for address, length in component.blocks:
            print(f"{component.name} block {address:#010x} {length} bytes")
    stocks = {name: files[name] for component in components for name in component.files}
    merged = merge(stocks, components)
    additions = [entry for component in components for entry in component.additions]
    grown = {}
    if classic:
        patch = import_module("research.experiments.EXP-0048.classic")
        grown = patch.classic_files(
            {n: merged.get(n, files[n]) for n in patch.GROWN},
            poses=args.pose_berets == "on",
        )
    if args.cammy_ending == "on":
        # After the merge: ENDING.Z grows; the 0.BIN literals are checked stock.
        ending = import_module("research.experiments.EXP-0054.ending")
        if args.ending_pace == "stock":
            ending.TIMING = ending.BISON_TIMING
        if args.four_panels == "on":
            four = import_module("research.experiments.EXP-0083.four")
            own = four.panels(classic=True) if args.classic_ending == "on" else None
            built = ending.build_indexed(
                files, merged[PROGRAM], four.panels(), own, True
            )
        else:
            own = None
            if args.classic_ending == "on":
                art = import_module("research.experiments.EXP-0070.classic_art")
                own = art.panels(ENDING_PANELS)
            built = ending.build(
                files, merged[PROGRAM], ENDING_PANELS, own, args.ending_palettes == "on"
            )
        merged[PROGRAM] = built[PROGRAM]
        grown["ENDING.Z"] = built["ENDING.Z"]
        grown[ending.PACK] = built[ending.PACK]
    if args.select_cue == "on":
        if not classic:
            parser.error("--select-cue on needs classic Cammy")
        cue_build = import_module("research.experiments.EXP-0056.select_cue")
        grown["SELECT.Z"] = cue_build.build(merged["SELECT.Z"])
    if args.start_cue == "on":
        if args.select_cue != "on":
            parser.error("--start-cue on needs --select-cue on")
        start = import_module("research.experiments.EXP-0061.start_cue")
        grown["SELECT.Z"] = start.build(grown["SELECT.Z"])
    if args.confirm_beret == "on":
        if args.select_cue != "on":
            parser.error("--confirm-beret on needs --select-cue on")
        pose = import_module("research.experiments.EXP-0085.confirm_beret")
        grown["SELECT.Z"], packs = pose.build(
            grown["SELECT.Z"], {name: files[name] for name in pose.PACKS}
        )
        merged.update(packs)
    if args.map_beret == "on":
        if not classic:
            parser.error("--map-beret on needs classic Cammy")
        beret = import_module("research.experiments.EXP-0059.map_beret")
        merged[PROGRAM] = beret.build(merged[PROGRAM])
    if args.hud_beret == "on":
        if not classic:
            parser.error("--hud-beret on needs classic Cammy")
        hud = import_module("research.experiments.EXP-0060.hud_beret")
        merged[PROGRAM] = hud.build(merged[PROGRAM])
    if args.winner_beret == "on":
        winner = import_module("research.experiments.EXP-0065.winner_beret")
        merged[PROGRAM] = winner.build(merged[PROGRAM])
    if args.portrait_beret == "on":
        face = import_module("research.experiments.EXP-0067.portrait_beret")
        merged[PROGRAM] = face.build(merged[PROGRAM])
        merged[face.PACK] = face.patch_stdemo(files[face.PACK], merged[PROGRAM])
    if args.figure_colours == "on":
        figure = import_module("research.experiments.EXP-0068.figure_colours")
        merged[PROGRAM] = figure.build(merged[PROGRAM])
        merged[figure.PACK] = figure.patch_cont(files[figure.PACK])
    if args.colours == "on":
        if not classic:
            parser.error("--colours on needs classic Cammy")
        colours = import_module("research.experiments.EXP-0086.fight_colours")
        side = args.map_side == "on"
        for name, data in colours.build(files | merged | grown, side).items():
            (grown if name in grown else merged)[name] = data
        if args.confirm_beret == "on":
            roster = import_module("research.experiments.EXP-0086.select_colours")
            grown["SELECT.Z"] = roster.build(grown["SELECT.Z"])
        if "on" == args.portrait_beret == args.winner_beret == args.figure_colours:
            faces = import_module("research.experiments.EXP-0086.portrait_colours")
            merged[PROGRAM] = faces.build_program(merged[PROGRAM])
            merged["CONT.Z"] = faces.patch_cont(merged["CONT.Z"])
            if "on" == args.cammy_ending == args.classic_ending == args.four_panels:
                pictures = import_module("research.experiments.EXP-0086.ending_colours")
                recoloured = pictures.build(merged | grown)
                merged[PROGRAM] = recoloured[PROGRAM]
                grown["ENDING.Z"] = recoloured["ENDING.Z"]
    if classic and args.start_cycle == "on":
        cycle = import_module("research.experiments.EXP-0106.start_cycle")
        for part in (grown, merged):
            if "SELECT.Z" in part:
                part["SELECT.Z"] = cycle.build(part["SELECT.Z"])
    if args.branding == "ultimate":
        name = import_module("research.experiments.EXP-0124.ultimate")
        for file, data in name.build(files | merged | grown).items():
            (grown if file in grown else merged)[file] = data
        merged |= import_module("research.experiments.EXP-0125.loading").build(files)
    if args.dramatic != "off":
        # Last: DRAMA.Z holds bytes of the finished 0.BIN and colour table.
        mode = import_module("research.experiments.EXP-0093.dramatic")
        course = args.dramatic in ("course", "talk")
        extras = {"course": True, "choose": True} if course else {}
        if args.dramatic == "talk":
            extras["talk"] = True
        if args.gallery:
            extras["gallery"] = True
        extras["survival"] = True
        partner = mode.resident(**extras)[1]["pick"] + 1 if course else 0
        extras["linn"] = args.linn != "off"
        for name, data in mode.build(files | merged | grown, **extras).items():
            if name in (mode.PAYLOAD, mode.SURV_FILE, mode.SOLO_FILE):
                template = (
                    "CONT.Z;1"
                    if name in (mode.SURV_FILE, mode.SOLO_FILE)
                    else "PL000.Z;1"
                )
                additions.append((name, data, template))
            elif name in grown or len(data) > len(files[name]):
                grown[name] = data
                merged.pop(name, None)
            else:
                merged[name] = data

    if args.gallery:
        gallery = import_module("research.experiments.EXP-0111.gallery")
        data = gallery.pictures(args.gallery)
        merged[gallery.VIEWER] = gallery.patch_viewer(files[gallery.VIEWER])
        additions.append((gallery.FIRST, data[: gallery.SIZE], gallery.TEMPLATE))
        additions.append((gallery.ALL, data, gallery.TEMPLATE))

    if args.linn != "off":
        empty = import_module("research.experiments.EXP-0168.empty")
        hers = import_module("research.experiments.EXP-0134.choose")
        for name, data in hers.build(files | merged | grown).items():
            (grown if name in grown else merged)[name] = data
        hers = import_module("research.experiments.EXP-0129.install")
        screens = import_module("research.experiments.EXP-0135.screens")
        numbers = [empty.number(n, args.linn_label) for n in (hers.NAME, screens.NAME)]
        own = args.linn_ending_wav
        if args.linn == "on":
            tune = args.linn_wav is not None
            merged[PROGRAM], data, fighter = hers.build(
                files | merged | grown, args.avsp_rom, tune, partner, numbers[0]
            )
            full = {hers.NAME: data}
            built, outside = screens.build(
                files,
                files | merged | grown,
                args.avsp_rom,
                numbers[1],
                own is not None,
                partner,
            )
            full[screens.NAME] = built.pop(screens.NAME)
            marks = import_module("research.experiments.EXP-0169.marks")
            now = files | merged | grown
            recipe = marks.recipe(
                args.linn_label,
                {
                    hers.NAME: (data, fighter),
                    screens.NAME: (full[screens.NAME], outside),
                },
                {name: list(clip) for name, clip in hers.sounds.SAMPLES.items()},
                {name: now[name] for name in ("PL040.Z", "PL041.Z", "PL040.SET")},
                screens.HUD.read_text(),
            )
            if tune:
                theme = hers.theme
                render = import_module("research.experiments.EXP-0006.build_cue").render
                streams = render(args.linn_wav, theme.GAIN_DB, True, theme.SOURCE, True)
                full |= zip(theme.NAMES, streams, strict=True)
            else:
                silent = empty.files(args.linn_label)
                full |= {name: silent[name] for name in hers.theme.NAMES}
            empty.check(full)
        else:
            merged[PROGRAM] = hers.patch_program(merged[PROGRAM], numbers[0], partner)
            built = screens.build_empty(files | merged | grown, numbers[1])
            full = empty.files(args.linn_label)
        for name, data in built.items():
            (grown if name in grown else merged)[name] = data
        templates = {hers.NAME: hers.TEMPLATE, screens.NAME: screens.TEMPLATE}
        templates |= zip(hers.theme.NAMES, hers.theme.TEMPLATES, strict=True)
        additions += [(name, data, templates[name]) for name, data in full.items()]
        if own:
            tune = import_module("research.experiments.EXP-0147.ending_tune")
            additions.append((tune.NAME, tune.render(own), tune.TEMPLATE))

    lbas = {
        entry["path"].split(";")[0]: entry["lsn"]
        for entry in json.loads(args.catalog.read_text())["files"]
    }
    cue = build_noop.build_noop(args.source, args.output)
    try:
        with (args.output / build_noop.COMPONENTS[0].filename).open("r+b") as handle:
            track = arcade.Track(handle)
            for name, data in merged.items():
                if name not in grown:
                    track.replace_file(lbas[name], files[name], data)
            starts = append_files(track, additions, grown)
    except BaseException:
        shutil.rmtree(args.output)
        raise
    if args.linn_recipe:
        public, out = args.linn_recipe
        track1 = args.output / build_noop.COMPONENTS[0].filename
        hashes = []
        for path in (public, track1):
            with path.open("rb") as handle:
                hashes.append(hashlib.file_digest(handle, "sha256").hexdigest())
        recipe = recipe._replace(public=hashes[0], results={"linn": hashes[1]})
        out.write_bytes(recipes.save(recipe))
    for name, data in merged.items():
        print(f"patched {name} {len(data)} {hashlib.sha256(data).hexdigest()}")
    for name, data, _ in sorted(additions):
        digest = hashlib.sha256(data).hexdigest()
        print(f"added {name} LBA {starts[name]} {len(data)} {digest}")
    for name, data in sorted(grown.items()):
        digest = hashlib.sha256(data).hexdigest()
        print(f"relocated {name} LBA {starts[name]} {len(data)} {digest}")
    print(cue)


if __name__ == "__main__":
    main()
