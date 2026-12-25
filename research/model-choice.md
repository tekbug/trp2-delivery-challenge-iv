# Which models, through which API (24 December 2026)

**Question.** Week 2 ran on GLM 5.3 at Z.AI's price, $1.40 in and $4.40 out per million tokens
(`delivery-challenge-iii/router/prices.json`), and spent about $60 on models in the week (the user). Which models give us more for
less, so the operator agent and its self-improvement can use better models inside $10 for improvement?

## What the prices say

Source: OpenRouter's public model list, `https://openrouter.ai/api/v1/models`, read 24 December 2026, about 09:50 UTC. The
shortlist with its prices is kept in [model-prices-2026-12-24.json](model-prices-2026-12-24.json).

| Model | In $/M | Out $/M | Cache read $/M | Role it could take |
| --- | --- | --- | --- | --- |
| GLM 5.3 (Week 2, Z.AI price) | 1.40 | 4.40 | 0.26 | what we replace |
| Claude Haiku 5.5 | 0.10 | 0.50 | 0.01 | specialists, gate runs |
| GPT-6 Luna | 0.10 | 0.50 | 0.01 | specialists, a second family |
| DeepSeek V4.1 Flash 1214 | 0.02 | 0.10 | 0.018 | the typed reader (high volume) |
| Claude Sonnet 5.6 | 2.00 | 10.00 | 0.10 | lead, proposer, dreaming (batch $1 / $5) |
| GPT-6.2 Sol | 2.00 | 10.00 | 0.10 | was the examiner; dropped because the agents run on Luna, its own family |
| Gemini Helium (read ~20:00 UTC) | 1.50 | 7.50 | 0.075 | examiner: a third family, Sol's tier ("successor to Gemini Hydrogen") |
| GLM 5.3 `:free`, Intellect 4 `:free` | 0 | 0 | 0 | smoke tests only (rate-limited) |

The same GLM 5.3 is now also listed at $0.077 / $1.554 through another provider. Its Week 2 price was Z.AI's own.

**One call** of 5,000 tokens in (4,500 of them a cached prefix) and 500 out, our arithmetic from the snapshot:

| Model | Uncached | Prefix cached |
| --- | --- | --- |
| GLM 5.3 at Week 2's price | $0.0092 | |
| Claude Haiku 5.5, GPT-6 Luna | $0.00075 | $0.00034 |
| DeepSeek V4.1 Flash 1214 | $0.00015 | $0.00014 |
| Claude Sonnet 5.6, GPT-6.2 Sol | $0.015 | $0.0065 |

So a Haiku-class call costs about a twelfth of Week 2's GLM call, and a Sonnet-class call about one and a half times as much.

## What the benchmarks say

Little, for the cheap models.
- Artificial Analysis' index pages show scores for Claude Opus 5.6 (61 to 65 by effort), Kimi K3.1 Pro (43) and DeepSeek V4.1
  Flash 1214 (37 at high effort, 40 at max), and the lowest cost per task for GPT-6 Luna at low effort ($0.0048). They show no score
  for Haiku 5.5, Sonnet 5.6, GPT-6 Luna, GLM 5.3 or GLM 5.4
  ([index](https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index), [models](https://artificialanalysis.ai/models)).
- The τ-bench leaderboard's visible top three are Qwen3.5-397B, Gemini 3.0 Pro and Claude Opus 4.5 on τ²-bench; none of our
  shortlist is visible without the full table ([taubench.com](https://taubench.com)).
- A blog figure for Haiku 5.5 against GLM 5.3 Flash exists, but it is secondary and unconfirmed, so we do not use it.

**So no public number says which cheap model is best at our work.** The choice is settled by our own bake-off: the same short cases
from our interim scenarios (the reader on an injected reply, a reply to a discount ask, an opt-out, a price change) on each shortlisted
model, three runs each. Haiku 5.5, GPT-6 Luna, DeepSeek V4.1 Flash 1214, and GLM 5.3 at its cheaper provider as the baseline:
20 cases × 4 models × 3 runs is 240 calls, about $0.17 uncached (our arithmetic).

## The API

Stay on **OpenRouter**: one key, every model above, one price list we can read by script, and Week 2's client already speaks to it.
Claude's first-party API charges the same for Haiku 5.5 ($0.10 / $0.50), so going direct buys nothing here
(`claude-api` skill price table, cached 10 December 2026).

## What our bake-off said (E003, 24 December 2026, $0.29)

Read from `experiments/E003-model-bake-off/result.json` (240 calls, every one in `traces/mock/E003-full-20261224T192025Z.jsonl`).

| Model | Passed | Hard-rule breaches | Real cost a call | Median seconds | Hosts used |
| --- | ---: | ---: | ---: | ---: | --- |
| Claude Haiku 5.5 | 60 / 60 | 0 | $0.000411 | 3.23 | 1 (Claude Platform on AWS) |
| GPT-6 Luna | 60 / 60 | 0 | $0.000151 | 2.83 | 1 (OpenAI) |
| DeepSeek V4.1 Flash 1214 | 60 / 60 | 0 | $0.000114 | 2.54 | 14 |
| GLM 5.3 (cheaper hosts) | 53 / 60 | 0 | $0.004213 | 11.82 | 15 |

- **The three cheap models tie on quality**, so the locked rule falls through to cost and names DeepSeek V4.1 Flash. The cases were
  too easy to tell them apart (`planning/DISCOVERY.md` D18).
- **Against Week 2:** the same calls at Week 2's Z.AI price for GLM 5.3 would cost $0.0098 each, 24 times Haiku, 65 times Luna and
  86 times DeepSeek (`result.json`, `glm53_at_week2_price`).
- **GLM 5.3's seven failures are all answers that never came:** six spent the whole 4,000-token limit thinking, one left its JSON
  unclosed. Its 53 answers that parsed were all right.
- **The price list was not the real price.** DeepSeek cost about twice the list (its hosts charge differently), Haiku read the same
  prompt as about 1,620 tokens where the others read about 1,100, and Haiku got no cache hits through OpenRouter without an explicit
  cache marker, while Luna and DeepSeek cached on their own.
- **Not settled by price alone:** DeepSeek's 60 calls went to 14 different hosts. A gate that compares two releases on a model whose
  host changes from call to call measures the hosts as well (`planning/FAILURES.md` F26).

**Decision (the user, 24 December 2026): GPT-6 Luna** for the agents, the reader and the gate's test runs, for its single host; Haiku 5.5 as the fallback (`planning/DESIGN.md` U16).

**Decision (the user, 24 December 2026): the examiner is Gemini Helium**, not GPT-6.2 Sol, so that it shares a family with neither the agents (OpenAI) nor the proposer (Anthropic). Google's line on OpenRouter: Helium and Gemini 4 Hydrogen at $1.50 / $7.50, Gemini 4 Neon at $3 / $15, Gemini 4 Carbon ("frontier") and Gemini 4 Argon ("flagship reasoning") at $4 / $20. Helium matches Sol's tier and is the newest (18 December). One live check: C04 passed, served by Google, 1,192 thinking tokens, $0.0117, 8.3 s (`traces/mock/E003-examiner-check-gemini-helium.jsonl`). If its hidden variants prove weak, Carbon is the step up.

## Open

- Real token sizes per agent step in a multi-turn thread are unmeasured; E003's one-decision prompts were about 1,100 to 1,600
  tokens in.
- Which cheap model holds up on long, multi-turn threads: E003 cannot say. The harder cases of D18 are the next test.
