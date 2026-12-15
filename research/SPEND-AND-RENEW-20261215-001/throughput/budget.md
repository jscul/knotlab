# Variable family size and arbitrary waits

Keep the [whole-family count](family.md). For a link at family turn \(j\) from an opening of \(v\) names, charge
\[
   D(v,j)=\sum_{i=0}^{j-1}\log\left(1+{78\over v+4i}\right).
\]
Almost surely on **every** infinite fully spent path from one fixed loss,
\[
 \liminf_{d\to\infty}d^{-1}\sum_{l=1}^d D(v_l,j_l)\ \ge\ \log(343/16).
\]
In particular the mean of \(j/v\) has lower limit at least \(\log(343/16)/78>0.039\). Also the lower limit of the mean of \(\log[(v+4j)/v]\) is at least \(4\log(343/16)/78\), by \(1+78/y\le (1+4/y)^{78/4}\). This latter charge allows for a very long wait after which the family is much larger. Unlike a cost on the one part continuing the path, all denominators here include **every** daughter of the current source. Each link starts counting anew from its own source. We do not give growth an unused old source back.

## The charge for a direct successor

Use the [line-copy argument](upper.md), but follow just **one** source \(h\) and account separately for all subsequent services directly reached from it. Its entrance price \(m(h)\) is the sum of \(3^{K_i}\) on its required daughters immediately after its payment, using the same historical convention. This is finite and at least one. For each current descendant that still carries this source keep weight \((7/2)^{u_h}3^K\) and let \(M\) be the sum. The index \(u_h\) is the number of draws having spent at least one of its outputs, capped at three and counted in the entire family. In particular \(M_0=m(h)\).

At the next family payment \(g\) in full population \(N\), let \(J_g=1\) if it is a distinct direct success from \(h\) after full spending, and zero otherwise. Take \(J_g m(g)=0\) if no loss occurs. Then
\[
 \mathbb E\left[M_{\rm next} + (343/16) J_g\,m(g)\mid \text{past}\right]
       \le(1+78/N)M. \tag{1}
\]
Here \(343/16=(7/2)^3/2\). The direct term on a successful payment is **half** of the sum on its own daughters after payment, because then the source has attained its capped value. There is one copy in the paying part. The list of daughters in \(m(g)\) is the same list used by the earlier source at this turn, since the ordinary rosters are the actual historical ones throughout. The comparison can cross a division only into those daughters.

For the calculation start by ignoring progress and including the possible half-share.

1. With an extra division \(e\ge1\) at a loss, the multiplier is at most \((1+e)(3/2)3^{-e}\le1\). Nonlosses other than first doubles also cost at most one. With no extra division at a loss the source must have previously used a member of one of the two possible nominated groups for a real success. The extra half then costs at most \(6/N\) times the old weight by the six-name bound on those nominations.
2. A first double on an ordinary group cannot be a loss and multiplies the base weight by at most three including all retained daughters. In size \(s\) its unconditional chance in that part on this family turn is at most \(s\min(1,5/(s-1))/N\le6/N\). The excess costs at most \(12/N\).
3. For **each** part's copy the probability of progress anywhere is at most \(12/N\). The base multiplier before the direct term is at most one except on a first double in the copy's own part, where its excess is at most two. The chance of a first double there simultaneously using a member of the source's issue is at most \(6/N\), since both payers are from that same issue, so the first payer must be one of the six. Thus the progress increment, including remote progress, costs at most \((7/2-1)(12+2\cdot6)/N=60/N\). It never coincides with a direct success.

Adding the three costs proves (1). This bound does not charge the stock to each new candidate as if it were supplied free.

## Start the same estimate at every successor

Multiply (1) by the reciprocal accumulated factors through the next turn, telescope and keep every nonnegative direct term. Thus conditionally at \(h\)
\[
 \mathbb E_h \sum_{g\text{ direct}} {m(g)\over m(h)}
                      {343\over16} \exp[-D(v,j_g)]\le1.
\]
At actual payment \(g\), the next application starts exactly at \(m(g)\). The product along \(d\) links cancels the intermediate prices. The expected sum of these products over all such paths is at most one by conditioning at successive payments, exactly as in the [simpler count](family.md). The final price is at least one. For any fixed \(\epsilon>0\), the chance of even one path with total charge at most \(d(\log(343/16)-\epsilon)\) is bounded by \(m(h)e^{-\epsilon d}\), summable over \(d\). Countable intersections give the claimed simultaneous bound, including retrospective choices of line. The estimate by itself permits a positive rate of slower renewal, and does not give an infinite line.
