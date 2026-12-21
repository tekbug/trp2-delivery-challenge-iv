# Research: what to read, and for which choice

Notes from primary sources, one file per topic, each with its links. Use the skill `research`: read the source that owns the fact, not a
write-up of it. The sources below are the brief's own references, with the links taken from the brief's PDF. **None has been read for this
week yet**; a note in this folder marks one as read.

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
