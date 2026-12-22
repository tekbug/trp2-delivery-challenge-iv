"""Small model of C14's rules, standard library only.

It encodes the artifact's rules literally, then runs scenarios that the
artifact does not walk through. Each scenario prints what reaches the world.
"""
import hashlib

def h(*parts):
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:10]

# ---------------------------------------------------------------- outbox
class Outbox:
    """Wall check 2: 'a repeat returns the stored result' (6.1)."""
    def __init__(self):
        self.by_key = {}          # key -> intent dict
        self.by_trigger = {}      # (thread, kind, trigger) -> [keys]

    def propose(self, thread, kind, purpose, content, trigger, stamp, needs_approval=False):
        key = h(thread, kind, purpose, h(content))
        if key in self.by_key:      # idempotency: repeat returns stored result
            return key, "REPEAT->" + self.by_key[key]["state"]
        it = dict(key=key, thread=thread, kind=kind, content=content, stamp=stamp,
                  state="awaiting approval" if needs_approval else "drafted", trigger=trigger)
        self.by_key[key] = it
        self.by_trigger.setdefault((thread, kind, trigger), []).append(key)
        return key, it["state"]

    def lookup_trigger(self, thread, kind, trigger):
        return [self.by_key[k] for k in self.by_trigger.get((thread, kind, trigger), [])]

    def withdraw_unrelayed(self, thread, stamp):
        out = []
        for it in self.by_key.values():
            if it["thread"] == thread and it["stamp"] == stamp and it["state"] in ("drafted", "awaiting approval"):
                it["state"] = "withdrawn"; out.append(it["key"])
        return out

def scenario(title):
    print("\n=== " + title)

# --------------------------------------------------------------- S1
scenario("S1 change order drafted by R (needs approval: it changes the price), withdrawn at the move, T re-batches same deltas")
ob = Outbox()
deltas = ("d17", "d18")
k, st = ob.propose("order-9", "change_order", "deltas:" + ",".join(deltas), "fields-from-deltas", "msg-41", "R", needs_approval=True)
print("R proposes change order:", k, st)
print("move to T withdraws:", ob.withdraw_unrelayed("order-9", "R"))
# Table row 6: 'T batches them. The key comes from their delta event ids, not from the release'
k2, st2 = ob.propose("order-9", "change_order", "deltas:" + ",".join(deltas), "fields-from-deltas", "hb-3", "T", needs_approval=True)
print("T re-batches same deltas:", k2, st2, "  same key?", k == k2)
print("-> T's change order is answered by R's withdrawn record: the change order is lost unless 'withdrawn' frees its key")

# --------------------------------------------------------------- S2
scenario("S2 templated follow-up (approved template, slots filled by code): R and T render identical text")
ob = Outbox()
tmpl = "Hi {name}, following up on the pilot for {product}."
body = tmpl.format(name="Ana", product="harness")
k, st = ob.propose("thread-ana", "email", "campaign-step-2", body, "timer-ana-fu2", "R", needs_approval=True)
ob.withdraw_unrelayed("thread-ana", "R")
k2, st2 = ob.propose("thread-ana", "email", "campaign-step-2", body, "hb-7", "T", needs_approval=True)
print("T redraft:", st2, " same key?", k == k2)
print("-> same collision for any effect whose content is fully determined by ledger/template: pilot orders, invites, templated mail")

# --------------------------------------------------------------- S3
scenario("S3 trigger-keyed lookup, one trigger, two effects of the same kind (reply to sender + note to a CC'd authorised contact in the same thread)")
ob = Outbox()
ob.propose("order-9", "email", "reply", "answer to Ana", "msg-50", "R")
ob.propose("order-9", "email", "confirm-scope", "scope summary to Ben", "msg-50", "R")
hits = ob.lookup_trigger("order-9", "email", "msg-50")
print("retry lookup (thread, kind, trigger) returns", len(hits), "intents; which draft does the retried step reuse?")
# crash after the first of two decisions
ob = Outbox()
ob.propose("order-9", "email", "reply", "answer to Ana", "msg-50", "R")
hits = ob.lookup_trigger("order-9", "email", "msg-50")
print("crash after first decision: retry finds", len(hits), "-> reuses it for BOTH planned emails, so the second (scope summary) is never drafted")

