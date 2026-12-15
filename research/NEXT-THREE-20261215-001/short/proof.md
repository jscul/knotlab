# How many later payments are necessary?

**Standard statement.** Grow freely from the eight-name knot, drawing an eligible name uniformly and then a legal partner uniformly. At deterministic rank \(n\) let \(N=8+4n\), \(S_n\) be the whole available relation up to renaming, \(B_n\) the multiset of all permission-part sizes, and \(F_H\) the next \(H\) payments with correspondence only among the names on this later list. In particular an opening name can occur only once as a later payer. The future observations do not give the initial family assignments.

Write \(\alpha=0.87382233467\ldots,\ a=1/\alpha,\ \theta=\alpha/(2+\alpha)\). Set
\[
               \rho=1-\frac{1-\theta}{2+a}=0.7786738891\ldots .
\]
For any fixed \(c>0\), achieving \(I(S_n;F_H\mid B_n)\ge c n^\theta\) requires
\[
                  H=\Omega_c\!\left(
                  N^{\rho}/(\log N)^{(3+4a)/(2+a)}\right).
\]
The logarithmic exponent here is \(2.40987019\ldots\). In particular any horizon \(N^\delta\) of fixed exponent \(\delta<\rho\) gives \(o(n^\theta)\) bits. More generally at a fixed \(0<\delta<1\) and \(H\le N^\delta\), the information is
\[
        O_{\delta,\eta}\!\left(\log N+
                 N^{\,1-(1-\delta)(2+a)+\eta}\right)
                   \quad\hbox{for every }\eta>0.
\]
At each \(\delta<1-1/(2+a)=0.6819740\ldots\), it is \(O_\delta(\log N)\). These bounds concern mutual information. They do not exclude a particular binary question from having a detectable answer at two payments.

