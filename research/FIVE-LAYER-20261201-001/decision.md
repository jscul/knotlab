# Can births under the meeting rule lay a second layer on five middle triples with larger covers? What stands

`FIVE-LAYER-20261201-001`. An exploratory check, not frozen (`README.md`). Results in `out/`.

> **Referee R1: confirmed with fixes, no Block.** The referee recounts the covers (uncapped), the search and both
> relabelling classifications. Its own growth checker rejects every one of the 2,268 distinct surviving carriers. It
> also shows why the survivors fail: each has two choices of seeded blocks, and requiring outside holders of seeded
> members to follow both early holders excludes all 72,576 choices.
> - **Units:** 350,016 rows are 13,582 distinct carriers; 36,288 surviving rows are 2,268.
> - **Domains:** C1 as printed needs at least two complete three-place laws, C3 intact covers; C2 holds for any set.
> - **Sampling:** the 200-carrier cross-check drew uniformly from the first 200,000 of the 313,728 seeding failures
>   (the referee repeats it uniformly over all of them, and on the survivors, with the same result).
> - **The family's wording:** the exclusion is for a second layer whose directly covered triples themselves bind the
>   top; a mixture whose covered triples do not suffice lies outside it.
> [Referee report](referee-R1/report.md) · `docs/CORRECTIONS.md`, 2026-12-02.

**Answer: none.** No crossing two-layer carrier on the five-triple minimal middle layer, with any direct covers, lies
in a stage grown under the registered meeting rule. That rule is one take per birth with a loose distinction dealt in
the next round. The answer holds for either fresh count, any choice of take, any start with at most two holders, any
outside laws and any number of rounds. With the ANY-CARRIER referee's proof for the other middle sizes, it closes the
direct-cover family: **no crossing two-layer carrier whose directly covered middle triples bind the top can be grown
under the registered rule.**

| Stage of the search | Count |
| --- | ---: |
| Cover choices tried, level by level (up to relabelling) | 205; 126,477; 118,464,885; 71,627,292; 9,754,944 |
| Complete carriers passing C1 (take count) and C2 (chronology) | 350,016 rows (13,582 distinct carriers) |
| Of these, failing C3 (seeded blocks) | 313,728 |
| Passing all three, sent to the growth conditions (`roles.py`) | 36,288 rows (2,268 distinct carriers) |
| Meeting the growth conditions | **0** (36,288 rejected, none undecided) |
| Cross-check: C3 failures sampled (seed 20261201, uniform over the first 200,000 failure rows) and sent to `roles.py` | 200, all rejected |

The search ran to the end in 1,848 seconds, not cut. The growth check of the survivors took about two and a half hours
(`out/dfs5.log`, `out/dfs5.json` with the first 2,000 survivors).

- **The three conditions are necessary.** C1 (LAY-TWO's Lemma 1, for at least two complete three-place laws) and C2
  (ANY-CARRIER's referee, for any set of laws) are proved. C2 holds on every engine-grown stage tried (300 stages,
  `out/ctl_peel.json`; the sub-collection passes follow by heredity, and the referee replays C1 directly). C3 is the
  ANY-CARRIER referee's two-block argument for intact covers, and the 200-carrier sample is a check of it against the
  full conditions.
- **The covers are complete.** All 37,800 minimal covers were enumerated by brute force up to size eight
  (`out/covers.json`), matching ANY-CARRIER's counts; the referee's uncapped recount confirms none is larger. A non-minimal cover contains a minimal one, so the family covers every direct cover.
- **The relabelling is complete.** Each cover is reduced only over the blocks no earlier cover touches, so every carrier
  has a representative that is reached.

**What was not read or run.**
- Joint constructions, where the directly covered triples do not bind the top by themselves (the 27-knot carrier has
  its own exclusion, LAY-TWO).
- Bindings that need laws outside the 27 read distinctions or restrictions on actual states from other laws (outside
  laws in a containing stage are allowed).
- Other growth laws (two takes, later dealing) and starts with a distinction held three times or more.
- No hand proof of the five-triple case; the result is computed.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| A tower made by growth under the registered meeting rule, through any crossing carrier with a cover per triple | **None** (computed for five triples; proved for the other sizes by the ANY-CARRIER referee) |
| A tower through joint constructions, or under another law | Not covered |

## Intuition (not evidence)

A third or later holder of a distinction has taken it, and a birth takes at most once. A loose distinction passes from
a knot to its child in the next round. Those two facts make a second layer pay for every shared block twice: the covers
that meet in it must each supply or take its members. On five triples the seeded-block test removes 313,728 rows. Each
of the other 36,288 allows two choices of seeded blocks, and requiring the outside holders of seeded members to come
after both early holders excludes both (the referee). The larger covers that fill the gap use members other covers have
already seeded, and those uses cost takes their laws do not have.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: five middle triples, any direct covers | **Status:** STOP (none, complete) | 36,288 survivors of three necessary tests, all rejected; the search ran to the end |
| Local direction: direct-cover carriers under the registered rule | Closed | Every middle size now excluded |
| Long-term goal: G18 | Obstruction learned | The registered rule's one take per birth and next-round dealing cannot pay for a second layer whose directly covered triples bind the top |

**Next step:** Research directions, from the advisor (below, to be added after its consultation).

**Corrections:** this study's referee folded in (Narrowings on units, condition domains, sampling, the explanation and the family's wording; `docs/CORRECTIONS.md`, 2026-12-02).
**Goals:** G18 checkpoint row added.
**Assumptions:** none added. A334, A336 and A338 are used.
**Scaffolds:**
- One take per birth and next-round dealing (A338, A336).
- The crossing reading and direct covers (A334).
- Starts with at most two holders.
**Advisor:** consulted after the close for the next directions (the owner's request of 2026-12-01).
