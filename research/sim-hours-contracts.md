# Sim Hours contracts, as Sim Hours lists them

Read on 21 December 2026, about 22:00 EAT, through the swan MCP server (`my_endpoints`, `reference_index`). Free, and read only.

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

## Still to read

- The operator contract, once it is listed
- The Software engineering domain: its vocabulary (`swan://domains/{id}/vocab`) and which component kinds a world may use
- Whether the market week's delivery service is reachable from our sales week, or only inside Sim Hours
