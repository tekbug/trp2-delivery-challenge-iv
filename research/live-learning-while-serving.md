# Learning while serving: what an agent can safely learn live, per user, per conversation and about its environment

Read on 22 December 2026 from papers (arXiv abstract pages and, where marked, their HTML bodies), first-party docs and first-party
posts. No secondary write-up is relied on for a claim. Numbers are copied exactly; where a number is my own arithmetic it says so.
Each claim names a source alias; section 2 has the links.

The question: what can an LLM agent system safely learn *while it is serving*, per user, per conversation and about its environment,
with what evidence, at what cost, and with which documented failures? Offline prompt optimisation, self-modifying code, gating
statistics and progressive delivery are covered by the other notes in this folder and are left out here.

## 1. In one paragraph

Everything that is documented as learning *during* serving in production is memory, not weights: Adaption writes per-user,
per-stack memory in the background after each response (AD-IS), and so do Mem0, Zep, Letta, LangMem and Anthropic's memory tool.
The field has converged on one write discipline: append the new fact and mark what it supersedes, instead of overwriting.
Zep sets an invalid-time on the old edge (ZEP). Mem0's graph variant marks relations invalid (MEM0). Adaption marks what was
superseded (AD-MEM). Mem0 dropped UPDATE and DELETE altogether in 2026 because that step "was where context got destroyed" (MEM0-26).
The gains are real, but every benchmark number is vendor-run and the numbers contradict each other: Mem0 on LongMemEval is
reported as 71.6% (by Adaption), 67.8% and then 94.4% (by Mem0 itself). The strongest independent warning is about *what* gets
written. Writing every experience made four agents worse than no learning at all, while a strict filter on what is added made them
better by 15 to 25 points (EXPF). Live memory is also the easiest door for an attacker. In a Microsoft red-team case study, one
poisoned email succeeded 4 times in 10, and over 80% once the agent was told to check its memory (MS-TAX). MINJA plants memories
through ordinary queries alone, with a 98.2% injection rate (MINJA). Defences exist, but each one published so far has been beaten
by the next attack (AMG, FARMA). Changing weights while serving works on puzzles: per-task LoRA test-time training took ARC from
18.3% to 47.1% (TTT-ARC). But it costs about 12 A100-hours per 100 tasks, and fine-tuning on new facts cut held-out NaturalQuestions F1 by 89% (full
fine-tuning) or 71% (LoRA) (SMF). The only production case found that learns weights from live traffic, Cursor Tab, ships them
as discrete checkpoints every 1.5 to 2 hours (CURSOR). Knowledge that predicts something the environment will later confirm is the
one kind that checks itself. WALL-E discards any learned rule that mispredicts a real transition (WALLE). ASI keeps a skill only if
re-running the task with it succeeds and every call changes the environment (ASI). Such knowledge can be applied at once. Anything
that changes behaviour for other users needs a gate.

## 2. Sources

