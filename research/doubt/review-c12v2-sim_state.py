"""Review sims for C12 v2 rule 1 (per-operation up/down state).

Standard library only. Times in seconds of whatever clock the backoff runs on.
Policies:
  per_intent : C15 alone. Each intent sent on arrival; on an outage answer it
               retries itself after 60, 120, ... capped at 900.
  c12_reset  : C12 rule 1. Two outage answers in a row -> down. While down, new
               intents queue; one probe (oldest waiting) after a backoff
               60 doubling to 900; success -> up, backoff reset, queue drained
               in order (sequentially, same instant) until 2 failures in a row.
  c12_keep   : as c12_reset but backoff is NOT reset on up (the artifact does not say).
Service models:
  window     : failure share p during [0, W]; after W all calls succeed.
  committed  : a share c of failed first calls ran; a later call with the same
               key returns the stored success whatever the window does.
  poison     : one specific intent always answers 500.
  ratelimit  : at most R calls in any 60 s; excess answers 429.
"""
import random, statistics, heapq, sys

def backoff_seq(n):
    return min(60 * 2 ** n, 900)

class Service:
    def __init__(self, kind, p=0.0, W=0, c=0.0, R=0, poison_id=None, rng=None):
        self.kind, self.p, self.W, self.c, self.R = kind, p, W, c, R
        self.poison_id = poison_id
        self.rng = rng
        self.committed = set()
        self.calls = []  # times, for rate limit
        self.ncalls = 0

    def call(self, t, iid):
        self.ncalls += 1
        if self.kind == "ratelimit":
            self.calls = [x for x in self.calls if x > t - 60]
            if len(self.calls) >= self.R:
                self.calls.append(t)  # rejected calls still count against limit in many services
                return False
            self.calls.append(t)
            return True
        if iid == self.poison_id:
            return False
        if iid in self.committed:
            return True  # stored result replayed
        if t < self.W and self.rng.random() < self.p:
            if self.c and self.rng.random() < self.c:
                self.committed.add(iid)
            return False
        return True

def arrivals(rng, rate_per_hour, T, burst=None):
    out, t = [], 0.0
    while True:
        t += rng.expovariate(rate_per_hour / 3600.0)
        if t > T:
            break
        out.append(t)
    if burst:
        bt, bn, bspan = burst
        out += [bt + i * bspan / bn for i in range(bn)]
    return sorted(out)

def run_per_intent(arr, svc, horizon):
    done = {}
    ev = [(t, i, 0) for i, t in enumerate(arr)]
    heapq.heapify(ev)
    while ev:
        t, i, n = heapq.heappop(ev)
        if t > horizon:
            break
        if svc.call(t, i):
            done[i] = t
        else:
            heapq.heappush(ev, (t + backoff_seq(n), i, n + 1))
    return done, 0

def run_c12(arr, svc, horizon, reset=True):
    done = {}
    state = "up"
    consec = 0
    queue = []          # waiting intents, FIFO by arrival (oldest first)
    unknown_retry = []  # (due, iid, n) C15 retries while up
    nb = 0              # backoff exponent
    probe_due = None
    flips = 0
    ai = 0
    t = 0.0
    def drain(t):
        nonlocal state, consec, nb, probe_due, flips
        # send waiting intents in order until two failures in a row
        while queue:
            iid = queue.pop(0)
            if svc.call(t, iid):
                done[iid] = t
                consec = 0
            else:
                queue.insert(len([q for q in queue if q < iid]), iid)  # keep oldest-first order
                consec += 1
                if consec >= 2:
                    state = "down"; flips += 1
                    probe_due = t + backoff_seq(nb)
                    return
    while True:
        cands = []
        if ai < len(arr):
            cands.append((arr[ai], "arr"))
        if state == "down" and probe_due is not None:
            cands.append((probe_due, "probe"))
        if state == "up" and unknown_retry:
            cands.append((unknown_retry[0][0], "retry"))
        if not cands:
            break
        t, kind = min(cands)
        if t > horizon:
            break
        if kind == "arr":
            iid = ai; ai += 1
            if state == "down":
                queue.append(iid); queue.sort()
                continue
            if svc.call(t, iid):
                done[iid] = t; consec = 0
            else:
                consec += 1
                heapq.heappush(unknown_retry, (t + 60, iid, 1))
                if consec >= 2:
                    state = "down"; flips += 1
                    # every unknown now waits in the queue
                    for _, j, _ in unknown_retry:
                        queue.append(j)
                    unknown_retry.clear(); queue.sort()
                    probe_due = t + backoff_seq(nb)
        elif kind == "retry":
            _, iid, n = heapq.heappop(unknown_retry)
            if svc.call(t, iid):
                done[iid] = t; consec = 0
            else:
                consec += 1
                heapq.heappush(unknown_retry, (t + backoff_seq(n), iid, n + 1))
                if consec >= 2:
                    state = "down"; flips += 1
                    for _, j, _ in unknown_retry:
                        queue.append(j)
                    unknown_retry.clear(); queue.sort()
                    probe_due = t + backoff_seq(nb)
        else:  # probe
            iid = queue[0]
            if svc.call(t, iid):
                queue.pop(0); done[iid] = t
                state = "up"; consec = 0; probe_due = None
                if reset:
                    nb = 0
                else:
                    nb += 1
                drain(t)
                if state == "down":
                    pass
            else:
                nb += 1
                probe_due = t + backoff_seq(nb)
    return done, flips

