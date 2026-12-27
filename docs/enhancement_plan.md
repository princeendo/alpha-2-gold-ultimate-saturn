# Saturn Gold enhancement plan

**First milestone:** reproduce one matchup-dependent animation difference for Zangief and one audible difference for Rose on the untouched USA Gold disc. Each result stands on its own. The proposed first patched demonstration is Zangief versus Rose with the 4 MiB cartridge: compare each fighter with their own stock mirror-match recording.

The playtester reports that mirror matches appear to enable fuller animation automatically and improve voice or effect quality in both Saturn releases. Gold's selection rules, available assets, and any connection between the two effects are open questions. Our verified stock baseline is Ryu versus Gen without a cartridge. Use Gold for development. The standalone Alpha 2 disc can answer a later comparison question, with its own release identity and checkpoints. [Gold baseline](../research/experiments/EXP-0001/README.md) · [Source catalog](../references/README.md)

Night Warriors Deluxe provides two relevant precedents. Forcing two full fighter sets exceeded one stock allocation. A cartridge-backed pool allowed the tested mixed matchups to load both. A separate shared-effect bug depended on which player's sound bank was selected. These suggest two distinct investigations in Gold. [Animation allocation experiment](https://github.com/princeendo/night_warriors_deluxe/blob/876cd71192cd0c6e6df979bf402169d14db3471d/research/experiments/EXP-0043/README.md) · [Sound bank experiment](https://github.com/princeendo/night_warriors_deluxe/blob/876cd71192cd0c6e6df979bf402169d14db3471d/research/experiments/EXP-0044/README.md)

## 1. Establish the stock controls

Use two-player Versus with an idle opponent, stock Gold, no cartridge, and fixed speed, stage, side, distance, and input sequence. Start each matchup through fighter selection so the game loads its assets. If opponent choice also changes the stage, find a common selectable stage or repeat on a second stage before attributing the difference to the matchup. Save a checkpoint before the action and repeat each capture. Record any stock animation or sound setting that affects the result.

| Probe | Matched comparison | Evidence to retain |
| --- | --- | --- |
| Zangief animation · ANI-001 | P1 Zangief vs. Zangief, then P1 Zangief vs. Rose. Start with idle, standing heavy punch, and Double Lariat. Choose the clearest repeatable difference. | A frame-by-frame list of Zangief's distinct poses and the game ticks each pose lasts. Align to input and recovery. For an attack, check active timing with a fixed target. Inspect the fighter independently of camera, palette, opponent, and hit effects. |
| Rose voice and effects · AUD-001 | P1 Rose vs. Rose, then P1 Rose vs. Zangief. Try the same Soul Spark strength at a distance where it misses. Capture the call and projectile effect separately when the game allows. Reverse slots to check player-dependent routing. | Stereo PCM before speaker mute, with identical mixer settings. Lower BGM through a stock control if available. Keep raw captures and compare time-aligned, level-matched excerpts, channel balance, duration, and spectra. Repeat the same event to identify alternate samples. |

For a visible difference, trace the selected animation table and graphics loads. Check whether Gold loaded fewer poses, held each pose longer, or skipped rendering under load. For an audible difference, trace the event ID, selected sample and bank, playback rate, and mixer settings. Identical sample data with different playback is a reason to investigate the driver. A louder clip alone establishes a level change. If a probe finds no reproducible difference, record the moves and conditions tested, request the playtester's exact example if needed, and advance the independent feature that has evidence.

## 2. Prove the 4 MiB implementation in one mixed matchup

1. **Establish a clean build (IMG-001).** Rebuild to a separate output directory, check track boundaries and hashes against the pinned dump, and boot from the resulting CUE. Use this as the control for binary changes.
2. **Map the working set (MEM-001).** Trace allocations and releases from selection through round start in each confirmed case. Record asset identities, peak simultaneous bytes, alignment, scratch space, and which CPU, graphics, or sound routine consumes each buffer. Include the transition to a different opponent. Budget room for temporary copies and measure transfer time.
3. **Prototype graphics (ANI-002).** Detect and validate a usable 4 MiB cart before selecting enhanced resources. Stage one confirmed fighter set in expansion RAM, then feed the normal graphics upload path. Compare patched Zangief vs. Rose to stock Zangief vs. Zangief. Require the target pose sequence and durations, matching combat timing, and clean graphics through rematch and reselection.
4. **Prototype sound (AUD-002).** If Rose has a richer resident bank in mirrors, cache or stage the corresponding data and load it through Gold's sound driver into sound RAM. Measure sound-RAM residency with both fighters and BGM active. If the difference comes from sample selection, rate, or mixing, fix that path and repeat the same A/B. Accept when Rose's identified voice and effect match the stock mirror reference with correct timing and stereo placement, including overlapping P1/P2 sounds.
5. **Combine and broaden.** Run both enhancements together in Zangief vs. Rose and the reverse order. Exercise the largest measured pairs, mirror matches, repeated opponent changes, continues, and stock modes. Check high-water memory use, load time, timer cadence, frame pacing, hit timing, missing sounds, and stale banks. For absent, smaller, or unsupported cartridges, select the stock loader before any expansion write. Verify no-cart and 1 MiB fallbacks. Check cold boots and repeated matches on a physical Saturn with and without the 4 MiB cart.

