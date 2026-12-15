# How fast can the consequences of a payment accumulate?

Under the [unchanged tests](../plan/main.md) draw an eligible first name uniformly, then a legal partner uniformly. Start with one knot. Count links rather than losses, so a lone loss has length zero. For \(n\) large, let \(L(m,n)\) be the maximum length using **only** losses at ranks in \((m,n]\), over all starting losses there. All intervening payments still count in the law and in the rival tests. No size bound, deadline, predetermined group or prospective choice of line is used.

**Upper bound.** Almost surely, simultaneously for all sufficiently large \(n\) and all \(0\le m<n\), putting \(T=\log((n+2)/(m+2))\),
\[
             L(m,n)\ \le\ C\,\frac{\log n}{\log(1+\log n/(1+T))}.       \tag{1}
\]
Here and below logs in rates are natural. The same bound holds with \(T\) replaced by an upper allowance on the **actual continuing reciprocal expense** from the first loss through the last, on every path kept within that allowance. For large allowances one may also use the whole-run bound \(O(\log n)\). In particular the upper orders are \(\log n\) over a whole history and \(\log n/\log\log n\) over its last half or at any fixed expense. [Attainment and scope](lower.md)

The main estimate is conditional from a **single** current loss. It does not use asymptotic regularity of its subsequent growth. We then use the bound on actual stored preparation at its entrance. The proof even pays for all choices of the successive *losses* in hindsight. Different rivals witnessing one link do not create different links.

## Price just the work on the ancestry

Start at a loss \(h\) in a part of size \(s\). Choose an exact [entry presentation](../../AFTER-THREE-20261215-001/entry/rank.md) with charge \(I\) measurable from this prefix. Track its initial ordinary groups, and every new mixed six issued from this payment onwards, up to the first payment of two members together or the single that leaves two. An ordinary group at the entrance has three to six members. Other initial names never need to be reclassified for this estimate. The opening loss itself cannot be a first double on such an ordinary roster. At each later cut **within a single physical descent** keep the following tallies from the opening through the cut.

* \(D\) counts first internal doubles with four to six slots remaining.
* \(E\) sums the increase in part count less one for each terminal single on that payment and less one for a first internal double on three remaining slots.

The terms of \(E\) are nonnegative. Each terminal single detaches a separate opposite pair, with the fresh issue elsewhere. A first double on three releases an independent even six and leaves an old name. These facts include groups first tracked at the entrance. From the [rank count](../../AFTER-THREE-20261215-001/entry/reserve.md) applied just to these physical ancestors, setting other daughters aside for the rank calculation, **at every cut**
\[
                               E\le I+D .                               \tag{2}
\]
This holds because the total number of parts of this reduced list is one plus all the actual part-count increments along it. No payment in a departed daughter affects any of these parts. All actual replays still keep those payments. In particular no current choice of an entrance with minimal price has to agree with the estimate used at an earlier source.

Make a label at \(h\) with weight one. On a later payment \(f\), take each earlier labelled loss \(g\) on the paying ancestry whose change can save some watch of \(f\), once. If there are any, label \(f\) by \(e^t\) times the sum of those weights, for \(t>0\). Even if explanations overlap this is the sum of \(e^{td}\) over distinct paths of \(d\) links from \(h\) ending at \(f\). Labels in a part are copied to **every** daughter, even if the corresponding alternatives have already failed. A label elsewhere cannot save the watch because the actual part of a source and every other part are independent from the time of that source. To avoid a spurious branch of the computation, an earlier label contributes to \(f\) only with its single actual successful comparison, never once per path in a different daughter.

In each current descendant part let \(V\) be the sum of all its label weights, \(a=\log(1+e^t)\). Use the adjusted sum
\[
                             W=e^{a(D-E)}V .
\]
Every daughter gets the same updated sum. In particular it is not split in proportion to size. The factor can always be removed at cost at most \(e^{aI}\), by (2). At the initial daughters the adjusted value is at most one.

## What can raise the sum?

Condition on all physical history and on which part of size \(c\) is about to pay. Its pair is uniform on that part.

