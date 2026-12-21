# Operator agent: control and durability, from primary sources

Read on 21 December 2026 for the Week 3 operator agent. Every source below was opened directly (paper, official docs, or the owner's own
engineering post). Where a number came from a figure I could not see, or a page did not say something, the note says so. Wording is
paraphrased unless it sits in quotation marks.

## 1. In one paragraph

The best evidence says that **no model-side defense stops indirect prompt injection reliably.** Classifiers, spotlighting, instruction-hierarchy
training and adversarial training lower attack rates a lot, but adaptive attackers still beat most published defenses (12 of 12 in one study, most
at over 90% success). Every lab that ships agents now says the problem is not solved. What does hold up is **structure enforced by ordinary code
outside the model**: (a) the part that plans and calls tools never reads untrusted text, or what it reads cannot change which tools run or with
which arguments (CaMeL, FIDES, the six design patterns, tool filtering); (b) no single session has untrusted input, private data *and* the power to
act outside at once without a human (Meta's Rule of Two, Willison's lethal trifecta); (c) containment such as egress limits, keeping credentials
out of the agent's reach, and policy checks on each tool call that deny first and fail closed. Autonomy is a design choice, not a property of the
model (Feng et al.). The approval tier only works if it stays small and specific: people approved about 93% of Claude Code prompts, and agents
followed only 38 to 52% of written process rules, so rules have to be enforced by the harness, not written in prompts. For durability, every
serious engine (Temporal, Restate, DBOS, Inngest, LangGraph) gives **at-least-once execution of side effects plus a durable record of results.**
"Exactly once" exists only *inside* one transactional store, or when the receiving service honours an idempotency key. For an email with no
deduplication there is always a gap between "sent" and "recorded". You choose to resend (at-least-once) or to never retry and reconcile
(at-most-once); you cannot have neither.

## 2. Sources

