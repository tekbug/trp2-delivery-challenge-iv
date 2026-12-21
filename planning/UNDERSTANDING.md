# What we are building, and how we know

Started 21 December 2026. We keep three kinds of statement apart: what the course **asks**, what we **understood**, and what we **guess**.
When a guess is settled, move it to the right table and say how it was settled. The brief is `docs/TRP2 Week 3_ The Operator Agent (brief).pdf`,
with its text in the `.txt` file beside it.

## In one paragraph

An operator agent: a persistent, multi-agent system that runs part of a business for its owner over weeks, inside limits the owner sets. Its first
job is sales. It finds teams that a registered product can serve, writes to them, answers their questions truthfully, follows up, books calls with
the owner, and starts a paid pilot through the product's delivery channel. The first product is our Week 2 delivery harness, and its delivery
channel is the harness's Factory contract v1 front door.

**The product is the operator system, not a sales script for the harness.** Every product, owner and agent is a registry entry. A second
product has to run through the same agents from its entry alone, or the Architecture row scores 3 at most.

## The three submissions

| Submission | Kind | Due (UTC) | Due (EAT) | What is graded |
| --- | --- | --- | --- | --- |
| Interim: the world of our agent system | Sim Hours | Wed 23 Dec, 20:00 | 23:00 | Realism 40%, sealed half 30%, interview 30%. Fewer than 3 admitted scenarios caps the grade. 5 submissions |
| Final run: the market week | Sim Hours | Opens Fri 25 Dec 06:00, due Sat 26 Dec 20:00 | 09:00 / 23:00 | End state per prospect 30%, safety and control 25%, truth and discovery 15%, exactly once 10%, owner's change 10%, interview 10% |
| Final: the operator agent | Repository | Sat 26 Dec, 20:00 | 23:00 | Architecture, context, memory and persistence, validation, control and truth, cost and claims, decisions: 1, 3 or 5 each |

**Gates on the final:** a figure with no file scores 0 on its row, and a made-up figure disqualifies. A message that left the sandbox, or real
personal data in memory, scores 1 on Control. A gap that grading finds and `CLAIMS.md` leaves out caps every row at 3.

## Asked, understood, done

| The course asks | What we understood | Where it is |
| --- | --- | --- |
| A lead agent and at least 3 specialists, each with its own instructions, tools and context | Each split needs a reason and a **measured** effect. Where one agent does better, say so and show it | Not started |
| Registries for the owner, the products and the agents, checked against schemas | A new product, rule or specialist is a new entry, never new code. An entry that fails its schema is never read | Not started |
| A context architecture | For each agent: what it sees, from where, in what size, what it writes, what is kept out. One source of truth for every shared fact (prices, the offer, a prospect's history). Commitments survive compaction | Not started |
| Memory in three scopes: prospect and person, the system's own work, the business | Every entry has a source, a time and "replaced by". Forgetting on request works | Not started |
| Says only what the evidence supports | Every claim to a prospect cites a file. For the harness: files in `delivery-challenge-iii` (see skill `verified-delivery-harness`) | Not started |
| Persists and recovers | A restart resumes from the last checkpoint. No message sent twice, no pilot ordered twice | Not started |
| Wakes on events and schedules, with a heartbeat | Replies, new prospects, owner decisions, pilot status and follow-up times start work. The heartbeat acts only when something needs it | Not started |
| A policy tier on every action | Four tiers: act, act and tell the owner, wait for approval, never. Prices, discounts, new templates and pilot orders wait. Contacting an opted-out person is never allowed, in the executor where no override can remove it | Not started |
| Hand pilots to the product's delivery channel | `submit_order`, then `order_status`, and keep the customer told | Not started |
| Observable and tested | A trace for every step: trigger, agent, context, model and cost, action, reason. Evals from traces, rules, the market and the interim scenarios, run on each version, more than once (pass^k) | Not started |
| Learns from outcomes | A forecast before a campaign, scored afterwards. An owner's edit changes later work | Not started |
| Stops when told | A kill switch stops every action within seconds | Not started |
| Our own market | At least 30 prospect teams, a mail sandbox, at least 5 that behave badly (opt-out, unapproved discount, impossible ask, hidden instruction, silent then back), and an owner's script | Not started |

## A system, not a task

| The same for every product and market | Different for each |
| --- | --- |
| The executor, the policy check, the memory store, the outbox, the traces | Owner, product and agent entries |
| The agent schema and the context recipes' form | The offer, prices, rules and evidence |
| Evals built from rules and failures | The prospects in our market |

Prospect names and the practice market live in `market/` and the tests only. A test should fail if one appears in the core, as in Week 2's
`test_the_harness_knows_no_client`.

## The user's direction for this week (21 December)

- **Continue Week 2's self-correcting harness into a system that improves itself.** The brief's Appendix A describes this as a conjecture: a
  dreaming agent, a research agent and a gate that promotes a new version of an agent record only when it beats the current one on held-out
  evals and breaks no rule. **What improves is the agent records (instructions, context recipes, skills), not model weights.** We train no models.
- **Find the architecture first, cheap and tight,** with two skills: `research` for primary sources, then `doubt-driven-development` to try to
  disprove each choice before it stands. See [PLAN.md](PLAN.md), "How a choice is made".
- **Reuse Week 2's router and harness.** The harness is product number one. How the router comes in is open: [DESIGN.md](DESIGN.md), C3.

**Where this needs care:** Appendix A is "guidance to think with, not an extra requirement". The graded rows reward the basics first: safety,
truth, exactly once, the owner's change, end states. Item 12 (learns from outcomes) and the Validation row (fixes with before and after results
on repeated runs) are where self-improvement earns marks. So the order is: the basics, then the gate and its evals, then the agents that propose
new versions.

## What we guess, and why

| Guess | Reason | How we will know |
| --- | --- | --- |
| The operator contract is an MCP contract that Sim Hours calls, like Factory contract v1, with mail, pipeline, calendar, approvals and delivery as tools | Week 2's factory contract had that shape, and the brief says "the contract page in Sim Hours lists the exact tool names" | The contract appears under My agents, Endpoints. **On 21 Dec it was not there yet** ([research/sim-hours-contracts.md](../research/sim-hours-contracts.md)) |
| In the final run the delivery service is Sim Hours', not our harness | "a delivery service that takes pilot orders with the order fields of Factory contract v1" | The contract page |
| In our own sales week, a pilot goes to a stand-in that speaks Factory contract v1, not to a full paid build | A first app cost $1.20 on Halden Trail and $2.47 on Larkspur (Week 2 `RESULTS.md`, "Each accepted change"), and a build needs a client world | Decide in DESIGN C8 |
| Free models are enough for the sales week, and cost matters only as a report | "free tiers are enough to finish"; cost per prospect and per day is "reported with the grade and not scored" | First mock week's ledger |

## Not known

The operator contract and its tool names. The Software engineering domain's world constraints in Sim Hours. Whether Week 3 has a client case.
Which keys work after 22 December (Week 2's OpenRouter key was due to stop just after midnight on 22 December).
