# Known Unknowns

| Task | Open question | First check |
| --- | --- | --- |
| `QA-001` | How does the native Rose audio build behave across more stages, modes, repeated matches, and physical Saturn configurations? | Test the confirmed match in the grouped hardware batch. Record loading time, the stock fallback, and normal round and match transitions. [EXP-0014](../research/experiments/EXP-0014/README.md). |
| `QA-001` | Does the Gen Music selector and longer disc layout work alongside the animation and Rose audio prototypes on hardware? Which other cues should the option cover? | Start with both selections in the grouped test and retain the stock cue table for stages outside the prototype. [EXP-0021](../research/experiments/EXP-0021/README.md). |
| `QA-001` | Does the cached cartridge path hold on hardware and across modes, stages, repeated pause and reselect? Which other moves gain poses, and how do their hit timing and hitstop compare? | Start with the verified standing jab and resource gate from [EXP-0019](../research/experiments/EXP-0019/README.md) in the grouped 4 MiB and no-cart batch. |
| QoL follow-up | Can an immediate Versus rematch reuse the selected fighters, stage, and setup without disturbing the stock reselection or win/loss tally? | Trace the post-match selection callback and launch a same-pair match through the normal loader. [EXP-0022](../research/experiments/EXP-0022/README.md#prototype-order). |
| QoL follow-up | Does stock Saturn Gold have a hidden Dramatic Battle entry, and does it support the required actors? | Check stock mode dispatch and entry conditions before adding a menu row. [EXP-0022](../research/experiments/EXP-0022/README.md). |
| `CAM-001` | Which Arcade tables and callbacks can already handle Cammy's stock Saturn fighter ID? | Establish Cammy's stock selection in an available mode, then trace a stock fighter's Arcade selection and progression. |
