# Which pairs can be read from the present table?

**Standard statement.** At the chosen common outside setting on a route of \(k\ge3\) pending trials, the \(2^{k-1}\) divisions of maximum rational rank recover all \(k\) input pairs, at either entrance. Merely counting the patterns in each two-name projection recovers the same pairs. On the genuinely grown table, keeping the other available names as extra columns makes *every* division of the named inputs reach its maximum possible row rank. Joint permission can still be decided before the writes by checking simultaneous flips at one common, unspecified setting.

**Nearest known result.** The two six-name lists were obtained by testing the physical knots at fixed outside assignments. The previous comparison found four distinguishing divisions. Its general route proof gave the conditional list for every \(k\ge2\). Here we recover the pairs from a single list, determine the rank at every division, and calculate what happens to that reading when the other letters are free. [Literal six-name tables](../../CHOICE-FROM-CHOICE-20261212-001/exterior/check.md) · [Previous comparison](../../CHOICE-FROM-CHOICE-20261212-001/comparison/check.md) · [General fixed setting](../../CHOICE-FROM-CHOICE-20261212-001/criterion/proof.md#one-setting-for-all-proper-subsets-on-the-fixed-route)

## A two-name reading at the common setting

In each trial pair the possible entries are \(00,01,10\). At even entrance the number of \(00\) pairs must be odd, and at odd entrance it must be even. These are **missing** words of the joint relation. Denote the two lists by \(H_-\) and \(H_+\), respectively. They have \((3^k-1)/2\) and \((3^k+1)/2\) words. The route fixes all names other than these \(2k\) letters.

For \(k\ge3\), two names of the same trial have exactly three projected words. Any desired one of those words extends because another pair can adjust the required parity. Two names from different trials have all four projected words. Make their two pairs mixed with the requested letters, then use a third pair to adjust the parity. Thus the missing fourth pattern identifies exactly the true partners. This uses \(\binom{2k}{2}\) two-letter readings, each on the same conditional table.

For \(k=2\), \(H_+\) consists of \(0000\) and the four choices of two mixed pairs. Its within-pair projections have three words and its cross-pair projections have four. But \(H_-\) consists of the four words of weight one. Every permutation of the four names preserves the entire list. All three possible pairings give this same relation and no reading of this list alone can identify the historical pairing. Independent interchanges of the two values on individual names permute the entries of every projection, preserving the test by its *size*. They may change which pattern is missing.

## All rational split ranks

Across any nontrivial division, put one word on the left and one on the right and take the rank of the zero-one matrix of their joint membership. Let \(s\) be the number of trial pairs divided, and let \(\ell,r\) be the numbers of whole pairs kept on the left and right.

| Arrangement of the pairs | Rank of \(H_-\) | Rank of \(H_+\) |
| --- | ---: | ---: |
| \(\ell,r>0\) | \(2^{s+1}\) | \(2^{s+1}\) |
| Exactly one of \(\ell,r\) is positive | \(2^s\) | \(2^s\) |
| All \(k\) pairs are divided | \(2^k-\binom{k}{\lfloor k/2\rfloor}\) | \(2^k\) |

For one pair put \(u=e_{00}\), \(v=e_{01}+e_{10}\). The two indicators are

\[
             2\,1_{H_\pm}=(v+u)^{\otimes k}\ \mathbin{\pm}\ (v-u)^{\otimes k}.
\]

When a pair is divided, the two factors give the respective invertible matrices \(A=\left(\begin{smallmatrix}1&1\\1&0\end{smallmatrix}\right)\) and \(B=\left(\begin{smallmatrix}-1&1\\1&0\end{smallmatrix}\right)\). A side with a whole pair has two independent factors \((v+u)^{\otimes h},(v-u)^{\otimes h}\) on all its \(h>0\) whole pairs. For two such sides the two terms can therefore be put in disjoint blocks, each of rank \(2^s\). For just one such side they can be stacked. One invertible block already gives the entire rank \(2^s\) available on the other side.

When all pairs are divided, multiply by \((A^{-1})^{\otimes k}\). We need the ranks of \(1\pm J^{\otimes k}\), where \(J=A^{-1}B=\left(\begin{smallmatrix}1&0\\-2&1\end{smallmatrix}\right)\). The plus sign gives an invertible triangular matrix. For the minus sign write \(J=1-2N\) where \(Ne_0=e_1,\ Ne_1=0\). On the tensor product \(J^{\otimes k}=\exp(-2U)\) with \(U=\sum_{i=1}^k N_i\), since the summands commute and are nilpotent. The exponential is a finite polynomial. Consequently \(1-J^{\otimes k}\) is \(U\) times an invertible polynomial in \(U\) with constant term 2.

To count the kernel, index the word basis by subsets \(S\) of the \(k\) places with bit one. \(U\) adds one new element in all possible ways, and its transpose \(D\) deletes one element in all possible ways. On subsets of size \(j\), off-diagonal contributions cancel in \(DU-UD\), while the diagonal is \((k-2j)1\). Thus \(\|Uf\|^2=\|Df\|^2+(k-2j)\|f\|^2\) on this layer. The map to layer \(j+1\) is injective for \(j<k/2\). Taking complements interchanges addition and deletion, proving surjectivity for \(j\ge k/2\) by the corresponding injectivity on layer \(k-j-1\) (the last target is zero). Summing successive dimension differences on the surjective layers telescopes to kernel dimension \(\binom{k}{\lfloor k/2\rfloor}\). This proves the table.

Any division keeping a pair whole has rank at most \(2^{k-1}\). For \(k\ge3\) the central binomial coefficient is strictly less than \(2^{k-1}\). For odd \(k\) two central coefficients are equal and other coefficients are positive. For even \(k\ge4\) the sum of the two neighbors exceeds the central coefficient. Thus exactly the \(2^{k-1}\) unordered divisions that split every trial pair have maximal rank in either list. Two names are partners precisely when they are separated in *every* maximizing division. Names in different pairs can be placed on the same side. For three trials this gives four maximizing divisions of rank five or eight, respectively. At \(k=2\) it still works on \(H_+\). On \(H_-\) every division has rank two, consistent with the permutation obstruction. Permuting names relabels the answers, and flipping individual names permutes rows or columns without changing any rank.

## Freeing the other letters on the grown histories

At the delayed stage each of the \(2k\) trial inputs is one letter of a **different, wholly available** six. A pending trial takes the first letters of its side’s \(S,T\). Later preparations only use the opposite side’s \(S\), leaving both of these particular sixes intact. The terminal two trials likewise use four different intact sixes. This holds on either choice of sides for every finite route. [Construction and postponement](../../CHOICE-FROM-CHOICE-20261212-001/criterion/proof.md#corollary-for-any-fixed-finite-route)

For any list of such intact sixes \(G_1,\ldots,G_h\), the actual missing indicator has the form

\[
       \left(\prod_i M(G_i)\right)
       F\big(p(G_1),\ldots,p(G_h),o\big),
\]

where \(M\) means that both bit values occur, \(p\) is parity, and \(o\) denotes the remaining names. At birth the fresh six enters only through \(M\) and \(p\). A later write avoiding its names takes a conjunction of two earlier missing entries with this six unchanged. Its common mixing factor persists, and the dependence through its parity is preserved. Iterating proves the simultaneous formula. Fix an original exterior admitting the entrance in question. The complete physical missing list there is nonempty at the prepared stage. [Two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) · [Legality at each entrance](../../CHOICE-FROM-CHOICE-20261212-001/criterion/proof.md#both-directions-of-the-matched-test)

**Forgetting the other letters.** Project the missing list by keeping just the \(2k\) trial inputs and allowing all other current letters to vary at that supported original exterior. Choose any compatible vector of group parities and remaining names. In each intact six every choice of its marked bit extends to a mixed six of the same parity by choosing the other five letters. These fillings are independent at the fixed vector. The projection is therefore the full set of \(2^{2k}\) words at either entrance. Every two-letter projection is now full.

**Retaining the other letters as columns.** Put an arbitrary subset of \(h\) trial inputs on the row side and all remaining available letters on the column side. The rank is exactly \(2^h\) at either entrance, even when the original exterior stays fixed. Here a column retains the values of all five siblings of each row letter.

For one row letter \(a\), index four local possibilities by \((a,p(G))\). With the other five all zero, the indicator of local mixing selects only \((1,1)\). With them all one it selects only \((0,1)\). Mixed five of even parity select \((0,0)\) and \((1,1)\). Mixed five of odd parity select \((1,0)\) and \((0,1)\). Subtract the first column from the third and the second from the fourth. Thus rational column combinations isolate *any* specified \((a,p(G))\).

Fix \(o\) and one vector of parities admitted by \(F\). For each desired row assignment apply the product of the local column combinations selecting those parities and its specified bits. The resulting column combination is exactly the unit vector at that row. Consequently the original columns span all \(2^h\) rows. These linear operations prove a matrix rank. The physical rule itself only uses its original named words.

In particular the preceding four three-against-rest tests have rank eight in both genuine histories, as do all the other three-against-rest tests. The complete retained-column ranks for these designated names depend only on how many are placed on the row side. A common pinned setting gave an observable pairing. Either form of removing that setting above erases that reading.

## An exact prediction with an unspecified exterior

Given the full current missing list \(H\) and any proposed disjoint, available pairs \(I_1,\ldots,I_d\), write \(u_i\) for the word flipping the \(i\)-th pair. The trials use none of each other’s fresh names. They can all be taken, in any order, exactly when for some \(x\)

\[
        x+\sum_{i\in A}u_i\ \in H
        \qquad\text{for every }A\subseteq\{1,\ldots,d\}.
\]

All these words agree outside the proposed inputs. To derive necessity, a missing word after the writes must have mixed fresh sixes. Their parities specify the two old orientations on each spent pair. Undoing the writes requires every combination of those orientations, at those very same outside values. Conversely, given the displayed words, choose for each spent pair a mixed fresh six of parity opposite to its sum in \(x\). Undoing now passes every old-word test. This supplies a missing word after each prefix. In this growth law the nonempty missing list has fixed parity on its available names and a compatible allowed word exists, giving the physical K1–K3 verdict. [Physical criterion](../../CHOICE-FROM-CHOICE-20261212-001/criterion/proof.md#two-local-calculations)

This test can search all outside settings without naming one in advance and it predicts before the trials are spent. On the prepared routes it accepts every proper subset at either entrance. It rejects all \(k\) at an even-only original preparation and accepts all \(k\) when an odd entrance is possible. The per-entrance conclusions follow from the [full-history proof](../../CHOICE-FROM-CHOICE-20261212-001/criterion/proof.md#corollary-for-any-fixed-finite-route). When both entrances are retained the existence test ranges over them, with one common setting per witness. The test takes a table and candidate pairs as inputs. Enumerating the candidates is possible on a finite table without a claim about its cost on succinct input.

Finally, permuting the six available letters *within* any one wholly intact holding preserves its mixing and parity, hence preserves the full present relation. It can carry the historically chosen first letter to any of its five siblings. Independently on \(2k\) different holdings this gives \(6^{2k}\) ways to choose marked letters for these same paired holdings, carrying every permission test to the relabelled one. A rule given only the unnamed present relation cannot distinguish a member of such an orbit as the historical first letter. The conditional recovery above assumes the \(2k\) proposed names and the special common setting. The exact permission test needs the proposed pairs and dispenses with the setting. Neither construction singles out a continuation on its own.
