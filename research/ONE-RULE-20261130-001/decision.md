# The tower with one reading rule: what stands


> **Referee R1: confirmed with fixes, no Block** ([report](referee-R1/report.md)). The first hit replays (5,130 and
> 5,115,636 states, the same four laws, the knot checker passes) and all 122 archived hits need a birth (100 from the
> round read, 22 inherited; 100 distinct triples). **Every hit is one four-knot arrangement:** one knot holds a, b, c,
> each of which shares a second knot with its own pair, and each block is one pair with the next distinction in a cyclic
> order. If all three majorities were 1 the first knot's law would break, so the four laws alone exclude 000 and 111,
> and growth supplied one of the four. The same four laws given as eight fixed clauses pass the same tests. **The strict
> control leaves nothing, by necessity:** on every finite connected system of not-all-equal laws with at most two
> holders per distinction and a loose distinction, blocks holding at most one place of any knot always let both 000 and
> 111 occur (proved, and zero of 181,072,931 strict candidates on the 130 stages). Block parity's "none" is forced too:
> three disjoint parities always take all eight words on such stages. **Narrowings:** growth supplied a necessary law of
> a four-knot arrangement, not a new layer; O2's "none with only start laws" holds on the archived stages only (three
> unarchived five-knot starts of the same sample carry a qualifying triple before growth); the run continued past the
> first hit to its time limit (106 and 105 starts, a non-prefix sample); persistence holds by the projection argument, and
> locality at new knots is a separate check.
`ONE-RULE-20261130-001`. Frozen in commit aeb09409b9. Results are in `out/`, with the replay in `post/`. Referee pending.

**Answer: yes. Ordinary growth binds block majorities by not-all-equal with a birth's law needed.** It does so already on
the first census start read.

**The first hit** (census start 0, which has three knots, (0,1,2), (0,3,4) and (1,5,6)). After one round of ordinary
growth, the majorities of the blocks [0, 5, 6], [1, 9, 10] and [2, 3, 4] take exactly the six not-all-equal words on
5,130 allowed states. Removing any of four laws lets 000 or 111 occur: the three start knots and the birth (2, 9, 10).
No knot reads any of the three majorities, and the knot checker passes the relation. That makes the same reading rule
(majority of a block of three) bound by the same relation (not-all-equal) as the first layer, which is register entry
A332's standard.

**One round later** (round 2, 27 distinctions, 5,115,636 states, replayed by full enumeration): the same three
majorities still take exactly the six not-all-equal words, with the same four laws needed, the birth included, and none
read at a knot. Growth keeps it, as the projection argument says it must.

| Prediction | Result |
| --- | --- |
| O1. Majority: no bound triple with a birth needed | **failed.** 122 bound triples on 36 of the 144 read grown stages, every one with a birth needed |
| O2. Majority: some bound triples with only start laws needed | **failed.** None; every one needs a birth |
| O3. Parity: none at all | held by necessity on finite two-holder stages (R1) |

**What was read.** The run stopped at its 45-minute limit after about 106 of the 1,000 starts per rule. Those are the
first starts of each chunk, so the lowest census indices, and they lean to small starts. Among them, 29 of 106 starts
carry a bound triple needing a birth by round 3, on stages of at most 22 distinctions: 5, 11 and 20 stages at rounds 1,
2 and 3. The rest of the sample is not run. Per the coordinator, the search stops at the first hit; it is not a frequency
under a stated weighting.

**A caution for the referee to press.** In the first hit, each block is two places of one knot plus one other
distinction: (5, 6) of (1, 5, 6), (9, 10) of the birth and (3, 4) of (0, 3, 4). `RING-BOND-20261127-001`'s referee's
strict control removes carriers holding two places of one knot, and the stock-take's construction has no such block.
Whether the relation survives that control is not tested here.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| Repetition | met |
| The tower's first step, by A332's standard (one reading rule, one kind of relation) | [R1: growth supplied a necessary law of a four-knot arrangement; two symmetry-related choices of blocks give the first not-all-equal majority reading; under the strict control none can exist on any connected grown stage] |
| The tower's further step (majorities of majorities bound again) | not tested |
| Recursion | not shown (A333) |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: one reading rule under growth | **Status:** STOP at the first hit (O1, O2 failed; O3 held) | Growth binds block majorities by not-all-equal, a birth needed, and keeps it a round later |
| Local direction: the tower with one rule | Advanced | The first step holds under A332's standard; the next is majorities of majorities |
| Long-term goal: G17 with G18 | Advanced | A layer-one fact of the first layer's own kind, made by growth |

**Next step:** Research directions (the coordinator's call). Keep it lean.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Nest again: majorities of three bound majorities, bound by not-all-equal, on grown stages | 3/3 | 2/3 | On the 29 starts with hits, grow further and search triples of bound-majority readings → the first, or a clean none naming the missing ingredient (the advisor expects a third holder) | Proposed |
| 2 | The strict control: blocks holding at most one place of any knot | 2/3 | 3/3 | Rerun the search with that rule on the 144 read stages → hits survive, or not | Proposed |

**Corrections:** none.
**Goals:** checkpoint row added (G17, G18).
**Assumptions:** none added (A332, A333 are this line's; the block size and rule are scaffolds named in the note).
**Scaffolds:**
- The block size of three and the majority rule (parity, the alternative, gives none).
- The census sample's prefix, cut by the time limit.
- The 22-distinction cap.

The hit is about the model under the majority rule.
**Advisor:** its stock-take prediction (growth makes none) is overturned.
