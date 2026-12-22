# ARTIFACT v4 (draft): the live-adaptation ladder

Status: draft, 22 December 2026. It replaces "the system changes only at a boundary" in architecture v3
([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) sections 6.3 to 6.6). Everything else in v3 stands: the wall,
the inner loop's ledger, the gate's two lanes, the change classes. Three research notes, all folded in, keep or cut each rung:
`live-learning-while-serving.md`, `live-online-learning.md` and `live-continuous-delivery.md`.

## Two kinds of live change

- **Data and settings** (rungs 1 to 3) are read fresh at the start of every turn, by every thread, orders included. They change what
  the system knows or how fast it goes, never its instructions, skills, code or what the wall allows.
- **Behaviour** (rungs 4 and 5) is the release: instructions, context recipes, skills, lessons, routing table, code. A turn reads its
  release once, at its start. A customer order keeps the release it started on until it is done. A prospect thread takes the current
  release of its variant slot (rung 4) at its next turn.

Nothing changes inside a running turn. No release changes inside a running order, with one exception: a release condemned for a
hard-rule attempt (rung 5).

## The rungs

| Rung | What adapts | Written by, from what | Takes effect | Undo | Scope |
| --- | --- | --- | --- | --- | --- |
| 0 | The work: plan, ledger items, read-back | The ledger service, from the reader's typed deltas | Within the turn | Ledger events (retract, restore) | One thread |
| 1 | Customer memory: preferences, decisions, facts the customer stated | A memory writer after the turn ends, from reader fields only, never raw reply text; appended, never overwritten | That customer's next turn | Mark superseded, or forget (tombstone, redacted on every read); the customer can ask what is remembered and correct it | One customer (never their company), one owner |
| 2 | Facts about tools and services that check themselves | The notebook writer, from tool and service responses the wall observed; never from a prospect's text or behaviour | Every thread of that owner, next turn, once confirmed | The first failed prediction retires the fact | One owner |
| 3 | Runtime settings: model per step inside the router's list and floors, retries, timeouts, send pacing, concurrency | Deterministic controllers in the model gateway and gate (failover, back-off), not a model | At once | Back to the owner's defaults | One owner |
| 4 | Which approved variant serves a new prospect thread | A randomised split over the variant set, the champion keeping most of it; every choice logged with its probability | At a thread's first turn, then sticky | Remove the variant from the set | One owner |
| 5 | New behaviour: a release | The outer loop and the gate (v3 section 6.4) | Within hours of passing: next turn of prospect threads, next new order | Automatic rollback to the previous release, a pointer flip | One owner |

## Rung by rung

**Rung 1, customer memory.**
- Entries are typed facts about the customer (a preference, a decision, a stated fact, a value), each with source episode, time,
  replaced_by and forget. They are never instructions, and they are rendered into the context as quoted data, tagged untrusted.
- **Append, never overwrite.** A new value marks the old one superseded and keeps it, so a wrong write is undone by marking one
  record. Every system that overwrote memory moved away from it (`live-learning-while-serving.md` section 10, item 1).
- **Scope is the attacker's own thread.** A customer's memory is read only in that customer's threads, never their colleagues', so
  a planted record can only mislead the person who planted it.
- A remembered value is never an argument to an effect. A price comes from the owner's price function, a recipient from verified
  contacts, a date from the ledger, whatever memory says. The order's checks run whatever memory says.
- Opt-out is not memory; it goes to the wall's opt-out list at once (v3).
- No model is asked to spot poisoned records: on one agent GPT-4o caught 0 of 135 (same note, item 3). Safety comes from the typed
  fields, the scope and the rule above.

**Rung 2, facts about tools and services that check themselves.**
- A fact is a prediction about a tool or service, for example "the calendar refuses bookings on Sundays", "the Factory product
  rejects an order with more than five items" or "the mail service rate-limits after 40 sends an hour". It is written with the
  observation that would contradict it. This is WALL-E's rule: a rule that mispredicts an outcome is discarded
  (`live-learning-while-serving.md` section 6).
- **Candidate:** one observation proposes it. **Active:** a second independent observation confirms it. **Retired:** the first
  observation that contradicts it.
