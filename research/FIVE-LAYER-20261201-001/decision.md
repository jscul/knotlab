# Can births under the meeting rule lay a second layer on five middle triples with larger covers? What stands

`FIVE-LAYER-20261201-001`. An exploratory check, not frozen (`README.md`). Results in `out/`. **Referee pending.**

**Answer: none.** No crossing two-layer carrier on the five-triple minimal middle layer, with any direct covers, lies
in a stage grown under the registered meeting rule. That rule is one take per birth with a loose distinction dealt in
the next round. The answer holds for either fresh count, any choice of take, any start with at most two holders, any
outside laws and any number of rounds. With the ANY-CARRIER referee's proof for the other middle sizes, it closes the
direct-cover family: **no crossing two-layer carrier whose middle triples each have their own cover can be grown under
the registered rule.**

| Stage of the search | Count |
| --- | ---: |
| Cover choices tried, level by level (up to relabelling) | 205; 126,477; 118,464,885; 71,627,292; 9,754,944 |
| Complete carriers passing C1 (take count) and C2 (chronology) | 350,016 |
| Of these, failing C3 (seeded blocks) | 313,728 |
| Passing all three, sent to the growth conditions (`roles.py`) | 36,288 |
| Meeting the growth conditions | **0** (36,288 rejected, none undecided) |
| Cross-check: C3 failures sampled (seed 20261201) and sent to `roles.py` | 200, all rejected |

The search ran to the end in 1,848 seconds, not cut. The growth check of the survivors took about two and a half hours
(`out/dfs5.log`, `out/dfs5.json` with the first 2,000 survivors).

- **The three conditions are necessary.** C1 and C2 are proved (LAY-TWO's Lemma 1 and ANY-CARRIER's referee) and hold
  on every engine-grown stage tried (300 stages, 1,500 sub-collections, `out/ctl_peel.json`). C3 is the ANY-CARRIER
  referee's two-block argument, and the 200-carrier sample is a check of it against the full conditions.
- **The covers are complete.** All 37,800 minimal covers were enumerated by brute force (`out/covers.json`), matching
  ANY-CARRIER's counts. A non-minimal cover contains a minimal one, so the family covers every direct cover.
- **The relabelling is complete.** Each cover is reduced only over the blocks no earlier cover touches, so every carrier
  has a representative that is reached.

**What was not read or run.**
- Joint constructions (no middle triple with its own cover), such as the 27-knot carrier.
- Laws outside the 27 read distinctions, and bindings on actual states not forced by crossing triples.
- Other growth laws (two takes, later dealing) and starts with a distinction held three times or more.
- No hand proof of the five-triple case; the result is computed.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| A tower made by growth under the registered meeting rule, through any crossing carrier with a cover per triple | **None** (computed for five triples; proved for the other sizes by the ANY-CARRIER referee) |
| A tower through joint constructions, or under another law | Not covered |

## Intuition (not evidence)

Each extra holding of a distinction is a take, and a birth takes once. A loose distinction passes from a knot to its
child in the next round. Those two facts make a second layer pay for every shared block twice: the covers that meet in
it must each supply or take its members. On five triples the take count leaves just enough slack that some carriers
pass the first two tests, but then the four-law covers among them have no blocks left to seed. The larger covers that
fill the gap use members already seeded by others, which costs takes their laws do not have.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: five middle triples, any direct covers | **Status:** STOP (none, complete) | 36,288 survivors of three necessary tests, all rejected; the search ran to the end |
| Local direction: direct-cover carriers under the registered rule | Closed | Every middle size now excluded |
| Long-term goal: G18 | Obstruction learned | The registered rule's one take per birth and next-round dealing cannot pay for a second layer |

**Next step:** Research directions, from the advisor (below, to be added after its consultation).

**Corrections:** none.
**Goals:** G18 checkpoint row added.
**Assumptions:** none added. A334, A336 and A338 are used.
**Scaffolds:**
- One take per birth and next-round dealing (A338, A336).
- The crossing reading and direct covers (A334).
- Starts with at most two holders.
**Advisor:** consulted after the close for the next directions (the owner's request of 2026-12-01).
