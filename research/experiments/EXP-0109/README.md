# EXP-0109 — Patches for every version, 0.1.0 to 0.7.0

Task: REL-009
Status: DONE
Confidence: CONFIRMED by SHA-256 and byte comparison on macOS with xdelta3 3.2.2.

## Question

Colin asked for a patch of every version, to keep the history on GitHub. Do all seven give
their recorded disc from an untouched copy?

## Method

- 0.1.0 to 0.4.0 were packaged before. Their ZIPs still have their recorded hashes.
- 0.5.0 and 0.6.0 were rebuilt from their own commits (f5795c7, 79e0ecf) in clean
  copies, because EXP-0105 changed their code. Both gave their recorded Track 1.
- 0.5.0, 0.6.0 and 0.7.0 then went through [release.sh](../EXP-0036/release.sh)'s
  `patch`, `fresh`, `check` and `faults` stages: two equal encodes, two equal ZIPs, the
  ZIP applied to a fresh extraction of the original archive, and four bad inputs refused.
- 0.1.0 to 0.4.0 were applied to a fresh extraction with
  [check_zips](../../../tools/release/check_zips.py).

## Result

All seven gave the recorded Track 1, with the stock Track 2 and CUE.

| Version | ZIP bytes | ZIP SHA-256 | Patch SHA-256 | Track 1 SHA-256 |
|---|---:|---|---|---|
| 0.1.0 | 8,044,289 | `8ef518ebf0df4f846d09133acfdda4fc17a7e5b54a6fc03c39d94bf991a52548` | `df25ab05b2c8126a3a63f9f64d67d0e36833f21f900d2744c087c044e5ddd35f` | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` |
| 0.2.0 | 8,846,731 | `9ba2ed7fe803183cb1539ff55b99e19cac24bd62952bcea7a9e22cda74705b46` | `56d47983f14e433270079fbdc98d0947fe1daea1c7ce629889c9311976608a72` | `384e15116286a6822bd6b0a83a042266bc8141a1b841ba7e44ddeafc5a91d1b9` |
| 0.3.0 | 8,852,737 | `d009681fb49d6b3ff7e26df4c7aa503f94fb8b6548bf12bfeb83cd94dd4e4917` | `c08df05c037f7ec52bebb64bf5609044374afb7c98ec43969023328572565916` | `2fdc8f135e07f05e98904204e07073581a5b99524051fea419d69a015a4bf8c7` |
| 0.4.0 | 8,866,544 | `a538523f6274be5c422a93f16c216ef99f1234677ef3637a0272c38332e4032a` | `24db5823766335fa0d0f46f049068089bac380672dae4fc885c1ab80b4fc8ca8` | `d1b778ab7b093dcd99ee566be905e88523f9db1c5cd7c4c897759f2b3b915078` |
| 0.5.0 | 8,868,072 | `134c4914c410d5f105524f4ea57a5a064f9c5db00797706c5c98ae58c84dc193` | `bd99302abc30dad26efe17959e536072d55010aa9982949023759640686e1268` | `44795c0e07c508b7b27635a9adb1885dfe8d9b4584cc74254c5d4cd130cf85ff` |
| 0.6.0 | 8,869,962 | `07f4b8e49a1b7d57cda7bf4670db648eab3cc81b90f9b0a73e91445bafb64b53` | `7f35d3467c5030ce5e4f1b81dc6c37d5432ba1a967febe10614390d9d528bae7` | `7ebac72ec2e340c65e3874ee2d5fb013e1786f14d09c3151c84a173384b2c1d6` |
| 0.7.0 | 8,872,146 | `1028843a3f7ec6a392d8ace575004de29178b8f67625a3d1bfd6f1575d06526e` | `066f2467d85016b2cdb772fb7afefbcc348eff9172e323d9dc9bf7d8ec362197` | `a8cbb596ccf8a337849aa8ad7b8258b1a306fb9c2d76f7c35667bf21c74e38a5` |

## Not covered

Other patchers, and a console run of a disc made from any of these packages. The images
that ran on a console (0.1.0 and 0.6.0) were built directly, with the same bytes.

## Reproduction

```sh
for v in 0.5.0 0.6.0 0.7.0; do
  RELEASE=$v bash research/experiments/EXP-0036/release.sh patch fresh check faults
done
./invenv.sh python -B -m tools.release.check_zips 0.1.0 build/release/v0.1.0 \
  build/EXP-0109/check-0.1.0 --record release/alpha_2_gold_ultimate_v0.1.0.json \
  --source-dir FRESH_EXTRACTION
```

The three need `build/EXP-0102/release`, `build/EXP-0104/release` and
`build/EXP-0108/release`, each from its `build` stage. The logs stay local.
