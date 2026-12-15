# An explicit finite return range with an error bound

Use the [finite records and actual comparisons](../../PAY-THE-FAMILY-20261215-001/retire/proof.md) and [their return rule](../../PAY-THE-FAMILY-20261215-001/retire/return.md) at fixed whole-family gap \(R\). We give the previously unspecified range and a truncation bound on the **expectations**, even at unbounded acting sizes.

At \(R=3\) take \(K=28\) by the [joint calculation](../replay/check.md). At general \(R\) use any threshold passing the [price test](proof.md), for example \(18R+2\). When a whole part of size \(s<K\) is first encountered on a path, including an initial small part, count the next \(R\) services in that entire family. At this time every comparison already able to enter from outside has expired. Every remaining comparison in it began during those \(R\) payments. Take one output record per oldest still live source family inside, carrying all its later active causes, complete actual initial relation and subsequent physical work. The records' combined current roster here has size at most \(K-2+4R\). Their original and issued slots together use at most \(K-2+6R\) names. Thus the respective numbers are **38 and 44** for \(R=3\). Other work has no further access to the outputs. Retain all actual outside work up to release. It can spend inputs required by a rival. There can be several distinct outputs from one small visit, at most \(R\).

## Expense between releases

At a given return record the old comparisons may be numerous. In each current part of size \(s_i\ge K\) allow one coverage interval for **all** the old comparisons, through its next \(R\) family services. Any incoming comparison that can affect this part has a family containing all its later services until it expires. It can do no later work inside from this entry. A comparison already present at the cut cannot have paid a single in a six issued after the cut. When classifying \(A,B\) use only such later issued sixes. Thus every successful admission through one of the incoming comparisons costs a \(B\), unless another eligible new source already pays for that target in \(A\).

Run the [large-loss calculation](proof.md#all-routes-at-once) separately on each such initial part with the indicated coverage interval. The synthetic initial allowance needs no clean candidates and may use the crude \(yR\) for doubles. The [rank bound](count.md) starts directly from this part, without a marked payment at entry. It has the same \(s_i/2-1\) allowance. End a descent on its first visit to a part smaller than \(K\), so do not admit further large losses **through that part** to this calculation even if it grows again. Whole-family deadlines of older active comparisons still count its services. No outside comparison can purchase an extra extension of the initial coverage. Conversely after that coverage a newly entering loss needs a retained newer parent or it is not reached. Thus the exponential bound (2) applies to the number \(T_i\) of live-union hits used by the large calculation. This argument permits exterior comparisons and the intervening services required to decide them. They can remove an incoming opportunity and cannot violate the supplier, deadline or clean-use bounds.

Write \(s\) for the total entering size, \(T=\sum_i T_i\) over the large initial parts. Disjoint first small visits can number at most \((s+4T)/2\): freeze each on arrival and count its at least two names. All large work prior to the visits either has a live source or lies in an initial coverage interval. Once a branch has neither, no output can ever come from it. It need be explored no further. In particular this bound concerns the visits needed to compute the output, not every later small part born with no path from the record.

Every actually pending draw in the [whole return calculation](../../PAY-THE-FAMILY-20261215-001/retire/return.md#why-different-release-times-cause-no-bias) can now be included in either the large-interval cost or a small visit's \(R\) draws. Work in an initial small part is included from the outset. An older source may expire because work in another part spent the time or the rival. This cannot increase either upper bound. A first small visit may finish before some other live interval, but any older source that contained the visit has already expired by then. Consequently the number of pending draws \(Y\) needed to complete one return and the number of its outputs satisfy
\[
           \#\text{outputs}\le Y\le Rs/2+(1+2R)T .
\]
At most \(s\) initial large parts contribute. For integer \(u\ge1\), (2) and a union bound give
\[
 \Pr(Y>Rs/2+(1+2R)su)
 \le s\exp\!\left[-\frac{((1-\rho)(u/R-1)-y s/2-yR)_+^2}
                         {2ub_R^2}\right].
\]
This is a computable exponential bound for fixed \(s,R\). It uses neither independence of the admission histories nor one selected descendant.

## What the finite procedure decides

At every depth \(d\) of the **pending-draw** calculation, one can enumerate the finitely many actual draw histories to that depth with rational probabilities. Choosing a pending family uses its exact size share among the pending families. Work already independent of every pending obligation is integrated out. The contribution lost by setting the whole output list to zero on \(Y>d\) is at most
\[
                 d\,\Pr(Y>d)+\sum_{j\ge d}\Pr(Y>j).
\]
The preceding bound makes this effective. For example once \(u\) is large enough that the positive part exceeds \((1-\rho)u/(2R)\), use a geometric series for blocks of \((1+2R)s\) successive \(j\)'s. No claim of practical running time is made. Using a whole-list truncation here only computes means. A finite continuation test using outputs before a cutoff still has to preserve independence at their release.

The existing criterion tests for a strict multiplying class of reachable records in this finite range. Its independence proof waits for the full \(R\) payments before restarting. Arbitrary-accuracy enclosures of the entries do not in themselves decide a critical equality or certify that a small positive transition is absent. Reachable records are the ones with a path from the source, not all formal tables on 44 names. Exact sign, the actual numerical matrix and the unrestricted wait question remain separate.
