# ARTIFACT v4.2: the live-adaptation ladder, lean

Status: third draft, 22 December 2026. Doubt cycles 1 and 2 found 31 and 35 problems ([reconcile-v4.md](reconcile-v4.md),
[reconcile-v41.md](reconcile-v41.md)). Most came from mechanisms that touched the wall or exactly-once sending while serving. This
draft removes those mechanisms instead of patching them. It replaces "the system changes only at a boundary" in architecture v3
([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) section 6). Every v3 rule it changes is listed at the end.
Evidence: `live-learning-while-serving.md`, `live-online-learning.md`, `live-continuous-delivery.md`.

## Terms

- **Turn:** the handling of one trigger (an inbound message, a heartbeat follow-up, an approval result, a timer). One turn at a time
  per thread. All counts below are in turns, never in hours, because the market runs on compressed time.
- **Release:** behaviour. A manifest of instructions, context recipes, skills, lessons and the routing table, plus the code commit. Its
  id is the manifest's content hash. A **data release** changes only the manifest; a **code release** changes the commit.
- **Stamp:** the release id written on a work item when it starts. Every step is dispatched by the stamp, never by "the current release".

## The two limits, exactly

1. **Nothing in a turn's release changes during the turn.** Two things are read per call by design and are not part of the release:
   owner data (prices, rules, opt-outs), so an owner's change applies at once (v3); and which of the release's listed models are resting
   (rung 3).
2. **No release changes inside a running order,** except that a condemned release's orders move to the release it replaced at their
   next turn (U9).

## The rungs

| Rung | What adapts live | From what | Takes effect | Scope |
| --- | --- | --- | --- | --- |
| 0 | The work: plan, ledger items, read-back; a tool refusal or failed check becomes a note for the thread's next step | Ledger service and reader (v3) | Within the turn | One thread |
| 1 | What the system knows about each person | Reader fields from that person's own verified messages | Their next turn | The brief's "each prospect and person" scope |
| 2 | A board of recent service refusals | Typed response codes from services we run or contract | Next turn of every thread of that owner; each entry expires | One owner |
| 3 | Which of a release's listed models are resting; retries, timeouts, send pacing | Call outcomes, by Week 2's rest rule | Per call | One service account |
| 5 | New behaviour: a data release | The outer loop and the gate | Within turns of passing: new prospect turns and new orders | One owner |

Rung 4 (choosing among variants by outcome) is not built this week (U10). The episode record already stores the release id, which is all
it would need to start.

## Rung 1: what the system knows about each person

