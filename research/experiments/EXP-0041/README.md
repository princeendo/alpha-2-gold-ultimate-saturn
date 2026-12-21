# EXP-0041 — Stock pre-fight boss demo format

Task: CAM-007
Status: DONE
Confidence: SUPPORTED

Evidence tier: static disassembly of the pinned stock disc, plus Mednafen
runs on stock M. Bison checkpoints with no cart. RAM-only pokes were used for
four controlled checks. No disc byte changed. No physical Saturn result.

## Observation and hypothesis

Every Arcade route goes through `0x0600E2B4`, which loads a
`BDMUSxx.PAK` pre-fight demo by the human fighter's ID. For Cammy (`1E`)
this faults ([EXP-0026](../EXP-0026/README.md#boss-demos), D-033).
CAM-008 to CAM-010 need the format before Cammy can get her exchanges
([scripts](../../../docs/cammy_arcade_scripts.md)). Hypothesis: the pack
holds the scene's graphics, the dialogue is stored elsewhere, and code
tables select the speakers and messages.

## Controlled change and prediction

No disc byte changed. A static read of `0.BIN` and the fighter overlays
predicts each scene's records, speakers and limits. Stock Bison checkpoints
then replay the Shin Akuma and final demos, and the traced draws must
match the predicted records and speaker bytes. Controlled RAM checks, one
variable each, test the decoded limits:

| Run | RAM change (bus address, bytes) | Prediction |
| --- | --- | --- |
| `width` | 40-character ruler `1234567890…` at `0x060AEA40` and `0x060AEA94` (first line of final messages 1 and 2) | No width check in the printer. Visible width set by the box and portrait. |
| `five5` | Final speaker string `0x0604B602` = `00 01 00 01 00 FF` (stock `00 01 00 01 FF`) | A 5th message reads list+`0x80`, Shin Akuma's first record. |
| `flag1` | Record flag `0x060A74E4` = `01` (stock `03`) | Only line 1 is drawn, two rows lower. |
| `line4` | Line 3 of final message 1 becomes `you could be unequaled.\nLINE 4 TEST` | The printer's newline puts a 4th line below the box. |
| `rival` | Human `+0xE4` (`0x0604F668`) = `05` (stock `00`) | The rival check fires: opponent `0x0604B5B0[0A]` = `03`, `+0x8B` = `0A+21` = `1F`, speakers `01 00 01 00` from list+`0x60`. |

**Failure cases.** This task has no design review of its own. As in
[EXP-0036](../EXP-0036/README.md), the only committed design review that
names a failure case is INT-001's: `--layout prototype` must exit 1 and
write nothing. That case was rerun. CAM-007's own failure case is the one
the supplied text forces: the Bison exchange has five speaker turns, and a
stock final scene has four record slots (`five5` above).

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Pinned Track 1 | 472,573,248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| `0.BIN` (extracted) | 291,368 | `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d` |
| `BDMUS0A.PAK` | 38,912 | `e8c42ba820822c75fb7d34ccdae93ee24e585256cdcbff898e532deab3c15dda` |
| `PL0A0.Z` (Bison, P1 overlay) | 75,847 | `b7435b396844021f1b54ee31a588957a16a94154d70458b6a7c6e89ebbc617b6` |
| `PL1E0.Z` (Cammy, P1 overlay) | 83,803 | `276e5a2ecb17671686f61266cf309f0207cf12d68e5236bc64e23eced378b474` |
| EXP-0039 `bison-none/clear-vs09.mc0` (stock Bison, live 7th fight) | 2,362,444 | `eb787d2c79bf518aeacaeb57c4366b4c454acedcd0901ce275bd98e7c3de7b4c` |
| EXP-0039 `bison-none/clear-vs14.mc0` (stock Bison, live Shin Akuma fight) | 2,285,324 | `09d9c1cafc47e733062854e10a2047f8961da6eb2862b69f029e94868932b908` |

- Mednafen 1.32.1 agent build `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`,
  started by the EXP-0025 `launch.sh` (SDL dummy video and audio,
  `-sound.volume 0`, `-ss.cart none`, isolated profile from
  `local/mednafen/gold-us`). The checkpoints come from the same build and
  stock disc (EXP-0039).
- Night Warriors Deluxe at `876cd71192cd0c6e6df979bf402169d14db3471d`
  (MIT), read-only: `tools/mednafen/agent.py` (`f1752ac3…7b66`) through
  the EXP-0025 helpers, and `tools/sh2/disasm.py` (`79fa74ad…71fc`), run
  in place with `python3 -I`. Validation: it decodes `0x0601EA0C` as
  `D32A mov.l @(0x0601EAB8),r3 ! 0x060243A6`, matching the hand decode in
  EXP-0026 `build_clear.py`. Every routine below was cross-checked
  against a traced run.
- Scripts here: [split_packs.py](split_packs.py),
  [demo_scenes.py](demo_scenes.py), [demo_trace.py](demo_trace.py),
  [text_extent.py](text_extent.py) and [fit_scripts.py](fit_scripts.py).

## Procedure and exact commands

See Reproduction. `demo_trace.py … win` wins rounds on time by writing
the CPU's life and the timer, as in EXP-0026. The demo itself runs
through the stock path. Frame numbers in the logs count from the
emulator start of one session, so they rise across runs.

## Observed result and evidence

### Pack layout

`0x0600E2B4` chooses the human's slot (`+0x1B` bit 0 set means P1). It
then loads the name at `0x06046064[ID]` with the transfer list at
`0x060458D8[ID]` (32-byte lists at `0x06045538 + 0x20*n`, name strings at
`0x06042214`). Twenty-nine packs serve 30 IDs (`13` uses `BDMUS11`). Each
pack has four chunks, each starting on a 2,048-byte boundary:

| Chunk | Destination | Size | Content | Shared |
| ---: | --- | --- | --- | --- |
| 1 | VDP2 `0x77000` | `0x1820` | Dialogue font. Byte-identical to the ending packs' chunk at the same address (EXP-0039) | All packs |
| 2 | Work RAM `0x0606D000`, then VDP1 `0x44000` | `0x3000`/`0x4000` | Human's portrait tiles (16x16, 4bpp, from VDP1 `0x44080`) and more | Alternate IDs share it (`14`=`02`, `17`/`1B`=`00`, …) |
| 3 | Work RAM `0x06073100` | `0x900` | Portrait colours: four `0x240` blocks (human, final opponent, rival, Shin Akuma), each six `0x60` colour variants | Unique per pack |
| 4 | Work RAM `0x06071000` | `0x20C0` | Portrait layout tables, one per base fighter, pointed to by `0x0604B6B0[ID]`. Bison's entry starts `001D 0006 06072294`, 29 tiles | All packs |

No text is in the pack.

### Dialogue text

The dialogue is plain ASCII in each fighter's own overlay (`PLxx0.Z` at
`0x060A2C00`, `PLxx1.Z` at `0x060BFC00`), after its win quotes. The
overlay's init code stores a record-list pointer in `0x0600C0A4` (slot
byte `+0xA1` = 0) or `0x0600C1A4` (slot 1). The list has exactly 35
entries: 24 win-quote entries, rival records at +`0x60`..`0x6C`, final
records at +`0x70`..`0x7C`, and Shin Akuma records at +`0x80`..`0x88`.
Unrelated data follows it. A record is 20 bytes: a line-count byte, a
padding byte, x and y words and a colour byte (all written by the draw
routine), then three line pointers. Unused lines point to a blank
string.

