# EXP-0172 — The add-on's discs checked, and a player's guide

Task: LIN-025 and LIN-027, Task 7 of the [Linn add-on plan](../../../docs/superpowers/plans/2027-01-01-linn-addon.md),
steps 1, 2 and 4, and step 3 for Linux.
Status: DONE for Mednafen, the guide and Linux. The real files on Windows, and a physical Saturn, are
still to do (LIN-025).
Confidence: CONFIRMED in Mednafen.

## Question

Do the public disc and the two discs that the tool makes play as our own build did, and can a player
who does not know the project make them from the guide alone?

## Discs

| Disc | Track 1, SHA-256 |
|---|---|
| Public | `4d1158d8d2d76fa069f29f4dfbef91a813c00f2b544fc4a3028892191e9418af`, the disc of EXP-0168 |
| With Linn | `2121276f359a06c5a8be026bd1f489b476143f94dc6ce80451571aed2c9597f8` |
| With Linn and her theme | `a66f0397aa5ee39863e5c0f6d06bf39f0fdf5ca6558500337cb14c7ed4795b08` |

The second and third were written by `add_linn.pyz`, and `build_combined.py` makes the same bytes.
They take the place of `a9f71b95…4130` (EXP-0169, EXP-0170) and `f7df3c3a…57f2` (EXP-0171), which
have the fault below. The public disc built from the corrected code has not changed.

## The fault: Linn as the partner in Dramatic Survival (LIN-027)

On the earlier disc, choosing Linn as the partner in Dramatic Survival gave Chun-Li's figure, moves
and voice under the name LINN. At the first KO the game was reset.

- **Cause.** `partner()` in [install.py](../EXP-0129/install.py) puts Linn's files over the third
  fighter's. It did so only when `0x0604F3B8` was 2, which is Dramatic Battle. Dramatic Survival has
  its own flag, `0x0604F3B7`. Linn's mark stayed on Chun-Li's files, so the voice routine used Linn's
  sizes on Chun-Li's bank. Her shout after the KO (sound `6F`) then started at a wrong address, and
  the read at `0x0249EC50` was an address error.
- **Since when.** Since Dramatic Survival was added. `SFA2G-EXP-0167-Z3`, the disc made for the
  Saturn retest, resets in the same way.
- **Which pairs.** Linn and Linn, and Chun-Li with Linn as the partner. Linn with Chun-Li as the
  partner was right.
- **Fix.** `partner()` also goes on when `0x0604F3B7` is 2. One sector of Track 1 differs (201116, the
  first of `LINN.Z`). `test_a_partner_has_her_files_in_both_modes` fails on the old code in its two
  Dramatic Survival cases, and passes on the new.

| `check.py fights L L` | Result |
|---|---|
| Disc before (`a9f71b95…4130`) | The game was reset |
| Disc after (`2121276f…97f8`) | Played on as far as opponent `0E` |

**A count of exceptions did not show this.** The old disc was reset with a count of 0. A check must
also look at where the game ends up. Each mode's check here asks for the next fight, or its last
state was read.

## Checks

Mednafen 1.32.1 with the instrumentation of EXP-0089, off-screen and with `-sound.volume 0`. 4 MiB
unless named. Every row passed.

| Disc | Check |
|---|---|
| With Linn | Arcade, Training, Survival, Akuma, Team Up, Go Solo, Dramatic Survival, Go Solo Survival: three Starts give her, a fight ends, the next one starts |
| With Linn | Her whole Arcade course, eight fights |
| With Linn | Linn and Linn, Linn and Chun-Li, Chun-Li and Linn in Dramatic Survival, each on past at least four opponents. Linn and Linn in Team Up |
| With Linn | One of the two falls in Dramatic Survival: the other goes on alone in the next fight, as the same fighter (three pairs) |
| With Linn | Versus from the list, and entering it three times; the score table |
| With Linn | Go Solo and Go Solo Survival: both CPUs turn to P1 and hit, a super costs 1, 2 or 3 bars, both CPUs have half of the level |
| With Linn | Random play for 4 to 5 minutes in each of Training, Team Up, Go Solo and Dramatic Survival |
| With Linn, no cartridge and 1 MiB | An Arcade fight; three Starts give Chun-Li |
| Linn and theme | Team Up, Dramatic Survival, Versus from the list |
| Public | Team Up, Go Solo, Dramatic Survival; Arcade with none, 1 MiB and 4 MiB. The rest is in EXP-0168, on the same disc |

