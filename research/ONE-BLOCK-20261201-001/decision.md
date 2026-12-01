# Grown bound triples that share exactly one block: what stands

`ONE-BLOCK-20261201-001`. An exploratory check, not frozen (`README.md`). Results are in `out/`. Referee pending.

**Answer: the six-round none was about six rounds, but the second layer still does not form.** Under the registered
meeting rule (newest choice), two bound triples sharing exactly one block with the other four blocks apart (the sign)
first appear at round 8. They do so on 14 of the 231 starts read there, among the 245 census starts that carry a first
layer by round 6. Every binding one layer up needs this sign, so it is the first step toward a second layer. The second
step never comes:
- on all 62 stages with the sign, no set of crossing bound triples binds the top;
- the largest set of crossing triples that fit together on one grouping through a sign pair has three triples (33
  stages), and two on the rest;
- binding needs four (the parity pattern) or five (holding all nine readings).

| Round | MN stages read (of 232) | Not read (over 63 distinctions) | Stages with the sign | Sign pairs per stage |
| --- | ---: | ---: | ---: | --- |
| 7 | 232 | 0 | 0 | |
| 8 | 231 | 1 | 14 | 8 |
| 9 | 220 | 12 | 13 | 36 |
| 10 | 220 | 12 | 13 | 96 |
| 11 | 189 | 43 | 8 | 200 |
| 12 | 184 | 48 | 8 | 360 |

The changed-release history on census entry 1297 has the sign from round 6 (10 pairs) and from round 8 on (883 to
5,860 pairs). It too never has more than three compatible crossing triples, and no binding set.

- **One pattern, grown in lockstep.** Every one of the 14 starts first shows the sign at round 8. The number of sign
  pairs per stage then runs 8, 36, 96, 200, 360 on every start read that far, at stage sizes 35 to 62. That is the
  signature of a single repeating sub-pattern grown the same way on each start (A333), not of independent events.
  Which sub-pattern it is has not been isolated. It is not the bare chain (f_{t−1}, f_{t−3}, f_t), which has no sign
  pair at any length from 7 to 40 laws.
- **What the earlier none rested on.** On the six-round sample, 3,208,272 pairs share exactly one whole block. In 88%
  the two triples have the same needed laws and differ only by interchangeable members of the other blocks. The
  nearest misses share one distinction in their other blocks (1,156 pairs). Across all such pairs the most-held shared
  distinction has 2 to 20 holders, so no single hub explains the overlap (`out/pairs_anatomy.json`, `out/shared_holders.json`).
- **The searches can see a hit.** On the 36-knot two-layer stage, the seeded search finds 128 binding sets and six
  compatible triples. On two hand-placed copies of the five-knot stage sharing a block, it finds 8 sign pairs, two
  compatible triples and no binding set, as expected.

**What was not read or run.** 116 stages over the reader's 63 distinctions (rounds 8 to 12). Rounds past 12. The other
forms and the other census starts. The 24-knot two-layer control in the seeded search (its 28,606 triples make the pair
scan too slow); the plain screen and exact check cover it in `OUTSIDE-TAKE-20261201-001`.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The first step toward a second layer (two bound triples sharing exactly one block, the rest apart) | **grown** from round 8 under the registered rule, on 14 of 231 starts read that carry a first layer, as one pattern in lockstep |
| The second layer | **not grown** through round 12: never more than three compatible crossing triples, and binding needs four |

## Intuition (not evidence)

The smallest binding pattern one layer up is the parity check of length three on two readings per block (000, 011,
101, 110). It needs four triples, any two meeting in exactly one block: a square of meetings. The grown sign comes from
one repeating sub-pattern that adds pairs as it lengthens (8, 36, 96, ...), yet never closes three meetings into a
fourth triple. Read this way, growth here makes line-like repetition one layer up, and the second layer needs a square.
This echoes the earlier finding that one rule repeated along a chain gives repetition, not a tower (A333). Cheapest
test: isolate the sub-pattern that makes the sign at round 8, and ask what single added law would supply a fourth
compatible triple.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This check: the sign through round 12 | **Status:** STOP (sign grown; second layer not) | 62 sign stages searched exhaustively |
| Local direction: the tower made by growth | Narrowed | The missing step is now a fourth compatible triple, not the sign |
| Long-term goal: G18 | Obstruction learned | Under the meeting rule growth reaches the first step toward a second layer, not the second |

**Next step:** Research directions.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Isolate the sub-pattern that grows the sign in lockstep, and ask why it never gives a fourth compatible triple | 3/3 | 3/3 | Take start 1598 at round 8; find the least set of laws carrying the eight sign pairs → its growth law and a proof or a counterexample for the fourth triple | Proposed |
| 2 | Read past 63 distinctions and past round 12 on the 14 sign starts | 2/3 | 2/3 | Extend the reader to wider masks; run to round 16 → a fourth compatible triple, or none | Proposed |

**Corrections:** none. The outside-take study's "on every stage, no two bound triples share exactly one block" was
already scoped to the six-round sample by its referee.
**Goals:** G18 checkpoint row added.
**Assumptions:** none added. A333 and A334 are used.
**Scaffolds:**
- The law and its settings (A336).
- The 245 starts selected by the six-round first layer.
- Rounds to 12.
- The reader's 63-distinction cap.
- The crossing reading on free readings.

**Advisor:** not consulted. This was an exploratory background check, and no prediction was frozen.
