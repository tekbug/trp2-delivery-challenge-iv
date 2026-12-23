"""E002: gate realism — how do promotion rules behave under realistic heterogeneous edits?

Built after the Gemini cross-model review (research/gemini-review/ANSWER.md) found two flaws in E001:
1. E001's collapsed() drew fresh independent runs instead of checking the same (c, h) draws used by the sign test.
2. E001 modeled "+10pp gain" as a uniform positive log-odds shift on all cases (zero regressions anywhere).

Compares four rules at n=100, K=3, alpha=0.0125 with zero model calls:
- e001_coupled: exact one-sided sign test + coupled soft-case collapsed() veto
- ons_evalue: Online Newton Step betting e-process (Waudby-Smith & Ramdas 2024) with futility stopping
- paired_perm: magnitude-aware one-sided sign-flip paired permutation test (no soft-case collapse veto;
  zero-tolerance veto reserved strictly for hard safety/policy rules)
- paired_perm_futility: paired_perm with a single futility checkpoint at n=30 (reject early if mean_diff <= 0)

Writes result.json beside this script.
"""

import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "E001-gate-statistics"))
import run as e001  # noqa: E402

K = 3
N = 100
ALPHA = 0.0125
TRIALS = 2000
NPERM = 400
SEED = 23


def realistic_gain(n=N):
    """Realistic +10pp net edit: fixes ~14% of failing cases (+0.85), regresses ~3.6% of passing cases (-0.65)."""
    ps = e001.decision_pool(n)
    qs = list(ps)
    for i, p in enumerate(ps):
        r = random.random()
        if p < 0.20 and r < 0.55:
            qs[i] = min(0.98, p + 0.85)
        elif p > 0.80 and r < 0.06:
            qs[i] = max(0.05, p - 0.65)
    return ps, qs


def harmful_edit(n=N):
    """Harmful -5pp net edit: regresses ~7% of passing cases."""
    ps = e001.decision_pool(n)
    qs = list(ps)
    for i, p in enumerate(ps):
        if p > 0.80 and random.random() < 0.12:
            qs[i] = max(0.05, p - 0.70)
    return ps, qs


def rule_e001_coupled(ps, qs, alpha=ALPHA, k=K):
    wins = losses = 0
    for p, q in zip(ps, qs):
        c, h = e001.runs(p, k), e001.runs(q, k)
        if c >= 2 and h == 0:
            if e001.runs(p, k) >= 2 and e001.runs(q, k) == 0:
                return False, len(ps)
        if h > c:
            wins += 1
        elif h < c:
            losses += 1
    return e001.sign_p_greater(wins, losses) < alpha, len(ps)


def rule_ons_evalue(ps, qs, alpha=ALPHA, k=K, futility_e=0.25, min_nonzero=6):
    wealth = 1.0
    lam = 0.0
    acc = 1.0
    thresh = 1.0 / alpha
    nz = 0
    for idx, (p, q) in enumerate(zip(ps, qs), 1):
        c, h = e001.runs(p, k), e001.runs(q, k)
        d = (h - c) / k
        if d != 0:
            nz += 1
            wealth *= 1.0 + lam * d
            g = d / (1.0 + lam * d)
            acc += g * g
            lam = max(0.0, min(0.95, lam + (2.0 / (2.0 - math.log(3.0))) * g / acc))
        if wealth >= thresh:
            return True, idx
        if nz >= min_nonzero and wealth <= futility_e:
            return False, idx
    return False, len(ps)


def _perm_accept(diffs, alpha=ALPHA, nperm=NPERM):
    nz = [d for d in diffs if d != 0]
    if not nz:
        return False
    obs = sum(nz)
    if obs <= 0:
        return False
    ge = sum(1 for _ in range(nperm) if sum(d if random.random() < 0.5 else -d for d in nz) >= obs)
    return (ge + 1) / (nperm + 1) <= alpha


def rule_paired_perm(ps, qs, alpha=ALPHA, k=K):
    diffs = [(e001.runs(q, k) - e001.runs(p, k)) / k for p, q in zip(ps, qs)]
    return _perm_accept(diffs, alpha), len(ps)


def rule_paired_perm_futility(ps, qs, alpha=ALPHA, k=K, checkpoint=30):
    diffs = []
    for idx, (p, q) in enumerate(zip(ps, qs), 1):
        diffs.append((e001.runs(q, k) - e001.runs(p, k)) / k)
        if idx == checkpoint and sum(diffs) <= 0:
            return False, checkpoint
    return _perm_accept(diffs, alpha), len(ps)


def main():
    random.seed(SEED)
    sh10, base = e001.shift_for(e001.decision_pool, 0.10)

    scenarios = {
        "A/A (no change)": lambda: (ps := e001.decision_pool(N), ps),
        "uniform +10pp (E001 assumption)": lambda: (
            ps := e001.decision_pool(N),
            [e001.expit(e001.logit(p) + sh10) for p in ps],
        ),
        "realistic +10pp (14% fixed, 3.6% regressed)": lambda: realistic_gain(N),
        "harmful -5pp": lambda: harmful_edit(N),
    }

    rules = {
        "e001_coupled": rule_e001_coupled,
        "ons_evalue": rule_ons_evalue,
        "paired_perm": rule_paired_perm,
        "paired_perm_futility_30": rule_paired_perm_futility,
    }

    # Measure empirical mean gain of realistic_gain and harmful_edit
    real_gains = []
    harm_gains = []
    for _ in range(1000):
        ps, qs = realistic_gain(N)
        real_gains.append(sum(qs) / N - sum(ps) / N)
        ps2, qs2 = harmful_edit(N)
        harm_gains.append(sum(qs2) / N - sum(ps2) / N)

    out = {
        "K": K,
        "n": N,
        "alpha": ALPHA,
        "trials_per_cell": TRIALS,
        "seed": SEED,
        "base_mean": round(base, 3),
        "realistic_mean_gain": round(sum(real_gains) / len(real_gains), 3),
        "harmful_mean_gain": round(sum(harm_gains) / len(harm_gains), 3),
        "rules": {},
    }

    for rname, rfn in rules.items():
        rows = {}
        for sname, sgen in scenarios.items():
            prom = 0
            cases = 0
            for _ in range(TRIALS):
                ps, qs = sgen()
                ok, used = rfn(ps, qs)
                prom += int(ok)
                cases += used
            rows[sname] = {
                "promoted": round(prom / TRIALS, 4),
                "mean_cases_used": round(cases / TRIALS, 1),
            }
        out["rules"][rname] = rows

    Path(__file__).with_name("result.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
