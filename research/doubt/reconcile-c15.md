# Reconcile: doubt review of C15 version 1, the life of an effect

Reviewer input: the contract, the brief's text copy, [c15-effect-lifecycle.md](c15-effect-lifecycle.md), section 6 of the synthesis,
two evidence notes, and `reconcile-v41.md` finding 2. Findings: [review-c15-findings.md](review-c15-findings.md); simulation
`review-c15-sim_c15.py`, output `review-c15-sim_c15_output.txt` (scenarios S1 to S10).

Counts: 27 findings (4 critical, 16 major, 7 minor). All valid; 0 noise, 0 contract misreads. Cross-model review deferred (U6).

**The core finding.** Keying every effect on its trigger makes it exactly once per trigger, not per business act: a resend under a new
id, a timer racing a reply, or a pilot planned on both the prospect's "yes" and the owner's approval each make a second effect
(finding 1). Our own Week 2 run met exactly this in the real Sim Hours: "At the end, earlier requests come again under new ids ...
`request_id` alone does not stop a second refund. Key every money action on the ticket, line and action"
(`delivery-challenge-iii/research/factory-contract.md`). Raising the attempt after a read (finding 2) repeats the mistake the durability
note warns against: a read taken while a slow call runs leads to a second effect.

**What that points to.** Two kinds of effect, keyed differently, which is what Week 2's working code did:
- **Business acts** (a pilot order, a change order, a booking, a pipeline stage change, an approval request for a price or discount):
  keyed on the business object and the action (prospect, order, slot, stage), never on the trigger or the attempt, so any number of
  triggers make one act. The pilot's `order_id` comes from that key, as section 6.1 had it (finding 13).
- **Conversational messages:** one per trigger, since two messages deserve two answers, with triggers de-duplicated by the platform's
  event id and by sender and normalised content, as Week 2 deduplicated "on the event as well as the request".
- Each step is recorded, and a crash resumes from the step that failed (Week 2: "Record each step, then resume from the step that
  failed").

Week 2's product base already implements this pattern (`delivery-challenge-iii/harness/base/store.py`): deliveries keyed by request
id; actions keyed by an action key, where the same key with different arguments is refused (`begin_action`, `ActionConflictError`); a
new delivery checked against finished ones of the same kind and content (`finished_like`); and each action recorded as begun, done or
failed. Its relay de-duplicates items offered again (`tests/test_relay.py`, "an item offered again is done once"). A third paper version
of C15 would redesign working code; porting that store and testing it on the mock is cheaper and can fail.

| # | Sev. | Finding, in short | Class |
| --- | --- | --- | --- |
| 1 | crit | Exactly once per trigger, not per business act | Actionable: business acts keyed on their object |
| 2 | crit | Attempt raised after a read gives a second effect | Actionable: business keys never carry an attempt |
| 3 | crit | "Unknown, held" without a read mutes a person for the week | Actionable: held intents block only their own act, with an expiry and the owner told |
| 4 | crit | One unknown approval request blocks every approval | Actionable: the recipient block excludes the owner's queue |
| 5 | major | No recovery from "sending" after a crash; concurrent retries | Actionable: resume from the recorded step; one retry worker per intent |
| 6 | major | "Not run" terminal yet attempt 2 expected; redrafts | Actionable |
| 7 | major | A refused retry is not proof the first did not run | Actionable: settle by read, not by refusal |
| 8 | major | A relay re-check refusing a first send is undefined | Actionable |
| 9 | major | Kill switch contradictions; `stop` has no resume | Actionable; resume waits for spec 91 |
| 10 | major | Approval edits, stale requests, two decisions | Actionable |
| 11 | major | The key check needs a practice copy that may not exist | Interface: settle once the operator world is readable |
| 12 | major | No run id in the identity | Actionable |
| 13 | major | `order_id` derivation dropped | Actionable: restored |
| 14 | major | A late retry overwrites newer pipeline state | Actionable: state updates carry the version they expect |
| 15 | major | Drafts in the personal store break the outbox transaction | Actionable |
| 16 | major | Tool answers bypass the reader; unclassified answers | Actionable (C12's schema) |
| 17 | major | Retries never end; wall-clock backoff; expiry dropped | Actionable |
| 18 | major | "Treated as sent" lets the system claim what it cannot show | Actionable: never claimed to the customer |
| 19 | major | The "tell" of act-and-tell is not an effect | Actionable |
| 20 | major | Estimate not credible before the tool list | Trade-off |
| 21 to 27 | minor | Definitions, ledger-version scope, inbox keys, edits against the price rule, citation, key format, tests | Actionable |
