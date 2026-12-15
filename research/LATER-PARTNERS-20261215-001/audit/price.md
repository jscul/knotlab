# Independent check of the all-partner price certificate

[Price to check](../triple/bill.md) · [Independent finite-difference checker](price.py) · [Original certificate](../triple/price.py)

The quadratic allowance certifies the stated detour price, conditional on the separate physical result covering the seven tests and their killing rates. I recovered the polynomial from an enumeration of actual group slots in the provisional updates.

The residual in the second inequality of (2) has total degree at most three. Its rates multiplied by \(s-1\) have degree at most two. The group changes have fixed increments for each type, so the difference of the two quadratic allowance values has degree at most one. At each of the 56 integer grid points \(|X|\le3\), enumerate every physical pair avoiding the triple, update its roster, and use multiplied weight two for each pair. Recover the polynomial in the binomial basis by the forward differences at zero, then expand each binomial factor in ordinary powers. All 56 ordinary coefficients are strictly positive, the smallest \(61/5600\). The recovered polynomial also agrees at the held-out grid point \((1,2,0,1,0)\).

For the first inequality of (2), fix each of the 15 kinds of pair on different groups or individual names, and each of the four kinds of pair within a mixed group. Give the paid groups their minimal roster. Its allowance increase is affine in the extra counts. The value at no extra counts and the finite differences of adding one extra of each type determine its entire affine formula. The smallest such intercept is \(145181/4000\), and the smallest slope is \(568831/100000\). Thus all provisional increases are nonnegative even when the actual continuing child discards some of that roster.

For a live test \(a\), let \(r_B\) be the rate of the first triple touch and \(r_{K_a}\) the rate of an event killing that test before any triple touch. The expected rate of change of its allowance, plus the weighted bill at the first triple touch, is at most
\[
 -(r_B+r_{K_a})Q(X) + r_B b(s)
   +\sum_{\text{off-triple draws keeping }a\text{ live}}
       r_\Delta \bigl[Q(X+\Delta)-Q(X)\bigr].
\]
In the sum, draws elsewhere that leave the test live leave its count unchanged. Every killing draw subtracts its full allowance. For a draw in the triple's part, adding its provisional increase to the sum as well can only enlarge the upper bound, by the first inequality. A draw that kills several live tests may be charged against each separate test account. The single-test bound is conditional on the actual prefix and allows dependence between accounts. With the physically established lower bound on \(r_B+r_{K_a}\), inequality (2) bounds this displayed rate by zero. Dividing by the full global rate gives the same conditional inequality in the actual ranked draw, including all outside draws.

At \(g\), the first term in its bill counts a decrease of the flexible-piece count once using the actual roster with the entrance removed. The fixed-roster price includes matches to every same-part rival. The second term uses A608's same-part condition so that a genuinely different rival must spend an old survivor of \(g\). The deadline excludes the birth spending that survivor, even when it also touches an earlier issue. The two-input and larger-merger fees give
\[
 \mathbb E[T D+U(L/2-D_0)]\le (T+6U/7)v/4=51v/280 ,
\]
using \(T-U/7>0\), \(D\le L/2\), and the two expected deadline inequalities of the linked proof. Only this second fee is repeated for each of the \(s-2\) old survivors. This is a count bound after \(g\), with the actual future on all of its descendants and with earlier competition still charged separately.

For the entrance there are two choices of five, six shuffles of two singles and two doubles, \(5\cdot4\) choices for the two distinct five-slots, \(6\cdot5\) for the singles on the issued six, and six choices of the first double among the four remaining names on that six. This yields \(43200\) named schedules. Each has the product of the four local prices at sizes \(16,20,24,28\). These prices cover the first four services of that independent part, allowing the old separated pair to act in between. The probability of the prepared entrance is \(1/55062\). The exact computed allowance at the entrance is \(12774747/10000\), making the total over seven tests \(4258249/26220000<0.163\).

The capped pilot took \(0.02\) seconds and about \(11\) MiB RSS. The full independent check took \(0.09\) seconds and \(11724\) KiB RSS in a 2 GiB, 45-second cap. The original check took \(0.03\) seconds and agreed. The finite differences certify the inequalities for all nonnegative integer rosters. The coverage of the seven killing tests uses the separate physical argument.
