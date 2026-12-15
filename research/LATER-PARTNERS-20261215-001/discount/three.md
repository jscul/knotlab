# Paying for the three-input piece before it becomes a four

Here \(T,U,G\) have the meanings in [the general return bound](proof.md). The new estimates follow the private preparation during the wait for the fourth original to join. They concern the independent expiration model. The comparison with a missing original is made afterwards.

## Prices that persist as the expiration changes

Take a finite remaining service horizon. At a general cut the [fourteen classification](../../AFTER-THE-DOUBLE-20261215-001/returns/discount.md) and the terminal-tree rebate give
\[
 G_{\rm need}=\frac{12}{126+13r}+\frac p2
       \max\bigl(1+U,\ T+12(1+U)/(12+r)\bigr),\qquad p=2/(2+r).
\]
The first term prices the winning first touch of each older intact six. At most 36 choices can win against 63 touches and expiration, and there are at most \(v/6\) such groups. Other successful piece-count decreases consume a join of two nonsingletons. Part of the same terminal-tree allowance can price that payment and the four-input comparison born there.

For the two-factor phases adapt [the proved reserve inequalities](../../AFTER-THE-DOUBLE-20261215-001/returns/phase.md). A first fixing payment cannot itself score this target, because the payment and watch would have to be in different factors while sharing one physical intact issue. The first three private services of the new six have complete menus before their payments. On the third, the fraction whose even menu is incomplete afterwards is \(136/455\). Write \(a=(6+r)/6,\ b=a(10+r)/10,\ H_3=14/[b(14+r)]\). The cost prepaid at that third service for the even-six future, averaged before the pair is revealed, is \(T/H_3-24/455\). Earlier fixation of the other side can cost \(T,aT,bT\) at the respective stages. This bound is uniform on observed sequences of payment *categories* before the first three private choices. The counts \(6,10,14\), their complete private menus and the older side's evolution are independent of which private pairs have been drawn to that point.