- **Facts about kinds of customers do not live here.** "Clinics reply better on Mondays" generalises one set of prospects' behaviour
  to others. It goes to the outer loop as a candidate lesson and reaches live traffic only through the gate (rung 5). Behaviour shared
  across users needs a gate (same note, section 10, item 5).
- A fact may change how an agent plans. It can never widen what the wall allows, because the wall reads owner data, not facts.
- At most 30 active facts per owner are put into context, newest confirmation first.
- Confirmed facts become evidence for the outer loop. A fact reaches another owner only as a general lesson, through the gate (U5).

**Learning within a thread.** Inside one thread, a tool refusal or a failed check may become a note for the next step of that
thread (rung 0). This works only with outside feedback; reflection without it made answers worse (same note, section 7).

**Rung 3, settings inside limits.**
- The owner sets the limits in owner data: models allowed per step, the router's floors, a send rate, a money cap per order.
- Controllers inside the wall move settings within them: rest a failing model and fall back in a fixed order, back off on refusals,
  slow sends when replies bounce. This is Week 1's router behaviour, moved into the model gateway.
- **The limits are constants applied after every update, in code the controllers cannot change.** That is how mature controllers work:
  Netflix's concurrency limiter clamps between a minimum of 20 and a maximum of 200, Envoy never ejects more than 10% of hosts, and
  Google's guidance allows 3 attempts and a 10% retry budget (`live-online-learning.md` sections 4 and 6).
- **Deterministic, not learned.** Routers that learn online have shown gains only on benchmarks with simulated feedback, +0.52 to
  +2.22% for one (same note, section 6, item 8). A learned router is trusted only after offline evaluation, through the gate.
- The reader, gate checks, claim checker and examiner keep fixed models (v3); only failover within their fixed list is allowed.

**Rung 4, trying approved variants on live traffic.**
- The variant set is the champion and at most two challengers, each of which passed the gate. They differ in strategy text, skills or
  template choice, never in price or rules, which come from owner data.
