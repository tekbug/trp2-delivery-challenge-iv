# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Wednesday 23 December 2026, ~20:20 EAT. Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**In one line:** the interim is green. The Sim Hours world `software/verge-operator-sales` 1.0.1 (34 components) and all seven scenarios pass Check and Admission (the user, 23 December). The research, Gemini's review, `E002-gate-realism` and the locked architecture (`ARCHITECTURE.md`, `CONTEXT.md`) are done. The build (Phase B) is next.

| Next | Where |
| --- | --- |
| **1. Interim rework (optional, before 20:00 UTC):** the graded submission stands. A reworked bundle (world 1.0.2, all seven scenarios re-versioned) answers the grader's realism and sealed-half notes: change diffs, runbooks with sources and alerts, intent-only release notes, two-source milestones, same-path decoys (`scripts/simhours_rework_v2.py`). The user Checks it, and submits only if all seven are admitted | `dist/simhours/verge-operator-bundle.zip` |
| **2. Phase B (Core Kernel + Registries + Mock Week, $0 scripted):** Port Week 2 `ProductStore` + `ModelFactReader` + router policy into `delivery-challenge-iv/operator/`; build JSON schemas & registries (`owner`, `delivery-harness` + `repo-audit-service`, 5 `agents`, `OFFER.md`, `RULES.md`), 3-scope memory with forget, Policy Engine, kill switch (`var/STOP`), 30-prospect `market/`, and Factory v1 pilot stand-in | `planning/ARCHITECTURE.md`, `planning/CONTEXT.md` |
| **3. Phase C (Practice Market + Evals + Self-Improvement):** Once user adds OpenRouter key in `.env`, inspect Spec 91 `tools/list` in practice market, wire thin adapter, run `pass^3` evals + E002 gate + Dreaming/Proposer Harness-for-Model Co-Adaptation + 4 ablations | `planning/PLAN.md` |
| **4. Phase D (Graded Market Week + Submission Package):** Run Friday–Saturday graded market week; generate `RESULTS.md`, `FAILURES.md`, trace-backed `AUTONOMY.md`, `CLAIMS.md`, `memory/` via `scripts/make_records.py --check` | Brief "Final" |

## Waiting for the user

| What | Needed for |
| --- | --- |
| Submit the interim on Sim Hours | The interim grade (due tonight 20:00 UTC / 23:00 EAT) |
| OpenRouter API key in `.env` + `RUN_BUDGET_USD` cap (once Phase B runs cleanly at `$0` on scripted models) | Practice market (Spec 91), real ablations, Friday graded run |
| Let graders open `delivery-challenge-iii` (`cb7b5f8`) | Final repo evidence links for Product #1 |

## Completed today (23 December 2026)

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
| Experiments | 2 (`E001`, `E002`, both `$0` simulations) |
| Model money spent this week | $0 |
| Interim world & scenarios | 1 world (34 components), 7 of 7 scenarios admitted; submissions used are on the Sim Hours project page |
