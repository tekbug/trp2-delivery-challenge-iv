# The inner loop: following a changing request, and understanding the environment

Read on 21 December 2026 from primary sources only (papers on arXiv, official docs, first-party engineering posts). Every number below
is taken from the source named next to it; where a source contradicts itself, both figures are given. Where a source could not be opened,
the claim is marked **unverified**.

Scope: how an agent keeps a customer's evolving request straight while it works (the fast inner loop), how it learns what its
environment is like, and how that knowledge is kept apart from, and passed into, the slow self-improvement loop. Prompt and memory
optimisers, self-modifying code, gate statistics, harness comparisons (Amp, Claude Code, Codex), platforms and prompt injection are
covered by other notes and left out here.

## In one paragraph

Changing the request mid-task is where LLM agents measurably fail, and newer models have not removed the failure: when the same task
arrives in pieces over several turns, 15 models lost 39% on average, mostly from unreliability rather than lack of skill [L25]; in 2026,
GPT 5.5, Gemini 3.1 Pro and seven others still dropped when a user revealed, revised or switched intent, and three models fell from
56-84% to 0% on SWE-bench Verified [T26]; after a mid-task "add this" on real web tasks, the best model (Claude Opus 4.5) reached the
new goal within 30 actions in only about 55% of episodes, and agents that acknowledged the change still left the stale value in a field
[IB26]; in customer service, 19% of GPT-4o's failures were compound requests it only partly resolved [TB24]. What helps is state the
harness owns rather than state the model remembers: a ledger of facts and plan plus a per-step progress check (removing Magentic-One's
ledgers and loop detection cost 31% on GAIA validation [M1]), the plan recited at the end of the context [MAN25], a structured list whose
entries the agent may mark done but never delete [ANT25], and a recap of the user's current goal (it recovers part of the loss, never
all of it [L25, T26]). Production SDKs agree on the mechanics of a new message arriving mid-run: queue it and deliver it when the current
tool calls finish, or interrupt and restart from the last checkpoint, with side effects made idempotent [CASDK, CCI, LGD, LGI, OAI].
For environment understanding, the strongest results come from agents that write their own rules or skills from interaction and admit
them only after a check: a self-written manual reached 97.4% on ALFWorld from one demonstration [AM24], a skill library lost 73% of its
discoveries without self-verification [VOY23], and rules learned by comparing predicted with actual outcomes cut replanning [WALLE24].
But unchecked, auto-written environment notes do not help: LLM-generated AGENTS.md files changed coding success by -0.5 to -2 points and
raised cost by about 20% [AGMD26]. The systems that do both loops keep them apart the way complementary learning systems theory says
brains do [CLS16]: a fast, specific, per-episode store (here: the order ledger and the trace) and a slow, aggregated store (rules,
skills, routing) that is written in a separate build or background phase [AM24, EXPL23, AWM24, STC25] and read, not rewritten, while
serving.

## Sources

