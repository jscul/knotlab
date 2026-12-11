# Repeating the same choice after one initialization

The [registered repeat comparison](../repeat_design.md) starts from
the completion of H(4,0). The checker recovers a and the three names
in S from the two earlier readings supplied there. The independent
unordered role reader confirms that S contains the initial A and
the products made at 1 and 2. The subsequent comparison receives
only the current unordered knots, a and S.

The [replay code](check.py) builds one uninterrupted history per
start and order from the earlier physical writer. Each history is
read after every birth from the initialization through the completion
of H(17,0). In the delayed order, Q, the complete R return and the
selected product's advances through its next arrival already exist
before each of the three H claims. Every write is legal on its own
prefix. The same history is also read with permuted distinction
names and shuffled knot representations at every birth.

## What was scored

The decision compares every ordered pair of distinct completed
products outside S. It removes conclusions reached by arrows from
other matches, using the original set of matches for that one
discard. The remaining product and its additional input are unique
at each positive stage. From the extra input the checker follows
the rule for finding H through the unordered makers. Along V, one
of the two earlier V names was an input to the other. At the first
V advance, H is an input both to that advance and to the preceding
return. The walk ends at that return and the last remembered name
is H.

An independent call to the role reader scores only available H
advances at the doubling guides. The decision emits their exact
pair when one is available. At the immediate H claim it detects
the first written occurrence of the pair, adds the product to S
and emits nothing. Repeating the comparison on that same pending
stage with the updated S leaves no surviving product. The finish
also gives silence. Other offers are still available under the
growth law.

| Start | Order | Prefixes | Correct pair | Correct silence | Ordered pair comparisons |
| --- | --- | --- | --- | --- | --- |
| Five knots | Ordinary | 437 | 21 | 416 | 10,252,212 |
| Five knots | Delayed H | 501 | 133 | 368 | 14,746,340 |
| Six knots | Ordinary | 437 | 21 | 416 | 10,252,212 |
| Six knots | Delayed H | 501 | 133 | 368 | 14,746,340 |

The totals are 1,876 prefixes and 49,997,104 ordered pair
comparisons per representation. All 308 positive offers and
1,568 silences agree with the independent score. The silence
controls include 42 prefixes offering an interior H advance,
12 offering a terminal return, and 12 offering the first V
advance. All 12 guide product claims before completion are
silent. There are exactly 12 updates to S, one at each guide
claim at 4, 8 and 16 in each history. Renaming and shuffling
preserve all matches, offers and updates. At the three points
just before the H claim the checker also enumerates every
word directly on the physical knots for each matching relation.
These 124 positive comparisons agree with the closure calculation
and the canonical knot check.

These checks cover the stated histories and these doubling H
advances. The supplied initial readings and the growing set S
remain part of the evidence. The other legal operations have
their own offers.

The first-return pilot took 0.411 seconds. The [full
replay](results.json) took 11.896 seconds and reached 27,132
KiB resident memory under a 384 MiB address-space cap. Run
from the repository root.

```sh
prlimit --as=402653184 -- env PYTHONPATH=tools .venv/bin/python -B research/WHOLE-CHOICE-20261211-001/repeat/check.py --pilot
prlimit --as=402653184 -- env PYTHONPATH=tools .venv/bin/python -B research/WHOLE-CHOICE-20261211-001/repeat/check.py
```
