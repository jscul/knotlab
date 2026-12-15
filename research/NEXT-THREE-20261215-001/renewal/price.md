# After an initial gain in the prepared fourteens

**Claim.** In the [prepared family](../../PAY-THE-FAMILY-20261215-001/costs/forks.md#an-actual-opening-exceeding-one-in-two-whole-family-services) with \(m\ge1\) fourteen-name parts and 22 other names, the expected number in generation two of the following generous test is less than \(13/25\), uniformly in \(m\). Its limit is \(131966784/813195383=0.16228\ldots\). The question is whether **enough preparations are renewed**, even if every real loss counts as a cause.

From each loss take every first loss of a meeting of old survivors on each descent within the next three payments in its whole family. Repeat from each such first loss using its **own** next three. Keep all competitors. The [insertion proof](../audit/insert.md) shows why every endless causal line with these waits would have an endless line in this larger test. This changes the generation numbers when a real cause skips an intervening loss. The number below therefore need not bound the count at exactly two unmodified causal links.

## The price at the next loss

Every name is eligible. The first draw is uniform over names, the second uniform over partners. Hence within a given part every pair has the same chance. From a fresh fourteen, [the full replay](../replay/check.md) gives 36 losses leaving a pair and sixteen (J), 24 leaving six and twelve (P), and 31 payments without an old loss leaving one part of 18. The expected first-loss counts after J and P respectively are
\[
 q_J=\frac{320}{429}\frac{1621}{13110}=\frac{51872}{562419},
 \qquad q_P=\frac{35}{429}\frac{128}{455}
 +\frac{160}{429}\frac{491}{4180}=\frac{77816}{1165593}.
\]
A separate pair cannot score, and the other three kinds cannot score in fewer than three local services. Their chance of receiving all three is \(s(s+4)(s+8)/(18\cdot22\cdot26)\) for a part beginning at size \(s\). The factors with denominator 429 give those chances. Set \(a=(36q_J+24q_P)/91\).

## All m, with the costs of repeated and other draws

Let \(V=14m+22,\ D=V(V+4)(V+8)\). The service labels of the **initial** parts have a simple drawing. Each service adds four to the chosen family's size, irrespective of its internal payment. Thus the order of those labels is independent of each local payment tape. A particular fourteen is served at least once with probability
\[
 p=1-(V-14)(V-10)(V-6)/D.
\]
Its contribution from first-service losses to generation two is exactly \(pa\). Price the next generation at the moment the loss occurs. In particular do not require a fresh child to stay unused through the end of its parent's three payments.

For a delayed loss here the first service must be one of the other 31 and there must be at least two services. On this event there is at most one first loss in that family. After the first payment there is one part. Three total payments allow no further loss after the second if the second already scored. The chance of two or more services is \(14\cdot18(3V-20)/D\), by expanding the three orderings with exactly two and the one with three. Each first loss can in turn earn at most three arbitrary payments. The separate six and sixteen in the other 22 have exactly the same three-service prices as above, now with denominator \(D\). Thus the mean \(M\) satisfies
\[
 mpa\le M\le mpa+\frac{3}{D}\left[
 m\frac{31}{91}\,14\cdot18(3V-20)
 +840\frac{128}{455}+7680\frac{1621}{13110}\right]=U.
\]

For an arithmetic check put \(F(m)=D(13/25-U)\). This is cubic. At 1 and 2 the values exceed 4226 and 826. At 3 the value and its first three forward differences exceed 1054, 9745, 15406 and 5889 respectively by substitution. Expanding in the four binomial coefficients of \(m-3\) gives strict positivity for every remaining integer. Finally \(mp\to3\) and the excess tends to zero. This proves the claim. The bound is local to these preparations. [Preparing several stages together](simultaneous.md) changes the conclusion entirely.
