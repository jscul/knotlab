# Exact census of the indexed disagreement count

For each physical incidence tree, recover the raw disagreement count among missing words by multiplying the exact missing count by the missing disagreement fraction. This is equivalent to the allowed count $C_{ij}$, since their sum is $2^{N-1}$. Only this raw count is used to find candidate maps. The missing total and both exact fractions are used to test the relation after a candidate map has been found. The [two-fraction inverse](../../OLD-MEETS-NEW-20261212-001/general/proof.md) makes this exact. Agreement of those fractions under the map is equivalent to agreement of the complete named relation.

## Coverage

| Opening rank | Typed physical trees | Raw $C$ orbits | $(C,B)$ orbits | Relation orbits | Named legal offers on representatives |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 | 1 | 28 |
| 1 | 1 | 1 | 1 | 1 | 66 |
| 2 | 2 | 2 | 2 | 2 | 240 |
| 3 | 6 | 6 | 6 | 6 | 1,140 |
| 4 | 21 | 21 | 21 | 21 | 5,796 |
| 5 | 78 | 78 | 78 | 78 | 28,264 |
| 6 | 304 | 303 | 303 | 303 | 140,456 |
| 7 | 1,239 | 1,221 | 1,221 | 1,221 | 707,434 |
| 8 | 5,254 | 5,074 | 5,074 | 5,074 | 3,610,348 |
| 9 | 22,945 | 21,531 | 21,538 | 21,548 | 18,617,978 |

All legal named continuations are represented. At any supplying knot, its living names are interchangeable in the actual relation. The generating step tries every legal pair of supplying knots and retains one of each exact typed incidence tree and a representative tape. Isomorphisms of the stored trees preserve their defining product of local predicates and commute with birth. Induction gives the cover and the multiplicities of the represented named histories. Counts of histories, maps and offers are exact integers. They provide no weighting of the ensemble of representatives. [Tree proof and transition](../../TWO-COUNTS-20261212-001/tree/check.md)

Within an indexed table, join names whose transposition preserves the entire raw table. These classes and their sizes are invariant under every table bijection. The quotient retains the raw label inside each class and on each pair of distinct classes. Backtracking tests every quotient isomorphism, with row signatures used as necessary filters. Within each mapped raw class the calculation reduces only by actual interchangeability, detected by zero exchange loss. Every bijection between two such classes defines a matrix of their true exchange-class intersections. Two bijections with the same matrix differ by actual exchanges on source and target, so one map represents each matrix. Its multiplicity is the product of the source and target class-size factorials divided by the product of the intersection factorials. Values of this test are unchanged by products of these exchanges. At rank eight the calculation already finds a raw transposition which is not an actual exchange, so the refinement matters.

For every map preserving the whole relation, the same join and existential projection give all current and later permissions, relation products and raw tables under the original correspondence and any bijection of the six outputs. For a map failing the full relation test through rank five, the replay tries every possible payment up to true source-and-target exchange. It compares all supported survivor pairs and the new pairs in the successor using the restricted original map. It separately compares the raw tables and actual relations under every possible fresh simultaneous renaming. The extension from six through nine tests the raw-to-relation comparison and does not repeat all these marked checks.

## First marked failures

| Opening rank | Raw-table automorphisms | Fail to carry relation | Fail a current offer | Fail a marked successor offer | Some corresponding successors have nonisomorphic raw tables |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0–2 | 46,696,320 | 0 | 0 | 0 | 0 |
| 3 | 8,236,339,200 | 597,196,800 | 0 | 0 | 597,196,800 |
| 4 | 7,256,538,316,800 | 71,066,419,200 | 0 | 29,859,840,000 | 71,066,419,200 |
| 5 | 390,797,225,164,800 | 54,392,684,544,000 | 1,791,590,400,000 | 6,987,202,560,000 | 54,392,684,544,000 |

Each row sums automorphisms over the physical tree representatives. All these witnesses preserve the unordered opening part sizes by construction.

- At rank three, spend $(1,2),(3,4),(9,10)$. Exchange the live issues $15,\ldots,20$ and $21,\ldots,26$ and leave all other names fixed. This preserves $C$ on the one part of 20. The corresponding legal payments $(5,15)$ and $(5,21)$ have successors with different raw count histograms, which excludes every new renaming. This is a symmetry of one opening table.
- At rank four, spend $(1,2),(3,4),(5,9),(6,15)$ and exchange the two live sixes beginning at 21 and 27. After the payment $(7,10)$ in both copies, $(8,21)$ is refused and its image $(8,27)$ is offered.
- At rank five, spend $(1,2),(3,4),(5,6),(7,9),(15,21)$ and exchange the live sixes beginning at 27 and 33. The current pair $(8,27)$ may pay and its image $(8,33)$ may not. The opening parts are $(12,16)$.

