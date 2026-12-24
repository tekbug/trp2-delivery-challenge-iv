# The learning operator: agents that teach themselves and each other

Proposal v2, 25 December 2026. It shapes the user's idea of 25 December with the research we already did. v1 went to a fresh
adversarial reviewer: 15 findings, all valid, each answered here (`research/doubt/reconcile-learning-v1.md`, finding numbers in
brackets). Nothing here is built yet. "Our estimate" marks a number no file states.

## 1. In one page

**What the user asked for.** A multi-agent sales operator whose agents learn from every interaction, teach each other, keep a
knowledge base, understand their environment and widen that understanding, and improve as a whole system. The business may change
(prices, rules, products) and the agents adapt. Exploration and dreaming are not limited. Prices are always the live ones, but a
returning or close customer may hear what they paid before, said in a way that serves the owner.

**The principle: bound the hands, not the mind.** Code limits only what reaches the world: who we write to, prices, claims, orders,
opt-outs, the stop. What agents think, note, guess, try and dream stays open. Agents follow only 38 to 52% of written process rules
(`research/operator-control-and-durability.md`), and the loop wears away any protection that is only text (D27), so hard limits
belong in code. They cost nothing in learning, because they apply at the door, not in the head.

**Two speeds, two horizons.**
- **Within a run, fast and nearly free:** prospect files, the market notebook and the run's playbook, scored by outcomes. Agents read
  them at once. They ride on calls the agents already make.
- **Across runs, slow and gated:** only a release that passes the gate and the mock week carries anything into the next run:
  instructions, playbook entries, the routing table. Tested on invented cases, so no client's behaviour is copied forward [2].

**The teacher is outcomes, not traces, and not the agents' opinion of each other.** Lesson L-1 cites three approvals that were all
right, because dreaming saw what happened and never whether it worked (D28). Credit comes only from changes of state [11].

**Money.** $2.09 is left for everything (OpenRouter `/credits`, 25 Dec 00:58 EAT; DESIGN U19).

**Timeline [14].** The graded window runs Fri 25 Dec 06:00 UTC to Sat 26 Dec 20:00 UTC; the user starts the run. The graded run is
served by today's system plus the bug fixes in step 0. The learning system is built and tested on the mock and is never swapped in
mid-run, because a restart loses accepted work (F39, F42).

## 2. Four kinds of knowledge

| Knowledge | Example | Written by | Read by | Lives | Names |
| --- | --- | --- | --- | --- | --- |
| **Prospect file** | "billing API in Java; the CTO decides" | research and conversation, each entry tagged with its source | every agent on that prospect | the run, in that run's own store [4] | yes |
| **Market notebook** | "prospects who ask about compliance ask before they ask the price" | one curator, from observations agents submit [13] | every agent | the run | within the run |
| **Run playbook** | "a returning customer whose price changed: the kernel's history line, then today's offer" | dreaming, by small itemized edits | agents, chosen by situation | the run; carried on only inside a gated release [2] | no |
| **Instructions and routing** | conduct rules; which agent takes which situation | the gated cycle, as small itemized edits [12] | that agent; the lead | across runs, versioned with the playbook snapshot [10] | no |

- **Where each entry came from is kept [3]:** owner, world tool, agent inference, or prospect said. Prospect-sourced entries stay marked
  untrusted in every context and hand-off. Dreaming may count them ("12 prospects asked about compliance"), never turn their content
  into a rule, and none crosses a run.
- The notebook follows our synthesis (`research/rsi-architecture-synthesis.md` 6.3): a fact needs 2 confirmations judged by state, a
  fact about a kind of customer needs at least 5 prospects.
- The playbook follows ACE (`research/rsi-learning-without-weights.md`): itemized entries with helpful and harmful counts, changed by
  small deltas, because whole rewrites collapse (18,282 tokens to 122 in one step). The same goes for instructions now [12].
- **Owner facts are read, never learned:** prices, rules and products come from the owner's live state at every step. The owner may
  add a product (it can be priced at once; no claims until evidence exists) and withdraw or replace a rule by its id [5].
- **Knowledge reaches every agent [15]:** it gets its own share of each context, chosen by situation, so it is neither cut first nor
  allowed to grow the prompt without limit. Rules carry placeholders, never figures (F46).

## 3. Learning from each other

- **Hand-off notes.** When work passes between agents (lead to research to outreach to conversation to pilot), the sender writes a
  typed note: what it knows, what it is unsure of, and its forecast of what happens next.
- **Credit from outcomes only [11].** When a prospect's state changes (reply, call booked, pilot ordered, decline, opt-out, a
  refusal), credit and blame go back along the chain of actions and notes that led there. No agent grades another.
- **Corrections are weak signals.** When a person contradicts a fact, the fact is replaced and its writer gets a small mark, since a
  prospect could say anything [3, 11].
- **One writer per page.** Agents submit observations; one curator writes the notebook; one agent at a time holds a prospect. Mail
  handling writes before taking the prospect's lock today (F54), which gets fixed [13].
- **The system view.** A daily record per agent: outcomes credited, wrong facts, forecasts scored, waits, refusals, cost per outcome.
  The weakest link is the next cycle's target.

