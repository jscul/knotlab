# A bound on the long waits and on many direct losses

Let \(I\) contain each rank in the entire family of \(J\), counting both the sixteen and the released pair, at which the pair family supplies a direct effect of \(J\). A different earlier loss may intervene. Count each payment at most once. There is no bound on rank or size. Here one can even drop the requirement to spend all of \(C\). For every \(0\le q<2/5+1/8000\),
\[
               \mathbb E\sum_{i\in I} i^q <\infty,\qquad
               \mathbb E |I|^{1+q}<\infty .
\]
Only the [price below one](proof.md) needs the full-spending restriction. These other bounds do not transfer across a change of cause.

To verify this, use \(d=3999/2000,\ \gamma=4q\) and \(\theta=d+\gamma<18/5\). The [duration calculation](../checks/clock.md#only-one-visit-to-the-four-name-part) gives each of the ten spares a lifetime with exponential moment at \(\theta\) at most
\[
       M_\theta=\left(\frac{18/5}{18/5-\theta}\right)^2
                       \frac4{4-\theta}.
\]
At fixed auxiliary time \(t\), the chance some comparison can still supply the odd section is at most \(10M_\theta e^{-\theta t}\). Using the same independent-family multiplication as in the [main proof](proof.md), weight each direct effect at elapsed time \(t_i\) by \(e^{\gamma t_i}\). The remaining discount rate is \(d\), hence the [earlier mixed six bound at that rate](../../PRICE-THE-SIX-20261215-001/price/tail.md) gives
\[
 \mathbb E\sum_{i\in I}e^{\gamma t_i}
 \le 10M_\theta\,(2/(2+d))\,200.
\]
At the \(j\)-th wait, starting at zero, the total family rate is \(18+4j\). The holding times are independent of the sequence of chosen pairs, hence independent of membership in \(I\). At rank \(i\) this weight has expectation
\[
 \prod_{0\le j<i}\frac{18+4j}{18+4j-\gamma}
 \ge \exp\Big(\sum_{0\le j<i}\frac{\gamma}{18+4j}\Big)
 \ge (1+2i/9)^q .
\]
Thus, beyond rank \(n\), the expected number of further such payments is at most \(1001M_\theta(1+2n/9)^{-q}\), a deliberately loose uniform price. The sum of the \(q\)-powers of \(k\) distinct positive ranks is at least \(k^{1+q}/(1+q)\). This proves the count bound without an independence assumption on direct effects.