On the disc before only, and not repeated, as they do not read the sector that changed: the full
roster and every Versus row with none, 1 MiB and 4 MiB, and the reads of `LINS.Z`.

Her theme, by the best fit of her two files to a recording of each fight:

| Recording | With theme | Without |
|---|---|---|
| Versus | 0.755 | 0.059 |
| Training | 0.750 | 0.051 |
| Arcade | 0.051 | not recorded |

One run gave no result: `f-teamup` used a script older than Dramatic Battle's second menu, and did not
get past Mode Select. `check.py state teamup` took its place.

## The guide

[release/linn_addon.md](../../../release/linn_addon.md). Two fresh readers, each an agent with no
knowledge of the project, had only the guide and a player's files. Both made both discs on a Mac with
the expected bytes, in 24 to 29 s and 69 to 72 s. After about 40 deliberate mistakes and Ctrl+C at
four stages there was no folder left over, and the files given were unchanged.

What they stumbled on is corrected in the guide: messages that were not in its table, curly and missing
quotation marks, names and paths on Windows. The advice for a folder that exists was to delete it,
which would have been the patched disc if `--out` named that. The guide and the tool now say only to
choose another name. These last corrections were not read again by a third reader.

## The real files on Linux

Ubuntu 24.04, x86-64, Python 3.12.3, with the tool `f7cf39e3…c44a`, the public disc and the set. The
files given were unchanged afterwards, and a failed run left no folder.

| Command | Track 1 |
|---|---|
| Without `--mame` | `2121276f…97f8`, as on the Mac, in 24 s |
| With `--mame` | `a66f0397…5b08`, as on the Mac |

That machine has no MAME. The second run was given a small program in its place, which handed over what
the real MAME 0.289 had recorded on Linux in EXP-0171 (`b65abc9a…803f`). So on Linux the recording and
the rest of the tool have each run with the real files, but not yet in one go.

**Windows is not done.** No Windows machine was at hand. The unit tests with made-up data
[pass there](https://github.com/princeendo/alpha-2-gold-ultimate-saturn/actions/runs/53330154678) on commit `6ef1e61`. The real
files cannot go to a hosted machine, as they must not be uploaded.

## Reproduction

```sh
R="bash research/experiments/EXP-0172/run.sh" X=research/experiments
$R linn2 extram4 menu $X/EXP-0093/play.py RUN menu
$R linn2 extram4 survdrama $X/EXP-0168/verify.py RUN survdrama 2
$R linn2 extram4 fights $X/EXP-0172/check.py RUN fights L L
$R linn2 extram4 handoff $X/EXP-0172/check.py RUN handoff C L 1
RECORD=1 $R theme2 extram4 m-versus $X/EXP-0172/check.py RUN music versus
PYTHONPATH=. ./invenv.sh --with numpy --with scipy python $X/EXP-0172/check.py hear \
  build/EXP-0172/theme2 local/evidence/EXP-0172/theme2-4-m-versus.wav
```

The discs are `build/EXP-0172/linn2` and `theme2`. Results are in [evidence.tsv](evidence.tsv).

## Not covered

- A physical Saturn. The [test sheet](sheet.md) is ready. Its folders
  `SFA2G-EXP-0172-LINN` and `-PUBLIC` are copies of `linn2` here and `public` of EXP-0168. The themed
  disc is not on it.
- The tool with the real files on Windows, and MAME started by the tool on Linux.
- The tool reports a wrong `--mame` path, or no `qsound_hle.zip`, only after it has converted her
  pictures. That costs the player some seconds.
