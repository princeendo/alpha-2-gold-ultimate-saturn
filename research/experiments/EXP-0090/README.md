# EXP-0090 — Can a third fighter be drawn at full speed?

Task: DRA-003 (stage 2 of the [EXP-0088 plan](../EXP-0088/README.md#plan))
Status: DONE
Confidence: CONFIRMED in Mednafen for the four fights below. Not run on a console.

**Corrected by [EXP-0092](../EXP-0092/README.md).** The addresses in `0x06059C00`–`0x0605DFFF` below
belong to the game's list of drawing commands and were free only by luck. The
code here now uses others. The numbers below come from the version in commit
`ea65c7f`. It also crashed on moves that hide the fighter.

## Question

[EXP-0089](../EXP-0089/README.md) ran a third fighter's code without drawing it.
Can the game also draw one, with sprite memory and colours of its own, without
missing frames or damaging the rest of the picture?

## Result

**Yes, stage 2 passes.** Three fighters showed in four fights for 300 frames
each, walking, crouching, jumping and attacking, with no missed frame. It needs
the third's artwork to be unpacked by the second CPU and shown one frame late.

Times are shares of a frame. Every case runs the third fighter's code.

| Fight (4 MiB, opponent by fighter ID) | Case | Loops in 300 frames | Drawing the third: median, highest | Spare time: median, lowest |
|---|---|---|---|---|
| Cammy, opponent 09 | not drawn | 300 | — | 51.7%, 15.2% |
| | `main` | **299** | 1.2%, 16.1% | 46.0%, 4.6% |
| | `second` | 300 | 1.2%, 13.0% | 49.5%, 2.5% |
| | `late` | 300 | 2.2%, 4.5% | 49.5%, 11.8% |
| Cammy, opponent 14 | not drawn | 300 | — | 52.5%, 26.1% |
| | `main` | 300 | 1.2%, 15.8% | 49.6%, 13.1% |
| | `second` | 300 | 1.2%, 14.0% | 49.5%, 13.5% |
| | `late` | 300 | 2.2%, 4.4% | 49.9%, 24.5% |
| Classic, opponent 0A | not drawn | 300 | — | 51.5%, 12.8% |
| | `main` | 300 | 1.2%, 15.8% | 47.4%, 2.6% |
| | `second` | 300 | 1.2%, 13.4% | 47.7%, 4.0% |
| | `late` | 300 | 2.2%, 4.4% | 48.5%, 11.2% |
| Classic, opponent 0E | not drawn | 300 | — | 50.9%, 15.9% |
| | `main` | 300 | 1.2%, 15.8% | 48.3%, 3.0% |
| | `second` | 300 | 1.2%, 12.9% | 48.3%, 10.9% |
| | `late` | 300 | 2.2%, 5.2% | 48.6%, 11.4% |

- `main`: the main CPU unpacks a new pose, as it does for the second fighter.
- `second`: the second CPU does it, and the main CPU uploads the result at the
  end of its loop. Only about 9% of a frame is left there, less than an unpack
  takes, so it often waits.
- `late`: the upload moves to the start of the next loop. The third is drawn as
  she was one frame ago, so her new pose is always ready.

## How it works

The game's drawing code is already general. `0x06011050` takes a slot, a tile
cache, a sprite memory address and a job list; it queues the drawing commands and
says whether the pose needs unpacking. `0x060134F4` uploads it. The probe calls
both for the third slot from one hook, the literal `0x060107AC`, after both
fighters. `late` also draws from a copy of the slot, and drops the commands of
the lookup that only prepares the next pose.

| Need | Found |
|---|---|
| Sprite memory | 64 KiB at VDP1 `0x25000`. No drawing command used it in 323 saved states of fights, endings, attract, select and menus. It holds loaded data whose owner is unknown. |
| Tile cache | 392 bytes in the form of `0x0605E2F4`, with 64 tiles where P1 and P2 have 80 |
| Unpack buffer | The stock ones: `0x06002000` (second CPU), `0x06005000` (main) |
| Colours | Bank `4F`, one of four that [EXP-0050](../EXP-0050/README.md) never saw on screen |

A fighter's sprites use bank `0x60` + the byte at slot `+0x0D` (`70` for P1, `6B`
for P2). Hit effects change that byte for a while, so the probe replaces only P1's
usual value. In all ten pictures of the fight against `14`, `late` differs from
the same run in shared colours only where the third stands.

**Corrected by [EXP-0091](../EXP-0091/README.md):** two of these choices were
wrong. VDP1 `0x25000` holds the graphics of effects such as dust, sparks and fire,
which then showed pieces of the third fighter. Bank `4F` belongs to the scenery on
at least one stage (a poster beside Rose's). The speed results do not depend on
either address.

## Rejected on the way

- **Upload hook at `0x06010660`:** the console reset within the run. That entry
  has other callers. The exact cause was not traced.
- **Upload right after the other objects:** full speed was not reached (299 of
  300), since nothing is left to do while the second CPU works.
- **Bank `75`:** it is the fire effect. The third showed in white and orange
  against `14`. Banks `75` to `79` and `7B` are used by effects.
- **Bank `68`:** P2's super meter turned pink. It is drawn by VDP2, so a survey
  of sprite commands cannot see it. Painting banks on four stages showed `67` and
  `68` are the super meters and `7D` and `7E` the life bars.

## Limits

- Mednafen only. Its cartridge and bus timing are a model.
- The third is a copy of P1, shares P1's artwork and gets P1's input. A different
  fighter needs its own artwork in memory; that was not tried.
- Her shadow and trails are not drawn. A classic third lacks the red beret's own
  colours. She cannot hit or be hit.
- One frame of delay applies to her picture only. Her moves are on time.
- Pictures were sampled ten times a run, not on every frame. Super combos,
  round ends and Versus were not covered.

## Reproduction

```sh
c=local/evidence/EXP-0087
r=research/experiments/EXP-0090/run.sh
bash $r cammy-vs09 $c/cammy-extram4/clear-vs09.mc0
bash $r cammy-vs14 $c/cammy-extram4/clear-vs14.mc0
bash $r classic-vs0a $c/classic-extram4/clear-vs0a.mc0
bash $r classic-vs0e $c/classic-extram4/clear-vs0e.mc0
```

[probe.py](probe.py) edits the save states and [measure.py](measure.py) plays and
times them. Evidence stays under `local/evidence/EXP-0090/`; the earlier variants
are in `first-main-left`, `first-second-reset`, `second-upload-*`,
`shared-colours`, `bank-75`, `bank-68` and `paint`.
