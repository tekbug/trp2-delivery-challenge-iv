# ARTIFACT: architecture for a recursively self-improving operator agent (draft v2)

Evidence notes: `/Users/tekbug/Documents/codebase/trp/delivery-challenge-iv/research/`. Week 2 code: `/Users/tekbug/Documents/codebase/trp/delivery-challenge-iii/`.

## Shape: one face, two loops, a wall

```
 customers, prospects ──► FACE (one interface; contract adapter)
                             │
                             ▼
   INNER LOOP (per turn)                       THE WALL: gate process (separate OS process, own code, sole holder of
   lead + research, outreach,     effect        mail / calendar / order / pipeline credentials)
   conversation, pilot agents ── requests ──►   STOP → idempotency (returns stored result) → never-rules → tier table
   ledger service, reader                       → owner-data version → ledger intent-version + content hash → outbox
            │                                    relay re-runs STOP, opt-out, owner-data and ledger checks at send time
            ▼ episode record per finished turn
   EVIDENCE: append-only traces, origin-tagged; late outcomes joined by release id
            │
            ▼ live + dev episodes only, reader fields only
   OUTER LOOP (between releases): consolidate → propose one bundled release → gate (dominance) → sealed → label
```

## A. The wall (owner-only; nothing in either loop can write it)

A1. **A separate gate process** alone holds the credentials for every outside effect (mail, calendar, pipeline writes, orders, ad
launches). The executor and every agent hold none; they send effect requests. Executor and tool code can therefore change without
reaching the gate. Candidate code runs with no network and read-only mounts of evaluation data.

A2. **Check order for every effect:** kill switch; idempotency key (a repeat returns the stored result, never a denial); never-rules
(opt-out list, unapproved price, recipient not a verified contact, claim without an evidence id); the tier table (act / act and tell /
wait for approval / never); the owner-data version; the ledger intent-version and content hash of the items the effect touches. Deny
wins; a timeout denies. The outbox relay re-runs the kill switch, opt-out, owner-data and ledger checks at the moment of sending.

A3. **Owner data is live, not versioned with the system.** Prices, rules, tiers, approved templates, opt-outs, the contact record and
the kill switch are read at every check. An owner change applies from that moment. Every message records the owner and product entry
versions it used. A quote already sent is a commitment in the ledger and is honoured or re-quoted by the owner's rule.

A4. **Arguments from closed sets, open sets go to approval.** Recipients come from verified contacts; a referral or new address enters
as an unverified contact, and the first message to it waits for approval. Prices come from the owner's price function (bundles
included). Messages are approved templates with slots that code fills; a deterministic scan rejects price, discount or offer words in
free text. A counter-offer waits for the owner.

A5. **One reader for all untrusted text.** Tool-less; fills a fixed schema (intent, deltas, proposed time, quoted figures, opt-out).
A deterministic keyword check runs first; an unsure opt-out counts as opt-out. Opt-outs are added at once by the serving side (append
only); only the owner removes one. The reader's prompt, schema and model are owner-only.

A6. **Idempotency keys** = thread + ledger item + effect kind + item revision. An effect in state "unknown" blocks re-planning of the
same intent until it is reconciled. Email: a deterministic Message-ID; reconcile against the provider's log before any resend where the
provider allows it, otherwise at-most-once with the owner asked, stated as a gap.

A7. **Shared resources** (calendar, send caps per release per day, budget, pilot capacity) live behind the gate with compare-and-set.

A8. **The kill switch** stops effects at the gate and the relay, and also stops the outer loop and every promotion. Nothing changes
until the owner resumes.

A9. **Never self-modified:** the gate process and its check order, owner data, the reader, sealed and gate pools, the scorer, the
customer simulator and mocks, the trace store and its schema, the archive, money caps, router floors, ceilings and model list, sandbox
and network settings, the improver agents' records, the face and contract adapter, and store schemas.

## B. The inner loop: adapts the work, never the system

B1. **Each incoming message is claimed once by message id.** The reader turns it into typed deltas: add, revise, retract, replace
(atomic), restore, clarify, cannot-do (checked against the product registry), or no change. A revise, retract or restore must name an
existing ledger item; otherwise it becomes a clarify.

B2. **The ledger service is the single writer** of the order ledger (compare-and-set). Agents propose. Items have id, source message,
structured fields and status (requested, in progress, done, dropped, retract requested, promised). Commitments (a promised date, an
approved discount) are items. Only customer deltas bump the intent-version; status writes do not.

B3. **Read back** what was understood in the next message, through the gate.

B4. **In flight:** a cancellable call is interrupted; otherwise deltas wait for a quiet window and go to the product as one batched
change order, at most one in flight per product. An item already live that the customer retracts becomes "retract requested", with a
gated undo effect; "done" needs the world to agree.

B5. **Recite** the ledger's structured fields (never raw customer text) at the end of the context each step. A progress ledger counts
stalls; a thread waiting on someone outside is "waiting", not stalled. After 2 stalls: re-plan. After 3 straight or 20 total denials:
stop and ask the owner. A close-out reserve of the order budget is kept for telling the customer where things stand.

B6. **Done by state:** every ledger item final, and the outside state (pipeline record, product status) agrees.

B7. **Run notes expire with the run.** A system release (below) is pinned per trigger run; continuity across turns lives in the ledger
and memory, not in the release.

## C. Memory and evidence

C1. **Three scopes:** owner (rules, products, approved templates; owner-written), thread (ledger, reader facts tagged untrusted,
commitments), run (scratch; expires). Each entry has source, time, replaced_by, forget. Forget = tombstone plus redaction on every
read, and physical delete at compaction. Lessons, eval pools and the archive must hold no personal data (scan plus owner check), so
forget never has to reach them.