The draw routine `0x0601B1AA` (R4 = speaker, R5 = record) puts the
speaker's text in the upper box (speaker `00`, the human) or the lower
box (`01`, the opponent). The column comes from `0x060494D4[speaker XOR
(+0x1B & 1)]` (cell 11 or 2). The start row comes from
`0x060494D8[3*speaker + count-1]` (rows 9/8/7 or 21/20/19), so 1–3
lines sit centred, two rows apart. The printer `0x0601B5AE` writes
two-word cells into a 64-cell-wide map shadow at `0x060FD200`, with cell
`0x3B40 + 2*char` on top and the next cell below: an 8x16 font for
`0x20..0x7F` from chunk 1. It stops at NUL or `#`, and `\n` starts a new
row one cell to the right. It never checks width.

[demo_scenes.py](demo_scenes.py) lists all 317 pre-fight records of IDs
`00`–`1D` (`13` has no overlay). In every record the count byte equals
the number of non-blank lines. The longest stock line is 32 characters
for the human (Rolento) and 30 for an opponent. Rival scenes have 3 or 4
messages, finals 4, Shin Akuma 3.

### Scene selection and order

| Scene | Set by | `+0x8B` | Speaker string (`00` human, `01` opponent, `FF` end) | Records | Colour block |
| --- | --- | --- | --- | --- | --- |
| Final | `0x0601EBE2` | `0x0604B472[ID]` (0–`12`) | `0x0604B5D0 + 5*index` | list+`0x70` | `0x06073340` |
| Rival (mid-boss) | `0x0602431C` | index + 21 (`15`–`27`) | `0x0604B62F + 5*index` | list+`0x60` | `0x06073580` |
| Shin Akuma | `0x060243A6` | `2A`, or `2B` for IDs in the path's mask | `0x0604B68E` = `00 01 01 FF` | list+`0x80` | `0x060737C0` |

