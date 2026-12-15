# One finite observation amid all competitors

Use the [local rules](models.md), [global count](scale.md), [growth estimates](growth.md) and [opening choices](opening.md). The variables used for proving that the observation succeeds are distinct from its inputs. At m we erase all records, including all relationships, from the later observer's access. Write \(N_j=8+4j,\ M=N_m,\ L=(m+2)/(b+2),\ w=((n+2)/(b+2))^{-\alpha/2}\).

## The questions on the tape

Start an empty register at m. Use the group and collection updates of clause 1 of the [design](design.md) on the incoming slots. An earlier payer is always an unregistered placeholder. Set \(\tau_j=\sum_{l=m}^{j-1}1/N_l\). Let \(r_0,r_1,r_2\) first reach \(1/2,1,17/16\) respectively. All fit in the given \(18M\) payments because \(\log(73)/4>17/16\). Let \(h=\tau_{r_2}-\tau_{r_1}\).

At \(r_1\) take every collection of size \(g_0\ge\eta_0 S L^\alpha\), where S is the fixed large size in the opening proof. Follow each separately. Shorten singly hit groups, dropping their pairs, and add the new six for every payment with a single hit. For a double in one followed group drop that group without adding the issue. Ignore payments not touching the followed groups. Discard an estimate if its count \(g_j\) falls below \(g_0/2\) or below two. For each retained collection, use
\[
 R=\sum_{j=r_1}^{r_2-1}\frac{\mathbf1\{\text{both payers tracked by this collection}\}}{g_j(g_j-1)},\quad
 \mathcal H(f)=h\Big/\sum_{j=r_1}^{r_2-1}\frac{1}{N_j f_j},\quad
 G_m=\mathcal H\!\left(\left(\frac{j+2}{m+2}\right)^\alpha\right).
\]
Discard zero scores. Form the number \((h/R)/(G_mL^\alpha)\). The output is one occupancy bit per fixed interval in the [opening proof](opening.md), the same intervals for every history. No part label, midpoint, record of an earlier payment, latent variable or fitted forecast enters this computation. Each score is rational on a finite tape and can equivalently be classified by integer comparisons against fixed cutoffs precomputed for these ranks. Numbers below concern accuracy of the proof, not precision supplied by an observer.

## Why a useful reading appears

We detail the transfer of [the original measurement](../PAY-THE-FAMILY-20261215-001/early/bundles.md) since arbitrary splits could invalidate a claim based only on the activity of the largest part. Fix a good rank-n opening and its distinguished collection in a part of size s. Let \(P=P_{n,m}\) as in (6) of [the growth proof](growth.md). Its rank-m size \(s'=c_m\) is comparable to \(Ps\). The probability of failure of the precision bound can be set to \(1/64\) or any smaller constant before the sign cutoff is fixed. On the reached large size range outside that failure the growth proof and its stopped estimates give \(o_{\Pr}(s')\) outside names uniformly over the window. Explicitly sum (2) there at threshold \(\epsilon Ps\), for any fixed \(\epsilon>0\), allowing the previously charged exit. The narrow tracked groups remain together.

