# ARTIFACT C15: the life of an effect

Status: first draft for review, 22 December 2026. C12 and C14 kept failing review on the same undefined thing: how an effect is keyed,
sent, retried, settled and withdrawn ([reconcile-c12.md](reconcile-c12.md), [reconcile-c14.md](reconcile-c14.md)). This artifact
defines it once. It replaces the "Exactly once" bullets of the architecture paper's section 6.1
([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md)), and C12 version 2 and C14 version 2 rely on it.

## Terms

- **Effect:** one call that changes the world: a message, a calendar booking, a pipeline update, an approval request, a pilot order, a
  change order.
- **Trigger:** what starts a turn: an inbound delivery or a status change (by the platform's event id), an owner decision (by its
  request id), or a timer tick (by timer id and due time, persisted before the tick runs).
- **Plan:** the turn's list of effect slots, each a name unique within the turn (reply, invite, pipeline), persisted in the ledger before
  any effect is drafted.
- **Intent:** the wall's record of one effect: intent id, key, release stamp, draft and its content hash, tier, state, attempt.
- **Owner:** the market's business owner, who approves, refuses and changes prices. **Operator:** our user, who runs the system.

## Facts it starts from

- Exactly once exists only inside one transactional store, or when the receiving service honours an idempotency key; the transactional
  outbox writes the decision and the message in one transaction, then a relay sends it
  ([../operator-control-and-durability.md](../operator-control-and-durability.md), section 1 and source OUTBOX).
- In the Factory contract's world every state-changing tool takes an idempotency key and treats a repeat as the same call; a "committed"
  error ran the request and lost the answer; duplicate deliveries keep the same event id; held-back deliveries arrive after later ones.
  The operator world's tools wait for its tool list ([../sim-hours-contracts.md](../sim-hours-contracts.md), 22 December).
- v3 keyed effects on thread, kind, purpose and content hash, so a re-worded draft got a new key. Keys that block any second effect with
  the same purpose were rejected: they block normal replies ([reconcile-v41.md](reconcile-v41.md) finding 2).

## The rules

1. **Identity.** Intent id = (owner, thread, trigger id, slot, generation). Generation is 0, and rises for a redo after a withdrawal
   (C14). A turn retried after a crash resumes from its persisted plan and so reproduces the same intent ids. If it crashed before the
   plan was persisted, no intent exists and it plans afresh.
2. **Key.** The key sent to a service is a hash of (intent id, attempt). It holds no content and no release. The attempt starts at 1 and
   rises only after a definite "not run": a business refusal, a refusal for our own fault (bad parameters, a missing key), or a read
   showing the effect did not happen. It never rises after an outage answer.
3. **Frozen draft.** Once an intent leaves "drafted", its content is frozen. A retry sends the same content under the same key.
4. **States.** planned → drafted → (awaiting approval → approved, or refused) → sending → sent, not run, or unknown; unknown → sent or
   not run. Planned, drafted and awaiting approval may become withdrawn. The relay takes an intent only by compare-and-set from
   "drafted" (tiers act, and act and tell) or "approved" to "sending". Withdrawal is a compare-and-set to "withdrawn" from the three
   earlier states, and fails if the relay took the intent first.
5. **Answers.** The relay classifies each answer by the service's table (C12): success is sent; a business refusal or a refusal for our
   own fault is not run; an outage-class answer (503, 500, 429, a timeout, a conflict on our own key in flight) is unknown.
6. **Unknown.** An unknown intent:
   - is retried with the same key and frozen content, with backoff from 60 seconds doubling to 900 (Week 2's rest numbers), each retry
     passing the relay's re-checks (kill switch, opt-out, owner data, ledger version);
   - is settled by a retry's answer, since a service that ran the first call returns its stored result, or by a read that shows our key
     or the effect's typed fields;
   - until settled, blocks its own intent id, every other message to the same recipient, and every irreversible effect on the thread;
   - becomes "unknown, held" if a re-check refuses the retry: never redrafted, settled only by a read. If the read shows it ran, it is
     recorded as sent, and an old price then goes to the owner (v3); if not, it is not run;
   - is never recorded as failed. If it cannot be settled, the operator is told it may have been sent, and planning treats it as sent.
7. **Tools without keys, or whose keys fail the check in rule 9,** are never retried. An unknown effect on such a tool is settled by a
   read if the service has one; otherwise it stays "unknown, held" and counts as sent. That is at most once, and it is disclosed.
8. **Approvals.** An approval request is an effect with its own intent. The owner's decision is matched by the request's id and applies
   to that intent at once (U11): approved, the relay may take it; refused, the owner's reason goes to the drafter; edited, the edit is
   the draft of a new generation, approved by the edit itself. A decision for a withdrawn intent is recorded; it applies to the redo if
   the redo's content hash is the same, and otherwise the redo asks again and shows the owner the earlier decision. At most one live
   request per (thread, slot).
9. **Checking a tool's keys.** Before the relay relies on a tool's key, the wall checks it on the tool's practice copy, once running is
   allowed: two calls with one key make one effect; the same key with different content is refused or returns the first result; a repeat
   after the longest retry horizon still returns the first result.
10. **Inbound and status order.** Inbound deliveries are de-duplicated by the platform's event id. A status update (an order's status, an
    approval decision) applies only if it is newer than the one held, by the service's own version or time; an older one is recorded and
    ignored.
11. **Kill switch.** The relay stops; intents keep their states; retries resume when it lifts. Opt-out additions continue (v3).
12. **Personal content.** Drafts and answers live in the personal-content store (C13) and are referenced by id, so forgetting a person
    removes their text and leaves keys and states.

## How the mock tests it (when running is allowed)

The mock counts effects by key, so a second key shows as two and each test can fail.

- A committed 503 on a keyed tool: the retry returns the stored result; one effect. An uncommitted 503: the retry runs it; one effect.
- An owner price change between the first call and the retry: the retry is refused; a read settles it; if it ran, the owner is told.
- A crash after the plan is persisted and before sending: the same intent ids; one effect. A crash before: one effect from the new plan.
- A duplicate delivery: one turn. Two reordered status updates: the newer stands.
- A business refusal, then a read showing the state changed: the next attempt has a new key and runs.
- The owner edits a pending approval: the edited draft goes out once.

## Build

The outbox, relay and answer tables are tier 1 work that v3 already needs; this fixes their rules. Our estimate: v3's exactly-once work
plus half a day for the reads that settle unknown effects.