The demo state machine is `0x0604B694[word 0x0604F36E]`:

1. `0x060244CA` requests music cue `1E`, or `1F` when stage word `+0x40`
   is `12`.
2. `0x06024528` sets up.
3. `0x06024906` shows a message, ending when a speaker byte has bit 7 set.
4. `0x06024954` and `0x06024974` wait 240 frames or for a button.
5. `0x060249FC` restores VDP2 and clears `+0x84`.

Each step advances the speaker pointer `0x06063C80` by one byte and the
record pointer `0x06063C7C` by four. The human's palette is chunk 3
block 0 plus `0x60` times the human's `+0xCC`. The opponent's palette is
the scene's block plus `0x60` times the opponent's `+0xCC`. The human's
portrait is laid out from `0x0604B6B0[ID]` over the chunk-2 tiles.

The opponent's portrait does not come from the pack. In the dumps it is
VDP1 tiles at `0x7B800`.. (Shin Akuma) and `0x73C00`.. (Ryu), colour word
`0x36B0`. The same tiles stay at that address through the following live
fight, they are not in work RAM, and they are not raw in any disc file.
VDP1 write watchpoints caught no writer, presumably because the writes
are DMA. Their file source is unconfirmed.

### Traced stock runs (stock Bison, no cart)

| Run | Check and fields | Draws (speaker, record, text) |
| --- | --- | --- |
| `shin` from `clear-vs09` | `0x060243A6` set `+0x84=1`, `+0x8B=2A`, `+0xA9=FF`, opponent `14`. At the check: `+0x1B=01`, `+0x1C=00`, `+0x54=0007`, `+0x8C=00`, human `+0xCC=00`, `+0xA1=00`, `+0xD3=00`, `+0xE4=00`, `+0xE6=07`, `+0xE9=00` | `00 060A7534` "Who are you?!"; `01 060A7548` "I am power made fleash!"; `01 060A755C` "Fell how weak you truly are!" |
| `final` from `clear-vs14` | `+0x8B=0A`, `+0xA9=00` | `00 060A74E4` (3 lines) "You're an impressive street / fighter Ryu.  With my guidance / you could be unequaled."; `01 060A74F8`; `00 060A750C`; `01 060A7520` |
| `watchp` repeat of `shin` | Same draws. The VDP1 dump equals `shin` (`41b51df5…e936`) | — |

The five final-scene variants below produced the same VDP1 dump as
`final` (`225032d3…452e`). The text pokes change only the VDP2 text
layer.

| Controlled run | Observed |
| --- | --- |
| `width` | The upper box shows 32 ruler characters inside the box (cells 11–42); a 33rd sits on the border at the screen edge. The lower box shows 32 (cells 2–33, x 16–271) before the opponent's portrait covers the rest. The printer drew on with no wrap. The stock 30-character line ends at x = 326, so the pitch is 8 px. |
| `five5` | Five messages. The 5th drew record `060A7534` "Who are you?!" with speaker `00`. No fault. The typo run `five` (seven bytes, six messages) also drew `060A7548` as the 6th. |
| `flag1` | Only "You're an impressive street" was drawn, centred two rows lower. |
| `line4` | The 4th line was drawn one cell right, below the upper box and over its bottom border. |
| `rival` | Both checks ran. The rival check, which runs second, left opponent `03`, `+0x8B=1F` and `+0xA9=01`. Draws: `01 060A7494` "You're the commander of / Shadaloo? / I expected more."; `00 060A74A8`; `01 060A74BC`; `00 060A74D0`. |
| Design-review failure case | `--layout prototype` exit 1, no output, `Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3` |

