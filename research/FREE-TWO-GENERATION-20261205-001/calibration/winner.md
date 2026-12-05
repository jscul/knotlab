# Why the freely drawn birth at 114 removed two words

The 114th birth wrote (17,58,60) on the pair (17,60), held by the knot (17,19,60) that introduced 60 at 104. Before 114, all 16 words on (60,1,45,10) were possible. The new knot removed exactly 0000 and 1111. The two signed cases are complements. [Sealed-knot replay and states](winner.json)

Take 0000. Its three retained coordinates give 1=45=10=0. The reading R=(0,1,45,10) excludes 1000 in the intact history, so distinction 0 must also be zero. At these four zeros, the earlier laws already force **17=58=0** before the new knot. Writing (17,58,60) therefore forces 60 to one. At 1111 the same reasoning forces 60 to zero.

* Two starting knots, (1,10,19) and (1,10,20), first give 19=20=1. Suppose 7 were zero. Birth 7, (0,7,15), would force 15=1. The recorded earlier laws under these pins force 47=1 as well. Birth 102, (15,20,47), would then have three ones. Hence 7=1, and starting knot (7,17,19) forces 17=0. Among successive prefixes, 102 is the first that forces this value of 17 on R=0000.
* If 21 were zero, birth 1, (0,5,21), would give 5=1. Birth 2, (7,9,19), gives 9=0 because 7=19=1. The starting knots (1,9,22) and (5,12,22) then give 22=1 and 12=0. This contradicts birth 62, (9,12,45). Thus 21=1. Birth 107, (7,21,58), now forces 58=0. This is the first prefix giving that implication. These are sufficient deductions on the intact history. [Signed prefix checks and earlier sufficient laws](winner_reasons.json)

**Every losing full assignment can change 60 alone.** On 0000, the old knot (17,19,60) had 17=60=0, so it had 19=1 and it still admits the flip. The new knot now sees 001, which it admits. These are the only two laws mentioning 60 through 114. All 24 complete original inputs per sign therefore keep their other 62 distinctions fixed if desired. For example, on original `0xf9718c`, the losing state `0x211cf7180f9718c` before 114 and state `0x1211cf7180f9718c` after 114 differ only at 60. [Original-input list and full signed assignments](winner.json)

## What returns when an earlier source is removed

The operand words below are in order (17,58,60). The source counts compare complete original inputs that admitted the missing R sign at 99 with those that admitted the final target at 114.

| Kept history except for the named removal | At 113, conditioned on 0000 | At 114, conditioned on 0000 | At 114, conditioned on 1111 | Source inputs returning, per sign |
| --- | --- | --- | --- | ---: |
| Intact, omit 18 alone, or omit 22 alone | 000 | None | None | 0 |
| Omit 99 | 000, 010, 100, 110 | 010, 100, 110 | 101, 011, 001 | 32 of 34 |
| Omit 18 and 22 together | 000, 010 | 010 | 101 | 16 of 17 |
| Omit starting knot (1,11,21) | 000, 010 | 010 | 101 | 6 of 6 |
| Omit introducing birth 13, (20,27,28) | 000, 010 | 010 | 101 | 2 of 2 |

Every restoration of 0000 has R=1000. Omitting just 99 gives Q=(0,1,6,10)=1000. Nine returning originals keep 17=0 and require 58=1. The other 23 have 17=1 and allow either value of 58. In each of the three ancestral omissions the restored Q word is 1010. Now 6=1, and the starting knot (1,10,20) still gives 20=1. Starting knot (6,17,20) forces 17=0. **Every ancestral restoration must change the value at 58 relative to the intact losing word.** One example with birth 13 omitted is original `0x7fc5041`, full state `0x2f45c4ec3ffc5041`, with R=1000, Q=1010 and operand word 010. Restoring states are drawn from the original inputs of each omission. [All signed operand cells, raw states and reinstatements](winner.json)

The smaller counts occur because **birth 102 erased the entire missing original inputs**, two per sign in the 99 omission and one per sign in the joint 18/22 omission, before 60 existed. For final 0000 these are `0x7fda209`, `0x7ffa209` and `0x7fcb041`, respectively. Each had only 111 on (15,20,47) before 102. On the complementary originals it had only 000. Every original input admitting the missing R sign at 99 that still has any state at 114 returns on the final target in its omission. For either fixed sign, the 24 intact supporting inputs and the four groups of restoring originals are pairwise disjoint. [Full input sets and first-erasure checks](winner.json)

The archived controls distinguish cases that preserve the whole intact input cohort but lack one generation of dependence. In particular, the earlier freely drawn birth at 101 used its immediate reading while two ancestral omissions restored neither sign, whereas another free birth at 60 restored the target in each ancestral omission but never in the immediate one. [Control definitions and exact table](assessment.md)

Reproduce the endpoint tables and the local deductions from the repository root.

```sh
.venv/bin/python -B research/FREE-TWO-GENERATION-20261205-001/calibration/winner.py --write
.venv/bin/python -B research/FREE-TWO-GENERATION-20261205-001/calibration/winner_reasons.py --write
```
