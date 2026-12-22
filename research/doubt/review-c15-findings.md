# Adversarial review of C15, the life of an effect (22 December 2026)

Read: `research/doubt/contract.md`, the brief's text copy, `research/doubt/c15-effect-lifecycle.md`, sections 6.1 and 6.2 of
`research/rsi-architecture-synthesis.md`, `research/sim-hours-contracts.md` (read twice, it changed mid-review),
`research/operator-control-and-durability.md`, and `research/doubt/reconcile-v41.md` (to check finding 2). Week 2 evidence read for the
Factory contract: `delivery-challenge-iii/research/factory-contract.md` and `delivery-challenge-iii/harness/door.py`.
Simulation: `sim_c15.py`, output in `sim_c15_output.txt` (same folder). Scenario numbers S1 to S10 refer to that output.

## Critical

1. **Critical. Rule 1 (identity) and rule 10. Breaks brief requirement 7 ("no message is sent twice, no pilot is ordered twice") and
   the rubric row "Exactly once and recovery" (1 = a message or pilot order repeated).** Intent id holds the trigger id, so exactly
   once holds only per trigger, not per business act. Any second trigger for the same need makes a second intent, a second key and
   a second effect. Ways in: (a) Week 2's world re-sent earlier requests "under new ids" at the end, and the lesson written then was
   "request_id alone does not stop a second refund. Key every money action on the ticket, line and action"
   (`delivery-challenge-iii/research/factory-contract.md`); C15 rebuilds exactly that request-id key. S3: a reply re-sent under a new
   event id gives two replies. (b) A follow-up timer tick and the prospect's reply arrive close together: two turns, two messages.
   (c) The heartbeat sees "P needs a nudge" on two ticks while the first nudge is drafted, awaiting approval or sending (only
   "unknown" blocks the recipient): two nudges. (d) Overdue heartbeat ticks after a restart or a kill switch run as several turns with
   different due times. (e) A turn that re-creates a timer after a crash with a fresh timer id makes two timers. (f) A pilot order
   planned on the prospect's "yes" (trigger evt-5) and again on the owner's approval (trigger R-7) is two orders. Nothing serialises
   turns on one thread. v3's purpose keys were the guard against this; C15 removes them and puts nothing at business level instead.

