"""No-cost checks for review of C12 (no refusal board). Standard library only."""
from math import comb
import random

random.seed(12)


def binom_tail_ge(n, p, k):
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


print("1. False failure signature: P(>=3 distinct counterparties see an ordinary refusal)")
print("   (natural contention: slot taken, stale read after an approval wait; no hidden rule)")
for n in (10, 20, 30):
    row = []
    for p in (0.05, 0.10, 0.20):
        row.append(f"p={p:.2f}: {binom_tail_ge(n, p, 3):.3f}")
    print(f"   n={n:2d} counterparties  " + "  ".join(row))

print()
print("2. Fix lane cannot promote a refusal fix when rule 3 already recovers")
print("   Champion must fail >=2 of 3 runs on EACH of 3 variants; challenger pass >=5 of 6.")
for champ_fail in (0.2, 0.3, 0.5, 0.7, 0.9):
    per_variant = binom_tail_ge(3, champ_fail, 2)
    print(f"   champion end-state failure rate {champ_fail:.1f}: per variant {per_variant:.3f}, all 3 variants {per_variant**3:.4f}")

print()
print("3. Committed error window longer than the expiry: effect ran, system says 'failed'")
print("   k attempts before expiry, each answer lost; each attempt commits with prob c (first commit stands).")
for c in (0.1, 0.3, 0.5, 1.0):
    row = []
    for k in (1, 3, 6, 10):
        row.append(f"k={k}: {1 - (1 - c) ** k:.3f}")
    print(f"   committed share c={c:.1f}  " + "  ".join(row))
print("   -> P(effect already happened | rule 5 declares failure). A re-plan with new wording = new key = duplicate.")

print()
print("4. Monte Carlo: owner price change mid-week while effects are in relay retry")


def run_week(n_effects=200, window_start=0.45, window_len=0.05, fail_share=0.6, committed=0.5,
             price_change=0.47, expiry=0.03, backoff=0.004):
    dup = lost = false_fail = 0
    for _ in range(n_effects):
        t0 = random.random()
        t = t0
        happened = False
        settled = False
        while t <= t0 + expiry:
            in_window = window_start <= t <= window_start + window_len
            # relay re-check at send time: owner data version changed since proposal?
            if t0 < price_change <= t:
                # denied at re-check; record says not sent
                if happened:
                    dup += 1  # re-plan at new price -> new content hash -> new key -> second effect
                settled = True
                break
            if in_window and random.random() < fail_share:
                if random.random() < committed:
                    happened = True
                t += backoff
                continue
            settled = True  # ok answer (or stored result) received
            break
        if not settled:
            if happened:
                false_fail += 1
            else:
                lost += 1
    return dup, false_fail, lost


tot = [0, 0, 0]
weeks = 2000
for _ in range(weeks):
    d, f, l = run_week()
    tot[0] += d
    tot[1] += f
    tot[2] += l
print(f"   per simulated week (200 effects, one 503 window, price change inside it):")
print(f"   committed-then-denied (duplicate on re-plan): {tot[0]/weeks:.2f}")
print(f"   committed-then-expired (reported failed, actually sent): {tot[1]/weeks:.2f}")
print(f"   never ran, expired (lost unless re-planned): {tot[2]/weeks:.2f}")
weeks_with_dup = 0
for _ in range(weeks):
    d, f, l = run_week()
    if d + f > 0:
        weeks_with_dup += 1
print(f"   share of weeks with at least one effect that ran but is recorded as not sent: {weeks_with_dup/weeks:.3f}")
