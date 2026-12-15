# A three-service price at a target size of 20

Under uniform eligible first name followed by uniform legal partner, the three-service account contracts at target size \(K=20\) with exceptional weight \(y=41/30\) and uniform factor \(249/250\). This uses the structural count of reached payments, its exclusion of unused terminal doubles, and its credit for additional source daughters. A clean payment is one with an eligible incoming comparison restoring a watch on a newly separated clean-fourth pair. Other reached losses are exceptional. The conditional price below covers every actual competing family draw. [Earlier all-routes argument](../../COUNT-DOUBLES-20261215-001/payments/proof.md) · [Current proof scope](../plan/main.md)

## Price the useful first doubles on turns one and two

Let \(s\) be the paying size of a reached source and \(M_j=s+4j\) its whole-family size before subsequent service \(j\). A necessary size for a contributing double on this service is \(L_j=K-4(3-j)\). The separately checked physical lemma gives no old loss on a first internal double with at least three original names still live. The ancestry count needs a double only if a future eligible loss lies in its descendants while an assignment of the double to an earlier live source remains. Thus the double is priced on turns one and two. At three live original names its first internal double also releases a separate mixed even six, whose part credit cancels the double credit. Pack only groups with four, five or six unspent names.

Write \(Q(c)\) for the largest directed-pair numerator from disjoint groups of those sizes, using at most \(c\) names. On a service of a part of size \(c\), the chance of a priced double is at most \(D_j(c)=\mathbf1_{c\ge L_j}Q(c)/[c(c-1)]\). The integer recurrence for \(Q\) maximizes the three choices of group size and allows unused names. At even \(c=6k,6k+2,6k+4\) its values are \(30k,30k,30k+12\), respectively. The greedy sixes attain these values, and the recurrence checks them by adding a 4, 5 or 6. Consequently \(Q(c)/[c(c-1)]\) decreases with even \(c\ge4\).

At service two the future double allowance of a part is \(F_2(c)=cD_2(c)/M_2\). At service one it is

\[
 F_1(c)=(1-c/M_1)F_2(c)+\frac{c}{M_1}
 \left[D_1(c)+\max_{\sum_i c_i=c+4}\sum_i F_2(c_i)\right] .
\]

Every \(c_i\) is even and at least two. The recurrence maximizes over every partition of the one acting part. It advances all other parts unchanged. Summing these allowances over actual parts bounds expected remaining double credit conditionally at each service. If some prospective fourths are observed in a part, reserve their known groups. A group of three supplies zero charged pairs. A group of four or five supplies at most its own directed pair count. Also reserve the source's intact issue of six when the observed prospective groups are in its part. Replace \(Q(c)\) by the sum of those marked groups' own charges and \(Q\) on the unassigned names. Use that saving on turn one and on turn two when that same part was not served on turn one. The saving is fixed by observed availability. It does not require the proposed double to succeed.

For an infinite tail starting at \(s_0\), put \(M=s_0+4\) and \(W(n)=\max_{\sum c_i=n}\sum_i c_iD_2(c_i)\). The conditional cost per current part weight \(c/M_1\) is

\[
 D_1(c)+D_2(c)+\frac{W(c+4)-(c+4)D_2(c)}{M_1+4}.
\]

For every \(s\ge s_0\) and even \(c\le M-2\), dropping a negative correction and replacing the denominator by \(M+4\) bounds this cost. For \(c\ge M\), use \(D_1(M)+D_2(L_2)\) by monotonicity. The old independent sum \(D_1(L_1)+D_2(L_2)\) is another bound and can replace the preceding maximum when smaller. This prices the infinitely many source sizes past the finite check.

## Price completing a prospective clean fourth

The possible fourths come from actual single payers of the source. Each prospective supplier still has three, four or five eligible names. They are together with the source's issue, as checked from the shared parity condition. There is at most one prospect for a clean source and at most two otherwise. Track how many singles each prospect still needs. Its chance to cross out of its group of \(r\) names in an actual part of size \(c\) is \(2r(c-r)/[M_j(c-1)]\). At \(r=3\) score one only for \(c\ge K\). At \(r>3\) a cross advances the prospect to \(r-1\). Pay only if it completes within the three actual family services. Let a part grow by four whenever it pays and let lost prospects wait, both of which can only increase the bound.

For a single prospect this conditional budget is monotone in the current part size at a fixed family size. Couple the next service by one uniform number: use the unconditional chance of a prospect single and the total part hit chance as nested thresholds. Both increase with the current part size. An advance can only help because the remaining number of names decreases by one at a time. This proves the monotonicity by backwards induction, including the qualifying-size gate. The arithmetic also checks it at every reached size in the finite table.

For two prospects sharing a part, use the distinct events neither takes a single, one of them takes a single with an outside name, and they cross each other. For sizes \(r,q\) the three positive single-event numerators are \(2r(c-r-q),2q(c-r-q),2rq\) against the whole-family denominator \(M_j(c-1)\). A cross of two ready triples is one payment and uses both budgets. After a hit take the largest next allowance among the following possibilities:

