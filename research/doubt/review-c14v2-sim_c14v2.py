"""Review sims for C14 v2 (rollback moves). Standard library only, no model calls.

A. Keep-together write skew: the command reads a turn's intents, decides keep/withdraw, then CASes each intent;
   the relay CASes act-tier intents drafted->sending concurrently. Two store behaviours:
   - 'percas': each CAS is atomic on its row, a failed CAS does not abort the command (READ COMMITTED style UPDATE ... WHERE state=...)
   - 'serial': the whole command is one serial transaction (single writer, e.g. SQLite BEGIN IMMEDIATE); relay waits.
B. In-progress R turn: 'stop after current step'. The command commits at a random moment during a drafting step; the step then
   persists its draft. Without a fence (stamp check inside the persisting write), the R draft survives the sweep; the relay sends it,
   and T's turn (remaining work) drafts the same slot under a new id -> two messages to one person.
C. Approval request as a same-turn sibling (C15 rule 8): the request intent reaches 'sent' when asked, so the keep-together rule
   keeps every turn that is awaiting approval. Deterministic check over turn shapes.
D. Re-promotion: an in-flight challenger built on R re-runs against T (C14: 'a challenger whose gate run compared it with R re-runs
   against T'). If R beat T on the pool by g (R passed the gate against T), the challenger carries that gain and R's unseen live
   fault. E001's decision pool, n = 100, K = 3, alpha = 0.0125 (functions copied from experiments/E001-gate-statistics/run.py).
E. Two T turns for one stopped R turn: 'remaining work starts as a new turn on T' AND 'each thread with a redo item gets a turn at
   once, by a timer'. Different trigger ids -> different intent ids -> different keys -> the mock's per-key dedupe passes both.
"""
import math
import random

random.seed(7)

# ---------------- A ----------------
def sim_A(mode, trials=20000):
    split = 0
    for _ in range(trials):
        # turn with 3 act-tier intents, all drafted; relay will take them one by one
        st = {"a": "drafted", "b": "drafted", "c": "drafted"}
        # events: relay takes intents in order a,b,c at random times; command reads snapshot at time tr, writes at tw > tr
        relay_t = sorted(random.random() for _ in range(3))
        tr = random.random() * 0.5
        tw = tr + random.random() * 0.2
        if mode == "serial":
            # command is atomic at tw; relay actions before tw happened, after tw see withdrawn
            for k, t in zip("abc", relay_t):
                if t < tw and st[k] == "drafted":
                    st[k] = "sending"
            if any(v == "sending" for v in st.values()):
                pass  # keep the whole turn
            else:
                for k in st:
                    st[k] = "withdrawn"
            # relay after tw
        else:
            # snapshot read at tr
            snap = {}
            for k, t in zip("abc", relay_t):
                if t < tr and st[k] == "drafted":
                    st[k] = "sending"
            snap = dict(st)
            keep = any(v == "sending" for v in snap.values())
            # between tr and tw relay continues
            for k, t in zip("abc", relay_t):
                if tr <= t < tw and st[k] == "drafted":
                    st[k] = "sending"
            if not keep:
                for k in st:
                    if st[k] in ("planned", "drafted", "awaiting"):  # per-row CAS
                        st[k] = "withdrawn"
            # relay after tw: only drafted rows can be taken
        for k, t in zip("abc", relay_t):
            if t >= tw and st[k] == "drafted":
                st[k] = "sending"
        vals = set(st.values())
        if "sending" in vals and "withdrawn" in vals:
            split += 1
    return split / trials


# ---------------- B ----------------
def sim_B(trials=20000, fence=False):
    """One R turn mid-step drafting slot 'reply' (act tier). Step = model call of duration d, then a persist write.
    Command commits at uniform time in [0, d+eps]. After the step, the R turn stops; T's new turn drafts the remaining work."""
    two_msgs = 0
    for _ in range(trials):
        d = 1.0
        t_cmd = random.random() * 1.1
        persisted_before_cmd = t_cmd > d  # draft persisted before the sweep -> it is swept (withdrawn), redo by T
        msgs = 0
        if persisted_before_cmd:
            msgs = 1  # withdrawn, T redoes once
        else:
            # step finishes after the sweep and persists 'drafted' stamped R
            if fence:
                msgs = 1  # persisting write refuses a barred stamp; T drafts once
            else:
                msgs = 1  # relay takes R draft (act tier) -> sent
                msgs += 1  # T's turn from the ledger: R's plan discarded, slot not 'done' in typed state -> drafts again
        if msgs > 1:
            two_msgs += 1
    return two_msgs / trials


# ---------------- C ----------------
def sim_C():
    """Turn shapes; returns which have any withdrawable intent under C14's keep-together rule if the approval request
    is an intent of the same turn (C15 rule 8: 'An approval request is an effect with its own intent')."""
    shapes = {
        "first-touch email needing approval": [("approval_request", "sent"), ("email", "awaiting")],
        "reply act + quote needing approval": [("reply", "drafted"), ("approval_request", "sent"), ("quote", "awaiting")],
        "pilot order needing approval": [("approval_request", "sent"), ("pilot_order", "awaiting")],
        "act-only reply": [("reply", "drafted")],
    }
    out = {}
    for name, intents in shapes.items():
        reached = any(s in ("sending", "sent", "unknown") for _, s in intents)
        withdrawn = [] if reached else [k for k, s in intents if s in ("planned", "drafted", "awaiting")]
        out[name] = withdrawn
    return out


