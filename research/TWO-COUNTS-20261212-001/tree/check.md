# Every next comparison through the tenth birth

**Standard statement.** For every legal history from the eight-name seed with 0 to 9 births already made, the two exact measurements on its available pairs and a marked legal pair determine both measurements on every output pair. This includes different histories giving the same measured pattern and all symmetries of one pattern. The correspondence of surviving names is fixed throughout. No claim about a random ordering is involved.

**Nearest known result.** The [physical description](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) computes the missing relation from the written knots. The [threshold calculation](../../READ-THE-NEXT-SIX-20261212-001/exchange/threshold.md) tests the present menu. Here we use those as an oracle to test whether the measurements are enough to update themselves.

## Complete history cover

In the physical tree, retain one vertex per knot labelled by its remaining number of available letters, including zero, and one unlabelled vertex for each block. Remember each incidence. A block here is the part of the earlier physical description whose incident knots share a single parity equation. The sum of incident bits is its degree minus one modulo two. At a knot the sum is even, excluding zero and the row giving the changes on global complementation. The complement change of an incidence is exactly the parity of the number of available names on either side, by summing all equations on one side. Thus individual multiplicities beyond those parities are immaterial.

[Tree propagation](trees.py) records these data from the single knot. For every pair of possible supplying knots, possibly equal, use the [legal threshold](../../READ-THE-NEXT-SIX-20261212-001/exchange/threshold.md) and spend one name at each. All remaining names at a given knot are equivalent under **actual** transpositions of the relation. A birth on a single knot creates one new block. On distinct knots the new connection through the birth closes the unique path of blocks between them. Every block on that path joins the new block with all its incident knots. A block off the path is still attached through one knot only. This proves the update of the stored structure and freedom to keep one representative of each typed tree. The sorted recursive code from its one or two centers is exact. Every stored tree is reached by a legal tape, and induction now covers every legal tape. The live size $8+4n$ fixes the birth count $n$, so no comparison across different sizes is omitted.

For a marked pair, total the two counts of fillings of every branch at its two boundary values. Restricted to its unique path, each table has a two-by-two matrix counting the assignments on the sides. Make another by requiring the same assignment also after flipping both path bits. At a knot subtract the disallowed rows, taking their union with their flipped rows in the second matrix, without double subtraction. At a block only the parity equation applies. Multiply matrices along the path. The common settings use the flipped path because all internal bits are forced by the available word. If the diagonal and off-diagonal entries of the two products are $P,Q$ and $E,O$ respectively, the missing count is $2(P+Q)$ and the measurements are $(Q-O)/(P+Q),Q/(P+Q)$. The auxiliary $E$ is withheld from all matching.

## One map for the whole pattern

A zero first count is a full symmetry under the transposition. These transpositions give classes, and every internal permutation preserves the relation. Quotient only by those classes, retaining their sizes, internal labels and the labels between every two classes. The [matcher](partition.py) checks equality of every label it combines. A row signature filters candidates. Backtracking decides the full isomorphism while retaining fixed marks. The same reasoning applies to the [separate size bound](../reduced/proof.md).

In each measured isomorphism class the [census](census.py) takes one reference. For every later representative tree a single isomorphism to that reference suffices **provided** all symmetries of the reference have been checked. Fix the classes in order. For each position and every attainable image of it while preserving all earlier positions, choose one such map. Their compositions and inverses generate all automorphisms, by cancelling one image after another. Check each generator on every possible mark, so composition preserves the desired update property. A map proved to carry the entire labelled tree to the other one already commutes with the birth. Every other tested map is lifted to a chosen pair in every legal class combination. Compare outputs using the old class mapping restricted to survivors, retaining an additional class for the six new names. All permutations within the surviving parts and among the fresh names preserve the answer. This excludes a spurious pass by separately rematching two outputs.

## Counts and scope

| Birth being predicted | Representative input trees | Different measured patterns | Legal named proposals on the representatives |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 28 |
| 2 | 1 | 1 | 66 |
| 3 | 2 | 2 | 240 |
| 4 | 6 | 6 | 1,140 |
| 5 | 21 | 21 | 5,796 |
| 6 | 78 | 78 | 28,264 |
| 7 | 304 | 303 | 140,456 |
| 8 | 1,239 | 1,221 | 707,434 |
| 9 | 5,254 | 5,074 | 3,610,348 |
| 10 | 22,945 | 21,548 | 18,617,978 |
| Total | 29,851 | 28,255 | 23,111,750 |

[Exact rows](through-ten.jsonl). There were 1,295,599 legal choices of supplying knots on the representatives, 1,596 comparisons between different trees and 53,080 internal generators. Of those 54,676 maps, 37,350 lifted directly and 17,326 required 583,550 marked comparisons. No discrepancy. These counts weight a representative tree once, with individual legal choices counted by their multiplicities. They are neither numbers of ordered histories nor a frequency estimate.

The [independent control](control.py) performs the physical conjunction and forgetting operation. It compares the missing total, both input fractions, the extra common count and legality on all trees through five births and every row-signature collision at six and seven births plus 32 further trees without replacement per size, seeds 1015 and 1016. All [4,965 supplying pairs on 208 trees](control.json) agreed. See the [independent audit](../review/main.md) and the [first controls](../first/check.md).

## Why the rest of the pattern matters

An [18-birth physical tape](two.json) contains two pairs with $d=0,u=2/3$. Spending $(41,42)$ gives $u'=8/15$ between new names. Spending $(97,98)$ gives $12/23$. They differ in the common count for equal rows, and one member has 3 possible partners in the first case and 25 in the second. The [replay](two.py) therefore rejects a rule consulting just the two numbers **on the spent pair**. It is no counterexample to the whole-pattern question. The [general proof](../transfer/proof.md) explains why the whole pattern always suffices for this particular output.

## Reproduction

From this directory use the following commands. Timings through births 6, 8, 9 and 10 were 0.07, 2.95, 25.92 and 215.67 seconds. The final full rerun reproduced the rows in 217.78 seconds at 605,656 KiB peak resident memory. The pilot and complete physical check took 0.29 and 3.83 seconds, the latter at 93,088 KiB. The separate 18-birth comparison took 0.35 seconds. Birth 11 and beyond were not run as an unrestricted history census. The independent component-size proof and arbitrary-size cases address longer histories by different arguments.

~~~bash
set -eo pipefail
timeout 555s prlimit --as=1610612736 -- python3 -B census.py 10 | cmp - through-ten.jsonl
timeout 100s prlimit --as=536870912 -- ../../../.venv/bin/python -B control.py | cmp - control.json
timeout 35s prlimit --as=536870912 -- ../../../.venv/bin/python -B two.py | cmp - two.json
~~~