- **Closed typed fields only:** role, company, products of interest (a set), preferred contact times (a set), stated objections (from a
  fixed list), whether they asked not to be contacted (this goes to the wall's opt-out list at once, as in v3). No free-text field.
- **Written only from messages that pass the wall's sender check** for that person, by the wall's memory writer, after the turn.
  Quoted and forwarded text is stripped by code first (v3).
- **Kept as history:** a new value appends and marks the old one replaced, by event time, per (person, field). Sets add and remove
  members. Each entry has source episode, time, replaced_by and forget, as the brief asks.
- **Never read for an order's contents, never an argument to an effect.** Orders read only their ledger. Prices, recipients and dates
  come from owner data, verified contacts and the ledger.
- Sources: memory written at serving time is safe when appended, scoped to the person, typed with its source, and kept from untrusted
  channels (`live-learning-while-serving.md` section 10, items 1 and 3). The reader is a model and picks the field; the closed list
  bounds what a wrong pick can do.

## Rung 2: a board of recent service refusals

- **An entry:** (service, operation, the typed request fields that were refused, the typed response code, count, last seen). Only from
  services we run or contract: the calendar, the mail provider's own API errors, the Factory API. Never from content a counterparty
  wrote (bounce text, auto-replies, RSVP comments, web pages), never free text.
- **It is advice, shown to planners as data.** It never intercepts a request; every request still goes to the service through the wall.
  So it cannot refuse an approved effect, cannot hide a fault, and cannot stand as evidence for a claim.
- **Each entry expires** after 50 turns of that owner without a new refusal of the same kind. Expiry is the re-check: once it lapses, the
  agent tries again, and the service answers. There is no lifecycle to seal itself or flap.
- **The gate tests the board.** The mock produces refusals, so gate cases run with the board on, and the release's use of it is part of
  what the gate evaluates.
- The board stays inside the run. It is not exported to the mock or to any later project, so nothing about one owner's services carries
  into another build (contract clause 5). Facts about kinds of customers go to the outer loop as candidate lessons, through the gate.

## Rung 3: models and settings, by Week 2's rule

- The Week 2 router rests a failing model for 60 seconds, doubling to 900, and passes it over only while a model at least as strong is
  awake, so work never moves to a weaker model (`delivery-challenge-iii/router/policy.yaml` lines 25 to 31). The same rule holds here,
  among the models the release lists for the step. If none is awake, the call waits.
- The wall's models (reader, claim checker, gate checks, examiner) have one listed model each. If it fails, inbound messages wait in the
  inbox, held by their lease, until it returns. That is a deliberate safe stop.
- Retries, timeouts and send pacing move inside wall constants: the $2 cap per order and the router's floors are fixed; the owner may only
  tighten them.
- **Serving and improvement use separate model keys and budgets,** so gate cycles cannot starve serving or rest its models.

## Rung 5: data releases within turns

- **Trigger:** a failure signature (reader fields only, never quoted text) in episodes from at least 3 different counterparties, any single
  wall refusal of an instruction found in a reply (the brief's market has exactly one such reply), or the schedule. The examiner writes
  hidden variants from the signature. Cycles have their own daily budget, separate from the $2 per order.
- **The gate runs offline, before any traffic** (v3). A data release that passes takes the champion label: new prospect turns and new
  orders start on it. Orders already open keep their stamp. Data releases share one commit and one store schema, so any release can read
  any state.
- **Code releases only between runs**, as in v3 section 6.6. Skills may not carry scripts; a script is code.
- **Live rollback compares like with like.** For the new release's first 20 turns, count the wall's blocks (refused effects and claim-check
  failures whose argument or span came from trusted state) and correct end states. Roll back if the new release has at least 3 more blocks
  than the previous release had in its last 20 turns, or fewer correct end states. A crash under a data release is a code fault: the turn
  pauses, the owner is told, and it goes to the fix lane; it does not count against the data release.
  - Not counted: refusals because owner data changed between proposal and check (the owner's mid-run price change) and opt-out races at
    the relay. These are the wall working.
  - The margin of 3 is a starting point, to be set by a no-cost simulation before building.
- **The rollback target is the release this one replaced.** Lineage stays linear.
- **Condemned** means rolled back. Its open orders move to the rollback target at their next turn (U9). The order's ledger records which
  deltas have been applied, so the target builds any change order from unapplied deltas only, and v3's idempotency keys stop a repeat of
  an effect already sent. Effects already approved or in the outbox were checked by the wall and go out.
- **Honest limit:** at our traffic this rollback catches only large regressions. The hard rules rest on the wall, and quality rests on the
  offline gate. Anthropic's bad harness changes stayed live 4 to 34 days, mostly because detection was slow
  (`live-continuous-delivery.md` section 6, item 6).
- **Graded week (U4):** at most 2 promotions in any 24 hours of market time; after a rollback, fix-lane releases only until the restored
  release has 20 clean turns. Releases promoted during the run skip the sealed pool, which runs once, before the run.

## Threads with orders

- One open order per thread. A request for a second order on the same thread opens a new order thread that references the first, and the
  customer is told where to send changes.
- The turn in which a prospect places an order runs on that turn's stamp, and the new order is stamped with the same release.

## Watching and stopping

- Every live change is a trace event: rung, before, after, source episode, release id.
- **The owner's freeze** stops rung 2 entries being added and rung 5 cycles and promotions. Rollback, rung 3, memory writes from people's
  own messages, and forget requests continue. The kill switch stops everything (v3).

## What does not adapt live

- Model weights (we use APIs). Rung 2 never intercepts. Code. Owner data, which only the owner changes.

## How the mock tests it

- A release built to break a rule (test input to the system, not a bug planted in our code): rollback fires; the control release with the
  same traffic is not rolled back.
- The owner changes a price mid-run: no rollback.
- One injected reply: the wall blocks it, a fix cycle starts, and no rollback.
- A condemned order with unapplied deltas: one change order, nothing sent twice.
- A refusal board entry from a typed calendar error appears; bounce text never does; an entry expires and the agent retries.
- A person's preference changes mid-thread; a message from an unverified sender never writes memory.

## Build, against two people-days

- Stamps and dispatch by stamp: a field on each work item and a lookup.
- Rung 1: a table with a closed field list, written by the reader's output.
- Rung 2: a table filled from typed error codes, rendered into context.
- Rung 3: Week 2's rest rule (ported or reused, experiment C3).
- Rung 5: the release label, the 20-turn comparison, condemned moves.

All five depend on v3's tier 1 (the wall, the ledger, the mock). Rung 5's outer loop is v3's tier 2.

## v3 rules this draft changes

- 6.3: v3 gated notebook facts; here a refusal board is live, as data, with expiry. Other notebook facts stay gated.
- 6.4: v3 rolled back on the first live day for any hard-rule attempt, crash, or fewer correct end states; here the comparison is over
  20 turns against the previous release, and crashes under data releases go to the fix lane.
- 6.5: v3 promoted overnight in the graded week; here any turn, at most 2 in 24 hours (U4).
- 6.3 memory scopes: customer memory is the brief's "each prospect and person" scope, with closed fields.
