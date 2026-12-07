# HW-002 physical Saturn test sheet

This sheet rechecks the HW-001 differences on the builder's default image.
That image has Cammy from a cold boot (CAM-005), her stage music (CAM-004)
and the matched arcade Gen level (BGM-003). It is for one tester working
through it in order. Each step uses only the pad and the stock menus. The
expected results come from Mednafen 1.32.1 (the
[EXP-0034](README.md) route checks and the records each case cites). The
physical result columns are left for the tester. Run every case with **no
cartridge** and with the **4 MiB Extended RAM Cartridge**. Power off to
change cartridges.

**Please record this session with sound.** A video capture with sound,
or at least a phone video, lets the Gen Music level, the H4 jab poses and
the H5 Rose samples be checked against the emulator recordings later.
HW-001 had no recording, so those items are still unconfirmed.

To print and fill in by hand, use the PDF version of this sheet:
`uv run research/experiments/EXP-0034/sheet_pdf.py` writes
`build/EXP-0034/HW-002-sheet.pdf`. Keep its text in step with this file.

## 1. Build under test

The builder's default image, with no options (see
[Reproduction](README.md#reproduction)). Check all three hashes before
burning or copying. Use no other image for this sheet.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Street Fighter Collection (USA) (Disc 2) (Track 1).bin` | 481,282,704 | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` |
| `Street Fighter Collection (USA) (Disc 2) (Track 2).bin` | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` (original) |
| `Street Fighter Collection (USA) (Disc 2).cue` | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` (original) |

```sh
shasum -a 256 build/EXP-0034/image/*
```

For a Satiator, the same three files and a `SHA256SUMS` file are on the
card in `SFA2G-HW-002` (checked 2026-12-06). Choose that entry, not
`SFA2G-HW-001` and not the stock `Street Fighter Collection (USA) (Disc 2)`
entry.

## 2. Record the setup

| Item | Tester entry |
| --- | --- |
| Tester, date | |
| Console model and region | |
| BIOS or region mod, if any | |
| Boot method and firmware (for example Satiator, beta 157) | |
| Entry chosen was `SFA2G-HW-002` (yes/no) | |
| 4 MiB cartridge make and label, and its 1M/4M switch position | |
| Video and audio path (for example RAD2X, capture device) | |
| Backup RAM state (empty, or existing Street Fighter Collection saves) | |
| Recording of the session (yes/no, location) | |

## 3. Controls used here

- Pad 1 and pad 2 are both needed for Versus. **A** confirms and **Start**
  pauses.
- **Versus list:** each pad moves its own cursor. Ryu is at the top, and
  the list now ends GEN, then **CAMMY**. On the first Versus visit both
  cursors start on Ryu, so **Up once** reaches Cammy and **Up twice**
  reaches Gen. Later visits keep the last fighters: move each cursor to
  the named fighter.
- **Stage select:** on the Versus screen after both fighters are chosen
  (MODE SELECT / SPEED SELECT), confirm every row with **A**: pad 1, pad 2,
  pad 1, pad 2, then pad 1 for the speed. **STAGE SELECT** opens. Start on
  that screen skips it and gives a random stage. Pad 1 moves the `1P`
  marker, and A starts the match.
  - **RYU:** Down once from AUTO.
  - **GEN:** Right, Right, Down ×4 from AUTO.
  - **ADON:** Down ×6 from AUTO.
  - **BIRDIE:** Right, Down ×2 from AUTO.
- **Quit a match:** Start shows `1P PAUSED`. Press **B** for the menu
  (CONTINUE, BUTTON CONFIG., QUIT), Down twice to QUIT, then A. The game
  returns to the title. This works in Arcade and Versus. Training differs
  (case C3).
- **Arcade and Training roster:** move to **M. Bison** and press **Start
  twice** on his cell for Cammy. Move by the portrait, not by counting
  presses: the cursor does not always start on Ryu.

## 4. Cases

Do the cases in order in one power-on session per cartridge.

### C1 · Cold boot

1. Power on with the Satiator entry and the cartridge in place. Wait for
   the title. Do not load or earn anything.
2. Start, then Start again for Mode Select. Up twice to OPTION, then A.
3. Up twice from DIFFICULTY to **GEN MUSIC**. Check it, then press Start
   to exit.

Expected: the disc boots through the logos to the title. GEN MUSIC sits
between BGM TEST and BUTTON CONFIG, set to **SATURN**.

### C2 · Cammy in Arcade, her stage music

1. Mode Select: ARCADE, A. Move to **M. Bison** and press **Start twice**.
   Cammy's portrait and name appear. Confirm with X, then Manual and
   Normal.
2. Play the first **three fights** (win or lose; continue with Start twice
   on the Bison cell if needed). For each, write the opponent and stage,
   and whether the music is **that stage's own music**, not Cammy's theme.
3. Quit (section 3) during the third fight.

Expected: Cammy is offered with no clear and no initials. Each fight
plays the opponent's stage music, as a stock fighter hears it on that
stage. Her voices and hits play normally. In HW-001 every fight played
her theme. The opponents are random. If Gen comes up, his stage follows
the GEN MUSIC setting (SATURN here).

### C3 · Cammy in Versus and Training

1. Mode Select: VERSUS (first visit, both cursors on Ryu). Pad 1 **Up
   once** to **CAMMY**, A. Pad 2 keeps Ryu, A. Confirm with A as in section 3, choose **RYU**, A.
2. Play about 20 seconds. Quit.
3. Mode Select: Down twice to TRAINING, A. Move to M. Bison, Start twice,
   Cammy's portrait appears. Confirm with X, Manual, Normal. Choose any
   dummy fighter (X, Manual, Normal). Choose NORMAL MODE.
4. Play about 20 seconds. In Training, Start opens the menu at once (CONTINUE, BUTTON CONFIG., MENU,
   QUIT): Down three times to QUIT, then A.

Expected: Cammy is in the Versus list and on the Training roster. Both
modes play **her own theme** on any stage, as the stock game does in these
modes. The rounds play normally.

### G · Gen Music levels (BGM-003)

1. Mode Select: VERSUS. Pad 1 to **Ryu** (A). Pad 2 to **Gen**, just above
   Cammy at the bottom (A). Confirm with A, choose **GEN**, A.
2. Round one, with **SATURN** music: listen for about 60 seconds. Note the
   level. Pause with Start for a few seconds, then Start to resume. Let
   round one end (time over or a knockout) and play 20 seconds into round
   two. Quit.
3. Mode Select: OPTION. GEN MUSIC, **Right** for **ARCADE**, Start.
4. Repeat step 1 and step 2 with the **ARCADE** music. Listen from the
   moment the music starts:
   - the **level** against the Saturn arrangement;
   - about **44 s** and **50–51 s** after the music starts (the loudest
     peaks, where a limiter acts for a few milliseconds): any click,
     crackle, or dip;
   - about **54 s** after it starts, where the body repeats;
   - the **pause and resume**, and the cut into **round two**;
   - whether **hits, voices and the announcer** stay as clear as with
     the Saturn music.
5. Quit. GEN MUSIC stays ARCADE until power off.

Expected: the arcade (CPS-II) arrangement now plays at about the same
loudness as the Saturn one. In HW-001 it was "a little quieter", and
EXP-0033 measured 10.4 LU quieter before the fix and within 0.1 LU after.
No click, crackle or pumping at the 44 s and 50–51 s marks. The body
repeats about 50.5 seconds after it starts (54.3 s after the intro
starts). Pause stops and resumes the music. Round two continues the
stream with no new intro. Effects and voices are unchanged and not
covered by the music.

### H4 · Zangief standing jab (P1 Zangief, P2 Rose)

1. Mode Select: VERSUS.
2. Pad 1 **Zangief**, pad 2 **Rose**. Confirm with A, choose **ADON**, A.
3. Let round one start. Pad 2 stays still. With pad 1 idle, press standing
   light punch (X) three times about two seconds apart.
4. Quit.

Expected (EXP-0019 and EXP-0027):

| Cartridge | Jab poses | Duration |
| --- | --- | --- |
| 4 MiB | **6** distinct poses, one more than the original disc | 18–19 displayed frames |
| None | **5** poses, as on the original disc | 18–19 displayed frames |

Rose draws normally. The difference is only visible frame by frame. Step
through the recording, or mark the result *not judged*.

### H5 · Rose's light Soul Spark, both orders, and Zangief's Lariat

1. Mode Select: VERSUS. Pad 1 **Rose**, pad 2 **Zangief**. Confirm with A,
   choose **BIRDIE**, A.
2. Rose throws light Soul Spark (quarter-circle forward + X) twice, a few
   seconds apart. Zangief may Double Lariat (X+Y+Z) during the second one.
3. Quit. VERSUS again: pad 1 **Zangief**, pad 2 **Rose**, BIRDIE. Repeat
   step 2 with Rose on pad 2.
4. Quit.

Expected: in both orders Rose's call and the projectile sound are the
clearer mirror-match versions (like Rose against Rose), panned to her
side. Stage music and the Lariat continue under them. The recording
settles this; by ear, note any difference.

### H6 · Reselect in the same session

1. Mode Select: VERSUS. Pad 1 **Rose**, pad 2 **Ryu**. BIRDIE.
2. Two light Soul Sparks. Quit.

Expected: Rose against Ryu uses the original mixed Soul Spark sounds. The
game loads and plays normally.

### C4 · Cammy after a power cycle (optional)

Power off and on. Mode Select: ARCADE, M. Bison, Start twice.

Expected: Cammy is offered again (CAM-005 made her available from every
cold boot).

## 5. Results

Fill one row per case and cartridge. Use *pass*, *fail*, *not run* or *not
judged*. Describe each difference from the expected result.

| Case | No cart | 4 MiB | Differences, notes |
| --- | --- | --- | --- |
| C1 cold boot, GEN MUSIC = SATURN | pending | pending | |
| C2 Cammy selected in Arcade from a cold boot | pending | pending | |
| C2 fight 1 stage music (opponent, stage) | pending | pending | |
| C2 fight 2 stage music (opponent, stage) | pending | pending | |
| C2 fight 3 stage music (opponent, stage), Quit | pending | pending | |
| C3 Cammy in Versus, her theme | pending | pending | |
| C3 Cammy in Training, her theme | pending | pending | |
| G Saturn: level, pause, round 2 | pending | pending | |
| G Arcade: level vs Saturn | pending | pending | |
| G Arcade: 44 s, 50–51 s, 54 s loop | pending | pending | |
| G Arcade: pause, round 2, effects | pending | pending | |
| H4 jab poses (6 with 4 MiB, 5 without) | pending | pending | |
| H5 Soul Spark, Rose P1 | pending | pending | |
| H5 Soul Spark, Rose P2, Lariat | pending | pending | |
| H6 Rose vs Ryu reselect | pending | pending | |
| C4 Cammy after power cycle (optional) | pending | pending | |

Return the completed sheet, any recordings and the setup table. The agent
records them in `TASKS.md` under HW-002, separate from the emulator results.
