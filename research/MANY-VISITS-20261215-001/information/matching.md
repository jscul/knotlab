# How often a different final size can imitate one six-family

The current roster at birth \(j\) is \(8+4j\), with uniform eligible first name and uniform legal partner. At deterministic \(b\to\infty\), select \(\lfloor e b\rfloor\) different whole mixed even sixes by a fixed prefix rule if that many exist, with \(e>0\) a sufficiently small constant. The starting supply has probability tending to one by the [free release theorem](../../WHICH-SEPARATION-20261214-001/free/supply.md). The selection is used in the proof, not in the growth law.

Consider one of these selected families at rank \(t>b\). Put \(A=b+2,\ r=t-b,\ L=r/A\) and suppose \(L\to\infty\). Its largest descendant size is \(U^{\rm act}\). We bound the probability that some *other* part at \(t\) has size within \(w L^\alpha\) of \(U^{\rm act}\). Here \(\alpha\) is the proved ordinary growth exponent and \(w\to0\) is deterministic. All the bounds below are marginal with constants uniform in the selected index. They need no independence of different matching attempts.

## Conditioning the family birth counts on their actual sum

Condition on the full cut at \(b\). For each of its parts of size \(s_j\) let \(a_j=s_j/4\), so \(\sum a_j=A\). Give it an independent copy of its internal growth and an independent integer \(J_j\) of law
\[
 q_a(h)=\frac{\Gamma(a+h)}{\Gamma(a)\Gamma(h+1)}
          p^a(1-p)^h,\qquad p=\frac{A}{A+r}=\frac1{1+L}.
\]
After conditioning these integers on \(\sum J_j=r\), exactly \(J_j\) local births in each part gives the true whole system at rank \(t\). Indeed the product conditioned on this sum is \(r!\prod (a_j)_{J_j}/[(A)_r\prod J_j!]\). This is the actual family allocation law, obtained by multiplying the probabilities of individual turns proportional to \(a_j+\) earlier turns and summing all orders. The internal ranked choices are independent of that allocation. Sums of the independent integers have the same displayed law with the summed shape, by multiplying their generating functions. [Physical family allocation](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md#why-a-finite-list-of-limiting-values-has-a-joint-density)

After setting the target aside, distribute the remaining selected sixes between two piles as equally as possible. Assign all other opening parts to either pile. Each pile has shape at least \(c A\) for a fixed \(c>0\). For an event involving all paths and counts in the target and **one** pile, the conditional-to-independent density ratio is
\[
       \frac{q_{a_{\rm rest}}(r-j_{\rm seen})}{q_A(r)}\le C_c ,
\]
where negative arguments have probability zero. Here \(q_A(r)\ge c_0/[(1+L)\sqrt A]\) and for \(a_{\rm rest}\ge cA\), \(\sup_j q_{a_{\rm rest}}(j)\le C_0/[(1+L)\sqrt{a_{\rm rest}}]\). For verification, the ratio \(q_a(j+1)/q_a(j)=(a+j)(1-p)/(j+1)\) puts the mode within one of \((a-1)L\) for \(a>1\). The two-sided Stirling bounds at \(j>0\) give \(q_a(j)\) within universal factors of
\[
 \sqrt{\frac{a}{j(a+j)}}
    \left(\frac{(a+j)p}{a}\right)^a
    \left(\frac{(a+j)(1-p)}{j}\right)^j
\]
for \(a,j\ge1\). The factor in powers is at most one by the weighted arithmetic-geometric mean inequality, with equality at \(j=aL\). Apply the formula at \(j=r\) for shape \(A\), and at the mode for the other bound, using \(L\to\infty\). For the target alone \(a=3/2\) gives \(\sup_j q_{3/2}(j)\le C/(1+L)\) in the same way. These comparisons avoid paying the vanishing chance of the exact sum for a statistic of *all* families.

## Discarding parts too small to compete

The target's local rank \(J/L\) and its reciprocal (on \(J>0\)) are bounded in probability, with \(\Pr(J=0)=o(1)\). For example an unrestricted target has the gamma mixture \(G\sim\mathrm{Gamma}(3/2,1)\), \(J\mid G\sim\mathrm{Poisson}(LG)\), obtained by integrating the Poisson mass, so \(J/L\to G\) in distribution. Apply the preceding bounded-density-ratio test to its true marginal. Its local ranked history is independent. The [local precision estimate](../../CHOOSE-A-PART-20261215-001/information/accuracy.md#a-rate-for-one-surviving-ordinary-collection) gives constants \(U>0,C_\omega<\infty\) on each such local path such that its largest size \(u(h)\) satisfies
\[
      |u(h)-U(h+2)^\alpha|
         \le C_\omega(h+2)^{\alpha/2}\log(h+2).
\]
The distribution of these constants is fixed. Hence for each desired error budget we may choose a single compact range for \(U,J/L\) bounded away from zero and a finite upper bound on \(C_\omega\); the chance of violating them can be made arbitrarily small, uniformly in the selected index and for all large ranks. In particular for fixed small \(v>0\) chosen this way, only competitor sizes above \(vL^\alpha\) can matter apart from that small probability.

For this fixed \(v\), the expected number of parts of size \(\ge vL^\alpha\) at rank \(t\) is at most \(C_v b\). Continue each existing part along a largest child and begin a succession at every other child. At most \(O(b)\) successions begin through \(b\), by telescoping the count of parts. A later succession of starting size \(a\) at rank \(j\) has conditional probability at most \(C x^{-2}(j+2)^{-2\alpha}(a^2+a)\) that even one descendant ever reaches \(x(h+2)^\alpha\) at a later rank \(h\). Use \(x=c_v b^{-\alpha}\), sufficiently small that this threshold at \(t\) is strictly below \(vL^\alpha\). By the [squared-size charge for all newly separated children](../visits/mass.md), the expected sum of \(a^2+a\) over starts in \(j\in[s,2s)\) is at most \(C(s+1)\). This needs only the unconditional budget through \(2s\); the launch sizes themselves are known at their birth when applying the conditional probability bound. Sum over \(s=b,2b,\ldots\) to get \(C x^{-2} b^{1-2\alpha}\le C_v b\), as \(2\alpha>1\). At the endpoint each large part belongs to its own succession. Counting even a crossing by some other descendant only enlarges its launch allowance. [Conditional whole-family estimate](../../ONE-COMMON-LOSS-20261214-001/unmarked/estimates.md#when-a-new-family-is-small)

Markov's inequality therefore permits \(R=\lceil C_R b\rceil\), for any desired small residual probability by increasing \(C_R\). This uses the actual conditioned growth. The subsequent independent integer calculation only reads the top \(R\) in each pile and never needs the count of larger parts under the independent law. A separate proof using only the earlier almost sure bound \(a\le D\log(j+2)\) apart from finitely many launches gives \(R=\lceil C_R b\log^2(b+2)\rceil\) instead: retain those size-qualified launches at their birth, sum the same bound with \(O(s)\) starts per interval, and charge a probability \(o(1)\) for an exception after \(b\). [Earlier rank-count proof](../../CHOOSE-A-PART-20261215-001/information/accuracy.md#how-many-size-ranks-a-later-observation-must-encode)

## Comparing only final sizes

Use the \(R\) largest sizes in each pile, or all sizes there if fewer. Under the independent integer law, condition on a pile's complete internal paths and counts and on the target's *local path alone*. On the compact restrictions above, a target size within \(w L^\alpha\) of any one size \(v'\) in the fixed pile list requires
\[
        |U(J+2)^\alpha-v'|
          \le [w+C' L^{-\alpha/2}\log(L+2)]L^\alpha.
\]
For the allowed \(J/L\) and \(U\), the derivative in \(J\) of \(U(J+2)^\alpha\) is bounded below by \(c' L^{\alpha-1}\). Thus the test covers at most \(C'[w+L^{-\alpha/2}\log(L+2)]L+1\) possible target counts. The point mass bound for \(J\), union over the \(R\) sizes, and the bounded marginal conditioning price for this pile plus the target give
\[
       C''R\big(w+L^{-\alpha/2}\log(L+2)+L^{-1}\big).
\]
Repeat for the other pile, leaving the first as the conditioning reserve. The two comparisons cover *all* other \(b\)-families. The compact-range failure for the single target is paid once. No growth limit or approximation for individual competitors has been used.

Within the target's own family the largest two sizes at local rank \(h\), normalized by \((h+2)^\alpha\), converge to distinct positive limits by the [ranked-size theorem](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md) restricted to this family. The restriction follows by realizing one such six at a reachable seed cut and dividing by its positive asymptotic turn share. Its largest succession eventually stabilizes as well. Since \(J\to\infty\) in probability and \(J/L\) is bounded away from zero in probability, within-family collision at width \(wL^\alpha\) costs \(o(1)\) for \(w\to0\).

To summarize the quantifiers, for every small \(\varepsilon>0\) one can choose \(C_R,C''\) independent of the early family index, \(b,n,t\), such that the material collision probability is at most
\[
  \varepsilon+o(1)+C''R\big(w+L^{-\alpha/2}\log(L+2)+L^{-1}\big).
\]
The probability is under the original seed law, with a missing supply at \(b\) charged once. Statements conditional on the full \(b\)-cut were used for allocation and point probabilities, and an unconditional actual bound was used on the total number of large parts. A bound conditional on every possible \(b\)-cut is not required.