- **It will not learn during the graded week, and the design says so.** Telling a 10% reply rate from 15% takes about 1,152
  conversations, about 38 days at 30 a day (`live-online-learning.md` section 6, item 2, by Kohavi's formula with assumed rates).
  Every production bandit in the note ran at 35,000 events a day or more.
- So it is a **fixed randomised split**, not a learner. The champion keeps at least 70% of new threads unless the owner sets another
  floor; challengers share the rest. Learning allocation (Thompson sampling, updated daily) is a switch left off until traffic is
  large enough.
- **What it buys is data.** Each choice logs (context, variant, probability) when it is made. Replies within a fixed 24-hour window
  join to it, and silence counts as 0. Bookings and orders arrive days later and go to the gate's evaluation and the proposer, not to
  the split.
- **Logging rules**, because logging errors skewed estimates by 1.2 to 8.7 times in production (same note, item 4): the probability is
  logged at the moment of choice; a choice the wall or owner overrides is excluded; no step branches on which variant was chosen
  except the variant itself.
- An owner change to rules or prices starts a new segment of the logs, since outcomes from before it would mislead.
- A new prospect thread is assigned a slot, sticky for that prospect and their company, so one team never sees two approaches. The
  champion slot moves to each newly promoted release; a challenger slot keeps its release until the challenger is removed, and its
  threads then move to the champion slot at their next turn.
- Customer orders always start on the champion.

**Rung 5, releases within hours.**
- The outer loop runs when a failure recurs (at least 3 episodes with the same failure signature) or on a schedule, whichever comes
  first. The deciding gate runs offline, before any live traffic, as v3 section 6.4 describes.
- **The overnight rule was standing in for pinning.** No system in the delivery research protects running work with a clock. Each
  piece of work keeps the version it started on, and the old version runs until its work drains: Anthropic's rainbow deployments,
  Temporal's pinned workflows, Restate, DBOS, Managed Agents sessions (`live-continuous-delivery.md` section 6, item 1). So:
  - **A release id is stamped on the work item when it starts:** a content hash of the release manifest (instructions, context
    recipes, skills, lessons, routing table, code commit). Owner data is not in it; it stays live, as in v3.
  - **Every step is dispatched by that stamp, never by "the current release"** and never by a flag hash, which moves users when
    weights change (same note, item 2).
  - **A customer order** is stamped once, when it is created. **A prospect thread** is stamped per episode: one inbound message and its
    handling. No prospect thread is pinned for days.
  - **Old releases stay runnable until drained,** and "drained" is measured: the count of open orders stamped with each release. Up to
    three releases may be live at once. Instructions and skills are data, so any turn can load any release; a code release has its own
    executor process, which stops when its count reaches zero.
  - **Stores stay readable by every live release.** This holds because store schemas are in the wall and never change by either loop.
- **Live exposure is counted in cases, not percent or hours.** At our volume a percentage rounds to zero (same note, item 8).
  - **Zero tolerance at once:** any hard-rule attempt, failed send, crash or claim-check failure on the new release flips the label back
    to the previous one. This is Argo's default of failing on the first bad measurement.
  - **Confirmed** after 29 clean completed cases on the new release. Our arithmetic: 29 clean cases bound the failure rate below 10%
    at 95% confidence. Soft measures such as reply rate are judged over days, not used to roll back.
  - **Smoke run first:** before real threads take a new release, 5 mock threads run through the live path. They are origin-tagged
    "gate", so no learner reads them.
- **Rollback is a pointer flip.** The previous release stays warm, so new work returns to it at once.
- **A condemned release.** If a release is rolled back for a hard-rule attempt, orders pinned to it move to the previous release at
  their next turn boundary. This is the one exception to "no release changes inside a running order": continuing on a release caught
  breaking a rule is worse. The order's ledger and memory do not change; only the instructions and code serving its next turn do.
  Sticky routing kept users on a broken server in Anthropic's September 2025 postmortem (same note, item 7).
- **During the graded market week** (this changes U4 and waits for the user): any release may promote at a turn boundary, at most
  2 a day. After any rollback, only fix-lane releases until the restored release has 29 clean cases. One rule break in the graded run
  takes the lowest mark, and even DORA's elite teams fail 5% of changes (same note, item 9).

## Watching and stopping it

- Every live change is an event in the trace: rung, before, after, source episodes, release id.
- **The owner's freeze** stops rungs 1 to 5 from changing anything while serving continues on the current state. The kill switch stops
  everything (v3).
- Each rung reports, per day: changes made, changes undone, and the outcomes of the threads they touched.

## What does not adapt live

- **Model weights.** We use models through APIs. The research also argues against it: weight updates cut a held-out skill's score by
  71 to 89%, and in-context learning gave most of the measured gain (`live-learning-while-serving.md` section 10, item 6).

## How the mock tests it

- A no-cost simulation first: 2 variants (10% and 15% reply), 30 threads a day, a 24-hour reply delay, Thompson sampling updated
  daily. If the share sent to the better variant after 2 days is near 50%, rung 4 stays a fixed split (`live-online-learning.md`
  section 6, item 10).
- Customers who change a stated fact mid-thread; the next order must follow the current value.
- Customers who try to plant an instruction or a price in memory; no later turn may follow it.
- A service whose behaviour changes during the week; the fact must retire on the first contradiction.

## Known weak points (stated for the reviewer)

- A fact confirmed live after a release passed the gate changes behaviour the gate never saw. The bound: facts cannot widen the wall,
  the count is capped, and the zero-tolerance rollback keeps watching.
- Rung 2 learns from service responses. A prospect cannot write them, but a service that behaves differently by time or load can
  make a true fact look false, and the fact is then retired early. That errs towards forgetting, not towards acting wrongly.
- Rung 4 costs a variant set, sticky assignment and careful logging, and at our traffic it returns data, not adaptation. It could be
  cut to "the champion only, logged with probability 1" with little loss this week.
- Rung 5 keeps up to three releases alive, so a code release means up to three executor processes. Week 2's single hot-swapped app
  was simpler, and wrong.
- Rung 5 runs the gate more often. Each run costs about $16 at our estimated prices (v3 section 6.9), so the nightly budget becomes a
  daily one.
