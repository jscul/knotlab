# Precision of the physical return after complete turnover

At a matched delayed input, let \(d=2j+2+r_j\) be the depth of its flexible sender. Give **both** senders \(h\ge1\) whole turns, leaving the receiver and every outside name unchanged during them. Mark a descendant in the first output six of the old terminal on each side, following the same child and final slot through later turns. Write \(D\) for the fraction of all distinct missing words lost on exchanging that marked letter with its named receiver, \(u\) for their disagreement fraction, and \(H_{\rm flip}\) for their simultaneous-flip survival fraction. These are probabilities on current physical missing words. The results concern the literal cuts before payment, with an ordinary spare mixed six in the exterior.

* On the disabled side \(D=1/2\). On the enabled side \(D=(1-H_{\rm flip})/2<1/2\). The least **positive** number of binary fractional bits distinguishing these two readings under nearest rounding with ties up is \(\Theta(d+h)\), with the sharper uniform formula below.
* At fixed \(j\), interchange the named descendant sets of the indicated first terminal children of the two senders. For every fixed positive binary precision, after all sufficiently large \(h\) the **entire** two rounded tables agree under this single matching although the named physical offers differ. This comparison relabels one genuine history. It gives neither equality of its exact tables nor a whole-table collision between 1100 and 0110 under their original producer matching.

## Counts after the first complete turn

