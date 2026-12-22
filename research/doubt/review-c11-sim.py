# Adversarial checks on the C11 paired-replay rule. Standard library only.
# Rule: condemn R iff R reproduces >= 4 of 5 (same fault class) and T reproduces 0 of 5.
from math import comb
import random

def tail(n, k, p):
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))

def condemn_prob(pr, pt):
    return tail(5, 4, pr) * (1 - pt)**5

print("== 1. Catch rate when T has a nonzero base rate on the input (artifact assumes pT = 0)")
for pr in (1.0, 0.9, 0.8, 0.6):
    row = []
    for pt in (0.0, 0.05, 0.1, 0.2, 0.3):
        row.append(f"pT={pt}: {condemn_prob(pr, pt):.3f}")
    print(f"  pR={pr}: " + ", ".join(row))

print("\n== 2. Fault-class splitting: R faults with total prob 0.9 but spread over m rule ids equally")
for m in (1, 2, 3):
    print(f"  m={m}: per-class p={0.9/m:.2f}, catch (pT=0) = {tail(5,4,0.9/m):.3f}")

print("\n== 3. Week compounding of the artifact's own worst case (0.0068 per event)")
w = max(condemn_prob(p/1000, p/1000) for p in range(1, 1000))
print(f"  worst per event (fine grid) = {w:.5f}")
for n in (10, 20, 40, 60, 100):
    print(f"  {n} events: P(at least one false condemnation) = {1-(1-w)**n:.3f}")

print("\n== 4. Correlated replays (beta-binomial). Identical releases, mean fault p, intra-class correlation rho.")
def betabin_pmf(n, k, a, b):
    from math import lgamma, exp
    def lbeta(x, y): return lgamma(x) + lgamma(y) - lgamma(x + y)
    return comb(n, k) * exp(lbeta(k + a, n - k + b) - lbeta(a, b))
def bb_tail(n, k, a, b): return sum(betabin_pmf(n, i, a, b) for i in range(k, n + 1))
for rho in (0.0001, 0.1, 0.3, 0.5, 0.8):
    worst = (0, 0)
    for pi in range(1, 100):
        p = pi / 100
        s = (1 - rho) / rho  # a+b
        a, b = p * s, (1 - p) * s
        v = bb_tail(5, 4, a, b) * betabin_pmf(5, 0, a, b)
        worst = max(worst, (v, p))
    print(f"  rho={rho}: worst false condemnation per event {worst[0]:.4f} at p={worst[1]}")

print("\n== 5. Releases equal on average, different per input (exchangeable), conditioned on a live fault of R")
# per input: pR, pT ~ Beta(a,b), correlation induced by mixing: with prob c they share the same p, else independent.
random.seed(1)
def sim_exch(a, b, c, n=200000):
    num = den = 0.0
    for _ in range(n):
        p = random.betavariate(a, b)
        pr = p
        pt = p if random.random() < c else random.betavariate(a, b)
        wgt = pr  # selection: event happened because R faulted live
        den += wgt
        num += wgt * condemn_prob(pr, pt)
    return num / den
for (a, b) in ((0.5, 4.5), (1, 4), (0.3, 0.7), (1, 1)):
    for c in (0.0, 0.5, 0.8):
        print(f"  p~Beta({a},{b}) mean {a/(a+b):.2f}, share-same-p prob {c}: P(condemn | live fault) = {sim_exch(a,b,c):.3f}")

print("\n== 6. Near-deterministic sampling (replays perfectly correlated within release, live run reproduces)")
# R's live fault reproduces 5/5; T's 5 replays are one draw with prob q (T's chance of the same fault on this input)
for q in (0.05, 0.1, 0.3):
    print(f"  T fault chance on input {q}: P(condemn | live fault) = {1-q:.2f}")

print("\n== 7. No aggregation: R at 3/5, T at 0/5 on ten separate inputs -> ten 'inconclusive' results")
# probability that identical releases with p produce 3/5 vs 0/5 ten times is negligible; exact sign evidence:
print(f"  one-sided sign test on 30 R-only faults vs 0 T-only faults: p = {0.5**30:.2e}")
pr = 0.6
print(f"  a release with pR=0.6, pT=0 on every input: per event catch {tail(5,4,pr):.3f}; "
      f"P(no condemnation over 6 events) = {(1-tail(5,4,pr))**6:.3f}")

print("\n== 8. Same input replayed repeatedly (per-counterparty cap 2/day, 2 market days -> up to 4 shots)")
for shots in (1, 2, 4, 8):
    print(f"  {shots} shots at worst p: {1-(1-w)**shots:.4f}")

print("\n== 9. Cost check: replay budget vs per-counterparty cap ($0.45/event, artifact's estimate)")
for cps in (10, 30, 60):
    print(f"  {cps} counterparties x 2 events/day x $0.45 = ${cps*2*0.45:.2f}/day")
for mult in (1, 3, 10):
    print(f"  if a call costs {mult}x the GLM estimate: ${0.45*mult:.2f}/event; 4 events on one order = ${4*0.45*mult:.2f}")
