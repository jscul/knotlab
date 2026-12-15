# Rank-three qualitative readings under one name swap

Spend \((1,2),(3,4),(9,10)\). Call the two remaining fours \(A=(5,\ldots,8)\) and \(B=(11,\ldots,14)\), and the sixes \(U=(15,\ldots,20)\) and \(V=(21,\ldots,26)\). Match \(U\) to \(V\) in order and fix \(A,B\). The literal joins give this missing relation:

\[
\text{odd total parity},\qquad
M(U),\qquad M(V),\qquad
(M(A)\lor p(U)=0),\qquad (M(B)\lor p(V)=0).
\]

Here \(M\) means that both letters occur and \(p\) is parity. The replay checks the formula against all projected weight rows. It gives 428,544 distinct missing words. [Earlier literal joins](../../PAIR-FORECAST-20261215-001/inverse.md#small-decisive-witnesses)

## The first reading agrees

| Probe | Number checked | Different answers under the map |
| --- | ---: | ---: |
| Raw disagreement \(C\) and genuine exchange success and loss bits | 190 pairs | 0 for each |
| Genuine disjoint common separate success | 14,535 choices of two pairs | 0 |
| Genuine disjoint success separately and together at one base word | 14,535 choices | 0 |
| Optional genuine overlapping common separate success | 3,420 choices | 0 |
| Numerical exchange-loss fraction \(d\) | 190 pairs | 96 |

Every individual pair has genuine success, and 148 have genuine loss. Every disjoint joint success and every overlapping common separate success has a witness. Set two unmarked names opposite wherever a group contains at most two marks. In a four with at least three disjoint marks, one whole proposed pair lies inside that four and its unequal letters keep the four mixed. If all three overlapping marks are in one four, the two individual swaps preserve its mixedness. At least one six has enough remaining names to adjust parity after protecting mixedness. Initial letters on the marked pairs can always be made unequal simultaneously.

For \((5,15)\) and its image \((5,21)\), the common raw disagreement count is 310,016. The exchange losses count 21,312 and 32,832 missing words. Their fractions are \(37/744\) and \(19/248\). Thus even the first reading plus \(C\) fails to determine the named loss table under the supplied map. The example uses one opening and gives no separation of two anonymous forecast laws.

## Extra failure probes distinguish the map

For genuine disjoint swaps, the first differing probe is \((5,15),(11,21)\) against \((5,21),(11,15)\). The first has zero failure bases, since each swap affects just one of the two group conditions \((A,U)\) and \((B,V)\), and each preserves parity. Their separate successes therefore imply joint success. The mapped probe has 10,800 failure bases. For example take ones exactly at \(5,12,15,16,22\). Both swaps are genuine and succeed separately. Together they leave \(A\) constant and \(U\) odd, so the result is allowed.

The first unrestricted double-flip difference is \((5,6),(11,15)\) against \((5,6),(11,21)\). The first has 25,920 failure bases. Take ones exactly at \(5,6,11,15,16,21,22\). Both flips on their own preserve the missing relation. Their combination makes \(A\) constant and \(U\) odd. Both individual input pairs are initially equal in this witness. The mapped probe has zero failure bases because its two moves affect separate group conditions and preserve parity.

Across all disjoint probes, 1,152 genuine failure bits and 1,728 unrestricted double-flip failure bits change under the map. The unrestricted overlapping failure bit is true on every one of the 3,420 overlapping probes. None of those bits distinguishes this map. The new bits separate this particular ambiguity through disjoint probes without an all-history inverse claim.

## Exact replay

For each fixed exterior weight tuple and each setting of the at most four marks, the code tests membership in the projected relation. Every exterior weight tuple stands for a product of binomial coefficients worth of distinct assignments, and all behave identically in the specified tests. The replay uses these coefficients for numerical counts and simple nonemptiness for qualitative readings. It compares the actual marks with their image under the fixed name map. [Code](check.py) · [Counts and witnesses](check.json)

~~~sh
timeout 30s prlimit --as=536870912 -- python3 -B research/COMMON-SETTING-20261215-001/small/check.py --pilot 60
timeout 30s prlimit --as=536870912 -- python3 -B research/COMMON-SETTING-20261215-001/small/check.py
~~~

The pilot took 0.06 seconds. The full calculation took 0.31 seconds at under 21 MiB.
