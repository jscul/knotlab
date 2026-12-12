# How often the two preparations can still matter under uniform first names

**Standard statement.** Draw a uniform available first name and a uniform partner from its complete menu in the earlier-cross preparation. After \(n\) births there are \(N_n=6+4n\) names. There is an observable set of \(M_n\) names containing every menu in which a new difference can originate. For an absolute \(\varepsilon>0\),
\[
  \mathbb E[M_n/N_n]=O((n+1)^{-\varepsilon}),\qquad
  \mathbb E\sum_{n\ge0} M_n/N_n^2<\infty .
\]
The second estimate gives the summable input to the count of consecutive births. The estimates use the clock of the entire supplied part. [Registered comparison](../instrument.md)

**Nearest known result.** A [uniform first name](../../EIGHT-MAKERS-20261211-001/names/proof.md#waiting-for-a-local-choice) eventually serves every current name. Its proof tracks descendants of a mixed pair after separation. Here an entire such family can agree between our two preparations. We use the [simultaneous group identities](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words) to identify these families in both histories and bound the share of names outside them.

## A pair that separates in both preparations

Initially mark all six names \(Q\). Start the simultaneous identities with one collection consisting of the mixed group \(Q\), no ordinary letters \(z\) and no separated pairs. At any fixed older setting the only further predicate is \(p(Q)=q\), where \(M\) means mixed and \(q\) is the entrance parity. This is the usual state of a just-redeemed separated pair at \(q=0\). Every common write requires that its fresh six be mixed and that both assignments of the specified parity to its two inputs were missing. The identities apply to the given starting predicate for either \(q\). Their updates of the group membership, ordinary letters and explicit pairs depend only on the actual inputs. The predicate on the ordinary letters and the collection parities can depend on \(q\).

A fresh six is a group until an internal double removes it from tracking or four uses of a single name each shorten it to two. In the latter case its two remaining names have the exact independent missing factor \(M(P)\) in every nonempty slice. Indeed each single use requires the remainder of the group to be mixed, because both values of the spent letter must work. The remaining joint predicate sees the group only through its collection's total parity. The two orientations of \(P\) both have parity one. Thus this separation still holds when other names were used in between, at every fixed older setting in either preparation. The only next write on \(P\) spends both names and gives a six whose missing words are exactly the mixed even words. All subsequent draws there act on its own factor. This proves identical offers on that part forever and absence of cross offers to its complement in both preparations. [Pair and product identities](../../EIGHT-MAKERS-20261211-001/proof/identities.md#separated-choices)

At such a release from marked names, remove the two marks permanently and leave every descendant of this separated factor unmarked. All other names retain their marks. A birth in a marked menu gives six marked names and a birth in an unmarked menu gives six unmarked names. Inductively the marked set is a union of complete menus of the first preparation. Every unmarked part is autonomous and agrees in both. A newly differing comparison whose four inputs belonged to one first-history menu must therefore start in a marked menu. This marking may retain menus which already agree.

The [complete-menu proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) applies to the first preparation on \(Q\) and its descendants. The initial mixed-even table on six names is the missing table of the six-place odd-or-constant seed. Its even arity gives the same parity equations, the two possible constant exceptions and the complement symmetry used in that proof. Later knots all have the specified eight places. Thus all \(N_n\) names are eligible. Within any menu of size \(c\), the probability of either particular ordered pair of distinct members is \(1/[N_n(c-1)]\). The partner is also marginally uniform over all names.

## A bounded chance of removing marks after each marked birth

Start a separate trial at each marked birth \(j\ge1\), with its fresh six \(G\). These trials only observe the actual history and can overlap. At the first touch of \(G\), a cross leaves a tracked five and a new tracked six in the same collection. Use that five as the target. If the first touch is a double, protect its four old remaining names \(R\) and the new six \(U\) until the next touch of either. Require a cross of \(U\) with any name outside \(U\). This leaves a tracked five from \(U\) and a new tracked six in the same collection. A different first touch of the protected ten ends the trial unsuccessfully.

For this double case, while all ten are untouched the exact fixed-setting table has the form
\[
  M(U)\,[M(R)\ \text{or}\ p(U)=0]\,B(e,p(R)+p(U))
\]
for some predicate on other names \(e\) and the displayed bit. At the double this is the two-completion identity on \(G\), and intervening writes avoiding \(R,U\) preserve the form. For any feasible value of the displayed sum, all 24 crosses of \(R,U\) are offered. Choose mixed remainders on the three and five other places, set the two named bits to fit the sum, then flip them both. Thus the ten names stay in one complete first-history menu even if intervening births change other offers. Any cross of \(U\) with an outside name joins its residual five and the new six in one tracked collection, including when the outside name was an ordinary letter. [Updates for a cross and for a double](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words)

After reaching a five, protect its current target of size \(s=5,4,3\) and the six created at its most recent cross. Require the next touch of this union to be a cross of the target with any outside name. The residual target and latest new six again belong to the same collection. Draws avoiding the protected names preserve the groups and their shared collection, including upon a combination of collections. The third such success releases the target's last two names in both histories. Its six was born marked, and the only way its names could have been unmarked meanwhile was precisely this release.

Here is a uniform bound on the waits. At any stage \(k\) before the next touch, a protected set of \(d\) names has touch probability between \(d/N_k\) and \(2d/N_k\), by the two uniform endpoint marginals. In the initial wait \(d=6\) and every touch advances the trial. In the double case the favorable event includes drawing first from \(U\) and then from outside \(U\), of probability at least \(6(4/9)/N_k\). For target \(s\) with a protected companion six, the analogous probability is at least \(s\,6/[(s+5)N_k]\). These estimates use the complete menu containing both groups. Larger menus increase the share outside the target. In each wait a favorable touch therefore has at least \(1/11\) of the probability of any protected touch, since the relevant lower bound is at least \(2/N_k\) and \(d\le11\).

From a current stage \(u\) allow the next \(u+2\) births, ending at \(2u+2\). The sum of \(1/N_k\) over their pre-draw stages is at least \((u+2)/(8u+10)\ge1/8\). On every history with no touch yet, \(d\ge6\), so the chance of a touch by the deadline is at least \(1-\exp(-3/4)\). Summing the favorable-to-total bound over possible first-touch stages gives chance at least \(\eta=(1-\exp(-3/4))/11\) of advancing by the deadline. There are at most five such waits. Iterated conditional probabilities give, at every marked birth \(j\), chance at least \(p=\eta^5>0\) of a credited pair release by physical birth \(Kj\), with \(K=96\). Indeed iterating \(u\mapsto2u+2\) five times gives \(32(j+2)-2\le96j\). No independence among trials or conditioning on future service is used.

Each released pair can be credited to at most two starts. Its two names have one physical maker. A trial followed either its starting six or the six made by an internal double at that starting six's first touch. Such a double has just one possible earlier maker. Two pairs released at the same birth are counted separately.

## Summing the shares on the physical clock

Write \(I_j\) for the indicator of a marked birth and \(r_j\) for its number of marked pairs becoming independent by the preceding single-use rule. Put \(X_n=M_n/N_n\), and \(m_n=\mathbb E X_n\). Since \(\Pr(I_j=1\mid\mathcal F_{j-1})=X_{j-1}\) and
\[
          M_j-M_{j-1}=4 I_j-2r_j ,
\]
we have \(m_{j-1}-m_j=2\,\mathbb E r_j/N_j\). In particular \(m_n\) decreases and \(\mathbb E\sum_{j\ge1}r_j/N_j\le1/2\).

For a credited trial starting at \(j\) with release at \(k\le Kj\), \(1/j\le K/k\). The conditional success estimate and the bound of two credits per pair now give
\[
 p\sum_{j\ge1}\frac{\mathbb E I_j}{j}
       \ \le\ 2K\sum_{k\ge1}\frac{\mathbb E r_k}{k}<\infty .
\]
All terms are nonnegative and \(N_k/k\le10\) for \(k\ge1\). Since \(\mathbb E I_j=m_{j-1}\) and \(N_{j-1}=4j+2\), this is the claimed summability.

There is also a power bound. For \(n<j\le2n\), the expected number of credited starts is at least \(pnm_{2n}\), and all credits occur by \(2Kn\). Deduplicating and telescoping yields
\[
 m_n-m_{2Kn}\ \ge\ \frac{pn}{6+8Kn}\,m_{2n}
             \ \ge\ \frac{p}{6+8K}\,m_{2Kn}.
\]
Iteration and monotonicity give the stated bound with
\(\varepsilon=\log(1+p/(6+8K))/\log(2K)>0\).
This exponent quantifies a sufficient loss of marked names. The proof does not identify its optimal value. Every marked name is eventually spent almost surely, since it has chance \(1/N_n\) of being selected first until then. That assertion alone gives no bound on consecutive service of two specified groups.
