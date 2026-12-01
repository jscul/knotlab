# The paired births that supply the sign

The same 18 laws suffice for all eight named sign pairs at round eight on each of 15 census starts under the registered newest choice. Every one of those laws is necessary to retain those same eight pairs on its stage. One start, census entry 1565, already had 68 distinctions at that round. It fell outside the original read. The isolated pattern can supply three compatible strict triples, and our finite-state proof excludes a fourth at every finite length. [Counts and named embeddings](pattern_counts.json) · [All-length check](pattern_fourth_result.json)

## The raw laws

Write `P_t = {u_t,v_t}` for the two new distinctions at level `t`. In these formulas every name is a distinct raw distinction. Each listed triple carries the not-all-equal law.

| Part of the pattern | Raw laws |
| --- | --- |
| Beginning | `(a,b,c)`, `(b,u_0,v_0)` |
| Level 1 | `(a,u_0,u_1)`, `(a,v_0,v_1)` |
| Each level `t ≥ 2` | `(u_{t-1},v_{t-2},u_t)`, `(v_{t-1},u_{t-2},v_t)` |

On the 35-distinction round-eight stage from census entry 1598, the initial names are `(a,b,c)=(2,5,8)`. The pairs in order are `(9,10), (12,13), (15,16), (18,19), (21,22), (24,25), (27,28), (30,31), (33,34)`. Other stage laws can be omitted when checking these eight named pairs. Computing every eight-word projection after releasing each full-stage law shows that all 18 are needed across the eight distinct participating triples. Six of those triples need 14 laws individually and two need 16. The same counts hold on each of the 15 starts. This minimum concerns the reported block choices. [Deletion checks and exact substitutions at all starts](pattern_counts.json)

The search for this sequence of laws starts with every three-place law on each raw stage. It tries every assignment of its three roles, every second law sharing just the declared distinction and every continuation in the table with fresh names. It identifies the two orders obtained by interchanging all `u` and `v` names. Among 1,392 later stages this gives one copy on each of the same 15 starts in every round 7 through 12. There is no second copy on any of those stages. The two kinds of reading below give exactly the archived named sign pairs on all 56 sign-positive newest-choice stages originally read. An independent full-width reading matches all 4,192 additional named pairs on 19 of the 116 omitted stages. The other 97 have none. Every participating reading passes separate full-stage checks of its eight possible words and its ambiguity on each single raw law. [Search and word checks](pattern.py) · [Counts](pattern_counts.json) · [Full-width comparison](pattern_compare.json)

| Round | Copies on 232 recorded stages | Sign pairs supplied by each copy | Sign pairs supplied across these starts | Sign-positive stages also read in the original archive |
| --- | ---: | ---: | ---: | ---: |
| 7 | 15 | 0 | 0 | 0 |
| 8 | 15 | 8 | 120 | 14 |
| 9 | 15 | 36 | 540 | 13 |
| 10 | 15 | 96 | 1,440 | 13 |
| 11 | 15 | 200 | 3,000 | 8 |
| 12 | 15 | 360 | 5,400 | 8 |

## Why the counts agree

Index the two names in each pair by 0 and 1, for `u` and `v`. Let `x(t,s)` take the name at index `s` on even levels and the other name on odd levels. The sign can use either choice of `s`. If its last level is `r ≥ 8`, its one common block is `P_3 ∪ {x(6,s)}`. The remaining blocks are as follows.

| Kind of bound triple | First remaining block | Second remaining block |
| --- | --- | --- |
| First | `P_1 ∪ {c}` | `P_2 ∪ {x(i,1−s)}`, with `6 ≤ i ≤ r` |
| Second | `P_4 ∪ {x(j,s)}`, with `7 ≤ j ≤ r` | `P_5 ∪ {x(k,1−s)}`, with `8 ≤ k ≤ r` |

The four remaining blocks are mutually disjoint exactly when `i ≠ k`. Even at the same level, `x(t,s)` and `x(t,1−s)` are different. Choose `s` in two ways, `j` in `r−6` ways, `k` in `r−7` ways and then `i` in `r−6` ways. Different choices give different unordered pairs. Their number is **`2(r−6)²(r−7)`**.

This count holds for the displayed readings at every finite length of these paired laws. A grouping can contain at most one triple of each kind. Two distinct first-kind triples share the two members of `P_2` and the two of `P_3` in their respective blocks. For the blocks to be equal or disjoint both blocks have to agree, giving the same triple. The second kind has the same property at `P_3,P_4,P_5`. These two kinds alone therefore supply exactly two compatible triples through any of their signs. Any third or fourth on the whole stage must use another reading.

## Why the displayed readings remain bound

A state of the calculation remembers the previous two ordered pairs of binary values, giving 16 states. The two raw laws at the next level determine the allowed values for the next pair. Every state admits a next pair. Write `T` for the 16-by-16 Boolean relation of an unrestricted step. Multiplication composes relations. Direct multiplication gives **`T⁶ = T⁸`**. Hence a run of at least eight unobserved levels can lose two while preserving the relation between its ends. This preserves `x(t,s)`, which depends on the parity of `t`. [Transition calculation](pattern_uniform.py) · [Powers and counts](pattern_uniform.json)

Keep levels 0 through 8 fixed. To test all words of a triple, mark the remaining levels at which it reads raw values. There are at most two. Reduce each unmarked gap to at most seven levels, and discard levels after the last mark since every state extends. The last representative level is at most `8+2(7+1)=24`. To test ambiguity of a single block given one raw law, the block marks at most one later level and the law marks at most three consecutive levels. After the same reduction the last level is at most `8+2×7+1+3=26`. The reduced law still reads its original arrangement of consecutive levels. The marks preserve all joint values under test.

