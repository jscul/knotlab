# Counting later losses from a six before a rate 10/3 expiration

Take the [three accounts](../../PRICE-THE-SIX-20261215-001/context.md) at independent expiration rate \(r=10/3\). Their uniform prices are
\[
 T=14/5,\qquad G=12/5\ \text{per name},\qquad U=28/5 .
\]
In particular on a separate mixed even six, comparing with a full mixed odd six, the expected sum of \(e^{-rt}\) over **all** later payments which remove a meeting of survivors saved on odd is at most \(14/5\). Here \(t\) measures time from the six's issuance when each name initiates at rate one. All descendants and all waiting are included. [Exact arithmetic](bill.py).

Use the same induction at a finite remaining family horizon. First bound a general local count \(G\) by the two other accounts at shorter horizons. Next bound \(T\) using \(T,U\) at shorter horizons, and last bound \(U\) using the new \(T,G\). One can always shorten a priced continuation. A comparison tried against an exterior prefix in a larger part still costs at most its standalone price. Indeed the rate of a particular internal pair can only be smaller than in its standalone part, the total touch rate for \(v\) local names is at least \(v\), an external touch stops this registration, and the additional expiration rate in both calculations is \(r\). This is the [prefix comparison](../../PRICE-THE-SIX-20261215-001/price/general.md#why-charging-at-its-creation-is-valid) with the added clock changed throughout. Entries priced at their creation include preparation even if only later recognized. All calculations concern expectation and allow overlapping opportunities.

Write \(p=2/(2+r)=3/8\), \(a=(6+r)/6\), \(b=a(10+r)/10\). Each name pays at rate two. The reciprocal probabilities \(a,b\) undo the first or first two standalone services of a mixed six. By symmetry its price after the first is at most \(aT\). After the second the bound \(bT\) is an **average** over all 45 choices, used only where that average is earned. Each of the first two services loses no old meeting.

## A general cut

Use the [piece count](../../PRICE-THE-SIX-20261215-001/price/general.md), retaining the original physical birth list when the entrance predicate is temporarily removed. For \(v\) inputs at most \(v\) changes of pieces or first restrictions of a sum can cost one each. Otherwise only an even piece forced to one can give a restored meeting. Charge two-input creations \(D\) at \(T\), larger even creations \(M\) at \(U\). These arise after the cut. At most \(pv\) original names pay in expectation. Each two-input issue stays untouched to the stop with probability at least \(r/(12+r)\) at its birth, since its touch rate is at most twelve. In the bound for nested mergers this gives
\[
 \mathbb E D\le pv/2,\qquad
 \mathbb E M\le pv/2-\tfrac r{12+r}\mathbb E D .
\]
The price per original is at most \(1+(p/2)\max(U,T+12U/(12+r))=2159/920<G\).

## From the mixed six

Use the [six-input count](../../ONE-HIDDEN-SUM-20261214-001/inside/six.md). The number of payments reducing the number of variable pieces and rescuable on odd is at most two. For
\(H_j=\prod_{i<j}(6+4i)/(6+4i+r)\), starting at \(i=0\), their price is at most
\(H_4+H_5+(128/455)(H_3-H_5)\).
Only \(128/455\) of the choices at rank three can lose any old meeting. Earliest ranks are three and four in that case, four and five otherwise. Ranks are independent of their holding times.

The other prices use the [opening classification and counts](../../PRICE-THE-SIX-20261215-001/price/root.md). The following gives the changes in full. Denote the six issued at the first service by \(Y\), the four loose originals by \(R\).

* When one three-input piece and three loose originals remain, a single at the first \(R\) service costs at most \(U+pT\), since another double requires a particular remaining original to pay. A double costs at most \(e=T+pU\), since the last singleton has to pay for a four. All touches together have rate at most six. Use \(d=6\max(U+pT,e)/(6+r)\).
* With four loose originals after two private \(Y\) payments, exclude \(Y\)'s own price. Count \(D\) later doubles and \(S\) singles on loose originals. Then \(\mathbb E(D+S/2)=2p\). A two-plus-two merger requires a double and the first touch of \(R\) must be a double. Its probability is at most \(12/(28+5r)\), since the double rate while possible is \(z\le12/5\) against total touch or expiration \(8-z+r\). A three-plus-one requires two singles. Subtract \((U-T)D\) from \(U(D+S/2)\) and allow an extra \(U\) at the two-plus-two. Thus use \(l=2pU+12T/(28+5r)\).
* With two loose originals, a new six and a six after its first private payment, all eighteen meet. At the next draw the first of these two issues has 15 private ways to cost \(aT\) and 66 ways to remain unchanged. The other has 45 private ways averaging \(bT\) and 28 ways to keep its \(aT\) price. A cross ends the respective registration. The loose pair costs at most \(pT\), and a four needs at least one further service. Use
\[
 c=T(45b+43a+66)/(153+17r/2)+pT+18U/(18+r).
\]
* At a fresh four-input merger of sizes \(5,5,6\) or \(4,6,6\) use \(w=0.66G\). The [exposure calculation](../../PRICE-THE-SIX-20261215-001/price/exposure.md) works unchanged. Its terminal six price in units of \(G\) is sufficient since \(U/G\le5/2\). Its other bounds and nonnegative recursion for reaching the last mixed group can only improve with faster expiration.

The three second-service classes give the following average continuation prices, conditional on the third service and including preparation charges still live there:
\[
 y=(6c+40d+45(bT+l))/91,\quad
 o=(30c+36(w+pT)+24e+3T+U)/91,\quad
 z=(33(w+pT)+3e+55d)/91.
\]
For instance the 45 cases invoke the second private price averaged over every pair. The earlier exception bill plus \(H_3(15y+6o+24z)/45\) is less than \(2.714<T\).

## Six coupled to a remaining predicate

Use the [two-factor phases](../../PRICE-THE-SIX-20261215-001/factors/proof.md). Charge one for a first fixing payment. If the six fixes first, the expected stock passed to \(G\) is at most \(3/4\) by the old nonnegative bound, as earlier expiration can only decrease it.

If the other factor fixes first, use reserves in units of \(T\) before the first, before the second and at registration of the second private service
\[
  a_0=1,\qquad a_1=17/10\ge a,\qquad a_2=b+28/(28+r).
\]
Registration is at the draw of the second pair when all 45 are equally priced, with sufficient prior budget for any residual horizon from the start of the phase. It pays the whole possible later six account \(b\) in average, plus a possible restart. The restart needs a touch among fourteen or the specified two singletons, at rate at most 28. The two-singleton wait itself costs at most \(4/(4+r)\) in units of a fresh phase. At the first two stages the reserve inequalities are
\[
 h[(h-1)(a_{i+1}-a_i)-8(a_i-1)]\le r a_i(h+3)
 \quad ((i,h)=(0,6),(1,10)).
\]
These are the extremal cases of a four-name other factor. Larger factors decrease the private rate and increase the crossing rate relative to it. Thus \(U\) costs at most \(1+T+3G/4=28/5\). This closes the induction. Increasing the horizon proves the discounted count over the entire process.
