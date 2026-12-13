# Paying for all preparations up to one observed return

**Statement.** Start from any fixed actual loss \(h_0\) with \(M\) names in its entire post-payment family. Use the uniform eligible first name followed by a uniform partner. At **one** stopping time, nominate any then-independent, untouched mixed-even six in that family. Keep all its still-live exterior causes reachable from \(h_0\) by at most four physical causal links. Allow every intervening payment, every way of forming or selecting those causes, and every legal continuation inside and outside the six. There is a finite upper bound depending only on \(M\) on the expected number of *distinct* later losses in the six's descendants directly caused by any of the nominated causes. Entrances carrying at least \(u\) such causes contribute \(O_M(u^{-5/54})\) to that expectation at four links. At one link this improves to \(O_M(u^{-3/2})\). The whole family has a finite expected number of endpoints through depth two, even with every entrance counted in hindsight. These are integrated prices from \(h_0\), including entrance histories that occur after its receipt is spent.

Here the stopping rule can use the full observed physical prefix and may never nominate a six. The choice of the previous causal paths, of the eligible causes at that cut and of all later targets can use the complete physical tests. The estimate is uniform over these rules and over the actual initial relation at fixed \(M\).

## How late can all causes at one finite depth arrive?

Follow every descendant part of the menu acting at \(h_0\). This family's service count \(n\) has roster \(M+4n\). Every later true causal link from \(h_0\) remains in this family. Independent outside work commutes with the local tests. The [isolated-receipt theorem](../review/isolation.md) gives a stopping rule for every receipt. Stop at its use, at a cut where its six names form an entire menu, or at a payment of the two other names of its eight-name menu. While still running, the conditional chance to stop at the next service is at least \(8/(M+4n)\). Include the arrival draw if the receipt's menu shrinks to six; this draw may itself be a final target. All later opportunities from that cause have then ended. [Independent service](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part)

Let \(T_1\) be the stopping service for \(h_0\), allowing zero at its birth. At \(T_j\) list the receipts issued at services through \(T_j\) whose rules have not stopped. Set \(T_{j+1}\) to the first cut at or after \(T_j\) by which each listed rule has stopped. All indices are stopping times for the actual family, and they are finite almost surely. By induction, **every** loss reachable from \(h_0\) by at most \(j\) links has occurred by \(T_j\). A successor through \(T_j\) is already counted. One witnessed afterwards needs a predecessor whose rule was running at \(T_j\). A new loss occurring on the final draw of a stage can enter the next list. This construction deliberately includes births which were never losses.

Write \(\alpha_j=2(2/3)^{j-1}\). For each fixed \(j\ge1\),

\[
                  \Pr(T_j>n)\le C_{M,j}(1+n)^{-\alpha_j}.
\]

For \(j=1\), multiply \(1-8/(M+4i)\) up to \(n\) and bound the harmonic sum by its integral. If the rule already stopped there is no waiting term. Conditional at \(T_j=r\) with \(r\le n\), there are at most \(r\) listed receipts. A union bound gives

\[
 \Pr(T_{j+1}>n\mid\mathcal F_{T_j})
 \le \min\!\left(1,\ r\left(\frac{M+4r}{M+4n}\right)^{2}\right).
\]

Take the bound one when \(r>n\). Split the expectation at \(r=(1+n)^{2/3}\). Above this split the inductive tail is \(O_{M,j}((1+n)^{-2\alpha_j/3})\). Below the split use the displayed bound and \(\mathbb E[(1+T_j)^3;\,T_j\le x]=O_{M,j}((1+x)^{3-\alpha_j})\), by integrating the tail. This gives the same power. No independence of distinct receipts has been assumed.

Count distinct physical targets across **every** admissible smaller child and every possible entrance, even chosen in hindsight. All endpoints within \(j\) links together number at most \(T_j\), excluding the original \(h_0\). The chance of at least \(n\) such endpoints, or of any of them occurring after family service \(n\), is \(O_{M,j}((1+n)^{-\alpha_j})\). For two links the power is \(4/3\), so their late expected count is at most \(\mathbb E[(T_2-n)_+]=O_M((1+n)^{-1/3})\). The [separate count pricing the inputs at actual losses](../first/strong.md) gives the sharper second-target error \(O_{\rm start}((1+\log^2(n+2))/(n+1))\) in global births from a fixed physical start and in family services at a separate six. For three links the elementary horizon power is \(8/9\). The whole-family estimate allows original receipts to be spent before more distant targets.

