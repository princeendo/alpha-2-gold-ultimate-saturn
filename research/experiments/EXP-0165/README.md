# EXP-0165 — Combined hardware test disc

Staging complete. [Hardware feedback](../EXP-0166/README.md) received for [the checklist](sheet.md).
The EXP-0161 probe omitted Linn's two optional music inputs. Build the
same mode code with EXP-0155's audio options at 63c013c. Expect the
4 MiB Survival menu to launch Go Solo even after the disc layout changes.

From the root in bash with the same USA Disc 2 and local inputs as EXP-0155:

```sh
export QA=EXP-0165
. local/session-tools/linn/env.sh
N=SFA2G-DRA-035
mkdir -p "$E"
bash research/experiments/EXP-0129/build.sh "$N" \
  --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
  --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
(cd "build/$QA/$N" && shasum -a 256 *.bin *.cue >SHA256SUMS)
begin "$N" easy-spin-press
trap 'stop easy-spin-press' EXIT
./invenv.sh python -u research/experiments/EXP-0163/pad.py "$E/easy-spin-press"
```

Create the run's stop file after play005.png. Mednafen 1.32.1 with
EXP-0089 instrumentation for muted, off-screen pad timing and screenshots
showed the third option highlighted, Zangief selected, then Ken and Ryu
taking hits. See local/evidence/EXP-0165/easy-spin-press. No full run or
music comparison on this image. SOLO.Z and SURV.Z match EXP-0161 by SHA-256.
The private package and its checksums passed verification after transfer.

| Component | Bytes | SHA-256 |
|---|---:|---|
| Track 1 | 519100512 | 8223bbd31d4b87f318c507a6b3195da0a7fab160bce293c230f9cd39f08103a3 |
| Track 2 | 8662416 | 77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2 |
| CUE | 250 | a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345 |
