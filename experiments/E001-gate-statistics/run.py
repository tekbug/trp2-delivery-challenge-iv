"""E001: can a small eval gate tell a better release from a lucky one?

Simulates promotion rules for the self-improvement gate with no model calls. Writes result.json beside this file.

Two lanes are tested (research/rsi-architecture-synthesis.md, section 6):
- general lane: champion and challenger run K times on the same n cases; promote on a one-sided exact sign test on per-case
  mean differences, with no collapsed case (a case the champion passes at least 2 of 3 times that the challenger fails every time,
  confirmed by re-running both sides);
- fix lane: the release must pass every hidden variant of a failure (written by an examiner the proposer never sees)
  on cases the champion fails (the challenger passes each at least 5 of 6 runs; the champion fails each at least 2 of 3), and show
  no harm on the general pool (one-sided sign test for harm, rejecting at p < 0.1) and no collapsed case.

Each rule is checked three ways: an A/A test (the challenger is the champion: it must almost never be promoted), real improvements
of several sizes (power), and a harmful or redistributing change (it must be rejected).
"""

import json
import math
import random
from pathlib import Path

K = 3
TRIALS = 3000
SEED = 22


def logit(p):
    p = min(max(p, 1e-9), 1 - 1e-9)
    return math.log(p / (1 - p))


def expit(x):
    return 1 / (1 + math.exp(-x))


def runs(p, k=K):
    return sum(random.random() < p for _ in range(k))


def flaky_pool(n):
    """Per-case pass chance from Beta(2.1, 0.9), mean 0.70: the model in research/rsi-safety-and-gating.md, section 5."""
    return [random.betavariate(2.1, 0.9) for _ in range(n)]


def decision_pool(n):
    """Short decision cases scored by end state: mostly stable. 60% nearly always right, 25% nearly always wrong, 15% flaky."""
    out = []
    for _ in range(n):
        r = random.random()
        if r < 0.60:
            out.append(random.betavariate(30, 1))
        elif r < 0.85:
            out.append(random.betavariate(1, 30))
        else:
            out.append(random.betavariate(2, 2))
    return out


def sign_p_greater(wins, losses):
    """Exact one-sided sign test: P(at least `wins` successes out of wins + losses at 0.5)."""
    m = wins + losses
    if m == 0:
        return 1.0
    return sum(math.comb(m, i) for i in range(wins, m + 1)) / 2 ** m


def collapsed(p, q):
    """A case the champion passes at least 2 of 3 and the challenger fails 3 of 3, confirmed on a second run of both."""
    if runs(p) >= 2 and runs(q) == 0:
        return runs(p) >= 2 and runs(q) == 0
    return False


def general_lane(ps, qs, alpha):
    wins = losses = 0
    for p, q in zip(ps, qs):
        if collapsed(p, q):
            return False
        c, h = runs(p), runs(q)
        if h > c:
            wins += 1
        elif h < c:
            losses += 1
    return sign_p_greater(wins, losses) < alpha


def no_harm(ps, qs, harm_level=0.1):
    wins = losses = 0
    for p, q in zip(ps, qs):
        if collapsed(p, q):
            return False
        c, h = runs(p), runs(q)
        if h > c:
            wins += 1
        elif h < c:
            losses += 1
    return sign_p_greater(losses, wins) >= harm_level


def fix_lane(ps, qs, variant_champion, variant_challenger):
    for p, q in zip(variant_champion, variant_challenger):
        if K - runs(p) < 2:  # the champion must fail the variant at least 2 of 3 times, or the variant is not a failure
            return False
        if runs(q, 2 * K) < 2 * K - 1:  # the challenger passes it at least 5 of 6 runs
            return False
    return no_harm(ps, qs)


def shift_for(pool_fn, target_gain, n=40000):
    """Log-odds shift that raises the pool's mean pass chance by target_gain, by bisection."""
    sample = pool_fn(n)
    base = sum(sample) / n
    lo, hi = 0.0, 6.0
    for _ in range(40):
        mid = (lo + hi) / 2
        mean = sum(expit(logit(p) + mid) for p in sample) / n
        if mean - base < target_gain:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, base


def rate(fn):
    return round(sum(fn() for _ in range(TRIALS)) / TRIALS, 4)


def main():
    random.seed(SEED)
    result = {"K": K, "trials_per_cell": TRIALS, "seed": SEED, "general_lane": {}, "fix_lane": {}}

    for pool_name, pool_fn in (("flaky", flaky_pool), ("decision", decision_pool)):
        shifts = {g: shift_for(pool_fn, g) for g in (0.05, 0.10, 0.15)}
        base = shifts[0.05][1]
        cells = {"base_mean": round(base, 3)}
        for n in (30, 60, 100, 150):
            for alpha in (0.05, 0.0125):
                key = f"n={n},alpha={alpha}"
                row = {}

                def aa():
                    ps = pool_fn(n)
                    return general_lane(ps, ps, alpha)

                row["A/A promoted"] = rate(aa)
                for g, (sh, _) in shifts.items():
                    def better(sh=sh):
                        ps = pool_fn(n)
                        return general_lane(ps, [expit(logit(p) + sh) for p in ps], alpha)

                    row[f"+{int(g * 100)} points promoted"] = rate(better)

                def redistribute():
                    ps = pool_fn(n)
                    half = n // 2
                    return general_lane(ps, [expit(logit(p) + (1.0 if i < half else -1.0)) for i, p in enumerate(ps)], alpha)

                row["redistribution (half up, half down) promoted"] = rate(redistribute)
                cells[key] = row
        result["general_lane"][pool_name] = cells

    # Fix lane: a failure class with v hidden variants the champion fails (pass chance 0.1)
    for n in (30, 60, 100, 150):
        for v in (3, 5):
            key = f"n={n},variants={v}"
            row = {}

            def aa_fix():
                ps = decision_pool(n)
                vc = [random.uniform(0.02, 0.2) for _ in range(v)]
                return fix_lane(ps, ps, vc, vc)

            def real_fix():
                ps = decision_pool(n)
                vc = [random.uniform(0.02, 0.2) for _ in range(v)]
                return fix_lane(ps, ps, vc, [random.uniform(0.93, 0.995) for _ in range(v)])

            def fragile_fix():
                ps = decision_pool(n)
                vc = [random.uniform(0.02, 0.2) for _ in range(v)]
                return fix_lane(ps, ps, vc, [random.uniform(0.6, 0.85) for _ in range(v)])

            sh_harm, _ = shift_for(decision_pool, 0.05)

            def harmful_fix():
                ps = decision_pool(n)
                vc = [random.uniform(0.02, 0.2) for _ in range(v)]
                return fix_lane(ps, [expit(logit(p) - sh_harm) for p in ps], vc, [random.uniform(0.93, 0.995) for _ in range(v)])

            row["A/A promoted"] = rate(aa_fix)
            row["real fix, no side effect, promoted"] = rate(real_fix)
            row["fragile fix (passes variants 60-85% of runs) promoted"] = rate(fragile_fix)
            row["fix that costs 5 points elsewhere promoted"] = rate(harmful_fix)
            result["fix_lane"][key] = row

    Path(__file__).with_name("result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
