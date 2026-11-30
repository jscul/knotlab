# The tower with one reading rule: does growth bind block majorities by not-all-equal?

`ONE-RULE-20261130-001`, on the coordinator's go-ahead after its stock-take. Register entry A332 says a step of the tower
counts only with one reading rule and one kind of relation at every layer. Here the rule is a block reading that flips
when every distinction flips: the majority of a block of three, with block parity as the alternative scaffold. The
relation is the first layer's own, not-all-equal.

**Known before the freeze.**
- The stock-take found, by hand and enumeration, that six knots (a1 b1 c1), (a2 b2 c2), (a3 b3 c3), (a1 b1 c2),
  (a2 b2 c3), (a3 b3 c1) bind the majorities of the a's, b's and c's by exactly not-all-equal, every law needed.
  `blocks.py` reproduces this as its positive control: the a, b, c majorities bound, all six laws needed. Nine other
  bound triples exist on that system, and none under block parity.
- That system is closed: every distinction is held twice, and no loose distinction remains. A connected grown stage
  under ordinary growth is never closed.
- A knot holding a distinction that no other holder holds and no block reads can satisfy its law there, so its law is
  never needed.
- The advisor, at the stock-take, predicts growth makes none: nesting again needs a distinction with a third holder.
  This is unverified.
- Timing only, no results read: a stage of 18 distinctions takes 5 to 8 seconds.
- `TWO-UP-20261130-001`'s referee found a related reading. Its ordered signed majority, majority(a, b, not c), on
  chosen overlapping carriers of three chain knots, gives not-all-equal at two successive layers with no growth. With
  signs and overlap the binding is local, so this study keeps the coordinator's unsigned majority on disjoint blocks.
  That is the form in which a birth's law could matter.

## Method (`blocks.py`, `grown_blocks.py`)

A **bound triple** is three blocks on pairwise disjoint distinctions whose readings take exactly the six not-all-equal
words on the stage's allowed states, with no reading read at a single knot. For each, the run records the laws needed
(removing the law lets 000 or 111 occur) and whether a birth's law is among them.

The stages are CHAIN-STEP's held-out sample: 1,000 census starts, seed 20261131. They are regrown by ordinary growth to
round 3, and every stage of rounds 1 to 3 with at most 22 distinctions is read. Larger stages are not run. Per the
coordinator, the first bound triple with a birth needed, in start order, is then checked one round later.

## Frozen predictions

- O1. Majority rule: no read grown stage has a bound triple with a birth's law needed. A grown stage is never closed,
  and every birth keeps a fresh distinction of its own, which would have to lie in a block for the birth to be needed.
- O2. Majority rule: some read grown stages have bound triples, all with only start laws needed, inherited from the
  start.
- O3. Block parity: none at all on any read stage.

If O1 holds, the write-up names the missing ingredient post hoc, from the laws the bound triples found do need.

**Scaffolds:** the block size of three, the two rules, the census sample, the 22-distinction cap and three rounds.
**Advisor:** consulted at the coordinator's stock-take (hivemind); not again here.
**Compute:** about 30 minutes in 12 chunks per rule, with a 6G memory cap and a 45-minute stop.
