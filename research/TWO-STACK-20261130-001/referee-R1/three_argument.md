# Three holders suffice for the six crossing triples

There is a built stage with **27 three-place not-all-equal laws on 27 distinctions, each held three times**. It realizes exactly the same 126 lower-majority words as the frozen six-law upper system. Each of its 27 laws is needed both for its own upper triple and for the top. Every lower and upper reading passes the single-knot control. The construction was found during this review. [Exact counts and witnesses](three_carrier.json) · [Independent count](crosscheck_three.json)

## The laws

Write the nine disjoint blocks of three as `A_i`, `B_i`, `C_i`, with `i` taken modulo three and members numbered 0, 1, 2. Each block supplies its ordinary majority. The three upper readings take the majorities of the three A majorities, the three B majorities and the three C majorities. For every `i,p,q`, use one law on `A_i[p]`, `B_i[q]` and the C distinction in the table.

| `p` / `q` | 0 | 1 | 2 |
| --- | --- | --- | --- |
| 0 | `C_i[0]` | `C_(i+1)[0]` | `C_(i+1)[1]` |
| 1 | `C_(i+1)[1]` | `C_i[2]` | `C_i[0]` |
| 2 | `C_i[2]` | `C_(i+1)[1]` | `C_(i+1)[2]` |

Each A or B distinction occurs three times. The three C distinctions in a block receive `(2,0,2)` holdings from their own table and `(1,3,1)` from the preceding one. Every law uses one member of each of three different lower blocks. No pair of distinctions occurs in two laws. A growth rule requiring every new law to include an already co-knotted pair cannot reach this exact stage from one founder.

## Why the readings take exactly 126 words

Suppose `A_i` and `B_i` have the same majority `s`. Each pair of members both equal to `s` forces its table entry to `1−s`. If at least one block is constant, the remaining pairs include two distinct members of each C block. In the current C block, members 0 and 2 each occur in distinct rows and columns. In the next C block, member 1 occurs in all rows and columns, and the entries for members 0 and 2 have distinct rows and columns.

If both blocks are nonconstant, let `p,q` be their minority positions. The entry `(p,q)` is forced to `s`. The four entries outside row `p` and column `q` are forced to `1−s`. In seven of the nine choices, the same C distinction receives both values. The exceptions are `(0,1)` and `(2,2)`. Both force current C members 0 and 2 to `1−s`. The former also forces next C members 1 and 2, and the latter next C members 0 and 1. Thus both C majorities are `1−s` in every allowed state with equal A and B majorities.

Consequently the lower-majority word satisfies both crossing laws on `(A_i,B_i,C_i)` and `(A_i,B_i,C_(i+1))` for every `i`. Conversely, assign every raw member of each block the corresponding bit of any word satisfying those six laws. Every lower law then holds. Exactly 126 of the 512 words satisfy the six laws. If the top A and B readings are both zero, some `i` has both lower A and B readings zero. That forces the two C majorities at `i` and `i+1` to one, hence the top C reading is one. Complementation excludes 111. Taking each of the three whole groups constant realizes every nonconstant top word. The six-word relation passes K1–K3 at each crossing triple and at the top. [Canonical check](three_knot.json)

## Exact counts and deletion

Of the `2^27` raw assignments, **42,946** satisfy all 27 laws. In A, B, C order, the counts of `001,010,011,100,101,110` are **6,517, 7,482, 7,474, 7,474, 7,482, 6,517**. In the abstract upper system, deleting any one of its six laws admits two nine-bit words per equal top word. In the raw stage, deleting a law admits both equal top words, with 150 to 232 raw assignments per equal word. Requiring its own crossing triple to have that *same* equal word leaves 72 to 198 assignments. The exact counts below repeat at each of the three indices. Complementation gives the same count for 111.

| Deleted `(p,q)` | Top 000 | Top and own crossing triple both 000 |
| --- | ---: | ---: |
| `(0,0)` | 156 | 156 |
| `(0,1)` | 198 | 198 |
| `(0,2)` | 232 | 154 |
| `(1,0)` | 162 | 72 |
| `(1,1)` | 150 | 150 |
| `(1,2)` | 150 | 150 |
| `(2,0)` | 156 | 156 |
| `(2,1)` | 232 | 154 |
| `(2,2)` | 198 | 198 |

For example, delete `(0,0)` at index `i`. Give `A_i,B_i,C_i,C_(i+1)` the member words `010,001,001,110`, in member order 0, 1, 2. Set `A_(i+1),B_(i+1)` to constant 0, 1, set `A_(i+2),B_(i+2)` to constant 1, 0, and set `C_(i+2)` to zero. Exactly the deleted law fails and the top and its own crossing triple both read 000. The count file gives a full raw witness of this kind for every deletion. [Counts and witnesses](three_carrier.json)