1. If the payment contributes to \(E\), even **all** earlier labels contributing together cannot increase \(W\). The loss adds at most \(e^t V\), and the adjustment divides by at least \(1+e^t\). A contributing first double is impossible on a loss.
2. A first double raising \(D\) has conditional probability at most \(5/(c-1)\). Each eligible name has at most five partners in its own tracked ordinary group. Such a payment is lossless. An increase of \(W\) here is at most \(e^t W\).
3. At any other payment with incoming links, **every** saved witness uses at least one surviving name of a just-released ordinary pair. Otherwise the saved endpoints occupy two distinct parts outside all such pairs. This costs one more division in \(E\). For each proposed source separately, the [terminal-single necessity test](../../AFTER-THREE-20261215-001/entry/rank.md#what-is-charged-to-future-payments) then requires a preceding single by that source on one of these very rosters. A source uses at most two, each with exactly three left when it can contribute. Given this history it can contribute only if at least one of at most six definite names pays. Its probability is at most \(12/c\), by counting both possible positions. Sum this bound times the **corresponding** label weights. This pays also for any case with several working sources or several detached pairs.

In particular this argument never classifies a loss by a less expensive working comparison while extending another one without charge. The conditional expected new \(W\) is at most
\[
       W\left[1+e^t\left(\frac{5}{c-1}+\frac{12}{c}\right)\right].       \tag{3}
\]
This direct estimate is meant to control rate of accumulation. Its right side can exceed the old sum.

## Pay for time or for actual services

Let \(M=\sum_p c_p W_p\) over the real current parts descended from \(h\), initially at most \(s+4\). Put \(K=70e^t\). The total daughter size at a turn in \(c\) is \(c+4\). The conditional expected increase of its contribution to \(M\), given that part acts, is at most
\[
          W[4+(c+4)(5/(c-1)+12/c)e^t]\le K W
\]
since \(c\ge2\). That part's actual chance to act is \(c/N\) at total size \(N\), paying for the full competition elsewhere. Thus, with \(N_j=8+4j\), from source rank \(i\) to observation rank \(n\),
\[
       {\mathbb E}(M_n\mid {\cal F}_i)
             \le(s+4)\exp(K\textstyle\sum_{j=i}^{n-1}1/N_j).
                                                                    \tag{4}
\]
Alternatively let \(H_p\) charge \(1/(c-1)\) for every actual payment after the source on the ancestry of \(p\), including any marked payment itself. The sum of \(c_p W_p e^{-K H_p}\) is a nonnegative supermartingale by the same calculation, since \((1+K/c)e^{-K/(c-1)}\le1\).

A path of length \(d\) by \(n\) gives at least \(2\exp(td-aI)\) in \(M_n\). Every subsequent daughter still has the label. For the expense version, if the expense through the target was at most \(T\), the discounted sum at that **target** was at least \(2\exp(td-aI-KT)\), even if the ensuing payments cost much more. Stop at first passage of that threshold. For either test we obtain
\[
 \Pr\{\text{a qualifying path of length at least }d\mid{\cal F}_i\}
       \le (s+4)\exp(a I+K U-td)/2,                                   \tag{5}
\]
where \(U\) is the time sum in (4) or the stated expense limit. No future rank need be fixed for the expense inequality. The same estimates apply to multiple paths when using the sum of their weights at a common cut on one descent.

## All beginnings at once

Use the [simultaneous bound on inherited preparation](../inherited/moment.md). With probability one, eventually all entrances by \(n\) admit \(I\le C_0\log n/\log\log n\). In applying (5) at a candidate source, test this bound on its **present** chosen entry charge, not the future simultaneous success event. Earlier isolated finite exceptions can be absorbed since this threshold increases. Take
\[
                  t=\log(1+\log n/(1+T)).
\]
For the rank interval in (1) the time sum is at most \(1+T\). For the expense test allow first all integers \(0\le T\le 2+\log n\), rounding each noninteger up. This changes the claimed bound by at most a constant factor. In both cases \(K U=O(\log n)\), and \(a I=O(\log n)\). The constants are absolute. Choose \(d\) the ceiling of a sufficiently large constant times \(\log n/t\). The probability charged to a specified start, endpoint bound and interval with a qualifying entrance is at most \(n^{-6}\). Summing over all \(n\), at most \(n\) sources, and \(O(n)\) intervals or allowances is finite. The probability of any later violation tends to zero by the union bound. Larger expense allowances are already covered by the whole-history estimate. This proves (1).

For the whole-history bound alone even a logarithmic inherited price suffices. One can also open at the seed with a fixed exceptional charge, track every new issue, and charge \(D\) along each ancestry. The [mass estimate for first doubles](../../AFTER-THREE-20261215-001/entry/price.md#an-actual-draw-at-an-exact-family-rank) gives a polynomial expected sum of \(c e^D\) by \(n\), hence a simultaneous \(O(\log n)\) charge by the same union bound. That simpler argument loses the sharper estimate on the last half.
