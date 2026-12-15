# The whole-family price at a target cutoff of 28

At gap three, the cumulative first-double and fourth-single account contracts with target size \(K=28\), exceptional weight \(y=11/8\), and both ratios below \(\rho=99/100\). The calculation allows the paid doubles that feed this account to act below \(K\). It uses the bounded first-double charge and the clean-fourth classification in the structural proof. [Cumulative supplier count](../payments/count.md) · [Stopping and accounting argument](../payments/proof.md)

## Exact price for successive actual partitions

After a source paid in \(s\) names, its whole family has \(M_j=s+4j\) names just before its \(j\)-th service. A current part \(c\) is selected with probability \(c/M_j\). A double at turn \(j\) can enter the account at size as low as \(L_j=K-4(R-j)\). All parts, including those below this cutoff and those with no remaining cause, are included in \(M_j\).

Set \(Q(c)=30\lfloor c/6\rfloor+r(r-1)\mathbf1_{\{r\ge3\}}\), where \(r=c\bmod 6\). In an acting part of size \(c\), the same-issue first double probability is at most \(D(c)=Q(c)/[c(c-1)]\). Every unused issue is symmetric in its unspent names. Its legal partners therefore put all those names in one complete part. For the first-double count each contributing issue has three through six names left. Two remaining names from an issue without a double would already be past its fourth single. Pack eligible sizes up to six, keeping any unfilled names in the denominator. For any two partial groups of sizes three through five, packing a six and the remainder increases the ordered-pair count, including when a remainder of one or two gives zero. This gives \(Q(c)\). In particular the residual two slots when \(c\equiv 2\bmod6\) supply no first-double pair. Direct comparison of consecutive even sizes gives \(D(c+2)\le D(c)\) for \(c\ge4\).

For a given source size, define a budget \(F_j(c)\) on a current part of size \(c\). It is zero after turn \(R\). Use

\[
 F_j(c)=\left(1-\frac{c}{M_j}\right)F_{j+1}(c)
 +\frac{c}{M_j}
 \left[
 \mathbf1_{\{c\ge L_j\}}D(c)+
 \max_{\substack{c_1+\cdots+c_\ell=c+4\\c_i\text{ even},\ c_i\ge2}}
 \sum_{i=1}^\ell F_{j+1}(c_i)
 \right].
\]

Every actual daughter is included and the case of a single continuing part is allowed. Even sizes follow from the fixed parity of each separate part and complementation of its possible words. Summing \(F_j(c)\) over actual parts gives a conditional upper budget for the remaining doubles. To see this, condition on the part that pays. Its new parts fit the maximization, while each other part keeps its size. Linearity gives that the expected first-double count on this turn plus the sum of \(F_{j+1}\) on the actual new roster is at most the previous sum. The resulting budget is a function of the present partition and turn. It does not require seeing any future daughter or draw.

## One allowance per possible fourth

A parent of kind \(A\), as defined in the structural count, leaves an independent pair and has at most one other nominee among its source payers. A parent of kind \(B\) has at most two nominees. A nominee can score at a qualifying turn only if it then has three members left and the payment is a single of that issue in a part of at least \(K\). Its conditional hazard in a part of size \(c\) is \(6(c-3)/[M_j(c-1)]\). More than three unspent names cannot score until the extra names are spent. The source split leaves at least two actual parts at all later turns, so \(c\le M_j-2\). Put

\[
h_j=\frac{6(M_j-5)}{M_j(M_j-3)},\qquad
a_j=1-\prod_{i=j}^R(1-h_i).
\]

From turn two onward give each remaining nominee \(a_j\). If it completes, pay one unit and erase its allowance. If it never can complete, keeping the allowance is safe. The conditional inequality is \(h_j+(1-h_j)a_{j+1}=a_j\), because the event price is one and \(0\le a_{j+1}\le1\). Two completions at the same turn can be credited just once. In these later-turn inequalities granting a unit to each is also safe.

