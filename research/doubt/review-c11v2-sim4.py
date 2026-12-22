"""E001's own harm test (no_harm: collapse counts as harm) at alpha 0.0125, A/A; then how false condemnations add up."""
import random, sys
sys.path.insert(0, "/Users/tekbug/Documents/codebase/trp/delivery-challenge-iv/experiments/E001-gate-statistics")
import run as e
random.seed(3)
TR = 6000
for n in (100, 150):
    for lvl in (0.1, 0.0125):
        r = sum(not e.no_harm(ps, ps, lvl) for ps in (e.decision_pool(n) for _ in range(TR))) / TR
        print(f"E001 no_harm, A/A, n={n}, harm level {lvl}: 'harm found' rate {r:.4f}")
print()
print("P(at least one false condemnation) = 1-(1-p)^N")
for p, label in ((0.0077, "artifact's figure"), (0.025, "two lanes at alpha"), (0.05, "collapse=harm, n=100"), (0.072, "collapse=harm, n=150")):
    print(f"  p={p:<6} ({label}): " + "  ".join(f"N={N}:{1-(1-p)**N:.2f}" for N in (5, 8, 15, 28, 56)))
