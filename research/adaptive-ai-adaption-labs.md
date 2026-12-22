# Adaptive AI at Adaption Labs: what adapts, how often, and how they keep it safe

Read on 22 December 2026 from Adaption's own website, blog, docs (and the public repository behind the docs), its founders' papers
and the one conference talk page found. Press was not used for any technical claim. Each claim names its source alias, and section 2
has the links. Numbers are copied exactly. Where a page would not open, it says so.

The question: last week our delivery system rebuilt and hot-swapped its own app while serving customers. Our design now adapts the
*work* to each customer during a task, but changes the *system* only at boundaries, after a gate shows the new version beats the old
one on held-out cases. Adaption sells "adaptive AI". Is our view too conservative?

## 1. In one paragraph

Adaption (founders Sara Hooker, CEO, and Sudip Roy; Hugo Larochelle as scientific lead in an advisory role) says AI should keep learning after
it is deployed. Its own glossary defines continual learning as a model that keeps learning as data and goals change, instead of staying
fixed after one training run (LLMS), and its homepage promises "continuous learning at inference" (HOME).

Every method it has published with numbers is a bounded loop that runs offline and hands back a versioned artefact:

- **AutoScientist** changes data, recipe and weights through SFT or DPO. It stops at a target win rate or an iteration budget and
  returns the checkpoint from the best iteration, which is not necessarily the last (DOCS-AS).
- **Harness search** learns from training-set trajectories and is measured on 140 held-out tasks with no overlap (B-HARN).
- **Serving-configuration search** runs on a benchmark server. A configuration counts only if it meets every latency limit (B-CF).
- **A data checklist** is written by an agent, and each pass produces a new version (B-CHK).

The only thing documented to change while serving is agentic memory. Memory is kept per user and per stack, built in the background
after a response completes, and the user can view, edit and delete it (DOCS-IS). Adaptation in real time without training is stated
as future work (B-AS). No published mechanism stands behind "continuous learning at inference". The docs never mention self-improving,
continual or continuous learning (DOCS-REPO).

On regression, reward hacking, data poisoning, rollback and cross-customer flow, the company says almost nothing. One founder's own
paper is the strongest primary evidence that a check the optimiser can reach gets overfit (LI25). So their work does not argue for a
product that rewrites its own code or weights while serving. In practice they do what we plan to do: change per-user state live, and
change the system in gated, versioned steps. Their gate is weaker than ours, because it uses evaluations taken from the customer's own
data and the judge is not named.

## 2. Sources

