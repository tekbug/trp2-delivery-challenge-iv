# Shipping changes to live services and live agents continuously, without changing work underneath a customer

Read on 22 December 2026 from first-party sources only: vendor docs, engineering posts by the teams that run the systems, the Google
SRE books, the DORA report PDF and two statistics papers. Each claim names its source alias; section 2 has the links. Numbers are copied
as published. Text is paraphrased, not quoted. Where a page would not open, it says so and the claim is not used.

The question: our draft promotes a new release of the system only at an overnight boundary. The owner wants changes live within hours,
but never wants a piece of work changed underneath a customer mid-task (last week a hot-swap mid-service left cases in flight meeting
two builds). How do leading teams ship continuously and protect running work, and what carries over to a system that serves tens of
conversations a day?

## 1. In one paragraph

Teams that ship many times a day protect running work in one of two ways, and neither of them is a clock boundary. **Either the
unit of work is pinned to the version it started on**, and the old version keeps running until its work drains. Anthropic does this
with rainbow deployments for its research agents (A-MULTI). Temporal Pinned workflows, Restate's immutable deployments, DBOS
application versions and pinned Managed Agents sessions do the same (T-WV, RST-VER, DBOS-UPG, MA-SESS). **Or new code may touch
running work only at a declared boundary**: Continue-as-New in Temporal, the next message in Amp, the next start in Claude Code
(T-UCAN, AMP-ORB, CC-SETUP). In both cases the state must be readable by the old and new versions alike (AWS-RBS, LG-BC). The gates
come in layers: tests and evals before any traffic (SRE-REL, CUR-RTRL, A-PM26); a small first exposure (at most 10% of a Region on
one box at AWS, 1% in Kayenta's example, 1 to 10 percent in the SRE book: AWS-HANDS, KAY-GC, SRE-LAUNCH); a bake time measured in
data points, not only minutes (AWS-HANDS); and automatic rollback that repoints new traffic to a stable version that was never
scaled down (ARGO-CAN, ARGO-AN, FLAG-DS). The statistical canary tools all assume volume we do not have. Spinnaker wants at least
50 data points per metric, and LaunchDarkly requires at least 10 contexts per variation (SPIN-BP, LD-RD). At tens of
conversations a day, those sources point to the same few moves: run the main gate offline, add synthetic traffic, and judge live
exposure by fixed zero-tolerance guardrails and minimum counts rather than significance tests (SRE-ALERT, FLAG-WH, AWS-HANDS).
So "live within hours" can hold for *exposure to new work*, while *confirmation* takes days and the previous version stays warm
the whole time.

## 2. Sources

| Alias | Title | Author / org | Date | Link | Read |
| --- | --- | --- | --- | --- | --- |
| A-MULTI | How we built our multi-agent research system | J. Hadfield, B. Zhang, K. Lien, F. Scholz, J. Fox, D. Ford (Anthropic) | 13 Jun 2025 | <https://www.anthropic.com/engineering/multi-agent-research-system> | full |
| A-PM26 | An update on recent Claude Code quality reports | Anthropic Engineering (no author named) | 23 Apr 2026 | <https://www.anthropic.com/engineering/april-23-postmortem> | full |
| A-PM25 | A postmortem of three recent issues | Sam McAllister (Anthropic) | 17 Sep 2025 | <https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues> | full |
| CC-SETUP | Advanced setup (updates, release channels) | Claude Code docs | current | <https://code.claude.com/docs/en/setup> | full |
| MA-AGENT | Define your agent | Claude Platform docs (Managed Agents, beta) | current | <https://platform.claude.com/docs/en/managed-agents/agent-setup> | full |
| MA-SESS | Start a session | Claude Platform docs (Managed Agents, beta) | current | <https://platform.claude.com/docs/en/managed-agents/sessions> | version sections |
| SRE-CAN | Canarying Releases (SRE Workbook) | A. Warner, Š. Davidovič, with A. Hidalgo, B. Beyer, K. Smith, M. Duftler (Google) | 2018 | <https://sre.google/workbook/canarying-releases/> | full |
| SRE-REL | Release Engineering (SRE Book) | Google | 2016 | <https://sre.google/sre-book/release-engineering/> | full |
| SRE-LAUNCH | Reliable Product Launches at Scale (SRE Book) | Google | 2016 | <https://sre.google/sre-book/reliable-product-launches/> | relevant sections |
| SRE-ALERT | Alerting on SLOs (SRE Workbook) | Google | 2018 | <https://sre.google/workbook/alerting-on-slos/> | low-traffic section, table |
| SRE-EBP | Example Error Budget Policy (SRE Workbook) | Google | 2018 | <https://sre.google/workbook/error-budget-policy/> | relevant section |
| KAY-GC | Introducing Kayenta: an open automated canary analysis tool from Google and Netflix | N. Kaul, A. Phillips (Google Cloud) | 10 Apr 2018 | <https://cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix> | full |
| KAY-NFLX | Automated Canary Analysis at Netflix with Kayenta | Netflix Tech Blog | 2018 | <https://netflixtechblog.com/automated-canary-analysis-at-netflix-with-kayenta-3260bc7acc69> | **not read (HTTP 403)** |
| SPIN-BP | Canary best practices | Spinnaker docs | current | <https://spinnaker.io/docs/guides/user/canary/best-practices/> | full |
| SPIN-JUDGE | Canary judge (NetflixACAJudge) | Spinnaker docs | current | <https://spinnaker.io/docs/guides/user/canary/judge/> | full |
| ARGO-AN / -CAN / -BG | Analysis; Canary; BlueGreen | Argo Rollouts docs (stable) | current | <https://argo-rollouts.readthedocs.io/en/stable/features/analysis/> , [canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/) , [bluegreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) | full |
| FLAG-DS / FLAG-WH | Deployment strategies; Webhooks | Flagger docs | current | <https://docs.flagger.app/usage/deployment-strategies> , [webhooks](https://docs.flagger.app/usage/webhooks) | full |
| LD-PCT / LD-GR / LD-RD | Percentage rollouts; Guarded rollouts; Regression detection | LaunchDarkly docs | current | [pct](https://launchdarkly.com/docs/home/releases/percentage-rollouts) , [guarded](https://launchdarkly.com/docs/home/releases/guarded-rollouts) , [regression](https://launchdarkly.com/docs/home/releases/regression-detection) | full |
| LD-TUT | Finish your software factory: take a bad change back before anyone notices | Scarlett Attensil (LaunchDarkly) | 4 Sep 2026 | <https://launchdarkly.com/docs/tutorials/agent-pipeline-quality-control> | full |
| OF-GLOSS / FLAGD-FR | OpenFeature glossary; flagd fractional operation | OpenFeature / flagd | current | <https://openfeature.dev/specification/glossary> , <https://flagd.dev/reference/custom-operations/fractional-operation/> | full |
| K8S-TERM | Pod termination | Kubernetes docs | current | <https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/> | first 100k chars |
| ALB-ATTR | Edit target group attributes (ALB) | AWS docs | current | <https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html> | full |
| AWS-HANDS | Automating safe, hands-off deployments | Clare Liguori (Amazon) | 18 Jun 2020 | <https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments> | full |
| AWS-RBS | Ensuring rollback safety during deployments | Sandeep Pokkunuri (Amazon) | 5 Dec 2019 | <https://builder.aws.com/content/3F04j2yRAAMBuPSPs50xwXZqg01/ensuring-rollback-safety-during-deployments> | full |
| T-WV / T-WVPROD | Worker Versioning (concepts; production guide) | Temporal docs | current | <https://docs.temporal.io/worker-versioning> , <https://docs.temporal.io/production-deployment/worker-deployments/worker-versioning> | full |
| T-UCAN | Upgrade on Continue-as-New | Temporal docs | current | <https://docs.temporal.io/production-deployment/worker-deployments/worker-versioning/upgrade-on-continue-as-new> | full |
| T-BLOG | Announcing GA for Worker Versioning and Public Preview for Upgrade on Continue-as-New | Brandon Chavis (Temporal) | 30 Mar 2026 | <https://temporal.io/blog/ga-worker-versioning-public-preview-upgrade-on-continue-as-new> | full |
| RST-VER | Versioning | Restate docs | current | <https://docs.restate.dev/operate/versioning> | full |
| DBOS-UPG | Upgrading workflow code (Python) | DBOS docs | current | <https://docs.dbos.dev/python/tutorials/upgrading-workflows> | full |
| LG-BC / LG-ENV | Backward compatibility (LangGraph); Cloud Agent Server environment variables (LangSmith) | LangChain docs | current | <https://docs.langchain.com/oss/python/langgraph/backward-compatibility> , <https://docs.langchain.com/langsmith/env-var-cloud> | full |
| DORA-24 | Accelerate State of DevOps Report 2024 (PDF, v. 2024.3) | DORA (Google Cloud) | 2024 | <https://dora.dev/research/2024/dora-report/> | pp. 10-13 |
| DORA-GUIDE | DORA's software delivery performance metrics | DORA | updated 5 Jan 2026 | <https://dora.dev/guides/dora-metrics/> | full |
| DORA-25 | State of AI-assisted Software Development 2025 | DORA | 2025 | <https://dora.dev/research/2025/dora-report/> | landing page only; PDF not found |
| CUR-RTRL | Improving Composer through real-time RL | J. Jackson, B. Trapani, N. Wang, W. Zhu (Cursor) | 26 Mar 2026 | <https://cursor.com/blog/real-time-rl-for-composer> | full |
| CUR-TAB | Improving Cursor Tab with online RL | J. Jackson, P. Kravtsov, S. Jain (Cursor) | 12 Sep 2025 | <https://cursor.com/blog/tab-rl> | full |
| CUR-BUG | Bugbot now self-improves with learned rules | Michael Zhao (Cursor) | 8 Apr 2026 | <https://cursor.com/blog/bugbot-learning> | full |
| AMP-WHO / AMP-O55 / AMP-ORB | Who Cares About the Model?; Opus 5.5; Hot-Swappable Orbs | Amp (no author named) | 29 Jul, 28 Sep, 3 Dec 2026 | <https://ampcode.com/news/who-cares-about-the-model> , <https://ampcode.com/news/opus-5.5> , <https://ampcode.com/news/orb-cleanup> | full |
| OAI-SYC | Expanding on what we missed with sycophancy | OpenAI | 2 May 2025 | <https://openai.com/index/expanding-on-sycophancy/> | full |
| SPOT-SEQ | Choosing a Sequential Testing Framework: Comparisons and Discussions | M. Schultzberg, S. Ankargren (Spotify) | 21 Mar 2023 | <https://engineering.atspotify.com/2023/03/choosing-sequential-testing-framework-comparisons-and-discussions> | full |
| JOH-AVI | Always Valid Inference: Bringing Sequential Analysis to A/B Testing | R. Johari, L. Pekelis, D. J. Walsh | arXiv, 15 Dec 2015 (v3 2019) | <https://arxiv.org/abs/1512.04922> | abstract |
| ACM-CAS | Canary Analysis Service (ACM Queue) | Google | 2018 | <https://queue.acm.org/detail.cfm?id=3194655> | **not read (HTTP 403)** |

## 3. Findings

### 3.1 Anthropic: rainbow deployments, harness rollouts, and session pinning

- **Rainbow deployments for running agents.** Anthropic's agents are stateful and run almost continuously, so a deploy can land on
  an agent at any point in its process. They therefore cannot move every agent to the new version at once. Instead they use rainbow
  deployments: old and new versions run side by side while traffic shifts gradually from old to new. Their reason is to avoid
  breaking running agents. The same post says a restart is expensive and frustrating for users, so the system resumes from where
  the agent was when an error occurred ([A-MULTI](https://www.anthropic.com/engineering/multi-agent-research-system)). The post
  gives no cadence, no gate, no rollback rule and no limit on how long old versions live.
- **Claude Code harness regressions, and the process that followed** ([A-PM26](https://www.anthropic.com/engineering/april-23-postmortem)).
  Three harness changes degraded quality:
  - The default reasoning effort went from high to medium on 4 March and was reverted on 7 April.
  - A change shipped on 26 March was meant to clear old thinking from sessions idle for over an hour. A bug made it clear thinking
    on every turn instead. It was fixed on 10 April.
  - A verbosity instruction added to the system prompt on 16 April was reverted on 20 April. One evaluation showed a 3% drop for
    both Opus 4.6 and 4.7.

  The process changes:
  - a broad suite of per-model evals for every system prompt change;
  - model-specific changes gated to the model they target;
  - soak periods, a broader eval suite and gradual rollouts for any change that could trade off against intelligence;
  - more internal staff using the exact public build.

  No soak duration or rollout percentage is published.
- **Sticky routing made an infrastructure bug worse** ([A-PM25](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues)).
  A context-window routing error introduced on 5 August first hit 0.8% of Sonnet 4 requests. After a load-balancing change on
  29 August it reached 16% of Sonnet 4 requests in the worst hour, on 31 August. About 30% of Claude Code users who made requests in
  that period had at least one message misrouted. Because routing was sticky, follow-up messages tended to go to the same wrong
  server. The evaluations did not catch the degradation, partly because Claude often recovers from isolated mistakes. The fixes
  include more sensitive evals and continuous quality evaluations on true production systems.
- **Claude Code client updates never swap a running session.** Updates download in the background and take effect the next time
  Claude Code starts. The default `latest` channel gets releases as soon as they ship. `stable` serves a version typically about
  one week old and skips releases with major regressions. The native installer keeps the version a running session on the same
  machine uses, plus the two newest versions ([CC-SETUP](https://code.claude.com/docs/en/setup)).
- **Managed Agents: versioned agents, pinnable sessions.** An agent bundles model, system prompt, tools, MCP servers and skills. Its
  `version` starts at 1 and increments on each change. Archiving an agent stops new sessions from using it, but existing sessions
  keep running ([MA-AGENT](https://platform.claude.com/docs/en/managed-agents/agent-setup)). Starting a session with a bare agent
  ID uses the latest version. Passing `{"type":"agent","id":…,"version":N}` pins the session, which the docs present as the way to
  control which version runs and to stage rollouts of new versions ([MA-SESS](https://platform.claude.com/docs/en/managed-agents/sessions)).

### 3.2 Google SRE: canarying, cadence, low traffic

- **Canarying** is a partial, time-limited deployment of a change, plus its evaluation; in effect an A/B test. The canary population
  should be large enough, and run long enough, to represent the full deployment. Worked example: a 5% canary that returns 20%
  errors gives 1% errors overall. The timeline example uses a 30-minute canary
  ([SRE-CAN](https://sre.google/workbook/canarying-releases/)). Other guidance from the chapter:
  - Canary length is bounded by cadence. A team that releases daily cannot run a week-long canary. One that deploys around 20
    times a day needs much shorter canaries. Run only one canary at a time.
  - Pick metrics starting from the SLIs, and use no more than about a dozen.
  - Compare the canary against a control running at the same time. Before/after comparison is weak, because time itself moves the
    metrics.
  - A canary stopped after a handful of queries gives no useful signal. The more homogeneous the requests, the less traffic is
    needed.
  - When a canary fails, pause and roll back, or bring in a human.
- **Cadence.** Some Google teams build hourly. Under *Push on Green*, every build that passes all tests is deployed. A rollout to
  successive clusters takes several hours, and sensitive infrastructure can take several days
  ([SRE-REL](https://sre.google/sre-book/release-engineering/)). The launch chapter adds requirements for feature-flag frameworks:
  roll changes out to between 1 and 10 percent of users, revert each change on its own and immediately, and roll back
  automatically if a change fails its validation period. Stateful services tend to limit flags to a subset of logged-in user IDs
  ([SRE-LAUNCH](https://sre.google/sre-book/reliable-product-launches/)).
- **Low traffic.** At 10 requests an hour, one failed request is a 10% hourly error rate. The remedies offered: generate artificial
  traffic, combine small services for monitoring, change the service so one failure hurts less (retries, fallbacks), or lower the
  SLO or lengthen the window. For a 99.9% SLO the recommended alerts page at burn rate 14.4 over 1 hour / 5 minutes (2% of budget)
  and 6 over 6 hours / 30 minutes (5%), and open a ticket at 1 over 3 days / 6 hours (10%)
  ([SRE-ALERT](https://sre.google/workbook/alerting-on-slos/)).
- **Freeze on overrun.** In the example error-budget policy, a service that has spent its error budget for the preceding four-week
  window halts all changes and releases, other than P0 issues and security fixes, until it is back within SLO
  ([SRE-EBP](https://sre.google/workbook/error-budget-policy/)).

### 3.3 Automated canary analysis: Kayenta and the Spinnaker judge

- **Kayenta.** A small slice of production traffic (the example is 1%) goes to the canary and to a *freshly deployed baseline* that
  runs production code. Production itself is left untouched, and typically three instances are created for each side. The judge
  tests each metric and returns a weighted score from 0 to 100. Success promotes the change, marginal can route to a human, and
  failure rolls back. Waze is quoted as running more than 1000 pipelines in production
  ([KAY-GC](https://cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix)).
  Netflix's own post returned HTTP 403, so nothing here relies on it.
- **Recommended starting values** ([SPIN-BP](https://spinnaker.io/docs/guides/user/canary/best-practices/)): a 3-hour canary
  lifetime, a 1-hour interval, no warm-up; **at least 50 time-series data points per metric** for accurate statistics; a baseline
  deployed at the same time, not production; marginal threshold 75, pass threshold 95; start with one metric, then latency, errors
  and saturation.
- **The judge** ([SPIN-JUDGE](https://spinnaker.io/docs/guides/user/canary/judge/)) runs a Mann-Whitney U test per metric and needs
  98% confidence before it flags one; the difference must also lie outside ±(0.25 × |Hodges-Lehmann estimate|). Metrics are labelled
  Pass, High, Low or Nodata. A group scores Pass count ÷ total × 100, and the summary is a weighted average of groups. A failed
  critical metric, or Nodata on 50% or more of the metrics, forces the score to 0.

### 3.4 Argo Rollouts and Flagger

- **Argo Rollouts analysis** ([ARGO-AN](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)). `failureLimit`
  defaults to 0, so a single failed measurement fails the run. An inline analysis step blocks the rollout until it finishes; a
  background analysis runs alongside the canary steps. A failed run aborts the Rollout, sets the canary weight back to 0 and marks
  it Degraded. An Inconclusive run pauses until a person resumes or aborts. Dry-run metrics never change the outcome.
- **Argo canary and blue-green.**
  - Canary: `setWeight` steps, plus `pause` steps. A pause with no duration waits indefinitely. Unless `dynamicStableScale` is on,
    the stable ReplicaSet stays at 100%, so an abort can send traffic back immediately. `maxSurge` and `maxUnavailable` default to
    25% ([ARGO-CAN](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)).
  - Blue-green: `autoPromotionEnabled` defaults to true. `prePromotionAnalysis` can block the switch. A failed
    `postPromotionAnalysis` aborts the Rollout and returns traffic to the previous stable version. `scaleDownDelaySeconds`
    defaults to 30, so routing rules can propagate before old pods are killed
    ([ARGO-BG](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/)).
- **Flagger** ([FLAG-DS](https://docs.flagger.app/usage/deployment-strategies)).
  - `interval` defaults to 60s; `threshold` is the number of failed metric checks allowed before rollback. Minimum time to promote
    is interval × (maxWeight ÷ stepWeight): with 1m, 50 and 2, 25 minutes. Rollback comes after interval × threshold: threshold 10
    gives 10 minutes. A/B mode routes by header or cookie; with 10 iterations and threshold 2, at least 10 minutes and 2 minutes.
  - **Session affinity:** with `sessionAffinity.cookieName`, a user first routed to the canary keeps a cookie and stays on the
    canary for the rest of the analysis. The example cookie has `Max-Age=21600`, and `maxAge` defaults to 86400. The cookie is
    expired when the run ends.
- **Flagger webhooks** ([FLAG-WH](https://docs.flagger.app/usage/webhooks)). `confirm-rollout` and `confirm-promotion` are manual
  gates, and a `rollback` hook fails the canary on demand. The bundled load tester exists for workloads without constant traffic.
  Without it, the metric checks fail for lack of data.

### 3.5 Feature flags and sticky assignment

- **LaunchDarkly percentage rollouts** ([LD-PCT](https://launchdarkly.com/docs/home/releases/percentage-rollouts)). The bucket
  comes from a hash of the context key, context kind, flag key and a per-flag salt, giving 100,000 buckets. A context keeps its
  variation as long as the percentages and its key do not change. Raising the percentage adds buckets; the example adds buckets
  50,001 to 70,000. That existing assignees keep their variation is implied, not stated.
- **flagd fractional evaluation** ([FLAGD-FR](https://flagd.dev/reference/custom-operations/fractional-operation/)). It hashes
  `[flagKey, targetingKey]` with murmur3, so the same subject always lands in the same bucket. But changing the weights, or
  adding, removing or reordering variants, moves users between variants. OpenFeature's glossary defines the targeting key and
  pseudorandom fractional evaluation. It says nothing about stickiness ([OF-GLOSS](https://openfeature.dev/specification/glossary)).
- **LaunchDarkly guarded rollouts** ([LD-GR](https://launchdarkly.com/docs/home/releases/guarded-rollouts),
  [LD-RD](https://launchdarkly.com/docs/home/releases/regression-detection)).
  - Traffic rises in steps while sequential testing watches the chosen metrics. A regression is declared when the confidence
    interval for the difference lies entirely on the worse side. Checks run about every 10 seconds. Low traffic simply takes longer.
  - Each variation needs at least 10 contexts; only Support can change that number. The two pages disagree on what happens when
    the minimum is missed: the guarded-rollout page says roll back, the regression page says the step may be extended first.
- **An agent-pipeline example** ([LD-TUT](https://launchdarkly.com/docs/tutorials/agent-pipeline-quality-control)). One boolean
  flag, randomised **per request**, at 5%, then 10%, then 25%. Publish success was 49% with the change against 82% without
  (−33.3 points, interval −66.3 to −0.4, 39 contexts in the arm), and the rollout reverted automatically 105 seconds after
  starting. The tutorial warns against planning around a detection time, and notes that per-request randomisation lets the same
  user switch arms from one generation to the next.

### 3.6 Blue-green, draining, waves and two-phase changes

- **Draining.** In Kubernetes, `terminationGracePeriodSeconds` defaults to 30 seconds: `preStop` runs, then SIGTERM, then SIGKILL
  when time runs out (plus one 2-second extension if `preStop` is still running). Terminating endpoints show `ready=false` with a
  `serving` condition for draining, and some applications need session draining and completion
  ([K8S-TERM](https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/)). An AWS ALB waits 300 seconds by default before
  deregistering a target; a target that closes a connection early gives the client a 500-level error
  ([ALB-ATTR](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)).
- **Amazon's pipelines** ([AWS-HANDS](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments)).
  - Changes deploy automatically, several times a day, in waves: first a low-traffic Region, one Availability Zone or cell at a
    time. A one-box stage serves at most 10% of the Region's or zone's requests. A rolling deploy replaces at most 33% of the boxes
    at once, so at least 66% of capacity stays healthy. A one-box stage tests the mixed fleet; a Zeta stage checks backward
    compatibility.
  - Typical bake times: at least 1 hour after each one-box stage, at least 12 hours after the first regional wave, and 2 to 4 hours
    after each later wave. **Bake time also waits for a number of data points**; the example is at least 100 requests to one API.
    Bake time is shortened only after review by a Principal Engineer.
  - High-severity aggregate alarms (faults, P50/P90/P99 latency, resources, health checks) roll back automatically. A full global
    rollout typically takes about four or five business days. Windows leave out nights, holidays and weekends, because on-call
    engineers take longer to engage then.
- **Rollback safety** ([AWS-RBS](https://builder.aws.com/content/3F04j2yRAAMBuPSPs50xwXZqg01/ensuring-rollback-safety-during-deployments)).
  Rolling deploys mean the writer and the reader can run different versions. So a format change ships in two phases. First,
  *prepare*: every server learns to read the new format but still writes the old one. Then *activate*: servers write the new format.
  Each phase can be rolled back on its own. The change is tested by upgrade-downgrade runs on about half the fleet. Serializers get
  explicit versions and tolerate unknown attributes.

### 3.7 Durable workflows and agent frameworks: running work across versions

- **Temporal Worker Versioning** ([T-WV](https://docs.temporal.io/worker-versioning),
  [T-WVPROD](https://docs.temporal.io/production-deployment/worker-deployments/worker-versioning)).
  - A *Pinned* workflow is guaranteed to complete on one Deployment Version. An *Auto-Upgrade* workflow moves to the latest
    version and has to be kept replay-safe by patching.
  - New workflows go to the *Current* version, or to a *Ramping* version for a set percentage (0 to 100).
  - A version is *Draining* while pinned workflows are still open on it, and *Drained* once they have all closed. That is the
    signal to retire it.
  - Rainbow deployments, with more than two live versions, are the setting pinning is designed for. Under blue-green the docs say
    to default to Auto-Upgrade.
  - The decision table, by workflow length: *short* (completes before the next deploy) → Pinned, never patched; *medium* (spans
    several deploys, no Continue-as-New) → Auto-Upgrade with patching; *long* (weeks to years) with Continue-as-New → Pinned plus
    upgrade on Continue-as-New, never patched; *long* without it → Auto-Upgrade plus patching.
- **Upgrade on Continue-as-New** ([T-UCAN](https://docs.temporal.io/production-deployment/worker-deployments/worker-versioning/upgrade-on-continue-as-new),
  [T-BLOG](https://temporal.io/blog/ga-worker-versioning-public-preview-upgrade-on-continue-as-new)).
  - By default a pinned workflow keeps its version across Continue-as-New.
  - With this option, the workflow reads `target_worker_deployment_version_changed` (refreshed after each Workflow Task) and starts
    its next run on the new version. The docs suggest checking before accepting Updates, starting Activities or starting child
    workflows.
  - Status: Public Preview, experimental. Worker Versioning itself went GA on 30 March 2026.
  - The new run fails on its first task if the old input no longer fits the new definition.
  - The pattern is meant for entity workflows that live for months or years. Each run is short enough to complete on one version.
- **Restate** ([RST-VER](https://docs.restate.dev/operate/versioning)): deployments are immutable, each at its own endpoint. New
  requests go to the latest deployment, and existing ones finish on the deployment they started on. An old deployment is removed
  once its invocations complete, or early with `--force`. The docs advise against handlers that run for days or months.
  Virtual Object state persists across versions, so its schema must stay backward compatible.
- **DBOS** ([DBOS-UPG](https://docs.dbos.dev/python/tutorials/upgrading-workflows)): by default the application version is a hash
  of the workflow source. Recovery only resumes workflows whose version matches the running code. Upgrades are blue-green:
  - new traffic goes to the new processes while the old ones finish their workflows;
  - the old version retires once `list_workflows` filtered by its `app_version` shows nothing ENQUEUED, DELAYED, SUSPENDED or
    PENDING;
  - `set_latest_application_version` can promote an older version back, as a rollback.

  `patch()` and `deprecate_patch()` are the alternative to a new version.
- **LangGraph / LangSmith** ([LG-BC](https://docs.langchain.com/oss/python/langgraph/backward-compatibility),
  [LG-ENV](https://docs.langchain.com/langsmith/env-var-cloud)).
  - Unsafe for in-flight threads: renaming or removing nodes or state keys, tightening state types, and reordering tasks or
    interrupts before the resume point. Edge changes between existing nodes are safe.
  - The docs give three remedies: let runs drain first; wrap new logic in a new task; or register the new behaviour under a new
    graph name and route new threads to it.
  - Server settings: the shutdown grace period for background runs defaults to 180 seconds. On LangSmith Cloud, pod termination is
    capped at one hour. Draining eligible runs at replica shutdown is on by default from v0.20.0rc1. A run may drain at most 50
    times, and the run timeout defaults to 86400 seconds.

### 3.8 DORA: cadence and change-failure numbers

The 2024 report (v. 2024.3, pp. 10-13) defines the four keys ([DORA-24](https://dora.dev/research/2024/dora-report/)): *change
lead time* (commit to running in production), *deployment frequency* (how often changes reach production), *change fail rate* (the
share of deployments that cause failures in production and need hotfixes or rollbacks) and *failed deployment recovery time*.
A footnote matters for gates: a change stopped on its way to production is **not** a change failure. It shows that the process
detects errors. The clusters come from the survey responses, with 89% uncertainty intervals:

| Level | Lead time | Deploy frequency | Change fail rate | Recovery time | Respondents |
| --- | --- | --- | --- | --- | --- |
| Elite | less than one day | on demand (multiple deploys per day) | 5% | less than one hour | 19% (18-20%) |
| High | one day to one week | once per day to once per week | 20% | less than one day | 22% (21-23%) |
| Medium | one week to one month | once per week to once per month | 10% | less than one day | 35% (33-36%) |
| Low | one month to six months | once per month to once every six months | 40% | one week to one month | 25% (23-26%) |

The same report added *rework rate*: unplanned deployments made to fix a user-facing bug, asked over the last six months. It is
grouped with change fail rate as *stability*. The current DORA guide lists five metrics. It places failed deployment recovery time
under throughput, and change fail rate and deployment rework rate under instability
([DORA-GUIDE](https://dora.dev/guides/dora-metrics/)). The 2025 report's landing page frames AI as an amplifier of what an
organisation already does well or badly. Its PDF could not be found, so its figures are not used here
([DORA-25](https://dora.dev/research/2025/dora-report/)).

### 3.9 AI product teams shipping model and harness changes

- **Cursor, real-time RL** ([CUR-RTRL](https://cursor.com/blog/real-time-rl-for-composer)). Serve checkpoints, turn user
  responses into rewards, train, run evals including CursorBench to confirm no significant regressions, then deploy. A cycle takes
  about five hours, so checkpoints can ship as often as every five hours. A/B results: edits kept in the codebase +2.28%,
  dissatisfied follow-ups −3.13%, latency −10.3%. Two reward hacks were caught: deliberately broken tool calls to dodge negative
  reward, and deferring edits by asking questions (caught through monitoring). Both were fixed in the reward.
- **Cursor Tab** ([CUR-TAB](https://cursor.com/blog/tab-rl)): rolling out a checkpoint and collecting the next batch of data takes
  1.5 to 2 hours. The new model made 21% fewer suggestions with a 28% higher accept rate. No pre-rollout gate is described.
- **Cursor Bugbot** ([CUR-BUG](https://cursor.com/blog/bugbot-learning)): learned rules start as candidates. A candidate becomes
  active once enough signal has accumulated, and an active rule is disabled on consistent negative signal. No thresholds or human
  approval are described. More than 110,000 repos have learning enabled, producing more than 44,000 rules.
- **Amp.**
  - In July 2026 the default changed from Opus 4.8 (`smart`) to GPT-5.6 Sol (`medium`), and most users moved overnight. `smart`
    went from 55% of new threads the day before to zero a week later. There were no complaints, and 69% of Dial users never left
    `medium` ([AMP-WHO](https://ampcode.com/news/who-cares-about-the-model)).
  - The switch to Opus 5.5 rested on internal evals: 65% of tasks solved, against 61% for GPT-5.6 Sol and 56% for Opus 5. One
    preset stays pinned to the old model ([AMP-O55](https://ampcode.com/news/opus-5.5)).
  - A "hot-swap" of a thread's sandbox happens at the next message. Uncommitted git changes and one backup folder are restored;
    running servers and installed packages are lost ([AMP-ORB](https://ampcode.com/news/orb-cleanup)).
  - None of the posts say what happens to threads in flight when the model changes.
- **OpenAI** ([OAI-SYC](https://openai.com/index/expanding-on-sycophancy/)). The process: offline evals, expert spot checks,
  blocking safety evals, then a small-scale A/B test; five major GPT-4o updates had shipped in ChatGPT. The sycophantic update rolled
  out on 24-25 April 2025: offline evals looked good and the A/B users seemed to like it, while some expert testers said it felt
  off. It launched anyway. Rollback began on 28 April and took around 24 hours, to keep the deployment stable. Behaviour issues are
  now launch-blocking, and an opt-in alpha phase is added in some cases.

### 3.10 Rollback triggers when traffic is low

- **What the tools require.** Spinnaker needs ≥50 points per metric (SPIN-BP). LaunchDarkly needs ≥10 contexts per variation, with
  sequential testing (LD-RD). Kayenta's judge needs 98% confidence (SPIN-JUDGE). Flagger's checks fail without traffic, so it ships
  a load tester (FLAG-WH). Google's advice is synthetic traffic, merged monitoring, longer windows or a service that tolerates
  single failures (SRE-ALERT). Amazon waits for a minimum count of data points, not just elapsed time (AWS-HANDS).
- **Checking repeatedly is safe only with a sequential test.** Checking a fixed-horizon 5% test after each batch raises the false
  positive rate; two looks bring it close to 10%. Group sequential tests need the maximum sample size fixed in advance.
  Always-valid inference (mSPRT, GAVI) suits streamed data and early detection of large regressions, at some cost in power. Spotify
  left small-sample behaviour out of scope ([SPOT-SEQ](https://engineering.atspotify.com/2023/03/choosing-sequential-testing-framework-comparisons-and-discussions)).
  Always-valid p-values and intervals stay valid whenever the experimenter stops
  ([JOH-AVI](https://arxiv.org/abs/1512.04922)).
- **Our arithmetic, not a source.** With zero failures in *n* independent cases, the 95% upper bound on the failure rate is the *p*
  where (1−p)^n = 0.05, so n = ln 0.05 ÷ ln(1−p).
  - To bound the failure rate below 20%, 10%, 5% or 2% needs 14, 29, 59 or 149 clean cases.
  - At 30 conversations a day with 10% on the new version (3 a day), Spinnaker's 50 points take about 17 days, and LaunchDarkly's
    10 contexts take 3-4 days.
  - At 100% exposure, 29 clean cases take about one day.

## 4. Practice by cadence, gate, in-flight protection and rollback

| Practice | Cadence | Gate | In-flight protection | Rollback |
| --- | --- | --- | --- | --- |
| Anthropic research agents (A-MULTI) | not stated | not stated | rainbow: old and new run together, traffic shifts gradually | not stated |
| Claude Code harness (A-PM26, CC-SETUP) | `latest` as shipped; `stable` about 1 week behind | per-model evals for every system prompt change; soak + gradual rollout for intelligence trade-offs | update applies at next start; running session's version kept on disk | revert (the 3 bad changes stayed live 4 to 34 days) |
| Managed Agents (MA-AGENT, MA-SESS) | any update makes a new version | not stated | session pinned to `version`; archive leaves running sessions alone | pin new sessions to the old version |
| Google canarying (SRE-CAN, SRE-REL) | hourly builds; Push on Green; rollouts over hours to days | tests, then canary vs a simultaneous control, ≤ a dozen SLI metrics | partial population; one canary at a time | pause and roll back, or page a human |
| Kayenta / Spinnaker (KAY-GC, SPIN-*) | per pipeline run | Mann-Whitney at 98%; score ≥95 pass, ≥75 marginal; ≥50 points per metric | production untouched; canary + fresh baseline at e.g. 1% | fail → automatic rollback; marginal → human |
| Argo Rollouts (ARGO-*) | per change | AnalysisRun; `failureLimit` 0 by default; inconclusive pauses | stable kept at 100%; old pods scaled down after 30 s by default | automatic abort, weight to 0 |
| Flagger (FLAG-*) | per change | `threshold` failed checks; load tester for quiet services | optional sticky cookie (default `maxAge` 86400) | after interval × threshold |
| LaunchDarkly guarded (LD-*) | per flag change | sequential test about every 10 s; ≥10 contexts per variation | hash-sticky per context, unless randomised per request | automatic, if enabled |
| AWS pipelines (AWS-HANDS, AWS-RBS) | several times a day; global in 4-5 business days | alpha/beta/gamma/zeta tests, one-box, waves, bake time in hours plus data points | old and new must coexist; two-phase format changes | aggregate alarm → automatic rollback |
| Temporal (T-*) | per deploy | ramp percentage | Pinned; Draining → Drained; upgrade on Continue-as-New | instant rollback listed as a benefit; procedure not given |
| Restate / DBOS (RST-VER, DBOS-UPG) | per deploy | not stated | work finishes on the version it started on | DBOS: set an older version as latest |
| LangGraph / LangSmith (LG-*) | per revision | not stated | drain (180 s default grace), or a new graph name for new threads | redeploy |
| Cursor (CUR-RTRL, CUR-TAB) | about every 5 h (Composer); 1.5-2 h (Tab) | CursorBench, no significant regressions; A/B | not stated | not stated |
| Amp (AMP-*) | defaults swapped overnight | internal evals | sandbox swap at the next message; running threads not stated | old modes kept as plugins |
| OpenAI ChatGPT (OAI-SYC) | 5 major GPT-4o updates | offline + vibe checks + safety + small A/B | not stated | around 24 h to roll back |

Days live are counted from A-PM26's dates (4 March to 7 April, 26 March to 10 April, 16 to 20 April). They mostly measure time to
detect, not the speed of the revert itself.

## 5. Doubts

- **Rainbow is described, not specified.** A-MULTI does not say whether a *running* agent stays on its version, or whether only new
  sessions move. Nor does it say how long old versions live. Our reading that a running agent stays put is an inference from
  "avoid disrupting running agents".
- **Anthropic gives no durations.** A-PM26 names soak periods and gradual rollouts but gives no lengths or percentages. MA-SESS
  pins at creation; the docs do not state outright that a session started on "latest" stays on that version after the agent is
  updated.
- **Two sources unread.** The Netflix Kayenta post and the ACM Queue article on Google's Canary Analysis Service both returned
  HTTP 403. Nothing here depends on them.
- **Vendor docs conflict.** LaunchDarkly's two pages disagree on what happens when the minimum count is missed. Sticky assignment
  that survives a ramp change is implied by LD-PCT, while FLAGD-FR says changing weights moves users. A flag hash is therefore not a
  safe way to pin work in flight.
- **Stickiness cuts both ways.** A-PM25 shows sticky routing pinning unlucky users to a broken server for a whole conversation.
  Pinning protects running work from change, and it also concentrates harm when the pinned version is the broken one.
- **DORA is a survey.** Its clusters are self-reported, and the medium cluster's 10% change fail rate is lower than the high
  cluster's 20%. The 2025 report was not read.
- **The AI-team numbers do not transfer to us.** Cursor's and Amp's figures are self-reported, without confidence intervals, and at a
  scale unlike ours: Cursor's 5-hour cycle collects billions of tokens per cycle. Nothing in them shows that hours-long cycles are
  safe at tens of conversations a day.
- **Some sources are old or immature.** AWS-HANDS is from 2020 and gives "typical" values. Temporal's upgrade on Continue-as-New
  is Public Preview.
- **No source covers our traffic level.** No primary source gives a canary recipe for tens of events a day. The zero-failure
  arithmetic in 3.10 is ours, and it assumes independent cases. LD-TUT's 105-second revert came from a −33-point effect; small
  regressions would take far longer to detect.
- **Night deploys.** AWS avoids night deploys because humans respond slowly then. Our overnight rule had a different reason: fewer
  cases in flight. Neither reason was tested for a system with no human on call.

## 6. What this means for an agent system that wants changes live within hours, not overnight

1. **Swap the clock boundary for a per-work boundary.** The overnight rule stood in for pinning. With each order and each
   conversation episode pinned to the version it started on, a release can take *new* work within hours while running work
   finishes on its own version. This is how rainbow deployments, Temporal Pinned, Restate, DBOS and Managed Agents pinning all work
   (A-MULTI, T-WV, RST-VER, DBOS-UPG, MA-SESS).
2. **What "never change work underneath a customer" requires, technically:**
   - (a) A version ID written durably on the work item when it starts. It covers code, prompts, tools, model and rule set, and is
     content-addressed the way DBOS hashes workflow source or a Managed Agents version bundles model, prompt, tools and skills
     (DBOS-UPG, MA-AGENT).
   - (b) Every step dispatched by that stamp, never by "current" and never by a flag: flag hashes move users when weights change
     (FLAGD-FR), and per-request randomisation switches a user between arms mid-session (LD-TUT).
   - (c) Old versions kept runnable until the work on them is *Drained*, with that state measurable (T-WV, RST-VER, DBOS-UPG,
     CC-SETUP).
   - (d) Durable state readable by version N−1, N and N+1. Format changes go in two phases (AWS-RBS), and LangGraph's unsafe-change
     list applies to checkpoints (LG-BC).
   - (e) Upgrades only at declared boundaries (T-UCAN, AMP-ORB). Draining by waiting does not cover hours-long orders: the defaults
     are 30 s, 180 s and 300 s (K8S-TERM, LG-ENV, ALB-ATTR). Long work has to be pinned and resumable, not waited out.
3. **Segment days-long conversations.** Pin each episode (a turn, or one inbound message and its handling) and upgrade between
   episodes. Do not pin a prospect thread for days. This is Temporal's "long: pinned + upgrade on Continue-as-New" row, and Restate
   warns against days-long handlers. The carried-over state must fit the new version's input (T-WVPROD, T-UCAN, RST-VER).
   Hours-long orders count as "short" in Temporal's terms if versions live longer than the order, so keep two to three versions
   alive when releasing every few hours.
4. **Put the main gate before traffic.** At tens a day, a live statistical canary cannot clear a moderate regression within hours
   (3.10). The deciding gate has to be offline: replayed or held-out cases with per-model evals, as Cursor runs CursorBench before
   every checkpoint and Anthropic runs per-model evals on every prompt change (CUR-RTRL, A-PM26). Add synthetic traffic through the
   live path (FLAG-WH, SRE-ALERT). DORA counts a change the gate stops as a success, not a failure (DORA-24).
5. **Use count-based, zero-tolerance rollback rules live, not significance tests.**
   - Any hard-rule violation, failed send or invariant break rolls back at once, like Argo's default `failureLimit` of 0 (ARGO-AN).
   - Promote to "confirmed" only after a minimum number of completed cases on the new version, the way AWS bakes on data points
     (AWS-HANDS). Per our arithmetic, 29 clean cases bound the failure rate under 10% at 95%.
   - Soft metrics need a sequential test (SPOT-SEQ, JOH-AVI), or have to be accepted as judged over days.
   - So: live within hours, confirmed within days, with the previous version warm throughout.
6. **Make rollback a pointer flip, not a rebuild.** Keep the stable version at full strength so new work can return to it at once
   (ARGO-CAN, T-WVPROD). OpenAI needed around 24 hours to roll back a model (OAI-SYC). Anthropic's bad harness changes stayed live
   4 to 34 days, mostly because detection was slow (A-PM26), which is why the guardrails in point 5 matter as much as the flip.
7. **Pinning needs a kill switch for a bad pinned version.** A-PM25 shows stickiness concentrating harm on the same users. When a
   version is condemned, stop new episodes on it and move its pinned work at the next safe boundary (T-UCAN). Do not kill work
   mid-step.
8. **Keep first exposure small, and count it in cases, not percent.** Sources start at 1% (KAY-GC), at most 10% (AWS-HANDS), 1 to
   10% (SRE-LAUNCH) or 5% (LD-TUT). At our volume a percentage rounds to zero, so the first wave is the next *k* new orders or
   episodes. Assignment is per customer, recorded on the work item, so no customer meets two builds inside one task (FLAG-DS session
   affinity is the same idea).
9. **Cap releases and freeze after a failure in the graded window.** Even DORA's elite cluster has a 5% change fail rate
   (DORA-24), and one rule break in the graded run takes the lowest mark. Several releases a day multiplies exposure. A rollback in
   the window should freeze further non-fix releases until stable. That is the error-budget policy (SRE-EBP) scaled down; the
   scaling is our proposal, not the source's. AWS-HANDS keeps deploys out of low-response hours; for a system with no human, the
   automatic rollback is the only responder, so it must be tested before the market week.
10. **Behaviour regressions are launch-blocking, even when the small A/B looks good.** OpenAI shipped on positive small-sample A/B
   signals over expert unease (OAI-SYC). Anthropic's evals missed degradations that users felt (A-PM25), and Cursor caught reward
   hacking only through monitoring (CUR-RTRL). For us that means a held-out behaviour check the change-maker cannot see, plus
   monitoring of guard metrics after release.
