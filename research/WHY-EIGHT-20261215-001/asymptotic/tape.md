# Reading a continuing part from anonymous payments

This lemma concerns the living-sibling process in the [registered comparison](../design.md). At each birth a uniform name chooses a uniform other name in its part. Every payment spends two and issues six in the continuing part. When a hit leaves exactly two siblings, both separate as a part of size two. A double on three leaves one in the continuing part. Distinct parts never join. The observation is the same finite payment record as in [the replacement paper](../../../publication/knotlab/notes/what-survives-complete-replacement/what_survives_complete_replacement.tex). In particular no part, old group, origin, or intervening payment is disclosed.

Write \(N_j=8+4j\), \(M=N_m\), and \(\tau_j=\sum_{t=m}^{j-1}1/N_t\). Use the first ranks \(r_1,r_2\) where \(\tau\) reaches \(1,17/16\), respectively. Both are in the next \(18M\) payments since \(\sum_{j=m}^{m+18M-1}1/N_j\ge (\log 73)/4>17/16\). Put \(h=\tau_{r_2}-\tau_{r_1}\), which tends to \(1/16\).

## Constructing a large collection

Use the [original collection measurement](../../PAY-THE-FAMILY-20261215-001/early/bundles.md). Start at \(m\) without any registered names. A collection consists of entire visible groups of size three through six, each from one issue. If both inputs are unregistered, start a collection with the new six. If the payment touches one or two different registered groups, shorten each participating registered group by one, discard a two-name remainder and add the new six to the collection. Combine the two participating collections if distinct. If the payment uses two from the same registered group, discard that group and start a separate collection with the fresh six. Delete empty collections. These operations use only issue slots seen on the tape, later payments of those slots and the deterministic cut ranks. Emptying and replacing a single group within its collection counts as one operation.

Every collection is within a single actual part. Induct on the payments. A registered group is the entire living remainder of one issue. On a cross, its only possible departure is precisely the two-name remainder that is discarded. On a double, the rule discards the whole participating group whether its survivors stay or leave. All other registered groups in the acting part stay, and the six issue in that part. When a part of size two pays it starts with no registered group. This proves the induction, including double hits leaving either one or two. Each part's continuing size rises by \(4-2d\) on its service, where \(d\le2\) is the number of detached pairs. It never falls.

**Collection lemma.** Conditional on any state at \(m\) and any part of size \(s\) there, its continuation at \(r_1\) contains a collection of size at least \(s/32\) with probability tending to one as \(s\to\infty\), uniformly over the state's composition. No assumption on the number of sibling groups at \(m\) enters this bound.

For the proof, let \(c_j\ge s\) be the size of this continuation. Let \(u_j\) be its unregistered count, \(g_j=c_j-u_j\) its registered count, and \(g_{jl}\) its separate registered collection sizes. On a payment from a single registered group, at most four unregistered survivors are added. Such payments on the continuing part have conditional probability at most

\[
 \frac{\sum_{H}|H|(|H|-1)}{N_j(c_j-1)}
 \le \frac{5g_j}{N_j(c_j-1)}\le \frac{10}{N_j},
\]

the sum ranging over its registered groups. Every unregistered name in this part is either an unspent opening name or one of those discarded survivors. A two-name remainder of a singly hit triple leaves the part. The total number \(J\) of such same-group doubles through \(r_2\) is \(O_p(1)\) by its bounded conditional mean summed over the window. These and the following probability bounds are conditional on the state at \(m\).

Let \(Y_j\) count the original \(s\) names still unspent anywhere and \(q_j=\prod_{t=m}^{j-1}(1-2/N_t)\). Every living name pays next with probability \(2/N_j\). Thus \(Y_j/q_j\) is a martingale starting at \(s\), with conditional expected sum of squared increments \(O(s)\) through \(r_2\). Indeed a single decrement is in \(\{0,1,2\}\), its second moment is at most \(4Y_j/N_j\), and \(q_j\) stays bounded below. The martingale maximal inequality and \(q_j=e^{-2\tau_j}(1+O(1/M))\) give, uniformly through \(r_2\),

\[
 u_j\le Y_j+4J\le s e^{-2\tau_j}+O_p(\sqrt{s}+1).
\]

Let \(K_j\) be the number of registered collections on this one continuation. A cross between different collections reduces it by one. An unregistered pair increases it by one. A same-group double may increase it by one. All other payments preserve it. Therefore

