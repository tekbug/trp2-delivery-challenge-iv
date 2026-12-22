"""Sensitivity: E001's harm test on its own flaky pool (Beta(2.1,0.9)), A/A, alpha 0.0125; and the fix-lane ratchet."""
import random, sys, math
sys.path.insert(0, "/Users/tekbug/Documents/codebase/trp/delivery-challenge-iv/experiments/E001-gate-statistics")
import run as e
random.seed(9)
TR = 4000
for n in (100, 150):
    r = sum(not e.no_harm(ps, ps, 0.0125) for ps in (e.flaky_pool(n) for _ in range(TR))) / TR
    print(f"flaky pool A/A, n={n}: harm found {r:.3f}")
def p5of6(p): return p**6 + 6*p**5*(1-p)
print("fix-lane ratchet: P(a release passes ALL V accumulated variants at >=5/6 runs)")
for p in (0.95, 0.9, 0.8):
    print(f"  per-run pass {p}: " + "  ".join(f"V={V}:{p5of6(p)**V:.2f}" for V in (5, 10, 20, 40)))
