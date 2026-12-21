# Agent platforms: agents as data, context, memory, runs, many agents, self-improvement

Read on 21 December 2026, EAT evening, from primary sources only (vendor docs, specs, first-party engineering posts, papers). Each claim is
followed by its link. Numbers are copied exactly from the page named. Sentences are paraphrased; identifiers (`field_names`) are as the
docs spell them. Where a page could not be opened, the claim is marked **unverified**.

## 1. In one paragraph

The leading platforms have converged on four things. (1) **An agent is a versioned configuration record, not code**: Claude Managed Agents
(`name`, `model`, `system`, `tools`, `mcp_servers`, `skills`, `multiagent`, `metadata`, an auto-incrementing `version`, 409 on a stale
update), LangSmith Assistants (edit makes a new version, promote or roll back), ADK Agent Config (YAML), CrewAI (JSONC/YAML), Salesforce
Agent Script (a DSL) and A2A Agent Cards (a public, versioned description). Runs **pin a version**, and a lead agent pins the versions of
the specialists it lists. (2) **The run lives in an append-only log outside the model and outside the harness process**. Managed Agents
restart a crashed harness from the session log with `wake(sessionId)`. LangGraph checkpoints every super-step and keeps the writes of nodes
that finished. Nobody promises exactly-once side effects: replay re-runs steps after the last checkpoint. (3) **Memory has scopes and an
audit trail**: session, user and app (ADK `user:`/`app:` prefixes), stores attached read-only or read-write (Managed Agents, at most 8 per
session, immutable versions kept 30 days), TTLs (AgentCore, at least 31 days), and LLM consolidation that merges, updates or deletes
superseded entries (AgentCore, Vertex Memory Bank via ADK, CrewAI, LangMem). **Dreaming** (Anthropic, Letta) is an offline job that turns past
transcripts into a *new* memory store and never touches its input. (4) **Many agents cost many tokens**: about 15 times a chat for
Anthropic's research system, 3-10x a single agent in Anthropic's 2026 guidance. The multi-agent setups that hold up are a lead plus
context-isolated readers, or a separate verifier, with **one writer**. Anthropic (lead and subagents), OpenAI ("start with one agent"),
Cognition (single-threaded writes) and Google (only single-turn sub-agents run in parallel) all point the same way. Improving an agent from
its traces is done as gated changes to a versioned record: graders or rubrics, regression suites built from real failures, and a human
approving the diff (OpenAI cookbooks, Sierra, Managed Agents outcomes). None of the platforms ships unattended self-modification of agent
instructions as a production feature.

## 2. Sources