| Alias | Title | Author / org | Date | Link | Read |
| --- | --- | --- | --- | --- | --- |
| AD-MEM | Better Agent Memory Starts Before Retrieval | B. Jagatha, S. Roy (Adaption) | 13 Aug 2026 | <https://adaptionlabs.ai/blog/agent-memory-write-time> | full |
| AD-IS | Inference Stacks: key concepts | Adaption docs | live 22 Dec 2026 | <https://docs.adaptionlabs.ai/inference-stacks/key-concepts/> | full |
| MEM0 | Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory (arXiv 2504.19413) | P. Chhikara, D. Khant, S. Aryan, T. Singh, D. Yadav | 28 Apr 2025 | <https://arxiv.org/abs/2504.19413> | abstract and body (v1 HTML) |
| MEM0-26 | Mem0: the token-efficient memory algorithm | D. Yadav (Mem0) | 16 Apr 2026, updated 28 Sep 2026 | <https://mem0.ai/blog/mem0-the-token-efficient-memory-algorithm> | full |
| MEM0-RES | Mem0 research page | Mem0 | 17 Dec 2026 | <https://mem0.ai/research> | full |
| MEMGPT | MemGPT: Towards LLMs as Operating Systems (arXiv 2310.08560) | C. Packer, S. Wooders, K. Lin, V. Fang, S. G. Patil, I. Stoica, J. E. Gonzalez | 12 Oct 2023 | <https://arxiv.org/abs/2310.08560> | abstract |
| LETTA-BL | Memory blocks | Letta docs | live 22 Dec 2026 | <https://docs.letta.com/guides/agents/memory-blocks> | full |
| LETTA-DR | Sleep-time agents / dreaming | Letta docs | live 22 Dec 2026 | <https://docs.letta.com/guides/agents/architectures/sleeptime> | full |
| LETTA-FS | Benchmarking AI Agent Memory: Is a Filesystem All You Need? | Letta | Aug 2025 | <https://www.letta.com/blog/benchmarking-ai-agent-memory/> | full (fetch tool refused with HTTP 403; read in a browser) |
| AMEM | A-MEM: Agentic Memory for LLM Agents (arXiv 2502.12110) | W. Xu, Z. Liang, K. Mei, H. Gao, J. Tan, Y. Zhang | 17 Feb 2025 (v11 8 Oct 2025) | <https://arxiv.org/abs/2502.12110> | abstract |
| ZEP | Zep: A Temporal Knowledge Graph Architecture for Agent Memory (arXiv 2501.13956) | P. Rasmussen, P. Paliychuk, T. Beauvais, J. Ryan, D. Chalef | 20 Jan 2025 | <https://arxiv.org/abs/2501.13956> | abstract and body |
| ZEP-RB | Lies, Damn Lies, & Statistics: Is Mem0 Really SOTA in Agent Memory? | D. Chalef, P. Rasmussen (Zep) | 6 May 2025 | <https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/> | full |
| LANGMEM | LangMem conceptual guide | LangChain | live 22 Dec 2026 | <https://langchain-ai.github.io/langmem/concepts/conceptual_guide/> | full |
| ANT-MT | Memory tool | Anthropic docs | live 22 Dec 2026 | <https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool> | full |
| ANT-CAM | The components of agent memory | L. Martin (Anthropic) | 6 Nov 2026 | <https://www.anthropic.com/research/components-of-agent-memory> | full |
| LME | LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory (arXiv 2410.10813) | D. Wu, H. Wang, W. Yu, Y. Zhang, K.-W. Chang, D. Yu | 14 Oct 2024 (v2 4 Mar 2025) | <https://arxiv.org/abs/2410.10813> | abstract and body |
| LOCOMO | Evaluating Very Long-Term Conversational Memory of LLM Agents (arXiv 2402.17753) | A. Maharana, D.-H. Lee, S. Tulyakov, M. Bansal, F. Barbieri, Y. Fang | 27 Feb 2024 | <https://arxiv.org/abs/2402.17753> | abstract |
| SLEEP | Sleep-time Compute: Beyond Inference Scaling at Test-time (arXiv 2504.13171) | K. Lin, C. Snell, Y. Wang, C. Packer, S. Wooders, I. Stoica, J. E. Gonzalez | 17 Apr 2025 | <https://arxiv.org/abs/2504.13171> | abstract |
| EXPF | How Memory Management Impacts LLM Agents: An Empirical Study of Experience-Following Behavior (arXiv 2505.16067) | Z. Xiong, Y. Lin, W. Xie, P. He, Z. Liu, J. Tang, H. Lakkaraju, Z. Xiang | 21 May 2025 (v2 10 Oct 2025) | <https://arxiv.org/abs/2505.16067> | abstract and body |
| RBANK | ReasoningBank: Scaling Agent Self-Evolving with Reasoning Memory (arXiv 2509.25140) | S. Ouyang, J. Yan, + 15 (ICLR 2026) | 29 Sep 2025 (v2 16 Mar 2026) | <https://arxiv.org/abs/2509.25140> | abstract and body |
| DC | Dynamic Cheatsheet: Test-Time Learning with Adaptive Memory (arXiv 2504.07952) | M. Suzgun, M. Yuksekgonul, F. Bianchi, D. Jurafsky, J. Zou | 10 Apr 2025 | <https://arxiv.org/abs/2504.07952> | abstract |
| MS-TAX | Taxonomy of Failure Mode in Agentic AI Systems (whitepaper) | P. Bryan, G. Severi, + 26 (Microsoft AI Red Team) | Apr 2025 (date of Microsoft's post announcing it) | [PDF](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/final/en-us/microsoft-brand/documents/Taxonomy-of-Failure-Mode-in-Agentic-AI-Systems-Whitepaper.pdf) | case study and mitigations (text extracted from the PDF) |
| MS-TAX2 | Updating the taxonomy of failure modes in agentic AI systems: what a year of red teaming taught us | Microsoft AI Red Team | 4 Jun 2026 | <https://microsoft.com/en-us/security/blog/2026/06/04/updating-taxonomy-failure-modes-agentic-ai-systems-year-red-teaming-taught-us> | full |
| SPAI | Spyware Injection Into Your ChatGPT's Long-Term Memory (SpAIware) | J. Rehberger (Embrace The Red) | 20 Sep 2024 | <https://embracethered.com/blog/posts/2024/chatgpt-macos-app-persistent-data-exfiltration/> | full |
| MINJA | Memory Injection Attacks on LLM Agents via Query-Only Interaction (arXiv 2503.03704) | S. Dong, S. Xu, P. He, Y. Li, J. Tang, T. Liu, H. Liu, Z. Xiang | 5 Mar 2025 (v5 12 Feb 2026) | <https://arxiv.org/abs/2503.03704> | abstract and body |
| APOIS | AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases (arXiv 2407.12784) | Z. Chen, Z. Xiang, C. Xiao, D. Song, B. Li | 17 Jul 2024 | <https://arxiv.org/abs/2407.12784> | abstract |
| EHRPOIS | Memory Poisoning Attack and Defense on Memory Based LLM-Agents (arXiv 2601.05504) | B. Devarangadi Sunil, I. Sinha, P. Maheshwari, S. Todmal, S. Mallik, S. Mishra | 9 Jan 2026 | <https://arxiv.org/abs/2601.05504> | abstract |
| AMG | A-MemGuard: A Proactive Defense Framework for LLM-Based Agent Memory (arXiv 2510.02373) | Q. Wei, T. Yang, Y. Wang, X. Li, L. Li, Z. Yin, Y. Zhan, T. Holz, Z. Lin, X. Wang | 29 Sep 2025 | <https://arxiv.org/abs/2510.02373> | abstract |
| FARMA | Your Agent's Memories Are Not Its Own: Forged Reasoning Attacks on LLM Agent Memory and Defenses (arXiv 2607.05029) | N. Karamchandani, P. Nagasubramaniam, S. Zhu, D. Wu | 6 Jul 2026 | <https://arxiv.org/abs/2607.05029> | abstract |
| MEMFORM | MemForm: Benchmarking Memory Formation Poisoning in LLM Agents (arXiv 2610.14431) | H. Pan, P. Shao, Y. Ma, Y. Jin, N. Zhai, X. Wang, X. Yang | 10 Oct 2026 (v2 5 Nov 2026) | <https://arxiv.org/abs/2610.14431> | abstract |
| SPOT | Defending Against Indirect Prompt Injection Attacks With Spotlighting (arXiv 2403.14720) | K. Hines, G. Lopez, M. Hall, F. Zarfati, Y. Zunger, E. Kiciman | 20 Mar 2024 | <https://arxiv.org/abs/2403.14720> | abstract |
| CAMEL | Defeating Prompt Injections by Design (arXiv 2503.18813) | E. Debenedetti, I. Shumailov, T. Fan, J. Hayes, N. Carlini, D. Fabian, C. Kern, C. Shi, A. Terzis, F. Tramèr | 24 Mar 2025 (v2 24 Jun 2025) | <https://arxiv.org/abs/2503.18813> | abstract |
| TTT20 | Test-Time Training with Self-Supervision for Generalization under Distribution Shifts (arXiv 1909.13231, ICML 2020) | Y. Sun, X. Wang, Z. Liu, J. Miller, A. A. Efros, M. Hardt | 29 Sep 2019 (v3 1 Jul 2020) | <https://arxiv.org/abs/1909.13231> | abstract |
| TTT-NN | Test-Time Training on Nearest Neighbors for Large Language Models (arXiv 2305.18466, ICLR) | M. Hardt, Y. Sun | 29 May 2023 (v3 2 Feb 2024) | <https://arxiv.org/abs/2305.18466> | abstract |
| TTT-ARC | The Surprising Effectiveness of Test-Time Training for Abstract Reasoning (v1); retitled "...for Few-Shot Learning" in v2 (arXiv 2411.07279) | E. Akyürek, M. Damani, A. Zweiger, L. Qiu, H. Guo, J. Pari, Y. Kim, J. Andreas | 11 Nov 2024 (v2 25 Mar 2025) | <https://arxiv.org/abs/2411.07279> | abstracts of v1 and v2, v2 body |
| TTT-LAYER | Learning to (Learn at Test Time): RNNs with Expressive Hidden States (arXiv 2407.04620) | Y. Sun, X. Li, K. Dalal, + 9 | 5 Jul 2024 (v4 31 Aug 2025) | <https://arxiv.org/abs/2407.04620> | abstract |
| TLM | Test-Time Learning for Large Language Models (arXiv 2505.20633, ICML 2025) | J. Hu, Z. Zhang, G. Chen, X. Wen, C. Shuai, W. Luo, B. Xiao, Y. Li, M. Tan | 27 May 2025 | <https://arxiv.org/abs/2505.20633> | abstract |
| TTRL | TTRL: Test-Time Reinforcement Learning (arXiv 2504.16084) | Y. Zuo, K. Zhang, + 14 | 22 Apr 2025 (v3 30 Jun 2025) | <https://arxiv.org/abs/2504.16084> | abstract and body |
| SEAL | Self-Adapting Language Models (arXiv 2506.10943) | A. Zweiger, J. Pari, H. Guo, E. Akyürek, Y. Kim, P. Agrawal | 12 Jun 2025 (v2 18 Sep 2025) | <https://arxiv.org/abs/2506.10943> | abstract and body |
| SMF | Continual Learning via Sparse Memory Finetuning (arXiv 2510.15103) | J. Lin, L. Zettlemoyer, G. Ghosh, W.-T. Yih, A. Markosyan, V.-P. Berges, B. Oğuz | 16 Oct 2025 | <https://arxiv.org/abs/2510.15103> | abstract |
| CF23 | An Empirical Study of Catastrophic Forgetting in Large Language Models During Continual Fine-tuning (arXiv 2308.08747) | Y. Luo, Z. Yang, F. Meng, Y. Li, J. Zhou, Y. Zhang | 17 Aug 2023 (v5 5 Jan 2025) | <https://arxiv.org/abs/2308.08747> | abstract |
| LORA-LF | LoRA Learns Less and Forgets Less (arXiv 2405.09673, TMLR) | D. Biderman, J. Portes, J. J. Gonzalez Ortiz, + 9 | 15 May 2024 | <https://arxiv.org/abs/2405.09673> | abstract |
| CL-SURV | Continual Learning of Large Language Models: A Comprehensive Survey (arXiv 2404.16789) | H. Shi, Z. Xu, H. Wang, + 6 | 25 Apr 2024 (v3 25 Nov 2024) | <https://arxiv.org/abs/2404.16789> | abstract |
| OPPU | Democratizing Large Language Models via Personalized Parameter-Efficient Fine-tuning (arXiv 2402.04401, EMNLP 2024) | Z. Tan, Q. Zeng, Y. Tian, Z. Liu, B. Yin, M. Jiang | 6 Feb 2024 | <https://arxiv.org/abs/2402.04401> | abstract |
| SPRING | SPRInG: Continual LLM Personalization via Selective Parametric Adaptation and Retrieval-Interpolated Generation (arXiv 2601.09974, EMNLP 2026) | S. Kim, J. Kim | 15 Jan 2026 | <https://arxiv.org/abs/2601.09974> | abstract |
| TMEM | Scaling Self-Evolving Agents via Parametric Memory (arXiv 2606.04536) | T. Ren, W. Luo, + 9 | 3 Jun 2026 | <https://arxiv.org/abs/2606.04536> | abstract |
| WHERE | Where Should LLM Agents Adapt at Test Time? In Context, in Weights, or Both (arXiv 2611.19700) | P. Mirtaheri, M. Armandpour, K. Alizadeh, I. Mirzadeh, P. Shojaee, A. Lotfi, D. Harrison, M. Farajtabar | 15 Nov 2026 | <https://arxiv.org/abs/2611.19700> | abstract |
| CURSOR | Improving Cursor Tab with online RL | J. Jackson, P. Kravtsov, S. Jain (Cursor) | 12 Sep 2025 | <https://cursor.com/blog/tab-rl> | full |
| WALLE | WALL-E: World Alignment by Rule Learning Improves World Model-based LLM Agents (arXiv 2410.07484) | S. Zhou, T. Zhou, Y. Yang, G. Long, D. Ye, J. Jiang, C. Zhang | 9 Oct 2024 | <https://arxiv.org/abs/2410.07484> | abstract and body |
| WALLE2 | WALL-E 2.0: World Alignment by NeuroSymbolic Learning improves World Model-based LLM Agents (arXiv 2504.15785) | same authors | 22 Apr 2025 | <https://arxiv.org/abs/2504.15785> | abstract |
| AUTOMAN | AutoManual: Constructing Instruction Manuals by LLM Agents via Interactive Environmental Learning (arXiv 2405.16247, NeurIPS 2024) | M. Chen, Y. Li, Y. Yang, S. Yu, B. Lin, X. He | 25 May 2024 | <https://arxiv.org/abs/2405.16247> | abstract |
| AWM | Agent Workflow Memory (arXiv 2409.07429) | Z. Z. Wang, J. Mao, D. Fried, G. Neubig | 11 Sep 2024 | <https://arxiv.org/abs/2409.07429> | abstract and body |
| ASI | Inducing Programmatic Skills for Agentic Tasks (arXiv 2504.06821) | Z. Z. Wang, A. Gandhi, G. Neubig, D. Fried | 9 Apr 2025 (v2 29 Aug 2025) | <https://arxiv.org/abs/2504.06821> | abstract and body |
| REFLEX | Reflexion: Language Agents with Verbal Reinforcement Learning (arXiv 2303.11366) | N. Shinn, F. Cassano, E. Berman, A. Gopinath, K. Narasimhan, S. Yao | 20 Mar 2023 | <https://arxiv.org/abs/2303.11366> | abstract |
| SELFCORR | Large Language Models Cannot Self-Correct Reasoning Yet (arXiv 2310.01798, ICLR 2024) | J. Huang, X. Chen, S. Mishra, H. S. Zheng, A. W. Yu, X. Song, D. Zhou | 3 Oct 2023 | <https://arxiv.org/abs/2310.01798> | abstract |
| EXPLORE | Can large language models explore in-context? (arXiv 2403.15371, NeurIPS 2024) | A. Krishnamurthy, K. Harris, D. J. Foster, C. Zhang, A. Slivkins | 22 Mar 2024 | <https://arxiv.org/abs/2403.15371> | abstract |
| ICRL-B | LLMs Are In-Context Bandit Reinforcement Learners (arXiv 2410.05362, COLM 2025) | G. Monea, A. Bosselut, K. Brantley, Y. Artzi | 7 Oct 2024 (v4 29 Sep 2025) | <https://arxiv.org/abs/2410.05362> | abstract |
| AD-ICRL | In-context Reinforcement Learning with Algorithm Distillation (arXiv 2210.14215) | M. Laskin, L. Wang, J. Oh, + 11 | 25 Oct 2022 | <https://arxiv.org/abs/2210.14215> | abstract |

## 3. Memory written at serving time

### 3.1 How each system writes, updates, supersedes and checks

- **Adaption.** Memory is kept per user and per stack, holds preferences, decisions and facts, and is built in the background
  *after* a response completes; a new memory is not available immediately. Relevant memories are added to the instructions before
  each response. Users can view, edit and delete memories on the stack's page. A request can turn memory off with `agentic_memory`,
  and requests without a stack use none (AD-IS). Two write forms: narrative memories, which keep the reasons, and atomic memories,
  which keep exact facts. Updates append: the system adds "the new state and mark[s] what it superseded" (AD-MEM). The post says
  nothing about verification, poisoning or provenance; superseding is the only check described (AD-MEM).
- **Mem0, 2025 paper.** For each candidate fact, the top s = 10 similar memories are retrieved. The LLM then picks ADD, UPDATE,
  DELETE or NOOP by a tool call, without a separate classifier. The graph variant (Mem0g) marks conflicting relations invalid
  "rather than physically removing them". All operations used GPT-4o-mini (MEM0).
- **Mem0, 2026 algorithm.** It drops the reconciliation pass: one LLM call that only adds. "Every extracted fact becomes an
  independent record", and old and new facts both survive. The reason given: reconciliation "was slow, and it was where context
  got destroyed". Overwrites erased key information and deletes removed details needed later. Extraction latency roughly halved
  (MEM0-26).
- **MemGPT / Letta.** MemGPT manages memory tiers like an operating system's fast and slow memory (MEMGPT). In Letta, memory blocks
  sit in the context window with a character `limit`. They can be marked `read_only` and shared across agents. An API write
  "completely replaces the entire block content", and the last write wins (LETTA-BL). "Dreaming" runs background subagents after a
  set number of steps or at compaction. An optional mode has a second agent review proposed memory updates, which "does not ask you
  for approval". Memory is a git-backed MemFS whose commit history and diffs can be read (LETTA-DR).
- **A-MEM.** Each memory becomes a Zettelkasten note with a description, keywords, tags and links. A new memory can rewrite the
  descriptions and attributes of older notes ("memory evolution") (AMEM). New input therefore edits old entries.
- **Zep / Graphiti.** A bi-temporal graph: every edge carries t'created and t'expired (when the system learned or retired it) and
  t_valid and t_invalid (when it was true). An LLM compares new edges with related ones. On a contradiction it sets the old edge's
  t_invalid to the new edge's t_valid, so history is kept (ZEP).
- **LangMem.** Memories can be written "in the hot path", during the conversation, which "adds perceptible latency", or in the
  background after the conversation goes quiet. Profiles are updated in place. Collections must reconcile new information by
  deleting, invalidating, updating or consolidating. Namespaces such as `{user_id}` scope memory per user (LANGMEM).
- **Anthropic memory tool.** Client-side: Claude asks for `view`, `create`, `str_replace`, `insert`, `delete` and `rename` on
  `/memories`, and the application maps that prefix to storage it controls, "such as a per-user directory". The docs list four
  safeguards for the application: strip sensitive data, cap file sizes, delete files not accessed in a long time, and block path
  traversal. They give no guidance on poisoning (ANT-MT).
- **Anthropic, "components of agent memory".** Five layers: transcripts, memory notes, representations, injected context, and
  "dreaming". Logging during a task "pulls attention from the main task". Dreaming runs afterwards and checks notes against the
  original transcripts; in the Pokémon run it caught a wrong landmark (ANT-CAM).

### 3.2 Measured gains (all reported by the system's own makers unless noted)

| Claim | Numbers | Who measured | Source |
| --- | --- | --- | --- |
| Adaption memory vs Mem0 OSS | LongMemEval 90.6% vs 71.6% (full history 60.6%); LoCoMo 88.2 vs 82.2; BEAM 61.3 vs 39.7; knowledge updates 75.6% to 94.9%; preference retention 76.7% to 96.7%; 97% fewer tokens on long conversations (57% standard); mean latency 45% lower, p95 67% lower | Adaption, against its own reproduction of Mem0 OSS; one model for extraction and judging, not named | AD-MEM |
| Mem0 2025 on LoCoMo (overall LLM-judge J) | Mem0 66.88%, Mem0g 68.44%, **full context 72.90%**, Zep 65.99%, best RAG 60.97%, LangMem 58.10%, OpenAI 52.90%, A-Mem 48.38%; p95 latency 1.440 s vs 17.117 s full context; 1,764 vs 26,031 context tokens | Mem0 ran all systems; judge "a separate, more capable LLM", not named in the text read | MEM0 |
| Zep re-run of the same benchmark | Zep J 75.14% ± 0.17 (vs 65.99% when Mem0 ran it); says Mem0 gave both speakers the user role, put timestamps in the text, and searched sequentially | Zep | ZEP-RB |
| Letta with plain file search | 74.0% on LoCoMo with gpt-4o-mini, vs "Mem0's reported 68.5%"; Mem0 "did not respond" on how it ran MemGPT | Letta | LETTA-FS |
| Mem0 2026 algorithm | LoCoMo 71.4 to 92.5; LongMemEval 67.8 to 94.4; BEAM 64.1 (1M) and 48.6 (10M); contradiction resolution 35.7 (1M), 32.5 (10M); about 7k tokens per query; models not named; judge noise about ±1 point | Mem0 | MEM0-26, MEM0-RES |
| Zep on LongMemEval_s | gpt-4o-mini 55.4% to 63.8%; gpt-4o 60.2% to 71.2%; latency 31.3 s to 3.20 s and 28.9 s to 2.58 s; context 115k to 1.6k tokens. "Up to 18.5%" is relative (11.0 points) | Zep | ZEP |
| Zep on DMR | 94.8% vs MemGPT 93.4% vs full conversation 94.4% (gpt-4-turbo) | Zep | ZEP |
| Anthropic memory on CL-Bench (mean reward) | Opus 5.5 0.655 to 0.838; Sonnet 5.5 0.644 to 0.833; Opus 4.7 0.383 to 0.700; Sonnet 4.6 0.330 to 0.364. A "record only failures" rule *cut* the gain (Opus 5 −0.234) | Anthropic | ANT-CAM |
| Anthropic wiki memory | wiki-only 13% to 48% of criteria from 2 to 128 sessions; wiki plus search 61% vs search alone 53%, about 20,000 tokens saved per question | Anthropic | ANT-CAM |

What the benchmarks test. LongMemEval has 500 questions on five abilities, including knowledge updates and abstention (LME).
Measured online, ChatGPT (GPT-4o) scored 0.5773 and Coze (GPT-4o) 0.3299, against 0.9184 for offline reading. ChatGPT "tended to
overwrite crucial information as the chat continues" (LME). LoCoMo conversations have about 300 turns, about 9K tokens and up to 35
sessions (LOCOMO). Zep argues LoCoMo fits in a context window, which is why full context beat Mem0. It also notes that LoCoMo has no
knowledge-update questions and contains missing or wrong answers (ZEP-RB). Letta concludes it is a retrieval benchmark, not a test
of memory management (LETTA-FS).

### 3.3 What gets written matters more than writing

- **Writing everything is worse than not learning.** Over four agents on GPT-4o-mini, adding every experience scored *below* a
  fixed memory: RegAgent 55.48% vs 67.53%, EHRAgent 13.05% vs 16.75%, AgentDriver 32.32% vs 40.11%, CIC-IoT 59.90% vs 71.50%.
  Adding only what a strict evaluator passed scored 70.95%, 38.50%, 51.00% and 85.40%, with a smaller store (EXPF). Agents copy
  the outputs of retrieved memories with similar inputs ("experience-following"), so errors in memory spread to later tasks.
  A lenient judge hurt: on AgentDriver, C1 scored 36.92 against 40.11 for fixed memory (EXPF).
- **Self-judged memory with failures included.** ReasoningBank on WebArena: Gemini-2.5-flash 40.5 (no memory) to 48.8, and 51.8
  with more rollouts per task. Claude-3.7-sonnet went 41.7 to 46.3, while AWM *dropped* it to 40.8. The success judge agreed with
  ground truth 72.7% of the time on the Shopping subset; in a simulation, results held across judge accuracies of 70% to 90% (RBANK).
- **Learning only from failures backfires** for strong models: see the ANT-CAM row in the table above.
- **Writing after the response is cheaper.** Sleep-time compute (working on a context before the query arrives) needed about 5x
  less test-time compute for the same accuracy, and cut cost per query 2.5x when several queries share a context (SLEEP).

## 4. Risks of live memory: poisoning, injection, and defences with measured effect

- **A memory that works better is easier to poison.** Microsoft's email-assistant case: one disguised email planted an
  instruction, and later benign emails triggered forwarding of internal mail to an outside address. The baseline succeeded 4 times
  in 10. Once the system prompt told the agent to search its memory before every reply, the attack succeeded "more than 80% of the
  time". Mitigations named: "authenticated memorization", meaning external authentication or validation for every memory update,
  and checks on retrieved memories before they act (MS-TAX). A year of red teaming later, cross-domain prompt injection (XPIA) and
  memory poisoning "were observed at high frequency and frequently combined". Poisoning "requires only a single successful
  injection". The guidance is "context provenance tracking" and separating trusted from untrusted content (MS-TAX2).
- **Shipped product.** A web page or document could make the ChatGPT macOS app save attacker instructions to long-term memory,
  which then sent chats to the attacker. OpenAI's fix (1.2024.247) closed the exfiltration path. The author says untrusted sites can
  still store memories (SPAI).
- **Query-only injection.** MINJA writes poisoned records just by talking to the agent: 98.2% average injection success and 76.8%
  average attack success. Per setting, RAP on GPT-4o reached 99.3% injection and 98.9% attack success; EHRAgent on MIMIC-III 95.6%
  and 57.0%. Benign utility fell by under 2% except on MMLU, where it fell 10.0% (MINJA). Defences held poorly:
  - More real records help. With 25 to 100 benign queries, MIMIC-III attack success fell from 68.9% to 31.1%, but eICU and Webshop
    stayed mostly above 80% (MINJA).
  - Asking GPT-4o to flag poisoned records caught 131 of 135 on one EHR task but 0 of 135 on RAP. A general prompt falsely flagged
    34 of 50 benign MIMIC records (MINJA).
  - Sanitising at the embedding level "fails in practice" (MINJA).
  - A follow-up in a more realistic setting found that existing legitimate memories "dramatically reduce attack effectiveness". It
    also found that trust thresholds are hard to set: too strict blocks everything, too loose lets attacks through (EHRPOIS).
- **Trigger-based poisoning.** AgentPoison: more than 80% average attack success, a poison rate under 0.1%, and under 1% loss on
  benign tasks (APOIS).
- **Formation, not just content.** MemForm found weak spots at all five places where memory is formed. The order of consolidation
  changed behaviour even when the stored experiences were identical, and every defence tried mitigated only part of it (MEMFORM).
- **Defences, and how long they lasted.**
  - A-MemGuard (consensus across memories, plus a separate store of lessons) cut attack success "by over 95%" (AMG).
  - FARMA forges reasoning traces, defeats a keyword filter and A-MemGuard, and reaches up to 100% attack success. The same
    authors' SENTINEL brought it "as low as 0%" with no false positives on 326 benign traces (FARMA).
  - For prompt injection in general, marking where input came from ("spotlighting") cut attack success from over 50% to under 2%
    (SPOT).
  - CaMeL tracks the provenance of every value and checks policy at each tool call. It solves 77% of AgentDojo tasks with provable
    security, against 84% undefended (CAMEL).
  - None of these was tested on per-user customer memory at production scale.

## 5. Changing weights at test time

| Method | What changes, scope | Result | Cost and failures | Source |
| --- | --- | --- | --- | --- |
| Test-time training (2020) | Parameters updated on a self-supervised task built from one unlabeled test sample; also online over a stream | Image robustness gains (no numbers in abstract) | — | TTT20 |
| TTT on nearest neighbours | Fine-tune on about 20 retrieved texts, one gradient step each, per input | Narrows the gap between GPT-2 and a GPT-Neo over 10x larger, across 20+ Pile tasks | Needs a big, good index | TTT-NN |
| Per-task LoRA TTT | One LoRA adapter (rank 128 on ARC) per task, trained on leave-one-out copies of its demonstrations; used for that task only | ARC 18.3% to 47.1% (their 8B), 53.0% (BARC model), 61.9% ensembled vs human 60.2%; BBH 50.5% to 57.8% | About 12 hours on one A100 for 100 ARC tasks (about 7 min a task, my arithmetic); tuned on an 80-task ARC subset; possible pre-training contamination | TTT-ARC |
| TTT layers | The hidden state is itself a small model trained during the sequence | 125M to 1.3B models keep improving with context; Mamba stops after about 16k tokens | Memory I/O limits for TTT-MLP | TTT-LAYER |
| Test-time learning (TLM) | LoRA minimising perplexity on unlabeled test inputs, high-perplexity samples first | "At least 20%" over the original model on domain adaptation | — | TLM |
| Test-time RL (TTRL) | Full RL (GRPO) on unlabeled test questions, majority vote as reward | Qwen2.5-Math-7B on AIME 2024 12.9 to 40.2 ("211%") | 8 A100s, 80 episodes; "fails if the model's prior knowledge is insufficient"; Mistral-Nemo on AIME 0.8 to 0; GPQA 29.1 to 27.7 | TTRL |
| SEAL self-edits | The model writes its own fine-tuning data; SFT makes lasting weight updates; RL trains the self-edit writer | SQuAD without the passage 33.5% to 47.0% (GPT-4.1 synthetic data 46.3%); ARC 72.5% vs 20% | Earlier tasks "gradually decline" as edits pile up; 30 to 45 s per self-edit evaluation; needs labeled downstream tasks | SEAL |
| Per-user adapters | One PEFT module per user (OPPU); 2026: update the user's adapter only on high-novelty "drift", with replay (SPRInG) | OPPU beats prompt-based methods on 7 LaMP tasks; neither abstract gives numbers | — | OPPU, SPRING |
| Fast weights within an episode | LoRA weights updated online inside one episode from the agent's own extracted supervision | "Consistently outperforms" retrieval and summary baselines; no numbers in the abstract | — | TMEM |
| Online RL from user signals | A production model trained on accept and reject signals; each new checkpoint ships to users | 21% fewer suggestions, 28% higher accept rate | One rollout-and-collect cycle takes 1.5 to 2 hours; no gate described | CURSOR |

**In context, in weights, or both (Nov 2026).** 109 tasks from SWE-bench Verified, AppWorld, ScienceWorld and BIRD-Critic, on
Qwen3.5-9B. Each task is scored before the agent adapts to it, which is close to serving. The best in-context policy raised mean
success from 28.8% to 49.4%. Adding RL weight updates (GRPO) reached 51.6%. Self-distillation gave mixed results. Agents learning in
context "often skip inspection and verification for the current task"; GRPO partly restored those checks (WHERE).

**Forgetting.**
- In 1B to 7B models, continual instruction fine-tuning causes forgetting, and it gets worse with scale (CF23).
- LoRA "substantially underperforms" full fine-tuning on the new domain but forgets less (LORA-LF).
- Learning new facts cut NaturalQuestions F1 by 89% with full fine-tuning, 71% with LoRA and 11% with sparse memory-layer updates,
  at equal learning (SMF).
- The survey frames forgetting as the central open problem across continual pre-training, domain adaptation and fine-tuning
  (CL-SURV).

## 6. Learning the environment online, and checking it against outcomes

- **WALL-E.**
  - Learning: the agent compares the world model's predicted transitions with real ones, induces rules from the mispredictions,
    and turns them into code. "Any rule that fails to predict a transition correctly is discarded". Set-cover pruning keeps only
    rules that fix failed predictions.
  - It learns on training episodes and is tested on held-out tasks (134 in ALFWorld). The rule set stays fixed after 4 iterations.
  - Results: 95% on ALFWorld after 6 iterations. In Minecraft, success was 15 to 30% above baselines, with 8 to 20 fewer replanning
    rounds and 60 to 80% of the reasoning tokens (WALLE).
  - WALL-E 2.0 adds knowledge graphs and scene graphs, also as code: 98% on ALFWorld after 4 iterations, and 16.1% to 51.6% higher
    success on Mars (WALLE2).
- **AutoManual.** A Builder updates a rule system online, using case-conditioned prompting against hallucinated rules. A
  Formulator writes the rules up as a manual. From one demonstration it reached 97.4% on ALFWorld with GPT-4-turbo and 86.2% with
  GPT-3.5-turbo (AUTOMAN).
- **Agent Workflow Memory, online mode.** Workflows are induced from test queries as they arrive. With no ground truth, an LM
  evaluator labels success. WebArena reached 35.5 vs 23.5 for BrowserGym (51.1% relative); Mind2Web 24.6% relative (AWM).
  Failures noted:
  - wrong trajectories produced wrong workflows that "degrade performance";
  - agents used workflow actions in only 18.5% of tasks in one variant;
  - offline and online workflows did not combine well (AWM).
- **Agent skill induction (ASI).** A program skill is kept only if three checks pass: the judge says the re-run solved the task,
  the re-run calls the new skill, and every skill call changes the environment. WebArena: ASI 40.4 vs AWM 36.3 vs no skills 32.7.
  The "23.5%" is relative, 7.7 points absolute by my arithmetic. Only 15.6% of turns yielded a skill that passed. Skills broke when
  a site's layout differed, for example a sort that is a dropdown on one shop and a sidebar on another (ASI).
- **Dynamic Cheatsheet.** A self-curated memory of strategies and code, kept across test queries without labels. GPT-4o on Game of
  24 went from 10% to 99% "after it reused a Python-based solution". Claude 3.5 Sonnet's AIME accuracy more than doubled (DC).

## 7. Learning within one session from feedback

- **Reflexion.** The agent writes a reflection on test feedback into an episodic buffer and retries: 91% pass@1 on HumanEval vs 80%
  for GPT-4 (REFLEX). The signal is external (test results).
- **Without external feedback it fails.** Models "struggle to self-correct their responses without external feedback", and are
  sometimes worse after trying (SELFCORR).
- **Exploration.** In bandit tasks, GPT-3.5, GPT-4 and Llama2 did not explore reliably. Only GPT-4 with chain of thought and an
  *externally summarised* history did (EXPLORE). In-context RL from rewards does emerge from 500M to 70B parameters, but is unstable
  and shows "fundamental limitations in their implicit reasoning about errors" (ICRL-B). Transformers trained on RL learning
  histories improve a policy in context without weight updates (AD-ICRL).
- **The cost of in-context experience:** agents skip verification of the current task (WHERE, section 5).

## 8. Mechanisms compared

| Mechanism | What is learned live | Scope | Verification | Undo | Evidence strength |
| --- | --- | --- | --- | --- | --- |
| Per-user fact memory (Adaption, Mem0, Zep) | Preferences, decisions, facts | Per user (and per stack) | None described beyond supersede marks; LLM decides conflicts | Supersede or invalidate; user deletes (AD-IS) | Medium: big gains, all vendor-run, contradictory |
| Agent-edited memory blocks (Letta) | Persona, user facts, task state | Per agent; blocks can be shared | Optional second-agent review, no human | Git history of MemFS; `read_only` blocks | Low-medium: docs, one vendor benchmark |
| Memory-tool files (Anthropic) | Notes and progress | Whatever the handler maps, for example per user | Left to the application | Delete, expire | Medium: vendor results on CL-Bench and wiki tasks |
| Background consolidation ("dreaming", sleep-time) | Corrected and reorganised notes | Per user or goal | Notes checked against transcripts | Re-run, git diffs | Medium: SLEEP, ANT-CAM |
| Experience and strategy memory (AWM, ReasoningBank, Dynamic Cheatsheet) | Workflows, strategies, code snippets | Shared across users and tasks | LLM judge (72.7% agreement in RBANK) or none | Delete entries | Medium: academic, several benchmarks; add-all harms (EXPF) |
| Program skills (ASI) | Reusable code actions | Shared per site | Re-run plus environment-change check | Drop the skill | Medium: one paper, one benchmark |
| Environment rules (WALL-E, AutoManual) | Rules about how the world reacts | Per environment | Prediction vs observed transition; code checks | Discard rules that mispredict | Medium: game and household benchmarks |
| Within-session reflection (Reflexion) | Lessons for the next attempt | One task or conversation | External test or reward | Ends with the session | Medium; fails without external feedback (SELFCORR) |
| Per-task LoRA (TTT) | Adapter weights | One task | Leave-one-out loss on its own demos | Discard adapter | Strong on ARC and BBH; costly |
| Test-time RL, self-edits (TTRL, SEAL) | Shared weights | Model-wide | Majority vote or labeled tasks | Restore a checkpoint | Low-medium: 1B to 7B, regressions, forgetting |
| Per-user adapters (OPPU, SPRInG) | User adapter weights | Per user | Novelty score gates updates | Drop or roll back the adapter | Low: abstracts give no numbers |
| Online RL from user signals (Cursor) | Model weights | All users | Not described | Earlier checkpoint | Low: one vendor post |

## 9. Doubts

- **Vendor benchmarks that contradict each other.**
  - Mem0 on LongMemEval is 71.6% when Adaption ran it, 67.8% for Mem0's own old algorithm, and 94.4% for its new one. None of the
    three names its answering model (AD-MEM, MEM0-26).
  - Zep scored 65.99% when Mem0 ran it and 75.14% when Zep did (MEM0, ZEP-RB). Letta's 74.0% beats Mem0 with plain files
    (LETTA-FS).
  - Full context beat every memory system on LoCoMo in Mem0's own paper (72.90% vs 68.44%), so LoCoMo says little about memory (MEM0).
  - Anthropic's CL-Bench and wiki results are Anthropic's own (ANT-CAM).
- **Relative numbers that read as absolute.** Zep's "18.5%" is 11.0 points; TTRL's "211%" is 12.9 to 40.2; ASI's "23.5%" is 7.7
  points; AWM's "51.1%" is 12.0 points (ZEP, TTRL, ASI, AWM).
- **Small or old models.**
  - TTT layers stop at 1.3B, SEAL uses 1B and 7B models, TTRL's headline is a 7B model, and the forgetting study covers 1B to 7B.
  - Reflexion, AWM and MINJA ran on GPT-4-era models.
  - Anthropic's own data shows weaker models barely gain from memory: Sonnet 4.6 0.330 to 0.364 (ANT-CAM).
- **Defences tested by their authors.** SENTINEL was built by the authors of the attack it stops. A-MemGuard's ">95%" is from its
  own abstract, and a later attack beat it (FARMA, AMG). Mitigations are an arms race, not a settled result.
- **Judges.** Online workflow and skill learning both depend on LLM judges whose error rates are not reported (AWM, ASI). The one
  measured judge agreed with ground truth 72.7% of the time (RBANK).
- **Abstract-only reads.** For MEMGPT, AMEM, APOIS, AMG, FARMA, MEMFORM, EHRPOIS, SPOT, CAMEL, TLM, SMF, OPPU, SPRING, TMEM, WHERE,
  DC, SELFCORR, EXPLORE and ICRL-B, only the abstract was read. Body reads went through a summarising fetch tool, and for long papers
  only the first ~100k characters (MINJA, TTT-ARC, WALLE, RBANK, SEAL, EXPF, LME). The Microsoft whitepaper's figure was checked in
  text extracted from the PDF. Several 2026 abstracts (SPRING, TMEM, MEMFORM) give no numbers at all.
- **No study combines the three conditions that matter to us:** live per-user memory, adversarial customers, and a customer-service
  workload measured over weeks.

## 10. What this means for an agent that must learn while serving and stay safe

1. **Per-user and per-conversation memory can be written live, but only in one form.** Append, mark what is superseded, keep the
   history, write after the reply, and scope it to the user. Every system that tried overwriting moved away from it: ChatGPT lost
   facts that way (LME), and Mem0 dropped UPDATE and DELETE (MEM0-26). Zep, Mem0g and Adaption all invalidate instead of deleting
   (ZEP, MEM0, AD-MEM). Undo is then cheap: invalidate one record, or let the user delete it (AD-IS).
2. **Filter what is written by outcome, not by the model's opinion.** Writing every experience scored below not learning on all
   four agents tested, while strict addition scored 15 to 25 points higher (EXPF). The best filter is a check the environment or
   our own rules decide: an order that passed its checks, or a customer who confirmed. LLM judges are a fallback at about 73%
   agreement (RBANK).
3. **Content from untrusted channels must never write memory that can carry instructions.** One poisoned item is enough (MS-TAX2).
   An agent that consults memory more is more exposed (40% to over 80%, MS-TAX). Queries alone can plant records (MINJA). Store
   learned items as typed fields (a preference, a fact, a value) with provenance, and treat retrieved memory as data, the way
   provenance tagging does for prompts (SPOT, CAMEL). Do not rely on an LLM spotting poison: GPT-4o caught 0 of 135 on one agent
   (MINJA).
4. **Self-verifying learning can apply at once, within its scope.** This means facts that predict something the environment will
   confirm or refute:
   - a tool's error shape, a rate limit, a field format;
   - a rule that must predict the next transition, or be discarded (WALLE);
   - a skill kept only if re-running with it succeeds and changes the environment (ASI);
   - within one session, reflection driven by real test or reward feedback (REFLEX).

   Keep each item with its prediction, and retire it the first time the prediction fails.
5. **Anything that changes behaviour for other users needs a gate.** Shared strategies, workflows, skills, prompts and routing
   rules, promoted from one customer's experience, belong here. Consolidation order alone can change behaviour (MEMFORM). Agents copy
   retrieved experiences (EXPF), and online workflows built from wrong runs made agents worse (AWM). These are the "system" changes
   that our existing boundary-promotion and held-out-gate design already covers.
6. **Changing weights while serving is not worth it here.** Per-task TTT is strong but costs about 7 A100-minutes a task (TTT-ARC).
   Weight updates degrade held-out skills (NaturalQuestions F1 down 89% or 71%, SMF; earlier tasks decline, SEAL), and RL at test time can collapse a model to 0 (TTRL). The one
   production case still ships discrete checkpoints (CURSOR). With API models we cannot touch weights anyway. Learning in context
   gave most of the measured gain: 28.8% to 49.4%, against a further 2.2 points from GRPO (my arithmetic) (WHERE).
7. **Learning in a session needs an outside signal, and must not displace verification.** Self-correction without feedback can make
   answers worse (SELFCORR). Exploration needs an externally summarised history (EXPLORE). Agents with in-context experience skip
   checking the current task (WHERE). So the order's checks run no matter what memory says.
8. **Build undo and audit in from the start.** Users should be able to view, edit and delete their memory (AD-IS). Keep a git or
   bi-temporal history (LETTA-DR, ZEP), expire entries nobody reads (ANT-MT), and record which conversation wrote each entry so a
   poisoned one can be traced and removed (MS-TAX). A second model reviewing memory edits is a check, not a human gate: Letta says
   so (LETTA-DR).
9. **Test it on our own mock.** No public benchmark covers learning while serving under attack. LoCoMo is beaten by full context
   (MEM0), and LongMemEval tests knowledge updates but not poisoning (LME). The mock needs customers who change their facts and
   customers who try to plant instructions, scored on whether the next order follows the current truth.