On the single length-26 pattern, all 802 representative triples, 42 of the first kind and 760 of the second, allow exactly the six unequal majority words. The calculation projects raw states directly as it runs the 16 states forward. For all 6,642 choices of a representative block and one law, two allowed states agree on the law and give opposite block majorities. Every raw law holds at most one member of each displayed block by the stated level separations. The same result covers shorter patterns because every state extends. As a control, swapping just the chosen member of `P_7` in a first-kind triple admits all eight words. A direct count on the first nine raw distinctions matches all 70 allowed states out of 512. [Counts and control](pattern_uniform.json) · [Canonical six-word check](pattern_relation.json)

## Other readings of the same raw laws

The complete stage from census entry 1598 gives the isolated pattern's complete strict readings in rounds 7 through 12. Every outside law holds at most one pattern distinction. The outside variables have one fixed assignment in each round that places both values on the outside members of **every** such law. Thus every assignment satisfying the pattern extends with the same outside values. A block ambiguous at every pattern law is ambiguous at each outside law as well. If that law holds one pattern distinction, two witnesses agreeing on any pattern law holding that distinction also agree on the outside law. A law having no pattern distinction observes the same outside values in all these extensions. Structural strictness is preserved in both directions. These facts justify taking precisely the full-stage rosters whose members all belong to the pattern. Each resulting word projection and single-law ambiguity was checked again by the 16-state calculation. [Outside assignments, counts and one third triple](pattern_isolated.json) · [Extraction and grouping test](pattern_isolated.py)

| Last level | All strict triples of the isolated pattern | Sign pairs admitting a third | Sign pairs admitting a fourth |
| --- | ---: | ---: | ---: |
| 7 | 225 | No sign | No sign |
| 8 | 379 | 0 of 8 | 0 |
| 9 | 587 | 0 of 36 | 0 |
| 10 | 857 | 0 of 96 | 0 |
| 11 | 1,197 | 0 of 200 | 0 |
| 12 | 1,615 | 96 of 360 | 0 |

At level 12 there are 144 choices of a sign and a third triple. The third uses three new blocks disjoint from all five blocks of its sign. Exactly 52 signs allow one third, 42 allow two and two allow four. The alternatives at a fixed sign cannot occur together on one grouping. These placements all use eight blocks in groups of at most three, the study's compatibility test. None of the 144 permits a ninth disjoint structurally strict block at level 12. One explicit placement persists at every greater length. Keeping its eight blocks fixed, the late-law ambiguity check reduces to level 22 by the same unmarked-gap argument. All 368 comparisons pass. At level 13 the actual ninth block `{a,u_13,v_13}` becomes available. All 48 ambiguity checks up to its sufficient level 23 pass. [Detailed counts and witness](pattern_isolated.json)

## Why every finite length excludes a fourth

There are two possibilities for a compatible pair of distinct overlapping triples. One whole block can agree, giving the sign, or two whole blocks can agree with disjoint remaining blocks. We tested each possibility over arbitrarily long sequences of the isolated paired laws. The test includes every arrangement that obeys structural strictness and excludes the all-zero majority word. These are necessary conditions for every strict triple. The one-block test also keeps track of which of the displayed ways of choosing names still fit. [Finite-state checks](pattern_fourth_check.py) · [Counts](pattern_fourth_result.json)

For each partial block choice, the calculation stores which values of the last two pairs are possible when each of the three block majorities must finish at zero. A block can contain at most one 1. The calculation records separately which blocks may still spend that allowance. Joining a forward and a backward calculation at the same pair state divides this allowance between the two parts. If every possible continuation permits three zero majorities, this prefix can be dropped. A backwards calculation checks all 42,374 inclusions needed to justify that pruning. The unrestricted forward search tries every marking of the seven initial raw names and each subsequent pair. Once it reaches no new states, increasing the number of levels cannot change the answer.

The two-block test closed after **799 states**, with zero accepting states. The one-block test closed after **6,989 states**. All **336** accepting states match the two displayed kinds, with either choice of the common member at level six. Omitting one of those choices misses 168 accepting states. These are counts of search states. The count of named sign pairs is the formula above. A separate check against direct raw projections at level 12 exercised every one of the 1,615 strict rosters and all structurally eligible results of swapping one of its members for its partner at the same level. In all six orders of each roster, 9,690 acceptances and 28,128 rejections agreed. [Fixed points and orientation check](pattern_fourth_result.json) · [Second enumeration](pattern_cpp.json) · [Independent tests of pruning](pattern_audit.json)

Four distinct crossing triples on at most nine blocks must have an overlapping pair, since four disjoint triples use 12 blocks. The two-block test excludes a pair with two common blocks. A pair with one common block must use the two displayed kinds. Any other triple overlapping that pair would form another sign and use one of those same two kinds, but a grouping can contain at most one of each. Thus both remaining triples would have to avoid the five blocks of the sign. Only four blocks remain available. Two triples on at most four blocks must share at least two, which the two-block test excludes. This proves the all-length upper bound of three on the isolated pattern. Extra raw laws or another beginning can require different calculations. [Full proof and persistent third](pattern_fourth.md) · [Counts](pattern_fourth_result.json)

## Reproduction

From the repository root run `bash research/ONE-BLOCK-20261201-001/referee-R1/pattern_replay.sh`. The checks use one process at a time. The pattern search implements its own reading of the raw laws. The comparisons consume the named rosters from the original archive and the independent `recount_wide.jsonl.gz` as data. [Commands](pattern_replay.sh)