\[
 N_j\mathbb E_j[\Delta K_j]
 \le\frac{u_j(u_j-1)-g_j^2+\sum_l g_{jl}^2}{c_j-1}+10.
\]

While all \(g_{jl}<s/16\), the right side is bounded by \(2u_j-c_j+(s/16)c_j/(c_j-1)+10\). Here \((u(u-1)-g^2)/(c-1)=2u-c+(u-c)/(c-1)\le 2u-c\). Since \(c_j\ge s\), the term from the largest collection is at most \((s/16)(1+O(1/s))\). The compensated count has fluctuations \(O_p(\sqrt{s})\) through this window. Its squared increments are bounded in expectation by the service probability \(c_j/N_j\). All descendants of the target have total size \(T_j\) with \(T_j/N_j\) a martingale starting at \(s/M\), because a service of those descendants adds four to their total. Thus the expected sum of these variance bounds over at most \(18M\) payments is at most \(18s\).

If the largest collection stayed below \(s/16\) through \(r_1\), summing the drift and its compensated error from \(K_m=0\) would give

\[
 K_{r_1}\le s\left[\int_0^1 (2e^{-2t}-1)\,dt+1/16\right]
              +O_p(\sqrt{s}+1)
       =s(-e^{-2}+1/16)+O_p(\sqrt{s}+1).
\]

The deterministic sum differs from the integral by \(O(1/M)\) in the brackets. The negative coefficient and \(K_{r_1}\ge0\) force a collection of size at least \(s/16\) to occur with probability tending to one. Follow it, including any merger. A cross removes at most three registered names per input and adds six, so it cannot reduce this collection. A same-group double can reduce it by at most six, and only the \(J=O_p(1)\) payments counted above can do so. Every detached child has size two and carries none of the still-registered groups. This proves the \(s/32\) claim.

## Measuring every rival at once

Set \(b=\lfloor\kappa n^\theta\rfloor\), \(A=((m+2)/(b+2))^\alpha\) and \(w=((n+2)/(b+2))^{-\alpha/2}\), where the positive constants \(\alpha,\theta=\alpha/(2+\alpha)\) are those of the comparison. Fix \(\eta>0\). At \(r_1\) retain every collection of size \(g_0\ge\eta A\). Follow each separately, appending the fresh six on a cross touching any of its groups, shortening its participating groups, and dropping pairs. On a double in one of its own groups discard that group and omit the fresh six. With no own group touched, do nothing. As above its registered names continue within its one true part. Discard a probe if its current size \(g_j\) falls below \(g_0/2\) or below two. A specified retained probe with \(g_0\to\infty\) has failure probability \(o(1)\), uniformly given its state at \(r_1\), by the conditional mean bound on same-group doubles. Distinct probes may overlap later. Their seeds at \(r_1\) are disjoint.

Through \(r_2\) add \(1/[g_j(g_j-1)]\) to a score \(D\) whenever both inputs belonged to this probe immediately before the payment. Write \(d\) for the sum of \(1/[N_j(c_j-1)]\) over its active times. The conditional probability of such an internal payment is exactly \(g_j(g_j-1)/[N_j(c_j-1)]\). Consequently \(D-d\) is centered and, conditional on the entire probe-start history,

\[
 \mathbb E[(D-d)^2\mid\mathcal F_{r_1}]
 \le \sum_{j=r_1}^{r_2-1}\frac{C_\eta}{N_j A^3}
 \le C'_\eta A^{-3}.
\]

This uses \(c_j\ge g_j\ge g_0/2\) while active, so the bound includes the stopping event. The disjoint seeds give at most \(N_{r_1}/(\eta A)\le C_\eta(m+2)/A\) retained probes deterministically. Summing the squared error bounds gives

\[
 \max_{\rm retained}|D-d|=O_p\!\left(\frac{\sqrt{m+2}}{A^2}\right)
                       =o_p(w/A).
\]

The final estimate follows from \((m+2)/(w^2 A^2)\asymp (m+2)^{1-2\alpha}((n+2)(b+2))^\alpha=o(1)\) for \(m/(n+2)^3\to\infty\). Indeed \(b=O(n^{1/3})\), \(\alpha>0.87\), and already at \(m\asymp n^3\) the exponent is at most \(3-(14/3)\alpha<0\). All estimates include all parts, with arbitrary sizes, numbers of probes, and dependence. The same rank restriction makes a simultaneous \(O_p(\sqrt{m+2})\) error in the true sizes \(o_p(w A)\).

