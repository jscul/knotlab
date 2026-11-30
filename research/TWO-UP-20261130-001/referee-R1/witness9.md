# A nonalternating step on nine knots

**A seven-word knot holds on the source. Passing all 33,450 catalogued raw bonds forward as Boolean constraints on their agreement readings loses its exclusion.** Each catalogued raw bond uses three disjoint carriers. Four explicit assignments to all 1,102 readings satisfy every bond and give top word `111`. Requiring those same readings to arise from one common assignment of the 19 raw distinctions restores the exclusion. This example distinguishes a further reading of the source from a step obtainable through its catalogued lower bonds alone. [Full tables and assignments](witness9.json)

The source laws forbid all three distinctions agreeing on `(2i, 2i+1, 2i+2)`, for `i` from 0 through 8. Each parenthesized set in the following table reads agreement of its members. The top readings are `P = X AND X′`, `Q = Y OR Y′` and `R = Z OR Z′`.

| Middle reading | First agreement | Second agreement | Operation |
|---|---|---|---|
| X | (3,4,5) | (11,12,13) | Either |
| X′ | (5,6,7) | (13,14,15) | Either |
| Y | (0,4,16) | (9,10,11) | Both |
| Y′ | (2,14,17) | (7,8,9) | Both |
| Z | (0,1,10) | (6,15,16) | Either |
| Z′ | (2,3,12) | (8,17,18) | Either |

## What holds on the source

The 39,366 allowed states give counts **17,542, 18,440, 1,556, 856, 612, 312, 48, 0** for `000` through `111` in order. All three pair projections are free. The canonical check passes with each top reading as contact. Replacing the top “both” by X alone or X′ alone admits 32 assignments with `111` in each case. Each of the six middle readings can change its top value with the other five fixed. The counts of such pairs of attained six-reading words are 6, 6, 10, 10, 8 and 8.

| Middle triple missing only `111` | Unique smallest set of necessary and jointly sufficient source laws | Original four-clause step underneath |
|---|---|---|
| X, Y′, Z | 0 through 7 | Yes |
| X, Y′, Z′ | 1 through 6 | No |
| X′, Y, Z | 2 through 7 | No |
| X′, Y, Z′ | 1 through 8 | Yes |

In each middle triple, retaining either single agreement from its “both” admits `111`. The other four triples admit `111` in 16 or 24 allowed states. The four listed clauses alone permit 43 six-reading words, of which the source realizes 36. Deleting each clause separately in the abstract six-reading relation restores a different word with top `111`. The source realizes all 64 six-reading words when its nine laws are removed. Dropping each source law separately, in order, adds **8, 20, 44, 20, 8, 20, 44, 20 and 8** raw assignments with top `111`.

The 20 distinct “both” and “either” readings from the six original patterns give 1,140 triples. Of these, 82 pass K1–K3, including four with six words and 78 with seven. All three top readings vary at some fixed value of each of the 82 triples. No triple needs all nine source laws. Of ten nonalternating candidate covers using both X members, four pass this full-pool locality test. Layer-three readings built outside the 20-function pool were not tested.

Single allowed flips establish 10, 11 and 12 essential raw distinctions for P, Q and R. Three agreements of at most three distinctions can use at most nine. Across the complete catalogue of 33,450 raw bonds, none determines any of the three top or six middle readings. Checking every signed conjunction or disjunction over the 1,140 possible two- or three-distinction agreements rules out a plain “both” or “either” representation of P or Q. R is the “either” of its four agreements.

## Why the exclusion holds

The four clauses group into two statements. X and Y′ together forbid R, and X′ and Y together forbid R. Thus when both X readings hold, either Y reading rules out R. The X choice depends only on the Y choice. This is the previously described nonalternating four-clause assignment applied to the middle readings. [Earlier classification of four-clause assignments](../../FOUR-CLAUSE-20261127-001/referee-R1/alternative_notes.md)

Under Y′, write `s = d2 = d14 = d17` and `t = d7 = d8 = d9`. Laws 3 and 4 force `d6 = d10 = 1−t`. If the first agreement of X holds, laws 1 and 2 give `d6 = s` and `d3 = 1−s`. If its second agreement holds, laws 5 and 6 give `d10 = s` and `d12 = 1−s`. In either case `d8 ≠ d17`, and at least one of `d3` and `d12` differs from `d2`. Both agreements of Z′ fail. In addition, `d2 = d10` and `d6 = d14`, so laws 0 and 7 rule out both agreements of Z. Reversing the chain and exchanging the two loose distinctions at each end gives the X′, Y statement.

The smallest set of the 82 measured middle relations entailing the top exclusion on raw assignments contains four. The agreement definitions are retained in this test. Every choice of at most three permits a counterexample. Even the conjunction of all 18 roles of the original six patterns permits 2,460 of the 8,516 raw assignments with top `111`. The two additional middle clauses each use overlapping carriers. Neither has a four-clause certificate on its own six agreements, even when lower agreement triples with overlapping carriers are permitted.

## What the lower bonds retain

| Constraints on the twelve named agreements | Number imposed | Twelve-reading words permitted | Words with top `111` |
|---|---:|---:|---:|
| Every catalogued raw bond on these agreements | 8 | 1,681 | 78 |
| Every K1–K3 triple on them, including overlapping carriers | 12 | 1,412 | 36 |
| Every nontrivial pair and triple projection on them | 83 | 517 | 4 |

**All four residual words extend to all 1,102 agreement bits.** In the shortest saved assignment, only the agreements on `(3,4,5)`, `(7,8,9)`, `(2,10)`, `(2,6,10)`, `(13,14,15)`, `(2,14,17)` and `(8,17,18)` are true. In table order the twelve bits read `100100110001`, giving top `111`. Direct evaluation checks every one of the 33,450 bond constraints on each saved assignment. The four assignments establish failure of entailment. With the agreement definitions imposed on a common raw assignment, all 8,516 unrestricted raw assignments giving top `111` violate at least one catalogued bond. The distinction is whether the lower description preserves their joint realization.

## Replay

From the repository root, use the independently recounted `recount_bonds_9.txt.gz` beside the script. The timing prefix covered 32,768 raw assignments and one case on the complete lower-bond formula. The complete computation took under two seconds in one process. [Independent check](witness9.py) · [Counts, raw flip witnesses and complete Boolean assignments](witness9.json)

```sh
ulimit -v 1562500
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tools
.venv/bin/python -B research/TWO-UP-20261130-001/referee-R1/witness9.py --pilot
.venv/bin/python -B research/TWO-UP-20261130-001/referee-R1/witness9.py
```
