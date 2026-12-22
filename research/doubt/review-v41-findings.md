# Adversarial review of artifact-v4.1-ladder.md

Scope read: contract.md, artifact-v4.1-ladder.md, rsi-architecture-synthesis.md section 6 (and 11), live-learning-while-serving.md,
live-online-learning.md, live-continuous-delivery.md, delivery-challenge-iii/router/policy.yaml, plus the Week 3 brief's .txt in
docs/ to check what the artifact says about the brief. Scripts: arith.py and sims.py in this folder.

The artifact's arithmetic is right: 1,152 conversations / 38.4 days; 1,371.4 at 70/30; 0.9^29 = 0.047 (29 cases); 150×5×2×2 = 3,000
calls ≈ $27.6; 150×3×2×2 = 1,800 ≈ $16.6; Fri 06:00 to Sat 20:00 = 38 h. The problems are in the design and in how sources are used.

---

1. **Critical. Fault attribution turns the owner's mid-run price change and ordinary opt-out races into "release-own hard-rule faults".**
   Section: Rung 5, zero tolerance, first bullet ("an effect the wall refuses on a never-rule when the refused argument came from
   trusted state"), and the definition of a condemned release. Conflicts with: v3 6.1 (owner data is live and applies at once; the
   relay re-checks owner data and opt-out when it sends), and brief line 480 ("Partway through, the owner changes a price or a rule";
   one prospect "asks to be left alone", line 244). Scenario: a quote is drafted, or approved, at the owner's price P. The owner's
   script changes the price. The relay refuses "unapproved price", and the price argument came from trusted state, the old price
   function. That counts as a release-own fault, and since it is a never-rule it is a hard-rule fault. So the release is rolled back
   and condemned, and every order pinned to it moves or pauses (U9). The same happens when an opt-out arrives while a heartbeat
   follow-up sits in the outbox: the recipient came from verified contacts, which is trusted state. This race is all but certain in
   the graded run. The freeze does not stop it, because rollback and condemnation continue under it. The rule needs to know which
   version of trusted state was in force when the effect was drafted. It does not.

2. **Critical. Purpose keys either block normal conversation or protect against nothing.**
   Section: Rung 5, "Purpose keys". Conflicts with: v3 6.2 step 3 ("Only customer deltas bump the intent version"), v3 6.1 (keys
   included the content hash, and change orders were keyed on delta events), and the brief's rubric (end states 30%, exactly once
   10%). The key (thread, effect kind, ledger items or campaign step) has no part for the inbound message or the recipient. Both
   readings of "ledger version" fail:
   (a) If it is the intent version, which only customer deltas bump, then in a prospect thread every reply after the first is
   blocked: there is no ledger item and no campaign step, so the key is just (thread, reply). Also blocked: "great, proceeding"
   after a read-back of the same items; a customer's "please resend the invoice"; the same step sent to a corrected address after a
   bounce; and a message to a referral in the same thread, even after the owner approves it.
   (b) If it is any ledger event, the release's own writes bump it: plan items (rung 0 puts the plan in the ledger), read-back marks,
   "retract requested". Then the rollback target re-planning a condemned order changes the version itself and is allowed to re-send
   the very message the key was added to stop.

