# Many independent choices in the same continuing part

**Claim.** In the unchanged eight-name growth from one seed almost surely a continuing part admits order c independently switchable earlier matchings together, and order c actual draws each requiring two of them, in every sufficiently late registered window. Here c counts names in this part at window opening. The windows are fixed in advance. Actual partners are never selected by the test. These are fresh choices in successive windows. This alone gives no persistence of the old answers.

Use the [observation](../../../research/CHANGING-PARTNERS-20261219-001/usage.md), [mixed-group rule](../../../research/EIGHT-MAKERS-20261211-001/proof/identities.md), [observed launches and restarts](../../../research/EIGHT-MAKERS-20261211-001/names/proof.md) and [size theorem](../../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md). Track ordinary mixed groups of three through six with one total in their part and an arbitrary predicate on the rest. The tracking weight is the sum of group sizes less two per group. Launch at weight at least 41 and stop below 32. Failed attempts can be restarted by the stated rule, almost surely reaching a continuing launch. This uses no survival information to make a payment. All asymptotic statements below are simultaneous on the no-exit events of the countably many actual launches.

## A paid change with all other choices available

Write the initial triple as a,b,h and the six as d,E where E has five letters. The actual payments (a,d) and (b,h) issue X and Y. The matched replacements (a,h) and (b,d) spend the **same** names with the same first payers, leaving corresponding fresh slots. Crossing forces both remainders mixed since both old orientations must work on the same exterior. So b,h separate opposed. Their payment issues a mixed even six. Doubling first inside the triple likewise forces opposite payers, since some equal restoration would make the triple constant. The last triple name can then cross with d. The two outcomes have exchanged which of X,Y is isolated even. Before the third payment the whole change is a renaming.

After the same third payment on Y leaves four R and issues six U, use the common total on all names. Write r,u for the two signs. E must mix on both arms.

| History | Independent factor | In the continuing part |
|---|---|---|
| Actual | R,U mix and r+u=1 modulo two | E and X mix |
| Changed | X mixes and is even | E and U mix, and either R mixes or u=0 |

Indeed, in a mixed six the double requires R mixed when u=1. The old Y sign was r+1+u. At even old sign, u=0 already forces r odd. The changed R,U are active because mixed R allows either sign and single reversals within the two groups. All exterior offers still use the same arbitrary predicate and a flexible sign. By the complete-part theorem the two rows have a separate ten and a separate six respectively. In particular one fixed name of E can meet one fixed X name exactly on the actual setting. A name in another record's E works equally well. No external reserve is needed.

Every other paid draw up to the test avoids these retained original names and their issues. Restoration requirements on disjoint payment lists commute by quantifying over the same product of choices. Evaluate the exterior first, keeping its inherited total condition. For every simultaneous subset of changes the same supported exterior still works, since each mixed E alone can fit either sign. Terminal support proves the legality of **all** chronological prefixes, including the intervening draws. The argument restarts at the initial window opening for each subset still untouched. There is no requirement that a previously discarded record still switch.

For m ready records these tests give 2^m distinct vectors of legal answers. At q changes the continuing part grows by 4q, the number of separate tens falls by q and that of separate sixes rises by q. A uniform first payer lands in a ten with probability smaller by 10q/N. Exactly m+1 unmarked states remain since permutations identify changes of the same count. The whole number of missing words is multiplied by

    [30·30·(16·30+14·32) / (30·62·(6·32+8·30))]^q = (290/279)^q.

These counts use 15 words at **each** sign on E, so imposing any exterior total divides both counts by the same two. No constant restriction bound is assumed.

For an ordered pair in a part of size z the physical probability is 1/[N(z−1)]. Reversing its payer order preserves the price, words and all unordered later offers. A reversed initial crossing also allows an exchange (pair d with h first, b with a second, keeping first d and b). In that variant X remains active and Y becomes isolated, so this alone gives no switch. To obtain the original switch with d first one must change that supplied first role as well. Reversing only the order of the independent pair just exchanges b,h in the displayed construction. First prices in the registered comparison agree, second prices conditional on histories differ by a factor z−1 with z the changed active size, and third prices compare 5 with the new active partner count. Intervening prices can differ too. This is an independent choice of legal histories, with no claim of equal draw weight.

## Counts using the full roster

