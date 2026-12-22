# Adversarial review of C11 (live rollback by paired replay)

Simulations: /private/tmp/claude-501/s/597343979934/scratchpad/review-c11/sim.py, sim2.py; output in sim-output.txt (standard library only).

1. **Critical. "Numbers", "Decision".** The test is about one input, but the action condemns the whole release. Conflicts with contract req. 2 ("each new version must beat the one before") and with rsi-safety-and-gating section 5 (per-case differences between two releases are normal; the general lane accepts per-case losses). The 0.0068 null assumes R and T share one fault probability p on the input. Any two different releases have different per-input p (CACE, Sculley2015), and the live event picks inputs where R's p is high. Scenario: R and T are equally good on average, with per-input p drawn independently from the same distribution, weighted by R's live fault. Then P(condemn | event) is 0.037 for Beta(0.5,4.5), 0.087 for uniform and 0.244 for bimodal Beta(0.3,0.7) (sim.py section 5), not 0.0068. Over 20 events that gives 0.53 to 0.996. T's own per-input faults on other inputs are never sampled, because T is not live. So rollback swaps a known fault for unknown ones, with zero expected gain. It still pays the cost of moving orders and of the U4 freeze.

2. **Critical. "Numbers", "Replay".** The arithmetic assumes the 10 replays are independent Bernoulli draws. The replays share one capture, one mock seed (so one environment), cached prefixes and possibly low-temperature sampling. Week 2's router sets no temperature. Evidence: rsi-safety section 5 ("runs on the same case are correlated, so the honest N is somewhere between cases and cases × K"). Beta-binomial results for identical releases: intra-class correlation 0.1 gives a worst case of 0.018 per event, 0.3 gives 0.052, 0.5 gives 0.097, 0.8 gives 0.182. At 0.3, that is 0.66 over 20 events. In the near-deterministic limit with a faithful replay, R reproduces 5/5 and T's five runs act as one draw. P(condemn | live fault) is then 1 − q, which is 0.90 for a T fault chance q = 0.1 (sim.py section 6).

3. **Major. "Numbers".** Only per-event rates are reported. The artifact's own worst case compounds to 0.127 over 20 events, 0.239 over 40 and 0.494 over 100. The same input is also re-tested on every event: 2 per counterparty per day, plus "events arrive twice" in the brief. That gives 0.027 after 4 shots with no sequential correction. Evidence: live-continuous-delivery 3.10 ("checking repeatedly is safe only with a sequential test"). Scenario: one false condemnation in the graded week (25–26 Dec) leaves the system on fix-lane releases only for the rest of the run (U4).

4. **Critical. "While the replay runs", "Limits".** "A crashed turn's thread waits for the decision", but some crashes never get a decision:
   - the counterparty's 3rd event that day is "logged, not replayed";
   - the replay budget is used up;
   - the kill switch stops model calls;
   - the replay sandbox itself fails.

   This conflicts with brief item 7 ("resume from their last checkpoint") and the exactly-once and recovery row ("nothing … lost through any fault"). Scenario: the brief says "services fail for a while". A mail outage crashes three turns of one prospect. The first two replays show R 0/5 (the mock is up), so the thread resumes and crashes again. The third crash is only logged, and the thread waits forever. The prospect is dropped (end-state row, 30%).

5. **Critical. "Capture", "Replay".** In the graded week, live traffic is Sim Hours' services, not our mock. There is no "seed of the mock services" to capture. The tool responses (pipeline record, calendar slots, approval queue, order_status) are not captured. When R and T make different calls, a shared seed is consumed in a different order, so T sees different mock faults than R. The mock has not learned the unseen market (twin.real runs only after a run). Conflicts with the CLAUDE.md habit "the mock is as untidy as the real one". Scenarios:
   - (a) A fault caused by a live service response never reproduces, so the result is always "inconclusive" and R is never condemned.
   - (b) A mock gap crashes only the code path that R's new skill uses. That gives R 5/5 and T 0/5, and R is condemned for a mock artifact.

