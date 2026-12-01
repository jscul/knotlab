# Every eligible take branches: does growth then reach a fourth compatible triple?

`EVERY-TAKE-20261201-001`, on the coordinator's go-ahead after the one-block result.

**Background.** Under the meeting rule (A336) a convention chose which eligible shared distinction a birth takes. The
first step toward a second layer, two strict bound triples sharing exactly one block with the other four apart (the
sign), comes only from the newest choice, through one pattern of paired births. That pattern can never supply a fourth
compatible crossing triple at any length (`ONE-BLOCK-20261201-001`, the referee's proof), and every binding one layer
up needs at least four (`OUTSIDE-TAKE-20261201-001/out/sign_needed.json`).

**The question.** With no convention, does any history of the meeting rule reach a fourth compatible crossing triple
through a sign, or a binding one layer up? This removes a scaffold (the choice) instead of adding one. Nothing chooses:
every branch is kept, and a process over branches is a weighting, named below.

**The law.** MET with fresh distinctions only as the arity needs, short members cancelled with offshoots, release, run by
the recorded engine unchanged. At each take every eligible distinction is a branch (`branch_take.py`, through the
engine's chooser hook). Still supplied by the law (the advisor's list): exactly one take per birth whenever a candidate
exists; all takes of a round read the start of the round; the cancellation, release and fresh-count settings.

**Arms.**

| Arm | Histories | Weighting | Population | Rounds read |
| --- | --- | --- | --- | --- |
| W1 | sampled, 5 per start | each eligible distinction equally likely, independently at every take | the 1,000 census starts of the outside-take sample (seed 20261202) | 4, 6, 8, 10, 12 |
| ROUTES | sampled, 5 per start | each in proportion to the number of the parent's met knots that hold it (for a join, the common met knots), what the rule itself reads | the same | 4, 6, 8, 10, 12 |
| DEV | all 4,198, each once | every history that follows the newest choice except at one take with two or more candidates, where it takes another candidate | the 15 starts where the newest choice grows the sign | 12 |

Every take is logged (the number of candidates, the one taken, its chance under W1 and under ROUTES), so each history's
weight under W1, ROUTES and "each history once" can be computed. The newest-choice history itself has weight 2^−84 to
2^−231 under W1 on these starts (`out/check_newest.jsonl.gz`): under W1 and ROUTES the pattern is out of reach, and DEV
is the arm that keeps the sign.

**Readings** (each history in its own process with a wall-clock limit of 300 seconds; a history over it is recorded as
not finished). Strict bound triples (`wide_reader.py`, the outside-take referee's exact reader widened to 127
distinctions), those with a birth needed, sign pairs, pairs sharing two blocks, sign-bearing blocks and whether two of
them are disjoint (the advisor's sharper rung), and on sign stages the seeded search: the largest set of compatible
crossing triples through a sign, and any binding set one layer up on otherwise free readings.

**Hits.** (c) four or more compatible crossing triples through a sign; (c′) two disjoint sign-bearing blocks; (d) a
binding set (the rung, on the crossing reading with free readings; any stage reaching (c) or (c′) is kept for the
referee's actual-state test).

**Checks before the freeze.**
- The newest choice through the hook reproduces the one-block counts on all 15 starts: 8, 36, 96, 200, 360 sign pairs at
  rounds 8 to 12, at most three compatible triples, no binding set (`out/check_newest.jsonl.gz`).
- Pilots: W1 and ROUTES on 8 census starts, 3 histories each (`out/pilot_W1.jsonl.gz`, `out/pilot_R.jsonl.gz`); DEV on
  10 deviations of census entry 1598 (`out/pilot_dev.jsonl.gz`), where some deviations change the sign counts (60, 101,
  106 at round 10).

## Frozen predictions (the advisor's, weakly held; DEV mine)

| Event | W1 | ROUTES | DEV |
| --- | --- | --- | --- |
| (a) histories with a strict bound triple needing a birth on a read stage | 6–20% | 3–14% | |
| (a) funded starts with at least one of five | 15–45% | 10–35% | |
| (b) histories with a sign pair | at most 0.3% | at most 0.2% | 40–85% at round 12 |
| (b) starts with a sign pair | at most 2% | at most 1.5% | |
| (c) four compatible through a sign | none | none | none |
| (c′) two disjoint sign-bearing blocks | none | none | none |
| (d) a binding set | none | none | none |

**Stop.** A hit of (c), (c′) or (d) is the result. If none, the line stops with a short close report (the coordinator's
instruction).

**Compute.** About 1.5 seconds a history under W1 and ROUTES, and 5 to 60 seconds under DEV (round 12 only). The run uses
6 processes for W1 and ROUTES and 16 for DEV, under a memory cap, cut at 75 minutes; histories not reached are "not
run". Registered in `docs/LONG_RUNNING.md`.

**Scaffolds:** the law's settings (A336, the choice now removed), the two weightings (A337), the census sample, five histories a start, rounds to
12 and the read rounds, the 300-second limit, the two weightings, one deviation from the newest choice, the crossing
reading on free readings (A334). **Advisor:** consulted before the freeze (`advisor/answer.md`); its changes adopted:
the second weighting by routes, the DEV arm, the sharper rung, separate per-history limits, the take log.
