# EXP-0024 — Stock Arcade progression and post-clear dispatch

- Task `CAM-001`
- Status `DONE`
- Confidence `CONFIRMED` for Bison's progression and completion path,
  the score-entry unlock, and the static Cammy table mappings.

Trace stock Arcade selection through Bison's first opponent, rival, final
fight, and post-clear dispatch. Compare the runtime path with Cammy's
fighter ID `1E` in the same disc tables.

Use the pinned USA Saturn disc, Mednafen 1.32.1 agent, no cartridge, and
the same isolated profile and muted settings as [EXP-0023](../EXP-0023/README.md).
Select standard M. Bison through the stock Arcade menus. Watch the native
timer and hit points before expediting each round with a time-over victory.
The game computes the result and chooses the opponent, progression state,
and ending index.

## Arcade route

The call at `0x0602324A` prepares the first opponent. After a win,
`0x06020456` calls the progression handler at `0x06023408`, which uses the
same selector at `0x0602345E`. The selector at `0x060232C0` copies eight
opponent IDs into `0x0604F476`. In normal play it uses the player fighter ID at
offset `0xA2` of the player state and a course offset at `0x0604F3E5`.
The address of the eight-byte row is `0x0604A3EF + 0x80 * fighter_id +
course_offset`. The game can skip opponents based on its defeated-fighter
mask. The stage lookup at `0x0604B452` maps the next opponent. A final-match
branch at `0x06023528` uses the player's fighter ID with the stage table at
`0x0604B492`.

- Bison's observed course uses offset `0x10`, row `0x0604A8FF` with IDs
  `04 0C 11 08 05 10 09 00`, from Chun-Li through to Ryu. Gen changes from
  actor `11` to `13` between rounds on the same stage.
- Cammy's stock rows begin at `0x0604B2EF`. All 16 rows use the same first
  six positions as the corresponding Bison rows, then Charlie (`03`) and
  M. Bison (`0A`). For example, offset `0x10` gives
  `04 0C 11 08 05 10 03 0A`. The final-stage table has `0A` at
  `0x0604B4B0` for Cammy. These are verified disc bytes and SH-2 index
  calculations. Cammy's route playback belongs to CAM-002 and CAM-003.

## Post-clear dispatch

For a normal Arcade clear, the branch at `0x06020472` enters
`0x06020F04`, copies the winner's fighter ID to `0x0604F3F4`, and changes
the mode at `0x0604F366` to `0005`. The normal ending handler loads
`ENDING.Z` through `0x0602F950` and passes the stored fighter ID to
`0x0600E430`.

The normal ending resource path has 30 entries (`00..1D`) in the parallel
tables at `0x060461B4`, `0x06045CB0`, and `0x0604622C`. It scales the
fighter ID by four without a range check. With a Cammy ID of `1E`, the
first lookup at `0x0604622C` reads `0x06074D68` from the next table
where it expects a filename buffer. The second would read `0x0000C580`
as a transfer-list pointer. The callback dispatch at `0x0602F9B4` and
sound list at `0x0604EC6C` also end after 30 entries. Cammy needs an
explicit post-clear branch before these lookups. Which generic stock
completion sequence to reuse and where it rejoins credits or ranking
are CAM-003 checks.

The Bison replay reached Ryu at stage `00`, then followed the normal clear
branch. The handler at `0x06020F04` ran at frame 44,596. The game loaded
`ENDING.Z` at frame 44,686, called `0x0600E430` with `r4=0A` at frame
44,719, then passed the `ENDING0A.PAK` name at `0x06042410` and the
transfer list `0x06045B30` to the loader at `0x06016BF0`. The native
ending rendered, followed by the credits and first-place score entry.

On the first-place prompt, press Right twice to choose C, confirm C and A,
press Right twelve times to choose M, then confirm M and End. Stock
Mednafen replayed these inputs from the rank-entry checkpoint. At the
title after submission, a direct read showed the unlock flag change from
`00` to `FF`. The first ranking row at `0x06046314` contained `CAM` and
Bison's `0A` fighter ID. This verifies the stock initials gate after a
debugger-assisted clear in one session. Backup persistence remains open.

## Controlled route replay

At the first active Chun-Li round, a direct read located the timer byte at
`0x0604F3CD` by matching three consecutive displayed counts over 48-frame
steps. Setting only `0x0604FA78` to zero left the visible CPU life intact
and gave the wrong time-over result. In the successful replay, read the
actual and displayed CPU life words at `0x0604F9E0..0x0604F9E3` and the
timer in each active round. Write `00 01 00 01` and `01`, respectively.
The next timer tick resolves the round through the normal game logic.
The raw route log records the original timer and life values for the
automated rounds. The first confirmed time-over victory is in
`bison-native-win-round1.png`; the automated continuation starts from
round two.

