# Two genuine exchanges distinguish the matched openings

A qualitative test on four names distinguishes the earlier 483-payment openings under their published matching. Choose a name \(a\) in the left loose pair, a name \(x\) in the first mixed triple, and both names \(u,v\) of one loose pair at the large requirement. Exchange \(p=(a,u)\) and \(q=(x,v)\). Each pair must initially have unequal letters.

| Test on one missing word | \(a,x\) at the same one-zero requirement | \(a,x\) at different requirements |
| --- | --- | --- |
| Both exchanges can work separately | Yes | Yes |
| Both can work separately and their joint change can work | No | Yes |
| Both can work separately and their joint change can fail | Yes | No |

All three answers also hold for the two double flips without the unequal-letter requirement. Each individual exchange can succeed and can lose in both openings. The witness uses only disjoint transpositions and needs no count, probability or comparison of magnitudes. The names in these receipts locate the probes in the earlier construction. [Previous openings, map and order](../../ORDER-EXCHANGE-20261215-001/comparison.md) · [Independent check of the reached missing functions](../../ORDER-EXCHANGE-20261215-001/audit/trade.md)

| Payments | \((a,x,u,v)\), same requirement | \((a,x,u,v)\), different requirements |
| ---: | --- | --- |
| 483 | \((19,2562,86,92)\) | \((19,2628,86,92)\) |
| 506 | \((19,2700,86,92)\) | \((19,2766,86,92)\) |

## Why the joint test changes

Each small requirement permits exactly one zero among its two outward bits and its bit at the shared parity equation. In the first opening the two outward bits at the left are the parities of the loose pair containing \(a\) and the four mixed triples containing \(x\). Either exchange separately toggles one of these bits and the bit at the shared equation. To permit both individual changes, the unique zero must already be at that shared bit. Then either change moves the zero to its own outward bit. Doing both places zeros on both outward bits, which is impossible.

In the second opening the two exchanges visit different small requirements. At each small requirement the joint change agrees with the one individual change there. At the large requirement the two names \(u,v\) belong to the same loose pair, so their joint flip restores both its parity and the large requirement's shared bit. At the common even-parity equation the two small bits toggle together. Every other local condition in the joint trial is therefore either unchanged or equal to the one already tested at that condition. Whenever both individual changes work from a common base, their joint change works.

For an explicit common base put zero at the central bit of all three requirements and set every outward bit to one. Give the \(a\) loose pair \(10\), and each large-site loose pair \(01\), reading \(u,v\) in that order. Give \(x\)'s triple \(001\), with \(x\) first, and each other triple \(011\). Give the first mixed five \(10000\) and the other three \(11000\). On the right terminal, take the parities of the nine sixes in rows \(000,100,100\), using \(110000\) for parity zero and \(100000\) for parity one. The terminal's outgoing bit is one. Fill every separate factor with any of its missing words, using the same fillings in all four trials. Then \(a=1,x=0,u=0,v=1\). Both exchanges trade unequal letters and keep the affected groups mixed. Each single exchange works. The joint outcome is as in the table. [Terminal bit convention and spectator factors](../../ORDER-EXCHANGE-20261215-001/arms/proof.md)

## How the same attachment changes a measured magnitude

Consider the exchange of \(a,x\) themselves. Let \(s=2/3\) be the free fraction of settings where \(x\) can flip and its triple still mixes. An untouched triple makes that same fraction apply at either value of the four triples' total parity. Let \(L\) count the large site's loose pairs and \(r=128761/79440\) be the right terminal's free count at outward zero divided by that at one. The loose left pair and each traded arm contribute equal numbers at their two parity values.

The two small central bits \((c_l,c_r)\) determine the large central bit \(c_l+c_r\). Up to the same positive factor, the weights for \((0,0),(1,0),(0,1),(1,1)\) are \(1,2L,(1+r)L,2(1+r)\). The large site has \(L\) choices for its outward zero if its central bit is one, and a single all-ones outward setting otherwise. Let \(W=3+2r+L(3+r)\) be the sum. With \(a,x\) at the same site their two outward bits can flip together exactly when its central bit is one. Its zero then moves between them. Thus the probability that the double flip retains a uniformly chosen missing word is

\[
 h_{\rm same}=\frac{2s(L+1+r)}{W}.
\]

With \(a,x\) apart, the other outward bit at each of their sites must be one. If that other bit is already zero, flipping the marked bit would create two outward zeros. For each setting of the central bits, the two marked parities are now uniquely determined. The untouched right terminal contributes its one mass. The high site contributes one for equal central bits or \(L\) for unequal bits. This gives \(h_{\rm apart}=2s(1+L)/W\). On the slice where the right terminal is one, both openings have the same total success weight. Where it is zero, the shared site still permits its zero to move between the \(a,x\) arms. In the other opening that same right-terminal zero forbids the \(x\) flip. Its contribution is the entire difference \(2sr/W\).

Complementing the loose pair containing \(a\) changes equality with \(x\), preserving every local condition before and after the double flip. Exactly half the missing words have unequal \(a,x\), and half the double-flip successes have unequal \(a,x\). The exchange loss is \((1-h)/2\). At 483 these fractions give \(429589/1237494\) and \(2806571/7837462\), respectively. The earlier anonymous two-payment prediction also differs. Its exact prices use the original uniform first name, uniform eligible partner and all competing pairs. This marked joint-witness test distinguishes the displayed attachment without repricing that anonymous event. [Earlier marked and anonymous prices](../../ORDER-EXCHANGE-20261215-001/comparison.md#one-anonymous-observation)

**Held-out check.** Before probing the 506-payment pair we predicted the same answers on its corresponding roles. Adding one loose pair at the large requirement leaves the witness legal by setting that extra pair to outward one. No new setting can evade the local proof about all common bases. The direct missing functions delivered the predicted table for both operations and both histories. [Prior prediction](prediction.md) · [483 checks](check-483.json) · [506 checks](check-506.json)

**Scope.** This disproves the adequacy of the old count-and-order reading for this qualitative query under its specified matching. The displayed pair of exchanges has the same answer to common *separate* success on both openings. The stronger joint and interference bits do distinguish it. This check alone establishes neither a general inverse from qualitative bits nor failure of every alternative relabelling for the new observations.

**Verification.** The local proof above and the calculation use different descriptions. The calculator reuses the previous literal join-and-hide routine, which checks agreement with its two-completion update and verifies the independent factors before removing them. The new query restricts the resulting function at all 16 assignments of \((a,x,u,v)\). Intersect the four cofactor functions, or the first three with the complement of the fourth, on **the same** surviving variables. Test both with and without the unequal-letter restrictions. A separate check substitutes the explicit full active word above, and the numerical effect of \(a,x\) is counted directly. A 40-payment pilot including both queries took 0.052 seconds under a 768 MiB cap. The earlier roughly one-second replays per 483-payment history supported a seconds-scale budget for the four full replays. [Code](check.py)

~~~sh
prlimit --as=805306368 python3 -B research/COMMON-SETTING-20261215-001/trade/check.py 20 | cmp - research/COMMON-SETTING-20261215-001/trade/check-483.json
prlimit --as=805306368 python3 -B research/COMMON-SETTING-20261215-001/trade/check.py 21 | cmp - research/COMMON-SETTING-20261215-001/trade/check-506.json
~~~
