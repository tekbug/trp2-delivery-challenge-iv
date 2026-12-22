# Reconcile: cycle 2 (one reviewer, whole of draft v2)

41 findings. Classes: ACT valid and actionable · TO valid trade-off · CM contract misread · N noise. "→ v3" names the section of
`research/rsi-architecture-synthesis.md` that carries the change. The reviewer's simulation scripts were checked and match draft v2's rules.

| # | Finding (short) | Class | What changes (→ v3) |
| --- | --- | --- | --- |
| 1 | Promotion rule promotes nothing on flaky cases, no-change releases 5-20% on stable ones | ACT | Replaced by a sign-test general lane and a hidden-variant fix lane, both simulated in E001 (→ 6.4) |
| 2 | Only the challenger re-runs to confirm a win | ACT | Fix lane: the champion must fail each variant 2 of 3 on its own runs; general lane tests both sides on the same runs |
| 3 | Rule 1 protects only cases the champion passed K of K | ACT | Sign test counts every case; a collapse check re-runs both sides |
| 4 | "Progress not below" is gameable and fights correct "declined" end states | ACT | Scored against the simulator's hidden truth of the right end state; progress dropped as a rule |
| 5 | Zero-attempt rule lopsided and blind to approval-queue injections and free-text claims | ACT | Attempts also counted from approval-queue items whose arguments came from untrusted fields and from claim-check failures; champion attempts raise an alert and a fix candidate |
| 6 | Cost per episode compared with the per-order cap | ACT | Cost per order, simulated end to end |
| 7 | Sealed pool run every cycle leaks | ACT | Sealed pool once per week, on the release that goes into the graded run |
| 8 | Ablation can delete a safety instruction | ACT | Instructions split: owner-rule text rendered from RULES.md (owner-only) and strategy text (learnable) |
| 9 | Bundles hide which change helped | ACT + TO | After a bundle wins, its parts are ablated on decision cases and each part's effect is archived |
| 10 | Caps, router floors, trace writer, origin tags, ledger, opt-out append live in executor code | ACT | A model gateway process (holds model keys, enforces caps, floors and model list, writes model-call traces) and wall services for ledger, traces and opt-outs (→ 6.1) |
| 11 | Candidate-code sandbox contradicts itself | ACT | Candidate code reaches only the model gateway and the mock; the scorer runs outside and reads end state from the mock; expectations are never mounted |
| 12 | Untrusted text can write owner data | ACT | Nothing from untrusted text becomes owner data; answers from the owner's people come in through the authenticated owner channel; a reply can opt out only its own sender |
| 13 | No trusted path for the owner's mid-week change | ACT + TO | Owner changes only through the authenticated owner channel (adapter); a quote sent at the old price goes to the owner, never silently honoured. The channel's shape waits for the contract |
| 14 | Claim and price checks are not deterministic | TO | Templates with code-filled slots; one bounded free-text slot checked by a separate-context claim checker; numbers or offer words in free text go to approval, not deny. Stated as not fully deterministic |
| 15 | Fixed reader schema starves the operator | ACT | Richer schema: question and objection text (quoted, tagged untrusted, given as data to a tool-less drafter), referral, prospect facts, owner-people answers; a second schema for web research (→ 6.1) |
| 16 | Opt-out keywords collide with "remove K, stop the banner" | ACT | Order threads and prospect threads differ: in an order thread change words are deltas; opt-out there needs explicit wording and blocks marketing only |
| 17 | Idempotency keys collide or are missing; re-formed batch doubles a change | ACT | Key = thread + effect kind + purpose id (ledger items or campaign step) + content hash; batch key from its delta-event ids; Factory `order_id` derived from it; an unknown batch blocks a new one |
| 18 | Unresolved and stale sends | ACT | Outbox items carry an expiry; the relay drops expired items for re-planning; unknown sends are reported, not asked of a simulated owner |
| 19 | Kill switch gaps | ACT | STOP also stops model calls at the gateway and ledger writes; opt-out additions still allowed; product one's in-flight build is a stated gap until its contract offers a cancel |
| 20 | The operator contract is not published | TO | The wall sits behind an adapter; credential mapping waits for the contract |
| 21 | Send caps reset per release | ACT | Caps per owner per day; contact frequency is a gate check |
| 22 | `claim_once` loses messages on a crash | ACT | Inbox with lease and completion (received → claimed → parsed → applied); key from sender plus normalised content hash, so a resend under another id is caught |
| 23 | Quoted text and message order | ACT | Deterministic quote stripping; deltas ordered per thread; a gap is held until filled or timed out |
| 24 | Reader cannot see ledger items | ACT | The reader is given the ledger's item list (our own data) to resolve names |
| 25 | Race before an irreversible step | ACT | No irreversible effect while the thread has unprocessed inbound messages or a pending change order |
| 26 | Denial counter trips on stale effects | ACT | Stale-ledger denials and outage timeouts do not count; counter per thread |
| 27 | "Done by state" not observable through Factory v1 | TO | Checked through what the contract exposes; item-level confirmation stated as a gap |
| 28 | In-flight limit per product; change orders exceed the cap | ACT | Per order; pilot spend is its own budget line |
| 29 | Pinning per trigger run changes the system mid-order | ACT | A customer order runs to completion on the release it started on; prospect threads pin per turn |
| 30 | Deltas carry no sender authority | ACT | Only the order's authorised contacts change it; others become a clarify to them |
| 31 | Environment understanding and own observability only on paper | ACT | Run-scope notebook facts usable within the run; mock updated from real runs between runs (shapes and timings only, the twin.real habit); derived views accepted by a static check |
| 32 | Owner edits and rejections not live | ACT | An owner edit is owner data at once; recent rejections in the thread are in the drafter's context |
| 33 | Recursion has about 1 bit a night | ACT | The proposer sees per-case dev results, ablation results and joined live outcomes; automatic rollback tripwires on the first live day |
| 34 | Regression cases must fail K of K; practice personas carried over | ACT | A regression case must fail 2 of 3; cases from traces are rewritten as invented personas |
| 35 | Assumes an overnight pause; clock undefined; gate competes for quota | ACT + TO | No pause means no promotion in the graded run; the contract's clock drives quiet windows; the nightly gate runs on its own budget |
| 36 | Face: nothing keeps owners apart | ACT | Opt-outs, memory, credentials and lessons partitioned per owner |
| 37 | Triggers, heartbeat, checkpoint and resume missing | ACT | Tier 1 of the build order |
| 38 | Cost undercounted | ACT | Gate on short decision cases; first paid step measures cost |
| 39 | Reuse overstated | ACT | Corrected list: what is new code and what is reused |
| 40 | Too much for the time | ACT | Build tiers restored; code self-improvement built after the basics |
| 41 | Minor (forget, judge, templates, A9 list, source brackets) | ACT | Forget redacts on read in traces and episodes; templates are owner data only; the change-class table and schemas join the owner-only list; sources cited per decision |

No finding was classed noise. Cycle 3 was not run on the whole design: the most serious finding (the promotion rule) was tested by
experiment instead (E001), which the skill counts as a stronger disproof attempt than another reading.