## One newly observed six can be priced before it is chosen

If \(k\ge1\) exterior receipts are retained, start their stopping rules at the entrance, dropping those already closed. Their menus are exterior forever while the receipts are intact. In the rate-one first-name clocks, each rule has chance at most \(e^{-8t}\) of running for another \(t\). This follows by integrating its lower conditional stopping rate. Its structural stop depends only on actual exterior service. For the last of these stops \(V\), a union bound gives \(\Pr(V>t)\le\min(1,ke^{-8t})\); this needs no independence between the receipts. The projected clock and choices of the newly independent six's entire family are independent of this **exterior** bound and of \(V\) itself. Its expected size at time \(t\) is \(6e^{4t}\) by the linear birth rate. Integration gives at most \(6(2\sqrt{k}-1)/4\) expected services through \(V\). The [two-spends-per-service rank count](proof.md#what-the-conditioning-costs) halves this bound for the total increase in part count. The target count is zero if \(k=0\). This prices all physical causes still able to act, and can stop earlier than the last actual first use of a receipt.

If the entering causes have depth at most \(j\), then \(k\le1+T_j\) on every history: each is \(h_0\) or a distinct birth already present by \(T_j\). The nomination need not precede \(T_j\).

Let \(X\) count its distinct targets. For \(0<s\le1\) with \(s/2<\alpha_j\), conditional concavity at the nomination followed by the tail estimate gives

\[
 \mathbb E[X^s;\ k\ge u]
 \le C_{M,j,s}(1+u)^{-(\alpha_j-s/2)},\qquad u\ge1 .
\]

Indeed \(\mathbb E[X^s\mid\text{nomination past}]\le (C\sqrt{k})^s\), and the truncated moment of \(1+T_j\) is bounded by integrating its tail. The event \(k\ge u\) is known when the six is nominated. The choices \(s=1,\ j=1,2,3,4\) have respective margins \(3/2,5/6,7/18,5/54\). For larger fixed \(j\) the bound still gives positive fractional moments. This calculation accounts for all physical preparations to the one observed entrance, including retrospective choice among parents there. It does not multiply a single-entrance conditional price by an unbounded number of hindsight-selected entrances.

## How many successive losses does a late return require?

The stop bound also holds in global birth indices because its physical rate there is at least \(8/N\). For a label born by birth \(s\), the chance it still runs immediately before birth \(m>s\), conditional at its birth, is at most \(C((s+2)/(m+1))^2\), with an absolute constant. For dyadic \(m\) sum over birth indices \(s\le m^{2/3}/\log(m+2)\). This costs \(O((\log m)^{-3})\). Except at finitely many such \(m\), no label born that early can furnish any link to a birth in \([m,2m)\), including a link on its own final draw. Summation over the dyadics treats all candidate links simultaneously.

Hence on every link \(s\to n\), \(\log(n+3)\le (3/2)\log(s+3)+O_\omega(1+\log\log(n+3))\). For large \(n\) first absorb the logarithmic error to obtain \(\log(n+3)\le 2\log(s+3)+O_\omega(1)\). Along a path from the given root, the log index \(l_i\) at its \(i\)th loss then satisfies \(l_i\le C_\omega 2^i\), uniformly in the path. Returning to the sharper inequality now gives \(l_{i+1}\le(3/2)l_i+C_\omega(1+i)\). The series \(\sum_i(1+i)(2/3)^i\) converges. Consequently every path from the root ending at birth \(n\) has at least

\[
                    \frac{\log\log(n+3)}{\log(3/2)}-O_\omega(1)
\]

actual links. If a continuing path visits a bounded-size part at global birth \(v\), count to its next loss \(n\ge v\) and subtract at most one link. The same lower bound with \(v\) in place of \(n\) therefore applies to the handovers already made by that visit. This applies simultaneously to later choices of paths and bounded visits. The numerical lower bound and the requirement of repeated visits still leave the probability of an infinite path open. [Bounded visits](../../RENEW-CAUSES-20261213-001/renewal/bounded.md) · [A return beyond two targets](bypass.md)