### Challenger conditions (static, matched by the runs above)

Both checks run before every Arcade fight from `0x0601EA0C`. As
EXP-0026 found, Versus, Training and the challenger flag skip them. Each
check returns when `+0x1B` = 3 (two humans) or the human's `+0xE9` is
set. Then:

- **Shin Akuma, `0x060243A6`.** Requires bit `0x14` clear in the
  defeated mask `+0x50`. If `+0x8C` is set, he is chosen at once.
  Otherwise all of these must hold: `+0x1C` = 0, human `+0xD3` = 0,
  (human `+0xCC` & 1) = human `+0xA1`, match word `+0x54` = 7 (the eighth
  fight, or the ninth after a rival fight; static reading, EXP-0066), and human `+0xE6` ≥ 3. It writes `+0xA9=FF`, opponent `14`,
  `+0x83=0`, `+0x84=1` and `+0x8B=2A`. `+0x8B` becomes `2B` when the human's ID
  bit is in `0x30042210` (with `+0x8C`) or `0x70042210` (otherwise; that
  mask includes `1E`). The demo treats `2A` and `2B` alike. Other readers
  of `+0x8B` were not traced.
- **Rival, `0x0602431C`.** The rival is `0x0604B5B0[ID]`. Requires that
  rival's bit clear in `+0x50`, human `+0xE4` ≥ 5, `+0x1C` = 0 and human
  `+0xD3` = 0. It writes `+0x84=1`, `+0xA9=1`, the opponent ID, and
  `+0x8B` = index + 21. It does not test what the Shin Akuma check wrote,
  so when both hold the rival wins (`rival` run).

What `+0xE4`, `+0xE6`, `+0xE9`, `+0xD3`, `+0x1C` and `+0x8C` count was
not established. Stock Bison's time-over route had `+0xE6=07` and
`+0xE4=00`.

### Shin Akuma exchange and Cammy's tables

The generic exchange is not stored once. Every overlay holds its own
copy at list+`0x80`..`0x88`, with identical text in all 30, typos
included ("fleash", "Fell"). Cammy's stock overlay `PL1E0.Z` already has
a 35-entry list at `0x060A8040`. Its text is a copy of Bison's: win
quotes, rival, final and the Shin Akuma exchange.

Per-ID reads for `1E`, and room for a 31st entry:

| Table | Entries | Value at `1E` | Room in place |
| --- | ---: | --- | --- |
| Names `0x06046064` | 30 | `0x00014000` (first word of the live transfer list `0x060460DC`, used by `0x0600E332`) | None. One literal, `0x0600E3D8` |
| Transfer pointers `0x060458D8` | 30 | `0x00011100` (the ID-00 ending transfer list `0x06045950`) | None. One literal, `0x0600E3D4` |
| Transfer lists `0x06045538` | 30 × `0x20` | — | None. The pointer table follows |
| Name strings `0x06042214` | 29 × 12 | — | None. `ENDING00` follows at `0x06042370` |
| Scene index `0x0604B472` | 32 bytes before `0x0604B492` | `1E`, beyond the 19 scenes | Slot exists and is unreferenced; needs a valid value |
| Rival `0x0604B5B0` | 32 bytes before `0x0604B5D0` | `09` | Slot exists; CAM-009 wants Dhalsim (`0F`) |
| Portrait layout `0x0604B6B0` | 30 | `0x00004B1C` (start of `0x0604B728`) | None |
| Speaker strings `0x0604B5D0` | 19 + 19 + 1, packed | — | None for a 20th scene |

### Fit of the supplied scripts