# ---------------- D (E001 decision pool, copied) ----------------
K = 3

def logit(p):
    p = min(max(p, 1e-9), 1 - 1e-9)
    return math.log(p / (1 - p))

def expit(x):
    return 1 / (1 + math.exp(-x))

def runs(p, k=K):
    return sum(random.random() < p for _ in range(k))

def decision_pool(n):
    out = []
    for _ in range(n):
        r = random.random()
        if r < 0.60:
            out.append(random.betavariate(30, 1))
        elif r < 0.85:
            out.append(random.betavariate(1, 30))
        else:
            out.append(random.betavariate(2, 2))
    return out

def sign_p_greater(w, l):
    m = w + l
    if m == 0:
        return 1.0
    return sum(math.comb(m, i) for i in range(w, m + 1)) / 2 ** m

def collapsed(p, q):
    if runs(p) >= 2 and runs(q) == 0:
        return runs(p) >= 2 and runs(q) == 0
    return False

def general_lane(ps, qs, alpha):
    w = l = 0
    for p, q in zip(ps, qs):
        if collapsed(p, q):
            return False
        c, h = runs(p), runs(q)
        if h > c:
            w += 1
        elif h < c:
            l += 1
    return sign_p_greater(w, l) < alpha

def shift_for(gain, n=40000):
    s = decision_pool(n)
    base = sum(s) / n
    lo, hi = 0.0, 6.0
    for _ in range(40):
        mid = (lo + hi) / 2
        m = sum(expit(logit(p) + mid) for p in s) / n
        if m - base < gain:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

def sim_D(trials=3000, n=100, alpha=0.0125):
    res = {}
    for g in (0.0, 0.05, 0.10):
        sh = shift_for(g) if g else 0.0
        prom_vs_T = 0
        rejected_vs_R_then_promoted_vs_T = 0
        for _ in range(trials):
            T = decision_pool(n)
            R = [expit(logit(p) + sh) for p in T]
            C = list(R)  # challenger = R plus a no-op change; carries R's unseen live fault
            vsR = general_lane(R, C, alpha)
            vsT = general_lane(T, C, alpha)
            prom_vs_T += vsT
            if not vsR and vsT:
                rejected_vs_R_then_promoted_vs_T += 1
        res[g] = (round(prom_vs_T / trials, 4), round(rejected_vs_R_then_promoted_vs_T / trials, 4))
    return res


# ---------------- E ----------------
def sim_E():
    """Stopped R turn for inbound event ev1, slot 'reply' drafted (act tier) at the command -> withdrawn -> redo item.
    Mechanism 1 (C14 'What moves'): remaining work -> new turn on T, trigger ev1, R's plan discarded -> plans 'reply' afresh.
    Mechanism 2 (C14 'The command'): redo item -> timer turn, trigger tm1 -> redraft 'reply' generation 1.
    C15 rule 1: intent id = (owner, thread, trigger, slot, generation); rule 2: key = hash(intent id, attempt)."""
    import hashlib
    def key(iid, attempt=1):
        return hashlib.sha256(repr((iid, attempt)).encode()).hexdigest()[:12]
    withdrawn = ("own", "th1", "ev1", "reply", 0)
    m1 = ("own", "th1", "ev1", "reply", 1)       # if mechanism 1 knows it is a redo and bumps generation
    m1_fresh = ("own", "th1", "ev1", "reply", 0)  # if mechanism 1 plans afresh at generation 0 (collides with the withdrawn row)
    m2 = ("own", "th1", "tm1", "reply", 0)       # timer turn's own trigger
    m2_redo = ("own", "th1", "ev1", "reply", 1)  # timer turn uses the redo item's trigger, generation 1
    return {
        "m1(gen1) vs m2(timer trigger)": key(m1) != key(m2),
        "m1(gen0 fresh) vs withdrawn row same id": m1_fresh == withdrawn,
        "m1(gen1) vs m2_redo(ev1,gen1)": key(m1) == key(m2_redo),
    }


if __name__ == "__main__":
    print("A. split turns (some intents sending, some withdrawn) per command, 3 act-tier intents, relay concurrent")
    print("   per-row CAS without abort:", sim_A("percas"))
    print("   one serial transaction:   ", sim_A("serial"))
    print("B. share of commands during a drafting step that end with two messages for one slot")
    print("   no stamp fence on the persisting write:", sim_B(fence=False))
    print("   fence:                                 ", sim_B(fence=True))
    print("C. withdrawable intents per turn shape if the approval request is a same-turn intent:")
    for k, v in sim_C().items():
        print(f"   {k}: {v or 'nothing withdrawn (whole turn kept)'}")
    print("D. challenger = R + no-op re-run against T (E001 decision pool, n=100, K=3, alpha=0.0125)")
    print("   R's pool gain over T -> (promoted vs T, rejected vs R but promoted vs T)")
    for g, v in sim_D().items():
        print(f"   +{int(g*100)} points: {v}")
    print("E. two T turns for one stopped R turn:")
    for k, v in sim_E().items():
        print(f"   {k}: {v}")