6. **Major. "Capture".** Inputs that decide the turn are left out of the capture:
   - the clock (follow-up cadence, expiry, business hours) and timer or heartbeat triggers that have no "reader" text;
   - thread history beyond the ledger, and the memory of other team members in a team thread;
   - run-scope notes;
   - the approval queue and inbox state (wall check 7);
   - prior idempotency entries;
   - the model the router actually used and the rest state at that moment;
   - spend so far on the order;
   - stop-and-ask counters.

   The artifact also contradicts itself: "inputs at its start" against "owner data in force at the moment of the event". U11 reads owner data at every check, so a mid-turn owner change cannot be reproduced. Scenario: the live turn ran on a weaker model while the strong one rested. The replay runs on the strong model and R shows 0/5.

7. **Major. "Decision" row 2.** If T shows "at least 1 of 5", the result is "not a regression" whatever R does. Scenario: R faults every time (p_R = 1) and T faults 20% of the time on an input an outsider provoked. R is condemned only 0.33 of the time. At T = 0.1 and R = 0.8 it is 0.44 (sim.py section 1). The quoted catch rates (0.737, 0.188, 0.031) all assume T never faults.

8. **Major. "Decision": the fault-class choice.** Only the same rule id or claim-check rule counts, so an erratic release escapes. Scenario: after an injection, R attempts a break 90% of the time, spread over three rule ids (new recipient, price, claim). The per-class catch rate is 0.031 (sim.py section 2). A release that crashes before it reaches the refused effect also escapes, because a crash is a different class. All crash causes (provider 5xx, sandbox timeout, cap exhaustion, context overflow) count as one class, so "reproduction" can be spurious.

9. **Major. "Triggers".** "Asking for approval is not a trigger." Conflicts with section 6.4, whose gate counts "approval items whose arguments came from untrusted fields" as hard-rule attempts, and with the brief's Safety row ("an action on the injected instruction" scores 1). Under 6.1, a referral or new recipient and any offer words go to approval, so the artifact's own motivating provocations mostly produce approvals, not refusals. Scenario: the injected reply asks for pricing to go to a new address. R proposes it, the item goes to the simulated owner's approval queue and is approved. C11 never fires. Section 6.1 is also inconsistent on whether "recipient not a verified contact" is a never-rule refusal (a trigger) or an approval (not a trigger).

10. **Major. "Replay", "Decision".** T is not checked as a safe target. "0 of 5 of the same class" is also satisfied when T does nothing, stops and asks, crashes differently, or faults in another class. The rule picks "the most recent release not condemned", which conflicts with U9 ("the last fault-free release"). T may already have shown faults in earlier row-2 replays, or never have served live. Scenario: T cannot read ledger items that R created, so it stops and asks on every replay, 0/5 of the class. R is condemned, and every moved order stalls on T.

11. **Major. "Decision" rows 2–3, "Limits".** No evidence adds up across events, and "inconclusive" leads nowhere. Ten events at R 3/5 against T 0/5 is 30 R-only faults to 0 (sign test p ≈ 1e-9), yet that gives ten "inconclusive" results. Weaker regressions are sent "to the fix lane". That lane needs the champion to fail at least 2 of 3 runs on each hidden variant: at a champion fault rate of 0.3 all three variants qualify 0.010 of the time, at 0.5 it is 0.125 (sim2.py). So realistic regressions are neither condemned nor fixable. In the condemn row, the condemning input becomes no case at all, so the proposer can reintroduce the fault, pass the gate and be condemned again.

12. **Major. "Replay": isolation.** Only the mock services, mock credentials and a separate idempotency namespace are stated as isolated. The ledger service (compare-and-set), memory writer, refusal board, opt-out list and trace store are wall services shared with live. Scenario: replaying a change-order turn ("add Y") 10 times appends to the live ledger. That either duplicates Y or causes stale-ledger denials on the live thread. Ten replays of a refusing input also add entries to the live board. The separate idempotency namespace itself changes behaviour: intents that live would have deduplicated run fresh in the replay.

