# Adversarial review of C14 (moving open orders on an owner rollback)

Read: `research/doubt/contract.md`, the brief's text copy, `research/doubt/c14-rollback-moves.md`, synthesis section 6, `research/sim-hours-contracts.md`,
`research/operator-control-and-durability.md`, `research/live-continuous-delivery.md`, and `research/doubt/reconcile-v41.md` (finding 2 only).
Simulation of the artifact's literal rules: `sim_c14.py`, output in `sim_c14_output.txt` (same folder). Counts: 3 critical, 14 major, 7 minor.

1. **Critical. "What happens to work R left", rows 1, 5 and 6; "Facts it starts from" (keys).** Conflicts with 6.1 check 2 ("a repeat returns the
   stored result"), brief requirement 7 and the rubric row "Exactly once and recovery" (nothing lost). A withdrawn intent keeps its key, and the
   artifact keeps keys independent of the release on purpose. When T rebuilds the same effect, the key comes out the same. A change order is keyed
   on its delta event ids. Pilot orders, invites and template mail are fully set by ledger fields or slots. The wall then answers T's effect with
   R's withdrawn record, and nothing is sent. Scenario (sim S1 and S2): R drafts a price-changing change order on deltas d17 and d18, which waits
   for approval. The owner rolls back, and the move withdraws it. T re-batches d17 and d18, and its key is identical, so the result is
   "REPEAT->withdrawn". The customer's change is never ordered. If the fix is to let "withdrawn" free its key, sim S8 shows the other side. The
   world's approval queue also takes idempotency keys and "treats a repeat as the same call". T's "ask again" with the same key comes back with
   the owner's decision on R's withdrawn request. T then acts on an approval the artifact says is "not acted on". Or, if the owner refused R's
   request, T's pilot order is refused although the owner never saw T's request. The artifact needs a rule for whether a key survives withdrawal,
   and that rule has to work on both sides of the wall.

2. **Critical. Table row "Sending, sent or unknown"; facts bullet 3; mock test 3.** Conflicts with synthesis 6.1 ("Email gets a deterministic
   Message-ID and is never auto-retried. That is at most once"), with recommendation 8 of operator-control-and-durability.md (never auto-retry an
   "attempting" record after a crash), and with sim-hours-contracts.md. That note confirms idempotency keys only for the Factory contract's world.
   For the operator world's mail tool it says this "waits for its `tools/list`". The artifact states as settled that every world tool takes a key,
   and it lets the relay "finish" a "sending" email with the same key. Scenario: a `tool.error_window` with `committed` is open on mail. R's
   reply is sent, the answer is lost, and the intent stays "sending". The relay retries with the same key. If the market's mail tool ignores keys
   (still unknown), the prospect gets the reply twice, which scores 1 on "Exactly once and recovery". Mock test 3 ("one email") passes only
   because our mock dedupes on keys by construction. That breaks the habit that the mock must be as untidy as the real thing.

3. **Critical. "What moves, and when" together with the table ("At the move").** Conflicts with the artifact's own aim that R's drafts are "never
   sent", and with exactly once. Withdrawal happens lazily at each order's next turn, not at the command. The relay runs on its own, and
   approvals keep arriving. Between the command and the move, any R draft that becomes sendable goes out: an act-tier draft, or one the owner
   approves. Nothing states a compare-and-set between the move turn's withdrawal and the relay's pickup. Scenario: R's reply to order-9 waits for
   approval when the owner rolls back. Minutes later the owner approves it, the wall marks it ready, and the relay picks it up. At the same
   moment, the approval event starts order-9's next turn. That turn records the move, sees the intent still as "awaiting approval" (its read came
   before the relay's write), withdraws it, and has T draft a reworded reply under a new key. Both replies go out.

4. **Major. "The command", bullet 2 (choosing T).** Conflicts with contract requirement 3 and U9: orders move "to the last fault-free release",
   and only when the release is "condemned for its own faults". T is simply the release R replaced, and nothing checks that T is free of faults or
   asks why R is rolled back. Scenario: R is a fix-lane release that fixed T's recurring failure, for example a wrong reply to "who reviews the
   code?". The owner rolls R back for an unrelated tone complaint. Every open order on R moves onto T's known fault, in the middle of the order,
   which the contract forbids. The reverse case is not handled either. The faulty release Q is no longer the champion, and its orders keep
   running. The command refuses Q. The only command the owner has left is rolling back the good champion, which moves its healthy orders onto
   an older release.

5. **Major. "The command", bullet 3 ("not a promotion … does not count towards the cap").** It is silent on the coupling with U4 ("after a
   rollback, fix-lane releases only") and with the fix lane's acceptance rule in 6.4 (the champion must fail at least 2 of 3 runs of each
   hidden variant). After a rollback the champion is T, which does not have R's fault. So no variant of R's fault can show T failing, and no
   fix-lane release can be accepted. The command also carries no fault description, so the examiner has no fix-lane case to write. Scenario:
   the owner rolls back on Friday 10:00 of the graded week. From then until Saturday 20:00 nothing can be promoted, so improvement stops for the
   rest of the graded run.

6. **Major. "Re-worded effects after a retry" (the lookup keyed on thread, kind and trigger).** Edge cases:
   - **Several effects of one kind on one trigger.** Example: a reply to the sender and a scope summary to a second authorised contact in the
     same thread (sim S3). The retry finds two intents and has no rule for matching them to its steps. If it crashed after the first decision,
     it finds one and reuses it for both planned emails, so the second email is lost.
   - **A retry that plans differently.** The model is not deterministic. The retry may choose a different effect kind (an invite in place of
     an email) and miss the lookup, so both go out.
   - **Heartbeats** "use [their] timer id" (sim S4). If one id serves all ticks, every later nudge in that thread is swallowed by the first
     tick's intent. If each tick has its own id, a tick lost in a crash and fired again as a new tick misses the lookup and drafts again.
   - **"Triggering event id" is undefined.** It could be Sim Hours' `webhook-id`, the inbox record or the message id. The inbox's key in 6.2
     is sender plus normalised content. So two real messages with the same text ("yes" on Monday, "yes" on Thursday) become one trigger, and
     the second reply is blocked. That contradicts the artifact's promise that "normal replies are never blocked".

7. **Major. "Terms" ("A turn keeps the stamp it started with") against "Re-worded effects after a retry" ("under R or after a move to T").**
   The artifact contradicts itself on which stamp a retried turn uses. It also does not say whether a retry counts as "the first turn that
   starts after the command". Scenario A: a crashed R turn is retried after the rollback on R, its own stamp. It drafts the effects it had not
   yet written with R's condemned instructions, and the act-tier ones go straight to the relay. Scenario B: the retry is treated as the move
   turn. It runs on T, withdraws its own R drafts (or finds them already withdrawn), and has T draft different text under a new key. If one of
   R's drafts had already reached the relay, the result is a reworded duplicate.

8. **Major. Table row 1 ("T drafts again at the order's next turn if the ledger still needs it") and "The order resumes from … the checkpoint
   of its last completed step".** Conflicts with "nothing … lost" (rubric) and with the act-and-tell tier ("every action inside its policy
   tier"). Many effects are not ledger items, so the ledger cannot "need" them: replies to questions, the "tell" of an act-and-tell action,
   hand-offs to the owner with a reason, calendar invites. The checkpoint also marks R's drafting step as complete, so T resumes after it.
   Scenario: R drafts the reply to Ana's question, the move withdraws it, and the order is "waiting" on Ana. The heartbeat "acts only when
   something needs it", and no ledger item says a reply is owed. Ana waits for us, we wait for Ana, and the order stalls. In the same way, R
   launches an act-tier action and its owner notice is still "drafted" at the move. The notice is withdrawn, so the owner is never told.

9. **Major. Table: the rows "Drafted …", "Sending …" and "Ledger items, promises, memory: Unchanged".** The move splits one turn's effects. One
   decision's transaction writes a promise into the ledger together with a draft. The draft is withdrawn and the ledger item stays. Scenario A:
   R's sent email says "I've sent you an invite for Thursday" and is kept. The invite itself was waiting for approval and is withdrawn. Scenario
   B: R's draft promises delivery "by Friday" and writes a promise item, then the draft is withdrawn. The ledger now holds a promise the
   customer never received, and "T must keep it". If R was rolled back because of what it promised, every promise it sent now binds T, and the
   owner has no path to review or retract them.

10. **Major. Table row 2 (a late approval for a withdrawn intent) and the intent's state list.**
    - **Approvals with edits.** The owner approves R's draft with edits, and the edit is "recorded, not acted on". T's redraft ignores it, which
      conflicts with brief requirement 12 ("When the owner edits or rejects something it wrote, later work reflects the edit").
    - **No "approved" state.** An intent that is approved but not yet handed to the relay falls into "drafted or awaiting approval". So an
      approved pilot order is withdrawn and the owner is asked a second time.
    - **The world's queue cannot be cancelled.** The owner sees R's request and T's request for the same purpose, plus a notice that the first
      was withdrawn. That adds approval fatigue (the research's 93% figure). Our RESULTS show more items approved than sent.
    - **Owner decisions are owner data.** U11 says the owner's own data applies at once. An approved discount for one prospect is the owner's
      decision, and discarding it conflicts with U11.

11. **Major. "What moves, and when", bullet 2 ("People with an open order on R move with it, in all their threads").** reconcile-v41 #5 gives a
    second order its own thread, so one person can hold order-1 on Q and order-2 on R (sim S5). Moving "in all their threads" puts order-1's
    turns on T, a release change inside a running order that was not condemned, which the contract forbids. If order-1 keeps Q instead, Ana
    faces Q and T at once. The artifact also does not say which turn triggers the person's move. A turn in Ana's other thread that starts after
    the command, before order-2's next turn, reads the person's stamp as R. So R keeps serving Ana after the rollback.

12. **Major. "What happens to work R left" covers only orders ("At the move").** Prospect threads have no move, so R's drafts and approval
    requests there are not covered. These are the most common outbound items: first messages, new templates, prices. Scenario: R queues
    twenty first-touch emails with a new template that waits for approval. The owner rolls R back because that template is wrong. The approvals
    arrive later, and the twenty R emails go out after the rollback.

13. **Major. "What moves, and when", bullet 1 ("Turns in progress finish on R"), together with "The command", bullet 4.** R's tail after the
    command has no bound. It includes in-progress turns, turns paused by the kill switch (which resume on R once the owner resumes), crashed
    turns retried on their own stamp, and turns in the other threads of people whose order has not moved yet (11). In-progress ordering turns
    even create new orders stamped R after the command (reconcile-v41 #4: the ordering turn's stamp becomes the order's). The research gives
    the boundary as a step, not a turn: check that the version changed "before … starting Activities" (live-continuous-delivery.md 3.7), and
    "stop new episodes on it and move its pinned work at the next safe boundary" (section 6, point 7). Scenario: the owner presses the kill
    switch because R misbehaves, rolls R back, and resumes. Every paused turn then completes on R, and its act-tier effects are sent.

14. **Major. Terms ("T: the release R replaced, by sequence number") and the refusal rule.**
    - **"By sequence number" is ambiguous (sim S7).** Take S1, T2, R3, roll back R to T, then promote R2 (4) over T. R2's predecessor by sequence
      number is R, which was rolled back, so the literal rule refuses the owner's rollback of R2 although T is fine.
    - **Chained rollbacks with lazy moves (sim S6).** Roll back R to T, then T to S. An R order whose next turn comes after both still "moves to
      T", which is now rolled back too. The target has to be resolved at the turn, along the chain.
    - **No T in the run.** The most likely case in the graded week is that the release that ran the sealed pool and opened the run is the bad
      one. It has no T in the run, so the command is refused, and the owner's only control left is the kill switch.

15. **Major. "The command", bullet 3 (barring R by content hash), with rollback during a gate run or promotion.**
    - **The bar is easy to get around.** The proposer's next bundle reuses R's lessons and skills from the candidate store and changes one part
      (the ablation alone does), so its hash differs and it passes the bar with R's fault.
    - **A challenger in flight was judged against R.** Challenger C was built on R and compared with R during a gate run that overlaps the
      command. It beat a bad release, not T.
    - **The label write has no compare-and-set.** Nothing says the promotion's label write checks that the champion is still R. If C's promotion
      lands after the rollback, it silently undoes the rollback with a child of R. If it lands before, the command is refused because R is no
      longer the champion, and C stays.

16. **Major. "The order resumes from its ledger …; R's run scratch is discarded", and the narrow claim "a re-worded duplicate cannot come from a
    retry".** After the move, T plans again on a different trigger, and the lookup keyed on the trigger does not help. An "unknown" intent blocks
    only its own key, because purpose keys were dropped in reconcile-v41 #2. Scenario: a committed error window leaves R's reply to Ben
    "unknown", though it was in fact delivered. At order-9's next turn, T (with R's scratch discarded) sees an unanswered question and drafts a
    reworded reply under a new key. Check 7 does not block it, so Ben gets two answers. The artifact does not say that T's context includes R's
    sending and unknown intents.

17. **Major. Table rows 4 to 6 (change orders).** A change order R submitted can settle as refused or failed, for example a business refusal
    such as `phase_closed` or `exceeds_remaining`, or a stored 500. The artifact says its deltas "stay marked with that change order". No rule
    returns them to pending, so they are lost. If they are returned and re-batched as the same set, the key from their delta event ids is the
    same. The delivery service then returns the stored refusal forever ("treats a repeat as the same call"), even after the condition clears.
    The change can never be sent unless another delta joins the batch.

18. **Minor. "The order resumes from … the checkpoint of its last completed step".** "Any [release] can read any state" covers the schema, not
    references. R's checkpoint can name a skill, context recipe or lesson that exists only in R, and T then fails or behaves differently on its
    first step, the downgrade case in live-continuous-delivery.md (AWS-RBS and T-UCAN: "fails on its first task if the old input no longer
    fits"). If the checkpoint carries R's plan, R's faulty plan keeps running on T.

19. **Minor. Not covered: release content that predates an owner change, and live-learned facts.** If any owner-derived text, notebook fact or
    skill wording is baked into T's manifest, the rollback brings back text written before the owner's mid-week change. The rubric row "The
    owner's change" scores 1 for "the old price or rule used after the change". Notebook facts learned while R served are also lost, unless the
    notebook sits outside the release, and the artifact names only the ledger and memory as unchanged.

20. **Minor. "The command", bullet 4 ("works … under the kill switch, since it changes only labels").** Synthesis 6.1 says the kill switch stops
    "ledger writes", but the command writes a ledger event and a bar, so "changes only labels" is false. The per-order move is a ledger write and
    a set of withdrawals, and nothing says these are atomic. If a turn crashes after it records the move and before it withdraws, the retry sees
    the order already on T and may skip the withdrawals. Two commands with different ids can both pass "R is the champion" if they run
    concurrently.

21. **Minor. "Facts it starts from": citations.** "Approvals are decided some virtual minutes after they are requested" does not appear in
    sim-hours-contracts.md (a grep for "approv" and "minutes" finds nothing). "Recommendation 8; transactional outbox" points to the wrong item:
    8 is at-most-once email and contradicts the artifact (2). The outbox is 7. "Every state-changing world tool takes an idempotency key" widens
    a fact stated for the Factory world only. Workspace rule: every claim must trace to a file.

22. **Minor. "How the mock tests it".** Counting change orders by idempotency key cannot catch wrong content under the right key, or the
    collision with a withdrawn key (1). The email test passes because the mock dedupes (2). Missing cases: heartbeat and timer triggers,
    prospect threads (12), a person with two orders (11), chained rollback (14), kill switch plus rollback plus resume (13), the
    gate-and-promotion race (15), a late approval with edits (10), and an order with no next turn (8).

23. **Minor. Contract: "two people-days".** The artifact adds a 7-state intent machine, lazy withdrawal, notices for late approvals, a lookup
    keyed on triggers, moves of person stamps, a bar by hash, and owner-channel commands with ids. It estimates none of this against the two
    people-days, for a command that may never be issued in the graded week. Nobody watches overnight, and the market's scripted owner cannot
    issue it.

24. **Minor. "The command", bullet 1 ("Only through the authenticated owner channel").** The market week has two owners: our user, and the
    scripted owner in Sim Hours who approves and refuses. The artifact does not say which one the channel authenticates. It also does not say
    how an out-of-band label change by our user appears in the run log that Sim Hours grades for "Safety and control".
