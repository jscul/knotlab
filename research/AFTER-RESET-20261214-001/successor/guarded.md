# Many guarded starting roles and the whole distribution at retirement

The two starting roles in the [first comparison](proof.md) have different kinds of surroundings. Here every starting role is an issue in a condition of the same form, as in the [earlier four-role observation](../../CROSSED-RETURN-20261214-001/marked/roles.md). Only the size of its guarded collection differs. We compare their entire distributions of **new local marked relations** at the first unrestricted retirement, and then condition on the new unmarked part. This test can distinguish variation in the probability of reaching a part from variation in the role inside that very part.

## One common host

Fix \(k\ge4\). At the seed grow \(k+M\) intact ordinary sixes and \(2(k+M-2)\) ordinary triples. In each of \(k\) selected sixes use the two doubles, cross, and \(n_i=2i\) internal expansion crosses of the [previous construction](proof.md). Redeem all \(k\) original pairs, choosing their order so that the issue \(G_i\) of interest is newest. There is a single matching of the complete physical relations, including all \(k\) guards, by assigning each redeemed issue to the two old names that paid for it. Including the overall parity and ordinary mixing, the only added conditions are

\[
       p(G_i)=0\ \text{or}\ p(V_i)=0,\qquad v_i=|V_i|=16+8i.
\]

One complete part contains all \(4k^2+32k-12+12M\) names. At the seed the specified tape has \(k^2+8k-5+3M\) payments, each of price \(2/[(8+4j)(7+4j)]\) after \(j\) earlier ones. These finite preparations can be supplied. Everything from the cut to the scored retirement is unrestricted. The additional ordinary stock can be made using the same single seed.

Write \(E\) for a separate mixed even six and \(P(E,\cdot)\) for its full first-retirement law, including the new mark. Write \(D_i^M\) for this law starting with \(G_i\) in the prepared host. Define \(d_i=v_i+6\) and \(\alpha_i=v_i/d_i\). For any integer \(L\ge32\) below \(W_0=6M+2k-4\), we have the estimate in total variation

\[
  \left\|D_i^M-\big[\alpha_i P(E,\cdot)+(1-\alpha_i)\delta_E\big]\right\|_{\rm TV}
       \le \epsilon_i=
       2^{-(W_0-L+1)/2}+\frac{d_i-1}{3L+d_i-1}+\frac{9}{3L-7}.       \tag{1}
\]

## All first touches compete