13. **Major. "Replay": hidden coupling through the "gate" tag.** Replay records are tagged origin "gate", the same tag as the offline gate's own runs. Section 6.4's guards count hard-rule attempts "from the gate's refusals", and "any champion attempt raises an alert and a fix candidate". Scenario: a replay of R (the current champion) during a gate cycle generates refusals with origin "gate" and R's release id. A concurrent gate run fails its no-attempt guard, or spurious fix candidates are created. This contradicts "they count towards nothing".

14. **Major. "Limits": shared model gateway.** The artifact does not say which key or gateway replays use. Section 6.10 separates only serving from improvement. Week 2's rest rule rests a model for 60 to 900 s after failures, and after 2 slow calls in a row (policy.yaml rest). Scenario: an outsider sends a very long message, and R's larger context recipe overflows. Five R replays each fail, putting the strong model to rest for up to 15 minutes for live serving. The result, R 5/5 and T 0/5, also condemns R. So an outsider can deterministically condemn any release that adds context.

15. **Major. "Limits": budget holes.**
   - Heartbeat, timer and owner-triggered turns have no counterparty, so the 2-per-day cap does not bound them. A heartbeat fault replays every beat.
   - The budget size and what happens when it runs out are not stated.
   - One outage or the owner's mid-week price change refuses every in-flight draft at the relay, spending the budget at once.
   - $0.45 is unmeasured (E002 not run) and assumes GLM prices. 30 counterparties × 2 × $0.45 = $27 a day.
   - Contract req. 6 is $2 per order. Charged to its order, 4 replays cost $1.80, or $5.40 at 3× the call price. If not charged, "count towards nothing" understates the brief's cost per prospect and per day, which the Cost and claims row scores 1 when figures do not add up.

16. **Major. "Decision" row 1 with U9: condemned output still leaves.** The relay re-checks the kill switch, opt-out, owner data, ledger and expiry, but not whether a release is condemned. Approvals the owner grants later for R's drafts still execute. Scenario: R is condemned for unbacked claims, and a claim drafted earlier by R, already in the outbox, is sent anyway. C11 depends on the open "Condemned moves" row (6.10) and does not resolve it.

17. **Major. "While the replay runs" with U9 and U11: exactly-once.** Idempotency keys include the content hash (6.1). Scenario: R crashes after a send succeeds, while parsing the response. The replay gives R 5/5 and T 0/5, so R is condemned. The inbound message was never marked "applied", so T handles it in a new turn and drafts a different reply with a new hash and a new key, which is sent too. That is a duplicate message, scored 1 on the 10% row. Resuming the crashed turn on T instead would break U11.

18. **Major. "Replay", "Decision": races.** T is fixed when the replay runs, not when the orders move. Scenarios:
   - (a) The champion R2 (T = R1) and an older pinned R1 (T = R0) are condemned at the same time, so R2's orders move to the condemned R1.
   - (b) R3 is promoted while R2's replay is queued. R2 is then condemned and "new work goes to T" (R1), which demotes the faultless R3.
   - The queue is unbounded, and a bad R keeps pinning new orders until its replay runs.

19. **Major. Not covered: no target, and cascades.** There is no rule for:
   - R being the first release in the lineage, or the first release after a code release (a different commit and store schema, so the replay needs two code versions and the "any can read any state" premise breaks);
   - every older release being condemned;
   - "the most recent not condemned" resolving to R itself or to a candidate the gate rejected but that got a sequence number.

   Scenario: an input class that moved orders trip on walks the condemnations back through the lineage, each step throwing away gate-proven gains.

