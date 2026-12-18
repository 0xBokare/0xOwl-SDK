# Phase 16 progress

- [x] 16A inspected browser 8c8f098 and SDK 5c8e633, reconciled prior CI. Physical walkthrough and additional screenshots pending.
- [x] 16B–G shared DOM service, picker, safe details, search, frames and commands
- [x] 16H negotiated SDK methods and installed checks
- [x] 16I workspace and local fixture
- [ ] 16J native, security, performance and distribution qualification

Reuse elements.world and guarded send in a fixed isolated context. Keep control references and read-only node references distinct. Check the document and owner on every lookup. Preserve the gateway for all writes, with no new shell or evaluation channel. Use the existing workflow compiler, pairing service, protocol generator and installed fixture harness.

Resume from git log and the latest hosted checks on the two phase-16 branches. Preserve Phase 15 evidence and record missing tests explicitly.
- [x] 16H Typed SDK wrappers and installed fixture assertions. Generated JS contract test passed locally. Repin after final browser verification.
- [x] 16I Added local card, mutation, grid, flex and frame fixtures.
- [ ] 16J Hosted installed DOM examples, both saved record scripts, packaging and timed query, selection and overlay samples. Inspect the draft PR on this revision before accepting. Check protocol/pin.json against the browser PR.

Initial SDK 524b2ca passed installed SDK integration (50363660643), package and contract checks and standard endurance. Each installed saved-program walkthrough verified both records. Final pin and legacy metadata probes require fresh qualification. Use the physical kit README for manual acceptance.

The timed workload opens and closes Explore twice per round, verifies the lazy root, then samples 20 queries, ten selections and ten highlights. Browser pin and manifest are produced by sync-contract.sh. Keep the optional extension additive. Remaining engineering includes richer table previews, full AX metadata and live subtree updates. Do not begin Phase 17.

## Recovery checkpoint

SDK 976c54d passed installed package qualification and standard endurance. Extended run 50365511445 stopped in the 30-minute job after 38 completed rounds. A DOM query was rejected with BUSY during unneeded Inspector cleanup. The browser now releases owned resources only and the harness checks the active tab is idle after closing Explore. No action retry or assertion suppression. Regenerate the kit from the new pair and verify both timed jobs.
