# Can births under the meeting rule lay a two-layer stage? What stands

`LAY-TWO-20261201-001`. An exploratory check, not frozen (`README.md`). Proofs in `proof.md`, results in `out/`.
> **Referee R1: confirmed with fixes, no Block.** The referee proves all 19 exclusions by hand. Its cover argument
> covers the 14 mixed layouts and the 24-knot carrier, which the search alone had covered: in a target of m covers the
> knots that take nothing and the outside first or second roles total exactly m, and each cover needs one; the
> earliest knot holding a shared member then has no earlier one to take from. It recounts all 152 searches and every
> control. **Narrowings:**
> - what the probes show: relaxing one take per birth admits every layout and the 24-knot carrier in the FLOOR0
>   conditions only; the 27- and 36-knot exclusions survive two takes, FLOOR1 excludes every target by itself (its last
>   target birth makes a distinction no other target law holds), and the descent also uses the strict order after the
>   second holder and the start bound;
> - the admitted later-dealing case has join parents of different ages, and with same-age parents it is excluded too;
> - the cores are inclusion-minimal in this encoding, not smallest; the carrier kinds are 149 form and kind rows (92
>   distinct kinds) of the capped archive;
> - four holders is not what every carrier needs (the 27-knot one has three everywhere);
> - earlier studies had run HOLD and CANCEL-WAIT with the meeting rule's take (OUTSIDE-TAKE's referee), though not
>   toward these targets.
> [Referee report](referee-R1/report.md) · [Cover argument](referee-R1/cover_argument.md) · `docs/CORRECTIONS.md`,
> 2026-12-01.

**Answer: no, for every target and in a family wider than asked.** No stage grown under the meeting rule contains the
laws of the advisor's 16-law two-layer stage, in any of its 16 layouts, or of the 24-, 27- or 36-knot carriers. This
holds as a whole stage and with any number of outside laws. For these carriers the forward searches' none now has a
reason. Other carriers of a fourth compatible triple are not covered. There is no order of births to replay.

**The family the none covers.**
- The law: taking rule MET (a birth takes at most one shared distinction), short members cancelled with offshoots,
  release, no fillers, FLOOR0 or FLOOR1. The choice of take is free: oldest, newest, by count, or every eligible take
  as a branch.
- The start: any start whose distinctions have one or two holders. This includes every census start and starts of
  any size. The number of rounds is unbounded.
- The stage: any grown stage that has the target's laws among its laws, whatever other laws it has.

| Target | Laws | How the none is shown | Whole stage | With outside laws |
| --- | ---: | --- | --- | --- |
| 36-knot carrier | 36 | Take count (Lemma 1, proved) and search | none | none |
| 27-knot carrier | 27 | Take count (Lemma 1, proved) and search | none | none |
| 16-law stage, the advisor's layout (each cover keeps its law on three shared members) | 16 | Theorem A (proved): a cover's three other laws pairwise share a distinction no other law holds, which needs two start knots or an outside holder; the start and take budget allows neither | none | none |
| 16-law stage, the all-private layout | 16 | Theorem B (proved): every leaf must take a shared distinction whose second holder is an earlier leaf, an endless descent | none | none |
| 16-law stage, the 14 mixed layouts | 16 | Exhaustive search (computed); proved by the referee's cover argument | none | none |
| 24-knot carrier (three covers of each layout) | 24 | Exhaustive search (computed); proved by the referee's cover argument | none | none |

The search (`roles.py`, z3) looks for birth rounds and holder roles that meet necessary conditions read from the engine:
- E1: a usable loose distinction is dealt if the next round completes, to a child of its holder;
- E2: one distinction from each parent;
- E3: at most one take, held at least twice at the start of the round, by no parent;
- E4: the fresh count;
- E5 in whole mode: a take's holder meets the parents, and a birth with no take had no candidate.
All 152 runs have no solution: 19 targets, two modes, two fresh counts, census and any start, no round bound
(`out/targets.json`). Every layout binds the top with every law needed (`out/binding16.json`), so none of the targets
is empty.

