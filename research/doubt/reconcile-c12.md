# Reconcile: doubt review of C12 version 1, no refusal board

Reviewer input: the contract, the brief's text copy, [c12-no-refusal-board.md](c12-no-refusal-board.md), section 6 of the synthesis,
four evidence notes, and the two doubt files the artifact cites. Findings: [review-c12-findings.md](review-c12-findings.md); simulation
[review-c12-sim.py](review-c12-sim.py), output [review-c12-sim-output.txt](review-c12-sim-output.txt).

Counts: 22 findings (2 critical, 15 major, 5 minor). All valid; 21 actionable, 1 trade-off; 0 noise, 0 contract misreads. Cross-model
review deferred (U6).

**The two critical findings.** (1) The owner approved a shape in which "facts about the environment" adapt live (contract clause 3), and
version 1 left no live rung for them. (2) The agent cannot see whether a 503 was "committed", so every outage answer means "may have run".
Declaring such an effect "failed" at its expiry and re-planning sends it again under a new key.

**What changes.** Version 2 ([c12-v2-service-facts.md](c12-v2-service-facts.md)) keeps a live environment fact for the faults the market
actually has: each service operation's state (up, down), shared across the owner's threads, set only by our own calls' outcomes and
re-checked by probes, as Envoy's outlier detection does. Business refusals stay within the thread, and a repeated one goes to the owner,
who can make it owner data at once. The life of an effect (keys, unknown, retries, reads, withdrawal) moves to its own artifact, C15
([c15-effect-lifecycle.md](c15-effect-lifecycle.md)), because C12 and C14 kept failing on the same undefined lifecycle.

| # | Sev. | Finding, in short | Class | In version 2 |
| --- | --- | --- | --- | --- |
| 1 | crit | No live rung for environment facts, against the approved shape | Actionable | Service state per operation, live, probe-checked |
| 2 | crit | Outage answers are "unknown"; "failed" plus re-plan sends twice | Actionable | C15: never "failed" while it may have run; no redraft of an unknown intent |
| 3 | major | Same arguments give the same key, so a retry after a changed state is impossible | Actionable | C15: the key carries an attempt number, raised only after a definite "not run" |
| 4 | major | "Intent" undefined; retried effects do not block rewording | Actionable | C15: intent id from (thread, trigger, slot); an unknown intent blocks its id and the recipient |
| 5 | major | Leases held while waiting; no escalation; virtual time may not move | Actionable | No lease held; operator told once per outage; virtual time from deliveries, stated as an assumption |
| 6 | major | Typed string fields carry injected text | Actionable | A per-service answer schema: only formatted fields are typed; every free string goes to the reader |
| 7 | major | Races between read and effect; double booking | Actionable | The relay repeats the read at send time; the ledger holds one reservation per slot |
| 8 | major | Reads that fail are not covered | Actionable | A failed read is outage-class; the heartbeat treats it as unknown, never as "nothing to do" |
| 9 | major | Not every 4xx is a business refusal | Actionable | A classification table per service: outage-class, our fault, business refusal |
| 10 | major | Assumes every tool honours keys | Actionable | C15: each tool's key semantics checked on its practice copy before relying on them |
| 11 | major | The gate path cannot fix a refusal pattern in the week | Actionable | Claim removed; repeated refusals go to the owner, whose rules apply at once |
| 12 | major | The 3-counterparty signature fires falsely and has no budget | Actionable | At most one refusal-driven cycle per (service, operation, code) per day, on the improvement budget |
| 13 | major | Owner edits and refusal-found rules have no live path | Actionable | Refusal-found rules go to the owner; owner edits are C15's approval handling |
| 14 | major | A price change seen only through refusals | Actionable | Goes to the owner; refused attempts are disclosed, not called free |
| 15 | major | Section 6.3's run notes are a board without guards | Actionable | Run notes stay within one thread; the paper is corrected |
| 16 | major | Duplicate and reordered webhooks get no rule | Actionable | C15: status updates apply only if newer; inbound de-duplicated by the platform's event id |
| 17 | major | The email clause switches on seeing a key, not on testing it | Actionable | C15's per-tool check; without keys, at most once and a read to reconcile |
| 18 | minor | Rule 3 unenforced; refusals not counted towards stop-and-ask | Actionable | Refusals count towards the thread's stop-and-ask limit |
| 19 | minor | "Blocks the goal" undefined; expiry floods the owner | Actionable | Defined; one notice per outage per service |
| 20 | minor | Citations | Actionable | Corrected |
| 21 | minor | Mock tests missing | Actionable | Added |
| 22 | minor | Not cheaper; waits on the tool list | Trade-off | Estimate stated; the tables wait for `tools/list` |
