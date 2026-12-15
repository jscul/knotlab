# A positive average cost on every long causal line with arbitrary waits

Fix one reached loss in an actual part of size \(s_0\), with the standard uniform first name and uniform partner. For a direct link \((h,f)\) put

\[
 T(h,f)=\sum_{j\le g}\frac1{c_j-1},
\]

where \(g\) is the rank of \(f\) in the subsequent services of the **whole** family of \(h\), and \(c_j\) is the size of the actual part paying there. Include successful and unsuccessful draws in all sisters. No service cap is imposed. Almost surely the infimum over all length-\(d\) causal paths from the source satisfies

\[
 \liminf_{d\to\infty}\frac1d\inf_{\pi:\,|\pi|=d}\sum_{(h,f)\in\pi}T(h,f)
 \ \ge\ \frac{\log(48/25)}{75}>0.00869.
\]

An empty infimum is infinite. This is a necessary condition for all actual hindsight paths, independent of how often a successful change might also save another watch. The directed links use actual single changes, retaining every required payer. [Whole-family accumulated cost](../../COUNT-DOUBLES-20261215-001/audit/exposure.md) [Supplier count](../../COUNT-DOUBLES-20261215-001/payments/count.md)

## Independent thresholds on the unchanged history

Give each physical payment a separate exponential random variable of mean \(u\), independent of every physical draw. Reveal its value \(U_h\) only if the loss is reached. Admit a link from that source in the auxiliary experiment only if its cost through the proposed target is at most \(U_h\). Expose the actual paying part before choosing its pair. An unaffordable service ends that source's eligibility before its pair is exposed. Other sources and all physical growth continue. Admission and the choice of which watch was saved are now decided at the observed pair. Use one flag per reached payment.

Up to any finite cut let \(A\) count admitted payments with an affordable restored watch involving a newly released clean opposite pair, \(B\) the other admitted payments, and \(D\) the eligible first doubles on the physical comparison tape in affordable parts. The [rank bound](doubles.md) implies \(B\le I+D\), \(I=s_0/2-1\). For an increasing observable overcount one may charge *all* first doubles before the fourth single in these parts. At a given draw \(A\) and \(D\) cannot both increment. A double pays two slots of the same physical issue, whereas a clean fourth uses precisely one slot of that issue and one of another. Conditional on the paying part, one candidate ready to complete contributes a probability at most \(6/(c-1)\), and the double contributes at most \(5/(c-1)\). Every admitted \(A\) has an affordable parent that touched one of its first three singles. A parent counted in \(A\) has at most one prospective fourth left and other parents have at most two. This is the only allocation of future candidates used below.

## A one-weight check

Write \(p\) for the conditional probability of an \(A\) or \(D\) increment after revealing the part and all previously opened budgets. The two events are disjoint. The cumulative sum of these conditional probabilities is at most \(17\sum_h U_h\), where the sum is over the reached sources whose budgets have been sampled. For each paying part sum the candidate hazards of the open parents covering it, and charge the one possible double hazard to one such parent. Each parent's charged reciprocal costs are at most its own threshold. This is a pathwise inequality for the compensator. In particular the number of simultaneously open ancestors can be unbounded.

On a pair reveal use the multiplicative factor \(z^{\Delta A+\Delta D}\exp[-(z-1)p]\). Its conditional mean is at most one by \(1+x\le e^x\). At each budget reveal also multiply by \(\exp[17(z-1)U_h]/M\), with \(M=(1-17u(z-1))^{-1}\). This second conditional mean is one. The combined product, unchanged at the choice of part, is a nonnegative supermartingale on the successive three kinds of reveals. This combines the two estimates at each observed rank without any conditional independence claim about the completed list of sources.

Stop immediately before revealing the budget of the \(d\)-th newly admitted loss. Exactly \(d\) budgets, including the root, have then been revealed. On reaching this stop \(A+D\ge d-I\). The positive budget exponent covers the entire negative compensator, giving product at least \(z^{-I}(z/M)^d\). Stop first at a finite physical rank and then let the rank increase. Thus

\[
 \Pr_{\mathrm{joint}}(\text{at least }d\text{ admissions})\le z^I(M/z)^d .
\]

