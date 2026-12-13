# Independent finite bound through 22 names

**Standard statement.** For every legal finite history under the eight-name law the two measurements identify the entire named missing set in a part of at most 22 available names. There is no bound on the age of the part or the size of the other parts. This is a separate finite check on the [general proof](../general/proof.md), which does not use this census as a premise.

**Nearest known result.** The [preceding check through 18](../../TWO-COUNTS-20261212-001/reduced/proof.md) used 251,698 descriptions. The [frozen continuation](question.md) uses the further [word-preserving simplifications](../../TWO-COUNTS-20261212-001/reduced/normal.md) before matching.

## Coverage and comparison

In [normalized.py](normalized.py) a site carries its total number of available names below, kind, directly available count and sorted children. At a remaining changing restriction at least four places change. If there are $r$ direct names, $b$ internal branches and $j$ odd internal branches, $r+2b+j\le8$. Its changing-place count is $r+j$. An invariant site has no direct names and only even directions. It has four places or requires exactly one zero on three or more places. Ordinary parity sites have at least three places with no further bound. No two ordinary sites are adjacent and no two one-zero sites adjacent. A two-letter component is the opposite pair. Use the earlier mass-center convention, counting the upward direction in the same budget as the others. In the case of equal halves, choose the ordering of the two sides once. Sorted children and decreasing mass give a finite covering list. The list is a necessary superset, without a physical reachability filter.

Expand a one-zero site of any arity into a chain of trivalent ones. Opposite internal bits consume all but one zero. Every placement of the exterior zero has exactly one such filling. Insert binary parity equations representing opposites between restrictive neighbors, including neighbors of different restrictive kinds. The [old tree arithmetic](../../TWO-COUNTS-20261212-001/tree/trees.py) then produces exact fractions. This expansion and the previous normalizations justify both directions of coverage. [Independent comparison](cross.md) matches each earlier measured pattern to this new list through 18, checks actual missing words through 14 and distinguishes opposite signs on the central incidence of a five-arm control. It also compares two expansions with six arms.

Only the two given measurements are used in [compare.py](compare.py) to match patterns. Exchange loss zero identifies actual transposition symmetries of the relation, so within-class permutations need no further checks. For whole classes, signatures are filters only. Backtracking requires equality on every entry and every multiplicity. A hash collision can only enlarge the comparisons. Check one transport to a representative of the same measured table if one exists. For its symmetries, fix earlier classes in turn and find one map for each possible nontrivial image of the next class. These maps generate the whole symmetry group by successively cancelling the first moved class. A typed tree map preserves every named word by the fixed signs of the reduced sites. A nonstructural matching would trigger an explicit three-name comparison. None was needed. The number of generators found depends on the chosen order of the classes. [Review](../review/bound.md)

## Exact totals

| Available names | Descriptions | Distinct measured patterns | Class symmetry generators | Structural |
| ---: | ---: | ---: | ---: | ---: |
| 2 through 16 | 7,247 | 7,247 | 8,176 | 8,176 |
| 18 | 27,683 | 27,683 | 33,784 | 33,784 |
| 20 | 141,739 | 141,739 | 185,427 | 185,427 |
| 22 | 749,199 | 749,199 | 1,048,012 | 1,048,012 |
| **Total** | **925,868** | **925,868** | **1,275,399** | **1,275,399** |

No two distinct normalized descriptions in this enumeration have the same measured pattern. Every generator lifts to the same named site tree. The [saved rows](through-22.jsonl) therefore cover $\sum_n {n\choose3}N_n=1,341,617,724$ unordered triples on the representatives by symmetry and preservation of the whole relation. This is coverage, not that many individual replay calls. The input pair and the survivor use one and the same matching.

## Reproduction

From this directory, for example:

~~~bash
set -eo pipefail
for run in '2 14' '16 20' '22 22'; do
    timeout 565s prlimit --as=1073741824 -- python3 -B compare.py $run
done | cmp - through-22.jsonl
~~~

The 16 through 20 portion took 70.74 s and 123,536 KiB peak resident memory. Size 22 took 416.49 s and 345,252 KiB. Another sixfold increase would take about 42 minutes. Size 24 was not run. The independent cross-comparison through 18 took 104.07 s. The separate [general reader check](../general/check.md) actually recovers the sites using the two numbers, in contrast to comparison under every possible name matching at 22.
