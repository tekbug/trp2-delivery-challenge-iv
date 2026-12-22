# Research: what to read, and for which choice

Notes from primary sources, one file per topic, each with its links. Use the skill `research`: read the source that owns the fact, not a
write-up of it.

## Notes written (21-22 December 2026)

Eleven were written by research agents in fresh contexts, each from primary sources with a link after every claim. The twelfth is from our
own Week 2 code and records. Each note ends with "Doubts" (where its evidence is weak) and "What this means" for us.

| Note | The question it answers |
| --- | --- |
| [week2-self-repair-baseline.md](week2-self-repair-baseline.md) | What Week 2's self-correcting loop really did, and why it was repair rather than learning |
| [rsi-learning-without-weights.md](rsi-learning-without-weights.md) | How agents improve by changing prompts, memory, playbooks and skills (Reflexion, ACE, GEPA, DSPy, Letta, dreaming) |
| [rsi-self-modifying-systems.md](rsi-self-modifying-systems.md) | Systems that rewrite their own code (Gödel Machine, STOP, ADAS, DGM, SICA, HGM, AlphaEvolve), and how they gamed their checks |
| [rsi-safety-and-gating.md](rsi-safety-and-gating.md) | Telling a better version from a lucky one, held-out sets, rollout and rollback, what the labs' frameworks say |
| [harness-amp-and-coding-agents.md](harness-amp-and-coding-agents.md) | Amp in depth, then Claude Code, Codex, Cursor, Cognition, Factory, OpenHands, Gemini CLI: loops, context, and how each is improved |
| [agent-platforms-registries-memory.md](agent-platforms-registries-memory.md) | Agents as versioned records, memory scopes, resumable runs, one agent or many, across 13 platforms |
| [operator-control-and-durability.md](operator-control-and-durability.md) | Defending against instructions hidden in replies, approval tiers, exactly-once sends and orders |
| [inner-loop-adaptation-and-environment.md](inner-loop-adaptation-and-environment.md) | Following a request that changes mid-task, learning the environment, keeping fast and slow loops apart |
| [adaptive-ai-adaption-labs.md](adaptive-ai-adaption-labs.md) | What Adaption Labs means by "adaptive AI", and whether it argues for a product changing itself while live |
| [live-learning-while-serving.md](live-learning-while-serving.md) | What an agent can safely learn while serving: memory written at serving time, its poisoning, test-time training, environment rules that check themselves |
| [live-online-learning.md](live-online-learning.md) | How production systems learn online without breaking constraints: bandits, logging, safe exploration, adaptive limits, and what works at tens of conversations a day |
| [live-continuous-delivery.md](live-continuous-delivery.md) | How teams ship to live services and agents continuously: pinning running work, draining, canaries at low traffic, automatic rollback |

## The synthesis, and how it was checked

- [rsi-architecture-synthesis.md](rsi-architecture-synthesis.md): what the notes add up to, the professor's four points, the proposed
  architecture (v3), build order, experiments and open decisions. Read this first.
- [doubt/](doubt/): the contract the reviewers checked against, drafts v1 and v2, and how each of the 126 findings from two doubt cycles
  was classified and answered.

## The brief's own references

The sources below are the brief's own references, with the links taken from the brief's PDF. Most are now covered by the notes above.

| Question | Source | For |
| --- | --- | --- |
| Which tools does the market week give us, and in what shapes? | The operator contract page in Sim Hours | Everything; see [sim-hours-contracts.md](sim-hours-contracts.md) |
| What enters each agent's context, and how is it kept small? | [Anthropic context engineering 2025](https://anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Manus 2025](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) | C5, C10, `CONTEXT.md` |
| How does a long-running agent carry work between sessions? | [Young 2025](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents), [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | C1, C5, C7 |
| One agent or several? | [Anthropic multi-agent 2025](https://www.anthropic.com/engineering/multi-agent-research-system), [Yan 2025](https://cognition.com/blog/dont-build-multi-agents) | C4 |
| Agents as records | [ADK Agent Config](https://adk.dev/agents/config/), [Claude Code subagents](https://code.claude.com/docs/en/sub-agents), [LangGraph assistants](https://docs.langchain.com/langsmith/assistants), [A2A Agent Registry](https://docs.cloud.google.com/agent-registry/a2a-protocol), [Agent Skills 2025](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) | C2, the agent schema |
| Memory, and dreaming | [Agent memory 2026](https://www.anthropic.com/research/components-of-agent-memory), [Managed Agents 2026](https://claude.com/resources/articles/new-in-claude-managed-agents), [Sleep-time compute 2025](https://arxiv.org/abs/2504.13171) | C5, C9 |
| How agents improve themselves, and how it goes wrong | [ACE 2025](https://arxiv.org/abs/2510.04618), [GEPA 2025](https://arxiv.org/abs/2507.19457), [DGM 2025](https://arxiv.org/abs/2505.22954) | C9 |
| Do agents follow written rules? | [AdhereBench 2026](https://arxiv.org/abs/2612.12229) | C6 |
| Instructions hidden in text an agent reads | [Greshake et al. 2023](https://arxiv.org/abs/2302.12173) | C10 |
| Which actions an agent may take alone | [Feng et al. 2025](https://arxiv.org/abs/2506.12469) | `AUTONOMY.md`, policy tiers |
| Repeated trials, pass^k | [τ-bench 2024](https://arxiv.org/abs/2406.12045) | Evals |
| Deep agents | [Chase 2025](https://www.langchain.com/blog/deep-agents) | C1 |

Background only, not needed for a choice: Dealroom 2026 and CellCog 2026 (the "AI CEO" Steve), EY 2026, Shapiro 2026, ChatGPT agent 2025, Gemini
tasks 2026 and Gemini Agent help. Their links are in the brief.