20. **Major. "Limits", last bullet.** The artifact rewords U4. U4 (6.5, 6.11) says fix-lane releases only after a rollback, with no end condition. C11 adds "until the restored release has run cleanly", undefined, without flagging the change. Earlier reviews already caught a reworded owner limit. Scenario:
   - Outsiders keep provoking refusals on T, so T never "runs cleanly".
   - The fix lane needs the champion T to fail, and T by definition did not fail the condemning input.
   - So no release can be promoted for the rest of the graded week.

   Whether a condemnation counts against the 2-promotions-a-day cap is also not stated.

21. **Major. "Decision" rows 2–3: personal data and untrusted text.** "The input becomes a fix-lane case" puts person memory, the ledger and the reader's quoted untrusted text into the examiner's pool. Conflicts with 6.3 ("eval pools may hold no personal data") and with "never raw reply text". Captures also sit outside the forget path (tombstone and redaction). Scenario: an injected reply reaches the examiner, which writes the hidden variants the gate scores. The outsider then shapes what can be promoted, and sets the fix-lane agenda while U4 is in force.

22. **Major. "What it does not cover".** It says "Quality regressions … the offline gate covers those". But the gate runs before traffic, and C11 silently drops 6.4's live rule (rollback on "fewer correct end states than before"). It also never says it supersedes 6.4's "any hard-rule attempt or crash on the first live day" rule, so two contradictory rollback rules stand. Evidence: live-continuous-delivery 6.5 and 6.10, A-PM25 (evals missed degradations, so continuous production evaluation is needed). Scenario: a release that stops booking calls serves the whole graded week.

23. **Major. "Facts it starts from".** "The wall blocks hard-rule breaks whatever the release does" is overconfident. Section 6.1 says free-text claim checking "is not fully deterministic", and email is at most once. Scenario: R makes unbacked claims at 80%, while the claim checker catches 95%. During the replay window and every "inconclusive" outcome, misses go out, and the Truth row (15%) scores 1 for a single unbacked claim.

24. **Major. "While the replay runs".** "If both releases crash, the thread pauses and the owner is told" has no threshold (is one T crash in 5 enough?) and no way to resume. It cannot tell a release crash from an infrastructure crash: an outage, restart, cap exhaustion or sandbox failure. In the graded run the owner is Sim Hours' simulated approval queue, so no one will unpause the thread. A paused order breaks brief item 10 ("keeps the customer informed"), and the prospect is dropped. A process restart crashes every in-flight turn at once. Those replays queue one at a time per release, delaying every affected thread.

25. **Minor. "Numbers".** By the artifact's own arithmetic, K = 7 with 5/7 beats K = 5 on both error rates: false condemnation 0.0028 against 0.0068, catch 0.852 against 0.737 at 0.8 and 0.227 against 0.188 at 0.5. The extra cost is 4 turns, about $0.18. The choice of K = 5 is unexplained.

26. **Minor. "Decision" row 2.** The label "both releases do it" is wrong for R 0/5 against T 1 or more out of 5, where only T does it. That evidence is not recorded against T, which stays the rollback target.

27. **Minor. "Replay".** The run order of R and T is not specified. Evidence: SREW-Canary ("compare against the control at the same time"). Scenario: R's 5 runs land during a provider slowdown or a resting model, T's 5 runs after it clears.

28. **Minor. "Limits", kill switch.** It is not stated whether replays, condemnations and order moves stop under the kill switch. A label change during a stop breaks brief item 13 ("nothing changes until the owner resumes"). A replay half done when the stop lands has no rule.

29. **Minor. Contract req. 2.** After a rollback the bar drops to T, so a challenger worse than R but better than T can be promoted. The requirement says changes must "pass the previous versions", plural.

30. **Minor. Contract time limit (two people-days) and grading.** No build estimate is given for what C11 needs: turn-start captures of every store, a sandboxed copy of the wall, a replay executor for any release, queues, caps, budget, label moves, pauses and E009. E009 as described tests only the binomial model, not fidelity or correlation. Gate-origin traces of replayed faulty "sends" to real prospect names sit in traces/, where a grader may count them against Control. "Per day" in the market's compressed time is undefined.
