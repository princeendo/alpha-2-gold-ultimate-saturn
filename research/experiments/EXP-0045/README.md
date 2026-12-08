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

## Evidence (`local/evidence/EXP-0045/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `static/selector.txt` | 2787 | `ef86c7ef80f209207618c10c01db71463c51c8ae2b9c96949b534d80bfc18f90` |
| `static/progression.txt` | 4849 | `e188e23469e4b3b1321fd13114c9d5e0a0b993f54c196ab58f3003079d627201` |
| `static/xref.txt` | 128 | `e856341b08bac5e7ce25e969d4a69052354689d97bf8d459700bdf5fd1369484` |

## Reproduction

```sh
d="python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py build/EXP-0041/files/0.BIN --base 0x06008000"
$d --start 0x060232C0 --end 0x06023368 > local/evidence/EXP-0045/static/selector.txt
$d --start 0x06023408 --end 0x06023538 > local/evidence/EXP-0045/static/progression.txt
python3 -I research/experiments/EXP-0044/xref.py build/EXP-0041/files/0.BIN 0604A3EF 0604B434 \
  > local/evidence/EXP-0045/static/xref.txt
```