At the parent's birth the actual partition, eligible nominees and their pre-first-turn sizes are observed. If a nominee is ready in a qualifying part \(c\), start its budget at \(p_c+(1-p_c)a_2\) with \(p_c=6(c-3)/[M_1(c-1)]\). If it cannot score at the first turn, start it at \(a_2\). When both ready nominees occupy the same part the cross of one name from each has exact mass \(18/[M_1(c-1)]\). This event completes both fourths and uses both allowances. Credit just one possible new fourth payment and erase both budgets on that event. Subtract the full event probability from the initial sum of their allowances. When they are in different parts the cross is unavailable and there is no subtraction. This argument counts even a clean completion that never passes a causal comparison. It upper bounds the reached \(A\) payments.

At the same first turn reserve every ready triple in its part. With \(t\) such triples in part \(c\), at most \(6t+Q(c-3t)\) directed same-supplier pairs can count there. These are distinct suppliers because the source's two nominees came from singles on different issues. The first-turn double potential can therefore be reduced by

\[
\frac{Q(c)-6t-Q(c-3t)}{M_1(c-1)} .
\]

Subtract this in the initial budget, and use the ordinary \(F_2\) on the actual partition after the first service. The slack is conditional on the observed current group sizes. It does not rely on the event picking those triples. If a source has no applicable nominee its upper bound only gets smaller. These changes keep the original all-routes accounting: in \(P\), replace each parent's fixed future double prices by \(y\sum_c F_j(c)\), and replace its first allowance by the combined conditional budget above. A hit in several live families advances each of their budgets with its own age and actual partition. Taking each parent's expectation conditional on that family being hit, and then summing, preserves the original supermartingale inequality. The same actual payment need only be credited once. Physical draws outside these families are all retained on the comparisons.

## Reproducible finite bound and its tail

The exact check maximizes the initial combined price over the current partition for each observed readiness case. For a clean parent the initial partition includes a pair of size two in addition to the ready part if there is one. For an exceptional parent the cases are no ready nominees, one ready nominee, two sharing one eligible part, and two in separate eligible parts. The rest of the initial partition is maximized using a finite knapsack on even sizes. The numerator for a ready part uses its actual \(c\), so the distinct cases also respect competition on that first service. Source kinds \(A,B\) have respective weights 1 and \(y\).

With \(K=28\) and \(R=3\), the double gates are \(20,24,28\). The bound for any source above the finite check is the sum of the three packed rates \(D(20)+D(24)+D(28)=34625/55062\), and one or two clean allowances bounded by \(a_1\). For even \(s\ge142\) the latter decreases from \(156199795/1372462707\). Thus both infinite tails are covered by the single row \(s=142\). The exact maxima are as follows, including the tail.

| Exceptional weight | Clean parent | Exceptional parent |
| --- | ---: | ---: |
| \(11/8\) | \(28168672306045/28788777742032\) | \(2305925/2336994\) |
| \(7/5\) | \(3577657277815/3598597217754\) | \(228923/234432\) |

The maxima for \(11/8\) are about \(0.97846\) and \(0.98671\). The exceptional maximum is at \(s=28\) with two initially ready triples in a part of size 30. The full interval of weights certified by these finite cases and this tail is \((5342141/3975576,\ 3189041355264/2262929582375)\). At \(K=26\) the finite relaxation already has inconsistent demands. Two ready triples together after a source of size 26 would require \(y>224939573/156866262\). One ready triple alongside a separate pair after a source of size 26 would require \(y<158887520/121605281\). These rows maximize over even daughter partitions. They do not show that a reachable family maintains those prices.

The older fixed-price calculation at \(K=30\), \(y=13/10\) also passes. Its two ratios are \(20526964531/20605230800\) and \(325667354630/327150820997\). In the separate test where the same size cutoff applies to both sources and every priced double, replacing the \(18/s\) charge by the three whole-family denominators lowers the threshold from 42 to 40 at \(y=3/2\). Exact packing makes it 38. The same restriction with independent partition maxima at each rank gives 32 at fixed weights \(13/10\) and \(3/2\), and 30 at an optimized weight. This last restriction leaves out the smaller acting parts that the loss-only proof covers with \(L_j\). [Exact arithmetic](threshold.py) · [Checked fractions](results.json)

