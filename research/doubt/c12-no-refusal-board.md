# ARTIFACT C12: no live refusal board; what does its job instead

Status: first draft for review, 22 December 2026. It decides the "refusal board" row of the architecture paper
([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) section 6.10) and DESIGN choice C12. The board was rung 2 of the
live-adaptation ladder: typed refusal codes from our own services, shared live across an owner's threads as advice that expires
([artifact-v4.2-ladder.md](artifact-v4.2-ladder.md), "Rung 2"). Doubt cycle 3 cut it to business refusals only (4xx, never outages),
categorical request values only, and two threads to add an entry ([reconcile-v42.md](reconcile-v42.md) findings 15 to 17).

## What it decides

How the system handles a service that refuses or fails, within a thread and across threads, while serving.

## Facts it starts from

- **How the market's services fail** (Sim Hours fault reference, [../sim-hours-contracts.md](../sim-hours-contracts.md), 22 December):
  error windows answering 503 or 500 (with `committed`, the request ran and the answer was lost), slow windows, an instruction appended to
  a string field of an ok answer, webhooks delivered again under the same id, and webhooks delivered out of order. None is a business
  refusal.
- **Business refusals are ordinary answers** of a service's rules, per call (Week 2's world: `exceeds_remaining`, `out_of_stock`,
  `channel_unknown`, `phase_closed`, `tool_not_allowed`).
- **Every state-changing world tool takes an idempotency key** and treats a repeat as the same call (Factory contract's world). For the
  operator world this waits for its tool list.
- **Rung 0** already turns a tool refusal into a note for the thread's next step (section 6.10's ladder; v3 section 6.2).
- **Data releases** that pass the offline gate serve new turns within turns (section 6.10, settled). A failure signature in episodes from
  at least 3 counterparties starts an improvement cycle (section 6.4).

## The rule

1. **No refusal board.** Nothing learned from one thread's service answers reaches another thread except through the gate.
2. **Read before acting.** Where a service offers a read that an effect depends on (free calendar slots, the pipeline record, an order's
   status, an approval's status), the step reads it in the same turn before proposing the effect. Typed fields of the answer enter the
   context; free-text fields go through the reader, as every untrusted text does.
3. **A business refusal, within a thread.** The typed code, the operation and which typed argument it concerned become a rung 0 note for
   the thread's next step, which re-plans. The same call with the same arguments is not proposed again in that thread unless a read shows
   the state changed. A refusal that blocks the thread's goal goes to the owner with its reason, as a hand-off.
4. **A business refusal, across threads.** The same (service, operation, code) in episodes from at least 3 counterparties is a failure
   signature for the outer loop. The examiner writes hidden variants from it, and a fix (a lesson or a context recipe) goes live within
   turns of passing the gate.
5. **An outage or a slow call** (503, 500, timeout). Never learned. The relay retries the same effect with the same idempotency key, with
   backoff, until the effect's expiry in virtual time; the thread is "waiting on a service", not stalled, and its inbound events stay
   leased. A committed error therefore returns the stored result on retry, and nothing is sent twice. A timed-out call is in state
   "unknown" and blocks its intent until a retry or a read settles it. If the expiry passes, the effect fails, the thread gets a rung 0
   note, and the owner is told.
6. **Email:** if the operator world's mail tool takes an idempotency key, rule 5 applies to it, replacing v3's "never auto-retried, at
   most once". If it does not, v3's rule stands and the gap stays disclosed.

## What it gives up

- One refused call per thread on a rule that a service enforces, until a lesson passes the gate. A refused call costs a turn and sends
  nothing.
- The live speed of a board: across-thread learning waits for a gate cycle (about $16, section 6.9).

## How the mock tests it (when running is allowed)

- A calendar that refuses one weekday: the first thread re-plans after one refusal; after 3 counterparties, a cycle starts; a control run
  with no refusals starts none.
- A committed 503 window on the mail tool: the retry returns the stored result and one message is sent; a control with a new key on retry
  must send two, so the test can fail.
- A 503 window longer than the expiry: the effect fails, the owner is told, and nothing is sent twice.
