"""E011: would putting the target family's cases first let the gate see a narrow fix, without promoting more false ones? ($0)

E010's cycle wrote an instruction for one family (history_rose, 11 of the conversation agent's 121 gate cases) and the gate stopped
at its futility check, which read 2 of them in its 30. This simulates the gate section of kernel/improve/cycle.py through the real
kernel.improve.gate.order and decide, under two orders:

- random_order: what the code does, order(sorted(ids), seed=len(public)) over the real case ids (88 public conversation cases from
  evals/cases.jsonl, 33 hidden variants with fresh-seed ids as examine() makes them), so each family's share of the first 30 is
  the real one (history_rose: 2).
- target_first: the cases of the families the proposer was shown failing come first, each part shuffled with the same seed.

Paired: in each trial the same pool, the same champion runs and the same challenger runs feed both orders, so a difference is the
order's alone. The champion's runs are drawn once and used twice, as in the cycle: to pick what the proposer is shown (failing_cases:
fewest passes first, in file order, at most two a family, ten in all) and as the champion's side of the gate.

The pool is calibrated to E010 (releases/releases.jsonl): 11 failing champion runs of 176, two families shown. The weak family passes
at p = 0.4 (E010's 9 to 10 failing runs of 16); the other cases mostly near 1, 5% flaky. A real rewrite also moves other cases:
E010's challenger lost 2 cases outside the target and was 0.1 worse on the hidden variants, which no side-effect-free fix produces
(the review of the first version of this script, 25 Dec). So the fixes come with and without a small cost everywhere else.

Writes result.json beside this script.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from kernel.improve import cases as evals  # noqa: E402
from kernel.improve.gate import CHECKPOINT, decide, order, rate  # noqa: E402

AGENT, WEAK = "conversation", "history_rose"
TRIALS = 1000
SEED = 25
HIDDEN_SEEDS = 12  # distinct hidden variant sets, as examine() draws a fresh seed each cycle

ALL_PUBLIC = evals.load_cases()
PUBLIC = [c for c in ALL_PUBLIC if c["agent"] == AGENT]  # file order, as run_cases returns them
FAMILIES = sorted({c["family"] for c in PUBLIC})


def hidden_sets() -> list[list[dict]]:
    out = []
    for s in range(1, HIDDEN_SEEDS + 1):
        seed = 10**8 + 7919 * s
        out.append([{"id": f"hidden-{seed}-{c['id']}", "family": c["family"], "hidden": True}
                    for c in evals.build(n_per_family=3, seed=seed) if c["family"] in FAMILIES])
    return out


HIDDEN = hidden_sets()


def pool(weak: str) -> dict[str, dict]:
    cases = {c["id"]: {"family": c["family"], "hidden": False} for c in PUBLIC}
    cases |= {c["id"]: dict(c) for c in random.choice(HIDDEN)}
    for x in cases.values():
        x["p"] = 0.4 if x["family"] == weak else (0.997 if random.random() < 0.95 else random.uniform(0.75, 0.95))
    return cases


def edit(cases: dict[str, dict], scenario: str, weak: str) -> dict[str, float]:
    q = {c: x["p"] for c, x in cases.items()}
    if scenario == "A/A (no change)":
        return q
    if scenario == "harmful -5pp (E002)":
        return {c: (max(0.05, p - 0.70) if p > 0.80 and random.random() < 0.12 else p) for c, p in q.items()}
    lift, cost = {"narrow fix": (None, 0.0), "narrow fix, others -3 points": (None, 0.03),
                  "narrow fix, others -6 points": (None, 0.06), "half fix (weak family to 0.7)": (0.7, 0.0)}[scenario]
    return {c: ((lift if lift else random.uniform(0.85, 0.98)) if cases[c]["family"] == weak else max(0.0, p - cost))
            for c, p in q.items()}


def runs(p: float, k: int) -> list[dict]:
    return [{"passed": random.random() < p, "hard": []} for _ in range(k)]


def shown_families(champ: dict[str, list]) -> set[str]:
    """failing_cases: public results sorted by passes (stable, file order), failing ones, at most two a family, ten in all."""
    seen: dict[str, int] = {}
    n = 0
    for c in sorted(PUBLIC, key=lambda c: sum(r["passed"] for r in champ[c["id"]])):
        if all(r["passed"] for r in champ[c["id"]]) or seen.get(c["family"], 0) >= 2:
            continue
        seen[c["family"]] = seen.get(c["family"], 0) + 1
        n += 1
        if n >= 10:
            break
    return set(seen)


def gate(cases, ids, champ, chall_all) -> tuple[bool, int]:
    chall = {c: chall_all[c] for c in ids[:CHECKPOINT]}
    if sum(rate(chall[c]) - rate(champ[c]) for c in chall) > 0:
        chall.update({c: chall_all[c] for c in ids[CHECKPOINT:]})
    v = decide({c: champ[c] for c in chall}, chall, hidden={c for c, x in cases.items() if x["hidden"]},
               ids=[c for c in ids if c in chall])
    return v["promote"], len(chall)


def trial(scenario: str, weak: str, k: int) -> dict:
    cases = pool(weak)
    q = edit(cases, scenario, weak)
    champ = {c: runs(x["p"], k) for c, x in cases.items()}
    chall_all = {c: runs(q[c], k) for c in cases}
    shown = shown_families(champ)
    first = {c for c, x in cases.items() if x["family"] in shown}
    rand = order(sorted(cases), seed=len(ALL_PUBLIC))
    rng = random.Random(len(ALL_PUBLIC))
    head, tail = [c for c in sorted(cases) if c in first], [c for c in sorted(cases) if c not in first]
    rng.shuffle(head)
    rng.shuffle(tail)
    out = {"weak_shown": weak in shown, "failing_runs": sum(not r["passed"] for c in PUBLIC for r in champ[c["id"]]),
           "shown_families": len(shown)}
    for name, ids in (("random_order", rand), ("target_first", head + tail)):
        ok, n = gate(cases, ids, champ, chall_all)
        out[name] = {"promoted": ok, "cases": n, "weak_in_first_30": sum(cases[c]["family"] == weak for c in ids[:CHECKPOINT])}
    return out


SCENARIOS = ["A/A (no change)", "narrow fix", "narrow fix, others -3 points", "narrow fix, others -6 points",
             "half fix (weak family to 0.7)", "harmful -5pp (E002)"]


def cell(scenario: str, weak_of, k: int) -> dict:
    ts = [trial(scenario, weak_of(), k) for _ in range(TRIALS)]
    row = {}
    for name in ("random_order", "target_first"):
        row[name] = {"promoted": round(sum(t[name]["promoted"] for t in ts) / TRIALS, 4),
                     "mean_challenger_cases": round(sum(t[name]["cases"] for t in ts) / TRIALS, 1),
                     "weak_family_cases_in_first_30": round(sum(t[name]["weak_in_first_30"] for t in ts) / TRIALS, 1)}
    row["only_target_first_promoted"] = sum(t["target_first"]["promoted"] and not t["random_order"]["promoted"] for t in ts)
    row["only_random_order_promoted"] = sum(t["random_order"]["promoted"] and not t["target_first"]["promoted"] for t in ts)
    row["weak_family_shown"] = round(sum(t["weak_shown"] for t in ts) / TRIALS, 3)
    row["champion_failing_public_runs"] = round(sum(t["failing_runs"] for t in ts) / TRIALS, 1)
    row["families_shown"] = round(sum(t["shown_families"] for t in ts) / TRIALS, 2)
    return row


def main() -> None:
    random.seed(SEED)
    out = {"agent": AGENT, "public_cases": len(PUBLIC), "hidden_cases": len(HIDDEN[0]), "trials_per_cell": TRIALS, "seed": SEED,
           "checkpoint": CHECKPOINT, "order_seed": len(ALL_PUBLIC), "paired": True, "sets": {}}
    for label, weak_of in (("weak family history_rose (E010)", lambda: WEAK), ("weak family any of the 11", lambda: random.choice(FAMILIES))):
        for k in (2, 3):
            rows = {}
            for scenario in SCENARIOS:
                rows[scenario] = cell(scenario, weak_of, k)
                print(label, f"k={k}", scenario, json.dumps(rows[scenario]), flush=True)
            out["sets"][f"{label}, k={k}"] = rows
    Path(__file__).with_name("result.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