For a completed probe the estimate is \(h/D\), discarded when \(D=0\). Its true target is \(h/d=\mathcal H(c-1)\), the weighted harmonic mean over the probe window using the deterministic weights \((1/N_j)/h\). For any fixed \(0<v<V\), every retained, completed estimate in \([vA,VA]\) corresponds, with a simultaneous \(o_p(wA)\) absolute error, to a true harmonic mean in an enlarged positive compact interval times \(A\). In fact \(h/D\le VA\) forces \(D\ge h/(VA)\), and uniform reciprocal accuracy forces \(d\ge h/(2VA)\). The bound on \(|h/D-h/d|\) follows by inversion. Conversely a completed probe whose true harmonic mean is in the original compact gives such an accurate estimate and \(D>0\) with probability tending to one on the uniform event. This direction supplies the actual signal. The first direction prevents a much larger part from reporting a spurious signal in the searched interval.

## Using the size prediction from the sibling process

The interface to the separate part-growth proof is explicit. Suppose every true continuation represented at \(r_1\) has a limiting size \(\Lambda\) in units \((j+2)^\alpha\), and throughout \([r_1,r_2)\) its actual size differs from \(\Lambda(j+2)^\alpha\) by a simultaneous \(o_p(wA)\). All true harmonics in the searched compact then differ from \(\mathcal H(\Lambda(j+2)^\alpha)\) by \(o_p(wA)\), uniformly. To see this even without an upper bound on all part sizes, the smooth prediction varies by at most the fixed factor \(((r_2+2)/(r_1+2))^\alpha\). A harmonic mean in the compact forces some actual value at least \(vA\) and one at most \(VA\), up to fixed enlargements. The uniform size error therefore puts the entire smooth curve and the true curve in an enlarged positive compact times \(A\). Reciprocal, averaging and inverse now have a uniformly bounded composite Lipschitz constant in the size units. Subtracting one from the true sizes also costs \(o(wA)\).

For \(G_m=\mathcal H(((j+2)/(m+2))^\alpha)\), each such reported value \((h/D)/(G_m A)\) therefore approximates a true \((b+2)^\alpha\Lambda\) with simultaneous error \(o_p(w)\). The deterministic factor \(G_m\) stays between fixed positive bounds. Conversely, if the target continuation has \(s_m\ge c A\) at \(m\) with high probability and its predicted value lies strictly inside the searched compact, the collection lemma with \(\eta<c/32\) gives at least one completed probe reading it at that precision. When this is applied to one of the opening's conditional sign tests, any charged exceptional event may be bounded marginally first and divided by the fixed positive flag probability afterward. Choosing a target collection for this proof confers no choice on the observer.

The actual report consists of one occupied/not-occupied bit for each equal cell of the fixed compact, of width at most \(\xi w\) and count \(\lceil(V-v)/(\xi w)\rceil\), for fixed \(\xi>0\). The count is \(O(n^\theta)\). Neither an exact limiting value nor a hidden identifier enters this computation. The simultaneous estimate says that a rival occupied cell can defeat a sign reading only if there is a true rival limiting size within the corresponding \(O(w)\) neighborhood, with the rounding tolerance included. Several reports on the target itself incur the same uniform error. The supply of opening signs, their prediction and the probability of such a limiting-size collision are separate obligations of the complete information theorem. A report near a cell endpoint need not occupy the same cell as its limiting value.

## Check by a second register

There is a simpler register specific to the sibling process. When a covered group is hit, keep all its living remainder except for an empty group or a just-detached pair, retaining even a singleton from a double on three. Combine the collections touched and add the new six on every such payment, including a same-group double. Register an entirely new issue on two unregistered inputs. A payment then costs at most three registered names per single hit, or at most four for two hits in one group. Each touched collection or their merger gains at least as many names as it loses. On the continuing part every unregistered name is now one of the original \(s\). The drift formula for \(K\) holds with equality and the additive 10 removed. Individual probes never fall below their starting sizes, so the same measurement proof works without a loss threshold. The main argument above uses the conservative register common to both models to keep the treatment of the two payment tapes identical.

As a finite check of the two updates, take one collection with groups of three and four, another with six, and unregistered groups of three, five and one. Summing the change in collection count over all 231 unordered payments gives \(+3\) for the conservative register and \(-6\) for the second one. Their difference is the nine internal pairs of the first collection's two groups. A mutation that kept a double-hit four's two survivors inside the acting part failed on all six such pairs. This checks the transition arithmetic on a test inventory and supplies no assumption about how often that inventory occurs.
