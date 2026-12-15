# Independent checks of the shorter anonymous observation

## Untouched names and the limit of the full certificate

At an opening with N names, mark any s of them in the proof. Let X count the marked names still untouched at each subsequent birth. At rank j of the continuation put Nⱼ=N+4j. An available name pays with probability 2/Nⱼ, whether it is chosen first or as partner, because its permission part is complete. If Y is the number of marked names used in the next draw, then E[Y | past]=2X/Nⱼ and Y²≤2Y. Write q=1−2/Nⱼ. The conditional variance decomposition gives

\[
 \operatorname{Var}(X_{j+1})\le q^2\operatorname{Var}(X_j)+(4/N_j)E X_j,
 \qquad E X_{j+1}=qE X_j.
\]

Since Nⱼ≥8, induction gives Var X≤4 E X. At the deterministic horizon H the mean is s times the product of the q's, of order s√(N/(N+4H)) with uniform constants by summing logarithms. Hence Pr(X=0)≤4/E X, and Pr(X>0)≥E X/(E X+4) by the second moment inequality. The upper bound Pr(X>0)≤E X completes the touch-all threshold. It occurs on scale Ns² for growing s, and touching every name with probability tending to one requires H/(Ns²) to tend to infinity.

An untouched opening name is an odd singleton of the observed tape's original pieces. Complementing the full viable tuple changes its entry, so the full pin certificate cannot yet hold. At H=o(N³) the full certificate therefore has success probability tending to zero. A local procedure requiring every name of one opening part of size s pays the corresponding touch bound Ns². This is a necessary condition for those procedures. It is insufficient to guarantee the full certificate and places no lower bound on reading a particular feature of the opening. [Pin criterion and clock](../../KEEP-THE-BLOCK-20261215-001/scale/clock.md)

## A two-payment distinction before any pin is possible

The same four payments from the seed, (1,2), (3,9), (4,10), (5,15), have full probability 1/42,134,400. At the next draw compare (6,11) and (6,21), each with probability 1/276 from that cut. Both yield a pair and a part of 26, with complete permission menus matched by the fixed surviving-name correspondence 11→21 from the six-partner history to the four-partner history. Use only the anonymous event that both payers in the *second observed* birth belong to the six issued by the first observed birth after this opening. This event uses correspondence within the observed tape. It has no access to the opening names.

If the first issue lies in a part of size c, its 15 internal pairs are all available. The event has conditional probability 30/[32(c−1)], with every part competing on the second draw. The literal replay covered all 326 legal first pairs at each opening using 16 classes under checked permutations of same-issue survivors.

| Fifth payment | Mass of c=6 | Mass of c=28 | Mass of c=30 | Anonymous event probability |
|---|---:|---:|---:|---:|
| Triple meets four | 2/25 | 69/350 | 253/350 | 5507/121800 |
| Triple meets six | 1/14 | 0 | 13/14 | 141/3248 |

The difference is 439/243600, giving positive conditional information at this finite rank even after the opening sizes are given. A single observed birth has the same anonymous form at either opening, two original payers and one fresh six. Two observed births leave at least 24 opening names untouched, so a full pin is impossible throughout this test. The matched choices are supplied only for the two reachable openings. All later draws in the event are unrestricted. The pilot ran in 0.04 seconds and 17,556 KiB peak. The complete replay took 0.06 seconds and 18,576 KiB, with a 2 GiB cap and 15-second timeout. [Literal code](two_draws.py) [Exact results](two_draws.json)

For any later deterministic opening rank, redeem the common pair and grow only within its now-independent family up to the cut, using the same legal choices on both sides. Every finite such preparation has positive probability, with identical prices for the added work. The two main parts still have size 26. Payments in the prepared exterior contribute equally to the event. The terms from the main part change only by the common denominators of the first and second global prices. At roster N the event difference is therefore the displayed fraction multiplied by 28·32/[N(N+4)]. This proves a positive anonymous difference at every rank n≥5. The probability cost of selecting those openings prevents this argument from giving a growing information bound with two payments.

## An upper bound for very short anonymous reports

The two payers of the jth relative draw can be encoded by payer position, starting j=0. For each slot record either that its name was present at the opening, or the earlier issue and issuing slot of that name. Original opening names each pay once, so their anonymous identities are recovered just by giving the successive opening slots new distinct placeholders. The issued slots have deterministic identities from the later birth order. The ordered code determines the anonymous tape, even if the record itself gives an unordered paid pair.

Both payer slots have uniform marginals on the current roster by completeness of permission parts. The probability p of a previously issued name in either slot is at most 6j/(N+4j). For j≥1 its slot entropy is at most \(h_2(p)+p\log_2(6j)\le p\log_2(6ej/p)\). The right side is increasing up to the stated upper bound on p, giving at most \([6j/(N+4j)]\log_2(e(N+4j))\). Slot entropy at j=0 is zero. Subadditivity across slots gives

\[
 I(S_n;F_H\mid B_n)\le H(F_H)\le
 \frac{6H(H-1)}{N}\log_2(e(N+4H)).
\]

