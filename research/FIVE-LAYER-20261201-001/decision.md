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
| A tower made by growth under the registered meeting rule, through any crossing carrier whose directly covered triples bind the top | **None** (computed for five triples; proved for the other sizes by the ANY-CARRIER referee) |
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

**Next step:** Research directions, from the advisor (Fable 5.2, consulted after the close at the owner's request;
`docs/ADVISOR_HIVEMIND.md`, 2026-12-01). Its table, as it gave it (Payoff: expected outcome, then a positive):

| # | Direction (the advisor's) | Payoff | Concreteness | First step → stop when |
| --- | --- | --- | --- | --- |
| 1 | The co-knotted-pair rule's own tower: a third layer, and which laws are needed | 2/3; 3/3 if it holds at every height | 3/3 | Substitute the seven-law first layer once more (343 laws on 81 distinctions), look for an order from one founder in which every birth keeps a pair → an induction for every height, or the first refusal at height three |
| 2 | Recursion as a property of the law: a law that lays the cover of each of its own births | 2/3; 3/3 if proved for pair-keeping | 2/3 | Tabulate birth kinds (received, taken, kept pair, fresh) against the 49 recorded births → a kind closed under covers, or none |
| 3 | What a law must allow: old shared distinctions per birth, by height (G18) | 2/3; 3/3 if "layers ≤ takes" is proved | 3/3 | Write the count as a lemma; run the two-take conditions on a 64-law three-layer carrier → each cell proved, computed or open |
| 4 | The weighting of pair growth's layers from one founder (G17) | 1/3; 3/3 if two layers appear | 3/3 | Sample the registered proposal at its closing biases → a share for one layer, a bound for two |
| 5 | Forward runs of SHORT-TAKES with the meeting-rule take | 1/3; 3/3 if a fourth compatible triple appears | 3/3 | A seeded sample under both fresh counts → a fourth compatible triple, or histories ending before 16 laws |
| 6 | One-take leftovers (joint constructions, unread distinctions) | 0–1/3 | 2/3 | Stop |

**The thread's checks of the advisor's answer.**
- **Its main point holds in the record.** The TWO-STACK referee (`referee-R1/growth_notes.md`, "Single-founder controls")
  verified a legal order of 49 births from one founder under the co-knotted-pair rule (GROW-COUNT's recorded law). The
  stage has a seven-law direct cover on each of seven crossing triples and exactly the six unequal top words, and all
  49 prefixes are faithful. Only 12 of the 49 laws are needed at the top, and its frequency was not measured. (Read,
  not rerun.) Lesson 12.3, its rungs table and the G18 rows say "growth making two layers from a small start" is not
  shown; that holds only under the standard "every law of the grown stage needed". Under the containment standard of
  these studies, the 49-law stage holds a two-layer binding. The owner and coordinator should decide which standard the
  rung uses.
- **Checked by arithmetic:** the pair rule's seven-law first layer has holders 3, 4, 4, 2, 3, 2, 1, 1, 1, so six
  third-or-later holdings against the five Lemma 1 allows under one take per birth. So that first layer is outside the
  meeting rule's reach, as the advisor says.
- **Checked in the code:** the LAY-TWO two-take probe (`roles.py`, the count of received places) gives every born law
  at least one received place, so "two takes" there means one received and two taken. The probe is narrower than its
  name.
- **Already folded in:** the C3 cross-check's sample frame (the referee's fix).
- **Not checked:** the renaming that makes the 49-law stage the first layer substituted into itself, the claim that
  pair-keeping survives substitution, and the count (3 − k)n ≤ 2D − 2k behind direction 3. These are the advisor's,
  by hand, unverified.

**Corrections:** this study's referee folded in (Narrowings on units, condition domains, sampling, the explanation and the family's wording; `docs/CORRECTIONS.md`, 2026-12-02).
**Goals:** G18 checkpoint row added.
**Assumptions:** none added. A334, A336 and A338 are used.
**Scaffolds:**
- One take per birth and next-round dealing (A338, A336).
- The crossing reading and direct covers (A334).
- Starts with at most two holders.
**Advisor:** consulted after the close for the next directions (the owner's request of 2026-12-01); its table and the
thread's checks are above.
