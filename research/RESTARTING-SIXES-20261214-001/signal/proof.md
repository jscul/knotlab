# An arbitrarily large finite message on living names alone

**Result.** Choose any finite number \(a\ge2\) of alternatives and any error budget \(\varepsilon>0\). There is **one finite size of preparation**, starting at one knot, and \(a\) matched orders at that size, for which the same reader identifies the order class with probability at least \(1-\varepsilon\) for each class, **simultaneously at every rank after the first service of the prepared part**. It can wait until all original names have been spent, or read again after any further finite set of names has gone. It uses the current relation, four possible marks per living name and fixed parameters of the comparison. It keeps no lists of old names, payments, issues, return counts or chosen branches. After preparation, every service is a free draw of one uniformly eligible name then a uniform legal partner.

There is a cost. The observer marks the last \(n\) issues in a chosen history, and updates the marks. With those marks erased the unmarked comparisons are identical in law on their entire futures. This is information a population of descendants can carry given a way to recognize them. It does not make them earlier necessary causes. A separate [matched number of returns](count.md) test goes beyond an explanation by speed. [Plan](../plan/live.md)

## The marks

Mark the newest \(6n\) names 0. The others are blank. Two 0 payers give their six the mark 1. Two 1 payers give their six 2. Every other payment gives six blanks. After each payment, if a whole separate part consists of exactly six names with the mixed-even missing relation, all marked 1 or all marked 2, change all six to 0. Apply this to *all* such parts. The drawing ignores the marks. In particular this observer may register a six made of different issues. It never changes a mark on an idle independent part a second time.

Start with an independent mixed-even six \(E\) all marked 0. Count only first registrations, keeping each registered family out of this parent's account thereafter. Each live age \(j\) carries value \(3^{-j}/6\). The total cannot increase in this account, since two equal payers pass their combined value to six new names or lose it. Each registration takes at least \(1/9\). At most nine can occur. All decisions finish in finite time almost surely, by finite successive cohorts and eventual expenditure of each name. Returned families are independent fresh copies under the [separate clocks](../supply/proof.md#fresh-independent-families-and-the-unbounded-count).

The lower bound
\[
              \mathbb E K\ \ge\ 26970352/26801775>1
\]
for the number \(K\) still applies. The [two-generation calculation](../supply/proof.md) was for intact issues, so check premature registration. In every counted event leading to age one, the surviving originals are marked 0, cannot be registered, and cannot be inside an earlier registered family. For age two the first issue \(B\) is in a ten and its first counted single occurs in the ten or fourteen. Its five survivors then have an ordinary companion of at least three throughout the charged waits, including a fresh six when the companion pays with an outsider. Four survivors still have a companion of six on the successful routes. They stay in a menu of more than six. When three remain, mixing on their triple is mandatory, impossible inside a whole mixed-even six since every three-letter projection there is full. A separate opposite pair is also safe. Thus none of these routes is interrupted by the wider registration rule. Each credited return is still counted in its own part. This establishes the lower bound without identifying the two counts on other tapes.

## A value that can be read at the current draw

Use the independent clocks in which each name initiates payment at rate one. The waiting time at total size \(N\) is exponential of rate \(N\), independent of the physical payment. The full times go to infinity almost surely: the means \(1/(N_0+4j)\) have divergent sum and the centered independent waiting times have summable variances. These clocks are a calculation of the stated ranked drawing.

Let \(T_i>0\) be the first registration times of \(E\) relative to its start. There is a unique \(\lambda>0\) such that
\[
      \mathbb E\sum_i e^{-\lambda T_i}=1.
\]
The left side is continuous, strictly decreasing from a value above one to zero, by the bounded count. At \(2\lambda\) it is some \(\rho<1\). For any current marked part \(B\), write \(v(B)\) for the mean sum with this same discount of its own *remaining* first registrations, starting now. Registered parts, already reset, begin at 0 with \(v(E)=1\). Blank parts have value zero. Each actual part at a cut has a well-defined value from its own present missing table and marks, by the same mass bound on any finite initial count. The definition involves integration over future choices. It is not a claim of a fast predictor. For a fixed state and positive discount, truncation at rank \(j\) has error at most the initial mass times nine times \(\prod_{k<j}(1+\lambda/(|B|+4k))^{-1}\), tending to zero. One can retain every previously registered family in the simulated clock and ignore its subsequent scores. Bracketing the unique root by such finite sums permits arbitrary accuracy.

