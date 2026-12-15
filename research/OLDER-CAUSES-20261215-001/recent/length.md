# An exact distribution and the cost of keeping the whole family

[The finite sufficient record and its convergence](proof.md) · [Independent physical replay](../replay/reset.py)

Use relative birth ranks and consistent names in the family of its last four-single redemption \(D\). Starting at \(D\), allow every draw in its whole family at its usual rate. At local birth count \(l\), write \(v_l=6+4l\) and let \(U_l\) count the names whose most recent such redemption is **still \(D\)**. In particular a part separated as an opposite pair remains counted while it waits for its own redemption. All branches, including those already having newer resets, count toward \(l\) and \(v_l\). Write \(u_l=\mathbb E_6 U_l\). The original \(D\) itself is a newly issued independent six. Its first own service must spend two of its members.

For a record \(y\) of length \(l\), \(B_y\) is the mass of the candidate parts among the \(U_l\) names whose recorded tape and indicated part equal \(y\). When \(y\) includes the next pair, multiply each such part's size by the fraction of its unordered pairs giving that mark. The law follows from the ordinary finite family history from \(D\).
\[
 \nu(y)={6\rho\,\mathbb E_6 B_y\over v_l(v_l+4)},\qquad
 \Pr_\nu\{l=j\}={6\rho\,u_j\over v_j(v_j+4)},\qquad
 \rho^{-1}=\sum_{j\ge0}{6u_j\over v_j(v_j+4)} .
\]
Here \(\rho>0\) is the limiting chance that the next actual payment is itself a four-single redemption. Every legal finite record having \(D\) as the last reset of its indicated part occurs with positive \(\nu\) mass. The formulas do not rely on a named beginning supplied to the growth.

## Counting by the most recent reset

At arbitrary time \(s\), the conditional chance \(r_s\) that the next service is such a redemption is the total mass of the acting parts identified in the records as last opposite pairs after four singles. In a protected family these names originate no earlier than its own founding six. Thus \(r_s\to\rho\) almost surely by the record convergence. This limit is positive. From an ordinary independent even six a fixed legal double and four singles give a waiting eligible pair, with at most a finite prescribed wait and all outside families free. The [positive supply estimate](../../WHICH-SEPARATION-20261214-001/free/supply.md) gives positive lower density of these currently waiting pairs almost surely. The protected pair can alternatively be created after an initial genuine reset and this same five-service word.

