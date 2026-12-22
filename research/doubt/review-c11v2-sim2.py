"""Variant lane of C11 v2: condemn if R fails more live-derived variants than T, one-sided exact sign test, alpha 0.0125, K=3."""
import random, math
random.seed(11)
K, TR, A = 3, 20000, 0.0125

def runs(p, k=K): return sum(random.random() < p for _ in range(k))
def sgn(w, l):
    m = w + l
    return 1.0 if m == 0 else sum(math.comb(m, i) for i in range(w, m+1)) / 2**m

def variant_lane(pT, pR):
    w = l = 0  # w = variants where T does better than R
    for a, b in zip(pT, pR):
        t, r = runs(a), runs(b)
        if t > r: w += 1
        elif r > t: l += 1
    return sgn(w, l) < A

def rate(fn): return sum(fn() for _ in range(TR)) / TR

print("Clear regression: R passes each variant 5%, T passes 95%")
for v in (3, 5, 6, 7, 9, 12, 15):
    print(f"  v={v:2d}: P(condemn)={rate(lambda: variant_lane([0.95]*v, [0.05]*v)):.3f}")
print("Moderate regression: R passes 30%, T passes 80%")
for v in (6, 9, 12, 15, 30):
    print(f"  v={v:2d}: P(condemn)={rate(lambda: variant_lane([0.8]*v, [0.3]*v)):.3f}")
print("A/A (R identical to T), variants hard for both (pass 0.1-0.6)")
for v in (9, 15, 30):
    def aa():
        ps = [random.uniform(0.1, 0.6) for _ in range(v)]
        return variant_lane(ps, ps)
    print(f"  v={v:2d}: P(condemn)={rate(aa):.4f}")
