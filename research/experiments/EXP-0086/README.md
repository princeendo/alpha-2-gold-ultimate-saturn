# EXP-0086 — More costume colours for both Cammys

Task: CAM-021
Status: DONE
Confidence: confirmed in Mednafen 1.32.1 on every Arcade screen and in Versus
fights, for the colours listed under Results. Not run on a physical Saturn.

## Question

Can Alpha Cammy offer more than her two colours, and Classic Cammy the SSF2
set? Which colours, and what has to change?

## Decisions (Colin, 2026-12-23)

- Classic uses the SSF2 colour set.
- Classic uses the first six; the mauve and teal sets are left out, since
  there are six face buttons.
- The new colours are on by default. 0.2.0 stays as it is; its recipe passes
  `--colours off`.
- Regular uses the Alpha 3 set. X-Men vs. Street Fighter was the first idea,
  but has nothing new (below).

## Colour sources

CPS words `0RGB`, from byte-swapped ROM members. [preview.py](preview.py)
reads them and renders both sets on her idle frame (`build/EXP-0086/colours.png`).

| Source | Location | Colours |
|---|---|---|
| SSF2 `ssf2.zip` `ssfe.04` | `0x15B8E` + n·`0x22` | 8: green/red beret, white/pink, pink, silver/orange, blue/red, grey/red, mauve, teal |
| Alpha 3 `sfa3.zip` `sz3.09c` | `0x30814` + n·`0xA0` | 6: dark green, lime, light blue, deep blue, pink-red, purple |
| X-Men vs. Street Fighter `xmvsfu` | live, CPS-2 `0x914220`/`0x9141E0` | 2: blue on any punch, green on any kick |

- XvSF was run once per button ([xvsf_colours.sh](xvsf_colours.sh),
  MAME 0.289). Its two match the Saturn's punch and kick colours closely.
- Alpha 3's third palette equals XvSF's live blue word for word in all 15
  colours, which identifies the block as Cammy's. The other five are read by
  position and spacing. Not checked in the running game.
- Which SSF2 button gives which colour is not established.

## How the game picks and loads a colour

Stock `0.BIN` at `0x06008000`, `SELECT.Z` at `0x06066000`.

- `0x06016910(slot, input)` turns the confirm button into the variant stored
  at slot `+0xCC`. It reads three kick bits (`0x70`, table `0x06047D50`) and
  three punch bits (`0x700`, table `0x06047D58`), giving 0–5.
- For fighter IDs in the mask `0x5F000000` (literal `0x0601698C`; IDs
  `18`–`1C` and `1E`) it keeps only bit 0, so two variants. The rest of the
  roster has six. `SELECT.Z` `0x06069020` holds the same mask.
- Arcade and Versus select both call it (`SELECT.Z` literals `0x0606829C`,
  `0x0606B324`).
- Fight colours are in `PLAYER.COL` (25,920 bytes, loaded at `0x25E77340`),
  `0xA0` bytes a variant, at the offset in word table `0x0604EFEC[ID]`.
  Cammy's is `0x6400`: variant 0 there, variant 1 at `0x64A0`, the end of
  the file. This is the round-start source that EXP-0047 did not find.
- `SELECT.PAK` `0x66CC0` and `SELECT_S.PAK` `0x5B4C0` embed the whole file.
  Only `0xAB` zero bytes follow it in `SELECT.PAK`; four more variants need
  `0x280`.

## Button test

[variant_probe.sh](variant_probe.sh), EXP-0085 image, no cart, Alpha Cammy on
the Arcade roster. The only change is the mask literal, in RAM.

| Mask | X | Y | Z | A | B | C |
|---|---|---|---|---|---|---|
| `5F000000` (stock) | 0 | 0 | 0 | 1 | 1 | 1 |
| `1F000000` (`1E` cleared) | 0 | 2 | 4 | 1 | 3 | 5 |

So one byte gives her the six variants. The run was stopped after this table,
during a last step that has been removed from the script.

## Fight colours

The first plan was to extend the VRAM table. It was dropped: every other screen
that indexes by `+0xCC` would have read past her two palettes. Instead
[fight_colours.py](fight_colours.py) (`build_combined --colours on`) keeps `+0xCC` at 0 or 1 and stores the 0-5 choice at slot `+0x11E`,
which no stock code uses. A screen without the change shows a stock palette.

| Button | X | A | Y | B | Z | C |
|---|---|---|---|---|---|---|
| Choice | 0 | 1 | 2 | 3 | 4 | 5 |
| Regular | light blue (stock) | lime (stock) | dark green | deep blue | pink-red | purple |
| Classic | green, red beret (as 0.2.0) | white, pink | pink | silver, orange | blue, red | grey, red |

| Location | Change |
|---|---|
| `0.BIN` `0x06016910..0x0601698F` | Button function reassembled; also stores the choice. Its spare bytes hold the timer portrait's beret colours by side |
| `0.BIN` `0x06049F6C..0x06049FAB` | EXP-0051's suit routine becomes a jump to the side's `paint`, then the end of the overlay dispatcher |
| `0.BIN` `0x060498DC..0x0604991B` | Overlay dispatcher: P2's beret uses bank `0x5F` when both are classic |
| `0.BIN` `0x060107D4..0x060107FF` | Timer portrait: jump to the side's colours |
| `PLAYER.Z` round-init cave | Runs the colour step for any Cammy (`2778` to `2668`, `E202` to `0009`) |
| `PL1E0.Z`, `PL1E1.Z` end | `paint` and its tables, 424 bytes |

