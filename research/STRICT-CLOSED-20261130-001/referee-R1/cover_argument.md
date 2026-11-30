# Which closed stages can bind strict majorities?

Exactly two finite connected closed meeting patterns can do so. Both have six three-place not-all-equal knots and nine distinctions held twice. In one pattern one pair of knots shares two distinctions, and in the other three pairs do. They have two and four successful strict partitions, respectively. The exclusion of every other pattern already follows from requiring that 000 be absent. It covers every finite arity of at least three, with distinct places at each knot.

## Forgetting unread distinctions

Choose three disjoint blocks of three distinctions. Each knot holds at most one member of each block. Fix the nine read values and consider the parts joined by shared unread distinctions. An unread part containing a cycle permits every fixing. Keep one cycle, choose a tree from each remaining knot to the cycle and assign the other unread distinctions freely. Settle the attached knots from their ends inward, choosing their last free value to differ from an assigned place. On an even cycle alternate the values. On an odd cycle choose a knot where the two consecutive values agree, opposite to that knot's assigned third place, and alternate on the rest. A pair of knots sharing two unread distinctions gives an even cycle of length two. [Elimination argument](../../ONE-RULE-20261130-001/referee-R1/local_strict_argument.md)

Every other part has a tree of unread distinctions, including a lone knot holding only read distinctions. Complement the occurrences at alternate knots of the tree. Eliminating a shared unread distinction between `NAE(t,P)` and `NAE(¬t,Q)` gives exactly `NAE(P,Q)`. Each list is nonempty since any group of `v` knots contracted so far has at least `3v−2(v−1)=v+2` places left. The resulting condition on the read occurrences is one signed not-all-equal. If one distinction occurs with both signs the condition is always satisfied. Occurrences with the same sign have the same value and each spends one of that distinction's two holdings.

There are 64 raw words giving three zero majorities. Each block contains no 1 or a 1 at one of three members. If 000 is absent, the signed conditions together exclude all 64 words. Take an inclusion-minimal set of conditions that does so. Every condition in the set has a private word which it excludes and every other selected condition allows. Complementing the whole stage interchanges 000 and 111.

## An essential part with unread distinctions

For a part with at least two knots, write `p,q ≥ 1` for the numbers of knots on alternating sides. Write `r,s` for the counts of read occurrences on the two sides, with repeats counted. The tree has `p+q−1` unread distinctions, each occurring once on each side. Hence

```text
r+p+q−1 ≥ 3p,   s+p+q−1 ≥ 3q,   p+q ≤ r+s−2 ≤ 16.
```

On each side every block contributes at most one occurrence per knot. These necessary conditions suffice for a finite exclusion check. It is safe to include a putative part satisfying the counts even if no such tree realizes it.

List the nonempty signed supports on the nine read distinctions, identifying an overall sign change. Retain each constraint excluding at least one of the 64 words. Enumerate the subsets of its named distinctions whose same-sign literals are repeated. Keep the inclusion-minimal repeat sets satisfying the two side counts and the per-block bounds. Replacing a repeat set by one of its feasible subsets leaves the excluded words identical and can only free holdings. This gives **9,418** candidate records for a part with at least two knots. A lone knot has exactly one member of each block, giving **27** other choices.

Distinguish a putative essential part with at least two knots and its private word. Up to names, the word has a 1 in zero, one, two or three blocks. Choose one representative of each case, taking the first member of each of the first corresponding blocks. Other chosen conditions must permit that word. The search chooses a condition excluding a still-uncovered word, spending at most two holdings per read distinction, until all words are excluded or some word has no available condition. For these other choices a constraint can be replaced by one permitting the private word, excluding a superset of its other words, and spending no more of any distinction. For the distinguished candidate, the first check groups choices only by permutations preserving the private word and by an overall sign change.

| Blocks with a 1 in the private word | Candidate records for the distinguished part | Classes preserving the word | Covers |
| --- | ---: | ---: | ---: |
| 0 | 1,165 | 15 | 0 |
| 1 | 874 | 53 | 0 |
| 2 | 724 | 79 | 0 |
| 3 | 655 | 54 | 0 |

This rules out every essential part with an unread distinction. A second implementation builds its catalogue by restricting each of the 64 raw words to every support. It checks all **3,418** distinguished records across the four cases individually, keeps every candidate for the other parts, and decides small remaining cases by Boolean feasibility. Its **516,524** remaining cases included **14,499** Boolean checks. It also finds covers when a single law can be the distinguished part, for 12 of 12 candidate laws in the third row and 9 of 9 in the fourth. An initial single-formula timing pilot was interrupted and supplied no result. Both completed calculations are exhaustive after elimination, independent of the size of the original stage. [First counts](cover_counts.json) · [First search](cover_check.py) · [Second counts and controls](cover_crosscheck.json) · [Second search](cover_crosscheck.py)

## The remaining single laws

The 27 choices each take one member of every block. Repetition of the same law cannot occur in a minimal cover. There are **15,246** nonempty sets of laws satisfying the two-holder bound. Check coverage and single-law deletions on each.

| Knots in minimal cover | Distinctions used | Used once | Pairs of knots sharing two distinctions | Labelled covers |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 6 | 0 | 0 | 54 |
| 6 | 9 | 0 | 1 | 324 |
| 6 | 9 | 0 | 3 | 108 |

In every row the chosen knots hold every distinction they use twice. No other knot can share one of those distinctions. Connectedness forces these chosen knots to be the whole stage. The four-law row cannot supply nine read distinctions. The other rows use all nine, and relabelling one representative of each row recovers all 324 or 108 labelled covers in that row. Since each law of the minimal cover has a private word, deleting it restores 000, and complementation restores 111. Assigning each block a constant realizes every nonconstant upper word. The separate six-knot truth tables check the single-knot reading condition and count the successful partitions. The resulting six-word relation passes the canonical knot test. [Canonical check](cover_knot.json)

The holder bound matters. In the pattern with three doubled pairs, replace one law on `x,y,z` with four laws on `(a,b,c)`, `(a,x,y)`, `(b,y,z)` and `(c,z,x)`, where `a,b,c` are unread. This uses three holdings each for `x,y,z` on the whole stage. Exactly **378 of 4,096** states satisfy the nine laws, realizing all six nonconstant majority words. Removing any of the four replacement laws admits two states per equal word. Removing any other law admits six per equal word. All 27 comparisons of one reading with one knot admit a pair of states agreeing at that knot and differing in the reading. [Nine-knot control](cover_crosscheck.json)

## Reproduction

Run from the repository root with a single process. Each pilot times a prefix of the same distinguished candidates used in its full calculation.

```sh
ulimit -v 2200000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=research/STRICT-CLOSED-20261130-001/referee-R1
.venv/bin/python -B "$d/cover_check.py" --pilot
.venv/bin/python -B "$d/cover_check.py"
.venv/bin/python -B "$d/cover_crosscheck.py" --pilot
.venv/bin/python -B "$d/cover_crosscheck.py"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json
```
