# How much does it matter which name we use?

**Statement.** On the current relation there is a symmetric comparison of individual roles satisfying the triangle inequality. The names at zero are exactly the ones exchangeable by a single swap. A second number from the same two-name calculation gives exactly the legal pairs. These two readings suffice for the preference that repeatedly prepares a choice from one knot. Joint permission in general uses higher simultaneous comparisons.

**Known mechanism.** The literature calls the underlying calculation [influence under a transposition](https://drops.dagstuhl.de/storage/00lipics/lipics-vol050-ccc2016/LIPIcs.CCC.2016.15/LIPIcs.CCC.2016.15.pdf#page=5). A related inequality is in [Filmus, §5](https://www.ias.edu/sites/default/files/math/csdm/14-15/Filmus2015.pdf#page=12). Here the indicator takes just the values zero and one. A direct argument gives the triangle inequality with constant one. We apply it to the changing missing relation and link it to the actual choices and their renewal. No novelty claim for the inequality is needed.

## One calculation with two readings

Use the indicator $f$ of the nonempty missing list $H$. For names $i,j$, let the four rows $f_{ab}$, $ab=00,01,10,11$, record membership for each assignment of all the other names. Instead of retaining just the matrix rank, retain the matrix of row overlaps

$$
 G_{ab,cd}=\sum_z f_{ab}(z)f_{cd}(z).
$$

The letters in each row must have their original meanings. This is the literature's Gram matrix. The count uses all the other names as one and the same setting in each product. The weighting for normalization below is one count per missing word. It is separate from any weighting of births.

- The pair can meet exactly when $G_{00,11}+G_{01,10}>0$. A positive entry gives the two required old completions, and conversely any successful write supplies one of them. The [shorter preference](../policy/proof.md) uses these offers.
- Put $D_{ij}=G_{01,01}+G_{10,10}-2G_{01,10}$ and $D_{ii}=0$. This counts the outside settings at which the rows $01,10$ disagree. Thus $D_{ij}=0$ exactly when exchanging just these names preserves $H$. The same conclusion holds on the full allowed list by complementation. Its zero classes are the other input to the preference.

For three distinct names $i,j,k$, fix all other letters. Let $a_i$ be the indicator when the only one on these three is at $i$, and $b_i$ the indicator when the only zero is at $i$. Define the other four numbers the same way. The contribution to $D_{ij}$ is exactly

$$
                 |a_i-a_j|+|b_i-b_j|.
$$

Each term is bounded by going through $k$. Sum over outside assignments. This proves $D_{ij}\le D_{ik}+D_{kj}$. Thus $d=D/|H|$ is a pseudometric on the names and a metric on the classes (the literature's terms). Its meaning is the change in the list under a swap. Two different names in one independent mixed even six give zero despite being different usable inputs.

In a product of missing lists, $d$ within one part stays the same when the other part is adjoined. Its raw counts and its denominator are multiplied by the same number. For two distinct parts in this growth law the two mixed rows cannot meet at the same setting because each part has fixed parity. Each name is balanced in the uniform count of missing words by global complementation. On distinct parts the two letters are therefore independent fair bits under this counting convention. So $d=1/2$ between parts. No geometric claim about physical locations follows.

## What two names alone miss

In the [actual fourteen-name component](../policy/check.md#all-offers-inside-the-fourteen), $D$ is zero within each of the three classes and 1,020 between any two of them, out of 5,640 missing words. The role comparison separates the classes even though all 91 pairs can meet. Reading just the two trial pairs' own overlap matrices will not suffice. Take a residual name and a member of the first six, then the other residual and another member of the first six. Both trials can occur together. Replace that last member by a member of the other six. The two trials now exclude each other. Exchange symmetry of the two sixes makes the matrix on the second trial the same in both cases. Looking at how the two selected members compare **with each other** resolves this particular ambiguity.

For arbitrary tables even all the two-name matrices can be insufficient. Here is a supplied comparison on eight binary names numbered by the three-bit strings. From the even words remove the 16 words obtained by evaluating all binary affine functions on these eight strings. Use the remaining 112 words as $H$. Every two different names give the same overlap matrix in the row order above,

$$
 \begin{pmatrix}28&0&0&24\\0&28&24&0\\0&24&28&0\\24&0&0&28\end{pmatrix}.
$$

Indeed each pair of letters in an even word occurs 32 times. Four of these completions come from the removed list because the two evaluation maps are independent. Two affine words cannot differ on just those two names, since a nonconstant affine function has four ones. Hence the two forbidden sets of completions in an opposite-row comparison are disjoint.

For an even word form the binary sum of the three-bit indices on which its letters are one. The kernel on even words is exactly the removed list. Each affine support gives zero, and pairing the index zero with any other index attains every sum, giving rank three and kernel size 16. A pair flip adds the sum of its two indices. All combinations avoid zero for some starting word exactly when those changes span a proper subspace. Thus $(0,1),(2,4),(3,6)$ fail together (changes 1,6,5 span all three bits) while $(0,1),(2,3),(4,5)$ succeed (all changes equal 1). Admitting individual trials and pairs of trials also cannot distinguish these two triples. The [full common-word test](../criterion/proof.md#predicting-joint-permission-before-any-birth) does.

**Scope.** This last example concerns the information in general binary tables. It has not been grown from the eight-name seed. Nor is it needed to run the preference. On the actual older preparations, keeping the other letters as extra columns saturates the ranks on the proposed inputs. [General rank argument](../tensors/proof.md#freeing-the-other-letters-on-the-grown-histories)

## A second limit on general tables

On six names put in the missing list the five words with ones exactly in positions $i,i+1$ for $i=1,\ldots,5$ and their five complements. For $c=(2,-1,-1,1,1,-2)$ the sum of its entries is zero but $c^\top D c=8$. If $D_{ij}$ were squared Euclidean differences of vectors $v_i$, expanding the squares would give $-2\Vert\sum_i c_iv_i\Vert^2\le0$. Thus a stronger claim for every binary table fails. This is also a supplied control, not a history of the law.

## Checks

[Finite checker](check.py) · [Receipts](results.json) · [Question and limits](question.md)

The code forms all four rows, checks each scalar test against direct changes and tests all triples. It also evaluates all 420 choices of three disjoint pairs on the eight-name control. Exactly 224 have no common witness, 168 have 64 starting words and 28 have 96. Separate exact integer elimination verifies every division in the [conditional rank formulas](../tensors/proof.md#all-rational-split-ranks) for two through five trials, including 511 divisions at five. A first check through three trials took 0.03 seconds. The full check took 0.21 seconds at 14,708 KiB, under 512 MiB. A repeat was identical.

    set -o pipefail
    here=research/READ-THE-NEXT-SIX-20261212-001/exchange
    timeout 25s prlimit --as=536870912 -- python3 -B "$here/check.py" --pilot > /dev/null
    timeout 25s prlimit --as=536870912 -- python3 -B "$here/check.py" | cmp - "$here/results.json"