- Both remain in one part of even size at most \(c+4\).
- Both survive but occupy separate even parts of combined size at most \(c+4\). Use the sum of their single budgets.
- At most one is still viable. Give the surviving prospect all \(c+4\) names.

If the hit was in another part, use the same two prospects at the same size on the next service. Dropped prospects can always be ignored by the maximizing condition. A scored payment consumes the prospect even when its eventual causal comparison fails. Every eligible reached clean target thereby gets a price from its observed predecessor without choosing a favorable later draw. This recursion also handles competition between two prospects that separate after a first payment. Beyond the finite check, the single unconditional bound \(h_j=6(M_j-5)/[M_j(M_j-3)]\) per turn gives the monotone allowance \(a=1-\prod_{j=1}^3(1-h_j)\) per prospect. The source's initial division ensures no later part exhausts its whole family.

## Credit for the source's extra parts

Apply the extra part credit only where the worst partition needs it. If a clean source still has a nominee, it has released exactly one clean pair. Without another part, the nominee and receipt must therefore be in a part of size \(s+2\), beside that pair. Other such clean sources have weight \(1+y\), funded by their extra part. If an exceptional source still has two nominees, it has just completed neither. Its no-extra case has exactly two parts and one contains both groups and the source's receipt. This case has weight \(y\). With more parts give it weight \(2y\). For clean sources without nominees and exceptional sources with fewer than two, use the original, lower weights, and allow every actual partition consistent with the requisite pair or split.

The exact calculation takes the initial partition maximum after fixing the states of the observed nominees. On later turns use the actual partition, double price and conditional coupon budgets as before. If the same draw advances several families, each makes its conditional update and the accounting credits each distinct arrival only once. This gives the state-dependent replacement for the old scalar future-price allowance. Unrelated draws do not advance a source's clock. Its sisters, even those with no remaining causal chance, do advance it.

## Results and reproducibility

At \(K=20\), the exact finite check covers every even source size from 20 through 144 and 40,824 initial count rows. The tail starts at 146 with double cap \(3/5\) and one-nominee cap \(2323206229/20928774405\). This proves the following maximal ratios at \(y=41/30\), each below \(249/250\).

| Source kind | Ratio | Attaining row of the upper calculation |
| --- | ---: | --- |
| Clean | \(8720051/8761375\) | Source 26, triple in 28 beside its pair |
| Exceptional | \(9016347/9055424\) | Source 20, two triples in its 22 |
| Clean with extra part | \(82806151198/196776491835\) | Source 30, triple in 20 plus its pair and another part |
| Exceptional with extra part | \(9392392241/19298759040\) | Source 28, two triples in 20 plus at least two other parts |

The certified open interval is \((14141943/10414480,1141886/828723)\). At \(K=18\), even the finite cases require inconsistent weights, with lower endpoint \(948181/602361\) and upper endpoint \(3095794/2581773\). Both come from a source of size 22 with nominee part 24. The lower constraint has two nominees, and the upper constraint has one beside a clean pair. They identify the remaining relaxation error or missing physics to test. They do not give a legal counterexample to extinction.

The two-turn double price passes at 22 even before using the refined nominee sizes and the extra-part credit. At \(y=11/8\) its two ratios are \(84837733/87209031\) and \(75920188/77998635\). An independent reviewer in the same research task reproduced these two fractions. The independent reviewer also found a separate simpler second-turn overlap argument that reaches target 20. At target 20, the individual nominee prices and the extra-part credit without the joint coupon fail by a finite gap. The joint coupon and extra-part credit together close that gap with the margin above. [Two-turn check](price.json) · [Separate nominees](nominees.json) · [Extra parts alone](nominees-extra.json) · [Combined result](nominees-joint.json)

The two-turn pilot took 0.06 seconds and 13,820 KiB. The two-turn check took 6.29 seconds and 32,248 KiB. In the final runs the joint pilot took 0.42 seconds and 20,208 KiB. The individual, extra-part and combined checks took 6.75, 9.07 and 17.98 seconds and 59,852, 59,940 and 222,956 KiB, respectively. Every process was capped at 2 GiB.

    ulimit -v 2097152
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 35s python3 -B research/PRICE-THE-PARTS-20261215-001/replay/price.py --pilot --output research/PRICE-THE-PARTS-20261215-001/replay/price-pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 70s python3 -B research/PRICE-THE-PARTS-20261215-001/replay/price.py --output research/PRICE-THE-PARTS-20261215-001/replay/price.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 35s python3 -B research/PRICE-THE-PARTS-20261215-001/replay/nominees.py --pilot --joint --extra-parts --output research/PRICE-THE-PARTS-20261215-001/replay/nominees-extra-pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 60s python3 -B research/PRICE-THE-PARTS-20261215-001/replay/nominees.py --output research/PRICE-THE-PARTS-20261215-001/replay/nominees.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 60s python3 -B research/PRICE-THE-PARTS-20261215-001/replay/nominees.py --extra-parts --output research/PRICE-THE-PARTS-20261215-001/replay/nominees-extra.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 75s python3 -B research/PRICE-THE-PARTS-20261215-001/replay/nominees.py --joint --extra-parts --output research/PRICE-THE-PARTS-20261215-001/replay/nominees-joint.json
