# EXP-0010 — Low sound-RAM access during mixed Versus

- Task `AUD-002`
- Status `DONE`
- Confidence `CONFIRMED` for observed accesses during the recorded routes.

## Hypothesis and controls

[EXP-0009](../EXP-0009/README.md) counted a 5,207-byte shortfall for a
packed fighter-bank layout. Test whether two zero areas below the common
bank remain untouched from Versus fighter selection through load, combat,
and Quit. Use the stock USA disc, shared EXP-0003 roster checkpoint,
North American BIOS, no cart, and muted dummy video. Run both player
orders with Rose firing light Soul Spark while Zangief performs Double
Lariat. Use the game pause menu to Quit to the title.

## Instrumentation

The [trace patch](scsp-access.patch) adds a bitmap to Mednafen 1.32.1
outside emulated memory. It arms on the roster state load and records
distinct bytes touched within `0x00000..0x0B000`. Bit 0 is a CPU read,
bit 1 a CPU write, bits 2 and 3 SCSP DMA read and write, bits 4 and 5
DSP read and write, and bit 6 a PCM fetch. This covers both CPU bus paths
into SCSP RAM, SCSP DMA, and direct DSP and sample accesses in that range.
The experiment runs no emulator reset or further state load after arming.
The bytes are cumulative per process and written on exit.

Start with stock Mednafen and the same input schedule. Validate the
instrumented binary with the EXP-0008 stock action and control WAVs.
The additional EXP-0008 key-on patch still identifies both mixed samples
at the stock pitch and pan. The verified disc samples match the two stock
calls at 0.9980 and 0.9998, and effects at 0.9874 and 0.9933, on P1.

## Results

The muted stock and trace replays reach the intended Versus pairings.
The screenshots show light Soul Spark travelling while Zangief is in
Lariat. An early Quit replay stopped at the loading screen. Extending
the schedule confirmed both traces reached the Gold title.

Across the two fight-only and two complete replays, the trace recorded
8,581 distinct bytes read and 14,882 distinct bytes written by CPU
paths in the low region. The DMA, DSP, and PCM paths made no accesses
there during these replays. Two larger zero ranges survived the union
of all four maps:

| Range, end exclusive | Untouched zero bytes | Candidate Zangief PCM length |
| --- | ---: | ---: |
| `0x067F0..0x07000` | 2,064 | 2,038 |
| `0x0A131..0x0B000` | 3,791 | 3,303 |

Exit replays touch the start of the larger zero area. The fight-only
range spans `0x0A100..0x0B000`, so a placement beginning at `0x0A100`
can be overwritten on exit. The narrower candidate leaves room for a
3,303-byte stock Zangief sample. Moving it and the 2,038-byte sample out
of the fighter-bank arena reclaims 5,341 bytes before alignment. A
runtime placement trial must verify the 68000 driver's addressing and
both banks. The ranges are candidates for the tested route. Their use
in other modes, opponents, and physical hardware remains open.

## Reproduction

Build Mednafen as in [EXP-0008](../EXP-0008/README.md#reproduction),
applying `scsp-access.patch` to the original 1.32.1 sources before
`scsp-keyon.patch`. Apple clang 21.0.0 and SDL 2.32.74 were used.
The local access trace binary has SHA-256
`d51dd04ff8ea40a5fafd67cf7de5e8e7e52b104981da451d3b7458cbfaf08c4f`.

```sh
source_exp=research/experiments/EXP-0008
exp=research/experiments/EXP-0010
evidence="$PWD/local/evidence/EXP-0010"
trace="$evidence/mednafen-trace"
slot='Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8.mc0'
checkpoint="$PWD/local/evidence/EXP-0003/menu/profile/mcs/$slot"
mkdir -p "$evidence"
for side in 1 2; do
  ./invenv.sh python -B "$source_exp/schedule.py" roster "p$side-mixed" > "$evidence/roster.keys"
  for stage in fight exit; do
    label="p$side-$stage"
    options=()
    if [[ $stage == fight ]]; then options=(--stop-in-fight); fi
    ./invenv.sh python -B "$exp/lifecycle.py" "$evidence/roster.keys" "$side" "${options[@]}" \
      > "$evidence/$label.keys"
    GOLD_CAPTURE_EVIDENCE="$evidence" GOLD_MEDNAFEN="$trace" GOLD_SCSP_KEYON=1 \
      GOLD_SCSP_ACCESS="$evidence/$label-access.bin" \
      bash "$source_exp/capture.sh" "$label" "$checkpoint" "$evidence/$label.keys"
  done
done
./invenv.sh python -B "$exp/access_ranges.py" \
  local/evidence/EXP-0009/p1-mixed.oTL3On/sound.bin "$evidence"/p{1,2}-{fight,exit}-access.bin
```

| Private bitmap under `local/evidence/EXP-0010/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `p1-fight-access.bin` | 45056 | `9945d42a39ed16e9db761cee69ceba49f88cfcf73d590c17ec544340069da3b0` |
| `p1-exit-access.bin` | 45056 | `b149510cc223c3216974883ba8045b2b206b953f51cee510d947eb0519cff7fa` |
| `p2-fight-access.bin` | 45056 | `fb5ab4d50f2774c425df36c69ba5ae004db8f18d21ef45f7fa93f97de3a54195` |
| `p2-exit-access.bin` | 45056 | `2ae29a301d0b89f1ae4d01a18b4eef9c62346d785e7cc6a8476d6f4e85ed7f79` |
