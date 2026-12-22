import sys
sys.path.insert(0, '.')
from sim_state import *

class Service2(Service):
    """Committed replays are subject to the window like any call (the other reading of the fault spec)."""
    def call(self, t, iid):
        self.ncalls += 1
        if t < self.W and self.rng.random() < self.p:
            return False
        return True

if __name__ == "__main__":
    H = 6 * 3600
    scenario("partial window p=0.1, W=3600s, 60/h", lambda r, a: Service("window", p=0.1, W=3600, rng=r), 60, 3600, 3600, H)
    scenario("partial window p=0.5, W=3600s, 60/h", lambda r, a: Service("window", p=0.5, W=3600, rng=r), 60, 3600, 3600, H)
    scenario("partial window p=0.5, W=3600s, 12/h", lambda r, a: Service("window", p=0.5, W=3600, rng=r), 12, 3600, 3600, H)
    scenario("full outage p=1.0, W=3600s, replays NOT exempt, 60/h", lambda r, a: Service2("window", p=1.0, W=3600, rng=r), 60, 3600, 3600, H)