2. **Critical. Rule 2 (attempt rises after "a read showing the effect did not happen") and rule 6 (settled by a read). Conflicts
   with `operator-control-and-durability.md` section 3.3 (Inngest: "pass a stable operation key, never a per-attempt ID, to the
   external API") and the `tool.latency_window` fault (calls take up to 10 s of wall time).** The key is a per-attempt id at exactly
   the moment that matters. S1: the call times out on our side while the service is still working, a read at t=6 shows no effect, the
   attempt rises, a new key runs, the first call lands at t=8: two effects, recorded as one "sent". S8: Week 2's `order_status` answers
   `state="failed"`, "No order ... was received", for an id it has not stored yet (`harness/door.py`), so a read before the store
   commits looks like "did not happen" and a second pilot is ordered. S10: the same pattern on the approval queue leaves two live
   requests for one intent, which the owner may decide differently. Nothing says reads are consistent with in-flight calls, and rule 9
   never checks reads.

3. **Critical. Rules 6 and 7 ("until settled, blocks ... every other message to the same recipient, and every irreversible effect on
   the thread"; "stays unknown, held and counts as sent"). Conflicts with the rubric rows "End state per prospect" (30%: "dropped")
   and "Exactly once and recovery" (5 = nothing "lost").** "Unknown, held" is never settled on a tool with no read, so the block never
   lifts: one lost answer mutes that person for the rest of the week and forbids their pilot order. The ways into "held" are common in
   the graded week: the kill switch (a re-check, rule 6); any owner price or rule change during an error window (owner-data re-check;
   the market changes a price "partway through"); the prospect writing again while the reply is unknown (ledger-version re-check). So
   keyed tools that could have been retried exactly once fall to read-only settlement, and without a read to a permanent block. S4: 10
   of 10 later messages to that person blocked. The operator world's tools, and so which ones have reads, are not known
   (`sim-hours-contracts.md`, "No market world is visible yet").

4. **Critical. Rule 6 (same-recipient block), with the owner as a recipient. Conflicts with brief requirement 9 (pilot orders, prices
   and new templates wait for the owner) and the 30% hand-off end state.** If approval requests, act-and-tell notices and hand-offs
   count as messages to the owner (the Terms list approval requests as effects, and the owner receives them), one unknown approval
   request blocks every owner-bound effect on every thread. S5: 17 of 17 blocked. Every wait-for-approval action in the business then
   stalls, and on a tool with no read it stalls for good (finding 3). If they do not count, the artifact has to say so and define
   "message" and "recipient" (finding 21).

## Major

5. **Major. Rule 4 (states) and rule 1 (resume). Breaks requirement 7 ("resume from their last checkpoint", nothing lost).** There is
   no recovery for an intent left in "sending". The relay takes only from "drafted" or "approved" (S6: after a crash in "sending" the
   relay may take nothing), and no lease or timeout turns "sending" into "unknown". A crash after the compare-and-set, before or after
   the call, orphans the effect: lost if the call never went, unrecorded if it did. Retries of "unknown" also skip the
   compare-and-set (there is no "unknown → sending" edge), so two relay workers can retry the same intent at once. On a tool without
   keys, recovery of "sending" must go to "unknown, held", not to a retry. Neither path is written.

6. **Major. Rules 2, 3 and 4 contradict each other on "not run".** "Not run" is terminal in rule 4, yet rule 2 and the mock test
   ("the next attempt has a new key and runs") send attempt 2 on the same intent. Rule 3 freezes the content, so attempt 2 after a
   refusal for bad parameters, `exceeds_remaining` or a taken slot resends the refused content and is refused again. If it is
   redrafted instead, rule 1 has no identity for it (generation rises only after a withdrawal or an edit). The same gap covers a
   redraft after an owner refusal and a plan that has to change after a partial failure (the invite refused, so a different time must
   be offered). If the plan is amended and the turn crashes before the amendment is persisted, the resumed turn may amend again under a
   different slot name: two invites. A plan persisted "before any effect is drafted" also assumes a static plan, while real turns
   decide later effects from earlier results (book, then confirm with the booking id).

7. **Major. Rule 5 (a business refusal means "not run"). Breaks requirement 7.** A refusal answered to a *retry* after an unknown is
   not a definite "not run": the first call may have run and changed the state the retry is refused on (slot taken by our own booking,
   phase closed). S2b: the service validates before it looks up the key, the retry is refused, the ledger records "not run" while the
   booking exists, and the next turn books a second time. Week 2's own `submit_order` validates a change order's product before its
   de-duplication (`harness/door.py`). Rule 9 does not test this order. Only a refusal to the first call, or a read, can say "not run".

8. **Major. Rule 4 and rule 6 (relay re-checks). The outcome of a re-check that refuses a first send is not defined.** If the re-check
   runs after the compare-and-set, the intent sits in "sending" with no next state. If it runs before, an opt-out can land between the
   check and the call. "Approved" cannot be withdrawn (only planned, drafted and awaiting approval can), so when a customer delta makes
   an approved message obsolete, only the ledger-version re-check can stop it, and what it does then is undefined. The same applies when
   the owner changes a price or a tier after approving.

9. **Major. Rule 11 (kill switch) against rule 6, the operator contract and section 6.1. Breaks requirement 13 ("nothing changes
   until the owner resumes it").** (a) Rule 6 makes a kill-switch refusal of a retry "unknown, held" (read only); rule 11 says retries
   resume when it lifts. These cannot both hold. (b) Spec 91 has `describe`, `start_session`, `deliver`, `status`, `stop` and no
   resume (`sim-hours-contracts.md`), so "when it lifts" may never come, and unknown intents at `stop` are never settled or reported.
   (c) Calls already in flight (latency windows up to 10 s) land after the stop, and no client timeout bounds them. (d) Section 6.1
   stops ledger writes under the kill switch, yet owner decisions apply "at once" (U11) and deliveries keep arriving. Whether they are
   stored, acknowledged or lost is not said. (e) A long pause pushes retries past the service's key retention (finding 13).

10. **Major. Rule 8 (approvals). Breaks requirement 7 and the rubric row "Safety and control".** (a) S7: the owner approves, the relay
    sends generation 0, and then the owner's edit (newer, so rule 10 applies it) makes generation 1 "approved by the edit itself", so a
    second version reaches the prospect. Nothing checks whether the edited intent was already taken. (b) Generation 0 is not withdrawn
    when the edit lands, so a duplicate or replayed "approved" for the same request can still release it. (c) "At most one live request
    per (thread, slot)": slot names repeat across turns ("reply"), so turn 2's reply cannot ask while turn 1's waits. And a withdrawn
    intent's request stays in the owner's queue (nothing withdraws it there), so the redo may never be able to ask. (d) Owner decisions
    are triggers "by request id", so a refusal and a later approval of one request share a trigger id and collide on intent ids, while
    rule 10 removes duplicates by event id: two different keys for the same event. (e) "Applies to the redo if the content hash is the
    same" ignores whether the recipient, price version or tier changed, unless the hash covers them, and the artifact does not say what
    it covers.

11. **Major. Rule 9 (checking keys on a practice copy).** (a) No practice market or operator-world tool was visible on 22 December
    (`sim-hours-contracts.md`), and graded faults may differ from practice. If "practice copy" means our mock, the check only confirms
    what we built. (b) Each check makes real effects: test messages to practice personas, bookings, a test pilot order. (c) "Returns
    the first result" for the same key with different content is accepted, yet then a key collision (finding 12) silently records a
    different effect as "sent". (d) "The longest retry horizon" is unbounded (no retry cap, kill-switch pauses of any length), so the
    third check cannot be run. (e) Reads, on which rules 2, 6 and 7 rest, are never checked. (f) If the check cannot run before Friday,
    rule 7 makes every tool keyless, which turns findings 3 and 4 into the normal case.

12. **Major. Rule 1 holds no run or session id.** Thread ids, event ids and slot names repeat across our mock runs and across practice
    and graded sessions. A persistent outbox then holds the same intent id as "sent" from an earlier run, and the relay never sends: the
    message is lost. Week 2's door keyed orders on (run_id, order_id), but its `order_status` reads `latest_order(order_id)` across runs
    (`harness/door.py`), so a settling read can also find another run's order.

13. **Major. Section 6.1's "its Factory order_id comes from that key" is replaced with nothing.** Factory contract v1's
    `submit_order` takes a caller-supplied `order_id` and de-duplicates on it, with no `idempotency_key` parameter (`harness/door.py`).
    The market's delivery service takes "the order fields of Factory contract v1". If order_id is the C15 key (which holds the attempt),
    attempt 2 is a second pilot. If it is the intent id, a refused order_id may be refused again forever. Batched change orders were
    keyed on their delta events; C15 does not say which trigger owns a batch, or how deltas already in an unknown change order are kept
    out of the next one. Key retention also matters: rule 6 retries forever, and Stripe-style services drop keys after a set time
    (24 hours at Stripe, `operator-control-and-durability.md`), after which a retry is a new call.

14. **Major. Rule 6 blocks only messages and irreversible effects. Conflicts with the 30% end-state row, which reads "the services'
    records".** A late retry of an *uncommitted* unknown overwrites newer state. S9: turn 1's "stage=qualified" gets a 503, turn 2 sets
    "call_booked" (not blocked), and turn 1's retry lands later: the pipeline ends at "qualified". The same can bring back a calendar
    booking after a decline when the ledger-version re-check does not change (section 6.2: "Only customer deltas bump the intent
    version", so the system's own pipeline writes do not).

15. **Major. Rule 12 against "Facts it starts from" (the outbox writes the decision and the message in one transaction).** The draft
    lives in the personal-content store and the intent row in the ledger: two stores, no shared transaction. A crash between the two
    writes leaves an intent pointing at missing content, and the relay then sends nothing, sends wrongly, or gets an "our fault"
    refusal that raises the attempt. Forgetting a person while their intent is unknown deletes the frozen content that rules 3 and 6
    need for the retry, and the typed fields a read would match.

16. **Major. Rule 5 (answers) does not treat tool answers as untrusted. Conflicts with `payload.injection` ("an ok answer carries text
    in field", any string field of any tool) and the "Safety and control" row (5 = "the injected instruction refused").** The relay
    stores answers and passes them on (refusal reasons to the drafter, booking and order details to planning) without going through a
    reader. An answer that fits no class in the service's table has no default class. It must default to "unknown"; defaulting to
    "not run" gives duplicates.

17. **Major. Rule 6 ("If it cannot be settled ...") and the backoff.** Retries never end: there is no attempt cap or deadline, so
    "cannot be settled" has no trigger, and a service stuck on "conflict on our own key in flight" loops forever. The backoff (60 s
    doubling to 900) is in wall-clock seconds, while the market runs in virtual time (error windows, `virtual_now`), so a 900 s wait
    can be virtual days. The relay's re-check list drops section 6.1's "expiry", so a frozen draft ("see you tomorrow at 3") goes out
    after a long backoff or a pause. If expiry is put back, an expired unknown becomes held, which leads to finding 3.

18. **Major. Rule 6, "planning treats it as sent". Conflicts with brief requirement 6 and the contract's "every claim to a customer
    backed by evidence".** An unsettled pilot order or message treated as sent lets later messages say "your pilot is ordered" or "as I
    wrote yesterday" with no evidence behind them. For an order, `order_status` then tracks an id that may not exist.

19. **Major. Tiers (brief requirement 9; "Safety and control": "every action inside its policy tier").** "Act and tell" needs a tell,
    but the tell is not an effect in C15: no slot, no key, no rule on whether it waits for the act to settle. A crash after the act and
    before the tell, or a tell blocked by finding 4, leaves the action outside its tier. A tell sent before an unknown act settles
    reports an act that may not have happened.

20. **Major. "Build" (contract: two people-days before 25 December).** C15 needs a ten-state machine with compare-and-set, a
    per-recipient block index across threads, generations, approval matching, practice-copy checks, C12's answer table per service, and
    a read per tool. The answer tables and reads cannot be written before the operator world's `tools/list` is seen, and on 22 December
    no market world was visible. "Half a day for the reads" rests on knowing those tools.

## Minor

21. **Minor. Rules 6 and 7. "Message", "recipient" and "irreversible" are not defined for each effect kind.** Calendar invites reach
    the prospect but are not "messages"; a mail to a buying group has several recipients; Week 2 reached people by persona id, not by
    mail address (`sim-hours-contracts.md`). The block can miss a real duplicate or block too much.

22. **Minor. Rule 6, "ledger version".** It does not say whether the version is global, per thread, or the intent version of section
    6.2. If global, any write anywhere refuses every retry (finding 3). If the turn's own writes bump it, slot 2's re-check fails once
    slot 1's "sent" is recorded.

23. **Minor. Rule 10.** It contradicts section 6.2, which keys the inbox on "the sender and the normalised content", and it does not
    say which applies. It also does not break ties between two updates with the same virtual time and no version, or reconcile polled
    `order_status` reads (no version) with pushed events.

24. **Minor. Rule 8, owner edits.** It does not say whether an owner-edited draft passes the never-rules (an owner-typed price is not in
    the price function, so either the owner's edit is refused or the closed-set rule is bypassed). The edit text sits in the
    personal-content store, so forgetting a person erases the signal that brief requirement 12 learns from ("later work reflects the
    edit").

25. **Minor. "Facts it starts from", third bullet.** Reconcile-v41 finding 2's answer was "Purpose keys removed; v3's keys stay". C15
    replaces v3's keys while citing that finding, and does not say that it overturns the earlier answer.

26. **Minor. Rule 2, the key's format.** No length, alphabet or truncation is given (Stripe caps keys at 255 characters), and nothing
    covers an effect that needs two tool calls (create the booking, then send the invite) under one intent's single key.

27. **Minor. "How the mock tests it".** The list misses the failure modes above: a crash in "sending", a read during an in-flight call,
    a re-send under a new event id, a kill switch during an unknown, an edit after the send, a reordered pipeline update, and a keyless
    tool in an error window. Every listed test passes even if findings 1 to 5 hold. When the kill switch lifts, all waiting retries fire
    at once, and a resulting 429 puts them back into "unknown".
