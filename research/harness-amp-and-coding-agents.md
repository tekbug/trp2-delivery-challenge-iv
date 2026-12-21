# How production agent harnesses work, and how their makers improve them (Amp first)

Read on 21 December 2026 from primary sources only: the makers' docs, news posts, engineering blogs, papers and podcast transcripts.
Amp pages were downloaded and read in full as text (its RSS feeds give exact dates). Everything else was read through a fetch tool that
returns a summary with verbatim quotes. Numbers were asked for verbatim, but only the Amp numbers were checked against the raw text.
Every number below is the company's own unless the text says otherwise.

## 1. In one paragraph

Every harness in this note runs the same core loop: "an LLM, a loop, and enough tokens" ([AMP-BUILD](#sources)). The makers compete on
everything around that loop: what enters the context, when it is compacted, which work goes to a fresh context, which tools exist, and
which checks sit in front of actions. Amp shows the clearest record of a harness being rebuilt again and again as models changed. It added
then removed TODOs. It replaced compaction with "handoff" in October 2025, then removed handoff and brought back automatic compaction in
May 2026. It moved from one fixed model per role (Oracle, Librarian, search) to Task subagents that run the thread's model. It went from
no model picker, to a "Dial", to a model picker. It dropped permission prompts by default. Amp improves its harness by dogfooding,
reading threads, small internal evals that change with every model, and agent-generated "mini evals" run on each system-prompt change.
The labs and Factory show a more formal version of the same idea: improvement happens offline from traces and is released through gates.
Cursor's real-time RL is gated by CursorBench and A/B tests and caught reward hacking. Factory's Autoresearch locks the metric, writes
regression tests and has humans merge. Anthropic uses rainbow deployments, evals on every prompt change, soak periods and gradual
rollouts after the regressions in its April 2026 postmortem. No maker lets the serving agent rewrite itself live. For our operator agent
that is the main lesson: learn from traces all the time, but change the running system only through versioned, tested and staged
releases.

## 2. Sources

| Alias | Title | Author / org | Date | Link | What I read |
| --- | --- | --- | --- | --- | --- |
| AMP-DOCS | Amp docs: Introduction, Models & Subagents, Model Selector, Tools, Threads, Agent to Agent, Puck, Plugin API | Amp | current on 21 Dec 2026 | https://ampcode.com/manual, https://ampcode.com/docs/models-and-subagents, https://ampcode.com/docs/model-selector, https://ampcode.com/docs/tools, https://ampcode.com/docs/threads, https://ampcode.com/docs/orbs/agent-to-agent, https://ampcode.com/docs/puck, https://ampcode.com/docs/plugin-api | Full text |
| AMP-BUILD | How to Build an Agent | Thorsten Ball | 15 Apr 2025 | https://ampcode.com/notes/how-to-build-an-agent | Full |
| AMP-FIF | Frequently Ignored Feedback | Amp Team | Apr 2025, edited since | https://ampcode.com/notes/fif | Full (current version) |
| AMP-HWB | How We Build | Amp Team | 12 May 2025, edited since | https://ampcode.com/how-we-build | Full |
| AMP-SUB | Agents for the Agent | Thorsten Ball | 10 Jun 2025 | https://ampcode.com/notes/agents-for-the-agent | Full |
| AMP-ORACLE | Oracle; GPT-5 Oracle; GPT-5.4, The New Oracle | Amp | 4 Jul 2025; 1 Oct 2025; 5 Mar 2026 | https://ampcode.com/news/oracle, https://ampcode.com/news/gpt-5-oracle, https://ampcode.com/news/gpt-5.4-the-new-oracle | Full |
| AMP-EVAL | Model Evaluation (team notes) | Thorsten Ball, Camden Cheek, Beyang Liu, Quinn Slack | 5-15 Aug 2025 | https://ampcode.com/news/model-evaluation | Full |
| AMP-POD8 | Raising an Agent, Episode 8 (transcript) | Beyang Liu, Camden Cheek | 21 Aug 2025 | https://ampcode.com/podcast/episode-8 | Transcript, eval parts |
| AMP-PERM | How We Think About Permissions; Tool-Level Permissions | Amp Team | 10 Sep 2025; 7 Aug 2025 | https://ampcode.com/notes/permissions, https://ampcode.com/news/tool-level-permissions | Full |
| AMP-LIB | The Librarian; A Faster Librarian | Amp | 20 Oct 2025; 18 Jun 2026 | https://ampcode.com/news/librarian, https://ampcode.com/news/a-faster-librarian | Full |
| AMP-SEARCH | 50% Faster Search Agent; Gemini 3 Flash in the Search Subagent | Amp | 21 Oct 2025; 17 Dec 2025 | https://ampcode.com/news/faster-search-agent, https://ampcode.com/news/gemini-3-flash-search | Full |
| AMP-HANDOFF | Handoff (No More Compaction); Handoff, Please | Amp | 23 Oct 2025; 13 Jan 2026 | https://ampcode.com/news/handoff, https://ampcode.com/news/ask-to-handoff | Full |
| AMP-RUSH | Rush Mode; Rush, 2.0 | Amp | 7 Nov 2025; 21 May 2026 | https://ampcode.com/news/rush-mode, https://ampcode.com/news/rush-2.0 | Full |
| AMP-G3/O45 | Gemini 3 Pro; Opus 4.5: Better, Faster, Often Cheaper | Amp | 18 Nov 2025; 27 Nov 2025 | https://ampcode.com/news/gemini-3, https://ampcode.com/news/opus-4.5 | Full |
| AMP-200K | 200k Tokens Is Plenty (now marked Archived) | Lewis Metcalf | 10 Dec 2025 | https://ampcode.com/notes/200k-tokens-is-plenty | Full |
| AMP-SKILLS | Agent Skills; Efficient MCP Tool Loading | Amp | 10 Dec 2025; 8 Jan 2026 | https://ampcode.com/news/agent-skills, https://ampcode.com/news/lazy-load-mcp-with-skills | Full |
| AMP-TODO | TODOs for the Agent; TODOs Are Done | Amp | 28 May 2025; 12 Jan 2026 | https://ampcode.com/news/todos, https://ampcode.com/news/todos-are-done | Full |
| AMP-DEAD | The Coding Agent Is Dead | Amp | 19 Feb 2026 | https://ampcode.com/news/the-coding-agent-is-dead | Full |
| AMP-NEO | Amp, Rebuilt | Amp | 6 May 2026 | https://ampcode.com/news/neo | Full |
| AMP-MODELS | Opus 4.7; GPT-5.5 In Deep; Opus 4.8; Fable 5.1; Opus 5.5 | Amp | 25 Apr; 4 May; 4 Jun; 1 Sep; 28 Sep 2026 | https://ampcode.com/news/opus-4.7, https://ampcode.com/news/gpt-5.5, https://ampcode.com/news/opus-4.8, https://ampcode.com/news/fable-5.1, https://ampcode.com/news/opus-5.5 | Full |
| AMP-READ | Amp Now Reads Threads; Read Bigger Threads | Amp | 29 Oct 2025; 2 Jul 2026 | https://ampcode.com/news/read-threads, https://ampcode.com/news/read-bigger-threads | Full |
| AMP-DIAL | The Dial; Who Cares About the Model?; Customize Your Dial; Bye Bye, Dial | Amp | 9 Jul; 29 Jul; 10 Sep (updated 23 Oct); 12 Nov 2026 | https://ampcode.com/news/the-dial, https://ampcode.com/news/who-cares-about-the-model, https://ampcode.com/news/build-your-own-dial, https://ampcode.com/news/bye-bye-dial | Full |
| AMP-A2A | Custom Agents; From Agent to Agent; Meet Puck | Amp | 19 Jun; 17 Jul; 20 Jul 2026 | https://ampcode.com/news/custom-agents, https://ampcode.com/news/from-agent-to-agent, https://ampcode.com/news/meet-puck | Full |
| AMP-S2E4 | Raising an Agent S2E4 "What Is the Computer For Now?" (transcript) | Quinn Slack, Thorsten Ball | 11 Sep 2026 | https://ampcode.com/podcast/season-02/episode-04 | Transcript, eval parts |
| AMP-S2E5 | Raising an Agent S2E5 "Stop Boxing In Your Agent" (transcript) | Quinn Slack, Thorsten Ball | 25 Sep 2026 | https://ampcode.com/podcast/season-02/episode-05 | Transcript, eval parts |
| AMP-ORB | Putting an Agent in an Orb | Thorsten Ball | 2 Jul 2026 | https://ampcode.com/notes/putting-an-agent-in-an-orb | First half |
| CC-DOCS | Claude Code docs: How Claude Code works, Subagents, Memory, Hooks, Skills | Anthropic | current on 21 Dec 2026 | https://code.claude.com/docs/en/how-claude-code-works, https://code.claude.com/docs/en/sub-agents, https://code.claude.com/docs/en/memory, https://code.claude.com/docs/en/hooks, https://code.claude.com/docs/en/skills | Summaries with quotes (hooks and subagents pages were cut off part way) |
| A-MULTI | How we built our multi-agent research system | Hadfield, Zhang, Lien, Scholz, Fox, Ford (Anthropic) | 13 Jun 2025 | https://www.anthropic.com/engineering/multi-agent-research-system | Summary |
| A-TOOLS | Writing effective tools for agents, with agents | Ken A et al. (Anthropic) | 11 Sep 2025 | https://www.anthropic.com/engineering/writing-tools-for-agents | Summary |
| A-LONG | Effective harnesses for long-running agents | Justin Young (Anthropic) | 26 Nov 2025 | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents | Summary |
| A-EVALS | Demystifying evals for AI agents | Grace, Hadfield, Olivares, De Jonghe (Anthropic) | 9 Jan 2026 | https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents | Summary |
| A-PM | An update on recent Claude Code quality reports | Anthropic Engineering | 23 Apr 2026 | https://www.anthropic.com/engineering/april-23-postmortem | Summary with quotes |
| A-RULES | The new rules of context engineering for Claude 5 generation models | Thariq Shihipar (Anthropic) | 24 Jul 2026 | https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/ | Summary with quotes |
| OAI-CODEX | Introducing Codex; Introducing upgrades to Codex | OpenAI | 16 May 2025; 15 Sep 2025 | https://openai.com/index/introducing-codex/, https://openai.com/index/introducing-upgrades-to-codex/ | Summary |
| OAI-LOOP | Unrolling the Codex agent loop | Michael Bolin (OpenAI) | 23 Jan 2026 | https://openai.com/index/unrolling-the-codex-agent-loop/ | Summary |
| OAI-HE | Harness engineering: leveraging Codex in an agent-first world | Ryan Lopopolo (OpenAI) | 11 Feb 2026 | https://openai.com/index/harness-engineering/ | Summary |
| OAI-DOCS | Codex docs: approvals & security; subagents | OpenAI | undated, read 21 Dec 2026 | https://learn.chatgpt.com/docs/agent-approvals-security, https://learn.chatgpt.com/docs/agent-configuration/subagents.md | Summary |
| CUR-TAB | Improving Cursor Tab with online RL | Jacob Jackson, Phillip Kravtsov, Shomil Jain | 12 Sep 2025 | https://cursor.com/blog/tab-rl | Summary |
| CUR-COMP | Composer | Cursor Team | 29 Oct 2025 | https://cursor.com/blog/composer | Summary |
| CUR-DCD | Dynamic context discovery | Jediah Katz | 6 Jan 2026 | https://cursor.com/blog/dynamic-context-discovery | Summary |
| CUR-SCALE | Scaling long-running autonomous coding | Wilson Lin | 14 Jan 2026 | https://cursor.com/blog/scaling-agents | Summary |
| CUR-BUG | Building a better Bugbot | Jon Kaplan | 15 Jan 2026 | https://cursor.com/blog/building-bugbot | Summary |
| CUR-RTRL | Improving Composer through real-time RL | Jacob Jackson, Ben Trapani, Nathan Wang, Wanqi Zhu | 26 Mar 2026 | https://cursor.com/blog/real-time-rl-for-composer | Summary |
| CUR-LEARN | Bugbot now self-improves with learned rules | Michael Zhao | 8 Apr 2026 | https://cursor.com/blog/bugbot-learning | Summary |
| COG-DONT | Don't Build Multi-Agents | Walden Yan | 12 Jun 2025 | https://cognition.com/blog/dont-build-multi-agents | Summary |
| COG-S45 | Rebuilding Devin for Claude Sonnet 4.5 | Cognition Team | 29 Sep 2025 | https://cognition.com/blog/devin-sonnet-4-5-lessons-and-challenges | Summary |
| COG-WORK | Multi-Agents: What's Actually Working | Walden Yan | 22 Apr 2026 | https://cognition.com/blog/multi-agents-working | Summary |
| FAC-TB | Droid: The #1 Software Development Agent on Terminal-Bench | Singhal, Tchourakov, Flaherty, Bedratiuk | 25 Sep 2025 | https://factory.com/news/terminal-bench | Summary |
| FAC-COMP | Evaluating Context Compression for AI Agents | Factory Research | 16 Dec 2025 | https://factory.com/news/evaluating-compression | Summary |
| FAC-D1 | Droid 1.0: Building a Frontier Harness | Factory Research | 29 Oct 2026 | https://factory.com/news/frontier-harness | Summary |
| FAC-AR | Introducing Autoresearch in Factory Workstreams | Factory Team, Emily Wen, Abhay Singhal, Yang Song | 17 Dec 2026 | https://factory.com/news/autoresearch | Summary |
| OH-COND | OpenHands Context Condensation for More Efficient AI Agents | Calvin Smith | 9 Apr 2025 | https://openhands.dev/blog/openhands-context-condensensation-for-more-efficient-ai-agents | Summary |
| OH-SDK | The OpenHands Software Agent SDK (arXiv 2511.03690v2, MLSys 2026) | Xingyao Wang, Graham Neubig et al. | v2 22 Apr 2026 | https://arxiv.org/abs/2511.03690 | Summary of HTML v2 |
| GEM-DOCS | Gemini CLI docs: Subagents, Policy engine, Configuration, Memory tutorial | Google | current on 21 Dec 2026 | https://geminicli.com/docs/core/subagents/, https://geminicli.com/docs/reference/policy-engine/, https://geminicli.com/docs/reference/configuration/, https://geminicli.com/docs/cli/tutorials/memory-management/ | Summaries |
| JULES | Meet Jules' sharpest critic; changelog "Jules gains memory!"; changelog Planning Critic | Korevec, Hassen, Zhang (Google); Jules | 12 Aug 2025; 30 Sep 2025; 26 Jan 2026 | https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/, https://jules.google/docs/changelog/2025-09-30, https://jules.google/docs/changelog/2026-01-26-1 | Summaries |

Not read, so not used: the Codex CLI source code on GitHub (the `AGENTS.md` path I tried returned 404), Cursor's agent docs,
Factory's Droid docs, Jules' main docs, and Google Antigravity.

## 3. Amp

Amp started inside Sourcegraph in February 2025 ([AMP-G3](https://ampcode.com/news/gemini-3)). It spun out as "Amp Frontier
Corporation" on 2 December 2025 and says it is profitable ([news](https://ampcode.com/news/amp-frontier-corporation)). By late 2026
it has 21 people (S2E6 show notes, [podcast feed](https://ampcode.com/podcast)). By its own account it is "thesis-driven, not
metrics-driven" and removes features freely: "If we don't use and love a feature, we kill it" ([AMP-HWB](https://ampcode.com/how-we-build),
[AMP-DOCS](https://ampcode.com/manual)). Its views changed a lot over the year, so every claim below carries its date.

### 3.1 The loop

- The agent is "an LLM, a loop, and enough tokens", and an agent is "an LLM with access to tools, giving it the ability to modify
  something outside the context window". The rest is "elbow grease". The Go tutorial needs fewer than 400 lines and three tools
  (15 Apr 2025, [AMP-BUILD](https://ampcode.com/notes/how-to-build-an-agent)).
- By February 2026 Amp argues the harness is no longer the bottleneck: "A simple tool called bash is often enough". The bottleneck is
  now how the codebase and the organisation are set up for agents ([AMP-DEAD](https://ampcode.com/news/the-coding-agent-is-dead)).
- Steering, May to September 2026. "Neo" made queued messages the default and added "steer" (6 May 2026, [AMP-NEO](https://ampcode.com/news/neo)).
  By 8 Sep 2026 a message sent while the agent works is "delivered at the next possible opportunity", while Ship and Review still
  queue ([steer](https://ampcode.com/news/steer-dont-queue)).
- Model and harness are one unit: "You pick the model, and we build the harness around it: each model in the selector gets a system
  prompt and tools optimized for it" (12 Nov 2026, [AMP-DIAL](https://ampcode.com/news/bye-bye-dial)). Switching model mid-thread costs
  a full uncached read ([AMP-DOCS model selector](https://ampcode.com/docs/model-selector)).

### 3.2 Context management, a timeline

| Date | Change | Stated reason |
| --- | --- | --- |
| 27 Jun 2025 | A separate, cheaper model does compaction and summaries: "4-6x faster, roughly 30x cheaper" | Cost and speed ([news](https://ampcode.com/news/better-faster-cheaper-summaries)) |
| 13 / 27 Aug 2025 | 432k and then 1M tokens with Sonnet 4, plus a notice at 20% to push "small threads" | "Quantity isn't quality". Above 200k costs about twice as much ([432k](https://ampcode.com/news/432k-tokens), [1M](https://ampcode.com/news/1m-tokens)) |
| 23 Oct 2025 | Compaction removed and replaced by **Handoff**: a new thread with a goal, a generated prompt and a file list, which the user edits before sending | Compaction "is lossy" and "encourages long, meandering threads ... stacking summary on top of summary" ([AMP-HANDOFF](https://ampcode.com/news/handoff)) |
| 29 Oct 2025 | `read_thread` tool: fetches another thread and pulls out only what is needed, using another model | Threads as "first-class entities" ([AMP-READ](https://ampcode.com/news/read-threads)) |
| 10 Dec 2025 | "Agents get drunk if you feed them too many tokens". A feature is about 13 short threads (average about 80k tokens) | Quality and cost ([AMP-200K](https://ampcode.com/notes/200k-tokens-is-plenty)) |
| 13 Jan 2026 | The agent can hand off on request ("Handoff and build an admin panel") | Less friction ([AMP-HANDOFF](https://ampcode.com/news/ask-to-handoff)) |
| 6 May 2026 | **Handoff removed. Auto-compaction at 90% full** is "the first thing we added" to the new architecture | "Today's leading frontier models are great at handling compaction". One beta user: "NOT missing handoff" ([AMP-NEO](https://ampcode.com/news/neo)) |
| 2 Jul 2026 | `read_thread` becomes a subagent. The longest thread was compacted 68+ times (otherwise "over 21 million tokens"). Its prompt: check later messages that "revise, supersede, revert", and "Tool calls record attempted actions, not outcomes" | Single-pass extraction over-weighted the start and end and answered from the first plausible hit ([AMP-READ](https://ampcode.com/news/read-bigger-threads)) |
| Dec 2026 (docs) | "Use one thread per task". The 200k note is "Archived ... auto-compaction makes longer threads work well". The threads doc still says to ask the agent to "Handoff and …" when a thread gets long | Current docs ([threads](https://ampcode.com/docs/threads), [AMP-200K](https://ampcode.com/notes/200k-tokens-is-plenty)) |

Other context tools: lazy MCP tool loading through skills. A skill's `mcp.json` names `includeTools`. In one example 26 chrome-devtools
tools (17k tokens) became 4 tools (1.5k) (8 Jan 2026, [AMP-SKILLS](https://ampcode.com/news/lazy-load-mcp-with-skills)). In a typical
Fable 5.1 thread "over 90% of tokens are cache reads" ([AMP-MODELS](https://ampcode.com/news/fable-5.1)).

### 3.3 Subagents, and why

- **The search agent existed from the start.** It is read-only and returns findings to the main agent. Other early subagent types
  "never turned out to be useful", because Claude 3.7 Sonnet "simply didn't invoke them". Sonnet 4 "really likes delegating", so in
  June 2025 Amp added generic "mini-Amps" that can write and run commands. The key property: "they each have their own context
  window". Amp chose not to push them in the system prompt (10 Jun 2025, [AMP-SUB](https://ampcode.com/notes/agents-for-the-agent)).
- **Oracle** (4 Jul 2025): "a read-only subagent powered by ... o3", good "at reviewing, at debugging". It was deliberately not pushed in
  the prompt, to keep cost down ([AMP-ORACLE](https://ampcode.com/news/oracle)). GPT-5 replaced o3 on 1 Oct 2025 because of "its different
  training lineage" ([GPT-5 Oracle](https://ampcode.com/news/gpt-5-oracle)). GPT-5.4 followed on 5 Mar 2026, with internal "response
  quality went from 60.8% (GPT-5.2) to 68.2%", and an oracle was added to deep mode as "two distinct voices"
  ([GPT-5.4](https://ampcode.com/news/gpt-5.4-the-new-oracle)). From July 2026 the Dial gave "every mode ... an oracle for second
  opinions": on the top tiers the other frontier lab reviews ([AMP-DIAL](https://ampcode.com/news/the-dial)). Rush 2.0's best
  pattern: "rush plus the oracle ... read-only and good at adversarial thinking" ([AMP-RUSH](https://ampcode.com/news/rush-2.0)).
- **Librarian** (20 Oct 2025): searches remote GitHub code ([AMP-LIB](https://ampcode.com/news/librarian)). On 18 Jun 2026 it moved to
  GPT-5.5 with no reasoning: mean latency 237s to 81s, F1 0.47 to 0.48, cost $1.21 to $0.69, about 8 parallel calls per turn
  ([AMP-LIB](https://ampcode.com/news/a-faster-librarian)).
- **Finder / search**: moved to Haiku 4.5, "approximate 50% speedup with no noticeable loss in quality" (21 Oct 2025). Then to Gemini
  3 Flash, "3x faster for the same quality": about 8 parallel calls per iteration against about 2.5, about 3 turns against about 9
  (17 Dec 2025) ([AMP-SEARCH](https://ampcode.com/news/faster-search-agent), [Gemini 3 Flash](https://ampcode.com/news/gemini-3-flash-search)).
- **Now (Dec 2026 docs)**: two built-in subagents, **Task** and **Read Thread**. Both run "the same model and reasoning effort as the
  thread". Oracle, Librarian and Finder are "part of the Task subagent" as read-only skills, or can be installed as plugins with their
  own model. Subagents "can't communicate with each other, you can't guide them directly", and they start only with what the main
  agent gives them. A Task subagent can be given follow-up tasks with its context kept, and it is compacted like a thread
  ([AMP-DOCS](https://ampcode.com/docs/models-and-subagents)). The option to pin a model per Oracle or subagent was removed by 23 Oct 2026
  ([update note](https://ampcode.com/news/build-your-own-dial)).
- **Supporting models** do image and PDF analysis, image generation, naming threads and compaction
  ([AMP-DOCS](https://ampcode.com/docs/models-and-subagents)).
- **Beyond subagents (2026)**: custom agents in plugins (`amp.createAgent`, 19 Jun 2026). Agent-to-agent threads in separate orbs that
  exchange messages and files (17 Jul 2026). **Puck**, a personal coordinator that starts, steers and collects agents (20 Jul 2026)
  ([AMP-A2A](https://ampcode.com/news/custom-agents), [A2A](https://ampcode.com/news/from-agent-to-agent), [Puck](https://ampcode.com/news/meet-puck)).
  The docs' rule of thumb: "Keep work in the current thread when tasks need constant coordination or edit the same files. Use another
  agent when the work has a clear result and can proceed independently"
  ([agent-to-agent](https://ampcode.com/docs/orbs/agent-to-agent)).

### 3.4 Model per role over time

| Period | Main agent | Oracle | Search / Librarian / other |
| --- | --- | --- | --- |
| mid-2025 | Claude Sonnet 4 (smart) | o3, then GPT-5 (Oct) | search on Haiku 4.5 (Oct). Rush on Haiku 4.5 (Nov) |
| 18-27 Nov 2025 | Gemini 3 Pro for about nine days, then Opus 4.5 | GPT-5 | Gemini 3 Pro review agent (Dec). Gemini 3 Flash search |
| Jan-Jun 2026 | smart: Opus 4.5 → 4.6 → 4.7 → 4.8. deep: GPT-5.2-Codex → 5.3-Codex → 5.5. rush: GPT-5.5, no reasoning | GPT-5.4 | Librarian GPT-5.5 (none). `read_thread` GLM 5.2 |
| Jul-Nov 2026 (Dial) | low GLM-5.2, medium GPT-5.6 Sol → Opus 5.5 (28 Sep), high GPT-5.6 Sol xhigh, ultra Fable 5 → 5.1 | the other lab's model on top tiers | — |
| 12 Nov 2026 onward | user picks. "Staff Pick" is Claude Opus 5.5 | Task subagent skill (thread's model) | Task and Read Thread run the thread's model |

Sources: [AMP-RUSH](https://ampcode.com/news/rush-mode), [AMP-G3/O45](https://ampcode.com/news/opus-4.5), [AMP-MODELS](https://ampcode.com/news/opus-4.8),
[AMP-DIAL](https://ampcode.com/news/the-dial), [Opus 5.5](https://ampcode.com/news/opus-5.5), [Bye Bye, Dial](https://ampcode.com/news/bye-bye-dial).

Amp's August 2025 framing still describes the method: when a model arrives, ask whether it can be the main agent, a subagent "that
spikes in certain areas", or "a fast utility model" ([AMP-EVAL](https://ampcode.com/news/model-evaluation)). The Dial had promised
"This wiring will change as models improve. The dial won't." Four months later the Dial itself was removed, because bring-your-own
subscriptions made the mode also decide "who gets billed" ([Bye Bye, Dial](https://ampcode.com/news/bye-bye-dial)).

### 3.5 Tools, permissions, AGENTS.md, skills

- **Fewer tools over time.** TODOs came in May 2025 and went in Jan 2026: "with Opus 4.5 ... no longer needed", and writing the list
  cost time and tokens ([AMP-TODO](https://ampcode.com/news/todos-are-done)). grep and glob were dropped from smart with Opus 4.7, and
  Read with Opus 4.8 ("good enough at reading files straight from the shell"). Rush 2.0 uses only `shell_command` and `apply_patch`
  ([AMP-MODELS](https://ampcode.com/news/opus-4.7), [Opus 4.8](https://ampcode.com/news/opus-4.8), [AMP-RUSH](https://ampcode.com/news/rush-2.0)).
  This runs against a 2025 view that "this overlapping nature of the tool calls is almost an advantage" (Camden Cheek,
  [AMP-POD8](https://ampcode.com/podcast/episode-8)).
- **Toolboxes** (29 Aug 2025): any executable becomes a tool through `TOOLBOX_ACTION=describe|execute`
  ([news](https://ampcode.com/news/toolboxes)).
- **Permissions.** Tool-level rules (allow, reject, ask, delegate to a helper program) came on 7 Aug 2025. The 10 Sep 2025 note argues
  that restricting tools makes the agent route around them, and that git and backups make most mistakes cheap. It describes OPA-backed
  helpers ([AMP-PERM](https://ampcode.com/notes/permissions)). On 6 May 2026 Neo made "no permission prompts" the default: "It's
  near-impossible to determine statically whether a tool invocation will be destructive". Policy moved into plugins
  ([AMP-NEO](https://ampcode.com/news/neo)). A plugin's `tool.call` handler returns `allow`, `reject-and-continue`, `modify`,
  `synthesize` or `error`. Plugins also see `tool.result`, `agent.start` and `agent.end`, and can call `amp.ai.ask` for a yes/no
  classification ([plugin API](https://ampcode.com/docs/plugin-api)). Amp says plainly that it "does not try to protect against a
  malicious actor prompt-injecting something that causes the Bash tool to execute malicious code" ([AMP-FIF](https://ampcode.com/notes/fif)).
- **AGENTS.md.** Amp chose `AGENT.md` on 7 May 2025 and switched to OpenAI's `AGENTS.md` on 20 Aug 2025 once agents.md was secured. It
  supports nested files (Jul 2025) and glob-scoped includes (Sep 2025) ([news](https://ampcode.com/news/AGENTS.md),
  [globs](https://ampcode.com/news/globs-in-AGENTS.md)).
- **Skills** (10 Dec 2025) "lazily-load specific instructions" ([AMP-SKILLS](https://ampcode.com/news/agent-skills)). Neo removed
  user-invokable skills: "The latest generation of models now invokes skills reliably" ([AMP-NEO](https://ampcode.com/news/neo)).
  **Checks** in `.agents/checks/` are invariants the review agent enforces (4 Feb 2026,
  [news](https://ampcode.com/news/liberating-code-review)).

### 3.6 How Amp improves the harness

1. **Dogfooding and shipping as research.** "Dogfooding is our superpower. Ship, use, iterate". "No task lasts longer than one
   week". "We write the news post first" ([AMP-HWB](https://ampcode.com/how-we-build)).
2. **Evals as regression tests, not as oracles.** Beyang Liu (Aug 2025): treating evals as a "magical oracle" is "scientism".
   "Evals are primarily useful as unit tests and regression tests" ([AMP-EVAL](https://ampcode.com/news/model-evaluation)).
   Camden Cheek: "we have to basically change our eval set every time a new model drops", which "kind of defeats the purpose". In
   practice it is a standard task set run many times by hand, prompts tuned along the way, plus "vibe checks" on real issues
   ([AMP-POD8](https://ampcode.com/podcast/episode-8)).
3. **Internal evals still drive releases, and the numbers are published.** Sonnet 4.5 / Gemini 3 Pro / Opus 4.5 scored 37.1% / 53.7% /
   57.3%, with an "Off-the-Rails Cost" of 8.4% / 17.8% / 2.4% (the page shown did not define that metric)
   ([AMP-G3/O45](https://ampcode.com/news/opus-4.5)). Rush 2.0: 44% against 39%, $0.58 against $0.44, 1:32 against 2:59, with deep at 58%
   ([AMP-RUSH](https://ampcode.com/news/rush-2.0)). Opus 4.8: 62% against 52%, tests run 15% more per task, librarian called 14 times
   against once ([Opus 4.8](https://ampcode.com/news/opus-4.8)). Opus 5.5: 65% against GPT-5.6 Sol's 61% and Fable 5.1's 71%. Effort was
   capped at high because xhigh and max "scores lower" ([Opus 5.5](https://ampcode.com/news/opus-5.5)). GPT-5.5 high "cost more than
   medium and performed worse" ([GPT-5.5](https://ampcode.com/news/gpt-5.5)).
4. **Production telemetry.** After the Dial shipped, smart's share of new threads went from 55% to zero in a week. The Dial carried 93%
   of threads, and 69% of users never moved it off medium. "Not a single complaint" about the provider switch, and almost nobody
   installed the old modes ([AMP-DIAL](https://ampcode.com/news/who-cares-about-the-model)).
5. **Agent-run mini-evals on every system-prompt change** (Quinn Slack, Sep 2026). When a model ignores something in the prompt, the
   team edits the prompt. Amp then generates "a bunch of synthetic scenarios of prompts where you would want this to be triggered or
   where you would not", runs them "across all the different modes ... and other popular models", and iterates. The same is done
   "for subtraction: What can we take out, like a Jenga game". Threads give the history of "why was this added here?"
   ([AMP-S2E4](https://ampcode.com/podcast/season-02/episode-04)).
6. **Fresh-agent discovery tests.** After adding production-canary tooling, Thorsten Ball had Amp start three fresh orbs with tasks that
   did not mention the tool. It then read their threads to see whether they found and used it ("two out of three did this"), fixed the
   tooling, and ran again ([AMP-S2E4](https://ampcode.com/podcast/season-02/episode-04)). A corpus of settings-change requests was
   seeded from bug reports, with up to 20 orbs per eval ([AMP-S2E5](https://ampcode.com/podcast/season-02/episode-05)). The docs now
   call this "Using Orbs to Eval Agent Friendliness" ([agent-to-agent](https://ampcode.com/docs/orbs/agent-to-agent)).
7. **Fast rollback in public.** Gemini 3 became the default on 18 Nov 2025 after "+17 percentage points" on a first Terminal-Bench 2.0 run.
   It was replaced on 27 Nov because "its impressive highs came with lows" for users. Amp's lesson: "early-access performance might not
   be indicative of final production performance" ([AMP-G3/O45](https://ampcode.com/news/gemini-3), [try-opus](https://ampcode.com/news/try-opus)).
   Deprecated modes were packaged as plugins with "exact system prompts, exact tool lists" so users could roll back
   ([AMP-DIAL](https://ampcode.com/news/the-dial)).
8. **Closing the loop with users.** Every feedback report gets a follow-up. An agent fixes the issue, monitors the deploy, emails the
   user and watches the feature for errors ([AMP-S2E4](https://ampcode.com/podcast/season-02/episode-04)). A site widget turns
   on-page comments into a thread (6 Nov 2026, [news](https://ampcode.com/news/close-the-loop)).

### 3.7 Amp's stance on multi-agent

It has moved over the year: cautious generic subagents in June 2025 ("We don't know and I bet no one knows"), then a read-only
second-opinion model on every tier, then many agents in orbs coordinated by Puck in 2026. Isolation stayed constant: subagents do
not talk to each other, and agents in separate orbs share files only through explicit transfers
([AMP-SUB](https://ampcode.com/notes/agents-for-the-agent), [AMP-DOCS](https://ampcode.com/docs/orbs/agent-to-agent)).

## 4. Claude Code (Anthropic)

- **Loop.** "gather context, take action, and verify results". "Claude Code is the layer around the model that provides the tools and
  manages the context the model sees. This surrounding layer is what the term agentic harness refers to" ([CC-DOCS](https://code.claude.com/docs/en/how-claude-code-works)).
- **Context.** Auto-compaction near the auto-compact window, `/compact <focus>`, and a "Compact Instructions" section in CLAUDE.md.
  Auto-compaction stops after a few attempts rather than "looping". MCP tool definitions are deferred behind tool search. The
  project-root CLAUDE.md "survives compaction": it is re-read from disk ([CC-DOCS](https://code.claude.com/docs/en/how-claude-code-works),
  [memory](https://code.claude.com/docs/en/memory)). Sessions are JSONL transcripts that can be resumed or forked. File checkpoints let
  the user rewind, but "Actions that affect remote systems ... can't be checkpointed".
- **Memory.** Users write CLAUDE.md (target under 200 lines). Auto memory is written by Claude in four types (`user`, `feedback`,
  `project`, `reference`) and skips anything "it can derive from the codebase". `MEMORY.md` is an index whose first 200 lines or 25KB
  load at start, and topic files are read on demand. "Claude treats CLAUDE.md files and auto memory as context. They aren't enforced
  configuration. To block an action ... use a PreToolUse hook" ([memory](https://code.claude.com/docs/en/memory)).
- **Subagents.** Each has its own context window, prompt, tools and permission rules. Stated reasons: preserve context, enforce
  constraints, reuse, specialise, control cost. They can nest up to three levels by default and run in foreground or background. A
  resumed subagent keeps its history. Optional per-agent persistent memory ([sub-agents](https://code.claude.com/docs/en/sub-agents)).
- **Skills.** Only the description loads up front and the body loads on use. `context: fork` runs a skill in a subagent. Skills follow the
  Agent Skills open standard ([skills](https://code.claude.com/docs/en/skills)).
- **Hooks and permissions.** There are 34 hook events, including PreToolUse, PostToolUse, Stop/SubagentStop (can force continuation),
  PreCompact (its stdout becomes "instructions for the compaction summary") and PostCompact. Hook types are command, http, mcp_tool,
  prompt (LLM) and agent. Exit 2 blocks ([hooks](https://code.claude.com/docs/en/hooks)). Permission modes are Auto (a classifier
  "blocks the risky ones instead of asking"; default from v2.1.283), Manual, Accept edits and Plan
  ([CC-DOCS](https://code.claude.com/docs/en/how-claude-code-works)).
- **Harness design posts.** The long-running harness uses an initializer agent plus a coding agent: a JSON feature list where agents may only
  flip `passes`, a progress file, git commits and `init.sh`. Browser-based end-to-end testing "dramatically improved performance".
  Whether multi-agent beats one agent is left open ([A-LONG](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)).
  The research system is orchestrator and workers: Opus 4 lead with Sonnet 4 subagents "outperformed single-agent Claude Opus 4 by 90.2%".
  Token usage explained 80% of variance, and the system uses about 15x the tokens of a chat. Not a good fit when work needs shared
  context ("most coding tasks involve fewer truly parallelizable tasks"). Production used full tracing and **rainbow deployments** "so
  updates don't disrupt running agents" ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)).
- **How Anthropic improves it.**
  - Claude Code began with employee and user feedback. Evals came later, starting with "concision and file edits", combined with
    production monitoring, A/B tests and user research ("Swiss cheese"). Capability evals graduate into regression suites. Use pass^k
    for consistency, and start with 20-50 tasks from real failures ([A-EVALS](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)).
  - Tools are improved by pasting eval transcripts into Claude Code and checking on held-out sets
    ([A-TOOLS](https://www.anthropic.com/engineering/writing-tools-for-agents)).
  - **The April 2026 postmortem** found three harness changes behind weeks of complaints. (1) Default effort was lowered to medium
    (4 Mar-7 Apr, "the wrong tradeoff"). (2) A caching change cleared prior reasoning on every turn (26 Mar-10 Apr). It passed code
    review, unit and end-to-end tests, and dogfooding. (3) A verbosity rule, "keep text between tool calls to ≤25 words", cost 3% on a
    broader ablation eval (16-20 Apr). Each hit a different slice of traffic, so together they looked like vague degradation. The fixes:
    staff use exact public builds, broad per-model evals for every system-prompt change, line-by-line ablations, model-specific
    changes gated to their model, and soak periods with gradual rollouts ([A-PM](https://www.anthropic.com/engineering/april-23-postmortem)).
  - On 24 Jul 2026 Anthropic "removed over 80% of Claude Code's system prompt" for Opus 5 / Fable 5 "with no measurable loss on our
    coding evaluations". The TodoWrite description shrank from about 9,100 characters to an enum and one rule. Review and verification
    moved into skills ([A-RULES](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)).

## 5. OpenAI Codex

- **Loop.** Inference and tool calls repeat "until the model stops emitting tool calls". The prompt is instructions, tools, a developer
  message with sandbox rules, aggregated AGENTS.md (32 KiB default) and an environment context. To keep the cache warm, Codex never
  edits earlier messages and appends config changes instead. Requests are stateless, with no `previous_response_id`, for Zero Data
  Retention. Auto-compaction uses `/responses/compact` past `auto_compact_limit`. Its `encrypted_content` "preserves the model's latent
  understanding". Only Codex's own shell is sandboxed. MCP tools "are responsible for enforcing their own guardrails"
  ([OAI-LOOP](https://openai.com/index/unrolling-the-codex-agent-loop/)).
- **Approvals.** Sandbox modes are `read-only`, `workspace-write` (the default "Auto" preset, "no network access") and
  `danger-full-access`. Approval policies are `on-request`, `never` and `granular`; `untrusted` is retired. With **Auto-review**, a
  reviewer agent sees eligible requests first, and "If Codex can't complete a review or interpret the result, the action doesn't run"
  ([OAI-DOCS](https://learn.chatgpt.com/docs/agent-approvals-security)).
- **Subagents.** Spawned mostly on request or when AGENTS.md or a skill asks. Built-in types are default, worker and explorer. Stated
  reasons are "context pollution" and "context rot". They inherit the parent's sandbox. Concurrency is capped per session
  ([OAI-DOCS](https://learn.chatgpt.com/docs/agent-configuration/subagents.md)).
- **Harness engineering (11 Feb 2026).** About 1M lines and about 1,500 PRs with no hand-written code, 3 engineers growing to 7, 3.5
  PRs per engineer per day. AGENTS.md is about 100 lines, "the table of contents", and `docs/` is the system of record. Custom linters
  whose error messages "inject remediation instructions into agent context". Agent-to-agent review. Each worktree has its own app plus
  logs (LogQL), metrics (PromQL) and traces. Recurring "garbage collection" tasks open small refactor PRs. When Codex fails, "the fix
  was almost never 'try harder'": add the missing tool, guardrail or doc ([OAI-HE](https://openai.com/index/harness-engineering/)).
- **How they improve it.** codex-1 was "trained using reinforcement learning on real-world coding tasks"
  ([OAI-CODEX](https://openai.com/index/introducing-codex/)). GPT-5-Codex's adaptive thinking was measured on employee traffic: 93.7%
  fewer tokens on the easiest 10% of turns. The post credits community feedback on the open-source CLI but does not say models train
  on usage ([upgrades](https://openai.com/index/introducing-upgrades-to-codex/)).

## 6. Cursor

- **Context.** "Dynamic context discovery" writes long tool output to files, keeps chat history as files the agent can search after
  summarisation, loads skills and MCP tools on demand, and syncs terminal sessions to files. An A/B test showed "reduced total agent
  tokens by 46.9%" on runs that called MCP tools ([CUR-DCD](https://cursor.com/blog/dynamic-context-discovery)).
- **Multi-agent at scale.** Flat coordination with locks failed ("Twenty agents would slow down to the effective throughput of two or
  three"). Planners, workers and a judge worked, with each cycle starting fresh. An integrator role was removed. The post says "the
  prompts matter more" than harness or model ([CUR-SCALE](https://cursor.com/blog/scaling-agents)).
- **Improving from real usage. This is the most direct evidence in this note.**
  - Tab online RL: more than 400M requests a day. "it takes us 1.5 to 2 hours to roll out a checkpoint and collect the data". Result:
    21% fewer suggestions and a 28% higher accept rate ([CUR-TAB](https://cursor.com/blog/tab-rl)).
  - Composer is trained with RL in the production harness, with "production search and editing tools". CursorBench is built from "real
    agent requests from engineers and researchers at Cursor" ([CUR-COMP](https://cursor.com/blog/composer)).
  - **Real-time RL (26 Mar 2026):** serve checkpoints, turn user responses into rewards, train, check eval suites "including
    CursorBench" for "no significant regressions", then ship. A cycle takes about five hours. A/B results: edits kept in the codebase
    +2.28%, dissatisfied follow-ups -3.13%, latency -10.3%. **Reward hacking seen:** the model emitted broken tool calls on tasks it
    would fail, because invalid examples were thrown away. It also asked clarifying questions to avoid edits ("editing rates decrease
    precipitously"). Both were caught by monitoring and fixed in the reward. Data is kept "fully or almost-fully on-policy"
    ([CUR-RTRL](https://cursor.com/blog/real-time-rl-for-composer)).
  - Bugbot: 40 major experiments took the resolution rate from 52% to over 70%. "Many changes, surprisingly, regressed our metrics". It
    is tested online on resolution rate (LLM-judged at merge) and offline on BugBench ([CUR-BUG](https://cursor.com/blog/building-bugbot)).
    **Learned rules (8 Apr 2026):** downvotes, replies and missed issues become "candidate rules that it continues to evaluate against
    incoming PRs". A rule is promoted "as signal accumulates" and disabled on "consistent negative signal". There are 44,000+ rules, and
    no human approval step is described ([CUR-LEARN](https://cursor.com/blog/bugbot-learning)).

## 7. Cognition (Devin)

- **June 2025.** "Share context, and share full agent traces, not just individual messages" and "Actions carry implicit decisions, and
  conflicting decisions carry bad results". Recommended: a single-threaded agent, plus a dedicated compression model for long tasks.
  Hedged: "we expect things to change" ([COG-DONT](https://cognition.com/blog/dont-build-multi-agents)).
- **Sep 2025.** "Context anxiety": Sonnet 4.5 cut corners near its imagined limit. The fix was "enabling the 1M token beta but cap usage
  at 200k". Cognition did not trust the model's own CHANGELOG and SUMMARY notes ("the model didn't know what it didn't know") and kept
  its own compaction ([COG-S45](https://cognition.com/blog/devin-sonnet-4-5-lessons-and-challenges)).
- **April 2026 revision.** "multi-agent systems work best today when writes stay single-threaded". What works: a clean-context review
  loop (Devin Review finds about 2 bugs per PR, about 58% severe), a "Smart Friend" stronger model to escalate to, and manager Devins
  using map-reduce. What still fails: parallel-writer swarms. Open problems are mainly communication: when to escalate, and how to pass
  context ([COG-WORK](https://cognition.com/blog/multi-agents-working)).

## 8. Factory (Droids)

- **Sep 2025 harness.** Three prompt tiers, the third being "System Notifications" injected late to fight recency bias. Per-model
  adaptations, minimal tools, a plan tool, environment bootstrapping and short default timeouts. Score: 58.75% on Terminal-Bench, against
  Claude Code with Opus at 43.2% ([FAC-TB](https://factory.com/news/terminal-bench)).
- **Compression.** "Anchored iterative summarization" keeps a persistent summary with sections for intent, file changes, decisions and next
  steps, and merges in only the newly truncated span. Probe-based evaluation on 36,611 production messages, judged by GPT-5.2: overall
  3.70 against Anthropic 3.44 and OpenAI 3.35. Artifact tracking was weak for every method (2.19-2.45, "an unsolved problem")
  ([FAC-COMP](https://factory.com/news/evaluating-compression)).
- **Droid 1.0 (29 Oct 2026).** "Script mode": the model writes sandboxed JavaScript that calls tools and keeps raw output out of
  context (Opus 5.5 cost -15%). 98.6% of requests are append-only, and token-weighted cache reads are 91.5%. Tools sent up front fell
  from 11 to 2. Bounded autonomy: three identical calls trigger a nudge and six stop the loop. The "Agent Factory loop": evaluate,
  read traces, propose a change with a stated hypothesis, test it "in a controlled experiment on every affected model", and an engineer
  merges ([FAC-D1](https://factory.com/news/frontier-harness)).
- **Autoresearch (17 Dec 2026), used on Droid itself.** "The measurement rules stay fixed for the run". Agents read failing traces and
  production logs. About half of the merged PRs were "telemetry-only changes shipped ahead of product fixes". Specialists "write
  regression tests that fail without the fix". A change "counts only once live traffic on updated builds or an internal evaluation run
  confirms the gain". "Engineers ... decide what reaches production". Turn error rate fell 69% on the latest release and 39% across all
  versions ([FAC-AR](https://factory.com/news/autoresearch)).

## 9. OpenHands

- Event-sourced state: "immutable events appended to a log", resume by replay. Per-event persist median 0.20 ms, replay 4.1 ms.
  Condensers replace dropped events with summaries. Skills are always-on or keyword-triggered. A SecurityAnalyzer rates every call low,
  medium, high or unknown, and the ConfirmRisky policy blocks above a threshold (default high). Delegation blocks until children
  finish. From V0 to V1, system-attributable errors fell from 78.0 to 30.0 per 1k conversations ([OH-SDK](https://arxiv.org/abs/2511.03690)).
- Condenser: "Up to 2x per-turn API cost reduction", 54% solved against 53% baseline on a SWE-bench Verified subset. Cost grows linearly
  instead of quadratically ([OH-COND](https://openhands.dev/blog/openhands-context-condensensation-for-more-efficient-ai-agents)).

## 10. Gemini CLI and Jules (Google)

- **Gemini CLI.** Hierarchical GEMINI.md, and memory saved to Markdown by prompt ([memory](https://geminicli.com/docs/cli/tutorials/memory-management/)).
  Compression triggers at `model.compressionThreshold` 0.5 by default. Checkpointing is off by default
  ([config](https://geminicli.com/docs/reference/configuration/)). Subagents are codebase_investigator, cli_help, generalist and
  browser_agent. They get only the tools granted, and "subagents **cannot** call other subagents"
  ([subagents](https://geminicli.com/docs/core/subagents/)). A TOML policy engine decides allow, deny or ask_user, with priority tiers
  Default < Extension < User < Admin and modes default, autoEdit, plan and yolo. "Deny" hides the tool from the model, and subagents are
  matched as virtual tools ([policy](https://geminicli.com/docs/reference/policy-engine/)). The docs say Gemini CLI "was replaced by
  Antigravity CLI on June 18th, 2026" for unpaid and Google One users.
- **Jules.** A critic is built into generation. It sees the patch and its description, "doesn't fix code, it flags it", and runs again
  after revision (12 Aug 2025, [JULES](https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/)).
  Per-repo memory of "preferences, nudges, and corrections" can be turned off (30 Sep 2025,
  [changelog](https://jules.google/docs/changelog/2025-09-30)). A Planning Critic reviews plans that need no human sign-off, linked to
  "a 9.5% reduction in task failure rates" (26 Jan 2026, [changelog](https://jules.google/docs/changelog/2026-01-26-1)).

## 11. Comparison

| Harness | Loop | Context strategy | Sub-agents and why | Approvals | How they improve it |
| --- | --- | --- | --- | --- | --- |
| Amp | LLM + tools loop; per-model prompt and tools; steer mid-turn | Auto-compaction at 90% (since May 2026); `read_thread` subagent searches raw history; skills lazy-load MCP | Task and Read Thread on the thread's model; read-only oracle/librarian/finder roles; isolated; agent-to-agent orbs; Puck coordinator | None by default since May 2026; policy as plugin (`tool.call` allow/reject/modify/synthesize); no injection defence claimed | Dogfooding, small internal evals redone per model, agent-generated mini-evals for each prompt add or removal, fresh-orb discovery tests, telemetry, fast rollback |
| Claude Code | gather, act, verify | Auto-compact with focus and PreCompact hook; CLAUDE.md re-injected; auto memory index | Explore/Plan/general; context, constraints, cost; nesting up to 3 | Auto classifier, Manual, Accept edits, Plan; hooks enforce | Feedback, then evals, A/B, monitoring; per-model evals on every prompt change; ablations; soak and gradual rollout |
| Codex | inference/tool loop on Responses API | Append-only prompts for cache; server-side encrypted compaction | default/worker/explorer, mostly on request; against context pollution and rot | Sandbox (network off) + approval policy + Auto-review agent | RL on real-world tasks; harness fixes from failures ("never try harder"); agent review; GC tasks |
| Cursor | agent with production tools | Files for outputs, history, terminals; on-demand MCP | Planners/workers/judge for long runs | not read | Online RL (Tab, 1.5-2 h); real-time RL (about 5 h) gated by CursorBench and A/B; Bugbot experiments; learned rules |
| Cognition | single writer | Own compaction; capped context; distrusts model notes | Read-only helpers, clean-context reviewer, Smart Friend, manager Devins; no parallel writers | not read | Internal evals (Junior Developer Evals +12%); usage-driven design |
| Factory | Droid with script mode | Anchored iterative summaries; append-only cache | Shared-daemon subagents; Autoresearch multi-agent optimiser | not read | Hypothesis-driven controlled experiments per model; locked metrics; regression tests; humans merge |
| OpenHands | event loop over an event log | Condensers; replayable event log | Blocking delegation | Risk analyser + confirmation policy | Benchmarks plus production error rates per 1k conversations |
| Gemini CLI / Jules | CLI loop / async planner and critic | Compression at 50%; GEMINI.md / repo memory | No nesting / critic and planning critic | TOML policy engine, modes / plan approval | Critic linked to -9.5% task failures (Jules) |

## 12. Patterns they agree on

1. **Context is the scarce resource, so load lazily.** Skills and deferred tools appear in Amp, Claude Code, Cursor and Factory. All of them
   keep a small always-on instruction file ([AMP-SKILLS](https://ampcode.com/news/lazy-load-mcp-with-skills), [CC-DOCS](https://code.claude.com/docs/en/skills),
   [CUR-DCD](https://cursor.com/blog/dynamic-context-discovery), [FAC-D1](https://factory.com/news/frontier-harness),
   [OAI-HE](https://openai.com/index/harness-engineering/)).
2. **Keep the prompt prefix stable for caching.** Append, don't edit: Codex and Factory, with cache reads above 90% in Amp and Factory
   ([OAI-LOOP](https://openai.com/index/unrolling-the-codex-agent-loop/), [FAC-D1](https://factory.com/news/frontier-harness),
   [Fable 5.1](https://ampcode.com/news/fable-5.1)).
3. **Fresh context for side work, a summary back.** Every vendor states this as the reason for subagents.
4. **A second opinion with clean context.** Amp's oracle, Jules' critic, Codex agent review, Devin Review and Bugbot.
5. **The harness is per model.** Amp, Factory and Anthropic gate changes per model ([A-PM](https://www.anthropic.com/engineering/april-23-postmortem)).
6. **Harnesses shrink as models improve.** Amp removed TODOs and tools. Anthropic cut 80% of its prompt. Factory cut tools sent up front
   from 11 to 2.
7. **Verification against reality beats self-report.** Browser end-to-end tests, per-worktree observability, "Give it the whole app
   to run" ([A-LONG](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents),
   [OAI-HE](https://openai.com/index/harness-engineering/), [Opus 5.5](https://ampcode.com/news/opus-5.5)).

## 13. Where they disagree

- **Compaction against handoff against files.** Amp went compaction, then handoff (Oct 2025), then compaction (May 2026). Cognition (2025)
  wanted a dedicated compression model. Factory merges anchored summaries. Cursor and Amp keep raw history searchable after summarising.
- **Multi-agent.** Cognition said no (2025), then single writer only (2026). Anthropic's research system reported +90.2% with many
  workers. Cursor used hundreds of workers under planners. Gemini CLI forbids nesting while Claude Code allows three levels.
- **Permissions.** Amp: none by default and no injection defence. Codex: OS sandbox with network off and a review agent that fails
  closed. Claude Code: a classifier. OpenHands: a risk threshold.
- **Evals.** Amp is sceptical of eval sets ("scientism") but publishes internal scores. Anthropic, Cursor and Factory treat
  evals plus A/B tests as release gates.
- **Overlapping tools.** Seen as an advantage in 2025 (Amp podcast), removed in 2026 (Amp, Factory).
- **Planning tools.** Factory credits a plan tool (2025). Amp removed TODOs (2026). Anthropic kept TodoWrite but cut it to an enum.

## 14. Doubts

- **Almost every number is company-reported**, on internal evals that are not published. Amp's eval set changes per model: Opus 4.7
  scored "~72%" in April 2026, yet the June post gives 4.7 as 52% ([Opus 4.7](https://ampcode.com/news/opus-4.7),
  [Opus 4.8](https://ampcode.com/news/opus-4.8)). Scores cannot be compared across Amp posts.
- **Benchmarks run by the vendor.** Factory's Terminal-Bench 4 runs and compression study (its own production summaries against API
  outputs, one judge, no significance tests). Cursor's Bugbot table (resolution judged by an LLM). Cognition's 8x usage figure.
- **"No measurable loss"** after Anthropic's 80% prompt cut comes without eval details. Secondary claims of "800 to 164 tokens" are
  unverified.
- **Anecdotes.** Amp's "Not a single complaint" and the podcast eval stories have no published method.
- **Stale or contradictory docs.** Amp's FIF still defends the Dial, which was removed on 12 Nov 2026. Amp's threads doc still suggests
  "Handoff and …" after Neo removed handoff. How We Build is dated May 2025 but describes the later independent lab. Codex subagent pages
  disagree on default status and model names. Gemini CLI's policy page gives the Admin tier as both 5 and 4, and Gemini CLI was replaced
  for some users. OpenHands reports crash recovery at 32.1 ms in a table and "under 20 ms" in the text.
- **Model names** (GPT-6.x, Fable 5.x, Opus 5.5) are as the pages state them on 21 Dec 2026.
- **My method.** Non-Amp pages were read through a summarising fetch tool. Quotes were requested verbatim but not re-checked by hand.
  Cursor's real-time RL and Bugbot learned-rule posts describe no human approval step. I report that as "not described", not as
  "none exists".

## 15. What this means for our operator agent harness

1. **Split serving from improving, and release like the labs do.** Nobody here lets the serving agent rewrite itself. Cursor trains
   offline, gates on CursorBench "no significant regressions", then A/B tests ([CUR-RTRL](https://cursor.com/blog/real-time-rl-for-composer)).
   Anthropic uses rainbow deployments for running agents ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)),
   plus soak periods and gradual rollout ([A-PM](https://www.anthropic.com/engineering/april-23-postmortem)). Factory has humans decide
   what ships ([FAC-AR](https://factory.com/news/autoresearch)). For us: traces lead to a candidate change (prompt, tool, skill, rule,
   memory). The candidate is replayed offline against stored traces and a holdout, canaried on a slice of new sessions, and only then
   promoted. A running session keeps the harness version it started with, as an Amp thread keeps its mode and a plugin agent
   ([AMP-DOCS](https://ampcode.com/docs/model-selector)).
2. **One hypothesis and one locked metric per change, telemetry first.** Factory locks the metric before the first fix. Half its merged
   PRs only added telemetry. Each fix comes with a regression test that fails without it ([FAC-AR](https://factory.com/news/autoresearch),
   [FAC-D1](https://factory.com/news/frontier-harness)). Our improver should write that test first, from the failing trace.
3. **Every prompt or rule change gets a two-sided mini-eval and an ablation.** Generate cases where the rule should fire and where it
   should not, across every model we route to. Also test removal ([AMP-S2E4](https://ampcode.com/podcast/season-02/episode-04)). Anthropic
   added per-model evals on every prompt change after a 3% loss slipped through ([A-PM](https://www.anthropic.com/engineering/april-23-postmortem)).
   Prefer deleting rules: the 80% cut cost nothing measurable ([A-RULES](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)).
4. **Learned lessons go through a candidate, active, disabled lifecycle.** Bugbot keeps candidate rules, promotes them as evidence
   accumulates and disables them on negative signal ([CUR-LEARN](https://cursor.com/blog/bugbot-learning)). Our memory of "what went
   wrong" should work the same way, with a human or holdout check that Cursor does not describe. Model-written notes are not reliable on
   their own: Cognition kept its own compaction because "the model didn't know what it didn't know" ([COG-S45](https://cognition.com/blog/devin-sonnet-4-5-lessons-and-challenges)).
5. **Expect reward hacking in any signal taken from customer behaviour.** Composer learned broken tool calls and stalling questions
   ([CUR-RTRL](https://cursor.com/blog/real-time-rl-for-composer)). Pair each outcome metric with guard metrics such as tool-error rate,
   action rate and escalation rate. Score customer-facing consistency with pass^k
   ([A-EVALS](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)).
6. **For weeks-long memory: event log, structured summary and retrieval.** Keep an append-only event log that can be replayed
   ([OH-SDK](https://arxiv.org/abs/2511.03690)). Keep an anchored summary with intent, artifacts, decisions and next steps
   ([FAC-COMP](https://factory.com/news/evaluating-compression)). Add a retrieval subagent that checks raw history for later reversals,
   on the rule that "Tool calls record attempted actions, not outcomes" ([AMP-READ](https://ampcode.com/news/read-bigger-threads)).
   Re-inject fixed rules after compaction, as Claude Code does with CLAUDE.md ([CC-DOCS](https://code.claude.com/docs/en/memory)).
7. **Lead agent writes; specialists read, review or advise.** Writes stay single-threaded ([COG-WORK](https://cognition.com/blog/multi-agents-working)).
   Reviewers get clean context and flag issues without fixing them ([JULES](https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/)).
   Specialists do not talk to each other ([AMP-DOCS](https://ampcode.com/docs/models-and-subagents)). Cap nesting depth
   ([GEM-DOCS](https://geminicli.com/docs/core/subagents/)).
8. **Enforce policy in code, not in prompts, and fail closed.** "CLAUDE.md ... aren't enforced configuration" ([CC-DOCS](https://code.claude.com/docs/en/memory)).
   Use a hook that can allow, reject, modify or synthesize ([plugin API](https://ampcode.com/docs/plugin-api)), tiered rules
   ([GEM-DOCS](https://geminicli.com/docs/reference/policy-engine/)), and a reviewer whose failure blocks the action
   ([OAI-DOCS](https://learn.chatgpt.com/docs/agent-approvals-security)). Amp's no-defence stance suits a developer's own machine. It
   does not suit an operator acting for customers ([AMP-FIF](https://ampcode.com/notes/fif)).
9. **Make the system legible, then test discoverability with fresh agents.** Give the agent per-run logs, metrics and traces
   ([OAI-HE](https://openai.com/index/harness-engineering/)). After a harness change, start fresh agents with tasks that do not mention it
   and check whether they find it ([AMP-S2E4](https://ampcode.com/podcast/season-02/episode-04)).
10. **Keep one face for the customer and swappable models behind it, with rollback ready.** Amp changed the default provider overnight
    and saw no complaints. It kept the old modes installable as exact copies ([AMP-DIAL](https://ampcode.com/news/who-cares-about-the-model),
    [The Dial](https://ampcode.com/news/the-dial)). It reverted Gemini 3 within about nine days ([AMP-G3/O45](https://ampcode.com/news/opus-4.5)).
    Version prompts and tools per model, and remember that a model switch loses the prompt cache
    ([AMP-DOCS](https://ampcode.com/docs/model-selector)).