## 4. Outcomes are the teacher, dreaming is open

- Every action gets its outcome joined back by prospect and thread. Forecasts (recorded today, never read) are scored when a prospect
  reaches an end state.
- **Dreaming has three outputs [12]:**
  - hypotheses, with no evidence needed yet, which go to a test queue (the mock, then the gate);
  - lessons, with the outcomes that support them, which go into the run playbook;
  - owner suggestions (a price, an offer, a new rule), which go to the owner and are never applied by the agents.
- It reads situation, action, entries used, outcome and the notebook, with larger caps than today's 5 lessons of 300 characters.
- It never reads raw message text, because memory written from untrusted text can be poisoned (MINJA,
  `research/rsi-learning-without-weights.md`). Prospect-sourced fields reach it marked as such.

## 5. Exploration, open and measured honestly

- Agents may try framings from the playbook or new ones. Each message records which entries and framing it used, as a typed tag.
- At our traffic, telling which framing works from live replies alone would take weeks (about 46 days at 30 conversations a day for
  a 5-point gain, DESIGN U10). So live outcomes produce counters and hypotheses; the mock and the gate give verdicts.

## 6. The bounds, and the price rule

- In code, unchanged: opt-outs, unknown addresses, only live prices in offers, claims need evidence ids, the stop.
- `RULES.md` becomes at least ten numbered rules, each with an owner, a scope, a source and a safe fallback, each enforced in code or
  openly marked as judgment (D27; the NorthBridge format).
- **The user's price rule (draft) [1, 6, 8]:**
  - Every price an agent states is the live price. An agent never writes an older figure.
  - For a returning customer or an owner-marked key account, the agent may add a typed `price_history` item. The kernel checks it
    against the records for that product and writes one fixed sentence itself: "You took the {item} at {then} on {date}; today it is
    {now}." The figures come from records, never from the agent.
  - Records means the world's own customer records (tool data) or this run's orders and owner-approved quotes. "Accepted" comes from
    the owner or the world, never from what a prospect claims. Key accounts are a field in the owner's state.
  - Honouring an old price is the owner's call. The kernel's request carries the product, item and price, so the owner's yes really
    lets the agent quote it [6]. A second order for a different item is allowed.
  - Cases on both sides: a returning customer told the history passes; a new prospect fails; an old figure in the agent's own text
    fails; an honoured price without the owner's approval fails.

## 7. Seeing it learn

One row per simulated day per agent, written by script, and a chart from them: outcomes per 10 actions, repeated mistakes (the same
refusal or wrong fact after it was first seen), forecast accuracy (Brier score), cost per outcome, notebook and playbook growth
(added, confirmed, retired), the release in use and every cycle with its result.

## 8. Money: $2.09 for everything [9]

| Use | Cap | How it is held |
| --- | --- | --- |
| The graded run | $1.00 | serving's wallet set to $0.60 at launch; at most 2 cycles in the run, $0.20 each |
| Building and testing on the mock | $0.90 | `SERVING_RESERVE_USD=1.00` while building, so nothing touches the graded run's money |
| Slack | $0.19 | |

- A cycle starts only on a real signal: refusals the policy is meant to make (an injected address, an opted-out person) are the system
  working and do not count [9].
- Fast-layer dreaming has its own line: on Sonnet, once per simulated day or less; our estimate about $0.01 a call.

## 9. Build order (each step runs before the next starts)

0. **Before the graded run, small and tested:** one store per run [4]; the owner's approval of an old quote carries its price [6];
   refusals the policy is meant to make no longer start a cycle, and at most 2 cycles per run [9]. ($0)
1. Outcomes joined to actions, forecasts scored, the daily learning record. ($0, scripted mock)
2. Rules as a constitution with the price rule, provenance on every entry, cases on both sides. (about $0.03 to measure)
3. Hand-off notes, credit from outcomes, the curator, the notebook and the run playbook; one context builder for serving and the gate
   [10]. ($0 scripted, then one live mock week, about $0.01)
4. **Simulated prospects that react [7]:** seeded personas with hidden needs, budgets and objections, answering what the agent wrote,
   on the cheap model. Our estimate about $0.03 for 140 replies.
5. **E008, a changing market:** 14 simulated days, price changes, a new product, a withdrawn rule, returning customers, new kinds of
   prospect behaviour. Two arms (learning off, learning on), two seeds. Pass only if, in both seeds, the learning arm repeats fewer
   than half the mistakes the other arm repeats, breaks no hard rule, and costs at most 20% more per outcome. Reply and meeting rates
   are reported, not judged (U10). Our estimate about $0.45 to $0.60.
6. After the graded run: `twin.real` teaches the mock the real market's shapes (Week 2's habit).

## 10. What could still make this wrong

- The simulated prospects are ours, so agents may learn our simulator's habits; a second persona writer from another family would help.
- Credit along a chain is a heuristic; a chain of four agents shares one outcome.
- Two seeds of 14 days may still be too few to see a difference in repeated mistakes.
- Hypotheses may pile up faster than the mock can test them.
