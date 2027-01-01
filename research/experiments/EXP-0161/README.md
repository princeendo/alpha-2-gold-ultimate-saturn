# EXP-0161 — Go Solo Survival opponent selection

DRA-035 in progress. Can we assign a distinct second CPU without calling
the Survival RNG or changing the lead, match counter or defeated mask?

The first two EXP-0154 stock permutations each contain IDs 0 through 17.
Use ascending ID order as a fixed prototype rotation. For zero-based
fight n use n, advancing once modulo 18 on collision. Read the word at
G+0x54 and the lead at P2+FIGHTER after stock selection. Write only
SOLO_SECOND for the existing Go Solo loader. This assumes the Survival
route owns that byte exclusively and calls only for fights 0 through 17.

Run from the root:

    ./invenv.sh python -m pytest -q tests/unit/test_exp0161_survival_pair.py

The synthetic SH-2 runner executed the assembled routine for all 18
indices and lead IDs 0 through 20, including both extra IDs seen in
the third permutation. All 378 returned with the expected memory.
There is no RNG call. No disc or emulator was used for this step.

Next, trace the post-selection hook and shared state lifetime before
wiring the picker into a separate Survival branch. Compare Classic and
Go Solo under matched seeds, damage and finishes. Verify either KO order,
one advance per pair, solo recovery, loss and Classic record isolation.
