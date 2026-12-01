# Does SHORT-TAKES with the meeting-rule take lay a two-layer stage? What stands

`TWO-TAKE-20261201-001`. An exploratory check, not frozen (`README.md`). Results in `out/`.

> **Referee R1: confirmed with fixes, no Block.** All 304 search results and all four saved replays reproduce.
> - **None of the 19 targets can be a whole stage** under SHORT-TAKES with the meeting-rule take, for every choice,
>   from any start with at most two holders. The referee's exhaustive chronology search finds that the four admitted
>   layouts each have one assignment of birth rounds and 64 of givers; all start from the same nine laws and meet the
>   same first-round refusal. A short proof gives the census exclusion: each cover keeping its law on three shared
>   members needs two start knots.
> - **Containment with outside laws under FLOOR0 is unresolved, and the search said nothing about it.** Its outside
>   mode admits every finite list of three-place laws by construction: every target holding can be a gift from an
>   unnamed outside parent in round 1.
> - Narrowings: the replay's scope (four saved witnesses; general replay has a naming fault past the first round), the
>   refusal's mechanism (the roster groups knots by whom they meet), the soundness control's coverage (5 to 20 knots;
>   48 histories made a gift), and the wording "SHORT-TAKES with the meeting-rule take". The LAY-TWO fold-in had transposed its
>   referee's counts (seven Narrowings, six Not-a-blocks).
> [Referee report](referee-R1/report.md) · `docs/CORRECTIONS.md`, 2026-12-01.

**Answer: none of the targets can be a whole stage; containment among other laws is unresolved.** Under SHORT-TAKES
with the meeting-rule take, the search's results were:

| Setting | 16-law layouts | 24-knot | 27-knot | 36-knot |
| --- | --- | --- | --- | --- |
| FLOOR0, outside laws allowed, census or any start | 16 of 16 (vacuous: the referee) | yes | yes | yes |
| FLOOR0, whole stage, census start | 0 of 16 | no | no | no |
| FLOOR0, whole stage, any start | 4 of 16 (one cover on its private members), with nine start knots | no | no | no |
| FLOOR1, every mode and start | 0 of 16 | no | no | no |

The outside-mode row holds for any list of three-place laws (every holding a gift from an unnamed outside parent), so
it shows nothing about these targets. The FLOOR1 none is LAY-TWO's: the last target birth makes a fresh distinction no
other target law holds. Under FLOOR0, the 27- and 36-knot whole stages are excluded because a distinction dealt loose
in the last round ends it with two holders (the referee).

**The replay.** Only whole-stage solutions specify every law of a history. The four saved witnesses are one per admitted
layout, each with exactly one cover on its private members; the referee finds 64 giver assignments per layout and one
chronology, so every alternative starts from the same laws. Each starts from nine of the 16 laws (not a census start,
which has at most five knots). Each makes the other seven in round 1 as joins of start knots whose 12 takes are all
given shared distinctions, with no rule take. **The engine departs from all four plans at round 1, for one reason.** The
roster groups knots by whom they meet: three disjoint groups of three start knots, each member owing one loose
distinction and holding exactly one. None is short, no shared distinction is given, and the engine makes three joins of
three loose distinctions: one planned, two outside the target. Six planned parent groups contain a pair that cannot
join, and the planned gifts need six start knots to give once and three to give twice. The conditions do not encode which groups the roster forms, or which members are therefore short.
(`out/replay_whole_0.json` to `_3.json`)

**What was not read or run.**
- No completion of outside laws was built or replayed. The outside-mode "solutions" are vacuous, so containment of the
  targets among other laws under FLOOR0 is unresolved, not excluded.
- `replay.py` compares only the saved first rounds; past round 1 its naming of fresh distinctions is incomplete (the
  referee's two-round control).
- The conditions were not refined by the roster's groups and shortness. That refinement is what the refusal points to.
- No forward run of SHORT-TAKES with the meeting rule's take was read for second layers.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The second layer under one take per birth | Impossible for these carriers (LAY-TWO, refereed) |
| The second layer under SHORT-TAKES with the meeting-rule take | **Not as a whole stage** (refereed). Among other laws under FLOOR0: unresolved. |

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
| Long-term goal: G18 | Obstruction learned (thin) | As whole stages the opening roster decides it; with other laws, open |

**Next step:** Research directions, selected #2 of the LAY-TWO list (the search over small carriers), on the
coordinator's order.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Add the roster's groups and shortness to the two-take conditions, then replay again | 3/3 | 2/3 | Encode groups as the engine forms them for whole-stage plans → a plan the engine follows, or none | Proposed |
| 2 | Which two-layer carriers one take per birth can lay (LAY-TWO's direction 2) | 3/3 | 3/3 | The coordinator's next step | Selected · started |

**Corrections:** LAY-TWO's referee folded in (commit 8090b3df0d): seven Narrowings and six Not-a-blocks, none a Block
(corrected; this line had them transposed). This study's referee folded in (`docs/CORRECTIONS.md`, 2026-12-01).
**Goals:** G18 checkpoint row added.
**Assumptions:** none added. A338 records that this study tests the two-take treatment; A230 and A336 are used.
**Scaffolds:**
- SHORT-TAKES with the meeting rule's take, a pairing of recorded settings (README, "how far it is tuned").
- The whole-stage plans' nine-knot starts, supplied by the solver.
- The necessary conditions, which omit the roster's groups.
**Advisor:** not consulted; the referee is the check.
