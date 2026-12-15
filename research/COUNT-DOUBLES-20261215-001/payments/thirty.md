# Why the loss threshold is 30 for the stated estimate

Here is a finite arithmetic certificate for [the exponential estimate](proof.md). Use \(K=30,\ R=3,\ y=13/10\). Allow several payment parts, even granting that all \(v\) names could still be together. Requiring a small visit on an intervening payment would be weaker than the claim about the losses themselves.

**Price of a double.** At a service in a part of \(c\) names at most
\[
 F(c)=30\lfloor c/6\rfloor+ t(t-1){\bf1}_{t\ge3},
 \qquad t=c\bmod6
\]
ordered pairs can make the first internal double of a still qualifying new supplier. Each contributing group has between three and six available names in the part and contributes \(r(r-1)\). Packing larger groups first maximizes this count. For a possible two-name remainder, even five and three contribute only 26 where a six alone contributes 30. More explicitly allow the full convex count for remainders first. If the remainder is two, achieving the convex maximum would require exactly that unused two in addition to sixes. Any redistribution to nonfull groups loses at least two ordered pairs by moving one place back from a full group. An intact group cannot contribute outside its part. Inherited starting suppliers do not have to be paid by this count.

For service \(j=1,2,3\), put \(L_j=22,26,30\), respectively. Let \(G_j(0)=0\) and set
\[
 G_j(v)=\max_{\substack{2\le c\le v\\ c\ \mathrm{even}}}
 \big[G_j(v-c)+{\bf1}_{c\ge L_j} F(c)/(c-1)\big],
 \qquad d_j(s)=G_j(s+4j)/(s+4j).
\]
This bounds **every** arrangement of parts. The factor \(c/v\) for the choice of part is included. At source sizes \(s\ge142\) the larger separate prices \(5/(L_j-1)\) suffice, together with the decreasing \(a_1(s)\) evaluated at 142.

**Two possible fourth singles.** If \(v=s+4<2K\), subtract from the first allowance for a parent of kind \(B\) the lesser of
\[
 \frac{18}{v(v-1)}\quad\text{and}\quad
 p(v)\prod_{j=2}^3(1-p(s+4j)).
\]
If fewer than two candidates are ready to complete at that first service in eligible large parts, one lacks its entire first chance. It can still receive the two later allowances. Otherwise both candidate triples must be in the same part \(c\ge K\). Their joint completion has conditional probability \(18/[v(c-1)]\) and this payment is counted at most once. The saving only affects the first service. It leaves the future allowance on each uncompleted candidate unchanged. Do not charge the first-service savings to parents of kind \(A\).

**Verification.** The [rational check](../replay/threshold.py) uses exactly these operations in the comparison named `lead_ready`. The largest ratios of the initial price to the weight of the source on all even sizes from 30 through 140 and with the additional bound for the entire tail are
\[
 \frac{20526964531}{20605230800}\quad(s=48,\ A),\qquad
 \frac{325667354630}{327150820997}\quad(s=30,\ B).
\]
Both are below \(997/1000\). Take \(\rho=997/1000\) in the proof. The [output](../replay/results.json) also gives a failure of this **particular** upper calculation at 28 even on varying the relative weight. Its separate maxima need not be jointly realizable. This is a sufficient threshold, with no claim that 28 or any smaller size can sustain a causal line.
