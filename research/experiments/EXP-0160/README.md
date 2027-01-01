# EXP-0160 — Integrated Go Solo course

DRA-034, confirmed in Mednafen 1.32.1 with EXP-0089 instrumentation for
frame stepping, bus reads, scripted life/timer writes and fault logging.
No console result. The integration is commit 981e604 (see its changes to
dramatic.py, solo.py and build_combined.py for the generated hooks).
The verification changes here do not change disc bytes.

## Prediction and result

With Ryu on pad 1, each opponent should bring the next course entry,
wrapping after eight. A loss should preserve both IDs and the stage.
The default USA Disc 2 run gave these decimal IDs in order.

| Fight | Lead | Second | Stage |
| --- | --- | --- | --- |
| 1 | 6 | 15 | 6 |
| 2 and retry | 15 | 12 | 15 |
| 3 | 12 | 14 | 12 |
| 4 | 14 | 16 | 14 |
| 5 | 16 | 1 | 16 |
| 6 | 1 | 11 | 1 |
| 7 | 11 | 2 | 11 |
| 8 | 2 | 6 | 2 |

Sodom supplied the opening portrait and line. No partner prompt.
Pad 2 A left control bytes at 0/1/1 throughout. Two timeout losses in
fight two gave cache (64,1,15,12,1) on retry. Sixteen timeout wins
completed the course without logged exceptions. Replaying fight eight
showed COMPLETE 80000 at +300 frames, then loading and title state
(4,0,0,0). The loading image alone does not establish completion.

The first driver gave P1 144 against 100+100 and reached title instead of
fight two. The judge sums living CPU life. Use 144 against 30+30 and
check the verdict after every timeout. For natural combat see EXP-0159.

Team Up opened with the same lead and the selected Chun-Li partner.
Submenu cancellation, both Survival openings, Linn and Linn-off openings
passed. No cart and 1 MiB refused row six and entered Classic directly.
These regressions cover openings, not another full Team Up course.
The menu test reloads its checkpoint after B at fighter select.

## Reproduce

Use the existing EXP-0129 inputs and local environment. Track 1 SHA-256
for default and Linn-off respectively:

    055aa404b9bf5b3083148da08508c4516f718a65be3338bd056443859f7c7991
    54544ec7a70ef6ff3cf8a17c8123323a0a6c16da31def00a51662222311b3222

From the root with a fresh run name, using the matching build's menu
checkpoint or allowing the verifier to create one:

    export QA=EXP-0160
    . local/session-tools/linn/env.sh
    begin default repeat
    ./invenv.sh python research/experiments/EXP-0160/verify_go_solo_integration.py gosolo_course "$E/repeat"
    stop repeat

Use finish with fight8.mc0 from that run. Other legs are submenu,
teamup_regression (copy f1_lead.txt from course), survival_regression,
linn_gosolo, linn_off (linn-off image), cart (GOLD_CART=none or extram1).
Private runs under local/evidence/EXP-0160 are check (rejected), course,
ending and final (fight eight replays), regress and test-{none,extram1,extram4}.
The full run preceded the explicit lead assertion and extended ending
capture. Leads were checked against the log and exit verified by replay.
