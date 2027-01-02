# EXP-0170 — A tool that adds Linn from the player's own arcade set

Task: LIN-023, Tasks 4 and 5 of the [Linn add-on plan](../../../docs/superpowers/plans/2027-01-01-linn-addon.md).
Status: DONE for the disc without her theme. Not released.
Superseded: the hashes of the discs with Linn here. They changed with a fix in [EXP-0172](../EXP-0172/README.md).
Confidence: CONFIRMED: the tool's disc is our own build, byte for byte

## Question

Can a player's own `avsp.zip` and the public disc give the same disc as our builder's, with
nothing of the set in the tool?

## The tool

`add_linn.pyz` is one file for Python 3.12 or later, with no other packages:

```bash
python3 add_linn.pyz "patched disc.cue" avsp.zip --out "disc with Linn"
```

It checks the space, Track 1 and the set, converts her pictures, colours and sounds, follows
the recipe of [EXP-0169](../EXP-0169/README.md), and writes a new folder. It copies to
`FOLDER.part`, and gives it its name only after the SHA-256 of Track 1 is right. The disc and
the set are only read.

The code is in [tools/linn_addon](../../../tools/linn_addon). The conversion was moved there
from EXP-0049, 0051, 0127, 0129, 0133 and 0135, which now use it, so that there is one copy.

To make it, with a recipe from `build_combined.py --linn on --linn-recipe`:

```bash
./invenv.sh python -m tools.linn_addon.package build/EXP-0169/linn.recipe build/EXP-0170/add_linn.pyz
```

## Inputs and outputs

| File | SHA-256 |
|---|---|
| Public disc, Track 1 (EXP-0168) | `4d1158d8d2d76fa069f29f4dfbef91a813c00f2b544fc4a3028892191e9418af` |
| `avsp.zip` | `b427b63e7878522ce065a0b5b44ad9ca72ae6e39fa803e96ddda28ed305651ea` |
| The tool's Track 1, and that of `--linn on` | `a9f71b958ee7d42485a3a992745ad8c2a14002e9b1027c2e5f403c695f074130` |

## Results

| Check | Result |
|---|---|
| Builds before and after the move | The same disc and the same recipe |
| Builds with a changed set | No byte of ours changes |
| The tool alone, outside the repo, with the real files | Our build's Track 1, in 10 to 20 s on this Mac, with Python 3.12 |
| Ctrl-C, SIGTERM or SIGHUP while it writes | One message, and no folder left |
| Search of each file in the `.pyz`, and of the recipe unpacked, for 16 bytes of the set or of what is made from it | None |
| Python 3.9 | One line that asks for 3.12 |

The tests use a made-up disc and set. They pass on Windows, macOS and Linux ([run 53250281806](https://github.com/princeendo/alpha-2-gold-ultimate-saturn/actions/runs/53250281806), commit `18968d0`).

## Review

A review by a fresh agent found no damage to the inputs and no wrong Track 1. Fixed, each with a
test that failed first:

- "Done" for a disc whose music track was missing or cut. Track 2 is now checked too, and a
  `.cue` may have any kind of line end.
- The life-bar face in the recipe ([EXP-0169](../EXP-0169/README.md), section 3).
- A closed terminal left `FOLDER.part` behind.
- On Windows a virus scanner that holds a new file could stop the last step and lose the disc.
  The step is now tried for ten seconds. Tested with an invented lock, not on Windows itself.
- A damaged LZMA ZIP gave a traceback (fixed without a test).

Left as they are:

- A `.cue` in UTF-16 or a Japanese code page, with `./` before a name, or with a name that has
  spaces and no quotes, is refused with a message that does not say so. Nothing is written.
- `--linn-recipe` does not check that its public disc fits. The packaged tool does, so each
  release must run it once with the real files.
- The search for bytes of the set cannot see 42 very short frame placings (524 bytes) if their
  notes were lost. The builds with a changed set do see them, and are run by hand.
- The tests do not cover the fade and pitch of her sounds, or the order of the graphics files.
  The SHA-256 of the disc does.

## Not covered

- Her theme (LIN-024). Without it, Versus and Training play the stage's own music. An earlier
  version of this page said that they were silent, which was wrong.
- The disc in Mednafen or on a Saturn. It is the same as the build of EXP-0169 without the
  theme, and LIN-025 has the run.
- The tool with the real files on Windows and Linux (LIN-025).