With \(u=1/102,z=7/2\) the ratio is \(M/z=24/49\). On a physical tape admitting any length-\(d\) witness with total cost at most \(cd\), choose the first such finite witness in a deterministic enumeration. This choice uses only the physical tape. All its sources have distinct preassigned thresholds. Conditional on the tape, the chance each threshold covers its link is exactly \(\exp[-\sum T/u]\ge e^{-cd/u}\). On this event all its losses have been admitted, even if another explanation reached one first. Consequently the actual probability of such a path decays exponentially for every \(c<\log(49/24)/102\). Summability and countably many increasing choices of \(c\) give the corresponding liminf.

## A stronger explicit constant

At the pair reveal use \(z_A^{\Delta A}z_D^{\Delta D}\) and its exponential compensator with increment \((z_A-1)p_A+(z_D-1)p_D\), using the two conditional probabilities separately. A source of type \(i\) with at most \(l_i\) eligible nominees can cover its share by \(k_i U_h\), with

\[
 k_i=6l_i(z_A-1)+5(z_D-1),\qquad l_A=1,\quad l_B=2.
\]

Each opened budget is sampled after the source type has been determined. Compensate its positive exponential by \(M_i=(1-uk_i)^{-1}\). Use \(l=2\) for the root. Stop after also sampling the budget of the \(d\)-th newly reached payment. Its entire budget only enlarges the upper compensation. The product at the stop is at least

\[
 \frac{(z_A/M_A)^A(z_D/M_B)^B}{M_Bz_D^{I}}.
\]

Use \(u=1/75, z_A=3, z_D=4\). Then \(k_A=27,k_B=39\) and both ratios equal \(48/25\). Applying the same physical-path test proves the stated average bound. More generally any positive parameters for which both \(uk_i<1\) and both ratios exceed one give \(u\log\min(z_A/M_A,z_D/M_B)\). The displayed rational choice suffices without optimizing this expression.

## Exact hazards instead of reciprocal menu size

For a source \(h\) one can instead sum the conditional probability \(q_{h,j}\), at each actual service \(j\) after choosing its part, of an eligible first double or a fourth single of **any still possible nominated group for that source**. Take all physical candidate groups from the payers at \(h\). Remove a candidate after it is physically completed or spoiled. Its status is determined on the original history independently of the random budgets, the assigning parent and any failed rival tests. Count a cross completing both nominees only once. The double indicator includes all physically eligible suppliers issued since the fixed root, including suppliers already present at the birth of \(h\). If it is easier to observe, include all eligible suppliers from the full tape. Using the exact hazard sum as the budget cost gives \(p\le\sum_{h\ \mathrm{open}}q_{h,j}\) in place of the coefficient 17. With \(u=1/6,z=7/2\), the same proof gives a lower mean exact-hazard sum \(\log(49/24)/6\). It can assign zero to a sister draw while retaining that draw in the physical replay.

There is a more selective version for separate observations of doubles and an individual restored clean candidate. At each reached source draw three independent exponential budgets of common mean \(u\). The first covers the upper conditional hazard of first doubles in the source's entire family. One budget per candidate covers its own conditional fourth hazard, up to and including its first physical completion. Permit a genuine outside-pair watch with just its double budget, and a genuine watch on a new clean pair when both the double budget and the budget of its responsible candidate suffice. When several witnesses are possible, the path may choose one at each link after seeing the physical history. Classify a new loss as \(A\) if one affordable restored clean watch exists. If classified \(B\), its successful outside-pair watch supplies the two additional parts for the rank bound. The summed compensator is bounded by all three budgets per reached source. Drawing dummy budgets for missing candidates gives the uniform upper moment \(M=(1-u(z-1))^{-3}\). A physically selected path needs the double charge plus only the single matched candidate charge on its clean-watch links. Therefore its average of those charges has liminf at least \(u\log[z(1-u(z-1))^3]\) whenever the expression is positive. For instance \(u=1/12,z=3\) give \(\log(125/72)/12\). Replacing the fourth probabilities by their larger \(-\log(1-p)\) gives the same necessary lower bound. This version still charges competing work in each whole family and does not permit choosing which unrelated double opportunities to omit after seeing their outcomes.