Through the window, uniformly up to \(o_{\Pr}(s')\), the size curve is given by the nonnegative products \(T_{n,j}\) of the four-count matrix acting on the opening counts, followed by \(\ell^\top\). From any rank j to k later in the window the products multiply the left weight exactly by \(P_{j,k}=(1+o(1))e^{\lambda(\tau_k-\tau_j)}\). As \(i/10\le a_i\le i/6\), this gives \(c_j\ge3.2s'\) on \([r_0,r_2]\) and \(c_j\ge0.58 e^{3(\tau_j-\tau_{r_0})} c_{r_0}\) there with probability tending to one. Indeed \(0.6 e^{\lambda/2}>3.2\). All sizes in the window are \(O(s')\) in the same ranges. For these relative estimates one can use the stopped estimates in (6) at arbitrary fixed confidence and send the relative tolerance to zero. This does not condition any transition on future success.

All unregistered names now in that part either were present there at m or survived a registered double there. No other part can rejoin. A dropped two leaves separately. A double involving one visible group has conditional probability at most \(6/N_j\) in that part, so only \(O_{\Pr}(1)\) such draws occur there through \(r_2\), counted up to any stop. The number of the original \(s'\) names still anywhere at \(r_0\) has conditional mean at most \(s'e^{-1}\) and variance at most \(2s'\). Indeed at count x the next decrement lies in \(\{0,1,2\}\), has mean \(2x/N_j\) and second moment at most twice its mean. Telescope the expected decrements in the variance recursion, dropping contractions. Thus throughout \([r_0,r_2]\) the registered count g in the part is at least \(7c_j/8\) apart from vanishing errors.

Let \(g_l\) be the separate visible collection sizes in this part. When \(\max g_l<c_j/8\), the rate per \(1/N_j\) of meetings reducing their number by merging is
\((g^2-\sum_l g_l^2)/(c_j-1)\). The rate of potential increases is at most \((c_j-g)(c_j-g-1)/(c_j-1)+6\). Their difference exceeds \(0.6 c_j\) for large \(c_j\). Track these two indicators until leaving the stated ranges or forming a large collection. A further division only decreases the count. Their compensated sums have standard deviation \(O(\sqrt{s'})\) from the bound on the sum of service probabilities while stopped in the ranges. Starting with at most \(c_{r_0}/3\) collections, the predicted decrease if none reached the threshold by \(r_1\) is at least
\[
 (0.6\cdot0.58\int_0^{1/2}e^{3u}\,du-o(1))c_{r_0}>0.4c_{r_0}.
\]
So a large collection appears with probability tending to one. Crosses do not decrease its count. On each same-group double it can lose at most six. It stays in the target since all other children together contain at most the outside names and a bounded number of just released or untracked names. Thus a visible collection of size at least \(s'/32\) is present at \(r_1\). Take the fixed \(\eta_0\) small enough, using \(s'\asymp S L^\alpha\) on the good ranges.

## The price of an error

For a probe, just before a payment, the joint-hit probability is \(g_j(g_j-1)/[N_j(c_j-1)]\) using the current size of its containing part. Conditional on the information at \(r_1\), the stopped error in R about its sum of conditional means has variance at most \(C h/g_0^3\). This follows by summing \(1/[N_j(c_j-1)g_j(g_j-1)]\) with \(c_j\ge g_j\ge g_0/2\) before stopping. For the useful probes in the target \(g_0\asymp s'\), the expected-order score is bounded below by a constant over \(s'\), and counts do not stop except at vanishing cost by the preceding double bound. Every retained probe in this target stays in it. There are boundedly many there by disjointness at \(r_1\). Hence all these estimates \(h/R\) differ from \(\mathcal H(c_j-1)\) by \(O_{\Pr}(\sqrt{s'})\). This error is \(o_{\Pr}(P\sqrt s)\), since \(m/n\to\infty\). In scaled units it is \(o_{\Pr,S}(w)\). No analogous accuracy is required of estimates from outside the target.

## Why arbitrary outside reports seldom obscure a chosen sign

The qualification here is under uniform first name and uniform partner, and is **marginal per available index**. Use the [earlier three-cut method](../PAY-THE-FAMILY-20261215-001/early/linear-matching.md#comparing-with-arbitrary-reports-from-every-other-family). The [centered estimate](growth.md) controls all smaller descendants of this family at once except for the charged \(O(1/(\varepsilon^2 S))\) cost. The [choice of constants](opening.md) keeps them below the cutoff. We must still include every other family.

Condition on the prefix supplying the k starts at b. A family begun with v names is selected with probability equal to its current mass fraction, and each selection adds four. For initial shapes \(a_i=v_i/4\), \(A=\sum a_i=b+2\), the probability of any particular sequence with counts \(j_i\) is \(\prod_i(a_i)_{j_i}/(A)_{\sum j_i}\), by multiplying the prices, with rising factorials. Equivalently draw independent unit-scale gammas of shapes \(a_i\), divide by their sum and sample with these probabilities. Integrating the gamma densities after separating their sum gives that same product. Conditional on family allocations their internal paths are independent with the prescribed local draws, including their internal competitions. In particular, this explains the allocation used in the [opening proof](opening.md).

For the selected family of size S, let \(J\) count its turns up to m from b and put \(r=S/4\). On the large-probability ranges of the opening proof, its target's scaled harmonic size is
\[
 \frac{\mathcal H(c_j-1)}{G_m L^\alpha}
       = U\left(\frac{J+r}{L}\right)^\alpha+o_{\Pr,S}(w).               \tag{1}
\]
Here U depends only on the full independent path in internal turn order. On the good event it lies in a fixed compact positive interval for fixed S. To see (1), use the gamma shares. On compact ranges with \(J\asymp_S L\), the binomial maximal inequality gives
\[
 J_j+r=(J+r)\frac{j+2}{m+2}+O_{\Pr,S}(\sqrt L)
\]
uniformly from m through \(r_2\). The shift from b costs \(O_{\Pr,S}(1)\) on these ranges. The local error in (5) of the growth proof is \(O_{\Pr,S}(L^{\alpha/2})\). The additional power-law error is \(O_{\Pr,S}(L^{\alpha-1/2})\), smaller since \(\alpha<1\). Take the harmonic mean on comparable positive ranges and scale. The resulting error \(O_{\Pr,S}(L^{-\alpha/2})\) is \(o_{\Pr,S}(w)\). All errors on failure of compactness or of the local good event are priced separately. No gamma density is conditioned on a sign.

The expected number of eligible collections in the **entire** observation is \(O_S(b)\) by [the convex bound](scale.md). For a fixed allowance after S and the supply constant have been chosen, keep at most \(R_*=C_S b\) candidates in each exterior pile in the following proof, by decreasing initial count then by local order. On more candidates charge the event as a failure. Markov's inequality makes this charge arbitrarily small even after dividing by the fixed positive supply probability. This truncation is never applied to the actual output.

Split all families besides the target into two piles, each of total initial shape at least \(c_S b\), distributing the other selected starts between them. Against one pile retain the other as a reserve, then reverse. Here is a direct check of the conditioning cost. Independently in each family draw a terminal negative binomial of shape \(a_i\) and parameter \(p=A/(r_2+2)\), with mass
\[
 f_a(z)=\frac{\Gamma(a+z)}{\Gamma(a)z!}p^a(1-p)^z.
\]
Split each total by a multinomial with the three fixed proportions \((m-b,r_1-m,r_2-r_1)/(r_2-b)\). Condition the column sums to be those three numerators. Multiplying these masses and cancelling common factors gives the exact allocation law above at the three cuts. A pile can compute its own retained list of reports using these counts and its internal ordered paths alone. Its scores use no ranks within a column, since h is deterministic and every increment of R uses only the visible counts just before its own payment. Ties in selecting the list are resolved within the pile.

For completeness the probability multiplier on the selected family and one pile is the probability of the residual column counts in the reserve divided by the probability of the three totals before conditioning. Write \(T=r_2-b\). The reserve total is at least \(c'_S T\) except at cost \(o(1)\) in the true law, by the gamma share variance and conditional binomial variance. In that range the multiplier is bounded. Indeed \(f_A(T)\asymp \sqrt A/T\), and \(\max_z f_a(z)=O_S(\sqrt A/T)\) for reserve shape \(a\asymp_S A\). These follow by Stirling's bounds at T and the mode \(\lfloor(a-1)(1-p)/p\rfloor\) from the successive mass ratio, since \(p\to0\) and \(A\to\infty\). Equivalently at \(z\asymp a/p\) the prefactor is of order \(\sqrt a/z\) and the exponential term is at most one, equal to one at the total's mean. The three proportions tend to strictly positive constants, so the multinomial mass at the total means is of order \(1/T\) and any reserve mass at such a large reserve count is at most \(C_S/T\), again by Stirling or maximizing at integer modes. This proves the required uniform bound.

In the independent construction fix the compared pile's reports and the target's entire local path. By thinning, J has negative binomial law of shape r and parameter \(1/L\), independent of both. Its largest atom is \(O_S(1/L)\) by the same mode formula or the bound \(\Gamma(r+z)/z!\le C_r(1+z)^{r-1}\). On the compact ranges the derivative in J of the right side of (1) without its error is at least \(c_S/L\). A match within \(C'_S w\) to any one of the compared pile's reports therefore costs at most \(C''_S(w+1/L)\). Apply the bounded multiplier to the union over its truncated list, and reverse the piles. In the actual law the exterior match probability costs at most
\[
                   C_S b(w+1/L)
\]
plus the chosen error allowances. This is an unconditional price on the intersection with any flag after restricting to the supply event. It is not a price obtained by revealing competitors' signs. Since \(bw=O(\kappa^{1+\alpha/2})\) and \(b/L=o(1)\), choose \(\kappa\) last. This makes the charge as small as needed compared with the positive conditional flag probability.