Let \(B_f(u)\) be the weighted sum of any bounded test \(f\) in an age-\(u\) whole family newly started with \(D\), restricted to parts with no intervening reset. For the total population \(Z_s\) starting at the seed, new resets have conditional rate \(Z_s r_s\). At each such service the new independent family has exactly its ordinary future law conditional on all prior history. Count every part at \(t\) by its *most recent* actual reset. A root's later subfamilies with a newer reset are excluded from its contribution. Linearity of expectation therefore gives the limiting formula
\[
                      \nu f=\rho\int_0^\infty e^{-4u}\mathbb E_6 B_f(u)\,du.       \tag{1}
\]
For detail, normalize expected counts at \(t\) by \(8e^{4t}\). The integrand before taking the limit is multiplied by \(\mathbb E[e^{-4(t-u)}Z_{t-u} r_{t-u}]/8\) in place of \(\rho\). These factors tend to \(\rho\) and are bounded by 1, since \(e^{-4s}Z_s\) has bounded second moment and mean eight. The normalized contribution starting at the seed with no reset is at most \(\|f\|_\infty q_t\) by the [recent-reset estimate](proof.md#a-recent-reset-with-probability-uniform-over-the-old-part). In the integral, the normalized whole-family contribution is at most \(6\|f\|_\infty q_u\), summable in \(u\). Dominated convergence gives (1). This use of the rate can equivalently sum over successive actual service times, conditioning on the past before the service and then on its new issue. Nested reset times need not be independent.

In a family started with six, holding times are independent exponentials with rates \(v_j\) and are independent of all local pair choices. For the local epoch \(T_l\) of service \(l\),
\[
 \mathbb E e^{-4T_l}=\prod_{j<l}{v_j\over v_j+4}={6\over v_l},\qquad
 \mathbb E\int_{T_l}^{T_{l+1}}e^{-4u}\,du={6\over v_l(v_l+4)} .
\]
Use this in (1) at each fixed length to get the three displayed formulas.

## Upper and lower tails

There are constants \(c,C>0\) such that, with \(q=8/1001\) and \(\alpha=0.87382233467\ldots\),
\[
 c(j+1)^{\alpha-2}\ \le\ \Pr_\nu\{l=j\}\ \le\ C(j+1)^{-1-q/4}.
\]
In particular \(\mathbb E_\nu l^p<\infty\) for every \(0<p<2/1001\) and \(\mathbb E_\nu l^p=\infty\) for every \(p\ge1-\alpha\). The interval between these exponents remains open.

For the upper bound the [release estimate](../reach/prune.md) gives \(\mathbb E M(t)\le3v e^{(4-q)t}\) when the qualifying pair is set aside as soon as its fourth single is made. To keep it instead until its redemption, charge at most four added names per retained service (two released pairs), with each pending pair surviving for a further duration \(a\) with probability \(e^{-2a}\). The retained process has service intensity \(M(t)\), so
\[
 \mathbb E U(t)\le\mathbb E M(t)+4\int_0^t\mathbb E M(s)e^{-2(t-s)}\,ds
                 \le C v e^{(4-q)t}.
\]
The bound also covers the original six because its first service must be a double. If an arbitrary starting part has known older qualifying groups, ignoring them for an upper bound retains more names.

Conditionally at family rank \(j\), only the \(U_j\) names can increase the unreset count and each such draw gains at most four. Thus \(u_j/v_j\) is nonincreasing. For \(v_l\ge48\), choose \(t\) so \(\mathbb E Z(t)=v_l/8\) from one six. The second moment is at most \(5/3\) times the square of the mean. Hence the chance of \(Z(t)\ge v_l/32\) is at least \((3/4)^2(3/5)=27/80\) by Cauchy–Schwarz, and that of \(Z(t)>v_l\) is at most \(1/8\). On the intervening range, every \(j\) with \(Z(t)=v_j\) has \(u_j\ge u_l/32\). The independent times give \(\mathbb E U(t)\ge (17/80)u_l/32\). It follows that \(u_l\le C v_l^{1-q/4}\) uniformly, with small \(l\) included by increasing \(C\).

Here is a direct lower bound without choosing a future success. Among the unreset names, track every issue that has had only single uses so far, including its last two until redemption. Let \(g_r\) count these groups with \(r=2,\ldots,6\) survivors. Debits \(w_r\) are defined by
\[
 w_2=2,\qquad w_r={2r\over 2r+\lambda}w_{r-1}\quad(3\le r\le6),
 \qquad \lambda=4-w_6 .
\]
There is a unique positive solution. Multiplying the last equation by \(\prod_{r=3}^6(\lambda+2r)\) gives
\((\lambda+2)(\lambda^4+30\lambda^3+272\lambda^2+288\lambda-5760)=0\). Its positive root lies between 3 and 4 and equals \(4\alpha\), the same exponent as in the [large-part calculation](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md).

Set \(P=U-\sum_r w_r g_r\). The groups have distinct physical names, \(0<w_r\le2\le r\), and \(0\le P\le U\). A redemption of a tracked pair removes its two names and its debit two, so leaves \(P\) unchanged. All other unreset services, of total rate \(U-2g_2\), add four names and a new group debit \(w_6\). The rate of each group's next single is at most \(2r\), and a single subtracts \(w_{r-1}-w_r\) from \(P\). A nonqualifying double in a group of size at least three clears its debit and improves the lower bound. Contributions add if both payers belong to different tracked groups. Work in families with newer resets has zero contribution. The conditional drift of \(P\) is consequently at least
\[
 (4-w_6)(U-2g_2)-\sum_{r=3}^6 2r(w_{r-1}-w_r)g_r=\lambda P .
\]
At local rank \(j\) the rate of *all* services is \(v_j\). Iterating the one-step inequality and using \(P_0=6-w_6>0\) gives \(u_l\ge(6-w_6)\prod_{j<l}(1+\lambda/v_j)\ge c v_l^\alpha\). In the last step the summed difference between \(\log(1+\lambda/v_j)\) and \(\lambda/v_j\) is bounded by a convergent sum of squares. Combine both estimates with the length formula and sum the resulting powers. Large stock can persist in a family that never goes through another protected pair. It does not follow that any particular original influence is still transmitted there.

## Exact tape, actual causal answers, and global numbering

A full tape of length \(l\) with local physical slot names has probability at most \(\prod_{j<l}2/v_j\) before marking a part. Even a pair in a part of size two has only that much draw weight. Forgetting slot order up to a single consistent renaming contributes at most \((6!)^{l+1}\) different named tapes to one type. The initial six and each subsequent issue can have their six letters permuted, and the chronology fixes which six was issued when. The extra mark can only decrease the probability of its type. By the occupation formula,
\[
 \nu(y)\le {6\rho\over v_l+4}(6!)^{l+1}\prod_{j<l}{2\over v_j}.
\]
For all sufficiently large \(l\), \(-\log_2\nu(y)\ge c l\log_2(l+1)\). The mean length is infinite, hence the Shannon entropy of this record is infinite even with all absolute names removed. The entropy of its length *alone* is finite. Indeed \(\mathbb E\log(l+1)<\infty\), and coding \(l\) by the binary length of \(l+1\) in unary followed by its binary digits costs at most \(2\log_2(l+1)+3\) bits. Conversely a direct complete tape encoding uses \(O((l+1)\log(l+2))\) bits, with a finite \(p\)-moment for every \(p<2/1001\). The empirical expected tape length and entropy conditional on the history diverge almost surely along ranks, by convergence on every finite bounded truncation. None of these lower bounds is a lower bound on the entropy of the minimal causal answers. Counting an earlier source or path once can remove arbitrarily much of the full tape.

The following two next-payment observations illustrate the difference. Give the reader the complete actual state by physical names at rank \(n\), the next actual physical payment, and even the entire later actual future. Conditional on this information, the Boolean answer “some earlier loss directly saves a meeting at this payment” has \(\Theta(1)\) bits of entropy as \(n\to\infty\). If instead one reports the **absolute birth rank of the earliest such source**, with a separate value for none, the conditional entropy is \(\Theta(\log n)\).

For the lower bounds use the [fully paid, equal-price preparations](../../PRICE-THE-SIX-20261215-001/free/entropy.md). In the paired tests move the two private probe doubles on the first new receipt to a fixed positive interval after the two redemptions but strictly before the limiting mean time of rank \(n\) from \(\lfloor n/2\rfloor\). Hold all these original two families idle past a fixed upper bracket for \(n\), omitting the final service. All preparations still have a fixed positive conditional local probability. With probability tending to one, order \(n\) independent pairs reach this prepayment cut. Their two old redemption orders remain equiprobable even given the common subsequent actual list, since the complete actual states at the ranked cut agree by physical identity. Each such family currently offers the specified final cross of the two issues in a part of fourteen. That cross loses an old meeting. If the first new receipt came from a transferring pair, exactly the protected earlier \(J\) can save the meeting. If it came from the erasing pair, no earlier loss can. The two intervening doubles themselves caused no loss. Requiring \(J\)'s six spent before the final payment and its own watch restored gives the same comparison.

There is a conditioning detail when using clocks to find these preparations. Define the classes of swapped histories using only timing and events **through rank \(n\)**. The requisite rank bracket is fixed by global holding times. Complete all local preparations before its lower endpoint and keep both families idle *only through rank \(n\)* for classification. Linear supply follows by the earlier, stricter test keeping them idle through the fixed upper endpoint, plus the global bracket probability, but future silence is not revealed as part of the class. Conditional on this pre-\(n\) class, the chance of the next payment being any of \(K\) nominated crosses is exactly \(2K/[13(8+4n)]\). Once one of them is drawn, its order remains a fair bit even given the entire later actual future by the Markov law. This gives a positive lower bound on the mean conditional entropy. A single Boolean answer has at most one bit.

Use a single common redemption interval for every eligible donor, ending before any selected receipt takes its first probe. Class membership and the set of indicated probes use only the history through rank n. Silence to a later fixed bracket is a sufficient event for counting the available preparations, never a restriction imposed on the next draw. In the positive-only version permute all \(K'\) prepared paying pairs among their equally costly absolute redemption ranks, with both probe doubles likewise finished before \(n\). The same probability \(2K'/[13(8+4n)]\) grants the next tested cross. Conditional on its identity, its sole true earlier source is uniform over \(K'\) distinct absolute birth ranks. All earlier source families already occupied independent parts before their preparations and could not cause a loss in another one's receipt. The average lower bound is order \(\log n\) since \(K'\) is at least a constant times \(n\) with probability tending to one. At most \(n+1\) possible answers gives the matching upper bound. These two assertions concern actually selected new payments with all competitors included. Large absolute birth numbers and the hidden ordering of earlier redemptions are separate from the local causal tests. Merely renaming the entire system consistently neither alters those tests nor supplies the missing order.