At global rank t write N=8+4t and C=C(t) for the continuing part size. For n a power of two write c=C(n) and s=t/n. Uniformly for 1≤s≤2 on survival, C/c tends to s^α in the sense of vanishing difference. Here c is asymptotic to a positive random multiple of n^α. The proved exponent α=λ/4 has 3<λ<3.5, the positive root of

    λ⁴+30λ³+272λ²+288λ−5760=0.

The polynomial is increasing there and has opposite signs at the endpoints. At n, group counts divided by c tend to pⱼ=vⱼ/Σ jvⱼ, with v₆=1 and vⱼ=2(j+1)vⱼ₊₁/(λ+2j) for j=5,4,3.

For a set of l names still in this part, the price of any touch is 2l/N−l(l−1)/[N(C−1)]. In a separate whole part of size l the price is l/N. Thus initial untouched triples and sixes divided by c tend in period one to pⱼ s^(−j/2). With counts T,H the registered initiation rate is 18TH/[N(C−1)]. Only the orientation with the triple first enters it.

Let b=5/4, d=3/2, e=7/4. Count eligible surviving records divided by c. Each active record protects eleven names in C and a separate family of size 2,6,10 in succession. Any touch retires the current stage. Only a touch in the right separate family in the appointed period counts as an advance. Thus scaled loss rates per unit s are 6/s,7/s,8/s, respectively, and the advancing rates are 1/(2s) and 3/(2s). These include retirement of the entire ten even when neither active group is used. At each boundary drop the records that did not advance. Solving y′+a y/s=input by multiplying by s^a gives the three successive endpoint limits

    h₁ = (9/2)p₃p₆ b^(−6) [b^(3/2−α)−1]/(3/2−α)
    h₂ = h₁ b^6 (d−b)/(2 d^7)
    h₃ = 3 h₂ d^7 (e−d)/(2 e^8).

For instance the input in period one is (9/2)p₃p₆ s^(−1−α−9/2). In period two the first-stage survivors are h₁(b/s)^6 before multiplying by their advance rate. The third period uses h₂(d/s)^7 in the same way. During period four the ready count K divided by c tends uniformly to h₃(e/s)^8. The exact chance of two different ready X's paying is 36K(K−1)/[N(C−1)] with both payer orders counted. The number of such births divided by c therefore tends to

    h₄ = 9 h₃² e^16 [e^(−16−α)−2^(−16−α)]/(16+α).

All four limits are positive. The [scalar evaluation](../../../research/CHANGING-PARTNERS-20261219-001/rates/results.txt) gives h₃ about 1.56×10⁻⁶ and h₄ about 7.11×10⁻¹³. These are limits per opening name for this strict record rule. They give no finite onset or forecast for an early run.

For the limit justification, count only up to launch exit. Every draw changes a bounded number of the counts by bounded amounts. After subtracting their conditional means the sums have expected squares O(n) on a window by orthogonality. The same bound holds when stopped on their first deviation by ε n^α. The resulting O(n^(1−2α)) probabilities are summable over powers of two. Taking countably many ε gives uniformly negligible errors divided by c on survival. Resetting at a period boundary just copies or discards counts. In each period the accumulated conditional means divided by c differ from the displayed integrals by o(1) at the limiting inputs. The touch correction for bounded l has order 1/(NC) per record. The coefficients converge uniformly, counts are bounded by constant multiples of c and the limiting right sides have bounded derivatives on these ranges. Successive errors are bounded by o(1) plus a constant times the sum of preceding errors divided by n. Iteration multiplies the uniform o(1) by at most (1+constant/n)^n. This also proves the initial untouched counts assertion by integrating their loss rates. No transition was conditioned on a future success.

## What was actually needed

At a counted draw changing either founding record now separates its own X, forbidding the **same** meeting. Changing both separates two distinct sixes. All other switches leave it legal. Every actual success spends an input of each product. A partner among the protected fives could instead have paid with another active group even on the switches. The counts concern a real permission at an identified payment. Joint necessity of its two inputs does not imply later necessity of their particular pairing, nor does a rival remain on that common list once it has refused.

[Independent proof using lower bounds](../../../research/CHANGING-PARTNERS-20261219-001/reviewB/report.md) · [finite replay](../../../research/CHANGING-PARTNERS-20261219-001/replayB/report.md).