| Alias | Title | Author / org | Date | Link | Read |
| --- | --- | --- | --- | --- | --- |
| HOME | Homepage and its markdown copy | Adaption | undated | <https://adaptionlabs.ai/> , <https://adaptionlabs.ai/index.md> | full |
| LLMS | llms.txt (product facts and glossary) | Adaption | undated | <https://adaptionlabs.ai/llms.txt> | full |
| INFO | What is Adaption, and How Does its Full-Stack Adaptive Intelligence Platform Work? | Adaption | 1 Dec 2026 | <https://adaptionlabs.ai/info/what-is-adaption> | full |
| ENT | Enterprise page | Adaption | undated | <https://adaptionlabs.ai/enterprise> | full |
| RES | Research page | Adaption | undated | <https://adaptionlabs.ai/research> | full |
| AS-PAGE | AutoScientist product page | Adaption | undated | <https://adaptionlabs.ai/auto-scientist> | full |
| AD-PAGE | Adaptive Data product page | Adaption | undated | <https://adaptionlabs.ai/adaptive-data> | full |
| B-AD | Adaptive Data: Designed for Change | S. Hooker, S. Roy | 24 Feb 2026 | <https://adaptionlabs.ai/blog/adaption-launches-adaptive-data-beta> | full |
| B-BLUE | Blueprint: A Specification Layer for Adaptive Data | S. Hooker, S. Roy | 17 Mar 2026 | <https://adaptionlabs.ai/blog/blueprint> | full |
| B-TOG | Build Models Shaped By Adaptive Data and Together AI | S. Hooker, S. Roy, M. Ryabinin | 30 Apr 2026 | <https://adaptionlabs.ai/blog/together-ai> | full |
| B-AS | AutoScientist: Automating the Science of Model Training | Adaption Research Staff | 13 May 2026 | <https://adaptionlabs.ai/blog/autoscientist> | full |
| B-ADMM | Beyond Text: Adaptive Data for the Multimodal Era | S. Hooker, S. Roy | 2 Jun 2026 | <https://adaptionlabs.ai/blog/adaptive-data-multimodal> | full |
| B-TINY | Tiny AutoScientist: Supersized Intelligence for Small Models | S. Hooker, S. Roy | 10 Jun 2026 | <https://adaptionlabs.ai/blog/tiny-autoscientist> | full |
| B-HL | Hugo Larochelle Joins Adaption as Scientific Lead | S. Hooker, S. Roy | 2 Jul 2026 | <https://adaptionlabs.ai/blog/hugo-larochelle> | full |
| B-MM | AutoScientist Goes Multimodal | S. Roy | 16 Jul 2026 | <https://adaptionlabs.ai/blog/multimodal-autoscientist> | full |
| B-API | AutoScientist API: Automated Model Training | S. Roy | 28 Jul 2026 | <https://adaptionlabs.ai/blog/autoscientist-api> | full |
| B-AISG | Adaption and AI Singapore Pilot to Improve Model Training Efficiency in Southeast Asia | S. Roy, D. Liu | 4 Aug 2026 | <https://adaptionlabs.ai/blog/ai-singapore-sovereign-ai-pilot> | full |
| B-MEM | Better Agent Memory Starts Before Retrieval | B. Jagatha, S. Roy | 13 Aug 2026 | <https://adaptionlabs.ai/blog/agent-memory-write-time> | full |
| B-HARN | A Better Harness Can Unlock Smaller Models | D. Naik, S. Roy | 9 Sep 2026 | <https://adaptionlabs.ai/blog/a-better-harness-can-unlock-smaller-models> | full |
| B-INV | Invent a Dataset: Measuring Dataset Generation Abilities with Zero Seed Data | S. Singh, A. Djurisic, S. Hooker, G. Onilude, S. Roy | 1 Oct 2026 | <https://adaptionlabs.ai/blog/measuring-dataset-generation-abilities-with-zero-seed-data> | full |
| P-INV | Invent a Dataset: Measuring Dataset Generation Abilities with Zero Seed Data (arXiv 2610.01674) | S. Singh, A. Djurisic, G. Onilude, S. Roy, S. Hooker | v1 1 Oct 2026, v2 18 Oct 2026 | <https://arxiv.org/abs/2610.01674> , <https://www.alphaxiv.org/abs/2609.invent-a-dataset-zero-seed> | abstract, plus the alphaXiv page's evaluation details |
| B-CHK | Automated Data Quality Control With Agentic Checklists | W.-Y. Ko, S. Hooker | 8 Oct 2026 | <https://adaptionlabs.ai/blog/automated-data-quality-control-with-agentic-checklists> | full |
| B-MLCR | Self-Improving Intelligence for Long-Context Medical Reasoning | W. Marcilio Junior, S. Roy | 29 Oct 2026 | <https://adaptionlabs.ai/blog/self-improving-intelligence-for-long-context-medical-reasoning> | full |
| B-EXP | Expand: Automatic Data Coverage for Customized Model Training | Adaption Research Team | 12 Nov 2026 | <https://adaptionlabs.ai/blog/expand> | full |
| B-CF | Cloudflare and Adaption: Self-Improving Intelligence for Optimized Inference | D. Naik, S. Roy | 1 Dec 2026 | <https://adaptionlabs.ai/blog/cloudflare-and-adaption-self-improving-intelligence-for-optimized-inference> | full |
| B-VIS | Visualize: The Interface for Understanding Your Data | S. Shahid, S. Roy | 8 Dec 2026 | <https://adaptionlabs.ai/blog/visualize> | full |
| DOCS-IS | Inference Stacks: key concepts (memory, sandboxes, scope) | Adaption docs | live 22 Dec 2026 | <https://docs.adaptionlabs.ai/inference-stacks/key-concepts/> | full |
| DOCS-AS | AutoScientist docs: overview, running, interpreting results, quickstart, data augmentation, train from checkpoint, download | Adaption docs | live 22 Dec 2026 | <https://docs.adaptionlabs.ai/autoscientist/overview/> | full |
| DOCS-REPO | Source of the docs site (46 of 47 doc files searched for adaptation and safety terms) | Adaption | pushed 22 Dec 2026 | <https://github.com/adaptionlabs/adaption-api-docs> | full text search |
| PRIV | Privacy policy, terms of service | Adaption | unknown | <https://adaptionlabs.ai/privacy-policy> , <https://adaptionlabs.ai/terms-of-service> | **could not open**: the text loads in the browser by script, and neither the fetch nor the raw HTML held it |
| TALK | Adaption Labs: Gradient-Free Continual Learning (AI Engineer World's Fair 2026) | S. Hooker | not stated | <https://ai.engineer/talks/XEd_SRVHBgU-adaption-labs-gradient-free-continual-learning> | summary written by the conference site; the transcript did not load |
| SH | Personal homepage | S. Hooker | undated | <https://www.sarahooker.me/> | full |
| SLOW | On the Slow Death of Scaling (SSRN 5877662) | S. Hooker | Jan 2026 (date from a secondary page) | <https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5877662> | **could not open** (HTTP 403). Only a secondary summary was read: <https://academy.dair.ai/papers/on-the-slow-death-of-scaling> |
| LI25 | The Leaderboard Illusion (arXiv 2504.20879) | S. Singh, ..., S. Hooker (13 authors) | 29 Apr 2025 | <https://arxiv.org/abs/2504.20879> | abstract |
| CT24 | On the Limitations of Compute Thresholds as a Governance Strategy (arXiv 2407.05694) | S. Hooker | 8 Jul 2024 | <https://arxiv.org/abs/2407.05694> | abstract |
| HL20 | The Hardware Lottery (arXiv 2009.06489) | S. Hooker | 14 Sep 2020 | <https://arxiv.org/abs/2009.06489> | abstract |
| PIE19 | What Do Compressed Deep Neural Networks Forget? (arXiv 1911.05248) | S. Hooker, A. Courville, G. Clark, Y. Dauphin, A. Frome | 13 Nov 2019 | <https://arxiv.org/abs/1911.05248> | abstract |

Other sources:

- **Blog posts read by title only.** The blog index (<https://adaptionlabs.ai/blog>) lists 29 posts. The 13 not read in full are product
  launches, grants, partnerships and programmes: Forge, Expand Your World, Introducing Invent a Dataset, the Adaptive Data API and
  SDK, two challenges, the ambassador programme, two grant programmes, NCS, Adaption for Startups, and two others.
- **Sources the posts cite, not opened.** The Harvey Legal Agent Benchmark post, Wisedocs' MLCR pages, the Mem0 repository and the
  SGLang cookbook.
- **Press, not opened and not relied on.** Fortune (4 Feb 2026) and TechCrunch (22 Oct 2025 and 13 May 2026). Their titles and the
  quotes attributed to them came from search results.

## 3. What "adaptive AI" means to them (question 1)

**Their definition.** Adaption calls itself a lab and platform for intelligence that keeps learning and adapting at every layer:
data, model weights, harnesses and user interfaces (INFO). It is built on three pillars, all meant to produce systems that
continuously learn and improve in deployment (B-AD). Its research page lists learning in real time, adaptive compute, on-the-fly
alignment and dynamic learning strategies as research areas (RES). Hooker's own page says the company is betting against scaling and
building efficient AI that keeps learning (SH).

**What actually adapts, when, and from which signal**, as far as the published material shows:

| What changes | Product | When | Signal | Source |
| --- | --- | --- | --- | --- |
| Training data: rewritten, expanded, invented, filtered | Adaptive Data: Improve, Invent, Expand, Forge, Blueprint | An offline job on one customer's dataset | Rules the customer sets (length, tone, safety, content policy) and a quality score | B-AD, B-BLUE, B-EXP, AD-PAGE |
| Weights (LoRA or full), training recipe, hyperparameters | AutoScientist | An offline run of iterations. Each iteration adds data, trains, evaluates and revises the recipe, until it reaches `target_win_rate` or `max_iterations` | Win rate of the adapted model against the base model, or against your own checkpoint under `warm_start`, on evaluations taken from your dataset after an evaluation holdout | DOCS-AS |
| Harness (tools, context handling, loop, delivery checks); weights unchanged | AutoScientist "gradient-free" configuration | Offline | Recurring failure patterns in training-set trajectories, then held-out tasks | B-HARN, B-MLCR |
| Serving configuration (SGLang settings) | AutoScientist for inference | Separate tuning runs. It "can build on prior experience" to retune as workloads change | Measured speed and p95 latency under a target workload | B-CF |
| Data-quality checklist | Discovery Agent | Can run continuously as experiments pile up. Each pass produces a new version | Critiques taken from past AutoScientist runs. A person may review it but need not | B-CHK |
| AutoScientist's own search policy | AutoScientist | Between runs | A limited number of historical runs; knowledge carried from one model family to the next | B-AS, B-CF |
| Agent memory (preferences, decisions, facts) | Inference Stacks | **While serving**, but only after a response completes, in the background. Relevant memories are added to the instructions before the next response | The conversation | DOCS-IS, B-MEM |

How often things change, in short:

- **Per request:** only memory, and only after the request has been answered (DOCS-IS).
- **Real time without training:** future work. The May 2026 AutoScientist post says they are working on it (B-AS).
- **Talk:** the conference site's summary of Hooker's talk gives the same picture. It names continuous adaptation through interaction
  as the mandate, adaptive test-time compute as future work, and win rate against the original model as the signal, with a 60%
  target as the exit (TALK, page summary rather than her words).
- **Our reading:** "adaptive" means two things here. First, automated offline customisation loops for each customer. Second,
  per-user memory at serving time. It does not mean live updates to weights or code.

## 4. Methods and published results (question 2)

All of these are Adaption's own evaluations, which its llms.txt states openly (LLMS).

| Claim | Number, exactly as published | Benchmark and baseline | Source |
| --- | --- | --- | --- |
| AutoScientist vs human-set training | "an average of 35% across all runs"; win rates "improved from 48% to 64%" | In-house evaluations specialised by domain; 8 verticals; 5k-100k datasets; baseline set by in-house research staff | B-AS |
| The same, on the overview page | "11% average relative improvement" over baselines; "5% improvement over human-configured training recipes"; "up to 35%"; Finance 18%, Technology 15%, Medical 12%, Enterprise 12% | Not stated | INFO |
| Configuring the harness only, weights unchanged | MLCR correctness 58.1% to 75.2%; +2.5 to +17.1 points across DeepSeek V4 Flash, Qwen 3.8 27B and GLM 5.3; DeepSeek V4 Flash within 4.9 points of Claude Opus 5.5 (80.1%) at "15.4x cheaper processing"; completeness 76.4% to 93.9%; Medium questions 62 to 95 of 123 | Held-out MLCR cases, 246 questions, MLCR v1.1 grading with a three-model jury | B-MLCR |
| Robustness to filler pages | Plain harness 65.9% on clean records, down to 52.4% with filler; searched harness 75.6% clean, 74.4% with filler | MLCR, DeepSeek V4 Flash | B-MLCR |
| A better harness on a legal agent benchmark | Qwen3.6-27B 67.10% to 85.92% (harness), then 88.03% (plus post-training); GLM-5.2 88.39% to 90.64%; tasks passing every criterion 5.67% to 9.22%; missing-path write failures 120 to zero | Harvey LAB, 140 held-out tasks with no overlap with the tasks used to find patterns | B-HARN |
| Token efficiency of the harness | Qwen 84.13% using 8.06M input tokens vs Prime Agent 17.48M ("54% fewer"), 0.79 points behind; OpenCode 75.40% at 6.38M; GLM 92.06%, beating Prime Agent by 3.96 points with 18% fewer tokens | Smaller LAB subset | B-HARN |
| Tuning the serving configuration | 33% to 73% faster per user than defaults (DeepSeek-V3.2 +73%, GLM-5.3-Flash +62%, GLM-5.2 +50%, GLM-5.3 +33%); 59.5 vs 56.7 and 66.2 vs 60.5 tok/s/user against expert configurations; 2 trials vs 10 for Codex CLI | One 8x B200 server; a configuration counts only if p95 time to first token ≤ 8 s and p95 end-to-end ≤ 35 s | B-CF |
| Memory written at write time | LongMemEval 90.6 vs 71.6 (Mem0 OSS) vs 60.6% (full history); LoCoMo 88.2 vs 82.2; BEAM 61.3 vs 39.7; knowledge updates 75.6% to 94.9%; preference retention 76.7% to 96.7%; 97% fewer tokens on long conversations; p95 latency down 67% | Mem0 OSS as reproduced by them; answering model not named | B-MEM |
| Data filtered by an agentic checklist | "relative win rates 9.4% to 13.2% higher"; medical +12.1%, corporate business +8% (Gemma4-31B, LoRA, 10 runs) | 10,000 filtered vs 10,000 random examples from a pool of 70,000 (Llama3.3-70B) | B-CHK |
| Inventing a dataset from no seed data | 17% relative quality gain; 19% diversity gain, from parity at 200 samples to 37% at 20K | 5 frontier APIs, 8 task types | P-INV |
| Training on invented data | Top-1 share 54% vs 25% (base) vs 9% (Claude Opus 5) on Llama-3.3-70B; on Qwen3.5-9B the base model scored 44% vs 38% for Invent | Judge: Gemini 3.1 Pro, which is also one of the competing generators | P-INV (alphaXiv) |
| Data quality | "82% increase in data quality"; "3.4 million" processed artefacts | No baseline or method given | B-AD, INFO |
| Vision data | "average win rate of 67%" | 5 vision datasets; models not named | B-ADMM |
| AI Singapore pilot | About 1 million samples enhanced, about 750,000 localised, 56 engineering hours saved | No model scores reported | B-AISG |

## 5. How they handle the risks of a system that changes itself (question 3)

| Risk | What they say | Source |
| --- | --- | --- |
| Regression | The download is the best iteration's checkpoint, which may not be the last. Under `warm_start`, each iteration is compared against *your* checkpoint, so the win rate measures what training added. The docs warn that a run marked `succeeded` may only have used up its iterations, so compare `best_win_rate` with the target. Nothing checks tasks outside the customer's own evaluation, and no results are broken down by slice. | DOCS-AS |
| Regression hidden by the average | The company says nothing. Hooker's own 2019 paper shows a top-line score can hide damage that falls on a small, atypical subset of examples. | PIE19 |
| Forgetting | Named as a main reason fine-tuning fails. The fix is to mix in general rows; the quickstart example makes them 40% of the augmented set, and the docs say general rows help the model keep broader skills. AutoScientist adds data to limit forgetting. No measurement of forgetting is published. | B-AS, DOCS-AS, B-AISG |
| Overfitting | Watch training loss against evaluation loss. The harness and MLCR results use held-out tasks. Small models overfit easily, which makes continuous learning hard. | DOCS-AS, B-HARN, B-MLCR, B-TINY |
| Reward hacking and gaming the judge | **The company says nothing.** The judge for the win rate is not named in the docs. In P-INV the downstream judge is one of the competing generators. In B-CF, faster configurations that broke a limit were rejected: OpenCode at 78.6 tok/s/user and Prime Agent at 75.3 failed the 8 s p95 time-to-first-token limit. | DOCS-AS, P-INV, B-CF |
| Gaming, the founder's own research | Undisclosed private testing and retracting unwanted scores distort a public leaderboard. Examples: 27 private variants tested before one release, and unequal shares of data (19.2% for Google and 20.4% for OpenAI, against 29.7% for 83 open-weight models combined). Extra data from the arena distribution gives up to 112% relative gains there, which the authors read as overfitting to the leaderboard rather than general quality. | LI25 |
| Data poisoning | **Nothing.** Memory is appended, with each new entry noting what it supersedes; extracted memories are not checked. The quality checklist is written by an agent from past runs, and human review is optional. | B-MEM, B-CHK |
| One user's data reaching another | Memory is kept per user and per stack. A stack can be called only by its owner, with the organisation's key. Code sandboxes are per user. Under zero data retention every run is ephemeral. Checkpoints are 100% owned by the customer and can be downloaded. Whether customer data trains shared models or AutoScientist's own learning across runs could not be checked: PRIV would not open. | DOCS-IS, INFO, B-API, PRIV |
| Evaluation before a change takes effect | Inside AutoScientist, every iteration is evaluated against the target win rate. Deploying is the customer's choice, and no approval step or gate is described. In the AI Singapore pilot, the client's team designed the evaluation criteria and reviewed intermediate and final outcomes. | DOCS-AS, B-API, B-AISG |
| Rollback | **Nothing.** The closest things: checkpoints are portable files, `run.warm_start` records the repository and exact commit a run started from, and users can delete memories by hand. | DOCS-AS, DOCS-IS |

## 6. Efficiency and cost (question 4)

The founders' position has three parts.

- **Scale is not the only lever.** Tiny AutoScientist targets models from 0.8B to 8B and argues that capability does not come from
  scale alone, and that a small model trained carefully beats a large one trained carelessly on a narrow task (B-TINY).
- **Measure the whole system.** The harness post defines efficiency as useful work done for a given inference budget by model and
  harness together (B-HARN).
- **Show cost alongside score.** Examples: 5x to 15.4x cheaper processing than Claude Opus 5.5 on MLCR (B-MLCR), and 97% fewer tokens
  for answers built from memory (B-MEM).

Before founding the company, Hooker argued:

- **The hardware lottery (HL20).** Ideas often win because they fit the available hardware, not because they are better.
- **Compute thresholds (CT24).** The link between training compute and risk is uncertain and changing fast, so compute thresholds are a
  weak governance tool.
- **The slow death of scaling (SLOW, not opened).** A secondary summary says it reports that 8B models (Llama-3 8B, Aya 23 8B) now beat
  Falcon 180B and BLOOM 176B. It also says scaling laws reliably predict only pre-training loss, and that future gains will come from
  inference-time compute, synthetic data and interfaces. Treat this as unverified until the SSRN text is read.

The conference site's summary of the talk gives two more claims (TALK):

- growing pre-training is no longer the best use of compute;
- frontier labs will not scale pre-training another 4x on the current architecture.

## 7. Where they agree or conflict with our view (question 5)

**(a) Learn offline, promote at a boundary after a gate.**

- **What they do agrees.** Every loop with numbers is offline, has a budget and selects the best iteration. The harness and MLCR
  results use held-out tasks (B-HARN, B-MLCR). The serving search counts a candidate only if it passes every hard limit (B-CF).
- **What they say conflicts.** "Continuous learning at inference" is a slogan, and real-time adaptation without training is the stated
  next step (HOME, B-AS).
- **Their gate is weaker than ours.** The win rate is measured on evaluations taken from the customer's own dataset, and the judge is
  not named. The run stops at a target or a budget, and `succeeded` does not mean the target was reached (DOCS-AS). Deciding to deploy
  is left to the customer (B-API).

**(b) Adapting per customer, with nothing crossing to other customers.**

- **They agree for data, weights and memory.** Memory is per user and per stack, checkpoints belong to the customer, and runs are
  ephemeral under zero data retention (DOCS-IS, INFO).
- **They are silent one level up.** AutoScientist improves itself from historical runs and carries knowledge across model families.
  The checklist agent learns from past runs (B-AS, B-CF, B-CHK). Whose runs these are, and what is stripped out first, is not stated.

**(c) Agents game any check they can reach.**

- **The company says nothing.** Its own practice includes a judge that is also a competitor (P-INV), and a quality standard written
  by an agent with human review optional (B-CHK).
- **The CEO's research supports the view.** LI25 shows that selecting among many private tries against a check you can reach inflates
  the score. This matches our gating note:
  `/Users/tekbug/Documents/codebase/trp/delivery-challenge-iv/research/rsi-safety-and-gating.md`.

## 8. Doubts

1. **Unexplained figures.** The headline 35% has no stated metric or base. The overview page gives 11%, 5% and "up to 35%" for what
   reads as the same comparison (B-AS, INFO). The 48% to 64% win rates are the only numbers with a defined meaning.
2. **No published method behind:**
   - "guaranteeing frontier AI performance in days instead of months" (B-TINY);
   - the 82% data-quality figure (B-AD);
   - "SOC 2 certified" infrastructure (LLMS, ENT);
   - "Deploy a Self-Improving Model" (INFO). No docs page mentions self-improving, continual or continuous learning (DOCS-REPO).
3. **Not released.** Real-time adaptation without training (B-AS), adaptive test-time compute, and an AutoScientist for harnesses
   (TALK, page summary).
4. **The talk title says "gradient-free".** The talk page's account of AutoScientist describes gradient-based training (SFT, learning
   rate, LoRA rank), and the transcript did not load (TALK).
5. **Evaluations come from the company and rely on judges.**
   - Several judges are not named (DOCS-AS, B-MEM).
   - One judge is a competitor (P-INV).
   - Frontier models that MLCR claims to beat ("GPT-6 Astra", "Gemini 4 Argon") are given no scores (B-MLCR).
6. **The Cloudflare advantage is fewer trials, not more speed.** Codex CLI's best configuration within the limits was faster: 62.0 vs
   59.5 tok/s/user, reached at trial 10 (B-CF). Everything ran on one server.
7. **Two counts of experts that do not match.** "Less than a thousand people" can shape a frontier model (B-AS), against "fewer than
   5,000" in the talk summary (TALK).
8. **Press only, unverified.** These claims appear only in press, according to search results, and were not used above:
   - Fortune's report of a $50 million seed round and models that learn on the fly with core weights fixed;
   - TechCrunch's quote of Hooker saying today's RL methods don't let models in production learn from their mistakes in real time.
9. **Not readable.** SLOW and PRIV could not be opened, so the scaling essay and the data-use terms are unverified.

## 9. What this means for a system that serves customers and improves itself

1. **Direct answer: their work does not argue for letting a served product change itself while live.** What they do change during
   serving is per-user memory, and only under these conditions:
   - scoped to one user and one stack;
   - written after the response, never during it;
   - visible to the user, who can edit or delete it;
   - off under zero data retention (DOCS-IS).

   Weights, recipes, harnesses and serving settings change in offline runs that end in a chosen, versioned artefact (DOCS-AS, B-HARN,
   B-CF). Our split matches this: adapt the work and the per-customer state live, and change the system only at a boundary. We are
   not too conservative by their standard. Our gate is stricter than theirs, and it should stay that way.

2. **Copy two habits into our gate.**
   - Promote the *best* candidate, not the latest one.
   - Score the candidate against the *running version*, not against a fixed baseline. This is their `warm_start` comparison
     (DOCS-AS). Also report "reached the target" separately from "used up the budget".

3. **Improve the harness first and weights last.** Their biggest gains came with weights unchanged: +18.82 points on LAB (our subtraction) and +17.1
   on MLCR at best (B-HARN, B-MLCR). The sequence was: trajectories from the training set, then failure patterns, then a harness change,
   then a score on held-out tasks with no overlap. That is the shape of our self-improvement loop over the executor and agent records.
   It also matches the professor's fourth point (validate in an isolated replay and promote only what passes). None of their posts asks
   for a falsifiable prediction for each patch, which is the professor's third point. That part would be ours.

4. **Keep hard rules as outright rejections, not averages.** B-CF threw out faster configurations that broke a p95 limit. This is our
   rule that one violation rejects a candidate, applied to performance (B-CF).

5. **Keep the scorer out of the proposer's reach.** Their win rate uses evaluations from the same data the loop trains on, with an
   unnamed judge, and in one paper the judge is a competitor (DOCS-AS, P-INV). Their CEO's paper is the primary source for why that
   inflates scores: up to 112% relative gains on the arena's own distribution (LI25). Cite LI25 when someone asks why our hidden checks
   stay hidden.

6. **Guard against forgetting and slice damage explicitly.** Their remedy is to mix in general data, and they publish no measurement
   (DOCS-AS). For us that means a fixed regression set in the gate: generic shapes of earlier orders, never client content, per our
   rule against mirroring clients. Report pass rates per slice, because averages hide damage to atypical cases (PIE19).

7. **Say what crosses between customers; they don't.** Their meta-loops learn from "historical runs" and "past runs" without saying
   whose, or what is removed first (B-AS, B-CHK). If our system learns across orders, only generic failure patterns may cross, never
   a client's rules or data. That has to be written down and checked.

8. **A standard the loop writes for itself must not be the one that promotes it.** Their checklist agent writes and versions its own
   quality checks, and human review is optional (B-CHK). If our loop writes checks, those checks may filter its own work. They must
   never replace the hidden gate that decides whether a new version ships.