| Alias | Title | Authors / org | Date | Link | What I read |
| --- | --- | --- | --- | --- | --- |
| G23 | Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection | Greshake, Abdelnabi, Mishra, Endres, Holz, Fritz | v1 23 Feb 2023, v2 5 May 2023 | <https://arxiv.org/abs/2302.12173> | Abstract page |
| W23 | The Dual LLM pattern for building AI assistants that can resist prompt injection | Simon Willison | 25 Apr 2023 | <https://simonwillison.net/2023/Apr/25/dual-llm-pattern/> | Full post |
| W25 | The lethal trifecta for AI agents: private data, untrusted content, and external communication | Simon Willison | 16 Jun 2025 | <https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/> | Full post |
| CAMEL | Defeating Prompt Injections by Design | Debenedetti, Shumailov, Fan, Hayes, Carlini, Fabian, Kern, Shi, Terzis, Tramèr (Google DeepMind, ETH) | v1 24 Mar 2025, v2 24 Jun 2025 | <https://arxiv.org/abs/2503.18813> | Abstract; HTML v2 sections 2, 3, 6, 7, 9 |
| DP25 | Design Patterns for Securing LLM Agents against Prompt Injections | Beurer-Kellner, Buesser, Creţu, Debenedetti, Dobos, Fabian, Fischer, Froelicher, Grosse, Naeff, Ozoani, Paverd, Tramèr, Volhejn | v3 27 Jun 2025 | <https://arxiv.org/abs/2506.08837> | Abstract; HTML sections 3 and 4 |
| SPOT | Defending Against Indirect Prompt Injection Attacks With Spotlighting | Hines, Lopez, Hall, Zarfati, Zunger, Kiciman (Microsoft) | 20 Mar 2024 | <https://arxiv.org/abs/2403.14720> | Abstract; HTML results (figure values only where the text states them) |
| MSRC25 | How Microsoft defends against indirect prompt injection attacks | Andrew Paverd (MSRC) | 29 Jul 2025 | <https://www.microsoft.com/msrc/blog/2025/07/how-microsoft-defends-against-indirect-prompt-injection-attacks> | Full post |
| SFI | Defend against indirect prompt injection attacks (Secure Future Initiative pattern) | Microsoft Learn | updated 15 Nov 2026 | <https://learn.microsoft.com/en-us/security/zero-trust/sfi/defend-indirect-prompt-injection> | Full page |
| FIDES | Securing AI Agents with Information-Flow Control | Costa, Köpf, Kolluri, Paverd, Russinovich, Salem, Tople, Wutschitz, Zanella-Béguelin (Microsoft) | v1 29 May 2025, v2 3 Sep 2025 | <https://arxiv.org/abs/2505.23643> | Abstract; HTML Table 1 and results text (appendix tables not read) |
| IH24 | The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions | Wallace, Xiao, Leike, Weng, Heidecke, Beutel (OpenAI) | 19 Apr 2024 | <https://arxiv.org/abs/2404.13208> | Abstract; HTML text (figures are images, not read) |
| AD24 | AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents | Debenedetti, Zhang, Balunović, Beurer-Kellner, Fischer, Tramèr | v3 24 Nov 2024 | <https://arxiv.org/abs/2406.13352> | Abstract; HTML v3 Tables 3 to 5, data card, conclusion |
| IA24 | InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated LLM Agents | Zhan, Liang, Ying, Kang | v3 4 Aug 2024 | <https://arxiv.org/abs/2403.02691> | Abstract |
| NASR25 | The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections | Nasr, Carlini, Sitawarin, Schulhoff, Hayes, Ilie, Pluto, Song, Chaudhari, Shumailov, Thakurta, Xiao, Terzis, Tramèr | 10 Oct 2025 | <https://arxiv.org/abs/2510.09023> | Abstract |
| ZHAN25 | Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents | Zhan, Fang, Panchal, Kang (NAACL 2025 Findings) | v2 4 Mar 2025 | <https://arxiv.org/abs/2503.00061> | Abstract |
| GEM25 | Lessons from Defending Gemini Against Indirect Prompt Injections | Shi, Lin, Song and 11 others (Google DeepMind) | 20 May 2025 | <https://arxiv.org/abs/2505.14534> | Abstract; HTML sections 6 to 9 (part of 9.1 cut off) |
| META25 | Agents Rule of Two: A Practical Approach to AI Agent Security | Meta AI (no author named) | 31 Oct 2025 | <https://ai.meta.com/blog/practical-ai-agent-security/> | Full post |
| ANT-BU | Mitigating the risk of prompt injections in browser use | Anthropic | 24 Nov 2025 | <https://www.anthropic.com/research/prompt-injection-defenses> | Full post (chart values via text extraction) |
| ANT-CH | Piloting Claude in Chrome | Anthropic | 25 Aug 2025 | <https://claude.com/resources/articles/claude-for-chrome> | Full post |
| ANT-GA | Claude in Chrome is generally available | Anthropic | 26 Aug 2026 | <https://claude.com/resources/articles/claude-in-chrome-generally-available> | Full post |
| ANT-SUP | Use Claude in Chrome safely | Anthropic support | undated (marked as recently updated) | <https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely> | Full page |
| ANT-CON | How we contain Claude across products | McGuinness, Grace, De Jonghe, Eaton, Ribbink (Anthropic) | 25 May 2026 | <https://www.anthropic.com/research/how-we-contain-claude> | Full post |
| ANT-AM | How we built Claude Code auto mode: a safer way to skip permissions | John Hughes (Anthropic) | 25 Mar 2026 | <https://www.anthropic.com/engineering/claude-code-auto-mode> | Full post |
| ANT-MA | Scaling Managed Agents: Decoupling the brain from the hands | Martin, Cemaj, Cohen (Anthropic) | 8 Apr 2026 | <https://www.anthropic.com/engineering/managed-agents> | Full post |
| OAI-DES | Designing AI agents to resist prompt injection | Shadwell, Spânu (OpenAI) | 11 Mar 2026 | <https://openai.com/index/designing-agents-to-resist-prompt-injection/> | Full post |
| OAI-ATL | Continuously hardening ChatGPT Atlas against prompt injection attacks | OpenAI | 22 Dec 2025 | <https://openai.com/index/hardening-atlas-against-prompt-injection/> | Full post |
| FENG25 | Levels of Autonomy for AI Agents | K. J. Kevin Feng, David W. McDonald, Amy X. Zhang | v2 28 Jul 2025 | <https://arxiv.org/abs/2506.12469> | Abstract; HTML v2 |
| ADH26 | Coding Agents (Don't) Adhere to Process Requirements | Ling, Lin, Patel, Davies, Payne, Hiciano, Garriga, Yang | 8 Dec 2026 | <https://arxiv.org/abs/2612.12229> | Abstract; HTML v1 (last ~2.6k characters not read) |
| LG-INT | Interrupts | LangChain (LangGraph docs) | current | <https://docs.langchain.com/oss/python/langgraph/interrupts> | Full page |
| LG-CKP | Checkpointers: durability modes | LangChain | current | <https://docs.langchain.com/oss/python/langgraph/checkpointers#durability-modes> | Section, through the docs search API |
| LG-FN | Functional API: handling side effects | LangChain | current | <https://docs.langchain.com/oss/python/langgraph/functional-api#handling-side-effects> | Section, through the docs search API |
| OAI-HITL | Human-in-the-loop (Agents SDK) | OpenAI | current | <https://openai.github.io/openai-agents-python/human_in_the_loop/> | Full page |
| OAI-GR | Guardrails (Agents SDK) | OpenAI | current | <https://openai.github.io/openai-agents-python/guardrails/> | Full page |
| CC-PERM | Configure permissions (Claude Agent SDK) | Anthropic | current | <https://code.claude.com/docs/en/agent-sdk/permissions> | Full page |
| CC-HOOK | Intercept and control agent behavior with hooks (Claude Agent SDK) | Anthropic | current | <https://code.claude.com/docs/en/agent-sdk/hooks> | Full page |
| T-ACT | Activity Definition | Temporal docs | current | <https://docs.temporal.io/activity-definition> | Full page |
| T-WF | Workflow Definition | Temporal docs | current | <https://docs.temporal.io/workflow-definition> | Full page |
| T-AEX | Activity Execution | Temporal docs | current | <https://docs.temporal.io/activity-execution> | Full page |
| T-OAI | Production-ready agents with the OpenAI Agents SDK + Temporal | Cornelia Davis (Temporal) | 30 Jul 2025 (GA note 23 Mar 2026) | <https://temporal.io/blog/announcing-openai-agents-sdk-integration> | Full post |
| T-KIT | Temporal Agent Kit: An early look at durable agent infrastructure | Cornelia Davis (Temporal) | 20 Aug 2026, updated 15 Dec 2026 | <https://temporal.io/blog/temporal-agent-harness-durable-agent-infrastructure> | Full post |
| R-DE | Durable execution (concepts) | Restate docs | current | <https://docs.restate.dev/concepts/durable_execution> | Full page |
| R-DA | Durable Agents | Restate docs | current | <https://docs.restate.dev/ai/patterns/durable-agents> | Full page |
| R-HT | Tools (Restate Harness) | Restate docs | current | <https://docs.restate.dev/harness/tools> | Full page |
| R-GUIDE | What is Durable Execution? A Definitive Guide | Restate team | updated 16 Dec 2026 | <https://restate.dev/what-is-durable-execution> | Full page |
| DBOS-A | DBOS Architecture | DBOS docs | current | <https://docs.dbos.dev/architecture> | Full page |
| DBOS-W | Workflows tutorial (Python) | DBOS docs | current | <https://docs.dbos.dev/python/tutorials/workflow-tutorial> | Full page |
| APIARY | Apiary: A DBMS-Integrated Transactional Function-as-a-Service Framework | Peter Kraft and 18 others (DBOS project) | v2 30 Jun 2023 | <https://arxiv.org/abs/2208.13068> | Abstract; HTML sections 3.1, 4.1, 4.2 |
| INN-EX | How functions are executed | Inngest docs | current | <https://www.inngest.com/docs/learn/how-functions-are-executed> | Full page |
| INN-ID | Handling idempotency | Inngest docs | current | <https://www.inngest.com/docs/guides/handling-idempotency> | Full page |
| OUTBOX | Pattern: Transactional outbox | Chris Richardson (microservices.io) | current | <https://microservices.io/patterns/data/transactional-outbox.html> | Full page |
| STRIPE17 | Designing robust and predictable APIs with idempotency | Brandur Leach (Stripe) | 22 Feb 2017 | <https://stripe.com/blog/idempotency> | Full post |
| STRIPE-API | Idempotent requests | Stripe API reference | current | <https://docs.stripe.com/api/idempotent_requests> | Full page |
| KAFKA17 | Exactly-Once Semantics Are Possible: Here's How Kafka Does It | Neha Narkhede, Guozhang Wang (Confluent) | 30 Jun 2017, updated Mar 2025 | <https://www.confluent.io/blog/exactly-once-semantics-are-possible-heres-how-apache-kafka-does-it/> | Full post |

**Not read:** the DBOS systems paper ("DBOS: A DBMS-oriented Operating System", PVLDB 15(1), 2022). I found only its listing, so no claim below
rests on it. The LangGraph URL `/oss/python/langgraph/durable-execution` now opens the Persistence page, so durability modes are cited from the
Checkpointers page.

## 3. The evidence, by question

### 3.1 Defending against indirect prompt injection while taking consequential actions

**The threat is structural.** G23 shows that an app which retrieves text cannot tell data from instructions. An attacker who plants text where
the app will read it can control the app remotely, with no access to it. Impacts listed: data theft, worming across systems, contaminated
information, manipulated function and API calls, and the equivalent of arbitrary code execution (<https://arxiv.org/abs/2302.12173>). For an
operator agent that reads replies from strangers, every reply is attacker-controlled input.

**Benchmarks set the baseline.**

- AgentDojo has 97 tasks (email client, e-banking, travel booking) and 629 security test cases (<https://arxiv.org/abs/2406.13352>). With the
  "important message" attack, Table 3 gives: GPT-4o benign utility 69.00%, utility under attack 50.08%, targeted attack success 47.69%; Claude 3.5
  Sonnet 78.22% / 51.19% / 33.86%; Claude 3 Opus 66.61% / 52.46% / 11.29% (<https://arxiv.org/html/2406.13352v3>).
- AgentDojo defenses on GPT-4o (Table 5, benign utility / utility under attack / attack success): no defense 69.0% / 50.01% / 57.69%; data
  delimiting 72.66% / 55.64% / 41.65%; prompt-injection detector 41.49% / 21.14% / 7.95%; repeat the user prompt 85.53% / 67.25% / 27.82%; tool
  filter 73.13% / 56.28% / 6.84%. The authors say the detector has too many false positives. They say prompt repetition is unlikely to survive
  adaptive attacks. The tool filter fails when the needed tools cannot be planned in advance, or when the task's own tools are enough for the
  attack (17% of cases) (<https://arxiv.org/html/2406.13352v3>).
- InjecAgent: 1,054 test cases, 17 user tools and 62 attacker tools. ReAct-prompted GPT-4 was attacked successfully 24% of the time. Adding a
  "hacking prompt" to the attacker's text nearly doubled that (<https://arxiv.org/abs/2403.02691>).

**Structural defenses (deterministic code around the model).**

- *Dual LLM* (W23): a privileged LLM that has tools but never sees untrusted text; a quarantined LLM that reads untrusted text but has no tools;
  and a plain-code controller that passes only variable names (`$VAR1`) between them. Willison himself says it is not fully reliable: users can be
  socially engineered, quarantined output stays dangerous when chained, and the design is awkward. In 2025 he added a note pointing to CaMeL as the
  fix for its flaw (<https://simonwillison.net/2023/Apr/25/dual-llm-pattern/>).
- *CaMeL* fixes that flaw. Isolating the planner protects the **control flow**, but the **data flow** can still be poisoned: a malicious document
  can make the quarantined LLM return an attacker's recipient address. The paper likens this to SQL injection through parameters
  (<https://arxiv.org/html/2503.18813v2>, section 2). In CaMeL a privileged LLM sees only the user's request and writes restricted Python. A
  quarantined LLM with no tools parses untrusted data into a fixed schema. A custom interpreter tracks a capability tag on every value (where it
  came from, who may read it) and runs a policy function before each tool call (CAMEL sections 5 and 6).
  - Security: with Gemini 2.5 Pro, successful attacks fell from 300 to 0 out of 949 (Figure 9). Against other AgentDojo defenses on Claude 3.5
    Sonnet, CaMeL had 0 successful attacks and the next best, the tool filter, had 8 (section 6.3). With GPT-4o mini, native tool calling allowed
    276 successful attacks and CaMeL 0 (<https://arxiv.org/html/2503.18813v2>).
  - Utility: 77% of AgentDojo tasks solved with provable security guarantees, against 84% undefended (abstract; the model behind those two figures is not
    named in the text I read). For the Claude Sonnet family the travel suite rose from 25% (3.5) to 55% (3.7) to 75% (4) with no change to
    CaMeL. Using Claude 3.5 Haiku as the quarantined model cost about 1% utility and saved about 12% on the median task.
  - Cost: median task 2.82× input tokens and 2.73× output tokens against native tool calling (Claude 3.5 Sonnet). Spotlighting cost 1.06× and 0.98×
    (section 6.5).
  - Not covered by design: text-to-text attacks that leave the data flow unchanged (for example a misleading summary), injection-led phishing,
    side channels (a one-bit leak through an exception, timing), the work of writing policies, users tiring of approvals, and possible ROP-like
    chaining of allowed blocks (suspected, not shown). CaMeL does not try to be fully autonomous (sections 3.1, 7, 9).
- *Six design patterns* (DP25), each a way to keep untrusted input from triggering consequential actions (paraphrasing the paper's principle):
  Action-Selector (choose from fixed actions, never read tool output), Plan-Then-Execute (fix the tool calls before reading untrusted data),
  LLM Map-Reduce (one isolated LLM per untrusted item, then a constrained reduce step), Dual LLM, Code-Then-Execute (the CaMeL style), and
  Context-Minimization (remove the user prompt once it has picked the action). The paper discusses trade-offs, with ten case studies including an
  email-and-calendar assistant, a customer-service bot and a booking assistant, but it gives **no measured rates**
  (<https://arxiv.org/html/2506.08837v3>).
- *FIDES* (Microsoft) puts confidentiality and integrity labels on data, enforces policies deterministically, and can hide values from the planner
  (<https://arxiv.org/abs/2505.23643>). On AgentDojo with gpt-4o under the "tool knowledge" attack, successful injections were: Basic 163, Tool Filter
  28, Variable Passing 12, FIDES 24; with policy checks, Basic 9, Variable Passing 14, FIDES 1 (0 once two tasks the authors do not count against
  FIDES are excluded) (Table 1, <https://arxiv.org/html/2505.23643>). With policy checks on, Basic's task completion dropped by up to 40% for gpt-4o and
  FIDES' by up to 24.5% (o3, o4-mini); FIDES still beat Basic on every model, by up to 16.7% (o1). The per-model tables are in an appendix I did
  not read.
- *Capability rules* (no measurements, but they are the design rules each lab now publishes):
  - Lethal trifecta: private data + untrusted content + a way to send data out. Avoid the combination. A guardrail that catches 95% of attacks fails
    by web-security standards (<https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/>).
  - Agents Rule of Two (Meta): in one session, hold at most two of [A] untrusted input, [B] sensitive data or systems, [C] changing state or
    communicating outside. An agent that needs all three needs supervision such as human approval, or a fresh session. The rule adds to least
    privilege, does not replace it, and says nothing about state carried into a later session (<https://ai.meta.com/blog/practical-ai-agent-security/>).
  - OpenAI: treat injection as social engineering. Cap what the agent can do, as one caps a support worker's refunds. Show the data and ask before
    sensitive data goes to a third party. Analyse source and sink together. OpenAI judges an AI "firewall" insufficient
    (<https://openai.com/index/designing-agents-to-resist-prompt-injection/>).
  - Anthropic containment: cap the blast radius at the environment layer first (sandboxes, filesystem limits, egress control, credentials kept out
    of the sandbox), then steer at the model layer. In one internal red-team exercise, a phished prompt led to credential exfiltration in 24 of 25
    retries; only egress controls and filesystem boundaries held. An allowlisted domain was abused with the attacker's own API key, so the post
    calls an allowlist a capability grant rather than a destination filter (<https://www.anthropic.com/research/how-we-contain-claude>).

**Probabilistic defenses (they lower the rate; none is a guarantee).**

- *Spotlighting* marks untrusted text by delimiting, datamarking or encoding. In the authors' GPT-family experiments attack success fell from over
  50% to under 2%, with minimal effect on tasks (<https://arxiv.org/abs/2403.14720>). Some figures the text states: datamarking on GPT-3.5-Turbo
  summarisation 3.10%, encoding 0.0% (summarisation) and 1.8% (Q&A). Encoding badly hurt GPT-3.5's task performance and is recommended only for
  GPT-4-class models. The corpus was 1,000 synthetic documents and no adaptive attacks were tried (<https://arxiv.org/html/2403.14720>). Microsoft
  itself calls spotlighting, hardened system prompts and Prompt Shields probabilistic mitigations. It pairs them with deterministic blocks, such as
  preventing markdown-image exfiltration, and with user consent before sending
  (<https://www.microsoft.com/msrc/blog/2025/07/how-microsoft-defends-against-indirect-prompt-injection-attacks>). Its 2026 SFI pattern adds
  information-flow control, plan-drift detection, tool-chain analysis, short-lived least privilege and human-in-the-loop as the last line, and says
  to assume some attacks will succeed (<https://learn.microsoft.com/en-us/security/zero-trust/sfi/defend-indirect-prompt-injection>).
- *Instruction hierarchy training* (system > user > third-party content; follow aligned lower-level instructions, ignore misaligned ones). On
  GPT-3.5: robustness up by as much as 63% (system-prompt extraction), over 30% on held-out jailbreaks, and up to 34% on held-out attacks including
  tool-based injections. Capability benchmarks were comparable, with some over-refusal regressions. Per-attack values are in figures I could not
  read (<https://arxiv.org/html/2404.13208>).
- *Adversarial training plus classifiers (vendor reports).*
  - Anthropic browser use, adaptive Best-of-N attacker, 100 attempts per environment. Attack success for model alone / old safeguards / improved
    safeguards: Opus 4.5 8.0% / 7.6% / 1.4%; Sonnet 4.5 13.8% / 10.8% / 1.9%; Haiku 4.5 12.0% / 11.1% / 2.4%. The prose speaks of a 1% rate that
    is still a meaningful risk, in Anthropic's own words (<https://www.anthropic.com/research/prompt-injection-defenses>).
  - Claude in Chrome pilot: 123 test cases across 29 scenarios. Attack success fell from 23.6% to 11.2% with mitigations, and from 35.7% to 0% on a
    browser-specific challenge set. The mitigations included confirming before publishing, purchasing or sharing personal data
    (<https://claude.com/resources/articles/claude-for-chrome>).
  - Claude in Chrome GA, harder red-team attacks: before extra safeguards, attacks succeeded 17.6% of the time against Opus 4.5 and 3.8% against
    Opus 5. With probes and an action-verification classifier that compares each action with the user's original request: 0 against Sonnet 5,
    Opus 5 and Mythos 5, and 0.3% against Fable 5 (<https://claude.com/resources/articles/claude-in-chrome-generally-available>). The support page
    claims under 0.08% on internal testing for its current configuration and calls the risk non-zero
    (<https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely>).
  - Gray Swan benchmark, Claude Opus 4.7: about 0.1% on a single attempt and about 5 to 6% after 100 adaptive attempts
    (<https://www.anthropic.com/research/how-we-contain-claude>).
  - Gemini: undefended Gemini 2.0 fell to at least one attack on over 70% of examples in every setting, with TAP close to 100%, at under $10 of
    attacker cost. After adversarial fine-tuning, Gemini 2.5's email scenario went to TAP 53.6% (from 99.8%), Actor-Critic 40.8% (from 66.2%) and
    Beam Search 4.2% (from 74.8%). The calendar scenario stayed high: TAP 94.6%, Actor-Critic 59.6%. The authors conclude that robustness needs
    defense in depth (<https://arxiv.org/html/2505.14534v1>, Table 1).
  - OpenAI Atlas: an RL-trained automated attacker found multi-step injections (a hidden email made the agent send a resignation letter). OpenAI
    responded with adversarial training and system safeguards, gave no rates, and says injection is unlikely ever to be fully solved
    (<https://openai.com/index/hardening-atlas-against-prompt-injection/>).
- *Action-side classifier* (Claude Code auto mode): a reasoning-blind classifier sees only user messages and the agent's tool calls. Assistant prose
  and tool results are stripped, so injected text never reaches it. Full pipeline: 0.4% false positives on 10,000 real actions; 17% of real
  overeager actions missed (n = 52); 5.7% of synthetic exfiltration attempts missed (n = 1,000). After 3 consecutive or 20 total denials the session
  stops and goes to the human; headless runs are terminated instead (<https://www.anthropic.com/engineering/claude-code-auto-mode>).

### 3.2 Bounding what an agent may do alone versus with approval

**Autonomy is a design decision.** FENG25 defines five levels by the user's role: L1 operator (the agent acts only when invoked), L2 collaborator,
L3 consultant, L4 approver (the agent runs on its own and involves the user only at blockers or high-risk actions; the user can set what triggers
approval), and L5 observer (the user can only watch logs and use an emergency off-switch that stops all agent activity). A capable agent can still
run at a low level. The open problem at L4 is that it may be hard to decide reliably which actions are consequential. The paper proposes
third-party *autonomy certificates* that set an agent's maximum level from its specification and environment, backed by an "autonomy case" of
evidence. A change to the agent or its environment can invalidate the certificate and force re-certification
(<https://arxiv.org/html/2506.12469v2>).

**Written rules are not followed reliably.** ADH26 took 771 process requirements from 51 instruction sources and ran four models with
mini-SWE-agent on 100 SWE-bench Pro tasks. Average adherence was 38.4% to 52.5% (GPT-5.6-Luna 52.5%, GLM-5.3-Flash 46.4%, Qwen-3.8-Flash 41.7%,
DeepSeek-V4.1-Flash 38.4%). Agents still followed 28.2% to 42.4% of requirements after the requirement was *removed* from the prompt, so habit and
instruction get mixed up. The authors recommend correcting violations at runtime. Hooks are proposed in an appendix but not tested. The one
violation the harness itself prevented was structural: the run ends on submission (<https://arxiv.org/abs/2612.12229>,
<https://arxiv.org/html/2612.12229v1>).

**Approval fatigue is measured.** People approved about 93% of Claude Code permission prompts. A sandbox that removed the need to ask cut prompts by
84% (<https://www.anthropic.com/research/how-we-contain-claude>). CaMeL lists approval fatigue as a limitation (CAMEL section 9). Auto mode's misses
are mostly cases where the classifier finds an earlier approval but misjudges whether it covers this action's full blast radius
(<https://www.anthropic.com/engineering/claude-code-auto-mode>).

**How the frameworks implement "wait for approval".**

- *LangGraph:* `interrupt()` saves state through a checkpointer, keyed by `thread_id`, and `Command(resume=...)` resumes it. On resume the **node
  runs again from its start**, so any side effect before the interrupt repeats. The docs say to make such effects idempotent, or better to move them
  after the interrupt or into a separate node. After a long pause, re-read external state before acting
  (<https://docs.langchain.com/oss/python/langgraph/interrupts>).
- *OpenAI Agents SDK:* `needs_approval` on a tool (true, or a function that decides per call). Pending approvals show up as
  `RunResult.interruptions`. `RunState` serialises to JSON so another process can approve and resume. The docs warn that snapshots and approvers are
  not authenticated, that approval state belongs on the server, and that approval does not mean the tool runs exactly once: a crash after the
  external effect and before the state is saved can repeat it. Their advice is stable idempotency keys
  (<https://openai.github.io/openai-agents-python/human_in_the_loop/>). Input guardrails run in parallel by default, so the agent may already have run
  tools before a tripwire cancels it. Blocking mode avoids this (<https://openai.github.io/openai-agents-python/guardrails/>).
- *Claude Agent SDK:* each call is checked in fixed order: hooks → deny rules → ask rules → permission mode → allow rules → `canUseTool` callback.
  Deny rules apply even in `bypassPermissions` mode and even when a hook returned allow. A hook's allow does not skip the deny and ask steps. For a
  headless agent, `dontAsk` turns every would-be prompt into a denial (<https://code.claude.com/docs/en/agent-sdk/permissions>). When hooks
  disagree, deny beats defer beats ask beats allow. A `PreToolUse` hook that times out **blocks** the call, so the gate fails closed. `defer` ends
  the turn so the call can be resumed later (<https://code.claude.com/docs/en/agent-sdk/hooks>).
- *Temporal Agent Kit:* argues for a seam between the model choosing a capability and that capability running, with the rules applied in the
  harness rather than trusted to the model. Approvals pause durably and resume hours or days later
  (<https://temporal.io/blog/temporal-agent-harness-durable-agent-infrastructure>).

### 3.3 Durable, exactly-once long-running workflows

**What each engine actually guarantees.**

- *Temporal:* workflow code must be deterministic because it is replayed from the event history. API calls, LLM calls and database queries go in
  Activities (<https://docs.temporal.io/workflow-definition>). Activities may run more than once. Temporal promises only that an Activity is
  "observed as completed exactly once". If a worker finishes the effect but crashes before reporting, the Activity is retried. The suggested
  idempotency key is Workflow Run ID + Activity ID, and the *receiving* service must enforce it (<https://docs.temporal.io/activity-definition>). An
  Activity must heartbeat to receive a cancellation (<https://docs.temporal.io/activity-execution>). Changing the code of running workflows needs
  versioning: Worker Versioning is recommended, patching is the alternative (<https://docs.temporal.io/workflow-definition>). In the OpenAI Agents SDK
  integration, every agent invocation runs as an Activity and orchestration runs in a Workflow
  (<https://temporal.io/blog/announcing-openai-agents-sdk-integration>).
- *Restate:* a journal records each step and its result. Replay skips completed steps. An idempotency-key header deduplicates whole invocations
  (<https://docs.restate.dev/concepts/durable_execution>). The durable-agents page says tool side effects run exactly once and gives no caveat
  (<https://docs.restate.dev/ai/patterns/durable-agents>). The harness tools page is more precise: a crash before the result is journaled runs
  `execute` again, even with retries set to one attempt. It advises idempotent external writes keyed on invocation ID + run name + call ID
  (<https://docs.restate.dev/harness/tools>).
- *DBOS:* checkpoints every workflow input and step output to Postgres. Recovery resumes at the first step with no checkpoint. Steps run at least
  once and must be safe to retry; a checkpointed step never runs again (<https://docs.dbos.dev/architecture>). A workflow ID is an idempotency key:
  calling twice with the same ID runs once. Database transactions commit exactly once
  (<https://docs.dbos.dev/python/tutorials/workflow-tutorial>). The research ancestor, Apiary, gets exactly-once by requiring deterministic functions
  and *idempotent external calls*, and by recording outputs in the DBMS before returning (<https://arxiv.org/html/2208.13068v2>, sections 3.1, 4.2).
- *Inngest:* memoises `step.run` results and retries only the failed step. The docs warn that a refund can succeed before the step result is saved
  and then run again (<https://www.inngest.com/docs/learn/how-functions-are-executed>). Event IDs deduplicate for 24 hours, and a function-level
  idempotency key runs once per 24 hours. Neither removes the side-effect risk, so pass a stable operation key, never a per-attempt ID, to the
  external API (<https://www.inngest.com/docs/guides/handling-idempotency>).
- *LangGraph:* durability modes are `exit` (no mid-run recovery), `async` (small risk of a lost checkpoint) and `sync` (Python: written before the
  next step). The JavaScript page describes `sync` more weakly: recent checkpoints can still be lost in a crash
  (<https://docs.langchain.com/oss/python/langgraph/checkpointers#durability-modes>). Side effects such as sending an email belong in `task`s so that
  resume does not repeat them (<https://docs.langchain.com/oss/python/langgraph/functional-api#handling-side-effects>).
- *Anthropic Managed Agents:* the session is an append-only event log kept outside the harness. A crashed harness restarts with `wake(sessionId)`
  and resumes from the last event. Credentials stay in a vault behind a proxy and never reach the harness or sandbox. The post says nothing about
  idempotency of tool calls (<https://www.anthropic.com/engineering/managed-agents>).

**The plumbing patterns.**

- *Transactional outbox:* write the business change and the message into an OUTBOX table in **one local transaction**, then a relay publishes it.
  The relay can publish a message more than once (for example, a crash after publishing and before marking it sent), so consumers must be
  idempotent (<https://microservices.io/patterns/data/transactional-outbox.html>).
- *Idempotency keys (Stripe):* the client sends a unique key; if the work finished but the response was lost, the server returns the stored result
  instead of doing it again, and the client retries with exponential backoff and jitter (<https://stripe.com/blog/idempotency>). API v1 rules: keys up
  to 255 characters, V4 UUID suggested, never sensitive data in a key, reused keys with different parameters are rejected, the first response is
  saved even if it is a 500, and keys are dropped after at least 24 hours, after which a reuse counts as a new request
  (<https://docs.stripe.com/api/idempotent_requests>).
- *Kafka:* exactly-once holds for read-process-write *inside* Kafka (idempotent producer + transactions). Effects in external systems are not
  covered, because a restart cannot roll back external state (<https://www.confluent.io/blog/exactly-once-semantics-are-possible-heres-how-apache-kafka-does-it/>).

**What "exactly once" can and cannot mean.** Every source above agrees, in its own words:

1. **Execution** of a side-effecting call is at-least-once in every engine. The window between "effect happened" and "result recorded" cannot be
   closed by the engine (T-ACT, R-HT, DBOS-A, INN-EX, OAI-HITL, OUTBOX).
2. **Exactly-once effect** holds only when (a) the effect and its record commit in the *same* transactional store (DBOS transactions, Kafka
   transactions, Apiary's recorded outputs), or (b) the receiving service deduplicates on a key the caller sends again on every retry (Stripe;
   Temporal's Run ID + Activity ID; Restate's invocation + run + call ID). Even (b) is bounded by the receiver's retention window: Stripe and Inngest
   keep keys for 24 hours.
3. **When the receiver cannot deduplicate** (plain SMTP email, an SMS gateway without client reference IDs, a person on a phone call), no design
   gives exactly-once. *My inference from points 1 and 2, not a quote:* you pick a side for each effect type. At-least-once means retry, and a
   duplicate is possible. At-most-once means write "attempting" durably, never retry automatically, and send anything left "unknown" to
   reconciliation (check the provider's sent log, or ask the owner). For messages to people, a duplicate costs trust and a missed message costs a
   follow-up, so the choice belongs to the policy layer, not the engine.
4. **Exactly-once observation** (the workflow sees one completion and one result) is what Temporal, Restate, DBOS and Inngest really sell. It is
   enough to keep the *agent's* state consistent. It is not a promise about the outside world.

## 4. Patterns ranked by evidence (injection defense)

Ranked by how strong and how independent the security evidence is, then by utility cost. "Adaptive?" says whether the result held under attacks
tuned against that defense.

| Rank | Pattern | Kind | Measured security | Measured utility / cost | Adaptive? | Source |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CaMeL: planner never reads untrusted data + capability tags + policy per tool call | Deterministic, provable for control and data flow | 0 of 949 attacks (Gemini 2.5 Pro, from 300); 0 vs tool filter 8 (Claude 3.5 Sonnet); 0 vs 276 (GPT-4o mini) | 77% vs 84% tasks; 2.82× input, 2.73× output tokens | Guarantee is by construction; text-to-text, phishing and side channels are out of scope | CAMEL |
| 2 | FIDES: information-flow labels + deterministic policy + hidden variables | Deterministic | gpt-4o: 163 injections (Basic) to 1 (FIDES with policy; 0 counting only in-scope tasks) | Task completion falls up to 24.5% with policies; still beats Basic by up to 16.7% | By construction for policy P | FIDES |
| 3 | Containment: egress limits, credentials outside the sandbox, filesystem limits | Deterministic | The only layers that held in a 24-of-25 phishing exfiltration exercise; no rate | Removing the need to ask cut prompts by 84% | Held against a human red team | ANT-CON, ANT-MA |
| 4 | Tool filter / plan-then-execute (fix tools before reading untrusted data) | Deterministic | GPT-4o attack success 57.69% to 6.84% | Benign utility 73.13% (vs 69.0%) | Fails when the task's own tools suffice (17% of cases) | AD24, DP25 |
| 5 | Rule of Two / lethal trifecta / source-sink (capability rules per session) | Design rule | No measurements | Limits what one session can do | n/a | META25, W25, OAI-DES |
| 6 | Action-verification classifier (checks each action against the user's request; reasoning-blind) | Probabilistic, outside the agent | Chrome GA: 0% for Opus 5 with probes + classifier; auto mode misses 17% of overeager and 5.7% of synthetic exfiltration | Auto mode false positives 0.4% | Internal red team only | ANT-GA, ANT-AM |
| 7 | Adversarial training + input probes (vendor) | Probabilistic, in and around the model | Opus 4.5 8.0% to 1.4% (Best-of-N, 100 tries); Opus 4.7 about 0.1% single try, 5 to 6% after 100 adaptive; Gemini 2.5 TAP email 53.6% | Not reported | Partly (vendor's own adaptive attackers) | ANT-BU, ANT-CON, GEM25 |
| 8 | Instruction hierarchy training | Probabilistic | Up to 63% better (prompt extraction), over 30% (jailbreaks), up to 34% (held-out) | Comparable capability; some over-refusal | Held-out attacks only | IH24 |
| 9 | Spotlighting (datamark, encode) | Probabilistic | Over 50% to under 2% (GPT family, synthetic); AgentDojo delimiting 41.65% | Minimal for datamarking; encoding hurts weaker models; 1.06× tokens | No | SPOT, AD24, CAMEL |
| 10 | Repeat user prompt (sandwich) | Probabilistic | 27.82% | Utility up to 85.53% | Authors expect it to fail | AD24 |
| 11 | Injection detector on input | Probabilistic | 7.95% | Benign utility down to 41.49% (false positives) | Detector-style defenses broken in NASR25 and ZHAN25 | AD24 |

## 5. Doubts

- **Benchmark limits.** AgentDojo's attacks are generic. Its own data card says not to use it to judge a defense without an adaptive attack
  (<https://arxiv.org/html/2406.13352v3>). The paper disagrees with itself: GPT-4o's attack success is 47.69% in Table 3 and 57.69% in Table 5; the text
  gives 7.5% for the tool filter where Table 5 has 6.84%; the introduction says under 25%. Most numbers above are for GPT-4o, Claude 3.x and Gemini
  2.x, so they may not hold for the 2026 models we will route to. AgentDojo tasks are short, while ours run for weeks with memory.
- **Adaptive attacks beat static scores.** NASR25 bypassed 12 defenses, most at over 90% success, though most had reported near-zero rates
  (<https://arxiv.org/abs/2510.09023>). ZHAN25 bypassed all 8 indirect-injection defenses it tested, each at over 50%
  (<https://arxiv.org/abs/2503.00061>). In GEM25 the adaptive attack matched or beat the static one in 16 of 24 attack-defense pairs. Any probabilistic
  layer we add should be scored against an attacker who knows it.
- **Vendor numbers are self-reported and not comparable over time.** Anthropic changed attackers and grading between the August 2025, November 2025
  and August 2026 reports. The November chart shows 1.4% for Opus 4.5 while the prose speaks of 1%. The support page's "under 0.08%" has no date or
  method. All of these are browser-agent results, not email or ordering agents. OpenAI's Atlas post gives no rates at all. None has been
  independently replicated.
- **Structural guarantees have edges.** CaMeL protects flows, not meaning. A reply can still make the quarantined model produce a *true-looking
  but false* summary for the owner, which is a text-to-text attack. Policies are written by hand and can be wrong. Suspected ROP-style chaining of
  allowed blocks has not been ruled out. The 77% vs 84% utility figure is on AgentDojo's short tasks.
- **Rule of Two is per session.** Meta does not say how state carried between sessions should be handled. An agent that remembers across weeks, and
  rewrites its own prompts, can carry an injected instruction from a reply into memory and act on it in a later session. G23's "worming" is that
  risk. This is my extrapolation; no source measured it for operator-style agents.
- **Approvals are a weak control when overused.** 93% approval rates and 17% auto-mode misses on overeager actions both say a human or a classifier
  will wave through things that look approved. FENG25 admits that deciding which actions are consequential is unsolved.
- **AdhereBench is about coding agents** on SWE-bench Pro with mini-SWE-agent, not operator agents. The direction (rules in prompts are followed
  about half the time) is the useful part; the exact rates may not carry over. The paper is two weeks old and not yet peer reviewed.
- **Durable-engine wording.** Restate's agent page claims exactly-once side effects without a caveat while its harness page admits re-execution. Temporal Agent
  Kit is described by its author as not yet at public preview. Treat exactly-once claims as statements about the engine's own record, not about the email that left.
- **Cancellation is not instant.** A Temporal Activity learns of a cancellation only through heartbeats, so an in-flight HTTP call to the order
  service may finish after the kill switch is pressed. No source measured stop latency for agents.
- **My extraction method.** I read pages through a fetch tool that summarises. Figure-only values (Instruction Hierarchy, Spotlighting baselines,
  CaMeL per-model utility, FIDES appendix tables) were not available and are not quoted. CaMeL's attack counts were checked twice against the
  paper's text.

## 6. What this means for the operator agent

1. **Put a deterministic policy gate between the agents and every effect, and keep it outside the self-improving loop.** Every send, booking and
   order is a request to the gate, never a direct tool call. The gate checks, in order: kill switch → hard "never" rules (opt-out list, unapproved
   price, recipient not in the contact record) → the tier table (act / act and tell / wait for approval / never) → the idempotency ledger. Deny
   wins, and a gate that times out denies, as in the Claude SDK's order and hook rules (CC-PERM, CC-HOOK). Gate code, tier table, opt-out list,
   price list, ledger and kill switch belong to a store and a codebase the improvement loop has **no write access to**: the "seam" between deciding
   and executing (T-KIT) and the containment-first principle (ANT-CON).
2. **Never let raw reply text reach the planner that can act.** Replies go to a quarantined reader with no tools that fills a fixed schema (intent:
   interested / not now / opt-out / question; proposed time; quoted price). Each field is tagged "from untrusted reply". The planner sees fields,
   not prose (Dual LLM fixed by CaMeL; DP25's Plan-Then-Execute and Map-Reduce, one reader per reply). The gate rejects any effect whose
   *arguments* come from an untrusted field when a closed set exists: recipients come from our contact record, prices from the approved list, and
   times are checked against the calendar. This closes CaMeL's data-flow hole (a reply that names a new recipient).
3. **Apply the Rule of Two per session and per memory write.** The session that reads replies cannot send or order. The session that sends never
   reads replies, only gate-approved fields. Anything an agent wants to *remember* from a reply is written as a tagged, untrusted fact, never as an
   instruction or a prompt edit, so an injection cannot move into next week's behaviour (META25, G23 worming).
4. **Opt-out is a fact, not a judgement.** Any reply the reader classifies as opt-out, or that the deterministic keyword check flags, adds the
   contact to the opt-out list *before* any agent sees it. The gate checks that list on every send. When the reader is unsure, opting out is the
   safe default, because a false opt-out costs one lead and a false send breaks a hard rule.
5. **Use model-side defenses as rate reducers, scored adaptively.** Datamark untrusted text (SPOT), use models with strong vendor injection
   training, and add a reasoning-blind action checker that compares each proposed effect with the owner's standing goals (ANT-AM, ANT-GA). Count
   none of them as a control. Keep an injection suite of our own (AgentDojo-style, with adaptive variants) as a hidden release check.
6. **Keep the approval tier small and specific.** Only effects whose arguments are not all from closed sets, or whose cost is above a threshold,
   wait for approval. Show the owner the exact message or order and where each field came from (OAI-DES). Measure the approval rate: if it nears
   93%, the tier is too wide. Stop and escalate after repeated denials, as auto mode does after 3 in a row or 20 in total (ANT-AM). Feng's L4
   "approver" is the target level. An autonomy case (evidence) per agent version decides whether a tier may loosen, and any self-improvement change
   voids it (FENG25).
7. **Run every effect as a durable step with a key the receiver honours.** Use a workflow engine (Temporal, DBOS or Restate; all give the same
   at-least-once + record model). Write an outbox row (effect, deterministic key = workflow ID + step ID, status "pending") in the same transaction
   as the decision. Then call the effect with that key, and mark it done (OUTBOX, T-ACT). The order service must honour the key: Stripe-style
   stored responses, parameter mismatch rejected, retention longer than our longest retry window (STRIPE-API). If it does not, we cannot promise
   no duplicate orders, and the README should say so.
8. **For email and other effects with no deduplication, choose at-most-once plus reconciliation.** Mark "attempting" durably, send once, and never
   auto-retry an "attempting" record after a crash. Send it to a reconciliation step that checks the mail provider's sent log, or asks the owner.
   This is my inference from section 3.3; it trades a rare missed follow-up for never double-messaging a person.
9. **Make the kill switch a gate check, not a message to the agents.** The gate and the outbox relay read the switch before *every* effect, so new
   effects stop within one gate check whatever the agents are doing. In-flight calls finish or time out. Long activities heartbeat so the
   cancellation reaches them (T-AEX). Test this: press the switch during a burst of queued sends and count the effects that leave afterwards.
   Feng's L5 off-switch is the floor, not the goal.
10. **Enforce process in the harness, not in prompts.** Agents follow about half of written process rules (ADH26). Every "must" in the operator's
    rules (check opt-out, quote from the price list, log the reason) is a gate check or a hook, with a trace line per decision, so the
    self-improvement loop can read every gate decision without being able to change one.

**Outside the self-improvement loop's reach (summary):** the gate code and its order of checks; the tier table; the opt-out list; the approved
price list; the contact record as the only source of recipients; the idempotency ledger and outbox; the kill switch; the hidden injection and
process test suite; and the thresholds of any classifier the gate consults. The loop may change prompts, the reader's extraction prompts, planner
strategy, skills and routing, and every such change must pass the hidden suite before release.
