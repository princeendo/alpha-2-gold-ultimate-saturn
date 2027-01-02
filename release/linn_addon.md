# Add Linn to your disc

Lt. Linn Kurosawa is not in the patch. The patch has none of her pictures, colours or sounds, as
they come from the arcade game *Alien vs. Predator*. The tool `add_linn.pyz` makes them from
**your own copy** of that game's data and writes a second disc image that has her.

You do not need this to play the patched game. Without it she is hidden and everything else works.

> **Not released yet.** The tool and the patch that it needs come with the next version.

## What you need

| | |
|---|---|
| The patched disc image | The `.cue` and its two tracks, in one folder. Track 1 must have the patch of the **same release** as the tool. See [how to apply it](README.md#apply-the-patch). |
| Your own arcade set | `avsp.zip`: *Alien vs. Predator*, Europe 940520. The files in it must have the names that MAME uses. This project does not supply it or say where to get it. |
| The tool | `add_linn.pyz`, from the same release. Do not unzip it. |
| Python 3.12 or later | From [python.org](https://www.python.org/downloads/). 3.9 is older than 3.12. On Windows, if the installer offers *Add python.exe to PATH*, tick it. |
| Free space | About 600 MB for each disc that you make |
| To play as her | A Saturn with the 4 MiB Expansion RAM cartridge, or an emulator with that cartridge chosen in its settings |

Her own music is optional and also needs MAME. If you want it, use the command in
[Her theme](#her-theme-optional) in place of the one in step 4. You do not need both discs.

## Steps

1. Put `add_linn.pyz`, `avsp.zip` and the folder with your patched disc in one place, such as a
   folder named `linn`.
2. Open a terminal in that folder.
   - **Windows:** open the folder in Explorer, type `cmd` in the address bar and press Enter.
   - **macOS:** open Terminal, type `cd` and a space, drag the folder onto the window, and press Enter.
   - **Linux:** open a terminal and use `cd`.
3. Check Python. It must say 3.12 or higher. If it is older, or the terminal does not know the
   command, install Python, close the terminal and open a new one. On Windows, try `python` if `py`
   is not found.

   Windows:

   ```bat
   py --version
   ```

   macOS and Linux:

   ```bash
   python3 --version
   ```

4. Run the tool. Give it your `.cue` first, then your set, then a name for a **new** folder.
   - Change `patched/disc.cue` to the folder and name of your own `.cue`, such as
     `SFA2 Gold patched/Street Fighter Collection (USA) (Disc 2).cue`. Windows has `\` where
     macOS and Linux have `/`.
   - Keep the quotation marks. Names with spaces or brackets need them, and they must be straight
     (`"`). If you paste a path that has them already, do not add a second pair.
   - If Windows hides the ends of names such as `.cue`, turn on *File name extensions* in
     Explorer's *View* menu (on Windows 11, *View > Show*).

   Windows:

   ```bat
   py add_linn.pyz "patched\disc.cue" "avsp.zip" --out "disc with Linn"
   ```

   macOS and Linux:

   ```bash
   python3 add_linn.pyz "patched/disc.cue" "avsp.zip" --out "disc with Linn"
   ```

5. Wait for `Done:`. It takes from some seconds to a few minutes. The last line is the SHA-256 of
   the new Track 1. The tool has compared it already, so there is nothing more to check.
6. The new folder is beside `add_linn.pyz`. Use the `.cue` in it as you would use any other.

Your disc image and your set are only read. If anything goes wrong, or you press Ctrl+C, the
tool says so and leaves no new folder.

## How to pick her

With the 4 MiB cartridge:

- **Most modes:** on the select screen, go to Chun-Li and press Start three times. The first two
  show other versions of Chun-Li, and the third shows `LINN`.
- **Versus:** go to `LINN`, the last name in the list of fighters.

Then choose her as you would anyone else. The button that you press picks one of her six costumes.
Without the 4 MiB cartridge she does not appear.

## Her theme (optional)

Without this step, her Versus and Training fights have the stage's own music. With it, they have
the music of the first stage of the arcade game. The tool records it from your own set with
your own MAME, without a window or sound. You also need:

- **MAME 0.289**, and no other version, from [mamedev.org](https://www.mamedev.org/) or your system's
  packages.
- **`qsound_hle.zip`**, MAME's file for the arcade's sound chip, in the same folder as `avsp.zip`.
  As with the set, it must be your own.

Start from the **patched** disc, not from one with Linn, and add `--mame` with the place of your
MAME program. Change `patched/disc.cue` to your own `.cue` as in step 4, and `C:\mame\mame.exe` to
your own MAME.

Windows:

```bat
py add_linn.pyz "patched\disc.cue" "avsp.zip" --mame "C:\mame\mame.exe" --out "disc with Linn and theme"
```

macOS and Linux, where `mame` alone is enough if the terminal knows it:

```bash
python3 add_linn.pyz "patched/disc.cue" "avsp.zip" --mame mame --out "disc with Linn and theme"
```

## If it stops

Most messages start with `add_linn:`. Find the words in the message that match.

| It says | Do this |
|---|---|
| `cannot be read (No such file or directory)` | The path of the `.cue` is wrong. Check the folder and the name, and that the terminal is in the folder from step 1. |
| `cannot be read (Is a directory)` or `(Permission denied)` | Give the `.cue` itself, not its folder. |
| `unrecognized arguments`, `no matches found` or `syntax error` | Quotation marks are missing around a name with spaces or brackets, or they are curly (“ ”). Type them again in the terminal. |
| `dquote>` or `>`, and nothing happens | The closing quotation mark is missing. Press Ctrl+C and type the command again. |
| `arguments are required` or `expected one argument` | Something is missing: the `.cue`, the set, a name after `--out`, or a path after `--mame`. |
| `can't open file` … `add_linn.pyz` | The terminal is not in the folder with the tool. Do step 2 again. |
| `is the untouched disc: apply the patch first` | Apply this release's patch to Track 1, then use that disc. |
| `is not Track 1 of release …` | The disc has another release's patch, or another change. Patch an untouched disc with the release that the message names. |
| `already has Linn` | Use the patched disc from before you ran the tool. |
| `Track 2, the music, is missing or is not the original` | Put the original Track 2 beside the `.cue`, which must name both tracks. |
| `names …, which is not in its folder` | Put the tracks in the folder of the `.cue`, with the names that are written in it. |
| `is not a CUE file` | Give the `.cue`, not a `.bin`. The disc comes first, then the set. |
| `is not the set that is needed` | The set is another version of the game or is not complete. The message names the files. |
| `cannot be read as a ZIP file` | The path of the set is wrong, its quotation marks are curly, or the file is damaged or is not a ZIP. |
| `is there already` | Give `--out` another name. It must not be the folder of your patched disc. |
| `there is no folder …` | The folder that the new one goes in must exist. |
| `not enough space` | Free as much as it says. |
| `needs Python 3.12 or later` | Install a newer Python. |
| `is not a program`, or `MAME 0.289 is needed` | Give the full path of MAME after `--mame`, or install version 0.289. |
| `MAME also needs its sound file` | Put `qsound_hle.zip` in the folder of `avsp.zip`. |
| `please report this` | Nothing is wrong on your side. [Open an issue](https://github.com/princeendo/alpha-2-gold-ultimate-saturn/issues) with the whole message. Do not attach any game files. |

## What has been tested

- The tool has run with a real disc and set on one Mac only. On Windows and Linux its conversion
  was tested with made-up data, and gave the same result as on the Mac.
- The discs were run in the Mednafen emulator. No disc with Linn from this tool has run on a real
  Saturn yet.