Maintain a coverage table by fighter, move or sound event, matchup, player side, cartridge, and platform. The release claim follows the verified rows. “All frames” requires a defined reference sequence for each animation claimed. A roster-wide voice claim requires a bank/event inventory and coverage of each distinct playback path.

## 3. Add the arcade soundtrack as an independent option

- **Trace one cue (BGM-001).** Use the existing China-stage Ryu/Gen checkpoint and the audited stock CPS-2 `sfz2al` set. Identify the cue start, loop, round-end transition, and the Saturn playback mechanism. Check the actual files and runtime requests before choosing a storage or encoding format.
- **Build a one-stage option (BGM-002).** Add Saturn and Arcade choices to the existing sound options, with Saturn as the proposed default. Route the selected cue at the game's existing music request. Verify the intro, loop seam, pause/resume, round transition, and exit. Compare effects and voices under both settings, with and without a cartridge. Check an old save, a new save, and a cold boot before persisting the choice.
- **Complete the cue map.** Cover menus, stages, conditional music changes, results, and endings. Document the source, loop points, and fallback for each event. Use the Saturn cue where an arcade counterpart has yet to be identified. Exercise heavy voice/effect overlap during streaming or bank changes. Build any separate music inputs from identified user-supplied sources and verify the final patch from a fresh dump.

## 4. Select EX and other quality-of-life changes

Stock Gold already exposes Training, Survival, and Akuma from Mode Select. Its Versus results return to fighter selection, and Training includes recording, replay, and dummy actions. The emulator comparison identifies smaller changes to prototype first. [EX-001 comparison](../research/experiments/EXP-0022/README.md) · [EX rc5 feature descriptions](https://arcadepatches.com/sfa2-ex/)

### Playable Cammy in Arcade

Cammy is the priority roster addition for Saturn Gold Arcade. Her ending is a later design decision. Start with the stock Saturn fighter and use the PS2 Anthology revision and EX as references for route behavior. The CPS-2 backport's release notes identify throws, boss handling, and rival matchups as cases worth checking on Saturn. [EX comparison notes](../references/alpha2_ex.md) · [Gold backport release history](https://arcadepatches.com/sfa2-gold/#release-history)

1. **Establish feasibility (CAM-001).** Reproduce Cammy's stock selection and combat in a mode that exposes her. Record the fighter ID and the data that mode uses. Trace a standard fighter from Arcade select through the first match, opponent progression, boss selection, and post-clear dispatch. Check which Arcade tables or decisions can already handle Cammy and which need entries or a fallback.
2. **Prototype one fight (CAM-002).** Enable Cammy through normal Arcade selection and verify that her portrait and fighter ID agree through the VS screen, match, and victory. Check her stock moves, throws in both directions, voice and effects, and loading the next opponent. Prefer a route that works without a cartridge. A 4 MiB requirement would depend on measured resource use. [EXP-0025](../research/experiments/EXP-0025/README.md) completes this without a cartridge. Her WINNER screen uses her stock roster portrait and palette and four supplied X-Men vs. Street Fighter quotes.
3. **Complete a run (CAM-003).** Validate opponent progression, continue and game over behavior, the final fight, and a clean return to the title. For the prototype, use a stock results or credits transition if the Saturn dispatcher supports it. Run a complete clear and regress at least one stock fighter's route. Test the intended cartridge configurations and check the combined build once other enhancements are integrated. [EXP-0026](../research/experiments/EXP-0026/README.md) completes this in Mednafen with no cart and 4 MiB, and [EXP-0027](../research/experiments/EXP-0027/README.md) repeats it on the combined image. Her clear uses the stock credits and ranking and skips her ending story, secret challengers, and boss demo until their content is chosen. (Superseded for the builder's default image, not v0.1.0: [EXP-0042](../research/experiments/EXP-0042/README.md), [EXP-0043](../research/experiments/EXP-0043/README.md), [EXP-0054](../research/experiments/EXP-0054/README.md) and [EXP-0066](../research/experiments/EXP-0066/README.md) add them.)
4. **Unlock by default (CAM-005).** After the first hardware run, Colin decided that Cammy should not need the stock `CAM` score entry. [EXP-0029](../research/experiments/EXP-0029/README.md) makes the roster chooser and the Versus list ignore the unlock byte, so Arcade, Training, and Versus offer her from a cold boot in Mednafen with no cart and 4 MiB. Survival and Akuma keep the stock table. The hardware check is HW-002.

