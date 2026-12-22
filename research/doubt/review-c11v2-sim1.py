"""Check C11 v2's numbers against E001's model. Standard library only."""
import math, random, sys
sys.path.insert(0, "/Users/tekbug/Documents/codebase/trp/delivery-challenge-iv/experiments/E001-gate-statistics")
import run as e  # reuse E001's pools, runs(), sign test, collapsed()

random.seed(7)
TR = 4000

def harm_lane(ps, qs, alpha, collapse_mode):
    """ps = T (old), qs = R (live release). Condemn R if sign test for harm < alpha.
    collapse_mode: 'none' ignore collapse; 'veto' a collapsed case blocks condemnation (literal 'ordinary gate run');
    'condemn' a collapsed case (T >=2/3, R 0/3, confirmed) condemns R."""
    wins = losses = 0
    for p, q in zip(ps, qs):
        if collapse_mode != 'none' and e.collapsed(p, q):
            return collapse_mode == 'condemn'
        c, h = e.runs(p), e.runs(q)
        if h > c: wins += 1
        elif h < c: losses += 1
    return e.sign_p_greater(losses, wins) < alpha

def shift_down(pool_fn, drop, n=40000):
    sample = pool_fn(n); base = sum(sample)/n
    lo, hi = 0.0, 8.0
    for _ in range(40):
        mid = (lo+hi)/2
        mean = sum(e.expit(e.logit(p)-mid) for p in sample)/n
        if base-mean < drop: lo = mid
        else: hi = mid
    return (lo+hi)/2

def rate(fn): return sum(fn() for _ in range(TR))/TR

for n in (100, 150):
    print(f"--- decision pool, n={n}, alpha=0.0125, harm direction")
    for mode in ('none', 'veto', 'condemn'):
        aa = rate(lambda: (lambda ps: harm_lane(ps, ps, 0.0125, mode))(e.decision_pool(n)))
        out = [f"A/A false condemn={aa:.4f}"]
        for d in (0.05, 0.10):
            sh = shift_down(e.decision_pool, d)
            det = rate(lambda: (lambda ps: harm_lane(ps, [e.expit(e.logit(p)-sh) for p in ps], 0.0125, mode))(e.decision_pool(n)))
            out.append(f"-{int(d*100)}pt detect={det:.4f}")
        print(f"collapse={mode:8s}", "  ".join(out))

print("--- exact one-sided sign test: smallest unanimous m with p < 0.0125")
for m in range(1, 12):
    for w in range(m, -1, -1):
        pass
    print(m, "all-against p=", round(0.5**m, 5), " best split passing:",
          [(w, m-w) for w in range(m, -1, -1) if e.sign_p_greater(w, m-w) < 0.0125][-1:] )