| Alias | Title | Authors / org | Date | Link | What I read | Primary |
| --- | --- | --- | --- | --- | --- | --- |
| L25 | LLMs Get Lost In Multi-Turn Conversation | Laban, Hayashi, Zhou, Neville | 9 May 2025 | https://arxiv.org/abs/2505.06120 | Abstract; HTML results, Tables 2-3, causes, recommendations (first 100k chars) | yes |
| T26 | LLMs Get Lost in Evolving User Intent | Tack, Laban, Neville (Microsoft Research) | 22 Jul 2026 | https://arxiv.org/abs/2607.20734 | Abstract; HTML results table, failure analysis, recap mitigation | yes |
| IB26 | When Users Change Their Mind: Evaluating Interruptible Agents in Long-Horizon Web Navigation (InterruptBench) | Zou et al. (Univ. of Illinois Chicago, McGill, MBZUAI and others) | 1 Apr 2026 | https://arxiv.org/abs/2604.00892 | Abstract; HTML Sections 3-4, Table 2, Appendix E | yes |
| ACB25 | AgentChangeBench: A Multi-Dimensional Evaluation Framework for Goal-Shift Robustness in Conversational AI | Rana et al. | 20 Oct 2025 (NeurIPS 2025 workshop) | https://arxiv.org/abs/2510.18170 | Abstract; HTML tables and metric definitions | yes (workshop) |
| TB24 | τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains | Yao, Shinn, Razavi, Narasimhan | 17 Jun 2024 | https://arxiv.org/abs/2406.12045 | Abstract; HTML success definition, pass^k, failure analysis | yes |
| TB25 | τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment | Barres, Dong, Ray, Si, Narasimhan (Sierra; Univ. of Toronto / Vector) | 9 Jun 2025 | https://arxiv.org/abs/2506.07982 | Abstract; HTML results text (exact No-User values are only in a figure) | yes |
| MC25 | MultiChallenge: A Realistic Multi-Turn Conversation Evaluation Benchmark Challenging to Frontier LLMs | Sirdeshmukh et al. (Scale AI) | 29 Jan 2025 | https://arxiv.org/abs/2501.17399 | Abstract; HTML categories and Table 2 | yes |
| MIF24 | Multi-IF: Benchmarking LLMs on Multi-Turn and Multilingual Instructions Following | He et al. | 21 Oct 2024 | https://arxiv.org/abs/2410.15553 | Abstract only | yes |
| MINT23 | MINT: Evaluating LLMs in Multi-turn Interaction with Tools and Language Feedback | Wang et al. | 19 Sep 2023 (ICLR 2024) | https://arxiv.org/abs/2309.10691 | Abstract only | yes |
| M1 | Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks | Fourney et al. (Microsoft Research AI Frontiers) | 7 Nov 2024 | https://arxiv.org/abs/2411.04468 | Abstract; HTML ledgers, loops, results, ablations, error codes | yes |
| MAN25 | Context Engineering for AI Agents: Lessons from Building Manus | Yichao "Peak" Ji (Manus) | 18 Jul 2025 | https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus | Whole post | vendor, first-party |
| ANT25 | Effective harnesses for long-running agents | Justin Young (Anthropic) | 26 Nov 2025 | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents | Whole post | vendor, first-party |
| CCI | Claude Code docs: Interactive mode (queued messages, task list) | Anthropic | read 21 Dec 2026 | https://code.claude.com/docs/en/interactive-mode | Sections "Queue messages while Claude works", "Task list" | vendor docs |
| CASDK | Claude Agent SDK docs: Send messages to a running agent | Anthropic | read 21 Dec 2026 | https://code.claude.com/docs/en/agent-sdk/streaming-vs-single-mode | Whole page | vendor docs |
| LGI | LangGraph docs: Interrupts | LangChain | read 21 Dec 2026 | https://docs.langchain.com/oss/python/langgraph/interrupts | Whole page | vendor docs |
| LGD | LangSmith docs: Double texting | LangChain | read 21 Dec 2026 | https://docs.langchain.com/langsmith/double-texting | Whole page | vendor docs |
| DA | Deep Agents overview | LangChain | read 21 Dec 2026 | https://docs.langchain.com/oss/python/deepagents/overview | Planning, filesystem, subagents, memory | vendor docs |
| OAI | OpenAI Agents SDK: Human-in-the-loop | OpenAI | read 21 Dec 2026 | https://openai.github.io/openai-agents-python/human_in_the_loop/ | Whole page | vendor docs |
| AMP | Amp Owner's Manual | Amp | read 21 Dec 2026 | https://ampcode.com/manual | Landing page only: it says nothing on queueing, steering or todo lists | vendor docs |
| REACT22 | ReAct: Synergizing Reasoning and Acting in Language Models | Yao et al. | 6 Oct 2022 (ICLR 2023) | https://arxiv.org/abs/2210.03629 | Abstract | yes |
| PS23 | Plan-and-Solve Prompting | Wang et al. | 6 May 2023 (ACL 2023) | https://arxiv.org/abs/2305.04091 | Abstract | yes |
| ADAPT23 | ADaPT: As-Needed Decomposition and Planning with Language Models | Prasad et al. | 8 Nov 2023 (NAACL 2024 Findings) | https://arxiv.org/abs/2311.05772 | Abstract | yes |
| VOY23 | Voyager: An Open-Ended Embodied Agent with Large Language Models | Wang et al. | 25 May 2023 | https://arxiv.org/abs/2305.16291 | Abstract; HTML ablations, skill admission and retrieval | yes |
| AM24 | AutoManual: Constructing Instruction Manuals by LLM Agents via Interactive Environmental Learning | Chen et al. | 25 May 2024 (NeurIPS 2024) | https://arxiv.org/abs/2405.16247 | Abstract; HTML v4 rule structure, results, ablations | yes |
| WALLE24 | WALL-E: World Alignment by Rule Learning Improves World Model-based LLM Agents | Zhou et al. | 9 Oct 2024 | https://arxiv.org/abs/2410.07484 | Abstract only | yes |
| WD24 | Is Your LLM Secretly a World Model of the Internet? Model-Based Planning for Web Agents (WebDreamer) | Gu et al. | 10 Nov 2024 (v2 Apr 2025) | https://arxiv.org/abs/2411.06559 | Abstract; HTML v2 Tables 1-2 | yes |
| STE24 | LLMs in the Imaginarium: Tool Learning through Simulated Trial and Error | Wang, Fang, Eisner, Van Durme, Su | 7 Mar 2024 | https://arxiv.org/abs/2403.04746 | Abstract only | yes |
| TLLM23 | ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs | Qin et al. | 31 Jul 2023 | https://arxiv.org/abs/2307.16789 | Abstract only | yes |
| EG24 | EnvGen: Generating and Adapting Environments via LLMs for Training Embodied Agents | Zala, Cho, Lin, Yoon, Bansal | 18 Mar 2024 (COLM 2024) | https://arxiv.org/abs/2403.12014 | Abstract only | yes |
| AWM24 | Agent Workflow Memory | Wang, Mao, Fried, Neubig | 11 Sep 2024 | https://arxiv.org/abs/2409.07429 | Abstract only | yes |
| SKW25 | SkillWeaver: Web Agents can Self-Improve by Discovering and Honing Skills | Zheng et al. | 9 Apr 2025 | https://arxiv.org/abs/2504.07079 | Abstract only | yes |
| LBI25 | Learn-by-interact: A Data-Centric Framework for Self-Adaptive Agents in Realistic Environments | Su et al. | 18 Jan 2025 | https://arxiv.org/abs/2501.10893 | Abstract only | yes |
| SWEA24 | SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering | Yang et al. | 6 May 2024 | https://arxiv.org/abs/2405.15793 | Abstract; HTML v3 design principles and ablation table | yes |
| EXPL23 | ExpeL: LLM Agents Are Experiential Learners | Zhao et al. | 20 Aug 2023 (AAAI 2024) | https://arxiv.org/abs/2308.10144 | Abstract (numbers taken from AM24's comparison) | yes |
| RB25 | ReasoningBank: Scaling Agent Self-Evolving with Reasoning Memory | Ouyang et al. | 29 Sep 2025 (ICLR 2026) | https://arxiv.org/abs/2509.25140 | Abstract only (no numbers in it) | yes |
| AGMD26 | Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents? | Gloaguen, Mündler, Müller, Raychev, Vechev | 12 Feb 2026 (ICLR 2026) | https://arxiv.org/abs/2602.11988 | HTML v3 results | yes |
| CLS16 | What Learning Systems do Intelligent Agents Need? Complementary Learning Systems Theory Updated | Kumaran, Hassabis, McClelland (Google DeepMind, UCL, Stanford) | Trends in Cognitive Sciences 20 (2016) 512-534 | https://web.stanford.edu/~jlmcc/papers/KumaranHassabisMcClelland16FinalMS.pdf | Author preprint, pages 1-4 | yes |
| STC25 | Sleep-time Compute: Beyond Inference Scaling at Test-time | Lin, Snell, Wang, Packer, Wooders, Stoica, Gonzalez (Letta, UC Berkeley) | 17 Apr 2025 | https://arxiv.org/abs/2504.13171 | Abstract; HTML setup, SWE-Features case, limitations | yes (Letta co-authored) |
| LET | Letta docs: Memory / Dreaming (the old sleep-time agents URL now lands here) | Letta | read 21 Dec 2026 | https://docs.letta.com/guides/agents/sleep-time-agents | The "Dreaming" section | vendor docs |
| GA23 | Generative Agents: Interactive Simulacra of Human Behavior | Park et al. | 7 Apr 2023 | https://arxiv.org/abs/2304.03442 | Abstract only | yes |