**Second moment.** At depth \(r\) of successive registered families from \(E\), sum the products of the discounts along each descent. The products are exactly the discounts from time zero. This sum is a mean-one martingale in \(r\) under the independent family construction. If \(s^2\) is the variance of the sum at the first level, the independent centered offspring contributions give expected squared increments \(s^2\rho^r\) from level \(r\) to \(r+1\). Thus it converges in mean square to \(W_E\), with second moment at most \(1+81/(1-\rho)\). For each prepared arm after release define \(W_B=\sum_i e^{-\lambda T_i}W_{E,i}\) from the first registrations there. The returned family experiments are independent of the parent's account, so \(\mathbb E W_B=v(B)\). With just six initial marks in this part its second moment is at most \(C=81(1+81/(1-\rho))\), independent of the preparation size. No count of births in other parts is suppressed by using these clocks. One can construct separate clocks recursively at the registrations. The parent only uses clocks from parts it still owns.

At any finite cut after release, expand the random limit at the finitely many registrations already observed. Every still pending contribution is in exactly one current part. Its conditional expectation, discounted from the beginning, is \(e^{-\lambda t}v(B)\) at elapsed time \(t\). This follows by restarting the surviving clocks and marking rule at the cut. In particular simultaneous registrations are counted once per separate part. No depth counter is needed.

## Distinguishing the two roles

Use [the common host](host.md) with \(n\) newest issues, each \(G\) or \(Q\). On a successful release the \(n\) marked arms are independent, each with one observed six. Write \(u_G,u_Q\) for their respective expected discounted sums. On the good first hit of the body the untouched \(G\) immediately becomes a separate all-0 root. The remaining probability of failure tends to zero and the waiting time tends to zero as \(K\) grows. Since at most nine first registrations are possible, \(u_G\to1\). For \(Q\) the four-single success gives exactly one registration after a first hit whose hazard is at most 12. Its time is stochastically at least an exponential wait of rate 12. Including failure gives
\[
                  u_Q\le 12/(12+\lambda)+9\epsilon_K .
\]
This uses the unconditional first-hit discount to bound the successful part, with no conditioning on future good stock. Fix finite \(K\) making \(\Delta=u_G-u_Q>0\). All registrations are counted. No useful payer is selected in a free future.

Take \(n\) a multiple of \(a-1\). Alternative \(j\), \(0\le j<a\), has \(jn/(a-1)\) of the newest marks on \(G\). The target means
\[
       d_j=n\big(u_Q+j\Delta/(a-1)\big)
\]
are equally spaced by \(g=n\Delta/(a-1)\). Permuting the arms does not matter. The same older ordinary six control has exactly the \(Q\) law. With no order-dependent marking at the cut all matched payments can be coupled forever, giving no distinction.

## One guarantee for every late rank

Start the auxiliary clock at the common cut. Let \(Y=0\) on a failed release, and \(Y=e^{-\lambda\tau}\sum_B W_B\) on a successful one at time \(\tau\). Include the phases after the release in each \(W_B\) from that instant. The release event has probability \(p_*\), independent of \(\tau\) of rate \(t\), and the future arms are independent with the stated laws given the release. Thus
\[
       \mathbb E (Y-d_j)^2
            \le n C + 81 n^2 \left(1-p_*+2\lambda^2/t^2\right).
\]
Indeed \(0\le d_j\le9n\) and \(1-e^{-\lambda\tau}\le\lambda\tau\).

At global rank \(r\) after the common cut, condition \(Y\) on the ranked actual history **without** the holding times. These conditional expectations form a martingale. At any rank at or after a successful release the conditional expectation is exactly
\[
    H_r=\left(\prod_{k=0}^{r-1}(1+\lambda/(N_0+4k))^{-1}\right)
                 \sum_{\text{current parts }B} v(B).
\]
First condition also on the times and use the pending-contribution calculation. Then average the discount of the elapsed time given the ranked choices. Each wait has rate determined by rank alone. This calculation charges every exterior payment. \(N_0\) is the fixed global size at preparation, and \(r=(N-N_0)/4\) comes from the current global size \(N\). The reader uses this expression at **all** ranks, with no need for a release flag. Equality to the conditional expectation is claimed after successful release only.

Decode to the nearest \(d_j\), with fixed tie breaking. For a finite horizon stop the conditional-expectation martingale on first differing from \(d_j\) by at least \(g/2\). Conditional Jensen's inequality bounds that crossing probability by \(4\mathbb E(Y-d_j)^2/g^2\). Let the horizon increase without limit. The probability of **any** wrong answer after the first host service is therefore at most
\[
     1-p_* + 4\big[nC+81n^2(1-p_*+2\lambda^2/t^2)\big]/g^2 .
\]
First increase \(n\), then \(\ell\), keeping each finite. The bound becomes smaller than any requested \(\varepsilon\). This also controls the error after every initial name has gone, with no new preparation as the ranks increase. Each individual fixed initial or later name eventually pays almost surely. The marks need no memory beyond their present values, but their number and the size of the relation can grow. A uniform alphabet of \(2^b\) alternatives can be read in this sense for any fixed finite \(b\). The preparation grows with \(b\). The result does not say that a fixed message set becomes more informative as the law runs, nor that the unmarked law learns a preference for these orders.
