# Three is the limit on the isolated repeating pattern

**At every finite length, the isolated two-distinction-per-level pattern admits at most three compatible crossing strict triples. Three are attained from level 12 onward.** The upper bound also covers four crossing triples that contain no sign. The result concerns the raw laws of this pattern alone. A larger stage can have additional raw laws and additional strict triples. [Counts and positive witness](pattern_fourth_result.json)

## Which pairs can coexist

Write `P_t = (x_t,y_t)` throughout this note. At even levels these names are `(u_t,v_t)`. At odd levels they are `(v_t,u_t)`. Past the four initial laws the two laws at level `t` require `not-all-equal(x_t,y_{t-1},y_{t-2})` and `not-all-equal(y_t,x_{t-1},x_{t-2})`.

Two distinct triples in a compatible family may have zero, one or two blocks in common. Their other blocks are disjoint down to individual raw distinctions. The finite-state check below establishes both claims for arbitrary raw block choices and all finite lengths.

1. **Two common blocks.** No such pair has disjoint remaining blocks.
2. **One common block.** Every such pair has five blocks of the following form, up to exchanging `x` and `y`, exchanging the two triples and permuting the private blocks of each triple.

| Block | Three raw distinctions |
| --- | --- |
| A | `c` and `P_1` |
| B | `P_2` and `y_i`, with `i ≥ 6` |
| C | `P_3` and `x_6` |
| D | `P_4` and `x_j`, with `j ≥ 7` |
| E | `P_5` and `y_k`, with `k ≥ 8` and `i ≠ k` |

The triples are `ABC` and `CDE`. Any two such pairs in one compatible family use the same block containing `P_1`, the same block containing `P_2`, and likewise for `P_3` through `P_5`, because partially overlapping blocks cannot coexist. The two pairs would therefore be the same pair. Any further triple in that family must use three blocks disjoint from the sign. Two further triples would use at least five additional blocks because two common blocks are impossible. This would require at least ten blocks in a grouping that has room for nine. If a family contains no sign, every pair of its triples must be disjoint, so four would require twelve blocks.

## How the search covers every length

A marked word assigns each raw distinction either a block name or no name. Each block must receive exactly three names. For a pair sharing two blocks the two readings use `ABC` and `ABD`. For a pair sharing one they use `ABC` and `ADE`. A raw distinction receives at most one mark. Repeated occurrences of a mark in one raw law reject the word. This checks the study's raw separation condition even when the law's youngest distinction is unmarked. The test is applied exactly when that law exists.

It suffices for the upper bound to require that `000` never occurs on either triple of majority readings. Every strict triple passes this requirement. Keeping all words that pass it lets any extra, weaker candidate challenge the bound.

For one marked triple, `000` is attainable exactly when some raw assignment uses at most one `1` in each block. After reading a prefix, the state records the count of the marked places for each block and eight sets of possible assignments to the last two raw pairs. For a subset `S` of the three blocks, its set permits one `1` in each block in `S` and none in the others. Of the 128 assignments to `a,b,c,P_0,P_1`, precisely 36 satisfy the initial laws, giving 14 possible last-two-pair assignments. A new raw pair must obey both of its laws. If one of its marks takes value `1`, it spends that block's allowance. A block with three places read may use its whole allowance on the prefix. At the end a triple excludes `000` exactly when all three counts are three and the set permitting all three allowances is empty.

For pruning, the same calculation runs backward on a suffix with the remaining counts. If some raw boundary assignment belongs to the prefix set for `S` and the suffix set for the complementary allowance, the prefix and suffix paste to a raw `000` assignment. This is also necessary, since the ones of any such assignment can be allocated to the two sides. A block entirely on one side can use its whole allowance there. For each count vector the calculation retains the componentwise smallest suffix records. Replacing a suffix record by a smaller one can only make avoiding every paste easier. Each raw-pair transition preserves inclusion. The checker verifies coverage from the empty suffix and under prepending every admissible marked or unmarked pair, with **42,374** inclusion checks. Thus if every retained suffix pastes, every actual continuation pastes. The search then safely discards the prefix. These suffix tests allow every colouring of the remaining positions, including ones that would later fail raw separation.

The search runs two such reading states together. It retains the last two pairs of marks for raw separation. The one-common-block case also tracks the 16 ways to name and orient the displayed pair. It tries every legal marking of the seven initial distinctions and every marking of every later pair. Every visited state is expanded once. Once the set of new states empties, further length can only revisit a state whose continuations were already checked.

| Pair search | Distinct states reached | Accepted states matching the displayed pair | Other accepted states |
| --- | ---: | ---: | ---: |
| Two common blocks, other blocks disjoint | 799 | 0 | 0 |
| One common block, other blocks disjoint | 6,989 | 336 | 0 |

The counts refer to reading states. A state may represent arbitrarily many raw placements. Removing one of the two permitted `x,y` orientations makes 168 accepting states fail recognition. Two implementations reproduce both searches. The direct roster audit also compares the marked-word reader to explicit projection. [Python search and closure checks](pattern_fourth_check.py) · [Second implementation](pattern_fourth_language.cpp) · [Fixed-roster audit](pattern_audit.json)

## A strict third from level 12 onward

Take `i=6`, `j=7`, `k=9` in the table. Let `F` contain `P_10` and `y_7`, `G` contain `P_11` and `y_8`, and `H` contain `P_12` and `x_9`. The triples `ABC`, `CDE` and `FGH` use the partial grouping `{C,F}`, `{A,D,G}`, `{B,E,H}`. This is the study's reading with at most three blocks per group. All 24 raw names in the eight blocks are distinct. Listing the **112,402** allowed raw assignments at level 12 gives all six unequal words and neither equal word on each triple. All **208** comparisons, eight block readings against 26 individual laws, admit opposite readings at the same local assignment. [Explicit positive check](pattern_fourth_result.json)

Every raw state extends by at least one next pair. Each of the eight readings also varies between two witnesses with the same last two raw pairs. Extending those two witnesses identically preserves agreement on all later laws. The first added laws use distinctions from `P_11` and `P_12` in different marked blocks. Later laws can contain at most one of the original marked distinctions. This preserves raw separation, all six words and every local ambiguity at every greater finite length.

From the repository root, run the pilot and then the full independent check.

```sh
folder=research/ONE-BLOCK-20261201-001/referee-R1
export OMP_NUM_THREADS=1
ulimit -v 1572864
.venv/bin/python -B "$folder/pattern_fourth_check.py" --through 3 --output "$folder/pattern_fourth_pilot.json"
.venv/bin/python -B "$folder/pattern_fourth_check.py" --output "$folder/pattern_fourth_result.json"
```