For one nominee starting with \(r>3\) names, a sharper estimate tracks each prerequisite single. In the largest allowed part the chance of a single using one of its names on the next service is bounded by \(2r(M-r-2)/[M(M-3)]\). Advance to \(r-1\) on a useful hit and leave \(r\) on any other outcome. The value from \(r-1\) is at least the value from \(r\): by induction each updated value lies between its own and the previous group's values one turn earlier. At a source of size 40 and gap three, the resulting credits for \(r=3,4,5\) are \(2395489/7521696,\ 2630351/51711660,\ 1739/492492\). The primary cutoff proof uses the coarser zero first-turn completion price when a nominee starts at four or five.

These inequalities allow the structural proof's large-target cutoff to move from 30 to 28. They therefore concern payments of size at most 26 on an infinite line at a three-service gap. The calculation still needs the cumulative supplier inequality for its application to physical histories. It gives no sign for a history without an allowance on the delay between links.

## Legal controls near the boundary

The packing inequality is attained in three actual menus. From the initial independent even six, grow an ordinary four with untouched sixes by crossing twice between the four and an untouched six. This separates the old four's opposed pair and gives two new sixes and a residual four. Repetition gives the 28-name menu below. Starting instead from the 22-name version, an internal double of the four gives a guarded pair still sharing the part with all its sixes. To reach the fully packed 30, use the three-double and seven-payment expansion of a one-odd collection. The checker verifies the actual menus and every charged pair.

| Acting size | Surviving names by physical issue | Eligible first doubles | Price on its own service |
| ---: | --- | ---: | ---: |
| 26 | \(2,6,6,6,6\) | 60 | \(12/65\) |
| 28 | \(4,6,6,6,6\) | 66 | \(11/63\) |
| 30 | \(6,6,6,6,6\) | 75 | \(5/29\) |

A separate clean source \((54,59)\) in size 28 leaves the pair and the 30-name part. The latter contains the ready triple \((60,61,62)\). Exactly 81 cross pairs take one of these three names and a name outside the triple in that same part. Their next whole-family mass is \(81/464\), including competition from the separated pair. On one of them, \((60,75)\), changing the source to \((69,70)\) restores the same target watch \((61,64)\) with the physical inputs and fresh slots fixed. It also restores the earlier watch \((55,64)\). This confirms a legal differential loss on a ready triple at the boundary. It does not assign a common rival to all 81 choices. [Physical controls and replay](packed.json) · [Checker](packed.py)

## Commands and independent check

The exact arithmetic pilot took 0.18 seconds and 15,480 KiB. The final arithmetic run took 3.83 seconds and 40,536 KiB. The physical pilot took 0.09 seconds and 23,360 KiB. The full physical replay took 0.28 seconds and 48,364 KiB. An independent reviewer in the same research task reproduced the two exact maxima at \(11/8\) with a separate partition calculation and checked the changes to the later conditional budgets.

    ulimit -v 2097152
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 35s python3 -B research/COUNT-DOUBLES-20261215-001/replay/threshold.py --pilot --output research/COUNT-DOUBLES-20261215-001/replay/pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 65s python3 -B research/COUNT-DOUBLES-20261215-001/replay/threshold.py --output research/COUNT-DOUBLES-20261215-001/replay/results.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 35s python3 -B research/COUNT-DOUBLES-20261215-001/replay/packed.py --pilot --output research/COUNT-DOUBLES-20261215-001/replay/packed-pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 40s python3 -B research/COUNT-DOUBLES-20261215-001/replay/packed.py --output research/COUNT-DOUBLES-20261215-001/replay/packed.json
