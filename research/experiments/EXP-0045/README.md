# EXP-0045 — Keep Dhalsim off Cammy's course rows

Task: CAM-013
Status: DONE
Confidence: SUPPORTED (static read; Mednafen, P1, no cart and 4 MiB, unpoked counter; emulator only)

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

After the final review (2026-12-08), `course_patch` also refuses unless the
Dhalsim bytes are exactly the ten stock sites, now pinned as
`constants.COURSE_SITES`. Before this, an extra or missing `0F` would have
been patched silently, because the old byte is read from the buffer itself.
The EXP-0042 synthetic `patch_program` test (`test_exp0042_hooks.py`) now
places `0F` at the ten sites and expects `09`. Before, it filled them with
`A5`, so it still passed with the course loop deleted. It was checked to
fail with the loop removed. `test_patch_needs_stock_bytes` now covers each
course site. `test_cam013_course.py` has 8 tests, including a moved and a
missing `0F`. Suite: 390 passed, 1 skipped. A rebuild of the default image
after the fix gave the same Track 1 hash.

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

## Task 4: emulator gate (Mednafen 1.32.1 agent build, P1, muted)

Every run uses the EXP-0045 default image through EXP-0025 `launch.sh`
(`-sound.volume 0`). Each `mednafen.log` names the cartridge (`Cart: None`
or `Cart: 4MiB Extended RAM`). The tools are unchanged EXP-0044
`e4_trace.py`, EXP-0041 `demo_trace.py`, EXP-0025 `arcade_run.py` and
EXP-0029 `select_gate.sh`/`select_gate.py`. Three scripts are new here:

- `select_route.sh`, EXP-0044's selection loop with the new image and the
  new route test;
- `midboss.sh`, EXP-0043's driver with the new image;
- `gate_run.sh`, cases A and B.

No counter or rival field is poked in A–C. The `timeover` finish pokes
only the CPU life words and the round timer (as in EXP-0044).

**Routes.** `select_route.sh` cold-booted until the course was row `00` or
`38`. With no cart, attempt 6 gave course `00`, route
`01 09 08 0e 04 0b 03 0a`. With 4 MiB, attempt 8 gave course `38`, route
`0b 09 05 0c 11 10 03 0a`. These are the patched rows as read from RAM.
The other attempts' routes also show `09` where stock has `0F` (rows `20`, `28`
and `40`), and `0F` in none. The two carts use different routes: both
qualify, and the course is random per boot.

**Reaching five counted rounds** (`e4_trace.py super-run … super through
saveat 5 pre-rival nopc 06028C50`; 4 MiB adds `cpulife 14 refill`, as in
EXP-0044). With no cart, `+0xE4` reached 5 at the KO of fight 4 (`0E`)
round 2. Two rounds were not counted, as in EXP-0044. With 4 MiB it
reached 5 at the KO of fight 3 (`05`) round 2. In both runs Rose (`09`) was
fought 2–0 as the second course match. No rival was chosen before the
counter reached 5.

