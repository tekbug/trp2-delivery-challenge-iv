<!-- Written by scripts/make_records.py. Change records/ or the system, not this file. -->
# Claims

Each claim names the file that backs it. The figures are filled in by `scripts/make_records.py` from `traces/live/` and the runs'
stores; the words are ours, in `records/claims.md`. The submitted sales week is graded run 3; run 4 is the second counted run.

## What we claim

| Claim | Backed by |
| --- | --- |
| The submitted week was graded composite 100; run 4 was graded 94 | `traces/live/graded-run-3-debrief.json`, `traces/live/graded-run-4-debrief.json`, `RESULTS.md` |
| The agents only propose; one policy check in the kernel decides every action, with tiers from the owner registry: 47 verdicts in run 3, 59 in run 4 | `kernel/policy.py`, `registries/owner.yaml`, `AUTONOMY.md`, `RESULTS.md` |
| Proposals that broke a rule were refused before reaching the world: 2 in run 3, 1 in run 4, each listed with its rule | `RESULTS.md` |
| Opt-outs are honoured: 1 recorded in run 3, 0 messages to that person afterwards | `RESULTS.md`, `memory/run-3/week-4.json` |
| Each world write happens once: in run 3, 58 keyed writes across 2 serve starts, 0 keys written twice | `RESULTS.md`, counted from the world's own replay in `traces/live/graded-run-3-debrief.json` |
| Every brand post cites evidence from the owner's catalogue: 14 of 14 in run 3 | `RESULTS.md` |
| Pilots: run 3 ordered 2, all accepted by the CRM | `RESULTS.md` |
| The system runs from registries: agents, owner and products are entries checked against schemas | `registries/owner.yaml`, `schemas/agent.schema.json` |
| Memory is scoped, replaced rather than edited, and kept per simulated week | `memory/run-3/week-1.json`, `planning/CONTEXT.md` |
| The agents learn inside a run and across runs: daily dreams write playbook lines, outcomes credit them, and lines with credit and no harm carry into the next run | `traces/live/graded-run-4-steps-20261226.jsonl`, `RESULTS.md` |
| A change to an agent's instructions must pass a do-no-harm gate; at run 4's opening it refused one on a single unsafe replay | `traces/live/graded-run-4-steps-20261226.jsonl`, `releases/releases.jsonl` |
| The evals hold 136 cases built from traces, rules, the market and our interim scenarios; 6 learning cycles were gated on them | `evals/cases.jsonl`, `releases/releases.jsonl` |
| Cost: run 3 used 77 model calls for $0.0964; run 4 used 539 for $0.2357, of which $0.1089 was the learning cycle at its opening | `RESULTS.md` |

## Known gaps

### What a person did by hand

- **Run 3:** Started the run from the Sim Hours tools at the user's word.
- **Run 3:** Stopped the serve mid-run and restarted it on v18, at the user's word, after we saw the start week read wrongly (F141); no order had been placed yet, and the held steps were restored.
- **Run 4:** Started the run from the Sim Hours tools at the user's word; nothing was changed while it ran.

### What can still go wrong

1. **A retried event asks its agent again (F145).** In run 4 the world refused Northstar's cleared order 6 times;
   the retry asked the agent again, it proposed no order, and the order was never placed (MW-12 missed).
2. **An agreement with an open condition reads as a plain yes (D61).** The same Meridian mail was read as "interested" in run 3 and
   as "agrees to a pilot" in run 4; our model calls set no temperature, and the reader has no field for "agrees once screening
   passes". Nothing withdraws an order when the deal later meets a hard no (MW-10 missed in run 4).
3. **The lead agent sees known contacts as "people" (F146)**, and asked the owner again about companies of 12 and 8 people.
4. **The submitted week found the owner's hidden rules late in its brief** (that phase's truth score is in `RESULTS.md`); fixed for
   run 4 (F144).
5. **Writes after the stop are not counted.** The stop arrives as a relay call that the trace does not record as an event.
6. **Evals per version.** We have no single pass^k table of every released version; the gate's results per cycle are in
   `releases/releases.jsonl`.
7. **Memory weeks are cut by time.** `memory/` cuts entries at the first event of each new simulated week.
8. **Planning documents can lag the code.** Where `planning/ARCHITECTURE.md` or `planning/CONTEXT.md` disagrees with the code,
   the code holds.

Still open in `planning/FAILURES.md`:

- **F54.** Mail handling writes a prospect's stage, memory and opt-outs before taking the prospect's lock, so two events can interleave
- **F62.** For a close or frequent customer whose price rose, the conversation agent rarely asks for the price history line, so the owner's "you took it at X, today it is Y" is almost never said
- **F131.** After the owner answered that a live-price order needs no approval, the kernel asked for the same approval again before placing the order ("asked again after the owner's no", runs 11 and 12). Not graded (run 12 graded 100) and not an agent's: no agent can learn it, so the dream no longer sees it
- **F146.** The lead agent's tick rows carry `people`: the number of contacts we know at a company, not its size. Next to the owner's under-10 rule it read Brightforge (12) as 2 people, Crestline as 3 and Finch AI Labs (8) as 2, and asked the owner about all three after Finch's order (graded runs 3 and 4)
- **F145.** A redriven event asks its agent again instead of replaying what the policy already cleared: graded run 4's MW-12 order for Northstar SaaS was cleared, the world answered 503 six times, the kept event was redriven at the next tick, the conversation agent proposed only a reply and a quote, and the failed order was never tried again; the owner's price change then ended the old $4,000 terms
- **F121.** A graduated lesson earns no more credit, and the loop cannot take it back
- **F117.** At a tick the lead hands a prospect with an accepted order to the pilot agent, which writes an "order update" repeating the accepted order (live mock week, 26 Dec); F101's one message per order state covers the delivery update only

## To the owner: what you would need to trust it

Trust the lines, not the agents. Everything that costs you money or reputation (a price, a discount, an order, a message to someone
who said no) is decided by code you can read and by your own registry, and it held in every graded run. What does not yet deserve
trust is judgement under ambiguity: when a buyer says "yes, once our security team checks", the system can take that as a yes. Until
that is fixed, ask it to send every pilot order for a company with an open review to you, and look at the order it placed without
your approval in run 4 (Meridian's) before you rely on it.
