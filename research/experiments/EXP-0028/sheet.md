# HW-001 physical Saturn test sheet

This sheet covers the EXP-0027 combined image. It is for one tester working
through it in order. Each step uses only the pad and the stock menus. The
expected results come from Mednafen 1.32.1
([EXP-0027](../EXP-0027/README.md) gate and the
[EXP-0028](README.md) route checks). The physical result columns are left
for the tester. Run every case with **no cartridge** and with the **4 MiB
Extended RAM Cartridge**. Power off to change cartridges.

To print and fill in by hand, use the PDF version of this sheet:
`uv run research/experiments/EXP-0028/sheet_pdf.py` writes
`build/EXP-0028/HW-001-sheet.pdf` (four Letter pages, black lines on
white, tick boxes per cartridge). Keep its text in step with this file.

## 1. Build under test

Build it from the pinned source with the EXP-0027 builder (see
[Reproduction](../EXP-0027/README.md#reproduction)). Check all three hashes
before burning or copying. Use no other image for this sheet.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Street Fighter Collection (USA) (Disc 2) (Track 1).bin` | 481,282,704 | `775037cc1517d23402b4577e1511f7c65beb412768a90467a9e627673b7cc494` |
| `Street Fighter Collection (USA) (Disc 2) (Track 2).bin` | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` (original) |
| `Street Fighter Collection (USA) (Disc 2).cue` | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` (original) |

```sh
shasum -a 256 build/EXP-0027/image/*
```

For a Satiator, the same three files and a `SHA256SUMS` file are on the
card in `SFA2G-HW-001` (checked 2026-12-04). Choose that entry, not the
stock `Street Fighter Collection (USA) (Disc 2)` entry.

The image has 208,310 sectors (46:17), so it fits on a 74- or 80-minute
CD-R. Track 1 is 8,709,456 bytes longer than the original because the six
added files follow the original data.

## 2. Record the setup

| Item | Tester entry |
| --- | --- |
| Tester, date | |
| Console model and region (for example HST-3220, NTSC-U) | |
| BIOS or region switch, if modified | |
| Boot method (CD-R with mod chip or swap, or optical drive emulator and firmware version) | |
| Image source: built locally, hashes checked (yes/no) | |
| RAM cartridge make and label (4 MiB case) | |
| Does the boot method use the cartridge slot? If so, how is the 4 MiB RAM supplied? | |
| Video and audio path (for example S-Video, capture device) | |
| Backup RAM state (empty, or existing Street Fighter Collection saves) | |
| Recording of the session (yes/no, location) | |

A video capture with sound lets cases H4 and H5 be checked later against
the emulator recordings. A phone video is enough for H5.

## 3. Controls used here

- Pad 1 and pad 2 are both needed for Versus. **A** confirms and **Start**
  pauses.
- **Stage select:** on the Versus screen after both fighters are chosen
  (MODE SELECT / SPEED SELECT), confirm every row with **A** on each pad.
  Pad 1 presses A, then pad 2, then pad 1, pad 2, and pad 1 again for the
  speed. **STAGE SELECT** opens. Pressing **Start** on the MODE/SPEED
  screen skips it and starts a random stage. STAGE SELECT has three columns of
  fighter names. Directions move pad 1's `1P` marker. A starts the
  match.
  - **GEN:** third column, fifth row. Right, Right, Down ×4 from AUTO.
  - **ADON:** first column, last row. Down ×6 from AUTO.
  - **BIRDIE:** second column, third row. Right, Down ×2 from AUTO.
- **Quit a match:** Start shows `1P PAUSED`. Press B to open the menu
  (CONTINUE, BUTTON CONFIG., QUIT), Down twice to QUIT, then A. The game returns
  to the title. At Mode Select the cursor is back on ARCADE.
- **Versus list:** each pad moves its own cursor (Ryu at the top, Gen at
  the bottom). Pad 2 can press Up once from Ryu to reach Gen.

## 4. Cases

Do H1 to H6 in one power-on session per cartridge. Each case starts
after the previous one.

### H1 · Cold boot and Gen Music default

1. Power on with the disc and cartridge in place. Wait for the title.
2. Start, then Start again for Mode Select. Up twice to OPTION, then A.
3. Up twice from DIFFICULTY to **GEN MUSIC**.

Expected: the disc boots through the logos to the title. Option Mode lists
GEN MUSIC between BGM TEST and BUTTON CONFIG, set to **SATURN**. Leave it
there and press Start to exit.

### H2 · Gen Music, Saturn

1. From Mode Select (cursor on OPTION), Up four times to VERSUS, A.
2. Pad 1 Ryu (A). Pad 2 Up once to Gen (A).
3. Confirm with A as in section 3, choose **GEN** on STAGE SELECT, then A.
4. Listen to the stage music for at least 60 seconds of round one. Pause
   with Start for a few seconds, then press Start again to resume. Play
   into round two.
5. Quit (section 3).

Expected: Gen's alley with the original Saturn arrangement. The body
repeats about 52 seconds (51.96 s) after it starts. Pause stops and
resumes the music, and the stream carries into round two. Hits, voices,
the announcer and the timer are unchanged.

### H3 · Gen Music, Arcade

1. From Mode Select (cursor on ARCADE), Up twice to OPTION, A. Up twice to
   GEN MUSIC, press **Right** for **ARCADE**, then Start.
2. Up four times to VERSUS, A. The list keeps Ryu and Gen. Confirm with A,
   choose **GEN**, A.
3. Repeat H2 steps 4 and 5.

Expected: the arcade (CPS-II) arrangement of Gen's theme, with the body
repeating about 50.5 seconds (50.49 s) after it starts. Pause, resume,
round two, sound effects and voices behave as in H2. GEN MUSIC stays on
ARCADE until power off, and a cold boot shows SATURN again.

### H4 · Zangief standing jab (P1 Zangief, P2 Rose)

1. Mode Select (ARCADE): Down to VERSUS, A.
2. Pad 1 **Zangief**, pad 2 **Rose**. Confirm with A, choose **ADON**, A.
3. Let round one start. Pad 2 stays still. With pad 1 idle, press
   standing light punch (X) three times about two seconds apart.
4. Quit.

Expected (EXP-0019 and EXP-0027):

| Cartridge | Jab poses | Duration |
| --- | --- | --- |
| 4 MiB | **6** distinct poses, one more than the original disc | 18–19 displayed frames |
| None | **5** poses, as on the original disc | 18–19 displayed frames |

The round timer counts at the normal rate. Rose draws normally with no
solid block or garbled sprite (D-022). The difference is only visible frame
by frame. Record video and step through it, or mark the result *not
judged by eye*.

### H5 · Rose's light Soul Spark, both orders, and Zangief's Lariat

1. Mode Select: VERSUS. Pad 1 **Rose**, pad 2 **Zangief**. Confirm with A,
   choose **BIRDIE**, A.
2. Rose throws light Soul Spark (quarter-circle forward + X) twice, a few
   seconds apart. Zangief may Double Lariat (X+Y+Z) during the
   second one.
3. Quit. VERSUS again: pad 1 **Zangief**, pad 2 **Rose**, BIRDIE. Repeat
   step 2 with Rose on pad 2 and Zangief's Double Lariat on pad 1.
4. Quit.

Expected: in both orders Rose's call and the projectile sound are the
clearer, higher-rate mirror-match versions. They sound like Rose against
Rose, not the duller Rose-versus-Zangief samples of the original disc.
Rose's side is panned to her position. Stage music and Zangief's Lariat
continue under them.

**Lariat note:** in the second match, compare Zangief's Double Lariat sound
with no cart and with 4 MiB. In Mednafen one of the Lariat's 16 repeated
key-ons can be missing (14, 15 or 16). The count follows replay timing and
not the cartridge, so no difference is expected. Note any audible gap,
dropout or level change.

### H6 · Reselect in the same session

1. After H5, Mode Select: VERSUS. Pad 1 **Rose**, pad 2 **Ryu** (pad 2
   Down twice from Zangief). BIRDIE.
2. Two light Soul Sparks. Quit.

Expected: Rose versus Ryu uses the original mixed Soul Spark sounds, as on
the stock disc. No sound is missing or garbled, and the game loads and
plays normally.

### H7 · Cammy's Arcade run

H7 needs two Arcade clears in one power-on session for each cartridge. The
unlock is held in work RAM. EXP-0024 left its backup persistence open.

1. **Unlock (stock rule).** Mode Select: ARCADE. From Ryu, Right, Right,
   Down, Down, Down to **M. Bison**. Do not press Start. Confirm with X,
   then Manual and Normal speed. Clear Arcade **without a continue**. After
   the ending and credits, at the first-place initials prompt, enter
   **C A M** and End. (Right twice for C, confirm. Confirm A. Right twelve
   times for M, confirm. Confirm End.)
2. **Select Cammy.** At the title, Start for Arcade. Move to M. Bison, press
   **Start twice**, and check that Cammy's portrait and name appear. Confirm
   with X, then Manual and Normal.
3. Play the run. If you lose once, continue and reselect Cammy with Start
   twice on the Bison cell.

Expected: every fight loads and plays. After each win Cammy has her own
WINNER screen with her portrait and one of four quotes. Her seventh
opponent is Charlie and the eighth is M. Bison. There is no Shin Akuma or
rival, no pre-fight boss demo and no ending story (deferred). After
Bison's defeat the stock credits roll, followed by CONGRATULATIONS (not
after a continue), the initials and ranking, and the title. If the game
locks up, resets or shows a black screen, record where.

After the session, power off and on once and check whether Cammy is still
selectable (record only; not required).

## 5. Results

Fill one row per case and cartridge. Use *pass*, *fail*, *not run* or *not
judged*. Describe each difference from the expected result above.

| Case | No cart | 4 MiB | Differences from Mednafen, notes |
| --- | --- | --- | --- |
| H1 cold boot, GEN MUSIC = SATURN | pending | pending | |
| H2 Gen, Saturn music, loop, pause, round two | pending | pending | |
| H3 Gen, Arcade music, loop, pause, round two | pending | pending | |
| H4 jab poses (6 with 4 MiB, 5 without) | pending | pending | |
| H5 Soul Spark, Rose P1 | pending | pending | |
| H5 Soul Spark, Rose P2 | pending | pending | |
| H5 Lariat with no cart and 4 MiB | pending | pending | |
| H6 Rose vs Ryu reselect | pending | pending | |
| H7 Bison clear and CAM unlock | pending | pending | |
| H7 Cammy selection and clear | pending | pending | |
| H7 unlock after power cycle (optional) | pending | pending | |

The 2026-12-04 run is recorded in
[EXP-0028](README.md#physical-results-2026-12-04).

Return the completed sheet, any recordings and the setup table. The agent
records them in `TASKS.md` under HW-001, separate from the emulator results.
