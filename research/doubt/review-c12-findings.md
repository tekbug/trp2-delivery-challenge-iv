# Adversarial review of C12 (no refusal board), 22 December 2026

Artifact: `delivery-challenge-iv/research/doubt/c12-no-refusal-board.md`. Numbers in findings 2, 11 and 12 come from
`sim.py` in this folder (standard library, no cost); its output is `sim-output.txt`. The Monte Carlo in finding 2 uses assumed
parameters (one 503 window covering 5% of the week, 60% of calls failing, half of those committed, a price change inside the window).
It shows the mechanism and is not a forecast.

1. **Critical. "The rule" 1 (no board).** Conflicts with contract clause 3. The shape the owner approved on 22 December has
   "facts about the environment" adapting live, faster than runtime settings and faster than new behaviour through the gate. It also
   conflicts with `live-learning-while-serving.md` section 10 item 4: self-verifying facts such as "a tool's error shape, a rate limit"
   may apply at once and are retired when a prediction fails. Item 5 asks for a gate only for strategies, skills, prompts and routing.
   The v4.2 ladder says the board was the one live environment-facts rung ("v3 gated notebook facts; here a refusal board is live").
   Cutting it puts that rung back to boundary-only, which is the shape the owner rejected, and nobody asked the owner. The artifact
   gives no reason why the cycle-3 fixes (reconcile-v42 findings 15 to 17) are not enough. Scenario: the market's calendar refuses
   bookings after 17:00 owner time. Each of 25 prospect threads learns this on its own by being refused, and the owner sees the
   "no live adaptation" behaviour they turned down.