### Playable Lt. Linn Kurosawa (4 MiB)

Planned across six gated phases (`LIN-001`–`LIN-010`, starting with read-only
`LIN-001` / `EXP-0127`) using the user-supplied *Alien vs. Predator* CPS-2 parent
set (`SRC-007`) and *Marvel vs. Capcom* donor reference (`SRC-008`). Builds run
with `--avsp-rom PATH` so zero copyrighted *AvP*/*MvC* bytes enter Git or
`SRC-001`-only public xdelta patches.

- **Hardware gate:** 4 MiB Expansion RAM required (`0x24FFFFFF == 0x5C`). Stages
  her assets in a dedicated, collision-free arena (`0x02600000..0x027FFFFF`)
  clear of Zangief/Rose (`0x02401000..0x0247FFFF`) and Dramatic Battle
  (`0x02480000..0x025AFFFF`).
- **Chassis & combat kit:** Chun-Li `04` (`PL040.Z` / `PL041.Z`, `31,465` B free
  in-slot tail) with Option A2 sprites (`1.125×` *AvP* + 1 px `#101018` outline)
  and custom Style-2 Katana + *Pulse Pistol* normals, `QCF`/`QCB`/`DP` specials,
  and 3 Super Combos.
- **Plans:** [Master Specification & Roadmap](superpowers/plans/2026-12-27-linn-kurosawa-roadmap.md)
  · [LIN-001 Execution Plan](superpowers/plans/2026-12-27-linn-001-asset-census.md).

### Other EX and quality-of-life candidates

| Proposed order | Candidate | Acceptance test |
| --- | --- | --- |
| First | Same-pair Versus rematch | One rematch command from the stock post-match fighter list starts the same pairing and settings. Check the win/loss tally, ordinary reselection, and asset loading for a mirror and a mixed matchup. |
| Second | Easier access to existing alternate forms | Inventory stock unlocks and codes. Test a visible selection route for one existing form, including its palette, moves, original shortcut, and behavior with an existing save. |
| Third | Same-stage Training restart | Restart from pause using the same stage, fighters, action, speed, and gauge. Check controller ownership, restart during a move, and replay validity. |
| Later | EX-specific fighters | Verify which assets, rules, and actors Gold already supports. Scope each addition separately and measure memory with the enhancement paths active before scheduling a port. |
| Built, not released | Dramatic Battle | A 4 MiB-only mode behind `--dramatic on`, passed in Mednafen. [EXP-0093](../research/experiments/EXP-0093/README.md) has the mode, its limits and the checks. |

## Hardware test cadence

Use Mednafen for individual changes and for the first combined regression
pass. [EXP-0027](../research/experiments/EXP-0027/README.md) is that pass for
Gen Music, the 4 MiB jab, Rose's Soul Spark, and Cammy's Arcade run. Group the first physical Saturn checks around a playable build with
several emulator-verified changes. Aim to include the Gen soundtrack option,
one 4 MiB enhancement, and any ready Arcade or quality-of-life change. Use
one build and one set of test cases for cold boots, feature checks, and the
no-cart and 4 MiB configurations. Record hardware results by build and
repeat the physical checks for later batches as needed.

## Release evidence

Verify each shipped feature independently and in the combined build. Include stock and enhanced settings, both player orders, no-cart and 4 MiB configurations, old saves, and transitions that reload fighters or music. Record emulator and physical results separately. Publish source and output hashes, patch application instructions, demonstrated coverage, and known exceptions. [Release guide](../release/README.md)
