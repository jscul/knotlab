# A continuing line must pay often in small parts

**Theorem.** Grow under uniform eligible first name then uniform legal partner. Count a later loss when a single earlier payment can be replaced by a legal rival saving its same surviving meeting with all common inputs and order retained. With at most three payments per link in the preceding loss's **entire** family, every infinite such line, almost surely, must pay a positive fraction of its losses in parts of size at most 26. In particular there is no survival by remaining on sizes 28 and above. This allows the entire choice of the line in hindsight. No lower bound on survival is asserted.

Here we give the general argument and an elementary range valid at any finite allowance \(R\). The [separate prices](thirty.md) give 30. The [joint partition calculation](../replay/check.md) gives 28 for \(R=3\). The [frequency argument](frequency.md) uses the exponential estimate in this proof.

## The explored payments

Start at any given reached loss \(h\) in \(s_0\) names, even a small one. Call its family every part remaining from its actual paying part, followed through every subsequent division. Explore all paths from it subject to the following requirements. A reached loss after \(h\) must act in size at least \(K\), and on one of the first \(R\) subsequent services in its direct predecessor's family. A service is one actual payment in that family, regardless of its use. Every reached payment opens its own allowance once, even when it has more than one explanation. At any time take the union of families with at least one service left. For the analysis reveal only whether the next service falls in that union, and if it does, apply the ordinary law there. Work outside these families is retained on the physical history and on all comparisons.

A later pair is not needed to decide which parts can still earn a large target. At service \(j\) of a potential parent, \(1\le j\le R\), only an acting part of size
\[
                       c\ge K-4(R-j)=L_j
\]
can contain such a target at this payment or later in the allowance. Each later payment can add at most four to that part on any continuing descent. If the part fails the test for every live ancestor, it and its descendants can be put aside permanently for the [supplier count](count.md). Neither restoration of an older comparison nor new contacts in already separate parts can make a new source there. Retain \(h\) and the payments passing at least one such test. This is a prospective rule once the acting part is known. Payments in the rest of a live family still use its allowance and can spoil its comparisons. A target remains reached once paid.

## How much each new loss buys

Use the classification \(A,B,D\) in the supplier count. Give each reached \(A\) weight one and each reached \(B\) weight \(y\ge1\). A parent has at most \(u=1\) prospective fourth singles if of kind \(A\), at most \(u=2\) otherwise. We can give the initial \(h\) two. For a parent paid in \(s\) names its family at service \(j\) has \(v=s+4j\) names, irrespective of other services and what has divided.

For a given candidate to complete its fourth single the group must be down to three names and those names must be in an acting part of size \(c\ge K\). If not yet down to three it cannot complete on this service. Even ignoring whether the resulting loss is genuinely reached, the conditional chance on that service is at most
\[
 p(v)=\frac{6(v-3)}{v(v-1)} .
\]
Indeed the exact probability for the triple in a given part is \(6(c-3)/[v(c-1)]\). Thus an upper allowance for one candidate from service \(j\) onward is \(a_j(s)=1-\prod_{i=j}^R(1-p(s+4i))\), with \(a_{R+1}=0\). Until completion keep this allowance even if the candidate is physically spoiled. On a completion pay one unit and erase its remaining allowance. The expected payment plus remaining allowance is at most the previous one, by the displayed hazard. If two candidates complete at one payment it is enough to pay once. We may overpay completions by different sources.


For each service \(j\) let \(d_j(s)\) be an upper price for an internal double of a retained new supplier at that service in size at least \(L_j\), conditional on this family acting. For \(K>4(R-1)+1\) one may always use \(5/(K-4(R-1)-1)\), since there are at most five such partners of any first name. Price this service at \(y d_j(s)\). Each counted double needs only one such price even if several parents are active. It is harmless to charge every parent for which this payment could be retained.

Suppose for some \(\rho<1\) that for every possible size \(s\ge K\) the two prices
\[
 a_1(s)+y\sum_j d_j(s)\le \rho,\qquad
 2a_1(s)+y\sum_j d_j(s)\le \rho y                         \tag{1}
\]
hold. A justified uniform saving on a particular first service may be subtracted from that allowance, as in [the first check](thirty.md). A conditional allowance depending on the current partition is equally valid if expected price plus remaining allowance after each hit is no larger than the current allowance, and its initial cost is within the same limit. [Joint calculation](../replay/check.md) For an arbitrary \(s_0\) the initial price is at most \(2+yR\) using unit double prices. For example at \(R=3\), if only sizes at least 50 may be targets, all retained parts have size at least 42. Already \(y=3/2\) gives \(18/42+22.5/41<1\) and \(36/42+22.5/41<3/2\). For every \(R\), \(K=18R+2\) suffices by the same calculation with \(L_1=14R+6\).

## All routes at once

Observe the successive payments in the union of the live families, including services of smaller parts within them. Continue past unrelated services using the same actual comparisons and all outside draws. The current union is unchanged until hit. Every such next hit occurs almost surely, since an unchanged surviving name has divergent cumulative first-choice probability. Given the history and a hit in any particular live family, the draw there is exactly the one priced above. There is no conditioning on a later favorable draw.

Let \(W\) be the accumulated reached weight after the initial payment, \(D\) the retained double count and \(A\) the count of reached payments of the first kind. Let \(P\) be the sum of all unspent allowances for live parents, with \(P_0\le 2+yR\). At each hit advance each family hit by that payment one service. Remove the prices used, and add the appropriate allowances for any newly reached parent. Define
\[
                       Z=A+yD+P-\rho W .
\]
Before retiring any payments, count every possible incoming comparison. Each new \(A\) consumes at least one prospective fourth, each new \(D\) has been paid for by at least one live parent, and the cost of a new parent is covered by \(\rho\) times its weight. Summed over the parents the conditional inequalities above imply \(E(\Delta Z\mid\text{past})\le0\). For each parent multiply its conditional inequality by its chance of being served. There is no requirement that the families be disjoint or independent. This step credits no further payments on a discharged candidate. In particular a new parent at the last allowed draw still gets its own full future allowance.


On every initial segment, (1) of the supplier count gives
\[
 Z\ \ge\ (1-\rho) W-y(s_0/2-1).
\]
Consequently the expected total reached weight, even with all later switching, is at most \((P_0+y(s_0/2-1))/(1-\rho)\) by truncation. It is finite, and there is no infinite large-target path.

A stronger statement will be useful. At each hit, the served live ancestors are nested in chronological order. There are at most \(R\) because any one of them counts all younger ones containing this same hit against its allowance. Thus \(|\Delta Z|\) has a deterministic bound \(b_R\), for example \((R+3)(3+y(R+2))\). If \(T\) hits have occurred then \(T\le R(1+W)\), since each required an active allowance. Pad \(Z\) with constant steps after the last live parent retires. The bounded-increment exponential inequality gives
\[
 \Pr(\text{at least }T\text{ hits})
 \le \exp\left[-\frac{\big((1-\rho)(T/R-1)-y(s_0/2-1)-P_0\big)_+^2}
 {2Tb_R^2}\right].                                                \tag{2}
\]
For completeness, the conditional mean of each increment is nonpositive, so its exponential moment at \(\lambda>0\) is at most \(\cosh(\lambda b_R)\le e^{\lambda^2 b_R^2/2}\) by the secant bound on the interval. Iterate, apply the exponential tail bound and optimize \(\lambda\). This proves (2) without independence, uniformly over every preceding history at fixed entry size. The use of the size on entry, rather than the age of the full system, is important when applying the bound repeatedly.
