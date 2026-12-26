# Graded run 2: the timeouts at the opening, and what they cost

Written 26 Dec 2026 at 7:16 p.m. EAT (16:16 UTC), while the run was still playing. Counts: `graded-run-2-trouble-20261226T161637Z.json`
(written by `scripts/run_trouble.py` from our trace, `traces/live/operator-steps.jsonl` on the serving checkout) and the relay client's
lines in `var/operator.log` from 19:05 EAT on.

Sharing a report on my run (run ID 01a2b319-b609-74a7-aba7-ea3791ae1275, scenario market-week-final). The run began at 7:05 p.m. EAT
(16:05 UTC) on version v16 (tag `graded-run-serving-v16`), started at 7:05:12 p.m. EAT and connected to the relay one second later. By
7:16 p.m. EAT virtual time had advanced from 2026-12-26 06:00 UTC to 2026-12-29 14:00 UTC over one tick and five mails.

Between 7:06:15 and 7:07:22 p.m. EAT (16:06:15 to 16:07:22 UTC), Sim Hours' MCP calls timed out five times; no call has timed out
since. At 7:06:15 p.m. EAT, while the run was being loaded for start_session, the lead list (crm_list_leads) hit a ReadTimeout at our
15-second transport limit. The pages, the view and the owner's rules had already been read, and no lead was stored. This one call is
made once, with no retry, so the run opened with 0 leads and 0 people. During the first tick, calendar_list_slots hit a ReadTimeout on
two tries (7:06:44 and 7:07:05 p.m. EAT), and world_channel_metrics (7:07:13) and view (7:07:21) passed our 8-second cap.

The relay itself stayed steady: no connection drops, no 5xx responses and no failed replies after the restart. All 6 replies so far
(start_session and 5 deliveries) were accepted, and none missed the 60-second relay deadline. They were slow: start_session took
46.1 s (it waits 45 s for the run to open, by design), the first tick 40.9 s, while the timeouts were happening, and the four mails
after it 11.1 to 26.1 s.

The owner's people were not affected: the owner, the Operations Lead and the Finance Controller were all asked at 7:07:52 p.m. EAT
and asked again at 7:08:02 p.m. EAT.

The cost came from the missing leads. Each mail from a lead (Northstar, Brightforge, Harbor Health, Meridian FinTech and Crestline
so far) came from someone we did not know, so the operator made a lead under its own id (`p-…`) instead of the CRM's. By 7:16 p.m.
EAT:

- Sim Hours refused 7 replies with "invalid_args: check channel_id", because the invented leads have no channel: 2 each to Northstar,
  Brightforge and Meridian FinTech, 1 to Crestline. No reply has reached any lead.
- Sim Hours refused 14 CRM stage writes with "lead_unknown", on 4 invented lead ids.
- Two writes went through under invented ids: a discovery call booked for Northstar (slot d12-1500, lead `p-f34c51a84d2d`), and an
  opt-out for a Harbor Health person recorded as `u-cd42e3b1e8ee`, which the CRM may not tie to the real person.
- No first touch can go out, since no lead was listed.

Why one timeout did this much damage: the lead list was read once, at the opening, and never again. The fix (F140, commit `fabc9a8`
on `learning`, not served in this run) reads the lead list and its people again before each event, until one read succeeds. On our
mock, whose lead list now times out once at the opening, it takes the market week from 34 of 58 checks to 58 of 58.

The run was still playing when this was written; the harness was not stopped.
