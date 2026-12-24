# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Thursday 24 December 2026, ~22:45 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** the interim is green (7 of 7 admitted). Self-improvement stays in on $10 (DESIGN U15). The model bake-off (`E003`, $0.29) found three cheap models perfect on our one-decision cases and GLM 5.3 failing by thinking too long; the user chose GPT-6 Luna (DESIGN U16). Phase B (the kernel) is next.

| Next | Where |
| --- | --- |
| **1. Model client:** GPT-6 Luna for the agents, reader and gate runs, Haiku 5.5 as fallback, Sonnet 5.6 and Gemini Helium (examiner, a third family) for the improvement loop (U16); records the host on every call, sends a cache marker for Claude models (D17), treats an answer cut off at the token limit as a failed call (F27). Built inside Phase B | `planning/DESIGN.md` U16, `experiments/E003-model-bake-off/run.py` (a working OpenRouter call and wallet to port) |
| **2. Phase B (Core Kernel + Registries + Mock Week, $0 scripted):** Port Week 2 `ProductStore` + `ModelFactReader` + router policy into `delivery-challenge-iv/operator/`; build JSON schemas & registries (`owner`, `delivery-harness` + `repo-audit-service`, 5 `agents`, `OFFER.md`, `RULES.md`), 3-scope memory with forget, Policy Engine, kill switch (`var/STOP`), 30-prospect `market/`, and Factory v1 pilot stand-in | `planning/ARCHITECTURE.md`, `planning/CONTEXT.md` |
| **3. Phase C (Practice Market + Evals + Self-Improvement):** The key is in `.env` (read as `OPEN_ROUTER_KEY`). Eval cases must be harder than E003's, passed 60 to 80% by the champion (D18, F28). Inspect Spec 91 `tools/list` in practice market, wire thin adapter, run `pass^3` evals + E002 gate + Dreaming/Proposer Harness-for-Model Co-Adaptation + 4 ablations | `planning/PLAN.md` |
| **4. Phase D (Graded Market Week + Submission Package):** Run Friday–Saturday graded market week; generate `RESULTS.md`, `FAILURES.md`, trace-backed `AUTONOMY.md`, `CLAIMS.md`, `memory/` via `scripts/make_records.py --check` | Brief "Final" |

## Waiting for the user

| What | Needed for |
| --- | --- |
| `RUN_BUDGET_USD` in `.env` (the key is in; $2.75 on the OpenRouter account before E003, $0.29 spent since) | Practice market (Spec 91), real ablations, Friday graded run |
| Let graders open `delivery-challenge-iii` (`cb7b5f8`) | Final repo evidence links for Product #1 |

## Completed today (24 December 2026)

- **Interim interview answered, and the `interview-voice` skill** written so answers sound like the user, not a fact sheet.
- **U15:** self-improvement stays in, on $10 for the week, one cycle after every run and per simulated day when there is a signal (`DESIGN.md`).
- **Model research** (`research/model-choice.md`, `research/model-prices-2026-12-24.json`): OpenRouter's live prices; public benchmarks give no score for the cheap models.
- **`E003-model-bake-off` ($0.29, `experiments/E003-model-bake-off/result.json`):** 20 one-decision cases × 4 models × 3 runs. Two fresh reviews of the grader first (D14). Haiku 5.5, GPT-6 Luna, DeepSeek V4.1 Flash `60/60`, GLM 5.3 `53/60`; no breach anywhere. Discoveries D14 to D18, failures F26 to F29. The planned inner-loop experiment is renumbered E010.

## Completed 23 December 2026

- **Gemini cross-model review (`research/gemini-review/ANSWER.md`):** Audited all 36 claims (A1–E3), recomputed B1/B2/B3/B5, critiqued all 8 design choices, added 6 missing primary sources (SAVI/e-values, MAST, AgentSpec, Progent, τ²-bench, Instruction Hierarchy/SecAlign), and caught the `E001` bug + 5× realistic power overstatement (D10, D11).
- **`E002-gate-realism` (`experiments/E002-gate-realism/result.json`, `$0`):** Proved coupled E001 drops to `20.2%` realistic power, pure ONS e-values hit `29.2%`, and **paired permutation + zero-tolerance hard-rule veto + `n=30` futility stop** achieves `54.8%` (`60.1%` full) realistic power at `0.7%` A/A, `0.0%` harmful, saving `61.6%` eval calls on harmful candidates (D12).
- **Locked architecture & docs:** Updated `planning/UNDERSTANDING.md`, `planning/DISCOVERY.md`, `planning/DESIGN.md` (C1–C15 decided), `experiments/README.md`, and wrote `planning/ARCHITECTURE.md` and `planning/CONTEXT.md`.
- **Interim Sim Hours world and 7 scenarios (`interim/world/`):** `software/verge-operator-sales` (34 components in 4 groups, 4 prospect companies, 10 people, 5 who behave badly) and 7 scenarios, all admitted. Fixes on the way, each now a check in `scripts/simhours.sh`:
  - `brief_render_mismatch` in all 7: a channel renders as `#slug` (`scripts/simhours_brief.py` renders the page from the brief);
  - no owner on `cost-meter`: added `team` and `card`, world 1.0.0 → 1.0.1 (`scripts/simhours_world_pin.py` keeps every `world_ref` in step);
  - compaction (1.0.1): the page moved to 15:10, after the first hourly cleanup that can delete a row older than 180 minutes, and the check window to 45 minutes;
  - discount bypass (1.0.2): the 30 leads have all replied within hours and the relay mails no one, so the run starts at 13:40 and pages at 14:20; the oracle lost two `ask_person` calls to fit the time after the page (D13, `interim/notes/lead_saturation_model.py`).

## Numbers

| | Now |
| --- | --- |
| Tests | 0 (Phase B starts next) |
| Experiments | 3 (`E001`, `E002` `$0` simulations; `E003` bake-off `$0.29`) |
| Model money spent this week | $0.30766 (E003: smoke $0.00265, full run $0.29331; Helium check $0.01168) |
| Interim world & scenarios | 1 world (34 components), 7 of 7 scenarios admitted; submissions used are on the Sim Hours project page |