For a fresh replay, load `bison-ready.mc0` in the isolated agent
profile. Pause when Bison and Chun-Li are both active and the timer is
running. Use logging breakpoints for the following sites and advance from
the paused round. The [driver](advance_route.py) polls for the same active
round state and stops upon the observed ending loader call. Keep a fresh
output directory. The tracked driver was replayed through the second
opponent, Dan. The complete route used the local prototype of this driver.

```sh
client="$PWD/../night_warriors_deluxe/tools/mednafen/agent.py"
./invenv.sh python -B "$client" --dir "$agent_dir" 'bpmode log' \
  'bp pc 060169FE-060169FE 06016BF0-06016BF0 0600E430-0600E430 0600E476-0600E476 06020F04-06020F04 060232F4-060232F4 060234A4-060234A4 0602F950-0602F950 0602F95A-0602F95A'
./invenv.sh python -B research/experiments/EXP-0024/advance_route.py \
  "$agent_dir" "$PWD/local/evidence/EXP-0024/replay"
```

To recreate `bison-ready.mc0`, start from the EXP-0001 stock title
checkpoint, choose Arcade Mode, move from Ryu with Right, Right, Down,
Down, Down, and confirm Bison, Manual, and the speed prompt. Make a fresh
checkpoint in the first active round. The saved course varies with
selection timing.

The rank-entry replay started from `initials-entry.mc0`, saved with the
stock first-place prompt at `A__`. Use the unmodified EXP-0008 runner
and the following host-time schedule. After the last F5 save, allow the
score submission to return to title and read `workramh CC3A 1` and
`workramh 46314 96` with the agent. Load the stock F5 checkpoint into
the agent to read the game state before and after submission.

```sh
e="$PWD/local/evidence/EXP-0024"
./invenv.sh python - <<'PY' > "$e/cam-initials.keys"
keys = [(1500, 64), (2300, 66), (2700, 7), (3020, 7), (3350, 66),
        (3650, 13), (3970, 13)]
keys += [(4290 + 260 * index, 7) for index in range(12)]
keys += [(7490, 66), (7850, 13), (8170, 13), (8800, 66), (9110, 62)]
for time, key in keys:
    print(time, key, 1)
    print(time + 95, key, 0)
PY
GOLD_CAPTURE_EVIDENCE="$e" bash research/experiments/EXP-0008/capture.sh \
  stock-cam-initials "$e/initials-entry.mc0" "$e/cam-initials.keys"
```

## Retained evidence

Raw evidence is under ignored `local/evidence/EXP-0024/`.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `bison-ready.mc0` | 2402424 | `0f370698869859421fe9b0301bea9bbb2d548343afa892d7d527c8c8db7fbefb` |
| `bison-native-win-round1.png` | 25291 | `40ad530ff4aea3cdfbb180d9d85eb265c9bc69b8bd953d05604a97ec98300639` |
| `arcade-route.log` | 5724 | `aacb754d4731a24345c4aac34eee9f0d754206a3a5e5ccb53dbc698cf9d85527` |
| `arcade-route-02-before.png` | 26868 | `10fd2d6c72a99eb961c3480df871ef1c64ac8b947fc46506ff48aa16e6468f9c` |
| `arcade-route-14-before.png` | 17564 | `094e006884822ef6ea01bf4b67e379c02a038a786a1d9cbbb620b11285de6f30` |
| `driver-smoke/round-03-before.png` | 26884 | `f1505f45fb5035455ad5883bc2e418cbf53272a97d50b0c3779a08c0b53eeb7f` |
| `bison-ending.png` | 11946 | `c72b8843ba19b97c5fa0174c46af1960819d29733828ec23d4d8009e08a221ed` |
| `after-ending-check.png` | 14224 | `7b7a3396134b6e1e7719c4cadbc3ac7c5efd28510edd481ae7f3e3db1ba01a02` |
| `initials-entry.mc0` | 2263897 | `23ef870e694216e0b6dae0459dec0f660d76ae7605701f93b3b1b27c448b9263` |
| `stock-cam-initials.ymwfFX` snapshot 0002 | 4368 | `089141a881201c63e878c0b6cb97b8a5d0ccbed95b88232a0eb6bd620304ae7c` |
| `earned-cam-flag-late.bin` | 1 | `a8100ae6aa1940d0b663bb31cd466142ebbdbd5187131b92d93818987832eb89` |
| `score-table-late.bin` | 96 | `5fe615a32570906ab2772947bf85c56b54e5786c6888f6ab7d0b3895cbc832cc` |
| `sh2-events.log` | 332512 | `1dce5d9293faf07bfb8cf8ba594a83db26abd9d85707a06635eca325b79eb758` |
