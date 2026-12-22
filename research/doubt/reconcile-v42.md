# Reconcile: doubt cycle 3 on the live-adaptation ladder (the last cycle)

The reviewer read the contract, the brief's text copy, [artifact-v4.2-ladder.md](artifact-v4.2-ladder.md), section 6 of the synthesis,
the three live-learning notes and Week 2's router, and nothing else in this folder. Findings with failure scenarios:
[review-v42-findings.md](review-v42-findings.md). Its rollback probabilities are exact computations from a no-cost script in the session
scratchpad. Finding 3 was checked against the code: Week 2's `awake()` (`delivery-challenge-iii/router/src/index.ts` lines 96 to 97)
keeps a resting model in use when no model at least as strong is awake, so v4.2's "the call waits" was wrong.

Counts: 37 findings (3 critical, 23 major, 11 minor). 27 actionable, 2 actionable with a trade-off left, 8 open (no fix on paper), 0 noise,
0 contract misreads. Cross-model review: deferred by the owner's decision U6.

## What three cycles say

| Cycle | Draft | Findings | Critical |
| --- | --- | --- | --- |
| 1 | v4 | 31 | 2 |
| 2 | v4.1 | 35 | 3 |
| 3 | v4.2 (lean) | 37 | 3 |

The count did not fall when the draft was cut down. The skill's rule is to stop after three cycles and take this to the owner, not to grind
a fourth alone. Two readings:

1. **Live rollback cannot be settled on paper at our traffic.** Every cycle broke it a different way. Cycle 1: outsiders could force it.
   Cycle 2: zero tolerance picks the least-exposed release. Cycle 3: comparing 20 turns rolls back an identical release 24 to 51% of the
   time, and catches a tripled block rate 9% of the time. Any rule that counts traffic fails both ways at tens of turns.
2. **The ladder is too big to review as one document.** It bundles five decisions: rollback, person memory, the refusal board, stamps
   and condemned moves, and Week 2's rest rule. Each cycle's findings spread across all five.

What no cycle broke: stamping work with its release and dispatching by the stamp; customer orders keeping their release; the gate offline
before traffic; the wall unchanged; memory typed, per person, and never an argument to an effect; code releases between runs.

## Classification

| # | Sev. | Finding, in short | Class | Direction |
| --- | --- | --- | --- | --- |
| 1 | crit | Rollback skips prospect-sourced blocks and catches 12 to 35% of counted attempts | Open | Paired replay (below) |
| 2 | crit | A data release that crashes stalls every new turn | Open | Paired replay of the crashing turn; pause only that thread |
| 3 | crit | Week 2's rest rule misquoted; the reader can halt inbound mail | Actionable | Quote `awake()` as it is: a resting model is still used when no equal is awake |
| 4 | major | The 20-turn rule fires falsely and misses large regressions | Open | Paired replay |
| 5 | major | Correct end states are not visible live | Open | Paired replay uses the wall's own decisions, not end states |
| 6 | major | Before/after is not like with like | Open | Paired replay is like with like by construction |
| 7 | major | Windows close with no evidence; a do-nothing release passes | Open | Paired replay; the offline gate scores end states |
| 8 | major | Nothing watches a release after turn 20 | Open | Paired replay runs on every hard-rule attempt and crash, at any age |
| 9 | major | Condemned moves can send a change order twice | Actionable | v3's one change order in flight per order: a pending one blocks the next until its outcome is known |
| 10 | major | Half-done orders, interrupted turns, later approvals and outboxed drafts on a moved order | Actionable | Outbox items drafted by the condemned release are re-checked by the wall and re-approved where they needed approval |
| 11 | major | "Company" and "role" are free text | Actionable | Company from the verified contact record; role from a fixed list |
| 12 | major | A sender check is not content validation; outcome filtering skipped | Actionable, trade-off left | Fields are stated facts, not experience, so no outcome to filter by; stated |
| 13 | major | Opt-out kept in two places | Actionable | Only the wall's opt-out list; memory never holds it; forget never lifts it |
| 14 | major | Closed fields cannot hold "what they said, what they asked for" | Actionable | Those live in the thread's history and ledger, which are the brief's per-person scope too |
| 15 | major | The board leaks request values across threads | Actionable | Only service, operation, categorical values (day of week, size band) and code; never bodies or recipients |
| 16 | major | A short outage becomes a 50-turn blackout | Actionable | Only business refusals (4xx), never outages (5xx); an entry needs two different threads |
| 17 | major | "Not exported to the mock" contradicts `twin.real` | Actionable | `twin.real` keeps shapes and timings, never values; the board's values stay in the run |
| 18 | major | Resting runs release-model pairs never tested; the cap stops orders mid-build | Actionable | The gate's forced-failover slice per listed model; reaching the cap asks the owner instead of stopping |
| 19 | major | Adaptive retries, timeouts and pacing have no mechanism | Actionable | Removed from the rung; fixed values from v3 |
| 20 | major | The owner's limits reworded without telling the owner; rung 4 wording | Actionable | Put to the owner; "the release id is enough" removed |
| 21 | major | Per owner spans products, against clause 5 | Actionable | Scope per owner and product |
| 22 | major | The graded-week cap in market hours of unknown length | Actionable | At most 4 promotions in the graded run |
| 23 | major | The owner-data exclusion cannot be classified in v3's check order | Open | Paired replay against the current owner data |
| 24 | major | Two people-days is not credible | Actionable, trade-off left | What ships if tier 2 slips: stamps, memory and the rest rule only |
| 25 | major | One person can face two releases at once | Actionable | A person's turns use the stamp of their open order, if any |
| 26 | major | A rule learned mid-run from the owner's people has no live path | Actionable | It goes to the owner for approval and then becomes owner data |
| 27 | minor | Content-hash ids make lineage ambiguous | Actionable | Releases get a sequence number besides the hash |
| 28 | minor | Seconds and market hours appear despite "turns only" | Actionable | Rest times stay in seconds as in Week 2, stated; caps per run |
| 29 | minor | Forget can revive replaced values and cannot reach hidden variants | Actionable | Forget tombstones the whole field history; variants hold no personal data (v3) |
| 30 | minor | Memory writes not idempotent; future event times | Actionable | Keyed by inbound event id; time is when the inbox received it |
| 31 | minor | Prospects control when cycles start and drain the budget | Actionable | Budget per day and per counterparty; the reader's injection flag is the detector |
| 32 | minor | Several mock tests cannot fail | Actionable | Each test gets a control that must fail |
| 33 | minor | Terms undefined | Actionable | A terms section |
| 34 | minor | Kill switch misstated; freeze still moves orders | Actionable | Opt-out additions continue under the kill switch, as in v3 |
| 35 | minor | Rung 0 notes can carry prospect text | Actionable | Notes from typed fields only |
| 36 | minor | "Tell the customer where to send changes" is a new template | Actionable | The owner approves it once |
| 37 | minor | Person memory not keyed by owner | Actionable | Keyed by owner and person |

## The open direction: paired replay (not yet reviewed)

When a live release makes a hard-rule attempt or crashes, re-run that exact turn's inputs on the previous release in the mock, three
times, with no effects and with the owner data of that moment. If the previous release does not do the same, the new release caused it:
roll back, and move its orders (U9). If it does the same, it is not a regression: the thread pauses, and the case goes to the fix lane.
This compares like with like on the one input that matters, needs no traffic statistics, an outsider who provokes both releases gains
nothing, and it watches every release at every age. It is our proposal, not from a source, and it needs its own review and a no-cost
simulation before it stands.
