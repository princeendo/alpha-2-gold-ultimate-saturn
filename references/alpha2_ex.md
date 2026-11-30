# Street Fighter Alpha 2 EX Reference

[Alpha 2 EX rc5][ex] builds on the [CPS-2 Gold backport][gold] of the 2006
PlayStation 2 anthology revision. Its reported behavior provides comparison
targets for the 1997 Saturn release. EX's 4 MB and 8 MB variants are arcade ROM
configurations. Saturn expansion RAM feasibility needs its own experiments.

## Verified Local Inputs

The rc5 kit ZIP matches its published SHA-256. Its manifest lists version `rc5`,
revision `1`. The supplied USA anthology ISO matches `media.json` by size and
SHA-256. The stock `sfz2al` and `sfz2alj` sets, with the parent archive supplying
shared Japan-set files and QSound supplying the device ROM, match all 20 file
specifications per set in `rom_inputs.json`. The USA inputs are ready for a
local reconstruction if needed for a comparison. These were static checks on
the kit and media. [Source hashes](README.md#input-inventory)

The kit's resource manifests help identify each asset's source. EX adds
material for Cammy's theme from *X-Men vs. Street Fighter*, for example. Keep
the stock CPS-2 set as the reference for the original arcade soundtrack and
record any proposed cue with a different source separately. [EX distribution
notes][ex-distribution]

## Saturn Comparison Candidates

The [stock Saturn baseline][saturn-baseline] confirms direct access to Arcade,
Versus, Training, Survival, and Akuma from `MODE SELECT`. Use that menu as the
baseline for EX comparisons.

| Candidate | First comparison with Saturn Gold |
| --- | --- |
| Direct access to existing modes | Check whether any additional modes, such as Dramatic Battle, are available through a stock shortcut. If found, evaluate an entry that preserves that shortcut and stock back navigation. |
| Easier fighter and form selection | Check who is selectable by mode and how alternate forms are chosen. Use Cammy's Arcade selection and progression as a dedicated feasibility check under `CAM-001`. [Cammy implementation plan](../docs/enhancement_plan.md#playable-cammy-in-arcade) |
| Training controls | Compare the stock Saturn controls with EX's dummy options, recording and replay, input history, and attack data. Identify one concrete gap before designing a change. |
| Versus and match settings | Check CPU opponent support, rematch flow, timer, and game speed options. Use stock options and settings behavior as the baseline. |

Start `EX-001` with existing mode and fighter access. These changes primarily
affect how a player reaches stock content. Assess roster additions, new forms,
and artwork separately after the baseline comparison establishes what is
already present. Implement available Saturn behavior through Saturn-owned
menus and routines, with an exact account of any reused material and its
permissions.

[ex]: https://arcadepatches.com/sfa2-ex/
[gold]: https://arcadepatches.com/sfa2-gold/
[ex-distribution]: https://arcadepatches.com/sfa2-ex/#how-its-distributed
[saturn-baseline]: ../research/experiments/EXP-0001/README.md#title-menu-and-fighter-select