**The search could not miss a grown stage.** The engine's own records pass every condition. That covers the true roles
and rounds of 80 stages grown by `pm.py` (up to 40 laws and 36 takes, both modes, `out/controls_true_roles.json`). Grown
stages are found when solved freely:
- 129 random sub-collections of grown stages (`out/controls_subsets.json`);
- all 149 form and kind rows (92 distinct kinds) of the carriers the meeting rule grew in `OUTSIDE-TAKE-20261201-001`,
  as sub-collections (`out/controls_kinds.json`; the referee adds the four further rows of the completed panel);
- the paired-birth pattern to level 12;
- the whole newest-choice stages at round 8 on census entries 1598, 1565 and 1248, with up to 61 laws and 56 takes
  (`out/controls_pattern.json`).
The controls caught one encoding error before the targets were run (the saved outputs show only the final behaviour): E2 had been applied to two start knots sharing two
distinctions. As a check of a different kind, the conditions also exclude the six-law stock-take kind and the six-law
kind C6 from census starts, and admit the five-knot kind G5. Of these three, growth produced only G5 among its 92 kinds.

**What each none rests on** (`out/cores.json`: an inclusion-minimal set of condition families with no solution in this encoding, read on five
layouts, both modes and both fresh counts).
- The four layouts read that have a cover on its shared members (the advisor's among them), and the 24-knot carrier:
  E1, the counts of E2 to E4, and takes coming after the second holder.
- The all-private layout and the 27-knot carrier: the counts and the order of takes alone. E1 is not needed.

**Which settings carry it** (`out/probes.json`; probes of the necessary conditions, out mode, any start; not laws run
by the engine).

| Setting | 16-law layouts admitted | 24-knot | 27- and 36-knot |
| --- | --- | --- | --- |
| Registered: dealing in the next round, one take (FLOOR0 or FLOOR1) | 0 of 16 | no | no |
| Dealing in any later round, one take, FLOOR0 | 1 of 16: the advisor's layout (with join parents of different ages; excluded if they must be the same age, the referee) | no | no |
| Two takes per birth, next round, FLOOR0 | 16 of 16 (5 need an outside holder) | yes | no |
| Two takes, any later round, FLOOR0 | 16 of 16 | yes | no |
| Any of these under FLOOR1 | 0 of 16 | no | no |

So in the FLOOR0 conditions, relaxing one take per birth (A338) admits every layout and the 24-knot carrier. The 27-
and 36-knot exclusions survive two takes, and FLOOR1 excludes every target by itself: the last target birth makes a
fresh distinction no other target law holds (the referee). The descent also uses the strict order of a take after the
second holder and the bound on start knots. An admitted layout is a necessary condition met, not a growth found.

**What was not read or run.**
- No order of births exists in the family, so none was replayed through the engine.
- The probes' admitted cases were not replayed under SHORT-TAKES or CARRY. The coordinator asked that two-take laws
  not be opened before this report.
- Other two-layer carriers were not searched:
  - five-law and six-law covers, and carriers with unread distinctions;
  - joint constructions such as the 27-knot one on four crossing triples;
  - bindings on actual states not forced by crossing triples.
- Starts with a distinction held three times or more.
- The minimal cores for the 27- and 36-knot carriers in whole mode (the take count settles those).

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The tower on built structures | Stands at every height (TWO-STACK, refereed); unchanged |
| The tower's first layer made by growth | Made (OUTSIDE-TAKE, EVERY-TAKE); unchanged |
| The tower's second layer made by growth under the registered meeting rule, through the 16-law stage or the 24-, 27- or 36-knot carriers | **Impossible** (proved for all 19, the referee's cover argument for the 15 the search covered); other two-layer carriers not covered |
| Recursion | Not shown. The built tower of every height (6^h laws, 2^h holders) needs on average at least 3 − 6/2^h takes per law (0, 3/2, 9/4, 21/8 at heights 1 to 4), more with outside roles |

## Intuition (not evidence)

Two facts block these carriers. Both come from the order of births, not from a count of them.
- **Births are graded by round.** A loose distinction passes from a knot to its child in the next round. So the
  distinctions held by exactly two laws join laws one round apart, unless both are start knots. A cover on its shared
  members has three laws that pairwise share such a distinction, an odd cycle of three. A graph whose links all join
  neighbouring rounds has no odd cycle. This is the literature's characterization of bipartite graphs, by the absence of
  odd cycles (König, 1936). Only start knots or outside holders can close the cycle, and the take count has no room for
  enough of either.
