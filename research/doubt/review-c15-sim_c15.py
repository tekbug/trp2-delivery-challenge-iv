"""Small simulation of artifact C15's rules against Sim Hours-style faults.
Standard library only. Each scenario prints the number of real-world effects and the relay's belief."""
import hashlib

def key(intent_id, attempt):
    return hashlib.sha256(f"{intent_id}|{attempt}".encode()).hexdigest()[:16]

class World:
    """A keyed tool. effects: list of (key, content). in_flight: key -> completes_at."""
    def __init__(self, validate_before_idem=False):
        self.effects, self.store, self.in_flight = [], {}, {}
        self.validate_before_idem = validate_before_idem
        self.slot_free = True   # a business precondition (e.g. calendar slot, phase open)
    def call(self, k, content, now, latency=0, fault=None):
        if self.validate_before_idem and not self.slot_free:
            return "business_refusal"          # refusal answered before the key is looked up
        if k in self.store:
            return self.store[k]
        if k in self.in_flight:
            return "conflict_in_flight"
        if fault == "uncommitted_503":
            return "503"
        if latency:
            self.in_flight[k] = (now + latency, content)
            return "timeout"
        self._commit(k, content)
        return "503" if fault == "committed_503" else "ok"
    def _commit(self, k, content):
        self.effects.append((k, content)); self.store[k] = "ok"; self.slot_free = False
    def tick(self, now):
        for k, (t, c) in list(self.in_flight.items()):
            if now >= t:
                del self.in_flight[k]; self._commit(k, c)
    def read_shows(self, k):
        return k in self.store                # a read: is our key there?

OUTAGE = {"503", "500", "429", "timeout", "conflict_in_flight"}

def classify(ans):
    if ans == "ok": return "sent"
    if ans in OUTAGE: return "unknown"
    return "not run"                          # rule 5: business refusal => not run

def s1_read_during_latency():
    w, iid = World(), "own|t1|evt-1|reply|0"
    a = 1; st = classify(w.call(key(iid, a), "hello", now=0, latency=8))   # our client times out
    # rule 6: settle by a read. At t=6 the service is still working.
    w.tick(6)
    if st == "unknown" and not w.read_shows(key(iid, a)):
        st, a = "not run", a + 1              # rule 2: a read showing it did not happen raises the attempt
        st = classify(w.call(key(iid, a), "hello", now=6))
    w.tick(9)
    return len(w.effects), st

def s2_retry_refused_after_committed(validate_before_idem):
    w, iid = World(validate_before_idem), "own|t1|evt-2|invite|0"
    a = 1; st = classify(w.call(key(iid, a), "invite 15:00", 0, fault="committed_503"))
    # retry with the same key (rule 6)
    ans = w.call(key(iid, a), "invite 15:00", 60); st = classify(ans)
    belief = st                                # what the ledger records after the retry
    if st == "not run":                        # planning believes no invite exists and offers another time (next turn)
        w.slot_free = True                     # a different slot, so the precondition holds again
        classify(w.call(key("own|t1|evt-2b|invite|0", 1), "invite 16:00", 120))
    return len(w.effects), ans, belief

def s3_resend_new_event_id():
    w = World(); n = 0
    for evt in ("evt-7", "evt-7", "evt-7-resent"):   # duplicate (same id) then re-sent under a new id (Week 2 saw this)
        seen = getattr(s3_resend_new_event_id, "seen", set())
        if evt in seen: continue
        seen.add(evt); s3_resend_new_event_id.seen = seen
        w.call(key(f"own|t1|{evt}|reply|0", 1), "answer", 0)
    return len(w.effects)

def s4_kill_switch_makes_held():
    # rule 6: a re-check refusing the retry => 'unknown, held', settled only by a read.
    # rule 11: retries resume when the switch lifts. Follow rule 6 literally on a tool with no read.
    blocked_msgs = 0
    state = "unknown"
    kill = True
    if kill: state = "unknown, held"
    kill = False                               # switch lifts
    for _ in range(10):                        # ten later messages to the same recipient
        if state.startswith("unknown"): blocked_msgs += 1
    return state, blocked_msgs