The literal check derives these witnesses by trying all four hidden assignments in an existential join. It confirms the full opening table matches under the advertised map in all three cases. The prepared parity controls both have raw allowed count 96 on every pair. Their 8 versus 12 offers and different size lists confirm that adding $B$ can change the prepared comparison. The reached paper examples at rank four are a second control. Their sizes and all 276 current permissions agree, while the raw count histograms differ.

## First distinct anonymous openings

Rank nine is the first rank in this census with two distinct anonymous relations in the same raw-table orbit. There are 16 such table orbits, containing 18 unordered pairs of distinct anonymous relations. The 18 pairs have 30 pairs of typed physical representatives. Ten pairs still agree on $B$, whether counted as pairs of relations or of physical representatives. The raw/orbit statistics here compare all possible bijections, including the residual symmetries of each quotient. A marked failure in an earlier table symmetry does not supply two different anonymous openings. [Orbit and relation-class index](collisions-index.json)

Immediate $D$ separates three of the ten equal-$B$ pairs. Here $D$ asks if the second payment spends two issued slots of the first payment. In the first separating record both openings have one part of 44. Their exact probabilities are $2393/165528$ and $1721791/118624616$. The second exceeds the first by $1613515/27891612837$. Starting from the same eight names, the two histories in that record are

~~~text
Left:  (1,2), (3,4), (9,15), (21,22), (23,24), (27,28), (29,33), (45,46), (47,51)
Right: (1,2), (3,4), (5,9),  (10,21), (27,28), (29,30), (33,39), (45,46), (47,51)
~~~

The certificate lists the whole correspondence and the surviving names in each group. The zero-based map on its ordered raw classes is $(1,5,6,4,0,3,2,7,8,9)$. All first pairs in either opening cost $1/946$. The left allocation counts of first pairs by issue part size are 28 at size 20, 56 at 34, 392 at 46 and 470 at 48. The right counts are 36 at size 24, 48 at 30, 432 at 46 and 430 at 48. For each issue part size $s$, the second-payment chance is $30/[48(s-1)]$. Thus the witness separates an event on one common anonymous tape and rank nine is the earliest feasible opening for such a separation. Full replacement from these openings is outside this census. [First separating record](collisions-nine.jsonl)

The independent rank-nine replay enumerates every block-parity filling directly and applies the local missing-word restrictions. For a first payment on $x,y$, a surviving name $z$ can pay with the new issue exactly when the old missing relation contains the four words $w$, $w^{xy}$, $w^{xz}$ and $w^{yz}$ for some $w$. The hidden incidence changes in this test are forced along the paths joining the flipped names. This calculation matches the full raw table under each advertised map, every exact issue-part-size allocation and all $D$ probabilities for the 30 physical pairs on 41 trees. It uses neither the matrix measurement routine nor the successor tree update. [Direct rank-nine check](independent_nine.py)

## Reproduction

From the repository root:

~~~sh
timeout 45s prlimit --as=536870912 -- python3 -B research/PAIR-FORECAST-20261215-001/census/check.py 5
timeout 100s prlimit --as=1610612736 -- python3 -B research/PAIR-FORECAST-20261215-001/census/check.py 9
timeout 100s prlimit --as=1610612736 -- python3 -B research/PAIR-FORECAST-20261215-001/census/check.py 9 --extract-collisions
timeout 20s prlimit --as=536870912 -- python3 -B research/PAIR-FORECAST-20261215-001/census/literal.py
timeout 25s prlimit --as=536870912 -- python3 -B research/PAIR-FORECAST-20261215-001/census/independent_nine.py --all
python3 -B research/PAIR-FORECAST-20261215-001/census/index.py
~~~

The rank-three pilot took 0.03 seconds. The complete rank-five replay took 0.41 seconds and 22 MiB. The rank-eight pilot took 8.22 seconds and 204 MiB. The full comparison through rank nine took 51.49 seconds and 799 MiB. The separate extraction took 28.56 seconds and 776 MiB. The independent literal check took 0.17 seconds. The rank-nine check ran a three-pair pilot, then checked the first separating pair in 0.10 seconds and all pairs in 1.89 seconds. [Through five](through-five.jsonl) · [Through nine](through-nine.jsonl) · [Rank-nine collision records](collisions-nine.jsonl)
