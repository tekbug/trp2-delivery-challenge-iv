# ARTIFACT v4.1: the live-adaptation ladder

Status: second draft, 22 December 2026, after doubt cycle 1 on [artifact-v4-ladder.md](artifact-v4-ladder.md) (31 findings,
[reconcile-v4.md](reconcile-v4.md)). It replaces "the system changes only at a boundary" in architecture v3
([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) sections 6.3 to 6.6). The wall, the ledger and the gate's two
lanes stand. Where this draft changes a v3 rule, it says so. Evidence: `live-learning-while-serving.md`, `live-online-learning.md`,
`live-continuous-delivery.md`.

## The unit of work, and what a release is

- **A turn** is the handling of one trigger: an inbound message, a heartbeat follow-up, an approval result, or a timer. One turn runs
  at a time per thread (v3's inbox ordering). A wait for approval ends the turn; the approval result starts a new one. An approved
  effect is executed by the wall exactly as approved (content hash), whatever release is current then.
- **A release** is behaviour: a manifest of instructions, context recipes, skills, lessons, the routing table with each step's listed
  fallbacks, and the code commit. Its id is the manifest's content hash. A turn is stamped with a release id when it starts, and every
  step of the turn is dispatched by that stamp, never by "the current release".
- **A customer order** is its own work item, stamped once when it is created. Every turn of a thread with an open order runs on the
  stamp of its oldest open order. A second order in the same thread opens its own order thread.
- **A prospect thread** with no open order takes the champion at the start of each turn.
- **Data and settings** (rungs 1 to 3) are written by wall services with fixed code and models. A release cannot change how they are
  written. Each episode record stores the release id and the fact-store version the turn saw.

Nothing changes inside a running turn. No release changes inside a running order, except when its release is condemned (rung 5):
then the order moves to the last fault-free release at its next turn (the owner's decision U9).

## The rungs

| Rung | What adapts | Written by, from what | Takes effect | Undo | Scope |
| --- | --- | --- | --- | --- | --- |
| 0 | The work: plan, ledger items, read-back | The ledger service, from the reader's typed deltas | Within the turn | Ledger events (retract, restore) | One thread |
| 1 | Customer memory: typed preferences, decisions and stated facts | The wall's memory writer, after the turn, from reader fields only | That contact's next turn; never an order's contents | Superseded by code, or forgotten; a verified contact can ask what is remembered | Owner scope, keyed by contact |
| 2 | Learned service responses: typed predictions of a service's typed refusal | The wall's notebook writer, from typed fields of services we operate or contract | At the tool boundary, at once, once active | Retired by the first contradicting probe | One owner (a recipient domain, where the outcome depends on it) |
| 3 | Retries, timeouts, send pacing, concurrency, which models rest | Deterministic controllers in the wall | At once, within wall constants | Back to defaults | One shared service account |
| 4 | Off this week (U10): every turn logs its release with probability 1 | — | — | — | — |
| 5 | A release | The outer loop and the gate (v3 section 6.4) | Within hours: new prospect turns at once, new orders after a small first exposure | Automatic rollback to the last fault-free release | One owner |

## Rung by rung

**Rung 1, customer memory.**
- An entry is (contact, field, value) with source episode, time, replaced_by and forget. It is data, rendered as quoted context tagged
  untrusted, never an instruction.
- **History is kept, and superseding is done by code.** A new value for the same (contact, field) supersedes the old one, which is kept.
  No model picks which record to supersede. Systems that keep history invalidate instead of deleting (Zep, Mem0's graph variant,
  Adaption), and Mem0 dropped its update and delete steps in 2026; Letta, LangMem and A-MEM still overwrite
  (`live-learning-while-serving.md` sections 3 and 10).
- **Memory never changes an order.** An order's contents come only from its ledger. When a new memory entry conflicts with an open
  order of that contact (for example "we've moved to blue branding" while the ledger says red), the order's thread asks the customer,
  and the ledger changes only through a delta confirmed there (v3 section 6.2).
- A remembered value is never an argument to an effect: prices, recipients and dates come from owner data, verified contacts and the
  ledger.
- Quoted and forwarded text is stripped by code before the reader (v3), so it never writes memory.
- The memory read-out goes only to a verified contact on the authenticated channel, the same authority that may change an order.
- No model is asked to spot poisoned records: on one agent GPT-4o caught 0 of 135 (same note, section 10, item 3).
- Customer memory is declared in the agent records as owner scope keyed by contact, so the brief's three scopes stay three.

**Rung 2, learned service responses at the tool boundary.**
- **What a fact is.** A typed predicate over a request's fields, predicting a typed response code from a service we operate or contract:
  the calendar API, the mail provider's own API errors, the Factory API. Example: `calendar.book(day = Sunday) → refused:closed_day`.
- **What never becomes a fact:** content written by a counterparty (bounce text, auto-replies, calendar RSVP comments, web pages,
  research output), free text from any response, and rates, latency or load, which belong to rung 3. A delivery outcome that depends
  on the recipient (a domain that bounces) is scoped to that recipient domain.
- **Where it acts: the tool boundary, not the prompt.** A request matching an active fact gets the predicted refusal back at once, in
  the service's own error shape. The release sees what it would have seen from the service, and the gate tested how releases handle
  refusals on the mock. No fact enters a prompt.
- **Probes keep it honest.** One in five matching requests, and at least one a day, goes to the real service anyway, through the wall as
  usual. That is how a fact the agent would otherwise avoid can be contradicted (WALL-E discards rules that mispredict an observed
  outcome, same note, section 6).
- **Lifecycle.** Candidate after one observation. Active after a second one from a different thread and a different counterparty, at
  least an hour later, while the service's error rate is at its normal level (so one outage cannot confirm a fact). Retired by the first
  contradiction. Re-activated only by two fresh confirmations.
- **Attribution.** Each observation records the release whose request produced it. When a release is rolled back, facts that rest only on
  its observations go back to candidate.
- Facts about kinds of customers do not live here; they go to the outer loop as candidate lessons and reach traffic only through the
  gate. Between runs, active facts also feed the mock (the `twin.real` habit).

**Rung 3, settings inside wall constants.**
- **What adapts:** retries, timeouts, send pacing, concurrency, and which models are resting. The Week 2 router already rests a failing
  model for 60 seconds, doubling to 900, and passes it over only while a model at least as strong is awake
  (`delivery-challenge-iii/router/policy.yaml` lines 25 to 31). Whether that code is ported into the gateway or reused is experiment C3.
- **What does not adapt:** which models a step may use. The release's routing table lists each step's model and fallbacks. A model that
  fails mid-turn ends the turn; the turn is retried from its checkpoint on the next listed fallback, with the same stamp, and effects
  already in the outbox are not repeated. The gate runs a forced-failover slice of 20 cases for each listed fallback.
- **No fallback for the wall's models** (reader, claim checker, gate checks, examiner). If one fails, the check denies, as a timeout
  does in v3, and the turn waits.
- **Constants:** the $2 cap per order and the router's floors are wall constants. The owner may set tighter limits, never looser.
  Controllers are keyed per shared service account, across owners. Limits are applied after every update, in code the controllers
  cannot change, as in Netflix's concurrency limiter, Envoy's 10% ejection cap and Google's 3 attempts and 10% retry budget
  (`live-online-learning.md` section 4).

**Rung 4, off this week (U10).**
- Every turn logs (context, release, probability); with one champion the probability is 1, so the format is ready.
- **Why off.** Telling a 10% reply rate from 15% takes about 1,152 conversations at a 50/50 split, about 38 days at 30 a day
  (`live-online-learning.md` section 3.4, Kohavi's formula with assumed rates), and about 1,371 at 70/30. Every production *result* in
  the note came at 35,000 events a day or more.
- **Rules for turning it on later:** the unit of randomisation is the company (free-mail domains per person), with the probability
  logged per company assignment; a choice the wall or owner overrides stays in the evaluation logs with outcome "refused" and is left out
  only of a learner's training; a challenger must have passed the gate against the current champion; a new champion clears every
  challenger; zero tolerance (rung 5) applies to challengers.
- Before turning it on, a no-cost simulation reports the distribution of the share sent to the better variant over 5,000 runs at days
  2, 7 and 30.

**Rung 5, releases within hours.**
- **Trigger.** A failure signature in at least 3 episodes from at least 3 different counterparties, or the schedule. The examiner writes
  hidden variants from the reader-field signature, never from raw text. Cycles are capped by a daily improvement budget (Q1) and at most
  4 a day.
- **The gate runs offline, before any traffic** (v3 section 6.4). The clock boundary was standing in for pinning: no system in the
  delivery research protects running work with a clock (`live-continuous-delivery.md` section 6, item 1).
- **Data releases go live within hours.** Old releases stay loadable while any open order is stamped with them; they are data, so there
  is no cap. **Code releases stay at a restart with no order open, as in v3.** Running several executor versions at once is not built
  this week.
- **Small first exposure, counted in cases** (same note, item 8). A smoke run of 5 mock threads goes first, using the live executor with
  mock services, mock credentials and separate stores, origin-tagged "gate", and left out of every count and of rung 2. The new release
  then serves new prospect turns; new orders start on it only after 10 clean prospect turns on it.
- **Zero tolerance, attributed, at every age of every live release:**
  - *A release-own fault rolls back at once:* a crash in release code or plan (provider errors and timeouts are rung 3's); an effect the
    wall refuses on a never-rule when the refused argument came from trusted state; a claim-check failure on text with no
    untrusted-sourced span, confirmed by a second independent check; an order whose outside state disagrees with its ledger at done, on a
    change the release made.
  - *An outsider-provoked refusal never rolls back:* a referral, a requested discount, injected text. That is the wall working. It is
    logged and counted per release, and becomes a fix-lane candidate.
  - The rollback target is the most recent release with no release-own fault. It stays loaded.
- **"Confirmed"** after 29 clean cases is a reported bound: the failure rate is below 10% at 95% confidence, if cases are independent.
  They are correlated by company, so the bound is optimistic. It changes nothing operationally, and watching never stops. The hard
  rules rest on the wall; live counting only catches gross faults.
- **A condemned release** is one with a release-own hard-rule fault, or two crashes on the same order. Its pinned orders move to the
  rollback target at their next turn (U9). Run scratch is discarded; the order resumes from its ledger and the checkpoint of its last
  completed step; the target release re-plans from there. The ledger and memory do not change.
- **Purpose keys (changes v3 section 6.1, for every effect):** an effect is blocked if an effect with the same purpose key (thread,
  effect kind, ledger items or campaign step) was already sent or is unknown, unless the ledger version has changed since. So re-drafting
  under another release cannot send the same thing twice with different words.
- **During the graded market week** (U4): promotion at any turn boundary, at most 2 a day; after any rollback, only fix-lane releases
  until the restored release has 29 clean cases, about a day at 30 a day, which will cover most of the 38-hour run.

## Watching and stopping it

- Every live change is an event in the trace: rung, before, after, source episodes, release id, fact-store version.
- **The owner's freeze stops learning, not safety.** It stops rung 2 activations, rung 5 cycles and promotions, and rung 4 if it is ever
  on. Rollback, condemnation, rung 3 controllers, fact retirement and probes, memory written from what customers say, and forget and
  correct requests all continue. The kill switch stops everything (v3).
- Each rung reports, per day: changes made, changes undone, and the outcomes of the threads they touched.

## What does not adapt live

- **Model weights.** We use models through APIs. The note also finds weight updates cut a held-out skill's score by 89% (full
  fine-tuning) and 71% (LoRA), against 11% for the paper's own sparse method, and in-context learning gave most of the measured gain
  (`live-learning-while-serving.md` section 10, item 6).

## How the mock tests it

- Rollback fires on a planted release-own fault, and does not fire on a referral, a discount request or injected text (the control).
- A condemned order with a pending change order moves to the last fault-free release, with nothing sent twice.
- A smoke run leaves the live stores, counts and facts untouched.
- A memory entry that conflicts with an open order asks the customer and leaves the ledger unchanged until they confirm.
- Counterparty bounce text never becomes a fact; the same refusal as a typed service error does (the control).
- A service changes its behaviour mid-week; a probe retires the fact.
- Customers change a stated fact mid-thread; customers try to plant an instruction or a price.

## Build, against two people-days

- **Needed for the graded run:** stamping and dispatch by stamp for data releases; attributed zero-tolerance rollback; purpose keys;
  rung 1 typed memory; rung 3 as Week 2's rest rules; the freeze; probability logging.
- **If time allows:** rung 2 with probes; rung 5 cycles within hours; the smoke run; condemned handling.
- **Not this week:** rung 4's split; code releases on several executors.

The second group depends on v3's tier 1 (the wall, the ledger, the mock) leaving time, which is not likely.

## Known weak points

- A release meets a fact-store version the gate never saw. The bound: facts act only as predicted refusals in the service's own shape,
  the gate tested refusal handling, probes keep facts honest, and every episode records both versions.
- Attribution is a classification and can err. A release that follows injected text produces refusals counted as outsider-provoked, so
  it is not rolled back; only the fix lane catches it.
- The 29-case bound is loose and assumes independence. In the graded run at most one release can reach it, and after a rollback the run
  is mostly fix-lane only.
- Gate cost: about $16 a general-lane cycle and about $28 a code-lane cycle (150 × 5 × 2 × 2 = 3,000 calls); capped daily.
