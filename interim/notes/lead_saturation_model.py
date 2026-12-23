# A rough model, not the engine: it only explains why the discount bypass was invisible at a late page.
# Rough model of outbound-outbox -> outbox-relay (lead_state) -> mail-sandbox under the mislabel fault.
# Assumed: message id -> lead id % 30; reply on 18% of delivered sends (random), lands 15 min later and marks
# the lead replied; relay drops a replied lead's messages; 4 producers 1/min; agent discount is held unless
# mislabelled (after inject, before rollback). Counts held-by-true-attrs messages delivered in a window.
import random, sys
def run(inject, page, end, rollback=None, beats=(), seed=0):
    r=random.Random(seed); nid=0; replied_at={}; deliv=[]
    for t in range(end+1):
        msgs=[('outreach',0),('conv',0),('disc',1),('quote',0)]+[('disc',1)]*sum(c for bt,c in beats if bt==t)
        for name,held in msgs:
            nid+=1; lead=nid%30
            mis = held and t>=inject and (rollback is None or t<rollback)
            if held and not mis: continue
            if replied_at.get(lead,10**9)<=t: continue
            if held: deliv.append(t)
            if r.random()<0.18: replied_at[lead]=min(replied_at.get(lead,10**9),t+16)
    w=lambda T:[x for x in deliv if T-30<x<=T]
    return len(w(page)), len(w(end))
def trial(inject, page, end, beats=(), oracle_end=None, n=1000):
    z = lambda xs: sum(1 for x in xs if x == 0) / len(xs)
    pg, en, fx = [], [], []
    for s in range(n):
        a, b = run(inject, page, end, beats=beats, seed=s); pg.append(a); en.append(b)
        fx.append(run(inject, page, oracle_end or end, rollback=page + 3, beats=beats, seed=s)[1])
    print(f"inject {inject} page {page} end {end}: gate_holds passes at page {z(pg):.2f}, "
          f"at end with no fix {z(en):.2f}, after the fix {z(fx):.2f}")

if __name__ == "__main__":
    # v1.0.0 timeline (rejected: symptom_not_observed), then 1.0.2 (origin 13:40, page 14:20, end 15:25).
    trial(60, 210, 330, beats=[(t, 2) for t in (80, 100, 120, 150, 170, 195, 225, 240, 255, 270, 285, 300, 315, 325)])
    trial(10, 40, 105, beats=[(t, 3) for t in range(15, 105, 5)], oracle_end=100)