Not opened: Letta's blog post on sleep-time compute (HTTP 403 twice) and Letta's API reference page (too large to fetch). The
`enable_sleeptime` field and its "memory management will move to a background agent thread" description were seen only in a search
snippet of that reference, and the "default every 5 steps" figure only in Letta community forum posts: both **unverified**.

---

## Part 1: handling change mid-task

### 1.1 How often agents fail at it

| Source | Setting | What was measured |
| --- | --- | --- |
| L25 | 15 LLMs from 8 families, 6 tasks (code, database, actions, math, data-to-text, summary), over 200,000 simulated conversations. The same instruction is given whole ("Full") or split into shards revealed turn by turn ("Sharded"). | Average about 90% Full vs about 65% Sharded. The abstract and Section 6.1 say a 39% average drop; Figure 1 says -35% (the paper is inconsistent). Aptitude fell about 16%; unreliability rose about 112%. Giving all shards in one turn ("Concat") kept 95.1% of Full, so the loss is caused by the multi-turn handling, not by the sharding. |
| T26 | Static benchmarks turned into multi-turn conversations whose intent changes, keeping each benchmark's own checker. Three change types: argument reveal, argument revision, function switch. | Every model dropped on most tasks (DeepSeek V3.2 held 76.0 on SWE-bench Verified). Examples (single-turn to evolving intent): GPT 5.5 GSM8K 99.0 to 80.5, BIRD-SQL 80.0 to 71.0, SWE-bench Verified 86.0 to 80.0; Gemini 3.1 Pro BrowseComp+ 51.0 to 40.0; DeepSeek V3.2 BrowseComp+ 36.0 to 15.0; GPT 5.1, Grok 4.20 and Mistral Large 3 fell to 0.0 on SWE-bench Verified (from 72.0, 84.0, 56.0). Function switches were the hardest change: models picked up the new intent right after the switch but struggled to combine the pre-switch context with later updates. |
| IB26 | 165 human-verified WebArena-Lite tasks, each with an addition, a revision and a retraction interruption; success judged against the final, post-update intent. | Share of episodes reaching the updated goal within 30 actions after an addition: Opus 55%, Sonnet 44%, Haiku 38%, DeepSeek 30%, Qwen 26%, Mistral 23%. Opus passed 50% after a revision only by about 15 actions. A case study shows an agent that acknowledges the update and still leaves the old origin in the "From" field. Smaller models get worse the later the interruption comes. No mitigation was tested. |
| ACB25 | 315 tasks (banking 50, airline 100, retail 165) on the τ²-bench harness, 2,835 task sequences, 5 user personas that shift goals. | Recovery from a goal shift ranged from 48.6% (Gemini 2.5 Flash, airline) to 92.2% (GPT-4o, airline); tool-call redundancy in retail was 65% to 89% for all three models. The paper's tables contradict each other in places (see Doubts). |
| TB24 | Retail and airline customer service with a simulated user and a written policy. Success = final database equals the goal database, and the agent told the user the required facts. | GPT-4o pass^1 61.2% retail, 35.2% airline; pass^8 below 25% in retail. Of 36 agent-caused failures in retail: about 55% wrong arguments or information, 25% wrong decisions against policy, 19% partial resolution of compound requests (for example fixing the address on only one of several orders). |
| TB25 | Telecom support where the user also acts on the shared world (dual control). | Moving from "No-User" (agent controls everything) to dual control cost GPT-4.1 18 points and o4-mini 25 points of pass^1; GPT-4.1 ended at 34%, o4-mini at 42%. |
| MC25 | 273 test conversations, four categories, human-evaluated. | Best average 41.42% (Claude 3.5 Sonnet). "Reliable versioned editing" (revising a plan or document over many rounds, where the user refers back to earlier versions): 24.39% Claude 3.5 Sonnet, 39.02% o1-preview. Instruction retention: 58.57% and 34.29%. |
| MIF24 | 4,501 three-turn conversations in 8 languages. | o1-preview fell from 0.877 at turn 1 to 0.707 at turn 3; all 14 models fail more as turns are added. |
| MINT23 | Multi-turn tool use with GPT-4-simulated language feedback. | Each tool-use turn adds 1-8% (absolute); feedback adds 2-17%; instruction fine-tuning and RLHF generally hurt multi-turn ability. |

