# Linn as an add-on: one public patch, and a tool that adds her

Status: DRAFT, waits for Colin's approval. Nothing here is built or released.

## Intent

The test disc has Linn Kurosawa, made with sprites and sounds of the arcade *Alien vs.
Predator* (`avsp`, SRC-007). No *AvP* data may be in Git or in a patch. So the public patch
leaves her out, and a small tool adds her on the player's own computer, from the player's own
`avsp.zip`.

Colin decided: players add Linn from their own set; one patch plus a tool; her theme is an
optional step for players who have MAME. Nothing is released from this work.

## Goals

1. Everyone applies the same patch. Without the tool the disc is complete, and has no trace of
   Linn that a player can reach.
2. `add_linn` with the disc and `avsp.zip` gives a disc on which she plays as on the test disc
   `SFA2G-EXP-0167-Z3`, apart from the theme.
3. With a MAME recording as well, she also has her theme in Versus and Training.
4. The public patch and the tool have no *AvP* data, and a check proves it at each release.

**Not goals:** a window or web page for the tool; other *AvP* revisions; other fighters;
running on the Saturn; finding or linking to the arcade set, for which the instructions say
only that players supply their own.

**Failures, even if it works:** *AvP* data in a public file; a tool that can spoil the player's
only copy of a disc; a disc that looks right but resets when Linn is picked.

## What the player does

```
1. Apply the xdelta to the untouched Track 1     the full game, Linn hidden
2. python add_linn.pyz "disc.cue" avsp.zip --out "disc with Linn"
3. optional: record the theme with the supplied MAME script, then
   python add_linn.pyz "disc.cue" avsp.zip --theme run.wav --out "disc with Linn"
```

The tool writes a new folder with the CUE and both tracks. It never changes its inputs, refuses
a folder that exists, and removes its own unfinished output. It ends with the SHA-256 of the
new Track 1 and whether that is the published one. Step 3 starts from the public disc, not from
the result of step 2.

Each error says what to do: not our public disc (it names the expected SHA-256, and says so if it
is the untouched disc or already has Linn), a file missing in the set or another revision (it
names the file), or a recording that is not the expected one.

## Approaches

| | Approach | Trade-off |
|---|---|---|
| **A, chosen** | One patch, and a tool that fills in her files | One disc to host and test. The game needs to keep her hidden when they are empty |
| B | A patch without Linn, and another with her that needs data the tool makes | No change in the game. Two patches for each release, and the absence of *AvP* data is harder to prove |
| C | Publish the whole builder | Ruled out. Her part loads 54 modules, about 19,000 lines, and the disc needs the Gen recording, the Cammy portrait and the 1996 *Alpha 2* disc |

## How it works today

- `LINN.Z` (731,590 bytes) is her fighter: Chun-Li's file for each side with Linn's moves and
  frames written over it, her voice, Chun-Li's voice, and her art.
- `LINS.Z` (173,924 bytes) is everything outside a fight: figures, portrait, names, HUD, dialogue,
  ending, and the code for her Versus row. It mixes our work with *AvP* art, colours and one clip.
- `S3F0.MUS` and `S3F1.MUS` (16 MB) are the theme, cut from a MAME 0.289 recording.
- `0.BIN` loads each pack when the cartridge does not hold it yet, and knows it by a number at
  its byte 4. That number is the pack's CRC-32, but the console never computes it: any fixed
  number works.
- Linn is offered with 4 MiB only. `choose.py` tests the cartridge, not the packs, and calls
  into `LINS.Z` (`0x2270000C`) on every pick. Its entries are at 0, 8, `0xC` and `0x10`. Her Versus
  row is put in the list by `LINS.Z` itself.
- `S400.MUS` (6.4 MB) is the tune of her ending, composed for this project.
- `linn.py` and `sounds.py` read `avp.01`, the sound files `avp.11m` and `avp.12m`, the graphics
  files `avp.13m`, `15m`, `17m` and `19m`, and the four program files, without decryption and with
  the Python standard library only. The theme's cut uses NumPy and SciPy.

## Design

### The public disc

- It is the full build with four **empty files** in place of `LINN.Z`, `LINS.Z`, `S3F0.MUS` and
  `S3F1.MUS`, each of the final size and at its final place. `S400.MUS` is on it in full: it is
  ours, and nothing plays it while she is hidden. So the tool replaces contents and never moves a file.
