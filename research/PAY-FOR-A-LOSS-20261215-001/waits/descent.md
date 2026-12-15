# The cost on the parts that actually continue

Fix a loss \(h\) at paying size \(s_0\). Use the uniform eligible name and then uniform legal partner, and the [matched legal change](../plan/main.md). For a physical causal link \(a\to b\), follow the actual parts from the daughter of \(a\) that contains the ancestry of \(b\) through the payment \(b\). Let \(L(a,b)\) be the sum of \(1/(c-1)\) over just these payments, where \(c\) is the paying size. Include unsuccessful draws in the continuing part. Other parts still grow freely, and **all their actual work is retained when testing the legal change**. Discarded daughter work contributes zero to this cost. For any path \(\pi\) of \(d\) successive links put \(H_u(\pi)=\sum_{a\to b\in\pi}(L(a,b)-u)_+\).

For one fixed loss, almost surely, simultaneously over paths that may be chosen after seeing the history,
\[
 \liminf_{d\to\infty}\inf_{|\pi|=d}\frac{\sum L(a,b)}d
 \ \ge\ \frac{\log(48/25)}{79}.
 \tag{1}
\]
Also \(\liminf_d\inf_{|\pi|=d}H_{3/80}(\pi)/d>0\). Empty infima are infinite. Both statements allow arbitrarily many family services, arbitrary paying sizes and arbitrary branching. The initial size occurs only in the finite-entry price. These are necessary conditions. Sparse expensive intervals could still supply this amount unless their landing sizes or their number are also controlled.

## Observe a random succession of actual parts

After the fixed loss, choose a daughter with probability its size divided by \(s_0+4\). At every subsequent payment of the chosen part of size \(c\), choose a daughter with probability its size divided by \(c+4\). Use independent draws for these choices. All physical growth and every comparison use the original full tape. The observation never selects a physical birth. Because separated parts do not rejoin, all ancestral parts between two losses of the observed succession lie on this one descent. The unrevealed pair of a presently chosen paying part remains uniform there. In particular this holds after observing intervening work outside it.

Give every physical payment an independent allowance \(U=u+\operatorname{Exp}(q)\) with rate \(q\), independent also of daughter choices. Reveal a budget only on admission. Start at \(h\). Along the observed descent admit any loss having a real incoming link from some admitted source within that source's remaining allowance, after paying for the new service using \(1/(c-1)\). A service having several sponsors goes on the list once. Stop admitting if no source can continue. At the cut, the [reduced-list rank inequality](../../PRICE-THE-PARTS-20261215-001/arrivals/credit.md) still gives \(B\le I+D\), \(I=s_0/2-1\). Here \(A\) counts new admissions with an affordable restored watch involving the two names released at a new supplier's clean fourth single, \(B\) counts the other new admissions, and \(D\) may count all first doubles before a fourth in affordable services. For the rank argument only, freeze the discarded daughters when they part. Until a supplier's fourth single or first double its three or more originals must stay together, so no use of any supplier retained in the calculation was discarded. Every first double required by this rank inequality has a first later admission descending from it. An incoming sponsor of that admission preceded the double and could afford it. An earlier rival may fail because of a sister payment. Its loss of eligibility can only reduce the actual admitted list. This explains why replacing the clocks works without changing any causal test.

An admitted \(A\) can nominate at most one supplier whose earlier single it paid for a later clean fourth. The opening and each \(B\) can nominate two. At any service an \(A\) requires some such affordable nominee, at probability at most \(6/(c-1)\) per candidate. \(D\) costs at most \(5/(c-1)\) if any open sponsor is affordable. The events are disjoint. These are the [one-service physical bounds](../../PRICE-THE-PARTS-20261215-001/audit/thinning.md). At each rank assign the double bound to any one affordable source. Sum the nominee bounds over all affordable sources.