For locality, choose a watched law and one of the three whole groups A, B, C. Give the other two groups opposite constant values. Every law now holds whatever the watched group does. Leave its one distinction in the watched law at zero and change all its other members from zero to one. The watched law keeps its three values. All three lower majorities in that group and its top reading change. This gives certificates for all **12 × 27 = 324** comparisons. It also shows that each within-group triple of lower majorities is free. [Explicit pairs of states](three_carrier.json)

## Why one direct cover per crossing triple misses this construction

For a *separate* direct cover on three raw blocks, there are 27 possible laws, one member per block. Each of the 64 raw words with all three majorities zero has at most one member equal to one in each block. A set of laws binds the triple when it excludes all 64. Complementation excludes the other equal word, and constant blocks realize all six nonconstant words. Giving two blocks opposite constants leaves the third free, which proves the single-knot control.

| Number of laws | Sets checked | Sets excluding all 64 | Inclusion-minimal sets | Sorted member holdings in the three blocks |
| --- | ---: | ---: | ---: | --- |
| 1, 2 or 3 | 3,303 | 0 | 0 | — |
| 4 | 17,550 | 54 | 54 | `(0,2,2)` in every block |
| 5 | 80,730 | 1,566 | 324 | `(1,1,3)` in one block, `(1,2,2)` in each other block |

In the frozen upper arrangement every lower block belongs to two crossing triples. If each crossing triple has its own independently sufficient direct cover, a pair of covers sharing a block has at most nine holdings to spend there. Each needs at least four, hence at most five. Every cover must be inclusion-minimal if every base law is needed at the top. Two four-law covers cannot share a block at capacity three, since their two sets of doubly held members have to intersect. Two five-law covers exceed the total of nine. A five-law cover can meet a four-law cover only at its one block with holdings `(1,1,3)`. It needs three meetings, so the separate-cover construction is impossible. [Direct enumeration](three_direct.json)

The 27-law stage enforces two crossing triples together. At index `i`, the four laws using `C_i` alone allow raw member words `A_i=100`, `B_i=001`, `C_i=001`, with all three majorities zero. Laws using `C_(i+1)` prevent its extension. The earlier two-holder elimination of unread distinctions also relies on having at most two occurrences of each unread distinction. Increasing a capacity in its final cover count cannot settle the general question.

## Scope and reproduction

The construction answers the frozen test of six crossing triples. Each of the three blocks read at the top allows all eight internal majority words. Indeed the independent check finds that exactly the six crossing triples, out of all 84 three-member subsets of the nine readings, are constrained. Any regrouping into three bound triples must therefore use one A, one B and one C reading in each. Making A all one and B and C all zero then gives top 000 for that regrouping. The distinct request that all three reading blocks themselves be bound has no witness with this joint image. The least number of raw laws among arbitrary carriers was not determined. [All 84 projections](crosscheck_three.json)

The search uses one law for each A/B pair in the table at index `i`. Merging the tags for current and next C members gives three groups of three entries, with 280 partitions after simultaneous member renaming. For each partition, the 510 choices assigning at least one entry to each C block give 142,800 tables. Exactly 216 cover both triples, and removing any entry destroys that property in all 216. The displayed table is the first such choice in the recorded order. This count weights each table in this stated list once. [Search](three_paired.py) · [Counts](three_paired.json)

The count conditions on the 512 assignments to the three C blocks. At each index it enumerates `8 × 8` assignments to the associated A/B blocks. With the C blocks fixed those choices are independent across the three indices, so their products count all `2^27` assignments. A second calculation checks the raw laws with packed truth tables and reproduces the top, own-triple and simultaneous deletion counts at all 27 laws. [Conditional count](three_carrier.py) · [Independent count](crosscheck_three.py)

Run from the repository root. Each prefix uses the same configuration as its full check.

```sh
ulimit -v 2400000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=research/TWO-STACK-20261130-001/referee-R1
.venv/bin/python -B "$d/three_direct.py" --first 2
.venv/bin/python -B "$d/three_direct.py"
.venv/bin/python -B "$d/three_paired.py" --first 8
.venv/bin/python -B "$d/three_paired.py"
.venv/bin/python -B "$d/three_carrier.py" --c-words 8
.venv/bin/python -B "$d/three_carrier.py"
.venv/bin/python -B "$d/crosscheck_three.py" --pilot
.venv/bin/python -B "$d/crosscheck_three.py"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json
```