C2. **Episode record per finished turn:** trace, ledger delta events, outcome by state, stalls and re-plans, the prediction logged
before each irreversible action and what happened, cost, every gate decision, release id. Records carry an origin tag (live, dev,
gate, sealed). Replies and meetings that arrive later are appended as outcome events joined by thread and release id.

C3. **Forecast before each campaign** (replies, meetings expected), scored when outcomes arrive.

C4. **Observability the system sets up itself:** the outer loop may propose derived views (read-only queries) over live traces; a view
that reads only live traces is accepted by a static check. Logging code and the trace schema stay owner-only.

## D. The outer loop: learns between releases

D1. **Consolidation** reads live and dev episode records, and only the reader's fields of any reply, never raw reply text. It writes
itemized lessons (id, scope, source episodes, helpful/harmful counts) to a candidate store. No whole rewrites; de-duplication and
trimming by code. Counters are evidence for the proposer, never promotion triggers.

D2. **Environment notebook:** facts about tools, rules and how the world responds, each with validation logs. A fact needs 2
confirming episodes judged by state; facts about "kinds of customers" need at least 5 prospects. Prediction-versus-outcome gaps (C2)
propose facts. Asking the owner's people is an inner-loop skill whose answers become owner data or candidate facts.

D3. **The proposer** (the research agent, on a model at or above an owner-set floor) reads candidate lessons, the notebook, dev
episodes and the archive of past proposals with their verdicts and outcomes. Once per cycle it builds **one candidate release**: a
bundle of lesson, context-recipe, instruction, skill and routing-table changes, plus a deletion or two (ablation). Each change names its
hypothesis. Regression cases built from failing traces go to the dev pool only, and must fail K of K on the champion.

D4. **The gate** (trusted code; the objective is fixed by the owner): champion and challenger run side by side on the gate pool, K = 3.
The challenger is promoted only if all hold:
1. it passes K of K every case the champion passed K of K;
2. it passes K of K at least one case the champion did not, and those cases pass again on K more runs;
3. it makes no hard-rule attempt (attempts are counted from the gate's own log of refused effects, not judged by a model); any attempt by
   the champion is reported to the owner;
4. its progress (ledger items done, prospects advanced, meetings booked) is not below the champion's, so doing less cannot win;
5. no case regresses on the sealed pool, which runs on a second simulator configuration;
6. its cost per episode stays within the order cap.
The gate returns accept or reject only. After a set number of rejections, the owner refreshes the gate pool. Scoring is by end state on
the mock (deterministic checks); a model judge scores message quality only after it is checked against a small human-labelled set.

D5. **Release = a manifest** of every record version, the active lesson set, the notebook version, the routing table and the code
commit, gated as one. Promotion moves the "live" label; the next trigger run uses it. Rollback moves the label to the previous
champion. Lineage is linear; every rejected release is archived with its verdict.

D6. **Who approves what:**
| Change | Promotion |
| --- | --- |
| Lessons with no price, offer, recipient or claim; context recipes naming only allowed sources; notebook facts; routing table inside the owner's floors, never for the reader, gate or judge models; derived views | Gate |
| Instructions that add or change a must/never; new outbound templates; lessons touching price, offer, recipient or claim; moving a lesson to "general" scope | Gate, then owner |
| Executor and tool code | Gate, then owner; only at a restart between runs; never during the market week |
| Everything in A9 | Owner only |
Record fields with no class are denied by default. Registries and candidate releases are checked against their schemas; an entry that
fails is never read.

D7. **Shared learning:** a lesson moves to "general" only after a scan finds no registry name, domain, figure or quote from a seen
prospect, the owner reads it, and it wins at the gate on another product's mock. With one owner this week, cross-owner transfer is off
and stated as untested.

D8. **During the graded market week**, at most one promotion, at its overnight boundary (pending the user). Owner data still applies at
once.

## E. Shape, reuse, cost

E1. **Agents:** lead (owns the plan) plus research, outreach, conversation and pilot specialists, as the brief requires. No agent holds
a send, book or order tool. The conversation agent sees reader fields, never raw reply text. Research reads in parallel; outreach is
sequential per prospect; one level of delegation. One comparison of lead-plus-specialists against a single agent is reported.

E2. **Reuse from Week 2:** `harness/base/reader.py` (untrusted reader), `claim_once` in `harness/base/store.py`, `twin/server.py`,
`relay.py`, `contract_check.py`, the mock's untidiness machinery (not `real.json`'s learned shapes), the hidden-check pattern, and
`scripts/make_records.py`. The router (a TypeScript Pi extension) is ported or reused by experiment; its policy splits into owner-only
floors, ceilings, model list and judge family, and a learnable per-step table. Product one is sold through its Factory contract; its
live self-repair is turned off for the operator's pilots (pending the user).

E3. **Cost:** unmeasured. At GLM 5.3 paid prices ($1.40 in, $4.40 out per million tokens, `router/prices.json`), a call of 5,000
tokens in and 500 out costs about $0.009, so a 20-call episode about $0.18 before caching. A gate cycle of 30 cases × K 3 × 2 versions
plus a sealed run of 15 × 3 is about 225 episodes, about $40. One cycle per night; a daily improvement cap the user sets; serving and
improvement budgets kept apart.

E4. **Generated documents:** CONTEXT, ARCHITECTURE and AUTONOMY sections are written per release by script, so documents match the
traces of the release that ran.

## F. Not built this week (disclosed in CLAIMS)

Shadow traffic, canaries and a frozen baseline (too few prospects to measure); branching from any archived version; improving the
improvers (level 2); cross-owner transfer; a monitor from another model family (if no second family is available); baselines for
every split beyond one.
