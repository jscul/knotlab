# A count of earlier causes costs much less than their history

Use the [record beginning at the last protected redemption](../recent/proof.md) for the part of the next actual birth after n, with its paying pair indicated. Count its length \(L_n\) by the number of following local services, before that birth. Charge length n if it still starts at the seed. There is a constant C, independent of n, such that
\[
 \Pr(L_n\ge l)\ \le\ C(1+l)^{-b},\qquad b=2/1001 .
\]
Although the [limiting tape](../recent/length.md) has infinite mean length and infinite entropy, a fixed finite list of numerical answers with at most polynomially many possibilities at each length has **bounded** entropy uniformly over n. Its distribution and entropy converge when the questions are fixed functions of the record. Examples include the number of different earlier causes, direct or through any number of changes, and the length of the longest line into this next payment. No earlier cause means zero. This bound is on a freely drawn next birth, without selecting a helpful part or a particularly well supplied loss. It does not cover the entire record of which earlier ranks contributed.

## At all ranks

From a protected redemption at global birth i, write \(Z_{i,n}\) for the size of its entire family at n. Given the history to i the growth in **local rank** of this family is independent of which pairs it spends. Its next payment has chance \(Z_{i,n}/N_n\) and adds four, with \(N_n=8+4n\). Consequently
\[
 \mathbb E Z_{i,n}=6N_n/N_i,\qquad
 \mathbb E[Z_{i,n}(Z_{i,n}+4)]=60N_n(N_n+4)/(N_i(N_i+4)).
\]
For the second equation take one more step. At size z the product changes by \(8(z+4)\) if the family acts, with probability \(z/N_n\). This recursion telescopes.

Of this family only names that have not seen another reset can still use this particular old record. Given its local rank and hence size z, the conditional mean number of those names is at most \(C z^{1-b}\) by the [local formula and rank estimate](../recent/length.md#upper-and-lower-tails). This uses conditional independence of the sequence of family choices from its number of services. Sum over all possible founding ranks, using probability at most one for each to be a reset. Each actual next first name with a reset has only one most recent one, including if different starting families nest. With \(L=6+4l\) the upper bound for their share is
\[
 {C\over N_n}\sum_{i=1}^n
 \min\left\{\left({N_n\over N_i}\right)^{1-b},
       L^{-1-b}\left({N_n\over N_i}\right)^2\right\}.
\]
The first estimate uses concavity and the second uses \(z^{1-b}{\bf1}_{z\ge L}\le z^2/L^{1+b}\). For \(1\le l\le n\) split at \(N_i=N_n/L\). The sum of \(N_i^{b-1}\) up to this threshold is \(O((N_n/L)^b)\). The sum of \(N_i^{-2}\) above it is \(O(L/N_n)\). Both contributions are \(O(L^{-b})\) after division. The chance that the seed history is still needed is \(O(N_n^{-b})\) by the [pending-pair version](rank.md). For \(l>n\) the probability is zero.

## What can grow at one new birth?

Let \(D_n=\lfloor\log_2(1+L_n)\rfloor\). The mass at d is at most \(C 2^{-bd}\). Given that index the logarithm of the number of possible lists of answers in the statement is \(O(1+d)\), summing over the possible lengths in that range. On \(d\ge d_0\) the joint entropy contribution for index and answers is at most \(C'(1+d_0)2^{-bd_0}\), by summing this bound and \(-p_d\log_2 p_d\) for the index probabilities. This holds uniformly including for the limit. On any bounded range of d, total variation convergence gives entropy convergence for the finite list augmented by the index. To drop the index, coarsen the list by declaring an overflow on \(d\ge d_0\). The difference in entropy is bounded by the entropy of the overflow indicator and the entropy contribution beyond that cutoff, tending to zero uniformly. Thus the list itself has convergent finite entropy.

In particular the **number** of earlier losses that can reach one actual payment, with no information on their identity, has order one conditional entropy even after giving the whole physical present and future. The upper bound follows by conditioning. For the lower bound use [the fair interchange at the next payment](../recent/length.md#exact-tape-actual-causal-answers-and-global-numbering). On the positive order there is a pre-cut cause. On the negative one the new family began with a protected redemption and had no actual loss since. Thus the count in that comparison distinguishes a fair bit on an event of uniformly positive probability, both with and without switches. This last argument asserts bounds on conditional entropy, without assuming it converges.

This explains a difference among three observations. Keeping a complete sufficient local history is expensive in the limit. A few counts of its effects stay inexpensive on average. An absolute rank in the global history has a growing range even for one such effect. None of these observations determines the minimum record needed to answer every causal question.