This bound is on the actual anonymous observation. It implies vanishing information when \(H=o(\sqrt{N/\log N})\), despite the positive two-draw difference at each finite rank. The touch-all obstruction to pinning uses a different threshold and answers a different question.

## Certifying a selected part without identifying it in the report

For each piece of the observed tape select the terminal factor at sum one if both input sums are raw available, and at zero otherwise. The chosen sum in an odd piece is viable by complementing a full witness. The chosen sum in an even flexible piece is viable by the physical exclusion of a forced zero there. Thus each chosen piece factor has some viable full tuple which extends it, even when the separate choices are jointly impossible. Every meeting in that piece's chosen factor is a two-letter flip preserving its sum. Holding one exterior of the witnessing tuple fixed extends both words to the actual missing relation. Consequently the connected components of such meetings in each piece refine the actual permission parts. Unknown opening names are harmless dummy singleton pieces. Neither the proof of refinement nor the anonymous output presumes that the product of the separately chosen piece factors is a viable whole state. [Piece factors and possible signs](../../KEEP-THE-BLOCK-20261215-001/futures/proof.md)

For an actual opening part i let uᵢ be the minimum word weight of its missing factor, and dᵢ its count of flexible raw pieces. Any viable input cube has weight as low as the number of ones in its tuple, so dᵢ≥uᵢ. At a hypothetical stage when every opening part pins, whole pin yields ∑dᵢ=N/4, while factorization gives ∑uᵢ=N/4. Thus dᵢ=uᵢ at every local pin, by hypothetically finishing the other parts independently. The qualitatively finite local pin test follows from the available merger of any varying piece and the finite number of original pieces. If an actual target part has not pinned yet, hypothetically pin every other opening part while leaving the target tape fixed. The whole-state affine witness estimate gives a viable affine subset of dimension at least dᵢ−uᵢ, since the other coordinates are forced. At least dᵢ−uᵢ+1 target coordinates must vary when this difference is positive, by fixed total parity. This is enough for the same decrease comparison as the whole certificate, with the target's size s in the initial prefactor and every global wait retained. Its failure probability is O(s²√(N/(N+4H))). The hypothetical extensions are for the proof and are never used as observations or as payments. [Whole affine estimate and rates](../../KEEP-THE-BLOCK-20261215-001/scale/clock.md)

Once the target pins, the separately read factors give its actual descendants exactly. At other opening parts, every putative part is contained in a true current part and can only be smaller. The expected total number of names in true parts at least size v is O(t v^(1−1/α)), by summing the earlier size-tail bound and using α<1. Dividing by v bounds the expected number of putative parts at least size v by O(t v^(−1/α)), hence O(b) at v of order (t/b)^α. A putative rival in the target's earlier family is smaller than or equal to some true rival. It is charged by the same relative gap to the true runner-up as before. [Actual size-tail bound](../../MANY-VISITS-20261215-001/information/size-entropy.md)

## Auditing the two observation cuts

At b let r=t−b and m=n−b. Give families independent negative-binomial terminal counts J with common parameter p=(b+2)/(t+2). Then thin each count independently to I by a binomial with probability ρ=m/r. Given ∑J=r and ∑I=m, the first m family choices conditional on all terminal totals have the same hypergeometric allocation as the actual interleaving. Local paths remain independent of allocations. Putative sizes for a pile of families depend on their local paths and the two counts alone. There is no cross-family join in this record, and relabelling births by local rank preserves those sizes.

For a target and one pile the conditioning density ratio is the product of the probabilities of the residual negative-binomial count and its thinned binomial count, divided by their counterparts for the whole roster at their means. The negative-binomial ratio is O(1) as in the one-cut proof, since the unseen pile has shape comparable to b. The binomial ratio is also O(1) on residual terminal count at least cr for fixed c>0, since its maximum mass and the denominator at mean both are on scale m^(−1/2). Choose c below the minimum proportional mean of a reserve among the selected piles. Its smaller-terminal-count event has probability o(1) under the actual law: the Dirichlet-multinomial variance is O(r+r²/b), while its mean is bounded below by a positive multiple of r. Take this marginal error outside the comparison. Under the independent construction the target's true leading size depends on its terminal count and local path alone. After fixing the latter, the earlier inverse-size bound can still charge a target negative-binomial atom per candidate count. The target's own early count need not be fixed to test this collision. [One-cut allocation and size inversion](../../MANY-VISITS-20261215-001/information/matching.md)

For b on the endpoint scale, take s*=(n/b)^α and H of order N(s*)⁴ with a large multiplier. On an opening size at most a fixed multiple of s*, the target's local certificate failure can be made arbitrarily small by that multiplier. The old conditional size precision stays valid. The final centered variance after normalization is O(s H/(N P_H²)), with H/(N P_H²)=O((s*)^(4−8α)), and the initial transverse term divided by P_H is negligible on these openings. This gives a sufficient local-certificate horizon on scale n^(1+8α/(2+α)). [Local-certificate proof](../early/proof.md)

The visible-probe proof obtains the same polynomial information rate at a linear horizon by estimating sizes through paid hits. [Independent linear audit](linear.md)
