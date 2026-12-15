# What follows from the stronger local rules?

**Standard statement.** A sufficient class of growing exchangeable partitions with internal structure has polynomial conditional mutual information between an anonymous present and a finite later sequence of paid pairs, even after conditioning on every present part size and on complete turnover.

**Nearest known result.** The [logical proof](../COUNT-DOUBLES-20261215-001/remote/proof.md) and [sibling proof](../WHY-EIGHT-20261215-001/asymptotic/proof.md) concern two specified transitions. Their four-count calculation, interchange, payment reader and separation of competing readings guide the proof. We derive the conclusion from the [single-payment conditions](models.md), using neither a specific update after doubles nor eventual success of a designated part in every history. A convex estimate controls competing reports directly. The class includes the withheld rule. The weaker shared experiment has [counterexamples](controls.md).

## Statement

For each law in that class start once with eight. Let \(S_n\) be its full anonymous present and \(B_n\) the unordered part sizes with multiplicities. At fixed \(m\ge n\) let \(F_m\) be the [prescribed finite tape](design.md) and E the event that every name at n has been spent by m. Put
\[
 \alpha=\lambda/4,\quad \lambda^4+30\lambda^3+272\lambda^2+288\lambda-5760=0,\qquad
 \lambda>0,\quad \theta=\frac{\alpha}{2+\alpha}=0.30406275\ldots .
\]
Then along every deterministic \(m/(n+2)^3\to\infty\), for all sufficiently large n a function \(Y\) of the tape and ranks with at most \(C n^\theta\) output bits satisfies
\[
 I(S_n;F_m\mid B_n,E=1)\ \ge\ I(S_n;Y\mid B_n,E=1)\ \ge\ c n^\theta.
\]
Constants are positive and may depend on the law. For any fixed finite selection of laws the reports can be concatenated on exactly the same input tape with this same order of bits. There is no law identifier in the tape. The theorem gives a sufficient lower bound, with no claim to optimality.

## Proof

Write \(b=\lfloor\kappa n^\theta\rfloor,\ l_j=(j+2)/(b+2),\ w=l_n^{-\alpha/2}\). A [free early cut](scale.md) provides \(k=\lfloor e_S b\rfloor\) families of a suitably large fixed size S with probability bounded below independently of n. The [centered growth estimate](growth.md) proves that a single large collection can dominate its own family with high conditional probability. The same calculation controls its prediction error following any good opening. The [opening proof](opening.md) constructs fair orientations by altering which representative paid alongside a triple, on histories that actually occur. One outcome has groups of three and six, the other four and five. Both leave nine names and identical outside records. The opening's part sizes cannot see this change. But the later growth weight changes by
\[
 a_4+a_5-a_3-a_6>0.04.
\]
The positive weight is a consequence of how single hits shorten a group and eventually make a separate pair. The effect of doubles on the ordinary count drift is bounded by their price per part. This explains why the lower bound can persist when double responses change.

Let C disclose the covered prefix through n and the good-index and sign-magnitude flags in that proof. On a good index \(i\) with \(M_i\) successes, let \(K_i\) count the orientations with the six representative spent. Before flagging, conditional on the covered history, these counts are independent fair binomials. A flag uses only
\(u\sqrt{M_i}\le |K_i-M_i/2|\le 2u\sqrt{M_i}\)
for a fixed large u. Given C, let X record the sign at flagged indices and zero at all others. Its conditional entropy equals the expected flag count f, which is at least \(p_{\rm sup,S} p_f k\) with both constants positive, setting all signs to zero on insufficient supply. No flags, signs, names or midpoints go into the observer's questions.

Use the [finite observation](observation.md). Divide the fixed compact interval there into equal cells of width at most one fourth of the guaranteed scaled separation \(c_*\sqrt S\, w\), using the minimum such number. Ask only which cells are occupied. There are \(O_S(1/w)=O_{S,\kappa}(n^\theta)\) bits. In the proof only, at a flagged index choose the occupied cell center nearest its conditional midpoint, and take its side of the midpoint as the sign. Set a fixed default for a tie or no report. At a correct target, all its reports are on the correct side with room for rounding and at least one is present. Other reports cannot interfere unless within \(O_S(w)\) of the true scaled target value. This is the event priced in the observation proof.

More explicitly, the conditional precision failure given a complete flagged prefix costs at most \(1/64\) per such flag. Tape errors tend to zero, since \(m/n\to\infty\). The within-family and allocation range failures can be made less than \(p_f/32\) per index conditional on supply by fixing the tolerance and then S as in the [order of constants](opening.md#uniform-flag-prices-and-the-order-of-constants). No factor inversely proportional to the chance of making S is used in choosing S. With S now fixed, take the exterior truncation constant sufficiently large relative to the supply probability, then \(\kappa\) sufficiently small, making all exterior failure charges together less than \(p_f/32\) conditional on supply for large n. Indeed \(bw=O(\kappa^{1+\alpha/2})\). These are marginal bounds for a selected index. They need not hold after fixing any other signs. Summing gives at most \(f/4\) expected wrong flagged answers for all large n.

Conditional subadditivity of entropy, the binary error bound and concavity of binary entropy \(h_2\) give
\[
 I(X;Y\mid C)\ge f[1-h_2(1/4)].
\]
To see the error bound directly, given C and Y only the vector of errors is needed to reconstruct X. Sum its one-bit conditional entropies over flagged positions and average with weights proportional to the probability of each flag. This argument never gives the other signs to a decoder. A single parity of many signs would fail precisely that stronger requirement on independent marginal readings.

It remains to enforce actual replacement. Every name present has payment probability \(2/N_j\) at each step while living. Thus with \(p=\Pr(E)\) we have
\(1-p\le 4(n+2)^{3/2}/\sqrt{m+2}=o(1)\)
by a product bound and a union over the opening. Splitting the conditional information according to E gives
\[
 p I(X;Y\mid C,E=1)
 \ge I(X;Y\mid C)-h_2(1-p)-(1-p)k .
\]
Here \(k\) bounds the remaining conditional entropy of X even on failure, since C specifies which entries are flags. Finally C includes \(B_n\), and conditional on \(S_n\) the joint law of \((Y,E)\) is independent of the prefix through n. This holds on anonymous states by equivariance and because E treats **all** opening members identically. Consequently
\[
 I(S_n;Y\mid B_n,E=1)\ge I(X;Y\mid C,E=1).
\]
Indeed first adjoin the prefix to the left input at zero cost, then use the chain rule for C and X. This proves the claim, since \(k\asymp n^\theta\). E is not supplied to the observer, and the report does not need to detect it.

**Limits.** The same class proof addresses the specified replacement regime and disclosure of all opening part sizes. The separate exact future-limit grant proved for the two original laws is not assumed here and has not been extended to every kernel. The finite checks distinguish individual observation laws. No individual causal line, independent reality of a model, or physical order is inferred.