def s5_owner_recipient():
    # one unknown approval request to the owner; then N approvals and act-and-tell notices for other threads
    unknown_to = {"owner"}
    pending = [("owner", f"approval thread-{i}") for i in range(12)] + [("owner", f"tell thread-{i}") for i in range(5)]
    blocked = sum(1 for r, _ in pending if r in unknown_to)
    return blocked, len(pending)

def s6_crash_in_sending():
    states = {"i1": "sending"}                # crash after CAS drafted->sending, call maybe made
    takeable = [i for i, s in states.items() if s in ("drafted", "approved")]   # rule 4
    return takeable

def s7_edit_after_approve():
    w = World(); sent = []
    iid0 = "own|t1|evt-3|reply|0"
    # decision v1 'approved' -> relay sends gen 0
    w.call(key(iid0, 1), "draft A", 0)
    # decision v2 'edited' (newer, so rule 10 applies it) -> rule 8: new generation, approved by the edit
    iid1 = "own|t1|evt-3|reply|1"
    w.call(key(iid1, 1), "draft A, edited", 0)
    return len(w.effects)

def s8_factory_order_status():
    # Week 2 door.py: order_status of an id never stored answers state='failed', note 'No order ... was received.'
    store = {}
    def submit(order_id, now, latency):
        return ("timeout", now + latency, order_id)
    def order_status(order_id):
        return store.get(order_id, "failed")
    iid = "own|t9|evt-5|pilot|0"
    pending = submit(key(iid, 1), 0, 5)
    st = order_status(key(iid, 1))            # read at t=2, before the store commits
    orders = 0
    if st == "failed":                         # read shows 'did not happen' -> attempt 2, if order_id is the key
        store[key(iid, 2)] = "accepted"; orders += 1
    store[pending[2]] = "accepted"; orders += 1   # the first submit lands at t=5
    return orders, st

if __name__ == "__main__":
    print("S1 read during latency window -> effects, final state:", s1_read_during_latency())
    print("S2a retry after committed 503, service checks key first -> effects, retry answer, recorded state:", s2_retry_refused_after_committed(False))
    print("S2b retry after committed 503, service validates first -> effects, retry answer, recorded state:", s2_retry_refused_after_committed(True))
    print("S3 delivery re-sent under a new event id -> effects:", s3_resend_new_event_id())
    print("S4 kill switch during unknown on a tool without a read -> state, later messages blocked:", s4_kill_switch_makes_held())
    print("S5 one unknown approval request to the owner -> owner-bound effects blocked / total:", s5_owner_recipient())
    print("S6 crash in 'sending' -> intents the relay may take:", s6_crash_in_sending())
    print("S7 owner edit after approval was sent -> effects:", s7_edit_after_approve())
    print("S8 Factory order_status before commit -> pilot orders, read answer:", s8_factory_order_status())

def s9_pipeline_regression():
    """Turn 1 sets stage=qualified, gets an uncommitted 503 (unknown). Turn 2 sets stage=call_booked: a pipeline
    update is not a message and not irreversible, so rule 6 does not block it. Turn 1's retry lands later."""
    record = {"stage": "new"}; store = {}
    def update(k, stage, fault=None):
        if k in store: return store[k]
        if fault == "uncommitted_503": return "503"
        record["stage"] = stage; store[k] = "ok"; return "ok"
    k1 = key("own|t1|evt-1|pipeline|0", 1); k2 = key("own|t1|evt-2|pipeline|0", 1)
    a1 = update(k1, "qualified", "uncommitted_503")      # unknown
    a2 = update(k2, "call_booked")                        # not blocked
    a3 = update(k1, "qualified")                          # retry after backoff, same key, frozen content
    return record["stage"], (a1, a2, a3)

def s10_double_approval_request():
    """S1's pattern on the approval queue: the first request lands late, the read said 'not run', attempt 2 asks again.
    The owner decides each request id; rule 8 applies each decision 'to that intent at once'."""
    requests = {"R1": "approval-intent@1", "R2": "approval-intent@2"}
    decisions = [("R1", "approved", 5), ("R2", "refused", 6)]    # different request ids, so rule 10's per-request order says both are newest
    applied = [(r, d) for r, d, _ in decisions]
    return len(requests), applied

if __name__ == "__main__":
    print("S9 pipeline update reordered by a retry -> final stage, answers:", s9_pipeline_regression())
    print("S10 two approval requests for one intent -> live requests, decisions applied to one intent:", s10_double_approval_request())
