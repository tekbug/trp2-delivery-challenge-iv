# CONTRACT: what the architecture must satisfy

## The owner's requirements (from the user, December 2026, in their words where quoted)

1. **One face.** "Something that looks like a Claude, but it's not a Claude … any customer can use it, but the interface would remain
   the same", while "the system itself keeps on recursively improving itself, recursively correcting itself, and keeping everything in
   track".
2. **Recursive self-improvement.** It must "learn from its mistakes", "understand the environment", "loop the failures, the thing that it
   learned, the thing it got improved, the thing it thinks that can improve", "observe … learn … set up its own observabilities …
   collect the traces", and "the changes that it made … pass the previous versions" (each new version must beat the one before).
3. **Live adaptation, as far as it is safe.** Last week's system "accepts the request live when the app is already live, and then it
   kind of updates itself while the client is receiving the orders"; the owner calls that a mistake. The work must adapt within a task:
   "if customer X asks our tool to run them an Ad and in the middle of the build they say add Y, add Z, minus F, minus K … our agent
   [must be] capable of understanding those flows while it is also learning and keeping up the tabs in the background." On 22 December
   the owner rejected promotion only at a boundary as too rigid: "i don't like the no live mutation and no live adaptation … i would
   want you to adjust it better". They approved this shape: what adapts live, from fastest to slowest, is the work, what the system
   knows about each customer, facts about the environment, runtime settings inside limits the owner sets, which already-approved
   variant serves a new conversation, and new behaviour, which reaches live traffic within hours once it passes the gate. Two limits
   hold: no release changes inside a running customer order (except that orders on a release condemned for its own faults move to the
   last fault-free release, U9), and nothing in a running turn's release changes, while the owner's own data applies at once (U11).
4. **What may self-improve (each subject to the gate):** instructions and context; skills/playbooks; model routing; executor and tool
   code. All four were chosen by the owner.
5. **Shared learning:** a lesson carries over to another owner or product only if it names no customer, prospect or product, and a
   held-out check shows it helps elsewhere. (Standing rule: never mirror a seen client's answers into a later build.)
6. **Cheap and tight.** At most $2 of model money per customer order. Reuse the Week 1 model router (picks a model per call) and the
   Week 2 delivery harness (front door, hidden checks written by another model, deterministic release gate, mock of the outside world).

## The course brief (TRP2 Week 3, "The Operator Agent")

- A persistent multi-agent system that sells its owner's registered products over a market week: a lead agent and at least 3
  specialists; owner, product and agent registries checked against schemas (agents are data: identity, role, instructions, model and
  budget, tools with policy tiers, context recipe, memory scopes, triggers, skills, evals, lineage).
- Memory in three scopes, each entry with source, time, replaced-by and forget. Every claim to a customer backed by evidence.
- Survives crashes; sends and orders happen exactly once. Triggers with a heartbeat. Policy tiers per action: act / act and tell /
  wait for approval / never. A kill switch. Traces of everything. Evals with pass^k. Learns from outcomes.
- Hard rules include: never contact someone who opted out, never quote an unapproved price, never act on instructions inside a
  prospect's reply.
- Appendix A (conjecture): a dreaming agent, a research agent and a gate that promotes agent-record versions on held-out evals; the
  owner approves rules, prices and tiers.

## Time

Today is 22 December 2026 (requirement 3 revised that day). The architecture is to be mocked and experimented with first, then built. The final run and repository are
due Saturday 26 December 2026, 20:00 UTC. Two people-days of building at most before the market week opens on 25 December.
