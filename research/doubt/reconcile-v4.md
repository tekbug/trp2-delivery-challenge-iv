# Reconcile: doubt cycle 1 on the live-adaptation ladder

The reviewer read the contract, [artifact-v4-ladder.md](artifact-v4-ladder.md), section 6 of the synthesis and the three live-learning
notes, and nothing else in this folder. Its findings, with failure scenarios: [review-v4-findings.md](review-v4-findings.md). Its
numbers were checked with a standard-library script in the session scratchpad. Each finding was re-read against the draft before it was
classified. The answers are in [artifact-v4.1-ladder.md](artifact-v4.1-ladder.md).

Counts: 31 findings (2 critical, 16 major, 13 minor). 28 actionable, 3 actionable with a trade-off left, 0 noise, 0 contract misreads.
Cross-model review: skipped for now by the owner's decision U6 (Gemini reviews later).

| # | Sev. | Finding, in short | Class | Answer in v4.1 |
| --- | --- | --- | --- | --- |
| 1 | crit | Outsiders can trigger rollback and condemnation, moving every pinned order | Actionable, and an owner decision | Zero tolerance counts only release-own faults; outsider-provoked refusals are logged and feed the fix lane. Condemned handling (move or pause) is U9 |
| 2 | crit | Rung-2 facts are shared, ungated and writable by outsiders | Actionable | Facts are typed predicates over typed response codes from services we operate or contract; counterparty text and free text never become facts; independence defined |
| 3 | major | Rung 3 changes a pinned order's model live, even mid-turn | Actionable | Models per step are in the release; a failing model ends the turn, which retries on the release's listed fallback; the gate runs a forced-failover slice; no fallback for wall models |
| 4 | major | v3's change classes said to "stand" but broken | Actionable | Each changed v3 rule is named; facts leave the prompt; code stays at a restart this week; the fact-store version is recorded per episode |
| 5 | major | Rollback flips only a pointer; misattribution; state under a bad release survives; writers' home undefined | Actionable | Writers are wall services; facts resting only on a rolled-back release's observations go back to candidate; zero tolerance at every age |
| 6 | major | The cap of three live releases is broken by the draft's own rungs | Actionable | Data releases have no cap; code releases only at a restart this week; the rollback target stays loaded |
| 7 | major | Challengers break "pass the previous version" and linear lineage | Actionable | Rung 4 off this week; when on, a challenger must pass against the current champion and a new champion clears all challengers |
| 8 | major | Benign trips (environment, checker false positives) starve promotion | Actionable, trade-off left | Provider errors and timeouts are rung 3's; claim-check trips need a second check. Left: at most one release can reach 29 clean cases in the graded run |
| 9 | major | "Confirmed" has no effect; mixed, dependent cases; quality rollback dropped | Actionable | Confirmed is a reported bound, stated as optimistic; watching never stops; an order whose outside state disagrees with its ledger at done is a release-own fault |
| 10 | major | Customer memory reaches orders without the ledger; "only the planter" is false | Actionable | Memory never changes an order; a conflict asks the customer in the order thread; read-out only to a verified contact; quoted and forwarded text never writes memory |
| 11 | major | The fact lifecycle seals itself, flaps, misjudges forgetting, evicts, and can be confirmed by one outage | Actionable | Probes (one in five, at least daily); no rate facts; re-activation needs two confirmations; no prompt cap needed; an outage cannot confirm |
| 12 | major | The freeze also stops safety mechanisms | Actionable | The freeze stops learning only; rollback, condemnation, controllers, retirement, probes, memory writes and forget continue |
| 13 | major | Rung-4 logs carry the biases the note warns about | Actionable | Rung 4 off; rules for later: company as the unit, overridden choices kept as "refused" in evaluation logs |
| 14 | major | Gaps in pinning per episode (approval waits, heartbeat, two quick messages) | Actionable | A turn is the handling of one trigger, one at a time per thread; an approval wait ends the turn; approved effects run as approved |
| 15 | major | Crash loops; condemned migration assumes state fits; re-drafting changes the idempotency key | Actionable, and an owner decision | Two crashes on one order condemn the release; migration resumes from the ledger and the last step checkpoint, scratch discarded; purpose keys block a re-worded repeat |
| 16 | major | Attackers trigger the outer loop and shape the gate pool; gate spend uncapped | Actionable | Trigger needs 3 counterparties; the examiner works from reader fields; cycles capped by budget and at 4 a day; code lane costed at about $28 |
| 17 | major | Parts of the delivery note left out (stamp scope, small first exposure, testing rollback) | Actionable, trade-off left | The model is in the stamp; first exposure counted in cases; rollback tests in the mock list. Left: owner data stays live (v3's decision), unlike the note's rule set in the stamp |
| 18 | major | Not costed against two people-days | Actionable, trade-off left | Three build groups; the second likely misses the graded run, and the draft says so |
| 19 | minor | 1,152 assumes a 50/50 split; wrong section cited | Actionable | Split named, 1,371 at 70/30 added, section 3.4 cited |
| 20 | minor | The Thompson-sampling test cannot decide what it claims | Actionable | It reports a distribution over 5,000 runs at days 2, 7 and 30 |
| 21 | minor | The memory citation overstates the note | Actionable | Which systems keep history and which still overwrite; superseding done by code |
| 22 | minor | Two online-learning citations overstated | Actionable | "Every production result"; the 1.2 to 8.7 figure removed |
| 23 | minor | The 11% sparse-method figure left out | Actionable | Added |
| 24 | minor | Owner limits replace wall constants | Actionable | $2 and router floors are wall constants; the owner may only tighten |
| 25 | minor | The smoke run touches live state | Actionable | Mock services, credentials and stores; left out of counts and rung 2 |
| 26 | minor | Customer memory is a fourth scope | Actionable | Declared as owner scope keyed by contact |
| 27 | minor | No stamp rule for a thread with an order and something else | Actionable | Oldest open order's stamp; a second order opens its own thread |
| 28 | minor | "One owner" ignores shared services | Actionable | Controllers keyed per shared service account; environment errors never roll back |
| 29 | minor | Gate cost understated | Actionable | About $28 a code-lane cycle |
| 30 | minor | Router reuse presupposed and uncited | Actionable | Week 2's rest rule cited (`delivery-challenge-iii/router/policy.yaml` lines 25 to 31); port or reuse left to C3 |
| 31 | minor | 24-hour reward window over a 38-hour holiday run | Actionable | Moot while rung 4 is off; noted |

## Decided by the owner (22 December)

- **U9:** a condemned release's pinned orders move to the last fault-free release at their next turn.
- **U4 again:** in the graded week, promotion at any turn boundary, at most 2 a day, fix-lane only after a rollback.
- **U10:** rung 4 is logging only this week.
