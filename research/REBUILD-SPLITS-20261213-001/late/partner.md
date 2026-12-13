# Review of registered partners and wider entries

The conditional prices for both sorts of partner hold under uniform eligible first names and uniform legal partners. The \(3/2\)-moment suffices to include the large monitored excursions at their previous \(O(M^{-1/2})\) price. The following checks also give an exponential tail in the number of accepted causal links for the small returns. [Partner proof](../mix/partner.md) · [Exact computation](../mix/partner.py)

## Averaging before a loss

At a cut fix the followed list, its untouched receipt and the disjoint registered partner lists. Each registered \(H_a(S,U)\) must supply its whole \(a+6\) names in the same complete menu, with the stated guard and only the common total connecting it to the rest. Conditional on a hit with one input in each of two specified disjoint lists, there is one equally weighted pair per choice of their two endpoints. This remains true if the number and types of lists have been chosen from the past. Apply this averaging before checking whether that particular hit passes the literal omission test.

Hitting \(S\) leaves \(H_{a-1}\). Hitting \(U\) forces its five survivors mixed and \(S\) mixed, and either survivor list can be followed. Hence the external charges averaged over \(H_3,H_4\) respectively are

\[
 [3B_8+6(B_3+B_5)]/9,\qquad [4B_9+6(B_4+B_5)]/10.
\]

The ordinary partners cost at most \(\max(B_3,B_4,B_5)\). A mixture of name counts from disjoint whole lists costs at most the maximum of these three bounds. If the followed group is \(H_2\), its own \(U\)-endpoint adds \(B_5\) on \(6/8\) of the external pairs independently of the external endpoint. An internal \(S,U\) hit comprises twelve pairs, pays for one change and can retain just the five. Thus at most three directions continue from a change. One physical loss has one immediate reward on the incoming route, regardless of how many of its directions will later qualify.

The register may be updated before each draw, and the later observer can take any route counted inside it. Uniformity for each past-dependent registration rule gives no simultaneous bound over retrospectively conflicting decompositions. For example, the linear charge of hitting \(S\) in an \(H_3\) is \(54/25\), larger than the average \(541/300\) over the whole nine. Choosing the description after seeing the hit could remove the six lower-price cases in that average. This limitation applies to the observation. The actual growth law uses every eligible pair.

I checked the repeated physical example. If \(U_1\) is used first, the next \(S\)-hit leaves the opposite pair from its mixed triple. Omitting the first hit retains the even mixed choice on \(U\), leaving the two \(S\) survivors free. If the first hit is on \(S\), the next \(U_1\)-hit instead acts on \(H_2\) and separates the same pair. Upon omission the restored \(S\) letter can be held opposite the unwatched survivor. In the repeated construction both determining hits of each completed guard are retained in an earlier-omission test and still force its pair opposite. The previously used \(U\) supplies its second letter only after both determining hits, and the single use of \(B_2\) leaves two other \(B\) letters available to keep \(B_3\)'s tail mixed. The example supplies arbitrarily long finite legal routes. [Named construction](../mix/partner.md#a-repeating-reason-to-count-both-inputs)

## Checking the prices

I separately derived the quiet probability \(1-c/m+c\binom{c-r-6}{2}/[m\binom c2]\) and added the good unordered pairs for each of the five states. With discount six, after multiplying the drift slack by \(c-1\), the slacks at the smallest allowed even \(c\), in state order \(3,4,5,8,9\), are \(48,12/5,4/5,1552/5,1278/5\). Their slopes are \(0,4/5,4/5,6/5,18/5\). The slacks and slopes are also nonnegative for discounts zero and four. The \(3/2\) power uses \(m[1-(1-4/m)^{3/2}]\le6\). Finite-horizon induction and increasing nonnegative sums consequently verify the three envelopes. Using the two endpoint menu sizes in an independent rational evaluation through 256 gave

\[
 \mathbb E\sum_h (m_h-16)/4<0.693111,\qquad
 \mathbb E\sum_h1<0.097260 .
\]

