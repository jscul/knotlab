# How often must a surviving line change its cause?

Begin at one observed loss. Allow every actual direct successor under the [same test](../context.md) as a child. For this upper bound unfold the choices into paths, so one physical child reached in several ways is overcounted. Use the auxiliary times of the actual history. Set \(C_s=120(s+4)(s-2)\), \(\epsilon=1/2000\). For a path from the start at time 0 to its dth child at t, give it weight
\[
 e^{\epsilon t}\bigg/\prod_{i=0}^{d-1} C_{s_i}
\]
where \(s_i\) is the paying size before the ith loss, beginning with the root. The start has weight one. For **each path**, conditional on the actual prefix at its last payment, the [time-weighted bound](tail.md) shows that the mean sum of its immediate extensions' weights is at most its own. No independence among paths or their families is required. Whether an extension exists can be decided by its endpoint, using the actual prefix. In particular there is no conditioning on eventual successful spending after that endpoint.

Stop extending a path the first time its weight is at least A, with \(A>1\). For depth d, the mean sum of stopped weights through d plus those of paths still running at d is at most one. Indeed, apply the preceding conditional inequality at the endpoint of each running path, indexed by its finite sequence of birth ranks, then sum the nonnegative expectations. Thus the probability that **any** path ever reaches A is at most \(1/A\), by increasing d. Almost surely a finite random K works simultaneously on all paths from that birth:
\[
 \epsilon t\le K+\sum_{i<d}\log C_{s_i}.
\]
The total population after rank n is \(8+4n\). The independent exponential times between ranks have means \(1/(8+4n)\) and summable variances. Hence time to rank n is \(\tfrac14\log n+O_\omega(1)\) almost surely. If a line continues forever at paying sizes at most B, its first loss beyond n needs at least \(\log n/(8000\log C_B)-O_\omega(1)\) links. This also holds with an eventual bound B by restarting after the exceptions. The [bound on all such ancestries](../../WHICH-SEPARATION-20261214-001/continued/consecutive.md) gives the reverse order. The statement is conditional on a line existing.

There is a weaker minimum even with no size limit. After rank r a current name avoids use through rank m with probability
\(\prod_{j=r}^{m-1}(1-2/(8+4j))\le\sqrt{(r+2)/(m+2)}\).
For any \(p>3\), sum the union bound over the \(8+4r\) names and dyadic r at \(m=\lceil r^p\rceil\). The series converges. Eventually every one of those names has paid by m. A different legal rival at a source through r must have spent some actual survivor. If a direct link reaches *beyond* r, at least one such survivor is still present at r and must stay present through the target. Thus from a large rank j every next link ends by \((2j)^p+1\) using the next dyadic r, including when the endpoint lies before r. Iteration along any infinite line gives a lower limit of at least \(1/\log 3\) for the number of links through n divided by \(\log\log n\), taking a countable sequence \(p\downarrow3\). There are only finitely many successors to any of the exceptional early sources almost surely.

These are restrictions on the speed of a possible line. Large new paying parts could still pay for long waits. No estimate here puts the mean number of renewed losses below one.