**Nearest comparison.** A [direct anonymous encoding](../../PAY-THE-FAMILY-20261215-001/controls/check.md#an-upper-bound-for-very-short-anonymous-reports) which charges one repeated name gives the smaller necessary power \(0.652031\ldots\) for the stated polynomial rate. The same rate is proved sufficient after [\(18N\) unrestricted payments](../../PAY-THE-FAMILY-20261215-001/early/linear.md). Our upper bound uses anonymity of opening names, the full competition at each service, exchangeability of the interleaving of opening families, and the natural distribution of their sizes and physical descriptions.

## Conditional allocation and the missing assignments

Order the parts by size and permute identifiers independently and uniformly within each tie, for the proof. Given the vector of their sizes \(s_i\), the chance of serving family \(i\) on the next draw is \((s_i+4j_i)/(N+4j)\), where \(j_i\) of the first \(j\) draws served it. This remains true when many daughters have formed. Conditional on a family service, the local ranked law has the same two-stage drawing within its entire current family. The random choices of these local paths may be taken independent between families at a fixed physical opening, and independent of the allocation. The list of sizes in this ordering is known given \(B_n\). Thus allocating \(H\) draws provides a count vector \(J\) independent of \(S_n\) conditional on \(B_n\). For the integer falling and rising factorials, multiplication of the urn probabilities gives
\[
 E[(J_i)_{\underline k}\mid B_n]
      =(H)_{\underline k}
         \frac{(s_i/4)^{\overline k}}{(N/4)^{\overline k}}
      \le [h(s_i+4k)]^k,\qquad h=H/N .
\]
One can derive the equality by summing the ordered choices of \(k\) positions, since all allocation words with the same counts have equal probability. [Family allocation under the unchanged drawing](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md#why-a-finite-list-of-limiting-values-has-a-joint-density)

**Only disclose the counts.** Conditional on them, all interleavings of the local lists are equiprobable, independently of the physical opening and of the local paths. Consequently the separately anonymous global observation can be generated from the multiset of local tapes with no family names. Assign independent uniformly interleaved positions to these tapes and replace each local fresh slot by the corresponding global issue and slot. Each opening payer becomes an unused old placeholder. If the drawing order of the two payers is retained, its orientation conditional on the unordered named pair is a fresh fair coin because either ordering has the same physical price. That convention adds no information about the opening. Fresh slots may be indexed in their own birth for the upper comparison. Permuting entire tapes of equal length changes no output law here. In particular, a histogram of tapes of each short length suffices across *all* small sizes together, even if their laws differed greatly. The actual observation needs no physical family type. Disclosing the actual ordered allocation with its size identifiers would lose this argument.

For an upper bound use that histogram on small families defined below. Also supply the full local tapes of longer-observed small families and the individually indexed local tapes of large families. This gives at least as much information as \(F_H\) by the construction above. The cost of the two small-family disclosures may be bounded by their entropies given \(B_n,J\). The cost of the large tapes can instead be bounded relative to a state-independent reference law, **without** conditioning them on the small outputs. Indeed \(I(S;X,Y\mid B,J)\le I(S;Y\mid B,J)+H(X\mid B,J)\) for \(X\) the two small disclosures. For \(Y\) the vector of large tapes, give the complete named physical prefix and the random ordering inside ties to the source. The average relative entropy to any product of reference laws for \(Y\) conditional on \(B,J\) is then an upper bound on \(I(S;Y\mid B,J)\). The physical local tapes are independent given this prefix, ordering and \(J\), so the relative entropies add. This argument permits arbitrary correlations between the types of parts in the actual opening.

## Only the two-recent outcomes need the costly price

A reference for a family of known size \(s\) and length \(J\) chooses a uniform unordered pair among all \(s+4j\) family names at each local draw \(j+1\), then issues six. Forget the identities of opening payers in both the actual and reference observations. At any common observed prefix, \(m=s+4j\) and the set of \(r\le6j\) surviving recent slots are known. One actual recent slot pays with marginal \(2/m\), whatever the hidden state. Denote by \(d\) the probability that both payers are recent at the next step. For \(j\le s/(8L)\) and \(L\) large, \(r/m<1/4\). The actual probability of seeing only the recent slot \(i\) is at most \(2/m\); the reference value is \((2/m)(m-r)/(m-1)\). Summing the positive relative-entropy terms of these singletons costs at most \(C(r/m)^2\). For the old–old outcome its actual probability is \(1-2r/m+d\), by the known marginals. Its reference probability has this same form with \(d\) replaced by \(d_0=r(r-1)/[m(m-1)]\), and is at least \(1/2\). Thus its positive contribution is at most \(C d\). Each two-recent outcome has reference mass \(2/[m(m-1)]\), so together these contribute at most \(C d\log N\) whenever \(H\le N\). This proves a bound \(C[(r/m)^2+d\log N]\) bits for the step. At all other prefixes the crude bound \(C\log(N+2)\) per service follows from the same positive reference mass bound for every possible observation. The reference is an encoding comparison; it never chooses an actual physical payment.

By the [large-part calculation](branches.md), on a good opening the expected actual \(d\) at service \(j+1\) is at most \(CL^2j^2/s^2+O_D(N^{-D})\), for \(1\le j\le s/(8L)\), with \(L=C_D\lceil\log(N+2)\rceil\). No second appointment has been prescribed. Relative entropy of a *projected* step also obeys the estimate after averaging its hidden physical history, by convexity. First fix \(B_n,J\) and the physical past, take this expectation over the local histories, then average the counts and the opening. At \(j=0\) the projected step is deterministic in both laws. The bad-opening probability is \(O_D(N^{-D})\) under the natural prior and even there all tapes together cost \(O(H\log N)\). For any fixed \(\delta_1<1\), on \(H\le N^{\delta_1}\) and \(s\) bounded below by a fixed power of \(N\), the probability that any such \(J>s/(8L)\) is \(O_D(N^{-D})\) uniformly given \(B_n\). Indeed the displayed factorial moments with a sufficiently large *fixed* \(k\) give \(\Pr(J>s/(8L))\le(C_k hL)^k\), and there are at most \(N\) parts. Fix the powers and \(D\) before using these cutoffs.

Since \(\sum_{j=0}^{J-1}j^2=(J)_{\underline3}/3+(J)_{\underline2}/2\), the mean cost for a large part, apart from the globally charged exceptional events, is bounded by \(C L^2\log N\,(h^3s+h^2)\) after averaging its count. The constant uses only \(s\ge2\). Use the [expected size-tail theorem](../../MANY-VISITS-20261215-001/information/size-entropy.md) for all parts. At threshold \(t\ge1\) it bounds the expected number of parts \(s>t\) by \(CN t^{-a}\); summing that bound gives expected total population in them at most \(C' N t^{1-a}\), since \(a>1\). The total large-tape information is at most
\[
       C N\log^3 N\,\{h^3 t^{1-a}+h^2 t^{-a}\}+o(1).             \tag{1}
\]
This uses a predetermined \(t\) and retains all competitors and all exceptional costs.

## Paying for the short tapes and the tails

For every small family \(s\le t\) with \(J<K\), record just the histogram of its canonical tape together with its length among all such small families. A length-\(j\) tape has at most \((6j+1)^{2j}\) possible encodings by its two payer slots, each indicating old or an earlier issue slot. This overcounts the anonymous outcome and allows a deterministic convention on ordering each paid pair. Hence the histogram costs at most \(K(6K+1)^{2K}\lceil\log_2(N+1)\rceil\) bits. The exceptional small families of \(J\ge K\) can have their tapes individually indexed since their identifiers and lengths already follow from \(J,B_n\). Each uses at most \(C J\log(N+2)\) bits. Since \(J\mathbf1_{J\ge K}\le K\binom{J}{K}\), the sum of their expected costs is at most
\[
         C N K\log(N+2) \left(\frac{e h(t+4K)}{K}\right)^K.      \tag{2}
\]
This bounds the full contribution without discarding any service schedule.

For the fixed-power theorem use monotonicity in \(H\) and set \(H=\lfloor N^\delta\rfloor\). Take \(t=N^{1-\delta-\varepsilon}\), where \(\varepsilon>0\) is small enough that \(t\) is a positive power. Take \(K\) fixed sufficiently large after \(\varepsilon,\delta\). Then (2) tends to zero and the histogram costs \(O_{\varepsilon,\delta}(\log N)\). Equation (1) is \(O(\log^3 N\,N^{1-(1-\delta)(2+a)+a\varepsilon})\). This proves the second statement by taking \(a\varepsilon<\eta\) and absorbing logarithms. In particular the order is at most logarithmic below the displayed smaller exponent.

For the stated logarithmic accuracy at \(\rho\), it suffices by monotonicity to work between \(H=N^{\rho-\varepsilon_0}\) and \(N^{\rho+\varepsilon_0}<N\) for one fixed sufficiently small \(\varepsilon_0>0\). Take \(t=h^{-1}(\log N)^{-4}\), and \(K=\lfloor(3/20)\log N/\log\log N\rfloor\). Here \(t\) is a positive power up to logarithms, so all large-part cutoffs apply. The histogram costs \(N^{3/10+o(1)}\). In (2), \(h(t+4K)=(\log N)^{-4}(1+o(1))\), so its cost is \(N^{1-5(3/20)+o(1)}=N^{1/4+o(1)}\). Both are \(o(n^\theta)\). Equation (1) is at most \(C N h^{2+a}\log^{3+4a}N+o(1)\). Solving for \(H\) to carry \(c n^\theta\) gives the asserted necessity. No source distribution was placed on the types beyond the unrestricted prior from the knot.

## Scope and recovery

For a list of \(k\) independent fair questions about \(S_n\) conditional on \(B_n\), estimating their answers at average bit error \(e<1/2\) requires at least \(k[1-h_2(e)]\) conditional bits, by the binary entropy bound and subadditivity. In particular polynomially many such answers cannot be recovered with a fixed average advantage from \(N^\delta\) payments for \(\delta<0.6819740\ldots\). The argument does not assert that these specific fair questions exist in every opening or that an inaccessible earlier cause can be recovered from the present. A [same-rank two-opening test](control.md) gives a binary statistical distinction in order \(s^{2/3}\) unrestricted draws from a supplied size-\(s\) opening. The same calculation shows why the large-family reference costs order \((k^3/s^2)\log k\) in \(k\) draws on ordinary parts with a positive share of triples. This can occur on genuinely continuing ordinary parts; it does not supply a natural-prior information lower bound at that horizon. The quantitative spread between the necessary horizon here and \(18N\) remains open.