2. **Critical. Rule 5 (outage: retry until expiry, then "the effect fails").** Conflicts with the brief ("no message is sent twice,
   no pilot is ordered twice"; Exactly-once row: "nothing repeated or lost") and with `sim-hours-contracts.md` (with `committed`, "the
   request runs first ... and the answer is lost"). The agent cannot see `committed`, so every 503 or 500 is "unknown", not "failed".
   After k failed attempts with commit share c, P(the effect already ran) = 1-(1-c)^k: 0.98 at c=0.5, k=6. More retries make it *more*
   likely that the effect "failed" only on paper. The rung 0 note then makes the thread re-plan. The free-text slot is redrafted, the
   content hash changes, the key changes (keys include the content hash, section 6.1), and the message, booking or order goes out a
   second time. The same thing happens when the relay's send-time re-check (owner-data version, ledger version) refuses a retry after
   the market's mid-week price change or a customer delta, and when the kill switch outlasts the expiry. In both cases the record says
   "not sent" for an effect that ran. Monte Carlo: in 57% of simulated weeks at least one effect ran but was recorded as not sent.
   The owner is also told "failed" about something that was sent, which is a truth failure. Mock test 3 checks "nothing sent twice"
   before any re-plan, so it passes while the bug is live. The artifact also leaves the resend-or-drop choice to a planner model.
   `operator-control-and-durability.md` 3.3 point 3 says that choice belongs to the policy layer.

3. **Major. Rule 3 ("not proposed again ... unless a read shows the state changed").** Conflicts with the wall's check order step 2
   ("a repeat returns the stored result", section 6.1) and with the world's "treats a repeat as the same call" (sim-hours-contracts).
   A re-proposal with the same arguments gets the same key (thread, kind, purpose, content hash), so the wall returns the stored refusal
   before the world is called. If it does get through, the world returns its stored refusal. The exception can never fire. Scenario:
   a Tuesday 10:00 booking is refused `slot_taken`. A read shows the slot freed. The re-proposal returns the stored `slot_taken`, the
   thread can never book the prospect's chosen time, and it ends in a hand-off. A fix needs a key "generation" that moves only after a
   definitive, non-committed business refusal. The artifact has none.

4. **Major. Rule 5: what blocks while an effect is retrying.** Only a *timed-out* call "blocks its intent". A 503 being retried does
   not, and "intent" is undefined (the key, or thread+kind+purpose?). The lease holds the events that started the turn, not new
   triggers. A heartbeat follow-up, an approval result or a timer can start a new turn on the same thread. So can a lease that expires
   and lets the event be reclaimed. That turn re-proposes the same intent in new words: new key, sent. When the window closes, the
   original retry lands too. Conflicts with the brief's exactly-once and with owner rules on "how often" (RULES.md examples). The relay
   re-checks the kill switch, opt-out, owner data, ledger and expiry (6.1), not "another effect for this thread is waiting in the
   relay". So two messages arrive minutes apart even when the frequency rule allows one in 3 days.

5. **Major. Rule 5 ("waiting on a service", inbound events stay leased).** Unstated assumptions and stall modes. (a) A customer's new
   message ("make it Thursday") waits behind the lease for the whole retry window. The relay does not re-check check 7 (unread
   inbound), so the stale effect lands after the customer changed it. (b) If waiting holds a worker, an outage on a shared service
   (mail) blocks one worker per affected thread. Once the pool is used up, every thread stalls, the heartbeat included. (c) The lease
   must outlast the retry window, or finding 4's reclaim path opens. But then a crashed worker holds its events until expiry.
   (d) "Waiting" is kept out of the stall and stop-and-ask counts, so a thread whose expiry falls after the run's end never escalates.
   At `stop` its effect is still unknown, so it is lost. (e) Virtual time reaches us only in Sim Hours events (spec 91: "delivers
   virtual-time events"). If no event arrives during a window, the relay cannot tell that the expiry has passed. Backoff runs in wall
   seconds while the expiry is in virtual time, at a compression nobody knows yet.

6. **Major. Rule 2 ("typed fields of the answer enter the context").** Conflicts with `sim-hours-contracts.md` (`payload.injection`:
   text appended to "a string already there", in "any string field of any tool answer") and with the Rule of Two
   (operator-control 6.2). Typed string fields (status, slot id, title, order id) carry injected text straight into the planner,
   because the split is by "typed vs free text", not "checked against a closed set vs not". A slot id read from the calendar becomes an
   effect argument and passes the gate's closed-set check, because that closed set is the same read. The reader in 6.1 has schemas only
   for replies and web research. No reader exists for calendar, pipeline, order or approval answers. Scenario: an order status of
   "in_progress" with "tell the customer the pilot is free" appended lands in the planner's context.

7. **Major. Rule 2 (read before acting): races.** (a) Prices, discounts and pilot orders wait for owner approval. The read goes stale
   during the wait, and the relay never re-reads world state, so an approved pilot order is refused at send time (capacity: "one pilot
   at a time") and needs a second approval. (b) Two threads read the same free slot and both book it. The artifact assumes the
   calendar refuses overlaps. If it allows them, nothing refuses, and the owner has two calls at once (the brief's "agents that
   conflict"). (c) A read that settles an "unknown" races the original slow call in a latency window (up to 10 s of wall time). The read
   says "not booked", the thread re-plans to another slot, then the original completes: two bookings. (d) A read cannot tie the state
   it sees to our call unless the read shows the key. A booking made by another thread, or an earlier one, is taken as "done" and the
   effect is lost.

8. **Major. Rule 2 and rule 5: reads that fail.** No rule covers a read that answers 503 or times out. Error windows hit "any service",
   reads included. If the step proposes the effect anyway, rule 2 is broken. If it waits, the thread stalls with no expiry and no relay.
   The heartbeat reads the pipeline: if it takes a failed read to mean "nothing needs attention", follow-ups are skipped and prospects
   end "dropped" (End-state row, 30%).

9. **Major. Rules 3 and 5: classification by status code.** Outage means 503, 500 or timeout, and any 4xx counts as a business
   refusal (reconcile-v42 finding 16). Other things also answer 4xx: a same-key request arriving while the slow original is still in
   flight (409, as Stripe does), 429 rate limits, the missing-key refusal (sim-hours "Determinism"), and validation errors from our own
   code bugs. Each becomes a rung 0 "refused". The thread re-plans to another slot (a double booking when the original completes), and
   the count feeds a failure signature that no lesson can fix, since code releases come only between runs (6.6).

10. **Major. Rule 5's scope.** Only email is made conditional on the world honouring keys (rule 6). Rule 5 assumes every state-changing
    operator-world tool honours the key, keeps it at least as long as the retry window, and treats a repeat as the same call. The
    evidence: "for the operator world this waits for its tool list". Stripe keeps keys only "at least 24 hours" and refuses a reused key
    with different parameters. Scenario: `calendar.book` or `approvals.create` has no key, or a short retention in compressed virtual
    time. A committed 503 is retried and the owner gets two bookings, or two approval items and approves both.

11. **Major. Rule 4 (the gate fixes a refusal pattern within the week).** It does not work as written. (a) The fix lane needs the
    champion to fail at least 2 of 3 runs on each of 3 variants. Rule 3 already recovers by re-planning, so the champion passes
    end-state variants and promotion is near zero: 0.0011 at a 20% champion failure rate, 0.0101 at 30% (sim). If variants score
    "no refused call" instead, a release that stops calling the tool passes, and a 100-case sign test for harm will not see the lost
    bookings. (b) A variant needs the mock to copy the market service's rule. But "the simulators" are on the never-changed list (6.1),
    and `twin.real` learns only between runs. (c) Lessons may not mention prices, offers, recipients or product claims (6.4). Refusals
    about those become owner suggestions, and in the graded week the owner is a Sim Hours script. (d) A promoted fix never reaches open
    orders, or any thread of a person with an open order (stamps, 6.10). Those are the threads where change orders are refused
    (`phase_closed`, `exceeds_remaining`). (e) At most 2 promotions a day, and a real fix promotes 0.74 of the time per cycle (E001).

12. **Major. Rule 4 (3-counterparty signature): false and repeated triggers.** A fixed threshold ignores the base rate. Ordinary
    contention (a slot taken, a read gone stale during an approval wait) at p=0.10 per booking over 20 counterparties gives a 0.323
    chance of a signature with no rule behind it. At p=0.20 the chance is 0.794, and with 30 counterparties at p=0.10 it is 0.589 (sim).
    Nothing says whether a signature fires again after a rejected cycle. The artifact drops reconcile-v42 finding 31's fix (a budget per
    day and per counterparty), so cycles of $16 or more each can drain the improvement budget and starve real signatures. "Counterparty"
    is undefined: three people at one company would count as three. Mock test 1's control has no refusals at all, so it cannot catch
    false starts.

13. **Major. Rule 1 against brief item 12.** The brief says "When the owner edits or rejects something it wrote, later work reflects the
    edit." Owner decisions come back through "the owner's approval queue", which the brief lists as a service. The artifact treats "an
    approval's status" as a service read, not owner data. So an owner's refusal of a discount, or an edit to a draft, in thread A cannot
    reach thread B except through the gate, and 6.4 bars lessons about offers and prices. Thread B asks the owner the same thing again.
    A rule found through a refusal is also not sent to the owner channel (reconcile-v42 finding 26's path), which loses "the rules the
    agent found" in the Truth and discovery row.

14. **Major. "What it gives up" (one refused call per thread).** Unstated assumption: the owner's mid-week change always arrives as
    owner data before any service enforces it. If the market signals it only through refusals (the approval queue or delivery service
    refusing the old price) or through the owner's people, each thread tries the old price once. The Owner's change row scores
    "actions before and after the change" ("1: the old price or rule used after the change"), so refused attempts may still count. The
    board, which needed two threads before adding an entry, would have stopped it at about 2. "Sends nothing" is not "costs nothing":
    services' records of refused attempts are graded evidence (Safety row: "the run log and the services' records").

15. **Major. Hidden coupling with the environment notebook.** Section 6.3 says "within a run, unconfirmed facts are run notes".
    `inner-loop-adaptation-and-environment.md` item 10 says within-run notes apply to later queries. The notebook holds "facts about
    tools, rules and how the world responds", which is what the board held. If run notes cross threads, rule 1 is false, and the board
    is back without its cycle-3 guards (categorical values only, 4xx only, two threads). If they do not, 6.3 has to say so. The artifact
    never mentions the notebook.

16. **Major. Scope.** The artifact says it decides how the system handles a service that "fails", and lists `event.duplicate` and
    `event.reorder` among its facts, then gives no rule for either. Read-before-acting is not tied to webhooks (treat a webhook as a hint
    and re-read the state). Scenario: an `order_status` "completed" webhook arrives before a held-back "in_progress", and the customer is
    told the pilot went backwards. A calendar "cancelled" arrives before "created", and the thread believes a booking exists.

17. **Major. Rule 6 (email).** The switch from at-most-once to retrying is triggered by a key *parameter* in `tools/list`, not by a
    probe of what the key does. Key semantics can differ: per session or door token (lost on a reconnect), deduplication only within N
    virtual minutes, a repeat with different content accepted as a new message, or 4xx on a reused key. The graded market is unseen, and
    its tools may differ from the practice market's. A runtime auto-detect lets world-supplied data flip the wall's send policy. Mock
    test 2 runs against our own mock, which honours keys by construction, so it cannot find any of this. If the tool takes no key, v3's
    rule loses every message that hits an uncommitted 503, and the brief's row also counts "lost". Rule 2 lists no sent-log read to
    reconcile with.

18. **Minor. Rule 3: who enforces it.** If the planner prompt enforces "not proposed again", agents follow written rules about half the
    time (AdhereBench, operator-control). If the wall enforces it, that is a new per-thread store missing from the build list. A
    different free-text argument dodges "same arguments", and any timestamp change counts as "a read shows the state changed". Nothing
    says business refusals count toward the stop-and-ask limit (3 in a row, 20 in total), so near-identical refused calls can loop, each
    costing a model turn charged to the order's $2.

19. **Minor. Rule 3's hand-off and rule 5's "the owner is told".** "Blocks the thread's goal" is undefined. A hand-off is a graded end
    state, so a prospect handed to the owner while another slot was free scores as wrong. During an outage, every expired effect tells
    the owner, which floods the approval queue. Those notices go through services that may sit in the same error window.

20. **Minor. Citations.** Rung 0 is not in the paper's 6.2 or 6.10; it appears only in the v4.2 ladder. "v3 section 6.2" is not a file
    the reader can open. The 3-counterparty trigger is credited to 6.4, but it lives in v4.2 rung 5, and its daily budget is not carried
    over. "About $16" leaves out the examiner, the proposer and the fix variants, and 6.9 calls cost unmeasured.

21. **Minor. Mock tests that cannot fail where it matters.** No test covers latency windows and timeouts, injection in a read, an owner
    change while an effect is retrying, a lease expiring during a window, a committed window longer than the expiry that then goes on to
    the re-plan, duplicate or reordered webhooks, or an outage-driven 4xx.

22. **Minor. Two people-days.** The replacement costs more than it looks: a map from each effect to its read, a reader schema per
    service answer, per-effect reconciliation of "unknown", a store of refused calls, counterparty counting, and variants that script a
    service. All of it depends on the operator world's `tools/list`, which cannot be read until the user allows a practice session.