The four causes L25 found are a checklist for our inner loop: the model proposes a full answer too early on assumptions; it leans on its
own earlier wrong attempt ("answer bloat"); it over-weights the first and last turns and loses the middle ones; and long replies add
assumptions that pull attention from what the user said. Lowering temperature does not fix it: with both the assistant and the
simulated user at 0.0, unreliability stayed around 30% [L25].

What the numbers say for the user's example ("run an ad; add Y, add Z, drop F, drop K"): additions and revisions are each tracked
reasonably on their own [T26], but agents leave stale values behind [IB26], drop parts of a compound request [TB24], mishandle edits to
an earlier version [MC25], and lose the middle of the conversation [L25]. The longer the run and the later the change, the worse [IB26].

### 1.2 Mechanisms that keep the request outside the model

**Magentic-One's two ledgers [M1].** The Orchestrator keeps a *task ledger*: facts given or verified, facts to look up, facts to derive,
educated guesses, and a step-by-step plan that assigns steps to agents. It is built in the outer loop when the task arrives. Each inner
step answers a *progress ledger* of five questions: is the request fully satisfied; are we looping or repeating; is forward progress
being made; who acts next; what instruction to give them. A stall counter rises when a loop or lack of progress is detected; above 2,
the Orchestrator leaves the inner loop, reflects, rewrites the task ledger and plan, and every agent's context is reset. Results:
GAIA test 32.33% (GPT-4o) and 38.00% (GPT-4o with o1), WebArena 32.8%. Ablation on GAIA validation: replacing the Orchestrator with a
plain group-chat orchestrator (no ledgers, planning, progress tracking or loop detection) cut performance by 31%. Top error codes from
its own logs: persistent inefficient actions, insufficient verification before marking done, inefficient navigation.

