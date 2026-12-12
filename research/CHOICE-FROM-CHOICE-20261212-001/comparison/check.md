# Which inputs must a comparison keep separate?

**Answer.** The two programs share a question about how much structure a rule can force. They ask it of different rules. The comparison below gives a concrete way to use the tensor approach on this study. The physical test of a birth can tell apart two cases that every tensor price respecting a particular grouping has to identify.

## What overlaps

OpenAI's [November manuscript](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex#L167-L203) studies how the algebra of sharing information constrains geometry. Joining two shared bits at a common party can supply a bit shared by the other two parties. Their cost therefore obeys a triangle inequality. The manuscript goes much further and proposes a construction in every finite dimension. This is close to G1's question of obtaining spatial properties from a law. Its parties and allowed linear changes are mathematical inputs. G1 also asks how the distinctions, their meetings and the spacing counted by the law could grow.

In [December's manuscript](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L310-L334), two tensors have equal matrix ranks across every division of their parties, yet the authors' costs distinguish them by a growing amount. This is close to the intuition that the whole can matter even if every two-part test agrees. Their [release history](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/history.md#december-12-2026) connects this line from complexity to transcendence. It separates other manuscripts, including the Riemann work, from that family. These are descriptions of their stated results. No proposed solution to a conjecture is assumed here.

Our test asks a further, different question. Can adding a legal relationship change which **other relationships can still be added together** on the same inputs? This demands an explicit account of what a birth spends, what remains and which earlier decisions can be delayed. The latest result settles that question for prescribed routes. It leaves the choice of route open.

## A comparison we can settle exactly

[Question fixed after the growth replay](question.md) · [Six literal tables](../exterior/results.json) · [Calculation](check.py) · [All 31 divisions](results.json) · [Independent proof](../review/main.md#comparison-of-the-two-six-bit-indicators)

Hold the 130 outside values at the [registered settings](../exterior/check.md). The original exterior in the odd control differs from the one admitting the even entrance. List the six trial inputs in three pairs. Put a one at each **missing** word and a zero elsewhere. The resulting two arrays, the literature's indicator tensors, contain 13 and 14 ones respectively. This calculation reads these two fixed settings only.

**Three paired inputs.** For one pair write $u=e_{00}$ and $v=e_{01}+e_{10}$. The first array sums the products with an even number of $v$ factors, the second those with an odd number. Interchanging $u$ and $v$ on any one pair takes one array exactly to the other. One integer change sends $e_{00}$ to $e_{01}+e_{10}$ and $e_{01}$ to $e_{00}-e_{10}$, fixing $e_{10},e_{11}$. Applying it twice restores the input. The code checks the signed sums against both lists in both directions on each pair.

With each pair treated as one party, the [allowed linear changes](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L168-L173) include that exchange. Every price that cannot increase under a separate linear change at each party must agree in both directions by [the definition](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex#L3-L23). The exchange sends one literal assignment to a sum of two. A birth has no such operation. This is a reason to question our grouping, and gives no counterexample to the manuscripts.

**Six individual inputs.** Divide the names into two nonempty sets and index a matrix by the words on the first and second sets. Over the rationals the ranks agree in 27 of the 31 unordered divisions. Each of these keeps some pair whole, so the same reversible exchange acts on just one side. The remaining four put one name from every pair on each side. All four have rank **5 for the 13-word list and 8 for the 14-word list**. The review derives these numbers directly. Keeping the names separate retains a detectable distinction. A rank test alone gives no general criterion for a legal birth.

The [growth proof](../criterion/proof.md) explains the difference. In the 14-word case every combination of the two orientations $01,10$ on all three pairs occurs among the missing words. In the 13-word case each choice of two pairs has all four orientations with $00$ on the omitted pair. None of the eight all-mixed combinations occurs. That is why we must check a shared setting and preserve what each name means.

## Reproduction

One division and the reversible exchanges took 0.01 seconds, so 31 divisions fit comfortably. All 31 took 0.02 seconds and 12,384 KiB peak under a 512 MiB cap. A second run reproduced the file exactly.

    set -o pipefail
    here=research/CHOICE-FROM-CHOICE-20261212-001/comparison
    timeout 6s prlimit --as=536870912 -- python3 -B "$here/check.py" --pilot
    timeout 6s prlimit --as=536870912 -- python3 -B "$here/check.py" | cmp - "$here/results.json"
