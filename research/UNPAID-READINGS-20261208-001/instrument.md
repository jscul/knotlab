# What stops a depth-two reading being paid?

**Question.** On every running upper read so far, the frozen reader credits depth two almost never: twice on the closed arm of the two-constituent lower, both failing the archived four-to-three test. The reader stores one reading per write and stops at its first credit. Is depth two missing from the tapes, or only from what the reader reads? [Two constituents](../TWO-CONSTITUENTS-20261208-001/decision.md)

**Population.** Every credited row read at nominal depth two or more (the reader found two credited parts) in the stored censuses: 115 on the two-constituent tapes (95 closed, 20 open), 23 on the running-closings tapes and 39 on the neighbour-third tapes. 177 rows in all; 16 of them are the built join at birth 10 of the after-ten tapes. No new tape is grown. [Pairing script](pairings.py)

**Pairings.** For each row, for each pair of names (x, y) of its write with z the third, pair every earlier credited reading of x with every earlier credited reading of y. A reading of a name is a credited closing whose free name it is; its complement is also a reading, so the second is aligned to force the same value as the first. The merged reading measures the union of the two parts' originals and z, and its word is the two parts' values with z at the value they force on both operands.

**Ladder.** Each pairing climbs these tests in order and stops at the first it fails:
1. *compatible:* the parts share no lower cause and agree on every shared original;
2. *full:* every word of the merged panel has a state before the write;
3. *table:* after the write exactly the word and its complement are lost;
4. *causes:* omitting each of the four lower causes alone returns the word;
5. *parents:* omitting either part's own closing returns the word;
6. *four-to-three:* the archived test, on both words: at one complete original the pair takes all four values before the write, and three after.

Tests 2 to 4 are the independent exact check of the two-constituents study; 6 is the archived readout's `four_to_three`. A pairing passing all six is a *paid candidate* and also gets the complete-original sibling. Each row records the furthest rung any pairing reached and, for the reader's own operand pair, whether it was held before the write and whether each earlier third is an original.

**Controls.**
- *Positive:* the 16 built-join rows (archived paid depth-two joins) must reach a paid candidate.
- *Reproduction:* the two depth-two credits of the two-constituents study must reach the parents rung and fail four-to-three.
- *Independent recheck:* every paid candidate is rechecked with separate code (its own SAT encoding, not this study's helpers), and the first one is also put through the archived paid pipeline's further tests where they apply.

**Pilot (disclosed).** The script was run on one census, closed seed 1 of the two-constituent study, before freezing. There, the row at birth 96 (write (101, 108, 110), read by the reader at depth one) has a pairing passing all six rungs: 101 paid from originals 3, 4, 5 at birth 31, 108 from 4, 51, 72 at birth 49, causes 2, 4, 58, 100. That is why the independent recheck is part of the instrument.

**Decision.** A paid candidate that passes the independent recheck is a depth-two join on a tape's own births at the standard of these six tests, and is reported with its census, arm and lower. It also corrects every published statement that rests on the reader's depth-two zero as a statement about the tapes. If there is none outside the controls, the first failing rung is tabulated by census and arm as the answer to the question.

**Frozen prediction (advisor, written at the two-constituents close).** At least one more depth-two reading among the demoted rows (credence 0.6). The advisor's version was at a cap of 48; this study uses the stored readings at the frozen cap.

**Not covered.** Readings the reader never stored: parts whose output is forced through a fresh name's birth knot rather than being itself a credited output, and readings beyond the frozen caps. The matched true/fresh comparisons of the archived standard are not run.

**Compute.** One process per census, one core and 4 GiB; the pilot took under a second.
