# A first return and subsequent direct paths

With the original issue fully spent before each return, the probability of **any** direct copy of the same fourteen-name loss through either daughter is below \(0.55\). This is an existence probability. A separate count permits every copy through the pair and one prospectively chosen opportunity through the sixteen, and gives a mean below one. [Path statement](../pair/paths.md) · [Original-double necessity](main.md)

## A stopping time in the sixteen

Fix one spare. Write \(\tau\) for the first time all original \(C\) members have paid and \(s\) for a deterministic threshold. If the necessary odd section survives at any full-spending time after \(s\), it survives through \(\sigma=\max(s,\tau)\). Up to \(\sigma\), the density of a live path under the original sixteen clock divided by that under the reduced clock is \(e^{-r\sigma}\), \(r=10/3\). Each live transition retains its original rate, with \(r\) subtracted only from the killed rate. This identity includes a hold from the last draw to \(s\) when needed, or the density of the last \(C\)-spending draw when that is later. Restrict first to a finite rank at the stopping time and then take the increasing union. This yields the upper \(e^{-rs}\) times the reduced-clock chance of ever completing the spending alive.

In the tilted calculation, grant success also on the third private \(L\) service or at rank 64, whichever comes first. I reran the [independent unordered-pair recurrence](first.py), testing every even host size. The only change was to return unit credit immediately for zero remaining original \(C\), and use unit credit on survival at rank 64. The initial answer was \(1011213074/10^{10}\), in 3.18 seconds and 14,456 KiB under a 2 GiB cap. This calculation gives an upper probability on first entry under the changed clock. It cannot be substituted for the original probability of ever seeing the two conditions at a time chosen in hindsight. The original bound has the separate \(e^{-rs}\) factor. [Clock and occupancy](pool.md)

## A sharper threshold for the exact fourteen-name kind

The independent pair must pay at rate two, then its reborn six has successive whole-family rates \(6,10,14,18,22\) through five services. The first three give the Laplace factor, including redemption,
\[
             W=\prod_{v\in\{2,6,10,14\}}\frac{v}{v+r}
               =\frac{243}{1664}.
\]
This gives \(10(0.1011213074)W=0.147671140014\) rounded up for the existence of any restored loss on this descent.

For the named kind, exactly \(p=24/455\) of histories have its pretable and pair on service three. It is impossible on service four. To check the latter, consider every outcome of service three. If it lost no old meeting, its twelve surviving old members still all meet. The six new members have identical roles and meet each other, so either all join the twelve or all are separate. If it was the named cross, the resulting sizes are two and sixteen. If it was the remaining-pair-versus-six cross after two disjoint original doubles, an entire six separates, leaving at most twelve elsewhere. The remaining old-loss class shortens an ordinary triple and leaves an opposite pair and an ordinary sixteen at one total. There is no fourteen in any of these cases. At the second service the other two possible fourteen-name pretables have mandatory mixed rosters of sizes at most four, excluding equality with the named kind. [All three opening classes](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws)

On a third-service miss the earliest possible time is therefore redemption plus the fifth service of the six family. On a third-service hit still grant eligibility immediately, regardless of which rival can support it. This choice depends only on the first three pair choices, independently of all holding times and the entire sixteen history. The upper for the pair route improves to
\[
  10(0.1011213074)W
  \left[p+(1-p)\frac{18}{18+r}\frac{22}{22+r}\right]
  =10(0.1011213074)W\frac{6357}{8512}<0.110285 .
\]
Adding the \(0.43956258\) upper chance of the necessary original double in the sixteen gives \(0.549847524\) rounded up. The union estimate grants both events in full. No independence of the two ways of returning is assumed. An observer committing to each next qualifying copy at its actual birth has probability at most \(0.55^k\) of making \(k\) successive commitments. Earlier unsuccessful opportunities can be passed over. After a commitment, the choice of that birth must be measurable before any of its future work.

## The weighted estimate and the one selected opportunity

With weight \(z=1/2500000\) per sixteen return and one per pair return, the conditional mean sum of child weights is at most \(m=0.821+25920z=103921/125000\). The term \(25920=120(14+4)(14-2)\) already allows all direct effects through either daughter, unrestricted by spending. Index each path by its increasing actual ranks. Its existence and weight are known at its endpoint, so conditional expectation and summation give an expected total path weight at depth \(k\) at most \(m^k\). Every path with at most \(k/80\) sixteen links contributes at least \(z^{k/80}\). The resulting probability upper is summable because \(2500000m^{80}=0.9580856633\) rounded up. Thus almost surely every sufficiently long qualifying path from the observed source takes more than \(k/80\) sixteen links. The count includes overlaps, arbitrarily long delays and a choice of a final path made in hindsight. It applies only while the source and target at each step have the specified kind and turnover rule. [General all-direct estimate](../../PRICE-THE-SIX-20261215-001/price/tail.md)

For one selected opportunity on the sixteen, condition on the observation that chooses its exact whole fourteen before either name in its next payment has been revealed. Its future local pair is uniform among 91 possibilities despite all outside waiting. Only 36 have the named postpayment kind. Reaching any such selection first requires the original double. The conditional mean through the two daughters combined is consequently at most
\[
       0.8209890339+0.43956258\,\frac{36}{91}
                   <0.994882 .
\]
The bound covers a fixed policy using the whole observed history, at most one nominated fourteen on that side **per source**, and zero or more genuine pair-side copies. It also covers an unconditional subevent on which there was only one observable prepayment opportunity, by charging its first one. Eligibility defined using the outcome, trying a different fourteen after a miss, or merely knowing that only one of many attempts actually succeeded would require additional charges. All admitted path choices after these prospective nominations can still be made in hindsight. Iterating the first moment bounds the probability of an infinite path for each such policy. If a rule can nominate several opportunities predictably, the same arithmetic gives a mean below one whenever their uniformly bounded expected number per source is at most \(0.452\).
