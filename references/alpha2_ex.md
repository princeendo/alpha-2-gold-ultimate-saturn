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

## Saturn Comparison

[EXP-0022](../research/experiments/EXP-0022/README.md) compares the stock
USA Saturn disc in Mednafen with the reconstructed USA rc5 4 MB set in
stock MAME. It finds existing Saturn Versus reselection and working Training
recording and replay. The first proposed changes are a same-pair rematch,
visible access to stock forms, and a same-stage Training restart.

The [stock Saturn baseline][saturn-baseline] confirms direct access to Arcade,
Versus, Training, Survival, and Akuma from `MODE SELECT`.

| Candidate | Saturn follow-up |
| --- | --- |
| Direct access to existing modes | Check stock mode dispatch for a hidden Dramatic Battle entry and support for the required actors. |
| Easier fighter and form selection | Expose one stock alternate using its existing eligibility rules. Cammy's Arcade selection and progression belong to `CAM-001`. [Cammy implementation plan](../docs/enhancement_plan.md#playable-cammy-in-arcade) |
| Training controls | Prototype same-stage Restart using stock setup state and test recording validity. |
| Versus and match settings | Add a same-pair rematch to the existing results screen. A single-controller setup for CPU Versus can build on the stock Computer setting. |

Implement access to stock behavior through Saturn-owned menus and routines.
Assess new roster entries, forms, and artwork with their own acceptance
criteria and document the origin and permissions of any reused material.

[ex]: https://arcadepatches.com/sfa2-ex/
[gold]: https://arcadepatches.com/sfa2-gold/
[ex-distribution]: https://arcadepatches.com/sfa2-ex/#how-its-distributed
[saturn-baseline]: ../research/experiments/EXP-0001/README.md#title-menu-and-fighter-select
