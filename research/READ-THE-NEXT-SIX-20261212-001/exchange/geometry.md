# When the comparison recovers the whole relation

**Theorem.** At every finite stage from one eight-name knot using the [same preference](../policy/proof.md), the normalized counts of changed exchanges on the available individual names determine the full present relation up to renaming. They therefore determine all next offers, their joint permissions, and the result of any proposed birth. They also determine the next preferred set. This includes every order of ties. Birth numbers and the original groupings are not inputs.

There are two distinct qualifications. The known growth law and preference constrain which relations are under consideration. Also, the individual names are kept, including the multiplicity of names that behave alike. Keeping just one name per class would discard information. The result concerns the geometry of differences in **role**. It does not give low-dimensional space or identify a physical distance.

## Reading the groups

[Define](proof.md#one-calculation-with-two-readings) $d(i,j)$ as the number of outside settings where exactly one of $01,10$ is missing, divided by the number of missing words. This normalization is unchanged on adjoining an independent factor. Between different factors $d=1/2$. Here are all possible individual components by the [opening and return argument](../policy/proof.md#reading-the-opening). In each row the listed groups must be mixed unless otherwise stated. Each row has its stated total parity. In the last column take the different raw counts $D$ between distinct classes, **before** dividing by the preceding column.

| Sizes of the classes | Parity | Additional conditions or exceptions | Missing words | Values of D between classes |
| --- | --- | --- | ---: | --- |
| 8 | even | | 126 | — |
| 6,6 | odd | | 1,920 | 60 |
| 5,5,6 | even | | 27,900 | 1,792 and 1,350 |
| 4,4,6,6 | odd | | 376,704 | 49,968 and 32,112 and 11,952 |
| 3,3,6,6,6 | even | | 4,289,904 | 1,191,616 and 761,112 and 136,152 |
| 2 | odd | | 2 | — |
| 6,6,6,6 | odd | | 7,388,160 | 234,480 |
| 6 | even | | 30 | — |
| 4,6 | odd | | 432 | 36 |
| 2,6,6 | even | The two may be constant. The sixes cannot both be odd | 5,640 | 1,020 |
| 1,5,6 | odd | The singleton is unrestricted apart from total parity | 1,860 | 60 and 30 and 90 |

For an exact calculation let $g$ be a row's list of sizes and $F(t)$ the zero-one test for its permitted group weights $t$. Its count is the sum of $F(t)\prod_h\binom{g_h}{t_h}$ over $0\le t\le g$. For representatives in different classes $i,j$, leave those two letters out and put $s=g-e_i-e_j$. Then

$$
 D_{ij}=\sum_{0\le t\le s}
       |F(t+e_i)-F(t+e_j)|\prod_h\binom{s_h}{t_h}.
$$

Here the inequalities are entry by entry. Equal-size roles in the same row are interchangeable as entire classes. These finite sums give the table and the [full matrices](gram.json). In particular every comparison within a component is strictly below one half. The largest is $74476/268119$. Within a group it is zero. Between distinct groups it is positive.

**Decode.** Put names with $d<1/2$ together. Inside such a part group the names with $d=0$. Their class sizes match exactly one row. Apply that row to the original names. Take the product of the resulting missing lists and complement it to obtain the entire allowed relation. This is a lossless inverse on the stated family. No choice among equally sized classes affects the answer. Even the three categories zero, strictly between zero and one half, and one half suffice here.

For example, a fourteen-name part reveals two names in one class and six in each of two others. Mark two disjoint pairs between the small class and the larger classes. The two births are jointly possible exactly when both go to the same six. There is no need to know which names were fresh. Taking a birth leaves the opposite six independent and changes its next joint permission. [Exact causal comparison](../criterion/proof.md#genuine-transfer-on-either-branch)

## How many dimensions?

Use Euclidean distance here in the literature's mathematical sense. Quotient only for this calculation by zero comparison, keeping $c$ classes. For $a=1,2$ form the matrix $K_a$ with entries $1-(2d_{ij})^a$. Between components its entries vanish. Its diagonal is one. For a component with $m$ missing words the integer matrix with entries $m^a-(2D_{ij})^a$ is just $m^a$ times the corresponding block.

All leading principal minors for $a=1$ are positive. For $a=2$ they are positive on all rows except the twelve-name row. These finite sign checks use the preceding sums and [exact rational elimination](gram.py). The [list](gram.json) gives each minor, including the negative last minor on the twelve-name row. The matrices have order at most five. The leading minors have also been checked by permutation expansion. Positive leading minors imply a positive definite matrix by successive elimination with positive diagonal pivots.

Take vectors having $K_1/4$ as their matrix of inner products. Their squared differences are exactly $d$. Positive definiteness gives $c$ linearly independent vectors, hence $c$ affinely independent points. This realizes $\sqrt d$ in dimension $c-1$. No lower dimension suffices because the inner products of the $c-1$ differences from any one vector are fixed by their pairwise squared lengths and have rank $c-1$. Thus the dimension is exact. After $w$ births beyond the seed, it equals $w$ through birth five and $w-1$ thereafter. The opening has one through six classes. Spending a separate pair replaces its one class by another one. Each subsequent preparation adds a class, and each resolution replaces three classes by one plus three. All idle parts retain theirs.

For $a=2$, $K_2/8$ realizes **$d$ itself** as Euclidean distance through birth eight. At birth nine the first twelve-name part appears. The three comparisons between its classes are $1/62,2/62,3/62$. If these were Euclidean distances, equality of one length with the sum of the other two would put the singleton strictly between the other representatives. A class in any other component has comparison $1/2$ to each of the three. In a Euclidean realization its squared distance to the interior point would be strictly smaller than the common squared distance to the two end points, by expanding the square of a strict convex combination. This is impossible. The twelve-name part persists. This argument rules out every Euclidean realization of $d$ after that point, independently of the sign of one proposed matrix.

A different stronger property already fails at birth two. The two fives have comparison $1792/27900$ and each has $1350/27900$ to the six. This contradicts the literature's ultrametric inequality, which bounds one comparison by the larger of the other two. The ordinary triangle inequality holds throughout.

## Relation to the tensor question

OpenAI's [tensor geometry manuscript](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex#L167-L203) asks which geometry is compatible with prices of shared information. Our calculation uses the effect of *exchanging two actual input names* in one Boolean table. The same table supplies the offers that change it. None of the prices, positions or conjectured consequences in that manuscript is a premise. This comparison adds an explicit inverse from a family of exchange counts to the relation and a verified change of that relation under growth. The exact increasing dimension is an obstruction to reading this particular measure as space of a fixed small dimension.

## Direct reconstruction and controls

[Reconstruction test](decode.md) · [Decoder](decode.py) · [Receipts](decode.json) · [Component check](geometry-question.md)

Supply only the matrix with its input names permuted. Rebuild the missing function from the classes, return all names to their original columns for scoring and compare with the entire projected physical relation by exact decision diagrams. The check gave equality on all 114 states of the six tie histories, including both later rounds. Reversing the parity of one part failed every time. On four histories with uniformly weighted legal pairs and no preference the same decoder matched 13 of 36 states and declined the other 23 as outside its list. This is a test of the inverse's scope. It says nothing about a different inverse on unrestricted histories. The [prediction by a common word](../criterion/proof.md#predicting-joint-permission-before-any-birth) works independently of the list.

The first three component types took 0.02 seconds. All eleven checks took 0.08 seconds and 12,948 KiB. A reconstruction through ten births took 0.26 seconds. All records took 6.53 seconds and 123,432 KiB. Repeated runs under the 512 MiB cap gave identical files.

    set -o pipefail
    here=research/READ-THE-NEXT-SIX-20261212-001/exchange
    timeout 25s prlimit --as=536870912 -- python3 -B "$here/gram.py" | cmp - "$here/gram.json"
    timeout 145s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B "$here/decode.py" | cmp - "$here/decode.json"
