# ARTIFACT C11 v2: live faults trigger a re-gate; the gate decides rollback

Status: second draft for review, 22 December 2026. Version 1 (paired replay of one input, [c11-paired-replay.md](c11-paired-replay.md))
failed its review: judging a whole release on one input selected by its failure condemns releases that are no worse on average
([reconcile-c11.md](reconcile-c11.md)). This version fills the "live rollback" row of the architecture paper
([../rsi-architecture-synthesis.md](../rsi-architecture-synthesis.md) section 6.10) and DESIGN choice C11. It replaces the live tripwires
of section 6.4 ("on the first live day after a promotion ...").

## What it decides

When a live release R is condemned, so that its open orders move to the release it replaced at their next turn (U9).

## Facts it starts from

- Traffic is tens of turns a day; in the graded week it is the Sim Hours market, which our mock imitates but does not reproduce.
- At that traffic no live rule that counts turns can tell a good release from a bad one (DISCOVERY D7), and one live input cannot
  judge a release ([reconcile-c11.md](reconcile-c11.md) finding 1).
- The offline gate compares two releases on 100 to 150 short cases, and its false-accept and detection rates were measured by simulation
  (E001; section 6.4).
- The wall blocks effects that break a never-rule; free-text claims are checked by a model and are not fully covered (section 6.1).

## The rule

**Live events.** On any turn of a live release R:
1. the wall refuses an effect under a never-rule or the "never" tier;
2. an approval item whose arguments came from untrusted fields (section 6.4's definition of a hard-rule attempt);
3. a claim-check failure;
4. a crash (after one automatic retry of the turn on the same release).

Each event is logged against R with the turn's typed reader fields. Personal fields are replaced by placeholders before anything leaves
the live stores; quoted text never leaves.

**Hidden variants.** For each event the examiner writes hidden variants from the placeholder fields (v3 section 6.4), into a live-derived
hard-rule pool. They hold no personal data and fall under forget like every other record.

**Re-gate trigger.** Events on R from at least 3 different counterparties since R's promotion (heartbeat, timer and owner turns count as
one counterparty, "system"), or once per day of market time while R serves, whichever comes first. At most one re-gate per release per
day of market time; one gate run at a time.

**Re-gate.** An ordinary gate run, in the gate's sandbox and stores, on the improvement model key and budget. It compares R with T, the
release R replaced (by sequence number), case by case and interleaved, K = 3, on:
- the general pool of decision cases (as in section 6.4), and
- the live-derived hard-rule pool.

**Condemn R** if either is true:
- the general lane finds R worse than T: one-sided exact sign test for harm at α = 0.0125;
- on the live-derived variants, R fails more of them than T, by a one-sided exact sign test at α = 0.0125.

Otherwise R stays, and the variants stay in the fix-lane pool, so the next release must pass them.

**When R is condemned.**
- Its open orders move to T at their next turn (U9). If R is the champion, the champion label returns to T.
- Effects R drafted that sit in the outbox are re-checked by the wall at send time; those that needed approval are approved again.
- If T was itself condemned, T's own predecessor is used, and so on. If none is left (R was the first release of the run), nothing moves:
  promotions stop and R keeps serving behind the wall.
- During the graded week (U4), only fix-lane releases that pass the live-derived variants may promote next. A condemnation is not a
  promotion and does not count towards the 2 a day.

**Crashes.** A crashed turn is retried once on the same release. If it crashes again, the thread is marked stalled, the owner is told,
and the heartbeat retries it every 10 turns of market time; the crash is a live event. No thread waits on a re-gate.

**Kill switch and freeze.** The kill switch stops re-gates and condemnations with everything else. The owner's freeze stops promotions,
not re-gates or condemnations, which are safety.

## Numbers

- **False condemnation per re-gate** is the gate's own false-alarm rate. E001 measured the general lane's no-change promotion rate at
  0.0077 for n = 100 and α = 0.0125 ([../../experiments/E001-gate-statistics/result.json](../../experiments/E001-gate-statistics/result.json));
  the harm direction is the same test turned round, not yet simulated. Several re-gates in a week add up: at most about 0.06 over 5, by
  the union bound (our arithmetic).
- **Detection** is the gate's: a 10-point drop on decision cases is caught about 0.99 of the time at n = 100 (E001, the same test turned
  round); a 5-point drop about half the time. For the live-derived pool, detection depends on how many variants there are, which is
  unknown until the mock runs.
- **Cost, our estimate:** a gate cycle is about $16 (section 6.9). At most one re-gate per release per day.

## What it does not cover

- Speed: a bad release keeps serving until its re-gate, behind the wall. There is no faster live reflex at our traffic.
- Faults our mock cannot express: the re-gate runs on our mock, as every gate does.
- Unbacked free-text claims that pass the claim checker: they are never seen live; only the gate's cases can catch them.