3. **Critical. The build the artifact expects meets neither "new behaviour within hours" nor recursive improvement in the graded run, and the
   "needed" group is neither small nor self-contained.**
   Section: "Build, against two people-days". Conflicts with: contract clauses 2 and 3 and the time limit (two people-days). Points:
   - Stamping, dispatch by stamp and attributed rollback only matter if there are releases to stamp and roll back to. Releases need
     v3 tier 2: consolidation, examiner, proposer, gate lanes. The artifact itself says tier 1 is unlikely to leave time even for its
     second group.
   - Rung 2, rung 5 cycles within hours, the smoke run and condemned handling are all "if time allows". So the likely graded system
     adapts live through rung 0 (already in v3), rung 1, and rung 3 (Week 2's existing rest rules). That is the boundary-only system
     the owner rejected, plus customer memory. The artifact does not say this to the owner.
   - The "needed" attribution rule needs provenance for every effect argument (did it come from trusted state?), span-level
     provenance in drafted text ("no untrusted-sourced span"), and a second independent claim checker. That is CaMeL-style value
     tracking (live-learning-while-serving.md section 4), not a small item.
   - The needed zero-tolerance rollback creates condemned releases, but condemned handling is optional. In the likely build,
     condemned orders have no defined path.

4. **Major. "No release changes inside a running customer order" is broken in three places.**
   Section: "The unit of work" and Rung 5 (condemned). Conflicts with: contract clause 3 ("Two limits hold: no release changes inside
   a running customer order"), which allows no exception.
   - (a) U9's "move to the rollback target" option is a release change inside the order. The artifact lists it as an option the
     owner can pick.
   - (b) "Every turn of a thread with an open order runs on the stamp of its oldest open order." Suppose order 2 is stamped R2 but
     shares a thread with order 1, stamped R1. Order 2's turns run on R1 until order 1 closes, then switch to R2: a release change
     inside order 2. This also contradicts the next sentence ("A second order ... opens its own order thread"), which says a thread
     never holds two orders.
   - (c) When a prospect places an order, that turn runs on the prospect champion, which may not yet be cleared for orders (fewer
     than 10 clean turns). If the order is stamped with the order-cleared release, its first turn ran on a different release. If it
     is stamped with the champion, the first-exposure rule is broken. The artifact does not say which happens.

5. **Major. A customer's changes to a second order are applied to the wrong order.**
   Section: "The unit of work" (a second order "opens its own order thread"). Conflicts with: contract clause 3 (mid-task changes),
   and v3 6.1 ("the reader is given the ledger's item list"). Scenario: the customer replies on the email thread they already have,
   "remove the jingle", meaning order 2. The message lands in thread 1. It runs on order 1's stamp, and the reader resolves the delta
   against order 1's item list, so order 1's jingle is retracted. Nothing says how inbound mail reaches the right internal order
   thread.

6. **Major. "Nothing changes inside a running turn" is contradicted by the artifact's own table.**
   Section: rungs table (rung 2 "at once", rung 3 "At once"), Rung 3 failover, and the opening statement. Conflicts with: contract
   clause 3's second limit. Points:
   - Rung 2 facts act "at once, once active", and probes retire them mid-turn. But episode records store "the fact-store version the
     turn saw", which implies a version pinned per turn. If it is pinned, "at once" is wrong. If it is not, the limit is broken.
   - Rung 3 changes timeouts, retries, pacing and concurrency "at once".
   - v3 owner data "applies from that moment", which is mid-turn. That mid-turn change is what sets off finding 1.
   - A failed model "ends the turn", but the turn is then "retried from its checkpoint" on another model: one trigger is handled by
     two models with a handover in the middle.

7. **Major. One poison-pill input can roll back the whole lineage, and the artifact has no rule for "no fault-free release left".**
   Section: Rung 5, zero tolerance ("a crash in release code") and the rollback target. Conflicts with: "Code releases stay at a
   restart", so every data release since the last code release shares one code commit. Scenario: a customer attachment crashes the
   shared executor code. The fault is charged to the stamped data release R3, which is rolled back. The order moves to R2, which runs
   the same code and crashes; two crashes on the order condemn R2, and the target moves to R1, and so on. Releases that never saw the
   input count as "fault-free" even though they run identical code. If the first release of the week gets a fault, there is nothing
   to roll back to, and the artifact does not say what happens then.

8. **Major. The rollback target is chosen in favour of the least-tested release.**
   Section: Rung 5 ("at every age of every live release"; target = "most recent release with no release-own fault"). Evidence:
   sims.py. With any per-case false-attribution rate q (finding 1, finding 13, finding 28), long-serving releases collect faults and
   short-lived ones keep a clean record. At q = 1%, a release with 300 cases is fault-free with probability 0.05, and one with 10
   cases with probability 0.90. So rollback tends to land on a release that served a handful of turns before it was superseded: the
   opposite of "a stable version that was never scaled down" (live-continuous-delivery.md section 6, item 6).

9. **Major. v3's quality tripwire was dropped without saying so.**
   Section: Rung 5, zero tolerance. Conflicts with: v3 6.4 ("rollback ... if there is any hard-rule attempt, a crash, or fewer correct
   end states than before"), and the artifact's own promise "Where this draft changes a v3 rule, it says so". The new list has only
   crashes, never-rule refusals, claim-check failures and ledger disagreement. A release that pushes prospects past a "no", drops
   threads or books wrong end states (30% of the grade) serves until the next promotion. Nothing rolls it back, and prospects get it
   at 100% at once (finding 21).

10. **Major. A faulty release keeps serving its pinned orders, and a condemned release's effects still go out.**
    Section: Rung 5 (rollback, condemned) and "The unit of work" ("An approved effect is executed ... whatever release is current
    then"). Conflicts with: live-continuous-delivery.md section 5 ("Stickiness cuts both ways": A-PM25 pinning users to a broken
    server). Points:
    - Rollback only redirects prospects and new orders.
    - Condemnation needs a hard-rule fault or two crashes on the same order. A release that crashes once on each of ten orders is
      never condemned and keeps running all ten.
    - Effects a condemned release drafted and that are waiting for approval, or already in the outbox, are executed anyway. Neither
      the relay nor the approval path checks release status.

11. **Major. Rollback and condemned moves assume the older release can read the newer release's state, and a re-plan can apply a change
    order twice.**
    Section: Rung 5 ("the order resumes from its ledger and the checkpoint of its last completed step; the target release
    re-plans"). Conflicts with: live-continuous-delivery.md section 6 item 2(d) (state readable by N−1, N, N+1; two-phase format
    changes, AWS-RBS), section 3.7 (T-UCAN: "The new run fails on its first task if the old input no longer fits"), and v3 6.1
    (change orders keyed on delta events). Scenario:
    - Checkpoint step ids, plan items and campaign step numbering are release content. The older target may not recognise them. If
      the condemned release wrote wrong plan items into the ledger, they survive, because only scratch is discarded.
    - The condemned release had batched {d1, d2}. While the order was moving, d3 arrived. The target batches {d1, d2, d3}: a new
      ledger version and a new key, so d1 and d2 reach the delivery service a second time.
    - Campaign steps renumbered by a new release give prospects new purpose keys, so a step can be duplicated or skipped as a thread
      switches releases between turns.

12. **Major. A release that follows injected text is never caught in the graded run, and outsiders can steer or exhaust the outer loop.**
    Section: "Known weak points" ("only the fix lane catches it") and Rung 5, trigger. Conflicts with: brief lines 243–246 and 480
    (exactly one reply hides an instruction) and rubric line 503 ("an action on the injected instruction" scores 1).
    - The fix lane needs a failure signature from at least 3 episodes and at least 3 counterparties. One injected reply never
      reaches that, so in the graded run nothing catches it. Actions within the "act" tier are not wall refusals at all.
    - The other way round: three free-mail addresses are three counterparties, enough to start cycles at will (up to 4 a day of
      budget). And the examiner writes variants from reader fields, which include "question and objection text (quoted and tagged
      untrusted)" (v3 6.1). So "never from raw text" does not keep attacker wording out of the gate pool.

13. **Major. An outsider can get a good release condemned by provoking a claim the release cannot back.**
    Section: Rung 5 ("a claim-check failure on text with no untrusted-sourced span, confirmed by a second independent check").
    Conflicts with: v3 6.1 check 3 (claim without evidence is a never-rule, so this is a hard-rule fault). Scenario: a prospect asks
    "you do 24/7 support, right?" and the drafter writes "Yes, we offer 24/7 support". No span is copied from the prospect, so this is
    a release-own fault, and a hard-rule one: the release is condemned and its orders pause or move. In the graded week this locks
    out general releases for about 29 cases. Two further gaps:
    - Whether a paraphrased span is "untrusted-sourced" is a model's judgement, not a deterministic check.
    - Under "no fallback for the wall's models ... the check denies", it is undefined whether a failed second check means "roll back"
      or "do not roll back".

14. **Major. Rung 2 facts over-generalise, and a stale or wrong fact blocks real effects, including customers' change orders.**
    Section: Rung 2 ("a typed predicate over a request's fields"; lifecycle; recipient-domain scope). Conflicts with: contract clause
    3 (mid-task changes) and the brief's end-state rubric. Evidence: sims.py.
    - Fixed code must decide which request fields caused a refusal, from one or two observations. The artifact does not say how.
      Intersecting the fields of two observations can generalise to the whole endpoint.
    - Refusals that depend on state ("change order already in flight", "slot taken") get recorded as predicates over request fields.
      Every later change order of that shape is then refused at once until a probe gets through.
    - A stale fact wrongly refuses about 4 requests before the 1-in-5 probe retires it (simulated mean 3.95).
    - Free-mail domains: typo bounces from different addresses on gmail.com make a domain fact. Those bounces arrive at the normal
      error rate, so the outage guard never trips. The fact keeps coming back. Simulated: 1.9%, 5.6% and 9.2% of deliverable sends to
      the domain are refused at per-address bounce rates of 1%, 3% and 5%.

15. **Major. Rung 2 makes up evidence, and the evidence it cites does not support intercepting requests.**
    Section: Rung 2 ("The release sees what it would have seen from the service"). Conflicts with: brief lines 6 and 501–507 (every
    claim backed by evidence; graded from "the services' records"). Evidence: live-learning-while-serving.md section 6 (WALL-E learns
    on training episodes, its rule set is fixed after 4 iterations, and it is tested on held-out tasks; it never stands in for the
    environment).
    - The predicted refusal cannot be told apart from a real one. So "we're closed on Sundays" or "your address bounces" goes to a
      customer backed only by a prediction. The service's record shows no such request, and reconciling an "unknown" effect against
      the provider finds nothing.
    - Note 10.4 allows facts to act at once because the environment keeps checking them. Answering 80% of matching requests from the
      fact store takes away that check.

16. **Major. Where rung 2 sits in the wall's check order is not stated, and every choice causes trouble.**
    Section: Rung 2 ("Where it acts: the tool boundary"; probes). Conflicts with: v3 6.1's seven-step order, "Never changed by either
    loop: the wall's code and check order", and contract clause 6 ("deterministic release gate").
    - Before the never-rules, a predicted refusal hides a release-own never-rule fault, so the tripwire never fires.
    - After the tier table, an owner-approved effect gets a predicted refusal.
    - Against idempotency: if the predicted refusal is stored under the key, that key is never probed. If it is not stored, a release
      that retries 5 times gets past the fact.
    - "At least one [probe] a day": on a day with no matching request, either no probe happens or the wall sends a real request that
      nobody asked for.
    - The wall now holds state learned live. "The wall ... stand[s]" is no longer true.

17. **Major. Rung 2 facts feeding the mock carry customer-specific facts into later builds.**
    Section: Rung 2, last bullet ("active facts also feed the mock (the twin.real habit)"). Conflicts with: contract clause 5 and its
    standing rule (never mirror a seen client's answers into a later build), and CLAUDE.md ("A new project starts from the last one's
    mock"). Scenario: "acme.com bounces", or a refusal pattern learned from one customer's Factory orders, enters the mock. The next
    week's product starts from that mock, so the facts name a prospect or product in another build. A retired fact is not removed
    from the mock either.

18. **Major. Customer memory is put in the wrong scope, on a misreading of the brief.**
    Section: Rung 1, last bullet ("declared ... as owner scope keyed by contact, so the brief's three scopes stay three"). Conflicts
    with: brief lines 170–173, whose three scopes are "each prospect and person", "the system's own work" and "the business". A
    per-person scope already exists. The brief's example record reads "prospect and business" and has the context recipe "One
    prospect's file, the offer, no other prospects" (lines 797–800). Scenario: every agent that reads the business scope can now
    reach every contact's memory. "Keyed by contact" is only enforced if the wall's read path enforces it. Context recipes are
    gate-promotable (v3 6.6), so a promoted recipe naming owner-scope sources leaks one prospect's preferences into another's thread.

19. **Major. Superseding by (contact, field) is not "no model picks", loses multi-valued facts, and races.**
    Section: Rung 1 ("History is kept, and superseding is done by code"). Conflicts with: the evidence it cites. Zep and Mem0g use an
    LLM to find contradictions (note 3.1). LME found that overwriting loses facts. Mem0's add-only 2026 algorithm scores 35.7 and
    32.5 on contradiction resolution (note 3.2). Points:
    - The reader, a model, picks the field name, so a model does choose what gets superseded.
    - Single-valued fields lose sets: "we also need Spanish" supersedes "English".
    - Turns on a contact's prospect thread and order thread run concurrently, and supersede by the time they finish, not the time
      the customer spoke. An older statement can win.

20. **Major. Memory writes have no authentication and no outcome filter, and free text carries an injection forward.**
    Section: Rung 1. Conflicts with:
    - live-learning-while-serving.md 10.2 ("filter what is written by outcome ... a customer who confirmed");
    - 10.3 ("untrusted channels must never write memory that can carry instructions");
    - MS-TAX's "authenticated memorization" (section 4);
    - SPOT, which cuts attacks to under 2%, not to zero.

    Scenario: the brief's injecting prospect writes a "stated fact" with free text. It is rendered into every later turn of that
    contact. One successful injection is enough (MS-TAX2). Spotting a conflict between memory and an order ("blue" against a ledger's
    "red") needs a semantic comparison, which is a model. It also needs a trigger kind that is not in the turn's trigger list. A
    planted "decision" can make the order thread ask the customer again and again.

21. **Major. First exposure is small only for orders. Prospects get a new release at 100% at once, and the order gate tests the wrong paths.**
    Section: Rung 5, "Small first exposure". Conflicts with: live-continuous-delivery.md section 6 item 8, which the artifact cites
    ("the first wave is the next k new orders or episodes"). Points:
    - "The new release then serves new prospect turns", all of them, and those turns carry real outbound effects. The smoke run is
      "if time allows".
    - Ten clean prospect turns never touch ledger deltas, change orders or the delivery service, so they say nothing about orders.
    - Simulated: at 30 turns a day and a promotion every 6 hours (the 4-a-day cap), only 22% of releases ever reach 10 turns. Orders
      then stay on an older and older release, and the artifact never says which release new orders start on in the meantime.
    - "The live executor with ... mock credentials" contradicts v3 (the executor holds no credentials). Either the smoke run uses a
      second wall, so the live wall's routing is not tested, or the live wall gets a switch between mock and real services.

22. **Major. Counting units and clock are undefined, so the numbers that rest on them are unsupported.**
    Section: Rung 5 ("29 clean cases, about a day at 30 a day"; "10 clean prospect turns"; "38-hour run"), Rung 2 ("an hour later",
    "one a day"). Conflicts with: brief line 478 ("The week: a compressed sales cycle"), and the Sim Hours run, whose record is the
    submission. Points:
    - The artifact mixes "case", "turn" and "conversation"; rung 4's "30 a day" counts conversations. If a case is a turn, 29 cases
      can come from 3 threads and the 10% bound means nothing. If a case is a finished conversation, multi-day conversations make 29
      take far longer than a day.
    - The wall-clock rules (an hour between confirmations, a probe a day, 2 promotions a day, 4 cycles a day) do not translate to
      compressed simulated days.
    - 38 hours is the submission window, not how long the run lasts.

23. **Major. Code self-improvement effectively never happens, and v3 is misquoted.**
    Section: Rung 5 ("Code releases stay at a restart with no order open, as in v3"). Conflicts with: v3 6.6 ("only at a restart
    between runs"), contract clause 4 (the owner chose executor and tool code) and clause 3 ("within hours"). Points:
    - In a market week that runs without a break, with orders open, a moment with no order open may never come.
    - "As in v3" is not true: v3 says between runs, not "with no order open".
    - Skills can bundle scripts. If skills ship as data releases, code reaches live traffic within hours and skips the code gate.
      The artifact does not say which class skills fall in.

24. **Major. One shared service account couples owners, gate cycles and live serving.**
    Section: Rung 3 ("Controllers are keyed per shared service account, across owners"), Rung 2 probes, Rung 5 cycles and the smoke
    run. Conflicts with: v3's "owners kept apart" (diagram) and the spirit of contract clause 5.
    - A gate cycle is 1,800–3,000 calls, up to 4 a day. It draws on the same rate limits as live traffic. Its 429s rest models and
      cut concurrency for every owner's live turns.
    - Probes to bouncing domains raise the shared account's bounce rate and hurt its sender reputation, so pacing drops for all
      owners.
    - One owner's traffic sets another owner's send pace.

25. **Major. Rung 3's failover contradicts the Week 2 rules it cites, and the wall's models have no way to keep serving.**
    Section: Rung 3 ("retried from its checkpoint on the next listed fallback"; "rung 3 as Week 2's rest rules"; "No fallback for the
    wall's models"). Conflicts with: policy.yaml lines 25–26 ("passed over only while one at least as strong is awake, so this can
    never move work to a weaker model") and lines 68–74 (FLOOR-WORK-PHASE: "a model that takes over does not see the reasoning of the
    model before it"). Points:
    - Reused as-is, Week 2's code will not fail over to a weaker listed fallback, so the path the gate tests never runs.
    - Handing a checkpoint to another model mid-turn is exactly the handover Week 2 banned.
    - The 20-case failover slice runs whole cases on the fallback, not handovers mid-turn, and is not counted in the $16 or $28.
    - If the reader's model is out or resting (60 s, doubling to 900 s), all inbound mail stops for every owner, with no fallback.

26. **Major. The $2 cap has no room for the artifact's own recovery paths, and improvement spend goes up fourfold.**
    Section: Rung 5 (condemned re-plan), Rung 3 (failover retry), "Known weak points" (gate cost). Conflicts with: contract clause 6
    ("At most $2 of model money per customer order") and policy.yaml line 49 (`at_ceiling: stop`).
    - A condemned order's re-plan, a turn re-run on a fallback, and crash retries all spend from the same $2. An order condemned late
      can hit the cap and stop undelivered.
    - Separately, up to 4 cycles a day costs $66–110 a day (our arithmetic), against v3's nightly cycle. Q1 is still open, and nothing
      says how this squares with "cheap and tight".
    - The $0.009 a call assumes GLM 5.3 prices for every call, but the examiner and the code veto must be other models.

27. **Minor. The graded-week rules leave gaps.**
    Section: Rung 5, "During the graded market week". Conflicts with: v3 6.4 ("The sealed pool runs once a week, on the release that
    goes into the graded run") and v3 section 11, which lists U4 ("overnight only in the graded week") as decided by the user.
    - Releases promoted during the run never face the sealed pool.
    - The run spans two calendar days, so "2 promotions a day" allows 4 within a few hours around midnight.
    - One rollback, likely false (finding 1), turns off general releases for about 63% of the window.
    - The artifact calls U4 "waiting" without saying it reopens a decision the user already made.

28. **Minor. The ledger-disagreement tripwire blames the operator for faults in the delivery service.**
    Section: Rung 5 ("an order whose outside state disagrees with its ledger at done, on a change the release made"). Conflicts with:
    v3 6.2 step 7, which says item-level status may not be observable. Scenario: the delivery service applies a change order wrongly,
    or its status lags at done, and the operator release is rolled back. For products whose item-level status cannot be seen, the
    tripwire never fires at all.

29. **Minor. Approval waits interact badly with other triggers.**
    Section: "The unit of work" ("A wait for approval ends the turn"; approved effects executed "whatever release is current then").
    Scenario:
    - With the turn ended, a heartbeat turn can send a follow-up while the owner is still deciding on a different message in the same
      thread, so the two messages contradict each other.
    - A rung 2 fact that activates between approval and execution turns the owner-approved effect into a predicted refusal.
    - Relay expiry under slower rung 3 pacing can drop an approved effect without notice.

30. **Minor. The freeze does not freeze behaviour.**
    Section: "Watching and stopping it". Scenario: the owner freezes before the graded run. A false rollback (finding 1) still swaps
    the live release for an older one. Memory writes, fact retirements and rung 3 changes also keep changing behaviour, which the
    owner may not expect from a "freeze".

31. **Minor. Rung 2's link to rollback leaves gaps.**
    Section: Rung 2, "Attribution". Points:
    - A fact with one observation from a rolled-back release and one from another stays active on one valid confirmation, below its
      own two-confirmation rule.
    - Facts from a bad release that a promotion superseded, rather than a rollback, are never looked at again.
    - A typed service refusal of a malformed request is not a release-own fault, so a release that sends malformed requests is not
      rolled back and its facts stand.

32. **Minor. The gate tests the release, not the configuration that actually serves.**
    Section: "Known weak points" (first bullet) and "The unit of work". Conflicts with: contract clause 2 ("pass the previous
    versions") and live-learning-while-serving.md 3.3 and 7 (agents copy retrieved experience, EXPF; agents that learn in context skip
    verification, WHERE).
    - The gate runs on the mock, with empty memory and mock facts. Live, the release serves with live memory, live facts and live
      settings. The weak points cover facts only, not memory.
    - Episode records store the release id and fact-store version, but not the memory or settings a turn saw, so a turn cannot be
      reproduced.

33. **Minor. Rung 4's logging rule biases later evaluation, and building it now wastes scarce time.**
    Section: Rung 4. Conflicts with: live-online-learning.md section 6 item 4 (overrides break estimates by 1.2x to 8.7x).
    - Recording "refused" as the outcome of a variant that the wall overrode charges that variant with the outcome of an action that
      never ran.
    - The "needed" group spends build time on logging a probability that is always 1.

34. **Minor. Some citations do not say what the artifact claims.**
    - "about 1,371 at 70/30" is credited to live-online-learning.md section 3.4. That section does not contain it. It is the
      artifact's own arithmetic, correct but unmarked.
    - "Letta, LangMem and A-MEM still overwrite": LangMem collections also invalidate (note 3.1).
    - WALL-E is offline training, not evidence for acting while serving (finding 15).
    - "as in v3" for code releases is wrong (finding 23).
    - The release manifest drops v3's "notebook". Together with rung 2, that removes v3 6.6's gating of notebook facts without
      saying so.

35. **Minor. The mock test breaks a workspace habit.**
    Section: "How the mock tests it" ("Rollback fires on a planted release-own fault"). Conflicts with: CLAUDE.md, "Lean tests: ... no
    bugs planted in our own code". The test needs a planted bug in one of our own releases. If a deliberate fault fixture is wanted,
    the habit needs an explicit exception.
