# One waiting guard pays for every later source issue

Fix the activation of one still-intact physical guard \(H=(R_2,U_6)\). Let \(E\) run through the real six-name issues emitted at or after activation, before \(H\)'s first touch. The source being tested must follow the guard's own double. Require its first crossing to be the \(U\)-against-outside target, with all six original \(E\) names spent **strictly before** that target. Under uniform eligible name then uniform legal partner, the expected number of qualifying source–target pairs for this guard is at most **\(353/103488\)**. A smaller bound is \(1529555/553172928\). Dropping full spending and requiring just three prior private services gives \(325/11968\). There is no bound on other elapsed time, births outside the waiting part, subsidiary private services, or the number of source candidates.

For definiteness, a rate in a part of size \(c\) uses \(2/(c-1)\) per unordered pair. At a global cut divide by the current total \(N\) to get the actual draw probability. The necessary first-cross condition is proved in [the physical analysis](proof.md). Stop tracking an \(E\) if some private piece has crossed an outsider, or if \(H\) has lost the test. For an intact new issue, its first private service must double two of its six original members. While \(H\) waits in its part, at most \((c-8)/6\) of the possible sixes are intact and present with it. The total rate of their first doubles is at most \(5(c-8)/(c-1)\). The rate of first touching \(H\) is \([16(c-8)+56]/(c-1)\). Integrate this pointwise competition until that first touch. Even counting every prospective first double gives expected count at most \(5/16\). Half-built private payment sequences issued before activation have no entry in this sum. If one starts from an arbitrary cut with a previously emitted issue, it needs its own initial account unless the guard was already charged at or before that issue.

At each counted first double, four original \(E\) names remain. Until its next two private services, all the private family's names are in one part. They number 10 and 14 respectively. This holds for every exterior that could still give a target, by the three two-service cases in [the menu calculation](price.md#source-after-the-double). If this whole private family and \(H\) have separated, they can never supply the target. Otherwise all \(8s\) cross pairs with \(H\) and all 28 internal \(H\) pairs compete at private size \(s\). Draws with neither family can wait. Draws touching an extra outsider can only eliminate a route if they touch either family. Thus a specified private unordered pair contributes at most \(1/\binom{s+8}{2}\) at the next necessary private service. This inequality follows by summing its conditional hazard bound up to that service or failure. It remains valid when unrelated work changes the number of additional outsiders. In particular the three-private-service cost per activated \(H\), including the later first-\(U\) requirement, is at most

\[
\frac5{16}\,\frac{45}{153}\,\frac{91}{231}\,\frac34
=\frac{325}{11968}.
\]

The final \(3/4\) compares \(U\) to the two \(R\) in the same viable part at the first exterior hit. A target must also use a private descendant as its partner. The bound gives it every exterior partner.

For the full-spending price, after the third private service there may be several private parts. If \(r\) original \(E\) names remain, let \(v_r\) bound the probability of spending all of them in later strictly pre-target services before \(H\)'s first touch. Give credit even for services which could not lead to the true target. The eight-name guard has killing rate at least 8 while viable. Successful single and double removals of originals have respective rates \(a,d\) with \(a+2d\le 2r\), because each physical name is selected at unordered rate two. Any simultaneous hit on \(H\) is a failure for this spending condition and is included only in its killing rate. These inequalities use global first-name rates even when the remaining original names lie in different parts.

Take \(v_0=1\), \(v_1=2/(8+2)\) and, for \(r\ge2\),

\[
v_r=\max\left\{\frac{2r v_{r-1}}{8+2r},
                   \frac{r v_{r-2}}{8+r}\right\}.
\]

Indeed \(a(v_{r-1}-v_r)+d(v_{r-2}-v_r)\le8v_r\) on the triangle \(a,d\ge0,\ a+2d\le2r\), by its three extreme points. The potential is an upper reserve until a removal, exclusion or finite horizon, with value 1 upon clearance and zero on failure. The values for \(r=0,\ldots,4\) are \(1,1/5,1/5,3/35,1/15\). This argument accounts for double hits and makes no independence assumption between the parts.

At the second and third necessary private services retain the identity of the still-unspent originals. With \(s\) private names including \(r\) originals, write

\[
 D_{s,r}v=\frac{\binom r2 v_{r-2}
      +r(s-r)v_{r-1}+\binom{s-r}{2}v_r}
        {\binom{s+8}{2}} .
\]

For \(s=14,\ r=2,3,4\) this gives respectively \(19/231,139/2695,89/2695\). At \(s=10,r=4\) the three numerators occur with multiplicities \(6,24,15\) over 153, giving \(353/24255\). Once the six originals have actually paid, the still-intact guard has probability at most \(3/4\) of the required first-\(U\) event. Multiplying this last charge and the initial \(5/16\) gives \(353/103488\). Alternatively a viable guard must have at least two outsiders, since in a part consisting of exactly \(H\) no outside payer can enter ahead of an \(H\) use. Thus its killing rate is at least \(88/9\). Replacing 8 by \(88/9\) in the same calculation yields \(v_1=v_2=9/53,\ v_3=243/3763,\ v_4=81/1643\) and the smaller total quoted above.

All these entry and continuation charges are bought when the corresponding prospective event is actually observed. One may condition on which issue has just doubled but not on its eventual success. A terminal physical payment shared by two candidate sources is counted for each in this upper price; the future of a reached payment can be kept only once. On each actual activation scan, every later true post-double source \(e\) in the part containing its eligible \(H\) either finds \(H\) already registered or registers it at \(e\). Thus its issue is no older than activation. A successful scan buys the actual first use and its possible onward openings, including a second release on the other payer. This bound leaves the first-\(R\) route unrestricted and may be added to its existing account. A source preceding the double has the different physical entrance and costs in [the earlier-single estimate](price.md#source-before-the-double).