[fit_scripts.py](fit_scripts.py) wraps the supplied wording at 32
characters. The Dhalsim exchange needs 2 + 2 + 1 = 5 records, because
Cammy's and Dhalsim's first messages wrap to four lines each. The Bison
exchange needs five records, one per speaker turn. A rival or final
scene has four slots, a record shows at most three lines, and `\n` puts
a 4th line outside the box.

## Conclusion and uncertainty

The hypothesis holds. `BDMUSxx.PAK` carries only the font, the human's
portrait tiles, the portrait colours and the layout tables. The
dialogue is ASCII in the human's own overlay, drawn by a font printer.
The scene type is set by the challenger and final checks through
`+0x8B`. Fixed tables give the speaker order, and fixed offsets into the
overlay's record list give the messages. The decoded rules predicted
every traced draw.

Consequences for CAM-008 to CAM-010:

- Cammy needs valid entries in the BDMUS name/transfer tables, the
  portrait table, and either a new speaker string or an existing scene
  index. Her overlay already has a usable list and the generic Shin
  Akuma text.
- The supplied Dhalsim and Bison exchanges do not fit the stock slots
  with the wording kept. Each needs a fifth record. The smallest
  decision is Colin's: allow a code change that gives Cammy's scenes
  more than four records, or approve shortened wording that fits four.

Not established:

- The opponent portrait's file source.
- What the counters `+0xE4`, `+0xE6`, `+0xD3`, `+0xE9`, `+0x1C` and
  `+0x8C` mean.
- Where else `+0x8B` (`2A` versus `2B`) is read.
- The use of chunk 2 beyond the portrait tiles.
- The layout with P2 as the human (mirrored columns; not run).
- Mednafen with no cart only; no physical result.

## Reproduction

From the repository root in Bash. Restore EXP-0039's
`local/evidence/EXP-0039/bison-none` checkpoints first (its
Reproduction section, or the homelab archive).

```sh
exp=research/experiments/EXP-0041
files=build/EXP-0041/files
./invenv.sh python -m tools.disc.iso9660 \
  "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract "$files" > build/EXP-0041/track1.json
./invenv.sh python -B "$exp/split_packs.py" "$files" build/EXP-0041/chunks
./invenv.sh python -B "$exp/demo_scenes.py" "$files" --json build/EXP-0041/scenes.json
./invenv.sh python -B "$exp/fit_scripts.py" 32
python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py "$files/0.BIN" \
  --base 0x06008000 --start 0x06024528 --end 0x06024A80

run="$PWD/local/evidence/EXP-0041/bison-shin"
mkdir -p "$run"
cp local/evidence/EXP-0039/bison-none/clear-vs09.mc0 local/evidence/EXP-0039/bison-none/clear-vs14.mc0 "$run/"
bash research/experiments/EXP-0025/launch.sh "$run" \
  "$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
t="./invenv.sh python -B $exp/demo_trace.py $run"
$t shin clear-vs09 8000 win | tee "$run/shin.log"
$t final clear-vs14 9000 win | tee "$run/final.log"
ruler=$(python3 -c "print(('1234567890'*4).encode().hex()+'00')")
$t width clear-vs14 9000 win poke AEA40 "$ruler" poke AEA94 "$ruler" | tee "$run/width.log"
$t five5 clear-vs14 9000 win poke 4B602 0001000100FF | tee "$run/five5.log"
$t flag1 clear-vs14 9000 win poke A74E4 01 | tee "$run/flag1.log"
line4=$(python3 -c "print(b'you could be unequaled.\nLINE 4 TEST'.hex()+'00')")
$t line4 clear-vs14 9000 win poke AEA7C "$line4" | tee "$run/line4.log"
$t rival clear-vs09 9000 win poke 4F668 05 | tee "$run/rival.log"
$t watchp clear-vs09 8000 win watch 25C7B800-25C7B803 watch 25C44080-25C44083 | tee "$run/watchp.log"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
```

Design-review failure case (expect `exit 1 output absent`):

```sh
out=build/EXP-0041/prototype; rm -rf "$out"
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  "$out" local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin --layout prototype \
  > local/evidence/EXP-0041/design-review/build-prototype.log 2>&1
echo "exit $? output $([[ -e $out ]] && echo present || echo absent)"
```

