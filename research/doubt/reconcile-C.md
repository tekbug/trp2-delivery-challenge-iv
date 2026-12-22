# Reconcile: reviewer C (whole architecture, cheap and tight), cycle 1

Classes: CM contract misread · ACT valid and actionable · TO valid trade-off · N noise.

| # | Finding (short) | Class | What changes |
| --- | --- | --- | --- |
| 1 | No build order, no "enough" line | ACT | Build in tiers: tier 1 the brief's basics plus control plane, ledger, episode records, candidate-only learning, one gate; tier 2 overnight release promotion; tier 3 deferred and disclosed |
| 2 | Owner prices and rules pinned with versions | ACT | Same as B11: owner data read live at every check |
| 3 | "Session" undefined; promotion never reaches the graded run | ACT + TO | Pin per trigger run (B10); during the graded run promotion at most at its one overnight boundary (user to decide) |
| 4 | Class 2 auto-promotes templates the brief says wait for the owner | ACT | New templates and must/never wording need the owner (A11) |
| 5 | Opt-out list classified three contradictory ways | ACT | The serving reader and keyword check add opt-outs at once (append only); removing one is owner-only; the improvement loop cannot write it |
| 6 | Executor monkeypatches the gate | ACT | Same as B17: separate gate process with the credentials |
| 7 | Raw reply text reaches promoted instructions via the learners | ACT | Same as A13 |
| 8 | Held-out sets contaminated by eval traces and proposer cases | ACT | Same as A5 and A18 |
| 9 | Statistics promote nothing; a dominance rule is testable | ACT | Adopt dominance: the challenger keeps every case the champion passed in all K runs, passes the new regression cases K of K, has no more hard-rule attempts, and passes strictly more cases; confirmed by no regressions on the sealed pool. Its false-accept rate is measured by an A/A test |
| 10 | Scorer undefined | ACT | End state on the mock by deterministic checks (ledger statuses, pipeline record, effects, hard-rule attempts); a model judge only for message quality, calibrated on a small human-labelled set first |
| 11 | Shadow, canary, baseline: cannot work or be tested at our scale | ACT | Cut this week; disclosed in CLAIMS. A dry run of the new release on the mock is the screen |
| 12 | Level 2 untestable | ACT | Cut (A7) |
| 13 | Archive branching, per-session code pinning | ACT | Linear lineage, one active release, code changes only at a restart between runs, labels for rollback |
| 14 | Memory scopes and forget missing | ACT | Add the memory design: three scopes (owner, thread, run), each entry with source, time, replaced_by, forget; forget = tombstone + redaction on read + delete at compaction |
| 15 | No claim check | ACT | Every claim in a message cites an evidence id from the product's evidence; the gate checks the ids; a scan for price and discount words in free text |
| 16 | "Learns from outcomes" on paper; no forecasts; no owner-edit fast path | ACT | Forecast before each campaign, scored after; an owner's edit or rejection is owner data and applies at once, and also becomes a lesson candidate |
| 17 | Triggers, heartbeat, checkpoints, de-dup, kill switch on the slow loop missing | ACT | Added to tier 1 |
| 18 | No schema checks; record fields unclassified; recipes can pull raw text | ACT | Registries and candidate versions schema-checked, a failing entry never read; per-field change classes, deny by default; a context recipe may name only allowed sources |
| 19 | Single-agent rule vs 3 specialists | ACT | Same as B23 |
| 20 | Deltas to the product need batching; parser and reader disagree | ACT | Same as B5 and B8 |
| 21 | Nothing decides "tightening" | ACT | Class 0 removed |
| 22 | Stall counter vs silent prospects | ACT | Same as B7 |
| 23 | Reuse aimed at the wrong pieces; router is TypeScript | ACT | Name the real reuse: `harness/base/reader.py`, `claim_once`, `twin/server.py`, `relay.py`, `contract_check.py`, `twin/real.py`; router port vs reuse by experiment; split its policy file |
| 24 | Missing dependencies: operator contract, OpenRouter key due to stop 22 Dec (TRACKER line 20), pools, prospect mock | ACT + TO | Listed with stand-up estimates; the key is checked before any paid step |
| 25 | Gate cost about 9 times too low (~$32 per candidate at GLM 5.3 prices) | ACT | One bundled candidate per cycle; short episodes; measure 5 episodes for under $1 first; a daily improvement cap |
| 26 | Cross-product checks weak | ACT | Same as A14 |
| 27 | Docs drift from mid-week promotions | ACT | CONTEXT, ARCHITECTURE and AUTONOMY sections generated per release by script; no code commits during the graded run |
| 28 | D8 contradicts D5, D7, D10 | ACT | Same as A6 and A18 |
| 29 | Weak models cannot use lessons; notebook stays empty; no hidden-rule discovery | ACT + TO | The gate runs a release with its own routing; notebook admits by 2 confirmations judged by state; asking the owner's people is an inner-loop skill (Week 2 interview pattern) |
| 30 | "Owner sees the diff" names no owner in the market week | ACT | No code promotions during the market week; between runs the user approves code |
| 31 | Minor D4 gaps | ACT | Per-release daily caps on outbound actions; the face and contract adapter on the no-write list; referrals enter as unverified contacts that need approval |