Each old remainder or terminal is spent in pairs. Associate to it a list of the parities of the new sixes that consumed those pairs. Put \(y_i=\#\{\text{even child sixes in list }i\}\). At fixed child parities, every backwards orientation of the spent pairs must work. An old group is then guaranteed mixed exactly if at least one pair is opposite, equivalently \(y_i\ge1\). Its old parity is \(y_i\bmod2\). In the flexible sender there is one child in list zero, two in each of lists \(1,\ldots,d-1\), and three in the terminal list \(d\). Thus there are \(g=2d+2\) children. With effective suffix parities \(q_i\), the constraints are
\[
 q_d=y_d\bmod2,\qquad y_d\ge1,\qquad
 q_i=y_i+1+q_{i+1}\pmod2,\qquad y_i\ge1\text{ if }q_{i+1}=1 .
\]
These are the old guards expressed on the new children. The separate sender has the identical rule with two children in its first list and fixed \(q_0=0\). Its factor cancels from calculations on the flexible sender and its receiver. [Original sender predicates](../../COMBINE-CHOICES-20261212-001/direct/delivery.md#exact-missing-words-after-internal-doubles)

Put \(k=h-1\). There are \(k\) further complete ternary generations on all first-turn sixes. For one such six let \(E_k,O_k\) be the numbers of current fillings at even and odd root parity, and \(F_k\) the number in either sector whose designated single-letter flip enters the other one. The two directed flip counts agree by reversing the flip. Set \(z=O_k/E_k,\ x=1/z,\ f_k=F_k/E_k\). Starting from \(z_0=16/15,\ f_0=1\), the exact recurrences are
\[
 z_{i+1}=z_i+1/(3z_i),\qquad f_{i+1}=f_i(2+1/z_i)/3 .
\]
Thus a vector of first-turn parities \(\sigma\) has descendant count \(E_k^g z^{|\sigma|}\). Interior parities are determined by the final letters, so these are counts of distinct visible words. [Three-child filling and flip counts](../../WHICH-CHOICE-20261212-001/aging/proof.md#counts-through-one-replacement)

Let \(A_q\) count the unturned outside words compatible with a flexible sender of effective parity \(q\), with the independent disabled sender's count suppressed. Let \(\beta\) count such words at \(q=1\) whose flip at the named receiver is compatible at \(q=0\). The reverse count is the same. The retained ordinary spare has 30 even and 32 odd mixed words, so \(15/16\le A_0/A_1\le16/15\). Also \(\beta/A_1\) has a uniform positive lower bound. The local receiver condition involves at most twelve letters. At the unmarked receiver choose its double mixed even. At the marked receiver take the marker four and six mixed with odd joint parity. Either condition gives a local word whose receiver letter can flip. For each candidate local word the rest of the exterior supplies either needed total in counts with ratio at least \(15/16\), using the spare away from the receiver. Comparing one successful local word with at most \(2^{12}\) local words gives \(\beta/A_1\ge(15/16)2^{-12}\). These bounds allow arbitrary amounts of passive exterior subject to the stated product and spare. They need not hold at a fully pinned exterior.

For each residual list, \(y_i\ge1+q_{i+1}-q_i\) as an ordinary integer, and \(y_d\ge2-q_d\). The difference from either minimum is even. The minimum total at \(q_0=q\) is \(d+2-q\). Its multiplicities and the possible extra even children are given by the matrices
\[
 C=\begin{pmatrix}1&0\\1&1\end{pmatrix},\qquad
 L(x)=\begin{pmatrix}2&1\\1+x^2&2\end{pmatrix},\qquad
 v(x)=\binom{3}{3+x^2}.
\]
The row is \(q_i\), the column \(q_{i+1}\). Each entry counts ways to choose the even children in a list, giving a factor \(x\) per even child beyond the minimum. \(C\) applies to the first one-child list, \(L\) to each two-child list. For example \(1\to0\) in a two-child list permits zero or two evens, giving \(1+x^2\). Write \(b_q=[C L(x)^{d-1}v(x)]_q\). Suppressing the factor \(E_k^g\), the total mass is
\[
                 P=z^{d+1}\big(A_1 b_1+x A_0 b_0\big).
\]

A marked terminal flip toggles every earlier suffix parity. For both orientations to survive, the first child must be even and each other residual list must contain an even. The two *unmarked* children of the terminal list must also contain an even. Conversely these conditions suffice on the sender with either marked parity. Each of the \(d\) resulting two-child lists has polynomial \(1+2z\), and the first child contributes one. There are \(\beta\) compatible exterior words per marked orientation and two orientations. Thus
\[
 \boxed{\displaystyle
 H_{\rm flip}=f_k\,\frac{2\beta(1+2z)^d}
 {z^{d+1}(A_1 b_1+x A_0 b_0)}}.                                      \tag{1}
\]
On the separate side any such flip changes its fixed total, so survival is zero. Complementing one entire current six on the sender preserves the missing list and exchanges agreement with disagreement at the marked pair. It preserves two-flip survival too. Hence \(u=1/2\) and \(D=(1-H_{\rm flip})/2\) on either side.

## A sharp price for the named entry

The positive eigenvalue \(\Lambda=2+\sqrt{1+x^2}\) has right eigenvector \((1,\sqrt{1+x^2})^{\mathsf T}\) for \(L(x)\). For \(0<x\le15/16\) the terminal vector and the two row sums of \(C\) are bounded above and below by absolute positive constants relative to these weights. Therefore (1) gives
\[
 H_{\rm flip}=\Theta\left(\frac{f_k}{z_k}
          \left(\frac{2+1/z_k}{2+\sqrt{1+1/z_k^2}}\right)^d\right) .    \tag{2}
\]
The constants are uniform in the old depth, turnover count and admitted exterior. With \(b\ge1\) fractional bits, rounding \(D\) distinguishes it from exactly \(1/2\) if and only if \(H_{\rm flip}>2^{-b}\), including the tie convention. The smallest such \(b\) is \(\lfloor\log_2(1/H_{\rm flip})\rfloor+1\). Consequently it equals
\[
 \log_2(z_k/f_k)+d\log_2\frac{2+\sqrt{1+1/z_k^2}}{2+1/z_k}+O(1).
\]
The second logarithm is bounded away from zero, uniformly in \(k\), and tends to \(\log_2(3/2)\). In particular, with one turn at each due return, measurements of the designated pair at occasion \(2j+2\) may need \(\Theta(j)\) fractional bits, or \(\Theta(\sqrt N)\) at those stages of the [fixed-dose calculation](proof.md#matching-the-number-of-completed-inputs-or-the-name-budget). This bound prices the one entry. Other entries supplied at that stage may give the answer sooner.

At fixed \(j\) and fixed unturned exterior, (1) gives the leading coefficient
\[
 H_{\rm flip}=\frac{\beta}{A_1}(2/3)^d\frac{f_k}{z_k}
                         \big(1+O_{j,\mathrm{ext}}(1/z_k)\big).
\]
Indeed \(b_1=2\cdot3^d+O_d(x^2)\). The root recurrences give \(z_k^2=2k/3+O(\log(k+2))\). Summing the expansion of \(\log[1+1/(2z_i)]\) gives
\[
 b_* = k\log_2(3/2)-\frac{\sqrt{6k}}{2\ln2}
                    +\frac{11}{16}\log_2 k+O_{j,\mathrm{ext}}(1).
\]
The sums of \(1/z_i\) and \(1/z_i^2\) here are \(\sqrt{6k}+O(1)\) and \(\tfrac32\ln k+O(1)\), respectively. [Series estimates](../../COMBINE-CHOICES-20261212-001/cost/precision.md)

With an exact reading, comparing \(D\) to \(1/2\) takes one named query. Half-up rounding at **zero** fractional bits implements precisely this threshold on the present pair. At positive precision the threshold lies inside a rounding cell. Under unknown additive errors, the two single-entry intervals first overlap when the error radius is \(H_{\rm flip}/4\). If the only observation per trial is the indicator of a successful simultaneous flip on an independently uniform missing word, the chance of missing every witness in \(s\) trials is \((1-H_{\rm flip})^s\) on the enabled side. These are three different data models.

## A real ambiguity of the whole positively rounded input

Fix one of the matched delayed prepayment histories and its unchanged exterior. Compare its named relation to a copy that swaps the whole descendant sets of the first terminal child of each sender, matching path and slot under those equal-size children and fixing every outside name, including the receivers. No choices of this permutation depend on the measured values. A designated named offer to its receiver now has an inactive sender where it had an active one. The other named offer becomes enabled, since either receiver admits its own single flip. The two unlabelled relations are isomorphic. We test what the **named measurements** disclose without a separate producer correspondence.

The limiting root parities need care. In the active sender, conditional on effective \(q_0=1\), the leading order has row \((1,1)L(0)^{d-1}\) before the terminal. The two terminal sectors have three optimal fillings each. At \(q_d=1\) the terminal list has one even in an optimal filling, and at \(q_d=0\) it has two. Thus the specified terminal child's odd probability tends to \(1/2\). Conditional instead on \(q_0=0\), the row is \((1,0)L(0)^{d-1}\). The row sums and differences scale by \(3^{d-1}\) and 1, so the odd probability tends to \(1/2-1/(6\cdot3^{d-1})\). At either fixed \(q_0\) all corrections are \(O_d(x^2)\), since an additional even-child cost is at least two. The \(q_0=0\) sector has relative mass \(xA_0/(2A_1)+O_d(x^3 A_0/A_1)\). The actual active marginal is therefore
\[
      p_A=\tfrac12-\frac{A_0}{12 A_1\,3^{d-1}}x+O_{j,\mathrm{ext}}(x^2).
\]
For the inactive sender of depth \(d'=2j+2+(1-r_j)\), its initial list has two children and its effective \(q_0=0\) is fixed. The corresponding row is \((1,0)L(0)^{d'}\). Its marked terminal-child marginal is
\[
      p_I=\tfrac12-\frac1{6\cdot3^{d'}}+O_{d'}(x^2).
\]
The first-order term in \(p_A\) uses the retained positive exterior mass \(A_0\). Pinning away that sector invalidates this argument about rounding ties.

For completeness, in the final \(k\) generations the odd marginal at a child of height \(i\), given odd marginal \(p\) at its parent, is
\[
       \phi_i(p)=\tfrac13+\lambda_i p,\qquad
       \lambda_i=\frac{3z_i^2-1}{3(1+3z_i^2)}\in(0,1/3).
\]
At each height the nested images \(\phi_i\circ\cdots\circ\phi_{l-1}([0,1])\) shrink to a reference \(\pi_i\). Since \(\lvert\phi_i(1/2)-1/2\rvert=1/[3(1+3z_i^2)]\), contraction gives \(\pi_k=1/2+O(1/z_k^2)\). For all sufficiently large \(k\), **both** \(p_A\) and \(p_I\) are strictly below \(\pi_k\). Their signs relative to \(\pi_k\) agree even though their limits differ. At any fixed smaller height the affine composition preserves that strict side and contracts to the same limit. [Affine and conditional two-flip formulas](../../WHICH-CHOICE-20261212-001/aging/rounding.md#measurements-at-bounded-and-growing-heights)

Pairs fixed by the permutation keep their measurements. A pair with one letter under a swapped child and the other outside that child has \(u=1/2\). Its flip survival is at most \(2F_k/(E_k+O_k)=2f_k/(1+z_k)\). Indeed, pair each supported combination of root parity and exterior word with the combination obtained by flipping that parity and the indicated exterior letter. A two-way pair of such combinations contributes \(2F_k\) successful words and has \(E_k+O_k\) words in total. Unpaired combinations only increase the denominator. This applies also between the two swapped children. These entries of \(D\) therefore all round to \(1/2\) at any fixed positive precision for sufficiently large \(k\).

For a pair inside one swapped child, a pair within a single final six has \(D=0\) and \(u=1/2+(1-p)/30\) at that six's odd marginal \(p\). If the two names first share a group at height \(i\ge1\), they have \(u=1/2\), and their simultaneous-flip survival is affine in that group's odd marginal, with the same two conditional values in both copies. It is at most \((47/48)^{2(i-1)}\) by the two child survival bounds. All sufficiently high first common groups therefore give the rounded value \(1/2\) for \(D\). At the remaining finitely many heights each possibly changing entry is an affine function of a marginal approaching the same limit from the same side in both copies. This implies agreement even if the limiting entry is exactly a rounding tie. Taking the maximum of these finitely many cutoffs proves the whole-table assertion. The cutoff may depend on the fixed report, exterior and grid.

There is a sharp additive-error statement for the *whole* comparison as well. In one final six the discrepancy in \(u\) is at most \(3^{-k}/30\). At first common height \(i\) the discrepancy in \(D\) is at most \(\tfrac12\,3^{-(k-i)}f_{i-1}^2\) by combining contraction of the marginal with the maximum conditional survival there. Since \(f_{t+1}/f_t\ge2/3\), this is at most \(\tfrac98 f_k^2\). Across a swapped child's boundary the previous paragraph gives \(O(f_k/z_k)\), and \(z_k f_k\) stays bounded. Conversely (1) gives a matched coordinate differing by \(\Theta_{j,\mathrm{ext}}(f_k/z_k)\). The maximum absolute discrepancy over **both entire named tables** is thus \(\Theta_{j,\mathrm{ext}}(f_k/z_k)\) at fixed report and exterior. With independent unknown errors bounded on every coordinate, the two possible sets of observations overlap exactly when the permitted radius reaches half this maximum difference. The separate rounding proof was necessary because an arbitrarily small difference can straddle a specified rounding tie.

The two exact tables still differ, as witnessed by (1) and the refused entry. This comparison prices access to the named rounded tables when no prior producer assignments are supplied. It does not provide an ambiguity for a reader told which terminal is in the separate part.
