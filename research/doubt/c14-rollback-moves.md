# ARTIFACT C14: moving open orders when the owner rolls a release back

Status: first draft for review, 22 December 2026. It decides the "moving orders on a rollback" row of the architecture paper
([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) section 6.10) and DESIGN choice C14. Settled already: nothing rolls
back automatically; the owner has a rollback command that returns the champion label to the release before, and open orders move to it
at their next turn, with ledger and memory unchanged (U9, U13). Releases within a run are data releases on one code commit and one
store schema.

## Terms

- **R:** the release the owner rolls back. **T:** the release R replaced, by sequence number.
- **Turn:** the handling of one trigger. A turn keeps the stamp it started with. **Order:** a pilot order and its thread; it is stamped
  when created.
- **Intent:** the wall's record of one effect, written to the outbox in the same transaction as the decision that made it, with its key,
  its draft, and a state: drafted, awaiting approval, sending, sent, unknown, failed, withdrawn
  ([../operator-control-and-durability.md](../operator-control-and-durability.md), recommendation 8; transactional outbox).

## Facts it starts from

- Effects are keyed by thread, effect kind, purpose (ledger items or campaign step) and content hash; a batched change order is keyed on
  its delta events; an intent in state "unknown" blocks the same intent until reconciled; one change order is in flight per order (v3
  section 6.1 and 6.2).
- "Purpose keys" that block any second effect with the same purpose were rejected: they block normal replies
  ([reconcile-v41.md](reconcile-v41.md) finding 2).
- Every state-changing world tool takes an idempotency key and treats a repeat as the same call; deliveries can arrive twice or out of
  order; approvals are decided some virtual minutes after they are requested ([../sim-hours-contracts.md](../sim-hours-contracts.md)).
- Temporal's rule for long work: pin it, and move it only at a declared boundary
  ([../live-continuous-delivery.md](../live-continuous-delivery.md), Upgrade on Continue-as-New).

## The command

- Only through the authenticated owner channel. It names R, which must be the champion. It is idempotent by its command id.
- T must exist in this run and must not have been rolled back itself; otherwise the command is refused and the owner is told why.
- At once: the champion label moves to T, R is barred from promotion by its content hash until the owner lifts the bar, and the move is a
  ledger event (command id, R, T, time). It is not a promotion and does not count towards the graded week's cap (U4).
- It works under the owner's freeze and under the kill switch, since it changes only labels.

## What moves, and when

- **Turns in progress** finish on R (a turn keeps its stamp).
- **Each order stamped R** moves to T at its next turn: the first turn that starts after the command records the move and runs on T.
  People with an open order on R move with it, in all their threads. Prospect turns that start after the command take the new champion,
  T.
- **The order resumes from its ledger** and the checkpoint of its last completed step; R's run scratch is discarded.

## What happens to work R left

| What R left | At the move |
| --- | --- |
| Drafted or awaiting approval, not handed to the relay | Withdrawn. Never sent. T drafts again at the order's next turn if the ledger still needs it |
| An approval that arrives later for a withdrawn intent | Recorded, not acted on; the owner is told it was withdrawn and that T will ask again if needed |
| Sending, sent or unknown | Kept. The relay finishes it with the same key. An unknown intent blocks its intent until a retry with the same key or a read settles it |
| A change order submitted, outcome unknown | Kept. No new change order for that order until `order_status` settles it (one in flight) |
| Deltas batched into a change order R submitted | Stay marked with that change order. T builds the next change order only from deltas still pending, so no delta is sent twice |
| Deltas pending, not yet batched | T batches them. The key comes from their delta event ids, not from the release |
| Ledger items, promises, memory | Unchanged (U9). A promise R made and sent stands, and T must keep it |

## Re-worded effects after a retry

A turn that crashed is retried on its own stamp. Before drafting, the retried turn looks up intents already written for its trigger,
keyed (thread, effect kind, triggering event id). If one exists, it reuses that draft and its key instead of drafting again. So a
re-worded duplicate cannot come from a retry, under R or after a move to T. This key names the trigger, not the purpose, so a new
inbound message is a new trigger and normal replies are never blocked. A heartbeat or timer trigger uses its timer id.

## How the mock tests it (when running is allowed)

- An order with a change order in flight is rolled back: one change order reaches the delivery service. The mock delivery service counts
  change orders by idempotency key, so a second key shows as two and the test can fail.
- R's draft awaiting approval at the move: withdrawn, never sent; the owner's later approval is recorded and not acted on.
- A turn crashes after its email intent reached "sending": the retry reuses the draft; one email.
- A rollback with no T in the run: refused, the owner told.