The whole-family rank charge at an observed change \(h\) is \(ak+b\), where \(a=9693/12500,\ b=1293/1000,\ k=(m_h-16)/4\). This counts every eligible directly dependent future loss inside the family and every eligible new part at each such loss. The extra charge for a sixteen still needs an actual direct dependency if a candidate preparatory double predates \(h\). The sixteen's relative row is below \(0.982600\) and the largest row, the outside twelve, is \(441931903/448305000<0.985785\). [Whole-family accounting](unbounded.md#pricing-an-exit-at-any-age)

## The critical moment and the number of causal links

From the two initial fives the \(3/2\) row gives
\[
  \mathbb E\sum_h(m_h-4)^{3/2}\le (8/5)12^{3/2},
  \qquad \mathbb E\sum_h m_h^{3/2}\le512/5 .
\]
At a change of size \(s\) the chance of \(j\) more whole-family services before the new receipt is touched is at most \(((s+6)/(s+6+4j))^{3/2}\). When \(s\le M/2\), integrate this bound above \(j=\lceil(M-s)/4\rceil\). It gives \(O((s+6)^{3/2}/\sqrt M)\) for the expected number of all later nominations made in menus of size at least \(M\), since their total count up to expiry is at most \(s+4K\) after \(K\) safe payments. For \(s>M/2\), the unconditional cost at that cut is \(O(s)\le O(s^{3/2}/\sqrt M)\). Thus summing over every occurrence of \(h\) gives the same \(O(M^{-1/2})\) as before, with no logarithmic factor. Counting \(h\) itself as a large root costs \(O(M^{-3/2})\). This argument uses the truncated first moment of \(K\); a finite \(3/2\)-moment of \(K\) is unnecessary. Large roots retain their previously stated prepayment monitor, bounded registration multiplicity, and fixed bounds on the exceptional lists. [Large excursion interfaces](unbounded.md#large-monitored-entries)

For a count of actual causal links within the small returns, double the linear-age envelope and weight each change by \(t_*=9/8\). The largest summed coefficient \(x\) of all directions continuing on any one physical hit is \(54/25+3/8=507/200\), attained in the upper bound when the tracked \(U\) hits the registered \(S\) of an \(H_3\). Therefore \(2(1+x)\ge t_*(1+2x)\) on every changed row. Quiet rows and ordinary transitions scale linearly. This gives \(\mathbb E\sum_h t_*^{j(h)}(m_h-4)\le18\), where \(j(h)\) counts the successive changes along that route. Each exit price is at most \((m_h-4)/4\). For \(1<t\le t_*\), convexity gives \(t^j-1\le (t-1)(t_*^j-1)/(t_*-1)\). The increment in the tilted exit row therefore tends uniformly to zero as \(t\downarrow1\), including the final linking loss. At some \(t>1\) the expected tilted sum over completed passages still contracts. Summing partial passages by the same envelope gives \(\Pr(\text{some route reaches }j\text{ accepted links})\le C t^{-j}\). This bound counts the intermediate changes and permits arbitrary elapsed service. The large excursion interface counts passages through its monitored portion.

## Wider entries and their first local draw

Let \(E_L\) be an outside part of size \(s=14+4L,\ L\ge1\), with exactly two intact six suppliers, one original pair and \(L\) residual fours from distinct suppliers. First consider the cross between the two intact sixes at the first local service before the outside receipt's deadline. Require that it actually issues the separate pair and the specified \(G_L\) of size \(16+4L\), with its two mixed fives, \(L\) mixed fours and the mixed receipt at total \(L\bmod 2\). An arbitrary part having the same name count need not have these properties.

An outside \(E_L\) has weight one. There are 36 possible cross pairs regardless of \(L\), so its first-cross chance is at most
\[
 p_L=\frac{s}{s+6}\frac{36}{\binom s2}
     =\frac{72}{(13+4L)(20+4L)}.
\]
With the initial linear price \(w(G_L)=3+11L/10\) and pair weight \(1/8\), the outgoing row is at most \(33/40\). Indeed \(25/8+11L/10\le (11/40)(13+4L)\) and \(20+4L\ge24\). Charging a new outside \(E_L\) in the existing rank estimate uses its ordinary nonpair weight one. The more expensive \(G_L\) is only nominated by this paid first service from an already nominated \(E_L\). For \(L=0\) the additional outside fourteen has gate chance \((14/20)(36/91)\), with outgoing weights \(1/8+19/20\) on success. Its resulting sixteen has the earlier exact table, so the future row applies even if the newly separated fourteen had a different early history. The separate surcharge for an ordinary sixteen outside this gate retains its actual two-service trigger requirement.

Starting in \(G_L\), the direct row costs at most \(2v_5+Lv_4+(5+2L)(v_6+c_*)\), where \(v_4=57/250,\ v_5=149/1000,\ v_6=57/500,\ c_*=513/25000\). At a later change after \(k\) services, the \(k+L+2\) other suppliers have at most \(2+2L+2k\) decrements from six. This uses the direct virtual representation by one parity place per mixed list. Thus the same exit bound becomes \(a(k+L)+b\le a(m_h-4)/4\), as \(b<3a\). The two initial directions have total expected linear-age sum at most \((3/4)(12+4L)\). Adding their exits to the direct row gives
\[
 \frac{135767+53931L}{50000}
 \ \le\ \frac{53931}{55000}\,w(G_L).
\]
Both wide rows contract uniformly in \(L\). For the exponential link estimate the tilted cumulative ages in \(G_L\) grow at most proportionally to its entry weight. Hence the same uniform continuity after division by that weight applies. A bound starting at a specified \(G_L\) carries its starting-weight factor.

The wider entries can also be included in the large-monitor theorem if the first-draw requirement is kept when changing methods. Compress the passage from \(E_L\) through a successful first cross. Conditional on reaching \(G_L\), the previous \(3/2\)-moment bound now scales as \(O((16+4L)^{3/2})\). The expected number of large entries at its changes and at its direct or later exits is at most \(C(16+4L)^{3/2}/\sqrt M\), also when \(G_L\) already starts larger than \(M\). Multiplication at the observed first-cross time by \(p_L=O((1+L)^{-2})\) makes this \(O(M^{-1/2})\) uniformly from every weight-one \(E_L\). The first cross itself qualifies as a large root at cost at most \(p_L{\bf1}_{14+4L\ge M}=O(M^{-2})\). Offer the pair at this cross as well. The small outgoing weights through \(G_L\) are bounded by its displayed row and fit the original \(E_L\) price after compression.

Accordingly the previous two-weight argument allows arbitrary alternation when a large excursion can nominate an \(E_L\) and every subsequent \(G_L\) is reached through its priced draw. An initially specified \(G_L\) has finite outgoing expected weight for each finite \(L\). Direct large-to-\(G_L\) nominations, large restarts at arbitrary losing draws that fail the \(E_L\) first-cross test, and a uniform vanishing price starting freely in ever wider \(G_L\)'s would require separate estimates. [Combination of the two estimates](review.md#combining-nominations-and-large-excursions)

## An interior position at the first cross

There is a second permissible outcome on the first service of \(E_L\). Require an actual causal loss that yields one opposite pair and one remaining part. Give the latter weight one and search through at most two distinct, whole, independent mixed-even sixes in its descendants before the new receipt expires. These are at most two nominations over the full lifetime of this search. Each is made at an observed cut before its own subsequent service. It is disjoint from the deadline. A failed candidate still counts towards the two. At either observed cut the six beats expiry with probability at most \(6/(6+6)=1/2\), by comparing its first-use rate with the rate for the untouched receipt. The first local draw cannot lose a surviving meeting and gives the exact ten. Therefore all successors through the two nominees together cost at most the outside-ten row \(497517/520000<0.956764\). This calculation needs no independence of the two waiting times. It would fail if one could choose up to two successful sixes in retrospect.

With a single intact six \(B\) designated at entry, every one of the \(4L\) positions can be tried with each of its six letters, giving \(24L\) unordered pairs. At \(D_L=(13+4L)(20+4L)\) the total outgoing row at the linear \(G_L\) price above, including a pair at either trigger, is bounded by
\[
 \frac{72(25/8+11L/10)+48L(1+1/8)}{D_L}<0.9 .
\]
The numerator is below \((9/10)D_L\) by \(9+(72/5)L(L-1)\). Admitting an interior cross against either intact six would double the \(48L\) term and would invalidate this particular price. The [physical example](../short/wide.md#crossing-the-newest-six-or-an-earlier-four) proves the qualifying split for the specified \(B\) and every interior position. [Wider observation](../mix/wide.md)

The interior trigger has probability \(O((1+L)^{-1})\), so counting that trigger itself as a large root when \(14+4L\ge M\) costs \(O(M^{-1})\) per \(E_L\). After the trigger each of the at most two nominated sixes starts at size six, giving \(O(M^{-1/2})\) for all later large entries inside their families under the original deadline. Each such entry must be an actual directly tested loss. These two estimates extend the large coupling above when the search follows the specified sixes. Other activity in an arbitrarily wide receipt-bearing remainder is unrestricted on the physical tape and cannot be counted as a free monitored restart.

## Following all the residual fours

In \(G_L\), additionally follow each of the \(L\) physical mixed fours. A direction requires two single uses down to an opposite pair, both before use of \(g\)'s receipt. The second use \(h\) must pass the actual \(g\to h\) omission. With \(M\) the current size of the entire family, the linear-age factors for the two successive single hits are at most \(4/(4+4)\) and \(3/(3+4)\). Thus for each four,
\[
   \mathbb E[(M_h-4){\bf1}_h]\le(3/14)(12+4L).
\]
This follows by the single-hit drift before expiry and continues through quiet service in any other daughter. A double on the followed list ends this particular option. Two fours charged at the same physical \(h\) may be counted separately in this upper bound.

For each successful \(h\) permit one further loss \(f\), designated by a stopping rule and requiring \(h\to f\) before its new receipt is used. At an entire-family service at size \(m\), that receipt's hazard is at least \(6/m\). On a safe service the next value of \(M-4\) is \(m\). Sending the value to zero at expiry therefore makes \(M-4\) a nonnegative supermartingale. Stopping first on a finite horizon and taking limits gives \(\mathbb E[(M_f-4){\bf1}_f\mid\mathcal F_h]\le M_h-4\). The price allows one designated time per \(h\); replacing it with all later qualifying times would require another estimate.

At \(f\) count every newly detached ten or \(E_j\), once per physical part. Their combined weight is at most \(M_f/10\). This is a payment after two preparatory services, so \(M_f\ge28+4L\) and \(M_f\le(8/7)(M_f-4)\) for \(L\ge1\). Summing the bounds for all \(L\) directions gives the additional price
\[
    \frac{L}{10}\frac87\frac3{14}(12+4L)
    =\frac{24}{245}L(L+3).
\]
Use the final weight \(w(G_L)=3+11L/10+(21/200)L(L+3)\). The constant and linear terms of the earlier \(G_L\) upper price fit under \(0.99(3+11L/10)\), and \(24/245<0.99(21/200)\). At the outside entry \(E_L\) the numerator of the full outgoing price is \(225+133.2L+7.56L(L+3)\). Its slack below \(0.99D_L\) is \(32.4-25.2L+8.28L^2>0\) for every \(L\ge1\). The limiting ratio is \(7.56/16<0.99\), so the rows have uniform strict slack. This uses the single predesignated \(B\) for every interior cross.

The additional option counts two causal links, including every new nominated ten or \(E_j\) at the last one. Its tilted price grows uniformly as a proportion of this quadratic \(G_L\) weight. The compressed narrow gate has probability \(O((1+L)^{-2})\), so the expected number of these new weight-one entries per initial \(E_L\) stays bounded. Each has its previously proved \(O(M^{-1/2})\) price for reaching a monitored large root on its next passage. This establishes the same large-excursion coupling with the added option. A monitor may enter through a reached ten or \(E_j\) according to those rules. There is no large-root nomination at an arbitrary \(h\) or \(f\) on this added two-link option.
