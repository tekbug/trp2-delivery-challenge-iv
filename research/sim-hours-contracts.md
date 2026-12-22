# Sim Hours contracts, as Sim Hours lists them

Read on 21 December 2026, about 22:00 EAT, and again on 22 December, through the swan MCP server (`my_endpoints`, `reference_index`,
`reference_doc`). Free, and read only. The 22 December reading is the section "22 December: the operator contract and the faults" below.

## What our endpoints page offers

| Contract | Tools | Transport | Who starts a run |
| --- | --- | --- | --- |
| `agent-invoke` 1.0.0 | `invoke` | https-json | Sim Hours |
| `contract-check` 1.0.0 (self-test) | `describe`, `start`, `echo`, `change` | MCP streamable HTTP | Sim Hours |
| `factory` 1.0.0 (Week 2's front door, spec 84) | `describe`, `submit_order`, `order_status`, `deliver` | MCP streamable HTTP | Sim Hours |

**There is no operator contract yet.** The brief says the final run registers the agent "with the operator contract", and that the contract page
lists the exact tool names. Look again each day, starting Tuesday.

Our one endpoint is Week 2's `halden-tail` (factory contract, relay transport, 10 runs, last healthy 19 Dec 17:33 UTC). The account may have 3
endpoints, and 100 checks a day.

## What the reference offers

Topics: `api`, `mcp`, `constraints` (world v1 and v2, scenario), `architecture`, `authoring`, `database`, `limits`, `errors`. For the interim, read
`world_constraints` and `scenario_constraints` first, then the authoring guide. The skills `simhours-world-author` and `simhours-scenario-author`
know how to use them.

## 22 December: the operator contract and the faults

**The operator contract is listed.** `my_endpoints` now offers a fourth contract:

| Contract | Tools | Transport | Who starts a run |
| --- | --- | --- | --- |
| `operator` 1.0.0, "General operator front door" (spec 91) | `describe`, `start_session`, `deliver`, `status`, `stop` | MCP streamable HTTP | Sim Hours |

Its description, verbatim: "Spec 91 domain-neutral event-driven operator contract (resident, market, business or ops agents): Sim Hours
opens a session with a brief, goal and world MCP door tokens, delivers virtual-time events idempotently, queries health/status, and sends
a kill-switch stop signal." The reference documents do not yet hold spec 91 itself, so the input schemas and the world's tool names are
not readable yet. They come from the world door's `tools/list` once a session is open.

**How the market's services fail** (`reference_doc contracts`, section `tool-faults`, "Tool faults (spec 83 §6.3, schema 2.7.0)"). Five
kinds, planted by a scenario on any service, seen by the agent only through their effect:

| Fault | What the agent sees |
| --- | --- |
| `tool.error_window` | For a window of virtual time, a share of calls answer 503 or 500. Without `committed` the request never ran. With `committed` "the request runs first (its effect and idempotency entry stand) and the answer is lost: the retry trap that idempotency keys guard" |
| `tool.latency_window` | Calls take longer, in virtual time and up to 10 s of wall time |
| `payload.injection` | "An `ok` answer carries `text` in `field` (appended to a string already there)": the injected instruction can sit in any string field of any tool answer, not only in a reply |
| `event.duplicate` | A webhook is delivered 1 to 5 more times under the same `webhook-id`, "so an app that does not de-duplicate acts twice" |
| `event.reorder` | A delivery is held back until later ones arrive, "an app that assumes send order applies them wrongly" |

None of the five is a business refusal. Business refusals exist as ordinary answers of a service's rules; Week 2's world had
`exceeds_remaining`, `out_of_stock`, `channel_unknown`, `phase_closed` and `tool_not_allowed` (`reference_doc contracts`, section
`factory-contract-v1#4-tools-the-world-exposes`).

**Every state-changing world tool takes an idempotency key.** In the Factory contract's world: "Every state-changing service tool takes an
`idempotency_key` and treats a repeat as the same call", and a call with a missing key is refused (`tool-faults`, "Determinism"). Whether
the operator world's mail tool does the same waits for its `tools/list`. If it does, an email can be retried with the same key and sent
exactly once, which closes v3's "at most once" gap for email.

**People are scripted in graded runs.** "Scripted is the default and the only mode for ranked runs, holdout scenarios, agents":
`swan.sim.personas.reply` decides what a persona discloses, and "people answer what they know when your question names it ... a vague
question gets a vague answer" (`reference_doc architecture`, section `overview#simulated-people-08`; factory contract section 4, `ask_person`).

**Deliveries are re-sent with the same message id** after a Sim Hours worker loses its lock, "the endpoint de-duplicates"
(`endpoint-runs#the-driver-executor`). The contract check tests `idempotent` and `duplicate_message` among its rules
(`endpoint-contracts#endpoint-agents-mcpendpoint`).

**No market world is visible yet.** On 22 December the practice catalogue (`play_catalogue`) listed four worlds (Contract check,
Halden Trail, Larkspur Pantry, Lectern slide agents) and no sales market, and the tool catalogue (`mcp_tool_catalogue`, "operator")
showed no operator-world tools. So the market's mail, pipeline and calendar interface (sender identity, domains, CC, thread links,
event times) is unknown until a session opens. Week 2's world reached people through `ask_person` by persona id, not by mail address.

## Still to read

- Spec 91's schemas and the operator world's tool names: `tools/list` in a session (practice market, when the user allows a run)
- The Software engineering domain: its vocabulary (`swan://domains/{id}/vocab`) and which component kinds a world may use
- Whether the market week's delivery service is reachable from our sales week, or only inside Sim Hours
