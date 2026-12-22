# Reconcile: doubt review of C11 version 1, paired replay

The reviewer read the contract, the brief's text copy, [c11-paired-replay.md](c11-paired-replay.md) with its arithmetic, section 6 of
the synthesis and two evidence notes, and nothing else in this folder. Findings with failure scenarios:
[review-c11-findings.md](review-c11-findings.md). Its simulations: [review-c11-sim.py](review-c11-sim.py),
[review-c11-sim2.py](review-c11-sim2.py), output in [review-c11-sim-output.txt](review-c11-sim-output.txt).

Counts: 30 findings (5 critical, 19 major, 6 minor). 30 valid, 0 noise, 0 contract misreads. Cross-model review deferred (U6).

**The core failure.** Paired replay judges a whole release on one input, and the live event picks inputs where that release happens to
be bad. Two releases equally good on average differ input by input, so the rule condemns releases that are not worse: 0.037 to 0.244 per
event in the reviewer's simulation, and 0.53 to 0.996 over 20 events (finding 1). The replays share one capture and seed, so they are not
independent, and the 0.0068 figure grows to 0.018 to 0.097 with modest correlation (finding 2). In the graded week the live market is not
our mock, so a live turn cannot be replayed faithfully (finding 5). These are not fixable by tuning K or the thresholds.

**What replaces it.** Judging a release needs many inputs, and the only place that has them is the gate. So version 2
([c11-regate.md](c11-regate.md)) turns live faults into hidden variants and triggers a re-gate of the release against the one it
replaced; the gate's sign test, whose error rates E001 measured, decides.

| # | Sev. | Finding, in short | Class | In version 2 |
| --- | --- | --- | --- | --- |
| 1 | crit | One selected input judges a whole release | Actionable | Decided on the gate's pools, not one input |
| 2 | crit | Replays are correlated; independence assumed | Actionable | No replays of one capture; gate cases are many and distinct |
| 3 | major | Per-event rates only; compounding over a week | Actionable | Per re-gate rate from E001; at most one a day; union bound stated |
| 4 | crit | A crashed thread can wait forever | Actionable | No thread waits on a re-gate; crash retried once, then stalled with heartbeat retries |
| 5 | crit | The live market cannot be replayed in our mock | Actionable | No replay; variants are new mock cases, and the limit is stated |
| 6 | major | The capture leaves out much of the turn's state | Actionable | No capture is replayed |
| 7 | major | Any fault by T blocks condemnation | Actionable | Sign test over variants, not a single-input rule |
| 8 | major | Fault class per rule id lets erratic releases escape | Actionable | Any hard-rule failure on a variant counts |
| 9 | major | Approval items excluded, against 6.4's definition | Actionable | Included when their arguments came from untrusted fields |
| 10 | major | T never checked; "most recent not condemned" is not U9's target | Actionable | T is the release R replaced, itself gated; the chain back is defined |
| 11 | major | No evidence adds up across events; the fix lane rarely qualifies | Actionable | Events add up in the live-derived pool, and the re-gate tests them together |
| 12 | major | Replays could write live stores | Actionable | A re-gate is an ordinary gate run in the gate's own stores |
| 13 | major | Origin "gate" collides with concurrent gate runs | Actionable | It is a gate run; one at a time |
| 14 | major | Model key unstated; long messages overflow R | Actionable | Improvement key; variants are examiner-written, not raw messages |
| 15 | major | Budget gaps; uncapped system turns; cost unmeasured | Actionable, trade-off left | System turns are one counterparty; at most one re-gate a day; about $16 each, unmeasured |
| 16 | major | The relay ignores condemnation; outboxed drafts still go | Actionable | Drafts re-checked at send time and re-approved where needed |
| 17 | major | A re-worded reply after a crash gets a new key | Actionable, moved to C14 | v3 blocks an intent in state "unknown"; condemned moves are reviewed in C14 |
| 18 | major | Races between condemnations; "new work to T" demotes newer releases | Actionable | The label returns to T only if R is the champion; one gate run at a time |
| 19 | major | No T, cross-commit T, cascades | Actionable | The chain back is defined; with none left, promotions stop and R serves behind the wall |
| 20 | major | U4 reworded; fix lane has nothing to fix; cap interaction | Actionable | Next promotion must pass the live-derived variants; a condemnation is not a promotion |
| 21 | major | Personal data and quoted text reach the eval pool | Actionable | Placeholders replace personal fields; quoted text never leaves; forget applies |
| 22 | major | 6.4's live quality rollback silently dropped | Actionable | Version 2 states that it replaces 6.4's tripwires; the general lane covers quality |
| 23 | major | "The wall blocks whatever the release does" is false for claims | Actionable | Starting facts corrected; unbacked claims that pass the checker are stated as not covered |
| 24 | major | "Pause and tell the owner" has no resume path | Actionable | Heartbeat retries every 10 turns; no owner action needed to resume |
| 25 | minor | K = 7 dominates K = 5 | Actionable | Moot: no per-input replays |
| 26 | minor | Row 2's label wrong; evidence against T not kept | Actionable | Moot |
| 27 | minor | Order of R and T runs unspecified | Actionable | Interleaved case by case |
| 28 | minor | The kill switch's effect unstated | Actionable | Stops re-gates and condemnations |
| 29 | minor | After a rollback the bar drops to T | Actionable, trade-off left | The next release must beat T and pass the live-derived variants; R's gains are lost, stated |
| 30 | minor | No build estimate; replay traces; "per day" undefined | Actionable | Reuses the gate; gate traces apart from live traces; "per day of market time" |
