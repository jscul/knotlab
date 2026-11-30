# The four laws behind the 122 readings

All 122 majority triples have the same four-law explanation. There are 61 occurrences of the arrangement on 36 measured stages from 29 census starts. Each occurrence supplies two triples. A comparison of the complete lists matched the stage, all three blocks and every needed law in all 122 cases. [Complete four-law catalogue](local_catalogue.json) · [List comparison](local_crosscheck.json)

## The arrangement

Take three distinctions `a,b,c` subject to not-all-equal. For each `x` among them, take two further distinctions `u_x,v_x` and a law `NAE(x,u_x,v_x)`. All nine distinctions differ. Choose either cyclic permutation `s` of the three original distinctions. For each `x`, read the majority of `(s(x),u_x,v_x)`.

Suppose all three majorities equal `d`. At least one original distinction equals `d` and at least one has the opposite value. Whenever `x=d`, its law makes at least one of `u_x,v_x` differ from `d`. The majority can then equal `d` only if `s(x)=d`. Following the cyclic permutation forces all three originals equal. This excludes 000 and 111. Conversely, for any allowed original word, choose both `u_x` and `v_x` equal to the opposite of `x`. The three readings now give the complement of that original word, up to their displayed order. This realizes all six nonconstant words.

In the first grown example the original distinctions are 0, 1 and 2. The three pairs are (3,4), (5,6) and (9,10) respectively. The last pair belongs to a birth. Swapping 0 with 1, their corresponding places and the matching places of births exchanges the two successful triples. The relabelling respects the initial knots, the first-round births and the second-round births separately. The stage admits both readings and supplies no unique choice between them. [Relabelling](local_crosscheck.json)

## Sufficiency, necessity and origin

| Check | Result |
| --- | --- |
| The four laws in isolation | 162 of 512 raw states. Each of the six upper words has 27 realizations. |
| All partitions of nine distinctions into three blocks | 280 examined. Exactly the two cyclic partitions bind their majorities. Both pass the single-knot test. Eight partitions meet the strict condition, and all eight admit equal majorities. |
| Remove one of the four laws in isolation | Every deletion restores 9 raw states for each of 000 and 111. If NAE is written as two ordinary clauses, excluding 000 requires both clauses of the original three-place knot and the clause forbidding 000 from each of the other three. Excluding 111 gives the complementary list. |
| The arrangement on the whole grown stage | For each of the 122 triples the catalogue gives six allowed words, distinct full-stage witnesses for both poles following each of its four deletions, and a pivotal single-distinction flip for every member of every block. |
| Other stage laws | All can be removed together. Each of the four is necessary even in the full stage and the four suffice, so they form the unique inclusion-minimal set. The surrounding stage has 6 to 12 laws. |
| Effect of the surrounding laws on the nine raw distinctions | All 162 local states extend in 58 occurrences. Only 138 extend in three occurrences. All six upper words occur in each. |
| How many of the four laws came from growth | 9 occurrences need one birth, 15 need two, 10 need three, and 27 need four. The 61 occurrences reduce to 50 distinct combinations of start and four laws when a later visit to the same arrangement is counted once. |

A pivotal flip changes a single raw distinction and that block's majority while preserving the stage laws. Every block misses at least one of its three members at every knot. The flip at that member therefore gives two states agreeing on the knot and disagreeing on the majority. This proves the single-knot condition directly for each recorded reading. The static four-law and six-law controls also pass the canonical check with their nine raw distinctions quantified and each upper distinction used as the contact in turn. [Counts, clause deletions and canonical checks](local_controls.json)

The complete four-law arrangement already occurs without growth as census entry 61, the fixed start with supports (0,1,2), (0,3,4), (1,5,6), (2,7,8). Both cyclic readings occur there. The growth history identifies a genuinely needed birth in the sampled examples. The fixed start gives exactly the same upper relation and local law-deletion results. Formation of those upper readings or their subsequent use by growth requires separate evidence. [Census lookup](local_catalogue.json)

## The six-knot strict control

The supplied stock-take example has three groups `a,b,c` of three distinctions. It puts NAE on `(a_i,b_i,c_i)` and `(a_i,b_i,c_{i+1})` with indices cyclic. Each distinction appears twice. If all majorities are 0, there are at most three ones. All six knots need a one, so exactly one distinction in each group is 1 and every knot gets exactly one. The chosen `a` and `b` must have different indices. Their four incident knots leave the two knots at the remaining index. Those two knots have different `c` distinctions, so the one surviving choice in group `c` cannot serve both. Complementing excludes 111.

Enumeration gives **126 allowed states out of 512**, with upper multiplicities **0, 19, 22, 22, 22, 22, 19, 0**. Each of the six deletions restores two states for each pole. Of all 280 partitions, 10 give the six-word majority relation, all needing the six laws. Exactly four partitions meet the strict condition, and all four pass. Parity gives no bound triple. These counts show the strict test succeeds on a supplied closed system. The argument for a connected system with a loose distinction is in the [strict analysis](local_strict_argument.md).

## Reproduction

From the repository root, run the following after the independent full census has written `census_results.json`. Each script times a prefix first with the same settings. The four-law catalogue uses the earlier independent ordinary-growth rule. It checks knot and distinction counts in each recorded history, and checks the complete first example's ordered supports at rounds one and two against the replay.

```sh
ulimit -v 2000000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tools
d=research/ONE-RULE-20261130-001/referee-R1
for check in local_controls local_catalogue local_crosscheck
do
    .venv/bin/python -B "$d/$check.py" --pilot
    .venv/bin/python -B "$d/$check.py"
done
```
