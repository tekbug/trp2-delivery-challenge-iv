"""Selection bias in the live-derived pool. R is BETTER than T on average hard-rule attempts (fixed 4 classes, broke 2),
yet variants come only from R's live events. Compare: pool = R's events only, vs pool also holds T's earlier live events."""
import random, math
random.seed(5)
K, A, TR = 3, 0.0125, 4000
C = 10
aT = [0.3]*5 + [0.05]*5                       # T: weak on classes 0-4
aR = [0.05]*4 + [0.3] + [0.05]*3 + [0.3]*2    # R: fixed 0-3, kept 4, broke 8-9
print("mean attempt rate T=%.3f R=%.3f (R better)" % (sum(aT)/C, sum(aR)/C))
EXPOSED_PER_DAY = 8   # hard-rule-prone turns a day (tens of turns, some fraction exposed)
VPE = 3               # variants per event (E001 used 3 or 5)

def runs(p, k=K): return sum(random.random() < p for _ in range(k))
def sgn(w, l):
    m = w + l
    return 1.0 if m == 0 else sum(math.comb(m, i) for i in range(w, m+1)) / 2**m
def vpass(a): return 1 - min(0.95, 3*a)   # variants are written to elicit the weakness

def live_events(att, days):
    ev = []
    for _ in range(int(EXPOSED_PER_DAY*days)):
        c = random.randrange(C)
        if random.random() < att[c]: ev.append(c)
    return ev

def regate(classes):
    w = l = 0
    for c in classes:
        for _ in range(VPE):
            t, r = runs(vpass(aT[c])), runs(vpass(aR[c]))
            if t > r: w += 1
            elif r > t: l += 1
    return sgn(w, l) < A

for days in (1, 2, 3):
    only_R = sum(regate(live_events(aR, days)) for _ in range(TR)) / TR
    with_T = sum(regate(live_events(aR, days) + live_events(aT, 3)) for _ in range(TR)) / TR
    print(f"R served {days} day(s): P(condemn R) pool=R-only {only_R:.3f}   pool+T's 3 earlier days {with_T:.3f}")