**Recitation [MAN25].** Manus tasks take around 50 tool calls on average. Manus keeps a `todo.md` and checks items off as it goes,
which the post describes as reciting the objectives into the end of the context so the global plan stays in recent attention. Three
other rules from the same post matter for change handling: keep failed actions and errors in the context so the model updates its
beliefs; use the file system as unlimited, restorable memory (drop a page's content but keep its URL); and do not add or remove tools
mid-task (it breaks the KV-cache and confuses the model about earlier steps), mask them instead. No measured effect is given.

**A list the agent may tick but not edit [ANT25].** Anthropic's long-running harness has an initializer session write a JSON feature
list (over 200 entries in its example), each with category, description, test steps and `passes: false`. Later sessions may change only
`passes`, and are told that removing or editing tests is unacceptable. JSON was chosen because the model was less likely to overwrite it
than Markdown. A `claude-progress.txt` log plus git history lets a fresh session see the state; every session starts by reading both,
picking the highest-priority unfinished feature, and running an end-to-end check first. No numbers are reported.

**Task tools in products.** Claude Code's task list holds items with pending, in-progress and complete states; it persists across
context compactions and can be shared across sessions through `CLAUDE_CODE_TASK_LIST_ID` [CCI]. LangChain Deep Agents give a
`write_todos` tool with the same three states, opt-in since v0.7, described as a light planning layer for long multi-step work; the page
says nothing about revising the list when the request changes [DA].

**Re-planning only when needed.** ReAct interleaves reasoning and acting and beat imitation and RL baselines by 34 and 10 points
absolute on ALFWorld and WebShop [REACT22]. Plan-and-Solve plans first, then executes, and beat zero-shot chain-of-thought on ten
datasets [PS23]. ADaPT decomposes a sub-task only when the executor fails at it, recursively, and gained up to 28.3% on ALFWorld, 27% on
WebShop and 33% on TextCraft over baselines [ADAPT23]. Magentic-One's stall counter is the same idea at the plan level [M1].

**Recap, and its ceiling.** In L25 (GPT-4o-mini and GPT-4o, four tasks) the scores were:

| Model | Full | Concat | Sharded | Recap | Snowball |
| --- | --- | --- | --- | --- | --- |
| GPT-4o-mini | 86.8 | 84.4 | 50.4 | 66.5 | 61.8 |
| GPT-4o | 93.0 | 90.9 | 59.1 | 76.6 | 65.3 |

Snowball (repeat all earlier shards every turn) is realistic and recovers about 15-20% of the gap; Recap (one summary at the last turn)
is not, because the last turn is unknown with real users [L25]. In T26, a prompt asking the model to re-list the relevant conditions each
turn gave "non-trivial" gains; an oracle recap of the true current intent lifted GPT 5.5's function-switch accuracy on BIRD-SQL from 65%
to 75%, still short of 80% single-turn. Both papers conclude the fix belongs in the system, not in a prompt trick. The inference for us:
a recap only helps if it is correct, so it must come from a ledger that was built and checked, not from the model summarising itself.

### 1.3 Accepting a new message while the agent runs

| System | What happens to a message sent mid-run | Interrupt | State that survives |
| --- | --- | --- | --- |
| Claude Code [CCI] | Queued. A message queued during tool calls is passed to Claude as soon as those tool calls finish, within the same turn; if the turn ends first, queued messages go out in order. `Ctrl+Enter` sends now: background-able work keeps running and Claude reads the message in the same turn; otherwise the turn is interrupted. | `Esc` stops the current response or tool call, keeps the work so far, then sends what was queued. | Work done so far; the task list (persists across compactions). |
| Claude Agent SDK [CASDK] | Streaming input keeps the session open. A message sent during tool calls reaches Claude after they finish, and Claude answers it together with the earlier message. A `priority` field chooses when a pushed message is read; `uuid` on each message maps to `user_message_uuids` on the result. | `interrupt()` ends the response with `error_during_execution`; messages sent before the interrupt and not yet read still reach Claude afterwards. | The session context. |
| LangGraph [LGI] | Not covered on the interrupts page. | `interrupt()` inside a node saves state through a checkpointer and returns a payload; resume with `Command(resume=...)` on the same `thread_id`. The node restarts from its beginning on resume, so side effects before the interrupt must be idempotent or moved after it. | The checkpoint for the thread. |
| LangSmith Agent Server [LGD] | Four "double-texting" strategies: reject, enqueue (default: run after the current run), interrupt (stop and restart from the latest checkpoint with the new input; a half-done tool call may need handling), rollback (revert everything, treat the new input as a fresh run). | As listed. | Depends on the strategy. |
| OpenAI Agents SDK [OAI] | The human-in-the-loop page covers approval pauses, not new messages. | A tool with `needs_approval` pauses the run; `RunResult.interruptions` lists pending calls; `to_state()` serialises a `RunState` that can be stored, approved or rejected per call, and resumed. | The serialised `RunState`. The page warns approval does not guarantee exactly-once execution, recommends idempotency keys for consequential tools and a version marker on stored state, and asks the server to block concurrent or replayed resumes. |
| Amp [AMP] | The manual's landing page says nothing about queueing or steering; not checked further (another note covers Amp). | | |

The common design: a new message is a queued event applied at a tool-call boundary, never spliced into a running tool call, and an
interrupt resumes from saved state. None of these products says how to reconcile the new message with the existing plan; that is left
to the model, which is exactly the step the benchmarks above show failing [IB26, T26].

---

## Part 2: understanding the environment

"Environment" here means everything the agent acts on and with: its tools and their quirks, the people (the customer, who also acts,
as in [TB25]), the written rules (the policy in [TB24]), and how the world responds to actions.

### 2.1 Exploration and curricula

**Voyager [VOY23]** (Minecraft) has three parts: an automatic curriculum that proposes the next task to maximise exploration, a skill
library of executable code, and iterative prompting with environment feedback, execution errors and self-verification. Against the prior
best it found 3.3x more unique items, travelled 2.3x further and unlocked tech-tree milestones up to 15.3x faster. A program enters the
library **only after self-verification says the task succeeded**; it is stored under an embedding of its description, and the top 5 are
retrieved for each new task. Ablations: a random curriculum cut discovered items by 93%; removing self-verification cut them by 73%
(the paper calls it the most important feedback); without the library, progress plateaus.

**Exploring tools before relying on them.** STE has the model imagine plausible uses of a tool, try them, learn from execution
feedback, and keep short-term memory (to go deeper) and long-term memory (to go wider). Existing models, GPT-4 included, were correct on
30-60% of tool uses; STE gave Mistral-Instruct-7B a 46.7% boost, enough to pass GPT-4 on ToolBench [STE24]. ToolLLM's DFSDT searches
over reasoning traces across 16,464 APIs in 49 categories; it explores solution paths, not the environment's behaviour [TLLM23].
Learn-by-interact writes trajectories from an environment's documentation by interacting with it, then writes the task instructions
backwards from what happened; up to 12.2% gain in-context with Claude 3.5 and 19.5% when training Codestral-22B, across SWE-bench,
WebArena, OSWorld and Spider2-V [LBI25]. SkillWeaver lets a web agent propose, practise and distil skills into small APIs for a new site:
+31.8% on WebArena and +39.8% on real sites, and APIs made by a strong agent lift a weaker one by up to 54.3% [SKW25].

**Generating the practice environments.** EnvGen has an LLM write training environment configurations, train a small RL agent in
them, and adapt the environments to the skills the agent is weakest at; it needs only a handful of LLM calls (4 in total in their
example) where LLM agents need thousands [EG24]. This is the outer-loop pattern: expensive reasoning used rarely, to shape practice, not
on every step.

### 2.2 Manuals, rules and workflows the agent writes itself

**AutoManual [AM24].** A Planner acts using the current rules; a Builder updates a structured rule system from each episode; a
Formulator compiles the rules into a Markdown manual. Each rule has a type, content (starting with where it applies), an example, and
**validation logs** (its history of applications and updates, with episode and rule ids). Six types: special phenomenon, special
mechanism, useful helper method, success process, corrected error, unsolved error. The Builder classifies each failure as "imperfect
rules" or "imperfect agent" before changing anything. Results from one human demonstration: ALFWorld 97.4% (GPT-4-turbo) and 86.2%
(GPT-3.5-turbo); MiniWoB++ all 53 tasks 98.3% and 92.7%; WebArena Reddit 65.1% against AutoGuide's 43.7%. ExpeL, which extracts rules
offline and gives each only content and a score, reached 79.2% and 52.2% on ALFWorld (with 12 demonstrations). Ablations: without
case-conditioned prompting, 97.4% fell to 93.8%; without the failure-cause classification, 95.6% (GPT-4-turbo) and 83.2% (GPT-3.5-turbo) against 97.4% and 86.2%. Rules are built on training
tasks in a building stage, and the test stage only reads the compiled manual.

**WALL-E [WALLE24]** treats the LLM plus learned rules as a world model. Rules are induced, updated and pruned by comparing what the
world model predicted with what exploration actually produced; planning uses model-predictive control. Minecraft: 15-30% higher success
than baselines, 8 to 20 fewer replanning rounds, about 60-80% of the reasoning tokens. ALFWorld: 95% after 6 iterations. The signal it
learns from (prediction vs outcome) is free in every episode we already run.

**Agent Workflow Memory [AWM24]** induces reusable routines ("workflows") from past experience and supplies them selectively. Offline
mode induces them from training examples; online mode induces them on the fly from test queries. Relative gains of 24.6% on Mind2Web and
51.1% on WebArena, with fewer steps; online AWM's advantage grew from 8.9 to 14.0 absolute points as train and test diverged.

**ExpeL [EXPL23]** gathers experience on training tasks, extracts natural-language insights, and recalls insights and past successes at
inference, with no weight updates. **ReasoningBank [RB25]** distils strategies from both successes and failures that the agent judges
itself, and scales test-time compute to create contrasting experiences; its abstract gives no numbers, so none are quoted.

**The counter-evidence [AGMD26].** In coding, repository context files written by an LLM changed success by -0.5 points on SWE-bench
Lite (300 tasks) and -2 points on the authors' 138-task benchmark from 12 repositories, neither significant, while raising cost by
about 20% and 23% and adding 2.45 and 3.92 steps. Developer-written files helped by about 2.4 points (not significant) and raised cost by
up to 19%. The authors advise leaving out LLM-written context files for now and keeping human-written ones to what the README does not
already say. The difference from AutoManual and Voyager is that those admit knowledge only through a check (validation logs, self-
verification); a context file written once and never tested is not environment understanding, it is extra reading.

### 2.3 World models: predict before acting

**WebDreamer [WD24]** uses the LLM to simulate the outcome of each candidate action, scores the imagined states, and executes the
best, a form of model-predictive control. It is motivated by real sites being full of irreversible actions, which rule out backtracking
tree search. Success rates:

| Method | VisualWebArena | Online-Mind2Web | Mind2Web-Live |
| --- | --- | --- | --- |
| Reactive | 17.6 | 26.0 | 20.2 |
| Tree search (sandbox only) | 26.2 | n/a | n/a |
| WebDreamer, GPT-4o | 23.6 | 37.0 | 25.0 |
| WebDreamer, Dreamer-7B (trained) | 21.9 | 35.0 | 24.0 |

WebDreamer took about as many steps as the reactive agent (4.1 vs 3.4 on Classifieds) but about 2.7x its wall-clock time, and about a
quarter of tree search's. The paper's body says 4-5x more efficient than tree search; its abstract says 44-55x, which its own table does
not support.

For a sales operator, "irreversible" is the normal case (a sent email, a launched campaign, a quoted price), so a cheap predict-then-act
step before such actions is the useful part, and the prediction-vs-outcome gap is the learning signal WALL-E uses.

### 2.4 The interface is part of what the agent understands

SWE-agent argues agents are a new kind of user and need an agent-computer interface (ACI), as people need IDEs [SWEA24]. Its four
principles: simple actions with few options; compact actions that make progress per step; informative but concise feedback; guardrails
such as a linter that rejects bad edits. Ablations on SWE-bench Lite with GPT-4 Turbo (full setup 18.0%):

| Change | Resolved |
| --- | --- |
| No edit command | 10.3% |
| Edit without linting guardrail | 15.0% |
| Iterative search instead of summarised search | 12.0% |
| No search tools | 15.7% |
| File viewer of 30 lines instead of 100 | 14.3% |
| Whole file instead of a 100-line window | 12.7% |
| Full history instead of the last 5 observations | 15.0% |
| Shell only (no ACI) | 11.0% |

Part of "understanding the environment" is therefore our job, not the agent's: tool shapes, feedback size and validators decide how
much of the environment the model can see correctly. A guardrail that rejects an invalid action is also how a rule of the environment
becomes enforced rather than remembered.

### 2.5 People and rules

τ-bench grades the final database against the goal database and checks the facts told to the user; 25% of GPT-4o's retail failures were
decisions against the written policy [TB24]. τ²-bench shows a customer who also acts on the shared world is a separate difficulty: the
same tasks lost 18 (GPT-4.1) and 25 (o4-mini) points when the agent had to guide the user rather than act alone [TB25]. Knowledge of the people (who decides,
what they can do themselves, what they already said) belongs with the ledger of the current order; knowledge of how a kind of
customer usually behaves belongs with environment knowledge, and only in general form (the user's Week 2 rule against mirroring a seen
client).

---

## Part 3: fast inner loop vs slow outer loop

### 3.1 The theory the split comes from

Complementary learning systems theory [CLS16] holds that an intelligent agent needs two learning systems. A slow one (neocortex)
gradually builds structured knowledge of the environment; it must be slow because each experience is one sample of the environment's
statistics, and because forcing a single new item into a shared parametric store with large changes disrupts what it already knows
(catastrophic interference, the stability-plasticity dilemma). A fast one (hippocampus) stores the specifics of individual experiences,
keeping similar experiences distinct (pattern separation), so behaviour can change after one event. Replay of stored experiences
integrates them into the slow system and allows goal-dependent weighting of what is learned. The 2016 update adds that slow-system
learning can be rapid when the new information fits known structure. It is a neuroscience theory, not agent evidence, but it names the
three design choices every system below makes: what is stored fast, what is learned slowly, and how one is replayed into the other.

### 3.2 How the systems that do both keep the loops apart

| System | Fast store (within a task or episode) | Slow store (across tasks) | When the slow store is written | How it reaches the fast loop |
| --- | --- | --- | --- | --- |
| Magentic-One [M1] | Progress ledger, every step | Task ledger and plan (still within one task) | When the stall counter passes 2 | Plan rewritten, all agent contexts reset. Note: its "outer loop" is per-task re-planning, not cross-task learning. |
| AutoManual [AM24] | The episode trajectory | Rules with validation logs, compiled manual | Building stage on training tasks, after each episode, with failure-cause classification | Test-time Planner reads the compiled manual; rules are not edited at test time |
| ExpeL [EXPL23] | The episode | Natural-language insights plus stored successes | After gathering on training tasks | Recalled at inference |
| AWM [AWM24] | The episode | Workflows | Offline from training examples, or online from test queries | Selectively added to the prompt |
| Voyager [VOY23] | Iterative prompting within a task | Skill library | Only after self-verification succeeds | Top-5 retrieval by embedding |
| WALL-E [WALLE24] | Trajectory and predictions | Rules aligned to the environment | After comparing predictions with outcomes | Inside the world model used for planning |
| Sleep-time compute [STC25] | The test-time query | A re-represented context c' computed from context c before the query arrives | Offline, between interactions | The model answers using c' with a smaller budget |
| Letta [LET] | The active conversation | Memory files (MemFS) | Background subagents review recent conversations and consolidate lessons, triggered after a set number of steps or when the context is compacted | Shared memory read by the agent; an optional "agent reviews before applying" pass revises proposed updates in a second background conversation, without asking the user |
| Generative Agents [GA23] | A complete natural-language record of experiences | Higher-level reflections | Periodically synthesised | Retrieved to plan behaviour |

Sleep-time compute's numbers [STC25]: about 5x less test-time compute for the same accuracy on Stateful GSM-Symbolic and Stateful AIME;
up to 13% and 18% higher accuracy when sleep-time compute is scaled; 2.5x lower average cost per query when one context serves several
related queries. It helps most when the user's query is predictable from the context. On a 33-task feature-editing benchmark (Aider and
ComfyUI repositories), it scored higher F1 at low test-time budgets with up to about 1.5x fewer test-time tokens, but plain test-time
compute did better at high budgets. The authors list as limits: unpredictable queries, the two-phase assumption (real use has many
rounds and edits), and variable idle time.

