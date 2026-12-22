# Adversarial review: C14 v2, moving open work when the operator rolls a release back

Read: `research/doubt/contract.md`, the brief's `.txt`, `research/doubt/c14-v2-rollback-moves.md`, `research/doubt/c15-effect-lifecycle.md`,
section 6 of `research/rsi-architecture-synthesis.md` (plus its decision table, lines 515 to 526), `research/sim-hours-contracts.md`,
`research/operator-control-and-durability.md`, `research/live-continuous-delivery.md`, `research/doubt/reconcile-c11v2.md` (finding 4 only),
and `experiments/E001-gate-statistics/` (run.py, result.json) for the gate numbers.
Simulations: `sim_c14v2.py` in this folder, output in `sim_c14v2_output.txt` (standard library, no model calls; part D copies E001's functions).

Severity: 3 critical, 18 major, 6 minor.

---

1. **Critical. Nothing fences R after the command commits, so R keeps creating effects after the sweep.**
   - Section: "What moves, and when" (turns in progress "stop after their current step"); "The command" (one transaction; "a new order created afterwards reads the label at creation").
   - Conflicts with: requirement 7 (exactly once: "no message is sent twice"); U9 (orders on a condemned release move); C15 rule 4 (the relay takes any "drafted" act-tier intent).
   - Scenario: an R turn is in its drafting step when the command commits. A step "ends at a model call or an effect", so finishing the step means the model returns and the turn persists `reply` as "drafted", stamped R, or proposes it to the gate. The sweep has already run. Neither the gate's check order (6.1) nor the relay's re-checks look at the release stamp, so the relay takes the R draft and sends it. Then T's new turn for the remaining work drafts the reply again under another intent id: two emails. Sim B: every command that lands during a drafting step ends with two messages for the slot unless the persisting write refuses a barred stamp; with that check, none do. The same hole covers a turn that read the label as R just before the commit and starts just after it (stamped R, never in the "in progress" list, so it runs to the end on R). It also covers a pilot order whose creation read R and committed after the restamp: that order stays on the condemned release for its whole life. Fix: one stamp check (an epoch) inside every intent write, gate admission and order creation, all in the same store as the label.

2. **Critical. One stopped R turn gets two T turns, and their keys differ.**
   - Section: "What moves, and when" ("their remaining work starts as a new turn on T"; turns paused by the kill switch and crash retries "resume on T"), against "The command" ("each thread with a redo item gets a turn at once, by a timer").
   - Conflicts with: requirement 7; C15 rule 1 (intent id = owner, thread, trigger id, slot, generation; a crash retry "resumes from its persisted plan and so reproduces the same intent ids"); C15 rule 2 (key = hash of intent id and attempt).
   - Scenario: an R turn for inbound event `ev1` has `reply` drafted, act tier. The command withdraws it and writes a redo item.
     - Path A: the timer turn, with its own trigger `tm1`, redrafts `reply`.
     - Path B: the "remaining work" turn on T for `ev1` plans afresh, because R's plan is discarded, and drafts `reply` again.
     - Different triggers give different intent ids and different keys, so the relay's idempotency check passes both (sim E). Two replies go out.
     - If path B uses generation 0, it lands on the withdrawn row. If it uses generation 1, its id differs from the timer turn's whenever the timer turn uses `tm1`.
   - A crash retry adds a third path. C15 says it resumes from R's persisted plan; C14 says that plan is discarded. The artifact never says which mechanism owns a withdrawn slot. The mock "counts effects by key", and these duplicates carry distinct keys, so a test that checks only for a repeated key passes.

3. **Critical. The rollback is undone by the next promotion, and the bar does not stop it.**
   - Section: "The command" (R's content hash barred; "a challenger whose gate run compared it with R re-runs against T"; "any new release, a rebundle of R included, passes the gate against T as usual"; removal of the fix-lane-only rule).
   - Conflicts with: U9/U13 as recorded (decision table: "fix-lane only after a rollback"); `live-continuous-delivery.md` section 6, point 9 ("a rollback in the window should freeze further non-fix releases until stable"); 6.4 ("each winner becomes the bar").
   - Scenario: lineage is linear, so the in-flight challenger C is R plus one change, and it carries R's live fault F. The gate pool never saw F, which is why R passed. R passed against T, so C shows R's pool gain over T. On E001's decision pool (n = 100, K = 3, α = 0.0125), C = R plus a no-op is promoted against T with probability 0.5077 if R was +5 points, and 0.9877 if +10 (result.json; sim D reproduces 0.49 and 0.99, nearly all of them challengers that had just been rejected against R). F is live again within one cycle. Nothing makes a new release pass variants written from F: 6.10 sends live faults to fix-lane variants, and the general lane never runs them. Nothing writes the rollback into the proposer's archive as a verdict either, and R's live episodes keep feeding consolidation as ordinary evidence. The hash bar matches only a byte-identical manifest, and manifests change every cycle (lessons, notebook), so it never fires. Rollbacks do not count toward the cap, so the operator can be drawn into a rollback/re-promote loop.

4. **Major. The approval request is itself a sent intent of the turn, so the keep-together rule never withdraws anything awaiting approval.**
   - Section: "The command" (withdraw awaiting-approval intents "unless another intent of the same turn has already reached sending"); mock test "A prospect's first-touch email awaiting approval under R: withdrawn".
   - Conflicts with: C15 rule 8 ("An approval request is an effect with its own intent").
   - Scenario: a first-touch email needs approval. The turn creates the approval-request intent, which the relay sends to the owner's queue (state "sent"), and the email intent sits at "awaiting approval". At the command, a sibling has reached "sent", so the whole turn is kept. Sim C: for every shape that asks for approval (first touch, quote, pilot order), nothing is withdrawn. Only act-only turns are. The artifact's own mock test cannot pass, and R's drafts that need approval (prices, pilot orders, the riskiest kinds) all survive the rollback. If the fix is "approval requests do not count", finding 8 applies instead.

5. **Major. An approved sibling splits the turn the rule claims to keep together.**
   - Section: "The command" (the withdrawal list and the keep trigger); "Late approvals" ("an approved intent not yet sent is kept").
   - Conflicts with: the artifact's own invariant "one turn's effects stay together"; brief requirement 4 (one source of truth, no conflicting decisions, Yan 2025).
   - Scenario: an R turn drafted a discount quote (approved, not yet sent), a calendar invite (drafted, act and tell) and a pipeline update (drafted). "Approved" is kept, but it is not "sending", so it does not trigger keep-all. The quote goes out with "the invite follows". The invite is withdrawn, and T "redrafts or records why not": it may decline, or offer another time. The customer holds a quote that points at a missing or different invite.

6. **Major. A kept turn's unfinished slots are orphaned, or T writes into R's intents.**
   - Section: "What moves, and when" (R turns stop after the current step; T resumes "from the ledger's typed state only"; "R's plan ... discarded"), together with the keep-together rule.
   - Conflicts with: C15 rule 1 (ids reproduced from the persisted plan); requirement 7 ("Work in flight finishes exactly once": none is not once); the brief's "what was promised" memory.
   - Scenario: the R turn has sent "I'll send you a calendar invite now". Its `invite` slot is still "planned", so the turn is kept, then stops. Nobody drafts the kept planned intent: R stopped, and T cannot see R's plan. If T happens to plan `invite` for the same trigger at generation 0, it collides with the R-stamped row and writes T's content into an R intent. If not, the invite promised in a sent message never comes, and no redo item or timer exists, because nothing was withdrawn.

7. **Major. "One transaction" assumes a single store and an isolation level that the architecture does not have.**
   - Section: "The command" (one transaction over the label, the bar, withdrawals, redo items, timers, promise withdrawal, restamps and trace events); "Build".
   - Conflicts with: 6.1 (the gate process, ledger service, inbox, trace writer and opt-out list are separate wall processes; labels are written by the outer loop's promotions); `operator-control-and-durability.md` 3.3 (exactly once only "inside one transactional store").
   - Scenario: if the outbox, ledger and release registry are separate stores, the command needs two-phase commit, which nothing provides. A crash between the label move and the withdrawals leaves T as champion with R's drafts still live. If they share a store at READ COMMITTED with per-row compare-and-set, the command reads the turn (no sibling sending) and starts withdrawing. Meanwhile the relay takes intent `a`. The update on `a` matches 0 rows without aborting, `b` and `c` are withdrawn, and the turn is split. Sim A, a toy interleaving: 15% of commands split a 3-intent turn under per-row compare-and-set without abort; 0% as one serial transaction (single writer, for example SQLite `BEGIN IMMEDIATE`). The trace writer is an append-only separate store, so "the withdrawals are trace events" cannot be in the same transaction either.

8. **Major. A withdrawn approval request is still live in the owner's queue; the redo asks again, which breaks "one live request" and can send twice.**
   - Section: "Late approvals"; "The command" (redo "at once, by a timer").
   - Conflicts with: C15 rule 8 ("At most one live request per (thread, slot)"; the decision "applies to the redo if the redo's content hash is the same"); C15 rule 3 (content frozen once it leaves "drafted"); the brief's market week ("the owner approves or refuses").
   - Scenario: withdrawal is a local compare-and-set. The request Q1 is already in the approval service, and the service may not offer a cancel: its tools/list is unread, and on 22 December the tool catalogue showed no operator-world tools at all (`sim-hours-contracts.md`). The timer turn redrafts at once on another release. Template slots plus free text almost never reproduce the content hash, so it asks again with Q2, and two live requests now exist for one slot. The rule "the redo asks again and shows the earlier decision" assumes the late decision comes before the redo. With a timer "at once" it comes after, so a refusal's reason never reaches the redo that is already asking.
   - Edit path: the owner edits Q1. C15 makes the edit a new generation "approved by the edit itself", because generation 1 (Q2) is frozen. The owner then approves Q2. Generation 1 and generation 2 both go out with different keys: one person, two emails. In the graded record, an approved request that was never acted on sits next to a second request for the same action.

9. **Major. The artifact ignores R's descendants.**
   - Section: "The command" (R may be "any release of this run with open work"; the label moves only "if R holds it"; the bar covers R's hash).
   - Conflicts with: U9 ("orders on a release condemned for its own faults move to the last fault-free release"); 6.10 (lineage is linear; "no one faces two releases at once").
   - Scenario: R (v3) introduced fault F; v4 and v5 descend from it and carry F, and v5 is champion. The operator rolls back v3. v3's orders go to v2, while every new turn and order keeps running on v5 with F. A person with another open order on v4 "follows that one" and keeps facing F. The same thing happens by race: the operator decides to roll back champion R, a promotion of R′ (R plus one change) lands first, and the command then moves R's orders while the label stays on R′. Nothing works out which releases contain R's change.

10. **Major. The default T is "newest before R", not "last fault-free".**
    - Section: "The command" (default T).
    - Conflicts with: U9 as worded in the contract and decision table ("move to the last fault-free release"); 6.4 ("each winner becomes the bar").
    - Scenario 1: F entered in R−1 and R kept it. The default T = R−1 still has F, and the orders move from one faulty release to another.
    - Scenario 2: R was a fix-lane release that fixed recurring failure G. T fails G's hidden variants by construction (the fix lane required the champion to fail them), so the rollback reintroduces a known failure with no warning.
    - Scenario 3: for a non-champion R, the last fault-free release may be the newer champion, but the default never looks forward.
    - Nothing checks T against the fix-lane variants that releases after it passed.

11. **Major. A named T is unconstrained, and "release" includes rejected candidates.**
    - Section: "The command" ("and may name T"; default "most recent release of this run before R").
    - Conflicts with: contract requirement 3 (new behaviour reaches live traffic only once it passes the gate); 6.4 ("rejected releases are archived with their verdicts"); 6.10 ("each release has a sequence number").
    - Scenario: rejected candidates have manifests and sequence numbers, so "most recent release before R" can resolve to a gate-rejected candidate, and the operator can name one, a barred one, R's own descendant or another product's release. Open orders then run on behaviour that never passed the gate. There is no check that T was ever promoted, is not barred, and is not a descendant of R.

12. **Major. The command runs under the kill switch, which the brief says changes nothing.**
    - Section: "The command" ("allowed under the kill switch and the freeze because it is an operator command").
    - Conflicts with: brief requirement 13 ("nothing changes until the owner resumes it"); 6.1 (the kill switch stops "ledger writes ... and promotions"); 6.5 ("Everything stops except opt-out additions, until the owner resumes").
    - Scenario: while stopped, the command moves the label (a promotion-like write), withdraws ledger promises, restamps orders and writes redo items and timers. On resume, every redo timer fires "at once" together with the paused turns that "resume on T": a burst of turns, plus the duplicate paths of finding 2. Spec 91's `stop` semantics are unread: there is no resume tool in the listed set (`describe`, `start_session`, `deliver`, `status`, `stop`) and the schemas were not available (`sim-hours-contracts.md`), so "paused turns resume" may never happen in a graded run.

13. **Major. The artifact silently reassigns the rollback from the owner to the operator, and gets the kill switch holder wrong.**
    - Section: "Terms"; "The command" ("From the operator only"; when refused, "the operator has the freeze and the kill switch").
    - Conflicts with: U13 as recorded (synthesis 6.4, 6.5, 6.10 and the decision table: "an owner rollback command, an owner control like the kill switch"); the coordinator's recorded choice "Fix forward + owner command"; brief requirement 13 (the owner resumes).
    - Scenario: the user chose an owner command, and C14 makes it operator-only without returning the change to the user. Terms say the operator holds the kill switch and also that Sim Hours' `stop` is the kill switch. In a graded run Sim Hours sends `stop`, so the operator's fallback for a refused command does not exist there. "The freeze" is defined nowhere in section 6 or C15.

14. **Major. A user decision (U4) is removed without the user.**
    - Section: "The command", last paragraph.
    - Conflicts with: the decision table (U4: "fix-lane only after a rollback"); `reconcile-c11v2.md` ("The choice goes to the owner"); `live-continuous-delivery.md` point 9.
    - Scenario: finding 4 of reconcile-c11v2 shows that the fix-lane-only rule deadlocks. That argues for "general lane plus the rollback's fault variants", not for no brake at all. As written, the system can promote twice more the same day right after a rollback, at the graded-week exposure the research warns about (one rule break takes the lowest mark). Together with finding 3, that means R's change.

15. **Major. "Ledger and memory unchanged" is contradicted by the command, and promise withdrawal can erase a real commitment.**
    - Section: "Facts it starts from" ("ledger and memory unchanged (U9, U13)") against "The command" (withdraws ledger promises, writes redo items on threads, restamps orders) and "What moves" (discards R's run scratch, which is run-scope memory in 6.3).
    - Conflicts with: U9/U13; brief requirement 5 (entries are replaced, not deleted; "what was promised"); 6.2 point 8 (promises are ledger items so they survive).
    - Scenario: R's sent message promised "delivery by Friday" (promise P), and R's withdrawn follow-up restated P. The promise "was to travel with" the withdrawn intent, so P is withdrawn, though the customer holds it. T's next message offers Monday. No linkage from promise to intent is defined. Separately, typed state that R's faulty logic wrote (a wrong stage, a wrong batching or "done" mark) stands, because rollback never reviews it, and T resumes from it as truth.

16. **Major. Change orders: a withdrawn batch loses its deltas, and "next attempt number" contradicts C15.**
    - Section: "Change orders".
    - Conflicts with: rubric "Exactly once and recovery" ("nothing repeated or lost"); C15 rules 2 and 3 (attempt is per intent; a retry sends the same frozen content).
    - Scenario A: a change order drafted under R, not yet taken, is withdrawn. The section defines delta marks only for unknown, sent and not run. The deltas keep their "batched" mark, "T batches only pending deltas", and the customer's "add Y" never reaches the product.
    - Scenario B: a kept R change order settles "not run". Its deltas return to pending "with the next attempt number". If the next batch reuses the intent id, its content differs from the frozen draft. If it is a new intent, the attempt number means nothing. Either way, no redo item or timer is written, so the deltas wait for an outside event, which is the very wait the timer exists to prevent.

17. **Major. Kept R intents that settle "not run", or stay unknown, strand their thread.**
    - Section: "What moves, and when" ("kept and finish under C15"); "The command" ("so no thread waits for an outside event").
    - Conflicts with: C15 rule 6 (an unknown intent blocks "every other message to the same recipient"; "unknown, held" is settled only by a read); rubric "End state per prospect" ("dropped").
    - Scenario: a kept R reply gets a business refusal, so it is "not run". The R turn has stopped, T was never told, and there is no redo item or timer, so the prospect is never answered. A kept R intent in "unknown" blocks the T timer turn on the same thread. If it becomes "unknown, held" with no read, it blocks forever. If the command's writes (restamp, promise withdrawal) change the ledger version the relay re-checks, retries of kept unknown intents fail that re-check and become "held" too.

18. **Major. Redo items answer an old trigger, not the conversation as it stands.**
    - Section: "The command" (redo item = slot, trigger, reason; a turn "at once"); mock test "T redrafts or records why not".
    - Conflicts with: rubric "Exactly once" ("a message ... repeated"); rubric "End state per prospect"; 6.1 check 7 blocks only while inbound is unread.
    - Scenario: after the command, the customer writes "actually, make it Thursday". The timer turn redrafts the withdrawn reply to the old question, and the inbound turn replies to the new one. Once the inbound is applied, check 7 no longer blocks, so the person gets two near-identical messages minutes apart. Or T "records why not", and a prospect's question is never answered. No rule merges a redo with pending inbound, or drops it when a newer trigger covers the slot.

19. **Major. The cost against the $2 per order cap is uncounted, and a capped order stalls with withdrawn work.**
    - Section: "What moves, and when"; "Build".
    - Conflicts with: contract requirement 6 (at most $2 of model money per order).
    - Scenario: the stopped R step's model call is paid for and its output discarded. T then re-plans from the ledger and redrafts every redo item, and the challenger's gate re-run costs about $16 (6.9) from the improvement budget. For an order at $1.85, the gateway refuses T's calls, the withdrawn change order and reply are never redone, and there is no fallback (for example, hand the order to the owner with a reason).

20. **Major. Splitting a turn across R and T conflicts with U11 and with the evidence the artifact cites.**
    - Section: "Terms" ("A turn keeps its stamp"); "What moves, and when".
    - Conflicts with: contract requirement 3 / U11 ("nothing in a running turn's release changes"; U9's exception covers orders only); `live-continuous-delivery.md` 3.7 and point 7 (Temporal moves pinned work at Continue-as-New, a declared run boundary; "move its pinned work at the next safe boundary"); the artifact's own "Facts" bullet citing the same note.
    - Scenario: one trigger's handling is now part R (its sent effects) and part T (the continuation, from typed state only). Calling the second half "a new turn" passes the letter of U11, but the handling of one trigger spans two releases. That is what produces findings 1, 2 and 6. Letting in-progress turns finish on R (they are short) would be the declared-boundary move. The artifact also contradicts itself: "A turn keeps its stamp", yet "Turns paused by the kill switch and retries after a crash resume on T".

21. **Major. The mock tests miss the failure modes above, may not run before the market week, and the half-day estimate leaves parts out.**
    - Section: "How the mock tests it"; "Build".
    - Conflicts with: contract "Two people-days of building at most"; the CLAUDE.md method (the cheapest experiment that can fail).
    - Scenario: no test covers:
      - a step persisting after the commit;
      - a turn or order starting concurrently with the command;
      - the approval-request sibling;
      - the approved-sibling split;
      - the remaining-work turn plus the timer turn;
      - an owner decision racing the command;
      - the cost cap;
      - re-promotion of a descendant.
    - "Counts effects by key" cannot see duplicates under distinct keys (findings 1, 2, 8). The assertion must be per (thread, slot or recipient). "Exactly one of 'sent' or 'withdrawn'" should read "sending", and it should check siblings. All tests wait "when running is allowed", so the command can reach the graded run untested, and a misfire there withdraws dozens of approvals mid-run. Half a day leaves out the fence, the cross-store transaction, the approval re-ask logic, the delta-mark reset and chain resolution, for a command the artifact says "may never be used".

22. **Minor. "Open orders are few" does not bound the sweep.**
    - Section: "Facts it starts from"; "The command" ("in prospect threads and order threads alike").
    - Conflicts with: `operator-control-and-durability.md` 3.2 (93% approval rate, approval fatigue); 6.1 (referral first touches and new templates wait for approval).
    - Scenario: R served for hours, so dozens of prospect threads hold R drafts awaiting approval. Every one is withdrawn, gets a timer turn "at once" (a model-call burst, with 429s and the rest rule) and a fresh request to the owner's queue. "One pilot at a time" is the brief's example capacity for our harness, not a fact about the market week's products.

23. **Minor. The text on chained rollbacks and the bar is inconsistent.**
    - Section: "What moves, and when" (chained rollbacks); "The command" (the bar "until the operator lifts the bar").
    - Conflicts with: the same section ("restamped T in the command's transaction").
    - Scenario: restamps happen inside the command, so "each restamp resolves its target at that moment, along the chain" is v1's lazy-restamp wording and does nothing here. Whether lifting R's bar makes R "not rolled back", and so a default T again for a later rollback, is undefined. The operator could unbar R and see the next rollback send orders straight back to it.

24. **Minor. The run's first release cannot be rolled back, and the stated fallback is not the operator's.**
    - Section: "The command" ("If no such release exists, the command is refused, and the operator has the freeze and the kill switch").
    - Conflicts with: 6.10 (code releases only between runs, so no earlier release on this commit); the Terms (Sim Hours holds `stop`).
    - Scenario: a fault in the release the market week opens on can only be fixed forward. The freeze is undefined, and the kill switch is Sim Hours'. CLAIMS.md must disclose this.

25. **Minor. The person-following rule leaves a person facing two releases.**
    - Section: "What moves, and when" (people follow their open order).
    - Conflicts with: 6.10 ("no one faces two releases at once").
    - Scenario: a person with orders on R and on Q (Q ≠ R) faces T in the first order's thread and Q everywhere else after the move. If Q descends from R, they keep R's fault (finding 9).

26. **Minor. The command is invisible in the graded record and its traces are undisclosed.**
    - Section: "The command" ("trace events of the operator").
    - Conflicts with: brief "Final run" (graded "from what Sim Hours records"); the gate "A gap that grading finds and CLAIMS.md does not disclose caps every row at 3"; rubric "Decisions and reasoning".
    - Scenario: Sim Hours sees approved requests never acted on, second requests for the same action and kept R effects after the rollback, with nothing in its record explaining them (spec 91 has no channel for operator commands). Unless CLAIMS.md and the interview cover a human rollback mid-run, the Exactly once and Safety rows read these as faults.

27. **Minor. An owner decision racing the command is untested and splits turns too.**
    - Section: "Late approvals"; "How the mock tests it".
    - Conflicts with: C15 rule 4 (awaiting approval → approved and → withdrawn are competing compare-and-sets) and C15 rule 8 ("applies to that intent at once").
    - Scenario: the owner approves at the instant of the command. If the approval wins, that intent is kept while its drafted siblings (decided on the pre-approval snapshot) are withdrawn: the split of finding 5. If the withdrawal wins, the approval is wasted (finding 8). The mock only tests an approval that comes after the command.
