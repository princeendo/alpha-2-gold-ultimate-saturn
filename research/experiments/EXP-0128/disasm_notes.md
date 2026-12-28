# Chun-Li's fighter file, `PL040.Z`

Loaded at `0x060A2C00` (P1). `PL041.Z` is the same file at `0x060BFC00`: 1,129 aligned longs are
`0x1D000` higher and every other byte is equal. "slot" is the fighter's object. Addresses are P1's.
Read from the code; what was not run is marked *read*.

## Function table (`0x060ABB14`, copied to `0x0600C000` / `0x0600C100`)

| Offset | Address | What it is | Called or read from |
|---|---|---|---|
| `+00` | `060A2C00` | Set-up: copies this table, sets `shots[4]` and `shots[21]`, makes two objects | `0601699C` |
| `+04` | `060A2E42` | Ground normals: by strength (`+0x120`), P or K (`+0x121`), stand or crouch; `+0x120` = 4 goes to `060A3292` | `0607807C` |
| `+08` | `060A3120` | Starts a ground throw or its attempt: sets `+7` = 3, `+0x120` = 4, `+0x151` = 1, asks `0607F320` for the reach | `0607BB40` |
| `+0C` | `060A2D7A` | Jumps by slot`+6` through `060ABBB8` | `0607A724` |
| `+10` to `+1C` | tables | Animations: basic, attacks, hurt, hurt again (D-158) | several |
| `+24` | `060A7618` | Places of who is held, 6 bytes a pose for each opponent (D-146) | `0607A710` |
| `+28` | `060A2D58` | End of a pose: if the animation's end bit is set, back to neutral (`0607C14C`), else go on (`0607C2F8`) | `0607AA98` |
| `+2C`, `+30`, `+34` | `060A77C0`, `060A7698`, `060A76D0` | Data, not routines: signed pairs of words (x, y) | `06032278`, `060875F4`, `0603226C` |
| `+38` | `060AFB68` | 16-byte records, body and hit boxes by number | `06080998` |
| `+3C`, `+94` | `060A5096` | Air normals; `+0x120` = 4 apart, then by `+7` through `060ABE5C` and `060ABE68` | `0607A4F0`, `0607A4F4` |
| `+40` | `060A3424` | **Command recogniser**, below | `0607BD74` |
| `+44`, `+48` | `060A3CBC` | Runs the chosen special: jumps by slot`+0x152` through `060ABC38` | `0607867C`, `0607A830` |
| `+84` | `060A3C2C` | May this special be cancelled into: by `+0x152` through `060ABBEC` | `060840E4` |
| `+88` | `060A5470` | Ground normals chosen by the CPU, as `+04` | `06078078` |
| `+8C` | `060A583C` | Throw chosen by the CPU, as `+08` | `0607BB44` |
| `+90` | `060A3CA8` | Runs the chosen special of a CPU fighter, through `060ABC0C` (same 11 routines) | `06078680` |
| `+98`, `+9C` | `060A3A1C`, `060A3AC8` | Starts specials 8 and 9 (Alpha Counters) | `0607BB58`, `0607BC74` |
| `+A4`, `+A8`, `+AC` | `060A5E60`, `060A5F7C`, `060AB894` | Written by the set-up over the table's own values; objects of hers | `0602B110`, `0602B02C`, `060833C0` |

`+20`, `+50` and `+68` point at one empty place; the other offsets are data named in the roadmap.

`+44` and `+90` are not input parsers, as the roadmap first said. The input is read by `+40`.

## Command recogniser (`+40`)

A chain of `matcher(object, history slot, motion row)`; on a hit it calls a starter, which asks
whether the move is allowed now and then writes slot`+4..7`, `+0xB`, `+0x151` = 1 and the number
of the special at `+0x152`. The first starter that says yes ends the chain. `[0604630E]` = 0 is
one mode, other values the other (*read*).

| Order | Matcher | History slot | Row | Starter | `+0x152` | Mode |
|---|---|---:|---:|---|---|---|
| 1 | `0607D420` | – | – | `060A399A` | 7 | |
| 2 | `0607D3F8` | – | – | `060A3B28` | 10 | |
| 3 | `0607D158` | 0 | 24 | `060A393C` | 6 | 0 |
| 4 | `0607D27E` | 1 | 6 | `060A38BC` | 5 | 0 |
| 5 | `0607D242` | 2 | 5 | `060A37F8` | 4 | 0 |
| 6 | `0607D120` | 3 | 37 | `060A362C` | 2, or 6 | |
| 7 | `0607D242` | 2 | 3 | `060A37F8` | 4 | not 0 |
| 8 | `0607D242` | 4 | 1 | `060A371A` | 3, or 5 | |
| 9 | `0607D120` | 5 | 19 | `060A35DC` | 1 | |
| 10 | `0607D326` | 6 | 1 | `060A3590` | 0 | |
| 11 | `0607D120` | 7 | 13 | `060A39F8` | 8 | |
| 12 | `0607D120` | 8 | 14 | `060A3AA4` | 9 | |

Every matcher takes the same three arguments and the same 28-byte rows (D-156), and keeps 8 bytes
a history slot at object`+0x300`:

| Matcher | States | Kind |
|---|---|---|
| `0607DCA8` (`0607D120` jumps to it) | `06097B68` | Motion then button: quarter circles, dragon punch, doubles |
| `0607E374` (`0607D242`) | `06097B84` | Charge |
| `0607E8C2` (`0607D326`) | `06097BA4` | Repeated button |
| `0607D45E`, `0607D67E`, `0607DF66`, `0607E1BC`, `0607E736` | `06097B48`, `B54`, `B74`, `B7C`, `B98` | Used by others (*read*) |

`0607D158` and `0607D27E` first ask `0607D338` or `0607D35E` whether three buttons are held in a
way that forbids it, and clear the history slot if so.

Ryu's recogniser (`060A3218` in `PL000.Z`) uses `0607DCA8` with row 0 for the fireball, 4 for the
dragon punch and 3 for the hurricane kick, and `0607D158` with row 24 for the punch super. So the
inputs planned for Linn need no new parser. They are these rows with this matcher:

| Input | Row | | Input | Row |
|---|---:|---|---|---:|
| QCF+P | 0 | | QCB+K | 3 |
| QCF+K | 1 | | DP+P | 4 |
| QCB+P | 2 | | QCF, QCF+P | 24 |
| QCB, QCB+P | 25 | | QCF, QCF+K | none: row 21 is QCF, down-forward+K |

## Projectiles

`shots[4]` (`060A5AE8`) is the Kikouken and `shots[21]` (`060A5C5C`) the Kikoushou. The constants
are in the roadmap's table (`Z+0xE82C` to `0xE854`).
