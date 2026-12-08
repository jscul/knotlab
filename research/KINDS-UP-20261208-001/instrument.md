# Does the kind of fact change going up?

**Question.** Every credited closing so far is one kind of fact: a set of names that the stage's allowed states constrain as a whole while every part is free, missing exactly one word and its complement. The record also holds other kinds natively. A four-name set on the founder fixture misses two pairs, and an eight-name set on the J lower misses four. Read straight from the allowed states, with no reader and no birth order: does the kind of fact change from the lower to what is grown above it? In particular, are more pairs missed, or is there a real parity check above the not-all-equal knots? [Advisor's stock-take](../../docs/ADVISOR_HIVEMIND.md) · [Precedents](../SIXTEEN-CAUSES-20261206-001P/referee/precedents/preflight.md)

**The fact: an implied knot.** On a stage (a list of not-all-equal knots), an implied knot is a set S of names with two properties. The projection of the allowed states on S misses some word (K1, read on the whole stage). The projection on S minus any one name misses none (K2: every part free), which is the same as saying that no two missed words differ in one name. The word is the record's own: TAKE-UP's "implied knot". [Tool](kinds.py)

**Its kind**, read from the missed words alone:
- its size, and the number of complementary pairs missed;
- its *groups*: names i and j are in one group when x_i ⊕ x_j is constant on the missed words;
- **choice:** the missed words are every orientation of the groups. The fact is then "not every group in its pattern", a not-all fact over the groups' choices. One group is the not-all-equal kind; two groups is the founder's "a = b or c = d".
- **check:** otherwise, the missed words form an affine set, and the fact holds a real parity check on four or more names beyond the group equalities. Its least weight is recorded. A class of the full parity is the extreme case.
- **other:** the missed words do not form an affine set.

Three-name implied knots are the written knots (the gate keeps every unwritten three-name set full), so they are left out of every share.

**Sampling (the probe weighting).** Each probe:
1. picks a name uniformly;
2. picks a size m uniformly from 3 to 10, and m names uniformly from those within three knot-steps of it (on these stages almost all names);
3. picks a uniform word on them.

If the word has no state, the set is shrunk by deleting names in random order while the word stays without a state. It is kept if it is an implied knot. Distinct sets are counted once, and a set is hit in proportion to its missed pairs, so shares are weighted by one over pairs. There are 20,000 probes per stage, seeded by the stage's index. The sampler finds small sets far more often than large ones, so comparisons are matched by size.

**Stages.** Stored tapes on stopped lowers and one-law histories, each read at a fixed point.

| Stage | Seeds | Read at |
|---|---|---|
| Closed 94 (A468) | 9 to 16 | birth 300 |
| Open 94 | 9 to 16 | birth 300 |
| Open 94 at old-third chance 1/2 (A470) | 1 to 8 | birth 400 |
| One-law histories at 9/10 | the first eight stored seeds | name 300 |
| One-law histories at 1/2 | seeds 0 to 7 | name 300 |

On the one-law histories the first 100 names are the originals (A466, A467). The controls are the founder fixture, the J lower and {0, 2, 3, 5} on the bare 94-original lower.

**Layer of a fact: two scaffolds, both registered.**
- **By names (D1).** The lower class is implied knots wholly on originals. The upper class is implied knots wholly on upper-born names. Mixed sets are left out.
- **By what made it (D2).** The lower class is facts already on the bare lower: every name an original, and the same missed words on the lower alone. The upper class is every other fact, made by the upper's knots.

D2 uses which knots belong to the lower, but neither birth order within the upper nor the reader.

**Decision.** For each tape, among implied knots of 4 to 8 names, take the share missing two or more pairs, weighted by one over pairs, in each class. Take the class difference at each size present in both classes, and average those differences weighted by the lesser count.
- **The tape goes up** when the average is positive, and **down** when it is negative.
- **The kind changes going up in an arm** when at least 7 of its 8 tapes go up under both D1 and D2 (one-sided sign test, p = 0.035). It changes going down when at least 7 of 8 go down under both.
- **About the layer definition** when only one definition gives 7 of 8.
- **Otherwise,** no change seen.

**Parity above the knots.** Separately, every implied knot of the check kind is reported with its stage, class and least check weight.

**Frozen predictions (the advisor's, written on the draft before any production run).**

| Prediction | Credence |
|---|---:|
| Some implied knot holding a non-original misses four or more pairs, on some tape | 0.85 |
| Every affine set of four or more pairs is a choice, not a check | 0.8 |
| No class of the full parity | 0.93 |
| {0, 2, 3, 5} misses two pairs on the bare 94-original lower | 0.93 |
| "The kind changes going up" on some arm | 0.25 |

The last was made for the draft's pooled rule and is carried over as the nearest.

**Compute.** 20,000 probes take about 5 to 20 seconds a stage on one core; there are 40 stages.
