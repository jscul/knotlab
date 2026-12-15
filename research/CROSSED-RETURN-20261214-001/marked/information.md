# How much information is there on a free observation?

An unbounded collection of [predictive roles](roles.md) might all occur and yet seldom require a large amount of information in a draw from the stated weighting. Here is the distinction in bits. We consider **only the additional information in which six is marked**, with the entire unmarked local relation given. We do not bound the cost of describing that relation or the earlier history.

At generation \(d\) of the [passive observation](passive.md), write \(X\) for the marked local state up to renaming, \(A\) for its unmarked state and \(S\) for the size of this part. Use the actual probability law starting with the first issue from the seed. No prior over constructed examples is supplied. Write \(R\) for the conditional probability of the actual role \(X\) given \(A\). Information in that role is \(J=-\log_2 R\). Its mean is the conditional entropy \(H(X\mid A)\).

* The mean is bounded uniformly in \(d\). In fact \(J\) has a uniform exponentially decaying tail.
* From generation four onward it is bounded **away from zero**. Even the information the role gives about one binary observation of the next free service of this part has a positive uniform lower bound.
* Both conclusions hold at stationarity. This does not give a fixed upper bound on the number of possible roles at a specially selected unmarked state. It does not say how much of an earlier role survives. The local future loses dependence on the starting role.

## Upper bound

Let \(s\) be the current marked part size and \(S'\) its analogue after two retirements. Run the rate-one clocks of the [occurrence proof](occurrence.md) and let \(F(t)\) be the total size of the entire current family after auxiliary time \(t\), including every separated part. Each of its births adds four at total rate \(F\). Hence \(\mathbb E F(t)\le s e^{4t}\), first stopping at a finite count and integrating the mean rate bound, then increasing that count. For the duration \(\tau\) of two retirements the union bound from that same proof gives \(\Pr(\tau>t)\le12e^{-t}\). These estimates hold at every observed start.

Put \(Y=\log(F(\tau)/s)\), using a natural log here. At any \(y>0\) compare with the deterministic time \(y/8\). Monotonicity, the duration bound and the mean bound give
\[
 \Pr(Y>y)\le 12 e^{-y/8}+e^{-y/2}.
\]
Therefore for \(0<p<1/8\),
\[
 \mathbb E(e^{pY}-1)\le p\left(\frac{12}{1/8-p}+\frac{1}{1/2-p}\right)=b(p).
\]
With probability at least \(\delta=32/765765\) the new state is the same independent even six. On the rest use \(S'\le F(\tau)\). Dropping the nonnegative excess \(e^{pY}-1\) on the return event from the upper bound on the complement gives
\[
 \mathbb E[(S')^p\mid\text{current history}]
 \le 6^p+(1-\delta+b(p))s^p .
\]
Take for instance \(p=\delta/300\). Then \(b(p)<\delta\), so iteration bounds \(\mathbb E S^p\) uniformly. Generation zero is fixed, and the one-retirement duration bound also gives finite initial moment on odd generations. The stationary distribution is the total variation limit. Apply the same bound first to truncated moments to pass to that limit.

There are at most \(\lfloor s/6\rfloor\) roles at any unmarked part of size \(s\). For \(s=6\) this is immediate. Otherwise the mark must admit odd parity at some exterior. A single supported parity would make its six a separate factor. At that exterior, for any specified outside slot in the same part, choose the six letters with five equal to its letter and just one different. This is a permitted missing word because every mixed odd filling works. Exchanging that exception with the outside slot makes the six constant and destroys the missing word. Thus every slot of the mark can be exchanged with each other one but with no outside slot. This property is visible in the complete unmarked relation. Two candidate sixes are disjoint or identical, even before quotienting by further symmetries.

For \(a=p\), summing the conditional weights \(r_i\) of those roles gives
\[
 \mathbb E[2^{aJ}\mid A]=\sum_i r_i^{1-a}
 \le \lfloor s/6\rfloor^{a}\le s^p .
\]
The first inequality follows by concavity. The mean of this exponential is bounded, which proves the claim. The loose numerical constant supplies no practical estimate of the number of bits.

## A nonzero amount actually predicts a consequence

For the next service of the marked part let \(Z=1\) if a marked name pays with an older one and fewer than half the surviving old names can meet the new six. Count all other draws as zero. This is an observation of what the new issue can do with survivors. At the [common 180-name part](../profiles/roles.md) the four conditional probabilities of \(Z=1\) are \(24,32,40,48\) divided by \(2685\). All have the same chance of service with an older name. The numerator differences therefore measure changed consequences, not differing opportunities to pay.

At each generation \(d\ge4\), each of those four marked roles has **unconditional** mass at least the same \(b_4>0\) of the [four-generation comparison](occurrence.md), by conditioning at \(d-4\). This also holds starting in the stationary law. In the common unmarked state let \(q=\Pr(Z=1\mid A)\), averaging over **all** its possible roles. If \(x\) is the probability given a particular role, its contribution to conditional mutual information is its unconditional mass times
\[
 D_2(x\Vert q)=x\log_2(x/q)+(1-x)\log_2((1-x)/(1-q)).
\]
This quantity is at least \(2(x-q)^2/\log 2\), where \(\log 2\) denotes the natural log. Indeed the value and first derivative at \(q\) vanish and the second derivative in \(x\) is \(1/[x(1-x)\log 2]\). Taking only the two extreme roles, the two squared deviations sum to at least half their squared difference. Hence
\[
 0<\frac{b_4}{\log 2}\left(\frac{24}{2685}\right)^2
 \le I(X;Z\mid A)\le H(X\mid A).
\]
The elementary entropy identities here just expand the finite conditional sums given \(A\) and subtract the nonnegative entropy remaining after observing \(Z\). The lower bound is deliberately conservative. It proves a difference in the actual law of a free draw. The information in this one binary observation can be at most one bit. Multiple predictive states alone would not imply that one observation reveals the state.
