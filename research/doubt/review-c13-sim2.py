"""Identity and derived-value cases the artifact leaves open."""
print("== 7. opt-out from an alias address (wall: 'a reply can opt out only its own sender')")
contacts = {"p-dana": {"dana@acme.example"}}          # verified contact record
optout_by_sender = set()
def inbound(sender, text):
    person = next((p for p, addrs in contacts.items() if sender.lower() in addrs), None)
    if "stop" in text.lower():
        optout_by_sender.add(sender.lower())             # opt-out keyed by sender
    return person
p = inbound("d.okafor@acme.example", "Please stop emailing me.")
print("   memory write for sender? ", p is not None, "(sender check fails: no write, no person linked)")
recipient = "dana@acme.example"
print("   next follow-up to", recipient, "blocked by never-rule?", recipient in optout_by_sender)
print("   memory/ opt-out view for p-dana:", any(a in optout_by_sender for a in contacts['p-dana']))

print("== 8. budget stored as an enum computed against the price of the day")
price_per_change = 400; stated_budget = 10_000; changes = 20
enum = "covers the price" if stated_budget >= price_per_change * changes else "below the price"
print("   day 1 stored:", enum)
price_per_change = 600   # 'Partway through, the owner changes a price'
now = "covers the price" if stated_budget >= price_per_change * changes else "below the price"
print("   after the owner's change, recomputed:", now, "| stored value still read by planning:", enum)
print("   (the figure needed to recompute is kept in thread history (artifact line 31), not in memory, so either a stale enum or a second source)")
