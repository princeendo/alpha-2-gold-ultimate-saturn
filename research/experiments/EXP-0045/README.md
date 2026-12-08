# EXP-0045 — Keep Dhalsim off Cammy's course rows

Task: CAM-013
Status: IN_PROGRESS
Confidence: HYPOTHESIS

Plan: [CAM-013](../../../docs/superpowers/plans/2026-12-08-cam-013-cammy-course-rival.md).

## Observation and hypothesis

EXP-0044 found that no stock fighter `00`–`11` has its rival
(`0x0604B5B0[ID]`) in any of its 16 course rows. Cammy's rows are unchanged
stock bytes, and they hold Dhalsim (`0F`, her rival since CAM-009) in 10 of
16. In three of them she meets him before the rival can trigger, and his
beaten bit then blocks the scene. On 2026-12-08 Colin asked for this path to
be removed, because no stock fighter has it.

Hypothesis: replacing each `0F` in her rows with `09` (Rose, her stock
rival, which none of her rows contain) gives her the stock course rule.
Dhalsim then appears only as the inserted rival fight, and the course
resumes after it.

## Controlled change and prediction

Ten bytes of `0.BIN`, only with `--cammy-demo final`: `0F` → `09` at
Cammy's row offsets `00`[1], `08`[5], `18`[3], `20`[3], `28`[5], `38`[1],
`40`[4], `50`[0], `58`[5] and `68`[4] (rows at `0x0604B2EF`). The binary
change table is in Task 3.

## Inputs, tool versions, and configuration

- Stock `0.BIN` (`build/EXP-0041/files/`, from the SRC-001 disc; hash as in
  EXP-0005): 291,368 bytes,
  `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d`.
- Night Warriors Deluxe SH-2 disassembler `tools/sh2/disasm.py` at
  `876cd71192cd0c6e6df979bf402169d14db3471d` (read-only, unchanged), and
  EXP-0044 `xref.py`.

## Task 1: the insertion rule (static)

**Selector `0x060232C0(r4 = G, r5 = human slot, r6 = CPU slot)`.** If
either slot has `+0xE9` ≠ 0, it takes another path (`0x0602332E`, courses
through `0x0604B428`, which point past the per-fighter rows to
`0x0604B3EF`, `0x0604B401` and `0x0604B413`). Otherwise it reads the
course offset `G+0x61` (`0x0604F3E5`) and the human's ID `+0xA2`. It
computes `0x0604A3EF + 0x80 * ID + offset` (literal at `0x06023364`, load
at `0x060232EC`). It copies the 8 bytes to `G+0xF2`…`G+0xF9`
(`0x0604F476`).

**Progression `0x06023408(r4 = G, r5 = human, r6 = CPU)`.** It returns at
once if the human's `+0xC5` ≠ 0. Unless the CPU slot's `+0xC5` is set, it
ORs the beaten opponent's bit into `G+0x50`. The bit index is
`0x0604B434[ID]` (`0x06023424`–`0x06023452`). It sets `G+0x54` = −1, calls
the selector, and then walks the copied row from index 0. It skips every
entry whose bit is set in `G+0x50` (`0x06023466`–`0x06023492`). The walk is
bounded by the word `G+0xA2`. The first unbeaten entry becomes the CPU
fighter (`+0xA2`). Its stage is `0x0604B452[ID]` (into `G+0x40`).

So the next course opponent is the first entry in the row that has not
been beaten. The course keeps no position of its own. A rival fight sets
the rival's bit when won and leaves every course entry in place. If the
rival is also in the row, that later entry is skipped. This is the case
CAM-013 removes for Cammy.

**Readers of the course table.** The only literal to `0x0604A3EF` is the
selector's (`xref.py`: load at `0x060232EC`, literal at `0x06023364`). The
other long literals that land in `0x0604A3EF`–`0x0604B46F` point to other
tables: stage `0x0604B452` (`0x06023360`, `0x06023504`), bit index
`0x0604B434` (`0x06023500`), and the `+0xE9` courses through `0x0604B428`.
None reaches Cammy's rows `0x0604B2EF`–`0x0604B36E`.

**Stock observations that agree.** EXP-0043 D.1: Bison's route printed
`02 0E 07 10 04 0F 09 14 00`. His row is `02 0E 07 10 04 0F 09 00`, and
the inserted Shin Akuma challenger (`14`) came between `09` and the final
without displacing an entry. EXP-0043 C (`gate-c-bison`): after a loss to
the inserted rival Charlie and a continue, his next opponent was his
course's next entry (`00`). EXP-0044 `fight-none`: after the rival
Dhalsim, who was also her row's 4th entry, the next opponent was the row's
5th (`08`).

**Decision (plan Task 1):** insertion does not consume a course slot. Go
to Task 2.

## Task 2: the builder change

`research/experiments/EXP-0042/course.py` gives `course_rows(program, fighter)`
and `course_patch(program)`. The second returns `(address, 0x0F, 0x09)` for
each Dhalsim byte in Cammy's rows, and raises `ValueError` if such a row
already holds `09`. `build_demo.patch_program` applies the list after the
rival entry, through `build_arcade.replace`, which also checks each old
byte. So only `--cammy-demo final` changes. The constants (`COURSES`,
`COURSE_ROW`, `COURSE_ROWS`, `CAMMY_COURSES`, `COURSE_SUBSTITUTE`) are in
`constants.py`. Tests: `tests/unit/test_cam013_course.py`, 6 synthetic
tests that failed before `course.py` existed. The INT-001 layout test
(`DEMO_SITES`) now claims the ten bytes. Suite: 378 passed, 1 skipped
(`test_exp0033_level.py` is left out because numpy is not installed in
the project environment).

