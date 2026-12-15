# All delays and one intervening loss

[Payment bound](weighted.md) · [Direct price to the fourteen](../../LATER-PARTNERS-20261215-001/discount/proof.md) · [Which returns certify survival](../../CHANGE-THE-LOSS-20261215-001/visits/certificate.md)

## Scope

Start anywhere on a reachable finite history with one fixed loss \(f\), in a whole acting part of size \(s\). Its family starts with \(v=s+4\) names. Each subsequent payment in that family adds four, so \(N_j=v+4j\) after \(j\) payments. Retain **all** descendant parts and every draw. A part of size \(u\) gives each of its unordered pairs probability \(2/[N_j(u-1)]\) on the next family draw. This follows by restricting the uniform eligible name then legal partner drawing to the family. A legal rival at the source belongs to that same original part, so the untouched exterior is separate on both histories. Its work can be left in the global history. No outside growth needs to wait.

Write \(f\to g\) for this link. A surviving pair can meet just before \(g\), which removes that permission. Replacing just \(f\) by another legal payment in its own acting part lets the same two names meet both before and after \(g\), keeping all other actual payments on their original names in order with the same output slots. Require every output of \(f\) spent before \(g\). A missing input fails. One such rival and watch suffice. Asking to save a watch at \(f\) too or ruling out earlier shortcuts can only reduce this count. A literal omission would remove the six slots.

Let \(J\) denote a loss on the complete [fourteen-name relation with its cross payment](../../AFTER-THE-DOUBLE-20261215-001/returns/repeat.md). The comparison for \(g\to J\) starts from the actual prefix again. Count a physical \(J\) at most once even when observations made later disclose several explanations. We prove the mean number of direct \(J\)'s and \(J\)'s reached through **any one** intervening \(g\) is finite and the mean after rank \(n\) tends to zero with an explicit estimate. No condition is placed on the intervening type, its preparations or either delay. The tests bound a union over paths. They do not require that the observer can identify in advance the links which will work.

## All direct effects

Set \(p=8/5,\ \epsilon=1/2000,\ \eta=\epsilon/4,\ A(s)=(s-2)C(s+4)\), with \(C(v)=120Lv+Dv^{18/5}\) from the payment bound. Empty comparisons cost zero. Use an independent exponential wait at the current total rate at every step. Let \(t_j\) be time at family payment \(j\) after the source. The bound reads
\[
              \mathbb E\sum_{f\to g} e^{\epsilon t_g}s_g^p\le A(s) .           \tag{1}
\]
Here \(t_g\) means the time of the actual later loss, \(s_g\) its whole paying size just before it. Its type can be recognized by its prefix. The sum includes every distinct direct effect, whether or not it leads anywhere.

For an arriving rank \(j\), the independent multiplier has mean
\[
 \prod_{i=0}^{j-1}(1-\epsilon/N_i)^{-1}
 \ \ge\ \exp\left(\epsilon\sum_{i<j}N_i^{-1}\right)
 \ \ge\ (N_j/v)^\eta .
\]
This uses the draw-independent total rate, the logarithm bound and the integral of the decreasing reciprocal. Hence the mean sum of \(s_g^p\) for \(g\)'s later than \(h\) is at most \(A(s)(v/N_h)^\eta\). The analogous result starting afresh at rank \(j\) uses the time difference from \(t_j\). Even in the entire original family the part containing the new source has independent future clocks at its actual rates. The fixed exterior does not affect any of its comparisons. Thus the original-family rank bound starting there has numerator \(N_j\), including every branch, even those outside that new source's descendants.

## Two links ending at the fourteen

By the direct price to \(J\), conditional on the past up to each reached \(g\), every direct \(J\) from it costs in total mean at most \(20s_g^p\). It follows from (1) that the lifetime mean of the union through one such intermediate is at most \(20A(s)\). The direct count adds at most \(A(s)\). No independence between the later uses of two different intermediates was invoked.

Write \(K=360L+81D\), so \(A(u)\le K u^{23/5}\) for every \(u\ge2\), using \(u+4\le3u\). For any integer \(0\le h\le n\), the mean of this union, including direct returns, **strictly after** rank \(n\) is at most
\[
 A(s)\left\{(v/N_n)^\eta+20(v/N_h)^\eta+
                      K N_h^3 (N_h/N_n)^\eta\right\}.                       \tag{2}
\]
The first term pays the direct effects. For an intermediate after \(h\) use its whole onward price and the late bound from (1). For one born by \(h\) at rank \(j\), pay \(A(s_g)(N_j/N_n)^\eta\) for all its direct effects after \(n\), of any kind. This is at most \(K N_h^3 s_g^p(N_h/N_n)^\eta\), since \(s_g\le N_h\) and \(23/5-p=3\). Sum using (1) again. Counting by explanations is only an upper bound.

In particular take \(h=\lfloor n^{1/24002}\rfloor\). The second and third powers of \(n\) in (2) are then both \(-1/(8000\cdot24002)\) in the resulting asymptotic upper estimate, since \((3+2\eta)/24002=\eta\). This choice shows convergence, with no practical numerical cutoff intended. One can instead choose \(h\) and then \(n\) in sequence. Finite prefixes have rational draw weights and every legal rival can be tested on them. Thus one can approximate this two-link mean to any positive tolerance using finite work, with no assertion that the required work fits the current compute budget. Count distinct successful payments before adding their prefix weights.

## Why this is a boundary

The power of the acting size matters. The estimate for reaching a fourteen from \(g\) used a multiple of \(s_g^{8/5}\). The estimate for reaching *arbitrary* further kinds with that weight uses \(A(s_g)\), growing like \(s_g^{23/5}\). One cannot substitute the second price for the first in the lifetime argument. A bound that loses this power at every change does not give a bound on the sum over all lengths. Even the finite two-link mean here has not been shown to be less than one. Nor are the returned payments necessarily unused or disjoint.

The older [fixed-source criterion](../../CHANGE-THE-LOSS-20261215-001/visits/certificate.md) allows arbitrarily many intermediate changes on the way to a reached fourteen. Its threshold is more than one distinct fresh reached copy on average at a single fixed family rank, with every resulting part of a counted copy still untouched. This proof gives neither that lower bound nor an upper bound over such unrestricted paths. It does show that returns from paths of at most two links cannot by themselves give an unbounded total mean from one source. A useful point of reentry would be an estimate that covers a third link without increasing the power needed at earlier losses and controls repeated explanations of the same physical return. Mere finiteness of a further individual moment would still leave the problem of summing over lengths.
