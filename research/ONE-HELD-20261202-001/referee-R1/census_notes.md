# Independent census of repeated patterns

All archived counts checked here agreed with the recount. The census treats a labelled pattern as a subset of the 27 possible laws taking one slot from each of three groups. A class permits relabelling the three groups and separately relabelling the three slots of each group. The independent recount tested all 512 first-layer states, including every word on each pair and triple in a top-binding pattern. It counted each class by the number of distinct labelled images under the 1,296 relabellings.

| Laws | All labelled patterns | Hold all nine slots | Hold all nine, faithful, bind the top | Strict classes at height 1 | Strict classes at heights 2 and 3 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 80,730 | 24,300 | 324 | 1 | 1 |
| 6 | 296,010 | 153,828 | 11,124 | 9 | 2 |
| 7 | 888,030 | 623,106 | 142,290 | 28 | 1 |
| 8 | 2,220,075 | 1,839,672 | 673,326 | 0 | 0 |

The last two columns use the 827,064-pattern census frame. The 59,994 patterns screened for self-forcing sets are 63 classes, of which 12 are strict at height 1. At both heights 2 and 3, none of the 63 classes has even a single law implied by all the others. Their towers are connected by shared distinctions because each coordinate of a law can be changed along a path in the base pattern. Faithfulness of the final tower follows from the first-layer check and the substitution theorem. Irredundancy then supplies faithfulness of every prefix under the closure lemma. Of the 153,738 five- to seven-law patterns, the other 93,744 have a differing pair in each group, so their height-3 towers are excluded by the eight-law self-forcing set. Of these 93,744, 108 are also disconnected by shared distinctions and 1,728 are connected by shared pairs.

| Class | Labelled patterns | Laws needed at the top at height 2 | At height 3 | Sizes reachable on held pairs at heights 2, 3 |
| --- | ---: | ---: | ---: | --- |
| Five-law class | 324 | 25 of 25 | 125 of 125 | 1, 1 |
| Six-law stock-take pattern P6 | 108 | 36 of 36 | 216 of 216 | 4, 8 |
| Six-law pattern with the same two C slots for two of its A–B pairs | 324 | 36 of 36 | 216 of 216 | 4, 8 |
| Seven-law class disconnected by shared pairs | 324 | 49 of 49 | 343 of 343 | At most 9, 27 |
| Seven-law paired class T7 | 1,296 | 12 of 49 | 10 of 343 | All 49 at height 2, gate excludes height 3 |
| Other seven-law paired class | 432 | 4 of 49 | 3 of 343 | All 49 at height 2, gate excludes height 3 |

Every specified middle crossing takes the six unequal words on both heights for these six classes. Both paired classes have zero implied laws at height 2. At height 3 in each, 96 laws can be broken alone and the remaining 247 laws still force one another. The T7 record's count of individually implied laws agrees with the size of the greatest self-forcing set after this extra check.

The strictness calculation retains the current slot labels in an independent substitution builder. It uses the recursive majority truth table, tests all eight words at the top and each specified crossing, and checks necessity one law at a time. Each returned deletion assignment was evaluated directly. The crossing-only test uses the independently checked base pattern at every substitution, since every upper law has one complete copy of that pattern on its three groups of readings. If a first-layer law is dispensable at the top, dropping any single underlying law under that first-layer law leaves all other first-layer laws enforced, so the top stays bound at every height. This excludes non-strict first layers from the strict taller census. The self-forcing check repeatedly drops exactly the laws that can be broken alone from the current collection until none can be dropped. It tests implications only for the 63 archived classes and the other classes that are strict at height 1.

## Scope checks

- The phrases “four classes” and “none among eight laws” need the nine-slot denominator wherever they appear. There are **92,745** faithful top-binding patterns of five to eight laws holding fewer slots. With a free value for the unheld slot, the six-law class `(A_i,B_i,C_j)` with the same two choices of `j` for all three `i` has 54 labelled patterns and passes the majority and deletion predicate through height 3. An eight-law class on eight held slots has 324 labelled patterns and passes at height 1 only. Counting such padded readings under A339 would require a decision about distinctions unused by the grown stage.
- In the same three-group reading, no pattern of one to three laws binds the top. Of 17,550 labelled four-law patterns, 54 bind the top and every one fails faithfulness. “The five-law tower is the smallest” can be stated as “Five laws are minimal for a faithful top-binding first layer in the three groups of three slots tested here.” The result leaves other readings and ways to choose covers outside the census.
- In `decision.md`, replace “They fall into 63 classes” after the definition using connectivity and absence of a self-forcing set with “All 59,994 patterns, in 63 classes, have no law implied by the others at heights 2 and 3. Together with shared-distinction connectivity this makes every connected order faithful at these heights.” The added observation supplies the connected orders that an empty self-forcing set alone leaves unresolved. Replace “The other open classes are not strict” with “Within these 63 classes, 12 are strict at height 1 and four at heights 2 and 3. Across all nine-slot cases, 38 classes are strict at height 1 and the same four are strict at heights 2 and 3.”
- Theorem 2's requirement of at least two slots in each group matters when the headline refers to whole towers generally. The pattern `(0,3,6), (0,3,7)` has a free top and gives a whole tower at every height under held-pair births. The laws share one pair, with a different third distinction in each. Giving the pair opposite values leaves all third distinctions free. Giving both pair values zero and every third distinction but one value one breaks just that one law. These assignments certify faithfulness and the absence of an implied law for the held-pair order.

Heights above 3, patterns with nine or more laws, and an unrestricted search over stages that choose covers crossing by crossing were not run in this census. The direct registered-gate prefix replay is a separate check.

## Reproduction

The base timing used the first 25,000 labelled patterns of each of sizes 6 to 8, including the full relabelling classes of representatives encountered. It took 1.12 s at 284,984 KiB peak resident memory. The tower timing used the first three classes in the order shown by the code, took 0.29 s at 24,404 KiB, and included an eight-law height-3 tower. The complete base and tower runs took 4.07 s at 285,232 KiB and 8.32 s at 130,756 KiB, respectively. The rowwise archive comparisons are built into both complete commands.

```sh
ulimit -v 3145728
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=research/ONE-HELD-20261202-001/referee-R1
.venv/bin/python -B "$d/census.py" base --sizes 6 7 8 --limit 25000
.venv/bin/python -B "$d/census.py" base --write
.venv/bin/python -B "$d/census.py" towers --limit 3
.venv/bin/python -B "$d/census.py" towers --write
```

[Base denominators and classes](census_base.json) · [Tower readings and archived row matches](census_towers.json)
