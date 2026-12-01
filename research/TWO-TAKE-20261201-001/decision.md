# Does the recorded two-take treatment lay a two-layer stage under the meeting rule? What stands

`TWO-TAKE-20261201-001`. An exploratory check, not frozen (`README.md`). Results in `out/`. **Referee pending.**

**Answer: not shown. The engine refuses the only plans that could be replayed, at round 1.** Under SHORT-TAKES with the
meeting rule's take, the necessary conditions do have solutions, unlike under one take per birth:

| Setting | 16-law layouts | 24-knot | 27-knot | 36-knot |
| --- | --- | --- | --- | --- |
| FLOOR0, outside laws allowed, census or any start | 16 of 16 | yes | yes | yes |
| FLOOR0, whole stage, census start | 0 of 16 | no | no | no |
| FLOOR0, whole stage, any start | 4 of 16 (one cover on its private members), with nine start knots | no | no | no |
| FLOOR1, every mode and start | 0 of 16 | no | no | no |

The 27- and 36-knot carriers, excluded under one take per birth by the take count, meet the conditions here, since a
given distinction is not a rule take. The FLOOR1 none is LAY-TWO's: the last target birth makes a fresh distinction no
other target law holds.

**The replay.** Only whole-stage solutions specify every law of a history, so only they can be replayed. There are four,
one per layout with exactly one cover on its private members. Each starts from nine of the 16 laws (not a census start,
which has at most five knots). Each makes the other seven in round 1 as joins of start knots whose 12 takes are all
given shared distinctions, with no rule take. **The engine departs from all four plans at round 1, for one reason.** Its
roster forms three groups of three start knots, each start knot in exactly one group. No member owes more than it holds,
so none is short, no shared distinction is given, and it makes three joins of three loose distinctions. The plans need
givers that are short: each of nine start knots gives one or two shared distinctions, so each would have to be in two or
three groups. The conditions do not encode which groups the roster forms, or which members are therefore short.
(`out/replay_whole_0.json` to `_3.json`)

**What was not read or run.**
- The outside-law solutions, the only ones from census starts and for the 24-knot carrier, were not replayed. They fix
  the roles that outside laws play, not the outside laws themselves, so they do not specify a history.
- The conditions were not refined by the roster's groups and shortness. That refinement is what the refusal points to.
- No forward run of SHORT-TAKES with the meeting rule's take was read for second layers.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The second layer under one take per birth | Impossible for these carriers (LAY-TWO, refereed) |
| The second layer under the recorded two-take treatment | Not excluded by the conditions, and not grown. The only fully specified plans need short members the engine's roster does not make. |

## Intuition (not evidence)

A two-take treatment can supply the extra holdings a second layer needs only through short members, and a member is
short only when the roster puts it in more groups than it has loose distinctions. The conditions bound what each birth
holds, but the roster decides which births happen. The engine's refusal is the roster: nine start knots whose loose
distinctions pair off into three groups of three leave nobody short.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: replay a solution of the two-take conditions | **Status:** STOP at the engine's first refusal (round 1, no short member) | Four whole-stage plans, one departure each |
| Local direction: a second layer under SHORT-TAKES with the meeting rule's take | Open | The conditions admit every target with outside laws; no plan with outside laws is specified |
| Long-term goal: G18 | Obstruction learned (thin) | Under the two-take treatment the barrier moves from the holdings to the roster |

**Next step:** Research directions, selected #2 of the LAY-TWO list (the search over small carriers), on the
coordinator's order.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Add the roster's groups and shortness to the two-take conditions, then replay again | 3/3 | 2/3 | Encode groups as the engine forms them for whole-stage plans → a plan the engine follows, or none | Proposed |
| 2 | Which two-layer carriers one take per birth can lay (LAY-TWO's direction 2) | 3/3 | 3/3 | The coordinator's next step | Selected · started |

**Corrections:** LAY-TWO's referee folded in (commit 8090b3df0d): six Narrowings and seven Not-a-blocks, none a Block.
**Goals:** G18 checkpoint row added.
**Assumptions:** none added. A338 records that this study tests the two-take treatment; A230 and A336 are used.
**Scaffolds:**
- SHORT-TAKES with the meeting rule's take, a pairing of recorded settings (README, "how far it is tuned").
- The whole-stage plans' nine-knot starts, supplied by the solver.
- The necessary conditions, which omit the roster's groups.
**Advisor:** not consulted; the referee is the check.