# --------------------------------------------------------------- S4
scenario("S4 heartbeat trigger keyed by 'its timer id'")
for per_tick in (False, True):
    ob = Outbox(); sent = []
    for tick in range(1, 4):
        tid = "heartbeat" + (f"-{tick}" if per_tick else "")
        hits = ob.lookup_trigger("thread-cy", "email", tid)
        if hits:
            sent.append(("reuse", hits[0]["content"]))
        else:
            k, st = ob.propose("thread-cy", "email", f"nudge-{tick}", f"nudge {tick}", tid, "T")
            sent.append(("new", f"nudge {tick}"))
    print("timer id per tick" if per_tick else "one heartbeat timer id", "->", sent)
print("-> one id: every later nudge is swallowed. Per-tick id: a crashed tick that the scheduler re-fires as a NEW tick after restart misses the lookup and drafts again (re-worded duplicate)")

# --------------------------------------------------------------- S5
scenario("S5 person with two open orders (reconcile-v41 #5 lets a second order open its own thread)")
orders = {"order-1": "Q", "order-2": "R"}
person_orders = {"ana": ["order-1", "order-2"]}
# 'People with an open order on R move with it, in all their threads'
moved = {o: ("T" if s == "R" else s) for o, s in orders.items()}
person_stamp = "T"   # artifact: person moves with the R order in all threads
print("order stamps after move:", moved, " person's stamp in all threads:", person_stamp)
print("-> order-1 (Q, not condemned) now runs its turns on T inside its own thread: a release change inside a running order the contract does not allow; or, if order-1 keeps Q, Ana faces Q and T at once")

# --------------------------------------------------------------- S6
scenario("S6 chained rollback with lazy moves")
seq = ["S", "T", "R"]
order_stamp = {"o1": "R", "o2": "R", "o3": "T"}
# rollback R -> T; o1 has its next turn, o2 does not
order_stamp["o1"] = "T"
# owner now rolls back T -> S (T is champion, S exists, S not rolled back): allowed
rolled = {"R", "T"}
# o2 still stamped R; rule: 'Each order stamped R moves to T at its next turn'
print("o2 next turn after both rollbacks: literal rule moves it to", "T", "which is now rolled back too")
print("-> the move target must be resolved at the turn, along the chain, to the last release not rolled back; the artifact fixes it at command time")

# --------------------------------------------------------------- S7
scenario("S7 'T: the release R replaced, by sequence number' after a rollback and a new promotion")
releases = [("S", 1), ("T", 2), ("R", 3)]
# rollback R -> T, then fix-lane R2 promoted over T
releases.append(("R2", 4))
replaced_as_champion = "T"
previous_by_seq = "R"
print("R2 replaced (as champion):", replaced_as_champion, "; R2's predecessor by sequence number:", previous_by_seq,
      "(rolled back) -> literal reading refuses the owner's rollback of R2")

# --------------------------------------------------------------- S8
scenario("S8 approval arrives for withdrawn R draft; T's identical redraft uses the same key at the world's approval queue")
world_queue = {}   # idempotency_key -> decision
key = h("order-9", "submit_order", "items:1,2", h("pilot-fields"))
world_queue[key] = "pending"            # R requested approval
# move: R intent withdrawn (cannot cancel the world's request)
world_queue[key] = "approved"           # owner approves R's request minutes later
# T redrafts the pilot order: same ledger items, same fields -> same key
print("T asks again with key", key, "-> world treats a repeat as the same call and returns:", world_queue[key])
print("-> either T acts on the approval the artifact says is 'not acted on', or (if the decision was 'refused') T's pilot order is refused without the owner ever seeing T's request")