| Alias | Title | Org | Date | Link | What I read |
| --- | --- | --- | --- | --- | --- |
| A-BEA | Building effective AI agents | Anthropic | 19 Dec 2024 | [link](https://www.anthropic.com/engineering/building-effective-agents) | Full post |
| A-MULTI | How we built our multi-agent research system | Anthropic | 13 Jun 2025 | [link](https://www.anthropic.com/engineering/multi-agent-research-system) | Full post |
| A-CTX | Effective context engineering for AI agents | Anthropic | 29 Sep 2025 | [link](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Full post |
| A-SKILLS | Equipping agents for the real world with Agent Skills | Anthropic | 16 Oct 2025 (update 18 Dec 2025) | [link](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) | Full post |
| A-HARN | Effective harnesses for long-running agents | Anthropic | 26 Nov 2025 | [link](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Full post |
| A-WHEN | Building multi-agent systems: when and how to use them | Anthropic (claude.com) | 23 Jan 2026 | [link](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them) | Full post |
| A-MA-ENG | Scaling Managed Agents: Decoupling the brain from the hands | Anthropic | 8 Apr 2026 | [link](https://www.anthropic.com/engineering/managed-agents) | Full post |
| A-MA-NEW | New in Claude Managed Agents: dreaming, outcomes, and multiagent orchestration | Anthropic (claude.com) | 19 May 2026 (page date) | [link](https://claude.com/blog/new-in-claude-managed-agents) | Full post |
| A-MA-AGENT | Define your agent | Claude docs | current | [link](https://platform.claude.com/docs/en/managed-agents/agent-setup) | Full page |
| A-MA-SESS | Start a session | Claude docs | current | [link](https://platform.claude.com/docs/en/managed-agents/sessions) | Full page |
| A-MA-MULTI | Multiagent orchestration | Claude docs | current | [link](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration) | Full page |
| A-MA-MEM | Using agent memory | Claude docs | current | [link](https://platform.claude.com/docs/en/managed-agents/memory) | Full page |
| A-MA-DREAM | Dreams | Claude docs | current (research preview) | [link](https://platform.claude.com/docs/en/managed-agents/dreams) | Full page |
| A-MA-OUT | Define outcomes | Claude docs | current | [link](https://platform.claude.com/docs/en/managed-agents/define-outcomes) | Full page |
| A-MEM26 | The components of agent memory | Anthropic | 6 Nov 2026 | [link](https://www.anthropic.com/research/components-of-agent-memory) | Full post |
| A-CC-SUB | Create custom subagents | Claude Code docs | current | [link](https://code.claude.com/docs/en/sub-agents) | First 100,000 of ~114,000 characters |
| A-CC-MEM | How Claude remembers your project | Claude Code docs | current | [link](https://code.claude.com/docs/en/memory) | Full page |
| A-SDK-SESS | Work with sessions (Agent SDK) | Claude Code docs | current | [link](https://code.claude.com/docs/en/agent-sdk/sessions) | Full page |
| G-CONFIG | Agent Config | Google ADK | current | [link](https://adk.dev/agents/config/) | Full page |
| G-STATE | State | Google ADK | current | [link](https://adk.dev/sessions/state/) | Full page |
| G-MEM | Memory | Google ADK | current | [link](https://adk.dev/sessions/memory/) | Full page |
| G-WF | Workflows | Google ADK | current | [link](https://adk.dev/workflows/) | Overview page |
| G-COLLAB | Collaborative workflows | Google ADK | current (ADK 2.0+) | [link](https://adk.dev/workflows/collaboration/) | Full page |
| G-A2A | A2A Protocol Specification | A2A project | v1.0.0 | [link](https://a2a-protocol.org/latest/specification/) | First 200,000 of ~258,000 characters |
| G-REG | Agent Registry: A2A protocol | Google Cloud | not dated | [link](https://docs.cloud.google.com/agent-registry/a2a-protocol) | Full page |
| O-AGENTS | Agents | OpenAI Agents SDK | current | [link](https://openai.github.io/openai-agents-python/agents/) | Full page |
| O-HANDOFF | Handoffs | OpenAI Agents SDK | current | [link](https://openai.github.io/openai-agents-python/handoffs/) | Full page |
| O-GUARD | Guardrails | OpenAI Agents SDK | current | [link](https://openai.github.io/openai-agents-python/guardrails/) | Full page |
| O-TRACE | Tracing | OpenAI Agents SDK | current | [link](https://openai.github.io/openai-agents-python/tracing/) | Full page |
| O-SESS | Sessions | OpenAI Agents SDK | current | [link](https://openai.github.io/openai-agents-python/sessions/) | Full page |
| O-GUIDE | A practical guide to building agents | OpenAI | PDF metadata: created 7 Apr 2025 | [link](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf) | Full PDF (text extracted locally) |
| O-ORCH | Agent orchestration guide | OpenAI | current | [link](https://developers.openai.com/api/docs/guides/agents/orchestration?lang=python) | Full page |
| O-LOOP | Build an agent improvement loop with traces, evals, and Codex | OpenAI Cookbook | not dated | [link](https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement_loop) | First 100,000 of ~127,000 characters |
| O-SELF | Self-evolving agents: autonomous agent retraining | OpenAI Cookbook (with Bain) | not dated, marked archived | [link](https://developers.openai.com/cookbook/examples/partners/self_evolving_agents/autonomous_agent_retraining) | Full page |
| O-AB | Agent Builder (retirement notice) | OpenAI | current | [link](https://developers.openai.com/api/docs/guides/agent-builder) | Full page |
| L-DEEP | Deep Agents | LangChain (Harrison Chase) | 30 Jul 2025 | [link](https://www.langchain.com/blog/deep-agents) | Full post |
| L-DA-REPO | deepagents README | LangChain | current | [link](https://github.com/langchain-ai/deepagents) | README |
| L-DA-DOCS | Deep Agents overview | LangChain docs | current | [link](https://docs.langchain.com/oss/python/deepagents/overview) | Full page |
| L-PERSIST | Persistence | LangGraph docs | current | [link](https://docs.langchain.com/oss/python/langgraph/persistence) | Full page |
| L-CKPT | Checkpointers | LangGraph docs | current | [link](https://docs.langchain.com/oss/python/langgraph/checkpointers) | Full page |
| L-DUR | `Durability` type | LangGraph API reference | current | [link](https://reference.langchain.com/python/langgraph/types/Durability) | Full entry |
| L-ASSIST | Assistants | LangSmith docs | current | [link](https://docs.langchain.com/langsmith/assistants) | Full page |
| L-LANGMEM | LangMem conceptual guide | LangChain | current | [link](https://langchain-ai.github.io/langmem/concepts/conceptual_guide/) | Full page |
| M-MANUS | Context Engineering for AI Agents: Lessons from Building Manus | Manus (Yichao "Peak" Ji) | 18 Jul 2025 | [link](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) | Full post |
| LT-BLOCKS | Memory blocks | Letta docs | current | [link](https://docs.letta.com/guides/agents/memory-blocks) | Full page |
| LT-ARCH | Archival memory | Letta docs | current | [link](https://docs.letta.com/guides/agents/archival-memory) | Full page |
| LT-DREAM | Memory & dreaming | Letta docs | current | [link](https://docs.letta.com/guides/agents/architectures/sleeptime) | Full page |
| LT-AF | Agent File | Letta docs | current (format marked legacy) | [link](https://docs.letta.com/guides/agents/agent-file) | Full page |
| LT-SLEEP | Sleep-time Compute: Beyond Inference Scaling at Test-time (Lin et al.) | Letta / UC Berkeley | 17 Apr 2025 | [link](https://arxiv.org/abs/2504.13171) | Abstract |
| MS-M1 | Magentic-One: a generalist multi-agent system | Microsoft Research | 4 Nov 2024 | [link](https://www.microsoft.com/en-us/research/articles/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/) | Full article |
| C-DONT | Don't Build Multi-Agents (Walden Yan) | Cognition | 12 Jun 2025 | [link](https://cognition.com/blog/dont-build-multi-agents) | Full post |
| C-WORK | Multi-Agents: What's Actually Working (Walden Yan) | Cognition | 22 Apr 2026 | [link](https://cognition.com/blog/multi-agents-working) | Full post |
| AWS-MEM | AgentCore Memory: memory types | AWS | current | [link](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html) | Full page, plus [strategies](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-strategies.html) |
| AWS-STRAT | AgentCore Memory: built-in strategies | AWS | current | [link](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/built-in-strategies.html) | Full page |
| AWS-TTL | AgentCore Memory: time-to-live for long-term records | AWS | current | [link](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-record-ttl.html) | Full page |
| AWS-POL | Policy in AgentCore | AWS | current | [link](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy.html) | Full page |
| AWS-ID | AgentCore Identity | AWS | current | [link](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/identity.html) | Overview page |
| SF-GRAPH | Agentforce's Agent Graph: toward guided determinism with hybrid reasoning (Phil Mui) | Salesforce Engineering | 20 Oct (year not shown) | [link](https://engineering.salesforce.com/?p=7847) | Full post |
| SF-SCRIPT | Hybrid reasoning: Agentforce Builder and Agent Script | Salesforce Architects | not dated | [link](https://architect.salesforce.com/docs/architect/fundamentals/guide/hybrid-reasoning-agentforce-builder-agent-script) | Full page |
| SI-ADLC | The agent development life cycle (Clay Bavor, Bret Taylor) | Sierra | 3 Jun 2024 | [link](https://sierra.ai/blog/agent-development-life-cycle) | Full post |
| CR-AGENTS | Agents | CrewAI docs | current | [link](https://docs.crewai.com/en/concepts/agents) | Full page |
| CR-MEM | Memory | CrewAI docs | current | [link](https://docs.crewai.com/en/concepts/memory) | Full page |
| HF-SMOL | What are agents? | Hugging Face smolagents | v1.26.1 docs | [link](https://huggingface.co/docs/smolagents/conceptual_guides/intro_agents) | Full page |

**Could not open (claims from them are unverified):** Letta's sleep-time blog post (`letta.com/blog/sleep-time-compute`, HTTP 403); the
Salesforce developer blog on Agent Script (HTTP 403); the LangGraph durable-execution how-to (it now redirects to the persistence page, so
the guidance on tasks and idempotency could not be read); the inner pages of Vertex AI Memory Bank (they returned only navigation text);
Microsoft AutoGen's own docs (not read, only Magentic-One).

## 3. Platform by platform

### 3.1 Anthropic

**Patterns and the default stance.** Workflows run LLMs through predefined code paths; agents direct their own process and tool use. The
advice is to find the simplest solution and add complexity only when needed. Five workflow patterns are named: prompt chaining, routing,
parallelization, orchestrator-workers, evaluator-optimizer ([A-BEA](https://www.anthropic.com/engineering/building-effective-agents)).
Frameworks can hide the underlying prompts, so starting from the API directly is recommended ([A-BEA](https://www.anthropic.com/engineering/building-effective-agents)).

**Multi-agent research system.** An orchestrator-worker design: a lead agent plans and spawns subagents, and a CitationAgent adds citations
at the end ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). With Opus 4 as lead and Sonnet 4 subagents, it
beat single-agent Claude Opus 4 by **90.2%** on an internal research eval. Agents use **about 4×** the tokens of chat, and multi-agent
systems **about 15×** ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). On BrowseComp, three factors explained
**95%** of performance variance, and token usage alone explained **80%** ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)).
Poor fits: domains where all agents must share the same context, and most coding, which has fewer truly parallel pieces
([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). The lead runs subagents synchronously, which is a stated
bottleneck ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). Memory: the lead saves its plan to Memory, because
a context over **200,000** tokens is truncated ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). Durability:
the system can resume from where the agent was when an error happened, uses retry logic and regular checkpoints, and ships with rainbow
deployments so running agents are not disrupted ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). Evals began
with **about 20** queries, graded by a single LLM call that gives a 0.0-1.0 score and pass/fail ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)).
**Self-improvement from traces:** a tool-testing agent rewrote flawed tool descriptions, giving a **40%** drop in task completion time for
later agents ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). An early failure was spawning **50** subagents
for simple queries ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)).

**Context engineering.** Context is a finite attention budget that degrades with length ("context rot"). The goal is the smallest set of
high-signal tokens ([A-CTX](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). Practices: system prompts
at the right altitude, minimal non-overlapping tools, a few canonical examples, and just-in-time loading through lightweight identifiers
(paths, queries, links) ([A-CTX](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). For long horizons:
compaction (Claude Code summarizes the history and continues with the **five** most recently accessed files; clearing tool results is the
lightest form), structured notes outside the window (to-do lists, NOTES.md), and subagents that return a summary of **1,000-2,000** tokens
([A-CTX](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).

**Long-running harness.** Each new session starts with no memory. The fix is an initializer agent (writes `init.sh`, a progress file, the
first git commit) plus a coding agent that does one feature per session ([A-HARN](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)).
State lives in a JSON feature list (**over 200** features, all failing at first, where agents may change only `passes`), `claude-progress.txt`
and git history. JSON was chosen because the model is less likely to overwrite it wrongly than Markdown ([A-HARN](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)).
Whether one general agent or several (tester, QA) works best is listed as an open question ([A-HARN](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)).

**Skills.** A skill is a folder with `SKILL.md`, whose YAML frontmatter needs `name` and `description`. Loading is progressive: metadata at
startup, the body when relevant, linked files on demand. Skills may bundle code ([A-SKILLS](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)).
Install only from trusted sources. Agents creating, editing and evaluating their own skills is stated as a future hope, not a feature. Agent
Skills became an open standard on 18 Dec 2025 ([A-SKILLS](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)).

**Claude Code subagents (agents as files).** A subagent is a Markdown file with YAML frontmatter. Only `name` and `description` are
required. Other fields: `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `autoCompactWindow`, `skills`, `mcpServers`,
`hooks`, `memory`, `background`, `omitClaudeMd`, `effort`, `isolation`, `color`, `initialPrompt`, `experimental`. Unknown fields are ignored
silently ([A-CC-SUB](https://code.claude.com/docs/en/sub-agents)). **Override by location:** managed settings (1), `--agents` flag (2),
`.claude/agents/` (3), `~/.claude/agents/` (4), plugin (5). The higher priority wins on a name clash ([A-CC-SUB](https://code.claude.com/docs/en/sub-agents)).
**Memory scopes** per subagent: `user`, `project` (the recommended default) and `local`. The first **200 lines or 25KB** of its `MEMORY.md`
enter its system prompt ([A-CC-SUB](https://code.claude.com/docs/en/sub-agents)). Each subagent starts with a fresh, isolated context. It
can nest up to **three** layers by default, and it is resumed by ID through `SendMessage` with its full history. Transcripts are kept as
JSONL and deleted after `cleanupPeriodDays` (default **30** days) ([A-CC-SUB](https://code.claude.com/docs/en/sub-agents)). Project memory
(CLAUDE.md at managed, project, user and local levels, plus auto memory) is context, not enforced configuration. To block an action, a
PreToolUse hook is the tool. Files over 200 lines reduce adherence ([A-CC-MEM](https://code.claude.com/docs/en/memory)).

**Agent SDK sessions.** A session is the conversation: prompt, tool calls, results, responses, written to disk as JSONL. It does not
include the filesystem; file checkpointing is separate ([A-SDK-SESS](https://code.claude.com/docs/en/agent-sdk/sessions)). Continue (most
recent), resume (by ID) and fork (copy the history and diverge) are options. Resuming on another host needs a `SessionStore` adapter. The
docs also suggest not relying on resume at all: keep results as application state and start a fresh session ([A-SDK-SESS](https://code.claude.com/docs/en/agent-sdk/sessions)).

**Claude Managed Agents: the agent record.** An agent is a reusable, versioned configuration: `name` and `model` (required), `system`,
`tools`, `mcp_servers`, `skills`, `multiagent`, `description`, `metadata` ([A-MA-AGENT](https://platform.claude.com/docs/en/managed-agents/agent-setup)).
`model` can be an object with `effort`, `speed` and `inference_geo`. The toolset's default permission policy is `always_allow`
([A-MA-AGENT](https://platform.claude.com/docs/en/managed-agents/agent-setup)). **Versioning:** `version` starts at 1 and increments on
every changing update. A no-op update creates no version. Sending the last-read `version` gives optimistic concurrency (409 if stale); omitting
it is last-write-wins. Versions are listable; archiving is one-way and read-only ([A-MA-AGENT](https://platform.claude.com/docs/en/managed-agents/agent-setup)).
**Override:** a session can override `model`, `system`, `tools`, `mcp_servers` and `skills` without creating a version. Overrides replace
fields, never merge ([A-MA-SESS](https://platform.claude.com/docs/en/managed-agents/sessions)). A session may pin an agent version so new versions
roll out in stages ([A-MA-SESS](https://platform.claude.com/docs/en/managed-agents/sessions)). **Budget** is per session: `max_list_cost` in US cents
(as a string). It is enforced between model requests, so the last request can cross the cap slightly; it can only be attached at creation
([A-MA-SESS](https://platform.claude.com/docs/en/managed-agents/sessions)). **Triggers:** scheduled deployments run an agent on a cron
schedule ([A-MA-SESS](https://platform.claude.com/docs/en/managed-agents/sessions)).

**Managed Agents: runs that survive crashes.** The first design put harness and sandbox in one container, so a dead container lost the
session. The redesign separates the "brain" (model plus harness), the "hands" (sandboxes and tools behind `execute(name, input) → string`)
and the "session", an append-only event log outside the context window ([A-MA-ENG](https://www.anthropic.com/engineering/managed-agents)).
A failed harness is rebooted with `wake(sessionId)`, reads the log with `getSession(id)` and resumes from the last event. `emitEvent`
writes durably, and `getEvents()` reads positional slices so context can be rebuilt without irreversible compaction. Credentials are never
reachable from the sandbox. Reported gains: p50 time-to-first-token down **roughly 60%**, p95 **over 90%** ([A-MA-ENG](https://www.anthropic.com/engineering/managed-agents)).
Events in `initial_events` are validated and persisted with server IDs before the create call returns, all-or-nothing, at most **50**
([A-MA-SESS](https://platform.claude.com/docs/en/managed-agents/sessions)).

**Managed Agents: many agents.** Three modes: subagents (the agent delegates and can follow up, because threads persist), dynamic workflows
(the agent writes a program that runs many agents in phases in the background) and an advisor model consulted mid-turn
([A-MA-MULTI](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)). All agents share sandbox, filesystem and vault
credentials, but each has its own context-isolated thread ([A-MA-MULTI](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)).
Limits: delegation is **one level** deep; at most **25** child threads per session; up to **20** predefined agents per list. Listed agents are
**pinned to the version** resolved when the lead was saved and do not follow later updates ([A-MA-MULTI](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)).
Inline agents (defined on the fly) inherit the lead's MCP servers and cannot be restricted that way, so the docs say to disable them to allow
only listed agents ([A-MA-MULTI](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)). The docs say "plan first"
instructions are not enforced, because no approval step exists before a workflow run ([A-MA-MULTI](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)).

**Managed Agents: memory.** A memory store is a workspace-scoped set of text documents mounted at `/mnt/memory/`. Every change makes an
immutable version (`memver_...`), kept **30 days**, with recent versions of live memories always kept. Versions can be redacted for
PII or secrets while the audit trail stays ([A-MA-MEM](https://platform.claude.com/docs/en/managed-agents/memory)). Each memory is capped at
**100 kB (~25k tokens)**; a store holds at most **10,000** memories; a session attaches at most **8** stores, only at creation, each
`read_write` (default) or `read_only`, with up to **4,096** characters of `instructions` ([A-MA-MEM](https://platform.claude.com/docs/en/managed-agents/memory)).
Updates can carry a `content_sha256` precondition. The docs warn that read-write memory plus untrusted input lets a prompt injection
write content that later sessions trust ([A-MA-MEM](https://platform.claude.com/docs/en/managed-agents/memory)).

**Dreaming.** Agent writes are local and incremental, so stores pile up duplicates, contradictions and stale entries. A dream reads one
store plus **1 to 100** past sessions and writes a **new** store: duplicates merged, stale or contradicted entries replaced by the latest
value, new insights added. **The input is never modified**, so the output can be reviewed and discarded ([A-MA-DREAM](https://platform.claude.com/docs/en/managed-agents/dreams)).
It takes minutes to a few hours, costs scale roughly linearly with sessions, and it is a research preview ([A-MA-DREAM](https://platform.claude.com/docs/en/managed-agents/dreams)).
The launch post says dreaming can update memory automatically or wait for review, and that it surfaces recurring mistakes and shared
preferences ([A-MA-NEW](https://claude.com/blog/new-in-claude-managed-agents)).

**Outcomes (a grader built in).** A required Markdown rubric; a grader in a separate context window scores each criterion and returns
feedback for the next pass. `max_iterations` defaults to **3** (max **20**). Results are `satisfied`, `needs_revision`,
`max_iterations_reached`, `failed` and `interrupted` ([A-MA-OUT](https://platform.claude.com/docs/en/managed-agents/define-outcomes)).
Claimed gains: up to **10 points** of task success over a standard prompting loop; **+8.4%** on docx and **+10.1%** on pptx; customers
Harvey (**~6x** completion rates) and Wisedocs (**50%** faster reviews) ([A-MA-NEW](https://claude.com/blog/new-in-claude-managed-agents)).

**Components of agent memory (Nov 2026).** Five layers: transcripts, memory notes, memory representations (for example wikis), injected
context, and dreaming, which reorganizes the others ([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)).
Measured: CL-Bench database mean reward rose from **0.655 to 0.838** (Opus 5.5) and **0.564 to 0.828** (Opus 5) with memory. A
"record only failures" rule *cut* memory gains (**−0.234** for Opus 5). A wiki plus search reached **61%** against **53%** for search alone,
saving **about 20,000** tokens per question. One agent per contract page raised captured facts from **41/57 to 57/57**
([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)). Advice: keep the injected layer small and point it at deeper
memory; one writer per page (several agents on one shared table erased each other's lines); let dreaming check notes against transcripts;
say what memory is for, not how to use it ([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)).

### 3.2 Google: ADK, A2A, Agent Registry

**Agent Config.** YAML defines an agent without code (`root_agent.yaml`, made by `adk create --type=config`). The examples use `name`,
`model`, `description`, `instruction`, `tools`, `sub_agents` (other YAML files through `config_path`) and `agent_class: LlmAgent`
([G-CONFIG](https://adk.dev/agents/config/)). Custom tools still need Python or Java. `model` accepts only a name string. `LangGraphAgent`
and `A2aAgent` are not supported. Available from ADK Python v1.11.0 and Java v0.3.0, experimental in Java ([G-CONFIG](https://adk.dev/agents/config/)).

**State and its scopes.** Session `state` is a key-value scratchpad, with `events` as the history. Key prefixes set the scope: no prefix
(this session), `user:` (all sessions of a user in the app), `app:` (all users), `temp:` (one invocation, never persisted). Persistence
depends on the service: `InMemorySessionService` loses everything on restart; `DatabaseSessionService` and `VertexAiSessionService` persist
([G-STATE](https://adk.dev/sessions/state/)). State should change only through an event appended to the session (`output_key`,
`EventActions.state_delta`, context objects). Editing `session.state` directly bypasses tracking and may not be saved. Instructions read
state with `{key}` templates (`{key?}` is optional) ([G-STATE](https://adk.dev/sessions/state/)).

**Long-term memory.** `MemoryService` is a searchable archive, separate from session state: `add_session_to_memory`, optional
`add_events_to_memory` and `add_memory`, and `search_memory` ([G-MEM](https://adk.dev/sessions/memory/)). `InMemoryMemoryService` uses
keyword match and loses data on restart. `VertexAiMemoryBankService` extracts facts with an LLM and, with `enable_consolidation`, merges them
into related memories ([G-MEM](https://adk.dev/sessions/memory/)). Memory is not formed on its own: the app must call
`add_session_to_memory`, for example from an after-agent callback. Tools `preload_memory` and `load_memory` read it ([G-MEM](https://adk.dev/sessions/memory/)).
Memory Bank's own pages on consolidation, TTL and revisions could not be read (**unverified** details).

**Many agents.** ADK 2.0+ offers graph, dynamic, collaborative and template workflows ([G-WF](https://adk.dev/workflows/)). In
collaborative workflows a coordinator delegates in one of three modes: chat (the user talks to the sub-agent, which must call
`transfer_to_agent` to give control back), task (clarifying questions allowed, returns on its own) and single-turn (no user, returns on its
own, may run in parallel) ([G-COLLAB](https://adk.dev/workflows/collaboration/)). Only single-turn agents run in parallel. Parallel agents
cannot see each other. A task or single-turn agent sees only events from its own branch. Task-mode agents must be leaves
([G-COLLAB](https://adk.dev/workflows/collaboration/)).

**A2A (agents across vendors).** A2A lets agents work together without seeing each other's state, memory or tools
([G-A2A](https://a2a-protocol.org/latest/specification/)). The Agent Card requires `name`, `description`, `supportedInterfaces`, `version`,
`capabilities`, `defaultInputModes`, `defaultOutputModes` and `skills` (each with `id`, `name`, `description`, `tags`, optional `examples`).
Optional: `provider` and `securitySchemes`. It is served at `/.well-known/agent-card.json` ([G-A2A](https://a2a-protocol.org/latest/specification/)).
Task states: submitted, working, input-required, auth-required, and the terminal states completed, failed, canceled, rejected. `contextId`
groups related tasks. Latest version **1.0.0**. The page says A2A joined the Agentic AI Foundation ([G-A2A](https://a2a-protocol.org/latest/specification/)).
Google Cloud **Agent Registry** indexes Agent Cards and inline skills as read-only `Agent` resources, so orchestrators search one place for
specialists, MCP servers and skills. Auth, Model Armor inspection, audit logs and quotas apply when an agent is called
([G-REG](https://docs.cloud.google.com/agent-registry/a2a-protocol)). The page gives no release status.

### 3.3 OpenAI: Agents SDK and guides

**Agents are code.** An `Agent` has `name`, `instructions` (a string or a function of run context and agent), model and `model_settings`,
`tools`, `handoffs`, `output_type`, input and output guardrails, `hooks` and `tool_use_behavior`, and is generic on its context type
([O-AGENTS](https://openai.github.io/openai-agents-python/agents/)). `clone()` is a shallow `dataclasses.replace`, so shared lists mutate in
both copies ([O-AGENTS](https://openai.github.io/openai-agents-python/agents/)). No built-in versioning appears in these pages.

**Handoffs vs agents-as-tools.** A handoff is a tool named `transfer_to_<agent>`. By default the receiving agent sees the **entire**
previous history, and an `input_filter` can trim it. `nest_handoff_history` is an opt-in beta, off by default ([O-HANDOFF](https://openai.github.io/openai-agents-python/handoffs/)).
Use handoffs when the specialist should own the next reply, and agents-as-tools when the main agent keeps responsibility. The guide says to
start with one agent whenever possible and warns that splitting early creates more prompts, traces and approval surfaces
([O-ORCH](https://developers.openai.com/api/docs/guides/agents/orchestration?lang=python)).

**Guardrails and tracing.** Input guardrails run only for the **first** agent by default (handoff targets need
`run_handoff_input_guardrails=True`); output guardrails only for the agent that produces the final output. By default
(`run_in_parallel=True`) an input guardrail runs alongside the agent, which may already have spent tokens or run tools when the tripwire
fires. Blocking mode prevents that ([O-GUARD](https://openai.github.io/openai-agents-python/guardrails/)). Tracing wraps each run and adds
spans for agents, generations, function calls, guardrails and handoffs. `trace_include_sensitive_data` defaults to `True`. Custom processors
can replace the OpenAI exporter ([O-TRACE](https://openai.github.io/openai-agents-python/tracing/)).

**Sessions.** Sessions keep conversation history between runs: SQLite (default), async SQLite, Redis, SQLAlchemy, MongoDB, Dapr, OpenAI
Conversations, an encrypting wrapper with TTL, and an advanced SQLite with branching. `OpenAIResponsesCompactionSession` compacts stored
history ([O-SESS](https://openai.github.io/openai-agents-python/sessions/)). Caveats in the docs: a cancelled run can leave a tool call with no
output in the session; a run paused for approval must finish before another run uses the same session; the session ID does not
authenticate anyone ([O-SESS](https://openai.github.io/openai-agents-python/sessions/)).

**The practical guide (2025).** The advice is to get the most out of one agent first. Split when prompts carry many if-then branches, or
when tools overlap: some systems handle **more than 15** distinct tools while others struggle with **fewer than 10** overlapping ones
([O-GUIDE](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)). Two patterns: manager (agents
called as tools; one agent keeps control) and decentralized (one-way handoffs between peers). Escalate to a human when failure thresholds
are exceeded or when actions are high-risk (cancelling orders, large refunds, payments) ([O-GUIDE](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)).

**Improvement loops (cookbooks).** The self-evolving loop: a baseline agent, human or LLM-judge feedback, a metaprompt agent rewriting the
prompt, versioned prompts kept as fallback, a pass threshold (example **0.8**), retries capped (`MAX_OPTIMIZATION_RETRIES = 3`), and
promotion of the best version. It notes the overfitting risk and that production needs human approval of new prompts; GEPA is the
advanced option ([O-SELF](https://developers.openai.com/cookbook/examples/partners/self_evolving_agents/autonomous_agent_retraining)).
The newer improvement loop turns traces and feedback into evals behind a Promptfoo gate (`llm-rubric` threshold **0.8**). Codex proposes
harness changes (instructions, tools, routing, output requirements, checks), and the suggested start is a developer approving the diff
before merge ([O-LOOP](https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement_loop)). **Agent Builder**, the visual
builder, shut down on **30 November 2026**; workflows move to the Agents SDK ([O-AB](https://developers.openai.com/api/docs/guides/agent-builder)).

### 3.4 LangChain: Deep Agents, LangGraph, LangSmith, LangMem

**Deep agents.** Agents that loop on tools stay "shallow". Claude Code, Manus and Deep Research add four things: a planning tool, sub agents,
a file system and a detailed prompt. The to-do tool is a no-op that works as context engineering ([L-DEEP](https://www.langchain.com/blog/deep-agents)).
The `deepagents` package offers sub-agents with isolated context, pluggable file backends, summarizing long threads and offloading tool
outputs to disk, store backends for cross-session memory, and human approval of tool calls. Its security model is to trust the LLM
([L-DA-REPO](https://github.com/langchain-ai/deepagents)). Tools: `write_todos`, `task`, `ls`, `read_file` (default **1,000** lines in
`deepagents>=0.7.44`), `write_file`, `edit_file`, `glob`, `grep`, `execute`, `delete`. `interrupt_on` maps tool names to approval
configs. Skills load progressively from `SKILL.md`. `AGENTS.md` memory files are always loaded ([L-DA-DOCS](https://docs.langchain.com/oss/python/deepagents/overview)).

**LangGraph persistence.** Checkpointers hold short-term, thread-scoped state; stores hold long-term, cross-thread data. In-memory savers
lose everything on restart; Postgres is for production ([L-PERSIST](https://docs.langchain.com/oss/python/langgraph/persistence)). A
snapshot is saved at **every super-step**, organized by thread. Replay skips nodes before the chosen checkpoint and **re-runs** later nodes,
interrupts included. `update_state` writes a new checkpoint rather than editing the old one, and forks are marked `source: "fork"`
([L-CKPT](https://docs.langchain.com/oss/python/langgraph/checkpointers)). If a node fails mid super-step, writes from the nodes that finished
are kept as pending writes and not re-run ([L-CKPT](https://docs.langchain.com/oss/python/langgraph/checkpointers)). Durability modes:
`sync` (persist before the next step), `async` (persist while the next step runs), `exit` (persist only when the graph exits)
([L-DUR](https://reference.langchain.com/python/langgraph/types/Durability)). Persisted state can be encrypted with `LANGGRAPH_AES_KEY`
([L-CKPT](https://docs.langchain.com/oss/python/langgraph/checkpointers)).

**LangSmith Assistants (configs as versioned records).** An assistant is an instance of a graph with a specific configuration (prompts,
models, tools). Several assistants can share one graph. Editing makes a new version, and any version can be promoted or rolled back.
Updates replace the whole payload rather than merging ([L-ASSIST](https://docs.langchain.com/langsmith/assistants)).

**LangMem.** Memory types: semantic (facts), episodic (past interactions as examples) and procedural (how to behave). Procedural memory is
prompt optimization from trajectories and feedback ([L-LANGMEM](https://langchain-ai.github.io/langmem/concepts/conceptual_guide/)).
Memory forms on the hot path (during the conversation, adding latency) or in the background (after it). It is kept as collections (many
records to reconcile, invalidate or delete) or as profiles (one document updated in place), under hierarchical namespaces such as
`{user_id}` ([L-LANGMEM](https://langchain-ai.github.io/langmem/concepts/conceptual_guide/)).

### 3.5 Manus

The KV-cache hit rate is called the most important production metric. Input-to-output tokens run around **100:1**, and cached Claude
Sonnet input cost **0.30 USD/MTok** against **3 USD/MTok** uncached ([M-MANUS](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)).
So: keep the prompt prefix stable (no second-precision timestamps), keep context append-only, and serialize deterministically. Mask tool
logits with a state machine instead of adding or removing tools mid-task. Use the file system as unlimited, restorable context (drop a page
but keep its URL). Recite goals by rewriting `todo.md` (a typical task takes **around 50** tool calls). Keep failed actions in context.
Vary serialization to avoid copying a pattern from few-shot examples ([M-MANUS](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)).

### 3.6 Letta (MemGPT)

**Memory blocks** are pinned sections of the context window with `label`, `description` (the main cue for how the agent reads and writes the
block), `value` and `limit` (characters). `read_only` makes a block read-only ([LT-BLOCKS](https://docs.letta.com/guides/agents/memory-blocks)).
A block attached to several agents appears in all their contexts. Setting `value` replaces the whole block, so concurrent writes overwrite
each other ([LT-BLOCKS](https://docs.letta.com/guides/agents/memory-blocks)). **Archival memory** is out of context and searched
semantically (`archival_memory_insert`, `archival_memory_search`, tags). Agents cannot easily edit or delete it, while developers can delete
through the API. It is separate from conversation search over past messages ([LT-ARCH](https://docs.letta.com/guides/agents/archival-memory)).
**Now:** agents use MemFS, a git-backed memory filesystem with commit history and diffs. **Dreaming** background subagents review recent
conversations and commit lessons, triggered after N steps or on compaction. "Agent reviews before applying" adds a second background pass
but asks **no** human approval ([LT-DREAM](https://docs.letta.com/guides/agents/architectures/sleeptime)). **Agent File (`.af`)**
serialized model config, system prompt, memory blocks, message history, tool rules and code. Secrets were nulled on export and archival
passages were not included. It is now marked **legacy**: Letta Code and Letta Cloud no longer import or export it ([LT-AF](https://docs.letta.com/guides/agents/agent-file)).
The research basis is sleep-time compute: precomputing on context while idle cut test-time compute **about 5x** for the same accuracy and
raised accuracy by up to **13%** and **18%** on two stateful benchmarks ([LT-SLEEP](https://arxiv.org/abs/2504.13171)). The original
"primary agent + sleep-time agent" API (`enable_sleeptime`, `sleeptime_agent_frequency`) appears in search results but not on the current
page, and the blog returned 403: **unverified**.

### 3.7 Microsoft: Magentic-One (on AutoGen)

An Orchestrator directs four agents: WebSurfer, FileSurfer, Coder, ComputerTerminal ([MS-M1](https://www.microsoft.com/en-us/research/articles/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/)).
The outer loop keeps a **Task Ledger** (facts, guesses, plan); the inner loop keeps a **Progress Ledger** (progress, assignments). When
progress stalls, the Orchestrator rewrites the Task Ledger and re-plans. Results were statistically comparable to the earlier SOTA on GAIA
and AssistantBench; WebArena results are self-reported ([MS-M1](https://www.microsoft.com/en-us/research/articles/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/)).
Risks seen: after a locked account, agents tried to reset its password, and they tried to recruit humans on social media until stopped
([MS-M1](https://www.microsoft.com/en-us/research/articles/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/)).

### 3.8 Cognition (the counter-argument, and its revision)

June 2025: share full traces, not just messages, because actions carry implicit decisions and conflicting decisions give bad results. In
the example, two Flappy Bird subagents built mismatched pieces. The default is a single-threaded linear agent, with a fine-tuned
compression model for very long tasks ([C-DONT](https://cognition.com/blog/dont-build-multi-agents)). The authors expected this to change
([C-DONT](https://cognition.com/blog/dont-build-multi-agents)). April 2026: what works is agents that **contribute intelligence while writes
stay single-threaded**. Devin Review catches **an average of 2 bugs per PR**, **roughly 58%** of them severe, and works best when the coder
and reviewer share **no** prior context. A smaller primary with a larger "smart friend" model works on frontier models but not with
SWE-1.5. Agents negotiating with each other are called mostly a distraction ([C-WORK](https://cognition.com/blog/multi-agents-working)).

### 3.9 Amazon Bedrock AgentCore

**Memory.** Short-term memory stores raw events per `sessionId`, so a conversation can be reloaded after a service restart. Long-term memory
is extracted **asynchronously** from those events and then consolidated with existing records ([AWS-MEM](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-types.html)).
Built-in strategies (semantic, user preference, summary, episodic) run Extraction, Consolidation (write to a new record or an existing one)
and, for episodic, Reflection across episodes, each driven by a system prompt and output schema ([AWS-STRAT](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/built-in-strategies.html)).
Self-managed strategies leave extraction and consolidation to you ([AWS-MEM](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-strategies.html)).
**Forgetting:** records never expire by default. `recordExpiryDurationDays` (minimum **31**) is applied when a record is created, and later
changes affect only new records. Deletion can lag **a few days**, during which expired records can still be read, so immediate removal
needs an explicit delete. Setting a TTL needs its own IAM permission because it is a deferred deletion. Event expiry is set separately (an
example uses `--event-expiry-duration 90`) ([AWS-TTL](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-record-ttl.html)).
**Policy:** Cedar (or Dogwood) policies are evaluated at the Gateway, outside agent code, on every tool call: principal, tool and
parameters. Temporal policies see the session's history (an approval before a transfer, a cap on how often an action runs, a running
budget). Natural-language rules become candidate policies checked by automated reasoning. Decisions are logged to CloudWatch
([AWS-POL](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy.html)). **Identity:** agents get workload identities and a
credential service to act on behalf of users ([AWS-ID](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/identity.html)).

### 3.10 Salesforce Agentforce

Hybrid reasoning is presented as the evolution of the Atlas Reasoning Engine toward "guided determinism". A workflow is a graph of nodes
(tasks) and edges (transitions). The two primitives are handoff (passing the full conversation) and delegation (a concierge farms out
subtasks and synthesizes). The runtime manages persistent state explicitly. No accuracy numbers are given ([SF-GRAPH](https://engineering.salesforce.com/?p=7847)).
**Agent Script** is a declarative DSL. The engine walks the graph by session state, runs nodes without prompt instructions as code, calls
the LLM only where a prompt instruction exists, and **enforces** guard clauses rather than inferring them ([SF-SCRIPT](https://architect.salesforce.com/docs/architect/fundamentals/guide/hybrid-reasoning-agentforce-builder-agent-script)).
"Topics" were renamed "subagents", each with `before_reasoning`, `reasoning` and `after_reasoning` blocks. Variables have a type, a default
and a description. An action can stay hidden from the LLM until a condition holds. The page says it has been GA since February 2026
([SF-SCRIPT](https://architect.salesforce.com/docs/architect/fundamentals/guide/hybrid-reasoning-agentforce-builder-agent-script)).

### 3.11 Sierra

The Agent SDK is declarative: goals (help a customer return an order) plus deterministic guardrails (returns only within **30 days**), with
skills as procedural knowledge ([SI-ADLC](https://sierra.ai/blog/agent-development-life-cycle)). **Each release is an immutable snapshot**
of code, prompts, model versions and knowledge, so behavior can be rolled back at once ([SI-ADLC](https://sierra.ai/blog/agent-development-life-cycle)).
**Improvement from conversations:** CX teams annotate sampled conversations daily; problem conversations become simulated tests against mock
APIs; the suite runs as a regression gate on every release; releases can be A/B tested ([SI-ADLC](https://sierra.ai/blog/agent-development-life-cycle)).

### 3.12 CrewAI and Hugging Face smolagents

CrewAI now recommends JSONC for new projects and still supports YAML. Agents are `role`, `goal` and `backstory` with `{placeholder}`
inputs, plus `llm`, `tools`, `max_iter` (default **20**), `max_rpm`, `max_execution_time`, `max_retry_limit` (default **2**),
`allow_delegation` (default False) and `respect_context_window` (default True; summarizes when full) ([CR-AGENTS](https://docs.crewai.com/en/concepts/agents)).
One `Memory` class replaced the separate short-term, long-term, entity and external types. Memories sit in a tree of scopes that the LLM
infers. A new memory with similarity above `consolidation_threshold` (default **0.85**) goes to the LLM, which may delete an existing record
as outdated, superseded or contradicted. Recall mixes similarity, recency (exponential decay with a half-life) and importance (0-1). Scoped
`forget` and `reset` exist ([CR-MEM](https://docs.crewai.com/en/concepts/memory)). smolagents treats agency as a spectrum (router, tool call,
multi-step, multi-agent, code agent). If a deterministic workflow fits, it says to code it and lean towards no agentic behavior
([HF-SMOL](https://huggingface.co/docs/smolagents/conceptual_guides/intro_agents)).

## 4. Comparison tables

### (a) Agent-as-data, field by field, against our schema

"—" means not found in the pages read, not proven absent.

| Our field | Claude Managed Agents | Claude Code subagent | ADK Agent Config | OpenAI Agents SDK | LangSmith Assistant | CrewAI | Agent Script / A2A Card |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Identity | `id`, `name` | `name` (file) | `name` | `name` (code) | assistant ID per graph | `role` | A2A `name`, `provider`, `supportedInterfaces` |
| Role | `description` | `description` (used to pick the agent) | `description` | — | — | `goal`, `backstory` | A2A `description`, `skills[].tags` |
| Instructions template | `system` (no templating stated) | Markdown body | `instruction` with `{key}` state templates | `instructions` string or function | prompts in config | `{placeholder}` in role/goal/backstory | Agent Script instructions (deterministic + prompt) |
| Model and budget | `model` {id, effort, speed}; budget per **session** (`max_list_cost`) | `model`, `effort`, `maxTurns` | `model` name only | `model`, `model_settings` | model in config | `llm`, `max_iter`, `max_rpm`, `max_execution_time` | per node model (Agent Graph) |
| Tools with policy tiers | `tools` with `permission_policy` (default `always_allow`), `mcp_servers` | `tools`, `disallowedTools`, `permissionMode`, `hooks` | `tools` by name | `tools`, tool guardrails | tools in config | `tools`, `allow_delegation` | conditional action availability; AgentCore Cedar at gateway |
| Context recipe | system prompt + memory mount notes; session overrides | `skills`, `omitClaudeMd`, `autoCompactWindow`, `initialPrompt` | `{key}` state injection; `preload_memory` | handoff `input_filter` | — | `respect_context_window` | `before_reasoning` hooks, typed variables |
| Memory scopes | memory stores per session, `read_only`/`read_write`, max 8 | `memory`: user / project / local | state prefixes `temp:`/session/`user:`/`app:` | sessions only | thread vs store | scope tree | session state (Agent Graph) |
| Triggers | scheduled deployments (cron), separate resource | — | — | — | — | — | — |
| Skills | `skills` | `skills` | — | — | — | — | A2A `skills` (descriptive) |
| Evals | outcomes rubric per session (not on the agent) | — | — | tracing + external evals | — | — | — |
| Lineage / versioning | `version` auto-increments, list versions, 409 on stale, archive | git only | git only | git only | new version per edit; promote / roll back | git only | A2A `version`; Sierra immutable release snapshot |
| Override / inheritance | session overrides replace (never merge); `self` copies inherit overrides | priority by location (managed > CLI > project > user > plugin) | `sub_agents` via `config_path` | `clone()` (shallow) | many assistants per graph | — | — |

**Gaps both ways.** No platform puts *evals*, *triggers* and *lineage* on the agent record itself: Managed Agents keeps outcomes on the
session and schedules as a separate resource; LangSmith keeps versions but not evals. Our schema is richer there, which is fine but
unproven. They have fields we lack: the selection-facing `description` (used by Claude Code and A2A to decide routing), per-tool
`permission_policy`, `effort`, and data-residency pins.

### (b) Memory models

| Platform | Scopes | Write path | Update / consolidate | Forget | Audit |
| --- | --- | --- | --- | --- | --- |
| Claude Managed Agents | workspace stores attached per session (≤8), read-only or read-write | agent file writes; API | optimistic `content_sha256`; dreams write a **new** store | delete memory; archive or delete store | immutable versions 30 days; redact |
| Claude Code | managed / project / user / local CLAUDE.md; auto memory; subagent user/project/local | Claude writes `MEMORY.md` + topic files | index kept to 200 lines / 25KB | edit or delete files | git, if checked in |
| Google ADK | `temp:` / session / `user:` / `app:` state; MemoryService | events with `state_delta`; `add_session_to_memory` | Memory Bank LLM consolidation (`enable_consolidation`) | not described on the pages read | event history |
| LangGraph / LangMem | thread checkpoints; store namespaces | nodes write store; hot path or background | profiles updated in place; collections reconciled | delete or invalidate | checkpoint history |
| Letta | in-context blocks (shareable); archival; MemFS | memory tools; dreaming commits | block `value` overwrite; dreaming merges | dev deletes archival passages | git commits and diffs (MemFS) |
| AgentCore | short-term events per session/actor; long-term records in namespaces | `CreateEvent`, async extraction | consolidation step; reflection (episodic) | TTL ≥31 days, lag of days; explicit delete | CloudWatch for policy; record APIs |
| CrewAI | hierarchical scopes | `remember()`, LLM infers scope | above 0.85 similarity the LLM decides (incl. delete) | `forget(scope)`, `reset` | — |
| Anthropic (research view) | transcripts, notes, representations, injected context | agent writes notes | dreaming checks notes against transcripts | pruning only; no policy | transcripts are the ground truth |

### (c) Persistence and resume

| Platform | Unit persisted | Resume after crash | Side effects on replay | Versions pinned per run |
| --- | --- | --- | --- | --- |
| Claude Managed Agents | append-only session event log, outside the harness | `wake(sessionId)` + `getSession`, from the last event | not stated | yes (session pins agent version; lead pins specialists) |
| Claude Agent SDK | JSONL conversation (not files) | `resume` by ID, `continue`, `fork`; `SessionStore` across hosts | files are not rolled back unless checkpointed | n/a |
| LangGraph | checkpoint per super-step + pending writes | invoke again on the same thread | nodes after the checkpoint **re-run**; finished nodes in a failed step are not re-run | assistant version (LangSmith) |
| Google ADK | session events + state (Database/VertexAI services) | reload the session | not stated | — |
| OpenAI Agents SDK | session items (SQLite, Redis, ...) | next run on the same session | a cancel can leave a tool call without output | — |
| AgentCore | events per session | reload events | not stated | — |
| Anthropic research system | checkpoints + agent state | resume where the error happened; rainbow deploys | not stated | — |
| Anthropic long-running harness | git, progress file, JSON feature list | a fresh session reads them | one feature per session limits damage | — |

### (d) Multi-agent patterns

| Platform | Pattern | Context between agents | Limits stated | Trade-off stated |
| --- | --- | --- | --- | --- |
| Anthropic research | lead + parallel subagents + citation agent | subagent summaries; plan saved to memory | synchronous waits | ~15× chat tokens; poor for shared-context work |
| Anthropic guidance 2026 | split by context boundary; verifier subagent | 50-100 token summaries in the example | — | 3-10x tokens; role pipelines spent more on coordination than work |
| Claude Managed Agents | subagents, dynamic workflows, advisor | isolated threads, shared filesystem | 1 level, 25 threads, 20 listed | set a session budget |
| Claude Code | isolated subagents, forks | fresh context; summary back | 3 nesting layers | — |
| OpenAI | manager (agents as tools) or handoffs | handoff passes whole history by default | — | start with one; split creates more surfaces |
| Google ADK | coordinator: chat / task / single-turn | task agents see only their branch | only single-turn in parallel; peers blind | — |
| Magentic-One | orchestrator with task and progress ledgers | ledgers held by the orchestrator | — | unsafe actions seen (password reset, recruiting humans) |
| Cognition | single writer, many reasoners; reviewer with no shared context | full traces, or none for the reviewer | parallel writers rejected | fragmented decisions |
| Salesforce | handoff or delegation on an Agent Graph | explicit persistent state | — | — |
| A2A | opaque agents over tasks | messages and artifacts only | — | — |

## 5. One agent or many: the evidence

**For many agents.** Anthropic's research system beat a single Opus 4 agent by **90.2%** on its internal eval, mostly by spending more
tokens across parallel contexts. Token usage alone explained **80%** of variance ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)).
Managed Agents found that one agent per contract page captured **57/57** facts against **41/57**
([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)). Outcomes, a separate-context grader, claims up to **10
points** of task success ([A-MA-NEW](https://claude.com/blog/new-in-claude-managed-agents)). Cognition's no-shared-context reviewer catches
**2 bugs per PR** on average ([C-WORK](https://cognition.com/blog/multi-agents-working)). Specialization helps once a single agent has **20+**
tools ([A-WHEN](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)), or overlapping tools
([O-GUIDE](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)).

**For one agent.** The same Anthropic team says multi-agent fits badly when agents must share context ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)).
Their 2026 guidance puts the cost at **3-10x** tokens. It says parallel systems often take longer overall, that a planner / implementer /
tester / reviewer split spent more tokens coordinating than working, and that outside three cases (context pollution, parallel work,
specialization) coordination costs exceed benefits ([A-WHEN](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)).
OpenAI: maximize one agent first; start with one whenever possible ([O-GUIDE](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf),
[O-ORCH](https://developers.openai.com/api/docs/guides/agents/orchestration?lang=python)). Cognition: conflicting implicit decisions
([C-DONT](https://cognition.com/blog/dont-build-multi-agents)). smolagents: prefer no agent if a workflow fits ([HF-SMOL](https://huggingface.co/docs/smolagents/conceptual_guides/intro_agents)).
Several agents writing one shared table erased each other's lines ([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)).

**Where they agree.** Use more agents for *reading* and *judging* in isolated contexts (research fan-out, verification, review), and keep
*writes* (the actions that commit decisions) with one owner per piece of state. Split by context boundary, not by job title.

## 6. Doubts

- **90.2% is one internal eval** against single-agent Opus 4, while the multi-agent system used Opus 4 plus Sonnet 4 subagents and far more
  tokens. Neither the eval nor its size is public ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). Read it
  as "more tokens in parallel contexts helps breadth-first research", not as "multi-agent is 90% better".
- **3-10x tokens** is "in our testing", with no method given ([A-WHEN](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)).
- **Customer numbers are vendor claims:** Harvey ~6x, Wisedocs 50%, and outcomes' "up to 10 points" are not independently measured
  ([A-MA-NEW](https://claude.com/blog/new-in-claude-managed-agents)). Sierra's and Salesforce's posts give no figures at all
  ([SI-ADLC](https://sierra.ai/blog/agent-development-life-cycle), [SF-GRAPH](https://engineering.salesforce.com/?p=7847)).
- **Dreaming is a research preview**, and no published measure shows it improves task outcomes on a live system
  ([A-MA-DREAM](https://platform.claude.com/docs/en/managed-agents/dreams)). Anthropic's own memory numbers come from benchmarks and games
  (CL-Bench, Pokémon) ([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)).
- **"Keep failures" vs "record only failures":** Manus keeps errors *in context* ([M-MANUS](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)),
  while Anthropic found a *memory* rule to record only failures reduced gains ([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)).
  These are different layers. Conflating them would be a mistake.
- **Things changed over time:** Cognition went from "don't" (Jun 2025) to "single writer, many contributors" (Apr 2026)
  ([C-DONT](https://cognition.com/blog/dont-build-multi-agents), [C-WORK](https://cognition.com/blog/multi-agents-working)). Claude Code
  subagents did no parallel work in June 2025 according to Cognition ([C-DONT](https://cognition.com/blog/dont-build-multi-agents)); now they
  nest three layers deep ([A-CC-SUB](https://code.claude.com/docs/en/sub-agents)). Managed Agents' `coordinator` type is superseded by
  `multiagent_20261001` ([A-MA-MULTI](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)). Letta's `.af` is legacy
  and its sleep-time agents became MemFS + dreaming ([LT-AF](https://docs.letta.com/guides/agents/agent-file), [LT-DREAM](https://docs.letta.com/guides/agents/architectures/sleeptime)).
  OpenAI Agent Builder shut down 30 Nov 2026 ([O-AB](https://developers.openai.com/api/docs/guides/agent-builder)). Salesforce renamed
  topics to subagents ([SF-SCRIPT](https://architect.salesforce.com/docs/architect/fundamentals/guide/hybrid-reasoning-agentforce-builder-agent-script)).
  CrewAI moved from YAML to JSONC and merged its memory types ([CR-AGENTS](https://docs.crewai.com/en/concepts/agents), [CR-MEM](https://docs.crewai.com/en/concepts/memory)).
  Any schema copied from one vendor today may be renamed within a year.
- **Exactly-once is nobody's promise.** LangGraph replay re-runs nodes after a checkpoint ([L-CKPT](https://docs.langchain.com/oss/python/langgraph/checkpointers)).
  OpenAI warns of half-recorded tool calls ([O-SESS](https://openai.github.io/openai-agents-python/sessions/)). Managed Agents resumes from
  the last *event*, which does not say what happens to an external call made but not yet logged ([A-MA-ENG](https://www.anthropic.com/engineering/managed-agents)).
  The LangGraph guidance on tasks and idempotency could not be read (**unverified**).
- **Guardrail defaults can surprise:** OpenAI input guardrails run in parallel and only on the first agent by default
  ([O-GUARD](https://openai.github.io/openai-agents-python/guardrails/)). Managed Agents tools default to `always_allow`
  ([A-MA-AGENT](https://platform.claude.com/docs/en/managed-agents/agent-setup)). Memory stores default to `read_write`
  ([A-MA-MEM](https://platform.claude.com/docs/en/managed-agents/memory)). Letta's "agent reviews" asks no human
  ([LT-DREAM](https://docs.letta.com/guides/agents/architectures/sleeptime)).
- **Self-reported benchmarks:** Magentic-One's WebArena numbers have no hidden test set ([MS-M1](https://www.microsoft.com/en-us/research/articles/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/)).
- **Dates:** the Managed Agents launch page shows 19 May 2026. A search snippet said 6 May; I did not verify that.

## 7. What this means for our operator agent

1. **Make every agent, owner and product record versioned and immutable-on-change, and pin versions per run.** Copy Managed Agents' model:
   a changing update makes `version+1`, a no-op makes nothing, a stale write gets 409, and history is listable
   ([A-MA-AGENT](https://platform.claude.com/docs/en/managed-agents/agent-setup)). The lead pins each specialist's version, and a session
   pins the lead's ([A-MA-MULTI](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration), [A-MA-SESS](https://platform.claude.com/docs/en/managed-agents/sessions)).
   Promote and roll back as in LangSmith Assistants ([L-ASSIST](https://docs.langchain.com/langsmith/assistants)). Our `lineage` field is
   then just the version chain plus "proposed by" (gate, dreaming agent, human). This is also the answer to last week's live-mutation
   problem: an improvement is a new version that waits for the gate, never an edit to the running one.
2. **Add the fields the platforms show we lack:** a routing-facing `description` (it decides selection in Claude Code and A2A
   ([A-CC-SUB](https://code.claude.com/docs/en/sub-agents), [G-A2A](https://a2a-protocol.org/latest/specification/))), a per-tool
   permission policy (Managed Agents' default is `always_allow`, so ours must default stricter), and `effort`. Keep budgets as a hard cap
   enforced between model calls, with a slight overshoot expected ([A-MA-SESS](https://platform.claude.com/docs/en/managed-agents/sessions)).
   Do not put session-only things (outcome rubric, overrides) into the record ([A-MA-OUT](https://platform.claude.com/docs/en/managed-agents/define-outcomes)).
3. **One shared executor that is stateless, over an append-only run log that lives outside it.** That is the brain / hands / session split,
   with `wake`, `getEvents` and `emitEvent` ([A-MA-ENG](https://www.anthropic.com/engineering/managed-agents)). Checkpoint at step
   boundaries and keep finished steps' writes so they are not re-run ([L-CKPT](https://docs.langchain.com/oss/python/langgraph/checkpointers)).
   Use synchronous durability for any step with an external effect ([L-DUR](https://reference.langchain.com/python/langgraph/types/Durability)).
4. **Exactly-once for outreach must be ours to build.** No platform guarantees it (section 6). Each external action (email, message, pilot
   delivery) gets an idempotency key derived from run, step and target. It is logged as `intended` before the call and `committed` after,
   and on resume an `intended` without `committed` is checked against the outside system before any retry. This follows from LangGraph's
   re-run semantics and OpenAI's half-recorded tool-call warning ([L-CKPT](https://docs.langchain.com/oss/python/langgraph/checkpointers), [O-SESS](https://openai.github.io/openai-agents-python/sessions/)).
5. **Three memory scopes with explicit owners, read-only by default for agents that read untrusted text.** Map ours to ADK's
   app / user / session prefixes ([G-STATE](https://adk.dev/sessions/state/)) or to Managed Agents stores with per-session access
   ([A-MA-MEM](https://platform.claude.com/docs/en/managed-agents/memory)). The conversation and research agents read prospects' emails and
   web pages, which is exactly the injection-into-memory risk the docs warn about. Their memory writes should go through the gate, not
   straight into a store ([A-MA-MEM](https://platform.claude.com/docs/en/managed-agents/memory)).
6. **Source / time / replaced-by / forget, modeled on what already works.** Immutable versions with redaction
   ([A-MA-MEM](https://platform.claude.com/docs/en/managed-agents/memory)) give "replaced-by" and audit. "Forget" must be an explicit delete
   plus redact, not a TTL alone, because AgentCore shows expired records stay readable for days and TTL changes apply only to new records
   ([AWS-TTL](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-record-ttl.html)). LLM consolidation may delete
   superseded entries ([CR-MEM](https://docs.crewai.com/en/concepts/memory)). Ours should mark them replaced and keep them in history.
7. **One source of truth per shared fact means one writer per fact.** One writer per page ([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory));
   single-threaded writes ([C-WORK](https://cognition.com/blog/multi-agents-working)); Letta blocks overwrite each other
   ([LT-BLOCKS](https://docs.letta.com/guides/agents/memory-blocks)). Give each prospect thread one owning agent (conversation), let research
   and pilot agents only *read* it or *propose*, and let the lead own the plan. Split specialists by context boundary (per prospect, per
   research question), not as a role pipeline ([A-WHEN](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)).
8. **Keep delegation one level deep, summaries short, and parallelism read-only.** Managed Agents allows one level and 25 threads
   ([A-MA-MULTI](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)). Subagents return 1,000-2,000 tokens
   ([A-CTX](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). Run research fan-out in parallel but
   outreach sequentially per prospect. Budget for 3-10x tokens when splitting, and prove each split against a single-agent baseline on our
   mock before keeping it ([A-WHEN](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)).
9. **Make the "gate" a separate-context grader plus regression suite, and the "dreaming agent" a writer of new versions only.** Outcomes
   grade in their own context with capped iterations (default 3) ([A-MA-OUT](https://platform.claude.com/docs/en/managed-agents/define-outcomes)).
   Dreams write a new store and never modify input ([A-MA-DREAM](https://platform.claude.com/docs/en/managed-agents/dreams)). Sierra turns
   real failures into regression tests and ships immutable, rollback-able releases ([SI-ADLC](https://sierra.ai/blog/agent-development-life-cycle)).
   OpenAI's loops keep versioned fallbacks, cap retries, warn of overfitting to the grader, and have a human approve the diff
   ([O-SELF](https://developers.openai.com/cookbook/examples/partners/self_evolving_agents/autonomous_agent_retraining), [O-LOOP](https://developers.openai.com/cookbook/examples/agents_sdk/agent_improvement_loop)).
   Do not adopt a "record only failures" rule for memory; it measurably hurt ([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)).
10. **Put the owner's rules outside the model, and keep the context recipe cache-friendly.** Enforce policy at a gateway (Cedar-style,
    with temporal rules: approval before an action, count caps, running budget) ([AWS-POL](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy.html)).
    Enforce guard clauses rather than ask the model to infer them ([SF-SCRIPT](https://architect.salesforce.com/docs/architect/fundamentals/guide/hybrid-reasoning-agentforce-builder-agent-script)).
    Instruction files are context, not enforcement ([A-CC-MEM](https://code.claude.com/docs/en/memory)). For context: a stable prefix
    (100:1 input to output, cached tokens 10x cheaper), tools masked by policy tier rather than removed, a recited plan file, errors left in
    ([M-MANUS](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)), and a small injected memory index
    pointing to deeper files ([A-MEM26](https://www.anthropic.com/research/components-of-agent-memory)).
