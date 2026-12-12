# Exact counts on promised possible words

The complete-physical-assignment counts agree with the proposed independent-set sum, including both settings of the aggregate parity. Two histories with the same named visible support have different completion counts. The small path interpolation also recovers all coefficients of its test polynomial. [Frozen comparison](../instrument.md) · [Exact records](results.json)

## Physical records and literal arithmetic

I constructed the original $P_i$ chain by double uses, used two more private names of each $P_i$ to make $X_i$, and appended one connector spending a name of each corresponding $X_i,X_j$. Each write consumes two names that occur once. The accumulated record keeps at least two names visible per physical copy, so assigning one visible one to each copy and changing the newest to two produces an all-mixed word with inconsistent total parity. I checked both mixed words on the raw clauses at each tested prefix. The all-mixed word with one one in each copy extends, while the other does not. This witnesses K1. Every word of the compatible total parity extends by solving the odd-weight equations on the connected record, which gives K2 since flipping a letter changes that parity. The all-zero assignment gives K3. The seed passed `knotlab` at width eight. The complete twelve-name projection of the two-copy case was checked by literal SAT, giving 2,176 of 4,096 words and freedom on every proper part. [Checker](check.py) · [Counting proof](../counting/proof.md)

For the count queries, I constructed one truth table from each literal pinned eight-name knot. I multiplied these integer tables and summed out each hidden bit once. This computation uses neither an independent-set decomposition nor the proposed parity filter. A separate calculation enumerates the independent subsets and weights them by the reciprocal powers of two in the proposed formula. The counts agree in all the tested cases. The all-mixed reference has charge zero at every copy and agrees with the separate normalization $2^{2n+m-1}$. [Literal counts](results.json)

The query weights are one at each $P_i$, with a second one at $P_1$ for $q=1$, zero at every $X_i$, and two at each connector. The connector fixes its two spent inputs to opposite letters. In the two-vertex single-pair check the two query counts are 8 and 16, the all-mixed reference is 16, and the mixed wrong-parity count is zero. [Pins and counts](results.json)

## Same named support and different counts

| Underlying pairs | Count at $q=0$ | Count at $q=1$ | All-mixed reference | Relative count at $q=0$ |
| --- | ---: | ---: | ---: | ---: |
| $K_{3,3}$ | 393,728 | 1,073,152 | 1,048,576 | $769/2048$ |
| Triangular prism | 393,216 | 1,073,152 | 1,048,576 | $3/8$ |

The six labels have degree three in both cases, so the same named positions are exposed at every $P_i$, $X_i$ and connector. Using only occurrence counts, the $X_i$ are the copies with five shared names. The copies with two shared names recover the underlying pairs. The reconstructed graphs have zero and two triangles respectively. [Named records and reconstructions](results.json)

In both records the remaining physical copies are connected after removal of any single copy. Thus any word with even total charge permits all odd completions. A wrong-total-parity word mixed at every copy cannot extend. For a wrong-total-parity word with a constant visible block, giving that whole copy its constant value changes the residual total parity by one and leaves a connected remainder, so the word extends. This gives the same **entire** support on the shared visible labels, using the proved support rule. The full 88-name table was not enumerated. Literal SAT confirmed 44 diagnostic named pin assignments on each large record and every one of the 6,300 visible weight patterns of the smaller two-vertex connected example. A disconnected auxiliary graph supplies a control where one constant visible block still leaves a missing word. [Support controls](results.json) · [Proof of the support rule](../counting/proof.md#equal-named-support-with-different-counts)

## Small interpolation

I used the three-vertex path as the original graph, with two degree-one names and one of degree two. At each old vertex the attached path lengths were chosen independently by degree class. I tried lengths 1, 2 and 3 for the degree-one vertices and lengths 1 and 2 for the degree-two vertex, giving six complete queries of the polynomial. The six decorated graphs have 6 through 11 vertices. I counted both possible physical words and the all-mixed reference independently at each query.

The conditional path sums at lengths 1, 2 and 3 are $5/4$, $11/8$ and $49/32$. Their successive exclusion ratios are $4/5$, $10/11$ and $44/49$, agreeing with $r_{k+1}=1/(1+r_k/8)$. Adding the two physical counts, dividing by the reference and taking out the path factors gives the value at the requested activities $2^{-d-2}r_k$. Exact rational interpolation recovers $1+2y_1+y_2+y_1^2$, including the vanishing coefficients. The value at $y_1=y_2=1$ is five, as in direct independent-set enumeration of the original path. [The six queries and coefficient matrix](results.json)

These are bounded literal checks of the physical formula, normalization, equal-support comparison and small interpolation. The general reduction and its bit bounds are established separately. The pilot took 0.29 seconds and the full check took 0.89 seconds, peaking at 31,200 KiB under a 384 MiB address-space cap.

```sh
prlimit --as=402653184 .venv/bin/python -B research/HARD-BINDING-20261211-001/checks/check.py --pilot
prlimit --as=402653184 .venv/bin/python -B research/HARD-BINDING-20261211-001/checks/check.py > research/HARD-BINDING-20261211-001/checks/results.json
```
