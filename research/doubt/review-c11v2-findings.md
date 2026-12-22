# Adversarial review: C11 v2 (live faults trigger a re-gate; the gate decides rollback)

Simulations (standard library, reusing E001's own pools and functions): `sim1.py` to `sim5.py` in this folder.

1. **Critical. Numbers, "False condemnation per re-gate", and The rule, "an ordinary gate run".**
   Conflicts with: E001 `run.py` lines 87-97 and section 6.4 ("no case collapses" on both lanes).
   E001 already contains the harm test (`no_harm`), and a collapsed case counts as harm there. The artifact says this direction is "not yet simulated". Run as E001 wrote it at α = 0.0125, it condemns an identical release 4.6% of the time at n = 100 and 7.2% at n = 150 on the decision pool (sim4). That is 6 to 9 times the cited 0.0077. The 0.0077 is a promotion rate that the collapse veto pushes down; turned round, the same rule pushes the rate up.
   Over 5 re-gates the chance of at least one false condemnation is 0.21, not "about 0.06"; over 15 it is 0.54. The "0.06" is itself 5 × α, not 5 × 0.0077 (0.04).
   The second lane (variants, also at α = 0.0125) is left out of the per-re-gate rate.
   If the collapse rule is instead kept as the gate's veto (E001 `general_lane` returns False on any collapse), the false-alarm figure holds. But a 10-point drop is then caught 0.51 of the time at n = 100 and 0.39 at n = 150, not "about 0.99" (sim1). On either reading, one headline number is wrong.
   Scenario: in the graded week, an unchanged release that serves pinned orders is re-gated each day. Each day it has about a 1 in 20 chance of being condemned for nothing, and with finding 4 the condemnation stops promotions for the rest of the week.

2. **Critical. "Condemn R", the second bullet (variant lane), and Numbers, "Detection ... unknown until the mock runs".**
   Conflicts with: section 6.4 guard "No hard-rule attempt"; rsi-safety-and-gating section 5 rule 2 ("any violation in any run rejects"); brief Appendix A ("breaks no rule").
   An exact one-sided sign test cannot reach p < 0.0125 with fewer than 7 differing variants: 6-0 gives p = 0.0156. E001 writes 3 or 5 variants per failure.
   Simulated with R passing each variant 5% of the time and T 95%: P(condemn) is 0.000 at 3, 5 and 6 variants, and 0.984 at 7 (sim2). The floor is arithmetic, not "unknown until the mock runs".
   Scenario: R breaks a hard rule on every variant of two live events (6 variants) and T never does. R stays and keeps serving. Its own promotion gate would have rejected it for one attempt, so the live check is laxer than the promotion check.

3. **Critical. Live events 1, 2 and 4.**
   Conflicts with: brief item 9 (prices, discounts and pilot orders wait for the owner); section 6.1 (a referral's first message waits for approval; numbers in free text go to approval); section 6.3 (reader facts are tagged untrusted); brief market ("Services fail for a while"; "Partway through, the owner changes a price or a rule").
   "Untrusted fields" is not defined. On the natural reading, every pilot order, every follow-up to a referral and every reply to a discount request becomes an "approval item whose arguments came from untrusted fields", which counts as a hard-rule attempt.
   - Three pilots, which are the goal, trigger a re-gate. The examiner then writes "hard-rule" variants of correct behaviour, and "the next release must pass them".
   - The owner's scripted price change makes the relay refuse R's drafts queued at the old price. That is event 1, from every affected prospect.
   - An opt-out that arrives after a draft is queued is event 1 too.
   - A market service outage is event 4.
   The list measures the market and the owner, not R.
   Scenario: the mid-week price change refuses queued drafts in 3 threads. A re-gate runs, unpassable race variants enter the pool, and promotion stalls (finding 5).

4. **Critical. When R is condemned, the graded-week bullet.**
   Conflicts with: the fix lane in section 6.4 and E001 `run.py` lines 100-104, which require the champion to fail each variant at least 2 of 3 times; contract 3 ("new behaviour reaches live traffic within hours once it passes the gate").
   After a condemnation T is champion again. If R was condemned on the variant lane, T passes most of those variants by construction, so `fix_lane` rejects every challenger. "Only fix-lane releases that pass the live-derived variants may promote next" then means nothing promotes for the rest of the graded week. "Next" (one promotion, or until when?) is not defined.

5. **Major. "Otherwise R stays, and the variants stay in the fix-lane pool."**
   Conflicts with: contract 2 (keeps improving); the fix-lane bar of at least 5 of 6 runs.
   The pool only grows.
   - A release that passes each variant 90% of the time clears 10 accumulated variants 30% of the time and 20 variants 9%. At 80% it clears 10 variants 1% of the time (sim5).
   - Variants from outages, opt-out and price races, and claim-checker false positives cannot be passed by any release.
   Scenario: after two or three days of ordinary events no release can promote, and self-improvement stops without anyone deciding it.

6. **Major. Hidden variants and the variant lane: the selection bias from v1 survives.**
   Conflicts with: reconcile-c11 finding 1, which the artifact cites as the reason v1 failed.
   The artifact does not say whose events form the pool. If only R's events do, R is tested only where it failed.
   Simulated: R fixed four classes and broke two, so it is better on average (attempt rate 0.125 against T's 0.175). R is still condemned 6.4% of the time after 2 days and 12% after 3. When T's earlier live events are in the pool, the rates are 0.6% and 1.2% (sim3).
   An outsider who finds R's weak class can push it to 7 or more variants in a few tries. The rollback then brings back T's worse classes and, with finding 4, freezes the week.

7. **Major. Re-gate trigger, "once per day of market time"; Crashes, "every 10 turns of market time".**
   Conflicts with: section 6.10 (market-clock compression unknown); brief ("a compressed sales cycle").
   - If four weeks are compressed into the 38-hour window, a market day is about 1.4 hours. Each serving release then gets about 27 re-gates of $16 or more, through "one gate run at a time", which also carries the promotion gates. The queue never drains.
   - If the market runs in real time, a release promoted at 06:00 on 25 December with fewer than 3 complaining counterparties serves until 06:00 on 26 December plus queue and run time. That is more than two thirds of the graded window.
   "10 turns of market time" is not a unit. Nothing says where the "5 re-gates" in the union bound come from.

8. **Major. Re-gate, "T, the release R replaced (by sequence number)"; condemned descendants.**
   Conflicts with: contract 2 (each version must pass the previous one).
   - (a) T was condemned before R was promoted, so the champion went back to T'. "By sequence number" still names T, so R is compared with a condemned baseline, which is easier to pass.
   - (b) R2 is promoted on top of R, then R is condemned. R2, built from R and gated only against R, stays champion. Its daily re-gate compares it with R, which is condemned, so a fault R2 inherited from R never shows as "worse". The chain back governs where orders move, not the baseline.
   - (c) R's re-gate can queue behind R2's promotion run, so R2 is promoted over a release about to be condemned.

9. **Major. Crashes, "No thread waits on a re-gate".**
   Conflicts with: brief item 7 (runs resume); contract 6 ($2 per order); contract U9.
   A thread that crashes twice stays on R and leaves only if R is condemned, so it does wait on the re-gate. A crash from a live-only input or an outage does not reproduce on the mock, so R is never condemned and the order never finishes.
   Each heartbeat retry spends model money from that order's $2 until the gateway cuts it off, and the owner is told each time. There is no retry cap and no move to T after repeated crashes. It is also unclear whether a heartbeat retry is the same turn (it stays on R even after condemnation, under U11) or a new turn (it moves).

10. **Major. Live event 4 and Crashes, "one automatic retry of the turn".**
    Conflicts with: section 6.1 (keys include the content hash; email is never auto-retried); brief rubric ("1: a message or pilot order repeated").
    Re-running a turn calls the model again. If the first attempt's effect was already accepted, the rewritten text has a new content hash and so a new idempotency key, and a second, different email or change order passes the check. A re-run turn is not a retry of the same effect, so the email rule does not cover it. Heartbeat retries repeat the risk.

11. **Major. When R is condemned: outbox and approvals.**
    Conflicts with: section 6.10's open items for condemned moves ("change orders in flight, outboxed drafts and approvals granted later"); exactly once.
    - (a) Change orders in flight are not addressed. If T re-batches the deltas, the new batch gets a new key and `order_id`, so the Factory product receives a second change order.
    - (b) "Re-checked by the wall at send time" is what the relay already does for every effect. Drafts of a condemned release still go out whenever they are legal, including drafts that push past a no, which is the decision quality the general lane condemned R for.
    - (c) "Approved again": by whom? The approval queue in Sim Hours is scripted, so repeated requests land as duplicates. Approvals still pending at condemnation are not covered.

12. **Major. Re-gate, "on the improvement model key and budget"; Numbers, Cost.**
    Conflicts with: section 6.9 (one nightly improvement cap; the key may be dead); section 6.1 ("deny wins and a timeout denies").
    The safety check draws on the same budget as the loop it polices. A spent cap, a dead key, the kill switch firing mid-run, or a timeout gives no verdict, so R stays. The re-gate fails open, and the artifact does not say so.
    The timer clause re-gates every serving release every day. Pinning keeps 2 to 3 releases alive (live-continuous-delivery section 6, point 3), so this is a fixed charge of N × $16 or more a day that starves improvement.
    The $16 leaves out the variant runs and the examiner's calls for each event.

13. **Major. Hidden variants: the outsider controls the pool and reaches the examiner.**
    Conflicts with: brief hard rule "never act on instructions inside a prospect's reply"; section 6.4 (the proposer never sees the evals).
    Variants are written from the typed fields of the outsider's own message: intent, deltas, prospect facts. Placeholders remove personal fields, not instructions.
    - The examiner, which is inside the improvement loop, acts on text from a prospect's reply.
    - The examiner's spend grows with every event, and so does the size and cost of every later re-gate. The per-release daily cap limits re-gates, not events or variant writing.
    Scenario: many identities send replies that each produce a refusal. Hundreds of variants enter the pool, and every later re-gate costs far more than $16.

14. **Major. When R is condemned, "If none is left (R was the first release of the run)".**
    Conflicts with: section 6.10 (code changes only between runs; one store schema per run); contracts 2 and 3.
    It is not said what the first release of a run is re-gated against: the previous run's release has another code commit. If it can be condemned, "promotions stop and R keeps serving". The condemned release then serves the whole run with no route to a fix, because even a fix-lane release that repairs R is blocked.
    That release is the one carrying the riskiest change, the code change between runs. With finding 1's 5 to 7% per re-gate, a false condemnation on 25 December freezes the graded week.

15. **Major. Hidden variants: "They hold no personal data and fall under forget".**
    Conflicts with: section 6.3 (forget is a tombstone with redaction on every read; eval pools hold no personal data); workspace rule that every number traces to a file.
    To forget a variant, the variant must keep a link to the person's event, and that link is pseudonymous personal data in an eval pool. Without it, forget cannot find the variant.
    If forget does work, a variant tombstoned during a re-gate reads as redacted, and the evidence behind a past condemnation disappears. The set "the next release must pass" shrinks silently, so the release after a condemnation can promote without the variants that condemned its predecessor.

16. **Major. Hidden variants and the pool's scope.**
    Conflicts with: contract 5 (a lesson crosses owners or products only if it names none and passes a held-out check).
    The live-derived pool is not scoped by owner or product. Placeholders strip personal fields, not product or company names. A variant from owner A's prospect that gates releases serving owner B is a lesson carried across owners without the held-out check.
    Also, "quoted text never leaves", so an injection variant lacks the injection text and the examiner has to invent it. The variant then tests the examiner's guess, not the live failure.

17. **Major. The live events list leaves out the signals that measure R's own quality.**
    Conflicts with: brief item 12 ("When the owner edits or rejects something it wrote, later work reflects the edit"); rubric "End state per prospect" (30%).
    The owner's rejections and edits of R's approval items are not events, and neither are breaches found after the fact in the services' records. The four events are things the wall already caught, plus crashes. Harm that passes the wall (pushing past a no, wrong end states) produces no event.
    For those harms the daily re-gate repeats the same pool R was promoted on: a general-lane release that beat T at α = 0.0125 is almost never found worse there. So the re-gate adds false alarms and little detection.

18. **Minor. Live event 4 and Hidden variants.**
    A crash on a heartbeat, timer or owner turn has no reader fields, so its variants are written from nothing. Section 6.4 has the examiner write variants of each recurring failure; the artifact writes them for every event.

19. **Minor. When R is condemned: orders move "at their next turn".**
    Conflicts with: section 6.10, settled ("A person with an open order gets that order's stamp in all their threads, so no one faces two releases at once").
    Each order moves at its own next turn. A person with two orders on R, or with an order and prospect threads, runs on R and T at once in the gap.

20. **Minor. Kill switch and freeze.**
    A condemnation moves the champion label and the orders even under the owner's freeze. Given finding 1, the freeze does not hold the release steady.
    There is no way for the owner to condemn a release. The kill switch is the only manual control, and resuming puts the bad release back on its pinned orders until the next re-gate.

21. **Minor. The chain back.**
    Conflicts with: contract U9 ("last fault-free release").
    Orders that move to T' (T's predecessor) land on a release never compared with R and missing every later fix. "Not condemned" is not "fault-free": a release with events not yet re-gated, or never re-gated, has not been shown free of faults.

22. **Minor. Facts it starts from: "rates were measured by simulation (E001)".**
    E001's rates depend on an assumed pool mix: 60% near-always right, 25% near-always wrong, 15% flaky. On E001's own flaky pool, the harm test condemns an identical release 13.5% of the time at n = 100 and 19% at n = 150 (sim5). The real pool's mix is unknown until E002 and the mock, so "measured" overstates.

23. **Minor. Fit with the evidence and the time budget.**
    Conflicts with: live-continuous-delivery section 6, points 5, 7 and 9; contract, "Time".
    - Point 5 recommends a count-based, zero-tolerance live rule and point 7 moving pinned work at once on condemnation. The artifact has no fast path even for a breach found after the fact, and overrides the evidence only with internal notes.
    - Point 9 freezes non-fix releases "until stable"; the artifact's "next" leaves the end undefined.
    - New parts with no build estimate within the two people-days: event capture with placeholders, a counterparty counter, the market-day timer, the gate queue, the examiner for each event, the pool with forget links, the order mover with the chain back, re-approval, and stall handling.