- The build does not take `--avsp-rom` at all. The absence of *AvP* data follows from that.
- The packs' numbers become fixed constants, new for each release, instead of CRCs.
- The empty `LINS.Z` starts with working entries that do nothing and return. The empty `LINN.Z`
  does the same, in case a stray mark ever loads it. They have the same numbers as the real ones, or
  the game would read them from the disc again at every select screen. A separate byte in
  `LINS.Z` says that it is filled.
- **New check in the game:** wherever `choose.py` tests for 4 MiB before it offers her, it also
  tests that the `LINS.Z` in the cartridge has the right number and is filled. If not, three presses of Start on
  Chun-Li give Chun-Li, as they do today without the cartridge.

### The tool

- One file, `add_linn.pyz`, for Python 3.12 or later on Windows, macOS and Linux. Standard library only,
  apart from the theme.
- It reads the public disc and `avsp.zip`, makes the *AvP* parts (frames as Saturn cells with their
  places, colours, clips), and assembles the two packs from four sources: those parts, files on
  the player's disc, data of this project, and a **recipe** that says what goes where.
- It writes the files into Track 1 and renews the error codes of those sectors
  (`tools/disc/sector.py`).
- Members of the ZIP are checked one by one against `references/avsp_roms.tsv`, not the ZIP itself:
  the same set can be zipped in different ways. Files of the set that the conversion does not
  use are not required.
- The recipe is made by our builder at release time. **Everything computed from the set counts as
  *AvP* data** if it is picture, colour, sound or the placing of a frame's pieces. The tool must compute
  it. The recipe may hold code, tables and art of this project, and *Gold* data as in every
  earlier patch.
- Two kinds of number about the set may also be in the recipe: **which** frames and clips to use (these
  are in Git already), and the **sizes and addresses** of the converted data. They are measurements,
  not content. Without them the tool would need our assembler, which is close to approach C.
- Her clips are made with `tanh`, `sin`, `cos` and `log2`, which can round differently on another
  system. They must give the same bytes everywhere, or be worked out in whole numbers.

### The theme

- The supplied script is `EXP-0133/cue.sh` and `cue.lua`, adapted for the three systems. It needs
  MAME 0.289, the set, and MAME's QSound file (`qsound_hle.zip`).
- With `--theme`, the tool checks the recording's SHA-256, cuts it as `theme.py` does, fills the two
  music files, and sets a byte in `LINN.Z` that turns the theme on. Without that byte her Versus
  and Training fights have the stage's music, as her Arcade fights do.
- The theme's result must be the same bytes on each system. If NumPy and SciPy do not give
  that, the cut is written in whole numbers instead.

### Three discs, three published hashes

Public; with Linn; with Linn and her theme. A result with another hash is an error, and its
output is removed.

## Proof

1. **No *AvP* data.** The public build runs with no set present. For the tool, the builder marks each
   byte of both packs with its source, and the recipe may not hold a byte marked *AvP*. A unit test
   with an invented set checks the marking. A release stops if either check fails.
2. **Same Linn.** Both packs from the tool equal those of our builder, byte for byte, apart from the
   fixed numbers, the filled byte and the theme byte.
3. **Public disc in Mednafen,** with no cartridge, 1 MiB and 4 MiB: three presses on Chun-Li, the
   Versus list, Dramatic Battle's partner, both Survival variants, a score table that has Linn in it, and
   the Gallery. She is nowhere and nothing resets.
4. **Disc with Linn:** the checks of EXP-0136 and the nine of EXP-0167. With the theme: Versus and
   Training play it, and Arcade does not.
5. **The tool** on macOS, Windows and Linux gives the published hashes. Each error above is tested,
   and the inputs keep their hashes.
6. **On a Saturn:** the public disc and the one with Linn, by Colin.

Checks with the real set are run by hand and recorded. Ordinary unit tests need no game files.

## Order of work

1. Empty files and the new check in the game. This is the part that could fail on a console, so it is
   first, as its own experiment.
2. Her clips on macOS, Windows and Linux: the same bytes or not. Then fixed numbers, source marking and
   the recipe.
3. The tool without the theme.
4. The theme, after a test of whether MAME recordings are the same on another system.
5. Instructions for players.

If step 4 shows that recordings differ, steps 1 to 3 stand on their own and the theme is left for a later
version. That is for Colin to decide then.

## Left to the builder

The form of the recipe; where the new check fits in `0.BIN` and `SELECT.Z`; names of modules; and
the theme's number format.

## Open, and not part of this design

- The Gallery has 100 pictures from the 1996 Saturn *Alpha 2*. No release has had them. Colin
  decides before a release; either answer leaves this design as it is.
- The release itself: version, notes, site, and Colin's test on a Saturn.
