# Which two-layer carriers can births under the meeting rule lay? What stands

`ANY-CARRIER-20261201-001`. An exploratory check, not frozen (`README.md`). Results in `out/`. **Referee pending.**
**The any-cover run on the four-triple layer is pending** (`pasch_any.py`, an hour's limit).

**Answer: none, within the stated size.** The size is every crossing two-layer carrier whose crossing triples are each
bound by a four-law cover. No such carrier lies in any stage grown under the registered meeting rule: one take per
birth, either fresh count, any choice of take, any start with at most two holders, any outside laws, any number of
rounds.

| Middle layer (minimal binding of the top) | Classes | Carriers read (four-law covers, up to relabelling) | Bind the top exactly | Meet the growth conditions |
| --- | ---: | ---: | ---: | ---: |
| Four triples | 1 | 112 | 112 | 0 |
| Five triples | 1 | 1,568 | 1,568 | 0 |
| Six triples | 15 | 11,136 on five classes; the other ten have none passing the take count | 11,136 | 0 |
| Seven or eight triples | 33 | none: the take count needs D ≥ 4m + 1 members, more than 27 | | |

- **Why the family is finite.** In a four-law cover every used member is held twice, so m covers on D members need
  12m − 2D takes, against at most 4m − 2 (LAY-TWO's Lemma 1, refereed). Hence D ≥ 4m + 1. The 27 read distinctions
  allow m ≤ 6, and within a class the count removes most ways of sharing members between covers.
- **Minimal bindings and minimal covers are one table**, as the advisor noticed: 37,800 minimal sets, 54 / 324 /
  8,370 / 28,728 / 324 of sizes 4 to 8, in 50 classes (`out/minimal.json`). So a four-law cover is the smallest raw
  cover exactly as a four-triple binding is the smallest middle layer.
- **The check is LAY-TWO's search in its weakest setting** (outside laws allowed, any start, FLOOR0). All 12,816 have
  no solution, and none ran out of time (`out/enumerate4_*.log`). The check's soundness rests on LAY-TWO's engine
  controls and referee.
- **Covered as special cases:** LAY-TWO's 16 layouts (four triples, the two covers through each block sharing one
  member) and its 24-knot carrier (six triples).

**What was not read or run.**
- Covers with five or more laws: 324 five-law and 37,422 larger minimal covers per triple. The grown first layers are
  mostly of these kinds: G5, the named grown first layer, is a five-law cover. The any-cover run on the
  four-triple layer is pending; on all 27 triples the combined model did not finish in 25 minutes.
- Joint constructions, where no crossing triple has its own cover, such as the 27-knot carrier.
- Laws outside the 27 read distinctions, and bindings on actual states not forced by crossing triples.
- Other growth settings: two takes (TWO-TAKE), later dealing.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| A second layer built from the smallest pieces (four-law covers) under the registered meeting rule | **None can be grown**, on any middle layer (computed, every class) |
| A second layer from larger covers, like the five-law kind growth makes | Not read; the four-triple case is running |

## Intuition (not evidence)

A four-law cover has no slack: each member it uses is held exactly twice. A second layer stacks covers on shared
blocks, and every extra holding of a shared member is a take. The take count needs at least 4m + 1 distinct members for
m covers of six members each, so covers can share only about two members apiece. Growth's round grading and the order
of takes then close even that door. The
first layers growth does make are five-law covers with members held only once. Those loose ends are where a second
layer would have to find its takes, so the five-law family is the one to read next.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: carriers built from four-law covers | **Status:** STOP (none within the stated size) | 12,816 carriers, every class the take count allows |
| Local direction: which carriers one take per birth can lay | Narrowed | Larger covers, the kind growth makes, remain |
| Long-term goal: G18 | Obstruction learned | The smallest two-layer pieces cannot be grown under the registered rule |

**Next step:** Research directions.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Five-law covers on the four-triple layer (the grown G5 kind), enumerated up to relabelling | 3/3: the covers growth actually makes | 2/3: about 4 × 10^5 classes before pruning; needs canonical augmentation, or the pending any-cover run | Fold in the pending run → a carrier to replay, or none on the four-triple layer | Running (any-cover run) |
| 2 | The two-take conditions refined by the roster's groups and shortness (TWO-TAKE's #1) | 3/3 | 2/3 | Encode the groups → a plan the engine follows, or none | Proposed |
| 3 | A hand proof for every direct-cover carrier, generalizing the referee's cover argument | 2/3 | 2/3 | Charge non-taking knots and outside roles per cover → a proof, or a carrier where the charge fails | Proposed |

**Corrections:** none.
**Goals:** G18 checkpoint row added.
**Assumptions:** none added. A334 (crossing reading), A336 and A338 are used.
**Scaffolds:**
- One take per birth and next-round dealing (A338, A336).
- Four-law covers: the stated size, not a property of the model.
- The crossing reading (A334).
- Starts with at most two holders.
**Advisor:** its observation that the two layers use one table (stock-take consultation) is what made the middle layers
enumerable; not consulted again. The referee is the check.
