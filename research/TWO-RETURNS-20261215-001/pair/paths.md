# How the two parts limit a succession of copies

An observer committing to each next return when it is made cannot keep going forever by direct returns to the same fourteen-name loss \(J\), even with every earlier payment visible. Choosing an entire path with hindsight is stronger. For that test we prove a necessary fraction of links through the sixteen, and an exclusion when the first internal payments are followed only by a specified return procedure.

A return here is the [complete kind under one renaming](../plan/main.md), with all six outputs of the source already paid. Every later direct child counts regardless of delay and intervening effects.

## The chance of any direct copy

At any fixed time \(s\) the probability a **particular** spare can still support the odd redemption **at some time \(u\ge s\) with the issue spent by \(u\)** is at most
\[
                        0.1011213074\, e^{-rs},\qquad r=10/3.
\]
Use the [reduced clock](pool.md) on the sixteen. If \(\tau\) is the first time all six \(C\)'s have paid, survival is necessary to \(\max(s,\tau)\), since lost viability cannot return. The likelihood of such a finite path relative to the reduced clock is \(\exp(-r\max(s,\tau))\), including any final wait to \(s\). One may first integrate over paths with at most a fixed number of events through this stop, then increase that number. This likelihood is at most \(\exp(-rs)\). Under the reduced clock relax the event to reaching the **first** complete spending alive, granting success also if the third private \(L\) payment or rank 64 comes first. Use exactly the previous backwards calculation with those three terminal conditions. [Integer arithmetic](pool.py) gives \(1011213074/10^{10}\) at the start. The twelve-rank pilot and 64-rank calculation cover the same transitions as before. Adding the extra terminal test at 64 took the total to 2.52 seconds at 13,172 KiB under the same cap.

The pair family must redeem the pair and pay at least three more times before any old meeting is lost. The time \(s\) of its third such payment is independent of the sixteen, with successive wait rates \(2,6,10,14\). Consequently even allowing any kind of loss through that route the probability of at least one direct effect is at most
\[
 10(0.1011213074)\prod_{k\in\{2,6,10,14\}} \frac{k}{k+r}
 < 0.148 .
\]
Through the sixteen, [the original double](../main/old.md) is necessary for the specified kind. Its occurrence has probability at most \(0.43956258\) by the [retirement calculation](../finite/retire.md). This gives a probability below \(0.588\) for **any** direct copy across both parts. We need no independence between these two routes. For any observer who takes a qualifying return at its birth without using later draws, the conditional probability bound restarts. The chance of taking \(k\) successive such steps is at most \(0.588^k\). This includes selecting a later one after passing over earlier opportunities, provided the decision to take it is made at its birth.

## A necessary fraction under hindsight

No observer need be chosen for the next conclusion. For a direct copy reached through the sixteen give it weight \(z=1/2500000\); through the pair give it weight one. The [pair count](proof.md) is at most \(0.821\). The [general all-size price](../../PRICE-THE-SIX-20261215-001/price/tail.md) gives an upper bound \(120(14+4)(14-2)=25920\) even for **all** effects of one such source through the larger part. Hence the expected sum of products of weights over paths of length \(k\) starting at \(J\) is at most
\[
                         (0.821+25920z)^k .
\]
To see this, enumerate actual paths to each rank and condition at their last payment. Whether each finite path exists depends only on the history so far. Its ending part and pair are specified up to bijection and its descendants restart the same drawing. Sum the inequality over all previously reached paths, using nonnegative sums. This overcounts coincident endpoints and makes no independence assumption on the paths.

If even one of these paths uses the sixteen at most \(k/80\) times, the sum is at least \(z^{k/80}\). Its probability is summable in \(k\), since
\[
                (821/1000+25920/2500000)^{80}\,2500000<0.96 .
\]
Thus almost surely every sufficiently long such path takes more than one link in eighty through the sixteen. This applies even to paths selected using their whole futures. It does not cover a chain that changes to another kind of cause. A [five-payment example](../checks/main.md#a-fully-spent-control-at-another-target-kind) does so without using the necessary double.

## Allowing both parts with one opportunity in the sixteen

Allow every direct copy through the released pair, even multiple copies and with all hindsight. On the other side allow **one** selected opportunity for this source. After a required original double, identify a part with the full prepayment relation of \(J\) before revealing its next pair. This can be the first such part or can be chosen by any fixed rule using only observations up to selection. Retain its next service if it gives the specified kind and the required link. The decision to examine this part may depend on all other growth so far. The bound also covers a family having at most one possible such prepayment opportunity.

Whatever the waiting outside, among its 91 pairs at that first service 36 are crosses of the two full sixes. The sixes and the pair are intrinsic, for instance by the exchange classes in this relation. No other role gives the required postpayment sizes. Grant all 36 without requiring a comparison or spending check. By conditional expectation the combined expected number of direct copies is at most
\[
 0.8209890339 + 0.43956258(36/91)=0.99488192269\ldots<1 .
\]
This calculation needs the [unrounded estimate](../checks/pool.md). Thus a path cannot survive forever under these terms, **even if the choice among all retained links is made retrospectively**. The first-moment induction in the preceding section applies to each fixed nonanticipating selection policy. It does not allow trying another candidate after a failure, or choosing this candidate by its outcome. A union over selection policies after seeing the future would change the event.

More generally it suffices to show that the expected number of prospectively identifiable opportunities through the sixteen, including every retry and every relevant daughter, is at most \(0.452\) per source. Indeed \(0.8209890339+0.452(36/91)<1\). This gives a numerical target for the unresolved price. Counting all later visits to the fourteen in unrelated descendants would include histories on which all earlier changes have expired.

## Allowing repeated divisions instead

For another restricted test, keep every direct link through the pair. On the sixteen admit the [repeated divisions](../main/price.md) starting at either first original double. Use the liberal version that registers all three still-untouched issues together on seeing the third disjoint internal double. Even giving away further filtering work, the combined mean is at most
\[
              0.8209890339+0.65157682(8/151)<0.856.
\]
This too dies out by the conditional first-moment argument. It includes a way to produce arbitrarily many distinct copies in a chosen history. One may even switch between this rule and the one-opportunity rule from source to source if which to use is decided on reaching that source, since both upper bounds are strictly below one. Taking their union in retrospect at a single source would require another argument.

[Including all third choices](../main/price.md) after the first two private disjoint doubles also gives extinction. The same count is now at most
\[
       0.8209890339+2(0.65157682)(24/313)<0.921 .
\]
This larger class, too, can be chosen at the source. Also, the [service-four exclusion](../checks/paths.md#a-sharper-threshold-for-the-exact-fourteen-name-kind) improves the probability bound for any one direct return, using **all** routes, from 0.588 to less than 0.55.