### Evidence (`local/evidence/EXP-0041/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `bison-shin/shin.log` | 2,944 | `488c1584317b143babdad8c8b01463e185eb06a7dc1c08c06ad2a865c58b2757` |
| `bison-shin/final.log` | 3,291 | `882c4ff254592f8569df2a26f254ed9d3bdeff0c1218cf57f98f52c74dd3eec0` |
| `bison-shin/width.log` | 3,507 | `a95eb76b99140d6ffb94f8ebb28650def915c427c97be14936d984427869e6d4` |
| `bison-shin/five.log` (typo run) | 3,764 | `7c8ac1a8d993174c9db86afb2b449a1c58c4278e892070b4040351d42c4b58b5` |
| `bison-shin/five5.log` | 3,554 | `82f7a041e8f5d58d1c060823ddc1ffdd0b71e418b78aea79da2e29bb7dc16a78` |
| `bison-shin/flag1.log` | 3,340 | `2008edd76c709ea38859fff676703a7b8c81b9be7dd20af3c4e6d01159e3a1e5` |
| `bison-shin/line4.log` | 3,412 | `176aa83239a4ddea40d74ebd866a8d4353c1d5fc8b70755282aad453fa94e59a` |
| `bison-shin/rival.log` | 3,300 | `207a4ac9f0d1bc72a6dfe87df5e20bb93e6b2b74f8b5682df49a21455b4e5c3a` |
| `bison-shin/watchp.log` | 2,982 | `6bd892313a62164724557480652d9c62c4e9772e678895f1914a5dc7c0f761fe` |
| `bison-shin/shin-m01.png` | 14,253 | `8f181953944600bb4c3a432f6851cfa4b8e9627115a7bac8c968d8a8e65e91ec` |
| `bison-shin/shin-m02.png` | 15,420 | `364784042f2b715d9f15768923125da17f6f4546b7a078fc8e797989c7238bac` |
| `bison-shin/final-m01.png` | 15,716 | `1ae859b3b4412bf3a8f0c84749289c2cafd042c588db89ad966ebafb7a134559` |
| `bison-shin/final-m04.png` | 16,233 | `f0f469c13f39dd1aef1feea3acfd688f33e9de2961fcbc47f9a6e29f1d511b79` |
| `bison-shin/width-m01.png` | 15,512 | `a5e82c001614498ddd0b0c5da9e3f2a5af23025d520e1509619c8ea4d722c8e8` |
| `bison-shin/width-m02.png` | 15,983 | `033b9e9ebc0b36df0e7b2caf0301b694e98af6751fc47bae049fa2e821af4ff0` |
| `bison-shin/five5-m05.png` | 15,722 | `d6405e1f935f103c3f1454f06b1c44bb93e7b90b7870bbba27e01d0738dac0fd` |
| `bison-shin/flag1-m01.png` | 14,565 | `4656052275827e15c53d9c7aeaaae065f8ed1d5d4a8e386c1625eea37c1e041b` |
| `bison-shin/line4-m01.png` | 15,987 | `c617476874af73b9f6f74c882c9036465d30858f3fbbdbfc97aeda385484bec7` |
| `bison-shin/rival-m01.png` | 14,303 | `d99d9906653ceffe443629cfba6722ccdb93a385db255a30426fd9299fb5f254` |
| `bison-shin/shin-m01-vdp1vram.bin` | 524,288 | `41b51df560c2c69617773ce9b02582b0b4180b96d4b6c02ea96e412b08c4e936` |
| `bison-shin/final-m01-vdp1vram.bin` | 524,288 | `225032d3da0add736d24ebddd5a2c9237d809546ab26265883719e176e78452e` |
| `design-review/build-prototype.log` | 11,265 | `59c0b5b18a91171dba5aa14c8d43eda3dcb140c3031e7bd41a7ab4655ab5e64e` |

Generated listings (`build/EXP-0041/`): `scenes.json` (50,975 bytes,
`e3e93661a7a432dbc154591447b439cae5400151f94058b2a6c0490c15a6568a`) and
the `BDMUS0A` chunks `65cbd5db…`, `2a8e3fd4…`, `f96ddd5d…`, `bb6de8bb…`.