Until the first hit of \(A=G_i\cup V_i\), track the \(M\) ordinary full sixes and all the ordinary exterior triples, using their actual updates from the [preceding proof](proof.md#a-lower-bound-from-the-ordinary-six-through-every-possible-wait). Their initial sum of group sizes minus two per group is \(W_0\). Write \(h\) for their combined parity. With an arbitrary predicate \(F\) on the remaining names \(e\), the relevant whole missing relation has the form

\[
 M(G_i)\prod_{J\subset V_i}M(J)\, [p(G_i)=0\ \text{or}\ p(V_i)=0]
        \prod_{S\,\mathrm{tracked}}M(S)\,F\big(p(G_i)+p(V_i)+h,e\big),
\]

where \(J\) ranges over the specified ordinary groups of \(V_i\). This form persists through all draws avoiding \(A\). In a double of one tracked group, remove it from the collection and keep the exact new condition on its remainder and its receipt among \(e\). For all crosses the usual shortened mixing conditions and combined parity suffice. Separated factors can be projected away. While \(W\ge L\), each member of \(A\) can flip with one tracked name while the other tracked groups fit the required sum. Use \(p(G_i)=0\) for a flip in a body group, and \(p(V_i)=0\) for a flip in \(G_i\). Both parities of each untouched queried group admit a mixed-tail choice. Thus the whole \(A\) lies in the same part as at least \(3L/2\) tracked names.

At a hit of \(A\) with current part size \(a\), the fraction internal to its \(d_i\) names is \((d_i-1)/(2a-d_i-1)\). Since \(a\ge d_i+3L/2\), this gives the middle error term in (1) up to exit. Conditional on a hit paying exactly one member of \(A\), that member is uniform on \(A\). This holds at every possible pre-hit cut, regardless of the prior waits or the other payment options. There are two resulting cases.

* If it pays from \(V_i\), the two completions toggle its parity with \(G_i\) fixed. They force \(G_i\) even. The six names are untouched and any mixed even word substitutes, so their part becomes \(E\). Their next passive mark has exactly \(P(E,\cdot)\), allowing every outside service.
* If it pays from \(G_i\), the two completions toggle its parity with \(V_i\) fixed. They force \(V_i\) even. The five remaining originals must mix and become ordinary tracked names together with the new mixed six. To see this if the other payer \(y\) lies among \(e\), write \(R\) for the five and \(U\) for the new issue. The old assignments obey \(x+y=1+p(U)\). Substituting \(b=x+p(R)+h\) in the two required evaluations of \(F\) leaves a predicate on \(p(R)+h+p(U)\) and the remaining exterior. If \(y\) is tracked, its shortened group must also mix and the same combined parity results directly. In this case a shortened triple leaves a separate opposite pair. All the old tracked groups, after their usual update, still share one collective total with \(R\) and \(U\). Through the next three hits of \(R\), at sizes \(5,4,3\), the chance of a spoiling double before exit is at most \((4+3+2)/(3L-7)\). Three singles yield the separate opposite pair and its compulsory \(E\) at retirement.

The chance of ever exiting during the entire observation is at most the first term of (1). Before the first touch apply the ordinary updates to the tracked collection. At a cross from \(G_i\) add the residual five as well as the receipt. If the outside payer was untracked, this only increases the collection. If it was tracked, the usual update at that cross already credits the shortened group and the receipt, and adding the five further increases \(W\). Stop when the observed case is settled. The stopped \(2^{-W/2}\) bound remains valid throughout. At an initial internal hit of \(A\) one may stop immediately with its weight charged to the middle error. Thus the three errors do not require a lower bound conditional on a successful infinite stock.

For an explicit coupling, at the first external crossing of \(A\) before any charged early failure, the exact chance that its payer is in \(V_i\) is \(\alpha_i\). If an internal hit or earlier exit prevents this comparison, assign an independent coin with the same probability to the comparison process. Conditional on the \(V_i\) outcome, sample the exact \(P(E,\cdot)\) future from that local part when available. Conditional on the \(G_i\) outcome, the comparison gives \(E\). The two processes agree except on the three charged events. This proves (1) for the full new marked state, including all elapsed work before observing it and discarding the elapsed times from the observation.

## Distinguishable whole returns and a limit on the within-part distinction

Take \(L=3M\) and let the ordinary stock grow with the \(k\) guarded sizes fixed. The errors tend uniformly to zero. If \(q=P(E,\{E\})\), the limiting separate-even probability for role \(i\) is \(1-\alpha_i(1-q)\), where \(1-q\ge2/1365\) by the concrete three-double return to eighteen. Thus, for every finite \(k\), **all \(k\) previous roles give different first-retirement laws in one sufficiently large finite matched start**. A wholly explicit stock criterion is

\[
       2\max_i\epsilon_i < \frac{2}{1365}
                   \frac{48}{(v_{k-1}+6)(v_k+6)}.
\]

The last fraction is the smallest difference of successive \(\alpha_i\)'s. For example \(k=4, M=10^6,L=3\cdot10^6\) meets this criterion by direct substitution. This is a proof using finite formulas. It requires no simulation of the large host. As elsewhere, it permits a different finite preparation for each \(k\).

These same roles recur in the unrestricted passive succession from one seed. At any passive return to \(E\), use the [last-single construction](../../CROSSED-RETURN-20261214-001/marked/roles.md#two-actual-passive-replacements-from-one-six) with \(k+M\) full groups. Expand the ordinary groups while the old six still has one original name. Its final payment issues \(S_*\) in the required ordinary stock. Use \(S_*\) as one of the \(k\) guarded groups, with the desired expansion count, and redeem its last two names last. The result is the specified previous role in exactly two passive replacements. There are \(m=k^2+8k+3M-3\) paid family births through that point. The first five use a complete part, then one separate even six competes without being used. With \(F_j=6+4j\), the price of a single such named tape on the family clock is

\[
       p=\prod_{j=0}^4\frac{2}{F_j(F_j-1)}
             \prod_{j=5}^{m-1}\frac{2}{F_j(F_j-7)}>0.
\]

The separate six competes at each subsequent preparation payment. After the observation its own services are free and the marked part follows the autonomous law (1). From every finite observed history the probability of a separate even six at exactly two more passive replacements is at least \(\delta=32/765765\). Thus each selected role has unconditional probability at least \(\delta p\) at the end of any four-generation block. Iterating on disjoint blocks gives infinitely many occurrences almost surely for each finite \(k\) and each of its roles. One may also append the following free retirement. At sufficiently large stock for fixed \(k\), both outcomes of the even-six test have positive probability in each role, by (1), \(q\ge24/455\) and \(1-q\ge2/1365\). Their actual realizations therefore recur too. [Uniform return bounds](../../CROSSED-RETURN-20261214-001/marked/passive.md)

At each fixed generation \(t\ge4\) this also gives positive predictive information about a **mark-free** next event after the whole old unmarked part is specified. Let \(d>0\) be the difference of even-six probabilities between two such roles and \(b=\delta p\). Each role has unconditional probability at least \(b\). Whatever their common unmarked host's average predicted probability, the sum of its two squared differences from those probabilities is at least \(d^2/2\). The binary relative entropy in bits is at least \(2/\ln 2\) times the squared difference, by its second derivative in the first probability and zero value and slope at equality. Hence \(I(R_t;\,\mathbf1_{\{H_{t+1}=E\}}\mid H_t)\ge b d^2/\ln 2\), where \(H\) is the unmarked local part and \(R\) its marked six. The later event can be scored without any ancestor labels or waits. This lower bound also holds in the stationary local law. [Earlier information test using the current mark at the next draw](../../CROSSED-RETURN-20261214-001/review/information.md)

For every *fixed* unmarked successor host \(H\ne E\) with \(h=P(E,H)>0\), the limiting distribution of its marked role **given that host** is exactly \(P(E,\cdot\mid H)\) in all \(k\) cases. The reason is that the whole limiting mass on \(H\) comes from the \(\alpha_iP(E,\cdot)\) term, and \(\alpha_i\) cancels on conditioning. At finite stock the discrepancy in total variation from that common law is at most \(2\epsilon_i/(\alpha_i h-\epsilon_i)\) when the denominator is positive. On \(E\) only one marked role is possible. Fixed hosts outside this limiting support have mass at most \(\epsilon_i\).

One can state the limitation also across rare hosts. Given the unmarked host, sample a marked role from the common conditional law above, choosing an arbitrary role if the host has no limiting mass. This defines one probability kernel \(T\) from hosts to marked states. Write \(D_{i,0}^M\) for the actual unmarked marginal. Since every limiting mixture is exactly recovered by applying \(T\) to its own hosts, contraction and the triangle inequality give

\[
                     \|D_i^M-D_{i,0}^M T\|_{\rm TV}\le 2\epsilon_i.
\]

Consequently this construction makes many unconditional laws distinct while the mean within-host discrepancy approaches zero. A finite within-host difference can still occur in the paths covered by the error terms. No claim of exact conditional equality at finite stock follows. [Small common hosts and literal treatments](../panels/check.md)
