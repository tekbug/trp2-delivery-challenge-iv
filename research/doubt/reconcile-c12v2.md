# Reconcile: doubt review of C12 version 2, live service facts

Reviewer input: the contract, the brief's text copy, [c12-v2-service-facts.md](c12-v2-service-facts.md), C15 where C12 depends on it,
section 6 of the synthesis, four evidence notes, and the two doubt files the artifact cites. Findings:
[review-c12v2-findings.md](review-c12v2-findings.md); simulations `review-c12v2-sim_state.py` and `review-c12v2-sim_state2.py`, outputs
`review-c12v2-sim_state_output.txt` and `review-c12v2-sim_state2_output.txt`.

Counts: 26 findings (3 critical, 16 major, 7 minor). All valid; 0 noise, 0 contract misreads. Cross-model review deferred (U6).

**The finding that decides it (4).** The market's error windows fail a share of calls (`rate_bp`), not all of them. In the reviewer's
simulation at a 50% share, a shared up/down state with one probe delays effects 723 seconds on average, against 151 seconds when each
effect retries itself under C15 (and 1,487 seconds if the backoff is not reset on "up"); it flips down and up 10 times a window
(`review-c12v2-sim_state2_output.txt`). One effect that always fails at the head of the queue leaves 611 of 623 effects unfinished
(finding 3). The shared state saves calls only in total outages, which our traffic does not need to save. So the live environment fact
added in version 2 makes the market's faults worse.

**What is left live about the environment.** Reading the world's current state before acting (rule 5), and per-thread notes (rule 3).
Nothing a thread learns about a service reaches another thread live. That narrows the shape the user approved ("facts about the
environment" adapt live), so it goes to the user.

**Other actionable corrections**, kept for the build: an unknown answer code counts as "unknown" and is retried with the same key, never
as a refusal (finding 1, critical); text from the approval queue is untrusted like any service answer, and a rule stated in free text
never becomes owner data by itself (finding 2, critical); timeouts are set above the market's 10-second slow windows (17); counters
are keyed by owner and product (12); the release's reaction to a down service is a gate case (18); reservations have a release rule
(19); the Envoy citation supported none of the numbers (20).

| # | Sev. | Finding, in short | Class |
| --- | --- | --- | --- |
| 1 | crit | Unknown codes counted as refusals send twice | Actionable |
| 2 | crit | Owner rules from approval-queue text can carry injected text | Actionable |
| 3 | crit | One always-failing head of queue blocks the operation for the run | Actionable: the shared state is dropped |
| 4 | major | Partial windows: the shared state delays more than per-effect retries | Actionable: the shared state is dropped |
| 5 | major | Fit with C15 undefined | Actionable: dropped |
| 6 | major | No clock defined | Interface |
| 7 | major | Reads have no probe | Actionable: dropped |
| 8 | major | Injected text in typed fields | Actionable: schema failures are our-fault reads, not outages |
| 9 | major | Queued drafts go out stale | Actionable: a newer inbound message supersedes a waiting draft |
| 10 | major | A stale head starves the queue | Actionable: dropped |
| 11 | major | Re-planning after a refusal breaks C15's identity | Actionable (C15's business keys) |
| 12 | major | Counter not keyed by owner and product | Actionable |
| 13 | major | Notices and cycles unbounded | Actionable |
| 14 | major | A notice is not an approval request | Interface |
| 15 | major | Hidden rules learned by breaking them | Actionable: asking first is the inner loop's skill; refusals are a fallback |
| 16 | major | Business rules filed as our fault | Actionable |
| 17 | major | A slow window becomes an outage | Actionable |
| 18 | major | The reaction to a down service is never gated | Actionable |
| 19 | major | Slot reservation underspecified | Actionable |
| 20 to 26 | minor | Envoy citation, "two in a row", thread isolation, crash survival, outsiders, notices, estimate | Actionable |
