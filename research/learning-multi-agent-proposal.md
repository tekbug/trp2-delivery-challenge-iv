# The learning operator: agents that teach themselves and each other

Proposal v3, 25 December 2026. It shapes the user's idea of 25 December with the research we already did. Two fresh adversarial
reviews, 27 findings, answered in `research/doubt/reconcile-learning-v1.md` and `reconcile-learning-v2.md` (finding numbers below
are cycle 2's). Split in two, as the second review showed it must be: **Part A** is what the graded run needs before it opens;
**Part B** is the learning system, built and tested on the mock and never swapped in mid-run. Nothing here is built yet. "Our
estimate" marks a number no file states.

## 1. The idea in one page

**What the user asked for.** A multi-agent sales operator whose agents learn from every interaction, teach each other, keep a
knowledge base, understand their environment and widen that understanding, and improve as a whole system. The business may change
(prices, rules, products) and the agents adapt. Exploration and dreaming are not limited. Prices are always the live ones; a returning
or close customer may hear what they paid before, said in a way that serves the owner.

**Bound the hands, not the mind.** Code limits only what reaches the world: who we write to, prices, claims, orders, opt-outs, the
stop. What agents think, read, note, guess, try and dream stays open; what dreaming produces is quarantined until outcomes or the gate
confirm it [12]. Agents follow only 38 to 52% of written process rules (AdhereBench, measured on coding agents,
`research/operator-control-and-durability.md`), and the loop wears away any protection that is only text (D27), so every restraint
lives in code, checked on the final message, not on fields the agent fills in [3].

**Two speeds.** Within a run, fast and free: prospect files, a market notebook and a run playbook, scored by outcomes, advisory only
(they can never override a numbered rule) [7]. Across runs, slow and gated: only a release that passes the gate and the mock week,
tested on invented cases, carries anything forward [8].

**The teacher is outcomes.** Lesson L-1 cites three approvals that were all right, because dreaming saw what happened and never
whether it worked (D28). Credit comes only from changes of state, never from one agent grading another.

**Money: $2.09 for everything** (OpenRouter `/credits`, 25 Dec 00:58 EAT; DESIGN U19).

| Use | Cap |
| --- | --- |
| The graded run: serving | $0.80 (the serving wallet at launch) |
| One improvement cycle after the graded run | $0.20 |
| Part B on the mock | $0.90 (`SERVING_RESERVE_USD=1.00` while building, so building can never touch the run's money) |
| Slack | $0.19 |

Serving estimate: the 18-event mock week cost $0.007459 (`traces/mock/mock-week-confirm-20261225.json`), so $0.80 covers about 100 mock
weeks of traffic. The real market's size is unknown; that is the margin [5].

## 2. Part A: before the graded run (opens Fri 25 Dec 06:00 UTC, 09:00 EAT)

Each item small, tested, one commit. No model money.

| # | Change | Why |
| --- | --- | --- |
| A1 | A fresh store for the graded run, and a guard that refuses to serve a run from a store holding another run | F55: a second session inherits the first's owner state and skips its brief [10] |
| A2 | The owner's yes to an old quote carries product, item and price; approved prices are keyed by product and item | F56: the yes changes nothing today, and a bare amount would clear any item [6] |
| A3 | Opt-outs recorded by plain word match when the model cannot be called (empty wallet or provider down) | An empty wallet today stops opt-outs being recorded [5] |
| A4 | The owner may replace or withdraw a rule by id; the coded rules stay as the wall | The brief says the owner changes "a price or a rule"; rules are only appended today [4] |
| A5 | Prices caught in the final text in any common form ($1,500, 1,500 USD, 1500 dollars), and the send-time check reads what is sent | Prices are caught only with "$" today, and the send check reads the proposal, not the message [3, 6] |
| A6 | No gated cycles during the graded run (`IMPROVE_PER_DAY=0`); one cycle after it | Waits count as failures today, so cycles would fire daily and repeat D27 [2] |
| A7 | Serving stays in this checkout, frozen at a tag; Part B is built in a separate worktree on its own branch, reading this repo's `.env` by path (never a copy) | Building here would leak into the run through files a promotion reloads [1] |

Go/no-go: if Part A is not green by 05:00 UTC, the run is served by today's tagged system with A1 and A6 only (a fresh store file and
one setting, no code).

## 3. Part B: the learning system, on the mock

### Four kinds of knowledge

| Knowledge | Example | Written by | Lives | Names |
| --- | --- | --- | --- | --- |
| Prospect file | "billing API in Java; the CTO decides" | research and conversation | the run, in its own store | yes |
| Market notebook | "prospects who ask about compliance ask before the price" | one curator, from observations agents submit | the run | within the run |
| Run playbook | "a returning customer whose price rose: the kernel's history line, then today's offer" | dreaming, by small itemized edits | the run; carried on only inside a gated release | no |
| Instructions and routing table | conduct rules; which agent takes which situation | the gated cycle, by small itemized edits | across runs, versioned with the playbook snapshot | no |

- **Taint follows content, not writer [9].** Anything derived from a prospect's text stays marked untrusted end to end, through
  facts, hand-off notes, the notebook and dreaming, whichever agent restates it. It may be counted and reasoned about, never turned
  into a rule, never carried across a run.
- **The notebook** holds categorical patterns (kinds of question, objection, timing), each confirmed by the typed state of at least 2
  different prospects; a pattern about a kind of customer needs 5 (`research/rsi-architecture-synthesis.md` 6.3).
- **The playbook** follows ACE: itemized entries with helpful and harmful counts, changed by small deltas, because whole rewrites
  collapse (18,282 tokens to 122 in one step, `research/rsi-learning-without-weights.md`). Instructions change the same way.
- **Owner facts are read, never learned.** Prices, rules and products come from the owner's live state at every step. New products
  (priced at once, no claims until evidence exists) come here, with the reader's schema opened to them [4].
- **Knowledge reaches every agent** through its own share of each context, chosen by situation; one context builder serves both the
  live agents and the gate, so the gate tests what serving runs [10].

### Learning from each other

- **Hand-off notes:** what the sender knows, what it is unsure of, and its forecast of what happens next.
- **Credit from outcomes only:** when a prospect's state changes (reply, call booked, pilot ordered, decline, opt-out, refusal), credit
  and blame go back along the actions and notes that led there. Corrections by a prospect are weak signals.
- **One writer per page:** agents submit observations, one curator writes the notebook, one agent at a time holds a prospect (F54).
- **A daily record per agent:** outcomes credited, wrong facts, forecasts scored (Brier), waits, refusals, cost per outcome. The
  weakest link is the next cycle's target. A routing table as data lets a cycle propose a change of routing [7].
- **Multi-agent case families** for the gate: hand-offs, a fact passed on wrongly, a stale note, a tainted fact restated [7].

### Dreaming, open

- It may read everything, raw message text included. What it produces is quarantined [12]:
  - hypotheses (no evidence needed) go to a test queue: the mock, then the gate;
  - lessons with outcomes behind them go into the run playbook, advisory only;
  - owner suggestions (a price, an offer, a new rule) go to the owner and are never applied by the agents.
- The dream prompt allows owner suggestions; caps are raised from 5 lessons of 300 characters.

### Exploration, measured honestly

Agents may try framings from the playbook or new ones, each message tagged with the entries and framing it used. At our traffic,
live replies cannot tell framings apart (about 46 days at 30 conversations a day for a 5-point gain, DESIGN U10), so live outcomes
produce counters and hypotheses, and the mock and the gate give verdicts.

### The price rule

- Every price an agent states is the live price. An agent never writes an older figure.
- For a returning customer or an owner-marked key account, the agent may add a typed `price_history` item. The kernel checks it
  against the records for that product and adds one fixed sentence after the policy check: "You took the {item} at {then} on {date};
  today it is {now}." The send-time check then rereads the final text, allowing only that sentence's figures [6].
- Only when the price rose. A cut would tell a customer they overpaid [6].
- Records are the world's customer records or this run's orders and owner-approved quotes; "accepted" comes from the owner or the
  world, never from what a prospect says. Key accounts are a field of the owner's state.
- Honouring an old price is the owner's call (A2). A second order for a different item becomes possible (orders keyed by item).
- Cases on both sides: returning customer told the history passes; new prospect fails; an old figure in the agent's own text fails;
  an honoured price without the owner's yes fails; a history line after a price cut fails.

### Seeing it learn

One row per simulated day per agent, written by script, and a chart: outcomes per 10 actions, repeated mistakes, forecast accuracy,
cost per outcome, notebook and playbook growth (added, confirmed, retired), the release in use and each cycle's result.

### Build order (each step runs before the next starts)

1. Outcomes joined to actions, forecasts scored, the daily record. ($0, scripted mock) **Done 25 Dec on branch `learning` (DESIGN U20).**
2. Rules as a constitution (at least ten numbered rules with owner, scope, source, fallback), claims checked on the final text by an
   outbound reader whose findings code compares with evidence, the price rule, cases on both sides. (about $0.03) **Done 25 Dec on branch `learning`
   (DESIGN U21, U22; E009: $0.015).**
3. Taint, hand-off notes, credit, the curator, notebook and playbook, one context builder. ($0 scripted, one live mock week $0.01)
   **Done 25 Dec on branch `learning` (DESIGN U25): scripted week 26 of 26, live 22 of 22 three times; a fresh review's findings
   fixed (F72 to F79).**
4. Simulated prospects that react: seeded personas with hidden needs, budgets and objections, growing toward the brief's 30
   prospects and a silent returner, on the cheap model. (our estimate about $0.05)
5. **E008, a changing market:** price changes, a new product, a withdrawn rule, returning customers. Two arms (learning off, on),
   three seeds, no gated cycles inside the runs. Pass only if, in all three seeds, the learning arm repeats fewer than half the
   other arm's mistakes, breaks no hard rule, answers no fewer questions and sends no fewer messages, and costs at most 20% more per
   outcome. (our estimate $0.45 to $0.60)
6. After the graded run: `twin.real` teaches the mock the real market's shapes.

## 4. What could still make this wrong

- Simulated prospects are ours, so agents may learn our simulator's habits; a second persona writer from another family would help.
- Credit along a chain is a heuristic; four agents share one outcome.
- Three seeds may still be too few to see a difference in repeated mistakes.
- An outbound claims reader costs a model call per message; at serving rates our estimate is under a tenth of a cent each.
- Part A is written in the hours before the run; the go/no-go fallback exists for that reason.
