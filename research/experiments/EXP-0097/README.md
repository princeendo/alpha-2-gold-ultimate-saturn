# EXP-0097 — Player 2's map beret, and 0.4.0 rebuilt

Tasks: CAM-038, REL-005
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1 for the checks below. Not run on a console.

## Question

[EXP-0096](../EXP-0096/README.md) found Classic Cammy's beret green on the map when P2 is
the human. Can the map tell the sides apart, and does 0.4.0 pass its checks with the fix?

## The fix

The map draws either side's figure from sprite base `0x8800`, and the overlay dispatcher
at `0x060498DC` took that as P1. On saved maps the dispatcher is entered with r9 inside
the frame record of the figure's own fighter file: `0x060B3CB0` for P1 and `0x060D0CB0`
for P2. Bit 18 of r9 is 0 in all of P1's file (`0x060A2C00` up) and 1 in P2's
(`0x060BFC00` up) past its first `0x400` bytes, so four instructions give the side.
Only base `0x8800` uses them; fights still go by their own bases.

| `0.BIN` | Original (EXP-0095) | New |
|---|---|---|
| `0x060498DC`, 64 bytes | `901638028b1250f440194009882c89038822890188368b09c910610340094018d204002c88018b01a3400009000b0009172100090604f6a30000000000000000` | `901a38028b1650f440194009882c89078836890588228b0d60934029c9044008c910610340094018d204002c88018b01a33c0009000b0009172100090604f6a3` |

Nothing else on the disc differs, apart from that sector's error codes. The code is
`dispatcher(map_side=True)` in [fight_colours.py](../EXP-0086/fight_colours.py). The
builder's `--map-side off` keeps the old bytes and still gives 0.3.0's Track 1,
`2fdc8f13…bf8c7`, and EXP-0095's, `b6cd54c6…feb57`.

Proof on saved Classic maps, writing the new 64 bytes to RAM:

| Marks (P1, P2) | P1's map, changed pixels | P2's map, changed pixels |
|---|---|---|
| Own side only | 0, red as before | 38, the beret turns red |
| Other side only | 38, green | 0, green |
| Both | 0, red | 38, red |

A unit test runs the routine for each base, side and pair of marks.

## Package

[release.sh](../EXP-0036/release.sh) with `RELEASE=0.4.0` passed all its stages.
This replaces EXP-0095's 0.4.0, which was never published.

| Output | Bytes | SHA-256 |
|---|---:|---|
| Track 1 | 482,811,504 | `d1b778ab7b093dcd99ee566be905e88523f9db1c5cd7c4c897759f2b3b915078` |
| `alpha_2_gold_ultimate.Track1.xdelta` | 9,237,313 | `24db5823766335fa0d0f46f049068089bac380672dae4fc885c1ab80b4fc8ca8` |
| `alpha_2_gold_ultimate_0.4.0_xdelta.zip` | 8,866,544 | `a538523f6274be5c422a93f16c216ef99f1234677ef3637a0272c38332e4032a` |

EXP-0095's [comparison with 0.3.0](../EXP-0095/README.md#what-changed-since-030) still
holds, so EXP-0035's jab pose counts and Rose timing carry over.

## Release checks

All runs used this Track 1, Mednafen 1.32.1 and `-sound.volume 0`. "Assisted"
means the debugger lowered the opponent's life.

| Check | No cart | 1 MiB | 4 MiB |
|---|---|---|---|
| Classic as P2, cold boot, rival counter poked to 5: assisted clear past Dhalsim, Shin Akuma and Bison to title | pass | not run | pass |
| Alpha as P2: the same | pass | not run | pass |
| Dramatic Battle from a cold boot, both rounds won (assisted), back to the title: Ryu; Classic Cammy | not offered | not offered | pass |
| Its row is dimmed and the cursor passes over it | pass | pass | not applicable |
| Classic as P1, cold boot, assisted Arcade clear to title, then 6,000 attract frames | pass | not run | pass |
| Alpha as P1: the same | pass | not run | pass |
| Stock Bison control: the same | pass | not run | not run |
| Classic: lose to Bison, continue, choose Classic again, assisted clear to title | pass | not run | pass |
| Alpha: the same | not run | not run | pass |
| Rival as P1: counter poked to 5, assisted clear met Dhalsim, Shin Akuma and Bison | pass | not run | pass |
| Cammy selection in every mode, cold boot | pass | pass | pass |
| Cammy as P2 in Versus, then a mirror, to Quit | pass | not run | pass |
| Classic mirror: both marks `01` in rounds one and two, Quit | pass | not run | pass |
| Gen Music, Zangief, Rose and Ryu routes against EXP-0095's logs | pass, identical but for frame numbers and life | not run | pass, the same |
| Training with chosen colours: Alpha pink against dark green; Classic silver against Alpha purple | pass | not run | not run |

- **The map beret:** Classic's beret is red on all 32 map pictures of each P1 and P2 run,
  34 red pixels each time (765 on one map, where Russia's red land lies behind it). In
  EXP-0096 the P2 count was 0.
- Every Cammy clear, continue and rival run matched all four approved ending pictures.
- No run logged an SH-2 exception.
- In Training, each side's choice byte and colours 8 to D equal EXP-0087's.

## Not covered

A physical Saturn, Training with a cartridge, chosen colours with 1 MiB or as P2 in
Arcade, a P2 continue, and a second player joining mid-run (the both-marks case was
tested only by writing the marks).

## Reproduction

```sh
RELEASE=0.4.0 GOLD_SOURCE_ZIP=/path/to/original.zip \
  bash research/experiments/EXP-0036/release.sh
```

Then the commands of [EXP-0095](../EXP-0095/README.md#reproduction) with
`QA=EXP-0097`, adding `p2-{cammy,classic}-{none,extram4}` to the first `qa.sh` list, and
a Dramatic Battle run with `"pick classic"`. [evidence.tsv](evidence.tsv) lists the logs
and main screenshots. They stay local.
