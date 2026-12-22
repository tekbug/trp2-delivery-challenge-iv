# ARTIFACT C14 v2: moving open work when the operator rolls a release back

Status: second draft for review, 22 December 2026. Version 1 ([c14-rollback-moves.md](c14-rollback-moves.md)) withdrew drafts lazily,
which raced the relay, and reused keys that collided ([reconcile-c14.md](reconcile-c14.md)). It decides the "moving orders on a
rollback" row of the architecture paper ([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) section 6.10) and DESIGN
choice C14. Effects, their states, keys and approvals are C15 ([c15-effect-lifecycle.md](c15-effect-lifecycle.md)); this relies on it.

## Terms

- **Owner:** the market's business owner (approvals, prices, rules). **Operator:** our user, who runs the system and holds the kill
  switch, the freeze and the rollback command. Sim Hours' `stop` is the kill switch (operator contract, spec 91).
- **R:** the release rolled back. **T:** the release that takes R's open work.
- **Turn, step:** a turn handles one trigger and is made of steps; a step ends at a model call or an effect. A turn keeps its stamp.
- Releases within a run are data releases on one code commit and one store schema (section 6.10, settled).

## Facts it starts from

- Nothing rolls back automatically; the operator's command returns the label and moves open orders, with ledger and memory unchanged
  (U9, U13). Owner data is never part of a release and applies at once (U11).
- Temporal pins long work and moves it only at a declared boundary
  ([../live-continuous-delivery.md](../live-continuous-delivery.md), Upgrade on Continue-as-New).
- Open orders are few: a product's registry entry sets its capacity, for example "one pilot at a time" in the brief's example.

## The command

- From the operator only. It names R, any release of this run with open work or the champion label, and may name T. By default T is the
  most recent release of this run before R that has not been rolled back. If no such release exists, the command is refused, and the
  operator has the freeze and the kill switch.
- **One transaction**, allowed under the kill switch and the freeze because it is an operator command:
  - the champion label moves to T if R holds it, by compare-and-set, and promotions write the label by compare-and-set too, so a
    promotion that read R as champion fails;
  - R's content hash is barred from promotion until the operator lifts the bar; a challenger whose gate run compared it with R re-runs
    against T; any new release, a rebundle of R included, passes the gate against T as usual;
  - every intent drafted under R in state planned, drafted or awaiting approval is withdrawn by compare-and-set against the relay (C15
    rule 4), in prospect threads and order threads alike, unless another intent of the same turn has already reached sending, in which
    case the whole turn's intents are kept, so one turn's effects stay together;
  - each withdrawn intent becomes a redo item on its thread (slot, trigger, reason), and each thread with a redo item gets a turn at
    once, by a timer, so no thread waits for an outside event;
  - a promise in the ledger that was to travel with a withdrawn intent is withdrawn with it; it never reached the customer;
  - the command, the move list and the withdrawals are trace events of the operator.
- The rollback is not a promotion and does not count towards the graded week's cap (U4). The earlier rule "only fix-lane releases after a
  rollback" is removed: the fix lane needs the champion to fail, and the restored release does not, so it would stop every promotion
  ([reconcile-c11v2.md](reconcile-c11v2.md) finding 4).

## What moves, and when

- **Turns in progress on R** stop after their current step. Their remaining work starts as a new turn on T from the ledger. Turns paused
  by the kill switch and retries after a crash resume on T. Intents R had already taken to sending, sent or unknown, or that the owner
  had approved, are kept and finish under C15.
- **Orders stamped R** are restamped T in the command's transaction; a new order created afterwards reads the label at creation. People
  with an open order on R follow it; a person with another open order on a release other than R follows that one in their other threads.
- **T resumes from the ledger's typed state only**: the order's items, deltas and their states, and C15's intents. R's plan, scratch and
  any skill or recipe names it held are discarded.
- **Chained rollbacks:** each restamp resolves its target at that moment, along the chain to the newest release before it that is not
  rolled back.

## Change orders

One is in flight per order (v3). Deltas batched into a change order keep that mark while it is unknown or sent. A change order that
settles as not run returns its deltas to pending with the next attempt number, so the next batch has a new key (C15 rule 2). T batches
only pending deltas.

## Late approvals

An owner decision on a withdrawn intent follows C15 rule 8: it applies to the redo if the content is the same; otherwise the redo asks
again and shows the earlier decision; an edit becomes the redo's draft. An approved intent not yet sent is kept at the command, since
the owner approved that exact content.

## How the mock tests it (when running is allowed)

The mock counts effects by key, so a duplicate shows.

- A change order in flight at the command: one reaches the delivery service.
- A draft awaiting approval at the command, then the owner approves it: the redo uses that approval if identical, else asks once more;
  nothing goes out twice.
- A relay taking an intent at the same moment as the command: exactly one of "sent" or "withdrawn".
- A prospect's first-touch email awaiting approval under R: withdrawn; T redrafts or records why not.
- Chained rollback R2 then R1: orders land on the newest release before R1 that is not rolled back.
- A promotion in flight during the command: it fails its compare-and-set and re-runs against T.
- An order with no outside event after the command: it gets a turn by the timer.

## Build

A transaction over labels, intents and stamps, a redo item, and a timer. Our estimate: half a day beyond C15. The command may never be
used in the market week; it exists so the operator can undo a release the gate passed.
