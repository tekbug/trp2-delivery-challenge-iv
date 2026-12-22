# Reconcile: reviewer B (serving side), cycle 1

Classes: CM contract misread · ACT valid and actionable · TO valid trade-off · N noise.

| # | Finding (short) | Class | What changes |
| --- | --- | --- | --- |
| 1 | Ledger version checked once, not at the effect; approvals not bound to content | ACT | Effect request carries ledger intent-version and a content hash; gate and relay refuse if the items it touches moved; an approval binds to the content hash |
| 2 | Idempotency keys vs re-plans (duplicate or lost) | ACT | Key = thread + ledger item + effect kind + item revision; an effect in state "unknown" blocks re-planning that intent until reconciled |
| 3 | Delta parse not once per message | ACT | claim_once per message id (Week 2 pattern); parsing is idempotent per message |
| 4 | Delta types thin; no readback; no "cannot do" | ACT | Add clarify, restore, replace (atomic), cannot-do (checked against product registry); revise/retract must name an item; read back what was understood |
| 5 | In-flight long call: no cancel/compensate; four deltas become four change orders | ACT | Interrupt cancellable calls; debounce deltas into one change after a quiet window; "dropped but live" state with an undo action |
| 6 | Re-plan livelock; no close-out reserve; denial loops | ACT | Only customer deltas bump intent-version; close-out reserve; stop after 3 straight / 20 total denials |
| 7 | Stall counter misfires on silent prospects | ACT | "Waiting on outside" state, excluded from stalls |
| 8 | Recited ledger carries untrusted text; two readers with no precedence | ACT | One reader (merged with D4's); ledger holds structured fields, quoted text tagged untrusted and never recited raw; opt-out wins |
| 9 | Commitments expire; forget impossible in append-only stores | ACT + TO | Promises are ledger items; forget = tombstone + redaction on read, physical delete at compaction; no personal data in lessons (scope scan) |
| 10 | "Session" undefined | ACT | Pin unit = one trigger run; thread truth lives in the ledger; canary assignment sticky per prospect |
| 11 | Owner price/rule change mid-week vs D3 | ACT | Owner data is not part of a system version: read live at every gate check; each message records owner/product entry versions |
| 12 | Class 0 "tightening" unclassifiable and ungated | ACT | Remove class 0 for agent behaviour; only owner actions (kill switch, opt-out, owner data) apply at once; rollback = previous champion label, at the next trigger boundary |
| 13 | Kill switch does not stop the outer loop | ACT | STOP halts promotions and the outer loop too |
| 14 | "Not only nightly" contradicted by daily-cycle shadow | TO | In a 38-hour week only class 1 changes promote within the day; class 2-3 between days. Stated honestly |
| 15 | Per-record pins allow ungated combinations; lessons flip live | ACT | Pin a release manifest (all record versions, active lesson set, notebook, reader prompt); gate the manifest; lesson status changes make a new release |
| 16 | Several code versions over shared stores | ACT | One executor code version at a time, changed only between days; store schemas owner-only |
| 17 | Enforcement inside executor code that class 3 may change | ACT (most serious) | Gate is a separate process that alone holds mail/order/calendar credentials; executor holds none |
| 18 | Closed-set deny blocks referrals, counter-offers, bundles | ACT | Open-set arguments wait for approval (not deny); messages are templates with code-filled slots; bundle prices from an owner price function |
| 19 | Contact record poisoned by research | ACT | New contacts enter "unverified"; first contact to one needs approval |
| 20 | No re-check at send time; idempotency checked last | ACT | Relay re-checks STOP, opt-out, owner-data version, ledger version; idempotency first returns stored result |
| 21 | At-most-once is not exactly-once; sent log unverified | ACT + TO | Deterministic Message-ID, reconcile-then-send where the provider allows search; else at-most-once with owner ask, stated as a gap; effect list includes pipeline writes, bookings, launches |
| 22 | Opt-out by model alone; reader reachable by the loop | ACT | Keyword check first, unsure = opt-out; reader prompt, schema and model are owner-only |
| 23 | Single-agent rule can cut below 3 specialists; conversation agent breaks Rule of Two | ACT | Brief's lead + 3 specialists fixed; baseline rule applies to further splits only; agents never hold send tools, they propose to the gate |
| 24 | Shared resources (calendar, caps, capacity) unowned; ledger has four writers | ACT | Control plane owns calendar, caps, budget, capacity with compare-and-set; ledger service single writer, agents propose |
| 25 | Week 2 product's live repair comes back | ACT (user) | Ask the user: turn `repairs_while_live` off for the operator's pilots, or batch change orders |
| 26 | Product one's spend counted nowhere | TO | Pilot spend has its own budget line |
| 27 | Router file mixes floors and table; reuse undecided | ACT | Split policy: floors, ceilings, model list, judge family owner-only; per-step table learnable; reuse vs port by experiment |
| 28 | Mock reuse vs no-mirroring | ACT | Reuse the mock's machinery (duplicates, delays, odd envelopes), not real.json's learned shapes |
| 29 | Stretched citations | ACT | Fix citations; D2 needs an evolving-intent eval before it is trusted |
