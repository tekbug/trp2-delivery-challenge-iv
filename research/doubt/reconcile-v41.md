# Reconcile: doubt cycle 2 on the live-adaptation ladder

The reviewer read the contract, [artifact-v4.1-ladder.md](artifact-v4.1-ladder.md), section 6 of the synthesis, the three live-learning
notes, Week 2's router policy and the brief's text copy, and nothing else in this folder. Findings with failure scenarios:
[review-v41-findings.md](review-v41-findings.md). Its arithmetic checks found every number the draft computed correct.

Counts: 35 findings (3 critical, 23 major, 9 minor). 31 actionable, 4 actionable with a trade-off left, 0 noise, 0 contract misreads.
Cross-model review: still deferred by the owner's decision U6.

**What the two cycles say together.** 66 findings, 5 critical, and the second cycle found as many as the first. Patching was not
converging: each mechanism that acted on live traffic (intercepting requests, attributing faults, a new idempotency rule) touched the wall
or exactly-once sending and created new failure paths. So v4.2 removes those mechanisms rather than fixing them: the refusal board is
advice that never intercepts, rollback compares the new release with the previous one over equal turns instead of attributing single
faults, v3's idempotency keys stay, and code releases stay between runs. The answers below point to
[artifact-v4.2-ladder.md](artifact-v4.2-ladder.md).

| # | Sev. | Finding, in short | Class | Answer in v4.2 |
| --- | --- | --- | --- | --- |
| 1 | crit | The owner's price change and opt-out races count as release faults | Actionable | Not counted: refusals because owner data changed between proposal and check, and relay races |
| 2 | crit | Purpose keys block normal replies or protect nothing | Actionable | Purpose keys removed; v3's keys stay; condemned moves use the ledger's applied-delta marks |
| 3 | crit | The likely build is the boundary-only system plus memory | Actionable | Every rung is now small enough to build on v3's tier 1; the build list is concrete |
| 4 | major | "No release change inside an order" broken three ways | Actionable | One open order per thread; the ordering turn's stamp becomes the order's; U9 named as the one exception |
| 5 | major | Changes for a second order are read against the first | Actionable | A second order opens its own thread and the customer is told |
| 6 | major | "Nothing changes inside a turn" contradicted | Actionable | Limit restated: the release does not change; owner data and resting models are read per call by design |
| 7 | major | A shared-code crash condemns release after release | Actionable | Crashes under data releases are code faults: the turn pauses and goes to the fix lane |
| 8 | major | Zero tolerance makes the least-exposed release the target | Actionable | Zero tolerance removed; comparison over 20 turns against the previous release; target is the replaced release |
| 9 | major | v3's end-state tripwire dropped silently | Actionable | Restored in the comparison; changed v3 rules listed |
| 10 | major | One crash per order never condemns; a condemned release's outbox still sends | Actionable, trade-off left | Crashes pause the turn and alert; outboxed effects were wall-checked and go out, stated |
| 11 | major | Older releases reading newer state; re-plans re-send old deltas | Actionable | Data releases share code and schema; change orders use unapplied deltas only |
| 12 | major | The single injected reply is below the trigger; free-mail addresses steer cycles | Actionable | Any wall refusal of an injected instruction triggers a cycle; signatures use reader fields, never quoted text |
| 13 | major | An outsider provokes an unbacked claim that condemns the release | Actionable | Single blocks no longer roll back; only a margin over the previous release does |
| 14 | major | Rung 2 learning unspecified; stale facts refuse requests; free-mail facts recur | Actionable | Rung 2 is a board that never intercepts, with expiry by turns |
| 15 | major | Predicted refusals stand as evidence; WALL-E is offline | Actionable | The board is never evidence and never intercepts; the WALL-E citation is dropped |
| 16 | major | Rung 2's place in the check order is unstated | Actionable | It has none: it is data in the planner's context |
| 17 | major | Rung 2 facts fed to the mock mirror a client into later builds | Actionable | The board stays inside the run |
| 18 | major | The brief already has a per-person scope | Actionable | Memory is the brief's "each prospect and person" scope |
| 19 | major | Superseding still relies on a model; sets and races | Actionable, trade-off left | Closed fields, sets, event-time ordering; the reader still picks the field, stated |
| 20 | major | Memory writes unauthenticated; free-text facts carry injections | Actionable | Written only from messages passing the sender check; no free-text field |
| 21 | major | Prospects get a new release at 100% at once; 10 turns never test orders | Actionable, trade-off left | Stated: the gate is offline and the wall holds; the 20-turn comparison counts end states including orders |
| 22 | major | Wall-clock rules in a compressed market | Actionable | All counts in turns; "a day" removed |
| 23 | major | Code at "a restart with no order open" may never come | Actionable | Code releases between runs, quoting v3 correctly; skills carry no scripts |
| 24 | major | A shared account couples owners with gate cycles | Actionable | Separate model keys and budgets for serving and improvement |
| 25 | major | Failover contradicts Week 2's never-weaker rule; reader outage | Actionable | Week 2's rule kept as is; the wall's models wait, a deliberate safe stop |
| 26 | major | Re-plans spend the $2; cycle cost per day | Actionable | Improvement has its own budget; per-order re-plans stay inside $2 |
| 27 | minor | Graded week: sealed pool skipped, "2 a day" at midnight, long fix-only window | Actionable, trade-off left | 2 in any 24 hours of market time; the sealed pool runs once before the run, stated |
| 28 | minor | The ledger tripwire blames the operator for delivery faults | Actionable | Folded into the comparison of correct end states against the previous release |
| 29 | minor | Heartbeat during an approval wait; board refuses approved effects | Actionable | The board never refuses; heartbeats follow v3's waiting state |
| 30 | minor | Under the freeze, live behaviour still changes | Actionable | The freeze is defined as stopping learning; the rest is listed |
| 31 | minor | Rung 2 attribution gaps | Actionable | No attribution needed; entries expire |
| 32 | minor | The gate never evaluates the serving configuration | Actionable | The gate runs with the board on; memory and resting stay outside, stated |
| 33 | minor | "Refused" logging biases evaluation; probability-1 logging wastes time | Actionable | Removed; the release id in the episode record is enough |
| 34 | minor | Citation errors | Actionable | Fixed or removed |
| 35 | minor | A planted fault conflicts with the no-planted-bugs habit | Actionable | The test feeds a release built to break a rule as input; no bug in our code |