- **A take needs an earlier second holder.** In the all-private layout every leaf must take one shared distinction, and
  the second holder of each is an earlier leaf that took one too. The chain has no first link: an infinite descent, in
  the sense of the literature's proof method of that name (Fermat).

In the 16-, 24- and 36-law targets the rung a second layer needs is a distinction held four times that earlier
births have already shared (the 27-knot carrier holds every distinction three times). That is the "return to blocks
already read" the earlier intuition named. Under one take per birth each cover needs its own starts or outside help to
close it, and the budget has room for neither.

Cheapest test: the necessary conditions with two takes per birth admit every layout, so replay SHORT-TAKES with the
meeting rule's take toward one admitted layout in the engine.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: an order of births laying the 16-law stage or the 24-knot carrier | **Status:** STOP (none, in a family wider than asked) | Two proofs and an exhaustive necessary-condition search, with the engine's own records as controls; referee pending |
| Local direction: the second layer by growth under the registered meeting rule | Closed for these carriers; the obstruction is named | One take per birth with dealing in the next round |
| Broader exploration: growth laws that lay a second layer | Unmapped beyond these settings | The probes admit every layout with two takes per birth under FLOOR0 |
| Long-term goal: G18 | Obstruction learned | The registered rule's settings, not growth as such, block these carriers |

**Next step:** Research directions. Selected: none. On the coordinator's instruction the two-take laws and the
takes-by-height question are reported here first, not opened.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Two takes per birth in the engine: SHORT-TAKES (a recorded setting) with the meeting rule's take, replayed toward a layout the conditions admit | 3/3: the first meeting-rule variant that could lay a second layer (prepared uniform addition already reaches the 36-knot carrier, TWO-STACK's referee) | 2/3: the conditions give a target and a history skeleton; the engine's groups decide | Build the start and history from a probe solution and replay it → a grown second layer, or the engine's first refusal | Proposed; the owner's or coordinator's choice, since it changes the law |
| 2 | Which two-layer carriers can one take per birth lay at all: the search over small two-layer carriers (five-law covers, unread distinctions, other crossing bindings) | 3/3: settles, within its stated size, whether the registered rule can make a second layer | 3/3: `roles.py` runs in seconds per carrier | Enumerate two-layer carriers up to a stated size → one the conditions admit (then replay), or none within the size | Proposed; the coordinator deferred "takes by height" |
| 3 | Dealing in a later round (HOLD, CANCEL-WAIT) for the advisor's layout | 2/3 | 2/3 | Replay a probe solution under HOLD with the meeting rule's take → grown, or refused | Proposed |
| 4 | Recursion read directly | 3/3 | 1/3 | Needs a rule for which readings count | Deferred |

**Corrections:** one before the study: the branching-takes decision's "other crossing bindings need six triples"
missed the 324 five-triple ones (Narrowing, commit 464cd6c31a). Referee R1's Narrowings and Not-a-blocks are folded in
(`docs/CORRECTIONS.md`, 2026-12-01).
**Goals:** G18 checkpoint row added.
**Assumptions:** A338 added (one take per birth and dealing in the next round, a scaffold of the registered rule). A336
is used.
**Scaffolds:**
- One take per birth and dealing in the next round (A338, A336). Probed in the FLOOR0 conditions: two takes admit every
  layout and the 24-knot carrier; the 27- and 36-knot exclusions survive; FLOOR1 excludes every target.
- The targets' layout: all 16 searched. The result is about every layout.
- Starts with at most two holders per distinction.
- The crossing reading that defines the targets (A334).
- The necessary conditions stand in for the engine. They admit more than the engine can make, so the none is exact and
  an admitted case is not a growth.
**Advisor:** its stock-take answer proposed this direction and the 16-law stage, and predicted by hand no order as a
whole stage. The prediction held, and the none is wider: with outside laws, in every layout. Its stated reason was not
the one found: the whole-stage case fails on the start count (the covers need eight start knots, the take count allows
four), all 16 laws
would take only in the hypothetical case with four outside roles, and the obstruction is the grading by round. Not consulted again before
this exploratory check; the referee is the check.
