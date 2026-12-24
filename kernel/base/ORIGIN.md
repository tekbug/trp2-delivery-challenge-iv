# Where this code comes from

Ported from Week 2's Verified Delivery Harness, `delivery-challenge-iii@cb7b5f8`, on 24 December 2026 (DESIGN C7, C10).

| Here | There | Changed |
| --- | --- | --- |
| `base/store.py` | `harness/base/store.py` | nothing: the exactly-once outbox (`begin_action`, `ActionConflictError`, `finished_like`) |
| `base/world.py` | `harness/base/world.py` | nothing: MCP client for the world, the two envelopes, token expiry |
| `base/reader.py` | `harness/base/reader.py` | nothing: the tool-less typed reader |
| `base/runtime.py` | `harness/base/runtime.py` | reply statuses are the operator contract's: handled, deferred, ignored, accepted |
| `relay.py` | `harness/relay.py` | the door is any object with `call` and `webhook` |
| `relaylink.py` | `harness/world.py` | nothing: the client the relay connects with |
| `signature.py` | `harness/signature.py` | nothing: Standard Webhooks check, for an https endpoint |

Week 2's tests for these files are in `delivery-challenge-iii/tests/test_base.py` and `test_relay.py`; they passed at that commit.
