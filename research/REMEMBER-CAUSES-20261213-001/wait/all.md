# All earlier fours at sufficiently large widths

At an interior \(G_j\), admit the [two-single test and every subsequent small exit](proof.md) from **every** \(R_i,\ i<j\). The same \(0.99\) contraction holds for all sufficiently large \(L\). One may therefore use this larger rule at all such widths and the every-width nearest-four rule below the threshold on the same history. This proof does not give an explicit transition width.

Let \(H_{i,j}\) be the second single use if it makes the registered causal loss while \(D\) is still untouched. Define its age to be \(m_H-4\), where \(m_H\) counts all surviving names of the original remaining family including descendants put aside earlier, and use age zero on failure. Write
$$
 y_{Lij}=\frac{\mathbb E[(m_H-4){\bf1}_H]}{M-4},\qquad M=16+4L .
$$
All upper bounds hold conditionally at an admissible observed \(G_j\). The future drawing law in its whole family depends only on the named local relation. Exact occurrence can depend on the old omitted comparison, but the exclusions below hold in every such history. The calculations also hold for the supremum over those histories.

## A summable bound independent of width

With \(d=\min(i-1,j-1-i)\), the [intervening-payment estimate](../../REBUILD-SPLITS-20261213-001/mix/other.md#adding-the-possibilities-across-earlier-fours) gives \(y_{Lij}\le g(d)\), where
$$
 g(d)=1\quad (d<4),\qquad
 g(d)=\min\{1,(8/(8+d))^2+(16/17)^{\lfloor d/4\rfloor}\}\quad(d\ge4).
$$
Only untouched ordinary fours among \(R_1,\ldots,R_{j-1}\) are used. With at least \(2d\) intact names of each label in the menu of the tracked names and \(D\), an off-list mixed-class payment has rate at least \(d/m\). Fewer than \(\lfloor d/4\rfloor\) services on the original designated names leave at least this many names of each label; at most two whole designated lists are spoiled per service. A single hit of the tracker has rate at most \(8/m\) and a safe designated touch at most \(16d/m\). A disjoint expiry has rate at least \(6/m\). Using the age \(m-4\) gives the two terms above. The bound by one follows by stopping the nonnegative killed age at a success or expiry. In particular \(\sum_d g(d)<\infty\), and each \(d\) occurs at most twice for fixed \(j\).

This proof also applies at the tip **for a restored watch involving a survivor of the tracked four**, now with \(j=L+1,\ d=\min(i-1,L-i)\). Every untouched old four there is ordinary and the omitted history has the same two labels. Repricing the tip with the bound \(2p(M-4)\sum_d g(d)\) for its four-origin exits satisfying this watch, in addition to the old direct and five-origin price, costs only \(O(L+1)\). One can take the lesser of this price divided by \(0.99\) and the every-width tip weight in [the finite proof](proof.md). A registered second single on a four can instead lose an offer solely on its other supplier. The spoiler for this four does not exclude that different loss; the broader tip watch requires its own estimate.

## When both initial labels occupy a positive fraction

Suppose \(L\to\infty\) and \(i/L\to x\in(0,1)\), with \(i<j\). Then \(y_{Lij}\to0\), uniformly in the admissible \(j\). For a fixed integer \(k\), consider the first \(k\) services in this family. Stop if they use \(R_i,D\), the one conditional triple at \(j\), two names from one original list, an already touched original list, or any newly issued name. Prior to this stop, all draws use two distinct intact groups of size at least four. Requiring every initial group mixed gives a lower missing subrelation with just a common total. Its update at each such cross leaves individually mixed groups of size at least three and a common total. Thus the physical menu through those draws is the whole current family, even for the initially conditional groups after \(j\). By time \(k\) there are \(O(k+1)\) names in the marked or previously touched lists and receipts. The number of same-list pairs among the untouched original lists is \(O(L)\). Uniform pairs in this one complete menu give a total probability \(O_k(1/L)\) for the indicated stop before \(k\).

On each remaining pre-draw state, the two original classes hold \(4i+1-O(k)\) and \(4(L-i)+5-O(k)\) untouched names. Thus a mixed-class off-list payment has probability at least \(c_x>0\) for sufficiently large \(L\), for instance any fixed \(c_x<x(1-x)\). Until one occurs or the exceptional stop occurs, the two single uses have not occurred. Conditional on a stop with \(D\) still untouched, any later successful age in expectation is at most the current size minus four. This bound follows from the killed-age supermartingale and applies irrespective of how the menu later divides. The same bound holds at the \(k\)-th service. Hence
$$
 \limsup_{L\to\infty}y_{Lij}\le (1-c_x)^k .
$$
Sending \(k\) to infinity gives the claim. In particular if \(j/L\to x\in(0,1)\), each position \(i=j-1-d\) at fixed \(d\) contributes vanishing normalized age. This argument does not assume conditional fours indefinitely remain in the receipt's menu.

## A fixed position near the beginning

Now fix \(i\ge1\) and let \(j/L\to x\in(0,1)\). The class before \(i\) consists of \(\ell=4i+1\) original names, the \(B\) five and \(i-1\) fours. They are all ordinary. As long as they are untouched, they stay in the menu shared by the tracked \(r\) names and \(D\). The earlier ordinary lists strictly between \(i\) and \(j\) give another crucial fact. With probability tending to one, this menu contains order \(L\) names for the first \(\lfloor KL\rfloor\) family services, up to the stopping conditions of the candidate, for each fixed \(K\).

Here is a uniform proof of that last fact. Follow the count \(U_t\) of untouched original fours from strictly between \(i\) and \(j\), continuing the count even if \(D\) is used. \(U_0=j-1-i\) has order \(L\). A service removes at most two from \(U_t\), and the conditional expected number removed is at most \(8U_t/(M+4t)\), by the marginal \(2/(M+4t)\) of each name. Put \(p_0=1,\ p_{t+1}=p_t(1-8/(M+4t))\). Up to \(\lfloor KL\rfloor\) we have \(p_t\ge c_K>0\) for large \(L\) by the product bound, independently of the history. Therefore \(U_t/p_t\) is at least \(U_0\) plus the martingale with increments
$$
 \frac{(U_{t+1}-U_t)-\mathbb E[U_{t+1}-U_t\mid\mathcal F_t]}{p_{t+1}}.
$$
These increments are bounded by \(2/c_K\). The probability that this martingale falls below \(-U_0/2\) by \(\lfloor KL\rfloor\) is \(O_K(1/L)\), by its second moment and the maximal inequality, or by stopping the square-minus-conditional-variance martingale at the first crossing. Until the candidate stops, all those untouched ordinary lists share its menu by the parity argument in [the finite proof](proof.md#what-competes-with-a-successful-use). Thus its size \(c\) is at least \(c_{K,x}L\) on the indicated event.

Before an old name of the \(\ell\) is used, a hit on one of them either kills the candidate or uses it with another such name or one of the tracked \(r\) names. At a large menu the exceptional latter pairs have probability \(O_i(1/[m c])\) per family service. Up to \(\lfloor KL\rfloor\), their union probability **before the first failure of the menu bound** tends to zero. Stopping on such a pair or on loss of the menu bound and granting unrestricted future killed-age reward there costs \(o_K(M)\). No conditional independence of the distinguished names is used.

For the remaining stopped process include all \(\ell\) names in the protected set. The only successful hit for a stage of \(r\) is a tracked single to the other label. Write \(b=r+6+\ell\). In units of \(1/m\) its rate is \(s=2r(c-b)/(c-1)\), and the total touch rate of the tracked and protected names is \(t=b(2c-b-1)/(c-1)\). The expected age at that hit is at most \((m-4)r/(b-2)\). Indeed \((b-2)s\le r(t-4)\), whose slack multiplied by \((c-1)/r\) is \((b-1)(b-4)\). This yields the one-step upper bound on a successful reward \(m\) or an unchanged continuation at the next size \(m+4\); stopping additional events can only lower it. A tracked single to the other label creates only names of that other label, so the same \(\ell\) names continue untouched at the next stage. Apply the bound at \(r=4\) and \(r=3\).

Finally the unconditional remaining contribution from histories still live beyond time \(T=\lfloor KL\rfloor\), divided by \(M-4\), is bounded by
$$
 \frac{M+4T-4}{M-4}
 \prod_{t=0}^{T-1}\left(1-\frac6{M+4t}\right)
 \ \le\ \frac{M}{M-4}(1+4T/M)^{-1/2}.
$$
This uses the untouched receipt's first-name hazard, the integral bound on the reciprocal sum, and the killed-age estimate conditional at \(T\). Thus \(L\to\infty\) followed by \(K\to\infty\) proves
$$
       \limsup_{L\to\infty} y_{Lij}
         \ \le\ \frac{12}{(4i+9)(4i+8)} .
$$

## Summing the opportunities and iterating

For \(j/L\to x\in(0,1)\), fix a distance \(d\) from one of the two ends of \(1\le i<j\). The \(i=d+1\) contribution has the fixed-position bound, and the \(i=j-1-d\) contribution tends to zero. Truncate at finitely many \(d\)'s and use the uniform tail \(2\sum_{d\ge d_0}g(d)\). The resulting bound on \(\limsup\sum_{i<j}y_{Lij}\) is
$$
 B=\sum_{i=1}^{\infty}\frac{12}{(4i+9)(4i+8)}
 \ \le\ \frac34\sum_{n=3}^{\infty}n^{-2}
 \ \le\ \frac{1489}{4800}.
$$
The last inequality keeps \(n=3,4,5\) and bounds the remainder by the integral from 5. This holds on every sequence with interior limiting \(x\). It is consequently uniform above by \(B+o(1)\) on each \(j/L\in[\epsilon,1-\epsilon]\), by subsequences and compactness. On the two remaining intervals use \(2\sum_d g(d)\) and send \(\epsilon\) to zero. This proves
$$
 \limsup_{L\to\infty}\frac1L\sum_{j=1}^L\sum_{i<j} y_{Lij}\le B.
$$
The sum may count the same actual loss under multiple descriptions. All these are upper estimates and all \(i<j\) in the fixed ordered entrance are allowed.

Divide the outside row numerator by \(L^2\). Its 36 tip options now cost only \(O(L)\) in total weight. At each of the \(L\) interior positions the old five costs at most \(0.152[(M-4)5/42-0.82]\). The earlier three immediate alternatives contribute \(O(L)\) even when kept separately. The initial opposite pairs and the one prospective even-six option cost \(O(L)\). The sum over all fours costs at most \(48p(M-4)\sum_{j,i}y_{Lij}\). Hence the limiting upper bound on this normalized numerator is
$$
 192\left(0.152\frac{5}{42}+\frac{9693}{50000}\frac{1489}{4800}\right)
     =\frac{131430139}{8750000}<15.021 .
$$
The denominator \(D_L/L^2\) tends to 16. Thus the outside relative price has \(\limsup<0.939\), strictly below \(0.99\). All small rows, their trigger prices and the positive minimum entry weight are as in [the every-width theorem](proof.md). Choose any fixed threshold beyond which the outside ratio is at most \(0.99\) and use the larger rule there. Conditional first-moment iteration rules out an infinite registered line almost surely, even when widths vary along one history. Widths through four may use all positions independently of that threshold. The intermediate finite range with every earlier position and every partner remains open in this estimate. Unregistered receipt changes or losses on different watches remain outside the theorem.

## Keeping the earlier theorem's broader tip watch

There is a second large-width version. At the tip admit every four's second single that is an actual loss requiring the tip payment, whichever surviving pair supplies the watch. Count each distinct later entry \((f,Y)\) once across these \(h\)'s, with one continuation rule at this entry fixed from its physical prefix independently of which \(h\) qualified. This condition allows a shared physical part to have all its registered continuations. It precludes assigning a fresh, different ordering of the same part separately to each previous \(h\).

The [shared-end estimate](../shared/proof.md#stop-when-every-witnessed-predecessors-receipt-has-expired) supplies a short bound at the tip even with this broader watch. At most \(L\) different second singles \(h\) can qualify, all before \(t_G\), the first service of the tip receipt. At every observed birth \(v\) before its receipt is used, the \(6/m\) first-name hazard gives \(\mathbb E[m_{t_v}^p\mid\mathcal F_v]\le C_p m_v^p\) for any fixed \(1<p<3/2\). For \(T=\max(t_G,\max_h t_h)\), summing conditional expectations at the observable \(h\)'s gives
$$
 \mathbb E[m_T^p]\le (1+C_p L)\mathbb E[m_{t_G}^p]
             \le (1+C_p L)C_pM^p .
$$
This uses \(m_h\le m_{t_G}\) pathwise. A registered later loss \(f\) must divide its actual complete part, since two distinct surviving names cease to meet. If it issues \(s\ge2\) new parts, at most \(s\le2(s-1)\) distinct entries are charged there, including the part of its own receipt. Every usual entry counted at \(f\) has weight at most one, including all outside \(E_n\). A larger tip-return weight is paid only at the next service of an \(E_n\). The sum of \(s-1\) through \(T\) is the increase in the number of parts, at most \(m_T/2\). Thus all distinct small outputs of all these \(h\)'s cost at most \(\mathbb E m_T=O_p(M(1+L)^{1/p})=o(L^2)\). The existing direct and five-origin charge is still \(O(1+L)\). The outside row has only 36 possible tip pairs, so the resulting tip term still vanishes after division by \(L^2\). This proves the **same** large-width \(0.939\) limiting upper bound with the broader tip watch and one continuation rule per distinct physical entry there. It leaves the interior price above unchanged, including its permission to count an entry separately at every qualifying \(h\). It does not change the watch required for the finite every-width certificate.

The shared-end proof also improves this intermediate cost to \(O(L^{5/3})\). After \(t_G\), if \(a\ge1\) registered receipts remain intact, their \(6a\) distinct names give a first-hit probability at least \(6a/m\). With \(\Phi(a)=\prod_{s=1}^a 6s/(6s-4)\), the stopped quantity \((m-4)\Phi(a)\) has nonpositive drift, even when both endpoints hit receipts. Starting with \(D_G\) alone and then continuing from \(t_G\) therefore gives \(\mathbb E[m_T-4]\le3\Phi(L)(M-4)\). The product grows as \(O((1+L)^{2/3})\).
