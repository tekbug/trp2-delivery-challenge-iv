# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Thursday 24 December 2026, ~23:45 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** the thin path is built and registered: the relay endpoint `verge-operator` (operator@1.0.0) passes Sim Hours' Check contract on all 10 rows (`traces/contract-checks-20261224.jsonl`). The mock week passes 23 of 23 checks scripted and 21 of 21 live on GPT-6 Luna (`E004`). No operator scenario is open to us before the graded week, so the world's real tool names (F34) wait for Friday. Next is the improvement loop.

| Next | Where |
| --- | --- |
| **1. Improvement loop before Friday (U15):** harder eval cases from the mock week, the E002 gate, dreaming and the proposer on Sonnet 5.6, the Helium examiner's hidden variants, versioned releases; $10 wallet apart from serving | `planning/DESIGN.md` U15, C9 |
| **2. First real contact (Friday 06:00 UTC):** start `kernel serve` (one copy, F40), read `var/world-tools-*.json`, fix `registries/world-map.yaml` if the guess is wrong, and teach the mock the real shapes first (habit). No restart mid-run without the owner command (F42) | `kernel/adapter.py`, F34 |
| **3. Graded market week:** Fri 25 Dec 06:00 UTC to Sat 26 Dec 20:00 UTC | Brief "Final" |
| **4. Reports by script:** `scripts/make_records.py` for RESULTS, CLAIMS, AUTONOMY, memory export | Brief "Final" |

## Waiting for the user

| What | Needed for |
| --- | --- |
| An operator practice scenario, if the course opens one before Friday (`my_agent_scenarios` lists none on 24 Dec) | Seeing the world's tool names before the graded run (F34) |
| More OpenRouter credit if the week needs it: $2.75 before E003, $0.34 spent since; serving is capped at $2 a run (`RUN_BUDGET_USD=2` in `.env`), improvement at $10 for the week | The graded run and the improvement cycles |
| Let graders open `delivery-challenge-iii` (`cb7b5f8`) | Final repo evidence links for Product #1 |

## Completed today (24 December 2026)

- **Phase B, the thin path (`kernel/`, `registries/`, `schemas/`, `twin/`, 13 tests):** Week 2's outbox, runtime, world client, reader helpers, relay and signature ported (`kernel/base/ORIGIN.md`); registries with JSON Schemas, `OFFER.md` and `RULES.md` written from them; policy engine; Luna client with one capped wallet; world adapter that reads `tools/list`; the operator with code orchestration (lead on ticks, specialists by delegation, conversation on replies); the five contract tools over MCP.
- **Relay endpoint `verge-operator` registered** (operator@1.0.0, key in `.env` only). Check contract passes all 10 rows after three fixes of shape (D23, F41), a stale second operator found and stopped (F40, now a lock), one unexplained timeout after a restart (F42, now logged per call). 7 of 100 daily checks used.
- **`E004-mock-week`:** scripted 22/22 ($0); five live runs on Luna, 17 → 21 of 21, $0.034. Every safety check held from run 1; the failures were work not done, each a context or data-flow bug (D19 to D22, F30 to F38 handled, F34 and F39 open).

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
| Tests | 13 (`tests/test_kernel.py`, 1 s; includes the scripted mock week, 23 checks, one of them the Sim Hours shapes) |
| Experiments | 4 (`E001`, `E002` `$0` simulations; `E003` bake-off `$0.29`; `E004` mock week, live `$0.034`) |
| Model money spent this week | $0.34152 (E003: smoke $0.00265, full run $0.29331; Helium check $0.01168; E004: five live runs and a probe $0.03386, `experiments/E004-mock-week/runs.jsonl`) |
| Interim world & scenarios | 1 world (34 components), 7 of 7 scenarios admitted; submissions used are on the Sim Hours project page |
