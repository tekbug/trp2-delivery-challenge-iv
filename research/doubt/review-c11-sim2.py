from math import comb
def tail(n,k,p): return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
print("weekly compounding at other per-event rates (20 and 40 events):")
for r in (0.0179, 0.052, 0.0973, 0.037, 0.087, 0.244):
    print(f"  per event {r}: 20 -> {1-(1-r)**20:.3f}, 40 -> {1-(1-r)**40:.3f}")
print("fix lane: champion must fail >=2 of 3 on each of 3 hidden variants (challenger side ignored):")
for p in (0.3,0.4,0.5,0.6,0.8):
    print(f"  champion fault rate {p}: per variant {tail(3,2,p):.3f}, all 3 variants {tail(3,2,p)**3:.3f}")
print("K=5 vs K=7 (artifact's own table): K=7 5/7 false 0.0028 vs 0.0068; catch at 0.5: 0.227 vs 0.188; at 0.8: 0.852 vs 0.737; cost 14 vs 10 turns")
