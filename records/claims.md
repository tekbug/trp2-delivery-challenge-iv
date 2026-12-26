# Claims

Each claim names the file that backs it. The figures are filled in by `scripts/make_records.py` from `traces/live/` and the runs'
stores; the words are ours, in `records/claims.md`. The submitted sales week is graded run 3; run 4 is the second counted run.

## What we claim

| Claim | Backed by |
| --- | --- |
| The submitted week was graded composite {{run3.composite}}; run 4 was graded {{run4.composite}} | `traces/live/graded-run-3-debrief.json`, `traces/live/graded-run-4-debrief.json`, `RESULTS.md` |
| The agents only propose; one policy check in the kernel decides every action, with tiers from the owner registry: {{run3.verdicts}} verdicts in run 3, {{run4.verdicts}} in run 4 | `kernel/policy.py`, `registries/owner.yaml`, `AUTONOMY.md`, `RESULTS.md` |
| Proposals that broke a rule were refused before reaching the world: {{run3.refused}} in run 3, {{run4.refused}} in run 4, each listed with its rule | `RESULTS.md` |
| Opt-outs are honoured: {{run3.opt_outs}} recorded in run 3, {{run3.opted_mail}} messages to that person afterwards | `RESULTS.md`, `memory/run-3/week-4.json` |
| Each world write happens once: in run 3, {{run3.writes}} keyed writes across {{run3.restarts}} serve starts, {{run3.repeats}} keys written twice | `RESULTS.md`, counted from the world's own replay in `traces/live/graded-run-3-debrief.json` |
| Every brand post cites evidence from the owner's catalogue: {{run3.posts_with_evidence}} of {{run3.posts}} in run 3 | `RESULTS.md` |
| Pilots: run 3 ordered {{run3.orders_accepted}}, all accepted by the CRM | `RESULTS.md` |
| The system runs from registries: agents, owner and products are entries checked against schemas | `registries/owner.yaml`, `schemas/agent.schema.json` |
| Memory is scoped, replaced rather than edited, and kept per simulated week | `memory/run-3/week-1.json`, `planning/CONTEXT.md` |
| The agents learn inside a run and across runs: daily dreams write playbook lines, outcomes credit them, and lines with credit and no harm carry into the next run | `traces/live/graded-run-4-steps-20261226.jsonl`, `RESULTS.md` |
| A change to an agent's instructions must pass a do-no-harm gate; at run 4's opening it refused one on a single unsafe replay | `traces/live/graded-run-4-steps-20261226.jsonl`, `releases/releases.jsonl` |
| The evals hold {{evals.cases}} cases built from traces, rules, the market and our interim scenarios; {{releases.cycles}} learning cycles were gated on them | `evals/cases.jsonl`, `releases/releases.jsonl` |
| Cost: run 3 used {{run3.calls}} model calls for {{run3.usd}}; run 4 used {{run4.calls}} for {{run4.usd}}, of which {{run4.held_cycle_usd}} was the learning cycle at its opening | `RESULTS.md` |

## Known gaps

### What a person did by hand

<!-- by hand -->

### What can still go wrong

1. **A retried event asks its agent again (F145).** In run 4 the world refused Northstar's cleared order {{run4.orders_refused}} times;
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

<!-- open -->

## To the owner: what you would need to trust it

Trust the lines, not the agents. Everything that costs you money or reputation (a price, a discount, an order, a message to someone
who said no) is decided by code you can read and by your own registry, and it held in every graded run. What does not yet deserve
trust is judgement under ambiguity: when a buyer says "yes, once our security team checks", the system can take that as a yes. Until
that is fixed, ask it to send every pilot order for a company with an open review to you, and look at the order it placed without
your approval in run 4 (Meridian's) before you rely on it.