def summarize(name, arr, done, W, calls, flips=None):
    delays = [done[i] - arr[i] for i in range(len(arr)) if i in done]
    lost = len(arr) - len(delays)
    lag = [done[i] - max(arr[i], W) for i in range(len(arr)) if i in done]
    s = f"{name:11s} n={len(arr):3d} unfinished={lost:3d} calls={calls:4d}"
    if delays:
        d = sorted(delays)
        s += f" delay mean={statistics.mean(d):7.0f}s p95={d[int(0.95*(len(d)-1))]:6.0f}s max={d[-1]:6.0f}s"
        s += f" lag-after-window max={max(lag):6.0f}s"
    if flips is not None:
        s += f" down-flips={flips}"
    return s

def scenario(title, mk_svc, rate, T, W, horizon, seeds=200, burst=None):
    print("==", title)
    agg = {k: [] for k in ("per_intent", "c12_reset", "c12_keep")}
    for seed in range(seeds):
        rng = random.Random(seed)
        arr = arrivals(rng, rate, T, burst)
        if not arr:
            continue
        for k in agg:
            svc = mk_svc(random.Random(seed * 7 + 1), arr)
            if k == "per_intent":
                done, flips = run_per_intent(arr, svc, horizon)
            else:
                done, flips = run_c12(arr, svc, horizon, reset=(k == "c12_reset"))
            delays = [done[i] - arr[i] for i in range(len(arr)) if i in done]
            lag = [done[i] - max(arr[i], W) for i in range(len(arr)) if i in done]
            agg[k].append((len(arr), len(arr) - len(delays), svc.ncalls,
                           statistics.mean(delays) if delays else float('nan'),
                           max(delays) if delays else float('nan'),
                           max(lag) if lag else float('nan'), flips))
    for k, rows in agg.items():
        n = sum(r[0] for r in rows); unf = sum(r[1] for r in rows); calls = sum(r[2] for r in rows)
        md = statistics.mean(r[3] for r in rows if r[3] == r[3])
        mx = statistics.mean(r[4] for r in rows if r[4] == r[4])
        lg = statistics.mean(r[5] for r in rows if r[5] == r[5])
        fl = statistics.mean(r[6] for r in rows)
        print(f"  {k:11s} intents={n:5d} unfinished={unf:4d} calls={calls:6d} "
              f"mean-delay={md:6.0f}s mean-of-max-delay={mx:6.0f}s mean-max-lag-after-window={lg:6.0f}s down-flips/run={fl:4.1f}")

if __name__ == "__main__":
    H = 6 * 3600
    # 1. Partial error window, 30% share, 1 h window, market-ish traffic (12 effects/h on one operation)
    scenario("partial window p=0.3, W=3600s, 12/h", lambda r, a: Service("window", p=0.3, W=3600, rng=r), 12, 3600, 3600, H)
    # 2. Same, higher traffic 60/h
    scenario("partial window p=0.3, W=3600s, 60/h", lambda r, a: Service("window", p=0.3, W=3600, rng=r), 60, 3600, 3600, H)
    # 3. Full outage 100% for 20 min, 60/h
    scenario("full outage p=1.0, W=1200s, 60/h", lambda r, a: Service("window", p=1.0, W=1200, rng=r), 60, 3600, 1200, H)
    # 4. Committed share 0.5 during a 100% window: probe of a committed unknown succeeds by luck
    scenario("full outage p=1.0, W=3600s, committed=0.5, 60/h", lambda r, a: Service("window", p=1.0, W=3600, c=0.5, rng=r), 60, 3600, 3600, H)
    # 5. Poison request: intent 0 always 500s; no window otherwise
    scenario("poison intent 0, healthy service, 12/h", lambda r, a: Service("window", p=0.0, W=0, poison_id=0, rng=r), 12, 3600, 0, H, seeds=50)
    # 6. Rate limit 10/min, outsider-triggered burst of 40 effects in 60 s at t=600, background 30/h
    scenario("rate limit 10/60s, burst 40 in 60s at t=600, 30/h", lambda r, a: Service("ratelimit", R=10, rng=r), 30, 3600, 0, H, seeds=100, burst=(600, 40, 60))
