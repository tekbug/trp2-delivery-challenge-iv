# Exact binomial arithmetic for the paired-replay rule (C11). Standard library only; prints the numbers the C11 artifact cites.
# Identical releases: both fault with the same probability p on the input; the worst case over p is printed.

from math import comb
def tail(n,k,p): return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
for K,need in [(3,2),(5,4),(5,5),(7,5)]:
    ps=[i/100 for i in range(1,100)]
    fa=max((tail(K,need,p)*(1-p)**K,p) for p in ps)
    det={pn:round(tail(K,need,pn),3) for pn in (0.3,0.5,0.8,1.0)}
    print(f"K={K} new>={need}/{K}, prev 0/{K}: worst false rollback {fa[0]:.4f} at p={fa[1]}; catch (prev=0) {det}")
