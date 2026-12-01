# When grown bound triples share exactly one block under the newest choice: what stands

`ONE-BLOCK-20261201-001`. An exploratory check, not frozen (`README.md`). Results are in `out/`.

> **Referee R1: confirmed with fixes, no Block.** All 1,288 archived readings reproduce, and the referee read the 116
> wider stages. The sign appears at round 8 on **15** of 232 continuing starts: census entry 1565, at 68 distinctions,
> was outside the first reading. All 15 carry the same pattern of paired births. Two start laws (a,b,c), (b,u_0,v_0),
> then (a,u_0,u_1), (a,v_0,v_1), then at every level t the laws (u_{t-1}, v_{t-2}, u_t) and (v_{t-1}, u_{t-2}, v_t).
> At level r it supplies exactly 2(r−6)²(r−7) sign pairs. **The referee proves that this pattern, isolated, can never
> supply a fourth compatible crossing triple at any finite length.** A third is attained from level 12. On the whole
> grown stages a binding would need two jointly placeable sign-bearing blocks, which no sign stage has. Using actual
> states, every tested grouping allows an equal top word. Narrowings: the denominators, the scope of "no second
> layer", the pair anatomy and the minimum binding sizes. [Referee report](referee-R1/report.md) · [The all-length
> argument](referee-R1/pattern.md) · `docs/CORRECTIONS.md`, 2026-12-01.

**Answer: the six-round none was about six rounds, but the second layer still does not form.** Under the registered
meeting rule (newest choice), two bound triples sharing exactly one block with the other four blocks apart (the sign)
first appear at round 8. They do so on 14 of the 231 starts read there (15 of 232 once the wider stages are read, the
referee), among the 245 census starts that carry a first layer by round 6. Every binding one layer up needs this sign, so it is the first step toward a second layer. The second
step never comes:
- on the 56 capped newest-choice stages with the sign, plus six changed-release stages, no set of crossing strict
  triples binds the top on otherwise free readings;
- the largest set of crossing triples that fit together on one grouping through a sign pair has three triples (29 of
  the 56, and four of the six), and two on the rest;
- every crossing binding needs at least four triples, and using all nine readings needs at least five.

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
  Two offshoots per round give the paired laws above (the referee). By themselves they admit at most three compatible
  triples at any length. It is not the bare chain (f_{t−1}, f_{t−3}, f_t), which has no sign pair at any length from 7
  to 40 laws (the referee filled the eight lengths I skipped).
- **What the earlier none rested on.** On the six-round sample, 3,208,272 pairs share exactly one whole block. In
  2,811,817 of them (87.64%) the individually needed laws agree. The nearest misses share one distinction in their
  other blocks (1,156 pairs). Across all such pairs the most-held shared distinction has 2 to 20 holders. A distinction
  belongs to every such overlap on 712 of 1,818 contributing stages; on 1,106 the intersection is empty (`out/pairs_anatomy.json`, `out/shared_holders.json`).
- **The searches can see a hit.** On the 36-knot two-layer stage, the seeded search finds 128 binding sets and six
  compatible triples. On two hand-placed copies of the five-knot stage sharing a block, it finds 8 sign pairs, two
  compatible triples and no binding set, as expected.

**What was not read or run.** 116 stages over the reader's 63 distinctions (rounds 8 to 12). Rounds past 12. The other
forms and the other census starts. The 24-knot two-layer control in the seeded search (its 28,606 triples make the pair
scan too slow); the plain screen and exact check cover it in `OUTSIDE-TAKE-20261201-001`.

## Background check after the referee (computed; not frozen, not refereed; cut at 90 minutes)

On the coordinator's go-ahead: rounds 13 to 16 on the 15 starts with the sign, the 116 wider stages, and rounds 7 to 12
under the other four forms on their own first-layer starts (`gen_stages2.py`, `wide_reader.py`, the referee's reader
widened to 127 distinctions and checked against it on 60 of 60 stages; `out/bg/`; `screen_bg.py`, `out/screen_bg.json`).
The 90-minute cut left part unread: of the stages generated, these were read:

| Form | Stages generated | Read | Starts with the sign | Second-layer binding sets | Most compatible triples through a sign |
| --- | ---: | ---: | --- | ---: | ---: |
| MN, rounds 13 to 16 | 60 | 35 | 13 of the 15 (the others not reached) | 0 | 3 |
| MN, wider stages of rounds 8 to 12 | 116 | 116 | as the referee found | 0 | 3 |
| N1, newest with a fresh distinction at every birth | 1,566 | 838 | 16 (the 15 and census entry 1802) | 0 | 3 |
| MO, oldest | 174 | 89 | none | | |
| MC, by count | 354 | 176 | none | | |
| M1, oldest with a fresh distinction at every birth | 174 | 91 | none | | |

- **The count runs on exactly as the referee's formula says:** 588, 896, 1,296 and 1,800 sign pairs at rounds 13 to
  16, which is 2(r−6)²(r−7). So through round 16 every sign on these stages comes from the paired-birth pattern.
- **No second layer through round 16.** All 106 sign stages searched finish with no binding set and at most three
  compatible crossing triples through a sign, as the referee's proof requires.
- **The pattern belongs to the newest choice, under both fresh counts.** It appears under N1 on the same starts, plus
  one. On the stages read it never appears under the oldest or by-count choice. About half of those stages were not
  read before the cut, so "never" holds only on what was read.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The first step toward a second layer (two bound triples sharing exactly one block, the rest apart) | **grown** from round 8 under the registered rule, on 14 of 231 starts read that carry a first layer, as one pattern in lockstep |
| The second layer | **not grown**: no set of crossing strict triples binds the top on otherwise free readings on the tested histories through round 12; the pattern that grows the sign can never supply a fourth compatible triple, at any length (the referee's proof) |

## Intuition (not evidence)

The smallest binding pattern one layer up is the parity check of length three on two readings per block (000, 011,
101, 110). It needs four triples, any two meeting in exactly one block: six meetings (the literature's Pasch configuration). The grown sign comes from
one repeating sub-pattern that adds pairs as it lengthens (8, 36, 96, ...), yet never closes three meetings into a
fourth triple. Read this way, growth here makes chain-like repetition one layer up, and the second layer needs all six meetings.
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
| 1 | Isolate the sub-pattern that grows the sign in lockstep, and ask why it never gives a fourth compatible triple | 3/3 | 3/3 | Done by the referee: the paired births, at most three at any length | Settled by the referee |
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
