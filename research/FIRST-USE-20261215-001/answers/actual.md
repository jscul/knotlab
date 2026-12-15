# How often the larger history really uses an extra offer

All probabilities in each race below use the actual named history specified for that race. A common pair in different-sized parts has different prices. The [complete price of reaching the two prepared states](../../KEEP-TRIPLES-20261215-001/answers/proof.md#prices-of-every-preparation-and-all-waits-outside-the-family) includes the original seed, both earlier alternatives and the competing draws, with [two more payments](../../KEEP-TRIPLES-20261215-001/answers/turnover.md#two-ways-of-spending-the-same-two-restored-names) to reach the fresh \(Y,K\) cut. From birth 71 there are 266 family names, including 242 in F's largest part. The initial seed contributes a further 26 older names if counting its entire roster.

## A common exterior with both total parities available

In the [five-loss preparation](../../KEEP-TRIPLES-20261215-001/answers/proof.md#the-two-histories-and-the-common-alternatives), the raw missing-word predicate before imposing its one total contains the following disjoint factors. Each simply requires both letters in its group. Track their weight \(u=\sum_G(|G|-2)\).

| Common exterior groups at the cut after \(K\) | Weight |
| --- | ---: |
| Groups of sizes 3,3,4 remaining from the four-step bootstrap | 4 |
| Fourteen triples from the seven stock expansions | 14 |
| Thirteen fives from the rolling helper, and its final intact six | 43 |
| The remaining triple of \(T\) | 1 |
| Remaining fours of the two spare groups \(P,Q\) | 4 |
| Ordinary six just issued by paying the two free source slot-4 names for \(K\) | 4 |
| **Total** | **70** |

None belongs to \(W,Y\) or to their private preparations. The received triples of sixes with an additional parity restriction are excluded from this inventory. At the earlier \(W,Z=\{z_1,z_2\}\) cut the last row has not yet been issued and \(u=66\).

Here is the needed threshold version of the [ordinary-group bound](../../ONE-HIDDEN-SUM-20261214-001/general/group.md#a-bound-at-large-counts). Track groups of size three through six as long as the stopped history requires them. A service away from them preserves them. A cross touching them shortens one or two groups and issues one new independent mixed six. The two orientations require the shortened groups to mix. For a single touched group, both values of the other payer must work at fixed remaining exterior once the common total is removed, so this raw test imposes no condition on the new issue's parity. Discard opposed remnants of size two. The weight gains at least two per such cross. Discard the touched group at an internal double, losing at most four. Until a stopping payment, only the exterior services touch these groups. Including the last payment or stopping earlier does not weaken the exit upper bound.

All \(g\) tracked names share a part of size \(s\ge g\ge3u/2\). Each pair of distinct tracked groups admits a simultaneous flip at a common total, and a pair in one can interchange opposite letters. At a touch, the number of internal doubles is at most \(5g/2\), and the number of incident unordered pairs is at least \(g(s-1)/2\). Until \(u<v\), the chance of a double conditional on a present-menu touch is at most \(q=5/(3v/2-1)\). For \(b=(2q)^{-1/4}\) the conditional multiplier on \(b^{-u}\) is at most \(b^{-2}+qb^4=\sqrt{2q}+1/2\le1\) at every threshold used below. Applying this at each ordinary birth, with all untouched cases retaining their weight and the process stopped as appropriate, gives
\[
       \Pr\{u<v\text{ before the specified stop}\}
          \ \le\ \epsilon(u_0,v)
          =\left(\frac{10}{3v/2-1}\right)^{(u_0-v)/4}.
\]
It suffices to stop at each finite horizon before taking its limit. Whenever even one such exterior group remains, both effective exterior totals are available at a viable cut by choosing either mixed parity on that group. This remains true before any specified private-family touch even if many unrelated groups have separated.

## Actual price from F with two fresh sixes

Let G forbid \(w=1\), and use a second reference H forbidding \(y=1\) instead. F is symmetric under exchanging the sixes. H is exactly the renaming of G by this exchange. The two rejection probabilities on an **actual unrestricted F draw** are the same, say \(p\). The F/G matching remains the original fixed one. H is used only for the symmetry calculation. Let \(B\) mean both reference replays eventually refuse a payment, and \(D\) mean neither does. Then \(2p=1+\Pr(B)-\Pr(D)\).

Until the first refusal by either reference, services on the two private families and the exterior are disjoint. G still being feasible implies a viable even \(W\) history, and H still being feasible implies a viable even \(Y\) history. Each admits also its odd section by the [six-input argument](proof.md#g-drawing). As long as a tracked exterior group remains, F can thus realize both \(10\) and \(01\). It differs from both reference tables. By the [rate-two F bound](proof.md#f-drawing), the probability of staying different and never refusing indefinitely is zero. Therefore \(\Pr(D)\le\epsilon(70,35)\). The first service of the initial F part of size 242 can be one of the 36 pairs between \(W\) and \(Y\), refused in both G and H. Arbitrary earlier work in the other parts has no effect. This service occurs almost surely, and \(\Pr(B)\ge72/(242\cdot241)\). Hence
\[
           p\ge\frac{1+72/(242\cdot241)-(20/103)^{35/4}}2.       \tag{1}
\]

For an upper bound, stop at the first touch of either \(W\) or \(Y\), or at an earlier stock exit below \(v=59\). Until this stop the twelve intact names share an F part with the tracked stock, of size \(s\ge12+3v/2\). This follows directly by using a mixed exterior group to support an exchange with either six while the other is even. No exterior purchase before this touch can already have invalidated either reference while stock persists. Both private sixes can still realize the respective actual \(w+y\) values required by any viable exterior.

Of \(12s-78\) offered pairs incident to the twelve names, \(36\) are crosses of the two sixes and \(30\) are internal doubles. Each remaining first touch crosses exactly one six with the true exterior. For a \(W\)-exterior cross G refuses. In the two backward orientations \(w\) flips while \(y\) is fixed, so \(y=0\) is necessary in every surviving F word. The complete new F table equals H, which can never subsequently refuse. A \(Y\)-exterior cross reverses the roles. This prices an actual F birth at the current menu through arbitrary earlier waits. Consequently
\[
 \Pr(B)\le\epsilon(70,59)+
     \frac{66}{12(12+3\cdot59/2)-78},
 \qquad
 p\le \frac{1+\epsilon(70,59)+66/1128}{2}.                        \tag{2}
\]
In (1) the lower bound exceeds \(0.500616\); in (2) the upper bound is less than \(0.530540\). The [integer arithmetic check](prices.py) verifies these strict bounds by fourth powers. Under actual F the other outcome is coalescence without ever taking a G-forbidden payment. Expecting one of the two outcomes almost surely is weaker than proving these probabilities.

The [independent physical replay](../audit/paired.json) checks all 71 preparatory prices from the seed and identifies the 70 stock units. At global rank 71 F has 36 new \(W,Y\) pairs and 1,380 new \(W\)-older pairs relative to G. The latter count excludes \(Y\). The global first-draw masses are respectively \(18/17593\) and \(690/17593\). The \(1,380\) erasing \(Y\)-older pairs instead have F mass \(690/17593\) and G mass \(138/3431\), illustrating directly why the two free drawings require separate prices.

## Earlier cut with the two restored names

At the initial balanced redemption before \(Y,K\), F allows \(w=0\) or \(z_1\ne z_2\) and G requires \(w=0\), at a common exterior argument \(w+z_1+z_2\). At this cut the names are matched by the old [one-name correspondence](../../KEEP-TRIPLES-20261215-001/answers/proof.md#matched-menus-before-the-same-redemption); it is never changed after seeing a birth. Along a common history before either restored name is used, the same formula holds with the effective current \(w\) and updated exterior. A first restored-name cross using an outsider other than \(W\)'s descendants erases all \(w=1\) words by its two orientations. A cross with \(W\)'s descendants is refused in G. Coupling \(z_1,z_2\) for a mixed six \(Y\) gives the two fresh-group form and its earlier clock bounds, now starting at the actual reached cut.

On G, while F is strictly larger the part of \(Z\) has at least four names. The two restored names can always flip together, since at \(w=0\) only their sum matters. If they were alone as a two-name part, the physical sign requires their sum to be one. Briefly, in the [reduced physical equations](../../TWO-COUNTS-20261212-001/reduced/proof.md#why-the-descriptions-cover-every-age) every restrictive site remaining after fixed bits are removed has at least three places, with at least two exposed names on a nontrivial attached branch. An isolated pair thus consists of ordinary equations only. With \(b\) blocks, \(t\) two-place odd knots and no restrictive attachment, summing their parities cancels all internal bits. The block degrees sum to \(b+t-1\), giving target \(t+(b+t-1)-b=1\) modulo two. Hence the G exterior would allow only \(z_1+z_2=1\). An extra F word requires \(w=1,z_1+z_2=1\), which would give that exterior argument zero. Such a word is impossible. Complete parts have even size, so an attached pair's part has size \(s\ge4\). The rate of **any** \(Z\) touch is \(4-2/(s-1)\ge10/3\) there.

On G, follow unrestricted growth to the first \(Z\) touch, stock exit below 50 or equality. Before stock exit the two restored names and at least \(3\cdot50/2\) exterior tracked names share a G part. Only one of the \(2s-3\) incident pairs pays \(Z\) together. Thus the probability even to carry the distinction into the \(W,Y\) comparison is at most
\[
                  \frac1{151}+(5/37)^4<0.006956.                  \tag{3}
\]
The mean auxiliary time to equality on G is at most \(3/10+(5/2)(1/151+(5/37)^4)<0.318\), by conditioning on the outcome of the first phase. Without a stock estimate its tail is bounded by that of one exponential of rate \(10/3\) followed by five exponentials of rate two. The analogous rank statement follows from the per-draw hazards divided by the entire roster. A coalescence in the first phase needs none of the later events.

In the actual F drawing stop first at a touch of \(W\cup Z\) or a stock exit below 50. With the stock present the eight names are all in an F part of size \(s\ge83\). There are \(8s-36\) pairs incident to these eight. Of these \(6(s-8)+12\) use a \(W\) name with an outsider and immediately refuse G. Another \(2(s-8)\) spend a restored name with the true exterior and coalesce the complete tables. The remaining 16 are internal \(W\) doubles or the paired redemption of \(Z\). Before this touch the two sections at viable exterior totals persist and no other G refusal is possible. Combining the instantaneous ratios with the bound \(\epsilon(66,50)=(5/37)^4\) gives
\[
 \frac34-\frac9{628}-(5/37)^4
 \ \le\ p_{\rm earlier} \ \le\
 \frac34+\frac7{628}+(5/37)^4 .
\]
These give \(0.73533<p_{\rm earlier}<0.76149\). The [F time-or-refusal bound](proof.md#f-drawing) still applies throughout, since common G continuations keep \(W\)'s family separate before and after the paired payment. The distinguishing and erasing rates use F's own parts and all of its draws. They give different numerical probabilities from transporting a G draw to F.