Here is the resulting exponential estimate. Take constants \(z_A,z_D>1\). On the pair reveal multiply by
\[
 z_A^{\Delta A}z_D^{\Delta D}
 \exp[-(z_A-1)p_A-(z_D-1)p_D],
\]
where \(p_A,p_D\) are the two conditional event probabilities. The conditional mean is at most one. The cumulative compensator through any cut is at most the sum of \(k_i U_i\) over the sources whose budgets have opened, where
\[
 k_A=6(z_A-1)+5(z_D-1),\qquad k_B=12(z_A-1)+5(z_D-1).
\]
Use \(k_B\) for the opening. At each budget reveal multiply by \(\exp(k_i U_i)/m_i\), where \(m_i=e^{k_i u}q/(q-k_i)\) for \(q>k_B\). Its conditional mean is one. Daughter selection has no multiplier. By stopping on a finite prefix immediately before the \(d\)th new budget reveal, the product bounds
\[
 {\Pr}(N\ge d)\le C(s_0)e^{-\eta d},\qquad
 \eta=\min\{\log(z_A/m_A),\log(z_D/m_B)\},
 \tag{2}
\]
where \(N\) is the number of new admissions and \(C(s_0)=m_B z_D^I\) suffices. Indeed \(D\ge B-I\), the opening costs one \(m_B\), and including an extra denominator for the last admission only reduces the lower bound on the product. Increase the finite prefix to the entire history. The proof charges all eligible draws and all overlapping sponsors on the observed descent.

## Pay once for choosing a daughter

Fix a finite physical path before sampling the observation and allowances, allowing the path to depend on the whole growth history. Suppose the physical prepayment sizes from just after \(h\) through its final target are \(c_1,\ldots,c_n\). No daughter selection is needed after the final target. The conditional probability that the observation follows it is
\[
 \Pi(\pi)=\frac{c_1}{s_0+4}\prod_{j<n}\frac{c_{j+1}}{c_j+4}
 =\frac{c_n}{s_0+4}\prod_{j<n}(1+4/c_j)^{-1}
 \ \ge\ \frac{2}{s_0+4}e^{-4\sum L}.
 \tag{3}
\]
In particular a division costs only the logarithm of the inverse share of the chosen daughter. Later payments in its sisters add nothing. Conditional on the history and following this path, its sources' independent allowances suffice with probability \(e^{-q H_u(\pi)}\). This suffices to admit the path even if many other losses are also admitted. If *any* witness meets a stated bound through depth \(d\), select the first in a fixed enumeration among the witnesses. Equations (2)–(3), followed by summation of the geometric tail for each strict inequality, give
\[
 \liminf_d\inf_{|\pi|=d}\frac{q H_u(\pi)-\log\Pi(\pi)}d\ge\eta,\qquad
 \liminf_d\inf_{|\pi|=d}\frac{H_u(\pi)}d\ge\frac{\eta-4u}{q+4}.
 \tag{4}
\]
Take \(u=0,q=75,z_A=3,z_D=4\). Both ratios in (2) are \(48/25\), proving (1). For an explicit free allowance take \(u=3/80,\ q=1000,\ z_A=2,\ z_D=5/2\). The numerator on the right of (4) is
\[
 \min\{\log[2(1-13.5/1000)]-17.5u,\
        \log[(5/2)(1-19.5/1000)]-23.5u\}>0.015.
\]
Thus a positive amount remains in the mean even after separately removing the first \(3/80\) of expense from every link.

With the sharper [nominee allowance](../../PRICE-THE-PARTS-20261215-001/arrivals/excess.md) on the same one-part observation, the **first** inequality in (4) holds for every \(u<u_*=0.08547030\ldots\), with some \(q,\eta>0\) depending on \(u\). That proof uses the same rank inequality, budgets and conditional pair prices, and its conditional cost is paid only while the source covers a service of this one observed descent. This yields a stronger allowance on a line whose cumulative daughter-choice price is small. It does not eliminate the price of choosing a very small daughter after viewing the complete history.