Two players: if both choose the same variant parity the game moves the second
to the other one. The choice still stands unless both chose the same colour;
then the second gets the stock alternate.

Results (`versus_colours.sh`, `arcade_colours.sh`):

- `fight` (`43696e9a...`): all six colours of each look equal the table at
  round one, P1 even and P2 odd; X against X gives blue and lime.
- `fight2` (`53073f6b...`): each classic beret has its own bank. **Fault:** P1's
  timer portrait took P2's beret. A PC-relative load sat in a delay slot,
  where the SH-2 counts from the branch target. A test now rejects that.
- `fight3` (`48f77d5f...`): both portraits right. Arcade fight one with Z,
  Regular without a cart and Classic with 4 MiB, shows the chosen colours.

## Select screen and first map

[select_colours.py](select_colours.py) appends `repaint` and its rows to
`SELECT.Z` and points EXP-0085's `filled` call at it. After the confirm it
writes the chosen colour over her sprite, portrait and beret banks. The portrait
shades spread each colour's five shades evenly over the six or seven it has;
the same rule gives EXP-0056's sweater greens and beret reds exactly.

Image `select1` (`707ffbb2...`), P1, no cart: Regular Y and C, Classic A and B
show the chosen colour on the portrait, the figure, the first map and in fight
one. Before the confirm she keeps her usual colours.
P2 and reselecting after a continue are covered below.

## Portraits, continue figure and endings

`0x0600B00C..0x0600B807` in `0.BIN` is the stack of the game's task 4. Task
stacks are set up at `0x0600F024`. Every call to the task starter
`0x0600F0D6` in the stock files passes 0-3, the 2,044 bytes are zero on disc,
and they were zero in 45 save states from EXP-0083 to EXP-0086. The new
resident code uses 768 of them plus a 160-byte buffer at the end.

[portrait_colours.py](portrait_colours.py):

| Location | Old | New |
|---|---|---|
| `0.BIN` `0x0600B00C..0x0600B807` | zeros | `compose` (her portrait palettes for the chosen colour), `figure`, tables, buffer |
| `0.BIN` `0x0602486A..0x060248B7` | EXP-0067 exchange copies | the same, her palettes from `compose` |
| `0.BIN` `0x0602ABC8..0x0602AC19`, literal `0x0602AC74` | EXP-0067 VS source choice | the same |
| `0.BIN` `0x0602AA78..0x0602AAC3` | EXP-0065 WINNER hook | the same, on both loader paths; eye bank from the stock blue |
| `0.BIN` `0x0602267C..0x0602268B` | `88018B056053881E8B02EC604C007B01` | call to `figure`, which picks the dimmed palette and writes the beret bank |
| `CONT.Z` table entries 194-203 | `FF` | dimmed palette per colour (45% of each channel; Classic green stays EXP-0068's) |

The exchange pack repeats her blue as its second variant, so stock-lime Cammy
talked in blue. With `--colours on` she is lime there as well.

[ending_colours.py](ending_colours.py) keeps the approved pictures and changes
only palette words. In the three pictures of her, her clothes own 201 palette
entries in Regular's set and 142 in Classic's. `ENDING.Z` gets their positions,
the words for each new colour and `stub`; the pack loader's literal
`0x0602FA1C` points at `stub`, which runs the old loader and then writes the
words into the colour shadow before the fade-in.

**Fault found and fixed** (`face1`): the continue figure was dimmed blue for
Regular Z. `resolve` returns the stock colour for a CPU fighter, and a beaten
human's slot already reads as one there. After a fight `+0x11E` holds the colour
`paint` showed, so `figure` and `stub` read it directly.

### Results

Image `face3`, Track 1 `2fdc8f135e07f05e...`, rebuilt identically as `face3b`.
Shots were read by eye. Unit tests run the new SH-2 code for all 12 choices.

| Run | Colours | Shown correctly |
|---|---|---|
| `clear.sh`, Arcade to the ending, P1 | Regular B (4 MiB), Regular Y (no cart), Classic A (no cart), Classic Z (4 MiB) | WINNER, second map, VS, fight, all three ending pictures of her (Bison's picture and the monitor unchanged), name entry |
| `screens.sh demo`, `winner` (`face1`) | Regular Z, Classic C | exchange with Dhalsim, WINNER |
| `screens.sh continue` | Classic C (`face1`), Regular Y | continue figure, dimmed and lit |
| `screens.sh reselect` | Classic A, then C | the new colour at the confirm and in the fight |
| `p2_arcade.sh` | P2 Classic B beats P1 Regular C | both select figures, P2's WINNER, map, VS and fight |

Versus has no VS or WINNER screen; it goes from the fight to the player select.
In every save state read from these runs, the code at `0x0600B00C` was unchanged.
All four clears returned to the title with no SH-2 exception logged.

## Open

- The red glove in the corner of the WINNER and VS portraits keeps the stock
  red in every colour.
- Training with the new colours was run later, without a cartridge
  ([EXP-0087](../EXP-0087/README.md#release-checks)).
- Not run on a physical Saturn.
