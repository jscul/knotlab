# What one exact total can reveal

Let \(S\) be the current state at a cut with \(N\) available names. Allow **any** prior on reachable states of this size. Continue by the ordinary uniform first name and uniform legal partner. Use
\[
 p=2\alpha\in(1,2),\qquad Y=\sum_j\Lambda_j^2 ,
\]
where the limiting ranked sizes \(\Lambda_j\) use the population divided by four to the power \(\alpha\) as normalizer. In bits,
\[
                       I(S;Y)\le 2\log_2 N+C .
\]
This is an upper bound even for an exact real observation. It also bounds the conditional information given any function of the opening, by applying the same result within each class. It does not bound the number of bits in an exactly specified probability computed from the opening.

## Waiting for two independent sixes

Use [the auxiliary payment times and uniform chance at each new issue](../../WHICH-SEPARATION-20261214-001/free/supply.md#the-uniform-chance-for-each-new-issue). Starting at any current population \(v\), at a fixed later time the number of untouched separate mixed even sixes made during this interval has expectation at least \(cv\) and second moment at most \(C v^2\). Indeed count the distinct fresh issues in the first subinterval that complete the cited test, retaining the detached or redeemed six through the end. Different successful issues give different final sixes. Linearity suffices. The entire population supplies the second moment bound. By Cauchy–Schwarz there is a uniform positive chance of at least two for all sufficiently large \(v\). For smaller \(v\ge6\) first reach that threshold, at uniformly bounded expected time, since population increases by four at rate \(v\).

Stop at the first rank with two such sixes, of population \(M\). Repeated fixed-time intervals have geometrically bounded waiting count, without any independence assumption on their successes. Thus
\[
                           E\log M\le \log N+C .
\]
For example the expected increment of log population over each attempted interval is at most four times its length by Jensen and the population mean. Sum conditional on starting each attempt, without conditioning its increment on success. The same argument applies from a single independent mixed even six.

## No concentration at zero

Given the stopping history, [future allocation](joint.md) gives the shares \(P_i=G_i/T\) of the current families, using independent gamma variables of shape \(s_i/4\) and rate one, with \(T=\sum_iG_i\). The local squared limiting totals are independent of these shares and one another. The two selected sixes have the same law \(Y_6\) in their own units. The earlier [growth and supply results](../../WHICH-SEPARATION-20261214-001/free/supply.md) give \(0<Y_6<\infty\) almost surely. In particular one may use the positive leading value in the [ranked list](../../COUNT-DOUBLES-20261215-001/remote/proof.md). Finiteness also follows from the [squared weight bound](../../ONE-COMMON-LOSS-20261214-001/unmarked/estimates.md). For each selected share \(E(-\log P_i)\le\log N+C\) by Jensen conditional on \(M\) for \(\log T\) and integrability of the gamma logarithm at shape \(3/2\).

Start from a single such six. For \(X=(-\log Y_6)_+\),
\[
 X\le p\max_{i=1,2}(-\log P_i)+\min(X_1,X_2)
\]
with independent copies \(X_i\), since both terms \(P_i^pY_i\) contribute to the sum. Truncate at \(z\). Choose \(K\) with \(\Pr(X>K)<1/2\). The expectation of the truncated minimum is at most \(K+E(X\wedge z)/2\) by independence. Absorb and let \(z\) increase. This proves \(EX<\infty\).

## The price of one exact observation

Return to the general opening. Give a proof-only observer the opening, the stopping history, every local limiting total, the other gamma variables and the sum of the selected two. Call this information \(F\). The proportion \(U\) in the first of those two remains independent with the bounded beta density of parameters \(3/2,3/2\). Conditionally
\[
 Y=Y_0+(P_1+P_2)^p[Y_1 U^p+Y_2(1-U)^p].
\]
The derivative in absolute value is at least
\(p(p-1)(P_1+P_2)^p(Y_1+Y_2)|U-r|\),
by integrating the second derivative from its unique minimum point for the function, \(r\). The bound \(E[-\log|U-r|]\le C\) holds uniformly in \(r\) by the bounded density. Change variables on the two monotone intervals. Forgetting the interval costs at most \(\log 2\) in natural units. Thus the conditional differential entropy, averaged over \(F\), is at least \(-p\log N-C\). The isolated zero of the derivative costs no atom.

Uniformly from any opening, \(EY\le C N^{2-p}\) by [initializing the squared weight estimate with all names untracked](../influence/information.md). Relative to an exponential density of mean \(N^{2-p}\), the average conditional divergence given \(F\) is at most
\[
            (2-p)\log N + EY/N^{2-p}+p\log N+C.
\]
The information between \(S\) and \(Y\) is smaller by the chain rule and nonnegativity of divergence. Conversion to bits proves the claim.

## What the rest of the list still supplies

In the free law from the seed take the previous [anonymous binary report](../../COUNT-DOUBLES-20261215-001/payments/after.md) \(V\) read from the ranked list, of length \(O(n^\theta)\) with \(\theta=\alpha/(2+\alpha)\), given the current sizes \(B_n\). Then
\[
 I(S_n;V\mid B_n,Y)\ \ge\ I(S_n;V\mid B_n)-I(S_n;Y\mid B_n)
                  \ \ge\ c n^\theta-O(\log n).
\]
The same reasoning applies to the cited finite report. The spending control there also carries over by charging the indicator of complete turnover and the probability of failure times the report length. This comparison grants the exact total. We do not also grant exact leading values in this inequality. A [separate control](../controls/score.md) shows why even one bit can be too much to expect from that total for certain lists of small changes.
