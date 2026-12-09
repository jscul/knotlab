# Deviation: a mended census after the run (recorded 2026-12-09 13:25 UTC, before its outputs existed)

**Why.** At the close, the advisor found that the frozen census (`two_native.py`) read most two-pin parities on the wrong set. It labelled each fact with the least name of each class of names tied under both pins. So a parity through a pinned name's class was read on a set holding a tie, which cannot be an implied knot. It also never pinned two pairs sharing a name, and dropped the rows of kinds in a row whose two sets share a further name. The record already holds three six-name sets of the layer's form (the kinds study's "check" sets, one on law-A seed 9 at read 300).

**What was done.** A mended reader ([two_native2.py](two_native2.py), Part 2b) was run on all 16 histories after the frozen one ([run2b.sh](run2b.sh)). The mended reader:
- represents each tie class by a pinned name when it holds one;
- re-reads each parity with its names replaced by their class-mates;
- adds second pins sharing a name with the first;
- reads the dropped rows.

Both censuses are reported, the frozen one as run.

**What it changes.** The frozen census's "no two-pin parity is an implied knot" is read through the wrong representatives, so it is not evidence of absence. Part 2b replaces it.

## What the referee found in the mended census (recorded 2026-12-09 15:05 UTC)

The referee reviewed both censuses. The frozen census's disjoint-pin result stands: re-read with the pinned name substituted, none of its parities is an implied knot. The mended census double-counted its two shared-pin sets, counted one set that is not of the form, and missed two that are. It still keeps one labelled parity per dimension. The referee's exact search (every forced four-name parity, filtered by an exact condition count) finds three six-name sets of the form under pins sharing a name. The finding reports those three, and Part 2b's counts are superseded.