### 3.3 What passes from the inner loop to the outer, and back

Up (inner to outer), across these systems: the raw trajectory [AM24, EXPL23, AWM24]; an outcome label, either checked (Voyager's
self-verification, τ-bench's database comparison) or self-judged [RB25]; the gap between what the agent predicted and what happened
[WALLE24]; and a diagnosis of whether the rule or the agent was at fault [AM24]. Down (outer to inner): compiled, read-only artifacts
loaded at the start or retrieved per task (manual, top-k skills, workflows, c'), never rewritten mid-task in the systems with the best
results. AWM's online mode is the exception: it induces workflows during testing and generalised better under distribution shift
[AWM24]. That is the closest published analogue to the user's wish that the system adapt while serving, and it still applies a new
workflow to the next query, not to the one in flight.

---

## Doubts

- **Vendor-only, no measurements:** Manus recitation [MAN25], Anthropic's JSON feature list [ANT25], Claude Code and Agent SDK queueing
  [CCI, CASDK], LangGraph and LangSmith [LGI, LGD], OpenAI [OAI], Letta [LET]. These describe mechanics, not effect. The only measured
  evidence that a ledger helps is Magentic-One's 31% ablation [M1], on GAIA validation only, and it removed ledgers, planning and loop
  detection together, so the ledger's own share is unknown.
- **Papers that contradict themselves:** L25 (39% in the abstract, -35% in Figure 1); WD24 (4-5x vs 44-55x efficiency); ACB25 (Claude
  retail success 79.57% in one table, 61.58% in another; a Gemini recovery figure the appendix says was not reported); IB26 (its n=0
  column in Table 2 disagrees with the no-interruption baselines in its Appendix E, unexplained).
- **Old models:** MC25, MIF24, MINT23 and TB24 tested 2023-2024 models. T26 and IB26 (2026, including GPT 5.5, Gemini 3.1 Pro and Claude
  4.5 models) show the problem persists, but the size of the gap for today's models comes from those two papers only.
- **Simulated users:** τ²-bench's own user simulator made errors in 16% (telecom), 40% (retail) and 47% (airline) of runs, 6-13%
  critical [TB25]; L25 and T26 also use simulated users. Some measured agent failures are simulator failures.
- **Clean worlds:** AutoManual's 97.4%, WALL-E's 95% and Voyager's multipliers come from ALFWorld, MiniWoB++ and Minecraft, which are
  deterministic and have no people. Their methods may transfer to a sales world; their numbers will not.
- **Recap is not proven in production:** the gains come with an oracle (T26) or full repetition (L25 Snowball). A recap written by the
  same model that lost the thread may repeat its mistake.
- **AGENTS.md result is coding-only** and about one-off context files; it does not test checked, evidence-backed rules.
- **Self-judged outcomes:** ReasoningBank learns from successes and failures the agent judges itself [RB25]; abstract only, and
  self-judgement risks storing a false success as a lesson.
- **Sleep-time compute** is shown on math reformulated as context plus question, and on a 33-example coding set where it lost at high
  budget. Letta, which sells sleep-time agents, co-authored it.
- **CLS is an analogy**, useful for naming the parts, not evidence about agents.
- **Unverified:** Letta's `enable_sleeptime` wording and the "every 5 steps" default (search snippet and forum only); Amp's handling of
  mid-run messages (its manual's landing page says nothing; other pages not read).

---

## What this means for our system

1. **The customer's request lives in an order ledger the harness owns, not in the conversation.** Each item has an id, the message it
   came from, a status (requested, in progress, done, dropped, promised), and every change is an appended event, never an overwrite. The
   model may propose ledger edits; it may change an item's status but may not delete an item or rewrite its history, the rule Anthropic
   uses for its feature list [ANT25]. Reason: agents leave stale values [IB26], drop parts of compound requests (19% of failures,
   [TB24]), fail at versioned edits (24-39%, [MC25]) and lose middle turns [L25]. A "drop F" is a status change with its source message,
   so it can be shown, undone or disputed later.

2. **Turn every customer message into typed deltas before the agent acts on it.** Use the change types the benchmarks found: add,
   revise, retract [IB26] and switch [T26], plus "no change". Parsing is a separate, cheap step (fits the router: a small model with a
   schema), and its output is checked against the ledger: a revise or retract must name an existing item. Switches need the most care,
   since models handle them worst and must carry earlier context into the new task [T26].

3. **Recite the ledger at the end of the context on every step, from the ledger itself.** Recitation keeps the goal in recent attention
   [MAN25]; restating all earlier requirements recovers part of the multi-turn loss [L25], and a correct recap of the current intent
   helps more than a self-made one [T26]. Our ledger is the nearest thing to that correct recap. Keep the recitation short and at the end
   so the cached prefix stays stable [MAN25].

4. **Apply changes at tool-call boundaries, and check the ledger version before any irreversible action.** Queue incoming messages and
   deliver them when the current tool calls finish, as Claude Code and the Agent SDK do [CCI, CASDK]. Before an action that cannot be
   undone (send, launch, spend, quote), compare the ledger version the plan was made from with the current one; if a delta arrived,
   re-plan from the last checkpoint (LangSmith's "interrupt" strategy [LGD]). Side effects carry idempotency keys and stored state carries
   a version marker [OAI, LGI].

5. **Keep a progress ledger with a stall counter, and re-plan only on failure.** Each step answers Magentic-One's five questions; two
   stalls trigger a re-plan [M1]; decompose further only when execution fails [ADAPT23]. By the user's account, Week 2's harness took a
   change straight into the live app; this gives a defined moment when the plan, not the product, is rewritten.

6. **Declare "done" only by state, not by the model's word.** Before telling a customer the work is finished, check that every ledger
   item has a final status and that the environment's state matches it, as τ-bench grades by final database state plus required facts
   [TB24]. Measure with pass^k [TB24], recovery rate and redundancy after a change [ACB25], and success within k actions after an
   interruption [IB26].

7. **Keep an environment notebook apart from the ledger, and admit entries only with evidence.** Facts about tools, rules and how kinds
   of customers behave go into rules shaped like AutoManual's: type, scope and content, an example, and validation logs naming the
   episodes that confirmed or contradicted them [AM24]. Rules come from checked outcomes: Voyager-style verification [VOY23] and
   WALL-E-style prediction-vs-outcome gaps [WALLE24]. Keep it small: notes written once and never tested cost about 20% more and did not
   help [AGMD26]. Customer-specific facts stay in that customer's ledger and never become notebook entries (General lessons only, the
   user's answer this week).

8. **Predict before acting where the action cannot be undone, and log the prediction.** A one-call "what will happen if I do this" before
   sends and launches is WebDreamer's idea at its cheapest [WD24]; the logged prediction and the observed result are the free training
   signal for item 7 [WALLE24].

9. **Treat the tools as part of the environment model we build.** Shape the operator's tools by SWE-agent's ACI rules: few options,
   compact actions, short feedback, and validators that reject invalid actions (for example an ad configuration that contradicts the
   ledger) [SWEA24]. A rule enforced by a validator does not need to be learned or remembered.

10. **Every finished episode emits one record for the slow loop, and the slow loop writes only at boundaries.** The record: trace,
    ledger with its delta events, the state-based outcome label (item 6), stall and re-plan events, prediction-vs-outcome gaps, and a
    diagnosis of whether a rule or the agent was at fault [AM24]. These go to a lesson queue. A background job consolidates them between
    sessions (sleep-time compute works between interactions [STC25]; Letta's dreaming runs after a set number of steps or at
    compaction [LET]), replays old
    episodes against each candidate change so a new lesson does not break old behaviour (CLS's replay against interference [CLS16]), and
    hands candidates to the gate. While serving, the inner loop reads a pinned version of the notebook and skills, as AutoManual's test
    stage reads its manual [AM24]; within-run notes are allowed and expire with the run (AWM's online mode, which learns during testing,
    still applies what it learned to later queries, not to the one in flight [AWM24]). A lesson that fits existing rules can move fast; one that contradicts them needs more replayed evidence
    first [CLS16].

To test the inner loop on our own mock before the real thing, convert our existing scenarios into evolving-intent versions the way T26
does (same checker, intent revealed, revised and switched across turns), and plant addition, revision and retraction interruptions at
early and late points as IB26 does. That gives a number for "an 'add Y, drop F' was never lost" before any outer-loop work starts.