| Case | Cart (route) | Observed | Result |
| --- | --- | --- | --- |
| A. Natural insertion | None (row `00`) | `rival-check` (`PR 0601EA14`) with `E4=05 D3=00 G+1C=00` → `G+84=01 G+8B=1D G+A9=01`, `BDMUS1E.PAK`. The five scene draws equal EXP-0044 `cammy-none/rival.log` under `x()`. Live `(1E,0F)` rounds `00` and `01` (`fight-live-1E0F-r00/r01.png`), won 2–0 on time, Dhalsim's bit set (`G+50` `00004302` → `0000C302`). Then `04`, `0B`, `03` and the final `0A`: the course entry that was next before the scene (`04`) and the rest of the row, with no `0F`. `G+8B=08` before the final; 10 rounds, no exception. | **PASS** |
| A. Natural insertion | 4 MiB (row `38`) | The same check and `G+8B=1D`, `BDMUS1E.PAK`. The five draws equal EXP-0044 `cammy-4m-c/rival.log`. Live `(1E,0F)` won 2–0, `G+50` `00000A20` → `00008A20`. Then `0C`, `11`, `10`, `03`, `0A`, with no `0F`; 12 rounds, no exception. | **PASS** |
| B. Control short of five | None (row `00`) | Every round on time from fight 1. `+0xE4` stays `00`. Seven rival checks; none chooses a rival (`G+8B=00`, then `08` before the final). The full row `01 09 08 0E 04 0B 03 0A` in order; ids `(1E,0F)` never appear; 16 rounds. | **PASS** |
| B. Control short of five | 4 MiB (row `38`) | The same: `0B 09 05 0C 11 10 03 0A` in order, no rival, no `(1E,0F)`, `G+8B=08` before the final. | **PASS** |
| C. Loss and continue on the inserted fight | None (from A's `vs0f.mc0`) | `midboss.sh cont … cammy none 20000`: lost (`CDMLUS0F.PAK`), continued, reselected `1E`. At the retry `G+1C=01`, `D3=01`. The rival check runs and chooses nothing (`G+8B` `1D` → `00`). Next opponent `04` (`STAGE04.PAK`), the displaced entry, then `0B`, `03`, and the final `0A` with `BDMUS1E.PAK`; no `0F` pack or ids. | **PASS** |
| C. Loss and continue on the inserted fight | 4 MiB (from A's `vs0f.mc0`) | The same: `CDMLUS0F.PAK`, reselected `1E`, `G+1C=01 D3=01`, no rival; then `0C`, `11`, `10`, `03`, `0A` (`BDMUS1E.PAK`), with no `0F`. | **PASS** |
| D. Selection regression | None, 4 MiB | `select_gate.sh … default --expect cammy`: `all checks passed`, on each cart. | **PASS** |
| D. Stock rival regression | None (stock Bison, new image) | `cammy_checks.sh … none bison` cleared. `midboss.sh rival` from `clear-vs09` (the EXP-0043 method, `poke 4F668 05`): `rival-check` → `G+8B=1F`, live `(0A,03)` (Charlie). The four draws equal EXP-0041 `bison-shin/rival.log`. From `after-vs03` (`e4_trace.py … timeover through rounds 3 liveshot`): Charlie won 2–0, his bit set (`G+50` `0001C2A2` → `0001C2AA`), then Shin Akuma (`14`) live, as in EXP-0043 D.1. | **PASS** |

The `fight.log` watch hits are the known match-end long stores
(`0602121A`…`0602129C`) and the `+0xE6` writer (`0607B818`/`0607B81C`).
There is no `+0xE4` store, because every round was won on time. No log has
an SH-2 exception-vector hit.

Gen's fight (`11`, 4 MiB route) shows ids `(1E,13)` from its second round.
Gen has two styles, and `13` is presumably his other form (as `18` is
Bison's). This is unrelated to this change and not investigated.

Not covered: physical Saturn; P2; the other eight changed rows. They differ
only in where Rose replaces Dhalsim, and the selector and progression read
them the same way (Task 1).

## Conclusion and uncertainty

The default image (`--cammy-demo final`) now gives Cammy the stock course
rule: her rival is in none of her 16 course rows. Ten `0.BIN` bytes change,
from `0F` to `09`, and nothing else in the image changes. The release image
(`--cammy-demo skip`) is unchanged at `7671b4fd…c8136`. The rival fight is
inserted and consumes no course slot. The next opponent is always the first
unbeaten entry of the row (`0x06023408`). So after the Dhalsim fight, won or
lost and continued, the course resumes at the entry that was next. Without
five counted super finishes she never meets Dhalsim. In Mednafen with no
cart and 4 MiB, P1, the scene, the fight, the time-over control, the loss
and continue, the selection gate and the stock Bison rival all behaved as
predicted.

Failure cases: `--layout prototype` still exits 1 with the INT-001
conflict and writes nothing (Task 3). The control short of five (B) chose
no rival and never showed `(1E,0F)`.

Uncertainty: emulator only. P2 and other cartridges were not run. Two of
the ten changed rows ran in the emulator; the other eight rely on the same
selector path. Rose, Cammy's stock rival, now appears on 10 of her rows as
an ordinary course opponent. In stock `0.BIN`, `09` is in 5 to 16 of
the 16 rows of every fighter `00`–`11` except `09` itself and `07` (whose rival
is `09`): `0A` 16, `0B` 10, the rest 5–8. Physical Saturn sign-off is Colin's.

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
| `build-image-recheck.log` | 12629 | `4deb80d2b0ba29f63fc74895eb85523c95a55cf20d58bd0656813fb250a2dfa0` |
| `sel-none.log` | 989 | `7000eae302f7c200571b041ac941aca45d596ed88217cc411c6ba34cbda1cd52` |
| `sel-4m.log` | 1279 | `e35db80c3903e42254f8b239253034d54a2f651fb86107742a4c0449af6b9e74` |
| `sel-none-6/select.log` | 146 | `f18b65d9083f87cf93518f970b55976a15453162e847fb0b1cc94ef458451e88` |
| `sel-none-6/fight1-active.mc0` | 2315044 | `8430b6b489f97963bc3f9720942137cd39aaf63ac73b17646dd1da2c80441106` |
| `sel-4m-8/select.log` | 147 | `620eede946c21c345e5f4e6da850fb86708eba8252ebf39d7f152ce27813ef1d` |
| `sel-4m-8/fight1-active.mc0` | 2244562 | `43d54b13d0509b5a85e605c0f3f00dcb352e255937aab953a04c2e5b1f0e1307` |
| `a-none/super-run.log` | 30572 | `0b7da9d0d874215f8c060938611af8afeddcc05e675fa15132cc17f3b58ceb31` |
| `a-none/pre-rival.mc0` | 2502790 | `3c97f50d04e50cccb5cc811edd30dd3742303d8502c511b9050f7a1b0b825296` |
| `a-none/rival.log` | 3961 | `e99e09a682a811aa7c40259b15cf01e15280f77e760331f1b9e2cde5c0512679` |
| `a-none/fight.log` | 36804 | `6b4bbcb3d46d42fa2f904650655fd324883bf9104a4b9f8a3e5f190878daf661` |
| `a-none/vs0f.mc0` | 2397556 | `dcc27524dc49322b86bece58bb9805f5dbc210765a872f2830bfbe6487dd303c` |
| `a-none/fight-live-1E0F-r00.png` | 25686 | `46ebbf4706566ba4f780e156b275b8e1f291e02a13121d4fb81dcb0feeb27920` |
| `a-none/fight-live-1E0F-r01.png` | 27435 | `b5fcebdd2aeb228e0a93727a8a52aee6dd563c9a11571ddc983fbfc21b0ce9fc` |
| `a-4m/super-run.log` | 20656 | `1454bcd2390760526be148140b626279da9da4fa3e7387b30467394cdb17d2b9` |
| `a-4m/pre-rival.mc0` | 2533131 | `0639332b15d8527d46e35a672cf434ba2660066d67bc57140624c80f240900b6` |
| `a-4m/rival.log` | 4166 | `fcccb4b12c51e3510e15ba0e158c555b2f58811c5e4aef92d9d5e6bf54a72f7d` |
| `a-4m/fight.log` | 44168 | `3169e7a6667e7d398edfbcb5229da7d675c004b5b0aa34138dc4d30a30f972bc` |
| `a-4m/vs0f.mc0` | 2394997 | `a739b5df6db9c007dcc97aa00ba803c9bfa1a614d0c63c6d3e7b2cb9f1a8983b` |
| `a-4m/fight-live-1E0F-r00.png` | 27536 | `69c65685d3c3150d5644e2b9163cfd3954a36333253ca79947e8deed1f4571dd` |
| `a-4m/fight-live-1E0F-r01.png` | 27866 | `a76044f953613d441666b50d23c445dfece59a11c9422884b219a0184076a39d` |
| `b-none/control.log` | 51895 | `d8a402d6cdbcb8320d1568239e062b6ff483c0aa51fc3de51013a83e649f32a8` |
| `b-4m/control.log` | 52264 | `cdbd583312390b6993c633183d775a57f1d993c35c2300600088afb368c1409d` |
| `c-none/cont.log` | 2945 | `245d6a41922779fc880c674e461be3d05000ccb9666e0bb445fa03be64175b7b` |
| `c-none/reselect.log` | 276 | `8f7a14403213076e59f048fccb45533f0ebd963bfb37cb77ff79386cfd42d99e` |
| `c-none/retry.log` | 5221 | `cafa4e52dd899992b6d45e98999b69d3df32910e0fc407ce8f09bf776470f66b` |
| `c-4m/cont.log` | 2850 | `0cf881d9a20a6741ccff491fc6830b7745057015dc1deacaa6b339b5632e72fe` |
| `c-4m/reselect.log` | 279 | `3557f333ba07af9762c491674c2b326d2737f538c3f6b5e6efe5158a8a9e74e3` |
| `c-4m/retry.log` | 5953 | `7cc7efc024e3e62adde2210b7a7f62a7a004163bc4969d83ecadc9234c34b6fb` |
| `select-gate-none.log` | 3116 | `850f8db9829fad63db38f9354aaf57aab79109d154e74f3155eafc0650f71102` |
| `select-gate-extram4.log` | 3129 | `77e17529bf3d9db5c5b57ff427fe684674a5edb525e77efd049a56f63fd63e85` |
| `bison-none-clear/checks.log` | 28532 | `12e36cc329961b624e1f959fdf66da9ab2375bbeac83c47586ec2abca225c934` |
| `bison-none-clear/clear-vs09.mc0` | 2402995 | `f85fced6dbd2cb265318907e8fb1448ecefafb74d07e71dbfa79d64b3182ae46` |
| `bison-rival/rival.log` | 3264 | `d112e2c9bbdd423d47819c4eac97f271fc60ffb8c4163a6aedb04ff2b4112398` |
| `bison-rival/after.log` | 375 | `48328eba65bf8b69634d83a31df5387f6ae73ebd14740db973ce77f22c6aeb30` |
| `bison-rival/after-vs03.mc0` | 2329970 | `7168b098d839e5a96c058fdb5641abc0a05b79396d6d66a2449583f5d0cfaa0b` |
| `bison-resume/resume.log` | 7836 | `ef159863b8789dbb2216b112d6793e9589442bc7dcddf4b00ce811d70684d0ca` |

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
# Task 4 (bash; each e4_trace/demo_trace run needs its emulator launched in RUN)
exp=research/experiments/EXP-0045; ev=$PWD/local/evidence/EXP-0045
cue="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
t="./invenv.sh python -B research/experiments/EXP-0044/e4_trace.py"
bash $exp/select_route.sh $ev/sel-none none 40 > $ev/sel-none.log
bash $exp/select_route.sh $ev/sel-4m extram4 40 > $ev/sel-4m.log
mkdir -p $ev/a-none $ev/a-4m $ev/b-none $ev/b-4m
cp $ev/sel-none-6/fight1-active.mc0 $ev/a-none/; cp $ev/sel-none-6/fight1-active.mc0 $ev/b-none/
cp $ev/sel-4m-8/fight1-active.mc0 $ev/a-4m/; cp $ev/sel-4m-8/fight1-active.mc0 $ev/b-4m/
bash research/experiments/EXP-0025/launch.sh $ev/a-none "$cue"
GOLD_CART=extram4 bash research/experiments/EXP-0025/launch.sh $ev/a-4m "$cue"
$t $ev/a-none super-run fight1-active 40000 super through saveat 5 pre-rival nopc 06028C50 > $ev/a-none/super-run.log
$t $ev/a-4m super-run fight1-active 40000 super through saveat 5 pre-rival nopc 06028C50 cpulife 14 refill \
  > $ev/a-4m/super-run.log
bash $exp/gate_run.sh A $ev/a-none none 10 > $ev/a-none/gate.log      # rival.log, fight.log, vs0f.mc0
bash $exp/gate_run.sh A $ev/a-4m extram4 12 > $ev/a-4m/gate.log
bash $exp/gate_run.sh B $ev/b-none none 16 > $ev/b-none/gate.log      # control.log
bash $exp/gate_run.sh B $ev/b-4m extram4 16 > $ev/b-4m/gate.log
bash $exp/midboss.sh cont $ev/a-none $ev/c-none vs0f cammy none 20000
bash $exp/midboss.sh cont $ev/a-4m $ev/c-4m vs0f cammy extram4 20000
for c in none extram4; do bash research/experiments/EXP-0029/select_gate.sh "$cue" $ev $c default --expect cammy \
  > $ev/select-gate-$c.log 2>&1; done
mkdir -p $ev/bison-none-clear
bash research/experiments/EXP-0027/cammy_checks.sh "$cue" $ev none bison > $ev/bison-none-clear/checks.log 2>&1
bash $exp/midboss.sh rival $ev/bison-none-clear $ev/bison-rival clear-vs09
mkdir -p $ev/bison-resume; cp $ev/bison-rival/after-vs03.mc0 $ev/bison-resume/
bash research/experiments/EXP-0025/launch.sh $ev/bison-resume "$cue"
$t $ev/bison-resume resume after-vs03 30000 timeover through rounds 3 liveshot > $ev/bison-resume/resume.log
kill "$(cat $ev/<run>/mednafen.pid)" "$(cat $ev/<run>/fifo-holder.pid)"   # each launched run
# Checks
x() { grep -v '^data' "$1" | grep ' draw ' | sed -E 's/.*draw //; s/ PR [0-9A-F]+//; s/^R4 [0-9A-F]+ R5 [0-9A-F]+ //'; }
diff <(x local/evidence/EXP-0044/cammy-none/rival.log) <(x $ev/a-none/rival.log)
diff <(x local/evidence/EXP-0044/cammy-4m-c/rival.log) <(x $ev/a-4m/rival.log)
diff <(x local/evidence/EXP-0041/bison-shin/rival.log) <(x $ev/bison-rival/rival.log)
```
