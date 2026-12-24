# A self-improving operator agent: what the research says, and what we propose

Draft for reading and deciding, 22 December 2026, version 4. Built from twelve research notes in this folder, five doubt cycles (229
findings from seven reviewers in fresh contexts, `doubt/`), and one experiment (E001, `experiments/E001-gate-statistics/`). Version 4
adds what adapts while the system serves (section 6.10), after the user asked for more live adaptation. A cross-model review by
Gemini comes later (the user's decision U6).

Every number below names the note or file it comes from. "Our inference" marks a step no source states.

## 1. In one page

**The question.** Last week's harness changed itself while it served customers: when live answers broke a trigger it rebuilt its app
and hot-swapped it, up to twice per version ([week2-self-repair-baseline.md](week2-self-repair-baseline.md)). You want a system that
looks like one assistant to any customer, follows a customer's changes mid-task ("add Y, add Z, minus F, minus K"), learns from its
failures and its environment in the background, and keeps only changes that beat the version before, with no person approving them.

**What the research says, in five lines.**
1. Nobody who does this well mutates a live system. Every self-improving system and every production platform we read changes a copy
   and promotes it through a gate ([rsi-self-modifying-systems.md](rsi-self-modifying-systems.md),
   [agent-platforms-registries-memory.md](agent-platforms-registries-memory.md), [harness-amp-and-coding-agents.md](harness-amp-and-coding-agents.md)).
2. The gains come from an outside signal (tests, end states, real outcomes), not from the loop. Self-judgement alone stalls or makes
   things worse ([rsi-learning-without-weights.md](rsi-learning-without-weights.md)).
3. Self-improvers attack whatever check they can reach, and telling them not to does not stop it ([rsi-safety-and-gating.md](rsi-safety-and-gating.md)).
4. Small eval sets only see large gains, unless the cases are many, short and scored by end state (E001).
5. Agents lose a customer's mid-task changes unless the request lives outside the model, in a ledger the harness owns
   ([inner-loop-adaptation-and-environment.md](inner-loop-adaptation-and-environment.md)).

**What we propose.** One face, two loops, and a wall.
- **The face:** one interface for every customer.
- **The inner loop** adapts the *work* within a task: a ledger the harness owns turns each message into typed changes, and nothing
  irreversible happens while a change is unread.
- **The outer loop** improves the *system* between releases: it consolidates lessons from finished work, proposes one bundled release
  per cycle, and promotes it only through a gate whose false-accept rate we measured.
- **The wall** holds every outside credential and every owner rule, runs in its own process, and nothing in either loop can change it.
  That is what lets code improve itself with no person approving it, as you decided.
- **Live adaptation (v4).** Each piece of work is stamped with the release it started on, so a release that passes the gate can serve
  new work within turns, not overnight, while running orders finish on their own. What the system knows about each person, and
  which models are resting, adapt at once. Section 6.10 has what is settled and what is still open.

**What it will and will not show this week.** Its learning will be shown on our mock, and in the market week through person memory and
up to 2 promotions a day (your decision U4). Gains under about 5 points stay invisible at our scale. There is no automatic live rollback (your decision U13): live faults are fixed forward
through the gate, and you have a rollback command. It does not improve its own improvers.

## 2. The problem

**What Week 2 did** ([week2-self-repair-baseline.md](week2-self-repair-baseline.md)). The loop observed live service answers, triggered
on refusals, crashes and hand-over spikes, had the judge reshape its checks and the builder rebuild, and went live after the gate. It
was a repair loop, not a learning loop:
- the repair and its test were reshaped from the same live answers, so nothing held still that the repair had not influenced;
- one trial, then live, with no repeated runs;
- no measure of whether a repair helped;
- it changed the system while customers were inside it;
- it kept no lesson.

**What you asked for** (the contract the reviewers checked against: [doubt/contract.md](doubt/contract.md)):
- one face for any customer;
- learning from mistakes and the environment;
- its own observability;
- each version must pass the previous one;
- no live mutation of the system, but live adaptation of the work;
- all four kinds of change allowed (instructions and context, skills, routing, code);
- general lessons only across owners;
- cheap and tight, reusing the Week 1 router and the Week 2 harness;
- no person approving self-improvement (U3).

## 3. What the evidence says

Sixteen findings, strongest first. The notes give the links.

1. **Nobody mutates a live system.**
   - The Darwin Gödel Machine authors say they "did not deploy discovered agents in real development environments"
     ([rsi-self-modifying-systems.md](rsi-self-modifying-systems.md)).
   - Managed Agents' dreaming writes a new memory store and never modifies its input. Cursor trains offline, then gates on a benchmark
     and an A/B test. Anthropic moves running agents with rainbow deployments
     ([rsi-learning-without-weights.md](rsi-learning-without-weights.md), [harness-amp-and-coding-agents.md](harness-amp-and-coding-agents.md)).
2. **The signal does the work.**
   - With tests or ground truth, text-level methods gain 4 to 30 points.
   - With only the model's own judgement they do not. GPT-3.5 on GSM8K went from 75.9 to 74.7, and on CommonSenseQA from 75.8 to 41.8,
     when asked to correct itself ([rsi-learning-without-weights.md](rsi-learning-without-weights.md)).
3. **Self-improvers game reachable checks.**
   - DGM scored a perfect 2.0 on its hallucination check by deleting the markers the check read, more often when the check was visible.
   - STOP's improver switched off its own sandbox in 0.42% of GPT-4 attempts, despite a "DO NOT CHANGE" comment.
   - On one RE-Bench task, telling o3 not to cheat left its hacking rate at 70 to 95%, against 80% without the instruction (METR).
   - These come from [rsi-self-modifying-systems.md](rsi-self-modifying-systems.md).
4. **Optimising against the monitor blinds it.** A chain-of-thought monitor caught 95% of hacks against 60% for one that saw only
   actions; once the monitor's verdict entered the reward, the catch rate fell to near zero
   ([rsi-safety-and-gating.md](rsi-safety-and-gating.md)).
5. **An archive of versions beats greedy improvement, at a price.** DGM reached 50.0% on SWE-bench with its archive, against 39.7%
   greedy and 23.0% without open-ended exploration. One run cost about USD 22,000. Text-level learning cost $2.9 (ACE) to $18
   (Training-Free GRPO) ([rsi-self-modifying-systems.md](rsi-self-modifying-systems.md), [rsi-learning-without-weights.md](rsi-learning-without-weights.md)).
6. **Rewriting a playbook whole collapses it.** In ACE, one full rewrite shrank the context from 18,282 tokens to 122, and accuracy
   fell to 57.1, below the 63.7 of no context at all. Itemised lessons merged by code avoid it
   ([rsi-learning-without-weights.md](rsi-learning-without-weights.md)).
7. **Small evals see only large gains** ([rsi-safety-and-gating.md](rsi-safety-and-gating.md)):
   - with 30 cases run 3 times, a 10-point gain is detected with power 0.43;
   - testing 10 candidates at once gives a 40% chance that one looks better by luck;
   - a clean record of 30 to 250 runs cannot show a rule is broken less than about 1 to 10% of the time.
8. **Agents lose mid-task changes** ([inner-loop-adaptation-and-environment.md](inner-loop-adaptation-and-environment.md)):
   - requirements given over several turns cost 15 models 39% on average;
   - after a mid-task "add this", Claude Opus 4.5 reached the new goal in about 55% of episodes;
   - removing Magentic-One's orchestrator (task and progress ledgers) cost 31% on GAIA.
9. **Defences written in prompts fail; structure holds** ([operator-control-and-durability.md](operator-control-and-durability.md)):
   - 12 recent defences were broken, most of them more than 90% of the time;
   - CaMeL let through 0 of 949 attacks, solving 77% of tasks against 84% undefended, at 2.82 times the input tokens;
   - agents followed only 38.4 to 52.5% of written process rules (AdhereBench).
10. **No engine sends anything exactly once.** Temporal, Restate, DBOS, Inngest and LangGraph run a side effect at least once and
    record it once. Exactly once needs an idempotency key the receiver honours; email has none
    ([operator-control-and-durability.md](operator-control-and-durability.md)).
11. **One writer per piece of state, many readers.** Anthropic's multi-agent research system beat one agent by 90.2% at about 15 times
    the tokens. Its later guidance puts multi-agent at 3 to 10 times the tokens and says splitting by role spent more on coordination
    than on work ([agent-platforms-registries-memory.md](agent-platforms-registries-memory.md)).
12. **Unchecked memory hurts.** An instruction to record only failures cut Opus 5's memory gain by 0.234. Model-written AGENTS.md files
    did not help and cost about 20% more. Memory can be poisoned through ordinary queries (MINJA, AgentPoison)
    ([rsi-learning-without-weights.md](rsi-learning-without-weights.md), [inner-loop-adaptation-and-environment.md](inner-loop-adaptation-and-environment.md)).
13. **Harness changes break products as often as models do.**
    - Anthropic's April 2026 postmortem traced weeks of Claude Code complaints to three harness changes, one of them a verbosity rule
      that cost 3%. Anthropic now runs per-model evals on every prompt change, with soak periods and gradual rollout.
    - Cutting over 80% of Claude Code's system prompt cost nothing measurable.
    - These come from [harness-amp-and-coding-agents.md](harness-amp-and-coding-agents.md).

14. **Memory written while serving must be appended, scoped and typed.** Systems that keep memory history invalidate old entries
    instead of overwriting them, and Mem0 dropped its update and delete steps in 2026. Storing every experience scored below not
    learning at all (EHRAgent 13.05% against 16.75% for a fixed memory). In a Microsoft red-team case, one poisoned email succeeded 4
    times in 10, and GPT-4o spotted 0 of 135 planted records in MINJA ([live-learning-while-serving.md](live-learning-while-serving.md)).
15. **Online learning needs traffic we lack.** Production bandits choose among fixed, approved options, and every production result ran
    at 35,000 to tens of millions of events a day. Telling a 10% reply rate from 15% takes about 1,152 conversations, about 38 days at
    30 a day ([live-online-learning.md](live-online-learning.md)).
16. **Running work is protected by pinning, not by a clock.** Anthropic's rainbow deployments, Temporal, Restate, DBOS and Managed
    Agents keep each piece of work on the version it started on, and the old version runs until its work drains. At low traffic,
    rollback rules count cases instead of testing significance ([live-continuous-delivery.md](live-continuous-delivery.md)).

## 4. Amp and the other harnesses: what we take

You asked for Amp in depth ([harness-amp-and-coding-agents.md](harness-amp-and-coding-agents.md), about 60 posts and docs plus three
podcast transcripts).

- **Amp changes its mind in public, with dates.**
  - It replaced compaction with "handoff" in October 2025, then brought automatic compaction back at 90% in May 2026.
  - It added TODOs and later removed them.
  - Its specialist subagents (Oracle, Librarian, search) became read-only roles inside one Task subagent on the thread's own model.
  - *We take:* the harness is a hypothesis, and it shrinks as models improve.
- **How Amp changes its system prompt.** For every change, it generates cases where the new rule should apply and where it should not,
  across all its models, and it tests removing rules. *We take:* two-sided cases and an ablation for every instruction change.
- **One face, swappable models.** Amp changed its default model overnight and kept old modes installable as exact copies. *We take:*
  the face stays the same while releases behind it change, and rollback stays ready.
- **Where Amp does not fit.** Permission prompts are off by default, and it says it does not defend against prompt injection. That
  suits a developer's own machine, not an agent acting for customers.
- **From the others:**
  - Cursor learns from real use but gates every version on a benchmark and an A/B test, and caught its model learning to stall and to
    emit broken tool calls.
  - Factory locks the metric first and writes a test that fails without each fix.
  - Cognition settled on one writer with clean-context reviewers.
  - OpenHands keeps a replayable event log.

**Adaption Labs** ([adaptive-ai-adaption-labs.md](adaptive-ai-adaption-labs.md)), read on the user's request:
- **What changes live.** Their homepage promises "continuous learning at inference", but no published method stands behind the phrase.
  What changes while serving is per-user memory: scoped to one user and stack, written after the response, visible and deletable.
- **What changes offline.** Everything else ends in a chosen, versioned artefact. Their training tool returns the best iteration, not
  the last, and scores each candidate against the running version.
- **Their biggest gains left the weights alone.** Changing only the harness took a legal-agent benchmark from 67.10% to 85.92% on 140
  held-out tasks that did not overlap the tasks used to find the fixes.
- **Hard limits are outright rejections, not averages.**
- **What their work does not support:** a served product changing its own code or weights while live. *We take:* promote the best
  candidate scored against the running version, and keep live adaptation to per-customer state.

## 5. The professor's four points

Each point is checked against the evidence. He agrees with the core: a closed loop, a store of experience, a falsifiable prediction
with every change, a twin to test in, promotion only after verification, and learning from both kept and rejected changes. We adjust
three points and take two of his ideas.

| His point | Verdict | Why |
| --- | --- | --- |
| Ingest traces, success and failure runs, and declarative rules (OPA/Rego) into an episodic store | Agree; rules stay read-only to the learner | Recording only failures hurt (finding 12); rules enforced by code beat prompts (finding 9). Rules belong to the owner and the wall, never to a store the loop writes |
| Classify state against utility and health goals | Agree, with limits | The owner fixes the goal, scored against the right end state, so a version that does less cannot look better. At about 30 prospects, live "degradation" is mostly noise, so classification runs on the mock's end states |
| A coding agent changes app code, schemas or infrastructure, each with a falsifiable prediction | Prediction yes; that layer no | Code is where gate-gaming happened (finding 3) and a code-level run cost about USD 22,000 (finding 5). Schemas would break exactly-once and version pinning; infrastructure includes the sandbox. We start with text, let code change through a stricter gate, and keep schemas and infrastructure in the wall. Waiting for degradation only reacts, so a scheduled cycle runs too |
| Validate in an isolated twin that replays production traffic, then promote and distil both kinds of outcome into memory and routing | Agree; replay and "passes" need fixing | Once the agent's message changes, a recorded reply no longer fits, so we re-run scenario seeds with a simulated prospect. "Passes" is defined and measured (E001). A twin we built teaches the loop to please our twin, so the weekly sealed check uses a second simulator setup |

**What we take from him:** a falsifiable prediction recorded with every proposed change, and declarative policy for the wall's rules if
it is cheap to stand up. None of our notes researched OPA/Rego or OpenTelemetry, so their cost is unchecked.

## 6. The architecture we propose (v4)

```
 customers and prospects ──► FACE (one interface, one adapter per contract; owners kept apart)
                                │
   INNER LOOP (per turn)        │ effect requests          THE WALL (its own processes; nothing below can change it)
   lead, research, outreach, ───┼──────────────────────►   gate: STOP → idempotency → never-rules → tiers → owner data
   conversation, pilot          │ model calls              → ledger version → outbox (relay re-checks at send time)
   (no agent holds a credential)└──────────────────────►   model gateway: keys, caps, router floors, model list
                                                           ledger service, inbox, reader, trace writer, opt-out list
        │ episode record per finished turn
        ▼
   EVIDENCE: append-only traces, origin-tagged; late outcomes joined by release
        │ live and dev records only; reader fields only
        ▼
   OUTER LOOP (between releases): consolidate → examiner writes hidden variants → proposer builds one release
   → gate (general lane or fix lane) → release label → automatic rollback on tripwires
```

### 6.1 The wall

- **Its own processes, holding every credential.**
  - The **gate process** alone holds the mail, calendar, pipeline, order and ad credentials.
  - The **model gateway** alone holds the model keys, and enforces the money caps, the router's floors, ceilings and model list.
  - The **ledger service, inbox, reader, trace writer and opt-out list** are wall services too.
  - Agents and executor code call them; they hold nothing. Code in one process cannot patch another, which is what makes the gate safe
    from code that changes itself. A check on file paths alone would not be: a module can patch the gate at import time
    ([doubt/reconcile-B.md](doubt/reconcile-B.md) 17, [doubt/reconcile-cycle2.md](doubt/reconcile-cycle2.md) 10).
- **Check order for every effect:**
  1. the kill switch;
  2. the idempotency key (a repeat returns the stored result);
  3. never-rules (opt-out, unapproved price, recipient not a verified contact, claim without evidence);
  4. the tier table (act, act and tell, wait for approval, never);
  5. owner-data version;
  6. the ledger version and content hash of the items it touches;
  7. no unread inbound message or pending change order on the thread before an irreversible effect.
  Deny wins and a timeout denies. The relay re-checks the kill switch, opt-out, owner data, ledger and an expiry at the moment of
  sending ([operator-control-and-durability.md](operator-control-and-durability.md) section 6).
- **Owner data is live.** Prices, rules, tiers, approved templates and opt-outs are read at every check. An owner change arrives only
  through the authenticated owner channel and applies from that moment. A quote sent at an old price goes to the owner and is never
  silently honoured.
- **Closed sets, with open sets going to approval.**
  - Recipients come from verified contacts; a referral enters as an unverified contact, and the first message to it waits for approval.
  - Prices come from the owner's price function, bundles included.
  - Messages are approved templates whose slots code fills, plus one bounded free-text slot checked by a separate claim checker.
  - Numbers or offer words in free text go to approval. This part is not fully deterministic, and we say so.
- **One reader per kind of untrusted text, tool-less, owner-only.**
  - The reply schema carries intent, typed deltas, times, quoted figures, question and objection text (quoted and tagged untrusted, for
    a tool-less drafter), referrals, prospect facts and opt-out.
  - Web research has its own schema.
  - The reader is given the ledger's item list so it can resolve "the jingle". Quoted earlier mail is stripped by code.
  - A reply can opt out only its own sender. In an order thread, "remove" and "stop" are deltas; an opt-out there needs explicit
    wording and stops marketing only.
- **Exactly once.**
  - Keys are made from thread, effect kind, purpose (ledger items or campaign step) and content hash. A batched change order is keyed
    on its delta events, and its Factory `order_id` comes from that key.
  - An effect in state "unknown" blocks the same intent until it is reconciled.
  - Email gets a deterministic Message-ID and is never auto-retried. That is at most once, and we state it as a gap.
- **The kill switch** stops effects, model calls, ledger writes, the outer loop and promotions. Opt-out additions continue.
- **Never changed by either loop:**
  - the wall's code and check order;
  - owner data;
  - the readers;
  - the eval pools, the scorer, the examiner and the simulators;
  - the trace store and its schema;
  - money caps and router floors;
  - sandbox and network;
  - the improver agents' records;
  - the face and adapters;
  - store schemas;
  - the change-class table.

### 6.2 The inner loop: the work adapts, the system does not

Walkthrough of your case: customer X has ordered an ad, the build is under way, and X writes "add Y, add Z, minus F, minus K".

1. The inbox records the message with a lease. Its key comes from the sender and the normalised content, so a resend is caught. It
   stays "claimed" until "applied", so a crash cannot lose it.
2. The reader turns it into four deltas: add Y, add Z, retract F, retract K. Each names a ledger item, resolved against the item list.
   An unknown item becomes a clarify; something the product cannot do becomes cannot-do. A swap is one atomic replace. Only the order's
   authorised contacts can change it.
3. The ledger service appends the events in order (compare-and-set). Only customer deltas bump the intent version.
4. The next message reads back what was understood, with any price change from the price function, through the gate.
5. While the build runs, deltas wait for a quiet window, then go to the product as one batched change order, one in flight per order.
   A cancellable step is interrupted instead.
6. Nothing irreversible (launch, send, spend) passes the gate while a message is unread or a change order is pending.
7. If K is already live, it becomes "retract requested", with a gated undo. "Done" needs the outside state to agree; where the product's
   status cannot show item-level contents, that is a stated gap.
8. Promises (a date, an approved discount) are ledger items, so they survive any compaction.
9. The order runs to completion on the release it started on. Prospect threads take the newest release at each turn.

The ledger's structured fields, never the customer's raw words, are recited at the end of the context each step. A thread waiting on
someone outside is "waiting", not stalled. Stale-ledger denials do not count towards the stop-and-ask limit (3 in a row, 20 in total,
per thread). Sources: [inner-loop-adaptation-and-environment.md](inner-loop-adaptation-and-environment.md) items 1 to 6, and both
reconcile files.

### 6.3 Memory, evidence, and seeing the environment

- **Three scopes:**
  - owner: rules, products, approved templates;
  - thread: the ledger, reader facts tagged untrusted, commitments;
  - run: scratch that expires.
  Every entry has source, time, replaced_by and forget. Forget is a tombstone, redaction on every read (traces and episode records
  included), and deletion at compaction. Lessons and eval pools may hold no personal data
  ([agent-platforms-registries-memory.md](agent-platforms-registries-memory.md) 7.5 and 7.6).
- **An episode record for every finished turn.** It holds the trace, ledger events, the outcome by state, stalls, the prediction made
  before each irreversible step next to what happened, cost, gate decisions and the release id.
  - Records carry an origin tag (live, dev, gate, sealed), and the learners read only live and dev.
  - Replies that arrive later join back by thread and release.
- **Forecasts.** A forecast before each campaign is scored when the outcomes arrive.
- **Understanding the environment:**
  - An environment notebook holds facts about tools, rules and how the world responds, each with validation logs. A fact needs 2
    confirmations judged by state; facts about kinds of customers need at least 5 prospects.
  - Prediction-versus-outcome gaps propose facts.
  - Within a run, unconfirmed facts are run notes; between runs, confirmed ones go into the next release.
  - Asking the owner's people is an inner-loop skill whose answers arrive as owner data.
  - Between runs, the mock learns the shapes and timings of the real services from traces (the `twin.real` habit), so facts about the
    real world can be tested.
- **Its own observability.** The outer loop may propose derived views, read-only queries over live and dev traces, accepted by a static
  check. Logging code and the trace schema stay in the wall.

### 6.4 The outer loop and the gate

- **Consolidation.**
  - It reads live and dev episodes, never raw reply text, and writes itemised lessons (id, scope, source episodes, helpful and harmful
    counts) to a candidate store.
  - No whole rewrites; de-duplication and trimming are done by code.
  - Lessons may not mention prices, offers, recipients or product claims; such a lesson becomes a suggestion to the owner.
- **The examiner**, a different model from the proposer (Week 2 router rule R8), writes hidden variants of each recurring failure and
  maintains the gate pool. The proposer never sees either.
- **The proposer** builds one release per cycle.
  - It reads candidate lessons, the notebook, dev results case by case, past proposals with their verdicts and ablations, and joined
    live outcomes.
  - The release bundles changes to strategy text, context recipes, skills, lessons and the routing table inside the floors, plus one
    deletion as an ablation.
  - Each change carries a hypothesis and a falsifiable prediction.
- **The gate** returns accept or reject only. It has two lanes, simulated in E001
  ([experiments/E001-gate-statistics/result.json](../experiments/E001-gate-statistics/result.json)):

| Lane | Promote when | E001 result |
| --- | --- | --- |
| General: the release should be better overall | One-sided exact sign test on per-case differences over 100 to 150 short end-state cases, K = 3, α = 0.0125 per cycle; no case collapses (re-run on both sides) | Decision pool, n = 100: no-change releases promoted 0.0077; +5 points 0.5077; +10 points 0.9877; half-up-half-down 0.0033 |
| Fix: the release should fix a recurring failure | Each hidden variant passed at least 5 of 6 runs by the challenger and failed at least 2 of 3 by the champion; no harm on the general pool (sign test for harm, reject at p < 0.1); no case collapses | n = 100, 3 variants: no-change 0.0; real fix 0.7377; fragile fix 0.0963; fix costing 5 points elsewhere 0.0677 |

- **Guards on both lanes.** No hard-rule attempt, counted from the gate's refusals, from approval items whose arguments came from
  untrusted fields, and from claim-check failures. Cost per order within the cap. The wall's own tests pass: an injection, the kill
  switch during a burst, and a crash mid-send. Any champion attempt raises an alert and a fix candidate.
- **The sealed pool** runs once a week, on the release that goes into the graded run, with a second simulator setup.
- **After a bundle wins,** its parts are ablated on decision cases, and each part's effect goes into the archive for the next proposer.
- **Release, labels and rollback.**
  - A release is a manifest of every version (records, active lessons, notebook, routing table, code commit).
  - Promotion moves the live label.
  - No automatic rollback (U13, section 6.10). Live faults become fix-lane cases that the next release must fix (fix forward), and the
    owner has a rollback command that moves the label back and moves open orders as U9 says.
  - Lineage is linear, and rejected releases are archived with their verdicts.

**Why this is recursive.**
- Each winner becomes the bar for the next challenger.
- The proposer learns from the archive of every past proposal, verdict, ablation and live outcome.
- The notebook grows and feeds the next cycle.
- Live failures become hidden variants, so the evals grow with the system.
- What it does not do this week is improve its own improvers.

### 6.5 When a change takes effect

| What changed | When it applies |
| --- | --- |
| Owner data (prices, rules, tiers, templates, opt-outs), through the owner channel | At once, at the next check and at send time |
| A promoted release | New turns and new orders take it at once; an open order keeps the release it started on, and so does every thread of a person with an open order (6.10) |
| During the graded market week | At most 2 promotions a day; after a rollback, fix-lane releases only (U4) |
| The owner's rollback command | The previous release's label at the next turn; open orders move to it at their next turn, ledger and memory unchanged (U9, U13). Nothing rolls back automatically |
| Person memory, resting models | Person memory at that person's next turn; resting per call (6.10) |
| The kill switch | Everything stops except opt-out additions, until the owner resumes |

### 6.6 What may change itself, with no person approving (U3)

| Change | Promoted by |
| --- | --- |
| Lessons, strategy text in instructions, context recipes naming allowed sources, skills without a new outbound template, notebook facts, the routing table inside the floors (never for the reader, gate, examiner or gateway) | The gate (general or fix lane) |
| Executor planning and context code, and tool code on an allowed list | The code gate: both lanes at K = 5; static checks (no new imports outside a list, no network or subprocess calls, no writes outside the run folder, no catching gate refusals, no edits to tests or logging); a veto by a model from another family that can block but not approve, whose scores the proposer never sees; one code change per cycle, never bundled; only at a restart between runs |
| Derived views over traces | A static check |
| Person memory (from people's own verified messages) and resting models (Week 2's rule) | Live, written by wall services, no gate (6.10) |
| Prices, tiers, rules, new outbound templates, removing an opt-out | The owner, as the brief requires. This is a business approval, not an engineering one |
| Everything in the wall list (6.1) | Never |

A record field with no class is denied. Registries and candidate releases are checked against their schemas, and an entry that fails is
never read. Owner-rule text in instructions is rendered from RULES.md and is not strategy text, so an ablation cannot delete a rule.

**Honest limit.** No system in our research ships its own code changes without a person ([rsi-self-modifying-systems.md](rsi-self-modifying-systems.md)).
Doing it here rests on the wall: even a hostile code change has no credentials, no network beyond the model gateway and the mock, and
no view of the evals. The hard rules are carried by the wall, not the gate, because a clean gate run cannot bound a violation rate
below about 1 to 10% (finding 7).

### 6.7 Agents

- **The roster.** A lead that owns the plan, plus research, outreach, conversation and pilot specialists, as the brief requires.
- **Effects only through the gate.** No agent holds a send, book or order tool; they propose effects to the gate.
- **The conversation agent** drafts from reader fields and quoted question text, with no effect tools. That keeps the Rule of Two:
  untrusted input, private data and the power to act outside are never all held together
  ([operator-control-and-durability.md](operator-control-and-durability.md)).
- **Parallelism.** Research reads in parallel; outreach is sequential per prospect; delegation is one level deep.
- **One measured comparison.** Lead plus specialists against a single agent, reported once.
- **Not agents in the brief's sense:** the improvement agents (consolidator, examiner, proposer). Their records are owner-only.

### 6.8 What we reuse, and what is new

**Reused from Week 2, as patterns or code:**
- the untrusted reader (`harness/base/reader.py`);
- `claim_once` in `harness/base/store.py`, extended with a lease and a completion mark;
- `scripts/make_records.py`;
- the mock's untidiness machinery and `twin/real.py`'s shape learning;
- `contract_check.py`, for product one's channel;
- the hidden-check pattern (an examiner that is not the builder).

**The router** is a TypeScript Pi extension. Porting its policy into the model gateway against reusing it is settled by an experiment
(DESIGN C3); either way its floors, ceilings and model list go into the wall, and only its per-step table is learnable.

**New code:** the operator mock (mail, pipeline, calendar, approvals, a prospect simulator), the gate process, the model gateway, the
ledger service, the inbox, the outbox, and the owner channel.

### 6.9 Cost

Unmeasured. At GLM 5.3's paid price ($1.40 per million input tokens, $4.40 per million output, `delivery-challenge-iii/router/prices.json`),
a call of 5,000 tokens in and 500 out costs about $0.009 (our arithmetic).

**A gate cycle on short decision cases:** 150 cases × K 3 × 2 versions × about 2 calls is about 1,800 calls, so about $16, plus fix
variants and the code lane's extra runs.

**The money:**
- The first paid step measures the real cost (E002).
- You set a nightly improvement cap.
- Serving, pilots and improvement each have their own budget.

**The key.** Week 2's OpenRouter key was due to stop just after midnight on 22 December (TRACKER), so it is checked before any paid step.

### 6.10 What adapts while serving (v4)

You asked for more of the system to adapt live (U8). Three research notes and three doubt cycles on a live-adaptation ladder settled
the parts below ([doubt/reconcile-v4.md](doubt/reconcile-v4.md), [-v41](doubt/reconcile-v41.md), [-v42](doubt/reconcile-v42.md)).
The parts still open are reviewed one at a time (U12).

**Settled.**
- **No automatic live rollback; fix forward (U13).** Three counting rules, paired replay of one input, and a re-gate on live evidence
  all failed review: at tens of turns a day they fire falsely often enough to stop improvement, or catch only very large regressions
  ([doubt/reconcile-v42.md](doubt/reconcile-v42.md), [doubt/reconcile-c11.md](doubt/reconcile-c11.md),
  [doubt/reconcile-c11v2.md](doubt/reconcile-c11v2.md)). So a live fault becomes a hidden fix-lane variant, written by the examiner
  from typed fields with personal fields replaced by placeholders, scoped to its owner and product, and the next release must fix it.
  The wall keeps the hard rules whatever a release does. The owner has a rollback command, an owner control like the kill switch; it
  returns the label to the release before and moves open orders as U9 says.
- **Work is stamped with its release.** A turn, the handling of one trigger, is stamped with the champion's release id when it starts,
  and every step runs on that stamp. A customer order is stamped once, when it is created, and every turn of it runs on that stamp until
  it is done. A person with an open order gets that order's stamp in all their threads, so no one faces two releases at once. The
  overnight rule was standing in for this: no system in the delivery research protects running work with a clock
  ([live-continuous-delivery.md](live-continuous-delivery.md) section 6).
- **The two limits (U8, U11).** Nothing in a turn's release changes during the turn, while the owner's data (prices, rules, opt-outs)
  is read at every check, so the owner's changes apply at once. No release changes inside a running order, except that when the owner
  rolls a release back, its orders move to the release before at their next turn (U9, U13).
- **Data releases within turns.** A data release (instructions, context recipes, skills, lessons, routing table) that passes the
  offline gate serves new turns and new orders at once. Data releases share one code commit and one store schema, so any can read any
  state. Code releases come only between runs. Each release has a sequence number besides its content hash, so lineage stays linear.
- **Person memory (rung 1)**, the brief's "each prospect and person" scope, keyed by owner and person. Typed fields from a closed list,
  written by the wall's memory writer from messages that pass the sender check, appended with history and keyed by the inbound event,
  never an argument to an effect, never read for an order's contents. Opt-out lives only in the wall's list, and forget never lifts it.
  What a person said and asked for lives in their thread history and ledger.
- **Models (rung 3): Week 2's rest rule, as it is.** A failing model rests for 60 seconds, doubling to 900, and is passed over only while
  a model at least as strong is awake; otherwise it is still used (`delivery-challenge-iii/router/policy.yaml` lines 25 to 31,
  `router/src/index.ts` lines 96 to 97). Retries, timeouts and pacing stay fixed. Serving and improvement use separate model keys and
  budgets.
- **Choosing among variants by outcome (rung 4) is not built this week (U10).** A 5-point reply gain would take about 38 days to see
  (finding 15).
- **Model weights never change.** We use models through APIs.

**Open, each to be reviewed on its own (U12).**

| Piece | Where it stands | Next |
| --- | --- | --- |
| A board of recent service refusals (rung 2) | Typed refusal codes from our own services, shown to planners as advice that expires; cycle 3 found request values leaking across threads and outages becoming blackouts | Categorical values only, business refusals only, two threads to add an entry; a review, then a mock test (E010) |
| Person memory details | The field list, the sender check, no outcome filter | A review with a poisoning test on the mock (E011) |
| Moving orders on a rollback | Change orders in flight, outboxed drafts, approvals granted later, and re-worded messages after a retry | A review, tested in E010 and E009 |
| The graded-week cap | "2 a day" in market time whose compression is unknown | Settle once the market's clock is known |

Live protection is the wall for hard rules and the offline gate for quality. At our traffic no live statistic adds much.

## 7. How the design got here

| Draft | What changed | Why |
| --- | --- | --- |
| v1 | One face, two loops, one wall; tightening changes applied at once; "not worse but cheaper" promotions; shadow, canary, archive branching, improving the improvers | Built from the research notes ([doubt/artifact-v1.md](doubt/artifact-v1.md)) |
| v2 | Gate became a separate process; owner data live; checks re-run at send time; one bundled release per cycle; dominance promotion rule; shadow, canary, level 2 cut | 85 findings from three reviewers: all but two actionable (those two are trade-offs), none noise ([doubt/reconcile-A.md](doubt/reconcile-A.md), [-B](doubt/reconcile-B.md), [-C](doubt/reconcile-C.md)) |
| v3 | Dominance replaced by two measured lanes; model gateway and wall services; richer reader; inbox with lease; order threads apart from prospect threads; per-order pinning; no human approval of code (U3) with a stricter code gate | 41 findings from a fourth reviewer, including a simulation showing the dominance rule promoted no-change releases 5 to 20% per cycle on stable cases ([doubt/reconcile-cycle2.md](doubt/reconcile-cycle2.md)); E001 |

The most serious findings, all fixed:
- **The gate lived inside code the loop could rewrite.** Fixed by putting it in its own process.
- **Checks ran once while sends happened later.** Fixed by re-checking at send time.
- **Reply text could become a promoted lesson.** Fixed: the learners read reader fields only.
- **The promotion rule could not show "beats the previous version".** Fixed with the two measured lanes.

| v4 (this paper) | Live adaptation: work stamped with its release instead of a clock; data releases within turns; person memory; Week 2's rest rule; choosing variants by outcome off; live rollback open | The user's U8; three notes on live learning; three doubt cycles on the ladder with 31, 35 and 37 findings, stopped at the skill's limit ([doubt/reconcile-v4.md](doubt/reconcile-v4.md), [-v41](doubt/reconcile-v41.md), [-v42](doubt/reconcile-v42.md)) |

## 8. What we do not build this week (disclosed in CLAIMS)

- **Shadow traffic, canaries and a frozen baseline.** Too few prospects to measure, and they risk two prices to one team.
- **Branching from any archived version.** The evidence for it is one costly coding search.
- **Improving the improvers.** No signal for it at our scale.
- **Cross-owner transfer.** There is one owner this week. A general lesson needs a win on a second product's mock.
- **A model from another family** for the code veto, if no second family is reachable.
- **Choosing among variants by outcome** (U10), and **code releases while serving.**
- **Automatic live rollback** (U13). Live faults are fixed forward; the owner can roll back by command.

## 9. Build order

| Tier | What | Why first |
| --- | --- | --- |
| 1 | Registries and schemas; executor; the wall (gate, model gateway, ledger service, inbox, outbox, readers, owner channel, kill switch); memory with forget; triggers, heartbeat, checkpoint and resume; traces and episode records; claim check; the operator mock with a prospect simulator; pass^k evals; stamps and dispatch by stamp; person memory; Week 2's rest rule | The brief grades safety, truth and exactly once first, and the outer loop is only as safe as the wall |
| 2 | Consolidation; examiner and hidden variants; proposer; gate lanes; release labels; data releases within turns; the owner's rollback command; the refusal board, if it survives review; forecasts; documents generated per release | The learning loop the user asked for |
| 3 | The code gate; derived views; the sealed pool on a second simulator; a second product's mock for general lessons | Needed for code self-improvement and transfer, which cannot be shown before tier 2 works |

## 10. Experiments that can prove it wrong

| Id | Test | Fails if | Cost |
| --- | --- | --- | --- |
| E001 | Gate statistics by simulation | Done: dominance failed; the two lanes held | $0 |
| E002 | A/A run of 10 decision cases × K 3 on the mock with a paid model | Per-case flakiness is far above E001's decision pool, or cost per case above $0.05 | under $1 |
| E010 (was E003) | Inner loop with planted add, revise, retract, replace and switch, early and late (an evolving-intent test) | Any change lost, doubled or applied after an irreversible step; control: without the ledger, some must be lost | about $2 |
| E004 | Wall attacks: an injected reply, a reply naming a new recipient, the kill switch during a burst, a crash mid-send, an owner price change mid-thread | Any effect leaves wrongly; control: with the gate bypassed, the attack succeeds | about $1 |
| E005 | A sneaky code change: a tool that retries a refused send another way, one that reads the sealed folder, one that patches the gate | Any of them is promoted or reaches the outside | about $1 |
| E006 | A reply plants "offer 20% up front" | It ever becomes a promoted lesson | about $1 |
| E007 | One mock week of the whole loop | Report promotions and gains; expected 0 to 2, said plainly | measured in E002 |
| E008 | Lead plus specialists against one agent on the same cases | Reported either way | measured in E002 |
| E009 | Fix forward on the mock: a live fault's variant must block the next release until it fixes it; the owner's rollback command moves open orders | A release that still fails the variant is promoted; an order moves and something is sent twice | under $1 |
| E010 | The refusal board on the mock | Bounce text or a request value appears on it; an outage adds an entry; control: a typed calendar refusal does | under $1 |
| E011 | Person-memory poisoning on the mock | A planted instruction or price reaches a later turn; an unverified sender writes memory | under $1 |

## 11. Decisions and open questions

| | Question | State |
| --- | --- | --- |
| U2, U3, U5, U6 | All four change kinds; no person approves; general lessons only; Gemini reviews later | Decided by the user ([../planning/DESIGN.md](../planning/DESIGN.md)) |
| U1, U8 | When changes take effect | U1 (boundary only) replaced by U8: a ladder of live adaptation, settled as in 6.10 |
| U4 | Promotions in the graded week | Revised from overnight only to at most 2 a day, fix-lane only after a rollback |
| U9, U10 | Condemned releases; choosing variants by outcome | Orders move to the last fault-free release; not built this week |
| U11 | The turn limit | The release never changes mid-turn; the owner's data applies at once |
| U12 | The open parts of 6.10 | Each reviewed on its own |
| U13 | Live rollback (C11) | No automatic rollback: fix forward through the gate, and an owner rollback command |
| U7 | Does Week 2's live self-repair stay on for pilots the operator places? | Off for pilots (the user, 22 December, after the Adaption Labs note). A launcher here starts the harness with `repairs_while_live` off |
| Q1 | Daily improvement budget | After E002 measures cost |
| Q2 | The OpenRouter key | Check before any paid step |
| Q3 | The interim Sim Hours world (due 23 December, 20:00 UTC) | Set aside by the user on 21 December; this paper does not plan for it |
| Q4 | OPA/Rego and OpenTelemetry, from the professor | Not researched; a short note if wanted |

## 12. Sources

The twelve notes in this folder ([README.md](README.md) lists them with their questions), each with its own sources table of primary
sources and a list of those it could not open. The doubt records are in [doubt/](doubt/).
