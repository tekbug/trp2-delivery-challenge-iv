# Learning while serving: how production systems adapt online and stay safe, and what works at tens of conversations a day

Read on 22 December 2026 from papers (full text where marked), official docs and source code. No secondary write-up was used for a
claim. Each claim names its source alias; section 2 has the links. Numbers are copied exactly. The sources' wording is paraphrased
rather than quoted, except for configuration names and code. Where a page would not open, it says so and nothing from it is used.
Arithmetic of our own is marked **(our arithmetic)**.

The question: the owner wants more of the operator agent to adapt live. Two ideas are on the table. (a) A bandit that picks, per new
conversation, among variants that have already passed the gate (message strategies, skills, routes) and learns from outcomes. (b)
Runtime parameters (model per step, pacing, retries) that adapt continuously inside limits the owner sets. How do production systems
do this safely, and what is achievable at tens of conversations a day with outcomes that arrive hours or days later?

## 1. In one paragraph

Production contextual bandits are real and safe in one specific shape. The action set is fixed and pre-filtered by the application.
Every decision is randomised with a known probability. The tuple (context, action, probability, reward) is logged at the moment of
decision. Rewards are joined after a fixed wait, with a default of zero when nothing arrives. Policies are evaluated counterfactually
before and while they serve (DS16, PZ-OFF, LI11). What adapts live is only the choice among options someone already approved, or a
number clamped between a floor and a ceiling (NFX-CL, ENVOY-OD, SRE-OL). Nothing in this literature changes the options themselves
while serving. The catch is scale. Every production result found runs at 35,000 to tens of millions of events a day (DS16, LI10,
AMZ17). Microsoft's own guidance asked for at least 500 events a day and 100,000 interactions of history (PZ-WHERE), and Personalizer
was retired on 25 August 2026 (PZ-WHERE). Detecting a 5-point gain in reply rate takes about 1,150 conversations, which is about 38
days at 30 a day **(our arithmetic with KOH09's formula)**. The bandit papers that are safe by construction need the most data
(HCOPE15 needed 2 million trajectories). LLM routers described as learning online were all measured on benchmarks with simulated or
label-derived feedback, and the online part added +0.52% to +2.22% (MIXLLM25). So at our scale a bandit over gated variants will
mostly randomise. It is safe if its arms are gate-approved and it keeps a conservative default arm. Its real value is the correctly
logged, randomised data it feeds to the offline gate, not live adaptation. Runtime parameters are the opposite case: each call gives
a dense, immediate signal (latency, errors). Bounded adaptation there is mature and cheap, provided the clamp lives where the adapter
cannot reach it.

## 2. Sources

| Alias | Title | Authors / org | Date | Link | Read |
| --- | --- | --- | --- | --- | --- |
| DS16 | Making Contextual Decisions with Low Technical Debt (the Decision Service) | Agarwal, Bird, Cozowicz, Hoang, Langford, Lee, Li, Melamed, Oshri, Ribas, Sen, Slivkins / Microsoft Research | v2 9 May 2017 (v1 Jun 2016) | <https://arxiv.org/abs/1606.03966> | full text |
| PZ-WHERE | Where and how to use Personalizer | Microsoft Learn | updated 1 Sep 2026 | <https://learn.microsoft.com/en-us/azure/ai-services/personalizer/where-can-you-use-personalizer> | full page |
| PZ-EXPL | Exploration - Personalizer | Microsoft Learn | updated 1 Sep 2026 | <https://learn.microsoft.com/en-us/azure/ai-services/personalizer/concepts-exploration> | full page |
| PZ-APP | Apprentice mode - Personalizer | Microsoft Learn | updated 1 Sep 2026 | <https://learn.microsoft.com/en-us/azure/ai-services/personalizer/concept-apprentice-mode> | full page |
| PZ-REW | Reward score - Personalizer | Microsoft Learn | updated 1 Sep 2026 | <https://learn.microsoft.com/en-us/azure/ai-services/personalizer/concept-rewards> | full page |
| PZ-SET | Configure Personalizer | Microsoft Learn | updated 1 Sep 2026 | <https://learn.microsoft.com/en-us/azure/ai-services/personalizer/how-to-settings> | full page |
| PZ-OFF | Use the Offline Evaluation method | Microsoft Learn | updated 1 Sep 2026 | <https://learn.microsoft.com/en-us/azure/ai-services/personalizer/concepts-offline-evaluation> | full page |
| LL | microsoft/learning-loop (README) | Microsoft | undated | <https://github.com/microsoft/learning-loop> | README only |
| VW-WIKI | Contextual Bandit algorithms (wiki) | Vowpal Wabbit | undated | <https://github.com/VowpalWabbit/vowpal_wabbit/wiki/Contextual-Bandit-algorithms> | full page |
| VW-TUT | Contextual bandits and Vowpal Wabbit (tutorial) | Vowpal Wabbit | undated | <https://vowpalwabbit.org/docs/vowpal_wabbit/python/latest/tutorials/python_Contextual_bandits_and_Vowpal_Wabbit.html> | full page |
| LI10 | A Contextual-Bandit Approach to Personalized News Article Recommendation (LinUCB), WWW 2010 | Li, Chu, Langford, Schapire / Yahoo! | 2010 | <https://arxiv.org/abs/1003.0146> | full text |
| LI11 | Unbiased Offline Evaluation of Contextual-bandit-based News Article Recommendation Algorithms, WSDM 2011 | Li, Chu, Langford, Wang | 2011 | <https://arxiv.org/abs/1003.5956> | full text |
| DR11 | Doubly Robust Policy Evaluation and Learning, ICML 2011 | Dudík, Langford, Li | 2011 | <https://arxiv.org/abs/1103.4601> | abstract |
| AMZ17 | An Efficient Bandit Algorithm for Realtime Multivariate Optimization, KDD 2017 | Hill, Nassif, Liu, Iyer, Vishwanathan / Amazon | 2017 | <https://arxiv.org/abs/1810.09558> | abstract and HTML body |
| SPOT18 | Explore, Exploit, and Explain (Bart), RecSys 2018: the authors' conference slides | McInerney, Lacker, Hansen, Higley, Bouchard, Gruson, Mehrotra / Spotify | 24 Sep 2018 | slides: <https://static1.squarespace.com/static/5ae0d0b48ab7227d232c2bea/t/5ba85dac7817f764cdda68f4/1537760712983/bart_recsys.pdf>; paper: <https://doi.org/10.1145/3240323.3240354> | slides text only; **the paper would not open (HTTP 403)** |
| NFX17 | Artwork Personalization at Netflix (tech blog) | Netflix | 2017 | <https://netflixtechblog.com/artwork-personalization-c589f074ad76> | **would not open (HTTP 403, also on medium.com); nothing used** |
| WU16 | Conservative Bandits | Wu, Shariff, Lattimore, Szepesvári | 13 Feb 2016 | <https://arxiv.org/abs/1602.04282> | full text |
| KAZ17 | Conservative Contextual Linear Bandits | Kazerouni, Ghavamzadeh, Abbasi-Yadkori, Van Roy | v2 4 Mar 2017 | <https://arxiv.org/abs/1611.06426> | abstract |
| HCOPE15 | High Confidence Off-Policy Evaluation, AAAI 2015 | Thomas, Theocharous, Ghavamzadeh / Adobe | 2015 | <https://ojs.aaai.org/index.php/AAAI/article/view/9541>, author copy <https://people.cs.umass.edu/~pthomas/papers/Thomas2015.pdf> | full text (author copy) |
| HCPI15 | High Confidence Policy Improvement, ICML 2015 | Thomas, Theocharous, Ghavamzadeh | 2015 | <https://proceedings.mlr.press/v37/thomas15.html> | full text |
| SPIBB19 | Safe Policy Improvement with Baseline Bootstrapping, ICML 2019 | Laroche, Trichelair, Tachet des Combes | v5 7 Jun 2019 | <https://arxiv.org/abs/1712.06924> | full text |
| AMANI19 | Linear Stochastic Bandits Under Safety Constraints | Amani, Alizadeh, Thrampoulidis | 16 Aug 2019 | <https://arxiv.org/abs/1908.05814> | abstract |
| SAFEOPT15 | Safe Exploration for Optimization with Gaussian Processes, ICML 2015 | Sui, Gotovos, Burdick, Krause | 2015 | <https://proceedings.mlr.press/v37/sui15.html> | abstract |
| GF15 | A Comprehensive Survey on Safe Reinforcement Learning, JMLR 16 | García, Fernández | 2015 | <https://jmlr.org/papers/v16/garcia15a.html> | abstract |
| BWK13 | Bandits with Knapsacks, FOCS 2013 | Badanidiyuru, Kleinberg, Slivkins | v8 2017 | <https://arxiv.org/abs/1305.2545> | abstract |
| JGS13 | Online Learning under Delayed Feedback, ICML 2013 | Joulani, György, Szepesvári | 2013 | <https://arxiv.org/abs/1306.0686> | abstract |
| VCP17 | Stochastic Bandit Models for Delayed Conversions, UAI 2017 | Vernade, Cappé, Perchet | 2017 | <https://arxiv.org/abs/1706.09186> | abstract |
| CL11 | An Empirical Evaluation of Thompson Sampling, NIPS 2011 | Chapelle, Li / Yahoo! | 2011 | <https://papers.nips.cc/paper_files/paper/2011/hash/e53a0a2978c28872a4505bdb51db06dc-Abstract.html> | full text |
| GM08 | On Upper-Confidence Bound Policies for Non-Stationary Bandit Problems | Garivier, Moulines | 22 May 2008 | <https://arxiv.org/abs/0805.3415> | abstract |
| KOH09 | Controlled experiments on the web: survey and practical guide, Data Min Knowl Disc 18 | Kohavi, Longbotham, Sommerfield, Henne / Microsoft | 2009 | <https://ai.stanford.edu/~ronnyk/2009controlledExperimentsOnTheWebSurvey.pdf> | sample-size section |
| NFX-CL | Netflix/concurrency-limits: README, `Gradient2Limit.java`, `AIMDLimit.java` | Netflix | main branch, read 22 Dec 2026 | <https://github.com/Netflix/concurrency-limits> | README and two source files |
| ENVOY-AC | Adaptive concurrency filter | Envoy | latest docs | <https://www.envoyproxy.io/docs/envoy/latest/configuration/http/http_filters/adaptive_concurrency_filter> | full page |
| ENVOY-OD | Outlier detection (overview and `outlier_detection.proto` defaults) | Envoy | latest docs | <https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/outlier>, <https://www.envoyproxy.io/docs/envoy/latest/api-v3/config/cluster/v3/outlier_detection.proto> | both pages |
| SRE-OL | Handling Overload (SRE book, ch. 21) | Forero Cuervo / Google | 2016 | <https://sre.google/sre-book/handling-overload/> | full page |
| LITELLM | Router: load balancing, cooldowns, fallbacks | LiteLLM | current docs | <https://docs.litellm.ai/docs/routing> | full page |
| MIXLLM25 | MixLLM: Dynamic Routing in Mixed Large Language Models, NAACL 2025 | Wang, Liu, Cheng, Zhao, Chen, Yu, Fu, Chen | Feb 2025 | <https://arxiv.org/abs/2502.18482> | abstract and HTML body |
| PILOT25 | Adaptive LLM Routing under Budget Constraints, EMNLP 2025 Findings | Panda, Magazine, Devaguptapu, Takemori, Sharma | v2 Sep 2025 | <https://arxiv.org/abs/2508.21141> | abstract and HTML body |
| ROUTELLM24 | RouteLLM: Learning to Route LLMs with Preference Data | Ong, Almahairi, Wu, Chiang, Wu, Gonzalez, Kadous, Stoica | v4 Feb 2025 | <https://arxiv.org/abs/2406.18665> | abstract |
| TRIPLE24 | Efficient Prompt Optimization Through the Lens of Best Arm Identification, NeurIPS 2024 | Shi, Yang, Chen, Li, Yang, Shen | v3 May 2024 | <https://arxiv.org/abs/2402.09723> | abstract; venue from the NeurIPS proceedings listing |
| C2MAB24 | Cost-Effective Online Multi-LLM Selection with Versatile Reward Models | Dai, Li, Liu, Yu, Lui | v2 Oct 2024 | <https://arxiv.org/abs/2405.16587> | abstract |
| APOHF24 | Prompt Optimization with Human Feedback | Lin, Dai, Verma, Ng, Jaillet, Low | May 2024 | <https://arxiv.org/abs/2405.17346> | abstract |
| LLMB25 | LLM Bandit: Cost-Efficient LLM Generation via Preference-Conditioned Dynamic Routing | Li | Feb 2025 | <https://arxiv.org/abs/2502.02743> | abstract |
| ORCA26 | OrcaRouter: A Production-Oriented LLM Router with Hybrid Offline-Online Learning | Bao, Tian, Zhang, Chen, Ma, Shi | 29 May 2026 | <https://arxiv.org/abs/2605.30736> | abstract |
| SCU15 | Hidden Technical Debt in Machine Learning Systems, NIPS 2015 | Sculley, Holt, Golovin, Davydov, Phillips, Ebner, Chaudhary, Young, Crespo, Dennison / Google | 2015 | <https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html> | full text |
| JIANG19 | Degenerate Feedback Loops in Recommender Systems, AIES 2019 | Jiang, Chiappa, Lattimore, György, Kohli / DeepMind | v3 Mar 2019 | <https://arxiv.org/abs/1902.10730> | full text |

## 3. Findings by topic

### 3.1 Contextual bandits in production

**Microsoft Decision Service (DS16).** It is the most detailed first-party account found, so it carries the most weight here.

- *What is logged.* Each interaction becomes the tuple (x, a, r, p), where p is the exploration policy's probability of the chosen
  action. The (x, a, p) part is recorded at the time of decision and the reward is joined later by key. Recording p is what makes
  unbiased learning possible.
- *How it explores.* EpsilonGreedy: with probability ε it picks uniformly, otherwise it follows a default policy π0, which secures a
  minimum level of performance. The client library ships explorers from EpsilonGreedy up to Cover. MSN used ε = 33%. Complex started
  on EpsilonGreedy, and offline experiments on that data then found higher CTRs with the ensemble explorer Bag.
- *What adapts live.* Only the policy that maps context to one of the given actions. A new model can follow each data point. MSN
  pushed a new model every 5 minutes, and the measured learning latency was 7.3 s. The action set (articles picked by editors), the
  reward definition and the features are fixed by the application.
- *Delayed rewards.* The Join Service waits a fixed window, the "experimental unit" (10 minutes at MSN). If no feedback arrives in
  that window it assigns a default reward such as 0, so that actions rewarded faster are not favoured.
- *Safety.* The incremental IPS estimate lets any candidate policy be compared in real time with a safe default. The paper suggests
  rolling back a policy that drifts too far from the previous best. It also says alerts on these estimates were planned, not yet
  installed, when it was written. Full reproducibility comes from seeding each decision's random generator with the event key.
  Event Hubs can replay 7 days.
- *Results.*

  | Deployment | Traffic | Result |
  | --- | --- | --- |
  | MSN Slate | thousands of requests per second | >25% CTR improvement over a two-week A/B test |
  | MSN Panel | 10x the Slate's traffic | 5.3% |
  | Complex | about 35K events a day | >30% over editorial |
  | TrackRevenue | about 200k events a day | 18% lift over a context-free ε-greedy baseline |
  | All deployments | | lifts between 14% and 25% (the abstract says 25-30% for content) |
  | Toronto (tech support) | low event rate | no result: too preliminary to report |

  Toronto is the closest to our scale, and it has no result.
- *Failures, measured as the gap between training-time and test-time estimates (correct data stays within 5%).*

  | Failure | Gap |
  | --- | --- |
  | Reward-delay bias | 1.3x (1.7x with a constant learning rate) |
  | Incorrect probability (10% of actions overridden downstream) | 3.0x |
  | Decision used as a feature | 8.7x |
  | Modified feature | 1.2x |
  | Deleted feature | 2.4x |

  Non-stationarity: a policy trained on day 1 achieved 73% of the day-2 policy's CTR on day 2, and 46% on day 3. A full day of MSN
  data replayed: the trained policy beat editorial after 65K interactions and ended the day 42% better.

**Azure Personalizer (PZ-*), the productised Decision Service.** It is now retired. No new resources could be created from 20
September 2023, and the service retired on 25 August 2026. Every PZ page points to the open-source learning-loop instead. That
repository describes itself as a joiner and trainer for an online RL loop, and has 30 commits (LL).

- *How it explores.* Epsilon greedy (PZ-EXPL). The docs warn that zero exploration makes the model stagnate and drift. The app must
  not change its behaviour based on whether the service is exploring, because that biases learning.
- *Rewards.* Rewards are typically 0 to 1, and −1 is allowed. The wait can be 10 minutes, 4 hours, 12 hours or 24 hours. Longer
  waits were offered only as a private preview, with marketing email campaigns as the example. Rewards that arrive late are
  discarded. The default reward is typically zero (PZ-REW).
- *Resets.* Changing the reward or exploration settings resets the model and retrains it on the last 2 days of data. The model
  update frequency can be 1 minute, 15 minutes or 1 hour (PZ-SET).
- *Safeguards.* The documented pattern is to remove non-viable actions first and rank only the viable ones. If the check comes after
  ranking instead, learning must not be activated for that event (PZ-WHERE).
- *Requirements (PZ-WHERE).* Fewer than 50 actions, at least 5 context and 5 action features, a use case that happens at least 500
  times a day, and at least 100,000 interactions of history.
- *Offline evaluation (PZ-OFF).* The recommended minimum is 50,000 events. Events where the candidate disagrees with the logged
  action are discarded.
- *Cold start (PZ-APP).* Apprentice mode imitates the existing logic and switches to online once it matches 60-80% of the time.
  This may need about 50,000 historical events. Not reaching that match within two weeks is the docs' sign of too little data.

**Vowpal Wabbit**, the learner under both (DS16).

- *Data format.* The contextual bandit format is `action:cost:probability | features` (VW-TUT).
- *Explorers.* `--first`, `--epsilon` (default `epsilon = 0.05`), `--bag`, `--cover`, and `--softmax` (`--lambda` default 1.0) and
  `--rnd` for action-dependent features (VW-WIKI).
- *Estimators.* `--cb_type` can be `ips`, `dm`, `dr`, `mtr` or `sm`, and the default is `mtr` (VW-WIKI).

**Yahoo! front page (LI10, LI11).**

- *Result.* LinUCB gave a 12.5% click lift over a context-free bandit (LI10 abstract).
- *Data.* Evaluation used about 36 million events from a uniformly random bucket over one week, and tuning used about 4.7 million
  events from one day.
- *Sparse data.* With data cut to 1% (still about 360,000 events, **our arithmetic**), the hybrid LinUCB had 1.493 CTR vs UCB's
  1.354, a 10.3% improvement. Features shared across articles let learning transfer between them, which helped most when data were
  sparse. UCB beat ε-greedy, and the gap widened as data shrank.
- *Warm start.* A warm-started UCB was unstable, because UCB struggles to correct the bias of its starting point.

**Amazon (AMZ17).**

- *Method.* Thompson sampling over 48 message layouts.
- *Traffic and updates.* Tens of thousands of impressions per algorithm per day. The model was updated once a day, after midnight,
  on the previous day's data: only prediction was online.
- *Result.* A 21% conversion increase over the median layout after a week (the body says a 12-day experiment), and a 44% lift over
  the worst layout. The baseline is the median layout, not a control algorithm.

**Spotify (SPOT18, slides only).**

- *Method.* They collected randomised recommendation data, estimated A/B performance counterfactually by importance sampling, then
  ran an online A/B test. The slides show no numbers in text.
- *Their checklist on whether bandits fit a problem.* It asks whether the model is trained on data collected by another model
  (confounding). It also asks whether a model is repeatedly retrained on data it generated itself (auto-confounding). Where only the
  first applies, it suggests counterfactual evaluation alone may be enough without explore/exploit.

**Netflix artwork (NFX17).** The page would not open, so nothing from it is used.

### 3.2 Evaluating a policy offline: replay, IPS, doubly robust

- *IPS (DS16).* ips(π) = (1/N) Σ 1{π(x_t) = a_t} r_t / p_t. It is unbiased, incremental, and reuses each logged event for every
  policy that agrees with it. With minimum action probability ε, the error over K policies scales with log K. A/B testing scales
  with K, and the paper's footnote equates 1 billion policies to the data cost of 21 A/B tests. If ε = 0, arbitrary policies cannot
  be evaluated.
- *Replay (LI11).* It needs uniformly random logging. Each event is kept with probability exactly 1/K, so T valid events cost KT
  logged ones, and the error falls as O(1/√L). Offline CTRs closely matched online bucket CTRs on about 40 million events, checked
  on articles viewed more than 20,000 times.
- *Doubly robust (DR11).* Reward models carry large bias, and models of the past policy carry large variance. DR is accurate if
  either model is good, and the authors report it improved on both in every case they tried (abstract; no numbers there).
- *Confidence (PZ-OFF).* Wide confidence bounds mean there is not yet enough data for a precise estimate.

### 3.3 Safe and conservative exploration

- **Conservative bandits (WU16).**
  - *Constraint.* There is a default arm 0. At every step t, total reward must stay at least a 1 − α share of what arm 0 alone would
    have earned: Σ rewards ≥ (1 − α) μ0 t.
  - *Cost.* Conservative UCB pays extra additive regret of order O(KL/αμ0) on top of UCB's O(√(nKL)), and a lower bound shows that
    additive penalty cannot be avoided.
  - *Example.* The motivating company can never afford to lose more than 10% of its current revenue at any moment.
  - *Evidence.* Synthetic experiments only.
- **Conservative contextual linear bandits (KAZ17).** CLUCB keeps performance above a fixed percentage of a baseline strategy at all
  times. Its regret is the standard LinUCB term plus a constant cost for being conservative (abstract).
- **High-confidence off-policy evaluation and improvement (HCOPE15, HCPI15).**
  - *What it does.* It deploys a new policy only if a 1 − δ lower bound on its value clears a user-set floor.
  - *Data needed on realistic data.* On a simulator trained from a Fortune 50 site's data, about 0.38% of transitions were
    rewarding. The 95% lower bound was 0.077 against a behaviour policy at about 0.0765, with 2 million trajectories. It reached
    0.0803 with 5 million. The authors judged the 2-million result too small a gain to justify the overhead of deploying (HCOPE15).
  - *Small-sample results.* In HCPI15, the approximate ("semi-safe") BCa bound guaranteed improvement with as few as 50
    trajectories in its test domains. The exact CI bound needed the most data. Empirical error rates were zero in two domains and
    under 0.6% in Mountain Car, against an allowed 5%.
- **SPIBB (SPIBB19).**
  - *Rule.* Where a state-action pair has fewer than N∧ samples (the bootstrapped set), the new policy copies the baseline:
    π_spibb(a|x) = π_b(a|x).
  - *Setting N∧.* N∧ is a hyper-parameter. It must be large enough for safety and small enough to allow improvement. Tested values
    were 5, 10 and 20.
  - *Evidence.* Improvement was safe in their tests, with one slight exception: Πb-SPIBB with a low N∧ on 10-trajectory datasets.
- **Hard constraints.**
  - *Safe-LUCB (AMANI19).* Actions must satisfy a linear safety constraint in every round, with high probability. It starts by
    exploring at random within a restricted set of known-safe actions.
  - *SafeOpt (SAFEOPT15).* It keeps every sample above a safety threshold under a Gaussian-process prior.
  - *Bandits with knapsacks (BWK13).* This adds supply or budget limits to bandits, which is the shape of a per-order money cap.
- **Safe RL survey (GF15).** Methods either change the optimality criterion or change exploration, using outside knowledge or a risk
  measure. Choosing only among pre-approved options is the outside-knowledge kind. So is Personalizer's filter-then-rank
  (PZ-WHERE).

### 3.4 Delayed and sparse rewards, small samples, cold start, drift

- **Delay.**
  - *Theory.* Delay multiplies regret in adversarial problems but only adds to it in stochastic ones (JGS13).
  - *Censoring.* Sales can follow a click by hours or days, and late conversions get cut off. VCP17 gives UCB and KL-UCB variants
    for this case. The KL-UCB variant is preferred at low conversion rates.
  - *Thompson sampling under delay (CL11).* When feedback arrived every δ steps, the ratio of UCB regret to TS regret rose from 2.65
    (δ = 1) to 3.60 (δ = 316). On 34M Yahoo! events with 10, 30 and 60-minute delays, UCB degraded sharply as delay grew, and the
    randomised methods held up better.
  - *In production.* The join wait is the production answer (DS16: 10 minutes; PZ-REW: at most 24 hours). Amazon's daily batch
    update is another (AMZ17).
- **Small samples.**
  - *The formula.* KOH09 gives n = 16σ²/Δ² per variant at 95% confidence and 80% power.
  - *Our case* **(our arithmetic, assumed rates)**:
    - Reply rate 10% → 15% (σ² ≈ 0.09, Δ = 0.05): 576 per arm, 1,152 conversations, about 38 days at 30 a day.
    - A 20% relative gain on 10% (Δ = 0.02): 3,600 per arm, about 240 days.
    - Booking rate 3% → 6%: about 518 per arm.
  - *Against the production baselines.* Personalizer asked for ≥500 events a day, 100,000 of history and 50,000 for offline
    evaluation. At 30 a day that is about 17x too little traffic, and 50,000 events is about 4.6 years of data **(our arithmetic)**.
    The Decision Service's 65K interactions to beat editorial would be about 6 years.
- **Cold start.** The options are imitation of the current logic (PZ-APP), warm-start priors (LI10 warns of bias), and offline
  pre-training then online refinement (PILOT25: pre-trained router alone 0.34, plus 10% online data 0.61, full PILOT 0.63, at a $1
  budget). Shared features across arms ("hybrid") help most when data are sparse (LI10).
- **Drift.**
  - *How production handles it.* The Decision Service resets the learning rate daily (MSN) or keeps it constant (Complex), and
    calls online learning close to necessary. It also admits its method does not fully handle a changing environment (DS16).
  - *Theory.* Discounted and sliding-window UCB match the lower bound for abrupt changes up to a logarithmic factor (GM08).
  - *Product behaviour.* Personalizer retrains on the last 2 days whenever reward or exploration settings change (PZ-SET).

### 3.5 Adapting runtime parameters inside an envelope

- **Netflix concurrency-limits (NFX-CL).**
  - *Idea.* TCP congestion control applied to services, using Little's law: the limit equals average requests per second times
    average latency.
  - *Gradient2.* Defaults are initialLimit 20, minLimit 20, maxConcurrency 200, smoothing 0.2 and rttTolerance 1.5. The gradient is
    clamped to [0.5, 1.0], and the last line is `newLimit = Math.max(minLimit, Math.min(maxLimit, newLimit))`.
  - *AIMD.* It multiplies by backoffRatio 0.9 on a drop or a timeout (default 5 s). It adds 1 when `inflight * 2 >= currentLimit`,
    then clamps to [20, 200].
  - *Over the limit.* Excess requests are rejected (gRPC `UNAVAILABLE`, HTTP 429). Partitions reserve shares (example: `live` 0.9,
    `batch` 0.1).
- **Envoy adaptive concurrency (ENVOY-AC).**
  - *Formula.* gradient = (minRTT + B)/sampleRTT and limit_new = gradient × limit_old + headroom. The headroom is fixed at the
    square root of the limit.
  - *Measuring minRTT.* Concurrency is pinned to `min_concurrency` (3 by default in the example) while minRTT is measured, with
    jitter.
- **Envoy outlier detection (ENVOY-OD).**
  - *Ejection.* A host is ejected after 5 consecutive 5xx. The ejection time is 30 s × the number of times in a row, capped at 300
    s.
  - *Bound.* `max_ejection_percent` defaults to 10%: the adapter can never remove more than a tenth of a cluster.
- **Google client-side throttling and retry budgets (SRE-OL).**
  - *Throttling.* Clients reject locally once requests exceed K × accepts over two minutes. K = 2 is preferred; smaller K is more
    aggressive.
  - *Retry budgets.* At most three attempts per request, and a client retries only while retries are under 10% of its requests.
- **LiteLLM router (LITELLM).**
  - *Latency routing.* It picks the deployment with the lowest response time, within a buffer.
  - *Cooldowns.* A deployment cools down immediately on a 429, or when more than 50% of calls fail in the current minute.
    `cooldown_time` is 5 seconds by default.
  - *Limits.* rpm/tpm and daily caps filter deployments out. Fallbacks follow `order`, with `max_fallbacks` 5.
- **The pattern.** The signal is per request and immediate (latency, errors, drops), so learning is fast. What adapts is one number
  or one choice. The bounds are constants in configuration, applied after the update.

### 3.6 Bandits over LLM prompts, models and routes

| Work | What learns online | Data and feedback | Measured result |
| --- | --- | --- | --- |
| MIXLLM25 | Quality and cost predictors, updated from feedback on the chosen LLM | RouterBench, 36,497 queries, 11 LLMs (+2); **feedback simulated** (satisfied if quality > 0.7 and wait < 15 s) | Whole system: 97.25% of GPT-4's quality at 24.18% of the cost. Online part: +0.52% to +2.22%, which the authors call modest. OOD fell 3.35% even with online training |
| PILOT25 | LinUCB-style router, pre-trained on ChatArena preferences, then bandit feedback; knapsack cost policy | Routerbench, 36,497 samples, 64 tasks, 11 LLMs; rewards from benchmark scores | 93% of GPT-4's performance at 25% of its cost. The budget applies only at deployment, not during learning |
| ORCA26 | LinUCB, one ridge regressor per model arm; optional online updates of the chosen arm | Curated prompts offline | RouterArena arena score 72.08, accuracy 75.54%, USD 1.00 per 1,000 queries; no live A/B |
| ROUTELLM24 | Nothing online: routers trained on preference data | Preference data plus augmentation | Cost cut over 2x in certain cases |
| TRIPLE24 | Fixed-budget best-arm identification over candidate prompts, **before** deployment | LLM benchmark tasks | No number in the abstract |
| C2MAB24 | Combinatorial bandit choosing several LLMs, online, with cost | 9 LLMs, 3 scenarios | No number in the abstract |
| APOHF24 | Dueling bandit over prompt pairs, from human preference | Pairwise preferences | Claims few preference rounds are needed; no count in the abstract |
| LLMB25 | Multi-armed bandit routing with user accuracy-cost preferences | Not stated in the abstract | No number in the abstract |

No LLM bandit with a live, real-user A/B result was found. Every measured online gain comes from benchmarks with thousands of queries
and simulated or label-derived rewards.

### 3.7 Feedback loops

- **Direct and hidden loops (SCU15).**
  - *Direct loops.* A model can shape the data it is later trained on. The remedies are bandits, some randomisation, or keeping part
    of the data out of the model's influence.
  - *Hidden loops.* Two systems can affect each other through the world, with no direct link. Loops are hardest to see when they
    build up slowly.
- **Degenerate loops (JIANG19).**
  - *Main result.* A recommender cannot stop user interest from degenerating. It can only make the process faster or slower.
  - *Ranking.* Speed ran Optimal Oracle > Oracle, TS, UCB > Random.
  - *What slows it.* A larger candidate pool slows degeneration for random, UCB and TS. A pool that grows sublinearly is enough to
    stop it for random and UCB, while TS needs linear growth.
  - *Noise.* A little noise added to a greedy oracle speeds degeneration up, and more noise then slows it.
- **The same loop in DS16 and PZ.** DS16 lists fast clicks on clickbait articles as a temporary bias. Personalizer warns that
  rewarding clicks can steer the model toward clickbait (PZ-REW).

## 4. What adapts live and what stays fixed

| System | Adapts live | Held fixed | How safety is enforced | Traffic in the evidence |
| --- | --- | --- | --- | --- |
| Decision Service (DS16) | Policy over given actions; new model every 5 min | Action set (editors), reward, features, ε, join window | Explore floor ε around a default policy π0; logged p; fixed join, default reward 0; real-time IPS vs safe policy (alerts planned) | 35K/day to thousands per second |
| Personalizer (PZ) | Model, retrained every 1 min to 1 h | Actions (<50, filtered by app), reward wait, exploration % | Filter-then-rank; no learning on overridden events; apprentice mode; offline evaluation ≥50,000 events | Asked for ≥500/day |
| Yahoo! LinUCB (LI10) | Per-article CTR model | Editor-picked pool | Offline replay on random bucket before any deployment | Millions/day |
| Amazon layouts (AMZ17) | Thompson posterior, **updated daily** | 48 layouts | Batch update; all layouts pre-built | Tens of thousands per arm per day |
| Conservative UCB (WU16) | Arm choice | Default arm, α | Σ reward ≥ (1 − α) μ0 t for all t | Synthetic |
| HCPI / SPIBB | New policy, in batch, between deployments | Baseline policy, δ, floor | Deploy only if lower bound clears floor; copy baseline where counts < N∧ | 50 to 2 million trajectories |
| Netflix concurrency-limits | Concurrency limit | min 20, max 200, backoff 0.9 | Clamp after every update; reject excess | Per request |
| Envoy outlier detection | Which hosts serve | 5×5xx, 30 s base, max 10% ejected | Ejection cap; panic mode | Per request |
| Google SRE | Client-side rejection probability, retries | K, 3 attempts, 10% retry ratio | Budgets | Per request |
| LiteLLM router | Deployment choice by latency or health | Model group, rpm/tpm, cooldown 5 s, max 5 fallbacks | Cooldowns, caps, ordered fallbacks | Per request |
| MixLLM, PILOT, OrcaRouter | Router weights from feedback | Model pool, budget policy | Budget at deployment only (PILOT); none described (OrcaRouter) | Benchmarks, simulated feedback |

## 5. Doubts

- **The numbers are mostly self-reported.**
  - *DS16.* The lifts are the authors' own deployments against editorial or context-free baselines. The safeguard alerts were only
    planned. The one low-traffic case (Toronto) reported no results.
  - *AMZ17.* The baseline is the median layout, and the abstract and body disagree on duration (one week vs 12 days).
- **Scale.** Every production result is 3 to 6 orders of magnitude above tens a day. Even LinUCB's "sparse" 1% level is about
  360,000 events **(our arithmetic)**. Nothing found shows a contextual bandit learning usefully at tens of decisions a day with
  day-long delays.
- **Personalizer is gone.** Its thresholds are Microsoft's guidance for a product retired on 25 August 2026. The recommended
  successor repository is small (30 commits), and its maturity is unknown.
- **Unopened sources.** NFX17 and the full Spotify paper would not open (HTTP 403), and SPOT18 slides show no numbers in text. Five
  sources were read as abstracts only: DR11, KAZ17, AMANI19, SAFEOPT15 and BWK13. AMANI19, KAZ17, C2MAB24 and LLMB25 list no
  peer-reviewed venue on arXiv.
- **Safe-by-construction methods need a lot of data.** HCOPE15 needed 2 million trajectories for a minor guaranteed gain. HCPI15's
  50 trajectories is the approximate BCa bound in simple domains. WU16's results are synthetic.
- **LLM bandit evidence.** It is benchmark-only, with feedback simulated (MIXLLM25) or taken from benchmark labels (PILOT25), on
  single-turn queries. Multi-turn sales conversations with outcomes days later are untested. MixLLM's headline 97.25% / 24.18% is
  the whole system, not the online learning.
- **Our arithmetic.** It uses assumed reply and booking rates. With higher base rates or larger effects the day counts shrink, but
  not by orders of magnitude.

## 6. What this means for an agent system that must adapt live and stay safe

1. **Adapt among approved options, never the options themselves.** Production bandits change only which pre-filtered action is
   chosen (DS16, PZ-WHERE, GF15). Keeping arms to gate-passed variants is the industry pattern. A bandit like this adds no new kind
   of risk beyond the gate. Building and rewriting variants stays in the gated, between-turns path.
2. **At tens a day, a bandit over gated variants will not learn within the graded week. Build it for data, not for adaptation.**
   - *Why it cannot learn.* Detecting a 5-point reply-rate gain takes about 38 days at 30 a day **(our arithmetic, KOH09)**.
     Personalizer asked for 17x our traffic and 50,000 events for offline evaluation (PZ-WHERE, PZ-OFF).
   - *What it is worth.* The worth is the correctly logged (context, variant, probability, outcome) tuples. They let the offline gate
     compare variants without bias later (DS16, LI11).
   - *Cost.* Thompson sampling over 2 to 3 arms with a daily update is small (AMZ17, CL11). The verdict: worth it as a logger and
     randomiser, not as a claimed live-learning feature.
3. **Keep a conservative default arm.** Follow WU16/KAZ17: the champion keeps at least a (1 − α) share of value, and exploration
   only goes to gate-passed challengers. Where a context has fewer than N∧ outcomes, fall back to the champion (SPIBB19). Exploring
   costs real prospects, so the floor should be explicit and owner-set.
4. **Log the probability at the point of decision, and never let a later step silently override the choice.** An override, a
   decision leaking into features, or a feature that changes between decision and learning breaks every estimate by 1.2x to 8.7x
   (DS16). If a rule or the owner overrides the chosen variant, that event must not train the bandit (PZ-WHERE). Do not branch on
   whether the system is exploring (PZ-EXPL).
5. **Use a fixed join window with a default reward, and a proximate reward.** Join replies within a fixed window (for example 24
   hours, Personalizer's maximum) and use default 0 for silence (DS16, PZ-REW). Bookings and orders arrive days later and would be
   censored (VCP17). Send them to the offline gate's evaluation, not the live learner. Thompson sampling with batched updates
   tolerates delay better than UCB (CL11).
6. **Adapt runtime parameters continuously, inside clamps the adapter cannot edit.** Model fallback on failures and latency,
   pacing, retries and concurrency all get dense per-call signals. Mature designs exist: AIMD and gradient limits with min/max
   clamps (NFX-CL), ejection capped at 10% (ENVOY-OD), 3 attempts and a 10% retry budget (SRE-OL), cooldowns and ordered fallbacks
   (LITELLM). The owner's bounds should be constants applied after each update, outside anything the self-improvement loop can
   change. That matches the user's wish that the system not game its boundaries.
7. **Treat owner rule or price changes as drift, and reset.** A day-old policy fell to 46% of a fresh one on day 3 (DS16).
   Personalizer retrains on the last 2 days after any setting change (PZ-SET). An owner change should reset or segment the bandit's
   state, because pooled outcomes from before the change would mislead it.
8. **Do not sell "learns online" for LLM routing on today's evidence.** The measured online gains are +0.52% to +2.22% on simulated
   feedback (MIXLLM25). PILOT's 93% of GPT-4 at 25% of cost came from 36,497 benchmark samples, and its budget applied only at
   deployment, not while learning (PILOT25). If we route online, a per-order money cap has to be a hard check outside the learner
   (BWK13 names the problem). The router should only be trusted after offline evaluation.
9. **Watch for feedback loops, and keep a randomised floor.** The agent's messages shape the replies it then learns from (SCU15).
   Randomisation and a larger pool of approved variants slow degeneration (JIANG19). Rewarding the fastest positive signal (a quick
   reply) is the clickbait trap (DS16, PZ-REW). Reward the outcome the owner values, even if it arrives later, through the gate.
10. **The cheapest experiment that can fail, before building it.** Simulate 2 arms (say 10% vs 15% reply), 30 conversations a day,
    a 24-hour reply delay and Thompson sampling with daily updates, and measure the share sent to the better arm after 2 days and
    after 30. It costs no model money. If the share after 2 days is near 50%, as the arithmetic predicts, the bandit's role during
    the market week is data collection only, and the design should say so.