Use \(e=r(h+b'-1)\) for the expiration in pair-rate units when the active counts of the two factors are \(h,b'\). The analytic post-registration upper \(U+G\min(h/2,b')\) still holds. With \(A=h(h-1),B=b'(b'-1),D=2hb'\), the three needed inequalities are \(2A\le (D+e)h/2,\ Ab'\le Dh/2,\ 4B\le(D+e)b'\); they already hold for \(e=0\) at \(h,b'\ge4\). Two free names on either side require one of them to pay before a restart, at most \(4U/(4+r)\). The two early reserves between \(K_0=U\) and the third register are
\[
 K_1=U+9rU/30,\qquad K_2=K_1+[80(K_1-U)+13r K_1]/90.
\]
They pay the worst positive increase at the smallest opposite side \(b'=4\). The [phase computation](phase.py) checks the three possible earlier fixations and the third register. It retains the analytic boundary on the same expanding rectangles, with 16 improvements after registration and 20 for the third-stage continuation. Above 88 it uses \(U+9G\) and checks both endpoints of the remaining affine ratio. Every division of credits rounds upward. This argument changes only the independent expiration clock in the two-factor proof.

## Exposed mixed groups in the new four

When a four-input piece forms, its new six is independently mixed in the raw table, before fixing the total. Let \(\Phi(\mathcal S)\) be an upper price in \(G\) units when a confirmed collection \(\mathcal S\) of separate mixed groups is present. Keep the earlier [exposure recursion](../../PRICE-THE-SIX-20261215-001/price/exposure.md) with its original transition types. Use the following fallback at the slower deadline:
\[
 M=\max\left(\frac6r,\frac{60}{6+r},\frac{30(6+r)}{r(18+r)}\right),\qquad m=\frac{6M}{6+r}.
\]
One group costs at most \(M\) and two or more cost at most \(m\). To verify, charge \(z+4\) upon disappearance of the last group in a host of size \(z\). A transition from at least two groups to one has rate at most six, including a cross between two triples. Thus \(6(M-m)\le rm\). With one group of size \(i\) a double has rate \(i(i-1)/(z-1)\), while a single for \(i\ge4\) saves \(M-m\) on the ordinary exposure charge. The required inequality multiplied by \(z-1\) is affine in \(z\). At \(z=i\) it asks \(M\ge i(i+4)/(i+r)\); this is maximized at six. At infinity it asks \(rM\ge6\) for a triple and \(rM\ge i(i-1)-2i(M-m)\) otherwise. The latter requirement is strongest at six after solving for \(M\). The last double may be included in the clearance bill since it cannot itself distinguish the two sums. Other detached fixed factors can give no further effects of this comparison.

A group of size six, or odd size three or five, also gives the direct \(U\) allowance by the same exposure proof. The table checks \(U/G\le5/2\). For \(\sum(i-2)\ge38\) keep the proved chance \((4/5)^{\sum(i-2)-20}\) of getting below twenty and charge \(M\) at that passage. This chance bound already holds without expiration. At lower stocks [the implementation](stock.py) refines through 44 tracking touches, keeping the fallback above at its boundary. It uses the endpoints \(z=\sum i,\infty\) of the rate ratio. In the infinite-size endpoint a last same-group double still contributes \(i(i-1)\) in \(G\) units to the numerator. Omitting this term would underprice clearance. Subsets of confirmed groups can be used freely for an upper bound.

## Keep the three-input piece until the remaining original pays

Suppose the six original inputs now have a joined three-input piece \(P\), together with \(k=3\) loose originals, or \(k=1\) loose original and a separate two-input piece already forced to sum one. Let \(V_k(\mathcal S)\) price the possible future four involving \(P\) and any **as-yet-unformed** two-input piece. Any already forced two has its own bill. The raw table in \(P\) includes separate freely mixed groups \(\mathcal S\). Its odd input count permits both sums. All loose originals and all retained group members share one actual part. For \(k=3\), take the other two loose bits opposite and adjust the third to flip with a slot in the raw table of \(P\). This excludes a constant six in both orientations. For \(k=1\), the existing two-input piece permits only input sum one in the actual table; it already excludes both constants. The loose bit adjusts to every possible flip of \(P\). If no group is retained, the raw odd piece still has an individual flip by the [free-piece lemma](../../AFTER-RESET-20261214-001/fourth/width.md). The other, detached parts may keep paying. They only change the common part through effects already covered by allowing its actual size to vary.

If \(k=1\), its first service with \(P\) makes a four. If \(k=3\), its first loose single makes a four; the last two originals can still give a two-input bill at most \(pT\), since a specified one must pay. A loose double at \(k=3\) makes a new two and leaves \(k=1\): at this \(3,2,1\) input partition the two has sum one forced by the even nonconstant entrance. Pay \(T+V_1(\mathcal S)\). A loose single exists only with a member of \(P\). When it joins \(P\), reversing both old orientations leaves each unhit mixed group intact, shortens a hit group by one and adds a raw mixed six. Drop touched remainders below three. Charge the smaller of \(U\) and \(G\Phi\) for the resulting groups. This includes every later preparation within that four. All payments within \(P\) that miss the loose names keep the following rules:

* A double within a tracked group drops that group.
* A cross hitting one or two tracked groups shortens each once and supplies one fresh six. For this count keep at most the three largest confirmed groups.
* Work avoiding all tracked and loose names leaves the invoice unchanged. It can change the size used at the next step.

For \(a=\sum_{i\in\mathcal S}i\) and the common part size \(z\), the rates multiplied by \(z-1\) are \(k(k-1)\) for loose doubles and \(2ki,\ 2k(z-k-a)\) for loose singles within one tracked group or outside all these groups. Tracked doubles, crosses of different groups and singles against the untracked remainder have the usual respective weights \(i(i-1),2ij,2i(z-k-a)\). The needed ratio of costs to total of these rates plus \(r(z-1)\) is affine over affine in \(z\). Use the smallest even size at least \(k+\max(a,1)\) and the infinite limit. The 30-touch recursion [in the opening calculation](open.py) starts with valid all-future bounds \(pU\) for \(k=1\), and \(6\max(U+pT,T+pU)/(6+r)\) for \(k=3\). The latter uses the all-loose touch rate at most six. It takes the smaller of the fallback and each refinement. Services in other parts have their full draw weights.

## Which charges occur in the first three services

After the first double of the initial even six write \(R\) for the four remaining originals, \(Y\) for its issue. Write \(w(\mathcal S)=\min(U,G\Phi(\mathcal S))\), and \(e=T+V_1(5,6)\). In the next table a tuple is a list of separately mixed groups. The counts in each row sum to 91. The row itself, defined by the second payment, has the indicated multiplicity out of 45. Use [the three complete opening menus](../../PRICE-THE-SIX-20261215-001/price/root.md).

| Second service | Sum of third-service counts times future prices |
| --- | --- |
| \(YY\), 15 | \(6c+16V_3(6)+24V_3(4,5,6)+45[(3/7)bT+l]\) |
| \(RR\), 6 | \(30c+36[w(5,5,6)+pT]+24e+3T+U\) |
| \(RY\), 24 | \(15[w(4,6,6)+pT]+18[w(5,5,6)+pT]+3e+10V_3(6)+15V_3(5)+30V_3(4,5,6)\) |

For the first row's single with an \(R\), the other payer is one of the four original \(Y\) survivors or a member of its six. For a payer in the four, only the fresh cross issue is retained. For a payer in the six, both old issue parities must work, forcing the old four mixed and the issue's five survivors mixed. This gives \(4,5,6\). In the last row the joined three first has independent mixed groups \(5,6\). A double in either leaves the other group, and their cross leaves \(4,5,6\). In both rows contributing \(e\), the other untouched two-input receipt can cost \(T\) and the three is freshly formed with \(5,6\) facing one singleton. The other unaltered charges are the [earlier exact-kind entries](../../AFTER-THE-DOUBLE-20261215-001/returns/discount.md#from-one-mixed-even-six).

**Why the factor \(3/7\) is available.** After two private payments on \(Y\), every \(R\) is still loose. A later internal score in this two-input piece needs its original sum one forced. It is not forced with four loose singletons. Consequently the first \(R\) touch must double; any \(R,Y\) single ends its two-input identity. While its even section is still viable, at least four raw \(Y\) names share the part of \(R\) by the [even-six width bound](../../AFTER-RESET-20261214-001/fourth/width.md). Flipping an \(R\) along with any such name can hold the rest of \(R\) mixed. Write \(h\ge4\) for the total \(Y\) count in that part, \(z=h+4\), and \(v_Y\) for all current \(Y\) names. Let \(V\) be the full standalone continuation value at the **current private prefix**. Before the required double carry \((3/7)V\); on that double upgrade to \(V\). A touch of \(Y\) has rate \(v_Y+4h/(z-1)\), counting its detachable parts. Its viable internal pairs have rates no greater than standalone. All crosses to \(R\) die on this account. The additional required \(R,R\) rate is \(12/(z-1)\), and
\[
       (7/3-1)12\le4h .
\]
Thus the surplus \(Y\)-touch rate covers the upgrade at every prior prefix, with the same independent expiration \(r\) in both calculations. Equivalently, multiply the standalone continuation equation by \(3/7\) and compare all numerators at the next touch. Averaging over the prospectively uniform second private \(Y\) pair gives \((3/7)bT\) in this 45-way term. The argument includes all \(Y\) work done before the double is recognized.

**The other four loose originals.** For \(l\), exclude \(Y\)'s own price. The previous bound is \(2pU+12T/(28+5r)\). There is a second bound. With \(Y\) still raw-flexible and an even \(Y\) section viable, the first loose double can cost at most \(R_0=(1+p)T+U\), a new original pair, possibly the last pair, and one four. A loose single costs at most \(R_1=V_3(6)\) because the new three contains its fresh mixed issue. The same \(h\ge4\) gives the rate ratio
\[
     [12R_0+8hR_1]/[12+8h+r(h+3)].
\]
Use its two endpoints \(4,\infty\). If \(Y\)'s raw two-input piece has only sum zero, it can never join again. A four made of the remaining originals could not be forced to sum one, since total entrance is even. Only those original doubles remain. The separate four has full mixed even entrance, with first touch of rate four. Its bill is at most \(4(1+p)T/(4+r)\). This last fallback also pays any loss of flexibility during the preceding wait. Take the larger of these three prices, then the smaller with the earlier bound.

**The eighteen-name term.** At \(c\) there are two loose originals, an untouched issue of six, and a ten from a two-input issue already doubled once. All 153 pairs share the same rate. Put \(D=153+17r/2\). The future costs of these two-input pieces are at most \(T(45b+43a+66)/D\), using the complete 45-choice average for the ten. For the last loose pair, one opportunity pays it now, 120 avoid it, and every single on the pair ruins it. Its price is at most \((1+120p)T/D\). For the four-input piece the 60 crossings of the ten and the six buy it immediately. The 24 crossing a member of the ten's four leave at least the new issue and the other six's five. The other 36 reverse both parities of the ten's issue, leaving separately mixed groups \(4,5,5,6\). A cross of a loose name and either nonsingleton leaves a \(3,2,1\) configuration, and the last singleton must pay before a four can exist. In the 61 remaining cases a four requires a later service, whose rate in the entire family is 22. Therefore the four bill is at most
\[
 [24w(5,6)+36w(4,5,5,6)+32pU+61\cdot22U/(22+r)]/D.
\]
Add the three bills to obtain \(c\).

Finally, the [six-input classification](../../AFTER-THE-DOUBLE-20261215-001/audits/pair.md) prices the only possible piece-decreasing \(J\) by \(H_3(24/455)\). Add \(H_3\) times the weighted average of the three table rows, dividing also by 91. This gives the needed \(T\). All registrations underlying this calculation begin after at least one service of the surrounding six. At any finite horizon one can therefore prove \(G\), then \(T\), then \(U\) as in the earlier induction. A third private pair averaged here is priced at the horizon from its issue, including the earlier private work. The phase estimate uses the already proved current \(G,T\). Increasing horizons preserves the bounds.

## Exact checks

The pilot on eight exposure touches, six triple touches and four phase improvements took 0.04 s and 13 MiB. Its larger fallbacks did not close the inequality. The three retained rate cases in [check.py](check.py) took 4.33 s and under 88 MiB together with 1 GiB and 90 s caps. The calculations round upward, charge all boundary states, and check the final inequalities with fractions. The following are rounded **up** for display; the exact outputs are obtained by running the check.

| Expiration \(r\) | General bill | Six bill | Largest phase requirement divided by its allowance |
| --- | ---: | ---: | ---: |
| \(2\) | 0.41074 | 0.19665 | 0.99474 |
| \(7/5\) | 1.00948 | 0.97325 | 0.99428 |
| \(6/5\) | 5.9087 | 7.73582 | 0.99638 |

The result proves sufficient allowances. Neither the smallest possible rate nor the optimal price at a given rate was determined.