## Task 3: build and static gate

Built through the normal entry point (`build_combined`), with the same
inputs as EXP-0043. The release and prototype builds use `release.sh`'s
builder command, but write to `build/EXP-0045/` so that EXP-0036's build
and logs stay untouched.

| Image | Track 1 SHA-256 | Bytes | Result |
| --- | --- | ---: | --- |
| default (no options), `build/EXP-0045/image` | `b39f1bc24e7e6e1d454262f8e3db38de38fac9477cae4bf4e58e074d43304853` | 481,327,392 | new |
| release (`--cammy-demo skip`), `build/EXP-0045/release` | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` | 481,282,704 | **unchanged** (the v0.1.0 target) |
| `--cammy-demo skip --layout prototype` | — | — | exit 1, no output; `Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3` |

Track 2 (`77f50b84…b5ae2`) and the CUE (`a5f0d6fd…71345`) equal the stock
ones. The default `0.BIN` is 291,368 bytes,
`6e7889b54688b5a19e47fe289c4c99f69fb19f6a677a15489522b613e77a6c95`.

**Binary change** (against EXP-0043's default `0.BIN` `71484d51…f983`;
exactly these 10 bytes differ). Every other extracted file is identical,
and Track 1 differs in one raw sector (164), whose EDC/ECC is valid
(`tools.disc.sector.is_valid`).

| Address | `0.BIN` offset | Row (offset, position) | Old | New | Purpose |
| --- | --- | --- | --- | --- | --- |
| `0x0604B2F0` | `0x432F0` | `00`, 1 | `0F` | `09` | Rose in place of Dhalsim on Cammy's course |
| `0x0604B2FC` | `0x432FC` | `08`, 5 | `0F` | `09` | same |
| `0x0604B30A` | `0x4330A` | `18`, 3 | `0F` | `09` | same |
| `0x0604B312` | `0x43312` | `20`, 3 | `0F` | `09` | same |
| `0x0604B31C` | `0x4331C` | `28`, 5 | `0F` | `09` | same |
| `0x0604B328` | `0x43328` | `38`, 1 | `0F` | `09` | same |
| `0x0604B333` | `0x43333` | `40`, 4 | `0F` | `09` | same |
| `0x0604B33F` | `0x4333F` | `50`, 0 | `0F` | `09` | same |
| `0x0604B34C` | `0x4334C` | `58`, 5 | `0F` | `09` | same |
| `0x0604B35B` | `0x4335B` | `68`, 4 | `0F` | `09` | same |

**Rival in course rows** (`course-scan.txt`, rival `0x0604B5B0[ID]`): 0 of
16 rows for every fighter `00`–`11` and for `1E`, both in stock and in the
new default `0.BIN`. Cammy's entry (`1E:0F=0`) was 10 before this change.

## Evidence (`local/evidence/EXP-0045/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `static/selector.txt` | 2787 | `ef86c7ef80f209207618c10c01db71463c51c8ae2b9c96949b534d80bfc18f90` |
| `static/progression.txt` | 4849 | `e188e23469e4b3b1321fd13114c9d5e0a0b993f54c196ab58f3003079d627201` |
| `static/xref.txt` | 128 | `e856341b08bac5e7ce25e969d4a69052354689d97bf8d459700bdf5fd1369484` |
| `build-image.log` | 12621 | `ad64ce98d5cf3b9f5116880e0592747e697fbd50b35c2e086234a238cd046f02` |
| `build-release.log` | 12458 | `0a8e1eb412046c22c409babd3bb121698fc710674b70a179c541d9cbc101864c` |
| `build-prototype.log` | 11265 | `e58438c0fbeddeaa2e6e025785ad3de76d5a6d237695cefe07de6172944c7ac6` |
| `course-scan.txt` | 327 | `be62bf2b33f5a7cbe8984549e2e73ffb0b4f7cda577535fa51da49da0dc9686d` |

## Reproduction

```sh
d="python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py build/EXP-0041/files/0.BIN --base 0x06008000"
$d --start 0x060232C0 --end 0x06023368 > local/evidence/EXP-0045/static/selector.txt
$d --start 0x06023408 --end 0x06023538 > local/evidence/EXP-0045/static/progression.txt
python3 -I research/experiments/EXP-0044/xref.py build/EXP-0041/files/0.BIN 0604A3EF 0604B434 \
  > local/evidence/EXP-0045/static/xref.txt
# Task 3 (B as in release.sh build(), with $out = build/EXP-0045 and logs here)
B() { name=$1; shift; ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us build/EXP-0045/$name \
  local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin "$@" > local/evidence/EXP-0045/build-$name.log 2>&1; }
B image; B release --cammy-demo skip; B prototype --cammy-demo skip --layout prototype
./invenv.sh python -m tools.disc.iso9660 "build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract build/EXP-0045/image-files > build/EXP-0045/image-track1.json
```
