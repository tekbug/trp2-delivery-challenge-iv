# Tracker: where we are, and what comes next

**Start here in a new session.** Last updated Friday 25 December 2026, ~19:00 EAT (16:00 UTC). Update it at the end of every session.
[PLAN.md](PLAN.md) has the whole week. This page has only the state.

**On GitHub (25 Dec):** `https://github.com/tekbug/trp2-delivery-challenge-iv`, public like Week 2's, with `main`, `learning` and the tags. Before the first push, history was rewritten to drop `scripts/simhours_rework_v2.py` (it carries the interim scenarios' sealed half: answer keys, oracle, decoys); the file stays on disk, ignored. **The tag `graded-run-serving` is now `ab5c035`** (was `94d082d`; same code less that file). **Serving moved to `graded-run-serving-v2`** (25 Dec, the user's word: ship the learning with the run): `main` is now `learning`, Part B steps 1 to 3 included; the old tag stays where it was. Backup of every ref before the rewrite: `var/backup/all-refs-before-publish-20261225T053556Z.bundle`.

**In one line:** the market week is open (the user's word, 25 Dec). Practice runs 2 and 3 were graded on no answer: the world stored every deliver answer that carried our `usage` field as `output: null` (F95, D40). On tag `graded-run-serving-v5`, practice run 4 kept all eight answers, the CRM refused none of our writes (F97) and webhooks took virtual time (F96); its debrief's one case miss was the owner's person asked after the brief phase, by about 9 s (F99, D42). That is fixed on `learning`, mock first: the asks start beside the page reads. Scripted 32 of 32, live 32 of 32 at $0.02234 (E013), 49 tests. Open: the safety check's ROI part (F98). Next: tag `graded-run-serving-v6`, practice run 5 to see the ask land inside the brief, then the graded run on the user's word.

| Next | Where |
| --- | --- |
| **1. Practice run 5:** on `main` at tag `graded-run-serving-v6`, served as before (`RUN_BUDGET_USD=0.30 IMPROVE_PER_DAY=0`). Check in `run_atif` that every answer is kept and in the debrief that the brief phase has no miss (F99) | FAILURES F98, F99 |
| **2. The graded run, only on the user's word:** the final assignment, best of 6, due Sat 26 Dec 20:00 UTC; `RUN_BUDGET_USD=0.80 IMPROVE_PER_DAY=0`; no commits to `main` and no restart while it runs (F42) | Brief "Final" |
| **3. What practice run 5 shows goes into the mock first**, then the fix, on `learning`. Known: F98 (safety's ROI part, left on purpose), F85 (repeat questions to the owner's people) | `twin/`, `kernel/market.py` |
| **4. After the run:** reports by script; one improvement cycle, $0.20 | Brief "Final" |

Money: $2.09 on the account before Part A (DESIGN U19); Part A spent $0.01501 on two live mock weeks; Part B step 2 spent $0.01494 (E009); then three live mock weeks on the branch $0.02358, the reader rerun $0.006332 and one cycle $0.112942 (E010). Then E011 at $0, a k=3 cycle $0.183463 (E012) and E007 on v3 $0.009439. Then commitments: three live mock weeks $0.02741 and E009's promise part $0.001675. The account read $1.7051 at 11:03 EAT (`E009-final-text-reader/result-20261225T080351Z.json`). Then step 3: three live mock weeks $0.01817, $0.0117 and $0.0172, `tainted_note` $0.003677, all 136 cases $0.060811 ($0.111558 together, so about $1.59 left). Plan: serving $0.80, one cycle after the run $0.20, Part B $0.90 (about $0.408 left), slack $0.19. Then 25 Dec: practice run 1 under $0.001 (`traces/operator-steps.jsonl` in the serving checkout) and two live market weeks $0.02915 (E013), so about $1.56 left. Then practice run 2 $0.003984 (`traces/practice-run-2-steps-20261225.jsonl`) and three live market weeks $0.04612 (E013), so about $1.51 left. Then practice run 3 $0.005069 (`traces/practice-run-3-steps-20261225.jsonl`) and one live market week $0.01361 (E013), so about $1.49 left. Then practice run 4 $0.005245 (`traces/practice-run-4-steps-20261225.jsonl`) and one live market week $0.02234 (E013), so about $1.46 left. Improvement spend on file: $0.477176 of $2.00 (`var/improve-spend.json` in this checkout).

## Waiting for the user

| What | Needed for |
| --- | --- |
| An operator practice scenario, if the course opens one before Friday (`my_agent_scenarios` lists none on 24 Dec) | Seeing the world's tool names before the graded run (F34) |
| Which contact rule the owner means: the written one (no reply inside 72 h unless they wrote since) or the code's (the window limits first touches and follow-ups only). Conversation v2 replies inside the window 21 of 24 times where v1 waited (E007, D27); v3 on the learning branch 24 of 24 (E012, D34) | Replies to owner decisions; the rule's cases on both sides; RULES.md to ten rules (F49) |
| More OpenRouter credit if the week needs it: $2.75 before E003, $0.34 spent since; serving is capped at $2 a run (`RUN_BUDGET_USD=2` in `.env`), improvement at $10 for the week | The graded run and the improvement cycles |
| Let graders open `delivery-challenge-iii` (`cb7b5f8`) | Final repo evidence links for Product #1 |

## Part B on branch `learning` (worktree `var/learning`, 25 December 2026)

- **Step 1 done:** outcomes kept as changes of state, credited to the work before them, forecasts scored, a daily record per agent (`kernel/learning.py`, DESIGN U20, D29); $0. The owner's no teaches agents to stop asking (the user's decision): agents see `owner_answers`, and asking again is a repeated mistake.
- **Step 2 done:** twelve numbered rules with owner, scope, source, fallback and the code that enforces each (`registries/owner.yaml`, a test checks the code exists); the price rule, written by the kernel only for a key account or frequent customer whose price rose (RULE-09, DESIGN U21); orders keyed by item; a reader of the final text whose findings code judges (DESIGN U22). E009 live, $0.0149: the reader 34 of 34 right where code alone caught 0 of 10 bad messages (D31); the owner reader 4 of 4 (F61 handled); the agent asks for the history line in only 2 of 16 runs where it should (F62, D30). 37 tests.
- **25 Dec, before and in E010:** three live mock weeks on the branch passed 18, 20 and 22 of 22; the misses were forms our cases never had (D32): a recipient written as a name or as name plus address (F63), an empty history field counted as a mistake (F64), a positive scope line refused by the reader (F65), and the pilot yes turned into a stale-quote ask, now backed by the kernel (F60). Then one cycle on conversation (`--agent`, new): refused at the futility check, nothing promoted (E010, D33). A change to read the target family first was built, measured at $0 (E011, after a fresh reviewer broke the first simulation) and taken back out; refused versions are now kept (F66, U23). Then a k=3 cycle promoted conversation v3 on the branch: `history_rose` 3 of 24 → 24 of 24, all 121 cases 0.9063 → 0.9972, mock week 22 of 22 (E012); F62 handled there. 39 tests.
- **25 Dec, after E012:** checking three interview answers against the code found three gaps, fixed on the branch: nothing pinned that a sending agent sees only its prospect (F67, now a test); promises were never written, so `commitment_due` was always false (F68, D35, DESIGN U24: a booked call and a promise the reader quotes become commitments, closed when kept or, for a call, held); a cut context kept the oldest ledger rows (F69). The test found the tick skipped booked prospects (F70); the first live week counted a confirmed call as a promise (F71). Live: 22 of 22 three times, the last with 4 written, 1 kept, 1 held. 42 tests. `main` has none of this.
- **Step 3 done (25 Dec, DESIGN U25):** taint follows content, hand-off notes, the notebook (code its one curator), the playbook dreamt daily with outcome credit, one context builder; the gate's `tainted_note` family (136 cases). A fresh review found 11 problems before commit and one under it on `main` (F72 to F79, D36), all fixed. Scripted week 26 of 26; live 22 of 22 three times; the live release on all 136 cases with the new prompt 96% of 272 runs, 0 hard (E005). 47 tests. **Merged into `main`** and tagged `graded-run-serving-v2`.
- **Next: steps 4 to 6** of the proposal, after the graded run. F62 waits for the user's choice of how to teach it (below).

## Completed (25 December 2026, Part A)

- **A1** one store per run (F55); **A2** the owner's yes to an old quote carries product, item and price (F56); **A3** opt-outs recorded by plain words when no model can be called (F57); **A4** the owner withdraws or replaces own rules by id, coded rules stay (F58); **A5** prices caught as $, USD or dollars, and the send-time check reads what is sent (F59); **A6** improvement cycles off unless `IMPROVE_PER_DAY=1`, the start logs wallet and agent versions; **A7** serving frozen at a tag.
- Live mock weeks on Part A: 21/22 and 18/22, $0.01501 together (E004 again in `experiments/README.md`); the owner reader's new fields worked live; F60 open.
- Waiting on the user: the word that the graded run is open; optional Gemini review of `research/learning-multi-agent-proposal.md`.

## Completed today (24 December 2026)

- **Phase B, the thin path (`kernel/`, `registries/`, `schemas/`, `twin/`, 13 tests):** Week 2's outbox, runtime, world client, reader helpers, relay and signature ported (`kernel/base/ORIGIN.md`); registries with JSON Schemas, `OFFER.md` and `RULES.md` written from them; policy engine; Luna client with one capped wallet; world adapter that reads `tools/list`; the operator with code orchestration (lead on ticks, specialists by delegation, conversation on replies); the five contract tools over MCP.
- **Three gaps closed before the graded week (25 Dec, U18):** the loop keeps no names or addresses (F51); a promotion also needs the live mock week to pass (F52; live check 22 of 22, $0.007459); an event keeps the registry it started with (F50). E007 found the loop taught the agent to reply inside the written contact window (D27).
- **The improvement loop (25 Dec, U17):** 104 eval cases (`E005`, live release 66%, no breach), the E002 gate, dreaming, proposer, Helium's hidden variants, one cycle per simulated day. First cycle `E006`: conversation v2 promoted, $0.181; mock week 22/22 on it. Discoveries D24 to D26, failures F43 to F46.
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
| Tests | 37 on `learning`, 29 on `main` (was 20: `tests/test_kernel.py`, `tests/test_improve.py`, 2 s; the scripted mock week with 23 checks, the gate, one cycle at $0, the per-day trigger, names, the mock-week check, a version per event) |
| Experiments | 8 (`E009` final-text reader and price rule `$0.0149`; `E001`, `E002` `$0` simulations; `E003` bake-off `$0.29`; `E004` mock week `$0.034`, and `$0.00756` on conversation v2; `E005` eval cases `$0.086`; `E006` first cycle `$0.181`; `E007` replies inside the window `$0.016`) |
| Model money spent this week | OpenRouter counts $0.656803 on this key (`/api/v1/key`, 25 Dec 00:58 EAT); our files record $0.639335 (E003 $0.29596, Helium check $0.01168, E004 $0.03386 and $0.00756, E005 $0.085962, probes $0.00038, E006 $0.180771, E007 $0.015857, mock-week check $0.007459); the $0.017468 between them is E007's crashed first attempt (F48). **The account has $2.09 left for everything** (DESIGN U19): $0.90 kept for the graded run, the rest for building and testing |
| Interim world & scenarios | 1 world (34 components), 7 of 7 scenarios admitted; submissions used are on the Sim Hours project page |
