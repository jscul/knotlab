# The census's near-misses at depth two stay at depth one

**None of the 15 census writes that the frozen reader read at nominal depth two but credited at depth one reaches depth two when re-read with a support book four times larger.** Fourteen stay at depth one, and an independent solver confirms each depth-one reading. One write is not credited at all under the larger book. The positive control, the archived depth-two join re-read on an after-ten tape before birth 10, is credited at depth two and passes the same independent check. So, among the tapes' own near-misses, the census's depth-two zero is not lifted by a cap of 48 supports per literal. An independent referee also found that for each of the 14 words only the two listed lower knots return it, so these panels cannot carry depth two at any cap; it also confirmed the cap-12 reading of birth 499, which the larger book did not keep. [Instrument](../instrument.md) · [Script](../regrade.py)

| Tape | Write (birth) | Names | Frozen reader | Cap 48 | Independent check of the cap-48 reading |
|---|---:|---:|---|---|---|
| after-ten seed 3 | 54 | 63 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 3 | 249 | 126 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 3 | 264 | 133 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 3 | 332 | 157 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 3 | 434 | 194 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 3 | 717 | 305 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 4 | 75 | 65 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 4 | 681 | 287 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 5 | 896 | 366 | depth 1 (nominal 2) | depth 1 | passes |
| after-ten seed 6 | 499 | 224 | depth 1 (nominal 2) | not credited | — |
| after-ten seed 7 | 1,049 | 432 | depth 1 (nominal 2) | depth 1 | passes |
| bare seed 1 | 978 | 397 | depth 1 (nominal 2) | depth 1 | passes |
| bare seed 1 | 1,270 | 499 | depth 1 (nominal 2) | depth 1 | passes |
| bare seed 1 | 1,368 | 536 | depth 1 (nominal 2) | depth 1 | passes |
| bare seed 1 | 2,182 | 855 | depth 1 (nominal 2) | depth 1 | passes |
| control: after-ten seed 7 | 10 | 54 | depth 2 | depth 2 | passes |

The independent check uses a separate solver on the literal stage. It requires a full panel before the write, the loss of exactly the word and its complement after it, and every listed cause to return the word when omitted alone. [Rows](.)

**The advisor's by-hand reading at birth 978.** Before the run the advisor named a reading of write (104, 298, 325): originals 5, 7, 18, 21 and 25 at one value, with lower knots 23 and 28 beneath 104 and 31 and 34 beneath 298. It also predicted that at least one of the 15 would pass at depth two, with credence about three in four. Neither holds. That panel is not full before the write at either value, and none of the 15 reaches depth two. [Direct check](advisor_reading_978.json)

**Why the first design was dropped.** The first design joined two of a tape's own outputs by hand. Its pilot passed none of six joins. The advisor traced this to the selection, which took supports that were the operands' own one-letter readings, with no lower knot, so they could not pass by construction. The hand-built joins at late cuts were therefore not run. [Pilot](../pilot/s1_cut250.json)

**Not shown.** This covers the 15 near-misses only. It says nothing about joins whose readings need derivations outside the reader's kinds (an uncredited old write as a forcing step), more than 13 measured originals, or more than 48 supports per literal. Hand-built joins of a tape's own outputs at late cuts were not tested. All of this is computed, on single histories under A461 and A428.

**Cost.** Each tape replay at a cap of 48 took 8 to 18 minutes to reach its last listed write, at one core and 4 GiB.
